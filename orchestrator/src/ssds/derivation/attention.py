"""Human answers to human attention on ``ssds-rules/3`` (gate-lift plan §4.10 L8m, readings R181-R192; Manual §§3.4,
5.2-5.3, 5.10 (f)/(h)(4), 10.3, 15.2-15.6, 16.8; the Stage S round's batch 8, SD-210 to SD-218).

The one owner, for one derived state, of:
- the activation predicate (R181): the state's ruleset system is ``ssds-rules/3`` or its 7a successor ``/4``;
- each derived ``HUMAN_ATTENTION``'s kind, read from its typed target (R182), and the three control families
  (``pem.unavailable``, a fence, ``LATE_PUBLICATION``), which keep their own rules (R30, R81-R84, SD-204);
- S-19's table: the outcomes each kind allows and what each does (SD-210, SD-214: ``REDIRECT`` refused);
- the counted answer (R184: the first in-force candidate; an equal-position tie conflicts; only the counted answer's
  author corrects it, by one exact supersession, which outlives the replacement);
- a condition's onset (R183, SD-216): the least position from which the condition held without interruption, read
  from facts that never contain an onset-bearing attention;
- the persisting conditions (R188, SD-213): no eligible judge, F-e, a spent ``INTAKE`` budget and an unowned offer
  disagreement, derived while their condition holds, ``READY`` before an answer and ``WAITING`` on their remedy after;
- display materiality, outside every new attention identity (R183, SD-216);
- the classification Admission reads at the held head (R186), and the resumption predicate (R189, SD-212, SD-218).

``Reports``, ``Workflow``, ``Briefing``, ``Legality``, ``authorize``, ``render`` and the Dispatcher's journal read it;
no second copy of the table exists. Under ``ssds-rules/1`` and ``/2`` nothing here is consulted and every derived
identity, readiness and code stays as at the baseline.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any, Mapping

from ssds.ledger.read import JOINT_FIXTURE_SYSTEMS

from .obligations import HUMAN_ATTENTION

# -- the kinds (R182) ---------------------------------------------------------------------------------------------

QUESTION = "REPORT_QUESTION"
NOTIFICATION = "REPORT_NOTIFICATION"
ESCALATION = "ESCALATION"
INTEGRITY = "INTEGRITY_FLOOR"
AMENDMENT = "PLAN_AMENDMENT"
DISAGREEMENT = "DISAGREEMENT_FLOOR"
DELEGATE = "DELEGATE_FLOOR"
NO_JUDGE = "NO_ELIGIBLE_JUDGE"
FE = "F_E"
BUDGET = "SPENT_BUDGET"
OFFER = "UNOWNED_OFFER"
#: ``pem.unavailable``, a fence and ``LATE_PUBLICATION``: their existing readers and rules on every system.
CONTROL = "CONTROL"

NOTIFICATION_KINDS = frozenset({QUESTION, NOTIFICATION, ESCALATION, INTEGRITY, AMENDMENT, DISAGREEMENT, DELEGATE})
CONDITION_KINDS = frozenset({NO_JUDGE, FE, BUDGET, OFFER})
NINE_KINDS = NOTIFICATION_KINDS | CONDITION_KINDS

#: The intake conditions' reasons, in their attention's ``params`` (R183).
FE_REASON, BUDGET_REASON = "F-e", "budget"

# -- S-19's table (SD-210, SD-214) ----------------------------------------------------------------------------------

_NOTICE = frozenset({"ACKNOWLEDGE", "ANSWER", "MOOT"})
_CONDITION = frozenset({"ACKNOWLEDGE", "ANSWER"})
#: The outcomes each kind allows. Every other outcome is ``OBLIGATION_OUTCOME_INVALID``: ``ACCEPT``, ``REJECT`` and
#: ``REDIRECT`` always (SD-214), ``ACKNOWLEDGE`` on a question (it does not answer it), ``MOOT`` on a condition (it
#: cannot assert that a still-derived condition has vanished).
OUTCOMES: Mapping[str, frozenset[str]] = {
    QUESTION: frozenset({"ANSWER", "MOOT"}),
    NOTIFICATION: _NOTICE, ESCALATION: _NOTICE, INTEGRITY: _NOTICE, AMENDMENT: _NOTICE, DISAGREEMENT: _NOTICE,
    DELEGATE: _NOTICE,
    NO_JUDGE: _CONDITION, FE: _CONDITION, BUDGET: _CONDITION, OFFER: _CONDITION,
}
#: The one outcome whose record carries ``fields.content_ref`` (SD-211); every other outcome omits it.
CONTENT_OUTCOME = "ANSWER"

#: What each outcome records (S-19's A, Q and M cells; W for a condition).
_OUTCOME_MEANING = {
    "ACKNOWLEDGE": "records that the human has seen this event",
    "ANSWER": "records the human's answer, by reference to its content object (fields.content_ref, required)",
    "MOOT": "records the human's judgment that this event needs no further attention",
}
#: What an answer leaves unchanged, per kind (S-19's "what effects do not follow"; R187).
UNCHANGED = {
    QUESTION: "the report's COORDINATE, if it is routed one, is unchanged",
    NOTIFICATION: "the report's COORDINATE, a challenge's ADJUDICATE and any freeze are unchanged",
    ESCALATION: "the originating decision's counted answer and any item or realignment chain are unchanged",
    INTEGRITY: "INTEGRITY and Phase H recovery remain",
    AMENDMENT: "PLAN_ACCEPT and issuability remain; no plan revision is accepted, rejected or amended",
    DISAGREEMENT: "the failure, its veto and its disposition routes remain",
    DELEGATE: "the material finding remains",
    NO_JUDGE: "the underlying obligation's WAITING ('no eligible judge',) and its veto are unchanged",
    FE: "the investigator step stays WAITING: nothing can classify or dispose the object (F-e)",
    BUDGET: "the iteration count is not reset and no task is granted",
    OFFER: "no owner is assigned, no ABSORB is made to stand and no adverse disposition is lifted",
}
#: A condition's remedy, the thing its WAITING names (R188; S-21).
REMEDY = {
    NO_JUDGE: "an eligible judge under Manual §5.10, or the work legitimately changed or withdrawn",
    FE: "ordinary realignment or the end of the intake object",
    BUDGET: "a standing classification or disposition, or a legitimate rise in the policy budget",
    OFFER: "the standing pair ending through its existing routes",
}
#: Display materiality of the kinds whose source fixes none (R183): a missing route is MATERIAL, as the no-judge
#: attention's was at the baseline; the offer disagreement keeps the baseline's inspector default, CRITICAL. A D4 choice.
CONDITION_MATERIALITY = {NO_JUDGE: "MATERIAL", FE: "MATERIAL", BUDGET: "MATERIAL", OFFER: "CRITICAL"}


def active(state: Any) -> bool:
    """R181's one predicate: the evaluated state's ruleset system is /3 or /4 (7a-R1)."""

    return state.h.ruleset(state.n)["system"] in JOINT_FIXTURE_SYSTEMS


def control_target(target: Any) -> bool:
    """A control family's target (R182): ``{pem: unavailable, obligation}``, ``{fence}`` or a ``LATE_PUBLICATION``
    floor."""

    if not isinstance(target, Mapping):
        return False
    keys = set(target)
    if keys == {"pem", "obligation"}:
        return target["pem"] == "unavailable"
    if keys == {"fence"}:
        return True
    return keys == {"floor"} and str(target["floor"]).startswith("integrity:LATE_PUBLICATION:")


def kind_of(o: Any, state: Any) -> str | None:
    """The kind of a ``HUMAN_ATTENTION`` from its typed target, never from prose (R182); ``CONTROL`` for a control
    family; None for any other shape, which nothing answers (it fails closed, R186)."""

    if getattr(o, "kind", None) != "HUMAN_ATTENTION":
        return None
    target = o.target
    if not isinstance(target, Mapping):
        return None
    if control_target(target):
        return CONTROL
    keys = set(target)
    if keys == {"report"}:
        rid = target["report"]
        if rid not in state.records:
            return None
        return QUESTION if state.record(rid)["kind"] == "HUMAN_QUESTION" else NOTIFICATION
    if keys == {"escalated"}:
        return ESCALATION
    if keys == {"waiting"}:
        return NO_JUDGE
    if keys == {"offer", "adverse", "vetoes"}:
        return OFFER
    if keys == {"intake"}:
        reason = o.params.get("reason")
        return FE if reason == FE_REASON else BUDGET if reason == BUDGET_REASON else None
    if keys == {"floor"} and isinstance(target["floor"], str):
        floor = target["floor"]
        if floor.startswith("integrity:"):
            return INTEGRITY
        if floor.startswith(("objective:", "criteria:")):
            return AMENDMENT
        if floor.startswith("disagreement:"):
            return DISAGREEMENT
        if floor.startswith("delegate:"):
            return DELEGATE
    return None


def admissible_fields(record: Mapping[str, Any]) -> bool:
    """SD-211: ``fields.content_ref`` is present exactly when the outcome is ``ANSWER``."""

    fields = record.get("fields") if isinstance(record.get("fields"), Mapping) else {}
    return ("content_ref" in fields) == (record.get("outcome") == CONTENT_OUTCOME)


def content_ref_problems(record: Any, rules3: bool) -> list[str]:
    """R185's step-1 refusals of a ``HUMAN_DECISION``, given the ``/3`` activation Admission supplies: under ``/1``
    and ``/2`` a ``content_ref`` member is ``SCHEMA_RECORD``, as any extra member is; under ``/3`` ``ANSWER`` requires
    it and every other outcome omits it, the control families' included."""

    if not isinstance(record, Mapping) or record.get("kind") != "HUMAN_DECISION":
        return []
    fields = record.get("fields") if isinstance(record.get("fields"), Mapping) else {}
    if not rules3:
        return ["SCHEMA_RECORD"] if "content_ref" in fields else []
    return [] if admissible_fields(record) else ["SCHEMA_RECORD"]


