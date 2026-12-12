# THE ENGINE — Rust-Native Migration Architecture

**Status:** Proposed target architecture  
**Repository:** `Overseardot/The-Engine-`  
**Target:** Browser-first local web app; desktop shell and mobile interfaces follow  
**Migration principle:** Replace subsystems incrementally while keeping a working assistant at every milestone.

## 1. Executive decision

Move THE ENGINE toward a Rust-native application and runtime.

The target stack is:

- **UI:** Dioxus web, written in Rust and compiled to WebAssembly, with local HTML/CSS styling.
- **Local web host/API:** Axum + Tokio Rust server, serving the UI and owning application services on the user's machine.
- **Desktop shell later:** Reuse the shared Dioxus UI and Rust application core in a desktop target after the browser workflow is stable.
- **Mobile later:** Evaluate Dioxus mobile targets after desktop and platform capability work.
- **Application core:** Rust workspace using Tokio for asynchronous orchestration.
- **Persistence:** SQLite, accessed through a Rust-owned repository/data layer.
- **Model access:** provider adapters for local inference and remote OpenAI-compatible or vendor APIs.
- **Local model inference:** a replaceable backend abstraction. Evaluate Candle and llama.cpp-based inference separately against the model families and hardware THE ENGINE actually supports.
- **Temporary compatibility:** the existing Python application remains a supervised sidecar until each of its responsibilities has a tested Rust replacement.

Dioxus is selected as the first UI candidate because its current framework supports web, desktop, and mobile from a Rust codebase. Its default desktop/mobile rendering uses a WebView; its alternative WGPU renderer is experimental and is not a foundation requirement for this migration. See the official Dioxus platform overview: https://dioxuslabs.com/ and https://docs.rs/dioxus/latest/dioxus/.

The first product is a local web application: a Rust process starts on the user's computer, binds only to loopback, serves the Dioxus WebAssembly UI, and exposes a same-origin API. The browser is the client; the Rust process remains the authority for state, credentials, memory, and model access. This is not a public hosted multi-user service. A later hosted deployment is a separate operating mode requiring explicit authentication, tenant isolation, remote secret management, and deployment hardening.

This is a target architecture, not a claim that every platform target or native capability is already production-ready. Confirm current framework versions and build prerequisites with a small technical spike before committing to a release matrix.

## 2. Existing system and migration constraints

The repository currently has a substantial Python assistant, not a blank backend:

- `src/jarvis/daemon.py` coordinates listening, reply generation, text submission, speech output, memory, and shutdown.
- The daemon owns shared dialogue memory, a query lock, redaction, cancellation, diary updates, and MCP runtime lifecycle.
- `src/jarvis/config.py` owns settings and supported model metadata.
- The assistant has local database and memory modules, model/provider integrations, tools, MCP support, voice listening, dictation, and TTS.
- `src/desktop_app/` contains the PyQt6 tray application, chat window, settings, setup wizard, memory viewer, task centre, activity/log views, diagnostics, and update handling.
- The current dependency set includes Python audio, speech, model, database, browser automation, and desktop packages. Replacing the UI alone will not remove the Python runtime dependency.

These existing responsibilities must be mapped to explicit Rust modules before implementation. Do not infer that a Python module has been replaced merely because a Rust UI can call it.

### Non-negotiable migration constraints

1. Preserve existing user data and configuration. Back up databases before any schema migration.
2. Keep one authoritative conversation/memory owner at a time.
3. Keep the current Python daemon authoritative for a capability until its Rust replacement passes parity tests.
4. Never run the Python and Rust implementations of the same stateful capability concurrently.
5. Do not expose the Python sidecar as a public network service.
6. Do not silently remove voice, dictation, tools, MCP, setup, diagnostics, or tray functionality during UI migration.
7. Never claim a model, device, skill, or platform is supported until a real capability probe confirms it.
8. Keep the existing Python application runnable during early migration so rollback is possible.

## 3. Target system layout

