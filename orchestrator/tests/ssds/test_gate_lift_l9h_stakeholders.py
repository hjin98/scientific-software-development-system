"""L9h H05-H08: real adoption, signed human joins and the real fresh gate consumer, D1/D2."""
import json
from dataclasses import replace
from unittest import mock

from ssds.admission.ruleset import prepare_adoption
from ssds.admission.request import EntryInvalid
from ssds.derivation import (History, State, Support, Workflow, T, CheckpointInvalid,
                             missing_record_source, gate_exclusions)
from ssds.ledger.read import human_key_id, with_id
from . import _fixtures
from ._fixtures import record, sshsig, human_key
from ._gate_decisions import Decisions
from ._a18_fixture import Investigation
from .test_gate_slice2b import without_inherited
from . import test_gate_source_clearance as clearance
from .test_gate_source_schema2 import at_schema
from .test_admission_requests import stored
from .test_gate_lift_l9h_adoption import retain


class StakeholderFixture(Investigation, Decisions, clearance.ClearanceFixture):
    FOLLOWUPS = ('late',)
    AUTHOR_SCOPE = '["s1"]'

    def setUp(self):
        from . import test_gate_lift_l8i_integration as carrier
        original = carrier.author_block
        def block(name, **kw):
            value = original(name, **kw)
            return value.replace('authority = "D3"', f'authority = "{self.DOMAIN}"\ngates = ["ordinary"]')\
                .replace('"o1_content"]', '"o1_content", "revision_assessments"]') if name == 'late' else value
        with mock.patch.object(carrier, 'author_block', block):
            super().setUp()
        patch = mock.patch.object(_fixtures, 'RECORD_SCHEMA', 2)
        patch.start()
        self.addCleanup(patch.stop)
        self.admission = replace(self.admission, lifecycle_kinds=self.admission.lifecycle_kinds | {'RULESET_ADOPTION'})

    def admit(self, request):
        # These controlled ordinary requests contain public signatures and synthetic retained JSON, never keys.
        retain(self, 'ordinary-submission', request)
        return super().admit(request)

    def peer(self):
        if not hasattr(self, 'private_b'):
            self.private_b, self.public_b = human_key(self.root, 'other-holder')
        return human_key_id(self.public_b)

    send_human = clearance.HumanClearance.send_human

    def answer(self, root, resolution, **kw):
        return clearance.HumanClearance.answer(self, root, resolution,
                        **{'actor': self.peer(), 'private': self.private_b, **kw})

    def adoption(self, members, domain=None):
        h = self.w().s.h
        data = h.objects[h.ruleset(h.last)['policy']].decode()
        # Insert the key in its exact domain table, preserving every other parsed policy parameter.
        lines, at = data.splitlines(), None
        section = f'[domains.{domain or self.DOMAIN}]'
        tables = {}
        for line in lines:
            if line.startswith('['):
                at = line
            if not (at == section and line.startswith('missing_record_stakeholders')):
                tables.setdefault(at, []).append(line)
        if section not in tables:
            tables[section] = [section]
        tables[section].append('missing_record_stakeholders = ' + json.dumps(list(members)))
        data = ('\n'.join(line for lines in tables.values() for line in lines) + '\n').encode()
        p = prepare_adoption(self.admission, self.human(), data)
        signature = sshsig(self.private, self.admission.lifecycle_message(p.record))
        retain(self, 'submitted-showing', {'record': p.record, 'signature': signature, 'showing': p.showing})
        position = self.admission.admit_lifecycle(p.record, signature, self.baseline,
                                                 objects=p.objects, showing=p.showing)
        return position, p

    def root_row(self, root):
        return next(r for r in self.source()['roots'] if r['gap'] == root)

    def disposition(self, answer):
        return next(r for r in self.source()['dispositions'] if r['ref'] == {'answer': answer['id'], 'resolution': 'r'})

    def replay(self, prefix=None):
        chain = self.admission.chain()
        h = History(chain, self.trees, ancestry=self.admission.ancestry, parents=self.admission.parents)
        cold = self.frame_workflow(h)
        old = h.last if prefix is None else prefix
        restarted = History(chain, self.trees, checkpoint=h.checkpoint(old), ancestry=self.admission.ancestry,
                            parents=self.admission.parents)
        warm = self.frame_workflow(restarted)
        retain(self, 'checkpoint-input', json.loads(h.checkpoint(old)))
        retain(self, 'cold-source', missing_record_source(cold, self.target()))
        retain(self, 'restarted-source', missing_record_source(warm, self.target()))
        retain(self, 'cold-exclusions', gate_exclusions(cold, self.target()))
        retain(self, 'restarted-exclusions', gate_exclusions(warm, self.target()))
        self.assertEqual(missing_record_source(cold, self.target()), missing_record_source(warm, self.target()))
        self.assertEqual(gate_exclusions(cold, self.target()), gate_exclusions(warm, self.target()))
        self.assertEqual(cold.s.policy, warm.s.policy)
        self.assertEqual(cold.d.j._policy_at(h.last), warm.d.j._policy_at(h.last))
        self.assertEqual(h.objects, restarted.objects)
        checkpoint = json.loads(h.checkpoint(h.last))
        checkpoint['key']['system'] = 'ssds-derivation/29'
        with self.assertRaises(CheckpointInvalid):
            History(chain, self.trees, checkpoint=json.dumps(checkpoint).encode())
        return h


