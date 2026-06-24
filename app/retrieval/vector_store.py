"""Vector store wrapper - abstracts ChromaDB for easy swapping to Pinecone/Weaviate.

This module is the ONLY place that imports chromadb directly. To swap vector stores,
replace this single module while keeping the same interface.
"""

import hashlib
from typing import Optional

import chromadb
from chromadb.config import Settings as ChromaSettings
from langchain_core.documents import Document

from app.config import settings
from app.logging_config import get_logger

logger = get_logger(__name__)


class VectorStore:
    """Wrapper around ChromaDB providing document storage and similarity search."""

    def __init__(self):
        self._client = chromadb.PersistentClient(
            path=str(settings.chroma_path),
            settings=ChromaSettings(anonymized_telemetry=False),
        )
        self._collection = self._client.get_or_create_collection(
            name=settings.chroma_collection_name,
            metadata={"hnsw:space": "cosine"},
        )
        logger.info(
            "vector_store_initialized",
            persist_dir=str(settings.chroma_path),
            collection=settings.chroma_collection_name,
            doc_count=self._collection.count(),
        )

    @property
    def document_count(self) -> int:
        """Current number of documents in the collection."""
        return self._collection.count()

    def add_documents(
        self, chunks: list[Document], embeddings: list[list[float]]
    ) -> int:
        """Add chunked documents with their embeddings to the vector store.

        Args:
            chunks: Documents with page_content and metadata.
            embeddings: Corresponding embedding vectors.

        Returns:
            Number of documents added.
        """
        if not chunks:
            return 0

        ids = []
        documents = []
        metadatas = []

        for i, chunk in enumerate(chunks):
            # Generate deterministic ID from content hash for deduplication
            content_hash = hashlib.md5(chunk.page_content.encode()).hexdigest()
            doc_id = (
                f"{chunk.metadata.get('source', 'unknown')}_{content_hash[:12]}_{i}"
            )
            ids.append(doc_id)
            documents.append(chunk.page_content)
            # ChromaDB requires metadata values to be str, int, float, or bool
            clean_meta = {
                k: v
                for k, v in chunk.metadata.items()
                if isinstance(v, (str, int, float, bool))
            }
            metadatas.append(clean_meta)

        # Upsert in batches of 500 (ChromaDB batch limit)
        batch_size = 500
        added = 0
        for start in range(0, len(ids), batch_size):
            end = start + batch_size
            self._collection.upsert(
                ids=ids[start:end],
                embeddings=embeddings[start:end],
                documents=documents[start:end],
                metadatas=metadatas[start:end],
            )
            added += len(ids[start:end])

        logger.info(
            "documents_added_to_vector_store",
            count=added,
            total=self._collection.count(),
        )
        return added

    def similarity_search(
        self,
        query_embedding: list[float],
        top_k: int = None,
        metadata_filter: Optional[dict] = None,
    ) -> list[tuple[Document, float]]:
        """Search for similar documents by embedding vector.

        Args:
            query_embedding: The query's embedding vector.
            top_k: Number of results to return.
            metadata_filter: Optional ChromaDB where clause for metadata filtering.

        Returns:
            List of (Document, similarity_score) tuples, sorted by relevance.
        """
        k = top_k or settings.retrieval_top_k

        query_params = {
            "query_embeddings": [query_embedding],
            "n_results": k,
            "include": ["documents", "metadatas", "distances"],
        }

        if metadata_filter:
            query_params["where"] = metadata_filter

        try:
            results = self._collection.query(**query_params)
        except Exception as e:
            logger.error("vector_search_failed", error=str(e))
            return []

        documents_with_scores = []
        if results and results["documents"] and results["documents"][0]:
            for doc_text, metadata, distance in zip(
                results["documents"][0],
                results["metadatas"][0],
                results["distances"][0],
            ):
                # ChromaDB returns cosine distance; convert to similarity score
                similarity = 1.0 - distance
                doc = Document(page_content=doc_text, metadata=metadata or {})
                documents_with_scores.append((doc, similarity))

        return documents_with_scores

    def get_all_sources(self) -> list[str]:
        """Get list of unique source documents in the knowledge base."""
        try:
            all_metadata = self._collection.get(include=["metadatas"])
            sources = set()
            if all_metadata and all_metadata["metadatas"]:
                for meta in all_metadata["metadatas"]:
                    if meta and "source" in meta:
                        sources.add(meta["source"])
            return sorted(sources)
        except Exception as e:
            logger.error("get_sources_failed", error=str(e))
            return []

    def clear(self) -> None:
        """Clear all documents from the collection."""
        self._client.delete_collection(settings.chroma_collection_name)
        self._collection = self._client.get_or_create_collection(
            name=settings.chroma_collection_name,
            metadata={"hnsw:space": "cosine"},
        )
        logger.info("vector_store_cleared")


# Module-level singleton
_vector_store: Optional[VectorStore] = None


def get_vector_store() -> VectorStore:
    """Get or create the vector store singleton."""
    global _vector_store
    if _vector_store is None:
        _vector_store = VectorStore()
    return _vector_store
