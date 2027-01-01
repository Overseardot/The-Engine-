# Dashboard window

The Dashboard is the read-only observability surface for the running engine.
It lives in `desktop_app/dashboard_window.py`, depends on `jarvis` read models
and utilities, and never writes assistant data except the explicit
clear-history action. `jarvis` has no knowledge of this window.

## Opening and lifecycle

- The tray menu opens **📊 Dashboard**. The window is constructed lazily on
  first open and retained; closing it hides or closes the dialog without
  stopping the daemon.
- The window is a `QDialog` using `JARVIS_THEME_STYLESHEET` and the shared
  `themes.COLORS` palette. It introduces no parallel colours.
- Content sits inside a `QScrollArea` whose content keeps its minimum usable
  size, so revealing or refreshing sections never grows the window beyond the
  screen.
- A `QTimer` refreshes the panels every 5 seconds by default. Tests and embedded
  callers may pass `refresh_ms=0` to create an inactive timer. The timer stops
  when the dialog closes.

## Data providers

The window receives all data through callables so it stays testable without a
live daemon, database or microphone:

- `stats_provider()` returns a `system_stats.collect_system_stats()` snapshot.
- `status_provider()` returns an engine/model mapping supplied by the tray.
- `task_provider()` returns newest-first task record mappings.
- `history_provider()` returns newest-first tool history mappings.
- `clear_history_callback()` deletes tool history rows and returns the count.

Default providers return empty data; the tray wires the real providers from
the selected config database and tray/daemon state.

## Panels

1. **System:** aggregate CPU percentage with a progress bar, logical/physical
   core counts, RAM used/total with a bar, swap, one bar per fixed disk, and
   GPU name plus used/total memory when present. Byte values use
   `system_stats.format_bytes`.
2. **Engine and models:** provider, chat model, fast model, embedding model,
   configured MCP server count, daemon state and listening state. Missing
   values render as `N/A`, never as a crash.
3. **Recent tasks:** newest-first task records with a status glyph and the
   redacted prompt. The list is read-only.
4. **Tool history:** newest-first dispatches showing time, status glyph, tool
   name, duration and the redacted argument summary. The list is read-only.
   **Clear history** asks for confirmation, calls
   `clear_history_callback`, then refreshes.

## Failure behaviour

Each panel refresh is isolated. A raising provider shows that panel's
unavailable message and leaves the other panels and the previous content
usable. The periodic timer must never propagate a provider exception into the
Qt event loop.

## Privacy

The dashboard displays only redacted history summaries and persisted task
prompts. It adds no network calls, no telemetry and no new persistence.
Clearing history removes rows from the active local database through the
existing history store.
