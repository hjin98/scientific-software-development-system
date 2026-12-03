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

End 10 (design revision 19; SD-282, stakeholder record item 149): ``partition`` admits a counted, lint-valid
whole-item ``PARTITION`` (a records-only entry: no head moves, the support check still holds, so ``support_fails``
cannot stand for it). Its provenance is explicit: whole partitions are labelled ``P1``, ``P2`` in admission order and
the end records ``(position, record)``: ``("q1", "P1")`` when it ends a pending ``X`` at that partition's admission, or
``("a", "P1")`` when a whole result admitted later (``whole_result``, from a start with the whole task in flight and
no result yet) ends at its own admission on the first whole partition in force there. Execution is whole until a
whole partition is in force, then by parts (``parts``: open, one part integrated, all done, discharged by the
item-level review); a part's re-partition (``repartition``, record ``R``) is not a whole partition; an R1 invalidation
(``r1_invalidate``) removes the whole partitions from force, keeps a discharged part (C27(a), ``retained``) and
reopens the principal's decision (SD-175), reviving nothing. The ends at one admitted position are read in the order
3a, 3, 5, 8, 4, 10, 9 (``partition_tie_*``, ``late_tie_9``); a live freeze does not hide end 10. ``frozen`` starts are
``ssds-rules/1`` to ``/3`` (7a-R1, SD-229): no end 9 and no end 10, their window disclosed (§10), not a strand.
``whole_integration_admissible`` is a separate oracle for the whole item's integration, read from §13.7's composite
predicate and §8.3 step 7 (``OBLIGATION_PREDICATE_UNMET`` while a whole split is in force, ``OBLIGATION_DISCHARGED``
once the parts and item-level review discharge it, the pending check once ``X`` ended), never from a ``READY`` review
with an admissible answer. ``item_work`` names the item's own work beside ``X``: the parts, the item-level review, the
reopened decision, a retained part and a whole task, which only a route that iterates the whole derives.
End-10 readings (each refuted by a case in ``cases_gl_l4m``):
* ``as_built_window`` (the "drop" reading; refuted on ``/4`` by SD-282): no end 10, so ``X`` stays pending with its
  review ready while no whole integration is admissible under the unchanged contract, and a later part integration
  records end 9 or end 3 instead.
* ``end10_state``: end 10 is a state, so an R1 invalidation revives ``X``.
* ``current_partition``: the end reads the current partition (the latest split, a re-partition included) and its
  current validity, not the first one in force at the end's position.
* ``since_result``: only partitions admitted at or after the result's admission count (B1).
* ``backdated``: a late result's end is recorded at the partition's position ``q``.
* ``once_valid``: a partition invalidated before the result's admission still counts.
* ``whole_redispatch``: end 10 takes the ordinary next whole iteration.
* ``end10_before_4`` / ``end10_after_9``: the wrong order at one position.
* ``end10_framed``: end 10 is read only where a frame exists, so a live freeze suppresses it until the lift.
* ``end10_on_frozen``: end 10 is read on ``/1`` to ``/3``.
Enumeration bound: every event sequence to ``DEPTH`` from each of ``STARTS`` (``X`` pending or the whole task in
flight, on ``/4`` or frozen), at most ``MAX_PARTITIONS`` whole partitions.

What it can discriminate: whether the derivation rules leave a pending candidate, a ready obligation or a non-current
judgment without a route, and whether each end fires at its event with its route. What it cannot: unit structure,
merges, roles, acting records, evidence semantics, partition lint and discovery, part candidates, the ``REVALIDATE`` budget or any production consumer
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
    candidate: bool = True           # X's result is admitted; False: the whole task is in flight, its result not yet in
    frozen: bool = False             # the system is ssds-rules/1 to /3 (7a-R1, SD-229)
    partitions: tuple = ()           # whole-item PARTITION records in force, in admission order ("P1", "P2")
    invalidated: tuple = ()          # whole partitions an R1 invalidated (SD-175, C27 (a))
    admitted: int = 0                # whole partitions ever admitted
    repartitioned: bool = False      # a part's re-partition (record "R") was admitted: never a whole partition
    parts: str = "none"              # "none" (whole execution), "open", "one", "done", "discharged"
    retained: bool = False           # an R1 invalidation kept a discharged part (C27 (a))
    end_at: tuple | None = None      # end 10's provenance: (position, record), position "q1"/"q2" or "a"


