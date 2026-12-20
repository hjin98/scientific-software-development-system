"""Item obligations and their one route (catalogue §10.4, §13.7, §15.5; SD-37 to SD-41, SD-52, SD-54, SD-55).

An item obligation's identity is its item and the prose and fixed fields of its
accepted revision (SD-52): it is derived while some plan acceptance accepted a
revision of the item with the current work key, so an R1 tightening and a
loosening keep it (the loosened item waits for a new plan acceptance before it is
issuable) and only a prose or fixed-field change derives a new one.

In each state the obligation has exactly one route, in §10.4's order: the
predicate holds (discharged); a pending candidate keeps its own routes; a
standing out-of-scope adverse review of the latest integrated enactment, or a
DISCREPANCY, VIOLATION or out-of-scope NO-PASS of the latest unintegrated result,
goes to the principal; a spent budget goes to the principal; otherwise it is
dispatched again (drift when its outputs moved). Every out-of-scope adverse review
of any integrated enactment is also a routed finding with its own decision keyed
on the review, beside the route (RR-8), and it survives the obligation that
produced it (an amendment, a partition, a superseded part). Such a decision is
answered only by a counting ``AMEND`` or a valid ``PARTITION`` (catalogue §15.5).

A decision owed on an item route follows SD-54's one post-answer rule: it is
keyed on (condition, item revision, the answer it follows); ``ESCALATE`` answers
nothing; an ``AMEND`` that leaves the item unchanged makes it wait until that plan
change integrates, after which a condition that still holds derives the chain's
next decision naming that answer (an ``AMEND`` whose plan change is refused, or
that carries none, is settled at once, reading E31); a lint-valid ``PARTITION``
hands the route to the parts, and an invalid one answers nothing. On the
item-level-no-part chain, which the whole item reads before its parts, a
``PARTITION`` holds the route until its work has integrated; then, like a settled
``AMEND``, a condition that still holds derives the chain's next decision naming
it (reading E32).
Once a chain holds 3 counted answers (SD-55), each further decision of it is held
for human attention and only an authenticated human's answer counts; a
``CHALLENGE`` counts only on a held decision and waits for its adjudication. A
fence (§22.3) routes first (route 1; gate-lift plan R85): an unanswered fence attention waits on the human, a
kept fence routes ``COORDINATE:kept-fence`` keyed per fence until a coordination decision answers it, a re-applied
one continues to drift's re-dispatch, and a late publication with no fence decision leaves route 1 to the late
attention, the event's one decision.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, replace
from functools import cached_property
from typing import Any

from ssds.content import Item, ItemPart
from ssds.ledger.read import CUTOVER_RULESET

from .context import derived_context
from .plans import contained, partition_violations, resolve, work_key
from .frames import in_enactment_frame
from .obligations import COORDINATE
from .state import F, P, T, a19, triple_key

RECURRENCE = 3  # SD-55
#: I6's bound before A12: the wait shown on an item whose pending candidate adopts (its own ``A`` not empty, I11)
ADOPTING_WAIT = "an adopting integration: unsupported until A12"
IMPLEMENTER_KINDS = frozenset({"IMPLEMENT", "REPAIR", "MIGRATE", "AUTHOR", "DOCUMENT"})
ITEM_ROUTE_OUTCOMES = frozenset({"AMEND", "PARTITION", "DECLINE", "CHALLENGE", "ESCALATE"})
#: What answers a decision keyed on one record (an out-of-scope NO-PASS, a DISCREPANCY; catalogue §15.5).
RECORD_DECISION_ANSWERS = frozenset({"AMEND", "PARTITION"})


def _integrated_changes(history: Any, position: int) -> set[str]:
    """§1.2/§10.4: /4 mode-only work retains its subject terms and outputs.

    Read the existing effect-keyed owner on the two admitted states. Older
    systems keep their recorded revision-based interpretation.
    """
    from ssds.content import write_set
    from .modes import write_modes

    before, after = history.view(position - 1), history.view(position)
    if history.ruleset(position - 1)['system'] == CUTOVER_RULESET:
        return set(write_set(before, after,
                             write_modes(before.structure, history.modes(position - 1), complete=True),
                             write_modes(after.structure, history.modes(position), complete=True)))
    return {u for u in after.structure.units if u not in before.structure.units or before.rev(u) != after.rev(u)}


#: The decisions recurrence detection creates beside the item-route chains (S-10 items 2 and 9; SD-133 (a); SD-150):
#: ``recurrence.discrepancy`` (signal 1's discrepancy part), ``recurrence.revert`` (signal 2), ``recurrence.template``
#: (3) and ``recurrence.family`` (4), each a ``COORDINATE`` whose target names its signal under ``recurrence``. Signal
#: 1's chain part is the chains' held decisions (``held``).
RECURRENCE_SIGNALS = frozenset({"discrepancy", "revert", "template", "family"})


def declinable(decision: Any) -> bool:
    """Whether ``DECLINE`` can answer an item decision, from its key alone (catalogue §15.5's decision table: on an
    item route "for a kept fence also ``DECLINE``"; §31.4: "a ``DECLINE`` is refused for any other decision on an item
    obligation"; gate-lift plan R140): a route decision whose condition is ``kept-fence``, and nothing else. The one
    predicate ``ItemObligation._counts``, ``Items.counts_for`` and Admission's step 7 (``_decision_codes``) read."""

    target = decision.target
    return isinstance(target, dict) and target.get("condition") == "kept-fence"


def memory_owed(s: Any) -> bool:
    """Memory slots are owed in ``s`` only where the PEM reader is pinned and a PEM root is named (C3, SD-149;
    S-10 §O-9: with no ``pem_root`` every PEM duty stays E3)."""

    return s.pem.named is not None


def tag_candidates(s: Any, item: Item | None) -> tuple[str, ...]:
    """The tag matches of §16.11 (d)(4) for ``item``'s ``memory.terms`` in ``s`` (gate-lift L2c): every entry the
    reader lists whose tags equal a term after ``norm``, before placement on a stronger path or the cap (S-10 item
    6), so the occasion reads the match itself, not the brief's listing. Empty with no terms, where the reader is
    unpinned or names no PEM root, and while it is ``UNREADABLE`` (§16.11 (g): no candidate is derived)."""

    contract = item.contract if item is not None else None
    if contract is None or not contract.memory_terms:
        return ()
    return s.pem.tag_matches(contract.memory_terms) if s.pem.named is not None else ()


def tag_match(s: Any, item: Item | None = None) -> bool:
    """C1's ``policy:tag_match`` occasion: ``[pem] triggers`` names ``tag_match`` and the set is non-empty."""

    return "tag_match" in s.policy.pem_triggers and bool(tag_candidates(s, item))


def recurrence_decision(o: Any) -> bool:
    """A decision recurrence detection creates (§15.7: signals 2-4, SD-133, and signal 1's ``recurrence.discrepancy``,
    SD-150): its brief carries the convergence duty."""

    target = o.target
    return o.kind == "COORDINATE" and isinstance(target, dict) and target.get("recurrence") in RECURRENCE_SIGNALS


def held(o: Any) -> bool:
    """A chain decision held for human attention once its chain holds ``RECURRENCE`` answers (SD-55): signal 1 of
    §15.7 (G2 register §10.2/§15.5 row, SD-133). Chain decisions are keyed on a condition and held by the principal
    until held for the human (``ItemObligation._held``)."""

    from .workflow import HUMAN

    target = o.target
    return o.kind == "COORDINATE" and isinstance(target, dict) and "condition" in target and o.holder == HUMAN


def recurrence_occasion(o: Any) -> bool:
    """§16.11 (b)'s recurrence row fires on ``o``: a held chain decision or a detected recurrence decision (signals
    2-4, and signal 1's discrepancy part, SD-150)."""

    return held(o) or recurrence_decision(o)


def decision_memory_slots(s: Any, o: Any) -> frozenset[str]:
    """The memory slots a coordination task answering ``o`` owes (S-10 items 2 and 9; SD-133): ``pem_activation``
    on a recurrence decision a principal holds (E2); none on one the human holds, including a held chain decision
    or L8n's direct human carrier (SD-133 (b)). The carrier result owes claims only. ``historical_applicability``
    follows an activating answer, which only the result shows (conformance)."""

    from .plans import ASSESSMENT, RECURRENCE, memory_slots
    from .workflow import PRINCIPAL

    if not recurrence_decision(o) or o.holder != PRINCIPAL:
        return frozenset()
    return memory_slots({RECURRENCE: ASSESSMENT}, owed=memory_owed(s))


@dataclass(frozen=True)
class Enactment:
    task: str
    result: str  # the TASK_RESULT that ends the task
    position: int
    transformation: str | None
    outcome: str
    integrated: int | None  # the position of its integration
    refused: bool  # an integration of it was refused


@dataclass(frozen=True)
class Partition:
    """A ``PARTITION`` decision's split of an item revision's execution (§13.7; reading E32)."""

    decision: str
    position: int
    parts: tuple[tuple[frozenset[str], tuple[str, ...]], ...]  # (obligation ids, write scope entries)
    order: frozenset[tuple[int, int]]
    replaces: str | None = None  # the part obligation it re-partitions; None for the whole item


@dataclass(frozen=True)
class Route:
    route: str
    decisions: tuple[Any, ...]  # open decision obligations derived beside or by the route


class PendingReading:
    """A pending candidate and its ends (the integration design I1), the one owner of I1's end functions, read for an
    item obligation (or a part's) and, generalized where they do not read the item contract, for a ``CONTRACT``
    obligation's candidate (gate-lift plan R124, SD-181): ``ContractCandidate``. The hooks are what differs: the
    write scope end 5 reads (``_scope_at``), the holder at an earlier position (``_holder_at``), the contract whose
    budget a ``REVALIDATE`` spends (``_budget_contract``), the governing units end 4 reads and the ends a principal's
    candidate adds (``_extra_end``)."""

    obligation: Any

    @cached_property
    def enactments(self) -> tuple[Enactment, ...]:
        out = []
        for rid in self.s.of_kind("TASK_RESULT"):
            record = self.s.record(rid)
            if (record.get("binding") or {}).get("obligation") != self.obligation.id:
                continue
            target = record["target"]
            x = target.get("transformation")
            task = target["task"]
            integrated = self.s.integrated.get(task) if x and self.s.enactment(x) == task else None
            out.append(Enactment(task, rid, self.s.position_of(rid), x, record["outcome"], integrated,
                                 x in self.items.refused))
        return tuple(sorted(out, key=lambda e: (e.position, e.result)))

    def reviews(self, transformation: str) -> list[str]:
        out = []
        for rid in self.s.of_kind("REVIEW"):
            record = self.s.record(rid)
            if record["target"].get("transformation") != transformation:
                continue
            if self.s.acts(rid) or in_enactment_frame(self.s, record["frame"], transformation):  # X's or X''s (L4b)
                out.append(rid)
        return out

    def adverse_reviews(self, transformation: str) -> list[str]:
        return [r for r in self.reviews(transformation)
                if self.s.record(r)["outcome"] == "NO_PASS" and self.d.j.stands_adverse(r)]

    @cached_property
    def pending(self) -> Enactment | None:
        """The latest iteration's candidate while it has not ended (the integration design I1; gate-lift plan §4.6,
        L4d): its current result complete, not integrated (end 1), not refused on its merits (end 2), and no latched
        end (``candidate_end``). A state-dependent ``INCOMPLETE`` and a live freeze leave it pending (SD-165, R49)."""

        if not self.enactments:
            return None
        latest = self.enactments[-1]
        if not latest.transformation or latest.integrated is not None or latest.refused:
            return None
        if self.s.record(self.current_result(latest))["outcome"] != "COMPLETE":
            return None  # the current result's outcome (R46): x's, or its latest re-attestation's
        return None if self.candidate_end is not None else latest

    @property
    def pending_adopts(self) -> bool:
        """The pending candidate's ``X`` has ``A`` not empty: before A12 it meets ``SCHEMA_UNSUPPORTED`` on every
        integration and is not ended (the integration design I6's bound, I11)."""

        from .frames import transformation_of

        pending = self.pending
        t = transformation_of(self.s, pending.transformation) if pending is not None else None
        return t is not None and bool(t.adopts)

    def current_result(self, enactment: Enactment) -> str:
        """The candidate's current result (R46; the design I3): its latest admitted re-attestation, else ``x``."""

        from .reattest import current_result

        return (current_result(self.s, enactment.transformation) if enactment.transformation else None) \
            or enactment.result

    @cached_property
    def candidate_end(self) -> tuple[str, int, str | None] | None:
        """``(end, position, record)``: the first of I1's latched ends of the latest candidate, scanning the admitted
        positions from its result's admission on where something it reads changed, or ``None`` while it is pending.
        Ends 3, 3a, 4, 5, 8 and, on ``ssds-rules/4``, 10 and 9 latch (the design I1; R48; revisions 17 and 19): a
        revert, a later relief, a re-partition or an R1 invalidation revives nothing. At one position they are read in
        the order 3a, 3, 5, 8, 4, 10, 9 (SD-278, SD-282). End 7 is inert
        until A12: an adopting result is admissible (R32), but adopting integrations are refused (I11). End 6 is the
        obligation itself no longer derived."""

        if not self.enactments:
            return None
        latest = self.enactments[-1]
        if not latest.transformation or latest.integrated is not None:
            return None
        for k in self._candidate_positions(latest):
            found = self._end_at(latest, k)
            if found is not None:
                return found
        return None

    def _candidate_positions(self, latest: Enactment) -> list[int]:
        """Every admitted position from the result's admission on (Astra's L4c-L4d check K2): an end can first hold
        at any entry, not only at a head move or a record in the candidate's frame. A challenge's adjudication, for
        one, revokes a frozen subject without moving the head or naming ``X`` (I1 end 3a), and a latch must not
        depend on which later positions happen to be sampled."""

        return list(range(latest.position, self.s.n + 1))

    def _end_at(self, latest: Enactment, k: int) -> tuple[str, int, str | None] | None:
        from .frames import frame_at, transformation_of
        from .trust import trust_roots
        from .workflow import Workflow
        from .writescope import outside_scope

        s, h = self.s, self.s.h
        x = transformation_of(s, latest.transformation)
        if x is None:
            return None
        try:
            frame = frame_at(h, k, x, latest.task)
            reason = frame.no_frame
        except Exception:  # an unreadable tree: no frame can be read, so nothing in it can be current (§7.4)
            return ("3a no frame (unreadable)", k, None)
        if reason in ("conflict", "ill-formed"):
            return (f"3a no frame ({reason})", k, None)
        if reason == "freeze":
            at = Workflow.historical(h, k).s
            for finding in frame.structural.findings:
                subject = at.view.structure.subj(finding.unit) if finding.unit in at.view.structure.units else None
                if subject and at.status1(triple_key(*at.subject_triple(subject))) == "REVOKED":
                    return ("3a no frame (REVOKED)", k, None)  # a freeze that can no longer lift (the design I1)
        elif frame.own_unit_moved:
            return ("3 own-unit move", k, None)
        if reason is None:
            scope = self._scope_at(k)
            if scope is not None and outside_scope(frame, *scope):
                return ("5 out of scope", k, None)
        # end 8 reads the envelope the integrating request must be bound to: X's first submitter's, s.enactment(x)
        # (§11.5 (3); I1 end 8), never a re-submission's, whose task is not X's enactment (same-family check B1)
        issued = self._issue_key(self.w.submitting_result(latest.transformation) or latest.result)
        if issued is not None:
            key, issued_at = issued
            roots = trust_roots(h.chain.entries[: k + 1])
            compromised = roots.compromised.get(key)
            if key in roots.retired or compromised is not None and isinstance(issued_at, int) \
                    and issued_at >= compromised:
                # the producing envelope's key retired or rotated away, or compromised from a position at or before
                # the envelope's issue (catalogue §25.2; authenticate.py's boundary, check K4): no integrating request
                # bound to it can authenticate (§8.3 step 3, §11.5 (3); the design I1 end 8)
                return ("8 unbindable", k, None)
        found = self._iteration_end(latest, k)
        if found is None:
            # end 10 after end 4 and before end 9, read under a live freeze too: a partition needs no frame (SD-282)
            found = self._partitioned_at(k)
        if found is None and reason is None and self._judged_content_moved(latest.transformation, k):
            return ("9 judged content moved", k, None)
        return found

    def _judged_content_moved(self, transformation: str, k: int) -> bool:
        """I1's end 9 at position ``k`` (the integration design revision 17; SD-268 (b), stakeholder record item 145):
        on ``ssds-rules/4``, the system in force at ``k``, ``D_k[X]`` exists and the support check fails there, so no
        passing review of ``X`` can support an integration of it (Manual §5.10 (b), §8.3 step 7) and the next iteration
        follows (catalogue §10.4). The check has one owner, ``Judgments.same_work_content`` (SD-268 (a)), the function
        the support check and the review minimum's coverage read on ``/4``; it depends only on ``id(X)`` and the history
        up to ``k``. Its reach is every byte of ``W``, a shared composite's bytes ``X`` never wrote included (SD-274).
        ``ssds-rules/1`` to ``/3`` are frozen (7a-R1, SD-229): no end 9 there.

        It is read last at ``k``, after ends 3, 3a, 5, 8 and 4 (and a ``CONTRACT`` candidate's added ends): the number
        is a label only, and where another end holds at the same head that end is recorded, so end 9 names only a move
        no other end does (the precedence integration design revision 18 states, accepted by SD-278, stakeholder
        record item 147). A latch, as end 3: ``candidate_end`` stops at the first position, so a later head that
        satisfies the check again revives nothing."""

        from ssds.ledger.read import CUTOVER_RULESET

        if self.s.h.ruleset(k)["system"] != CUTOVER_RULESET:
            return False
        return not self.d.j.same_work_content(transformation, k)

    def _issue_key(self, result: str) -> tuple[str, int | None] | None:
        """The producing envelope's ``(issue_key_id, issued_at_position)``, read from the stored binding object."""

        digest = (self.s.record(result).get("binding") or {}).get("envelope")
        data = self.s.h.objects.get(digest) if isinstance(digest, str) else None
        try:
            envelope = json.loads(data)["envelope"]  # type: ignore[arg-type]
            key = envelope["issue_key_id"]
        except (TypeError, ValueError, KeyError):
            return None
        position = envelope.get("issued_at_position")
        position = position if isinstance(position, int) and not isinstance(position, bool) else None
        return (key, position) if isinstance(key, str) else None

    def _iteration_end(self, latest: Enactment, k: int) -> tuple[str, int, str | None] | None:
        """I1's end 4 at position ``k``: an iteration route of the current result (catalogue §10.4). A result-intrinsic
        ``INCOMPLETE``, a ``VIOLATION`` or ``DISCREPANCY``, a standing adverse review of X, or a standing adverse
        prospective acceptance in X's frame (R39, which routes ``COORDINATE(plan)``). A state-dependent ``INCOMPLETE``
        is a wait, not an end (SD-165)."""

        from .conformance import DISCREPANCY, INCOMPLETE, VIOLATION
        from .workflow import Workflow

        w = self.w if k == self.s.n else Workflow.historical(self.s.h, k)
        if latest.result not in w.s.records:
            return None
        at_item = self._holder_at(w, k)
        result = at_item.current_result(latest) if at_item is not None else latest.result
        if w.s.record(result)["outcome"] != "COMPLETE":
            return ("4 re-attestation not COMPLETE" if result != latest.result else "4 not COMPLETE", k, result)  # I3: x2's outcome takes the iteration route
        revoked = w.d.j.upheld(result)
        if revoked is not None:
            # R56: a standing upheld challenge revokes the current result; nothing restores it and a re-attestation
            # would bypass the ruling, so it is an iteration route of X's current result (I1 end 4; the same-family
            # check T1), as a freeze on a REVOKED subject is end 3a
            return ("4 current result revoked", k, revoked)
        from .reattest import other_answers, revalidate_id, spending_answers

        rv = revalidate_id(result, self.obligation.id)
        answers = other_answers(w.s, rv)
        for rid in answers:
            if w.s.record(rid)["outcome"] != "COMPLETE":
                # the design I3: an implementer who finds that X must change returns a non-COMPLETE outcome, so the
                # next iteration follows (I1 end 4), whether or not it re-submits X (Astra's W2)
                return ("4 revalidation not COMPLETE", k, rid)
        contract = at_item._budget_contract if at_item is not None else None
        answers = spending_answers(w.s, rv)
        if answers and contract is not None and len(answers) >= contract.budget:
            # the REVALIDATE task's budget, the resolved contract's, spent by answers that restore nothing: the route
            # is COORDINATE(plan) (the design I3's budget rule; R54 revised)
            return ("4 revalidation budget spent", k, answers[-1])
        if (w.s.record(result).get("binding") or {}).get("role") == "INVESTIGATOR" \
                and w.result_stale(latest.transformation, result):
            return ("4 investigator result stale", k, result)  # I3's interim until SD-120 (§12.3 lists no REVALIDATE)
        conformance = w.conformance(result)
        # R52: outcome_consistent read in its result-intrinsic form (step 7's, whose "unmet" counts only what the
        # result decides), so evidence a runner has yet to realize is a wait, never a DISCREPANCY ending X (SD-165)
        failing = {h.cls for h in conformance.hits if h.template != "FAITHFULNESS.outcome_consistent"} | {
            h.cls for h in conformance.result_only}
        if {VIOLATION, DISCREPANCY} & failing:
            return ("4 conformance", k, result)
        if any(hit.cls == INCOMPLETE for hit in conformance.result_only):
            return ("4 result-intrinsic INCOMPLETE", k, result)
        extra = self._extra_end(w, latest, result, k)
        if extra is not None:
            return extra
        at = at_item
        if at is not None and at.adverse_reviews(latest.transformation):
            return ("4 adverse review", k, at.adverse_reviews(latest.transformation)[0])
        needed = None
        for rid in w.s.of_kind("ACCEPTANCE"):
            record = w.s.record(rid)
            if record["outcome"] == "FAIL" and in_enactment_frame(w.s, record["frame"], latest.transformation) \
                    and w.d.j.stands_adverse(rid):
                if needed is None:
                    needed = self._needed_subjects(latest, k, at)
                if record["target"].get("subject") in needed:
                    return ("4 adverse prospective acceptance", k, rid)  # R39: §10.2's COORDINATE(plan)
        return None

    def _needed_subjects(self, latest: Enactment, k: int, at: "PendingReading | None") -> frozenset[str]:
        """The subjects ``X``'s enactment condition needs (the design I1 end 4, "of a subject its enactment condition
        needs"; check K5): those of the units ``X`` changes (``Δ_F(X)``, I2) and those its item names as governing.
        An acceptance in ``X``'s frame of any other subject is not a condition of ``X``; it stays at its own owner."""

        from .frames import frame_at, transformation_of

        x = transformation_of(self.s, latest.transformation)
        out: set[str] = set()
        try:
            frame = frame_at(self.s.h, k, x, latest.task) if x is not None else None
        except Exception:
            frame = None
        if frame is not None:
            structure = frame.structure
            out |= {structure.subj(u) for u in frame.own_units if u in structure.units and structure.subj(u)}
        view = self.s.h.view(k)
        for unit, _ in (at if at is not None else self)._governing:
            if unit in view.structure.units and view.structure.subj(unit):
                out.add(view.structure.subj(unit))
        return frozenset(out)

    def state_waits(self, revalidating: bool = False) -> tuple[str, ...]:
        """What a pending candidate waits on at this head (the design I1's waits; SD-165; R49), each by its cause
        (Astra's whole-L4 check W5): a live freeze on its challenge's adjudication; a state-dependent ``INCOMPLETE``
        on evidence a runner realizes in a frame, on the route that restores it (R49, R68); any other state-dependent ``INCOMPLETE`` (a
        memory template's, §16.11) on its own route, which for a stale HAS is ``REVALIDATE(x)`` (I3).
        ``revalidating``: the waits of ``REVALIDATE(x)`` itself, which a re-attestation with a fresh HAS answers, so
        the memory templates', evidence and check waits are not among them (R68)."""

        from .conformance import INCOMPLETE
        from .frames import frame_at, transformation_of

        pending = self.pending
        if pending is None:
            return ()
        out = []
        x = transformation_of(self.s, pending.transformation)
        frame = frame_at(self.s.h, self.s.n, x, pending.task) if x is not None else None
        if frame is not None and frame.no_frame == "freeze":
            out.append("ADJUDICATE(c): a challenge freezes the candidate's structure (SD-165)")
            return tuple(out)
        conformance = self.w.conformance(self.current_result(pending))
        incomplete = [h for h in conformance.hits if h.cls == INCOMPLETE]
        if not revalidating and any(h.waits or h.template == "OBLIGATION.required_evidence" for h in incomplete):
            # R68 (gate-lift plan §4.7): the routes that restore it, now that frames derive evidence (SD-167)
            from .frames import frame_destination

            destination = frame_destination(self.s.h, self.s.n, x) if x is not None else None
            # read from their owner, not ``w.obligations``, whose waiting attention reads this readiness
            routes = sorted({f"{o.kind} {o.id[:19]}" for o in self.w._frame_evidence_cached()
                             if destination is not None and o.target.get("frame") == destination[0]})
            from .conformance import RUNNER

            checks = sorted({h.template for h in incomplete if h.waits and h.template in RUNNER})
            for route in routes:
                out.append(f"frame evidence: {route}")
            for template in checks:
                out.append(f"the designated runner's check execution of {template} on "
                           f"{destination[1][:12] if destination else 'the frame commit'}")
            if not routes and not checks:
                out.append("frame evidence: no route is derived for it (a specification evidencing no claim, R72, or "
                           "a frame that does not exist)")
        other = sorted({h.template for h in incomplete if not h.waits and h.template != "OBLIGATION.required_evidence"})
        if other and not revalidating:
            if conformance.has_restorable:
                out.append("REVALIDATE(x): the result's HAS went stale (§16.11 (f); the design I3)")
            else:
                out.append(f"conformance INCOMPLETE on {', '.join(other)}: its own route, not this candidate's review")
        return tuple(out)

    # -- the hooks -----------------------------------------------------------------------------------------------

    def _scope_at(self, k: int) -> tuple[Any, str | None] | None:
        """End 5's write scope at position ``k`` (entries, and the principal's plan for R118's manifest reading), or
        None when there is none to read."""

        raise NotImplementedError

    def _holder_at(self, w: Any, k: int) -> "PendingReading | None":
        """This holder in ``w``, the workflow at position ``k`` (itself at the head)."""

        raise NotImplementedError

    @property
    def _budget_contract(self) -> Any:
        """The contract whose budget a ``REVALIDATE`` task spends (the design I3), or None."""

        return None

    @property
    def _governing(self) -> tuple[tuple[str, str], ...]:
        """The governing units an enactment condition needs (end 4's prospective acceptance, check K5)."""

        return ()

    def _extra_end(self, w: Any, latest: Enactment, result: str, k: int) -> tuple[str, int, str | None] | None:
        """An end this holder's candidate adds to I1's (none for an item)."""

        return None

    def _partitioned_at(self, k: int) -> tuple[str, int, str | None] | None:
        """I1's end 10 at position ``k`` (none for a part or a ``CONTRACT`` candidate: ``ItemObligation``)."""

        return None


class ItemObligation(PendingReading):
    """One item obligation in one state."""

    #: For a part obligation: (partition decision, part index, the share's obligations, its write scope).
    share: tuple[str, int, frozenset[str], tuple[str, ...]] | None = None

    def __init__(self, items: "Items", unit: str, plan: str, part: ItemPart) -> None:
        self.items = items
        self.w = items.w
        self.s = items.w.s
        self.d = items.w.d
        self.unit = unit
        self.plan = plan
        self.part = part
        self.item: Item = part.parsed  # type: ignore[assignment]

    def part_obligation(self, partition: Partition, index: int) -> "ItemObligation":
        part = ItemObligation(self.items, self.unit, self.plan, self.part)
        obligations, scope = partition.parts[index]
        part.share = (partition.decision, index, obligations, scope)
        part.whole = self
        return part

    @property
    def required_slots(self) -> list[str]:
        """The slots its result owes as issued: those the item triggers and those its contract names (§13.5), and
        the memory slots its occasions owe (§16.11 (c), (h)). The result's conformance adds what only the result
        shows: an occasion detected on its candidate, and ``historical_applicability`` when an answer activates."""

        from .plans import closeout_owed, memory_slots, required_slots

        memory = memory_slots(self.occasions, owed=memory_owed(self.s), closeout=closeout_owed(self.item))
        return sorted(required_slots(self.item) | set(self.item.contract.slots if self.item.contract else ()) | memory)

    @property
    def occasions(self) -> dict[str, str]:
        """The memory occasions its contract and write scope fire (§16.11 (b); S-10 item 2): the declared ones, as
        issued, and ``policy:tag_match`` where ``[pem] triggers`` names it and the tag matches are not empty (L2c)."""

        from .plans import occasions

        return occasions(self.item, self.write_units, self.s.policy.pem_mature, tag_match=tag_match(self.s, self.item))

    @property
    def write_units(self) -> set[str]:
        """The units its write scope holds at the current head."""

        from .plans import units_in

        if self.item.contract is None:
            return set()
        atoms, _ = resolve(self.s.view, self.share[3] if self.share is not None else self.item.contract.write_scope)
        return set(units_in(self.s.view, atoms))

    # -- I1's hooks (``PendingReading``) ---------------------------------------------------------------

    def _scope_at(self, k: int) -> tuple[Any, str | None] | None:
        """The item (or part) as it is at ``k``, never today's: a later amendment neither backdates nor erases an end
        (check K1)."""

        from .workflow import Workflow

        at = self if k == self.s.n else Workflow.historical(self.s.h, k).items.of(self.obligation.id)
        contract = at.item.contract if at is not None else None
        if contract is None:
            return None
        return (at.share[3] if at.share is not None else contract.write_scope), None

    def _holder_at(self, w: Any, k: int) -> "ItemObligation | None":
        return w.items.of(self.obligation.id) if k != self.s.n else self

    def _partitioned_at(self, k: int) -> tuple[str, int, str | None] | None:
        """I1's end 10, "execution partitioned" (the integration design revision 19; SD-282, stakeholder record item
        149), of the whole item's candidate at position ``k``: on ``ssds-rules/4``, the same whole obligation resolved
        in the historical state at ``k`` has a counted, lint-valid whole-item ``PARTITION`` (``replaces is None``)
        admitted under ``/4`` at some ``q <= k`` (``partitions``, with its counting and lint owners). The first such
        partition by ``(position, record id)`` is recorded, its record id kept for provenance only. So an
        already-pending candidate ends at the partition's admission, and a whole result admitted while a valid
        whole-item partition is in force ends at its own admission (the coordinator's reading of SD-282). Validity is
        the state at ``k``'s: a partition invalidated before ``k`` does not qualify, and a latched end survives a
        later invalidation, re-partition or part integration. It reads no frame (a live freeze does not hide it) and
        never this candidate's ``pending``, ``route`` or ``candidate_end``. ``ssds-rules/1`` to ``/3`` are frozen
        (7a-R1, SD-229): no end 10, and no earlier partition is read as a ``/4`` event."""

        from ssds.ledger.read import CUTOVER_RULESET

        from .workflow import Workflow

        if self.share is not None:
            return None  # the whole item's candidate only: a part keeps §13.7's rules
        h = self.s.h
        if h.ruleset(k)["system"] != CUTOVER_RULESET:
            return None
        at = self if k == self.s.n else Workflow.historical(h, k).items.of(self.obligation.id)
        if at is None or at.share is not None:
            return None  # not derived at k (end 6 is the obligation itself no longer derived)
        for partition in at.partitions:  # ascending (position, record id): ``_discover``'s order
            if partition.replaces is None and h.ruleset(partition.position)["system"] == CUTOVER_RULESET:
                return ("10 execution partitioned", k, partition.decision)
        return None

    @property
    def _budget_contract(self) -> Any:
        return self.item.contract

    @property
    def _governing(self) -> tuple[tuple[str, str], ...]:
        return tuple(getattr(self.item, "governing", ()) or ())

    # -- identity (SD-52) ------------------------------------------------------------------------

    @cached_property
    def key(self) -> str:
        return work_key(self.item, self.s.plans.prose(self.part))

    @cached_property
    def obligation(self) -> Any:
        from .workflow import IMPLEMENTER as IMPLEMENTER_ROLE
        from .workflow import INVESTIGATOR, make

        holder = IMPLEMENTER_ROLE if self.item.kind in IMPLEMENTER_KINDS else INVESTIGATOR
        target: dict[str, Any] = {"item": self.unit}
        if self.share is not None:
            target.update({"partition": self.share[0], "part": self.share[1]})
        return make(self.item.kind, target, {"key": self.key}, holder=holder, plan=self.plan)

    @cached_property
    def derived(self) -> bool:
        """Some acting, unsuperseded plan acceptance accepted a revision of the item with this work key."""

        for rid in self.s.of_kind("PLAN_ACCEPTANCE"):
            record = self.s.record(rid)
            if record["outcome"] != "ACCEPTED" or not self.s.acts(rid) or self.s.superseded(rid):
                continue
            for named in record["fields"]["items"]:
                if named["unit"] != self.unit:
                    continue
                found = self.s.plans.item_at(self.unit, named["rev"])
                if found is not None and isinstance(found[1].parsed, Item) and \
                        work_key(found[1].parsed, self.s.plans.prose(found[1], found[0])) == self.key:
                    return True
        return False

    # -- enactments, iterations, outputs (§10.3, §10.4) ----------------------------------------------

    @property
    def iterations(self) -> int:
        return len(self.enactments)

    @property
    def budget(self) -> int:
        return self.item.contract.budget if self.item.contract is not None else 0

    @property
    def budget_spent(self) -> bool:
        return self.iterations >= self.budget

    @cached_property
    def integrated(self) -> tuple[Enactment, ...]:
        return tuple(e for e in self.enactments if e.integrated is not None)

    @property
    def latest_integrated(self) -> Enactment | None:
        return max(self.integrated, key=lambda e: e.integrated) if self.integrated else None

    @cached_property
    def outputs(self) -> dict[str, str]:
        """``out(o)``: units its integrated enactments changed, at their revisions after its latest integration."""

        h = self.s.h
        changed: set[str] = set()
        for e in self.integrated:
            changed.update(_integrated_changes(h, e.integrated))
        latest = self.latest_integrated
        if latest is None:
            return {}
        view = h.view(latest.integrated)
        return {u: view.rev(u) for u in sorted(changed) if u in view.structure.units}

    @property
    def moved(self) -> bool:
        return any(u not in self.s.view.structure.units or self.s.cur(u) != r for u, r in self.outputs.items())

    def drift_changes(self) -> list[dict[str, Any]]:
        """What moved ``out(o)`` since its latest integration (§10.4, §16.3): per moved output, each admitted
        change of it, its entry and whether an integration (and of which item) or an absorption made it."""

        latest = self.latest_integrated
        if latest is None:
            return []
        h, out = self.s.h, []
        for unit, rev in sorted(self.outputs.items()):
            for k in range(latest.integrated + 1, self.s.n + 1):
                before, after = h.view(k - 1), h.view(k)
                was = before.rev(unit) if unit in before.structure.units else None
                now = after.rev(unit) if unit in after.structure.units else None
                if was == now:
                    continue
                change: dict[str, Any] = {"unit": unit, "position": k, "entry": h.chain.entries[k].digest, "rev": now}
                integration = h.integrations.get(k)
                if integration is not None and integration.transformation:
                    result = self.w.submitting_result(integration.transformation)
                    named = (self.s.record(result).get("binding") or {}).get("item") if result else None
                    change.update(made_by="integration", transformation=integration.transformation,
                                  item=named.get("unit") if isinstance(named, dict) else None)
                else:
                    change["made_by"] = "absorption"
                out.append(change)
        return out

    @property
    def subjects(self) -> frozenset[str]:
        """The subjects its integrated enactments changed (§10.4): for a part, its own and the item's retained
        subjects inside its write scope; for the item itself, every retained subject (re-Reviews of b791215,
        E-B1, and of 89684fb, E-R1)."""

        if self.share is not None:
            structure = self.s.view.structure
            own = frozenset(s for s in (structure.subj(u) for u in self.outputs) if s)
            return own | self.whole._retained_in(self.share[3])
        return self.retained_subjects

    @cached_property
    def retained_subjects(self) -> frozenset[str]:
        """Every subject the item's integrated work changed, by whomever done and under whichever obligation it
        was bound to: the whole item's and every part's of every ``PARTITION`` naming parts of it, a replaced
        part's and a part of a partition an R1 tightening left included, and any result carrying the item's work
        key (§10.4: a re-dispatch never narrows the terms discharge reads; §13.7: a partition splits the
        execution, never the item; SD-52: a tightening keeps the obligation; same-family check of 100c8ae8, R1)."""

        h, ids, changed = self.s.h, self._work_obligations, set()
        for rid in self.s.of_kind("TASK_RESULT"):
            record = self.s.record(rid)
            binding = record.get("binding") or {}
            # the work key derived by its one owner, never the record's own (R41; F-S24c)
            if binding.get("obligation") not in ids and derived_context(self.s, record)[1] != self.key:
                continue
            x, task = record["target"].get("transformation"), record["target"].get("task")
            position = self.s.integrated.get(task) if x and self.s.enactment(x) == task else None
            if position is None:
                continue
            changed.update(_integrated_changes(h, position))
        structure = self.s.view.structure
        return frozenset(s for s in (structure.subj(u) for u in changed if u in structure.units) if s)

    @cached_property
    def _work_obligations(self) -> frozenset[str]:
        """The whole item's obligation and the part obligation of every index of every ``PARTITION`` decision
        naming parts, whether or not it is lint-valid or on a chain now: what the item's work may be bound to."""

        ids = {self.obligation.id}
        for rid, size in self.items.partition_sizes.items():
            for index in range(size):
                part = ItemObligation(self.items, self.unit, self.plan, self.part)
                part.share = (rid, index, frozenset(), ())
                ids.add(part.obligation.id)
        return frozenset(ids)

    def _retained_in(self, scope: tuple[str, ...]) -> frozenset[str]:
        """The retained subjects whose units lie in a write scope: the work a part answers for."""

        from .plans import units_in

        atoms, _ = resolve(self.s.view, scope)
        structure = self.s.view.structure
        held = {structure.subj(u) for u in units_in(self.s.view, atoms)}
        return frozenset(self.retained_subjects & held)

    @cached_property
    def uncovered_subjects(self) -> frozenset[str]:
        """Retained subjects no required part's write scope holds: the whole item answers for them itself."""

        covered = frozenset().union(*(self._retained_in(p.share[3]) for p in self.parts)) if self.parts else frozenset()
        return self.retained_subjects - covered

    @cached_property
    def uncovered_failing(self) -> tuple[str, ...]:
        """The uncovered retained subjects whose terms fail: an adverse condition of the item no part can answer,
        which its decision brief names so a ``PARTITION`` can cover it (reading E32)."""

        return tuple(s for s in sorted(self.uncovered_subjects) if self._subject_terms(frozenset({s})) < T)

    # -- reviews of an enactment and the pending candidate ------------------------------------------

    def out_of_scope(self, review: str) -> bool:
        """A NO-PASS with a finding not within the item's write scope and obligations (catalogue §13.7; reading
        E30): a finding is in scope only when it is typed, names units or an obligation, every unit it names lies
        within the write scope and any obligation it names is the item's. Anything else, and a NO-PASS stating
        no findings, goes to the principal, so a finding is never lost (A8)."""

        findings = self.items.findings_of(review)
        if not findings:
            return True
        contract = self.item.contract
        entries = self.share[3] if self.share is not None else (contract.write_scope if contract else ())
        scope, _ = resolve(self.s.view, entries)
        obligations = set(self.share[2]) if self.share is not None else ({o.id for o in contract.obligations} if contract else set())
        for finding in findings:
            if not isinstance(finding, dict):
                return True
            obligation, units = finding.get("obligation"), finding.get("units")
            if obligation is None and not units:
                return True
            if obligation is not None and obligation not in obligations:
                return True
            if units is None:
                continue
            if not isinstance(units, list) or not units or not all(isinstance(u, str) for u in units):
                return True
            atoms = []
            for unit in units:
                region = self.s.view.regions.get(unit) if unit in self.s.view.structure.units else None
                if not region:
                    return True
                atoms.extend(("span", sp.path, sp.start, sp.end) for sp in region)
            if not contained(self.s.view, atoms, scope):
                return True
        return False

    # -- the predicate and discharge (§10.4) ---------------------------------------------------------

    @cached_property
    def predicate(self) -> int:
        """Clean conformance and a current, qualified, independent passing review of the latest integrated
        enactment; its subjects unblocked; for each subject its integrated enactments changed, every evidence
        obligation its domain requires (``ev``) and no counting disagreement (``qual``), never latched (§10.4,
        SD-36; Phase E review of 09f3505 B1); every gate of the item (reading E30). The minimum of
        :attr:`predicate_terms`."""

        if self.share is None and self.partition is not None:
            return self._composite_predicate
        return min(self.predicate_terms.values())

    @cached_property
    def predicate_terms(self) -> dict[str, int]:
        """The predicate's terms, each a value (§10.4): ``integration`` (an integrated enactment exists),
        ``conformance`` (its current result's, R46), ``objections`` (a part's: no adverse item-level review naming
        it), ``review``, and the subjects' ``status``, ``evidence`` (``ev`` and ``qual``) and ``gates``. What the
        Dispatcher's ``integration_due`` reads, term by term, in the trial of an integration (gate-lift plan §4.9,
        R99). A part's or an unpartitioned item's; a partitioned item's predicate is composite."""

        latest = self.latest_integrated
        if latest is None:
            return {"integration": F}
        terms = {"integration": T, "conformance": T if self.w.conformance(self.current_result(latest)).clean else F}
        if terms["conformance"] == F:
            return terms
        if self.share is not None:
            # an adverse item-level review naming this part is a standing adverse review of it (§13.7)
            terms["objections"] = F if self.whole._objections_naming(self) else T
            if terms["objections"] == F:
                return terms
        terms["review"] = max((self.d.current(r) for r in self.reviews(latest.transformation)
                               if self.s.record(r)["outcome"] == "PASS" and not self.d.j.nonind(r)
                               and self.w.covers_outputs(r, latest.transformation)), default=F)
        terms.update(self._subject_term_parts(self.subjects))
        return terms

    def _subject_terms(self, subjects: frozenset[str]) -> int:
        """The per-head terms every subject of the item's work owes: unblocked, its required evidence (``ev``)
        and no counting disagreement (``qual``), every gate of the item (§10.4)."""

        return min(self._subject_term_parts(subjects).values())

    def _subject_term_parts(self, subjects: frozenset[str]) -> dict[str, int]:
        """:meth:`_subject_terms` by term: ``status``, ``evidence`` (``ev`` and ``qual``) and ``gates``, each ``T``
        when no subject owes it. A blocked or revoked subject is ``F`` with no other term read, as before."""

        from .workflow import NO_ACCEPT_KINDS

        parts = {"status": T, "evidence": T, "gates": T}
        # A19 effect 3 (catalogue §10.4): the gate conjunct alone omits plan, manifest, policy, unclassified and
        # external subjects; status, evidence and every other term still read the whole retained union.
        omitted = NO_ACCEPT_KINDS if a19(self.s) else frozenset()
        for subject in sorted(subjects):
            status = self.s.status1(triple_key(*self.s.subject_triple(subject)))
            if status in ("REVOKED", "BLOCKED"):
                return {**parts, "status": F}
            if status == "PROVISIONAL":
                parts["status"] = min(parts["status"], P)
            a, d = self.d.a, self.d
            for obligation in self.s.evidence.required(subject):
                parts["evidence"] = min(parts["evidence"], a.ev(subject, obligation, self.w._value, d.base, d.j.nonind))
            parts["evidence"] = min(parts["evidence"], a.qual(subject, self.w._value, d.base, d.j.nonind))
            if self.s.view.structure.kind(subject) in omitted:
                continue
            for gate in self.item.gates:
                parts["gates"] = min(parts["gates"], self.d.gterm(subject, gate, self.w._value))
        return parts

    # -- partition and the item-level review (§13.7) ---------------------------------------------------

    @cached_property
    def partitions(self) -> tuple[Partition, ...]:
        """Counted, lint-valid ``PARTITION`` answers on this item's chains, then on its parts' chains (a
        re-partition, over the obligations then undischarged), in order of admission. Retained parts of an
        R1-invalidated split are also roots of discovery: their own valid answers still derive new parts."""

        if self.share is not None:
            return ()
        return self._discover((self, *self._retained_parts))

    def _discover(self, roots: tuple["ItemObligation", ...]) -> tuple[Partition, ...]:
        """The counted, lint-valid ``PARTITION`` answers reachable from ``roots`` (the whole item, and the retained
        parts of an R1-invalidated split), each holder's answer read as what it answers: a whole split on the item,
        a re-partition on a part."""

        found: list[Partition] = []
        frontier: list[ItemObligation] = list(roots)
        seen: set[str] = set()
        while frontier:
            holder = frontier.pop(0)
            for condition in ("budget-spent", "item-level-no-part"):
                past: set[str] = set()
                while True:
                    route, _, _ = holder.chain(condition, frozenset(past))
                    if not route.startswith("partitioned:"):
                        break
                    rid = route.split(":", 1)[1]
                    if rid not in seen:
                        seen.add(rid)
                        spec = holder._valid_partition(rid)
                        if spec is not None:
                            found.append(spec)
                            frontier.extend(self.part_obligation(spec, i) for i in range(len(spec.parts)))
                    if condition != "item-level-no-part":
                        break
                    past.add(rid)  # a later answer on this chain, after its parts were done (R2)
            for rid in holder._record_partitions():
                if rid not in seen:
                    seen.add(rid)
                    spec = holder._valid_partition(rid)
                    if spec is not None:
                        found.append(spec)
                        frontier.extend(self.part_obligation(spec, i) for i in range(len(spec.parts)))
        return tuple(sorted(found, key=lambda p: (p.position, p.decision)))

    def valid_partition(self, rid: str) -> bool:
        """Whether a ``PARTITION`` answer on this holder's decisions names a lint-valid split (reading E32)."""

        return self._valid_partition(rid) is not None

    def _valid_partition(self, rid: str) -> Partition | None:
        """The lint-valid split a ``PARTITION`` answer on this holder's decisions names: over the item's
        obligations, or for a part over that part's (a re-partition, reading E32), recording what it replaces."""

        root = self.whole if self.share is not None else self
        spec = self.items.partition_spec(rid, root, frozenset(self.share[2]) if self.share is not None else None)
        return replace(spec, replaces=self.obligation.id if self.share is not None else None) if spec is not None else None

    def _record_partitions(self) -> list[str]:
        """``PARTITION`` answers to this holder's record-keyed decisions (an out-of-scope NO-PASS, a DISCREPANCY)."""

        out = []
        for o in self._record_decisions(answered=True, identities=True):
            out += [a for a in self.items.answers_to(o.id) if self.s.record(a)["outcome"] == "PARTITION"
                    and self.items.counts_for(o, a, self)]
        return out

    @property
    def partition(self) -> Partition | None:
        """The active split of the whole item, including its later re-partitions. A retained part's answer
        derives children but cannot stand in for the whole-item answer invalidated by R1 (C27(a))."""

        return self.partitions[-1] if any(p.replaces is None for p in self.partitions) else None

    def _warm_retention(self, position: int) -> None:
        """Compute the earlier revisions' retained parts oldest first, so each historical ``_retained_parts`` finds
        its predecessor's already derived: one level of nesting per revision, not one per revision of the item's
        whole history (same-family re-check note 1: RecursionError past about 600 revisions)."""

        from .workflow import Workflow

        h = self.s.h
        boundaries: list[int] = []
        rev = h.view(position).rev(self.unit) if self.unit in h.view(position).structure.units else None
        for k in range(position, 0, -1):
            view = h.view(k - 1)
            before = view.rev(self.unit) if self.unit in view.structure.units else None
            if before != rev:
                boundaries.append(k - 1)
                rev = before
            if before is None:
                break
        for k in reversed(boundaries):
            earlier = Workflow.historical(h, k).items.by_id(self.plan, self.item.id)
            if earlier is None or earlier.key != self.key:
                continue
            earlier._retained_parts  # noqa: B018 - cached; computed here, oldest first

    @cached_property
    def _retained_parts(self) -> tuple["ItemObligation", ...]:
        """C27(a): an invalidating R1 keeps the parts discharged immediately before it.
        Retention survives later drift; it does not make the invalid split answer a decision. A replaced retained
        part stays a discovery root for its descendants; ``parts`` applies the ordinary replacement filter."""

        from .workflow import Workflow

        if self.share is not None or not self.items.partition_sizes:
            return ()
        # Only a change of this item can invalidate its split under a tightening. Read the state just before
        # the current revision began, rather than treating current discharge as a permanent retention test.
        current = self.s.cur(self.unit)
        # In a frame the candidate may itself change the item: compare from the admitted head n (same-family
        # re-check note 2); in an admitted state view(n) is the current revision.
        start = self.s.n + 1 if self.s.frame is not None else self.s.n
        for k in range(start, 0, -1):
            view = self.s.h.view(k - 1)
            if self.unit in view.structure.units and view.rev(self.unit) == current:
                continue
            earlier = Workflow.historical(self.s.h, k - 1).items.by_id(self.plan, self.item.id)
            if earlier is None or earlier.key != self.key:
                return ()  # R2 starts another obligation, not a retained partition of this one.
            self._warm_retention(k - 1)
            retained = {p.obligation.id for p in earlier._retained_parts}
            # A replaced retained part is no longer required, but still connects its own valid re-partition
            # to this item. Carry that root through later R1 revisions as well as the currently required parts.
            old_parts = {p.obligation.id: p for p in (*earlier.parts, *earlier._retained_parts)}
            # A part is kept, not retained, while its partition is still a valid answer to what it answered:
            # discovered from the whole item (a whole split, or a re-partition of a kept part). Testing every
            # partition as a whole split misread re-partitions (same-family re-check of revision 77, B1-B2).
            kept = {p.decision for p in self._discover((self,))}
            out = []
            for old in old_parts.values():
                if old.share[0] in kept:
                    continue
                if old.obligation.id in retained or old.discharge() != "OPEN":
                    part = ItemObligation(self.items, self.unit, self.plan, self.part)
                    part.share, part.whole = old.share, self
                    out.append(part)
            # a part whose re-partition is reached through a retained root is discovered there, not retained
            reached = {p.decision for p in self._discover((self, *out))}
            return tuple(p for p in out if p.share[0] not in reached)
        return ()

    @cached_property
    def parts(self) -> tuple["ItemObligation", ...]:
        """The required parts (§13.7; review 879fa490 B1): every part of every partition, except a part a later
        re-partition replaced, and, once a later partition of the whole item is admitted, a part of an earlier
        one that was not discharged in the state it was admitted to. A re-partition of one part never drops a
        sibling; an R1-invalidated split keeps its previously discharged parts (C27(a))."""

        candidates = {part.obligation.id: part for part in self._all_parts}
        required: list[ItemObligation] = []
        for part in candidates.values():
            later = tuple(p for p in self.partitions if p.position > self.s.position_of(part.share[0]))
            whole = next((p for p in later if p.replaces is None), None)
            if any(p.replaces == part.obligation.id for p in later):
                continue
            if whole is not None and not self.items.discharged_at(part, whole.position):
                continue
            required.append(part)
        return tuple(required)

    @cached_property
    def item_level_target(self) -> dict[str, Any] | None:
        """The item revision's integrated result: the parts' latest integrations (target type 3, §3.4)."""

        positions = []
        for part in self.parts:
            latest = part.latest_integrated
            if latest is None:
                return None
            positions.append(latest.integrated)
        if not positions:
            return None
        entries = self.s.h.chain.entries
        # ``at`` is the latest integration by position, never an order of digests (review 879fa490 B4); ``of`` is
        # the item's work key, which the parts' integrating results carry as ``binding.item_key`` (§3.4)
        return {"integrated": "ITEM", "of": self.key, "at": entries[max(positions)].digest,
                "changes": sorted(entries[p].digest for p in positions)}

    @cached_property
    def integration_entries(self) -> frozenset[str]:
        """The digests of the entries integrating this item's work: a ``TASK_RESULT`` bound to any obligation the
        item's work may be bound to (``_work_obligations``: the whole item's and every part's of every partition,
        current, replaced or invalidated by an R1 tightening), whose transformation integrated. An obligation's
        identity carries its item's unit, so these are this item's alone, never a same-key copy's (Codex's review of
        ``fb6961cc``, B1), and a part an R1 tightening dropped keeps its integrations here (the same-family check of
        ``85be79bc``, RB1)."""

        entries, ids, out = self.s.h.chain.entries, self._work_obligations, set()
        for rid in self.s.of_kind("TASK_RESULT"):
            record = self.s.record(rid)
            if (record.get("binding") or {}).get("obligation") not in ids:
                continue
            x, task = record["target"].get("transformation"), record["target"].get("task")
            position = self.s.integrated.get(task) if x and self.s.enactment(x) == task else None
            if position is not None:
                out.add(entries[position].digest)
        return frozenset(out)

    def owns_target(self, target: Any) -> bool:
        """Whether an item-level target names this item's integrated result (§3.4 type 3, §13.7): its ``of`` is this
        item's work key and every one of its ``changes`` integrated this item's work. The work key alone is a
        work-equivalence key, which a same-work copy in another item or plan shares (§13.4, §5.10 (b)); the changes
        tell the items apart (Codex's review of ``fb6961cc``, B1). A target naming no integration is no item's. A
        target's own ``scope`` is not read (SD-224)."""

        if not isinstance(target, dict) or target.get("integrated") != "ITEM" or target.get("of") != self.key:
            return False
        changes = target.get("changes")
        return isinstance(changes, list) and bool(changes) and set(changes) <= self.integration_entries

    @cached_property
    def _item_level_records(self) -> list[str]:
        """Every acting item-level review of this item's work, at any of its integrated results: of a target this
        item owns (``owns_target``), never a same-key copy's (Codex's review of ``fb6961cc``, B1)."""

        return [r for r in self.s.of_kind("REVIEW") if self.s.acts(r) and self.owns_target(self.s.record(r)["target"])]

    def item_level_reviews(self) -> list[str]:
        target = self.item_level_target
        if target is None:
            return []
        return [r for r in self._item_level_records if self.s.record(r)["target"] == target]

    @cached_property
    def _objections(self) -> list[str]:
        """Standing adverse item-level reviews still in force (§10.4: never retired by a later obligation whose
        judge did not see them; review 879fa490 B9): one naming parts stands until each named part re-integrates
        after it; one naming no part stands until a later item-level review of a newer result, whose brief
        carries it (§16.5), is admitted."""

        out = []
        for r in self._item_level_records:
            if self.s.record(r)["outcome"] != "NO_PASS" or not self.d.j.stands_adverse(r):
                continue
            position, named = self.s.position_of(r), self._named_parts(r)
            if named:
                # every required part descending from each named part has re-integrated since (as C-1)
                redone = all(all(p.latest_integrated is not None and p.latest_integrated.integrated > position
                                 for p in self.parts if p.obligation.id in self._branch(o)) for o in named)
                if redone:
                    continue
            elif any(self.s.position_of(q) > position and self._result_at(q) > self._result_at(r)
                     for q in self._item_level_records):
                continue  # a later review of a newer result, whose brief carries it (same-family check of eccd24bd, B-S8)
            out.append(r)
        return out

    @cached_property
    def _all_parts(self) -> tuple["ItemObligation", ...]:
        """Every part of every partition of the item, required or not."""

        out = {part.obligation.id: part for p in self.partitions for part in
               (self.part_obligation(p, i) for i in range(len(p.parts)))}
        for part in self._retained_parts:
            out.setdefault(part.obligation.id, part)
        return tuple(out.values())

    def _result_at(self, review: str) -> int:
        """The position of the integrated result an item-level review judged (its target's ``at`` entry)."""

        target = self.s.record(review)["target"]
        return self.items.entry_positions.get(target.get("at"), -1) if isinstance(target, dict) else -1

    def _named_parts(self, review: str) -> frozenset[str]:
        """The part obligations an item-level review's findings name, when every adverse finding names one. Each
        finding's ``part`` index is resolved against the parts whose integrations the review's target judged (its
        ``changes``, §3.4): a strict integer naming exactly one of them, every part of whose branch that no
        re-partition replaced is still required (same-family check of eccd24bd, N-a). Any adverse finding without such a selector (missing, nonexistent, non-integer,
        ambiguous, naming a part a later partition dropped, or not an object) fails safe: the whole review counts
        as naming no part, so the principal decides and no finding is stranded (E32; re-Review of 9c7d77d, E-R5;
        same-family check of 17b22d71, N-1 and N-2). An entry resolving an earlier finding is not adverse."""

        target = self.s.record(review)["target"]
        changes = set(target.get("changes") or []) if isinstance(target, dict) else set()
        entries = self.s.h.chain.entries
        judged = [p for p in self._all_parts if any(entries[e.integrated].digest in changes for e in p.integrated)]
        required = {p.obligation.id for p in self.parts}
        replaced = {p.replaces for p in self.partitions if p.replaces is not None}
        named = set()
        for finding in self.items.findings_of(review) or []:
            if isinstance(finding, dict) and finding.get("status") == "RESOLVED" and "of" in finding:
                continue
            selector = finding.get("part") if isinstance(finding, dict) else None
            matches = [p for p in judged if type(selector) is int and p.share[1] == selector]
            if len(matches) != 1 or not self._branch(matches[0].obligation.id) - replaced <= required:
                return frozenset()
            named.add(matches[0].obligation.id)
        return frozenset(named)

    def _branch(self, obligation_id: str) -> frozenset[str]:
        """A part obligation and every part of the re-partitions descending from it."""

        ids, frontier = {obligation_id}, [obligation_id]
        while frontier:
            replaced = frontier.pop()
            for later in self.partitions:
                if later.replaces == replaced:
                    for i in range(len(later.parts)):
                        child = self.part_obligation(later, i).obligation.id
                        if child not in ids:
                            ids.add(child)
                            frontier.append(child)
        return frozenset(ids)

    def _objections_naming(self, part: "ItemObligation") -> list[str]:
        """Standing objections naming this part, or a part it descends from, that it has not re-integrated since."""

        out = []
        for r in self._objections:
            if not any(part.obligation.id in self._branch(o) for o in self._named_parts(r)):
                continue
            latest = part.latest_integrated
            if latest is not None and latest.integrated > self.s.position_of(r):
                continue  # this part re-integrated after the objection
            out.append(r)
        return out

    @property
    def waived(self) -> bool:
        return self.item.kind in self.s.policy.flow("waive_item_level_review")

    @cached_property
    def _composite_predicate(self) -> int:
        value = min((part.predicate for part in self.parts), default=F)
        # retained work no required part answers for is the whole item's own (re-Review of 89684fb, E-R1)
        value = min(value, self._subject_terms(self.uncovered_subjects))
        if value == F or any(not self._named_parts(r) for r in self._objections):
            return F  # its predicate fails while an item-level review naming no part is adverse (RR-6)
        if self.waived:
            return value
        reviews = [r for r in self.item_level_reviews() if self.s.record(r)["outcome"] == "PASS" and not self.d.j.nonind(r)
                   and self.w.covers_judged_content(r)]  # its mechanical minimum (§4.3 row, W; survey NF-1)
        return min(value, max((self.d.current(r) for r in reviews), default=F))

    @cached_property
    def unreviewable_content(self) -> tuple[tuple[str, str], ...]:
        """A22's additional route-4 reason, evaluated independently of the composite route."""

        if self.s.h.ruleset(self.s.n)["system"] != CUTOVER_RULESET or self.waived:
            return ()
        if self.item_level_target is None or any(part.discharge() == "OPEN" for part in self.parts):
            return ()
        return tuple(sorted(piece for piece, entries in
                            self.w.item_review_coverage(self.item_level_target, alternatives=False).items()
                            if not entries))

    @cached_property
    def no_part_condition(self) -> bool:
        """An adverse condition of the integrated item that no part answers: a standing item-level objection naming
        no part, or failing retained work no part covers (reading E32). Its decision stays owed while it holds,
        whatever part integrates meanwhile (review 879fa490 B9)."""

        return bool(self.uncovered_failing or self.no_part_objections or self.unreviewable_content)

    @property
    def no_part_objections(self) -> list[str]:
        """The standing item-level objections naming no part, or naming one that does not resolve (E-R5)."""

        return [r for r in self._objections if not self._named_parts(r)]

    def _partition_settled(self, partition: Partition) -> bool:
        """SD-54's one post-answer rule for a ``PARTITION`` answering the item-level-no-part chain, as for an
        ``AMEND``: it is settled once its work has integrated, and a condition that still holds then derives the
        chain's next decision naming it. Its work has integrated when each of its parts is done: the part has
        integrated, or every part of each re-partition that replaced it is done, or it is no longer required (a
        later partition of the whole item dropped it). A part's integrations are all after its partition, which
        keys it. Integrations and replacements only accumulate, so a settled partition stays settled: a part an
        objection's veto reopened, redone work or a later re-partition never takes back a decision owed after it
        (same-family checks of af327075, 98c4d9a4 and 9a00fb78: B-1, B-2, S-1, C-1)."""

        required = {part.obligation.id for part in self.parts}

        def done(part: "ItemObligation") -> bool:
            if part.integrated:
                return True
            later = [p for p in self.partitions if p.replaces == part.obligation.id]
            if later:
                return all(done(self.part_obligation(p, i)) for p in later for i in range(len(p.parts)))
            return part.obligation.id not in required

        return all(done(self.part_obligation(partition, i)) for i in range(len(partition.parts)))

    @property
    def carried_review_owed(self) -> bool:
        """An item-level review of a newer integrated result is owed beside the route: an objection naming no part
        stands on an earlier result, every part is done and the newer one has no review yet. Only that review,
        whose brief carries the objection (§16.5), retires it, so it is derived though the decision stays open."""

        target = self.item_level_target
        if self.share is not None or self.partition is None or self.waived or target is None or self.item_level_reviews():
            return False
        if any(part.discharge() == "OPEN" for part in self.parts):
            return False
        return not self.unreviewable_content and any(
            not self._named_parts(r) and self.s.record(r)["target"] != target for r in self._objections)

    def discharge(self) -> str:
        from .workflow import DISCHARGED, DISCHARGED_PROVISIONAL, OPEN

        if self.share is None and any(p.discharge() == OPEN for p in self.parts):
            return OPEN  # discharged only when every required part is (§13.7), each under its own permission
        if self.predicate == T:
            return DISCHARGED
        if self.predicate == P and self.w.provisional_scope(self.item.kind, tuple(sorted(self.subjects)), (self.unit,)):
            return DISCHARGED_PROVISIONAL
        return OPEN

    # -- decisions and their answer chains (SD-54, SD-55) --------------------------------------------

    def _decision(self, condition: str, after: str | None, fence: str | None = None) -> Any:
        from .workflow import PRINCIPAL, make

        # keyed on the obligation's identity, the item's work key (§13.4, SD-52), not its revision: an R1 tightening
        # keeps the decision and a still-valid PARTITION answer with its parts (SD-175, C27 (a); plan §4.7)
        target = {"plan": self.plan, "item": self.unit, "condition": condition, "key": self.key, "after": after}
        if self.share is not None:
            target["part"] = [self.share[0], self.share[1]]
        if fence is not None:
            target["fence"] = fence  # each kept fence is its own condition (§10.2; R85, survey A6)
        return make(COORDINATE, target, holder=PRINCIPAL, plan=self.plan, detail=f"{condition} on {self.unit}")

    def _finding_decision(self, kind: str, record: str) -> Any:
        return self.items.record_decision(self.plan, self.unit, kind, record)

    def _counts(self, answer: str, decision: Any, held: bool) -> bool:
        record = self.s.record(answer)
        outcome = record["outcome"]
        if outcome not in ITEM_ROUTE_OUTCOMES or outcome == "ESCALATE":
            return False  # ESCALATE answers nothing (§15.5)
        if outcome == "DECLINE" and not declinable(decision):
            return False  # only a kept fence's decision (§15.5; R140's one predicate)
        if outcome == "CHALLENGE" and not held:
            return False
        if held and record["actor_class"] != "HUMAN":
            return False  # a held decision is answered only by an authenticated human (SD-55)
        if outcome == "PARTITION" and self._valid_partition(answer) is None:
            return False  # an invalid partition answers nothing (reading E32; review 879fa490 B12)
        return True

    def _settled(self, answer: str) -> bool:
        record = self.s.record(answer)
        position = self.s.position_of(answer)
        task = (record.get("binding") or {}).get("task")
        if record["outcome"] == "AMEND":
            from .human_carrier import carrier_for_record

            carrier = carrier_for_record(self.s, answer)
            if carrier is not None:
                x = carrier.transformation
                return x in self.items.refused or self.s.enactment(x) in self.s.integrated
            # The plan change follows in the same request (§15.5): settled once that change integrates, or at
            # once when it is refused or there is none, so a condition that still holds derives the next
            # decision naming this answer and the item is never left waiting (§10.3; reading E31).
            for rid in self.s.of_kind("TASK_RESULT"):
                other = self.s.record(rid)
                x = other["target"].get("transformation")
                if task is not None and self.s.position_of(rid) == position \
                        and (other.get("binding") or {}).get("task") == task and x:
                    return x in self.items.refused or self.s.enactment(x) in self.s.integrated
            return True
        if record["outcome"] == "CHALLENGE":
            challenges = [c for c in self.s.of_kind("CHALLENGE")
                          if self.s.position_of(c) == position and self.s.record(c)["actor"] == record["actor"]]
            return bool(challenges) and not any(self.s.open(c) for c in challenges)
        return True

    def chain(self, condition: str, past: frozenset[str] = frozenset(),
              fence: str | None = None) -> tuple[str, tuple[Any, ...], int]:
        """(route, open decisions, counted answers) of one condition's chain at the current item revision.
        ``past`` names ``PARTITION`` answers whose work has integrated while the condition still holds: like a
        settled ``AMEND``, each derives the chain's next decision naming it, so the item is never left waiting on a
        partition that did not cover the condition (reading E32; same-family check of 100c8ae8, R2)."""

        counted: list[str] = []
        after: str | None = None
        while True:
            decision = self._decision(condition, after, fence)
            self.items.walked.setdefault(decision.id, decision)  # every decision a walk passes (R140's index)
            held = len(counted) >= RECURRENCE
            answer = next((a for a in self.items.answers_to(decision.id) if self._counts(a, decision, held)), None)
            if answer is None:
                if held:
                    from .workflow import HUMAN

                    decision = self._held(decision, HUMAN)
                    return f"human-attention:{condition}", (decision,), len(counted)
                return f"COORDINATE:{condition}", (decision,), len(counted)
            counted.append(answer)
            outcome = self.s.record(answer)["outcome"]
            if outcome == "DECLINE":
                return "resume", (), len(counted)
            if outcome == "PARTITION" and answer not in past:
                return f"partitioned:{answer}", (), len(counted)
            if outcome != "PARTITION" and not self._settled(answer):
                kind = "challenge" if outcome == "CHALLENGE" else "amendment"
                return f"awaiting-{kind}:{answer}", (), len(counted)
            after = answer

    @staticmethod
    def _held(decision: Any, holder: str) -> Any:
        from dataclasses import replace

        return replace(decision, holder=holder, detail=decision.detail + " (held for human attention)")

    # -- the one route (§10.4) -----------------------------------------------------------------------

    @cached_property
    def finding_decisions(self) -> list[tuple[str, Any, bool]]:
        """(review, its decision, of the latest integrated enactment) for every standing out-of-scope adverse
        review of an integrated enactment (RR-8)."""

        latest = self.latest_integrated
        out = []
        for e in self.integrated:
            for review in self.adverse_reviews(e.transformation):
                if self.out_of_scope(review):
                    out.append((review, self._finding_decision("finding", review), e is latest))
        return out

    @cached_property
    def _unintegrated_last(self) -> Enactment | None:
        """The latest iteration when it is not integrated: its own conformance and reviews route it (§10.4),
        before or after an earlier integration (review 879fa490 B3)."""

        return self.enactments[-1] if self.enactments and self.enactments[-1].integrated is None else None

    def _record_decisions(self, answered: bool = False, identities: bool = False) -> list[Any]:
        """The record-keyed decisions of this holder: every RR-8 finding decision, then the latest unintegrated
        iteration's DISCREPANCY or VIOLATION and out-of-scope NO-PASS decisions; open ones only unless asked.
        ``identities`` names the conformance decision without reading conformance, whose contract resolution
        reads the parts this feeds."""

        out = [o for _, o, _ in self.finding_decisions]
        last = self._unintegrated_last
        if last is not None:
            if identities or {"DISCREPANCY", "VIOLATION"} & self.w.conformance(last.result).classes:
                out.append(self._finding_decision("conformance", last.result))
            for review in (self.adverse_reviews(last.transformation) if last.transformation else []):
                if self.out_of_scope(review):
                    out.append(self._finding_decision("finding", review))
            out += self._end_decisions(last, identities)
        return out if answered else [o for o in out if not self.items.answered(o, self)]

    def _end_decisions(self, last: Enactment, identities: bool) -> list[Any]:
        """The record-keyed decisions an end of ``last``'s candidate routes to: R39's adverse prospective acceptance
        and the spent ``REVALIDATE`` budget (revised R54), so their answers, a ``PARTITION`` included, are consumed
        and a principal's result bound to one names its contract (Astra's re-check V1). ``identities`` names every
        record that could key one without reading conformance (``candidate_end`` reads it)."""

        if not last.transformation:
            return []
        if not identities:
            ended = self.candidate_end
            kinds = {"4 adverse prospective acceptance": "acceptance", "4 revalidation budget spent": "revalidation"}
            return [self._finding_decision(kinds[ended[0]], ended[2])] if ended is not None and ended[0] in kinds \
                else []
        from .reattest import chains, other_answers, revalidate_id

        out = [self._finding_decision("acceptance", rid) for rid in self.s.of_kind("ACCEPTANCE")
               if self.s.record(rid)["outcome"] == "FAIL"
               and in_enactment_frame(self.s, self.s.record(rid)["frame"], last.transformation)]
        for link in chains(self.s).get(last.transformation, []):
            out += [self._finding_decision("revalidation", rid)
                    for rid in other_answers(self.s, revalidate_id(link, self.obligation.id))]
        return out

    @cached_property
    def route(self) -> Route:
        if self.share is None and self.partition is not None:
            return self._composite_route()
        decisions: list[Any] = []
        open_findings = [(r, o, latest) for r, o, latest in self.finding_decisions if not self.items.answered(o, self)]
        decisions += [o for _, o, _ in open_findings]
        fenced = self._fence_route(tuple(decisions))
        if fenced is not None:
            return fenced
        if self.integrated and self.discharge() != "OPEN":
            return Route("discharged", tuple(decisions))
        if self.pending is not None:
            return Route("pending-candidate", tuple(decisions))
        ended = self.candidate_end
        if ended is not None and ended[0] == "4 adverse prospective acceptance":
            o = self._finding_decision("acceptance", ended[2])  # R39: keyed on the acceptance record (RR-8)
            if not self.items.answered(o, self):
                return Route(f"COORDINATE:acceptance:{ended[2]}", tuple(decisions + [o]))
        if ended is not None and ended[0] == "4 revalidation budget spent":
            o = self._finding_decision("revalidation", ended[2])  # I3: keyed on the answer that spent it (RR-8)
            if not self.items.answered(o, self):
                return Route(f"COORDINATE:revalidation:{ended[2]}", tuple(decisions + [o]))
        latest_findings = [o for _, o, latest in open_findings if latest]
        if latest_findings:
            return Route(f"COORDINATE:finding:{latest_findings[0].target['finding']}", tuple(decisions))
        last = self._unintegrated_last
        if last is not None:
            classes = self.w.conformance(last.result).classes
            if {"DISCREPANCY", "VIOLATION"} & classes:
                o = self._finding_decision("conformance", last.result)
                if not self.items.answered(o, self):
                    return Route(f"COORDINATE:conformance:{last.result}", tuple(decisions + [o]))
            for review in (self.adverse_reviews(last.transformation) if last.transformation else []):
                if self.out_of_scope(review):
                    o = self._finding_decision("finding", review)
                    if not self.items.answered(o, self):
                        return Route(f"COORDINATE:finding:{review}", tuple(decisions + [o]))
        if self.budget_spent:
            route, opened, _ = self.chain("budget-spent")
            return Route(route, tuple(decisions) + opened)
        if not self.enactments:
            return Route("dispatch", tuple(decisions))
        return Route("re-dispatch", tuple(decisions))

    def _fence_route(self, decisions: tuple[Any, ...]) -> Route | None:
        """Route 1 (§10.4, catalogue §22.3; gate-lift plan R85), for the integration of the latest integrated
        enactment: None when it is not fenced, when a fence attention never answered gave way to ``late(n)`` (the
        late attention is the event's one decision), when the fence was re-applied (``ACCEPT``: drift re-dispatches a
        new task and enactment), or when the kept fence's coordination resumed (``DECLINE``)."""

        from .reports import Reports

        latest = self.latest_integrated
        n = latest.integrated if latest is not None else None
        if n is None:
            return None
        reports = Reports(self.w)
        if reports._late and any(reports.late_revert_open(e.integrated) for e in self.integrated):
            return Route("COORDINATE:late-revert", decisions)  # R86 (revision 84): held while a revert is owed
        if n not in self.s.fences:
            return None
        answer = reports.fence_answer(n)
        if answer is None:
            return None if n in reports._late else Route("human-decision:fence", decisions)
        if answer == "ACCEPT":
            return None
        route, opened, _ = self.chain("kept-fence", fence=self.s.h.chain.entries[n].digest)
        return None if route == "resume" else Route(route, decisions + opened)

    def _composite_route(self) -> Route:
        """A partitioned item's own obligation: the composite of its parts and the item-level review (RR-6)."""

        # the item's own earlier enactments keep their record-keyed decisions beside it (review 879fa490 B10)
        beside = tuple(self._record_decisions())
        if self.discharge() != "OPEN":
            return Route("discharged", beside)
        if self.no_part_condition:
            # read before the parts: an objection naming no part may itself reopen a part whose work it judged (one
            # part), and the principal's decision is owed all the same (§10.4 route 4; re-Review of 49bebf3, E-R3).
            # A partition answering this chain holds the route until its work has integrated (R2)
            settled = frozenset(p.decision for p in self.partitions if self._partition_settled(p))
            route, opened, _ = self.chain("item-level-no-part", settled)
            return Route(route, beside + opened)
        if any(part.discharge() == "OPEN" for part in self.parts):
            return Route(f"partitioned:{self.partition.decision}", beside)
        return Route("item-level-review", beside)

    def readiness(self) -> Any:
        from .workflow import READY, WAITING, Readiness

        route = self.route.route
        if route == "pending-candidate" and self.pending_adopts:
            # I6's bound before A12: "Its item is shown waiting on 'an adopting integration: unsupported until A12'
            # and is not dispatched" (I11; L7e's check, B1)
            return Readiness(WAITING, (route, ADOPTING_WAIT))
        if route not in ("dispatch", "re-dispatch"):
            return Readiness(WAITING, (route,))
        waiting = []
        if self.obligation.id in self.w.memory_waits:  # §16.11 (g)(2), §10.3: not dispatched while it waits
            waiting.append(self.w.memory_waits[self.obligation.id])
        if not self.w.issuable(self.unit):
            waiting.append("not issuable: no current plan acceptance covers the item's revision, or lint fails")
        for dependency in self.item.depends_on:
            other = self.items.by_id(self.plan, dependency)
            if other is None or other.discharge() == "OPEN":
                waiting.append(f"depends on {dependency}, not discharged")
        for unit, _ in self.item.governing:
            subject = self.s.view.structure.subj(unit) if unit in self.s.view.structure.units else None
            if subject is None or self.d.valid(subject) == F:
                waiting.append(f"governing unit {unit} is not valid")
        return Readiness(WAITING, tuple(waiting)) if waiting else Readiness(READY)


class ContractCandidate(PendingReading):
    """A ``CONTRACT`` obligation's candidate (gate-lift plan R124; SD-181, read through the integration design I1): the
    principal's ``X`` that R121's second step admitted without integration (case C's route-1 uncertainty, or a
    result-caused refusal), pending until its integration (end 1) or an end. I1's end functions are
    ``PendingReading``'s, generalized here where they do not read the item contract:
    - "the trigger stops holding" is end 6: the ``(item, rev)``-keyed obligation is no longer derived, so no holder
      exists for it;
    - "its merge conflicts at the head" is end 3a in full, with I1's freeze wait (C19) kept;
    - "a merit refusal" is end 2 and the latches I1 reads as the merit refusal the integration would meet: end 3,
      end 5 (outside the plan's units, R118), end 8 and end 4 in full;
    - staleness (a reading): §10.3 limits ``REVALIDATE`` to an item obligation's review or task result, so a stale
      result basis or HAS, any other state-dependent ``INCOMPLETE`` concerning the result that no listed wait
      restores, and a passing ``REVIEW(X)`` that stops being current (stale, or revoked by an upheld challenge)
      while no other passing review of ``X`` is, are ends here (``_extra_end``).
    Waits, as I1's "Waits, not ends": missing or stale required evidence, a rerun check execution, a freeze and an
    adopting ``X`` (``ADOPTING_WAIT`` until A12)."""

    def __init__(self, items: "Items", obligation: Any) -> None:
        self.items = items
        self.w = items.w
        self.s = items.w.s
        self.d = items.w.d
        self.obligation = obligation
        self.plan = obligation.plan
        self.unit = (obligation.target or {}).get("item")

    def _scope_at(self, k: int) -> tuple[Any, str | None] | None:
        return ((self.plan,), self.plan) if self.plan is not None else None

    def _holder_at(self, w: Any, k: int) -> "ContractCandidate":
        return self if k == self.s.n else ContractCandidate(w.items, self.obligation)

    def _extra_end(self, w: Any, latest: Enactment, result: str, k: int) -> tuple[str, int, str | None] | None:
        from .conformance import INCOMPLETE
        from .workflow import REVIEWER, make

        framed = w._frame_support(latest.transformation)
        if framed is None:
            return None  # no frame at k: a freeze waits (I1, C19); a conflict or an ill-formed Δ_Σ is end 3a
        if w.result_stale(latest.transformation, result):
            return ("4 result stale (no REVALIDATE for a principal, §10.3)", k, result)
        conformance = w.conformance(result)
        if any(h.cls == INCOMPLETE and not h.waits and h.template != "OBLIGATION.required_evidence"
               for h in conformance.hits):
            return ("4 state INCOMPLETE concerning the result (no REVALIDATE for a principal, §10.3)", k, result)
        reviews = [r for r in self._holder_at(w, k).reviews(latest.transformation)
                   if w.s.record(r)["outcome"] == "PASS" and not w.s.superseded(r) and not w.d.j.vetoed(r)]

        def lost(r: str) -> bool:
            # its currency lost for good: revoked by a standing upheld challenge (the judgment status owner,
            # ``State.status1``, §5.3), or a basis entry or named-offer context failing in its frame (SD-207); a pending challenge or adjudication
            # (BLOCKED, PROVISIONAL) and a freeze are waits (Codex K1); or no longer recording the memory uncertainty
            # X's current result states (SC-L9f-1's interim, SD-225): a principal has no REVALIDATE(review), so X ends
            return w.s.status1(r) == "REVOKED" or framed.judgment_lost(w.s.record(r), framed.frame_of(r)) \
                or not w.review_records_uncertainty(r, latest.transformation)

        # another passing review still current that qualifies for REVIEW(X) (``Workflow._qualifies``): nothing is lost.
        # A current one that cannot discharge it does not count, else REVIEW(X), answered by the lost review, would
        # strand (§10.3, "no stranded obligation"; the N3 repair's principal sibling, its check's O1). With none lost,
        # no end: a non-independent passing review does not answer REVIEW(X) (``Workflow.answer``), which stays open.
        # Other non-qualifying reviews (one not covering X's outputs) do answer it: the REVIEW(X) family (SD-237).
        review_x = make("REVIEW", {"transformation": latest.transformation}, holder=REVIEWER)
        gone = [r for r in reviews if lost(r)]
        if gone and not any(r not in gone and w._qualifies(review_x, r) for r in reviews):
            return ("4 review lost (no REVALIDATE for a principal, §10.3)", k, gone[0])
        return None


class Items:
    """The item obligations of one state."""

    def __init__(self, workflow: Any) -> None:
        self.w = workflow
        self.s = workflow.s
        #: every route-chain decision a walk of this state has passed, open or answered, by identity (R140)
        self.walked: dict[str, Any] = {}

    @cached_property
    def all(self) -> tuple[ItemObligation, ...]:
        out = []
        for subject, plan in self.s.plans.plans.items():
            for unit, part in plan.items.items():
                if isinstance(part.parsed, Item) and part.parsed.contract is not None:
                    candidate = ItemObligation(self, unit, subject, part)
                    if candidate.derived:
                        out.append(candidate)
        return tuple(out)

    @cached_property
    def holders(self) -> tuple[ItemObligation, ...]:
        """Every item obligation and every required part of one."""

        return tuple(h for item in self.all for h in (item, *item.parts))

    def record_decision(self, plan: str | None, unit: str, kind: str, record: str) -> Any:
        """The decision keyed on one record (an out-of-scope NO-PASS, a DISCREPANCY): its identity is the plan,
        the item and the record, so it survives the obligation that produced it (RR-8, A8)."""

        from .workflow import HUMAN, PRINCIPAL, make

        if plan is None:
            standing = self.s.policy.flow("standing_plan")
            holder, plan = (PRINCIPAL, standing) if standing else (HUMAN, None)
        else:
            holder = PRINCIPAL
        return make(COORDINATE, {"plan": plan, "item": unit, kind: record}, holder=holder, plan=plan,
                    detail=f"{kind} {record[:19]} on {unit}")

    def counts_for(self, decision: Any, answer: str, holder: ItemObligation) -> bool:
        """Whether ``answer`` answers a record-keyed decision: a counting ``AMEND`` or a lint-valid ``PARTITION``;
        ``ESCALATE``, ``RESOLVE_LOCAL`` and ``DECLINE`` answer nothing (catalogue §15.5; review 879fa490 B2); a
        decision owed to the human only by a human (§12.5)."""

        from .workflow import HUMAN

        record = self.s.record(answer)
        if record["outcome"] == "DECLINE" and not declinable(decision):
            return False  # R140's one predicate: no record-keyed decision is a kept fence's
        if record["outcome"] not in RECORD_DECISION_ANSWERS:
            return False
        if decision.holder == HUMAN and record["actor_class"] != "HUMAN":
            return False
        if record["outcome"] == "PARTITION":
            return holder._valid_partition(answer) is not None
        return True

    def answered(self, decision: Any, holder: ItemObligation) -> bool:
        return any(self.counts_for(decision, a, holder) for a in self.answers_to(decision.id))

    @cached_property
    def orphan_decisions(self) -> tuple[Any, ...]:
        """RR-8 decisions on integrated enactments of obligations no longer derived or required (a prose
        amendment, a superseded part): keyed on the review, read against the item revision the enactment was
        bound to, open until answered (§10.4 findings never retired; A8; review 879fa490 B10)."""

        from .plans import plans as plans_of

        known = {h.obligation.id for h in self.holders}
        out: dict[str, Any] = {}
        for rid in self.s.of_kind("TASK_RESULT"):
            record = self.s.record(rid)
            binding = record.get("binding") or {}
            bound, item = binding.get("obligation"), binding.get("item")
            x, task = record["target"].get("transformation"), record["target"].get("task")
            if not bound or bound in known or not isinstance(item, dict) or not x or self.s.enactment(x) != task \
                    or task not in self.s.integrated:
                continue
            found = self.s.plans.item_at(item.get("unit"), item.get("rev"))
            if found is None or not isinstance(found[1].parsed, Item):
                continue
            view, part = found
            plan = next((subject for subject, p in plans_of(view).items() if item["unit"] in p.items), None)
            holder = ItemObligation(self, item["unit"], plan, part)
            for review in holder.adverse_reviews(x):
                if holder.out_of_scope(review):
                    o = self.record_decision(plan, item["unit"], "finding", review)
                    if not self.answered(o, holder):
                        out[o.id] = o
        return tuple(out.values())

    @cached_property
    def decisions(self) -> dict[str, Any]:
        """The decisions derivation keys on an item or part in this state, by identity (gate-lift plan R140; resolved
        from the decisions themselves, not from ``holder_of_decision``): each decision a route chain's walk passes,
        open or answered (the item's route, its partition discovery and every part's, a part a re-partition replaced
        included); each record-keyed decision (conformance, finding, R39's acceptance, R54's revalidation), open or
        answered; and each open RR-8 orphan decision (``orphan_decisions``, as R140 names it, keeps only the open
        ones). An answered orphan is not indexed. That is latent: once answered it is no longer derived, so a
        ``DECLINE`` could name it only through the ``earlier`` set of a supersession, which authorization refuses for
        a coordination decision (``SCHEMA_UNSUPPORTED``). A held decision keeps its identity (``_held`` keeps the
        target)."""

        record_keyed: list[Any] = []
        routed: list[Any] = []
        for item in self.all:
            for holder in (item, *item._all_parts):
                routed += holder.route.decisions  # reading the route walks its chains (``walked``)
                record_keyed += holder._record_decisions(answered=True, identities=True)
        out = dict(self.walked)
        out.update((o.id, o) for o in (*routed, *record_keyed, *self.orphan_decisions))
        return out

    def decline_refused(self, decision_id: str) -> bool:
        """R140 at step 7: ``decision_id`` names an item decision ``DECLINE`` cannot answer (:func:`declinable`)."""

        decision = self.decisions.get(decision_id)
        return decision is not None and not declinable(decision)

    def by_id(self, plan: str, item_id: str) -> ItemObligation | None:
        return next((o for o in self.all if o.plan == plan and o.item.id == item_id), None)

    def holder_of_decision(self, decision_id: str) -> ItemObligation | None:
        """The item or part whose route or record-keyed decision this is (Admission's step 7, Phase F 5b-iii)."""

        for item in self.all:
            for holder in (item, *item.parts):
                decisions = (*holder.route.decisions, *holder._record_decisions(answered=True, identities=True))
                if any(o.id == decision_id for o in decisions):
                    return holder
        return None

    def holder(self, obligation_id: str) -> ItemObligation | None:
        """The item or part obligation with this identity, a part a re-partition replaced included (§13.7: it
        is never required again, but a ``PARTITION`` answering its decision is judged on it; review 1fc9ced B1)."""

        found = self.of(obligation_id)
        if found is not None:
            return found
        for item in self.all:
            for part in item._all_parts:
                if part.obligation.id == obligation_id:
                    return part
        return None

    def of(self, obligation_id: str) -> ItemObligation | None:
        """The item or part obligation with this identity."""

        for item in self.all:
            if item.obligation.id == obligation_id:
                return item
            for part in item.parts:
                if part.obligation.id == obligation_id:
                    return part
        return None

    @cached_property
    def refused(self) -> frozenset[str]:
        """Transformations whose integration Admission refused (an admission entry deciding REJECT)."""

        out = set()
        for entry in self.s.h.chain.entries[1: self.s.n + 1]:
            admission = entry.entry.get("admission")
            if admission and admission.get("decision") != "ACCEPT" and admission.get("integrates"):
                out.add(admission["integrates"])
        return frozenset(out)

    @cached_property
    def _answers(self) -> dict[str, list[str]]:
        out: dict[str, list[str]] = {}
        for rid in self.s.of_kind("COORDINATION_DECISION"):
            if not self.s.acts(rid):
                continue
            record = self.s.record(rid)
            named = set((record["target"] or {}).get("records", []))
            bound = (record.get("binding") or {}).get("obligation")
            for key in named | ({bound} if bound else set()):
                out.setdefault(key, []).append(rid)
        return out

    def answers_to(self, obligation_id: str) -> list[str]:
        """Coordination decisions naming the decision obligation, in position order (§15.5)."""

        return self._answers.get(obligation_id, [])

    @cached_property
    def entry_positions(self) -> dict[str, int]:
        """Each admitted entry's digest and position."""

        return {entry.digest: k for k, entry in enumerate(self.s.h.chain.entries[: self.s.n + 1])}

    @cached_property
    def partition_sizes(self) -> dict[str, int]:
        """The number of parts each acting ``PARTITION`` decision names in its refs, linted or not."""

        out = {}
        for rid in self.s.of_kind("COORDINATION_DECISION"):
            record = self.s.record(rid)
            if record["outcome"] != "PARTITION" or not self.s.acts(rid):
                continue
            for ref in record.get("refs") or []:
                data = self.s.h.objects.get(ref.get("digest"))
                if ref.get("store") != "LEDGER" or data is None:
                    continue
                try:
                    parts = json.loads(data)["parts"]
                except (ValueError, KeyError, TypeError):
                    break
                if isinstance(parts, list):
                    out[rid] = len(parts)
                break
        return out

    def partition_spec(self, rid: str, item: ItemObligation, undischarged: frozenset[str] | None = None) -> Partition | None:
        """The parts a ``PARTITION`` decision names: a JSON object in the entry it was admitted in, named by its
        ``refs`` (reading E32); None when absent or failing partition lint against the item (an invalid partition
        answers nothing; Admission refuses it in Phase F)."""

        record = self.s.record(rid)
        for ref in record.get("refs") or []:
            data = self.s.h.objects.get(ref.get("digest"))
            if ref.get("store") != "LEDGER" or data is None:
                continue
            try:
                raw = json.loads(data)
                parts = tuple((frozenset(p["obligations"]), tuple(p["write_scope"])) for p in raw["parts"])
                order = frozenset((int(a), int(b)) for a, b in raw.get("order", []))
            except (ValueError, KeyError, TypeError):
                return None
            contract = item.item.contract
            if contract is None:
                return None
            scope, problems = resolve(self.s.view, contract.write_scope)
            resolved = []
            for obligations, entries in parts:
                atoms, more = resolve(self.s.view, entries)
                problems += more
                resolved.append((set(obligations), atoms))
            if problems or partition_violations({o.id for o in contract.obligations}, scope, resolved, set(order), self.s.view,
                                                set(undischarged) if undischarged is not None else None):
                return None
            return Partition(rid, self.s.position_of(rid), parts, order)
        return None

    def discharged_at(self, part: ItemObligation, position: int) -> bool:
        """Whether a part obligation was discharged in the state where a later partition was admitted."""

        from .workflow import Workflow

        earlier = Workflow.historical(self.s.h, position - 1)  # the state the later partition was admitted to
        for item in earlier.items.all:
            if item.unit == part.unit:
                for candidate in item.parts:
                    if candidate.obligation.id == part.obligation.id:
                        return candidate.discharge() != "OPEN"
        return False

    def findings_of(self, review: str) -> list[dict[str, Any]] | None:
        """The findings of an adverse review, from its reviewer's task result (reading E30): entries naming
        ``units`` and/or an item ``obligation``, as stated (an untyped entry is the caller's to refuse). None when
        no result states them."""

        record = self.s.record(review)
        task = (record.get("binding") or {}).get("task")
        for rid in self.s.of_kind("TASK_RESULT"):
            result = self.s.record(rid)
            if task is not None and result["target"].get("task") == task:
                findings = ((result.get("fields") or {}).get("slots") or {}).get("findings")
                return list(findings) if isinstance(findings, list) else None
        return None
