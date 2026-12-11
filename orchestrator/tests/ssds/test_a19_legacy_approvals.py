"""Amendment A19 (SD-297): separate approvals for LEGACY content, as signed schema-2 ``ssds-rules/4`` histories.

The proposal's acceptance cells (Subject, Work, Reuse and rollback, Mixed modes, Item gate population, Safeguards and
compatibility) through the real owners: imports and judgments are signed and admitted, gate decisions are prepared by
the production composition, shown, signed and admitted, and integrations go through the Dispatcher's trial, the
composed Admission and its publisher. No obligation, gate, support or workflow fact is seeded. Slice 3's four
structural cells are ``test_phase_g_7bii_consumers`` T23 and ``test_phase_g_7biii_unit`` T9/T17/T18 (D1, D2).
"""
from contextlib import contextmanager
from unittest import TestCase

from ssds.derivation import F, P, T, Workflow
from ssds.interface.render import Renderer
from ssds.ledger.read import with_id

from ._a18_fixture import Investigation
from ._fixtures import record
from ._gate_consumers import checkpoint, replay
from ._gate_decisions import gated_recut
from ._recutover_fixture import fixture, native_fixture
from ._scenario import attested, content


def no_policy_gate(domain):
    """The item declares ``ordinary``; the domain's policy requires no gate (an item-only gate)."""
    class ItemOnly(gated_recut(domain)):
        def extra_policy(self):
            return super().extra_policy().replace('gates = ["ordinary"]', 'gates = []')
    return ItemOnly


def head_target(f):
    w = f.w()
    return {'gate': 'ordinary', 'subject': w._triple('s1')}


def validity(w, subject='s1'):
    return w.d.sat({'mode': 'validity', 'target': {'unit': subject, 'rev': w.s.cur(subject)}, 'class': 'EXACT'},
                   w._value)


def work_gate(f, **kw):
    """The A18 coverage reading this gate's showing needs, then the decision through the production route."""
    Investigation.reading(f, Investigation.request_reading(f))
    return f.admitted(f.decide(**kw))


def classified_work_gate(f):
    """``work_gate`` on a triple whose predecessor coverage left a carried finding (the earlier A18 request): the
    investigator's reading classifies it, as a typed missing-record entry, NON_MATERIAL_LIMITATION for this triple.
    The classification is the investigator's synthetic judgment; Admission and derivation evaluate it."""
    from unittest import mock
    from ssds.derivation.missing_records import missing_records
    from .test_gate_source_schema2 import SchemaFixture
    target = f.gate_target()['subject']
    carried = [row['source'] for row in missing_records(f.gate_workflow(), target)['carry'] if not row['screened']]
    original = SchemaFixture.inventory

    def inventory(self, coverage='COMPLETE'):
        value, objects = original(self, coverage)
        reason = value['coverage']['basis']
        value['entries'] = [{'id': f'carried-{i}', 'targets': [target], 'class': 'NON_MATERIAL_LIMITATION',
                             'reason': reason, 'continuation': None,
                             'missing': {'expected': {'anchor': source, 'locator': reason, 'digest': None}}}
                            for i, source in enumerate(carried)]
        return value, objects
    q = Investigation.request_reading(f)
    with mock.patch.object(SchemaFixture, 'inventory', inventory):
        Investigation.reading(f, q)
    return f.admitted(f.decide())


def blocked_on_gates(t, f):
    """A missing or failing item gate blocks: the Dispatcher's trial waits, and Admission refuses the integration."""
    t.assertEqual(f.due().unmet, ('gates',))
    before = f.head()
    got = f.composed().admit(f.integrating_request())
    t.assertEqual(got.decision, 'REJECT', got)
    t.assertIn('OBLIGATION_PREDICATE_UNMET', got.reasons)
    t.assertIsNone(f.last().entry['admission']['integrates'])
    t.assertEqual(f.head(), before)


