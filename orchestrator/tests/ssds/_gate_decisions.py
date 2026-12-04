"""Signed schema-2 /4 histories that reach gate decisions (7b0 slice 2b).

A decision is prepared by the production composition, shown, signed by the holder and submitted to Admission. Fixtures
supply keys, trees and bounded external records only; no gate, coverage, support or workflow fact is seeded.
"""
import json
from dataclasses import replace
from unittest import mock

from ssds.admission.request import request_message
from ssds.cli import Composition
from ssds.derivation import gate_exclusions
from ssds.ledger.read import with_id
from . import _fixtures
from ._fixtures import record, sshsig
from .test_gate_source_schema2 import SchemaFixture


class Decisions:
    """For a fixture on schema-2 /4 whose gated subject is ``SUBJECT``, in ``x``'s frame when ``gate_frame`` is set."""

    SUBJECT = 's1'
    gate_frame = True

    def gate_workflow(self):
        return self.frame_workflow() if self.gate_frame else self.w()

    def gate_target(self, **subject):
        s = self.gate_workflow().s
        return {'gate': 'ordinary', 'subject': {**dict(zip(('subject', 'scope_id', 'rev'), s.subject_triple(self.SUBJECT))),
                                                **subject}}

    def gate(self):
        """(§5.5 gate term, §10.4 discharge) of the gate on the current triple."""
        w = self.gate_workflow()
        return w.d.gterm(self.SUBJECT, 'ordinary', w._value), w.discharge(w.required_gate(self.gate_target()))

    def exclusions(self):
        return gate_exclusions(self.gate_workflow(), self.gate_target()['subject'])

    def unsigned(self, outcome='ACCEPT', *, qualifying=None, adequacy=None, supersedes=(), actor=None, target=None):
        fields = {'adequacy': adequacy or ('ADEQUATE' if outcome == 'ACCEPT' else 'INADEQUATE'),
                  'qualification': 'UNQUALIFIED' if qualifying is None else 'QUALIFIED'}
        if qualifying is not None:
            fields['qualifying'] = list(qualifying)
        return record('GATE_DECISION', target={**(target or self.gate_target()), 'core': 'sha256:' + '0' * 64},
                      outcome=outcome, actor=actor or self.human(), fields=fields, supersedes=supersedes,
                      frame=self.frame_name())

    def frame_name(self):
        return {'transformation': self.x} if self.gate_frame else 'ADMITTED'

    def shown(self, *args, **kw):
        """The request the production composition prepares, unsigned, with its retained core."""
        rec = self.unsigned(*args, **kw)
        given = {k: v for k, v in rec.items() if k not in ('id', 'actor', 'actor_class', 'binding')}
        with mock.patch('ssds.cli.ssds_home', return_value=self.home.root):
            self.workspace, self.summary = Composition('demo', self.product).prepare('decide', [given], [], rec['actor'])
        return json.loads((self.workspace / 'request.json').read_text())

    def sign(self, request, private=None, actor=None):
        request = {**request, 'binding': None}
        actor = actor or request['records'][0]['actor']
        return {**request, 'binding': {'human': {'actor': actor, 'signature': sshsig(private or self.private,
                                                                                    request_message(request))}}}

    def redecide(self, request, private=None, *, objects=(), **changes):
        """A shown request with its decision changed by hand, signed and submitted: (record, Admission's answer)."""
        rec = with_id({**request['records'][0], **changes})
        request = {**request, 'records': [rec], 'objects': {**request['objects'], **dict(objects)}}
        return rec, self.admit(self.sign(request, private))

    def decide(self, *args, private=None, **kw):
        return self.redecide(self.shown(*args, **kw), private)

    def codes(self, answer):
        rec, got = answer
        self.assertNotIn(rec['id'], got.admitted)
        return dict(got.refused)[rec['id']]

    def admitted(self, answer):
        rec, got = answer
        self.assertEqual((got.decision, got.admitted, got.refused), ('ACCEPT', (rec['id'],), ()), got)
        return rec


