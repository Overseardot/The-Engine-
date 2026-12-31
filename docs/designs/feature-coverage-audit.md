# THE ENGINE: Vision Coverage Audit and Build Roadmap

**Audited:** 2026-12-31 against `main` at `08ebed5` (working tree clean)
**Method:** Direct inspection of `src/jarvis`, `src/desktop_app`, `tests` (6,141 tests collected), `evals`, specs, `docs/designs`, `installer`, `website`, and the MCP catalogue. Every status below is backed by a file, symbol, tool name or config key.

## How to read status

- **Implemented:** shipped in the codebase and reachable in the product.
- **Partial:** a real foundation exists but the requested capability is incomplete.
- **Missing:** no built-in implementation. Many missing rows are already reachable through user-configured MCP servers (marked **MCP**). MCP servers are opt-in subprocesses the user installs; they are not built-in tools and run with the user's privileges.

## Scorecard

| # | Area | Items | Implemented | Partial | Missing |
|---|------|------:|------------:|--------:|--------:|
| 1 | Intelligence and reasoning | 12 | 6 | 5 | 1 |
| 2 | Voice and communication | 12 | 7 | 5 | 0 |
| 3 | Computer control and automation | 15 | 1 | 9 | 5 |
| 4 | Coding and development | 15 | 3 | 8 | 4 |
| 5 | Knowledge and research | 14 | 2 | 7 | 5 |
| 6 | AI tools and abilities | 15 | 1 | 3 | 11 |
| 7 | Creative and engineering | 15 | 0 | 2 | 13 |
| 8 | Autonomous AI agents | 10 | 0 | 2 | 8 |
| 9 | Security and privacy | 15 | 0 | 7 | 8 |
| 10 | Productivity and personal assistant | 15 | 1 | 7 | 7 |
| 11 | Advanced interface | 15 | 0 | 8 | 7 |
| 12 | Integrations and connectivity | 15 | 1 | 6 | 8 |
| 13 | Advanced future features | 15 | 1 | 4 | 10 |
| | **Total** | **183** | **23 (13%)** | **73 (40%)** | **87 (48%)** |

The 48% "missing" figure overstates the gap: roughly a third of those rows are one MCP configuration entry away, and another group is deliberately deferred by the project's own approved architecture draft (`docs/designs/agent-spec.md`) until the permission gate and owner decisions exist.

## Cross-cutting facts that shape every build

1. **No tool approval or permission gate exists.** `run_tool_with_retries` (`src/jarvis/tools/registry.py`) and the reply engine execute every selected tool immediately. The only boundaries are `localFiles` home confinement, `documentSearch` folder allow-lists, web SSRF guards and cooperative cancellation. The Policy/Permission Gate is design-only in `agent-spec.md` sections 3.1, 8 and 10, and arbitrary shell access is explicitly deferred until it exists.
2. **No runtime skill or agent loader.** `.agents/skills` are development-workflow skills for coding agents, not product features. Dynamic capabilities today mean MCP servers only.
3. **Secrets are plaintext** in the user config (`llm_api_key`, `embedding_api_key`, `brave_search_api_key`). No keyring or encryption dependency is installed.
4. **The tool extension point is clean.** Add a `Tool` subclass, register one entry in `BUILTIN_TOOLS` (`tools/registry.py` lines 30-44), and the router, schema generation, dispatch and tests patterns all apply.
5. **The desktop theme is already the requested identity.** `src/desktop_app/themes.py` uses gunmetal zinc neutrals (`#09090b`, `#18181b`, `#27272a`, `#3f3f46`), enamel-like light text (`#f4f4f5`) and crimson accents (`#dc2626`, `#ef4444`, `#7f1d1d`). New UI must reuse the `COLORS` map, never introduce a parallel palette.
6. **The test baseline is healthy and fast for unit tests** (sample suite green; 6,141 collected). The bundled interpreter is `.mamba_env/python.exe` (Python 3.11.18). System `python` is not on PATH.
7. **The evaluator was deliberately removed.** `reply/evaluator.spec.md` is marked Deprecated and the planner replaced it. Re-adding an answer self-critique stage reverses an approved decision and needs explicit owner confirmation plus eval coverage.
8. **CI workflows in the git refs are only the two website workflows** on `origin/develop` (`public-site.yml`, `website-checks.yml`). Feature work still follows the AGENTS.md branch and Conventional Commits rules.

---

## 1. Intelligence and reasoning

