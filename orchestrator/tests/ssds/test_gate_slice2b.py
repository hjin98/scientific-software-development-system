"""Slice 2b (detailing §5-§7, §12): both gate ACCEPT qualifications through real signed requests."""
import json
from dataclasses import replace
from unittest import mock

from ssds.admission import engine
from ssds.admission.checks import on_merits
from ssds.admission.request import AdmissionHalted, BoundaryRefused
from ssds.cli import Composition
from ssds.derivation import F, P, T, Workflow, derive, gate_exclusions, missing_record_source
from ssds.dispatcher import realize
from ssds.dispatcher.runner import Execution
from ssds.interface.render import Renderer
from ssds.ledger.qualification import Home
from ssds.ledger.read import human_key_id, with_id
from . import _fixtures
from . import test_gate_producer_slice1 as slice1
from . import test_gate_producer_slice1_trajectories as trajectories
from . import test_gate_source_clearance as clearance
from . import test_gate_source_schema2 as schema2
from . import test_phase_f_step9d_iii as runs
from . import test_phase_f_step9f_ii_iii as executor
from ._fixtures import commit, git, human_key, record, sshsig
from ._gate_decisions import Decisions
from ._scenario import attested, content, on_record
from .test_admission_requests import stored
from .test_gate_lift_l8i_integration import AUTHOR_SLOTS

ABSENT = 'sha256:' + 'd' * 64


def without_inherited(cls):
    """``cls`` reuses its bases' fixture; their cells run in their own classes."""
    for name in {n for base in cls.__mro__[1:] for n in vars(base) if n.startswith('test_')} - set(vars(cls)):
        setattr(cls, name, None)
    return cls


class GateFrame(Decisions, clearance.ClearanceFixture):
    """A gated subject's cutover frame whose author assessed no revision, so a covering review can be issued."""

    send_human = clearance.HumanClearance.send_human
    answer = clearance.HumanClearance.answer

    def peer(self):
        if not hasattr(self, 'private_b'):
            self.private_b, self.public_b = human_key(self.root, 'other-holder')
        return human_key_id(self.public_b)

    def extra_policy(self):
        text = super().extra_policy().replace('gate_holders = [', f'gate_holders = ["{self.peer()}", ')
        return text.replace(f'acceptors = ["{self.human()}"]', 'acceptors = ["class:AGENT"]') \
            if self.DOMAIN in ('D3', 'D4') else text

    def setUp(self):
        super().setUp()
        patch = mock.patch.object(_fixtures, 'RECORD_SCHEMA', 2)
        patch.start()
        self.addCleanup(patch.stop)

    def revising_result(self, issued):
        rec = super().revising_result(issued)
        if self.DOMAIN in ('D3', 'D4'):
            rec['fields']['slots'].pop('revision_assessments', None)
        return rec

    def cover(self, *, passing=True, **inventory):
        """The one task bound to exactly this triple examines every source, its result a coverage witness."""
        _, issued, _ = self.dispatch(kind='ACCEPT' if self.DOMAIN in ('D3', 'D4') else 'REVIEW_REVISION')
        examined = [r['source'] for r in self.source()['sources']]
        own = {'obligation': issued.envelope['obligation_id']}
        inv, objects = self.typed(examined=examined + [own] * (own not in examined), **inventory)
        result, self.covering_review = self.review_return(issued, inv, objects, passing=passing)
        return result

    def report(self, units=('s1',), frame=True, **kw):
        rec = record('FINDING', target={'units': list(units)}, actor=self.human(), fields={'materiality': 'ROUTINE'},
                     frame={'transformation': self.x} if frame else 'ADMITTED', **kw)
        self.assertIn(rec['id'], self.send_human([rec]).admitted)
        return rec