```text
the-engine/
├── apps/
│   ├── web/                      # Dioxus WebAssembly browser app (first UI)
│   ├── desktop/                  # Dioxus desktop shell (later)
│   └── mobile/                   # Dioxus mobile entry point (later)
├── crates/
│   ├── engine-server/            # Axum local web host, HTTP API and event stream
│   ├── engine-app/               # Application state and use cases
│   ├── engine-domain/            # Core types and domain rules
│   ├── engine-runtime/            # Agent loop, planning and execution
│   ├── engine-models/             # Provider and local inference adapters
│   ├── engine-memory/             # Conversation, diary, retrieval and storage
│   ├── engine-tools/              # Built-in tool contracts and execution
│   ├── engine-skills/             # Skill manifests, permissions and loading
│   ├── engine-voice/              # Audio capture, ASR and speech output
│   ├── engine-platform/           # OS integration, files, process and browser launch
│   ├── engine-config/             # Typed config, migration and secrets
│   ├── engine-events/             # Typed application events
│   └── engine-python-bridge/      # Temporary sidecar protocol and supervisor
├── legacy-python/                 # Existing Python package during transition
├── migrations/                    # Versioned database migrations
├── assets/                        # Local fonts, icons and static resources
└── Cargo.toml                     # Rust workspace
```

This is the intended destination layout. The first implementation should not move the whole Python tree immediately. Keep the existing `src/jarvis/` and `src/desktop_app/` in place while the Rust workspace is introduced alongside them. Move or delete legacy files only after the owning Rust capability is complete and the old entry points are no longer needed.

## 4. Ownership and dependency rules

### 4.1 Domain and application core

`engine-domain` contains stable concepts that do not depend on Dioxus, a model provider, SQLite, or Python:

- Conversation, message, turn, task, tool, skill, model, provider, and runtime-state types.
- IDs, timestamps, status enums, and validation rules.
- Permission and capability descriptions.

`engine-app` owns application use cases and coordinates interfaces:

- Submit message, cancel turn, get conversation, list capabilities.
- Start/pause/resume/stop supported runtime services.
- Read/update settings through typed operations.
- Start/monitor/cancel tasks.
- Publish state changes as typed events.

UI code calls use cases; it must not query the database, spawn arbitrary processes, or invoke model providers directly.

### 4.2 Runtime

`engine-runtime` owns the agent execution lifecycle:

1. Accept a validated request.
2. Apply privacy and redaction policy.
3. Load the appropriate conversation context.
4. Select a configured model/provider.
5. Ask the model for a response or tool call.
6. Validate requested tool calls against permissions.
7. Execute permitted tools and feed results back to the model.
8. Persist the completed turn and emit events.
9. Stop safely on cancellation, timeout, shutdown, or failure.

The runtime must enforce one active turn per conversation unless a later explicit concurrency design safely supports parallel work. Cancellation must cancel the current turn, not terminate the whole application or voice service.

### 4.3 Model layer

Define a provider-neutral interface, for example:

- `ModelProvider`: enumerate models, inspect readiness, send a request, stream response events, cancel a request.
- `ModelRequest`: messages, model identifier, tool definitions, generation parameters, and cancellation context.
- `ModelEvent`: started, text delta, tool request, usage, completed, failed, cancelled.

Use adapters for remote APIs and local inference. Keep model metadata and capability claims provider-sourced. Secrets are read from the Rust configuration/secret boundary and are never returned to the UI.

Do not bind the architecture to one inference engine. Candle is a Rust-native ML framework with GPU support and model implementations, but its supported model/operation matrix must be tested against THE ENGINE's required models. llama.cpp may offer a broader practical local-model path through a native binding, at the cost of a C/C++ dependency. Select a backend only after measuring model coverage, quantization support, GPU support, memory use, startup time, throughput, and Windows packaging.

### 4.4 Memory and storage

Rust becomes the only writer when a storage subsystem is migrated.

- Begin by documenting the current SQLite schema, indexes, transaction boundaries, and file locations.
- Create a backup and checksum before each migration.
- Use numbered, transactional migrations with rollback or restore instructions.
- Preserve conversation IDs and timestamps where possible.
- Import existing data with a one-time, idempotent importer.
- Validate row counts, referential integrity, and representative retrieval results.
- Do not let Python and Rust both write the same database during the transition.

A Rust-owned repository interface should hide the database implementation from the runtime and UI. SQLite remains a sensible local-first default; the exact crate choice should be validated with async/concurrency requirements before adoption.

### 4.5 Tools and skills

Tools are explicit capabilities, not arbitrary shell access.

Every tool must declare:
- Stable tool ID and version.
- Input/output schema.
- Required permission scopes.
- Whether it is read-only or mutating.
- Timeout and cancellation behavior.
- Audit/redaction policy.

