"""API request/response models (Pydantic schemas)."""

from typing import Optional

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """Request body for /chat endpoint."""

    session_id: Optional[str] = Field(
        None, description="Session ID for conversation continuity"
    )
    message: str = Field(
        ..., description="User's question", min_length=1, max_length=4000
    )
    metadata_filter: Optional[dict] = Field(
        None, description="Optional metadata filter for retrieval"
    )
    stream: bool = Field(False, description="Whether to stream the response")


class SourceInfo(BaseModel):
    """Citation source information."""

    source: str = Field(..., description="Source document filename or URL")
    section_title: str = Field("", description="Section within the source document")
    relevance_score: float = Field(0.0, description="Relevance score from retrieval")


class ChatResponse(BaseModel):
    """Response body for /chat endpoint."""

    answer: str = Field(..., description="The assistant's answer")
    sources: list[SourceInfo] = Field(default_factory=list, description="Cited sources")
    session_id: str = Field(..., description="Session ID for follow-up questions")
    tokens_used: int = Field(0, description="Total tokens used for this response")
    latency_ms: float = Field(0.0, description="End-to-end latency in milliseconds")
    model_used: str = Field("", description="LLM model used for generation")
    query_rewritten: str = Field(
        "", description="Rewritten query (if condensed from follow-up)"
    )


class IngestRequest(BaseModel):
    """Request body for /ingest endpoint."""

    clear_existing: bool = Field(
        False, description="Clear existing data before ingesting"
    )


class IngestResponse(BaseModel):
    """Response body for /ingest endpoint."""

    status: str = Field(..., description="Ingestion status")
    chunks_processed: int = Field(0, description="Number of chunks stored")
    sources: list[str] = Field(
        default_factory=list, description="List of ingested sources"
    )


class HealthResponse(BaseModel):
    """Response body for /health endpoint."""

    status: str = "healthy"
    document_count: int = 0
    active_sessions: int = 0
    llm_provider: str = ""


class FeedbackRequest(BaseModel):
    """Request body for feedback endpoint."""

    session_id: str = Field(..., description="Session the feedback relates to")
    message_index: int = Field(..., description="Index of the message being rated")
    rating: str = Field(..., description="'thumbs_up' or 'thumbs_down'")
    comment: Optional[str] = Field(None, description="Optional feedback comment")


class StatsResponse(BaseModel):
    """Response for /stats endpoint."""

    total_queries_today: int = 0
    average_latency_ms: float = 0.0
    p95_latency_ms: float = 0.0
    total_tokens_today: int = 0
    estimated_cost_today_usd: float = 0.0
    not_found_queries: list[str] = Field(default_factory=list)
    active_sessions: int = 0
    document_count: int = 0
