"""L8h R173-R180: S-7 expected outcomes from the settled register and eleven model cases.
Pure Scenario chains test derivation; signed requests and real Dispatcher/Publisher test their own boundaries.
"""
from __future__ import annotations
import unittest
from ssds.derivation import Workflow, queries, F, T
from ssds.ledger.read import with_id
from ssds.ledger.schema import record_violations
from ssds.admission.checks import guarded_member
from ssds.admission.engine import Admission
from ssds.admission.request import shadow_boundary, BoundaryRefused
from . import test_phase_g_step8a as a
from . import test_phase_g_step8b as b
from . import test_phase_g_step8c_ii as c
from . import test_phase_g_step8d as d
from . import test_gate_lift_l7f as pf
from . import test_briefs
from ._fixtures import record, commit
from ._scenario import Scenario, HUMAN

from .test_gate_lift_l7e import Lifted
from .test_lint import item_block, SECONDARY
from .test_phase_g_step8a import external
from ._scenario import attested, content, on_record
from ssds.dispatcher.consult import consult
from ssds.cli import HomeAccess
from ssds.ledger.qualification import lineage_witnesses

NEWER = {**b.OF, 'rev': 'sha256:' + '9' * 64}


def scenario(policy='schema = 1\n', two=False, pin=None):
    return Scenario(a.MANIFEST + a.external(pin or a.GIT)
                    + (a.external(a.GIT, 'second') if two else ''), a.FILES, policy=policy)


def observe(sc, outcome='ACCEPTED', newer=None, subject='model', **changes):
    fields = dict(b.FORMS[outcome])
    if newer is not None: fields['newer'] = newer
    rec = record('EXTERNAL_CONSULTATION', target=sc.triple(subject), outcome=outcome,
                 actor='machinery:dispatcher@fixture', actor_class='MACHINERY', fields=fields,
                 reason=b.reason_of(outcome, fields), **changes)
    rec = with_id({**rec, "recorded_at": f"2026-11-13T00:00:{sc.position:02d}Z"})
    sc.admit(rec)
    return rec


def updates(w):
    return [o for o in w.obligations if o.kind == 'COORDINATE' and 'external' in o.target]


def reconsults(w):
    return [o for o in w.obligations if o.kind == 'RECONSULT']


class Triggers(unittest.TestCase):
    def test_reconsult_when_none_stands(self):
        sc = scenario(); w = Workflow(sc.derive()); (o,) = reconsults(w)
        self.assertEqual((o.target, o.holder, o.params), (sc.triple('model'), 'DISPATCHER', {}))
        self.assertEqual(queries.external(w, 'model')['triggers'], ['NO_STANDING_CONSULTATION'])
        self.assertEqual(w.readiness(o).state, 'READY')
        text = test_briefs.renderer(w).brief(o).text
        self.assertIn('mechanical Dispatcher duty', text)
        self.assertIn(a.GIT['git'], text)
        self.assertIn('blocks nothing', text)

    def test_reconsult_after_unqualified(self):
        sc = scenario(); first = observe(sc); last = observe(sc, 'UNQUALIFIED')
        w = Workflow(sc.derive())
        self.assertEqual(queries.external(w, 'model')['latest']['record'], last['id'])
        self.assertEqual(len(reconsults(w)), 1)
        self.assertGreater(w.d.base(first['id']), F)

    def test_default_accepted_and_adverse_no_automatic_reconsult(self):
        for outcome in b.FORMS:
            if outcome == 'UNQUALIFIED': continue
            with self.subTest(outcome):
                sc = scenario(); observe(sc, outcome)
                for _ in range(4): sc.admit()
                self.assertEqual(reconsults(Workflow(sc.derive())), [])

    def test_policy_positions_inclusive_and_applies_to_adverse(self):
        for outcome in b.FORMS:
            with self.subTest(outcome):
                sc = scenario('schema = 1\n[external]\nreconsult_after = 2\n')
                observe(sc, outcome); sc.admit()
                self.assertNotIn('POLICY_AGE', queries.external(Workflow(sc.derive()), 'model')['triggers'])
                sc.admit(); w = Workflow(sc.derive())
                self.assertIn('POLICY_AGE', queries.external(w, 'model')['triggers'])
                self.assertEqual(len(reconsults(w)), 1)

    def test_non_git_and_wrong_subject_are_not_consulted(self):
        for pin in a.FORMS[1:]:
            self.assertEqual(reconsults(Workflow(scenario(pin=pin).derive())), [])
        w = Workflow(scenario().derive())
        self.assertIsNone(queries.external(w, 'missing'))
        self.assertIsNone(queries.external(w, 'code'))

    def test_tie_and_supersession(self):
        sc = scenario()
        one = record('EXTERNAL_CONSULTATION', target=sc.triple('model'), outcome='ACCEPTED',
                     fields=b.FORMS['ACCEPTED'], actor='machinery:dispatcher@a', actor_class='MACHINERY')
        two = with_id({**one, 'recorded_at': '2026-11-13T00:00:00Z'})
        sc.admit(two, one)
        self.assertEqual(queries.external(Workflow(sc.derive()), 'model')['latest']['record'], max(one['id'],two['id']))
        later = observe(sc, 'NOT_ACCEPTED', supersedes=[one['id'],two['id']])
        self.assertEqual([r['record'] for r in queries.external(Workflow(sc.derive()),'model')['consultations']], [later['id']])

    def test_blocked_and_revoked_observations(self):
        for outcome, expected in [('UPHELD', F), ('DISMISSED', T)]:
            sc = scenario(); observation = observe(sc)
            ch = record('CHALLENGE', target={'record': observation['id']}, fields={'serious': False, 'blocking': True, 'inquiry': 'CONFIRMATORY'})
            sc.admit(ch)
            self.assertEqual(queries.external(Workflow(sc.derive()), 'model')['consultations'], [])
            sc.admit(record('ADJUDICATION', target={'record': ch['id']}, outcome=outcome))
            self.assertEqual(sc.derive().base(observation['id']), expected)


