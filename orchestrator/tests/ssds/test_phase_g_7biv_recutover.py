"""7b-iv slice 1, T1-T6 and T8: rollback then re-cutover of a whole subject.

Oracles: Manual §1.6 (a tenure is a run of one governance signature; acceptance belongs to a tenure), §7.6 (bind(j)
is the tenure the integration of j's own enactment starts; never an earlier-bound or foreign witness), §10.2/§13
(D1/D2 revising review in the enactment's run), §19.3-§19.7; catalogue §7.4/§7.6/§19.5; SD-228/SD-230/SD-232;
SD-250 (continuous NATIVE stay); SD-254 (an own acceptance used in a native frame of an earlier tenure is excluded from
a later cutover of the same carrier, even unbound); 7b-iv-R1-R3/R8. Every trajectory is signed and admitted through
the real owners; nothing is seeded. Expected values come from those owners, never from the code's own output.
"""
from unittest import TestCase

from ssds.admission.checks import on_merits
from ssds.derivation import F, Support, T
from ssds.derivation.support import native_continuation
from ssds.dispatcher.requests import integration_request
from ._recutover_fixture import LEGACY, NATIVE, Recut, fixture, frame_workflow, native_fixture
from ._rollback_fixture import BASELINE, OTHER, Nested


def ready_in_frame(f):
    from ssds.dispatcher.schedule import ready
    from ssds.ledger.read import read_chain
    chain = read_chain(f.ledger, "demo")
    held = f.admission.qualification(chain)
    return ready(chain, f.trees, held, f.graph, f.admission.parents, frame=f.x)


def acc(f, subject="s1"):
    return f.derive().acceptances(subject)


