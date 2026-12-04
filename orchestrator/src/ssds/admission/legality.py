"""Validation step 7, legality: the checks of Phase F step 5b-i (catalogue §8.3 step 7; Manual §8.3 step 7; plan
§3.2, readings F31, F34, F36).

Admission decides here and derivation supplies every fact, read at the current head:
- the bound obligation exists there: the head derives it (``OBLIGATION_NOT_DERIVED``, F34);
- a request bound to a task claims a discharge only with that task's result, or as its integration request (§11.5
  (3)): a mid-task report request carries none and claims nothing (``OBLIGATION_CLAIM_UNSUPPORTED``);
- one ``TASK_RESULT`` per task, the task its authenticated binding names, over the head and the request
  (``OBLIGATION_RESULT_DUPLICATE``);
- a claimed obligation is undischarged at the head: a duplicate discharge is rejected and recorded
  (``OBLIGATION_DISCHARGED``);
- a ``TASK_RESULT`` bound to an obligation already discharged, or naming a contract revision that is not current,
  is refused under that classification (F31: ``OBLIGATION_DISCHARGED``, ``OBLIGATION_CONTRACT_STALE``);
- once a judgment obligation is answered (§10.3) in the frame a passing judgment is read in, a later passing
  judgment bound to it there is refused, unless it supersedes (step 3 authorized it) or is a ``GATE_DECISION``
  (``OBLIGATION_ANSWERED``; step 5b-ii);
- revision assessments first: a passing ``ACCEPTANCE`` or ``GATE_DECISION ACCEPT`` on a ``NATIVE`` D1/D2 triple
  needs a revision-assessment record for ``(s, r)`` already admitted that counts there (in the run, standing), and
  a ``standing`` entry on it (``OBLIGATION_REVIEW_OPEN``; step 5b-ii).

The last two read the record's frame as step 6 locates it (``Currency.locate``). Phase E's deferred refusals
(step 5b-iii; Phase E plan §6):
- a ``COORDINATION_DECISION`` answers decision obligations the head derives: each name in ``target.records``
  is an admitted record or such an obligation, and its bound obligation is derived (``OBLIGATION_NOT_DERIVED``),
  so an answer to a dropped part's decision, or to one never derived, cannot revive work;
- a ``DECLINE`` naming an item decision (in ``target.records`` or by ``binding.obligation``) answers it only when
  derivation's one predicate allows it, a kept fence's route decision (``OBLIGATION_OUTCOME_INVALID``; catalogue
  §31.4, §15.5; gate-lift plan R140, A16). Recurrence, report and ``REFUSED``-review decisions are not item decisions,
  nor are the event-keyed late-revert and re-apply coordinations of ``derivation/reports.py``: a ``DECLINE`` there is
  admitted and answers nothing (R86, R91), disclosed at L10;
- a ``PARTITION`` answer names a lint-valid split for the holder whose decision it answers, read in the trial
  where its parts object exists (``OBLIGATION_PARTITION_INVALID``, reading E32);
- an ``AMEND`` carries its plan change in the same request: a ``TASK_RESULT`` of its task whose candidate writes a
  plan unit, and the request's ``candidates`` is exactly that candidate (``OBLIGATION_PLAN_CHANGE_MISSING``; gate-lift
  C8, SD-156, tightened by R119). SD-189's direct human path uses its verified same-request pair and held plan.
  One bound to an adverse plan-acceptance coordination also changes its condition, read on the final trial (the
  same code; SD-183, R136).
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import Any

from ssds.derivation import Attentions, F, Reports, Workflow, attention_active, carrier_for_record, passing
from ssds.ledger.read import SUPPORT_TIER

from .checks import SCHEMA2_GATE_REASONS
from .request import REPORT_KINDS, never_lost

_UNSET = object()

#: F41's decision kinds: a human decision, the support-tier judgments, a gate decision, a coordination decision.
_DECISION_KINDS = SUPPORT_TIER | frozenset({"HUMAN_DECISION", "GATE_DECISION", "COORDINATION_DECISION"})


def _named(record: Mapping[str, Any]) -> frozenset[str]:
    """The identifiers a record names: its target's string members (an obligation, a record, records, a
    transformation) and its basis entries' records."""

    out: set[str] = set()
    target = record.get("target") or {}
    if isinstance(target, Mapping):
        for value in target.values():
            if isinstance(value, str):
                out.add(value)
            elif isinstance(value, list):
                out |= {v for v in value if isinstance(v, str)}
    for entry in record.get("basis") or []:
        if isinstance(entry, Mapping) and isinstance(entry.get("target"), Mapping):
            rid = entry["target"].get("record")
            if isinstance(rid, str):
                out.add(rid)
    return frozenset(out)


