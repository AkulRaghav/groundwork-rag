"""FastAPI routes for the RAG Support Assistant API.

Endpoints:
- POST /chat        — Ask a question (supports streaming via SSE)
- POST /ingest      — Trigger document ingestion
- GET  /health      — Health check
- DELETE /session/{session_id} — Clear conversation memory
- POST /feedback    — Submit thumbs up/down on a response
- GET  /stats       — Query statistics (admin)
- GET  /sources     — List ingested documents
"""

import asyncio
import json
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse

from app.api.middleware import validate_chat_input, verify_api_key
from app.api.models import (
    ChatRequest,
    ChatResponse,
    FeedbackRequest,
    HealthResponse,
    IngestRequest,
    IngestResponse,
    SourceInfo,
    StatsResponse,
)
from app.api.stats import get_stats_tracker
from app.config import settings
from app.generation.prompts import NOT_FOUND_RESPONSE
from app.generation.rag_chain import answer_question, stream_answer
from app.ingestion.pipeline import run_ingestion_pipeline
from app.logging_config import get_logger
from app.memory.session_manager import get_session_manager
from app.retrieval.bm25_search import get_bm25_index
from app.retrieval.embeddings import embed_texts
from app.retrieval.vector_store import get_vector_store

logger = get_logger(__name__)

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint - verifies the system is operational."""
    try:
        store = get_vector_store()
        sessions = get_session_manager()
        return HealthResponse(
            status="healthy",
            document_count=store.document_count,
            active_sessions=sessions.active_session_count,
            llm_provider=settings.llm_provider,
        )
    except Exception as e:
        logger.error("health_check_failed", error=str(e))
        return HealthResponse(status="degraded")


@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    _api_key: str = Depends(verify_api_key),
):
    """Process a chat message and return an AI response with citations.

    Supports conversation continuity via session_id. Follow-up questions
    are automatically rewritten using conversation history.
    """
    # Validate input
    message = validate_chat_input(request.message)

    # Get or create session
    session_mgr = get_session_manager()
    session = session_mgr.get_or_create_session(request.session_id)

    # Handle streaming response
    if request.stream:
        return StreamingResponse(
            _stream_chat(
                message,
                session.session_id,
                session.chat_history,
                request.metadata_filter,
            ),
            media_type="text/event-stream",
        )

    # Add user message to session
    session.add_user_message(message)

    try:
        # Run RAG pipeline
        response = await asyncio.to_thread(
            answer_question,
            query=message,
            chat_history=session.chat_history[:-1],  # Exclude the just-added message
            metadata_filter=request.metadata_filter,
        )

        # Add assistant response to session
        session.add_assistant_message(response.answer)

        # Track stats
        stats = get_stats_tracker()
        stats.record_query(
            query=message,
            latency_ms=response.latency_ms,
            tokens_used=response.tokens_used,
            model_used=response.model_used,
            was_not_found=(
                response.answer == NOT_FOUND_RESPONSE or response.out_of_scope
            ),
            session_id=session.session_id,
        )

        return ChatResponse(
            answer=response.answer,
            sources=[SourceInfo(**s) for s in response.sources],
            session_id=session.session_id,
            tokens_used=response.tokens_used,
            latency_ms=round(response.latency_ms, 1),
            model_used=response.model_used,
            query_rewritten=response.query_rewritten,
        )

    except Exception as e:
        # Never leak internal errors to the client
        logger.error("chat_endpoint_error", error=str(e), session_id=session.session_id)
        raise HTTPException(
            status_code=500,
            detail="An internal error occurred while processing your request.",
        )


async def _stream_chat(
    message: str,
    session_id: str,
    chat_history: list[dict],
    metadata_filter: Optional[dict],
):
    """Generator for streaming chat responses via SSE."""
    try:
        async for chunk in stream_answer(
            query=message,
            chat_history=chat_history,
            metadata_filter=metadata_filter,
        ):
            yield f"data: {json.dumps({'content': chunk})}\n\n"
        yield "data: [DONE]\n\n"
    except Exception as e:
        logger.error("stream_error", error=str(e))
        yield f"data: {json.dumps({'error': 'Stream interrupted'})}\n\n"


@router.post("/ingest", response_model=IngestResponse)
async def ingest_documents(
    request: IngestRequest = IngestRequest(),
    _api_key: str = Depends(verify_api_key),
):
    """Trigger document ingestion from /data/raw and configured URLs.

    Loads, chunks, embeds, and stores documents in the vector store.
    """
    try:
        store = get_vector_store()

        if request.clear_existing:
            store.clear()

        # Run ingestion pipeline
        chunks = await asyncio.to_thread(run_ingestion_pipeline)

        if not chunks:
            return IngestResponse(
                status="no_documents_found",
                chunks_processed=0,
                sources=[],
            )

        # Generate embeddings
        texts = [chunk.page_content for chunk in chunks]
        embeddings = await asyncio.to_thread(embed_texts, texts)

        # Store in vector store
        added = store.add_documents(chunks, embeddings)

        # Rebuild BM25 index
        bm25 = get_bm25_index()
        bm25.build_index(chunks)

        sources = list(set(c.metadata.get("source", "unknown") for c in chunks))

        logger.info("ingestion_complete", chunks=added, sources=len(sources))

        return IngestResponse(
            status="success",
            chunks_processed=added,
            sources=sources,
        )

    except Exception as e:
        logger.error("ingestion_error", error=str(e))
        raise HTTPException(
            status_code=500,
            detail="An error occurred during document ingestion.",
        )


@router.delete("/session/{session_id}")
async def delete_session(
    session_id: str,
    _api_key: str = Depends(verify_api_key),
):
    """Clear a conversation session's memory."""
    session_mgr = get_session_manager()
    deleted = session_mgr.delete_session(session_id)
    if deleted:
        return {"status": "deleted", "session_id": session_id}
    raise HTTPException(status_code=404, detail="Session not found.")


@router.post("/feedback")
async def submit_feedback(
    request: FeedbackRequest,
    _api_key: str = Depends(verify_api_key),
):
    """Submit feedback (thumbs up/down) on a response."""
    if request.rating not in ("thumbs_up", "thumbs_down"):
        raise HTTPException(
            status_code=400, detail="Rating must be 'thumbs_up' or 'thumbs_down'."
        )

    stats = get_stats_tracker()
    stats.record_feedback(
        session_id=request.session_id,
        message_index=request.message_index,
        rating=request.rating,
        comment=request.comment or "",
    )
    return {"status": "recorded"}


@router.get("/stats", response_model=StatsResponse)
async def get_stats(_api_key: str = Depends(verify_api_key)):
    """Get query statistics for monitoring and admin dashboard."""
    stats = get_stats_tracker()
    store = get_vector_store()
    sessions = get_session_manager()

    return StatsResponse(
        total_queries_today=stats.total_queries_today,
        average_latency_ms=round(stats.average_latency_ms, 1),
        p95_latency_ms=round(stats.p95_latency_ms, 1),
        total_tokens_today=stats.total_tokens_today,
        estimated_cost_today_usd=round(stats.estimated_cost_today_usd, 4),
        not_found_queries=stats.not_found_queries,
        active_sessions=sessions.active_session_count,
        document_count=store.document_count,
    )


@router.get("/sources")
async def list_sources(_api_key: str = Depends(verify_api_key)):
    """List all documents currently in the knowledge base."""
    store = get_vector_store()
    sources = store.get_all_sources()
    return {"sources": sources, "count": len(sources)}