class Advisory(unittest.TestCase):
    def test_newer_revision_is_advisory_with_distinct_local_keys(self):
        sc = scenario(two=True); observe(sc,newer=NEWER); observe(sc,newer=NEWER,subject='second')
        w = Workflow(sc.derive()); os = updates(w)
        self.assertEqual(len(os), 2); self.assertNotEqual(os[0].id,os[1].id)
        self.assertEqual({o.target['external'] for o in os}, {'model','second'})
        self.assertNotEqual(sc.triple('model')['rev'], b.OF['rev'])
        for o in os:
            self.assertEqual(w.briefing.decision_outcomes(o), ['AMEND','DECLINE','ESCALATE'])
            self.assertEqual((o.holder,o.params), ('HUMAN',{}))
            text = test_briefs.renderer(w).brief(o).text
            self.assertIn('AMEND unavailable', text); self.assertIn('blocks nothing', text)
            self.assertIn(NEWER['rev'], text); self.assertNotIn(o.id,w.binding_index())

    def test_scope_only_unequal_triple_does_not_mean_newer_revision(self):
        sc = scenario(); rec = observe(sc,newer={**b.OF,'scope_id':'sha256:'+'a'*64})
        self.assertEqual(record_violations(rec),[])
        self.assertEqual(updates(Workflow(sc.derive())),[])

    def test_declining_answers_without_latching(self):
        sc = scenario(); observe(sc,newer=NEWER); (o,) = updates(Workflow(sc.derive()))
        sc.admit(record('COORDINATION_DECISION',target={'records':[o.id]},outcome='DECLINE',
                        reason=['NOT_NEEDED'],fields={'tasks':[]},actor=HUMAN))
        self.assertEqual(updates(Workflow(sc.derive())),[])
        observe(sc,newer={**NEWER,'rev':'sha256:'+'8'*64})
        self.assertNotEqual(updates(Workflow(sc.derive()))[0].id,o.id)

    def test_invalid_outcome_and_unbound_agent_do_not_answer(self):
        for outcome, actor, actor_class in [('PARTITION',HUMAN,'HUMAN'),('DECLINE','agent:other/1','AGENT')]:
            sc = scenario(); observe(sc,newer=NEWER); (o,) = updates(Workflow(sc.derive()))
            sc.admit(record('COORDINATION_DECISION',target={'records':[o.id]},outcome=outcome,
                            fields={'tasks':[]},reason=['fixture'],actor=actor,actor_class=actor_class))
            self.assertEqual([x.id for x in updates(Workflow(sc.derive()))],[o.id])

    def test_later_without_newer_retires_then_same_id_returns(self):
        for outcome in ('ACCEPTED','UNQUALIFIED'):
            sc = scenario(); observe(sc,newer=NEWER); (o,) = updates(Workflow(sc.derive()))
            observe(sc,outcome)
            self.assertEqual(updates(Workflow(sc.derive())),[])
            observe(sc,newer=NEWER)
            self.assertEqual([x.id for x in updates(Workflow(sc.derive()))],[o.id])


class Producer(unittest.TestCase):
    def setUp(self):
        self.f = d.Consultation('runTest'); self.f.setUp(); self.addCleanup(self.f.doCleanups)

    def advance(self, accept=True):
        p = self.f.producer
        (p.product/'guide.md').write_text('# Guide\n\n## Introduction\n\nNew guide.\n')
        new = commit(p.product,'producer revision')
        Admission(p.home,'demo',p.trees,product=p.product).absorb(p.entries(),new)
        if accept: p.accept(reason=['newer'])
        return self.f.producer_triple()

    def test_newer_recorded_only_when_different_same_qualified_derivation(self):
        f=self.f; f.producer.accept(); f.run_consult(); self.assertNotIn('newer',f.last()['fields'])
        expected=self.advance(); before=(d.snapshot(f.producer.home.root),d.snapshot(f.producer.product))
        got=f.run_consult(); self.assertEqual((got.decision,got.refused),('ACCEPT',()))
        rec=f.last(); self.assertEqual(rec['fields']['newer'],expected); self.assertNotEqual(rec['fields']['of'],expected)
        self.assertEqual((d.snapshot(f.producer.home.root),d.snapshot(f.producer.product)),before)
        self.assertEqual(updates(Workflow(f.state()))[0].target['newer'],expected)

    def test_unaccepted_tip_retires_advisory_but_old_import_remains(self):
        f=self.f; f.producer.accept(); self.advance(); f.run_consult()
        imported=f.importing(f.last()['id']); f.as_human(imported)
        self.assertEqual(f.state().valid('model'),T)
        p=f.producer; (p.product/'guide.md').write_text('# Guide\n\nThird, unaccepted tip.\n')
        new=commit(p.product,'unaccepted tip'); Admission(p.home,'demo',p.trees,product=p.product).absorb(p.entries(),new)
        f.run_consult(); self.assertEqual(f.last()['outcome'],'ACCEPTED'); self.assertNotIn('newer',f.last()['fields'])
        self.assertEqual(updates(Workflow(f.state())),[]); self.assertEqual(f.state().current(imported['id']),T)

    def test_retraction_invalidates_import_and_carries_no_newer(self):
        f=self.f; accepted=f.producer.accept(); f.run_consult()
        old=f.last(); imported=f.importing(old['id']); f.as_human(imported)
        f.producer.accept(outcome='FAIL',supersedes=[accepted]); f.run_consult(); rec=f.last()
        self.assertEqual(rec['outcome'],'NOT_ACCEPTED'); self.assertNotIn('newer',rec['fields'])
        self.assertIn(old['id'],rec['supersedes']); self.assertEqual(f.state().current(imported['id']),F)
        self.assertEqual(updates(Workflow(f.state())),[])