#: The discharge states in which a further discharge is a duplicate (§10.4).
_DISCHARGED = frozenset({"DISCHARGED", "DISCHARGED_PROVISIONAL"})


class Legality:
    """Step 7 at one head, its workflow built once for the request."""

    def __init__(self, head: Any, locate: Any = None, *, request_base_position: int | None = None,
                 request: Any = None) -> None:
        self.head = head
        self.request = request or {}
        self.admitted_w = Workflow(head)
        self.w = self.admitted_w.task_workflow(self.request)
        self._derived = {o.id for o in self.w.obligations}
        self.locate = locate  # step 6's frame locator: (support, frame) for a record, or None
        self.request_base_position = request_base_position
        self._workflows: dict[int, Any] = {}  # the frame supports step 6 keeps alive, by identity
        self._trial: tuple[Any, Any] | None = None
        #: the tasks whose ``TASK_RESULT`` the request carries among its authenticated records (C11): set by Admission
        #: before the authorization loop, so a result refused in an earlier round still counts as carried (the fourth
        #: re-check's B1); None reads the trial instead
        self.carried: frozenset[str] | None = None
        #: the request's ``candidates``, which C8 reads (gate-lift plan R119): set by Admission; None is a request
        #: carrying none
        self.candidates: tuple[Any, ...] | None = None
        #: C8 is decided in R121's third step, the integration's, on the principal's one-request path: Admission's
        #: records-only round (R121's first step) defers it there
        self.defer_plan_change = False
        self._classification: Any = _UNSET

    @property
    def classification(self) -> Any:
        """R186: a ``ssds-rules/3`` request's human-decision targets, classified once at this held head by the attention
        owner (never in the trial, never at the signed base); None under ``/1`` and ``/2``. Admission hands one
        request's classification to every ``Legality`` it builds for that request, so it stays fixed per request."""

        if self._classification is _UNSET:
            self._classification = Attentions.of(self.w).classification() if attention_active(self.head.s) else None
        return self._classification

    @classification.setter
    def classification(self, value: Any) -> None:
        self._classification = value

    def request_codes(self, request: Mapping[str, Any], records: list[Mapping[str, Any]], trial: Any = None) -> set[str]:
        """The request-level codes, over the records still passing; ``trial`` is the state after them, where a
        claimed obligation's discharge predicate must hold (§8.3 step 7; step 5d)."""

        s = self.head.s
        codes: set[str] = set()
        binding = request.get("binding") if isinstance(request.get("binding"), Mapping) else {}
        envelope = binding.get("envelope")
        results = [r for r in records if r["kind"] == "TASK_RESULT"]
        if isinstance(envelope, Mapping):
            if envelope.get("obligation_id") not in self._derived:
                codes.add("OBLIGATION_NOT_DERIVED")  # it exists at the base (step 3) but no longer here
            if request.get("claims") and not results and not request.get("candidates"):
                # a mid-task report request claims nothing; an integration request claims with its producing task's
                # admitted result and carries no new judgment (§11.5 (3); review fed5d82 B2)
                codes.add("OBLIGATION_CLAIM_UNSUPPORTED")
        # one request, one answer to a fence or late attention (R81): two refuse the request in every order; on
        # ssds-rules/3, likewise to a nine-kind attention (R186)
        answered = [(r.get("target") or {}).get("obligation") for r in records if r["kind"] == "HUMAN_DECISION"]
        fence_or_late = self.w.decision_attentions() - self.w.pem_attentions()
        nine = set(self.classification.attentions) if self.classification is not None else set()
        if any(answered.count(a) > 1 for a in set(answered) & (fence_or_late | nine)):
            codes.add("OBLIGATION_RESULT_DUPLICATE")  # its meaning widened to a second answer (Stage S note, L10)
        tasks = [_task(r) for r in results]
        admitted = {_task(s.record(rid)) for rid in s.of_kind("TASK_RESULT")}
        if len(tasks) != len(set(tasks)) or any(t in admitted for t in tasks):
            codes.add("OBLIGATION_RESULT_DUPLICATE")
        index = self.w.binding_index()
        claims = request.get("claims") or []
        if any(c in index and self.w.discharge(index[c]) in _DISCHARGED for c in claims):
            codes.add("OBLIGATION_DISCHARGED")  # a duplicate discharge is rejected and recorded
        elif claims and trial is not None:
            # the discharge predicate holds after the request's own records, the integration included (4e-i); a
            # predicate with an evidence term fails closed until step 9 realizes it (§3.2, 5d)
            # the obligation is resolved at the head (step 2's REF_OBLIGATION): a discharged one leaves the trial's index
            after = self._trial_workflow(trial)
            if any(c not in index or after.discharge(index[c]) not in _DISCHARGED for c in claims):
                codes.add("OBLIGATION_PREDICATE_UNMET")
        return codes

    def codes(self, record: Mapping[str, Any], trial: Any = None) -> set[str]:
        """The per-record codes, joining the authorization loop's rounds as step 6's do: F31's for a result, and
        the answered and assessments-first checks for a passing judgment."""

        if never_lost(record):
            return set()
        codes = self._task_codes(record, trial)  # beside the record's other step-7 codes (§8.4)
        codes |= self._frame_codes(record, trial) if passing(dict(record)) and self.locate is not None else set()
        if record["kind"] == "COORDINATION_DECISION":
            codes |= self._decision_codes(record, trial)
        unsettled = self._unsettled_codes(record)
        codes |= unsettled
        if record["kind"] == "HUMAN_DECISION" and not unsettled:
            attention = (record.get("target") or {}).get("obligation")
            classified = self.classification
            if classified is not None and not classified.is_control(attention):
                codes |= Attentions.of(self.w).answer_codes(record, classified)  # R186's table, at the held head
            elif attention not in self.w.decision_attentions():
                codes.add("OBLIGATION_NOT_DERIVED")  # R30, widened by R82 for the fence and late attentions only
            else:
                event = Reports(self.w).human_recovery_event(attention)
                if event is not None and (self.request_base_position is None or self.request_base_position < event):
                    codes.add("REF_BASE")  # SD-204: the signed prefix contains the exact publication event
        if record["kind"] != "TASK_RESULT":
            return codes
        codes |= self._identifier_codes(record, trial)
        binding = record.get("binding") if isinstance(record.get("binding"), Mapping) else {}
        bound = self.w.binding_index().get(binding.get("obligation", ""))
        if bound is not None and self.w.discharge(bound) in _DISCHARGED:
            codes.add("OBLIGATION_DISCHARGED")
        item = binding.get("item")
        if isinstance(item, Mapping) and isinstance(item.get("unit"), str):
            view = self.head.s.view
            if item["unit"] not in view.structure.units or view.rev(item["unit"]) != item.get("rev"):
                codes.add("OBLIGATION_CONTRACT_STALE")  # F36: the item revision it was issued for is not current
        return codes

    def _unsettled_codes(self, record: Mapping[str, Any]) -> set[str]:
        """``NOT_SETTLED`` (catalogue §8.3 step 7, §22.3; F41; gate-lift R84): a human record of a decision kind (a
        ``HUMAN_DECISION``, a support-tier judgment, a ``GATE_DECISION``, a coordination decision) that answers a fence
        attention, or names a record of the fenced admission's enactment, or ``id(X)`` or ``id(X')``, while that
        admission is fenced and not settled at the held head. Never-lost records are exempt (the caller returns
        first)."""

        if record.get("actor_class") != "HUMAN" or record["kind"] not in _DECISION_KINDS:
            return set()
        unsettled = self.w.unsettled_fences()
        if not unsettled:
            return set()
        named = _named(record)
        return {"NOT_SETTLED"} if any(named & names for names in unsettled.values()) else set()

    def _task_codes(self, record: Mapping[str, Any], trial: Any) -> set[str]:
        """C11 (SD-159), catalogue §8.3 step 7's R9: a task "ends with exactly one request carrying its one
        ``TASK_RESULT``, together with whatever judgments, decisions or reports the task submits". So a task-bound
        record that is not never-lost (the caller's) is refused when its task's result is already admitted
        (``OBLIGATION_TASK_ENDED``), and when its request carries no ``TASK_RESULT`` of its task
        (``OBLIGATION_RESULT_MISSING``). Mid-task requests carry reports, challenges and the other never-lost records
        only. Read in the trial, where the request's records stand together."""

        binding = record.get("binding") if isinstance(record.get("binding"), Mapping) else {}
        task = binding.get("task")
        if not isinstance(task, str) or record["kind"] == "TASK_RESULT":
            return set()
        if task in {_task(self.head.s.record(rid)) for rid in self.head.s.of_kind("TASK_RESULT")}:
            return {"OBLIGATION_TASK_ENDED"}
        if self.carried is not None:
            return set() if task in self.carried else {"OBLIGATION_RESULT_MISSING"}
        s = trial.s if trial is not None else None
        if s is None or record["id"] not in s.records:
            return {"OBLIGATION_RESULT_MISSING"}
        position = s.position_of(record["id"])
        if not any(s.position_of(rid) == position and _task(s.record(rid)) == task for rid in s.of_kind("TASK_RESULT")):
            return {"OBLIGATION_RESULT_MISSING"}
        return set()

    def _identifier_codes(self, record: Mapping[str, Any], trial: Any) -> set[str]:
        """Every identifier a result's typed general slots name resolves to what it may name, read in the trial
        (``Conformance.unresolved_identifiers``): a closed form whose identifiers name nothing would carry narrative
        into the ledger and into briefs (SD-153; L3's re-checks). Otherwise ``REF_TARGET``."""

        slots = (record.get("fields") or {}).get("slots") or {}
        if not any(isinstance(slots.get(n), list) and slots[n] for n in _IDENTIFYING_SLOTS):
            return set()  # nothing to resolve
        if trial is None or record["id"] not in trial.s.records:
            return {"REF_TARGET"}
        return {"REF_TARGET"} if self._trial_workflow(trial).conformance(record["id"]).unresolved_identifiers() else set()

    def _decision_codes(self, record: Mapping[str, Any], trial: Any) -> set[str]:
        target = record["target"] if isinstance(record["target"], Mapping) else {}
        binding = record.get("binding") if isinstance(record.get("binding"), Mapping) else {}
        named = [n for n in target.get("records") or [] if isinstance(n, str)]
        state = trial.s if trial is not None else self.head.s  # a co-submitted report may be named (review 1fc9ced N1)
        reports = {n for n in named if n in state.records and state.record(n)["kind"] in REPORT_KINDS}
        if any(n in state.records for n in named if n not in reports):
            return {"REF_RECORD"}  # a decision's target is "report(s) or item" (catalogue §3.4)
        # an authorized supersession may name what the decision it supersedes named, answered since (review N2)
        earlier = {n for x in record.get("supersedes") or [] if x in self.head.s.records
                   for n in (self.head.s.record(x)["target"] or {}).get("records") or []}
        allowed = self._derived | earlier
        if any(n not in reports and n not in allowed for n in named) \
                or (binding.get("obligation") and binding["obligation"] not in allowed):
            return {"OBLIGATION_NOT_DERIVED"}  # Phase E plan §6: an answer to a decision no longer derived
        bound = [binding["obligation"]] if binding.get("obligation") else []
        if record.get("outcome") == "DECLINE" \
                and any(self.w.items.decline_refused(n) for n in [*(n for n in named if n not in reports), *bound]):
            # catalogue §31.4: "a DECLINE is refused for any other decision on an item obligation" than a kept
            # fence's (§15.5); named in target.records or by binding.obligation (gate-lift plan R140, A16)
            return {"OBLIGATION_OUTCOME_INVALID"}
        if record.get("outcome") == "AMEND" and not self.defer_plan_change \
                and not self._carries_plan_change(record, trial):
            return {"OBLIGATION_PLAN_CHANGE_MISSING"}
        if record.get("outcome") != "PARTITION" or trial is None:
            return set()
        tried = self._trial_workflow(trial).items
        for name in named:
            holder = self.w.items.holder_of_decision(name)
            if holder is None:
                continue
            there = tried.holder(holder.obligation.id)
            if there is None or not there.valid_partition(record["id"]):
                return {"OBLIGATION_PARTITION_INVALID"}  # an invalid partition answers nothing (reading E32)
        return set()

    def plan_change_codes(self, record: Mapping[str, Any], trial: Any) -> set[str]:
        """C8 alone for an ``AMEND``, as R121's third step decides it on the principal's one-request path."""

        return set() if self._carries_plan_change(record, trial) else {"OBLIGATION_PLAN_CHANGE_MISSING"}

    def condition_codes(self, record: Mapping[str, Any], final: Any) -> set[str]:
        """SD-183's check beside C8 (gate-lift plan R136), on the final, rebased trial ``final`` (the state after the
        integration): an ``AMEND`` bound to an adverse plan-acceptance coordination answers it only when the
        coordination's condition differs after its plan change, so the coordination is no longer derived there (its
        ``reached`` set changed, or the rejection no longer reaches; an Objective-only correction changing a referenced
        span qualifies, R130). Otherwise ``OBLIGATION_PLAN_CHANGE_MISSING``. Any other ``AMEND`` meets C8 alone."""

        bound = (record.get("binding") or {}).get("obligation") if isinstance(record.get("binding"), Mapping) else None
        if bound is None:
            carrier = carrier_for_record(final.s, record["id"])
            if carrier is not None:
                bound = carrier.decision
        if bound is None or bound not in {c.id for c in self.w.rejection_coordinations()}:
            return set()
        after = {c.id for c in self._trial_workflow(final).rejection_coordinations()}
        return {"OBLIGATION_PLAN_CHANGE_MISSING"} if bound in after else set()

    def _carries_plan_change(self, record: Mapping[str, Any], trial: Any) -> bool:
        """C8 (SD-156; Manual §15.5, §16.11 (e)), tightened (gate-lift plan R119): an ``AMEND`` integrates its plan
        change "in the same request", so its request's ``candidates`` is exactly ``[C]``, ``C`` the candidate of the
        same task's ``TASK_RESULT`` in the request, whose write set holds a plan unit. For SD-189 use the verified
        direct human pair and require a unit on its exact held plan. Whether the change reconciles what the decision
        answers is review's. Read in the trial, where the request's records are admitted together."""

        if trial is None or record["id"] not in trial.s.records:
            return False
        s = trial.s
        position = s.position_of(record["id"])
        task = (record.get("binding") or {}).get("task") if isinstance(record.get("binding"), Mapping) else None
        carrier = carrier_for_record(s, record["id"]) if task is None else None
        if carrier is not None:
            results = (carrier.result,)
        elif task is not None:
            results = (rid for rid in s.of_kind("TASK_RESULT") if (s.record(rid).get("binding") or {}).get("task") == task)
        else:
            return False
        w = self._trial_workflow(trial)
        for rid in results:
            result = s.record(rid)
            if s.position_of(rid) != position or self.candidates != ((result.get("target") or {}).get("candidate"),):
                continue  # its plan change is integrated by this request, or there is none (R119)
            c = w.conformance(rid)
            structure = c.frame.view.structure if c.frame is not None and c.frame.exists else None
            if structure is None:
                continue
            if any(structure.kind(owner) == "PLAN" and (carrier is None or owner == carrier.plan)
                   for owner in (structure.subj(u) or u for u in c.writes)):
                return True
        return False

    def _trial_workflow(self, trial: Any) -> Any:
        if self._trial is None or self._trial[0] is not trial:
            # One slot per round: a rebuilt trial is never served stale.
            self._trial = (trial, Workflow(trial).task_workflow(self.request))
        return self._trial[1]

    def _workflow(self, support: Any) -> Any:
        if support is self.head:
            return self.admitted_w
        if id(support) not in self._workflows:
            self._workflows[id(support)] = Workflow(support)
        return self._workflows[id(support)]

    def _frame_codes(self, record: Mapping[str, Any], trial: Any) -> set[str]:
        """``OBLIGATION_ANSWERED`` and ``OBLIGATION_REVIEW_OPEN`` for a passing judgment, read in its frame."""

        located = self.locate(record, trial)
        if located is None:
            return set()  # its frame does not exist: step 6 refuses it
        support = located[0]
        s = support.s
        codes: set[str] = set()
        # answered "in the frame a passing judgment declares": an ADMITTED record's is the head, even in a request
        # carrying X, where step 6 reads D_n[X] (review 8230421 N1)
        w = self._workflow(self.head if record["frame"] == "ADMITTED" else support)
        binding = record.get("binding") if isinstance(record.get("binding"), Mapping) else {}
        bound = w.binding_index().get(binding.get("obligation", ""))
        if bound is not None and record["kind"] != "GATE_DECISION" and not record.get("supersedes") \
                and w.answer(bound) is not None:
            codes.add("OBLIGATION_ANSWERED")  # answered there already (§10.3); a supersession step 3 authorized is not
        target = record["target"] if isinstance(record["target"], Mapping) else {}
        triple = target.get("subject") if record["kind"] == "GATE_DECISION" else target
        if (record["kind"] == "ACCEPTANCE" or record["kind"] == "GATE_DECISION"
                and record["outcome"] == "ACCEPT") and isinstance(triple, Mapping):
            subject, rev = triple.get("subject"), triple.get("rev")
            if isinstance(subject, str) and subject in s.view.structure.units and s.mode(subject) == "NATIVE" \
                    and s.view.structure.kind(subject) in ("D1", "D2"):
                counted = {r for r in s.runs.assessment_records(subject, rev)
                           if s.runs.in_run(r, subject) and support.base(r) != F}
                if not any(e.get("mode") == "standing" and isinstance(e.get("target"), Mapping)
                           and e["target"].get("record") in counted for e in record.get("basis") or []):
                    codes.add("OBLIGATION_REVIEW_OPEN")  # revision assessments first (§10.2; SD-16, SD-19, SD-22)
        if record.get('schema') == 2 and s.h.ruleset(s.n)['system'] == 'ssds-rules/4' \
                and record['kind'] == 'GATE_DECISION' and record['outcome'] == 'ACCEPT' \
                and record['fields']['qualification'] == 'UNQUALIFIED':
            from ssds.derivation import gate_exclusions
            terms = gate_exclusions(w, triple)
            codes.update(code for term, code in (
                ('required_evidence', 'OBLIGATION_GATE_EVIDENCE'),
                ('missing_records', 'OBLIGATION_GATE_MISSING_RECORDS'),
                ('coverage', 'OBLIGATION_GATE_COVERAGE')) if term in terms)
        return codes


