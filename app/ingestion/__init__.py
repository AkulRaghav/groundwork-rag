"""Ingestion module - document loading, chunking, and metadata extraction."""

from app.ingestion.chunker import chunk_documents
from app.ingestion.loaders import (
    load_documents_from_directory,
    load_documents_from_urls,
)
from app.ingestion.pipeline import run_ingestion_pipeline

__all__ = [
    "load_documents_from_directory",
    "load_documents_from_urls",
    "chunk_documents",
    "run_ingestion_pipeline",
]
