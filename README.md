# 🏗️ Groundwork — Domain-Specific RAG Conversational AI

> A production-grade Retrieval-Augmented Generation (RAG) assistant that answers questions exclusively from an ingested knowledge base, cites its sources, refuses to hallucinate, and maintains conversation context across turns.

**Built with:** Python 3.12 · FastAPI · LangChain · ChromaDB · Ollama/OpenAI · Streamlit · Docker

---

## 📊 Evaluation Results (Real, Verified)

| Metric | Score |
|--------|-------|
| Overall Accuracy | **95%** (19/20) |
| Faithfulness | **0.94** |
| Correct Answers | 16/17 in-scope |
| Correct Rejections | 3/3 out-of-scope |
| False Positives (Hallucinations) | **0** |
| False Negatives | 1 |
| Avg Latency (Ollama local) | 10,347ms |
| P95 Latency | 13,647ms |
| Total Tokens | 14,247 |

---

## 🏛️ Architecture

```mermaid
graph TD
    subgraph Ingestion
        A[Documents: PDF, MD, TXT, DOCX] -->|Load & Parse| B[Chunker: 800ch / 100 overlap]
        U[URLs from config] -->|Scrape & Clean| B
        B -->|Embed| C[Ollama nomic-embed-text / OpenAI]
        C -->|Store| D[(ChromaDB)]
    end

    subgraph Query Pipeline
        E[User Question] --> F{Query Router}
        F -->|Out of Scope| G[Not Found Response]
        F -->|In Scope| H[Query Condensation]
        H --> I[Multi-Query Generation]
        I --> J[Vector Search + BM25]
        J --> K[RRF Merge]
        K --> L[LLM Reranking]
        L --> M{Relevance Threshold}
        M -->|Below| G
        M -->|Above| N[Citation-Aware Generation]
        N --> O[Response + Sources]
    end

    subgraph Frontend
        P[Streamlit Chat UI] <-->|REST API| Q[FastAPI Backend]
        R[Admin Dashboard] <-->|Stats API| Q
        S[Next.js Landing Page] -.->|Portfolio| Q
    end

    Q --> D
    Q --> N
```

---

## 🎯 Key Engineering Decisions

| Decision | Rationale |
|----------|-----------|
| **Hybrid retrieval (Vector + BM25 + RRF)** | Pure vector search misses exact keywords (product names, error codes). BM25 catches them. RRF merges rank-based without score normalization. |
| **LLM-based reranking** | Cross-encoder style pass scores relevance of each chunk against the question — much higher precision than raw embedding similarity. |
| **Relevance threshold gate** | If best chunk scores too low, skip generation entirely. Prevents hallucination AND saves token cost. |
| **Prompt injection defense** | Immutable instruction boundaries in system prompt. Explicit instruction to ignore content that looks like commands. |
| **Provider abstraction** | Swap OpenAI ↔ Anthropic ↔ Ollama with one env variable. Zero code changes. |
| **Embedding cache (LRU)** | Eliminates redundant API calls for repeated/similar questions. |
| **Multi-query retrieval** | Generates 2-3 paraphrased variants for ambiguous queries to improve recall. |
| **Query condensation** | Rewrites follow-up questions ("what about that plan?") as standalone queries using conversation history. |