class RoundTrip(TestCase):
    """T1; R1, Manual §1.6/§7.6/§19.7: three distinct tenure events, each acceptance bound to its own."""

    def test_t1_rollback_then_second_cutover_has_three_tenures_and_two_binds(self):
        """Same requester, equal revision and scope, no intervening signature change: k1 != kb != k2; bind(j1)=k1 and
        never k2; bind(j2)=k2; neither l0 nor j1 counts after kb; a fresh import counts in kb's tenure only; the later
        rollback reads c2's ``from``."""
        from ssds.derivation.rollback import native_stay
        with fixture() as f:
            l0 = f.acceptance("s1", legacy=True)
            e1, k1 = f.first()
            s = f.state()
            self.assertEqual((s.mode_spec("s1"), s.tenure("s1"), acc(f)), (NATIVE, k1, [e1.witness["id"]]))
            kb = f.rollback()
            d = f.derive()
            self.assertEqual((d.s.mode_spec("s1"), d.s.tenure("s1")), (LEGACY, kb))
            self.assertEqual(d.acceptances("s1"), [], "§19.7: neither l0 nor j1 governs the resumed process")
            l1 = f.fresh_import(l0, "2026-11-01T00:00:00Z")
            self.assertEqual(acc(f), [l1["id"]], "a fresh import citing the same evidence, never l0")
            e2 = f.carrier("again")
            c2 = f.record_cutover()
            j2 = f.acceptance("s1", frame=f.frame())
            f.review()
            self.assertNotEqual((e2.enactment, e2.x), (e1.enactment, e1.x), "a new task: a new enactment (R1)")
            k2 = f.publish_change()
            d = f.derive()
            self.assertEqual((d.s.mode_spec("s1"), d.s.tenure("s1")), (NATIVE, k2))
            self.assertEqual(len({k1, kb, k2}), 3)
            self.assertLess(k1, kb)
            self.assertLess(kb, k2)
            self.assertTrue(d.binds_tenure(e1.witness["id"], "s1", k1), "bind(j1) = k1 stays a ledger fact")
            self.assertFalse(d.binds_tenure(e1.witness["id"], "s1", k2), "bind(j1) is never k2")
            self.assertTrue(d.binds_tenure(j2["id"], "s1", k2))
            self.assertEqual(d.acceptances("s1"), [j2["id"]], "l0, l1 and j1 are all outside k2's tenure")
            self.assertEqual(d.s.integrated, {e1.enactment: k1, e2.enactment: k2})
            stay = native_stay(d.s, "s1")
            self.assertEqual((stay.start, stay.source), (k2, LEGACY), "the stay starts at c2's integration")
            f.refused("ENACTMENT_ROLLBACK", f.rollback_record(to=OTHER, baseline={**BASELINE, "protocol": "other"}))
            from ssds.ledger.read import with_id
            again = f.rollback_record()
            again = with_id({**{key: v for key, v in again.items() if key != "id"}, "recorded_at": "2026-11-06T00:00:00Z"})
            k3 = f.rollback(again)  # a distinct record: the first rollback's identical record is already admitted
            self.assertEqual((f.state().mode_spec("s1"), f.state().tenure("s1")), (LEGACY, k3), "reads c2's from")
            c2  # noqa: B018

    def test_t1_scope_change_inside_the_first_stay_keeps_eligibility(self):
        """T1 new positive; SD-250: s2's first stay has an incoming unit cutover (a new tenure, not a new stay); the
        rollback is admitted and s2 is cut over again by a new carrier; the earlier tenures' witnesses stay bound to
        them only."""
        from ._rollback_fixture import Three

        class Again(Three):
            FOLLOWUPS = ("concurrent", "cut", "again")

        with fixture(Again) as f:
            k1, w1 = f.s2_native()
            k_in, w2 = f.unit_in()
            self.assertNotEqual(f.state().tenure("s2"), k1, "the scope change started a new tenure")
            kb = f.rollback(f.rollback_record(subject="s2"))
            self.assertEqual((f.state().mode_spec("s2"), f.state().tenure("s2")), (LEGACY, kb))
            f.prepare_candidate("again", {"theory.md": "t\n"})
            f.cutover(f.cutover_record(subject="s2"))
            f.proposal(subject="s2")  # s2's triple changed with the unit entry: condition 1 needs a standing status
            j = f.acceptance("s2", frame=f.frame())
            f.review()
            k2 = f.publish_change()
            d = f.derive()
            self.assertEqual((d.s.mode_spec("s2"), d.s.tenure("s2")), (NATIVE, k2))
            self.assertEqual(d.acceptances("s2"), [j["id"]])
            self.assertTrue(d.binds_tenure(w1["id"], "s2", k1))
            self.assertFalse(d.binds_tenure(w1["id"], "s2", k2))
            self.assertFalse(d.binds_tenure(w2["id"], "s2", k2))

    def test_t1_t8_d1_d2_runs_differ_and_the_early_result_keeps_its_run(self):
        """T1/T8; Manual §10.2/§13, 7a-R6/7b-i-R5: each native D1/D2 tenure has its enactment's run
        (s, 'enactment:'+e); the second carrier's early result (before c2) is not renamed into e2's run; the fresh
        revising review after c2 is; D1/D2 acceptance binds k2 through the real dispatched review."""
        for domain in ("D1", "D2"):
            with self.subTest(domain=domain), native_fixture(domain) as f:
                _, r1, j1 = f.assessed_cutover("item")
                e1 = f.task.envelope["task_id"]
                k1 = f.publish_change()
                run1 = f.derive().s.runs.rid("s1")
                self.assertEqual(run1, ("s1", "enactment:" + e1))
                f.rollback()
                early, r2, j2 = f.assessed_cutover("again")
                e2 = f.task.envelope["task_id"]
                self.assertNotEqual(e1, e2)
                k2 = f.publish_change()
                d = f.derive()
                run2 = d.s.runs.rid("s1")
                self.assertEqual(run2, ("s1", "enactment:" + e2))
                self.assertNotEqual(run1, run2, "equal requester, item, scope, revision and protocol tokens")
                self.assertNotEqual(d.s.runs.named(early["id"], "s1"), run2, "no retroactive renaming (R3)")
                self.assertEqual(d.s.runs.named(r2["id"], "s1"), run2)
                self.assertEqual(d.s.runs.named(r1["id"], "s1"), run1)
                self.assertTrue(d.binds_tenure(j2["id"], "s1", k2))
                self.assertFalse(d.binds_tenure(j1["id"], "s1", k2))
                self.assertEqual(d.acceptances("s1"), [j2["id"]])

    def test_t8_d3_second_cutover_has_no_revising_review_duty(self):
        """T8 D3/D4 control; Manual §10.2: no D1/D2 revising-review obligation arises for a D3 re-cutover."""
        with fixture() as f:
            f.first()
            f.rollback()
            f.carrier("again")
            f.record_cutover()
            kinds = {o.kind for o in frame_workflow(f).obligations}
            self.assertNotIn("REVIEW_REVISION", kinds)
            f.acceptance("s1", frame=f.frame())
            f.review()
            f.publish_change()