class Subject(TestCase):
    """A19 effect 1: the exact current legacy import alone supplies a LEGACY subject's validity; no gate does."""

    def test_d1_d4_exact_current_import_makes_the_legacy_subject_valid(self):
        for domain in ('D1', 'D2', 'D3', 'D4'):
            with self.subTest(domain=domain), fixture(gated_recut(domain)) as f:
                w = f.w()
                self.assertEqual((w.s.mode('s1'), w.s.policy.get(domain, 'gates')), ('LEGACY', ['ordinary']))
                self.assertEqual((w.d.valid('s1'), validity(w)), (P, P),
                                 'no import: provisional under A21 term (1) (SD-125, SD-313)')
                imported = f.acceptance('s1', legacy=True)
                w = f.w()
                self.assertEqual(w.d.acceptances('s1'), [imported['id']])
                self.assertEqual((w.d.current(imported['id']), w.d.gterm('s1', 'ordinary', w._value)), (T, F))
                self.assertEqual((w.d.valid('s1'), validity(w)), (T, T))
                # Outside every item's work the LEGACY policy gate stays underivable (effect 2 reads items only).
                self.assertIsNone(w.required_gate(head_target(f)))
                self.assertFalse(w.of_kind('GATE'))
                self.assertFalse([o for o in w.of_kind('ACCEPT') if w.subject_of(o) == 's1'])

    def test_a_native_validity_consumer_is_admitted_at_p_then_reads_the_import(self):
        """SC-LG-1 LG-F2's Admission contrast, as A21 amends it (N4): a NATIVE acceptance relying on validity(s1) is
        admitted at P before the import (Admission's stale test is F only) and is current T after it."""
        from .test_phase_g_7a_schema import NATIVE
        for domain in ('D1', 'D3'):
            base = gated_recut(domain)

            class Consumer(base):
                MODES = {**base.MODES, 'src': NATIVE}

            with self.subTest(domain=domain), fixture(Consumer) as f:
                def rely():
                    w = f.w()
                    dep = {**content('s1', w.s.cur('s1')), 'mode': 'validity'}
                    rec = record('ACCEPTANCE', target=w._triple('src'), outcome='PASS', actor=f.human(),
                                 basis=[content('src', w.s.cur('src')), dep])
                    return rec, f.by_human(*attested(rec))
                rec, got = rely()
                self.assertEqual((got.decision, dict(got.refused).get(rec['id'])), ('ACCEPT', None), got)
                self.assertIn(rec['id'], got.admitted)
                self.assertEqual(f.derive().current(rec['id']), P)
                f.acceptance('s1', legacy=True)
                self.assertEqual(f.derive().current(rec['id']), T)

    def test_stale_wrong_scope_or_missing_import_gives_no_validity_and_a_gate_never_substitutes(self):
        with fixture(gated_recut('D1')) as f:
            old = f.acceptance('s1', legacy=True)
            self.assertEqual(f.derive().valid('s1'), T)
            f.prepare_assessed(changed=True)
            f.review()
            decision = work_gate(f)
            f.publish_change()
            d = f.derive()
            # The import names the old revision: stale. The passing work gate on the new triple does not substitute.
            self.assertNotEqual(old['target']['rev'], d.s.cur('s1'))
            self.assertEqual(d.acceptances('s1'), [])
            self.assertEqual(d.eligible_gate_decisions('s1', 'ordinary'), [decision['id']])
            self.assertEqual((d.gterm('s1', 'ordinary', Workflow(d)._value), d.valid('s1')), (T, P),
                             'A21 term (1): P, never T')
            # An import of the current revision under another scope supplies nothing.
            s, scope, rev = d.s.subject_triple('s1')
            wrong = record('LEGACY_ACCEPTANCE', target={'subject': s, 'scope_id': 'sha256:' + '1' * 64, 'rev': rev},
                           outcome='IMPORTED', actor=f.human(), basis=[content(s, rev)],
                           fields={'legacy': ['fixture:exact-scope-acceptance']})
            f.by_human(wrong)
            d = f.derive()
            self.assertEqual((d.acceptances('s1'), d.valid('s1')), ([], P))
            fresh = f.acceptance('s1', legacy=True)
            d = f.derive()
            self.assertEqual((d.acceptances('s1'), d.valid('s1')), ([fresh['id']], T))


