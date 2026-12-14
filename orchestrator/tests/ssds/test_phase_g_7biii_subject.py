"""7b-iii slice 1, T4-T8: immediate whole-subject rollback at its own lifecycle admission.

Oracles: Manual §1.6 (mode is a signature component; a change ends tenure), §19.1, §19.4 (every signature change is
frozen; catalogue §8.3 step 4(b) includes an overridden challenge), §19.7 (stop Admission, fresh LEGACY_ACCEPTANCE);
SD-228 and register revision-10 row 1 as read by SD-250 (continuous NATIVE stay); SD-251 (mixed-origin bar);
7b-iii-R3/R6/R7. Every trajectory is signed and admitted through the real owners.
"""
from unittest import TestCase

from ssds.derivation.state import triple_key
from ._rollback_fixture import BASELINE, OTHER, UNGOVERNED, Nested, Rollback, Three, fixture
from .test_gate_lift_gr29_freeze import establish
from .test_phase_g_7a_schema import LEGACY, NATIVE
from ._fixtures import record
from ._scenario import adjudication, attested


class Immediate(TestCase):
    def test_t4_rollback_acts_at_its_lifecycle_position_without_conditions(self):
        """T4; §19.1/§19.7/register row 1, R3: qualified lifecycle k changes mode and tenure at k only; no tree, ref,
        integrates or structure change; no conditions 1-6, carrier, quiescence, release or gate."""
        with fixture() as f:
            k_cut = f.native()
            before = f.state()
            head, ref, sigma = f.head(), f.ref(), dict(before.h.sigma(before.n))
            records = len(before.records)
            k = f.rollback()
            after = f.state()
            entry = f.entries()[k].entry
            self.assertEqual((entry["entry_kind"], entry["admission"], entry["lifecycle"]["frame"]),
                             ("LIFECYCLE", None, "ADMITTED"))
            self.assertEqual((after.mode_spec("s1"), after.tenure("s1")), (LEGACY, k), "§1.6, §19.7")
            self.assertEqual((after.h.mode(k - 1, "s1"), before.tenure("s1")), (NATIVE, k_cut))
            self.assertEqual((f.head(), f.ref(), dict(after.h.sigma(k))), (head, ref, sigma), "no product effect")
            self.assertNotIn(k, after.h.integrations)
            self.assertEqual(len(after.records), records + 1, "only the signed record itself")
            for part in ("p", "u"):
                self.assertNotIn(part, after.h.modes(k), "parts share the mode; no part row (§19.1 M3)")
                self.assertEqual(after.mode_spec(after.view.structure.subj(part)), LEGACY)
            again = f.rollback_record()
            f.refused("REF_TARGET", again)  # a second identical attempt is not a second rollback

    def test_t4_ordinary_byte_edit_keeps_the_stay_and_signature(self):
        """T4; §1.6, R3: a native byte edit changes revision, not the governance signature or the stay."""
        with fixture() as f:
            k_cut = f.native()
            f.prepare_candidate("concurrent", {"pkg/a.py": "a = 3\n"})
            f.acceptance("s1", frame=f.frame())
            f.review()
            f.publish_change()
            self.assertEqual(f.state().tenure("s1"), k_cut, "byte edits keep the tenure")
            k = f.rollback()
            self.assertEqual((f.state().mode_spec("s1"), f.state().tenure("s1")), (LEGACY, k))

    def test_t4_wrong_frame_is_enactment_frame(self):
        """T4; R2/R7: a subject's rollback has no transformation frame and no pending-approval interval."""
        with fixture() as f:
            f.native()
            f.refused("ENACTMENT_FRAME", f.rollback_record(frame={"transformation": f.x}))

    def test_t4_freeze_blocking_overridden_and_revoked(self):
        """T4; Manual §19.4/§1.6, catalogue §8.3 step 4(b), R3: each frozen status refuses FREEZE_SOURCE."""
        for desired in ("BLOCKED", "PROVISIONAL", "REVOKED"):
            with self.subTest(status=desired), fixture() as f:
                f.native()
                establish(f, desired)
                f.refused("FREEZE_SOURCE", f.rollback_record())
                self.assertEqual(f.state().status1(triple_key(*f.state().subject_triple("s1"))), desired)

    def test_t4_resolved_challenge_follows_its_true_owner(self):
        """T4; §5.3: a withdrawn or dismissed challenge no longer freezes; no emergency exemption is involved."""
        for resolution in ("WITHDRAWAL", "DISMISSED"):
            with self.subTest(resolution=resolution), fixture() as f:
                f.native()
                ch = establish(f, "BLOCKED")
                verdict = (record("WITHDRAWAL", target={"record": ch["id"]}, actor=f.human())
                           if resolution == "WITHDRAWAL" else adjudication(ch["id"], "DISMISSED", actor=f.human()))
                got = f.by_human(*attested(verdict))
                self.assertIn(verdict["id"], got.admitted, got)
                k = f.rollback()
                self.assertEqual(f.state().mode_spec("s1"), LEGACY)
                self.assertEqual(f.state().tenure("s1"), k)

    def test_t5_target_protocol_source_token_and_native_genesis(self):
        """T5; SD-228/SD-250, R2/R3: a target other than the stay's cutover p refuses; a wrong source token is
        REF_TARGET; a native-genesis subject (a PLAN included) has no stay to roll back. An enacted PLAN cutover's
        rollback is qualified on ``/4`` in ``test_phase_g_7bi_plan_cutover`` (SD-260, SD-273)."""
        with fixture() as f:
            f.native()
            f.refused("ENACTMENT_ROLLBACK", f.rollback_record(to=OTHER, baseline={**BASELINE, "protocol": "other"}))
            f.refused("REF_TARGET", f.rollback_record(**{"from": {"mode": "NATIVE", "ruleset": "ssds-rules/3"}}))
            f.refused("REF_TARGET", f.rollback_record(subject="p"))  # a part has no mode of its own
            f.refused("REF_TARGET", f.rollback_record(subject="ssds.manifest"), subject="ssds.manifest")
        with fixture(PlanHolders) as f:  # a plan NATIVE from genesis: no enacted cutover to roll back
            self.assertEqual(f.state().mode_spec("plan.work"), NATIVE)
            f.refused("ENACTMENT_ROLLBACK.*genesis", f.rollback_record(subject="plan.work"), subject="plan.work")

