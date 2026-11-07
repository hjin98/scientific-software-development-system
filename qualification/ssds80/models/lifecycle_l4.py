"""Gate-lift plan §4.6, L4m model 1: the pending candidate's lifecycle under I1-I4 of the integration design.

Governing SSDP version: 7.2.1. Design evidence only (DS-001). The production code never imports this module.

A pending candidate ``X`` of an item obligation ``o`` (its result ``x`` admitted, not integrated) meets head moves,
contract amendments, re-attestations, reviews, prospective acceptances, key retirements and refused integration
attempts. ``derive`` states, for one state and one reading, which obligations are derived about ``X`` and whether each
is ``READY`` (with its holder) or ``WAITING`` (and on what), and the item's own route. ``admissible`` is the
Admission-side oracle: whether some answer to a ready obligation passes the catalogue's checks (§8.3 steps 2, 3, 6
and 7), written from those checks and not from ``derive``. ``strands`` explores every event sequence up to a depth and
returns each reachable state where a ready obligation has no admissible answer, or a wait has no route (§10.3).

Readings:
* ``settled``: gate-lift plan §4.6 (R39-R49) over the accepted design (SD-164 to SD-171).
* ``no_conflict_end`` (refuted, L4 check B6): a merge conflict is not end 3a, since it has no structural findings.
* ``reviewer_holds_revalidate`` (refuted, R44; catalogue §12.3): a result's ``REVALIDATE`` goes to a fresh reviewer.
* ``no_plan_wait`` (refuted, design check B6; SD-52): ``REVALIDATE(x)`` is ready under an uncovered loosening.
* ``end5_late`` (refuted, I1 end 5): an out-of-scope tightening derives ``REVALIDATE(x)`` instead of ending ``X``.
* ``freeze_ready`` (refuted, design check B1): a freeze leaves ``REVIEW(X)`` ready.
* ``x2_counts`` (refuted, I3): a re-attestation counts as an iteration of ``o``.
* ``built_pending`` (refuted, I1's waits; design N4): any ``INCOMPLETE`` ends ``X``, as the built ``pending`` does.

What it can discriminate: whether the derivation rules leave a ready obligation unanswerable or a wait unrouted, and
whether each end fires at its event. What it cannot: unit structure, merges, roles, acting records, evidence
semantics or any production consumer (those are L4a-L4e's tests). Its oracle is the author's reading of §8.3, so a
misreading shared by the oracle and ``derive`` would agree on both sides; the same-family check and Review check that.
"""

from __future__ import annotations

from dataclasses import dataclass, replace

BUDGET = 3
BOUNDED_WAITS = {"gated (bounded at L7)", "frame evidence (bounded at L5)"}  # accepted waits whose bound is a build step


@dataclass(frozen=True)
class State:
    end: str | None = None           # the latched end, or None while pending
    route: str | None = None         # the item's route after an end: ITERATE or COORDINATE
    current: int = 0                 # index of X's current result (0 = x, 1 = x2, ...)
    stale: str | None = None         # None, "restorable" or "prerequisite" (re-attestation cannot restore it)
    review: str = "none"             # "none", "pass", "pass_stale", "refused"
    review_names: int = 0            # which result the review's record entry names
    frame: str = "ok"                # "ok", "freeze", "conflict" (only under no_conflict_end)
    contract: str = "r0"             # "r0", "r1" (covered tightening), "loose_uncovered", "loose_covered"
    scope_ok: bool = True
    evidence: str = "ok"             # "ok", "missing_frame"
    iterations: int = 1              # admitted results bound to o; x is the first


def _end(s: State, why: str, coordinate: bool = False) -> State:
    if s.end is not None:
        return s
    route = "COORDINATE" if coordinate or s.iterations >= BUDGET else "ITERATE"
    return replace(s, end=why, route=route)


# ---------------------------------------------------------------- derivation (the rules under test)


