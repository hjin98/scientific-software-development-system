"""Identity and exact record pairing for L8n's direct human AMEND carrier."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from typing import Any

from ssds.content import jcs
from ssds.ledger.read import HUMAN_CARRIER_PREFIX, L8KN_RULESET, submits


@dataclass(frozen=True)
class HumanCarrier:
    task: str
    actor: str
    decision: str
    amendment: str
    result: str
    transformation: str
    candidate: str
    plan: str


def carrier_task(ledger_id: str, actor: str, decision: str, amendment: str, transformation: str,
                 predecessor: str) -> str:
    digest = hashlib.sha256(jcs([ledger_id, actor, decision, amendment, transformation, predecessor])).hexdigest()
    return HUMAN_CARRIER_PREFIX + digest


def carrier_pair(workflow: Any, records: list[dict], candidate: str, actor: str) -> HumanCarrier | None:
    """Resolve one unbound direct-human pair in its exact predecessor state.

    The caller owns request authentication, signed base equality and admission outcome.
    """

    state = workflow.s
    if state.h.ruleset(state.n)["system"] != L8KN_RULESET:
        return None
    results = [r for r in records if r["kind"] == "TASK_RESULT"]
    decisions = [r for r in records if r["kind"] == "COORDINATION_DECISION"]
    if len(results) != 1 or len(decisions) != 1:
        return None
    result, = results
    amendment, = decisions
    if any(r["actor_class"] != "HUMAN" or r["actor"] != actor or r["binding"] is not None
           or r["id"] in state.records for r in (result, amendment)):
        return None
    if amendment["outcome"] != "AMEND" or amendment["frame"] != "ADMITTED":
        return None
    named = amendment["target"].get("records")
    if not isinstance(named, list) or len(named) != 1:
        return None
    decision, = named
    target = result["target"]
    if not submits(target) or target["candidate"] != candidate or target.get("adopts"):
        return None
    transformation = target["transformation"]
    if result["frame"] != {"transformation": transformation} or transformation in state.submissions \
            or state.h.rebase(transformation, state.n) is not None:
        return None
    task = carrier_task(state.h.ledger_id, actor, decision, amendment["id"], transformation,
                        state.h.chain.entries[state.n].digest)
    if target["task"] != task or any(state.record(rid)["target"].get("task") == task
                                     for rid in state.of_kind("TASK_RESULT")):
        return None
    obligation = next((o for o in workflow.obligations if o.id == decision and o.kind == "COORDINATE"
                       and o.holder == "HUMAN" and o.plan is not None), None)
    if obligation is None:
        return None
    plan = state.plans.plans.get(obligation.plan)
    if plan is None or plan.objective is None:
        return None
    if not any(state.record(rid)["fields"]["objective"] ==
               {"unit": plan.objective, "rev": state.cur(plan.objective)} for rid in workflow.plan_acceptances):
        return None
    return HumanCarrier(task, actor, decision, amendment["id"], result["id"], transformation, candidate,
                        obligation.plan)
