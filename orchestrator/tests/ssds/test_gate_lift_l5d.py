"""L5d §4.7, R62/R63/R67/R68 and C26/SD-174. Each test cites its text oracle.

Real Admission, Derivation, journal, workspace, artifacts and sandbox control flow;
only the confined process is a deterministic fixture. All homes/repos are below TMPDIR.
"""
from __future__ import annotations

import json
import os
import unittest
from unittest import mock

from ssds.admission.request import request_message
from ssds.content import read_tree
from ssds.derivation import F, Policy, icommit_spec, transformation_of
from ssds.derivation.conformance import Conformance
from ssds.dispatcher.checks import CheckExecutor, CheckProvider
from ssds.dispatcher.effects import IntegrationCommitWriter
from ssds.dispatcher.realize import Budget, RunnerKey
from ssds.dispatcher.runner import RunnerProvider, Sandbox
from ssds.ledger.read import read_chain, transformation_id, with_id

from ._fixtures import commit, init_repo, record, sshsig
from . import test_gate_lift_l3c as l3c
from .test_phase_f_step9f_ii_ii import FakeProcess

MUTATION = l3c.MUTATION
PROGRAM = RunnerProvider(('/usr/bin/fixture-check', '/out/input.json'), components=(('/usr', 'fixture-usr'),))
GOOD = {'outcome': 'CLEAN', 'tool': 'fixture-mutation/1', 'units': ['numerics'],
        'report': {'counts': {'killed': 5, 'survived': 0}, 'equivalent': 1, 'timed_out': 0}}


class Fixture(l3c.PlanLedger):
    BLOCK = l3c.BLOCK

    def extra_policy(self):
        return 'bound_seconds = 0.01\n'

    def setUp(self):
        with mock.patch.object(l3c, 'RunnerKey', lambda: RunnerKey(self.home, 'demo', 'ci')):
            super().setUp()
        self.accept_plan()
        issued = self.issue_for(self.item_obligation())
        self.result, self.x = self.submission(issued)
        self.assertEqual(self.admit(self.signed(issued, [self.result])).decision, 'ACCEPT')
        self.cand = self.result['target']['candidate']
        self.scratch = init_repo(self.product.parent / 'check-scratch')
        original = self.trees

        def trees(oid):
            try:
                return original(oid)
            except Exception:
                return read_tree(self.scratch, oid)

        self.trees = self.admission.trees = trees
        self.clock, self.calls = 100.0, []

    def producer(self, output=GOOD, *, providers=True, hang=False, run=None, **kwargs):
        ex = CheckExecutor(self.home, 'demo',
                           lambda: read_chain(self.home.ledger_repository('demo'), 'demo'), self.trees,
                           {MUTATION: CheckProvider('ci', PROGRAM)} if providers else {},
                           lambda req: self.admission.admit(req, self.head()), governs=l3c.NATIVE['*'],
                           budget=Budget(2, 1), wall=lambda: self.clock,
                           writer=IntegrationCommitWriter(self.scratch, governed_product=self.product), **kwargs)

        def popen(argv, **kw):
            out = int(argv[argv.index('--bind-fd') + 1])
            fd = os.open('input.json', os.O_RDONLY, dir_fd=out)
            with os.fdopen(fd) as stream:
                self.calls.append(json.load(stream))
            if run:
                run()
            return FakeProcess(argv, outputs=json.dumps(output).encode() if output is not None else None,
                               never_ends=hang, **kw)

        ex.sandbox = Sandbox(ex.workspaces, (ex.home.root, self.product), popen=popen,
                             clock=iter([0.0, 0.1]).__next__ if hang else lambda: 0.0)
        return ex

    def job(self, ex):
        jobs = ex.runs(self.derive())
        self.assertTrue(jobs, 'the pending result requires runner work')
        return next(j for j in jobs if j.obligation == 'o1')

    def observed(self, ex):
        decision = ex.run(self.derive(), self.job(ex))
        self.assertEqual((decision.decision, decision.refused), ('ACCEPT', ()), decision)
        return self.derive().s.record(decision.admitted[0])

    def hit(self):
        return next(h for h in self.w().conformance(self.result['id']).hits
                    if h.template == MUTATION and h.obligation == 'o1')

    def move(self, files):
        for path, text in files.items():
            (self.product / path).parent.mkdir(parents=True, exist_ok=True)
            (self.product / path).write_text(text)
        observed = commit(self.product, 'fixture head move')
        rec = with_id({**l3c.finding(), 'actor': self.human()})
        req = self.request([rec], base_position=len(self.entries()) - 1)
        req['binding'] = {'human': {'actor': self.human(), 'signature': sshsig(self.private, request_message(req))}}
        self.admission.admit(req, observed)
        self.assertEqual(self.head(), observed)
        return observed

    def check(self, *, candidate=None, frame=None, params=None, outcome='CLEAN', template=MUTATION, basis=()):
        return record('CHECK_EXECUTION', target={'candidate': candidate or self.cand, 'obligation': 'o1'},
                      frame=frame or {'transformation': self.x}, outcome=outcome, basis=list(basis),
                      actor=f'machinery:runner@{self.runner.key_id}', actor_class='MACHINERY',
                      fields={'template': template, 'params': {'threshold': 1} if params is None else params, 'tool': 'fixture'})

    def merge_frame(self):
        s = self.derive().s
        spec = icommit_spec(transformation_of(s, self.x), self.head(), self.trees, s.h.manifest_path, 'demo')
        frame = {'transformation': transformation_id(self.head(), spec.commit), 'base': self.head(),
                 'candidate': spec.commit, 'adopts': [], 'rebases': self.x}
        IntegrationCommitWriter(self.scratch, governed_product=self.product).write(spec, frame['transformation'])
        return spec.commit, frame


