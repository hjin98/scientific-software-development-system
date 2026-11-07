"""Gate-lift §4.7: R62/R67 conformance and R72/R73 item lint.

Each test states its text oracle. Scenario entries are fixtures, never an accepted
integration or a claim about R22 (Admission remains L5d).
"""
from __future__ import annotations

import unittest

from ssds.content import Check
from ssds.derivation.conformance import CLEAN, DISCREPANCY, INCOMPLETE, WHOLE
from ssds.derivation.frames import transformation_of
from ssds.derivation.icommit import icommit_spec
from ssds.derivation.workflow import Workflow
from ssds.ledger.read import transformation_id, with_id

from ._fixtures import RUNNER_KEY, record, tree
from ._scenario import OWNER, Scenario, attested, content, designated, judgment, store
from .test_conformance import SECONDARY, SLOTS, accepted_plan, conformance, submit
from .test_lint import DESIGNATED, FILES, MANIFEST, item_block, plan_text

BASIS = 'OBLIGATION.evidence_basis_fields'
MUTATION = 'OBLIGATION.mutation_strength'
FIXED = 'fixed = { backend = "cpu", precision = "double" }\n'


def block_with(check: str, **kwargs) -> str:
    return item_block(secondary=SECONDARY[:-2] + f', {{ check = "{check}" }} ]', **kwargs)


def run(sc, candidate, *, frame='ADMITTED', attributes=None, basis=(), outcome='COMPLETE', spec='tests.conv',
        key=RUNNER_KEY):
    execution = designated({'tree': candidate, 'attributes': attributes or [], 'start': sc.position - 1,
                            'end': sc.position - 1})
    execution['runner']['key'] = key
    execution['class_attributes'] = list(sc.derive().s.policy.runners['ci'].attributes)
    fields = {'execution': execution}
    if outcome == 'COMPLETE':
        fields['evaluated'] = store(sc, {'x': 2, 'x_verdict': 'PASS'})
    else:
        execution['incomplete'] = 'CRASHED'
    revision = sc.view(candidate).rev(spec)
    real = with_id(record('REALIZATION', target={'spec': {'unit': spec, 'rev': revision}, 'claim': []},
                          outcome=outcome, actor=f'machinery:runner-ci@{key}', actor_class='MACHINERY',
                          frame=frame, basis=basis, fields=fields))
    sc.admit(real)
    assessment = judgment('EVIDENCE_ASSESSMENT', {'realization': real['id'], 'obligation': 'o1'}, 'PASS',
                          actor=OWNER, frame=frame, basis=basis,
                          fields={'mode': 'ORDINARY', 'reading': {'unit': spec, 'rev': revision}})
    sc.admit(assessment)
    return real, assessment


def check(sc, candidate, *, frame='ADMITTED', params=None, outcome='CLEAN', basis=(), obligation='o1'):
    rec = with_id(record('CHECK_EXECUTION', target={'candidate': candidate, 'obligation': obligation},
                         outcome=outcome, actor='machinery:runner-ci', actor_class='MACHINERY', frame=frame,
                         basis=basis, fields={'template': MUTATION, 'params': params or {}, 'tool': 'fixture'}))
    sc.admit(rec)
    return rec


def template_hits(sc, result, template=BASIS):
    return [h for h in conformance(sc, result)[1].hits if h.template == template]


