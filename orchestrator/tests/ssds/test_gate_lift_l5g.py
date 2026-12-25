"""L5g's carried and assembled qualification (gate-lift plan revision 73, §4.7).

Governing SSDP version: 7.2.1. Synthetic records install pending candidates while
L7 still gates integration; execution, scheduling, issuing and Admission stay real.
Only child-process execution is a deterministic fixture. No real ledger is used.
"""
from __future__ import annotations

import json
import unittest

from ssds.admission.engine import step8_codes
from ssds.derivation import Support, Workflow, collateral, frame_state
from ssds.ledger.read import with_id

from ._fixtures import record, tree
from ._scenario import HUMAN_B, OWNER, Scenario, agent, attested, content, judgment, submit
from .test_assessment import BAD, GOOD, OBL, POLICY, UNITS, Runs
from .test_gate_lift_l5e import assess
from . import test_gate_lift_l5c as execution
from . import test_admission_requests as requests
from . import test_phase_f_step6c as accepting


def comparison(sc, x):
    s = sc.derive().s
    head, framed = Support(s), Support(frame_state(s.h, s.n, x, s))
    written = set(framed.s.frame.write_set)
    return head, framed, collateral(head, framed, x, written)


def evidence_run():
    r = Runs()
    assess(r, r.run(r.tree("T0"), GOOD), "PASS")
    return r


