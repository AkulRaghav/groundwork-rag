"""Embedding generation with caching support.

Supports both OpenAI and Ollama (local) embedding models.
When LLM_PROVIDER=ollama, uses Ollama's /api/embeddings endpoint (completely free).
"""

import hashlib
import time as _time

import requests

from app.config import settings
from app.logging_config import get_logger

logger = get_logger(__name__)


def _embed_via_ollama(texts: list[str]) -> list[list[float]]:
    """Generate embeddings using Ollama's local API."""
    embeddings = []
    for text in texts:
        response = requests.post(
            f"{settings.ollama_base_url}/api/embeddings",
            json={"model": settings.embedding_model, "prompt": text},
            timeout=60,
        )
        response.raise_for_status()
        data = response.json()
        embeddings.append(data["embedding"])
    return embeddings


def _embed_via_openai(texts: list[str]) -> list[list[float]]:
    """Generate embeddings using OpenAI API."""
    from openai import OpenAI

    client = OpenAI(api_key=settings.openai_api_key)

    all_embeddings = []
    batch_size = 2048
    for start in range(0, len(texts), batch_size):
        batch = texts[start : start + batch_size]
        for attempt in range(5):
            try:
                response = client.embeddings.create(
                    model=settings.embedding_model,
                    input=batch,
                )
                batch_embeddings = [item.embedding for item in response.data]
                all_embeddings.extend(batch_embeddings)
                break
            except Exception as e:
                error_msg = str(e)
                if "insufficient_quota" in error_msg:
                    raise RuntimeError(
                        "OpenAI API quota exceeded. Add credits at "
                        "https://platform.openai.com/account/billing"
                    ) from e
                if "429" in error_msg or "rate_limit" in error_msg:
                    wait = 2**attempt
                    logger.warning("rate_limited", attempt=attempt, wait_seconds=wait)
                    _time.sleep(wait)
                else:
                    raise
    return all_embeddings


def embed_texts(texts: list[str]) -> list[list[float]]:
    """Generate embeddings for a batch of texts.

    Automatically routes to Ollama or OpenAI based on LLM_PROVIDER setting.
    """
    if not texts:
        return []

    provider = settings.llm_provider.lower()
    if provider == "ollama":
        embeddings = _embed_via_ollama(texts)
    else:
        embeddings = _embed_via_openai(texts)

    logger.info(
        "embeddings_generated",
        count=len(embeddings),
        model=settings.embedding_model,
        provider=provider,
    )
    return embeddings


# Cached version for single query embeddings
_query_cache: dict[str, list[float]] = {}


def embed_query(text: str) -> list[float]:
    """Generate embedding for a single query with caching."""
    if settings.embedding_cache_enabled:
        cache_key = hashlib.md5(text.encode()).hexdigest()
        if cache_key in _query_cache:
            logger.debug("embedding_cache_hit", query_prefix=text[:50])
            return _query_cache[cache_key]

    result = embed_texts([text])
    embedding = result[0]

    if settings.embedding_cache_enabled:
        if len(_query_cache) >= settings.embedding_cache_maxsize:
            oldest_key = next(iter(_query_cache))
            del _query_cache[oldest_key]
        cache_key = hashlib.md5(text.encode()).hexdigest()
        _query_cache[cache_key] = embedding

    return embedding


def clear_embedding_cache() -> None:
    """Clear the embedding cache."""
    global _query_cache
    _query_cache = {}
    logger.info("embedding_cache_cleared")