class _ExternalFixture(c.External):
    def newer(self):
        rec=self.consultation()
        return with_id({**rec,'fields':{**rec['fields'],'newer':NEWER}})


class AtAdmission(_ExternalFixture):
    def test_schema_valid_newer_is_admitted_other_guards_remain(self):
        rec=self.newer(); self.assertEqual(record_violations(rec),[]); self.assertFalse(guarded_member(rec))
        self.assertEqual(self.dispatch(rec),(True,())); (o,)=updates(Workflow(self.state()))
        answer=record('COORDINATION_DECISION',target={'records':[o.id]},outcome='DECLINE',
                      reason=['NOT_NEEDED'],fields={'tasks':[]},actor=self.human())
        self.assertIn(answer['id'],self.as_human(answer).admitted); self.assertEqual(updates(Workflow(self.state())),[])
        self.assertTrue(guarded_member(record('TASK_RESULT',target={'task':'not-issued'},fields={'offers':['sha256:'+'a'*64]})))

    def test_newer_requires_the_current_local_pin_repository(self):
        rec = self.newer()
        rec = with_id({**rec, 'fields': {**rec['fields'], 'repository': 'file:///fixture/wrong.git'}})
        self.assertEqual(record_violations(rec), [])
        self.assertEqual(self.dispatch(rec), (False, ('REF_TARGET',)))
        self.assertEqual(updates(Workflow(self.state())), [])

    def test_escalation_answers_but_attention_answer_stays_refused(self):
        self.assertEqual(self.dispatch(self.newer()),(True,())); (o,)=updates(Workflow(self.state()))
        dec=record('COORDINATION_DECISION',target={'records':[o.id]},outcome='ESCALATE',fields={'tasks':[]},actor=self.human())
        self.assertIn(dec['id'],self.as_human(dec).admitted); w=Workflow(self.state())
        (attention,)=[x for x in w.obligations if x.kind=='HUMAN_ATTENTION' and x.target.get('escalated')==dec['id']]
        self.assertEqual(w.readiness(attention).state,'WAITING')
        answer=record('HUMAN_DECISION',target={'obligation':attention.id},outcome='ANSWER',actor=self.human())
        self.assertNotIn(answer['id'],self.as_human(answer).admitted); self.assertEqual(updates(Workflow(self.state())),[])

    def test_f1_still_refuses_newer(self):
        rec=self.newer(); boundary=Admission(self.home,'demo',self.trees,entry_policy=shadow_boundary)
        req=self.issuer.sign(self.request([rec],base_position=len(self.entries())-1))
        with self.assertRaises(BoundaryRefused): boundary.admit(req,self.baseline)


class _PrincipalFixture(pf.Principal):
    EXTRA_UNITS=pf.Principal.EXTRA_UNITS+a.external(a.GIT)
    def extra_policy(self): return super().extra_policy()+'[workflow]\nstanding_plan = "plan.work"\n'
    def offer_newer(self):
        s=self.w().s
        rec=record('EXTERNAL_CONSULTATION',target=dict(zip(('subject','scope_id','rev'),s.subject_triple('model'))),
                   outcome='ACCEPTED',actor=f'machinery:dispatcher@{self.issuer.key_id}',actor_class='MACHINERY',
                   fields={**b.FORMS['ACCEPTED'],'repository':a.GIT['git'],'newer':NEWER})
        got=self.admit(self.issuer.sign(self.request([rec],base_position=len(self.entries())-1)))
        self.assertIn(rec['id'],got.admitted,got)
        return updates(self.w())[0]

class PrincipalUpdates(_PrincipalFixture):
    def test_real_principal_amend_and_post_answer_contract(self):
        o=self.offer_newer(); self.assertEqual((o.holder,o.plan),('PRINCIPAL','plan.work'))
        req,result,dec,x,candidate,issued=self.principal(o); got=self.put(req)
        self.assertIn(dec['id'],got.admitted,got); self.assertEqual(self.section()['integrates'],x)
        self.assertEqual(self.ref(),candidate); self.assertEqual(updates(self.w()),[])
        conf=self.w().conformance(result['id'])
        self.assertEqual(conf.bound.plan,'plan.work'); self.assertEqual(conf.contract[0].write_scope,('plan.work',))
        self.assertNotIn(o.id,self.w().binding_index())
        # Dependency tripwire: Reports must not ask its own answer's result conformance.
        # This instruments a forbidden dependency, not a substitute semantic oracle.
        from unittest import mock
        from ssds.derivation.reports import Reports
        w = self.w()
        with mock.patch.object(w, 'conformance', wraps=w.conformance) as reader:
            self.assertEqual(Reports(w)._newer_externals(), [])
        self.assertNotIn(result['id'], [call.args[0] for call in reader.call_args_list])


