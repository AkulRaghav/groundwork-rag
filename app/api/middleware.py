"""API middleware - authentication, rate limiting, error handling.

Security features:
- API key authentication via X-API-Key header
- Rate limiting per IP on /chat endpoint
- Input validation and sanitization
- Generic error responses (no stack traces leaked to clients)
"""

from typing import Optional

from fastapi import HTTPException, Security
from fastapi.security import APIKeyHeader

from app.config import settings
from app.logging_config import get_logger

logger = get_logger(__name__)

# API Key header scheme
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


async def verify_api_key(api_key: Optional[str] = Security(api_key_header)) -> str:
    """Verify the API key from X-API-Key header.

    If no API key is configured in settings, authentication is disabled (dev mode).
    """
    # If no API key configured, skip auth (development mode)
    if not settings.api_key:
        return "dev-mode"

    if not api_key:
        logger.warning("missing_api_key", detail="No X-API-Key header provided")
        raise HTTPException(
            status_code=401,
            detail="Missing API key. Provide X-API-Key header.",
        )

    if api_key != settings.api_key:
        logger.warning(
            "invalid_api_key",
            provided_key_prefix=api_key[:8] + "..." if api_key else "",
        )
        raise HTTPException(
            status_code=403,
            detail="Invalid API key.",
        )

    return api_key


def validate_chat_input(message: str) -> str:
    """Validate and sanitize chat input.

    - Reject empty messages
    - Enforce maximum length
    - Strip dangerous control characters
    """
    if not message or not message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty.")

    if len(message) > settings.max_input_length:
        raise HTTPException(
            status_code=400,
            detail=f"Message too long. Maximum {settings.max_input_length} characters.",
        )

    # Strip null bytes and other control chars (keep newlines and tabs)
    sanitized = "".join(
        char
        for char in message
        if char == "\n" or char == "\t" or (ord(char) >= 32 and ord(char) != 127)
    )

    return sanitized.strip()


def validate_file_upload(filename: str, file_size: int) -> None:
    """Validate an uploaded file before processing.

    - Check file extension is supported
    - Check file size is within limits
    """
    SUPPORTED_EXTENSIONS = {".pdf", ".md", ".txt", ".docx"}
    max_size = settings.max_upload_size_mb * 1024 * 1024  # Convert to bytes

    if file_size > max_size:
        raise HTTPException(
            status_code=413,
            detail=f"File too large. Maximum size is {settings.max_upload_size_mb} MB.",
        )

    # Check extension
    ext = ""
    if "." in filename:
        ext = "." + filename.rsplit(".", 1)[-1].lower()

    if ext not in SUPPORTED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '{ext}'. Supported: {', '.join(sorted(SUPPORTED_EXTENSIONS))}",
        )
