"""Bounded build repair: native item demand and the four missing signed contrasts.

LEGACY policy-gate liveness remains an authority question: opening its gate can change the subject's validity.
"""
import json
from dataclasses import replace
from unittest import TestCase, mock

from ssds.derivation import F, P, T, Workflow, Support
from ssds.derivation.state import UNKNOWN
from ssds.interface.operations import Refused
from ssds.interface.render import Renderer
from ssds.ledger.read import CUTOVER_RULESET, ledger_ref, with_id
from . import test_gate_slice2b as b
from ._fixtures import commit, git, record, sshsig
from ._gate_decisions import SchemaTwo, gated_recut
from ._recutover_fixture import fixture
from ._scenario import attested, content
from . import test_gate_lift_l8i_integration as carrier


@b.without_inherited
class D4(b.GateFrame):
    DOMAIN = 'D4'

    def test_g01_d4_frame_q_and_u(self):
        result = self.cover()
        self.assertEqual(self.source()['coverage']['state'], 'COMPLETE')
        q = self.admitted(self.decide(qualifying=[result['id']]))
        self.assertEqual(self.gate(), (P, 'OPEN'))
        self.assertEqual(q['frame'], {'transformation': self.x})
        self.cover()
        u = self.admitted(self.decide(supersedes=[q['id']]))
        self.assertEqual(u['fields']['qualification'], 'UNQUALIFIED')
        self.assertEqual(self.gate(), (T, 'DISCHARGED'))


@b.without_inherited
class Native(b.Native):
    def test_g07_wrong_revision_assessment(self):
        _, issued, _ = self.dispatch()
        result = self.revising_result(issued)
        # A real admitted result, on the real preceding revision, never the current frame revision.
        old = self.frame().head_view.rev('s1')
        self.assertNotEqual(old, self.target()['rev'])
        result['fields']['slots']['revision_assessments'][0]['rev'] = old
        inv, objects = self.typed()
        result = with_id({**result, 'fields': {'slots': {**result['fields']['slots'], 'missing_records': inv}},
                          'refs': [*result['refs'], self.fixture_ref]})
        got = self.admit(self.signed(issued, [result], extra={'objects': self.fixture_objects | objects}))
        self.assertIn(result['id'], got.admitted, got)
        self.assertEqual(self.gate_workflow().counting('s1'), [])
        for qualifying in (None, [result['id']]):
            with self.subTest(qualification='U' if qualifying is None else 'Q'):
                self.assertIn('OBLIGATION_REVIEW_OPEN', self.codes(self.decide(qualifying=qualifying)))
        self.admitted(self.decide('REJECT'))

    def test_g07_loss_withheld_assessment(self):
        result = self.cover()
        shown = self.shown(qualifying=[result['id']])
        reject = self.shown('REJECT')
        self.assertEqual(self.gate_workflow().counting('s1'), [result['id']])
        self.report(units=('plan.work',), frame=False)
        tip = self.entries()[-1]
        git(self.ledger, 'update-ref', ledger_ref('demo'), git(self.ledger, 'rev-parse', tip.commit + '~1'))
        self.assertEqual(self.admission.qualification(self.admission.chain()).state, 'ROLLBACK')
        loss = record('LEDGER_LOSS', target=None, actor=self.human(), fields=self.admission.prepare_loss())
        self.admission.admit_lifecycle(loss, sshsig(self.private, self.admission.lifecycle_message(loss)), None)
        w = self.gate_workflow()
        self.assertIn(result['id'], w.s.records)
        self.assertFalse(w.s.cont(result['id']))
        self.assertEqual(w.counting('s1'), [])
        # A showing made before the loss is stale; a fresh one is refused for the withheld assessment itself.
        self.assertEqual(self.codes(self.redecide(shown)), ('REF_GATE_SHOWING',))
        fresh = self.shown(qualifying=[result['id']])
        self.assertIn('OBLIGATION_REVIEW_OPEN', self.codes(self.redecide(fresh)))
        self.assertIn('OBLIGATION_REVIEW_OPEN', self.codes(self.decide()))
        # The loss record is shown exactly, but for its trusted human keys' text: each stands by its id (detailing §12.5).
        loss, = w.s.of_kind('LEDGER_LOSS')
        whole = json.loads(json.dumps(w.s.record(loss)))
        keys = whole['fields']['controls']['trust_roots']['human_keys']
        self.assertTrue(keys and all(key.pop('public_key') for key in keys))
        core = json.loads(fresh['objects'][fresh['records'][0]['target']['core']])
        for section in ('adverse_and_states', 'disclosures'):
            self.assertIn(whole, [r.get('record') for r in core[section]['rows'] if r['source_record'] == loss])
        self.admitted(self.redecide(reject))
        self.admitted(self.decide('REJECT'))


