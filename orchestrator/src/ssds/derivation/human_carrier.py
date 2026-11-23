"""Identity and exact record pairing for L8n's direct human AMEND carrier."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from typing import Any

from ssds.content import jcs
from ssds.ledger.read import HUMAN_CARRIER_PREFIX, JOINT_FIXTURE_SYSTEMS, submits, transformation_id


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
    obligation: Any


def carrier_task(ledger_id: str, actor: str, decision: str, amendment: str, transformation: str,
                 predecessor: str) -> str:
    digest = hashlib.sha256(jcs([ledger_id, actor, decision, amendment, transformation, predecessor])).hexdigest()
    return HUMAN_CARRIER_PREFIX + digest


def requests_human_carrier(records: list[dict]) -> bool:
    """The reserved /3 lane is selected by a direct human's submitting result."""

    return any(r["kind"] == "TASK_RESULT" and r["actor_class"] == "HUMAN" and r["binding"] is None
               and submits(r["target"]) and r["target"]["task"].startswith(HUMAN_CARRIER_PREFIX)
               for r in records)


def carrier_pair(workflow: Any, records: list[dict], candidate: str, actor: str) -> HumanCarrier | None:
    """Resolve one unbound direct-human pair in its exact predecessor state.

    The caller owns request authentication, signed base equality and admission outcome.
    """

    state = workflow.s
    if state.h.ruleset(state.n)["system"] not in JOINT_FIXTURE_SYSTEMS:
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
    if obligation is None or workflow.readiness(obligation).state != "READY":
        return None
    plan = state.plans.plans.get(obligation.plan)
    if plan is None or plan.objective is None:
        return None
    if not any(state.record(rid)["fields"]["objective"] ==
               {"unit": plan.objective, "rev": state.cur(plan.objective)} for rid in workflow.plan_acceptances):
        return None
    return HumanCarrier(task, actor, decision, amendment["id"], result["id"], transformation, candidate,
                        obligation.plan, obligation)


def admitted_carrier(history: Any, position: int) -> HumanCarrier | None:
    """Reconstruct a carrier from its admitted pair and immutable predecessor.

    Use the exact integration owner to identify final Y. A records-only entry,
    including the internal one-request pretrial, cannot establish a pair here.
    """

    if position <= 0 or history.ruleset(position - 1)["system"] not in JOINT_FIXTURE_SYSTEMS:
        return None
    entry = history.chain.entries[position]
    admission = entry.entry["admission"]
    if admission is None or admission["decision"] != "ACCEPT" or not admission.get("integrates"):
        return None
    results = [r for r in entry.records if r["kind"] == "TASK_RESULT"
               and r["actor_class"] == "HUMAN" and r["binding"] is None and submits(r["target"])
               and r["target"]["task"].startswith(HUMAN_CARRIER_PREFIX)]
    if len(results) != 1:
        return None
    result, = results
    from .frames import Transformation
    from .icommit import icommit_spec
    from .workflow import Workflow

    before = Workflow.historical(history, position - 1)
    target = result["target"]
    pair = carrier_pair(before, list(entry.records), target["candidate"], result["actor"])
    if pair is None:
        return None
    x = Transformation(pair.transformation, target["base"], target["candidate"])
    base = admission["base_commit"]
    effect = icommit_spec(x, base, history.trees, history.manifest_path, history.ledger_id)
    if effect is None or effect.commit != admission["admitted_commit"]:
        return None
    expected = transformation_id(base, effect.commit) if effect.rebase else x.id
    return pair if expected == admission["integrates"] else None


def carrier_for_record(state: Any, rid: str) -> HumanCarrier | None:
    """Read a validated trial pair or reconstruct the committed admission from its own prefix."""

    fact = state.records.get(rid)
    if fact is None or fact.record["actor_class"] != "HUMAN" or fact.record["binding"] is not None:
        return None
    if fact.record["kind"] not in ("TASK_RESULT", "COORDINATION_DECISION"):
        return None
    trial = getattr(state.h, "trial_human_carrier", None)
    if trial is not None and fact.position == state.h.last:
        pair = trial
        if pair.result not in state.records or pair.amendment not in state.records:
            return None
    else:
        pair = admitted_carrier(state.h, fact.position)
    return pair if pair is not None and rid in (pair.result, pair.amendment) else None
