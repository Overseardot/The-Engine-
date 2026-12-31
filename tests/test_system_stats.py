"""Behaviour tests for the read-only system statistics snapshot."""

from __future__ import annotations

import subprocess
from datetime import datetime

import pytest

from jarvis.utils import system_stats


pytestmark = [pytest.mark.unit]


class _Memory:
    def __init__(self, total, available, used, percent):
        self.total = total
        self.available = available
        self.used = used
        self.percent = percent


class _Disk:
    def __init__(self, total, used, free, percent=50.0):
        self.total = total
        self.used = used
        self.free = free
        self.percent = percent


class _Partition:
    def __init__(self, mountpoint):
        self.mountpoint = mountpoint


class _FakePsutil:
    def __init__(self):
        self.cpu_calls = []

    def cpu_count(self, logical=True):
        return 16 if logical else 8

    def cpu_percent(self, interval=None, percpu=False):
        self.cpu_calls.append((interval, percpu))
        if percpu:
            return [10.0, 20.0, 30.0, 40.0]
        return 25.0

    def virtual_memory(self):
        return _Memory(
            total=17_179_869_184,
            available=8_589_934_592,
            used=8_589_934_592,
            percent=50.0,
        )

    def swap_memory(self):
        return _Memory(total=2_147_483_648, available=1_073_741_824,
                       used=1_073_741_824, percent=50.0)

    def disk_partitions(self, all=False):
        return [_Partition("C:\\"), _Partition("D:\\"), _Partition("E:\\")]

    def disk_usage(self, path):
        if path == "D:\\":
            raise OSError("No medium in drive")
        if path == "C:\\":
            return _Disk(512_000_000_000, 256_000_000_000, 256_000_000_000)
        return _Disk(2_000_000_000_000, 500_000_000_000, 1_500_000_000_000)


@pytest.fixture
def fake_psutil(monkeypatch):
    fake = _FakePsutil()
    monkeypatch.setattr(system_stats, "psutil", fake)
    # Keep GPU detection deterministic and off by default in mapping tests.
    monkeypatch.setattr(system_stats, "_query_nvidia_smi", lambda: None)
    monkeypatch.setattr(system_stats._vram, "detect_total_vram_mb", lambda: None)
    return fake


def test_snapshot_maps_cpu_memory_swap_and_disks(fake_psutil):
    snap = system_stats.collect_system_stats()

    assert set(snap) == {
        "collected_at", "cpu", "memory", "swap", "disks", "gpu",
    }
    # Timestamp is a real UTC ISO instant.
    datetime.fromisoformat(snap["collected_at"].replace("Z", "+00:00"))

    assert snap["cpu"]["percent"] == 25.0
    assert snap["cpu"]["count_logical"] == 16
    assert snap["cpu"]["count_physical"] == 8
    assert snap["cpu"]["per_cpu"] == [10.0, 20.0, 30.0, 40.0]

    assert snap["memory"]["total_bytes"] == 17_179_869_184
    assert snap["memory"]["available_bytes"] == 8_589_934_592
    assert snap["memory"]["used_bytes"] == 8_589_934_592
    assert snap["memory"]["percent"] == 50.0

    assert snap["swap"]["total_bytes"] == 2_147_483_648
    assert snap["swap"]["used_bytes"] == 1_073_741_824
    assert 0.0 <= snap["swap"]["percent"] <= 100.0

    # The inaccessible D: partition is skipped, C: and E: survive.
    mounts = [disk["path"] for disk in snap["disks"]]
    assert mounts == ["C:\\", "E:\\"]
    c_drive = snap["disks"][0]
    assert c_drive["total_bytes"] == 512_000_000_000
    assert c_drive["free_bytes"] == 256_000_000_000
    assert c_drive["used_bytes"] == 256_000_000_000
    assert c_drive["percent"] == 50.0

    assert snap["gpu"] is None


def test_percentages_are_clamped_to_valid_range(monkeypatch):
    class _Wild(_FakePsutil):
        def cpu_percent(self, interval=None, percpu=False):
            return 142.7 if not percpu else [-5.0, 250.0]

        def virtual_memory(self):
            return _Memory(100, -5, 105, 999.0)

    monkeypatch.setattr(system_stats, "psutil", _Wild())
    monkeypatch.setattr(system_stats, "_query_nvidia_smi", lambda: None)
    monkeypatch.setattr(system_stats._vram, "detect_total_vram_mb", lambda: None)

    snap = system_stats.collect_system_stats()
    assert snap["cpu"]["percent"] == 100.0
    assert snap["cpu"]["per_cpu"] == [0.0, 100.0]
    assert snap["memory"]["percent"] == 100.0


def test_nvidia_smi_csv_is_parsed(monkeypatch):
    completed = subprocess.CompletedProcess(
        args=["nvidia-smi"],
        returncode=0,
        stdout="NVIDIA GeForce RTX 4090, 24564, 4096\n",
    )
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: completed)

    gpu = system_stats._gpu_stats()

    assert gpu == {
        "name": "NVIDIA GeForce RTX 4090",
        "total_mb": 24564,
        "used_mb": 4096,
        "source": "nvidia-smi",
    }


def test_nvidia_smi_failure_falls_back_to_vram_detection(monkeypatch):
    def _missing(*args, **kwargs):
        raise FileNotFoundError("nvidia-smi")

    monkeypatch.setattr(subprocess, "run", _missing)
    monkeypatch.setattr(
        system_stats._vram, "detect_total_vram_mb", lambda: 8192
    )

    gpu = system_stats._gpu_stats()

    assert gpu == {
        "name": None,
        "total_mb": 8192,
        "used_mb": None,
        "source": "system",
    }


def test_gpu_is_none_when_no_detection_succeeds(monkeypatch):
    def _missing(*args, **kwargs):
        raise OSError("unavailable")

    monkeypatch.setattr(subprocess, "run", _missing)
    monkeypatch.setattr(
        system_stats._vram, "detect_total_vram_mb", lambda: None
    )

    assert system_stats._gpu_stats() is None


@pytest.mark.parametrize(
    "value,expected",
    [
        (0, "0 B"),
        (512, "512 B"),
        (1023, "1023 B"),
        (1024, "1.0 KB"),
        (1536, "1.5 KB"),
        (1024 ** 2, "1.0 MB"),
        (1024 ** 3, "1.0 GB"),
        (1024 ** 4, "1.0 TB"),
    ],
)
def test_format_bytes(value, expected):
    assert system_stats.format_bytes(value) == expected


def test_format_bytes_handles_negative_and_none():
    assert system_stats.format_bytes(None) == "N/A"
    assert system_stats.format_bytes(-1) == "N/A"
