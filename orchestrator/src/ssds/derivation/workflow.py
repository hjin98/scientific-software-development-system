"""The S3 workflow layer: obligations, answering, readiness and discharge (catalogue §10.2-§10.5, §11.2).

Derived obligations follow from rules and state; they are never authored and
appear and disappear as derivation changes (§10.1). Each has a deterministic
identity (reading E4), a holder role (§10.2, §12.3), and in each state an
answer (§10.3), a readiness and a discharge value (§10.4). Readiness is
derived from the ledger and content alone; whether a ready obligation is
dispatched is the Dispatcher's (Phase F) and never feeds back here.

This module derives the judgment obligations and plan obligations of Phase E
step 3: ``PLAN_ACCEPT``, ``CONTRACT``, ``ACCEPT``, ``GATE``, the revising
review ``REVIEW(s, r)``, ``ADJUDICATE``, ``ADJUDICATE_DISAGREEMENT``,
``REVALIDATE``, ``REREVIEW`` (on ``ssds-rules/4`` only; A13, A20, G2 register
S-45), ``SPEC_REVIEW`` and ``JOINT_INVARIANT``. Item obligations and
their routes, ``COORDINATE`` and ``HUMAN_ATTENTION`` are step 5's; ``REVIEW(X)``
comes with conformance (step 4); ``REALIZE``, ``ASSESS``, ``RERUN`` and
``READING`` are triggered by §17's realization machinery (Phase F).
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from functools import cached_property
from typing import Any

from ssds.content import Item, TreeView
from ssds.ledger.read import CUTOVER_RULESET, submits

from .frames import in_enactment_frame
from .judgment import RouteEligibility
from .obligations import obligation_id
from .outcomes import ADVERSE, PASSING
from .runs import REVISING_REVIEW, revising_review_id
from .state import NEVER_PROVISIONAL, UNKNOWN, F, P, T, triple_key

# Holder roles (§12.3) and the Dispatcher.
PRINCIPAL, IMPLEMENTER, INVESTIGATOR, REVIEWER, HUMAN, DISPATCHER = (
    "PRINCIPAL", "IMPLEMENTER", "INVESTIGATOR", "REVIEWER", "HUMAN", "DISPATCHER")
READY, READY_PROVISIONAL, WAITING, ANSWERED = "READY", "READY_PROVISIONAL", "WAITING", "ANSWERED"
#: The holders a task is issued to (§12.3's agent role templates, the principal's R1 included); the human holds briefs
#: and the Dispatcher's own obligations are its mechanical duty.
AGENT_ROLES = frozenset({PRINCIPAL, IMPLEMENTER, INVESTIGATOR, REVIEWER})
DISCHARGED, DISCHARGED_PROVISIONAL, OPEN, REFUSED = "DISCHARGED", "DISCHARGED_PROVISIONAL", "OPEN", "REFUSED"
#: The judgment kind that answers each judgment obligation kind (§10.3).
ANSWER_KIND = {"ACCEPT": "ACCEPTANCE", "GATE": "GATE_DECISION", "PLAN_ACCEPT": "PLAN_ACCEPTANCE",
               "ADJUDICATE": "ADJUDICATION", "SPEC_REVIEW": "REVIEW", "JOINT_INVARIANT": "REVIEW", "REVIEW": "REVIEW"}
#: Item obligation kinds (§10.2): an accepted, issuable item of that kind with a contract.
ITEM_KINDS = frozenset({"IMPLEMENT", "REPAIR", "MIGRATE", "AUTHOR", "DOCUMENT", "INVESTIGATE"})
#: Obligation kinds answered by a judgment, which wait on an eligible judge (§10.3).
JUDGED = frozenset(ANSWER_KIND) | {REVISING_REVIEW, "ADJUDICATE_DISAGREEMENT", "REVALIDATE", "REREVIEW", "ASSESS",
                                    "READING"}
#: Subject kinds that owe no ACCEPT(s): plans (PLAN_ACCEPT, §11.2) and the system units (§1.8).
#: ``EXTERNAL``: an import records another process's acceptance, which no obligation asks for (Phase G plan GR36).
NO_ACCEPT_KINDS = frozenset({"PLAN", "MANIFEST", "POLICY", "UNCLASSIFIED", "EXTERNAL"})
#: Kinds whose answer carries an independence requirement (§5.10 (f)).
INDEPENDENT = frozenset({"ACCEPT", "PLAN_ACCEPT", "SPEC_REVIEW", "JOINT_INVARIANT", REVISING_REVIEW, "ADJUDICATE",
                         "REVIEW"})


@dataclass(frozen=True, order=True)
class Obligation:
    kind: str
    target_json: str  # canonical JSON of the target, so obligations order and hash deterministically
    params_json: str
    id: str
    holder: str
    plan: str | None = None
    detail: str = ""

    @property
    def target(self) -> Any:
        return json.loads(self.target_json)

    @property
    def params(self) -> Any:
        return json.loads(self.params_json)


def make(kind: str, target: Any, params: Any = None, holder: str = REVIEWER, plan: str | None = None,
         detail: str = "") -> Obligation:
    params = params or {}
    return Obligation(kind, json.dumps(target, sort_keys=True), json.dumps(params, sort_keys=True),
                      obligation_id(kind, target, params), holder, plan, detail)


#: The principal's task kinds whose candidate writes its plan's units (catalogue §13.6; gate-lift plan R118).
PRINCIPAL_SYSTEMS = frozenset({"COORDINATE", "CONTRACT"})


def principal_system(record: Any) -> str | None:
    """``COORDINATE`` or ``CONTRACT`` when ``record`` is bound to a principal's task of that kind, else None: its
    binding names the system contract ``{system: <kind>, version}`` its envelope's ``contract_revision`` binds (§12.2,
    F66), which authentication checks equal (``authenticate.py``), so no obligation needs resolving to read it."""

    item = (record.get("binding") or {}).get("item") if isinstance(record, dict) else None
    system = item.get("system") if isinstance(item, dict) else None
    return system if system in PRINCIPAL_SYSTEMS else None


#: The disposition step's ``params`` (the register's S-3 row; gate-lift plan R144): the investigator step keeps today's
#: identity, no ``params``.
DISPOSE = {"step": "dispose"}
#: ``INTAKE``'s waits (gate-lift plan R145, R147): F-e's investigator step, and one whose budget is spent, until R30's
#: widening builds their human attention (C37, L8m). R146's wait on a foreign change's disposition step is lifted by
#: S-2 (L8f, R165); L8l adds its own wait for an offer if it needs one
FE_WAIT = "nothing can classify or dispose it (F-e); its human attention waits on L8m"
BUDGET_WAIT = ("its budget is spent ({n} results without a standing classification); its escalation's human attention "
               "waits on L8m (C37)")
#: Their ``ssds-rules/3`` text, naming the attention L8m derives (R188): the step stays ``WAITING``.
FE_WAIT_ATTENTION = "nothing can classify or dispose it (F-e); its human attention is {attention}"
BUDGET_WAIT_ATTENTION = ("its budget is spent ({n} results without a standing classification); its human attention is "
                         "{attention}")


def rejection_wait(c: Obligation) -> str:
    """``PLAN_ACCEPT``'s wait on an adverse plan-acceptance coordination (SD-183; gate-lift plan R137): what ends it,
    the principal's ``AMEND`` and the other routes, so a principal disputing the rejection is pointed at its challenge
    (§5.10 (d) route 4; same-family N5, N6)."""

    reached = ", ".join(f"{e['unit']}@{e['rev']}" for e in c.target["reached"])
    return (f"an adverse plan acceptance {c.target['rejection']} reaches {reached}: COORDINATE {c.id}, the principal's "
            "AMEND changing a reached revision, ends it, as does the rejecter's or the owner's later relief on this "
            "target or an upheld challenge of the rejection (an owner's supersession of a plan acceptance is unbuilt, "
            "CONDITIONAL_SUPERSESSION)")


@dataclass(frozen=True)
class Readiness:
    state: str  # READY | READY_PROVISIONAL | WAITING | ANSWERED
    waiting_on: tuple[str, ...] = ()


class Workflow:
    """The obligations of one derived state, with their answers, readiness and discharge."""

    def __init__(self, support: Any) -> None:
        self.d = support
        self.s = support.s
        self.routes = RouteEligibility(support.j)

    # -- helpers --------------------------------------------------------------------------------

    def _value(self, node: Any) -> int:
        return self.d.values.get(node, F)

    def _native(self, subject: str) -> bool:
        return self.s.mode(subject) == "NATIVE"

    def _revised_kind(self, subject: str) -> bool:
        return self._native(subject) and self.s.view.structure.kind(subject) in ("D1", "D2")

    def _subjects(self) -> list[str]:
        units = self.s.view.structure.units
        return sorted(u for u, unit in units.items() if unit.subject and self.s.view.structure.subj(u) == u)

    def _triple(self, subject: str) -> dict[str, str]:
        s, scope, rev = self.s.subject_triple(subject)
        return {"subject": s, "scope_id": scope, "rev": rev}

    def _run_params(self, subject: str) -> dict[str, Any]:
        if not self._revised_kind(subject):
            return {}
        run = self.s.runs.rid(subject)
        return {"run": list(run)} if run else {}

    def counting(self, subject: str) -> list[str]:
        """Revision-assessment records for ``(s, cur(s))`` that count: in the run, standing (§10.2)."""

        rev = self.s.cur(subject)
        return [r for r in self.s.runs.assessment_records(subject, rev)
                if self.s.runs.in_run(r, subject) and self.d.base(r) != F]

    # -- plan acceptance and issuability (§11.2) ------------------------------------------------

    @cached_property
    def plan_acceptances(self) -> list[str]:
        return [r for r in self.s.of_kind("PLAN_ACCEPTANCE")
                if self.s.record(r)["outcome"] == "ACCEPTED" and self.d.current(r) > F]

    def covered(self, item_unit: str) -> str | None:
        """A current plan acceptance covering the item's current revision (through ``⊑``), or None.

        Current means ``T``, or ``P`` only inside a provisional scope covering the item (§10.3, §10.5); the
        acceptance must also name the plan's current Objective revision, which every plan acceptance names
        ``EXACT`` (§13.2)."""

        subject = self.s.plans.items[item_unit][0] if item_unit in self.s.plans.items else None
        plan = self.s.plans.plans.get(subject) if subject else None
        objective = (plan.objective, self.s.cur(plan.objective)) if plan is not None and plan.objective else None
        for rid in self.plan_acceptances:
            fields = self.s.record(rid)["fields"]
            if objective is None or (fields["objective"]["unit"], fields["objective"]["rev"]) != objective:
                continue
            if self.d.current(rid) == P and not self.provisional_scope("PLAN_ACCEPT", (), (item_unit,)):
                continue
            for named in fields["items"]:
                if named["unit"] == item_unit and self.s.plans.tightens_to_current(item_unit, named["rev"]):
                    return rid
        return None

    def issuable(self, item_unit: str) -> bool:
        """Covered by a current plan acceptance, with a contract and no lint finding (§11.2, §11.3)."""

        if item_unit not in self.s.plans.items or self.covered(item_unit) is None:
            return False
        _, part = self.s.plans.items[item_unit]
        return isinstance(part.parsed, Item) and part.parsed.contract is not None and not self.s.plans.item_lint(item_unit)

    # -- the obligations ------------------------------------------------------------------------

    @cached_property
    def obligations(self) -> tuple[Obligation, ...]:
        """Every obligation of the state: the base obligations, and the report, floor and recurrence
        obligations with human attention for judgments waiting on a missing judge (§15)."""

        from .attention import Attentions, active
        from .reports import Reports

        reports = Reports(self)
        base = list(self.base_obligations)
        if active(self.s):  # R183, R188: the persisting conditions, outside base_obligations, keyed with their onset
            found = base + reports.obligations + Attentions.of(self).conditions(base)
        else:
            found = base + reports.obligations + reports.waiting_attention([o for o in base if self.judged(o)])
        unique = {o.id: o for o in found}
        # §16.11 (g)(2): the HUMAN_ATTENTION (pem.unavailable) is the route of an obligation that waits on it, so it is
        # derived only while that obligation is derived here and still open (unanswered; an item undischarged)
        for o in [o for o in unique.values() if o.kind == "HUMAN_ATTENTION" and o.target.get("pem") == "unavailable"]:
            if not self._open(unique.get(o.target.get("obligation"))):
                del unique[o.id]
        return tuple(sorted(unique.values()))

    def _open(self, o: Obligation | None) -> bool:
        """``o`` is derived and open: a judgment obligation unanswered, an item obligation undischarged."""

        if o is None or o.kind == "HUMAN_ATTENTION":
            return False
        if self.coverage_requests.request_for(o) is not None:
            return self.discharge(o) == OPEN
        if o.kind in ANSWER_KIND and self.answer(o) is not None:
            return False
        if o.kind in ITEM_KINDS:
            item = self.items.of(o.id)
            return item is not None and item.discharge() == OPEN
        return True

    @cached_property
    def unavailable(self) -> list[tuple[str, Obligation, str | None]]:
        """Route 2's memory uncertainties with the human's answers (``Reports.unavailable``), derived once here."""

        from .reports import Reports

        return Reports(self).unavailable()

    def standing_acceptance(self, obligation: str, cause: str) -> str | None:
        """The standing ``HUMAN_DECISION ACCEPT`` of the memory uncertainty ``(obligation, cause)`` (§16.11 (g)(2)):
        the human's standing answer to its ``pem.unavailable`` attention when that is an ``ACCEPT``; None when it is
        unanswered or the latest answer is a ``REJECT`` (gate-lift R27, C7)."""

        from .reports import Reports

        attention = make("HUMAN_ATTENTION", {"pem": "unavailable", "obligation": obligation}, {"cause": cause},
                         holder=HUMAN).id
        answer = Reports(self).pem_answer(attention)
        return answer if answer is not None and self.s.record(answer)["outcome"] == "ACCEPT" else None

    def review_memory_wait(self, transformation: str) -> str | None:
        """C7 (SD-155; §16.11 (g)(2), §10.3): ``REVIEW(X)`` of a route-2 result with a candidate stating a memory
        uncertainty waits on the result's ``pem.unavailable`` attention and is not dispatched; after a ``REJECT`` it
        stays waiting, and ``X`` never passes review. None once a standing ``ACCEPT`` exists, or with no such result."""

        from .reports import Reports

        result = self.current_result(transformation)
        c = self.conformance(result) if result is not None else None
        if c is None or c.route != 2 or c.at_admission.uncertainty is None:
            return None
        obligation, cause = c.at_admission.uncertainty  # fixed at the result's admission (SD-155: X never passes)
        if self.standing_acceptance(obligation, cause) is not None:
            return None
        attention = make("HUMAN_ATTENTION", {"pem": "unavailable", "obligation": obligation}, {"cause": cause},
                         holder=HUMAN).id
        if Reports(self).pem_answer(attention) is None:
            return f"memory unavailable ({cause}): waits on the human's decision on {attention}"
        return f"memory unavailable ({cause}): the human rejected the uncertainty ({attention}); this candidate " \
               "never passes review"

    @cached_property
    def _decision_attentions(self) -> frozenset[str]:
        return self._decision_attentions_uncached()

    def decision_attentions(self) -> frozenset[str]:
        return self._decision_attentions

    def _decision_attentions_uncached(self) -> frozenset[str]:
        """The human attentions a ``HUMAN_DECISION`` may answer here (gate-lift R30, widened by R82 for SD-168's two
        targets only): ``pem.unavailable`` attentions as ``pem_attentions``; and each fence attention and
        ``LATE_PUBLICATION`` attention derived now (the first decision counts, R81)."""

        from .reports import Reports

        reports = Reports(self)
        derived = {o.id for o in self.obligations}
        fences = {reports.fence_attention(n).id for n in self.s.fences}
        late = {reports.late_attention(n).id for n in reports._late}
        return self.pem_attentions() | frozenset((fences | late) & derived)

    def unsettled_fences(self) -> dict[int, frozenset[str]]:
        if "_unsettled_fences" not in self.__dict__:
            self.__dict__["_unsettled_fences"] = self._unsettled_fences_uncached()
        return self.__dict__["_unsettled_fences"]

    def _unsettled_fences_uncached(self) -> dict[int, frozenset[str]]:
        """Each admission fenced and not settled here -> what a decision on it names (F41, R84): its fence
        attention, its integrated enactment's records (its task results and its frame ``X`` and ``X'`` records), and
        ``id(X)`` and ``id(X')``. The enactment is ``X`` with every clean rebase of it (catalogue §6.9 R12), so a
        record framed in a sibling rebase ``X'_m``, which did not integrate, is named as the integrated ``X'_n``'s is,
        by the one frame test ``in_enactment_frame`` (gate-lift plan L9b, A9-G18)."""

        from .frames import in_enactment_frame, transformation_of
        from .reports import Reports

        reports = Reports(self)
        out: dict[int, frozenset[str]] = {}
        for n in self.s.fences:
            if self.s.settled(n):
                continue
            names = {reports.fence_attention(n).id}
            integration = self.s.h.integrations.get(n)
            x = integration.transformation if integration is not None else None
            if x:
                original = self.s.h.rebased(x, self.s.n) or x
                names |= {original} | {r for r, found in self.s.h.rebases_through(self.s.n).items()
                                       if found[0] == original}
                enactment = self.s.enactment(original)
                for rid in self.s.records:
                    record = self.s.record(rid)
                    target = record.get("target") or {}
                    if in_enactment_frame(self.s, record.get("frame"), original) \
                            or (record["kind"] == "TASK_RESULT"
                                and in_enactment_frame(self.s, {"transformation": target.get("transformation")}, original)) \
                            or (enactment is not None and target.get("task") == enactment):
                        names.add(rid)
            out[n] = frozenset(names)
        return out

    def pem_attentions(self) -> frozenset[str]:
        """The ``pem.unavailable`` attentions a ``HUMAN_DECISION`` may answer here (gate-lift R30): each derived now,
        or one an earlier admitted decision answered, so a later answer can count (latest counts)."""

        derived = {o.id for o in self.obligations}
        return frozenset(a.id for _, a, answer in self.unavailable if a.id in derived or answer is not None)

    @cached_property
    def memory_waits(self) -> dict[str, str]:
        """Obligation -> why it waits on memory (Manual §16.11 (g)(2), §10.3; S-10 item 9's waiting rule): its last
        result stated an unaccepted route-2 uncertainty; it waits on the human while unanswered, and after ``REJECT``
        on a readable reader; after ``ACCEPT``, or once the reader is ``READABLE`` now, it is ready again."""

        facts = self.s.pem.facts
        if facts is None or facts.readable:
            return {}
        out = {}
        for obligation, a, answer in self.unavailable:
            cause = a.params["cause"]
            if answer is None:
                out[obligation] = f"memory unavailable ({cause}): waits on the human's decision on {a.id}"
            elif answer == "REJECT":
                out[obligation] = f"memory unavailable ({cause}): the human rejected the uncertainty ({a.id}); waits " \
                                  "for a READABLE PEM reader"
        return out

    def _reissue_obligations(self) -> list[Obligation]:
        """``REISSUE(envelope)`` for the Dispatcher (R0; catalogue §8.3 step 3, §10.2): an admission refused a
        never-lost record under a retired key's envelope its retirement did not list, keeping the record's bytes by
        content identity. Open until a record whose provenance cites each such refusal (``reissue_of``) is
        admitted, the Dispatcher resubmitting it under the re-issued task's envelope."""

        h = self.s.h
        pending: dict[str, set[str]] = {}
        for entry in h.chain.entries[1: self.s.n + 1]:
            admission = entry.entry.get("admission") or {}
            for refusal in admission.get("refused", []):
                rid = refusal.get("record_id")
                if "AUTH_ENVELOPE" not in refusal.get("reasons", []) or rid not in entry.objects:
                    continue
                try:
                    body = json.loads(entry.objects[rid])
                except ValueError:
                    continue
                envelope = (body.get("binding") or {}).get("envelope") if isinstance(body, dict) else None
                if isinstance(envelope, str) and not self._resubmitted(rid, body):
                    pending.setdefault(envelope, set()).add(rid)
        return [make("REISSUE", {"envelope": envelope}, {"records": sorted(records)}, holder=DISPATCHER)
                for envelope, records in sorted(pending.items())]

    def _intake_obligations(self) -> list[Obligation]:
        """``INTAKE``'s two steps per intake object (catalogue §10; the register's S-3 row, SD-116; Phase G plan GR17;
        gate-lift plan R144, R146), from S3's ``Consequences.intake``, in the admitted state only: a frame derives none
        (SD-70). Both share kind and target and differ by ``params``. The investigator step keeps today's identity: its
        target is the object as JSON (a delta's in the shape a ``delta`` record target has; a foreign change's as
        ``{"change": absorption}``, which no record target matches), no ``params`` (R144: a representation choice), held
        by the investigator. The disposition step, ``params {step: dispose}``, held by the human, is derived once a
        classification bearing on the object, admitted at or after its position, stands (R146). Both vanish when the
        object stops existing (a delta adopted or realigned). Their discharge and readiness are their own branch
        (``intake_discharged``, R145), not a judgment obligation's."""

        if self.s.frame is not None:
            return []
        if "_intake" in self.__dict__:  # base_obligations and binding_index both ask
            return list(self.__dict__["_intake"])
        from .s3 import Consequences

        out = []
        for o in Consequences(self.d).intake:
            target = ({"absorption": o.about[1], "key": list(o.about[2:])} if o.about[0] == "delta"
                      else {o.about[0]: o.about[1]})
            out.append(make("INTAKE", target, holder=INVESTIGATOR, detail=o.detail))
            if self.intake_classifications(target):
                out.append(make("INTAKE", target, DISPOSE, holder=HUMAN, detail=f"dispose: {o.detail}"))
        self.__dict__["_intake"] = tuple(out)
        return out

    def intake_position(self, target: dict[str, Any]) -> int | None:
        """The intake object's position: its foreign change's absorption, or the absorption that began its delta's run;
        None for a delta whose run no absorption began (F-e) or an object no longer present."""

        if "change" in target:
            return next((c.position for c in self.s.foreign_changes if c.absorption == target["change"]), None)
        if "offer" in target:
            from .offers import admitted_offer_position

            return admitted_offer_position(self.d, target["offer"])
        return self.items.entry_positions.get(target.get("absorption")) if target.get("absorption") else None

    def intake_classifications(self, target: dict[str, Any]) -> list[str]:
        """R145: the classifications that move the object: bearing on it (GR19's ``queries.bears``), admitted at or
        after its position (the round's narrowing), standing (``Judgments.stands``: a classification has no independence
        requirement)."""

        from .queries import bears

        s = self.s
        position = self.intake_position(target)
        if position is None:
            return []
        return [r for r in s.of_kind("INTAKE_CLASSIFICATION")
                if bears(s, target, s.record(r)["target"]) and s.position_of(r) >= position and self.d.j.stands(r)]

    def intake_dispositions(self, target: dict[str, Any]) -> list[str]:
        """R146: the standing dispositions of the object. An adverse ``INTAKE_DISPOSITION`` stands by existence
        (``stands_adverse``); an ``ABSORB`` as a judgment stands (``stands``; S-2, §5.10 (d)). For a delta, its own
        target; for a foreign change ``{change: a}``, S-2's record target ``{absorption: a}`` (gate-lift plan R165),
        the obligation keeping its own target and id (R144)."""

        if "change" in target:
            target = {"absorption": target["change"]}  # R165: the intake target to its records' target
        if "offer" in target:
            from .offers import offer_dispositions

            return list(offer_dispositions(self.d, target["offer"]))
        s, j = self.s, self.d.j
        return [r for r in s.of_kind("INTAKE_DISPOSITION") if s.record(r)["target"] == target
                and (j.stands(r) if s.record(r)["outcome"] == "ABSORB" else j.stands_adverse(r))]

    def intake_discharged(self, o: Obligation) -> bool:
        """``INTAKE``'s own discharge branch (R145, R146): the disposition step when a disposition of the object stands;
        the investigator step also when a classification moves it. Re-derived at each head: when neither stands any
        longer, the step is open again. A result alone never discharges: the investigator's ``TASK_RESULT`` closes the
        task, not the step."""

        if self.intake_dispositions(o.target):
            return True
        return o.params.get("step") != "dispose" and bool(self.intake_classifications(o.target))

    def intake_iterations(self, o: Obligation) -> int:
        """R145: the investigator step's iterations, its admitted ``TASK_RESULT``s bound to it since the object's
        position, as §10.3 counts an item's."""

        position = self.intake_position(o.target)
        if position is None:
            return 0
        return sum(1 for r in self.s.of_kind("TASK_RESULT")
                   if (self.s.record(r).get("binding") or {}).get("obligation") == o.id
                   and self.s.position_of(r) >= position)

    def _intake_waits(self, o: Obligation) -> list[str]:
        """An undischarged ``INTAKE`` step's waits (R145, R147, R148): F-e's investigator step (no absorption began its
        delta's run) and an investigator step whose budget is spent. Under ``/1`` and ``/2`` each waits on L8m and
        derives no attention (R147, R145: interim deviations); on ``ssds-rules/3`` each names the attention L8m
        derives, and still waits (R188). Otherwise ``READY``, on every ledger: derivation does not
        know a ledger is real (R148). A disposition step, a delta's or a foreign change's, is ready at once: R146's
        foreign wait is lifted by S-2 (gate-lift plan R165); a human-held brief, never a task."""

        from .attention import BUDGET, FE, Attentions, active

        reason = self.intake_condition(o)
        if reason is None:
            return []
        if active(self.s):  # R188: the attention L8m derives, named; the step stays WAITING
            owner = Attentions.of(self)
            kind = FE if reason == "F-e" else BUDGET
            attention = owner._condition(kind, {"intake": o.id}, {"reason": reason}, plan=None, detail="").id
            if reason == "F-e":
                return [FE_WAIT_ATTENTION.format(attention=attention)]
            return [BUDGET_WAIT_ATTENTION.format(n=self.intake_iterations(o), attention=attention)]
        if reason == "F-e":
            return [FE_WAIT]
        return [BUDGET_WAIT.format(n=self.intake_iterations(o))]

    def intake_condition(self, o: Obligation) -> str | None:
        """An undischarged investigator step's condition (R145, R147): ``"F-e"`` when no absorption began its delta's
        run, ``"budget"`` when R145's count reaches the budget in force, else None. The one predicate the waits and
        L8m's condition attentions read (R183)."""

        if o.params.get("step") == "dispose":
            return None
        if "change" not in o.target and "offer" not in o.target and not o.target.get("absorption"):
            return "F-e"
        if self.intake_iterations(o) >= self.s.policy.flow("budget"):
            return "budget"
        return None

    def _evidence_obligations(self) -> list[Obligation]:
        """``REALIZE``, ``ASSESS``, ``RERUN`` and ``READING`` (§10.2, §6.8-§6.9; reading F95): the admitted state's,
        and each pending candidate's frame's (SD-70 lifted for those frames at L5, SD-167; gate-lift plan §4.7, R57,
        R58). A frame's own ``Workflow`` derives none: its routes are the head's, addressed to it."""

        if self.s.frame is not None:
            return []
        return self._evidence_routes(None, None, self.s.h.head(self.s.n), ()) + list(self._frame_evidence_cached())

    def _frame_evidence_cached(self) -> tuple[Obligation, ...]:
        if "_frame_evidence_routes" not in self.__dict__:
            self.__dict__["_frame_evidence_routes"] = tuple(self._frame_evidence())
        return self.__dict__["_frame_evidence_routes"]

    def _frame_evidence(self) -> list[Obligation]:
        """Each pending candidate's frame evidence routes, addressed by ``frame: id(Y)`` (R57): its subjects' required
        evidence read in the frame, and its current contract's (R58), run on the frame's commit (R59)."""

        from .frames import frame_destination, transformation_of

        out: list[Obligation] = []
        seen: set[str] = set()
        for item in [*self.items.all, *(p for i in self.items.all for p in i.parts)]:
            pending = item.pending
            if pending is None or pending.transformation in seen:
                continue
            seen.add(pending.transformation)
            x = transformation_of(self.s, pending.transformation)
            destination = frame_destination(self.s.h, self.s.n, x) if x is not None else None
            framed = self._frame_support(pending.transformation) if destination is not None else None
            if framed is None:
                continue
            specs = self._contract_evidence_specs(item.current_result(pending))
            out += Workflow(framed)._evidence_routes(destination[0], pending.transformation, destination[1], specs)
        return out

    def _contract_tokens(self, specs: tuple[str, ...]) -> set[str]:
        s = self.s
        return {s.evidence.token(claim, spec) for spec in specs for claim in s.evidence.claims_of(spec)}

    def evidence_population(self, specs: tuple[str, ...] = ()) -> set[str]:
        """The evidence obligations whose ``REALIZE`` this state derives (R58): every subject's required evidence,
        plus, in a frame, the candidate contract's ``specs`` by their claims. ``ASSESS`` also keeps
        ``required_somewhere``'s historical latch and ``RERUN``/``READING`` range over eligible failures, so this is
        the population that derives a rerun, which step 8 asks of a fall (R65 item 4; L5's re-checks M3 and of
        revision 77)."""

        s = self.s
        structure = s.view.structure
        required = {e for u, unit in structure.units.items() if unit.subject for e in s.evidence.required(u)}
        return required | self._contract_tokens(specs)

    def frame_evidence_population(self, transformation: str) -> frozenset[str] | None:
        """``evidence_population`` of pending candidate ``transformation``'s frame, with its current contract's
        specifications (R58), as ``_frame_evidence`` derives it; None when it is not a pending candidate here."""

        cache = self.__dict__.setdefault("_frame_populations", {})
        if transformation not in cache:
            found = None
            for item in [*self.items.all, *(p for i in self.items.all for p in i.parts)]:
                pending = item.pending
                if pending is None or pending.transformation != transformation:
                    continue
                framed = self._frame_support(transformation)
                if framed is not None:
                    specs = self._contract_evidence_specs(item.current_result(pending))
                    found = frozenset(Workflow(framed).evidence_population(specs))
                break
            cache[transformation] = found
        return cache[transformation]

    def _contract_evidence_specs(self, result: str) -> tuple[str, ...]:
        """The specifications a candidate's current contract requires (R58; §13.3): its `EvidenceVerifier`s,
        `OBLIGATION.required_evidence` checks and `expectations.evidence`."""

        from ssds.content import Check, EvidenceVerifier

        contract = self.conformance(result).contract[0]
        if contract is None:
            return ()
        out: set[str] = {e for e in contract.evidence if e != "REVIEW"}
        for ob in contract.obligations:
            for verifier in (ob.verifier, *ob.secondary):
                if isinstance(verifier, EvidenceVerifier):
                    out.add(verifier.spec)
                elif isinstance(verifier, Check) and verifier.template == "OBLIGATION.required_evidence":
                    spec = dict(verifier.params).get("spec")
                    if isinstance(spec, str):
                        out.add(spec)
        return tuple(sorted(out))

    def _evidence_routes(self, frame: str | None, pending_x: str | None, here: str,
                         specs: tuple[str, ...]) -> list[Obligation]:
        """The evidence routes of this state. In a frame (``frame`` is ``id(Y)``, ``pending_x`` the pending ``id(X)``), each
        target carries ``frame`` (R57), the population adds the contract's evidence ``specs`` by their claims (R58),
        realizations and failures are the frame's own (records of ``X``'s enactment), and ``RERUN(HERE)`` names the
        frame's commit ``here`` (R59)."""

        from ssds.content import SpecDeclaration

        from .frames import in_enactment_frame

        s, a = self.s, self.d.a

        def at(target: dict) -> dict:
            return dict(target, frame=frame) if frame is not None else target

        def own(rid: str) -> bool:  # admitted: every record (unchanged); in a frame: X's enactment's records only
            return frame is None or in_enactment_frame(s, s.record(rid)["frame"], pending_x)

        structure = s.view.structure
        subjects = [u for u, unit in structure.units.items() if unit.subject]
        out: list[Obligation] = []
        contract_tokens = self._contract_tokens(specs)
        frame_required = self.evidence_population(specs)
        required = sorted(frame_required)
        realizations = [r for r in s.of_kind("REALIZATION") if s.record(r)["outcome"] == "COMPLETE"]
        for e in required:  # REALIZE(e): no current, complete, admissible realization of the current revisions
            claim, spec = s.evidence.readable(e) or (None, None)
            if claim is None or s.specs.defective(spec):
                continue  # a defective specification derives none (F84)
            current = {(spec, s.cur(spec)), (claim, s.cur(claim))}

            def serves(r: str) -> bool:
                record = s.record(r)
                target = record["target"]
                revisions = {(target["spec"]["unit"], target["spec"]["rev"])} | {
                    (c["unit"], c["rev"]) for c in target.get("claim") or []}
                if frame is not None and e in contract_tokens and not own(r):
                    return False  # R74: the contract's evidence is the exact candidate's (§14.3, R67), a frame's own run
                return current <= revisions and a.realization_ok(r, e) and self.d.current(r) > F \
                    and not a.unavailable_needed(r)

            if not any(serves(r) for r in realizations):
                out.append(make("REALIZE", at({"obligation": e}),
                                {"spec": {"unit": spec, "rev": s.cur(spec)}, "claim": [{"unit": claim, "rev": s.cur(claim)}]},
                                holder=DISPATCHER))
        for r in realizations:  # ASSESS(realization, e): admitted, complete, admissible, no acting assessment for e
            if not own(r):
                continue
            record = s.record(r)
            spec = record["target"]["spec"]["unit"]
            for claim in sorted({c["unit"] for c in record["target"].get("claim") or [] if isinstance(c, dict)}):
                e = s.evidence.token(claim, spec)
                if not (e in frame_required or s.evidence.required_somewhere(e)) \
                        or not a.realization_ok(r, e, adverse=True):  # the admitted latch kept in a frame (R58)
                    continue
                if any(s.acts(x) and s.record(x)["target"].get("realization") == r
                       and s.record(x)["target"].get("obligation") == e for x in s.of_kind("EVIDENCE_ASSESSMENT")):
                    continue
                out.append(make("ASSESS", at({"realization": r}), {"obligation": e}, holder=REVIEWER))
        for e, records in sorted(a.by_obligation.items()):  # RERUN and READING for a counting, unstale failure
            for x in records:
                if not own(x):
                    continue
                if not (a.failing(x) and a.admissible(x, e) and a.starts(x)) \
                        or not any(a.about(x, subject) for subject in subjects) \
                        or a.stale(x, self.d.base, self._value) \
                        or a.disposition(x, self._value, self.d.base, self.d.j.nonind) != F:
                    continue
                found = a.explain(x, self.d.base, self._value)
                real = a.real(x)
                if real is None or found["differed"]:
                    continue  # (2) failed: nondeterministic in fact, the owner's (§6.9)
                if a.unpinnable(real):
                    continue  # no run is ext-equal to an unpinnable one: none could serve (1) or (3) (§6.3, §6.9; F111)
                for on, tree, lacking in (("FAILING", a.basis(real).get("tree"), not found["reproduced"]),
                                          ("HERE", here, not found["observed_here"])):
                    if lacking and self._bounded(real, on) and not self._rerun_done(x, real, tree):
                        out.append(make("RERUN", at({"record": x, "on": on}), {"tree": tree}, holder=DISPATCHER))
                declared = a.declaration(real)
                unit = s.record(x)["fields"]["reading"]["unit"]
                rev = s.cur(unit) if unit in structure.units else None
                # another run here that no standing reading covers under G's reading: the failing one is read
                # (§6.9; reading F110)
                uncovered = [o for o in found["observed_here"] if o != real and not a.covered(o, x, unit, rev)]
                if isinstance(declared, SpecDeclaration) and declared.oracle == "ASSESSOR_READ" and uncovered:
                    o = uncovered[0]  # one observation names the obligation; any other run here would serve (N2)
                    if not any(s.acts(y) and s.record(y)["target"].get("realization") == o and a.failing(y)
                               for y in s.of_kind("EVIDENCE_ASSESSMENT")):
                        cls = "R3" if a.needs_r3(x) else "R2"  # §6.8's class, the one predicate (F108)
                        out.append(make("READING", at({"record": x}), {"observation": o, "class": cls}, holder=REVIEWER))
        return out

    def _bounded(self, real: str, on: str) -> bool:
        """A completeness judgment bounds the configuration's execution closure where the rerun would run (§6.9;
        plan check note 3; review of affd87fa, N3): on the failing tree, ``bound(o, tree(o))``, the judgments the
        realization recorded checked there by the one owner (re-check of 2136fb90, note 1); here, a current one."""

        a = self.d.a
        basis = a.basis(real)
        bounded = basis.get("bounded_by")
        if on == "FAILING":
            return a.bound(real, a.tree_of(real), self.d.base, self._value)
        if isinstance(bounded, list) and bounded and all(c in self.s.records and self.d.current(c) > F for c in bounded):
            return True
        units = {u.get("unit") for u in basis.get("units", []) if isinstance(u, dict)}
        return bool(units) and any(  # any current completeness judgment of the closure, a fresh one included
            self.s.acts(c) and self.s.record(c)["outcome"] == "COMPLETE" and self.d.current(c) > F
            and "EXEC" in (self.s.record(c)["target"].get("classes") or [])
            and units <= set(self.s.record(c)["target"].get("scope") or []) for c in self.s.of_kind("COMPLETENESS"))

    def _rerun_done(self, failing: str, real: str, tree: str) -> bool:
        """A complete admitted observation of ``conf(a⁻)`` on ``tree`` with ``ext``-equal pins and attributes
        exists: the rerun ran, whether or not it serves, so it never loops; an INCOMPLETE run does not end it (F95)."""

        a = self.d.a
        return any(o != real and self.s.record(o)["outcome"] == "COMPLETE" and a.basis(o).get("tree") == tree
                   and a.ext(o, real) for o in a.observations(failing))

    def _resubmitted(self, rid: str, body: dict[str, Any]) -> bool:
        """An admitted record is the refused one resubmitted: the same record apart from its binding, by the same
        actor, with the same lineage class (catalogue §8.3 step 3: "keeping its original actor and lineage class";
        review 8d274c4 B2), its provenance the retained one with the refusal cited (``reissue_of``; review of 26907956,
        B2). A citation alone discharges nothing."""

        def content(record: dict[str, Any]) -> dict[str, Any]:
            return {k: v for k, v in record.items() if k not in ("id", "binding", "provenance")}

        lineage = (body.get("binding") or {}).get("lineage_class")
        kept = body.get("provenance") if isinstance(body.get("provenance"), dict) else {}
        return any(self.s.record(r).get("provenance") == {**kept, "reissue_of": rid}  # review of 26907956, B2
                   and content(self.s.record(r)) == content(body)
                   and (self.s.record(r).get("binding") or {}).get("lineage_class") == lineage
                   for r in self.s.records)

    @cached_property
    def base_obligations(self) -> tuple[Obligation, ...]:
        found: list[Obligation] = []
        found += self._plan_obligations()
        found += self._subject_obligations()
        found += self._challenge_obligations()
        found += self._disagreement_obligations()
        found += self._spec_and_invariant_obligations()
        found += self._review_obligations()
        found += self._reissue_obligations()
        found += self._evidence_obligations()
        found += self._intake_obligations()
        found += self._external_obligations()
        found += self.coverage_requests.obligations
        for item in self.items.all:
            found.append(item.obligation)
            found.extend(item.route.decisions)
            for part in item.parts:
                found.append(part.obligation)
                found.extend(part.route.decisions)
            if (item.route.route == "item-level-review" or item.carried_review_owed) and not item.waived \
                    and item.item_level_target is not None:
                found.append(make("REVIEW", item.item_level_target, holder=REVIEWER, plan=item.plan))
        found += self.items.orphan_decisions
        found += self._revalidations(found)
        found += self._item_level_routes(found)
        found += self._result_revalidations()
        found += self._review_revalidations()
        unique = {o.id: o for o in found}
        return tuple(sorted(unique.values()))

    def of_kind(self, *kinds: str) -> list[Obligation]:
        return [o for o in self.obligations if o.kind in kinds]

    def _external_obligations(self) -> list[Obligation]:
        """R174: advisory Dispatcher work, never an agent task or a consumer block."""

        from .queries import external

        out = []
        for subject in sorted(self.s.view.structure.units):
            facts = external(self, subject)
            if facts is not None and facts["triggers"]:
                out.append(make("RECONSULT", facts["target"], holder=DISPATCHER,
                                detail="advisory consultation: " + ", ".join(facts["triggers"])))
        return out

    def _plan_obligations(self) -> list[Obligation]:
        """``PLAN_ACCEPT`` for a plan with uncovered items and ``CONTRACT`` for a covered item lacking a lint-clean
        contract (catalogue §10.2). ``PLAN_ACCEPT`` no longer waits on lint (gate-lift plan R122: Phase E step 3c's
        D4 choice, which no catalogue text requires): its brief carries the plan's lint findings, and an adverse answer
        or an acceptance then restores a failing plan (§11.3, §10.2)."""

        out = []
        for subject, plan in self.s.plans.plans.items():
            items = sorted(plan.items)
            uncovered = [u for u in items if self.covered(u) is None]
            if uncovered and plan.objective is not None:
                out.append(make("PLAN_ACCEPT", self.plan_target(subject), holder=REVIEWER, plan=subject,
                                detail=f"uncovered items: {', '.join(uncovered)}"))
            for unit in items:
                if self.covered(unit) is None:
                    continue
                part = plan.items[unit]
                lacking = not isinstance(part.parsed, Item) or part.parsed.contract is None or self.s.plans.item_lint(unit)
                if lacking:
                    out.append(make("CONTRACT", {"item": unit, "rev": self.s.cur(unit)}, holder=PRINCIPAL, plan=subject))
        return out

    def rejection_coordinations(self, o: Obligation | None = None) -> list[Obligation]:
        """The adverse plan-acceptance coordinations derived here (SD-183; gate-lift plan R135:
        ``Reports.rejection_coordinations``): those for ``PLAN_ACCEPT`` ``o``, or every one when ``o`` is None."""

        from .reports import Reports

        found = Reports(self).rejection_coordinations()
        if o is None:
            return [c for cs in found.values() for c in cs]
        return found.get(o.id, [])

    def plan_target(self, subject: str) -> dict[str, Any] | None:
        """The whole target a plan acceptance of ``subject`` names here: its Objective and every item at its current
        revision (§11.2; C6), ``PLAN_ACCEPT``'s target; None when the plan has no single Objective part."""

        plan = self.s.plans.plans.get(subject)
        if plan is None or plan.objective is None:
            return None
        return {"plan": subject, "objective": {"unit": plan.objective, "rev": self.s.cur(plan.objective)},
                "items": [{"unit": u, "rev": self.s.cur(u)} for u in sorted(plan.items)]}

    def _owner_unanswerable(self, o: Obligation) -> str | None:
        """Why the owner's ``ADJUDICATE_DISAGREEMENT`` for a vetoed plan acceptance waits, or None (gate-lift plan R131;
        same-family re-check B1): §5.10 (b)'s row, "while no answer of the owner is admissible the obligation is shown
        waiting, not dispatched". As built the owner's answers are relief on the vetoed acceptance's exact target,
        which Admission admits only while that target is its plan's whole target at the head (C6), and supersession
        of the rejection, which is unbuilt (``CONDITIONAL_SUPERSESSION``); an upheld challenge of the rejection still
        ends it."""

        from .judgment import plan_judged

        x, z = o.target["record"], o.params["vetoes"]
        if x not in self.s.records or z not in self.s.records or self.s.record(x)["kind"] != "PLAN_ACCEPTANCE":
            return None
        units = (self.s.record(z).get("target") or {}).get("units") or [None]
        current = self.plan_target(units[0]) if len(units) == 1 else None
        if current is not None and plan_judged(self.s.record(z)["fields"]) == plan_judged(current):
            return None
        return (f"no answer of the owner is admissible: relieving {z} needs its exact target at the head (C6), which "
                f"it has left, and a plan acceptance's supersession is unbuilt (CONDITIONAL_SUPERSESSION); an upheld "
                f"challenge of the rejection {x} ends it")

    def _subject_obligations(self) -> list[Obligation]:
        out = []
        for subject in self._subjects():
            if not self._native(subject):
                # LEGACY(p) and UNGOVERNED subjects owe no SSDS acceptance (§19.2). A19 effect 2 (catalogue §10.4): the
                # gates an applicable item requires on a LEGACY subject are derived as on a NATIVE one, with no
                # acceptance, revision run or revision review (catalogue §10.2).
                out += [self.gate(subject, gate) for gate in self._legacy_item_gates(subject)
                        if self.d.gterm(subject, gate, self._value) == F]
                continue
            if self.s.view.structure.kind(subject) in NO_ACCEPT_KINDS:
                if self._plan_cutover_frame(subject):
                    out += self._plan_cutover_accept(subject)
                continue  # a plan is accepted by PLAN_ACCEPTANCE (§11.2); system units are no work (reading E23)
            triple, params = self._triple(subject), self._run_params(subject)
            domain = self.s.view.structure.domain(subject)
            holder = HUMAN if domain in ("D1", "D2") else REVIEWER
            accept = make("ACCEPT", triple, params, holder=holder)
            # "Without a valid acceptance": discharged, or provisionally inside a declared scope (§10.4, §10.5).
            accepted = self.discharge(accept) in (DISCHARGED, DISCHARGED_PROVISIONAL)
            needs_gate = []
            for gate in self.gate_names(subject):
                if self.d.gterm(subject, gate, self._value) == F:
                    needs_gate.append(gate)
                    out.append(self.gate(subject, gate))
            if not accepted:
                out.append(accept)
            if (not accepted or needs_gate) and self._revised_kind(subject) and not self.counting(subject):
                out.append(make(REVISING_REVIEW, {"subject": subject, "rev": triple["rev"]}, params, holder=REVIEWER))
        return out

    def gate(self, subject: str, gate: str) -> Obligation:
        return make("GATE", {"gate": gate, "subject": self._triple(subject)}, self._run_params(subject), holder=HUMAN)

    @cached_property
    def _item_gates(self) -> dict[str, set[str]]:
        """/4 item requirements on retained output subjects and this frame's actual item work (§10.4, §11.5).

        Read accepted, lint-clean items, not arbitrary plan text or another candidate's write scope. The frame's
        effect-keyed write set includes mode-only cutovers, just as the integrated item predicate does.
        """
        out: dict[str, set[str]] = {}
        if self.s.h.ruleset(self.s.n)["system"] != CUTOVER_RULESET or self.s.h.schema(self.s.n) != 2:
            return out
        frame, structure = self.s.frame, self.s.view.structure
        for item in self.items.all:
            if not self.issuable(item.unit):
                continue
            subjects = set(item.retained_subjects)
            if frame is not None and any(
                    self.s.record(r)["target"].get("task") == frame.enactment
                    and (self.s.record(r).get("binding") or {}).get("obligation") in item._work_obligations
                    for r in self.s.of_kind("TASK_RESULT")):
                subjects.update(structure.subj(u) for u in frame.write_set if u in structure.units)
            for subject in subjects:
                if subject is not None:
                    out.setdefault(subject, set()).update(item.item.gates)
        return out

    def gate_names(self, subject: str) -> tuple[str, ...]:
        """Policy gates plus applicable /4 item gates, on a NATIVE subject and (A19 effect 2) a LEGACY one: the gates
        the inspector reads. Which of them a decision can answer is :meth:`decidable_gates`."""
        policy = self.s.policy.get(self.s.view.structure.domain(subject), "gates")
        extra = self._item_gates.get(subject, ()) if self.s.mode(subject) in ("NATIVE", "LEGACY") else ()
        return tuple(sorted(set(policy) | set(extra)))

    def _legacy_item_gates(self, subject: str) -> tuple[str, ...]:
        """A19 effect 2 (catalogue §10.4, SD-297): on a LEGACY subject of a kind that can be accepted, the gates an
        applicable item requires (``_item_gates``: activated schema-2 ``ssds-rules/4`` only, so empty elsewhere).
        Policy gates on a LEGACY subject outside every item's work stay underivable; these gates are read by the
        item's gate term only, never by the subject's validity (A19 effect 1)."""

        if self.s.mode(subject) != "LEGACY" or self.s.view.structure.kind(subject) in NO_ACCEPT_KINDS:
            return ()
        return tuple(sorted(self._item_gates.get(subject, ())))

    def decidable_gates(self, subject: str) -> tuple[str, ...]:
        """The gates whose exact triple a ``GATE`` obligation and a decision may name: every gate of a NATIVE subject
        a plan or system unit is not, and an applicable item's gates on a LEGACY one (A19 effect 2)."""

        if self._native(subject) and self.s.view.structure.kind(subject) not in NO_ACCEPT_KINDS:
            return self.gate_names(subject)
        return self._legacy_item_gates(subject)

    def required_gate(self, target: Any) -> Obligation | None:
        """The gate a decision on ``target`` is about: policy or an applicable item requires its exact triple. It is
        read whether or not the gate is owed now, since a further decision may answer an answered gate (§10.3)."""

        for subject in self._subjects():
            for gate in self.decidable_gates(subject):
                found = self.gate(subject, gate)
                if found.target == target:
                    return found
        return None

    def _plan_cutover_frame(self, subject: str) -> bool:
        """SD-273 (C77 option B; Stage S batch 14 S-40): ``subject`` is a ``PLAN`` subject whose own subject-cutover
        record acts in this state's frame (``frame.cutovers``: admitted, of the frame's unintegrated enactment, on
        ``ssds-rules/4`` only). Only there does a plan owe an ``ACCEPT``: a native plan still owes none."""

        frame = self.s.frame
        return frame is not None and self.s.view.structure.kind(subject) == "PLAN" and subject in frame.cutovers

    def _plan_cutover_accept(self, subject: str) -> list[Obligation]:
        """The plan's ``ACCEPT`` in its own cutover frame (§19.5 condition 3, catalogue §19.5 "derived there like any
        frame obligation"). It is answered only by an actor ``[domains.plan] acceptors`` names (``Support.qualified``;
        an absent list names no one, so it stays open and the cutover waits). Holder: batch 14 S-40's proposed
        default, ``HUMAN`` unless the list names a non-human class, else ``REVIEWER``; SD-273 names no holder class,
        and the default is pending G2 revision 13's checks. No gate or revision review is derived: a plan owes no
        subject gate."""

        accept = make("ACCEPT", self._triple(subject), {}, holder=self._plan_acceptor_holder())
        return [] if self.discharge(accept) in (DISCHARGED, DISCHARGED_PROVISIONAL) else [accept]

    def _plan_acceptor_holder(self) -> str:
        acceptors = self.s.policy.get("plan", "acceptors", None) or ()
        agents = any(str(a).startswith("class:") and str(a) != "class:HUMAN" for a in acceptors)
        return REVIEWER if agents else HUMAN

    def _challenge_obligations(self) -> list[Obligation]:
        out = []
        for c in self.s.of_kind("CHALLENGE"):
            if self.s.open(c) and self.s.acts(c):
                serious = bool(self.s.record(c)["fields"].get("serious"))
                out.append(make("ADJUDICATE", {"record": c}, holder=HUMAN if serious else REVIEWER))
        return out

    def _disagreement_obligations(self) -> list[Obligation]:
        from .attention import active

        out = []
        for z in sorted(self.s.records):
            if not self.d.passing(z) or not self.s.acts(z) or self.s.superseded(z):
                continue  # the disagreement ends with the vetoed judgment's supersession (§5.10 (d), §10.3)
            record = self.s.record(z)
            target = record["target"]
            if record["kind"] == "INTAKE_DISPOSITION" and "offer" in target:
                if self.s.frame is None and not active(self.s):  # on /3 the attention owner's layer (R183)
                    for offer, adverse, vetoes in self._offer_triples(z):
                        out.append(make("HUMAN_ATTENTION", {"offer": offer, "adverse": adverse, "vetoes": vetoes},
                                        holder=HUMAN, detail="unowned offer disposition disagreement"))
                continue
            for x in self._vetoes_of(z):
                out.append(make("ADJUDICATE_DISAGREEMENT", {"record": x}, {"vetoes": z}, holder=REVIEWER))
        for obligation, records in sorted(self.d.a.by_obligation.items()):
            for a in records:
                if not (self.d.a.failing(a) and self.d.a.starts(a) and self.d.a.admissible(a, obligation)) \
                        or self.d.a.stale(a, self.d.base, self._value):
                    continue  # an inadmissible assessment enters neither side (§6.2; reading F89)
                if self.d.a.disposition(a, self._value, self.d.base, self.d.j.nonind) == F:
                    out.append(make("ADJUDICATE_DISAGREEMENT", {"record": a}, {"obligation": obligation}, holder=REVIEWER))
        return out

    def _offer_triples(self, z: str) -> list[tuple[str, str, str]]:
        """The unowned offer disagreements a passing offer disposition ``z`` is in (L8l): each adverse disposition
        standing beside it, unrelieved, while ``z`` stands too."""

        target = self.s.record(z)["target"]
        standing = self.intake_dispositions(target)
        if z not in standing:
            return []
        return [(target["offer"], adverse, z) for adverse in standing
                if self.s.record(adverse)["outcome"] != "ABSORB" and not self.d.j.relieved(adverse, z)]

    def offer_triples(self) -> list[tuple[str, str, str]]:
        """Every unowned offer disagreement of the admitted state: the condition L8m's offer attention reads, from the
        standing dispositions and the relief query, never from the attention (R183)."""

        if self.s.frame is not None:
            return []
        out = []
        for z in sorted(self.s.records):
            record = self.s.record(z)
            if record["kind"] != "INTAKE_DISPOSITION" or "offer" not in (record["target"] or {}):
                continue
            if not self.d.passing(z) or not self.s.acts(z) or self.s.superseded(z):
                continue
            out += self._offer_triples(z)
        return out

    def _vetoes_of(self, z: str) -> list[str]:
        j = self.d.j
        return [x for x in j.adverse_by_kind.get(self.s.record(z)["kind"], [])
                if j.stands_adverse(x) and j.same(x, z) and not j.relieved(x, z)]

    def _spec_and_invariant_obligations(self) -> list[Obligation]:
        out = []
        h, structure = self.s.h, self.s.view.structure
        # The latest change derives its obligation; an earlier one stays derived while REFUSED, until a
        # coordination decision answers it (§10.2 "or while REFUSED", SD-37; the decision is step 5's).
        for unit in sorted(u for u in structure.units if structure.kind(u) == "EVIDENCE_SPEC" and structure.subj(u) == u):
            for index, k in enumerate(self._changes(unit)):
                view = h.view(k)
                target = {"subject": unit, "scope_id": view.scope_id(unit), "rev": view.rev(unit)}
                o = make("SPEC_REVIEW", target, {"change": h.chain.entries[k].digest}, holder=REVIEWER)
                if index == 0 or self.discharge(o) == REFUSED:
                    out.append(o)
        for decl in self.s.view.semantic_declarations:
            if decl.get("decl") != "joint_invariant":
                continue
            changes = [k for k in range(self.s.n, 0, -1) if self._touches(set(decl["units"]), k)
                       and k not in self._invariant_exempt]
            for index, k in enumerate(changes):
                o = make("JOINT_INVARIANT", {"invariant": decl["id"], "change": h.chain.entries[k].digest}, holder=REVIEWER)
                if index == 0 or self.discharge(o) == REFUSED:
                    out.append(o)
        return out

    @cached_property
    def _invariant_exempt(self) -> frozenset[int]:
        """Positions whose change derives no ``JOINT_INVARIANT`` (catalogue §10.2's row; gate-lift plan R87): a fenced
        admission, known from the ledger alone; an ``OVERTAKEN`` one (an ``UNKNOWN`` class keeps the derivation); a
        fencing absorption; and the absorption reaching a late ``C_n`` until the human's ``ACCEPT`` counts."""

        from .publication import OVERTAKEN, publication_at
        from .reports import Reports

        published = publication_at(self.s.h, self.s.n)
        out = set(self.s.fences)
        out |= {n for n, cls in published.classes.items() if cls == OVERTAKEN}
        out |= {k for k in range(1, self.s.n + 1) if self.s.fenced_by(k) is not None}
        reports = Reports(self)
        out |= {m for n, m in published.reaching.items() if reports.late_answer(n) != "ACCEPT"}
        return frozenset(out)

    def _touches(self, units: set[str], k: int) -> bool:
        before, after = self.s.h.view(k - 1), self.s.h.view(k)
        return any((u in after.structure.units) != (u in before.structure.units) or
                   (u in after.structure.units and after.rev(u) != before.rev(u)) for u in units)

    def _changes(self, unit: str) -> list[int]:
        """Positions at which ``unit``'s revision changed, latest first."""

        h = self.s.h
        return [k for k in range(self.s.n, 0, -1)
                if unit in h.view(k).structure.units and (unit not in h.view(k - 1).structure.units
                                                           or h.view(k - 1).rev(unit) != h.view(k).rev(unit))]

    # -- item obligations (§10.4) --------------------------------------------------------------------

    @cached_property
    def items(self) -> Any:
        from .items import Items

        return Items(self)

    # -- the principal's candidate (gate-lift plan R118-R125; the integration design I12) -------------------------

    @cached_property
    def contract_candidates(self) -> dict[str, Any]:
        """``CONTRACT`` obligation id -> its candidate reading (``items.ContractCandidate``, R124), for every
        ``CONTRACT`` obligation derived here. One whose obligation is no longer derived has none: end 6."""

        from .items import ContractCandidate

        return {o.id: ContractCandidate(self.items, o) for o in self._plan_obligations() if o.kind == "CONTRACT"}

    def contract_pending(self, transformation: str) -> Any:
        """The ``CONTRACT`` candidate reading whose pending candidate is ``X``, or None (R124, R125)."""

        return next((c for c in self.contract_candidates.values()
                     if c.pending is not None and c.pending.transformation == transformation), None)

    # -- conformance and REVIEW(X) (§11.5, §14) ------------------------------------------------------

    @cached_property
    def _conformance(self) -> dict[str, Any]:
        return {}

    def conformance(self, result: str) -> Any:
        """The conformance of an admitted task result (§14.1)."""

        from .conformance import Conformance

        if result not in self._conformance:
            self._conformance[result] = Conformance(self, result)
        return self._conformance[result]

    def binding_index(self) -> dict[str, Obligation]:
        """Obligation identity -> obligation, for resolving what a result is bound to without deriving
        REVIEW(X) through conformance (step 4 review B2): REVIEW(X) is listed for every unintegrated submission.
        Recurrence decisions join it last, answered ones included; their detection reads item results' conformance
        only, never that of a result bound to a recurrence decision (L2a/L2b review B2)."""

        if "_binding_index" not in self.__dict__:
            if "_binding_base" in self.__dict__:
                # re-entered from recurrence detection below, which reads item results' conformance: an item result
                # is bound to an item obligation (or a part's), which the base index already holds
                return self.__dict__["_binding_base"]
            found: list[Obligation] = []
            found += self._plan_obligations()
            found += self._subject_obligations()
            found += self._challenge_obligations()
            found += self._disagreement_obligations()
            found += self._spec_and_invariant_obligations()
            found += self._intake_obligations()
            found += self.coverage_requests.obligations
            for transformation, task in sorted(self.s.submissions.items()):
                if task not in self.s.integrated and not self._coordinate_bound(transformation):
                    found.append(make("REVIEW", {"transformation": transformation}, holder=REVIEWER))
            for item in self.items.all:
                found.append(item.obligation)
                found.extend(item.route.decisions)
                for part in item.parts:
                    found.append(part.obligation)
                    found.extend(part.route.decisions)
                # record-keyed decisions, answered ones included, as recurrence decisions below: a principal's result
                # bound to one names its contract after its own answer (Astra's re-check V1)
                for holder in (item, *item.parts):
                    found.extend(holder._record_decisions(answered=True, identities=True))
                # the item-level REVIEW of its current integrated result, derived or not, as REVIEW(X) is for every
                # unintegrated submission: step 7's answered refusal reads a bound record's obligation here
                # (Manual §8.3 step 7; the REVIEW(X) family survey, NF-2)
                if item.item_level_target is not None:
                    found.append(make("REVIEW", item.item_level_target, holder=REVIEWER, plan=item.plan))
            found += self.items.orphan_decisions
            from .reports import Reports

            found += Reports(self).identities()  # review 879fa490 N1
            base = {o.id: o for o in found}
            self.__dict__["_binding_base"] = base
            # recurrence decisions, answered ones included: a principal's result bound to one names no contract
            # otherwise (S-10 items 2 and 9, SD-133 (a); L2a/L2b review B2)
            try:
                recurrence = {o.id: o for o in Reports(self).recurrence_identities()}
            finally:
                del self.__dict__["_binding_base"]  # a failed detection leaves no half-built index behind (re-check N1)
            self.__dict__["_binding_index"] = {**base, **recurrence}
        return self.__dict__["_binding_index"]

    def known_obligation_ids(self) -> frozenset[str]:
        """Existing identities in this readable history, including real /4 frame views.

        A source reference can name an earlier pending-frame obligation. Looking
        only at admitted-state indexes would incorrectly reject an identity for
        which this ledger already issued and authenticated a task. Admitted assessments name evidence obligations,
        which the source population lists, so a witness can cite them too.
        """
        if '_known_obligation_ids' not in self.__dict__:
            found = set(self.d.a.by_obligation)
            for k in range(self.s.n + 1):
                there = Workflow.historical(self.s.h, k)
                found.update(there.binding_index())
                for x in there.s.submissions:
                    frame = there.request_workflow(x)
                    if frame is not None:
                        found.update(frame.binding_index())
            self.__dict__['_known_obligation_ids'] = frozenset(found)
        return self.__dict__['_known_obligation_ids']

    def covers_outputs(self, review: str, transformation: str) -> bool:
        """A transformation review covers all of ``W`` (register §4.3, SD-46; Manual §5.10 (b)), including
        retained work; currentness and support for a later integration are separate tests.

        On ``ssds-rules/4``, the system in force where the review is admitted, coverage is read in the state the
        review is admitted in (SD-268 (c); SD-244's wording, to which G2 revision 11 row 3's "in ``X``'s fixed base
        frame" yields): ``W`` read in ``D_p[X]`` at the review's own position ``p``, by content and containment under
        that frame's one structure (``Judgments.same_work_content``, SD-268 (a)), its pieces covered there (I2).
        Admission's minimum (the trial's ``p``) and every discharge consumer (the admitted ``p``) read the same
        position, so no later head, nor a later ruleset adoption, flips a review's coverage. ``ssds-rules/1`` to
        ``/3`` keep the built reading, frozen (7a-R1, SD-229): containment in the fixed base frame that defines ``W``
        of ``id(X)``."""

        from ssds.ledger.read import CUTOVER_RULESET
        from .frames import frame_at, transformation_of

        transformation = self.s.h.rebased(transformation, self.s.n) or transformation
        x = transformation_of(self.s, transformation)
        if x is None:
            return False
        admitted = self.s.position_of(review) if review in self.s.records else self.s.n
        if self.s.h.ruleset(admitted)["system"] == CUTOVER_RULESET:
            return self._covers_where_admitted(review, transformation, x, admitted)
        position = self.d.j._base_position(x)
        if position is None:
            return False
        frame = frame_at(self.s.h, position, x, self.s.enactment(transformation))
        return frame.merged is not None and self._covers_judged_content(review, frame.view)

    def _covers_where_admitted(self, review: str, transformation: str, x: Any, admitted: int) -> bool:
        """``/4``: a content entry on every piece of ``W`` exactly, or ``W`` read in ``D_admitted[X]``, where the
        state there gives ``X``'s work the content ``W`` judged, with every piece of it covered there (I2)."""

        from .frames import frame_at

        if self._covers_judged_content(review, None):
            return True
        if not self.d.j.same_work_content(transformation, admitted):
            return False
        frame = frame_at(self.s.h, admitted, x, self.s.enactment(transformation))
        there = self.d.j._transformation_work(transformation, admitted)[0]
        return frame.merged is not None and self._covers_judged_content(review, frame.view, there)

    def covers_judged_content(self, review: str) -> bool:
        """An integrated-result review covers every piece of ``W`` at its target's fixed state (register §4.3,
        SD-46; Manual §4.2: an actor can add to the mechanical minimum, never remove from it)."""

        position = self.entry_position(self.s.record(review)["target"].get("at"))
        view = self.s.h.view(position) if position is not None else None
        return self._covers_judged_content(review, view)

    def _covers_judged_content(self, review: str | set[tuple[str, str]], view: TreeView | None,
                               judged: frozenset[tuple[str, str]] | None = None) -> bool:
        """The review minimum (I2, SD-244), for a record or its prospective basis entries."""

        if isinstance(review, str):
            record = self.s.record(review)
            entries = {(e["target"].get("unit"), e["target"].get("rev")) for e in record["basis"]
                       if e["mode"] == "content" and isinstance(e.get("target"), dict)}
            judged = self.d.j.judged_content(review) if judged is None else judged
        else:
            entries = review
            assert judged is not None, "prospective entries need an explicit judged set"
        return judged <= entries or all(self._judged_coverage(judged, entries, view).values())

    @staticmethod
    def _judged_coverage(judged: frozenset[tuple[str, str]], entries: set[tuple[str, str]],
                          view: TreeView | None) -> dict[tuple[str, str], set[tuple[str, str]]]:
        """Each piece of W is covered exactly or by an entry on a containing unit at its target-state revision."""

        covered = {piece: {piece} if piece in entries else set() for piece in judged}
        if view is None or not judged:
            return covered
        by_unit = {unit: (unit, rev) for unit, rev in judged}
        for unit, rev in entries:
            if unit in view.structure.units and rev == view.rev(unit):
                for member in view.inside(unit):
                    if member in by_unit:
                        covered[by_unit[member]].add((unit, rev))
        return covered

    def item_review_coverage(self, target: dict[str, Any], *, alternatives: bool = True
                             ) -> dict[tuple[str, str], set[tuple[str, str]]]:
        """A22: EXACT output entries at the target revision that also hold in the evaluated state.

        Routes need only know whether each piece is covered. Briefs enumerate the alternatives.
        """

        position = self.entry_position(target["at"])
        judged = self.d.j._target_work(json.dumps(target, sort_keys=True))[0]
        if position is None or not judged:
            return {}
        view = self.s.h.view(position)
        current_units = self.s.view.structure.units
        direct = {piece for piece in judged if piece[0] in current_units and self.s.cur(piece[0]) == piece[1]}
        if not alternatives and self._covers_judged_content(direct, None, judged):
            return {piece: {piece} for piece in judged}
        entries = set(direct)
        for unit in view.structure.units.keys() & current_units.keys():
            rev = view.rev(unit)
            if self.s.cur(unit) == rev:
                entries.add((unit, rev))
        return self._judged_coverage(judged, entries, view)

    def submitting_result(self, transformation: str) -> str | None:
        """The task result that first submitted ``X`` (§7.1); a rebase ``X'``'s is ``X``'s, mapped back through
        ``h.rebased`` as ``enactment`` and ``makers`` do (gate-lift plan §4.9, R97: every reader of an integration's
        transformation, ``X'`` read back from its entry included)."""

        transformation = self.s.h.rebased(transformation, self.s.n) or transformation
        for rid in self.s.of_kind("TASK_RESULT"):
            target = self.s.record(rid)["target"]
            if target.get("transformation") == transformation and submits(target):
                return rid
        return None

    def _review_obligations(self) -> list[Obligation]:
        """``REVIEW(X)``: a task result whose conformance is CLEAN, while ``X`` is unintegrated (§10.2). For an
        item's candidate (gate-lift plan §4.6, L4d; R47): derived only while ``X`` is the item's pending candidate,
        shown waiting on what the candidate waits on (``readiness``), and kept once a standing adverse answer
        answers it, so a finding is never retired (§10.4)."""

        out = []
        for transformation, task in sorted(self.s.submissions.items()):
            if task in self.s.integrated:
                continue
            result = self.submitting_result(transformation)
            if result is None or self.s.record(result)["outcome"] != "COMPLETE":
                continue
            item = self._item_of_result(result)
            principal = principal_system(self.s.record(result))
            if item is None and principal is not None:
                # R123 (SD-180): no REVIEW(X) for a COORDINATE-bound X, which never integrates by itself; a CONTRACT
                # X's only while it is pending (R124), or kept by a standing adverse answer, as R47 for items
                pending = principal == "CONTRACT" and self.contract_pending(transformation) is not None
                if pending or principal == "CONTRACT" and self._standing_adverse_reviews(transformation):
                    out.append(make("REVIEW", {"transformation": transformation}, holder=REVIEWER))
                continue
            if item is None:
                if self._item_bound(result):
                    # bound to an item obligation no longer derived: X has ended (I1 end 6; check K3), so only a
                    # standing adverse answer keeps REVIEW(X) derived, as REFUSED (R47)
                    if self._standing_adverse_reviews(transformation):
                        out.append(make("REVIEW", {"transformation": transformation}, holder=REVIEWER))
                elif self.conformance(result).clean:
                    out.append(make("REVIEW", {"transformation": transformation}, holder=REVIEWER))
                continue
            pending = item.pending is not None and item.pending.transformation == transformation
            if pending or item.adverse_reviews(transformation):
                out.append(make("REVIEW", {"transformation": transformation}, holder=REVIEWER))
        return out

    def _coordinate_bound(self, transformation: str) -> bool:
        """``X``'s submitting result is bound to a ``COORDINATE`` task (R123): its ``REVIEW(X)`` is never derived."""

        result = self.submitting_result(transformation)
        return result is not None and principal_system(self.s.record(result)) == "COORDINATE"

    def _item_bound(self, result: str) -> bool:
        """Whether a candidate-submitting result was bound to an item (or part) obligation, whether or not that
        obligation is still derived (check K3): the obligation it is bound to is an item obligation in the state it
        was admitted to. ``binding.item`` alone is no signal: a system-bound result carries ``{system, version}``
        there (``authenticate.py``), and a fixture may name an item revision under an obligation no state derives."""

        bound = (self.s.record(result).get("binding") or {}).get("obligation")
        if not isinstance(bound, str):
            return False
        position = self.s.position_of(result)
        there = self if position == self.s.n and self.s.frame is None else Workflow.historical(self.s.h, position)
        return there.items.of(bound) is not None

    def _standing_adverse_reviews(self, transformation: str) -> list[str]:
        from .frames import in_enactment_frame

        return [r for r in self.s.of_kind("REVIEW")
                if self.s.record(r)["target"].get("transformation") == transformation
                and (self.s.acts(r) or in_enactment_frame(self.s, self.s.record(r)["frame"], transformation))
                and self.s.record(r)["outcome"] == "NO_PASS" and self.d.j.stands_adverse(r)]

    def current_result(self, transformation: str) -> str | None:
        """``X``'s current result (R46): its latest admitted re-attestation, else its submitting result. Conformance,
        the contract, a review's brief and memory reading, and L7's integrating checks read it; who produced ``X`` and
        which item it was bound to stay ``submitting_result``'s."""

        from .reattest import current_result

        return current_result(self.s, transformation) or self.submitting_result(transformation)

    def _item_of_result(self, result: str) -> Any:
        """The item (or part) obligation a candidate-submitting result was bound to, if any."""

        bound = (self.s.record(result).get("binding") or {}).get("obligation")
        return self.items.of(bound) if isinstance(bound, str) else None

    def _frame_support(self, transformation: str) -> Any:
        """``D_n[X]``'s Support, one per workflow and transformation (a pure function of the shared frame state;
        L5's same-family re-check note 4: readiness rebuilt it on every call)."""

        from .frames import frame_state
        from .support import Support

        cache = self.__dict__.setdefault("_frame_supports", {})
        if transformation not in cache:
            state = frame_state(self.s.h, self.s.n, transformation, self.s)
            cache[transformation] = Support(state) if state is not None else None
        return cache[transformation]

    def cutover_workflow(self, transformation: str) -> "Workflow | None":
        """The pending /4 cutover's real workflow, for explicit frame consumers (7a-R6).

        This is a view, never an admitted-state obligation or a journal fact.
        Subject mode-only cutovers need their admitted record; a native unit
        destination's structural proposal supplies its frame before approval.
        """

        from ssds.ledger.read import CUTOVER_RULESET
        from .cutover import records

        if self.s.frame is not None or self.s.h.ruleset(self.s.n)["system"] != CUTOVER_RULESET:
            return None
        enactment = self.s.enactment(transformation)
        if enactment is None or enactment in self.s.integrated:
            return None
        framed = self._frame_support(transformation)
        from .unit_cutover import destinations

        if not records(self.s, enactment) and (framed is None or not destinations(framed.s.frame)):
            return None
        return Workflow(framed) if framed is not None else None

    def task_workflow(self, request: Any) -> "Workflow":
        """Resolve a framed task at this prefix, independently of its local journal.

        Only a task's bound records choose its declared frame. Normal Admission
        still checks the envelope's obligation, role, contract and every record;
        a task cannot borrow a record that has not yet been admitted.
        """

        binding = request.get("binding")
        envelope = binding.get("envelope") if isinstance(binding, dict) else None
        if not isinstance(envelope, dict):
            return self
        submitted = request.get("records")
        declarations = {r["frame"]["transformation"] for r in submitted if isinstance(r, dict)
                        and isinstance(r.get("frame"), dict)
                        and isinstance(r["frame"].get("transformation"), str)
                        and isinstance(r.get("binding"), dict)
                        and r["binding"].get("task") == envelope.get("task_id")} if isinstance(submitted, list) else set()
        if len(declarations) != 1:
            return self
        framed = self.request_workflow(next(iter(declarations)), envelope.get('obligation_id'))
        if framed is not None:
            # The trial may already have answered this obligation. Keep its
            # frame for discharge; authorization/legality check current
            # derivation separately; the issue-prefix check below remains.
            # R6: the revising task is issued after the lifecycle, not a guessed
            # obligation issued earlier and relabeled once the record arrives.
            issue = envelope.get("issued_at_position")
            if type(issue) is int and 0 <= issue <= self.s.n:
                there = Workflow.historical(self.s.h, issue)
                request = next((r for r in there.coverage_requests.requests
                                if r.obligation.id == envelope.get('obligation_id')), None)
                original = request.frame['transformation'] if request is not None \
                    and isinstance(request.frame, dict) else next(iter(declarations))
                issued = there.request_workflow(original, envelope.get('obligation_id'))
                if issued is not None and any(o.id == envelope.get("obligation_id") for o in issued.obligations):
                    return framed
        return self

    @cached_property
    def coverage_requests(self):
        from .coverage_requests import CoverageRequests
        return CoverageRequests(self)

    def request_workflow(self, transformation: str, obligation: str | None = None):
        """Explicit frame view: existing cutovers, or an already validated A18 request."""
        requests = [r for r in self.coverage_requests.requests
                    if isinstance(r.frame, dict) and in_enactment_frame(
                        self.s, r.frame, self.s.h.rebased(transformation, self.s.n) or transformation)
                    and (obligation is None or r.obligation.id == obligation)]
        if requests:
            framed = self._frame_support(transformation)
            if framed is not None and any(r.applies(framed.s) for r in requests):
                return Workflow(framed)
        return self.cutover_workflow(transformation)

    def coverage_result(self, o: Obligation) -> str | None:
        for rid in self.s.of_kind('TASK_RESULT'):
            record = self.s.record(rid)
            if (record.get('binding') or {}).get('obligation') == o.id \
                    and self.d.current(rid) > F and self.conformance(rid).clean \
                    and self.coverage_requests.result_reader(o, record)['eligible']:
                return rid
        return None

    def coverage_answer(self, o: Obligation) -> str | None:
        """An eligible conformant admitted reading stays answered if later facts
        withhold its force. Only another deliberate report commissions a reader.
        """
        cache = self.s.h.__dict__.setdefault('_coverage_answers_at_admission', {})
        for rid in self.s.of_kind('TASK_RESULT'):
            record = self.s.record(rid)
            if (record.get('binding') or {}).get('obligation') != o.id or not self.s.acts(rid):
                continue
            key = (rid, o.id)
            if key not in cache:
                there = Workflow.historical(self.s.h, self.s.position_of(rid))
                if isinstance(record['frame'], dict):
                    support = there._frame_support(record['frame']['transformation'])
                    there = Workflow(support) if support is not None else None
                cache[key] = there is not None and there.conformance(rid).clean \
                    and there.coverage_requests.result_reader(o, record)['eligible']
            if cache[key]:
                return rid
        return None

    def _last_change(self, unit: str) -> str | None:
        h = self.s.h
        for k in range(self.s.n, 0, -1):
            before, after = h.view(k - 1), h.view(k)
            if unit not in before.structure.units or before.rev(unit) != after.rev(unit):
                return h.chain.entries[k].digest
        return None

    def _revalidations(self, found: list[Obligation]) -> list[Obligation]:
        """``REVALIDATE(x)``: an acting, unsuperseded, unvetoed judgment no longer current that an obligation's
        term needs, because no other judgment satisfies that term (§10.2); each member of a minimum (``gterm``)."""

        out = []
        for o in found:
            if o.kind not in ("ACCEPT", "GATE", "PLAN_ACCEPT") or self.discharge(o) in (DISCHARGED, DISCHARGED_PROVISIONAL, REFUSED):
                continue
            # A passing, independent judgment that was current when admitted and is no longer (§10.2); an adverse
            # judgment's currency is irrelevant (§5.10 (d)) and a non-independent one supports nothing (§5.10 (f)).
            candidates = [r for r in self._answers(o) if self.d.passing(r) and not self.d.j.nonind(r) and self._was_current(r)]
            if o.kind == "GATE":
                members = candidates
            else:
                members = candidates if not any(self.d.current(r) > F for r in candidates) else []
            for x in members:
                if self.d.current(x) == F and not self.s.superseded(x) and not self.d.j.vetoed(x):
                    holder = HUMAN if self.s.record(x)["actor_class"] == "HUMAN" else REVIEWER
                    out.append(make("REVALIDATE", {"record": x}, {"for": o.id}, holder=holder))
        return out

    def _item_level_routes(self, found: list[Obligation]) -> list[Obligation]:
        """The routes of every partitioned item's item-level ``REVIEW`` in ``found`` (``_item_level_route``)."""

        out = []
        for o in found:
            out += self._item_level_route(o)
        return out

    def _item_level_route(self, o: Obligation) -> list[Obligation]:
        """Revision 11 row 2 (a) (SD-242) and row 2 (b) (A13's ``REREVIEW``, A20's second form) for one item-level
        ``REVIEW`` ``o``, from one chain owner (catalogue §10.2's ``REREVIEW`` row; G2 register S-30, S-45).

        Common conditions: ``o`` is not ``DISCHARGED``, ``DISCHARGED_PROVISIONAL`` or ``REFUSED``; the item resolves;
        on /4 the parent obligation is derived only while the result is reviewable and no part is open (A22).
        Older systems still wait on moved outputs. S-30 invariant (ii): no review on the target that is unsuperseded,
        unvetoed, not ``REVOKED``, not lost and qualifying waits on its open challenge. The chain of the answer is
        walked once: it and every record acting here that names it, or a record so reached, in ``supersedes`` on
        ``o``'s target; its live records are those not superseded here.

        Row 2 (a): ``REVALIDATE`` of each lost passing live record that is independent and unvetoed, held ``HUMAN``
        for a human's record. The live record is the answer or its unsuperseded successor, never the superseded
        answer (catalogue §10.2 ends that ``REVALIDATE`` immediately). Open challenges alone remain waits; vetoes
        retain route 4.

        Row 2 (b), only when row 2 (a) derived nothing for ``o`` (S-45's precedence; SD-301), on ``ssds-rules/4`` (at
        any schema; SD-300: ``/1`` to ``/3`` keep their frozen derivation) and while the item has no standing adverse
        item-level review (``ItemObligation._objections``): ``REREVIEW(target, lost)``, held ``REVIEWER`` with the
        item's plan. First form: the answer is a ``REVIEW`` ``NO_PASS`` that is ``REVOKED``, and ``lost`` is the
        answer, superseded or not. Second form (A20, SD-299): the answer is a ``REVIEW`` ``PASS`` that is superseded,
        and one ``lost`` for each live successor that is a ``REVIEW`` ``NO_PASS`` that is ``REVOKED``. No judgment
        answers it (it has no answer kind); a qualifying review bound to it discharges ``o`` (§10.4). It is state,
        never a latch: it ends with any condition above."""

        if o.kind != "REVIEW" or o.target.get("integrated") != "ITEM" \
                or self.discharge(o) in (DISCHARGED, DISCHARGED_PROVISIONAL, REFUSED):
            return []
        item = self.item_of_target(o.target)
        if item is None:
            return []
        if self.s.h.ruleset(self.s.n)["system"] != CUTOVER_RULESET and any(
                self.s.cur(u) != rev for part in item.parts for u, rev in part.outputs.items()):
            return []  # historical §13.7 wait
        answer = self.answer(o)
        if answer is None:
            return []
        # S-30 invariant (ii), both rows: as for pending candidates, an
        # otherwise qualifying sibling waits on its open challenge. It must
        # not be bypassed by revalidating or re-reviewing. A second defect
        # (basis/context loss), revocation, supersession or veto cannot wait.
        if any(not self.s.superseded(r) and not self.d.j.vetoed(r)
               and self.s.status1(r) != "REVOKED"
               and not self.d.judgment_lost(self.s.record(r), self.d.frame_of(r))
               and self._qualifies(o, r) for r in self._answers(o)):
            return []
        live, pending, seen = [], [answer], set()
        while pending:
            r = pending.pop()
            if r in seen:
                continue
            seen.add(r)
            successors = [x for x in self.s.supersessions.get(r, ()) if self.s.record(x)["target"] == o.target]
            if successors:
                pending.extend(successors)
            elif not self.s.superseded(r):
                live.append(r)
        out = []
        for r in live:
            record = self.s.record(r)
            if record["kind"] != "REVIEW" or record["outcome"] != "PASS" or self.d.j.nonind(r) or self.d.j.vetoed(r):
                continue
            if self.s.status1(r) == "REVOKED" or self.d.judgment_lost(record, self.d.frame_of(r)):
                holder = HUMAN if record["actor_class"] == "HUMAN" else REVIEWER
                out.append(make("REVALIDATE", {"record": r}, {"for": o.id}, holder=holder, plan=item.plan))
        if out or self.s.h.ruleset(self.s.n)["system"] != CUTOVER_RULESET or item._objections:
            return out
        a = self.s.record(answer)
        if a["kind"] != "REVIEW":
            return []
        if a["outcome"] == "NO_PASS" and self.s.status1(answer) == "REVOKED":
            lost = [answer]
        elif a["outcome"] == "PASS" and self.s.superseded(answer):
            lost = [r for r in live if r != answer and self.s.record(r)["kind"] == "REVIEW"
                    and self.s.record(r)["outcome"] == "NO_PASS" and self.s.status1(r) == "REVOKED"]
        else:
            lost = []
        return [make("REREVIEW", o.target, {"lost": r}, holder=REVIEWER, plan=item.plan) for r in lost]

    def _result_revalidations(self) -> list[Obligation]:
        """``REVALIDATE(x)`` of a pending candidate's current result ``x`` that is no longer current in ``D_n[X]``,
        held by the implementer: "``REVALIDATE`` of its own result", catalogue §12.3 (the integration design I3;
        gate-lift plan §4.6, L4e; R44, R46). Its answer is a re-attestation; once one is admitted, ``x`` is no longer
        depended on, so this obligation is no longer derived (§10.2). An investigator's stale result ends ``X``
        instead (I3's interim, I1 end 4), so none is derived for one."""

        from .reattest import current_result, revalidate_id

        out = []
        for item in [*self.items.all, *(p for i in self.items.all for p in i.parts)]:
            pending = item.pending
            if pending is None:
                continue
            x = current_result(self.s, pending.transformation)
            if x is None or not self.result_stale(pending.transformation, x):
                continue
            if (self.s.record(x).get("binding") or {}).get("role") == INVESTIGATOR:
                continue
            o = make("REVALIDATE", {"record": x}, {"for": item.obligation.id}, holder=IMPLEMENTER, plan=item.plan)
            assert o.id == revalidate_id(x, item.obligation.id)
            out.append(o)
        return out

    def review_records_uncertainty(self, review: str, transformation: str) -> bool:
        """Whether a passing review of ``X`` records the memory uncertainty ``X``'s current result states on route 1,
        read here (§16.11 (g): "an acceptance binds one uncertainty for one obligation", the same reader-state cause;
        "no permissive effect of a result that states an uncertainty therefore exists before the uncertainty is
        accepted"). True when the result states none. Template 5 checks it when the review is admitted (R28); the
        cause is read in the state the result is evaluated in, so it can change before ``X`` integrates. Such a review
        then neither discharges ``REVIEW(X)`` nor stays current, and its revalidation is derived (SERIOUS CHALLENGE
        SC-L9f-1's fail-closed interim, SD-225; gate-lift plan L9b)."""

        result = self.current_result(transformation)
        if result is None:
            return True
        c = self.conformance(result)
        if c.route != 1 or c.uncertainty is None:
            return True
        carried = (self.s.record(review).get("fields") or {}).get("memory_uncertainty")
        return carried == {"obligation": c.uncertainty[0], "cause": c.uncertainty[1]}

    def _review_revalidations(self) -> list[Obligation]:
        """``REVALIDATE(review)`` of a passing review of a pending ``X`` that is no longer current in ``D_n[X]``, while
        no passing review of ``X`` is current there, held by a reviewer (the integration design I4; §10.2, §10.4).
        Its answer is the reviewer's re-review in frame ``X`` naming ``X``'s current result: "the task result's first"
        (§10.4), so while that result is itself stale it waits on ``REVALIDATE(x)`` (``readiness``). A context move
        that stales only the review, a named offer's included (SD-207), derives it directly.
        Revision 11 row 1 (SD-241) also counts REVOKED as loss. An open challenge alone
        is a wait, not loss; a superseded or vetoed review never suppresses a lost sibling.
        None for an ended or integrated ``X`` (R47; SD-40).

        "Current" counts only a review that qualifies for ``REVIEW(X)`` (``_qualifies``: independent, among others): a
        current review that cannot discharge it leaves ``REVIEW(X)`` answered and open with the stale review the only
        route, so it derives the revalidation still (Manual §10.3, "no stranded obligation"; L9b's recheck N3, L9d).
        A ``REVALIDATE`` has no answer kind (``answer`` reads none), so a re-review bound to it closes nothing: it stays
        derived, and a qualifying reviewer's re-review answerable, while this holds."""

        out = []
        for item in [*self.items.all, *(p for i in self.items.all for p in i.parts)]:
            pending = item.pending
            if pending is None:
                continue
            transformation = pending.transformation
            framed = self._frame_support(transformation)
            if framed is None:
                continue
            passing = [r for r in item.reviews(transformation) if self.s.record(r)["outcome"] == "PASS"
                       and not framed.s.superseded(r) and not self.d.j.vetoed(r)]
            stale = [r for r in passing if self.s.status1(r) == "REVOKED"
                     or framed.judgment_lost(self.s.record(r), framed.frame_of(r))
                     or not self.review_records_uncertainty(r, transformation)]  # SC-L9f-1's interim
            review = make("REVIEW", {"transformation": transformation}, holder=REVIEWER)
            if not stale or any(r not in stale and self._qualifies(review, r) for r in passing):
                continue  # another passing review of X is current there and may discharge REVIEW(X): none is needed
            for r in stale:
                out.append(make("REVALIDATE", {"record": r}, {"for": review.id}, holder=REVIEWER))
        return out

    def revoked_reviews(self, o: Obligation) -> tuple[str, ...]:
        """SD-245: every revoked review of the work target being re-reviewed, including siblings
        of the record a REVALIDATE names; a ``REREVIEW``'s work target is its own (A13, A20; detailing R8).
        This changes selection preference, never eligibility.
        """

        target = o.target
        if o.kind == "REVALIDATE" and target.get("record") in self.s.records:
            record = self.s.record(target["record"])
            target = record["target"] if record["kind"] == "REVIEW" else None
        elif o.kind not in ("REVIEW", "REREVIEW"):
            target = None
        if not isinstance(target, dict) or not ("transformation" in target or target.get("integrated") == "ITEM"):
            return ()
        return tuple(r for r in self.s.of_kind("REVIEW")
                     if self.s.record(r)["target"] == target and self.s.status1(r) == "REVOKED")

    def judged(self, o: Obligation) -> bool:
        """Whether an answer to ``o`` is a judgment, so independence and eligible judges apply (§5.10): the judged
        kinds, except ``REVALIDATE`` of a ``TASK_RESULT``, the implementer's own task (R44)."""

        return o.kind in JUDGED and not self.result_revalidation(o)

    def result_stale(self, transformation: str, result: str) -> bool:
        """Whether a candidate's result is no longer current in its frame at this head: some basis entry fails in its
        role (§8.3 step 6). ``False`` where the frame does not exist (a freeze waits; I1's waits)."""

        framed = self._frame_support(transformation)
        if framed is None:
            return False
        if framed.stale_entries(self.s.record(result), framed.frame_of(result)):
            return True
        return self.conformance(result).has_restorable  # the HAS went stale (§16.11 (f); the design I3; W5)

    def result_blocked(self, transformation: str, result: str) -> bool:
        """Whether a candidate's result is not current in its frame though none of its own entries fails: a cause a
        re-attestation cannot restore (a challenge on it, a withheld dependency), whose restoring route answers it
        (the design I3, N3; Astra's whole-L4 check W4). A new result would only bypass it."""

        framed = self._frame_support(transformation)
        if framed is None:
            return False
        record = self.s.record(result)
        return framed.current(result) == F and not framed.stale_entries(record, framed.frame_of(result))

    def result_revalidation(self, o: Obligation) -> bool:
        """``REVALIDATE`` of a ``TASK_RESULT``: the implementer's own task, not a judged kind (R44)."""

        return o.kind == "REVALIDATE" and isinstance(o.target, dict) and o.target.get("record") in self.s.records \
            and self.s.record(o.target["record"])["kind"] == "TASK_RESULT"

    def _was_current(self, rid: str) -> bool:
        """Whether ``rid`` was current when admitted (§10.2 "no longer current"): read in the state it was admitted
        in, at its own position.

        On /4 a frame record that did not act in the admitted state at its position (its enactment was not yet
        integrated there) is read in its own frame there, the role Admission step 6 checked it in (§8.3 step 6,
        catalogue §7.3). So a frame acceptance that answers an ACCEPT, in the admitted state once its enactment
        integrates or in its own pending frame, and later loses currency is routed by ``REVALIDATE`` instead of
        stranding the answered obligation (Manual §10.3 "in every state", §10.2; F-REVAL-1). Every other record keeps
        the admitted-state reading, and /1 to /3 keep it for every record (their frozen rule, under which such a frame
        record is never read as once current: a stranding reported to the owner, not changed here)."""

        from .frames import frame_state
        from .state import State
        from .support import Support

        cache = self.__dict__.setdefault("_was_current_cache", {})
        if rid in cache:
            return cache[rid]
        position = self.s.position_of(rid)
        frame = self.s.record(rid)["frame"]
        if position == self.s.n and self.s.frame is None:
            admitted, value = self.s, self.d.current(rid)
        else:
            admitted = State(self.s.h, position)
            value = Support(admitted).current(rid)
        if frame != "ADMITTED" and not admitted.acts(rid) and self.s.h.ruleset(self.s.n)["system"] == CUTOVER_RULESET:
            framed = frame_state(self.s.h, position, frame["transformation"], admitted)
            value = Support(framed).current(rid) if framed is not None else F
        cache[rid] = value > F
        return cache[rid]

    # -- answers (§10.3) ------------------------------------------------------------------------

    def _on_target(self, o: Obligation, rid: str) -> bool:
        record, target = self.s.record(rid), o.target
        if o.kind == "ACCEPT":
            return record["target"] == target
        if o.kind == "GATE":
            return record["target"]["gate"] == target["gate"] and record["target"]["subject"] == target["subject"]
        if o.kind == "PLAN_ACCEPT":
            fields = record["fields"]
            return fields["objective"] == target["objective"] and \
                sorted(map(json.dumps, fields["items"])) == sorted(map(json.dumps, target["items"]))
        if o.kind == "ADJUDICATE":
            return record["target"] == target
        if o.kind == "SPEC_REVIEW":
            return record["target"] == target
        if o.kind == "REVIEW" and "integrated" in target:
            return record["target"] == target
        if o.kind == "REVIEW":
            return record["target"].get("transformation") == target["transformation"]
        if o.kind == "JOINT_INVARIANT":
            t = record["target"]
            return t.get("integrated") == "JOINT_INVARIANT" and t.get("of") == target["invariant"] and \
                t.get("at") == target["change"]
        return False

    def _answers(self, o: Obligation) -> list[str]:
        """Judgments of the obligation's kind acting here on its exact target, in its run where it has one."""

        kind = ANSWER_KIND.get(o.kind)
        if kind is None:
            return []
        subject = o.target.get("subject") if o.kind == "ACCEPT" else (
            o.target["subject"]["subject"] if o.kind == "GATE" else None)
        out = []
        cutover_system = o.kind == "ACCEPT" and self.s.h.ruleset(self.s.n)["system"] == CUTOVER_RULESET
        for rid in self.s.of_kind(kind):
            # A review of X declares frame id(X) (§11.5): it answers REVIEW(X) in that frame, the obligation's state.
            in_frame = o.kind == "REVIEW" and "transformation" in o.target and \
                in_enactment_frame(self.s, self.s.record(rid)["frame"], o.target["transformation"])  # or X''s (L4b)
            if not (self.s.acts(rid) or in_frame) or not self._on_target(o, rid):
                continue
            if subject and self._revised_kind(subject) and self.s.runs.named(rid, subject) != self.s.runs.rid(subject):
                continue
            if o.kind == "ACCEPT" and cutover_system and self.d.passing(rid) \
                    and not self.d.counts_for_tenure(rid, subject):
                # §1.6/§7.6 on /4: acceptance belongs to a tenure, so a passing acceptance that counts for no current
                # (or prospective) tenure answers no ACCEPT, and one is owed again where a round trip returns an exact
                # earlier triple (an earlier tenure's j, or SD-254's jpre in a re-cutover frame), as ACC and condition
                # 3 read it (7b-iv-R2/R5/R9, SD-252). An adverse acceptance has no tenure term: its objection reaches
                # the same triple in any frame or tenure and survives tenure changes (§1.6, §5.10 (c)), so while it
                # acts it still answers (§10.3), and whether it closes the obligation REFUSED is discharge's standing
                # reading (stands_adverse, §5.10 (d,g), §10.4), not this filter (7b-iv repair B1)
                continue
            out.append(rid)
        return out

    def answer(self, o: Obligation) -> str | None:
        """The first judgment acting here of its kind on its exact target, bound to it or by an authenticated
        human; a non-independent passing judgment does not answer an obligation that requires independence."""

        for rid in self._answers(o):
            record = self.s.record(rid)
            bound = (record.get("binding") or {}).get("obligation") == o.id
            if not (bound or record["actor_class"] == "HUMAN"):
                continue
            if o.kind in INDEPENDENT and self.d.passing(rid) and self.d.j.nonind(rid):
                continue
            return rid
        return None

    def iterations(self, o: Obligation) -> int:
        """Admitted ``TASK_RESULT`` records bound to the obligation (§10.3)."""

        return sum(1 for r in self.s.of_kind("TASK_RESULT") if (self.s.record(r).get("binding") or {}).get("obligation") == o.id)

    # -- discharge (§10.4, §10.5) ---------------------------------------------------------------

    def provisional_allowed(self, o: Obligation, subject: str | None) -> bool:
        """``P`` inputs discharge provisionally only inside an in-force override's scope or where policy
        permits it for the kind; never for gate, human-attention, adjudication or integrity obligations."""

        target = o.target if isinstance(o.target, dict) else {}
        items = tuple(e["unit"] for e in target.get("items", ())) + ((target["item"],) if "item" in target else ())
        return self.provisional_scope(o.kind, (subject,) if subject else (), items)

    def provisional_scope(self, kind: str, subjects: tuple[str, ...], items: tuple[str, ...]) -> bool:
        """Whether ``kind`` may continue provisionally for these subjects and items (§10.3, §10.5): every one of
        them inside one in-force override's declared scope that lists the kind, or the kind permitted by policy."""

        if kind in NEVER_PROVISIONAL:
            return False
        if kind in self.s.policy.flow("provisional_kinds"):
            return True
        wanted = [(s, "subjects") for s in subjects] + [(i, "items") for i in items]
        if not wanted:
            return False
        for rid in self.s.of_kind("RISK_OVERRIDE"):
            scope = self.s.record(rid)["fields"]["continuation"]
            if not self.s.in_force(rid) or not isinstance(scope, dict) or kind not in scope.get("kinds", ()):
                continue
            if all(name in scope.get(field, ()) for name, field in wanted):
                return True
        return False

    def _subject_of(self, o: Obligation) -> str | None:
        target = o.target
        if self.coverage_requests.request_for(o) is not None:
            return target['subject']
        if o.kind in ("ACCEPT", "SPEC_REVIEW"):
            return target["subject"]
        if o.kind == "GATE":
            return target["subject"]["subject"]
        return None

    def _support_for(self, o: Obligation) -> Any:
        if o.kind == "REVIEW" and "transformation" in o.target:
            return self._frame_support(o.target["transformation"])
        return self.d

    def _qualifies(self, o: Obligation, rid: str) -> bool:
        """A passing judgment that may discharge ``o``: by an actor qualified for its kind, independent where
        the kind requires it (§10.4)."""

        record = self.s.record(rid)
        if PASSING.get(record["kind"]) != record["outcome"]:
            return False
        subject = self._subject_of(o)
        domain = self.s.view.structure.domain(subject) if subject else self.domain_of(o)
        if not self.d.qualified(record, domain):
            return False
        if o.kind == "REVIEW" and "transformation" in o.target and not self.covers_outputs(rid, o.target["transformation"]):
            return False
        if o.kind == "REVIEW" and "transformation" in o.target \
                and not self.review_records_uncertainty(rid, o.target["transformation"]):
            return False
        if o.kind == "REVIEW" and "integrated" in o.target and not self.covers_judged_content(rid):
            return False  # the item-level review's mechanical minimum (NF-1)
        return not (o.kind in INDEPENDENT and self.d.j.nonind(rid))

    def discharge(self, o: Obligation) -> str:
        """§10.4: discharged iff some current, qualified, independent passing judgment of the kind on the exact
        target (in its run) satisfies the predicate, whatever the order of admission; ``REFUSED`` when it is
        answered and a standing, unrelieved adverse judgment of its kind is in its reach; otherwise ``OPEN``."""

        if self.coverage_requests.request_for(o) is not None:
            return DISCHARGED if self.coverage_result(o) is not None else OPEN
        if o.kind in ITEM_KINDS:
            item = self.items.of(o.id)
            return item.discharge() if item is not None else OPEN
        if o.kind == "INTAKE":  # its own branch (R145, R146): not ANSWER_KIND, JUDGED or INDEPENDENT (GR17)
            return DISCHARGED if self.intake_discharged(o) else OPEN
        if o.kind not in ANSWER_KIND:
            return OPEN
        support = self._support_for(o)
        subject = self._subject_of(o)
        candidates = [r for r in self._answers(o) if self._qualifies(o, r)]
        value = max((support.current(r) for r in candidates), default=F) if support is not None else F
        if o.kind == "GATE":
            value = self.d.gterm(subject, o.target["gate"], self._value)
        elif subject is not None and o.kind == "ACCEPT" and value > F:
            status = self.s.status1(triple_key(*self.s.subject_triple(subject)))
            if status in ("REVOKED", "BLOCKED"):
                return OPEN
            if status == "PROVISIONAL":
                value = min(value, P)
            domain = self.s.view.structure.domain(subject)
            for obligation in self.s.evidence.required(subject):
                value = min(value, self.d.a.ev(subject, obligation, self._value, self.d.base, self.d.j.nonind))
            value = min(value, self.d.a.qual(subject, self._value, self.d.base, self.d.j.nonind))
        if value == T:
            return DISCHARGED
        if value == P and self.provisional_allowed(o, subject):
            return DISCHARGED_PROVISIONAL
        if o.kind == "PLAN_ACCEPT":
            # §5.10 (f), as it states it (gate-lift plan R132): an answered obligation whose target a standing,
            # unrelieved rejection reaches is REFUSED, whichever answered first; the answer's own status is required
            return REFUSED if self.answer(o) is not None and self.d.j.standing_rejections(o) else OPEN
        if self.answer(o) is not None and any(
                ADVERSE.get(self.s.record(r)["kind"]) == self.s.record(r)["outcome"] and self.d.j.stands_adverse(r)
                for r in self._answers(o)):
            return REFUSED
        return OPEN

    # -- readiness (§10.3) ----------------------------------------------------------------------

    def readiness(self, o: Obligation) -> Readiness:
        if self.coverage_requests.request_for(o) is not None:
            if self.coverage_answer(o) is not None:
                return Readiness(ANSWERED)
            check = self.coverage_requests.reader(o, actor=None, lineage_class='ATTESTED_FRESH',
                                                 lineage=['session:prospective-coverage-reader'])
            waits = list(check['reasons'])
            if self.iterations(o) >= self.s.policy.flow('budget'):
                waits.append('coverage investigation budget exhausted; principal decision required')
            return Readiness(WAITING, tuple(waits)) if waits else Readiness(READY)
        if o.kind in ITEM_KINDS:
            item = self.items.of(o.id)
            return item.readiness() if item is not None else Readiness(WAITING, ("not derived",))
        if o.kind == "PLAN_ACCEPT" and self.discharge(o) not in (DISCHARGED, DISCHARGED_PROVISIONAL):
            coordinations = self.rejection_coordinations(o)
            if coordinations:  # SD-183, R137 (replacing R129's C35 wait): waiting, named, while one is derived
                return Readiness(WAITING, tuple(rejection_wait(c) for c in coordinations))
        if o.kind in ANSWER_KIND and self.answer(o) is not None:
            return Readiness(ANSWERED)
        if o.kind == "INTAKE":  # readiness follows discharge (R145; same-family B3), re-derived at each head
            if self.intake_discharged(o):
                return Readiness(ANSWERED)
            waits = self._intake_waits(o)
            return Readiness(WAITING, tuple(waits)) if waits else Readiness(READY)
        if o.kind == "HUMAN_ATTENTION":
            from .attention import Attentions, active

            if active(self.s):  # R187, R188: a nine-kind attention's readiness is the owner's
                waits = Attentions.of(self).waits(o)
                if waits is not None:
                    return Readiness(WAITING, tuple(waits)) if waits else Readiness(READY)
        waiting: list[str] = []
        if o.kind == "GATE" and self.s.h.ruleset(self.s.n)["system"] == CUTOVER_RULESET \
                and not self.eligible_judges(o):
            waiting.append("no human gate holder designated by policy")
        if o.kind == "CONTRACT":
            candidate = self.contract_candidates.get(o.id)
            pending = candidate.pending if candidate is not None else None
            if pending is not None:  # R124: no second CONTRACT task while its X is pending (schedule.issuable)
                waiting.append(f"awaiting the integration of {pending.transformation}")
                if candidate.pending_adopts:
                    from .items import ADOPTING_WAIT

                    waiting.append(ADOPTING_WAIT)
        if o.kind == "HUMAN_ATTENTION" and "escalated" in o.target:  # R92: unanswerable until R30's widening
            waiting.append("a human decision on an escalation is admitted from L8 (R30's widening)")
        if o.kind == "HUMAN_ATTENTION" and "offer" in o.target and "vetoes" in o.target:
            waiting.append("a human decision on an unowned offer disagreement awaits L8m")
        if o.kind == "COORDINATE" and ("late" in o.target or "reapply" in o.target):
            from .reports import Reports

            state, amend = Reports(self).fence_coordination_state(o)
            if state == "pending":  # R86: no second task while the AMEND's plan change is pending (fixture ledgers;
                # unreachable on ledgers Admission writes, where the change integrates with its AMEND, R119, R126)
                waiting.append(f"awaiting the plan change of AMEND {amend}")
        if o.kind == "COORDINATE" and "realign" in o.target:  # R142: an answered decision whose route waits, named
            from .reports import Reports

            route = Reports(self).realignment_route(o)
            if route is not None:
                waiting.extend(route.waiting)
        if o.kind == "HUMAN_ATTENTION" and isinstance(o.target.get("fence"), str):
            n = next((e.position for e in self.s.h.chain.entries[: self.s.n + 1] if e.digest == o.target["fence"]), None)
            if n is not None and not self.s.settled(n):  # §15: "decidable once it settles" (R80, R78)
                waiting.append("not settled: no later entry has observed the integration head away from B_n; a new "
                               "request observing the current head settles it")
        if o.id in self.memory_waits:  # §16.11 (g)(2): never dispatched while it waits on the human or the reader
            waiting.append(self.memory_waits[o.id])
        if o.kind == "REVIEW" and "transformation" in o.target:
            transformation = o.target["transformation"]
            offered = self.offer_review_check(transformation)
            if offered is not None and offered.unreadable:
                waiting.append("offer content unavailable: " + ", ".join(sorted(offered.unreadable)))
            why = self.review_memory_wait(transformation)
            if why is not None:
                waiting.append(why)
            result = self.submitting_result(transformation)
            item = self._item_of_result(result) if result is not None else None
            if item is not None:  # the candidate's own waits (the design I1, I4; L4d): a freeze, a state INCOMPLETE
                waiting.extend(item.state_waits())
                waiting.extend(self._stale_result_waits(transformation, item))
            contract = self.contract_pending(transformation) if item is None else None
            if contract is not None:  # R123: a pending CONTRACT X's review takes I1's freeze wait (C19) and its waits
                waiting.extend(contract.state_waits())
            waiting.extend(why for why in self._collateral_waits(transformation) if why not in waiting)
        if o.kind == "REALIZE":  # no designated runner of the specification's class: nothing can realize it (F95)
            from ssds.content import SpecDeclaration

            declared = self.s.specs.declaration(o.params["spec"]["unit"])
            if not isinstance(declared, SpecDeclaration) or declared.runner not in self.s.policy.runners:
                waiting.append("no designated runner of the specification's class")
        subject = self._subject_of(o) or (o.target.get("subject") if o.kind == REVISING_REVIEW else None)
        if o.kind in ("ACCEPT", "GATE") and subject is not None:
            if not self.d.ok(subject):
                waiting.append(f"{subject} is ill-formed, carries quarantined structure or is under a QUARANTINE "
                               "disposition")
            if self._revised_kind(subject) and not self.counting(subject):
                run = self.s.runs.rid(subject)
                waiting.append(f"REVIEW(s, r): {revising_review_id(subject, self.s.cur(subject), run) if run else subject}")
        if o.kind == "ADJUDICATE_DISAGREEMENT" and o.params.get("vetoes"):
            why = self._owner_unanswerable(o)
            if why is not None:
                waiting.append(why)
        if o.kind == "REVALIDATE" and not self.result_revalidation(o) and "for" in o.params:
            waiting.extend(self._review_revalidation_waits(o))
        if self.result_revalidation(o):
            waiting.extend(self._result_revalidation_waits(o))
        elif self.judged(o) and not self.eligible_judges(o):
            waiting.append("no eligible judge")
        if waiting:
            return Readiness(WAITING, tuple(waiting))
        return Readiness(READY)

    def _collateral_waits(self, transformation: str) -> list[str]:
        """R68: project step 8's evidence wait onto REVIEW(X), using its existing fact owner.
        A demonstrated regression is a merit refusal (I6/R65), not a readiness wait."""

        from .regression import _failure_obligations, collateral

        framed = self._frame_support(transformation)
        if framed is None:
            return []
        cache = self.__dict__.setdefault("_collateral", {})
        if transformation not in cache:
            cache[transformation] = collateral(self.d, framed, transformation, set(framed.s.frame.write_set),
                                               workflow=self)
        falls = cache[transformation]
        if not falls or any(f.verdict == "REGRESSION" for f in falls):
            return []
        falling = {f.obligation for f in falls if f.obligation is not None}  # ev's; qual's read its failures'
        for f in falls:
            if f.term == "qual":
                falling |= _failure_obligations(framed, f.subject) | _failure_obligations(self.d, f.subject)
        from .frames import frame_destination

        destination = frame_destination(self.s.h, self.s.n, framed.s.frame.x)
        frame_id = destination[0] if destination is not None else None  # R57: id(Y), X'_{B_n} on a merge branch
        framed_s = framed.s

        def answers(o: Obligation) -> bool:  # the evidence obligation a frame route serves
            e = o.target.get("obligation") or o.params.get("obligation")
            if e is None and o.target.get("record") in framed_s.records:  # RERUN, READING: the failure's
                e = (framed_s.record(o.target["record"]).get("target") or {}).get("obligation")
            return e in falling

        routes = sorted({f"frame evidence: {o.kind} {o.id[:19]}" for o in self._frame_evidence_cached()
                         if frame_id is not None and o.target.get("frame") == frame_id and answers(o)})
        return routes or ["frame evidence: no route is derived for it (or custody must be restored)"]

    def _result_revalidation_waits(self, o: Obligation) -> list[str]:
        """What ``REVALIDATE(x)`` of a result waits on (the design I3): plan coverage of the revision it would bind
        (SD-52, §10.3, §11.2), the candidate's own waits, and an entry re-attestation cannot restore (a ``validity``
        entry on a prerequisite not valid), whose restoring route is derived instead (§4.1, §10.3; design N3)."""

        out: list[str] = []
        item = self.items.of(o.params.get("for", ""))
        if item is None:
            return ["not derived"]
        if not self.issuable(item.unit):
            out.append("PLAN_ACCEPT: no current plan acceptance covers the item's revision it would bind (SD-52)")
        out.extend(item.state_waits(revalidating=True))
        x = o.target["record"]
        transformation = self.s.record(x)["target"].get("transformation")
        framed = self._frame_support(transformation) if transformation else None
        if any(self.s.record(c)["kind"] == "CHALLENGE" and self.s.open(c) and self.s.record(c)["fields"].get("blocking")
               for c in self.s.targeting.get(x, [])):
            out.append(f"an open challenge on {x[:19]}: its adjudication, not a re-attestation, restores it (W4)")
        if framed is not None:
            entries = self.s.record(x).get("basis") or []
            for i in framed.stale_entries(self.s.record(x), framed.frame_of(x)):
                unit = entries[i]["target"].get("unit")
                if entries[i]["mode"] == "validity" and unit is not None and framed.valid(unit) == F:
                    out.append(f"the prerequisite {entries[i]['target'].get('unit')} is not valid: its restoring "
                               "route, not a re-attestation, answers it")
        return out

    def _stale_result_waits(self, transformation: str, item: Any) -> list[str]:
        """A review of ``X`` waits on ``REVALIDATE(x)`` while ``X``'s current result ``x`` is stale: any answer naming
        ``x`` would fail step 6 (the integration design I3, I4; §10.3). An investigator's stale result ends ``X``
        instead (I1 end 4), so it derives no wait."""

        from .reattest import current_result, revalidate_id

        x = current_result(self.s, transformation)
        if x is None:
            return []
        if self.result_blocked(transformation, x):
            return [f"the current result {x[:19]} is not current for a cause a re-attestation cannot restore (a "
                    "challenge on it, a withheld dependency): its restoring route"]
        if not self.result_stale(transformation, x):
            return []
        return [f"REVALIDATE: {revalidate_id(x, item.obligation.id)} (the task result's first, §10.4)"]

    def _review_revalidation_waits(self, o: Obligation) -> list[str]:
        """``REVALIDATE(review)`` of a pending ``X``'s review waits as an unanswered ``REVIEW(X)`` does: on the
        candidate's own waits and on ``REVALIDATE(x)`` while ``X``'s current result is stale (I4)."""

        review = self.s.record(o.target["record"]) if o.target.get("record") in self.s.records else None
        transformation = review["target"].get("transformation") if review is not None else None
        if review is None or review["kind"] != "REVIEW" or not transformation:
            return []
        result = self.submitting_result(transformation)
        item = self._item_of_result(result) if result is not None else None
        if item is None:
            return []
        return list(dict.fromkeys([*item.state_waits(), *self._stale_result_waits(transformation, item),
                                   *self._collateral_waits(transformation)]))

    def judged_authors(self, o: Obligation) -> frozenset[str]:
        """The authors of what an answer to ``o`` judges (§5.10 (b))."""

        target = o.target
        subject = self._subject_of(o) or (target.get("subject") if o.kind == REVISING_REVIEW else None)
        if subject is not None:
            if o.kind == "ACCEPT":
                framed = self._frame_acceptance_authors(subject)
                if framed is not None:
                    return framed
            return self.s.authors(subject, self.s.cur(subject))
        if o.kind == "PLAN_ACCEPT":
            out: set[str] = set()
            for entry in [target["objective"], *target["items"]]:
                out |= self.s.authors(entry["unit"], entry["rev"])
            return frozenset(out)
        if o.kind in ("REVIEW", "REREVIEW") and "integrated" in target:  # a REREVIEW judges the item-level target
            item = self.item_of_target(target)  # never a same-key copy's (Codex's review of fb6961cc, B1)
            authors: set[str] = set()
            for part in item.parts if item is not None else ():
                for unit, rev in part.outputs.items():
                    authors |= self.s.authors(unit, rev)
            if not authors and item is not None:
                pieces, _, unowned = self.d.j._target_work(json.dumps(target, sort_keys=True))
                if not pieces:
                    # SD-247 applies to clean empty work; preserve SC-F1's unpieced-content fallback.
                    return unowned | frozenset({UNKNOWN}) if unowned else frozenset()
            return frozenset(authors) or frozenset({UNKNOWN})
        if o.kind == "REVIEW":
            transformation = target["transformation"]
            return self.d.j.transformation_authors(transformation) | self.d.j.offer_review_authors(transformation)
        if o.kind in ("ADJUDICATE", "ADJUDICATE_DISAGREEMENT", "REVALIDATE"):
            return self.d.j.root_authors(target["record"]) if target["record"] in self.s.records else frozenset({UNKNOWN})
        if o.kind in ("ASSESS", "READING"):  # the claim's authors and the realization's lineage (§10.3, §6.9)
            real = target.get("realization") or o.params.get("observation")
            if real not in self.s.records:
                return frozenset({UNKNOWN})
            record = self.s.record(real)
            out = {record["actor"]}
            # in a frame, each claim piece's recorded producers, a candidate's makers of what it produces included
            # (§5.10 (b), (f); gate-lift plan §4.7, R71): the per-piece owner, not the producing lineage alone
            produced = self.d.j._candidate_pieces(record) if "frame" in target else None
            for claim in record["target"].get("claim") or []:
                if not isinstance(claim, dict):
                    continue
                if produced is not None:
                    out |= self.d.j.piece_authors(claim["unit"], claim["rev"], self.s.n, produced)
                elif claim.get("unit") in self.s.view.structure.units:
                    out |= self.s.authors(claim["unit"], claim["rev"])
            if o.kind == "READING" and target["record"] in self.s.records:
                out |= self.d.j.root_authors(target["record"])
            return frozenset(out)
        return frozenset({UNKNOWN})

    def _frame_acceptance_authors(self, subject: str) -> frozenset[str] | None:
        """On ``ssds-rules/4``, the authors of a D3 or D4 subject's revision in this candidate frame (F-L9G4-2, SD-323):
        the candidate's makers of what it produces included, as ``Judgment.piece_authors`` counts them at Admission
        (§5.10 (b)). ``None`` where the admitted reading stands: outside a frame, on ``/1`` to ``/3``, for every other
        domain (D1 and D2 acceptance is a human's), and for a subject the frame promotes, restores or newly declares,
        whose acceptance Admission classifies over all the content it will cite, which routing cannot know."""

        s = self.s
        if s.frame is None or s.h.ruleset(s.n)["system"] != CUTOVER_RULESET \
                or s.view.structure.domain(subject) not in ("D3", "D4") or subject in s.frame.mode_assignments:
            return None
        produced = self.d.j._candidate_pieces({"frame": {"transformation": s.frame.x.id}})
        return self.d.j.piece_authors(subject, s.cur(subject), s.n, produced)

    def offer_review_check(self, transformation: str):
        """Offer items for a declared carrier on the held integration effect, before reviewer qualification."""

        from .frames import integration_frame_at, integration_target, transformation_of
        from .offers import integration_offer_check

        state = self.s
        if not state.of_kind("INTAKE_OFFER"):
            return None
        result = self.submitting_result(transformation)
        original = transformation_of(state, transformation)
        if result is None or original is None:
            return None
        y = integration_target(state.h, state.h.head(state.n), original)
        if y is None:
            return None
        frame = integration_frame_at(state.h, state.n, y, state.enactment(transformation))
        record = state.record(result)
        obligation = (record["binding"] or {}).get("obligation")
        return integration_offer_check(self.d, frame, record, obligation=obligation)

    # -- what the renderers read (Phase E step 7) --------------------------------------------------------

    @cached_property
    def briefing(self) -> Any:
        """What a brief of an obligation projects (``derivation.briefing``)."""

        from .briefing import Briefing

        return Briefing(self)

    def contract_revision(self, o: Obligation) -> dict[str, str]:
        """The contract a task for ``o`` binds (§12.2; SD-77; Phase F reading F66): an item's ``{unit, rev}`` at this
        state, or the system contract id ``{system: <obligation kind>, version: <system version in force>}``, that
        kind's entry in the system version's table (§13.6) under the ruleset in force here."""

        item = self.item_of(o)
        if item is not None:
            return {"unit": item.unit, "rev": self.s.view.rev(item.unit)}
        return {"system": o.kind, "version": self.s.h.ruleset(self.s.n)["system"]}

    def serialization(self, o: Obligation) -> tuple[tuple[str, ...], str | None]:
        """What a task for ``o`` serializes on (§9.2; Phase F step 8c, reading F67): the policy's serialization
        surfaces its write scope meets, a unit meeting a surface when one contains the other; and, for a principal's
        coordination task, its plan, since every change plan is a surface for coordination."""

        coordination = o.plan if o.holder == PRINCIPAL else None
        item = self.item_of(o)
        if item is None:
            return (), coordination
        structure = self.s.view.structure
        surfaces = [u for u in self.s.policy.flow("serialization_surfaces") if u in structure.units]
        writes = item.write_units
        met = sorted({s for s in surfaces for w in writes
                      if w == s or s in structure.ancestors(w) or w in structure.ancestors(s)})
        return tuple(met), coordination

    def item_of(self, o: Obligation) -> Any:
        """The item or part obligation ``o`` is, or None."""

        return self.items.of(o.id) if o.kind in ITEM_KINDS else None

    def at(self, position: int) -> "Workflow":
        """The workflow of the same ledger at an earlier position (a historical view)."""

        return Workflow.historical(self.s.h, position)

    # -- the item-level review (§3.4 type 3, §13.7; gate-lift L9c) ----------------------------------------------

    def item_of_target(self, target: Any) -> Any:
        """The plan item whose integrated result an item-level target names (``ItemObligation.owns_target``), or None.
        Never the first item with the target's work key: a same-work copy shares it (Codex's review of ``fb6961cc``,
        B1). At most one item owns a target, since each integration entry integrates one item's work."""

        return next((i for i in self.items.all if i.owns_target(target)), None)

    def entry_position(self, digest: Any) -> int | None:
        """The position of the entry whose digest is ``digest``, at or before the head, or None."""

        return next((e.position for e in self.s.h.chain.entries[: self.s.n + 1] if e.digest == digest), None)

    def item_level_target_at(self, target: Any, at: Any = None) -> dict[str, Any] | None:
        """The integrated result (``ItemObligation.item_level_target``) of the item ``target`` names
        (``item_of_target``): at the head, or, given an entry digest ``at``, in the state at that entry, the admitted
        state an adverse review of it judges (gate-lift L9c-R2). None where no such item, entry or target exists."""

        w = self
        if at is not None:
            position = self.entry_position(at)
            if position is None:
                return None
            w = self.at(position)
        item = w.item_of_target(target)
        return item.item_level_target if item is not None else None

    def item_level_carried(self, target: Any) -> list[dict[str, str]]:
        """The memory uncertainties an item-level review of ``target`` carries (Manual §16.11 (g); the register's S-10
        template-5 row as G2 workplan revision 10 replaces it, SD-227: "read on current results (each part's latest
        integration)"; gate-lift L9c-R6). For each required part of the item the target names (``item_of_target``): its latest
        integrated enactment's transformation ``X`` and ``X``'s current result (R46); a route-1 uncertainty that
        result states is carried unless ``REVIEW(X)`` was discharged (``DISCHARGED`` or ``DISCHARGED_PROVISIONAL``,
        the integration's own criterion, so a ``REFUSED`` one carries it) in the state ``X``'s integration was
        validated against, read through ``REVIEW(X)``'s own discharge owner (``discharge``: answers in ``X``'s frame or a rebase
        ``X'``'s, and SD-227's ``review_records_uncertainty``), never a second search. Empty on every reachable
        history: SD-227 refuses an integration whose relied-on reviews do not record the current uncertainty, and an
        integrated ``X``'s result never changes. A mismatch fails closed: it can only refuse an item-level review."""

        item = self.item_of_target(target)
        out: list[dict[str, str]] = []
        for part in item.parts if item is not None else ():
            e = part.latest_integrated
            if e is None or not e.transformation:
                continue
            result = self.current_result(e.transformation)
            c = self.conformance(result) if result is not None else None
            if c is None or c.route != 1 or c.uncertainty is None:
                continue
            carried = {"obligation": c.uncertainty[0], "cause": c.uncertainty[1]}
            review = make("REVIEW", {"transformation": e.transformation}, holder=REVIEWER)
            if self.at(e.integrated - 1).discharge(review) in (DISCHARGED, DISCHARGED_PROVISIONAL) or carried in out:
                continue
            out.append(carried)
        return out

    @staticmethod
    def historical(history: Any, position: int) -> "Workflow":
        """The workflow of a ledger at a position, built once per history and shared by every consumer: a
        derivation is a function of its prefix (§5), so each position is derived once (PERF-E1; Phase F
        reading F7)."""

        from .state import State
        from .support import Support

        cache = history.__dict__.setdefault("_workflows_at", {})
        found = cache.get(position)
        if found is None:
            found = cache[position] = Workflow(Support(State(history, position)))
        return found

    def challenges_on(self, subject: str) -> list[str]:
        """The challenge records on the subject's current triple."""

        if subject not in self.s.view.structure.units:
            return []
        key = triple_key(*self.s.subject_triple(subject))
        return [c for c in self.s.targeting.get(key, []) if self.s.record(c)["kind"] == "CHALLENGE"]

    def standing_adverse(self) -> list[str]:
        """Every standing adverse judgment, in admission order (§5.10 (c))."""

        out = []
        for rid, fact in sorted(self.s.records.items(), key=lambda kv: (kv[1].position, kv[0])):
            record = fact.record
            if ADVERSE.get(record["kind"]) == record["outcome"] and self.d.j.stands_adverse(rid):
                out.append(rid)
        return out

    def subject_of(self, o: Obligation) -> str | None:
        """The subject an obligation is about, for its version binding and briefs (§16.9): a judgment's subject,
        else the subject of the plan an item or decision belongs to, else none (a system obligation)."""

        subject = self._subject_of(o) or (o.target.get("subject") if o.kind == REVISING_REVIEW else None)
        return subject if subject is not None else o.plan

    def domain_of(self, o: Obligation) -> str | None:
        """The domain an answer to ``o`` is judged in: its subject's, its plan's, or its record's (§5.10 (e))."""

        subject = self._subject_of(o) or (o.target.get("subject") if o.kind == REVISING_REVIEW else None)
        if subject is not None:
            return self.s.view.structure.domain(subject)
        if o.plan is not None:
            return self.s.view.structure.domain(o.plan)
        record = o.target.get("record") if isinstance(o.target, dict) else None
        if record in self.s.records:
            return self.d.j.domain_of(self.s.record(record))
        real = o.target.get("realization") if isinstance(o.target, dict) else None
        if real in self.s.records:  # ASSESS: the claim's domain (§10.3)
            claims = [c["unit"] for c in self.s.record(real)["target"].get("claim") or [] if isinstance(c, dict)]
            units = self.s.view.structure.units
            return next((self.s.view.structure.domain(u) for u in claims if u in units), None)
        return None

    def eligible_judges(self, o: Obligation) -> tuple[str, ...]:
        """Who could give an admissible answer here (reading E23): named humans outside the authors, or a
        freshly launched agent reviewer when agents may answer the kind and the authorship is known."""

        if self.result_revalidation(o):
            return ()  # not a judgment: the implementer's own task (R44)
        subject = self._subject_of(o) or (o.target.get("subject") if o.kind == REVISING_REVIEW else None)
        domain = self.domain_of(o)
        policy = self.s.policy
        authors = self.judged_authors(o)
        if o.kind == "GATE":
            holders = policy.get(domain, "gate_holders", ())
            return tuple(h for h in holders if h.startswith("human:"))
        if o.kind == "ADJUDICATE_DISAGREEMENT":
            x = o.target["record"]
            vetoed = o.params.get("vetoes")
            if vetoed:
                routes = self.routes.routes(x, vetoed)
                return tuple(sorted(routes.admissible))
            owner = self.d.j.owner(self.s.record(x))
            return (owner,) if owner else ()
        if o.kind == "ADJUDICATE":
            record = self.s.record(o.target["record"])
            domain = self.d.j.domain_of(record)
            owner = policy.get(domain, "owner", None)
            names = list(policy.get(domain, "adjudicators", [owner] if owner else []))
            if self.d.j.chain_needs_human(o.target["record"]):
                names = [n for n in names if n.startswith("human:")]
            return tuple(n for n in names if self.routes.independent(n, authors, domain))
        humans = list(policy.get(domain, "humans", ())) + [a for a in policy.get(domain, "acceptors", ()) or ()
                                                            if a.startswith("human:")]
        if o.kind == "REVALIDATE" and o.target["record"] in self.s.records:
            actor = self.s.record(o.target["record"])["actor"]
            if actor.startswith("human:"):
                humans.append(actor)  # its own author may reassess it (§5.10 (d) route 1)
        out = sorted({h for h in humans if self.routes.independent(h, authors, domain)})
        revalidated = self.s.record(o.target["record"]) if o.kind == "REVALIDATE" and o.target["record"] in self.s.records else None
        human_only = (o.kind == "ACCEPT" and domain in ("D1", "D2")) or (
            o.kind == "READING" and o.params.get("class") == "R3") or (
            revalidated is not None and (revalidated["actor_class"] == "HUMAN" and domain in ("D1", "D2")
                                         or revalidated["kind"] in ("GATE_DECISION",)))
        acceptors = policy.get(domain, "acceptors", None)
        agents_allowed = not human_only and (o.kind != "ACCEPT" or acceptors is None or "class:AGENT" in acceptors)
        if agents_allowed and UNKNOWN not in authors:
            out.append("agent:fresh-reviewer")
        return tuple(out)
