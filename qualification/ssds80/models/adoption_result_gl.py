"""Gate-lift plan Stage S round, batch 4: the adoption set's element form (S-8) and ``INCOMPLETE`` (S-9)
(Manual §7.1, §18.4; catalogue §3.4, §12.3, §13.5, §13.7, §14.4).

Governing SSDP version: 7.2.1. Design evidence only (DS-001). The production code never imports this module.

* S-8 (SD-69, SD-111). An element of ``A`` is Phase F's form ``{absorption, key, value}``: ``key`` the
  ``[unit, field]`` pair, ``value`` the observed value, which Admission checks against the key's current delta
  (``adoption_codes``). ``A`` enters ``id(X)`` as the JCS encoding of its elements sorted by their JCS bytes; two
  elements on one key are refused. The form is kept because a real ledger already holds it: ``ssdp-shadow-2``
  admitted eight adoptions in it at position 2 (Phase F 10d), and an identity form change would change admitted
  transformation identities. A rebase keeps ``A`` (``A' = A``) only while each delta is still the
  current delta of its key at the new head; otherwise the rebase is refused ``REF_TRANSFORMATION`` and the work
  is a new transformation.
* S-9 (SD-67). ``INCOMPLETE`` is a conformance class (catalogue §14.4: a ``HARD`` obligation check failed, a
  required execution is missing, or a required slot is empty without a typed reason, §13.5), never a
  ``TASK_RESULT`` outcome: no role template permits it (§12.3), and schema 1's enumeration drops it. §13.7's "an
  ``INCOMPLETE`` result" is a result whose conformance contains ``INCOMPLETE``: the next iteration within budget,
  beyond it the principal (``COORDINATE``).
"""

from __future__ import annotations

import json

# ---------------------------------------------------------------- S-8


def jcs(x) -> bytes:
    return json.dumps(x, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def element(delta: dict, reading: str = "settled") -> dict:
    """delta: {absorption, key: [unit, field], value}."""
    if reading == "key_value":
        return {"key": delta["key"], "value": delta["value"]}
    if reading == "drop_value":
        return {"absorption": delta["absorption"], "key": list(delta["key"])}
    return {"absorption": delta["absorption"], "key": list(delta["key"]), "value": delta["value"]}


def a_valid(deltas) -> str:
    keys = [tuple(d["key"]) for d in deltas]
    return "ADMIT" if len(keys) == len(set(keys)) else "REF_DELTA"


def a_form(deltas, reading: str = "settled") -> bytes:
    return jcs(sorted((element(d, reading) for d in deltas), key=jcs))


def rebase_keeps(adopted, current_at_new_head: dict) -> str:
    """adopted: deltas of A; current_at_new_head: key tuple -> the absorption of that key's current delta."""
    for d in adopted:
        if current_at_new_head.get(tuple(d["key"])) != d["absorption"]:
            return "REF_TRANSFORMATION"
    return "A_KEPT"


# ---------------------------------------------------------------- S-9

TEMPLATES = {  # catalogue §12.3
    "implementer": {"COMPLETE", "PARTIAL", "BLOCKED", "INFEASIBLE"},
    "investigator": {"FOUND", "NONE_FOUND", "INCONCLUSIVE"},
    "principal": {"COMPLETE", "BLOCKED"},
}


def result_outcome(role: str, outcome: str, reading: str = "settled") -> str:
    allowed = set(TEMPLATES[role])
    if reading == "role_outcome" and role == "implementer":
        allowed.add("INCOMPLETE")
    return "ADMIT" if outcome in allowed else "AUTH_ROLE_KIND"


def conformance(hard_obligation_failed: bool, required_execution_missing: bool, empty_required_slot: bool,
                reading: str = "settled"):
    classes = set()
    missing = required_execution_missing and reading != "execution_ignored"
    if hard_obligation_failed or missing or empty_required_slot:
        classes.add("INCOMPLETE")
    return classes or {"CLEAN"}


def route(classes, iteration: int, budget: int) -> str:
    if "INCOMPLETE" in classes:
        return "NEXT_ITERATION" if iteration < budget else "COORDINATE"
    if classes == {"CLEAN"}:
        return "REVIEW_READY"
    return "OTHER"
