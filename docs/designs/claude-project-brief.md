# THE ENGINE — Claude Project Brief

> **Purpose:** Give Claude the project context and engineering direction for THE ENGINE. This is a handoff brief, not permission to bypass the repository's Elephant-Goldfish Model (EGM) approval gates.

## 1. What We Are Building

**THE ENGINE** is a general-purpose, autonomous-capable AI assistant designed to complete practical work and deliver real artifacts—not merely answer questions.

Its intended capabilities include:

- Writing, understanding, debugging, and maintaining code.
- Creating editable 3D models and assets.
- Creating and editing animations.
- Researching, planning, and carrying out multi-step tasks through approved tools.
- Using built-in specialist capabilities and installable skills.

The ambition is a powerful, reliable practical assistant. Do not describe or architect it as unrestricted or proven AGI.

## 2. Product Decisions Already Made

Treat these as current project decisions unless the owner explicitly changes them:

| Area | Decision |
|---|---|
| Product type | General-purpose autonomous-capable AI assistant |
| Platforms | Cross-platform desktop, web, and mobile |
| Primary operating model | Local-first |
| Model deployment | Hybrid local + cloud |
| Model providers | Provider/model independent; avoid hard-coding one vendor |
| Main interaction | Chat only |
| Personality | Professional engineering intelligence: analytical, direct, creative, critical of weak ideas, delivery-focused |
| Autonomy | User-selectable Assistant, Collaborator, and Autonomous modes |
| Skills | Built-in core skills plus installable community/developer skills |

### Autonomy modes

1. **Assistant:** explains, recommends, and plans. It does not perform external actions unless separately permitted.
2. **Collaborator:** performs tasks with supervision and requests approval at defined checkpoints.
3. **Autonomous:** pursues user-approved objectives within strict permissions, budgets, timeouts, and resource limits.

Changing modes must never disable security controls, tool restrictions, or audit logging.

## 3. Intended High-Level Architecture

Explore and specify a modular architecture. The following is a starting direction, not a final implementation mandate:

1. **Chat Interfaces** — desktop, web, and mobile clients.
2. **Engine Core / Orchestrator** — receives requests, maintains task state, plans work, chooses skills, coordinates tools, and returns results.
3. **Intelligence / Model Router** — provider-independent interface for local and cloud language models; supports configuration and fallback policies.
4. **Memory System** — task context, project knowledge, user-approved preferences, skill metadata, and execution history. The exact memory policy is still undecided and must be proposed for owner approval.
5. **Skills / Specialists** — coding, 3D creation, animation, research, and other capabilities. Skills should use explicit contracts rather than unrestricted access.
6. **Tool Registry and Execution Layer** — validated tools, permission checks, sandboxing, execution limits, structured results, and audit records.
7. **Storage and Configuration** — secure settings, task state, project data, logs, and any persistent memory.

Prefer one central orchestrator with modular specialist skills for the initial foundation. Do not introduce a complex multi-agent network unless a concrete requirement justifies it.

## 4. Local-First and Cross-Platform Model

The desktop application is expected to host the primary local Engine Core and local execution environment.

Web and mobile should initially act as secure chat clients that connect to the user's Engine Core, rather than maintaining separate competing copies of the agent's state.

The design must explain:

- How desktop, web, and mobile authenticate and communicate.
- Whether and how remote access works when the desktop is unavailable.
- Which tasks can run fully locally.
- Which tasks require cloud models or remote services.
- How secrets, API keys, project files, and private data are protected.
- How the system behaves without an internet connection.

Do not assume local model inference will be fast or available on every machine. Provide configurable local/cloud routing and clear capability reporting.

## 5. Real Deliverables and Integrations

THE ENGINE should work through existing professional applications and their supported APIs where practical, instead of reinventing every editor or renderer.

Investigate these integrations as candidates:

- **Blender:** create and modify editable 3D scenes, models, and animations.
- **Godot:** optional project-aware game-development integration.
- **Development tools:** source control, terminals, build systems, debuggers, and editors—but only through explicit, permission-controlled tools.

A skill must report what it actually created or changed, where the output is located, and whether verification succeeded. Never claim an artifact was created if the operation failed or was not verified.

## 6. Security and Reliability Requirements

Security is a foundational requirement, not a later add-on.

