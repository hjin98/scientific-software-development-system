"""L8i's prospective proof at the frame that will actually integrate (Manual §§7.6, 19.4)."""

from dataclasses import dataclass

from ssds.content import TreeView
from ssds.ledger.read import MODE_INHERITANCE_SYSTEMS

from .frames import Frame, frame_state
from .state import F, T, triple_key
from .support import Support


@dataclass(frozen=True)
class Enactment:
    frame: str
    subject: str
    scope_id: str
    rev: str
    source: str | None
    source_scope_id: str | None
    source_rev: str | None
    parent_acceptances: tuple[str, ...]
    acceptance: str | None
    legacy_release: str | None
    waiting_for: tuple[str, ...]


def enactment_preflight(head: Support, frame: Frame) -> tuple[Enactment, ...]:
    """Each tenure start's proof or missing components, at the held head and the same final Y."""

    state = head.s
    if state.h.ruleset(state.n)["system"] not in MODE_INHERITANCE_SYSTEMS:
        return ()
    framed = frame_state(state.h, state.n, frame.x.id, state, transformation=frame.x)
    if framed is None or not frame.structural.tenure_starts:
        return ()
    after = Support(framed)
    from .unit_cutover import destinations

    return tuple((_cutover_proof if subject in frame.cutovers or subject in destinations(frame) else _proof)(head, after, frame, subject)
                 for subject in sorted(frame.structural.tenure_starts))


def _cutover_proof(head: Support, after: Support, frame: Frame, subject: str) -> Enactment:
    """Cutover §7.6 proof, including enlarged native destinations, without promotion-only premises."""

    triple = after.s.subject_triple(subject)
    witness = next((rid for rid in head.prospective_witnesses(after.s, subject)
                    if after.qualified(head.s.record(rid), after.s.view.structure.domain(subject))), None)
    return Enactment(frame.x.id, *triple, subject, head.s.view.scope_id(subject), head.s.cur(subject),
                     (), witness, None, () if witness is not None else ("prospective acceptance",))


def _proof(head: Support, after: Support, frame: Frame, subject: str) -> Enactment:
    from .legacy_release import applicable

    source = frame.structural.source_subject(subject)
    source_scope = head.s.view.scope_id(source) if source is not None else None
    source_rev = head.s.cur(source) if source is not None else None
    triple = after.s.subject_triple(subject)
    parent = ()
    acceptance = release = None
    if source is None:
        waiting = ("source",)
    elif not _preserves_source(head, after, frame, source, subject):
        waiting = ("source scope",)
    elif any(
        s.status1(key) != "CLEAR"
        for s, key in (
            (head.s, triple_key(*head.s.subject_triple(source))),
            (after.s, triple_key(*after.s.subject_triple(source))),
            (after.s, triple_key(*triple)),
        )
    ):
        waiting = ("blocking challenge or revocation",)
    else:
        mode = head.s.mode(source)
        parent = tuple(rid for rid in head.acceptances(source) if head.current(rid) != F and after.current(rid) != F)
        missing = []
        for rid in head.prospective_witnesses(after.s, subject):
            record = head.s.record(rid)
            if not after.qualified(record, after.s.view.structure.domain(subject)):
                continue
            basis = record["basis"]
            gaps = []
            if mode in ("NATIVE", "LEGACY"):
                if not any(e["mode"] == "record" and e["target"]["record"] in parent for e in basis):
                    gaps.append("parent acceptance")
                if not _judges_source(after, basis, subject, source):
                    gaps.append("source scope")
            releases = set()
            if mode == "LEGACY":
                releases = {
                    e["target"]["record"] for e in basis
                    if e["mode"] == "identity" and applicable(head, e["target"]["record"], subject, source, frame)
                }
                if len(releases) != 1:
                    gaps.append("legacy release")
            if not gaps:
                waiting = ()
                acceptance = rid
                release = next(iter(releases), None)
                break
            missing.append(tuple(gaps))
        else:
            if missing:
                waiting = min(missing, key=len)
            else:
                waiting = ("prospective acceptance",)
                if mode == "LEGACY":
                    waiting += ("legacy release identity in the prospective acceptance",)
    return Enactment(frame.x.id, *triple, source, source_scope, source_rev, parent, acceptance, release, waiting)


def _preserves_source(head: Support, after: Support, frame: Frame, source: str, subject: str) -> bool:
    view = after.s.view
    if view.structure.subj(source) != source or head.s.view.scope_id(source) != view.scope_id(source):
        return False
    held = TreeView(view.tree, frame.head_view.structure, view.manifest_path)
    return held.regions.get(source) == view.regions.get(source) and view.region_contains(source, subject)


def _judges_source(after: Support, basis: list[dict], subject: str, source: str) -> bool:
    view = after.s.view
    content = {e["target"]["unit"]: e["target"]["rev"] for e in basis if e["mode"] == "content"}
    if content.get(source) == view.rev(source):
        return True
    judged = {unit for unit, rev in content.items() if unit in view.structure.units and rev == view.rev(unit)}
    judged.add(subject)
    bounds = []
    for entry in basis:
        if entry["mode"] == "record":
            rid = entry["target"]["record"]
            if after.current(rid) == T and after.a.bounds_on(rid, view, after.base, after.values.__getitem__):
                bounds.append(after.s.record(rid)["target"])

    def complete(scope: frozenset[str], relation_class: str) -> bool:
        return any(frozenset(target["scope"]) == scope and relation_class in target["classes"] for target in bounds)

    closure, unbounded = after.s.s0.closure((subject,), frozenset({"DEF", "WARRANT", "GOVERNING"}), complete)
    return not unbounded and closure <= judged
