"""Gate-lift plan Stage S round, batch 6 (L4): the rebase, ``HEAD_MOVED``, a rebase's iteration, and the adopting
integration (Manual §5.10 (b), §7.2, §7.4, §7.6, §8.3 steps 2, 4, 7, 9, §9.1, §10.4, §11.5, §18.4-§18.5; catalogue
§7.1-§7.6, §8.3, §8.4, §10.4, §11.5 (3), §18.4).

Governing SSDP version: 7.2.1. Design evidence only (DS-001). The production code never imports this module.

A tree is ``{unit: {line: text}}``. ``merge3`` is §7.2's pinned merge, line-wise per unit: a unit changed on both
sides merges when the changed lines are disjoint and conflicts otherwise. Declaration lines (a unit's ``"decl"``)
conflict whenever changed differently on both sides (§7.2: "a declaration key changed differently on both sides").

Revision 1, after the batch's check (NO-PASS B1-B4): S-11 and S-13 are decided by the accepted texts, and the
cases below show them; S-12 is settled; S-14 is a tension in accepted authority, shown here, for the stakeholder.

* S-11, a rebase is a distinct ``X'`` (catalogue §7.6, §8.3 step 2; Phase F 5e, F33): a record declaring the frame
  of ``X' = (B', C', A')`` names the transformation it rebases, and Admission admits it iff ``tree(C')`` is the
  pinned merge ``merge3(B, B', C)`` and ``A' = A``. ``merge_at_head`` (revision 0's reading, refuted by that text):
  no ``X'`` exists, so every record declaring one is refused. Revision 1's two-move and ``Δ_Σ`` cases ran on
  histories that S-13's rule sends to a new iteration (the re-check's B1); on every rebase §10.4 admits, chaining and
  the direct merge agree and ``Δ_Σ(X') = Δ_Σ(X)``, so L4's chaining and ``Δ_Σ`` checks are defensive there.
* S-12, ``HEAD_MOVED`` is never emitted: a step-9 race absorbs and revalidates; a pending publication halts under
  §22.3 only when an absorption is needed (F39). ``reject_on_move``: refused ``HEAD_MOVED``.
* S-13, a rebase's iteration (Manual §8.3 step 7, §5.10 (b); catalogue §10.4, which the Manual's §10.4 names the
  route's one statement): a conflict, or a head change to one of the candidate's own changed units, is a new
  iteration (the judged content ``W`` changed: ``STALE_RETAINED``); a clean rebase over a change to a unit the
  records only read derives ``REVALIDATE``, the task result's first. ``clean_merge_revalidates`` (revision 0's
  reading, refuted): a clean merge over an own unit only revalidates.
* S-14, the adopting integration: catalogue §18.4 "An ``ABSORB`` enacts at its admission"; only a human's
  disposition stands (F-b, SD-117); a result's ``A`` carries no ``ABSORB`` (gate-lift R32); an integrating request
  carries no new judgment (§11.5 (3)). Every placement of the ``ABSORB`` fails, so no adopting integration is
  realizable as accepted.
"""

from __future__ import annotations

CONFLICT = "CONFLICT"


def merge_unit(base: dict, head: dict, cand: dict):
    out = dict(head)
    for line in set(base) | set(head) | set(cand):
        b, h, c = base.get(line), head.get(line), cand.get(line)
        if c == b:
            continue
        if h == b or h == c:
            if c is None:
                out.pop(line, None)
            else:
                out[line] = c
            continue
        return CONFLICT
    return out


def merge3(base: dict, head: dict, cand: dict):
    out = {}
    for unit in set(base) | set(head) | set(cand):
        m = merge_unit(base.get(unit, {}), head.get(unit, {}), cand.get(unit, {}))
        if m == CONFLICT:
            return CONFLICT
        if m:
            out[unit] = m
    return out


def changed(a: dict, b: dict) -> set:
    return {u for u in set(a) | set(b) if a.get(u) != b.get(u)}


def decl_delta(base: dict, cand: dict) -> dict:
    """``Δ_Σ``: the declaration lines the candidate changes against its base."""

    return {u: cand.get(u, {}).get("decl") for u in set(base) | set(cand)
            if base.get(u, {}).get("decl") != cand.get(u, {}).get("decl")}


