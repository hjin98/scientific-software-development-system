"""T5's golden comparison (gate-lift plan R192): on ``ssds-rules/1`` the derived obligation ids, readiness reasons and
inspector and brief text of the nine kinds' states are byte for byte the baseline's (``fe273e90``).

``snapshot()`` builds each ``/1`` scenario and returns what it derives, as JSON. It uses only interfaces the baseline
has, so the same function run against the baseline source produced ``l8m_rules1_golden.json``
(``python -m tests.ssds._l8m_golden > tests/ssds/l8m_rules1_golden.json`` with the baseline's ``src`` on the path).
R191's every-system correction of ``unfloored_failures`` differs only in states with an answered disagreement floor,
which no scenario here holds. ``l8m_rules2_golden.json`` is the same on ``ssds-rules/2`` (``... _l8m_golden
ssds-rules/2``).
"""

from __future__ import annotations

import json
from typing import Any

from ssds.derivation import Workflow
from ssds.ledger.read import with_id

from ._fixtures import record
from ._scenario import HUMAN_B, Scenario, agent, attested, judgment, on_record

HUMAN = "human:SHA256:test"


def _hd(attention: str, outcome: str) -> dict:
    return record("HUMAN_DECISION", target={"obligation": attention}, outcome=outcome, actor=HUMAN)


def _view(w: Workflow) -> dict[str, Any]:
    from .test_briefs import renderer

    r = renderer(w)
    obligations = [[o.kind, o.target_json, o.params_json, o.id, o.holder, o.plan, o.detail] for o in w.obligations]
    readiness = {o.id: [w.readiness(o).state, list(w.readiness(o).waiting_on)] for o in w.obligations}
    briefs = {}
    for o in w.obligations:
        if o.kind in ("HUMAN_ATTENTION", "COORDINATE"):
            briefs[o.id] = [list(section) for section in r.brief(o).sections]
    return {"obligations": obligations, "readiness": readiness, "inspector": r.inspector(), "briefs": briefs,
            "binding_index": sorted(w.binding_index())}


def _notification() -> Scenario:
    from .test_reports import FILES, MANIFEST, report

    sc = Scenario(MANIFEST, FILES, policy='schema = 1\n[workflow]\nstanding_plan = "plan.standing"\n')
    sc.admit(report("FINDING", ["arch"], materiality="MATERIAL"))
    sc.admit(report("HUMAN_QUESTION", ["arch"], reasons=("DECISION_NEEDED",)))
    blocker = report("BLOCKER", ["arch"], reasons=("ENVIRONMENT",))
    sc.admit(blocker)
    sc.admit(judgment("COORDINATION_DECISION", {"records": [blocker["id"]]}, "ESCALATE", actor="agent:principal/1",
                      actor_class="AGENT", fields={"tasks": []}))
    return sc


def _answered() -> Scenario:
    sc = _notification()
    w = Workflow(sc.derive())
    finding = next(o for o in w.obligations if o.kind == "HUMAN_ATTENTION" and "report" in o.target
                   and sc.derive().s.record(o.target["report"])["kind"] == "FINDING")
    sc.admit(_hd(finding.id, "ACKNOWLEDGE"))
    return sc


def _no_judge() -> Scenario:
    from .test_gate_lift_l8f import on
    from .test_phase_g_step2b import DOC, FILES, digest
    from .test_phase_g_step2d import quarantining

    root = "human:SHA256:root"
    sc = Scenario(DOC, {**FILES, "notes.md": "n\n"},
                  policy=f'schema = 1\n[domains.""]\nowner = "{root}"\nadjudicators = ["{root}"]\n')
    quarantining(sc)
    a = digest(sc, 1)
    sc.admit(*attested(judgment("INTAKE_DISPOSITION", {"absorption": a}, "ABSORB", actor=HUMAN_B, basis=[on(a)])))
    sc.admit(judgment("INTAKE_DISPOSITION", {"absorption": a}, "REJECT", actor=agent("x"), actor_class="AGENT",
                      basis=[on(a)]))
    return sc


