"""7b-iv slice 2, T13-T16, T21, T25-T27: reapplication, rollback after a fence, freezes, consumers and loss.

Oracles: Manual §5.5/§8.3/§10.2/§13, §18.2/§18.5, §19.1/§19.4-§19.7, §22.2-§22.3, §26.1; catalogue §19.5 as read by
SD-253 (ordinary native reapplication uses ordinary admissibility: D1/D2 need fresh run-bound records; a D3/D4 record
on the exact restored triple in the same tenure may count; the catalogue's "fresh acceptance and gate" wording is
revised later, so SD-253 is this file's oracle); SD-250/SD-251; 7b-i Repair 2 and SD-165 (freeze wait); 7b-iii-R3/R6;
7b-iv-R5-R8. Real signed Admission, Git publisher, History, Support/Workflow and Dispatcher; nothing seeded.
"""
from unittest import TestCase

from ssds.admission.checks import on_merits
from ssds.derivation import F, T
from ssds.dispatcher.requests import integration_request
from ssds.ledger.read import transformation_id
from ._fixtures import record
from ._scenario import content
from ._recutover_fixture import LEGACY, NATIVE, fixture, frame_workflow, native_fixture
from .test_phase_g_7biv_fence import accept_kinds, changed_cutover
from .test_gate_lift_l3c import ITEM_SLOTS  # noqa: F401  (slot vocabulary lineage)


def settle_accept(f, other, n):
    got = other.admit(f.decision_request(f.fence_attention(n), "ACCEPT"))
    f.assertEqual(got.refused, (), got)
    f.assertEqual(f.route(), "re-dispatch")


def reapply(f, files, *, review=True):
    """Ordinary native reapplication: a new task for the same item obligation, its result restoring r1 on the held
    head, and (optionally) its review. No MODE_TRANSITION, no conditions 1-6 (R7)."""
    from .test_gate_lift_l8i_integration import AUTHOR_SLOTS
    f.task = f.issue_for(f.o)
    f.result, f.x = f.submission(f.task, files, slots=AUTHOR_SLOTS)
    got = f.admit(f.signed(f.task, [f.result]))
    f.assertIn(f.result["id"], got.admitted, got)
    f.cand = f.result["target"]["candidate"]
    if review:
        f.review()


def assert_revalidation_routes(test, f, w, o, j, *, frame=None):
    """F-REVAL-1's route at its real owners: ``j`` still answers ``o`` (ANSWERED, never dispatched again), ``o`` is
    OPEN, exactly one ``REVALIDATE(j)`` for ``o`` is derived, held by j's human author (the HUMAN holder, an eligible
    judge, §5.10 (d) route 1) and READY; the real Dispatcher's ``ready`` (agent roles only) offers neither."""
    from ssds.dispatcher.schedule import ready
    from ssds.ledger.read import read_chain
    test.assertEqual(o.target, j["target"])
    test.assertEqual(w.d.current(j["id"]), F)
    test.assertTrue(w.s.acts(j["id"]))
    test.assertEqual((w.answer(o), w.readiness(o).state, w.discharge(o)), (j["id"], "ANSWERED", "OPEN"))
    revalidate = [r for r in w.obligations if r.kind == "REVALIDATE" and r.target == {"record": j["id"]}]
    test.assertEqual([(r.params, r.holder) for r in revalidate], [({"for": o.id}, "HUMAN")], revalidate)
    r, = revalidate
    test.assertEqual(w.readiness(r).state, "READY", w.readiness(r))
    test.assertIn(j["actor"], w.eligible_judges(r))
    chain = read_chain(f.ledger, "demo")
    tasks = ready(chain, f.trees, f.admission.qualification(chain), f.graph, f.admission.parents, frame=frame)
    test.assertFalse({o.id, r.id} & {t.obligation_id for t in tasks}, "answered ACCEPT; human-held REVALIDATE")
    return r


