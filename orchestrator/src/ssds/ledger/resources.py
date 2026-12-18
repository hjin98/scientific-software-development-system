"""Resource limits (Phase G GR57-GR58; SD-343, SD-344): the memory ceiling, the in-process budget, the disk cap and
the free-space floor.

The ceiling is by default 50% of installed RAM, or the lowest memory limit on the process's cgroup path when that is
lower. The blob store's budget is half the ceiling by default. Above the ceiling, at a check, the blob store and the
memos are emptied and the check repeats; still above, the command stops with :class:`ResourceExhausted`. The disk
cap bounds the whole SSDS home (20 GB by default) and the floor keeps free space on its filesystem (10 GB): each
growth-capable operation takes one gate before it starts, and nothing inside it is gated. Reads are never refused,
and authority data is never evicted.

Settings come from the closed ``[resources]`` section of ``$SSDS_HOME/config.toml`` (``core.config.load_resources``,
through Core's public API), then the environment overrides ``SSDS_MEMORY_CEILING``, ``SSDS_DISK_CAP`` and
``SSDS_DISK_FLOOR``. This module loads them itself, so every gate sees them, including scripts that never pass through
the composition root.

It lies in the ledger component, the SSDS home's owner (``qualification.Home``), whose public ``qualification``
module re-exports it, since Manual §26.1 admits no module outside the components (fitness F0). The content
component's blob store and memos are emptied through hooks the composition root registers (:func:`on_pressure`),
since the ledger may not import content.
"""

from __future__ import annotations

import contextlib
import os
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

#: The defaults (SD-343, SD-344).
DEFAULT_CEILING_FRACTION = 0.5
DEFAULT_DISK_CAP = 20 << 30
DEFAULT_DISK_FLOOR = 10 << 30
#: Added to an append's estimate for its completion writes (GR58).
APPEND_MARGIN = 64 << 10
#: Added per stored object: a loose object's block rounding (the build check's N4).
OBJECT_MARGIN = 4 << 10


class ResourceExhausted(BaseException):
    """A resource limit stops the command. It derives from ``BaseException``, so no handler that turns a failure into
    a value or a refusal (``except Exception``, ``AppendFailed``) can catch it (GR57)."""


# -- settings ---------------------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Settings:
    ceiling_fraction: float | None
    ceiling_bytes: int | None
    blob_budget: int | None
    disk_cap: int
    disk_floor: int


_SETTINGS: dict[Path, Settings] = {}


def _home() -> Path:
    from ssds.core.api.v1 import ssds_home

    return ssds_home()


def _ceiling_value(value: object) -> tuple[float | None, int | None]:
    from ssds.core.api.v1 import parse_size

    if isinstance(value, float):
        return value, None
    return None, parse_size(value)


def _environment_ceiling(text: str) -> tuple[float | None, int | None]:
    """``SSDS_MEMORY_CEILING``: a fraction when it has a decimal point, else a byte count."""

    from ssds.core.api.v1 import parse_size

    if "." in text:
        fraction = float(text)
        if not 0.0 < fraction <= 1.0:
            raise ValueError("SSDS_MEMORY_CEILING as a fraction lies in (0, 1]")
        return fraction, None
    return None, parse_size(text)


def settings(home: Path | None = None) -> Settings:
    """The home's resource settings, loaded once per home in this process."""

    from ssds.core.api.v1 import load_resources, parse_size

    root = Path(home) if home is not None else _home()
    found = _SETTINGS.get(root)
    if found is not None:
        return found
    section = load_resources(root)
    fraction, absolute = (DEFAULT_CEILING_FRACTION, None) if section.memory_ceiling is None \
        else _ceiling_value(section.memory_ceiling)
    budget = parse_size(section.blob_budget) if section.blob_budget is not None else None
    cap = parse_size(section.disk_cap) if section.disk_cap is not None else DEFAULT_DISK_CAP
    floor = parse_size(section.disk_floor) if section.disk_floor is not None else DEFAULT_DISK_FLOOR
    if os.environ.get("SSDS_MEMORY_CEILING"):
        fraction, absolute = _environment_ceiling(os.environ["SSDS_MEMORY_CEILING"])
    if os.environ.get("SSDS_DISK_CAP"):
        cap = parse_size(os.environ["SSDS_DISK_CAP"])
    if os.environ.get("SSDS_DISK_FLOOR"):
        floor = parse_size(os.environ["SSDS_DISK_FLOOR"])
    found = _SETTINGS[root] = Settings(fraction, absolute, budget, cap, floor)
    return found