class Native(GateFrame):
    """G01, G04, G07, N4, R43-4 on D1; ``NativeD2`` repeats them on D2."""

    def accept_triple(self, result):
        return self.acceptance('s1', frame=self.frame(), basis=[on_record(result['id'], mode='standing')])

    def test_g01u_needs_the_revising_review_then_discharges(self):
        early = self.decide()
        self.assertIn('OBLIGATION_REVIEW_OPEN', self.codes(early))
        result = self.cover()
        self.assertEqual(self.source()['coverage']['state'], 'COMPLETE')
        decision = self.admitted(self.decide())
        self.assertIn(on_record(result['id'], mode='standing')['target'],
                      [e['target'] for e in decision['basis'] if e['mode'] == 'standing'])
        self.assertEqual(self.gate(), (T, 'DISCHARGED'))
        self.assertEqual(self.gate_workflow().d.valid('s1'), F, 'the acceptance is still owed')
        self.accept_triple(result)
        self.assertEqual((self.gate_workflow().d.valid('s1'), self.gate()), (T, (T, 'DISCHARGED')))

    def test_g01q_supports_provisionally_and_never_discharges(self):
        result = self.cover()
        decision = self.admitted(self.decide(qualifying=[result['id']]))
        self.assertEqual(self.gate(), (P, 'OPEN'))
        self.accept_triple(result)
        self.assertEqual((self.gate_workflow().d.valid('s1'), self.gate()), (P, (P, 'OPEN')))
        row, = self.gate_workflow().briefing.qualified_gates()
        self.assertEqual((row['record'], row['qualifying'], row['current']), (decision['id'], [result['id']], 'T'), 'the cap is the term\'s')

    def test_g07_a_blocked_assessment_stops_an_accept_and_not_a_reject(self):
        result = self.cover()
        challenge = record('CHALLENGE', target={'record': result['id']}, actor=self.human(),
                           fields={'blocking': True, 'serious': False, 'inquiry': 'EXPLORATORY'})
        self.assertIn(challenge['id'], self.send_human([challenge]).admitted)
        self.assertEqual(self.codes(self.decide(qualifying=[result['id']])), ('OBLIGATION_REVIEW_OPEN',))
        withdrawal = record('WITHDRAWAL', target={'record': challenge['id']}, actor=self.human())
        self.assertIn(withdrawal['id'], self.send_human([withdrawal]).admitted)
        shown = self.shown(qualifying=[result['id']])
        basis = [{**e, 'mode': 'identity'} if e['mode'] == 'standing' else e for e in shown['records'][0]['basis']]
        self.assertEqual(self.codes(self.redecide(shown, basis=basis)), ('BASIS_MINIMUM',))
        self.admitted(self.redecide(shown))
        self.admitted(self.decide('REJECT'))
        self.assertEqual(self.gate(), (F, 'REFUSED'))

    def test_w1_coverage_after_acceptance_needs_a_deliberate_request(self):
        """A18 preserves the pre-request refusal and supplies a separate explicit reading route."""
        self.accept_triple(self.cover())
        self.assertFalse(self.gate_workflow().of_kind('REVIEW_REVISION', 'ACCEPT'))
        self.assertEqual(self.codes(self.decide()), ('OBLIGATION_GATE_COVERAGE',))
        from ._a18_fixture import Investigation
        q = Investigation.request_reading(self)
        Investigation.reading(self, q)
        self.admitted(self.decide())
        self.assertEqual(self.gate(), (T, 'DISCHARGED'))


class NativeD2(Native):
    DOMAIN = 'D2'


class AuthorAssessed(GateFrame):
    """SC-7B0S2-W1, case 1: disclosed, failing closed."""

    def prepare_assessed(self, **kw):
        return super().prepare_assessed(**{**kw, 'assessment': 'exact'})

    def test_w1_an_author_assessed_revision_has_no_witness_without_a_request(self):
        # A18 changes the post-q route, qualified in test_a18_coverage; these
        # pre-q U-refusal and Q=P controls remain binding.
        self.assertEqual(self.gate_workflow().counting('s1'), [self.result['id']])
        self.assertFalse(self.gate_workflow().of_kind('REVIEW_REVISION'))
        self.assertEqual(self.codes(self.decide()), ('OBLIGATION_GATE_COVERAGE',))
        self.admitted(self.decide(qualifying=[self.result['id']]))
        self.assertEqual(self.gate(), (P, 'OPEN'))