class CollateralCarries(unittest.TestCase):
    def test_exemption_follows_transitive_prerequisites_only_and_requires_every_gate(self):
        """R65 / §8.3 step 8: subject-to-object transitive prerequisites and
        prospective acceptance exempt; unrelated/reversed reach and a missing gate do not."""
        extra = '''
[[unit]]
id = "authority"
kind = "D3"
scope = [{ path = "authority.md" }]
[[unit]]
id = "middle"
kind = "D3"
scope = [{ path = "middle.md" }]
'''
        for relation, gates, exempt in (("transitive", False, True), ("unrelated", False, False),
                                         ("reversed", False, False), ("transitive", True, False)):
            with self.subTest(relation=relation, missing_gate=gates):
                r = Runs()
                files = {**r.files, "authority.md": "# Authority\n", "middle.md": "# Middle\n"}
                if relation == "transitive":
                    files["a.py"] += "# ssds:rel DEPENDS_ON middle\n"
                    files["middle.md"] += "<!-- ssds:rel DEPENDS_ON authority -->\n"
                elif relation == "unrelated":
                    files["a.py"] += "# ssds:rel DEPENDS_ON middle\n"
                else:
                    files["authority.md"] += "<!-- ssds:rel DEPENDS_ON middle -->\n"
                    files["middle.md"] += "<!-- ssds:rel DEPENDS_ON code -->\n"
                # Equal layers make the reversed dependency structurally legal.
                manifest = UNITS.replace('kind = "D4"', 'kind = "D3"') + extra
                policy = POLICY.replace("domains.D4", "domains.D3")
                if gates:
                    policy = policy.replace("evidence = true", 'evidence = true\ngates = ["review"]')
                r.sc = Scenario(manifest, files, policy=policy)
                r.trees, r.completeness = {"T0": r.sc.head}, {}
                assess(r, r.run(r.sc.head, GOOD), "PASS")
                x, _, _ = submit(r.sc, {"a.py": files["a.py"] + "v = 2\n",
                                      "authority.md": files["authority.md"] + "revised\n"}, agent("maker"), "t")
                s = r.sc.derive().s
                fs = frame_state(s.h, s.n, x, s)
                self.assertTrue(fs.frame.exists)
                acceptance = judgment("ACCEPTANCE", {"subject": "authority", "scope_id": fs.view.scope_id("authority"), "rev": fs.cur("authority")}, "PASS", actor=HUMAN_B,
                                      frame={"transformation": x}, basis=[content("authority", fs.cur("authority"))])
                r.sc.admit(*attested(acceptance))
                head, framed, falls = comparison(r.sc, x)
                self.assertTrue(head.prospectively_accepted(x, "authority"))
                self.assertEqual([f.verdict for f in falls if f.subject == "code"], [] if exempt else ["UNRERUN"])
                self.assertEqual(step8_codes(head, framed, x, set(framed.s.frame.write_set)),
                                 set() if exempt else {"OBLIGATION_EVIDENCE_UNRERUN"})

    def test_step_eight_on_empty_unmoved_and_merge_branches(self):
        """R65 and I5: the same comparison reads each branch's actual frame/write set."""
        for branch in ("empty", "unmoved", "merge"):
            with self.subTest(branch=branch):
                r = evidence_run()
                x, _, _ = submit(r.sc, {} if branch == "empty" else {"a.py": "v = 3\n"}, agent("maker"), "t")
                if branch in ("empty", "merge"):
                    r.sc.absorb({"unrelated.txt": "move\n"})
                head, framed, falls = comparison(r.sc, x)
                from ssds.derivation import icommit_spec, transformation_of
                spec = icommit_spec(transformation_of(head.s, x), r.sc.head, r.sc.trees.__getitem__, head.s.h.manifest_path, "demo")
                self.assertEqual(spec.branch, branch)
                self.assertEqual([f.verdict for f in falls], [] if branch == "empty" else ["UNRERUN"])
                self.assertEqual(step8_codes(head, framed, x, set(framed.s.frame.write_set)),
                                 set() if branch == "empty" else {"OBLIGATION_EVIDENCE_UNRERUN"})

    def test_structural_only_ownership_effect_is_compared(self):
        """R65/R66: effect-keyed writes include ownership changes even when no code bytes move."""
        r = evidence_run()
        manifest = UNITS.replace('scope = [{ path = "a.py" }]',
                                 'scope = [{ path = "a.py" }, { path = "extra.py" }]')
        r.sc.files["extra.py"] = "extra = 1\n"
        # Put the additional file at the head before constructing the candidate.
        r.sc.absorb({"extra.py": "extra = 1\n"})
        base = r.sc.head
        cand = r.sc.add_tree(tree(r.sc.files, manifest))
        from ssds.ledger.read import transformation_id
        from ._scenario import fresh
        x = transformation_id(base, cand)
        result = record("TASK_RESULT", target={"task": "struct", "base": base, "candidate": cand, "transformation": x},
                        outcome="COMPLETE", actor=agent("maker"), actor_class="AGENT", frame={"transformation": x})
        result["binding"] = fresh(agent("maker"), "struct")
        r.sc.admit(with_id(result))
        head, framed, falls = comparison(r.sc, x)
        self.assertIn("code", framed.s.frame.write_set)
        self.assertEqual(r.sc.trees[base]["a.py"], r.sc.trees[cand]["a.py"])
        self.assertTrue(framed.s.frame.structure_delta)
        # The broadened ownership invalidates the old completeness bound.
        self.assertEqual([(f.subject, f.term, f.verdict) for f in falls], [("code", "ev", "UNRERUN")])
        self.assertEqual(step8_codes(head, framed, x, set(framed.s.frame.write_set)), {"OBLIGATION_EVIDENCE_UNRERUN"})

    def test_sc2_stale_immateriality_is_regression_without_a_current_head_run(self):
        """§4.7 SC2 / R65: an immaterial failure's disposition made stale by X
        gives qual T->P, REGRESSION, even with no realization current at the head."""
        r = Runs()
        failed = r.fail(r.run(r.tree("T0"), BAD))
        r.sc.absorb({"a.py": "v = 2\n", "context.md": "current\n"})
        # The failure continues to cap qual despite its realization no longer holding.
        immaterial = judgment("IMMATERIALITY", {"records": [failed["id"]]}, "IMMATERIAL", actor=OWNER,
                              basis=[content("code", r.sc.rev("code"))])
        r.sc.admit(*attested(immaterial))
        d = r.sc.derive()
        self.assertFalse(any(d.current(rid) for rid in d.s.of_kind("REALIZATION")))
        self.assertEqual(d.a.qual("code", d.values.get, d.base, d.j.nonind), 2)
        x, _, _ = submit(r.sc, {"a.py": "v = 3\n"}, agent("maker"), "t-sc2")
        head, framed, falls = comparison(r.sc, x)
        self.assertEqual(framed.current(immaterial["id"]), 0)
        self.assertEqual([(f.subject, f.term, f.head, f.frame, f.verdict) for f in falls],
                         [("code", "qual", 2, 1, "REGRESSION")])
        self.assertEqual(step8_codes(head, framed, x, set(framed.s.frame.write_set)), {"REGRESSION"})

    def test_making_a_judgment_noncurrent_is_not_regression(self):
        """§8.3 step 8 last sentence: judgment currency alone is no evidence regression."""
        r = Runs()
        accepted = judgment("ACCEPTANCE", r.sc.triple("code"), "PASS", actor=HUMAN_B,
                            basis=[content("code", r.sc.rev("code"))])
        r.sc.admit(*attested(accepted))
        x, _, _ = submit(r.sc, {"a.py": "v = 3\n"}, agent("maker"), "t")
        head, framed, falls = comparison(r.sc, x)
        self.assertGreater(head.current(accepted["id"]), 0)
        self.assertEqual(framed.current(accepted["id"]), 0)
        self.assertEqual(falls, [])
        self.assertEqual(step8_codes(head, framed, x, set(framed.s.frame.write_set)), set())


