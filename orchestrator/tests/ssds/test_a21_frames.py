"""Amendment A21's frame cells on schema-2 ``ssds-rules/4`` (REREVIEW/A20/A21 detailing revision 3d, §7.4): C2-10's
new-tenure frame (R18, mandatory) and SD-308's pending, abandoned and adverse states; C2-8's new schema-2 fence cell
(mandatory); L13 and L14 (frame imports); term (3)(c)'s tenure filter on an adverse acceptance outside the tenure
(``OutOfTenureAdverse``, slice 3, the slice-2 check's N2); C2-10's ``P`` and ``F`` ordinary-equation controls in the own
frame and the enacted state (``OwnFrameAndEnactedGates``, the Sol review's blocker 3). Signed compositions only
(``_recutover_fixture.Recut`` under ``_gate_decisions.SchemaTwo``); no support, mode, tenure or workflow fact is
seeded.
"""
from dataclasses import replace
from unittest import TestCase

from ssds.derivation import F, P, T, Support

from ._gate_decisions import SchemaTwo
from ._deployed_plan import DeployedPlan
from ._recutover_fixture import Recut, fixture


class Signed(DeployedPlan, SchemaTwo, Recut):
    """``test_a18_edges.Tenure``'s composition: 7b-iv's signed recut on activated schema 2."""

    def setUp(self):
        super().setUp()
        self.activate()
        self.admission = replace(self.admission, entry_policy=None)


class DeployedGenesis(Signed):
    """Revision 3h (n5c): the ``Recut`` composition's genesis is the deployed one and its plan carrier is reached.
    ``unwidened_source`` differs from ``PlanLedger.setUp`` by exactly the widening line (its block dedented); the
    genesis admitted no ``NATIVE``; ``plan.work`` is ``NATIVE`` ``/4`` by the boot plan's integrated cutover."""

    def test_genesis_is_deployed_and_the_plan_carrier_native(self):
        import difflib
        from ssds.admission import genesis
        from ._deployed_plan import DEPLOYED, WIDENING, unwidened_source
        from .test_phase_g_7a_schema import NATIVE
        self.assertEqual((genesis.SHADOW_MODES, self.deployed_genesis), (DEPLOYED, True))
        new, original = unwidened_source()
        dropped = [line[1:].strip() for line in difflib.ndiff(original.splitlines(), new.splitlines())
                   if line.startswith("- ") and line[1:].strip() not in [x.strip() for x in new.splitlines()]]
        self.assertEqual(dropped, [WIDENING])
        self.assertEqual([x.strip() for x in original.splitlines() if x.strip() != WIDENING],
                         [x.strip() for x in new.splitlines()])
        s = self.derive().s
        self.assertEqual(self.genesis_modes, {"LEGACY", "UNGOVERNED"}, "the modes the admitted genesis declared")
        self.assertEqual((dict(s.mode_spec("plan.work")), self.native_plan), (NATIVE, NATIVE))
        self.assertEqual(s.mode("s1"), "LEGACY")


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


class NewTenureFrameReplay(TestCase):
    def test_c2_14_replay_at_r18s_cutover_head(self):
        """C2-14's replay (§8; slice 3) at the head where R18's signed cutover record is the last entry, before any
        acceptance of its enactment: the cold replay and the warm checkpoint at that head give the same admitted
        values (``_rr_replay.observe``), and the cutover frame derived from each gives R18's values: the same shape
        facts and the same P (3, the status record). A ``/31`` checkpoint is rejected."""
        import json
        from ssds.content.git import commit_parents
        from ssds.derivation import CheckpointInvalid, History, State
        from ssds.derivation.frames import frame_state
        from ssds.ledger.read import read_chain
        from ._rr_replay import STALE_VERSION, observe, prefix
        with fixture(Signed) as f:
            old = f.acceptance("s1")
            proposal = f.proposal()
            f.prepare()
            f.cutover(f.cutover_record())
            chain = read_chain(f.ledger, "demo")
            n = len(chain.entries) - 1
            self.assertEqual(chain.entries[n].lifecycle["kind"], "MODE_TRANSITION", "the cutover record is last")
            args = {"ancestry": f.graph, "parents": commit_parents(f.product)}
            cold = History(prefix(chain, n), f.trees, **args)
            warm = History(prefix(chain, n), f.trees, cold.checkpoint(n), **args)

            def r18(history):
                s = State(history, n)
                d = Support(frame_state(s.h, s.n, f.x, s))
                fs = d.s
                return (fs.mode("s1"), fs.prospective_tenure("s1"), fs.tenure("s1") <= fs.position_of(old["id"]),
                        fs.acts(old["id"]), d.counts_for_tenure(old["id"], "s1"), d.acceptances("s1"), value(d))
            self.assertEqual(observe(State(warm, n)), observe(State(cold, n)))
            self.assertEqual(r18(warm), r18(cold))
            self.assertEqual(r18(cold), ("NATIVE", True, True, True, False, [], (P, (3, (proposal["id"],)))))
            stale = json.loads(cold.checkpoint(n))
            stale["key"]["system"] = STALE_VERSION
            with self.assertRaises(CheckpointInvalid):
                History(prefix(chain, n), f.trees, json.dumps(stale).encode(), **args)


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


