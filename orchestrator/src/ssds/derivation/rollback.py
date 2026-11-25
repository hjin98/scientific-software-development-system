"""Version rollback on the fixture /4 system (Manual §19.1, §19.7; SD-228, SD-231, SD-250, SD-251; 7b-iii-R1-R8).

The signed baseline is the signing human's attestation of the resumed process (register revision-10 row 1): nothing
here reads ``PROTOCOL-RELEASE-STATE.yaml``, resolves, fetches or checks out its commits, or calls it verified.

One shared derivation owner serves Admission and replay. A subject's rollback acts at its own lifecycle admission
(frame ``ADMITTED``); a unit's records approval only and acts at its carrier's integration. Every eligibility and
origin answer here is derived from the retained admitted prefix: no origin flag, registry or checkpoint field.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from ssds.content import Structure
from ssds.ledger.read import CUTOVER_RULESET, is_subject_rollback, is_unit_rollback, rollback_form_refusal

_UNMOVED_KINDS = frozenset({"UNCLASSIFIED", "MANIFEST", "POLICY", "EXTERNAL"})


@dataclass(frozen=True)
class Stay:
    """SD-250: the subject's continuous NATIVE stay since its last actually enacted whole-subject cutover."""

    subject: str
    start: int  # the integrating admission that enacted the cutover (not the record's admission)
    enactment: str
    record: str  # the cutover MODE_TRANSITION
    source: Mapping[str, Any]  # the cutover's signed ``from``


@dataclass(frozen=True)
class Origin:
    """7b-iii-R4: a retained unit's last actual entry into NATIVE in its current contiguous native stay (derived).

    ``kind`` is ``GENESIS`` (native at genesis), ``CREATED`` (first declared inside NATIVE, its identity never retained
    before), ``SUBJECT_CUTOVER`` (its own subject cutover, also when later demoted), ``CONTAINING_CUTOVER`` (its
    containing subject's cutover) or ``UNIT_CUTOVER`` (a membership change carried it into NATIVE)."""

    unit: str
    entry: int | None
    kind: str
    source: Mapping[str, Any] | None
    left: str | None

    @property
    def ungoverned(self) -> bool:
        return self.source is not None and self.source.get("mode") == "UNGOVERNED"


class _Prefix:
    """Disposable per-query structures of the held prefix (R8: memoization is never authoritative state)."""

    def __init__(self, history: Any, n: int) -> None:
        self.h, self.n = history, n
        self._structures: dict[int, Structure] = {}

    def structure(self, p: int) -> Structure:
        if p not in self._structures:
            self._structures[p] = Structure(self.h.sigma(p))
        return self._structures[p]

    def effective(self, p: int, subject: str) -> bool:
        structure = self.structure(p)
        return subject in structure.units and structure.subj(subject) == subject

    def native(self, p: int, subject: str) -> bool:
        return self.h.mode(p, subject).get("mode") == "NATIVE"


def native_stay(state: Any, subject: str, prefix: _Prefix | None = None) -> Stay | str:
    """SD-250 (C-7b-iii-2): search back only through the current stay, which only leaving NATIVE or losing subject
    identity breaks; scope, membership and other signature changes inside it start §1.6 tenures, not a new stay.
    Never found through ``tenure(s)``. Returns the stay, or why there is none."""

    from .cutover import records as cutover_records
    from .state import State

    h, n = state.h, state.n
    prefix = prefix or _Prefix(h, n)
    p = n
    while p >= 0 and prefix.effective(p, subject) and prefix.native(p, subject):
        p -= 1
    if p == n:
        return "the subject is not an effective NATIVE subject"
    if p < 0:
        return "the subject is NATIVE since genesis: no enacted cutover begins its stay (SD-228, SD-250)"
    if not prefix.effective(p, subject):
        return ("the stay began by gaining subject identity inside NATIVE (a promotion or restoration starts no "
                "stay of its own), not by its own cutover (SD-250)")
    start = p + 1
    integration = h.integrations.get(start)
    prior = State(h, p)
    enactment = prior.enactment(integration.transformation) if integration is not None and integration.transformation \
        else None
    facts = cutover_records(prior, enactment, subject) if enactment is not None else ()
    if len(facts) != 1 or dict(facts[0].record["fields"]["to"]) != dict(h.mode(start, subject)):
        return "no actually enacted own cutover begins the current NATIVE stay (SD-228, SD-250)"
    fact = facts[0]
    return Stay(subject, start, enactment, fact.record["id"], dict(fact.record["fields"]["from"]))