@dataclass(frozen=True)
class AnswerState:
    """An attention's counted answer (R184): the record that counts, or the equal-position conflict."""

    counted: str | None = None
    conflict: tuple[str, ...] = ()

    @property
    def answered(self) -> bool:
        return self.counted is not None or bool(self.conflict)


@dataclass(frozen=True)
class Classification:
    """R186: every ``/3`` human decision's target, classified once at the held head. ``control`` holds the control
    families' attentions from their owners, derived, answered or ended; ``attentions`` the nine-kind attentions an
    answer may name (derived now, or answered notifications enumerated from their retained source events), each
    with its kind and obligation."""

    control: frozenset[str]
    attentions: Mapping[str, tuple[str, Any]] = field(default_factory=dict)

    def is_control(self, attention: Any) -> bool:
        return attention in self.control


class Attentions:
    """The attention owner of one derived state (one ``Workflow``)."""

    def __init__(self, workflow: Any) -> None:
        self.w = workflow
        self.s = workflow.s

    @staticmethod
    def of(workflow: Any) -> "Attentions":
        cache = workflow.__dict__
        if "_attention_owner" not in cache:
            cache["_attention_owner"] = Attentions(workflow)
        return cache["_attention_owner"]

    @staticmethod
    def at(history: Any, position: int) -> "Attentions":
        from .workflow import Workflow

        return Attentions.of(Workflow.historical(history, position))

    @property
    def active(self) -> bool:
        return active(self.s)

    def kind(self, o: Any) -> str | None:
        return kind_of(o, self.s)

    # -- display materiality (R183) -----------------------------------------------------------------------------

    def note(self, o: Any, materiality: str) -> None:
        """Record an attention's display materiality, kept outside its identity: the one home every reader reads."""

        self.w.__dict__.setdefault("_attention_display", {})[o.id] = materiality

    def materiality(self, o: Any) -> str:
        """An attention's display materiality: its params' under ``/1`` and ``/2`` and for a control family, else the
        derivation's record of it (R183, R191)."""

        if "materiality" in o.params:
            return o.params["materiality"]
        self.w.obligations  # noqa: B018 - the derivation records it
        found = self.w.__dict__.get("_attention_display", {}).get(o.id)
        if found is not None:
            return found
        kind = self.kind(o)
        return CONDITION_MATERIALITY.get(kind, "CRITICAL")

    # -- counting (R184) ----------------------------------------------------------------------------------------

    def _decisions(self) -> dict[str, list[str]]:
        cache = self.__dict__
        if "_by_target" not in cache:
            out: dict[str, list[str]] = {}
            for rid in self.s.of_kind("HUMAN_DECISION"):
                target = self.s.record(rid)["target"]
                if isinstance(target, Mapping) and isinstance(target.get("obligation"), str):
                    out.setdefault(target["obligation"], []).append(rid)
            cache["_by_target"] = {k: sorted(v, key=lambda r: (self.s.position_of(r), r)) for k, v in out.items()}
        return cache["_by_target"]

    def answer(self, o: Any) -> AnswerState:
        kind = self.kind(o)
        return self.count(o.id, kind) if kind in NINE_KINDS else AnswerState()

    def count(self, attention: str, kind: str) -> AnswerState:
        """R184's counted answer of ``attention`` of ``kind`` in this state."""

        cache = self.__dict__.setdefault("_counts", {})
        key = (attention, kind)
        if key not in cache:
            cache[key] = self._count(attention, kind)
        return cache[key]

    def _count(self, attention: str, kind: str) -> AnswerState:
        s = self.s
        allowed = OUTCOMES[kind]
        candidates = []
        for h in self._decisions().get(attention, ()):
            record = s.record(h)
            if record["actor_class"] != "HUMAN" or not s.acts(h):
                continue  # acting is Manual §5.2's (State.acts): an integrated enactment's frame acts
            if s.status1(h) in ("REVOKED", "BLOCKED") or not s.cont(h):
                continue  # revoked, blocked, or withheld by a loss boundary
            if record["outcome"] not in allowed or not admissible_fields(record):
                continue
            if any(self.authorized(c, attention, kind) for c in s.supersessions.get(h, ())):
                continue  # superseded by an authorized correction, whatever later happens to the replacement
            candidates.append((s.position_of(h), h))
        if not candidates:
            return AnswerState()
        first = min(p for p, _ in candidates)
        earliest = tuple(sorted(h for p, h in candidates if p == first))
        if len(earliest) > 1:
            return AnswerState(None, earliest)  # fail closed: record-id order never chooses a human decision
        return AnswerState(earliest[0])

    def authorized(self, c: str, attention: str, kind: str) -> bool:
        """R184's authorized correction: ``c`` acts, names exactly one record in ``supersedes``, the answer that counted
        at ``c``'s own position (the state before its entry), with the same actor and target."""

        s = self.s
        record = s.record(c)
        if record["kind"] != "HUMAN_DECISION" or record["target"] != {"obligation": attention} or not s.acts(c):
            return False
        named = list(record.get("supersedes") or [])
        if len(named) != 1 or named[0] not in s.records:
            return False
        old = s.record(named[0])
        if old["kind"] != "HUMAN_DECISION" or old["actor"] != record["actor"] or old["target"] != record["target"]:
            return False
        position = s.position_of(c)
        if position <= 0:
            return False
        return Attentions.at(s.h, position - 1).count(attention, kind).counted == named[0]

    # -- conditions and onset (R183, R188) ----------------------------------------------------------------------

    def conditions(self, base: list[Any]) -> list[Any]:
        """The persisting condition attentions of this state (R188), derived outside ``base_obligations`` (R183), each
        while its condition holds, keyed with its onset."""

        out = []
        for o in base:
            if self.w.judged(o) and "no eligible judge" in self.w.readiness(o).waiting_on:
                target = {"waiting": o.id}
                out.append(self._condition(NO_JUDGE, target, {}, plan=o.plan,
                                           detail=f"{o.kind} waits on a missing judge"))
        if self.s.frame is None:
            for step in base:
                if step.kind != "INTAKE" or step.params.get("step") == "dispose" or self.w.intake_discharged(step):
                    continue
                reason = self.w.intake_condition(step)
                if reason is None:
                    continue
                detail = ("nothing can classify or dispose the intake object (F-e)" if reason == FE_REASON else
                          "the intake object's investigation budget is spent")
                out.append(self._condition(FE if reason == FE_REASON else BUDGET, {"intake": step.id},
                                           {"reason": reason}, plan=None, detail=detail))
            for offer, adverse, vetoes in self.w.offer_triples():
                out.append(self._condition(OFFER, {"offer": offer, "adverse": adverse, "vetoes": vetoes}, {},
                                           plan=None, detail="unowned offer disposition disagreement"))
        return out

    def _condition(self, kind: str, target: dict[str, Any], params: dict[str, Any], *, plan: str | None,
                   detail: str) -> Any:
        from .workflow import HUMAN, make

        o = make(HUMAN_ATTENTION, target, {**params, "onset": self.onset(kind, target, params.get("reason"))},
                 holder=HUMAN, plan=plan, detail=detail)
        self.note(o, CONDITION_MATERIALITY[kind])
        return o

    def holds(self, kind: str, target: Mapping[str, Any], reason: str | None, position: int) -> bool:
        """Whether the condition holds at admitted ``position``, read from facts that never contain an onset-bearing
        attention (R183): the base obligations, the underlying readiness, the intake and disposition queries. The
        step's or obligation's existence is part of the condition."""

        from .workflow import Workflow

        w = Workflow.historical(self.s.h, position)
        if kind == NO_JUDGE:
            o = next((x for x in w.base_obligations if x.id == target["waiting"]), None)
            return o is not None and w.judged(o) and "no eligible judge" in w.readiness(o).waiting_on
        if kind in (FE, BUDGET):
            if w.s.frame is not None:
                return False
            step = next((x for x in w._intake_obligations() if x.id == target["intake"]), None)
            return step is not None and not w.intake_discharged(step) and w.intake_condition(step) == reason
        if kind == OFFER:
            return (target["offer"], target["adverse"], target["vetoes"]) in set(w.offer_triples())
        return False

    def onset(self, kind: str, target: Mapping[str, Any], reason: str | None = None) -> int:
        """R183: the least position ``k`` such that the condition holds at every position from ``k`` to the evaluated
        one, which holds here. A pure historical derivation, reused through the history's cache where it is warm."""

        s = self.s
        key = (kind, json.dumps(target, sort_keys=True), reason)
        cache = s.h.__dict__.setdefault("_attention_onsets", {})
        k, visited, found = s.n, [], None
        j = s.n - 1
        while j >= 0:
            if (key, j) in cache:
                found = cache[(key, j)]
                break
            if not self.holds(kind, target, reason, j):
                break
            visited.append(j)
            k = j
            j -= 1
        onset = found if found is not None else k
        for p in visited:
            cache[(key, p)] = onset
        return onset

    # -- readiness (R187, R188) ---------------------------------------------------------------------------------

    def waits(self, o: Any) -> list[str] | None:
        """A nine-kind attention's waits on ``/3``: a conflict waits; a condition answered waits on its remedy, naming
        the answer; otherwise ready. None for any other obligation."""

        kind = self.kind(o)
        if kind not in NINE_KINDS:
            return None
        state = self.answer(o)
        if state.conflict:
            return [f"conflicting answers {', '.join(state.conflict)}"]
        if kind in CONDITION_KINDS and state.counted is not None:
            outcome = self.s.record(state.counted)["outcome"]
            return [f"answered by {state.counted} ({outcome}); still waits on {REMEDY[kind]}"]
        return []

    def open_notification(self, o: Any) -> bool:
        """A notification is derived until its counted answer (R187); a conflicted one stays, waiting."""

        kind = self.kind(o)
        return kind not in NOTIFICATION_KINDS or self.count(o.id, kind).counted is None

    # -- the inspector's text (R190) ----------------------------------------------------------------------------

    def outcomes_text(self, o: Any) -> str:
        kind = self.kind(o)
        lines = []
        for outcome in ("ACKNOWLEDGE", "ANSWER", "MOOT"):
            if outcome not in OUTCOMES[kind]:
                continue
            effect = (f"the attention stays visible, WAITING on {REMEDY[kind]}" if kind in CONDITION_KINDS
                      else "closes only this attention")
            lines.append(f"{outcome} {_OUTCOME_MEANING[outcome]}; {effect}")
        return ("HUMAN_DECISION by an authenticated human (A8): " + "; ".join(lines) + f". {UNCHANGED[kind]}. ANSWER "
                "requires fields.content_ref; ACCEPT, REJECT and REDIRECT are refused")

    def view(self, o: Any) -> dict[str, Any]:
        """The answer state an inspector entry shows (R190): the counted answer, whether it is in force, its content
        digest and whether that object is retained, or the conflict; a condition's remedy and onset."""

        kind = self.kind(o)
        out: dict[str, Any] = {"attention_kind": kind, "allowed_outcomes": sorted(OUTCOMES[kind])}
        state = self.answer(o)
        if state.conflict:
            out["conflict"] = list(state.conflict)
        elif state.counted is not None:
            record = self.s.record(state.counted)
            fields = record.get("fields") or {}
            answer = {"record": state.counted, "actor": record["actor"], "outcome": record["outcome"], "in_force": True}
            ref = fields.get("content_ref")
            if isinstance(ref, Mapping):
                answer["content"] = {"digest": ref.get("digest"), "retained": self._retained(ref.get("digest"))}
            out["answer"] = answer
        if kind in CONDITION_KINDS:
            out["remedy"] = REMEDY[kind]
            out["onset"] = o.params.get("onset")
        return out

    def _retained(self, digest: Any) -> bool:
        h = self.s.h
        return any(digest in e.objects for e in h.chain.entries[: self.s.n + 1])

    # -- Admission's classification (R186) ----------------------------------------------------------------------

    def classification(self) -> Classification:
        """Every target a ``/3`` human decision may name, classified at this (held) head once per request."""

        from .reports import Reports

        reports = Reports(self.w)
        control = {reports.fence_attention(n).id for n in self.s.fences}
        control |= {reports.late_attention(n).id for n in reports._late}
        control |= self._pem_family()
        attentions: dict[str, tuple[str, Any]] = {}
        for o in self.w.obligations:
            kind = self.kind(o)
            if kind in NINE_KINDS and o.id not in control:
                attentions[o.id] = (kind, o)
        for attention, decisions in self._decisions().items():
            if attention in attentions or attention in control:
                continue
            found = self.historical_notification(attention, decisions[0])
            if found is not None and self.count(attention, found[0]).answered:
                # an answered notification (counted, or conflicted), from its retained source event
                attentions[attention] = found
        return Classification(frozenset(control), attentions)

    def historical_notification(self, attention: str, first: str) -> tuple[str, Any] | None:
        """R186: the notification ``attention`` named by the human decisions here, enumerated historically from its
        retained source event: the notification the derivation built in the state the first decision naming it was
        admitted against (its position - 1), whatever has happened to it since (a withdrawal or reclassification of a
        non-floor report, an integrity finding gone). None when no notification of that id was built there."""

        position = self.s.position_of(first)
        if position <= 0:
            return None
        earlier = Attentions.at(self.s.h, position - 1)
        o = earlier.notification_map().get(attention)
        if o is None:
            return None
        kind = earlier.kind(o)
        return (kind, o) if kind in NOTIFICATION_KINDS else None

    def notification_map(self) -> dict[str, Any]:
        """Every notification attention the derivation built here, answered or not (``Reports``' record of them)."""

        self.w.obligations  # noqa: B018 - Reports records each as it builds it
        return dict(self.w.__dict__.get("_notifications", {}))

    def _pem_family(self) -> set[str]:
        """Every ``pem.unavailable`` attention any admitted result has raised, answered or not (R186): the
        construction of ``Reports.unavailable`` applied to every admitted route-2 uncertainty, not only each
        obligation's last."""

        from .workflow import HUMAN, make

        if self.s.pem.named is None:
            return set()
        out = set()
        for rid in self.s.of_kind("TASK_RESULT"):
            obligation = (self.s.record(rid).get("binding") or {}).get("obligation")
            if not isinstance(obligation, str):
                continue
            c = self.w.conformance(rid)
            if c.uncertainty is None or c.route != 2:
                continue
            out.add(make(HUMAN_ATTENTION, {"pem": "unavailable", "obligation": obligation},
                         {"cause": c.uncertainty[1]}, holder=HUMAN).id)
        return out

    def answer_codes(self, record: Mapping[str, Any], classified: Classification) -> set[str]:
        """R186's nine-kind codes for a ``/3`` human decision whose target is not a control family."""

        attention = (record.get("target") or {}).get("obligation")
        entry = classified.attentions.get(attention)
        if entry is None:
            return {"OBLIGATION_NOT_DERIVED"}  # unknown, other-shaped, never derived, or a condition not derived now
        kind, _ = entry
        codes: set[str] = set()
        if record.get("outcome") not in OUTCOMES[kind]:
            codes.add("OBLIGATION_OUTCOME_INVALID")
        state = self.count(attention, kind)
        named = list(record.get("supersedes") or [])
        correction = bool(named) and not state.conflict and len(named) == 1 and named[0] == state.counted \
            and self.s.record(state.counted)["actor"] == record.get("actor")
        if named and not correction:
            codes.add("AUTH_SUPERSEDES")
        if state.answered and not correction:
            codes.add("OBLIGATION_ANSWERED")
        return codes


