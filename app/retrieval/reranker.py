"""Reranking module - LLM-based relevance scoring."""

import json
from typing import Optional

from langchain_core.documents import Document

from app.config import settings
from app.logging_config import get_logger

logger = get_logger(__name__)

RERANK_PROMPT = """You are a relevance scoring system. Given a question and a document chunk,
score how relevant the chunk is for answering the question on a scale of 0-10.

Respond with ONLY a JSON object: {{"score": <number>, "reason": "<brief reason>"}}

Question: {question}

Document chunk:
{chunk}"""


def rerank_documents(
    query: str,
    documents_with_scores: list[tuple[Document, float]],
    top_n: Optional[int] = None,
) -> list[tuple[Document, float]]:
    """Rerank retrieved documents using LLM-based relevance scoring."""
    n = top_n or settings.rerank_top_n

    if not documents_with_scores:
        return []

    if len(documents_with_scores) <= n:
        return documents_with_scores

    scored_results: list[tuple[Document, float]] = []

    for doc, initial_score in documents_with_scores:
        try:
            from app.generation.llm_provider import (
                get_llm_response,  # lazy import to avoid circular
            )

            prompt = RERANK_PROMPT.format(
                question=query,
                chunk=doc.page_content[:1500],
            )
            response = get_llm_response(
                [{"role": "user", "content": prompt}],
                temperature=0,
                max_tokens=100,
            )
            content = response.content.strip()
            try:
                result = json.loads(content)
                rerank_score = float(result.get("score", 0)) / 10.0
            except (json.JSONDecodeError, ValueError):
                rerank_score = initial_score
                logger.warning("rerank_parse_failed", content=content[:100])

            scored_results.append((doc, rerank_score))

        except Exception as e:
            logger.error("rerank_call_failed", error=str(e))
            scored_results.append((doc, initial_score))

    scored_results.sort(key=lambda x: x[1], reverse=True)
    final_results = scored_results[:n]

    logger.info(
        "reranking_complete",
        input_count=len(documents_with_scores),
        output_count=len(final_results),
        top_score=final_results[0][1] if final_results else 0,
    )

    return final_results


def simple_rerank(
    documents_with_scores: list[tuple[Document, float]],
    top_n: Optional[int] = None,
) -> list[tuple[Document, float]]:
    """Simple reranking by existing scores (no LLM call)."""
    n = top_n or settings.rerank_top_n
    sorted_docs = sorted(documents_with_scores, key=lambda x: x[1], reverse=True)
    return sorted_docs[:n]
