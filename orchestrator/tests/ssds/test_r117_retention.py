"""R117: result-admission retention and the real composed candidate reader (§21.2/§21.4).

All repositories, keys, refs and operator state are disposable. No installed ledger is used.
"""
from dataclasses import replace
from unittest import mock

from ssds.cli import Composition
from ssds.content import GitReadError, ancestry, read_tree
from ssds.derivation import Workflow, derive
from ssds.derivation.frames import frame_state
from ssds.derivation.reports import Reports
from ssds.interface.operations import Refused
from ssds.ledger.read import transformation_id

from ._fixtures import commit, git, init_repo, record
from . import test_gate_slice2b_readings as readings
from .test_gate_source_schema2 import at_schema


class Retention(readings.SubmittedRename):
    # The inherited signed reading is covered by its owning module.
    test_n4_submitted_rename_carries_the_gap_and_an_unrelated_target_is_refused = None

    def setUp(self):
        super().setUp()
        patch = mock.patch('ssds.cli.ssds_home', return_value=self.home.root)
        patch.start()
        self.addCleanup(patch.stop)
        self.composition = Composition('demo', self.product)
        self.trees = self.composition.trees
        self.admission = replace(self.admission, trees=self.trees, product=self.product)
        self.ledger = self.home.ledger_repository('demo')
        self.migrate()
        self.root_gap, _ = self.add_root()

    def submission(self, reject=False, revert_to=None):
        git(self.product, 'checkout', '-q', '-b', 'pending')
        if revert_to is None:
            path = self.product / '.ssds/manifest.toml'
            text = path.read_text().replace('id = "guide"', 'id = "guide.next"\nrenamed_from = ["guide"]')
            path.write_text(text.replace('part_of = "guide"', 'part_of = "guide.next"'))
        else:
            (self.product / 'guide.md').write_text(revert_to)
        candidate = commit(self.product, 'disposable pending candidate')
        git(self.product, 'checkout', '-q', '-')
        x = transformation_id(self.baseline, candidate)
        inv, objects = self.inventory()
        issued = self.issue()
        result = at_schema(self.bind(record('TASK_RESULT', target={
            'task': issued.envelope['task_id'], 'candidate': candidate, 'base': self.baseline, 'transformation': x},
            outcome='BLOCKED', frame={'transformation': x}, fields={'slots': {'missing_records': inv}}), issued))
        records = [result]
        if reject:
            records.append(at_schema(self.bind(record('FINDING', target={'units': ['absent']},
                fields={'materiality': 'ROUTINE'}), issued)))
        return result, self.signed(issued, records, extra={'objects': objects}), candidate, x

    def collect_product_candidate(self, candidate):
        git(self.product, 'gc', '--prune=now')
        read_tree(self.product, candidate)  # a live isolated ref survives GC
        git(self.product, 'branch', '-D', 'pending')
        git(self.product, 'reflog', 'expire', '--expire=now', '--all')
        git(self.product, 'gc', '--prune=now')
        with self.assertRaises(GitReadError):
            read_tree(self.product, candidate)

    def assert_replay(self, w, x):
        # Exercise recurrence's actual admission-time frame read as well as the current prospective frame.
        self.assertEqual(Reports(w).recurrence_identities(), [])
        s = frame_state(w.s.h, w.s.n, x, w.s)
        self.assertIn('guide.next', s.view.structure.units)
        self.assertEqual(s.frame.reverted, ())

    def retained_history(self):
        result, request, candidate, x = self.submission()
        before = [(e.entry_json, e.signature, e.commit) for e in self.entries()]
        got = self.admit(request)
        self.assertEqual(got.decision, 'ACCEPT', got)
        self.assertIn(result['id'], got.admitted, got)
        self.assertEqual([(e.entry_json, e.signature, e.commit) for e in self.entries()[:-1]], before)
        self.assertIn(candidate, self.entries()[-1].parents)
        self.assertTrue(ancestry(self.ledger)(candidate, self.entries()[-1].commit))
        self.assertEqual(read_tree(self.ledger, candidate).items(), read_tree(self.product, candidate).items())
        warm = self.workflow()
        self.assert_replay(warm, x)
        checkpoint = warm.s.h.checkpoint(warm.s.n)
        rec, unrelated = self.propose(self.root_gap, self.triple('ssds.policy'))
        self.collect_product_candidate(candidate)
        git(self.ledger, 'gc', '--prune=now')
        self.assert_replay(warm, x)
        self.assert_replay(Workflow(derive(self.admission.chain(), Composition('demo', self.product).trees)), x)
        self.assert_replay(Workflow(derive(self.admission.chain(), self.trees, checkpoint=checkpoint)), x)
        got = self.admit(unrelated)
        self.assertEqual(dict(got.refused)[rec['id']], ('REF_TARGET',))
        self.admission = replace(self.admission, trees=Composition('demo', self.product).trees)
        again = self.admit(unrelated)
        self.assertFalse(again.appended)
        self.assertEqual((got.decision, got.refused, got.position), (again.decision, again.refused, again.position))

    def test_admitted_candidate_survives_product_collection_cold_and_warm(self):
        self.retained_history()

    def test_retained_content_does_not_hide_a_wrong_product_repository(self):
        other = init_repo(self.root / 'unrelated')
        (other / 'other.txt').write_text('another product\n')
        commit(other, 'unrelated baseline')
        for repository in (self.root / 'absent', other):
            with self.subTest(repository=repository):
                composition = Composition('demo', repository)
                # Recovery's explicit retained reader still works without the product host (§22.4).
                self.assertEqual(composition.retained_trees(self.baseline).items(),
                                 read_tree(self.ledger, self.baseline).items())
                with self.assertRaisesRegex(Refused, 'cannot read ledger baseline'):
                    composition.trees(self.baseline)

    def test_rejected_request_does_not_retain_a_result_it_did_not_admit(self):
        result, request, candidate, _ = self.submission(reject=True)
        got = self.admit(request)
        self.assertEqual(got.decision, 'REJECT')
        self.assertNotIn(result['id'], got.admitted)
        with self.assertRaises(GitReadError):
            read_tree(self.ledger, candidate)

    def test_proven_revert_still_derives_recurrence_after_collection(self):
        path = self.product / 'guide.md'
        original = path.read_text()
        path.write_text(original + '\nIntegrated work.\n')
        head = commit(self.product, 'disposable observed work')
        self.admission.admit(self.human_request([]), head)
        self.baseline = head
        result, request, candidate, x = self.submission(revert_to=original)
        self.assertIn(result['id'], self.admit(request).admitted)
        expected = [o.target for o in Reports(self.workflow()).recurrence_identities()]
        self.assertIn({'recurrence': 'revert', 'transformation': x}, expected)
        self.collect_product_candidate(candidate)
        self.assertEqual([o.target for o in Reports(self.workflow()).recurrence_identities()], expected)

    def test_refused_submission_imports_no_candidate(self):
        result, request, candidate, _ = self.submission()
        request['binding'] = None
        got = self.admit(request)
        self.assertEqual(got.decision, 'REJECT')
        self.assertNotIn(result['id'], got.admitted)
        self.assertNotIn(candidate, self.entries()[-1].parents)
        with self.assertRaises(GitReadError):
            read_tree(self.ledger, candidate)

    def test_old_unretained_candidate_remains_readable_from_product(self):
        result, request, candidate, x = self.submission()
        retain = self.admission._retain
        # Seed the old omission at the persistence boundary only: all signatures and validation remain real.
        with mock.patch.object(self.admission, '_retain', side_effect=lambda cs: retain([c for c in cs if c != candidate])):
            self.assertIn(result['id'], self.admit(request).admitted)
        with self.assertRaises(GitReadError):
            read_tree(self.ledger, candidate)
        self.assert_replay(self.workflow(), x)
        rec, unrelated = self.propose(self.root_gap, self.triple('ssds.policy'))
        self.assertEqual(dict(self.admit(unrelated).refused)[rec['id']], ('REF_TARGET',))

    def test_missing_new_candidate_gets_a_recorded_reference_refusal(self):
        result, request, candidate, _ = self.submission()
        self.collect_product_candidate(candidate)
        got = self.admit(request)
        self.assertEqual(dict(got.refused)[result['id']], ('REF_TRANSFORMATION',))
        self.assertTrue(got.appended)
        self.assertEqual(self.entries()[-1].entry['admission']['decision'], 'REJECT')

    def test_old_candidate_loss_refuses_without_caching_proven_nonreversion(self):
        """Existing controlled exception only; recording the operational failure remains an owner question."""
        result, request, candidate, x = self.submission()
        retain = self.admission._retain
        with mock.patch.object(self.admission, '_retain', side_effect=lambda cs: retain([c for c in cs if c != candidate])):
            self.assertIn(result['id'], self.admit(request).admitted)
        _, unrelated = self.propose(self.root_gap, self.triple('ssds.policy'))
        head = self.entries()[-1].commit
        self.collect_product_candidate(candidate)
        # A command after the loss: a Composition answers from the trees it has already read (Phase G GR56's tree
        # memo, revision 98), so the command that notices the loss is a new one, as each CLI command is.
        self.composition = Composition('demo', self.product)
        self.trees = self.composition.trees
        self.admission = replace(self.admission, trees=self.trees)
        cold = self.workflow()
        for _ in range(2):
            with self.assertRaises(Refused):
                Reports(cold).recurrence_identities()
            self.assertEqual(cold.s.h.__dict__.get('_reverted_at_admission'), {})
            with self.assertRaises(Refused):
                self.admit(unrelated)
            self.assertEqual(self.entries()[-1].commit, head)
        self.assertIsNone(self.admission.chain().halt, 'the authenticated history itself is still readable')
