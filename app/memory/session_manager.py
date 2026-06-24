"""Session/conversation memory manager.

Manages per-session conversation history for multi-turn Q&A.
Uses in-memory storage with TTL-based expiry for simplicity.
In production, this could be backed by Redis or a database.
"""

import time
import uuid
from dataclasses import dataclass, field
from typing import Optional

from app.logging_config import get_logger

logger = get_logger(__name__)

# Session TTL: 1 hour of inactivity
SESSION_TTL_SECONDS = 3600


@dataclass
class Session:
    """Represents a conversation session."""

    session_id: str
    messages: list[dict] = field(default_factory=list)
    created_at: float = field(default_factory=time.time)
    last_active: float = field(default_factory=time.time)

    def add_user_message(self, content: str) -> None:
        """Add a user message to the session."""
        self.messages.append({"role": "user", "content": content})
        self.last_active = time.time()

    def add_assistant_message(self, content: str) -> None:
        """Add an assistant response to the session."""
        self.messages.append({"role": "assistant", "content": content})
        self.last_active = time.time()

    @property
    def chat_history(self) -> list[dict]:
        """Get conversation history (all messages)."""
        return self.messages

    @property
    def is_expired(self) -> bool:
        """Check if session has expired due to inactivity."""
        return (time.time() - self.last_active) > SESSION_TTL_SECONDS


class SessionManager:
    """Manages conversation sessions with automatic cleanup."""

    def __init__(self):
        self._sessions: dict[str, Session] = {}

    def create_session(self) -> str:
        """Create a new session and return its ID."""
        session_id = str(uuid.uuid4())
        self._sessions[session_id] = Session(session_id=session_id)
        logger.info("session_created", session_id=session_id)
        return session_id

    def get_session(self, session_id: str) -> Optional[Session]:
        """Get a session by ID, or None if not found/expired."""
        session = self._sessions.get(session_id)
        if session is None:
            return None
        if session.is_expired:
            self.delete_session(session_id)
            return None
        return session

    def get_or_create_session(self, session_id: Optional[str] = None) -> Session:
        """Get an existing session or create a new one."""
        if session_id:
            session = self.get_session(session_id)
            if session:
                return session

        # Create new session
        new_id = session_id or str(uuid.uuid4())
        session = Session(session_id=new_id)
        self._sessions[new_id] = session
        logger.info("session_created", session_id=new_id)
        return session

    def delete_session(self, session_id: str) -> bool:
        """Delete a session and its history."""
        if session_id in self._sessions:
            del self._sessions[session_id]
            logger.info("session_deleted", session_id=session_id)
            return True
        return False

    def cleanup_expired(self) -> int:
        """Remove all expired sessions. Returns count of removed sessions."""
        expired = [sid for sid, s in self._sessions.items() if s.is_expired]
        for sid in expired:
            del self._sessions[sid]
        if expired:
            logger.info("expired_sessions_cleaned", count=len(expired))
        return len(expired)

    @property
    def active_session_count(self) -> int:
        """Number of active (non-expired) sessions."""
        return sum(1 for s in self._sessions.values() if not s.is_expired)


# Module-level singleton
_session_manager: Optional[SessionManager] = None


def get_session_manager() -> SessionManager:
    """Get or create the session manager singleton."""
    global _session_manager
    if _session_manager is None:
        _session_manager = SessionManager()
    return _session_manager
