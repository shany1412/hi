"""Text utilities for text processing and splitting."""

from typing import Any, Dict, List, Optional

from langchain.text_splitter import RecursiveCharacterTextSplitter

from app.utils.logger import get_logger

logger = get_logger(__name__)


class TextSplitter:
    """Text splitter for dividing long text into smaller chunks."""

    def __init__(
        self,
        chunk_size: int = 500,
        chunk_overlap: int = 50,
        separators: Optional[List[str]] = None,
    ):
        """
        Initialize text splitter.

        Args:
            chunk_size: Maximum size of each chunk.
            chunk_overlap: Overlap between chunks.
            separators: List of separators to use.
        """
        if separators is None:
            separators = ["\n\n", "\n", "。", "！", "？", ".", "!", "?", " ", ""]

        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=separators,
            length_function=len,
        )

        logger.info(
            f"TextSplitter initialized: chunk_size={chunk_size}, "
            f"chunk_overlap={chunk_overlap}"
        )

    def split_text(self, text: str, source: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Split text into chunks with metadata.

        Args:
            text: Text to split.
            source: Source identifier for metadata.

        Returns:
            List of chunk dicts with 'text' and 'metadata'.
        """
        if not text or not text.strip():
            logger.warning("Empty text provided, returning empty list")
            return []

        logger.debug(f"Splitting text: {len(text)} chars")

        chunks = self.splitter.split_text(text)

        result = []
        for i, chunk in enumerate(chunks):
            chunk_data = {
                "text": chunk,
                "metadata": {
                    "chunk_index": i,
                    "total_chunks": len(chunks),
                    "source": source or "unknown",
                },
            }
            result.append(chunk_data)

        logger.info(f"Split into {len(result)} chunks")
        return result

    def split_documents(
        self,
        documents: List[Dict[str, Any]],
        text_field: str = "text",
        source_field: str = "source",
    ) -> List[Dict[str, Any]]:
        """
        Split multiple documents.

        Args:
            documents: List of document dicts.
            text_field: Field name containing text.
            source_field: Field name containing source.

        Returns:
            List of all chunks from all documents.
        """
        if not documents:
            return []

        logger.info(f"Splitting {len(documents)} documents")

        all_chunks = []

        for doc in documents:
            text = doc.get(text_field, "")
            source = doc.get(source_field, "unknown")

            doc_chunks = self.split_text(text, source)

            for chunk in doc_chunks:
                chunk["metadata"]["doc_id"] = doc.get("id", "unknown")

            all_chunks.extend(doc_chunks)

        logger.info(f"Total chunks: {len(all_chunks)}")
        return all_chunks

    def merge_small_chunks(
        self,
        chunks: List[Dict[str, Any]],
        min_size: int = 100,
    ) -> List[Dict[str, Any]]:
        """
        Merge small chunks with the next chunk.

        Args:
            chunks: List of chunk dicts.
            min_size: Minimum chunk size.

        Returns:
            List of merged chunks.
        """
        if not chunks:
            return []

        merged = []
        current_text = ""
        current_metadata = {}

        for chunk in chunks:
            text = chunk.get("text", "")

            if len(current_text) < min_size:
                current_text += "\n" + text
                current_metadata = chunk.get("metadata", {})
            else:
                if current_text:
                    merged.append({
                        "text": current_text.strip(),
                        "metadata": current_metadata,
                    })
                current_text = text
                current_metadata = chunk.get("metadata", {})

        if current_text:
            merged.append({
                "text": current_text.strip(),
                "metadata": current_metadata,
            })

        return merged


def create_default_splitter() -> TextSplitter:
    """Create a text splitter with default settings."""
    return TextSplitter(chunk_size=500, chunk_overlap=50)


def split_by_paragraphs(text: str, source: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Split text by paragraphs (simple version).

    Args:
        text: Text to split.
        source: Source identifier.

    Returns:
        List of paragraph dicts.
    """
    paragraphs = text.split("\n\n")

    result = []
    for i, para in enumerate(paragraphs):
        para = para.strip()
        if para:
            result.append({
                "text": para,
                "metadata": {
                    "chunk_index": i,
                    "source": source or "unknown",
                },
            })

    return result