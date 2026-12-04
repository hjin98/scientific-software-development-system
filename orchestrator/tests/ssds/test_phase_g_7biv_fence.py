"""7b-iv slice 2, T9-T13, T17 and T24: lost cutover effects, fences and native recovery.

Validity and obligations are read through the composition's own reader (``workflow()``: the ledger graph and the
product's parent reader), which classifies publication; a reader without ancestry would not see OVERTAKEN.

Oracles: Manual §1.6/§5.5/§7.6/§10.2, §19.1/§19.5, §22.1-§22.3 and catalogue §22.2-§22.3 (a fence is a real
absorption; OVERTAKEN keeps the integration; settlement and the human fence decision), SD-252 (C-7b-iv-1: after a
cutover carrier is fenced or overtaken, invalidity follows ordinary validity; native governance stays; new duties
follow lost subject output, a changed run or quarantine; a qualifying native acceptance of the restored bytes is a
third way out, without reapplication or rollback; the Manual §19.5/§32.2 sentence is amended later, so SD-252 is this
file's oracle), 7b-iv-R5/R7. Fixtures: real signed Admission, real Git publisher with a paused process and a takeover
clock (L7e), real Support/Workflow; crash injection only stops the publisher after the qualified append.
"""
from contextlib import contextmanager
from unittest import TestCase

from ssds.admission.request import PublicationWaiting
from ssds.derivation import F, P, T
from ssds.derivation.publication import OVERTAKEN, PUBLISHED
from ._recutover_fixture import LEGACY, NATIVE, Recut, fixture, native_fixture
from ._scenario import on_record
from .test_gate_lift_l7e import WAIT


def changed_cutover(f, files=None):
    """A changed-subject cutover r0 -> r1 ready to integrate: status, record c1, exact equivalence, j."""
    f.proposal()
    f.prepare(files=files or {"pkg/a.py": "a = 2\n"})
    f.record_cutover()
    f.equivalence()
    j = f.acceptance("s1", frame=f.frame())
    return j


def accept_kinds(w, subject="s1"):
    return {(o.kind, o.target.get("rev")) for o in w.obligations if w.subject_of(o) == subject}


