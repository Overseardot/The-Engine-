"""Read-only desktop dashboard for system, engine, task and tool activity.

The window is a presentation layer over callable data providers. The tray
wires the real providers from the selected configuration database; tests
inject deterministic fakes. See ``dashboard_window.spec.md``.
"""

from __future__ import annotations

from datetime import datetime
from typing import Callable, Optional

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import (
    QDialog,
    QFrame,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from desktop_app.themes import JARVIS_THEME_STYLESHEET
from jarvis.utils.system_stats import collect_system_stats, format_bytes

_REFRESH_MS = 5000
_HISTORY_LIMIT = 50

_TASK_GLYPHS = {
    "queued": "🟡",
    "running": "🔵",
    "completed": "✅",
    "failed": "❌",
    "cancelled": "⚪",
}

_HISTORY_GLYPHS = {True: "✅", False: "❌"}


def _format_clock(value: object) -> str:
    text = str(value or "")
    try:
        moment = datetime.fromisoformat(text.replace("Z", "+00:00"))
        return moment.strftime("%H:%M:%S")
    except ValueError:
        return text[11:19] if len(text) >= 19 else text


def _format_duration(duration_ms: object) -> str:
    try:
        milliseconds = float(duration_ms)
    except (TypeError, ValueError):
        return ""
    if milliseconds < 1000:
        return f"{int(milliseconds)} ms"
    return f"{milliseconds / 1000:.1f} s"


def _clear_layout(layout) -> None:
    while layout.count():
        item = layout.takeAt(0)
        widget = item.widget()
        if widget is not None:
            widget.deleteLater()
        child_layout = item.layout()
        if child_layout is not None:
            _clear_layout(child_layout)
            child_layout.deleteLater()


class DashboardWindow(QDialog):
    """Monitor host resources, engine state, tasks and recent tool calls."""

    def __init__(
        self,
        *,
        stats_provider: Optional[Callable[[], dict]] = None,
        status_provider: Optional[Callable[[], dict]] = None,
        task_provider: Optional[Callable[[], list]] = None,
        history_provider: Optional[Callable[[], list]] = None,
        clear_history_callback: Optional[Callable[[], int]] = None,
        parent: Optional[QWidget] = None,
        refresh_ms: int = _REFRESH_MS,
        history_limit: int = _HISTORY_LIMIT,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("📊 THE ENGINE Dashboard")
        self.setMinimumSize(880, 680)
        self.setStyleSheet(JARVIS_THEME_STYLESHEET)

        self._stats_provider = stats_provider or collect_system_stats
        self._status_provider = status_provider or (lambda: {})
        self._task_provider = task_provider or (lambda: [])
        self._history_provider = history_provider or (lambda: [])
        self._clear_history_callback = clear_history_callback
        self._history_limit = history_limit
        self.disk_bars: list[QProgressBar] = []

        self._build_ui()

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.refresh)
        if refresh_ms and refresh_ms > 0:
            self.timer.start(int(refresh_ms))

        self.refresh()

    # ------------------------------------------------------------------ UI

    def _build_ui(self) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(18, 18, 18, 14)
        outer.setSpacing(12)

        header = QHBoxLayout()
        titles = QVBoxLayout()
        title = QLabel("📊 Dashboard")
        title.setObjectName("title")
        subtitle = QLabel("Live system, engine, task and tool activity.")
        subtitle.setObjectName("subtitle")
        titles.addWidget(title)
        titles.addWidget(subtitle)
        header.addLayout(titles)
        header.addStretch()

        self.updated_label = QLabel("Not refreshed yet")
        self.updated_label.setObjectName("subtitle")
        header.addWidget(self.updated_label)

        self.refresh_button = QPushButton("🔄 Refresh")
        self.refresh_button.clicked.connect(self.refresh)
        header.addWidget(self.refresh_button)
        outer.addLayout(header)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        content = QWidget()
        self._content_layout = QVBoxLayout(content)
        self._content_layout.setSpacing(12)
        self._content_layout.addWidget(self._build_system_group())
        self._content_layout.addWidget(self._build_engine_group())
        self._content_layout.addWidget(self._build_tasks_group())
        self._content_layout.addWidget(self._build_history_group())
        self._content_layout.addStretch()
        scroll.setWidget(content)
        outer.addWidget(scroll, 1)

        footer = QHBoxLayout()
        self.clear_history_button = QPushButton("🧹 Clear Tool History")
        self.clear_history_button.setObjectName("danger")
        self.clear_history_button.clicked.connect(self.clear_history)
        if self._clear_history_callback is None:
            self.clear_history_button.setEnabled(False)
            self.clear_history_button.setToolTip("Tool history clearing is unavailable.")
        footer.addWidget(self.clear_history_button)
        footer.addStretch()
        close_button = QPushButton("Close")
        close_button.setObjectName("primary")
        close_button.clicked.connect(self.accept)
        footer.addWidget(close_button)
        outer.addLayout(footer)

    def _build_system_group(self) -> QGroupBox:
        group = QGroupBox("System")
        layout = QVBoxLayout(group)
        layout.setSpacing(8)

        self.system_message = QLabel("")
        self.system_message.setWordWrap(True)
        self.system_message.setStyleSheet("color: #f87171;")
        self.system_message.hide()
        layout.addWidget(self.system_message)

        self.system_body = QLabel("Collecting system statistics…")
        self.system_body.setWordWrap(True)
        self.system_body.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        layout.addWidget(self.system_body)

        self.cpu_bar = self._labelled_bar(layout, "CPU load")
        self.ram_bar = self._labelled_bar(layout, "Memory")
        self.swap_bar = self._labelled_bar(layout, "Swap")

        self.disks_layout = QVBoxLayout()
        self.disks_layout.setSpacing(6)
        layout.addLayout(self.disks_layout)
        return group

    def _build_engine_group(self) -> QGroupBox:
        group = QGroupBox("Engine and models")
        layout = QVBoxLayout(group)
        self.engine_message = QLabel("")
        self.engine_message.setWordWrap(True)
        self.engine_message.setStyleSheet("color: #f87171;")
        self.engine_message.hide()
        layout.addWidget(self.engine_message)

        self.engine_body = QLabel("Waiting for engine status…")
        self.engine_body.setWordWrap(True)
        self.engine_body.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        layout.addWidget(self.engine_body)
        return group

    def _build_tasks_group(self) -> QGroupBox:
        group = QGroupBox("Recent tasks")
        layout = QVBoxLayout(group)
        self.task_message = QLabel("")
        self.task_message.setStyleSheet("color: #f87171;")
        self.task_message.hide()
        layout.addWidget(self.task_message)

        self.task_list = QListWidget()
        self.task_list.setMinimumHeight(132)
        layout.addWidget(self.task_list)
        return group

    def _build_history_group(self) -> QGroupBox:
        group = QGroupBox("Tool history")
        layout = QVBoxLayout(group)
        self.history_message = QLabel("")
        self.history_message.setStyleSheet("color: #f87171;")
        self.history_message.hide()
        layout.addWidget(self.history_message)

        self.history_list = QListWidget()
        self.history_list.setMinimumHeight(170)
        layout.addWidget(self.history_list)
        return group

    def _labelled_bar(self, parent_layout: QVBoxLayout, label: str) -> QProgressBar:
        row = QHBoxLayout()
        caption = QLabel(label)
        caption.setMinimumWidth(90)
        bar = QProgressBar()
        bar.setRange(0, 100)
        bar.setValue(0)
        bar.setFormat("%p%")
        row.addWidget(caption)
        row.addWidget(bar, 1)
        parent_layout.addLayout(row)
        return bar

    # --------------------------------------------------------------- refresh

    def refresh(self) -> None:
        self._refresh_system()
        self._refresh_engine()
        self._refresh_tasks()
        self._refresh_history()
        self.updated_label.setText(
            "Updated " + datetime.now().strftime("%H:%M:%S")
        )

    def _refresh_system(self) -> None:
        try:
            stats = self._stats_provider() or {}
        except Exception:
            self.system_message.setText("⚠️ System statistics unavailable.")
            self.system_message.show()
            return
        self.system_message.hide()

        cpu = stats.get("cpu") or {}
        memory = stats.get("memory") or {}
        swap = stats.get("swap") or {}
        gpu = stats.get("gpu")
        disks = stats.get("disks") or []

        self.cpu_bar.setValue(int(round(float(cpu.get("percent", 0.0)))))
        self.ram_bar.setValue(int(round(float(memory.get("percent", 0.0)))))
        self.swap_bar.setValue(int(round(float(swap.get("percent", 0.0)))))

        lines = [
            f"{cpu.get('count_physical') or '?'} cores / "
            f"{cpu.get('count_logical') or '?'} threads",
            f"Memory {format_bytes(memory.get('used_bytes'))} / "
            f"{format_bytes(memory.get('total_bytes'))}",
            f"Swap {format_bytes(swap.get('used_bytes'))} / "
            f"{format_bytes(swap.get('total_bytes'))}",
        ]
        if gpu:
            gpu_line = f"GPU: {gpu.get('name') or 'Graphics adapter'}"
            if gpu.get("total_mb") is not None:
                used = gpu.get("used_mb")
                used_text = f"{used} MB / " if used is not None else ""
                gpu_line += f" ({used_text}{gpu.get('total_mb')} MB)"
            lines.append(gpu_line)
        else:
            lines.append("GPU: no local GPU memory data")
        for disk in disks:
            lines.append(
                f"Disk {disk.get('path')} "
                f"{format_bytes(disk.get('used_bytes'))} / "
                f"{format_bytes(disk.get('total_bytes'))}"
            )
        self.system_body.setText("\n".join(lines))
        self._render_disk_bars(disks)

    def _render_disk_bars(self, disks: list[dict]) -> None:
        _clear_layout(self.disks_layout)
        self.disk_bars = []
        for disk in disks:
            bar = self._labelled_bar(
                self.disks_layout, str(disk.get("path") or "Disk")
            )
            bar.setValue(int(round(float(disk.get("percent", 0.0)))))
            self.disk_bars.append(bar)

    def _refresh_engine(self) -> None:
        try:
            status = self._status_provider() or {}
        except Exception:
            self.engine_message.setText("⚠️ Engine status unavailable.")
            self.engine_message.show()
            return
        self.engine_message.hide()

        daemon = "Running" if status.get("daemon_running") else "Stopped"
        listening = "Yes" if status.get("listening") else "No"
        lines = [
            f"Provider: {status.get('provider') or 'N/A'}",
            f"Chat model: {status.get('chat_model') or 'N/A'}",
            f"Fast model: {status.get('fast_model') or 'N/A'}",
            f"Embedding model: {status.get('embedding_model') or 'N/A'}",
            f"MCP servers: {status.get('mcp_servers', 0)}",
            f"Daemon: {daemon}",
            f"Listening: {listening}",
        ]
        self.engine_body.setText("\n".join(lines))

    def _refresh_tasks(self) -> None:
        self.task_list.clear()
        try:
            tasks = self._task_provider() or []
        except Exception:
            self.task_message.setText("⚠️ Recent tasks unavailable.")
            self.task_message.show()
            return
        self.task_message.hide()

        for task in tasks[:20]:
            status = str(task.get("status") or "")
            glyph = _TASK_GLYPHS.get(status, "•")
            prompt = " ".join(str(task.get("prompt") or "").split())
            if len(prompt) > 160:
                prompt = prompt[:157] + "..."
            self.task_list.addItem(f"{glyph} {prompt}")

    def _refresh_history(self) -> None:
        self.history_list.clear()
        try:
            rows = self._history_provider() or []
        except Exception:
            self.history_message.setText("⚠️ Tool history unavailable.")
            self.history_message.show()
            return
        self.history_message.hide()

        for row in rows[: self._history_limit]:
            glyph = _HISTORY_GLYPHS.get(bool(row.get("success")), "•")
            clock = _format_clock(row.get("created_at"))
            duration = _format_duration(row.get("duration_ms"))
            tool = str(row.get("tool_name") or "tool")
            summary = " ".join(str(row.get("arguments_summary") or "").split())
            if len(summary) > 140:
                summary = summary[:137] + "..."
            duration_text = f"  {duration}" if duration else ""
            self.history_list.addItem(
                f"{clock}  {glyph} {tool}{duration_text}  {summary}".rstrip()
            )

    # -------------------------------------------------------------- actions

    def clear_history(self) -> None:
        if self._clear_history_callback is None:
            return
        reply = QMessageBox.question(
            self,
            "Clear tool history?",
            "Remove every recorded tool call from this device? This cannot be undone.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if reply != QMessageBox.StandardButton.Yes:
            return
        try:
            self._clear_history_callback()
        except Exception:
            # The panel refresh below re-reads the store and keeps the window usable.
            pass
        self.refresh()

    def closeEvent(self, event) -> None:  # noqa: N802 (Qt naming)
        self.timer.stop()
        super().closeEvent(event)