@without_inherited
class Stakeholders(StakeholderFixture):
    def test_h05_late_blocker_distinct_stakeholder_real_adoption_and_fresh_gate(self):
        pos, _ = self.adoption([self.peer()])
        # Reuse the existing signed, late implementer trajectory; this fixture's answer defaults to the peer.
        clearance.LateGap.test_a07_late_implementer_gap_after_answered_review_uses_owner_route(self)
        source = self.source()
        answer, = [r for r in source['dispositions'] if r['effective'] and r['route'] == 'HUMAN']
        self.assertEqual(answer['actor'], self.peer())
        self.assertNotEqual(answer['actor'], self.gate_workflow().s.policy.get(self.DOMAIN, 'owner'))
        self.assertNotIn(self.peer(), self.gate_workflow().s.policy.get(self.DOMAIN, 'gate_holders'))
        self.assertFalse(self.gate_workflow().of_kind('REVIEW_REVISION'))
        # Designation/ANSWER does not create coverage; the explicit A18 reading does, with no fresh REVIEW.
        self.assertIn('OBLIGATION_GATE_COVERAGE', self.codes(self.decide()))
        q = self.request_reading()
        inv, _ = self.typed(examined=[r['source'] for r in self.source()['sources']])
        ref = inv['coverage']['basis']
        # This changed-revision trajectory also carries q through its carrier's old triple. Classify that
        # finding explicitly; A18 grants no source exemption and the reader supplies no gap disposition.
        inv['entries'] = [{'id': 'screen-request', 'targets': [self.target()],
                           'missing': {'expected': {'anchor': {'record': q['id']}, 'locator': ref, 'digest': None}},
                           'class': 'NON_MATERIAL_LIMITATION', 'reason': ref, 'continuation': None}]
        self.reading(q, changes={'fields': {'slots': {'claims': [{'claim': ref}],
                        'findings': {'none': 'NONE_FOUND'}, 'unverified_assumptions': {'none': 'NONE_FOUND'},
                        'null_envelope': {'ref': ref}, 'missing_records': inv}}})
        self.assertFalse(self.gate_workflow().of_kind('REVIEW_REVISION'))
        self.assertEqual(self.exclusions(), {})
        admitted = self.admitted(self.decide())
        self.assertEqual(self.gate(), (T, 'DISCHARGED'))
        core = json.loads(self.w().s.h.objects[admitted['target']['core']])
        from ssds.derivation import reconstruct_gate_core
        old_bytes = [e.entry_json for e in self.admission.chain().entries]
        self.adoption([])
        named, reconstructed = reconstruct_gate_core(self.gate_workflow(), core)
        self.assertEqual(core, reconstructed)
        self.assertIn(self.peer(), named.s.policy.get(self.DOMAIN, 'missing_record_stakeholders'))
        self.assertEqual([e.entry_json for e in self.admission.chain().entries[:len(old_bytes)]], old_bytes)
        self.replay(pos)

    def test_h06_h07_answer_time_head_time_domain_and_two_exact_roots(self):
        first, _ = self.raise_root()
        second, _ = self.raise_root()
        a = self.answer(first, self.resolution(first, action='NOT_APPLICABLE')[0])
        self.assertIn('UNAUTHORIZED_HUMAN', self.disposition(a)['reasons'])
        # Designating another domain does not authorize this exact affected target.
        self.adoption([self.peer()], 'D3')
        b = self.answer(second, self.resolution(second, action='NOT_APPLICABLE')[0])
        self.assertIn('UNAUTHORIZED_HUMAN', self.disposition(b)['reasons'])
        prefix = self.w().s.n
        self.adoption([self.peer()])
        self.assertFalse(self.disposition(a)['effective'], 'later enrollment cannot authorize an earlier answer')
        self.assertFalse(self.disposition(b)['effective'])
        c = self.answer(first, self.resolution(first, action='NOT_APPLICABLE')[0])
        self.assertTrue(self.disposition(c)['effective'])
        self.assertEqual(self.root_row(first)['state'], 'RESOLVED')
        self.assertEqual(self.root_row(second)['effective_class'], 'BLOCKER')
        self.replay(prefix)
        before = self.frame_workflow().s.h
        removal_pos, showing = self.adoption([])
        self.assertFalse(self.disposition(c)['effective'])
        self.assertIn('UNAUTHORIZED_HUMAN', self.disposition(c)['reasons'])
        self.assertEqual(self.root_row(first)['effective_class'], 'BLOCKER')
        ctx = next(c for c in showing.showing['contexts'] if c['frame'] == self.x)
        shown = next(r for g in ctx['after']['gaps'] if g['target'] == self.target() for r in g['roots'] if r['gap'] == first)
        self.assertEqual(shown, self.root_row(first))
        old = self.frame_workflow(before)
        self.assertEqual(next(r for r in missing_record_source(old, self.target())['roots'] if r['gap'] == first)['state'], 'RESOLVED')
        self.replay(removal_pos - 1)

    def test_h06_unknown_authorship_and_h07_currentness_conflicts_and_recovery(self):
        self.adoption([self.peer()])
        root, _ = self.raise_root()
        no_attest = self.answer(root, self.resolution(root)[0], attest=False)
        self.assertIn('NONINDEPENDENT_SUBJECT', self.disposition(no_attest)['reasons'])
        a = self.answer(root, self.resolution(root)[0])
        b = self.answer(root, self.resolution(root, action='RECOVERED')[0])
        self.assertTrue(self.disposition(a)['effective'])
        self.assertTrue(self.disposition(b)['effective'])
        self.assertEqual(self.root_row(root)['state'], 'CONFLICT')
        tips = self.root_row(root)['tips']
        # A partial replacement is not all-tip reconciliation.
        c = self.answer(root, self.resolution(root, action='NOT_APPLICABLE', replaces=tips[:1])[0])
        self.assertEqual(self.root_row(root)['state'], 'CONFLICT')
        d = self.answer(root, self.resolution(root, action='NOT_APPLICABLE', replaces=self.root_row(root)['tips'])[0])
        self.assertEqual(self.root_row(root)['state'], 'RESOLVED')
        challenged = record('CHALLENGE', actor=self.human(), target={'record': d['id']},
                             fields={'blocking': True, 'serious': False, 'inquiry': 'EXPLORATORY'})
        self.assertIn(challenged['id'], self.send_human([challenged]).admitted)
        self.assertFalse(self.disposition(d)['effective'])
        self.assertEqual(self.root_row(root)['state'], 'CONFLICT')
        withdrawn = record('WITHDRAWAL', actor=self.human(), target={'record': challenged['id']})
        self.assertIn(withdrawn['id'], self.send_human([withdrawn]).admitted)
        self.assertEqual(self.root_row(root)['state'], 'RESOLVED')
        # Inherited RECOVERED evidence/current availability path, with the designated peer answering.
        clearance.AvailabilityRecovery.test_current_unavailable_observation_withdraws_recovery(self)
        self.replay()

    def test_h06_exact_question_join_and_nonanswer_prose_give_no_relief(self):
        self.adoption([self.peer()])
        root, _ = self.raise_root()
        # A different question target cannot be joined by prose or designation.
        inv, objects = self.resolution(root, action='NOT_APPLICABLE')
        wrong = {**inv, 'target': {**self.target(), 'subject': 'plan.work'}}
        question_objects = stored({'kind': 'MISSING_RECORD_QUESTION', 'version': 1,
                                   'target': self.target(), 'gaps': [root]})
        question = with_id({**record('HUMAN_QUESTION', target={'units': ['s1']}, actor=self.human(),
                            fields={'materiality': 'ROUTINE'}),
                    'refs': [{'store': 'LEDGER', 'digest': next(iter(question_objects)), 'media_type': 'application/json'}]})
        self.assertIn(question['id'], self.send_human([question], question_objects).admitted)
        attention = next(o for o in self.w().of_kind('HUMAN_ATTENTION') if o.target.get('report') == question['id'])
        answer_objects = stored({'kind': 'MISSING_RECORD_DISPOSITION', 'version': 1,
                                 'target': self.target(), 'resolutions': [wrong]})
        answer = record('HUMAN_DECISION', target={'obligation': attention.id}, actor=self.peer(), outcome='ANSWER',
                         fields={'content_ref': {'digest': next(iter(answer_objects))}})
        got = self.send_human([answer], answer_objects, self.peer(), self.private_b)
        self.assertNotIn(answer['id'], got.admitted)
        self.assertIn('REF_TARGET', dict(got.refused)[answer['id']])
        self.assertEqual(self.root_row(root)['effective_class'], 'BLOCKER')


    def test_h06_nonanswers_risk_override_and_prose_do_not_clear(self):
        self.adoption([self.peer()])
        clearance.SourceNegatives.test_a04_a07_blocked_provisional_root_and_non_answer_human_events_never_clear(self)

    def test_h06_recorded_asserter_and_subject_authorship_stay_disqualifying(self):
        self.adoption([self.peer()])
        root, original = self.raise_root()
        issued = self.dependent_issue([self.peer()])
        inv, objects = self.typed(state='UNKNOWN')
        inv['entries'] = original['fields']['slots']['missing_records']['entries']
        result, _ = self.review_return(issued, inv, objects, outcome='BLOCKED')
        self.assertIn(self.peer(), result['binding']['lineage'])
        root = {'result': result['id'], 'entry': 'missing'}
        answer = self.answer(root, self.resolution(root, action='NOT_APPLICABLE')[0])
        self.assertFalse(self.disposition(answer)['effective'])
        self.assertIn('NONINDEPENDENT_ASSERTER', self.disposition(answer)['reasons'])
        relation = self.gate_workflow().d.j
        self.assertFalse(relation.independent_of(answer['id'], frozenset({self.peer()})))
        self.assertFalse(relation.independent_of(answer['id'], frozenset({self.peer(), 'UNKNOWN'})))

    def test_h07_lost_retained_reason_and_h08_replay(self):
        self.adoption([self.peer()])
        clearance.HumanRetention.test_a03_nested_reason_retained_prefix_bounded_cold_and_loss_restore_root(self)

    def test_h07_current_trust_revocation_and_revoked_signer(self):
        self.adoption([self.peer(), 'human:unknown'])
        root, _ = self.raise_root()
        answer = self.answer(root, self.resolution(root, action='NOT_APPLICABLE')[0])
        self.assertTrue(self.disposition(answer)['effective'])
        self.lifecycle('RETIRE', {'role': 'HUMAN', 'id': self.peer(), 'public_key': self.public_b})
        self.assertFalse(self.disposition(answer)['effective'])
        self.assertIn('UNAUTHORIZED_HUMAN', self.disposition(answer)['reasons'])
        self.assertEqual(self.root_row(root)['effective_class'], 'BLOCKER')
        # The designation cannot authenticate a retired key for a new ANSWER.
        disposition = stored({'kind': 'MISSING_RECORD_DISPOSITION', 'version': 1, 'target': self.target(),
                             'resolutions': [self.resolution(root, action='NOT_APPLICABLE')[0]]})
        rec = with_id({**answer, 'provenance': {'attempt': 99}})
        got = self.send_human([rec], disposition, self.peer(), self.private_b)
        self.assertNotIn(rec['id'], got.admitted)
        self.assertIn('AUTH_ENVELOPE', got.reasons)
        self.replay()


