"""A18 contrasts at the unchanged authorship and gap/disposition owners."""
from unittest import TestCase

from ssds.derivation import missing_record_source
from ._a18_fixture import Investigation
from . import test_gate_slice2b as fixtures


@fixtures.without_inherited
class Population(Investigation, fixtures.Repeatable):
    def test_a18_8_empty_investigator_resolutions_do_not_screen_carried_blockers(self):
        old = dict(zip(('subject', 'scope_id', 'rev'), self.w().s.subject_triple('s1')))
        root = self.gap('BLOCKER', old)
        self.reading(self.request_reading())
        source = self.source()
        row = next(r for r in source['roots'] if r['gap'] == root)
        self.assertEqual(row['applicability'], 'CARRY')
        self.assertNotEqual(source['coverage']['state'], 'COMPLETE')
        self.assertIn('OBLIGATION_GATE_COVERAGE', self.codes(self.decide()))

    def test_a18_8_complete_reading_does_not_resolve_conflicting_dispositions(self):
        root = self.gap('BLOCKER')
        self.answer(root, self.resolution(root)[0])
        self.answer(root, self.resolution(root, action='RECOVERED')[0])
        self.reading(self.request_reading())
        self.assertEqual(self.source()['coverage']['conflicts'], [root])
        self.assertEqual(self.codes(self.decide()),
                         ('OBLIGATION_GATE_COVERAGE', 'OBLIGATION_GATE_MISSING_RECORDS'))


class Tenure(TestCase):
    def test_a18_7_null_run_does_not_borrow_another_tenure(self):
        from dataclasses import replace
        from ._recutover_fixture import fixture, Recut
        from ._gate_decisions import SchemaTwo
        class Signed(SchemaTwo, Recut):
            def setUp(self):
                super().setUp()
                self.activate()
                self.admission = replace(self.admission, entry_policy=None)
        with fixture(Signed) as f:
            f.acceptance('s1', legacy=True)
            f.first()
            f.gate_frame = False
            q = Investigation.request_reading(f)
            original = f.w().coverage_requests.parsed[q['id']][0]
            self.assertIsNone(original.run)
            f.rollback()
            w = f.w()
            self.assertEqual(w._triple('s1'), original.target)
            self.assertFalse(original.applies(w.s))
            self.assertNotIn(original.obligation.id, {o.id for o in w.of_kind('INVESTIGATE')})


class Restore(TestCase):
    def test_a18_2_recorded_and_unrecorded_restores_preserve_all_content_authors(self):
        from ._recutover_fixture import fixture
        from ._gate_decisions import gated_recut
        from ._fixtures import commit
        kind = gated_recut('D1')
        kind.FOLLOWUPS = ('again', 'restore')
        with fixture(kind) as f:
            f.changed_cutover('item', {'pkg/a.py': 'a = 2\n'})
            f.covering_review()
            # The recorded producer, not the covering reviewer, owns the bytes.
            first = f.frame_workflow().d.j._makers(f.x)[0]
            f.admitted(f.decide())
            f.acceptance('s1', frame=f.frame(), basis=[{'mode': 'standing',
                'target': {'record': f.frame_workflow().counting('s1')[0]}, 'class': 'EXACT'}])
            f.review()
            f.publish_change()
            f.assessed_carrier('again', {'pkg/a.py': 'a = 3\n'})
            Investigation.reading(f, Investigation.request_reading(f))
            f.admitted(f.decide())
            f.acceptance('s1', frame=f.frame(), basis=[{'mode': 'standing',
                'target': {'record': f.result['id']}, 'class': 'EXACT'}])
            f.review()
            f.publish_change()
            f.assessed_carrier('restore', {'pkg/a.py': 'a = 2\n'})
            restorer = f.task.attestation['session']
            q = Investigation.request_reading(f)
            w = f.frame_workflow()
            o = next(o for o in w.of_kind('INVESTIGATE') if o.params['request'] == q['id'])
            facts = w.coverage_requests.reader(o, actor=None, lineage_class='ATTESTED_FRESH',
                                              lineage=['session:probe'])
            self.assertTrue({first, restorer} <= set(facts['authors']), facts)
            self.assertFalse(facts['unknown'], facts)
            self.assertTrue(facts['eligible'], facts)
            Investigation.reading(f, q)
            # A foreign absorption restores the same previously known bytes.
            (f.product / 'pkg/a.py').write_text('a = 2\n')
            moved = commit(f.product, 'unrecorded restore of known content')
            f.admission.admit(f.human_request(), moved)
            f.gate_frame = False
            q = Investigation.request_reading(f)
            w = f.w()
            o = next(o for o in w.of_kind('INVESTIGATE') if o.params['request'] == q['id'])
            facts = w.coverage_requests.reader(o, actor=None, lineage_class='ATTESTED_FRESH',
                                              lineage=['session:probe'])
            self.assertIn(first, facts['authors'])
            self.assertTrue(facts['unknown'], facts)
            result = Investigation.reading(f, q)
            witness = next(row for row in missing_record_source(f.w(), o.target)['witnesses']
                           if row['result'] == result['id'])
            self.assertTrue(witness['eligible'], witness)
