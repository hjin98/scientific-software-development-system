"""Reconstruction status of authority-bearing subjects (Manual §19.3, L8j)."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Callable, Iterator, Mapping
from dataclasses import dataclass
from typing import Any

from ssds.content import SYSTEM_UNITS, TreeView

from .history import History, RecordFact
from .outcomes import adverse, passing
from .state import RECONSTRUCTION_STATUSES, F, T, State, policy_at
from .support import Support

_AUTHORITY_DOMAINS = frozenset({"D1", "D2", "D3", "D4"})
_EQUIVALENCE_CLASSES = frozenset({"EDITORIAL", "REPRESENTATION", "MIGRATION"})
_STATUS_ORDER = RECONSTRUCTION_STATUSES
_RevisionVector = tuple[tuple[str, str, str], ...]  # unit, declared scope, revision


@dataclass(frozen=True)
class ReconstructionStatus:
    status: str
    counting: tuple[str, ...] = ()
    candidates: tuple[str, ...] = ()


def _subject_scope(view: TreeView, subject: str) -> str | None:
    structure = view.structure
    if subject in SYSTEM_UNITS or structure.subj(subject) != subject \
            or structure.domain(subject) not in _AUTHORITY_DOMAINS:
        return None
    return view.scope_id(subject)


def _scope_interval(history: History, subject: str, scope: str, end: int) -> Iterator[tuple[int, TreeView]]:
    """Admitted views in the uninterrupted effective scope, newest first."""

    for position in range(end, -1, -1):
        view = history.view(position)
        if _subject_scope(view, subject) != scope:
            break
        yield position, view


def reconstruction_reference_code(state: State, target: Mapping[str, Any], base_position: int, *,
                                  issue_position: int | None = None) -> str | None:
    """Check the exact triple at each authenticated lower bound and through the held prefix."""

    subject, scope, revision = target["subject"], target["scope_id"], target["rev"]
    positions = (base_position,) if issue_position is None else (base_position, issue_position)
    if any(type(position) is not int or not 0 <= position <= state.n for position in positions):
        return "REF_BASE"
    for position in positions:
        if not any(view.rev(subject) == revision
                   for _, view in _scope_interval(state.h, subject, scope, position)):
            return "REF_TARGET"
    lower_bound = min(positions)
    if not any(position == lower_bound
               for position, _ in _scope_interval(state.h, subject, scope, state.n)):
        return "REF_BASE"
    return None


def _is_status(fact: RecordFact) -> bool:
    record = fact.record
    return fact.entry_kind == "ADMISSION" and record["frame"] == "ADMITTED" \
        and record["kind"] == "RECONSTRUCTION_PROPOSAL" and record["outcome"] == "PROPOSED" \
        and record["fields"].get("status") in _STATUS_ORDER


def _superseded(state: State, rid: str) -> bool:
    record = state.record(rid)
    return any(_is_status(state.records[replacement])
               and state.record(replacement)["target"] == record["target"]
               and state.record(replacement)["actor"] == record["actor"]
               for replacement in state.supersessions.get(rid, ()))


def _resolved(view: TreeView, unit: str) -> bool:
    return view.regions.get(unit) is not None and all(term is not None for term in view.term_resolutions[unit])


def _vector(view: TreeView, subject: str) -> _RevisionVector | None:
    members = [unit for unit in view.structure.units if view.structure.subj(unit) == subject]
    if not all(_resolved(view, unit) for unit in members):
        return None
    return tuple((unit, view.scope_id(unit), view.rev(unit)) for unit in members)


def _equivalence_paths(support: Support, current: _RevisionVector,
                       hop: Callable[[str], bool]) -> dict[str, dict[str, set[str]]]:
    """Per-unit undirected walks over the equivalences ``hop`` admits: §19.3's status reads current ones (S2 decides
    when an admitted judgment acts, including framed judgments); A21's term (3) reads ``base > F`` (S0/S1)."""

    state = support.s
    scopes = {unit: scope for unit, scope, _ in current}
    edges: list[tuple[str, str, str]] = []
    endpoints: dict[tuple[str, str], set[str]] = {}
    resolved: set[tuple[str, str]] = set()
    for rid in state.of_kind("EQUIVALENCE"):
        fact = state.records[rid]
        record = fact.record
        target = record["target"]
        unit = target["unit"]
        if unit not in scopes or fact.entry_kind != "ADMISSION" or not passing(record) \
                or target["class"] not in _EQUIVALENCE_CLASSES \
                or not hop(rid):
            continue
        first, last = target["from"], target["to"]
        edges.append((unit, first, last))
        endpoints[unit, first] = set()
        endpoints[unit, last] = set()

    paths: dict[str, dict[str, set[str]]] = {}
    if not endpoints:
        return paths
    units = {unit for unit, _ in endpoints}
    previous = None
    for position in range(state.n + 1):
        view = state.h.view(position)
        if view is previous:
            continue
        for unit in units & view.structure.units.keys():
            endpoint = (unit, view.rev(unit))
            if endpoint in endpoints:
                endpoints[endpoint].add(view.scope_id(unit))
                if _resolved(view, unit):
                    resolved.add(endpoint)
        previous = view

    for unit, first, last in edges:
        both = ((unit, first), (unit, last))
        if all(endpoint in resolved and endpoints[endpoint] == {scopes[unit]} for endpoint in both):
            neighbors = paths.setdefault(unit, defaultdict(set))
            neighbors[first].add(last)
            neighbors[last].add(first)
    return paths