# ---------------------------------------------------------------- S-11


def rebase(x: tuple, new_base: dict):
    """``X' = (B', C')`` with ``tree(C') = merge3(B, B', C)`` (catalogue §8.3 step 2), or a new iteration: a conflict
    (K3), or a head change to one of the candidate's own changed units (catalogue §10.4; S-13)."""

    base, cand = x
    merged = merge3(base, new_base, cand)
    if merged == CONFLICT or changed(base, new_base) & changed(base, cand):
        return "NEW_ITERATION"
    return (new_base, merged)


def rebase_frame_record(x: tuple, a: tuple, declared: dict, reading: str = "settled") -> str:
    """Step 2's check of a record declaring the frame of ``X' = (B', C', A')`` that rebases ``X = (B, C)`` with
    adoption set ``a``: ``declared = {base, candidate, adopts}``."""

    if reading == "merge_at_head":
        return "REF_TRANSFORMATION"  # no X' exists: the record names nothing (revision 0)
    pinned = merge3(x[0], declared["base"], x[1])
    if pinned == CONFLICT or declared["candidate"] != pinned or tuple(declared["adopts"]) != tuple(a):
        return "REF_TRANSFORMATION"
    return "ADMIT"


# ---------------------------------------------------------------- S-12


def step9(obs: str, expected: str, pending_publication: bool = False, reading: str = "settled") -> str:
    if obs == expected:
        return "VALIDATE"
    if pending_publication:
        return "HALT_22_3"  # F39: an absorption is needed while the head entry's publication is pending
    return "HEAD_MOVED" if reading == "reject_on_move" else "ABSORB_THEN_REVALIDATE"


# ---------------------------------------------------------------- S-13


def rebase_route(base: dict, head: dict, cand: dict, read_units: set, reading: str = "settled"):
    """A pending candidate's route once the head moved from ``base`` to ``head``; ``read_units``: units its result's
    and review's entries read (before-image or context), beside the units it changes."""

    if merge3(base, head, cand) == CONFLICT:
        return "NEW_ITERATION"
    moved = changed(base, head)
    if reading == "content_equality" and moved & changed(base, cand) and merge3(base, head, cand) == cand:
        return "RECORDS_HOLD"  # the head made the candidate's own change: the merged content equals W
    if moved & changed(base, cand):
        # the judged content W is its content in the merged tree, which the head changed (§5.10 (b), §8.3 step 7)
        return ("REVALIDATE", "TASK_RESULT_FIRST") if reading == "clean_merge_revalidates" else "NEW_ITERATION"
    return ("REVALIDATE", "TASK_RESULT_FIRST") if moved & read_units else "RECORDS_HOLD"


# ---------------------------------------------------------------- S-14


def adopting_integration(placement: str) -> str:
    """An enumeration (an illustration, not evidence beyond its cited texts) of where the ``ABSORB`` of a delta in a
    candidate's ``A`` could be recorded under the accepted texts, and the outcome. ``intake.neutral_auto``'s R0
    disposition is not listed: it covers governance-neutral deltas only, and SD-106 keeps it off and unbuilt."""

    if placement == "human_absorb_first":
        # a records-only ABSORB enacts at its admission (§18.4): the key leaves the quarantine, so at integration
        # the delta is no longer its key's current delta (S-8) and A cannot be kept
        return "REF_TRANSFORMATION"
    if placement == "agent_absorb_with_result":
        return "NOT_STANDING"  # only a human's disposition stands (F-b, SD-117); an implementer has no ABSORB (§12.3)
    if placement == "absorb_with_integration":
        return "NO_NEW_JUDGMENT"  # the integrating request carries none (catalogue §11.5 (3))
    if placement == "no_absorb":
        return "NO_AUTHORITY"  # authority by presence (Manual §18.5), and R32's "A carries no ABSORB"
    raise ValueError(placement)


PLACEMENTS = ("human_absorb_first", "agent_absorb_with_result", "absorb_with_integration", "no_absorb")
