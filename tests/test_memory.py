"""Unit tests for session/conversation memory management."""

import time
import pytest

from app.memory.session_manager import Session, SessionManager


class TestSession:
    """Tests for the Session dataclass."""

    def test_add_messages(self):
        session = Session(session_id="test-123")
        session.add_user_message("hello")
        session.add_assistant_message("hi there")

        assert len(session.chat_history) == 2
        assert session.chat_history[0] == {"role": "user", "content": "hello"}
        assert session.chat_history[1] == {"role": "assistant", "content": "hi there"}

    def test_expiry(self):
        session = Session(session_id="old")
        # Simulate old timestamp
        session.last_active = time.time() - 7200  # 2 hours ago
        assert session.is_expired

    def test_not_expired(self):
        session = Session(session_id="new")
        assert not session.is_expired


class TestSessionManager:
    """Tests for the SessionManager."""

    def test_create_session(self):
        mgr = SessionManager()
        sid = mgr.create_session()
        assert sid is not None
        assert mgr.get_session(sid) is not None

    def test_get_nonexistent_session(self):
        mgr = SessionManager()
        assert mgr.get_session("nonexistent") is None

    def test_delete_session(self):
        mgr = SessionManager()
        sid = mgr.create_session()
        assert mgr.delete_session(sid) is True
        assert mgr.get_session(sid) is None

    def test_delete_nonexistent_returns_false(self):
        mgr = SessionManager()
        assert mgr.delete_session("nonexistent") is False

    def test_get_or_create_existing(self):
        mgr = SessionManager()
        sid = mgr.create_session()
        session = mgr.get_or_create_session(sid)
        assert session.session_id == sid

    def test_get_or_create_new(self):
        mgr = SessionManager()
        session = mgr.get_or_create_session(None)
        assert session.session_id is not None
        assert mgr.active_session_count == 1

    def test_cleanup_expired(self):
        mgr = SessionManager()
        sid = mgr.create_session()
        # Make session expired
        mgr._sessions[sid].last_active = time.time() - 7200
        removed = mgr.cleanup_expired()
        assert removed == 1
        assert mgr.active_session_count == 0

    def test_active_count(self):
        mgr = SessionManager()
        mgr.create_session()
        mgr.create_session()
        assert mgr.active_session_count == 2
