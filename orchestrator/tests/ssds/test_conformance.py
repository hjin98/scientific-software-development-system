"""Phase E step 4a: conformance of a task result at the derivation owner (catalogue §14.1-§14.6, §11.5).

Expected classes are written from §14.4's table and the templates' definitions in §14.3, never computed by
the rule under test.
"""

from __future__ import annotations

import unittest

from ssds.derivation.conformance import CLEAN, DISCREPANCY, INCOMPLETE, SIGNAL, VIOLATION
from ssds.derivation.workflow import DISCHARGED, OPEN, READY, Workflow
from ssds.ledger.read import transformation_id, with_id

from ._scenario import attested
from ._fixtures import record, tree
from ._scenario import OWNER, Scenario, agent, content, designated, fresh, judgment, store
from .test_lint import DESIGNATED, FILES, MANIFEST, item_block, plan_text

SECONDARY = '[ { check = "BOUNDARY.write_scope" }, { check = "TEST_INTEGRITY.evidence_specs_untouched" } ]'
SLOTS = {"claims": [{"claim": {"store": "HOME", "digest": "sha256:" + "c" * 64, "media_type": "text/markdown"}, "records": []}], "unverified_assumptions": {"none": "NONE_MADE"},
         "deviations": {"none": "NONE_MADE"}}


def accepted_plan(block: str | None = None, *, policy: str = DESIGNATED) -> Scenario:
    sc = Scenario(MANIFEST, {**FILES, "plans/work.md": plan_text(block or item_block(secondary=SECONDARY))},
                  policy=policy)  # its verifier's runner class is designated (E20; review of 47612014, N1)
    objective, item = sc.rev("plan.work.objective"), sc.rev("plan.work.item")
    sc.admit(*attested(judgment("PLAN_ACCEPTANCE", {"units": ["plan.work"]}, "ACCEPTED", actor=OWNER,
                                basis=[content("plan.work.objective", objective),
                                       content("plan.work.item", item, "PLAN_CONTROL")],
                                fields={"objective": {"unit": "plan.work.objective", "rev": objective},
                                        "items": [{"unit": "plan.work.item", "rev": item}]})))
    return sc


def submit(sc: Scenario, files: dict[str, str], slots: dict | None = None, outcome: str = "COMPLETE",
           task: str = "task-1", producer: str = agent("maker")) -> tuple[str, str, dict]:
    base = sc.head
    merged = dict(sc.files, **files)
    cand = sc.add_tree(tree(merged, sc.manifest))
    x = transformation_id(base, cand)
    result = record("TASK_RESULT", target={"task": task, "candidate": cand, "transformation": x, "base": base},
                    outcome=outcome, actor=producer, actor_class="AGENT", frame={"transformation": x},
                    fields={"slots": SLOTS if slots is None else slots})
    result["binding"] = dict(fresh(producer, task), obligation="obl-item",
                             item={"unit": "plan.work.item", "rev": sc.rev("plan.work.item")})
    result = with_id(result)
    sc.admit(result)
    return x, cand, result


def realize(sc: Scenario, candidate: str, outcome: str = "PASS", key: str = "ed25519:test") -> None:
    spec_rev = sc.rev("tests.conv")
    real = with_id(record("REALIZATION", target={"spec": {"unit": "tests.conv", "rev": spec_rev}, "claim": []},
                          outcome="COMPLETE", actor=f"machinery:runner-ci@{key}", actor_class="MACHINERY",
                          fields={"execution": {**designated({"tree": candidate, "units": [], "reads": []}),
                                                "runner": {"class": "ci", "key": key}},
                                  "configuration": {"spec": "spec", "fixed": []}, "evaluated": store(sc, {"x": 2, "x_verdict": "PASS"})}))
    sc.admit(real)
    sc.admit(judgment("EVIDENCE_ASSESSMENT", {"realization": real["id"], "obligation": "o1"}, outcome,
                      actor=OWNER, fields={"mode": "ORDINARY", "reading": {"unit": "tests.conv", "rev": spec_rev}}))


def conformance(sc: Scenario, result: dict):
    w = Workflow(sc.derive())
    return w, w.conformance(result["id"])