class Assembled(execution.FrameFixture):
    fail = unittest.TestCase.fail
    def held(self):
        return self.admission.qualification(self.chain())

    def issue_assess(self, real):
        """R57/R58: resolve the frame ASSESS through scheduler, brief and issuer."""
        from ssds.dispatcher import brief_for, issue, would_issue
        from ssds.dispatcher.journal import Journal
        from ssds.interface.render import brief_digest
        if not hasattr(self, "issuer"):
            from ssds.dispatcher.issue import Issuer
            self.issuer = Issuer(self.home, "demo")
            self.lifecycle("REGISTER", self.issuer.trust_root())
        w = Workflow(self.derive())
        o = next(o for o in w.obligations if o.kind == "ASSESS" and o.target.get("realization") == real["id"])
        tasks = would_issue(self.chain(), self.trees, self.held())
        task = next(t for t in tasks if t.obligation_id == o.id)
        text = brief_for(self.chain(), self.trees, self.held(), task, "HARNESS", lambda source, path: None)
        issued = issue(Journal(self.home, "demo"), self.issuer, task, self.held(), workflow=w,
                       governs={"mode": "LEGACY", "protocol": "7.2.1"}, route="HARNESS", brief=text)
        self.assertEqual(issued.envelope["obligation_id"], o.id)
        self.assertEqual(issued.envelope["brief"], brief_digest(text))
        self.assertIn(real["id"].encode(), text)
        frame = {"transformation": o.target["frame"]}
        if o.target["frame"] != real["frame"]["transformation"]:
            from ssds.derivation import icommit_spec, transformation_of
            x = real["frame"].get("rebases", real["frame"]["transformation"])
            spec = icommit_spec(transformation_of(w.s, x), self.head(), self.trees, w.s.h.manifest_path, "demo")
            frame |= {"base": self.head(), "candidate": spec.commit, "adopts": [], "rebases": x}
            writer = self.scratch_writer()
            writer.write(spec, o.target["frame"])
        # Answer the issued obligation with a fresh agent credential, through real Admission.
        from ssds.admission.request import binding_digest
        from ._scenario import on_record
        reading = real["target"]["spec"]
        rec = judgment("EVIDENCE_ASSESSMENT", {"realization": real["id"], "obligation": o.params["obligation"]},
                       "PASS", actor=agent(task.task_id), actor_class="AGENT", frame=frame,
                       basis=[on_record(real["id"]), content(reading["unit"], reading["rev"])],
                       fields={"mode": "ORDINARY", "reading": reading},
                       binding={"task": task.task_id, "obligation": o.id, "role": task.holder,
                                "lineage": [issued.attestation["session"]], "lineage_class": "ATTESTED_FRESH",
                                "envelope": binding_digest(issued.binding()), "item": task.contract_revision})
        from .test_gate_lift_l3b import CLEAN_SLOTS
        result = requests.RequestFixture.bind(self, record("TASK_RESULT", target={"task": task.task_id},
                                                           outcome="COMPLETE", fields={"slots": CLEAN_SLOTS}), issued)
        req = self.request([rec, result])
        req["binding"] = issued.binding(req)
        decision = self.admission.admit(req, self.head())
        self.assertEqual((decision.reasons, decision.refused), ((), ()), decision)
        self.assertIn(rec["id"], decision.admitted)
        Journal(self.home, "demo").finished(task.task_id)
        return rec

    def assert_conformance(self, x, clean):
        w = Workflow(self.derive())
        item = next(i for i in w.items.all if i.pending and i.pending.transformation == x)
        c = w.conformance(item.current_result(item.pending))
        self.assertEqual(c.clean, clean, c.hits)

    def test_candidate_only_specification_runs_and_its_issued_assessment_closes_conformance(self):
        """Assembled/R57-R59/R67: candidate-only EVIDENCE_SPEC -> Executor ->
        admitted REALIZATION -> scheduled/issued ASSESS -> real Admission -> clean current result."""
        # The declaration/claim relation only exists in C, not at the admitted head.
        self.move({"specs/conv.toml": "# no evidence relation at head\n"})
        x, cand = self.candidate({"src/solver.py": "def step():\n    return 2\n",
                                  "specs/conv.toml": execution.FILES["specs/conv.toml"]})
        self.assert_conformance(x, False)
        ex = self.executor(execution.GOOD)
        run = self.frame_item(ex)
        self.assertEqual(run.obligation.params["spec"]["rev"], execution.TreeView(self.trees(cand), self.derive().s.view.structure).rev("tests.conv"))
        decision = ex.run(self.derive(), run)
        self.assertEqual((decision.reasons, decision.refused), ((), ()), decision)
        real = self.derive().s.record(decision.admitted[0])
        self.issue_assess(real)
        self.assert_conformance(x, True)

    def test_head_move_in_flight_keeps_bounded_run_and_assessment_applicable(self):
        """Assembled/R59/R67: unrelated head move during real Executor work;
        bounded observation and admitted assessment still serve X's current result."""
        x, _ = self.candidate()
        self.bound_frame(x)
        ex = self.executor()
        owner = self
        class Moving(execution.FakeSandbox):
            def execute(self, *args):
                owner.move({"unrelated.txt": "head moved during work\n"})
                return execution.GOOD
        ex.sandbox = Moving()
        decision = ex.run(self.derive(), self.frame_item(ex))
        self.assertEqual((decision.reasons, decision.refused), ((), ()), decision)
        real = self.derive().s.record(decision.admitted[0])
        self.assertLess(real["fields"]["execution"]["start"], real["fields"]["execution"]["end"])
        self.issue_assess(real)
        self.assert_conformance(x, True)


