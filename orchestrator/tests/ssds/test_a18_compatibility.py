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
