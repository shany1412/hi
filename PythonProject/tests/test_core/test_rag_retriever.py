"""Tests for RAG Retriever."""

import pytest
from unittest.mock import Mock, patch, MagicMock
import numpy as np


class TestRAGRetriever:
    """Test cases for RAGRetriever."""

    def test_rag_retriever_initialization(self):
        """Test RAG retriever can be initialized."""
        with patch("app.core.rag_retriever.get_settings") as mock_settings:
            mock_settings.return_value.KNOWLEDGE_BASE_DIR = MagicMock()
            mock_settings.return_value.KNOWLEDGE_BASE_DIR.__truediv__ = Mock(
                return_value=MagicMock()
            )

            with patch("app.core.rag_retriever.EmbeddingService"):
                with patch("app.core.rag_retriever.VectorDBService"):
                    from app.core.rag_retriever import RAGRetriever

                    retriever = RAGRetriever(auto_load=False)
                    assert retriever is not None

    @patch("app.core.rag_retriever.EmbeddingService")
    @patch("app.core.rag_retriever.VectorDBService")
    def test_retrieve(self, mock_vector_db, mock_embedding):
        """Test retrieve method."""
        mock_embedding_instance = Mock()
        mock_embedding_instance.embed_text.return_value = [0.1] * 1536
        mock_embedding.return_value = mock_embedding_instance

        mock_vector_db_instance = Mock()
        mock_vector_db_instance.search.return_value = [
            {
                "text": "这是相关内容",
                "score": 0.8,
                "metadata": {"source": "test.txt"},
            }
        ]
        mock_vector_db_instance.is_empty.return_value = False
        mock_vector_db.return_value = mock_vector_db_instance

        with patch("app.core.rag_retriever.get_settings") as mock_settings:
            mock_settings.return_value.KNOWLEDGE_BASE_DIR = MagicMock()

            from app.core.rag_retriever import RAGRetriever

            retriever = RAGRetriever(auto_load=False)
            retriever.embedding_service = mock_embedding_instance
            retriever.vector_db = mock_vector_db_instance

            results = retriever.retrieve("测试查询", top_k=3)

            assert len(results) > 0
            assert results[0]["text"] == "这是相关内容"

    @patch("app.core.rag_retriever.EmbeddingService")
    @patch("app.core.rag_retriever.VectorDBService")
    def test_add_to_knowledge_base(self, mock_vector_db, mock_embedding):
        """Test adding text to knowledge base."""
        mock_embedding_instance = Mock()
        mock_embedding_instance.embed_text.return_value = [0.1] * 1536
        mock_embedding.return_value = mock_embedding_instance

        mock_vector_db_instance = Mock()
        mock_vector_db_instance.add_texts = Mock()
        mock_vector_db_instance.is_empty.return_value = False
        mock_vector_db.return_value = mock_vector_db_instance

        with patch("app.core.rag_retriever.get_settings") as mock_settings:
            mock_settings.return_value.KNOWLEDGE_BASE_DIR = MagicMock()

            from app.core.rag_retriever import RAGRetriever

            retriever = RAGRetriever(auto_load=False)
            retriever.embedding_service = mock_embedding_instance
            retriever.vector_db = mock_vector_db_instance

            retriever.add_to_knowledge_base(
                text="测试文本",
                source="test.txt",
            )

            mock_embedding_instance.embed_text.assert_called_once_with("测试文本")
            mock_vector_db_instance.add_texts.assert_called_once()

    def test_retrieve_with_empty_query_raises_error(self):
        """Test that empty query raises ValueError."""
        with patch("app.core.rag_retriever.get_settings") as mock_settings:
            mock_settings.return_value.KNOWLEDGE_BASE_DIR = MagicMock()

            with patch("app.core.rag_retriever.EmbeddingService"):
                with patch("app.core.rag_retriever.VectorDBService"):
                    from app.core.rag_retriever import RAGRetriever

                    retriever = RAGRetriever(auto_load=False)

                    with pytest.raises(ValueError):
                        retriever.retrieve("")

    @patch("app.core.rag_retriever.EmbeddingService")
    @patch("app.core.rag_retriever.VectorDBService")
    def test_retrieve_with_context(self, mock_vector_db, mock_embedding):
        """Test retrieve_with_context returns concatenated context."""
        mock_embedding_instance = Mock()
        mock_embedding_instance.embed_text.return_value = [0.1] * 1536
        mock_embedding.return_value = mock_embedding_instance

        mock_vector_db_instance = Mock()
        mock_vector_db_instance.search.return_value = [
            {
                "text": "第一段内容",
                "score": 0.9,
                "metadata": {"source": "doc1.txt"},
            },
            {
                "text": "第二段内容",
                "score": 0.8,
                "metadata": {"source": "doc2.txt"},
            },
        ]
        mock_vector_db_instance.is_empty.return_value = False
        mock_vector_db.return_value = mock_vector_db_instance

        with patch("app.core.rag_retriever.get_settings") as mock_settings:
            mock_settings.return_value.KNOWLEDGE_BASE_DIR = MagicMock()

            from app.core.rag_retriever import RAGRetriever

            retriever = RAGRetriever(auto_load=False)
            retriever.embedding_service = mock_embedding_instance
            retriever.vector_db = mock_vector_db_instance

            context = retriever.retrieve_with_context("测试查询", top_k=2)

            assert "第一段内容" in context
            assert "第二段内容" in context
            assert "doc1.txt" in context


class TestRAGRetrieverIntegration:
    """Integration tests for RAG Retriever."""

    @pytest.mark.integration
    def test_rag_with_real_services(self):
        """Test with real services (requires API key)."""
        from app.config import get_settings
        from app.core.rag_retriever import RAGRetriever

        settings = get_settings()

        if not settings.OPENAI_API_KEY:
            pytest.skip("OPENAI_API_KEY not configured")

        retriever = RAGRetriever(auto_load=False)

        retriever.add_to_knowledge_base(
            text="勾股定理是直角三角形中，两条直角边的平方和等于斜边的平方。",
            source="math.txt",
        )

        results = retriever.retrieve("什么是勾股定理", top_k=1)

        if results:
            assert "勾股" in results[0].get("text", "") or "勾股" in str(results)