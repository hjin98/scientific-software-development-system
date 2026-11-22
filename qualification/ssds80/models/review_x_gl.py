"""Gate-lift plan Stage S round, batch 11 (SD-237): ``REVIEW(X)`` answered by a review that cannot discharge it (S-30).

Governing SSDP version: 7.2.1. Design evidence only (DS-001). The production code never imports this module, and this
module imports nothing from production code. It qualifies no code: the built behaviour it reproduces (``built``) is
transcribed from the probes of the batch's survey and its drafting probe at ``b81769b0``, not derived from the code.

The abstract state is one review obligation and the reviews admitted on its target, in admission order:

* the obligation's **holder**: an item's pending candidate (``item``), a part's (``part``), a principal's ``CONTRACT``
  candidate (``principal``), or a partitioned item's item-level review of its integrated result (``item_level``);
* each review's **outcome** (``PASS``/``NO_PASS``), whether it is **bound** or a human's, its admission-fixed
  ``nonind`` and ``covers`` (its basis carries the mechanical minimum: catalogue §4.3; Manual §4.2), its S1
  **status** (``CLEAR``, ``BLOCKED``, ``PROVISIONAL``, ``REVOKED``; Manual §5.3), whether its basis is satisfied
  (``basis_ok``), whether it records ``X``'s current route-1 uncertainty (``records_u``; SD-225, SD-227) and, for a
  ``NO_PASS``, where its findings lie (``scope``).

``evaluate(state, design)`` gives ``(discharge, readiness, route)``; ``complete(state, design)`` follows the route one
step with a fresh covering, independent, current answer from a different judge (Codex's oracle limit: a route must
complete) and gives what it reaches. A design is a set of features:

* ``A1``/``A3`` (refuted): ``answer`` requires the whole of ``_qualifies`` (A1), and currency too (A3);
* ``A2``: ``answer`` skips a passing review of a transformation or item-level target that does not carry its
  minimum;
* ``cov_adm`` (revision 1, the check's B2): coverage is read in the state the review was admitted in, the state C
  reads. Without it, derivation reads ``covers_now``: ``covers_outputs`` reads the current head's frame while ``X``
  is unintegrated (``frames.py:315-322``), so a review's coverage can differ from its admission's;
* ``B1``: the pending candidate's ``REVALIDATE(review)`` also fires for a ``REVOKED`` review (a ``BLOCKED`` or
  ``PROVISIONAL`` one still counts as present); the short-circuit then excludes it with no separate clause;
* ``Bii`` (revision 1; an alternative since revision 2): after the item-level answer is lost (revoked, passing or
  adverse, or stale with no part moved), ``REREVIEW(target, lost)``: like ``REVALIDATE`` it has no answer kind, so
  nothing answers it and a human's lost record cannot close it (the check's B1); a qualifying review bound to it
  discharges the item-level ``REVIEW``, and it ends when that holds. It is a new system obligation kind, so it needs a
  Manual §10.2 amendment (the recheck's RB1). ``Bii0`` is revision 0's re-keyed ``REVIEW`` under §10.3's answer rule, refuted: a
  human's lost answer answers it at once;
* ``Bi`` (C66 (a), recommended since revision 2): ``REVALIDATE`` of a lost passing item-level review, §10.2's
  restriction read as not reaching an item-level review. For a lost adverse one (which no ``REVALIDATE`` can take),
  C66 (b) since revision 3: ``Bii_adv``, ``REREVIEW`` after the Manual §10.2 amendment (recommended); ``coord_adv``,
  ``COORDINATE(plan)`` now, whose chain completes only by re-executing the item (``complete`` reports "decision
  only"); or neither, the ``interim`` before the amendment, a fail-closed strand; ``coord``: ``COORDINATE(plan)`` for every such loss;
* ``C``: Admission refuses a passing review of a transformation or item-level target that lacks its minimum, an
  adverse one exempt (a record admitted before the refusal existed, ``pre_c``, is kept);
* ``D``: a revoked review on which ``REVIEW(X)`` rested, with no other current qualifying review, ends ``X`` (I1 end
  4, latched) for an item's or a part's candidate; at item level, ``COORDINATE(plan)``.

The holder ``integrated`` is the after-integration control: ``REVIEW(X)`` is no longer derived (SD-40) and the item
takes route 6, a re-dispatch, in every design.
"""

