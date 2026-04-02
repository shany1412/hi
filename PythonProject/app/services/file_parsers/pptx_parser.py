"""PPTX Parser - Extract text from PowerPoint presentations."""

from pathlib import Path
from typing import Any, Dict, List

from app.utils.logger import get_logger

logger = get_logger(__name__)


class PPTXParser:
    """Parser for Microsoft PowerPoint presentations (.pptx)."""

    @staticmethod
    def parse(file_path: str) -> Dict[str, Any]:
        """
        Parse PowerPoint presentation and extract text.

        Args:
            file_path: Path to the PowerPoint file.

        Returns:
            Dictionary with 'slides', 'metadata' keys.
        """
        file_path = Path(file_path)

        if not file_path.exists():
            raise FileNotFoundError(f"PPTX file not found: {file_path}")

        if file_path.suffix.lower() not in [".pptx", ".ppt"]:
            raise ValueError(f"File is not a PowerPoint file: {file_path}")

        logger.info(f"Parsing PPTX: {file_path.name}")

        try:
            from pptx import Presentation
            from pptx.util import Inches, Pt

            prs = Presentation(file_path)

            slides = []
            for slide_num, slide in enumerate(prs.slides):
                slide_data = {
                    "slide_number": slide_num + 1,
                    "texts": [],
                    "notes": "",
                    "images": [],
                }

                for shape in slide.shapes:
                    if shape.has_text_frame:
                        for paragraph in shape.text_frame.paragraphs:
                            text = paragraph.text.strip()
                            if text:
                                slide_data["texts"].append({
                                    "text": text,
                                    "font_size": paragraph.font.size.pt if paragraph.font.size else None,
                                    "font_bold": paragraph.font.bold if paragraph.font.bold else False,
                                })

                    if shape.shape_type == 13:
                        slide_data["images"].append({
                            "name": shape.name,
                            "width": shape.width.inches,
                            "height": shape.height.inches,
                        })

                if slide.has_notes_slide:
                    notes_frame = slide.notes_slide.notes_text_frame
                    slide_data["notes"] = notes_frame.text.strip() if notes_frame.text else ""

                slides.append(slide_data)

            core_props = prs.core_properties

            result = {
                "slides": slides,
                "metadata": {
                    "title": core_props.title or "",
                    "author": core_props.author or "",
                    "subject": core_props.subject or "",
                    "keywords": core_props.keywords or "",
                    "created": core_props.created.isoformat() if core_props.created else None,
                    "modified": core_props.modified.isoformat() if core_props.modified else None,
                    "slide_count": len(prs.slides),
                    "file_name": file_path.name,
                    "file_size": file_path.stat().st_size,
                },
            }

            logger.info(f"PPTX parsed: {len(slides)} slides")
            return result

        except ImportError:
            logger.error("python-pptx not installed. Install with: pip install python-pptx")
            raise
        except Exception as e:
            logger.error(f"Failed to parse PPTX: {e}")
            raise

    @staticmethod
    def extract_by_slides(file_path: str) -> List[Dict[str, Any]]:
        """
        Extract text from each slide separately.

        Args:
            file_path: Path to the PowerPoint file.

        Returns:
            List of slide dicts with content.
        """
        try:
            from pptx import Presentation

            prs = Presentation(file_path)
            slides = []

            for slide_num, slide in enumerate(prs.slides):
                texts = []

                for shape in slide.shapes:
                    if shape.has_text_frame:
                        for paragraph in shape.text_frame.paragraphs:
                            text = paragraph.text.strip()
                            if text:
                                texts.append(text)

                notes = ""
                if slide.has_notes_slide:
                    notes = slide.notes_slide.notes_text_frame.text or ""

                slides.append({
                    "slide_number": slide_num + 1,
                    "text": "\n".join(texts),
                    "texts": texts,
                    "notes": notes,
                })

            return slides

        except Exception as e:
            logger.error(f"Failed to extract slides: {e}")
            return []

    @staticmethod
    def extract_notes(file_path: str) -> List[Dict[str, str]]:
        """
        Extract speaker notes from all slides.

        Args:
            file_path: Path to the PowerPoint file.

        Returns:
            List of dicts with 'slide_number' and 'notes'.
        """
        try:
            from pptx import Presentation

            prs = Presentation(file_path)
            notes = []

            for slide_num, slide in enumerate(prs.slides):
                if slide.has_notes_slide:
                    notes_text = slide.notes_slide.notes_text_frame.text or ""
                    notes.append({
                        "slide_number": slide_num + 1,
                        "notes": notes_text.strip(),
                    })

            logger.info(f"Extracted notes from {len(notes)} slides")
            return notes

        except Exception as e:
            logger.error(f"Failed to extract notes: {e}")
            return []

    @staticmethod
    def get_slide_count(file_path: str) -> int:
        """
        Get the number of slides in presentation.

        Args:
            file_path: Path to the PowerPoint file.

        Returns:
            Number of slides.
        """
        try:
            from pptx import Presentation

            prs = Presentation(file_path)
            return len(prs.slides)
        except Exception as e:
            logger.error(f"Failed to get slide count: {e}")
            return 0