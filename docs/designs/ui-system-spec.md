# THE ENGINE — Dark UI System Specification

**Status:** Design proposal  
**Target:** Native desktop UI + local browser UI  
**Visual direction:** Dark, focused, professional engineering workspace; follow the uploaded HTML chat prototype  
**Repository:** `Overseardot/The-Engine-`  
**Implementation approach:** Implement incrementally, preserve existing behaviour, and verify each change with focused tests and a desktop smoke test.

## 1. Product intent

Create one coherent THE ENGINE interface for desktop and browser use. The UI is a control surface for the existing assistant, not a new assistant runtime or a separate cloud product.

The interface must preserve the repository's product principles:

- Offline-first and privacy-first. No vendor-locked cloud dependency, telemetry, analytics, external fonts, or third-party UI scripts.
- Voice-first with text chat as a first-class companion. Voice and text remain views of one conversation.
- The core `jarvis` package remains independent of UI packages.
- The desktop application remains usable without the browser interface.
- The browser interface is a local companion served by the desktop application on loopback. It is not the public marketing website and is not a hosted multi-user service.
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

The public website is a crawlable product/marketing site. Its specification prohibits analytics, external scripts/fonts, and forms that collect visitor data. It must remain separate from the interactive local browser companion.

The existing desktop theme is dark graphite with amber accents. The existing chat specification also describes a dark phone-like window. A dark redesign therefore requires coordinated changes to the shared theme and affected UI specifications, not just a stylesheet override on one screen.

## 3. Target architecture

### 3.1 Desktop

Keep the existing PyQt6 application and tray lifecycle. Redesign the existing windows and navigation in place; do not replace the runtime, daemon, setup flow, or settings metadata system.

The desktop shell becomes a resizable workspace:

- Left navigation rail on normal desktop widths.
- Main content area for the selected workspace.
- Compact header with assistant identity, runtime state, and primary controls.
- A persistent composer when the Chat workspace is active.
- Responsive collapse of the navigation rail at constrained window sizes.
- Existing system-tray controls remain available.

The existing application is tray-first rather than a conventional main-window app. The tray's current **Chat** action is the entry point for the new workspace; it should open or raise the single workspace window. Do not introduce a second chat instance or a second daemon.

The workspace should replace the current phone-shaped presentation of `ChatWindow` while retaining its public constructor/callback contract where practical. The existing chat implementation's transcript, signal bridge, busy/cancel handling, daemon status updates, and one-time hot-window seeding must be preserved. The shell must preserve existing entry points and lifecycle behavior for chat, settings, setup, logs, memory, task centre, face/status, updates, and shutdown. Secondary workspaces may initially open their existing windows/dialogs rather than duplicating their functionality.

### 3.2 Browser companion

Add a separate local web UI package under `src/web_app/`. It is served by a loopback-only Flask server owned and started by the desktop application when the user explicitly opens **Open in browser**.

The web companion:

- Binds only to loopback interfaces; never binds to `0.0.0.0`, a LAN address, or a public interface.
- Uses same-origin requests and rejects foreign Origin/Referer and cross-site browser requests, following the existing Memory Viewer protection pattern.
- Uses a per-launch unpredictable access token or equivalent same-user local authorization for state-changing requests. Do not place secrets in query strings or logs.
- Does not expose arbitrary filesystem, shell, model-provider, or MCP operations through generic endpoints.
- Does not start a second daemon or maintain a second conversation.
- Does not become a public website or require a remote server.
- Is stopped with the owning desktop application and reports unavailable state if the desktop/daemon is not running.

The public `website/` directory remains a static product website and is not repurposed as the application.

### 3.3 Shared assistant boundary

The desktop UI and browser UI must call the same application-level adapter owned by the desktop application. The adapter routes submissions and cancellation through the existing daemon integration:

- Bundled mode uses the existing daemon callbacks.
- Subprocess mode uses the existing `__CHAT_QUERY__:`, `__CHAT_CANCEL__`, and `__CHAT__:` IPC channel.
- The daemon continues to own the single dialogue memory, query lock, redaction, cancellation, and reply execution.
- The UI must not read or write the dialogue database directly to simulate a conversation.
- No UI package may be imported by `src/jarvis/`.

The browser bridge may expose only narrowly scoped operations required by the interface: read assistant/runtime status, read the current in-memory conversation view, submit one text query, cancel the active query, and open explicitly supported existing views. Rewind and other stateful controls must be exposed only if the bridge can preserve the existing daemon semantics exactly.

The existing daemon's one-query-at-a-time rule remains authoritative. A busy response must be visible and must never silently queue or discard a message.

## 4. Information architecture

Use the same names and information hierarchy in desktop and browser layouts.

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
- Browser launch action in desktop only.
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

These values are the current shared Qt palette in `src/desktop_app/themes.py`. The uploaded prototype remains the visual reference; if it uses a materially different value for a corresponding token, reconcile that difference before styling the browser companion.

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

1. Refine the affected implementation specs: `desktop_app.spec.md`, `chat_window.spec.md`, and a new `src/web_app/web_app.spec.md`; keep the `AGENTS.md` spec registry accurate.
2. Implement the shared dark design tokens and desktop workspace shell in the existing PyQt6 package, preserving current runtime behaviour.
3. Connect the desktop chat view to the existing daemon callbacks and IPC; remove any simulated or placeholder conversation behaviour.
4. Implement the loopback-only browser companion and narrow bridge only after the desktop adapter is working and tested.
5. Add focused tests for navigation, chat busy/cancel behaviour, shared conversation behaviour, redaction, browser loopback binding, origin/host rejection, token validation, and desktop/browser lifecycle.
6. Run the repository's relevant tests, lint/type checks, and desktop smoke test. Capture desktop and browser screenshots at wide and narrow viewports.
7. Do not merge or deploy the public product website as part of this UI change.

## 10. Acceptance criteria

- Desktop and browser interfaces visibly share the dark token system and information architecture.
- Desktop remains functional if the browser companion is disabled or unavailable.
- Browser UI is reachable only from the same machine and rejects foreign origins/hosts.
- Both interfaces submit to the same daemon-owned conversation and obey the existing query lock.
- Busy, failure, stopped, paused, and cancellation states are represented accurately.
- Stop never shuts down the daemon or voice listener.
- No secrets or unredacted query content are exposed by the browser bridge or logs.
- Existing settings metadata, unknown-key preservation, setup flow, memory viewer, task centre, and tray lifecycle remain intact.
- No unimplemented capability is represented as working.
- The public product website remains static and separate.
- Tests cover the above boundaries and pass on supported desktop platforms.