from __future__ import annotations

from dataclasses import dataclass, replace

TRANSFORMATION = ("item", "part", "principal")


@dataclass(frozen=True)
class Review:
    rid: str
    outcome: str = "PASS"
    bound: bool = True
    human: bool = False
    nonind: bool = False          # fixed at admission (Manual §5.10 (f))
    covers: bool = True           # its minimum (§4.3; register §4.3 row, SD-46) in the state it was admitted in
    covers_now: bool | None = None  # its coverage read at the current head, where that differs (None: the same)
    covers_retained: bool = True  # content entries on W's retained units too (Manual §5.10 (b); register §4.3 row:
    #                               every unit of W); covers_outputs at b81769b0 reads frame.changed only (F-W1)
    superseded: bool = False      # superseded by a later record of its author or the owner (currency F)
    status: str = "CLEAR"         # CLEAR | BLOCKED | PROVISIONAL | REVOKED
    basis_ok: bool = True
    records_u: bool = True        # SD-227: records X's current route-1 uncertainty
    scope: str = "in"             # NO_PASS findings: in | out | no_part | part
    pre_c: bool = False           # admitted before design C's refusal existed (fixture ledgers)
    was_revoked: bool = False     # revoked at some earlier head (a later counter-challenge cleared it)
    judge: str = ""


@dataclass(frozen=True)
class State:
    holder: str
    reviews: tuple = ()
    ended4: bool = False          # I1 end 4 already latched by an adverse review that stood (P9)
    override_review: bool = False  # a RISK_OVERRIDE whose scope lists REVIEW (catalogue §10.5)
    part_moved: bool = False      # a part's outputs moved (item level: §13.7's wait on its re-dispatch)
    judges: tuple = ("r2",)       # eligible reviewers for a fresh answer (Manual §5.10 (f), SD-51), in preference order
    history: tuple = ()           # earlier snapshots of ``reviews``, oldest first, which design D's latch replays


DESIGNS = {
    "built": frozenset(),
    "A1": frozenset({"A1"}),
    "A3": frozenset({"A1", "A3"}),
    # the partial components carry revision 4's minimum on W (revision 5, Codex's recheck N4); the delta-only C is the
    # refuted ``C_delta`` and today's built rules are ``built``. They omit ``cov_adm`` (coverage read at admission,
    # invariant (v)), which only the complete designs below carry: a partial label's output is not evidence of
    # admission-fixed coverage (Codex's second recheck, its nonblocking note)
    "A2": frozenset({"A2", "W_full"}),
    "B": frozenset({"B1", "Bi"}),
    "C": frozenset({"C", "W_full"}),
    "D": frozenset({"D"}),
    # complete designs offered to the stakeholder (plan §8's simplification rule: revision 1 recommended C alone;
    # revision 2, the recheck's RB1, B-i at item level; revision 3, the recheck's RB2, splits C66: (a) B-i for a lost
    # passing answer, (b) B-ii's REREVIEW for a lost adverse one, after a Manual §10.2 amendment)
    "proposed": frozenset({"C", "B1", "Bi", "Bii_adv", "cov_adm", "W_full"}),
    "interim": frozenset({"C", "B1", "Bi", "cov_adm", "W_full"}),          # before the amendment: (b) a fail-closed strand
    "Bi_coord": frozenset({"C", "B1", "Bi", "coord_adv", "cov_adm", "W_full"}),  # (b)'s alternative, COORDINATE(plan) now
    "C_A2": frozenset({"C", "A2", "B1", "Bi", "Bii_adv", "cov_adm", "W_full"}),
    "A2_only": frozenset({"A2", "B1", "Bi", "Bii_adv", "cov_adm", "W_full"}),
    "Bii": frozenset({"C", "B1", "Bii", "cov_adm", "W_full"}),      # a new system kind: a Manual §10.2 amendment
    "coord": frozenset({"C", "B1", "coord", "cov_adm", "W_full"}),
    "D_route": frozenset({"C", "D", "cov_adm", "W_full"}),
    # refuted or diagnostic variants
    "C_delta": frozenset({"C", "B1", "Bi", "Bii_adv", "cov_adm"}),     # revision 3's C: the helper's delta only
    "D_flag": frozenset({"C", "D", "D_flag", "cov_adm", "W_full"}),    # revision 3's D model: a revocation flag
    "built_fw1": frozenset({"W_full"}),   # the built rules after F-W1's predictable fail-closed repair (RN9), no C
    "Bi_first": frozenset({"C", "B1", "Bi", "Bi_first", "Bii_adv", "cov_adm", "W_full"}),  # revalidate the answer
    "Bii0": frozenset({"C", "B1", "Bii0", "cov_adm", "W_full"}),
    "cov_now": frozenset({"C", "B1", "Bi", "Bii_adv", "W_full"}),
    "C_A2_cov_now": frozenset({"C", "A2", "B1", "Bi", "Bii_adv", "W_full"}),
}


