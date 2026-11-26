"""7b-iv slice 1, T7: a retained unit's round trip S(legacy) -> T(native) -> L(legacy) -> native destination.

Oracles: Manual §19.1/§19.4-§19.7, register revision-10 row 1; repaired 7b-ii-R2-R8 (unit geometry, approval
eligibility before attribution, release against the exact legacy source tenure, ENACTMENT_MISSING / ENACTMENT_RELEASE
non-merit waits) and 7b-iii-R4/R5 (native exit, origin from the current stay's genuine entry); 7b-iv-R4/R8. Every
crossing has its own signed record and carrier enactment through real Admission, Git publication and History.
"""
from unittest import TestCase

from ssds.admission.checks import on_merits
from ._rollback_fixture import fixture
from ._unit_rollback_fixture import Units
from .test_phase_g_7a_schema import LEGACY, NATIVE


class RoundTrip(Units):
    FOLLOWUPS = ("concurrent", "cut", "demote", "restore", "again")

    def first_stay(self):
        """s2 cut over (7b-i); p enters s2 from LEGACY s1 with s1's release (7b-ii); p exits to LEGACY s4 (7b-iii)."""
        self.s2_native()
        self.first_release = None
        self.proposal(subject="s1")
        self.move("item", "s2")
        self.cutover(self.unit_cutover_record(LEGACY))
        self.first_witness = self.acceptance("s2", frame=self.frame())
        self.first_release = self.release("p")
        self.review()
        k_in = self.integrate()
        self.exit_carrier("concurrent", "s4")
        self.cutover(self.unit_rollback_record())
        self.review()
        k_out = self.integrate()
        return k_in, k_out

    def second_entry(self, *, record=True, witness=True):
        """p's second crossing into NATIVE s2, from its actual legacy source s4, on a new carrier ``again``."""
        self.proposal(subject="s4")
        self.move("again", "s2")
        if record:
            self.cutover(self.unit_cutover_record(LEGACY))
        w = self.acceptance("s2", frame=self.frame()) if witness else None
        self.review()
        return w


class UnitRoundTrip(TestCase):
    def test_t7_second_entry_needs_l_release_and_its_own_t_acceptance(self):
        """R4/ii-R5/ii-R8: the final cutover uses the actual legacy source L=s4. s1's first release cannot be
        laundered into s4's tenure: ENACTMENT_RELEASE (non-merit), nothing moves. With s4's own release the entry
        integrates; T's enlarged triple counts only the new carrier's acceptance; p's origin is the new entry."""
        from ssds.derivation.rollback import origin
        with fixture(RoundTrip) as f:
            k_in, k_out = f.first_stay()
            s = f.state()
            self.assertEqual((s.view.structure.subj("u"), s.mode_spec("s4")), ("s4", LEGACY))
            self.assertEqual(f.p_home, "s4")
            w2 = f.second_entry()
            ref, head = f.ref(), f.head()
            got = f.composed().admit(f.integrating_request())
            self.assertEqual((got.decision, set(got.reasons)), ("REJECT", {"ENACTMENT_RELEASE"}), got)
            self.assertFalse(on_merits(set(got.reasons)))
            self.assertEqual((f.ref(), f.head(), f.state().view.structure.subj("u")), (ref, head, "s4"))
            f.release("p")
            k2 = f.integrate()
            d = f.derive()
            self.assertEqual((d.s.view.structure.subj("u"), d.s.mode_spec("s2"), d.s.mode_spec("s4")),
                             ("s2", NATIVE, LEGACY))
            self.assertEqual(d.s.tenure("s2"), k2)
            self.assertEqual(d.acceptances("s2"), [w2["id"]], "only the new carrier's own acceptance")
            self.assertFalse(d.binds_tenure(f.first_witness["id"], "s2", k2))
            o = origin(d.s, "p")
            self.assertEqual((o.kind, o.entry, o.source), ("UNIT_CUTOVER", k2, LEGACY), "the new stay's genuine entry")
            self.assertLess(k_in, k_out)
            self.assertLess(k_out, k2)

    def test_t7_legal_second_entry_without_a_record_waits_enactment_missing_only(self):
        """R8/ii-R8 (#69/P1): a legal crossing into NATIVE with no record -> exactly {ENACTMENT_MISSING}, non-merit;
        T's own missing acceptance gives no ENACTMENT_CUTOVER from T's preflight; nothing moves."""
        with fixture(RoundTrip) as f:
            f.first_stay()
            f.second_entry(record=False, witness=False)
            ref = f.ref()
            got = f.composed().admit(f.integrating_request())
            self.assertEqual((got.decision, set(got.reasons)), ("REJECT", {"ENACTMENT_MISSING"}), got)
            self.assertFalse(on_merits(set(got.reasons)))
            self.assertEqual((f.ref(), f.state().view.structure.subj("u")), (ref, "s4"))


