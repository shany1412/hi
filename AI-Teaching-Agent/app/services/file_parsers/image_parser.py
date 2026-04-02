"""Image Parser - Extract text and describe images."""

from pathlib import Path
from typing import Any, Dict, Optional

from app.utils.logger import get_logger

logger = get_logger(__name__)


class ImageParser:
    """Parser for image files with OCR capability."""

    SUPPORTED_FORMATS = {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".tiff"}

    def __init__(self):
        """Initialize Image parser."""
        self._ocr_available = None

    @property
    def ocr_available(self) -> bool:
        """Check if OCR is available."""
        if self._ocr_available is None:
            try:
                import pytesseract
                self._ocr_available = True
            except ImportError:
                self._ocr_available = False
        return self._ocr_available

    def parse(
        self,
        file_path: str,
        use_ocr: bool = True,
        describe: bool = False,
    ) -> Dict[str, Any]:
        """
        Parse image file and optionally extract text via OCR.

        Args:
            file_path: Path to the image file.
            use_ocr: Whether to perform OCR to extract text.
            describe: Whether to generate image description (requires VisionService).

        Returns:
            Dictionary with 'text', 'metadata', 'description' keys.
        """
        file_path = Path(file_path)

        if not file_path.exists():
            raise FileNotFoundError(f"Image file not found: {file_path}")

        if file_path.suffix.lower() not in self.SUPPORTED_FORMATS:
            raise ValueError(f"Unsupported image format: {file_path.suffix}")

        logger.info(f"Parsing image: {file_path.name}, use_ocr={use_ocr}")

        try:
            from PIL import Image
            import PIL.ExifTags

            img = Image.open(file_path)

            metadata = {
                "format": img.format,
                "mode": img.mode,
                "width": img.width,
                "height": img.height,
                "file_name": file_path.name,
                "file_size": file_path.stat().st_size,
            }

            if hasattr(img, "_getexif") and img._getexif():
                exif_data = {}
                for tag, value in img._getexif().items():
                    try:
                        tag_name = PIL.ExifTags.TAGS.get(tag, tag)
                        exif_data[tag_name] = value
                    except Exception:
                        pass
                metadata["exif"] = exif_data

            result = {
                "text": "",
                "metadata": metadata,
                "description": None,
            }

            if use_ocr and self.ocr_available:
                try:
                    import pytesseract

                    ocr_text = pytesseract.image_to_string(img, lang="chi_sim+eng")
                    result["text"] = ocr_text.strip()
                    logger.info(f"OCR extracted: {len(result['text'])} chars")
                except Exception as e:
                    logger.warning(f"OCR failed: {e}")

            if describe:
                logger.info("Image description requested - use VisionService for this")

            return result

        except ImportError:
            logger.error("Pillow not installed. Install with: pip install pillow")
            raise
        except Exception as e:
            logger.error(f"Failed to parse image: {e}")
            raise

    def extract_text(self, file_path: str, language: str = "chi_sim+eng") -> str:
        """
        Extract text from image using OCR.

        Args:
            file_path: Path to the image file.
            language: OCR language code (e.g., 'chi_sim' for Chinese, 'eng' for English).

        Returns:
            Extracted text.
        """
        if not self.ocr_available:
            raise RuntimeError("OCR not available. Install pytesseract and tesseract-ocr")

        try:
            import pytesseract
            from PIL import Image

            img = Image.open(file_path)
            text = pytesseract.image_to_string(img, lang=language)

            logger.info(f"OCR extracted {len(text)} chars from image")
            return text.strip()

        except Exception as e:
            logger.error(f"OCR failed: {e}")
            raise

    def get_image_info(self, file_path: str) -> Dict[str, Any]:
        """
        Get basic image information without OCR.

        Args:
            file_path: Path to the image file.

        Returns:
            Dictionary with image info.
        """
        try:
            from PIL import Image

            img = Image.open(file_path)

            return {
                "width": img.width,
                "height": img.height,
                "format": img.format,
                "mode": img.mode,
                "file_name": Path(file_path).name,
                "file_size": Path(file_path).stat().st_size,
            }

        except Exception as e:
            logger.error(f"Failed to get image info: {e}")
            raise

    def resize_image(
        self,
        file_path: str,
        output_path: str,
        max_size: tuple[int, int] = (1920, 1080),
    ) -> str:
        """
        Resize image to fit within max_size while preserving aspect ratio.

        Args:
            file_path: Input image path.
            output_path: Output image path.
            max_size: Maximum (width, height) tuple.

        Returns:
            Path to resized image.
        """
        try:
            from PIL import Image

            img = Image.open(file_path)

            img.thumbnail(max_size, Image.Resampling.LANCZOS)

            img.save(output_path)
            logger.info(f"Image resized and saved to: {output_path}")

            return output_path

        except Exception as e:
            logger.error(f"Failed to resize image: {e}")
            raise

    @staticmethod
    def get_supported_formats() -> list[str]:
        """Get list of supported image formats."""
        return list(ImageParser.SUPPORTED_FORMATS)