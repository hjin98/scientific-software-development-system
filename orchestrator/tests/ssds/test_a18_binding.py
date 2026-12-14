"""A18 exact frame/integration bindings and cold/checkpoint source identity."""
import json
from unittest import TestCase

from ssds.derivation import State, Support, Workflow, missing_record_source
from ssds.derivation.frames import frame_state
from ssds.derivation.history import CheckpointInvalid, History
from ._a18_fixture import Investigation
from .test_gate_slice2b import GateFrame, without_inherited


@without_inherited
class Cache(Investigation, GateFrame):
    def prepare_assessed(self, **kw):
        return super().prepare_assessed(**{**kw, 'assessment': 'exact'})

    def test_a18_9_cold_warm_and_old_cache_refusal(self):
        q = self.request_reading()
        self.reading(q)
        self.admitted(self.decide())
        chain = self.admission.chain()
        cold = History(chain, self.trees, ancestry=self.graph, parents=self.admission.parents)
        cache = cold.checkpoint(cold.last)
        self.assertEqual(json.loads(cache)['key']['system'], 'ssds-derivation/36')  # /32 REREVIEW, A20, A21
        warm = History(chain, self.trees, cache, ancestry=self.graph, parents=self.admission.parents)

        def read(h):
            s = State(h)
            w = Workflow(Support(frame_state(h, h.last, self.x, s)))
            o, = w.of_kind('INVESTIGATE')
            return (o.id, w.discharge(o), w.readiness(o), missing_record_source(w, o.target))
        self.assertEqual(read(cold), read(warm))
        old = json.loads(cache)
        old['key']['system'] = 'ssds-derivation/28'
        with self.assertRaises(CheckpointInvalid):
            History(chain, self.trees, json.dumps(old).encode(), ancestry=self.graph, parents=self.admission.parents)