class Producer(Fixture):
    def test_runner_record_admitted_report_seed_inputs_and_basis(self):
        """R62/R63/L5d: RUNNER, report ref, fixed seed, input tree/base/params and reads + Δ(X) at frame revisions."""
        ex = self.producer()
        job = self.job(ex)
        rec = self.observed(ex)
        self.assertEqual(self.hit().cls, 'CLEAN')
        self.assertEqual((self.calls[0]['tree'], self.calls[0]['base'], self.calls[0]['params']),
                         (self.cand, self.result['target']['base'], {'threshold': 1}))
        self.assertEqual(self.calls[0]['seed'], job.seed)
        self.assertIn('records.md', self.calls[0]['base_files'])
        self.assertEqual(self.calls[0]['candidate'], self.cand)
        self.assertEqual({e['target']['unit'] for e in rec['basis']}, {'records', 'numerics'})
        frame = self.w().conformance(self.result['id']).frame
        self.assertTrue(all(e['target']['rev'] == frame.view.rev(e['target']['unit']) for e in rec['basis']))
        ref, = rec['refs']
        raw = ex.home.read_private(ex.home.artifact_parts('demo', ref['digest']))
        self.assertEqual(json.loads(raw), {'seed': job.seed, 'report': GOOD['report']})
        self.assertEqual(next(e for e in ex.journal.entries() if e['kind'] == 'ATTEMPT')['bound_seconds'], 0.01)
        self.assertNotIn(job.id, {r.id for r in ex.runs(self.derive())})

    def test_unrelated_move_current_and_outside_delta_read_move_stale(self):
        """R63/L5d: numerics outside Δ(X); unrelated design move preserves currency, numerics move stales it."""
        ex = self.producer()
        rec = self.observed(ex)
        self.move({'design.md': '# Design\nUnrelated.\n'})
        self.assertEqual(self.hit().cls, 'CLEAN')
        self.assertGreater(self.w().conformance(self.result['id'])._current(rec['id']), F)
        self.move({'numerics.md': '# Numerics\nChanged.\n'})
        self.assertTrue(self.hit().waits)
        self.assertEqual(self.w().conformance(self.result['id'])._current(rec['id']), F)
        self.assertIsNone(self.job(ex).held)

    def test_head_moves_while_provider_runs_use_record_currency(self):
        """R63/R67: C may finish after a head move; a changed read stales it, an unrelated move preserves it."""
        ex = self.producer(run=lambda: self.move({'design.md': '# During first run\n'}))
        self.observed(ex)
        self.assertEqual(self.hit().cls, 'CLEAN')
        self.move({'numerics.md': '# Invalidate first run\n'})
        ex = self.producer(run=lambda: self.move({'numerics.md': '# During second run\n'}))
        self.observed(ex)
        self.assertTrue(self.hit().waits)

    def test_a_provider_that_cannot_bound_its_reads_records_nothing(self):
        """R75 (gate-lift plan §4.7, R63 revised; catalogue §4.1 and R21 confine the execution basis to a
        realization, and content entries on every unit are not the whole tracked tree, WholeTreeRepresentation):
        no observation is recorded, so the check keeps waiting; the provider must report what it read (C26)."""
        ex = self.producer(dict(GOOD, units=None))
        try:
            decision = ex.run(self.derive(), self.job(ex))
        except ValueError as refused:
            decision = None
            self.assertIn("UNBOUNDED", str(refused))
        self.assertTrue(decision is None or not decision.admitted)
        self.assertEqual(self.derive().s.of_kind("CHECK_EXECUTION"), [])
        self.assertTrue(self.hit().waits)

    def test_absent_provider_names_wait_and_does_not_attempt(self):
        """C26/SD-174 and R68: no concrete tool; absence waits naming its template."""
        ex = self.producer(providers=False)
        self.assertEqual(self.job(ex).held, f'no check provider is configured for {MUTATION}')
        self.assertEqual(ex.journal.entries(), [])

    def test_hang_timeout_backoff_exhaustion_no_record(self):
        """R63/R68: Sandbox._wait reaches bound; no record; Executor budget/backoff; HUMAN_ATTENTION."""
        ex = self.producer(hang=True)
        with mock.patch('ssds.dispatcher.runner._kill') as killed:
            self.assertIsNone(ex.run(self.derive(), self.job(ex)))
            killed.assert_called_once()
        self.assertIn('backoff', self.job(ex).held)
        self.clock += 2
        ex = self.producer(hang=True)
        with mock.patch('ssds.dispatcher.runner._kill'):
            self.assertIsNone(ex.run(self.derive(), self.job(ex)))
        self.assertEqual(self.job(ex).state, 'HUMAN_ATTENTION')
        self.assertIn('retry budget is spent (2 attempts)', self.job(ex).held)
        self.assertEqual(self.derive().s.of_kind('CHECK_EXECUTION'), [])
        self.assertEqual([e['incomplete'] for e in ex.journal.entries() if e['kind'] == 'EXEC_ENDED'],
                         ['TIME_BOUND', 'TIME_BOUND'])

    def test_incomplete_and_malformed_no_record(self):
        """R63: incomplete and malformed outputs are failed attempts, never observations."""
        for output in (None, {}, dict(GOOD, units=['not-a-unit'])):
            ex = self.producer(output)
            ex.budget = Budget(10, 0)
            self.assertIsNone(ex.run(self.derive(), self.job(ex)))
            self.assertEqual(self.derive().s.of_kind('CHECK_EXECUTION'), [])

    def test_lost_process_recovery_retries_without_record(self):
        """R63/R68: crash is journalled, releases the hold and retries within the original budget, no record."""
        ex = self.producer()
        job = self.job(ex)
        ws = ex.workspaces.materialize('demo', self.trees(job.tree))
        ex.journal.attempt(job.id, self.clock, bound_seconds=0.01)
        ex.journal.check_intent('a' * 32, job.id, job.id, job.tree, job.frame)
        ex.journal.exec_started('a' * 32, ws.run_id)
        self.assertIn('outstanding', self.job(ex).held)
        self.assertEqual(ex.recover(), [])
        self.assertEqual(self.derive().s.of_kind('CHECK_EXECUTION'), [])
        self.assertIn('backoff', self.job(ex).held)
        self.clock += 2
        self.observed(ex)

    def test_lost_submission_recovers_same_request(self):
        """R63's Executor discipline: REQUEST precedes end, lost signed submission retries by identity."""
        ex = self.producer()
        original, sent = ex.submit, []

        def lost(req):
            sent.append(req)
            original(req)
            raise RuntimeError('lost reply')

        ex.submit = lost
        with self.assertRaisesRegex(RuntimeError, 'lost reply'):
            ex.run(self.derive(), self.job(ex))
        ex.submit = original
        self.assertEqual(len(ex.recover()), 1)
        self.assertEqual(ex.journal.undecided(), [])
        self.assertEqual(len(self.derive().s.of_kind('CHECK_EXECUTION')), 1)
        self.assertEqual(sent[0], next(e['request'] for e in ex.journal.entries() if e['kind'] == 'REQUEST'))

    def test_merge_first_x_prime_and_d15_mutant(self):
        """R67/L5d/D15: producer's first X' admitted; replacing frame currency with admitted currency loses it."""
        self.move({'design.md': '# Design\nUnrelated.\n'})
        ex = self.producer()
        job = self.job(ex)
        self.assertEqual(job.frame['rebases'], self.x)
        self.assertIsNone(transformation_of(self.derive().s, job.frame['transformation']))
        rec = self.observed(ex)
        self.assertEqual(rec['frame'], job.frame)
        self.assertNotEqual(job.tree, self.cand)
        self.assertEqual(self.calls[0]['candidate'], self.cand)
        self.assertEqual(self.calls[0]['base'], self.result['target']['base'])
        self.assertEqual(read_tree(self.scratch, job.tree)['records.md'].data, self.trees(self.cand)['records.md'].data)
        self.assertEqual(read_tree(self.scratch, job.tree)['design.md'].data, b'# Design\nUnrelated.\n')
        self.assertEqual(self.derive().current(rec['id']), F)
        self.assertEqual(self.hit().cls, 'CLEAN')
        with mock.patch.object(Conformance, '_current', lambda c, rid: c.d.current(rid)):
            with self.assertRaises(AssertionError):
                self.assertEqual(self.hit().cls, 'CLEAN', 'D15 must preserve frame currency')


