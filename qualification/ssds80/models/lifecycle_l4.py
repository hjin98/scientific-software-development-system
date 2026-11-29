"""Gate-lift plan §4.6, L4m model 1: the pending candidate's lifecycle under I1-I4 of the integration design.

Governing SSDP version: 7.2.1. Design evidence only (DS-001). The production code never imports this module.

A pending candidate ``X`` of an item obligation ``o`` (its result ``x`` admitted, not integrated) meets head moves,
contract amendments, re-attestations, reviews (passing, and adverse ones arriving from tasks in flight at any time,
since adverse judgments are never-lost, §8.3 step 6, §10.4), prospective acceptances, key retirements, investigator
results and refused integration attempts. ``derive`` states, for one state and one reading, which obligations are
derived about ``X`` and whether each is ``READY`` (with its holder) or ``WAITING`` (and on what), and the item's own
route. The Admission-side oracle (``admissible``, ``stranded``) is written from catalogue §8.3, §10.3, §11.2 and
§13.4, not from ``derive``; for plan coverage it reads its own record of the amendments since the last plan
acceptance (``amended``), never ``derive``'s contract label. ``strands`` explores every event sequence up to a depth
and returns each reachable state where:
* a pending ``X`` has no derived obligation at all;
* ``X``'s current result, or a review of ``X``, is non-current with no ``REVALIDATE`` derived for it (§10.3);
* an unanswered ``REVIEW(X)`` is not derived;
* a ready obligation has no admissible answer;
* a wait does not reach, through a chain of waits, a ready obligation or an accepted bounded wait.

Readings:
* ``settled``: gate-lift plan §4.6 (R39-R49) over the accepted design (SD-164 to SD-171).
* ``no_conflict_end`` (refuted, L4 check B6): a merge conflict is not end 3a, since it has no structural findings.
* ``reviewer_holds_revalidate`` (refuted, R44; catalogue §12.3): a result's ``REVALIDATE`` goes to a fresh reviewer.
* ``no_plan_wait`` (refuted, design check B6; SD-52): ``REVALIDATE(x)`` is ready under an uncovered loosening.
* ``tighten_covers`` (refuted, catalogue §13.4, §11.2; L4m check B2): a tightening of an uncovered loosening counts as
  covered.
* ``end5_late`` (refuted, I1 end 5): an out-of-scope tightening derives ``REVALIDATE(x)`` instead of ending ``X``.
* ``freeze_ready`` (refuted, design check B1): a freeze leaves ``REVIEW(X)`` ready.
* ``x2_counts`` (refuted, I3): a re-attestation counts as an iteration of ``o``.
* ``built_pending`` (refuted, I1's waits; design N4): any ``INCOMPLETE`` ends ``X``, as the built ``pending`` does.
* ``end4_state`` (refuted, R48): end 4 is a state, so relief of the adverse review revives ``X``.
* ``no_end9`` (refuted, SD-268 (b); design I1 end 9): a support failure leaves ``X`` pending, as before end 9 was built
  (SC-F-REBASE-REVIEW-1's strand, and the frozen systems' as built).
* ``end9_state`` (refuted, design I1 end 9 "a latch, as end 3"): a later head restoring the judged content revives ``X``.
* ``end9_under_freeze`` (refuted, design I1 end 9 "``D_k[X]`` exists", C19; the end 9 build check's mutant ``mb``):
  end 9 is read under a live freeze.
* ``end9_before_8`` (refuted against the precedence of design revision 18, accepted by SD-278; the build check's mutant ``ma``):
  end 9 is read after ends 3, 3a and 5 but before 8 and 4.
* ``end9_first`` (refuted against that precedence): end 9 is read before every end read with a frame.
* ``sees_reverted_move`` (refuted, design I1 end 3, revision 18, accepted by SD-278: "Since I2's predicate compares
  that head with ``tree(B)``, a move reverted before the lift is not seen"): an own-unit move admitted under a live
  freeze and reverted before the lift is still read at the lift, as end 3.

End 9 (design revision 18; SD-268 (b)): ``support_fails`` is an admitted head at which the judged content moved
without an own-unit move (the support check, SD-268 (a), fails: a carve of ``X``'s bytes into a unit of another kind,
a same-key integration in its scope). It ends ``X`` with the ordinary next iteration, a latch; under a live freeze it
is not read, and at the lift the ends are read at that head in order. ``tie_<end>`` is one admitted head at which
another end's condition and end 9's both hold; the precedence (accepted, SD-278: end 9 read last, after 3a, 3, 5, 8 and 4)
records the other end. An own-unit move under a live freeze is held and read at the lift, as built
(``PendingReading._end_at`` reads end 3 only where a frame exists), and as I1's end 3 states it (revision 18, accepted
by SD-278): end 3 is read at the first head after the lift where ``D_n[X]`` exists, before end 9. Since I2's predicate
compares that head with ``tree(B)``, a move reverted before the lift (``own_unit_reverted``) is not seen: the lift
reads no end 3, and end 9 still fires there where the support check fails.

What it can discriminate: whether the derivation rules leave a pending candidate, a ready obligation or a non-current
judgment without a route, and whether each end fires at its event with its route. What it cannot: unit structure,
merges, roles, acting records, evidence semantics, partitions, the ``REVALIDATE`` budget or any production consumer
(those are L4a-L4e's tests). Its oracle is the author's reading of §8.3, so a misreading shared with ``derive`` on a
field both read would agree on both sides; the same-family check and Review check that.
"""

