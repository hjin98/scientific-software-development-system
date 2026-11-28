"""Native unit entry on fixture /4: approval is distinct from membership effect.

Manual 19.5 and 7b-ii R2-R10. No per-part mode, tenure or persistent registry.
"""
from dataclasses import dataclass

from ssds.ledger.read import CUTOVER_RULESET, is_unit_cutover
from .cutover import carrier, form_problems, _accepted_item
from .frames import frame_at
from .plans import resolve, units_in


def records(state, enactment, unit=None):
    if state.h.ruleset(state.n)["system"] != CUTOVER_RULESET:
        return ()
    out = []
    for rid in state.of_kind("MODE_TRANSITION"):
        fact = state.records[rid]
        r = fact.record
        if fact.entry_kind != "LIFECYCLE" or not is_unit_cutover(r["fields"]):
            continue
        c = carrier(state, r["frame"])
        if c is not None and c.enactment == enactment and (unit is None or r["fields"]["unit"] == unit):
            out.append(fact)
    return tuple(out)


def transition_problems(support, record):
    from .legacy_release import move_release_applies

    state = support.s
    if state.h.ruleset(state.n)["system"] != CUTOVER_RULESET:
        return ["SCHEMA_UNSUPPORTED: native unit entry requires the /4 fixture system"]
    fields = record["fields"]
    problems = form_problems(fields)
    if problems:
        return problems
    if fields["to"] != {"mode": "NATIVE", "ruleset": CUTOVER_RULESET}:
        return ["AUTH_VERSION: the native target must pin the held fixture system"]
    c = carrier(state, record["frame"])
    if c is None or c.enactment in state.integrated:
        return ["ENACTMENT_FRAME: a unit cutover needs a pending admitted producing result"]
    if records(state, c.enactment, fields["unit"]):
        return ["ENACTMENT_FRAME: this root already has a native decision in this enactment"]
    # Reconstruct the window here, not only in the writer: authenticated replay
    # must reject a later decision even when its frame remains structurally legal.
    from .workflow import Workflow

    workflow = Workflow(support)
    original = c.transformation.rebases or c.transformation.id
    items = workflow.items.all
    pending = any(item.pending is not None and item.pending.transformation == original
                  for item in (*items, *(part for item in items for part in item.parts)))
    if not pending and workflow.contract_pending(original) is None:
        return ["ENACTMENT_FRAME: the unit transition's carrier is no longer pending"]
    frame = frame_at(state.h, state.n, c.transformation, c.enactment)
    move = frame.structural.mode_moves[0].get(fields["unit"])
    if not frame.exists or move is None or move.after[0] != "NATIVE":
        return ["REF_TARGET: the carrier does not have a legal native crossing for this root"]
    if dict(fields["from"]) != dict(state.h.mode(state.n, move.source)) or dict(fields["to"]) != dict(
            state.h.mode(state.n, move.destination)):
        return ["REF_TARGET: signed modes differ from the exact admitted source and destination"]
    item = _accepted_item(state, c)
    kind = state.view.structure.kind(move.destination)
    if item is None or (kind in ("D1", "D2", "D3") and (item.kind, item.authority) != ("AUTHOR", kind)) \
            or kind not in ("D1", "D2", "D3") and item.kind != "MIGRATE":
        return ["ENACTMENT_FRAME: the carrier needs its bound accepted destination authoring/migration item"]
    atoms, unresolved = resolve(state.view, item.affected)
    if unresolved or move.destination not in units_in(state.view, atoms):
        return ["ENACTMENT_FRAME: the bound item's affected must name the destination"]
    if record["actor"] not in state.policy.get(state.view.structure.domain(move.destination), "cutover_holders", ()):
        return ["AUTH_ACTOR: the human is not a designated destination-domain cutover holder"]
    basis = record["basis"]
    if move.before[0] == "UNGOVERNED" and basis:
        return ["an ungoverned source transition has no release basis"]
    if move.before[0] == "LEGACY" and basis:
        if len(basis) != 1 or basis[0]["mode"] != "identity" or set(basis[0]["target"]) != {"record"}:
            return ["ENACTMENT_RELEASE: an optional release is one record identity"]
        if not move_release_applies(support, basis[0]["target"]["record"], move, frame):
            return ["ENACTMENT_RELEASE: the optional release does not authorize the exact moved unit"]
    return []


def destinations(frame):
    return frozenset(m.destination for m in frame.structural.mode_moves[0].values() if m.after[0] == "NATIVE")



