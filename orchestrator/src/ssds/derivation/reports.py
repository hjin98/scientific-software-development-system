"""Reports, escalation floors, routing, persistence and recurrence (catalogue §15; Manual §15, A8).

Every communication from an agent that can change what happens next is a typed
report record. This module derives, from reports and floor events, the
``HUMAN_ATTENTION`` and ``COORDINATE`` obligations of the routing table (§15.3)
with the effective materiality the floors fix (§15.4), keyed on the report's
existence and identity and closed only by a resolving record in force (§15.2);
human attention for every ``ESCALATE`` decision (§15.5); and the coordination
decisions owed with no report behind them: detected recurrence (§15.7) and
refused joint-invariant or specification reviews (§10.4). Floor events latch:
once one has held, its human attention stays until an authenticated human
decides it, whatever later happens to its target (§6.8, A8). Human attention is
discharged only by an authenticated human decision (A8).
"""

from __future__ import annotations

from functools import cached_property
from typing import Any

from .conformance import DISCREPANCY, FAILING
from .library import HEURISTIC, TEMPLATES
from .state import F, MATERIALITY

REPORT_KINDS = ("FINDING", "AMENDMENT_REQUEST", "BLOCKER", "HUMAN_QUESTION", "CHALLENGE")
_RANK = {m: i for i, m in enumerate(MATERIALITY)}


def allowed_outcomes(kind: str, reasons: tuple[str, ...] = (), domain: str | None = None, floor: bool = False) -> frozenset[str]:
    """A coordination decision's allowed outcomes for a routed report (§15.5)."""

    out = {"CHALLENGE", "ESCALATE"}
    defect = {"AUTHORITY_DEFECT", "CONTRACT_DEFECT"} & set(reasons)
    if kind in ("BLOCKER", "FINDING") or (kind == "AMENDMENT_REQUEST" and not defect):
        out.add("RESOLVE_LOCAL")
    if kind in ("AMENDMENT_REQUEST", "BLOCKER") or "CONTRACT_DEFECT" in reasons:
        out.add("AMEND")
    if not floor:
        out.add("DECLINE")
    if kind == "AMENDMENT_REQUEST" and "AUTHORITY_DEFECT" in reasons and domain in ("D3", "D4"):
        out = {"CHALLENGE", "ESCALATE"}  # a challenge against the earliest affected owner is required
    return frozenset(out)


#: Outcomes of a decision owed with no report behind it: detected recurrence, a refused review (§15.5).
NO_REPORT_OUTCOMES = frozenset({"AMEND", "DECLINE", "CHALLENGE", "ESCALATE"})
#: ``pem.stale_binding``'s outcomes (§16.11 (e); S-10 item 9): no ``DECLINE``; ``ESCALATE`` answers it.
STALE_BINDING_OUTCOMES = frozenset({"AMEND", "CHALLENGE", "ESCALATE"})
#: ``pem.update_proposed``'s outcomes (§16.11 (h); S-10 item 9): ``AMEND`` (a plan item changing memory under PEM
#: governance) or ``DECLINE`` with a reason.
UPDATE_PROPOSED_OUTCOMES = frozenset({"AMEND", "DECLINE"})
#: The human's answers to ``HUMAN_ATTENTION`` (``pem.unavailable``) (§16.11 (g)(2); S-10 item 9).
UNAVAILABLE_OUTCOMES = frozenset({"ACCEPT", "REJECT"})