class DerivationChecks(unittest.TestCase):
    def setup_run(self):
        sc = accepted_plan(block_with(BASIS), policy=DESIGNATED.replace(
            'attributes = []', 'attributes = ["backend", "precision"]'))
        sc.absorb({'specs/conv.ssds-spec.toml': sc.files['specs/conv.ssds-spec.toml'] + FIXED})
        x, candidate, result = submit(sc, {'src/solver.py': 'def step():\n    return 2\n'}, outcome='PARTIAL')
        return sc, x, candidate, result

    def test_equal_unequal_and_missing_fixed_attributes(self):
        """R62 / F89 (b): equality CLEAN; unequal or missing fixed attributes fail and name the attributes."""
        for attrs, expected, names in (([['backend', 'cpu'], ['precision', 'double']], CLEAN, ()),
                                       ([['backend', 'gpu'], ['precision', 'double']], INCOMPLETE, ('backend',)),
                                       ([], INCOMPLETE, ('backend', 'precision'))):
            with self.subTest(attributes=attrs):
                sc, _, candidate, result = self.setup_run()
                run(sc, candidate, attributes=attrs)
                hits = template_hits(sc, result)
                self.assertEqual({h.cls for h in hits}, {expected}, hits)
                self.assertTrue(all(not h.waits for h in hits))
                for name in names:
                    self.assertTrue(any(name in h.finding for h in hits), hits)
                real = sc.derive().s.of_kind('REALIZATION')[0]
                self.assertEqual(sc.derive().a.realization_ok(real, None), expected == CLEAN)

    def test_required_evidence_not_yet_realized_waits_on_evidence(self):
        """R62: no complete designated run is INCOMPLETE(waits=True), not a runner wait."""
        for mode in ('absent', 'incomplete', 'undesignated'):
            with self.subTest(mode=mode):
                sc, _, candidate, result = self.setup_run()
                if mode == 'incomplete':
                    run(sc, candidate, outcome='INCOMPLETE')
                elif mode == 'undesignated':
                    run(sc, candidate, key='ed25519:stranger')
                hits = template_hits(sc, result)
                self.assertEqual({(h.cls, h.waits) for h in hits}, {(INCOMPLETE, True)}, hits)
                self.assertTrue(all('evidence not yet realized' in h.finding for h in hits))

    def test_compromised_matching_run_is_clean_but_not_required_evidence(self):
        """R62: attribute comparison alone; trust remains F89 (e), required_evidence's admissibility."""
        sc, _, candidate, result = self.setup_run()
        real, _ = run(sc, candidate, attributes=[['backend', 'cpu'], ['precision', 'double']])
        sc.lifecycle(record('KEY_LIFECYCLE', target=None, fields={
            'action': 'COMPROMISED', 'key': {'role': 'RUNNER', 'id': RUNNER_KEY, 'public_key': 'fixture'},
            'from_position': 0}))
        c = conformance(sc, result)[1]
        self.assertEqual({h.cls for h in c.hits if h.template == BASIS}, {CLEAN})
        self.assertFalse(c.d.a.realization_ok(real['id'], None))
        self.assertEqual({h.cls for h in c.hits if h.template == 'OBLIGATION.required_evidence'}, {INCOMPLETE})

    def test_all_complete_runs_are_compared_not_only_the_latest(self):
        """R62: over every complete designated realization; a later match cannot hide an unequal run."""
        sc, _, candidate, result = self.setup_run()
        run(sc, candidate, attributes=[['backend', 'gpu'], ['precision', 'double']])
        run(sc, candidate, attributes=[['backend', 'cpu'], ['precision', 'double']])
        self.assertEqual({h.cls for h in template_hits(sc, result)}, {INCOMPLETE})

    def test_instantiated_specification_revision_can_be_authored_in_the_frame(self):
        """R62's instantiated declaration / R67's frame reader: compare candidate-authored fixed attributes."""
        for matching in (True, False):
            with self.subTest(matching=matching):
                block = block_with(BASIS, write_scope='["src/", "specs/"]', affected='["src/", "specs/"]')
                block = block.replace('dependencies = ', 'evidence_specs = ["tests.conv"]\ndependencies = ')
                sc = accepted_plan(block, policy=DESIGNATED.replace(
                    'attributes = []', 'attributes = ["backend", "precision"]'))
                x, candidate, result = submit(sc, {
                    'src/solver.py': 'def step():\n    return 2\n',
                    'specs/conv.ssds-spec.toml': sc.files['specs/conv.ssds-spec.toml'] + FIXED}, outcome='PARTIAL')
                run(sc, candidate, frame={'transformation': x},
                    attributes=[['backend', 'cpu' if matching else 'gpu'], ['precision', 'double']])
                c = conformance(sc, result)[1]
                self.assertEqual({h.cls for h in c.hits if h.template == BASIS},
                                 {CLEAN if matching else INCOMPLETE})
                self.assertTrue(all(not h.waits for h in c.hits if h.template == BASIS))
                self.assertEqual(not c._t_obligation_required_evidence({'spec': 'tests.conv'},
                                                                      c.contract[0], c.contract[1]), matching)

    def test_one_matching_run_suffices_for_attribute_check_while_other_evidence_is_missing(self):
        """R62: CLEAN when at least one exists and all match; required_evidence separately requires each spec."""
        # A second valid specification with the same declaration and its own EVIDENCES edge.
        manifest = MANIFEST + '''\n[[unit]]
id = "tests.other"
kind = "EVIDENCE_SPEC"
scope = [{ path = "specs/other.toml" }, { path = "specs/other.ssds-spec.toml" }]
'''
        sc = Scenario(manifest, {**FILES, 'plans/work.md': plan_text(block_with(BASIS) +
                                                                  'evidence = ["tests.other"]\n'),
                                 'specs/other.toml': '# ssds:rel EVIDENCES src\nkind = "other"\n',
                                 'specs/other.ssds-spec.toml': FILES['specs/conv.ssds-spec.toml']},
                      policy=DESIGNATED)
        objective, item = sc.rev('plan.work.objective'), sc.rev('plan.work.item')
        sc.admit(*attested(judgment('PLAN_ACCEPTANCE', {'units': ['plan.work']}, 'ACCEPTED', actor=OWNER,
                                    basis=[content('plan.work.objective', objective),
                                           content('plan.work.item', item, 'PLAN_CONTROL')],
                                    fields={'objective': {'unit': 'plan.work.objective', 'rev': objective},
                                            'items': [{'unit': 'plan.work.item', 'rev': item}]})))
        self.assertFalse(sc.derive().s.plans.item_lint('plan.work.item'))
        _, candidate, result = submit(sc, {'src/solver.py': 'def step():\n    return 2\n'}, outcome='PARTIAL')
        run(sc, candidate)
        c = conformance(sc, result)[1]
        self.assertEqual({h.cls for h in c.hits if h.template == BASIS}, {CLEAN})
        self.assertTrue(any(h.template == 'OBLIGATION.required_evidence' and h.cls == INCOMPLETE
                            and 'tests.other' in h.finding for h in c.hits))

    def test_faithfulness_as_primary_verifier_uses_result_hits(self):
        """R62: the four faithfulness templates are local as primary verifiers as well as secondary checks."""
        for template in ('FAITHFULNESS.outcome_consistent', 'FAITHFULNESS.deviations_declared',
                         'FAITHFULNESS.citations_support', 'FAITHFULNESS.governing_at_basis'):
            with self.subTest(template=template):
                block = item_block(kind='DOCUMENT', write_scope='["records.md"]', affected='["records.md"]',
                                   o1_verifier=f'{{ check = "{template}" }}')
                sc = accepted_plan(block)
                _, _, result = submit(sc, {'records.md': '# Changed\n'})
                hits = template_hits(sc, result, template)
                self.assertEqual({h.obligation for h in hits}, {WHOLE, 'o1'})
                self.assertEqual({h.cls for h in hits}, {CLEAN})
                self.assertTrue(all(not h.waits for h in hits))

    def test_each_faithfulness_check_takes_its_result_level_hits(self):
        """R62 and L5a tests owed: each of four named checks takes result-level hits, never a runner wait."""
        cases = (
            # a decided unmet obligation (missing slots): evidence not yet realized is a wait under SD-173 (C29)
            ('FAITHFULNESS.outcome_consistent', {}, {}, '', DISCREPANCY),
            ('FAITHFULNESS.deviations_declared', {'records.md': '# Changed\n'}, SLOTS, '', DISCREPANCY),
            ('FAITHFULNESS.citations_support', {}, dict(SLOTS, claims=[{
                'claim': {'store': 'HOME', 'digest': 'sha256:' + 'c' * 64, 'media_type': 'text/markdown'},
                'records': ['sha256:' + 'e' * 64]}]), '', DISCREPANCY),
            ('FAITHFULNESS.governing_at_basis', {}, SLOTS,
             'governing = ["design@sha256:' + 'b' * 64 + '"]', DISCREPANCY),
        )
        for template, files, slots, governing, expected in cases:
            for failing in (False, True):
                with self.subTest(template=template, failing=failing):
                    block = block_with(template)
                    if failing and governing:
                        block = block.replace('[contract]', governing + '\n[contract]')
                    sc = accepted_plan(block)
                    _, candidate, result = submit(sc, {'src/solver.py': 'def step():\n    return 2\n',
                                                      **(files if failing else {})},
                                                  slots=slots if failing else SLOTS)
                    run(sc, candidate)
                    hits = template_hits(sc, result, template)
                    result_hits = [h for h in hits if h.obligation == WHOLE]
                    self.assertEqual({h.cls for h in result_hits}, {expected if failing else CLEAN}, hits)
                    for ob in ('o1', 'o2'):
                        self.assertEqual([h.finding for h in hits if h.obligation == ob],
                                         [h.finding for h in result_hits])
                    self.assertTrue(all(not h.waits for h in hits))
                    c = conformance(sc, result)[1]
                    self.assertEqual(c._evaluate('o1', Check(template), c.contract[0], c.contract[1]),
                                     [h for h in hits if h.obligation == 'o1'])