def compromise(f, from_position):
    """A ``KEY_LIFECYCLE`` COMPROMISED cutoff of the fixture's human key through the real lifecycle Admission at the
    held head (``lifecycle``'s record and signature; the head, not the genesis baseline, after real integrations)."""
    from ._fixtures import record, sshsig
    rec = record("KEY_LIFECYCLE", target=None, actor=f.human(),
                 fields={"action": "COMPROMISED", "key": {"role": "HUMAN", "id": f.human(), "public_key": f.public},
                         "from_position": from_position})
    return f.admission.admit_lifecycle(rec, sshsig(f.private, f.admission.lifecycle_message(rec)), f.head())


class SecondRecordContinuity(TestCase):
    """T7's loss/compromise legs around the second unit record (R4/R8, ii-R7 ``_current_approval``, ii-T26, §23.6):
    approval eligibility (settled, base, cont, signer cutoff) precedes attribution. Here the second crossing's record
    is the last admitted record before the cutoff/loss, so nothing else that crossing needs is affected by it."""

    def entry_with_record_last(self, f):
        f.first_stay()
        f.proposal(subject="s4")
        f.move("again", "s2")
        w = f.acceptance("s2", frame=f.frame())
        f.review()
        f.release("p")
        p_c = f.cutover(f.unit_cutover_record(LEGACY))
        self.assertEqual(f.last().position, p_c)
        return w, p_c

    def test_t7_compromise_cutoff_at_the_second_record_waits_after_it_keeps_the_approval(self):
        """A cutoff at p_c makes the second record ineligible: exactly {ENACTMENT_MISSING}, non-merit, the carrier stays
        pending and nothing moves; a cutoff after p_c (a holder-only change after it) preserves the approval and the
        crossing integrates with the new carrier's own acceptance."""
        for after in (False, True):
            with self.subTest(after=after), fixture(RoundTrip) as f:
                w, p_c = self.entry_with_record_last(f)
                compromise(f, p_c + 1 if after else p_c)
                ref = f.ref()
                got = f.composed().admit(f.integrating_request())
                if not after:
                    self.assertEqual((got.decision, set(got.reasons)), ("REJECT", {"ENACTMENT_MISSING"}), got)
                    self.assertFalse(on_merits(set(got.reasons)))
                    self.assertEqual((f.ref(), f.state().view.structure.subj("u")), (ref, "s4"))
                    self.assertIsNotNone(f.w().items.of(f.o.id).pending, "a non-merit wait keeps the carrier")
                    continue
                self.assertEqual((got.decision, got.reasons), ("ACCEPT", ()), got)
                d = f.derive()
                self.assertEqual((d.s.view.structure.subj("u"), d.s.mode_spec("s2")), ("s2", NATIVE))
                self.assertEqual(d.acceptances("s2"), [w["id"]])

    def test_t7_loss_after_the_second_record_withholds_it_and_continuity_is_the_staged_boundary(self):
        """An admitted loss after p_c withholds the record (and the other pre-loss records the crossing reads), so the
        crossing waits ENACTMENT_MISSING among its unmet terms and nothing moves; the continuity attestation that
        could cure a loss (never a compromise) is refused SCHEMA_UNSUPPORTED today (its producer is staged, as ii-T26
        pins): the with-continuity leg's exact earlier boundary."""
        from ._fixtures import record
        from ._scenario import attested
        from .test_phase_g_7biii_subject import LossBoundary
        with fixture(RoundTrip) as f:
            w, p_c = self.entry_with_record_last(f)
            held = f.last()
            f.by_human(record("FINDING", target={"units": ["s2"]}, actor=f.human(), outcome="REPORTED",
                              fields={"note": "lost suffix"}))
            LossBoundary.lose_suffix(self, f, held)
            rec = f.state().records[next(r for r in f.state().of_kind("MODE_TRANSITION")
                                         if f.state().position_of(r) == p_c)]
            self.assertFalse(f.state().cont(rec.record["id"]), "no continuity across the admitted loss")
            self.assertIn("enactment", f.due().unmet)
            ref = f.ref()
            got = f.composed().admit(f.integrating_request())
            self.assertEqual(got.decision, "REJECT")
            self.assertIn("ENACTMENT_MISSING", got.reasons, got)
            self.assertNotIn("ENACTMENT_CUTOVER", got.reasons)
            self.assertEqual((f.ref(), f.state().view.structure.subj("u")), (ref, "s4"))
            loss_id, = f.state().of_kind("LEDGER_LOSS")
            continuity = record("CONTINUITY_ATTESTATION", target={"loss": loss_id}, actor=f.human(),
                                fields={"scope_form": "COMPLEMENT", "listed": [], "evidence": []})
            got = f.by_human(*attested(continuity))
            self.assertNotIn(continuity["id"], got.admitted)
            self.assertEqual(got.refused[0][1], ("SCHEMA_UNSUPPORTED",))
            w  # noqa: B018

    def test_t7_loss_between_the_crossings_meets_the_carrier_item_boundary(self):
        """A loss after the first stay and before the second crossing: the second record is refused ENACTMENT_FRAME at
        lifecycle admission, because the new carrier's destination item rests on a plan acceptance that precedes the
        loss without continuity (§23.6; T27's boundary); nothing is appended and u stays in s4."""
        from ssds.admission.request import EntryInvalid
        from ._fixtures import record
        from .test_phase_g_7biii_subject import LossBoundary
        with fixture(RoundTrip) as f:
            f.first_stay()
            held = f.last()
            f.by_human(record("FINDING", target={"units": ["s2"]}, actor=f.human(), outcome="REPORTED",
                              fields={"note": "lost suffix"}))
            LossBoundary.lose_suffix(self, f, held)
            f.proposal(subject="s4")
            f.move("again", "s2")
            before = len(f.entries())
            with self.assertRaisesRegex(EntryInvalid, "ENACTMENT_FRAME: the carrier needs its bound accepted"):
                f.cutover(f.unit_cutover_record(LEGACY))
            self.assertEqual(len(f.entries()), before)
            self.assertEqual(f.state().view.structure.subj("u"), "s4")