class Lost(TestCase):
    """T9/T24 (D3): the changed subject's effect is fenced; native mode, tenure k and bind(j)=k stay; validity F
    until a qualifying native acceptance of the returned r0, which then gives valid T in tenure k (third exit)."""

    def fenced_changed(self, f):
        r0 = f.state().subject_triple("s1")
        j = changed_cutover(f)
        first, other, n, b, c, k, fence = f.fenced()
        return r0, j, n, k, other

    def test_t9_fence_keeps_native_tenure_and_derives_ordinary_recovery(self):
        """PublicationWaiting before the wait, then the real fence; n OVERTAKEN, still integrated; s1 NATIVE in tenure
        n; j bound to n but on the lost r1; immediately F; ordinary ACCEPT derived on the returned r0 (SD-252)."""
        with fixture() as f:
            r0, j, n, k, other = self.fenced_changed(f)
            s = f.state()
            self.assertEqual(f.classes()[n], OVERTAKEN)
            self.assertIn(f.task.envelope["task_id"], s.integrated)
            self.assertEqual((s.mode_spec("s1"), s.tenure("s1")), (NATIVE, n), "§22.2: no implicit rollback")
            self.assertEqual(s.subject_triple("s1"), r0, "the fence restored r0's bytes")
            d = f.workflow().d
            self.assertTrue(d.binds_tenure(j["id"], "s1", n), "bind(j) = n remains a ledger fact")
            self.assertNotEqual(j["target"]["rev"], r0[2], "j judged the lost r1")
            self.assertEqual((d.acceptances("s1"), d.valid("s1")), ([], F), "immediate missing-acceptance F")
            self.assertIn(("ACCEPT", r0[2]), accept_kinds(f.workflow()), "SD-252: ordinary ACCEPT on the returned r0")

    def test_t24_third_exit_native_acceptance_of_r0_in_the_reapply_pending_branch(self):
        """SD-252 positive: after settlement and a human ACCEPT of the fence (reapplication owed, not done), a native
        acceptance of r0 gives valid T in tenure n with neither reapplication nor rollback."""
        with fixture() as f:
            r0, j, n, k, other = self.fenced_changed(f)
            got = other.admit(f.decision_request(f.fence_attention(n), "ACCEPT"))
            self.assertEqual(got.refused, (), got)
            self.assertEqual(f.route(), "re-dispatch", "reapplication is pending")
            a = f.acceptance("s1")
            d = f.workflow().d
            self.assertEqual((d.acceptances("s1"), d.valid("s1")), ([a["id"]], T))
            self.assertEqual((d.s.mode_spec("s1"), d.s.tenure("s1")), (NATIVE, n), "same tenure, no rollback")
            self.assertNotIn(("ACCEPT", r0[2]), accept_kinds(f.workflow()))

    def test_t17_t24_keep_fence_alone_gives_nothing_then_third_exit(self):
        """T17/T24: NOT_SETTLED is the fence routes' (L7e); keep-fence (REJECT) changes no mode, tenure or acceptance;
        validity stays F until the qualifying native acceptance of r0 clears it (SD-252)."""
        with fixture() as f:
            r0, j, n, k, other = self.fenced_changed(f)
            got = other.admit(f.decision_request(f.fence_attention(n), "REJECT"))
            self.assertEqual(got.refused, (), got)
            self.assertEqual(f.route(), "COORDINATE:kept-fence")
            d = f.workflow().d
            self.assertEqual((d.s.mode_spec("s1"), d.s.tenure("s1"), d.valid("s1")), (NATIVE, n, F),
                             "keep-fence supplies no acceptance and no legacy governance")
            self.assertIn(("ACCEPT", r0[2]), accept_kinds(f.workflow()))
            a = f.acceptance("s1")
            self.assertEqual((f.workflow().d.acceptances("s1"), f.workflow().d.valid("s1")), ([a["id"]], T))

    def test_t24_negatives_leave_validity_f(self):
        """SD-252 negatives: acceptance of the lost r1 only (j) and the pre-cutover legacy import of r0 leave F; an
        acceptance of r0 admitted in the earlier legacy tenure does not count in tenure n."""
        with fixture() as f:
            l0 = f.acceptance("s1", legacy=True)
            early = f.stamped_acceptance("s1", "2026-10-30T00:00:00Z", frame=False)
            r0, j, n, k, other = self.fenced_changed(f)
            d = f.workflow().d
            self.assertEqual(early["target"]["rev"], r0[2], "the same triple as the returned bytes")
            self.assertEqual((d.acceptances("s1"), d.valid("s1")), ([], F))
            for rid in (l0["id"], early["id"], j["id"]):
                self.assertNotIn(rid, d.acceptances("s1"))
            self.assertIn(("ACCEPT", r0[2]), accept_kinds(f.workflow()),
                          "an earlier tenure's acceptance on the exact returned triple answers no ACCEPT (SD-252)")

    def test_t24_two_exits_reading_is_not_the_oracle(self):
        """The rejected literal reading ('only reapplication or rollback') would keep F after the native acceptance;
        the decided oracle is T in the same tenure, with no new integration and no rollback record."""
        with fixture() as f:
            r0, j, n, k, other = self.fenced_changed(f)
            integrations = dict(f.state().h.integrations)
            a = f.acceptance("s1")
            d = f.workflow().d
            self.assertEqual(d.valid("s1"), T)
            self.assertEqual(dict(d.s.h.integrations), integrations, "no reapplication")
            self.assertFalse(d.s.of_kind("MODE_TRANSITION") and any(
                d.s.record(r)["fields"].get("baseline") for r in d.s.of_kind("MODE_TRANSITION")), "no rollback")
            a  # noqa: B018


class FenceDecisions(TestCase):
    """T17's NOT_SETTLED and late-publication legs on a changed-subject cutover carrier (catalogue §22.2/§22.3, §31.4,
    L6 I10/R78/R80/R81, L7e's FenceRoutes): the fence routes are L7e's owners, unchanged; these compose them with a
    native cutover effect and add the mode/tenure observations SD-252 needs (native governance stays)."""

    def test_t17_not_settled_exact_replay_stays_refused_then_a_fresh_decision_answers(self):
        """A human decision before n is settled is refused NOT_SETTLED by the entry that fences and settles n; the
        exact refused request replayed adds nothing and stays refused; a fresh later request answers (re-dispatch);
        none of these changes s1's NATIVE mode or tenure n, and s1 stays F (SD-252: ordinary validity)."""
        with fixture() as f:
            changed_cutover(f)
            first, n, b, c = f.integrated(paused=True)
            other = f.incarnation()
            attention = f.fence_attention(n)
            with self.assertRaises(PublicationWaiting):
                other.admit(f.decision_request(attention, "ACCEPT"))
            f.now += WAIT
            early = f.decision_request(attention, "ACCEPT")
            refused = other.admit(early)
            (k,) = f.fences()
            self.assertEqual(dict(refused.refused), {early["records"][0]["id"]: ("NOT_SETTLED",)}, refused)
            self.assertEqual(f.bodies()[k + 1]["obs"], f.assert_fence(k, n, b), "the refusing entry settles n")
            self.assertEqual(f.route(), "human-decision:fence")
            entries = len(f.entries())
            again = other.admit(early)
            self.assertEqual((again.decision, again.admitted), (refused.decision, ()), again)
            self.assertEqual(len(f.entries()), entries, "an exact replay returns its recorded decision, no new entry")
            self.assertEqual(f.route(), "human-decision:fence", "the replay answers nothing")
            fresh = other.admit(f.decision_request(attention, "ACCEPT"))
            self.assertEqual((fresh.refused, len(fresh.admitted)), ((), 1), fresh)
            self.assertEqual(f.route(), "re-dispatch")
            d = f.workflow().d
            self.assertEqual((d.s.mode_spec("s1"), d.s.tenure("s1"), d.valid("s1")), (NATIVE, n, F))

    def test_t17_late_publication_after_the_fence_keeps_native_governance(self):
        """C_n lands after the fence was admitted: the next entry observes it; n stays OVERTAKEN (the fence's obs
        reconciled it first) and LATE_PUBLICATION's CRITICAL attention replaces the fence attention (one event, one
        decision); s1 keeps NATIVE mode and tenure n (no implicit rollback, no second tenure)."""
        from ssds.derivation.reports import Reports
        with fixture() as f:
            changed_cutover(f)
            first, other, n, b, c, k, fence = f.fenced(paused_fence=True)
            self.assertTrue(first.publisher.compare_and_swap(n, b, c), "n's paused publisher resumes: C_n lands")
            third = f.incarnation()
            third.admit(f.human_request())
            body = f.bodies()[k + 1]
            self.assertEqual((body["entry_kind"], body["obs"]), ("ABSORPTION", c))
            self.assertEqual(f.classes()[n], OVERTAKEN)
            w = f.workflow()
            late = Reports(w).late_attention(n)
            ids = {o.id for o in w.obligations}
            self.assertIn(late.id, ids)
            self.assertEqual(late.params, {"materiality": "CRITICAL"})
            self.assertNotIn(f.fence_attention(n), ids)
            s = w.s
            self.assertEqual((s.mode_spec("s1"), s.tenure("s1")), (NATIVE, n))
            self.assertIn(f.task.envelope["task_id"], s.integrated)


class Overtaken(TestCase):
    """T10; §22.1/§22.2, R5: an unfenced foreign observation absorbs the effect; no implicit rollback."""

    def test_t10_foreign_observation_overtakes_or_publishes(self):
        for contains in (False, True):
            with self.subTest(contains=contains), fixture() as f:
                r0 = f.state().subject_triple("s1")
                changed_cutover(f)
                f.review()
                b = f.head()
                pub = f.publisher()
                admission = f.composed(pub)
                pushed = []

                def push():
                    pushed.append(f.foreign_on(f.cand if contains else b))
                    f.set_ref(pushed[-1])

                pub.before_swap = push
                got = f.submit(admission)
                self.assertEqual(got.decision, "ACCEPT")
                n = got.position
                admission.admit(f.human_request())
                body = f.bodies()[n + 1]
                self.assertEqual((body["entry_kind"], body["obs"]), ("ABSORPTION", pushed[-1]))
                s = f.state()
                self.assertEqual(f.classes()[n], PUBLISHED if contains else OVERTAKEN)
                self.assertEqual((s.mode_spec("s1"), s.tenure("s1")), (NATIVE, n), "absorbed, never a rollback")
                d = f.workflow().d
                if contains:
                    self.assertNotEqual(s.subject_triple("s1"), r0)
                    self.assertEqual(d.valid("s1"), T, "the equivalent reachable publication keeps j")
                else:
                    self.assertEqual(s.subject_triple("s1"), r0)
                    self.assertEqual(d.valid("s1"), F, "immediate missing-acceptance F on returned bytes")


    def test_t10_missing_ancestry_classifies_unknown_and_never_rolls_back(self):
        """T10 missing-evidence control; catalogue §22.1/§22.2, publication.py: classification reads "cannot say" as
        UNKNOWN. On the same signed history whose foreign push the composition's graph classifies OVERTAKEN, a reader
        whose ancestry cannot answer, and one with no ancestry reader, classify n UNKNOWN; neither changes the
        admitted mode or tenure (no implicit rollback from missing evidence)."""
        from ssds.derivation import State
        from ssds.derivation.history import History
        from ssds.derivation.publication import UNKNOWN, Publication
        from ssds.ledger.read import read_chain
        with fixture() as f:
            changed_cutover(f)
            f.review()
            b = f.head()
            pub = f.publisher()
            admission = f.composed(pub)
            pub.before_swap = lambda: f.set_ref(f.foreign_on(b))
            got = f.submit(admission)
            self.assertEqual(got.decision, "ACCEPT")
            n = got.position
            admission.admit(f.human_request())
            self.assertEqual(f.classes()[n], OVERTAKEN, "the composition's own graph decides")
            chain = read_chain(f.ledger, "demo")
            for ancestry in (lambda a, b: None, None):
                with self.subTest(ancestry="cannot say" if ancestry else "absent"):
                    h = History(chain, f.trees, ancestry=ancestry, parents=f.admission.parents)
                    self.assertEqual(Publication(h).classes[n], UNKNOWN)
                    s = State(h)
                    self.assertEqual((s.mode_spec("s1"), s.tenure("s1")), (NATIVE, n))


class Unchanged(TestCase):
    """T12; SD-252: a fence that returns only an independent subject v leaves the unchanged cut-over s valid."""

    def test_t12_unchanged_subject_stays_valid_and_v_gets_its_duties(self):
        with fixture(WithV) as f:
            f.proposal()
            f.prepare(files={"other.txt": "changed v\n"})
            f.record_cutover()
            j = f.acceptance("s1", frame=f.frame())
            f.acceptance("s3", frame=f.frame())
            v0 = f.state().subject_triple("s3")
            first, other, n, b, c, k, fence = f.fenced()
            d = f.workflow().d
            self.assertEqual((d.s.mode_spec("s1"), d.s.tenure("s1")), (NATIVE, n))
            self.assertTrue(d.binds_tenure(j["id"], "s1", n))
            self.assertEqual((d.acceptances("s1"), d.valid("s1")), ([j["id"]], T),
                             "SD-252: publication class is not an invalidity predicate")
            self.assertNotIn(("ACCEPT", d.s.subject_triple("s1")[2]), accept_kinds(f.workflow()), "no extra duty")
            self.assertEqual(d.s.subject_triple("s3"), v0, "v's output was lost")
            self.assertEqual(d.valid("s3"), F)
            self.assertIn(("ACCEPT", v0[2]), accept_kinds(f.workflow(), "s3"), "v's ordinary duty")

    def test_t12_breaking_one_ordinary_term_gives_f_through_its_owner(self):
        """Control: a REVOKED status on s's triple (§5.3) gives F through the status term, not the fence."""
        from .test_gate_lift_gr29_freeze import establish
        with fixture(WithV) as f:
            f.proposal()
            f.prepare(files={"other.txt": "changed v\n"})
            f.record_cutover()
            f.acceptance("s1", frame=f.frame())
            f.acceptance("s3", frame=f.frame())
            f.fenced()
            self.assertEqual(f.workflow().d.valid("s1"), T)
            establish(f, "REVOKED")
            self.assertEqual(f.workflow().d.valid("s1"), F)


class WithV(Recut):
    """Recut plus a native genesis subject s3 (other.txt), the independent v of T12."""

    INITIAL = Recut.INITIAL + '''
    [[unit]]
    id = "s3"
    kind = "D3"
    scope = [{ file = "other.txt" }]
'''
    EXTRA_FILES = {**Recut.EXTRA_FILES, "other.txt": "v\n"}
    MODES = {**Recut.MODES, "s3": NATIVE}
    AUTHOR_SCOPE = '["ssds.manifest","s1","s3","design","p"]'

    def setUp(self):
        from .test_gate_lift_l8i_integration import author_block
        self.BLOCK = author_block("work", scope=self.AUTHOR_SCOPE)
        super().setUp()


class NativeD2(TestCase):
    """T9/T24 D1/D2: the fence-entry run, its revising review and the third exit; gate legs blocking."""

    def fenced(self, f):
        f.assessed_carrier("item", {"pkg/a.py": "a = 2\n"})
        f.cutover(f.cutover_record())
        frame = f.frame()
        from ._fixtures import record as make
        eq = make("EQUIVALENCE", target={"unit": "s1", "from": frame.head_view.rev("s1"), "to": frame.view.rev("s1"),
                                         "class": "MIGRATION"}, actor=f.human(), outcome="EQUIVALENT",
                  frame={"transformation": f.x})
        from ._scenario import attested, on_record
        got = f.by_human(*attested(eq))
        self.assertIn(eq["id"], got.admitted, got)
        # A changed revision: the carrier's own result assesses r1 in e's run, so no separate revising review is
        # owed (§10.2); the acceptance stands on that assessment (as 7b-iii's gated exit carrier).
        kinds = {o.kind for o in f.frame_workflow().obligations if f.frame_workflow().subject_of(o) == "s1"}
        self.assertNotIn("REVIEW_REVISION", kinds)
        j = f.acceptance("s1", frame=f.frame(), basis=[on_record(f.result["id"], mode="standing")])
        return j, f.fenced()

    def test_t9_t24_d1_d2_fence_entry_run_and_revising_review(self):
        for domain in ("D1", "D2"):
            with self.subTest(domain=domain), native_fixture(domain) as f:
                r0 = f.state().subject_triple("s1")
                j, (first, other, n, b, c, k, fence) = self.fenced(f)
                s = f.state()
                self.assertEqual((s.mode_spec("s1"), s.tenure("s1"), s.subject_triple("s1")), (NATIVE, n, r0))
                run = s.runs.rid("s1")
                self.assertNotEqual(run, ("s1", "enactment:" + f.task.envelope["task_id"]),
                                    "the returned revision gets the fence-entry run, not the cutover's")
                kinds = {o.kind for o in f.w().obligations if f.w().subject_of(o) == "s1"}
                self.assertTrue({"ACCEPT", "REVIEW_REVISION"} <= kinds, kinds)
                self.assertEqual(f.workflow().d.valid("s1"), F)