class ObservationDestinations(unittest.TestCase):
    def setup_candidate(self, *, empty=False):
        sc = accepted_plan(block_with(MUTATION))
        x, candidate, result = submit(sc, {} if empty else {'src/solver.py': 'def step():\n    return 2\n'},
                                      outcome='PARTIAL')
        return sc, x, candidate, result

    def merge(self, sc, x):
        s = sc.derive().s
        spec = icommit_spec(transformation_of(s, x), sc.head, sc.trees.__getitem__, s.h.manifest_path, s.h.ledger_id)
        self.assertEqual(spec.branch, 'merge')
        sc.trees[spec.commit] = spec.tree
        return spec.commit, {'transformation': transformation_id(sc.head, spec.commit), 'base': sc.head,
                             'candidate': spec.commit, 'adopts': [], 'rebases': x}

    def assert_read(self, sc, result, candidate, frame, *, basis=(), expected=True, params=None):
        observed = check(sc, candidate, frame=frame, basis=basis, params=params)
        real, assessment = run(sc, candidate, frame=frame, basis=basis)
        c = conformance(sc, result)[1]
        self.assertEqual(observed['id'] in c._observations('o1', MUTATION), expected)
        required = c._t_obligation_required_evidence({'spec': 'tests.conv'}, c.contract[0], c.contract[1])
        self.assertEqual(not required, expected, required)
        return observed, real, assessment

    def test_c_and_each_branch_commit_and_first_x_prime_declaration(self):
        """R67/L5a: C while current, unmoved C, merged C'_k declaring X'_k (first declaration included), empty B_k."""
        for mode in ('unmoved', 'original-after-move', 'merge', 'empty'):
            with self.subTest(branch=mode):
                sc, x, candidate, result = self.setup_candidate(empty=mode == 'empty')
                frame = {'transformation': x}
                if mode != 'unmoved':
                    sc.absorb({'numerics.md': '# Numerics moved\n'})
                if mode == 'merge':
                    candidate, frame = self.merge(sc, x)
                elif mode == 'empty':
                    candidate = sc.head
                self.assert_read(sc, result, candidate, frame)

    def test_empty_run_can_finish_after_an_unrelated_head_move(self):
        """R67 F4: empty branch B_k remains a destination after a later unrelated head move; roles decide currency."""
        sc, x, _, result = self.setup_candidate(empty=True)
        candidate = sc.absorb({'numerics.md': '# At k\n'})
        sc.absorb({'records.md': '# After k\n'})
        self.assert_read(sc, result, candidate, {'transformation': x})

    def test_old_merge_run_can_finish_after_an_unrelated_head_move(self):
        """R67: C'_k is a destination over the interval, not just the present head's branch commit."""
        sc, x, _, result = self.setup_candidate()
        sc.absorb({'numerics.md': '# At k\n'})
        candidate, frame = self.merge(sc, x)
        sc.absorb({'records.md': '# After k\n'})
        self.assert_read(sc, result, candidate, frame)

    def test_wrong_head_and_another_enactment_are_not_observations(self):
        """R67 negatives: arbitrary/wrong heads and another pending enactment cannot serve X."""
        for mode in ('wrong-head', 'another-enactment', 'merge-with-plain-x', 'pre-submission-head'):
            with self.subTest(mode=mode):
                sc, x, candidate, result = self.setup_candidate(empty=mode == 'pre-submission-head')
                frame = {'transformation': x}
                if mode == 'pre-submission-head':
                    # The baseline is an arbitrary old head once X was submitted at a later head.
                    # Rebuild with a moved head before submission, preserving that earlier head.
                    sc = accepted_plan(block_with(MUTATION))
                    old = sc.head
                    sc.absorb({'records.md': '# Before submission\n'})
                    x, _, result = submit(sc, {}, outcome='PARTIAL')
                    candidate, frame = old, {'transformation': x}
                elif mode == 'wrong-head':
                    candidate = sc.absorb({'numerics.md': '# Moved\n'})
                elif mode == 'another-enactment':
                    y, _, _ = submit(sc, {'records.md': '# Other pending\n'}, task='task-other')
                    frame = {'transformation': y}
                else:
                    sc.absorb({'numerics.md': '# Moved\n'})
                    candidate, _ = self.merge(sc, x)
                self.assert_read(sc, result, candidate, frame, expected=False)

    def test_parameter_mismatch_is_not_this_check(self):
        """R67 negative / R22's parameter identity: same candidate/template with different params is another check."""
        sc, x, candidate, result = self.setup_candidate()
        observed = check(sc, candidate, frame={'transformation': x}, params={'minimum': '0.9'})
        c = conformance(sc, result)[1]
        self.assertEqual(c._observations('o1', MUTATION), [])
        self.assertEqual(c._observations('o1', MUTATION, {'minimum': '0.9'}), [observed['id']])

    def test_a_head_admitted_after_the_record_cannot_supply_its_destination(self):
        """R67: the interval ends at the observation's admission, even if its head is admitted later."""
        sc, x, _, result = self.setup_candidate()
        future = sc.add_tree(tree({**sc.files, 'numerics.md': '# Future head\n'}, sc.manifest))
        s = sc.derive().s
        spec = icommit_spec(transformation_of(s, x), future, sc.trees.__getitem__, s.h.manifest_path, s.h.ledger_id)
        sc.trees[spec.commit] = spec.tree
        frame = {'transformation': transformation_id(future, spec.commit), 'base': future,
                 'candidate': spec.commit, 'adopts': [], 'rebases': x}
        observed = check(sc, spec.commit, frame=frame)
        run(sc, spec.commit, frame=frame)
        self.assertEqual(sc.absorb({'numerics.md': '# Future head\n'}), future)
        c = conformance(sc, result)[1]
        self.assertFalse(c._observation_destination(observed['id'], spec.commit))
        self.assertEqual(c._observations('o1', MUTATION), [])
        self.assertTrue(c._t_obligation_required_evidence({'spec': 'tests.conv'}, c.contract[0], c.contract[1]))

    def test_stale_context_is_not_applicable(self):
        """R67 negative: destination eligible C but a context move makes both check and assessment stale."""
        sc, x, candidate, result = self.setup_candidate()
        basis = [content('numerics', sc.rev('numerics'))]
        check(sc, candidate, frame={'transformation': x}, basis=basis)
        run(sc, candidate, frame={'transformation': x}, basis=basis)
        sc.absorb({'numerics.md': '# Changed context\n'})
        c = conformance(sc, result)[1]
        self.assertEqual(c._observations('o1', MUTATION), [])
        self.assertTrue(c._t_obligation_required_evidence({'spec': 'tests.conv'}, c.contract[0], c.contract[1]))

    def test_later_clean_does_not_hide_a_still_current_failure(self):
        """R67 negative: every still-current failing observation counts even when a later run is CLEAN."""
        sc, x, _, result = self.setup_candidate()
        sc.absorb({'numerics.md': '# At k\n'})
        candidate, frame = self.merge(sc, x)
        failed = check(sc, candidate, frame=frame, outcome='VIOLATION')
        passed = check(sc, candidate, frame={'transformation': frame['transformation']})
        c = conformance(sc, result)[1]
        hit = c._observed('o1', MUTATION, INCOMPLETE)
        self.assertEqual((hit.cls, hit.waits), (INCOMPLETE, False))
        self.assertEqual(set(hit.observations), {failed['id'], passed['id']})


