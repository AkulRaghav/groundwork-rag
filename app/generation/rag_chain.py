"""RAG chain - orchestrates the full retrieval-augmented generation pipeline.

This is the main entry point for answering questions. It coordinates:
1. Query routing (is this in-scope?)
2. Query condensation (for follow-up questions)
3. Multi-query retrieval
4. Hybrid search
5. Reranking
6. Relevance threshold check
7. Generation with citations
"""

import time
from dataclasses import dataclass, field
from typing import AsyncIterator, Optional

from app.config import settings
from app.generation.llm_provider import (
    get_llm_response,
    stream_llm_response,
)
from app.generation.prompts import (
    NOT_FOUND_RESPONSE,
    build_condensation_messages,
    build_generation_messages,
)
from app.logging_config import get_logger
from app.retrieval.hybrid_search import hybrid_search, reciprocal_rank_fusion
from app.retrieval.multi_query import generate_query_variants
from app.retrieval.query_router import is_query_in_scope
from app.retrieval.reranker import rerank_documents, simple_rerank

logger = get_logger(__name__)


@dataclass
class RAGResponse:
    """Structured response from the RAG pipeline."""

    answer: str
    sources: list[dict] = field(default_factory=list)
    tokens_used: int = 0
    latency_ms: float = 0
    model_used: str = ""
    query_rewritten: str = ""
    retrieval_scores: list[float] = field(default_factory=list)
    out_of_scope: bool = False


def condense_query(query: str, chat_history: list[dict]) -> str:
    """Rewrite a follow-up question as a standalone query using chat history.

    This handles pronouns and implicit references in conversation:
    e.g., "what about for the enterprise plan?" → "what are the features of the enterprise plan?"
    """
    if not chat_history:
        return query

    messages = build_condensation_messages(query, chat_history)
    response = get_llm_response(messages, temperature=0, max_tokens=200)
    condensed = response.content.strip()

    logger.info("query_condensed", original=query[:80], condensed=condensed[:80])
    return condensed


def answer_question(
    query: str,
    chat_history: Optional[list[dict]] = None,
    metadata_filter: Optional[dict] = None,
    use_multi_query: bool = True,
    use_llm_rerank: bool = True,
) -> RAGResponse:
    """Full RAG pipeline: route → condense → retrieve → rerank → generate.

    Args:
        query: The user's question.
        chat_history: Optional conversation history for follow-up handling.
        metadata_filter: Optional metadata filter for retrieval.
        use_multi_query: Whether to use multi-query retrieval (slightly more expensive).
        use_llm_rerank: Whether to use LLM-based reranking (more expensive but better quality).

    Returns:
        RAGResponse with answer, sources, and metadata.
    """
    start_time = time.time()

    # Step 1: Query routing - is this question in scope?
    if not is_query_in_scope(query):
        elapsed = (time.time() - start_time) * 1000
        logger.info("query_out_of_scope", query=query[:80], latency_ms=elapsed)
        return RAGResponse(
            answer=NOT_FOUND_RESPONSE,
            latency_ms=elapsed,
            out_of_scope=True,
        )

    # Step 2: Query condensation for follow-up questions
    search_query = query
    if chat_history:
        search_query = condense_query(query, chat_history)

    # Step 3: Multi-query retrieval (or single query)
    if use_multi_query:
        query_variants = generate_query_variants(search_query)
        all_results = []
        for variant in query_variants:
            results = hybrid_search(variant, metadata_filter=metadata_filter)
            all_results.append(results)
        # Merge all variant results with RRF
        merged_results = reciprocal_rank_fusion(all_results)
        # Take top-k
        candidates = merged_results[: settings.retrieval_top_k]
    else:
        candidates = hybrid_search(search_query, metadata_filter=metadata_filter)

    # Step 4: Check if we have any results
    if not candidates:
        elapsed = (time.time() - start_time) * 1000
        return RAGResponse(answer=NOT_FOUND_RESPONSE, latency_ms=elapsed)

    # Step 5: Reranking
    if use_llm_rerank:
        reranked = rerank_documents(search_query, candidates)
    else:
        reranked = simple_rerank(candidates)

    # Step 6: Relevance threshold check
    if reranked:
        top_score = reranked[0][1]
        if top_score < settings.relevance_threshold:
            elapsed = (time.time() - start_time) * 1000
            logger.info(
                "below_relevance_threshold",
                top_score=top_score,
                threshold=settings.relevance_threshold,
                query=search_query[:80],
            )
            return RAGResponse(
                answer=NOT_FOUND_RESPONSE,
                latency_ms=elapsed,
                retrieval_scores=[score for _, score in reranked],
            )

    # Step 7: Prepare context for generation
    context_chunks = []
    sources = []
    for doc, score in reranked:
        chunk_info = {
            "content": doc.page_content,
            "source": doc.metadata.get("source", "unknown"),
            "section_title": doc.metadata.get("section_title", ""),
            "chunk_index": doc.metadata.get("chunk_index", 0),
        }
        context_chunks.append(chunk_info)
        sources.append(
            {
                "source": doc.metadata.get("source", "unknown"),
                "section_title": doc.metadata.get("section_title", ""),
                "relevance_score": round(score, 3),
            }
        )

    # Step 8: Generate answer
    messages = build_generation_messages(query, context_chunks, chat_history)
    llm_response = get_llm_response(messages)

    elapsed = (time.time() - start_time) * 1000
    logger.info(
        "rag_answer_generated",
        query=query[:80],
        search_query=search_query[:80],
        sources_count=len(sources),
        tokens_used=llm_response.tokens_used,
        latency_ms=round(elapsed, 1),
        model=llm_response.model,
    )

    return RAGResponse(
        answer=llm_response.content,
        sources=sources,
        tokens_used=llm_response.tokens_used,
        latency_ms=elapsed,
        model_used=llm_response.model,
        query_rewritten=search_query if search_query != query else "",
        retrieval_scores=[score for _, score in reranked],
    )


