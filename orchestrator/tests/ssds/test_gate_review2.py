"""Repair2 B5: signed retention contrasts at the real Admission/ledger owners."""
from ssds.ledger.read import with_id
from .test_gate_producer_slice1 import GateFixture
from .test_gate_source_schema2 import SchemaFixture, at_schema
from .test_admission_requests import stored


class LegacyRetention(GateFixture):
    def test_b5_core_marker_does_not_expand_schema1_retention(self):
        cited = stored({'evidence': 'supplied but not directly referenced'})
        digest = next(iter(cited))
        cores = stored({'format': 'ssds-gate-core/1', 'linked': {
            'store': 'LEDGER', 'digest': digest, 'media_type': 'application/json'}})
        core = next(iter(cores))
        # Explicit ref also exercises old systems that do not infer core refs.
        rec = with_id({**self.reject(core=core), 'refs': [
            {'store': 'LEDGER', 'digest': core, 'media_type': 'application/json'}]})
        got = self.send(rec, objects=cores | cited)
        self.assertIn(rec['id'], got.admitted, got)
        entry = self.entries()[-1]
        self.assertEqual(entry.entry['schema'], 1)
        self.assertIn(core, entry.objects)
        self.assertNotIn(digest, entry.objects)
        self.assertNotIn(digest, self.workflow().s.h.objects)


class LegacyOne(LegacyRetention):
    SYSTEM = 'ssds-rules/1'


class LegacyTwo(LegacyRetention):
    SYSTEM = 'ssds-rules/2'


class LegacyThree(LegacyRetention):
    SYSTEM = 'ssds-rules/3'


class ActivatedRetention(SchemaFixture):
    def test_b5_schema2_retains_available_transitive_core_objects(self):
        self.migrate()
        cited = stored({'evidence': 'available schema2 retained source'})
        digest = next(iter(cited))
        cores = stored({'format': 'ssds-gate-core/1', 'linked': {
            'store': 'LEDGER', 'digest': digest, 'media_type': 'application/json'}})
        core = next(iter(cores))
        rec = at_schema(self.reject(core=core))
        got = self.send(rec, objects=cores | cited)
        self.assertIn(rec['id'], got.admitted, got)
        self.assertEqual(self.entries()[-1].entry['schema'], 2)
        self.assertEqual(self.entries()[-1].objects[digest], cited[digest].encode())

    def test_n15_handbuilt_reject_core_sources_are_disclosures_not_clearance(self):
        from ._fixtures import record
        from ssds.derivation import missing_record_source
        self.migrate()
        anchor = at_schema(self.as_human(record('FINDING', target={'units': ['ssds.policy']},
                                                fields={'materiality': 'ROUTINE'})))
        self.assertIn(anchor['id'], self.send(anchor).admitted)
        before = missing_record_source(self.workflow(), self.triple())
        self.assertNotIn({'record': anchor['id']}, [r['source'] for r in before['sources']])
        objects = stored({'format': 'ssds-gate-core/1', 'missing_records': {'sources': [
            {'source': {'record': anchor['id']}}]}})
        reject = at_schema(self.reject(core=next(iter(objects))))
        self.assertIn(reject['id'], self.send(reject, objects=objects).admitted)
        after = missing_record_source(self.workflow(), self.triple())
        self.assertIn({'record': anchor['id']}, [r['source'] for r in after['sources']])
        self.assertIn({'record': anchor['id']}, after['coverage']['unexamined'])
        self.assertNotEqual(after['coverage']['state'], 'COMPLETE')
        self.assertEqual(after['roots'], [])
