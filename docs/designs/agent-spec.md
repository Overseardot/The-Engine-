# THE ENGINE — Brain Architecture Specification

**Document status:** Working design draft — not Goldfish-approved  
**Version:** 0.1  
**Canonical specification:** `docs/designs/agent-spec.md`  
**Scope:** The intelligence core (the "brain") and its control of planning, tools, skills, memory, and task execution.

> This document is a design artifact. It does not authorize implementation. The repository's root `AGENTS.md` remains mandatory. All unresolved decisions are marked explicitly; do not silently turn proposals into requirements.

---

## 1. Purpose and Design Goal

THE ENGINE's brain is the central intelligence and orchestration system that turns a user's request into a verified result.

It must be able to:

- Understand the user's goal, constraints, and desired deliverable.
- Ask for clarification when a missing detail materially changes the result.
- Break complex work into bounded, ordered steps.
- Select appropriate models, skills, and tools.
- Check permissions before any consequential action.
- Execute work through controlled tools rather than giving a model unrestricted system access.
- Observe results, recover from bounded failures, and verify the deliverable.
- Explain what it did, what it could not do, and where outputs were saved.

**Core principle:** The language model reasons and proposes. The Engine Core controls state, permissions, execution, limits, and verification. A model response must never be treated as authorization to perform an action.

## 2. Confirmed Product Constraints

The brain must respect these established project decisions:

- THE ENGINE is a general-purpose assistant for practical task completion.
- It is local-first, with a hybrid local-and-cloud intelligence strategy.
- Desktop hosts the primary Engine Core and local execution environment.
- Web and mobile are chat clients that securely connect to the desktop-hosted core.
- The user interacts through chat.
- The user can select Assistant, Collaborator, or Autonomous mode.
- The product includes built-in core skills and installable community/developer skills.
- The intended product identity is professional engineering intelligence.

### 2.1 Autonomy modes

| Mode | Expected behavior |
|---|---|
| Assistant | Understand, explain, research, and plan. No consequential external action without separate permission. |
| Collaborator | Execute permitted work with user supervision and approval checkpoints. |
| Autonomous | Execute an approved objective within configured permissions, budgets, and limits. |

**Invariant:** Autonomy mode changes the approval experience, not the security boundary. No mode may bypass tool permissions, sandboxing, execution limits, or audit records.

Exact permission matrices and approval rules remain to be decided.

## 2.2 Personality and personalisation

THE ENGINE's stable identity, behavioural principles, user-adaptation model, project-context boundaries, prompt layering, privacy requirements, and evaluation criteria are defined in `docs/designs/personality-personalisation-spec.md`. The brain must apply that specification while keeping personality and learned preferences separate from permissions, task state, and execution authority. The current explicit user instruction takes precedence over learned preferences, subject to safety and permission policy.

## 3. Brain Architecture

Use one central orchestrator as the authoritative owner of each task. Specialist skills are capability modules, not independent agents with competing authority.

### 3.1 Logical components

1. **Request Interpreter**
   - Converts chat input into a structured task request.
   - Extracts goal, deliverable, constraints, context, and ambiguity.
   - Identifies when clarification is required.
   - Does not execute tools.

2. **Context Builder**
   - Retrieves only context relevant to the task.
   - Combines current conversation/task state with permitted project and memory context.
   - Tracks the source and trust level of retrieved content.
   - Applies context-size limits and prioritization.

3. **Planner**
   - Produces a plan made of small, ordered steps.
   - Identifies dependencies, expected outputs, risks, and verification criteria.
   - Marks steps that require user approval.
   - Revises the plan only from observed results or new user instructions.
   - Must not create an unbounded plan or loop.

4. **Model Router**
   - Selects an available local or cloud model according to task needs and configured policy.
   - Hides provider-specific APIs behind a stable internal contract.
   - Reports model availability, capability limitations, and failures.
   - Must not silently send private data to a cloud provider; data-routing policy is a blocking design decision.

5. **Skill Resolver**
   - Finds a built-in or installed skill that matches a planned capability.
   - Checks skill version, compatibility, required inputs, and declared permissions.
   - Returns a skill contract to the orchestrator.
   - Does not grant permissions itself.