class PlanHolders(Rollback):
    """R9 kinds paragraph: a designated plan-domain holder isolates the no-enacted-cutover refusal."""

    def extra_policy(self):
        h = self.human()
        return super().extra_policy() + f'\n[domains.plan]\nacceptors=["{h}"]\ncutover_holders=["{h}"]\n'


class GenesisNative(Rollback):
    MODES = {**Rollback.MODES, "s1": NATIVE}


class NativeGenesis(TestCase):
    def test_t5_native_genesis_subject_has_no_whole_subject_rollback(self):
        """T5; SD-228/SD-250, R3: native genesis is no enacted cutover: ENACTMENT_ROLLBACK, no append."""
        with fixture(GenesisNative) as f:
            self.assertEqual(f.state().mode_spec("s1"), NATIVE)
            f.refused("ENACTMENT_ROLLBACK.*genesis", f.rollback_record())


class Stay(TestCase):
    """T5; SD-250 (C-7b-iii-2), R3: continuous NATIVE stay since the last enacted own cutover."""

    def test_t5_unintegrated_record_is_no_stay_and_the_enactment_position_counts(self):
        """R3: a cutover record's admission is not its enactment; before integration the subject is not NATIVE."""
        from ssds.derivation.rollback import native_stay
        with fixture() as f:
            f.qualify()
            record_at = next(fact.position for fact in f.state().records.values()
                             if fact.record["kind"] == "MODE_TRANSITION")
            self.assertEqual(f.state().mode_spec("s1"), LEGACY)
            f.refused("REF_TARGET", f.rollback_record())  # the full held source (R2) refuses first
            self.assertRegex(native_stay(f.state(), "s1"), "not an effective NATIVE")
            f.review()
            k = f.publish_change()
            stay = native_stay(f.state(), "s1")
            self.assertEqual((stay.start, stay.source), (k, LEGACY))
            self.assertLess(record_at, k)

    def test_t5_scope_changes_inside_the_stay_do_not_break_it(self):
        """T5 changed expected value (was the C2 interim's ENACTMENT_ROLLBACK); SD-250, §1.6: an incoming legacy-origin
        unit cutover and an outgoing native-to-native move start new tenures of s2, not a new stay. Rollback is
        admitted at k, LEGACY(p), tenure k; every earlier tenure's acceptance leaves ACC; a fresh import is needed."""
        with fixture(Three) as f:
            k1, w1 = f.s2_native()
            k2, w2 = f.unit_in()
            self.assertEqual(f.state().tenure("s2"), k2)
            k3 = f.move_out()
            self.assertEqual(f.state().tenure("s2"), k3)
            self.assertLess(k1, k2)
            k = f.rollback(f.rollback_record(subject="s2"))
            d = f.derive()
            self.assertEqual((d.s.mode_spec("s2"), d.s.tenure("s2")), (LEGACY, k))
            self.assertEqual(d.acceptances("s2"), [], "§1.6/§19.7: no earlier native acceptance survives")
            self.assertTrue(d.binds_tenure(w1["id"], "s2", k1), "the historical native bind is unchanged")
            self.assertEqual((d.s.view.structure.subj("u"), d.s.mode_spec("s3")), ("s3", NATIVE))
            fresh = f.acceptance("s2", legacy=True)
            self.assertEqual(f.derive().acceptances("s2"), [fresh["id"]])
            w2  # noqa: B018

    def test_t5_incoming_scope_change_alone_is_admitted(self):
        """T5 changed expected value; SD-250: after only the incoming unit cutover, the stay is unbroken."""
        with fixture(Three) as f:
            k1, _ = f.s2_native()
            k2, _ = f.unit_in()
            k = f.rollback(f.rollback_record(subject="s2"))
            self.assertEqual((f.state().mode_spec("s2"), f.state().tenure("s2")), (LEGACY, k))

    def test_t5_promotion_inside_native_starts_no_stay(self):
        """T5; SD-250, R3: a subject first made effective by promotion inside NATIVE has no own cutover."""
        from .test_gate_lift_l8i_integration import NESTED, PROMOTED
        with fixture(Nested) as f:
            f.native()
            parent = f.acceptance("s1")
            f.prepare_change("cut", NESTED, PROMOTED)
            f.acceptance("p", frame=f.frame(), basis=f.source_basis(parent))
            f.review()
            f.publish_change()
            self.assertEqual(f.state().mode_spec("p"), NATIVE)
            f.refused("ENACTMENT_ROLLBACK.*gaining subject identity", f.rollback_record(subject="p"), subject="p")

    def test_t5_identity_loss_breaks_the_stay(self):
        """T5 new negative; SD-250: p's own stay, then demotion and restoration with no later own cutover."""
        from ssds.derivation.rollback import native_stay
        from .test_gate_lift_l8i_integration import NESTED, PROMOTED
        with fixture(Nested) as f:
            f.promote_legacy()
            kp = f.subject_cutover("cut", "p", LEGACY)
            f.subject_cutover("concurrent", "s1", LEGACY)
            self.assertEqual(native_stay(f.state(), "p").start, kp, "p's genuine stay before the break")
            parent = f.acceptance("s1")
            f.demote()
            self.assertEqual(f.state().view.structure.subj("p"), "s1")
            f.prepare_change("restore", NESTED, PROMOTED)
            f.acceptance("p", frame=f.frame(), basis=f.source_basis(parent))
            f.review()
            f.publish_change()
            self.assertEqual(f.state().mode_spec("p"), NATIVE)
            f.refused("ENACTMENT_ROLLBACK.*gaining subject identity", f.rollback_record(subject="p"), subject="p")

    def test_t5_renewed_stay_names_the_later_cutover(self):
        """T5 new negative; SD-250, R3: after rollback, a protocol change and re-cutover from LEGACY(other), the later
        cutover is the last enacted one: target other is admitted, the first cutover's 7.2.1 refused."""
        with fixture(Nested) as f:
            f.native()
            f.rollback()
            release = f.release("s1")
            f.transition("s1", OTHER, release)
            f.subject_cutover("concurrent", "s1", OTHER, status=False)
            f.refused("ENACTMENT_ROLLBACK", f.rollback_record())
            k = f.rollback(f.rollback_record(to=OTHER, baseline={**BASELINE, "protocol": "other"}))
            self.assertEqual((f.state().mode_spec("s1"), f.state().tenure("s1")), (OTHER, k))