class Reapplication(TestCase):
    """T14/T15 (D3): SD-253's same-tenure reuse and its paired counterparts."""

    def fenced(self, f):
        j = changed_cutover(f)
        first, other, n, b, c, k, fence = f.fenced()
        settle_accept(f, other, n)
        return j, n

    def test_t14_t15_old_only_same_tenure_acceptance_counts_after_reapplication(self):
        """SD-253 old-only positive: the reapplication integrates as ordinary native work (no transition record), the
        unchanged signature keeps tenure n, and j (bound to n, on the exact restored r1) counts again: valid T with no
        fresh D3 acceptance. A freshness filter would fail this row."""
        with fixture() as f:
            j, n = self.fenced(f)
            transitions = len(f.state().of_kind("MODE_TRANSITION"))
            reapply(f, {"pkg/a.py": "a = 2\n"})
            k = f.publish_after_fence()
            d = f.workflow().d
            self.assertEqual((d.s.mode_spec("s1"), d.s.tenure("s1")), (NATIVE, n), "no new tenure from a new task")
            self.assertEqual(d.s.subject_triple("s1")[2], j["target"]["rev"], "the exact restored triple")
            self.assertEqual(len(d.s.of_kind("MODE_TRANSITION")), transitions, "no copied MODE_TRANSITION")
            self.assertEqual((d.acceptances("s1"), d.valid("s1")), ([j["id"]], T))
            self.assertNotEqual(k, n)

    def test_t17_duplicate_discharge_of_the_fenced_carrier_after_reapplication(self):
        """T17 duplicate-discharge leg (§8.3 step 7, legality.py; L9d-R9's composed reading): after the reapplication
        integrates and discharges the item obligation, the fenced cutover carrier's integrating request is refused with
        exactly {OBLIGATION_REENACTED, OBLIGATION_PREDICATE_UNMET, OBLIGATION_DISCHARGED}; no tenure or mode change."""
        with fixture() as f:
            changed_cutover(f)
            first, other, n, b, c, k, fence = f.fenced()
            settle_accept(f, other, n)
            old_task, old_cand = f.task, f.cand
            reapply(f, {"pkg/a.py": "a = 2\n"})
            k2 = f.publish_after_fence()
            entries = len(f.entries())
            got = f.composed().admit(integration_request(old_task, old_cand, len(f.entries()) - 1, f.head()))
            self.assertEqual((got.decision, set(got.reasons)), ("REJECT", {
                "OBLIGATION_REENACTED", "OBLIGATION_PREDICATE_UNMET", "OBLIGATION_DISCHARGED"}), got)
            s = f.state()
            self.assertEqual((s.mode_spec("s1"), s.tenure("s1")), (NATIVE, n))
            self.assertEqual(s.integrated[f.task.envelope["task_id"]], k2)
            self.assertLessEqual(len(f.entries()), entries + 1)

    def test_t14_fresh_d3_records_are_a_second_positive(self):
        with fixture() as f:
            j, n = self.fenced(f)
            reapply(f, {"pkg/a.py": "a = 2\n"})
            fresh = f.stamped_acceptance("s1", "2026-11-04T00:00:00Z")
            f.publish_after_fence()
            d = f.workflow().d
            self.assertEqual(d.valid("s1"), T)
            self.assertIn(fresh["id"], d.acceptances("s1"))

    def test_t15_ordinary_refusals_and_non_counting_records(self):
        """T15: without the transformation review the reapplication is refused by its ordinary owner (no invented
        ENACTMENT_CUTOVER); a NATIVE->NATIVE lifecycle record is SCHEMA_RECORD; an acceptance of another triple
        (r0) does not count for the restored r1."""
        from .test_phase_g_7a_schema import fields
        from ssds.ledger.read import with_id
        with fixture() as f:
            j, n = self.fenced(f)
            r0 = f.state().subject_triple("s1")
            a0 = f.acceptance("s1")
            reapply(f, {"pkg/a.py": "a = 2\n"}, review=False)
            got = f.composed().admit(f.integrating_request())
            self.assertEqual(got.decision, "REJECT")
            self.assertNotIn("ENACTMENT_CUTOVER", got.reasons)
            self.reached = tuple(sorted(got.reasons))
            self.assertIn("OBLIGATION_PREDICATE_UNMET", got.reasons, got)  # transcribed: the reached ordinary token
            rec = f.cutover_record(**{"from": NATIVE})
            f.assert_refused("SCHEMA_RECORD", rec)
            f.review()
            f.publish_after_fence()
            d = f.workflow().d
            self.assertNotIn(a0["id"], d.acceptances("s1"), "r0's acceptance is another triple")
            self.assertEqual(a0["target"]["rev"], r0[2])
            fields, with_id  # noqa: B018

    def broken_basis(self, f):
        """The cutover's own acceptance j on r1 also cites the unchanged ``design`` unit's content; after the fence and
        its ACCEPT, the reapplication restores the exact r1 but changes ``design``. Returns (j, n, workflow, ACCEPT)."""
        from ._scenario import content
        f.proposal()
        f.prepare(files={"pkg/a.py": "a = 2\n"})
        f.record_cutover()
        f.equivalence()
        frame = f.frame()
        j = f.acceptance("s1", frame=frame, basis=[content("design", frame.view.rev("design"))])
        first, other, n, b, c, k, fence = f.fenced()
        self.assertTrue(f.workflow().d.binds_tenure(j["id"], "s1", n))
        settle_accept(f, other, n)
        reapply(f, {"pkg/a.py": "a = 2\n", "design.md": "# Design\n\nChanged by the reapplication.\n"})
        f.publish_after_fence()
        w = f.workflow()
        o = next(o for o in w.obligations if o.kind == "ACCEPT" and w.subject_of(o) == "s1")
        return j, n, w, o

    def test_t15_broken_basis_record_on_the_exact_restored_triple_does_not_count(self):
        """T15 broken-basis counterpart (SD-253: "if all its ordinary terms still hold"; §5.5 basis currency): j keeps
        its tenure term (bound to n) but its basis no longer holds, so by its ordinary owner it is not current, s1
        stays F and the ACCEPT on r1 is not discharged."""
        with fixture() as f:
            j, n, w, o = self.broken_basis(f)
            d = w.d
            self.assertEqual((d.s.mode_spec("s1"), d.s.tenure("s1")), (NATIVE, n))
            self.assertEqual(d.s.subject_triple("s1")[2], j["target"]["rev"], "the exact restored triple")
            self.assertTrue(d.counts_for_tenure(j["id"], "s1"), "its tenure term holds (bound to n)")
            self.assertEqual(d.current(j["id"]), F, "its basis entry on design no longer holds")
            self.assertEqual(d.valid("s1"), F)
            self.assertEqual(o.target, j["target"])
            self.assertEqual(w.discharge(o), "OPEN", "a non-current passing answer discharges nothing")

    def test_t15_broken_basis_answer_derives_revalidate_and_is_not_stranded(self):
        """F-REVAL-1 (was this file's blocking cell): Manual §10.3 (no stranded obligation: a non-current judgment a
        current obligation depends on needs a ready or waiting route) and §10.2 ``REVALIDATE``; catalogue §10.2's trigger
        and R15 (a judgment obligation is never re-dispatched; acceptances keep their REVALIDATE). j still answers the
        ACCEPT on the exact restored r1 (ANSWERED, never dispatched again) and discharge stays OPEN, and REVALIDATE(j)
        for that ACCEPT is derived, held by j's human author, ready. j was current when admitted, in its own frame (the
        role Admission step 6 checked), so the /4 reading of ``Workflow._was_current`` counts it as once current."""
        with fixture() as f:
            j, n, w, o = self.broken_basis(f)
            assert_revalidation_routes(self, f, w, o, j)


    def test_t15_t24_other_tenure_record_on_the_exact_returned_triple_does_not_count(self):
        """T15/T24 other-tenure counterpart through a round trip (§1.6 acceptance belongs to a tenure; SD-252/SD-253):
        r0 -> r1 cut over at k1 (j1 on r1, bound to k1), rollback kb, a changed re-cutover r1 -> r2 at n (j2 on r2),
        fenced back to r1. j1 is on the exact returned triple but belongs to tenure k1: it is not in ACC, answers no
        ACCEPT, s1 stays F in tenure n and the ACCEPT on r1 is owed."""
        with fixture() as f:
            j1 = changed_cutover(f)
            f.review()
            k1 = f.publish_change()
            r1 = f.state().subject_triple("s1")
            self.assertEqual(j1["target"]["rev"], r1[2])
            kb = f.rollback()
            f.carrier("again", {"pkg/a.py": "a = 3\n"})
            f.proposal()
            f.record_cutover()
            f.equivalence()
            j2 = f.acceptance("s1", frame=f.frame())
            first, other, n, b, c, k, fence = f.fenced()
            w = f.workflow()
            d = w.d
            self.assertEqual(d.s.subject_triple("s1"), r1, "the fence returned r1's bytes")
            self.assertEqual((d.s.mode_spec("s1"), d.s.tenure("s1")), (NATIVE, n))
            self.assertLess(k1, kb)
            self.assertLess(kb, n)
            self.assertTrue(d.binds_tenure(j1["id"], "s1", k1))
            self.assertFalse(d.binds_tenure(j1["id"], "s1", n))
            self.assertTrue(w.s.acts(j1["id"]))
            self.assertEqual((d.acceptances("s1"), d.valid("s1")), ([], F))
            owed = [o for o in w.obligations if o.kind == "ACCEPT" and w.subject_of(o) == "s1"]
            self.assertEqual([o.target for o in owed], [j1["target"]], "the ACCEPT on r1 is owed")
            o, = owed
            self.assertNotIn(j1["id"], w._answers(o), "a passing other-tenure record answers nothing (B1 control)")
            self.assertNotEqual(w.readiness(o).state, "ANSWERED")
            j2  # noqa: B018

    def test_t14_t15_d1_d2_old_run_acceptance_does_not_count_after_reapplication(self):
        """SD-253 D1/D2: the reapplication is a new enactment and a new run; the old run's j does not count; the
        new run's revising review and acceptance are owed (gate-free policy instance; gates are blocking cells)."""
        from .test_phase_g_7biv_fence import NativeD2
        for domain in ("D1", "D2"):
            with self.subTest(domain=domain), native_fixture(domain) as f:
                j, (first, other, n, b, c, k, fence) = NativeD2.fenced(NativeD2("run"), f)
                settle_accept(f, other, n)
                reapply(f, {"pkg/a.py": "a = 2\n"}, review=False)
                frame_kinds = {o.kind for o in f.frame_workflow().obligations if f.frame_workflow().subject_of(o) == "s1"}
                self.assertIn("REVIEW_REVISION", frame_kinds, "D1/D2 need the new enactment's revising review")
                self.assertIn("ACCEPT", frame_kinds, "the old-run j does not answer ACCEPT in the new run")
                self.assertEqual(f.frame_workflow().d.valid("s1"), F, "no fresh run-bound records yet (SD-253)")


    def test_t14_t15_d1_d2_old_run_pass_is_no_answer_and_the_task_is_dispatchable(self):
        """N4 (Codex review's stronger run-filter oracle): §10.3/§13, SD-253: the old run's PASS on the restored triple
        is not an answer to the new run's ACCEPT, so readiness is not ANSWERED and the acceptance task is not
        suppressed; validity alone cannot see this (removing the D1/D2 run filter in ``_answers`` must fail here)."""
        from .test_phase_g_7biv_fence import NativeD2
        for domain in ("D1", "D2"):
            with self.subTest(domain=domain), native_fixture(domain) as f:
                old, (_, other, n, _, _, _, _) = NativeD2.fenced(NativeD2("run"), f)
                settle_accept(f, other, n)
                reapply(f, {"pkg/a.py": "a = 2\n"}, review=False)
                w = f.frame_workflow()
                o = next(o for o in w.obligations if o.kind == "ACCEPT" and w.subject_of(o) == "s1")
                self.assertEqual(o.target["rev"], old["target"]["rev"], "the old run's PASS is on this exact triple")
                self.assertTrue(w.s.acts(old["id"]))
                self.assertNotEqual(w.s.runs.named(old["id"], "s1"), w.s.runs.rid("s1"), "another run")
                self.assertNotIn(old["id"], w._answers(o))
                self.assertIsNone(w.answer(o), "a prior-run PASS must not stop the new acceptance task")
                self.assertNotEqual(w.readiness(o).state, "ANSWERED")


