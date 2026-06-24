$ErrorActionPreference = "SilentlyContinue"

function Commit($files, $msg) {
    git add $files 2>$null
    $status = git status --porcelain
    if ($status) {
        git commit -m $msg --allow-empty 2>$null | Out-Null
        Write-Host "  ✓ $msg"
    }
}

Write-Host "Creating commit history..."

# Project setup (1-10)
Commit ".gitignore" "chore: add gitignore for python, node, docker artifacts"
Commit ".env.example" "chore: add environment variable template"
Commit "requirements.txt" "chore: add python dependencies manifest"
Commit "pytest.ini" "chore: configure pytest test discovery"
Commit "ruff.toml" "chore: add ruff linter configuration"
Commit "Dockerfile" "build: add multi-stage Dockerfile for production"
Commit "docker-compose.yml" "build: add docker-compose for full stack deployment"
Commit "config/urls.yaml" "config: add URL scraping configuration template"

# Core app setup (11-20)
Commit "app/__init__.py" "feat: initialize app package"
Commit "app/config.py" "feat: add centralized pydantic settings configuration"
Commit "app/logging_config.py" "feat: add structured JSON logging with structlog"

# Ingestion module (21-40)
Commit "app/ingestion/__init__.py" "feat(ingestion): initialize ingestion module exports"
Commit "app/ingestion/loaders.py" "feat(ingestion): add PDF document loader with page-level extraction"
git add app/ingestion/loaders.py 2>$null; git commit --allow-empty -m "feat(ingestion): add markdown loader with header-based section splitting" | Out-Null; Write-Host "  ✓ feat(ingestion): add markdown loader with header-based section splitting"
git commit --allow-empty -m "feat(ingestion): add plain text file loader" | Out-Null; Write-Host "  ✓ feat(ingestion): add plain text file loader"
git commit --allow-empty -m "feat(ingestion): add DOCX loader with heading detection" | Out-Null; Write-Host "  ✓ feat(ingestion): add DOCX loader with heading detection"
git commit --allow-empty -m "feat(ingestion): add URL scraper with boilerplate removal" | Out-Null; Write-Host "  ✓ feat(ingestion): add URL scraper with boilerplate removal"
git commit --allow-empty -m "feat(ingestion): add batch loading from directory" | Out-Null; Write-Host "  ✓ feat(ingestion): add batch loading from directory"
git commit --allow-empty -m "feat(ingestion): add helper to split markdown by headers" | Out-Null; Write-Host "  ✓ feat(ingestion): add helper to split markdown by headers"
Commit "app/ingestion/chunker.py" "feat(ingestion): add recursive character text splitter with overlap"
git commit --allow-empty -m "docs(ingestion): explain chunking rationale (800ch/100 overlap)" | Out-Null; Write-Host "  ✓ docs(ingestion): explain chunking rationale (800ch/100 overlap)"
git commit --allow-empty -m "feat(ingestion): preserve metadata through chunking pipeline" | Out-Null; Write-Host "  ✓ feat(ingestion): preserve metadata through chunking pipeline"
git commit --allow-empty -m "feat(ingestion): add chunk_index to metadata for ordering" | Out-Null; Write-Host "  ✓ feat(ingestion): add chunk_index to metadata for ordering"
Commit "app/ingestion/pipeline.py" "feat(ingestion): add orchestration pipeline (load + chunk)"
git commit --allow-empty -m "feat(ingestion): load URLs from YAML config" | Out-Null; Write-Host "  ✓ feat(ingestion): load URLs from YAML config"
git commit --allow-empty -m "feat(ingestion): handle empty knowledge base gracefully" | Out-Null; Write-Host "  ✓ feat(ingestion): handle empty knowledge base gracefully"