class RecordsOnlyAdoption(requests.RequestFixture):
    def adoption_with_read(self, intersecting):
        from ssds.admission.engine import Admission
        from ssds.content import decl_to_json
        from ssds.derivation import derive
        from ssds.ledger.read import read_chain
        from ._fixtures import commit
        from ._scenario import designated
        from .test_phase_f_step4c import _decl_value
        # A historical INCOMPLETE run is deliberately not current or complete;
        # F42 still includes it. Installation is fixture setup, not an admission claim.
        support = derive(read_chain(self.home.ledger_repository("demo"), "demo"), self.trees)
        unit, term = ("code", {"prefix": "src/"}) if intersecting else ("guide", {"path": "guide.md"})
        real = judgment("REALIZATION", {"spec": {"unit": "code", "rev": support.s.cur("code")}, "claim": []},
                        "INCOMPLETE", actor="machinery:runner@ed25519:fixture", actor_class="MACHINERY",
                        basis=[content("guide", support.s.cur("guide"))],
                        fields={"execution": designated({"tree": self.baseline, "incomplete": "CRASHED",
                                                         "units": [{"unit": unit, "rev": support.s.cur(unit),
                                                                    "terms": [[term, "sha256:" + "0" * 64]]}]}),
                                "configuration": {"spec": "code", "fixed": []}})
        chain = read_chain(self.home.ledger_repository("demo"), "demo")
        entry = self.admission.admission_entry(chain.entries[-1], self.baseline, "sha256:" + "a" * 64,
                                               "ACCEPT", (), [real], (), self.baseline)
        self.admission.commit(entry, chain.entries[-1])
        (self.product / ".ssds/manifest.toml").write_text(accepting.Adoption.WIDE)
        (self.product / "lib").mkdir()
        (self.product / "lib/x.py").write_text("x = 1\n")
        (self.product / "guide.md").write_text((self.product / "guide.md").read_text() + "new context\n")
        obs = commit(self.product, "foreign scope widening")
        admission = Admission(self.home, "demo", self.trees, product=self.product)
        sign = lambda records, **kw: accepting.Adoption.signed_by_human(self, records, **kw)
        observed = admission.admit(sign([with_id({**requests.finding(), "actor": self.human()})]), obs)
        self.assertEqual(observed.reasons, ())
        before = derive(read_chain(self.home.ledger_repository("demo"), "demo"), self.trees)
        self.assertEqual(before.current(real["id"]), 0)
        key = ("code", "scope")
        absorption, value = before.s.current_delta(key)
        element = {"absorption": absorption, "key": list(key), "value": _decl_value(decl_to_json({key: value}), key)}
        absorb = with_id({**record("INTAKE_DISPOSITION", target={"absorption": absorption, "key": list(key)},
                                   outcome="ABSORB"), "actor": self.human()})
        decision = admission.admit(sign([absorb], adopted_deltas=[element], base_commit=obs), obs)
        after = derive(read_chain(self.home.ledger_repository("demo"), "demo"), self.trees)
        return decision, before, after, key, value

    def test_intersecting_historical_realization_refuses_adoption_through_admission(self):
        """R66/F42/SD-72: any admitted run reading the structural write set
        holds a records-only adoption SCHEMA_UNSUPPORTED, even stale/incomplete."""
        decision, before, after, key, _ = self.adoption_with_read(True)
        self.assertEqual((decision.decision, decision.reasons), ("REJECT", ("SCHEMA_UNSUPPORTED",)))
        self.assertEqual(after.s.h.sigma(after.s.n)[key], before.s.h.sigma(before.s.n)[key])
        self.assertIsNotNone(after.s.current_delta(key))

    def test_nonintersecting_realization_allows_adoption_through_admission(self):
        """R66/F42/SD-72: a realization reading none of the adoption's write set
        does not gate it; real Admission adopts the quarantined delta."""
        decision, _, after, key, value = self.adoption_with_read(False)
        self.assertEqual((decision.decision, decision.reasons), ("ACCEPT", ()))
        self.assertEqual(after.s.h.sigma(after.s.n)[key], value)
        self.assertIsNone(after.s.current_delta(key))