class UnitReapplication(TestCase):
    """T14 unit leg; §19.5/§22.2, R6/R7, SD-253, §5.10 (b) (a work review judges every unit the work changed, retained
    output history included). Adopted from the Codex review's
    ``test_unit_reapplication_with_retained_output_review_basis``; it replaces the build report's REVIEW_BASIS_MINIMUM
    boundary claim, which came from an insufficient review basis, not from the recovery geometry."""

    def test_t14_unit_reapplication_with_retained_output_review_basis(self):
        """After a fenced native unit entry (u -> s2 kept, old manifest on the tree), an ordinary reapplication task
        restores the moved manifest: its frame exists, starts no tenure and carries no cutover; a review whose basis
        is the item plus the content of s1, s2 and ssds.manifest is admitted; integration ACCEPTs with no reasons;
        u -> s2 stays, s2 keeps tenure n, the old acceptance counts again (SD-253) and s2 is ok and valid T."""
        from ._fixtures import git
        from ._rollback_fixture import fixture as rb_fixture
        from ._scenario import attested, content, retained_output_units
        from ._unit_rollback_fixture import Units
        from .test_gate_lift_l8i_integration import AUTHOR_SLOTS
        with rb_fixture(Units) as f:
            f.s2_native()
            source = f.state().mode_spec(f.p_home)
            f.proposal(subject=f.p_home)
            f.move("item", "s2")
            f.cutover(f.unit_cutover_record(source))
            old = f.acceptance("s2", frame=f.frame())
            f.release("p")
            _, other, n, _, c, _, _ = f.fenced()
            got = other.admit(f.decision_request(f.fence_attention(n), "ACCEPT"))
            self.assertEqual(got.refused, ())
            d = f.workflow().d
            self.assertEqual((d.ok("s2"), d.valid("s2")), (False, F), "before recovery (T13)")
            manifest = git(f.product, "show", f"{c}:.ssds/manifest.toml") + "\n"
            transitions = len(f.state().of_kind("MODE_TRANSITION"))
            f.task = f.issue_for(f.o)
            f.result, f.x = f.submission(f.task, {".ssds/manifest.toml": manifest}, slots=AUTHOR_SLOTS)
            got = f.admit(f.signed(f.task, [f.result]))
            self.assertIn(f.result["id"], got.admitted, got)
            f.cand = f.result["target"]["candidate"]
            fr = f.frame()
            self.assertTrue(fr.exists)
            self.assertFalse(fr.cutovers, "no copied cutover (R7)")
            self.assertFalse(fr.structural.tenure_starts, "no second crossing, no new tenure")
            s = f.state()
            units = set(fr.changed) | retained_output_units(s, f.x, fr.view)
            units = sorted(u for u in units if u in fr.structure.units)
            self.assertEqual(units, ["s1", "s2", "ssds.manifest"], "the work's judged units (§5.10 (b))")
            basis = [content(f.item, s.view.rev(f.item))] + [content(u, fr.view.rev(u)) for u in units]
            verdict = record("REVIEW", target={"transformation": f.x}, outcome="PASS", actor=f.human(),
                             frame={"transformation": f.x}, basis=basis)
            got = f.by_human(*attested(verdict))
            self.assertIn(verdict["id"], got.admitted, got)
            got = f.composed().admit(f.integrating_request())
            self.assertEqual((got.decision, got.reasons), ("ACCEPT", ()), got)
            w = f.workflow()
            self.assertEqual(len(w.s.of_kind("MODE_TRANSITION")), transitions, "no MODE_TRANSITION copied")
            self.assertEqual(w.s.view.structure.subj("u"), "s2")
            self.assertEqual((w.s.mode_spec("s2"), w.s.tenure("s2")), (NATIVE, n))
            self.assertTrue(w.d.ok("s2"))
            self.assertIn(old["id"], w.d.acceptances("s2"))
            self.assertEqual(w.d.valid("s2"), T)


    def test_t14_t16_unit_exit_after_the_recovered_fenced_entry(self):
        """T16's unit actual structural route after a fence (R6/R7; iii-R4/R5): once the ordinary reapplication has
        restored the moved manifest (no quarantine, u -> s2, tenure n), p's ordinary native exit from s2 to LEGACY s4
        with its own approval record integrates through the real owners; u routes to s4, which stays LEGACY."""
        from ._fixtures import git
        from ._rollback_fixture import fixture as rb_fixture
        from ._scenario import attested, content, retained_output_units
        from ._recutover_fixture import Recut
        from ._unit_rollback_fixture import Units
        from .test_gate_lift_l8i_integration import AUTHOR_SLOTS
        with rb_fixture(Units) as f:
            f.s2_native()
            source = f.state().mode_spec(f.p_home)
            f.proposal(subject=f.p_home)
            f.move("item", "s2")
            f.cutover(f.unit_cutover_record(source))
            f.acceptance("s2", frame=f.frame())
            f.release("p")
            _, other, n, _, c, _, _ = f.fenced()
            self.assertEqual(other.admit(f.decision_request(f.fence_attention(n), "ACCEPT")).refused, ())
            manifest = git(f.product, "show", f"{c}:.ssds/manifest.toml") + "\n"
            f.task = f.issue_for(f.o)
            f.result, f.x = f.submission(f.task, {".ssds/manifest.toml": manifest}, slots=AUTHOR_SLOTS)
            self.assertIn(f.result["id"], f.admit(f.signed(f.task, [f.result])).admitted)
            f.cand = f.result["target"]["candidate"]
            fr, s = f.frame(), f.state()
            units = sorted(u for u in set(fr.changed) | retained_output_units(s, f.x, fr.view) if u in fr.structure.units)
            basis = [content(f.item, s.view.rev(f.item))] + [content(u, fr.view.rev(u)) for u in units]
            verdict = record("REVIEW", target={"transformation": f.x}, outcome="PASS", actor=f.human(),
                             frame={"transformation": f.x}, basis=basis)
            self.assertIn(verdict["id"], f.by_human(*attested(verdict)).admitted)
            Recut.publish_after_fence(f)
            self.assertTrue(f.workflow().d.ok("s2"))
            f.p_home = "s2"
            f.exit_carrier("concurrent", "s4")
            f.cutover(f.unit_rollback_record())
            f.review()
            got = f.composed().admit(f.integrating_request())
            self.assertEqual((got.decision, got.reasons), ("ACCEPT", ()), got)
            s = f.state()
            self.assertEqual((s.view.structure.subj("u"), s.mode_spec("s4"), s.mode_spec("s2")), ("s4", LEGACY, NATIVE))


