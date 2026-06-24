"""Hybrid search - combines vector similarity and BM25 keyword search.

The hybrid approach captures both semantic similarity (via embeddings) and exact
keyword matches (via BM25). Results are merged using Reciprocal Rank Fusion (RRF),
which combines rankings from multiple sources without needing to normalize scores.
"""

from typing import Optional

from langchain_core.documents import Document

from app.config import settings
from app.logging_config import get_logger
from app.retrieval.bm25_search import get_bm25_index
from app.retrieval.embeddings import embed_query
from app.retrieval.vector_store import get_vector_store

logger = get_logger(__name__)


def reciprocal_rank_fusion(
    rankings: list[list[tuple[Document, float]]],
    k: int = 60,
) -> list[tuple[Document, float]]:
    """Merge multiple ranked lists using Reciprocal Rank Fusion (RRF).

    RRF score for document d = sum(1 / (k + rank_i(d))) across all rankings.
    This is rank-based and doesn't require score normalization.

    Args:
        rankings: List of ranked result lists, each containing (Document, score) tuples.
        k: RRF constant (default 60, standard value from the original paper).

    Returns:
        Merged and re-ranked list of (Document, rrf_score) tuples.
    """
    # Use page_content as dedup key since same chunk may appear in multiple lists
    doc_scores: dict[str, tuple[Document, float]] = {}

    for ranking in rankings:
        for rank, (doc, _score) in enumerate(ranking):
            key = doc.page_content[:200]  # Use first 200 chars as dedup key
            rrf_score = 1.0 / (k + rank + 1)  # +1 because rank is 0-indexed
            if key in doc_scores:
                existing_doc, existing_score = doc_scores[key]
                doc_scores[key] = (existing_doc, existing_score + rrf_score)
            else:
                doc_scores[key] = (doc, rrf_score)

    # Sort by fused score descending
    merged = sorted(doc_scores.values(), key=lambda x: x[1], reverse=True)
    return merged


def hybrid_search(
    query: str,
    top_k: Optional[int] = None,
    metadata_filter: Optional[dict] = None,
) -> list[tuple[Document, float]]:
    """Perform hybrid search combining vector similarity and BM25.

    Args:
        query: The search query.
        top_k: Number of results to return.
        metadata_filter: Optional metadata filter for vector search.

    Returns:
        List of (Document, score) tuples after RRF fusion.
    """
    k = top_k or settings.retrieval_top_k

    # Vector similarity search
    query_embedding = embed_query(query)
    vector_results = get_vector_store().similarity_search(
        query_embedding=query_embedding,
        top_k=k,
        metadata_filter=metadata_filter,
    )

    # BM25 keyword search
    bm25_index = get_bm25_index()
    bm25_results = bm25_index.search(query, top_k=k) if bm25_index.is_built else []

    # Merge using RRF
    if bm25_results:
        merged = reciprocal_rank_fusion([vector_results, bm25_results])
    else:
        # If BM25 index isn't built yet, fall back to vector only
        merged = vector_results

    final = merged[:k]
    logger.info(
        "hybrid_search_complete",
        query=query[:80],
        vector_hits=len(vector_results),
        bm25_hits=len(bm25_results),
        final_count=len(final),
    )

    return final
