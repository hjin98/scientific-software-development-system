"""Serial, source-level A18 guard mutants. No ledger/install/network command.

Run from the isolated clone. Every case restores all production bytes, even on
failure; output includes the exact patch, killing test and implementation hash.
Disjointness is one predicate realized at the direct and closure checks, so its
mutant removes both redundant exclusions while preserving the proof checks.
"""
from __future__ import annotations
import ast
import hashlib
import json
import signal
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PYTHON = '/tmp/claude-1000/ssds-runtime-20261115/bin/python'
OUT = Path('/tmp/codex-a18-mutations')
C = 'tests.ssds.test_a18_controls.Controls.'
B = 'tests.ssds.test_a18_binding.Integration.'
P = 'tests.ssds.test_a18_coverage.AuthorAssessed.test_a18_1_author_assessed_no_review_request_reading_and_gate'
NEG = C + 'test_a18_5_closed_content_and_exact_prefix_binding'
POP = C + 'test_a18_8_request_object_obligation_and_requester_are_not_self_exempt'
LATE = C + 'test_a18_7_later_lineage_conflict_withholds_force_without_reopening_reading'
HELPER = 'derivation/coverage_requests.py'
W = 'derivation/workflow.py'


def op(file, old, new):
    return (Path('orchestrator/src/ssds') / file, old, new)