class RollbackAfterFence(TestCase):
    """T16; SD-250/SD-251, 7b-iii-R3/R7: an otherwise eligible subject rolls back after a settled fence."""

    def test_t16_settled_fence_then_rollback_then_re_cutover(self):
        with fixture() as f:
            l0 = f.acceptance("s1", legacy=True)
            changed_cutover(f)
            first, other, n, b, c, k, fence = f.fenced()
            got = other.admit(f.decision_request(f.fence_attention(n), "REJECT"))
            self.assertEqual(got.refused, (), got)
            kb = f.rollback()
            s = f.state()
            self.assertEqual((s.mode_spec("s1"), s.tenure("s1")), (LEGACY, kb), "legacy at b, not a Git checkout")
            self.assertEqual(f.workflow().d.acceptances("s1"), [])
            l1 = f.fresh_import(l0, "2026-11-05T00:00:00Z")
            self.assertEqual(f.workflow().d.acceptances("s1"), [l1["id"]])
            f.carrier("again")
            f.record_cutover()
            j2 = f.acceptance("s1", frame=f.frame())
            f.review()
            k2 = f.publish_after_fence()
            d = f.workflow().d
            self.assertEqual((d.s.mode_spec("s1"), d.s.tenure("s1"), d.acceptances("s1")), (NATIVE, k2, [j2["id"]]))

    def test_t16_identity_broken_stay_is_refused_after_a_settled_fence(self):
        """T16 identity-broken refusal control composed with a settled fence (SD-250; iii-R3's Stay
        ``test_t5_identity_loss_breaks_the_stay`` geometry): p's own stay, then demotion and restoration with no later
        own cutover, the restoration's effect fenced and the fence kept. Admitted structure is fence-invariant (§1.6:
        an absorption never changes it), so p is still a NATIVE subject without its own stay: the rollback is refused
        ENACTMENT_ROLLBACK (gaining subject identity) and nothing is appended."""
        from ._rollback_fixture import Nested
        from .test_gate_lift_l8i_integration import NESTED, PROMOTED
        with fixture(Nested) as f:
            f.promote_legacy()
            f.subject_cutover("cut", "p", LEGACY)
            f.subject_cutover("concurrent", "s1", LEGACY)
            parent = f.acceptance("s1")
            f.demote()
            f.prepare_change("restore", NESTED, PROMOTED)
            f.acceptance("p", frame=f.frame(), basis=f.source_basis(parent))
            first, other, n, b, c, k, fence = f.fenced()
            got = other.admit(f.decision_request(f.fence_attention(n), "REJECT"))
            self.assertEqual(got.refused, (), got)
            self.assertEqual(f.route(), "COORDINATE:kept-fence")
            s = f.state()
            self.assertEqual((s.mode_spec("p"), s.view.structure.subj("p")), (NATIVE, "p"), "the admitted restoration")
            f.refused("ENACTMENT_ROLLBACK.*gaining subject identity", f.rollback_record(subject="p"), subject="p")

    def test_t16_unsettled_observation_halts_the_rollback(self):
        """R7/R8: a rollback signed against an unreconciled observation meets the existing outer AdmissionHalted and
        appends nothing; after the normal path reconciles (the takeover fence) a freshly head-bound signature is
        admitted (no obs-null recovery rollback, no fabricated lifecycle REJECT)."""
        from ssds.admission.request import AdmissionHalted
        from .test_gate_lift_l7e import WAIT
        with fixture() as f:
            changed_cutover(f)
            f.integrated(paused=True)
            other = f.incarnation()
            from dataclasses import replace
            other = replace(other, lifecycle_kinds=f.admission.lifecycle_kinds)
            rec = f.rollback_record()
            from ._fixtures import sshsig
            sig = sshsig(f.private, other.lifecycle_message(rec))
            before = len(f.entries())
            with self.assertRaises(AdmissionHalted):
                other.admit_lifecycle(rec, sig, f.head())
            self.assertEqual(len(f.entries()), before)
            from ssds.admission.request import PublicationWaiting
            with self.assertRaises(PublicationWaiting):
                other.admit(f.human_request())  # the normal path: the takeover wait starts
            f.now += WAIT
            other.admit(f.human_request())  # then the takeover fences
            self.assertEqual(len(f.fences()), 1)
            sig = sshsig(f.private, other.lifecycle_message(rec))
            k = other.admit_lifecycle(rec, sig, f.head())
            self.assertEqual((f.state().mode_spec("s1"), f.state().tenure("s1")), (LEGACY, k))


