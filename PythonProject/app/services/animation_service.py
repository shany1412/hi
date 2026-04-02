"""Animation Service - Generate animation scripts using Manim."""

from pathlib import Path
from typing import Any, Dict, Optional

from app.config import get_settings
from app.services.llm_service import LLMService
from app.utils.logger import get_logger

logger = get_logger(__name__)


class AnimationService:
    """Service for generating animation scripts using Manim."""

    def __init__(self):
        """Initialize Animation service."""
        self.settings = get_settings()
        self.llm_service = LLMService()
        logger.info("Animation service initialized")

    def generate_animation_script(
        self,
        knowledge_point: str,
        duration: int = 30,
        style: str = "default",
    ) -> str:
        """
        Generate a Manim animation script for a knowledge point.

        Args:
            knowledge_point: The topic/knowledge point to animate.
            duration: Duration of the animation in seconds.
            style: Animation style (default, simple, detailed).

        Returns:
            Python code for the Manim animation.
        """
        logger.info(f"Generating animation script for: {knowledge_point}")

        system_prompt = f"""你是一个专业的数学动画制作助手，擅长使用Manim库创建生动有趣的数学教学动画。

请为以下知识点生成一个完整的Manim动画Python代码：
主题：{knowledge_point}
时长：约{duration}秒
风格：{style}

要求：
1. 代码必须是完整可运行的Python代码
2. 使用Manim库编写
3. 包含适当的注释解释动画流程
4. 动画应该清晰展示知识点，适合教学使用
5. 使用中文注释
6. 确保代码结构完整，包含必要的import语句

请只返回代码，不要包含其他说明文字。"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"请为'{knowledge_point}'生成一个{duration}秒的教学动画"},
        ]

        try:
            script = self.llm_service.chat(messages)
            logger.info(f"Animation script generated: {len(script)} chars")
            return script
        except Exception as e:
            logger.error(f"Failed to generate animation script: {e}")
            raise

    def render_animation(
        self,
        script: str,
        output_format: str = "mp4",
        output_path: Optional[str] = None,
        quality: str = "medium",
    ) -> str:
        """
        Render animation from script (requires Manim installation).

        Note: This is a placeholder. Full implementation requires:
        - Manim library installation
        - LaTeX installation (for text rendering)
        - Significant compute resources

        Args:
            script: Manim Python script.
            output_format: Output format (mp4, gif, webm).
            output_path: Path for output file.
            quality: Video quality (low, medium, high, 4k).

        Returns:
            Path to rendered video file.

        Raises:
            NotImplementedError: Rendering is not fully implemented.
        """
        logger.warning("Animation rendering is not fully implemented")

        raise NotImplementedError(
            "Animation rendering requires Manim and LaTeX installation. "
            "Please use generate_animation_script() to generate the script, "
            "then run it manually with Manim CLI."
        )

    def generate_animation_description(
        self,
        knowledge_point: str,
    ) -> Dict[str, Any]:
        """
        Generate a text description of the animation plan.

        Args:
            knowledge_point: The knowledge point to describe.

        Returns:
            Dict with animation plan details.
        """
        logger.info(f"Generating animation description for: {knowledge_point}")

        system_prompt = """你是一个教学动画设计专家。请为以下知识点提供一个详细的动画设计方案。

输出格式要求（JSON）：
{
    "title": "动画标题",
    "duration": 时长（秒）,
    "scenes": [
        {
            "name": "场景名称",
            "duration": 场景时长,
            "description": "场景描述",
            "elements": ["元素1", "元素2"]
        }
    ],
    "visual_style": "视觉风格描述",
    "key_points": ["关键点1", "关键点2"]
}

请只返回JSON格式，不要其他文字。"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"知识点：{knowledge_point}"},
        ]

        try:
            import json

            response = self.llm_service.chat_with_json(messages)
            logger.info("Animation description generated successfully")
            return response
        except Exception as e:
            logger.error(f"Failed to generate animation description: {e}")
            return {
                "title": knowledge_point,
                "duration": 30,
                "scenes": [],
                "visual_style": "default",
                "key_points": [],
            }

    def validate_script(self, script: str) -> Dict[str, Any]:
        """
        Validate a Manim animation script.

        Args:
            script: Python code for Manim animation.

        Returns:
            Validation result with is_valid and error messages.
        """
        import ast

        result = {"is_valid": True, "errors": [], "warnings": []}

        try:
            ast.parse(script)
        except SyntaxError as e:
            result["is_valid"] = False
            result["errors"].append(f"语法错误: {str(e)}")
            return result

        required_imports = ["manim", "from manim"]
        has_manim_import = any(
            imp in script.lower() for imp in required_imports
        )

        if not has_manim_import:
            result["warnings"].append("未检测到Manim导入语句")

        has_class = "class" in script and "Scene" in script

        if not has_class:
            result["warnings"].append("未检测到Scene类定义")

        logger.debug(f"Script validation: valid={result['is_valid']}")
        return result