Core files: `reply/engine.py` (~2,964 lines), `reply/planner.py`, `reply/compound_query.py`, `reply/enrichment.py`, `memory/conversation.py`, `memory/graph.py`, `memory/graph_ops.py`, `memory/db.py`, `llm/tiers.py`, `llm/factory.py`.

| # | Capability | Status | Evidence and gap |
|---|------------|--------|------------------|
| 1 | Advanced step-by-step reasoning | Partial | Plan-execute for tool tasks is strong: pre-loop plan of up to 5 steps, deterministic direct-exec resolver for small models, progress nudges, plan recovery. No general reasoning or verification trace for non-tool questions; provider `thinking` is pass-through only and stripped before replay. |
| 2 | Multiple models for different tasks | Implemented | Two tiers (`Tier.FAST`, `Tier.CHAT` via `llm/tiers.py`) plus separate embedding and Whisper models. FAST serves intent, routing, extraction, graph placement and digests; CHAT serves the loop, planner, summariser and graph merges. |
| 3 | Automatic model selection per request | Partial | Selection is call-site deterministic by tier and prompt size profile (`model_variants.detect_model_size`). No complexity router choosing between multiple chat models for one user request. |
| 4 | Hybrid local and cloud intelligence | Partial | `OllamaBackend` and `OpenAICompatibleBackend` (LM Studio, vLLM, llama.cpp, LocalAI or any remote URL with key), separate embedding endpoint. No local/cloud task splitting and no cloud-vendor lock-in, consistent with AGENTS.md. |
| 5 | Context awareness | Implemented | `DialogueMemory` hot window with tool-call carry-over, planner recent-message hints, resource IDs, failed-tool carry-over, plan progress, recall gate. |
| 6 | Long-term memory | Implemented | Diary summaries in SQLite with FTS5 plus vector RRF fusion, and a self-organising memory graph (`memory_nodes`) with User/Directives/World branches, warm profile injection, decay scoring and a Qt explorer. |
| 7 | Short-term / working memory | Implemented | Per-reply message list, tool outcome map, invoked-tool history, plan counters, context cache, and an LRU hot cache cleared on new conversation. |
| 8 | Self-evaluation | Partial | Deterministic guards exist: malformed-output detection, completion-evidence gate, duplicate suppression, schema validation, max-turn digest, and a second LLM hygiene review of extracted graph facts. No live answer-review stage; the old evaluator and its tests were removed and its spec is Deprecated. |
| 9 | Planning engine | Implemented | `planner.plan_query` emits bounded steps with concrete tool calls; advisory for large native-tool models, direct-exec for small text-tool models; fail-open to the router. |
| 10 | Adaptive responses | Partial | Learned directives (for example "be concise") are stored in the graph and injected verbatim; prompt sets adapt to model size; persona adapts tone by topic. No explicit verbosity, detail-level or user-expertise setting. |
| 11 | Multi-step execution | Implemented | Native tool-call batches and text-protocol fallback, serial execution, allow-lists, budgets, retries, mid-loop `toolSearchTool` routing, MCP tools, cancellation. |
| 12 | Confidence assessment | Missing | No answer-level confidence score or calibrated abstention. Confidence exists only for Whisper segments and the intent judge's high/medium/low category. |

## 2. Voice and communication

Core files: `listening/listener.py`, `listening/wake_detection.py`, `listening/intent_judge.py`, `listening/state_manager.py`, `output/tts.py`, `output/tune_player.py`, `dictation/dictation_engine.py`.

| # | Capability | Status | Evidence and gap |
|---|------------|--------|------------------|
| 1 | Natural voice conversations | Implemented | Continuous transcript-first capture, wake/hot-window/intent gating, dispatch into the same reply engine, spoken TTS replies. |
| 2 | Speech-to-text | Implemented | Local `faster-whisper` with CUDA/CPU/MLX handling, VAD, hallucination filtering, confidence events. |
| 3 | Text-to-speech | Implemented | Local Piper (auto-download voices, speaker, length/noise scales) and Chatterbox (voice cloning prompt, exaggeration, CFG). No cloud TTS, by constitution. |
| 4 | Wake-word activation | Implemented | Text-based wake detection over Whisper transcripts with aliases and fuzzy matching (`wake_detection.py`), not a dedicated acoustic KWS engine. |
| 5 | Interruptible conversations | Implemented | TTS request interruption, stop commands with fuzzy matching, echo detection so TTS audio is not treated as a new command, shorter utterance timeout during playback. |
| 6 | Different voice personalities | Partial | Multiple Piper voices and Chatterbox voice cloning exist; persona prompts adapt style. No named personality presets or personality manager in settings (a design draft exists at `docs/designs/personality-personalisation-spec.md` and an in-flight remote branch). |
| 7 | Speed and pitch controls | Partial | Speed is configurable (`tts_rate` WPM, Piper `length_scale`). No pitch or semitone control exists in config or TTS code. |
| 8 | Continuous listening with privacy controls | Partial | Transcript-first continuous capture with VAD, named capture-pause reasons, tray voice pause and microphone permission checks. No hardware mute, no persistent privacy indicator beyond the face window, and no one-click "stop all listening" mode. |
| 9 | Automatic language detection | Implemented | Whisper detects language per utterance and it is threaded through dispatch, tools and web search. |
| 10 | Multilingual conversations | Partial | Multilingual STT and language-aware routing work. Spoken replies are constrained to English for Piper/Chatterbox in the engine's TTS rule, and voice quality depends on the installed voice model. |
| 11 | Voice-command shortcuts | Partial | Configurable wake aliases and stop phrases plus the dictation hotkey. No user-defined spoken macros that run an action sequence. |
| 12 | Offline voice operation | Implemented | Whisper, Piper/Chatterbox and Ollama all run locally; the core voice loop needs no cloud service. |