class Destinations(Fixture):
    def test_c_and_old_merge_after_later_move(self):
        """R67: C remains eligible; a C'_k run may finish after another unrelated head move."""
        self.move({'design.md': '# At k\n'})
        candidate, frame = self.merge_frame()
        self.move({'numerics.md': '# After k\n'})
        for target, declared in ((self.cand, {'transformation': self.x}), (candidate, frame)):
            rec = self.check(candidate=target, frame=declared)
            self.assertIn(rec['id'], self.by_runner(rec).admitted)
        self.assertEqual(self.hit().cls, 'CLEAN')

    def test_wrong_destinations_and_parameter_mismatch(self):
        """R67 negatives: wrong head, old head, other enactment, merge/plain-X and parameter mismatch."""
        before = self.head()
        moved = self.move({'design.md': '# Moved\n'})
        merged, _ = self.merge_frame()
        issued = self.issue_for(self.item_obligation())
        other, y = self.submission(issued, {'records.md': '# Other\n'})
        self.assertEqual(self.admit(self.signed(issued, [other])).decision, 'ACCEPT')
        for rec in (self.check(candidate=moved), self.check(candidate=before), self.check(candidate=merged),
                    self.check(frame={'transformation': y}), self.check(params={'threshold': 2})):
            self.assertIn('REF_TARGET', dict(self.by_runner(rec).refused).get(rec['id'], ()))

    def test_stale_context_and_later_clean_cannot_hide_failure(self):
        """R67: stale context is inapplicable; a current VIOLATION persists beside a later CLEAN."""
        rev = self.derive().s.view.rev('numerics')
        self.move({'numerics.md': '# Changed context\n'})
        stale = self.check(basis=[{'mode': 'content', 'target': {'unit': 'numerics', 'rev': rev},
                                   'class': 'CONSUMER:CHECK_EXECUTION'}])
        self.assertIn(stale['id'], self.by_runner(stale).admitted)  # never-lost observation; currency refuses reliance
        self.assertEqual(self.w().conformance(self.result['id'])._current(stale['id']), F)
        self.assertTrue(self.hit().waits)
        failed, clean = self.check(outcome='VIOLATION'), self.check()
        for rec in (failed, clean):
            self.assertIn(rec['id'], self.by_runner(rec).admitted)
        self.assertEqual((self.hit().cls, self.hit().waits), ('INCOMPLETE', False))
        self.assertEqual(set(self.hit().observations), {failed['id'], clean['id']})


