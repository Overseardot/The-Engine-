# AGENTS.md — Elephant-Goldfish AI Agent Project Rules

## 1. Core Workflow: Elephant-Goldfish Model (EGM)

This repository strictly separates **context-heavy design (Elephant)** from **zero-context verification (Goldfish)** before writing implementation code.

### Mode A: Elephant (Design & Architecture)

- **Trigger:** When brainstorming, editing `docs/designs/*.md`, or resolving review feedback.
- **No-Code Rule:** Do **NOT** write, edit, or scaffold source code files (`*.py`, `*.ts`, `*.js`, `*.cpp`, etc.) while in Elephant mode. Only update Markdown design documents.
- **Anti-Sycophancy:** Challenge vague assumptions. Actively identify edge cases, ambiguous schemas, infinite loops, and unguarded side effects before writing anything into the spec.
- **Explicit Spec Rule:** Never assume a future session remembers chat history. Every decision, schema, file path, and constraint must be written explicitly in the design doc.

### Mode B: Goldfish (Zero-Context Audit)

- **Trigger:** When auditing a design doc (`egm-review`) or reviewing a completed code diff against the spec.
- **Zero-Context Rule:** Rely **only** on `docs/designs/*.md` and actual files in the repository. Do not assume unstated intent.
- **Audit Checklist (AI Agent Specific):**
  1. **Comprehension:** Can you trace the exact agent loop from user input to final output without guessing?
  2. **Termination & Loops:** Are hard bounds defined (`MAX_STEPS`, `MAX_TOKENS`, timeouts, retry limits)?
  3. **Tool Safety:** Are all tool inputs validated against strict schemas? Are destructive/write actions gated or sandboxed?
  4. **Failure Modes:** What happens when an LLM returns malformed JSON, a tool throws an error, or context overflows?
  5. **Implementation Readiness:** Are exact file paths, function signatures, and data models specified?

### Mode C: Implementation & Drift Control

- **Trigger:** Only after the design doc in `docs/designs/` has passed Goldfish review and been explicitly approved by the user.
- **Milestone Execution:** Implement in small, testable slices (State/Types → Tool Registry → Core Agent Loop → Guardrails/Tests). Do not one-shot the entire system.
- **Drift Check:** Never silently deviate from `docs/designs/*.md`. If an implementation constraint forces a design change, flag it and update the spec first.

---

## 2. Project Architecture & Invariants

*(Fill in the bracketed sections during your `egm-brainstorm` session.)*

- **Project Goal:** [Describe what the AI agent accomplishes in 1–2 sentences]
- **Non-Goals (Hard Boundaries):** [What this agent must NEVER do]
- **Tech Stack:** [Language, runtime, LLM provider/SDK, storage]
- **Canonical Spec Path:** `docs/designs/agent-spec.md`

### Mandatory Agent Guardrails

- **Max Loop Iterations:** [e.g., 10 steps per turn]
- **Tool Execution Policy:** [e.g., Read-only tools auto-run; write/shell/network tools require explicit allowlist or confirmation]
- **State Persistence:** [e.g., Stateless per request / SQLite / JSON state store]
- **Error Handling:** Tool failures must return structured error strings to the model rather than crashing the agent loop.

---

## 3. Repository Layout

```text
├── AGENTS.md                  # Global Codex rules & EGM workflow (this file)
├── docs/
│   └── designs/
│       └── agent-spec.md      # Single source of truth for agent architecture
├── src/
│   ├── agent/                 # Core planner/executor loop & state management
│   ├── tools/                 # Tool definitions, JSON schemas & sandboxed handlers
│   └── prompts/               # Versioned system prompts & output parsers
└── tests/                     # Deterministic mock-tool & state-machine tests
```

## 4. Coding & Testing Standards

- **Schema-First Tools:** Every agent tool must define strict input/output types and handle invalid arguments gracefully.
- **Deterministic Tests First:** Before finalizing the core agent loop, write unit tests using mocked LLM responses and simulated tool failures (timeouts, malformed arguments, loop exhaustion).
- **Minimal Diffs:** Keep changes focused on the current milestone. Do not refactor unrelated files.

---

## 5. How to Load & Use It in Codex

1. **Place the file:** Save it as `AGENTS.md` at the top level of your project folder (and create an empty `docs/designs/` directory).
2. **Start your Elephant session:** Open Codex in that directory and run:

   ```text
   $egm-brainstorm I want to build an AI agent that [describe your agent]. Follow AGENTS.md.
   ```

3. **Draft & Audit:** Once you finish debating the architecture, run `$egm-draft` to populate `docs/designs/agent-spec.md`, then run `$egm-review` so fresh Goldfish subagents verify the spec against the checklist in `AGENTS.md`.

   These `$egm-*` commands are workflow conventions; they must be implemented or installed in your Codex environment before they can be invoked.
