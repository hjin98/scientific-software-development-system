"""Gate-lift plan L1a, gap G1: the closed vocabulary of a slot's `NONE` reason (Manual §13.5; reading E27; the
G2 workplan's §13.5 S-10 row: `PEM_UNAVAILABLE` "a closed enumeration member at L1"), and reading R1's content
reference.

Governing SSDP version: 7.2.1. Design evidence only (DS-001). The production code never imports this module.

* A filled slot holds a typed value, ``{"none": <reason>}`` or ``{"ref": <content reference>}`` (E27). A missing,
  null or empty value is empty, so an unanswered part is a gap (`INCOMPLETE`), never a `NONE` (SSDP 7.2.1: report
  each unanswered part as a gap, never as none).
* The proposed reasons: `NONE_FOUND` (examined, nothing found), `NONE_MADE` (no such act was made: no deviation,
  choice, selection or delegation), `NOT_APPLICABLE` (the slot is owed but its subject does not apply, as §13.3's
  `o1_content` for an `AUTHOR` item that is not scientific software). The three memory slots take only
  `PEM_UNAVAILABLE` (S-10 item 7), and no other slot takes it.
* A `NONE` may carry an optional ``because``, a content reference to its rationale. A ``none``/``ref`` object with
  any other member is refused, never read as a typed value. Reasons match exactly, case included.
* R1: the content reference is catalogue §3.2's ``{store, digest, media_type, locator?}`` (schema 1's envelope
  ``refs`` predicate).
"""

from __future__ import annotations

import re

MEMORY_SLOTS = frozenset({"pem_activation", "historical_applicability", "closeout_learning"})
GENERAL_REASONS = frozenset({"NONE_FOUND", "NONE_MADE", "NOT_APPLICABLE"})
DIGEST = re.compile(r"^sha256:[0-9a-f]{64}$")


def none_reason_ok(slot: str, reason, reading: str = "settled") -> bool:
    if not isinstance(reason, str) or not reason:
        return False
    if reading == "open_token":  # E27's interim: any non-empty token until a vocabulary is adopted
        return True
    if reading == "pem_anywhere":
        return reason in GENERAL_REASONS | {"PEM_UNAVAILABLE"}
    if reading == "general_set_on_memory":
        return reason in GENERAL_REASONS | ({"PEM_UNAVAILABLE"} if slot in MEMORY_SLOTS else set())
    return reason == "PEM_UNAVAILABLE" if slot in MEMORY_SLOTS else reason in GENERAL_REASONS


STORES = frozenset({"LEDGER", "REPO", "HOME", "RUNNER"})
TOKEN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._/+:-]*$")


def content_ref(ref, reading: str = "settled") -> bool:
    """Catalogue §3.2's content reference."""
    if reading == "ref_string":  # the E27 code today: any non-empty string
        return isinstance(ref, str) and bool(ref)
    if reading == "digest_only":  # revision 15's R1: schema 1's content_ref target {digest}
        return isinstance(ref, dict) and set(ref) == {"digest"} and bool(DIGEST.match(str(ref["digest"])))
    if not isinstance(ref, dict) or not {"store", "digest", "media_type"} <= set(ref) \
            or not set(ref) <= {"store", "digest", "media_type", "locator"}:
        return False
    return (ref["store"] in STORES and isinstance(ref["digest"], str) and bool(DIGEST.match(ref["digest"]))
            and isinstance(ref["media_type"], str) and bool(TOKEN.match(ref["media_type"]))
            and ("locator" not in ref or (isinstance(ref["locator"], str) and bool(TOKEN.match(ref["locator"])))))


def filled(slot: str, value, reading: str = "settled") -> bool:
    """A slot value counts as filled: a typed value, a closed NONE, or a content reference."""
    if isinstance(value, dict) and ("none" in value or "ref" in value) and reading != "extra_member_typed":
        if set(value) <= {"none", "because"} and "none" in value:
            return none_reason_ok(slot, value["none"], reading) and (
                "because" not in value or content_ref(value["because"], reading))
        if set(value) == {"ref"}:
            return content_ref(value["ref"], reading)
        return False
    if isinstance(value, dict) and set(value) == {"none"}:
        return none_reason_ok(slot, value["none"], reading)
    if isinstance(value, dict) and set(value) == {"ref"}:
        return content_ref(value["ref"], reading)
    return value not in (None, "", [], {})