END9 = "9 judged content moved"
END10 = "10 execution partitioned"
MAX_PARTITIONS = 2
#: where an enumeration starts: X pending, or the whole task in flight with no result yet; on /4, or frozen
STARTS = (State(), State(candidate=False), State(frozen=True), State(candidate=False, frozen=True))
#: partition_tie_<end>: one position at which a partition is admitted and another end's condition holds (forced, as
#: TIES); the settled order 3a, 3, 5, 8, 4, 10, 9 (SD-278, SD-282)
PARTITION_TIES = {"partition_tie_4": ("4 adverse prospective acceptance", True), "partition_tie_8": ("8 unbindable", False),
                  "partition_tie_9": (END9, False)}
PARTITION_EVENTS = ("partition", "whole_result", "r1_invalidate", "repartition", "part_outside", "part_inside",
                    "item_review", "late_tie_9", *PARTITION_TIES)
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


def composite(s: State) -> str | None:
    """The partitioned item's own route (§13.7, RR-6), or None while execution is whole."""

    if s.parts == "discharged":
        return "discharged"
    if s.partitions:
        return "partitioned" if s.parts in ("open", "one") else "item-level-review"
    if s.invalidated:
        return "COORDINATE"                        # SD-175: the principal's decision reopens
    return None


def derive(s: State, reading: str = "settled") -> tuple[dict, str]:
    """(obligations about X: name -> ("READY", holder) or ("WAITING", on), the item's route)."""

    obs: dict = {}
    if not s.candidate:
        return obs, composite(s) or "WAITING task in flight"
    if s.end is not None:
        if s.review == "refused":
            obs["REVIEW(X)"] = ("REFUSED", None)  # §10.4: a standing adverse answer stays derived (R47)
        if s.end == END10 and reading == "whole_redispatch":
            return obs, "ITERATE"
        return obs, composite(s) or s.route or "ITERATE"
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
    return obs, composite(s) or "WAITING pending-candidate"


def item_work(s: State, reading: str = "settled") -> dict:
    """The item's own work beside X (§13.7, §10.4): its parts, the item-level review, the reopened decision, a retained
    part, and a whole task, derived only where the item's route iterates the whole (``ITERATE``)."""

    out: dict = {}
    if s.parts in ("open", "one") and s.partitions:
        out["PARTS"] = ("READY", "IMPLEMENTER")
    if s.parts == "done" and s.partitions:
        out["ITEM_REVIEW"] = ("READY", "REVIEWER")
    if not s.partitions and s.invalidated and s.parts != "discharged":
        out["COORDINATE(decision)"] = ("READY", "PRINCIPAL")
    if s.retained:
        out["RETAINED_PART"] = ("KEPT", None)
    if s.candidate and s.end is not None and derive(s, reading)[1] == "ITERATE":
        out["WHOLE_TASK"] = ("READY", "IMPLEMENTER")
    return out


def whole_integration_admissible(s: State) -> bool:
    """Whether an integrating request of the whole X can be admitted, read from §13.7's composite predicate and §8.3
    step 7, not from ``derive``: never with no X or an ended X (the pending check), never while a whole split is in
    force or after the composite discharged (``OBLIGATION_PREDICATE_UNMET``, ``OBLIGATION_DISCHARGED``)."""

    if not s.candidate or s.end is not None or s.partitions or s.parts == "discharged":
        return False
    return (s.frame == "ok" and not s.stale and s.review == "pass" and s.review_current and s.support
            and s.evidence == "ok" and s.scope_ok)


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
    if s.end is None and s.candidate:
        if s.partitions and not s.frozen:
            return True                      # the as-built window on /4: X pending, yet no whole integration of it is
                                             # admissible under the unchanged contract (SD-282), whatever is READY
        if not obs:
            return True                      # a pending candidate with no route at all
        if s.stale and "REVALIDATE(x)" not in obs:
            return True                      # a non-current result X depends on, with no route
        if s.review == "pass" and not s.review_current and "REVALIDATE(review)" not in obs:
            return True                      # a non-current review, with no route
        if s.review == "none" and "REVIEW(X)" not in obs:
            return True                      # an unanswered review obligation not derived
        if not s.support and s.frame == "ok" and not s.frozen:
            return True                      # no review can support X's integration (Manual §5.10 (b), §8.3 step 7),
                                             # so what waits on it has no admissible answer (catalogue §10.4)
    if not _waits_routed(obs):
        return True
    return any(status == "READY" and not admissible(s, name, holder) for name, (status, holder) in obs.items())