class MoreStanding(unittest.TestCase):
    def test_provisional_base_is_displayed_without_upgrade(self):
        sc=scenario(); obs=observe(sc,newer=NEWER)
        ch=record('CHALLENGE',target={'record':obs['id']},fields={'blocking':True,'serious':False,'inquiry':'CONFIRMATORY'})
        sc.admit(ch)
        sc.admit(record('RISK_OVERRIDE',target={'record':ch['id']},fields={'continuation':{'subjects':['model'],'items':[],'kinds':[]}}))
        w=Workflow(sc.derive()); facts=queries.external(w,'model')
        self.assertEqual(facts['latest']['base'],'P')
        (o,)=updates(w)
        self.assertIn('provisional',test_briefs.renderer(w).brief(o).text)
        self.assertEqual(w.d.base(obs['id']),1)

    def test_pin_moved_and_frames_use_current_triple_without_io(self):
        from ssds.derivation.frames import Frame, Transformation, frame_state
        from ssds.derivation.support import Support
        from ssds.ledger.read import transformation_id
        from ._fixtures import tree
        sc=scenario(); observe(sc,newer=NEWER)
        original=Workflow(sc.derive()); self.assertEqual(len(updates(original)),1)
        target=sc.add_tree(tree(sc.files,sc.manifest.replace(a.GIT['commit'],'e'*40)))
        x=Transformation(transformation_id(sc.head,target),sc.head,target,())
        state=frame_state(original.s.h,original.s.n,x.id,original.s,transformation=x)
        self.assertIsNotNone(state)
        framed=Workflow(Support(state))
        self.assertEqual(updates(framed),[])
        self.assertEqual(len(reconsults(framed)),1)
        self.assertEqual(len(updates(original)),1)


class Compromised(_ExternalFixture):
    def test_compromise_retires_observation_and_advisory(self):
        rec=self.newer(); self.assertEqual(self.dispatch(rec),(True,()))
        position=self.state().s.position_of(rec['id'])
        self.lifecycle('COMPROMISED',self.issuer.trust_root(),from_position=position)
        w=Workflow(self.state())
        self.assertEqual(queries.external(w,'model')['consultations'],[])
        self.assertEqual(updates(w),[])
        self.assertEqual(len(reconsults(w)),1)


class HumanAndHistorical(_PrincipalFixture):
    def test_records_only_amend_is_refused(self):
        o=self.offer_newer()
        rec=record('COORDINATION_DECISION',target={'records':[o.id]},outcome='AMEND',fields={'tasks':[]},actor=self.human())
        got=self.by_human(rec)
        self.assertNotIn(rec['id'],got.admitted)
        self.assertIn('OBLIGATION_PLAN_CHANGE_MISSING',dict(got.refused)[rec['id']])
        self.assertEqual([x.id for x in updates(self.w())],[o.id])

    def test_signed_principal_amend_without_plan_candidate_is_refused(self):
        obligation = self.offer_newer()
        issued = self.issue_for(obligation)
        result = self.bind(record('TASK_RESULT', target={'task': issued.envelope['task_id']},
                                  outcome='COMPLETE', fields={'slots': dict(pf.CLAIMS)}), issued)
        answer = self.bind(record('COORDINATION_DECISION', target={'records': [obligation.id]},
                                  outcome='AMEND', fields={'tasks': []}), issued)
        decision = self.admit(self.signed(issued, [result, answer]))
        self.assertNotIn(answer['id'], decision.admitted, decision)
        self.assertIn('OBLIGATION_PLAN_CHANGE_MISSING', dict(decision.refused)[answer['id']])
        self.assertEqual([o.id for o in updates(self.w())], [obligation.id])

    def test_retired_condition_refuses_inflight_principal_answer(self):
        o=self.offer_newer(); issued=self.issue_for(o)
        req,result,dec,x,candidate,_=self.principal(o,issued=issued)
        sc=self.w().s
        observation=record('EXTERNAL_CONSULTATION',target=dict(zip(('subject','scope_id','rev'),sc.subject_triple('model'))),
            outcome='UNQUALIFIED',actor=f'machinery:dispatcher@{self.issuer.key_id}',actor_class='MACHINERY',fields=b.FORMS['UNQUALIFIED'])
        got=self.admit(self.issuer.sign(self.request([observation],base_position=len(self.entries())-1)))
        self.assertIn(observation['id'],got.admitted,got)
        self.assertEqual(updates(self.w()),[])
        got=self.put(req)
        self.assertNotIn(dec['id'],got.admitted)
        self.assertTrue('OBLIGATION_NOT_DERIVED' in got.reasons or 'OBLIGATION_NOT_DERIVED' in dict(got.refused).get(dec['id'],()))


REPOSITORY = 'file:///fixture/l8h-producer.git'

class _IntegratedProducer(Lifted):
    BLOCK = item_block(kind='DOCUMENT', write_scope='["src/"]', affected='["src/"]',
                       o1_verifier='"REVIEW"', secondary=SECONDARY, dependencies='{}')
    FILES_X = {'src/solver.py': 'def step():\n    # governed D4 documentation update\n    return 1\n'}
    def spec(self, **kw):
        kw.setdefault('repositories', (REPOSITORY,))
        return super().spec(**kw)

class _IntegratedConsumer(Lifted):
    BLOCK = item_block(kind='DOCUMENT', write_scope='["ssds.manifest", "model"]',
                       affected='["ssds.manifest", "model"]', o1_verifier='"REVIEW"',
                       secondary='[]', dependencies='{}')
    NEW_COMMIT = None
    def submission(self, issued, files=None, slots=None):
        manifest = (self.product / '.ssds/manifest.toml').read_text()
        changed = manifest.replace(self.OLD_COMMIT, self.NEW_COMMIT)
        self.assertNotEqual(changed, manifest)
        return super().submission(issued, {'.ssds/manifest.toml': changed}, slots)

