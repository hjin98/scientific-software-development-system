"""The slice 2b readings SD-289 to SD-291 (detailing §12), on real signed records."""
from types import SimpleNamespace
from unittest import TestCase, mock

from ssds.derivation import missing_record_source
from ssds.derivation.frames import frame_state
from ssds.derivation.missing_records import MissingRecords, carries
from ssds.ledger.read import transformation_id, with_id
from ._fixtures import commit, git, record
from .test_admission_requests import stored
from .test_gate_source_schema2 import SchemaFixture, at_schema
from . import test_gate_source_clearance as clearance

ABSENT = 'sha256:' + 'd' * 64


class ExactWitness(clearance.ClearanceFixture):
    def test_n9_revising_review_witnesses_only_the_scope_it_was_issued_for(self):
        _, issued, _ = self.dispatch()
        inv, objects = self.typed(examined=[r['source'] for r in self.source()['sources']])
        result, _ = self.review_return(issued, inv, objects, outcome='BLOCKED')

        def witness(target):
            rows = missing_record_source(self.frame_workflow(), target)['witnesses']
            return next(w for w in rows if w['result'] == result['id'])
        self.assertEqual(witness(self.target())['reasons'], [])
        other = witness({**self.target(), 'scope_id': ABSENT})  # still a source there, by its subject and revision
        self.assertFalse(other['eligible'])
        self.assertIn('WRONG_TARGET', other['reasons'])
        self.assertEqual(other['exempt'], [])

    def test_n9_unit_report_stays_a_source(self):
        report = at_schema(record('BLOCKER', target={'units': ['s1']}, actor=self.human(),
                                  frame={'transformation': self.x}, fields={'materiality': 'ROUTINE'}))
        self.assertIn(report['id'], self.by_human(report).admitted)
        self.assertIn({'record': report['id']}, [r['source'] for r in self.source()['sources']])


class AcceptBoundWitness(clearance.ClearanceFixture):
    """A D3 subject owes no revising review: its reviewer's ACCEPT(T) task is the one bound to exactly T."""
    DOMAIN = 'D3'

    def extra_policy(self):
        return super().extra_policy().replace(f'acceptors = ["{self.human()}"]', 'acceptors = ["class:AGENT"]')

    def revising_result(self, issued):
        rec = super().revising_result(issued)
        rec['fields']['slots'].pop('revision_assessments', None)
        return with_id(rec)

    def covered(self, passing):
        _, issued, _ = self.dispatch(kind='ACCEPT')
        examined = [r['source'] for r in self.source()['sources']]
        own = {'obligation': issued.envelope['obligation_id']}
        inv, objects = self.typed(examined=examined + [own] * (own not in examined))
        result, _ = self.review_return(issued, inv, objects, passing=passing)
        source = self.source()
        return next(w for w in source['witnesses'] if w['result'] == result['id']), source['coverage']['state']

    def test_n9_accept_task_with_a_subject_review_witnesses_and_repeats(self):
        bare, state = self.covered(passing=False)
        self.assertEqual((bare['reasons'], state), (['WRONG_KIND'], 'UNKNOWN'))
        first, state = self.covered(passing=True)
        self.assertEqual((first['reasons'], state), ([], 'COMPLETE'))
        report = at_schema(record('FINDING', target={'units': ['s1']}, actor=self.human(),
                                  frame={'transformation': self.x}, fields={'materiality': 'ROUTINE'}))
        self.assertIn(report['id'], self.by_human(report).admitted)
        self.assertEqual(self.source()['coverage']['state'], 'PARTIAL')
        again, state = self.covered(passing=True)  # ACCEPT is unanswered, so its task is issued again
        self.assertEqual((again['reasons'], state), ([], 'COMPLETE'))


