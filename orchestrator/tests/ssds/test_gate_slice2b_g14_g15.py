"""Bounded slice-2b completion: signed loss-core replay and the F1 entry-route matrix."""
import importlib
import json
from contextlib import ExitStack
from dataclasses import replace
from unittest import mock

from ssds.admission import engine
from ssds.admission.request import BoundaryRefused, EntryInvalid
from ssds.cli import Composition
from ssds.derivation import F, P, Support, Workflow, derive, gate_exclusions, missing_record_source, queries
from ssds.derivation.frames import frame_state
from ssds.interface.render import Renderer
from ssds.ledger.read import ledger_ref
from . import test_gate_slice2b as b
from ._fixtures import git, record, sshsig


@b.without_inherited
class LossReplay(b.Native):
    def test_g14_signed_loss_preserves_old_core_and_replays_fresh_core(self):
        result = self.cover()
        core_owner = importlib.import_module('ssds.derivation.gate_core')
        # /27's projection (8e4acdf4) is the current projection with records unmodified.
        # Exercise that projection as well as its version, before there is any loss.
        with mock.patch('ssds.derivation.history.DERIVATION_VERSION', 'ssds-derivation/27'), \
                mock.patch.object(core_owner, '_shown', side_effect=lambda r: r):
            old_request = self.shown(qualifying=[result['id']])
            old = self.admitted(self.redecide(old_request))
            old_position = self.entries()[-1].position
            old_meaning = self.gate()
            self.assertEqual(old_meaning, (P, 'OPEN'))
            pending = self.shown(qualifying=[result['id']])
        self.assertEqual(self.codes(self.redecide(pending)), ('REF_OBJECT',))
        self.assertEqual(self.gate(), old_meaning, 'an admitted /27 core is not re-adjudicated')

        self.report(units=('plan.work',), frame=False)
        tip = self.entries()[-1]
        git(self.ledger, 'update-ref', ledger_ref('demo'), git(self.ledger, 'rev-parse', tip.commit + '~1'))
        self.assertEqual(self.admission.qualification(self.admission.chain()).state, 'ROLLBACK')
        loss = record('LEDGER_LOSS', target=None, actor=self.human(), fields=self.admission.prepare_loss())
        loss_position = self.admission.admit_lifecycle(
            loss, sshsig(self.private, self.admission.lifecycle_message(loss)), None)
        loss = self.entries()[loss_position].lifecycle
        fresh = self.shown('REJECT')
        decision = self.admitted(self.redecide(fresh))
        self.assertEqual(self.gate(), (F, 'REFUSED'))
        cores = {r['records'][0]['target']['core']: r['objects'][r['records'][0]['target']['core']].encode()
                 for r in (old_request, fresh)}
        self.assertEqual([json.loads(data)['context']['system'] for data in cores.values()],
                         ['ssds-derivation/27', 'ssds-derivation/32'])  # /32 REREVIEW, A20, A21
        shown_loss = json.loads(json.dumps(loss))
        keys = shown_loss['fields']['controls']['trust_roots']['human_keys']
        self.assertTrue(keys and all(key.pop('public_key') for key in keys))
        new_core = json.loads(cores[decision['target']['core']])
        for section in ('adverse_and_states', 'disclosures'):
            row, = [r for r in new_core[section]['rows'] if r['source_record'] == loss['id'] and 'record' in r]
            self.assertEqual(row['record'], shown_loss)

        chain = self.admission.chain()
        cold = derive(chain, self.trees)

        def readout(d):
            w = self.frame_workflow(d.s.h)
            s, o = w.s, w.required_gate(self.gate_target())
            self.assertEqual({key: s.h.objects[key] for key in cores}, cores)
            self.assertEqual(s.record(loss['id']), loss, 'the signed loss keeps its key text and fingerprints')
            self.assertEqual(s.h.boundaries, [loss_position])
            self.assertFalse(s.cont(result['id']))
            self.assertFalse(s.cont(old['id']), 'loss withholds the old decision without rewriting its history')
            base = Workflow.historical(s.h, old_position)
            historical = Workflow(Support(frame_state(s.h, old_position, self.x, base.s)))
            ho = historical.required_gate(self.gate_target())
            self.assertEqual((historical.d.gterm('s1', 'ordinary', historical._value), historical.discharge(ho)),
                             old_meaning)
            self.assertEqual(s.runs.named(old['id'], 's1'), s.runs.rid('s1'))
            self.assertEqual(s.runs.named(decision['id'], 's1'), s.runs.rid('s1'))
            self.assertIn(decision['id'], w._answers(o))
            self.assertTrue(w.d.j.stands_adverse(decision['id']), 'the REJECT is a standing veto, not an ACCEPT')
            self.assertEqual((w.d.gterm('s1', 'ordinary', w._value), w.discharge(o)), (F, 'REFUSED'))
            return (s.records, dict(s.h.objects), queries.history(w, 's1'), missing_record_source(w, self.target()),
                    s.runs.rid('s1'), [s.runs.named(r['id'], 's1') for r in (old, decision)], w.counting('s1'),
                    w.d.gterm('s1', 'ordinary', w._value), w.answer(o), w.discharge(o),
                    [(rid, w.d.current(rid)) for rid in w.d.eligible_gate_decisions('s1', 'ordinary')],
                    w.d.j.stands_adverse(decision['id']),
                    gate_exclusions(w, o.target['subject']), Renderer(w, head, lambda *_: None).inspector(),
                    w.briefing.qualified_gates())

        held = self.admission.qualification(chain)
        self.assertTrue(held.current)
        head = {'label': 'QUALIFIED', 'position': held.head, 'digest': held.head_digest, 'qualification': 'QUALIFIED'}
        expected = readout(cold)
        for position in (loss_position - 1, cold.s.n):
            with self.subTest(checkpoint=position):
                resumed = derive(chain, self.trees, checkpoint=cold.s.h.checkpoint(position))
                self.assertEqual(readout(resumed), expected)