def derive(s: State, reading: str = "settled") -> tuple[dict, str]:
    """(obligations about X: name -> ("READY", holder) or ("WAITING", on), the item's route)."""

    obs: dict = {}
    if s.end is not None:
        if s.review == "refused":
            obs["REVIEW(X)"] = ("REFUSED", None)  # §10.4: a standing adverse answer stays derived (R47)
        return obs, s.route or "ITERATE"
    if s.frame == "freeze" and reading != "freeze_ready":
        obs["ADJUDICATE(c)"] = ("READY", "OWNER")
        if s.review == "none":
            obs["REVIEW(X)"] = ("WAITING", "ADJUDICATE(c)")
        if s.stale:
            obs["REVALIDATE(x)"] = ("WAITING", "ADJUDICATE(c)")
        return obs, "WAITING pending-candidate"
    if s.stale:
        if s.stale == "prerequisite":
            obs["ACCEPT(prerequisite)"] = ("READY", "HUMAN")
            obs["REVALIDATE(x)"] = ("WAITING", "ACCEPT(prerequisite)")
        elif s.contract == "loose_uncovered" and reading != "no_plan_wait":
            obs["PLAN_ACCEPT"] = ("READY", "HUMAN")
            obs["REVALIDATE(x)"] = ("WAITING", "PLAN_ACCEPT")
        else:
            holder = "REVIEWER" if reading == "reviewer_holds_revalidate" else "IMPLEMENTER"
            obs["REVALIDATE(x)"] = ("READY", holder)
        if s.review == "none":
            obs["REVIEW(X)"] = ("WAITING", "REVALIDATE(x)")
        elif s.review in ("pass", "pass_stale"):
            obs["REVALIDATE(review)"] = ("WAITING", "REVALIDATE(x)")
        return obs, "WAITING pending-candidate"
    if s.evidence == "missing_frame":
        if s.review == "none":
            obs["REVIEW(X)"] = ("WAITING", "frame evidence (bounded at L5)")
        return obs, "WAITING pending-candidate"
    if s.review == "none":
        obs["REVIEW(X)"] = ("READY", "REVIEWER")
    elif s.review == "pass_stale" or (s.review == "pass" and s.review_names != s.current):
        obs["REVALIDATE(review)"] = ("READY", "REVIEWER")
    else:
        obs["INTEGRATE(X)"] = ("WAITING", "gated (bounded at L7)")
    return obs, "WAITING pending-candidate"


# ---------------------------------------------------------------- the Admission-side oracle (§8.3)


def admissible(s: State, name: str, holder: str) -> bool:
    """Whether some answer to a ready obligation passes Admission, read from §8.3, not from ``derive``."""

    frame_exists = s.frame == "ok"           # step 6: a frame record is current only in an existing D_n[X]
    if name == "REVIEW(X)":                  # a review in frame X naming the current result in its record entry
        return holder == "REVIEWER" and frame_exists and not s.stale and s.evidence == "ok"
    if name == "REVALIDATE(review)":         # a re-review naming the current result
        return holder == "REVIEWER" and frame_exists and not s.stale
    if name == "REVALIDATE(x)":              # a re-attestation x2: the same X, by its implementer (§12.3)
        return (holder == "IMPLEMENTER" and frame_exists and s.scope_ok              # step 3's write scope (R40)
                and s.contract in ("r0", "r1", "loose_covered")                       # an accepted contract (SD-52)
                and s.stale == "restorable")                                          # it restores what went stale
    return name in ("ADJUDICATE(c)", "PLAN_ACCEPT", "ACCEPT(prerequisite)")         # a human or owner decision


def _waits_routed(obs: dict) -> bool:
    """Every wait reaches, through a chain of waits, a ready obligation or an accepted bounded wait (§10.3)."""

    for name, (status, on) in obs.items():
        seen = {name}
        while status == "WAITING" and on not in BOUNDED_WAITS:
            if on in seen or on not in obs:
                return False
            seen.add(on)
            status, on = obs[on]
        if status not in ("READY", "WAITING", "REFUSED"):
            return False
    return True


def stranded(s: State, reading: str = "settled") -> bool:
    obs, route = derive(s, reading)
    if s.end is None and s.stale and "REVALIDATE(x)" not in obs:
        return True                          # a non-current result X depends on, with no route
    if not _waits_routed(obs):
        return True
    return any(status == "READY" and not admissible(s, name, holder) for name, (status, holder) in obs.items())


# ---------------------------------------------------------------- events