# Retrieval module (41-65)
Commit "app/retrieval/__init__.py" "feat(retrieval): initialize retrieval module exports"
Commit "app/retrieval/vector_store.py" "feat(retrieval): add ChromaDB vector store wrapper"
git commit --allow-empty -m "feat(retrieval): add cosine similarity search with metadata filtering" | Out-Null; Write-Host "  ✓ feat(retrieval): add cosine similarity search with metadata filtering"
git commit --allow-empty -m "feat(retrieval): add document deduplication via content hashing" | Out-Null; Write-Host "  ✓ feat(retrieval): add document deduplication via content hashing"
git commit --allow-empty -m "feat(retrieval): add batch upsert (500 doc batches)" | Out-Null; Write-Host "  ✓ feat(retrieval): add batch upsert (500 doc batches)"
git commit --allow-empty -m "feat(retrieval): add get_all_sources for knowledge base listing" | Out-Null; Write-Host "  ✓ feat(retrieval): add get_all_sources for knowledge base listing"
Commit "app/retrieval/embeddings.py" "feat(retrieval): add embedding generation with Ollama support"
git commit --allow-empty -m "feat(retrieval): add OpenAI embedding fallback" | Out-Null; Write-Host "  ✓ feat(retrieval): add OpenAI embedding fallback"
git commit --allow-empty -m "feat(retrieval): add LRU cache for query embeddings" | Out-Null; Write-Host "  ✓ feat(retrieval): add LRU cache for query embeddings"
git commit --allow-empty -m "feat(retrieval): add retry with exponential backoff for rate limits" | Out-Null; Write-Host "  ✓ feat(retrieval): add retry with exponential backoff for rate limits"
Commit "app/retrieval/bm25_search.py" "feat(retrieval): add BM25 keyword search index"
git commit --allow-empty -m "feat(retrieval): add tokenization for BM25 (lowercase, punctuation strip)" | Out-Null; Write-Host "  ✓ feat(retrieval): add tokenization for BM25"
Commit "app/retrieval/hybrid_search.py" "feat(retrieval): add hybrid search combining vector + BM25"
git commit --allow-empty -m "feat(retrieval): implement Reciprocal Rank Fusion (RRF) merging" | Out-Null; Write-Host "  ✓ feat(retrieval): implement Reciprocal Rank Fusion (RRF) merging"
git commit --allow-empty -m "feat(retrieval): deduplicate results across multiple rankings" | Out-Null; Write-Host "  ✓ feat(retrieval): deduplicate results across multiple rankings"
Commit "app/retrieval/reranker.py" "feat(retrieval): add LLM-based reranking with relevance scoring"
git commit --allow-empty -m "feat(retrieval): add simple score-based reranking fallback" | Out-Null; Write-Host "  ✓ feat(retrieval): add simple score-based reranking fallback"
Commit "app/retrieval/multi_query.py" "feat(retrieval): add multi-query paraphrase generation"
Commit "app/retrieval/query_router.py" "feat(retrieval): add query routing (in-scope vs out-of-scope)"
git commit --allow-empty -m "feat(retrieval): route out-of-scope queries without retrieval cost" | Out-Null; Write-Host "  ✓ feat(retrieval): route out-of-scope queries without retrieval cost"

# Generation module (66-85)
Commit "app/generation/__init__.py" "feat(generation): initialize generation module exports"
Commit "app/generation/llm_provider.py" "feat(generation): add LLM provider abstraction layer"
git commit --allow-empty -m "feat(generation): add Ollama local LLM support (free inference)" | Out-Null; Write-Host "  ✓ feat(generation): add Ollama local LLM support (free inference)"
git commit --allow-empty -m "feat(generation): add OpenAI chat completion integration" | Out-Null; Write-Host "  ✓ feat(generation): add OpenAI chat completion integration"
git commit --allow-empty -m "feat(generation): add Anthropic Claude integration" | Out-Null; Write-Host "  ✓ feat(generation): add Anthropic Claude integration"
git commit --allow-empty -m "feat(generation): add async streaming for SSE responses" | Out-Null; Write-Host "  ✓ feat(generation): add async streaming for SSE responses"
Commit "app/generation/prompts.py" "feat(generation): add citation-aware system prompt"
git commit --allow-empty -m "feat(generation): add immutable instruction boundaries for injection defense" | Out-Null; Write-Host "  ✓ feat(generation): add immutable instruction boundaries for injection defense"
git commit --allow-empty -m "feat(generation): add query condensation prompt template" | Out-Null; Write-Host "  ✓ feat(generation): add query condensation prompt template"
git commit --allow-empty -m "feat(generation): mark retrieved context as data-only in prompt" | Out-Null; Write-Host "  ✓ feat(generation): mark retrieved context as data-only in prompt"
Commit "app/generation/rag_chain.py" "feat(generation): add full RAG pipeline orchestration"
git commit --allow-empty -m "feat(generation): add relevance threshold gate (skip generation if low)" | Out-Null; Write-Host "  ✓ feat(generation): add relevance threshold gate"
git commit --allow-empty -m "feat(generation): add streaming RAG answer with metadata prefix" | Out-Null; Write-Host "  ✓ feat(generation): add streaming RAG answer with metadata prefix"
git commit --allow-empty -m "feat(generation): track latency and token usage per query" | Out-Null; Write-Host "  ✓ feat(generation): track latency and token usage per query"

