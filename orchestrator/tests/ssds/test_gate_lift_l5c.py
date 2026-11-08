"""L5c: gate-lift plan §4.7 R58-R61/R70 and deferred R57/R71 tests.

Real Executor, fixture Git trees, scratch homes and real Admission. Only the sandbox's child process is replaced;
fixtures install the pending TASK_RESULT directly, as written when SD-70 still gated task-result requests (gate-lift
L3b lifted that gate for a bound result, and L7e lifted integrating requests, R108); the fixtures are kept as built.
Each test states the governing reading; no production ledger/home/network is used.
"""
from __future__ import annotations

import copy
import unittest
from unittest import mock

from ssds.content import TreeView, commit_parents, recorded_identity
from ssds.derivation import Support, Workflow, frame_state, read_realization, transformation_of
from ssds.dispatcher.effects import IntegrationCommitWriter
from ssds.dispatcher.realize import Run
from ssds.dispatcher.runner import Execution
from ssds.ledger.read import transformation_id, with_id

from ._fixtures import commit, git, init_repo, record
from ._scenario import agent, attested, content, fresh, judgment, on_record
from .test_gate_lift_l5a import ContractEvidenceFlow, evidence
from .test_lint import FILES, MANIFEST, item_block, plan_text
from .test_phase_f_step9f_ii_iii import Fixture, FakeSandbox, GOOD
from .test_routes import SLOTS

M = "schema = 1\n" + MANIFEST + '''
[[unit]]
id = "ssds.manifest"
kind = "MANIFEST"
scope = [{ file = ".ssds/manifest.toml" }]
[[unit]]
id = "ssds.policy"
kind = "POLICY"
scope = [{ file = ".ssds/policy.toml" }]
[[unit]]
id = "ssds.unclassified"
kind = "UNCLASSIFIED"
scope = [{ prefix = "" }]
'''


class FrameFixture(Fixture):
    def write(self, files):
        if ".ssds/manifest.toml" in files:
            files = {**files, **FILES, ".ssds/manifest.toml": M,
                     "plans/work.md": plan_text(item_block(write_scope='["src/", "specs/"]',
                                                           affected='["src/", "specs/"]').replace('dependencies = ', 'evidence_specs = ["tests.conv"]\ndependencies = '))}
        super().write(files)

    def setUp(self):
        super().setUp()
        # The initial source/plan fixture is the same population as L5a's ContractEvidenceFlow.
        s = self.derive().s
        acceptance = judgment("PLAN_ACCEPTANCE", {"units": ["plan.work"]}, "ACCEPTED", actor=self.human(),
                              basis=[content("plan.work.objective", s.cur("plan.work.objective")),
                                     content("plan.work.item", s.cur("plan.work.item"), "PLAN_CONTROL")],
                              fields={"objective": {"unit": "plan.work.objective", "rev": s.cur("plan.work.objective")},
                                      "items": [{"unit": "plan.work.item", "rev": s.cur("plan.work.item")}]})
        self.install(*attested(acceptance))
        self.admission.parents = commit_parents(self.product)

    def install(self, *records):
        chain = self.chain()
        entry = self.admission.admission_entry(chain.entries[-1], self.head(), "sha256:" + "f" * 64, "ACCEPT", (),
                                               list(records), (), self.head())
        self.admission.commit(entry, chain.entries[-1])

    def candidate(self, changes=None, *, empty=False):
        base = self.head()
        git(self.product, "checkout", "--quiet", base)
        self.write(changes or ({} if empty else {"src/solver.py": "def step():\n    return 2\n"}))
        cand = commit(self.product, "pending fixture")
        x = transformation_id(base, cand)
        (item,) = Workflow(self.derive()).items.all
        task = "candidate-" + cand
        result = record("TASK_RESULT", target={"task": task, "candidate": cand, "transformation": x, "base": base},
                        outcome="COMPLETE", actor=agent("maker"), actor_class="AGENT", frame={"transformation": x},
                        fields={"slots": SLOTS})
        result["binding"] = dict(fresh(agent("maker"), task), obligation=item.obligation.id,
                                 item={"unit": "plan.work.item", "rev": self.derive().s.cur("plan.work.item")})
        self.install(with_id(result))
        git(self.product, "checkout", "--quiet", base)
        return x, cand

    def move(self, changes):
        git(self.product, "checkout", "--quiet", self.head())
        self.write(changes)
        head = commit(self.product, "head move")
        # Admission observes and absorbs the fixture commit before validating this records-only request.
        from ssds.admission.request import request_message
        from ._fixtures import sshsig
        req = self.request([])
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        self.admission.admit(req, head)
        return head

    def frame_item(self, ex, kind="REALIZE", on=None):
        return next(r for r in ex.runs(self.derive()) if r.obligation.kind == kind
                    and "frame" in r.obligation.target and (on is None or r.obligation.target.get("on") == on))

    def scratch_writer(self):
        self.scratch = init_repo(self.root / "execution-scratch")
        # Use a read-only lookup across the two fixture stores; no writer ever receives the product.
        from ssds.content import read_tree
        def trees(cid):
            try:
                return read_tree(self.product, cid)
            except Exception:
                return read_tree(self.scratch, cid)
        self.trees = trees
        self.admission.trees = trees
        return IntegrationCommitWriter(self.scratch, governed_product=self.product)

    def bound_frame(self, x, *, combined=False):
        state = self.derive().s
        view = frame_state(state.h, state.n, x, state).view
        for scope in (("src", "tests.conv"),) if combined else (("src",), ("tests.conv",)):
            rec = judgment("COMPLETENESS", {"scope": list(scope), "classes": ["EXEC"],
                                             "membership": view.membership_digest(scope)}, "COMPLETE",
                           actor=self.human(), frame={"transformation": x},
                           basis=[content(unit, view.rev(unit)) for unit in scope])
            self.admit_human(*attested(rec))

    def assessed(self, real, outcome="FAIL"):
        reading = real["target"]["spec"]
        rec = judgment("EVIDENCE_ASSESSMENT", {"realization": real["id"], "obligation": self.derive().s.evidence.token("src", "tests.conv")},
                       outcome, actor=self.human(), frame=real["frame"],
                       basis=[on_record(real["id"]), content("tests.conv", reading["rev"])],
                       fields={"mode": "ORDINARY", "reading": reading, **({"failing_outputs": ["x"]} if outcome == "FAIL" else {})})
        self.admit_human(*attested(rec))
        return rec