@b.without_inherited
class F1Routes(b.Admitted):
    def test_g15_default_and_fixture_refuse_the_route_matrix_before_effects(self):
        q, u, reject = self.q(), self.shown(), self.shown('REJECT')
        issued = self.issue()
        inventory, objects = self.inventory()
        result = self.bind(record('TASK_RESULT', target={'task': issued.envelope['task_id']}, outcome='COMPLETE',
                                  fields={'slots': {'claims': {'none': 'NONE_FOUND'},
                                                    'findings': {'none': 'NONE_FOUND'},
                                                    'missing_records': inventory}}), issued)
        task_result = self.signed(issued, [result], extra={'objects': objects})
        finding = self.as_human(record('FINDING', target={'units': ['code']}, fields={'materiality': 'ROUTINE'}))
        mixed = self.sign({**q, 'records': [finding, *q['records']]})
        candidate = self.sign({**q, 'candidates': [self.baseline]})
        lifecycle = record('SCHEMA_MIGRATION', target=None, actor=self.human(), fields={'to': 2, 'rules': {}})
        smuggled = self.sign({**q, 'records': [lifecycle]})
        requests = [('Q', self.sign(q)), ('U', self.sign(u)), ('REJECT', self.sign(reject)),
                    ('TASK_RESULT', task_result), ('mixed', mixed), ('candidate', candidate),
                    ('lifecycle-in-request', smuggled)]
        with mock.patch('ssds.cli.ssds_home', return_value=self.home.root):
            default = Composition('demo', self.product).admission()
        bounded = replace(self.admission, entry_policy=engine.shadow_boundary)

        def state():
            w = self.workflow()
            return ([(e.commit, e.entry_json, dict(e.objects)) for e in self.entries()],
                    [git(repo, 'for-each-ref', '--format=%(refname) %(objectname)')
                     for repo in (self.home.ledger_repository('demo'), self.product)],
                    {u: dict(w.s.mode_spec(u)) for u, unit in w.s.view.structure.units.items() if unit.subject},
                    (default.publisher, bounded.publisher))

        before = state()
        self.assertEqual(before[-1], (None, None))
        for composition, admission in (('default', default), ('fixture-F1', bounded)):
            for cell, request in [*requests, ('lifecycle-entry', None)]:
                with self.subTest(composition=composition, cell=cell):
                    with ExitStack() as stack:
                        guards = [stack.enter_context(mock.patch.object(owner, name, side_effect=AssertionError(name)))
                                  for owner, name in ((admission, 'validate'), (admission, 'commit'),
                                                      (engine, 'salvageable'), (engine, 'append_entry'))]
                        if request is None:
                            error = EntryInvalid if composition == 'default' else BoundaryRefused
                            with self.assertRaisesRegex(error, 'not admitted through this path|F1'):
                                admission.admit_lifecycle(lifecycle, '', self.baseline)
                        else:
                            with self.assertRaisesRegex(BoundaryRefused, 'F1'):
                                admission.admit(request, self.baseline)
                        for guard in guards:
                            guard.assert_not_called()
                    self.assertEqual(state(), before)
