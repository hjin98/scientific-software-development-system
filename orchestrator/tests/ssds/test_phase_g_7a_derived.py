"""T9: assembled run counting and ordinary cutover obligations (7a-R5/R6)."""
from ssds.derivation.cutover import records
from ssds.derivation.enactment import enactment_preflight
from ssds.ledger.read import CUTOVER_RULESET
from ._cutover4_dispatch_fixture import Cutover4DispatchFixture
from ._scenario import on_record
from .test_phase_g_7a_schema import LEGACY


class Derived(Cutover4DispatchFixture):
    def test_unchanged_tree_needs_a_new_admitted_revising_review(self):
        """T9; catalogue §10.2/§19.5, R6 table: the early exact slot stays in the old run.

        ACCEPT and ordinary GATE wait until a fresh task's result counts; the
        lifecycle is already the cutover decision, never a second GATE(cutover).
        """
        self.prepare_assessed()
        old = self.frame_workflow().s.runs.named(self.result["id"], "s1")
        self.assertEqual(self.task.envelope["governs"]["mode"], "LEGACY")
        self.assertEqual(self.result["governs"]["mode"], "LEGACY")
        self.cutover()
        w = self.frame_workflow()
        run = ("s1", "enactment:" + self.task.envelope["task_id"])
        self.assertEqual(w.s.runs.rid("s1"), run)
        self.assertEqual(w.s.runs.named(self.result["id"], "s1"), old)
        self.assertNotEqual(old, run)
        self.assertEqual(w.counting("s1"), [])
        due = {o.kind: o for o in w.obligations if w.subject_of(o) == "s1"}
        self.assertEqual(set(due), {"REVIEW_REVISION", "ACCEPT", "GATE"})
        for kind in ("ACCEPT", "GATE"):
            self.assertEqual(w.readiness(due[kind]).state, "WAITING")
            self.assertEqual(w.discharge(due[kind]), "OPEN")
            self.assertEqual(due[kind].params, {"run": list(run)})
        self.assertEqual(due["GATE"].target["gate"], "ordinary")
        self.assertEqual(len(records(w.s, self.task.envelope["task_id"], "s1")), 1)
        # Readiness and actual Admission must agree on the early result.
        from ._fixtures import record
        from ._scenario import attested, content
        early_accept = record("ACCEPTANCE", target=due["ACCEPT"].target, outcome="PASS", actor=self.human(),
                              frame={"transformation": self.x}, basis=[content("s1", w.s.cur("s1")),
                              on_record(self.result["id"], mode="standing")])
        refused = self.by_human(*attested(early_accept))
        self.assertNotIn(early_accept["id"], refused.admitted)
        self.assertIn("OBLIGATION_REVIEW_OPEN", dict(refused.refused)[early_accept["id"]])
        task, issued, text = self.dispatch()
        self.assertEqual(task.obligation_id, due["REVIEW_REVISION"].id)
        self.assertIn(b"NATIVE: ruleset ssds-rules/4", text)
        self.assertEqual(issued.envelope["governs"]["ruleset"], CUTOVER_RULESET)
        result = self.revising_result(issued)
        got = self.admit(self.signed(issued, [result]))
        self.assertIn(result["id"], got.admitted, got)
        w = self.frame_workflow()
        self.assertEqual(w.s.runs.named(result["id"], "s1"), run)
        self.assertEqual(w.counting("s1"), [result["id"]])
        self.assertFalse(w.of_kind("REVIEW_REVISION"))
        for o in w.of_kind("ACCEPT", "GATE"):
            self.assertEqual(w.readiness(o).state, "READY")
        accepted = self.acceptance("s1", frame=self.frame(), basis=[on_record(result["id"], mode="standing")])
        self.assertIn(accepted["id"], self.frame_workflow().d.acceptances("s1"))
        self.assertEqual(enactment_preflight(self.derive(), self.frame())[0].waiting_for, ())
        self.assertEqual(self.state().mode_spec("s1"), LEGACY)