class Repeatable(GateFrame):
    """D3: the reviewer's ACCEPT(T) task stays open, so coverage can be refreshed after each new source (§12.1)."""

    DOMAIN = 'D3'

    def peer_decides(self, *args, **kw):
        return self.decide(*args, actor=self.peer(), private=self.private_b, **kw)

    def gap(self, classification, target=None):
        inv, _ = self.typed()
        reason = inv['coverage']['basis']
        entry = {'id': 'gap', 'targets': [target or self.target()], 'class': classification, 'reason': reason,
                 'missing': {'expected': {'anchor': {'record': self.result['id']}, 'locator': reason, 'digest': None}},
                 'continuation': None}
        return {'result': self.cover(entries=[entry])['id'], 'entry': 'gap'}

    def test_g05_g09_qualification_cap_peer_and_authorized_supersession(self):
        shown = self.cover()
        mine = self.admitted(self.decide(qualifying=[shown['id']]))
        self.assertEqual(self.gate(), (P, 'OPEN'))
        self.cover()
        self.assertEqual(self.codes(self.peer_decides(supersedes=[mine['id']])), ('AUTH_SUPERSEDES',))
        self.admitted(self.peer_decides())
        self.assertEqual(self.gate(), (P, 'OPEN'), 'a peer lifts no qualification')
        self.cover()
        self.admitted(self.decide(supersedes=[mine['id']]))
        self.assertEqual(self.gate(), (T, 'DISCHARGED'))
        self.assertEqual(self.gate_workflow().briefing.qualified_gates(), [])

    def test_g09_a_standing_reject_vetoes_a_later_accept_admitted_as_data(self):
        self.cover()
        mine = self.admitted(self.decide())
        self.assertEqual(self.gate(), (T, 'DISCHARGED'))
        veto = self.admitted(self.peer_decides('REJECT'))
        self.assertEqual(self.gate(), (F, 'REFUSED'))
        self.cover()
        self.admitted(self.decide(supersedes=[mine['id']]))
        self.assertEqual(self.gate(), (F, 'REFUSED'))
        self.admitted(self.peer_decides('REJECT', supersedes=[veto['id']], adequacy='ADEQUATE'))
        self.assertEqual(self.gate(), (F, 'REFUSED'))

    def test_r43_1_a11_showing_drift_and_fresh_decisions(self):
        self.cover()
        old = self.shown()
        self.report(('plan.work',), frame=False)
        self.assertEqual(self.gate_workflow().s.n, json.loads(old['objects'][old['records'][0]['target']['core']])
                         ['context']['position'] + 1)
        drifting = self.shown()
        self.assertNotEqual(old['records'][0]['target']['core'], drifting['records'][0]['target']['core'])
        root = self.gap('BLOCKER')
        self.assertEqual(self.codes(self.redecide(old)), ('REF_GATE_SHOWING',))
        self.assertEqual(self.codes(self.redecide(old, basis=[])), ('BASIS_MINIMUM', 'REF_GATE_SHOWING'))
        self.assertIn(old['records'][0]['id'], self.gate_workflow().s.h.objects, 'the refused record is kept')
        fresh = self.decide()
        self.assertEqual(self.codes(fresh), ('OBLIGATION_GATE_MISSING_RECORDS',))
        self.assertEqual([r['gap'] for r in self.exclusions()['missing_records']], [root])
        self.admitted(self.decide(qualifying=[root['result']]))
        self.assertEqual(self.gate(), (P, 'OPEN'))

    def test_a11_an_unrelated_append_keeps_a_showing_and_a_later_gap_revokes_nothing(self):
        self.cover()
        old = self.shown()
        self.report(('plan.work',), frame=False)
        self.admitted(self.redecide(old))
        self.gap('BLOCKER')
        self.assertEqual(self.gate(), (T, 'DISCHARGED'))

    def test_a09_five_classes_reclassification_and_conflict(self):
        for cls in ('MATERIAL_UNCERTAINTY', 'BLOCKER', 'NON_MATERIAL_LIMITATION'):
            with self.subTest(cls):
                root = self.gap(cls)
                if cls == 'NON_MATERIAL_LIMITATION':
                    self.assertEqual(self.exclusions(), {})
                    self.answer(root, self.resolution(root, classification='BLOCKER')[0])
                    self.cover()
                self.assertEqual(self.codes(self.decide()), ('OBLIGATION_GATE_MISSING_RECORDS',))
                refused = self.exclusions()
                self.assertEqual([r['gap'] for r in refused['missing_records']], [root])
                replaces = [t for r in refused['missing_records'] for t in r['tips']]
                self.answer(root, self.resolution(root, replaces=replaces)[0])
                self.cover()
                self.assertEqual(self.exclusions(), {})
        self.gap('PROVISIONAL_CONTINUATION')
        self.gap('PROSPECTIVE_RETENTION_TRIGGER')
        self.admitted(self.decide())
        self.assertEqual(self.gate(), (T, 'DISCHARGED'))
        self.assertEqual({r['state'] for r in self.source()['roots']}, {'OPEN'})
        assert_replays(self)  # G14: gaps, human dispositions and the U decision

    def test_a09_carried_roots_are_screened_one_by_one(self):
        old = dict(zip(('subject', 'scope_id', 'rev'), self.w().s.subject_triple('s1')))
        self.assertNotEqual(old, self.target())
        first, second = self.gap('NON_MATERIAL_LIMITATION', old), self.gap('BLOCKER', old)
        self.cover()
        self.assertEqual(self.codes(self.decide()), ('OBLIGATION_GATE_COVERAGE',))
        screened = self.answer(first, self.resolution(first, classification='BLOCKER')[0])
        self.cover()
        self.assertEqual(self.codes(self.decide()), ('OBLIGATION_GATE_COVERAGE', 'OBLIGATION_GATE_MISSING_RECORDS'))
        self.answer(second, self.resolution(second, action='NOT_APPLICABLE')[0])
        self.cover()
        self.assertEqual(self.codes(self.decide()), ('OBLIGATION_GATE_MISSING_RECORDS',))
        self.answer(first, self.resolution(first, action='NOT_APPLICABLE', replaces=[
            {'answer': screened['id'], 'resolution': 'r'}])[0])
        self.cover()
        self.admitted(self.decide())
        self.assertEqual(self.gate(), (T, 'DISCHARGED'))

    def test_a09_conflict_and_coverage_are_separate_terms(self):
        self.assertEqual(self.codes(self.decide()), ('OBLIGATION_GATE_COVERAGE',))
        root = self.gap('BLOCKER')
        self.answer(root, self.resolution(root)[0])
        self.answer(root, self.resolution(root, action='RECOVERED')[0])
        self.cover()
        self.assertEqual(self.codes(self.decide()), ('OBLIGATION_GATE_COVERAGE', 'OBLIGATION_GATE_MISSING_RECORDS'))
        data = self.exclusions()
        self.assertEqual([r['gap'] for r in data['missing_records']], [root])
        self.assertEqual(data['coverage'][0]['coverage']['conflicts'], [root])