class Freeze(TestCase):
    """T25; 7b-i Repair 2/SD-165/I1 on the re-cutover: a held freeze waits non-merit; relief releases the same X;
    REVOKED ends it (latched)."""

    def test_t25_re_cutover_freeze_wait_and_relief(self):
        from .test_gate_lift_gr29_freeze import establish
        from ._scenario import adjudication, attested
        for status in ("BLOCKED", "PROVISIONAL", "REVOKED"):
            with self.subTest(status=status), fixture() as f:
                f.first()
                f.rollback()
                f.carrier("again")
                f.record_cutover()
                f.acceptance("s1", frame=f.frame())
                f.review()
                task = f.task.envelope["task_id"]
                ch = establish(f, status)
                self.assertEqual(f.frame().no_frame, "freeze")
                ref = f.ref()
                got = f.integrate()
                self.assertEqual(got.decision, "REJECT")
                self.assertNotIn("ENACTMENT_CUTOVER", got.reasons)
                self.assertEqual((f.ref(), f.state().mode_spec("s1")), (ref, LEGACY))
                item = f.w().items.of(f.o.id)
                if status == "REVOKED":
                    self.assertIsNone(item.pending, "an independent end latches; fresh work is needed")
                    self.assertIn("OBLIGATION_PREDICATE_UNMET", got.reasons)
                else:
                    self.assertEqual(item.pending.task, task)
                    self.assertFalse(on_merits(set(got.reasons)), got)
                    verdict = adjudication(ch["id"], "DISMISSED", actor=f.human())
                    self.assertIn(verdict["id"], f.by_human(*attested(verdict)).admitted)
                    k2 = f.publish_change()
                    self.assertEqual((f.state().mode_spec("s1"), f.state().tenure("s1")), (NATIVE, k2))