# -- resumption (R189; SD-212, SD-218) and suspension (L9e) ---------------------------------------------------------

def _r189_blocks(record: Mapping[str, Any]) -> bool:
    """R189's blocking report, as SD-219 and SD-233 (C59, answer A) fixed it: ``fields.blocking`` true, a ``BLOCKER``
    whatever its flag (Manual §15.1's table), or a ``CHALLENGE`` whose ``fields.serious`` is true, whatever its flag (a
    Serious Challenge always blocks, §15.1). The one predicate ``resumption_blockers`` and the ``/3`` trigger both read
    (L9e-R3); on a ``BLOCKER`` the ``blocking`` flag is inert, which L10 discloses."""

    fields = record.get("fields") or {}
    return fields.get("blocking") is True or record["kind"] == "BLOCKER" \
        or (record["kind"] == "CHALLENGE" and fields.get("serious") is True)


def _f67_blocks(record: Mapping[str, Any]) -> bool:
    """F67's "A ``BLOCKER`` suspends a task", on ``/1`` and ``/2``: the kind, whatever its flag (R193; L9e-R3)."""

    return record["kind"] == "BLOCKER"


def _bound(s: Any, task: str, blocks: Any) -> list[str]:
    """The acting report and challenge records bound to ``task`` (``binding.task``) that ``blocks`` selects, in record
    order: the one selection the trigger and the resume gate share, so the two never disagree (L9e-R3)."""

    from .reports import REPORT_KINDS

    return [r for r in s.records if s.record(r)["kind"] in REPORT_KINDS and s.acts(r) and blocks(s.record(r))
            and ((s.record(r).get("binding") or {}).get("task") == task)]


