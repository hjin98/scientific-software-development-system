"""Known content authors survive an unknown merge or a partial foreign edit."""
from unittest import TestCase, mock

from ssds.admission.authenticate import lineage_closure, stored_attestations
from ssds.derivation import State, Support, Workflow, icommit_spec, missing_record_source, transformation_of
from ssds.derivation.frames import frame_state
from ssds.derivation.history import History
from ssds.derivation.missing_records import retained_objects
from ssds.dispatcher.effects import IntegrationCommitWriter
from ssds.dispatcher.journal import Journal
from ssds.dispatcher.schedule import NotIssuable
from ssds.ledger.read import transformation_id, with_id
from ._a18_fixture import Investigation
from ._fixtures import commit, record
from ._gate_decisions import gated_recut
from ._recutover_fixture import fixture
from .test_gate_lift_l8i_integration import AUTHOR_SLOTS


def signed_fixture(domain):
    class Signed(gated_recut(domain)):
        def bind(self, rec, issued, keep_id=False, keep_actor=False):
            bound = super().bind(rec, issued, keep_id, keep_actor)
            # The inherited fixture assumes no input sessions. These tests use
            # actual signed inputs, so declare their authenticated full closure.
            s = self.state()
            bindings = {(s.record(r).get('binding') or {}).get('envelope') for r in s.records}
            attestations = stored_attestations(retained_objects(s), bindings - {None})
            if issued.attestation:
                att = issued.attestation
                closure = lineage_closure(att['session'], att['input_sessions'], attestations)
                bound = with_id({**bound, 'binding': {**bound['binding'], 'lineage': closure}})
            return bound
    return Signed


def rebase(f):
    original = f.x
    moved = f.head()
    spec = icommit_spec(transformation_of(f.state(), original), moved, f.trees, '.ssds/manifest.toml', 'demo')
    f.assertEqual(spec.branch, 'merge')
    xp = transformation_id(moved, spec.commit)
    commit = IntegrationCommitWriter(f.product, governed_product=f.governed).write(spec, xp)
    declared = {'transformation': xp, 'base': moved, 'candidate': commit, 'adopts': [], 'rebases': original}
    report = record('FINDING', actor=f.human(), target={'units': ['s1']}, frame=declared,
                    fields={'materiality': 'ROUTINE'})
    f.assertIn(report['id'], f.by_human(report).admitted)
    f.x = xp