## 3. Computer control and automation

| # | Capability | Status | Evidence and gap |
|---|------------|--------|------------------|
| 1 | Open and close applications | Missing | No app-launch tool. MCP route: curated `macos` automator (macOS only); a custom desktop/shell MCP server on Windows/Linux. |
| 2 | Navigate files and folders | Partial | `localFiles` list/glob/recursive inside the home directory, capped listings. No tree navigation state or path history. |
| 3 | Create, edit and organise documents | Partial | `localFiles` write/append/delete with parent creation, UTF-8 only. No move, copy, rename, mkdir-only, binary or directory delete. |
| 4 | Terminal commands with approval | Missing | No shell tool and no approval gate. `agent-spec.md` defers arbitrary shell until the policy gate exists. MCP shell servers work today but without in-app consent UI. |
| 5 | Automate repetitive tasks | Partial | Planner plus 8-turn agentic loop and MCP chaining handle one-shot routines. No triggers, schedules or saved workflows. |
| 6 | Browser navigation and automation | Partial | `fetchWebPage` does HTTP GET plus text/link extraction only. `playwright` is in requirements but never imported. Curated, wizard-featured `chrome-devtools` MCP provides full browser control. |
| 7 | Read and summarise webpages | Implemented | `fetchWebPage` plus `webSearch` page cascade; the LLM summarises raw tool data. |
| 8 | Screenshots and analysis | Partial | `screenshot` captures a region and runs Tesseract OCR, but capture uses macOS `screencapture` only, the temp image is deleted, and no vision model receives pixels. Windows/Linux return empty text. |
| 9 | Manage downloads | Partial | `localFiles` can list and read `~/Downloads`; no download-aware organisation or progress tool. |
| 10 | Manage startup applications | Missing | No startup-item tool or UI. |
| 11 | Monitor system performance | Missing | `psutil` is installed and used by `desktop_app/app.py` for process control, and `utils/vram.py` parses NVIDIA VRAM, but nothing is exposed as a tool. |
| 12 | Create scheduled tasks | Missing | `tasks.py` is an immediate prompt queue with persistence, not a scheduler; no due-time or recurrence fields. |
| 13 | Clipboard assistance | Partial | Clipboard write and simulated paste exist privately in `dictation/dictation_engine.py`; no LLM-callable clipboard tool. |
| 14 | Keyboard and mouse automation | Partial | `pynput` drives the dictation hotkey and paste keystroke. No general key/mouse tool and no mouse control. |
| 15 | Multi-application workflows | Partial | The planner, tool loop and cross-server MCP calls can chain applications; no visual workflow builder or cross-app state model. |

## 4. Coding and development