class Consumers(TestCase):
    """T21; Manual §26.1/§10.2/§19.1: journals are inert; held routing follows the held mode around the round trip."""

    def test_t21_journals_and_routing_before_and_after_rollback_and_re_cutover(self):
        from ssds.derivation import Support, Workflow
        from ssds.dispatcher.journal import Journal
        from ssds.interface.render import Renderer
        with fixture() as f:
            f.first()

            def routed():
                w = f.w()
                r = Renderer(w, {}, lambda *_: None)
                return {o.id: r.governs(o)["mode"] for o in w.obligations if w.subject_of(o) == "s1"}

            def value():
                s = f.state()
                return (dict(s.mode_spec("s1")), s.tenure("s1"), tuple((o.id, o.kind) for o in Workflow(Support(s)).obligations))
            for stage in ("native", "rollback", "recut"):
                if stage == "rollback":
                    f.rollback()
                elif stage == "recut":
                    f.carrier("again")
                    f.record_cutover()
                    f.acceptance("s1", frame=f.frame())
                    f.review()
                    f.publish_change()
                expected = value()
                Journal(f.home, "demo").intent(f"t-probe-{stage}", "not-an-owner", f.last().position, f.last().digest)
                Journal(f.home, "other-journal").intent("unrelated", "x", 0, "sha256:" + "f" * 64)
                self.assertEqual(value(), expected, stage)
                mode = "LEGACY" if stage == "rollback" else "NATIVE"
                self.assertTrue(all(m == mode for m in routed().values()), (stage, routed()))


    def dispatch(self, f, subject="s1", *, frame=None):
        """The real Dispatcher chain at the qualified head: ``ready`` -> ``issuable`` -> ``brief_for`` -> ``issue``, for
        ``subject``'s ACCEPT (None when none is ready). Returns (ready tasks, issued envelope or None)."""
        from ssds.dispatcher import brief_for, issue
        from ssds.dispatcher.journal import Journal
        from ssds.dispatcher.schedule import issuable, ready
        from ssds.interface.render import Renderer
        from ssds.ledger.read import read_chain
        chain = read_chain(f.ledger, "demo")
        held = f.admission.qualification(chain)
        self.assertTrue(held.current)
        journal = Journal(f.home, "demo")
        tasks = ready(chain, f.trees, held, f.graph, f.admission.parents, frame=frame)
        allowed, _ = issuable(tasks, journal.open_tasks())
        w = frame_workflow(f, frame) if frame is not None else f.w()
        by_id = {o.id: o for o in w.obligations}
        mine = [t for t in allowed if t.kind == "ACCEPT" and w.subject_of(by_id[t.obligation_id]) == subject]
        if not mine:
            return tasks, None, w
        task, = mine
        governs = Renderer(w, {}, lambda *_: None).governs(by_id[task.obligation_id])
        text = brief_for(chain, f.trees, held, task, "HARNESS", lambda *_: None, f.graph, f.admission.parents,
                         frame=frame)
        self.assertTrue(text)
        issued = issue(journal, f.issuer, task, held, governs=governs, route="HARNESS", brief=text, workflow=w)
        self.assertEqual(issued.envelope["obligation_id"], task.obligation_id)
        return tasks, issued, w

    def test_t21_dispatcher_chain_around_the_round_trip(self):
        """T21 consumer leg; Manual §26.1/§10.2/§10.3/§19.1, R10: after the rollback the real Dispatcher issues no
        native ACCEPT for s1 (LEGACY); in the re-cutover's frame it issues the returned triple's ACCEPT governed
        NATIVE with a brief (SD-254/R2: j1 answers nothing there); once the new carrier's own acceptance answers it
        the frame offers no ACCEPT again (§10.3: an answered obligation is never dispatched again); after k2 none."""
        with fixture() as f:
            e1, k1 = f.first()
            f.rollback()
            _, issued, _ = self.dispatch(f)
            self.assertIsNone(issued, "no native ACCEPT for the LEGACY subject")
            f.carrier("again")
            f.record_cutover()
            f.review()
            _, issued, w = self.dispatch(f, frame=f.x)
            self.assertIsNotNone(issued, "the returned triple's ACCEPT is derived and dispatched in the frame")
            self.assertEqual(issued.envelope["governs"]["mode"], "NATIVE")
            o = next(o for o in w.obligations if o.id == issued.envelope["obligation_id"])
            self.assertEqual(o.target, e1.witness["target"], "the exact triple j1 judged")
            j2 = f.acceptance("s1", frame=f.frame())
            _, again, w = self.dispatch(f, frame=f.x)
            self.assertIsNone(again, "answered: never dispatched again")
            self.assertEqual(w.answer(o), j2["id"])
            k2 = f.publish_change()
            _, after, _ = self.dispatch(f)
            self.assertIsNone(after)
            self.assertEqual((f.state().mode_spec("s1"), f.state().tenure("s1")), (NATIVE, k2))

    def test_t21_t9_dispatcher_issues_the_returned_triples_accept_after_a_fence(self):
        """T21/T9 consumer leg; SD-252 ("derived and dispatched"): after a fence returns r0 the real Dispatcher issues
        the ACCEPT on r0, governed NATIVE (native governance stays), with a brief; a qualifying native acceptance of r0
        answers it and validity becomes T (third exit), after which none is offered."""
        from .test_phase_g_7biv_fence import Lost
        with fixture() as f:
            r0, j, n, k, other = Lost.fenced_changed(Lost("run"), f)
            _, issued, w = self.dispatch(f)
            self.assertIsNotNone(issued)
            o = next(o for o in w.obligations if o.id == issued.envelope["obligation_id"])
            self.assertEqual((o.target["rev"], issued.envelope["governs"]["mode"]), (r0[2], "NATIVE"))
            a = f.acceptance("s1")
            self.assertEqual(f.workflow().d.valid("s1"), T)
            _, again, _ = self.dispatch(f)
            self.assertIsNone(again)
            a  # noqa: B018