class D1Derived(Derived):
    DOMAIN = "D1"


class Changed(Cutover4DispatchFixture):
    def test_changed_author_assessment_keeps_its_enactment_run(self):
        """T9; §10.2/§13.5, R6: changed AUTHOR exact complete slot counts across the record.

        The legacy brief remains frozen Core; its contract still owes the slot.
        """
        from ssds.interface.render import Renderer
        self.prepare_assessed(changed=True)
        brief = Renderer(self.w(), {}, lambda *_: None).brief(self.o)
        self.assertEqual(brief.form, "LEGACY")
        self.assertNotIn("inject:revising", brief.duties)
        self.assertIn("revision_assessments", self.w().items.of(self.o.id).required_slots)
        run = ("s1", "enactment:" + self.task.envelope["task_id"])
        self.assertEqual(self.frame_workflow().s.runs.named(self.result["id"], "s1"), run)
        self.cutover()
        w = self.frame_workflow()
        self.assertEqual(w.s.runs.named(self.result["id"], "s1"), run)
        self.assertEqual(w.counting("s1"), [self.result["id"]])
        self.assertFalse(w.of_kind("REVIEW_REVISION"))
        for o in w.of_kind("ACCEPT", "GATE"):
            self.assertEqual(w.readiness(o).state, "READY")
        self.acceptance("s1", frame=self.frame(), basis=[on_record(self.result["id"], mode="standing")])

    def test_new_enactment_over_identical_bytes_cannot_borrow_the_old_assessment(self):
        """T9; §7.6/§10.2, SD-26: identical triple is insufficient across producing tasks."""
        rev = self.prepare_assessed()
        self.cutover()
        _, issued, _ = self.dispatch()
        assessed = self.revising_result(issued)
        self.assertIn(assessed["id"], self.admit(self.signed(issued, [assessed])).admitted)
        original = self.saved_carrier()
        first_run = self.frame_workflow().s.runs.rid("s1")
        self.assertEqual(self.prepare_assessed(), rev)
        self.assertNotEqual(self.task.envelope["task_id"], original[2].envelope["task_id"])
        self.cutover()
        w = self.frame_workflow()
        self.assertNotEqual(w.s.runs.rid("s1"), first_run)
        self.assertEqual(w.counting("s1"), [])
        self.assertTrue(w.of_kind("REVIEW_REVISION"))
        self.assertFalse(w.s.runs.in_run(assessed["id"], "s1"))

    def test_absent_incomplete_and_none_do_not_answer_the_review(self):
        """T9; §10.2 complete/exact slot, §14.3: missing/partial/NONE is no assessment."""
        for value in ("absent", "incomplete", "none"):
            with self.subTest(slot=value):
                f = Cutover4DispatchFixture(methodName="runTest")
                try:
                    f.setUp()
                    f.prepare_assessed(changed=True, assessment=value)
                    f.cutover()
                    w = f.frame_workflow()
                    self.assertEqual(w.counting("s1"), [])
                    self.assertTrue(w.of_kind("REVIEW_REVISION"))
                    self.assertTrue(all(w.readiness(o).state == "WAITING" for o in w.of_kind("ACCEPT", "GATE")))
                    # A real later task supplies the missing slot; no record is edited.
                    _, issued, _ = f.dispatch()
                    r = f.revising_result(issued)
                    got = f.admit(f.signed(issued, [r]))
                    self.assertIn(r["id"], got.admitted, got)
                    self.assertEqual(f.frame_workflow().counting("s1"), [r["id"]])
                finally:
                    f.doCleanups()

    def test_nonstanding_exact_assessment_does_not_count(self):
        """T9; §10.2 counts requires base != F, even for an exact in-run AUTHOR result."""
        from ._scenario import challenge
        from ssds.derivation import F
        self.prepare_assessed(changed=True)
        self.cutover()
        c = challenge({"record": self.result["id"]}, actor=self.human())
        got = self.by_human(c)
        self.assertIn(c["id"], got.admitted, got)
        w = self.frame_workflow()
        self.assertEqual(w.d.base(self.result["id"]), F)
        self.assertEqual(w.counting("s1"), [])
        self.assertTrue(w.of_kind("REVIEW_REVISION"))
        self.assertTrue(all(w.readiness(o).state == "WAITING" for o in w.of_kind("ACCEPT", "GATE")))

    def test_old_run_gate_decision_is_ineligible_in_cutover_run(self):
        """T9; §10.2, Support.elig: admission-time run fences even an unchanged triple's gate."""
        from ._fixtures import record
        from ._scenario import content
        self.prepare_assessed()
        w = self.frame_workflow()
        s, scope, rev = w.s.subject_triple("s1")
        gate = record("GATE_DECISION", target={"gate": "ordinary", "subject": {
            "subject": s, "scope_id": scope, "rev": rev}, "core": "sha256:" + "c" * 64},
            outcome="ACCEPT", actor=self.human(), frame={"transformation": self.x},
            basis=[content(s, rev)], fields={"adequacy": "ADEQUATE", "qualification": "UNQUALIFIED"})
        got = self.by_human(gate)
        # The inherited ordinary-gate producer is still staged out. This is
        # explicitly a post-authentication derivation diagnostic, not a seeded
        # discharge or a claim that Admission admitted this gate.
        self.assertEqual((got.decision, got.reasons), ("REJECT", ()))
        self.assertEqual(dict(got.refused).get(gate["id"]), ("SCHEMA_UNSUPPORTED",))
        from dataclasses import replace
        from ssds.derivation.history import History
        from ssds.ledger.read import Chain, read_chain
        gate_position = got.position
        self.cutover()
        chain = read_chain(self.ledger, "demo")
        entries = list(chain.entries)
        entry = entries[gate_position]
        entries[gate_position] = replace(entry, entry={**entry.entry, "records": [gate]})
        h = History(Chain("demo", tuple(entries)), self.trees, ancestry=self.graph, parents=self.admission.parents)
        w = self.frame_workflow(h)
        self.assertNotEqual(w.s.runs.named(gate["id"], "s1"), w.s.runs.rid("s1"))
        self.assertNotIn(gate["id"], w.d.eligible_gate_decisions("s1", "ordinary"))


