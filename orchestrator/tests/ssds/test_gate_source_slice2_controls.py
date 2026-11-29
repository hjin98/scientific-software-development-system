"""7b0 slice 2a prerequisite controls; detailing §7 N1/N2, SD-258/259.

Real signed scratch Admission; passive tracing observes the final salvage path.
Neither gate ACCEPT nor a production entry policy is enabled.
"""
import sys
from dataclasses import replace

from ssds.admission import engine
from ssds.admission.request import request_message
from ssds.content import decl_to_json
from ssds.derivation import Workflow, derive
from ssds.interface.render import Renderer
from ssds.ledger.read import human_key_id

from ._fixtures import commit, record, sshsig
from .test_gate_producer_slice1 import GateFixture
from .test_phase_f_step4c import _decl_value


class FinalSalvage(GateFixture):
    def test_n1_sole_guard_after_rejected_records_only_adoption(self):
        # Quarantine an actual foreign scope delta, without changing guide's triple/gate.
        path = self.product / '.ssds/manifest.toml'
        path.write_text(path.read_text().replace(
            'scope = [{ prefix = "src/" }]',
            'scope = [{ prefix = "src/" }, { prefix = "lib/" }]'))
        (self.product / 'lib').mkdir()
        (self.product / 'lib/tool.py').write_text('x = 1\n')
        moved = commit(self.product, 'foreign code scope')
        self.admission = replace(self.admission, product=self.product)
        self.admission.admit(self.human_request([]), moved)
        self.baseline = moved
        s = derive(self.admission.chain(), self.trees).s
        key = ('code', 'scope')
        absorption, value = s.current_delta(key)
        delta = {'absorption': absorption, 'key': list(key),
                 'value': _decl_value(decl_to_json({key: value}), key)}
        for case in ('nonholder', 'undeclared', 'holder'):
            with self.subTest(case=case):
                actor = human_key_id(self.public_b) if case == 'nonholder' else self.human()
                private = self.private_b if case == 'nonholder' else self.private
                gate, objects = self.valid(actor=actor, gate='absent' if case == 'undeclared' else 'ordinary')
                report = record('FINDING', target={'units': ['code' if case == 'holder' else 'guide']}, actor=actor,
                                fields={'materiality': 'ROUTINE'})
                # No ABSORB: REF_ADOPTION rejects this real adoption frame.
                req = self.request([gate, report], base_position=len(self.entries()) - 1,
                                   adopted_deltas=[delta], objects=objects)
                req['binding'] = {'human': {'actor': actor, 'signature': sshsig(private, request_message(req))}}
                seen = {'head_salvage': 0, 'final': 0}

                def trace(frame, event, arg):
                    if frame.f_code is engine.Admission.authorized.__code__ and event == 'call':
                        local = frame.f_locals
                        if local.get('change') is None and not local.get('checks'):
                            seen['head_salvage'] += 1
                    if frame.f_code is engine.Admission.validate.__code__ and event == 'return':
                        seen['change'] = frame.f_locals.get('change') is not None
                        seen['one'] = frame.f_locals.get('one')
                        seen['salvage'] = arg[5]
                    if frame.f_code is engine.gate_reject_salvage_codes.__code__ and event == 'call':
                        if frame.f_back.f_code.co_name != 'authorized':
                            seen['final'] += 1
                    return trace

                previous = sys.gettrace()
                try:
                    sys.settrace(trace)
                    got = self.admission.admit(req, moved)
                finally:
                    sys.settrace(previous)
                self.assertTrue(seen['change'], seen)
                self.assertIsNone(seen['one'])
                self.assertGreater(seen['head_salvage'], 0)
                self.assertIn(gate['id'], {r['id'] for r in seen['salvage'][0]},
                              'ordinary/fixed-point checks cannot be the sole discriminator')
                self.assertEqual(got.decision, 'REJECT')
                self.assertIn('REF_ADOPTION', got.reasons)
                self.assertIn(report['id'], got.admitted)
                if case == 'holder':
                    self.assertIn(gate['id'], got.admitted)
                    w = self.workflow()
                    self.assertEqual(w.discharge(w.of_kind('GATE')[0]), 'REFUSED')
                else:
                    self.assertNotIn(gate['id'], got.admitted)
                    self.assertNotIn(gate['id'], self.replayed())
                self.assertGreater(seen['final'], 0)


class Readiness1(GateFixture):
    SYSTEM = 'ssds-rules/1'

    def holder_policy(self):
        return ''

    def test_n2_frozen_readiness_and_brief_have_no_holder_wait(self):
        w = self.workflow()
        (gate,) = w.of_kind('GATE')
        self.assertNotIn('no human gate holder', ' '.join(w.readiness(gate).waiting_on))
        text = Renderer(w, {'label': 'QUALIFIED'}, lambda *_: None).brief(gate).to_json()['text']
        self.assertNotIn('no human gate holder', text)


class Readiness2(Readiness1):
    SYSTEM = 'ssds-rules/2'


class Readiness3(Readiness1):
    SYSTEM = 'ssds-rules/3'


class Readiness4(GateFixture):
    def holder_policy(self):
        return ''

    def test_n2_activated_missing_holder_wait(self):
        w = self.workflow()
        (gate,) = w.of_kind('GATE')
        self.assertEqual(w.readiness(gate).state, 'WAITING')
        self.assertIn('no human gate holder', ' '.join(w.readiness(gate).waiting_on))
        text = Renderer(w, {'label': 'QUALIFIED'}, lambda *_: None).brief(gate).to_json()['text']
        self.assertIn('no human gate holder', text)


class EmptyReadiness4(Readiness4):
    def holder_policy(self):
        return 'gate_holders = []\n'