from __future__ import annotations

from dataclasses import dataclass, replace

BUDGET = 3
BOUNDED_WAITS = {"gated (bounded at L7)", "frame evidence (bounded at L5)"}  # accepted waits whose bound is a build step


@dataclass(frozen=True)
class State:
    end: str | None = None           # the latched end, or None while pending
    route: str | None = None         # the item's route after an end: ITERATE or COORDINATE
    stale: str | None = None         # X's current result: None, "restorable" or "prerequisite"
    review: str = "none"             # "none", "pass", "refused"
    review_current: bool = True      # a passing review's record entry names the current result, and its entries hold
    frame: str = "ok"                # "ok", "freeze", "conflict" (only under no_conflict_end)
    contract: str = "r0"             # derive's label: "r0", "r1", "loose_uncovered", "loose_covered"
    amended: frozenset = frozenset() # the oracle's record: amendment kinds ("T", "L") since the last plan acceptance
    scope_ok: bool = True
    evidence: str = "ok"             # "ok", "missing_frame"
    iterations: int = 1              # admitted results bound to o; x is the first
    relieved: bool = False           # an adverse review was relieved after the end
    support: bool = True             # SD-268 (a)'s support check holds at the head (I1 end 9 reads its failure)
    own_moved: bool = False          # an own unit differs from tree(B) at a head with no frame (a live freeze): I2's
                                     # predicate, read at the lift