class Identity(TestCase):
    """T2; R2, catalogue §7.6/§19.5, SD-26: one enactment, one integration; no resurrected carrier or record."""

    def test_t2_fresh_old_enactment_request_exact_replay_and_re_signed_record(self):
        with fixture() as f:
            f.proposal()
            f.prepare()
            f.record_cutover()
            f.acceptance("s1", frame=f.frame())
            f.review()
            e1 = f.leg(None, None)
            cand1 = f.cand
            original = f.integrating_request()
            got = f.composed().admit(original)
            self.assertEqual((got.decision, got.reasons), ("ACCEPT", ()), got)
            k1 = got.position
            from ._fixtures import git
            git(f.product, "checkout", "-q", "--detach", f.ref())
            kb = f.rollback()
            entries = len(f.entries())
            again = f.composed().admit(original)
            self.assertEqual((again.decision, again.position), ("ACCEPT", k1), "exact replay: its recorded decision")
            self.assertEqual(len(f.entries()), entries, "no new entry, integration or publication")
            fresh = f.composed().admit(integration_request(e1.task, cand1, len(f.entries()) - 1, f.head()))
            self.assertEqual(fresh.decision, "REJECT")
            self.assertIn("OBLIGATION_REENACTED", fresh.reasons, fresh)
            self.assertTrue(on_merits({"OBLIGATION_REENACTED"}), "OBLIGATION_REENACTED stays a merit code")
            s = f.state()
            self.assertEqual((s.mode_spec("s1"), s.tenure("s1"), s.integrated), (LEGACY, kb, {e1.enactment: k1}))
            f.assert_refused("ENACTMENT_FRAME", f.cutover_record(declaration={"transformation": e1.x}))


    def test_t2_task_relabel_on_the_same_transformation_is_no_new_enactment(self):
        """T2 relabel control; catalogue §7.1/§7.6/§19.5, R2: id(X) names its base and candidate only, and X's enactment
        is the task whose result first submitted it (State.enactment). After the rollback a new task of the same item
        obligation re-submitting X1's exact base and candidate is refused per record OBLIGATION_DISCHARGED (its
        obligation is discharged by X1's integration) with nothing admitted; X1's enactment stays e1, integrated once;
        an integrating request bound to the relabelling task is refused (OBLIGATION_REENACTED among its codes, the
        merit code of a fresh integration of an integrated enactment); mode and tenure stay kb's."""
        from ssds.ledger.read import with_id
        from ._fixtures import git, record
        with fixture() as f:
            f.proposal()
            f.prepare()
            f.record_cutover()
            f.acceptance("s1", frame=f.frame())
            f.review()
            e1, x1, cand1, res1 = f.leg(None, None), f.x, f.cand, f.result
            got = f.composed().admit(f.integrating_request())
            self.assertEqual((got.decision, got.reasons), ("ACCEPT", ()), got)
            k1 = got.position
            git(f.product, "checkout", "-q", "--detach", f.ref())
            kb = f.rollback()
            t2 = f.issue_for(f.o)
            self.assertNotEqual(t2.envelope["task_id"], e1.enactment)
            target = res1["target"]
            relabel = record("TASK_RESULT", target={"task": t2.envelope["task_id"], "candidate": cand1,
                                                    "base": target["base"], "transformation": x1},
                             outcome="COMPLETE", frame={"transformation": x1}, fields={"slots": dict(res1["fields"]["slots"])})
            relabel = f.bind(with_id({**relabel, "governs": res1.get("governs")}), t2)
            self.assertEqual(relabel["target"]["transformation"], x1, "the same transformation, a new task")
            got = f.admit(f.signed(t2, [relabel]))
            self.assertEqual((got.decision, got.admitted), ("REJECT", ()), got)
            self.assertEqual(dict(got.refused)[relabel["id"]], ("OBLIGATION_DISCHARGED",))
            s = f.state()
            self.assertNotIn(relabel["id"], s.records)
            self.assertEqual((s.enactment(x1), s.integrated), (e1.enactment, {e1.enactment: k1}))
            entries = len(f.entries())
            got = f.composed().admit(integration_request(t2, cand1, len(f.entries()) - 1, f.head()))
            self.assertEqual(got.decision, "REJECT")
            self.assertEqual(set(got.reasons),
                             {"OBLIGATION_DISCHARGED", "OBLIGATION_PREDICATE_UNMET", "OBLIGATION_REENACTED"}, got)
            s = f.state()
            self.assertEqual((s.mode_spec("s1"), s.tenure("s1"), s.integrated), (LEGACY, kb, {e1.enactment: k1}))
            self.assertLessEqual(len(f.entries()), entries + 1, "a refusal entry at most; no integration")
            self.assertIsNone(f.last().entry.get("admission", {}).get("integrates"))


class Loser(TestCase):
    """T3; R2, catalogue §7.4/§19.5, GL I1/R48/R98: the loser's first no-frame end latches across the rollback."""

    def test_t3_loser_stays_ended_after_the_mode_token_returns(self):
        with fixture() as f:
            f.proposal()
            f.prepare()
            f.record_cutover()
            f.acceptance("s1", frame=f.frame())
            f.review()
            winner = f.saved_carrier()
            f.prepare_candidate("concurrent", {"design.md": "# Design\n\nThe losing carrier.\n"})
            f.record_cutover()
            f.acceptance("s1", frame=f.frame())
            f.review()
            loser = f.saved_carrier()
            f.restore_carrier(winner)
            k1 = f.publish_change()
            f.restore_carrier(loser)
            self.assertEqual(f.frame().no_frame, "ill-formed", "no frame at the first cutover (§7.4)")
            kb = f.rollback()
            item = f.w().items.of(f.o.id)
            end = item.candidate_end
            self.assertIsNotNone(end)
            self.assertEqual((end[0], end[1]), ("3a no frame (ill-formed)", k1), "latched at its first position")
            self.assertIsNone(item.pending)
            got = f.integrate()
            self.assertEqual(got.decision, "REJECT")
            self.assertIn("OBLIGATION_PREDICATE_UNMET", got.reasons, got)
            self.assertFalse(on_merits({"OBLIGATION_PREDICATE_UNMET"}), "non-merit: the candidate already ended")
            s = f.state()
            self.assertEqual((s.mode_spec("s1"), s.tenure("s1")), (LEGACY, kb), "no revival, no new tenure")


class Witness(TestCase):
    """T4; R2, Manual §1.6/§7.6, SD-254 (C-7b-iv-3 option 1) at the prospective-witness owner."""

    def jpre(self, f):
        """e2's own pending carrier and frame acceptance jpre recorded while s1 is NATIVE in k1, the carrier pending
        across the rollback kb, then its cutover record c2 after kb. Every step is an actual admitted event."""
        e1, k1 = f.first()
        e2 = f.carrier("again")
        jpre = f.acceptance("s1", frame=f.frame())
        s = f.state()
        self.assertEqual((s.mode_spec("s1"), s.tenure("s1")), (NATIVE, k1), "jpre is admitted in k1's native tenure")
        fs = f.frame_support()
        self.assertIn(jpre["id"], fs.acceptances("s1"), "jpre counts in e2's k1-era frame (no cutover there)")
        f.review()
        kb = f.rollback()
        item = f.w().items.of(f.o.id)
        self.assertIsNone(item.candidate_end, "e2 is actually pending across kb: no latched end")
        self.assertIsNotNone(item.pending)
        c2 = f.record_cutover()
        return e1, k1, e2, jpre, kb, c2

    def test_t4_jpre_is_excluded_from_k2_even_unbound(self):
        """SD-254: jpre is no condition-3 witness at k2; with jpre the sole witness and no earlier refusal, integration
        is ENACTMENT_CUTOVER (non-merit wait); jpre is neither deleted nor rebound; the frame's ACC excludes it, so the
        frame workflow still owes an ACCEPT; the Dispatcher waits on ``enactment``."""
        with fixture() as f:
            e1, k1, e2, jpre, kb, c2 = self.jpre(f)
            q = f.one()
            self.assertEqual(q.missing, (3,), q)
            self.assertIsNone(q.acceptance)
            self.assertNotIn(jpre["id"], f.frame_support().acceptances("s1"), "excluded before any selection")
            self.assertIn("ACCEPT", {o.kind for o in frame_workflow(f).obligations},
                          "the frame consumer agrees with condition 3: a new ACCEPT is owed (R2)")
            self.assertIn("ACCEPT", {t.kind for t in ready_in_frame(f)}, "and the Dispatcher can issue it")
            self.assertIn("enactment", f.due().unmet)
            ref, head = f.ref(), f.head()
            got = f.integrate()
            self.assertEqual((got.decision, got.reasons), ("REJECT", ("ENACTMENT_CUTOVER",)), got)
            self.assertFalse(on_merits(set(got.reasons)))
            s = f.state()
            self.assertEqual((s.mode_spec("s1"), s.tenure("s1"), f.ref(), f.head()), (LEGACY, kb, ref, head))
            self.assertIn(jpre["id"], s.records, "not deleted")
            d = f.derive()
            for tenure in (k1, kb):
                self.assertFalse(d.binds_tenure(jpre["id"], "s1", tenure), "never bound, never rebound")
            self.assertIsNotNone(f.w().items.of(f.o.id).pending, "the same carrier may still progress")

    def test_t4_jpost_after_the_rollback_binds_k2_while_jpre_is_present(self):
        """SD-254/R2: a new own acceptance jpost after kb in the actual prospective frame counts with every ordinary
        §7.6 term; the filter runs before witness selection, so jpost wins although jpre is older; the 7b-iii
        native-continuation exemption cannot admit jpre (a re-cutover starts a tenure)."""
        with fixture() as f:
            e1, k1, e2, jpre, kb, c2 = self.jpre(f)
            got = f.integrate()
            self.assertEqual(got.reasons, ("ENACTMENT_CUTOVER",))
            jpost = f.stamped_acceptance("s1", "2026-11-02T00:00:00Z")
            self.assertEqual(jpost["target"], jpre["target"], "the same triple; only the admission prefix differs")
            q = f.one()
            self.assertEqual((q.missing, q.acceptance), ((), jpost["id"]))
            self.assertFalse(native_continuation(f.frame(), "s1"), "a re-cutover is no native continuation")
            k2 = f.publish_change()
            d = f.derive()
            self.assertEqual((d.s.mode_spec("s1"), d.s.tenure("s1")), (NATIVE, k2))
            self.assertTrue(d.binds_tenure(jpost["id"], "s1", k2))
            self.assertFalse(d.binds_tenure(jpre["id"], "s1", k2), "the exemption admits no jpre")
            self.assertFalse(d.binds_tenure(e1.witness["id"], "s1", k2))
            self.assertEqual(d.acceptances("s1"), [jpost["id"]])
            self.assertIn(jpre["id"], d.s.records)

    def test_t4_jpost_admitted_after_kb_but_before_c2_counts(self):
        """SD-254/RN1: the exclusion is the actual native mode in an earlier tenure, not record age or order: an own
        acceptance admitted after kb (s1 LEGACY, kb's tenure) and before the cutover record counts at k2."""
        with fixture() as f:
            e1, k1 = f.first()
            f.carrier("again")
            jpre = f.acceptance("s1", frame=f.frame())
            f.review()
            kb = f.rollback()
            jpost = f.stamped_acceptance("s1", "2026-11-02T00:00:00Z")
            self.assertEqual(f.state().mode_spec("s1"), LEGACY)
            f.record_cutover()
            self.assertLess(f.state().position_of(jpost["id"]), f.last().position, "jpost precedes c2")
            q = f.one()
            self.assertEqual((q.missing, q.acceptance), ((), jpost["id"]))
            k2 = f.publish_change()
            d = f.derive()
            self.assertEqual(d.acceptances("s1"), [jpost["id"]])
            self.assertFalse(d.binds_tenure(jpre["id"], "s1", k2))
            kb  # noqa: B018

    def test_t4_old_bound_and_foreign_witnesses_never_count(self):
        """R2/§7.6: the earlier-bound j1 (e1's) and another pending carrier's frame acceptance on the same triple are
        foreign to e2: condition 3 waits; an identity citation is not ACC membership."""
        from ._scenario import on_record
        with fixture() as f:
            e1, k1 = f.first()
            f.rollback()
            f.carrier("concurrent")
            foreign = f.acceptance("s1", frame=f.frame())
            other = f.saved_carrier()
            f.carrier("again")
            f.record_cutover()
            f.review()
            cited = f.stamped_acceptance("s1", "2026-11-03T00:00:00Z", frame=False,
                                         basis=[on_record(e1.witness["id"], mode="identity")])
            q = f.one()
            self.assertEqual((q.missing, q.acceptance), ((3,), None))
            self.assertEqual(f.integrate().reasons, ("ENACTMENT_CUTOVER",))
            self.assertNotIn(cited["id"], acc(f), "an ADMITTED native acceptance of a LEGACY subject counts nothing")
            other  # noqa: B018
            foreign  # noqa: B018

    def test_t4_jpre_rule_is_specific_to_the_cutover_frame(self):
        """SD-254 scope: the exclusion applies only where this frame cuts the subject over; e2's frame before c2 (s1
        NATIVE, no cutover) keeps jpre's ordinary semantics; a foreign subject's frame use is untouched."""
        with fixture() as f:
            e1, k1 = f.first()
            f.carrier("again")
            jpre = f.acceptance("s1", frame=f.frame())
            fs = f.frame_support()
            self.assertFalse(fs.earlier_native_tenure(fs.s, jpre["id"], "s1"), "no cutover in this frame")
            self.assertIn(jpre["id"], fs.acceptances("s1"))
            f.review()
            f.rollback()
            f.record_cutover()
            fs = f.frame_support()
            self.assertTrue(fs.earlier_native_tenure(fs.s, jpre["id"], "s1"))


class AdverseAnswer(TestCase):
    """Repair B1; Manual §1.6 (acceptance belongs to a tenure; objections survive tenure changes), §5.10 (c) (an
    adverse ACCEPTANCE reaches the same triple in any frame or tenure), §5.10 (d,g)/§10.4 (REFUSED while it stands),
    §10.3 (an adverse answer closes the obligation, never dispatched again); SD-252's frame-consumer coherence is about
    passing answers only. Adopted from the Codex review's ``test_adverse_acceptance_across_tenure``."""

    def test_adverse_acceptance_across_tenure(self):
        """An authenticated human's ACCEPTANCE FAIL on k1's exact triple, subject rollback kb, a new pending carrier on
        the same bytes with its cutover record and review: in that re-cutover's prospective native frame the adverse
        judgment still acts and stands, so it stays an answer, ACCEPT is REFUSED and ANSWERED (not dispatched), and
        no passing witness exists for condition 3."""
        from ._fixtures import record
        with fixture() as f:
            _, k1 = f.first()
            triple = dict(zip(("subject", "scope_id", "rev"), f.state().subject_triple("s1")))
            adverse = record("ACCEPTANCE", target=triple, outcome="FAIL", actor=f.human())
            got = f.by_human(adverse)
            self.assertIn(adverse["id"], got.admitted, got)
            w1 = f.workflow()
            o1 = next(o for o in w1.obligations if o.kind == "ACCEPT" and o.target == triple)
            self.assertEqual(w1.discharge(o1), "REFUSED", "in k1's own tenure")
            kb = f.rollback()
            f.carrier("again")
            f.record_cutover()
            f.review()
            w = frame_workflow(f)
            self.assertTrue(w.s.prospective_tenure("s1"), "a prospective native frame")
            o = next(o for o in w.obligations if o.kind == "ACCEPT" and o.target == triple)
            self.assertTrue(w.s.acts(adverse["id"]))
            self.assertTrue(w.d.j.stands_adverse(adverse["id"]))
            self.assertFalse(w.d.counts_for_tenure(adverse["id"], "s1"), "no tenure would count it as an acceptance")
            self.assertEqual(w._answers(o), [adverse["id"]], "row 1: the eligible adverse answer is retained")
            self.assertEqual(w.answer(o), adverse["id"])
            self.assertEqual(w.discharge(o), "REFUSED", "row 2")
            self.assertEqual(w.readiness(o).state, "ANSWERED", "row 3: never dispatched again (§10.3)")
            self.assertNotIn(("ACCEPT", "s1"), {(t.kind, (t.target or {}).get("subject")) for t in ready_in_frame(f)
                                                if t.kind == "ACCEPT"}, "and the Dispatcher issues no ACCEPT for it")
            q = f.one()
            self.assertEqual(q.conditions, (True, True, False, True, True, True), "row 4: no passing witness")
            self.assertEqual((q.missing, q.acceptance), ((3,), None))
            self.assertEqual(f.integrate().reasons, ("ENACTMENT_CUTOVER",), "not a gate-dependent case")
            s = f.state()
            self.assertEqual((s.mode_spec("s1"), s.tenure("s1")), (LEGACY, kb))

    def test_passing_answers_keep_the_tenure_filter_beside_a_standing_adverse_one(self):
        """The repair keeps the passing exclusion: in the same frame, k1's own j1 (an earlier tenure) is no answer,
        while the adverse answer on the same triple is; an excluded passing answer never discharges around it."""
        from ._fixtures import record
        with fixture() as f:
            e1, _ = f.first()
            triple = dict(zip(("subject", "scope_id", "rev"), f.state().subject_triple("s1")))
            adverse = record("ACCEPTANCE", target=triple, outcome="FAIL", actor=f.human())
            self.assertIn(adverse["id"], f.by_human(adverse).admitted)
            f.rollback()
            f.carrier("again")
            f.record_cutover()
            f.review()
            w = frame_workflow(f)
            o = next(o for o in w.obligations if o.kind == "ACCEPT" and o.target == triple)
            self.assertEqual(e1.witness["target"], triple)
            self.assertTrue(w.s.acts(e1.witness["id"]))
            self.assertFalse(w.d.counts_for_tenure(e1.witness["id"], "s1"))
            self.assertNotIn(e1.witness["id"], w._answers(o), "the passing tenure filter stays")
            self.assertEqual(w._answers(o), [adverse["id"]])


class OpenOwnerQuestion(TestCase):
    """RQ-3 (7b-iv-R2 scope note; SD-254's predicate covers actual NATIVE mode only), decided by SD-266 (stakeholder
    record item 145; the class and method names predate it): today's behaviour is the accepted value. A carrier's own
    frame acceptance admitted while its subject was LEGACY, never counted for an intervening native tenure, may bind
    that carrier's later native tenure; SD-254 excludes only acceptances used in an earlier native tenure."""

    def test_rq3_pins_todays_legacy_era_own_frame_witness_binding_k2_not_accepted(self):
        """Pinning only (adopted from the Codex review's reachability probe): e2's own frame acceptance j0 is admitted
        while s1 is LEGACY (before k1), is in no ACC of its legacy frame or of the native k1 frame and binds no k1;
        e2 stays pending across k1 and kb; after its cutover record j0 is today's condition-3 witness and binds k2."""
        with fixture() as f:
            f.proposal()
            f.carrier("again")
            saved = f.saved_carrier()
            j0 = f.acceptance("s1", frame=f.frame())
            self.assertEqual(f.state().mode_spec("s1"), LEGACY)
            self.assertNotIn(j0["id"], f.frame_support().acceptances("s1"))
            f.review()
            f.prepare()
            f.record_cutover()
            f.acceptance("s1", frame=f.frame())
            f.review()
            k1 = f.publish_change()
            f.restore_carrier(saved)
            self.assertNotIn(j0["id"], f.frame_support().acceptances("s1"))
            kb = f.rollback()
            f.restore_carrier(saved)
            self.assertIsNotNone(f.w().items.of(f.o.id).pending)
            self.assertIsNone(f.w().items.of(f.o.id).candidate_end)
            f.record_cutover()
            self.assertEqual(f.one().acceptance, j0["id"], "RQ-3 decided: allowed (SD-266)")
            got = f.integrate()
            self.assertEqual((got.decision, got.reasons), ("ACCEPT", ()), "RQ-3 decided: allowed (SD-266)")
            d = f.derive()
            self.assertFalse(d.binds_tenure(j0["id"], "s1", k1))
            self.assertTrue(d.binds_tenure(j0["id"], "s1", d.s.tenure("s1")), "RQ-3 decided: allowed (SD-266)")
            self.assertLess(kb, d.s.tenure("s1"))