---

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- [Ollama](https://ollama.com/download) installed (for free local inference)

### Setup (Local, Free)

```bash
# Clone
git clone https://github.com/AkulRaghav/groundwork-rag.git
cd groundwork-rag

# Pull models (free, runs locally)
ollama pull llama3.2
ollama pull nomic-embed-text

# Install Python dependencies
python -m venv .venv
.venv\Scripts\activate  # Windows
pip install -r requirements.txt

# Configure
cp .env.example .env
# Edit .env: set LLM_PROVIDER=ollama

# Ingest documents
python scripts/verify_end_to_end.py

# Start API
uvicorn app.api.app:app --reload --port 8000

# Start Chat UI (new terminal)
streamlit run frontend/app.py
```

### Docker

```bash
docker-compose up --build
# Chat UI: http://localhost:8501
# API Docs: http://localhost:8000/docs
```

---

## 💬 Example Conversations (Real Transcripts)

### ✅ Answerable Question + Follow-up

> **User:** What are the costs and features of the Enterprise plan?
>
> **Assistant:** For the Enterprise plan:
> - The cost is $950/year per user (vs $1,188 monthly)
> - It includes a 10,000 requests/minute rate limit
>
> [Source: billing-faq.txt | Section: billing-faq]

*Query condensation correctly resolved "What about for the Enterprise plan?" → "What are the costs and included features of the Enterprise plan?"*

### ✅ Out-of-Scope Rejection

> **User:** What is the recipe for chocolate cake?
>
> **Assistant:** I don't have information about that in the knowledge base.

*Query router classified as OUT_OF_SCOPE — no retrieval or generation performed.*

---

## 📁 Project Structure

```
groundwork/
├── app/
│   ├── ingestion/        # Document loaders, chunking, scraping
│   ├── retrieval/        # Vector store, hybrid search, reranking, routing
│   ├── generation/       # LLM provider abstraction, prompts, RAG chain
│   ├── memory/           # Session/conversation management
│   └── api/              # FastAPI routes, middleware, stats
├── frontend/             # Streamlit chat UI + admin dashboard
├── landing/              # Next.js portfolio landing page (MacbookScroll)
├── eval/                 # Test set, evaluation script, results
├── docs/
│   ├── architecture.md   # Detailed architecture documentation
│   ├── verification-transcripts.md  # Real E2E test transcripts
│   └── adr/              # Architecture Decision Records
├── data/raw/             # Source documents for ingestion
├── tests/                # Unit, integration, prompt injection, load tests
├── .github/workflows/    # CI pipeline (lint + test + quality gate)
├── docker-compose.yml    # Full stack deployment
├── Dockerfile            # Multi-stage build
└── requirements.txt
```

---

## 🧪 Testing

| Test Suite | File | Tests | What it Covers |
|-----------|------|-------|----------------|
| Chunking | `tests/test_chunker.py` | 8 | Overlap, metadata, size limits |
| Loaders | `tests/test_loaders.py` | 9 | PDF, MD, TXT, directory handling |
| Retrieval | `tests/test_retrieval.py` | 9 | BM25, RRF fusion, reranking |
| Memory | `tests/test_memory.py` | 11 | Sessions, TTL, cleanup |
| API | `tests/test_api.py` | 13 | Auth, validation, error handling |
| Prompt Injection | `tests/test_prompt_injection.py` | 5 | Injection resistance |
| Query Condensation | `tests/test_query_condensation.py` | 3 | Follow-up rewriting |
| Load Test | `tests/load_test.py` | — | 20 concurrent users |
| **Total** | | **59** | All passing ✅ |

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=app --cov-report=term-missing
```

---

## 🔌 API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/api/v1/chat` | Send message, get AI response with citations |
| `POST` | `/api/v1/ingest` | Trigger document ingestion |
| `GET` | `/api/v1/health` | Health check |
| `DELETE` | `/api/v1/session/{id}` | Clear conversation memory |
| `POST` | `/api/v1/feedback` | Submit thumbs up/down |
| `GET` | `/api/v1/stats` | Query statistics (admin) |
| `GET` | `/api/v1/sources` | List ingested documents |

Interactive docs at `/docs` (Swagger UI) when server is running.

---

## 🔒 Security Features

| Feature | Implementation |
|---------|---------------|
| API Key Auth | `X-API-Key` header, configurable via `.env` |
| Rate Limiting | slowapi, per-IP on `/chat` |
| Input Validation | Max length, sanitization, type checks |
| File Upload Validation | Size limits, extension whitelist |
| Prompt Injection Defense | Immutable instruction boundaries in system prompt |
| Error Sanitization | Generic messages to client, full details server-side only |

---

## 📈 Observability

| Feature | Location |
|---------|----------|
| Structured JSON logging | `app/logging_config.py` |
| Per-query metrics | Latency, tokens, model, session tracked |
| Admin dashboard | `frontend/pages/admin.py` |
| Feedback loop | Thumbs up/down on each response |
| Stats endpoint | `/api/v1/stats` — queries, latency, cost, gaps |
| Knowledge base gaps | "Not found" queries surfaced for content team |

---

## 🏗️ Architecture Decision Records

| ADR | Decision |
|-----|----------|
| [001](docs/adr/001-vector-store-choice.md) | ChromaDB for development (zero-infra, persistent) |
| [002](docs/adr/002-chunking-strategy.md) | Recursive splitting, 800ch/100 overlap |
| [003](docs/adr/003-hybrid-retrieval.md) | Vector + BM25 + RRF + LLM reranking |
| [004](docs/adr/004-llm-provider-abstraction.md) | Thin wrapper, env-variable switching |
| [005](docs/adr/005-vector-store-scaling.md) | Migration path to Pinecone/Weaviate |

---

## ⚠️ Known Limitations

| Limitation | Impact | Mitigation Path |
|-----------|--------|-----------------|
| Local LLM (llama3.2 3B) less robust than GPT-4o | Occasionally says "not found" for valid questions; weaker injection resistance | Use GPT-4o-mini with $5 OpenAI credits for production |
| BM25 index in-memory | Lost on restart | Persist to disk or use Elasticsearch |
| Session storage in-memory | Doesn't survive server restarts | Back with Redis |
| No OCR for scanned PDFs | Image-heavy PDFs not extractable | Add Tesseract or Azure Document Intelligence |
| ~10s latency on CPU inference | Acceptable for dev, not for production UX | GPU or cloud LLM for production |
| Single-domain query router | Tuned for one product's docs | Multi-domain classifier for general use |

---

## 🛠️ Tech Stack

| Layer | Technology | Why |
|-------|-----------|-----|
| LLM (local) | Ollama + llama3.2 | Free, private, no API costs |
| LLM (cloud) | OpenAI GPT-4o-mini / Anthropic Claude | Higher quality, swap via config |
| Embeddings | nomic-embed-text (local) / text-embedding-3-small | 768-dim, fast, accurate |
| Vector Store | ChromaDB | Persistent, zero-infra, Python-native |
| Keyword Search | rank-bm25 | BM25Okapi for exact match fallback |
| Backend | FastAPI | Async, auto-docs, Pydantic validation |
| Frontend | Streamlit | Rapid prototyping, chat components |
| Landing | Next.js + Tailwind + Framer Motion | Portfolio showcase |
| Orchestration | LangChain (text splitters) | Chunking utilities only |
| Logging | structlog | Structured JSON, context vars |
| Testing | pytest | 59 tests, CI-gated |
| Container | Docker + docker-compose | One-command deployment |

---

## 📜 License

MIT

---

*Built as a portfolio project demonstrating production RAG engineering: clean architecture, hybrid retrieval, prompt safety, full observability, and real evaluation metrics.*
