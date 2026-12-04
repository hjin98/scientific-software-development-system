"""G07's remaining signed D1/D2 contrasts, bounded to slice 2b at 4151a86e.

Fixtures supply keys and input records; real prepare, signing, Admission, Runs,
Support and Workflow determine every gate result. No production owner is mocked.
"""
import json
from dataclasses import replace
from unittest import mock

from ssds.derivation import F, P, T
from ssds.ledger.read import with_id
from . import test_gate_slice2b as b
from ._fixtures import record
from ._scenario import attested, content, on_record
from .test_gate_lift_l8i_integration import AUTHOR_SLOTS


@b.without_inherited
class Native(b.Native):
    FOLLOWUPS = ('again',)

    def setUp(self):
        from . import test_gate_lift_l8i_integration as carrier
        original = carrier.author_block

        def block(*args, **kwargs):
            return original(*args, **kwargs).replace('authority = "D3"', f'authority = "{self.DOMAIN}"').replace(
                'slots = [', 'slots = ["revision_assessments", ')

        # The input plan's follow-up item must authorize the subject's real domain.
        with mock.patch.object(carrier, 'author_block', block):
            super().setUp()

    def refused_both(self, qualifying):
        for refs in (None, qualifying):
            with self.subTest(qualification='U' if refs is None else 'Q'):
                self.assertIn('OBLIGATION_REVIEW_OPEN', self.codes(self.decide(qualifying=refs)))

    def test_g07_missing_assessment_and_reject(self):
        self.assertEqual(self.gate_workflow().counting('s1'), [])
        self.refused_both([self.result['id']])
        self.admitted(self.decide('REJECT'))
        self.assertEqual(self.gate(), (F, 'REFUSED'))

    def test_g07_revoked_assessment_and_reject(self):
        result = self.cover()
        challenge = record('CHALLENGE', target={'record': result['id']}, actor=self.human(),
                           fields={'blocking': True, 'serious': False, 'inquiry': 'CONFIRMATORY'})
        self.assertIn(challenge['id'], self.send_human([challenge]).admitted)
        upheld = record('ADJUDICATION', target={'record': challenge['id']},
                        outcome='UPHELD', actor=self.human())
        self.assertIn(upheld['id'], self.send_human(attested(upheld)).admitted)
        w = self.gate_workflow()
        self.assertEqual(w.s.status1(result['id']), 'REVOKED')
        self.assertIn(result['id'], w.s.runs.assessment_records('s1', self.target()['rev']))
        self.assertEqual(w.counting('s1'), [])
        self.refused_both([result['id']])
        self.admitted(self.decide('REJECT'))

    def test_g07_blocked_assessment_reject_while_blocked(self):
        result = self.cover()
        challenge = record('CHALLENGE', target={'record': result['id']}, actor=self.human(),
                           fields={'blocking': True, 'serious': False, 'inquiry': 'EXPLORATORY'})
        self.assertIn(challenge['id'], self.send_human([challenge]).admitted)
        self.assertEqual(self.gate_workflow().counting('s1'), [])
        self.refused_both([result['id']])
        self.admitted(self.decide('REJECT'))
        self.assertTrue(self.gate_workflow().s.open(challenge['id']))

    def test_g07_cosubmitted_assessment_is_not_an_earlier_premise(self):
        _, issued, _ = self.dispatch()
        inv, objects = self.typed()
        result = self.revising_result(issued)
        result = with_id({**result, 'fields': {'slots': {
            **self.retained_slots(result['fields']['slots']), 'missing_records': inv}},
            'refs': [*result['refs'], self.fixture_ref]})
        shown = self.shown(qualifying=[self.result['id']])
        # The valid assessment and human decision share one signed HUMAN request.
        # The gate may not borrow the assessment from that request's trial state.
        for qualification in ('UNQUALIFIED', 'QUALIFIED'):
            gate = with_id({**shown['records'][0], 'fields': {
                'adequacy': 'ADEQUATE', 'qualification': qualification,
                **({'qualifying': [result['id']]} if qualification == 'QUALIFIED' else {})}})
            request = {**shown, 'records': [result, gate],
                       'objects': {**shown['objects'], **self.fixture_objects, **objects}}
            got = self.admit(self.sign(request, actor=self.human()))
            self.assertNotIn(gate['id'], got.admitted, got)
            self.assertIn(gate['id'], dict(got.refused), got)
            self.assertEqual(dict(got.refused)[result['id']], ('AUTH_ACTOR',))
            if qualification == 'UNQUALIFIED':
                self.assertEqual(dict(got.refused)[gate['id']],
                                 ('OBLIGATION_GATE_COVERAGE', 'OBLIGATION_REVIEW_OPEN'))
            else:
                self.assertEqual(dict(got.refused)[gate['id']], ('REF_RECORD',))
            self.assertNotIn(result['id'], self.gate_workflow().counting('s1'))
        # A separately issued authenticated task result supplies the positive control.
        got = self.admit(self.signed(issued, [result], extra={'objects': self.fixture_objects | objects}))
        self.assertIn(result['id'], got.admitted, got)
        self.assertEqual(self.gate_workflow().counting('s1'), [result['id']])
        self.admitted(self.decide(qualifying=[result['id']]))
        self.assertEqual(self.gate(), (P, 'OPEN'))

    def test_g07_wrong_run_same_revision_and_reject(self):
        old = self.cover()
        before = self.gate_workflow()
        triple, run = self.gate_target(), before.s.runs.rid('s1')
        inv, objects = self.typed()
        self.fixture_objects = {**self.fixture_objects, **objects}
        self.prepare_candidate('again', {'pkg/a.py': 'a = 2\n'},
                               {**AUTHOR_SLOTS, 'revision_assessments': {'none': 'NONE_MADE'},
                                'missing_records': inv})
        self.admission = replace(self.admission, lifecycle_kinds=frozenset({'MODE_TRANSITION'}))
        self.cutover()
        w = self.gate_workflow()
        self.assertEqual(self.gate_target(), triple)
        self.assertNotEqual(w.s.runs.rid('s1'), run)
        self.assertIn(old['id'], w.s.runs.assessment_records('s1', self.target()['rev']))
        self.assertFalse(w.s.runs.in_run(old['id'], 's1'))
        self.assertEqual(w.counting('s1'), [])
        self.refused_both([old['id']])
        self.admitted(self.decide('REJECT'))

    def test_g07_all_counting_results_are_required(self):
        _, issued, _ = self.dispatch()
        inv, objects = self.typed()
        first, _ = self.review_return(issued, inv, objects)
        challenge = record('CHALLENGE', target={'record': first['id']}, actor=self.human(),
                           fields={'blocking': True, 'serious': False, 'inquiry': 'EXPLORATORY'})
        self.assertIn(challenge['id'], self.send_human([challenge]).admitted)
        self.assertEqual(self.gate_workflow().counting('s1'), [])
        second = self.cover()
        withdrawal = record('WITHDRAWAL', target={'record': challenge['id']}, actor=self.human())
        self.assertIn(withdrawal['id'], self.send_human([withdrawal]).admitted)
        counting = self.gate_workflow().counting('s1')
        self.assertEqual(set(counting), {first['id'], second['id']})
        shown = self.shown(qualifying=[second['id']])
        core = json.loads(shown['objects'][shown['records'][0]['target']['core']])
        self.assertEqual({r['source_record'] for r in core['revision_assessments']['rows']}, set(counting))
        basis = shown['records'][0]['basis']
        for rid in counting:
            premise = on_record(rid, mode='standing')
            self.assertIn(premise, basis)
            self.assertEqual(self.codes(self.redecide(shown, basis=[e for e in basis if e != premise])),
                             ('BASIS_MINIMUM',))
        self.admitted(self.redecide(shown))
        self.assertEqual(self.gate(), (P, 'OPEN'))

    def test_g07_own_basis_staleness_does_not_remove_standing(self):
        premise = record('REVIEW', target=self.target(), outcome='PASS', actor=self.human(),
                         frame=self.frame_name(), basis=[content('s1', self.target()['rev'])])
        self.assertIn(premise['id'], self.send_human(attested(premise)).admitted)
        _, issued, _ = self.dispatch()
        original = self.revising_result

        def result_with_basis(task):
            return with_id({**original(task), 'basis': [on_record(premise['id'])]})

        # Fixture input construction only; no production method is replaced.
        self.revising_result = result_with_basis
        inv, objects = self.typed()
        result, _ = self.review_return(issued, inv, objects)
        challenge = record('CHALLENGE', target={'record': premise['id']}, actor=self.human(),
                           fields={'blocking': True, 'serious': False, 'inquiry': 'EXPLORATORY'})
        self.assertIn(challenge['id'], self.send_human([challenge]).admitted)
        w = self.gate_workflow()
        self.assertEqual(w.d.current(result['id']), F)
        self.assertEqual(w.d.base(result['id']), T)
        self.assertIn(result['id'], w.counting('s1'))
        decision = self.admitted(self.decide(qualifying=[result['id']]))
        self.assertIn(on_record(result['id'], mode='standing'), decision['basis'])
        self.assertEqual(self.gate(), (P, 'OPEN'))


class NativeD2(Native):
    DOMAIN = 'D2'
