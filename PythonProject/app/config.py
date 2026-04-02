"""Configuration management using pydantic-settings."""

import os
from pathlib import Path
from typing import Optional

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from .env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )

    OPENAI_API_KEY: Optional[str] = Field(default=None, description="OpenAI API Key")
    ZHIPU_API_KEY: Optional[str] = Field(default=None, description="Zhipu AI API Key")
    QWEN_API_KEY: Optional[str] = Field(default=None, description="Alibaba Qwen API Key")

    LLM_PROVIDER: str = Field(default="openai", description="LLM provider: openai, zhipu, qwen")
    LLM_MODEL: str = Field(default="gpt-4", description="LLM model name")

    EMBEDDING_PROVIDER: str = Field(default="openai", description="Embedding provider: openai, local")
    EMBEDDING_MODEL: str = Field(default="text-embedding-3-small", description="OpenAI embedding model")
    LOCAL_EMBEDDING_MODEL: str = Field(default="BAAI/bge-large-zh", description="Local embedding model")
    VECTOR_DIMENSION: int = Field(default=1536, description="Vector dimension for embeddings")

    DATA_DIR: Path = Field(default=Path("data"), description="Base data directory")
    KNOWLEDGE_BASE_DIR: Path = Field(default=None, description="Knowledge base directory")
    UPLOAD_DIR: Path = Field(default=None, description="Upload files directory")
    SESSIONS_DIR: Path = Field(default=None, description="Session data directory")

    MAX_UPLOAD_SIZE: int = Field(default=50 * 1024 * 1024, description="Max upload file size in bytes")
    SESSION_TIMEOUT: int = Field(default=86400, description="Session timeout in seconds")

    LOG_LEVEL: str = Field(default="INFO", description="Logging level")

    WHISPER_MODEL: str = Field(default="base", description="Whisper model size")
    VISION_MODEL: str = Field(default="gpt-4o", description="Vision model for image/video analysis")

    @field_validator("LLM_PROVIDER")
    @classmethod
    def validate_llm_provider(cls, v: str) -> str:
        allowed = ["openai", "zhipu", "qwen"]
        if v.lower() not in allowed:
            raise ValueError(f"LLM_PROVIDER must be one of {allowed}")
        return v.lower()

    @field_validator("EMBEDDING_PROVIDER")
    @classmethod
    def validate_embedding_provider(cls, v: str) -> str:
        allowed = ["openai", "local"]
        if v.lower() not in allowed:
            raise ValueError(f"EMBEDDING_PROVIDER must be one of {allowed}")
        return v.lower()

    @field_validator("LOG_LEVEL")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        allowed = ["DEBUG", "INFO", "WARNING", "ERROR"]
        if v.upper() not in allowed:
            raise ValueError(f"LOG_LEVEL must be one of {allowed}")
        return v.upper()

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._setup_directories()

    def _setup_directories(self):
        """Create necessary directories if they don't exist."""
        if self.KNOWLEDGE_BASE_DIR is None:
            self.KNOWLEDGE_BASE_DIR = self.DATA_DIR / "knowledge_base"
        if self.UPLOAD_DIR is None:
            self.UPLOAD_DIR = self.DATA_DIR / "uploads"
        if self.SESSIONS_DIR is None:
            self.SESSIONS_DIR = self.DATA_DIR / "sessions"

        for dir_path in [self.DATA_DIR, self.KNOWLEDGE_BASE_DIR, self.UPLOAD_DIR, self.SESSIONS_DIR]:
            if dir_path:
                dir_path.mkdir(parents=True, exist_ok=True)

                subdirs = ["raw", "processed/chunks", "index"]
                if dir_path == self.KNOWLEDGE_BASE_DIR:
                    for subdir in subdirs:
                        (dir_path / subdir).mkdir(parents=True, exist_ok=True)

    def validate_api_keys(self) -> bool:
        """Validate that required API keys are present for the configured provider."""
        if self.LLM_PROVIDER == "openai":
            return bool(self.OPENAI_API_KEY)
        elif self.LLM_PROVIDER == "zhipu":
            return bool(self.ZHIPU_API_KEY)
        elif self.LLM_PROVIDER == "qwen":
            return bool(self.QWEN_API_KEY)
        return False


_settings: Optional[Settings] = None


def get_settings() -> Settings:
    """Get singleton settings instance."""
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings