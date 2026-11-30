"""Coordinator disposition 2: baseline schema-1 equality is frozen at every old path."""
from ssds.ledger.read import record_violations, with_id
from ._fixtures import record
from .test_gate_producer_slice1 import GateFixture


class LegacySchema(GateFixture):
    SYSTEM = 'ssds-rules/4'

    def test_boolean_discriminator_shape_admission_history_and_exact_replay(self):
        rec = with_id({**self.as_human(record('FINDING', target={'units': ['guide']},
                                            fields={'materiality': 'ROUTINE'})), 'schema': True})
        self.assertEqual(record_violations(rec), [])
        req = self.human_request([rec])
        receipt = self.admit(req)
        self.assertIn(rec['id'], receipt.admitted, receipt)
        chain = self.admission.chain()
        self.assertIsNone(chain.halt)
        self.assertIs(self.workflow().s.record(rec['id'])['schema'], True)
        again = self.admit(req)
        self.assertFalse(again.appended)
        self.assertEqual(again.position, receipt.position)


class LegacyOne(LegacySchema):
    SYSTEM = 'ssds-rules/1'


class LegacyTwo(LegacySchema):
    SYSTEM = 'ssds-rules/2'


class LegacyThree(LegacySchema):
    SYSTEM = 'ssds-rules/3'
