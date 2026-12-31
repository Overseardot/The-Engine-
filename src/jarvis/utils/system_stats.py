"""Read-only host statistics snapshots for the desktop dashboard.

The snapshot is deliberately limited to hardware capacity and load figures.
It never reads process command lines, file names, window titles or user
content, and it performs no network access. See ``system_stats.spec.md``.
"""

from __future__ import annotations

import math
import subprocess
from datetime import datetime, timezone
from typing import Any, Optional

import psutil

from ..debug import debug_log
from . import vram as _vram


def format_bytes(value: Any) -> str:
    """Render a byte count with binary units, or ``N/A`` when unusable."""
    if value is None:
        return "N/A"
    try:
        amount = float(value)
    except (TypeError, ValueError):
        return "N/A"
    if not math.isfinite(amount) or amount < 0:
        return "N/A"
    if amount < 1024:
        return f"{int(amount)} B"
    for unit in ("KB", "MB", "GB", "TB"):
        amount /= 1024.0
        if amount < 1024 or unit == "TB":
            return f"{amount:.1f} {unit}"
    return f"{amount:.1f} TB"


def _clamp_percent(value: Any) -> float:
    """Coerce a sensor percentage to a rounded 0 to 100 float."""
    try:
        number = float(value)
    except (TypeError, ValueError):
        return 0.0
    if not math.isfinite(number):
        return 0.0
    return round(max(0.0, min(100.0, number)), 1)


def _query_nvidia_smi() -> Optional[dict]:
    """Return name/total/used MB from a local NVIDIA driver, else ``None``."""
    try:
        result = subprocess.run(
            [
                "nvidia-smi",
                "--query-gpu=name,memory.total,memory.used",
                "--format=csv,noheader,nounits",
            ],
            capture_output=True,
            text=True,
            timeout=8,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        debug_log(f"nvidia-smi stats unavailable: {exc}", "system")
        return None

    if result.returncode != 0:
        return None
    lines = [line.strip() for line in (result.stdout or "").splitlines() if line.strip()]
    if not lines:
        return None
    parts = [part.strip() for part in lines[0].split(",")]
    if len(parts) < 3:
        return None
    try:
        total_mb = int(float(parts[1]))
        used_mb = int(float(parts[2]))
    except ValueError:
        return None
    name = parts[0] or None
    return {
        "name": name,
        "total_mb": total_mb,
        "used_mb": used_mb,
        "source": "nvidia-smi",
    }


def _gpu_stats() -> Optional[dict]:
    """Best-effort GPU memory summary from local sources only."""
    nvidia = _query_nvidia_smi()
    if nvidia is not None:
        return nvidia
    try:
        total_mb = _vram.detect_total_vram_mb()
    except Exception as exc:  # Detection must never break the dashboard.
        debug_log(f"VRAM detection failed: {exc}", "system")
        total_mb = None
    if total_mb:
        return {
            "name": None,
            "total_mb": int(total_mb),
            "used_mb": None,
            "source": "system",
        }
    return None


def _disk_snapshots() -> list[dict]:
    disks: list[dict] = []
    try:
        partitions = psutil.disk_partitions(all=False)
    except Exception as exc:
        debug_log(f"disk partition enumeration failed: {exc}", "system")
        return disks

    for partition in partitions:
        mount = getattr(partition, "mountpoint", None)
        if not mount:
            continue
        try:
            usage = psutil.disk_usage(mount)
        except (OSError, PermissionError) as exc:
            # Empty optical drives and restricted mounts raise here.
            debug_log(f"skipping disk {mount!r}: {exc}", "system")
            continue
        total = int(getattr(usage, "total", 0) or 0)
        used = int(getattr(usage, "used", 0) or 0)
        free = int(getattr(usage, "free", max(0, total - used)) or 0)
        percent = round((used / total) * 100, 1) if total > 0 else 0.0
        disks.append({
            "path": mount,
            "total_bytes": total,
            "used_bytes": used,
            "free_bytes": free,
            "percent": _clamp_percent(percent),
        })
    return disks


def collect_system_stats(cpu_interval: float = 0.1) -> dict:
    """Collect one bounded host statistics snapshot.

    ``cpu_interval`` is the blocking sample window for aggregate CPU load.
    The per-CPU reading reuses the same sample and does not block again.
    """
    aggregate_cpu = _clamp_percent(psutil.cpu_percent(interval=cpu_interval))
    per_cpu = [_clamp_percent(value) for value in psutil.cpu_percent(percpu=True)]

    virtual = psutil.virtual_memory()
    swap = psutil.swap_memory()

    gpu: Optional[dict]
    try:
        gpu = _gpu_stats()
    except Exception as exc:  # Defensive: sensors are optional.
        debug_log(f"GPU stats failed: {exc}", "system")
        gpu = None

    return {
        "collected_at": datetime.now(timezone.utc)
        .isoformat(timespec="seconds")
        .replace("+00:00", "Z"),
        "cpu": {
            "percent": aggregate_cpu,
            "per_cpu": per_cpu,
            "count_logical": psutil.cpu_count(logical=True),
            "count_physical": psutil.cpu_count(logical=False),
        },
        "memory": {
            "total_bytes": int(virtual.total),
            "available_bytes": int(virtual.available),
            "used_bytes": int(virtual.used),
            "percent": _clamp_percent(getattr(virtual, "percent", 0.0)),
        },
        "swap": {
            "total_bytes": int(swap.total),
            "used_bytes": int(swap.used),
            "percent": _clamp_percent(getattr(swap, "percent", 0.0)),
        },
        "disks": _disk_snapshots(),
        "gpu": gpu,
    }
