"""Quality Checker - Check courseware quality and provide improvement suggestions."""

from typing import Any, Dict, List, Optional

from app.services.llm_service import LLMService
from app.utils.logger import get_logger

logger = get_logger(__name__)


class QualityChecker:
    """Checker for courseware quality and improvement suggestions."""

    def __init__(self):
        """Initialize Quality checker."""
        self.llm_service = LLMService()
        logger.info("QualityChecker initialized")

    def check_logic_structure(
        self,
        ppt_content: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Check the logical structure of courseware.

        Args:
            ppt_content: Dictionary with courseware content (slides, structure).

        Returns:
            Dictionary with issues found and suggestions.
        """
        logger.info("Checking logic structure")

        issues = []
        suggestions = []

        slides = ppt_content.get("slides", [])
        if not slides:
            issues.append({
                "type": "structure",
                "message": "课件没有内容",
                "severity": "high",
            })
            return {
                "has_cover": False,
                "has_toc": False,
                "has_summary": False,
                "issues": issues,
                "suggestions": ["请添加课件内容"],
            }

        first_slide_text = ""
        if slides:
            first_slide_text = slides[0].get("text", "").lower()

        has_cover = any(
            keyword in first_slide_text
            for keyword in ["封面", "title", "目录", "介绍", "开始", "欢迎"]
        )

        if not has_cover:
            issues.append({
                "type": "structure",
                "message": "缺少封面页",
                "severity": "medium",
            })
            suggestions.append("建议添加封面页，包含课程标题和授课教师信息")

        has_toc = any(
            "目录" in slide.get("text", "") or "toc" in slide.get("text", "").lower()
            for slide in slides[:3]
        )

        if len(slides) > 3 and not has_toc:
            issues.append({
                "type": "structure",
                "message": "缺少目录页",
                "severity": "medium",
            })
            suggestions.append("建议添加目录页，使结构更清晰")

        if len(slides) > 1:
            last_slide_text = slides[-1].get("text", "").lower()
            has_summary = any(
                keyword in last_slide_text
                for keyword in ["总结", "回顾", "小结", "谢谢", "thank", "结束"]
            )

            if not has_summary:
                issues.append({
                    "type": "structure",
                    "message": "缺少总结页",
                    "severity": "low",
                })
                suggestions.append("建议添加总结页，帮助学生回顾重点")

        if len(slides) >= 10:
            section_markers = ["第一部分", "第二部分", "第三部分", "part", "section"]
            has_sections = any(
                any(marker in slide.get("text", "").lower() for marker in section_markers)
                for slide in slides[3:-2]
            )

            if not has_sections:
                issues.append({
                    "type": "structure",
                    "message": "长课件缺少章节划分",
                    "severity": "low",
                })
                suggestions.append("对于较长的课件，建议添加章节标题来划分内容")

        logger.info(f"Logic check complete: {len(issues)} issues found")
        return {
            "has_cover": has_cover,
            "has_toc": has_toc,
            "has_summary": has_summary,
            "slide_count": len(slides),
            "issues": issues,
            "suggestions": suggestions,
        }

    def check_content_relevance(
        self,
        content: Dict[str, Any],
        intent: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Check if content matches teaching objectives.

        Args:
            content: Courseware content.
            intent: Extracted teaching intent (from IntentExtractor).

        Returns:
            Dictionary with relevance score and issues.
        """
        logger.info("Checking content relevance")

        knowledge_points = intent.get("knowledge_points", [])
        teaching_objectives = intent.get("teaching_objectives", "")
        target_audience = intent.get("target_audience", "")

        issues = []
        suggestions = []

        all_text = ""
        slides = content.get("slides", [])
        for slide in slides:
            all_text += slide.get("text", "") + " "

        if not knowledge_points:
            return {
                "score": 100,
                "issues": [],
                "suggestions": [],
            }

        covered_points = []
        for point in knowledge_points:
            if point.lower() in all_text.lower():
                covered_points.append(point)

        coverage = len(covered_points) / len(knowledge_points) if knowledge_points else 0
        score = int(coverage * 100)

        if coverage < 0.5:
            issues.append({
                "type": "content",
                "message": f"知识点覆盖率过低: {coverage*100:.0f}%",
                "severity": "high",
            })

            missing = [p for p in knowledge_points if p not in covered_points]
            suggestions.append(f"建议添加以下知识点: {', '.join(missing)}")

        elif coverage < 0.8:
            issues.append({
                "type": "content",
                "message": f"知识点覆盖率不足: {coverage*100:.0f}%",
                "severity": "medium",
            })

        logger.info(f"Content relevance check complete: score={score}")
        return {
            "score": score,
            "covered_points": covered_points,
            "missing_points": [p for p in knowledge_points if p not in covered_points],
            "issues": issues,
            "suggestions": suggestions,
        }

    def check_image_text_balance(
        self,
        ppt_content: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Check the balance between text and images.

        Args:
            ppt_content: Dictionary with courseware content.

        Returns:
            Dictionary with balance analysis.
        """
        logger.info("Checking image-text balance")

        slides = ppt_content.get("slides", [])

        if not slides:
            return {
                "score": 100,
                "issues": [],
                "suggestions": [],
            }

        issues = []
        suggestions = []

        slides_with_images = 0
        total_slides = len(slides)

        for slide in slides:
            images = slide.get("images", [])
            text = slide.get("text", "")

            if images:
                slides_with_images += 1

            text_length = len(text)
            if text_length > 500:
                issues.append({
                    "type": "balance",
                    "message": f"第{slide.get('slide_number', '?')}页文字过多",
                    "severity": "medium",
                    "slide": slide.get("slide_number"),
                })

        image_ratio = slides_with_images / total_slides if total_slides > 0 else 0

        if image_ratio < 0.3:
            issues.append({
                "type": "balance",
                "message": f"图片比例过低: {image_ratio*100:.0f}%",
                "severity": "medium",
            })
            suggestions.append("建议添加更多图片来辅助讲解，提高可视化效果")

        elif image_ratio > 0.8:
            issues.append({
                "type": "balance",
                "message": f"图片比例过高: {image_ratio*100:.0f}%",
                "severity": "low",
            })
            suggestions.append("建议适当增加文字说明，避免图片过多导致信息量不足")

        score = 100 - len(issues) * 15

        logger.info(f"Image-text balance check complete: score={score}, ratio={image_ratio:.2f}")
        return {
            "score": max(0, score),
            "image_ratio": image_ratio,
            "slides_with_images": slides_with_images,
            "total_slides": total_slides,
            "issues": issues,
            "suggestions": suggestions,
        }

    def check_all(
        self,
        ppt_content: Dict[str, Any],
        intent: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Perform comprehensive quality check.

        Args:
            ppt_content: Dictionary with courseware content.
            intent: Optional extracted teaching intent.

        Returns:
            Comprehensive quality report.
        """
        logger.info("Performing comprehensive quality check")

        logic_result = self.check_logic_structure(ppt_content)

        balance_result = self.check_image_text_balance(ppt_content)

        relevance_result = {"score": 100, "issues": [], "suggestions": []}
        if intent:
            relevance_result = self.check_content_relevance(ppt_content, intent)

        all_issues = (
            logic_result.get("issues", [])
            + balance_result.get("issues", [])
            + relevance_result.get("issues", [])
        )

        all_suggestions = (
            logic_result.get("suggestions", [])
            + balance_result.get("suggestions", [])
            + relevance_result.get("suggestions", [])
        )

        weights = {"logic": 0.3, "balance": 0.3, "relevance": 0.4}
        overall_score = int(
            logic_result.get("score", 100) * weights["logic"]
            + balance_result.get("score", 100) * weights["balance"]
            + relevance_result.get("score", 100) * weights["relevance"]
        )

        severity_counts = {"high": 0, "medium": 0, "low": 0}
        for issue in all_issues:
            severity = issue.get("severity", "low")
            severity_counts[severity] = severity_counts.get(severity, 0) + 1

        logger.info(f"Quality check complete: score={overall_score}")
        return {
            "score": overall_score,
            "logic_score": logic_result.get("score", 100),
            "balance_score": balance_result.get("score", 100),
            "relevance_score": relevance_result.get("score", 100),
            "severity_counts": severity_counts,
            "issues": all_issues,
            "suggestions": all_suggestions,
        }