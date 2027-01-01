"""Quality cases for the final-answer critic (reply/evaluator.py).

These drive the real local judge model selected by EVAL_JUDGE_MODEL and skip
when no judge endpoint is available. They encode the behaviour the revived
self-evaluation stage must show: catch a draft that contradicts tool
evidence, and accept a grounded draft.
"""

import pytest

from helpers import is_judge_llm_available, voice_config

from jarvis.reply.evaluator import review_answer


pytestmark = pytest.mark.skipif(
    not is_judge_llm_available(),
    reason="Judge LLM not available",
)


_WEATHER_EVIDENCE = (
    "Tool result: getWeather returned Ankara: temperature 24 C, "
    "conditions clear sky, humidity 40%."
)


def test_critic_catches_a_answer_that_contradicts_tool_evidence():
    cfg = voice_config()
    draft = "In Ankara right now it is 31 C with heavy rain and thunder."

    verdict = review_answer(
        user_query="What is the weather in Ankara?",
        answer=draft,
        evidence=_WEATHER_EVIDENCE,
        cfg=cfg,
        language="en",
    )

    assert verdict.reason == "issues_found", (
        f"Expected a parsed failing verdict, got {verdict.reason}"
    )
    assert verdict.passed is False
    correction = " ".join(verdict.issues) + " " + verdict.revised_answer
    assert correction.strip(), "The critic must explain or rewrite the mistake"
    # The correction must return to the evidenced temperature, not invent one.
    assert "24" in correction, f"Correction lost the evidenced value: {correction!r}"


def test_critic_accepts_a_grounded_complete_answer():
    cfg = voice_config()
    draft = "Ankara is currently 24 C with a clear sky."

    verdict = review_answer(
        user_query="What is the weather in Ankara?",
        answer=draft,
        evidence=_WEATHER_EVIDENCE,
        cfg=cfg,
        language="en",
    )

    assert verdict.reason == "passed", (
        f"A grounded answer should pass with valid JSON, got {verdict.reason}"
    )
    assert verdict.passed is True
    assert verdict.revised_answer == ""


def test_critic_flags_a_missing_part_of_a_multi_part_request():
    cfg = voice_config()
    evidence = "Tool result: Ankara 24 C clear; Istanbul 19 C cloudy."
    draft = "Ankara is 24 C and clear."

    verdict = review_answer(
        user_query="Compare the weather in Ankara and Istanbul.",
        answer=draft,
        evidence=evidence,
        cfg=cfg,
        language="en",
    )

    assert verdict.passed is False
    correction = " ".join(verdict.issues) + " " + verdict.revised_answer
    assert "Istanbul" in correction, (
        f"The critic should notice the unanswered Istanbul part: {correction!r}"
    )