async def stream_answer(
    query: str,
    chat_history: Optional[list[dict]] = None,
    metadata_filter: Optional[dict] = None,
) -> AsyncIterator[str]:
    """Stream the RAG answer token by token for SSE responses.

    Performs retrieval synchronously, then streams generation.
    Yields special markers for metadata:
      - First yields JSON metadata line: {"sources": [...], "query_rewritten": "..."}
      - Then yields answer tokens
    """
    import json

    # Routing
    if not is_query_in_scope(query):
        yield json.dumps({"type": "meta", "sources": [], "out_of_scope": True}) + "\n"
        yield NOT_FOUND_RESPONSE
        return

    # Condensation
    search_query = query
    if chat_history:
        search_query = condense_query(query, chat_history)

    # Retrieval (sync)
    candidates = hybrid_search(search_query, metadata_filter=metadata_filter)
    if not candidates:
        yield json.dumps({"type": "meta", "sources": []}) + "\n"
        yield NOT_FOUND_RESPONSE
        return

    # Rerank (simple for streaming to reduce latency)
    reranked = simple_rerank(candidates)

    # Threshold check
    if reranked and reranked[0][1] < settings.relevance_threshold:
        yield json.dumps({"type": "meta", "sources": []}) + "\n"
        yield NOT_FOUND_RESPONSE
        return

    # Prepare context
    context_chunks = []
    sources = []
    for doc, score in reranked:
        context_chunks.append(
            {
                "content": doc.page_content,
                "source": doc.metadata.get("source", "unknown"),
                "section_title": doc.metadata.get("section_title", ""),
            }
        )
        sources.append(
            {
                "source": doc.metadata.get("source", "unknown"),
                "section_title": doc.metadata.get("section_title", ""),
                "relevance_score": round(score, 3),
            }
        )

    # Yield metadata first
    yield (
        json.dumps(
            {
                "type": "meta",
                "sources": sources,
                "query_rewritten": search_query if search_query != query else "",
            }
        )
        + "\n"
    )

    # Stream generation
    messages = build_generation_messages(query, context_chunks, chat_history)
    async for token in stream_llm_response(messages):
        yield token