class MixedOrigin(TestCase):
    """T6; SD-251 (C-7b-iii-1) with SD-250, R3/R4: the bar over s's effective-subject coverage set at k-1."""

    def test_t6_ungoverned_cutover_subject(self):
        """SD-228: a subject cut over from UNGOVERNED has no rollback (no process resumes)."""
        with fixture(UngovernedSource) as f:
            f.subject_cutover("item", "s1", UNGOVERNED)
            f.refused("ENACTMENT_ROLLBACK.*UNGOVERNED", f.rollback_record())
            f.refused("ENACTMENT_ROLLBACK", f.rollback_record(to=UNGOVERNED))

    def test_t6_still_nested_ex_ungoverned_subject_is_outside_the_coverage_set(self):
        """Positive control: an otherwise eligible s1 rolls back while ex-UNGOVERNED p stays a nested NATIVE subject."""
        from ssds.derivation.rollback import coverage
        with fixture(Nested) as f:
            f.ex_ungoverned_nested()
            self.assertNotIn("p", coverage(f.state(), "s1"))
            k = f.rollback()
            s = f.state()
            self.assertEqual((s.mode_spec("s1"), s.tenure("s1"), s.mode_spec("p")), (LEGACY, k, NATIVE))

    def test_t6_demoted_ex_ungoverned_subject_is_barred_in_isolation(self):
        """Changed expected value (was a C2 refusal with guard coverage unmet): p demotes within NATIVE into s1's
        coverage set; s1's stay is unbroken (SD-250), and the bar alone refuses (SD-251)."""
        from ssds.derivation.rollback import coverage, mixed_origin, native_stay
        with fixture(Nested) as f:
            kp, ks = f.ex_ungoverned_nested()
            f.demote()
            state = f.state()
            self.assertIn("p", coverage(state, "s1"))
            self.assertEqual(native_stay(state, "s1").start, ks, "the stay query passes")
            self.assertRegex(mixed_origin(state, "s1"), f"covered unit p .*UNGOVERNED at {kp}")
            f.refused("ENACTMENT_ROLLBACK.*SD-251", f.rollback_record())

    def test_t6_ungoverned_unit_import_is_barred_and_released_by_move_out(self):
        """Changed expected value (was a C2 refusal): a unit cut over from UNGOVERNED into an otherwise eligible s2 is
        barred; once an ordinary native-to-native move takes it out of s2's coverage set, s2 rolls back and the
        moved unit keeps NATIVE under its new subject ("while it covers")."""
        with fixture(UngovernedUnit) as f:
            f.s2_native()
            k2, _ = f.unit_in()
            f.refused("ENACTMENT_ROLLBACK.*covered unit p .*UNGOVERNED", f.rollback_record(subject="s2"), subject="s2")
            f.move_out()
            k = f.rollback(f.rollback_record(subject="s2"))
            s = f.state()
            self.assertEqual((s.mode_spec("s2"), s.tenure("s2")), (LEGACY, k))
            self.assertEqual((s.view.structure.subj("p"), s.mode_spec("s3")), ("s3", NATIVE))

    def test_t6_legacy_origin_import_from_another_protocol_returns_with_s(self):
        """New positive; SD-251 bars only UNGOVERNED origin (RQ-2): content from LEGACY(other) returns with all of s2
        to s2's own LEGACY(7.2.1) (disclosed at L10, not refused)."""
        with fixture(OtherUnit) as f:
            f.s2_native()
            f.unit_in()
            k = f.rollback(f.rollback_record(subject="s2"))
            s = f.state()
            self.assertEqual((s.mode_spec("s2"), s.view.structure.subj("u")), (LEGACY, "s2"))