def origin(state: Any, unit: str, prefix: _Prefix | None = None) -> Origin | None:
    """R4: follow the retained unit identity and its membership back through its current contiguous native stay to
    the last actual entry into NATIVE. Native-to-native moves, promotions, demotions and new tenures inside the stay
    do not replace that entry. ``None``: undecidable (uncovered, or an identity retained before an interruption),
    which never authorizes a rollback."""

    h, n = state.h, state.n
    prefix = prefix or _Prefix(h, n)

    def at(p: int) -> tuple[bool, str | None]:
        structure = prefix.structure(p)
        if unit not in structure.units:
            return False, None
        return True, structure.subj(unit)

    p = n
    while p >= 0:
        present, subject = at(p)
        if not present or subject is None or not prefix.native(p, subject):
            break
        p -= 1
    if p == n:
        return None
    if p < 0:
        return Origin(unit, None, "GENESIS", None, None)
    present, left = at(p)
    if not present:
        if any(unit in prefix.structure(q).units for q in range(p)):
            return None  # a returning identity: its earlier stay is not proof of a native birth
        return Origin(unit, p + 1, "CREATED", None, None)
    if left is None:
        return None
    entered = at(p + 1)[1]
    kind = "UNIT_CUTOVER" if entered != left else "SUBJECT_CUTOVER" if left == unit else "CONTAINING_CUTOVER"
    return Origin(unit, p + 1, kind, dict(h.mode(p, left)), left)


def coverage(state: Any, subject: str) -> tuple[str, ...]:
    """SD-251's set, from the held effective structure (Manual §1.6): every retained unit whose effective subject is
    ``subject`` (itself, its parts and former subjects demoted into it), never a nested effective subject or its
    parts, which keep their own mode."""

    structure = state.view.structure
    return tuple(sorted(u for u in structure.units if structure.subj(u) == subject))


def mixed_origin(state: Any, subject: str, prefix: _Prefix | None = None) -> str | None:
    """SD-251 (C-7b-iii-1): why ``subject`` may not roll back while it covers content whose native stay began from
    UNGOVERNED, else ``None``. Each covered unit's own retained origin decides; the selector is not a shortcut."""

    prefix = prefix or _Prefix(state.h, state.n)
    for unit in coverage(state, subject):
        found = origin(state, unit, prefix)
        if found is None:
            return f"the native origin of covered unit {unit} is undecidable: missing history authorizes nothing"
        if found.ungoverned:
            return (f"covered unit {unit} began its current native stay from UNGOVERNED at {found.entry} "
                    f"({found.kind}): no process resumes for it (SD-251, Manual §19.1)")
    return None


def subject_problems(support: Any, record: Mapping[str, Any]) -> list[str]:
    """R2/R3/R7's non-appending refusals of a whole-subject rollback, shared by lifecycle Admission (on the held
    prefix ``n = k-1``) and replay (on ``k-1``). Signature/designation and the freeze are read there, never under a
    later holder list. This is not the cutover window: no carrier, quiescence, conditions 1-6, release or gate."""

    from .state import triple_key
    from .structural import FROZEN

    state = support.s
    if state.h.ruleset(state.n)["system"] != CUTOVER_RULESET:
        return ["SCHEMA_UNSUPPORTED: a rollback requires the /4 fixture system"]
    fields = record["fields"]
    refusal = rollback_form_refusal(fields)
    if refusal is not None:
        return [refusal]
    subject = fields["subject"]
    structure = state.view.structure
    if subject not in structure.units or structure.subj(subject) != subject \
            or structure.kind(subject) in _UNMOVED_KINDS or subject.startswith("ssds."):
        return ["REF_TARGET: a rollback names an effective non-reserved subject"]
    if record["frame"] != "ADMITTED":
        return ["ENACTMENT_FRAME: a subject rollback acts at its own admission, frame ADMITTED (Manual §19.1)"]
    if record["actor"] not in state.policy.get(structure.domain(subject), "cutover_holders", ()):
        return ["AUTH_ACTOR: the human is not a designated cutover holder of the subject's domain (SD-231)"]
    if dict(fields["from"]) != dict(state.h.mode(state.n, subject)):
        return ["REF_TARGET: the signed source differs from the subject's entire admitted mode"]
    # Manual §1.6/§19.4, catalogue §8.3 step 4(b): the mode is a signature component; overridden included
    if state.status1(triple_key(*state.subject_triple(subject))) in FROZEN:
        return ["FREEZE_SOURCE: the subject's current triple is frozen"]
    prefix = _Prefix(state.h, state.n)
    stay = native_stay(state, subject, prefix)
    if isinstance(stay, str):
        return [f"ENACTMENT_ROLLBACK: {stay}"]
    if stay.source.get("mode") != "LEGACY":
        return ["ENACTMENT_ROLLBACK: the stay's cutover left UNGOVERNED: no process resumes (SD-228)"]
    if dict(fields["to"]) != dict(stay.source):
        return ["ENACTMENT_ROLLBACK: the target is not the LEGACY mode the stay's cutover left (SD-228, SD-250)"]
    mixed = mixed_origin(state, subject, prefix)
    if mixed is not None:
        return [f"ENACTMENT_ROLLBACK: {mixed}"]
    return []