class StakeholdersD2(Stakeholders):
    DOMAIN = 'D2'


@without_inherited
class DualRole(StakeholderFixture):
    def extra_policy(self):
        return super().extra_policy().replace('gate_holders = [', f'gate_holders = ["{self.peer()}", ')

    def test_h06_holder_only_and_separately_designated_dual_role(self):
        root, _ = self.raise_root()
        self.assertIn(self.peer(), self.gate_workflow().s.policy.get(self.DOMAIN, 'gate_holders'))
        a = self.answer(root, self.resolution(root, action='NOT_APPLICABLE')[0])
        self.assertIn('UNAUTHORIZED_HUMAN', self.disposition(a)['reasons'])
        self.adoption([self.peer()])
        b = self.answer(root, self.resolution(root, action='NOT_APPLICABLE')[0])
        self.assertTrue(self.disposition(b)['effective'])
        self.assertEqual(self.root_row(root)['state'], 'RESOLVED')


@without_inherited
class PeerAuthored(StakeholderFixture):
    def issue_for(self, *args, **kw):
        original = self.issuer.issue
        def issue(**fields):
            return original(**{**fields, 'input_sessions': [self.peer()]})
        with mock.patch.object(self.issuer, 'issue', side_effect=issue):
            return super().issue_for(*args, **kw)

    def test_h06_known_subject_author_cannot_self_attest_as_stakeholder(self):
        self.adoption([self.peer()])
        root, _ = self.raise_root()
        self.assertIn(self.peer(), self.result['binding']['lineage'])
        answer = self.answer(root, self.resolution(root, action='NOT_APPLICABLE')[0])
        self.assertFalse(self.disposition(answer)['effective'])
        self.assertIn('NONINDEPENDENT_SUBJECT', self.disposition(answer)['reasons'])


