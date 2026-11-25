"""7a slice 3: prospective structure, tenure, run and §7.6 proof at the real owners.

T9/T13 assembled assessment/Dispatcher readiness is expressly left to slice 4.
"""

from dataclasses import replace

from ssds.derivation import F, State, Support, Workflow
from ssds.derivation.enactment import enactment_preflight
from ssds.derivation.frames import Frame, Transformation, frame_state, integration_target
from ssds.derivation.history import History
from ssds.ledger.read import Chain, CUTOVER_RULESET, read_chain, with_id
from ._cutover_fixture import CutoverFixture
from ._fixtures import record
from ._scenario import attested, content
from .test_phase_g_7a_schema import LEGACY, NATIVE


class Prospective(CutoverFixture):
    def test_records_only_adoption_cannot_borrow_pending_cutover(self):
        """T8/N7; 7a-R4/R5, catalogue §7.5/§18.4: adoption has no producing enactment.

        At the real adoption-frame constructor, even the same head and ledger
        cannot give a records-only proposal another carrier's prospective mode
        or tenure start. This supplied same-kind delta claims no absorption or
        adoption Admission; its purpose is the frame/enactment discriminator.
        """
        from ssds.derivation.structural import adoption_frame

        self.prepare()
        self.cutover()
        self.assertEqual(self.frame().structural.tenure_starts, ("s1",))
        state = self.state()
        elements = [{"absorption": "sha256:" + "1" * 64, "key": ["design", "kind"], "value": "D3"}]
        frame = adoption_frame(state, self.head(), elements)
        self.assertIsNone(frame.enactment)
        self.assertFalse(frame.cutovers)
        self.assertEqual(frame.mode_spec("s1"), LEGACY)
        self.assertEqual(frame.structural.tenure_starts, ())

    def test_mode_only_frame_is_native_with_missing_proof_but_admitted_mode_stays(self):
        """T8/T10; §7.4/§7.6/§19.5: missing acceptance waits without destroying the frame or enacting tenure."""
        original = self.prepare()
        state = self.state()
        old_run = state.runs.named(self.result["id"], "s1")
        self.cutover()
        admitted = self.state()
        frame = self.frame()
        self.assertTrue(frame.exists, frame.structural.findings)
        self.assertIsNone(frame.no_frame)
        self.assertEqual(frame.mode_spec("s1"), NATIVE)
        self.assertEqual(frame.mode_spec("p"), NATIVE)
        self.assertEqual(frame.mode_spec("u"), NATIVE)
        self.assertEqual(admitted.mode_spec("s1"), LEGACY)
        self.assertEqual(admitted.tenure("s1"), state.tenure("s1"))
        self.assertEqual(frame.structural.tenure_starts, ("s1",))
        self.assertIn("s1", frame.write_set, "catalogue §1.2: governance signature is an effect")
        framed = frame_state(admitted.h, admitted.n, self.x, admitted)
        self.assertEqual(framed.acceptance_kinds("s1"), ("ACCEPTANCE",))
        self.assertEqual(framed.runs.rid("s1"), ("s1", "enactment:" + self.task.envelope["task_id"]))
        self.assertEqual(framed.runs.named(self.result["id"], "s1"), old_run)
        self.assertNotEqual(old_run, framed.runs.rid("s1"))
        proof, = enactment_preflight(Support(admitted), frame)
        self.assertEqual(proof.waiting_for, ("prospective acceptance",))
        self.assertIsNone(proof.acceptance)
        self.assertEqual(Support(framed).acceptances("s1"), [])
        obligations = Workflow(Support(framed)).obligations
        self.assertTrue(any(o.kind == "ACCEPT" and o.target["subject"] == "s1" for o in obligations))
        self.assertFalse(any(o.kind == "REVIEW_REVISION" and o.target["subject"] == "s1" for o in obligations))

    def test_whole_subject_acceptance_needs_no_promotion_parent_or_release(self):
        """T10; Manual §7.6/§19.5: qualified independent exact native acceptance alone supplies this proof."""
        self.prepare()
        self.acceptance("s1", legacy=True)
        self.cutover()
        accepted = self.acceptance("s1", frame=self.frame())
        state = self.state()
        framed = frame_state(state.h, state.n, self.x, state)
        proof, = enactment_preflight(Support(state), self.frame())
        self.assertEqual(proof.waiting_for, ())
        self.assertEqual(proof.acceptance, accepted["id"])
        self.assertEqual(proof.parent_acceptances, ())
        self.assertIsNone(proof.legacy_release)
        self.assertEqual(Support(framed).acceptances("s1"), [accepted["id"]])
        self.assertNotIn(accepted["id"], self.derive().acceptances("s1"))
        self.assertEqual(state.mode_spec("s1"), LEGACY)

    def test_unrelated_frame_does_not_see_cutover(self):
        """T8; R4/M3: another admitted pending enactment retains its own legacy mode and run."""
        self.prepare()
        saved = self.saved_carrier()
        self.cutover()
        self.prepare("concurrent", {"design.md": "# Design\n\nAnother pending carrier.\n"})
        self.assertEqual(self.frame().mode_spec("s1"), LEGACY)
        self.restore_carrier(saved)
        self.assertEqual(self.frame().mode_spec("s1"), NATIVE)

    def test_source_mode_change_kills_existence_and_currency_consistently(self):
        """T11; catalogue §7.4: full source mismatch gives no frame/ill-formed, no second tenure."""
        from . import test_gate_lift_l8i_integration as legacy
        from . import test_gate_lift_l8k_subject_transition as transition
        self.prepare()
        self.cutover()
        accepted = self.acceptance("s1", frame=self.frame())
        self.admission = replace(self.admission, lifecycle_kinds={"MODE_TRANSITION", "LEGACY_RELEASE"})
        # This fixture's initial policy is augmented by the dedicated subclass below for the release producer.
        released = legacy.LegacyReleaseCarrier.release(self, "s1")
        transition.WholeSubjectTransition.transition(self, "s1", {"mode": "LEGACY", "protocol": "other"}, released)
        frame = self.frame()
        self.assertFalse(frame.exists)
        self.assertEqual(frame.no_frame, "ill-formed")
        state = self.state()
        self.assertIsNone(frame_state(state.h, state.n, self.x, state))
        self.assertEqual(self.derive().current(accepted["id"]), F)
        self.assertEqual(state.mode_spec("s1"), {"mode": "LEGACY", "protocol": "other"})

    def extra_policy(self):
        return super().extra_policy() + f'\n[legacy_owners]\n"7.2.1" = "{self.human()}"\n'


