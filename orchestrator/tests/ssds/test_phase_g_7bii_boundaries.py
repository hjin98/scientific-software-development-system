"""7b-ii remaining slice-2 row controls, without importing deferred rollback/fence semantics."""
from unittest import TestCase
from ssds.admission.engine import integration_codes
from ssds.admission.request import EntryInvalid
from ssds.derivation import State,Support
from ssds.derivation.history import History
from ssds.derivation.unit_cutover import conditions
from ._unit_cutover_fixture import NativeUnit,fixture
from ._scenario import on_record
from .test_phase_g_7a_schema import LEGACY


class Boundaries(TestCase):
    def test_t3_source_only_bound_item_does_not_name_destination(self):
        class SourceOnly(NativeUnit):
            BLOCK=NativeUnit.BLOCK.replace('affected = '+NativeUnit.AUTHOR_SCOPE,'affected = ["s1"]')
        with fixture(SourceOnly) as f:
            f.prepare()
            self.assertEqual(f.w().items.of(f.o.id).item.affected,('s1',))
            f.assert_refused('ENACTMENT_FRAME',f.cutover_record())

    def test_t14_unrelated_promotion_retains_its_own_missing_proof(self):
        suffix='''\n[[unit]]
id="q"
part_of="s1"
subject=false
scope=[{file="pkg/a.py"}]
'''
        class Promotion(NativeUnit):
            INITIAL=NativeUnit.INITIAL+suffix
            MOVED=NativeUnit.MOVED+suffix.replace('subject=false','kind="D3"\nsubject=true')
        with fixture(Promotion) as f:
            f.proposal();f.prepare();f.cutover();f.release('p');f.review()
            codes=integration_codes(f.cand,f.derive(),f.task.binding(f.integrating_request()))
            self.assertEqual(codes,{'ENACTMENT_CUTOVER','ENACTMENT_MISSING'})

    def test_t19_competing_carriers_and_late_record_apply_once(self):
        with fixture() as f:
            f.qualify();f.review();first=f.saved_carrier()
            f.prepare('concurrent',{'design.md':'# Design\n\nCompeting carrier.\n'})
            f.cutover();f.acceptance('s2',frame=f.frame());f.review();second=f.saved_carrier()
            f.restore_carrier(first);k=f.publish_change()
            f.assert_refused('ENACTMENT_FRAME',f.cutover_record())
            f.restore_carrier(second)
            from ssds.admission.engine import integration_frame
            from ssds.derivation.mode_moves import _current_approval
            from ssds.derivation.unit_cutover import integration_codes as native_codes, records
            head=f.derive();final=integration_frame(f.cand,head)
            self.assertTrue(final.exists)
            self.assertFalse(final.structural.mode_moves[0])
            fact,=records(head.s,final.enactment)
            self.assertTrue(_current_approval(head,fact,final))
            self.assertEqual(native_codes(head,final),{'REF_TARGET'})
            item=f.w().items.of(f.o.id)
            self.assertEqual(item.candidate_end[0],'3 own-unit move')
            before=(item.iterations,item.budget_spent,f.ref())
            got=f.composed().admit(f.integrating_request())
            self.assertEqual((got.decision,set(got.reasons)),
                             ('REJECT',{'REF_TARGET','OBLIGATION_PREDICATE_UNMET'}))
            item=f.w().items.of(f.o.id)
            self.assertIsNone(item.pending)
            self.assertEqual((item.iterations,item.budget_spent,f.ref()),before)
            self.assertIsNone(f.last().entry['admission']['integrates'])
            self.assertEqual(f.state().tenure('s2'),k)
            self.assertEqual(f.state().view.structure.subj('u'),'s2')

    def test_t26_later_holder_change_does_not_revoke_original_approval(self):
        import hashlib
        from ssds.ledger.append import append_entry
        from ssds.ledger.read import read_chain,human_key_id
        from ._fixtures import lifecycle_body,record
        with fixture() as f:
            f.qualify();f.review();rid=f.one().record
            prior=f.state().h;cache=prior.checkpoint(prior.last)
            text=(f.product/'.ssds/policy.toml').read_text().replace(
                f'cutover_holders = ["{f.human()}"]',f'cutover_holders = ["{human_key_id(f.public_b)}"]')
            data=text.encode();digest='sha256:'+hashlib.sha256(data).hexdigest()
            rec=record('RULESET_ADOPTION',target=None,actor=f.human(),
                       fields={**prior.ruleset(prior.last),'policy':digest})
            last=f.last();body=lifecycle_body(last.position+1,rec,f.head())
            body.update(prev=last.digest,host_key_id=f.admission.key.key_id,incarnation_id=f.admission.incarnation_id)
            append_entry(f.ledger,body,f.admission.key,last.commit,objects={digest:data},referenced=[f.head()])
            # Host-signed policy replay diagnostic, not a built policy-adoption producer.
            for checkpoint in (None,cache):
                h=History(read_chain(f.ledger,'demo'),f.trees,checkpoint,ancestry=f.graph,parents=f.admission.parents)
                d=Support(State(h))
                from ssds.admission.engine import integration_frame
                q,=conditions(d,integration_frame(f.cand,d))
                self.assertEqual(q.record,rid)
                self.assertTrue(q.conditions[4])

    def test_t28_optional_legacy_basis_and_ungoverned_empty_basis(self):
        from .test_gate_lift_l8i_integration import UNGOVERNED
        with fixture() as f:
            f.prepare();released=f.release('p')
            f.cutover(f.cutover_record(basis=[on_record(released,mode='identity')]))
        class Ungoverned(NativeUnit):
            MODES={**NativeUnit.MODES,'s1':UNGOVERNED}
        with fixture(Ungoverned) as f:
            f.prepare()
            with self.assertRaisesRegex(EntryInvalid,'no release basis'):
                # A known record identity is well formed but forbidden as a basis here.
                f.cutover(f.cutover_record(basis=[on_record(f.result['id'],mode='identity')]))
            f.proposal();f.cutover();f.acceptance('s2',frame=f.frame());f.review()
            self.assertFalse(f.state().of_kind('LEGACY_RELEASE'))
            self.assertEqual(f.one().missing,())
            f.publish_change()

    def test_t5_source_and_destination_freezes_remain_structural(self):
        from .test_phase_g_7bi_freeze import establish
        from ._scenario import adjudication,attested
        for side in ('source','destination'):
            with self.subTest(side=side),fixture() as f:
                f.qualify();f.review()
                triple=f.state().subject_triple('s1') if side=='source' else ('s2',f.frame().view.scope_id('s2'),f.frame().view.rev('s2'))
                ch=establish(f,'BLOCKED',triple)
                codes=integration_codes(f.cand,f.derive(),f.task.binding(f.integrating_request()))
                self.assertIn('FREEZE_'+side.upper(),codes)
                self.assertNotIn('ENACTMENT_CUTOVER',codes)
                got=f.composed().admit(f.integrating_request())
                self.assertEqual(got.decision,'REJECT')
                self.assertEqual(f.state().view.structure.subj('u'),'s1')
                relief=adjudication(ch['id'],'DISMISSED',actor=f.human())
                self.assertIn(relief['id'],f.by_human(*attested(relief)).admitted)
                f.publish_change()