| # | Capability | Status | Evidence and gap |
|---|------------|--------|------------------|
| 1 | Code generation | Implemented | Model generates code in chat and can write files through `localFiles` (home confined). |
| 2 | Code explanation | Implemented | File read plus recursive listing supplies code context. |
| 3 | Debugging | Partial | Can read code and logs and reason; cannot run code, tests or a debugger, so no execution feedback loop. |
| 4 | Code optimisation | Partial | Static analysis only; no profiler or benchmark execution. |
| 5 | GitHub repository integration | Missing built-in, MCP available | Curated `github` MCP entry (repos, issues, PRs, code search) and docs example with PAT. |
| 6 | Git commit and branch assistance | Partial | Can advise commands and write files; no git library or shell execution, so cannot commit or branch locally. |
| 7 | Pull request assistance | Missing built-in, MCP available | GitHub/GitLab MCP cover PRs and reviews. |
| 8 | Automatic test generation | Partial | Can write pytest files; cannot execute them or iterate on failures. |
| 9 | Code review | Partial | Reads local code for review; no diff or PR ingestion built in. |
| 10 | Project structure analysis | Partial | Recursive listing and glob; 50-entry cap, home root only, no AST or manifest analysis. |
| 11 | Terminal integration | Missing, MCP available | No PTY or shell tool; shell MCP servers are the current route. |
| 12 | Multi-language support | Implemented for interaction | Unicode-aware routing and multilingual STT; code quality depends on the chosen local model. |
| 13 | Documentation generation | Partial | Writes Markdown/docs files; no doc parser or site generator tool. |
| 14 | Local development environment management | Missing | Desktop manages Ollama and Whisper runtimes only; no package, container or env management tool. |
| 15 | AI-assisted project building | Partial | Chat plus file write plus web plus MCP form a foundation; no run-test-verify loop. |

## 5. Knowledge and research

| # | Capability | Status | Evidence and gap |
|---|------------|--------|------------------|
| 1 | Internet search | Implemented | `webSearch` with DuckDuckGo, Brave key and Wikipedia cascade, SSRF guard, injection fence. |
| 2 | Research mode | Partial | Router selects search plus page fetch for research queries and the planner decomposes them; no named research mode, source ledger or report template. |
| 3 | Source citations | Partial | `documentSearch` returns path, line range and citations; web tools return URLs; no unified bibliography. |
| 4 | PDF reading | Missing | No PDF dependency; document index accepts `.txt`/`.md` only and tests assert PDFs are ignored. |
| 5 | Word document analysis | Missing | No `python-docx`; text-only file boundary. |
| 6 | Excel and spreadsheet analysis | Missing | No `openpyxl`; CSV works as plain text. |
| 7 | Image understanding | Missing | LLM backends are text/chat/embed only; screenshot does classical OCR. |
| 8 | Audio transcription | Partial | faster-whisper powers live listening and dictation; no tool to transcribe an audio or meeting file. |
| 9 | Video summarisation | Missing built-in, MCP available | Curated `youtube-transcript` MCP; local video has no pipeline (`av` is used for audio only). |
| 10 | Knowledge database | Partial | SQLite plus FAISS plus memory graph power the assistant; no user-queryable general tables. Curated `sqlite` MCP. |
| 11 | Personal document search | Implemented (opt-in) | `documentSearch` over explicitly authorised folders with embeddings, citations and coverage reporting. |
| 12 | Automatic note-taking | Partial | Diary and graph memory are automatic; no user notes table or CRUD tool. |
| 13 | Topic-based knowledge organisation | Partial | Self-organising graph with Qt explorer; not user-authored topic workspaces. |
| 14 | Research report generation | Partial | Synthesis plus Markdown file output; no citation formatter or PDF/DOCX export. |

## 6. AI tools and abilities

| # | Capability | Status | Evidence and gap |
|---|------------|--------|------------------|
| 1 | Calculator | Missing | No calculator tool; arithmetic is left to the LLM, a known small-model weakness. |
| 2 | Unit converter | Missing | Only timezone conversion exists in `time_tool.py`. |
| 3 | Weather | Implemented | `getWeather` via keyless Open-Meteo with GeoIP and LLM place fallback. |
| 4 | Calendar integration | Missing, MCP available | No calendar table or tool; planner `@calendar:` refs are argument helpers. Google Calendar via documented Workspace MCP. |
| 5 | Reminder management | Missing | No reminder store, scheduler or proactive notification path. |
| 6 | Email assistance | Missing, MCP available | No mail code; Gmail via documented Workspace MCP, plus Slack/Discord/WhatsApp catalogue entries. |
| 7 | File converter | Missing | Pillow is installed but used for OCR image loading only. |
| 8 | Image generation | Missing | No local image backend; AGENTS.md requires any future option to run locally (for example a user-run ComfyUI endpoint). |
| 9 | Image analysis | Missing (OCR partial) | See 3.8. |
| 10 | Diagram generation | Missing | No Mermaid/Graphviz/drawing output tool. |
| 11 | Data analysis | Partial | Meal totals plus LLM reasoning over CSV/text; no code execution or dataframe tool. Curated `sqlite` MCP. |
| 12 | Spreadsheet generation | Partial | CSV/text output only; no XLSX writer. |
| 13 | Presentation creation | Missing | Markdown/HTML slides only; no PPTX library. |
| 14 | PDF generation | Missing | No PDF writer dependency. |
| 15 | Task manager | Partial | `tasks.py` plus Task Centre run background prompt jobs with persistence; no user to-dos or projects. |