#: R1: what the inspector says of a signed baseline; never "verified" (register revision-10 row 1, S-25(e)).
CITATION_STATUS = ("signed citation: the signing human's attestation of the resumed process; not resolved, fetched, "
                   "checked out or verified, and no recovery is demonstrated (G4)")


def citations(state: Any) -> tuple[dict[str, Any], ...]:
    """R1's inspector projection of every admitted rollback record: both exact identities, protocol, signer and
    record, as a citation. Derived from the ledger alone; nothing is stored."""

    out = []
    for rid in state.of_kind("MODE_TRANSITION"):
        fact = state.records[rid]
        fields = fact.record["fields"]
        if fact.entry_kind != "LIFECYCLE" or not (is_subject_rollback(fields) or is_unit_rollback(fields)):
            continue
        identity = "subject" if is_subject_rollback(fields) else "unit"
        out.append({"record": rid, "position": fact.position, identity: fields[identity],
                    "from": dict(fields["from"]), "to": dict(fields["to"]), "signer": fact.record["actor"],
                    "baseline": dict(fields["baseline"]), "status": CITATION_STATUS})
    return tuple(out)


def transition_problems(support: Any, record: Mapping[str, Any]) -> list[str]:
    """Either rollback form's shared refusals. Until slice 2 qualifies origin, window, approval, trial suppression,
    replay and checkpoints together, a unit rollback stays explicitly unsupported on every path."""

    fields = record["fields"]
    if support.s.h.ruleset(support.s.n)["system"] != CUTOVER_RULESET:
        return ["SCHEMA_UNSUPPORTED: a rollback requires the /4 fixture system"]
    if is_unit_rollback(fields):
        return unit_problems(support, record)
    if is_subject_rollback(fields):
        return subject_problems(support, record)
    return ["SCHEMA_RECORD: not a rollback form"]


# -- unit rollback (7b-iii-R4/R5/R7/R8; slice 2) ------------------------------------------------------------------


def unit_records(state: Any, enactment: str | None, unit: str | None = None) -> tuple[Any, ...]:
    """Admitted unit rollback records of an enactment: approval only, never an effect at their own position."""

    from .cutover import carrier

    if enactment is None or state.h.ruleset(state.n)["system"] != CUTOVER_RULESET:
        return ()
    out = []
    for rid in state.of_kind("MODE_TRANSITION"):
        fact = state.records[rid]
        r = fact.record
        if fact.entry_kind != "LIFECYCLE" or not is_unit_rollback(r["fields"]):
            continue
        c = carrier(state, r["frame"])
        if c is not None and c.enactment == enactment and (unit is None or r["fields"]["unit"] == unit):
            out.append(fact)
    return tuple(out)


def exits(frame: Any) -> dict[str, Any]:
    """The frame's legal native-exit roots (the structural owner's geometry: NATIVE source, existing LEGACY T)."""

    if not frame.exists:
        return {}
    return {uid: move for uid, move in frame.structural.mode_moves[0].items()
            if move.before[0] == "NATIVE" and move.after[0] == "LEGACY"}


def origins(state: Any, members: tuple[str, ...], prefix: _Prefix | None = None) -> tuple[Origin | None, ...]:
    """R4's derived origin of every covered retained member of a root (a composite's identity launders none)."""

    prefix = prefix or _Prefix(state.h, state.n)
    return tuple(origin(state, member, prefix) for member in members)