class Loss(TestCase):
    """T27; §19.7/iii-R6/T25: loss and the round trip compose; no old native witness or import revives."""

    def test_t27_retained_cutover_loss_rollback_and_the_earlier_carrier_boundary(self):
        """The retained cutover and an admitted loss compose with the rollback: neither the pre-loss import nor the
        native witness j1 counts after kb. A new carrier after the loss meets an earlier boundary on the real route:
        the plan acceptance its item needs precedes the loss boundary without continuity (§23.6), so its cutover
        record is refused ENACTMENT_FRAME (no bound accepted item); the re-cutover leg is not reachable here."""
        from ssds.admission.request import EntryInvalid
        from .test_phase_g_7biii_subject import LossBoundary
        with fixture() as f:
            old = f.acceptance("s1", legacy=True)
            e1, k1 = f.first()
            held = f.last()
            f.by_human(record("FINDING", target={"units": ["s1"]}, actor=f.human(), outcome="REPORTED",
                              fields={"note": "lost suffix"}))
            LossBoundary.lose_suffix(None, f, held)
            kb = f.rollback()
            d = f.workflow().d
            self.assertEqual((d.s.mode_spec("s1"), d.s.tenure("s1"), d.acceptances("s1")), (LEGACY, kb, []))
            self.assertFalse(d.binds_tenure(e1.witness["id"], "s1", kb))
            f.carrier("again")
            before = len(f.entries())
            with self.assertRaisesRegex(EntryInvalid, "ENACTMENT_FRAME: the carrier needs its bound accepted item"):
                f.record_cutover()
            self.assertEqual(len(f.entries()), before)
            self.assertEqual(f.state().mode_spec("s1"), LEGACY)
            old  # noqa: B018


class CompleteWitness(TestCase):
    """T26; R8/iii-R7, iii-T15's complete witness: a pending unit rollback X out of NATIVE s2; s2's own subject rollback;
    s2's released 6b departure to UNGOVERNED; a fresh cutover of s2 to the same NATIVE token. X and its approval are
    still applicable on legal geometry, so the changed source tenure and stay give REF_TARGET (merit): X ends and
    nothing moves; no isolated ENACTMENT_ROLLBACK wait is claimed."""

    def test_t26_source_round_trip_through_ungoverned_refuses_the_pending_exit(self):
        from ssds.admission.engine import integration_codes
        from ._rollback_fixture import UNGOVERNED
        from ._unit_rollback_fixture import Units

        class Home(Units):
            HOME = "s2"

        with fixture(Home) as f:
            f.s2_native()
            f.exit_carrier()
            x = f.saved_carrier()
            f.cutover(f.unit_rollback_record())
            f.review()
            f.rollback(f.rollback_record(subject="s2"))
            release = f.release("s2")
            f.transition("s2", UNGOVERNED, release)
            self.assertEqual(f.state().mode_spec("s2"), UNGOVERNED)
            f.prepare_candidate("demote", {"theory.md": "t\n"})
            f.cutover(f.cutover_record(subject="s2", **{"from": UNGOVERNED}))
            f.acceptance("s2", frame=f.frame())
            f.review()
            k = f.publish_change()
            s = f.state()
            self.assertEqual((s.mode_spec("s2"), s.tenure("s2")), (NATIVE, k), "the same NATIVE token, a new stay")
            f.restore_carrier(x)
            item = f.w().items.of(f.o.id)
            self.assertIsNotNone(item.pending, "X is still pending: no earlier end")
            self.assertTrue(f.frame().exists)
            merits = set()
            self.assertEqual(integration_codes(f.cand, f.workflow().d, f.task.binding(f.integrating_request()),
                                               integration_merits=merits), {"REF_TARGET"})
            self.assertEqual(merits, {"REF_TARGET"}, "merit: the repaired ii/iii native D4 widening")
            got = f.composed().admit(f.integrating_request())
            self.assertEqual((got.decision, got.reasons), ("REJECT", ("REF_TARGET",)), got)
            self.assertIsNone(f.w().items.of(f.o.id).pending, "a merit refusal ends X")
            self.assertEqual(f.state().view.structure.subj("u"), "s2", "nothing moves")


transformation_id, F  # noqa: B018


