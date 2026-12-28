"""The SSDS home as the Dispatcher uses it (Manual §26.3; the SD-59 threat boundary): its issue key and its journal.

The paths are the :class:`~ssds.ledger.qualification.Home` owner's: a ledger id that is a unit identity, every path
inside the resolved home, the home outside every repository, and no symbolic link anywhere in the operator tree,
checked before any effect (Review e6ac009 B7). Every later file effect walks from the home root one directory at a
time, each opened without following a link, so a link put in place after the check is refused rather than
followed. A file is used only when it is a regular file owned by this user and readable by no one else; the
journal is appended to only through a file with a single name, so no other file is ever written through, one whole
line at a time.
"""

from __future__ import annotations

import errno
import fcntl
import os
import secrets
import shutil
import stat
from collections.abc import Mapping
from pathlib import Path

from ssds.ledger import qualification as resources  # the home's resource limits (GR57, GR58)
from ssds.ledger.qualification import Home, HomeRefused, write_all


class DispatcherHome(Home):
    ISSUE_KEY = ("keys", "dispatcher")
    JOURNAL = "dispatcher-journal.jsonl"
    LEASES = "dispatcher-leases.jsonl"

    def issue_key_parts(self, ledger_id: str) -> tuple[str, ...]:
        self.check_ledger_id(ledger_id)
        return (*self.ISSUE_KEY, f"{ledger_id}.ed25519")

    def journal_parts(self, ledger_id: str) -> tuple[str, ...]:
        self.check_ledger_id(ledger_id)
        return ("state", ledger_id, self.JOURNAL)

    def runner_key_parts(self, ledger_id: str, runner_class: str) -> tuple[str, ...]:
        """A designated runner class's key (reading F114): one key, one class."""

        self.check_ledger_id(ledger_id)
        self.check_ledger_id(runner_class)  # a class name is a unit-like token too
        return ("keys", "runner", ledger_id, f"{runner_class}.ed25519")

    def artifact_parts(self, ledger_id: str, digest: str) -> tuple[str, ...]:
        """A native artifact a runner keeps, by its digest: a crashed run's surviving outputs (F114)."""

        self.check_ledger_id(ledger_id)
        if not (digest.startswith("sha256:") and len(digest) == 71 and all(c in "0123456789abcdef" for c in digest[7:])):
            raise HomeRefused(f"{digest!r} is not an artifact digest")
        return ("runs", ledger_id, "artifacts", digest[7:] + ".json")

    def lease_parts(self, ledger_id: str) -> tuple[str, ...]:
        self.check_ledger_id(ledger_id)
        return ("state", ledger_id, self.LEASES)

    def path(self, parts: tuple[str, ...]) -> Path:
        return self._file(*parts)

    def _check_paths(self, ledger_id: str) -> None:
        super()._check_paths(ledger_id)
        self.path(self.issue_key_parts(ledger_id)), self.path(self.journal_parts(ledger_id))
        self.path(self.lease_parts(ledger_id))

    # -- file effects, never through a link ---------------------------------------------------------------------

    def _directory(self, parts: tuple[str, ...], create: bool) -> int | None:
        """A descriptor of the directory ``parts`` under the home, or ``None`` when it is absent and not created."""

        if create:
            self.root.mkdir(parents=True, exist_ok=True, mode=0o700)  # the home is created on first write
        try:
            descriptor = os.open(self.root, os.O_RDONLY | os.O_DIRECTORY)  # the home itself may be reached by a link
        except FileNotFoundError:
            return None
        try:
            for part in parts:
                if create:
                    try:
                        os.mkdir(part, 0o700, dir_fd=descriptor)
                    except FileExistsError:
                        pass
                try:
                    inner = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=descriptor)
                except FileNotFoundError:
                    os.close(descriptor)
                    return None
                except OSError as exc:
                    raise HomeRefused(f"{part} under the SSDS home is not a directory of its own ({exc.strerror})"
                                      ) from None
                os.close(descriptor)
                descriptor = inner
        except BaseException:
            os.close(descriptor)
            raise
        return descriptor

    @staticmethod
    def _private(descriptor: int, name: str, single: bool) -> None:
        info = os.fstat(descriptor)
        if not stat.S_ISREG(info.st_mode) or info.st_uid != os.geteuid():
            raise HomeRefused(f"{name} is not a regular file of this user; the SSDS home holds only its own files")
        if stat.S_IMODE(info.st_mode) & 0o077:
            raise HomeRefused(f"{name} is readable by others ({oct(stat.S_IMODE(info.st_mode))})")
        if single and info.st_nlink != 1:
            raise HomeRefused(f"{name} has another name; the SSDS home writes through none")

    def _open(self, directory: int, name: str, flags: int) -> int:
        try:
            return os.open(name, flags | os.O_NOFOLLOW, 0o600, dir_fd=directory)
        except FileNotFoundError:
            raise
        except OSError as exc:
            raise HomeRefused(f"{name} under the SSDS home cannot be opened as its own file ({exc.strerror})") from None

    def read_private(self, parts: tuple[str, ...]) -> bytes | None:
        """The file's bytes, or ``None`` when it does not exist."""

        self.path(parts)
        directory = self._directory(parts[:-1], create=False)
        if directory is None:
            return None
        try:
            try:
                descriptor = self._open(directory, parts[-1], os.O_RDONLY | os.O_NONBLOCK)  # a FIFO never blocks
            except FileNotFoundError:
                return None
            try:
                self._private(descriptor, parts[-1], single=False)  # before any read, whatever it is
            except BaseException:
                os.close(descriptor)
                raise
            with os.fdopen(descriptor, "rb") as handle:
                return handle.read()
        finally:
            os.close(directory)

    def create_private(self, parts: tuple[str, ...], data: bytes, *, gated: bool = True) -> bool:
        """Create the file with ``data`` unless it exists, atomically: a fresh private file is written whole, then
        linked to the name, which fails if the name exists. Returns whether this call created it. A gated write
        (request workspaces, collection records, keys, artifacts) is refused before it starts when it would pass the
        disk cap or floor (Phase G GR58, TB1); a run's own completion writes pass ``gated=False``."""

        self.path(parts)
        if gated:
            resources.check_disk(self.root, len(data), f"writing {'/'.join(parts)}")
        directory = self._directory(parts[:-1], create=True)
        temporary = f".{parts[-1]}.{secrets.token_hex(8)}.tmp"
        try:
            descriptor = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600,
                                 dir_fd=directory)
            try:
                try:
                    write_all(descriptor, data)
                    os.fsync(descriptor)
                finally:
                    os.close(descriptor)
                try:
                    os.link(temporary, parts[-1], src_dir_fd=directory, dst_dir_fd=directory, follow_symlinks=False)
                    created = True
                except FileExistsError:
                    created = False
            finally:
                os.unlink(temporary, dir_fd=directory)
            os.fsync(directory)
            return created
        finally:
            os.close(directory)

    def create_private_directory(self, parts: tuple[str, ...], files: Mapping[str, bytes]) -> bool:
        """Create the directory with its private ``files``, unless one that holds a file exists, in one step: they are
        written whole into a fresh directory beside it, which then takes the name. Returns whether this call created it.
        Where one is there already nothing is written, and no room is asked for. A process killed before it has its name
        leaves only the directory beside it, which nothing reads."""

        self.path(parts)
        if (there := self._directory(parts, create=False)) is not None:
            try:
                if os.listdir(there):
                    return False
            finally:
                os.close(there)
        resources.check_disk(self.root, sum(map(len, files.values())), f"writing {'/'.join(parts)}")
        above, beside = parts[:-1], f".{parts[-1]}.{secrets.token_hex(8)}.tmp"
        try:
            for name, data in files.items():
                self.create_private((*above, beside, name), data)
            directory = self._directory(above, create=False)
            try:
                os.rename(beside, parts[-1], src_dir_fd=directory, dst_dir_fd=directory)
                os.fsync(directory)
            finally:
                os.close(directory)
            return True
        except OSError as exc:
            if exc.errno not in (errno.EEXIST, errno.ENOTEMPTY):
                raise
            return False
        finally:
            shutil.rmtree(self.path((*above, beside)), ignore_errors=True)

    def append_line(self, parts: tuple[str, ...], line: bytes, *, gated: bool = True) -> None:
        """Append one newline-terminated line to the file, created private if absent, durable on return.

        An unterminated last line is a write a crash cut short, never acknowledged: it is dropped first, so no new
        line is glued onto it (re-check a71cca2 N2). Appends hold an exclusive lock on the file. A gated append is
        refused before it starts when it would pass the disk cap or floor (Phase G GR58, SB1); ``observed-ref.jsonl``
        and a run's own completion lines pass ``gated=False``.
        """

        if len(line) < 2 or not line.endswith(b"\n") or b"\n" in line[:-1]:
            raise ValueError("a journal line is one non-empty newline-terminated line")
        self.path(parts)
        if gated:
            resources.check_disk(self.root, len(line), f"appending to {'/'.join(parts)}")
        directory = self._directory(parts[:-1], create=True)
        try:
            descriptor = self._open(directory, parts[-1], os.O_RDWR | os.O_CREAT)
            try:
                self._private(descriptor, parts[-1], single=True)
                fcntl.flock(descriptor, fcntl.LOCK_EX)
                size = os.fstat(descriptor).st_size
                if size and os.pread(descriptor, 1, size - 1) != b"\n":
                    size = _after_last_newline(descriptor, size)
                    os.ftruncate(descriptor, size)
                os.lseek(descriptor, size, os.SEEK_SET)
                write_all(descriptor, line)
                os.fsync(descriptor)
            finally:
                os.close(descriptor)
            os.fsync(directory)  # a first creation's name is durable too
        finally:
            os.close(directory)


def _after_last_newline(descriptor: int, size: int) -> int:
    """The offset just after the file's last newline, or 0."""

    end = size
    while end > 0:
        begin = max(0, end - 65536)
        at = os.pread(descriptor, end - begin, begin).rfind(b"\n")
        if at >= 0:
            return begin + at + 1
        end = begin
    return 0


__all__ = ["DispatcherHome"]
