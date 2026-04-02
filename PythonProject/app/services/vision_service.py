"""Vision Service - Image and video understanding using multimodal models."""

from pathlib import Path
from typing import Any, Dict, List, Optional

from app.config import get_settings
from app.services.llm_service import LLMService
from app.utils.logger import get_logger

logger = get_logger(__name__)


class VisionService:
    """Service for image and video understanding using multimodal models."""

    def __init__(self):
        """Initialize Vision service."""
        self.settings = get_settings()
        self.llm_service = LLMService()
        self.vision_model = self.settings.VISION_MODEL
        logger.info(f"Vision service initialized with model: {self.vision_model}")

    def describe_image(
        self,
        image_path: str,
        prompt: Optional[str] = None,
    ) -> str:
        """
        Generate description for an image.

        Args:
            image_path: Path to the image file.
            prompt: Optional custom prompt for the vision model.

        Returns:
            Text description of the image.
        """
        file_path = Path(image_path)

        if not file_path.exists():
            raise FileNotFoundError(f"Image file not found: {image_path}")

        default_prompt = (
            "请详细描述这张图片的内容，包括主要对象、场景、颜色、 "
            "文字信息（如果有）等。如果这是教学相关的图片，请特别关注 "
            "其教育意义和教学价值。"
        )

        description_prompt = prompt or default_prompt

        logger.info(f"Generating description for image: {file_path.name}")

        try:
            description = self._call_vision_model(str(file_path), description_prompt)
            logger.info(f"Image description generated: {len(description)} chars")
            return description
        except Exception as e:
            logger.error(f"Failed to describe image: {e}")
            raise

    def describe_video(
        self,
        video_path: str,
        interval: int = 30,
        prompt: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """
        Extract key frames from video and generate descriptions.

        Args:
            video_path: Path to the video file.
            interval: Interval in seconds between key frames.
            prompt: Optional custom prompt for frame description.

        Returns:
            List of dicts with 'timestamp' and 'description' keys.
        """
        file_path = Path(video_path)

        if not file_path.exists():
            raise FileNotFoundError(f"Video file not found: {video_path}")

        logger.info(f"Extracting key frames from video: {file_path.name}, interval={interval}s")

        try:
            frames = self._extract_frames(str(file_path), interval)
            logger.info(f"Extracted {len(frames)} key frames")

            descriptions = []
            for frame_info in frames:
                try:
                    description = self._call_vision_model(
                        frame_info["frame_path"],
                        prompt or "描述这张图片的内容",
                    )
                    descriptions.append({
                        "timestamp": frame_info["timestamp"],
                        "description": description,
                    })
                except Exception as e:
                    logger.warning(f"Failed to describe frame at {frame_info['timestamp']}s: {e}")
                    descriptions.append({
                        "timestamp": frame_info["timestamp"],
                        "description": "",
                    })

            self._cleanup_frames(frames)

            logger.info(f"Video description completed: {len(descriptions)} frames described")
            return descriptions

        except Exception as e:
            logger.error(f"Failed to describe video: {e}")
            raise

    def _call_vision_model(self, image_path: str, prompt: str) -> str:
        """
        Call vision model to analyze image.

        Args:
            image_path: Path to the image file.
            prompt: Prompt for the model.

        Returns:
            Model's response text.
        """
        import base64
        from pathlib import Path

        image_file = Path(image_path)
        with open(image_file, "rb") as f:
            image_data = base64.b64encode(f.read()).decode("utf-8")

        mime_type = self._get_mime_type(image_file.suffix)

        messages = [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:{mime_type};base64,{image_data}"
                        },
                    },
                ],
            }
        ]

        try:
            response = self.llm_service.chat(messages)
            return response
        except Exception as e:
            logger.error(f"Vision model call failed: {e}")
            raise

    def _extract_frames(self, video_path: str, interval: int) -> List[Dict[str, Any]]:
        """
        Extract key frames from video.

        Args:
            video_path: Path to video file.
            interval: Interval between frames in seconds.

        Returns:
            List of dicts with frame info.
        """
        import cv2
        import tempfile
        from pathlib import Path

        frames = []
        temp_dir = Path(tempfile.mkdtemp())

        cap = cv2.VideoCapture(video_path)

        if not cap.isOpened():
            raise ValueError(f"Cannot open video file: {video_path}")

        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration = total_frames / fps if fps > 0 else 0

        frame_interval = int(fps * interval)

        frame_count = 0
        saved_count = 0

        while True:
            ret, frame = cap.read()
            if not ret:
                break

            if frame_count % frame_interval == 0:
                timestamp = frame_count / fps
                frame_path = temp_dir / f"frame_{saved_count:04d}.jpg"
                cv2.imwrite(str(frame_path), frame)
                frames.append({
                    "frame_path": str(frame_path),
                    "timestamp": timestamp,
                })
                saved_count += 1

            frame_count += 1

        cap.release()

        logger.info(f"Extracted {len(frames)} frames from {duration:.1f}s video")
        return frames

    def _cleanup_frames(self, frames: List[Dict[str, Any]]) -> None:
        """Clean up temporary frame files."""
        from pathlib import Path

        for frame_info in frames:
            frame_path = Path(frame_info["frame_path"])
            if frame_path.exists():
                try:
                    frame_path.unlink()
                except Exception as e:
                    logger.warning(f"Failed to delete temp frame: {e}")

        if frames:
            temp_dir = Path(frames[0]["frame_path"]).parent
            try:
                temp_dir.rmdir()
            except Exception:
                pass

    @staticmethod
    def _get_mime_type(extension: str) -> str:
        """Get MIME type from file extension."""
        mime_types = {
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".png": "image/png",
            ".gif": "image/gif",
            ".webp": "image/webp",
            ".bmp": "image/bmp",
        }
        return mime_types.get(extension.lower(), "image/jpeg")

    @staticmethod
    def get_supported_image_formats() -> list[str]:
        """Get list of supported image formats."""
        return ["jpg", "jpeg", "png", "gif", "webp", "bmp"]

    @staticmethod
    def get_supported_video_formats() -> list[str]:
        """Get list of supported video formats."""
        return ["mp4", "avi", "mov", "mkv", "webm"]