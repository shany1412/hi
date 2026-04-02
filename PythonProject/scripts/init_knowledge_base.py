"""Initialize Knowledge Base - Script to build vector index from raw files."""

import argparse
import sys
from pathlib import Path

from tqdm import tqdm

from app.config import get_settings
from app.core.multimodal_processor import MultimodalProcessor
from app.services.embedding_service import EmbeddingService
from app.services.vector_db_service import VectorDBService
from app.utils.logger import get_logger
from app.utils.text_utils import TextSplitter

logger = get_logger(__name__)


def init_knowledge_base(force: bool = False):
    """
    Initialize knowledge base from raw files.

    Args:
        force: If True, rebuild the index from scratch.
    """
    settings = get_settings()

    raw_dir = settings.KNOWLEDGE_BASE_DIR / "raw"
    processed_dir = settings.KNOWLEDGE_BASE_DIR / "processed" / "chunks"
    index_dir = settings.KNOWLEDGE_BASE_DIR / "index"

    logger.info("Starting knowledge base initialization")
    logger.info(f"Raw files directory: {raw_dir}")

    if not raw_dir.exists():
        logger.warning(f"Raw directory does not exist: {raw_dir}")
        logger.info(f"Creating raw directory: {raw_dir}")
        raw_dir.mkdir(parents=True, exist_ok=True)
        logger.info("Please add files to the raw directory and run again")
        return

    raw_files = list(raw_dir.glob("*"))
    raw_files = [f for f in raw_files if f.is_file()]

    if not raw_files:
        logger.warning("No files found in raw directory")
        return

    logger.info(f"Found {len(raw_files)} files to process")

    if force:
        logger.info("Force mode: rebuilding index from scratch")
    else:
        logger.info("Incremental mode: adding new files to existing index")

    vector_db = VectorDBService()

    if not force and (index_dir / "knowledge_base.index").exists():
        try:
            vector_db.load_index(str(index_dir / "knowledge_base"))
            logger.info(f"Loaded existing index: {vector_db.get_index_size()} vectors")
        except Exception as e:
            logger.warning(f"Failed to load existing index: {e}. Creating new index.")
            vector_db = VectorDBService()
            vector_db.create_index()

    if vector_db.is_empty():
        vector_db.create_index()

    embedding_service = EmbeddingService()
    processor = MultimodalProcessor()
    text_splitter = TextSplitter(chunk_size=500, chunk_overlap=50)

    all_chunks = []

    for file_path in tqdm(raw_files, desc="Processing files"):
        logger.info(f"Processing: {file_path.name}")

        try:
            result = processor.process_file(str(file_path))

            text = result.get("text", "")

            if not text.strip():
                logger.warning(f"No text extracted from: {file_path.name}")
                continue

            chunks = text_splitter.split_text(text, source=file_path.name)

            for chunk in chunks:
                chunk["metadata"]["file_type"] = result.get("file_type")

            all_chunks.extend(chunks)

            logger.info(
                f"  Extracted {len(text)} chars -> {len(chunks)} chunks"
            )

        except Exception as e:
            logger.error(f"Failed to process {file_path.name}: {e}")
            continue

    if not all_chunks:
        logger.warning("No chunks generated from any file")
        return

    logger.info(f"Total chunks: {len(all_chunks)}")

    logger.info("Generating embeddings...")

    texts = [chunk["text"] for chunk in all_chunks]

    batch_size = 32
    embeddings = []

    for i in tqdm(range(0, len(texts), batch_size), desc="Embedding"):
        batch = texts[i : i + batch_size]
        batch_embeddings = embedding_service.embed_batch(batch)
        embeddings.extend(batch_embeddings)

    logger.info(f"Generated {len(embeddings)} embeddings")

    metadata = [chunk["metadata"] for chunk in all_chunks]

    vector_db.add_texts(texts=texts, embeddings=embeddings, metadata=metadata)

    logger.info(f"Added to vector DB: {vector_db.get_index_size()} total vectors")

    index_path = index_dir / "knowledge_base"
    vector_db.save_index(str(index_path))

    logger.info(f"Index saved to: {index_path}")

    logger.info("=" * 50)
    logger.info("Knowledge base initialization complete!")
    logger.info(f"  Files processed: {len(raw_files)}")
    logger.info(f"  Total chunks: {len(all_chunks)}")
    logger.info(f"  Vectors in index: {vector_db.get_index_size()}")
    logger.info("=" * 50)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Initialize knowledge base from raw files"
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Force rebuild index from scratch",
    )

    args = parser.parse_args()

    try:
        init_knowledge_base(force=args.force)
    except Exception as e:
        logger.error(f"Knowledge base initialization failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()