class GatedUngoverned(SignedUngoverned):
    """``SignedUngoverned`` whose D3 policy (``s1``'s domain) requires the ``ordinary`` gate and names the fixture
    human as its holder (``gate_holders``, without which the eligible set is empty and the term F). The gate is a
    domain-required subject gate, not the carrier item's discharge gates (A21 §6, C2-10)."""

    def extra_policy(self):
        text = super().extra_policy()
        head = f'[domains.D3]\nacceptors = ["{self.human()}"]\ncutover_holders = ["{self.human()}"]\n'
        assert head in text
        return text.replace(head, head + 'gates = ["ordinary"]\n' + f'gate_holders = ["{self.human()}"]\n')

    def frame_workflow(self):
        from ._recutover_fixture import frame_workflow
        return frame_workflow(self)


class OwnFrameAndEnactedGates(TestCase):
    """C2-10's ``P`` and ``F`` ordinary-equation controls where A21 §6 places them (the Sol review's blocker 3): in the
    frame of the passing frame acceptance's own enactment, and once that enactment integrates, the acceptance acts,
    so ``j0`` is absent and the value is the ordinary equation. ``PendingAbandonedEnacted`` holds the ``T`` control
    (the natural carrier configuration, no gate). ``P``: the required gate's only eligible decision is ``QUALIFIED``
    (``Support.gterm``), that decision's currency is asserted ``T`` separately, and every other factor is ``T``.
    ``F``: the required gate has no decision (R15). The own frame is a prospective tenure, the enacted state is
    not, so an equation that dropped the policy gates for an ordinary acceptance in a prospective tenure turns the
    own-frame values to ``T``. ``test_a21_reliance.Gated``'s admitted-head controls are additional evidence."""

    def ordinary(self, d, j, decision=None):
        """Shapes first: ``j`` acts and is ``ACC``; no ``j0``; its currency ``T``; the triple's status, kinds,
        evidence and ``qual`` factors all ``T``; the gate's eligible decisions; then (``gterm``, value)."""
        from ssds.derivation import Workflow
        from ssds.derivation.state import triple_key
        s = d.s
        w = Workflow(d)
        self.assertTrue(s.acts(j["id"]))
        self.assertEqual(d.acceptances("s1"), [j["id"]])
        self.assertIsNone(d.reliance("s1"), "j0 is absent")
        self.assertEqual(d.current(j["id"]), T)
        self.assertNotIn(s.status1(triple_key(*s.subject_triple("s1"))), ("REVOKED", "BLOCKED", "PROVISIONAL"))
        self.assertTrue(d.ok("s1"))
        self.assertEqual((list(s.policy.get("D3", "gates")), list(s.policy.get("D3", "required_judgments")),
                          list(s.evidence.required("s1"))), (["ordinary"], [], []))
        self.assertEqual(d.a.qual("s1", w._value, d.base, d.j.nonind), T)
        eligible = d.eligible_gate_decisions("s1", "ordinary")
        if decision is None:
            self.assertEqual(eligible, [])
        else:
            self.assertEqual(eligible, [decision["id"]])
            self.assertEqual((s.record(decision["id"])["fields"]["qualification"], d.current(decision["id"])),
                             ("QUALIFIED", T))
        return d.gterm("s1", "ordinary", w._value), value(d)

    def own_frame(self, f):
        f.proposal()
        f.prepare()
        f.cutover(f.cutover_record())
        j = frame_acceptance(f)
        own = f.frame_support()
        self.assertEqual((own.s.mode("s1"), own.s.prospective_tenure("s1")), ("NATIVE", True))
        return j

    def enacted(self, f):
        f.review()
        f.publish_change()
        d = Support(f.state())
        self.assertEqual((d.s.mode("s1"), d.s.prospective_tenure("s1"), d.s.h.checkpoint_key(d.s.n)["schema"]),
                         ("NATIVE", False, 2))
        return d

    def test_c2_10_p_control_own_frame_and_enacted(self):
        from ._fixtures import record
        with fixture(GatedUngoverned) as f:
            j = self.own_frame(f)
            finding = record("FINDING", target={"units": ["s1"]}, actor=f.human(), fields={"materiality": "ROUTINE"})
            self.assertIn(finding["id"], f.by_human(finding).admitted)
            decision = f.admitted(f.decide(qualifying=[finding["id"]]))
            self.assertEqual(decision["frame"], {"transformation": f.x})
            self.assertEqual(self.ordinary(f.frame_support(), j, decision), (P, (P, None)), "own frame: P")
            self.assertEqual(self.ordinary(self.enacted(f), j, decision), (P, (P, None)), "enacted: P")

    def test_c2_10_f_control_own_frame_and_enacted(self):
        with fixture(GatedUngoverned) as f:
            j = self.own_frame(f)
            self.assertEqual(self.ordinary(f.frame_support(), j), (F, (F, None)), "own frame: the gate missing, F")
            self.assertEqual(self.ordinary(self.enacted(f), j), (F, (F, None)), "enacted: F")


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