class Work(TestCase):
    """A19 effect 2: a gated item changing LEGACY content; its gate is prepared, shown, signed, admitted and read by
    the real integration; a missing gate blocks; gate and integration may precede the import."""

    def trajectory(self, cls):
        with fixture(cls) as f:
            imported_before = f.acceptance('s1', legacy=True)
            f.prepare_assessed(changed=True)
            w = f.gate_workflow()
            self.assertEqual(w.s.mode('s1'), 'LEGACY')
            gate = w.required_gate(f.gate_target())
            self.assertIsNotNone(gate)
            self.assertEqual(gate.params, {}, 'no revision run on a LEGACY subject')
            self.assertIn(gate.id, {o.id for o in w.of_kind('GATE')})
            self.assertFalse([o for o in w.obligations if o.kind in ('ACCEPT', 'REVIEW_REVISION')
                              and w.subject_of(o) == 's1'], 'no native acceptance or revision duty')
            brief = Renderer(w, {'label': 'QUALIFIED'}, lambda *_: None).gate(gate)
            self.assertEqual(brief.governs['mode'], 'NATIVE', 'the holder approves SSDS work: SSDS\'s gate brief')
            self.assertIn('ACCEPT UNQUALIFIED', dict(brief.sections)['5. Allowed outcomes and required fields'])
            f.review()
            blocked_on_gates(self, f)
            shown = f.shown()
            core = shown['objects'][shown['records'][0]['target']['core']]
            self.assertIn(imported_before['id'], core, 'the retained showing names the import')
            decision = work_gate(f)
            self.assertEqual(f.gate(), (T, 'DISCHARGED'))
            self.assertEqual(f.due().unmet, ())
            saved = checkpoint(f)
            k = f.publish_change()
            d = f.derive()
            self.assertEqual((d.s.mode('s1'), d.acceptances('s1'), d.valid('s1')), ('LEGACY', [], P),
                             'integrated before any import of the new revision: P under A21 term (1)')
            item = f.w().items.of(f.o.id)
            self.assertEqual((item.predicate_terms['gates'], f.w().discharge(f.o)), (T, 'DISCHARGED'))
            imported = f.acceptance('s1', legacy=True)
            d = f.derive()
            self.assertEqual((d.acceptances('s1'), d.valid('s1')), ([imported['id']], T))
            self.assertEqual(d.eligible_gate_decisions('s1', 'ordinary'), [decision['id']])
            replay(f, ('s1',), (imported_before['id'], decision['id'], imported['id']), saved)
            return k

    def test_policy_required_gate(self):
        for domain in ('D1', 'D3'):
            with self.subTest(domain=domain):
                self.trajectory(gated_recut(domain))

    def test_item_only_gate(self):
        for domain in ('D1', 'D3'):
            with self.subTest(domain=domain):
                self.trajectory(no_policy_gate(domain))


class Reuse(TestCase):
    """Eligible same-triple decisions count across items and a tenure restart; validity needs a fresh import."""

    def test_a_surviving_native_decision_counts_for_the_item_after_rollback(self):
        """SC-LG-1 LG-F3's trajectory: native gate and acceptance, integration, signed rollback. The native gate on the
        unchanged triple still counts for the integrated item's unlatched gate term; neither it nor the native
        acceptance revives validity, which needs a fresh legacy import."""
        with fixture(gated_recut('D1')) as f:
            f.changed_cutover('item', {'pkg/a.py': 'a = 2\n'})
            _, gate, native = f.gate_then_accept()
            f.review()
            f.publish_change()
            o = f.o
            self.assertEqual(f.derive().valid('s1'), T)
            f.rollback()
            w = f.w()
            self.assertEqual(w.s.mode('s1'), 'LEGACY')
            self.assertEqual((w.d.acceptances('s1'), w.d.valid('s1')), ([], P),
                             'no native acceptance revives: P under A21 term (1), never T')
            self.assertEqual(w.d.eligible_gate_decisions('s1', 'ordinary'), [gate['id']])
            self.assertEqual(w.d.gterm('s1', 'ordinary', w._value), T)
            self.assertEqual(w.items.of(o.id).predicate_terms['gates'], T)
            self.assertFalse(w.of_kind('GATE'), 'the answered gate owes nothing')
            imported = f.acceptance('s1', legacy=True)
            w = f.w()
            self.assertEqual((w.d.acceptances('s1'), w.d.valid('s1')), ([imported['id']], T))

    def test_an_old_tenure_import_does_not_revive(self):
        """An exact import before a cutover names the same triple after the rollback, but an ended tenure's import
        never counts again (§19.4); the work gate never substitutes; a fresh import does."""
        with fixture(gated_recut('D3')) as f:
            old = f.acceptance('s1', legacy=True)
            self.assertEqual(f.derive().valid('s1'), T)
            f.prepare_assessed(changed=False)
            f.cutover(f.cutover_record())
            work_gate(f)
            f.acceptance('s1', frame=f.frame())
            f.review()
            f.publish_change()
            f.rollback()
            d = f.derive()
            self.assertEqual(d.s.mode('s1'), 'LEGACY')
            self.assertEqual(d.s.subject_triple('s1'), tuple(old['target'][k] for k in ('subject', 'scope_id', 'rev')))
            self.assertEqual((d.acceptances('s1'), d.valid('s1')), ([], P))
            fresh = f.fresh_import(old, '2026-12-06T00:00:00Z')
            d = f.derive()
            self.assertEqual((d.acceptances('s1'), d.valid('s1')), ([fresh['id']], T))