Built-in tools run through typed Rust interfaces. External MCP support should use a Rust MCP client adapter and preserve server trust/permission boundaries.

Community skills should not be loaded as arbitrary native dynamic libraries. Prefer a manifest-driven capability model with explicit permissions and a sandboxed WASM/WASI execution option for third-party code. A skill must not gain filesystem, network, process, or secret access unless the user has granted the relevant capability.

## 5. Python compatibility sidecar

Python remains temporarily available for capabilities not yet ported. Rust owns process supervision and the cross-language boundary.

### Protocol

Use newline-delimited JSON messages over the child process's stdin/stdout. Standard output is protocol-only; diagnostics go to stderr. Include a protocol version and request ID on every request and response.

Example envelope:

```json
{
  "protocol": "the-engine-bridge",
  "version": 1,
  "request_id": "uuid",
  "kind": "chat.submit",
  "payload": {
    "conversation_id": "conversation-id",
    "text": "User request"
  }
}
```

Response and event envelopes use the same protocol/version/request ID and a typed `kind`. Define schemas for handshake, capability discovery, status, chat submit, chat events, cancellation, task events, and shutdown. Reject unknown protocol versions and malformed or oversized messages.

### Sidecar rules

- Rust starts and supervises the Python process; it does not use a shared TCP port.
- The child receives only the environment variables and file access it needs.
- No credentials are sent in command-line arguments.
- A handshake reports bridge version and supported capabilities before the UI exposes them.
- Rust applies bounded message sizes, timeouts, cancellation, restart policy, and graceful shutdown.
- Python logs never contaminate stdout protocol messages.
- The sidecar is not allowed to become a second source of truth for migrated state.
- Each capability has exactly one active owner, declared in a capability ownership table.

### Capability ownership table

During transition, maintain a checked-in table with: capability, current owner, target owner, bridge operation, data owner, parity tests, migration status. The table is the source of truth for which side implements each capability.

## 6. Web-first UI and local server architecture

### 6.1 Browser application

Build the first production interface as a Dioxus web application written in Rust and compiled to WebAssembly. Use local CSS, icons, and fonts; do not depend on external scripts, fonts, analytics, or CDN assets.

The interface follows the uploaded dark prototype: left navigation, conversation history, assistant/model header, centered first-use state, prompt suggestions, multiline composer, attachment affordances only when implemented, and settings surfaces.

Initial navigation:
- Chat
- Activity
- Skills
- Memory
- Models
- Settings

The UI consumes typed API responses and server-sent events. It does not store a second authoritative conversation in browser local storage. User preferences may be cached locally only where explicitly allowed and must reconcile with the Rust configuration owner.

The UI must show actual runtime state. If a feature is not implemented or a provider is unavailable, display that truthfully rather than rendering simulated output or placeholder model names.

### 6.2 Rust local web host

`engine-server` uses Axum and Tokio to:
- Serve the compiled Dioxus web assets.
- Expose versioned same-origin HTTP endpoints for application use cases.
- Stream runtime/chat/task events using Server-Sent Events (SSE) initially.
- Accept cancellation and other state-changing operations through explicit HTTP commands.
- Start and supervise the temporary Python sidecar.
- Own process lifecycle, configuration, credentials, and application state.

The server binds to `127.0.0.1` (and `::1` where supported) only. It must never bind to `0.0.0.0` by default. It should choose an available port and launch the browser at the exact local origin. The chosen port and browser launch token must be communicated to the browser securely; do not place provider credentials in URLs.

Use a versioned API namespace such as `/api/v1`. Define typed request/response schemas for health, capabilities, chat submission, conversation retrieval, cancellation, runtime status, activity, settings, models, and tasks. SSE events carry typed event names and IDs so clients can reconnect without duplicating completed messages. Keep request IDs and idempotency rules for state-changing operations.

Do not add a public remote API or cloud account system in this first milestone. If a hosted mode is added later, design it as a distinct deployment profile with authentication, user/tenant isolation, per-user storage, rate limits, remote secret storage, and explicit network exposure controls.

### 6.3 Browser and server security