class NativeDestinationWitnesses(TestCase):
    """N4 (Codex review's two-witness native unit-entry discriminator): a native unit-cutover destination starts a
    tenure, so 7b-iii's ``native_continuation`` exemption does not apply and L8i's promotion proof binds only the
    witness preflight selects (support.binds_tenure). This pins the built selected-witness binding; it is a
    discriminator for the exemption's held-NATIVE and ``not starts_tenure`` guards, not a claim that D3 requires
    exactly one witness to bind."""

    def test_native_unit_destination_with_two_frame_acceptances_binds_the_selected_one(self):
        from ._recutover_fixture import Recut
        from ssds.derivation.support import native_continuation
        with fixture(Units) as f:
            f.s2_native()
            source = f.state().mode_spec(f.p_home)
            f.proposal(subject=f.p_home)
            f.move("item", "s2")
            f.cutover(f.unit_cutover_record(source))
            first = f.acceptance("s2", frame=f.frame())
            second = Recut.stamped_acceptance(f, "s2", "2026-11-07T00:00:00Z")
            self.assertNotEqual(first["id"], second["id"])
            self.assertEqual(first["target"], second["target"])
            frame = f.frame()
            f.release("p")
            f.review()
            k = f.integrate()
            d = f.derive()
            self.assertEqual(d.s.tenure("s2"), k)
            binds = (d.binds_tenure(first["id"], "s2", k), d.binds_tenure(second["id"], "s2", k))
            self.assertEqual(sum(binds), 1, "only preflight's selected witness binds the destination's tenure")
            self.assertEqual(d.acceptances("s2"), [(first, second)[binds.index(True)]["id"]])
            self.assertFalse(native_continuation(frame, "s2"), "a native destination starts a tenure")