## 7. Creative and engineering capabilities

| # | Capability | Status | Evidence and gap |
|---|------------|--------|------------------|
| 1 | 3D modelling assistance | Missing | No 3D dependency or code; named as a future specialist skill in `agent-spec.md`. |
| 2 | 3D scene generation | Missing | Same; Blender MCP is the intended external-application route in the project brief. |
| 3 | Animation assistance | Missing | Same. |
| 4 | CAD design assistance | Missing | No CAD integration. |
| 5 | Game development assistance | Missing | Godot named as an optional future integration in the brief. |
| 6 | Texture generation | Missing | No local image pipeline. |
| 7 | Material generation | Missing | None. |
| 8 | Shader writing | Missing | Chat can write shader text; no preview or engine connection. |
| 9 | 2D graphics creation | Missing | Pillow present for OCR only; no drawing tool. |
| 10 | Website design and development | Partial | Generates HTML/CSS/JS and writes files; `website/` is the product's own site, not an assistant tool; no preview/deploy tool. |
| 11 | Video editing assistance | Missing | No video encoding pipeline. |
| 12 | Music and sound production | Missing | `tune_player` generates the assistant's own cues; curated Spotify MCP controls playback only. |
| 13 | Diagram and flowchart creation | Missing | None. |
| 14 | Technical drawing assistance | Missing | None. |
| 15 | Project export and file generation | Partial | Writes any UTF-8 text artefact including code, Markdown, CSV, JSON and SVG text; no binary export. |

## 8. Autonomous AI agents

The runtime has one orchestrator (the reply engine), one planner, MCP servers as external tools, and a background prompt queue. There is no multi-agent runtime, no agent manifest and no specialist skill packages. `docs/designs/agent-spec.md` is a working draft that explicitly does not authorise implementation and lists blocking owner decisions.

| # | Agent | Status |
|---|-------|--------|
| 1 | Research agent | Missing (research flows exist inside the single loop) |
| 2 | Coding agent | Missing (file tools plus chat; no run-verify loop) |
| 3 | System agent | Missing (blocked on approval gate) |
| 4 | Creative agent | Missing |
| 5 | Planning agent | Partial (`planner.py` is the planning capability) |
| 6 | Analysis agent | Missing (data reasoning only) |
| 7 | Monitoring agent | Missing (activity publication exists, no watchers) |
| 8 | Testing agent | Missing (can write tests, cannot run them) |
| 9 | Learning agent | Partial (automatic diary/graph learning exists, no separate agent) |
| 10 | Coordinator agent | Partial (the reply engine plus tool router coordinate one loop; no agent delegation) |

## 9. Security and privacy

| # | Capability | Status | Evidence and gap |
|---|------------|--------|------------------|
| 1 | Local encrypted memory | Missing | SQLite databases are plaintext on disk. |
| 2 | Secure API-key storage | Missing | Keys live in plaintext `config.json`; no keyring dependency. |
| 3 | Permission management | Missing for tools | No tool consent layer; OS permissions exist only for microphone and dictation paste. |
| 4 | User authentication | Missing | No login or local user auth. |
| 5 | Application access controls | Missing | No per-app or per-tool policy store. |
| 6 | Command execution sandbox | Missing | No sandbox; MCP servers run unsandboxed with user rights. |
| 7 | File access restrictions | Partial | Strong home confinement for `localFiles`, explicit folder allow-list for document search, reparse-point handling; MCP and shell routes bypass it by design. |
| 8 | Activity logs | Partial | `activity.py` publishes atomic UI state snapshots; debug logs and per-reply tool history exist; no durable, queryable tool-audit ledger. |
| 9 | Backup and restore | Missing for user data | Updater keeps an app bundle `.backup`; no memory/config/data backup or restore feature. |
| 10 | Emergency stop | Partial | Stop word, cancel event, tray voice pause and process cancellation exist; no global hotkey kill switch for all actions. |
| 11 | Confirmation before destructive operations | Partial | UI confirms deletion of history, memories and settings reset; tool-level delete/write/shell calls execute without per-call consent. |
| 12 | Network activity controls | Partial | `web_search_enabled` kill switch and loopback proxy bypass; no global egress allow-list; weather, time, MCP and remote LLM endpoints still connect. |
| 13 | Private mode | Missing | No session mode that suppresses diary/graph writes or clears traces. |
| 14 | Data deletion controls | Partial | Memory viewer deletes nodes/meals, dictation history deletes entries, config directory is openable; no one-click export/wipe of all stores. |
| 15 | Local-only operation mode | Partial | Defaults are local loopback and every cloud path is opt-in; no hard switch that blocks all non-loopback egress. |

