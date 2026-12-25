"""7b-iii slice 2, T9-T18: unit rollback - origin, record window, approval and atomic integration.

Oracles: Manual §19.1 (a unit leaving NATIVE is a version rollback of that unit; it goes only to a LEGACY(p) subject
by a human-gated record naming the baseline; a unit that entered NATIVE from UNGOVERNED has no way back), §1.6, §7.4-
§7.6, §8.3, §19.4, §19.6 (no release is required leaving NATIVE), §19.7; SD-228, SD-231, S-25(c), SD-111; GL 7b-iii
and B9-G11 (no record: STRUCT_MODE_MIXED); 7b-iii-R4/R5/R7 and repaired 7b-ii R2/R7/R8 (retained unit controls,
eligibility before attribution, REF_TARGET widening). Signed fixtures through real Admission, Git publication and
History; no ACC, mode, currentness or integration predicate is seeded.
"""
from contextlib import contextmanager
from unittest import TestCase

from ssds.admission.engine import integration_codes, integration_frame
from ssds.admission.request import EntryInvalid
from ssds.derivation import Support
from ._rollback_fixture import OTHER, UNGOVERNED, fixture
from ._unit_rollback_fixture import Units
from .test_phase_g_7a_schema import LEGACY, NATIVE


def held_frame(f):
    d = f.derive()
    return d, integration_frame(f.cand, d)


def units(**attrs):
    return type("U", (Units,), attrs)


#: u's declaration in the layout (``_unit_rollback_fixture.layout``); X's exit leaves these lines unchanged.
U_BLOCK = '\n[[unit]]\nid = "u"\npart_of = "p"\nsubject = false\nscope = [{ file = "pkg/sub/u.py" }]\n'


def head_manifest(f):
    from ._fixtures import git
    return git(f.product, "show", f"{f.head()}:.ssds/manifest.toml")


def fresh_review(f, at="2026-10-23T00:00:00Z"):
    """``review()``'s REVIEW of X with a distinct ``recorded_at``: a new record, not a REF_DUPLICATE of the first."""
    from ssds.ledger.read import with_id
    from ._fixtures import record
    from ._scenario import attested, content
    state, frame = f.derive().s, f.frame()
    basis = [content(f.item, state.view.rev(f.item))]
    basis.extend(content(unit, frame.candidate_rev(unit)) for unit in sorted(frame.changed))
    verdict = with_id({**record("REVIEW", target={"transformation": f.x}, outcome="PASS", actor=f.human(),
                                frame={"transformation": f.x}, basis=basis), "recorded_at": at})
    got = f.by_human(*attested(verdict))
    f.assertIn(verdict["id"], got.admitted, got)
    return verdict


class Origin(TestCase):
    """T9-T11; §19.1/SD-228/S-25(c), R4: permitted origins reach real integration; prohibited ones refuse."""

    def assert_lifecycle(self, f, code, rec):
        before = len(f.entries())
        with self.assertRaisesRegex(EntryInvalid, code):
            f.cutover(rec)
        self.assertEqual(len(f.entries()), before)

    def test_t9_t17_native_genesis_unit_integrates_into_legacy(self):
        """T9/T17; R4/R5, §19.1/§1.6: a proved native-genesis unit leaves s3 for LEGACY s4 at its carrier's
        integration only; S/T modes unchanged; scopes and tenures change at k; u routes to s4; no per-part row; no
        native-source release and no native cutover condition 3 on T; a fresh legacy import of T is needed."""
        from ssds.derivation.rollback import approvals, origin
        with fixture(units(HOME="s3")) as f:
            self.assertEqual(origin(f.state(), "p").kind, "GENESIS")
            old_t = f.acceptance("s4", legacy=True)
            f.exit_carrier()
            p_c = f.cutover(f.unit_rollback_record())
            held = f.state()
            self.assertEqual((held.view.structure.subj("u"), held.tenure("s3"), held.tenure("s4")), ("s3", 0, 0),
                             "approval only: membership, modes, ACC and tenure stay held at p_c")
            f.review()
            a, = approvals(*held_frame(f))
            self.assertEqual((a.code, a.source, a.destination), (None, "s3", "s4"))
            k = f.integrate()
            d = f.derive()
            s = d.s
            self.assertEqual((s.view.structure.subj("u"), s.view.structure.subj("p")), ("s4", "s4"))
            self.assertEqual((s.mode_spec("s3"), s.mode_spec("s4")), (NATIVE, LEGACY))
            self.assertEqual((s.tenure("s3"), s.tenure("s4")), (k, k))
            self.assertNotIn("p", s.h.modes(k))
            self.assertEqual(d.acceptances("s4"), [], "the old T import does not cover the enlarged scope")
            self.assertLess(p_c, k)
            fresh = f.acceptance("s4", legacy=True)
            self.assertEqual(f.derive().acceptances("s4"), [fresh["id"]])
            self.assertNotEqual(fresh["target"], old_t["target"])

    def test_t9_t10_prior_unit_cutover_history_and_other_protocol(self):
        """T9/T10; R4: p entered NATIVE by its own unit cutover from LEGACY(7.2.1); it may leave for LEGACY(other)
        (a unit's prior protocol need not equal p's destination protocol)."""
        from ssds.derivation.rollback import origin
        with fixture(units(TARGET=OTHER)) as f:
            f.s2_native()
            k_in = f.unit_in()
            o = origin(f.state(), "p")
            self.assertEqual((o.kind, o.entry, o.source), ("UNIT_CUTOVER", k_in, LEGACY))
            f.exit_carrier()
            f.cutover(f.unit_rollback_record(target=OTHER))
            f.review()
            k = f.integrate()
            s = f.state()
            self.assertEqual((s.view.structure.subj("u"), s.mode_spec("s4"), s.mode_spec("s2")), ("s4", OTHER, NATIVE))
            self.assertEqual(s.tenure("s2"), k)

    def test_t10_ex_ungoverned_unit_and_native_move_keep_their_origin(self):
        """T10; §19.1 no-way-back, S-25(c): the own UNGOVERNED entry persists through a later native-to-native move;
        the lifecycle record refuses ENACTMENT_ROLLBACK (SC-L9T1-1's G4 part open; no G4 claim)."""
        with fixture(units(SOURCE=UNGOVERNED)) as f:
            f.s2_native()
            k_in = f.unit_in()
            f.exit_carrier()
            self.assert_lifecycle(f, f"ENACTMENT_ROLLBACK: p began its current native stay from UNGOVERNED at {k_in}",
                                  f.unit_rollback_record())
            f.review()
            got = f.composed().admit(f.integrating_request())
            self.assertIn("STRUCT_MODE_MIXED", got.reasons, "the refused record cannot supply an approval")
            self.assertEqual(f.state().view.structure.subj("u"), "s2")

    def test_t10_containing_subject_entry_is_inherited(self):
        """T10; R4: p's origin is its containing subject's cutover: legacy-origin allowed, UNGOVERNED refused."""
        from ssds.derivation.rollback import origin
        for genesis, allowed in ((LEGACY, True), (UNGOVERNED, False)):
            with self.subTest(genesis=genesis), fixture(units(HOME="s2", S2=genesis)) as f:
                k_cut = f.s2_native()
                o = origin(f.state(), "u")
                self.assertEqual((o.kind, o.entry, o.source), ("CONTAINING_CUTOVER", k_cut, genesis))
                f.exit_carrier()
                if allowed:
                    f.cutover(f.unit_rollback_record())
                    f.review()
                    f.integrate()
                    self.assertEqual(f.state().view.structure.subj("u"), "s4")
                else:
                    self.assert_lifecycle(f, "ENACTMENT_ROLLBACK: p began its current native stay from UNGOVERNED",
                                          f.unit_rollback_record())


