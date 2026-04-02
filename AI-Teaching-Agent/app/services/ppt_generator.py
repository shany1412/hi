"""PPT Generator - Generate PowerPoint presentations from AI."""

import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from app.config import get_settings
from app.services.llm_service import LLMService
from app.utils.logger import get_logger

logger = get_logger(__name__)


class PPTGenerator:
    """Generator for Microsoft PowerPoint presentations."""

    def __init__(self):
        """Initialize PPT generator."""
        self.settings = get_settings()
        self.llm_service = LLMService()
        self.output_dir = Path(self.settings.UPLOADS_DIR) / "generated"
        self.output_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"PPT Generator initialized. Output dir: {self.output_dir}")

    def _generate_outline(self, requirement: str) -> Dict[str, Any]:
        """使用LLM生成PPT大纲"""
        system_prompt = """你是一个专业的教学课件设计师。根据用户的需求，生成一个结构化的PPT大纲。

请严格返回JSON格式，不要包含任何其他文字。格式如下：
{
    "title": "课件标题",
    "subtitle": "副标题（可选）",
    "target_audience": "教学对象",
    "duration": "课时",
    "slides": [
        {
            "type": "title|content|summary|image",
            "title": "页面标题",
            "content": ["要点1", "要点2", ...],
            "notes": "演讲备注（可选）"
        }
    ]
}

要求：
1. 一般5-8页PPT：标题页 + 3-5页内容 + 总结页
2. 每页内容控制在3-5个要点
3. 内容要适合教学场景
4. 确保JSON格式正确，可被json.loads()解析"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": requirement}
        ]

        result = self.llm_service.chat_with_json(messages)
        logger.info(f"Generated outline: {result.get('title', 'Untitled')}")
        return result

    def _create_presentation(self, outline: Dict[str, Any]) -> Any:
        """创建PPT文件"""
        from pptx import Presentation
        from pptx.util import Inches, Pt
        from pptx.enum.text import PP_ALIGN

        prs = Presentation()
        prs.slide_width = Inches(10)
        prs.slide_height = Inches(7.5)

        blank_layout = prs.slide_layouts[6]

        for i, slide_data in enumerate(outline.get("slides", [])):
            slide = prs.slides.add_slide(blank_layout)

            slide_type = slide_data.get("type", "content")

            if slide_type == "title":
                self._add_title_slide(slide, slide_data)
            elif slide_type == "summary":
                self._add_summary_slide(slide, slide_data)
            else:
                self._add_content_slide(slide, slide_data)

        return prs

    def _add_title_slide(self, slide, slide_data: Dict[str, Any]):
        """添加标题页"""
        from pptx.util import Inches, Pt
        from pptx.enum.text import PP_ALIGN

        title = slide.shapes.add_textbox(Inches(1), Inches(2.5), Inches(8), Inches(1.5))
        tf = title.text_frame
        tf.word_wrap = True
        
        p = tf.paragraphs[0]
        p.text = slide_data.get("title", "标题")
        p.font.size = Pt(44)
        p.font.bold = True
        p.alignment = PP_ALIGN.CENTER

        if slide_data.get("content"):
            subtitle = slide.shapes.add_textbox(Inches(1), Inches(4), Inches(8), Inches(1))
            tf2 = subtitle.text_frame
            p2 = tf2.paragraphs[0]
            p2.text = "\n".join(slide_data.get("content", []))
            p2.font.size = Pt(24)
            p2.alignment = PP_ALIGN.CENTER

    def _add_content_slide(self, slide, slide_data: Dict[str, Any]):
        """添加内容页"""
        from pptx.util import Inches, Pt
        from pptx.enum.text import PP_ALIGN

        title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(9), Inches(0.8))
        tf_title = title_box.text_frame
        p_title = tf_title.paragraphs[0]
        p_title.text = slide_data.get("title", "内容")
        p_title.font.size = Pt(32)
        p_title.font.bold = True

        content = slide_data.get("content", [])
        
        content_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.3), Inches(8.4), Inches(5.5))
        tf_content = content_box.text_frame
        tf_content.word_wrap = True

        for j, item in enumerate(content):
            if j == 0:
                p = tf_content.paragraphs[0]
            else:
                p = tf_content.add_paragraph()
            
            p.text = f"• {item}"
            p.font.size = Pt(20)
            p.space_before = Pt(12)

        if slide_data.get("notes"):
            notes_box = slide.shapes.add_textbox(Inches(0.5), Inches(6.5), Inches(9), Inches(0.8))
            tf_notes = notes_box.text_frame
            p_notes = tf_notes.paragraphs[0]
            p_notes.text = slide_data.get("notes", "")
            p_notes.font.size = Pt(12)

    def _add_summary_slide(self, slide, slide_data: Dict[str, Any]):
        """添加总结页"""
        from pptx.util import Inches, Pt
        from pptx.enum.text import PP_ALIGN

        title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.5), Inches(9), Inches(0.8))
        tf_title = title_box.text_frame
        p_title = tf_title.paragraphs[0]
        p_title.text = slide_data.get("title", "总结")
        p_title.font.size = Pt(36)
        p_title.font.bold = True

        content = slide_data.get("content", [])
        
        content_box = slide.shapes.add_textbox(Inches(1), Inches(1.8), Inches(8), Inches(4.5))
        tf_content = content_box.text_frame
        tf_content.word_wrap = True

        for j, item in enumerate(content):
            if j == 0:
                p = tf_content.paragraphs[0]
            else:
                p = tf_content.add_paragraph()
            
            p.text = f"✓ {item}"
            p.font.size = Pt(22)
            p.space_before = Pt(18)

    def generate(
        self,
        requirement: str,
        output_filename: Optional[str] = None,
        style: str = "default"
    ) -> Dict[str, Any]:
        """
        根据需求生成PPT

        Args:
            requirement: 用户需求描述
            output_filename: 输出文件名（可选）
            style: 样式风格 (default/modern/simple)

        Returns:
            包含文件路径和信息的字典
        """
        logger.info(f"Generating PPT for requirement: {requirement[:50]}...")

        outline = self._generate_outline(requirement)

        if not output_filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            safe_title = "".join(c for c in outline.get("title", "ppt") if c.isalnum() or c in " -_")[:20]
            output_filename = f"{safe_title}_{timestamp}.pptx"

        output_path = self.output_dir / output_filename

        prs = self._create_presentation(outline)
        prs.save(str(output_path))

        file_size = output_path.stat().st_size

        result = {
            "success": True,
            "file_path": str(output_path),
            "file_name": output_path.name,
            "file_size": file_size,
            "title": outline.get("title"),
            "subtitle": outline.get("subtitle"),
            "slide_count": len(outline.get("slides", [])),
            "target_audience": outline.get("target_audience"),
            "duration": outline.get("duration"),
            "outline": outline
        }

        logger.info(f"PPT generated successfully: {output_path.name}")
        return result

    def generate_from_structure(
        self,
        title: str,
        slides: List[Dict[str, Any]],
        output_filename: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        根据给定的结构生成PPT

        Args:
            title: 课件标题
            slides: 幻灯片结构列表
            output_filename: 输出文件名

        Returns:
            包含文件路径和信息的字典
        """
        outline = {
            "title": title,
            "slides": slides
        }

        if not output_filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            safe_title = "".join(c for c in title if c.isalnum() or c in " -_")[:20]
            output_filename = f"{safe_title}_{timestamp}.pptx"

        output_path = self.output_dir / output_filename

        prs = self._create_presentation(outline)
        prs.save(str(output_path))

        result = {
            "success": True,
            "file_path": str(output_path),
            "file_name": output_path.name,
            "slide_count": len(slides)
        }

        logger.info(f"PPT generated from structure: {output_path.name}")
        return result

    async def generate_pptx(self, instruction_set: Dict[str, Any]) -> bytes:
        """
        生成PPT并返回二进制数据
        
        Args:
            instruction_set: 包含教学需求的指令集
            
        Returns:
            生成的PPT文件二进制数据
        """
        try:
            # 从指令集中提取需求
            requirement = ""
            if "topic" in instruction_set:
                requirement += f"主题: {instruction_set['topic']}\n"
            if "knowledge_points" in instruction_set:
                requirement += f"知识点: {', '.join(instruction_set['knowledge_points'])}\n"
            if "teaching_logic" in instruction_set:
                requirement += f"教学逻辑: {instruction_set['teaching_logic']}\n"
            if "duration" in instruction_set:
                requirement += f"时长: {instruction_set['duration']}\n"
            if "style" in instruction_set:
                requirement += f"风格: {instruction_set['style']}\n"
            
            # 生成PPT
            result = self.generate(requirement)
            
            # 读取生成的PPT文件并返回二进制数据
            with open(result['file_path'], 'rb') as f:
                pptx_data = f.read()
            
            return pptx_data
        except Exception as e:
            logger.error(f"Failed to generate PPTX: {e}")
            raise