class MultiRepository(unittest.TestCase):
    def test_two_governed_integrations(self):
        self.data = {}
        p = _IntegratedProducer('runTest'); p.setUp(); self.addCleanup(p.doCleanups)
        old_commit = p.baseline
        old_accepted = self.accept(p, 'src')
        self.data['producer_old_acceptance'] = old_accepted
        self.data['producer_before'] = self.summary(p)
        _, pn, _, pc = p.integrated()
        self.assertEqual(p.ref(), pc)
        self.prove_integration(p, pn, 'producer')
        self.assertNotEqual(pc, old_commit)
        new_accepted = self.accept(p, 'src')
        self.data['producer_new_acceptance'] = new_accepted
        self.data['producer_new_triple'] = self.triple(p, 'src')
        pin = {'git': REPOSITORY, 'commit': old_commit, 'path': 'src'}
        _IntegratedConsumer.EXTRA_UNITS = external(pin)
        _IntegratedConsumer.OLD_COMMIT, _IntegratedConsumer.NEW_COMMIT = old_commit, pc
        c = _IntegratedConsumer('runTest'); c.setUp(); self.addCleanup(c.doCleanups)
        self.data['consumer_before'] = self.summary(c)
        old_pin = c.derive().s.view.structure.units['model'].scope[0].to_json()
        self.assertEqual(old_pin, pin)
        old_consult = self.consult_and_import(c, p)
        self.data['consumer_old_import'] = old_consult
        self.assertEqual(c.derive().valid('model'), T)
        self.assertEqual(updates(Workflow(c.derive()))[0].target['newer'], self.triple(p, 'src'))
        # The producer's newer acceptance does not remove the old pinned acceptance.
        self.assertEqual(c.derive().s.record(old_consult['consultation'])['fields']['of']['rev'],
                         p.derive().s.record(old_accepted)['target']['rev'])
        _, cn, _, cc = c.integrated()
        self.assertEqual(c.ref(), cc)
        self.prove_integration(c, cn, 'consumer')
        s = c.derive().s
        new_pin = s.view.structure.units['model'].scope[0].to_json()
        self.assertEqual(new_pin, {**pin, 'commit': pc})
        self.assertNotEqual(self.triple(c, 'model'), c.derive().s.record(old_consult['consultation'])['target'])
        self.assertEqual(c.derive().acceptances('model'), [])
        self.assertEqual(updates(Workflow(c.derive())), [])
        # R177/Tests1: a pure frame can restore the old pin/observation and preview an advisory;
        # its answer remains unauthorized at the actual held head, where that condition is absent.
        from ssds.derivation.frames import Transformation, frame_state
        from ssds.derivation.support import Support
        from ssds.ledger.read import transformation_id
        admitted = c.derive()
        x = Transformation(transformation_id(c.head(), c.baseline), c.head(), c.baseline, ())
        framed = frame_state(admitted.s.h, admitted.s.n, x.id, admitted.s, transformation=x)
        self.assertIsNotNone(framed)
        (preview,) = updates(Workflow(Support(framed)))
        self.assertEqual(preview.target, {'external': 'model', 'newer': self.triple(p, 'src')})
        answer = record('COORDINATION_DECISION', target={'records': [preview.id]},
                        outcome='DECLINE', fields={'tasks': []}, reason=['NOT_NEEDED'], actor=c.human())
        refused = c.by_human(answer)
        self.assertNotIn(answer['id'], refused.admitted, refused)
        self.assertIn('OBLIGATION_NOT_DERIVED', dict(refused.refused)[answer['id']])
        self.assertEqual(updates(Workflow(c.derive())), [])
        self.data['consumer_new_pin'] = new_pin
        self.data['consumer_new_import'] = self.consult_and_import(c, p)
        self.assertEqual(c.derive().valid('model'), 2)
        retracted = record('ACCEPTANCE', target=self.triple(p, 'src'), outcome='FAIL', actor=p.human(),
                           basis=[content('src', self.triple(p, 'src')['rev'])], supersedes=[new_accepted])
        self.assertIn(retracted['id'], p.by_human(*attested(retracted)).admitted)
        access = HomeAccess(p.home, 'demo')
        got = consult(c.derive(), c.issuer, c.admit, 'model', expected=access.chain().entries[0].digest,
                      read_chain=access.chain, read_reports=lambda ch: access.witness_reports(lineage_witnesses(ch)),
                      trees=p.trees, recorded_at='2026-11-13T18:01:00Z', governs={'mode':'LEGACY','protocol':'7.2.1'}, ancestry=p.graph)
        self.assertEqual(got.decision, 'ACCEPT', got)
        self.assertEqual(c.derive().current(self.data['consumer_new_import']['import']), F)
        self.assertEqual(updates(Workflow(c.derive())), [])
        self.data['producer_after'] = self.summary(p)
        self.data['consumer_after'] = self.summary(c)

    def triple(self, f, subject):
        return dict(zip(('subject', 'scope_id', 'rev'), f.derive().s.subject_triple(subject)))

    def accept(self, f, subject):
        t = self.triple(f, subject)
        r = record('ACCEPTANCE', target=t, outcome='PASS', actor=f.human(), basis=[content(subject, t['rev'])])
        d = f.by_human(*attested(r))
        self.assertIn(r['id'], d.admitted, d)
        return r['id']

    def consult_and_import(self, c, p):
        access = HomeAccess(p.home, 'demo')
        d = consult(c.derive(), c.issuer, c.admit, 'model', expected=access.chain().entries[0].digest,
                    read_chain=access.chain,
                    read_reports=lambda chain: access.witness_reports(lineage_witnesses(chain)),
                    trees=p.trees, recorded_at='2026-11-13T18:00:00Z',
                    governs={'mode': 'LEGACY', 'protocol': '7.2.1'}, ancestry=p.graph)
        self.assertEqual(d.decision, 'ACCEPT', d)
        rid = next(r for r in d.admitted if c.derive().s.record(r)['kind'] == 'EXTERNAL_CONSULTATION')
        rec = c.derive().s.record(rid)
        self.assertEqual(rec['outcome'], 'ACCEPTED')
        pin = c.derive().s.view.structure.units['model'].scope[0].to_json()
        if pin['commit'] != p.head():
            self.assertEqual(rec['fields']['newer'], self.triple(p, 'src'))
        else:
            self.assertNotIn('newer', rec['fields'])
        t = self.triple(c, 'model')
        imp = record('EXTERNAL_ACCEPTANCE', target=t, outcome='IMPORTED', actor=c.human(),
                     basis=[content('model', t['rev']), on_record(rid)])
        accepted = c.by_human(imp)
        self.assertIn(imp['id'], accepted.admitted, accepted)
        return {'consultation': rid, 'import': imp['id'], 'of': rec['fields']['of'], 'local_target': t}

    def prove_integration(self, f, n, name):
        e = f.entries()[n]
        a = e.entry['admission']
        self.assertEqual(e.entry['entry_kind'], 'ADMISSION')
        self.assertEqual(a['integrates'], f.x)
        self.assertEqual(a['admitted_commit'], f.cand)
        if name == 'producer':
            self.assertEqual(a['adopted_deltas'], [])
        else:
            self.assertEqual([d['key'] for d in a['adopted_deltas']], [['model', 'scope']])
            self.assertTrue(all(d['source'] == 'AUTHORED' for d in a['adopted_deltas']))
            self.assertEqual(f.result['target'].get('adopts', []), [])
        self.assertEqual(f.state().integrated[f.task.envelope['task_id']], n)
        self.assertIn(f.result['id'], f.state().records)
        self.assertEqual(f.state().record(f.result['id'])['target']['transformation'], a['integrates'])
        self.assertFalse(any(x.entry['entry_kind'] == 'ABSORPTION' for x in f.entries()))
        self.data[name + '_integration'] = {'position': n, 'entry_digest': e.digest,
            'entry_kind': e.entry['entry_kind'], 'obs': e.entry['obs'], 'admission': a,
            'task': f.task.envelope['task_id'], 'result': f.result['id'],
            'result_record': f.state().record(f.result['id']),
            'contract': f.task.envelope['contract_revision'],
            'item_kind': f.w().items.of(f.o.id).item.kind,
            'write_set': sorted(f.workflow().conformance(f.result['id']).writes)}

    def summary(self, f):
        return {'head': f.head(), 'entries': [{'position': e.position, 'kind': e.entry['entry_kind'],
                'digest': e.digest} for e in f.entries()]}



