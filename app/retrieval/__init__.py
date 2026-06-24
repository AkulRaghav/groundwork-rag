"""Retrieval module - vector store, hybrid search, multi-query, reranking, and routing."""

from app.retrieval.vector_store import VectorStore, get_vector_store
from app.retrieval.embeddings import embed_texts, embed_query, clear_embedding_cache
from app.retrieval.bm25_search import BM25Index, get_bm25_index
from app.retrieval.hybrid_search import hybrid_search
from app.retrieval.reranker import rerank_documents, simple_rerank
from app.retrieval.multi_query import generate_query_variants
from app.retrieval.query_router import is_query_in_scope

__all__ = [
    "VectorStore",
    "get_vector_store",
    "embed_texts",
    "embed_query",
    "clear_embedding_cache",
    "BM25Index",
    "get_bm25_index",
    "hybrid_search",
    "rerank_documents",
    "simple_rerank",
    "generate_query_variants",
    "is_query_in_scope",
]