def _task(result: Mapping[str, Any]) -> Any:
    """The task a result ends: its authenticated binding's, else (a human's) its target's (review fed5d82 B1)."""

    binding = result.get("binding") if isinstance(result.get("binding"), Mapping) else {}
    return binding.get("task") or result["target"].get("task")


#: The typed general slots whose members name things (``Conformance.unresolved_identifiers``).
_IDENTIFYING_SLOTS = ("deviations", "claims", "findings", "delegate_returns", "revision_assessments")

#: The kinds §8.3 step 7 calls principal decision records, refused with passing judgments (``CONFORMANCE_RESULT``).
PRINCIPAL_DECISIONS = frozenset({"COORDINATION_DECISION", "MATERIALITY_RECLASSIFICATION"})


class Retained(tuple):
    """A refusal whose record's canonical bytes the entry keeps as a ledger-store object named by
    ``refused[].object`` (Manual §21.2; A10-R4; gate-lift R31): the (g)-derived ones, which no real ledger can reach.
    It equals the plain tuple of its codes; S0 and S2 never read the object."""


RETAINED = Retained(("CONFORMANCE_RESULT",))


def gate_refusal(codes: Iterable[str]) -> tuple[str, ...]:
    """A refusal's codes. A gate diagnostic's (S-43) keeps the record's bytes: they name the gate, target and frame, from
    which the prefix it was refused at gives the exact offending sources again (``gate_exclusions``)."""

    out = tuple(sorted(set(codes)))
    return Retained(out) if SCHEMA2_GATE_REASONS & set(out) else out


