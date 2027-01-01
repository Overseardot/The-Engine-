# Tool-call history

The tool-call history is a local, redacted audit of tool dispatches. It backs
the dashboard's Tool History panel and gives the user an inspectable record of
what THE ENGINE called. It is an activity record, not a conversation store:
raw arguments and full tool outputs are never persisted here.

## One row per dispatch

`run_tool_with_retries` records exactly one row for every dispatch it handles,
including built-in tools, MCP tools, unknown names and cancelled calls. Each
row contains:

- `created_at`: UTC ISO-8601 timestamp.
- `tool_name`: the canonical name, including the `server__tool` form for MCP.
- `arguments_summary`: a bounded, redacted summary of the arguments.
- `success`: whether the tool returned a successful result.
- `duration_ms`: wall-clock dispatch time in milliseconds.
- `error_message`: a bounded, redacted error string, or `NULL`.

Recording is best-effort. A history failure must never change the tool result
or interrupt the reply loop.

## Argument summary

`summarise_tool_args(args)` renders a compact one-line-per-field summary:

- Values for keys whose name contains `password`, `secret`, `token`, `key`,
  `apikey` or `authorization` are replaced with `[REDACTED]` regardless of the
  value's shape.
- String values are whitespace-collapsed and truncated; nested containers are
  compact JSON and truncated.
- The whole summary is passed through `jarvis.utils.redact.redact` so embedded
  tokens, emails and card numbers are scrubbed, then hard-capped at 800
  characters.
- Non-mapping arguments render through the same redaction and cap.

## Storage and retention

Rows live in the `tool_call_history` table in the same SQLite database as the
diary, meals and task records. The table is created with the rest of the
schema. Only the newest 500 rows are retained; pruning runs after inserts.

`Database.record_tool_call(...)` writes a row, `get_tool_call_history(limit)`
returns newest-first mappings with `limit` clamped to 1 to 200 (default 50),
and `clear_tool_call_history()` deletes all rows and returns the deleted count.

## Desktop read model

`ToolHistoryStore(db_path)` is the desktop-facing reader. It opens the database
with a short busy timeout and returns the same mapping shape as
`get_tool_call_history`. A missing database file or missing history table
yields an empty list rather than raising. `clear()` removes all rows through a
normal connection so the dashboard can offer a clear-history action. The
desktop never writes individual history rows; the daemon's `Database` is the
only writer.

## Privacy

All data stays in the user's local database. The summary deliberately excludes
full argument payloads and tool outputs. Clearing history removes the rows from
the active database; backups and exports made by the user are outside this
contract.