class FrameAnswerRevalidation(TestCase):
    """F-REVAL-1 beyond the reapplication: on /4 a frame acceptance answering an ACCEPT, of an ordinary native change
    or in its own pending cutover frame, that later loses currency derives REVALIDATE (Manual §10.2, §10.3, §8.3 step 6;
    catalogue §7.3, §10.2); the admitted-acceptance control is unchanged; /2 keeps its frozen reading (pinned)."""

    def ordinary_change(self, f, *, framed):
        """After a cutover (tenure n), an ordinary native change of s1 accepted by j, in its frame (``framed``) or
        admitted after it integrates, j also citing ``design``; then another item changes ``design``."""
        f.proposal()
        f.prepare(files={"pkg/a.py": "a = 2\n"})
        f.record_cutover()
        f.equivalence()
        f.acceptance("s1", frame=f.frame())
        f.review()
        n = f.publish_change()
        f.prepare_candidate("concurrent", {"pkg/a.py": "a = 3\n"})
        if framed:
            frame = f.frame()
            j = f.acceptance("s1", frame=frame, basis=[content("design", frame.view.rev("design"))])
            f.review()
            f.publish_change()
        else:
            f.review()
            f.publish_change()
            j = f.acceptance("s1", basis=[content("design", f.state().view.rev("design"))])
        w = f.workflow()
        self.assertEqual((w.s.mode_spec("s1"), w.s.tenure("s1"), w.d.valid("s1")), (NATIVE, n, T))
        self.assertEqual(w.d.acceptances("s1"), [j["id"]])
        f.prepare_candidate("cut", {"design.md": "# Design\n\nChanged by a later item.\n"})
        f.review()
        f.publish_change()
        w = f.workflow()
        self.assertEqual(w.d.valid("s1"), F)
        o, = [o for o in w.obligations if o.kind == "ACCEPT" and w.subject_of(o) == "s1"]
        return j, w, o

    def test_ordinary_native_change_frame_acceptance_derives_revalidate(self):
        """Not a cutover: the change keeps tenure n, so j counts by its admission inside the tenure (no binding); it
        was current in its own frame when admitted and acts once its enactment integrates."""
        with fixture() as f:
            j, w, o = self.ordinary_change(f, framed=True)
            self.assertNotEqual(j["frame"], "ADMITTED")
            assert_revalidation_routes(self, f, w, o, j)

    def test_admitted_acceptance_control_is_unchanged(self):
        """Control: the same history with j admitted (no frame) derives the same REVALIDATE route by the admitted-state
        reading, which F-REVAL-1 does not change (it passes on the pre-repair tree too)."""
        with fixture() as f:
            j, w, o = self.ordinary_change(f, framed=False)
            self.assertEqual(j["frame"], "ADMITTED")
            assert_revalidation_routes(self, f, w, o, j)

    def test_pending_cutover_frame_acceptance_derives_revalidate_in_its_frame(self):
        """In the pending cutover's own frame (the Dispatcher's explicit frame workflow, 7a-R6): the prospective j loses
        its ``design`` basis when another item changes ``design`` on the admitted line; in the frame j still answers the
        ACCEPT, which is OPEN, and REVALIDATE(j) is derived there; the admitted state derives no ACCEPT or REVALIDATE."""
        with fixture() as f:
            f.proposal()
            f.prepare(files={"pkg/a.py": "a = 2\n"})
            f.record_cutover()
            f.equivalence()
            frame, x = f.frame(), f.x
            j = f.acceptance("s1", frame=frame, basis=[content("design", frame.view.rev("design"))])
            self.assertEqual(frame_workflow(f, x).d.current(j["id"]), T)
            f.prepare_candidate("concurrent", {"design.md": "# Design\n\nChanged on the admitted line.\n"})
            f.review()
            f.publish_change()
            w = frame_workflow(f, x)
            o, = [o for o in w.obligations if o.kind == "ACCEPT" and w.subject_of(o) == "s1"]
            assert_revalidation_routes(self, f, w, o, j, frame=x)
            admitted = f.workflow()
            self.assertFalse([r for r in admitted.obligations if r.target == {"record": j["id"]}])
            self.assertEqual(admitted.s.mode_spec("s1"), LEGACY)

    def test_slash2_frame_acceptance_keeps_the_frozen_reading_pinned_not_accepted(self):
        """Decided known limitation (SD-267, stakeholder record item 145; the method name predates it): /2's frozen
        rule reads a frame record's currency in the admitted state at its position, where it never acts, so an
        ordinary native change's frame acceptance that later loses currency still answers the ACCEPT (ANSWERED, OPEN)
        with no REVALIDATE. /1-/3 stay frozen (7a-R1, SD-229); the stranding is disclosed at L10 and cutover to /4,
        where F-REVAL-1 is repaired, is the remedy. F-REVAL-1's /4 reading must not change /1-/3."""
        from .test_gate_lift_l8i_integration import SignedCarrier
        f = SignedCarrier("run")
        try:
            f.setUp()
            f.prepare_candidate("item", {"pkg/a.py": "a = 2\n"})
            frame = f.frame()
            j = f.acceptance("s1", frame=frame, basis=[content("design", frame.view.rev("design"))])
            f.review()
            f.publish_change()
            self.assertEqual(f.workflow().d.valid("s1"), T)
            f.prepare_candidate("demote", {"design.md": "# Design\n\nChanged by a later item.\n"})
            f.review()
            f.publish_change()
            w = f.workflow()
            self.assertEqual(w.s.h.ruleset(w.s.n)["system"], "ssds-rules/2")
            o, = [o for o in w.obligations if o.kind == "ACCEPT" and w.subject_of(o) == "s1"]
            self.assertEqual((w.d.current(j["id"]), w.answer(o), w.readiness(o).state, w.discharge(o)),
                             (F, j["id"], "ANSWERED", "OPEN"))
            self.assertEqual([r for r in w.obligations if r.kind == "REVALIDATE"], [])
        finally:
            f.doCleanups()