def _cov(r: Review, f, state=None) -> bool:
    """The minimum: the delta's entries (read at admission under ``cov_adm``, else at the head) and, under ``W_full``
    or at item level (``covers_judged_content`` reads W), the retained units' too (revision 4, Codex's B1)."""
    delta = r.covers if "cov_adm" in f or r.covers_now is None else r.covers_now
    full = "W_full" in f or (state is not None and state.holder == "item_level")
    return delta and (r.covers_retained or not full)


def _work(state: State) -> bool:
    return state.holder in TRANSFORMATION or state.holder == "item_level"


def acting(state: State, f) -> list:
    """The reviews on the ledger: design C refuses a passing work review lacking its minimum at admission."""
    return [r for r in state.reviews
            if not ("C" in f and _work(state) and r.outcome == "PASS" and not _cov_adm(r, f, state) and not r.pre_c)]


def _cov_adm(r: Review, f, state) -> bool:
    """What C reads in the admitting state: the delta's entries, and W's retained units' under ``W_full``."""
    full = "W_full" in f or state.holder == "item_level"
    return r.covers and (r.covers_retained or not full)


def current(r: Review) -> str:
    """Manual §5.5 base: F when REVOKED or BLOCKED or a basis entry fails; P when PROVISIONAL."""
    if not r.basis_ok or r.superseded or r.status in ("REVOKED", "BLOCKED"):
        return "F"
    return "P" if r.status == "PROVISIONAL" else "T"


def qualifies(state: State, r: Review, f=frozenset()) -> bool:
    """``_qualifies`` at ``b81769b0``: passing, independent, covering, and for a transformation the current
    uncertainty recorded. It reads no status."""
    if r.outcome != "PASS" or r.nonind or not _cov(r, f, state):
        return False
    return r.records_u or state.holder == "item_level"


def answer(state: State, f):
    """Manual §10.3: the first acting judgment of its kind, bound or a human's, skipping a non-independent pass."""
    for r in acting(state, f):
        if not (r.bound or r.human):
            continue
        if r.outcome == "PASS" and r.nonind:
            continue
        if "A2" in f and _work(state) and r.outcome == "PASS" and not _cov(r, f, state):
            continue
        if "A1" in f and r.outcome == "PASS" and not qualifies(state, r, f):
            continue
        if "A3" in f and r.outcome == "PASS" and current(r) == "F":
            continue
        return r
    return None


def _standing_adverse(state: State, f):
    return [r for r in acting(state, f) if r.outcome == "NO_PASS" and r.status != "REVOKED"]


def discharge(state: State, f) -> str:
    """Manual/catalogue §10.4: REFUSED for an answered obligation under a standing adverse judgment; otherwise the best
    current qualifying passing judgment on the target, whichever answered (not latched, SD-36)."""
    if answer(state, f) is not None and _standing_adverse(state, f):
        return "REFUSED"
    best = {current(r) for r in acting(state, f) if qualifies(state, r, f)}
    if "T" in best:
        return "DISCHARGED"
    if "P" in best:
        return "DISCHARGED_PROVISIONAL" if state.override_review else "OPEN"
    return "OPEN"


