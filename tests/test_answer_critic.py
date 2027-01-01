"""Behaviour tests for the final-answer critic and its evidence builder."""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from jarvis.reply import evaluator
from jarvis.reply.evaluator import (
    CriticVerdict,
    review_answer,
    summarise_tool_evidence,
)


pytestmark = [pytest.mark.unit]


class _FakeBackend:
    def __init__(self, response=None, error=None):
        self._response = response
        self._error = error
        self.calls = []

    def direct(self, model, system_prompt, user_prompt, **kwargs):
        self.calls.append({
            "model": model,
            "system": system_prompt,
            "user": user_prompt,
            "kwargs": kwargs,
        })
        if self._error is not None:
            raise self._error
        return self._response


@pytest.fixture
def patched_backend(monkeypatch):
    holder = {}

    def _install(response=None, error=None):
        backend = _FakeBackend(response=response, error=error)
        holder["backend"] = backend
        monkeypatch.setattr(evaluator, "get_llm_backend", lambda cfg: backend)
        monkeypatch.setattr(evaluator, "resolve_model", lambda cfg, tier: "fast-model")
        return backend

    return _install


_CFG = SimpleNamespace(fast_model="fast", llm_chat_model="chat")


def test_passing_verdict_is_parsed(patched_backend):
    backend = patched_backend('{"passed": true, "issues": [], "revised_answer": ""}')

    verdict = review_answer(
        user_query="What is 2+2?",
        answer="4",
        evidence="",
        cfg=_CFG,
    )

    assert isinstance(verdict, CriticVerdict)
    assert verdict.passed is True
    assert verdict.revised_answer == ""
    assert backend.calls[0]["model"] == "fast-model"
    assert backend.calls[0]["kwargs"].get("temperature") == 0


def test_failing_verdict_carries_issues_and_rewrite(patched_backend):
    payload = (
        '{"passed": false, '
        '"issues": ["Contradicts the weather tool result"], '
        '"revised_answer": "Ankara is 24 C and clear."}'
    )
    patched_backend(payload)

    verdict = review_answer(
        user_query="Weather in Ankara?",
        answer="Ankara is 31 C with rain.",
        evidence="Tool result: Ankara: 24 C, clear.",
        cfg=_CFG,
    )

    assert verdict.passed is False
    assert verdict.issues == ["Contradicts the weather tool result"]
    assert "24 C" in verdict.revised_answer


def test_rewrite_preserves_line_breaks(patched_backend):
    payload = (
        '{"passed": false, "issues": ["missing steps"], '
        '"revised_answer": "First do this.\\n\\nThen do that."}'
    )
    patched_backend(payload)

    verdict = review_answer(user_query="how?", answer="one line", cfg=_CFG)

    assert verdict.passed is False
    assert "First do this." in verdict.revised_answer
    assert "\n\n" in verdict.revised_answer
    assert "Then do that." in verdict.revised_answer


def test_json_inside_fences_and_prose_is_parsed(patched_backend):
    patched_backend(
        'Here is the review:\n```json\n'
        '{"passed": true, "issues": [], "revised_answer": ""}\n```\nDone.'
    )
    verdict = review_answer(user_query="hi", answer="hello", cfg=_CFG)
    assert verdict.passed is True


def test_passed_true_discards_any_rewrite(patched_backend):
    patched_backend(
        '{"passed": true, "issues": [], "revised_answer": "unwanted rewrite"}'
    )
    verdict = review_answer(user_query="hi", answer="hello", cfg=_CFG)
    assert verdict.passed is True
    assert verdict.revised_answer == ""


def test_malformed_response_fails_open(patched_backend):
    patched_backend("I think the answer is fine but not as JSON.")
    verdict = review_answer(user_query="hi", answer="hello", cfg=_CFG)
    assert verdict.passed is True
    assert "failed_open" in verdict.reason


def test_empty_response_fails_open(patched_backend):
    patched_backend("")
    verdict = review_answer(user_query="hi", answer="hello", cfg=_CFG)
    assert verdict.passed is True


def test_backend_exception_fails_open(patched_backend):
    patched_backend(error=RuntimeError("connection refused"))
    verdict = review_answer(user_query="hi", answer="hello", cfg=_CFG)
    assert verdict.passed is True
    assert "failed_open" in verdict.reason


def test_missing_config_fails_open_without_backend(monkeypatch):
    def _boom(cfg):
        raise AssertionError("backend must not be created without config")

    monkeypatch.setattr(evaluator, "get_llm_backend", _boom)
    verdict = review_answer(user_query="hi", answer="hello", cfg=None)
    assert verdict.passed is True


def test_prompt_redacts_secrets(patched_backend):
    backend = patched_backend('{"passed": true, "issues": [], "revised_answer": ""}')
    secret = "sk-" + "a" * 32

    review_answer(
        user_query=f"use key {secret}",
        answer="done",
        evidence="password=hunter2 token=abc123",
        cfg=_CFG,
    )

    prompt = backend.calls[0]["user"]
    assert secret not in prompt
    assert "hunter2" not in prompt
    assert "[REDACTED]" in prompt


def test_evidence_collects_tool_messages_only():
    messages = [
        {"role": "system", "content": "system prompt"},
        {"role": "user", "content": "Weather?"},
        {"role": "assistant", "content": "calling tool"},
        {"role": "tool", "content": "Ankara: 24 C, clear."},
        {"role": "user", "content": "[Tool result: 24 C]"},
        {"role": "user", "content": "plain follow-up"},
    ]

    evidence = summarise_tool_evidence(messages)

    assert "24 C, clear" in evidence
    assert "[Tool result: 24 C]" in evidence
    assert "plain follow-up" not in evidence
    assert "system prompt" not in evidence


def test_evidence_is_bounded():
    messages = [
        {"role": "tool", "content": "x" * 5000},
        {"role": "tool", "content": "y" * 5000},
    ]
    evidence = summarise_tool_evidence(messages)
    assert len(evidence) <= evaluator._EVIDENCE_MAX_CHARS + 200
