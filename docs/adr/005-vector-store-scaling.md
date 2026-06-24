# ADR 005: Vector Store Scaling — Migration Path to Production

## Status
Proposed (not yet implemented)

## Context
ChromaDB serves well for development and small-scale deployment (<100K chunks, single instance).
For production scale, we need a plan to migrate to a managed vector database that supports:
- Horizontal scaling
- High availability
- Multi-tenant isolation
- Real-time index updates without downtime

## Migration Options

### Option A: Pinecone (Recommended for SaaS)
- **Pros:** Fully managed, serverless option, automatic scaling, built-in metadata filtering
- **Cons:** Cloud-only, cost scales with storage + queries, vendor lock-in
- **Migration effort:** ~4 hours (implement `PineconeVectorStore` class with same interface)
- **When:** >500K chunks, need multi-region, or need 99.9% uptime guarantee

### Option B: Weaviate (Recommended for self-hosted)
- **Pros:** Self-hosted or cloud, GraphQL API, built-in hybrid search, good for on-prem
- **Cons:** More infrastructure to manage, requires Kubernetes for HA
- **Migration effort:** ~6 hours (client differences, schema setup)
- **When:** On-premise requirement, already have Kubernetes, need custom vector operations

### Option C: pgvector (PostgreSQL extension)
- **Pros:** Reuses existing Postgres infrastructure, ACID transactions, familiar SQL
- **Cons:** Not purpose-built for vector search, limited to ~5M vectors efficiently
- **Migration effort:** ~3 hours
- **When:** Already heavily using PostgreSQL, moderate scale, want transactional consistency

## Migration Strategy

### Step 1: Interface Compliance
The current `VectorStore` class exposes these methods:
```python
add_documents(chunks, embeddings) -> int
similarity_search(query_embedding, top_k, metadata_filter) -> list[tuple[Document, float]]
get_all_sources() -> list[str]
clear() -> None
document_count -> int
```

Any new implementation must satisfy this interface.

### Step 2: Data Migration Script
```python
# Pseudocode for migration
old_store = ChromaVectorStore(path="./data/chroma_db")
new_store = PineconeVectorStore(api_key=..., index_name=...)

# Export all documents with embeddings from ChromaDB
all_data = old_store._collection.get(include=["documents", "metadatas", "embeddings"])

# Batch upsert to new store
new_store.batch_upsert(all_data)
```

### Step 3: Blue-Green Deployment
1. Deploy new store alongside old store
2. Run dual-writes for new ingestions
3. Validate retrieval quality on both
4. Switch reads to new store
5. Decommission old store

## Consequences
- **Positive:** Clear upgrade path documented; interface abstraction makes swap trivial.
- **Negative:** Each provider has different performance characteristics and query semantics.
- **Risk:** Metadata filtering syntax differs between providers (requires adapter logic).

## Decision Criteria
Migrate when ANY of these is true:
- [ ] Knowledge base exceeds 500K chunks
- [ ] Need <100ms p99 latency at >100 QPS
- [ ] Need multi-region or HA deployment
- [ ] Need multi-tenant data isolation at infrastructure level