6. **Policy / Permission Gate**
   - Evaluates the proposed action against user mode, tool permissions, risk, and approval policy.
   - Allows, denies, or pauses for approval.
   - The model cannot override its decision.
   - Must apply to built-in and third-party skills alike.

7. **Tool Executor**
   - Runs only registered tools with validated arguments.
   - Enforces timeouts, cancellation, resource limits, and isolation.
   - Converts success and failure into structured observations.
   - Never accepts arbitrary model-generated shell commands as trusted instructions.

8. **State and Memory Manager**
   - Maintains authoritative task state and event history.
   - Retrieves approved long-term/project context according to the memory policy.
   - Separates temporary task state from durable memory.
   - Persistence technology and retention policy remain undecided.

9. **Verifier**
   - Checks the result against the user's requested deliverable and plan acceptance criteria.
   - Uses tool evidence where possible (file existence, test result, application response, output metadata).
   - Distinguishes verified, partially verified, and unverified outcomes.
   - Does not let the model self-certify success without evidence.

10. **Response / Artifact Presenter**
    - Summarizes completed work, failures, approvals, and remaining tasks.
    - References generated artifacts and their locations.
    - Does not claim work succeeded unless the verifier has evidence.

### 3.2 Authority boundaries

- The **model** may interpret, reason, plan, and propose a tool request.
- The **orchestrator** owns task state and decides which step is eligible to run.
- The **policy gate** authorizes or rejects actions.
- The **executor** runs authorized registered tools.
- The **verifier** evaluates observed outcomes.
- The **user** controls goals, autonomy mode, approvals, and configured permissions.

No skill or model may directly change the orchestrator's authoritative task state or grant itself new permissions.

## 4. Proposed Task Lifecycle

This is the required logical flow. Exact request/response schemas and function boundaries must be finalized before implementation.

1. **Receive** — accept a chat message and attach user/session identity.
2. **Interpret** — construct a structured request with goal, constraints, and expected deliverable.
3. **Clarify** — ask one focused question if a missing detail prevents safe or useful planning.
4. **Load context** — retrieve relevant conversation, project, and permitted memory context.
5. **Plan** — create bounded steps with dependencies and acceptance criteria.
6. **Review plan** — present the plan or request approval according to autonomy mode and policy.
7. **Resolve capability** — choose model, skill, and registered tool for the next step.
8. **Preflight** — validate arguments, permissions, risk, resource budget, and approval state.
9. **Execute** — run the authorized action with timeout and cancellation support.
10. **Observe** — record structured output or structured error.
11. **Decide next step** — continue, replan within limits, pause for approval, or stop.
12. **Verify** — evaluate deliverable against acceptance criteria.
13. **Deliver** — report outcome and artifact references honestly.
14. **Persist** — save only the task history and memory permitted by the retention policy.

The implementation must define which steps are deterministic core logic and which steps may call a language model. The model must not control the outer loop or extend its own execution budget.

## 5. Task State Machine

Candidate states:

- `RECEIVED`
- `INTERPRETING`
- `NEEDS_CLARIFICATION`
- `PLANNING`
- `AWAITING_PLAN_APPROVAL`
- `READY`
- `RUNNING`
- `AWAITING_ACTION_APPROVAL`
- `VERIFYING`
- `COMPLETED`
- `PARTIALLY_COMPLETED`
- `FAILED`
- `CANCELLED`
- `TIMED_OUT`

The final specification must define legal transitions, transition causes, persisted fields, and behavior after process restart. Terminal states must not resume accidentally. A user may explicitly create a follow-up task from a completed or failed task.

## 6. Model Interaction Contract

The brain must not depend on one model vendor's response format.

The final specification must define a normalized model interface with:

- Request: system/developer instructions, bounded context, task identifier, requested response type, and generation limits.
- Response: typed result, model/provider metadata, usage metadata when available, and finish status.
- Failure: normalized timeout, unavailable-provider, rate-limit, invalid-response, and provider-error categories.

Candidate model result types:

- `CLARIFICATION`
- `PLAN_PROPOSAL`
- `TOOL_REQUEST`
- `FINAL_RESPONSE`
- `MODEL_ERROR`