END9 = "9 judged content moved"
#: the order in which the ends read with a frame are read at one admitted head (design revision 18, accepted by SD-278), by reading
ORDERS = {"end9_before_8": ("3", "5", "9", "8", "4"), "end9_first": ("9", "3", "5", "8", "4")}
SETTLED_ORDER = ("3", "5", "8", "4", "9")
#: tie_<event>: the other end at the same head as a support failure (its label, and whether it coordinates)
TIES = {"tie_own_unit": ("3 own-unit move", False), "tie_out_of_scope": ("5 out of scope", False),
        "tie_key_retired": ("8 unbindable", False),
        "tie_adverse_acceptance": ("4 adverse prospective acceptance", True),
        "tie_adverse_review": ("4 adverse review", False)}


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
    blocker = None                                 # what X's review and integration wait on, by precedence
    if s.frame == "freeze" and reading != "freeze_ready":
        obs["ADJUDICATE(c)"] = ("READY", "OWNER")
        blocker = "ADJUDICATE(c)"
        if s.stale:
            obs["REVALIDATE(x)"] = ("WAITING", "ADJUDICATE(c)")
    elif s.stale:
        if s.stale == "prerequisite":
            obs["ACCEPT(prerequisite)"] = ("READY", "HUMAN")
            obs["REVALIDATE(x)"] = ("WAITING", "ACCEPT(prerequisite)")
        elif s.contract == "loose_uncovered" and reading != "no_plan_wait":
            obs["PLAN_ACCEPT"] = ("READY", "HUMAN")
            obs["REVALIDATE(x)"] = ("WAITING", "PLAN_ACCEPT")
        else:
            holder = "REVIEWER" if reading == "reviewer_holds_revalidate" else "IMPLEMENTER"
            obs["REVALIDATE(x)"] = ("READY", holder)
        blocker = "REVALIDATE(x)"
    elif s.evidence == "missing_frame":
        blocker = "frame evidence (bounded at L5)"
    if s.review == "none":
        obs["REVIEW(X)"] = ("WAITING", blocker) if blocker else ("READY", "REVIEWER")
    elif s.review == "pass" and not s.review_current:
        obs["REVALIDATE(review)"] = ("WAITING", blocker) if blocker else ("READY", "REVIEWER")
    if s.evidence == "missing_frame":
        obs["EVIDENCE(X)"] = ("WAITING", "frame evidence (bounded at L5)")   # R49: shown beside any other wait
    obs["INTEGRATE(X)"] = ("WAITING", blocker or "gated (bounded at L7)")
    return obs, "WAITING pending-candidate"


# ---------------------------------------------------------------- the Admission-side oracle (§8.3, §10.3)


def covered(s: State) -> bool:
    """§11.2, §13.4: an item is issuable while a current plan acceptance covers it; r ⊑ r' is checked against the
    accepted revision, so a loosening since the last acceptance is uncovered whatever tightened after it."""

    return "L" not in s.amended


def admissible(s: State, name: str, holder: str) -> bool:
    """Whether some answer to a ready obligation passes Admission, read from §8.3, not from ``derive``."""

    frame_exists = s.frame == "ok"           # step 6: a frame record is current only in an existing D_n[X]
    if name == "REVIEW(X)":                  # a review in frame X naming the current result, after clean conformance
        return holder == "REVIEWER" and frame_exists and not s.stale and s.evidence == "ok"
    if name == "REVALIDATE(review)":         # a re-review naming the current result
        return holder == "REVIEWER" and frame_exists and not s.stale and s.evidence == "ok"
    if name == "REVALIDATE(x)":              # a re-attestation x2: the same X, by its implementer (§12.3)
        return (holder == "IMPLEMENTER" and frame_exists and s.scope_ok              # the write scope (R40)
                and covered(s)                                                        # an issuable contract
                and s.stale == "restorable")                                          # it restores what went stale
    if name == "PLAN_ACCEPT":                # derivable only while no current acceptance covers the item (§11.2, §11.4)
        return holder == "HUMAN" and not covered(s)
    if name == "ADJUDICATE(c)":              # the owner's adjudication of a standing freeze (§5.10)
        return holder == "OWNER" and s.frame == "freeze"
    if name == "ACCEPT(prerequisite)":       # the restoring route of an entry re-attestation cannot restore (§4.1)
        return holder == "HUMAN" and s.stale == "prerequisite"
    return False


def _waits_routed(obs: dict) -> bool:
    """Every wait reaches, through a chain of waits, a ready obligation or an accepted bounded wait (§10.3)."""

    for name, (status, on) in obs.items():
        if status != "WAITING":
            continue
        seen = {name}
        while status == "WAITING" and on not in BOUNDED_WAITS:
            if on in seen or on not in obs:
                return False
            seen.add(on)
            status, on = obs[on]
        if status == "WAITING" and on in BOUNDED_WAITS:
            continue
        if status != "READY":
            return False
    return True


