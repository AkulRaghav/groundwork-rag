"""LLM provider abstraction - swap between OpenAI and Anthropic via config.

This module provides a unified interface for LLM generation regardless of
the underlying provider. Switch providers by setting LLM_PROVIDER in .env.
"""

from typing import AsyncIterator

from app.config import settings
from app.logging_config import get_logger

logger = get_logger(__name__)


class LLMResponse:
    """Standardized response from any LLM provider."""

    def __init__(self, content: str, tokens_used: int = 0, model: str = ""):
        self.content = content
        self.tokens_used = tokens_used
        self.model = model


def get_llm_response(
    messages: list[dict[str, str]],
    temperature: float = 0.1,
    max_tokens: int = 1500,
    stream: bool = False,
) -> LLMResponse:
    """Generate a response from the configured LLM provider.

    Args:
        messages: List of message dicts with 'role' and 'content'.
        temperature: Sampling temperature.
        max_tokens: Maximum tokens in the response.
        stream: Whether to stream (not used for sync, see stream_llm_response).

    Returns:
        LLMResponse with content and token usage.
    """
    provider = settings.llm_provider.lower()

    if provider == "anthropic":
        return _call_anthropic(messages, temperature, max_tokens)
    elif provider == "ollama":
        return _call_ollama(messages, temperature, max_tokens)
    else:
        return _call_openai(messages, temperature, max_tokens)


async def stream_llm_response(
    messages: list[dict[str, str]],
    temperature: float = 0.1,
    max_tokens: int = 1500,
) -> AsyncIterator[str]:
    """Stream LLM response tokens as they're generated.

    Yields individual tokens/chunks for SSE streaming to the frontend.
    """
    provider = settings.llm_provider.lower()

    if provider == "anthropic":
        async for chunk in _stream_anthropic(messages, temperature, max_tokens):
            yield chunk
    else:
        async for chunk in _stream_openai(messages, temperature, max_tokens):
            yield chunk


def _call_ollama(
    messages: list[dict[str, str]],
    temperature: float,
    max_tokens: int,
) -> LLMResponse:
    """Call Ollama's local chat API (completely free, no API key needed)."""
    import requests

    response = requests.post(
        f"{settings.ollama_base_url}/api/chat",
        json={
            "model": settings.openai_model,  # reusing openai_model field for model name
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens,
            },
        },
        timeout=120,
    )
    response.raise_for_status()
    data = response.json()

    content = data.get("message", {}).get("content", "")
    # Ollama provides eval_count for output tokens
    tokens = data.get("eval_count", 0) + data.get("prompt_eval_count", 0)
    model = settings.openai_model
    logger.info("ollama_response", model=model, tokens=tokens)

    return LLMResponse(content=content, tokens_used=tokens, model=f"ollama/{model}")


def _call_openai(
    messages: list[dict[str, str]],
    temperature: float,
    max_tokens: int,
) -> LLMResponse:
    """Call OpenAI's chat completion API."""
    from openai import OpenAI

    client = OpenAI(api_key=settings.openai_api_key)
    response = client.chat.completions.create(
        model=settings.openai_model,
        messages=messages,
        temperature=temperature,
        max_tokens=max_tokens,
    )

    content = response.choices[0].message.content or ""
    tokens = response.usage.total_tokens if response.usage else 0
    logger.info("openai_response", model=settings.openai_model, tokens=tokens)

    return LLMResponse(content=content, tokens_used=tokens, model=settings.openai_model)


def _call_anthropic(
    messages: list[dict[str, str]],
    temperature: float,
    max_tokens: int,
) -> LLMResponse:
    """Call Anthropic's messages API."""
    from anthropic import Anthropic

    client = Anthropic(api_key=settings.anthropic_api_key)

    # Extract system message if present
    system_msg = ""
    chat_messages = []
    for msg in messages:
        if msg["role"] == "system":
            system_msg = msg["content"]
        else:
            chat_messages.append(msg)

    response = client.messages.create(
        model=settings.anthropic_model,
        system=system_msg,
        messages=chat_messages,
        temperature=temperature,
        max_tokens=max_tokens,
    )

    content = response.content[0].text if response.content else ""
    tokens = (
        (response.usage.input_tokens + response.usage.output_tokens)
        if response.usage
        else 0
    )
    logger.info("anthropic_response", model=settings.anthropic_model, tokens=tokens)

    return LLMResponse(
        content=content, tokens_used=tokens, model=settings.anthropic_model
    )


async def _stream_openai(
    messages: list[dict[str, str]],
    temperature: float,
    max_tokens: int,
) -> AsyncIterator[str]:
    """Stream from OpenAI using async client."""
    from openai import AsyncOpenAI

    client = AsyncOpenAI(api_key=settings.openai_api_key)
    stream = await client.chat.completions.create(
        model=settings.openai_model,
        messages=messages,
        temperature=temperature,
        max_tokens=max_tokens,
        stream=True,
    )

    async for chunk in stream:
        if chunk.choices and chunk.choices[0].delta.content:
            yield chunk.choices[0].delta.content


async def _stream_anthropic(
    messages: list[dict[str, str]],
    temperature: float,
    max_tokens: int,
) -> AsyncIterator[str]:
    """Stream from Anthropic using async client."""
    from anthropic import AsyncAnthropic

    client = AsyncAnthropic(api_key=settings.anthropic_api_key)

    system_msg = ""
    chat_messages = []
    for msg in messages:
        if msg["role"] == "system":
            system_msg = msg["content"]
        else:
            chat_messages.append(msg)

    async with client.messages.stream(
        model=settings.anthropic_model,
        system=system_msg,
        messages=chat_messages,
        temperature=temperature,
        max_tokens=max_tokens,
    ) as stream:
        async for text in stream.text_stream:
            yield text
