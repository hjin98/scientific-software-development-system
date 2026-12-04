"""A18 exact frame/integration bindings and cold/checkpoint source identity."""
import json
import hashlib
import shutil
from pathlib import Path
from unittest import TestCase

from ssds.derivation import State, Support, Workflow, missing_record_source
from ssds.derivation.frames import frame_state
from ssds.derivation.history import CheckpointInvalid, History
from ._a18_fixture import Investigation
from .test_gate_slice2b import GateFrame, without_inherited
from ._fixtures import git


@without_inherited
class Cache(Investigation, GateFrame):
    def prepare_assessed(self, **kw):
        return super().prepare_assessed(**{**kw, 'assessment': 'exact'})

    def test_a18_9_cold_warm_old_cache_refusal_and_retained_signed_fixture(self):
        q = self.request_reading()
        result = self.reading(q)
        gate = self.admitted(self.decide())
        chain = self.admission.chain()
        cold = History(chain, self.trees, ancestry=self.graph, parents=self.admission.parents)
        cache = cold.checkpoint(cold.last)
        self.assertEqual(json.loads(cache)['key']['system'], 'ssds-derivation/29')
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
        # Public signed fixtures only. Home private keys and submission credentials
        # are deliberately outside both copied repositories.
        dest = Path('/tmp/codex-a18-evidence') / result['id'][7:]
        dest.mkdir(parents=True)
        shutil.copytree(self.ledger, dest / 'ledger')
        shutil.copytree(self.product, dest / 'product')
        (dest / 'checkpoint.json').write_bytes(cache)
        repo = Path(__file__).resolve().parents[3]
        changed = git(repo, 'diff', '--name-only', '922b8a55').splitlines()
        source_hashes = {name: hashlib.sha256((repo / name).read_bytes()).hexdigest()
                         for name in changed if (repo / name).is_file()}
        (dest / 'binding.json').write_text(json.dumps({'protocol': '7.2.1', 'system': 'ssds-rules/4',
            'derivation': 'ssds-derivation/29', 'implementation': git(repo, 'rev-parse', 'HEAD'),
            'working_tree': git(repo, 'status', '--porcelain'), 'source_sha256': source_hashes,
            'request': q['id'], 'result': result['id'], 'gate': gate['id'], 'frame': self.frame_name(),
            'target': self.gate_target()['subject'], 'position': cold.last, 'entry': chain.entries[-1].digest,
            'status': 'signed scratch functional evidence only; not production qualification'}, indent=2) + '\n')
        print('A18 retained fixture:', dest)


class Integration(TestCase):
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