def stranded(s: State, reading: str = "settled") -> bool:
    obs, route = derive(s, reading)
    if s.end is None:
        if not obs:
            return True                      # a pending candidate with no route at all
        if s.stale and "REVALIDATE(x)" not in obs:
            return True                      # a non-current result X depends on, with no route
        if s.review == "pass" and not s.review_current and "REVALIDATE(review)" not in obs:
            return True                      # a non-current review, with no route
        if s.review == "none" and "REVIEW(X)" not in obs:
            return True                      # an unanswered review obligation not derived
        if not s.support and s.frame == "ok":
            return True                      # no review can support X's integration (Manual §5.10 (b), §8.3 step 7),
                                             # so what waits on it has no admissible answer (catalogue §10.4)
    if not _waits_routed(obs):
        return True
    return any(status == "READY" and not admissible(s, name, holder) for name, (status, holder) in obs.items())


# ---------------------------------------------------------------- events


def _amend(s: State, kind: str) -> frozenset:
    return s.amended | {kind}


def apply(s: State, event: str, reading: str = "settled") -> State | None:
    """The state after ``event``, or None where it cannot happen."""

    if s.end is not None:
        if event == "support_restored" and s.end == END9 and not s.support:
            if reading == "end9_state":
                return replace(s, end=None, route=None, support=True)
            return replace(s, support=True)    # I1 end 9 is latched: a later head restoring the content revives nothing
        if event == "adverse_relieved" and s.review == "refused" and not s.relieved:
            if reading == "end4_state" and s.end.startswith("4 adverse review"):
                return replace(s, end=None, route=None, review="none", relieved=True)
            return replace(s, relieved=True)  # R48: end 4 is latched, so relief revives nothing
        return None
    obs, _ = derive(s, reading)
    ready = {n for n, (st, _) in obs.items() if st == "READY"}
    if event == "unrelated":
        return s
    if event == "context":                    # a context or validity entry falls; the review's too
        return replace(s, stale=s.stale or "restorable", review_current=False if s.review == "pass" else True)
    if event == "context_review_only":
        return replace(s, review_current=False) if s.review == "pass" and s.review_current else None
    if event == "has_stale":                  # §16.11 (f): the HAS went stale, so x is non-current
        return replace(s, stale=s.stale or "restorable")
    if event == "own_unit":
        if s.frame == "freeze":
            return None if s.own_moved else replace(s, own_moved=True)  # held: no frame is read under a freeze
        return _end(s, "3 own-unit move")
    if event == "own_unit_reverted":           # a later head under the same freeze restores the own unit to tree(B)
        if s.frame != "freeze" or not s.own_moved:
            return None
        if reading == "sees_reverted_move":
            return s                           # the move stays recorded, so the lift reads end 3
        return replace(s, own_moved=False)     # I2 compares the lift's head with tree(B): the reverted move is not seen
    if event == "support_fails":               # I1 end 9's event: the judged content moved, no own unit did
        if not s.support:
            return None
        t = replace(s, support=False)
        if s.frame == "freeze" and reading != "end9_under_freeze":
            return t                           # D_k[X] does not exist: not read (C19's wait)
        if reading == "no_end9" or s.frame == "conflict":
            return t
        return _end(t, END9)
    if event == "support_restored":
        return replace(s, support=True) if not s.support else None
    if event in TIES:                          # one head: another end's condition and end 9's
        if s.frame != "ok" or not s.support:
            return None
        why, coordinate = TIES[event]
        t = replace(s, support=False, review="refused" if event == "tie_adverse_review" else s.review)
        if event == "tie_adverse_review" and "REVIEW(X)" not in obs and "REVALIDATE(review)" not in obs:
            return None
        order = ORDERS.get(reading, SETTLED_ORDER)
        if reading == "no_end9" or order.index(why[0]) < order.index("9"):
            return _end(t, why, coordinate)
        return _end(t, END9)
    if event in ("conflict", "ungoverned_conflict"):
        if reading == "no_conflict_end":
            return replace(s, frame="conflict")
        return _end(s, "3a no frame (conflict)")
    if event == "anchor_line":
        return _end(s, "3a no frame (conflict)")
    if event == "ill_forming":
        return _end(s, "3a no frame (ill-formed)")
    if event == "freeze":
        return replace(s, frame="freeze") if s.frame == "ok" else None
    if event == "unfreeze":                   # the lift: the ends read with a frame, at that head, in order
        if s.frame != "freeze":
            return None
        t = replace(s, frame="ok", own_moved=False)
        if s.own_moved:
            return _end(t, "3 own-unit move")
        if not t.support and reading != "no_end9":
            return _end(t, END9)
        return t
    if event == "revoke":
        return _end(s, "3a no frame (REVOKED)") if s.frame == "freeze" else None
    if event == "tighten_in_scope":
        keeps = s.contract == "loose_uncovered" and reading != "tighten_covers"
        return replace(s, contract="loose_uncovered" if keeps else "r1", amended=_amend(s, "T"),
                       stale=s.stale or "restorable", review_current=False if s.review == "pass" else True)
    if event == "tighten_out_of_scope":
        if reading == "end5_late":
            return replace(s, contract="r1", amended=_amend(s, "T"), scope_ok=False, stale=s.stale or "restorable")
        return _end(s, "5 out of scope")
    if event == "loosen":
        return replace(s, contract="loose_uncovered", amended=_amend(s, "L"), stale=s.stale or "restorable",
                       review_current=False if s.review == "pass" else True)
    if event == "plan_accept":
        if s.contract != "loose_uncovered":
            return None
        return replace(s, contract="loose_covered", amended=frozenset())
    if event == "r2":
        return _end(s, "6 gone")
    if event == "prerequisite_invalid":
        return replace(s, stale="prerequisite")
    if event == "prerequisite_restored":
        return replace(s, stale="restorable") if s.stale == "prerequisite" else None
    if event == "evidence_missing":
        if reading == "built_pending":
            return _end(s, "built: INCOMPLETE")
        return replace(s, evidence="missing_frame") if s.evidence == "ok" else None
    if event == "reattest_clean":
        if "REVALIDATE(x)" not in ready:
            return None
        return replace(s, stale=None, review_current=False if s.review == "pass" else True,
                       iterations=s.iterations + (1 if reading == "x2_counts" else 0))
    if event == "reattest_unclean":            # x2's outcome is not COMPLETE
        return _end(s, "4 result not COMPLETE") if "REVALIDATE(x)" in ready else None
    if event == "reattest_content_change":     # refused REF_TRANSFORMATION, the task ends, REVALIDATE(x) stays
        return s if "REVALIDATE(x)" in ready else None
    if event == "investigator_stale":          # I3's interim: a stale investigator result ends X (I1 end 4)
        return _end(s, "4 investigator result stale")
    if event == "review_pass":
        if "REVIEW(X)" in ready or "REVALIDATE(review)" in ready:
            return replace(s, review="pass", review_current=True)
        return None
    if event == "review_adverse":              # never-lost: arrives from a task in flight, whatever the readiness
        if "REVIEW(X)" in obs or "REVALIDATE(review)" in obs:
            return _end(replace(s, review="refused"), "4 adverse review")
        return None
    if event == "adverse_acceptance":
        return _end(s, "4 adverse prospective acceptance", coordinate=True)  # R39: §10.2's COORDINATE(plan)
    if event == "key_retired":
        return _end(s, "8 unbindable")
    if event == "integrate_attempt":
        return s                               # refused gated until L7: a wait, not a state change
    if event == "adverse_relieved":
        return None
    raise ValueError(event)


EVENTS = ("unrelated", "context", "context_review_only", "has_stale", "own_unit", "conflict", "anchor_line",
          "ungoverned_conflict", "ill_forming", "freeze", "unfreeze", "revoke", "tighten_in_scope",
          "tighten_out_of_scope", "loosen", "plan_accept", "r2", "prerequisite_invalid", "prerequisite_restored",
          "evidence_missing", "reattest_clean", "reattest_unclean", "reattest_content_change", "investigator_stale",
          "review_pass", "review_adverse", "adverse_acceptance", "key_retired", "integrate_attempt",
          "adverse_relieved", "support_fails", "support_restored", "own_unit_reverted", *TIES)


def reachable(depth: int = 8, reading: str = "settled") -> set[State]:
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
        if not frontier:
            break
    return seen


def strands(depth: int = 8, reading: str = "settled") -> list[State]:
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