class Admitted(Decisions, schema2.SchemaFixture):
    """Q, REJECT and every refusal at the admitted head. ``guide``'s genesis author is unknown, so no agent can witness
    its coverage (§3.2) and U stays refused for coverage alone."""

    SUBJECT, gate_frame = 'guide', False
    w = schema2.SchemaFixture.workflow

    def holder_policy(self):
        return 'gate_holders = [' + ', '.join(f'"{h}"' for h in (self.human(), human_key_id(self.public_b))) + ']\n'

    def setUp(self):
        super().setUp()
        self.migrate()
        patch = mock.patch.object(_fixtures, 'RECORD_SCHEMA', 2)
        patch.start()
        self.addCleanup(patch.stop)
        self.finding = self.as_human(record('FINDING', target={'units': ['guide']}, fields={'materiality': 'ROUTINE'}))
        self.assertIn(self.finding['id'], self.send(self.finding).admitted)

    def q(self, **kw):
        return self.shown(qualifying=[self.finding['id']], **kw)

    def test_g01q_g04_g05_qualification_rules(self):
        self.assertEqual(self.codes(self.decide()), ('OBLIGATION_GATE_COVERAGE',))
        shown = self.q()
        fields = shown['records'][0]['fields']
        for label, change, code in (('inadequate', {'adequacy': 'INADEQUATE'}, 'SCHEMA_RECORD'),
                                    ('empty', {'qualifying': []}, 'SCHEMA_RECORD'),
                                    ('unknown', {'qualifying': [ABSENT]}, 'REF_RECORD')):
            with self.subTest(label):
                self.assertEqual(self.codes(self.redecide(shown, fields={**fields, **change})), (code,))
        later = self.as_human(record('FINDING', target={'units': ['ssds.policy']}, fields={'materiality': 'ROUTINE'}))
        rec = with_id({**shown['records'][0], 'fields': {**fields, 'qualifying': [later['id']]}})
        together = self.admit(self.sign({**shown, 'records': [later, rec]}))
        self.assertEqual(dict(together.refused)[rec['id']], ('REF_RECORD',), 'a co-submitted record was not shown')
        self.assertIn(later['id'], self.workflow().s.records, 'the valid report survives')
        unshown = self.redecide(shown, fields={**fields, 'qualifying': [later['id']]})
        self.assertIn('REF_RECORD', self.codes(unshown))
        self.admitted(self.redecide(shown))
        self.assertEqual(self.gate(), (P, 'OPEN'))

    def test_g02_g12_targets_and_cores(self):
        shown = self.q()
        rec = shown['records'][0]
        target, core = rec['target'], json.loads(shown['objects'][rec['target']['core']])
        for label, change, code in (('gate', {'gate': 'absent'}, 'REF_TARGET'),
                                    ('revision', {'subject': {**target['subject'], 'rev': ABSENT}}, 'REF_TARGET'),
                                    ('core', {'core': ABSENT}, 'REF_OBJECT')):
            with self.subTest(label):
                self.assertIn(code, self.codes(self.redecide(shown, target={**target, **change})))
        altered = dict(core, disclosures={**core['disclosures'], 'rows': []})
        for label, value, code in (('omitted rows', altered, 'REF_OBJECT'), ('opaque', {'present': 'no core'}, 'REF_OBJECT'),
                                   ('format', {**core, 'format': 'ssds-gate-core/2'}, 'SCHEMA_UNSUPPORTED'),
                                   ('preview', self.showing(), 'SCHEMA_UNSUPPORTED')):
            with self.subTest(label):
                objects = stored(value)
                changed = {**target, 'core': next(iter(objects))}
                self.assertEqual(self.codes(self.redecide(shown, target=changed, objects=objects)), (code,))
                refuse = with_id({**self.unsigned('REJECT'), 'target': changed})
                if label == 'preview':
                    self.assertIn(refuse['id'], self.send(refuse, objects=objects).admitted)

    def test_g03_holders_and_signatures(self):
        stranger = self.q()
        self.assertIn('AUTH_ENVELOPE', self.admit(self.sign(stranger, self.private_b)).reasons)
        machine = with_id({**stranger['records'][0], 'actor_class': 'MACHINERY', 'actor': 'machinery:gate'})
        self.assertNotIn(machine['id'], self.admit(self.sign({**stranger, 'records': [machine]}, actor=self.human())).admitted)
        self.assertNotIn(machine['id'], self.workflow().s.records)

    def test_a12_an_old_version_core_pending_at_the_upgrade_is_refused(self):
        with mock.patch('ssds.derivation.history.DERIVATION_VERSION', 'ssds-derivation/26'):
            old = self.q()
            admitted = self.admitted(self.redecide(self.shown('REJECT')))
        self.assertEqual(self.codes(self.redecide(old)), ('REF_OBJECT',))
        self.assertEqual(json.loads(self.workflow().s.h.objects[admitted['target']['core']])['context']['system'],
                         'ssds-derivation/26', 'an admitted old core keeps its bytes')
        self.admitted(self.redecide(self.q()))

    def test_g06_basis_minimum(self):
        shown = self.q()
        rec = shown['records'][0]
        for entry in (rec['basis'][0], rec['basis'][-1]):
            self.assertEqual(self.codes(self.redecide(shown, basis=[e for e in rec['basis'] if e != entry])),
                             ('BASIS_MINIMUM',))
        refuse = with_id({**self.unsigned('REJECT'), 'target': rec['target']})
        self.assertIn(refuse['id'], self.send(refuse, objects=shown['objects']).admitted, 'a REJECT owes no minimum')

    def test_g06_a_failed_reliance_is_stale_and_identity_history_is_not(self):
        old = self.workflow().s.view.rev('code')
        (self.product / 'src/tool.py').write_text('changed = 1\n')
        self.admission = replace(self.admission, product=self.product)
        self.baseline = commit(self.product, 'a relied-on unit moves')
        self.admission.admit(self.human_request([]), self.baseline)
        shown = self.q()
        relied = {'mode': 'content', 'target': {'unit': 'code', 'rev': old}, 'class': 'EXACT'}
        self.assertEqual(self.codes(self.redecide(shown, basis=[*shown['records'][0]['basis'], relied])), ('STALE_BASIS',))
        self.admitted(self.redecide(shown))

    def test_g10_a_qualified_decision_discharges_no_claim(self):
        shown = self.q()
        gate, = self.workflow().of_kind('GATE')
        got = self.admit(self.sign({**shown, 'claims': [gate.id]}))
        self.assertEqual((got.decision, got.reasons), ('REJECT', ('OBLIGATION_PREDICATE_UNMET',)))
        self.admitted(self.redecide(shown))

    def test_w1_content_of_unknown_authors_has_no_review_witness_without_a_request(self):
        """A18 leaves judgment independence unchanged: this review is no witness.
        The explicit request/eligible-reader positive is in test_a18_coverage."""
        issued = self.issue()
        inventory, objects = self.inventory()
        own = {'obligation': issued.envelope['obligation_id']}
        found = [r['source'] for r in missing_record_source(self.workflow(), self.triple())['sources']]
        inventory['coverage']['examined'] = found + [own] * (own not in found)
        result = self.bind(record('TASK_RESULT', target={'task': issued.envelope['task_id']}, outcome='COMPLETE', fields={
            'slots': {'claims': {'none': 'NONE_FOUND'}, 'findings': {'none': 'NONE_FOUND'}, 'missing_records': inventory}}), issued)
        review = self.bind(record('REVIEW', target=self.triple(), outcome='PASS', basis=[
            {'mode': 'content', 'target': {'unit': 'guide', 'rev': self.triple()['rev']}, 'class': 'EXACT'}]), issued)
        got = self.admit(self.signed(issued, [result, review], extra={'objects': objects}))
        self.assertIn(result['id'], got.admitted, got)
        row, = missing_record_source(self.workflow(), self.triple())['witnesses']
        self.assertIn('NONINDEPENDENT_SUBJECT', row['reasons'])
        self.assertEqual(self.codes(self.decide()), ('OBLIGATION_GATE_COVERAGE',))

    def test_g13_prepared_submitted_interrupted_and_retried(self):
        rec, = self.q()['records']
        self.assertIn('ssds-gate-core/1', self.summary)
        directory = self.workspace
        message = (directory / 'request-message.txt').read_bytes()
        (directory / 'request-message.txt.sig').write_text(sshsig(self.private, message))
        branch = git(self.product, 'symbolic-ref', '--short', 'HEAD').strip()

        def submit():
            with mock.patch('ssds.cli.ssds_home', return_value=self.home.root):
                return Composition('demo', self.product).admit_prepared(directory, branch, command='decide')
        before = len(self.entries())
        with self.assertRaises(BoundaryRefused):  # F1 is the production composition's (G15)
            submit()
        self.assertEqual(len(self.entries()), before)
        with mock.patch.object(Composition, 'boundary', return_value=None):
            with mock.patch('ssds.admission.engine.Admission.distribute', return_value=None):
                with self.assertRaises(AdmissionHalted):
                    submit()
            got = submit()
            again = submit()
        self.assertEqual((got['decision'], got['admitted'], got['appended']), ('ACCEPT', (rec['id'],), False))
        self.assertEqual((again['position'], len(self.entries())), (got['position'], before + 1))
        self.assertEqual(self.gate(), (P, 'OPEN'))

    def test_g15_f1_refuses_every_decision_before_validation(self):
        shown = self.q()
        bounded = replace(self.admission, entry_policy=engine.shadow_boundary)
        refuse = self.sign({**shown, 'records': [with_id({**self.unsigned('REJECT'), 'target': shown['records'][0]['target']})]})
        before = len(self.entries())
        with mock.patch.object(bounded, 'validate', side_effect=AssertionError('must not validate')):
            for request in (self.sign(shown), refuse):
                with self.assertRaises(BoundaryRefused):
                    bounded.admit(request, self.baseline)
        self.assertEqual(len(self.entries()), before)

    def test_g17_a_refused_accept_leaves_valid_never_lost_records(self):
        shown = self.shown()
        accept, = shown['records']
        refuse = with_id({**self.unsigned('REJECT'), 'target': accept['target']})
        report = self.as_human(record('FINDING', target={'units': ['code']}, fields={'materiality': 'ROUTINE'}))
        got = self.admit(self.sign({**shown, 'records': [accept, refuse, report]}))
        self.assertEqual((got.decision, set(got.admitted)), ('REJECT', {refuse['id'], report['id']}))
        self.assertEqual(dict(got.refused)[accept['id']], ('OBLIGATION_GATE_COVERAGE',))
        self.assertEqual(self.gate(), (F, 'REFUSED'))

    def test_r43_4_a_gate_refusal_keeps_its_record_and_attribution(self):
        shown = self.shown()
        rec, got = self.redecide(shown)
        row, = self.entries()[-1].entry['admission']['refused']
        self.assertEqual(row, {'record_id': rec['id'], 'reasons': ['OBLIGATION_GATE_COVERAGE'], 'object': rec['id']})
        kept = json.loads(self.workflow().s.h.objects[rec['id']])
        at = Workflow.historical(self.workflow().s.h, got.position - 1)
        terms = gate_exclusions(at, kept['target']['subject'])
        self.assertIn({'record': self.finding['id']}, terms['coverage'][0]['coverage']['unexamined'])
        self.assertFalse(on_merits(got.reasons) or on_merits(row['reasons']))

    def test_n4_brief_prepare_and_admission_agree_on_the_outcomes(self):
        w = self.workflow()
        gate, = w.of_kind('GATE')
        text = dict(Renderer(w, {'label': 'QUALIFIED'}, lambda *_: None).gate(gate).sections)[
            '5. Allowed outcomes and required fields']
        for outcome in ('REJECT', 'ACCEPT UNQUALIFIED', 'ACCEPT QUALIFIED'):
            self.assertIn(outcome, text)

    def test_g14_replay_agrees_on_a_qualified_decision(self):
        self.admitted(self.redecide(self.q()))
        assert_replays(self)