class Empty(Fixture):
    def submission(self, issued, files=None, slots=None):
        rec, _ = super().submission(issued, files, slots)
        head = self.head()
        x = transformation_id(head, head)
        rec['target'] |= {'base': head, 'candidate': head, 'transformation': x}
        rec['frame'] = {'transformation': x}
        return with_id(rec), x

    def test_empty_moved_head_and_after_later_move(self):
        """R67/L5d: empty integration executes on B_k; B_k remains eligible after a later move."""
        target = self.move({'design.md': '# At k\n'})
        ex = self.producer(run=lambda: self.move({'design.md': '# After k\n'}))
        self.assertEqual((self.job(ex).tree, self.job(ex).frame), (target, {'transformation': self.x}))
        rec = self.observed(ex)
        self.assertEqual(rec['target']['candidate'], target)
        self.assertNotEqual(self.head(), target)
        self.assertEqual(self.hit().cls, 'CLEAN')

    def test_a_head_before_empty_submission_is_not_a_destination(self):
        """R67: the admitted interval begins at the submitting result; an arbitrary earlier B is refused."""
        old = self.head()
        self.move({'design.md': '# Before the next submission\n'})
        issued = self.issue_for(self.item_obligation())
        result, y = self.submission(issued)
        self.assertEqual(self.admit(self.signed(issued, [result])).decision, 'ACCEPT')
        rec = self.check(candidate=old, frame={'transformation': y})
        self.assertIn('REF_TARGET', dict(self.by_runner(rec).refused).get(rec['id'], ()))


