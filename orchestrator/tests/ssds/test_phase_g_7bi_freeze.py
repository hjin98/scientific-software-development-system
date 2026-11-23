"""T28 frame/structural half: real admitted challenges, existing _freeze only.

Repair 2, Manual §1.6/§19.4, catalogue §7.4/§8.3 step 4(b), SD-165/I1.
Integration/trial/replay/checkpoint outcomes remain slice 2 obligations.
"""
from unittest import TestCase
from ssds.admission.checks import on_merits
from ssds.derivation.frames import frame_state
from ssds.derivation.state import triple_key
from ._fixtures import record
from ._scenario import adjudication, attested, challenge
from .test_phase_g_7bi_conditions import fixture
from .test_phase_g_7a_schema import LEGACY


def establish(f, status, triple):
    ch = challenge(dict(zip(("subject", "scope_id", "rev"), triple)), actor=f.human())
    if triple != f.state().subject_triple(triple[0]):
        from ssds.ledger.read import with_id
        ch = with_id({**ch, "frame": {"transformation": f.x}})
    got = f.by_human(ch)
    f.assertIn(ch["id"], got.admitted, got)
    if status == "PROVISIONAL":
        override = record("RISK_OVERRIDE", target={"record": ch["id"]}, actor=f.human(),
                          fields={"continuation": {"subjects": [triple[0]], "items": [], "kinds": []}})
        f.assertIn(override["id"], f.by_human(override).admitted)
    elif status == "REVOKED":
        rec = adjudication(ch["id"], "UPHELD", actor=f.human())
        f.assertIn(rec["id"], f.by_human(*attested(rec)).admitted)
    f.assertEqual(f.state().status1(triple_key(*triple)), status, "Manual §5.3 S1")
    return ch


def findings(f):
    return {(v.code, v.detail) for v in f.frame().structural.findings}


SOURCE = {("FREEZE_SOURCE", "its signature, scope, regions or membership changes"),
          ("FREEZE_SOURCE", "the current part's triple is frozen")}
DESTINATION = {("FREEZE_DESTINATION", "the prospective triple is frozen")}


class FrameFreeze(TestCase):
    def assert_frozen(self, f, expected):
        frame = f.frame(); state = f.state()
        self.assertEqual(findings(f), expected, "Repair 2 exact isolated findings")
        self.assertFalse(frame.exists)
        self.assertEqual(frame.no_frame, "freeze", "SD-165, I1")
        self.assertIsNone(frame_state(state.h, state.n, f.x, state), "§7.4: no positive native frame")
        self.assertFalse(on_merits(code for code, _ in expected), "F35: freeze is not merit")
        self.assertEqual((state.mode_spec("s1"), state.tenure("s1")), (LEGACY, 0))

    def test_t28_equal_tree_held_and_prospective_frozen_all_s1_states(self):
        """T28; Repair 2: mode-only signature and tenure change freezes at both exact triples."""
        for status in ("BLOCKED", "PROVISIONAL", "REVOKED"):
            with self.subTest(status=status), fixture() as f:
                f.qualify()
                self.assertEqual(f.frame().base_tree, f.frame().candidate_tree)
                establish(f, status, f.state().subject_triple("s1"))
                self.assert_frozen(f, SOURCE | DESTINATION)
                item = f.w().items.of(f.o.id)
                if status == "REVOKED":
                    self.assertIsNone(item.pending)
                    self.assertEqual(item.candidate_end[0], "3a no frame (REVOKED)")
                else:
                    self.assertEqual(item.state_waits(), ("ADJUDICATE(c): a challenge freezes the candidate's structure (SD-165)",))
                    self.assertIsNotNone(item.pending)
                    self.assertEqual(item.pending.task, f.task.envelope["task_id"])

    def test_t28_frozen_held_r0_clear_candidate_r1_acceptance_cannot_unfreeze(self):
        """T28; held r0, not accepted candidate r1, owns source freeze after the signed decision."""
        for status in ("BLOCKED", "PROVISIONAL", "REVOKED"):
            with self.subTest(status=status), fixture() as f:
                f.proposal(); f.prepare(files={"pkg/a.py": "a = 2\n"}); f.cutover()
                f.equivalence(); f.acceptance("s1", frame=f.frame())
                triple = f.state().subject_triple("s1")
                target = ("s1", f.frame().view.scope_id("s1"), f.frame().view.rev("s1"))
                self.assertNotEqual(triple, target)
                establish(f, status, triple)
                self.assertEqual(f.state().status1(triple_key(*target)), "CLEAR")
                self.assert_frozen(f, SOURCE)

    def test_t28_clear_held_r0_frozen_candidate_r1_is_destination_only(self):
        """T28; inherited prospective-triple rule, not a missing-acceptance cutover wait."""
        for status in ("BLOCKED", "REVOKED"):
            with self.subTest(status=status), fixture() as f:
                f.proposal(); f.prepare(files={"pkg/a.py": "a = 2\n"}); f.cutover()
                f.equivalence(); f.acceptance("s1", frame=f.frame())
                target = ("s1", f.frame().view.scope_id("s1"), f.frame().view.rev("s1"))
                establish(f, status, target)
                self.assertEqual(f.state().status1(triple_key(*f.state().subject_triple("s1"))), "CLEAR")
                self.assert_frozen(f, DESTINATION)

    def test_t28_resolution_restores_same_pending_frame_but_never_revives_latched_end(self):
        """T28 frame half; SD-165/I1: resolving the blocking challenge restores this same pending X."""
        for status in ("BLOCKED", "PROVISIONAL"):
            with self.subTest(status=status), fixture() as f:
                f.qualify()
                task = f.task.envelope["task_id"]
                ch = establish(f, status, f.state().subject_triple("s1"))
                self.assert_frozen(f, SOURCE | DESTINATION)
                self.assertEqual(f.w().items.of(f.o.id).pending.task, task)
                rec = adjudication(ch["id"], "DISMISSED", actor=f.human())
                self.assertIn(rec["id"], f.by_human(*attested(rec)).admitted)
                self.assertTrue(f.frame().exists)
                self.assertEqual(findings(f), set())
                self.assertEqual(f.w().items.of(f.o.id).pending.task, task)
                self.assertEqual(f.one().conditions, (True,) * 6)

    def test_t28_latched_structural_end_remains_ended_after_source_returns(self):
        """T28 frame half; I1/R98: later relief never revives a carrier with an independent latched end."""
        with fixture() as f:
            f.qualify()
            release = f.release("s1")
            f.transition("s1", {"mode": "LEGACY", "protocol": "other"}, release)
            self.assertEqual(f.frame().no_frame, "ill-formed")
            self.assertIsNone(f.w().items.of(f.o.id).pending)
            fresh = f.release("s1")
            f.transition("s1", LEGACY, fresh)
            self.assertTrue(f.frame().exists)
            self.assertIsNone(f.w().items.of(f.o.id).pending)
            self.assertEqual(f.w().items.of(f.o.id).candidate_end[0], "3a no frame (ill-formed)")
            f.prepare("concurrent")
            f.cutover()
            self.assertTrue(f.frame().exists)
            self.assertIsNotNone(f.w().items.of(f.o.id).pending)
