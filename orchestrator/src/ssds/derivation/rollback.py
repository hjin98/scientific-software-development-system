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
        return ["SCHEMA_UNSUPPORTED: unit rollback waits for 7b-iii slice 2"]
    if is_subject_rollback(fields):
        return subject_problems(support, record)
    return ["SCHEMA_RECORD: not a rollback form"]