class Window(TestCase):
    """T12/T13; §7.5/§19.1, R5: the carrier window, one approval per exact root/enactment, ordinary authority kept."""

    def assert_lifecycle(self, f, code, rec, private=None):
        before = len(f.entries())
        with self.assertRaisesRegex(EntryInvalid, code):
            f.cutover(rec, private=private)
        self.assertEqual(len(f.entries()), before)

    def test_t12_bad_windows_and_signer(self):
        from ssds.ledger.read import human_key_id
        with fixture(units(HOME="s3")) as f:
            self.assert_lifecycle(f, "ENACTMENT_FRAME", f.unit_rollback_record(declaration={"transformation": "sha256:" + "f" * 64}))
            f.exit_carrier()
            self.assert_lifecycle(f, "ENACTMENT_FRAME", f.unit_rollback_record(declaration="ADMITTED"))
            self.assert_lifecycle(f, "ENACTMENT_FRAME", f.unit_rollback_record(declaration={"transformation": "sha256:" + "e" * 64}))
            self.assert_lifecycle(f, "REF_TARGET", f.unit_rollback_record(unit="u"))  # not the maximal root
            self.assert_lifecycle(f, "REF_TARGET", f.unit_rollback_record(target=OTHER))
            self.assert_lifecycle(f, "REF_TARGET", f.unit_rollback_record(source={"mode": "NATIVE", "ruleset": "ssds-rules/3"}))
            self.assert_lifecycle(f, "AUTH_ACTOR", f.unit_rollback_record(actor=human_key_id(f.public_b)), private=f.private_b)
            self.assert_lifecycle(f, "ENACTMENT_ROLLBACK", f.unit_rollback_record(target=UNGOVERNED))
            p_c = f.cutover(f.unit_rollback_record())
            self.assertEqual(f.state().view.structure.subj("u"), "s3", "no unit effect at the lifecycle position")
            self.assert_lifecycle(f, "ENACTMENT_FRAME", f.unit_rollback_record(recorded_at="2026-10-20T00:00:00Z"))
            f.review()
            f.integrate()
            self.assert_lifecycle(f, "ENACTMENT_FRAME|REF_TARGET", f.unit_rollback_record(recorded_at="2026-10-21T00:00:00Z"))
            p_c  # noqa: B018

    def test_t12_journal_only_and_unadmitted_result_window(self):
        """T12; §7.5/R5: a task issued and journaled whose result submitting X was never admitted gives no
        producing enactment: the rollback record naming X refuses ENACTMENT_FRAME and appends nothing (a Dispatcher
        journal is never the window's source)."""
        from ssds.dispatcher.journal import Journal
        from ._unit_rollback_fixture import layout
        with fixture(units(HOME="s3")) as f:
            moved = head_manifest(f).replace(layout("s3"), layout("s4"))
            f.item = "plan.work.concurrent"
            f.o = next(i.obligation for i in f.w().items.all if i.unit == f.item)
            f.task = f.issue_for(f.o)
            Journal(f.home, "demo").intent(f.task.envelope["task_id"], f.o.id, f.last().position, f.last().digest)
            result, f.x = f.submission(f.task, {".ssds/manifest.toml": moved})
            self.assertNotIn(result["id"], f.state().records)
            self.assert_lifecycle(f, "ENACTMENT_FRAME: a unit rollback needs a pending admitted producing result",
                                  f.unit_rollback_record())

    def test_t14_no_record_is_struct_mode_mixed_and_nothing_moves(self):
        """T14; GL 7b-iii/B9-G11: a legal native exit with no record keeps the existing structural classification
        (merit, the carrier ends); a refused malformed attempt appends nothing and supplies no approval.

        F-RP79B: the decision is on merit with STRUCT_MODE_MIXED alone (no derivative OBLIGATION_PREDICATE_UNMET from
        a predicate trial of the suppressed integration); ``integration_due`` agrees (due before, ``pending`` unmet
        after); X ends, so a late record cannot name it and the same X never integrates. Contrast: T15's ineligible
        record stays ENACTMENT_MISSING, non-merit, X pending."""
        from ssds.admission.checks import on_merits
        with fixture(units(HOME="s3")) as f:
            f.exit_carrier()
            self.assert_lifecycle(f, "SCHEMA_RECORD", f.unit_rollback_record(baseline={"protocol": "7.2.1"}))
            f.review()
            merits = set()
            self.assertEqual(integration_codes(f.cand, f.derive(), f.task.binding(f.integrating_request()),
                                               integration_merits=merits) & {
                "STRUCT_MODE_MIXED", "ENACTMENT_MISSING", "ENACTMENT_ROLLBACK"}, {"STRUCT_MODE_MIXED"})
            self.assertEqual(merits, {"STRUCT_MODE_MIXED"})
            self.assertEqual(f.due().unmet, (), "the Dispatcher submits, so Admission refuses on merit")
            a = f.composed()
            ref, held = f.ref(), f.head()
            got = a.admit(f.integrating_request())
            self.assertEqual((got.decision, got.reasons), ("REJECT", ("STRUCT_MODE_MIXED",)))
            self.assertTrue(on_merits(got.reasons))
            self.assertEqual((f.ref(), f.head(), f.state().view.structure.subj("u")), (ref, held, "s3"))
            self.assertEqual(f.last().entry["admission"]["integrates"], f.x, "a merit REJECT names X (F35; R107)")
            self.assertIsNone(f.w().items.of(f.o.id).pending, "a merit refusal ends the carrier (I1 end 2)")
            self.assertEqual(f.due().unmet, ("pending",))
            self.assert_lifecycle(f, "ENACTMENT_FRAME: the unit rollback's carrier is no longer pending",
                                  f.unit_rollback_record())
            again = a.admit(f.integrating_request())
            self.assertEqual(again.decision, "REJECT")
            self.assertFalse(on_merits(again.reasons), "an ended X is refused off the merits (N14)")
            self.assertEqual((f.head(), f.state().view.structure.subj("u")), (held, "s3"))