class Across(TestCase):
    """One decision, keyed by its exact triple, counts for a later item reaching that triple; a changed triple
    needs its own decision."""

    def test_same_triple_decision_counts_across_items(self):
        base = gated_recut('D3')

        class Three(base):
            FOLLOWUPS = ('again', 'third')

        with fixture(Three) as f:
            f.prepare_candidate('item', {'pkg/a.py': 'a = 2\n'})
            f.review()
            first = work_gate(f)
            f.publish_change()
            f.prepare_candidate('again', {'pkg/a.py': 'a = 1\n'})
            f.review()
            self.assertEqual(f.frame_workflow().d.eligible_gate_decisions('s1', 'ordinary'), [], 'changed triple')
            blocked_on_gates(self, f)
            classified_work_gate(f)
            f.publish_change()
            decisions = set(f.state().of_kind('GATE_DECISION'))
            f.prepare_candidate('third', {'pkg/a.py': 'a = 2\n'})
            f.review()
            w = f.frame_workflow()
            self.assertEqual(w.d.eligible_gate_decisions('s1', 'ordinary'), [first['id']])
            self.assertFalse(w.of_kind('GATE'))
            self.assertEqual(f.due().unmet, ())
            f.publish_change()
            d = f.derive()
            self.assertEqual(set(d.s.of_kind('GATE_DECISION')), decisions, 'no new decision was needed')
            self.assertEqual(d.valid('s1'), P, 'the work approval supplies no acceptance: P under A21 term (1)')


@contextmanager
def t23(domain, *, native_gate=True, legacy_gate=True, release=True):
    """7b-ii T23's lint-clean mixed-mode carrier (NATIVE prospective s2, LEGACY s1, the manifest) up to its trial."""
    from ._gate_consumers import schema_two, lint_clean, legacy_work_gate
    from ._unit_cutover_fixture import fixture as unit_fixture
    from .test_phase_g_7bii_consumers import consumer
    from ._scenario import on_record
    with unit_fixture(schema_two(lint_clean(consumer(domain, True)), 's2')) as f:
        f.proposal(); f.prepare_assessed(False); f.cutover()
        if release:
            f.release('p')
        _, issued, _ = f.dispatch()
        r = f.revising_result(issued)
        f.assertIn(r['id'], f.admit(f.signed(issued, [r])).admitted)
        if native_gate:
            work_gate(f)
        f.acceptance('s2', frame=f.frame(), basis=[on_record(r['id'], mode='standing')])
        f.review()
        if legacy_gate:
            legacy_work_gate(f, 's1')
        yield f


class MixedModes(TestCase):
    """LEGACY and NATIVE subjects in one item owe the union of their gates; a prospective cutover keeps its native
    terms and required release (the full positives are 7b-ii T23 and 7b-iii T9/T17/T18)."""

    def test_omitting_the_native_gate_blocks(self):
        with t23('D1', native_gate=False) as f:
            self.assertEqual(f.frame_workflow().d.gterm('s1', 'ordinary', f.frame_workflow()._value), T)
            blocked_on_gates(self, f)

    def test_omitting_the_legacy_release_blocks_whatever_the_gates(self):
        with t23('D1', release=False) as f:
            w = f.frame_workflow()
            self.assertEqual([w.d.gterm(s, 'ordinary', w._value) for s in ('s1', 's2')], [T, T])
            self.assertNotEqual(f.one().missing, ())
            self.assertFalse(f.due().due)
            got = f.composed().admit(f.integrating_request())
            self.assertEqual(got.decision, 'REJECT', got)
            self.assertIsNone(f.last().entry['admission']['integrates'])


