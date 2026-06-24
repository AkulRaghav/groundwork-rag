# ADR 004: LLM Provider Abstraction Layer

## Status
Accepted

## Context
We need to support multiple LLM providers (OpenAI and Anthropic) and potentially others
in the future. The generation layer should be provider-agnostic so switching or A/B testing
is a config change, not a code change.

## Decision
Build a thin abstraction layer in `app/generation/llm_provider.py` that:
1. Reads the provider from `LLM_PROVIDER` environment variable
2. Routes to the appropriate API client (OpenAI or Anthropic)
3. Returns a standardized `LLMResponse` object regardless of provider
4. Supports both synchronous and async streaming interfaces

## Design

```python
# Unified interface:
response = get_llm_response(messages, temperature, max_tokens)  # -> LLMResponse
async for token in stream_llm_response(messages):               # -> AsyncIterator[str]
```

Both providers receive the same message format and return the same response structure.
Provider-specific differences (e.g., Anthropic's separate system parameter) are handled
internally.

## Rationale

### Why not use LangChain's ChatModel abstraction?
- LangChain's abstraction is heavier and introduces significant dependency coupling
- Our needs are simple: send messages, get text back
- Direct API client usage gives better control over streaming, token tracking, and error handling
- Fewer moving parts = easier to debug and maintain

### Why environment variable, not a factory pattern?
- Single config value (`LLM_PROVIDER=openai` or `anthropic`) is the simplest UX
- No runtime switching needed — provider is fixed per deployment
- Can still A/B test by deploying two instances with different configs

## Consequences
- **Positive:** Swap providers with zero code changes; both sync and streaming supported.
- **Negative:** Need to maintain two client implementations; new providers require new code.
- **Extension:** Adding a new provider (e.g., Google Gemini, local Ollama) requires
  adding a new `_call_<provider>` and `_stream_<provider>` function — ~30 lines each.

## Future Considerations
- Add response caching for deterministic queries (temperature=0)
- Add automatic fallback: if primary provider fails, try secondary
- Add cost tracking per provider for comparison
