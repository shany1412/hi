"""Intent Extractor - Extract structured teaching elements from user input."""

from typing import Any, Dict, List, Optional

from app.services.llm_service import LLMService
from app.utils.logger import get_logger

logger = get_logger(__name__)


class IntentExtractor:
    """Extractor for structured teaching elements from natural language."""

    def __init__(self):
        """Initialize Intent extractor."""
        self.llm_service = LLMService()
        logger.info("IntentExtractor initialized")

    def extract_teaching_elements(
        self,
        text: str,
    ) -> Dict[str, Any]:
        """
        Extract structured teaching elements from text.

        Args:
            text: User input describing their teaching needs.

        Returns:
            Dictionary with structured teaching elements:
            - teaching_objectives: str
            - knowledge_points: List[str]
            - teaching_logic: str
            - key_difficulties: Dict with 'key' and 'difficulty' keys
            - style_preference: str
            - target_audience: str
            - estimated_duration: Optional[str]
        """
        if not text or not text.strip():
            raise ValueError("Input text cannot be empty")

        logger.info(f"Extracting teaching elements from: {text[:50]}...")

        system_prompt = """你是一个专业的教学设计助手，擅长从教师的需求描述中提取结构化的教学要素。

请从以下教师输入中提取结构化的教学要素：

输入示例：
"我想做一个勾股定理的课件，重点是证明过程，难点是理解定理的应用。风格活泼一点，适合初中生。"

输出格式（JSON）：
{
    "teaching_objectives": "理解勾股定理的证明方法和应用",
    "knowledge_points": ["定理内容", "证明过程", "应用举例"],
    "teaching_logic": "从历史引入 → 定理内容 → 证明方法 → 应用举例 → 课堂练习",
    "key_difficulties": {
        "key": "证明过程",
        "difficulty": "理解定理的应用场景"
    },
    "style_preference": "活泼、适合初中生",
    "target_audience": "初中生",
    "estimated_duration": "45分钟"
}

请严格返回JSON格式，不要包含任何其他文字。
确保所有字段都有值，如果没有明确提到，请推断一个合理的值。"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": text},
        ]

        try:
            result = self.llm_service.chat_with_json(messages)

            result = self._validate_and_fill(result)

            logger.info(f"Extracted {len(result.get('knowledge_points', []))} knowledge points")
            return result

        except Exception as e:
            logger.error(f"Failed to extract teaching elements: {e}")
            return self._get_default_result(text)

    def _validate_and_fill(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """Validate and fill in default values for missing fields."""
        default_result = {
            "teaching_objectives": "",
            "knowledge_points": [],
            "teaching_logic": "",
            "key_difficulties": {"key": "", "difficulty": ""},
            "style_preference": "",
            "target_audience": "",
            "estimated_duration": "",
        }

        for key, default_value in default_result.items():
            if key not in result or not result[key]:
                result[key] = default_value

        if not result["teaching_objectives"]:
            if result["knowledge_points"]:
                result["teaching_objectives"] = f"理解{'、'.join(result['knowledge_points'][:3])}"

        return result

    def _get_default_result(self, text: str) -> Dict[str, Any]:
        """Get default result when LLM extraction fails."""
        import re

        words = re.findall(r"[\u4e00-\u9fa5]+", text)

        return {
            "teaching_objectives": "",
            "knowledge_points": words[:5] if words else [],
            "teaching_logic": "",
            "key_difficulties": {"key": "", "difficulty": ""},
            "style_preference": "",
            "target_audience": "",
            "estimated_duration": "",
        }

    def extract_keywords(self, text: str) -> List[str]:
        """
        Extract keywords from teaching content text.

        Args:
            text: Teaching content text.

        Returns:
            List of extracted keywords.
        """
        logger.info(f"Extracting keywords from: {text[:50]}...")

        system_prompt = """从以下教学文本中提取关键词。

要求：
- 返回JSON数组格式
- 只返回关键词，不要其他文字
- 提取5-10个关键词

文本："""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": text},
        ]

        try:
            keywords = self.llm_service.chat_with_json(messages)
            if isinstance(keywords, list):
                return keywords
            return []
        except Exception as e:
            logger.error(f"Keyword extraction failed: {e}")
            return []

    def analyze_difficulty_level(self, text: str) -> str:
        """
        Analyze the difficulty level of teaching content.

        Args:
            text: Teaching content text.

        Returns:
            Difficulty level: "easy", "medium", or "hard"
        """
        system_prompt = """分析以下教学内容的难度等级。

输出格式（只需返回JSON）：
{"level": "easy/medium/hard", "reason": "原因"}

只返回JSON，不要其他文字。"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": text},
        ]

        try:
            result = self.llm_service.chat_with_json(messages)
            return result.get("level", "medium")
        except Exception as e:
            logger.error(f"Difficulty analysis failed: {e}")
            return "medium"