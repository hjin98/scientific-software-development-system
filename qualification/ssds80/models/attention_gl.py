"""L8m Stage S batch 8, S-18..S-23, SSDP 7.2.1: design model.

`settled` is the semantics SD-210 to SD-216 adopted (stakeholder record item 132), with
REDIRECT refused (SD-214); `redirect_admitted` is C46's rejected pointer reading. No production
imports. Events, authenticated actors, causal routes, acting/force and retained objects
are supplied facts: this does not implement authentication, Git, S1/S2 or Admission.
The separate case module supplies expectations from the round and owner texts.
"""
from __future__ import annotations

from dataclasses import dataclass, replace

NOTIFICATIONS = frozenset({"report", "question", "escalation", "integrity", "amendment",
                           "disagreement", "delegate"})
CONDITIONS = frozenset({"no_judge", "fe", "budget", "offer_disagreement"})
CONTROLS = frozenset({"pem", "fence", "late"})
OUTCOMES = frozenset({"ACKNOWLEDGE", "ANSWER", "ACCEPT", "REJECT", "REDIRECT", "MOOT"})


@dataclass(frozen=True)
class Attention:
    kind: str
    event: str = "e1"
    onset: int = 1
    materiality: str = "MATERIAL"
    present: bool = True
    # Supplied semantic wait; an HD is never allowed to clear it.
    remedy: str = "NONE"
    settled: bool = True
    recovery_event: int | None = None


def identity(a: Attention, reading="settled") -> tuple:
    key = (a.kind, a.event, a.onset) if a.kind in CONDITIONS else (a.kind, a.event)
    return (*key, a.materiality) if reading == "materiality_rekeys" else key


@dataclass(frozen=True)
class Answer:
    id: str
    target: tuple
    outcome: str = "ACKNOWLEDGE"
    actor: str = "human-a"
    human: bool = True
    content: str | None = None
    redirect: str | None = None
    supersedes: str | None = None
    acting: bool = True
    blocked: bool = False
    revoked: bool = False
    withheld: bool = False
    superseded: bool = False
    position: int = 2


@dataclass(frozen=True)
class Route:
    id: str
    event: str
    kind: str = "COORDINATE"
    derived: bool = True
    acts_for_source: bool = True


def allowed(a: Attention, reading="settled") -> frozenset[str]:
    if a.kind in CONTROLS:
        return frozenset({"ACCEPT", "REJECT"})
    if reading == "any_outcome":
        return OUTCOMES
    if a.kind not in NOTIFICATIONS | CONDITIONS:
        return frozenset()
    result = {"ACKNOWLEDGE", "ANSWER"}
    if reading == "redirect_admitted":  # C46's pointer reading, not adopted (SD-214)
        result.add("REDIRECT")
    if a.kind not in CONDITIONS:
        result.add("MOOT")
    if a.kind == "question":
        result.remove("ACKNOWLEDGE")
    return frozenset(result)


def in_force(r: Answer, reading="settled") -> bool:
    return ((r.acting or reading == "nonacting_counts") and not r.blocked and not r.revoked
            and not r.superseded and (not r.withheld or reading == "loss_keeps_answer"))


def counted(a: Attention, history: tuple[Answer, ...], reading="settled") -> Answer | None:
    candidates = [r for r in history if r.human and r.target == identity(a, reading)
                  and r.outcome in allowed(a, reading) and in_force(r, reading)]
    # Histories are admitted records ordered by position, never request-local id ordering.
    candidates.sort(key=lambda r: r.position)
    if not candidates:
        return None
    return candidates[-1] if a.kind == "pem" or reading == "last_wins" else candidates[0]


def admit(a: Attention, r: Answer, history=(), routes=(), objects=frozenset({"answer-object"}),
          reading="settled", base_position=99, fixture_enabled=True) -> str:
    """One discriminating refusal at a time; not the production set-valued error collector.

    Inputs are already authenticated, schema-enveloped records. Closed fields below are
    the proposed outcome-dependent fields; byte grammar/secret screening stay outside.
    """
    if not fixture_enabled:
        return "SCHEMA_UNSUPPORTED"  # unchanged F1 boundary, supplied composition fact
    if not r.human:
        return "AUTH_ACTOR"
    if reading == "today_gate":
        if r.outcome not in {"ACCEPT", "REJECT"}:
            return "SCHEMA_UNSUPPORTED"
        if a.kind not in CONTROLS:
            return "OBLIGATION_NOT_DERIVED"
    # Preserve the existing NOT_SETTLED-before-target priority and SD-204 control.
    if a.kind == "fence" and not a.settled:
        return "NOT_SETTLED"
    if a.recovery_event is not None and base_position < a.recovery_event:
        return "REF_BASE"
    if r.target != identity(a, reading):
        return "OBLIGATION_NOT_DERIVED"
    old = counted(a, history, reading)
    if r.supersedes:
        if (a.kind in CONTROLS or reading == "no_supersession" or old is None
                or old.id != r.supersedes
                or (old.actor != r.actor and reading != "foreign_supersession")):
            return "AUTH_SUPERSEDES"
    elif old is not None and a.kind != "pem":
        return "OBLIGATION_ANSWERED"
    if not a.present and not r.supersedes and a.kind != "pem":
        return "OBLIGATION_NOT_DERIVED"
    if r.outcome not in allowed(a, reading):
        return "SCHEMA_UNSUPPORTED" if a.kind in CONTROLS else "OBLIGATION_OUTCOME_INVALID"
    needs_content = r.outcome == "ANSWER" or (r.outcome == "REDIRECT" and reading == "redirect_admitted")
    if reading != "contentless_answer":
        if needs_content != (r.content is not None) or (r.outcome == "REDIRECT") != (r.redirect is not None):
            return "SCHEMA_RECORD"
        if needs_content and r.content not in objects:
            return "REF_OBJECT"
    if r.outcome == "REDIRECT":  # reachable only under redirect_admitted
        if not any(t.id == r.redirect and t.event == a.event and t.derived and t.acts_for_source
                   and t.kind in {"COORDINATE", "ADJUDICATE", "ADJUDICATE_DISAGREEMENT"} for t in routes):
            return "REF_TARGET"
    return "ADMIT"