class FrameExecution(FrameFixture):
    def inspect_workspace(self, ex, expected):
        execute = ex.sandbox.execute
        def checked(workspace, tree, provider, bound_seconds):
            self.assertEqual((workspace.root / "src/solver.py").read_bytes(), expected)
            self.assertEqual(tree["src/solver.py"].data, expected)
            return execute(workspace, tree, provider, bound_seconds)
        ex.sandbox.execute = checked

    def assert_frame_terms(self, rec):
        execution = rec["fields"]["execution"]
        whole = {"tracked": "*"}
        self.assertEqual(execution["widened"], [[whole, recorded_identity(self.trees(execution["tree"]), whole, ())]])

    def test_each_branch_records_its_tree_frame_and_terms_and_is_admitted(self):
        """R59/I5: unmoved=C, merge=C_n with Y=X', empty=B_n; frame terms, real Admission."""
        x, cand = self.candidate()
        ex = self.executor(GOOD)
        self.inspect_workspace(ex, b"def step():\n    return 2\n")
        first = ex.run(self.derive(), self.frame_item(ex))
        self.assertEqual((first.reasons, first.refused), ((), ()))
        rec = self.derive().s.record(first.admitted[0])
        self.assertEqual((rec["frame"], rec["fields"]["execution"]["tree"]), ({"transformation": x}, cand))
        self.assert_frame_terms(rec)
        self.assertEqual(rec["target"]["claim"][0]["rev"], TreeView(self.trees(cand), self.derive().s.view.structure).rev("src"))
        self.assertNotEqual(rec["target"]["claim"][0]["rev"], self.derive().s.cur("src"))
        # A fresh candidate, with an unrelated head change, takes the merge branch.
        x, _ = self.candidate({"src/solver.py": "def step():\n    return 3\n"})
        self.move({"other.txt": "unrelated\n"})
        writer = self.scratch_writer()
        ex = self.executor(GOOD, writer=writer)
        self.inspect_workspace(ex, b"def step():\n    return 3\n")
        item = self.frame_item(ex)
        self.assertIsNone(item.held)
        decision = ex.run(self.derive(), item)
        self.assertEqual((decision.reasons, decision.refused), ((), ()))
        rec = self.derive().s.record(decision.admitted[0])
        self.assert_frame_terms(rec)
        self.assertEqual(rec["frame"]["rebases"], x)
        self.assertEqual(rec["frame"]["candidate"], rec["fields"]["execution"]["tree"])
        self.assertNotEqual(rec["frame"]["transformation"], x)
        self.assertEqual(git(self.scratch, "rev-parse", "refs/ssds/integration/" + rec["frame"]["transformation"][7:]), rec["frame"]["candidate"])
        # Empty X on a moved head runs that head and keeps X as frame.
        x, _ = self.candidate(empty=True)
        self.move({"other.txt": "another unrelated move\n"})
        ex = self.executor(GOOD)
        self.inspect_workspace(ex, b"def step():\n    return 1\n")
        decision = ex.run(self.derive(), self.frame_item(ex))
        self.assertEqual((decision.reasons, decision.refused), ((), ()))
        rec = self.derive().s.record(decision.admitted[0])
        self.assertEqual((rec["frame"], rec["fields"]["execution"]["tree"]), ({"transformation": x}, self.head()))
        self.assert_frame_terms(rec)

    def test_open_configuration_is_refused_by_admission(self):
        """R60's reader is Admission's shape owner too: an extra member yields SCHEMA_RECORD."""
        self.candidate()
        ex = self.executor(GOOD)
        def opened(req):
            rec = copy.deepcopy(req["records"][0])
            rec["fields"]["configuration"]["extra"] = "open"
            return self.admission.admit(self.runner.sign({**req, "binding": None, "records": [with_id(rec)]}), self.head())
        ex.submit = opened
        decision = ex.run(self.derive(), self.frame_item(ex))
        self.assertIn("SCHEMA_RECORD", decision.refused[0][1])

    def test_merge_without_writer_is_held(self):
        """R59/L5b: a merge needs an explicitly constructed writer; no production capability is inferred."""
        self.candidate()
        self.move({"other.txt": "moved\n"})
        ex = self.executor()
        self.assertIn("IntegrationCommitWriter", self.frame_item(ex).held)

    def test_head_label_for_merged_bytes_is_refused(self):
        """R59 Admission's tree check: merged bytes may never be labelled as the admitted head."""
        self.candidate()
        self.move({"other.txt": "moved\n"})
        ex = self.executor(GOOD, writer=self.scratch_writer())
        # Preserve the emitted payload, but mutate its label before real Admission receives it.
        def mislabeled(req):
            rec = copy.deepcopy(req["records"][0])
            rec["fields"]["execution"]["tree"] = self.head()
            return self.admission.admit(self.runner.sign({**req, "binding": None, "records": [with_id(rec)]}), self.head())
        ex.submit = mislabeled
        decision = ex.run(self.derive(), self.frame_item(ex))
        self.assertIn("REF_EXECUTION", decision.refused[0][1])

    def moving_run(self, changes, *, current):
        x, _ = self.candidate()
        self.bound_frame(x)
        ex = self.executor(GOOD)
        owner = self
        class Moving(FakeSandbox):
            def execute(self, *args):
                owner.move(changes)
                return GOOD
        ex.sandbox = Moving()
        decision = ex.run(self.derive(), self.frame_item(ex))
        self.assertEqual((decision.reasons, decision.refused), ((), ()), "an observation is retained even stale")
        rec = self.derive().s.record(decision.admitted[0])
        execution = rec["fields"]["execution"]
        self.assertIsInstance(execution["bounded_by"], list)
        self.assertEqual({entry["unit"] for entry in execution["units"]}, {"src", "tests.conv"})
        for entry in execution["units"]:
            for term, identity in entry["terms"]:
                self.assertEqual(identity, recorded_identity(self.trees(execution["tree"]), term, ()))
        s = self.derive().s
        framed = Support(frame_state(s.h, s.n, x, s))
        self.assertEqual(framed.current(rec["id"]) > 0, current)
        self.assertLess(rec["fields"]["execution"]["start"], rec["fields"]["execution"]["end"])

    def test_unrelated_head_move_during_run_preserves_currency(self):
        """R59 execution roles: unchanged bounded reads stay current across a head move during execution."""
        self.moving_run({"other.txt": "unrelated move\n"}, current=True)

    def test_read_unit_move_during_run_invalidates_currency(self):
        """R59 execution roles: a context read-unit move stales the retained observation."""
        self.moving_run({"specs/conv.toml": FILES["specs/conv.toml"] + "# changed context\n"}, current=False)

    def test_failing_rerun_uses_never_admitted_candidate_and_recorded_start_context(self):
        """R59: FAILING uses the record at its start, recorded terms/declaration, never head(p)==candidate."""
        from ssds.dispatcher.realize import Budget
        x, cand = self.candidate()
        self.bound_frame(x)
        bad = Execution({"x": 1, "x_verdict": "FAIL"}, None, 0)
        ex = self.executor(bad, bad, GOOD, budget=Budget(base_seconds=0), writer=self.scratch_writer())
        decision = ex.run(self.derive(), self.frame_item(ex))
        real = self.derive().s.record(decision.admitted[0])
        self.assessed(real)
        self.move({"other.txt": "new head\n"})
        s = self.derive().s
        self.assertNotIn(cand, {s.h.head(k) for k in range(s.n + 1)})
        item = self.frame_item(ex, "RERUN", "FAILING")
        self.assertIsNone(item.held)
        decision = ex.run(self.derive(), item)
        self.assertEqual((decision.reasons, decision.refused), ((), ()))
        again = self.derive().s.record(decision.admitted[0])
        self.assertEqual(again["target"], real["target"])
        self.assertEqual(again["frame"], real["frame"])
        for member in ("tree", "context", "units", "bounded_by", "pins", "attributes", "start"):
            self.assertEqual(again["fields"]["execution"][member], real["fields"]["execution"][member], member)
        self.move({"specs/conv.toml": FILES["specs/conv.toml"] + "# changed reading context\n"})
        self.bound_frame(x, combined=True)
        here = self.frame_item(ex, "RERUN", "HERE")
        self.assertNotEqual(here.obligation.params["tree"], cand)
        decision = ex.run(self.derive(), here)
        self.assertEqual((decision.reasons, decision.refused), ((), ()))
        here_real = self.derive().s.record(decision.admitted[0])
        self.assertEqual(here_real["fields"]["execution"]["tree"], here.obligation.params["tree"])

    def test_hold_and_recovery_keep_frame_and_tree(self):
        """R61: outstanding work and recovery preserve (spec,Y,tree), and never suppress another frame."""
        x, cand = self.candidate()
        ex = self.executor()
        class Interrupted(FakeSandbox):
            def execute(self, *args):
                raise KeyboardInterrupt
        ex.sandbox = Interrupted()
        item = self.frame_item(ex)
        admitted = next(r for r in ex.runs(self.derive()) if r.obligation.kind == "REALIZE" and "frame" not in r.obligation.target)
        self.assertNotEqual(ex._hold_key(item.obligation, "tests.conv"), ex._hold_key(admitted.obligation, "tests.conv"))
        with self.assertRaises(KeyboardInterrupt):
            ex.run(self.derive(), item)
        self.assertIn("outstanding", self.frame_item(ex).held)
        self.assertIsNone(next(r for r in ex.runs(self.derive()) if r.obligation.id == admitted.obligation.id).held)
        (intent,) = ex.journal.open_executions()
        (attempt,) = [entry for entry in ex.journal.entries() if entry["kind"] == "ATTEMPT"]
        self.assertEqual(attempt["obligation_id"], item.obligation.id)
        self.assertEqual(attempt["hold"], intent["hold"])
        self.assertEqual((intent["record"]["frame"], intent["record"]["fields"]["execution"]["tree"]), ({"transformation": x}, cand))
        self.candidate({"src/solver.py": "def step():\n    return 4\n"})
        next_item = self.frame_item(ex)
        self.assertIsNone(next_item.held, "R61: the ended frame's outstanding work does not hold its successor")
        self.assertNotEqual(intent["hold"], ex._hold_key(next_item.obligation, "tests.conv"))
        restarted = self.executor()
        (decision,) = restarted.recover()
        self.assertEqual((decision.reasons, decision.refused), ((), ()))
        rec = self.derive().s.record(decision.admitted[0])
        self.assertEqual((rec["frame"], rec["fields"]["execution"]["tree"]), ({"transformation": x}, cand))
        self.assertEqual(restarted.recover(), [])

    def test_assessment_accepts_candidate_spec_revision(self):
        """R58: the assessment may read the frame realization's own candidate-only specification revision."""
        self.candidate({"src/solver.py": "def step():\n    return 2\n", "specs/conv.toml": FILES["specs/conv.toml"] + "# revised\n"})
        ex = self.executor(GOOD)
        decision = ex.run(self.derive(), self.frame_item(ex))
        self.assertEqual((decision.reasons, decision.refused), ((), ()))
        rec = self.derive().s.record(decision.admitted[0])
        self.assessed(rec, "PASS")

    def test_frame_reading_is_admitted_and_covers_candidate_revisions(self):
        """R58/R70: READING in its located frame; covered reads current candidate-only revisions."""
        from ssds.dispatcher.realize import Budget
        from .test_phase_f_step9c_ii_iv import ASSESSOR_READ
        x, _ = self.candidate({"src/solver.py": "def step():\n    return 9\n",
                               "specs/conv.ssds-spec.toml": ASSESSOR_READ})
        self.bound_frame(x)
        ex = self.executor(Execution({"x": 1}, None, 0), Execution({"x": 0}, None, 0),
                           budget=Budget(base_seconds=0), writer=self.scratch_writer())
        item = self.frame_item(ex)
        first = ex.run(self.derive(), item)
        self.assertEqual((first.reasons, first.refused), ((), ()))
        q = self.derive().s.record(first.admitted[0])
        failure = self.assessed(q)
        self.move({"other.txt": "unrelated rebase before reading\n"})
        from ssds.derivation import frame_destination
        state = self.derive().s
        y, tree = frame_destination(state.h, state.n, transformation_of(state, x))
        from ssds.derivation.workflow import make
        rerun = make("REALIZE", {"obligation": item.obligation.target["obligation"], "frame": y}, item.obligation.params)
        second = ex.run(self.derive(), Run(rerun, "ci"))
        p = self.derive().s.record(second.admitted[0])
        reading = p["target"]["spec"]
        rec = judgment("EVIDENCE_ASSESSMENT", {"realization": p["id"], "obligation": failure["target"]["obligation"]},
                       "PASS", actor=self.human(), frame={"transformation": p["frame"]["transformation"]},
                       basis=[on_record(p["id"]), content("tests.conv", reading["rev"]),
                              on_record(q["id"], "identity"), on_record(failure["id"], "identity")],
                       fields={"mode": "DISCRIMINATING", "reading": reading, "observations": [
                           {"observation": p["id"], "reading": reading, "verdict": "PASS"},
                           {"observation": q["id"], "reading": reading, "verdict": "FAIL", "assessment": failure["id"]}]})
        from ssds.admission.request import request_message
        from ._fixtures import sshsig
        request = self.request(attested(rec))
        request["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(request))}}
        decision = self.admission.admit(request, self.head())
        if decision.reasons or decision.refused:
            raise AssertionError(decision)
        s = self.derive().s
        d = Support(frame_state(s.h, s.n, x, s))
        self.assertTrue(d.a.covered(p["id"], failure["id"], "tests.conv", reading["rev"]))
        # R70 keeps §6.8's candidate-own exception failed closed exactly in the ever-D1/D2 predicate.
        self.assertFalse(d.a.needs_r3(failure["id"]))
        from ssds.admission.authorize import _record_codes
        with mock.patch.object(type(s), "ever_authority", lambda state, unit: unit == "src"):
            self.assertTrue(d.a.needs_r3(failure["id"]))
            machine = with_id({**rec, "actor": agent("fresh"), "actor_class": "AGENT"})
            self.assertIn("AUTH_ACTOR", _record_codes(machine, None, d, None, None))
            self.assertNotIn("AUTH_ACTOR", _record_codes(rec, None, d, None, None))
        self.assertNotEqual(p["frame"]["transformation"], q["frame"]["transformation"], "L4b/F33's rebase boundary")
        other, _ = self.candidate()
        from ssds.admission.evidence import assessment_references
        alien = with_id({**rec, "frame": {"transformation": other}})
        state = self.derive()
        self.assertEqual(assessment_references(alien, state.s, {}, state.a), ["SCHEMA_UNSUPPORTED"],
                         "R70 never reads another enactment's failure")

    def test_candidate_changed_claim_has_a_fresh_eligible_assessor(self):
        """R71 / §5.10(b,f): frame ASSESS uses per-piece claim authors and excludes the realization lineage."""
        self.candidate()
        ex = self.executor(GOOD)
        decision = ex.run(self.derive(), self.frame_item(ex))
        self.assertEqual((decision.reasons, decision.refused), ((), ()))
        w = Workflow(self.derive())
        (assess,) = [o for o in w.obligations if o.kind == "ASSESS" and "frame" in o.target]
        self.assertIn(agent("maker"), w.judged_authors(assess))
        self.assertIn("agent:fresh-reviewer", w.eligible_judges(assess))


class FrameAddresses(unittest.TestCase):
    def test_importing_executor_keeps_the_scheduling_issue_facade(self):
        """R59's executor coexists with §26.1's scheduling facade regardless of import order."""
        import subprocess
        import sys
        result = subprocess.run([sys.executable, "-c", "import ssds.dispatcher as d; before = d.issue; "
                                 "from ssds.dispatcher.realize import Executor; "
                                 "assert callable(d.issue) and d.issue is before"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_two_pending_frames_have_distinct_evidence_identities(self):
        """R57: the same token in two pending items' frames has two addresses and obligation identities."""
        from ._scenario import Scenario
        from ._fixtures import tree
        f = ContractEvidenceFlow()
        other_manifest = MANIFEST[:MANIFEST.index('    [[unit]]\n    id = "src"')].replace("plan.work", "plan.other").replace("plans/work.md", "plans/other.md")
        f.sc = Scenario(MANIFEST + other_manifest,
                        {**FILES, "plans/work.md": plan_text(item_block()), "plans/other.md": plan_text(item_block())})
        f.accept_plan()
        sc = f.sc
        for unit in ("plan.other",):
            obj, item = unit + ".objective", unit + ".item"
            sc.admit(*attested(judgment("PLAN_ACCEPTANCE", {"units": [unit]}, "ACCEPTED",
                                       basis=[content(obj, sc.rev(obj)), content(item, sc.rev(item), "PLAN_CONTROL")],
                                       fields={"objective": {"unit": obj, "rev": sc.rev(obj)},
                                               "items": [{"unit": item, "rev": sc.rev(item)}]})))
        for n, item in enumerate(f.w().items.all):
            candidate = sc.add_tree(tree({**sc.files, "src/solver.py": f"def step():\n    return {n + 2}\n"}, sc.manifest))
            x = transformation_id(sc.head, candidate)
            task = f"pending-{n}"
            result = record("TASK_RESULT", target={"task": task, "base": sc.head, "candidate": candidate, "transformation": x},
                            outcome="COMPLETE", actor=agent("maker"), actor_class="AGENT", frame={"transformation": x}, fields={"slots": SLOTS})
            result["binding"] = dict(fresh(agent("maker"), task), obligation=item.obligation.id,
                                     item={"unit": item.unit, "rev": sc.rev(item.unit)})
            sc.admit(with_id(result))
        routes = evidence(f.w())
        self.assertEqual(len(routes), 2)
        oa, ob = routes
        self.assertNotEqual(oa.target["frame"], ob.target["frame"])
        self.assertEqual(oa.target["obligation"], ob.target["obligation"])
        self.assertNotEqual(oa.id, ob.id)



class Configuration(unittest.TestCase):
    def test_closed_configuration_for_new_and_admitted_payloads(self):
        """R60: exact {spec,fixed:[[nonempty name,nonempty value],...]}, absent allowed, same reader on history."""
        from .test_assessment import Runs
        r = Runs()
        real = r.run(r.tree("T0"), {"x": 2, "x_verdict": "PASS"})
        absent = with_id({**real, "fields": {k: v for k, v in real["fields"].items() if k != "configuration"}})
        self.assertTrue(read_realization(absent["id"], absent).well_formed)
        for conf in ({"spec": "spec", "fixed": []}, {"spec": "spec", "fixed": [["precision", "binary64"]]}):
            rec = with_id({**real, "fields": {**real["fields"], "configuration": conf}})
            self.assertTrue(read_realization(rec["id"], rec).well_formed)
        for conf in ({"regime": "open"}, {"spec": "spec", "fixed": [], "extra": 1},
                     {"spec": "", "fixed": []}, {"spec": "spec", "fixed": [["", "x"]]},
                     {"spec": "spec", "fixed": [["seed", 1]]}, None):
            with self.subTest(conf=conf):
                rec = with_id({**real, "fields": {**real["fields"], "configuration": conf}})
                self.assertFalse(read_realization(rec["id"], rec).well_formed)
                if conf is None:
                    continue  # outer schema rejects null before it can enter an admitted history
                r.sc.admit(rec)
                self.assertFalse(r.sc.derive().a.trusted(rec["id"]), "already admitted bytes use the same reader")


if __name__ == "__main__":
    unittest.main()
