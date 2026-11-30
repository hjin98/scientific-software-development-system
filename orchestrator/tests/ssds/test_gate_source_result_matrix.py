"""A02 at signed task/contract owners; no scientific-flag escape."""
from dataclasses import replace

from ssds.derivation import Workflow
from ssds.derivation.conformance import INCOMPLETE
from ssds.ledger.read import with_id

from ._cutover_fixture import CutoverFixture
from ._fixtures import commit, record
from .test_gate_source_schema2 import SchemaFixture, at_schema
from .test_lint import item_block


class ItemReturns(CutoverFixture):
    FOLLOWUPS = ()
    OUTCOMES = ('COMPLETE', 'PARTIAL', 'BLOCKED', 'INFEASIBLE')
    BLOCK = item_block(write_scope='["u"]', affected='["s1"]', dependencies='{}',
                       o1_verifier='"REVIEW"', secondary='[]')

    def test_a02_all_item_outcomes_owe_typed_inventory(self):
        self.admission = replace(self.admission, publisher=None)
        SchemaFixture.migrate(self)
        for outcome in self.OUTCOMES:
            for value_kind in ('absent', 'null', 'string', 'list', 'object', 'NONE_FOUND', 'NONE_MADE',
                               'NOT_APPLICABLE', 'ref', 'COMPLETE', 'PARTIAL', 'UNKNOWN'):
                typed = value_kind in ('COMPLETE', 'PARTIAL', 'UNKNOWN')
                with self.subTest(outcome=outcome, value=value_kind):
                    w = self.w()
                    o = next(i.obligation for i in w.items.all if i.unit == 'plan.work.item')
                    issued = self.issue_for(o)
                    values = {slot: {'none': 'NONE_FOUND'} for slot in w.briefing.owed_slots(o)
                              if slot != 'missing_records'}
                    inv, objects = SchemaFixture.inventory(self, value_kind if typed else 'COMPLETE')
                    if typed:
                        values['missing_records'] = inv
                    elif value_kind != 'absent':
                        values['missing_records'] = {'null': None, 'string': '', 'list': [], 'object': {},
                            'NONE_FOUND': {'none': 'NONE_FOUND'}, 'NONE_MADE': {'none': 'NONE_MADE'},
                            'NOT_APPLICABLE': {'none': 'NOT_APPLICABLE'},
                            'ref': {'ref': inv['coverage']['basis']}}[value_kind]
                    result = at_schema(self.bind(record('TASK_RESULT', target={'task': issued.envelope['task_id']},
                                                        outcome=outcome, fields={'slots': values}), issued))
                    got = self.admit(self.signed(issued, [result], extra={'objects': objects}))
                    self.assertIn(result['id'], got.admitted, got)
                    hits = self.w().conformance(result['id']).result_only
                    missing = [h for h in hits if h.cls == INCOMPLETE and 'missing_records' in h.finding]
                    self.assertEqual(bool(missing), not typed, hits)


class InvestigationReturns(ItemReturns):
    OUTCOMES = ('FOUND', 'NONE_FOUND', 'INCONCLUSIVE')
    BLOCK = item_block(kind='INVESTIGATE', write_scope='[]', affected='["s1"]', dependencies='{}',
                       o1_verifier='"REVIEW"', secondary='[]')


class ReviewerReturns(SchemaFixture):
    def test_a02_co_submitted_passing_judgment_refused_adverse_report_survive(self):
        self.migrate()
        issued = self.issue()
        slots = {'claims': {'none': 'NONE_FOUND'}, 'findings': {'none': 'NONE_FOUND'}}
        result = at_schema(self.bind(record('TASK_RESULT', target={'task': issued.envelope['task_id']},
                                           outcome='COMPLETE', fields={'slots': slots}), issued))
        basis = [{'mode': 'content', 'target': {'unit': 'guide', 'rev': self.triple()['rev']}, 'class': 'EXACT'}]
        passing = at_schema(self.bind(record('REVIEW', target=self.triple(), outcome='PASS', basis=basis), issued))
        adverse = at_schema(self.bind(record('REVIEW', target=self.triple(), outcome='NO_PASS', basis=basis), issued))
        report = at_schema(self.bind(record('FINDING', target={'units': ['guide']},
                                           fields={'materiality': 'ROUTINE'}), issued))
        got = self.admit(self.signed(issued, [result, passing, adverse, report]))
        self.assertEqual(set(got.admitted), {r['id'] for r in (result, adverse, report)}, got)
        self.assertEqual(dict(got.refused)[passing['id']], ('CONFORMANCE_RESULT',))


