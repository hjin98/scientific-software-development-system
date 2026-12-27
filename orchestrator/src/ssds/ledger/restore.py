"""The two moves of the ledger ref that are no append (Phase H HR13 to HR15; readings F47, SD-75), and the replacement of a
repository that is lost or damaged (HR31); their only importer is Admission, as for ``ledger.append``.

Both choose another chain of the same ledger over the replica's, so neither moves the ref from the new head's own parent.
Admission decides which one may happen, under the writer's lock; here is only the compare-and-swap, from the head that
decision was made on. Nothing is written before it that the ledger holds, so a crash before it leaves the replica as it
was, and one after it leaves the chosen side, with its recovery record where it needs one: no moment shows that side
without the record. The other chain is read through :func:`source_view`.

A damaged repository is not repaired: :func:`rebuild` makes a new one beside it, ``<id>.git.new``, and
:func:`replace_repository` puts that in its place once Admission has judged it. Where a crash leaves the names,
:func:`settle_replacement` goes on from there. ``<id>.git.lost-<n>`` is never read or removed.
"""

from __future__ import annotations

import contextlib
import os
import shutil
import tempfile
from collections.abc import Callable, Iterator, Mapping, Sequence
from pathlib import Path
from typing import Any

from .append import AppendFailed, Appended, _git, build_entry, create_ledger_repository, import_commits, move_ref
from .read import ChainRejected, ledger_ref, read_chain
from .signatures import HostKey

Moving = Callable[[], contextlib.AbstractContextManager[Any]]


def restore_head(repo: Path, ledger_id: str, head: str, replaced: str, *,
                 moving: Moving = contextlib.nullcontext) -> None:
    """Move the ledger ref from ``replaced`` to ``head``, an entry commit whose history the repository holds. Nothing is
    appended."""

    move_ref(repo, ledger_id, head, replaced, moving=moving)


def append_on_side(repo: Path, entry: Mapping[str, Any], key: HostKey, chosen: str, replaced: str,
                   objects: Mapping[str, bytes] | None = None, *, moving: Moving = contextlib.nullcontext) -> Appended:
    """Append the recovery record ``entry`` after ``chosen``, the other side's last entry commit, and move the ledger ref
    from ``replaced``, the replica's head, to it. ``replaced`` is the entry commit's second parent: the abandoned side
    stays reachable from the ledger's only ref (§23.8, "abandoned entries later surface"), and what a crash interrupts
    here can be judged again on it (HR11). Chain readers follow first parents only."""

    if chosen == replaced:
        raise ValueError("a record on the replica's own side is an append")
    appended = build_entry(repo, entry, key, [chosen, replaced], objects)
    move_ref(repo, entry["ledger_id"], appended.commit, replaced, moving=moving)
    return appended


@contextlib.contextmanager
def source_view(source: Path, ledger_id: str) -> Iterator[Path]:
    """An empty private repository that borrows the objects of the repository at ``source``, with its ledger ref where
    that one has one. Everything of a named source is read and imported through it, so no Git process that reads an
    object runs under the source's own configuration, which could name a program to run (HR7; its promisor remotes, its
    ``upload-pack``)."""

    found = _git(source, ["rev-parse", "--path-format=absolute", "--git-path", "objects"]).stdout.rstrip(b"\n")
    ref = _git(source, ["rev-parse", "--verify", "--quiet", ledger_ref(ledger_id)], check=False).stdout.decode().strip()
    if not found:
        raise ChainRejected("the source's object store cannot be named")
    with borrowing(Path(os.fsdecode(found))) as view:
        if ref:
            _git(view, ["update-ref", ledger_ref(ledger_id), ref])
        yield view


@contextlib.contextmanager
def borrowing(store: Path) -> Iterator[Path]:
    """An empty private repository that borrows the objects of ``store``, an object folder. What is read through it does
    not depend on the rest of the repository that ``store`` lies in, which may be damaged (HR31)."""

    if b"\n" in os.fsencode(store):
        raise ChainRejected("the source's object store cannot be named")
    with tempfile.TemporaryDirectory(prefix="ssds-source-") as folder:
        view = create_ledger_repository(Path(folder) / "view.git")
        (view / "objects" / "info").mkdir(exist_ok=True)
        (view / "objects" / "info" / "alternates").write_bytes(os.fsencode(store) + b"\n")
        yield view


# -- a repository that is lost or damaged (Phase H HR31) ----------------------------------------------------------------


def _beside(repo: Path, name: str) -> Path:
    return repo.with_name(f"{repo.name}.{name}")


def _remove(path: Path) -> None:
    if path.is_symlink() or path.is_file():
        path.unlink()
    elif path.exists():
        shutil.rmtree(path)


def _sync(folder: Path) -> None:
    descriptor = os.open(folder, os.O_RDONLY)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def rebuild(repo: Path, view: Path, ledger_id: str, head: str, *, home: Path, locks: Sequence[int],
            entry: Mapping[str, Any] | None = None, key: HostKey | None = None,
            objects: Mapping[str, bytes] | None = None) -> tuple[Path, Appended | None]:
    """A new repository beside ``repo``: everything that ``head`` leads to in ``view``, after it the recovery record
    ``entry`` where there is one, the ledger ref at its end, and all of it read back. What an earlier request left there is
    removed. The import takes its disk gate, and its Git process holds ``locks``."""

    new = _beside(repo, "new")
    _remove(new)
    create_ledger_repository(new)
    import_commits(new, view, [head], home=home, locks=locks)
    appended = None if entry is None else build_entry(new, entry, key, [head], objects)
    move_ref(new, ledger_id, head if appended is None else appended.commit, None)
    last = read_chain(new, ledger_id).entries[-1]
    if last.commit != head if appended is None else (last.commit, last.digest) != (appended.commit, appended.digest):
        raise AppendFailed(f"{new} does not read back as it was written")
    return new, appended


def discard_rebuilt(repo: Path) -> None:
    """Remove what :func:`rebuild` made, for a request that is refused."""

    with contextlib.suppress(OSError):
        _remove(_beside(repo, "new"))


def replace_repository(repo: Path) -> Path | None:
    """Put the rebuilt repository in the place of ``repo``, whose folder, where there is one, is kept and returned under
    another name. A reader finds the old folder, no chain, or the whole new one."""

    new, ready, lost, n = _beside(repo, "new"), _beside(repo, "ready"), None, 1
    os.rename(new, ready)
    _sync(repo.parent)
    if os.path.lexists(repo):
        while os.path.lexists(lost := _beside(repo, f"lost-{n}")):
            n += 1
        os.rename(repo, lost)
        _sync(repo.parent)
    os.rename(ready, repo)
    _sync(repo.parent)
    return lost


def replacing(repo: Path) -> bool:
    """Whether a replacement stands where a crash left it."""

    return os.path.lexists(_beside(repo, "ready"))


def settle_replacement(repo: Path) -> None:
    """Under the writer's lock: finish the replacement that a crash interrupted, or undo it. With ``repo`` still there
    nothing had changed. Without it everything had been judged, and the last rename is made."""

    if not replacing(repo):
        return
    ready = _beside(repo, "ready")
    if ready.is_symlink() or not ready.is_dir():
        raise AppendFailed(f"{ready} is no folder that a replacement of the ledger's repository left")
    if os.path.lexists(repo):
        shutil.rmtree(ready)
    else:
        os.rename(ready, repo)
    _sync(repo.parent)


__all__ = ["append_on_side", "borrowing", "discard_rebuilt", "rebuild", "replace_repository", "replacing", "restore_head",
           "settle_replacement", "source_view"]