class Approval(TestCase):
    """T13/T15/T16; R2/R5/R7 and repaired 7b-ii R7/R8: retained unit controls, eligibility before attribution."""

    def test_t13_changed_destination_mode_is_ref_target_and_merit(self):
        """T13; R5/R7: an eligible approval whose signed target no longer matches T's held mode gives REF_TARGET on
        otherwise legal geometry (merit: the obsolete X ends); no retargeting."""
        with fixture(units(HOME="s3")) as f:
            f.exit_carrier()
            f.cutover(f.unit_rollback_record())
            f.review()
            release = f.release("s4")
            f.transition("s4", OTHER, release)
            self.assertEqual(f.state().mode_spec("s4"), OTHER)
            merits = set()
            codes = integration_codes(f.cand, f.derive(), f.task.binding(f.integrating_request()),
                                      integration_merits=merits)
            self.assertIn("REF_TARGET", codes)
            self.assertIn("REF_TARGET", merits)
            a = f.composed()
            ref = f.ref()
            got = a.admit(f.integrating_request())
            self.assertEqual(got.decision, "REJECT")
            self.assertIn("REF_TARGET", got.reasons)
            self.assertEqual((f.ref(), f.state().view.structure.subj("u")), (ref, "s3"))

    def test_t13_clean_rebase_reuses_the_exact_approval(self):
        """T13; §7.4/§7.6, R5: a real clean rebase preserving the exact move reuses the one approval of X."""
        with fixture(units(HOME="s3")) as f:
            f.exit_carrier(item="cut")
            f.cutover(f.unit_rollback_record())
            f.review()
            saved = f.saved_carrier()
            f.prepare_candidate("concurrent", {"design.md": "# Design\n\nUnrelated accepted change.\n"})
            f.review()
            f.publish_change()
            f.restore_carrier(saved)
            final = integration_frame(f.cand, f.derive())
            self.assertEqual(final.x.rebases, f.x)
            f.publish_change(integrates=final.x.id)
            self.assertEqual(f.state().view.structure.subj("u"), "s4")

    def test_t13_retained_subtree_drift_rejects_the_obsolete_approval(self):
        """T13; §7.4/§7.6, R5/R7: after p's exit S->T is approved, a concurrent integration changes p's retained
        subtree with otherwise legal geometry; X rebases cleanly, but the rollback-specific original/final identity
        (``rollback._identity``) differs, so the obsolete approval yields REF_TARGET (merit; no retargeting).
        "member": a new part w joins p (move members, effect and origins differ); "extent": u's declared scope grows
        (only the effect declarations/regions differ). An endpoint's own scope edit instead conflicts with X's exit
        lines (STRUCT_MERGE_CONFLICT: no frame, §7.4), the earlier boundary that prevents isolating that clause."""
        from ssds.derivation.rollback import _identity, _original, approvals, exits, unit_records
        member = U_BLOCK + '\n[[unit]]\nid = "w"\npart_of = "p"\nsubject = false\nscope = [{ file = "pkg/sub/w.py" }]\n'
        extent = U_BLOCK.replace('scope = [{ file = "pkg/sub/u.py" }]',
                                 'scope = [{ file = "pkg/sub/u.py" }, { file = "pkg/sub/v.py" }]')
        s3 = 'id = "s3"\nkind = "D3"\nrole = "composite"\nscope = [{ file = "other.txt" }, { prefix = "pkg/sub/" }]'
        endpoint = s3.replace('{ file = "other.txt" }', '{ file = "other.txt" }, { file = "more.txt" }')
        cases = (("member", (U_BLOCK, member), {"pkg/sub/w.py": "w = 1\n"}, [False, True, False, True, False]),
                 ("extent", (U_BLOCK, extent), {"pkg/sub/v.py": "v = 1\n"}, [True, True, False, True, True]),
                 ("endpoint", (s3, endpoint), {"more.txt": "m\n"}, None))
        for name, (old, new), files, same in cases:
            with self.subTest(drift=name), fixture(units(HOME="s3")) as f:
                f.exit_carrier(item="cut")
                f.cutover(f.unit_rollback_record())
                f.review()
                saved = f.saved_carrier()
                text = head_manifest(f)
                self.assertIn(old, text)
                f.prepare_candidate("concurrent", {".ssds/manifest.toml": text.replace(old, new), **files})
                f.review()
                f.publish_change()
                f.restore_carrier(saved)
                d = f.derive()
                final = integration_frame(f.cand, d)
                if same is None:
                    self.assertEqual(final, "STRUCT_MERGE_CONFLICT")
                    self.assertEqual(integration_codes(f.cand, d, f.task.binding(f.integrating_request())),
                                     {"STRUCT_MERGE_CONFLICT"})
                    continue
                self.assertEqual((final.x.rebases, final.exists), (f.x, True))
                fact, = unit_records(d.s, final.enactment)
                prior, original = _original(Support(d.s), fact)
                self.assertEqual([a == b for a, b in zip(_identity(prior, original, exits(original)["p"]),
                                                         _identity(d.s, final, exits(final)["p"]))], same)
                a, = approvals(Support(d.s), final)
                self.assertEqual((a.record, a.matches, a.code), (fact.record["id"], False, "REF_TARGET"))
                merits = set()
                codes = integration_codes(f.cand, d, f.task.binding(f.integrating_request()), integration_merits=merits)
                self.assertIn("REF_TARGET", codes & merits)
                self.assertFalse(codes & {"ENACTMENT_MISSING", "ENACTMENT_ROLLBACK", "STRUCT_MODE_MIXED"})
                ref = f.ref()
                got = f.composed().admit(f.integrating_request())
                self.assertEqual(got.decision, "REJECT")
                self.assertIn("REF_TARGET", got.reasons)
                self.assertEqual((f.ref(), f.state().view.structure.subj("u")), (ref, "s3"))

    def test_t15_loss_makes_the_retained_pending_approval_ineligible_and_waits(self):
        """T15; R2/R7, 7b-ii R7 (L8k ``_current_approval``), §23.6: the approval at p_c is retained but an admitted
        loss after it withholds it (base F), so the exit has no eligible approval: ENACTMENT_MISSING (non-merit), the
        Dispatcher waits on enactment, X stays pending, nothing moves. The same loss also withholds the retained
        REVIEW (the earlier boundary); a fresh post-loss review isolates the approval's wait. The once-per-enactment
        rule then refuses a second approval (ENACTMENT_FRAME): this wait can be permanent for X (no liveness)."""
        from ssds.admission.checks import on_merits
        from ssds.derivation import F
        from ssds.derivation.rollback import approvals
        from ._fixtures import record
        from .test_phase_g_7biii_subject import LossBoundary
        with fixture(units(HOME="s3")) as f:
            f.exit_carrier()
            f.cutover(f.unit_rollback_record())
            approval, = f.state().of_kind("MODE_TRANSITION")
            f.review()
            held = f.last()
            f.by_human(record("FINDING", target={"units": ["s3"]}, actor=f.human(), outcome="REPORTED",
                              fields={"note": "lost suffix"}))
            boundary = LossBoundary.lose_suffix(self, f, held)
            self.assertEqual(f.state().h.boundaries, [boundary])
            self.assertEqual(Support(f.state()).base(approval), F)
            self.assertEqual(set(f.due().unmet), {"review", "enactment"}, "the loss withholds the review too")
            fresh_review(f)
            a, = approvals(*held_frame(f))
            self.assertEqual((a.records, a.record, a.code), ((approval,), None, "ENACTMENT_MISSING"))
            merits = set()
            codes = integration_codes(f.cand, f.derive(), f.task.binding(f.integrating_request()),
                                      integration_merits=merits)
            self.assertEqual((codes, merits), ({"ENACTMENT_MISSING"}, set()))
            self.assertFalse(on_merits(codes))
            self.assertEqual(f.due().unmet, ("enactment",))
            before = len(f.entries())
            with self.assertRaisesRegex(EntryInvalid, "ENACTMENT_FRAME: this root already has a rollback approval"):
                f.cutover(f.unit_rollback_record(recorded_at="2026-10-20T00:00:00Z"))
            self.assertEqual(len(f.entries()), before)
            head = f.head()
            got = f.composed().admit(f.integrating_request())
            self.assertEqual((got.decision, got.reasons), ("REJECT", ("ENACTMENT_MISSING",)))
            self.assertEqual((f.head(), f.state().view.structure.subj("u")), (head, "s3"))
            self.assertIsNone(f.last().entry["admission"]["integrates"])
            self.assertIsNotNone(f.w().items.of(f.o.id).pending, "a non-merit wait keeps X pending")

    def test_t16_principal_and_human_callers_never_trial_the_unapproved_exit(self):
        """T16 principal/human variants; §8.3/R7 ("trace all callers"): on the principal's one-request path no held
        frame can approve the exit (STRUCT_MODE_MIXED at the real ``integration_codes`` owner, as 7b-ii T17 reads
        that path); a human-signed integrating request for another's carrier is refused AUTH_ENVELOPE before the
        exit is read, and the exit still never reaches Admission.trial (before the repair this trial folded the
        exit and History raised Undecidable out of ``admit``). Nothing moves; no tenure or routing leak."""
        from unittest.mock import patch
        from ssds.admission.request import request_message
        from ssds.derivation import State
        from ._fixtures import sshsig
        with fixture(units(HOME="s3")) as f:
            f.exit_carrier()
            current = f.derive()
            held = Support(State(current.s.h, current.s.position_of(f.result["id"]) - 1))
            self.assertEqual(integration_codes(f.cand, current, f.task.binding(f.integrating_request()),
                                               one_request=True, held=held), {"STRUCT_MODE_MIXED"})
            f.review()
            req = f.integrating_request()
            req["binding"] = {"human": {"actor": f.human(), "signature": sshsig(f.private, request_message(req))}}
            a = f.composed()
            trial = a.trial
            frames = []

            def observe(*args, **kwargs):
                frames.append(kwargs.get("frame", args[3] if len(args) > 3 else None))
                return trial(*args, **kwargs)
            ref = f.ref()
            with patch.object(a, "trial", observe):
                got = a.admit(req)
            # the ordinary owner's refusal alone: a suppressed integration has no discharge predicate to test
            # (F-7BII-HUMAN-TRIAL-1)
            self.assertEqual((got.decision, got.reasons), ("REJECT", ("AUTH_ENVELOPE",)))
            # with no record to authorize and no discharge to test, no trial need run at all
            self.assertEqual([x for x in frames if x is not None], [], "an unapproved native exit reached Admission.trial")
            s = f.state()
            self.assertEqual((f.ref(), s.view.structure.subj("u"), s.tenure("s3"), s.tenure("s4")), (ref, "s3", 0, 0))

    def test_t15_compromised_signer_makes_the_approval_ineligible_and_waits(self):
        """T15; R2/R7, 7b-ii R7 (L8k _current_approval): compromise at or before the record leaves the exit without
        an eligible approval: ENACTMENT_MISSING, non-merit, the Dispatcher waits, nothing moves; a later cutoff keeps
        it."""
        from ssds.admission.checks import on_merits
        from ssds.derivation.rollback import approvals
        for after in (False, True):
            with self.subTest(after=after), fixture(units(HOME="s3")) as f:
                f.exit_carrier()
                p_c = f.cutover(f.unit_rollback_record())
                f.review()
                f.lifecycle("COMPROMISED", {"role": "HUMAN", "id": f.human(), "public_key": f.public},
                            from_position=p_c + 1 if after else p_c)
                a, = approvals(*held_frame(f))
                if after:
                    self.assertEqual(a.code, None)
                    continue
                self.assertEqual((a.code, len(a.records)), ("ENACTMENT_MISSING", 1))
                self.assertFalse(on_merits({"ENACTMENT_MISSING"}))
                self.assertIn("enactment", f.due().unmet)
                a = f.composed()
                ref = f.ref()
                got = a.admit(f.integrating_request())
                self.assertEqual(got.decision, "REJECT")
                self.assertIn("ENACTMENT_MISSING", got.reasons)
                self.assertEqual((f.ref(), f.state().view.structure.subj("u")), (ref, "s3"))
                self.assertIsNotNone(f.w().items.of(f.o.id).pending, "a non-merit wait keeps X pending")

    def test_t15_source_rollback_while_pending_is_ref_target(self):
        """T15 bounded leg; R7's reachability choice: S itself rolls back while X waits; the eligible approval's
        exit no longer exists: REF_TARGET (merit), not ENACTMENT_ROLLBACK. The full S-to-UNGOVERNED-to-recut witness
        is 7b-iv's (blocking composed closure)."""
        with fixture(units(HOME="s2")) as f:
            f.s2_native()
            f.exit_carrier()
            f.cutover(f.unit_rollback_record())
            f.review()
            f.rollback(f.rollback_record(subject="s2"))
            self.assertEqual(f.state().mode_spec("s2"), LEGACY)
            codes = integration_codes(f.cand, f.derive(), f.task.binding(f.integrating_request()))
            self.assertIn("REF_TARGET", codes)
            self.assertNotIn("ENACTMENT_ROLLBACK", codes)

    def test_t16_refused_exit_never_trials_and_salvages_no_effect_dependent_record(self):
        """T16; §8.3/R7: a refused exit suppresses the trial (no legacy routing, membership or tenure leak) and
        admits no effect-dependent record; an independent note follows its own held-state checks."""
        from unittest.mock import patch
        from .test_admission_requests import finding
        from ._fixtures import record
        from ._scenario import content
        with fixture(units(HOME="s3")) as f:
            frame = f.exit_carrier()
            f.review()
            enlarged = {"subject": "s4", "scope_id": frame.view.scope_id("s4"), "rev": frame.view.rev("s4")}
            verdict = f.bind(record("LEGACY_ACCEPTANCE", target=enlarged, outcome="IMPORTED", actor=f.human(),
                                    basis=[content("s4", enlarged["rev"])],
                                    fields={"legacy": ["fixture:exact-scope-acceptance"]}), f.task)
            note = f.bind(finding(units=("s3",), note="independent held note"), f.task)
            req = f.integrating_request()
            req["records"] = [verdict, note]
            req["binding"] = f.task.binding(req)
            a = f.composed()
            trial = a.trial
            seen = []

            def observe(*args, **kwargs):
                self.assertIsNone(kwargs.get("frame", args[3] if len(args) > 3 else None),
                                  "an unapproved native exit reached Admission.trial")
                d = trial(*args, **kwargs)
                seen.append(d.s.view.structure.subj("u"))
                return d
            with patch.object(a, "trial", observe):
                got = a.admit(req)
            self.assertIn("STRUCT_MODE_MIXED", got.reasons)
            self.assertNotIn(verdict["id"], got.admitted)
            self.assertEqual(set(seen) | {"s3"}, {"s3"})
            s = f.state()
            self.assertEqual((s.view.structure.subj("u"), s.tenure("s4"), s.tenure("s3")), ("s3", 0, 0))
            self.assertIn(note["id"], got.admitted, "the independent never-lost record keeps its held-state outcome")