def _no_judge_answered() -> Scenario:
    sc = _no_judge()
    w = Workflow(sc.derive())
    attention = next(o for o in w.obligations if o.kind == "HUMAN_ATTENTION" and "waiting" in o.target
                     and o.detail.startswith("ADJUDICATE_DISAGREEMENT"))
    sc.admit(_hd(attention.id, "ACKNOWLEDGE"))
    return sc


def _fe() -> Scenario:
    from .test_phase_g_step2b import DOC, FILES

    sc = Scenario(DOC, FILES)
    sc.manifest = "schema = [\n"
    sc.absorb({})
    return sc


def _budget() -> Scenario:
    from ._scenario import fresh
    from .test_phase_g_step2b import DOC, FILES, digest
    from .test_phase_g_step2d import quarantining

    sc = Scenario(DOC, {**FILES, "notes.md": "n\n"}, policy="schema = 1\n[workflow]\nbudget = 1\n")
    quarantining(sc)
    delta = {"absorption": digest(sc, 1), "key": ["doc.a", "scope"]}
    (step,) = [o for o in Workflow(sc.derive()).obligations if o.kind == "INTAKE" and o.target == delta]
    actor = agent("investigator-1")
    rec = record("TASK_RESULT", target={"task": "intake-1"}, outcome="INCONCLUSIVE", actor=actor, actor_class="AGENT",
                 fields={"slots": {"claims": {"none": "NONE_MADE"}, "findings": {"none": "NONE_FOUND"},
                                   "unverified_assumptions": {"none": "NONE_MADE"}}})
    rec["binding"] = fresh(actor, "intake-1", obligation=step.id)
    sc.admit(with_id(rec))
    return sc


def _offer() -> Scenario:
    sc = Scenario('[[unit]]\nid = "work"\nkind = "D3"\nscope = [{file = "work.md"}]', {"work.md": "before"})
    base = sc.head
    offered = sc.add_tree(sc.trees[base].replace({"work.md": b"copied"}))
    offer = with_id({**record("INTAKE_OFFER", target={"commit": offered, "base": base}),
                     "provenance": {"locator": "isolated:fixture"}, "recorded_at": "2026-11-14T00:00:01Z"})
    sc.admit(offer)
    for outcome, attest in (("REJECT", False), ("ABSORB", True)):
        disposition = judgment("INTAKE_DISPOSITION", {"offer": offer["id"]}, outcome,
                               basis=[on_record(offer["id"], mode="identity")])
        disposition = with_id({**disposition, "recorded_at": f"2026-11-14T00:00:0{sc.position}Z"})
        sc.admit(*(attested(disposition) if attest else [disposition]))
    return sc


SCENARIOS = {"notification": _notification, "answered": _answered, "no_judge": _no_judge,
             "no_judge_answered": _no_judge_answered, "fe": _fe, "budget": _budget, "offer": _offer}


def snapshot(system: str | None = None) -> dict[str, Any]:
    """Each scenario's derived view; with ``system``, every scenario's genesis is on that ruleset system (``/2``)."""

    from unittest import mock

    init = Scenario.__init__

    def on_system(self, *args, **kwargs):
        init(self, *args, **kwargs)
        genesis = self.entries[0]["lifecycle"]
        self.entries[0]["lifecycle"] = with_id({**genesis, "ruleset": {**genesis["ruleset"], "system": system}})

    out = {}
    with mock.patch.object(Scenario, "__init__", on_system) if system else _nothing():
        for name, build in SCENARIOS.items():
            sc = build()
            if system:
                assert sc.derive().s.h.ruleset(0)["system"] == system
            out[name] = _view(Workflow(sc.derive()))
    return json.loads(json.dumps(out, sort_keys=True, default=str))


def _nothing():
    from contextlib import nullcontext

    return nullcontext()


if __name__ == "__main__":
    import sys

    print(json.dumps(snapshot(sys.argv[1] if len(sys.argv) > 1 else None), sort_keys=True, indent=1))