class NativeD2(Native):
    DOMAIN = 'D2'


@b.without_inherited
class RecordedAuthor(b.Repeatable):
    def extra_policy(self):
        # Both holders have policy authority. Authorship excludes the producing holder.
        return super().extra_policy().replace('acceptors = ["class:AGENT"]',
                                              f'acceptors = ["{self.human()}", "{self.peer()}"]')

    def issue_for(self, obligation, contract=None, route='HARNESS', *, ruleset=None):
        if obligation.kind != 'AUTHOR':
            return super().issue_for(obligation, contract, route, ruleset=ruleset)
        original = type(self.issuer).issue

        def issue(instance, **kwargs):
            # Preserve the holder's recorded input and let Admission mark the unattested input UNKNOWN.
            return original(instance, **{**kwargs, 'input_sessions': [self.human()]})

        with mock.patch.object(type(self.issuer), 'issue', issue):
            return super().issue_for(obligation, contract, route, ruleset=ruleset)

    def test_g03_recorded_author_holder_accepts_and_rejects(self):
        w = self.gate_workflow()
        self.assertEqual(w.s.h.ruleset(w.s.n)['system'], CUTOVER_RULESET)
        binding = w.s.record(self.result['id'])['binding']
        self.assertEqual(binding['lineage_class'], 'ATTESTED_FRESH')
        self.assertIn(self.human(), binding['lineage'])
        self.assertIn(UNKNOWN, binding['lineage'])

        acceptance, = w.of_kind('ACCEPT')
        authors = w.judged_authors(acceptance)
        self.assertIn(self.human(), authors)
        self.assertIn(UNKNOWN, authors)
        self.assertNotIn(self.peer(), authors)
        self.assertEqual(w.eligible_judges(acceptance), (self.peer(),))

        basis = [content(self.SUBJECT, acceptance.target['rev'])]
        own = record('ACCEPTANCE', target=acceptance.target, outcome='PASS', actor=self.human(),
                     frame=self.frame_name(), basis=basis)
        # Deliberately false claim: SD-287 prevents a known author from gaining independence by attesting.
        false_claim = record('NON_AUTHORSHIP_ATTESTATION', target={'record': own['id']},
                             outcome='NOT_AUTHOR', actor=self.human())
        unattested = record('ACCEPTANCE', target=acceptance.target, outcome='PASS', actor=self.peer(),
                            frame=self.frame_name(), basis=basis)
        for attempt, verdict, records, key in (
                ('holder with attestation', own, [own, false_claim], self.private),
                ('peer without attestation', unattested, [unattested], self.private_b)):
            with self.subTest(attempt=attempt):
                before = self.gate_workflow()
                request = self.request(records, base_position=before.s.n)
                got = self.admit(self.sign(request, key, verdict['actor']))
                self.assertEqual(set(got.admitted), {r['id'] for r in records}, got)
                after = self.gate_workflow()
                self.assertTrue(after.d.j.nonind(verdict['id']))
                self.assertEqual(after.discharge(acceptance), 'OPEN')

        w = self.gate_workflow()
        self.assertEqual(w.s.position_of(false_claim['id']), w.s.position_of(own['id']))
        gate = w.required_gate(self.gate_target())
        self.assertIn(self.human(), w.eligible_judges(gate))
        decision = self.admitted(self.decide(qualifying=[self.result['id']]))
        self.assertEqual(self.gate(), (P, 'OPEN'))
        self.assertEqual(self.gate_workflow().discharge(acceptance), 'OPEN')
        self.admitted(self.decide('REJECT', supersedes=[decision['id']]))
        self.assertTrue(self.gate_workflow().s.superseded(decision['id']))
        self.assertEqual(self.gate(), (F, 'REFUSED'))
        self.assertEqual(self.gate_workflow().discharge(acceptance), 'OPEN')

        w = self.gate_workflow()
        verdict = record('ACCEPTANCE', target=acceptance.target, outcome='PASS', actor=self.peer(),
                         frame=self.frame_name(), basis=basis)
        verdict = with_id({**verdict, 'provenance': {'attempt': 2}})
        request = self.request(attested(verdict), base_position=w.s.n)
        got = self.admit(self.sign(request, self.private_b, self.peer()))
        self.assertIn(verdict['id'], got.admitted, got)
        w = self.gate_workflow()
        self.assertTrue(w.d.j.requirement(w.s.record(verdict['id'])))
        self.assertFalse(w.d.j.common_mode(verdict['id']))
        self.assertFalse(w.d.j.nonind(verdict['id']))
        self.assertEqual(w.d.j.judged_authors(verdict['id'], w.s.position_of(verdict['id'])), authors)
        self.assertEqual(w.discharge(acceptance), 'DISCHARGED')
        self.assertEqual(self.gate(), (F, 'REFUSED'))


