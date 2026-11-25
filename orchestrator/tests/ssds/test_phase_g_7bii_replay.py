"""7b-ii T20-T22: k-1 premise validation before structural effects; caches are private."""
import json
from unittest import TestCase
from ssds.derivation import State, Support, Workflow
from ssds.derivation.history import History, CheckpointInvalid
from ssds.derivation.publication import Undecidable
from ._unit_cutover_fixture import fixture
from .test_phase_g_7bi_replay import history, append_diagnostic
from .test_phase_g_7a_schema import LEGACY, NATIVE


def snapshot(h,n,witness):
    s=State(h,n);d=Support(s);w=Workflow(d)
    return (tuple((u,s.view.structure.subj(u),dict(s.mode_spec(u)),s.tenure(u),tuple(d.acceptances(u)))
                  for u in ('s1','s2','p','u')),
            witness in s.records and d.binds_tenure(witness,'s2',s.tenure('s2')),
            s.runs.rid('s2'),tuple((o.id,w.readiness(o).state,w.discharge(o)) for o in w.obligations))


class Replay(TestCase):
    def test_t21_ordinary_carrier_cannot_smuggle_native_deltas(self):
        from ssds.admission.engine import integration_frame
        from ssds.derivation.frames import integration_fields

        for variant in ('control', 'forged', 'no_target'):
            with self.subTest(variant=variant), fixture() as f:
                f.proposal(); f.prepare()
                native, _ = integration_fields(integration_frame(f.cand, f.derive()), f.head())
                f.prepare_candidate('concurrent', {'design.md': '# Design\n\nOrdinary X2.\n'})
                f.review()
                ordinary = f.x
                ordinary_fields, _ = integration_fields(integration_frame(f.cand, f.derive()), f.head())
                if variant == 'no_target':
                    f.prepare_candidate('cut', {'design.md': '# Design\n\nConflicting head.\n'})
                    f.review(); f.publish_change()
                    from ssds.derivation.frames import integration_target, transformation_of
                    s = f.state()
                    self.assertIsNone(integration_target(s.h, f.head(), transformation_of(s, ordinary)))
                old = history(f)
                overrides = {} if variant == 'control' else {
                    'integrates': ordinary, 'adopted_deltas': native['adopted_deltas']}
                if variant == 'no_target':
                    from ssds.ledger.append import append_entry
                    from ssds.ledger.read import read_chain
                    from ._fixtures import admission_body
                    last = f.last()
                    body = admission_body(last.position + 1, f.head(), f.head(), integrates=ordinary)
                    body.update(prev=last.digest, host_key_id=f.admission.key.key_id,
                                incarnation_id=f.admission.incarnation_id)
                    body['admission'].update(ordinary_fields)
                    body['admission'].update(overrides)
                    append_entry(f.ledger, body, f.admission.key, last.commit, referenced=[f.head()])
                    chain = read_chain(f.ledger, 'demo')
                    self.assertIsNone(chain.halt)
                else:
                    chain = append_diagnostic(f, **overrides)
                for checkpoint in (None, old.checkpoint(old.last)):
                    h = History(chain, f.trees, checkpoint, ancestry=f.graph, parents=f.admission.parents)
                    self.assertEqual(h.view(old.last).structure.subj('p'), 's1')
                    self.assertEqual(h.view(old.last).structure.subj('u'), 's1')
                    if variant == 'control':
                        self.assertEqual(State(h).view.structure.subj('u'), 's1')
                        self.assertIsNone(h.undecided)
                    else:
                        code = 'has no target' if variant == 'no_target' else 'identity/effect differs'
                        with self.assertRaisesRegex(Undecidable, code):
                            State(h)
                        self.assertEqual(h.undecided[0], old.last + 1)
                        self.assertEqual(State(h, old.last).view.structure.subj('u'), 's1')

    def test_t21_each_missing_premise_stops_without_half_state(self):
        for missing,code in ((0,'ENACTMENT_MISSING'),(1,'ENACTMENT_CUTOVER'),(2,'ENACTMENT_CUTOVER'),
                             (3,'ENACTMENT_CUTOVER'),(4,'ENACTMENT_RELEASE')):
            with self.subTest(missing=missing),fixture() as f:
                if missing!=1:
                    f.proposal()
                f.prepare(files={'pkg/sub/u.py':'u = 2\n'} if missing==2 else None)
                if missing!=0:
                    f.cutover()
                if missing!=3:
                    f.acceptance('s2',frame=f.frame())
                if missing!=4:
                    f.release('p')
                old=history(f);cache=old.checkpoint(old.last)
                chain=append_diagnostic(f)
                for checkpoint in (None,cache):
                    h=History(chain,f.trees,checkpoint,ancestry=f.graph,parents=f.admission.parents)
                    self.assertEqual(h.view(old.last).structure.subj('u'),'s1')
                    self.assertEqual(h.mode(old.last,'s1'),LEGACY)
                    with self.assertRaisesRegex(Undecidable,code):
                        State(h)

    def test_t20_t22_checkpoint_and_no_other_fold_point(self):
        with fixture() as f:
            f.proposal();f.prepare()
            before_record=f.last().position
            c=f.cutover();f.acceptance('s2',frame=f.frame());f.review()
            self.assertIsNone(f.last().entry['admission']['integrates'])
            r=f.release('p')
            prior=history(f)
            caches=[prior.checkpoint(n) for n in (before_record,c,prior.last)]
            j=f.one().acceptance
            self.assertFalse(f.derive().binds_tenure(j,'s2',prior.last+1))
            k=f.publish_change()
            got=f.composed(set_ref=False).admit(f.human_request())
            self.assertEqual(got.decision,'ACCEPT')
            h=history(f);caches.extend((h.checkpoint(k),h.checkpoint(h.last)))
            expected=[snapshot(h,n,j) for n in range(h.last+1)]
            for cache in caches:
                warm=history(f,cache)
                self.assertEqual([snapshot(warm,n,j) for n in range(warm.last+1)],expected)
            self.assertEqual(h.view(k-1).structure.subj('u'),'s1')
            self.assertEqual(h.view(k).structure.subj('u'),'s2')
            for version in ('ssds-derivation/5','ssds-derivation/6','ssds-derivation/7','ssds-derivation/8'):
                cache=json.loads(caches[1]);cache['key']['system']=version
                with self.assertRaises(CheckpointInvalid):
                    history(f,json.dumps(cache).encode())

    def test_t21_wrong_effect_identity_is_undecidable(self):
        with fixture() as f:
            f.qualify()
            chain=append_diagnostic(f,admitted_commit='f'*40)
            h=History(chain,f.trees,ancestry=f.graph,parents=f.admission.parents)
            with self.assertRaisesRegex(Undecidable,'identity/effect differs'):
                State(h)

    def test_t20_t21_records_only_delta_cannot_enact_membership(self):
        with fixture() as f:
            f.qualify()
            chain=append_diagnostic(f,integrates=None)
            h=History(chain,f.trees,ancestry=f.graph,parents=f.admission.parents)
            with self.assertRaisesRegex(Undecidable,'without its integrating carrier'):
                State(h)

    def test_t21_same_entry_first_result_is_not_a_held_carrier(self):
        from ssds.ledger.append import append_entry
        from ssds.ledger.read import read_chain
        from ssds.derivation.frames import Frame,Transformation,integration_fields
        from ._fixtures import admission_body
        from .test_gate_lift_l8i_integration import AUTHOR_SLOTS
        with fixture() as f:
            f.proposal()
            f.item='plan.work.item'
            f.o=next(i.obligation for i in f.w().items.all if i.unit==f.item)
            f.task=f.issue_for(f.o)
            manifest=(f.product/'.ssds/manifest.toml').read_text()
            f.result,f.x=f.submission(f.task,{'.ssds/manifest.toml':manifest.replace(f.INITIAL,f.MOVED)},slots=AUTHOR_SLOTS)
            f.cand=f.result['target']['candidate']
            state=f.state()
            frame=Frame(state.h,state.n,Transformation(f.x,f.head(),f.cand),f.task.envelope['task_id'])
            fields,_=integration_fields(frame,f.head())
            last=f.last()
            body=admission_body(last.position+1,f.head(),fields['admitted_commit'],records=[f.result],integrates=f.x)
            body['admission'].update(fields)
            body.update(prev=last.digest,host_key_id=f.admission.key.key_id,incarnation_id=f.admission.incarnation_id)
            from ssds.ledger.append import import_commits
            import_commits(f.ledger,f.product,[f.cand])
            append_entry(f.ledger,body,f.admission.key,last.commit,referenced=[f.head(),f.cand])
            chain=read_chain(f.ledger,'demo')
            self.assertIsNone(chain.halt)
            h=History(chain,f.trees,ancestry=f.graph,parents=f.admission.parents)
            self.assertEqual(h.view(last.position).structure.subj('u'),'s1')
            with self.assertRaisesRegex(Undecidable,'lacks a held producing carrier'):
                State(h)

    def test_t21_forged_human_approval_stops_before_its_record(self):
        from ssds.ledger.append import append_entry
        from ssds.ledger.read import read_chain,with_id
        from ._fixtures import lifecycle_body,sshsig
        with fixture() as f:
            f.prepare();last=f.last();r=f.cutover_record()
            wrong=sshsig(f.private_b,f.admission.lifecycle_message(r))
            forged=with_id({**r,'provenance':{'approval':{'actor':f.human(),'signature':wrong}}})
            body=lifecycle_body(last.position+1,forged,f.head())
            body.update(prev=last.digest,host_key_id=f.admission.key.key_id,incarnation_id=f.admission.incarnation_id)
            append_entry(f.ledger,body,f.admission.key,last.commit,referenced=[f.head()])
            chain=read_chain(f.ledger,'demo')
            self.assertIsNone(chain.halt)
            h=History(chain,f.trees,ancestry=f.graph,parents=f.admission.parents)
            self.assertEqual(h.view(last.position).structure.subj('u'),'s1')
            with self.assertRaisesRegex(Undecidable,'verifying human approval'):
                State(h)

    def test_t21_signed_late_approval_of_ended_carrier_is_undecidable(self):
        from ssds.ledger.append import append_entry
        from ssds.ledger.read import read_chain,with_id
        from ._fixtures import lifecycle_body,sshsig,record
        from ._scenario import attested,content
        with fixture() as f:
            f.prepare();frame=f.frame()
            basis=[content(f.item,f.state().view.rev(f.item))]
            basis.extend(content(u,frame.candidate_rev(u)) for u in sorted(frame.changed))
            verdict=record('REVIEW',target={'transformation':f.x},outcome='NO_PASS',actor=f.human(),
                           frame={'transformation':f.x},basis=basis)
            self.assertIn(verdict['id'],f.by_human(*attested(verdict)).admitted)
            self.assertIsNone(f.w().items.of(f.o.id).pending)
            r=f.cutover_record()
            f.assert_refused('ENACTMENT_FRAME',r)
            last=f.last();sig=sshsig(f.private,f.admission.lifecycle_message(r))
            forged=with_id({**r,'provenance':{'approval':{'actor':f.human(),'signature':sig}}})
            body=lifecycle_body(last.position+1,forged,f.head())
            body.update(prev=last.digest,host_key_id=f.admission.key.key_id,incarnation_id=f.admission.incarnation_id)
            append_entry(f.ledger,body,f.admission.key,last.commit,referenced=[f.head()])
            chain=read_chain(f.ledger,'demo');self.assertIsNone(chain.halt)
            h=History(chain,f.trees,ancestry=f.graph,parents=f.admission.parents)
            self.assertEqual(h.view(last.position).structure.subj('p'),'s1')
            with self.assertRaisesRegex(Undecidable,'no longer pending'):
                State(h)
