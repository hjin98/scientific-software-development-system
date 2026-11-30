"""A04/A08 code-free source controls at actual signed Admission/history owners."""
from dataclasses import replace
from ssds.derivation import Workflow, derive, missing_record_source as missing_records
from ssds.derivation.missing_records import inventory
from ssds.ledger.read import with_id
from ._fixtures import record, commit, git
from .test_admission_requests import stored
from .test_gate_source_schema2 import SchemaFixture, at_schema


class Projection(SchemaFixture):
    def source(self, target=None):
        return missing_records(self.workflow(), target or self.triple())

    def human_report(self, *, units=('guide',), refs=(), basis=(), attempt=1, objects=None):
        r = with_id({**at_schema(self.as_human(record('FINDING', target={'units': list(units)},
                         fields={'materiality': 'ROUTINE'}, basis=list(basis)))),
                     'provenance': {'attempt': attempt}, 'refs': list(refs)})
        self.assertIn(r['id'], self.send(r, objects=objects).admitted)
        return r

    def test_a04_explicit_closure_never_reverse_consumer_or_digest_narrative(self):
        self.migrate()
        unrelated = self.human_report(units=('ssds.policy',), attempt=1)
        referenced = self.human_report(units=('ssds.policy',), attempt=2)
        direct = self.human_report(attempt=3, basis=[{'mode': 'identity', 'target': {'record': referenced['id']},
                                                    'class': 'EXACT'}])
        reverse = self.human_report(units=('ssds.policy',), attempt=4,
                                   basis=[{'mode': 'identity', 'target': {'record': direct['id']}, 'class': 'EXACT'}])
        objects = stored({'narrative': 'An inert digest-like citation ' + unrelated['id']})
        narrative = self.human_report(attempt=5, objects=objects,
                        refs=[{'store': 'LEDGER', 'digest': next(iter(objects)), 'media_type': 'application/json'}])
        tagged = stored({'kind': 'MISSING_RECORD_QUESTION', 'version': 1, 'target': self.triple(),
                         'gaps': [{'result': unrelated['id'], 'entry': 'inert-not-a-root'}]})
        self.human_report(attempt=6, objects=tagged,
                          refs=[{'store': 'LEDGER', 'digest': next(iter(tagged)), 'media_type': 'application/json'}])
        # A prior decision and its retained object are sources, never witnesses.
        gate_objects = stored({'format': 'unrecognized-fixture-core', 'inert': 'not a witness'})
        reject = at_schema(self.reject(core=next(iter(gate_objects))))
        self.assertIn(reject['id'], self.send(reject, objects=gate_objects).admitted)
        source = self.source()
        ids = {row['source'].get('record') for row in source['sources']}
        self.assertTrue({direct['id'], referenced['id'], narrative['id'], reject['id']} <= ids)
        self.assertFalse({unrelated['id'], reverse['id']} & ids)
        self.assertEqual(next(row for row in source['sources'] if row['source'] == {'record': reject['id']})['objects'],
                         list(gate_objects))
        self.assertEqual(source['coverage']['state'], 'UNKNOWN')
        self.assertEqual(source['witnesses'], [])
        self.assertEqual(source['roots'], [])

    def test_a04_disclosure_selector_can_show_a_digest_without_a_semantic_edge(self):
        self.migrate()
        unrelated = self.human_report(units=('ssds.policy',), attempt=20)
        objects = stored({'narrative': 'digest-shaped locator is inert disclosure data'})
        ref = {'store': 'LEDGER', 'digest': next(iter(objects)), 'media_type': 'application/json',
               'locator': unrelated['id']}
        self.human_report(attempt=21, refs=[ref], objects=objects)
        showing = self.showing()
        self.assertIn(unrelated['id'], showing['disclosures']['coverage']['population'])
        self.assertTrue(any(row.get('record', {}).get('id') == unrelated['id']
                            for row in showing['disclosures']['rows']))
        self.assertNotIn({'record': unrelated['id']}, [row['source'] for row in self.source()['sources']])

    def test_a04_a08_independent_roots_diamond_task_cycle_and_native_asserter(self):
        self.migrate()
        first, first_result = self.add_root('NON_MATERIAL_LIMITATION')
        second, second_result = self.add_root('BLOCKER')
        projected = self.source()
        self.assertEqual({tuple(sorted(row['gap'].items())) for row in projected['roots']},
                         {tuple(sorted(first.items())), tuple(sorted(second.items()))})
        self.assertEqual(len(projected['sources']), len({str(row['source']) for row in projected['sources']}))
        for row in projected['roots']:
            anchor = row['assertion']['missing']['expected']['anchor']['record']
            self.assertEqual(row['classifier'], self.workflow().s.record(row['source_result'])['actor'])
            self.assertEqual(row['native_asserters'], [self.workflow().s.record(anchor)['actor']])
            self.assertEqual((row['state'], row['applicability'], row['effective_class']),
                             ('OPEN', 'DIRECT', row['assertion']['class']))
        cold = derive(self.admission.chain(), self.trees)
        warm = derive(self.admission.chain(), self.trees, checkpoint=cold.s.h.checkpoint(cold.s.n))
        self.assertEqual(missing_records(Workflow(cold), self.triple()), missing_records(Workflow(warm), self.triple()))

    def test_a04_directed_predecessor_carry_never_later_revision_backwards(self):
        self.migrate()
        gap, result = self.add_root()
        old = self.triple()
        self.admission = replace(self.admission, product=self.product)
        path = self.product / 'guide.md'
        path.write_text(path.read_text() + '\nA new revision, not a lexical order.\n')
        self.baseline = commit(self.product, 'source carry successor')
        self.admission.admit(self.human_request([]), self.baseline)
        new = self.triple()
        later = self.human_report(attempt=8)
        forward = self.source(new)
        self.assertTrue(any(row['gap'] == gap for row in forward['roots']))
        carried = next(row for row in forward['roots'] if row['gap'] == gap)
        self.assertEqual((carried['state'], carried['applicability'], carried['effective_class']),
                         ('CARRY', 'CARRY', None))
        self.assertTrue(any(row['source'] == {'record': result['id']} and not row['screened'] for row in forward['carry']))
        backward = self.source(old)
        self.assertFalse(any(row['source'] == {'record': later['id']} for row in backward['sources']))
        self.assertEqual(next(row for row in backward['roots'] if row['gap'] == gap)['effective_class'], 'BLOCKER')

    def test_a04_missing_retained_object_is_unknown_not_a_zero_denominator(self):
        self.migrate()
        objects = stored({'retained': 'unique source whose bytes will be lost'})
        digest = next(iter(objects))
        source = self.human_report(attempt=9, refs=[{'store': 'LEDGER', 'digest': digest,
                                                   'media_type': 'application/json'}], objects=objects)
        old = self.entries()[-1]
        repo = self.home.ledger_repository('demo')
        children = git(repo, 'ls-tree', old.commit + ':objects').splitlines()
        kept = [line for line in children if not line.endswith('\t' + digest[7:] + '.json')]
        objects_tree = git(repo, 'mktree', data=('\n'.join(kept) + ('\n' if kept else '')).encode()).strip()
        roots = git(repo, 'ls-tree', old.commit).splitlines()
        roots = ['040000 tree ' + objects_tree + '\tobjects' if line.endswith('\tobjects') else line for line in roots]
        tree = git(repo, 'mktree', data=('\n'.join(roots) + '\n').encode()).strip()
        changed = git(repo, 'commit-tree', tree, '-p', old.parents[0], '-m', 'fixture source object loss').strip()
        git(repo, 'update-ref', 'refs/ssds/ledger/demo', changed, old.commit)
        self.assertIsNone(self.admission.chain().halt)
        projected = self.source()
        self.assertIn({'record': source['id']}, projected['coverage']['unavailable'])
        self.assertEqual(projected['coverage']['state'], 'UNKNOWN')
        row = next(row for row in projected['sources'] if row['source'] == {'record': source['id']})
        self.assertEqual((row['objects'], row['availability']), ([digest], 'UNKNOWN'))