## 10. Productivity and personal assistant

| # | Capability | Status | Evidence and gap |
|---|------------|--------|------------------|
| 1 | Daily briefing | Partial | Weather, time, memory and web can be chained; no briefing template or scheduled delivery. |
| 2 | Personal task management | Missing | No to-do store; `tasks.py` is a prompt job queue. |
| 3 | Project management | Missing built-in, MCP available | GitHub/GitLab curated; Notion/Jira/Linear via MCP. |
| 4 | Smart reminders | Missing | No time store or scheduler. |
| 5 | Calendar management | Missing, MCP available | Google Calendar via Workspace MCP. |
| 6 | Email management | Missing, MCP available | Gmail via Workspace MCP. |
| 7 | Meeting transcription | Missing | No meeting capture or audio-file import despite Whisper and dictation infrastructure. |
| 8 | Meeting summaries | Partial | Diary summariser already summarises voice conversations locally; no meeting source linkage. |
| 9 | Document drafting | Implemented | Chat drafting plus saving `.txt`/`.md` through `localFiles`. |
| 10 | Automatic report generation | Partial | Research synthesis and Markdown output; no templates or scheduled reports. |
| 11 | Deadline tracking | Missing | No dated task store. |
| 12 | Routine automation | Partial | One-shot planner/MCP routines; no triggers or saved schedules. |
| 13 | Personal knowledge organiser | Partial | Diary, graph, document search and Memory Viewer form the core; no manual notes/folders/tags. |
| 14 | Daily activity summaries | Partial | Activity snapshots plus diary summaries; no cross-application usage tracking. |
| 15 | Custom workflows | Partial | Ad-hoc MCP/planner chaining; no authoring, persistence or sharing of workflows. |

## 11. Advanced interface

Existing desktop surfaces (`src/desktop_app`): system tray menu, `ChatWindow` with `PhoneShell`, `SettingsWindow` (metadata-driven), `SetupWizard` (11 pages), `MemoryViewerWindow`, `TaskCentreWindow`, `DictationHistoryWindow`, `DiaryUpdateDialog`, `LogViewerWindow`, `FaceWindow`, `SplashScreen`, update dialogs, `IssueReportDialog`, `RuntimeStatusDialog`, MCP catalogue/edit dialogs.

| # | Capability | Status | Gap |
|---|------------|--------|-----|
| 1 | Dedicated dashboard | Missing | Tray status and Runtime Status dialog only. |
| 2 | Multiple conversation workspaces | Missing | One conversation with new-session/rewind/restore IPC; no workspace tabs. |
| 3 | Agent activity monitor | Missing | Task Centre shows queued prompt jobs, not planner/tool step activity; `activity.py` data is not a monitor window. |
| 4 | Live task progress | Partial | Chat thinking indicator, task centre states and internal plan nudges; no persistent step timeline. |
| 5 | Model performance monitor | Missing | No token/latency/quality metrics view. |
| 6 | CPU, RAM and GPU monitoring | Missing | psutil and `vram.py` exist but are not surfaced. |
| 7 | Memory usage monitor | Missing | No process/system memory view. |
| 8 | Tool execution history | Partial | Per-reply tool history and logs; no dedicated searchable history window. |
| 9 | Plugin and skills manager | Partial | MCP catalogue and server editor exist; no skill package manager because no skill runtime exists. |
| 10 | Model download manager | Partial | Wizard downloads Ollama/Whisper models and `whisper_models.py` lists them; no unified manager for all model types. |
| 11 | Customisable personalities | Partial | Persona prompt plus learned directives; no personality editor or presets UI. |
| 12 | Keyboard shortcuts | Partial | Dictation hotkey and chat input keys; no global shortcut map or settings page. |
| 13 | Voice control panel | Partial | Voice fields in Settings and tray pause; no dedicated panel with levels, voices and test. |
| 14 | System health indicator | Partial | Tray status, setup checks and Runtime Status dialog; no consolidated health view. |
| 15 | Custom command centre | Missing | No user-defined command palette or macro grid. |

## 12. Integrations and connectivity