def request(attentions, records, histories=None, routes=(), reading="settled") -> str:
    """C47: an explicit batch is atomic for HDs; never models unrelated never-lost salvage."""
    targets = [r.target for r in records]
    if len(targets) != len(set(targets)) and reading != "record_order":
        return "OBLIGATION_RESULT_DUPLICATE"
    for r in records:
        a = next((a for a in attentions if identity(a) == r.target), None)
        if a is None:
            return "OBLIGATION_NOT_DERIVED"
        code = admit(a, r, (histories or {}).get(r.target, ()), routes, reading=reading)
        if code != "ADMIT":
            return code
    return "ADMIT"


def view(a: Attention, history=(), reading="settled", adjudicated=False) -> tuple:
    """(visible, answer readiness, underlying remedy, counted record)."""
    if not a.present:
        return (False, "ABSENT", a.remedy, None)
    r = counted(a, history, reading)
    if adjudicated and reading == "adjudication_closes_all":
        return (False, "CLOSED", a.remedy, None)
    if r is None:
        return (True, "READY", a.remedy, None)
    if a.kind in CONDITIONS and reading not in {"permanent_close", "answer_repairs"}:
        return (True, "READY" if reading == "repeat_prompt" else "WAITING", a.remedy, r.id)
    return (False, "CLOSED", "NONE" if reading == "answer_repairs" else a.remedy, r.id)


def escalation(origin: str, reading="settled", human_answer=False) -> tuple:
    """(realization, originating/successor coordination still owed, human-held successor).

    The item-held route is already held; ESCALATE does not advance it. S-1 advances
    to a held successor. Other event decisions answer once. HD never answers COORDINATE.
    """
    if origin == "pem_update":
        return ("REFUSED_OUTCOME", True, False)
    held = origin == "realign"
    if reading == "all_held":
        held = True
    if reading == "all_attention":
        held = False
    if held:
        return ("HELD", True, True)
    owed = origin in {"item", "item_held", "late_revert", "reapply"}
    if reading == "human_answers_item" and human_answer:
        owed = False
    if reading == "advisory_reopens" and origin == "newer_external" and human_answer:
        owed = True
    return ("ATTENTION", owed, origin == "item_held")


def resume(required: frozenset[str], resolved: frozenset[str], eligible=True, reading="settled") -> bool:
    # The caller names decisions of every blocking report, plus a redirect destination.
    return eligible and (bool(resolved) if reading == "any_answer_resumes" else required <= resolved)


def intake(*, exists=True, answerable=True, classifications=False, disposition=False,
           iterations=0, budget=3, answered=False, reading="settled") -> tuple:
    """(investigator readiness, attention state). R145 discharge before budget; S-3 F-e."""
    if not exists:
        return ("ABSENT", "ABSENT")
    if classifications or disposition:
        return ("ANSWERED", "ABSENT")
    if reading == "today_intake" and (not answerable or iterations >= budget):
        return ("WAITING", "ABSENT")
    if not answerable:
        return ("WAITING", "WAITING" if answered else "READY")
    if reading == "reset_budget" and answered:
        iterations = 0
    if iterations >= budget:
        return ("WAITING", "WAITING" if answered else "READY")
    return ("READY", "ABSENT")


def episode(onsets: tuple[bool, ...], reading="settled") -> int | None:
    """First position of the current uninterrupted condition occurrence (C48)."""
    start = None
    first = None
    for pos, holds in enumerate(onsets, 1):
        if holds and start is None:
            start = pos
            if first is None:
                first = pos
        if not holds:
            start = None
    return first if reading == "reuse_episode" and start is not None else start


def loss(history: tuple[Answer, ...], through: int) -> tuple[Answer, ...]:
    return tuple(replace(r, withheld=True) if r.position <= through else r for r in history)