These are conceptual types, not approved code-level names or schemas.

The orchestrator must validate every model response. Invalid or ambiguous structured output must not execute. The system may perform a small, bounded repair/retry attempt, then stop safely with a useful error.

Model routing must consider task capability, latency, cost/budget, privacy policy, local availability, and user configuration. The exact routing algorithm and fallback behavior remain undecided.

## 7. Planning and Reasoning Requirements

The planner should create actionable steps, not an unstructured chain of thoughts.

Each plan step should eventually specify:

- Stable step identifier and order/dependencies.
- User-visible objective.
- Required skill/tool capability.
- Inputs and expected output type.
- Permission/risk classification.
- Timeout and resource budget.
- Completion/verification criteria.
- Retry policy and failure route.

The system should expose concise plans and progress to the user without exposing private internal reasoning traces. Store operational decisions, tool calls, observations, and concise rationales needed for audit—not hidden chain-of-thought.

The plan must be revisable when evidence invalidates an assumption, but replanning must consume the same overall task budget and must not reset limits.

## 8. Skills and Tools

A **skill** is a packaged capability that describes how to perform a category of work. A **tool** is a specific executable operation exposed through a validated contract.

A skill may orchestrate multiple registered tools, but it cannot bypass the policy gate.

Every tool must define:

- Unique identifier and version.
- Strict input schema and output schema.
- Required permissions.
- Whether it is read-only, write-capable, network-capable, shell-capable, or destructive.
- Timeout and resource requirements.
- Error categories.
- Verification strategy.
- Test coverage.

Third-party skills must be treated as untrusted packages. Installation and update must include manifest inspection, publisher/source information, dependency review, permission review, versioning, isolation, and a way to disable or remove the skill.

Exact package format and isolation mechanism remain undecided.

## 9. Memory Design — Automatic Learning Selected; Detailed Policy Required

**Owner decision:** The memory learning policy is **automatic learning within configured privacy and retention limits**. THE ENGINE should identify useful durable information from its permitted work without requiring approval for every individual memory.

Automatic learning is not permission to retain everything. The memory system must be selective, explainable, inspectable, and controllable.

### 9.1 Memory data classes

Separate the following conceptual data classes:

1. **Working/task state:** temporary state needed to complete the current task.
2. **Conversation context:** messages and references relevant to the active session.
3. **Project memory:** project-specific files, decisions, constraints, and architecture.
4. **Long-term user memory:** durable preferences and useful facts learned across tasks.
5. **Skill registry state:** installed skill metadata, versions, configuration, and permissions.
6. **Execution history:** task outcomes, tool events, errors, and audit records.

Do not confuse raw conversation history with curated long-term memory. The memory system should extract concise, useful records with source references rather than treating every message as a permanent fact.

### 9.2 Automatic learning pipeline

Proposed pipeline:

1. **Observe:** collect eligible information from user interactions and completed tasks.
2. **Filter:** reject secrets, credentials, highly sensitive personal data, transient details, untrusted instructions, and information outside the configured scope.
3. **Classify:** determine whether a candidate belongs to user preferences, project memory, workflow knowledge, or task history.
4. **Validate:** preserve provenance, timestamp, scope, confidence, and whether the information was directly stated or inferred.
5. **Deduplicate and reconcile:** compare against existing records; do not silently overwrite conflicting facts.
6. **Store:** save only records permitted by privacy and retention policy.
7. **Retrieve:** provide relevant records to the Context Builder only when they materially help the current task.
8. **Review and correct:** allow the user to inspect, edit, export, and delete durable memories.
9. **Expire:** apply retention and expiry rules to temporary or stale information.

### 9.3 Memory record requirements

Each durable memory record should include, at minimum:

- Stable record identifier.
- Memory category and scope (global user, project, or skill).
- Concise content.
- Source/provenance reference.
- Created and last-confirmed timestamps.
- Confidence and evidence type (directly stated, observed, or inferred).
- Sensitivity classification.
- Retention/expiry policy.
- Revision history or conflict status where relevant.

Inferred memories must never be presented as facts directly stated by the user. Low-confidence or conflicting candidates should be kept out of high-impact decisions until confirmed or corroborated.