@dataclass(frozen=True)
class UnitConditions:
    unit: str
    source: str
    destination: str
    record: str | None
    target_matches: bool
    reconstruction: object
    minimum: str | None
    endpoints: tuple
    equivalences: tuple
    acceptance: str | None
    releases: tuple
    conditions: tuple[bool, ...]

    @property
    def missing(self):
        return tuple(i for i, holds in enumerate(self.conditions, 1) if not holds)

    @property
    def codes(self):
        # Eligibility precedes attribution and all other conditions for this root.
        if self.record is None:
            return frozenset({"ENACTMENT_MISSING"})
        if not self.target_matches:
            return frozenset({"REF_TARGET"})
        return frozenset(({"ENACTMENT_CUTOVER"} if any(not x for x in self.conditions[:3]) else set())
                         | ({"ENACTMENT_RELEASE"} if not self.conditions[3] else set()))


def _matches(head, final, fact, move):
    from .state import State
    from .mode_moves import _effect

    prior = State(head.s.h, fact.position - 1)
    original = carrier(prior, fact.record["frame"])
    if original is None:
        return False
    frame = frame_at(prior.h, prior.n, original.transformation, original.enactment)
    old_move = frame.structural.mode_moves[0].get(move.unit)
    return (move == old_move and prior.tenure(move.source) == head.s.tenure(move.source)
            and _effect(frame, move) == _effect(final, move))


def conditions(head, frame):
    """Held prefix and exact Y. Native destination proofs exist before approval.

    Missing/ineligible record is solely ENACTMENT_MISSING for its root; an
    eligible but obsolete identity is REF_TARGET. Releases are independently late.
    """
    from ssds.content import TreeView
    from .state import State, T, RECONSTRUCTION_STATUSES
    from .support import Support
    from .frames import frame_state
    from .enactment import enactment_preflight
    from .mode_moves import _current_approval
    from .reconstruction import reconstruction_status
    from .legacy_release import move_release_applies

    state = head.s
    if state.h is not frame.h or state.n != frame.n:
        raise ValueError("native unit conditions require held prefix and final Y")
    if state.h.ruleset(state.n)["system"] != CUTOVER_RULESET or not frame.exists:
        return ()
    framed = frame_state(state.h, state.n, frame.x.id, state, transformation=frame.x)
    final = Support(framed)
    proofs = {p.subject:p for p in enactment_preflight(head, frame)}
    facts = records(state, frame.enactment)
    base = TreeView(frame.base_tree, frame.head_view.structure, state.h.manifest_path)
    out = []
    for move in frame.structural.mode_moves[0].values():
        if move.after[0] != "NATIVE":
            continue
        eligible = [f for f in facts if f.record["fields"]["unit"] == move.unit
                    and _current_approval(head, f, frame)]
        fact = eligible[0] if len(eligible) == 1 else None
        matches = fact is not None and _matches(head, frame, fact, move)
        status = reconstruction_status(head, move.source)
        minimum = state.policy.reconstruction_minimum(state.view.structure.domain(move.destination))
        before, after = frame.rev_f(base, move.unit), frame.rev_f(frame.view, move.unit)
        same_scope = base.scope_id(move.unit) == frame.view.scope_id(move.unit)
        equivalences = tuple(rid for rid in state.of_kind("EQUIVALENCE") if same_scope
                             and state.record(rid)["target"] == {"unit":move.unit,"from":before,"to":after,"class":"MIGRATION"}
                             and state.record(rid)["outcome"] == "EQUIVALENT" and final.current(rid) == T)
        releases = tuple(rid for rid in state.of_kind("LEGACY_RELEASE")
                         if move_release_applies(head, rid, move, frame)) if move.before[0] == "LEGACY" else ()
        proof = proofs.get(move.destination)
        out.append(UnitConditions(move.unit,move.source,move.destination,
            fact.record["id"] if fact is not None else None,matches,status,minimum,(before,after),equivalences,
            proof.acceptance if proof is not None else None,releases,
            (minimum is not None and RECONSTRUCTION_STATUSES.index(status.status) >= RECONSTRUCTION_STATUSES.index(minimum),
             same_scope and before is not None and (before == after or bool(equivalences)),
             proof is not None and not proof.waiting_for,move.before[0] != "LEGACY" or bool(releases),
             matches,matches)))
    return tuple(out)


