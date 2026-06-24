# ADR 003: Hybrid Retrieval — Vector Search + BM25 + Reranking

## Status
Accepted

## Context
Pure vector similarity search misses exact keyword matches (product names, error codes,
acronyms). Pure keyword search misses semantic meaning. We need a strategy that captures both.

Options considered:
- **Vector-only** — Fast, good for semantic similarity, misses exact matches
- **BM25-only** — Great for keywords, no semantic understanding
- **Hybrid (vector + BM25) with RRF fusion** — Best of both worlds
- **Learned sparse retrieval (SPLADE)** — Emerging approach, more complex to deploy

## Decision
Use **hybrid retrieval** combining vector similarity search (OpenAI embeddings) with
BM25 keyword search, merged via Reciprocal Rank Fusion (RRF), followed by LLM-based reranking.

## Architecture

```
User Query
    ├── Vector Search (top-6) ──────┐
    │                                ├── RRF Merge ── Rerank ── Top-4
    └── BM25 Keyword Search (top-6) ┘
```

## Rationale

### Why RRF fusion (not score normalization)?
- RRF is **rank-based**, not score-based — no need to normalize incompatible score scales
- Robust: a document ranked highly in both lists gets boosted regardless of absolute scores
- Formula: `score(d) = Σ 1/(k + rank_i(d))` with k=60 (standard from the original paper)

### Why LLM-based reranking?
- Cross-encoder style scoring captures nuanced relevance that embeddings miss
- The LLM can judge "is this chunk actually answering THIS specific question?"
- Worth the extra cost (~$0.001/query) for significantly better precision in final results
- Falls back to simple score-based ranking when cost is a concern

### Why a relevance threshold?
- If the best chunk scores below 0.3 (configurable), skip generation entirely
- Prevents hallucination on queries where no good context exists
- Saves token costs on obviously unanswerable queries

## Consequences
- **Positive:** Catches both semantic and keyword matches; high precision after reranking.
- **Negative:** Higher latency (~200ms extra for BM25 + reranking); higher cost per query.
- **Tradeoff control:** Multi-query and LLM reranking can be toggled off for faster/cheaper mode.

## Metrics to Monitor
- Retrieval precision (via RAGAS context_precision)
- Latency breakdown (vector search vs BM25 vs reranking)
- False-negative rate ("not found" on answerable questions)