CASES = [
 ('reference-hook', 'Admission invokes A18 reference checks', 'tests.ssds.test_a18_edges.Population.test_a18_6_exact_content_and_request_identity_are_separate_minimum_basis', [op('admission/engine.py',
  'own += sorted(Workflow(support).coverage_requests.reference_codes(record))', 'own += []')]),
 ('known-frame-hook', 'historical obligation ids include requested ordinary frames', B+'test_a18_7_integration_preserves_context_then_ordinary_frame_has_its_own_request', [op(W,
  'frame = there.request_workflow(x)', 'frame = there.cutover_workflow(x)')]),
 ('task-frame-hook', 'task resolves its declared requested frame', B+'test_a18_7_integration_preserves_context_then_ordinary_frame_has_its_own_request', [op(W,
  "framed = self.request_workflow(next(iter(declarations)), envelope.get('obligation_id'))", 'framed = self.cutover_workflow(next(iter(declarations)))')]),
 ('ready-frame-hook', 'ready uses the requested frame', B+'test_a18_7_integration_preserves_context_then_ordinary_frame_has_its_own_request', [op('dispatcher/schedule.py',
  'workflow = workflow.request_workflow(frame)', 'workflow = workflow.cutover_workflow(frame)')]),
 ('brief-frame-hook', 'brief uses the requested frame', B+'test_a18_7_integration_preserves_context_then_ordinary_frame_has_its_own_request', [op('dispatcher/schedule.py',
  'workflow = workflow.request_workflow(frame, task.obligation_id)', 'workflow = workflow.cutover_workflow(frame)')]),
 ('serve-frame-hook', 'serve projects requested work before retry eligibility', 'tests.ssds.test_a18_edges.Population.test_a18_6_retry_keeps_task_identity_and_inconclusive_findings_keep_their_routes', [op('dispatcher/serve.py',
  'if request is not None and isinstance(request.frame, dict):', 'if False:')]),
 ('result-reader', 'discharge recomputes actual reader', LATE, [op(W,
  "and self.coverage_requests.result_reader(o, record)['eligible']", 'and True')]),
 ('result-valid', 'discharge needs a current conformant result', C+'test_a18_7_blocked_reading_has_no_discharge_force', [op(W,
  'and self.d.current(rid) > F and self.conformance(rid).clean \\', 'and True \\')]),
 ('answer-conformant', 'nonconformant returns do not freeze an answer', C+'test_a18_6_shortfalls_retry_within_budget_then_route_to_principal', [op(W,
  'there is not None and there.conformance(rid).clean', 'there is not None')]),
 ('prospective-tenure', 'prospective tenure uses enactment identity', B+'test_a18_7_integration_preserves_context_then_ordinary_frame_has_its_own_request', [op(HELPER,
  'if s.prospective_tenure(subject):', 'if False:')]),
 ('integrated-tenure', 'integration preserves enactment tenure identity', B+'test_a18_7_integration_preserves_context_then_ordinary_frame_has_its_own_request', [op(HELPER,
  'if integration is not None and integration.transformation:', 'if False:')]),
 ('run-mode', 'run belongs only to native content', C+'test_a18_5_system_reader_of_legacy_content_uses_the_a18_contract_brief', [op(HELPER,
  "if s.mode(subject) == 'NATIVE'", 'if True')]),
 ('run-domain', 'run belongs only to D1 and D2', 'tests.ssds.test_a18_coverage.PolicyGatedD3', [op(HELPER,
  "and s.view.structure.kind(subject) in ('D1', 'D2') else None", 'and True else None')]),
 ('s2-owner', 'S2 does not evaluate request completion', B+'test_a18_7_integration_preserves_context_then_ordinary_frame_has_its_own_request', [op('derivation/context.py',
  'item = there.items.of(authored.get("obligation", ""))',
  'obligation = next((o for o in there.obligations if o.id == authored.get("obligation")), None)\n        item = there.item_of(obligation) if obligation is not None else None')]),
 ('activation', 'schema/system activation', 'tests.ssds.test_a18_compatibility.Frozen1', [op(HELPER,
  "if s.h.ruleset(s.n)['system'] != CUTOVER_RULESET or s.h.schema(s.n) != 2:", 'if False:')]),
 ('historical-wire', 'report admission schema/system', 'tests.ssds.test_a18_compatibility.SchemaOne4.test_a18_9_migration_does_not_relabel_an_opaque_schema1_request', [op(HELPER,
  "if record['schema'] != 2 or s.h.ruleset(s.position_of(rid))['system'] != CUTOVER_RULESET:", 'if False:')]),
 ('sole-reason', 'deliberate FINDING reason', NEG, [op(HELPER,
  "if s.record(rid).get('reason') == ['INSPECTABILITY_GAP']", 'if True')]),
 ('report-frame', 'ADMITTED nonblocking report', NEG, [op(HELPER,
  "if record['frame'] != 'ADMITTED' or record['fields'].get('blocking', False):", 'if False:')]),
 ('one-object', 'exactly one tagged object', NEG, [op(HELPER, 'if len(tagged) != 1:', 'if False:')]),
 ('closed-object', 'closed versioned target grammar', NEG, [op(HELPER,
  "if set(value) != {'kind', 'version', 'target', 'frame', 'run'} \\\n                or type(value['version']) is not int or value['version'] != 1 \\\n                or not TARGET_TYPES['triple'](value['target']):", 'if False:')]),
 ('admitted-target', 'exact admitted carrier target', 'tests.ssds.test_a18_compatibility.SchemaOne4.test_a18_9_migration_does_not_relabel_an_opaque_schema1_request', [op(HELPER,
  "if record['target'] != {'units': [target['subject']]}:", 'if False:')]),
 ('frame-grammar', 'existing frame grammar', NEG, [op(HELPER, 'elif _frame_ok(frame):', 'elif True:')]),
 ('producer-prefix', 'strictly earlier producer', 'tests.ssds.test_a18_edges.CoSubmitted.test_a18_5_producer_in_the_same_admission_entry_is_not_strictly_earlier', [op(HELPER,
  'if x is None or len(producers) != 1 or producers[0] not in before.records:', 'if False:')]),
 ('producer-context', 'producing task owns enactment', NEG, [op(HELPER,
  "if producer['kind'] != 'TASK_RESULT' or producer['target'].get('task') != context \\\n                    or before.enactment(producer['target'].get('transformation')) != context:", 'if False:')]),
 ('rebase-descriptor', 'retained rebase descriptor', NEG, [op(HELPER,
  "if set(frame) != {'transformation'} and not any(before.record(r)['frame'] == frame for r in before.records):", 'if False:')]),
 ('frame-exists', 'bound frame exists', 'tests.ssds.test_a18_controls.BindingDrift.test_a18_5_request_diagnostic_when_the_named_frame_no_longer_exists', [op(HELPER,
  'if bound is None or context is None:', 'if False:')]),
 ('prefix-triple-run', 'exact prefix subject/scope/revision/run', NEG, [op(HELPER,
  "if subject not in bound.view.structure.units or not bound.view.structure.units[subject].subject \\\n                or dict(zip(('subject', 'scope_id', 'rev'), bound.subject_triple(subject))) != target \\\n                or value['run'] != run(bound, subject):", 'if False:')]),
 ('current-triple', 'current exact target', 'tests.ssds.test_a18_controls.BindingDrift.test_a18_7_null_run_does_not_retarget_changed_content_in_the_same_context', [op(HELPER,
  "if subject not in s.view.structure.units or \\\n                dict(zip(('subject', 'scope_id', 'rev'), s.subject_triple(subject))) != self.target:", 'if False:')]),
 ('admitted-context', 'admitted versus prospective context', B+'test_a18_7_equal_target_in_another_or_admitted_frame_is_not_the_binding', [op(HELPER,
  'if s.frame is not None:\n                return False', 'if False:\n                return False')]),
 ('frame-context', 'same producing enactment', B+'test_a18_7_equal_target_in_another_or_admitted_frame_is_not_the_binding', [op(HELPER,
  'if s.frame.enactment != self.context:', 'if False:')]),
 ('integrated-context', 'pending frame has no admitted force', B+'test_a18_7_equal_target_in_another_or_admitted_frame_is_not_the_binding', [op(HELPER,
  'elif self.context not in s.integrated:', 'elif False:')]),
 ('tenure-run', 'no return-to-bytes retargeting', B+'test_a18_7_integration_preserves_context_then_ordinary_frame_has_its_own_request', [op(HELPER,
  'return tenure(s, subject) == self.tenure and run(s, subject) == self.run', 'return True')]),
 ('loss', 'request loss withholding', 'tests.ssds.test_a18_compatibility.Loss', [op(HELPER,
  'and self.s.cont(r.report)', 'and True')]),
 ('status', 'request block/revocation withholding', C+'test_a18_7_blocking_challenge_withholds_the_request_work', [op(HELPER,
  "and self.s.status1(r.report) not in ('REVOKED', 'BLOCKED')", 'and True')]),
 ('withdrawal', 'ordinary withdrawal', C+'test_a18_7_withdrawal_removes_work_but_keeps_report_floor', [op(HELPER,
  'and not reports.withdrawn(r.report)', 'and True')]),
 ('admission-prefix', 'historical binding never uses current head', 'tests.ssds.test_a18_edges.Tenure.test_a18_7_null_run_does_not_borrow_another_tenure', [op(HELPER,
  'before = Workflow.historical(s.h, position - 1).s', 'before = Workflow.historical(s.h, s.n).s')]),
 ('null-run-tenure', 'null run still preserves tenure', 'tests.ssds.test_a18_edges.Tenure.test_a18_7_null_run_does_not_borrow_another_tenure', [op(HELPER,
  'return tenure(s, subject) == self.tenure and run(s, subject) == self.run', 'return run(s, subject) == self.run')]),
 ('reader-binding', 'reader keeps request binding', B+'test_a18_7_equal_target_in_another_or_admitted_frame_is_not_the_binding', [op(HELPER,
  'if request is None or not request.applies(s):', 'if False:')]),
 ('authors', 'full established content authors, not UNKNOWN substitution', C+'test_a18_2_issue_uses_actual_closed_session_and_rejects_author_inputs', [op(HELPER,
  "authors = self.w.d.j._authors_for(probe, None)(target['subject'], target['rev'])", "authors = frozenset({UNKNOWN})")]),
 ('fresh-proof', 'closed fresh reader context', C+'test_a18_2_issue_uses_actual_closed_session_and_rejects_author_inputs', [op(HELPER,
  "if lineage_class not in ('ATTESTED_FRESH', 'HUMAN_ATTESTED_FRESH') or not lineage or UNKNOWN in lineage:", 'if False:')]),
 ('disjointness', 'identity and recorded closure disjointness', C+'test_a18_2_issue_uses_actual_closed_session_and_rejects_author_inputs', [op(HELPER,
  'if actor in known or known.intersection(lineage):', 'if False:'), op(HELPER,
  'if UNKNOWN in closure or set(closure).intersection(lineage):', 'if UNKNOWN in closure:')]),
 ('known-proof', 'known authors need recorded proof', 'tests.ssds.test_a18_controls.NoAuthorProof', [op(HELPER,
  "reasons.append('known author has no recorded session proof: ' + author)", 'pass')]),
 ('known-closed', 'known author input closure must be closed', 'tests.ssds.test_a18_controls.OpenAuthorProof', [op(HELPER,
  'if UNKNOWN in closure or set(closure).intersection(lineage):', 'if set(closure).intersection(lineage):')]),
 ('result-frame', 'result declares requested frame', C+'test_a18_6_disallowed_investigator_outcomes_and_missing_basis_refuse', [op(HELPER,
  'if not matches:', 'if False:')]),
 ('minimum-basis', 'request and content/context minimum', 'tests.ssds.test_a18_edges.Population.test_a18_6_exact_content_and_request_identity_are_separate_minimum_basis', [op(HELPER,
  "if any(entry not in record['basis'] for entry in required):", 'if False:')]),
 ('derive', 'request adds base obligation', P, [op(W, '\n        found += self.coverage_requests.obligations\n', '\n')]),
 ('binding-index', 'real binding owner resolves request', P, [op(W, '\n            found += self.coverage_requests.obligations\n', '\n')]),
 ('open', 'non-item open classification', POP, [op(W,
  'if self.coverage_requests.request_for(o) is not None:\n            return self.discharge(o) == OPEN',
  'if False:\n            return self.discharge(o) == OPEN')]),
 ('discharge', 'non-item discharge', P, [op(W,
  'if self.coverage_requests.request_for(o) is not None:\n            return DISCHARGED if self.coverage_result(o) is not None else OPEN',
  'if False:\n            return DISCHARGED if self.coverage_result(o) is not None else OPEN')]),
 ('readiness', 'non-item readiness', P, [op(W,
  'if self.coverage_requests.request_for(o) is not None:\n            if self.coverage_answer(o) is not None:',
  'if False:\n            if self.coverage_answer(o) is not None:')]),
 ('answered', 'later ineligibility grants no reread', LATE, [op(W,
  'if self.coverage_answer(o) is not None:', 'if self.coverage_result(o) is not None:')]),
 ('subject', 'subject binding in briefs', POP, [op(W,
  "if self.coverage_requests.request_for(o) is not None:\n            return target['subject']",
  "if False:\n            return target['subject']")]),
 ('general-frame', 'ordinary requested transformation path', B+'test_a18_7_integration_preserves_context_then_ordinary_frame_has_its_own_request', [op(W,
  '        if requests:\n            framed = self._frame_support(transformation)',
  '        if False:\n            framed = self._frame_support(transformation)')]),
 ('rebase-issue', 'issue prefix uses original bound context', B+'test_a18_7_clean_rebase_after_issue_and_request_on_the_rebase', [op(W,
  "original = request.frame['transformation'] if request is not None \\\n                    and isinstance(request.frame, dict) else next(iter(declarations))", 'original = next(iter(declarations))')]),
 ('slots', 'A18 contract slots', C+'test_a18_6_gate_evidence_reading_owes_its_null_envelope', [op('derivation/conformance.py',
  "slots = ['claims', 'findings', 'unverified_assumptions', 'null_envelope']", "slots = ['claims', 'findings', 'unverified_assumptions']")]),
 ('governing', 'brief and basis contain exact target content', 'tests.ssds.test_a18_edges.Population.test_a18_6_exact_content_and_request_identity_are_separate_minimum_basis', [op('derivation/briefing.py',
  'if self.w.coverage_requests.request_for(o) is not None:', 'if False:')]),
 ('admission-reader', 'authorization rechecks actual result reader', C+'test_a18_2_admission_rejects_a_signed_reader_with_author_inputs', [op('admission/authorize.py',
  "if is_coverage(obligation) and kind == 'TASK_RESULT':", 'if False:')]),
 ('issue-reader', 'actual selected launch checked before hand-out', C+'test_a18_2_issue_uses_actual_closed_session_and_rejects_author_inputs', [op('dispatcher/schedule.py',
  "if task.kind == 'INVESTIGATE' and task.contract_revision.get('system') == 'INVESTIGATE':", 'if False:')]),
 ('serve-reader', 'operational retry keeps selected reader exclusion', C+'test_a18_6_serve_does_not_resume_a_misrouted_signed_launch', [op('dispatcher/serve.py',
  'if workflow.coverage_requests.request_for(o) is not None:', 'if False:')]),
 ('population', 'request obligation linked before result', POP, [op('derivation/missing_records.py',
  'for request in self.w.coverage_requests.requests:', 'for request in ():')]),
 ('witness-reader', 'reader exclusion recomputed at witness use', LATE, [op('derivation/missing_records.py',
  "if is_coverage(bound) and not self.w.coverage_requests.result_reader(bound, record)['eligible']:", 'if False:')]),
 ('floor', 'prospective subject floor', 'tests.ssds.test_a18_controls.Prospective', [op('derivation/reports.py',
  '| ({request.domain} if request is not None else set())', '| set()')]),
 ('wait-attention', 'missing reader notification outside plan', 'tests.ssds.test_a18_controls.NoAuthorProofD3', [op('derivation/reports.py',
  'wants_attention = wants_attention or reading_wait', 'wants_attention = wants_attention')]),
 ('wait-facts', 'notification exposes exact failed reader facts', 'tests.ssds.test_a18_controls.NoAuthorProofD3', [op('derivation/reports.py',
  "detail = '; '.join(filter(None, (detail, *requested.readiness(request.obligation).waiting_on)))", 'detail = detail')]),
 ('budget', 'exhaustion routes to principal/human', C+'test_a18_6_shortfalls_retry_within_budget_then_route_to_principal', [op('derivation/reports.py',
  "if reading_wait and self.w.iterations(request.obligation) >= self.s.policy.flow('budget'):", 'if False:')]),
 ('system-version', 'system reading of legacy content', C+'test_a18_5_system_reader_of_legacy_content_uses_the_a18_contract_brief', [op('interface/render.py',
  'and self.w.coverage_requests.request_for(o) is None else', 'else')]),
 ('diagnostics', 'defects visible even without notification', NEG, [op('interface/render.py',
  'if self.w.coverage_requests.parsed:', 'if False:')]),
 ('cache', 'old cache rejected', 'tests.ssds.test_a18_binding.Cache', [op('derivation/history.py',
  'DERIVATION_VERSION = "ssds-derivation/29"', 'DERIVATION_VERSION = "ssds-derivation/28"')]),
]