def _connected(neighbors: Mapping[str, set[str]], start: str, end: str) -> bool:
    pending, visited = [start], {start}
    while pending:
        for revision in neighbors.get(pending.pop(), ()):
            if revision == end:
                return True
            if revision not in visited:
                visited.add(revision)
                pending.append(revision)
    return False


def _same_meaning(source: _RevisionVector, current: _RevisionVector,
                  paths: Mapping[str, Mapping[str, set[str]]]) -> bool:
    return len(source) == len(current) and all(
        (old_unit, old_scope) == (unit, scope) and (old_revision == revision
                                                  or _connected(paths.get(unit, {}), old_revision, revision))
        for (old_unit, old_scope, old_revision), (unit, scope, revision) in zip(source, current)
    )


def _applicable(support: Support, subject: str, hop: Callable[[str], bool],
                cont: bool) -> Iterator[tuple[str, bool]]:
    """The standing status records of ``subject`` that meet §19.3's applicability conditions, in ledger order, each
    with whether it counts. A record names the current scope, within the uninterrupted interval in which the subject
    has had it; its revision occurs there before its admission; across a change of revision, every unit's recorded
    revision reaches its current one through equivalences ``hop`` admits, with matching per-unit scope and hop
    endpoints. It stands unless superseded by its own author or ``REVOKED``; with ``cont``, it must also hold across
    every loss boundary. It counts when an authenticated human the policy qualifies for acceptance in the domain, or
    designates for its cutover, made it. The one owner of these conditions for §19.3's status and A21's term (3)."""

    state = support.s
    scope = _subject_scope(state.view, subject)
    proposals = [rid for rid in state.of_kind("RECONSTRUCTION_PROPOSAL")
                 if _is_status(state.records[rid]) and state.record(rid)["target"]["subject"] == subject]
    if scope is None or not proposals:
        return
    interval = list(_scope_interval(state.h, subject, scope, state.n))
    if not interval:
        return

    revision = state.view.rev(subject)
    policy = policy_at(state.h, state.n)
    domain = state.view.structure.domain(subject)
    acceptors = policy.get(domain, "acceptors", None) if policy is not None else ()
    cutover_holders = policy.get(domain, "cutover_holders") if policy is not None else ()
    paths = None
    current = None
    vectors: dict[TreeView, _RevisionVector | None] = {}
    first_seen: dict[str, dict[TreeView, int]] = {}
    # Reverse iteration retains the earliest occurrence of an identical view within this scope interval.
    for position, view in interval:
        first_seen.setdefault(view.rev(subject), {})[view] = position

    for rid in proposals:
        fact = state.records[rid]
        record = fact.record
        target = record["target"]
        if target["scope_id"] != scope or _superseded(state, rid) \
                or state.status1(rid) == "REVOKED" or (cont and not state.cont(rid)):
            continue
        sources = [view for view, position in first_seen.get(target["rev"], {}).items() if position < fact.position]
        if not sources:
            continue
        if target["rev"] != revision:
            if paths is None:
                current = _vector(state.view, subject)
                paths = _equivalence_paths(support, current, hop) if current is not None else {}
            if current is None:
                continue
            for view in sources:
                if view not in vectors:
                    vectors[view] = _vector(view, subject)
            possible_sources = {vectors[view] for view in sources}
            if not all(source is not None and _same_meaning(source, current, paths) for source in possible_sources):
                continue

        actor = record["actor"]
        yield rid, record["actor_class"] == "HUMAN" and (acceptors is None or actor in acceptors
                                                         or "class:HUMAN" in acceptors or actor in cutover_holders)