class Atomic(TestCase):
    """T17/T18; §19.1/§1.6/§19.4/§19.7, R5: all-or-none at k; changed scopes exclude old acceptances."""

    def test_t17_demoted_subject_root(self):
        """S = u demoted into T: tenure(u) None, ACC(u) empty, u routes to T; T's tenure starts at k."""
        with fixture(units(HOME="s1")) as f:
            text = f.manifest()
            s3 = '\n[[unit]]\nid = "s3"\nkind = "D3"\nrole = "composite"\nscope = [{ file = "other.txt" }]\n'
            demoted = text.replace(s3, '\n[[unit]]\nid = "s3"\nrole = "composite"\npart_of = "s4"\n'
                                       'subject = false\nscope = [{ file = "other.txt" }]\n').replace(
                'scope = [{ file = "fourth.txt" }]', 'scope = [{ file = "fourth.txt" }, { file = "other.txt" }]')
            self.assertNotEqual(demoted, text)
            witness = f.acceptance("s3")
            f.prepare_candidate("concurrent", {".ssds/manifest.toml": demoted})
            f.cutover(f.unit_rollback_record(unit="s3"))
            f.review()
            k = f.publish_change()
            d = f.derive()
            self.assertEqual((d.s.view.structure.subj("s3"), d.s.tenure("s3"), d.acceptances("s3")), ("s4", None, []))
            self.assertEqual((d.s.tenure("s4"), d.s.mode_spec("s4")), (k, LEGACY))
            self.assertIn(witness["id"], d.s.records)

    def test_t17_two_roots_all_or_none(self):
        """Two roots in one carrier, one without its approval: nothing moves (merit, X ends); with both approved,
        both move atomically at k."""
        for both in (False, True):
            with self.subTest(both=both), fixture(units(HOME="s3", Q="s3")) as f:
                f.move("concurrent", "s4", q="s4")
                f.acceptance("s3", frame=f.frame())
                f.cutover(f.unit_rollback_record())
                if both:
                    f.cutover(f.unit_rollback_record(unit="q"))
                f.review()
                if not both:
                    a = f.composed()
                    ref = f.ref()
                    got = a.admit(f.integrating_request())
                    self.assertEqual(got.decision, "REJECT")
                    self.assertIn("STRUCT_MODE_MIXED", got.reasons)
                    s = f.state()
                    self.assertEqual((f.ref(), s.view.structure.subj("u"), s.view.structure.subj("q")), (ref, "s3", "s3"))
                    continue
                k = f.integrate()
                s = f.state()
                self.assertEqual((s.view.structure.subj("u"), s.view.structure.subj("q")), ("s4", "s4"))
                self.assertEqual((s.tenure("s3"), s.tenure("s4")), (k, k))

    def test_t18_changed_scopes_exclude_old_acceptances_and_unrelated_stay(self):
        """T18; §19.1/§19.4/§19.7: S's old acceptance does not cover its residual scope and, with no frame witness
        recorded, S has a gap until a later admitted acceptance of its new triple counts in tenure k (the frame
        witness case is the next test); old exact T import with equal T bytes does not cover the enlarged triple; a
        fresh import citing the same evidence must accept the new exact triple; an unrelated subject's acceptance is
        preserved. This composition is schema 1, where A21 is not in force (R-3, SD-313), so the legacy gap is not
        declared P here; on schema-2 /4 it is (A21 term (1); the gate-bound legs below)."""
        with fixture(units(HOME="s3")) as f:
            old_t = f.acceptance("s4", legacy=True)
            unrelated = f.acceptance("s1", legacy=True)
            prior = f.acceptance("s3")
            f.exit_carrier()
            f.cutover(f.unit_rollback_record())
            f.review()
            k = f.integrate()
            d = f.derive()
            self.assertEqual(d.acceptances("s3"), [], "§19.4: S's old acceptance does not cover its residual scope")
            self.assertIn(prior["id"], d.s.records)
            self.assertEqual(d.acceptances("s4"), [])
            self.assertEqual(d.acceptances("s1"), [unrelated["id"]])
            self.assertEqual(open(f.product / "fourth.txt").read(), "fourth subject\n", "T's own bytes are equal")
            from ssds.ledger.read import with_id
            stale = with_id({**{key: v for key, v in old_t.items() if key != "id"}, "recorded_at": "2026-10-22T00:00:00Z"})
            f.by_human(stale)  # whatever the import owner decides, it accepts the old scope, not the enlarged one
            self.assertEqual(f.derive().acceptances("s4"), [])
            fresh = f.acceptance("s4", legacy=True)
            self.assertNotEqual(fresh["target"], old_t["target"])
            self.assertEqual(f.derive().acceptances("s4"), [fresh["id"]])
            residual = f.acceptance("s3")  # residual native S: its own ordinary native acceptance of the new triple
            self.assertEqual(f.derive().acceptances("s3"), [residual["id"]])
            self.assertEqual(f.derive().s.tenure("s3"), k)

    def test_t18_residual_frame_acceptance_binds_the_tenure_k_starts(self):
        """T18, review of cf56e0a6 B1 (the reviewer's prospective_probe.py adopted): Manual §7.5/§7.6 and the G2
        register's §7.6 ACCEPT (own enactment, same structure, basis at integration, first binding), 7b-iii-R5
        (residual native S needs its own new-triple acceptance under ordinary native rules). A human acceptance of
        S's new residual triple in the exit carrier's frame counts for the tenure k starts; S's old acceptance stays
        out; a LEGACY_ACCEPTANCE of T's enlarged triple declared in the same frame is not bound (T's import is fresh
        after k), and the fresh post-integration import counts. Nothing is seeded."""
        from ssds.derivation import State
        from ssds.derivation.frames import frame_at
        from ssds.derivation.support import native_continuation
        from ._fixtures import record
        from ._scenario import content
        with fixture(units(HOME="s3")) as f:
            prior = f.acceptance("s3")
            frame = f.exit_carrier()
            j = f.acceptance("s3", frame=frame)
            enlarged = {"subject": "s4", "scope_id": frame.view.scope_id("s4"), "rev": frame.view.rev("s4")}
            framed_import = record("LEGACY_ACCEPTANCE", target=enlarged, outcome="IMPORTED", actor=f.human(),
                                   basis=[content("s4", enlarged["rev"])], frame={"transformation": f.x},
                                   fields={"legacy": ["fixture:exact-scope-acceptance"]})
            self.assertIn(framed_import["id"], f.by_human(framed_import).admitted)
            original = f.frame()
            f.cutover(f.unit_rollback_record())
            f.review()
            final = f.frame()
            self.assertEqual((original.x.id, original.enactment, original.structure_delta),
                             (final.x.id, final.enactment, final.structure_delta))
            self.assertTrue(native_continuation(final, "s3"))
            self.assertFalse(native_continuation(final, "s4"), "LEGACY T is not a native continuation")
            self.assertEqual(Support(f.state()).frame_support(f.x).current(j["id"]), 2)
            self.assertEqual(f.derive().acceptances("s3"), [prior["id"]], "j does not act at the admitted head")
            k = f.integrate()
            d = f.derive()
            s = d.s
            self.assertEqual((s.view.structure.subj("u"), s.tenure("s3"), s.tenure("s4")), ("s4", k, k))
            self.assertEqual(j["target"], dict(zip(("subject", "scope_id", "rev"), s.subject_triple("s3"))))
            self.assertEqual(s.enactment(s.h.integrations[k].transformation), original.enactment)
            self.assertEqual(frame_at(s.h, k - 1, final.x, final.enactment).structure_delta, original.structure_delta)
            self.assertEqual([p for p in s.h.integrations if s.position_of(j["id"]) < p <= k], [k])
            self.assertEqual(d.current(j["id"]), 2)
            self.assertTrue(d.binds_tenure(j["id"], "s3", k))
            self.assertEqual(d.acceptances("s3"), [j["id"]], "§7.6: j binds the tenure k starts")
            self.assertEqual(Support(State(s.h, k - 1)).acceptances("s3"), [prior["id"]])
            self.assertFalse(d.binds_tenure(framed_import["id"], "s4", k))
            self.assertEqual(d.acceptances("s4"), [], "no pre-integration import covers the enlarged T")
            fresh = f.acceptance("s4", legacy=True)
            self.assertEqual(f.derive().acceptances("s4"), [fresh["id"]])
            self.assertEqual(f.derive().acceptances("s3"), [j["id"]], "j counted once, for tenure k")