class TwoFrames(execution.FrameFixture):
    fail = unittest.TestCase.fail
    held = Assembled.held
    issue_assess = Assembled.issue_assess
    assert_conformance = Assembled.assert_conformance

    def write(self, files):
        super().write(files)
        if ".ssds/manifest.toml" in files:
            from .test_lint import item_block
            path = self.product / "plans/work.md"
            block = item_block(write_scope='["src/", "specs/"]', affected='["src/", "specs/"]')
            block = block.replace('item = "work"', 'item = "work2"').replace('ref = "#item"', 'ref = "#item2"')
            # Both obligations use the same declared evidence, independently in their own candidate.
            path.write_text(path.read_text() + '\n## Item2\n\nImplement another candidate.\n\n### o1\n\nSecond obligation.\n\n```ssds-item\n' + block + '```\n')
            mp = self.product / ".ssds/manifest.toml"
            mp.write_text(mp.read_text() + '\n[[unit]]\nid = "plan.work.item2"\npart_of = "plan.work"\nsubject = false\nscope = [{ file = "plans/work.md", heading = ["Item2"] }]\n')

    def setUp(self):
        super().setUp()
        s = self.derive().s
        rec = judgment("PLAN_ACCEPTANCE", {"units": ["plan.work"]}, "ACCEPTED", actor=self.human(),
                       basis=[content("plan.work.objective", s.cur("plan.work.objective")),
                              content("plan.work.item", s.cur("plan.work.item"), "PLAN_CONTROL"),
                              content("plan.work.item2", s.cur("plan.work.item2"), "PLAN_CONTROL")],
                       fields={"objective": {"unit": "plan.work.objective", "rev": s.cur("plan.work.objective")},
                               "items": [{"unit": u, "rev": s.cur(u)} for u in ("plan.work.item", "plan.work.item2")]})
        self.install(*attested(rec))

    def candidate_for(self, unit, number):
        from ._fixtures import commit, git
        from ._scenario import fresh
        from .test_routes import SLOTS
        from ssds.ledger.read import transformation_id
        base = self.head()
        git(self.product, "checkout", "--quiet", base)
        self.write({"src/solver.py": f"def step():\n    return {number}\n"})
        cand = commit(self.product, f"candidate {number}")
        x = transformation_id(base, cand)
        item = next(i for i in Workflow(self.derive()).items.all if i.unit == unit)
        task = f"candidate-{number}"
        result = record("TASK_RESULT", target={"task": task, "candidate": cand, "base": base, "transformation": x},
                        outcome="COMPLETE", actor=agent("maker"), actor_class="AGENT", frame={"transformation": x},
                        fields={"slots": SLOTS})
        result["binding"] = dict(fresh(agent("maker"), task), obligation=item.obligation.id,
                                 item={"unit": unit, "rev": self.derive().s.cur(unit)})
        self.install(with_id(result))
        git(self.product, "checkout", "--quiet", base)
        return x

    def test_two_pending_frames_execute_and_assess_without_cross_closing(self):
        """Assembled/R57-R58/R61/R67: simultaneous candidates keep distinct
        obligation identities; one frame's admitted evidence never closes the other's conformance."""
        xs = [self.candidate_for("plan.work.item", 2), self.candidate_for("plan.work.item2", 3)]
        self.assertEqual({i.pending.transformation for i in Workflow(self.derive()).items.all}, set(xs))
        ex = self.executor(execution.GOOD, execution.GOOD)
        runs = [r for r in ex.runs(self.derive()) if r.obligation.kind == "REALIZE" and r.obligation.target.get("frame") in xs]
        self.assertEqual(len(runs), 2)
        self.assertEqual(len({r.obligation.id for r in runs}), 2)
        for n, x in enumerate(xs):
            self.assert_conformance(x, False)
            run = next(r for r in ex.runs(self.derive()) if r.obligation.kind == "REALIZE" and r.obligation.target.get("frame") == x)
            decision = ex.run(self.derive(), run)
            self.assertEqual((decision.reasons, decision.refused), ((), ()), decision)
            real = self.derive().s.record(decision.admitted[0])
            self.assertEqual(real["frame"], {"transformation": x})
            self.issue_assess(real)
            self.assert_conformance(x, True)
            if n == 0:
                self.assert_conformance(xs[1], False)