class Reports:
    """The report-derived and floor obligations of one state."""

    def __init__(self, workflow: Any) -> None:
        self.w = workflow
        self.s = workflow.s
        self.d = workflow.d

    # -- reports and their materiality (§15.1, §15.4, §15.6) ---------------------------------------------

    @cached_property
    def reports(self) -> list[str]:
        return [r for r in self.s.of_kind(*REPORT_KINDS) if self.s.acts(r)]

    def report_outcomes(self, rid: str) -> frozenset[str]:
        """The outcomes a coordination decision on this report may take (§15.5): of its kind, reasons, target
        domain and floor. The one owner, for resolution and the decision brief."""

        record = self.s.record(rid)
        domain = next(iter(sorted(self._domains(rid))), None)
        return allowed_outcomes(record["kind"], tuple(record.get("reason") or ()), domain, self.materiality(rid)[1])

    def _target_units(self, rid: str, view: Any = None) -> set[str]:
        view = view if view is not None else self.s.view
        target = self.s.record(rid)["target"]
        units = set(target.get("units", [])) if isinstance(target, dict) else set()
        for key in (target.get("records", []) if isinstance(target, dict) else []) + \
                ([target["record"]] if isinstance(target, dict) and "record" in target else []):
            if key in self.s.records:
                inner = self.s.record(key)["target"]
                if isinstance(inner, dict):
                    if isinstance(inner.get("subject"), str):
                        units.add(inner["subject"])
                    elif isinstance(inner.get("subject"), dict):
                        units.add(inner["subject"]["subject"])
                    units |= set(inner.get("units", []))
        if isinstance(target, dict) and isinstance(target.get("subject"), str):
            units.add(target["subject"])
        return {u for u in units if u in view.structure.units}

    def _domains(self, rid: str) -> set[str]:
        """Its target's domains at its admission and now: a floor raised when it was raised stays raised when
        its target later leaves the structure (§15.2, A8; review 879fa490 B7)."""

        then = self.s.h.view(self.s.position_of(rid))
        return ({then.structure.kind(u) or "" for u in self._target_units(rid, then)}
                | {self.s.view.structure.kind(u) or "" for u in self._target_units(rid)})

    def _accepted_d1_d2(self, rid: str) -> bool:
        """A target unit is D1 or D2 authority accepted now, or when the report was admitted."""

        if any(self.s.view.structure.kind(u) in ("D1", "D2") and self.d.valid(u) > F for u in self._target_units(rid)):
            return True
        position = self.s.position_of(rid)
        then = self.s.h.view(position)
        earlier = [u for u in self._target_units(rid, then) if then.structure.kind(u) in ("D1", "D2")]
        if not earlier or position == self.s.n:
            return False
        support = self._support_at(position)
        return any(u in support.s.view.structure.units and support.valid(u) > F for u in earlier)

    def _support_at(self, position: int) -> Any:
        from .state import State
        from .support import Support

        cache = self.__dict__.setdefault("_supports", {})
        if position not in cache:
            cache[position] = self.d if position == self.s.n else Support(State(self.s.h, position))
        return cache[position]

    def materiality(self, rid: str) -> tuple[str, bool]:
        """(effective materiality, floor item) of a report: declared, raised by floors, never lowered (§15.4);
        a non-floor MATERIAL report reclassified ROUTINE while the reclassification is in force (§15.6)."""

        record = self.s.record(rid)
        kind, reasons = record["kind"], tuple(record.get("reason") or ())
        fields = record.get("fields") or {}
        declared = fields.get("materiality") or ("CRITICAL" if fields.get("serious") else "ROUTINE")
        level = _RANK.get(declared, 0)
        floor = False
        domains = self._domains(rid)
        accepted_d1_d2 = bool(domains & {"D1", "D2"}) and (kind == "CHALLENGE" or "TENSION" in reasons) \
            and self._accepted_d1_d2(rid)
        critical = (
            (kind == "CHALLENGE" and fields.get("serious"))
            or kind == "HUMAN_QUESTION"
            or (accepted_d1_d2 and (kind == "CHALLENGE" or "TENSION" in reasons))
            or (kind == "AMENDMENT_REQUEST" and "AUTHORITY_DEFECT" in reasons and domains & {"D1", "D2"})
        )
        if critical:
            level, floor = _RANK["CRITICAL"], True
        elif domains & {"D1", "D2"} and level < _RANK["MATERIAL"]:
            level, floor = _RANK["MATERIAL"], True
        elif domains & {"D1", "D2"}:
            floor = True
        for entry in self.s.policy.flow("floors"):
            if entry["kind"] == kind and (not entry.get("reason") or entry["reason"] in reasons) and \
                    (not entry.get("domain") or entry["domain"] in domains) and _RANK[entry["materiality"]] >= level:
                level, floor = _RANK[entry["materiality"]], True  # at or above the declared level: a floor (B6)
        if not floor and level == _RANK["MATERIAL"] and self._reclassified(rid):
            level = _RANK["ROUTINE"]
        return MATERIALITY[level], floor

    def _reclassified(self, rid: str) -> bool:
        return any(self.s.record(m)["target"].get("record") == rid and self._in_force(m)
                   for m in self.s.of_kind("MATERIALITY_RECLASSIFICATION"))

    def _in_force(self, rid: str) -> bool:
        """A resolving record stays in force: acting, not superseded, not revoked or blocked, not withheld (§15.2)."""

        return self.s.acts(rid) and not self.s.superseded(rid) and self.s.status1(rid) not in ("REVOKED", "BLOCKED") \
            and self.s.cont(rid)

    def withdrawn(self, rid: str) -> bool:
        """Withdrawn or superseded by its raiser (§15.2)."""

        raiser = self.s.record(rid)["actor"]
        if any(self.s.record(x)["actor"] == raiser for x in self.s.supersessions.get(rid, [])):
            return True
        return any(self.s.record(w)["target"].get("record") == rid and self.s.record(w)["actor"] == raiser and self._in_force(w)
                   for w in self.s.of_kind("WITHDRAWAL"))

    def changed_since_raised(self, rid: str) -> bool:
        """Its target moved since it was raised: annotated so the decider can answer ``MOOT`` (§15.2)."""

        then = self.s.h.view(self.s.position_of(rid))
        return any(u not in then.structure.units or then.rev(u) != self.s.cur(u) for u in self._target_units(rid))

    # -- where a report's decision goes ----------------------------------------------------------------

    def plan_of(self, rid: str) -> str | None:
        """The plan the report bears on: the plan of the item obligation its raising task is bound to."""

        task = (self.s.record(rid).get("binding") or {}).get("task")
        obligation = (self.s.record(rid).get("binding") or {}).get("obligation")
        for item in self.w.items.all:
            ids = {item.obligation.id} | {p.obligation.id for p in item.parts}
            if obligation in ids or any(e.task == task for e in item.enactments):
                return item.plan
        return None

    def open_item_units(self) -> set[str]:
        out: set[str] = set()
        for item in self.w.items.all:
            if item.discharge() == "OPEN" and item.item.contract is not None:
                from .plans import resolve, units_in

                atoms, _ = resolve(self.s.view, item.item.contract.write_scope)
                out |= set(units_in(self.s.view, atoms))
        return out

    def principal(self, plan: str | None) -> tuple[str, str | None]:
        """(holder, plan) of a decision owed on ``plan``, or outside every plan the standing plan's principal,
        or with none the human (§12.5)."""

        from .workflow import HUMAN, PRINCIPAL

        if plan is not None:
            return PRINCIPAL, plan
        standing = self.s.policy.flow("standing_plan")
        return (PRINCIPAL, standing) if standing else (HUMAN, None)

    # -- the obligations ------------------------------------------------------------------------------

    def _resolved_by_decision(self, rid: str, allowed: frozenset[str], holder: str | None = None) -> bool:
        """A coordination decision in force names it with an allowed outcome; a decision owed to the human is
        resolved only by an authenticated human's (§12.5; review 879fa490 N2)."""

        from .workflow import HUMAN

        return any(rid in (self.s.record(c)["target"] or {}).get("records", []) and self._in_force(c)
                   and self.s.record(c)["outcome"] in allowed
                   and (holder != HUMAN or self.s.record(c)["actor_class"] == "HUMAN")
                   for c in self.s.of_kind("COORDINATION_DECISION"))

    def _resolved_by_human(self, obligation_id: str) -> bool:
        return any(self.s.record(h)["target"].get("obligation") == obligation_id and self.s.record(h)["actor_class"] == "HUMAN"
                   and self._in_force(h) for h in self.s.of_kind("HUMAN_DECISION"))

    def _attention(self, target: dict[str, Any], materiality: str, plan: str | None = None, detail: str = "") -> Any:
        from .workflow import HUMAN, make

        return make("HUMAN_ATTENTION", target, {"materiality": materiality}, holder=HUMAN, plan=plan, detail=detail)

    @cached_property
    def obligations(self) -> list[Any]:
        from .workflow import make

        out: list[Any] = []
        open_units = None
        for rid in self.reports:
            record = self.s.record(rid)
            kind, reasons = record["kind"], tuple(record.get("reason") or ())
            materiality, floor = self.materiality(rid)
            withdrawn = self.withdrawn(rid)
            if withdrawn and not floor:
                continue  # a non-floor report withdrawn by its raiser moves to the digest (§15.2)
            plan = self.plan_of(rid)
            notes = []
            if withdrawn:
                notes.append("withdrawn by raiser")
            if self.changed_since_raised(rid):
                notes.append("target changed since raised")
            detail = "; ".join(notes)
            wants_attention = (kind == "HUMAN_QUESTION" or materiality in ("MATERIAL", "CRITICAL")
                               or (kind == "CHALLENGE" and (record.get("fields") or {}).get("serious")))
            if wants_attention:
                o = self._attention({"report": rid}, materiality, plan, detail)
                if not self._resolved_by_human(o.id):
                    out.append(o)
            coordinate = kind in ("AMENDMENT_REQUEST", "BLOCKER") or (materiality != "ROUTINE" and plan is not None)
            if kind == "FINDING" and materiality == "ROUTINE":
                open_units = self.open_item_units() if open_units is None else open_units
                coordinate = bool(self._target_units(rid) & open_units)
            if coordinate and kind != "CHALLENGE":
                holder, owner = self.principal(plan)
                if not self._resolved_by_decision(rid, self.report_outcomes(rid), holder):
                    out.append(make("COORDINATE", {"report": rid}, holder=holder, plan=owner, detail=detail))
        out += self._escalations()
        out += self._floor_events()
        out += self._recurrence()
        out += self._stale_bindings()
        out += self._update_proposed()
        out += self._memory_unavailable()
        out += self._refused_reviews()
        out += self._fence_coordinations()
        out += self.w.rejection_coordinations()
        return out

    def identities(self) -> list[Any]:
        """The report-derived obligations a principal's result can be bound to, computed without conformance
        (review 879fa490 N1): each report's decision and human attention, and each escalation's."""

        from .workflow import make

        out: list[Any] = []
        for rid in self.reports:
            holder, owner = self.principal(self.plan_of(rid))
            out.append(make("COORDINATE", {"report": rid}, holder=holder, plan=owner))
            out.append(self._attention({"report": rid}, self.materiality(rid)[0]))
        out += self._escalations(every=True)
        out += self._stale_bindings(every=True)  # a principal's result may answer one (S-10 item 9)
        out += self._update_proposed(every=True)  # likewise (S-10 items 9, 10)
        return out

    def _escalations(self, every: bool = False) -> list[Any]:
        """``ESCALATE`` means human attention (§15.5; review 879fa490 B2): one per escalating decision, at least
        ``MATERIAL`` and at the materiality of the reports it names, until an authenticated human decides it."""

        out = []
        for rid in self.s.of_kind("COORDINATION_DECISION"):
            record = self.s.record(rid)
            if record["outcome"] != "ESCALATE" or not self.s.acts(rid):
                continue
            named = [r for r in (record["target"] or {}).get("records", []) if r in self.s.records
                     and self.s.record(r)["kind"] in REPORT_KINDS]
            level = max([_RANK["MATERIAL"]] + [_RANK[self.materiality(r)[0]] for r in named])
            plan = next((self.plan_of(r) for r in named if self.plan_of(r)), None)
            o = self._attention({"escalated": rid}, MATERIALITY[level], plan, "escalated by a coordination decision")
            if every or not self._resolved_by_human(o.id):
                out.append(o)
        return out

    def waiting_attention(self, judged: list[Any]) -> list[Any]:
        """Human attention for every judgment obligation waiting on no eligible judge (§5.10 (f), §10.3)."""

        out = []
        for o in judged:
            readiness = self.w.readiness(o)
            if "no eligible judge" in readiness.waiting_on:
                a = self._attention({"waiting": o.id}, "MATERIAL", o.plan, f"{o.kind} waits on a missing judge")
                if not self._resolved_by_human(a.id):
                    out.append(a)
        return out

    # -- floor events (§15.4) -------------------------------------------------------------------------------

    def _floor_events(self) -> list[Any]:
        from .s3 import Consequences

        out = []
        for finding in Consequences(self.d).findings:
            if finding.integrity:
                key = f"integrity:{finding.code}:{','.join(finding.about)}"
                o = self._attention({"floor": key}, "CRITICAL", detail=finding.detail)
                # a late publication's attention is answered only by a counting ACCEPT or REJECT (R81; L6 coverage
                # check's finding): any other human decision on it leaves the event undecided
                answered = self.first_answer(o.id) is not None if finding.code == "LATE_PUBLICATION" \
                    else self._resolved_by_human(o.id)
                if not answered:
                    out.append(o)
        out += self._fence_attentions()
        out += self._plan_amendments()
        out += self._disagreement_floor()
        out += self._delegate_floor()
        return out

    def _plan_amendments(self) -> list[Any]:
        """An amendment changing a plan's objective, or changing or removing an acceptance criterion, against the
        revision then accepted (§15.4), found over the history since the first acceptance and latched: a later
        acceptance does not retire it; only an authenticated human decision does (A8; review 879fa490 B5)."""

        out = []
        for key, plan, detail in self._amendment_events():
            o = self._attention({"floor": key}, "CRITICAL", plan, detail)
            if not self._resolved_by_human(o.id):
                out.append(o)
        return out

    def _amendment_events(self) -> list[tuple[str, str | None, str]]:
        from ssds.content import Item

        from .plans import plans as plans_of

        acceptances = sorted((self.s.position_of(r), r) for r in self.s.of_kind("PLAN_ACCEPTANCE")
                             if self.s.acts(r) and self.s.record(r)["outcome"] == "ACCEPTED")
        if not acceptances:
            return []
        events: dict[str, tuple[str | None, str]] = {}
        accepted_objective: dict[str, str] = {}
        accepted_items: dict[str, str] = {}
        criteria_at: dict[tuple[str, str], dict[str, Any] | None] = {}
        seen: dict[str, str | None] = {}
        index = 0

        def criteria(view: Any, unit: str) -> dict[str, Any] | None:
            for plan in plans_of(view).values():
                if unit in plan.items and isinstance(plan.items[unit].parsed, Item):
                    return dict(plan.items[unit].parsed.acceptance_criteria)
            return None

        for k in range(acceptances[0][0], self.s.n + 1):
            while index < len(acceptances) and acceptances[index][0] <= k:
                fields = self.s.record(acceptances[index][1])["fields"]
                accepted_objective[fields["objective"]["unit"]] = fields["objective"]["rev"]
                for named in fields["items"]:
                    accepted_items[named["unit"]] = named["rev"]
                index += 1
            view = self.s.h.view(k)
            for unit, accepted in accepted_objective.items():
                now = view.rev(unit) if unit in view.structure.units else "ABSENT"
                if now != accepted and seen.get(unit) != now:
                    subject = view.structure.subj(unit) if unit in view.structure.units else unit
                    events[f"objective:{subject}:{now}"] = (subject, "the plan objective changed")
                seen[unit] = now
            for unit, accepted in accepted_items.items():
                now = view.rev(unit) if unit in view.structure.units else "ABSENT"
                if now == accepted or seen.get(unit) == now:
                    seen[unit] = now
                    continue
                seen[unit] = now
                if (unit, accepted) not in criteria_at:
                    found = self.s.plans.item_at(unit, accepted)
                    criteria_at[(unit, accepted)] = criteria(found[0], unit) if found is not None else None
                old = criteria_at[(unit, accepted)]
                new = criteria(view, unit) if now != "ABSENT" else None
                if old and (new is None or any(new.get(c) != e for c, e in old.items())):
                    subject = view.structure.subj(unit) if unit in view.structure.units else None
                    events[f"criteria:{unit}:{now}"] = (subject, "an acceptance criterion changed or was removed")
        return [(key, plan, detail) for key, (plan, detail) in sorted(events.items())]

    def _disagreement_floor(self) -> list[Any]:
        """§6.8's D1/D2 floor event: derived as soon as a failing assessment counts (reading E34) and latched
        from the first position it held, so it is closed only by an authenticated human (review 879fa490 B8)."""

        out = []
        for rid in self._disagreement_events():
            o = self._attention({"floor": f"disagreement:{rid}"}, "CRITICAL", detail="a counting failure on D1/D2 authority")
            if not self._resolved_by_human(o.id):
                out.append(o)
        return out

    def _disagreement_events(self) -> list[str]:
        candidates = []
        for rid in self.s.of_kind("EVIDENCE_ASSESSMENT"):
            then = self.s.h.view(self.s.position_of(rid))
            units = self.d.a.claim_units(rid)
            if any(v.structure.kind(u) in ("D1", "D2") for v in (then, self.s.view) for u in units if u in v.structure.units):
                candidates.append(rid)
        held = []
        for rid in sorted(candidates, key=lambda r: (self.s.position_of(r), r)):
            for k in [self.s.n, *range(self.s.position_of(rid), self.s.n)]:
                if self._disagreement_holds(rid, self._support_at(k)):
                    held.append(rid)
                    break
        return held

    @staticmethod
    def _disagreement_holds(rid: str, d: Any) -> bool:
        a = d.a
        value = lambda node: d.values.get(node, F)  # noqa: E731
        for obligation, records in a.by_obligation.items():
            if rid not in records or not any(a.passing(r) and a.admissible(r, obligation) for r in records):
                continue
            if not (a.failing(rid) and a.starts(rid) and a.admissible(rid, obligation)) or a.stale(rid, d.base, value):
                return False  # an inadmissible assessment enters neither side (§6.2; reading F89)
            return a.disposition(rid, value, d.base, d.j.nonind) == F
        return False

    def _delegate_floor(self) -> list[Any]:
        """Under ``scientific = APPLIES``, every material finding in a result's slots creates human attention."""

        out = []
        for rid in self.s.of_kind("TASK_RESULT"):
            conformance = self.w.conformance(rid)
            if conformance.system_result:
                continue  # a system contract is NOT_APPLIES (§14.1), read without resolving it (N1's cost)
            contract = conformance.contract[0]
            if contract is None or contract.scientific != "APPLIES":
                continue
            slots = (self.s.record(rid).get("fields") or {}).get("slots") or {}
            for name in ("findings", "delegate_returns"):
                entries = slots.get(name)
                for index, entry in enumerate(entries if isinstance(entries, list) else []):
                    if isinstance(entry, dict) and entry.get("materiality") in ("MATERIAL", "CRITICAL"):
                        o = self._attention({"floor": f"delegate:{rid}:{name}:{index}"}, entry["materiality"],
                                            detail="a material finding in a scientific result's slots")
                        if not self._resolved_by_human(o.id):
                            out.append(o)
        return out

    # -- decisions with no report (§15.5, §15.7, §10.4) ----------------------------------------------------

    def _answered(self, obligation_id: str) -> bool:
        return any(c for c in self.w.items.answers_to(obligation_id) if self.s.record(c)["outcome"] in NO_REPORT_OUTCOMES)

    def _recurrence(self) -> list[Any]:
        """§15.7's signals as S-10 item 2 and SD-133 settle them (gate-lift plan §4.2 R19). Signal 1's chain part,
        any chain condition persisting, is no decision here: it is the chains' held decisions (``items.held``;
        ``RECURRENCE`` = 3, SD-55). Its discrepancy part, repeated discrepancies by one route, derives
        ``recurrence.discrepancy`` (SD-150, S-10 revision 7): DISCREPANCY decisions are record-keyed (E31), so no
        chain holds them. Signal 2, a candidate reverting integrated work, derives
        ``recurrence.revert`` keyed on ``id(X)``; signal 3, the second and each later admitted result failing one
        ``HARD`` template on one obligation, ``recurrence.template`` keyed on that result record; signal 4, a result
        whose failure adds a new item to a template's family already holding a failure on another item,
        ``recurrence.family`` keyed on that record. Each is answered once, by the first admitted decision naming it,
        and blocks nothing. Detection is mechanical; the response is judgment."""

        return self._revert_recurrence() + self._result_recurrence()

    def recurrence_identities(self) -> list[Any]:
        """Every recurrence decision derived, answered ones included, for the binding index (L2a/L2b review B2): the
        principal's result bound to one arrives in the request carrying its answer, and S-10 items 2 and 9 and
        SD-133 (a) owe that result its memory slots. Read over item results only, so a result bound to a recurrence
        decision never needs this detection to find its own contract (``Workflow.binding_index``)."""

        return self._revert_recurrence(every=True) + self._result_recurrence(every=True)

    def _revert_recurrence(self, every: bool = False) -> list[Any]:
        """``recurrence.revert`` (S-10 items 2 and 9): the revert predicate on the candidate of an admitted result,
        read in its frame at that result's admission ("derived when the result carrying the reverting candidate is
        admitted"), whether or not ``X`` integrates; for the item's plan's principal, else the standing plan's, else
        the human (§12.5)."""

        from .frames import frame_at, transformation_of
        from .workflow import make

        out: list[Any] = []
        seen: set[str] = set()
        for rid in self.s.of_kind("TASK_RESULT"):
            x_id = self.s.record(rid)["target"].get("transformation")
            if not x_id or x_id in seen:
                continue
            seen.add(x_id)
            x = transformation_of(self.s, x_id)
            if x is None:
                continue
            first = self.w.submitting_result(x_id) or rid
            position = self.s.position_of(first)
            cache = self.s.h.__dict__.setdefault("_reverted_at_admission", {})  # a function of the prefix to it
            if (x_id, position) not in cache:
                cache[(x_id, position)] = frame_at(self.s.h, position, x, self.s.enactment(x_id)).reverted
            reverted = cache[(x_id, position)]
            if not reverted:
                continue
            holder, plan = self.principal(self._plan_of_result(first))
            o = make("COORDINATE", {"recurrence": "revert", "transformation": x_id}, holder=holder, plan=plan,
                     detail=f"recurrence: {x_id[:19]} reverts {', '.join(reverted)}")
            if every or not self._answered(o.id):
                out.append(o)
        return out

    def _result_recurrence(self, every: bool = False) -> list[Any]:
        """``recurrence.template`` and ``recurrence.family`` (SD-133 (a)), and ``recurrence.discrepancy`` (SD-150: the
        second and each later result of one item or part obligation, the route, holding ``DISCREPANCY`` from any
        ``HARD`` template, unless that record already derives ``recurrence.template``), read over the item
        obligations' admitted results in admission order; each keyed on its detecting result record, so a later
        recurrence after an answer derives a new decision and an answered one never reopens (d8ab75c B1)."""

        from .workflow import make

        results = sorted(((e.position, e.result, holder, item) for item in self.w.items.all
                          for holder in (item, *item.parts) for e in holder.enactments), key=lambda r: (r[0], r[1]))
        counts: dict[tuple[str, str], int] = {}
        discrepant: dict[str, int] = {}
        families: dict[str, set[str]] = {}
        out: list[Any] = []
        for _, rid, holder, item in results:
            hits = self.w.conformance(rid).hits
            failed = sorted({h.template for h in hits if h.cls in FAILING
                             and TEMPLATES.get(h.template) is not None and TEMPLATES[h.template].force != HEURISTIC})
            discrepancies = sorted({h.template for h in hits if h.cls == DISCREPANCY})
            if discrepancies:
                discrepant[holder.obligation.id] = discrepant.get(holder.obligation.id, 0) + 1
            repeated, widened = [], []
            for template in failed:
                key = (holder.obligation.id, template)
                counts[key] = counts.get(key, 0) + 1
                if counts[key] >= 2:
                    repeated.append(template)
                family = families.setdefault(template, set())
                if family and item.unit not in family:
                    widened.append(template)
                family.add(item.unit)
            holder_, plan = self.principal(item.plan)
            recurs = bool(discrepancies) and discrepant[holder.obligation.id] >= 2
            again = discrepancies if recurs and not repeated else []
            # one decision per detecting record (SD-150): a template recurrence that is also a repeated discrepancy
            # names the discrepancy in its brief text, its target naming the template signal only (S-10 revision 7)
            also = f"; repeated discrepancy {', '.join(discrepancies)}" if recurs and repeated else ""
            for signal, templates, member in (("template", repeated, "result"), ("family", widened, "finding"),
                                              ("discrepancy", again, "result")):
                if templates:
                    o = make("COORDINATE", {"recurrence": signal, member: rid}, holder=holder_, plan=plan,
                             detail=f"recurrence: {signal} {', '.join(templates)} on {rid[:19]}"
                                    + (also if signal == "template" else ""))
                    if every or not self._answered(o.id):
                        out.append(o)
        return out

    def _stale_bindings(self, every: bool = False) -> list[Any]:
        """``pem.stale_binding`` (Manual §16.11 (e); S-10 item 9; gate-lift L2d): for every resolved owner binding of
        the accepted publication that is stale, whether or not any task is open, one ``COORDINATE`` decision per
        accepted owner change at or after its reference position, keyed on ``{entry, owner unit}`` with the change's
        ``{position}``; for the standing plan's principal, the human with none (§12.5); answered once, by the first
        admitted decision naming it with ``AMEND``, ``CHALLENGE`` or ``ESCALATE``. The answer leaves the binding
        stale. Derived in the admitted state only: a frame's candidate never makes a stale binding less than stale,
        and its owner changes are not admitted. Nothing where the reader is unpinned or names no PEM root (C3)."""

        from .pem import Bindings
        from .workflow import make

        if self.s.frame is not None or self.s.pem.named is None:
            return []
        holder, plan = self.principal(None)
        out = []
        for entry, unit, position in Bindings.of(self.w.d).stale_decisions():
            o = make("COORDINATE", {"pem": "stale_binding", "entry": entry, "owner": unit}, {"position": position},
                     holder=holder, plan=plan,
                     detail=f"memory: {entry}'s owner {unit} changed at position {position}; its binding is stale")
            answered = any(self.s.record(c)["outcome"] in STALE_BINDING_OUTCOMES for c in self.w.items.answers_to(o.id))
            if every or not answered:
                out.append(o)
        return out

    def _update_proposed(self, every: bool = False) -> list[Any]:
        """``pem.update_proposed`` (Manual §16.11 (h); S-10 items 9 and 10; gate-lift L2f): an item result that owes
        ``closeout_learning`` (L2b's owed classes) and answers it ``UPDATE_PROPOSED`` derives one ``COORDINATE``
        decision keyed on that result record, for the principal of the plan holding the item revision the result is
        bound to (whether or not its obligation is derived now), with outcomes ``AMEND`` or ``DECLINE``,
        answered once by the first admitted decision naming it. Nothing here writes, admits or promotes memory: the
        decision is the only effect, and the accepted publication changes only by its own acceptance (§16.11 (a)).
        Nothing where the reader is unpinned or names no PEM root (C3), and nothing from a result that does not owe
        the slot."""

        from .pem import pinned
        from .plans import CLOSEOUT_LEARNING
        from .workflow import make

        if not pinned(self.s):  # whether the slot was owed is read where the result is evaluated (memory_state)
            return []
        from ssds.content import Item

        from .plans import plans as plans_of

        out: list[Any] = []
        for rid in self.s.of_kind("TASK_RESULT"):
            # every item result, its obligation derived now or not: a prose amendment or a superseded part does not
            # retire an unanswered proposal (the ``orphan_decisions`` pattern, RR-8; review N4)
            named = (self.s.record(rid).get("binding") or {}).get("item")
            if not isinstance(named, dict) or not {"unit", "rev"} <= set(named):
                continue  # only an item's result owes closeout; and this never re-enters the binding index
            c = self.w.conformance(rid)
            value = c.slots.get(CLOSEOUT_LEARNING)
            if CLOSEOUT_LEARNING not in c.memory_slots or not isinstance(value, dict) \
                    or value.get("answer") != "UPDATE_PROPOSED":
                continue
            found = self.s.plans.item_at(named["unit"], named["rev"])
            plan = next((subject for subject, p in plans_of(found[0]).items() if named["unit"] in p.items), None) \
                if found is not None and isinstance(found[1].parsed, Item) else None
            holder_, owner = self.principal(plan)
            o = make("COORDINATE", {"pem": "update_proposed", "result": rid}, holder=holder_, plan=owner,
                     detail=f"memory: {rid[:19]} proposes a memory update (closeout learning); answering it writes "
                            "no memory")
            answered = any(self.s.record(x)["outcome"] in UPDATE_PROPOSED_OUTCOMES for x in self.w.items.answers_to(o.id))
            if every or not answered:
                out.append(o)
        return out

    def unavailable(self) -> list[tuple[str, Any, str | None]]:
        """Route 2's memory uncertainties (Manual §16.11 (g)(2), §10.3; S-10 items 8 and 9; gate-lift L2e): for each
        obligation whose last admitted result states one (``Conformance.uncertainty`` on route 2), the
        ``HUMAN_ATTENTION`` (``pem.unavailable``) keyed on the obligation and the cause (target ``{pem: unavailable,
        obligation}``, params ``{cause}``), held by the human, and the human's standing answer, ``ACCEPT``, ``REJECT``
        or None: the latest authenticated, in-force ``HUMAN_DECISION`` naming it with one of those. Route 1's
        uncertainty goes to the review of the work instead (``Briefing.memory_uncertainties``). Nothing where the
        reader is unpinned or names no PEM root (C3)."""

        from .workflow import HUMAN, make

        if self.s.pem.named is None:
            return []
        last: dict[str, str] = {}
        for rid in sorted(self.s.of_kind("TASK_RESULT"), key=lambda r: (self.s.position_of(r), r)):
            obligation = (self.s.record(rid).get("binding") or {}).get("obligation")
            if isinstance(obligation, str):
                last[obligation] = rid
        out = []
        for obligation, rid in sorted(last.items()):
            c = self.w.conformance(rid)
            found = c.uncertainty
            if found is None or c.route != 2:
                continue
            bound = self.w.binding_index().get(obligation)
            a = make("HUMAN_ATTENTION", {"pem": "unavailable", "obligation": obligation}, {"cause": found[1]},
                     holder=HUMAN, plan=bound.plan if bound is not None else None,
                     detail=f"memory unavailable ({found[1]}) stated by {rid[:19]}: accept or reject the uncertainty "
                            "for this obligation")
            answer = self.pem_answer(a.id)
            out.append((obligation, a, self.s.record(answer)["outcome"] if answer is not None else None))
        return out

    # -- fences and late publication (catalogue §22.3; integration design I10; gate-lift plan R80, R81) ----------

    def fence_attention(self, n: int) -> Any:
        """``HUMAN_ATTENTION({"fence": <n's entry digest>})``, ``CRITICAL`` (§15.4), on the plan of ``n``'s item (R80)."""

        digest = self.s.h.chain.entries[n].digest
        plan = self._plan_of_change(digest) or self._admission_plan(n)  # an item's plan, else the admission's (R91)
        return self._attention({"fence": digest}, "CRITICAL", plan=plan,
                               detail="an integration was fenced: re-apply it (ACCEPT) or keep the fence (REJECT)")

    def late_attention(self, n: int) -> Any:
        """The ``LATE_PUBLICATION`` finding's floor attention for admission ``n`` (§15.4, §22.2)."""

        return self._attention({"floor": f"integrity:LATE_PUBLICATION:{n}"}, "CRITICAL")

    @cached_property
    def _late(self) -> frozenset[int]:
        from .publication import publication_at

        return frozenset(publication_at(self.s.h, self.s.n).late)

    def first_answer(self, attention: str) -> str | None:
        """The decision answering a fence or late attention (R81): the first authenticated, in-force
        ``HUMAN_DECISION`` naming it with ``ACCEPT`` or ``REJECT``. One request carries at most one (Admission), so
        positions order them; a loss boundary that takes it out of force reopens the attention."""

        answers = sorted((self.s.position_of(h), h) for h in self.s.of_kind("HUMAN_DECISION")
                         if self.s.record(h)["target"].get("obligation") == attention
                         and self.s.record(h)["actor_class"] == "HUMAN" and self._in_force(h)
                         and self.s.record(h)["outcome"] in ("ACCEPT", "REJECT"))
        return answers[0][1] if answers else None

    def fence_answer(self, n: int) -> str | None:
        """``ACCEPT`` (re-apply), ``REJECT`` (keep the fence) or None: read from the decision, not the attention's
        presence, so an earlier decision stands after an ABA ``late(n)`` (R81; re-check N-e)."""

        found = self.first_answer(self.fence_attention(n).id)
        return self.s.record(found)["outcome"] if found is not None else None

    def late_answer(self, n: int) -> str | None:
        found = self.first_answer(self.late_attention(n).id)
        return self.s.record(found)["outcome"] if found is not None else None

    def _fence_attentions(self) -> list[Any]:
        """One per fenced admission, from its first fence, until its decision counts; none once ``late(n)``: the
        late publication's own attention is the event's one decision (I10, R80)."""

        out = []
        for n in sorted(self.s.fences):
            if n in self._late:
                continue
            o = self.fence_attention(n)
            if self.first_answer(o.id) is None:
                out.append(o)
        return out

    # -- the coordinations a fence or late decision derives (gate-lift plan R86, R91; SD-176 to SD-178) ----------

    def _integrated_item(self, n: int) -> Any:
        """The item obligation (or part) whose enactment integration ``n`` integrated, at ``n``; None for a non-item
        admission (a principal's plan change, a ``CONTRACT`` task)."""

        earlier = self.w.at(n)
        for item in [*earlier.items.all, *(p for i in earlier.items.all for p in i.parts)]:
            if any(e.integrated == n for e in item.enactments):
                return item
        return None

    def _admission_plan(self, n: int) -> str | None:
        cache = self.s.h.__dict__.setdefault("_admission_plans", {})  # a fact of the prefix before n (S3: cost)
        if n not in cache:
            cache[n] = self._admission_plan_uncached(n)
        return cache[n]

    def _admission_plan_uncached(self, n: int) -> str | None:
        """The plan of the obligation a non-item admission's result was bound to (a principal writes only its own
        plan's units; R91)."""

        integration = self.s.h.integrations.get(n)
        result = self.w.submitting_result(integration.transformation) if integration and integration.transformation \
            else None
        bound = (self.s.record(result).get("binding") or {}).get("obligation") if result else None
        if not isinstance(bound, str):
            return None
        earlier = self.w.at(n - 1)
        found = earlier.binding_index().get(bound)
        if found is None:  # an event-keyed coordination (R86, R91) is outside the binding index (Codex K3, M2):
            reports = Reports(earlier)  # any event-keyed coordination at n - 1, answered or still open
            found = next((o for k in sorted(earlier.s.fences.keys() | reports._late) for key in ("late", "reapply")
                          if (o := reports._coordination(k, key)).id == bound), None)
        return found.plan if found is not None else None

    def _units_changed(self, n: int) -> dict[str, str | None]:
        """The units admission ``n`` changed, at their revisions at ``n`` (None: removed). Every unit, not only plan
        units: a non-item admission may change none (a ``CONTRACT`` task), and SD-178's revert must undo its change."""

        before, after = self.s.h.view(n - 1), self.s.h.view(n)
        out = {}
        for unit in sorted(set(before.structure.units) | set(after.structure.units)):
            if before.structure.subj(unit) is None and after.structure.subj(unit) is None:
                continue
            rev_before = before.rev(unit) if unit in before.structure.units else None
            rev_after = after.rev(unit) if unit in after.structure.units else None
            if rev_before != rev_after:
                out[unit] = rev_after
        return out

    def _amends(self, decision: str) -> list[tuple[str, str, frozenset[int], bool]]:
        """Each in-force principal ``AMEND`` naming an event-keyed coordination, with its plan change's state (R86,
        revision 84) and every position where it stands: ``"integrated"`` (standing at one or more positions: the
        unfenced integration, the fenced one accepted late, and each completed re-application), ``"pending"`` (neither
        integrated nor refused, or integrated and fenced with the fence not kept: unanswered, or re-applied and
        pending) or ``"dead"`` (refused, or a kept fence on it, or no plan change). The positions are kept whole for
        the consuming coordination's own predicate (revision 89; the narrow re-check of revision 88, Codex M1), and so
        is whether any alternative is still in flight (a pending re-application or late decision beside standing
        positions), so a wait survives non-qualifying positions (revision 91; the check of revision 89, Codex M1)."""

        out = []
        for c in self.w.items.answers_to(decision):
            record = self.s.record(c)
            if record["outcome"] != "AMEND" or not self._in_force(c):
                continue
            task = (record.get("binding") or {}).get("task")
            state, at, flight = "dead", frozenset(), False
            for rid in self.s.of_kind("TASK_RESULT"):
                result = self.s.record(rid)
                x = (result.get("target") or {}).get("transformation")
                if (result.get("binding") or {}).get("task") != task or not x:
                    continue
                m = self.s.integrated.get(self.s.enactment(x) or "")
                if m is None:
                    state = "dead" if x in self.w.items.refused else "pending"
                elif m not in self.s.fences and self._landed(m):
                    state, at = "integrated", frozenset({m})
                elif m not in self.s.fences:  # OVERTAKEN and unfenced: late, its late decision governs; settled
                    # (never fenceable), dead; unsettled (a fence may still come), pending (revision 89, B1)
                    state, at, flight = (self._fenced_change(m) if m in self._late else
                                         ("dead", frozenset(), False) if self.s.settled(m) else
                                         ("pending", frozenset(), True))
                else:
                    state, at, flight = self._fenced_change(m)
                break
            out.append((c, state, at, flight or state == "pending"))
        return out

    def _landed(self, m: int) -> bool:
        """An unfenced change counts as integrated unless it is ``OVERTAKEN`` (R87's reading of "not landed"; L6's
        narrow re-check B2): an ``UNKNOWN`` class (no ancestry reader) keeps the count. An ``OVERTAKEN`` one waits while
        unsettled (a fence may still fence it, R77); once settled it can never be fenced, so it reads dead, ready again
        (S2), unless it lands late, when its late decision governs (revision 89: S2's "dead" needs settlement, B1)."""

        from .publication import OVERTAKEN, publication_at

        return publication_at(self.s.h, self.s.n).classes.get(m) != OVERTAKEN

    def _fenced_change(self, m: int) -> tuple[str, frozenset[int], bool]:
        """The state of a fenced (or late) plan change at ``m`` and every position where it stands (same-family check
        B1): published late and accepted, it stands at ``m``; re-applied (fence ``ACCEPT``), it stands also where each
        completed re-application's ``AMEND`` integrated, whatever ``m``'s later late event (I10: an earlier decision
        stands); late and rejected, or its fence kept, with no completed re-application, it is dead; otherwise
        (undecided, or a re-application pending) it is pending. Every standing position is returned, none chosen
        first (revision 89: each choice of order lost the other, Codex M1 of revisions 87 and 88), with whether an
        alternative is still in flight: an undecided late event, or a pending re-application (revision 91)."""

        answer = self.fence_answer(m) if m in self.s.fences else None
        late = self.late_answer(m) if m in self._late else None
        stands = {m} if late == "ACCEPT" else set()
        flight = m in self._late and late is None
        if answer == "ACCEPT":
            reapply = self._coordination(m, "reapply")
            for _, state, at, pending in self._amends(reapply.id):
                if state == "integrated":
                    stands |= at
                flight = flight or pending
            return ("integrated", frozenset(stands), flight) if stands else ("pending", frozenset(), True)
        if stands:
            return "integrated", frozenset(stands), False
        if m in self._late:  # late and undecided: pending, even under a kept fence (its late decision governs)
            return ("dead", frozenset(), False) if late == "REJECT" else ("pending", frozenset(), True)
        return ("dead", frozenset(), False) if answer == "REJECT" else ("pending", frozenset(), True)

    def _coordination(self, n: int, key: str) -> Any:
        """The event-keyed ``COORDINATE(plan)`` of admission ``n``: ``key`` is ``"late"`` (the revert) or
        ``"reapply"`` (R86, R91)."""

        from .workflow import make

        item = self._integrated_item(n)
        holder, plan = self.principal(item.plan if item is not None else self._admission_plan(n))
        return make("COORDINATE", {"plan": plan, key: self.s.h.chain.entries[n].digest}, holder=holder, plan=plan,
                    detail="revert a late publication" if key == "late" else "re-apply a fenced change")

    def _undoes(self, n: int, m: int) -> bool:
        """SD-178 (revision 84): integration ``m`` changes or removes each unit ``n`` changed that exists before
        ``m`` (absence on either side counts as a change): ``m``'s own change is read."""

        before, after = self.s.h.view(m - 1), self.s.h.view(m)
        changed = [u for u in self._units_changed(n) if u in before.structure.units]
        return all(u not in after.structure.units or after.rev(u) != before.rev(u) for u in changed)  # vacuous: B2

    def fence_coordination_state(self, o: Any) -> tuple[str | None, str | None]:
        """(``"answered"``, ``"pending"`` or None, the ``AMEND``) of a late-revert or re-apply coordination (R86,
        R91; SD-176 to SD-178; consolidated in revision 84)."""

        target = o.target
        digest = target.get("late") or target.get("reapply")
        n = self.w.items.entry_positions.get(digest)
        amends = self._amends(o.id)
        if n is None or not amends:
            return None, None
        if "late" in target:
            item = self._integrated_item(n)
            if item is not None:  # answered once n's item obligation is no longer derived, whoever's change ended it
                alive = any(i.unit == item.unit and i.key == item.key
                            for i in [*self.w.items.all, *(p for x in self.w.items.all for p in x.parts)])
                if not alive:
                    return "answered", amends[0][0]
            else:
                done = next((c for c, state, at, _ in amends
                             if state == "integrated" and any(self._undoes(n, m) for m in at)), None)
                if done is not None:
                    return "answered", done
        else:
            done = next((c for c, state, _, _ in amends if state == "integrated"), None)
            if done is not None:
                return "answered", done
        # unanswered: wait while any alternative is in flight, beside non-qualifying standing positions (Codex M1)
        pending = next((c for c, _, _, flight in amends if flight), None)
        return ("pending", pending) if pending is not None else (None, amends[-1][0])

    def _fence_coordinations(self) -> list[Any]:
        """A late ``REJECT`` of an admission with an effect derives the revert's ``COORDINATE(plan)`` (R86; SD-176
        item, SD-178 non-item; a records-only admission has nothing to revert, A8); a fence ``ACCEPT`` of a non-item
        admission derives the re-apply's (R91, SD-177), and keeps it if ``n`` later goes late (an earlier decision
        stands, I10; same-family check B3). Answered only by a counted ``AMEND``. Cached per workflow (B4)."""

        cache = self.w.__dict__
        if "_fence_coordinations" in cache:
            return cache["_fence_coordinations"]
        out = []
        for n in sorted(self.s.fences.keys() | self._late):
            wanted = []
            if n in self._late and self.late_answer(n) == "REJECT" and self.s._admission_effect(n) is not None:
                wanted.append("late")
            if n in self.s.fences and self.fence_answer(n) == "ACCEPT" and self._integrated_item(n) is None:
                wanted.append("reapply")
            for key in wanted:
                o = self._coordination(n, key)
                if self.fence_coordination_state(o)[0] != "answered":
                    out.append(o)
        cache["_fence_coordinations"] = out
        return out

    def rejection_coordinations(self) -> dict[str, list[Any]]:
        """The adverse plan-acceptance coordinations, by ``PLAN_ACCEPT`` identity (catalogue §10.2's
        ``COORDINATE(plan)``; SD-183; gate-lift plan R135): for each derived ``PLAN_ACCEPT(o)`` and each rejection
        ``j⁻`` in ``standing_rejections(o)`` (the veto owner's reach and relief, R130, R131), ``COORDINATE`` with
        target ``{plan, rejection: j⁻, reached}``, ``reached`` the current item revisions of ``o`` that ``j⁻`` reaches,
        held by ``principal(plan)`` on ``o``'s plan, a rejection recorded in another plan included.

        Condition-keyed: it is derived only while its condition holds, so a tightening that keeps the reach re-keys
        it, and an R2 change outside the meet, a later relief or an upheld challenge of the rejection ends it. No
        answer is read (not ``answers_to``): a revert recreates the same identity, which an earlier ``AMEND`` does not
        answer (R135). Cached per workflow, as ``_fence_coordinations``."""

        from .workflow import make

        cache = self.w.__dict__
        if "_rejection_coordinations" in cache:
            return cache["_rejection_coordinations"]
        j, out = self.w.d.j, {}
        for o in self.w.base_obligations:
            if o.kind != "PLAN_ACCEPT":
                continue
            holder, plan = self.principal(o.plan)
            for r in j.standing_rejections(o):
                reached = j.plan_reached(self.s.record(r)["fields"], o.target)
                out.setdefault(o.id, []).append(make(
                    "COORDINATE", {"plan": plan, "rejection": r, "reached": reached}, holder=holder, plan=plan,
                    detail="an adverse plan acceptance: change a reached revision"))
        cache["_rejection_coordinations"] = out
        return out

    def late_revert_open(self, n: int) -> bool:
        """The late revert of item integration ``n`` is owed: its late attention answered ``REJECT`` and its
        coordination not answered (R86: the item's route is held meanwhile)."""

        if n not in self._late or self.late_answer(n) != "REJECT":
            return False
        digest = self.s.h.chain.entries[n].digest
        return any(o.target.get("late") == digest for o in self._fence_coordinations())

    def pem_answer(self, attention: str) -> str | None:
        """The human's standing answer to a ``pem.unavailable`` attention: the latest authenticated, in-force
        ``HUMAN_DECISION`` naming it with ``ACCEPT`` or ``REJECT`` (L2e's "latest counts"), or None. The one owner
        derivation's waits and Admission's ``standing`` citation read (gate-lift R27, C7)."""

        answers = sorted((self.s.position_of(h), h) for h in self.s.of_kind("HUMAN_DECISION")
                         if self.s.record(h)["target"].get("obligation") == attention
                         and self.s.record(h)["actor_class"] == "HUMAN" and self._in_force(h)
                         and self.s.record(h)["outcome"] in UNAVAILABLE_OUTCOMES)
        return answers[-1][1] if answers else None

    def _memory_unavailable(self) -> list[Any]:
        """The ``HUMAN_ATTENTION`` (``pem.unavailable``) shown: each unanswered one while its obligation waits on it,
        the reader ``UNREADABLE`` now (§10.3: the route that restores the entry, derived while it waits). After an
        answer none is derived: ``ACCEPT`` makes the obligation ready; after ``REJECT`` it waits for a readable reader,
        with no derived route to that (S-10 item 9)."""

        facts = self.s.pem.facts
        if facts is None or facts.readable:
            return []
        return [a for _, a, answer in self.w.unavailable if answer is None]

    def _plan_of_result(self, rid: str) -> str | None:
        """The plan of the item a result is bound to, when that item is derived now."""

        named = (self.s.record(rid).get("binding") or {}).get("item")
        if isinstance(named, dict):
            for item in self.w.items.all:
                if item.unit == named.get("unit"):
                    return item.plan
        return None

    def _refused_reviews(self) -> list[Any]:
        """A REFUSED joint-invariant or specification review derives a coordination decision until one answers
        it (§10.4): for the plan of the item whose enactment made the change, else the standing plan."""

        from .workflow import REFUSED, make

        out = []
        for o in self.w.base_obligations:
            if o.kind not in ("JOINT_INVARIANT", "SPEC_REVIEW") or self.w.discharge(o) != REFUSED:
                continue
            holder, plan = self.principal(self._plan_of_change(o.params.get("change") or o.target.get("change")))
            decision = make("COORDINATE", {"refused": o.id}, holder=holder, plan=plan, detail=f"refused {o.kind}")
            if not self._answered(decision.id):
                out.append(decision)
        return out

    def _plan_of_change(self, digest: str | None) -> str | None:
        for entry in self.s.h.chain.entries[: self.s.n + 1]:
            if entry.digest != digest:
                continue
            integration = self.s.h.integrations.get(entry.position)
            if integration is None or not integration.transformation:
                return None
            result = self.w.submitting_result(integration.transformation)
            named = (self.s.record(result).get("binding") or {}).get("item") if result else None
            if isinstance(named, dict):
                for item in self.w.items.all:
                    if item.unit == named.get("unit"):
                        return item.plan
        return None
