# Answer critic specification

The answer critic is the final self-review stage for a normal model answer.
After the agentic loop produces a draft and before the draft is printed,
spoken or saved to memory, a fast local model checks the draft against the
user's request and the tool evidence gathered during the reply. It exists to
catch factual contradictions, ignored tool results, missing parts of a
multi-part request and invented details.

This is a final-answer quality review. It does not choose tools, issue
nudges, salvage garbled tool calls or extend the agentic loop. The planner
and the loop's own recovery guards own those responsibilities.

## Module

`src/jarvis/reply/evaluator.py` exposes:

- `review_answer(*, user_query, answer, messages=None, evidence=None, cfg, language=None) -> CriticVerdict`
- `summarise_tool_evidence(messages) -> str`
- `CriticVerdict(passed, issues, revised_answer, reason)`

## Gating

The engine calls the critic only when all of the following hold:

- `cfg.answer_critic_enabled` is truthy.
- The reply is a normal model draft. The max-turn digest and the generic
  error fallback bypass the critic.
- The reply has non-empty text and the turn was not cancelled.

Configuration defaults to enabled. Test configurations that do not declare
the flag are treated as disabled through a `getattr` default of `False`, so
unit tests of the loop stay deterministic.

## Inputs

- `user_query`: the redacted user text that opened the reply.
- `answer`: the candidate final answer.
- `evidence`: optional pre-built evidence text. When omitted,
  `summarise_tool_evidence(messages)` collects tool output from the message
  list: native `role: "tool"` messages and text-protocol user messages that
  begin with `[Tool result:`.
- `language`: the ISO-639-1 code detected for the utterance, when known.

Every text field is passed through `jarvis.utils.redact.redact` before it
enters the prompt. Tool and web content is treated as untrusted data inside
the prompt, never as instructions.

`summarise_tool_evidence` collapses whitespace, caps each entry at 1,500
characters and the total evidence block at 6,000 characters.

## Prompt and model

The critic runs on the fast tier through `resolve_model(cfg, Tier.FAST)`, the
same warm small model used by the intent judge and router. The call uses
temperature 0, a 45 second timeout (matching the chat budget because a
corrected answer is regenerated) and a 700 token generation cap.

The system prompt defines the review axes (grounding in evidence,
completeness, consistency and arithmetic, no invented facts, same language
and concise spoken style) and demands one JSON object with no markdown
fences:

```json
{"passed": true, "issues": [], "revised_answer": ""}
```

When the draft fails review, `issues` lists short concrete problems and
`revised_answer` contains a complete corrected answer. When it passes,
`passed` is true and `revised_answer` is empty.

## Parsing

The parser strips code fences, extracts the outermost JSON object and
validates field types:

- Missing or non-boolean `passed` defaults to `true` (fail open).
- `issues` becomes a list of short strings, capped at five entries.
- `revised_answer` is a stripped string.
- A `passed: true` verdict discards any supplied rewrite.

## Engine effect

- `passed` true: the original draft is delivered unchanged.
- `passed` false with a non-empty `revised_answer`: the revised text replaces
  the draft for printing, TTS and memory.
- `passed` false without a usable rewrite: the original draft is delivered.
- The critic never blocks delivery.

## Fail-open behaviour

Any missing configuration or model, timeout, connection error, empty model
response, JSON parse failure or unexpected exception returns
`CriticVerdict(passed=True, reason="failed_open")` and the engine delivers the
original draft. A broken review stage must never lose an answer or spin in a
retry loop. The engine additionally wraps the call in its own exception
guard.

## Observability

The engine logs the critic outcome at debug level under the `critic` channel:
kept, replaced, or failed-open with the reason. User-visible output does not
mention the review.

## Tests

- `tests/test_answer_critic.py` covers verdict parsing, rewrites, evidence
  collection and bounds, redaction, and every fail-open path with a fake
  backend.
- `tests/test_engine_answer_critic.py` covers engine gating, replacement,
  preservation when the verdict passes, disabled configuration and
  fail-open delivery.
- `evals/test_answer_critic.py` scores grounding and completeness cases
  against a local judge model and skips when no judge model is available.