def _waits(state: State, f) -> bool:
    """An otherwise-qualifying review whose sole defect is an open challenge (BLOCKED, or PROVISIONAL outside the
    override) waits on ADJUDICATE(c), derived for every open challenge (invariant (ii)). Otherwise-qualifying is B's
    short-circuit condition: passing, unsuperseded, independent, covering W, recording the current uncertainty, its
    basis satisfied (revision 5, Codex's recheck R1: a superseded BLOCKED review never suppresses; its challenge's own
    ADJUDICATE stays derived, but it is no route for REVIEW(X))."""
    return any(qualifies(state, r, f) and r.basis_ok and not r.superseded and (r.status == "BLOCKED" or
                                                        (r.status == "PROVISIONAL" and not state.override_review))
               for r in acting(state, f))


def revalidate_targets(state: State, design: str) -> tuple:
    """The REVALIDATE(review) targets the pending candidate's derivation gives, read on their own (before waits)."""
    return _revalidations(state, DESIGNS[design])


def on_ledger(state: State, design: str) -> list:
    """The reviews Admission admitted: design C keeps a coverless passing work review off the ledger."""
    return [r.rid for r in acting(state, DESIGNS[design])]


def _revalidations(state: State, f) -> tuple:
    """``_review_revalidations`` (workflow.py at ``b81769b0``), with B1's widening."""
    passing = [r for r in acting(state, f) if r.outcome == "PASS" and not r.superseded]
    lost = [r for r in passing if not r.basis_ok or not r.records_u or ("B1" in f and r.status == "REVOKED")]
    # "another current" (the short-circuit) excludes the lost ones, so under B1 a REVOKED review is excluded with no
    # separate clause (the survey's "must also exclude REVOKED" is implied: the scratch mutant adding that clause back,
    # ``separate_revoked_clause``, survives because it is redundant; one counting a REVOKED review as another current,
    # ``short_circuit_counts_revoked``, is killed by P2's case)
    other = [r for r in passing if r not in lost and qualifies(state, r, f)]
    if not lost or other:
        return ()
    return tuple(r.rid for r in lost)


def _d_latched(state: State, f) -> bool:
    """Design D: its end occurred at some state of the history, the current one included, where a qualifying review
    was revoked while no other qualifying review stayed current beside it; once it occurred it stays (revision 4,
    Codex's B3: the end condition is replayed, not read from a per-review revocation flag). ``D_flag`` is revision
    3's model, which read ``was_revoked`` and so invented an end no state ever met."""
    if "D_flag" in f:
        hit = [r for r in acting(state, f) if qualifies(state, r, f) and (r.status == "REVOKED" or r.was_revoked)]
        others = [r for r in acting(state, f) if qualifies(state, r, f) and r not in hit and current(r) == "T"]
        return bool(hit) and not others
    for snap in state.history + (state.reviews,):
        at = replace(state, reviews=snap)
        hit = [r for r in acting(at, f) if qualifies(at, r, f) and r.status == "REVOKED"]
        others = [r for r in acting(at, f) if qualifies(at, r, f) and r not in hit and current(r) == "T"]
        if hit and not others:
            return True
    return False


