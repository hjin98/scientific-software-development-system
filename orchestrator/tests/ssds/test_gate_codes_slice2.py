"""SD-284/S-43 source diagnostics. ACCEPT Admission is still stopped."""
import unittest
from dataclasses import replace
from ssds.admission.checks import REASONS, SCHEMA2_GATE_REASONS, reasons_for_schema, on_merits
from ssds.admission.currency import Currency
from ssds.admission.legality import Legality
from ssds.derivation import gate_exclusions, missing_record_source
from ssds.ledger.read import with_id
from ._fixtures import commit
from .test_gate_source_schema2 import SchemaFixture, at_schema
from . import test_gate_source_clearance as clearance


class Vocabulary(unittest.TestCase):
    def test_r43_closed_nonmerit_reserved_schema2_only(self):
        additions = {'REF_GATE_SHOWING', 'OBLIGATION_GATE_EVIDENCE', 'OBLIGATION_GATE_MISSING_RECORDS',
                     'OBLIGATION_GATE_COVERAGE', 'SCHEMA_POLICY'}
        self.assertEqual(SCHEMA2_GATE_REASONS, additions)
        self.assertFalse(REASONS & additions)
        self.assertEqual(reasons_for_schema(1), REASONS)
        self.assertEqual(reasons_for_schema(2), REASONS | additions)
        for code in additions:
            self.assertFalse(on_merits([code]))
            self.assertFalse(on_merits(['REGRESSION', code]))
        for version in (None, True, 0, 3):
            with self.assertRaises(ValueError):
                reasons_for_schema(version)


class Classes(SchemaFixture):
    def setUp(self):
        super().setUp()
        self.migrate()

    def codes(self, outcome='ACCEPT', qualification='UNQUALIFIED'):
        w = self.workflow()
        rec = at_schema(with_id({**self.reject(), 'outcome': outcome, 'fields': {
            'adequacy': 'ADEQUATE', 'qualification': qualification, 'qualifying': []}}))
        return Legality(w.d, Currency(w.d).locate).codes(rec, w.d)

    def test_a09_five_classes_and_q_reject_controls(self):
        roots = []
        for cls in ('NON_MATERIAL_LIMITATION', 'PROVISIONAL_CONTINUATION', 'PROSPECTIVE_RETENTION_TRIGGER',
                    'MATERIAL_UNCERTAINTY', 'BLOCKER'):
            root, _ = self.add_root(cls)
            roots.append(root)
            data = gate_exclusions(self.workflow(), self.triple())
            actual = [row['gap'] for row in data.get('OBLIGATION_GATE_MISSING_RECORDS', [])]
            self.assertEqual({r['result'] for r in actual}, {r['result'] for r in roots[3:]})
            expected = {'OBLIGATION_GATE_COVERAGE'} | ({'OBLIGATION_GATE_MISSING_RECORDS'} if len(roots) >= 4 else set())
            self.assertEqual(self.codes(), expected)
            self.assertEqual(self.codes(qualification='QUALIFIED'), set())
            self.assertEqual(self.codes(outcome='REJECT'), set())
        rec = at_schema(with_id({**self.reject(), 'outcome': 'ACCEPT', 'fields': {
            'adequacy': 'ADEQUATE', 'qualification': 'UNQUALIFIED'}}))
        got = self.send(rec)
        self.assertEqual(dict(got.refused)[rec['id']], ('SCHEMA_UNSUPPORTED',))
        self.assertNotIn(rec['id'], got.admitted)


class DirectConflicts(clearance.ClearanceFixture):
    send_human = clearance.HumanClearance.send_human
    answer = clearance.HumanClearance.answer
    cover = clearance.Conflicts.cover

    def test_a09_conflict_original_class_and_independent_failures(self):
        blocker, _ = self.raise_root('BLOCKER')
        benign, _ = self.raise_root('NON_MATERIAL_LIMITATION')
        for root in (blocker, benign):
            up, _ = self.resolution(root, classification='BLOCKER')
            recovered, _ = self.resolution(root, action='RECOVERED')
            self.answer(root, up)
            self.answer(root, recovered)
        self.cover()
        data = gate_exclusions(self.frame_workflow(), self.target())
        self.assertEqual(set(data), {'OBLIGATION_GATE_MISSING_RECORDS', 'OBLIGATION_GATE_COVERAGE'})
        self.assertEqual([row['gap'] for row in data['OBLIGATION_GATE_MISSING_RECORDS']], [blocker])
        coverage = data['OBLIGATION_GATE_COVERAGE'][0]['coverage']
        self.assertEqual({r['result'] for r in coverage['conflicts']}, {blocker['result'], benign['result']})
        self.assertEqual(coverage['unexamined'], [])
        self.assertEqual(coverage['unavailable'], [])

    def test_a09_reclassification_complete_blocker_not_coverage(self):
        root, _ = self.raise_root('NON_MATERIAL_LIMITATION')
        self.cover()
        self.assertEqual(gate_exclusions(self.frame_workflow(), self.target()), {})
        up, _ = self.resolution(root, classification='BLOCKER')
        answer = self.answer(root, up)
        self.cover()
        data = gate_exclusions(self.frame_workflow(), self.target())
        self.assertEqual(set(data), {'OBLIGATION_GATE_MISSING_RECORDS'})
        self.assertEqual(data['OBLIGATION_GATE_MISSING_RECORDS'][0]['gap'], root)
        down, _ = self.resolution(root, replaces=[{'answer': answer['id'], 'resolution': 'r'}])
        self.answer(root, down)
        self.cover()
        self.assertEqual(gate_exclusions(self.frame_workflow(), self.target()), {})