class ResidualBindingScope(TestCase):
    """B1's predicate (review of cf56e0a6), at the shared owner ``Support.binds_tenure``: on /4 only a native
    ACCEPTANCE of a subject that stays NATIVE across k with its tenure restarting by scope/kind change (no promotion,
    restoration, cutover or native unit-cutover destination: ``native_continuation``) skips L8i's promotion-proof
    filter. Promotions still need their proof; /2 and /3 keep their frozen filter (7a-R1, SD-229)."""

    def test_promotion_without_its_proof_still_does_not_bind_on_4(self):
        """§19.4 (L8i proof): a /4 promotion's witness whose basis names the parent acceptance and release binds; a
        second witness of the same triple without them does not. p is no native continuation."""
        from ssds.derivation.support import native_continuation
        from ._rollback_fixture import Nested
        from ._scenario import on_record
        from .test_gate_lift_l8i_integration import NESTED, PROMOTED
        from ssds.ledger.read import CUTOVER_RULESET
        with fixture(Nested) as f:
            self.assertEqual(f.state().h.ruleset(f.state().n)["system"], CUTOVER_RULESET)
            parent = f.acceptance("s1", legacy=True)
            f.prepare_change("item", NESTED, PROMOTED)
            release = f.release("p")
            proved = f.acceptance("p", frame=f.frame(), basis=[*f.source_basis(parent), on_record(release, mode="identity")])
            bare = f.acceptance("p", frame=f.frame())
            self.assertFalse(native_continuation(f.frame(), "p"))
            f.review()
            k = f.publish_change()
            d = f.derive()
            self.assertEqual(d.s.tenure("p"), k)
            self.assertTrue(d.binds_tenure(proved["id"], "p", k))
            self.assertFalse(d.binds_tenure(bare["id"], "p", k), "a promotion witness without its proof does not bind")

    def test_cutover_subjects_and_native_destinations_are_no_continuation(self):
        """§19.5/7b-i/7b-ii: a whole-subject cutover subject and a native unit-cutover destination keep the
        cutover proof route (``starts_tenure``); the destination's source is not a native continuation either."""
        from ssds.derivation.support import native_continuation
        with fixture(units()) as f:
            f.prepare_candidate("cut", {"theory.md": "t\n"})
            f.cutover(f.cutover_record(subject="s2", **{"from": f.S2}))
            self.assertFalse(native_continuation(f.frame(), "s2"), "a whole-subject cutover")
            f.proposal(subject="s2")
            f.acceptance("s2", frame=f.frame())
            f.review()
            f.publish_change()
            f.proposal(subject=f.p_home)
            f.move("item", "s2")
            f.cutover(f.unit_cutover_record(f.state().mode_spec(f.p_home)))
            frame = f.frame()
            self.assertTrue(frame.starts_tenure("s2"))
            self.assertFalse(native_continuation(frame, "s2"), "a native unit-cutover destination")
            self.assertFalse(native_continuation(frame, "s1"), "a LEGACY source")

    def test_old_systems_keep_the_frozen_filter_and_4_binds(self):
        """7a-R1/SD-229: the same continuing NATIVE subject re-declared over unchanged bytes (its tenure restarts by
        scope id) with a frame acceptance of its new triple: /2 and /3 leave it unbound, as before; /4 binds it."""
        from ssds.derivation.support import native_continuation
        from ssds.ledger.read import CUTOVER_RULESET, L8KN_RULESET
        from .test_gate_lift_l8i_integration import UNGOVERNED as NONE, SignedCarrier
        old = '    scope = [{ prefix = "pkg/" }]\n    [[unit]]\n    id = "p"'
        new = '    scope = [{ file = "pkg/a.py" }, { prefix = "pkg/sub/" }]\n    [[unit]]\n    id = "p"'
        for system, binds in (("ssds-rules/2", False), (L8KN_RULESET, False), (CUTOVER_RULESET, True)):
            native = {"mode": "NATIVE", "ruleset": system}
            cls = type("Redeclared", (SignedCarrier,), {"SYSTEM": system,
                                                        "MODES": {"*": NONE, "plan.work": native, "s1": native}})
            with self.subTest(system=system), fixture(cls) as f:
                f.prepare_change("item", old, new)
                j = f.acceptance("s1", frame=f.frame())
                self.assertTrue(native_continuation(f.frame(), "s1"))
                f.review()
                k = f.publish_change()
                d = f.derive()
                self.assertEqual(d.s.tenure("s1"), k)
                self.assertEqual(d.binds_tenure(j["id"], "s1", k), binds)
                self.assertEqual(d.acceptances("s1"), [j["id"]] if binds else [])


