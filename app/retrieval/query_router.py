"""Query routing - classifies whether a question is answerable from the knowledge base.

This is a cheap classification step that determines if the incoming question is
even within the domain of our knowledge base. If clearly out-of-scope (e.g., "what's
the weather today?"), we skip retrieval entirely — saving embedding + LLM costs and
avoiding hallucination on irrelevant queries.
"""

from app.config import settings
from app.logging_config import get_logger

logger = get_logger(__name__)

ROUTING_PROMPT = """You are a query classifier for a customer support knowledge base.
The knowledge base contains documentation about a SaaS product including:
- Pricing plans and billing
- API documentation and integration guides
- Troubleshooting and common issues
- Security and data policies
- Account setup and management

Determine if the following question could potentially be answered by this knowledge base.

Question: {question}

Respond with ONLY one word: "ANSWERABLE" or "OUT_OF_SCOPE"

Rules:
- If the question is about the product, its features, pricing, API, support, or related topics → ANSWERABLE
- If the question is clearly about something else entirely (weather, cooking, general knowledge, etc.) → OUT_OF_SCOPE
- When in doubt, say ANSWERABLE (it's better to try retrieval than to incorrectly reject a valid question)"""


def is_query_in_scope(query: str) -> bool:
    """Determine if a query is potentially answerable from the knowledge base."""
    try:
        from app.generation.llm_provider import get_llm_response  # lazy import
        messages = [{"role": "user", "content": ROUTING_PROMPT.format(question=query)}]
        response = get_llm_response(messages, temperature=0, max_tokens=10)
        answer = response.content.strip().upper()

        in_scope = "OUT_OF_SCOPE" not in answer
        logger.info("query_routed", query=query[:80], in_scope=in_scope, raw_answer=answer)
        return in_scope

    except Exception as e:
        logger.error("query_routing_failed", error=str(e))
        return True
