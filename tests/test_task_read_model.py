"""Read-only recent-task query used by the desktop dashboard."""

from __future__ import annotations

import sqlite3

import pytest

from jarvis.memory.db import Database
from jarvis.tasks import read_recent_tasks


pytestmark = [pytest.mark.unit]


def _task(task_id: str, status: str = "completed", created: float = 1000.0):
    return {
        "id": task_id,
        "prompt": f"Prompt {task_id}",
        "status": status,
        "result": "done",
        "error": None,
        "created_at": created,
        "started_at": created + 1,
        "completed_at": created + 2,
    }


def test_reads_newest_tasks_first_from_a_committed_database(tmp_path):
    path = tmp_path / "tasks.db"
    db = Database(str(path), sqlite_vss_path=None)
    db.upsert_task_record(_task("one", created=100.0))
    db.upsert_task_record(_task("two", created=200.0))
    db.close()

    rows = read_recent_tasks(str(path))

    assert [row["id"] for row in rows] == ["two", "one"]
    assert rows[0]["prompt"] == "Prompt two"
    assert rows[0]["status"] == "completed"


def test_limit_is_bounded(tmp_path):
    path = tmp_path / "tasks.db"
    db = Database(str(path), sqlite_vss_path=None)
    for index in range(5):
        db.upsert_task_record(_task(f"t{index}", created=float(index)))
    db.close()

    assert len(read_recent_tasks(str(path), limit=2)) == 2
    assert len(read_recent_tasks(str(path), limit=0)) == 1
    assert len(read_recent_tasks(str(path), limit=10_000)) == 5


def test_missing_database_returns_empty(tmp_path):
    assert read_recent_tasks(str(tmp_path / "absent.db")) == []
    assert read_recent_tasks("") == []


def test_database_without_task_table_returns_empty(tmp_path):
    path = tmp_path / "empty.db"
    connection = sqlite3.connect(path)
    connection.execute("CREATE TABLE unrelated (id INTEGER)")
    connection.commit()
    connection.close()

    assert read_recent_tasks(str(path)) == []
