"""L10 production pin (2b-13e, S-24/SD-221, governing SSDP 7.2.1)."""

from ssds.derivation.workflow import INVESTIGATOR

from ._fixtures import git
from .test_gate_lift_l7d import INTEGRATION_REF
from .test_gate_lift_l7e import Lifted
from .test_lint import item_block


class IntakeOrigin(Lifted):
    """Manual §§1.8 and 18.1 through signed scratch Admission and ledger replay."""

    PATH = "uncovered.md"
    TEXT = "# Uncovered\n"
    FILES_X = {PATH: TEXT}
    BLOCK = item_block(
        kind="DOCUMENT", write_scope='["ssds.unclassified"]', affected='["ssds.unclassified"]',
        o1_verifier='"REVIEW"', secondary="[]", dependencies="{}",
    )

    def test_an_accepted_integration_is_not_intake(self):
        """S-24 integration_adding_unowned_file_is_not_intake."""
        before = self.head()
        self.assertNotIn(self.PATH, self.workflow().s.view.unclassified_owned)
        self.review()
        decision = self.submit(self.composed())

        self.assertEqual((decision.decision, decision.reasons), ("ACCEPT", ()))
        entry = self.last().entry
        self.assertEqual(entry["entry_kind"], "ADMISSION")
        self.assertEqual(entry["admission"]["integrates"], self.x)
        self.assertEqual((self.head(), self.ref()), (self.cand, self.cand))
        self.assertNotEqual(self.head(), before)
        workflow = self.workflow()
        self.assertIn(self.PATH, workflow.s.view.unclassified_owned)
        self.assertTrue(workflow.s.view.governed(self.PATH))
        self.assertEqual(workflow.s.foreign_changes, ())
        self.assertFalse(workflow.of_kind("INTAKE"))

    def test_the_same_file_from_a_foreign_push_is_intake(self):
        """S-24 absorbed_unowned_file_is_a_flagged_foreign_change."""
        admission = self.composed()
        count = len(self.entries())
        request = self.human_request()
        git(self.product, "update-ref", INTEGRATION_REF, self.cand, self.head())
        decision = admission.admit(request)

        self.assertEqual((decision.decision, decision.reasons), ("ACCEPT", ()))
        absorbed, recorded = self.entries()[count:]
        self.assertEqual((absorbed.entry["entry_kind"], recorded.entry["entry_kind"]), ("ABSORPTION", "ADMISSION"))
        self.assertIsNone(recorded.entry["admission"]["integrates"])
        self.assertEqual((self.head(), self.ref()), (self.cand, self.cand))
        workflow = self.workflow()
        (change,) = workflow.s.foreign_changes
        self.assertEqual((change.absorption, change.paths, change.removed), (absorbed.digest, (self.PATH,), ()))
        self.assertEqual(workflow.s.uncovered(change), (self.PATH,))
        (obligation,) = workflow.of_kind("INTAKE")
        self.assertEqual((obligation.target, obligation.holder, obligation.params),
                         ({"change": absorbed.digest}, INVESTIGATOR, {}))