def _cites(record: Mapping[str, Any], decision: str) -> bool:
    """``record`` carries a ``standing`` basis entry on ``decision`` (§8.3 step 7; A10-R3)."""

    return any(isinstance(e, Mapping) and e.get("mode") == "standing" and isinstance(e.get("target"), Mapping)
               and e["target"].get("record") == decision for e in record.get("basis") or [])


def _template5(review: Mapping[str, Any], records: list[Mapping[str, Any]], permissive: list) -> set[str]:
    """A passing review template 5 refuses: itself, and, in its reviewer's request (its task's result co-submitted),
    the request's other passing judgments and decisions, as the result's result-only templates (R28)."""

    task = (review.get("binding") or {}).get("task")
    if task is not None and any(r["kind"] == "TASK_RESULT" and (r.get("binding") or {}).get("task") == task
                                for r in records):
        return {q["id"] for q in permissive}
    return {review["id"]}


def memory_refusals(records: list[Mapping[str, Any]], w: Any) -> set[str]:
    """Manual §8.3 step 7's A10 clauses, read in the trial's workflow ``w`` (§16.11 (f), (g); S-10 items 8-9):
    - **route 2 (R27):** a result stating a memory uncertainty on route 2 refuses every passing judgment and principal
      decision in its request, except where it cites, by a ``standing`` basis entry, the standing ``HUMAN_DECISION
      ACCEPT`` of that ``(obligation, cause)``, and each such record cites it too; a ``REJECT``, another cause or
      obligation, or a superseded answer admits nothing;
    - **template 5 (R28):** a passing ``REVIEW`` of ``X``, whatever its binding, whose submitting result states an
      uncertainty on route 1 carries ``memory_uncertainty`` equal to it, read in ``X``'s frame at the trial head; a
      missing, extra or other member refuses it; in its reviewer's request it also stands in the result's
      result-only templates, refusing the request's other passing judgments and decisions; on an item-level review
      (SD-227; gate-lift L9c-R6) the member is absent, since its carried set (``Workflow.item_level_carried``) is
      empty, and a carried set that did occur refuses it, failing closed, in its reviewer's request as above;
    - **route 2 with a candidate (C7, SD-155):** a passing ``REVIEW`` of such an ``X`` carries its own ``standing``
      entry on the standing ``ACCEPT`` and no ``memory_uncertainty``; the uncertainty is the one fixed at the
      result's admission, so after a ``REJECT`` ``X`` never passes review, a later recovery included; a recovery
      before any decision leaves it unpassable too, since no permissive effect precedes an acceptance (§16.11 (g)),
      and its next iteration is a new ``X``.
    The ids refused; each is refused alone, its bytes retained (R31). Never-lost records stand."""

    permissive = [r for r in records if not never_lost(r) and (passing(dict(r)) or r["kind"] in PRINCIPAL_DECISIONS)]
    out: set[str] = set()
    for r in records:
        if r["kind"] != "TASK_RESULT":
            continue
        c = w.conformance(r["id"])
        if c.uncertainty is None or c.route != 2:
            continue
        accepted = w.standing_acceptance(*c.uncertainty)
        cited = accepted is not None and _cites(r, accepted)
        out |= {p["id"] for p in permissive if not (cited and _cites(p, accepted))}
    for p in permissive:
        target = p["target"] if isinstance(p.get("target"), Mapping) else {}
        if p["kind"] == "REVIEW" and target.get("integrated") == "ITEM":
            # template 5 on an item-level review (SD-227's row; L9c-R6): its carried set is empty, so the member is
            # absent; a member, or a carried set that did occur (no single object records a list), refuses it
            if "memory_uncertainty" in (p.get("fields") or {}) or w.item_level_carried(dict(target)):
                out |= _template5(p, records, permissive)
            continue
        result = w.current_result(target["transformation"]) if p["kind"] == "REVIEW" and "transformation" in target \
            else None
        if result is None:
            continue
        c = w.conformance(result)
        carried = (p.get("fields") or {}).get("memory_uncertainty")
        if c.route == 1:
            expected = {"obligation": c.uncertainty[0], "cause": c.uncertainty[1]} if c.uncertainty else None
            if carried != expected:  # template 5
                out |= _template5(p, records, permissive)
        elif c.route == 2 and c.at_admission.uncertainty is not None:  # C7, fixed at the result's admission
            accepted = w.standing_acceptance(*c.at_admission.uncertainty)
            if carried is not None or accepted is None or not _cites(p, accepted):
                out.add(p["id"])
    return out