| # | Integration | Status | Route |
|---|-------------|--------|-------|
| 1 | GitHub | Partial | Curated `github` MCP entry and docs example. |
| 2 | Cloudflare | Missing | No code or curated entry; a user-configured Cloudflare MCP server is possible. |
| 3 | Local AI model servers | Implemented | Ollama plus any OpenAI-compatible server (LM Studio, llama.cpp, vLLM, LocalAI). |
| 4 | Google services | Partial | Docs example for Google Workspace (Gmail, Calendar, Drive, Docs, Sheets) over MCP; Google Maps curated. |
| 5 | Microsoft services | Missing | No first-party or curated entry; generic MCP servers can be configured. |
| 6 | Discord | Partial | Docs example for Discord MCP. |
| 7 | OBS Studio | Missing | No integration; an OBS MCP/websocket bridge could be curated later. |
| 8 | Soundcraft Ui24R | Missing | No integration; its web control protocol would need a dedicated local tool. |
| 9 | Web browsers | Partial | `chrome-devtools` MCP curated and wizard-featured; built-in fetch only. |
| 10 | External APIs | Partial | MCP, OpenAI-compatible endpoints, Brave key and keyless Open-Meteo; no generic API caller tool. |
| 11 | Third-party plugins | Partial | MCP servers are the plugin surface; no in-process plugin API. |
| 12 | Community-developed skills | Missing | No runtime skill loader or marketplace. |
| 13 | Mobile companion | Missing | No mobile code in `main`. |
| 14 | Web companion | Missing on `main` | `website/` is a static product site; a `feature/local-website-chat-bridge` branch exists on origin and should be assessed before new web work. |
| 15 | Remote access to the desktop assistant | Missing | No auth, tunnel or relay; the brief specifies web/mobile as clients of the desktop core but the design is unapproved. |

## 13. Advanced future features

| # | Feature | Status | Note |
|---|---------|--------|------|
| 1 | Custom model fine-tuning | Missing | No training pipeline. |
| 2 | Personal knowledge graph | Implemented | The memory graph is a self-organising tree with explorer, warm profile and decay. |
| 3 | Multi-agent collaboration | Missing | Single orchestrator only. |
| 4 | AI-assisted model training | Missing | None. |
| 5 | Autonomous project development | Missing | Blocked on approval gate, budgets and verification loop. |
| 6 | Self-diagnosis and recovery | Partial | CUDA recovery helper, corrupted Whisper cache clear, update `.backup`, provider reachability checks. |
| 7 | Automatic workflow optimisation | Missing | None. |
| 8 | Persistent background agents | Partial | Daemon plus opt-in `TaskManager` worker pool; no scheduled/watch agents. |
| 9 | Cross-device synchronisation | Missing | All stores are local SQLite/files. |
| 10 | Custom AI skill creation | Missing | No skill runtime; custom MCP servers are the current extension path. |
| 11 | Visual understanding of the desktop | Partial | Region screenshot plus OCR only. |
| 12 | Real-time environmental sensors | Missing | No sensor access. |
| 13 | Advanced predictive planning | Missing | Planner is request-scoped. |
| 14 | Personal AI workspace | Missing | No workspace/artifact organisation layer. |
| 15 | Extensible AI ecosystem | Partial | MCP provides a broad ecosystem; no native skill store. |

---

## Proposed build programme

Each batch ships spec-first (`*.spec.md` next to the code), test-first with behaviour tests, British English, `debug_log` at key flows, emoji CLI output, README updates where user-facing, and one Conventional Commit per finished unit. New desktop UI reuses `themes.COLORS`.

### Batch A: Safe read-only and deterministic tool pack (no consent gate required)

Lowest risk, immediate coverage of explicit wishlist rows, follows the `getTime`/`weather` tool template.

1. `systemStats` tool: CPU, per-core load, RAM, swap, disks and NVIDIA GPU via existing `psutil` and `utils/vram.py`. Read-only. Covers 3.11, 11.6, 11.7.
2. `calculator` tool: safe AST arithmetic, no `eval`, bounded expression length. Covers 6.1.
3. `unitConvert` tool: length, mass, temperature, volume, speed, data sizes with explicit tables. Covers 6.2.
4. Cross-platform `screenshot` repair: Pillow `ImageGrab` on Windows/macOS/Linux, honest unsupported result, keep Tesseract OCR. Covers 3.8 and 13.11 partially.
5. `transcribeFile` tool: home-confined audio/video path, reuse the loaded faster-whisper model and `av` decoding, return bounded transcript. Covers 5.8 and 10.7.
6. Notes CRUD (`saveNote`, `searchNotes`, `deleteNote`) with a SQLite table, mirroring the nutrition trio. Covers 5.12 and 10.13.

### Batch B: Consent gate and computer control (the "major capability")

