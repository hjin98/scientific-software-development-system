"""Native unit entry on fixture /4: approval is distinct from membership effect.

Manual 19.5 and 7b-ii R2-R10. No per-part mode, tenure or persistent registry.
"""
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


def staged_integrations(frame):
    return bool(destinations(frame))


def integration_effect(history, position, admission):
    from .frames import integration_target, integration_frame_at, transformation_of
    from .state import State
    from .publication import Undecidable

    state = State(history, position - 1)
    for original in history._submitted:
        x = transformation_of(state, original)
        if x is None:
            continue
        y = integration_target(history, history.head(state.n), x)
        if admission.get("integrates") not in (original, y.id if y is not None else None):
            continue
        if y is not None and staged_integrations(integration_frame_at(history, state.n, y, state.enactment(original))):
            raise Undecidable(f"SCHEMA_UNSUPPORTED: native unit integration staged at position {position}")