class Legacy(TestCase):
    """B3's pins, updated for A19 (SD-297): they pinned the pre-A19 fail-closed LEGACY gate state, which the accepted
    amendment replaces. A19's own cells are in test_a19_legacy_approvals."""

    def test_b3_legacy_item_only_gate_is_derived_for_the_item_under_a19(self):
        """A19 effect 2: an item-only gate on LEGACY content the item's work changes is derived and decidable."""
        class NoPolicy(gated_recut('D3')):
            def extra_policy(self):
                return super().extra_policy().replace('gates = ["ordinary"]', 'gates = []')

        with fixture(NoPolicy) as f:
            f.prepare_assessed(changed=True)
            w = f.gate_workflow()
            self.assertEqual(w.s.mode('s1'), 'LEGACY')
            self.assertEqual(w.gate_names('s1'), ('ordinary',))
            gate = w.required_gate(f.gate_target())
            self.assertIsNotNone(gate)
            self.assertIn(gate.id, {o.id for o in w.of_kind('GATE')})

    def test_b3_legacy_policy_gate_outside_item_work_stays_underivable(self):
        """A19 effect 1: the exact current import alone makes LEGACY s1 valid. Effect 2 reads an item's work only: a
        candidate leaving s1's bytes unchanged does not work on s1, so its policy gate stays underivable."""
        with fixture(gated_recut('D3')) as f:
            f.prepare_assessed(changed=False)
            imported = f.acceptance('s1', legacy=True)
            w = f.w()
            self.assertEqual(w.s.mode('s1'), 'LEGACY')
            self.assertIn(imported['id'], w.d.acceptances('s1'))
            self.assertEqual(w.d.current(imported['id']), T)
            self.assertEqual(w.d.valid('s1'), T, 'A19 effect 1: no gate term in LEGACY validity')
            fw = f.gate_workflow()
            item = next(i for i in fw.items.all if i.unit == 'plan.work.item')
            self.assertEqual(item._subject_term_parts(frozenset({'s1'}))['gates'], F)
            self.assertIsNone(fw.required_gate(f.gate_target()))
            self.assertFalse(fw.of_kind('GATE'))
            with self.assertRaisesRegex(Refused, 'policy requires no such gate'):
                f.shown(qualifying=[f.result['id']])