class Safeguards(TestCase):
    """Existing restrictions stay: required judgments, challenges, adverse and qualified decisions, holders, showings,
    and the frozen systems and unactivated schema 1."""

    def test_qualified_and_adverse_decisions_enter_the_minimum(self):
        with fixture(gated_recut('D3')) as f:
            f.prepare_assessed(changed=True)
            f.review()
            Investigation.reading(f, Investigation.request_reading(f))
            stale = f.shown()
            f.acceptance('s1', legacy=True)  # moves the head: the earlier showing is stale
            self.assertEqual(f.codes(f.redecide(stale)), ('REF_GATE_SHOWING',))
            q = f.admitted(f.decide(qualifying=[f.result['id']]))
            self.assertEqual(f.gate(), (P, 'OPEN'))
            self.assertIn(q['id'], [row['record'] for row in f.gate_workflow().briefing.qualified_gates()])
            self.assertEqual(f.due().unmet, ('predicate',), 'a provisional gate term discharges nothing')
            work_gate(f)  # each unqualified decision examines the sources it is shown, earlier decisions included
            self.assertEqual(f.gate(), (P, 'OPEN'), 'another pass does not erase the qualified decision')
            work_gate(f, supersedes=[q['id']])
            self.assertEqual(f.gate(), (T, 'DISCHARGED'))
            self.assertEqual(f.due().unmet, ())
            f.admitted(f.decide('REJECT'))
            self.assertEqual(f.gate(), (F, 'REFUSED'))
            blocked_on_gates(self, f)

    def test_a_trusted_non_holder_decides_nothing(self):
        base = gated_recut('D3')

        class Elsewhere(base):
            def extra_policy(self):
                from ._fixtures import human_key
                from ssds.ledger.read import human_key_id
                _, public = human_key(self.root, 'designated-elsewhere')
                return super().extra_policy().replace(f'gate_holders = ["{self.human()}"]',
                                                      f'gate_holders = ["{human_key_id(public)}"]')

        with fixture(Elsewhere) as f:
            f.prepare_assessed(changed=True)
            f.review()
            Investigation.reading(f, Investigation.request_reading(f))
            self.assertEqual(f.codes(f.decide()), ('AUTH_ACTOR',))
            self.assertEqual(f.gate(), (F, 'OPEN'))

    def test_required_judgments_and_challenges_still_bind_validity(self):
        base = gated_recut('D3')

        class Judged(base):
            def extra_policy(self):
                return super().extra_policy().replace('gates = ["ordinary"]',
                                                      'gates = ["ordinary"]\nrequired_judgments = ["REVIEW"]')

        with fixture(Judged) as f:
            f.acceptance('s1', legacy=True)
            self.assertEqual(f.derive().valid('s1'), F, 'a required judgment is still required')
        with fixture(gated_recut('D3')) as f:
            imported = f.acceptance('s1', legacy=True)
            self.assertEqual(f.derive().valid('s1'), T)
            c = record('CHALLENGE', target={'record': imported['id']}, actor=f.human(),
                       fields={'blocking': True, 'serious': False, 'inquiry': 'CONFIRMATORY'})
            got = f.by_human(c)
            self.assertIn(c['id'], got.admitted, got)
            self.assertEqual(f.derive().valid('s1'), F, 'a standing blocking challenge of the import')

    def test_unactivated_schema_one_keeps_todays_meaning(self):
        """/4 before schema-2 activation: the LEGACY policy gate still conditions validity, no item gate on LEGACY
        content is derivable, and the manifest stays in an item's gate conjunct."""
        from ssds.derivation.state import a19
        from ._recutover_fixture import frame_workflow
        with native_fixture('D3', gated=True) as f:
            f.acceptance('s1', legacy=True)
            d = f.derive()
            self.assertEqual((d.s.h.schema(d.s.n), a19(d.s)), (1, False))
            self.assertEqual((d.s.mode('s1'), d.valid('s1')), ('LEGACY', F))
            f.prepare_assessed(changed=True)
            w = frame_workflow(f)
            self.assertEqual((w.gate_names('s1'), w.decidable_gates('s1')), (('ordinary',), ()))
            self.assertIsNone(w.required_gate({'gate': 'ordinary', 'subject': w._triple('s1')}))
            item = w.items.of(f.o.id)
            self.assertEqual(item._subject_term_parts(frozenset({'s1'}))['gates'], F)
            self.assertEqual(item._subject_term_parts(frozenset({'ssds.manifest'}))['gates'], F)

    def test_ungoverned_content_stays_outside_a19(self):
        """A19 names LEGACY subjects only: an item's work on UNGOVERNED content derives no gate there."""
        base = gated_recut('D3')

        class Ungoverned(base):
            MODES = {**base.MODES, 's1': {'mode': 'UNGOVERNED'}}

        with fixture(Ungoverned) as f:
            f.prepare_assessed(changed=True)
            w = f.gate_workflow()
            self.assertEqual(w.s.mode('s1'), 'UNGOVERNED')
            self.assertIn('s1', w._item_gates)
            self.assertEqual(w.decidable_gates('s1'), ())
            self.assertIsNone(w.required_gate(f.gate_target()))
            self.assertFalse(w.of_kind('GATE'))


