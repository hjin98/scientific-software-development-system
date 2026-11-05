"""Gate-lift plan Stage S round, batch 3: external units (S-6, S-7) (Manual §20.1-§20.4; Phase G GR36-GR40).

Governing SSDP version: 7.2.1. Design evidence only (DS-001). The production code never imports this module.

* S-6 was routed to a Manual amendment (Q-L4; genesis contents are Manual §19.9 D3): this is its design input,
  not a register row. Superseded: A11 (SD-138) settled it, and G2 revision 6's rows and `a11_model.py` point 3 carry
  the current behavior (a link failure is recorded as `NOT_ACCEPTED`, never submitted as nothing). Kept as history. The repository-to-ledger link (SD-128's fallback; GR37). A ledger's genesis declares the identities of
  the product repository it governs (``repository``: exact locator strings). A consultation of a git pin
  proceeds only when the pin's ``git`` is one of the consulted ledger's declared identities; otherwise the
  Dispatcher submits nothing (as for a wrong genesis digest, GR37). An ``ACCEPTED`` or ``NOT_ACCEPTED``
  consultation records the matched identity in ``repository``, and Admission refuses one whose ``repository``
  is not the local pin's ``git`` (``REF_TARGET``). A consulted ledger declaring none can be consulted only to
  ``UNQUALIFIED``, ``FORK``, ``ROLLBACK`` or ``RETIRED`` (outcomes that read no subject), never to an import's
  basis. The commit alone is not the link: a fork's ledger can hold the same commit.
* S-7, the ledger-held triggers. ``RECONSULT(e)`` (Dispatcher, advisory) is derived for an ``EXTERNAL`` unit
  with a git pin while no consultation of its current triple stands, or the latest standing one is
  ``UNQUALIFIED``, or (only where policy sets ``external.reconsult_after``) it is older than that many local
  positions. The consultation gains ``newer``: the consulted ledger's current accepted triple for the subject the
  pin maps to, when it differs from ``of``. A standing consultation with ``newer`` derives the advisory
  ``NEWER_EXTERNAL(e)`` (principal; never a block), discharged by a pin change or a later consultation without
  ``newer``.
"""

from __future__ import annotations

# ---------------------------------------------------------------- S-6 the link


def dispatcher_link(pin_git: str, declared, reading: str = "settled") -> str:
    """Before submitting: 'PROCEED' or 'WRONG_REPOSITORY'. declared: the consulted genesis's identities."""
    if reading == "commit_only":
        return "PROCEED"
    return "PROCEED" if pin_git in set(declared or ()) else "WRONG_REPOSITORY"


def outcome_needs_link(outcome: str) -> bool:
    return outcome in ("ACCEPTED", "NOT_ACCEPTED")


def admit_consultation(pin_git: str, rec: dict, reading: str = "settled") -> str:
    """Admission's link check on the consultation record."""
    if outcome_needs_link(rec["outcome"]):
        if reading == "commit_only":
            return "ADMIT"
        if rec.get("repository") != pin_git:
            return "REF_TARGET"
    elif "repository" in rec:
        return "SCHEMA_RECORD"
    return "ADMIT"


# ---------------------------------------------------------------- S-7 RECONSULT


def reconsult(consultations, n: int, after=None, reading: str = "settled") -> bool:
    """consultations: standing ones of the current triple, [{outcome, position}]."""
    if not consultations:
        return True
    latest = max(consultations, key=lambda c: c["position"])
    if latest["outcome"] == "UNQUALIFIED":
        return True
    if reading == "wall_clock":
        return False  # a time trigger reads no ledger fact; unrecorded variation (SD-87)
    if after is not None and n - latest["position"] >= after:
        return True
    return False


# ---------------------------------------------------------------- S-7 the newer-revision obligation


def newer_field(of, current_accepted):
    """What the consultation records: the consulted ledger's current accepted triple when it differs."""
    if of is None or current_accepted is None or current_accepted == of:
        return None
    return current_accepted


def newer_external(consultations, pinned_rev: str, answered_keys=frozenset(), reading: str = "settled"):
    """consultations: standing, of the unit's current triple. answered_keys: keys named by admitted
    COORDINATION_DECISIONs (the first one answers it, Manual §15.5). Returns None or the advisory decision."""
    if not consultations:
        return None
    latest = max(consultations, key=lambda c: c["position"])
    nw = latest.get("newer")
    if nw is None or nw[2] == pinned_rev:
        return None
    key = ("NEWER_EXTERNAL", nw)
    if key in answered_keys and reading != "latches":
        return None
    return {"kind": "COORDINATE", "key": key, "holder": "principal or human", "blocks": False,
            "outcomes": ("AMEND", "DECLINE", "ESCALATE")}