def assert_replays(f):
    """Cold and checkpoint replay agree on records, cores, term, discharge, vetoes and the inspector."""
    chain = f.admission.chain()
    cold = derive(chain, f.trees)
    views = []
    for d in (cold, derive(chain, f.trees, checkpoint=cold.s.h.checkpoint(cold.s.n))):
        w = f.frame_workflow(d.s.h) if f.gate_frame else Workflow(d)
        o = w.required_gate(f.gate_target())
        views.append((d.s.records, dict(d.s.h.objects), w.discharge(o), w.answer(o),
                      w.d.gterm(f.SUBJECT, 'ordinary', w._value), w.d.eligible_gate_decisions(f.SUBJECT, 'ordinary'),
                      Renderer(w, {}, lambda *_: None).inspector(), gate_exclusions(w, o.target['subject'])))
    f.assertEqual(*views)


@without_inherited
class OneHolder(Admitted):
    """G03: a trusted human whom the policy does not designate."""

    holder_policy = slice1.GateFixture.holder_policy

    def test_g03_a_trusted_non_holder_decides_nothing(self):
        shown = self.q(actor=human_key_id(self.public_b))
        self.assertEqual(self.codes(self.redecide(shown, self.private_b)), ('AUTH_ACTOR',))
        self.admitted(self.redecide(self.q()))