def origin_problem(state: Any, members: tuple[str, ...]) -> str | None:
    """§19.1/S-25(c): no member whose current native stay began from UNGOVERNED leaves NATIVE; an undecidable origin
    authorizes nothing. A proved native-genesis or native-created member is allowed (R4)."""

    for member, found in zip(members, origins(state, members)):
        if found is None:
            return f"the native origin of {member} is undecidable: missing history authorizes nothing"
        if found.ungoverned:
            return (f"{member} began its current native stay from UNGOVERNED at {found.entry} ({found.kind}): "
                    f"a unit that entered NATIVE from UNGOVERNED has no way back (Manual §19.1)")
    return None


def _pending(support: Any, transformation: Any) -> bool:
    from .workflow import Workflow

    workflow = Workflow(support)
    original = transformation.rebases or transformation.id
    items = workflow.items.all
    return any(item.pending is not None and item.pending.transformation == original
               for item in (*items, *(part for item in items for part in item.parts))) \
        or workflow.contract_pending(original) is not None


def unit_problems(support: Any, record: Mapping[str, Any]) -> list[str]:
    """R2/R4/R5's non-appending refusals of a unit rollback at its record admission p_c, read on p_c-1 and shared
    by replay. A valid record records approval only: membership, mode, ACC and tenure stay held. It is §19.1
    structural work, not §19.5's unit cutover: T receives no cutover item or prospective native acceptance here."""

    from .cutover import carrier
    from .frames import frame_at

    state = support.s
    fields = record["fields"]
    refusal = rollback_form_refusal(fields)
    if refusal is not None:
        return [refusal]
    c = carrier(state, record["frame"])
    if c is None or c.enactment in state.integrated:
        return ["ENACTMENT_FRAME: a unit rollback needs a pending admitted producing result in its transformation frame"]
    if unit_records(state, c.enactment, fields["unit"]):
        return ["ENACTMENT_FRAME: this root already has a rollback approval in this enactment"]
    if not _pending(support, c.transformation):
        return ["ENACTMENT_FRAME: the unit rollback's carrier is no longer pending"]
    frame = frame_at(state.h, state.n, c.transformation, c.enactment)
    move = exits(frame).get(fields["unit"])
    if move is None:
        return ["REF_TARGET: the carrier does not have a legal native exit for this root"]
    if dict(fields["from"]) != dict(state.h.mode(state.n, move.source)) \
            or dict(fields["to"]) != dict(state.h.mode(state.n, move.destination)):
        return ["REF_TARGET: signed modes differ from the exact admitted source and destination"]
    if record["actor"] not in state.policy.get(state.view.structure.domain(move.source), "cutover_holders", ()):
        return ["AUTH_ACTOR: the human is not a designated cutover holder of the native source's domain (SD-231)"]
    problem = origin_problem(state, move.members)
    if problem is not None:
        return [f"ENACTMENT_ROLLBACK: {problem}"]
    return []


@dataclass(frozen=True)
class UnitApproval:
    """One native-exit root's integration reading (R5/R7), derived from the held prefix and final Y."""

    unit: str
    source: str
    destination: str
    records: tuple[str, ...]  # every admitted rollback record of this root in the enactment
    record: str | None  # the one eligible approval, after R2's retained unit controls
    matches: bool  # its reconstructed original frame identity equals the final one
    permitted: bool  # the rollback-specific permission, rechecked at integration

    @property
    def code(self) -> str | None:
        if not self.records:
            return "STRUCT_MODE_MIXED"  # GL's explicit native-exit mapping: the existing structural classification
        if self.record is None:
            return "ENACTMENT_MISSING"  # a recorded approval made ineligible by loss, compromise or base (L8k)
        if not self.matches:
            return "REF_TARGET"  # the explicit native D4 widening carried from repaired 7b-ii R8
        if not self.permitted:
            return "ENACTMENT_ROLLBACK"
        return None


def _identity(state: Any, frame: Any, move: Any) -> tuple:
    from .mode_moves import _effect

    prefix = _Prefix(state.h, state.n)
    stay = native_stay(state, move.source, prefix)
    return (move, state.tenure(move.source), _effect(frame, move),
            stay.start if isinstance(stay, Stay) else None, origins(state, move.members, prefix))


def _original(head: Any, fact: Any) -> tuple[Any, Any] | None:
    from .cutover import carrier
    from .frames import frame_at
    from .state import State

    prior = State(head.s.h, fact.position - 1)
    c = carrier(prior, fact.record["frame"])
    if c is None:
        return None
    return prior, frame_at(prior.h, prior.n, c.transformation, c.enactment)