class SchedulingAndContinuity(unittest.TestCase):
    def test_mechanical_duty_is_not_an_agent_task(self):
        from ssds.dispatcher.schedule import ready
        from ssds.ledger.qualification import Qualification
        from ._fixtures import chain_of

        sc = scenario()
        (owed,) = reconsults(Workflow(sc.derive()))
        chain = chain_of('demo', sc.entries, sc.objects)
        tasks = ready(chain, sc.trees.__getitem__, Qualification('QUALIFIED', sc.position - 1))
        self.assertNotIn(owed.id, [t.obligation_id for t in tasks])
        self.assertNotIn('RECONSULT', [t.kind for t in tasks])

    def test_continuity_lost_observation_does_not_stand(self):
        from ._scenario import OWNER, lifecycle_body

        sc = scenario()
        observation = observe(sc, newer=NEWER)
        loss = record('LEDGER_LOSS', target=None, actor=OWNER, fields={
            'retained': {'position': 1}, 'abandoned': [{'digest': 'sha256:' + 'a' * 64}],
            'report': 'sha256:' + 'b' * 64, 'controls': {}})
        sc.entries.append(lifecycle_body(sc.position, loss))
        w = Workflow(sc.derive())
        self.assertFalse(w.s.cont(observation['id']))
        self.assertEqual(w.d.base(observation['id']), F)
        self.assertEqual(queries.external(w, 'model')['consultations'], [])
        self.assertEqual(updates(w), [])
        self.assertEqual(len(reconsults(w)), 1)


class LaterUnqualified(unittest.TestCase):
    def test_import_survives_latest_unqualified_and_advisory_returns(self):
        from unittest import mock
        from ssds.ledger.qualification import Qualification

        f = d.Consultation('runTest')
        f.setUp()
        self.addCleanup(f.doCleanups)
        f.producer.accept()
        p = f.producer
        (p.product / 'guide.md').write_text('# Guide\n\n## Introduction\n\nAccepted new guide.\n')
        new = commit(p.product, 'accepted new tip')
        Admission(p.home, 'demo', p.trees, product=p.product).absorb(p.entries(), new)
        p.accept()
        f.run_consult()
        (before,) = updates(Workflow(f.state()))
        imported = f.importing(f.last()['id'])
        f.as_human(imported)
        # Qualification is below the protected real consultation/Admission boundary.
        with mock.patch('ssds.dispatcher.consult.currentness', return_value=Qualification('UNQUALIFIED')):
            f.run_consult()
        self.assertEqual(f.last()['outcome'], 'UNQUALIFIED')
        self.assertNotIn('newer', f.last()['fields'])
        w = Workflow(f.state())
        self.assertEqual(w.d.current(imported['id']), T)
        self.assertEqual(updates(w), [])
        self.assertEqual(len(reconsults(w)), 1)
        f.run_consult()
        self.assertEqual([o.id for o in updates(Workflow(f.state()))], [before.id])


class _PolicyFixture(_PrincipalFixture):
    from .test_gate_lift_l8c import OTHER
    EXTRA_UNITS = _PrincipalFixture.EXTRA_UNITS + OTHER
    EXTRA_FILES = {**_PrincipalFixture.EXTRA_FILES, 'plans/other.md': '# Other\n'}