def blocking_reports(workflow: Any, task: str) -> tuple[str, ...]:
    """The blocking reports of ``task`` (Manual §15.3's "any blocking report"; gate-lift plan R193; L9e-R3): its
    acting bound records that suspend it. On ``ssds-rules/3`` (R181's predicate) R189's set (``_r189_blocks``,
    SD-219, SD-233); on ``/1`` and ``/2`` every ``BLOCKER``, whatever its flag (F67)."""

    s = workflow.s
    return tuple(_bound(s, task, _r189_blocks if active(s) else _f67_blocks))


def resumption_waits(workflow: Any, task: str) -> tuple[str, ...]:
    """What a suspended ``task`` still waits on before it may resume (R193's resume condition on each system;
    L9e-R4). On ``ssds-rules/3``: ``resumption_blockers``, unchanged (R189, SD-212, SD-219). On ``/1`` and ``/2``: for
    each ``BLOCKER`` in ``blocking_reports``, its ``COORDINATE`` keyed ``{report: r}`` while still derived: F67's
    "resumed by identity once its coordination decision is admitted", read as that obligation closed by a resolving
    record in force (Manual §15.2). The report's attention and an escalation attention are not in the ``/1`` set:
    no record on ``/1`` or ``/2`` can answer them (R30, R82)."""

    s = workflow.s
    if active(s):
        return resumption_blockers(workflow, task)
    reports = set(blocking_reports(workflow, task))
    if not reports:
        return ()
    return tuple(sorted(o.id for o in workflow.obligations
                        if o.kind == "COORDINATE" and set(o.target) == {"report"} and o.target["report"] in reports))


