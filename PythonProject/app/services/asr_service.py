"""ASR Service - Speech-to-text using Whisper."""

import os
from pathlib import Path
from typing import Optional

from app.config import get_settings
from app.utils.logger import get_logger

logger = get_logger(__name__)


class ASRService:
    """Speech recognition service using OpenAI Whisper."""

    def __init__(self):
        """Initialize ASR service with configuration."""
        self.settings = get_settings()
        self._model = None
        self._use_api = False

    def _load_model(self):
        """Load Whisper model for local inference."""
        if self._model is not None:
            return

        try:
            import whisper

            model_name = self.settings.WHISPER_MODEL
            logger.info(f"Loading Whisper model: {model_name}")
            self._model = whisper.load_model(model_name)
            logger.info(f"Whisper model '{model_name}' loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load Whisper model: {e}")
            raise

    def transcribe(
        self,
        audio_file_path: str,
        language: Optional[str] = None,
        use_api: Optional[bool] = None,
    ) -> str:
        """
        Transcribe audio file to text.

        Args:
            audio_file_path: Path to the audio file.
            language: Language code (e.g., 'zh', 'en'). If None, auto-detect.
            use_api: If True, use OpenAI Whisper API. If False, use local model.
                    If None, use API if API key is available.

        Returns:
            Transcribed text.
        """
        file_path = Path(audio_file_path)

        if not file_path.exists():
            raise FileNotFoundError(f"Audio file not found: {audio_file_path}")

        if use_api is None:
            self._use_api = bool(self.settings.OPENAI_API_KEY)
        else:
            self._use_api = use_api

        logger.info(f"Transcribing audio: {file_path.name}, use_api={self._use_api}")

        try:
            if self._use_api:
                return self._transcribe_api(file_path, language)
            else:
                return self._transcribe_local(file_path, language)
        except Exception as e:
            logger.error(f"Transcription failed: {e}")
            raise

    def _transcribe_api(self, file_path: Path, language: Optional[str]) -> str:
        """Transcribe using OpenAI Whisper API."""
        try:
            from openai import OpenAI

            client = OpenAI(api_key=self.settings.OPENAI_API_KEY)

            with open(file_path, "rb") as audio_file:
                response = client.audio.transcriptions.create(
                    model="whisper-1",
                    file=audio_file,
                    language=language,
                    response_format="text",
                )

            text = response.strip() if hasattr(response, "strip") else str(response)
            logger.info(f"API transcription completed: {len(text)} chars")
            return text

        except Exception as e:
            logger.error(f"API transcription failed: {e}")
            raise

    def _transcribe_local(self, file_path: Path, language: Optional[str]) -> str:
        """Transcribe using local Whisper model."""
        self._load_model()

        import whisper

        options = {"task": "transcribe", "verbose": False}
        if language:
            options["language"] = language

        logger.info(f"Running local transcription with Whisper")

        result = self._model.transcribe(str(file_path), **options)

        text = result["text"].strip()
        logger.info(f"Local transcription completed: {len(text)} chars")
        return text

    def transcribe_batch(
        self,
        audio_files: list[str],
        language: Optional[str] = None,
    ) -> list[str]:
        """
        Transcribe multiple audio files.

        Args:
            audio_files: List of paths to audio files.
            language: Language code for all files.

        Returns:
            List of transcribed texts.
        """
        results = []
        for audio_file in audio_files:
            try:
                text = self.transcribe(audio_file, language)
                results.append(text)
            except Exception as e:
                logger.error(f"Failed to transcribe {audio_file}: {e}")
                results.append("")

        return results

    @staticmethod
    def get_supported_formats() -> list[str]:
        """Get list of supported audio formats."""
        return ["wav", "mp3", "m4a", "flac", "ogg", "webm"]