def reconstruction_status(support: Support, subject: str) -> ReconstructionStatus:
    """The minimum applicable standing proposal, with counting and candidate evidence."""

    counting, candidates = [], []
    status = "OPAQUE"
    for rid, counts in _applicable(support, subject, lambda q: support.current(q) == T, cont=True):
        if not counts:
            candidates.append(rid)
            continue
        proposed = support.s.record(rid)["fields"]["status"]
        status = min(status, proposed, key=_STATUS_ORDER.index) if counting else proposed
        counting.append(rid)

    return ReconstructionStatus(status, tuple(counting), tuple(candidates))


def ancestor_records(support: Support, subject: str) -> tuple[str, ...] | None:
    """A21's term (3) (catalogue §5.5): whether ``subject`` (``NATIVE`` or ``UNGOVERNED``, of neither kind ``EXTERNAL``
    nor ``UNCLASSIFIED``; the caller partitions) is a reconstructed ancestor, read from S0/S1 facts only. ``None``
    when it is not; otherwise the counting status records read in (a) and (b), in ledger order.

    The minimum is the domain's ``reconstruction_minimum``, else §0.6's default; none, no ancestor. Outside D1-D4
    there is no applicable record (``_subject_scope``), so no ancestor (A-10). Evaluated cheapest first:
    - (d) no adverse ``ACCEPTANCE`` and no gate ``REJECT`` on the exact current triple stands (``stands⁻``);
    - (a) some counting record on the exact current triple, at least the minimum, holds across every loss boundary;
    - (b) every counting record bridged to the current triple through ``base > F`` hops, ``cont`` or not, is at least
      the minimum;
    - (c) no ``ACCEPTANCE`` of ``subject`` on any triple meets ``ACC``'s tenure term while adverse, or passing and
      acting (SD-308).
    It never reads §19.3's derived status, ``Support.current``, ``valid`` or a value (§5.6)."""

    state = support.s
    minimum = state.policy.reconstruction_minimum(state.view.structure.domain(subject))
    if minimum is None:
        return None
    floor = _STATUS_ORDER.index(minimum)
    triple = state.subject_triple(subject)
    for rid in state.of_kind("ACCEPTANCE", "GATE_DECISION"):  # (d)
        record = state.record(rid)
        named = record["target"] if record["kind"] == "ACCEPTANCE" else record["target"].get("subject")
        if adverse(record) and _triple(named) == triple and support.j.stands_adverse(rid):
            return None
    read = [rid for rid, counts in _applicable(support, subject, lambda q: support.base(q) > F, cont=False)
            if counts]
    level = {rid: _STATUS_ORDER.index(state.record(rid)["fields"]["status"]) for rid in read}
    if not any(state.record(rid)["target"]["rev"] == triple[2] and state.cont(rid) and level[rid] >= floor
               for rid in read):  # (a); every yielded record names the current scope
        return None
    if any(level[rid] < floor for rid in read):  # (b)
        return None
    for rid in state.of_kind("ACCEPTANCE"):  # (c)
        record = state.record(rid)
        if record["target"].get("subject") != subject:
            continue
        if (adverse(record) or (passing(record) and state.acts(rid))) and support.counts_for_tenure(rid, subject):
            return None
    return tuple(read)


def _triple(target: Any) -> tuple[str, str, str] | None:
    if isinstance(target, dict) and {"subject", "scope_id", "rev"} <= set(target):
        return target["subject"], target["scope_id"], target["rev"]
    return None
