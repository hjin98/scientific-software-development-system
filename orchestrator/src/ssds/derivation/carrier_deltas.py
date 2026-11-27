"""An integration entry's recorded membership changes against its carrier's (SD-264, F-7BII-R1-ORDINARY-DELTA).

A host-signed admission that integrates a pending carrier records ``adopted_deltas``; Admission writes them only
through ``frames.integration_fields`` (the I8 field owner) for the carrier's final ``Y`` at ``B_n``, so a recorded
list that differs from ``Y``'s can come only from a compromised host key or an append outside Admission. This module
is the one owner of that comparison on replay:

- on ``ssds-rules/4`` (and later systems) the comparison is **strict**: the fold calls
  ``unit_cutover.integration_effect``, which raises ``Undecidable`` at a mismatching ordinary integration, the outcome
  the 7b-ii and 7b-iii replay owners already give an entry whose identity or effect differs from final ``Y``;
- on ``ssds-rules/1`` to ``/3`` the fold applies the recorded deltas as before (old systems stay as recorded, 7a-R1,
  SD-229): :func:`mismatches` is a **report-only** diagnostic, read after the fold, that lists each mismatching entry
  and changes nothing derived. Its readers are the inspector view and the replay report; it is disclosed at L10.

The comparison runs only where the entry's ``integrates`` names a carrier pending at ``k-1`` (an original ``X``, its
final ``Y``, or a declared rebase of it): a one-request or human-carrier integration, whose carrier is first submitted
in the same entry, has no held carrier and is not compared here.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping

from ssds.ledger.schema import L8I_RULESET, L8KN_RULESET, SYSTEM_RULESET

#: the systems on which the comparison is report-only (SD-264); every other supported system compares strictly
REPORT_ONLY_SYSTEMS = frozenset({SYSTEM_RULESET, L8I_RULESET, L8KN_RULESET})


@dataclass(frozen=True)
class DeltaMismatch:
    """One integration entry whose recorded ``adopted_deltas`` are not its held carrier's final ``Y``'s."""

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


def held_carrier(history: Any, state: Any, integrating: str) -> tuple[str, Any] | None:
    """``(id(X), Y or None)`` for the carrier pending at ``state`` (``k-1``) that ``integrating`` names: ``X``, its
    final ``Y`` (:func:`frames.integration_target` at ``E_{k-1}``) or a rebase of ``X`` declared by then. ``None`` when
    no pending carrier matches. The same resolution as the native replay owners (``unit_cutover``, ``rollback``)."""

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


def mismatch(history: Any, position: int, admission: Mapping[str, Any] | None) -> DeltaMismatch | None:
    """The mismatch of the integration entry at ``position``, if any: its recorded ``adopted_deltas`` against its held
    carrier's final ``Y`` at ``k-1``. Pure: reads the fold, writes nothing derivation reads."""

    from .frames import integration_frame_at
    from .state import State

    if position <= 0 or admission is None or admission["decision"] != "ACCEPT" or not admission.get("integrates"):
        return None
    integrating = admission["integrates"]
    system = history.ruleset(position - 1)["system"]
    recorded = tuple(admission["adopted_deltas"])
    state = State(history, position - 1)
    try:
        carrier = held_carrier(history, state, integrating)
        if carrier is None:
            return None
        original, y = carrier
        if y is None:
            expected: list[dict[str, Any]] = []
            reason = "the carrier has no integration target at k-1"
        else:
            frame = integration_frame_at(history, state.n, y, state.enactment(original))
            expected = carrier_deltas(frame, history.head(state.n))
            reason = "differs from the carrier's final Y"
    except Exception as exc:  # report-only: an unreadable input never stops derivation or its readers
        return DeltaMismatch(position, system, integrating, "", f"not comparable: {type(exc).__name__}", recorded, None)
    if list(recorded) == list(expected):
        return None
    return DeltaMismatch(position, system, integrating, original, reason, recorded, tuple(expected))


def mismatches(history: Any) -> tuple[DeltaMismatch, ...]:
    """SD-264's report-only diagnostic over the folded prefix: every accepted integration entry, admitted under
    ``ssds-rules/1`` to ``/3``, whose recorded membership changes differ from its held carrier's. Read after the fold
    and never by it, so nothing derived changes; memoised per history."""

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


__all__ = ["REPORT_ONLY_SYSTEMS", "DeltaMismatch", "carrier_deltas", "held_carrier", "mismatch", "mismatches"]
