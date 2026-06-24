# ADR 002: Chunking Strategy — Recursive Character Splitting

## Status
Accepted

## Context
Documents must be split into chunks for embedding and retrieval. The chunking strategy
directly impacts retrieval quality: too large and similarity search becomes imprecise;
too small and context is lost.

Options considered:
- **Fixed-size character splitting** — Simple but often breaks mid-sentence
- **Recursive character splitting** — Tries natural boundaries (paragraphs, sentences, words)
- **Semantic chunking** — Uses embeddings to find natural topic boundaries
- **Document-structure aware** — Split by headers/sections first, then subdivide

## Decision
Use **recursive character splitting** with ~800 character chunks and ~100 character overlap,
applied AFTER initial section-level splitting by document headers.

## Rationale

### Two-phase approach
1. **Phase 1 (Loaders):** Split documents at structural boundaries (headings in Markdown/DOCX,
   pages in PDF). This preserves section-level metadata.
2. **Phase 2 (Chunker):** Apply recursive splitting to sections that exceed chunk_size.
   This ensures each chunk is small enough for precise retrieval.

### Why 800 characters (~200 tokens)?
- Large enough to contain a complete thought or Q&A pair
- Small enough that cosine similarity remains discriminative
- Empirically validated: chunks in the 100-500 token range perform best in RAG benchmarks
- Balances retrieval precision against context completeness

### Why 100 character overlap?
- Prevents loss of information at chunk boundaries
- A sentence split across two chunks remains retrievable in at least one
- 12.5% overlap is a standard ratio that doesn't waste too much storage

### Why recursive splitting?
- Respects natural text boundaries (paragraph > sentence > word)
- Avoids splitting mid-word or mid-sentence when possible
- Better semantic coherence within each chunk compared to fixed-size

## Consequences
- **Positive:** Good retrieval precision, preserves metadata, handles varied document formats.
- **Negative:** Not optimal for every document type (tables, code blocks may get split poorly).
- **Future improvement:** Add semantic chunking as an option for high-value documents where
  spending more compute on chunking is justified by better retrieval quality.