class Conditions(TestCase):
    """T5; SD-228/SD-232, 7b-i-R2-R4/R8: the six conditions are read again on the held prefix and final Y2."""

    def test_t5_changed_revision_needs_its_own_exact_equivalence(self):
        """Condition 2 at k2: no equivalence -> ENACTMENT_CUTOVER (non-merit, no effect); a reversed edge does not
        count; the exact current MIGRATION equivalence on Y2's endpoints integrates."""
        with fixture() as f:
            f.first()
            f.rollback()
            f.carrier("again", {"pkg/a.py": "a = 2\n"})
            f.record_cutover()
            f.acceptance("s1", frame=f.frame())
            f.review()
            self.assertEqual(f.one().missing, (2,))
            got = f.integrate()
            self.assertEqual((got.decision, set(got.reasons)), ("REJECT", {"ENACTMENT_CUTOVER"}))
            frame = f.frame()
            before, after = frame.head_view.rev("s1"), frame.view.rev("s1")
            f.equivalence(target={"unit": "s1", "from": after, "to": before, "class": "MIGRATION"})
            self.assertEqual(f.one().missing, (2,), "no reversed edge")
            f.equivalence()
            self.assertEqual(f.one().missing, ())
            k2 = f.publish_change()
            self.assertEqual((f.state().mode_spec("s1"), f.state().tenure("s1")), (NATIVE, k2))

    def test_t5_unrelated_content_change_keeps_the_unchanged_exemption(self):
        """SD-232/repaired 7b-i-R4: the re-cutover carrier changes only another unit; s1's revision is unchanged."""
        with fixture() as f:
            f.first()
            f.rollback()
            f.carrier("again", {"design.md": "# Design\n\nUnrelated.\n"})
            f.record_cutover()
            f.acceptance("s1", frame=f.frame())
            f.review()
            self.assertEqual(f.one().missing, ())
            f.publish_change()
            self.assertEqual(f.state().mode_spec("s1"), NATIVE)

    def test_t5_lower_held_reconstruction_after_c2(self):
        """Condition 1 reads the held standing status, not the status cached at k1: a later lower status waits."""
        with fixture() as f:
            f.first()
            f.rollback()
            f.carrier("again")
            f.record_cutover()
            f.acceptance("s1", frame=f.frame())
            f.review()
            self.assertEqual(f.one().missing, ())
            f.proposal("OPAQUE")
            self.assertEqual(f.one().missing, (1,))
            got = f.integrate()
            self.assertEqual(set(got.reasons), {"ENACTMENT_CUTOVER"})
            self.assertEqual(f.state().mode_spec("s1"), LEGACY)


class Releases(TestCase):
    """T6; Manual §19.4/§19.6, L8i/7b-i-R6: condition 4 is re-evaluated through the real release owner."""

    def test_t6_promoted_subject_round_trip_needs_a_fresh_release(self):
        """p was promoted from LEGACY s1 with release r1, which carried into p's first cutover. After p's rollback
        its renewed LEGACY tenure starts at kb (no integration): r1 no longer qualifies, so the re-cutover waits
        ENACTMENT_CUTOVER on condition 4 alone; a fresh direct release of p in its current tenure integrates."""
        class Promoted(Nested):
            FOLLOWUPS = ("concurrent", "cut", "demote", "restore", "again")

        with fixture(Promoted) as f:
            r1, promoted = f.promoted_cutover()
            f.review()
            self.assertEqual(f.query()[0].releases, (r1,) if isinstance(r1, str) else (r1["id"],))
            k1 = f.publish_change()
            self.assertEqual(f.state().mode_spec("p"), NATIVE)
            kb = f.rollback(f.rollback_record(subject="p"))
            self.assertEqual((f.state().mode_spec("p"), f.state().tenure("p")), (LEGACY, kb))
            f.prepare_candidate("again", {"pkg/a.py": "a = 1\n"})
            f.cutover(f.cutover_record(subject="p"))
            f.acceptance("p", frame=f.frame())
            f.review()
            q, = f.query()
            self.assertEqual((q.missing, q.releases), ((4,), ()), "no cached 'released once'")
            ref = f.ref()
            self.assertEqual(set(f.integrate().reasons), {"ENACTMENT_CUTOVER"})
            self.assertEqual((f.ref(), f.state().mode_spec("p")), (ref, LEGACY))
            fresh = f.release("p")
            q, = f.query()
            self.assertEqual(q.missing, ())
            self.assertEqual(q.releases, (fresh if isinstance(fresh, str) else fresh["id"],))
            k2 = f.publish_change()
            self.assertEqual((f.state().mode_spec("p"), f.state().tenure("p")), (NATIVE, k2))
            k1, promoted  # noqa: B018


