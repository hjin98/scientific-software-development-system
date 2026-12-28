"""Re-attestation of a pending candidate (the integration design I3; gate-lift plan §4.6, L4e; readings R41, R44, R46).

A pending candidate ``X``'s result ``x`` that is no longer current in ``D_n[X]`` derives ``REVALIDATE(x)``, held by
the implementer (catalogue §12.3, R44). Its answer is a **re-attestation** ``x2``: an admitted ``TASK_RESULT`` bound
to that ``REVALIDATE`` obligation, submitting exactly ``X`` (the same ``B``, ``C`` and ``A``, so the same ``id(X)``).
``x2`` joins ``X``'s enactment (§5.2) and becomes ``X``'s **current result** (R46); ``x`` is then no longer depended
on, so ``REVALIDATE(x)`` ends (§10.2). If ``x2`` later goes stale, ``REVALIDATE(x2)`` follows by the same rule.

Obligation identities are deterministic (``obligation_id``), so the chain ``x, x2, x3, ...`` is read from the ledger
alone: ``x_{i+1}`` is the first admitted result bound to ``REVALIDATE(x_i)``'s identity that submits ``X``. The
``REVALIDATE`` obligation carries the item obligation it serves as its ``for`` parameter, so every link names it.
This module is the one owner of that chain, for derivation (current result, conformance's contract, the item's ends)
and for Admission (``REF_PRODUCING_CONTEXT``'s re-attestation case, a content-changing re-attestation's
``REF_TRANSFORMATION``)."""

from __future__ import annotations

from typing import Any

from ssds.ledger.read import submits

from .obligations import obligation_id


def revalidate_id(record_id: str, item_obligation: str) -> str:
    """``REVALIDATE(x)``'s identity for result ``x`` of the item obligation ``item_obligation``."""

    return obligation_id("REVALIDATE", {"record": record_id}, {"for": item_obligation})


def _submitting_results(state: Any) -> dict[str, tuple[str, str]]:
    """``id(X)`` -> ``(x, item obligation)``: the result that first submitted ``X`` and the obligation it is bound to."""

    out: dict[str, tuple[str, str]] = {}
    for rid in state.of_kind("TASK_RESULT"):
        record = state.record(rid)
        target = record["target"]
        bound = (record.get("binding") or {}).get("obligation")
        if submits(target) and isinstance(bound, str) and target["transformation"] not in out:
            out[target["transformation"]] = (rid, bound)
    return out


def _blocked_at(state: Any, link: str, position: int) -> bool:
    """Whether a blocking challenge of ``link`` was open in the admitted state just before ``position``, where a
    re-attestation of it was admitted: S1's own ``open`` there (withdrawn, adjudicated and suspended dismissals read as
    S1 reads them; the repairs' re-check U1-U2). Such an answer, issued before the challenge, does not become the
    current result, so the unresolved cause is kept across the chain (the design I3, N3; V3); it is one of
    ``other_answers``, so its outcome still routes and it spends the budget (U3)."""

    from .workflow import Workflow

    blocking = [c for c in state.targeting.get(link, []) if state.record(c)["kind"] == "CHALLENGE"
                and (state.record(c).get("fields") or {}).get("blocking") and state.position_of(c) < position]
    if not blocking:
        return False
    there = Workflow.historical(state.h, position - 1).s
    return any(c in there.records and there.open(c) for c in blocking)