class ItemAndPartCollateral(unittest.TestCase):
    def test_item_and_partition_share_subjects_keep_the_step_eight_obligation(self):
        """R65 / §8.3 step 8: item and part obligations do not hide their
        subjects' evidence; a different request changing its reads owes the rerun."""
        from .test_partition import NOTES, PartFlow, plan
        from .test_lint import FILES, MANIFEST
        for partitioned in (False, True):
            with self.subTest(partitioned=partitioned):
                f = PartFlow()
                r = Runs()
                from .test_lint import SECONDARY
                text = plan().replace('kind = "DOCUMENT"', 'kind = "IMPLEMENT"').replace('"records.md"', '"a.py"')
                text = text.replace('verifier = "REVIEW"', 'verifier = "REVIEW"\nsecondary = ' + SECONDARY)
                text = text.replace('id = "o1"\nstatement = { ref = "#o1" }\nverifier = "REVIEW"',
                                    'id = "o1"\nstatement = { ref = "#o1" }\nverifier = { evidence = "spec", runner = "ci" }')
                f.sc = Scenario(MANIFEST + NOTES + UNITS, {**FILES, **r.files, "plans/work.md": text,
                                                          "notes/a.md": "a\n", "notes/b.md": "b\n"}, policy=POLICY)
                f.accept_plan()
                self.assertEqual(f.w().s.plans.item_lint("plan.work.item"), ())
                if partitioned:
                    f.spend(f.item().obligation, "a.py")
                    f.partition(f.budget_decision(f.item()), [(["o1"], ["code"]), (["o2", "o3"], ["notes.a", "notes.b"])])
                    self.assertEqual(len(f.item().parts), 2)
                    owner = next(p for p in f.item().parts if "code" in p.share[3])
                else:
                    owner = f.item()
                self.assertIn("code", owner.write_units)
                identity = owner.obligation.id
                r.sc, r.trees, r.completeness = f.sc, {"T0": f.sc.head}, {}
                assess(r, r.run(f.sc.head, GOOD), "PASS")
                x, _, _ = submit(f.sc, {"a.py": "v = 9\n"}, agent("other-maker"), "other-item")
                head, framed, falls = comparison(f.sc, x)
                self.assertEqual([(fall.subject, fall.term, fall.verdict) for fall in falls], [("code", "ev", "UNRERUN")])
                self.assertEqual(step8_codes(head, framed, x, set(framed.s.frame.write_set)), {"OBLIGATION_EVIDENCE_UNRERUN"})
                w = f.w()
                owners = list(w.items.all) + [p for i in w.items.all for p in i.parts]
                self.assertIn(identity, [i.obligation.id for i in owners])