# ---------------------------------------------------------------- events


def _amend(s: State, kind: str) -> frozenset:
    return s.amended | {kind}


def _end10(s: State, position: str, reading: str, pool: tuple | None = None) -> State:
    """I1's end 10 for a pending ``X`` at ``position`` (the design revision 19; SD-282): the first whole partition in
    force there (``pool``, default those in force), recorded with its provenance; ``s`` unchanged where none applies."""

    pool = s.partitions if pool is None else pool
    if s.end is not None or not s.candidate or not pool or reading == "as_built_window":
        return s
    if s.frozen and reading != "end10_on_frozen":
        return s                               # 7a-R1, SD-229: no end 10 on /1 to /3
    if s.frame == "freeze" and reading == "end10_framed":
        return s                               # the refuted reading: read only where a frame exists
    record = ("R" if s.repartitioned else pool[-1]) if reading == "current_partition" else pool[0]
    return replace(s, end=END10, end_at=(position, record), route="PARTITIONED")


def _reread(s: State, reading: str) -> State:
    """The refuted readings under which end 10 is not a latch on the first record in force."""

    if s.end != END10:
        return s
    if reading == "end10_state" and not s.partitions:
        return replace(s, end=None, end_at=None, route=None)
    if reading == "current_partition":
        if not s.partitions:
            return replace(s, end=None, end_at=None, route=None)
        return replace(s, end_at=(s.end_at[0], "R" if s.repartitioned else s.partitions[-1]))
    return s


def _admit_partition(s: State, **more) -> tuple[State, str] | None:
    if s.admitted >= MAX_PARTITIONS or s.parts in ("done", "discharged"):
        return None
    label = s.admitted + 1
    return replace(s, partitions=s.partitions + (f"P{label}",), admitted=label,
                   parts="open" if s.parts == "none" else s.parts, **more), f"q{label}"