class Carried(clearance.CarryClearance):
    test_a08_carry_reclassification_and_inapplicability_are_target_local = None

    def test_a09_conflicting_carried_blocker_keeps_root_and_both_codes(self):
        root, _ = self.add_root('BLOCKER')
        old = self.triple()
        self.admission = replace(self.admission, product=self.product)
        path = self.product / 'guide.md'
        path.write_text(path.read_text() + '\nTarget for carried conflict.\n')
        self.baseline = commit(self.product, 'carry conflict target')
        self.admission.admit(self.human_request([]), self.baseline)
        value, objects = self.inventory()
        base = {'id': 'r', 'gap': root, 'target': self.triple(), 'evidence': [root['result']],
                'reason': value['coverage']['basis'], 'replaces': []}
        self.answer(root, {**base, 'action': 'RECLASSIFY', 'class': 'NON_MATERIAL_LIMITATION'}, extra_objects=objects)
        self.answer(root, {**base, 'action': 'RECOVERED'}, extra_objects=objects)
        data = gate_exclusions(self.workflow(), self.triple())
        self.assertEqual(set(data), {'OBLIGATION_GATE_MISSING_RECORDS', 'OBLIGATION_GATE_COVERAGE'})
        row, = data['OBLIGATION_GATE_MISSING_RECORDS']
        self.assertEqual((row['gap'], row['state'], row['applicability'], row['effective_class']),
                         (root, 'CONFLICT', 'CARRY', 'BLOCKER'))
        self.assertIn(root, data['OBLIGATION_GATE_COVERAGE'][0]['coverage']['conflicts'])
        self.assertEqual(missing_record_source(self.workflow(), old)['roots'][0]['gap'], root)


from . import test_gate_source_projection as projection
from . import test_phase_f_step9d_iii as evidence


class RequiredEvidence(projection.RequiredEvidence):
    fail = unittest.TestCase.fail
    test_a04_required_assessment_runner_objects_and_all_basis_modes_enter_closure = None

    def terms(self):
        w = projection.Workflow(self.derive())
        target = dict(zip(('subject', 'scope_id', 'rev'), w.s.subject_triple('code')))
        return gate_exclusions(w, target)

    def test_r43_required_unavailable_disputed_stale_independent_of_coverage(self):
        from ssds.dispatcher.runner import Execution
        from ._fixtures import record
        from .test_admission_requests import stored
        data = self.terms()
        self.assertEqual(set(data), {'OBLIGATION_GATE_EVIDENCE', 'OBLIGATION_GATE_COVERAGE'})
        self.assertEqual(data['OBLIGATION_GATE_EVIDENCE'][0]['status'], 'UNAVAILABLE')
        ex = self.executor(Execution(evidence.GOOD, None, 0))
        job = next(j for j in ex.runs(self.derive()) if j.obligation.kind == 'REALIZE')
        got = ex.run(self.derive(), job)
        self.assertEqual(len(got.admitted), 1)
        real = self.derive().s.record(got.admitted[0])
        passing = at_schema(record('EVIDENCE_ASSESSMENT', target={'realization': real['id'], 'obligation': evidence.OBL},
                   actor=self.human(), outcome='PASS', fields={'mode': 'ORDINARY', 'reading': real['target']['spec']},
                   basis=[{'mode': 'record', 'target': {'record': real['id']}, 'class': 'EXACT'}]))
        att = at_schema(record('NON_AUTHORSHIP_ATTESTATION', target={'record': passing['id']},
                               actor=self.human(), outcome='NOT_AUTHOR'))
        self.assertIn(passing['id'], self.admit_human(passing, att).admitted)
        self.assertNotIn('OBLIGATION_GATE_EVIDENCE', self.terms())
        # The same real designated-runner contract, different retained result.
        # Fixture data substitutes only for its sandbox execution, below owners.
        objects = stored(evidence.BAD)
        failed_real = with_id({**real, 'fields': {**real['fields'], 'evaluated': next(iter(objects))},
                               'provenance': {'attempt': 100}})
        self.assertIn(failed_real['id'], self.admit_runner(failed_real, objects=objects).admitted)
        failing = at_schema(record('EVIDENCE_ASSESSMENT', target={'realization': failed_real['id'], 'obligation': evidence.OBL},
                    actor=self.human(), outcome='FAIL', fields={'mode': 'ORDINARY', 'reading': real['target']['spec'],
                    'failing_outputs': ['x']}, basis=[{'mode': 'record', 'target': {'record': failed_real['id']}, 'class': 'EXACT'}]))
        self.assertIn(failing['id'], self.admit_human(failing).admitted)
        row, = self.terms()['OBLIGATION_GATE_EVIDENCE']
        self.assertEqual(row['status'], 'provisional', 'preserve the frozen Briefing reader label')
        self.assertTrue(any(r['status'] == 'disputed' for r in row['records']))