class D1Changed(Changed):
    DOMAIN = "D1"


class D3Derived(Cutover4DispatchFixture):
    DOMAIN = "D3"

    def test_d3_d4_owe_native_acceptance_without_revising_review(self):
        """T9; §10.2/§19.5: only D1/D2 owe REVIEW(s,r); D3 AUTHOR/D4 MIGRATE owe ACCEPT."""
        self.prepare_assessed()
        self.cutover()
        w = self.frame_workflow()
        self.assertFalse(w.of_kind("REVIEW_REVISION"))
        self.assertTrue(w.of_kind("ACCEPT"))
        self.assertTrue(all(w.readiness(o).state == "READY" for o in w.of_kind("ACCEPT", "GATE")))
        task, issued, text = self.dispatch("ACCEPT")
        self.assertIn(b"NATIVE: ruleset ssds-rules/4", text)
        self.assertEqual(issued.envelope["contract_revision"], {"system": "ACCEPT", "version": CUTOVER_RULESET})


class D4Derived(D3Derived):
    DOMAIN = "D4"


class Revalidation(Cutover4DispatchFixture):
    def test_cutover_uses_revision11_review_recovery_and_carries_its_revocation(self):
        """T9/T13 assembly precondition; revision 11 rows 1/3, SD-241/244/245.

        A passing review is revoked through real Admission; its real recovery
        brief and selector carry that fact and a new signed task completes it.
        No seeded discharge or replacement workflow bypasses the final owner.
        """
        from .test_gate_lift_l9_review_family import Revocation
        from .test_gate_lift_l9c import NONE_FOUND
        from ._fixtures import record
        from ssds.dispatcher.schedule import select_judge
        self.prepare_assessed(changed=True)
        self.cutover()
        self.review()
        w = self.frame_workflow()
        o = next(o for o in w.of_kind("REVIEW") if o.target == {"transformation": self.x})
        reviewed = w.answer(o)
        self.assertIsNotNone(reviewed)
        self.assertEqual(w.discharge(o), "DISCHARGED")
        # Reuse only the test helper for signing; all semantic owners execute.
        Revocation.revoke(self, reviewed)
        w = self.frame_workflow()
        routes = [o for o in w.of_kind("REVALIDATE") if o.target == {"record": reviewed}]
        self.assertEqual(len(routes), 1, "SD-241: a revoked pending review requires its recovery route")
        route = routes[0]
        self.assertEqual(w.readiness(route).state, "READY")
        self.assertEqual({e["kind"] for e in w.briefing.carried(route)}, {"CHALLENGE", "ADJUDICATION"})
        self.assertIsNotNone(select_judge(w, route))
        _, issued, text = self.dispatch("REVALIDATE")
        self.assertIn(b"ssds-rules/4", text)
        verdict = self.bind(record("REVIEW", target={"transformation": self.x}, frame={"transformation": self.x},
                                   outcome="PASS", basis=w.s.record(reviewed)["basis"]), issued)
        result = self.bind(record("TASK_RESULT", target={"task": issued.envelope["task_id"]}, outcome="COMPLETE",
                                  frame={"transformation": self.x}, fields={"slots": dict(NONE_FOUND)}), issued)
        got = self.admit(self.signed(issued, [verdict, result]))
        self.assertEqual(got.refused, (), got)
        self.assertIn(verdict["id"], got.admitted, got)
        w = self.frame_workflow()
        self.assertEqual(w.discharge(o), "DISCHARGED")
        self.assertFalse([o for o in w.of_kind("REVALIDATE") if o.target == {"record": reviewed}])

    def human_signed(self, records):
        from .test_gate_lift_l9_review_family import Revocation
        return Revocation.human_signed(self, records)


