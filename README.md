<div align="center">

# THE ENGINE

### Professional engineering intelligence.

A practical-task AI assistant designed to help people plan, create, build, and get work done.

**Local-first foundation · Voice and text interaction · Extensible capabilities**

</div>

---

## About

THE ENGINE is being developed as a general-purpose autonomous assistant. Its long-term direction includes software development, 3D modelling, animation, research, and other practical tasks.

The current foundation is a local-first desktop assistant with voice and text interaction. The project will be stabilised before its capabilities and architecture are specialised further.

## Development direction

- **Local-first execution:** Keep primary execution and personal data on the user's own hardware wherever practical.
- **Hybrid intelligence:** Support local models and user-configured remote endpoints.
- **One assistant experience:** Keep capabilities accessible through a coherent conversational interface.
- **Extensible skills:** Combine built-in capabilities with installable community and developer skills.
- **Cross-platform ambition:** Target desktop, web, and mobile over the course of development.

These are product direction statements, not claims that every capability or platform is already implemented.

## Current status

THE ENGINE is in its foundation and stabilisation stage. The immediate priorities are to establish a reliable development baseline, make the project identity consistent, and verify the inherited functionality before adding major new capabilities.

## What it can do today

- **Voice and text in one conversation:** local Whisper speech recognition, local Piper and Chatterbox speech, wake-word and hot-window activation, interruptible playback, and hold-to-dictate with paste.
- **A real assistant loop:** a bounded tool-using reply engine with a task planner, plus diary and self-organising graph memory that stay on the device.
- **Built-in tools:** web search, webpage reading, home-directory file operations, opt-in document search, screenshot OCR, weather, world time, a calculator, unit conversion and nutrition tracking.
- **A desktop dashboard:** live CPU, memory, disk and GPU monitors, engine and model status, recent tasks and a redacted history of tool calls.
- **More tools through MCP:** configure local MCP servers for browser automation, GitHub, calendars, smart-home control and other integrations.

Capabilities that depend on a specific proprietary cloud service with no local option are intentionally not included.

## Development

The repository's development rules are maintained in [AGENTS.md](AGENTS.md). Evaluation notes are in [EVALS.md](EVALS.md), and product design documents are in [docs/designs](docs/designs/).

Do not treat inherited evaluation results as verified THE ENGINE results until they have been reproduced against this repository.