def main():
    OUT.mkdir(exist_ok=True)
    originals = {p: (ROOT / p).read_bytes() for _, _, _, ops in CASES for p, _, _ in ops}
    def restore():
        for p, data in originals.items():
            (ROOT / p).write_bytes(data)
    signal.signal(signal.SIGTERM, lambda *_: (_ for _ in ()).throw(KeyboardInterrupt()))
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    rows = []
    try:
        for name, condition, test, ops in CASES:
            restore()
            for p, old, new in ops:
                path = ROOT / p
                data = path.read_text()
                if data.count(old) != 1:
                    raise RuntimeError(f'{name}: expected one {old!r}, found {data.count(old)}')
                changed = data.replace(old, new, 1)
                ast.parse(changed)
                path.write_text(changed)
            start = time.monotonic()
            load = Path('/proc/loadavg').read_text().strip()
            result = subprocess.run([PYTHON, '-B', '-m', 'unittest', test, '-v'], cwd=ROOT / 'orchestrator',
                env={**__import__('os').environ, 'PYTHONPATH': 'src'}, stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT, text=True)
            log = OUT / (name + '.log')
            log.write_text(result.stdout)
            valid = 'Ran ' in result.stdout and '_FailedTest' not in result.stdout
            row = {'mutant': name, 'condition': condition, 'test': test, 'commit': commit,
                   'patch': [{'file': str(p), 'old': old, 'new': new} for p, old, new in ops],
                   'loadavg': load, 'seconds': time.monotonic()-start, 'exit_code': result.returncode,
                   'result': 'KILLED' if valid and result.returncode else 'SURVIVED' if valid else 'INVALID',
                   'log': str(log)}
            rows.append(row)
            (OUT / 'results.json').write_text(json.dumps(rows, indent=2) + '\n')
            print(name, row['result'], flush=True)
    finally:
        restore()
        (OUT / 'restoration.json').write_text(json.dumps({str(p): hashlib.sha256(data).hexdigest()
            for p, data in originals.items()}, indent=2) + '\n')
    return int(any(row['result'] != 'KILLED' for row in rows))


if __name__ == '__main__':
    sys.exit(main())