- Validate the request `Host` and `Origin` against the exact loopback origin.
- Use a per-launch random session capability for browser-to-local-server access; keep it out of referrer-bearing URLs and logs. Prefer a secure bootstrap mechanism such as a one-time local handoff followed by an HttpOnly, SameSite=Strict cookie.
- Protect state-changing routes against CSRF; reject cross-origin requests and unexpected content types.
- Set restrictive CSP and security headers; serve all app assets locally.
- Do not enable permissive CORS.
- Do not expose credentials, raw config secrets, or unrestricted filesystem/process APIs to the browser.
- Bound request bodies, event queues, uploads, tool outputs, and connection lifetimes.
- Provide a clear stop/shutdown control and safe behaviour when the browser tab closes or reconnects.

### 6.4 Later application targets

1. Ship and stabilize the local browser app first.
2. Add the Dioxus desktop target using the same shared UI components and Rust application core; provide tray, notifications, startup, and native file dialogs through `engine-platform`.
3. Add Android/iOS targets after application lifecycle, storage, permissions, and platform adapters are stable.

Dioxus supports multiple targets, but shared UI code does not mean every OS capability is identical. Platform-specific functions must be explicit adapters with feature checks and fallbacks.

## 7. Voice, speech and media

Voice is a first-class capability and must not disappear during migration.

Migrate it in separate adapters:
- Audio capture/output device discovery and streams.
- Voice activity detection and capture lifecycle.
- Speech recognition.
- Text-to-speech.
- Dictation and history.

Keep audio device access and callbacks outside the UI. Use Rust-native libraries where reliable on the target OS; use narrow FFI bindings or the Python sidecar temporarily where native Rust coverage is not yet adequate. Avoid embedding large model weights in the application binary. Download, verify, cache, and manage model assets separately.

## 8. Security and privacy

- Local-first by default; remote providers are opt-in and clearly identified.
- Store credentials using OS credential storage where available; encrypt or protect fallback storage.
- Never expose secrets to Dioxus components or browser-visible state.
- Validate all tool arguments and enforce permission scopes in the Rust core.
- Treat model output, tool output, imported files, and skill manifests as untrusted input.
- Use safe text rendering; sanitize any supported Markdown/HTML renderer.
- Bound file sizes, prompt sizes, tool output, timeouts, and event queues.
- Use structured, redacted logs.
- Bind the initial web host to loopback only; validate Host/Origin, use a per-launch browser session capability, and protect state-changing operations against CSRF.
- Apply a restrictive Content Security Policy and security headers; disallow permissive CORS and external scripts.
- Keep the static public marketing site separate from the private local assistant application.

## 9. Migration stages

### Stage 0 — Baseline and inventory

- Reproduce the existing Python test baseline.
- Record launch, shutdown, voice, chat, memory, task, model, settings, and tool behaviour.
- Back up representative user data and configuration.
- Build a capability inventory and assign current owners.
- Record supported operating systems and packaging requirements.

**Exit:** baseline tests and a repeatable manual smoke-test checklist exist.

### Stage 1 — Rust workspace and browser shell

- Add the Cargo workspace, Dioxus web application, and Axum local web host without deleting Python.
- Serve the compiled browser app from the Rust process on loopback.
- Create the dark design tokens and primary navigation.
- Implement empty, loading, unavailable, busy, and error states.
- Add app-level traits, typed API contracts, and event types.
- Add same-origin, Host/Origin, session bootstrap, and CSRF protections before exposing state-changing routes.
- Use real runtime metadata where available; do not simulate chat replies.

**Exit:** the Rust server launches on Windows, opens the browser UI, binds only to loopback, and displays honest runtime availability.

### Stage 2 — Python bridge

- Implement the versioned JSONL sidecar protocol.
- Supervise the current Python daemon as one compatibility capability.
- Bridge status, chat submission, reply events, busy state, cancellation, and graceful shutdown.
- Ensure the daemon remains the sole owner of conversation memory and query locking during this stage.

**Exit:** the browser UI can complete a real chat turn through the existing assistant, receive streamed events, reconnect safely, and cancel a turn without killing the daemon.

### Stage 3 — Rust application services and configuration

- Port typed configuration and validation.
- Add secure credential storage.
- Port runtime status, activity events, task lifecycle, and application shutdown coordination.
- Preserve unknown config keys until migration is complete.

**Exit:** Rust owns application lifecycle/configuration; Python remains only a capability provider where necessary.

### Stage 4 — Rust memory and conversation