@without_inherited
class ProtectedCandidate(StakeholderFixture):
    def test_h02_a_candidate_policy_edit_cannot_enact_the_stakeholder_list(self):
        _, issued, _ = self.dispatch()
        inv, objects = self.typed()
        self.review_return(issued, inv, objects, passing=True)
        w = self.frame_workflow()
        acceptance = at_schema(self.plan_acceptance(items=[{'unit': i.unit, 'rev': w.s.cur(i.unit)} for i in w.items.all]))
        attestation = record('NON_AUTHORSHIP_ATTESTATION', target={'record': acceptance['id']},
                              actor=self.human(), outcome='NOT_AUTHOR')
        self.assertIn(acceptance['id'], self.send_human([acceptance, attestation]).admitted)
        w = self.frame_workflow()
        late = next(i.obligation for i in w.items.all if i.unit == 'plan.work.late')
        self.o, self.item = late, 'plan.work.late'
        issued = self.issue_for(late)
        h = self.w().s.h
        policy = h.ruleset(h.last)['policy']
        data = h.objects[policy].decode() + '\nmissing_record_stakeholders = ' + json.dumps([self.peer()]) + '\n'
        from .test_gate_lift_l8i_integration import AUTHOR_SLOTS
        inv, objects = self.typed()
        result, _ = self.submission(issued, {'.ssds/policy.toml': data},
                  {**AUTHOR_SLOTS, 'missing_records': inv, 'revision_assessments': {'none': 'NONE_MADE'}})
        submitted = self.admit(self.signed(issued, [result], extra={'objects': objects}))
        self.assertIn(result['id'], submitted.admitted, submitted)
        from ssds.dispatcher import integration_request
        request = integration_request(issued, result['target']['candidate'], self.last().position, self.head())
        before = self.head()
        got = self.composed().admit(request)
        self.assertEqual(got.decision, 'REJECT', got)
        self.assertIn('AUTH_PROTECTED', got.reasons, got)
        self.assertEqual(self.head(), before)
        self.assertEqual(self.w().s.h.ruleset(self.w().s.n)['policy'], policy)
        self.assertNotIn(self.peer(), self.w().s.policy.get(self.DOMAIN, 'missing_record_stakeholders'))


