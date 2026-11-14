"""Legacy-release approval and use (L8i, SD-194 and SD-195).

The admitted lifecycle record approves a source tenure and scope. Its applicability reads the held history and
the actual effect tree, independently of the fold that computes governance modes.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from ssds.content import SYSTEM_UNITS, TreeView
from ssds.ledger.read import MODE_INHERITANCE_SYSTEMS, lifecycle_message, verify_sshsig

from .frames import Frame, frame_at, transformation_of
from .state import T, State, policy_at
from .support import Support
from .trust import trust_roots

UnitScope = tuple[str, str, tuple[tuple[tuple[str, str], ...], ...]]


@dataclass(frozen=True)
class Source:
    subject: str
    tenure: int
    protocol: str


@dataclass(frozen=True)
class _Approval:
    position: int
    source: Source
    units: tuple[str, ...]
    scope: tuple[UnitScope, ...]
    descendants: tuple[tuple[str, str | None], ...]


def _source(state: State, subject: str | None) -> Source | None:
    if subject is None or subject in SYSTEM_UNITS or state.view.structure.kind(subject) == "EXTERNAL":
        return None
    mode = state.h.mode(state.n, subject)
    if mode["mode"] != "LEGACY":
        return None
    tenure = state.tenure(subject)
    return Source(subject, tenure, mode["protocol"]) if tenure is not None else None


def _scope(view: TreeView, units: tuple[str, ...]) -> tuple[UnitScope, ...] | None:
    """Declarations and per-term path/mode membership, deliberately independent of byte coordinates."""

    if not units or isinstance(view.manifest, tuple):
        return None
    scope = []
    for uid in units:
        unit = view.structure.units.get(uid)
        if unit is None or uid.startswith("ssds.") or view.structure.kind(uid) == "EXTERNAL" \
                or not view.regions.get(uid) or not unit.scope or any(term.is_pin for term in unit.scope):
            return None
        terms = view.term_resolutions[uid]
        if any(not term for term in terms):
            return None
        paths = tuple(tuple(sorted({(span.path, view.tree[span.path].mode) for span in term}))
                      for term in terms if term is not None)
        scope.append((uid, view.scope_id(uid), paths))
    return tuple(scope)


def _routes(view: TreeView, units: tuple[str, ...], source: str) -> bool:
    return all(view.structure.subj(uid) == source and view.region_contains(source, uid)
               and {view.structure.subj(owner) for owner in view.region_owners(uid)} == {source} for uid in units)


def _descendant_routes(view: TreeView, units: tuple[str, ...]) -> tuple[tuple[str, str | None], ...]:
    structure = view.structure
    return tuple((uid, unit.part_of) for uid, unit in sorted(structure.units.items())
                 if any(structure.is_member_of(uid, released) for released in units))


def _binding(state: State, units: tuple[str, ...], position: int) -> _Approval | None:
    scope = _scope(state.view, units)
    source = _source(state, state.view.structure.subj(units[0])) if scope is not None else None
    if source is None or not _routes(state.view, units, source.subject):
        return None
    return _Approval(position, source, units, scope, _descendant_routes(state.view, units))


def _qualify(state: State, record: dict[str, Any]) -> tuple[_Approval | None, str | None]:
    if state.h.ruleset(state.n)["system"] not in MODE_INHERITANCE_SYSTEMS:
        return None, "LEGACY_RELEASE requires the activated fixture ruleset"
    if record["frame"] != "ADMITTED":
        return None, "a LEGACY_RELEASE has frame ADMITTED"
    approval = _binding(state, tuple(sorted(record["fields"]["scope"])), state.n + 1)
    if approval is None:
        return None, "the release names fully resolved ordinary units of one effective legacy source"
    policy = policy_at(state.h, state.n)
    owner = policy.legacy_owners.get(approval.source.protocol) if policy is not None else None
    if owner != record["actor"]:
        return None, "the approving human is not the designated owner for the exact legacy protocol"
    return approval, None


def release_problems(state: State, record: dict[str, Any]) -> list[str]:
    """Content checks for a schema-valid release, after the observing lifecycle signature gate."""

    _, problem = _qualify(state, record)
    return [problem] if problem is not None else []


def _approved(support: Support, rid: str) -> _Approval | None:
    state = support.s
    fact = state.records.get(rid)
    if state.h.ruleset(state.n)["system"] not in MODE_INHERITANCE_SYSTEMS or fact is None \
            or fact.record["kind"] != "LEGACY_RELEASE" or fact.position <= 0 \
            or fact.entry_kind != "LIFECYCLE" or fact.record["frame"] != "ADMITTED":
        return None
    position = fact.position
    history = state.h
    entries = history.chain.entries
    entry = entries[position]
    if entry.lifecycle != fact.record or entry.entry["obs"] is None or not state.settled(position) \
            or support.base(rid) != T:
        return None
    actor = fact.record["actor"]
    cutoff = trust_roots(entries[:state.n + 1]).compromised_humans.get(actor)
    if cutoff is not None and position >= cutoff:
        return None
    before = State(history, position - 1)
    approval, _ = _qualify(before, fact.record)
    if approval is None:
        return None
    public = trust_roots(entries[:position]).humans.get(actor)
    proof = (fact.record["provenance"] or {}).get("approval")
    if public is None or proof is None or proof["actor"] != actor \
            or not verify_sshsig(public, lifecycle_message(history.ledger_id, position, entry.entry["prev"],
                                                            fact.record), proof["signature"]):
        return None
    return approval


def _same_at(approval: _Approval, view: TreeView, source: str) -> bool:
    return (_scope(view, approval.units) == approval.scope and _routes(view, approval.units, source)
            and _descendant_routes(view, approval.units) == approval.descendants)


def _exact_subject_scope(approval: _Approval, subject: str, before: TreeView, after: TreeView) -> bool:
    if subject not in approval.units or any(
            uid != subject and not before.structure.is_member_of(uid, subject) for uid in approval.units):
        return False
    return _scope(before, approval.units) == _scope(after, approval.units) == approval.scope \
        and _descendant_routes(before, approval.units) == _descendant_routes(after, approval.units) == approval.descendants \
        and before.region_union(approval.units) == after.regions.get(subject)


def applicable(support: Support, rid: str, subject: str, source: str, frame: Frame) -> bool:
    """Whether this exact release can authorize promoting or restoring a current part on the final frame."""

    approval = _approved(support, rid)
    return approval is not None and _applies(support.s, approval, subject, source, frame)


def _applies(state: State, approval: _Approval, subject: str, source: str, frame: Frame, *,
             promotion: bool = True) -> bool:
    if source != approval.source.subject or (promotion and subject == source) or subject not in approval.units \
            or frame.h is not state.h or frame.n != state.n or frame.merged is None \
            or _source(state, source) != approval.source \
            or not all(_same_at(approval, state.h.view(position), source)
                       for position in range(approval.position, state.n + 1)):
        return False
    after = frame.structural.view
    before = TreeView(after.tree, state.view.structure, after.manifest_path)
    return _routes(before, approval.units, source) \
        and (not promotion or _routes(after, approval.units, subject)) \
        and _exact_subject_scope(approval, subject, before, after)


def _carried(state: State, rid: str, approval: _Approval, subject: str, before_view: TreeView,
             after_view: TreeView) -> bool:
    """Use of the original source's approval after the one accepted promotion that selected it."""

    promoted = _source(state, subject)
    if promoted is None or promoted.protocol != approval.source.protocol or promoted.tenure <= approval.position:
        return False
    history, position = state.h, promoted.tenure
    accepted = history.integrations.get(position)
    if accepted is None or accepted.transformation is None or _source(state, approval.source.subject) != approval.source:
        return False
    before = State(history, position - 1)
    admitted = State(history, position)
    original = admitted.enactment(accepted.transformation)
    transformation = transformation_of(admitted, accepted.transformation)
    if original is None or transformation is None:
        return False
    historical = frame_at(history, position - 1, transformation, original)
    if historical.merged != history.trees(accepted.admitted):
        return False
    if not _applies(before, approval, subject, approval.source.subject, historical):
        return False
    from .enactment import enactment_preflight  # the direct preflight calls applicable(), never carried().

    enactment = next((item for item in enactment_preflight(Support(before), historical)
                      if item.subject == subject), None)
    if enactment is None or enactment.acceptance is None or enactment.legacy_release != rid:
        return False
    if not all(_same_at(approval, history.view(later), subject) for later in range(position, state.n + 1)):
        return False
    return (_routes(before_view, approval.units, subject)
            and _exact_subject_scope(approval, subject, before_view, after_view))