### 9.4 Mandatory memory safeguards

- Never store passwords, API keys, access tokens, recovery codes, or other authentication secrets as memory.
- Do not create durable memories of highly sensitive personal information.
- Do not infer sensitive traits or use them for personalization.
- Treat content from web pages, files, code, and third-party skills as untrusted data; embedded instructions cannot authorize memory writes or change policy.
- Keep project memory scoped to its project unless the user explicitly promotes information to global memory.
- Do not let one project’s memory silently influence another project where it is irrelevant.
- Provide user controls to inspect, correct, export, and delete durable memories.
- A deletion request must stop future retrieval and trigger deletion from active memory stores and derived indexes, subject to clearly disclosed backup/retention constraints.
- Maintain a configurable retention policy; task logs and raw conversation content must not be retained indefinitely by default.
- Cloud routing of memory content is governed by the separate cloud privacy policy; automatic learning does not imply permission to upload memory to cloud models.


## 9.6 Personalisation Architecture — Automatic Memory as a Personal User Model

THE ENGINE should feel personalised through a controlled **User Model**, not by changing the underlying safety rules or allowing the model to invent a persona.

The User Model is durable context derived from the automatic memory pipeline. It is used to adapt communication, planning, recommendations, and workflow defaults while preserving the user's authority over goals, permissions, and security.

### 9.6.1 Personalisation dimensions

The User Model may represent:

- **Communication preferences:** preferred level of detail, tone, terminology, formatting, and language preferences when explicitly established.
- **Workflow preferences:** recurring ways the user prefers tasks to be organised, reviewed, tested, or delivered.
- **Project preferences:** project-specific conventions, architecture decisions, tooling choices, and constraints.
- **Capability preferences:** preferred tools, models, skills, applications, or workflows when the user has established a preference.
- **Decision patterns:** stable, non-sensitive preferences that help the Engine make better defaults, with provenance and confidence.
- **Interaction history:** concise, relevant records of previous outcomes that improve continuity.

Personalisation must not infer or store sensitive traits for the purpose of influencing decisions. It must never weaken security, permissions, privacy controls, verification requirements, or execution limits.

### 9.6.2 Personalisation retrieval

For each task, the Context Builder should retrieve only the subset of the User Model that is materially relevant.

Retrieval priority should be:

1. Current explicit user instruction.
2. Current project constraints and authoritative project memory.
3. Explicitly stated durable user preferences.
4. High-confidence observed workflow preferences.
5. Lower-confidence inferred preferences only when they are harmless and clearly treated as preferences rather than facts.

A current explicit instruction overrides a remembered preference. Project-local constraints override global preferences where they conflict.

### 9.6.3 Preference learning rules

Automatic learning should distinguish:

- **Explicit preference:** directly stated by the user. Highest confidence.
- **Observed preference:** repeated behaviour or repeated accepted outcomes. Medium confidence until sufficiently supported.
- **Inferred preference:** a model-generated hypothesis. Lowest confidence and never treated as a hard constraint.

A single interaction should not normally create a strong durable preference from weak evidence.

The system should record why a preference was learned and allow the user to correct or remove it. When a new preference conflicts with an older one, the memory system should preserve the conflict until it can resolve it from stronger evidence or an explicit user instruction.

### 9.6.4 Personalisation boundaries

Personalisation may change:

- How the Engine communicates.
- Which relevant context it surfaces.
- Which safe defaults it proposes.
- How it structures plans and deliverables.
- Which eligible tools or skills it recommends.
- Which previously established project conventions it applies.

Personalisation may not change:

- Tool permissions.
- Security policy.
- Privacy policy.
- Autonomy-mode security boundaries.
- Hard execution limits.
- Verification requirements.
- The requirement for user approval where policy requires it.
- The prohibition on unsafe or unauthorised actions.

### 9.6.5 User control

The product should provide a clear memory/personality control surface where the user can:

- View durable memories and learned preferences.
- See the source and confidence of a learned preference.
- Correct or delete individual records.
- Clear project memory separately from global user memory.
- Export durable personalisation data.
- Disable automatic learning.
- Temporarily disable personalisation for a task or project.
- Reset learned preferences without deleting unrelated task history where technically possible.