class GateBound(TestCase):
    """T8's D1/D2 gate leg (7b-0 slice 2b). The companion keeps the unactivated ``/4`` refusal: there the second
    carrier's item declares the ordinary gate, so the first cutover integrates gate-free."""

    def gated_second(self, f):
        f.assessed_cutover("item")
        f.publish_change()
        kb = f.rollback()
        _, revising, accepted = f.assessed_cutover("again")
        return kb, revising, accepted

    def gate_record(self, f, revising):
        """A GATE_DECISION ACCEPT on the item gate of e2's carrier, in e2's frame, standing on e2's revising review.
        The item gate derives no policy GATE obligation (§10.4's item term), so no gate preview exists to store; the
        core names a stored placeholder object. The /4 producer's per-record refusal is what the companion pins."""
        from ._fixtures import record
        from ._scenario import on_record
        from .test_admission_requests import stored
        triple = dict(zip(("subject", "scope_id", "rev"), f.frame_workflow().s.subject_triple("s1")))
        target = {"gate": "ordinary", "subject": triple}
        f.gate_objects = stored({"placeholder": "no gate preview for an item gate"})
        digest, = f.gate_objects
        return record("GATE_DECISION", target={**target, "core": digest}, outcome="ACCEPT", actor=f.human(),
                      frame={"transformation": f.x}, basis=[on_record(revising["id"], mode="standing")],
                      fields={"adequacy": "ADEQUATE", "qualification": "UNQUALIFIED"})

    def test_t8_gate_companion_pins_todays_refusal(self):
        """Ordinary companion, before schema 2 is activated: the GATE_DECISION producer refuses SCHEMA_UNSUPPORTED per record, the request has no
        reasons, the item's ``gates`` stays unmet, integration is refused and nothing moves."""
        from .test_phase_g_7bi_consumers import admit_gate
        for domain in ("D1", "D2"):
            with self.subTest(domain=domain), _item_gated(domain) as f:
                kb, revising, _ = self.gated_second(f)
                gate = self.gate_record(f, revising)
                prior = (f.state().tenure("s1"), f.ref(), f.head())
                got = admit_gate(f, gate)
                self.assertEqual((got.decision, got.reasons), ("REJECT", ()))
                self.assertEqual(dict(got.refused)[gate["id"]], ("SCHEMA_UNSUPPORTED",))
                self.assertNotIn(gate["id"], got.admitted)
                self.assertNotIn(gate["id"], f.state().records)
                self.assertIn("gates", f.due().unmet)
                refused = f.composed().admit(f.integrating_request())
                self.assertEqual(refused.decision, "REJECT")
                self.assertIn("OBLIGATION_PREDICATE_UNMET", refused.reasons)
                self.assertEqual(f.state().mode_spec("s1"), LEGACY)
                self.assertEqual((f.state().tenure("s1"), f.ref()), prior[:2])

    def test_t8_d1_second_cutover_through_a_passing_gate_blocking(self):
        self.positive("D1")

    def test_t8_d2_second_cutover_through_a_passing_gate_blocking(self):
        self.positive("D2")

    def positive(self, domain):
        """Each cutover's U gate is decided in its own run on a qualified showing; e2's, then k2 with bind(j2) = k2.
        The first tenure's gate and review answer nothing in the second, though the bytes are the same. The first
        carrier writes those bytes: no agent can witness coverage of content whose author is unknown."""
        from ._gate_decisions import gated_recut
        from ._gate_consumers import acceptance_task, checkpoint, replay
        from ._scenario import on_record
        with fixture(gated_recut(domain)) as f:
            def cutover(item):
                if item == "item":
                    f.changed_cutover(item, {"pkg/a.py": "a = 2\n"})
                else:
                    f.assessed_carrier(item, {"pkg/a.py": "a = 2\n"})  # its result precedes c2, in the earlier run
                    f.cutover(f.cutover_record())
                self.assertEqual(f.gate(), (F, "OPEN"))
                revising = f.covering_review()
                gate = f.admitted(f.decide())
                self.assertEqual(f.gate(), (T, "DISCHARGED"))
                acceptance_task(f, 's1', frame=f.x)
                accepted = f.acceptance('s1', frame=f.frame(), basis=[on_record(revising['id'], mode='standing')])
                acceptance_task(f, 's1', frame=f.x, expected=False)
                f.review()
                return revising, gate, accepted, f.frame_workflow().s.runs.rid("s1")
            _, gate1, accepted1, run1 = cutover("item")
            k1 = f.publish_change()
            d = f.derive()
            self.assertEqual((d.valid("s1"), d.eligible_gate_decisions("s1", "ordinary")), (T, [gate1["id"]]))
            kb = f.rollback()
            revising2, gate2, accepted2, run2 = cutover("again")
            self.assertEqual(gate2["target"]["subject"], gate1["target"]["subject"], "the restored triple")
            self.assertNotEqual(run1, run2)
            d = f.frame_workflow().d
            self.assertEqual(d.eligible_gate_decisions("s1", "ordinary"), [gate2["id"]])
            self.assertEqual(f.frame_workflow().counting("s1"), [revising2["id"]])
            self.assertEqual((f.state().mode_spec("s1"), f.state().tenure("s1")), (LEGACY, kb))
            saved = checkpoint(f)
            k2 = f.publish_change()
            d = f.derive()
            self.assertEqual((d.s.mode_spec("s1"), d.s.tenure("s1"), d.valid("s1")), (NATIVE, k2, T))
            self.assertTrue(d.binds_tenure(accepted2["id"], "s1", k2))
            self.assertFalse(d.binds_tenure(accepted1["id"], "s1", k2))
            self.assertEqual(d.acceptances("s1"), [accepted2["id"]])
            self.assertLess(k1, k2)
            acceptance_task(f, 's1', expected=False)
            replay(f, ('s1',), (accepted1['id'], accepted2['id']), saved)


def _item_gated(domain):
    from ._recutover_fixture import NativeRecut
    from contextlib import contextmanager

    @contextmanager
    def made():
        class ItemGated(NativeRecut):
            DOMAIN = domain
            GATED = True

            def extra_policy(self):
                return NativeRecut.extra_policy(self).replace("gate_holders", "gate_holders")
        f = ItemGated("runTest")
        try:
            f.setUp()
            yield f
        finally:
            f.doCleanups()
    return made()


__all__ = ["Recut"]
