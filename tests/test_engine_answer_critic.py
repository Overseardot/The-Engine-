"""The answer critic gates the final draft before delivery."""

from unittest.mock import patch

import pytest

from jarvis.reply import engine
from jarvis.reply.evaluator import CriticVerdict
from jarvis.tools.types import ToolExecutionResult


pytestmark = pytest.mark.unit


def _run(cfg, db, memory, critic=None, critic_side_effect=None):
    answers = iter([{"message": {"content": "Draft answer."}}])

    def run_tool(db, cfg, tool_name, tool_args, **kwargs):
        return ToolExecutionResult(success=True, reply_text="ok")

    critic_kwargs = {}
    if critic is not None:
        critic_kwargs["return_value"] = critic
    if critic_side_effect is not None:
        critic_kwargs["side_effect"] = critic_side_effect

    with patch.object(engine, "chat_with_messages", side_effect=lambda **kw: next(answers)), \
            patch.object(engine, "digest_loop_for_max_turns", return_value=None), \
            patch.object(engine, "run_tool_with_retries", side_effect=run_tool), \
            patch.object(engine, "select_tools", return_value=["stop"]), \
            patch.object(engine, "plan_query", return_value=[]), \
            patch.object(engine, "extract_search_params_for_memory",
                         return_value={"keywords": []}), \
            patch.object(engine, "review_answer", **critic_kwargs) as review:
        reply = engine.run_reply_engine(db, cfg, None, "A question?", memory)
    return reply, review


def test_failed_critic_rewrite_is_delivered(mock_config, db, dialogue_memory):
    mock_config.answer_critic_enabled = True
    verdict = CriticVerdict(
        passed=False,
        issues=["Contradicts evidence"],
        revised_answer="Corrected answer.",
    )

    reply, review = _run(mock_config, db, dialogue_memory, critic=verdict)

    assert reply == "Corrected answer."
    review.assert_called_once()
    assert "Draft answer." in review.call_args.kwargs["answer"]


def test_passing_critic_leaves_draft_unchanged(mock_config, db, dialogue_memory):
    mock_config.answer_critic_enabled = True
    verdict = CriticVerdict(passed=True)

    reply, review = _run(mock_config, db, dialogue_memory, critic=verdict)

    assert reply == "Draft answer."
    review.assert_called_once()


def test_disabled_critic_is_never_called(mock_config, db, dialogue_memory):
    # MockConfig does not declare the flag, so the getattr default is False.
    assert not getattr(mock_config, "answer_critic_enabled", False)

    reply, review = _run(
        mock_config, db, dialogue_memory,
        critic_side_effect=AssertionError("critic must not run when disabled"),
    )

    assert reply == "Draft answer."
    review.assert_not_called()


def test_critic_exception_never_loses_the_answer(mock_config, db, dialogue_memory):
    mock_config.answer_critic_enabled = True

    reply, _ = _run(
        mock_config, db, dialogue_memory,
        critic_side_effect=RuntimeError("critic boom"),
    )

    assert reply == "Draft answer."
