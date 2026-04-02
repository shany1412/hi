from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # 应用配置
    APP_NAME: str = "AI Teaching System"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    # LLM配置
    OPENAI_API_KEY: Optional[str] = None
    ZHIPU_API_KEY: Optional[str] = None
    QWEN_API_KEY: Optional[str] = None
    LLM_PROVIDER: str = "openai"
    LLM_MODEL: str = "gpt-4"
    
    # Embedding配置
    EMBEDDING_PROVIDER: str = "openai"
    EMBEDDING_MODEL: str = "text-embedding-3-small"
    LOCAL_EMBEDDING_MODEL: str = "BAAI/bge-large-zh"
    VECTOR_DIMENSION: int = 1536
    
    # 其他服务配置
    WHISPER_MODEL: str = "base"
    LOG_LEVEL: str = "INFO"
    
    # 数据存储路径
    DATA_DIR: str = "data"
    UPLOADS_DIR: str = "data/uploads"
    SESSIONS_DIR: str = "data/sessions"
    GENERATED_DIR: str = "data/generated"
    KNOWLEDGE_BASE_DIR: str = "data/knowledge_base"
    
    # 会话配置
    SESSION_TIMEOUT: int = 3600  # 会话超时时间（秒）
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()


def get_settings() -> Settings:
    """获取配置实例"""
    return settings