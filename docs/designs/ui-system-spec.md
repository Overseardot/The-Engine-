# THE ENGINE — Dark UI System Specification

**Status:** Design proposal  
**Target:** Rust/Dioxus browser app first, served locally by a Rust backend; desktop and mobile targets later  
**Visual direction:** Dark, focused, professional engineering workspace; follow the uploaded HTML chat prototype  
**Repository:** `Overseardot/The-Engine-`  
**Implementation approach:** Follow `docs/designs/rust-native-migration-architecture.md`. Implement incrementally, preserve existing behaviour, and verify each change with focused tests and a desktop smoke test.

## 1. Product intent

Create one coherent THE ENGINE browser application first. The UI is a control surface for the existing assistant, not a new assistant runtime or a public hosted multi-user service. The first deployment runs locally on the user's computer and is opened in their browser.

The interface must preserve the repository's product principles:

- Offline-first and privacy-first. No vendor-locked cloud dependency, telemetry, analytics, external fonts, or third-party UI scripts.
- Voice-first with text chat as a first-class companion. Voice and text remain views of one conversation.
- The core `jarvis` package remains independent of UI packages.
- The existing PyQt6 desktop application remains available as a rollback path during the browser-first migration.
- The first UI is Dioxus WebAssembly served by a local Rust/Axum host. Shared Rust UI and application code can later power desktop and mobile targets. It is not the public marketing website or a hosted multi-user service.
- Existing runtime capabilities must be discovered and represented honestly. The UI must not imply that 3D generation, animation, skill installation, or other future capabilities are already implemented if the runtime does not expose them.

Visible product branding is **THE ENGINE — Professional Engineering Intelligence**. Existing internal Python package names and daemon contracts remain unchanged in this UI project.

## 2. Repository findings and boundaries

The current repository already contains:

- A PyQt6 system-tray desktop application in `src/desktop_app/`.
- A companion chat window in `src/desktop_app/chat_window.py`, specified by `chat_window.spec.md`.
- A shared desktop theme in `src/desktop_app/themes.py`.
- A metadata-driven settings window and first-run setup wizard.
- A task centre, runtime diagnostics, activity log, face widget, and Flask-based memory viewer.
- A daemon-owned shared dialogue memory and chat IPC protocol in `src/jarvis/daemon.py`.
- A static public product website in `website/`, governed by `website/website.spec.md`.

The public website is a crawlable product/marketing site. Its specification prohibits analytics, external scripts/fonts, and forms that collect visitor data. It must remain separate from the interactive local browser application.

The existing desktop theme is dark graphite with amber accents. The existing chat specification also describes a dark phone-like window. A dark redesign therefore requires coordinated changes to the shared theme and affected UI specifications, not just a stylesheet override on one screen.

## 3. Target architecture

The technology migration is defined by `docs/designs/rust-native-migration-architecture.md`. That document is authoritative for the Rust workspace, Dioxus browser target, Axum local server, Python compatibility bridge, ownership boundaries, and migration stages.

This document defines the visual system and information architecture.

### 3.1 Browser-first UI

- Build the first application interface in Rust with Dioxus Web, compiled to WebAssembly.
- Serve the compiled app from the local Rust/Axum process; the browser is the client and Rust owns application state.
- Use local CSS, fonts, icons, and assets only. Do not add external scripts, fonts, analytics, or CDN dependencies.
- The first release runs on the user's computer and binds to loopback only. It is not publicly accessible by default.
- Do not introduce a permanent React/TypeScript frontend.
- The existing PyQt6 app remains a rollback path during migration and is retired only after browser feature parity and Rust capability migration.

### 3.2 Assistant integration

- UI actions call typed, versioned same-origin Rust API operations; they do not access databases, provider credentials, or Python internals directly.
- Runtime/chat/task updates arrive through typed server-sent events (SSE).
- During migration, Rust supervises the existing Python daemon through the versioned local sidecar protocol defined in the Rust migration architecture.
- The Python daemon remains the sole owner of its conversation memory and query lock until the Rust runtime takes ownership through a tested cutover.
- The interface never fabricates model responses, status, capability availability, or task progress.

### 3.3 Deployment boundaries

- The local web host binds only to loopback and validates Host/Origin, session access, and state-changing requests.
- The static public `website/` remains a separate marketing site and must not host private assistant state or secrets.
- A future remotely hosted mode is a separate architecture requiring authentication, tenant isolation, remote secret management, and explicit security review.
- Desktop and mobile targets are later delivery stages that reuse the shared Rust UI and application core through platform adapters.
 
## 4. Information architecture

Use the following names and information hierarchy in the browser app. Preserve these names when later adding desktop and mobile targets.

### Primary navigation