class SchemaTwo(Decisions):
    """Adapts a schema-1 composition fixture's records and results to activated schema 2 (detailing §3.1, §8)."""

    def activate(self):
        kinds = self.admission.lifecycle_kinds
        self.admission = replace(self.admission, entry_policy=None)  # this scratch composition's record list only
        SchemaFixture.migrate(self)
        self.admission = replace(self.admission, lifecycle_kinds=kinds)
        patch = mock.patch.object(_fixtures, 'RECORD_SCHEMA', 2)
        patch.start()
        self.addCleanup(patch.stop)

    inventory = SchemaFixture.inventory

    @property
    def retained_fixture(self):
        return {**self.inventory()[1], **getattr(self, 'extra_objects', {})}

    def request(self, records, **overrides):
        request = super().request(records, **overrides)
        if _fixtures.RECORD_SCHEMA == 2:
            request['objects'] = {**self.retained_fixture, **request.get('objects', {})}
        return request

    def bind(self, rec, issued, keep_id=False, keep_actor=False):
        if _fixtures.RECORD_SCHEMA == 2 and rec['kind'] == 'TASK_RESULT':
            value, objects = self.inventory()
            value['coverage']['examined'] = list(getattr(self, 'examined', ()))

            def retained(item):
                if isinstance(item, dict):
                    return dict(value['coverage']['basis']) if item.get('store') == 'HOME' \
                        else {k: retained(v) for k, v in item.items()}
                return [retained(v) for v in item] if isinstance(item, list) else item
            slots = {**retained(rec['fields']['slots']), 'missing_records': value}
            rec = with_id({**rec, 'refs': [value['coverage']['basis']], 'fields': {**rec['fields'], 'slots': slots}})
        return super().bind(rec, issued, keep_id, keep_actor)


def gated_recut(domain):
    """The signed 7b-iv D1/D2 composition under a policy that gates the domain, on schema 2 from its first task."""
    from ._recutover_fixture import NativeRecut
    from ._scenario import attested, on_record

    class GatedRecut(SchemaTwo, NativeRecut):
        DOMAIN = domain
        GATED = True
        GATES = ('ordinary',)

        def extra_policy(self):
            return super().extra_policy().replace('gates = []', 'gates = ["ordinary"]')

        def setUp(self):
            super().setUp()
            self.activate()

        def dispatch(self, kind='REVIEW_REVISION'):
            """The Dispatcher's task, in the carrier's frame or, once that is integrated or fenced, at the head."""
            if self.gate_frame:
                return super().dispatch(kind)
            with mock.patch.object(self, 'x', None), mock.patch.object(self, 'frame_workflow', self.w):
                return super().dispatch(kind)

        def revising_result(self, issued):
            from .test_gate_lift_l3c import REF
            rev = self.gate_target()['subject']['rev']
            return self.bind(record('TASK_RESULT', target={'task': issued.envelope['task_id']}, outcome='COMPLETE',
                                    frame=self.frame_name(), fields={'slots': {
                                        'claims': [{'claim': REF}], 'findings': {'none': 'NONE_FOUND'},
                                        'revision_assessments': [{'subject': 's1', 'rev': rev, 'assessment': REF}]}}),
                             issued)

        def changed_cutover(self, item, files):
            """A cutover whose carrier writes new subject bytes and assesses no revision."""
            from .test_gate_lift_l8i_integration import AUTHOR_SLOTS
            self.prepare_candidate(item, files, {**AUTHOR_SLOTS, 'revision_assessments': {'none': 'NONE_MADE'}})
            self.cutover(self.cutover_record())
            frame = self.frame()
            same = record('EQUIVALENCE', target={'unit': 's1', 'from': frame.head_view.rev('s1'),
                                                 'to': frame.view.rev('s1'), 'class': 'MIGRATION'}, actor=self.human(),
                          outcome='EQUIVALENT', frame={'transformation': self.x})
            self.assertIn(same['id'], self.by_human(*attested(same)).admitted)

        def covering_review(self):
            """The run's revising review examines every source of the triple and passes it."""
            from ssds.derivation import missing_record_source
            _, issued, _ = self.dispatch()
            target = self.gate_target()['subject']
            own = {'obligation': issued.envelope['obligation_id']}
            found = [r['source'] for r in missing_record_source(self.gate_workflow(), target)['sources']]
            self.examined = found + [own] * (own not in found)
            result = self.revising_result(issued)
            del self.examined
            review = self.bind(record('REVIEW', target=target, outcome='PASS', frame=result['frame'],
                                      basis=[{'mode': 'content', 'target': {'unit': 's1', 'rev': target['rev']},
                                              'class': 'EXACT'}]), issued)
            got = self.admit(self.signed(issued, [result, review]))
            self.assertEqual(set(got.admitted), {result['id'], review['id']}, got)
            return result

        def gate_then_accept(self):
            """Covering review, gate, acceptance: the order SC-7B0S2-W1 leaves open (detailing §12.4)."""
            revising = self.covering_review()
            self.assertEqual(self.exclusions(), {})
            decision = self.admitted(self.decide())
            accepted = self.acceptance('s1', frame=self.frame() if self.gate_frame else None,
                                       basis=[on_record(revising['id'], mode='standing')])
            return revising, decision, accepted
    return GatedRecut