def eligible_releases(support: Support, subject: str, source: str, frame: Frame, *,
                      carried: bool = False) -> tuple[tuple[str, Source], ...]:
    """Eligible admitted release IDs and approved source tenures in ledger order.

    For a pending promotion use the default. For reuse after promotion, use ``carried=True`` and name the current
    promoted subject as the source. The same lookup also includes direct approvals of that source and scope.
    """

    state = support.s

    def carried_on_frame(rid: str, approval: _Approval) -> bool:
        if not carried or subject != source or frame.h is not state.h or frame.n != state.n or frame.merged is None:
            return False
        after = frame.structural.view
        before = TreeView(after.tree, state.view.structure, after.manifest_path)
        return _carried(state, rid, approval, subject, before, after)

    return tuple((rid, approval.source) for rid in state.of_kind("LEGACY_RELEASE")
                 if (approval := _approved(support, rid)) is not None
                 and (_applies(state, approval, subject, source, frame, promotion=not carried)
                      or carried_on_frame(rid, approval)))


def move_release_applies(support, rid, move, frame) -> bool:
    approval = _approved(support, rid)
    if approval is None or approval.units != (move.unit,) or _source(support.s, move.source) != approval.source:
        return False
    state = support.s
    after = frame.structural.view
    before = TreeView(after.tree, state.view.structure, after.manifest_path)
    return (all(_same_at(approval, state.h.view(position), move.source)
                for position in range(approval.position, state.n + 1))
            and _same_at(approval, before, move.source) and _same_at(approval, after, move.destination)
            and _exact_subject_scope(approval, move.unit, before, after))


def subject_release_problems(support: Support, record: dict[str, Any]) -> list[str]:
    """A /3 whole-subject legacy departure consumes an exact prior approval named by identity."""

    state = support.s
    subject = record["fields"]["subject"]
    if state.mode(subject) != "LEGACY":
        return []
    selected = [item["target"]["record"] for item in record["basis"]
                if item["mode"] == "identity" and set(item["target"]) == {"record"}]
    if len(selected) != 1:
        return ["a whole-subject legacy exit names one LEGACY_RELEASE by record identity"]
    rid, = selected
    approval = _approved(support, rid)
    if approval is None:
        return ["a whole-subject legacy exit needs an admitted LEGACY_RELEASE"]
    direct = (_source(state, subject) == approval.source and
              all(_same_at(approval, state.h.view(position), subject)
                  for position in range(approval.position, state.n + 1)) and
              _exact_subject_scope(approval, subject, state.view, state.view))
    if direct or _carried(state, rid, approval, subject, state.view, state.view):
        return []
    return ["the LEGACY_RELEASE does not approve the held subject's exact legacy protocol, tenure and scope"]