1. **Chat** — the single shared conversation, with voice/listening status and text composer.
2. **Activity** — current assistant state and recent local activity/log events.
3. **Skills** — capability catalogue. Show installed/available state only when backed by real runtime metadata. Do not invent installable skills or wire inert install buttons.
4. **Memory** — open the existing Memory Viewer and its supported data; do not create a parallel memory store.
5. **Models** — display configured provider, model names, and local readiness using existing runtime diagnostics. Do not expose credentials.
6. **Settings** — use the existing metadata-driven configuration system. Preserve unknown config keys and minimal-config save behavior.

### Global header

- THE ENGINE wordmark and concise descriptor.
- Assistant availability state: Starting, Ready/Listening, Paused, Busy, Stopped, or Error as supported by actual runtime signals.
- Explicit voice-listening state and pause/resume action where the current runtime permits it.
- Local web app connection and server status, clearly labelled. Desktop-only launch controls may be added when a desktop shell exists.
- No fabricated online/cloud status. Local and user-configured endpoint status must be labelled accurately.

### Chat workspace

- A clear, empty first-use state; never seed fake sample messages into the real transcript.
- One transcript shared with voice, preserving current redaction and memory semantics.
- User and assistant messages have distinct alignment and accessible contrast.
- Visible thinking/busy state, error state, and cancellation control.
- Multiline composer with send action and keyboard hint.
- Stop cancels only the current query; it must not stop the assistant daemon or voice listener.
- Rewind is disabled while a query is active and when the daemon is unavailable.
- Text chat remains silent; voice output belongs to the voice path only.

### Activity workspace

- Current runtime/listening state.
- Recent activity with timestamps and clear severity/status labels.
- Redacted queries and scrubbed replies only.
- Plain-text rendering for logs; never render log content as HTML.
- Do not duplicate the complete log viewer if opening the existing viewer is more reliable.

### Skills workspace

- Read-only catalogue in the first UI iteration.
- Clearly distinguish built-in, installed, unavailable, and planned capabilities only when those states are provided by a trustworthy source.
- No fake progress, sample skills, or inert action buttons.
- Community/developer installation workflows are out of scope until a real installer, trust model, permissions model, and skill manifest contract are specified.

### Models and Settings

- Reuse existing configuration metadata and runtime diagnostics.
- Show provider, chat model, embedding model, and readiness without exposing API keys or other secrets.
- Do not add new provider choices or send data to a vendor.
- Existing setup wizard remains the first-run setup authority.

## 5. Visual system

### Design character

Dark, precise, calm, and professional. Use the uploaded HTML chat prototype as the visual reference for the overall composition, sidebar, chat history, model selector, welcome state, prompt suggestions, composer, and settings modal. Preserve its visual character while adapting it to THE ENGINE's existing capabilities. Avoid excessive gradients, glassmorphism, glowing neon, decorative animation, and oversized rounded cards.

### Colour tokens

| Token | Value | Existing Qt token | Use |
|---|---|---|---|
| `canvas` | `#0a0b0f` | `bg_primary` | Main dark application background |
| `surface` | `#12141a` | `bg_secondary` | Sidebar and primary panels |
| `surface-muted` | `#1a1d26` | `bg_tertiary` | Secondary surfaces |
| `surface-card` | `#161920` | `bg_card` | Cards and grouped content |
| `surface-hover` | `#1e222c` | `bg_hover` | Hover and selected surfaces |
| `text-primary` | `#f4f4f5` | `text_primary` | Main high-contrast text |
| `text-secondary` | `#a1a1aa` | `text_secondary` | Supporting text |
| `text-muted` | `#71717a` | `text_muted` | Metadata and hints |
| `border` | `#27272a` | `border` | Dividers and control borders |
| `accent` | `#f59e0b` | `accent_primary` | Primary accent and active controls |
| `accent-strong` | `#fbbf24` | `accent_secondary` | Accent emphasis and hover |
| `accent-muted` | `#92400e` | `accent_muted` | Subtle accent details |
| `success` | `#22c55e` | `success` | Ready/success |
| `warning` | `#f59e0b` | `warning` | Attention |
| `danger` | `#ef4444` | `error` | Errors and destructive actions |

These values are the current shared Qt palette in `src/desktop_app/themes.py`. The uploaded prototype remains the visual reference; if it uses a materially different value for a corresponding token, reconcile that difference before styling the browser application.

All text and interactive states must meet WCAG 2.1 AA contrast requirements. Do not use colour alone to convey status.

### Typography and spacing

- Use system fonts only: Segoe UI on Windows, system UI fallback elsewhere.
- Use a compact, readable hierarchy; body text 14–16 px in desktop/web layouts.
- Use consistent 4 px spacing increments.
- Prefer subtle 8–12 px radii for panels and controls.
- Use restrained borders and soft neutral surfaces instead of heavy shadows.
- Motion is optional, brief, and disabled/reduced when the operating system requests reduced motion.

