"""PDF Parser - Extract text from PDF files."""

from pathlib import Path
from typing import Any, Dict, List, Optional

from app.utils.logger import get_logger

logger = get_logger(__name__)


class PDFParser:
    """Parser for PDF files."""

    @staticmethod
    def parse(file_path: str) -> Dict[str, Any]:
        """
        Parse PDF file and extract text.

        Args:
            file_path: Path to the PDF file.

        Returns:
            Dictionary with 'text', 'metadata' keys.
        """
        file_path = Path(file_path)

        if not file_path.exists():
            raise FileNotFoundError(f"PDF file not found: {file_path}")

        if file_path.suffix.lower() != ".pdf":
            raise ValueError(f"File is not a PDF: {file_path}")

        logger.info(f"Parsing PDF: {file_path.name}")

        try:
            import PyPDF2

            text_parts = []
            metadata = {}

            with open(file_path, "rb") as f:
                reader = PyPDF2.PdfReader(f)

                if reader.metadata:
                    metadata = {
                        "title": reader.metadata.get("/Title", ""),
                        "author": reader.metadata.get("/Author", ""),
                        "subject": reader.metadata.get("/Subject", ""),
                        "creator": reader.metadata.get("/Creator", ""),
                        "producer": reader.metadata.get("/Producer", ""),
                    }

                for page_num, page in enumerate(reader.pages):
                    try:
                        text = page.extract_text()
                        if text:
                            text_parts.append(text)
                    except Exception as e:
                        logger.warning(f"Failed to extract text from page {page_num + 1}: {e}")

            full_text = "\n\n".join(text_parts)

            result = {
                "text": full_text,
                "metadata": {
                    **metadata,
                    "page_count": len(reader.pages),
                    "file_name": file_path.name,
                    "file_size": file_path.stat().st_size,
                },
            }

            logger.info(f"PDF parsed: {len(full_text)} chars from {len(reader.pages)} pages")
            return result

        except ImportError:
            logger.error("PyPDF2 not installed. Install with: pip install PyPDF2")
            raise
        except Exception as e:
            logger.error(f"Failed to parse PDF: {e}")
            raise

    @staticmethod
    def extract_by_pages(file_path: str) -> List[Dict[str, Any]]:
        """
        Extract text from each page separately.

        Args:
            file_path: Path to the PDF file.

        Returns:
            List of dicts, each with 'page_num', 'text', 'metadata'.
        """
        file_path = Path(file_path)

        if not file_path.exists():
            raise FileNotFoundError(f"PDF file not found: {file_path}")

        logger.info(f"Extracting PDF by pages: {file_path.name}")

        try:
            import PyPDF2

            pages = []

            with open(file_path, "rb") as f:
                reader = PyPDF2.PdfReader(f)

                for page_num, page in enumerate(reader.pages):
                    try:
                        text = page.extract_text() or ""
                        pages.append({
                            "page_num": page_num + 1,
                            "text": text,
                            "metadata": {
                                "file_name": file_path.name,
                                "page_number": page_num + 1,
                                "total_pages": len(reader.pages),
                            },
                        })
                    except Exception as e:
                        logger.warning(f"Failed to extract page {page_num + 1}: {e}")
                        pages.append({
                            "page_num": page_num + 1,
                            "text": "",
                            "metadata": {"error": str(e)},
                        })

            logger.info(f"Extracted {len(pages)} pages from PDF")
            return pages

        except ImportError:
            logger.error("PyPDF2 not installed")
            raise
        except Exception as e:
            logger.error(f"Failed to extract PDF pages: {e}")
            raise

    @staticmethod
    def get_page_count(file_path: str) -> int:
        """
        Get the number of pages in a PDF.

        Args:
            file_path: Path to the PDF file.

        Returns:
            Number of pages.
        """
        try:
            import PyPDF2

            with open(file_path, "rb") as f:
                reader = PyPDF2.PdfReader(f)
                return len(reader.pages)
        except Exception as e:
            logger.error(f"Failed to get page count: {e}")
            return 0

    @staticmethod
    def extract_images(file_path: str) -> List[Dict[str, Any]]:
        """
        Extract images from PDF.

        Args:
            file_path: Path to the PDF file.

        Returns:
            List of image info dicts.
        """
        logger.info(f"Extracting images from PDF: {file_path}")

        try:
            import PyPDF2

            images = []

            with open(file_path, "rb") as f:
                reader = PyPDF2.PdfReader(f)

                for page_num, page in enumerate(reader.pages):
                    if "/XObject" in page["/Resources"]:
                        xobjects = page["/Resources"]["/XObject"].get_object()

                        for obj in xobjects:
                            if xobjects[obj]["/Subtype"] == "/Image":
                                try:
                                    image_data = {
                                        "page_num": page_num + 1,
                                        "name": obj,
                                        "width": xobjects[obj].get("/Width", 0),
                                        "height": xobjects[obj].get("/Height", 0),
                                    }
                                    images.append(image_data)
                                except Exception as e:
                                    logger.warning(f"Failed to extract image {obj}: {e}")

            logger.info(f"Extracted {len(images)} images")
            return images

        except Exception as e:
            logger.error(f"Failed to extract images: {e}")
            return []