class UnitReplay(TestCase):
    """T19-T22 unit halves; §21.6/§7.6, R8/R10: validated on k-1 and exact Y before the fold; cold/warm parity."""

    def trajectory(self, f):
        f.exit_carrier()
        p_c = f.cutover(f.unit_rollback_record())
        f.review()
        k = f.integrate()
        fresh = f.acceptance("s4", legacy=True)
        return p_c, k, fresh

    def test_t19_cold_warm_parity_across_record_integration_and_import(self):
        from ssds.derivation import State
        from ssds.derivation.history import History
        from ssds.derivation.rollback import origin
        from ssds.ledger.read import read_chain
        with fixture(units(HOME="s3")) as f:
            p_c, k, fresh = self.trajectory(f)
            chain = read_chain(f.ledger, "demo")
            cold = History(chain, f.trees, ancestry=f.graph, parents=f.admission.parents)

            def view(h):
                out = []
                for n in range(len(chain.entries)):
                    s = State(h, n)
                    st = s.view.structure
                    out.append((n, st.subj("u"), st.subj("p"), dict(s.mode_spec("s3")), dict(s.mode_spec("s4")),
                                s.tenure("s3"), s.tenure("s4"), getattr(origin(s, "p") if st.subj("p") == "s3" else None,
                                                                        "kind", None)))
                return out
            expected = view(cold)
            self.assertEqual(expected[k - 1][1:3], ("s3", "s3"))
            self.assertEqual(expected[k][1:3], ("s4", "s4"))
            for at in (p_c - 1, p_c, k - 1, k, len(chain.entries) - 1):
                with self.subTest(checkpoint=at):
                    warm = History(chain, f.trees, cold.checkpoint(at), ancestry=f.graph, parents=f.admission.parents)
                    self.assertEqual(view(warm), expected)
            fresh  # noqa: B018

    def test_t20_manufactured_exit_without_approval_and_bad_record_are_undecidable(self):
        """T20; R8: an integration that moves p out of NATIVE with its approval removed (renumbered, host-signed
        chain below Admission), and a re-signed record whose modes differ from the exact exit, are Undecidable at
        their own positions; the earlier prefix stays readable."""
        from copy import deepcopy
        from dataclasses import replace
        from ssds.derivation import State
        from ssds.derivation.history import History
        from ssds.derivation.publication import Undecidable
        from ssds.ledger.read import Chain, lifecycle_message, read_chain, with_id
        from ._fixtures import sshsig
        with fixture(units(HOME="s3")) as f:
            p_c, k, _ = self.trajectory(f)
            chain = read_chain(f.ledger, "demo")
            kept = [e for e in chain.entries[:k + 1] if e.position != p_c]
            renumbered = []
            for n, e in enumerate(kept):
                renumbered.append(replace(e, position=n, entry={**e.entry, "position": n}))
            bad = Chain("demo", tuple(renumbered))
            h = History(bad, f.trees)
            self.assertEqual(h.undecided[0], k - 1)
            self.assertRegex(h.undecided[1], "native unit exit.*STRUCT_MODE_MIXED")
            self.assertEqual(State(h, k - 2).view.structure.subj("u"), "s3")
            original = chain.entries[p_c]
            r = deepcopy(original.lifecycle)
            r["fields"]["to"] = {"mode": "LEGACY", "protocol": "other"}
            r["fields"]["baseline"]["protocol"] = "other"
            r = with_id({**r, "provenance": None})
            sig = sshsig(f.private, lifecycle_message("demo", p_c, original.entry["prev"], r))
            r = with_id({**r, "provenance": {"approval": {"actor": r["actor"], "signature": sig}}})
            forged = Chain("demo", (*chain.entries[:p_c], replace(original, entry={**original.entry, "lifecycle": r})))
            h = History(forged, f.trees)
            self.assertEqual(h.undecided[0], p_c)
            with self.assertRaises(Undecidable):
                State(h, p_c)