class OutOfTenureAdverse(TestCase):
    def test_c2_10_an_adverse_acceptance_outside_the_tenure_and_not_bound_does_not_block(self):
        """Term (3)(c)'s tenure filter on the adverse side (A-7, R-6, SD-308; slice-2 check N2, mutant MC3): an
        adverse ACCEPTANCE of ``s1`` counts against the reconstructed ancestor only when it meets ``ten(j)``.

        ``s1`` UNGOVERNED with a counting RECONSTRUCTED record on its admitted triple r0. Enactment e1 (changed
        bytes, triple r1) records its cutover, and a FAIL frame ACCEPTANCE of r1 is admitted in e1's frame (R10a's
        shape: it does not act, and in the admitted state (c) reads it, so F). Then a second carrier e2 with
        unchanged bytes records its own cutover. In e2's frame, before any acceptance of its enactment: a new
        tenure starts, the frame's triple is r0, the FAIL acceptance stands adverse on r1 (so (d) does not read
        it), it is neither in that tenure nor bound to it (``counts_for_tenure`` false), and (a) and (b) hold. The
        value is P. Counting the adverse acceptance without ``ten(j)`` gives F."""
        with fixture(SignedUngoverned) as f:
            proposal = f.proposal()
            r0 = f.state().subject_triple("s1")
            f.prepare(files={"pkg/a.py": "a = 2\n"})
            f.cutover(f.cutover_record())
            adverse = frame_acceptance(f, "FAIL")
            self.assertNotEqual(tuple(adverse["target"].values()), r0)
            self.assertEqual(value(Support(f.state())), (F, None), "admitted state: (c) reads it (R10a)")
            f.carrier("again")
            f.record_cutover()
            d = f.frame_support()
            fs = d.s
            self.assertEqual(fs.mode("s1"), "NATIVE")
            self.assertTrue(fs.prospective_tenure("s1"))
            self.assertEqual(fs.subject_triple("s1"), r0, "e2 carries unchanged bytes")
            self.assertEqual(proposal["target"], dict(zip(("subject", "scope_id", "rev"), r0)), "(a)")
            self.assertNotEqual(tuple(adverse["target"].values()), fs.subject_triple("s1"),
                                "another triple: (d) does not read it")
            self.assertTrue(d.j.stands_adverse(adverse["id"]))
            self.assertFalse(d.counts_for_tenure(adverse["id"], "s1"), "outside the tenure and not bound to it")
            self.assertEqual(d.acceptances("s1"), [])
            self.assertEqual(value(d), (P, (3, (proposal["id"],))), "(c) does not read it; P")