class Repair(TestCase):
    """Repairs after Codex Sol's NO-PASS of b589091f (B1, B2) and its M7 discriminator."""

    def test_legacy_d1_d2_gate_brief_matches_readiness(self):
        """B1: a LEGACY D1/D2 work gate waits on no native revision assessment; its brief says so, and says the decision
        approves SSDS work, not the legacy content. The real readiness and an admitted decision agree."""
        from .test_gate_lift_l8i_integration import AUTHOR_SLOTS
        for domain in ('D1', 'D2'):
            with self.subTest(domain=domain), fixture(gated_recut(domain)) as f:
                f.prepare_candidate('item', {'pkg/a.py': 'a = 2\n'},
                                    {**AUTHOR_SLOTS, 'revision_assessments': {'none': 'NONE_MADE'}})
                f.review()
                Investigation.reading(f, Investigation.request_reading(f))
                w = f.gate_workflow()
                gate = w.required_gate(f.gate_target())
                self.assertEqual((w.s.mode('s1'), w.s.view.structure.kind('s1'), gate.params), ('LEGACY', domain, {}))
                self.assertEqual((w.counting('s1'), w.readiness(gate).state, w.readiness(gate).waiting_on),
                                 ([], 'READY', ()))
                text = dict(Renderer(w, {'label': 'QUALIFIED'}, lambda *_: None).gate(gate).sections)[
                    '3. D1/D2 revision assessments']
                self.assertNotIn('not ready', text)
                self.assertIn('not applicable', text)
                self.assertIn('approves the item\'s SSDS work and supplies no acceptance of the legacy content', text)
                f.admitted(f.decide())
                self.assertEqual(f.gate(), (T, 'DISCHARGED'))

    def test_a_replaced_frame_decision_does_not_count(self):
        """Abandoned frame: a decision in a candidate's frame that never integrates does not act in a later item's
        frame on the very same triple."""
        with fixture(gated_recut('D3')) as f:
            f.prepare_candidate('item', {'pkg/a.py': 'a = 2\n'})
            f.review()
            old = work_gate(f)
            triple = f.gate_target()['subject']
            f.prepare_candidate('again', {'pkg/a.py': 'a = 2\n'})
            w = f.gate_workflow()
            self.assertEqual(f.gate_target()['subject'], triple)
            self.assertFalse(w.s.acts(old['id']))
            self.assertEqual(w.d.eligible_gate_decisions('s1', 'ordinary'), [])
            self.assertEqual(f.gate(), (F, 'OPEN'))

    def test_m7_a_legacy_manifest_in_item_work_owes_no_gate(self):
        """Codex's M7 discriminator: a LEGACY manifest in the item's actual frame work derives no GATE (effect 3 and
        the NO_ACCEPT_KINDS guard), while its item-gate contribution is T."""
        from ._gate_consumers import schema_two, lint_clean
        from ._unit_cutover_fixture import fixture as unit_fixture
        from .test_phase_g_7bii_consumers import consumer
        base = schema_two(lint_clean(consumer('D1', True)), 's2')

        class LegacyManifest(base):
            MODES = {**base.MODES, 'ssds.manifest': dict(base.MODES['s1'])}

        with unit_fixture(LegacyManifest) as f:
            f.proposal()
            f.prepare_assessed(False)
            w = f.frame_workflow()
            target = {'gate': 'ordinary', 'subject': w._triple('ssds.manifest')}
            self.assertEqual(w.s.mode('ssds.manifest'), 'LEGACY')
            self.assertIn('ordinary', w._item_gates['ssds.manifest'])
            self.assertEqual(w.items.of(f.o.id)._subject_term_parts(frozenset({'ssds.manifest'}))['gates'], T)
            self.assertIsNone(w.required_gate(target))
            self.assertFalse([o for o in w.of_kind('GATE') if o.target['subject']['subject'] == 'ssds.manifest'])

    def test_frozen_systems_keep_legacy_validity_and_gates(self):
        """/1-/3 and unactivated /4: a LEGACY subject's policy gate still conditions validity after an exact import,
        and an item's work on it derives no gate."""
        from . import test_gate_lift_l8i_integration as carrier
        from ssds.derivation.frames import frame_state
        from ssds.derivation import Support
        from ssds.derivation.state import a19
        from .test_phase_g_7a_schema import LEGACY
        for system in ('ssds-rules/1', 'ssds-rules/2', 'ssds-rules/3', 'ssds-rules/4'):
            class Historical(carrier.SignedCarrier):
                SYSTEM = system
                FOLLOWUPS = ()
                BLOCK = carrier.author_block('work').replace('authority = "D3"',
                                                             'authority = "D3"\ngates = ["ordinary"]')
                MODES = {'*': carrier.UNGOVERNED, 'plan.work': {'mode': 'NATIVE', 'ruleset': system}, 's1': LEGACY}

                def extra_policy(self):
                    h = self.human()
                    return (super().extra_policy() + f'gates = ["ordinary"]\ngate_holders = ["{h}"]\n'
                            + f'\n[legacy_owners]\n"7.2.1" = "{h}"\n')

            with self.subTest(system=system), fixture(Historical) as f:
                imported = f.acceptance('s1', legacy=True)
                d = f.derive()
                self.assertEqual((d.s.mode('s1'), a19(d.s), d.acceptances('s1')), ('LEGACY', False, [imported['id']]))
                self.assertEqual((d.current(imported['id']), d.valid('s1')), (T, F))
                f.prepare_candidate('item', {'pkg/a.py': 'a = 2\n'})
                s = f.state()
                w = Workflow(Support(frame_state(s.h, s.n, f.x, s)))
                self.assertEqual(w.decidable_gates('s1'), ())
                self.assertIsNone(w.required_gate({'gate': 'ordinary', 'subject': w._triple('s1')}))
                self.assertFalse(w.of_kind('GATE'))

    def test_required_evidence_missing_then_failing_on_the_legacy_work_gate(self):
        """B2, required evidence: on LEGACY work an unavailable, then failing, required evidence obligation refuses an
        unqualified work-gate decision (OBLIGATION_GATE_EVIDENCE) and keeps the import from making s1 valid; the item's
        trial waits on evidence and gates."""
        from unittest import mock
        from . import _cutover4_dispatch_fixture as dispatch, test_gate_lift_l3c as plans
        from . import test_phase_f_step9d_iii as runs
        from .test_gate_slice2b import SPEC_UNIT, Evidence
        from ._scenario import on_record
        from ssds.dispatcher import realize
        from ssds.ledger.qualification import Home
        base = gated_recut('D3')

        class LegacyEvidence(base):
            EXTRA_FILES = {**base.EXTRA_FILES, 's.py': runs.SPEC.replace('code', 's1'),
                           's.ssds-spec.toml': runs.DECLARATION}
            chain = Evidence.chain
            realized = Evidence.realized

            def setUp(self):
                with mock.patch.object(dispatch, 'NESTED', dispatch.NESTED + SPEC_UNIT), mock.patch.object(
                        plans, 'RunnerKey', lambda: realize.RunnerKey(Home(self.home.root), 'demo', 'ci')):
                    super().setUp()

            def extra_policy(self):
                return super().extra_policy().replace('gates = ["ordinary"]', 'gates = ["ordinary"]\nevidence = true')

        with fixture(LegacyEvidence) as f:
            self.assertEqual(len(f.w().s.evidence.required('s1')), 1)
            f.acceptance('s1', legacy=True)
            self.assertEqual(f.derive().valid('s1'), F, 'the import does not replace required evidence')
            f.prepare_assessed(changed=True)
            f.review()
            Investigation.reading(f, Investigation.request_reading(f))
            row, = f.gate_workflow().briefing.required_evidence('s1')
            self.assertEqual(row['status'], 'UNAVAILABLE')
            self.assertEqual(f.codes(f.decide()), ('OBLIGATION_GATE_EVIDENCE',))
            real = f.realized(runs.BAD)
            rec = record('EVIDENCE_ASSESSMENT', actor=f.human(), outcome='FAIL', basis=[on_record(real['id'])],
                         target={'realization': real['id'], 'obligation': runs.obligation_token('s1', 'spec')},
                         fields={'mode': 'ORDINARY', 'reading': real['target']['spec'], 'failing_outputs': ['x']},
                         frame=real['frame'])
            self.assertIn(rec['id'], f.by_human(*attested(rec)).admitted)
            Investigation.reading(f, Investigation.request_reading(f))
            row, = f.gate_workflow().briefing.required_evidence('s1')
            self.assertEqual(row['status'], 'failing')
            self.assertEqual(f.codes(f.decide()), ('OBLIGATION_GATE_EVIDENCE',))
            self.assertEqual(f.gate(), (F, 'OPEN'))
            self.assertIn('gates', f.due().unmet)

    def test_quarantine_restricts_legacy_as_native(self):
        """B2, quarantine: absorbed legacy content under a standing QUARANTINE leaves s1 invalid despite an exact
        import, and its work gate waits on the quarantine; every later outcome is the same as for NATIVE s1."""
        from .test_phase_g_7a_schema import NATIVE
        outcomes = {}
        for mode in ('LEGACY', 'NATIVE'):
            base = gated_recut('D3')

            class Mode(base):
                MODES = {**base.MODES, 's1': NATIVE} if mode == 'NATIVE' else base.MODES

            with self.subTest(mode=mode), fixture(Mode) as f:
                f.set_ref(f.foreign_on(f.head(), 'pkg/a.py', 'a = 3\n'))
                f.incarnation().admit(f.human_request())
                absorption = next(e.digest for e in reversed(f.entries()) if e.entry['entry_kind'] == 'ABSORPTION')
                if mode == 'LEGACY':
                    f.acceptance('s1', legacy=True)
                    self.assertEqual(f.derive().valid('s1'), T)
                q = record('INTAKE_DISPOSITION', target={'absorption': absorption}, outcome='QUARANTINE',
                           actor=f.human(), fields={'paths': ['pkg/a.py']},
                           basis=[{'mode': 'identity', 'target': {'absorption': absorption}, 'class': 'EXACT'}])
                self.assertIn(q['id'], f.by_human(q).admitted)
                self.assertEqual((f.derive().ok('s1'), f.derive().valid('s1')), (False, F))
                f.prepare_assessed(changed=True)
                f.review()
                w = f.gate_workflow()
                self.assertEqual(w.s.mode('s1'), mode)
                ready = w.readiness(w.required_gate(f.gate_target()))
                self.assertEqual(ready.state, 'WAITING')
                self.assertIn('QUARANTINE', ready.waiting_on[0])
                Investigation.reading(f, Investigation.request_reading(f))
                rec, got = f.decide()
                after = f.gate_workflow()
                integrated = f.composed().admit(f.integrating_request())
                outcomes[mode] = (got.decision, got.refused, f.gate(), after.d.valid('s1'),
                                  integrated.decision, integrated.reasons)
        self.assertEqual(outcomes['LEGACY'], outcomes['NATIVE'], 'A19 changes no quarantine restriction')

    def test_a_loss_withdraws_the_legacy_work_gate(self):
        """B2, loss: a LEDGER_LOSS after the work-gate decision leaves the decision recorded but not continuous; the
        gate term falls to F, a REVALIDATE is owed, and the integration waits and is refused."""
        from ssds.ledger.read import ledger_ref
        from ._fixtures import git, sshsig
        with fixture(gated_recut('D3')) as f:
            f.prepare_assessed(changed=True)
            f.review()
            decision = work_gate(f)
            self.assertEqual((f.gate(), f.due().unmet), ((T, 'DISCHARGED'), ()))
            self.assertEqual(f.admit(f.human_request()).decision, 'ACCEPT')
            tip = f.entries()[-1]
            git(f.ledger, 'update-ref', ledger_ref('demo'), git(f.ledger, 'rev-parse', tip.commit + '~1'))
            self.assertEqual(f.admission.qualification(f.admission.chain()).state, 'ROLLBACK')
            loss = record('LEDGER_LOSS', target=None, actor=f.human(), fields=f.admission.prepare_loss())
            f.admission.admit_lifecycle(loss, sshsig(f.private, f.admission.lifecycle_message(loss)), None)
            w = f.gate_workflow()
            self.assertIn(decision['id'], w.s.records)
            self.assertFalse(w.s.cont(decision['id']))
            self.assertEqual(w.d.gterm('s1', 'ordinary', w._value), F)
            self.assertIn('REVALIDATE', {o.kind for o in w.obligations})
            self.assertIn('gates', f.due().unmet)
            got = f.composed().admit(f.integrating_request())
            self.assertEqual(got.decision, 'REJECT', got)
            self.assertIsNone(f.last().entry['admission']['integrates'])
