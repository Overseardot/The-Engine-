"""Behaviour tests for redacted tool-call history and its registry hook."""

from __future__ import annotations

import sqlite3
from types import SimpleNamespace

import pytest

from jarvis.memory.db import Database
from jarvis.tools import history, registry
from jarvis.tools.base import Tool
from jarvis.tools.types import ToolExecutionResult


pytestmark = [pytest.mark.unit]


class _OkTool(Tool):
    @property
    def name(self) -> str:
        return "okTool"

    @property
    def description(self) -> str:
        return "succeeds"

    @property
    def inputSchema(self):
        return {"type": "object", "properties": {}}

    def run(self, args, context) -> ToolExecutionResult:
        return ToolExecutionResult(success=True, reply_text="done")


class _FailTool(Tool):
    @property
    def name(self) -> str:
        return "failTool"

    @property
    def description(self) -> str:
        return "fails"

    @property
    def inputSchema(self):
        return {"type": "object", "properties": {}}

    def run(self, args, context) -> ToolExecutionResult:
        return ToolExecutionResult(success=False, reply_text=None, error_message="boom")


def test_summarise_masks_sensitive_keys_and_keeps_useful_context():
    summary = history.summarise_tool_args({
        "url": "https://example.com/page",
        "api_key": "sk-abcdefghijklmnopqrstuvwxyz123456",
        "password": "hunter2",
        "query": "weather in London",
    })

    assert "hunter2" not in summary
    assert "sk-abcdefghijklmnopqrstuvwxyz123456" not in summary
    assert "[REDACTED]" in summary
    assert "example.com" in summary
    assert "London" in summary


def test_summarise_scrubs_embedded_tokens_and_caps_length():
    token = "sk-" + "a" * 32
    summary = history.summarise_tool_args({"note": f"token {token} " + "x" * 5000})

    assert token not in summary
    assert len(summary) <= history.MAX_SUMMARY_CHARS


def test_summarise_handles_empty_and_non_mapping_values():
    assert history.summarise_tool_args(None) == ""
    assert history.summarise_tool_args(["a", "b"])
    assert history.summarise_tool_args("plain text")


def test_database_records_and_reads_history_newest_first(db):
    db.record_tool_call(
        tool_name="webSearch",
        arguments_summary="query: cats",
        success=True,
        duration_ms=42,
    )
    db.record_tool_call(
        tool_name="runCommand",
        arguments_summary="command: dir",
        success=False,
        duration_ms=7,
        error_message="denied",
    )

    rows = db.get_tool_call_history()
    assert [row["tool_name"] for row in rows] == ["runCommand", "webSearch"]
    assert rows[0]["success"] == 0
    assert rows[0]["error_message"] == "denied"
    assert rows[1]["duration_ms"] == 42


def test_history_is_bounded_to_the_newest_500_rows(db):
    for index in range(505):
        db.record_tool_call(
            tool_name="t", arguments_summary=str(index), success=True
        )

    total = db.conn.execute(
        "SELECT COUNT(*) FROM tool_call_history"
    ).fetchone()[0]
    assert total == history.MAX_HISTORY_ROWS

    rows = db.get_tool_call_history(limit=5000)
    assert len(rows) == 200  # Read limit is clamped to 200.
    assert rows[0]["arguments_summary"] == "504"


def test_clear_history_removes_every_row(db):
    db.record_tool_call(tool_name="t", arguments_summary="x", success=True)
    assert db.clear_tool_call_history() == 1
    assert db.get_tool_call_history() == []


def test_reader_reads_committed_rows_and_clears(tmp_path):
    path = tmp_path / "history.db"
    writer = Database(str(path), sqlite_vss_path=None)
    writer.record_tool_call(
        tool_name="getTime", arguments_summary="", success=True, duration_ms=3
    )
    writer.close()

    store = history.ToolHistoryStore(str(path))
    rows = store.recent()
    assert len(rows) == 1
    assert rows[0]["tool_name"] == "getTime"

    assert store.clear() == 1
    assert store.recent() == []


def test_reader_tolerates_missing_file_and_table(tmp_path):
    missing = history.ToolHistoryStore(str(tmp_path / "absent.db"))
    assert missing.recent() == []

    empty_db = tmp_path / "empty.db"
    connection = sqlite3.connect(empty_db)
    connection.execute("CREATE TABLE unrelated (id INTEGER)")
    connection.commit()
    connection.close()

    store = history.ToolHistoryStore(str(empty_db))
    assert store.recent() == []


def test_registry_records_successful_dispatch(db, monkeypatch):
    monkeypatch.setitem(registry.BUILTIN_TOOLS, "okTool", _OkTool())
    cfg = SimpleNamespace(voice_debug=True)

    result = registry.run_tool_with_retries(
        db, cfg, "okTool", {"value": 1}, "sys", "orig", "redacted"
    )

    assert result.success is True
    rows = db.get_tool_call_history()
    assert len(rows) == 1
    row = rows[0]
    assert row["tool_name"] == "okTool"
    assert row["success"] == 1
    assert isinstance(row["duration_ms"], int)
    assert row["created_at"]


def test_registry_records_failed_dispatch(db, monkeypatch):
    monkeypatch.setitem(registry.BUILTIN_TOOLS, "failTool", _FailTool())
    cfg = SimpleNamespace(voice_debug=True)

    result = registry.run_tool_with_retries(
        db, cfg, "failTool", {}, "sys", "orig", "redacted"
    )

    assert result.success is False
    row = db.get_tool_call_history()[0]
    assert row["success"] == 0
    assert "boom" in (row["error_message"] or "")


def test_registry_history_failure_never_breaks_dispatch(monkeypatch):
    monkeypatch.setitem(registry.BUILTIN_TOOLS, "okTool", _OkTool())

    class _BrokenDB:
        def record_tool_call(self, **kwargs):
            raise RuntimeError("disk full")

    cfg = SimpleNamespace(voice_debug=True)
    result = registry.run_tool_with_retries(
        _BrokenDB(), cfg, "okTool", {}, "sys", "orig", "redacted"
    )
    assert result.success is True
