"""Behaviour tests for the themed read-only dashboard window."""

from __future__ import annotations

import pytest
from PyQt6.QtWidgets import QMessageBox

from desktop_app.dashboard_window import DashboardWindow


pytestmark = [pytest.mark.unit, pytest.mark.usefixtures("no_network")]


def _stats():
    return {
        "collected_at": "2026-12-31T17:31:01Z",
        "cpu": {
            "percent": 42.0,
            "per_cpu": [10.0, 20.0],
            "count_logical": 8,
            "count_physical": 4,
        },
        "memory": {
            "total_bytes": 32 * 1024 ** 3,
            "available_bytes": 20 * 1024 ** 3,
            "used_bytes": 12 * 1024 ** 3,
            "percent": 37.5,
        },
        "swap": {"total_bytes": 4 * 1024 ** 3, "used_bytes": 0, "percent": 0.0},
        "disks": [
            {
                "path": "C:\\",
                "total_bytes": 500 * 1024 ** 3,
                "used_bytes": 250 * 1024 ** 3,
                "free_bytes": 250 * 1024 ** 3,
                "percent": 50.0,
            }
        ],
        "gpu": {
            "name": "NVIDIA Example GPU",
            "total_mb": 2048,
            "used_mb": 1024,
            "source": "nvidia-smi",
        },
    }


def _status():
    return {
        "daemon_running": True,
        "listening": True,
        "provider": "ollama",
        "chat_model": "gemma4:e4b",
        "fast_model": "gemma4:e2b",
        "embedding_model": "nomic-embed-text",
        "mcp_servers": 2,
    }


def _tasks():
    return [
        {"id": "t2", "prompt": "Summarise my day", "status": "running"},
        {"id": "t1", "prompt": "What is the weather?", "status": "completed"},
    ]


def _history():
    return [
        {
            "id": 2,
            "created_at": "2026-12-31T17:30:00Z",
            "tool_name": "webSearch",
            "arguments_summary": "query: cats",
            "success": True,
            "duration_ms": 1234,
            "error_message": None,
        },
        {
            "id": 1,
            "created_at": "2026-12-31T17:29:00Z",
            "tool_name": "runCommand",
            "arguments_summary": "command: dir",
            "success": False,
            "duration_ms": 12,
            "error_message": "denied",
        },
    ]


@pytest.fixture
def window(qapp):
    view = DashboardWindow(
        stats_provider=lambda: _stats(),
        status_provider=lambda: _status(),
        task_provider=lambda: _tasks(),
        history_provider=lambda: _history(),
        refresh_ms=0,
    )
    yield view
    view.close()
    view.deleteLater()
    qapp.processEvents()


def test_system_panel_renders_bars_memory_gpu_and_disks(window):
    assert window.cpu_bar.value() == 42
    assert window.ram_bar.value() == 38
    assert window.swap_bar.value() == 0
    assert len(window.disk_bars) == 1
    assert window.disk_bars[0].value() == 50

    system_text = window.system_body.text()
    assert "4 cores" in system_text and "8 threads" in system_text
    assert "12.0 GB" in system_text and "32.0 GB" in system_text
    assert "NVIDIA Example GPU" in system_text
    assert "1024 MB" in system_text and "2048 MB" in system_text
    assert "C:\\" in system_text


def test_engine_panel_renders_models_and_state(window):
    text = window.engine_body.text()
    assert "ollama" in text
    assert "gemma4:e4b" in text
    assert "gemma4:e2b" in text
    assert "nomic-embed-text" in text
    assert "2" in text
    assert "Listening" in text or "listening" in text.lower()


def test_task_and_history_lists_render_rows(window):
    assert window.task_list.count() == 2
    assert "Summarise my day" in window.task_list.item(0).text()
    assert window.task_list.item(0).text().startswith("🔵")

    assert window.history_list.count() == 2
    first = window.history_list.item(0).text()
    assert "webSearch" in first
    assert "✅" in first
    assert "1.2 s" in first or "1.2s" in first
    assert "cats" in first

    second = window.history_list.item(1).text()
    assert "runCommand" in second and "❌" in second


def test_provider_failure_shows_unavailable_without_raising(qapp):
    def boom():
        raise RuntimeError("sensor gone")

    view = DashboardWindow(
        stats_provider=boom,
        status_provider=boom,
        task_provider=boom,
        history_provider=boom,
        refresh_ms=0,
    )
    try:
        view.refresh()  # Must not raise.
        assert "unavailable" in view.system_message.text().lower()
        assert "unavailable" in view.engine_message.text().lower()
        assert view.task_list.count() == 0
        assert view.history_list.count() == 0
    finally:
        view.close()
        view.deleteLater()
        qapp.processEvents()


def test_clear_history_asks_then_calls_callback_and_refreshes(qapp, monkeypatch):
    state = {"rows": _history(), "cleared": 0}

    def history_provider():
        return list(state["rows"])

    def clear():
        state["cleared"] += 1
        state["rows"] = []
        return 2

    view = DashboardWindow(
        history_provider=history_provider,
        clear_history_callback=clear,
        refresh_ms=0,
    )
    try:
        assert view.history_list.count() == 2

        monkeypatch.setattr(
            QMessageBox, "question",
            lambda *args, **kwargs: QMessageBox.StandardButton.No,
        )
        view.clear_history()
        assert state["cleared"] == 0
        assert view.history_list.count() == 2

        monkeypatch.setattr(
            QMessageBox, "question",
            lambda *args, **kwargs: QMessageBox.StandardButton.Yes,
        )
        view.clear_history()
        assert state["cleared"] == 1
        assert view.history_list.count() == 0
    finally:
        view.close()
        view.deleteLater()
        qapp.processEvents()


def test_timer_starts_only_when_interval_positive_and_stops_on_close(qapp):
    active = DashboardWindow(refresh_ms=250)
    try:
        assert active.timer.isActive()
        active.close()
        assert not active.timer.isActive()
    finally:
        active.deleteLater()
        qapp.processEvents()

    inactive = DashboardWindow(refresh_ms=0)
    try:
        assert not inactive.timer.isActive()
    finally:
        inactive.close()
        inactive.deleteLater()
        qapp.processEvents()