class DirectedRename(SchemaFixture):
    def test_a04_declared_rename_carries_only_toward_the_new_identity(self):
        self.migrate()
        gap, result = self.add_root()
        old = self.triple()
        self.admission = replace(self.admission, product=self.product)
        path = self.product / '.ssds/manifest.toml'
        text = path.read_text().replace('id = "guide"', 'id = "guide.next"\nrenamed_from = ["guide"]')
        text = text.replace('part_of = "guide"', 'part_of = "guide.next"')
        path.write_text(text)
        self.baseline = commit(self.product, 'directed source rename')
        self.admission.admit(self.human_request([]), self.baseline)
        # Adopt the observed declaration deltas through real ABSORB records;
        # an absorption alone deliberately leaves them quarantined.
        from ssds.content import value_to_json
        from ssds.admission.request import request_message
        from ._fixtures import sshsig
        s = self.workflow().s
        records, deltas = [], []
        for key in sorted(s.s0.quarantine):
            current = s.current_delta(key)
            if current is None:
                continue
            absorption, value = current
            deltas.append({'absorption': absorption, 'key': list(key),
                           'value': None if value is None else value_to_json(key[1], value)})
            records.append(at_schema(record('INTAKE_DISPOSITION', target={'absorption': absorption, 'key': list(key)},
                                            outcome='ABSORB', actor=self.human())))
        request = self.request(records, base_position=len(self.entries()) - 1, adopted_deltas=deltas)
        request['binding'] = {'human': {'actor': self.human(), 'signature': sshsig(self.private, request_message(request))}}
        receipt = self.admit(request)
        self.assertEqual(receipt.decision, 'ACCEPT', receipt)
        s = self.workflow().s
        target = dict(zip(('subject', 'scope_id', 'rev'), s.subject_triple('guide.next')))
        source = missing_records(self.workflow(), target)
        row = next(r for r in source['roots'] if r['gap'] == gap)
        self.assertEqual((row['state'], row['applicability'], row['effective_class']), ('CARRY', 'CARRY', None))
        self.assertTrue(any(r['predecessor'] == old for r in source['carry'] if r['source'] == {'record': result['id']}))
        # No new-name source is silently carried back into the old identity.
        report = at_schema(self.as_human(record('FINDING', target={'units': ['guide.next']},
                                               fields={'materiality': 'ROUTINE'})))
        self.assertIn(report['id'], self.send(report).admitted)
        backward = missing_records(self.workflow(), old)
        self.assertFalse(any(r['source'] == {'record': report['id']} for r in backward['sources']))