def reset() -> None:
    """Forget loaded settings and measured homes (tests; a new command in this process). The ceiling is computed
    at each check, so nothing else is cached."""

    _SETTINGS.clear()
    _GATES.clear()


# -- the memory ceiling -----------------------------------------------------------------------------------------------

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

    cgroup v2: ``memory.max`` of the process's own cgroup and each ancestor. cgroup v1: the memory controller's
    ``memory.limit_in_bytes`` along the same path."""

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
        if controllers == "":  # cgroup v2's unified hierarchy
            base, name = cgroup_root, "memory.max"
        elif "memory" in controllers.split(","):
            base, name = cgroup_root / "memory", "memory.limit_in_bytes"
            if not base.is_dir():
                base = cgroup_root / controllers
        else:
            continue
        here = base
        for segment in [None, *(s for s in relative.strip().split("/") if s)]:
            if segment is not None:
                here = here / segment
            limit = _read_limit(here / name)
            if limit is not None:
                limits.append(limit)
    return min(limits) if limits else None


def memory_ceiling(fraction: float | None = DEFAULT_CEILING_FRACTION, absolute: int | None = None,
                   proc: Path = Path("/proc"), cgroup_root: Path = Path("/sys/fs/cgroup")) -> int | None:
    """The ceiling in bytes: ``absolute`` when given, else ``fraction`` of installed RAM, lowered to the cgroup
    limit when one is lower. ``None`` when neither installed RAM nor a cgroup limit is known."""

    if absolute is not None:
        base: int | None = absolute
    else:
        installed = installed_memory()
        base = int(installed * (fraction if fraction is not None else DEFAULT_CEILING_FRACTION)) \
            if installed is not None else None
    limit = cgroup_limit(proc, cgroup_root)
    if base is None:
        return limit
    return min(base, limit) if limit is not None else base


def configured_ceiling(home: Path | None = None) -> int | None:
    found = settings(home)
    return memory_ceiling(found.ceiling_fraction, found.ceiling_bytes)


def blob_budget(home: Path | None = None) -> int:
    """The blob store's budget in bytes: configured, else half the ceiling; 1 GB when the ceiling is unknown."""

    configured = settings(home).blob_budget
    if configured is not None:
        return configured
    ceiling = configured_ceiling(home)
    return ceiling // 2 if ceiling is not None else 1 << 30


#: What emptying memory runs before the ceiling's recheck: the composition root registers the content store's
#: ``empty`` (the ledger may not import content).
PRESSURE: list = []
_SUPPRESSED = 0


def on_pressure(callback) -> None:
    if callback not in PRESSURE:
        PRESSURE.append(callback)


def children(proc: Path = Path("/proc")) -> list[str]:
    """This process's direct children (``/proc/self/task/*/children``): the persistent ``cat-file`` readers and any
    Git process running at the check. Counting all of them is the conservative reading of "its reader children"."""

    found: list[str] = []
    try:
        tasks = list((proc / "self" / "task").iterdir())
    except OSError:
        return found
    for task in tasks:
        try:
            found += (task / "children").read_text(encoding="ascii").split()
        except OSError:
            continue
    return found


def _anonymous(pid: int | str, proc: Path) -> int | None:
    """``RssAnon`` of ``pid`` in bytes: resident anonymous memory, which excludes mapped pack pages."""

    try:
        text = (proc / str(pid) / "status").read_text(encoding="ascii", errors="replace")
    except OSError:
        return None
    for line in text.splitlines():
        if line.startswith("RssAnon:"):
            fields = line.split()
            if len(fields) >= 2 and fields[1].isdigit():
                return int(fields[1]) * 1024
    return None