class Unactivated(slice1.GateFixture):
    """G18, N4: before schema 2 nothing is opened and the brief says so."""

    def test_n4_g18_unactivated_brief_offers_only_reject(self):
        w = self.workflow()
        gate, = w.of_kind('GATE')
        text = Renderer(w, {'label': 'QUALIFIED'}, lambda *_: None).gate(gate).text
        self.assertIn('ACCEPT is unavailable until the ledger activates schema 2', text)


@without_inherited
class Enactments(Repeatable):
    """G08: a gate acts in its own enactment, across a clean rebase, and in no other."""

    FOLLOWUPS = ('again',)

    def test_g08_clean_rebase_keeps_and_another_task_does_not(self):
        self.cover()
        self.admitted(self.decide())
        moved = self.foreign_on(self.head())
        request = self.sign(self.request([record('FINDING', target={'units': ['records']}, actor=self.human(),
                                                 fields={'materiality': 'ROUTINE'})], base_position=self.last().position))
        self.admission.admit(request, moved)
        self.assertEqual((self.head(), self.gate()), (moved, (T, 'DISCHARGED')))
        triple = self.gate_target()
        git(self.product, 'checkout', '-q', '--detach', moved)
        inventory, objects = self.typed()
        self.fixture_objects = {**self.fixture_objects, **objects}
        self.prepare_candidate('again', {'pkg/a.py': 'a = 2\n'}, {**AUTHOR_SLOTS, 'missing_records': inventory})
        self.admission = replace(self.admission, lifecycle_kinds=frozenset({'MODE_TRANSITION'}))
        self.cutover()
        self.assertEqual((self.gate_target(), self.gate()), (triple, (F, 'OPEN')))


