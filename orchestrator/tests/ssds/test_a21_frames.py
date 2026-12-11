"""Amendment A21's frame cells on schema-2 ``ssds-rules/4`` (REREVIEW/A20/A21 detailing revision 3d, §7.4): C2-10's
new-tenure frame (R18, mandatory) and SD-308's pending, abandoned and adverse states; C2-8's new schema-2 fence cell
(mandatory); L13 and L14 (frame imports). Signed compositions only (``_recutover_fixture.Recut`` under
``_gate_decisions.SchemaTwo``); no support, mode, tenure or workflow fact is seeded.
"""
from dataclasses import replace
from unittest import TestCase

from ssds.derivation import F, P, T, Support

from ._gate_decisions import SchemaTwo
from ._recutover_fixture import Recut, fixture


class Signed(SchemaTwo, Recut):
    """``test_a18_edges.Tenure``'s composition: 7b-iv's signed recut on activated schema 2."""

    def setUp(self):
        super().setUp()
        self.activate()
        self.admission = replace(self.admission, entry_policy=None)


def value(d, subject="s1"):
    reliance = d.reliance(subject)
    return d.valid(subject), (reliance.term, reliance.records) if reliance else None


class NewTenureFrame(TestCase):
    def test_c2_10_r18_an_old_tenure_acceptance_does_not_cut_off_the_new_frame(self):
        """R18 (M-ordinal), mandatory: ``s1`` is LEGACY with a plain passing ACCEPTANCE admitted in its current
        tenure; then the status proposal, the carrier and the signed cutover record. In that cutover frame, before
        any acceptance of its enactment: the shape first, then P."""
        with fixture(Signed) as f:
            s = f.state()
            self.assertEqual((s.mode("s1"), s.h.checkpoint_key(s.n)["schema"], s.h.ruleset(s.n)["system"]),
                             ("LEGACY", 2, "ssds-rules/4"))
            old = f.acceptance("s1")
            proposal = f.proposal()
            f.prepare()
            f.cutover(f.cutover_record())
            d = f.frame_support()
            fs = d.s
            self.assertEqual(fs.mode("s1"), "NATIVE")
            self.assertTrue(fs.prospective_tenure("s1"))
            self.assertLessEqual(fs.tenure("s1"), fs.position_of(old["id"]))
            self.assertTrue(fs.acts(old["id"]))
            self.assertFalse(d.counts_for_tenure(old["id"], "s1"))
            self.assertEqual(d.acceptances("s1"), [])
            self.assertEqual(proposal["target"], dict(zip(("subject", "scope_id", "rev"), fs.subject_triple("s1"))),
                             "(a): the record names the frame's exact current triple")
            self.assertEqual(value(d), (P, (3, (proposal["id"],))), "(a), (b) and (d) hold; P")
            admitted = Support(f.state())
            self.assertTrue(admitted.counts_for_tenure(old["id"], "s1"), "reusing the admitted tau(s) would give F")


class SignedUngoverned(Signed):
    """``s1`` UNGOVERNED in the admitted state, so ``ACC(s1)`` is empty there and term (3) decides."""

    MODES = {**Signed.MODES, "s1": {"mode": "UNGOVERNED"}}

    def cutover_record(self, **delta):
        return super().cutover_record(**{"from": {"mode": "UNGOVERNED"}, **delta})


def frame_acceptance(f, outcome="PASS"):
    """A frame ACCEPTANCE of ``s1``'s frame triple, signed by the holder (``Recut.stamped_acceptance``'s shape)."""
    from ._fixtures import record
    from ._scenario import attested, content
    view = f.frame().view
    triple = {"subject": "s1", "scope_id": view.scope_id("s1"), "rev": view.rev("s1")}
    rec = record("ACCEPTANCE", target=triple, outcome=outcome, actor=f.human(), basis=[content("s1", triple["rev"])],
                 frame={"transformation": f.x})
    got = f.by_human(*attested(rec))
    f.assertIn(rec["id"], got.admitted, got)
    return rec