class IssueBasis(unittest.TestCase):
    def test_issue_plan_survives_routing_change_and_condition_retirement(self):
        from .test_gate_lift_l8c import adopt_policy

        for standing in ('plan.other', None):
            with self.subTest(standing=standing):
                f = _PolicyFixture('runTest')
                f.setUp()
                self.addCleanup(f.doCleanups)
                o = f.offer_newer()
                req, result, dec, x, candidate, issued = f.principal(o)
                adopt_policy(f, standing)
                (now,) = updates(f.w())
                self.assertEqual(now.id, o.id)
                self.assertEqual((now.holder, now.plan), ('PRINCIPAL', standing) if standing else ('HUMAN', None))
                got = f.put(req)
                self.assertIn(dec['id'], got.admitted, got)
                self.assertEqual(f.section()['integrates'], x)
                self.assertEqual(updates(f.w()), [])
                # The answer has retired the live obligation; a later observation retires its condition too.
                s = f.w().s
                rec = record('EXTERNAL_CONSULTATION',
                    target=dict(zip(('subject', 'scope_id', 'rev'), s.subject_triple('model'))),
                    outcome='UNQUALIFIED', actor=f'machinery:dispatcher@{f.issuer.key_id}',
                    actor_class='MACHINERY', fields=b.FORMS['UNQUALIFIED'])
                got = f.admit(f.issuer.sign(f.request([rec], base_position=len(f.entries()) - 1)))
                self.assertIn(rec['id'], got.admitted, got)
                w = f.w()
                conf = w.conformance(result['id'])
                self.assertEqual(conf.bound.plan, 'plan.work')
                self.assertEqual(conf.contract[0].write_scope, ('plan.work',))
                self.assertNotIn(o.id, w.binding_index())
                self.assertEqual(w.briefing.work(conf.bound).plan, 'plan.work')
                self.assertIn('plan.work', test_briefs.renderer(w).brief(conf.bound).text)
                self.assertEqual(updates(w), [])

    def test_principal_envelope_issued_while_human_held_is_refused(self):
        from .test_gate_lift_l8c import adopt_policy

        f = _PolicyFixture('runTest')
        f.setUp()
        self.addCleanup(f.doCleanups)
        adopt_policy(f, None)
        o = f.offer_newer()
        self.assertEqual(o.holder, 'HUMAN')
        req, result, dec, *_ = f.principal(o)
        got = f.put(req)
        self.assertNotIn(dec['id'], got.admitted)
        self.assertIn('AUTH_ENVELOPE', got.reasons)
        self.assertEqual([x.id for x in updates(f.w())], [o.id])


class FencedAnswer(_PrincipalFixture):
    def test_admitted_amend_stays_answer_after_effect_is_rejected(self):
        from ssds.derivation.reports import Reports
        from ssds.admission.request import PublicationWaiting
        from .test_gate_lift_l7e import PAUSED, WAIT

        o = self.offer_newer()
        req, result, amend, x, candidate, issued = self.principal(o)
        first = self.composed()
        with PAUSED:
            got = first.admit(req)
        self.assertIn(amend['id'], got.admitted, got)
        n = got.position
        other = self.composed(set_ref=False)
        with self.assertRaises(PublicationWaiting):
            other.admit(self.human_note())
        self.now += WAIT
        other.admit(self.human_note())
        attention = Reports(self.wf()).fence_attention(n).id
        decided = other.admit(pf.Reapply.fence_decision(self, attention, 'REJECT'))
        if decided.refused:
            self.assertEqual(decided.refused[0][1], ('NOT_SETTLED',), decided)
            decided = other.admit(pf.Reapply.fence_decision(self, attention, 'REJECT'))
        self.assertEqual(decided.refused, (), decided)
        self.assertNotEqual(self.ref(), candidate)
        from .test_gate_lift_l8c import adopt_policy
        adopt_policy(self, None)
        w = self.wf()
        self.assertEqual(Reports(w)._admission_plan(n), 'plan.work')
        self.assertEqual(w.conformance(result['id']).bound.plan, 'plan.work')
        self.assertEqual(updates(w), [])


class NoPlanAmend(_ExternalFixture):
    def test_human_amend_without_standing_plan_stays_refused(self):
        self.assertEqual(self.dispatch(self.newer()), (True, ()))
        (o,) = updates(Workflow(self.state()))
        self.assertEqual((o.holder, o.plan), ('HUMAN', None))
        amend = record('COORDINATION_DECISION', target={'records': [o.id]}, outcome='AMEND',
                       fields={'tasks': []}, actor=self.human())
        got = self.as_human(amend)
        self.assertNotIn(amend['id'], got.admitted, got)
        self.assertIn('OBLIGATION_PLAN_CHANGE_MISSING', dict(got.refused)[amend['id']])
        self.assertEqual([x.id for x in updates(Workflow(self.state()))], [o.id])


class PrincipalOtherAnswers(unittest.TestCase):
    def test_signed_principal_decline_and_escalate(self):
        for outcome in ('DECLINE', 'ESCALATE'):
            with self.subTest(outcome=outcome):
                f = _PrincipalFixture('runTest')
                f.setUp()
                self.addCleanup(f.doCleanups)
                o = f.offer_newer()
                issued = f.issue_for(o)
                dec = f.bind(record('COORDINATION_DECISION', target={'records': [o.id]},
                    outcome=outcome, fields={'tasks': []}, reason=['NOT_NEEDED'] if outcome == 'DECLINE' else []), issued)
                result = f.bind(record('TASK_RESULT', target={'task': issued.envelope['task_id']},
                    outcome='COMPLETE', fields={'slots': dict(pf.CLAIMS)}), issued)
                got = f.admit(f.signed(issued, [result, dec]))
                self.assertIn(dec['id'], got.admitted, got)
                self.assertEqual(updates(f.w()), [])