def chains(state: Any) -> dict[str, list[str]]:
    """``id(X)`` -> ``[x, x2, ...]``: each pending-or-not candidate's result and its re-attestations, in order. The
    result that first submitted ``X`` is bound to an item obligation; each re-attestation to ``REVALIDATE`` of the
    link before it. Computed once per state."""

    cache = state.__dict__.setdefault("_reattestation_chains", None)
    if cache is not None:
        return cache
    roots = _submitting_results(state)
    by_obligation: dict[str, list[str]] = {}
    for rid in state.of_kind("TASK_RESULT"):
        bound = (state.record(rid).get("binding") or {}).get("obligation")
        if isinstance(bound, str):
            by_obligation.setdefault(bound, []).append(rid)
    out: dict[str, list[str]] = {}
    for x, (first, item_obligation) in roots.items():
        chain = [first]
        while True:
            following = [r for r in by_obligation.get(revalidate_id(chain[-1], item_obligation), [])
                         if state.record(r)["target"].get("transformation") == x and submits(state.record(r)["target"])
                         and not _blocked_at(state, chain[-1], state.position_of(r))]
            if not following:
                break
            chain.append(min(following, key=state.position_of))
        out[x] = chain
    state.__dict__["_reattestation_chains"] = out
    return out


def current_result(state: Any, transformation: str) -> str | None:
    """``X``'s current result (R46): the latest admitted re-attestation, else the result that submitted ``X``."""

    chain = chains(state).get(transformation)
    return chain[-1] if chain else None


def item_obligation_of(state: Any, transformation: str) -> str | None:
    found = _submitting_results(state).get(transformation)
    return found[1] if found else None


def revalidations(state: Any) -> dict[str, tuple[str, str, str]]:
    """Every ``REVALIDATE`` identity a link of a chain could be answered under: ``id`` -> ``(x_i, id(X), item
    obligation)``. Admission reads it to recognize a re-attestation and to refuse one that changes content."""

    out: dict[str, tuple[str, str, str]] = {}
    roots = _submitting_results(state)
    for x, chain in chains(state).items():
        item_obligation = roots[x][1]
        for link in chain:
            out[revalidate_id(link, item_obligation)] = (link, x, item_obligation)
    return out


def reattests(state: Any, record: Any) -> tuple[str, str, str] | None:
    """For a ``TASK_RESULT`` bound to some link's ``REVALIDATE``: ``(x_i, id(X), item obligation)``, whatever it
    submits, so a content change can be refused; ``None`` for any other record."""

    if not isinstance(record, dict) or record.get("kind") != "TASK_RESULT":
        return None
    binding = record.get("binding")
    bound = binding.get("obligation") if isinstance(binding, dict) else None
    return revalidations(state).get(bound) if isinstance(bound, str) else None


def other_answers(state: Any, revalidate: str) -> list[str]:
    """The admitted results bound to ``revalidate`` that did not become the chain's successor, in admission order: a
    records-only answer, or one admitted under an open blocking challenge (``_blocked_at``), which restores nothing. Each spends the ``REVALIDATE`` task's budget (the design
    I3's budget rule; Astra's whole-L4 check W2)."""

    successors = {r for chain in chains(state).values() for r in chain}
    out = [rid for rid in state.of_kind("TASK_RESULT")
           if (state.record(rid).get("binding") or {}).get("obligation") == revalidate and rid not in successors]
    return sorted(out, key=state.position_of)


def spending_answers(state: Any, revalidate: str) -> list[str]:
    """The ``other_answers`` that spend the ``REVALIDATE`` task's budget: all but a ``COMPLETE`` re-attestation held by
    an open blocking challenge (``_blocked_at``), which did what its brief asks and restores nothing only because the
    challenge's adjudication decides ``x`` (I3, W4; the same-family check R1). A held non-``COMPLETE`` one still routes
    (U3), and a records-only answer still spends (W2)."""

    return [rid for rid in other_answers(state, revalidate)
            if not (state.record(rid)["outcome"] == "COMPLETE" and is_reattestation(state, state.record(rid)))]


def is_reattestation(state: Any, record: Any) -> bool:
    """R46: a result bound to ``REVALIDATE`` of a link of ``X``'s chain, submitting exactly ``X``."""

    found = reattests(state, record)
    target = record.get("target") if isinstance(record, dict) else None
    return found is not None and isinstance(target, dict) and submits(target) and target["transformation"] == found[1]


__all__ = ["chains", "current_result", "is_reattestation", "item_obligation_of", "other_answers", "reattests",
           "revalidate_id", "spending_answers",
           "revalidations"]