class PendingAbandonedEnacted(TestCase):
    """SD-308's states (C2-10, R10, R10a) on an UNGOVERNED ``s1`` with a counting RECONSTRUCTED record on its exact
    triple: a passing frame ACCEPTANCE whose enactment is pending or replaced does not act, so the admitted state is
    P (M-literal); in its own frame and once integrated it acts, so ``j0`` is absent and the value is the ordinary
    equation (T, the natural carrier configuration). A pending adverse frame ACCEPTANCE on another triple gives F
    (M-adverse-acting)."""

    def test_c2_10_pending_replaced_own_frame_and_enacted(self):
        with fixture(SignedUngoverned) as f:
            proposal = f.proposal()
            f.prepare()
            f.cutover(f.cutover_record())
            pending = frame_acceptance(f)
            d = Support(f.state())
            self.assertEqual(d.s.mode("s1"), "UNGOVERNED")
            self.assertFalse(d.s.acts(pending["id"]), "its enactment is pending")
            self.assertEqual(d.acceptances("s1"), [])
            self.assertEqual(value(d), (P, (3, (proposal["id"],))), "pending: P")
            own = f.frame_support()
            self.assertTrue(own.s.acts(pending["id"]))
            self.assertEqual(own.acceptances("s1"), [pending["id"]])
            self.assertEqual(value(own), (T, None), "own frame: no j0, the ordinary equation")
            f.carrier("again")
            d = Support(f.state())
            self.assertFalse(d.s.acts(pending["id"]), "replaced by another enactment, still not integrated")
            self.assertEqual(value(d), (P, (3, (proposal["id"],))), "replaced: P")
            other = f.frame_support()
            self.assertNotEqual(other.s.frame.enactment, own.s.frame.enactment)
            self.assertFalse(other.s.acts(pending["id"]), "another enactment's frame")

    def test_c2_10_enacted(self):
        with fixture(SignedUngoverned) as f:
            f.proposal()
            f.prepare()
            f.cutover(f.cutover_record())
            j = frame_acceptance(f)
            f.review()
            f.publish_change()
            d = Support(f.state())
            self.assertEqual(d.s.mode("s1"), "NATIVE")
            self.assertTrue(d.s.acts(j["id"]))
            self.assertEqual(d.acceptances("s1"), [j["id"]])
            self.assertEqual(value(d), (T, None), "enacted: no j0, the ordinary equation")

    def test_c2_10_r10a_a_pending_adverse_frame_acceptance_gives_f(self):
        with fixture(SignedUngoverned) as f:
            proposal = f.proposal()
            admitted = f.state().subject_triple("s1")
            f.prepare(files={"pkg/a.py": "a = 2\n"})
            f.cutover(f.cutover_record())
            adverse = frame_acceptance(f, "FAIL")
            self.assertNotEqual(tuple(adverse["target"].values()), admitted, "another triple: (d) does not catch it")
            self.assertNotEqual(adverse["target"]["rev"], admitted[2])
            d = Support(f.state())
            self.assertFalse(d.s.acts(adverse["id"]))
            self.assertEqual(proposal["target"]["rev"], admitted[2])
            self.assertEqual(value(d), (F, None))


class Fence(TestCase):
    def test_c2_8_r8_a_fenced_changed_cutover_subject_on_the_returned_bytes_is_f(self):
        """C2-8 (M-bound, M-tenure), mandatory: 7b-iv's fence on schema-2 /4. The cutover's counting RECONSTRUCTED
        record names the returned triple r0; the carrier's passing acceptance j is admitted before tau(s1), binds
        it and acts; no other ACCEPTANCE of s1 at or after tau(s1). Shape first, then F."""
        from ssds.derivation.reconstruction import reconstruction_status
        from .test_phase_g_7biv_fence import changed_cutover
        with fixture(Signed) as f:
            r0 = f.state().subject_triple("s1")
            j = changed_cutover(f)
            first, other, n, b, c, k, fence = f.fenced()
            s = f.state()
            self.assertEqual((s.h.checkpoint_key(s.n)["schema"], s.mode("s1"), s.tenure("s1")), (2, "NATIVE", n))
            self.assertEqual(s.subject_triple("s1"), r0, "the fence restored r0's bytes")
            d = f.workflow().d
            (proposal,) = s.of_kind("RECONSTRUCTION_PROPOSAL")
            self.assertEqual(s.record(proposal)["target"], dict(zip(("subject", "scope_id", "rev"), r0)), "(a)")
            self.assertTrue(s.cont(proposal))
            status = reconstruction_status(d, "s1")
            self.assertEqual((status.status, status.counting), ("RECONSTRUCTED", (proposal,)), "(a), (b)")
            self.assertFalse([r for r in s.of_kind("ACCEPTANCE", "GATE_DECISION")
                              if s.record(r)["outcome"] not in ("PASS", "ACCEPT")], "(d)")
            self.assertLess(s.position_of(j["id"]), n)
            self.assertTrue(d.binds_tenure(j["id"], "s1", n))
            self.assertTrue(s.acts(j["id"]))
            self.assertEqual([r for r in s.of_kind("ACCEPTANCE") if s.record(r)["target"]["subject"] == "s1"
                              and s.position_of(r) >= n], [])
            self.assertEqual(d.acceptances("s1"), [])
            self.assertEqual(value(d), (F, None))