def gate_cell(f):
    """The gate-bound route: exit approval, the residual native S's gate decision through today's producer."""
    from .test_phase_g_7bi_consumers import admit_gate, gate_record
    f.exit_carrier()
    f.cutover(f.unit_rollback_record())
    f.review()
    gate = gate_record(f, f.result)  # standing on the revision assessment (§10.2)
    return gate, admit_gate(f, gate)


class GateBound(TestCase):
    """Gate-bound D1/D2 legs of T9/T17/T18; SD-265 and accepted detailing §8.
    The pre-activation schema-1 refusal remains a separate control. Native U now
    passes, but the structural carrier's legacy/manifest gates block integration."""

    def test_gate_companion_pins_todays_refusal(self):
        """Today's GATE_DECISION producer refuses the gate record SCHEMA_UNSUPPORTED (7b-0 slice 1, G18: per record,
        not request-wide; plan revision 213's M1 reconciliation); the gate is not admitted, the integration waits on
        gates and is rejected; nothing moves. The residual S's frame acceptance is current in the frame and S is a
        native continuation, so once a gate passes it binds by §7.6 (B1)."""
        from ssds.derivation.support import native_continuation
        from ._unit_rollback_fixture import gated
        for domain in ("D1", "D2"):
            with self.subTest(domain=domain), fixture(gated(domain)) as f:
                gate, got = gate_cell(f)
                self.assertEqual((got.decision, got.reasons), ("REJECT", ()))
                self.assertEqual(dict(got.refused).get(gate["id"]), ("SCHEMA_UNSUPPORTED",))
                self.assertNotIn(gate["id"], got.admitted)
                self.assertNotIn(gate["id"], f.state().records)
                self.assertIn("gates", f.due().unmet)
                self.assertTrue(native_continuation(f.frame(), "s3"))
                self.assertEqual(Support(f.state()).frame_support(f.x).current(f.residual["id"]), 2)
                held = f.head()  # this composition has no publisher: the admitted head is the integration's record
                got = f.composed().admit(f.integrating_request())
                self.assertEqual(got.decision, "REJECT")
                self.assertIn("OBLIGATION_PREDICATE_UNMET", got.reasons)
                self.assertIsNone(f.last().entry["admission"]["integrates"])
                s = f.state()
                self.assertEqual((f.head(), s.view.structure.subj("u"), s.tenure("s3"), s.tenure("s4")),
                                 (held, "s3", 0, 0))

    def positive(self, domain, *, wait_control=False):
        """Intended authorized exit/residual U/import/replay route under A19 (SD-297): the carrier item's gate on
        LEGACY s4 is derived and decided through the real producer (effect 2), the manifest owes no item gate
        (effect 3), and s4's validity rests on its own legacy import (effect 1). The wait control omits the LEGACY
        work gate, which still blocks.

        F-RP79B: the first iteration, reviewed but with no rollback record, is due (``integration_due`` skips the
        predicate trial on the no-record exit) and Admission refuses it on merit with STRUCT_MODE_MIXED alone (GL
        7b-iii/B9-G11; 7b-iii detailing R7): the carrier ends, a late record cannot name it, and the item takes a new
        iteration, which carries the record and integrates."""
        from ._unit_rollback_fixture import gated
        from ._gate_consumers import (schema_two, acceptance_task, checkpoint, replay, carrier_gate_wait,
                                      legacy_work_gate, lint_clean)
        from ._a18_fixture import Investigation
        from ._scenario import on_record
        from ssds.admission.checks import on_merits
        from ssds.derivation import P, T
        with fixture(schema_two(lint_clean(gated(domain)), 's3')) as f:
            self.assertTrue(f.w().issuable('plan.work.item'))
            old_t = f.acceptance('s4', legacy=True)
            f.exit_carrier(accept=False)
            f.review()
            first = f.x
            # A gate cannot authorize the exit: the real signed rollback record remains owed.
            self.assertEqual(f.due().unmet, ())
            got = f.composed().admit(f.integrating_request())
            self.assertEqual((got.decision, got.reasons), ('REJECT', ('STRUCT_MODE_MIXED',)))
            self.assertTrue(on_merits(got.reasons))
            self.assertEqual(f.last().entry['admission']['integrates'], first, 'a merit REJECT names X (F35; R107)')
            self.assertIsNone(f.w().items.of(f.o.id).pending, 'a merit refusal ends the carrier (I1 end 2)')
            self.assertEqual(f.due().unmet, ('pending',))
            before = len(f.entries())
            with self.assertRaisesRegex(EntryInvalid, "ENACTMENT_FRAME: the unit rollback's carrier is no longer"):
                f.cutover(f.unit_rollback_record())
            self.assertEqual(len(f.entries()), before)
            f.exit_carrier(accept=False)  # the item's new iteration
            self.assertNotEqual(f.x, first)
            f.cutover(f.unit_rollback_record())
            Investigation.reading(f, Investigation.request_reading(f))
            gate = f.admitted(f.decide())
            self.assertEqual(f.gate(), (T, 'DISCHARGED'))
            acceptance_task(f, 's3', frame=f.x)
            f.residual = f.acceptance('s3', frame=f.frame(), basis=[on_record(f.result['id'], mode='standing')])
            acceptance_task(f, 's3', frame=f.x, expected=False)
            f.review()
            if wait_control:
                carrier_gate_wait(f, ('s4',))
                return
            work = legacy_work_gate(f, 's4')
            self.assertEqual(f.due().unmet, ())
            saved = checkpoint(f)
            k = f.integrate()
            d = f.derive()
            self.assertEqual(d.s.view.structure.subj('u'), 's4')
            self.assertEqual((d.s.tenure('s3'), d.s.tenure('s4')), (k, k))
            self.assertEqual((d.acceptances('s3'), d.valid('s3')), ([f.residual['id']], T))
            self.assertTrue(d.binds_tenure(f.residual['id'], 's3', k))
            self.assertEqual(d.eligible_gate_decisions('s3', 'ordinary'), [gate['id']])
            self.assertEqual(d.acceptances('s4'), [], 'the old import does not cover enlarged T')
            # The work approval counts for the item, never for s4's validity: no fresh import yet, so s4 is only
            # provisional (A21 term (1), SD-313), never T.
            self.assertEqual(d.valid('s4'), P)
            fresh = f.acceptance('s4', legacy=True)
            self.assertNotEqual(fresh['target'], old_t['target'])
            after = f.derive()
            self.assertEqual(after.acceptances('s4'), [fresh['id']])
            self.assertEqual(after.valid('s4'), T, 'A19 effect 1: the exact current import makes LEGACY s4 valid')
            self.assertEqual(after.eligible_gate_decisions('s4', 'ordinary'), [work['id']])
            acceptance_task(f, 's3', expected=False)
            replay(f, ('s3', 's4'), (old_t['id'], f.residual['id'], fresh['id'], work['id']), saved)

    def test_native_gate_passes_but_structural_carrier_gates_remain_closed(self):
        """The native U never waives the item's gate on the carrier's LEGACY subject (A19 effect 3 keeps it)."""
        for domain in ('D1', 'D2'):
            with self.subTest(domain=domain):
                self.positive(domain, wait_control=True)

    def test_t9_t17_t18_d1_exit_through_a_passing_gate(self):
        self.positive('D1')

    def test_t9_t17_t18_d2_exit_through_a_passing_gate(self):
        self.positive('D2')