def route(state: State, f, disc: str, ans) -> tuple | None:
    """The route derived beside an undischarged obligation, or None (a strand when the obligation is answered)."""
    if state.holder == "integrated":
        return ("REDISPATCH",)                    # route 6; REVIEW(X) no longer derived, no REVALIDATE (SD-40)
    if "D" in f and state.holder in ("item", "part") and _d_latched(state, f):
        return ("END", "4 review revoked")        # D's end is a latch, as I1's ends are: a later un-revocation is moot
    if disc in ("DISCHARGED", "DISCHARGED_PROVISIONAL"):
        return None
    if state.holder in ("item", "part") and state.ended4:
        return ("END", "next-iteration")          # I1's latch: REVIEW(X) no longer derived; the holder re-dispatches
    if disc == "REFUSED":
        adverse = _standing_adverse(state, f)[0]
        if state.holder == "item_level":
            return ("COORDINATE",) if adverse.scope == "no_part" else ("PART_ROUTE",)
        return ("END", "next-iteration") if adverse.scope == "in" else ("COORDINATE",)
    if ans is None:
        return ("READY",)
    if _waits(state, f):
        return ("WAIT", "ADJUDICATE")
    if state.holder == "principal":
        # O1's principal end reads unsuperseded passing reviews, as the built code does (items.py's principal path;
        # the same-family recheck of revision 5, RN10)
        passing = [r for r in acting(state, f) if r.outcome == "PASS" and not r.nonind and not r.superseded]
        lost = [r for r in passing if r.status == "REVOKED" or not r.basis_ok or not r.records_u]
        return ("END", "4 review lost") if passing and len(lost) == len(passing) else None
    if state.holder in ("item", "part"):
        targets = _revalidations(state, f)
        return ("REVALIDATE", targets) if targets else None
    # item level
    if state.part_moved:
        return ("WAIT", "part re-dispatch")        # §13.7
    # the live record: the answer, or, once it is superseded, its unsuperseded successor (Codex's N1); B-i revalidates
    # the live one, since catalogue §10.2 ends a REVALIDATE whose target is superseded (``Bi_first`` revalidates the
    # superseded answer and strands)
    live = ans
    if ans.superseded and "Bi_first" not in f:
        live = next((r for r in reversed(acting(state, f)) if r.outcome == ans.outcome and not r.superseded), ans)
    if live.superseded:
        return None
    lost_pass = live.outcome == "PASS" and (live.status == "REVOKED" or not live.basis_ok)
    lost_adverse = live.outcome == "NO_PASS" and live.status == "REVOKED"
    ans = live
    if not (lost_pass or lost_adverse):
        return None
    if "Bii" in f:
        return ("REREVIEW", ans.rid)
    if "Bii0" in f:
        # revision 0: a re-keyed REVIEW on the same target, answered under §10.3 by the first judgment bound to it or
        # recorded on its target by an authenticated human: a human's lost answer is that judgment (the check's B1)
        return None if ans.human else ("REKEYED", ans.rid)
    if "Bi" in f:
        if lost_pass:
            return ("REVALIDATE", (ans.rid,))
        # the adverse leg (revision 3, the recheck's RB2): REVALIDATE cannot take a lost adverse answer
        if "Bii_adv" in f:
            return ("REREVIEW", ans.rid)       # after the Manual §10.2 amendment (C66 (b), recommended)
        if "coord_adv" in f:
            return ("COORDINATE",)             # C66 (b)'s alternative: completes only by re-executing the item
        return None                            # the interim: a disclosed fail-closed strand until the amendment
    if "coord" in f or "D" in f:
        return ("COORDINATE",)
    return None


def evaluate(state: State, design: str) -> tuple:
    f = DESIGNS[design]
    if state.holder == "integrated":
        return "not derived", "-", route(state, f, "OPEN", None)
    ans = answer(state, f)
    disc = discharge(state, f)
    readiness = "ANSWERED" if ans is not None else "READY"
    return disc, readiness, route(state, f, disc, ans)


def stranded(state: State, design: str) -> bool:
    """Manual §10.3: an answered, undischarged obligation with neither a ready nor a waiting route."""
    disc, readiness, r = evaluate(state, design)
    return disc not in ("DISCHARGED", "DISCHARGED_PROVISIONAL") and readiness == "ANSWERED" and r is None


JUDGE_RULES = ("prefer", "exclude_all", "exclude_own")


def pick_judge(state: State, route_: tuple | None, rule: str = "prefer"):
    """Who re-reviews (C68). ``prefer`` (recommended, revision 1): the Dispatcher selects a judge other than the judges
    of every revoked review of the target where one is eligible, and otherwise any eligible judge; eligibility is
    unchanged (Manual §5.10 (f), SD-51), so nothing waits. ``exclude_all``: an eligibility exclusion of those judges
    (a Manual §5.10 (f) amendment), waiting on an eligible judge where none is left. ``exclude_own``: revision 0's
    row, excluding only the judge of the review a ``REVALIDATE`` targets, so in P2 the revoked R2's judge may answer
    ``REVALIDATE(R1)`` (the check's B4)."""
    revoked = {x.judge for x in state.reviews if (x.status == "REVOKED" or x.was_revoked) and x.judge}
    if rule == "prefer":
        others = [j for j in state.judges if j not in revoked]
        return (others or list(state.judges) or [None])[0]
    if rule == "exclude_all":
        others = [j for j in state.judges if j not in revoked]
        return others[0] if others else None
    targets = route_[1] if route_ and route_[0] == "REVALIDATE" else ()
    own = {x.rid: x.judge for x in state.reviews}
    for t in targets or (None,):
        for j in state.judges:
            if j != own.get(t, ""):
                return j
    return None


