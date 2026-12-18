"""Resource limits (Phase G GR57-GR58; SD-343, SD-344): the memory ceiling and the in-process budget.

The ceiling is by default 50% of installed RAM, or the lowest memory limit on the process's cgroup path when that is
lower. The blob store's budget is half the ceiling by default. Reads are never refused and authority data is never
evicted: the budget bounds only caches whose entries can be read again.
"""

from __future__ import annotations

import os
from pathlib import Path

#: The default ceiling: this fraction of installed RAM (SD-343).
DEFAULT_CEILING_FRACTION = 0.5


class ResourceExhausted(BaseException):
    """A resource limit stops the command. It derives from ``BaseException``, so no handler that turns a failure into
    a value or a refusal (``except Exception``, ``AppendFailed``) can catch it (GR57)."""


def installed_memory() -> int | None:
    """Installed RAM in bytes (``sysconf`` pages times page size), or ``None`` where the platform cannot say."""

    try:
        pages, size = os.sysconf("SC_PHYS_PAGES"), os.sysconf("SC_PAGE_SIZE")
    except (AttributeError, ValueError, OSError):
        return None
    if pages <= 0 or size <= 0:
        return None
    return pages * size


def _read_limit(path: Path) -> int | None:
    try:
        text = path.read_text(encoding="ascii").strip()
    except (OSError, UnicodeDecodeError):
        return None
    if not text.isdigit():
        return None  # "max" means no limit
    return int(text)


def cgroup_limit(proc: Path = Path("/proc"), cgroup_root: Path = Path("/sys/fs/cgroup")) -> int | None:
    """The lowest memory limit on this process's cgroup path, or ``None`` when there is none or no files to read.

    cgroup v2: ``memory.max`` of the process's own cgroup and each ancestor below the root. cgroup v1: the memory
    controller's ``memory.limit_in_bytes`` along the same path."""

    try:
        lines = (proc / "self" / "cgroup").read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError):
        return None
    limits: list[int] = []
    for line in lines:
        parts = line.split(":", 2)
        if len(parts) != 3:
            continue
        _, controllers, relative = parts
        relative = relative.strip().lstrip("/")
        if controllers == "":  # cgroup v2's unified hierarchy
            base, name = cgroup_root, "memory.max"
        elif "memory" in controllers.split(","):
            base, name = cgroup_root / "memory", "memory.limit_in_bytes"
            if not base.is_dir():
                base = cgroup_root / controllers
        else:
            continue
        here = base
        segments = [s for s in relative.split("/") if s]
        for segment in [None, *segments]:
            if segment is not None:
                here = here / segment
            limit = _read_limit(here / name)
            if limit is not None:
                limits.append(limit)
    return min(limits) if limits else None


def memory_ceiling(fraction: float = DEFAULT_CEILING_FRACTION, absolute: int | None = None,
                   proc: Path = Path("/proc"), cgroup_root: Path = Path("/sys/fs/cgroup")) -> int | None:
    """The ceiling in bytes: ``absolute`` when given, else ``fraction`` of installed RAM, lowered to the cgroup
    limit when one is lower. ``None`` when neither installed RAM nor a cgroup limit is known."""

    if absolute is not None:
        base = absolute
    else:
        installed = installed_memory()
        base = int(installed * fraction) if installed is not None else None
    limit = cgroup_limit(proc, cgroup_root)
    if base is None:
        return limit
    return min(base, limit) if limit is not None else base


def blob_budget() -> int:
    """The blob store's budget in bytes: half the ceiling by default; 1 GB when the ceiling is unknown."""

    ceiling = memory_ceiling()
    return ceiling // 2 if ceiling is not None else 1 << 30