def frame_import(f):
    from ._fixtures import record
    view = f.frame().view
    triple = {"subject": "s1", "scope_id": view.scope_id("s1"), "rev": view.rev("s1")}
    from ._scenario import content
    rec = record("LEGACY_ACCEPTANCE", target=triple, outcome="IMPORTED", actor=f.human(),
                 basis=[content("s1", triple["rev"])], fields={"legacy": ["fixture:exact-scope-acceptance"]},
                 frame={"transformation": f.x})
    return rec, f.by_human(rec)


class FrameImports(TestCase):
    """L13 and L14 (M-member): ``s1`` LEGACY; its only import is made in a carrier's frame (no cutover). Its /4
    admissibility is asserted first."""

    def test_l13_a_pending_frame_import_is_p_and_as_l1_in_its_own_frame(self):
        with fixture(Signed) as f:
            f.prepare()
            rec, got = frame_import(f)
            self.assertEqual((got.decision, got.admitted, got.refused), ("ACCEPT", (rec["id"],), ()), got)
            d = Support(f.state())
            self.assertEqual((d.s.mode("s1"), d.s.acts(rec["id"])), ("LEGACY", False))
            self.assertEqual(d.acceptances("s1"), [rec["id"]], "in ACC, not acting")
            self.assertEqual(value(d), (P, (1, ())))
            own = f.frame_support()
            self.assertTrue(own.s.acts(rec["id"]))
            self.assertEqual(value(own), (T, None), "as L1")

    def test_l14_a_replaced_enactments_frame_import_is_p(self):
        with fixture(Signed) as f:
            f.prepare()
            rec, got = frame_import(f)
            self.assertIn(rec["id"], got.admitted, got)
            f.carrier("again")
            d = Support(f.state())
            self.assertFalse(d.s.acts(rec["id"]))
            self.assertEqual(d.acceptances("s1"), [rec["id"]])
            self.assertEqual(value(d), (P, (1, ())))
            other = f.frame_support()
            self.assertFalse(other.s.acts(rec["id"]))
            self.assertEqual(value(other), (P, (1, ())), "another enactment's frame")


class PreTenureAdverse(TestCase):
    def test_c2_11_r11_a_pre_tenure_adverse_acceptance_on_the_exact_triple_blocks_the_new_frame(self):
        """R11 through (d): ``s1`` LEGACY with a standing adverse ACCEPTANCE on its exact triple, then the status
        proposal, an unchanged-bytes carrier and the cutover record. In the cutover frame (a new tenure) (c)'s
        own-enactment filter does not read it, (a) and (b) hold, and (d) gives F. Contrast: R18's P without it."""
        from ._fixtures import record
        from ._scenario import attested, content
        with fixture(Signed) as f:
            s, scope, rev = f.state().subject_triple("s1")
            adverse = record("ACCEPTANCE", target={"subject": s, "scope_id": scope, "rev": rev}, outcome="FAIL",
                             actor=f.human(), basis=[content("s1", rev)])
            got = f.by_human(*attested(adverse))
            self.assertIn(adverse["id"], got.admitted, got)
            proposal = f.proposal()
            f.prepare()
            f.cutover(f.cutover_record())
            d = f.frame_support()
            self.assertTrue(d.s.prospective_tenure("s1"))
            self.assertEqual(adverse["target"], proposal["target"])
            self.assertEqual(proposal["target"], dict(zip(("subject", "scope_id", "rev"), d.s.subject_triple("s1"))))
            self.assertFalse(d.counts_for_tenure(adverse["id"], "s1"))
            self.assertTrue(d.j.stands_adverse(adverse["id"]))
            self.assertEqual(value(d), (F, None))
