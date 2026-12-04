"""Opaque requests keep their original schema/system boundary; no receipt relabeling."""
from ssds.ledger.read import with_id
from ._fixtures import record
from .test_admission_requests import stored
from .test_gate_source_schema2 import SchemaFixture


class Frozen1(SchemaFixture):
    SYSTEM = 'ssds-rules/1'

    def q(self):
        w = self.workflow()
        from ssds.derivation.coverage_requests import run
        value = {'kind': 'COVERAGE_INVESTIGATION_REQUEST', 'version': 1, 'target': self.triple(),
                 'frame': 'ADMITTED', 'run': run(w.s, 'guide')}
        objects = stored(value)
        rec = with_id({**self.as_human(record('FINDING', target={'units': ['guide']},
                    reason=['INSPECTABILITY_GAP'], fields={'materiality': 'ROUTINE'})),
                    'schema': w.s.h.schema(w.s.n), 'refs': [{'store': 'LEDGER', 'digest': next(iter(objects)),
                                                          'media_type': 'application/json'}]})
        got = self.send(rec, objects=objects)
        self.assertIn(rec['id'], got.admitted, got)
        return rec

    def test_a18_9_opaque_earlier_grammar_derives_no_investigation(self):
        q = self.q()
        self.assertFalse([o for o in self.workflow().of_kind('INVESTIGATE') if o.params.get('request') == q['id']])
        self.assertEqual(self.workflow().coverage_requests.parsed, {})


class Frozen2(Frozen1):
    SYSTEM = 'ssds-rules/2'


class Frozen3(Frozen1):
    SYSTEM = 'ssds-rules/3'


class SchemaOne4(Frozen1):
    SYSTEM = 'ssds-rules/4'

    def test_a18_9_migration_does_not_relabel_an_opaque_schema1_request(self):
        old = self.q()
        prior = self.admission.chain()
        self.migrate()
        w = self.workflow()
        self.assertFalse([o for o in w.of_kind('INVESTIGATE') if o.params.get('request') == old['id']])
        self.assertEqual([e.entry_json for e in self.admission.chain().entries[:len(prior.entries)]],
                         [e.entry_json for e in prior.entries])
        new = self.q()
        self.assertEqual(len([o for o in self.workflow().of_kind('INVESTIGATE')
                              if o.params.get('request') == new['id']]), 1)
        wrong = with_id({**new, 'target': {'units': ['code']}})
        self.assertIn(wrong['id'], self.send(wrong).admitted)
        self.assertFalse([o for o in self.workflow().of_kind('INVESTIGATE')
                          if o.params.get('request') == wrong['id']])


from .test_gate_slice2b import without_inherited


@without_inherited
class Loss(SchemaOne4):
    def test_a18_7_real_loss_keeps_request_but_withholds_its_work(self):
        from dataclasses import replace
        from ssds.ledger.read import ledger_ref
        from ._fixtures import git, sshsig
        self.migrate()
        q = self.q()
        self.assertTrue([o for o in self.workflow().of_kind('INVESTIGATE') if o.params.get('request') == q['id']])
        report = with_id({**self.as_human(record('FINDING', target={'units': ['code']},
                    fields={'materiality': 'ROUTINE'})), 'schema': 2})
        self.assertIn(report['id'], self.send(report).admitted)
        tip = self.entries()[-1]
        ledger = self.home.ledger_repository('demo')
        git(ledger, 'update-ref', ledger_ref('demo'), git(ledger, 'rev-parse', tip.commit + '~1'))
        self.assertEqual(self.admission.qualification(self.admission.chain()).state, 'ROLLBACK')
        self.admission = replace(self.admission, lifecycle_kinds=frozenset({'LEDGER_LOSS'}))
        loss = with_id({**record('LEDGER_LOSS', target=None, actor=self.human(),
                                 fields=self.admission.prepare_loss()), 'schema': 2})
        self.admission.admit_lifecycle(loss, sshsig(self.private, self.admission.lifecycle_message(loss)), None)
        w = self.workflow()
        self.assertIn(q['id'], w.s.records)
        self.assertFalse(w.s.cont(q['id']))
        self.assertFalse([o for o in w.of_kind('INVESTIGATE') if o.params.get('request') == q['id']])