class OriginLimits(TestCase):
    """T11; S-25(c), §21.6, R4: proved genesis versus an undecidable origin; the current stay's entry decides."""

    def test_t11_returning_identity_is_undecidable_not_genesis(self):
        """p and u removed and re-declared inside NATIVE: their earlier identity makes the origin undecidable, which
        authorizes nothing (ENACTMENT_ROLLBACK); proved native genesis is the allowed control (T9)."""
        from ssds.derivation.rollback import origin
        from ._unit_rollback_fixture import layout
        with fixture(units(HOME="s3")) as f:
            text = f.manifest()
            full = layout("s3")
            absent = full[:full.index('\n[[unit]]\nid = "p"')]
            f.prepare_candidate("cut", {".ssds/manifest.toml": text.replace(full, absent)})
            f.review()
            f.publish_change()
            self.assertNotIn("p", f.state().view.structure.units)
            f.prepare_candidate("demote", {".ssds/manifest.toml": f.manifest().replace(absent, full)})
            f.review()
            f.publish_change()
            self.assertIsNone(origin(f.state(), "p"))
            f.exit_carrier()
            before = len(f.entries())
            with self.assertRaisesRegex(EntryInvalid, "ENACTMENT_ROLLBACK: the native origin of p is undecidable"):
                f.cutover(f.unit_rollback_record())
            self.assertEqual(len(f.entries()), before)

    def test_t11_the_current_stay_entry_decides(self):
        """p enters NATIVE (from LEGACY s1), rolls back to s4, then enters again from s4: its origin is the later
        entry, never the earlier stay (multi-stay query through real signed history; full re-cutover is 7b-iv's)."""
        from ssds.derivation.rollback import origin
        with fixture(units()) as f:
            f.s2_native()
            first = f.unit_in()
            f.exit_carrier()
            f.cutover(f.unit_rollback_record())
            f.review()
            f.integrate()
            self.assertEqual(f.state().view.structure.subj("p"), "s4")
            f.proposal(subject="s4")
            f.move("demote", "s2")
            f.cutover(f.unit_cutover_record(LEGACY))
            f.acceptance("s2", frame=f.frame())
            f.release("p")
            f.review()
            second = f.integrate()
            o = origin(f.state(), "p")
            self.assertEqual((o.entry, o.left, o.source), (second, "s4", LEGACY))
            self.assertLess(first, second)


class UnitPresentation(TestCase):
    def test_t22_t23_routing_journals_and_citation(self):
        """T22/T23 unit halves; §26.1, R1/R10: after the exit u routes to LEGACY s4; two journals change nothing;
        the inspector shows the unit approval's exact signed citation, never "verified"."""
        from ssds.derivation import Workflow
        from ssds.dispatcher.journal import Journal
        from ssds.interface.render import Renderer
        from ._rollback_fixture import BASELINE
        with fixture(units(HOME="s3")) as f:
            f.exit_carrier()
            p_c = f.cutover(f.unit_rollback_record())
            f.review()
            f.integrate()

            def value():
                s = f.state()
                return (s.view.structure.subj("u"), dict(s.mode_spec(s.view.structure.subj("u"))), tuple(sorted(s.records)),
                        tuple((o.id, o.kind) for o in Workflow(Support(s)).obligations))
            expected = value()
            self.assertEqual(expected[:2], ("s4", LEGACY))
            Journal(f.home, "demo").intent("t-exit-probe", "not-an-owner", f.last().position, f.last().digest)
            Journal(f.home, "other-fixture-journal").intent("unrelated", "x", 0, "sha256:" + "f" * 64)
            self.assertEqual(value(), expected)
            w = f.w()
            renderer = Renderer(w, {}, lambda *_: None)
            for o in w.obligations:
                if w.subject_of(o) == "s4":
                    self.assertEqual(renderer.governs(o)["mode"], "LEGACY")
            citation, = renderer.inspector()["rollbacks"]
            self.assertEqual((citation["unit"], citation["position"], citation["baseline"]), ("p", p_c, BASELINE))

    def test_t22_dispatcher_issues_the_residual_native_task_and_nothing_native_for_legacy_t(self):
        """T22 consumer leg; §26.1, R6/R10: after the exit the real Dispatcher (``ready``/``issuable``/``brief_for``/
        ``issue``) offers the residual native S's ACCEPT task governed NATIVE, with a brief, and no native task for
        the LEGACY destination or u (u routes to s4, LEGACY); T's route is a fresh legacy import, which counts."""
        from ssds.dispatcher import brief_for, issue
        from ssds.dispatcher.journal import Journal
        from ssds.dispatcher.schedule import issuable, ready
        from ssds.interface.render import Renderer
        from ssds.ledger.read import read_chain
        with fixture(units(HOME="s3")) as f:
            f.exit_carrier()
            f.cutover(f.unit_rollback_record())
            f.review()
            f.integrate()
            chain = read_chain(f.ledger, "demo")
            held = f.admission.qualification(chain)
            self.assertTrue(held.current)
            journal = Journal(f.home, "demo")
            tasks = ready(chain, f.trees, held, f.graph, f.admission.parents)
            allowed, _ = issuable(tasks, journal.open_tasks())
            w = f.w()
            renderer = Renderer(w, {}, lambda *_: None)
            by_id = {o.id: o for o in w.obligations}
            subjects = {w.subject_of(by_id[t.obligation_id]) for t in tasks}
            self.assertNotIn("s4", subjects, "no native duty routes to the LEGACY destination")
            self.assertEqual({o.kind for o in w.obligations if w.subject_of(o) in ("s4", "p", "u")}, set())
            task = next(t for t in allowed if t.kind == "ACCEPT" and w.subject_of(by_id[t.obligation_id]) == "s3")
            governs = renderer.governs(by_id[task.obligation_id])
            self.assertEqual(governs["mode"], "NATIVE")
            text = brief_for(chain, f.trees, held, task, "HARNESS", lambda *_: None, f.graph, f.admission.parents)
            self.assertTrue(text)
            issued = issue(journal, f.issuer, task, held, governs=governs, route="HARNESS", brief=text, workflow=w)
            self.assertEqual(issued.envelope["governs"]["mode"], "NATIVE")
            self.assertEqual(issued.envelope["obligation_id"], task.obligation_id)
            s = f.state()
            self.assertEqual((s.view.structure.subj("u"), dict(s.mode_spec("s4"))), ("s4", LEGACY))
            fresh = f.acceptance("s4", legacy=True)
            self.assertEqual(f.derive().acceptances("s4"), [fresh["id"]])