@b.without_inherited
class ItemOnly(b.Repeatable):
    def extra_policy(self):
        return super().extra_policy().replace('gates = ["ordinary"]', 'gates = []')

    def test_b2_native_item_gate_all_owners(self):
        w = self.gate_workflow()
        self.assertEqual(w.s.policy.get('D3', 'gates'), [])
        gate = w.required_gate(self.gate_target())
        self.assertIsNotNone(gate)
        self.assertIn(gate.id, {o.id for o in w.of_kind('GATE')})
        outcomes = dict(Renderer(w, {'label': 'QUALIFIED'}, lambda *_: None).gate(gate).sections)[
            '5. Allowed outcomes and required fields']
        for outcome in ('REJECT', 'ACCEPT UNQUALIFIED', 'ACCEPT QUALIFIED'):
            self.assertIn(outcome, outcomes)
        result = self.cover()
        q = self.admitted(self.decide(qualifying=[result['id']]))
        self.assertEqual(self.gate(), (P, 'OPEN'))
        self.assertEqual(self.gate_workflow().briefing.qualified_gates()[0]['record'], q['id'])
        self.cover()
        self.admitted(self.decide(supersedes=[q['id']]))
        self.assertEqual(self.gate(), (T, 'DISCHARGED'))
        self.admitted(self.decide('REJECT'))
        self.assertEqual(self.gate(), (F, 'REFUSED'))
        b.assert_replays(self)

    def test_b2_undeclared_gate_and_unrelated_subject_refused(self):
        shown = self.shown(qualifying=[self.result['id']])
        target = shown['records'][0]['target']
        self.assertIn('REF_TARGET', self.codes(self.redecide(shown, target={**target, 'gate': 'undeclared'})))
        with self.assertRaises(Refused):
            self.shown(target={**self.gate_target(), 'gate': 'undeclared'})
        w = self.gate_workflow()
        unrelated = {'gate': 'ordinary', 'subject': w._triple('plan.work')}
        self.assertIsNone(w.required_gate(unrelated))


class Recut(TestCase):
    def test_t8_original_item_only_second_cutover_d1_d2(self):
        from ._scenario import on_record
        for domain in ('D1', 'D2'):
            class OriginalItemOnly(gated_recut(domain)):
                GATES = ()  # Original companion: first item ungated, only the follow-up declares ordinary.

                def extra_policy(self):
                    return super().extra_policy().replace('gates = ["ordinary"]', 'gates = []')

            with self.subTest(domain=domain), fixture(OriginalItemOnly) as f:
                f.changed_cutover('item', {'pkg/a.py': 'a = 2\n'})
                self.assertIsNone(f.gate_workflow().required_gate(f.gate_target()))
                revising1 = f.covering_review()
                accepted1 = f.acceptance('s1', frame=f.frame(), basis=[on_record(revising1['id'], mode='standing')])
                run1 = f.gate_workflow().s.runs.rid('s1')
                f.review()
                f.publish_change()
                f.rollback()
                f.assessed_carrier('again', {'pkg/a.py': 'a = 2\n'})
                f.cutover(f.cutover_record())
                self.assertEqual(f.state().policy.get(domain, 'gates'), [])
                item = f.gate_workflow().items.of(f.o.id)
                self.assertEqual(item._subject_term_parts(frozenset({'s1'}))['gates'], F)
                self.assertEqual(f.gate(), (F, 'OPEN'))
                revising2, gate2, accepted2 = f.gate_then_accept()
                self.assertEqual(accepted1['target'], accepted2['target'])
                self.assertNotEqual(run1, f.gate_workflow().s.runs.rid('s1'))
                self.assertEqual(f.gate_workflow().counting('s1'), [revising2['id']])
                f.review()
                self.assertNotIn('gates', f.due().unmet)
                f.publish_change()
                self.assertEqual(f.derive().eligible_gate_decisions('s1', 'ordinary'), [gate2['id']])

    def test_b2_historical_systems_and_unactivated_four_keep_item_gate_state(self):
        from ssds.derivation.frames import frame_state
        for system in ('ssds-rules/1', 'ssds-rules/2', 'ssds-rules/3', 'ssds-rules/4'):
            class Historical(carrier.SignedCarrier):
                SYSTEM = system
                FOLLOWUPS = ()
                BLOCK = carrier.author_block('work').replace('authority = "D3"',
                                                             'authority = "D3"\ngates = ["ordinary"]')
                MODES = {'*': carrier.UNGOVERNED, 'plan.work': {'mode': 'NATIVE', 'ruleset': system},
                         's1': {'mode': 'NATIVE', 'ruleset': system}}

            with self.subTest(system=system), fixture(Historical) as f:
                f.prepare_candidate('item', {'pkg/a.py': 'a = 2\n'})
                s = f.state()
                w = Workflow(Support(frame_state(s.h, s.n, f.x, s)))
                self.assertEqual(w.s.h.schema(w.s.n), 1)
                self.assertEqual(w.gate_names('s1'), ())
                self.assertIsNone(w.required_gate({'gate': 'ordinary', 'subject': w._triple('s1')}))

    def test_t8_item_only_second_cutover_d1_d2(self):
        for domain in ('D1', 'D2'):
            class ItemOnly(gated_recut(domain)):
                def extra_policy(self):
                    return super().extra_policy().replace('gates = ["ordinary"]', 'gates = []')
            with self.subTest(domain=domain), fixture(ItemOnly) as f:
                self.assertEqual(f.state().policy.get(domain, 'gates'), [])
                f.changed_cutover('item', {'pkg/a.py': 'a = 2\n'})
                _, gate1, _ = f.gate_then_accept()
                run1 = f.gate_workflow().s.runs.rid('s1')
                f.review()
                f.publish_change()
                f.rollback()
                f.assessed_carrier('again', {'pkg/a.py': 'a = 2\n'})
                f.cutover(f.cutover_record())
                self.assertEqual(f.gate(), (F, 'OPEN'))
                revising, gate2, _ = f.gate_then_accept()
                self.assertEqual(gate1['target']['subject'], gate2['target']['subject'])
                self.assertNotEqual(run1, f.gate_workflow().s.runs.rid('s1'))
                self.assertEqual(f.gate_workflow().counting('s1'), [revising['id']])
                self.assertEqual(f.gate_workflow().d.eligible_gate_decisions('s1', 'ordinary'), [gate2['id']])
                f.review()
                f.publish_change()
                w = f.w()
                target = {'gate': 'ordinary', 'subject': w._triple('s1')}
                self.assertEqual(w.discharge(w.required_gate(target)), 'DISCHARGED')