class WitnessControls(CutoverFixture):
    def test_membership_move_into_cutover_subject_is_not_covered(self):
        """T8/N1; 7a-R5, catalogue §7.4/§19.5: only retained parts share the cutover exemption.

        Demoting UNGOVERNED design into s1 is a unit move reserved for 7b-ii,
        even when the candidate expands s1's scope to contain design's bytes.
        """
        from ssds.ledger.read import transformation_id

        self.prepare()
        self.cutover()
        manifest = (self.product / ".ssds/manifest.toml").read_text()
        block = 'id = "design"\nkind = "D3"\nscope = [{ path = "design.md" }]'
        self.assertEqual(manifest.count(block), 1)
        changed = manifest.replace(
            block, 'id = "design"\npart_of = "s1"\nsubject = false\nscope = [{ path = "design.md" }]')
        scope = 'scope = [{ prefix = "pkg/" }]'
        self.assertEqual(changed.count(scope), 1)
        changed = changed.replace(scope, 'scope = [{ prefix = "pkg/" }, { file = "design.md" }]', 1)
        cand = self.candidate({".ssds/manifest.toml": changed})
        state = self.state()
        x = Transformation(transformation_id(self.head(), cand), self.head(), cand, (), self.x)
        frame = Frame(state.h, state.n, x, self.task.envelope["task_id"])
        self.assertIn(("STRUCT_MODE_MIXED", "design"),
                      [(f.code, f.unit) for f in frame.structural.findings])
        self.assertFalse(frame.exists)
        self.assertEqual(frame.no_frame, "ill-formed")

    def test_admitted_blocking_challenge_freezes_mode_only_cutover_frame(self):
        """T8/N7; Manual §1.6/§8.3(4)/§19.4, SD-165: a signature change waits on a real challenge.

        The record itself changes no admitted signature; the pending prospective
        frame freezes after the signed challenge, without a patched status owner.
        """
        from ._scenario import challenge

        self.prepare()
        self.cutover()
        self.assertTrue(self.frame().exists)
        state = self.state()
        subject, scope, rev = state.subject_triple("s1")
        blocking = challenge({"subject": subject, "scope_id": scope, "rev": rev}, actor=self.human())
        got = self.by_human(blocking)
        self.assertIn(blocking["id"], got.admitted, got)
        frame = self.frame()
        self.assertFalse(frame.exists)
        self.assertEqual(frame.no_frame, "freeze")
        self.assertIn(("FREEZE_SOURCE", "s1"), [(f.code, f.unit) for f in frame.structural.findings])
        self.assertEqual(self.state().mode_spec("s1"), LEGACY)
        item = next(i for i in self.w().items.all if i.unit == self.item)
        self.assertIsNotNone(item.pending)
        self.assertEqual(item.pending.transformation, self.x)

    def test_clean_rebase_preserves_exact_witness_at_preflight_and_cutover_wait(self):
        """T10/T12; §7.6/7b-i-R8: exact rebase proof remains usable; other cutover conditions still wait."""
        from ssds.admission.engine import integration_codes, integration_frame
        self.prepare(files={"pkg/a.py": "a = 2\n"})
        self.cutover()
        accepted = self.acceptance("s1", frame=self.frame())
        saved = self.saved_carrier()
        self.prepare("concurrent", {"design.md": "# Design\n\nUnrelated accepted change.\n"})
        self.review()
        self.publish_change()
        self.restore_carrier(saved)
        final = integration_frame(self.cand, Support(self.state()))
        self.assertEqual(final.x.rebases, self.x)
        proof, = enactment_preflight(Support(self.state()), final)
        self.assertEqual((proof.acceptance, proof.waiting_for), (accepted["id"], ()))
        self.review()
        merits = set()
        self.assertEqual(integration_codes(self.cand, Support(self.state()), self.task.binding(self.integrating_request()),
                                          integration_merits=merits), {"ENACTMENT_CUTOVER"})
        self.assertEqual(merits, set())
        from ssds.derivation.icommit import icommit_spec
        from ssds.dispatcher.effects import IntegrationCommitWriter
        spec = icommit_spec(self.frame().x, self.head(), self.trees, ".ssds/manifest.toml", "demo")
        self.assertEqual(IntegrationCommitWriter(self.product, governed_product=self.governed).write(spec, final.x.id),
                         final.x.candidate)
        declaration = {"transformation": final.x.id, "base": final.x.base, "candidate": final.x.candidate,
                       "adopts": [], "rebases": self.x}
        verdict = record("REVIEW", target={"transformation": final.x.id}, outcome="PASS", actor=self.human(),
                         frame=declaration, basis=[content("s1", final.view.rev("s1"))])
        got = self.by_human(*attested(verdict))
        self.assertIn(verdict["id"], got.admitted, got)
        self.assert_refused("ENACTMENT_FRAME.*already admitted", self.cutover_record(
            declaration=declaration, quiescence=[
                {"run": {"kind": "TASK", "locator": "rebase"}, "disposition": "PINNED"}]))
        from ._fixtures import admission_body
        from ssds.derivation.publication import Undecidable
        chain = read_chain(self.ledger, "demo")
        p = len(chain.entries)
        body = admission_body(p, self.head(), final.x.candidate, integrates=final.x.id)
        bad = Chain("demo", (*chain.entries, replace(chain.entries[-1], position=p, entry=body)))
        for cached in (None, History(chain, self.trees).checkpoint(p - 1)):
            history = History(bad, self.trees, cached)
            with self.assertRaisesRegex(Undecidable, "unsupported cutover integration"):
                State(history, p)

    def test_same_triple_in_other_enactment_cannot_supply_this_prospective_tenure(self):
        """T10; §7.6 condition 1: identical bytes/native triple in another pending enactment are insufficient."""
        self.prepare()
        self.cutover()
        accepted = self.acceptance("s1", frame=self.frame())
        first = self.saved_carrier()
        self.prepare("concurrent", {"pkg/a.py": "a = 1\n"})
        self.assertEqual(self.frame().mode_spec("s1"), LEGACY)
        self.cutover()
        frame = self.frame()
        self.assertEqual(frame.mode_spec("s1"), NATIVE)
        proof, = enactment_preflight(Support(self.state()), frame)
        self.assertEqual(proof.waiting_for, ("prospective acceptance",))
        state = self.state()
        framed = frame_state(state.h, state.n, self.x, state)
        self.assertNotIn(accepted["id"], Support(framed).acceptances("s1"))
        self.restore_carrier(first)
        self.assertEqual(enactment_preflight(Support(self.state()), self.frame())[0].acceptance, accepted["id"])

    def test_wrong_triple_actor_structure_and_stale_basis_cannot_supply_proof(self):
        """T10; §7.6 conditions 2/3 and §3.5/A5: corrupt/wrong witnesses fail at native preflight."""
        from ssds.ledger.read import transformation_id
        self.prepare()
        self.cutover()
        accepted = self.acceptance("s1", frame=self.frame())
        chain = read_chain(self.ledger, "demo")
        pos = next(e.position for e in chain.entries if any(r["id"] == accepted["id"] for r in e.records))
        original = chain.entries[pos]
        for fault in ("triple", "actor", "basis"):
            r = dict(accepted)
            if fault == "triple":
                r["target"] = {**r["target"], "scope_id": "sha256:" + "f" * 64}
            elif fault == "actor":
                r["actor"] = "agent:unqualified/1"; r["actor_class"] = "AGENT"
            else:
                r["basis"] = [content("s1", "sha256:" + "f" * 64)]
            r = with_id(r)
            body = {**original.entry, "records": [r if v["id"] == accepted["id"] else v for v in original.records]}
            bad = Chain("demo", (*chain.entries[:pos], replace(original, entry=body), *chain.entries[pos+1:]))
            state = State(History(bad, self.trees))
            frame = frame_state(state.h, state.n, self.x, state).frame
            self.assertEqual(enactment_preflight(Support(state), frame)[0].waiting_for, ("prospective acceptance",), fault)
        # Construct a different proposed structure, with the real admitted witness unchanged. This
        # is a proof-filter control, not an admitted rebase or an invented prospective acceptance.
        manifest = (self.product / ".ssds/manifest.toml").read_text().replace(
            'scope = [{ prefix = "pkg/" }]', 'scope = [{ file = "pkg/a.py" }, { prefix = "pkg/sub/" }]')
        cand = self.candidate({".ssds/manifest.toml": manifest})
        state = self.state()
        x = Transformation(transformation_id(self.head(), cand), self.head(), cand, (), self.x)
        frame = Frame(state.h, state.n, x, self.task.envelope["task_id"])
        self.assertTrue(frame.exists, frame.structural.findings)
        supplied = State(state.h, state.n, frame)
        self.assertEqual(list(Support(state).prospective_witnesses(supplied, "s1")), [])

    def test_cutover_does_not_exempt_an_unrelated_membership_crossing(self):
        """T8; R5/§7.4: coverage is this subject and retained parts; unrelated mode mixing still has no frame."""
        self.prepare()
        self.cutover()
        # A supplied derivation frame tests the structural discriminator; no invalid result is admitted.
        from ssds.ledger.read import transformation_id
        manifest = (self.product / ".ssds/manifest.toml").read_text()
        # Move a part out of this cutover subject into an existing other-mode subject.
        changed = manifest.replace('part_of = "s1"', 'part_of = "design"')
        cand = self.candidate({".ssds/manifest.toml": changed})
        state = self.state()
        x = Transformation(transformation_id(self.head(), cand), self.head(), cand, (), self.x)
        frame = Frame(state.h, state.n, x, self.task.envelope["task_id"])
        self.assertFalse(frame.exists)
        self.assertEqual(frame.no_frame, "ill-formed")
        self.assertTrue(any(f.code == "STRUCT_MODE_MIXED" and f.unit in ("p", "u") for f in frame.structural.findings),
                        frame.structural.findings)
