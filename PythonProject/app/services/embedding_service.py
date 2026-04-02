"""Embedding Service - Text vectorization supporting OpenAI and local models.

该模块提供文本向量化功能，将人类可读的文本转换为计算机可处理的向量。
主要支持两种provider:
- OpenAI: 使用text-embedding-3-small或text-embedding-3-large模型
- Local: 使用HuggingFace本地模型（如BAAI/bge-large-zh）

向量化的核心作用:
1. 将文本转换为密集向量表示
2. 通过向量相似度实现语义检索
3. 为RAG系统提供知识库检索能力
"""

from typing import Dict, List, Optional

import numpy as np

from app.config import get_settings
from app.utils.logger import get_logger

logger = get_logger(__name__)

# Embedding模型维度映射表
EMBEDDING_DIMENSIONS: Dict[str, int] = {
    # OpenAI models
    "text-embedding-3-small": 1536,
    "text-embedding-3-large": 3072,
    "text-embedding-ada-002": 1536,
    # Local models
    "BAAI/bge-large-zh": 1024,
    "BAAI/bge-base-zh": 768,
    "BAAI/bge-small-zh": 512,
}


class EmbeddingService:
    """Text embedding service supporting OpenAI and local models."""

    def __init__(self):
        """Initialize embedding service with configuration."""
        self.settings = get_settings()
        self._client = None
        self._dimension = None
        self._init_client()

    def _init_client(self):
        """
        初始化embedding客户端，根据配置选择provider
        
        支持的provider:
        - openai: 使用OpenAI API，需要API密钥
        - local: 使用本地HuggingFace模型，无需API
        
        Raises:
            ValueError: 不支持的provider类型
            ImportError: 缺少必要的依赖库
        """
        provider = self.settings.EMBEDDING_PROVIDER.lower()

        logger.info(f"Initializing embedding client: provider={provider}")

        try:
            if provider == "openai":
                from langchain_openai import OpenAIEmbeddings

                self._client = OpenAIEmbeddings(
                    model=self.settings.EMBEDDING_MODEL,
                    api_key=self.settings.OPENAI_API_KEY,
                )
                # 根据模型名称获取对应的向量维度
                self._dimension = EMBEDDING_DIMENSIONS.get(
                    self.settings.EMBEDDING_MODEL, 1536
                )

            elif provider == "local":
                from langchain_community.embeddings import HuggingFaceEmbeddings

                # 本地模型配置
                model_kwargs = {
                    "device": "cpu",  # 使用CPU，可根据需要改为GPU
                    "encode_kwargs": {"normalize_embeddings": True},  # 归一化向量
                }

                self._client = HuggingFaceEmbeddings(
                    model=self.settings.LOCAL_EMBEDDING_MODEL,
                    model_kwargs=model_kwargs,
                )
                # 根据模型名称获取对应的向量维度
                self._dimension = EMBEDDING_DIMENSIONS.get(
                    self.settings.LOCAL_EMBEDDING_MODEL, 1024
                )

            else:
                raise ValueError(f"Unsupported embedding provider: {provider}")

            logger.info(
                f"Embedding client initialized: provider={provider}, "
                f"model={self.get_model_name()}, dimension={self._dimension}"
            )
        except ImportError as e:
            logger.error(f"Missing required dependency for {provider}: {e}")
            raise
        except Exception as e:
            logger.error(f"Failed to initialize embedding client: {e}")
            raise

    def embed_text(self, text: str) -> List[float]:
        """
        将单个文本转换为向量（嵌入式表示）
        
        这是RAG系统中的核心方法之一，用于:
        1. 将用户查询转换为向量，以便在知识库中检索
        2. 将文档片段转换为向量，以便存储到向量数据库
        
        Args:
            text: 要向量化的文本，不能为空
            
        Returns:
            List[float]: 浮点数列表，表示文本的向量表示
            
        Raises:
            ValueError: 输入文本为空
            Exception: 向量化过程出错
            
        Example:
            >>> embedding = embedding_service.embed_text("什么是勾股定理？")
            >>> print(len(embedding))  # 输出: 1536 (text-embedding-3-small)
            [0.021, -0.134, 0.056, ..., 0.089]
        """
        if not text or not text.strip():
            raise ValueError("Input text cannot be empty")

        try:
            logger.debug(f"Embedding single text: {text[:50]}...")
            embedding = self._client.embed_query(text)
            logger.debug(f"Generated embedding with dimension: {len(embedding)}")
            return embedding
        except Exception as e:
            logger.error(f"Failed to embed text: {e}")
            raise

    def embed_batch(
        self, texts: List[str], batch_size: int = 32, show_progress: bool = False
    ) -> List[List[float]]:
        """
        批量将多个文本转换为向量
        
        批量处理的优势:
        - 减少API调用次数，提高效率
        - 降低单次请求失败的影响
        - 更好地利用网络带宽
        
        Args:
            texts: 要向量化的文本列表
            batch_size: 每批处理的数量，默认32。太大可能导致内存问题
            show_progress: 是否显示进度条（需要安装tqdm）
            
        Returns:
            List[List[float]]: 二维浮点数列表，每个子列表是一个文本的向量
            
        Example:
            >>> texts = ["文本1", "文本2", "文本3"]
            >>> embeddings = embedding_service.embed_batch(texts, batch_size=32)
            >>> len(embeddings)  # 输出: 3
        """
        if not texts:
            logger.warning("Empty text list provided, returning empty result")
            return []

        try:
            logger.info(f"Embedding batch of {len(texts)} texts (batch_size={batch_size})")

            embeddings = []

            # 检查客户端是否支持批量嵌入
            if hasattr(self._client, "embed_documents"):
                if show_progress:
                    try:
                        from tqdm import tqdm
                        texts_iter = tqdm(texts, desc="Embedding texts")
                    except ImportError:
                        logger.warning("tqdm not installed, progress bar disabled")
                        texts_iter = texts
                else:
                    texts_iter = texts

                # 分批处理
                for i in range(0, len(texts_iter), batch_size):
                    batch = texts_iter[i : i + batch_size]
                    batch_embeddings = self._client.embed_documents(batch)
                    embeddings.extend(batch_embeddings)
                    
                    # 记录进度
                    if (i + batch_size) % (batch_size * 10) == 0:
                        logger.debug(f"Processed {min(i + batch_size, len(texts))}/{len(texts)} texts")
            else:
                # 降级方案：逐个处理
                logger.warning("Client doesn't support batch embedding, using single embedding")
                for text in texts:
                    emb = self._client.embed_query(text)
                    embeddings.append(emb)

            logger.info(f"Successfully embedded {len(embeddings)} texts")
            return embeddings

        except Exception as e:
            logger.error(f"Failed to embed batch: {e}")
            raise

    def get_dimension(self) -> int:
        """Get the embedding dimension for the current provider."""
        return self._dimension

    def get_provider(self) -> str:
        """Get the current embedding provider name."""
        return self.settings.EMBEDDING_PROVIDER

    def get_model_name(self) -> str:
        """Get the current embedding model name."""
        if self.settings.EMBEDDING_PROVIDER.lower() == "openai":
            return self.settings.EMBEDDING_MODEL
        else:
            return self.settings.LOCAL_EMBEDDING_MODEL