class ProspectiveLineage(TestCase):
    def test_n9_a_rename_only_the_frame_declares_carries_the_former_name(self):
        """White box: ``_predecessors`` alone, over structure doubles (Codex's W1 check P2-B2)."""

        def view(name, rev, former=()):
            return SimpleNamespace(structure=SimpleNamespace(units={name: SimpleNamespace(subject=True, renamed_from=former)}),
                                   scope_id=lambda _: 'scope', rev=lambda _: rev)
        old, new = view('old', 'r0'), view('new', 'r1', ('old',))
        s = SimpleNamespace(n=0, h=SimpleNamespace(view=lambda k: old), view=new, s0=SimpleNamespace(relations=[]))
        source = MissingRecords.__new__(MissingRecords)
        source.s, source.w = s, SimpleNamespace(s=s)
        source.target = {'subject': 'new', 'scope_id': 'scope', 'rev': 'r1'}
        self.assertEqual(source._predecessors(), [{'subject': 'old', 'scope_id': 'scope', 'rev': 'r0'}])


    def test_n4_a_submitted_frame_that_renames_the_gap_subject_carries_it(self):
        """White box: the admitted state alone relates nothing, though it once held the target's name."""
        def view(former):
            units = {'old': SimpleNamespace(renamed_from=()), 'new': SimpleNamespace(renamed_from=former)}
            return SimpleNamespace(structure=SimpleNamespace(units=units))
        history = SimpleNamespace(view=lambda k: view(()))

        def state(former):
            return SimpleNamespace(n=0, h=history, view=view(former), s0=SimpleNamespace(relations=[]),
                                   submissions={'x': 'task'})
        for former, expected in ((('old',), True), ((), False)):
            with mock.patch('ssds.derivation.frames.frame_state', return_value=state(former)):
                self.assertIs(carries(SimpleNamespace(s=state(())), {'old'}, 'new'), expected)


class HumanReferences(clearance.ClearanceFixture):
    send_human = clearance.HumanClearance.send_human
    answer = clearance.HumanClearance.answer

    def submit(self, root, content):
        """A real question about ``root`` at ``T``, then its signed answer carrying ``content``."""
        self.notes += 1
        asked = stored({'kind': 'MISSING_RECORD_QUESTION', 'version': 1, 'target': self.target(), 'gaps': [root]})
        question = with_id({**at_schema(record('HUMAN_QUESTION', target={'units': ['s1']}, actor=self.human(),
                                               fields={'materiality': 'ROUTINE'}, reason=['DECISION_NEEDED'])),
                            'refs': [{'store': 'LEDGER', 'digest': next(iter(asked)), 'media_type': 'application/json'}],
                            'provenance': {'attempt': self.notes}})
        self.assertIn(question['id'], self.send_human([question], asked).admitted)
        attention = next(o for o in self.w().of_kind('HUMAN_ATTENTION') if o.target.get('report') == question['id'])
        objects = stored(content)
        answer = at_schema(record('HUMAN_DECISION', target={'obligation': attention.id}, actor=self.human(),
                                  outcome='ANSWER', fields={'content_ref': {'digest': next(iter(objects))}}))
        attestation = at_schema(record('NON_AUTHORSHIP_ATTESTATION', target={'record': answer['id']},
                                       actor=self.human(), outcome='NOT_AUTHOR'))
        return answer, self.send_human([answer, attestation], objects)

    def content(self, *resolutions, **changes):
        return {'kind': 'MISSING_RECORD_DISPOSITION', 'version': 1, 'target': self.target(),
                'resolutions': list(resolutions), **changes}

    def test_n4_bad_references_are_refused_at_admission(self):
        root, _ = self.raise_root()
        second, _ = self.raise_root()
        value, _ = self.resolution(root, action='NOT_APPLICABLE')
        earlier = self.answer(second, self.resolution(second, action='NOT_APPLICABLE')[0])
        plan = dict(zip(('subject', 'scope_id', 'rev'), self.w().s.subject_triple('plan.work')))
        old = dict(zip(('subject', 'scope_id', 'rev'), self.w().s.subject_triple('s1')))
        for label, content, code in (
                ('evidence', self.content({**value, 'evidence': [ABSENT]}), 'REF_RECORD'),
                ('root', self.content({**value, 'gap': {**root, 'entry': 'none'}}), 'REF_RECORD'),
                ('replaced', self.content({**value, 'replaces': [{'answer': ABSENT, 'resolution': 'r'}]}), 'REF_RECORD'),
                ('other root', self.content({**value, 'replaces': [{'answer': earlier['id'], 'resolution': 'r'}]}),
                 'REF_TARGET'),
                ('own target', self.content({**value, 'target': old}), 'REF_TARGET'),
                ('other subject', self.content({**value, 'target': plan}, target=plan), 'REF_TARGET')):
            with self.subTest(label):
                answer, got = self.submit(root, content)
                self.assertEqual(dict(got.refused)[answer['id']], (code,))
        self.assertEqual(next(r for r in self.source()['roots'] if r['gap'] == root)['state'], 'OPEN')

    def test_n4_answers_that_miss_their_question_have_no_effect(self):
        root, _ = self.raise_root()
        unlisted, _ = self.raise_root()
        value, _ = self.resolution(root, action='NOT_APPLICABLE')
        old = dict(zip(('subject', 'scope_id', 'rev'), self.w().s.subject_triple('s1')))
        self.assertNotEqual(old, self.target())
        for label, content in (
                ('target', self.content({**value, 'target': old}, target=old)),
                ('unlisted root', self.content({**value, 'gap': unlisted})),
                ('version', self.content({**value, 'evidence': [ABSENT]}, version=2)),
                ('prose', {'note': 'the gap does not matter'})):
            with self.subTest(label):
                answer, got = self.submit(root, content)
                self.assertIn(answer['id'], got.admitted, got)
        source = self.source()
        self.assertEqual({r['state'] for r in source['roots']}, {'OPEN'})
        self.assertFalse([d for d in source['dispositions'] if d['effective']])


