"""Gate-lift plan Stage S round, batch 6 (L4): the rebase, ``HEAD_MOVED``, a rebase's iteration, and the adopting
integration (Manual §7.2, §7.4, §7.6, §8.2, §8.3 steps 2, 4, 9, §9.1, §10.4, §11.5; catalogue §7.1-§7.6, §8.3,
§8.4, §10.4, §11.5 (3), §18.4-§18.5).

Governing SSDP version: 7.2.1. Design evidence only (DS-001). The production code never imports this module.

A tree is ``{unit: {line: text}}``; a declaration key is a unit's ``"decl"`` line. ``merge3`` is §7.2's pinned
merge, line-wise per unit: a unit changed on both sides merges when the changed lines are disjoint, and conflicts
otherwise (a declaration line changed differently on both sides always conflicts).

* S-11, what a rebase is. ``settled``: a machinery rebase is Admission's own merge at the head it validates on:
  ``X`` integrates as ``M_n(X) = merge3(B, T_n, C)`` (§7.2, §7.6 "admits exactly ``M_n(X)``"; Manual §8.2 "each
  request is validated against the head it is appended on"; §9.1 "never rejected outright"); ``X'`` is ``X`` read
  at the new head, the same task and enactment (§7.6), and a frame record counts there only where every entry
  holds in its role (F33). A ``C'`` the Dispatcher materialized would be the same tree, since
  ``merge3(B, B', C)`` at ``B' = T_n`` is ``M_n(X)``. ``dispatcher_rebase``: the request waits for a
  Dispatcher-made ``C'`` and a record declaring the rebase frame (catalogue §8.3 step 2's form), which no step
  builds.
* S-12, ``HEAD_MOVED``. ``settled``: never emitted, a reserved member of §8.4's closed list, as ``CYCLE_WARRANT``:
  a step-9 race absorbs and revalidates; a stale base integrates by the merge at the head; a pending publication
  halts under §22.3. ``reject_on_move``: a request whose base or observed head moved is refused ``HEAD_MOVED``.
* S-13, a rebase's iteration. ``settled`` (Manual §11.5, §7.2; catalogue §7.3's output row): a conflict is a new
  iteration (K3); a clean merge re-derives conformance, and a record whose entries no longer hold in the new frame
  is not current, so its ``REVALIDATE`` is derived, the task result's first (catalogue §10.4) — a unit changed on
  both sides that merges cleanly is judged at its merged revision. ``own_unit_is_new_iteration`` (catalogue §10.4
  read alone): any change at the head to one of the candidate's own changed units is a new iteration, even when it
  merges cleanly.
* S-14, the adopting integration. ``settled``: an integrating request whose ``X`` adopts (``A ≠ ∅``) carries
  ``adopted_deltas = A`` (catalogue §8.1) and no record (§11.5 (3)); each element is still its key's current delta
  at the head (S-8, else ``REF_TRANSFORMATION``) and has a standing attested human ``ABSORB`` already admitted
  (S-2: "only an attested human's ``ABSORB`` stands"; §18.5), else ``REF_ADOPTION``; step 4 (a) then adopts.
  ``absorb_in_request``: the agent-bound integration request carries its own ``ABSORB``. ``result_a_suffices``:
  the result's ``A`` adopts with no human ``ABSORB``.
"""

from __future__ import annotations

# ---------------------------------------------------------------- the pinned merge (§7.2)

CONFLICT = "CONFLICT"


def merge_unit(base: dict, head: dict, cand: dict):
    out = dict(head)
    for line in set(base) | set(head) | set(cand):
        b, h, c = base.get(line), head.get(line), cand.get(line)
        if c == b:
            continue  # the candidate left it: the head's
        if h == b or h == c:
            if c is None:
                out.pop(line, None)
            else:
                out[line] = c
            continue
        return CONFLICT  # both sides changed the same line differently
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


# ---------------------------------------------------------------- S-11 and S-12


def integrate(base: dict, head: dict, cand: dict, c_prime_recorded: bool = False, reading: str = "settled"):
    """An integrating request for ``X = (B, C)`` validated at head ``T_n`` (``head``)."""

    if reading == "dispatcher_rebase" and base != head and not c_prime_recorded:
        return "WAIT_FOR_C_PRIME"
    if reading == "reject_on_move" and base != head:
        return "HEAD_MOVED"
    merged = merge3(base, head, cand)
    if merged == CONFLICT:
        return "NEW_ITERATION"  # no frame (§7.4), K3
    return ("INTEGRATE", tuple(sorted((u, tuple(sorted(v.items()))) for u, v in merged.items())))


def c_prime(base: dict, new_base: dict, cand: dict):
    """A materialized rebase: ``tree(C') = merge3(B, B', C)`` (catalogue §8.3 step 2)."""

    return merge3(base, new_base, cand)


def step9(obs: str, expected: str, pending_publication: bool = False, reading: str = "settled") -> str:
    if pending_publication:
        return "HALT_22_3"
    if obs != expected:
        return "HEAD_MOVED" if reading == "reject_on_move" else "ABSORB_THEN_REVALIDATE"
    return "VALIDATE"


# ---------------------------------------------------------------- S-13


def rebase_route(base: dict, head: dict, cand: dict, record_basis: dict, reading: str = "settled"):
    """The route of a pending candidate whose head moved from ``base`` to ``head``. ``record_basis``: the units (and
    their revisions) the candidate's result and review entries name, as ``{unit: content}`` in the frame they
    were made in."""

    merged = merge3(base, head, cand)
    if merged == CONFLICT:
        return "NEW_ITERATION"
    own = changed(base, cand)
    if reading == "own_unit_is_new_iteration" and own & changed(base, head):
        return "NEW_ITERATION"
    stale = {u for u, content in record_basis.items() if merged.get(u) != content}
    return ("REVALIDATE", "TASK_RESULT_FIRST") if stale else "RECORDS_HOLD"


# ---------------------------------------------------------------- S-14


def adopting_integration(elements, current: dict, standing_absorb: set, request_absorb: bool = False,
                         reading: str = "settled") -> str:
    """elements: [(absorption, key)]; current: key -> its current delta's absorption at the head;
    standing_absorb: the deltas a standing attested human ABSORB names; request_absorb: the integration request
    carries its own (agent-bound) ABSORB."""

    for absorption, key in elements:
        if current.get(key) != absorption:
            return "REF_TRANSFORMATION"  # S-8: A' = A only while each delta is current
    if reading == "result_a_suffices":
        return "ADOPT"
    if reading == "absorb_in_request" and request_absorb:
        return "ADOPT"
    if request_absorb:
        return "AUTH_ROLE_KIND"  # an agent's ABSORB in an integration request: no new judgment (§11.5 (3)), S-2
    if all((absorption, key) in standing_absorb for absorption, key in elements):
        return "ADOPT"
    return "REF_ADOPTION"