class UngovernedSource(Nested):
    MODES = {**Nested.MODES, "s1": UNGOVERNED}


class UngovernedUnit(Three):
    SOURCE = UNGOVERNED


class OtherUnit(Three):
    SOURCE = OTHER


class StopAdmission(TestCase):
    """T7/T8; Manual §19.7 (pre-cutover imports never revive; a fresh LEGACY_ACCEPTANCE is needed), §19.2 (what the
    evidence establishes), §7.6, R6: "stop Admission" is the mode boundary, not a ledger halt."""

    def test_t7_old_imports_never_revive_and_a_fresh_import_may_cite_the_same_evidence(self):
        with fixture() as f:
            old = f.acceptance("s1", legacy=True)
            k_cut = f.native()
            d = f.derive()
            witness, = [r for r in d.s.of_kind("ACCEPTANCE") if d.s.record(r)["target"]["subject"] == "s1"]
            self.assertEqual(d.acceptances("s1"), [witness])
            k = f.rollback()
            d = f.derive()
            self.assertEqual(d.acceptances("s1"), [], "§19.7: neither the old import nor the native witness")
            self.assertTrue(d.binds_tenure(witness, "s1", k_cut), "the historical native bind is unchanged")
            self.assertFalse(d.binds_tenure(witness, "s1", k))
            triple = dict(zip(("subject", "scope_id", "rev"), d.s.subject_triple("s1")))
            self.assertEqual(triple, old["target"], "unchanged accepted scope and revision under the resumed p")
            wrong = record("LEGACY_ACCEPTANCE", target={**triple, "rev": "sha256:" + "0" * 64}, outcome="IMPORTED",
                           actor=f.human(), basis=old["basis"], fields=old["fields"])
            got = f.by_human(wrong)
            self.assertNotIn(wrong["id"], got.admitted, "the real import owner refuses a wrong revision")
            again = f.by_human({**old})
            self.assertEqual(again.refused, ((old["id"], ("REF_DUPLICATE",)),), "the old import itself never revives")
            from ssds.ledger.read import with_id
            fresh = with_id({**{k: v for k, v in old.items() if k != "id"}, "recorded_at": "2026-10-20T00:00:00Z"})
            got = f.by_human(fresh)
            self.assertIn(fresh["id"], got.admitted, got)
            self.assertEqual((fresh["fields"], fresh["target"], fresh["basis"]),
                             (old["fields"], old["target"], old["basis"]), "the same evidence, cited again (R6)")
            self.assertEqual(f.derive().acceptances("s1"), [fresh["id"]], "the fresh record, never the old one")

    def test_t8_no_global_halt_and_unrelated_native_obligations_stay(self):
        """T8; §19.1/§19.7, R6: plan.work stays NATIVE with its obligations; s1 derives legacy semantics; a later
        legacy record and an ordinary observed commit are admitted; no implicit re-cutover."""
        with fixture() as f:
            f.native()
            before = f.w()
            plan = sorted((i.unit, i.obligation.id) for i in before.items.all)
            k = f.rollback()
            after = f.w()
            self.assertEqual(after.s.mode_spec("plan.work"), NATIVE)
            self.assertEqual(sorted((i.unit, i.obligation.id) for i in after.items.all), plan)
            self.assertTrue(plan)
            self.assertEqual(after.s.acceptance_kinds("s1"), ("LEGACY_ACCEPTANCE",))
            fresh = f.acceptance("s1", legacy=True)
            f.observe({"pkg/a.py": "a = 9\n"})
            s = f.state()
            self.assertEqual((s.mode_spec("s1"), s.tenure("s1")), (LEGACY, k), "no stale native governance")
            self.assertIn(fresh["id"], s.records)

    def test_t8_pending_native_work_is_rederived_under_the_held_mode(self):
        """T8; R6, §19.1: a pending native carrier written before the rollback is rederived against the held LEGACY
        mode; its frame keeps no former governance, its native acceptance counts for nothing, and no re-cutover."""
        with fixture() as f:
            f.native()
            f.prepare_candidate("concurrent", {"pkg/a.py": "a = 4\n"})
            native_witness = f.acceptance("s1", frame=f.frame())
            f.review()
            k = f.rollback()
            self.assertEqual(f.frame().mode_spec("s1"), LEGACY)
            got = f.composed().admit(f.integrating_request())
            # §19.1: changes confined to LEGACY(p) are recorded and derived, never adjudicated by native acceptance
            self.assertEqual(got.decision, "ACCEPT", got)
            s = f.state()
            self.assertEqual((s.mode_spec("s1"), s.tenure("s1")), (LEGACY, k), "no implicit re-cutover")
            self.assertNotIn(native_witness["id"], f.derive().acceptances("s1"))


