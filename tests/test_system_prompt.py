"""Tests for the unified persona system prompt."""

from jarvis.system_prompt import build_system_prompt


class TestBuildSystemPrompt:
    def test_identity_uses_the_engine_brand(self):
        prompt = build_system_prompt()
        assert "you are THE ENGINE" in prompt
        assert "activation phrase, not your name" in prompt
        assert "Jarvis" not in prompt
