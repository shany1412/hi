"""Feedback Analyzer - Analyze modification feedback and generate structured instructions."""

from typing import Any, Dict, List, Optional

from app.services.llm_service import LLMService
from app.utils.logger import get_logger

logger = get_logger(__name__)


class FeedbackAnalyzer:
    """Analyzer for user feedback and modification requests."""

    CONFIDENCE_THRESHOLD = 0.7

    def __init__(self):
        """Initialize Feedback analyzer."""
        self.llm_service = LLMService()
        logger.info("FeedbackAnalyzer initialized")

    def analyze_feedback(
        self,
        feedback: str,
        current_courseware: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Analyze user feedback and generate structured modification instructions.

        Args:
            feedback: User's feedback or modification request.
            current_courseware: Current courseware content (optional but helps accuracy).

        Returns:
            Dictionary with structured modification instructions:
            - target_type: Type of target (page, element, content)
            - target_index: Index of target (1-based)
            - element_type: Type of element (text, image, table, etc.)
            - operation: Type of operation (replace, delete, add, modify)
            - instruction: Detailed instruction
            - confidence: Confidence score (0-1)
        """
        if not feedback or not feedback.strip():
            raise ValueError("Feedback cannot be empty")

        logger.info(f"Analyzing feedback: {feedback[:50]}...")

        context_info = ""
        if current_courseware:
            slide_count = len(current_courseware.get("slides", []))
            context_info = f"\n当前课件有{slide_count}页。"

        system_prompt = f"""你是一个修改意见分析专家。从用户的修改意见中提取结构化的修改指令。

请分析以下修改意见：{feedback}{context_info}

输出格式（JSON）：
{{
    "target_type": "page/slide/element/content",
    "target_index": 数字（1-based，如果没有具体页码则为null）,
    "element_type": "text/image/table/shape/all",
    "operation": "replace/delete/add/modify/reorder",
    "instruction": "详细描述具体要做什么",
    "confidence": 0.0-1.0之间的置信度,
    "needs_clarification": true/false（置信度低于0.7时为true）
}}

注意：
- target_index使用1-based索引
- 如果用户没有明确指定页码，尝试从上下文推断
- 如果无法确定具体目标，confidence设低并设置needs_clarification=true

只返回JSON，不要其他文字。"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"修改意见: {feedback}"},
        ]

        try:
            result = self.llm_service.chat_with_json(messages)

            result = self._validate_result(result)

            logger.info(f"Feedback analysis complete: confidence={result.get('confidence')}")
            return result

        except Exception as e:
            logger.error(f"Failed to analyze feedback: {e}")
            return self._get_default_result(feedback)

    def _validate_result(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """Validate and normalize the analysis result."""
        if "confidence" not in result:
            result["confidence"] = 0.5

        if result.get("confidence", 0) < self.CONFIDENCE_THRESHOLD:
            result["needs_clarification"] = True

        if "needs_clarification" not in result:
            result["needs_clarification"] = False

        if "target_index" in result and result["target_index"] is not None:
            try:
                result["target_index"] = int(result["target_index"])
            except (ValueError, TypeError):
                result["target_index"] = None

        return result

    def _get_default_result(self, feedback: str) -> Dict[str, Any]:
        """Get default result when analysis fails."""
        import re

        page_match = re.search(r"第(\d+)[页张]", feedback)

        return {
            "target_type": "page" if page_match else "content",
            "target_index": int(page_match.group(1)) if page_match else None,
            "element_type": "text",
            "operation": "modify",
            "instruction": feedback,
            "confidence": 0.3,
            "needs_clarification": True,
        }

    def needs_clarification(self, result: Dict[str, Any]) -> bool:
        """
        Check if the analysis result needs further clarification.

        Args:
            result: Analysis result from analyze_feedback.

        Returns:
            True if clarification is needed.
        """
        if not result:
            return True

        confidence = result.get("confidence", 0)
        if confidence < self.CONFIDENCE_THRESHOLD:
            return True

        needs = result.get("needs_clarification", False)
        if needs:
            return True

        target_type = result.get("target_type")
        target_index = result.get("target_index")

        if target_type == "page" and target_index is None:
            return True

        return False

    def generate_clarification_question(self, result: Dict[str, Any]) -> str:
        """
        Generate a clarification question based on ambiguous result.

        Args:
            result: Analysis result that needs clarification.

        Returns:
            A question to ask the user for clarification.
        """
        target_type = result.get("target_type")
        target_index = result.get("target_index")
        operation = result.get("operation")
        instruction = result.get("instruction", "")

        if target_type == "page" and target_index is None:
            return "请问您想修改哪一页？"

        if target_type == "element" and not result.get("element_type"):
            return "请问您想修改的是什么元素？（文字、图片、表格等）"

        if result.get("confidence", 1) < 0.5:
            return f"您说的'{instruction}'具体是指什么？能否更详细地描述一下？"

        return "请您更详细地说明一下修改要求。"

    def batch_analyze(
        self,
        feedbacks: List[str],
        current_courseware: Optional[Dict[str, Any]] = None,
    ) -> List[Dict[str, Any]]:
        """
        Analyze multiple feedback items.

        Args:
            feedbacks: List of feedback strings.
            current_courseware: Current courseware content.

        Returns:
            List of analysis results.
        """
        results = []

        for feedback in feedbacks:
            try:
                result = self.analyze_feedback(feedback, current_courseware)
                results.append(result)
            except Exception as e:
                logger.error(f"Failed to analyze feedback: {e}")
                results.append({
                    "error": str(e),
                    "needs_clarification": True,
                })

        return results

    def summarize_changes(
        self,
        analysis_results: List[Dict[str, Any]],
    ) -> str:
        """
        Summarize multiple change requests into a readable list.

        Args:
            analysis_results: List of analysis results.

        Returns:
            Summary string.
        """
        if not analysis_results:
            return "没有修改请求"

        summary_parts = []

        for i, result in enumerate(analysis_results, 1):
            if "error" in result:
                summary_parts.append(f"{i}. [无法解析]")
                continue

            target = result.get("target_type", "未知")
            index = result.get("target_index")
            operation = result.get("operation", "修改")
            instruction = result.get("instruction", "")

            target_str = f"第{index}页" if index else "课件"
            summary_parts.append(
                f"{i}. {target_str}的{operation}: {instruction[:50]}"
            )

        return "\n".join(summary_parts)