class AdmittedIdentity(unittest.TestCase):
    def test_original_admitted_obligation_dump_is_unchanged(self):
        """R57 / Assembled: the admitted state's entire obligation dump stays
        byte-identical to c6266d03 on a fixture without pending candidates."""
        import dataclasses
        import hashlib
        r = Runs()
        r.fail(r.run(r.tree("T0"), BAD))
        w = Workflow(r.sc.derive())
        self.assertFalse(any(i.pending for i in w.items.all))
        self.assertFalse(any("frame" in o.target for o in w.obligations))
        dumped = json.dumps([dataclasses.asdict(o) for o in w.obligations], sort_keys=True, indent=2) + "\n"
        # Generated independently with c6266d03's archived src; before/after
        # dumps and their byte comparison are retained with the L5g report.
        self.assertEqual(hashlib.sha256(dumped.encode()).hexdigest(),
                         "c96011c3c175917cbe8f96b7514f2fcc6825ae662acb6bf27e07dd6c50ca9034")


class IssuedContractLookup(unittest.TestCase):
    def test_only_the_exact_obligation_at_a_known_issue_basis_supplies_a_contract(self):
        """R57/R58: closed evidence tasks retain their issued system contract;
        an invented obligation or unavailable issue basis supplies none."""
        from ._scenario import fresh, store
        from .test_gate_lift_l3b import CLEAN_SLOTS
        for mode in ("exact", "wrong_obligation", "missing_basis"):
            with self.subTest(mode=mode):
                r = Runs()
                real = r.run(r.tree("T0"), GOOD)
                w = Workflow(r.sc.derive())
                o = next(o for o in w.obligations if o.kind == "ASSESS" and o.target["realization"] == real["id"])
                envelope = store(r.sc, {"envelope": {"issued_at_position": w.s.n}})
                assess(r, real, "PASS")  # closes the live ASSESS
                binding = dict(fresh(agent("reviewer"), "assess-task"), role="REVIEWER",
                               obligation=o.id if mode != "wrong_obligation" else "sha256:" + "e" * 64,
                               envelope=envelope if mode != "missing_basis" else "sha256:" + "f" * 64,
                               item={"system": "ASSESS", "version": "ssds-rules/1"})
                result = judgment("TASK_RESULT", {"task": "assess-task"}, "COMPLETE", actor=agent("reviewer"),
                                  actor_class="AGENT", fields={"slots": CLEAN_SLOTS}, binding=binding)
                r.sc.admit(result)
                w = Workflow(r.sc.derive())
                self.assertFalse(any(x.kind == "ASSESS" for x in w.obligations))
                self.assertEqual(w.conformance(result["id"]).contract[0] is not None, mode == "exact")


if __name__ == "__main__":
    unittest.main()
