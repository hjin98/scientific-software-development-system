"""L5 repair K2/K4/K5: R68 and C27(a)/SD-175 at the real derivation owners."""

import unittest

from ssds.admission.engine import step8_codes
from ssds.content import recorded_identity
from ssds.derivation import Support
from ssds.ledger.read import with_id

from ._scenario import Scenario, agent
from .test_assessment import BAD, GOOD, POLICY, UNITS, Runs
from .test_gate_lift_l4e import Reattesting
from .test_gate_lift_l5e import assess
from .test_gate_lift_l5g_c27 import amend, partitioned
from .test_lint import FILES, MANIFEST, item_block, plan_text
from .test_partition import BLOCK
from .test_routes import Flow, document_item


class RevalidationWaits(unittest.TestCase):
    def test_result_revalidation_omits_checks_but_review_keeps_them(self):
        """R68: re-attestation restores applicability before runner checks execute."""
        f = Reattesting()

        def plan(budget):
            return plan_text(item_block(
                kind="DOCUMENT", write_scope='["records.md"]', affected='["records.md"]', budget=budget,
                o1_verifier='"REVIEW"', dependencies='{}',
                secondary='[{ check = "OBLIGATION.mutation_strength", params = { threshold = 1 } }]'),
                prose="Document the solver.\n")

        f.sc.absorb({"plans/work.md": plan(3)})
        f.accept_plan()
        x, _, _ = f.submit_x()
        f.sc.absorb({"plans/work.md": plan(2)})
        w = f.w()
        revalidate, = f.revalidations()
        self.assertIsNotNone(f.item().pending)
        self.assertTrue(w.issuable(f.item().unit))
        self.assertEqual(w.readiness(revalidate).state, "READY")
        review = w.readiness(f.review_of(x))
        self.assertEqual(review.state, "WAITING")
        self.assertIn("the designated runner's check execution of OBLIGATION.mutation_strength",
                      " ".join(review.waiting_on))


class PartitionStanding(unittest.TestCase):
    def test_invalidated_split_keeps_discharged_part_and_owns_later_drift(self):
        """C27(a), SD-175, §13.7: keep the discharged obligation, not the invalid answer."""
        f, decision = partitioned()
        a, b = f.item().parts
        aid, bid = a.obligation.id, b.obligation.id
        f.work_part(a, {"records.md": "# Records done\n"})
        self.assertEqual(next(p for p in f.item().parts if p.obligation.id == aid).discharge(), "DISCHARGED")
        amend(f, BLOCK.replace('write_scope = ["records.md", "notes/"]', 'write_scope = ["records.md"]'))
        item = f.item()
        self.assertEqual([p.obligation.id for p in item.parts], [aid])
        # This fixture's review explicitly read the item revision. §10.4 still makes that review stale;
        # C27 retains its obligation, rather than overriding currency or inventing a latched discharge.
        self.assertEqual(item.parts[0].discharge(), "OPEN")
        self.assertIn(aid, {o.id for o in f.w().obligations})
        self.assertNotIn(bid, {o.id for o in f.w().obligations})
        self.assertIsNone(item.partition, "the invalid split is not a current answer")
        self.assertIn(decision.id, {o.id for o in item.route.decisions})
        f.work_part(item.parts[0], {"records.md": "# Records refreshed\n"})
        self.assertEqual(f.item().parts[0].discharge(), "DISCHARGED")
        f.sc.absorb({"records.md": "# Records drifted\n"})
        retained, = f.item().parts
        self.assertEqual(retained.obligation.id, aid)
        self.assertEqual(retained.discharge(), "OPEN", "§10.4 discharge is not latched")
        self.assertTrue(retained.moved)
        self.assertEqual(retained.iterations, 2, "retention does not reset the part's iterations")
        self.assertEqual(retained.route.route, "COORDINATE:budget-spent")
        self.assertIn(aid, {o.id for o in f.w().obligations})
        old = 'slots = ["claims", "unverified_assumptions", "deviations"]'
        tightened = BLOCK.replace('write_scope = ["records.md", "notes/"]', 'write_scope = ["records.md"]')
        amend(f, tightened.replace(old, old[:-1] + ', "findings"]'))
        self.assertEqual([p.obligation.id for p in f.item().parts], [aid],
                         "another tightening cannot drop an already retained part just because it reopened")
        self.assertIn(aid, {p.obligation.id for p in f.item()._all_parts})