@b.without_inherited
class AdmittedU(SchemaTwo, carrier.SignedCarrier):
    """Ordinary native D3 authoring, then a policy gate. No cutover or genesis-unknown content is judged."""
    SYSTEM = 'ssds-rules/4'
    FOLLOWUPS = ()
    MODES = {'*': carrier.UNGOVERNED,
             'plan.work': {'mode': 'NATIVE', 'ruleset': SYSTEM}, 's1': {'mode': 'NATIVE', 'ruleset': SYSTEM}}
    gate_frame = False

    def extra_policy(self):
        return f'[domains.D3]\nacceptors = ["class:AGENT"]\ngates = []\ngate_holders = ["{self.human()}"]\n'

    def setUp(self):
        super().setUp()
        self.activate()

    def test_g10_u_claim_and_duplicate_at_admitted_head(self):
        from ssds.derivation import missing_record_source
        from ssds.ledger.append import append_entry, write_checkpoint
        from ssds.ledger.qualification import FileWitness
        from ._fixtures import entry
        from .test_gate_source_schema2 import at_schema
        import hashlib
        self.prepare_candidate('item', {'pkg/a.py': 'a = 2\n'})
        self.review()
        self.publish_change()
        # Bounded external policy input, like review_repairs.replace_owner: its producer is unbuilt, outside
        # the gate owner tested here. The real signed ledger reader folds it; no gate/support fact is seeded.
        s = self.w().s
        old = s.h.ruleset(s.n)
        data = s.h.objects[old['policy']].replace(b'gates = []', b'gates = ["ordinary"]')
        digest = 'sha256:' + hashlib.sha256(data).hexdigest()
        lifecycle = at_schema(record('RULESET_ADOPTION', target=None, actor=self.human(), fields={
            'system': old['system'], 'policy': digest, 'analyzers': json.loads(s.h.objects[old['analyzers']])}))
        last = self.entries()[-1]
        body = entry('demo', last.position + 1, last.digest, self.admission.key, lifecycle=lifecycle, obs=self.head())
        body['schema'] = 2
        made = append_entry(self.ledger, body, self.admission.key, last.commit, objects={digest: data})
        write_checkpoint(FileWitness(self.home.witness_root), made.checkpoint)
        w = self.w()
        self.assertEqual(w.s.mode('s1'), 'NATIVE')
        self.assertEqual(w.s.policy.get('D3', 'gates'), ['ordinary'])
        self.assertNotIn('UNKNOWN', w.s.h.authors('s1', w.s.cur('s1'), w.s.n))
        gate = w.required_gate(self.gate_target())
        self.assertEqual(w.discharge(gate), 'OPEN')
        accept = next(o for o in w.of_kind('ACCEPT') if o.target['subject'] == 's1')
        issued = self.issue_for(accept)
        inv, objects = self.inventory()
        inv['coverage']['examined'] = [r['source'] for r in missing_record_source(w, self.gate_target()['subject'])['sources']]
        inv['coverage']['examined'].append({'obligation': accept.id})
        self.examined = inv['coverage']['examined']
        result = self.bind(record('TASK_RESULT', target={'task': issued.envelope['task_id']}, outcome='COMPLETE',
                                  fields={'slots': {'claims': {'none': 'NONE_FOUND'}, 'findings': {'none': 'NONE_FOUND'},
                                                    'missing_records': inv}}), issued)
        del self.examined
        review = self.bind(record('REVIEW', target=self.gate_target()['subject'], outcome='PASS', basis=[
            {'mode': 'content', 'target': {'unit': 's1', 'rev': w.s.cur('s1')}, 'class': 'EXACT'}]), issued)
        got = self.admit(self.signed(issued, [result, review], extra={'objects': objects}))
        self.assertEqual(set(got.admitted), {result['id'], review['id']}, got)
        self.assertEqual(self.exclusions(), {})
        shown = self.shown()
        # A HUMAN-bound request resolves the claim in ADMITTED, the exact state it judges.
        got = self.admit(self.sign({**shown, 'claims': [gate.id]}))
        self.assertEqual((got.decision, got.reasons, got.refused), ('ACCEPT', (), ()), got)
        self.assertEqual(self.gate(), (T, 'DISCHARGED'))
        duplicate = self.admit(self.sign({**self.request([], base_position=self.last().position),
                                          'claims': [gate.id]}, actor=self.human()))
        # The discharged gate leaves the derived list. The real reference owner refuses its duplicate claim
        # before Legality's dedicated OBLIGATION_DISCHARGED branch; this is no receipt for that branch.
        self.assertEqual((duplicate.decision, duplicate.reasons),
                         ('REJECT', ('OBLIGATION_PREDICATE_UNMET', 'REF_OBLIGATION')), duplicate)
        self.assertEqual(self.gate(), (T, 'DISCHARGED'))