class LocalTemplate(Fixture):
    BLOCK = l3c.BLOCK.replace(MUTATION, 'FAITHFULNESS.outcome_consistent').replace(', params = { threshold = 1 }', '')

    def test_faithfulness_execution_refused_by_r22(self):
        """R62/R22: a legal faithfulness contract check is local and cannot be a CHECK_EXECUTION."""
        self.assertEqual(self.derive().s.plans.item_lint('plan.work.item'), ())
        rec = self.check(template='FAITHFULNESS.outcome_consistent', params={})
        self.assertEqual(dict(self.by_runner(rec).refused).get(rec['id']), ('REF_TARGET',))
        self.assertEqual(self.producer().runs(self.derive()), [])


class NoBound(Fixture):
    def extra_policy(self):
        return ''

    def test_missing_bound_holds_execution(self):
        """R68: a class with no declared finite wall bound cannot start a check, even with a provider."""
        ex = self.producer()
        self.assertIn('declares no finite bound_seconds', self.job(ex).held)
        with self.assertRaises(ValueError):
            ex.run(self.derive(), self.job(ex))
        self.assertEqual(self.calls, [])
        self.assertEqual(ex.journal.entries(), [])


class WholeTreeRepresentation(unittest.TestCase):
    def test_all_unit_content_is_not_whole_tracked_tree(self):
        """R63/R21 conflict witness: unused anchor bytes change tracked identity but no unit content revision."""
        from ssds.content import Entry, Tree, TreeView, recorded_identity
        from .test_gate_lift_l5a_conformance import block_with
        from .test_conformance import accepted_plan, conformance, submit

        sc = accepted_plan(block_with(MUTATION))
        _, _, result = submit(sc, {'src/solver.py': 'def step():\n    return 2\n'}, outcome='PARTIAL')
        before = conformance(sc, result)[1].frame.view
        files = dict(before.tree.items())
        files['numerics.md'] = Entry('100644', b'<!-- ssds:begin unused -->\n' + files['numerics.md'].data
                                    + b'<!-- ssds:end unused -->\n')
        after = TreeView(Tree(files), before.structure)
        self.assertTrue(all(before.rev(u) == after.rev(u) for u in before.structure.units))
        self.assertNotEqual(recorded_identity(before.tree, {'tracked': '*'}, ()),
                            recorded_identity(after.tree, {'tracked': '*'}, ()))


class FractionalParameters(Fixture):
    BLOCK = l3c.BLOCK.replace('threshold = 1', 'threshold = 0.9')

    def test_a_fractional_threshold_is_carried_as_its_decimal_string(self):
        """R76 (catalogue §14.5's fractional threshold; §3.2's records without floats): the record carries "0.9",
        and R22 and conformance match it to the contract's 0.9."""
        ex = self.producer()
        self.assertIsNone(self.job(ex).held)
        decision = ex.run(self.derive(), self.job(ex))
        rec = self.derive().s.record(decision.admitted[0])
        self.assertEqual(rec["fields"]["params"], {"threshold": "0.9"})
        self.assertFalse(self.hit().waits, "the observation answers the contract's check")


class BoundPolicy(unittest.TestCase):
    def test_importing_the_producer_preserves_the_public_issue_function(self):
        """L5d fitness / existing §12.2 dispatcher consumer: checks/realize imports cannot replace issue with a module."""
        from ssds.dispatcher import issue

        self.assertTrue(callable(issue))

    def test_explicit_finite_positive_bound(self):
        """R68: runner declares finite positive wall bound; absent policy cannot authorize a check run."""
        policy = 'schema = 1\n[runners.ci]\nkind = "DISPATCHER"\nkeys = ["key"]\nattributes = []\nobserves_outside_reads = true\n'
        self.assertIsNone(Policy.parse(policy.encode()).runners['ci'].bound_seconds)
        self.assertEqual(Policy.parse((policy + 'bound_seconds = 2.5\n').encode()).runners['ci'].bound_seconds, 2.5)
        for bad in ('0', '-1', 'inf', 'nan', 'true', '"10"'):
            with self.subTest(value=bad), self.assertRaises(ValueError):
                Policy.parse((policy + f'bound_seconds = {bad}\n').encode())
