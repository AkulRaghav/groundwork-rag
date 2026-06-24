# ADR 001: Vector Store Choice — ChromaDB

## Status
Accepted

## Context
We need a vector store to persist document embeddings and support fast similarity search.
Options considered:
- **ChromaDB** — Local, embedded, zero-infrastructure, Python-native
- **Pinecone** — Managed cloud service, highly scalable, pay-per-use
- **Weaviate** — Self-hosted or cloud, GraphQL API, hybrid search built-in
- **FAISS** — Facebook's library, extremely fast but no persistence out-of-box

## Decision
Use **ChromaDB** with local persistent storage for development and initial deployment.

## Rationale
1. **Zero infrastructure** — No external service needed; runs in-process with the application.
2. **Built-in persistence** — Data survives restarts without additional setup.
3. **Good enough scale** — Handles up to ~1M documents efficiently, which covers our initial scope.
4. **Python-native** — Clean Python API, good LangChain integration.
5. **Portability** — The entire vector DB is a directory that can be volume-mounted in Docker.

## Consequences
- **Positive:** Fast local development, no cloud costs, simple Docker deployment.
- **Negative:** Single-machine limitation; no built-in horizontal scaling.
- **Migration path:** The `VectorStore` class in `app/retrieval/vector_store.py` abstracts all ChromaDB-specific code. Swapping to Pinecone or Weaviate requires implementing the same interface (add_documents, similarity_search, get_all_sources, clear) — estimated 2-4 hours of work.

## Migration Triggers
Consider migrating when:
- Knowledge base exceeds 500K chunks
- Need multi-region deployment
- Need real-time index updates from multiple writers
- Query latency at scale exceeds acceptable thresholds (>500ms for top-k search)