### Desktop/web consistency

Maintain one token source of truth in the design specification. Implement equivalent dark tokens in Qt and CSS; do not attempt to share runtime-specific stylesheet code between PyQt and the browser. The uploaded prototype is a visual reference, not an implementation to paste in unchanged.

### Uploaded prototype: reuse and integration constraints

Reuse the prototype's visual hierarchy and interaction concepts, but do not transplant its standalone application logic as the production assistant UI.

The following prototype behaviors must be replaced or reviewed before integration:

- Simulated assistant replies must be removed; every displayed assistant response must come from the existing daemon.
- Browser-local chat persistence must not become a second source of truth; the daemon-owned conversation remains authoritative.
- Arbitrary endpoint configuration and browser-held bearer-token behavior must not bypass THE ENGINE's existing configuration, redaction, or credential-handling boundaries.
- External Tailwind and Google Fonts dependencies must be removed; use local/system assets and CSS so the interface works offline.
- Dynamic HTML rendering must safely escape or sanitize all assistant, user, and log content. Prefer text nodes for untrusted content.
- Model names, online indicators, and connection states must be populated from real runtime metadata, never placeholders presented as facts.
- Attachments, code rendering, and other controls must be connected only when a supported backend operation exists; otherwise hide or clearly disable them.

## 6. Responsive browser behavior

- Wide screens: persistent left navigation and central workspace.
- Medium screens: narrower/collapsible navigation.
- Small screens: compact top bar and a mobile navigation pattern; composer remains reachable and does not obscure the transcript.
- Support keyboard navigation, visible focus, screen-reader labels, zoom to 200%, and reduced motion.
- Do not require hover to discover essential controls.

## 7. Privacy and security requirements

- Browser server is loopback-only and is not remotely accessible from other devices.
- Validate Host, Origin, Referer, and Fetch Metadata headers on all browser requests.
- Protect state-changing routes with a launch-scoped unpredictable token and same-origin checks.
- Use POST for state-changing actions; never mutate state through GET.
- Apply existing redaction before model submission and before any activity output.
- Never return API keys, passwords, raw provider credentials, or unredacted secrets to the browser.
- Render transcript and log content as text, not trusted markup.
- Apply bounded request sizes and input validation.
- Do not log authorization tokens or raw credentials.
- No analytics, telemetry, external font services, remote scripts, or third-party trackers.

## 8. Explicit non-goals for this iteration

- Public hosted web application, accounts, multi-user access, or remote access from phones over the internet/LAN.
- Replacing the existing PyQt6 desktop runtime with Electron, Tauri, or a new desktop framework.
- Rewriting the daemon or creating a second assistant runtime.
- Replacing the public product website.
- Building a new memory database or conversation/session system.
- Implementing speculative capabilities such as 3D generation or animation merely to fill the interface.
- Skill marketplace, third-party cloud services, analytics, or telemetry.

## 9. Implementation sequence

Follow the browser-first migration stages in `docs/designs/rust-native-migration-architecture.md`:

1. Establish a reproducible baseline for the current Python assistant and its user data.
2. Add the Rust workspace, Dioxus Web app, and Axum local host with the dark visual system.
3. Secure the loopback web host and add the supervised, versioned Python compatibility bridge.
4. Connect real chat/status/SSE/cancel events; keep the Python daemon as the conversation owner initially.
5. Move configuration, application lifecycle, memory, model orchestration, tools, and voice into Rust in separate tested stages.
6. Add desktop and mobile targets after the browser app and shared Rust application core are stable.
7. Retire PyQt6 and the Python runtime only after capability parity, data migration, and rollback checks pass.

Use the ordinary development cycle: design, build, test, improve. Do not deploy the public product website as part of the application migration.

## 10. Acceptance criteria

- The desktop UI is implemented in Rust/Dioxus and follows the dark visual system.
- The first Rust web app runs in a browser on Windows through a loopback-only Axum host and accurately reports runtime availability.
- The browser UI can submit a real request to the existing Python assistant through the supervised bridge and receive streamed events.
- Chat busy, failure, stopped, and cancellation states reflect real runtime events.
- The Python daemon remains the sole conversation owner until the Rust memory/runtime cutover is complete.
- No UI path fabricates assistant replies, model names, capability availability, or progress.
- Secrets and unredacted private data are not exposed to UI components or logs.
- Existing user data, settings, voice, memory, task handling, tools, and tray lifecycle remain usable during migration.
- Desktop and mobile later use the shared Rust UI/application contracts and are introduced only after browser and core stability.
- PyQt6 and Python runtime dependencies are removed only after their capabilities have migrated and parity tests pass.
- The public product website remains static and separate.
