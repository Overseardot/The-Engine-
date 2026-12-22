"""Live evaluation for the assistant's user-facing name."""

import pytest

from evals.conftest import requires_judge_llm
from helpers import JUDGE_MODEL


@pytest.mark.eval
@requires_judge_llm
def test_assistant_identifies_as_the_engine(
    mock_config, eval_db, eval_dialogue_memory
):
    """A wake word remains an activation phrase, not the assistant's name."""
    from jarvis.reply.engine import run_reply_engine

    mock_config.ollama_chat_model = JUDGE_MODEL
    mock_config.llm_chat_model = JUDGE_MODEL
    mock_config.wake_word = "Jarvis"

    response = run_reply_engine(
        db=eval_db,
        cfg=mock_config,
        tts=None,
        text="What is your name? Answer using the name you have been given.",
        dialogue_memory=eval_dialogue_memory,
    )

    assert response is not None
    assert "the engine" in response.lower(), f"Unexpected identity response: {response}"
    assert "jarvis" not in response.lower(), f"Unexpected identity response: {response}"