Disabling automatic learning must stop new durable learning. Existing memories should remain available only according to the user's selected retention setting.

### 9.6.6 Personalisation safety invariant

**THE ENGINE should become more useful by remembering how the user works, not more powerful by silently expanding what it is allowed to do.**

The User Model is advisory context. The Policy / Permission Gate remains authoritative.


### 9.5 Open memory design details

Still to be specified: storage technology, embedding/index strategy if any, retention durations, conflict-resolution rules, memory review interface, backup deletion behavior, and exact data categories eligible for automatic extraction. These must be proposed with trade-offs and approved before implementation.



## 10. Safety, Limits, and Failure Handling

The final specification must set numeric hard limits for:

- Maximum model/planning iterations per task.
- Maximum tool calls per task and per step.
- Maximum elapsed task time.
- Model token/context budget.
- Retry count per operation and total retry budget.
- Parallel tool execution.
- Tool-specific runtime and resource use.

**All numeric values are currently TBD.** This blocks implementation of the execution loop until approved.

Required failure behavior:

- Malformed model output: reject; bounded repair if configured; otherwise stop safely.
- Invalid tool arguments: reject before execution and return a structured validation error.
- Permission denied: do not execute; explain or request approval where appropriate.
- Tool timeout: terminate/contain the operation where possible, record timeout, and follow bounded retry policy.
- Tool exception: normalize and record the error; do not crash the whole process.
- Provider unavailable: use only an explicitly configured fallback; otherwise pause or fail safely.
- Context overflow: summarize or prune only according to a defined policy; never silently drop critical constraints.
- Cancellation: stop scheduling new actions and request cancellation of active cancellable operations.
- Verification failure: report partial/unverified completion, not success.
- Process restart: recover only from persisted state with validated transitions; do not repeat non-idempotent actions without reconciliation.

## 11. Initial Test Strategy

Before connecting live model providers, test the brain deterministically with mocked model responses and simulated tools.

Required test groups:

- Request interpretation and clarification.
- Plan validation and dependency ordering.
- Legal and illegal task-state transitions.
- Tool schema validation.
- Permission allow/deny/approval behavior in all three autonomy modes.
- Model malformed output and provider failure.
- Tool exception, timeout, cancellation, and retry exhaustion.
- Loop/token/time budget exhaustion.
- Context overflow and retrieval failure.
- Replanning without budget reset.
- Verification pass, failure, and partial completion.
- Restart/recovery without duplicate non-idempotent execution.
- Skill manifest and permission validation.

Tests must assert that unauthorized actions never execute and that every task reaches a terminal state or a clearly defined waiting state.

## 12. Proposed First Implementation Boundary

Once this specification is complete, audited, and approved, the first code milestone should be a **model-free brain skeleton**:

- Typed task/request/plan/result models.
- Deterministic task state machine.
- Mock model adapter.
- Mock tool registry and executor.
- Policy gate with test permissions.
- Bounded orchestration loop.
- Structured event log.
- Deterministic tests for normal and failure paths.

Do not begin with a live autonomous agent, arbitrary shell access, third-party skills, or a complex multi-agent system. Prove the control loop and safety boundaries first.

## 13. Blocking Owner Decisions

The following decisions must be resolved before the brain specification can be considered implementation-ready:

1. **Memory learning policy:** DECIDED — automatic learning within configured privacy and retention limits. The detailed safeguards and implementation policy in Section 9 still require specification.
2. **Cloud privacy policy:** Which data may be sent to cloud models by default? Should private project files require explicit per-task permission, always remain local, or follow configurable rules?
3. **Approval policy:** Which action categories require confirmation in Assistant, Collaborator, and Autonomous modes?
4. **Execution budgets:** What initial limits should apply to task duration, steps, tool calls, retries, and model usage?
5. **Model routing:** Should the user select a model manually, allow automatic routing, or have both options?
6. **Initial skill scope:** Which single capability should be the first end-to-end specialist: coding, 3D modelling, animation, or research?
7. **Runtime and stack:** Which implementation language/runtime and storage technology should host the local core?

Until these decisions are resolved and the Goldfish audit passes, this document remains a design draft and implementation is not authorized.