class ReaderHistory(TestCase):
    def assert_excluded(self, f, q, author):
        w = f.gate_workflow()
        o = next(o for o in w.of_kind('INVESTIGATE') if o.params['request'] == q['id'])
        facts = w.coverage_requests.reader(o, actor=None, lineage_class='ATTESTED_FRESH', lineage=[author])
        self.assertTrue(facts['unknown'], facts)
        h = w.s.h
        warm = History(h.chain, f.trees, h.checkpoint(h.last), ancestry=f.graph, parents=f.admission.parents)
        state = State(warm)
        cached = Workflow(Support(frame_state(warm, warm.last, f.x, state) if f.gate_frame else state))
        self.assertEqual(facts, cached.coverage_requests.reader(o, actor=None,
            lineage_class='ATTESTED_FRESH', lineage=[author]))
        # Retain a real continuation of the author, not just another actor id.
        continued = f.issuer.issue(task_id='author-continuation', obligation_id=f.task.envelope['obligation_id'],
            role=f.task.envelope['role'], contract_revision=f.task.envelope['contract_revision'],
            governs=f.task.envelope['governs'], route='HARNESS', issued_at_position=w.s.n,
            input_sessions=[author])
        report = f.bind(record('FINDING', target={'units': ['plan.work']},
                               fields={'materiality': 'ROUTINE'}), continued)
        got = f.admit(f.signed(continued, [report]))
        self.assertIn(report['id'], got.admitted, got)
        for session in (author, continued.attestation['session']):
            with self.subTest(session=session):
                w = f.gate_workflow()
                lineage = [author] if session == author else [session, author]
                facts = w.coverage_requests.reader(o, actor=None, lineage_class='ATTESTED_FRESH', lineage=lineage)
                self.assertIn(author, facts['authors'], facts)
                self.assertFalse(facts['eligible'], facts)
                with self.assertRaises(NotIssuable):
                    Investigation.reading(f, q, inputs=[session])
                result, got, _, _ = Investigation.reading(f, q, claim=False, expect=False,
                                                        inputs=[session], check_issue=False)
                self.assertIn('AUTH_ACTOR', dict(got.refused).get(result['id'], ()), got)
                self.assertEqual(f.gate_workflow().discharge(o), 'OPEN')

        # A separate reader can cover the target. Later signed evidence that a
        # known author's inputs included that reader removes witness force.
        result = Investigation.reading(f, q)
        w = f.gate_workflow()
        witness = next(row for row in missing_record_source(w, o.target)['witnesses']
                       if row['result'] == result['id'])
        self.assertTrue(witness['eligible'], witness)
        reader = result['binding']['lineage'][0]
        with mock.patch('ssds.dispatcher.issue.secrets.token_hex', return_value=author[8:]):
            conflict = f.issuer.issue(task_id='later-author-lineage', obligation_id=f.task.envelope['obligation_id'],
                role=f.task.envelope['role'], contract_revision=f.task.envelope['contract_revision'],
                governs=f.task.envelope['governs'], route='HARNESS', issued_at_position=w.s.n,
                input_sessions=[reader])
        report = f.bind(record('FINDING', target={'units': ['plan.work']},
                               fields={'materiality': 'ROUTINE'}), conflict)
        got = f.admit(f.signed(conflict, [report]))
        self.assertIn(report['id'], got.admitted, got)
        w = f.gate_workflow()
        witness = next(row for row in missing_record_source(w, o.target)['witnesses']
                       if row['result'] == result['id'])
        self.assertFalse(witness['eligible'], witness)
        self.assertIn('NO_ROUTE', witness['reasons'])
        self.assertEqual(witness['exempt'], [])
        self.assertEqual(w.discharge(o), 'OPEN')
        self.assertIn('OBLIGATION_GATE_COVERAGE', f.codes(f.decide()))

    def test_b1_clean_rebase_keeps_candidate_author_and_continuation_excluded(self):
        for domain in ('D1', 'D3'):
            with self.subTest(domain=domain), fixture(signed_fixture(domain)) as f:
                f.changed_cutover('item', {'pkg/a.py': 'a = 2\n'})
                author = f.task.attestation['session']
                moved = f.foreign_on(f.head(), 'pkg/b.py', 'b = 3\n')
                f.admission.admit(f.human_request(), moved)
                rebase(f)
                self.assert_excluded(f, Investigation.request_reading(f), author)

    def test_q1_partial_foreign_edit_keeps_earlier_author_and_continuation_excluded(self):
        for domain in ('D1', 'D3'):
            with self.subTest(domain=domain), fixture(signed_fixture(domain)) as f:
                f.changed_cutover('item', {'pkg/a.py': 'a = 2\n'})
                author = f.task.attestation['session']
                if domain == 'D1':
                    f.covering_review()
                else:
                    Investigation.reading(f, Investigation.request_reading(f))
                f.admitted(f.decide())
                basis = [{'mode': 'standing', 'target': {'record': f.frame_workflow().counting('s1')[0]},
                          'class': 'EXACT'}] if domain == 'D1' else []
                f.acceptance('s1', frame=f.frame(), basis=basis)
                f.review()
                f.publish_change()
                # Observe the published integration before the unrelated push;
                # this fixture's records-only Admission has no ancestry reader.
                f.admit(f.human_request())
                (f.product / 'pkg/b.py').write_text('b = 3\n')
                moved = commit(f.product, 'partial foreign edit')
                f.admission.admit(f.human_request(), moved)
                f.gate_frame = False
                self.assert_excluded(f, Investigation.request_reading(f), author)

    def test_rename_and_foreign_edit_keep_the_former_names_author_excluded(self):
        with fixture(signed_fixture('D1')) as f:
            f.changed_cutover('item', {'pkg/a.py': 'a = 2\n'})
            f.covering_review()
            author = f.task.attestation['session']
            f.admitted(f.decide())
            f.acceptance('s1', frame=f.frame(), basis=[{'mode': 'standing',
                'target': {'record': f.frame_workflow().counting('s1')[0]}, 'class': 'EXACT'}])
            f.review()
            f.publish_change()
            f.gate_frame = False
            Investigation.request_reading(f)
            manifest = f.trees(f.head())['.ssds/manifest.toml'].data.decode()
            renamed = manifest.replace('id = "s1"', 'id = "s9"\nrenamed_from = ["s1"]', 1) \
                .replace('part_of = "s1"', 'part_of = "s9"')
            f.o = next(i.obligation for i in f.w().items.all if i.unit == 'plan.work.again')
            f.task = f.issue_for(f.o)
            f.result, f.x = f.submission(f.task, {'.ssds/manifest.toml': renamed},
                                         slots={**AUTHOR_SLOTS, 'revision_assessments': {'none': 'NONE_MADE'}})
            f.result = f.bind({**f.result, 'outcome': 'BLOCKED'}, f.task)
            self.assertIn(f.result['id'], f.admit(f.signed(f.task, [f.result])).admitted)
            (f.product / 'pkg/b.py').write_text('b = 1\n')
            f.admission.admit(f.human_request(), commit(f.product, 'foreign edit'))
            f.SUBJECT, f.gate_frame = 's9', True
            q = Investigation.request_reading(f)
            w = f.frame_workflow()
            o = next(o for o in w.of_kind('INVESTIGATE') if o.params.get('request') == q['id'])
            for session, eligible in ((author, False), (f.task.attestation['session'], False), ('session:new', True)):
                with self.subTest(session=session):
                    facts = w.coverage_requests.reader(o, actor=None, lineage_class='ATTESTED_FRESH', lineage=[session])
                    self.assertTrue(facts['unknown'], facts)
                    self.assertEqual(facts['eligible'], eligible, facts)

    def test_fully_recorded_replacement_does_not_exclude_old_revision_author(self):
        with fixture(signed_fixture('D1')) as f:
            f.changed_cutover('item', {'pkg/a.py': 'a = 2\n'})
            old = f.task.attestation['session']
            f.covering_review()
            f.admitted(f.decide())
            f.acceptance('s1', frame=f.frame(), basis=[{'mode': 'standing',
                'target': {'record': f.frame_workflow().counting('s1')[0]}, 'class': 'EXACT'}])
            f.review()
            f.publish_change()
            f.assessed_carrier('again', {'pkg/a.py': 'a = 3\n'})
            q = Investigation.request_reading(f)
            w = f.gate_workflow()
            o = next(o for o in w.of_kind('INVESTIGATE') if o.params['request'] == q['id'])
            facts = w.coverage_requests.reader(o, actor=None, lineage_class='ATTESTED_FRESH', lineage=[old])
            self.assertFalse(facts['unknown'], facts)
            self.assertNotIn(old, facts['authors'], facts)
            self.assertIn(f.task.attestation['session'], facts['authors'], facts)
            self.assertTrue(facts['eligible'], facts)
            Investigation.reading(f, q, inputs=[old])

    def test_moved_head_reading_and_revising_review_share_frame_currency(self):
        with fixture(signed_fixture('D1')) as f:
            f.changed_cutover('item', {'pkg/a.py': 'a = 2\n'})
            moved = f.foreign_on(f.head(), 'pkg/b.py', 'b = 3\n')
            f.admission.admit(f.human_request(), moved)
            q = Investigation.request_reading(f)
            w = f.gate_workflow()
            o = next(o for o in w.of_kind('INVESTIGATE') if o.params['request'] == q['id'])
            self.assertEqual(w.readiness(o).state, 'READY')
            result, got, _, reading_task = Investigation.reading(f, q, claim=False, expect=False)
            self.assertIn('STALE_BASIS', dict(got.refused).get(result['id'], ()), got)
            Journal(f.home, 'demo').finished(reading_task.envelope['task_id'])
            _, issued, _ = f.dispatch()
            target = f.gate_target()['subject']
            review_result = f.revising_result(issued)
            review = f.bind(record('REVIEW', target=target, outcome='PASS', frame=f.frame_name(),
                basis=[{'mode': 'content', 'target': {'unit': 's1', 'rev': target['rev']}, 'class': 'EXACT'}]), issued)
            got = f.admit(f.signed(issued, [review_result, review]))
            self.assertIn('STALE_BASIS', dict(got.refused).get(review['id'], ()), got)
            rebase(f)
            Investigation.reading(f, q)
