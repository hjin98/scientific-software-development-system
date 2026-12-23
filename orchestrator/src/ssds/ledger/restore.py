"""The two moves of the ledger ref that are no append (Phase H HR13 to HR15; readings F47, SD-75); their only importer is
Admission, as for ``ledger.append``.

Both choose another chain of the same ledger over the replica's, so neither moves the ref from the new head's own parent.
Admission decides which one may happen, under the writer's lock; here is only the compare-and-swap, from the head that
decision was made on. Nothing is written before it that the ledger holds, so a crash before it leaves the replica as it
was, and one after it leaves the chosen side, with its recovery record where it needs one: no moment shows that side
without the record.
"""

from __future__ import annotations

import contextlib
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Any

from .append import Appended, build_entry, move_ref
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


__all__ = ["append_on_side", "restore_head"]
