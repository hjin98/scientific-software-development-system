"""The producing context of a submitted transformation (the integration design I3; gate-lift plan R41; F-S24c).

A ``TASK_RESULT`` that submits ``X`` fixes ``X``'s producing context: its write scope and its work key. Both are
derived, never read from the record (R41): an item obligation's contract, or its partition share, supplies the
scope, and its item's prose and fixed fields supply the key (§13.4), resolved at the stored envelope's issue
position. This module is the one owner of that derivation, for Admission (``REF_PRODUCING_CONTEXT``, a second
context for one transformation) and for derivation (a judgment's ``W`` and same-work changes, an item's retained
subjects, the briefing's earlier reviews of an item). Admission adds only the pending request's binding, which
it authenticates by digest before anything is stored (``admission.checks.producing_context``)."""

from __future__ import annotations

import json
from collections.abc import Mapping
from typing import Any

from ssds.ledger.read import submits

Context = tuple[str, tuple[str, ...] | None, Any]


def _issue_position(state: Any, record: Mapping[str, Any], pending: bytes | None) -> int | None:
    """The stored envelope's ``issued_at_position`` (R17), before the record's own position. ``pending`` is the
    canonical envelope object of a not-yet-admitted request whose binding digest the caller has matched; step 3
    still authenticates it before anything is admitted or stored. This reads data, never authority."""

    digest = (record.get("binding") or {}).get("envelope")
    data = state.h.objects.get(digest) if isinstance(digest, str) else None
    fact = state.records.get(record.get("id"))
    if data is None and fact is None:
        data = pending
    try:
        position = json.loads(data)["envelope"]["issued_at_position"]
    except (TypeError, ValueError, KeyError):
        return None
    before = fact.position if fact is not None else state.n + 1
    if isinstance(position, int) and not isinstance(position, bool) and 0 <= position < before:
        return position
    return None


def _derived(item: Any) -> tuple[tuple[str, ...], Any]:
    return tuple(sorted(item.share[3] if item.share is not None else item.item.contract.write_scope)), item.key


def _authored_differs(authored: Mapping[str, Any], scope: tuple[str, ...], key: Any) -> bool:
    return ("item_key" in authored and authored["item_key"] != key) or \
        ("write_scope" in authored and tuple(sorted(authored["write_scope"] or ())) != scope)


def producing_context(state: Any, record: Mapping[str, Any], *, pending: bytes | None = None
                      ) -> tuple[Context | None, tuple[str, ...]]:
    """The submitted X's (write scope, work key), and authored-value refusal codes (R41; catalogue §7.1).

    An item obligation must be derived at the stored envelope's issue position. Its item/part supplies the scope;
    its item's prose and fixed fields supply the key (§13.4, ``ItemObligation.key`` / ``plans.work_key``). A system
    or underived binding keeps its authored context (R41 revision 40). Earlier admitted records use that same
    derivation even if their authored values would now be refused; admissions are never re-adjudicated.

    A re-attestation (R46) is bound to ``REVALIDATE``, a system contract, yet its context always resolves: through
    the ``REVALIDATE`` chain to ``X``'s item obligation, derived at its own envelope's issue position (R41 revision
    41, RRB2), so ``x3`` bound to ``REVALIDATE(x2)`` derives ``X``'s key. Its scope is the resolved contract's (the
    share's, where the item is partitioned), which may have narrowed; the engine compares its key only. With no issue
    position, or no item obligation derived there, it is refused ``REF_PRODUCING_CONTEXT`` (fails closed).

    An admitted record's context is a function of the ledger's prefix, so it is computed once per state.
    """

    if record.get("kind") != "TASK_RESULT":
        return None, ()
    target = record.get("target") or {}
    if not submits(target):  # a result naming another candidate's identity claims no producing context (64a0330)
        return None, ()
    rid = record.get("id")
    cache = state.__dict__.setdefault("_producing_contexts", {}) if pending is None else None
    if cache is not None and rid in cache and rid in state.records:
        return cache[rid]
    found = _producing_context(state, record, target["transformation"], pending)
    if cache is not None and rid in state.records:
        cache[rid] = found
    return found


def _producing_context(state: Any, record: Mapping[str, Any], x: str, pending: bytes | None
                       ) -> tuple[Context | None, tuple[str, ...]]:
    from .reattest import reattests
    from .workflow import Workflow

    authored = record.get("binding") or {}
    position = _issue_position(state, record, pending)
    found = reattests(state, record)
    if found is not None:
        if found[1] != x:
            return None, ()  # a content change, refused REF_TRANSFORMATION at step 2 (I3)
        item = Workflow.historical(state.h, position).items.of(found[2]) if position is not None else None
        if item is None or item.item.contract is None:
            return (x, None, None), ("REF_PRODUCING_CONTEXT",)
        scope, key = _derived(item)
        return (x, scope, key), (("REF_PRODUCING_CONTEXT",) if _authored_differs(authored, scope, key) else ())
    # SD-247: an underived binding without a scope is unbounded, not an empty item/part share.
    scope = tuple(sorted(authored["write_scope"])) if authored.get("write_scope") else None
    key = authored.get("item_key")
    if position is not None:
        there = Workflow.historical(state.h, position)
        # S2 authorship needs the item binding only. Enumerating the complete
        # S3 workflow would also evaluate unrelated A18 request completion.
        item = there.items.of(authored.get("obligation", ""))
        if item is not None and item.item.contract is not None:
            scope, key = _derived(item)
            if _authored_differs(authored, scope, key):
                return (x, scope, key), ("REF_PRODUCING_CONTEXT",)
    return (x, scope, key), ()


def derived_context(state: Any, record: Mapping[str, Any]) -> tuple[tuple[str, ...] | None, Any]:
    """An admitted submitting result's (write scope, work key). ``None`` means no scope was derived or supplied;
    ``()`` is a derived empty scope (SD-247). Non-submitting records give ``(None, None)`` (F-S24c: never the
    record's own ``binding.item_key`` or ``write_scope``)."""

    context, _ = producing_context(state, record)
    return (context[1], context[2]) if context is not None else (None, None)


def item_context(item: Any) -> tuple[tuple[str, ...], Any]:
    """An item or part obligation's own (write scope, work key): its partition share's scope, else its contract's.
    An item-level review's scope is the whole item's (gate-lift L9c-R3)."""

    return _derived(item)


__all__ = ["derived_context", "item_context", "producing_context"]