class Settlement(Decisions, trajectories.Fence):
    """G11: a passing decision that names the fenced admission's records waits for its settlement; another gate's does
    not. Either entry observes the fence and settles it."""

    SUBJECT, gate_frame = 'guide', False
    w = trajectories.Fence.workflow
    test_g11_linked_reject_survives_real_unsettled_fence = None
    test_not_settled_then_settled_by_the_refusal_then_admitted = None
    test_the_real_shadow_ledger_refuses_it_before_validation = None

    def holder_policy(self):
        return super().holder_policy() + '[domains.D4]\ngates = ["ordinary"]\n' + super().holder_policy()

    def spec(self, **overrides):
        spec = super().spec(**overrides)
        return replace(spec, modes={**spec.modes, 'code': spec.modes['guide']})

    def register_issue_key(self):
        issuer = super().register_issue_key()
        schema2.SchemaFixture.migrate(self)
        patch = mock.patch.object(_fixtures, 'RECORD_SCHEMA', 2)
        patch.start()
        self.addCleanup(patch.stop)
        return issuer

    def admit(self, request):
        return self.admission.admit(request, self.fence_commit)

    def test_g11_a_linked_accept_waits_and_is_then_admitted(self):
        result = self.entries()[self.n].entry['records'][0]['id']
        self.assertFalse(self.workflow().s.settled(self.n))
        self.assertEqual(self.codes(self.decide(qualifying=[result])), ('NOT_SETTLED',))
        self.admitted(self.decide(qualifying=[result]))
        self.assertEqual(self.gate(), (P, 'OPEN'))

    def test_g11_an_unrelated_gate_does_not_wait(self):
        self.SUBJECT = 'code'
        self.assertEqual(self.codes(self.decide()), ('OBLIGATION_GATE_COVERAGE',))


SPEC_UNIT = '''
    [[unit]]
    id = "spec"
    kind = "EVIDENCE_SPEC"
    scope = [{ path = "s.py" }, { path = "s.ssds-spec.toml" }]
'''