class FrameTaskClaim(Cutover4DispatchFixture):
    DOMAIN = "D3"

    def extra_policy(self):
        # An ordinary non-gated acceptance isolates the request's discharge
        # predicate from the inherited, unsupported gate producer.
        h = self.human()
        return (f'[domains.D3]\nacceptors = ["class:AGENT", "{h}"]\n'
                f'humans = ["{h}"]\ncutover_holders = ["{h}"]\n')

    def test_answered_frame_obligation_keeps_its_context_for_the_claim(self):
        """T13 real request boundary; §7.5, §8.3 step 7, §10.4: judge the claimed discharge in its frame.

        A passing acceptance removes ACCEPT from derivation. That disappearance
        must not make the trial check its own claim in the still-legacy state.
        """
        from ._fixtures import record
        from ._scenario import content
        from .test_gate_lift_l9c import NONE_FOUND
        self.prepare_assessed(changed=True)
        self.cutover()
        task, issued, _ = self.dispatch("ACCEPT")
        w = self.frame_workflow()
        o = next(o for o in w.of_kind("ACCEPT") if o.id == task.obligation_id)
        verdict = self.bind(record("ACCEPTANCE", target=o.target, outcome="PASS", frame={"transformation": self.x},
                                   basis=[content("s1", w.s.cur("s1"))]), issued)
        result = self.bind(record("TASK_RESULT", target={"task": issued.envelope["task_id"]}, outcome="COMPLETE",
                                  frame={"transformation": self.x}, fields={"slots": dict(NONE_FOUND)}), issued)
        request = self.signed(issued, [verdict, result], extra={"claims": [o.id]})
        got = self.admit(request)
        self.assertEqual((got.decision, got.reasons, got.refused), ("ACCEPT", (), ()), got)
        self.assertTrue({verdict["id"], result["id"]} <= set(got.admitted))
        w = self.frame_workflow()
        self.assertNotIn(o.id, {n.id for n in w.obligations})
        self.assertEqual(w.discharge(o), "DISCHARGED")
        self.assertEqual(self.state().mode_spec("s1"), LEGACY)
