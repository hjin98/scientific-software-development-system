"""An integration entry's recorded membership changes against its carrier's (SD-264, F-7BII-R1-ORDINARY-DELTA).

A host-signed admission that integrates a carrier records ``adopted_deltas``; Admission writes them only through
``frames.integration_fields`` (the I8 field owner) for the carrier's final ``Y`` at ``B_n``, so a recorded list that
differs from ``Y``'s can come only from a compromised host key or an append outside Admission. This module is the one
owner of that comparison on replay:

- on ``ssds-rules/4`` the comparison is **strict**: the fold calls ``unit_cutover.integration_effect``, which raises
  ``Undecidable`` at a mismatching ordinary integration, the outcome the 7b-ii replay owner gives a manufactured
  semantic violation (7b-ii-R9, T21) and the 7b-iii owner an entry whose identity or effect differs from final ``Y``.
  SD-264 makes the comparison strict on ``/4`` "and later systems". No later system exists yet (``/4`` is the last
  supported system), and the check is gated on ``CUTOVER_RULESET`` as the fold's other ``/4`` owners are, so a later
  system must carry it forward when it is introduced;
- on ``ssds-rules/1`` to ``/3`` the fold applies the recorded deltas as before (old systems stay as recorded, 7a-R1,
  SD-229): :func:`mismatches` is a **report-only** diagnostic, read after the fold, that lists each mismatching entry
  and changes nothing derived. Its readers are the inspector view and the replay report; it is disclosed at L10.

The carrier is resolved as Admission's frame was built (:func:`carrier_of`):

- **held**: a carrier pending at ``k-1`` that ``integrates`` names (``X``, its final ``Y`` or a declared rebase);
- **same entry**: a carrier first submitted by the entry itself, the principal's one-request path (R120, R121) and a
  direct human's carrier (L8n). Admission built that frame on R120's pre-trial, the entry's own records admitted
  records-only at ``B_n``; :func:`pretrial` rebuilds it from derivation's own inputs (the prefix's fold, resumed at
  ``k-1``, and the entry with its effect removed), and ``X`` is read from the entry's own submitting result, as R97's
  readback admits a submission "at or before ``n``".

An entry naming no carrier either way is R97/R116's (its ``integrates`` or ``admitted_commit`` is corrupt there).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping

from ssds.ledger.schema import L8I_RULESET, L8KN_RULESET, SYSTEM_RULESET

#: the systems on which the comparison is report-only (SD-264); ``ssds-rules/4`` compares strictly in its fold
REPORT_ONLY_SYSTEMS = frozenset({SYSTEM_RULESET, L8I_RULESET, L8KN_RULESET})


@dataclass(frozen=True)
class DeltaMismatch:
    """One integration entry whose recorded ``adopted_deltas`` are not its carrier's final ``Y``'s."""

    position: int
    system: str
    integrates: str
    carrier: str
    reason: str
    recorded: tuple[Any, ...]
    expected: tuple[Any, ...] | None

    def as_dict(self) -> dict[str, Any]:
        return {"position": self.position, "system": self.system, "integrates": self.integrates,
                "carrier": self.carrier, "reason": self.reason, "recorded": list(self.recorded),
                "expected": list(self.expected) if self.expected is not None else None}


@dataclass(frozen=True)
class Carrier:
    """The carrier an integration entry names: the history and state its frame is read in, ``id(X)``, ``Y`` (None
    where it has no integration target) and whether ``X`` is submitted by the entry itself."""

    history: Any
    state: Any
    original: str
    y: Any
    same_entry: bool


def held_carrier(history: Any, state: Any, integrating: str) -> tuple[str, Any] | None:
    """``(id(X), Y or None)`` for the carrier pending at ``state`` that ``integrating`` names: ``X``, its final ``Y``
    (:func:`frames.integration_target` at ``state``'s head) or a rebase of ``X`` declared by then. ``None`` when no
    pending carrier matches. The same resolution as the native replay owners (``unit_cutover``, ``rollback``)."""

    from .frames import integration_target, transformation_of

    for original in history._submitted:
        x = transformation_of(state, original)
        if x is None:
            continue
        y = integration_target(history, history.head(state.n), x)
        if integrating not in (original, y.id if y is not None else None) \
                and history.rebased(integrating, state.n) != original:
            continue
        return original, y
    return None


def pretrial(history: Any, position: int) -> Any:
    """R120's pre-trial of the entry at ``position``: a History of the prefix through ``k-1`` with the entry admitted
    records-only (``admitted_commit = base_commit``, ``integrates`` null, no deltas), its records, refusals and objects
    kept, as Admission's records-only trial at ``B_n`` admits them. It resumes from ``history``'s own fold at ``k-1``
    (a checkpoint recomputed from that fold, never a stored one), so only the one entry is folded again. A direct
    human's carrier is the committed pair (``admitted_carrier``), as Admission's trial carries it (L8n)."""

    from ssds.ledger.read import Chain

    from .extension import trial_chain
    from .history import History
    from .human_carrier import admitted_carrier, requests_human_carrier

    entry = history.chain.entries[position]
    section = entry.entry["admission"]
    body = dict(entry.entry, admission=dict(section, admitted_commit=section["base_commit"], integrates=None,
                                            adopted_deltas=[]))
    chain = trial_chain(Chain(history.chain.ledger_id, tuple(history.chain.entries[:position])), body, entry.objects)
    found = History(chain, history.trees, history.checkpoint(position - 1), ancestry=history.ancestry,
                    parents=history.parents)
    if requests_human_carrier(entry.records):
        pair = admitted_carrier(history, position)
        if pair is not None:
            found.trial_human_carrier = pair
    return found


def same_entry_carrier(history: Any, position: int, integrating: str) -> Carrier | None:
    """The carrier ``integrating`` names among the transformations the entry at ``position`` itself submits, read in
    its :func:`pretrial`; ``None`` when the entry submits none or none matches."""

    from ssds.ledger.read import submits

    from .state import State

    if not any(r.get("kind") == "TASK_RESULT" and submits(r.get("target"))
               for r in history.chain.entries[position].records):
        return None
    trial = pretrial(history, position)
    state = State(trial, position)
    found = held_carrier(trial, state, integrating)
    return Carrier(trial, state, found[0], found[1], True) if found is not None else None


def carrier_of(history: Any, position: int, integrating: str) -> Carrier | None:
    """The carrier of the integration entry at ``position``: held at ``k-1``, else submitted by the entry itself."""

    from .state import State

    state = State(history, position - 1)
    found = held_carrier(history, state, integrating)
    if found is not None:
        return Carrier(history, state, found[0], found[1], False)
    return same_entry_carrier(history, position, integrating)


def carrier_deltas(frame: Any, base: str) -> list[dict[str, Any]]:
    """``Y``'s ``adopted_deltas`` at ``B_n = base`` as ``frames.integration_fields`` gives them, the list Admission's
    entry carries; none (``[]``) where ``Y``'s frame does not exist or has no integration fields, since Admission could
    then have written no membership change for it."""

    from .frames import integration_fields

    if frame is None or not frame.exists:
        return []
    try:
        fields, _ = integration_fields(frame, base)
    except ValueError:
        return []
    return fields["adopted_deltas"]


def expected_deltas(carrier: Carrier, base: str) -> list[dict[str, Any]]:
    """The deltas ``carrier``'s final ``Y`` carries at ``base``: none where it has no integration target."""

    from .frames import integration_frame_at

    if carrier.y is None:
        return []
    frame = integration_frame_at(carrier.history, carrier.state.n, carrier.y,
                                 carrier.state.enactment(carrier.original))
    return carrier_deltas(frame, base)


def mismatch(history: Any, position: int, admission: Mapping[str, Any] | None) -> DeltaMismatch | None:
    """The mismatch of the integration entry at ``position``, if any: its recorded ``adopted_deltas`` against its
    carrier's final ``Y``. Pure: reads the fold, writes nothing derivation reads."""

    if position <= 0 or admission is None or admission["decision"] != "ACCEPT" or not admission.get("integrates"):
        return None
    integrating = admission["integrates"]
    system = history.ruleset(position - 1)["system"]
    recorded = tuple(admission["adopted_deltas"])
    try:
        carrier = carrier_of(history, position, integrating)
        if carrier is None:
            return None
        expected = expected_deltas(carrier, history.head(position - 1))
    except Exception as exc:  # report-only: an unreadable input never stops derivation or its readers
        return DeltaMismatch(position, system, integrating, "", f"not comparable: {type(exc).__name__}", recorded, None)
    if list(recorded) == list(expected):
        return None
    if carrier.y is None:
        reason = "the carrier has no integration target"
    else:
        reason = "differs from the carrier's final Y"
    if carrier.same_entry:
        reason += " (carrier submitted in the same entry)"
    return DeltaMismatch(position, system, integrating, carrier.original, reason, recorded, tuple(expected))


def mismatches(history: Any) -> tuple[DeltaMismatch, ...]:
    """SD-264's report-only diagnostic over the folded prefix: every accepted integration entry, admitted under
    ``ssds-rules/1`` to ``/3``, whose recorded membership changes differ from its carrier's. Read after the fold and
    never by it, so nothing derived changes; memoised per history."""

    cached = history.__dict__.get("_delta_mismatches")
    if cached is not None:
        return cached
    last = history.undecided[0] - 1 if history.undecided is not None else history.last
    out = []
    for entry in history.chain.entries[1: last + 1]:
        body = entry.entry
        if body["entry_kind"] != "ADMISSION" or history.ruleset(entry.position - 1)["system"] not in REPORT_ONLY_SYSTEMS:
            continue
        found = mismatch(history, entry.position, body["admission"])
        if found is not None:
            out.append(found)
    result = tuple(out)
    history.__dict__["_delta_mismatches"] = result
    return result


__all__ = ["REPORT_ONLY_SYSTEMS", "Carrier", "DeltaMismatch", "carrier_deltas", "carrier_of", "expected_deltas",
           "held_carrier", "mismatch", "mismatches", "pretrial", "same_entry_carrier"]