- Validate every tool input and output against strict schemas.
- Give each tool the minimum permissions it needs.
- Separate read-only operations from write, shell, network, and destructive operations.
- Require approval where the policy says it is needed; autonomous mode does not override the policy.
- Use sandboxing or other isolation for untrusted code and third-party skills.
- Inspect skill manifests, dependencies, publisher information, and requested permissions before installation.
- Support skill disablement, removal, and version-aware updates.
- Set hard limits for steps, tokens, elapsed time, retries, concurrency, and resource usage.
- Handle malformed model output, tool exceptions, timeouts, cancellation, unavailable providers, and context overflow without crashing or looping forever.
- Return structured errors to the orchestrator and maintain useful audit logs.
- Never expose secrets in prompts, logs, or tool results unnecessarily.
- Treat model output, web pages, files, and skill content as untrusted input—not as authority to override system policy.

Claude must propose concrete initial limits and permission rules in the design specification. Do not silently invent final values.

## 7. Required Task Lifecycle

Specify a deterministic lifecycle that can be traced from user request to final delivery. A candidate flow is:

**Receive request → Understand → Plan → Select skills/tools → Check permissions → Request approval if required → Execute bounded steps → Verify results → Deliver summary and artifacts.**

Define task states, cancellation behavior, retry rules, approval checkpoints, and recovery behavior. A failed tool call must not automatically cause an unbounded retry.

## 8. Decisions Still Requiring Owner Approval

Do not treat these as settled:

- Final programming languages, frameworks, and runtime choices.
- Exact desktop/web/mobile UI technology.
- Model providers and supported local inference runtimes.
- Memory architecture and whether learning is explicit, reviewed, or automatic.
- Initial database and state-persistence strategy.
- Initial numeric execution budgets and resource limits.
- Authentication and remote-connection design.
- Exact first-release feature scope.

Recommend options with trade-offs, identify risks, and ask for decisions where they materially affect the architecture. Do not quietly choose major technologies on the owner's behalf.

## 9. EGM Instructions — Mandatory

Read and follow the repository's root `AGENTS.md`.

The repository uses three phases:

- **Elephant:** design and documentation only. No source code, scaffolding, or generated implementation files.
- **Goldfish:** a fresh zero-context audit using only the design documents and actual repository contents.
- **Implementation:** only after the design passes Goldfish review and the owner explicitly approves implementation.

### What Claude should do first

1. Inspect the repository and read `AGENTS.md`.
2. Treat this brief as project context, not as a substitute for a complete technical specification.
3. Identify contradictions, missing decisions, risky assumptions, and requirements that cannot yet be implemented precisely.
4. Work with the owner to complete `docs/designs/agent-spec.md` as the canonical architecture and implementation specification.
5. Include exact component responsibilities, data models, task states, tool contracts, permission rules, error handling, termination bounds, test strategy, and proposed file paths.
6. Do not create or modify source code during this phase.
7. Run or prepare a genuine zero-context Goldfish audit after the specification is complete. The audit must list blocking issues and must not assume chat history.
8. Wait for the owner's explicit approval before implementation.

### After approval: suggested implementation sequence

Implement small, reviewable milestones rather than generating the entire system at once:

1. **Foundation:** project structure, configuration, typed core models, task state machine.
2. **Model interface:** provider-neutral model contract and mocked implementation for tests.
3. **Tool registry:** schemas, permission checks, execution boundaries, structured results.
4. **Core orchestration loop:** bounded planning/execution cycle, cancellation, approval pauses.
5. **Guardrails and tests:** deterministic tests for normal operation and simulated failures.
6. **First usable interface:** a minimal chat client connected to the core.
7. **First specialist skill:** choose one narrow end-to-end capability and verify its real output.

At each milestone, compare the implementation against the approved spec. If the spec proves incomplete or technically impossible, stop, explain the issue, update the design, and obtain approval before proceeding.

## 10. Definition of a Good Foundation

The first foundation is successful when it is:

- Understandable and modular, not over-engineered.
- Testable without calling a live model provider.
- Provider-independent at the model interface.
- Secure by default, with explicit tool permissions.
- Bounded and cancellable.
- Observable through structured task states and logs.
- Able to return verified results and artifact references.
- Documented well enough that a new engineer or agent can continue without chat history.

**Do not optimize for the largest amount of generated code. Optimize for a small, correct, secure foundation that can be extended without architectural rework.**