#: Template 4 (catalogue §14.3; Manual §16.11 (g)): a memory slot ``NONE``/``PEM_UNAVAILABLE`` only while ``UNREADABLE``.
PEM_UNAVAILABLE_REASON = "OBLIGATION.pem_unavailable_reason"


def unavailable_while_readable(c: Any) -> bool:
    """A10 §7 #9 ("``PEM_UNAVAILABLE`` is rejected while the reader is ``READABLE``"; §16.11 (g): "corroborated by
    derivation, never by assertion"; ``pem_unavailable_only_while_unreadable``: the result admitted with its
    ``INCOMPLETE``, the request's passing judgments and principal decisions refused) for a result without a candidate:
    template 4's ``INCOMPLETE``, read in its evaluated state, which for such a result is the admitted head at its
    admission (§14.1 as A10 amends it), so the hit is a fixed fact of the result, as F30's result-only templates are.
    A result with a candidate is unaffected: its template 4 reads ``X``'s frame, which can change while ``X`` is
    pending, so the integration design's I1 classes it state-dependent and ``REVIEW(X)`` waits on its own route."""

    return not c.has_candidate and any(h.template == PEM_UNAVAILABLE_REASON and h.cls == "INCOMPLETE" for h in c.hits)


def conformance_alone(records: list[Mapping[str, Any]], trial: Any) -> list[tuple[str, tuple[str, ...]]]:
    """Catalogue §8.3 step 7 (Phase F step 5c, reading F30): when a co-submitted ``TASK_RESULT``'s result-only
    ``HARD`` templates yield ``INCOMPLETE`` or ``DISCREPANCY``, every passing judgment and every principal decision
    record in the request is refused alone (``CONFORMANCE_RESULT``); the result, adverse judgments and the other
    never-lost records stand, so the iteration counts. With A10's clauses (``memory_refusals``), whose refusals keep
    their bytes (``RETAINED``); and with A10 §7 #9 for a result without a candidate (``unavailable_while_readable``):
    a §16.11 (g) refusal like A10's, so its refused records keep their bytes too (R31; SD-236)."""

    reviewed = any(r["kind"] == "REVIEW" and isinstance(r.get("target"), Mapping)
                   and ("transformation" in r["target"] or r["target"].get("integrated") == "ITEM")
                   for r in records)  # a human's unbound item-level review too (L9c-R6)
    if trial is None or not reviewed and not any(r["kind"] == "TASK_RESULT" for r in records):
        return []  # nothing here a result's conformance or A10's clauses read
    w = Workflow(trial)
    retained = memory_refusals(records, w)
    results = [r["id"] for r in records if r["kind"] == "TASK_RESULT"]
    failing = any(h.cls in ("INCOMPLETE", "DISCREPANCY") for rid in results for h in w.conformance(rid).result_only)
    if any(unavailable_while_readable(w.conformance(rid)) for rid in results):
        retained |= {r["id"] for r in records
                     if not never_lost(r) and (passing(dict(r)) or r["kind"] in PRINCIPAL_DECISIONS)}
    return [(r["id"], RETAINED if r["id"] in retained else ("CONFORMANCE_RESULT",)) for r in records
            if r["id"] in retained or failing and not never_lost(r) and (passing(dict(r)) or r["kind"] in PRINCIPAL_DECISIONS)]


__all__ = ["Legality", "PRINCIPAL_DECISIONS", "RETAINED", "Retained", "conformance_alone", "gate_refusal", "memory_refusals"]