class GateBound(TestCase):
    """D1/D2 gate legs of T9/T24, with the A18 requested-reading third exit. The companion keeps the unactivated ``/4`` boundary: under a policy that
    gates the domain, the first cutover's own gate is refused, so no fence of a D1/D2 cutover is reachable there."""

    def test_gate_companion_pins_the_earliest_boundary(self):
        from .test_phase_g_7bi_consumers import admit_gate, assessed, gate_record
        for domain in ("D1", "D2"):
            with self.subTest(domain=domain), native_fixture(domain, gated=True) as f:
                _, r, _ = assessed(f)
                gate = gate_record(f, r)
                admission = f.composed()
                prior = (f.state().tenure("s1"), f.ref())
                got = admit_gate(f, gate)
                self.assertEqual((got.decision, got.reasons), ("REJECT", ()))
                self.assertEqual(dict(got.refused)[gate["id"]], ("SCHEMA_UNSUPPORTED",))
                self.assertNotIn(gate["id"], f.state().records)
                self.assertIn("gates", f.due().unmet)
                refused = admission.admit(f.integrating_request())
                self.assertEqual(refused.decision, "REJECT")
                self.assertEqual((f.state().mode_spec("s1"), f.state().tenure("s1"), f.ref()), (LEGACY, *prior))

    @contextmanager
    def fenced_gated(self, domain, *, incarnation_after_wait=False):
        """A changed D1/D2 cutover passes its own U gate, is fenced, and the returned r0 has its covering review."""
        from ._gate_decisions import gated_recut
        with fixture(gated_recut(domain)) as f:
            r0 = f.state().subject_triple("s1")
            f.changed_cutover("item", {"pkg/a.py": "a = 2\n"})
            _, lost, j = f.gate_then_accept()
            if incarnation_after_wait:
                first, n, b, c = f.integrated(paused=True)
                f.now += WAIT
                other = f.incarnation()
                # The takeover interval starts at this incarnation's first
                # observation, even when it was created after the old wait.
                with self.assertRaises(PublicationWaiting):
                    other.admit(f.human_request())
                f.now += WAIT
                other.admit(f.human_request())
                k, = f.fences()
                fence = f.assert_fence(k, n, b)
            else:
                first, other, n, b, c, k, fence = f.fenced()
            f.gate_frame = False
            d = f.workflow().d
            self.assertEqual((d.s.subject_triple("s1"), d.s.mode_spec("s1"), d.s.tenure("s1")), (r0, NATIVE, n))
            self.assertEqual((d.valid("s1"), f.gate()), (F, (F, "OPEN")))
            self.assertEqual((d.acceptances("s1"), d.eligible_gate_decisions("s1", "ordinary")), ([], []))
            self.assertIn("REVIEW_REVISION", {o.kind for o in f.w().obligations if f.w().subject_of(o) == "s1"})
            f.n, f.revising = n, f.covering_review()
            yield f

    def test_t9_t24_third_exit_gate_fails_closed_sc_7b0s2_w1(self):
        """A18 preserves this pre-q contrast: the unknown-author restore's review supplies no witness;
        without a deliberate reading request U is refused and Q supports only provisionally."""
        from ssds.derivation import missing_record_source
        for domain in ("D1", "D2"):
            with self.subTest(domain=domain), self.fenced_gated(domain) as f:
                self.assertEqual(f.codes(f.decide()), ("OBLIGATION_GATE_COVERAGE",))
                rows = missing_record_source(f.w(), f.gate_target()["subject"])["witnesses"]
                self.assertEqual(next(w["reasons"] for w in rows if w["result"] == f.revising["id"]),
                                 ["NONINDEPENDENT_SUBJECT"])
                f.admitted(f.decide(qualifying=[f.revising["id"]]))
                f.acceptance("s1", basis=[on_record(f.revising["id"], mode="standing")])
                d = f.workflow().d
                self.assertEqual((f.gate(), d.valid("s1"), d.s.tenure("s1")), ((P, "OPEN"), P, f.n))

    def positive(self, domain):
        from ._a18_fixture import Investigation
        from ._gate_consumers import acceptance_task, checkpoint, replay, followup_task
        with self.fenced_gated(domain) as f:
            q = Investigation.request_reading(f)
            Investigation.reading(f, q)
            gate = f.admitted(f.decide())
            acceptance_task(f, 's1', agent_kind=None)
            saved = checkpoint(f)
            accepted = f.acceptance("s1", basis=[on_record(f.revising["id"], mode="standing")])
            d = f.workflow().d
            self.assertEqual((d.valid("s1"), d.s.tenure("s1"), f.gate()), (T, f.n, (T, "DISCHARGED")))
            self.assertEqual((d.acceptances("s1"), d.eligible_gate_decisions("s1", "ordinary")),
                             ([accepted["id"]], [gate["id"]]))
            acceptance_task(f, 's1', expected=False)
            self.assertEqual(f.classes()[f.n], OVERTAKEN)
            self.assertEqual(f.state().integrated[f.task.envelope['task_id']], f.n)
            # The human fence decision requests reapplication, without doing it.
            other = f.incarnation()
            got = other.admit(f.decision_request(f.fence_attention(f.n), 'ACCEPT'))
            self.assertEqual(got.refused, (), got)
            self.assertEqual(f.route(), 're-dispatch')
            followup_task(f, 'AUTHOR')
            self.assertEqual((f.workflow().d.valid('s1'), f.state().tenure('s1')), (T, f.n))
            replay(f, ('s1',), (accepted['id'],), saved)

    def test_t9_t24_d1_third_exit_through_its_gate_blocking(self):
        self.positive("D1")

    def test_t9_t24_d2_third_exit_through_its_gate_blocking(self):
        self.positive("D2")