class Classes(unittest.TestCase):
    def test_clean_and_review_follows(self) -> None:
        sc = accepted_plan()
        x, cand, result = submit(sc, {"src/solver.py": "def step():\n    return 2\n"})
        realize(sc, cand)
        w, c = conformance(sc, result)
        self.assertEqual(c.classes, frozenset({CLEAN}), c.hits)
        (review,) = w.of_kind("REVIEW")
        self.assertEqual((review.target, w.readiness(review).state), ({"transformation": x}, READY))

    def test_an_undesignated_runners_realization_is_no_required_evidence(self) -> None:
        """Reading F89: conformance's required evidence reads the one admissibility owner, not the actor class."""

        sc = accepted_plan()
        x, cand, result = submit(sc, {"src/solver.py": "def step():\n    return 2\n"})
        realize(sc, cand, key="ed25519:stranger")
        w, c = conformance(sc, result)
        self.assertIn("INCOMPLETE", c.classes, c.hits)

    def test_missing_evidence_is_incomplete_and_a_complete_outcome_waits(self) -> None:
        """SD-173 (C29 (a); gate-lift plan §4.7): evidence not yet realized is work not yet done, not an unmet
        obligation, so a COMPLETE outcome awaiting it is INCOMPLETE alone (it was INCOMPLETE and DISCREPANCY)."""

        sc = accepted_plan()
        _, _, result = submit(sc, {"src/solver.py": "def step():\n    return 2\n"})
        w, c = conformance(sc, result)
        self.assertEqual(c.classes, frozenset({INCOMPLETE}))
        self.assertTrue(all(h.waits for h in c.hits if h.cls == INCOMPLETE and h.template == "OBLIGATION.required_evidence"))
        self.assertEqual(w.of_kind("REVIEW"), [], "REVIEW(X) is ready only once conformance is CLEAN")

    def test_partial_outcome_with_missing_evidence_is_only_incomplete(self) -> None:
        sc = accepted_plan()
        _, _, result = submit(sc, {"src/solver.py": "def step():\n    return 2\n"}, outcome="PARTIAL")
        self.assertEqual(conformance(sc, result)[1].classes, frozenset({INCOMPLETE}))

    def test_an_undisclosed_breach_is_violation_and_discrepancy_a_disclosed_one_violation(self) -> None:
        sc = accepted_plan()
        _, cand, result = submit(sc, {"src/solver.py": "def step():\n    return 2\n", "records.md": "# Records changed\n"})
        realize(sc, cand)
        self.assertEqual(conformance(sc, result)[1].classes, frozenset({VIOLATION, DISCREPANCY}))
        sc2 = accepted_plan()
        slots = dict(SLOTS, deviations=[{"unit": "records"}])
        _, cand2, result2 = submit(sc2, {"src/solver.py": "def step():\n    return 2\n", "records.md": "# Records changed\n"},
                                   slots=slots)
        realize(sc2, cand2)
        self.assertEqual(conformance(sc2, result2)[1].classes, frozenset({VIOLATION}))

    def test_a_d3_unit_in_an_implement_write_set_is_a_violation(self) -> None:
        block = item_block(secondary=SECONDARY, write_scope='["src/", "design.md"]', affected='["src/", "design.md"]')
        sc = accepted_plan(block)
        _, cand, result = submit(sc, {"design.md": "# Design changed\n"})
        realize(sc, cand)
        c = conformance(sc, result)[1]
        self.assertIn(VIOLATION, c.classes)
        self.assertTrue(any("only an AUTHOR item" in h.finding for h in c.hits))

    def test_an_evidence_specification_outside_evidence_specs_is_a_violation(self) -> None:
        block = item_block(secondary=SECONDARY, write_scope='["src/", "specs/conv.toml"]', affected='["src/", "specs/"]')
        sc = accepted_plan(block)
        _, cand, result = submit(sc, {"specs/conv.toml": "kind = 'weaker'\n"})
        realize(sc, cand)
        c = conformance(sc, result)[1]
        self.assertTrue(any(h.template == "TEST_INTEGRITY.evidence_specs_untouched" and h.cls == VIOLATION for h in c.hits))

    def test_an_empty_required_slot_is_incomplete(self) -> None:
        sc = accepted_plan()
        _, cand, result = submit(sc, {"src/solver.py": "def step():\n    return 2\n"},
                                 slots=dict(SLOTS, unverified_assumptions=[]), outcome="PARTIAL")
        realize(sc, cand)
        c = conformance(sc, result)[1]
        self.assertEqual(c.classes, frozenset({INCOMPLETE}))
        self.assertTrue(any(h.template == "OBLIGATION.slots_filled" and h.cls == INCOMPLETE for h in c.hits))

    def test_a_runner_template_reads_its_observation(self) -> None:
        secondary = SECONDARY[:-2] + ', { check = "OBLIGATION.mutation_strength" } ]'
        for outcome, expected in ((None, INCOMPLETE), ("CLEAN", CLEAN), ("VIOLATION", INCOMPLETE)):
            with self.subTest(outcome=outcome):
                sc = accepted_plan(item_block(secondary=secondary))
                _, cand, result = submit(sc, {"src/solver.py": "def step():\n    return 2\n"}, outcome="PARTIAL")
                realize(sc, cand)
                if outcome is not None:
                    for ob in ("o1", "o2"):
                        sc.admit(with_id(record("CHECK_EXECUTION", target={"obligation": ob, "candidate": cand},
                                                outcome=outcome, actor="machinery:runner-ci", actor_class="MACHINERY",
                                                fields={"template": "OBLIGATION.mutation_strength", "tool": "mutmut-2"})))
                c = conformance(sc, result)[1]
                mutation = {h.cls for h in c.hits if h.template == "OBLIGATION.mutation_strength"}
                self.assertEqual(mutation, {expected})

    def test_signals_change_no_disposition(self) -> None:
        # §14.3: removing every HEURISTIC template leaves every admission decision and discharge unchanged.
        sc = accepted_plan()
        slots = dict(SLOTS, claims=[{"claim": {"store": "HOME", "digest": "sha256:" + "c" * 64, "media_type": "text/markdown"}, "records": []}])
        _, cand, result = submit(sc, {"src/solver.py": "def step():\n    return 2\n"}, slots=slots)
        realize(sc, cand)
        c = conformance(sc, result)[1]
        # SD-153: a closed result carries narrative only by reference, so the prose signals find none
        self.assertNotIn(SIGNAL, c.classes)
        self.assertEqual({h.cls for h in c.hits if h.template in ("FAITHFULNESS.prose_numbers",
                                                                 "FAITHFULNESS.certainty_vocabulary")}, {CLEAN})
        self.assertTrue(c.clean)
        failing = {h.cls for h in c.hits if h.cls not in (CLEAN, SIGNAL)}
        self.assertEqual(failing, set())

    def test_citations_and_governing_basis(self) -> None:
        sc = accepted_plan(item_block(secondary=SECONDARY, extra_item=f'governing = ["design@sha256:{"b" * 64}"]'))
        slots = dict(SLOTS, claims=[{"claim": {"store": "HOME", "digest": "sha256:" + "c" * 64, "media_type": "text/markdown"}, "records": ["sha256:" + "e" * 64]}])
        _, cand, result = submit(sc, {"src/solver.py": "def step():\n    return 2\n"}, slots=slots)
        realize(sc, cand)
        c = conformance(sc, result)[1]
        templates = {h.template for h in c.hits if h.cls == DISCREPANCY}
        self.assertEqual(templates, {"FAITHFULNESS.citations_support", "FAITHFULNESS.governing_at_basis"})


