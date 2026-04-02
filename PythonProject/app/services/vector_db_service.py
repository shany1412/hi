"""Vector DB Service - FAISS-based vector storage and retrieval.

该模块提供基于FAISS的向量数据库服务，用于存储和检索向量化的文本。

核心功能:
- 向量存储: 将文本的向量表示存储到内存索引中
- 向量检索: 根据查询向量找到最相似的文本
- 持久化: 将索引保存到磁盘，支持重新加载

FAISS (Facebook AI Similarity Search) 是一个高效的向量相似度搜索库,
适合处理大规模向量数据的检索任务。

使用场景:
- RAG系统的知识库存储
- 语义搜索的后端存储
- 相似文档推荐
"""

import os
import pickle
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import faiss
import numpy as np

from app.config import get_settings
from app.utils.logger import get_logger

logger = get_logger(__name__)


class VectorDBService:
    """
    向量数据库服务类
    
    使用FAISS作为底层引擎，提供高效的向量存储和检索能力。
    
    Attributes:
        dimension: 向量的维度，必须与embedding模型输出的维度一致
        index: FAISS索引对象
        metadata: 与向量关联的元数据列表
        
    Example:
        >>> vector_db = VectorDBService(dimension=1536)
        >>> vector_db.create_index()
        >>> vector_db.add_texts(["文本1", "文本2"], [[...], [...]])
        >>> results = vector_db.search(query_vector, top_k=5)
    """

    def __init__(self, dimension: Optional[int] = None):
        """
        初始化向量数据库服务
        
        Args:
            dimension: 向量维度。如果为None，则从配置中读取
        """
        self.settings = get_settings()
        # 确定向量维度，确保与embedding模型匹配
        self.dimension = dimension or self.settings.VECTOR_DIMENSION
        self.index: Optional[faiss.Index] = None  # FAISS索引对象
        self.metadata: List[Dict[str, Any]] = []   # 元数据存储
        logger.info(f"VectorDB service initialized with dimension={self.dimension}")

    def create_index(self, metric: str = "l2"):
        """
        创建新的FAISS索引
        
        FAISS支持多种索引类型，这里使用最简单的Flat索引(精确搜索):
        - L2: 欧氏距离，适合大多数场景
        - IP: 内积(余弦相似度)，需要先对向量做归一化
        
        Args:
            metric: 距离度量方式
                - "l2": 欧氏距离（直线距离），值越小越相似
                - "ip": 内积（点积），值越大越相似
                
        Raises:
            ValueError: 不支持的度量方式
            
        Note:
            对于生产环境的大规模数据，建议使用IVF(倒排索引)来加速搜索
        """
        if metric == "l2":
            self.index = faiss.IndexFlatL2(self.dimension)
            logger.debug("Using L2 (Euclidean) distance metric")
        elif metric == "ip":
            self.index = faiss.IndexFlatIP(self.dimension)
            logger.debug("Using IP (Inner Product) distance metric")
        else:
            raise ValueError(f"Unsupported metric: {metric}")

        self.metadata = []
        logger.info(f"Created new FAISS index with metric={metric}")

    def add_texts(
        self,
        texts: List[str],
        embeddings: List[List[float]],
        metadata: Optional[List[Dict[str, Any]]] = None,
    ) -> None:
        """
        向索引中添加文本及其向量表示
        
        这是构建知识库的核心方法，将:
        1. 原始文本内容
        2. 对应的embedding向量
        3. 附加的元数据（如来源、标题等）
        
        添加到FAISS索引中进行存储。
        
        Args:
            texts: 要添加的文本列表
            embeddings: 与文本对应的向量列表，必须与texts数量一致
            metadata: 可选的元数据列表，用于存储额外信息（如来源文件、页码等）
            
        Raises:
            ValueError: texts和embeddings数量不匹配
            
        Example:
            >>> texts = ["第一段文本", "第二段文本"]
            >>> embeddings = [[0.1, 0.2, ...], [0.3, 0.4, ...]]
            >>> metadata = [{"source": "doc1.pdf", "page": 1}, 
            ...              {"source": "doc2.pdf", "page": 5}]
            >>> vector_db.add_texts(texts, embeddings, metadata)
        """
        if not texts or not embeddings:
            logger.warning("Empty texts or embeddings provided")
            return

        if len(texts) != len(embeddings):
            raise ValueError(
                f"Number of texts ({len(texts)}) must match number of embeddings ({len(embeddings)})"
            )

        # 如果索引不存在，先创建
        if self.index is None:
            self.create_index()

        # 转换为numpy数组（FAISS要求）
        embeddings_array = np.array(embeddings, dtype=np.float32)

        # 处理单个向量的情况
        if embeddings_array.ndim == 1:
            embeddings_array = embeddings_array.reshape(1, -1)

        # 添加到FAISS索引
        self.index.add(embeddings_array)

        # 处理元数据
        if metadata is None:
            metadata = [{}] * len(texts)

        self.metadata.extend(metadata)

        logger.info(f"Added {len(texts)} vectors to index. Total: {self.index.ntotal}")

    def search(
        self, query_embedding: List[float], top_k: int = 5
    ) -> List[Dict[str, Any]]:
        """
        在向量库中搜索与查询向量最相似的文本
        
        这是RAG检索的核心方法，流程如下:
        1. 接收查询向量（由embedding_service生成）
        2. 在FAISS索引中寻找最相似的top_k个向量
        3. 返回对应的文本和元数据
        
        Args:
            query_embedding: 查询向量，通常由用户输入经embedding得到
            top_k: 返回最相似的结果数量，默认5
            
        Returns:
            List[Dict[str, Any]]: 检索结果列表，每个元素包含:
                - score: 相似度分数（距离），越小越相似（L2距离）
                - metadata: 元数据字典，包含source、text等信息
                - text: 文本内容（如果元数据中包含）
                
        Note:
            - 如果索引为空，返回空列表
            - 如果top_k大于索引中的向量数，自动调整为实际数量
        """
        if self.index is None or self.index.ntotal == 0:
            logger.warning("Index is empty, returning empty results")
            return []

        if top_k > self.index.ntotal:
            top_k = self.index.ntotal
            logger.warning(f"top_k adjusted to {top_k} (index size)")

        # 转换为numpy数组
        query_array = np.array([query_embedding], dtype=np.float32)

        # 处理单个向量的情况
        if query_array.ndim == 1:
            query_array = query_array.reshape(1, -1)

        # 执行搜索
        distances, indices = self.index.search(query_array, top_k)

        # 组装结果
        results = []
        for dist, idx in zip(distances[0], indices[0]):
            # 检查索引有效性
            if idx >= 0 and idx < len(self.metadata):
                result = {
                    "score": float(dist),  # 距离分数
                    "metadata": self.metadata[idx],
                }
                # 如果元数据中包含文本，也一并返回
                if "text" in self.metadata[idx]:
                    result["text"] = self.metadata[idx]["text"]
                results.append(result)

        logger.debug(f"Search returned {len(results)} results")
        return results

    def save_index(self, path: str) -> None:
        """
        Save the index and metadata to disk.

        Args:
            path: Path to save the index files.
        """
        if self.index is None:
            raise ValueError("No index to save")

        save_path = Path(path)
        save_path.parent.mkdir(parents=True, exist_ok=True)

        index_path = save_path.with_suffix(".index")
        metadata_path = save_path.with_suffix(".metadata")

        faiss.write_index(self.index, str(index_path))

        with open(metadata_path, "wb") as f:
            pickle.dump(self.metadata, f)

        config_path = save_path.parent / "index_config.txt"
        with open(config_path, "w") as f:
            f.write(f"dimension={self.dimension}\n")
            f.write(f"total_vectors={self.index.ntotal}\n")

        logger.info(
            f"Index saved to {index_path}, metadata saved to {metadata_path}"
        )

    def load_index(self, path: str) -> None:
        """
        Load the index and metadata from disk.

        Args:
            path: Path to load the index files from.
        """
        load_path = Path(path)

        if not load_path.exists():
            raise FileNotFoundError(f"Index file not found: {load_path}")

        index_path = load_path.with_suffix(".index")
        metadata_path = load_path.with_suffix(".metadata")

        if not index_path.exists():
            raise FileNotFoundError(f"Index file not found: {index_path}")

        self.index = faiss.read_index(str(index_path))

        if metadata_path.exists():
            with open(metadata_path, "rb") as f:
                self.metadata = pickle.load(f)
        else:
            self.metadata = []
            logger.warning(f"Metadata file not found, using empty metadata")

        self.dimension = self.index.d

        logger.info(f"Index loaded: {self.index.ntotal} vectors, dimension={self.dimension}")

    def get_index_size(self) -> int:
        """Get the number of vectors in the index."""
        if self.index is None:
            return 0
        return self.index.ntotal

    def clear(self) -> None:
        """Clear all data from the index."""
        if self.index is not None:
            self.index.reset()
        self.metadata = []
        logger.info("Index cleared")

    def is_empty(self) -> bool:
        """Check if the index is empty."""
        return self.index is None or self.index.ntotal == 0