class CollateralReadiness(unittest.TestCase):
    def test_review_shows_step8_wait_but_not_merit_refusal(self):
        """R68 projects the wait; I6/R65 keep demonstrated REGRESSION a merit refusal."""
        f, r = Flow(), Runs()
        f.sc = Scenario(MANIFEST + UNITS, {**FILES, **r.files, "plans/work.md": document_item()}, policy=POLICY)
        f.accept_plan()
        r.sc, r.trees, r.completeness = f.sc, {"T0": f.sc.head}, {}
        real = r.run(f.sc.head, GOOD)
        term = {"path": "records.md"}
        real = with_id({**real, "fields": {**real["fields"], "execution": {
            **real["fields"]["execution"],
            "reads": [[term, recorded_identity(f.sc.trees[f.sc.head], term, ())]]}}})
        f.sc.entries[-1]["records"] = [real]
        assess(r, real, "PASS")
        x, cand = f.submit("# Records\nThe solver adapts.\n")

        def state():
            w = f.w()
            framed = w._frame_support(x)
            codes = step8_codes(Support(w.s), framed, x, set(framed.s.frame.write_set))
            review, = [o for o in w.obligations if o.kind == "REVIEW" and o.target.get("transformation") == x]
            return w, codes, w.readiness(review)

        w, codes, readiness = state()
        self.assertTrue(w.conformance(w.current_result(x)).clean)
        self.assertEqual(codes, {"OBLIGATION_EVIDENCE_UNRERUN"})
        from ssds.derivation import collateral

        framed = w._frame_support(x)
        falling = {v.obligation for v in collateral(Support(w.s), framed, x, set(framed.s.frame.write_set))}
        every = [o for o in w._frame_evidence_cached() if o.target.get("frame") == x]
        routes = {f"frame evidence: {o.kind} {o.id[:19]}" for o in every if o.target.get("obligation") in falling}
        self.assertTrue(routes)
        self.assertLess(len(routes), len(every), "only the routes answering the falling evidence (re-check note 4)")
        self.assertEqual(readiness.state, "WAITING")
        self.assertEqual(set(readiness.waiting_on), routes)

        # an unrelated head move: the frame is now a merge branch, its evidence addressed to id(X'_{B_n}) (R57)
        f.sc.absorb({"unrelated.txt": "moved\n"})
        w, codes, readiness = state()
        from ssds.derivation import frame_destination, transformation_of
        y = frame_destination(w.s.h, w.s.n, transformation_of(w.s, x))[0]
        self.assertNotEqual(y, x, "a merge branch")
        self.assertEqual(codes, {"OBLIGATION_EVIDENCE_UNRERUN"})
        moved = {f"frame evidence: {o.kind} {o.id[:19]}" for o in w._frame_evidence_cached()
                 if o.target.get("frame") == y and o.target.get("obligation") in falling}
        self.assertTrue(moved)
        self.assertEqual((readiness.state, set(readiness.waiting_on)), ("WAITING", moved))

    def test_a_failing_frame_rerun_is_not_a_readiness_wait(self):
        """I6/R65: a demonstrated REGRESSION is a merit refusal, not a wait REVIEW(X) holds on."""
        f, r = Flow(), Runs()
        f.sc = Scenario(MANIFEST + UNITS, {**FILES, **r.files, "plans/work.md": document_item()}, policy=POLICY)
        f.accept_plan()
        r.sc, r.trees, r.completeness = f.sc, {"T0": f.sc.head}, {}
        real = r.run(f.sc.head, GOOD)
        term = {"path": "records.md"}
        real = with_id({**real, "fields": {**real["fields"], "execution": {
            **real["fields"]["execution"],
            "reads": [[term, recorded_identity(f.sc.trees[f.sc.head], term, ())]]}}})
        f.sc.entries[-1]["records"] = [real]
        assess(r, real, "PASS")
        x, cand = f.submit("# Records\nThe solver adapts.\n")

        def state():
            w = f.w()
            framed = w._frame_support(x)
            codes = step8_codes(Support(w.s), framed, x, set(framed.s.frame.write_set))
            review, = [o for o in w.obligations if o.kind == "REVIEW" and o.target.get("transformation") == x]
            return w, codes, w.readiness(review)

        run = r.run(cand, BAD)
        run = with_id({**run, "frame": {"transformation": x}, "provenance": {"attempt": 99}})
        f.sc.entries[-1]["records"] = [run]
        assess(r, run, "FAIL", frame={"transformation": x})
        _, codes, readiness = state()
        self.assertEqual(codes, {"REGRESSION"})
        self.assertEqual((readiness.state, readiness.waiting_on), ("READY", ()))



