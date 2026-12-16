"""S-24 signed scratch evidence for Q12 2b-13e (SD-221, SSDP 7.2.1)."""

import json
import os
import subprocess
import sys
from pathlib import Path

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

    def cli(self, *args):
        launcher = Path(__file__).resolve().parents[2] / "bin" / "ssds"
        env = {key: value for key, value in os.environ.items()
               if key != "PYTHONPATH" and not key.startswith(("GIT_", "SSDS_"))}
        env["SSDS_HOME"] = str(self.home.root)
        result = subprocess.run(
            [sys.executable, "-B", str(launcher), *args, "--ledger", "demo", "--repository", str(self.product)],
            env=env, cwd=self.root, capture_output=True, text=True, check=False, timeout=60,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return json.loads(result.stdout)

    def test_cli_reads_accepted_integration_without_intake(self):
        """The production status command reads the signed integration on a scratch ledger."""
        self.review()
        decision = self.submit(self.composed())
        self.assertEqual(decision.decision, "ACCEPT", decision)
        admitted = self.last()
        self.assertEqual(admitted.entry["admission"]["integrates"], self.x)
        refs = git(self.product, "for-each-ref", "--format=%(refname) %(objectname)")
        self.assertEqual(self.ref(), self.cand)

        status = self.cli("status")
        self.assertTrue(status["current_assertion"], status["assertion_withheld"])
        self.assertEqual(status["head"]["position"], admitted.position)
        read = self.cli("read", self.PATH)
        self.assertEqual((read["head"]["position"], read["answer"]["content"]), (admitted.position, self.TEXT))
        obligations = [(o.id, o.kind) for o in self.workflow().obligations]
        self.assertTrue(obligations, "the integrated history retains other duties")
        self.assertCountEqual([(o["id"], o["kind"]) for o in status["obligations"]], obligations)
        self.assertNotIn("INTAKE", [kind for _, kind in obligations])
        self.assertEqual(git(self.product, "for-each-ref", "--format=%(refname) %(objectname)"), refs)

    def test_observe_only_cli_absorbs_and_reports_the_foreign_commit(self):
        """The production observe-only command absorbs a scratch ref advance exactly once."""
        before = len(self.entries())
        git(self.product, "update-ref", INTEGRATION_REF, self.head())
        git(self.product, "update-ref", INTEGRATION_REF, self.cand, self.head())
        refs = git(self.product, "for-each-ref", "--format=%(refname) %(objectname)")
        serve = ("admission", "serve", "--observed-ref", INTEGRATION_REF.removeprefix("refs/heads/"))

        result = self.cli(*serve)
        self.assertEqual((result["obs"], result["absorbed"]), (self.cand, True))
        (entry,) = self.entries()[before:]
        self.assertEqual((entry.entry["entry_kind"], entry.entry["obs"]), ("ABSORPTION", self.cand))
        self.assertIsNone(entry.entry["absorption"]["fence"])
        self.assertEqual(result["position"], entry.position)
        status = self.cli("status")
        self.assertTrue(status["current_assertion"], status["assertion_withheld"])
        self.assertEqual(status["head"]["position"], entry.position)
        (obligation,) = [o for o in status["obligations"] if o["kind"] == "INTAKE"]
        self.assertEqual((obligation["target"], obligation["holder"]), ({"change": entry.digest}, "INVESTIGATOR"))
        self.assertFalse(self.cli(*serve)["absorbed"])
        self.assertEqual(len(self.entries()), before + 1)
        self.assertEqual(self.cli("status"), status)
        self.assertEqual(git(self.product, "for-each-ref", "--format=%(refname) %(objectname)"), refs)
