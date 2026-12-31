# System statistics snapshot

`system_stats.collect_system_stats()` returns one read-only, JSON-serialisable
snapshot of the host machine for the desktop dashboard and future monitors.
It performs no network access, changes no system state and never raises for a
missing or inaccessible sensor: unavailable values become `None`, an empty
list or a clamped zero.

## Snapshot contract

The returned mapping always contains exactly these top-level keys:

- `collected_at`: UTC ISO-8601 instant with a trailing `Z`.
- `cpu`: `percent` (aggregate, 0 to 100, one decimal), `per_cpu` (one clamped
  percentage per logical CPU), `count_logical` and `count_physical` (the
  physical count may be `None` when the platform cannot report it).
- `memory`: `total_bytes`, `available_bytes`, `used_bytes` and clamped
  `percent`.
- `swap`: `total_bytes`, `used_bytes` and clamped `percent`.
- `disks`: one entry per accessible partition from
  `psutil.disk_partitions(all=False)`. Entries expose `path`, `total_bytes`,
  `used_bytes`, `free_bytes` and `percent`. A partition whose usage query
  raises `OSError` or `PermissionError` (for example an empty optical drive)
  is skipped rather than failing the snapshot.
- `gpu`: `None` when no GPU memory source is available, otherwise a mapping
  with `name` (may be `None`), `total_mb`, `used_mb` (may be `None`) and
  `source`.

All percentages are clamped to the inclusive range 0 to 100 and rounded to one
decimal place. Byte counts are integers.

## GPU sources

GPU data is best-effort and local only:

1. `nvidia-smi` CSV query supplies the GPU name, total memory and used memory
   with `source: "nvidia-smi"`.
2. When that query is unavailable or fails, `jarvis.utils.vram` detection
   supplies a total memory budget (DXGI on Windows, sysfs on Linux, unified
   memory on Apple Silicon) with `used_mb: None` and `source: "system"`.
3. When neither source yields a value, `gpu` is `None`.

The module imports `psutil`, which is already a runtime dependency. The
aggregate CPU sample blocks for a short interval (default 0.1 seconds); callers
that refresh on a UI timer should call this no more often than their refresh
interval and may pass a smaller interval.

## Formatting helper

`format_bytes(value)` renders byte counts for display using binary units
(`B`, `KB`, `MB`, `GB`, `TB`) with one decimal place above bytes. `None`,
negative values and non-numeric input render as `N/A`.

## Privacy

The snapshot contains hardware and capacity figures only. It never includes
file names, process command lines, window titles, user content or network
addresses.