class ItemLint(unittest.TestCase):
    def test_r72_each_contract_source_requires_a_claim_and_blocks_issue(self):
        """R58/R72 and L5a tests owed: each source must EVIDENCES a claim; a no-claim item is not issuable."""
        for source in ('verifier', 'check', 'expectations', 'secondary'):
            with self.subTest(source=source):
                block = item_block(kind='DOCUMENT', write_scope='["records.md"]', affected='["records.md"]')
                if source != 'verifier':
                    block = block.replace('{ evidence = "tests.conv", runner = "ci" }', '"REVIEW"')
                if source == 'check':
                    block = block.replace('verifier = "REVIEW"',
                                          'verifier = { check = "OBLIGATION.required_evidence", params = { spec = "tests.conv" } }', 1)
                elif source == 'expectations':
                    block += 'evidence = ["tests.conv"]\n'
                elif source == 'secondary':
                    block = block.replace('secondary = [',
                                          'secondary = [ { check = "OBLIGATION.required_evidence", params = { spec = "tests.conv" } },', 1)
                sc = accepted_plan(block)
                self.assertFalse(any('evidences no claim' in f.detail for f in sc.derive().s.plans.item_lint('plan.work.item')))
                self.assertTrue(Workflow(sc.derive()).issuable('plan.work.item'))
                # Same plan acceptance and contract; remove only the EVIDENCES edge.
                sc.absorb({'specs/conv.toml': "kind = 'convergence'\n"})
                w = Workflow(sc.derive())
                self.assertTrue(any(f.code == 'VERIFIER' and 'evidences no claim' in f.detail
                                    for f in w.s.plans.item_lint('plan.work.item')))
                self.assertFalse(w.issuable('plan.work.item'))

    def test_r73_no_required_evidence_is_a_finding_not_an_unproducible_wait(self):
        """R62/R73: evidence_basis_fields with no required evidence fails item lint and is not issuable."""
        for primary in (False, True):
            with self.subTest(primary=primary):
                block = item_block(kind='DOCUMENT', write_scope='["records.md"]', affected='["records.md"]',
                                   o1_verifier=f'{{ check = "{BASIS}" }}' if primary else '"REVIEW"',
                                   secondary=SECONDARY if primary else '[ { check = "' + BASIS + '" } ]')
                sc = accepted_plan(block)
                w = Workflow(sc.derive())
                findings = w.s.plans.item_lint('plan.work.item')
                self.assertTrue(any(f.code == 'VERIFIER' and BASIS + ' with no required evidence' in f.detail
                                    for f in findings), findings)
                self.assertFalse(w.issuable('plan.work.item'))

    def test_r73_each_required_evidence_source_avoids_the_finding(self):
        """R73 enumerates EvidenceVerifier, required_evidence and expectations.evidence as valid required sources."""
        for source in ('verifier', 'check', 'expectations'):
            with self.subTest(source=source):
                block = block_with(BASIS, kind='DOCUMENT', write_scope='["records.md"]', affected='["records.md"]')
                if source == 'check':
                    block = block.replace('{ evidence = "tests.conv", runner = "ci" }',
                                          '{ check = "OBLIGATION.required_evidence", params = { spec = "tests.conv" } }')
                elif source == 'expectations':
                    block = block.replace('{ evidence = "tests.conv", runner = "ci" }', '"REVIEW"')
                    block += 'evidence = ["tests.conv"]\n'
                sc = accepted_plan(block)
                self.assertFalse(any(BASIS + ' with no required evidence' in f.detail
                                     for f in sc.derive().s.plans.item_lint('plan.work.item')))
                self.assertTrue(Workflow(sc.derive()).issuable('plan.work.item'))