def integration_codes(head, frame):
    from .mode_moves import _current_approval
    codes = set().union(*(q.codes for q in conditions(head, frame)))
    if frame.exists:
        moves = frame.structural.mode_moves[0]
        for fact in records(head.s, frame.enactment):
            if fact.record["fields"]["unit"] not in moves and _current_approval(head, fact, frame):
                codes.add("REF_TARGET")
    return codes


def crosses_into_native(frame):
    """Detect the effect even when illegal geometry supplies no legal move roots."""
    old, new = frame.head_view.structure, frame.structure
    return any(old.subj(u) != new.subj(u)
               and frame.h.mode(frame.n, old.subj(u)).get("mode") in ("LEGACY", "UNGOVERNED")
               and frame.mode_spec(new.subj(u)).get("mode") == "NATIVE"
               for u in old.units.keys() & new.units.keys() if old.subj(u) and new.subj(u))


def integration_effect(history, position, admission):
    """Validate k-1/Y before History folds membership, including missing records."""
    from .carrier_deltas import carrier_deltas, expected_deltas, held_carrier, same_entry_carrier
    from .frames import integration_frame_at, integration_fields
    from .state import State
    from .support import Support
    from .publication import Undecidable

    if not admission.get("integrates") and not admission["adopted_deltas"]:
        return
    state = State(history, position - 1)
    # Inspect the recorded structural effect independently of result discovery.
    # A same-entry first result cannot supply the missing held carrier/decision.
    from ssds.content import Structure, value_from_json

    sigma = dict(history.sigma(state.n))
    for delta in admission["adopted_deltas"]:
        key = tuple(delta["key"])
        value = value_from_json(key[1], delta["value"])
        if value is None:
            sigma.pop(key, None)
        else:
            sigma[key] = value
    old, new = state.view.structure, Structure(sigma)
    native_effect = any(old.subj(u) != new.subj(u)
                        and history.mode(state.n, old.subj(u)).get("mode") in ("LEGACY", "UNGOVERNED")
                        and new.subj(u) in old.units and old.subj(new.subj(u)) == new.subj(u)
                        and history.mode(state.n, new.subj(u)).get("mode") == "NATIVE"
                        for u in old.units.keys() & new.units.keys() if old.subj(u) and new.subj(u))
    integrating = admission.get("integrates")
    if not integrating:
        if native_effect:
            raise Undecidable(f"native unit effect without its integrating carrier at position {position}")
        return
    carrier = held_carrier(history, state, integrating)
    if carrier is not None:
        original, y = carrier
        if y is None:
            if native_effect or records(state, state.enactment(original)):
                raise Undecidable(f"native unit integration has no target at position {position}")
            if admission["adopted_deltas"]:  # SD-264: Y would carry no membership change
                raise Undecidable(f"ordinary integration deltas differ from its carrier's at position {position}: "
                                  "no integration target")
            return
        frame = integration_frame_at(history, state.n, y, state.enactment(original))
        # Recorded native deltas cannot borrow an ordinary carrier's early exit.
        # Compare them with Y even when Y itself has no crossing or approval.
        if not native_effect and not crosses_into_native(frame) and not records(state, frame.enactment):
            # SD-264 (F-7BII-R1-ORDINARY-DELTA): strict on /4, the outcome a mismatch against final Y has here
            if admission["adopted_deltas"] != carrier_deltas(frame, history.head(state.n)):
                raise Undecidable(f"ordinary integration deltas differ from final Y at position {position}")
            return
        expected, _ = integration_fields(frame, history.head(state.n))
        if frame.enactment in state.integrated or admission["base_commit"] != history.head(state.n) or any(
                admission[key] != value for key,value in expected.items()):
            problem = "integration identity/effect differs from final Y"
        elif not frame.exists:
            problem = "structural " + ",".join(sorted({f.code for f in frame.structural.findings}))
        else:
            problem = ",".join(sorted(integration_codes(Support(state),frame)))
        if problem:
            raise Undecidable(f"unsupported native unit integration at position {position}: {problem}")
        return

    if native_effect:
        raise Undecidable(f"native unit effect lacks a held producing carrier at position {position}")
    # SD-264: a carrier the entry itself submits (R120's one-request path, a direct human's carrier), its frame read
    # in the entry's pre-trial as Admission built it; strict on /4 as for a held carrier
    same = same_entry_carrier(history, position, integrating)
    if same is not None and admission["adopted_deltas"] != expected_deltas(same, history.head(state.n)):
        raise Undecidable(f"ordinary integration deltas differ from final Y at position {position}: "
                          "carrier submitted in the same entry")
