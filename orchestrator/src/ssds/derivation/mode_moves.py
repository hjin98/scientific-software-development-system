"""Geometry and retained approvals of the joint fixture's unit transitions."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from ssds.content import SYSTEM_UNITS, TreeView
from ssds.ledger.read import CUTOVER_RULESET, JOINT_FIXTURE_SYSTEMS, is_unit_cutover, is_unit_rollback, is_mode, lifecycle_message, verify_sshsig

from .modes import mode_key
from .state import T
from .trust import trust_roots

OPERATIVE_MODES = frozenset({"LEGACY", "UNGOVERNED"})
ORDINARY_MODES = OPERATIVE_MODES | {"NATIVE"}
_UNMOVED_KINDS = frozenset({"UNCLASSIFIED", "MANIFEST", "POLICY", "EXTERNAL"})


@dataclass(frozen=True)
class Move:
    unit: str
    source: str
    destination: str
    before: tuple
    after: tuple
    members: tuple[str, ...]


def cross_mode_moves(frame: Any, effect: TreeView) -> tuple[dict[str, Move], set[str]]:
    """Return legal roots and the crossing units they cover, independently of ledger approvals."""

    if frame.h.ruleset(frame.n)["system"] not in JOINT_FIXTURE_SYSTEMS or not frame.structure_delta \
            or frame.x.adopts or frame.enactment is None:
        return {}, set()
    held = TreeView(effect.tree, frame.head_view.structure, effect.manifest_path)
    old, new = held.structure, effect.structure
    common = old.units.keys() & new.units.keys()
    moves, covered = {}, set()
    for uid in sorted(common, key=lambda unit: (len(old.ancestors(unit)), unit)):
        if uid in covered or uid in SYSTEM_UNITS:
            continue
        if (old.units[uid].part_of not in new.units and old.units[uid].part_of is not None
                or new.units[uid].part_of not in old.units and new.units[uid].part_of is not None):
            continue  # an existing descendant cannot stand in for a replaced composite root
        source, destination = old.subj(uid), new.subj(uid)
        if not source or not destination or source == destination or destination == uid:
            continue
        before, after = mode_key(frame.h.mode(frame.n, source)), mode_key(frame.mode_spec(destination))
        native = (frame.h.ruleset(frame.n)["system"] == CUTOVER_RULESET
                  and before[0] in OPERATIVE_MODES and after[0] == "NATIVE"
                  and dict(frame.h.mode(frame.n, destination)) == dict(frame.mode_spec(destination)))
        # 7b-iii-R4/R5: a unit leaving NATIVE is a version rollback, only into an existing LEGACY(p) subject
        # (Manual §19.1); NATIVE to UNGOVERNED stays without a legal root and refuses structurally
        exits = (frame.h.ruleset(frame.n)["system"] == CUTOVER_RULESET
                 and before[0] == "NATIVE" and after[0] == "LEGACY"
                 and dict(frame.h.mode(frame.n, destination)) == dict(frame.mode_spec(destination)))
        if before == after or not (native or exits) and {before[0], after[0]} - OPERATIVE_MODES:
            continue
        if old.kind(uid) != new.kind(uid) or old.domain(uid) != new.domain(uid) or old.kind(uid) == "EXTERNAL":
            continue
        if destination not in old.units or old.subj(destination) != destination:
            continue
        if held.scope_id(destination) == effect.scope_id(destination):
            continue
        if source in new.units and new.subj(source) == source and held.scope_id(source) == effect.scope_id(source):
            continue
        if held.scope_id(uid) != effect.scope_id(uid) or not held.regions.get(uid) \
                or held.regions[uid] != effect.regions.get(uid):
            continue
        if not held.region_contains(source, uid) or not effect.region_contains(destination, uid):
            continue
        if {old.subj(owner) for owner in held.region_owners(uid)} != {source} \
                or {new.subj(owner) for owner in effect.region_owners(uid)} != {destination}:
            continue
        old_parts = {part for part in old.units if old.is_member_of(part, uid)}
        new_parts = {part for part in new.units if new.is_member_of(part, uid)}
        if old_parts != new_parts or any(
            old.units[part].part_of != new.units[part].part_of
            or old.subj(part) != source or new.subj(part) != destination
            or old.kind(part) != new.kind(part) or old.domain(part) != new.domain(part)
            or held.scope_id(part) != effect.scope_id(part) or held.regions.get(part) != effect.regions.get(part)
            for part in old_parts
        ):
            continue
        members = (uid, *sorted(old_parts))
        moves[uid] = Move(uid, source, destination, before, after, members)
        covered.update(members)
    return moves, covered


def unexplained_mode_paths(frame: Any, effect: TreeView, covered: set[str]) -> tuple[str, ...]:
    """Retained bytes crossing governed modes need a covered membership change."""

    if frame.h.ruleset(frame.n)["system"] not in JOINT_FIXTURE_SYSTEMS or not frame.structure_delta:
        return ()
    held = TreeView(effect.tree, frame.head_view.structure, effect.manifest_path)
    out = []
    for path in sorted(held.ownership.keys() & effect.ownership.keys() & frame.head_tree.keys()):
        for old in held.ownership[path]:
            source = held.structure.subj(old.owner)
            mode = mode_key(frame.h.mode(frame.n, source)) if source else ("UNCOVERED", None, None)
            for new in effect.ownership[path]:
                destination = effect.structure.subj(new.owner)
                overlap = max(old.start, new.start) < min(old.end, new.end)
                empty = old.start == old.end == new.start == new.end
                if not (overlap or empty) or destination == source:
                    continue
                new_mode = mode_key(frame.mode_spec(destination)) if destination else ("UNCOVERED", None, None)
                if new_mode == mode:
                    continue
                if (mode[0] not in ORDINARY_MODES or new_mode[0] not in ORDINARY_MODES) \
                        and "LEGACY" not in (mode[0], new_mode[0]):
                    continue
                if any(
                    (held.structure.subj(unit), effect.structure.subj(unit)) == (source, destination)
                    and any(span.path == path and span.start <= max(old.start, new.start)
                            and min(old.end, new.end) <= span.end for span in effect.regions.get(unit) or ())
                    for unit in covered
                ):
                    continue
                out.append(path)
                break
            if out and out[-1] == path:
                break
    return tuple(out)


def transition_problems(support, record):
    """Validate a signed unit transition's exact already-fixed original carrier and selected release. Each
    refusal's reason leads with the catalogue §8.4 token L8k's detailing gives it, at the gate R198 allocates (gate-lift
    plan L9b): a wrong frame ``ENACTMENT_FRAME``, a missing or inapplicable release ``ENACTMENT_RELEASE``, and signed
    modes that are not the legal crossing's ``REF_TARGET`` (an ``UNCLASSIFIED`` one included, as the A11 model reads
    it). ``REF_MODE`` is GR29's refusal of a carrier that really crosses ``UNCLASSIFIED``, which no carrier on a
    production genesis can (its modes exclude it), so it is not raised here. A lifecycle refusal stays
    ``EntryInvalid``; at integration a missing or stale approval stays ``ENACTMENT_MISSING`` (``move_approval_code``)."""

    from .frames import frame_at, transformation_of
    from .legacy_release import move_release_applies

    if is_unit_cutover(record["fields"]):
        from .unit_cutover import transition_problems as native_problems

        return native_problems(support, record)
    state = support.s
    if state.h.ruleset(state.n)["system"] not in JOINT_FIXTURE_SYSTEMS:
        return ["a unit MODE_TRANSITION is not admitted until its carrier path exists (L8k; NATIVE at L9)"]
    declaration = record["frame"]
    if not isinstance(declaration, dict) or set(declaration) != {"transformation"}:
        return ["ENACTMENT_FRAME: a unit mode transition names its fixed original carrier frame"]
    x = declaration["transformation"]
    transformation = transformation_of(state, x)
    task = state.submissions.get(x)
    if transformation is None or task is None or task in state.integrated:
        return ["ENACTMENT_FRAME: the unit mode transition needs a pending original carrier"]
    frame = frame_at(state.h, state.n, transformation, task)
    move = frame.structural.mode_moves[0].get(record["fields"]["unit"])
    if move is None or not frame.exists:
        return ["the carrier does not have a legal crossing for this root"]
    fields = record["fields"]
    if (mode_key(fields["from"]), mode_key(fields["to"])) != (move.before, move.after):
        return ["REF_TARGET: the signed from and to do not match the exact carrier modes"]
    basis = record["basis"]
    if move.before[0] != "LEGACY":
        if basis:
            return ["an ungoverned source transition has no release basis"]
    else:
        if len(basis) != 1 or basis[0]["mode"] != "identity" or set(basis[0]["target"]) != {"record"}:
            return ["ENACTMENT_RELEASE: a legacy source transition names one release by record identity"]
        if not move_release_applies(support, basis[0]["target"]["record"], move, frame):
            return ["ENACTMENT_RELEASE: the selected release does not authorize the exact moved unit"]
    if _matching_approvals(support, frame, move):
        return ["an applicable unit transition already approves this carrier root"]
    return []


def _effect(frame, move):
    """Relevant endpoint declarations, member routing and resolved extents on the carrier effect."""

    effect = frame.structural.view
    held = TreeView(effect.tree, frame.head_view.structure, effect.manifest_path)
    units = dict.fromkeys((move.source, move.destination, *move.members))
    return tuple((view.structure.units.get(unit), view.regions.get(unit))
                 for view in (held, effect) for unit in units)


def move_approval_code(support, final) -> str | None:
    """Distinguish a missing approval from an invalidated or ambiguous target."""

    state = support.s
    if state.h.ruleset(state.n)["system"] not in JOINT_FIXTURE_SYSTEMS or not final.exists:
        return None
    moves = final.structural.mode_moves[0]
    x = final.x.rebases or final.x.id
    for rid in state.of_kind("MODE_TRANSITION"):
        fact = state.records[rid]
        record = fact.record
        fields = record["fields"]
        unit = fields.get("unit")
        if unit is None or is_unit_cutover(fields) or is_unit_rollback(fields) or record["frame"] != {"transformation": x}:
            continue
        move = moves.get(unit)
        if (move is None or (mode_key(fields["from"]), mode_key(fields["to"])) != (move.before, move.after)) \
                and _current_approval(support, fact, final):
            return "REF_TARGET"  # the held modes invalidated the signed crossing
    # NATIVE entries and exits have their own owners (unit_cutover, rollback): never an L8k approval count
    counts = [_matching_approvals(support, final, move) for move in moves.values()
              if "NATIVE" not in (move.before[0], move.after[0])]
    if any(count > 1 for count in counts):
        return "REF_TARGET"
    return "ENACTMENT_MISSING" if 0 in counts else None


def _matching_approvals(support, final, move):
    from .frames import frame_at, transformation_of
    from .legacy_release import move_release_applies
    from .state import State

    state = support.s
    x = final.x.rebases or final.x.id
    count = 0
    for rid in state.of_kind("MODE_TRANSITION"):
        fact = state.records[rid]
        record = fact.record
        if is_unit_cutover(record["fields"]) or is_unit_rollback(record["fields"]) \
                or record["fields"].get("unit") != move.unit or record["frame"] != {"transformation": x} \
                or not _current_approval(support, fact, final):
            continue
        prior = State(state.h, fact.position - 1)
        carrier = transformation_of(prior, x)
        if carrier is None or x not in prior.submissions:
            continue
        original = frame_at(state.h, prior.n, carrier, prior.submissions[x])
        historical = original.structural.mode_moves[0].get(move.unit)
        fields = record["fields"]
        if move != historical or (mode_key(fields["from"]), mode_key(fields["to"])) != (move.before, move.after) \
                or _effect(original, move) != _effect(final, move):
            continue
        if move.before[0] == "LEGACY" and not move_release_applies(
            support, record["basis"][0]["target"]["record"], move, final
        ):
            continue
        count += 1
    return count


def _current_approval(support, fact, frame):
    from .state import State
    from .support import Support

    if fact.entry_kind != "LIFECYCLE":
        return False
    state = support.s
    framed = Support(State(state.h, state.n, frame))
    entries = state.h.chain.entries
    position = fact.position
    record = fact.record
    actor = record["actor"]
    cutoff = trust_roots(entries[:state.n + 1]).compromised_humans.get(actor)
    return (position > 0 and entries[position].lifecycle == record and state.settled(position)
            and framed.base(record["id"]) == T and (cutoff is None or position < cutoff)
            and signed_mode_approval(state.h, entries[position]))


def signed_mode_approval(history, entry) -> bool:
    """Replay the exact pre-entry approval. Later compromise is checked by each pending consumer."""

    record = entry.lifecycle
    proof = (record["provenance"] or {}).get("approval")
    actor = record["actor"]
    public = trust_roots(history.chain.entries[:entry.position]).humans.get(actor)
    return (entry.entry["obs"] is not None and record["actor_class"] == "HUMAN"
            and public is not None and proof is not None and proof["actor"] == actor
            and verify_sshsig(public, lifecycle_message(history.ledger_id, entry.position, entry.entry["prev"], record),
                              proof["signature"]))


def subject_mode_problems(fields: Any, state: Any) -> list[str]:
    """GR29's non-cutover subject restrictions, shared by Admission and /3 replay."""

    if isinstance(fields, Mapping) and "unit" in fields:
        return ["a unit MODE_TRANSITION is not admitted until its carrier path exists (L8k; NATIVE at L9)"]
    if not isinstance(fields, Mapping) or not isinstance(fields.get("mode"), Mapping):
        return []  # the record's own grammar reports it
    subject, mode = fields.get("subject"), dict(fields["mode"])
    if not isinstance(subject, str):
        return []  # the record's own grammar reports it
    structure = state.view.structure
    if subject not in structure.units or structure.subj(subject) != subject:
        return [f"{subject!r} is not an effective subject at the held head (a part has no mode)"]
    if structure.kind(subject) in _UNMOVED_KINDS:
        return [f"a {structure.kind(subject)} subject's mode is not changed by a MODE_TRANSITION"]
    current = dict(state.h.mode(state.n, subject))
    problems = []
    if not is_mode(current):
        problems.append(f"{subject}'s current mode {current} is outside the closed mode forms")
    if current == mode:
        problems.append(f"{subject} is already in that mode")
    if "NATIVE" in (current.get("mode"), mode.get("mode")):
        problems.append("a transition to or from NATIVE is a cutover or a rollback (step 7)")
    if "UNCLASSIFIED" in (current.get("mode"), mode.get("mode")):
        problems.append("UNCLASSIFIED has no derived meaning for a subject yet")
    return problems