class Presentation(TestCase):
    def test_t22_t23_hosts_journals_brief_and_inspector_citation(self):
        """T22/T23 subject halves; §26.1, R1/R10: two hosts with different or absent journals derive the same state;
        a brief for s1's work governs LEGACY; the inspector shows the exact signed citation, never "verified"."""
        from ssds.derivation import Support, Workflow
        from ssds.dispatcher.journal import Journal
        from ssds.interface.render import Renderer
        with fixture() as f:
            f.native()
            k = f.rollback()

            def value():
                s = f.state()
                return (dict(s.mode_spec("s1")), s.tenure("s1"), tuple(sorted(s.records)),
                        tuple((o.id, o.kind) for o in Workflow(Support(s)).obligations))
            expected = value()
            Journal(f.home, "demo").intent("t-rollback-probe", "not-an-owner", f.last().position, f.last().digest)
            self.assertEqual(value(), expected)
            Journal(f.home, "other-fixture-journal").intent("unrelated", "x", 0, "sha256:" + "f" * 64)
            self.assertEqual(value(), expected)
            w = f.w()
            renderer = Renderer(w, {}, lambda *_: None)
            for o in w.obligations:  # every obligation routed to s1 now governs LEGACY (held-mode routing)
                if w.subject_of(o) == "s1":
                    self.assertEqual(renderer.governs(o)["mode"], "LEGACY")
                elif w.subject_of(o) == "plan.work":
                    self.assertEqual(renderer.governs(o)["mode"], "NATIVE", "the unrelated native plan keeps NATIVE")
            inspected = Renderer(w, {}, lambda *_: None).inspector()
            citation, = inspected["rollbacks"]
            self.assertEqual((citation["subject"], citation["position"], citation["signer"], citation["baseline"]),
                             ("s1", k, f.human(), BASELINE))
            self.assertNotIn("verified", citation["status"].replace("not resolved, fetched, checked out or verified", ""))


