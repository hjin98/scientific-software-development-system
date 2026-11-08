"""The trial extension (Phase F reading F10): the derived state as if one more entry were admitted.

Admission judges a request through the owners derivation already has, so it never restates a rule for records
not yet admitted: it builds the entry it would append and asks for the state at ``n+1`` with that entry in
place. The trial is a new :class:`History` over the readable prefix plus that one entry, never a mutation of an
existing one, so every cache keyed on a history stays sound (reading F7) and the held head is untouched.

The trial entry is not signed, so it has no digest; it is given ``trial:`` and the hash of its content. Facts
keyed on an entry's digest therefore differ at the trial position from the state after admission: run identities
at an event with no enactment (``runs``), ``SPEC_REVIEW`` and ``JOINT_INVARIANT`` obligation identities
(``workflow``), item change facts (``items``) and query listings (``queries``). No decision of validation steps
3-6 reads them (reading F10); every other fact equals the state derived after admitting the same entry. Phase F
steps 4a-4b take records-only requests only: a trial of a request with candidates or adopted deltas needs
``Σ_{n+1}`` and the merged tree, which step 4c supplies.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from ssds.ledger.read import Chain, LedgerEntry

from .history import History, TreeSource, _digest
from .state import State
from .support import Support


def trial_chain(chain: Chain, entry: Mapping[str, Any], objects: Mapping[str, bytes] | None = None) -> Chain:
    """The readable prefix of ``chain`` with ``entry`` appended as its next position."""

    prefix = chain.entries[: chain.readable_through + 1]
    head = prefix[-1]
    if entry.get("position") != head.position + 1:
        raise ValueError(f"a trial entry takes position {head.position + 1}, not {entry.get('position')!r}")
    body = dict(entry)
    digest = "trial:" + _digest(body)
    item = LedgerEntry(head.position + 1, "trial", (head.commit,), body, b"", b"", digest, dict(objects or {}))
    return Chain(chain.ledger_id, (*prefix, item))


def trial(chain: Chain, trees: TreeSource, entry: Mapping[str, Any],
          objects: Mapping[str, bytes] | None = None, frame: Any = None, ancestry: Any = None,
          parents: Any = None) -> Support:
    """``D_{n+1}`` with ``entry`` admitted at ``n+1``: the state Admission reads a request's records in. With the
    ``frame`` of the request's own transformation, the state after it (reading F27): the entry adopts the frame's
    structure and, for an integration (a frame with an enactment), integrates ``X`` at ``C_n``, the commit
    ``icommit(X, B_n)`` admits (the integration design I5, I8; gate-lift plan §4.9, R107), even when ``X`` is empty:
    so the committed entry equals the trial entry (Phase F 6c). Until ``C_n`` is written, ``trees`` is overlaid by
    the spec's tree for it. A frame whose spec does not exist (a non-SHA-1 merge, a merged path map that is no Git
    tree) has no ``C_n`` and no trial: that raises."""

    if frame is not None:
        admission = dict(entry["admission"], adopted_deltas=frame.entry_deltas())
        if frame.enactment is not None:  # an integration; a records-only adoption has none and keeps the tree
            from .icommit import icommit_spec

            head = frame.h.head(frame.n)
            spec = icommit_spec(frame.x, head, trees, frame.h.manifest_path, frame.h.ledger_id)
            if spec is None:
                raise ValueError(f"no integration commit of {frame.x.id} at {head}: the trial has no C_n (I5)")
            admission.update(admitted_commit=spec.commit, integrates=frame.x.id)
            if spec.tree is not None:
                merged, commit, source = spec.tree, spec.commit, trees
                trees = lambda c: merged if c == commit else source(c)  # noqa: E731
        entry = dict(entry, admission=admission)
    return Support(State(History(trial_chain(chain, entry, objects), trees, ancestry=ancestry, parents=parents)))


__all__ = ["trial", "trial_chain"]