def approvals(head: Any, frame: Any) -> tuple[UnitApproval, ...]:
    """R5/R7 at integration: the held prefix n and exact final Y/F, never request evidence or State(k)."""

    from .mode_moves import _current_approval

    state = head.s
    if state.h is not frame.h or state.n != frame.n:
        raise ValueError("unit rollback approvals require the held prefix and its final frame")
    if state.h.ruleset(state.n)["system"] != CUTOVER_RULESET or not frame.exists:
        return ()
    facts = unit_records(state, frame.enactment)
    out = []
    for move in exits(frame).values():
        mine = [f for f in facts if f.record["fields"]["unit"] == move.unit]
        eligible = [f for f in mine if _current_approval(head, f, frame)]
        fact = eligible[0] if len(eligible) == 1 else None
        matches = permitted = False
        if fact is not None:
            original = _original(head, fact)
            if original is not None:
                prior, old = original
                old_move = exits(old).get(move.unit)
                matches = old_move is not None and _identity(prior, old, old_move) == _identity(state, frame, move)
            fields = fact.record["fields"]
            permitted = (dict(fields["to"]) == dict(state.h.mode(state.n, move.destination))
                         and dict(fields["from"]) == dict(state.h.mode(state.n, move.source))
                         and origin_problem(state, move.members) is None)
        out.append(UnitApproval(move.unit, move.source, move.destination, tuple(f.record["id"] for f in mine),
                                fact.record["id"] if fact is not None else None, matches, permitted))
    return tuple(out)


def integration_codes(head: Any, frame: Any) -> frozenset[str]:
    """Every native-exit root's refusal, and REF_TARGET for an eligible approval whose root no longer exits."""

    from .mode_moves import _current_approval

    codes = {a.code for a in approvals(head, frame)} - {None}
    if frame.exists:
        roots = exits(frame)
        for fact in unit_records(head.s, frame.enactment):
            if fact.record["fields"]["unit"] not in roots and _current_approval(head, fact, frame):
                codes.add("REF_TARGET")
    return frozenset(codes)


def integration_effect(history: Any, position: int, admission: Mapping[str, Any]) -> None:
    """R8: validate an integration's native exit on k-1 and exact final Y before History folds its membership.
    A native-exit effect with no integrating carrier, or whose Y or approvals do not hold, is Undecidable."""

    from ssds.content import Structure, value_from_json
    from .frames import integration_fields, integration_frame_at, integration_target, transformation_of
    from .publication import Undecidable
    from .state import State
    from .support import Support

    if not admission["adopted_deltas"]:
        return
    state = State(history, position - 1)
    sigma = dict(history.sigma(state.n))
    for delta in admission["adopted_deltas"]:
        key = tuple(delta["key"])
        value = value_from_json(key[1], delta["value"])
        if value is None:
            sigma.pop(key, None)
        else:
            sigma[key] = value
    old, new = state.view.structure, Structure(sigma)
    exiting = any(old.subj(u) and new.subj(u) and old.subj(u) != new.subj(u)
                  and history.mode(state.n, old.subj(u)).get("mode") == "NATIVE"
                  and history.mode(state.n, new.subj(u)).get("mode") != "NATIVE"
                  and new.subj(u) in old.units and old.subj(new.subj(u)) == new.subj(u)
                  for u in old.units.keys() & new.units.keys())
    if not exiting:
        return
    integrating = admission.get("integrates")
    if not integrating:
        raise Undecidable(f"native unit exit without its integrating carrier at position {position}")
    for original in history._submitted:
        x = transformation_of(state, original)
        if x is None:
            continue
        y = integration_target(history, history.head(state.n), x)
        if integrating not in (original, y.id if y is not None else None) \
                and history.rebased(integrating, state.n) != original:
            continue
        if y is None:
            raise Undecidable(f"native unit exit has no integration target at position {position}")
        frame = integration_frame_at(history, state.n, y, state.enactment(original))
        expected, _ = integration_fields(frame, history.head(state.n))
        if frame.enactment in state.integrated or admission["base_commit"] != history.head(state.n) or any(
                admission[key] != value for key, value in expected.items()):
            problem = "integration identity/effect differs from final Y"
        elif not frame.exists:
            problem = "structural " + ",".join(sorted({f.code for f in frame.structural.findings}))
        else:
            problem = ",".join(sorted(integration_codes(Support(state), frame)))
        if problem:
            raise Undecidable(f"unsupported native unit exit at position {position}: {problem}")
        return
    raise Undecidable(f"native unit exit lacks a held producing carrier at position {position}")