WAIT, PublicationWaiting  # noqa: B018


class EqualTree(TestCase):
    """T11; Manual §7.6/§19.1/§22.2, 7b-i-R9: an unchanged-tree re-cutover still enacts tenure and binding at its
    integrating admission, but with an equal commit it has no publication effect: a paused publisher leaves nothing
    pending, no takeover wait and no fence (no manufactured fencing opportunity); readback never retracts mode."""

    def test_t11_equal_commit_re_cutover_has_no_effect_to_fence(self):
        with fixture() as f:
            f.first()
            f.rollback()
            f.carrier("again")
            f.record_cutover()
            j = f.acceptance("s1", frame=f.frame())
            first, n, b, c = f.integrated(paused=True)
            self.assertEqual(c, b, "an equal commit: the admitted commit is the held head")
            s = f.state()
            self.assertEqual((s.mode_spec("s1"), s.tenure("s1")), (NATIVE, n), "enacted at the integrating admission")
            other = f.incarnation()
            other.admit(f.human_request())
            f.now += WAIT
            other.admit(f.human_request())
            self.assertEqual(f.fences(), [], "nothing to fence")
            d = f.workflow().d
            self.assertEqual((d.s.mode_spec("s1"), d.s.tenure("s1")), (NATIVE, n), "readback never retracts mode")
            self.assertTrue(d.binds_tenure(j["id"], "s1", n))
            self.assertEqual(d.valid("s1"), T)


class UnitFence(TestCase):
    """T13; Manual §1.6/§18.2/§18.5/§19.1/§22.2, R6: a fenced unit cutover keeps its admitted effective membership;
    the old manifest on the restored tree is a mismatch, not a unit rollback; no demoted row or old import revives."""

    def test_t13_fenced_unit_entry_keeps_effective_membership(self):
        from ._unit_rollback_fixture import Units
        with fixture(Units) as f:
            f.s2_native()
            source = f.state().mode_spec(f.p_home)
            f.proposal(subject=f.p_home)
            f.move("item", "s2")
            f.cutover(f.unit_cutover_record(source))
            f.acceptance("s2", frame=f.frame())
            f.release("p")
            first, other, n, b, c, k, fence = f.fenced()
            s = f.state()
            self.assertEqual(f.classes()[n], OVERTAKEN)
            self.assertEqual(s.view.structure.subj("u"), "s2", "admitted structure still routes u to s2")
            self.assertEqual((s.mode_spec("s2"), s.mode_spec("s1")), (NATIVE, LEGACY), "modes as admitted")
            self.assertEqual(s.tenure("s2"), n)
            from ._fixtures import git
            on_tree = git(f.product, "show", f"{fence}:.ssds/manifest.toml")
            self.assertIn('part_of = "s1"', on_tree, "the fence restored the old manifest naming s1")
            d = f.workflow().d
            self.assertFalse(d.ok("s2"), "the governance-affecting mismatch fails ok at its owner")
            self.assertEqual(d.valid("s2"), F)