class LossBoundary(TestCase):
    """T25; Manual §19.7/§23.6: a version rollback composes with an unrecoverable admitted loss."""

    def lose_suffix(self, f, held):
        from ssds.ledger.read import ledger_ref
        from ._fixtures import git, sshsig
        git(f.ledger, "update-ref", ledger_ref("demo"), held.commit)
        loss = record("LEDGER_LOSS", target=None, actor=f.human(), fields=f.admission.prepare_loss())
        return f.admission.admit_lifecycle(loss, sshsig(f.private, f.admission.lifecycle_message(loss)), None)

    def test_t25_retained_cutover_then_loss_then_rollback(self):
        """The retained cutover permits the otherwise eligible rollback; its new tenure excludes the old import
        independently of cont (a labelled synthetic continuity diagnostic cannot revive it); a fresh import counts."""
        from ssds.derivation import T
        from ssds.ledger.append import append_entry
        from ssds.ledger.read import with_id
        from ._fixtures import admission_body
        with fixture() as f:
            old = f.acceptance("s1", legacy=True)
            f.native()
            held = f.last()
            f.by_human(record("FINDING", target={"units": ["s1"]}, actor=f.human(), outcome="REPORTED",
                              fields={"note": "lost suffix diagnostic"}))
            boundary = self.lose_suffix(f, held)
            self.assertEqual(f.state().h.boundaries, [boundary])
            self.assertFalse(f.state().cont(old["id"]))
            k = f.rollback()
            self.assertEqual(f.state().mode_spec("s1"), LEGACY)
            self.assertEqual(f.derive().acceptances("s1"), [])
            loss_id, = f.state().of_kind("LEDGER_LOSS")
            continuity = record("CONTINUITY_ATTESTATION", target={"loss": loss_id}, actor=f.human(),
                                fields={"scope_form": "COMPLEMENT", "listed": [], "evidence": []})
            # Signed synthetic derivation diagnostic (the continuity producer is staged, 7b-ii T26): host-signed
            # below Admission, never an Admission acceptance of continuity.
            last = f.last()
            body = admission_body(last.position + 1, f.head(), f.head(), records=list(attested(continuity)))
            body.update(prev=last.digest, host_key_id=f.admission.key.key_id, incarnation_id=f.admission.incarnation_id)
            append_entry(f.ledger, body, f.admission.key, last.commit, referenced=[f.head()])
            self.assertTrue(f.state().cont(old["id"]))
            self.assertEqual(f.derive().acceptances("s1"), [], "continuity alone cannot revive an old-tenure import")
            fresh = with_id({**{key: v for key, v in old.items() if key != "id"}, "recorded_at": "2026-10-21T00:00:00Z"})
            got = f.by_human(fresh)
            self.assertIn(fresh["id"], got.admitted, got)
            d = f.derive()
            self.assertEqual((d.acceptances("s1"), d.base(fresh["id"])), ([fresh["id"]], T))
            self.assertEqual(d.s.tenure("s1"), k)

    def test_t25_cutover_lost_inside_the_abandoned_interval(self):
        """The lost cutover has no retained effect: the retained LEGACY mode stays, the pre-loss import is withheld
        (base F) until requalified, and there is no ghost rollback of an abandoned cutover."""
        from ssds.derivation import F
        with fixture() as f:
            old = f.acceptance("s1", legacy=True)
            held = f.last()
            f.native()
            self.lose_suffix(f, held)
            d = f.derive()
            self.assertEqual(d.s.mode_spec("s1"), LEGACY)
            self.assertFalse(d.s.cont(old["id"]))
            self.assertEqual(d.base(old["id"]), F, "withheld until requalified")
            f.refused("REF_TARGET", f.rollback_record())
