"""Integration tests for the FastAPI endpoints.

Tests the API layer including authentication, validation, and error handling.
Uses httpx test client (no real LLM calls — would need mocking for full integration).
"""

import pytest
from fastapi.testclient import TestClient

from app.api.app import create_app
from app.config import settings


@pytest.fixture
def client():
    """Create a test client for the FastAPI app."""
    app = create_app()
    return TestClient(app)


@pytest.fixture(autouse=True)
def disable_auth(monkeypatch):
    """Disable API key auth for tests by default."""
    monkeypatch.setattr(settings, "api_key", "")


class TestHealthEndpoint:
    """Tests for /health."""

    def test_health_returns_200(self, client):
        response = client.get("/api/v1/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] in ("healthy", "degraded")

    def test_root_health(self, client):
        response = client.get("/health")
        assert response.status_code == 200


class TestChatEndpoint:
    """Tests for /chat input validation."""

    def test_empty_message_rejected(self, client):
        response = client.post("/api/v1/chat", json={"message": ""})
        assert response.status_code == 422 or response.status_code == 400

    def test_message_too_long_rejected(self, client, monkeypatch):
        monkeypatch.setattr(settings, "max_input_length", 100)
        response = client.post("/api/v1/chat", json={"message": "x" * 200})
        assert response.status_code == 400

    def test_missing_message_field(self, client):
        response = client.post("/api/v1/chat", json={})
        assert response.status_code == 422


class TestAuthentication:
    """Tests for API key authentication."""

    def test_no_auth_when_key_not_configured(self, client, monkeypatch):
        """When API_KEY is empty, auth is disabled (dev mode)."""
        monkeypatch.setattr(settings, "api_key", "")
        response = client.get("/api/v1/health")
        assert response.status_code == 200

    def test_missing_key_returns_401(self, client, monkeypatch):
        """When API key is configured, missing header returns 401."""
        monkeypatch.setattr(settings, "api_key", "test-secret-key")
        response = client.get("/api/v1/stats")
        assert response.status_code == 401

    def test_wrong_key_returns_403(self, client, monkeypatch):
        """Wrong API key returns 403."""
        monkeypatch.setattr(settings, "api_key", "correct-key")
        response = client.get("/api/v1/stats", headers={"X-API-Key": "wrong-key"})
        assert response.status_code == 403

    def test_correct_key_passes(self, client, monkeypatch):
        """Correct API key allows access."""
        monkeypatch.setattr(settings, "api_key", "my-secret")
        response = client.get("/api/v1/health", headers={"X-API-Key": "my-secret"})
        assert response.status_code == 200


class TestSessionEndpoint:
    """Tests for session management."""

    def test_delete_nonexistent_session(self, client):
        response = client.delete("/api/v1/session/nonexistent-id")
        assert response.status_code == 404


class TestFeedbackEndpoint:
    """Tests for feedback submission."""

    def test_valid_feedback(self, client):
        response = client.post(
            "/api/v1/feedback",
            json={
                "session_id": "test-session",
                "message_index": 0,
                "rating": "thumbs_up",
            },
        )
        assert response.status_code == 200

    def test_invalid_rating_rejected(self, client):
        response = client.post(
            "/api/v1/feedback",
            json={
                "session_id": "test-session",
                "message_index": 0,
                "rating": "invalid",
            },
        )
        assert response.status_code == 400


class TestErrorHandling:
    """Tests that errors don't leak internal details."""

    def test_no_stack_trace_in_errors(self, client, monkeypatch):
        """Error responses should never contain stack traces."""
        # The 404 on nonexistent session is a good test
        response = client.delete("/api/v1/session/fake")
        data = response.json()
        assert "traceback" not in str(data).lower()
        assert "file" not in str(data).lower() or "not found" in str(data).lower()