@b.without_inherited
class Unworked(AdmittedU):
    FOLLOWUPS = ('other',)

    def setUp(self):
        original = carrier.author_block

        def block(name, **kwargs):
            value = original(name, **kwargs)
            return value.replace('authority = "D3"', 'authority = "D3"\ngates = ["ordinary"]') \
                if name == 'other' else value

        with mock.patch.object(carrier, 'author_block', block):
            super().setUp()

    def framed(self):
        from ssds.derivation.frames import frame_state
        s = self.state()
        return Workflow(Support(frame_state(s.h, s.n, self.x, s)))

    def test_b2_another_items_gate_does_not_apply_to_this_frame(self):
        self.assertTrue(self.w().issuable('plan.work.other'))
        self.prepare_candidate('other', {'pkg/a.py': 'a = 3\n'})
        self.prepare_candidate('item', {'pkg/a.py': 'a = 2\n'})
        w = self.framed()
        self.assertEqual(w.gate_names('s1'), ())
        self.assertIsNone(w.required_gate({'gate': 'ordinary', 'subject': w._triple('s1')}))

    def test_b2_unaccepted_control_loosening_does_not_authorize_gate(self):
        self.prepare_candidate('other', {'pkg/a.py': 'a = 2\n'})
        self.assertIn('ordinary', self.framed().gate_names('s1'))
        path = self.product / 'plans/work.md'
        text = path.read_text()
        # Widen only the follow-up contract; its work key survives, but the loosening needs new acceptance.
        before, after = text.split('## Other', 1)
        path.write_text(before + '## Other' + after.replace('write_scope = ["ssds.manifest","s1","design"]',
                              'write_scope = ["ssds.manifest","s1","design","records"]'))
        moved = commit(self.product, 'fixture: unaccepted contract loosening')
        self.admission.absorb(list(self.entries()), moved)
        self.assertFalse(self.w().issuable('plan.work.other'))
        w = self.framed()
        self.assertTrue(any(i.unit == 'plan.work.other' for i in w.items.all))
        self.assertNotIn('ordinary', w.gate_names('s1'))
