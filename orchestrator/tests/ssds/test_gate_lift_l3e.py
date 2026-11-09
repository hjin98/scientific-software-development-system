"""Gate-lift plan L3e: Phase F §6's four refusals are decided (plan §4.3); integrating requests are opened at L7e.

- An integrating request was refused ``SCHEMA_UNSUPPORTED`` (``gated``'s ``candidates`` term) until L7. L7e lifts the
  term for a request claiming its item obligation (plan §4.9, R108), so steps 1-9 judge it: without a passing review
  it waits (``OBLIGATION_PREDICATE_UNMET``, I6's "current review judgments").
- Refusal 1, an integrating request bound to anything but its candidate's producing task: ``AUTH_ENVELOPE``,
  permanent (catalogue §11.5 (3)).
- Refusal 2, a human-produced candidate (no contract): ``AUTH_WRITE_SCOPE``, kept; unreachable through Admission
  while R23 keeps every human's unbound result unsupported, so it is reached at its owner.
- Refusal 3, plan units in an integration's write set: ``AUTH_WRITE_SCOPE``, kept for every binding but a principal's
  (L7f replaced it there, gate-lift plan R118). Lint keeps plan units out of an item's write scope, so a plan-unit
  candidate is outside it too: the test
  reaches the stated code, and the plan-unit branch alone is not isolated. From L7e it is reached through Admission.
- Refusal 4, more than one candidate per request: ``SCHEMA_UNSUPPORTED``, permanent; an adoption with candidates
  (an adopting integration) stays with the integrations.
- No ``HEAD_MOVED`` is emitted (F38; C9, SD-157: moved to L4).

Expected values come from the plan's "Phase F §6's four refusals, decided" and catalogue §11.5 (3), never from the
code under test.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

from ssds.admission.engine import gated, integration_codes
from ssds.dispatcher.requests import integration_request

from .test_gate_lift_l3c import PlanLedger


class Integrating(PlanLedger):
    def setUp(self) -> None:
        super().setUp()
        self.accept_plan()
        self.task = self.issue_for(self.item_obligation())

    def fixed(self, files=None) -> tuple[str, str]:
        result, x = self.submission(self.task, files)
        decision = self.admit(self.signed(self.task, [result]))
        self.assertEqual(decision.decision, "ACCEPT", decision)
        return result["target"]["candidate"], x

    def integrating(self, cand: str, issued=None, **overrides):
        issued = issued or self.task
        req = integration_request(issued, cand, len(self.entries()) - 1, self.head())
        req.update(overrides)
        req["binding"] = issued.binding(req)
        return req

    def test_an_integrating_request_is_judged_not_gated(self) -> None:
        """Gate-lift L7e (R108): the request claims its producing task's item obligation (R99), so ``gated`` no
        longer refuses it; with no passing review of ``X`` yet it waits at step 7 (I6: "current review judgments"),
        a non-merit code, and nothing integrates."""

        cand, _ = self.fixed()
        req = self.integrating(cand)
        decision = self.admit(req)
        self.assertEqual((decision.decision, decision.reasons, decision.admitted),
                         ("REJECT", ("OBLIGATION_PREDICATE_UNMET",), ()))
        self.assertFalse(self.derive().s.integrated, "not integrated while its review is owed")
        self.assertFalse(gated(req, [], self.derive(), None), "gated's candidates term is lifted for an item claim")
        self.assertTrue(gated({**req, "claims": []}, [], self.derive(), None),
                        "kept for a candidate with no item claim")

    def test_refusal_one_another_task(self) -> None:
        cand, _ = self.fixed()
        other = self.issue_for(self.item_obligation())
        self.assertIn("AUTH_ENVELOPE", self.admit(self.integrating(cand, other)).reasons)

    def test_refusal_three_plan_units(self) -> None:
        """Refusal 3, kept for every binding but a principal's (gate-lift plan R118: "an implementer's scope never
        holds plan units, since lint keeps them out", §12.3; L7f replaces it for a principal-bound integration only,
        ``test_gate_lift_l7f``). Admission itself reaches it, with no ``gated`` term masking it."""

        cand, _ = self.fixed({"records.md": "# Records\nDone.\n", "plans/work.md": "# Work\n\nAmended.\n"})
        self.assertIn("AUTH_WRITE_SCOPE", integration_codes(cand, self.derive(), self.integrating(cand)["binding"]))
        decision = self.admit(self.integrating(cand))
        self.assertEqual(decision.decision, "REJECT")
        self.assertIn("AUTH_WRITE_SCOPE", decision.reasons)
        self.assertFalse(self.derive().s.integrated)

    def test_refusal_four_one_candidate_per_request(self) -> None:
        cand, _ = self.fixed()
        two = self.admit(self.integrating(cand, candidates=[cand, cand]))
        self.assertEqual(two.reasons, ("SCHEMA_UNSUPPORTED",))
        delta = {"absorption": "sha256:" + "1" * 64, "key": ["records", "kind"], "value": "EVIDENCE_RECORD"}
        adopting = self.admit(self.integrating(cand, adopted_deltas=[delta]))
        self.assertIn("SCHEMA_UNSUPPORTED", adopting.reasons, "an adopting integration stays with the integrations")


class RefusalTwo(unittest.TestCase):
    """Refusal 2 at its owner: a human's unbound result fixing ``X`` (a fixture chain; Admission refuses it, R23)."""

    def test_a_human_produced_candidate(self) -> None:
        from ssds.ledger.read import transformation_id, with_id

        from ._fixtures import record, tree
        from ._scenario import HUMAN
        from .test_routes import Flow

        f = Flow()
        sc = f.sc
        cand = sc.add_tree(tree(dict(sc.files, **{"records.md": "# Records\nBy hand.\n"}), sc.manifest))
        x = transformation_id(sc.head, cand)
        result = with_id(record("TASK_RESULT", target={"task": "t-h", "candidate": cand, "base": sc.head,
                                                       "transformation": x},
                                outcome="COMPLETE", actor=HUMAN, frame={"transformation": x}, fields={"slots": {}}))
        sc.admit(result)
        codes = integration_codes(cand, sc.derive(), {"human": {"actor": HUMAN, "signature": "x"}})
        self.assertIn("AUTH_WRITE_SCOPE", codes, "no contract: kept until L8 decides a human's content path")


class NoHeadMoved(unittest.TestCase):
    """C9 (SD-157): no Admission path emits ``HEAD_MOVED``; F38 stands until L4."""

    def test_no_emission(self) -> None:
        root = Path(__file__).resolve().parents[2] / "src" / "ssds"
        found = []
        for path in root.rglob("*.py"):
            for n, line in enumerate(path.read_text().splitlines(), 1):
                if re.search(r"""["']HEAD_MOVED["']""", line) and not path.name == "checks.py":
                    found.append(f"{path.relative_to(root)}:{n}")
        self.assertEqual(found, [], "only the reason vocabulary names it")


if __name__ == "__main__":
    unittest.main()