class PrincipalReturns(CutoverFixture):
    FOLLOWUPS = ()

    def test_a02_principal_records_only_return_owes_slot(self):
        self.admission = replace(self.admission, publisher=None)
        from .test_gate_lift_l3c import REF
        self.prepare_candidate('item', {'pkg/a.py': 'a = 2\n'})
        review_o = next(o for o in self.w().of_kind('REVIEW') if o.target == {'transformation': self.x})
        issued = self.issue_for(review_o)
        review = self.bind(record('REVIEW', target={'transformation': self.x}, outcome='NO_PASS',
                                   frame={'transformation': self.x}), issued)
        review_result = self.bind(record('TASK_RESULT', target={'task': issued.envelope['task_id']}, outcome='COMPLETE',
                                         fields={'slots': {'claims': [{'claim': REF}], 'findings': [
                                             {'finding': REF, 'materiality': 'ROUTINE', 'units': ['plan.work']}]}}), issued)
        self.assertEqual(self.admit(self.signed(issued, [review, review_result])).decision, 'ACCEPT')
        SchemaFixture.migrate(self)
        marker = at_schema(record('FINDING', target={'units': ['plan.work']}, actor=self.human(),
                                  fields={'materiality': 'MATERIAL'}))
        self.assertIn(marker['id'], self.by_human(marker).admitted)
        for outcome, typed in ((o, t) for o in ('COMPLETE', 'BLOCKED') for t in (False, True)):
            w = self.w()
            o = next(o for o in w.of_kind('COORDINATE') if o.holder == 'PRINCIPAL')
            issued = self.issue_for(o)
            values = {'claims': {'none': 'NONE_FOUND'}}
            objects = {}
            if typed:
                values['missing_records'], objects = SchemaFixture.inventory(self)
            result = at_schema(self.bind(record('TASK_RESULT', target={'task': issued.envelope['task_id']},
                                                outcome=outcome, fields={'slots': values}), issued))
            decision = at_schema(self.bind(record('MATERIALITY_RECLASSIFICATION', target={'record': marker['id']},
                                                   outcome='ROUTINE'), issued))
            got = self.admit(self.signed(issued, [result, decision], extra={'objects': objects}))
            if not typed:
                self.assertIn('CONFORMANCE_RESULT', dict(got.refused).get(decision['id'], ()), got)
            self.assertIn(result['id'], got.admitted, got)
            missing = [h for h in self.w().conformance(result['id']).result_only
                       if h.cls == INCOMPLETE and 'missing_records' in h.finding]
            self.assertEqual(bool(missing), not typed)


class RevalidationReturns(CutoverFixture):
    FOLLOWUPS = ()
    TYPED = False

    def test_a02_revalidation_keeps_original_contract_and_adds_active_duty(self):
        self.admission = replace(self.admission, publisher=None)
        o = next(item.obligation for item in self.w().items.all if item.unit == 'plan.work.item')
        issued = self.issue_for(o)
        from .test_gate_lift_l8i_integration import AUTHOR_SLOTS
        original, self.x = self.submission(issued, {'pkg/a.py': 'a = 2\n'}, slots=AUTHOR_SLOTS)
        original = with_id({**original, 'basis': [{'mode': 'content',
            'target': {'unit': 'ssds.policy', 'rev': self.w().s.view.rev('ssds.policy')}, 'class': 'EXACT'}]})
        self.assertIn(original['id'], self.admit(self.signed(issued, [original])).admitted)
        self.assertTrue(self.w().conformance(original['id']).clean)
        SchemaFixture.migrate(self)
        path = self.product / '.ssds/policy.toml'
        path.write_text(path.read_text() + '\n# A changed read outside the candidate write set.\n')
        moved = commit(self.product, 'stale original result premise')
        self.admission.absorb(self.entries(), moved)
        w = self.w()
        found = [o for o in w.of_kind('REVALIDATE') if o.target.get('record') == original['id']]
        self.assertTrue(found, [(i.unit, i.pending, i.candidate_end) for i in w.items.all])
        (o,) = found
        issued = self.issue_for(o)
        values = {slot: {'none': 'NONE_FOUND'} for slot in w.briefing.owed_slots(o) if slot != 'missing_records'}
        objects = {}
        if self.TYPED:
            values['missing_records'], objects = SchemaFixture.inventory(self)
        result = at_schema(self.bind(record('TASK_RESULT', target={'task': issued.envelope['task_id']},
                                            outcome='BLOCKED', fields={'slots': values}), issued))
        got = self.admit(self.signed(issued, [result], extra={'objects': objects}))
        self.assertIn(result['id'], got.admitted, got)
        source_contract = self.w().conformance(original['id']).contract[0]
        returned_contract = self.w().conformance(result['id']).contract[0]
        self.assertEqual(returned_contract.write_scope, source_contract.write_scope,
                         'C §13.6: records-only revalidation cannot fall back to a generic system contract')
        missing = [h for h in self.w().conformance(result['id']).result_only
                   if h.cls == INCOMPLETE and 'missing_records' in h.finding]
        self.assertEqual(bool(missing), not self.TYPED)


class TypedRevalidationReturns(RevalidationReturns):
    TYPED = True