from . import test_phase_f_step9f_ii_iii as execution
from . import test_phase_f_step9d_iii as evidence


class RequiredEvidence(execution.Fixture):
    def spec(self, **overrides):
        return super().spec(**{'system': 'ssds-rules/4', **overrides})

    def setUp(self):
        from unittest import mock
        from functools import partial
        from ssds.admission.genesis import admit_genesis
        with mock.patch.object(evidence, 'admit_genesis', partial(admit_genesis, fixture_ruleset=True)):
            super().setUp()
        self.bound_judgment(self.baseline)
        execution.FailingTree.bound(self, 'code')
        execution.FailingTree.bound(self, 'spec')
        SchemaFixture.migrate(self)

    def test_a04_required_assessment_runner_objects_and_all_basis_modes_enter_closure(self):
        from ssds.dispatcher.runner import Execution
        ex = self.executor(Execution({'x': 2, 'x_verdict': 'PASS'}, None, 0))
        job = next(j for j in ex.runs(self.derive()) if j.obligation.kind == 'REALIZE')
        got = ex.run(self.derive(), job)
        self.assertEqual(len(got.admitted), 1)
        real = self.derive().s.record(got.admitted[0])
        linked = []
        for index, mode in enumerate((None, 'identity', 'record', 'standing')):
            basis = [] if mode is None else [{'mode': mode, 'target': {'record': linked[-1]['id']}, 'class': 'EXACT'}]
            report = with_id({**at_schema(record('FINDING', target={'units': ['spec']}, actor=self.human(),
                                                fields={'materiality': 'ROUTINE'}, basis=basis)),
                              'provenance': {'attempt': index}})
            self.assertIn(report['id'], self.admit_human(report).admitted)
            linked.append(report)
        assessment = at_schema(record('EVIDENCE_ASSESSMENT',
                    target={'realization': real['id'], 'obligation': evidence.OBL}, actor=self.human(), outcome='FAIL',
                    fields={'mode': 'ORDINARY', 'reading': real['target']['spec'], 'failing_outputs': ['x']},
                    basis=[{'mode': 'record', 'target': {'record': real['id']}, 'class': 'EXACT'},
                           {'mode': 'identity', 'target': {'record': linked[-1]['id']}, 'class': 'EXACT'}]))
        self.assertIn(assessment['id'], self.admit_human(assessment).admitted)
        d = self.derive()
        w = Workflow(d)
        target = dict(zip(('subject', 'scope_id', 'rev'), d.s.subject_triple('code')))
        source = missing_records(w, target)
        population = {r['source'].get('record') for r in source['sources']}
        self.assertTrue({assessment['id'], real['id'], *[r['id'] for r in linked]} <= population)
        self.assertTrue(set(real['fields']['execution']['bounded_by']) <= population)
        row = next(r for r in source['sources'] if r['source'] == {'record': real['id']})
        self.assertIn(real['fields']['evaluated'], row['objects'])
        self.assertEqual(row['availability'], 'AVAILABLE')
        self.assertEqual(source['coverage']['state'], 'UNKNOWN')


from .test_gate_lift_l8n_human_carrier import HumanCarrierFixture


class HistoricalHumanCarrier(HumanCarrierFixture):
    def test_a04_actual_authenticated_human_task_is_available_and_keeps_old_reading(self):
        held, _ = self.escalated()
        request, result, amendment = self.human_carrier(held)
        got = self.put(request)
        self.assertTrue({result['id'], amendment['id']} <= set(got.admitted), got)
        w = self.wf()
        target = dict(zip(('subject', 'scope_id', 'rev'), w.s.subject_triple('plan.work')))
        before = dict(w.d.values)
        source = missing_records(w, target)
        task = next(row for row in source['sources'] if row['source'] == {'task': result['target']['task']})
        self.assertEqual(task['availability'], 'AVAILABLE')
        old = next(row for row in source['inventories'] if row['result'] == result['id'])
        self.assertEqual((old['task'], old['state'], old['value']), (result['target']['task'], 'UNANSWERED', None))
        self.assertNotIn(result['id'], source['coverage']['required_results'])
        self.assertEqual(w.d.values, before, 'S3 discovery creates no new S2 node or retrospective duty')
        authors = w.s.h.authors('plan.work', target['rev'], w.s.n)
        self.assertIn(self.human(), authors)
        self.assertFalse(w.d.j.independent_of(result['id'], authors),
                         'a known human author has no owner exception in the explicit A14 relation')