def fresh(state: State, judge, rid: str = "fresh") -> State:
    """A fresh covering, independent, current PASS by ``judge``, bound to the obligation the route derived (step 7
    refuses a passing judgment bound to an answered ``REVIEW(X)``)."""
    return replace(state, reviews=state.reviews + (Review(rid, judge=judge),))


def complete(state: State, design: str, judge_rule: str = "prefer") -> str:
    """Follow the derived route one step and give what it reaches: a discharge, an end's next iteration, the
    principal's decision, a wait's resolution, or ``stranded``."""
    disc, readiness, r = evaluate(state, design)
    if state.holder == "integrated":
        return "re-dispatch"
    if r is not None and r[0] == "END":
        return "next-iteration" if r[1] != "4 review lost" else "CONTRACT ready"
    if disc in ("DISCHARGED", "DISCHARGED_PROVISIONAL"):
        return disc
    if r is None:
        return "stranded" if readiness == "ANSWERED" else disc
    kind = r[0]
    if kind == "COORDINATE" and state.holder == "item_level":
        # the recheck's RB2: a lost adverse item-level answer keeps answering the target, which is keyed on the work
        # key and the parts' latest integrations, so the decision's chain completes only by an R2 amendment, a
        # withdrawal or a PARTITION, each re-executing work no one found wrong (an AMEND elsewhere loops to the
        # recurrence hold; a DECLINE is route 4's open point). Only a lost adverse answer reaches this branch in the
        # cases; route 4's own decision for a standing adverse review is not "decision only" and no case models it
        # (the recheck of batch 11 revision 3, RN7)
        return "decision only"
    if kind in ("COORDINATE", "PART_ROUTE"):
        return kind
    if kind == "WAIT":
        if r[1] == "ADJUDICATE":   # a DISMISSED adjudication clears the challenge (§5.3)
            cleared = tuple(replace(x, status="CLEAR") if x.status in ("BLOCKED", "PROVISIONAL") else x
                            for x in state.reviews)
            return evaluate(replace(state, reviews=cleared), design)[0]
        return "WAIT"
    judge = pick_judge(state, r, judge_rule)
    if judge is None:
        return "waits on an eligible judge"
    nxt = fresh(state, judge)
    if kind == "READY":
        return evaluate(nxt, design)[0]
    if kind in ("REVALIDATE", "REKEYED", "REREVIEW"):
        # the re-review answers the separate obligation, not REVIEW(X): it is admissible (not OBLIGATION_ANSWERED)
        return evaluate(nxt, design)[0]
    return "?"


def answered_before_after(state: State, change: dict, design: str) -> tuple:
    """Invariant (v): whether the answer is the same record before and after a change of state to its first review."""
    f = DESIGNS[design]
    before = answer(state, f)
    changed = replace(state, reviews=(replace(state.reviews[0], **change),) + state.reviews[1:])
    after = answer(changed, f)
    return (before.rid if before else None, after.rid if after else None)


def two_routes_after_drift(state: State, design: str) -> tuple:
    """A1's two routes for one loss: after a cause drift, is REVIEW(X) ready again and is REVALIDATE derived?"""
    f = DESIGNS[design]
    return answer(state, f) is None, bool(_revalidations(state, f))


def c_refuses(target: str, r: Review) -> bool:
    """Design C's scope: transformation and item-level targets only; a subject-triple REVIEW or an ACCEPTANCE,
    which reach the real ledger, are untouched; an adverse review objects by existence (§5.10 (d)). The minimum is
    every unit of W, retained work included (revision 5, Codex's recheck N4)."""
    return target in ("transformation", "item_level") and r.outcome == "PASS" and not (r.covers and r.covers_retained)


__all__ = ["Review", "State", "DESIGNS", "JUDGE_RULES", "evaluate", "revalidate_targets", "on_ledger", "stranded",
           "complete", "pick_judge", "answered_before_after", "two_routes_after_drift", "c_refuses"]
