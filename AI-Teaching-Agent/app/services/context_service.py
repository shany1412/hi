"""Context Service - Multi-turn conversation context management."""

import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional

from app.config import get_settings
from app.utils.logger import get_logger

logger = get_logger(__name__)


class ContextService:
    """Service for managing multi-turn conversation context."""

    def __init__(self):
        """Initialize Context service."""
        self.settings = get_settings()
        self.sessions_dir = Path(self.settings.SESSIONS_DIR)
        self.session_timeout = self.settings.SESSION_TIMEOUT
        self.sessions_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"Context service initialized. Sessions dir: {self.sessions_dir}")

    def _get_session_path(self, session_id: str) -> Path:
        """Get the file path for a session."""
        return self.sessions_dir / f"{session_id}.json"

    def _is_session_valid(self, session_data: Dict[str, Any]) -> bool:
        """Check if session is still valid (not expired)."""
        if not session_data:
            return False

        last_updated = session_data.get("last_updated")
        if not last_updated:
            return False

        try:
            update_time = datetime.fromisoformat(last_updated)
            elapsed = datetime.now() - update_time
            return elapsed.total_seconds() < self.session_timeout
        except (ValueError, TypeError):
            return False

    def save_context(
        self,
        session_id: str,
        messages: List[Dict[str, str]],
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        """
        Save conversation context for a session.

        Args:
            session_id: Unique session identifier.
            messages: List of message dicts with 'role' and 'content' keys.
            metadata: Optional additional metadata to store.
        """
        if not session_id:
            raise ValueError("session_id cannot be empty")

        session_path = self._get_session_path(session_id)

        session_data = {
            "session_id": session_id,
            "messages": messages,
            "metadata": metadata or {},
            "created_at": datetime.now().isoformat(),
            "last_updated": datetime.now().isoformat(),
        }

        with open(session_path, "w", encoding="utf-8") as f:
            json.dump(session_data, f, ensure_ascii=False, indent=2)

        logger.info(f"Saved context for session: {session_id}, messages: {len(messages)}")

    def get_context(
        self,
        session_id: str,
        include_expired: bool = False,
    ) -> List[Dict[str, str]]:
        """
        Get conversation history for a session.

        Args:
            session_id: Unique session identifier.
            include_expired: If True, return expired sessions too.

        Returns:
            List of message dicts.
        """
        session_path = self._get_session_path(session_id)

        if not session_path.exists():
            logger.debug(f"Session not found: {session_id}")
            return []

        try:
            with open(session_path, "r", encoding="utf-8") as f:
                session_data = json.load(f)

            if not include_expired and not self._is_session_valid(session_data):
                logger.info(f"Session expired: {session_id}")
                return []

            messages = session_data.get("messages", [])
            logger.debug(f"Retrieved {len(messages)} messages for session: {session_id}")
            return messages

        except (json.JSONDecodeError, IOError) as e:
            logger.error(f"Failed to load session {session_id}: {e}")
            return []

    def update_context(
        self,
        session_id: str,
        new_messages: List[Dict[str, str]],
    ) -> None:
        """
        Append new messages to existing conversation.

        Args:
            session_id: Unique session identifier.
            new_messages: List of new message dicts to append.
        """
        if not session_id:
            raise ValueError("session_id cannot be empty")

        if not new_messages:
            logger.warning("No new messages to update")
            return

        existing_messages = self.get_context(session_id, include_expired=True)

        if existing_messages:
            existing_messages.extend(new_messages)
            self.save_context(session_id, existing_messages)
        else:
            self.save_context(session_id, new_messages)

        logger.info(f"Updated session {session_id} with {len(new_messages)} new messages")

    def clear_context(self, session_id: str) -> bool:
        """
        Delete conversation context for a session.

        Args:
            session_id: Unique session identifier.

        Returns:
            True if session was deleted, False if it didn't exist.
        """
        session_path = self._get_session_path(session_id)

        if not session_path.exists():
            logger.debug(f"Session file not found: {session_id}")
            return False

        try:
            session_path.unlink()
            logger.info(f"Cleared session: {session_id}")
            return True
        except IOError as e:
            logger.error(f"Failed to delete session {session_id}: {e}")
            return False

    def list_sessions(self, include_expired: bool = False) -> List[Dict[str, Any]]:
        """
        List all sessions.

        Args:
            include_expired: If True, include expired sessions.

        Returns:
            List of session info dicts.
        """
        sessions = []

        if not self.sessions_dir.exists():
            return sessions

        for session_file in self.sessions_dir.glob("*.json"):
            session_id = session_file.stem

            try:
                with open(session_file, "r", encoding="utf-8") as f:
                    session_data = json.load(f)

                if not include_expired and not self._is_session_valid(session_data):
                    continue

                sessions.append({
                    "session_id": session_id,
                    "message_count": len(session_data.get("messages", [])),
                    "created_at": session_data.get("created_at"),
                    "last_updated": session_data.get("last_updated"),
                    "metadata": session_data.get("metadata", {}),
                })
            except (json.JSONDecodeError, IOError) as e:
                logger.warning(f"Failed to read session file {session_file}: {e}")

        sessions.sort(key=lambda x: x.get("last_updated", ""), reverse=True)
        logger.debug(f"Listed {len(sessions)} sessions")
        return sessions

    def cleanup_expired_sessions(self) -> int:
        """
        Remove all expired sessions.

        Returns:
            Number of sessions removed.
        """
        count = 0

        for session_file in self.sessions_dir.glob("*.json"):
            try:
                with open(session_file, "r", encoding="utf-8") as f:
                    session_data = json.load(f)

                if not self._is_session_valid(session_data):
                    session_file.unlink()
                    count += 1
            except (json.JSONDecodeError, IOError):
                pass

        if count > 0:
            logger.info(f"Cleaned up {count} expired sessions")

        return count

    def get_session_info(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Get metadata about a session without loading all messages.

        Args:
            session_id: Unique session identifier.

        Returns:
            Session info dict or None if not found.
        """
        session_path = self._get_session_path(session_id)

        if not session_path.exists():
            return None

        try:
            with open(session_path, "r", encoding="utf-8") as f:
                session_data = json.load(f)

            return {
                "session_id": session_id,
                "message_count": len(session_data.get("messages", [])),
                "created_at": session_data.get("created_at"),
                "last_updated": session_data.get("last_updated"),
                "is_valid": self._is_session_valid(session_data),
                "metadata": session_data.get("metadata", {}),
            }
        except (json.JSONDecodeError, IOError) as e:
            logger.error(f"Failed to get session info: {e}")
            return None