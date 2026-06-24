"""Unit tests for query condensation logic.

Tests that follow-up questions are correctly rewritten as standalone queries
given conversation history, without requiring actual LLM calls.
"""

from app.generation.prompts import build_condensation_messages


class TestQueryCondensation:
    """Tests for the query condensation prompt building."""

    def test_condensation_includes_history(self):
        """Chat history should be included in the condensation prompt."""
        history = [
            {"role": "user", "content": "What plans do you offer?"},
            {
                "role": "assistant",
                "content": "We offer Free, Pro, and Enterprise plans.",
            },
        ]
        messages = build_condensation_messages(
            "What about the enterprise one?", history
        )

        assert len(messages) == 1
        prompt = messages[0]["content"]
        assert "What plans do you offer?" in prompt
        assert "What about the enterprise one?" in prompt

    def test_condensation_limits_history_length(self):
        """Only last 6 messages (3 turns) should be included."""
        history = [
            {"role": "user", "content": f"Question {i}"}
            if i % 2 == 0
            else {"role": "assistant", "content": f"Answer {i}"}
            for i in range(10)
        ]
        messages = build_condensation_messages("Follow-up?", history)
        prompt = messages[0]["content"]

        # Should NOT include earliest messages
        assert "Question 0" not in prompt
        # Should include latest messages
        assert "Follow-up?" in prompt

    def test_condensation_prompt_structure(self):
        """The condensation prompt should instruct to rephrase, not answer."""
        history = [{"role": "user", "content": "Tell me about pricing"}]
        messages = build_condensation_messages("What about annual?", history)
        prompt = messages[0]["content"]

        assert "rephrase" in prompt.lower() or "standalone" in prompt.lower()
        assert "do not answer" in prompt.lower() or "just rephrase" in prompt.lower()