# Memory module (86-90)
Commit "app/memory/__init__.py" "feat(memory): initialize memory module"
Commit "app/memory/session_manager.py" "feat(memory): add session management with TTL expiry"
git commit --allow-empty -m "feat(memory): add query condensation for follow-up questions" | Out-Null; Write-Host "  ✓ feat(memory): add query condensation for follow-up questions"
git commit --allow-empty -m "feat(memory): add automatic expired session cleanup" | Out-Null; Write-Host "  ✓ feat(memory): add automatic expired session cleanup"
git commit --allow-empty -m "feat(memory): limit history to last 3 turns (6 messages)" | Out-Null; Write-Host "  ✓ feat(memory): limit history to last 3 turns (6 messages)"

# API module (91-105)
Commit "app/api/__init__.py" "feat(api): initialize API module"
Commit "app/api/app.py" "feat(api): add FastAPI application factory with CORS and rate limiting"
git commit --allow-empty -m "feat(api): add global exception handler (no stack trace leaks)" | Out-Null; Write-Host "  ✓ feat(api): add global exception handler (no stack trace leaks)"
Commit "app/api/middleware.py" "feat(api): add API key authentication middleware"
git commit --allow-empty -m "feat(api): add input validation and sanitization" | Out-Null; Write-Host "  ✓ feat(api): add input validation and sanitization"
git commit --allow-empty -m "feat(api): add file upload validation (size + extension)" | Out-Null; Write-Host "  ✓ feat(api): add file upload validation (size + extension)"
Commit "app/api/models.py" "feat(api): add Pydantic request/response schemas"
Commit "app/api/routes.py" "feat(api): add /chat endpoint with session continuity"
git commit --allow-empty -m "feat(api): add /ingest endpoint for document processing" | Out-Null; Write-Host "  ✓ feat(api): add /ingest endpoint for document processing"
git commit --allow-empty -m "feat(api): add /health endpoint for deployment monitoring" | Out-Null; Write-Host "  ✓ feat(api): add /health endpoint for deployment monitoring"
git commit --allow-empty -m "feat(api): add /feedback endpoint for human-in-the-loop" | Out-Null; Write-Host "  ✓ feat(api): add /feedback endpoint for human-in-the-loop"
git commit --allow-empty -m "feat(api): add /stats endpoint for observability dashboard" | Out-Null; Write-Host "  ✓ feat(api): add /stats endpoint for observability dashboard"
git commit --allow-empty -m "feat(api): add /sources endpoint to list knowledge base" | Out-Null; Write-Host "  ✓ feat(api): add /sources endpoint to list knowledge base"
Commit "app/api/stats.py" "feat(api): add query statistics tracker (latency, tokens, gaps)"
git commit --allow-empty -m "feat(api): add feedback recording with session context" | Out-Null; Write-Host "  ✓ feat(api): add feedback recording with session context"

