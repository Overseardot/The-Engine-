"""Redacted tool-call history helpers and the desktop read model.

The daemon's :class:`jarvis.memory.db.Database` owns the write path and the
``tool_call_history`` table. This module owns the argument-summary contract
and the small read-only store the desktop dashboard uses. See
``history.spec.md``.
"""

from __future__ import annotations

import json
import re
import sqlite3
from pathlib import Path
from typing import Any, Mapping, Optional

from ..utils.redact import redact

#: Hard cap for the stored argument summary.
MAX_SUMMARY_CHARS = 800

#: Number of newest rows retained in the database.
MAX_HISTORY_ROWS = 500

#: Default and maximum read sizes for history consumers.
DEFAULT_READ_LIMIT = 50
MAX_READ_LIMIT = 200

_VALUE_STRING_LIMIT = 160
_VALUE_CONTAINER_LIMIT = 200
_MAX_FIELDS = 20

_SENSITIVE_KEY = re.compile(
    r"(password|passwd|secret|token|key|authorization|credential)",
    re.IGNORECASE,
)


def _render_value(value: Any) -> str:
    if value is None or isinstance(value, (bool, int, float)):
        return str(value)
    if isinstance(value, str):
        text = " ".join(value.split())
        if len(text) <= _VALUE_STRING_LIMIT:
            return text
        return text[: _VALUE_STRING_LIMIT - 3] + "..."
    try:
        text = json.dumps(value, ensure_ascii=False, default=str,
                          separators=(",", ":"))
    except (TypeError, ValueError):
        text = str(value)
    text = " ".join(text.split())
    if len(text) <= _VALUE_CONTAINER_LIMIT:
        return text
    return text[: _VALUE_CONTAINER_LIMIT - 3] + "..."


def summarise_tool_args(args: Optional[Mapping[str, Any] | Any]) -> str:
    """Return a bounded, redacted one-line summary of tool arguments."""
    if args is None:
        return ""

    if isinstance(args, Mapping):
        parts: list[str] = []
        for key, value in list(args.items())[:_MAX_FIELDS]:
            key_text = str(key)
            if _SENSITIVE_KEY.search(key_text):
                rendered = "[REDACTED]"
            else:
                rendered = _render_value(value)
            parts.append(f"{key_text}: {rendered}")
        text = "; ".join(parts)
    else:
        text = " ".join(str(args).split())

    return redact(text, max_len=MAX_SUMMARY_CHARS)


def _row_to_dict(row: sqlite3.Row) -> dict:
    return {
        "id": row["id"],
        "created_at": row["created_at"],
        "tool_name": row["tool_name"],
        "arguments_summary": row["arguments_summary"] or "",
        "success": bool(row["success"]),
        "duration_ms": row["duration_ms"],
        "error_message": row["error_message"],
    }


class ToolHistoryStore:
    """Desktop-facing reader and clearer for the tool-call history table."""

    def __init__(self, db_path: str) -> None:
        self.db_path = str(db_path)

    def _read_only_uri(self) -> str:
        return Path(self.db_path).resolve().as_uri() + "?mode=ro"

    def recent(self, limit: int = DEFAULT_READ_LIMIT) -> list[dict]:
        """Return newest-first history rows, or an empty list when unavailable."""
        try:
            bounded = max(1, min(MAX_READ_LIMIT, int(limit)))
        except (TypeError, ValueError):
            bounded = DEFAULT_READ_LIMIT

        if not Path(self.db_path).exists():
            return []

        connection: Optional[sqlite3.Connection] = None
        try:
            connection = sqlite3.connect(self._read_only_uri(), uri=True, timeout=5)
            connection.row_factory = sqlite3.Row
            rows = connection.execute(
                """
                SELECT id, created_at, tool_name, arguments_summary,
                       success, duration_ms, error_message
                FROM tool_call_history
                ORDER BY id DESC
                LIMIT ?
                """,
                (bounded,),
            ).fetchall()
        except sqlite3.Error:
            return []
        finally:
            if connection is not None:
                connection.close()

        return [_row_to_dict(row) for row in rows]

    def clear(self) -> int:
        """Delete all history rows. Returns the number removed, or 0."""
        if not Path(self.db_path).exists():
            return 0
        connection: Optional[sqlite3.Connection] = None
        try:
            connection = sqlite3.connect(self.db_path, timeout=5)
            cursor = connection.execute("DELETE FROM tool_call_history")
            connection.commit()
            return int(cursor.rowcount or 0)
        except sqlite3.Error:
            if connection is not None:
                connection.rollback()
            return 0
        finally:
            if connection is not None:
                connection.close()