class ProducerStructure(unittest.TestCase):
    def fixture(self):
        f = d.Consultation('runTest')
        f.setUp()
        self.addCleanup(f.doCleanups)
        f.producer.accept()
        return f

    def adopt_manifest(self, f, text):
        """Real signed human intake of fixture-only foreign structure, below the consultation owner.

        This diagnostic setup does not qualify producer ordinary integration; MultiRepository owns that claim.
        """
        from ssds.derivation import derive
        from ssds.content import decl_to_json
        from ssds.admission.request import request_message
        from ._fixtures import sshsig

        p = f.producer
        (p.product / '.ssds/manifest.toml').write_text(text)
        new = commit(p.product, 'diagnostic structural edit')
        admission = Admission(p.home, 'demo', p.trees, product=p.product)
        admission.absorb(p.entries(), new)
        s = derive(f.access.chain(), p.trees).s
        deltas, records = [], []
        for key in s.s0.quarantine:
            current = s.current_delta(key)
            if current is None:
                continue
            absorption, value = current
            target = {'absorption': absorption, 'key': list(key)}
            encoded = None if value is None else decl_to_json({key: value})['units'][key[0]][key[1]]
            deltas.append({**target, 'value': encoded})
            records.append(record('INTAKE_DISPOSITION', target=target, outcome='ABSORB', actor=p.human()))
        self.assertTrue(deltas)
        req = p.request(attested(*records), base_position=len(p.entries()) - 1,
                        base_commit=new, adopted_deltas=deltas)
        req['binding'] = {'human': {'actor': p.human(), 'signature': sshsig(p.private, request_message(req))}}
        got = admission.admit(req, new)
        self.assertEqual(got.refused, (), got)
        self.assertEqual(got.decision, 'ACCEPT', got)

    def test_removed_subject_and_replacement_identity_supply_no_newer(self):
        from .test_admission_genesis import MANIFEST

        for replacement in (False, True):
            with self.subTest(replacement=replacement):
                f = self.fixture()
                if replacement:
                    changed = MANIFEST.replace('"guide"', '"replacement"').replace('"guide.intro"', '"replacement.intro"')
                else:
                    changed = MANIFEST[:MANIFEST.index('[[unit]]')] + MANIFEST[MANIFEST.index('[[unit]]\nid = "code"'):]
                self.adopt_manifest(f, changed)
                if replacement:
                    f.producer.accept(subject='replacement')
                got = f.run_consult()
                self.assertEqual(got.decision, 'ACCEPT', got)
                self.assertEqual(f.last()['outcome'], 'ACCEPTED')
                self.assertEqual(f.last()['fields']['of']['subject'], 'guide')
                self.assertNotIn('newer', f.last()['fields'])

    def test_scope_change_current_triple_is_recorded_with_its_revision(self):
        from .test_admission_genesis import MANIFEST

        f = self.fixture()
        old = f.producer_triple()
        self.adopt_manifest(f, MANIFEST.replace('scope = [{ path = "guide.md" }]', 'scope = [{ file = "guide.md" }]'))
        f.producer.accept(reason=['scope_changed'])
        new = f.producer_triple()
        self.assertNotEqual(new['rev'], old['rev'])
        self.assertNotEqual(new['scope_id'], old['scope_id'])
        got = f.run_consult()
        self.assertEqual(got.decision, 'ACCEPT', got)
        self.assertEqual(f.last()['fields']['newer'], new)
        self.assertEqual(updates(Workflow(f.state()))[0].target['newer'], new)

    def test_newer_read_from_exact_qualified_head_after_report_read(self):
        f = self.fixture()
        expected = {}
        def appending(chain):
            p = f.producer
            (p.product / 'guide.md').write_text('# Guide\n\n## Introduction\n\nNew at held head.\n')
            new = commit(p.product, 'newer during witness report read')
            Admission(p.home, 'demo', p.trees, product=p.product).absorb(p.entries(), new)
            p.accept(reason=['at_head'])
            expected.update(f.producer_triple())
            return f.reports(chain)
        got = f.run_consult(read_reports=appending)
        self.assertEqual(got.decision, 'ACCEPT', got)
        self.assertEqual(f.last()['fields']['newer'], expected)
        self.assertEqual(f.last()['fields']['head'], f.access.chain().entries[-1].digest)


class TypedObservation(_ExternalFixture):
    def test_scope_only_observation_crosses_signed_admission_without_advisory(self):
        rec = self.consultation()
        # Schema/consumer case: no claim that this equal-revision scope variant was produced by cid.
        newer = {**rec['fields']['of'], 'scope_id': 'sha256:' + 'a' * 64}
        self.assertNotEqual(newer, rec['fields']['of'])
        rec = with_id({**rec, 'fields': {**rec['fields'], 'newer': newer}})
        self.assertEqual(record_violations(rec), [])
        self.assertEqual(self.dispatch(rec), (True, ()))
        self.assertEqual(updates(Workflow(self.state())), [])


class WrongTask(_PrincipalFixture):
    def test_principal_answer_bound_to_a_different_task_obligation_is_refused(self):
        o = self.offer_newer()
        issued = self.issue_for(self.item_obligation())
        dec = self.bind(record('COORDINATION_DECISION', target={'records': [o.id]},
                       outcome='DECLINE', fields={'tasks': []}, reason=['NOT_NEEDED']), issued)
        result = self.bind(record('TASK_RESULT', target={'task': issued.envelope['task_id']},
                         outcome='COMPLETE', fields={'slots': dict(pf.CLAIMS)}), issued)
        got = self.admit(self.signed(issued, [result, dec]))
        self.assertNotIn(dec['id'], got.admitted, got)
        # 14.159 (hand-back revision 4, R-L9g4-6): the item task's role template permits no COORDINATION_DECISION
        self.assertEqual(dict(got.refused)[dec['id']], ('AUTH_ROLE_KIND',))
        self.assertEqual([x.id for x in updates(self.w())], [o.id])