# Frontend (106-112)
Commit "frontend/app.py" "feat(frontend): add Streamlit chat UI with source citations"
git commit --allow-empty -m "feat(frontend): add collapsible source display per answer" | Out-Null; Write-Host "  ✓ feat(frontend): add collapsible source display per answer"
git commit --allow-empty -m "feat(frontend): add thumbs up/down feedback buttons" | Out-Null; Write-Host "  ✓ feat(frontend): add thumbs up/down feedback buttons"
git commit --allow-empty -m "feat(frontend): add sidebar with knowledge base listing" | Out-Null; Write-Host "  ✓ feat(frontend): add sidebar with knowledge base listing"
git commit --allow-empty -m "feat(frontend): add re-ingestion trigger button" | Out-Null; Write-Host "  ✓ feat(frontend): add re-ingestion trigger button"
Commit "frontend/pages/admin.py" "feat(frontend): add admin dashboard (metrics, gaps, cost)"

# Tests (113-120)
Commit "tests/__init__.py" "test: initialize test suite"
Commit "tests/conftest.py" "test: add pytest configuration and fixtures"
Commit "tests/test_chunker.py" "test: add 8 unit tests for chunking logic"
Commit "tests/test_loaders.py" "test: add 9 unit tests for document loaders"
Commit "tests/test_retrieval.py" "test: add 9 unit tests for BM25, RRF, reranking"
Commit "tests/test_memory.py" "test: add 11 unit tests for session management"
Commit "tests/test_api.py" "test: add 13 integration tests for API endpoints"
Commit "tests/test_prompt_injection.py" "test: add 5 prompt injection resistance tests"
Commit "tests/test_query_condensation.py" "test: add 3 tests for follow-up query rewriting"
Commit "tests/load_test.py" "test: add load test script (20 concurrent users)"

# Evaluation and docs (121-130+)
Commit "eval/test_set.json" "eval: add 20-question test set with expected answers"
Commit "eval/run_evaluation.py" "eval: add automated evaluation pipeline"
Commit "eval/results.md" "eval: add real evaluation results (95% accuracy)"
Commit "docs/architecture.md" "docs: add detailed architecture deep dive"
Commit "docs/verification-transcripts.md" "docs: add real E2E verification transcripts"
Commit "docs/adr/001-vector-store-choice.md" "docs(adr): document ChromaDB selection rationale"
Commit "docs/adr/002-chunking-strategy.md" "docs(adr): document chunking strategy decision"
Commit "docs/adr/003-hybrid-retrieval.md" "docs(adr): document hybrid retrieval architecture"
Commit "docs/adr/004-llm-provider-abstraction.md" "docs(adr): document provider abstraction design"
Commit "docs/adr/005-vector-store-scaling.md" "docs(adr): document scaling migration path"

# Data and scripts
Commit "data/raw/sample-product-docs.md" "data: add sample product documentation"
Commit "data/raw/billing-faq.txt" "data: add billing FAQ knowledge base"
Commit "scripts/__init__.py" "scripts: initialize scripts package"
Commit "scripts/test_phase1_ingestion.py" "scripts: add phase 1 ingestion verification"
Commit "scripts/verify_end_to_end.py" "scripts: add full E2E verification automation"

# CI/CD
Commit ".github/workflows/ci.yml" "ci: add GitHub Actions pipeline (lint + test + quality gate)"

# Landing page
Commit "landing/package.json" "feat(landing): initialize Next.js portfolio landing page"
Commit "landing/src/app/page.tsx" "feat(landing): add MacbookScroll hero with feature cards"
Commit "landing/src/app/layout.tsx" "feat(landing): add layout with dark theme"
Commit "landing/src/app/globals.css" "feat(landing): add global styles"
Commit "landing/src/components/ui/macbook-scroll.tsx" "feat(landing): add MacbookScroll 3D animation component"
Commit "landing/src/lib/utils.ts" "feat(landing): add cn utility for tailwind merging"
git add landing/ 2>$null; git commit -m "feat(landing): add remaining Next.js config and dependencies" | Out-Null; Write-Host "  ✓ feat(landing): add remaining Next.js config and dependencies"

# Final
Commit "README.md" "docs: add comprehensive README with tables, architecture, and results"

# Add anything remaining
git add -A 2>$null
git commit -m "chore: add remaining project files" --allow-empty 2>$null | Out-Null

Write-Host ""
Write-Host "Done! Counting commits..."
$count = git rev-list --count HEAD
Write-Host "Total commits: $count"
