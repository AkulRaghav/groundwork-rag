"""Multi-query retrieval - generates paraphrased versions of ambiguous queries."""

from app.config import settings
from app.logging_config import get_logger

logger = get_logger(__name__)

MULTI_QUERY_PROMPT = """You are a helpful assistant that generates alternative versions of a user question
to improve document retrieval. Generate {count} different paraphrased versions of the question below.
Each version should approach the question from a slightly different angle while preserving the core intent.

Original question: {question}

Return ONLY the alternative questions, one per line, without numbering or bullet points."""


def generate_query_variants(query: str, count: int = None) -> list[str]:
    """Generate paraphrased variants of a query for multi-query retrieval."""
    n = count or settings.multi_query_count

    try:
        from app.generation.llm_provider import get_llm_response  # lazy import

        messages = [
            {
                "role": "user",
                "content": MULTI_QUERY_PROMPT.format(question=query, count=n),
            }
        ]
        response = get_llm_response(messages, temperature=0.7, max_tokens=300)
        content = response.content.strip()

        variants = [line.strip() for line in content.split("\n") if line.strip()]
        all_queries = [query] + variants[:n]

        logger.info(
            "multi_query_generated", original=query[:80], variant_count=len(all_queries)
        )
        return all_queries

    except Exception as e:
        logger.error("multi_query_generation_failed", error=str(e))
        return [query]
