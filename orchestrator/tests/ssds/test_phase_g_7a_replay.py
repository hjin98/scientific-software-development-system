"""T13: independent authenticated histories, checkpoint loss/resume, and real task validation."""
from dataclasses import replace
import shutil

from ssds.derivation import State, Support
from ssds.derivation.history import History
from ssds.dispatcher.journal import Journal
from ssds.ledger.read import with_id

from ._cutover4_dispatch_fixture import Cutover4DispatchFixture
from ._scenario import on_record


def normalized(w):
    """All governed obligation observables; no repr/id/object-cache comparison."""
    return [(o.id, o.kind, o.target_json, o.params_json, o.holder, o.plan,
             w.readiness(o).state, w.readiness(o).waiting_on, w.discharge(o)) for o in w.obligations]


class Replay(Cutover4DispatchFixture):
    def test_journals_cannot_change_obligations_runs_or_reference_verdicts(self):
        """T13; Manual §26.1, PG 362af9f N6, R6: the same signed prefix is sufficient.

        No journal is passed to derivation or Admission. Actual contradictory,
        empty and unreadable journal surfaces distinguish this from a seeded
        workflow or a helper-only task/envelope qualification.
        """
        self.prepare_assessed()
        cutover_position = self.cutover()
        task, issued, text = self.dispatch()
        self.assertIn(b"NATIVE: ruleset ssds-rules/4", text)
        result = self.revising_result(issued)
        request = self.signed(issued, [result])
        host = self.root / "other-host"
        shutil.copytree(self.home.root, host)
        other = replace(self.admission, home=type(self.home)(host))
        journal = Journal(other.home, "demo")
        journal.path.unlink()
        observed = self.head()  # recorded, held fixed for every validation
        snapshots = []
        own_chain = self.admission.chain()
        original = self.frame_workflow(History(own_chain, self.trees, ancestry=self.graph, parents=self.admission.parents))
        raw = self.admission.validate(request, own_chain, own_chain.entries, observed)
        verdicts = [(raw[0], raw[1], [r["id"] for r in raw[2]], raw[3].ok)]
        for state in ("empty", "contradictory", "unavailable"):
            if journal.path.exists():
                journal.path.unlink()
            if state == "contradictory":
                journal.intent(issued.envelope["task_id"], "contradictory-obligation", 0, "sha256:" + "a" * 64)
                journal.finished(issued.envelope["task_id"])
                journal.intent("journal-only-task", "journal-only-obligation", 0, "sha256:" + "b" * 64)
                journal.handed("journal-only-task")
            elif state == "unavailable":
                journal.path.mkdir(mode=0o700)
                with self.assertRaises((OSError, ValueError)):
                    journal.entries()
            try:
                # Separate readback and History instances, not two references to
                # one derived state. A checkpoint before c must replay c.
                chain = other.chain()
                self.assertEqual([e.digest for e in chain.entries], [e.digest for e in self.admission.chain().entries])
                fresh = History(chain, self.trees, ancestry=self.graph, parents=other.parents)
                checkpoints = (None, fresh.checkpoint(cutover_position - 1), fresh.checkpoint(cutover_position))
                for checkpoint in checkpoints:
                    h = History(chain, self.trees, checkpoint, ancestry=self.graph, parents=other.parents)
                    w = self.frame_workflow(h)
                    snapshots.append((normalized(w), w.s.runs.rid("s1"),
                                      w.s.runs.named(self.result["id"], "s1"), tuple(w.counting("s1"))))
                    raw = other.validate(request, chain, chain.entries, observed, Support(State(h)))
                    verdicts.append((raw[0], raw[1], [r["id"] for r in raw[2]], raw[3].ok))
            finally:
                if state == "unavailable":
                    journal.path.rmdir()
        self.assertEqual(snapshots[0][0], normalized(original))
        self.assertEqual(snapshots[0][1], original.s.runs.rid("s1"))
        self.assertTrue(all(v == snapshots[0] for v in snapshots))
        self.assertTrue(all(v == verdicts[0] for v in verdicts))
        self.assertEqual(verdicts[0], (set(), [], [result["id"]], True))
        got = self.admit(request)
        self.assertIn(result["id"], got.admitted, got)
        w = self.frame_workflow()
        self.assertEqual(w.counting("s1"), [result["id"]])
        c = w.conformance(result["id"])
        self.assertIsNotNone(c.bound, c.view())
        self.assertEqual(c.bound.kind, "REVIEW_REVISION")
        self.assertTrue(c.clean, c.view())
        accepted = self.acceptance("s1", frame=self.frame(), basis=[on_record(result["id"], mode="standing")])
        chain = self.admission.chain()
        cold = History(chain, self.trees, ancestry=self.graph, parents=self.admission.parents)
        before = self.frame_workflow(cold)
        for checkpoint in (None, cold.checkpoint(cutover_position), cold.checkpoint(len(chain.entries) - 2)):
            w = self.frame_workflow(History(chain, self.trees, checkpoint, ancestry=self.graph,
                                          parents=self.admission.parents))
            self.assertEqual(normalized(w), normalized(before))
            self.assertEqual(w.d.acceptances("s1"), [accepted["id"]])
            self.assertEqual(w.s.runs.named(result["id"], "s1"), before.s.runs.rid("s1"))

    def test_journal_only_record_identity_does_not_satisfy_a_reference(self):
        """T13; §26.1 and Admission step 2: journal membership never resolves REF_RECORD."""
        self.prepare_assessed()
        self.cutover()
        _, issued, _ = self.dispatch()
        journal = Journal(self.home, "demo")
        missing = "sha256:" + "d" * 64
        journal.intent(missing, missing, self.last().position, self.last().digest)
        journal.handed(missing)
        # A normal signed request references that exact journal-only identity.
        r = with_id({**self.revising_result(issued), "basis": [on_record(missing)]})
        chain = self.admission.chain()
        before = len(chain.entries)
        for _ in range(2):
            reasons, refused, *_ = self.admission.validate(self.signed(issued, [r]), chain, chain.entries, self.head())
            self.assertEqual(reasons, set())
            self.assertIn("REF_RECORD", dict(refused)[r["id"]])
        self.assertEqual(len(self.entries()), before)

    def test_no_revising_review_task_can_be_borrowed_from_before_the_record(self):
        """T9/T13; R6 table and §10.2: a later record cannot retroactively qualify an early task."""
        from ssds.derivation.runs import revising_review_id
        self.prepare_assessed()
        rev = self.frame().view.rev("s1")
        run = ("s1", "enactment:" + self.task.envelope["task_id"])
        early = self.issuer.issue(task_id="early-guessed-review", obligation_id=revising_review_id("s1", rev, run),
                                  role="REVIEWER", contract_revision={"system": "REVIEW_REVISION", "version": self.SYSTEM},
                                  governs={"mode": "NATIVE", "ruleset": self.SYSTEM}, route="HARNESS",
                                  issued_at_position=self.last().position)
        r = self.revising_result(early)
        got = self.admit(self.signed(early, [r]))
        self.assertIn("AUTH_ENVELOPE", got.reasons, got)
        self.assertNotIn(r["id"], got.admitted)
        self.cutover()
        got = self.admit(self.signed(early, [r]))
        self.assertIn("AUTH_ENVELOPE", got.reasons, got)
        self.assertNotIn(r["id"], got.admitted)