@without_inherited
class Evidence(Repeatable):
    """R43-2: required evidence, run by the real Executor in the carrier's frame, with coverage otherwise complete."""

    EXTRA_FILES = {**GateFrame.EXTRA_FILES, 's.py': runs.SPEC.replace('code', 's1'), 's.ssds-spec.toml': runs.DECLARATION}

    def setUp(self):
        from . import _cutover4_dispatch_fixture as dispatch, test_gate_lift_l3c as plans
        with mock.patch.object(dispatch, 'NESTED', dispatch.NESTED + SPEC_UNIT), mock.patch.object(
                plans, 'RunnerKey', lambda: realize.RunnerKey(Home(self.home.root), 'demo', 'ci')):
            super().setUp()

    def extra_policy(self):
        return super().extra_policy() + 'evidence = true\n'

    def chain(self):
        return self.admission.chain()

    def realized(self, outcome, *, framed=True):
        """The Executor runs the specification on the carrier's candidate, or on the admitted head."""
        ex = executor.Fixture.executor(self, Execution(outcome, None, 0))
        job = next(j for j in ex.runs(self.derive()) if j.obligation.kind == 'REALIZE'
                   and ('frame' in j.obligation.target) == framed)
        got = ex.run(self.derive(), job)
        self.assertEqual((got.reasons, got.refused), ((), ()), got)
        return self.derive().s.record(got.admitted[0])

    def repeated(self, real, outcome):
        """The same designated runner's further run, with another retained result."""
        objects = stored(outcome)
        again = with_id({**real, 'fields': {**real['fields'], 'evaluated': next(iter(objects))},
                         'provenance': {'attempt': 100}})
        got = self.admit(self.runner.sign(self.request([again], base_position=self.last().position, objects=objects)))
        self.assertEqual(got.admitted, (again['id'],), got)
        return again

    def assess(self, real, outcome, **kw):
        fields = {'mode': 'ORDINARY', 'reading': real['target']['spec'],
                  **({'failing_outputs': ['x']} if outcome == 'FAIL' else {})}
        rec = record('EVIDENCE_ASSESSMENT', target={'realization': real['id'], 'obligation': runs.obligation_token('s1', 'spec')},
                     actor=self.human(), outcome=outcome, fields=fields, basis=[on_record(real['id'])], frame=real['frame'], **kw)
        self.assertIn(rec['id'], self.send_human(attested(rec)).admitted)
        return rec

    def status(self):
        row, = self.gate_workflow().briefing.required_evidence('s1')
        return row['status']

    def refused_for_evidence(self, status):
        self.cover()
        self.assertEqual(self.status(), status)
        self.assertEqual(self.codes(self.decide()), ('OBLIGATION_GATE_EVIDENCE',))
        row, = self.exclusions()['required_evidence']
        self.assertEqual(row['status'], status)

    def test_r43_7_every_independent_exclusion_is_reported(self):
        self.assertEqual(self.codes(self.decide()), ('OBLIGATION_GATE_COVERAGE', 'OBLIGATION_GATE_EVIDENCE'))
        self.gap('BLOCKER')
        self.report()
        self.assertEqual(self.codes(self.decide()), ('OBLIGATION_GATE_COVERAGE', 'OBLIGATION_GATE_EVIDENCE',
                                                     'OBLIGATION_GATE_MISSING_RECORDS'))

    def test_r43_2_unavailable_then_holding_then_disputed(self):
        self.refused_for_evidence('UNAVAILABLE')
        real = self.realized(runs.GOOD)
        self.assess(real, 'PASS')
        self.assess(self.repeated(real, runs.GOOD), 'PASS')
        self.cover()
        shown = self.shown()
        basis = shown['records'][0]['basis']
        supports = [e for e in basis if e['mode'] == 'record']
        self.assertEqual(len(supports), 2, 'each displayed support is a premise')
        for entry in supports:
            rest = [e for e in basis if e != entry]
            for weaker in (rest, [*rest, {**entry, 'mode': 'identity'}]):
                self.assertEqual(self.codes(self.redecide(shown, basis=weaker)), ('BASIS_MINIMUM',))
        self.admitted(self.redecide(shown))
        self.assertEqual(self.gate(), (T, 'DISCHARGED'))
        self.assess(self.repeated(real, runs.BAD), 'FAIL')
        self.assertIn('required_evidence', self.exclusions())

    def test_r43_2_disputed_evidence(self):
        real = self.realized(runs.GOOD)
        self.assess(real, 'PASS')
        self.assess(self.repeated(real, runs.BAD), 'FAIL')
        self.cover()
        self.assertEqual(self.codes(self.decide()), ('OBLIGATION_GATE_EVIDENCE',))
        row, = self.exclusions()['required_evidence']
        self.assertIn('disputed', {r['status'] for r in row['records']})

    def test_r43_2_a_failure_with_no_passing_assessment(self):
        self.assess(self.realized(runs.BAD), 'FAIL')
        self.refused_for_evidence('failing')

    def bound(self, framed):
        """Completeness of what a run reads, so that its result can discriminate a fix (§6.6)."""
        view = (self.gate_workflow() if framed else self.w()).s.view
        for unit in ('s1', 'spec'):
            rec = record('COMPLETENESS', target={'scope': [unit], 'classes': ['EXEC'],
                                                 'membership': view.membership_digest((unit,))}, outcome='COMPLETE',
                         actor=self.human(), basis=[content(unit, view.rev(unit))],
                         frame={'transformation': self.x} if framed else 'ADMITTED')
            self.assertIn(rec['id'], self.send_human(attested(rec)).admitted)

    def test_r43_2_stale_evidence(self):
        self.bound(False)
        before = self.realized(runs.BAD, framed=False)
        self.assess(before, 'FAIL')
        self.repeated(before, runs.BAD)
        self.bound(True)
        self.realized(runs.GOOD)
        self.refused_for_evidence('stale')