class StaleEvidence(evidence.AdmittedRuns):
    # Formal §6.6 staleness is a discriminated reproduced failure, not merely
    # a changed content hash. These are signed historical /1 evidence sources;
    # applying the new predicate to a new /4 ACCEPT is still a 2b trajectory.
    fail = unittest.TestCase.fail

    def test_r43_stale_required_historical_evidence_at_real_owner(self):
        t0 = self.tree('T0')
        failing = evidence.AdmittedRuns.fail(self, self.realize(t0, evidence.BAD))
        self.realize(t0, evidence.BAD)
        t1 = self.tree('T1', **{'a.py': 'v = 2\n'})
        self.realize(t1, evidence.GOOD)
        self.assertTrue(self.stale(failing, 'T1'))
        w = projection.Workflow(self.derive())
        target = dict(zip(('subject', 'scope_id', 'rev'), w.s.subject_triple('code')))
        data = gate_exclusions(w, target)
        self.assertEqual(data['OBLIGATION_GATE_EVIDENCE'][0]['status'], 'stale')
        self.assertIn('OBLIGATION_GATE_COVERAGE', data)


class SingleClasses(Classes):
    test_a09_five_classes_and_q_reject_controls = None

    def single(self, classification, excludes):
        root, _ = self.add_root(classification)
        data = gate_exclusions(self.workflow(), self.triple())
        source = missing_record_source(self.workflow(), self.triple())
        self.assertEqual(len(source['roots']), 1)
        expected = {'OBLIGATION_GATE_COVERAGE'} | ({'OBLIGATION_GATE_MISSING_RECORDS'} if excludes else set())
        self.assertEqual(set(data), expected)
        self.assertEqual(self.codes(), expected)
        if excludes:
            self.assertEqual([row['gap'] for row in data['OBLIGATION_GATE_MISSING_RECORDS']], [root])
        self.assertEqual(self.codes(qualification='QUALIFIED'), set())
        self.assertEqual(self.codes(outcome='REJECT'), set())

    def test_a09_single_nonmaterial(self):
        self.single('NON_MATERIAL_LIMITATION', False)

    def test_a09_single_provisional(self):
        self.single('PROVISIONAL_CONTINUATION', False)

    def test_a09_single_prospective(self):
        self.single('PROSPECTIVE_RETENTION_TRIGGER', False)

    def test_a09_single_uncertainty(self):
        self.single('MATERIAL_UNCERTAINTY', True)

    def test_a09_single_blocker(self):
        self.single('BLOCKER', True)


class CarryCodes(clearance.CarryClearance):
    test_a08_carry_reclassification_and_inapplicability_are_target_local = None

    def test_a09_screening_removes_only_named_root_code_with_second_carry_waiting(self):
        first, _ = self.add_root('NON_MATERIAL_LIMITATION')
        second, _ = self.add_root('BLOCKER')
        self.admission = replace(self.admission, product=self.product)
        path = self.product / 'guide.md'
        path.write_text(path.read_text() + '\nA target-local carry screening.\n')
        self.baseline = commit(self.product, 'carry code screening')
        self.admission.admit(self.human_request([]), self.baseline)
        value, objects = self.inventory()
        resolution = {'id': 'screen', 'gap': first, 'target': self.triple(), 'action': 'RECLASSIFY',
                      'class': 'BLOCKER', 'evidence': [first['result']],
                      'reason': value['coverage']['basis'], 'replaces': []}
        answer = self.answer(first, resolution, extra_objects=objects)
        data = gate_exclusions(self.workflow(), self.triple())
        self.assertEqual(set(data), {'OBLIGATION_GATE_MISSING_RECORDS', 'OBLIGATION_GATE_COVERAGE'})
        self.assertEqual([r['gap'] for r in data['OBLIGATION_GATE_MISSING_RECORDS']], [first])
        clear = {key: item for key, item in resolution.items() if key != 'class'}
        clear.update(action='NOT_APPLICABLE', replaces=[{'answer': answer['id'], 'resolution': 'screen'}])
        self.answer(first, clear)
        data = gate_exclusions(self.workflow(), self.triple())
        self.assertEqual(set(data), {'OBLIGATION_GATE_COVERAGE'})
        roots = missing_record_source(self.workflow(), self.triple())['roots']
        row = next(r for r in roots if r['gap'] == second)
        self.assertEqual((row['state'], row['applicability'], row['effective_class']), ('CARRY', 'CARRY', None))
