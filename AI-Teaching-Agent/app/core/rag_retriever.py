"""RAG Retriever - Knowledge base retrieval with RAG capabilities.

RAG (Retrieval Augmented Generation) 检索器模块，封装了完整的知识库检索流程。

核心功能:
1. 知识检索: 根据用户查询，在知识库中查找相关内容
2. 向量匹配: 自动将查询转换为向量并匹配
3. 上下文构建: 将检索结果格式化为LLM可用的上下文

工作流程:
用户查询 → 向量化 → FAISS检索 → 返回结果

该模块是AI教学系统的核心，负责:
- 从知识库中获取与用户问题相关的教学资料
- 为LLM提供准确的参考资料
- 支持动态添加新知识
"""

from pathlib import Path
from typing import Any, Dict, List, Optional

from app.config import get_settings
from app.services.embedding_service import EmbeddingService
from app.services.vector_db_service import VectorDBService
from app.utils.logger import get_logger

logger = get_logger(__name__)


class RAGRetriever:
    """
    RAG (检索增强生成) 检索器
    
    封装了知识库检索的完整流程，整合了embedding和vector_db服务。
    
    主要功能:
    - 自动加载已有的向量索引
    - 将用户查询向量化并检索
    - 返回格式化的检索结果
    
    Attributes:
        embedding_service: 文本向量化服务
        vector_db: 向量数据库服务
        kb_dir: 知识库目录路径
        
    Example:
        >>> retriever = RAGRetriever()
        >>> results = retriever.retrieve("什么是勾股定理？", top_k=3)
        >>> context = retriever.retrieve_with_context("什么是勾股定理？")
    """

    def __init__(
        self,
        knowledge_base_dir: Optional[Path] = None,
        auto_load: bool = True,
    ):
        """
        初始化RAG检索器
        
        Args:
            knowledge_base_dir: 知识库目录路径，默认从配置读取
            auto_load: 是否自动加载已有的索引文件
        """
        self.settings = get_settings()
        self.embedding_service = EmbeddingService()
        self.vector_db = VectorDBService()

        if knowledge_base_dir:
            self.kb_dir = Path(knowledge_base_dir)
        else:
            self.kb_dir = self.settings.KNOWLEDGE_BASE_DIR

        # 索引文件路径
        self.index_file = self.kb_dir / "index" / "knowledge_base"

        # 自动加载已有索引
        if auto_load:
            self._load_index()

        logger.info(f"RAGRetriever initialized. KB dir: {self.kb_dir}")

    def _load_index(self):
        """
        加载已有的向量索引
        
        从磁盘加载预构建的FAISS索引，用于快速启动检索。
        如果索引不存在或加载失败，会创建新的空索引。
        """
        if self.index_file.with_suffix(".index").exists():
            try:
                self.vector_db.load_index(str(self.index_file))
                logger.info(f"Loaded existing index: {self.vector_db.get_index_size()} vectors")
            except Exception as e:
                logger.warning(f"Failed to load index: {e}. Starting with empty index.")

    def retrieve(
        self,
        query: str,
        top_k: int = 5,
        min_score: Optional[float] = None,
    ) -> List[Dict[str, Any]]:
        """
        检索与查询相关的知识
        
        这是RAG系统的核心方法，执行以下步骤:
        1. 将用户查询转换为向量（通过embedding_service）
        2. 在向量数据库中搜索最相似的top_k个结果
        3. 可选：过滤低于最小分数阈值的结果
        
        Args:
            query: 用户查询文本
            top_k: 返回最相似结果的数量，默认5
            min_score: 可选的最小相似度分数阈值，低于此分数的结果会被过滤
            
        Returns:
            List[Dict[str, Any]]: 检索结果列表，每个元素包含:
                - text: 文本内容
                - score: 相似度分数
                - metadata: 元数据（如来源、页码等）
                
        Raises:
            ValueError: 查询为空
            
        Example:
            >>> results = retriever.retrieve("勾股定理的应用", top_k=3)
            >>> for r in results:
            ...     print(f"来源: {r['metadata']['source']}")
            ...     print(f"内容: {r['text'][:100]}...")
        """
        if not query or not query.strip():
            raise ValueError("Query cannot be empty")

        logger.info(f"Retrieving knowledge for: {query[:50]}...")

        try:
            query_embedding = self.embedding_service.embed_text(query)

            results = self.vector_db.search(query_embedding, top_k)

            if min_score is not None:
                results = [r for r in results if r.get("score", float("inf")) >= min_score]

            logger.info(f"Retrieved {len(results)} results")
            return results

        except Exception as e:
            logger.error(f"Retrieval failed: {e}")
            raise

    def retrieve_with_context(
        self,
        query: str,
        top_k: int = 5,
        min_score: Optional[float] = None,
    ) -> str:
        """
        检索知识并返回格式化的上下文字符串
        
        与retrieve()方法不同，这个方法直接将检索结果格式化为
        LLM可以直接使用的上下文字符串。
        
        格式如下:
        [1] 来源: filename.pdf
        文本内容...
        
        [2] 来源: doc.docx  
        文本内容...
        
        Args:
            query: 用户查询文本
            top_k: 返回最相似结果的数量
            min_score: 可选的最小分数阈值
            
        Returns:
            str: 格式化后的上下文字符串，每个结果前有编号和来源标注
            
        Example:
            >>> context = retriever.retrieve_with_context("勾股定理")
            >>> print(context)
            [1] 来源: 数学教材.pdf
            勾股定理是直角三角形中...
            
            [2] 来源: 教案.docx
            教学目标：理解勾股定理...
        """
        results = self.retrieve(query, top_k, min_score)

        if not results:
            logger.info("No results found for query")
            return ""

        # 格式化检索结果
        context_parts = []
        for i, result in enumerate(results, 1):
            text = result.get("text", "")
            source = result.get("metadata", {}).get("source", "未知来源")
            # 添加编号和来源
            context_parts.append(f"[{i}] 来源: {source}\n{text}")

        # 用双换行符分隔不同来源
        context = "\n\n".join(context_parts)
        logger.info(f"Built context: {len(context)} chars from {len(results)} sources")
        return context

    def add_to_knowledge_base(
        self,
        text: str,
        source: str,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        """
        Add a single text to the knowledge base.

        Args:
            text: Text content to add.
            source: Source identifier (e.g., filename).
            metadata: Additional metadata.
        """
        if not text or not text.strip():
            raise ValueError("Text cannot be empty")

        logger.info(f"Adding to knowledge base: {source}")

        try:
            embedding = self.embedding_service.embed_text(text)

            meta = metadata or {}
            meta["source"] = source
            meta["text"] = text

            self.vector_db.add_texts(
                texts=[text],
                embeddings=[embedding],
                metadata=[meta],
            )

            logger.info("Text added to knowledge base")

        except Exception as e:
            logger.error(f"Failed to add to knowledge base: {e}")
            raise

    def add_batch_to_knowledge_base(
        self,
        texts: List[str],
        sources: List[str],
        metadata_list: Optional[List[Dict[str, Any]]] = None,
    ) -> None:
        """
        Add multiple texts to the knowledge base.

        Args:
            texts: List of text contents.
            sources: List of source identifiers.
            metadata_list: Optional list of metadata dicts.
        """
        if not texts or not sources:
            raise ValueError("Texts and sources cannot be empty")

        if len(texts) != len(sources):
            raise ValueError("Number of texts must match number of sources")

        logger.info(f"Adding {len(texts)} texts to knowledge base")

        try:
            embeddings = self.embedding_service.embed_batch(texts)

            metadata = []
            for i, (text, source) in enumerate(zip(texts, sources)):
                meta = metadata_list[i] if metadata_list else {}
                meta["source"] = source
                meta["text"] = text
                metadata.append(meta)

            self.vector_db.add_texts(texts=texts, embeddings=embeddings, metadata=metadata)

            logger.info(f"Added {len(texts)} texts to knowledge base")

        except Exception as e:
            logger.error(f"Failed to add batch to knowledge base: {e}")
            raise

    def save_index(self, path: Optional[str] = None) -> None:
        """
        Save the current index to disk.

        Args:
            path: Optional custom path. If None, uses default index file.
        """
        save_path = path or str(self.index_file)

        logger.info(f"Saving index to: {save_path}")

        try:
            self.vector_db.save_index(save_path)
            logger.info(f"Index saved: {self.vector_db.get_index_size()} vectors")
        except Exception as e:
            logger.error(f"Failed to save index: {e}")
            raise

    def get_index_size(self) -> int:
        """Get the number of vectors in the index."""
        return self.vector_db.get_index_size()

    def clear_knowledge_base(self) -> None:
        """Clear all data from the knowledge base."""
        logger.warning("Clearing knowledge base")
        self.vector_db.clear()
        logger.info("Knowledge base cleared")

    def is_ready(self) -> bool:
        """Check if the retriever is ready (has index and can retrieve)."""
        return not self.vector_db.is_empty()