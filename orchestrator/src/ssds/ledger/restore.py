"""The two moves of the ledger ref that are no append (Phase H HR13 to HR15; readings F47, SD-75); their only importer is
Admission, as for ``ledger.append``.

Both choose another chain of the same ledger over the replica's, so neither moves the ref from the new head's own parent.
Admission decides which one may happen, under the writer's lock; here is only the compare-and-swap, from the head that
decision was made on. Nothing is written before it that the ledger holds, so a crash before it leaves the replica as it
was, and one after it leaves the chosen side, with its recovery record where it needs one: no moment shows that side
without the record. The other chain is read through :func:`source_view`.
"""

from __future__ import annotations

import contextlib
import tempfile
from collections.abc import Callable, Iterator, Mapping
from pathlib import Path
from typing import Any

from .append import Appended, _git, build_entry, create_ledger_repository, move_ref
from .read import ChainRejected, ledger_ref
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
    if not found or b"\n" in found:
        raise ChainRejected("the source's object store cannot be named")
    with tempfile.TemporaryDirectory(prefix="ssds-source-") as folder:
        view = create_ledger_repository(Path(folder) / "view.git")
        (view / "objects" / "info").mkdir(exist_ok=True)
        (view / "objects" / "info" / "alternates").write_bytes(found + b"\n")
        if ref:
            _git(view, ["update-ref", ledger_ref(ledger_id), ref])
        yield view


__all__ = ["append_on_side", "restore_head", "source_view"]
