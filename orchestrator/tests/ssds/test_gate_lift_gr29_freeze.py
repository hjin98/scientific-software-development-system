"""F-GR29: signed Admission freezes a subject's mode, without changing old /3 replay.

Oracles: Manual §§1.6 (mode is signature; a change ends tenure), 5.3 (S1), 8.3 step 4,
19.4 (every signature change freezes); catalogue §8.3 step 4(b) includes overrides.
Replay compatibility is the explicit F-GR29 handoff constraint; old records remain interpreted as recorded.
"""

from contextlib import contextmanager
import unittest

from ssds.admission.request import EntryInvalid
from ssds.derivation import State, Support
from ssds.derivation.s3 import Consequences
from ssds.derivation.history import History
from ssds.derivation.state import triple_key
from ssds.ledger.read import read_chain, with_id

from . import test_gate_lift_l8k_subject_transition as fixture
from ._fixtures import entry, record, sshsig
from ._scenario import adjudication, attested, challenge, on_record
from .test_gate_lift_l8i_integration import LEGACY, NESTED, UNGOVERNED


DIRECTIONS = ((LEGACY, UNGOVERNED), (UNGOVERNED, LEGACY), (LEGACY, fixture.OTHER_LEGACY))
FROZEN_STATUSES = ("BLOCKED", "PROVISIONAL", "REVOKED")  # catalogue §8.3 step 4(b), not runtime FROZEN
#: PG12-Q Q13 I-1: the exact refusal (``admission/engine.py:admit_lifecycle``'s freeze line)
FROZEN_MESSAGE = 'the lifecycle record cannot be admitted: ["FREEZE_SOURCE: the subject\'s current triple is frozen"]'


@contextmanager
def signed_fixture(source=LEGACY):
    class SubjectFixture(fixture.WholeSubjectTransition):
        MODES = {**fixture.WholeSubjectTransition.MODES, "s1": source}

    f = SubjectFixture("runTest")
    try:
        f.setUp()
        f.set_ref()
        yield f
    finally:
        f.doCleanups()


def establish(f, desired, subject="s1"):
    """Actual signed requests establish S1 (§5.3); no status/Admission/History doubles."""
    triple = f.state().subject_triple(subject)
    ch = None
    if desired != "CLEAR":
        ch = challenge(dict(zip(("subject", "scope_id", "rev"), triple)), actor=f.human())
        got = f.by_human(ch)
        f.assertIn(ch["id"], got.admitted, got)
        if desired == "PROVISIONAL":
            override = record("RISK_OVERRIDE", target={"record": ch["id"]}, actor=f.human(),
                              fields={"continuation": {"subjects": [subject], "items": [], "kinds": []}})
            got = f.by_human(override)
            f.assertIn(override["id"], got.admitted, got)
        elif desired == "REVOKED":
            verdict = adjudication(ch["id"], "UPHELD", actor=f.human())
            got = f.by_human(*attested(verdict))
            f.assertIn(verdict["id"], got.admitted, got)
    f.assertEqual(f.state().status1(triple_key(*triple)), desired, "Manual §5.3 S1")
    return ch


def snapshot(f):
    state = f.state()
    return (tuple(e.digest for e in f.entries()), dict(state.mode_spec("s1")), state.tenure("s1"),
            state.subject_triple("s1"), f.head(), f.ref())