class LaterContract(unittest.TestCase):
    """§14.1, R57/R58 (L5's re-check M2): an answered system result keeps the contract it was issued under after an
    unrelated head advance, and the reader that needs only the system contract's shared fields reads
    ``system_result`` without resolving it (N1's cost)."""

    def test_the_issued_contract_holds_at_a_later_head(self):
        from ssds.derivation import Workflow

        from ._scenario import fresh, judgment, store
        from .test_gate_lift_l3b import CLEAN_SLOTS

        r = Runs()
        real = r.run(r.tree("T0"), GOOD)
        w = Workflow(r.sc.derive())
        o = next(o for o in w.obligations if o.kind == "ASSESS" and o.target["realization"] == real["id"])
        envelope = store(r.sc, {"envelope": {"issued_at_position": w.s.n}})
        assess(r, real, "PASS")
        binding = dict(fresh(agent("reviewer"), "assess-task"), role="REVIEWER", obligation=o.id, envelope=envelope,
                       item={"system": "ASSESS", "version": "ssds-rules/1"})
        result = judgment("TASK_RESULT", {"task": "assess-task"}, "COMPLETE", actor=agent("reviewer"),
                          actor_class="AGENT", fields={"slots": CLEAN_SLOTS}, binding=binding)
        r.sc.admit(result)

        def facts():
            c = Workflow(r.sc.derive()).conformance(result["id"])
            return c.contract[0] is not None, c.clean, c.system_result

        self.assertEqual(facts(), (True, True, True), "at its admission")
        r.sc.absorb({"unrelated.txt": "irrelevant\n"})
        self.assertEqual(facts(), (True, True, True), "after an unrelated head advance")



class ContractOnlyRoute(unittest.TestCase):
    """R58, R65 item 4 (L5's re-check M3): a fall answered by a frame route the candidate's contract alone requires
    (its subject's requirement retired) waits; the frame's run and assessment answer it."""

    def test_a_contract_only_route_answers_the_fall(self):
        import hashlib

        from ssds.derivation import collateral

        from ._fixtures import record
        from ._scenario import fresh
        from .test_assessment import OBL
        from .test_routes import SLOTS

        f, r = Flow(), Runs()
        block = item_block(kind="DOCUMENT", write_scope='["a.py"]', affected='["a.py"]', o1_verifier='"REVIEW"',
                           secondary='[{ check = "BOUNDARY.write_scope" }, { check = '
                                     '"TEST_INTEGRITY.evidence_specs_untouched" }, { check = '
                                     '"OBLIGATION.required_evidence", params = { spec = "spec" } }]',
                           dependencies="{}")
        f.sc = Scenario(MANIFEST + UNITS, {**FILES, **r.files, "plans/work.md": plan_text(block, prose="Document code.\n")},
                        policy=POLICY)
        f.accept_plan()
        r.sc, r.trees, r.completeness = f.sc, {"T0": f.sc.head}, {}
        bad = r.fail(r.run(f.sc.head, BAD))
        r.run(f.sc.head, BAD)
        f.sc.absorb({"a.py": "v = 2\n"})
        assess(r, r.run(f.sc.head, GOOD), "PASS")
        d = f.sc.derive()
        self.assertTrue(d.a.stale(bad["id"], d.base))
        relaxed = POLICY.replace("evidence = true", "evidence = false").encode()  # the subject's requirement retires
        digest = "sha256:" + hashlib.sha256(relaxed).hexdigest()
        f.sc.objects.setdefault(f.sc.position, {})[digest] = relaxed
        f.sc.lifecycle(record("RULESET_ADOPTION", target=None, fields={"system": "ssds-rules/1", "policy": digest,
                                                                        "analyzers": ["ssds.analyzer.python/1"]}))
        base, cand, x, _ = f._candidate({"a.py": "v = 3\n"})
        item = f.item()
        result = record("TASK_RESULT", target={"task": "task-route", "candidate": cand, "transformation": x,
                                               "base": base}, outcome="COMPLETE", actor=agent("maker"),
                        actor_class="AGENT", frame={"transformation": x}, fields={"slots": SLOTS})
        result["binding"] = dict(fresh(agent("maker"), "task-route"), obligation=item.obligation.id,
                                 item={"unit": item.unit, "rev": f.sc.rev(item.unit)})
        f.sc.admit(with_id(result))

        def step8():
            w = f.w()
            framed = w._frame_support(x)
            written = set(framed.s.frame.write_set)
            return w, {(v.term, v.verdict) for v in collateral(Support(w.s), framed, x, written)}, \
                step8_codes(Support(w.s), framed, x, written)

        w, falls, codes = step8()
        self.assertEqual(w.s.evidence.required("code"), ())
        self.assertTrue(any(o.kind == "REALIZE" and o.target["obligation"] == OBL and o.target.get("frame") == x
                            for o in w.obligations), "the contract's route")
        self.assertIn(("qual", "UNRERUN"), falls)
        self.assertEqual(codes, {"OBLIGATION_EVIDENCE_UNRERUN"})
        run = with_id({**r.run(cand, GOOD), "frame": {"transformation": x}})
        f.sc.entries[-1]["records"] = [run]
        assess(r, run, "PASS", frame={"transformation": x})
        self.assertEqual(step8()[2], set(), "the frame's run and assessment answer it")


if __name__ == "__main__":
    unittest.main()
