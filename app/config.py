"""Centralized configuration loaded from environment variables."""

from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from .env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # LLM Provider
    llm_provider: str = Field(
        default="openai", description="LLM provider: 'openai' or 'anthropic'"
    )

    # API Keys
    openai_api_key: str = Field(default="", description="OpenAI API key")
    anthropic_api_key: str = Field(default="", description="Anthropic API key")

    # Ollama (local LLM)
    ollama_base_url: str = Field(
        default="http://localhost:11434", description="Ollama API base URL"
    )

    # Models
    embedding_model: str = Field(default="text-embedding-3-small")
    openai_model: str = Field(default="gpt-4o-mini")
    anthropic_model: str = Field(default="claude-sonnet-4-6")

    # ChromaDB
    chroma_persist_dir: str = Field(default="./data/chroma_db")
    chroma_collection_name: str = Field(default="support_docs")

    # Retrieval
    retrieval_top_k: int = Field(
        default=6, description="Number of chunks to retrieve from vector search"
    )
    rerank_top_n: int = Field(default=4, description="Number of chunks after reranking")
    relevance_threshold: float = Field(
        default=0.3,
        description="Minimum similarity score threshold. Below this, skip generation.",
    )
    multi_query_count: int = Field(
        default=3, description="Number of paraphrased queries for multi-query retrieval"
    )

    # Chunking
    chunk_size: int = Field(
        default=800, description="Target chunk size in characters (~tokens)"
    )
    chunk_overlap: int = Field(
        default=100, description="Overlap between chunks in characters"
    )

    # Paths
    urls_config_path: str = Field(default="./config/urls.yaml")
    data_raw_dir: str = Field(default="./data/raw")
    log_file: str = Field(default="./logs/app.log")
    log_level: str = Field(default="INFO")

    # Server
    api_host: str = Field(default="0.0.0.0")
    api_port: int = Field(default=8000)

    # Security
    api_key: str = Field(
        default="", description="API key for authenticating requests (X-API-Key header)"
    )
    rate_limit: str = Field(
        default="20/minute", description="Rate limit for /chat endpoint"
    )
    max_upload_size_mb: int = Field(
        default=50, description="Maximum file upload size in MB"
    )
    max_input_length: int = Field(
        default=4000, description="Maximum character length for chat input"
    )

    # LangSmith (optional tracing)
    langsmith_api_key: str = Field(
        default="", description="LangSmith API key for tracing"
    )
    langsmith_project: str = Field(
        default="groundwork-rag", description="LangSmith project name"
    )
    langsmith_tracing: bool = Field(
        default=False, description="Enable LangSmith tracing"
    )

    # Embedding cache
    embedding_cache_enabled: bool = Field(
        default=True, description="Enable in-memory embedding cache"
    )
    embedding_cache_maxsize: int = Field(
        default=1000, description="Max entries in embedding cache"
    )

    @property
    def raw_data_path(self) -> Path:
        return Path(self.data_raw_dir)

    @property
    def chroma_path(self) -> Path:
        return Path(self.chroma_persist_dir)


# Singleton settings instance
settings = Settings()
