"""7b-ii T6-T9/T12/T26/T27: real held evidence, exact unit endpoints, retained controls."""
from unittest import TestCase
from dataclasses import replace
from ssds.admission.checks import REASONS, on_merits
from ssds.derivation import State, Support
from ssds.derivation.history import History
from ssds.derivation.unit_cutover import conditions
from ssds.admission.engine import integration_frame
from ssds.ledger.read import read_chain, Chain
from ._unit_cutover_fixture import NativeUnit, fixture
from ._fixtures import record
from ._scenario import attested, challenge, adjudication


class Conditions(TestCase):
    def test_release_and_other_waits_are_registered_nonmerit(self):
        for code in ('ENACTMENT_MISSING','ENACTMENT_CUTOVER','ENACTMENT_RELEASE'):
            self.assertIn(code,REASONS)
            self.assertFalse(on_merits([code]))

    def test_t6_held_source_status_not_destination_and_late_lowering(self):
        with fixture() as f:
            f.prepare();f.cutover();f.release('p');f.acceptance('s2',frame=f.frame())
            f.proposal(subject='s2')
            self.assertEqual(f.one().missing,(1,))
            f.proposal()
            self.assertEqual(f.one().missing,())
            f.proposal('OPAQUE')
            self.assertEqual(f.one().missing,(1,))
            self.assertEqual(f.one().reconstruction.status,'OPAQUE')
        class Opaque(NativeUnit):
            MINIMUM='OPAQUE'
        with fixture(Opaque) as f:
            f.prepare();f.cutover()
            self.assertTrue(f.one().conditions[0])
            self.assertEqual(f.one().minimum,'OPAQUE')

    def test_t7_t8_unit_local_unchanged_and_exact_migration(self):
        with fixture() as f:
            f.prepare(files={'design.md':'# Design\n\nUnrelated.\n'});f.cutover()
            q=f.one()
            self.assertEqual(q.endpoints[0],q.endpoints[1])
            self.assertTrue(q.conditions[1])
            self.assertEqual(q.equivalences,())
        with fixture() as f:
            f.prepare(files={'pkg/sub/u.py':'u = 2\n'});f.cutover()
            a,b=f.one().endpoints
            self.assertFalse(f.one().conditions[1])
            for target in ({'unit':'s2','from':a,'to':b,'class':'MIGRATION'},
                           {'unit':'p','from':b,'to':a,'class':'MIGRATION'},
                           {'unit':'p','from':a,'to':b,'class':'EDITORIAL'},
                           {'unit':'u','from':f.frame().head_view.rev('u'),'to':f.frame().view.rev('u'),'class':'MIGRATION'}):
                f.equivalence(target=target)
                self.assertFalse(f.one().conditions[1])
            good=f.equivalence(target={'unit':'p','from':a,'to':b,'class':'MIGRATION'})
            self.assertTrue(f.one().conditions[1])
            f.equivalence(target={'unit':'p','from':a,'to':b,'class':'MIGRATION'},outcome='NOT_EQUIVALENT')
            self.assertFalse(f.one().conditions[1])

    def test_t9_t12_old_acceptance_and_descendant_release_do_not_substitute(self):
        with fixture() as f:
            f.acceptance('s2')
            f.proposal();f.prepare();f.cutover()
            f.release('u')
            self.assertEqual(f.one().missing,(3,4))
            own=f.acceptance('s2',frame=f.frame())
            self.assertEqual(f.one().missing,(4,))
            self.assertEqual(f.one().acceptance,own['id'])
            f.release('p')
            self.assertEqual(f.one().missing,())

    def test_t26_compromise_cutoff_before_and_after_record(self):
        for after in (False,True):
            with self.subTest(after=after),fixture() as f:
                f.qualify();f.review()
                state=f.state();fact=state.records[f.one().record]
                f.lifecycle('COMPROMISED',{'role':'HUMAN','id':f.human(),'public_key':f.public},
                            from_position=fact.position+1 if after else fact.position)
                q=f.one()
                if after:
                    self.assertEqual(q.record,fact.record['id'])
                    self.assertTrue(q.conditions[4])
                else:
                    self.assertIsNone(q.record)
                    self.assertEqual(q.codes,{'ENACTMENT_MISSING'})
                    self.assertIn('enactment',f.due().unmet)
                chain=read_chain(f.ledger,'demo')
                for cache in (None,state.h.checkpoint(state.n)):
                    h=History(chain,f.trees,cache,ancestry=f.graph,parents=f.admission.parents)
                    d=Support(State(h));frame=integration_frame(f.cand,d)
                    self.assertEqual(conditions(d,frame)[0].record,q.record)

    def test_t26_loss_continuity_and_settledness_controls(self):
        from ssds.ledger.read import ledger_ref
        from ._fixtures import git,sshsig
        with fixture() as f:
            f.qualify();f.review();rid=f.one().record
            held=f.last()
            f.by_human(record('FINDING',target={'units':['s1']},actor=f.human(),outcome='REPORTED',
                              fields={'note':'lost suffix diagnostic'}))
            git(f.ledger,'update-ref',ledger_ref('demo'),held.commit)
            loss=record('LEDGER_LOSS',target=None,actor=f.human(),fields=f.admission.prepare_loss())
            f.admission.admit_lifecycle(loss,sshsig(f.private,f.admission.lifecycle_message(loss)),None)
            self.assertFalse(f.state().cont(rid))
            self.assertEqual(f.one().codes,{'ENACTMENT_MISSING'})
            loss_id,=f.state().of_kind('LEDGER_LOSS')
            continuity=record('CONTINUITY_ATTESTATION',target={'loss':loss_id},actor=f.human(),
                              fields={'scope_form':'COMPLEMENT','listed':[],'evidence':[]})
            got=f.by_human(*attested(continuity))
            self.assertNotIn(continuity['id'],got.admitted)
            self.assertEqual(got.refused[0][1],('SCHEMA_UNSUPPORTED',))
            # Existing producer is staged (dependency.py). Signed synthetic
            # derivation diagnostic only: exercise the retained base/cont owner,
            # never claim Admission accepted continuity or a recovered cutover.
            from ._fixtures import admission_body
            from ssds.ledger.append import append_entry
            last=f.last()
            body=admission_body(last.position+1,f.head(),f.head(),records=list(attested(continuity)))
            body.update(prev=last.digest,host_key_id=f.admission.key.key_id,
                        incarnation_id=f.admission.incarnation_id)
            append_entry(f.ledger,body,f.admission.key,last.commit,referenced=[f.head()])
            self.assertTrue(f.state().cont(rid))
            self.assertEqual(f.one().record,rid)

    def test_t27_cosubmitted_evidence_never_supplies_held_premise(self):
        for missing in (1,2,3,4):
            with self.subTest(missing=missing),fixture() as f:
                if missing!=1:
                    f.proposal()
                f.prepare(files={'pkg/sub/u.py':'u = 2\n'} if missing==2 else None);f.cutover()
                if missing!=3:
                    f.acceptance('s2',frame=f.frame())
                if missing!=4:
                    f.release('p')
                f.review();frame=f.frame()
                if missing==1:
                    s,scope,rev=f.state().subject_triple('s1')
                    local=record('RECONSTRUCTION_PROPOSAL',target={'subject':s,'scope_id':scope,'rev':rev},
                                 actor=f.human(),outcome='PROPOSED',fields={'status':'RECONSTRUCTED'})
                elif missing==2:
                    a,b=f.one().endpoints
                    local=record('EQUIVALENCE',target={'unit':'p','from':a,'to':b,'class':'MIGRATION'},
                                 actor=f.human(),outcome='EQUIVALENT',frame={'transformation':f.x})
                elif missing==3:
                    local=record('ACCEPTANCE',target={'subject':'s2','scope_id':frame.view.scope_id('s2'),
                                 'rev':frame.view.rev('s2')},actor=f.human(),outcome='PASS',frame={'transformation':f.x})
                else:
                    local=record('LEGACY_RELEASE',target=None,actor=f.human(),fields={'scope':['p']})
                req=f.integrating_request();req['records']=[local];req['binding']=f.task.binding(req)
                got=f.composed().admit(req)
                self.assertEqual(got.decision,'REJECT')
                self.assertNotIn(local['id'],got.admitted)
                self.assertEqual(f.one().missing,(missing,))
                got=f.composed().admit(f.integrating_request())
                self.assertEqual(set(got.reasons),{'ENACTMENT_RELEASE' if missing==4 else 'ENACTMENT_CUTOVER'})

    def test_t7_semantic_change_with_identical_bytes_is_not_unchanged(self):
        class Semantic(NativeUnit):
            MOVED=NativeUnit.MOVED.replace('scope = [{ prefix = "pkg/sub/" }]',
                'scope = [{ prefix = "pkg/sub/" }]\n    [unit.semantic]\n    defines = ["unit.entry.new-meaning"]')
        with fixture(Semantic) as f:
            f.prepare();f.cutover()
            frame=f.frame();q=f.one()
            self.assertEqual(frame.head_view.content('p'),frame.view.content('p'))
            self.assertNotEqual(q.endpoints[0],q.endpoints[1])
            self.assertFalse(q.conditions[1])
