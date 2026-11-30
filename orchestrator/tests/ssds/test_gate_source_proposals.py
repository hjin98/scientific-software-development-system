"""A05/A06: actual item/principal tasks may propose, but cannot clear roots."""
from dataclasses import replace
from ssds.derivation import missing_record_source as missing_records
from ._cutover_fixture import CutoverFixture
from ._fixtures import record
from .test_gate_source_schema2 import SchemaFixture, at_schema
from .test_lint import item_block


class Proposal(CutoverFixture):
    FOLLOWUPS = ()
    ROLE = 'IMPLEMENTER'
    OUTCOME = 'BLOCKED'

    def prepare_role(self):
        pass

    def role_obligation(self):
        return next(i.obligation for i in self.w().items.all if i.unit == 'plan.work.item')

    def setUp(self):
        super().setUp()
        self.admission = replace(self.admission, publisher=None)
        self.prepare_role()
        SchemaFixture.migrate(self)

    def submit_inventory(self, value, objects):
        w = self.w()
        o = self.role_obligation()
        self.assertEqual(o.holder, self.ROLE)
        issued = self.issue_for(o)
        slots = {name: {'none': 'NONE_FOUND'} for name in w.briefing.owed_slots(o)}
        slots['missing_records'] = value
        result = at_schema(self.bind(record('TASK_RESULT', target={'task': issued.envelope['task_id']},
                                            outcome=self.OUTCOME, fields={'slots': slots}), issued))
        got = self.admit(self.signed(issued, [result], extra={'objects': objects}))
        self.assertIn(result['id'], got.admitted, got)
        return result

    def test_a06_non_reviewer_proposal_is_retained_without_clearance_or_exemption(self):
        target = dict(zip(('subject', 'scope_id', 'rev'), self.w().s.subject_triple('s1')))
        inv, objects = SchemaFixture.inventory(self, 'UNKNOWN')
        anchor = self.entries()[0].lifecycle['id']
        inv['entries'] = [{'id': 'root', 'targets': [target],
                          'missing': {'expected': {'anchor': {'record': anchor},
                                      'locator': inv['coverage']['basis'], 'digest': None}},
                          'class': 'BLOCKER', 'reason': inv['coverage']['basis'], 'continuation': None}]
        original = self.submit_inventory(inv, objects)
        gap = {'result': original['id'], 'entry': 'root'}
        inv, objects = SchemaFixture.inventory(self)
        resolution = {'id': 'proposed', 'gap': gap, 'target': target, 'action': 'NOT_APPLICABLE',
                      'evidence': [anchor], 'reason': inv['coverage']['basis'], 'replaces': []}
        inv['resolutions'] = [resolution]
        result = self.submit_inventory(inv, objects)
        source = missing_records(self.w(), target)
        row = next(d for d in source['dispositions'] if d['ref'] == {'result': result['id'], 'resolution': 'proposed'})
        self.assertEqual(row['value'], resolution)
        self.assertFalse(row['effective'])
        self.assertEqual(row['route'], 'PROPOSED')
        self.assertIn('WRONG_TASK', row['reasons'])
        self.assertIn('NO_PASSING_REVIEW', row['reasons'])
        root = next(r for r in source['roots'] if r['gap'] == gap)
        self.assertEqual((root['state'], root['effective_class']), ('OPEN', 'BLOCKER'))
        witness = next(w for w in source['witnesses'] if w['result'] == result['id'])
        self.assertFalse(witness['eligible'])
        self.assertEqual(witness['exempt'], [])
        self.assertIn('WRONG_TARGET' if self.ROLE == 'INVESTIGATOR' else 'WRONG_KIND', witness['reasons'])


class InvestigatorProposal(Proposal):
    ROLE, OUTCOME = 'INVESTIGATOR', 'INCONCLUSIVE'
    BLOCK = item_block(kind='INVESTIGATE', write_scope='[]', affected='["s1"]', dependencies='{}',
                       o1_verifier='"REVIEW"', secondary='[]')


class PrincipalProposal(Proposal):
    ROLE = 'PRINCIPAL'

    def prepare_role(self):
        from .test_gate_lift_l3c import REF
        self.prepare_candidate('item', {'pkg/a.py': 'a = 2\n'})
        o = next(o for o in self.w().of_kind('REVIEW') if o.target == {'transformation': self.x})
        issued = self.issue_for(o)
        review = self.bind(record('REVIEW', target={'transformation': self.x}, outcome='NO_PASS',
                                  frame={'transformation': self.x}), issued)
        result = self.bind(record('TASK_RESULT', target={'task': issued.envelope['task_id']}, outcome='COMPLETE',
                                  fields={'slots': {'claims': [{'claim': REF}], 'findings': [
                                      {'finding': REF, 'materiality': 'ROUTINE', 'units': ['plan.work']}]}}), issued)
        self.assertEqual(self.admit(self.signed(issued, [review, result])).decision, 'ACCEPT')

    def role_obligation(self):
        return next(o for o in self.w().of_kind('COORDINATE') if o.holder == 'PRINCIPAL')