def resumption_blockers(workflow: Any, task: str) -> tuple[str, ...]:
    """The decisions a suspended task ``task`` still waits on: for each of its blocking reports (a report or challenge
    record whose binding names ``task`` and whose ``fields.blocking`` is true, a ``BLOCKER`` whatever its flag (SD-233),
    or a ``CHALLENGE`` whose binding names it and whose ``fields.serious`` is true, whatever its flag: a Serious
    Challenge always blocks, Manual §15.1, SD-219),
    the obligations ``Reports.obligations``
    keys on it (its attention, and its ``COORDINATE`` when routed one), its challenge's ``ADJUDICATE`` (``Workflow``'s
    challenge obligations), and the escalation attention of every ``ESCALATE`` naming it, those still derived. A task
    may resume only when none remains, across all of its blocking reports. System-independent; its selection is
    ``_r189_blocks``, which the ``/3`` trigger shares (L9e-R3)."""

    from .reports import Reports

    s = workflow.s
    blocking = _bound(s, task, _r189_blocks)
    if not blocking:
        return ()
    derived = {o.id for o in workflow.obligations}
    routed = Reports(workflow).obligations
    challenged = workflow._challenge_obligations()
    out = set()
    for r in blocking:
        escalations = {e for e in s.of_kind("COORDINATION_DECISION") if s.record(e)["outcome"] == "ESCALATE"
                       and r in ((s.record(e)["target"] or {}).get("records") or [])}
        for o in routed:
            if o.target == {"report": r} or (set(o.target) == {"escalated"} and o.target["escalated"] in escalations):
                out.add(o.id)
        for o in challenged:
            if o.target == {"record": r}:
                out.add(o.id)
    return tuple(sorted(out & derived))


__all__ = ["AnswerState", "Attentions", "BUDGET", "CONDITION_KINDS", "CONTROL", "Classification", "DELEGATE",
           "DISAGREEMENT", "ESCALATION", "FE", "INTEGRITY", "NINE_KINDS", "NOTIFICATION", "NOTIFICATION_KINDS",
           "NO_JUDGE", "OFFER", "OUTCOMES", "QUESTION", "active", "admissible_fields", "content_ref_problems",
           "blocking_reports", "control_target", "kind_of", "resumption_blockers", "resumption_waits"]