class SubmittedRename(SchemaFixture):
    """Codex's signed control (2b recheck): a rename only a submitted candidate declares."""

    def propose(self, root, target, frame='ADMITTED'):
        inv, objects = self.inventory()
        inv['resolutions'] = [{'id': 'r', 'gap': root, 'target': target, 'action': 'NOT_APPLICABLE',
                               'evidence': [root['result']], 'reason': inv['coverage']['basis'], 'replaces': []}]
        issued = self.issue()
        rec = at_schema(self.bind(record('TASK_RESULT', target={'task': issued.envelope['task_id']}, outcome='BLOCKED',
                                         frame=frame, fields={'slots': {'missing_records': inv}}), issued))
        return rec, self.signed(issued, [rec], extra={'objects': objects})

    def test_n4_submitted_rename_carries_the_gap_and_an_unrelated_target_is_refused(self):
        self.migrate()
        root, _ = self.add_root()
        git(self.product, 'checkout', '-q', '-b', 'rename')
        path = self.product / '.ssds/manifest.toml'
        text = path.read_text().replace('id = "guide"', 'id = "guide.next"\nrenamed_from = ["guide"]')
        path.write_text(text.replace('part_of = "guide"', 'part_of = "guide.next"'))
        candidate = commit(self.product, 'renamed candidate')
        git(self.product, 'checkout', '-q', '-')
        x = transformation_id(self.baseline, candidate)
        inv, objects = self.inventory()
        issued = self.issue()
        submission = at_schema(self.bind(record('TASK_RESULT', target={
            'task': issued.envelope['task_id'], 'candidate': candidate, 'base': self.baseline, 'transformation': x},
            outcome='BLOCKED', frame={'transformation': x}, fields={'slots': {'missing_records': inv}}), issued))
        self.assertIn(submission['id'], self.admit(self.signed(issued, [submission], extra={'objects': objects})).admitted)
        s = self.workflow().s
        new = dict(zip(('subject', 'scope_id', 'rev'), frame_state(s.h, s.n, x, s).subject_triple('guide.next')))
        rec, request = self.propose(root, new, {'transformation': x})
        self.assertIn(rec['id'], self.admit(request).admitted)
        rec, request = self.propose(root, self.triple('ssds.policy'))
        self.assertEqual(dict(self.admit(request).refused)[rec['id']], ('REF_TARGET',))


class VersionAndShape(SchemaFixture):
    def test_r1_version_refusal_keeps_an_independent_shape_error(self):
        self.migrate()

        def codes(version, **extra):
            rec = at_schema(self.as_human(record('FINDING', target={'units': ['guide']},
                                                 fields={'materiality': 'ROUTINE', **extra})), version)
            return dict(self.send(rec).refused)[rec['id']]
        self.assertEqual(codes(1), ('SCHEMA_UNSUPPORTED',))
        self.assertEqual(codes(2, unknown=1), ('SCHEMA_RECORD',))
        self.assertEqual(codes(1, unknown=1), ('SCHEMA_RECORD', 'SCHEMA_UNSUPPORTED'))
        self.assertEqual(codes(3, unknown=1), ('SCHEMA_UNSUPPORTED',))  # no grammar to judge it by
