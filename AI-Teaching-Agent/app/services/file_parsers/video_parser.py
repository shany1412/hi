"""Video Parser - Extract frames and generate descriptions from videos."""

from pathlib import Path
from typing import Any, Dict, List, Optional

from app.utils.logger import get_logger

logger = get_logger(__name__)


class VideoParser:
    """Parser for video files with frame extraction capability."""

    SUPPORTED_FORMATS = {".mp4", ".avi", ".mov", ".mkv", ".webm", ".flv"}

    def __init__(self):
        """Initialize Video parser."""
        self._cv2_available = None

    @property
    def cv2_available(self) -> bool:
        """Check if OpenCV is available."""
        if self._cv2_available is None:
            try:
                import cv2
                self._cv2_available = True
            except ImportError:
                self._cv2_available = False
        return self._cv2_available

    def parse(
        self,
        file_path: str,
        extract_frames: bool = True,
        frame_interval: int = 30,
        max_frames: int = 10,
    ) -> Dict[str, Any]:
        """
        Parse video file and optionally extract key frames.

        Args:
            file_path: Path to the video file.
            extract_frames: Whether to extract key frames.
            frame_interval: Interval between frames in seconds.
            max_frames: Maximum number of frames to extract.

        Returns:
            Dictionary with 'metadata', 'frames', 'text' keys.
        """
        file_path = Path(file_path)

        if not file_path.exists():
            raise FileNotFoundError(f"Video file not found: {file_path}")

        if file_path.suffix.lower() not in self.SUPPORTED_FORMATS:
            raise ValueError(f"Unsupported video format: {file_path.suffix}")

        logger.info(f"Parsing video: {file_path.name}, extract_frames={extract_frames}")

        if not self.cv2_available:
            raise RuntimeError("OpenCV not available. Install with: pip install opencv-python")

        try:
            import cv2

            cap = cv2.VideoCapture(str(file_path))

            if not cap.isOpened():
                raise ValueError(f"Cannot open video file: {file_path}")

            fps = cap.get(cv2.CAP_PROP_FPS)
            frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            duration = frame_count / fps if fps > 0 else 0

            metadata = {
                "fps": fps,
                "frame_count": frame_count,
                "width": width,
                "height": height,
                "duration_seconds": duration,
                "file_name": file_path.name,
                "file_size": file_path.stat().st_size,
                "format": file_path.suffix.lower(),
            }

            frames = []

            if extract_frames:
                frame_interval_frames = int(fps * frame_interval)
                frame_idx = 0
                saved_count = 0

                while saved_count < max_frames:
                    cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
                    ret, frame = cap.read()

                    if not ret:
                        break

                    timestamp = frame_idx / fps if fps > 0 else 0

                    frames.append({
                        "frame_number": frame_idx,
                        "timestamp_seconds": timestamp,
                        "frame_data": frame,
                    })

                    saved_count += 1
                    frame_idx += frame_interval_frames

                    if frame_idx >= frame_count:
                        break

            cap.release()

            frame_descriptions = []
            if frames:
                for frame_info in frames:
                    description = f"第 {frame_info['frame_number'] + 1} 帧，"
                    description += f"时间戳: {frame_info['timestamp_seconds']:.2f}秒"
                    frame_descriptions.append(description)

            result = {
                "metadata": metadata,
                "frames": frames,
                "text": "\n".join(frame_descriptions),
            }

            logger.info(
                f"Video parsed: duration={duration:.1f}s, "
                f"extracted {len(frames)} frames"
            )
            return result

        except ImportError:
            logger.error("OpenCV not installed. Install with: pip install opencv-python")
            raise
        except Exception as e:
            logger.error(f"Failed to parse video: {e}")
            raise

    def extract_frames(
        self,
        file_path: str,
        output_dir: str,
        frame_interval: int = 1,
        max_frames: Optional[int] = None,
    ) -> List[str]:
        """
        Extract frames from video and save as images.

        Args:
            file_path: Path to the video file.
            output_dir: Directory to save extracted frames.
            frame_interval: Extract one frame every N frames.
            max_frames: Maximum number of frames to extract.

        Returns:
            List of paths to saved frame images.
        """
        if not self.cv2_available:
            raise RuntimeError("OpenCV not available")

        try:
            import cv2

            output_path = Path(output_dir)
            output_path.mkdir(parents=True, exist_ok=True)

            cap = cv2.VideoCapture(str(file_path))

            if not cap.isOpened():
                raise ValueError(f"Cannot open video: {file_path}")

            fps = cap.get(cv2.CAP_PROP_FPS)
            frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

            saved_frames = []
            frame_idx = 0
            saved_count = 0

            while True:
                ret, frame = cap.read()

                if not ret:
                    break

                if frame_idx % frame_interval == 0:
                    timestamp = frame_idx / fps if fps > 0 else 0
                    output_file = output_path / f"frame_{saved_count:04d}.jpg"

                    cv2.imwrite(str(output_file), frame)
                    saved_frames.append(str(output_file))

                    saved_count += 1

                    if max_frames and saved_count >= max_frames:
                        break

                frame_idx += 1

            cap.release()

            logger.info(f"Extracted {len(saved_frames)} frames to {output_dir}")
            return saved_frames

        except Exception as e:
            logger.error(f"Failed to extract frames: {e}")
            raise

    def get_video_info(self, file_path: str) -> Dict[str, Any]:
        """
        Get video metadata without frame extraction.

        Args:
            file_path: Path to the video file.

        Returns:
            Dictionary with video information.
        """
        try:
            import cv2

            cap = cv2.VideoCapture(str(file_path))

            if not cap.isOpened():
                raise ValueError(f"Cannot open video: {file_path}")

            fps = cap.get(cv2.CAP_PROP_FPS)
            frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

            cap.release()

            return {
                "fps": fps,
                "frame_count": frame_count,
                "width": width,
                "height": height,
                "duration_seconds": frame_count / fps if fps > 0 else 0,
                "file_name": Path(file_path).name,
                "file_size": Path(file_path).stat().st_size,
            }

        except Exception as e:
            logger.error(f"Failed to get video info: {e}")
            raise

    @staticmethod
    def get_supported_formats() -> list[str]:
        """Get list of supported video formats."""
        return list(VideoParser.SUPPORTED_FORMATS)