def _partition_event(s: State, event: str, reading: str) -> State | None:
    pending = s.candidate and s.end is None
    if event == "partition":                   # a records-only entry: no head moves, the support check still holds
        got = _admit_partition(s)
        return None if got is None else _end10(*got, reading)
    if event in PARTITION_TIES:                # forced: one position, a partition and another end's condition
        if not pending or s.frozen or s.frame != "ok" or not s.support:
            return None
        why, coordinate = PARTITION_TIES[event]
        got = _admit_partition(s, support=False) if why == END9 else _admit_partition(s)
        if got is None:
            return None
        t, position = got
        if why == END9:
            if reading == "end10_after_9":
                return _end(t, END9)
            ended = _end10(t, position, reading)
            return ended if ended.end is not None else _end(t, END9)
        if reading == "end10_before_4":
            ended = _end10(t, position, reading)
            if ended.end is not None:
                return ended
        return _end(t, why, coordinate)
    if event in ("whole_result", "late_tie_9"):   # the in-flight whole task's result, admitted at position a
        if s.candidate:
            return None
        if event == "late_tie_9" and (not s.partitions or s.frozen):
            return None
        t = replace(s, candidate=True, support=event != "late_tie_9")
        if reading == "since_result":
            pool = ()                          # B1: only partitions admitted at or after the result count
        elif reading == "once_valid":
            pool = s.invalidated + s.partitions
        else:
            pool = s.partitions
        position = f"q{pool[0][1:]}" if reading == "backdated" and pool else "a"
        if event == "late_tie_9" and reading == "end10_after_9":
            return _end(t, END9)
        ended = _end10(t, position, reading, pool)
        if ended.end is None and event == "late_tie_9" and not t.frozen and reading != "no_end9":
            return _end(t, END9)
        return ended
    if event == "r1_invalidate":               # SD-175, C27 (a): the split fails lint; a discharged part is kept
        if not s.partitions or s.parts not in ("open", "one"):
            return None
        t = replace(s, partitions=(), invalidated=s.invalidated + s.partitions, parts="none",
                    retained=s.retained or s.parts == "one", amended=_amend(s, "T"),
                    contract="loose_uncovered" if s.contract == "loose_uncovered" and reading != "tighten_covers" else "r1")
        if s.candidate and s.end is None:      # the tightening stales a pending X's result and review (I3)
            t = replace(t, stale=s.stale or "restorable", review_current=False if s.review == "pass" else True)
        return _reread(t, reading)
    if event == "repartition":                 # a part's re-partition: never a whole partition
        if not s.partitions or s.parts not in ("open", "one") or s.repartitioned:
            return None
        return _reread(replace(s, repartitioned=True), reading)
    if event in ("part_outside", "part_inside"):  # a part's integration outside or inside Δ(X)
        if not s.partitions or s.parts not in ("open", "one"):
            return None
        t = replace(s, parts="one" if s.parts == "open" else "done")
        if not (s.candidate and s.end is None):
            return t
        if event == "part_inside":             # an own-unit move: end 3, held under a freeze
            return replace(t, own_moved=True) if s.frame == "freeze" else _end(t, "3 own-unit move")
        t = replace(t, support=False)          # §5.10 (b): the part's enactment is the same work
        if s.frame != "ok" or s.frozen or reading == "no_end9":
            return t
        return _end(t, END9)
    if event == "item_review":                 # the item-level review discharges the composite (§13.7)
        return replace(s, parts="discharged") if s.partitions and s.parts == "done" else None
    raise ValueError(event)


def apply(s: State, event: str, reading: str = "settled") -> State | None:
    """The state after ``event``, or None where it cannot happen."""

    if event in PARTITION_EVENTS:
        return _partition_event(s, event, reading)
    if not s.candidate:
        return s if event == "unrelated" else None
    if s.end is not None:
        if event == "unrelated":
            return s
        if event == "unfreeze" and s.frame == "freeze":
            return replace(s, frame="ok", own_moved=False)  # the lift revives nothing: every end is a latch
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
        if reading == "no_end9" or s.frame == "conflict" or s.frozen:
            return t                           # no end 9 on /1 to /3 (7a-R1, SD-229)
        return _end(t, END9)
    if event == "support_restored":
        return replace(s, support=True) if not s.support else None
    if event in TIES:                          # one head: another end's condition and end 9's
        if s.frame != "ok" or not s.support or s.frozen:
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
        if reading == "end10_framed" and t.partitions:
            ended = _end10(t, "lift", reading)
            if ended.end is not None:
                return ended
        if not t.support and reading != "no_end9" and not s.frozen:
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
          "adverse_relieved", "support_fails", "support_restored", "own_unit_reverted", *TIES, *PARTITION_EVENTS)


def reachable(depth: int = 8, reading: str = "settled", starts: tuple = STARTS) -> set[State]:
    seen = set(starts)
    frontier = set(starts)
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


def strands(depth: int = 8, reading: str = "settled", starts: tuple = STARTS) -> list[State]:
    return sorted((s for s in reachable(depth, reading, starts) if stranded(s, reading)), key=repr)


def state_after(events, reading: str = "settled", start: State = State()) -> State | None:
    s = start
    for e in events:
        s = apply(s, e, reading)
        if s is None:
            return None
    return s


def run(events, reading: str = "settled", start: State = State()):
    """(derived obligations, item route, end) after ``events`` from ``start``; None where one cannot happen."""

    s = state_after(events, reading, start)
    if s is None:
        return None
    obs, route = derive(s, reading)
    return obs, route, s.end