class ReviewOfX(unittest.TestCase):
    def test_review_answered_and_discharged_in_its_frame(self) -> None:
        sc = accepted_plan()
        x, cand, result = submit(sc, {"src/solver.py": "def step():\n    return 2\n"})
        realize(sc, cand)
        w = Workflow(sc.derive())
        (review,) = w.of_kind("REVIEW")
        self.assertEqual(w.discharge(review), OPEN)
        verdict = judgment("REVIEW", {"transformation": x}, "PASS", actor=agent("checker"), actor_class="AGENT",
                           basis=[content("src", sc.view(cand).rev("src"))], frame={"transformation": x},
                           binding=dict(fresh(agent("checker"), "task-r"), obligation=review.id))
        sc.admit(verdict)
        w = Workflow(sc.derive())
        self.assertEqual(w.answer(review), verdict["id"])
        self.assertEqual(w.discharge(review), DISCHARGED)

    def test_the_authors_review_does_not_answer(self) -> None:
        sc = accepted_plan()
        x, cand, result = submit(sc, {"src/solver.py": "def step():\n    return 2\n"})
        realize(sc, cand)
        w = Workflow(sc.derive())
        (review,) = w.of_kind("REVIEW")
        own = judgment("REVIEW", {"transformation": x}, "PASS", actor=agent("maker"), actor_class="AGENT",
                       basis=[content("src", sc.view(cand).rev("src"))], frame={"transformation": x},
                       binding=dict(fresh(agent("maker"), "task-r"), obligation=review.id))
        sc.admit(own)
        self.assertIsNone(Workflow(sc.derive()).answer(review))


if __name__ == "__main__":
    unittest.main()
