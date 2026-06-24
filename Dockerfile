# Multi-stage Dockerfile for Groundwork RAG Assistant
# Stage 1: Build dependencies
# Stage 2: Slim runtime

# ============================================================================
# Stage 1: Builder
# ============================================================================
FROM python:3.12-slim AS builder

WORKDIR /build

# Install build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# ============================================================================
# Stage 2: Runtime
# ============================================================================
FROM python:3.12-slim AS runtime

WORKDIR /app

# Install runtime system dependencies (for lxml, etc.)
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy installed Python packages from builder
COPY --from=builder /install /usr/local

# Copy application code
COPY app/ ./app/
COPY config/ ./config/
COPY data/raw/ ./data/raw/
COPY frontend/ ./frontend/
COPY scripts/ ./scripts/

# Create necessary directories
RUN mkdir -p /app/data/chroma_db /app/logs

# Set environment variables
ENV PYTHONPATH=/app
ENV PYTHONUNBUFFERED=1

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=10s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Default command: run the API server
CMD ["uvicorn", "app.api.app:app", "--host", "0.0.0.0", "--port", "8000"]
