"""Multimodal Processor - Coordinate different file type processing."""

from pathlib import Path
from typing import Any, Dict, List, Optional

from app.config import get_settings
from app.services.file_parsers import (
    PDFParser,
    DOCXParser,
    PPTXParser,
    ImageParser,
    VideoParser,
)
from app.services.vision_service import VisionService
from app.utils.logger import get_logger

logger = get_logger(__name__)


class MultimodalProcessor:
    """Processor for handling multiple file types."""

    FILE_TYPE_MAP = {
        ".pdf": "pdf",
        ".docx": "docx",
        ".doc": "docx",
        ".pptx": "pptx",
        ".ppt": "pptx",
        ".jpg": "image",
        ".jpeg": "image",
        ".png": "image",
        ".gif": "image",
        ".bmp": "image",
        ".webp": "image",
        ".mp4": "video",
        ".avi": "video",
        ".mov": "video",
        ".mkv": "video",
        ".webm": "video",
    }

    def __init__(self):
        """Initialize Multimodal processor."""
        self.settings = get_settings()
        self.vision_service = VisionService()
        self._parsers = {}
        logger.info("MultimodalProcessor initialized")

    def _get_parser(self, file_type: str):
        """Get or create parser for the given file type."""
        if file_type not in self._parsers:
            if file_type == "pdf":
                self._parsers[file_type] = PDFParser()
            elif file_type == "docx":
                self._parsers[file_type] = DOCXParser()
            elif file_type == "pptx":
                self._parsers[file_type] = PPTXParser()
            elif file_type == "image":
                self._parsers[file_type] = ImageParser()
            elif file_type == "video":
                self._parsers[file_type] = VideoParser()
            else:
                raise ValueError(f"Unsupported file type: {file_type}")

        return self._parsers[file_type]

    def detect_file_type(self, file_path: str) -> str:
        """
        Detect the type of file based on extension.

        Args:
            file_path: Path to the file.

        Returns:
            File type string (pdf, docx, pptx, image, video).

        Raises:
            ValueError: If file type is not supported.
        """
        ext = Path(file_path).suffix.lower()

        if ext not in self.FILE_TYPE_MAP:
            raise ValueError(f"Unsupported file type: {ext}")

        return self.FILE_TYPE_MAP[ext]

    def process_file(
        self,
        file_path: str,
        reference_note: Optional[str] = None,
        use_vision: bool = True,
    ) -> Dict[str, Any]:
        """
        Process a file and extract its content.

        Args:
            file_path: Path to the file to process.
            reference_note: Optional reference note provided by user.
            use_vision: Whether to use vision model for images/videos.

        Returns:
            Dictionary with processing results.
        """
        file_path = Path(file_path)

        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        logger.info(f"Processing file: {file_path.name}")

        file_type = self.detect_file_type(str(file_path))
        parser = self._get_parser(file_type)

        result = {
            "file_name": file_path.name,
            "file_type": file_type,
            "reference_note": reference_note,
        }

        try:
            if file_type == "pdf":
                parsed = parser.parse(str(file_path))
                result.update({
                    "text": parsed.get("text", ""),
                    "metadata": parsed.get("metadata", {}),
                })

            elif file_type == "docx":
                parsed = parser.parse(str(file_path))
                result.update({
                    "text": parsed.get("text", ""),
                    "paragraphs": parsed.get("paragraphs", []),
                    "tables": parsed.get("tables", []),
                    "metadata": parsed.get("metadata", {}),
                })

            elif file_type == "pptx":
                parsed = parser.parse(str(file_path))
                slides_texts = []
                for slide in parsed.get("slides", []):
                    slides_texts.append({
                        "slide_number": slide.get("slide_number"),
                        "text": "\n".join(slide.get("texts", [])),
                        "notes": slide.get("notes", ""),
                    })

                full_text = "\n\n---\n\n".join(
                    f"第{s['slide_number']}页:\n{s['text']}" for s in slides_texts
                )

                result.update({
                    "text": full_text,
                    "slides": slides_texts,
                    "metadata": parsed.get("metadata", {}),
                })

            elif file_type == "image":
                parsed = parser.parse(str(file_path), use_ocr=True)

                result.update({
                    "text": parsed.get("text", ""),
                    "metadata": parsed.get("metadata", {}),
                })

                if use_vision:
                    try:
                        description = self.vision_service.describe_image(str(file_path))
                        result["vision_description"] = description
                        result["text"] = result["text"] + "\n\n" + description
                    except Exception as e:
                        logger.warning(f"Vision description failed: {e}")

            elif file_type == "video":
                parsed = parser.parse(
                    str(file_path),
                    extract_frames=True,
                    frame_interval=30,
                    max_frames=5,
                )

                frame_descriptions = []
                if use_vision and parsed.get("frames"):
                    for frame_info in parsed.get("frames", [])[:3]:
                        try:
                            frame_path = f"/tmp/frame_{frame_info['frame_number']}.jpg"
                            import cv2
                            cv2.imwrite(frame_path, frame_info["frame_data"])
                            description = self.vision_service.describe_image(frame_path)
                            frame_descriptions.append({
                                "timestamp": frame_info["timestamp_seconds"],
                                "description": description,
                            })
                        except Exception as e:
                            logger.warning(f"Frame description failed: {e}")

                result.update({
                    "text": parsed.get("text", ""),
                    "metadata": parsed.get("metadata", {}),
                    "frame_descriptions": frame_descriptions,
                })

            logger.info(f"File processed successfully: {file_type}")
            return result

        except Exception as e:
            logger.error(f"Failed to process file: {e}")
            raise

    def process_batch(
        self,
        file_paths: List[str],
        reference_notes: Optional[List[str]] = None,
    ) -> List[Dict[str, Any]]:
        """
        Process multiple files.

        Args:
            file_paths: List of file paths.
            reference_notes: Optional list of reference notes.

        Returns:
            List of processing results.
        """
        results = []
        notes = reference_notes or [None] * len(file_paths)

        for file_path, note in zip(file_paths, notes):
            try:
                result = self.process_file(file_path, note)
                results.append(result)
            except Exception as e:
                logger.error(f"Failed to process {file_path}: {e}")
                results.append({
                    "file_name": Path(file_path).name,
                    "error": str(e),
                })

        return results

    @staticmethod
    def get_supported_extensions() -> List[str]:
        """Get list of supported file extensions."""
        return list(MultimodalProcessor.FILE_TYPE_MAP.keys())