@without_inherited
class AnswerCurrency(StakeholderFixture):
    def test_h07_withdrawn_and_stale_answer_restore_the_exact_root(self):
        self.adoption([self.peer()])
        root, _ = self.raise_root()
        answer = self.answer(root, self.resolution(root, action='NOT_APPLICABLE')[0])
        self.assertTrue(self.disposition(answer)['effective'])
        withdrawn = stored({'statement': 'prior disposition withdrawn; generic content grants no relief'})
        # HUMAN_DECISION is corrected through its existing authorized supersession, not a new WITHDRAWAL kind.
        withdrawal = with_id({**answer, 'supersedes': [answer['id']],
                              'fields': {'content_ref': {'digest': next(iter(withdrawn))}}})
        self.assertIn(withdrawal['id'], self.send_human([withdrawal], withdrawn, self.peer(), self.private_b).admitted)
        self.assertFalse(self.disposition(answer)['effective'])
        self.assertEqual(self.root_row(root)['effective_class'], 'BLOCKER')
        answer = self.answer(root, self.resolution(root, action='NOT_APPLICABLE')[0])
        policy_rev = self.w().s.view.rev('ssds.policy')
        corrected = with_id({**answer, 'supersedes': [answer['id']], 'basis': [
            {'mode': 'content', 'target': {'unit': 'ssds.policy', 'rev': policy_rev}, 'class': 'EXACT'}]})
        attestation = record('NON_AUTHORSHIP_ATTESTATION', target={'record': corrected['id']},
                              actor=self.peer(), outcome='NOT_AUTHOR')
        got = self.send_human([corrected, attestation], actor=self.peer(), private=self.private_b)
        self.assertIn(corrected['id'], got.admitted, got)
        self.assertTrue(self.disposition(corrected)['effective'])
        from ._fixtures import commit
        path = self.product / '.ssds/policy.toml'
        path.write_text(path.read_text() + '\n# Inert observed policy-file edit changes content basis only.\n')
        self.baseline = commit(self.product, 'fixture content premise moves')
        self.admission.admit(self.human_request(), self.baseline)
        self.assertFalse(self.disposition(corrected)['effective'])
        self.assertIn('SOURCE_NOT_CURRENT', self.disposition(corrected)['reasons'])
        self.assertEqual(self.root_row(root)['effective_class'], 'BLOCKER')
        self.replay()


