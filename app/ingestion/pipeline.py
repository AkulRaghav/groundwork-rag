"""Ingestion pipeline - orchestrates loading, chunking, and returns processed chunks.

This module ties together the loaders and chunker. Storage (embedding + vector store)
is handled separately in the retrieval module to maintain separation of concerns.
"""

from pathlib import Path

import yaml
from langchain_core.documents import Document

from app.config import settings
from app.ingestion.chunker import chunk_documents
from app.ingestion.loaders import (
    load_documents_from_directory,
    load_documents_from_urls,
)
from app.logging_config import get_logger

logger = get_logger(__name__)


def load_urls_from_config() -> list[str]:
    """Load documentation URLs from the YAML config file."""
    config_path = Path(settings.urls_config_path)
    if not config_path.exists():
        logger.warning("urls_config_not_found", path=str(config_path))
        return []

    with open(config_path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    urls = data.get("urls", [])
    if not urls or urls == []:
        return []

    logger.info("loaded_urls_config", count=len(urls))
    return urls


def run_ingestion_pipeline() -> list[Document]:
    """Run the full ingestion pipeline: load files + URLs, chunk all documents.

    Returns:
        List of chunked Documents ready for embedding and storage.
    """
    logger.info("ingestion_pipeline_started")

    # Step 1: Load documents from the raw data directory
    raw_dir = Path(settings.data_raw_dir)
    raw_dir.mkdir(parents=True, exist_ok=True)
    file_documents = load_documents_from_directory(raw_dir)
    logger.info("files_loaded", count=len(file_documents))

    # Step 2: Load documents from configured URLs
    urls = load_urls_from_config()
    url_documents = load_documents_from_urls(urls) if urls else []
    logger.info("urls_loaded", count=len(url_documents))

    # Step 3: Combine all documents
    all_documents = file_documents + url_documents

    if not all_documents:
        logger.warning("no_documents_found_for_ingestion")
        return []

    # Step 4: Chunk all documents
    chunks = chunk_documents(all_documents)
    logger.info(
        "ingestion_pipeline_complete",
        total_source_docs=len(all_documents),
        total_chunks=len(chunks),
    )

    return chunks