class SubjectFreeze(unittest.TestCase):
    def test_three_directions_times_three_frozen_statuses_refuse_without_mutation(self):
        """Manual §19.4 and catalogue §8.3 step 4(b): all nine changes refuse, even overridden."""
        for source, target in DIRECTIONS:
            for desired in FROZEN_STATUSES:
                with self.subTest(source=source, target=target, status=desired), signed_fixture(source) as f:
                    establish(f, desired)
                    release = f.release("s1") if source["mode"] == "LEGACY" else None
                    before = snapshot(f)  # §19.6: a release itself enacts nothing and does not unfreeze
                    with self.assertRaisesRegex(EntryInvalid, "FREEZE_SOURCE:") as caught:
                        f.transition("s1", target, release)
                    # PG12-Q Q13 I-1 (R198/L9b form): the token leads the one reason (the JOINT block runs only when
                    # no problem precedes it)
                    self.assertEqual(str(caught.exception), FROZEN_MESSAGE)
                    self.assertEqual(snapshot(f), before, "§19.4: no append, mode/tenure/triple/head/ref change")
                    self.assertEqual(f.state().status1(triple_key(*before[3])), desired, "§5.3: freeze still holds")

    def test_three_clear_directions_admit_and_end_tenure(self):
        """§19.1 permits otherwise legal non-NATIVE transitions; §1.6 ends tenure on mode change."""
        for source, target in DIRECTIONS:
            with self.subTest(source=source, target=target), signed_fixture(source) as f:
                establish(f, "CLEAR")
                release = f.release("s1") if source["mode"] == "LEGACY" else None
                before = snapshot(f)
                position = f.transition("s1", target, release)
                self.assertEqual(position, len(before[0]), "§8.3 step 9: one append")
                self.assertEqual(len(f.entries()), len(before[0]) + 1, "§8.3 step 9")
                self.assertEqual(dict(f.state().mode_spec("s1")), target, "§19.1 transition enacted")
                self.assertEqual(f.state().tenure("s1"), position, "§1.6 new tenure")
                self.assertNotEqual(f.state().tenure("s1"), before[2], "§1.6 ends old tenure")

    def test_resolved_challenges_allow_transition(self):
        """§5.3: withdrawal or DISMISSED closes the challenge; §19.4 freezes only unresolved/revoked."""
        for resolution in ("WITHDRAWAL", "DISMISSED"):
            with self.subTest(resolution=resolution), signed_fixture() as f:
                ch = establish(f, "BLOCKED")
                verdict = (record("WITHDRAWAL", target={"record": ch["id"]}, actor=f.human())
                           if resolution == "WITHDRAWAL" else adjudication(ch["id"], "DISMISSED", actor=f.human()))
                got = f.by_human(*attested(verdict))
                self.assertIn(verdict["id"], got.admitted, got)
                self.assertEqual(f.state().status1(triple_key(*f.state().subject_triple("s1"))), "CLEAR", "§5.3")
                release = f.release("s1")
                position = f.transition("s1", UNGOVERNED, release)
                self.assertEqual(dict(f.state().mode_spec("s1")), UNGOVERNED, "§19.1")
                self.assertEqual(f.state().tenure("s1"), position, "§1.6")

    def test_frozen_sibling_does_not_freeze_unrelated_subject(self):
        """§8.3 step 4(b) and §19.4 freeze the affected subject's exact triple, not every subject."""
        for desired in FROZEN_STATUSES:
            with self.subTest(status=desired), signed_fixture() as f:
                establish(f, desired, "design")
                release = f.release("s1")
                before = f.state()
                position = f.transition("s1", UNGOVERNED, release)
                after = f.state()
                self.assertEqual(dict(after.mode_spec("s1")), UNGOVERNED, "§19.1")
                self.assertEqual(after.tenure("s1"), position, "§1.6")
                self.assertEqual(after.status1(triple_key(*after.subject_triple("design"))), desired, "§5.3")
                self.assertEqual(after.tenure("design"), before.tenure("design"), "§1.6 unaffected sibling")

    def test_structural_signature_control_still_refuses(self):
        """§8.3 step 4(b), §19.4: the existing structural owner refuses the analogous scope change."""
        for desired in FROZEN_STATUSES:
            with self.subTest(status=desired), signed_fixture() as f:
                changed = NESTED.replace('scope = [{ prefix = "pkg/" }]',
                                         'scope = [{ file = "pkg/a.py" }, { prefix = "pkg/sub/" }]')
                f.prepare_change("item", NESTED, changed)
                f.review()
                establish(f, desired)
                self.assertIn("FREEZE_SOURCE", {finding.code for finding in f.frame().structural.findings}, "§19.4")
                before = f.head(), f.ref()
                got = f.composed().admit(f.integrating_request())
                self.assertEqual(got.decision, "REJECT", "§8.3 step 4(b)")
                self.assertIn("FREEZE_SOURCE", got.reasons, "§8.3 step 4(b)")
                self.assertEqual((f.head(), f.ref()), before, "§19.4: structural refusal cannot publish")

    def test_pre_repair_prefix_replays_cold_and_from_checkpoints(self):
        """F-GR29 replay constraint: old /3 frozen transitions stay readable and interpreted as recorded.

        Manufacture the historical suffix below Admission's decision layer, as history fixtures supply already
        appended entries. Unlike in-memory chain_of fixtures, use the real ledger writer and human/host signatures.
        No admission acceptance claim is made for this bypass, which is only old-prefix test data.
        """
        for source, target in DIRECTIONS:
            for desired in FROZEN_STATUSES:
                with self.subTest(source=source, target=target, status=desired), signed_fixture(source) as f:
                    establish(f, desired)
                    release = f.release("s1") if source["mode"] == "LEGACY" else None
                    held = f.state()
                    prior = held.h.checkpoint(held.n)
                    rec = record("MODE_TRANSITION", target=None, actor=f.human(),
                                 basis=[on_record(release, mode="identity")] if release else [],
                                 fields={"subject": "s1", "mode": target})
                    signature = sshsig(f.private, f.admission.lifecycle_message(rec))
                    signed = with_id({**rec, "provenance": {"approval": {"actor": f.human(), "signature": signature}}})
                    head = f.last()
                    body = entry("demo", head.position + 1, head.digest, f.admission.key,
                                 lifecycle=signed, obs=f.head())
                    body["incarnation_id"] = f.admission.incarnation_id
                    appended = f.admission.commit(body, head)
                    chain = read_chain(f.ledger, "demo")
                    self.assertIsNone(chain.halt, "historical fixture must authenticate through real Ledger Store")
                    cold = History(chain, f.trees, ancestry=f.admission.ancestry, parents=f.admission.parents)
                    # PG12-Q Q13 I-8 (F-GR29 replay constraint; §1.6): the whole derived state, not per projection
                    whole = Consequences(Support(State(cold, appended.position))).snapshot()
                    for checkpoint in (None, prior, cold.checkpoint(appended.position)):
                        history = History(chain, f.trees, checkpoint,
                                          ancestry=f.admission.ancestry, parents=f.admission.parents)
                        state = State(history, appended.position)
                        if checkpoint is not None:
                            self.assertEqual(Consequences(Support(state)).snapshot(), whole,
                                             "whole-state equality from a checkpoint and cold")
                        self.assertEqual(dict(state.mode_spec("s1")), target, "F-GR29: preserve recorded mode")
                        self.assertEqual(state.tenure("s1"), appended.position, "§1.6 recorded new tenure")
                        self.assertEqual(state.status1(triple_key(*held.subject_triple("s1"))), desired,
                                         "§1.6/§19.4: challenges survive tenure changes")