@without_inherited
class SameRequest(DualRole):
    def test_h06_a_co_submitted_answer_cannot_clear_the_current_gate_request(self):
        from .test_gate_slice2b import GateFrame
        self.adoption([self.peer()])
        root, _ = self.raise_root()
        GateFrame.cover(self)
        question_objects = stored({'kind': 'MISSING_RECORD_QUESTION', 'version': 1,
                                   'target': self.target(), 'gaps': [root]})
        question = with_id({**record('HUMAN_QUESTION', target={'units': ['s1']}, actor=self.peer(),
                                     fields={'materiality': 'ROUTINE'}),
                  'refs': [{'store': 'LEDGER', 'digest': next(iter(question_objects)), 'media_type': 'application/json'}]})
        self.assertIn(question['id'], self.send_human([question], question_objects, self.peer(), self.private_b).admitted)
        attention = next(o for o in self.w().of_kind('HUMAN_ATTENTION') if o.target.get('report') == question['id'])
        answer_objects = stored({'kind': 'MISSING_RECORD_DISPOSITION', 'version': 1, 'target': self.target(),
                                 'resolutions': [self.resolution(root, action='NOT_APPLICABLE')[0]]})
        answer = record('HUMAN_DECISION', target={'obligation': attention.id}, actor=self.peer(), outcome='ANSWER',
                         fields={'content_ref': {'digest': next(iter(answer_objects))}})
        attestation = record('NON_AUTHORSHIP_ATTESTATION', target={'record': answer['id']},
                              actor=self.peer(), outcome='NOT_AUTHOR')
        shown = self.shown(actor=self.peer())
        gate = shown['records'][0]
        combined = {**shown, 'records': [gate, answer, attestation],
                    'objects': shown['objects'] | self.fixture_objects | answer_objects}
        got = self.admit(self.sign(combined, self.private_b, self.peer()))
        self.assertNotIn(answer['id'], got.admitted, 'the rejected request salvages only never-lost records')
        self.assertNotIn(gate['id'], got.admitted, got)
        self.assertIn('OBLIGATION_GATE_MISSING_RECORDS', dict(got.refused)[gate['id']])
        self.assertEqual(self.root_row(root)['effective_class'], 'BLOCKER')
        # Admit the ANSWER separately; only a later gate request may consume it.
        standalone = self.send_human([answer, attestation], answer_objects, self.peer(), self.private_b)
        self.assertIn(answer['id'], standalone.admitted, standalone)
        self.assertEqual(self.root_row(root)['state'], 'RESOLVED')