This is the security foundation the project's own spec says must exist before shell, app and input control.

1. Approval spec and core broker: tool risk classes (read, write, shell, input, destructive), allow/deny/ask decisions, bounded wait, timeout, audit record.
2. Daemon IPC approval request/response lines plus a themed desktop approval dialog and voice yes/no approval through the existing speech loop.
3. Durable tool audit ledger (redacted) backing the future tool-history window.
4. `runCommand` shell tool: approval required, working-directory confinement, timeout, output cap, cancellation.
5. `openApp`/`closeApp`, `clipboard` (read gated, write), and `keyboardType`/`hotkey` tools via existing `pynput`, each with explicit risk class.
6. Extend `localFiles` with move, copy, rename and mkdir under the same home confinement.
7. Scheduler: recurrence columns plus a timer over the existing `TaskManager`, with reminder delivery through TTS/desktop notification. Covers 3.12, 6.5, 10.4 and 10.11.
8. Startup-item listing/toggle and Downloads organisation tools.

### Batch C: Intelligence upgrades (the owner's highest-priority section)

1. Answer confidence: structured confidence and uncertainty signals with calibrated abstention; prompt and eval changes together. Covers 1.12.
2. Adaptive detail: `response_detail` (concise/standard/detailed) and optional expertise setting, metadata-driven settings UI, prompt block, eval cases. Covers 1.10.
3. Request-adaptive model routing: FAST complexity classifier that chooses tier/model per request, with config and evals. Covers 1.3.
4. Evidence-based action verifier for tool tasks (the `agent-spec.md` Verifier role), distinct from the deprecated free-form answer evaluator. Covers 1.8 without reviving the removed stage.
5. General reasoning scaffold for hard non-tool questions, bounded and eval-backed. Covers 1.1.
6. Hybrid routing policy once the owner decides the cloud-data rules. Covers 1.4.

### Batch D: Themed desktop dashboard and observability

1. Dashboard window: system stats, Ollama/Whisper/model status, active and recent tasks, recent tool calls from the audit ledger, memory counts.
2. Tool execution history window, model performance view, voice control panel, shortcut map, personality editor, unified model manager.
3. Conversation workspaces after the single-conversation IPC contract is spec'd.

### Batch E: Knowledge formats and productivity

1. PDF, DOCX and XLSX extractors behind `documentSearch` folder authority (new pinned dependencies), plus spreadsheet generation.
2. Research report template with citations and Markdown/DOCX/PDF export.
3. To-do/project store and tools, daily briefing composition, meeting transcription mode.
4. Diagram generation via Mermaid text rendered locally, and local image generation through a user-run local endpoint only.

### Batch F: Integrations and external applications

1. Curate and document MCP entries for Cloudflare, Microsoft 365, OBS, Discord, Blender and other requested services, with honest capability text.
2. Assess the existing `feature/local-website-chat-bridge` branch before any web companion work.
3. Mobile and remote access require an authentication and transport design approved by the owner first.

### Batch G: Security hardening

Keyring-backed API keys with migration, private mode, local-only egress switch, global emergency-stop hotkey, one-click data export/wipe, user-data backup/restore, and optional field-level encryption.

### Batch H: Agents

Do not build the ten-agent vision yet. Complete and Goldfish-audit `agent-spec.md`, resolve its seven blocking owner decisions, ship the model-free brain skeleton and one end-to-end specialist, then add specialist agents only where the single loop cannot cope.

## Owner decisions (recorded 2026-12-31)

1. **First build batch:** Batch D, desktop dashboard and monitors, starting with system stats, engine/model status, tasks and tool history.
2. **Approval policy:** build the full Assistant / Collaborator / Autonomous autonomy modes in Batch B, with the policy gate, approval UX and audit ledger those modes require. Exact numeric budgets still need a proposal before implementation.
3. **Cloud policy:** not decided. Keep the current local-first default and add no cloud-routing or data-sharing changes until the owner chooses a policy.
4. **Self-evaluation:** revive the full answer self-critique stage in Batch C. This reverses the Deprecated evaluator decision, so Batch C must rewrite `reply/evaluator.spec.md`, restore an implementation behind a config flag, and add before/after eval cases.
5. First specialist skill scope (coding, research, documents or creative) remains undecided until Batch H.

## Remaining decisions before Batch B/C/F

1. Execution budgets: max turns, tool calls, elapsed time, retries and token budgets for approved actions.
2. Cloud policy: what data may go to user-configured remote models, and whether private files require per-task consent.
3. First specialist skill scope: coding, research, documents or creative tooling.
