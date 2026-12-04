"""A18 human-reader transport counterexample; no proposed authentication expansion.

Real derived A18 identity and issue signatures. These tests characterize the
ordinary transport boundary; they do not bypass Dispatcher refusal or qualify
these records as A18 readings.
"""
from ssds.admission.authenticate import authenticate, stored_attestations
from ssds.admission.request import request_message, binding_digest
from ssds.derivation import trust_roots
from ssds.ledger.read import with_id
from ._a18_fixture import Investigation
from ._fixtures import record, sshsig
from .test_gate_slice2b import GateFrame, without_inherited


@without_inherited
class HumanTransport(Investigation, GateFrame):
    def prepare_assessed(self, **kw):
        return super().prepare_assessed(**{**kw, 'assessment': 'exact'})

    def transport(self, route, *, human_actor=False, extra_lineage=False):
        self.request_reading()
        w = self.gate_workflow()
        o, = w.of_kind('INVESTIGATE')
        issued = self.issuer.issue(task_id='a18-human-transport', obligation_id=o.id, role=o.holder,
                    contract_revision=w.contract_revision(o), governs=Renderer(w, {}, lambda *_: None).governs(o),
                    route=route, issued_at_position=w.s.n)
        # Ordinary reports are permitted by this role. Authentication's
        # identity/lineage rule is the same for every task-bound record kind.
        rec = self.bind(record('FINDING', actor=self.human(), target={'units': ['s1']},
                               fields={'materiality': 'ROUTINE'}), issued, keep_actor=human_actor)
        if route == 'MANUAL':
            rec = with_id({**rec, 'binding': {**rec['binding'], 'lineage_class': 'HUMAN_ATTESTED_FRESH',
                            'lineage': ['session:manual-reader'] if extra_lineage else []}})
        attested = record('LINEAGE_ATTESTATION', actor=self.human(), target={'record': rec['id']},
                          outcome='HUMAN_ATTESTED_FRESH')
        return w, o, issued, rec, attested

    def authenticated(self, issued, records, *, cosign):
        request = self.request(records, base_position=self.last().position)
        request['binding'] = issued.binding(request)
        if cosign:
            request['binding']['human'] = {'actor': self.human(),
                                  'signature': sshsig(self.private, request_message(request))}
        if issued.credential:
            request['binding']['credential_signature'] = issued.credential.sign(request)
        return authenticate(request, records, trust_roots(self.admission.chain().entries), self.last().position,
                            ruleset_at=lambda n: self.gate_workflow().s.h.ruleset(n))

    def test_manual_human_fresh_class_has_no_authenticated_session_closure(self):
        w, o, issued, rec, attestation = self.transport('MANUAL')
        auth = self.authenticated(issued, [rec, attestation], cosign=True)
        self.assertTrue(auth.ok, auth)
        self.assertFalse(auth.refused, auth)
        self.assertIsNone(issued.attestation)
        self.assertEqual(rec['binding']['lineage'], [])
        self.assertEqual(stored_attestations(auth.objects, {binding_digest(issued.binding())}), {})
        check = w.coverage_requests.result_reader(o, rec)
        self.assertFalse(check['eligible'], check)
        self.assertIn('no authenticated closed fresh-session lineage', check['reasons'])

    def test_manual_session_claim_is_refused_by_the_existing_authentication_owner(self):
        _, _, issued, rec, attestation = self.transport('MANUAL', extra_lineage=True)
        auth = self.authenticated(issued, [rec, attestation], cosign=True)
        self.assertIn('AUTH_ENVELOPE', dict(auth.refused)[rec['id']])

    def test_human_cosignature_cannot_join_the_existing_harness_transport(self):
        _, _, issued, rec, attestation = self.transport('HARNESS')
        auth = self.authenticated(issued, [rec, attestation], cosign=True)
        self.assertFalse(auth.ok, auth)

    def test_harness_session_cannot_bind_an_authenticated_human_actor(self):
        _, _, issued, rec, _ = self.transport('HARNESS', human_actor=True)
        auth = self.authenticated(issued, [rec], cosign=False)
        self.assertTrue(auth.ok, auth)
        self.assertIn('AUTH_ACTOR', dict(auth.refused)[rec['id']])


from ssds.interface.render import Renderer