- Implement repositories and schema migrations.
- Import existing memory/database content from a backup.
- Verify counts, IDs, timestamps, diary behaviour, retrieval, redaction, and backup restore.
- Switch the active writer only after parity tests pass.

**Exit:** Rust is the sole memory/database owner and Python cannot write the migrated stores.

### Stage 5 — Rust model and agent runtime

- Implement remote provider adapters first, using existing configured providers.
- Add streaming, cancellation, tool-call validation, retries, timeouts, and usage accounting.
- Add local inference adapters after model compatibility benchmarks.
- Migrate the agent loop and tool orchestration.
- Compare representative prompts and tool workflows against the Python baseline.

**Exit:** normal text conversations and supported tool workflows run entirely through the Rust runtime.

### Stage 6 — Tools, MCP and skills

- Port built-in tools in small groups.
- Add a Rust MCP client adapter.
- Implement permission prompts and capability scopes.
- Add a versioned skill manifest and sandbox execution.
- Keep unported tools on the Python bridge until parity is demonstrated.

**Exit:** each supported tool/skill has a single Rust owner, tests, and a declared permission model.

### Stage 7 — Voice and speech

- Port audio lifecycle and device handling.
- Replace ASR and TTS integrations with Rust-native or narrow FFI adapters.
- Preserve voice/text shared conversation semantics.
- Test device hot-plug, permission denial, cancellation, shutdown, and CPU/GPU fallback.

**Exit:** voice, dictation, and text operate against the same Rust-owned conversation/runtime.

### Stage 8 — Remove Python runtime

- Confirm no production feature depends on the bridge.
- Remove Python startup and bridge code.
- Remove obsolete Python desktop/runtime dependencies and entry points.
- Retain migration/import tooling if users may still have legacy data.
- Publish upgrade and rollback instructions.

**Exit:** clean installation and normal operation do not require Python.

## 10. Testing and quality gates

Every stage adds tests before switching ownership.

- Unit tests for domain types, validation, permissions, config and repositories.
- Contract tests for provider adapters and the Python bridge.
- Integration tests for chat, tool calls, memory, cancellation and shutdown.
- Migration tests using copies of real legacy database fixtures with sensitive data removed.
- Security tests for untrusted model/tool output, secrets, path traversal, malformed bridge messages, permission denial, and local endpoint origin/host validation.
- Platform smoke tests for Windows first, then Linux/macOS.
- Performance tests for startup time, memory usage, model loading, event latency and audio latency.

A capability is considered migrated only when its parity tests pass, its data ownership is unambiguous, and the old implementation can be disabled without breaking the user workflow.

## 11. Risks and decisions to validate

| Risk | Mitigation |
|---|---|
| Full rewrite delays usable product | Keep each stage independently usable; migrate one capability at a time |
| Rust local inference lacks parity with current models | Keep a provider abstraction; benchmark Candle and llama.cpp before choosing |
| Audio ecosystem requires native FFI | Isolate audio/ASR/TTS behind traits and use narrow adapters |
| Data loss during database conversion | Backups, transactional migrations, idempotent import and restore tests |
| Two runtimes mutate the same memory | Single-writer ownership table and explicit cutover |
| Browser/server lifecycle and local-origin security | Loopback-only binding, per-launch session capability, Host/Origin validation, CSRF protection and security tests |
| Mobile parity takes longer than desktop | Browser-first; later targets share core and UI with explicit platform adapters |
| Skill execution becomes a security boundary | Manifest permissions, sandboxing, explicit user approval and audit logs |

## 12. First implementation deliverables

The first coding milestone should be deliberately small:

1. Add a Rust workspace with `engine-domain`, `engine-app`, `engine-server`, `engine-python-bridge`, and a Dioxus web app.
2. Create the dark browser UI shell that matches the supplied prototype.
3. Start the Rust server on loopback, serve the web assets, and launch the user's browser.
4. Implement the protected same-origin API and SSE event stream.
5. Start the existing Python daemon as a supervised child process.
6. Complete a real chat request, streamed response, reconnect, and cancellation through the bridge.
7. Add integration tests for API security, bridge framing, busy responses, cancellation, daemon crash, and graceful shutdown.
8. Keep the existing PyQt6 application available as the rollback path.

Do not port model inference, SQLite schemas, audio, or all tools in this first milestone. Prove the Rust web host can safely operate the existing assistant first.

