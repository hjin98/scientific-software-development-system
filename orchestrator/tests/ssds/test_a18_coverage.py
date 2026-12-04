"""A18 signed schema-2 /4 qualification, through request/Dispatcher/result/gate owners."""
from ssds.derivation import T, missing_record_source
from ssds.dispatcher.journal import Journal
from ssds.dispatcher.schedule import ready, issue, brief_for
from ssds.interface.render import Renderer
from ssds.ledger.read import with_id
from ._fixtures import record
from .test_admission_requests import stored
from .test_gate_slice2b import GateFrame, without_inherited


from ._a18_fixture import Investigation


@without_inherited
class AuthorAssessed(Investigation, GateFrame):
    def prepare_assessed(self, **kw):
        return super().prepare_assessed(**{**kw, 'assessment': 'exact'})

    def test_a18_1_author_assessed_no_review_request_reading_and_gate(self):
        self.assertTrue(self.gate_workflow().counting('s1'))
        self.assertFalse(self.gate_workflow().of_kind('REVIEW_REVISION'))
        self.assertEqual(self.codes(self.decide()), ('OBLIGATION_GATE_COVERAGE',))
        q = self.request_reading()
        self.reading(q)
        self.assertEqual(self.exclusions(), {})
        self.admitted(self.decide())
        self.assertEqual(self.gate(), (T, 'DISCHARGED'))
        # The earlier decision and its retained core are now sources. No work
        # is triggered by that coverage change; only another deliberate q.
        w = self.gate_workflow()
        self.assertEqual(len(w.of_kind('INVESTIGATE')), 1)
        self.assertEqual(w.readiness(w.of_kind('INVESTIGATE')[0]).state, 'ANSWERED')
        self.assertNotEqual(missing_record_source(w, self.gate_target()['subject'])['coverage']['state'], 'COMPLETE')
        q2 = self.request_reading()
        self.reading(q2)
        self.assertEqual(self.exclusions(), {})

    def test_a18_1_answered_review_and_acceptance_can_request_another_reading(self):
        self.acceptance('s1', frame=self.frame(), basis=[{'mode': 'standing',
                        'target': {'record': self.result['id']}, 'class': 'EXACT'}])
        self.assertFalse(self.gate_workflow().of_kind('ACCEPT', 'REVIEW_REVISION'))
        self.assertEqual(self.codes(self.decide()), ('OBLIGATION_GATE_COVERAGE',))
        self.reading(self.request_reading())
        self.admitted(self.decide())
        self.assertEqual(self.gate(), (T, 'DISCHARGED'))


class AuthorAssessedD2(AuthorAssessed):
    DOMAIN = 'D2'


@without_inherited
class UnknownAuthors(Investigation, GateFrame):
    def prepare_assessed(self, **kw):
        return super().prepare_assessed(**{**kw, 'changed': False, 'assessment': 'exact'})

    def test_a18_2_unknown_authors_are_disclosed_but_not_a_reader_veto(self):
        self.cover(passing=False)  # counts as the required assessment, without supplying a witness
        q = self.request_reading()
        w = self.gate_workflow()
        o, = w.of_kind('INVESTIGATE')
        check = w.coverage_requests.reader(o, actor='agent:prospective/1', lineage_class='ATTESTED_FRESH',
                                          lineage=['session:new'])
        self.assertTrue(check['unknown'], check)
        self.assertTrue(check['eligible'], check)
        self.reading(q)
        self.assertEqual(self.exclusions(), {})
        self.admitted(self.decide())
        self.assertEqual(self.gate(), (T, 'DISCHARGED'))


class UnknownAuthorsD2(UnknownAuthors):
    DOMAIN = 'D2'


@without_inherited
class PolicyGatedD3(Investigation, GateFrame):
    DOMAIN = 'D3'

    def test_a18_1_policy_gated_domain_has_the_same_deliberate_reading_route(self):
        self.assertEqual(self.codes(self.decide()), ('OBLIGATION_GATE_COVERAGE',))
        self.reading(self.request_reading())
        self.assertEqual(self.exclusions(), {})
        self.admitted(self.decide())
        self.assertEqual(self.gate(), (T, 'DISCHARGED'))


class PolicyGatedD4(PolicyGatedD3):
    DOMAIN = 'D4'