def apply(s: State, event: str, reading: str = "settled") -> State | None:
    """The state after ``event``, or None where it cannot happen."""

    if s.end is not None:
        return None
    obs, _ = derive(s, reading)
    if event == "unrelated":
        return s
    if event == "context":                    # a context or validity entry falls; the review's too
        return replace(s, stale=s.stale or "restorable",
                       review="pass_stale" if s.review == "pass" else s.review)
    if event == "context_review_only":
        return replace(s, review="pass_stale") if s.review == "pass" else None
    if event == "own_unit":
        return _end(s, "3 own-unit move")
    if event in ("conflict", "anchor_line", "ungoverned_conflict"):
        if reading == "no_conflict_end" and event != "anchor_line":
            return replace(s, frame="conflict")
        return _end(s, "3a no frame")
    if event == "ill_forming":
        return _end(s, "3a no frame")
    if event == "freeze":
        return replace(s, frame="freeze") if s.frame == "ok" else None
    if event == "unfreeze":
        return replace(s, frame="ok") if s.frame == "freeze" else None
    if event == "revoke":
        return _end(s, "3a no frame (REVOKED)") if s.frame == "freeze" else None
    if event == "tighten_in_scope":
        return replace(s, contract="r1", stale=s.stale or "restorable")
    if event == "tighten_out_of_scope":
        if reading == "end5_late":
            return replace(s, contract="r1", scope_ok=False, stale=s.stale or "restorable")
        return _end(s, "5 out of scope")
    if event == "loosen":
        return replace(s, contract="loose_uncovered", stale=s.stale or "restorable")
    if event == "plan_accept":
        return replace(s, contract="loose_covered") if s.contract == "loose_uncovered" else None
    if event == "r2":
        return _end(s, "6 gone")
    if event == "prerequisite_invalid":
        return replace(s, stale="prerequisite")
    if event == "prerequisite_restored":
        return replace(s, stale="restorable") if s.stale == "prerequisite" else None
    if event == "evidence_missing":
        if reading == "built_pending":
            return _end(s, "built: INCOMPLETE")
        return replace(s, evidence="missing_frame")
    if event == "reattest_clean":
        if obs.get("REVALIDATE(x)", ("",))[0] != "READY":
            return None
        return replace(s, current=s.current + 1, stale=None,
                       iterations=s.iterations + (1 if reading == "x2_counts" else 0))
    if event == "reattest_unclean":
        return _end(s, "4 result not COMPLETE") if obs.get("REVALIDATE(x)", ("",))[0] == "READY" else None
    if event == "review_pass":
        if obs.get("REVIEW(X)", ("",))[0] == "READY" or obs.get("REVALIDATE(review)", ("",))[0] == "READY":
            return replace(s, review="pass", review_names=s.current)
        return None
    if event == "review_adverse":
        if obs.get("REVIEW(X)", ("",))[0] == "READY":
            return _end(replace(s, review="refused"), "4 adverse review")
        return None
    if event == "adverse_acceptance":
        return _end(s, "4 adverse prospective acceptance", coordinate=True)  # R39: §10.2's COORDINATE(plan)
    if event == "key_retired":
        return _end(s, "8 unbindable")
    if event == "integrate_attempt":
        return s                              # refused gated until L7: a wait, not a state change
    raise ValueError(event)


EVENTS = ("unrelated", "context", "context_review_only", "own_unit", "conflict", "anchor_line", "ungoverned_conflict",
          "ill_forming", "freeze", "unfreeze", "revoke", "tighten_in_scope", "tighten_out_of_scope", "loosen",
          "plan_accept", "r2", "prerequisite_invalid", "prerequisite_restored", "evidence_missing", "reattest_clean",
          "reattest_unclean", "review_pass", "review_adverse", "adverse_acceptance", "key_retired",
          "integrate_attempt")


def reachable(depth: int = 6, reading: str = "settled") -> set[State]:
    seen = {State()}
    frontier = {State()}
    for _ in range(depth):
        nxt = set()
        for s in frontier:
            for e in EVENTS:
                t = apply(s, e, reading)
                if t is not None and t not in seen:
                    nxt.add(t)
        seen |= nxt
        frontier = nxt
    return seen


def strands(depth: int = 6, reading: str = "settled") -> list[State]:
    return sorted((s for s in reachable(depth, reading) if stranded(s, reading)), key=repr)


def run(events, reading: str = "settled"):
    """(derived obligations, item route, end) after ``events`` from the initial state; None where one cannot happen."""

    s = State()
    for e in events:
        s = apply(s, e, reading)
        if s is None:
            return None
    obs, route = derive(s, reading)
    return obs, route, s.end