class Integration(TestCase):
    def test_request_only_frame_schedules_only_its_signed_reading(self):
        from ssds.derivation import AGENT_ROLES, READY
        from ssds.dispatcher.schedule import NotIssuable, brief_for, ready
        from ._gate_consumers import schema_two
        from ._recutover_fixture import fixture
        from ._unit_rollback_fixture import gated
        with fixture(schema_two(gated('D1'), 's3')) as f:
            f.exit_carrier(accept=False)
            f.cutover(f.unit_rollback_record())

            def tasks(frame):
                chain = f.admission.chain()
                held = f.admission.qualification(chain)
                return ready(chain, f.trees, held, f.graph, f.admission.parents, frame=frame)

            self.assertIsNone(f.w().cutover_workflow(f.x))
            with self.assertRaises(NotIssuable):
                tasks(f.x)
            q = Investigation.request_reading(f)
            framed = f.w().request_workflow(f.x)
            reading, = [o for o in framed.of_kind('INVESTIGATE') if o.params.get('request') == q['id']]
            ordinary = {o.id for o in framed.obligations if o.holder in AGENT_ROLES
                        and o.id != reading.id and framed.readiness(o).state == READY}
            self.assertTrue(ordinary, 'exercise a frame with unrelated ready work')
            selected = tasks(f.x)
            self.assertEqual({t.obligation_id for t in selected}, {reading.id})
            chain = f.admission.chain()
            held = f.admission.qualification(chain)
            for task in selected:
                self.assertTrue(brief_for(chain, f.trees, held, task, 'HARNESS', lambda *_: None,
                                          f.graph, f.admission.parents, frame=f.x))
            self.assertTrue(ordinary & {t.obligation_id for t in tasks(None)},
                            'ordinary work remains available at the admitted head')
            Investigation.reading(f, q)
            self.assertEqual(tasks(f.x), ())

    def test_a18_7_clean_rebase_after_issue_and_request_on_the_rebase(self):
        from ._recutover_fixture import fixture
        from ._gate_decisions import gated_recut
        from ssds.derivation import icommit_spec, transformation_of
        from ssds.dispatcher.effects import IntegrationCommitWriter
        from ssds.ledger.read import transformation_id
        from ._fixtures import record
        with fixture(gated_recut('D1')) as f:
            f.changed_cutover('item', {'pkg/a.py': 'a = 2\n'})
            original_x = f.x
            q = Investigation.request_reading(f)

            def rebase(issued):
                moved = f.foreign_on(f.head())
                f.admission.admit(f.human_request(), moved)
                s = f.state()
                spec = icommit_spec(transformation_of(s, original_x), moved, f.trees, '.ssds/manifest.toml', 'demo')
                self.assertEqual(spec.branch, 'merge')
                xp = transformation_id(moved, spec.commit)
                commit = IntegrationCommitWriter(f.product, governed_product=f.governed).write(spec, xp)
                declared = {'transformation': xp, 'base': moved, 'candidate': commit, 'adopts': [], 'rebases': original_x}
                report = record('FINDING', actor=f.human(), target={'units': ['s1']}, frame=declared,
                                fields={'materiality': 'ROUTINE'})
                self.assertIn(report['id'], f.by_human(report).admitted)
                f.x = xp

            Investigation.reading(f, q, after_issue=rebase)
            q2 = Investigation.request_reading(f)
            Investigation.reading(f, q2)
            requests = f.frame_workflow().coverage_requests.requests
            self.assertEqual({r.context for r in requests}, {f.state().enactment(original_x)})

    def test_a18_7_equal_target_in_another_or_admitted_frame_is_not_the_binding(self):
        from ._recutover_fixture import fixture
        from ._gate_decisions import gated_recut
        with fixture(gated_recut('D1')) as f:
            f.SUBJECT = 'design'
            f.gate_frame = False
            admitted_q = Investigation.request_reading(f)
            admitted_binding = f.w().coverage_requests.parsed[admitted_q['id']][0]
            f.assessed_carrier('item', {'pkg/a.py': 'a = 2\n'})
            f.gate_frame = True
            self.assertFalse(admitted_binding.applies(f.frame_workflow().s))
            q = Investigation.request_reading(f)
            original = f.frame_workflow().coverage_requests.parsed[q['id']][0]
            self.assertEqual(original.target, dict(zip(('subject', 'scope_id', 'rev'), f.w().s.subject_triple('design'))))
            self.assertFalse(original.applies(f.w().s), 'same bytes do not integrate this pending context')
            self.assertFalse(f.w().coverage_requests.reader(original.obligation, actor='agent:unbound/1',
                lineage_class='ATTESTED_FRESH', lineage=['session:unbound'])['eligible'])
            self.assertNotIn(original.obligation.id, {o.id for o in f.w().of_kind('INVESTIGATE')})
            f.assessed_carrier('again', {'pkg/a.py': 'a = 3\n'})
            w = f.frame_workflow()
            self.assertFalse(original.applies(w.s))
            self.assertNotIn(original.obligation.id, {o.id for o in w.of_kind('INVESTIGATE')})

    def test_a18_7_integration_preserves_context_then_ordinary_frame_has_its_own_request(self):
        from ._recutover_fixture import fixture
        from ._gate_decisions import gated_recut
        with fixture(gated_recut('D1')) as f:
            f.changed_cutover('item', {'pkg/a.py': 'a = 2\n'})
            f.covering_review()
            q = Investigation.request_reading(f)
            Investigation.reading(f, q)
            gate = f.admitted(f.decide())
            f.acceptance('s1', frame=f.frame(), basis=[{'mode': 'standing',
                         'target': {'record': f.frame_workflow().counting('s1')[0]}, 'class': 'EXACT'}])
            original = f.frame_workflow().coverage_requests.parsed[q['id']][0]
            f.review()
            f.publish_change()
            f.gate_frame = False
            w = f.w()
            self.assertIn(original.obligation.id, {o.id for o in w.of_kind('INVESTIGATE')})
            self.assertEqual(w.discharge(original.obligation), 'DISCHARGED')
            admitted_q = Investigation.request_reading(f)
            Investigation.reading(f, admitted_q)
            request = f.w().coverage_requests.parsed[admitted_q['id']][0]
            self.assertEqual(request.context, 'ADMITTED')
            self.assertNotEqual(request.obligation.id, original.obligation.id)
            # A new ordinary AUTHOR carrier has no cutover record. Its request
            # must resolve through the general validated request path.
            f.assessed_carrier('again', {'pkg/a.py': 'a = 3\n'})
            f.gate_frame = True
            # Passive observation, never a patched author/coverage/obligation
            # answer: the S2 authorship reader must not evaluate A18 completion.
            import sys
            h = History(f.admission.chain(), f.trees, ancestry=f.graph, parents=f.admission.parents)
            s = State(h)
            independent = Workflow(Support(frame_state(h, h.last, f.x, s)))
            seen = []
            def trace(frame, event, arg):
                if event == 'call' and frame.f_code is Workflow.coverage_answer.__code__:
                    seen.append(frame.f_code.co_name)
                return trace
            previous = sys.gettrace()
            try:
                sys.settrace(trace)
                independent.d.j._authors_for({'frame': {'transformation': f.x}, 'target': {}}, None)(
                    's1', independent.s.cur('s1'))
            finally:
                sys.settrace(previous)
            self.assertEqual(seen, [], 'S2 authored-content lookup evaluated request completion')
            self.assertIsNone(f.w().cutover_workflow(f.x))
            next_q = Investigation.request_reading(f)
            framed = f.w().request_workflow(f.x)
            self.assertIsNotNone(framed)
            self.assertNotIn(original.obligation.id, {o.id for o in framed.of_kind('INVESTIGATE')})
            Investigation.reading(f, next_q)
            # Returning to earlier known bytes after real foreign absorptions
            # starts a new native run; the earlier admitted request never retargets.
            from ._fixtures import commit
            for value in (4, 2):
                (f.product / 'pkg/a.py').write_text(f'a = {value}\n')
                moved = commit(f.product, 'foreign content event')
                f.admission.admit(f.human_request(), moved)
            f.gate_frame = False
            w = f.w()
            self.assertEqual(w._triple('s1'), request.target)
            self.assertFalse(request.applies(w.s))
            self.assertNotIn(request.obligation.id, {o.id for o in w.of_kind('INVESTIGATE')})
            fresh = Investigation.request_reading(f)
            Investigation.reading(f, fresh)