def resident(proc: Path = Path("/proc")) -> int | None:
    """Resident anonymous memory of this process and its reader children, or ``None`` without ``/proc``."""

    own = _anonymous("self", proc)
    if own is None:
        return None
    return own + sum(_anonymous(pid, proc) or 0 for pid in children(proc))


@contextlib.contextmanager
def suppressed() -> Iterator[None]:
    """No memory check fires inside: from the start of ``append_entry`` until ``commit()`` returns or raises, so a
    stop never strands a provisional entry between the append and its witness checkpoints (GR57, RN3)."""

    global _SUPPRESSED
    _SUPPRESSED += 1
    try:
        yield
    finally:
        _SUPPRESSED -= 1


def check_memory(home: Path | None = None, proc: Path = Path("/proc")) -> None:
    """The ceiling's check, run only before an append starts: at command start, at each tree read (and so at each
    position fold, which reads its tree through the composition), and just before Admission begins an append.
    Without ``/proc`` it is off. ``home`` is the SSDS home whose settings apply (by default ``$SSDS_HOME``)."""

    if _SUPPRESSED:
        return
    ceiling = configured_ceiling(home)
    if ceiling is None:
        return
    used = resident(proc)
    if used is None or used <= ceiling:
        return
    for callback in list(PRESSURE):
        callback()
    used = resident(proc)
    if used is not None and used > ceiling:
        raise ResourceExhausted(f"resident memory {used} bytes is above the ceiling of {ceiling} bytes")


# -- the disk cap and floor -------------------------------------------------------------------------------------------

def home_size(root: Path) -> int:
    """One walk of the home's ``lstat`` sizes."""

    total = 0
    for directory, names, files in os.walk(root, followlinks=False):
        for name in names + files:
            try:
                total += os.lstat(os.path.join(directory, name)).st_size
            except OSError:
                continue
    return total


def free_space(root: Path) -> int:
    path = Path(root)
    while not path.exists() and path != path.parent:
        path = path.parent
    info = os.statvfs(path)
    return info.f_bavail * info.f_frsize


class DiskGate:
    """One SSDS home's disk accounting for this command: measured by one walk at the first gate, then advanced by
    each gated write's estimate."""

    def __init__(self, root: Path) -> None:
        self.root = Path(root)
        self.size: int | None = None

    def _refuse(self, what: str, estimate: int, size: int, free: int) -> None:
        limits = settings(self.root)
        if size + estimate > limits.disk_cap:
            raise ResourceExhausted(f"{what} needs {estimate} bytes; the SSDS home holds {size} of its "
                                    f"{limits.disk_cap}-byte cap")
        if free - estimate < limits.disk_floor:
            raise ResourceExhausted(f"{what} needs {estimate} bytes; {free} are free, under the "
                                    f"{limits.disk_floor}-byte floor")

    def check(self, estimate: int, what: str) -> None:
        """Refuse before writing when ``estimate`` more bytes would pass the cap or the floor; else count them."""

        if self.size is None:
            self.size = home_size(self.root)
        self._refuse(what, estimate, self.size, free_space(self.root))
        self.size += estimate

    def forget(self) -> None:
        """A new command: the next gate walks the home again."""

        self.size = None

    def remeasure(self) -> int:
        self.size = home_size(self.root)
        return self.size

    def verify(self, what: str) -> None:
        """After a write whose estimate may undershoot (an import): measured again, an overrun stops here."""

        self._refuse(what, 0, self.remeasure(), free_space(self.root))


_GATES: dict[Path, DiskGate] = {}


def disk_gate(root: Path) -> DiskGate:
    key = Path(root)
    found = _GATES.get(key)
    if found is None:
        found = _GATES[key] = DiskGate(key)
    return found


def check_disk(root: Path, estimate: int, what: str) -> None:
    """``resources.check_disk(home, estimate)``: one gate before a growth-capable operation starts (GR58)."""

    disk_gate(root).check(estimate, what)
