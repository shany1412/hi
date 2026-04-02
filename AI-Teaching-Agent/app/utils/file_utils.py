"""File utilities for handling uploads and temporary files."""

import shutil
from pathlib import Path
from typing import Optional, List

from app.config import get_settings
from app.utils.logger import get_logger

logger = get_logger(__name__)


class FileUtils:
    """Utilities for file operations."""

    ALLOWED_EXTENSIONS = {
        "document": {".pdf", ".docx", ".doc", ".pptx", ".ppt"},
        "image": {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".tiff"},
        "video": {".mp4", ".avi", ".mov", ".mkv", ".webm", ".flv"},
        "audio": {".wav", ".mp3", ".m4a", ".flac", ".ogg"},
    }

    @staticmethod
    def save_upload_file(
        file_content: bytes,
        session_id: str,
        filename: str,
    ) -> Path:
        """
        Save an uploaded file to the upload directory.

        Args:
            file_content: File content as bytes.
            session_id: Session identifier for isolation.
            filename: Original filename.

        Returns:
            Path to saved file.
        """
        settings = get_settings()

        session_dir = settings.UPLOAD_DIR / session_id
        session_dir.mkdir(parents=True, exist_ok=True)

        safe_filename = Path(filename).name
        file_path = session_dir / safe_filename

        with open(file_path, "wb") as f:
            f.write(file_content)

        logger.info(f"File saved: {file_path}")
        return file_path

    @staticmethod
    def delete_temp_files(session_id: str) -> int:
        """
        Delete all temporary files for a session.

        Args:
            session_id: Session identifier.

        Returns:
            Number of files deleted.
        """
        settings = get_settings()

        session_dir = settings.UPLOAD_DIR / session_id

        if not session_dir.exists():
            logger.debug(f"Session directory does not exist: {session_id}")
            return 0

        count = 0
        try:
            shutil.rmtree(session_dir)
            count = len(list(session_dir.glob("*"))) if session_dir.exists() else 0
            logger.info(f"Deleted temp files for session: {session_id}")
        except Exception as e:
            logger.error(f"Failed to delete temp files: {e}")

        return count

    @staticmethod
    def get_file_extension(filename: str) -> str:
        """
        Get the file extension from filename.

        Args:
            filename: Name of the file.

        Returns:
            File extension including the dot (e.g., '.pdf').
        """
        return Path(filename).suffix.lower()

    @staticmethod
    def is_allowed_file(
        filename: str,
        allowed_extensions: Optional[set] = None,
    ) -> bool:
        """
        Check if file extension is allowed.

        Args:
            filename: Name of the file.
            allowed_extensions: Set of allowed extensions.
                            If None, uses default extensions.

        Returns:
            True if allowed, False otherwise.
        """
        ext = FileUtils.get_file_extension(filename)

        if allowed_extensions is None:
            all_extensions = set()
            for ext_set in FileUtils.ALLOWED_EXTENSIONS.values():
                all_extensions.update(ext_set)
            allowed_extensions = all_extensions

        return ext in allowed_extensions

    @staticmethod
    def get_file_category(filename: str) -> Optional[str]:
        """
        Get the category of a file based on its extension.

        Args:
            filename: Name of the file.

        Returns:
            Category name (document, image, video, audio) or None.
        """
        ext = FileUtils.get_file_extension(filename)

        for category, extensions in FileUtils.ALLOWED_EXTENSIONS.items():
            if ext in extensions:
                return category

        return None

    @staticmethod
    def ensure_directory(path: Path) -> Path:
        """
        Ensure a directory exists, create if it doesn't.

        Args:
            path: Directory path.

        Returns:
            Path to the directory.
        """
        path.mkdir(parents=True, exist_ok=True)
        return path

    @staticmethod
    def list_session_files(session_id: str) -> List[Path]:
        """
        List all files for a session.

        Args:
            session_id: Session identifier.

        Returns:
            List of file paths.
        """
        settings = get_settings()

        session_dir = settings.UPLOAD_DIR / session_id

        if not session_dir.exists():
            return []

        files = []
        for file_path in session_dir.iterdir():
            if file_path.is_file():
                files.append(file_path)

        return files

    @staticmethod
    def get_file_size(file_path: Path) -> int:
        """
        Get file size in bytes.

        Args:
            file_path: Path to the file.

        Returns:
            File size in bytes.
        """
        if not file_path.exists():
            return 0

        return file_path.stat().st_size

    @staticmethod
    def format_file_size(size_bytes: int) -> str:
        """
        Format file size to human readable string.

        Args:
            size_bytes: Size in bytes.

        Returns:
            Formatted size string (e.g., '1.5 MB').
        """
        for unit in ["B", "KB", "MB", "GB", "TB"]:
            if size_bytes < 1024.0:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024.0

        return f"{size_bytes:.1f} PB"