"""Bounded L8n repair discriminators; run with the handoff interpreter.

Each mutant gets its own disposable source copy under this clone. Tests and fixture
repositories use real Admission/Publisher; the repair checkout is never mutated.
Logs are local evidence, not gate or production qualification.
"""
from __future__ import annotations

import concurrent.futures
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[3]
ORCH = ROOT / 'orchestrator'
PAIR = 'tests.ssds.test_gate_lift_l8n_pairing.CarrierPairingControls.'
CONS = 'tests.ssds.test_gate_lift_l8n_consumers.'
HUMAN = 'src/ssds/derivation/human_carrier.py'
REPORTS = 'src/ssds/derivation/reports.py'
ITEMS = 'src/ssds/derivation/items.py'
ENGINE = 'src/ssds/admission/engine.py'

# (name, file, literal replacements, discriminating controls)
MUTANTS = [
    ('F1_revert_item_pairing', ITEMS, None,
     [CONS + 'CarrierBoundaryControls.test_human_held_item_chain_carrier_settles_by_verified_pair']),
    ('F2_revert_amend_trial_join', REPORTS,
     [('carrier = carrier_for_record(self.s, rid)',
       'from .human_carrier import admitted_carrier\n            carrier = admitted_carrier(self.s.h, self.s.position_of(rid))')],
     [PAIR + 'test_reports_read_verified_pair_in_records_only_and_final_trials']),
    ('F2_revert_plan_trial_join', REPORTS,
     [('''        carrier = next((pair for r in self.s.h.chain.entries[n].records
                        if r["kind"] == "TASK_RESULT"
                        and (pair := carrier_for_record(self.s, r["id"])) is not None), None)''',
       '''        from .human_carrier import admitted_carrier
        carrier = admitted_carrier(self.s.h, n)''')],
     [PAIR + 'test_reports_read_verified_pair_in_records_only_and_final_trials']),
    ('F2_revert_lineage_trial_join', REPORTS,
     [('''            if any(carrier_for_record(state, r["id"]) is not None
                   for r in state.h.chain.entries[n].records if r["kind"] == "TASK_RESULT"):''',
       '''            from .human_carrier import admitted_carrier
            if admitted_carrier(state.h, n) is not None:''')],
     [PAIR + 'test_reports_read_verified_pair_in_records_only_and_final_trials']),
    ('F3_wrong_actor_pair', HUMAN,
     [('r["actor"] != actor or ', '')], [PAIR + 'test_signer_differs_from_record_actor']),
    ('F3_nonheld_pair', HUMAN,
     [('and o.holder == "HUMAN" and o.plan is not None', 'and o.plan is not None')],
     [PAIR + 'test_principal_held_decision_has_no_direct_human_carrier']),
    ('F3_alias_pair', HUMAN,
     [('if target["task"] != task or any(', 'if any(')],
     [PAIR + 'test_task_alias_existing_agent_task_id']),
    ('F3_mismatched_candidate', HUMAN,
     [(' or target["candidate"] != candidate', '')],
     [PAIR + 'test_request_candidate_differs_from_result_candidate']),
    ('F3_committed_effect', HUMAN,
     [('if effect is None or effect.commit != admission["admitted_commit"]:', 'if effect is None:')],
     [PAIR + 'test_mutated_committed_pair']),
    ('F3_retained_request', ENGINE,
     [('''        return next((e for e in entries if e.entry["entry_kind"] == "ADMISSION"
                     and e.entry["admission"]["request_id"] == rid), None)''', '        return None')],
     [PAIR + 'test_retained_prior_request_is_idempotent_and_cannot_be_rebound']),
    ('F3_restoration_join', REPORTS,
     [('''            if carrier is not None and carrier.amendment == rid:
                yield carrier.transformation''', '            pass')],
     [CONS + 'CarrierRestorationControls.test_realign_wait_sees_restoring_item_of_human_carrier',
      CONS + 'CarrierRestorationControls.test_realign_wait_sees_restoring_item_on_rebased_final_y']),
    ('F3_claims_required', 'src/ssds/derivation/conformance.py',
     [('if not _filled(name, self.slots.get(name))]',
       'if name != "claims" and not _filled(name, self.slots.get(name))]')],
     [CONS + 'CarrierContractControls.test_missing_claims_slot_rejects_without_answer']),
    ('F3_stale_fence_approval', 'src/ssds/admission/legality.py',
     [('codes.add("REF_BASE")  # SD-204', 'pass  # SD-204')],
     [CONS + 'CarrierRecoveryControls.test_stale_first_fence_approval_signed_before_the_fence']),
    ('F3_compromised_approver', REPORTS,
     [('and position < cutoffs.get(record["actor"], self.s.n + 1)', 'and True')],
     [CONS + 'CarrierRecoveryControls.test_compromised_approver_key_withdraws_recovery']),
    ('F3_loss_approval', REPORTS,
     [('and self.s.cont(rid)', 'and True')],
     [CONS + 'CarrierBoundaryControls.test_ledger_loss_withholds_fence_approval_and_recovery']),
    ('F3_replaced_plan', REPORTS,
     [('''        if carrier is not None:
            return carrier.plan''',
       '''        if carrier is not None:
            return self.s.policy.flow("standing_plan")''')],
     [CONS + 'CarrierBoundaryControls.test_plan_replaced_between_fence_and_reapplication_cannot_borrow_new_scope']),
    ('Q1_lapsed_acceptance', HUMAN,
     [('''    if not any(state.record(rid)["fields"]["objective"] ==
               {"unit": plan.objective, "rev": state.cur(plan.objective)} for rid in workflow.plan_acceptances):''',
       '    if False:')],
     [PAIR + 'test_sequential_carriers_wait_for_independent_plan_acceptance']),
]
MUTANTS += [
    ('F3_duplicate_pair', HUMAN,
     [('    if len(results) != 1 or len(decisions) != 1:\n        return None\n    result, = results\n    amendment, = decisions',
       '    if not results or not decisions:\n        return None\n    result = results[0]\n    amendment = decisions[0]')],
     [PAIR + 'test_two_carriers_in_one_request']),
    ('F3_late_uses_fence_approval', REPORTS,
     [('return self._publication_answer(n, late=True)', 'return self._publication_answer(n, late=False)')],
     [CONS + 'CarrierRecoveryControls.test_fence_approval_does_not_answer_later_late_event']),
    ('F3_salvage', 'src/ssds/admission/request.py',
     [('if kind in REPORT_KINDS or kind == "CHALLENGE":',
       'if kind == "FINDING":\n        return False\n    if kind in REPORT_KINDS or kind == "CHALLENGE":')],
     [CONS + 'CarrierContractControls.test_report_salvaged_when_integration_refused']),
    ('F3_plan_scope', ENGINE,
     [('    if contract is None or outside_scope(frame, contract.write_scope, plan):\n        codes.add("AUTH_WRITE_SCOPE")',
       '    if contract is None or outside_scope(frame, contract.write_scope, plan):\n        pass')],
     [CONS + 'CarrierContractControls.test_carrier_outside_held_plan_scope_is_refused']),
    ('F3_c34_objective', ENGINE,
     [('            codes.add("SCHEMA_UNSUPPORTED")\n    if framed is not None and Support(framed).grows_a_cycle(support):',
       '            pass\n    if framed is not None and Support(framed).grows_a_cycle(support):')],
     [CONS + 'CarrierContractControls.test_carrier_removing_objective_is_refused_c34']),
]


def execute(spec, logs):
    name, relative, edits, tests = spec
    with tempfile.TemporaryDirectory(prefix=name + '-', dir=logs) as scratch:
        base = Path(scratch)
        shutil.copytree(ORCH / 'src', base / 'src', ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
        path = base / relative
        text = path.read_text()
        if edits is None:
            baseline = subprocess.check_output(['git', 'show', '7f7d82597079c2c9366d88fbf7e73ee847daa6ce:orchestrator/' + relative], cwd=ROOT, text=True)
            text = baseline
        else:
            for old, new in edits:
                assert text.count(old) == 1, (name, text.count(old), old)
                text = text.replace(old, new)
        compile(text, str(path), 'exec')
        path.write_text(text)
        env = dict(os.environ, PYTHONPATH=str(base / 'src'), PYTHONDONTWRITEBYTECODE='1')
        result = subprocess.run([sys.executable, '-m', 'unittest', '-v', *tests], cwd=ORCH,
                                env=env, text=True, capture_output=True, timeout=600)
        output = result.stdout + result.stderr
        (logs / (name + '.log')).write_text(output)
        # A kill must include an assertion failure in the named control, not a load or syntax error.
        killed = result.returncode != 0 and 'FAIL:' in output and 'ERROR:' not in output
        return {'name': name, 'returncode': result.returncode, 'killed': killed, 'tests': tests}


def main():
    logs = ROOT / '.repair-evidence' / 'mutants'
    logs.mkdir(parents=True, exist_ok=True)
    selected = [m for m in MUTANTS if not sys.argv[1:] or m[0] in sys.argv[1:]]
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(lambda m: execute(m, logs), selected))
    # A comment-only mutation runs every distinct discriminator as a no-op control.
    tests = sorted({test for m in selected for test in m[3]})
    noop = ('NOOP_comment_only', HUMAN, [('"""Identity and exact record pairing for L8n\'s direct human AMEND carrier."""',
                                          '"""Identity and exact record pairing for L8n\'s direct human AMEND carrier."""\n# No-op repair control.')], tests)
    control = execute(noop, logs)
    control['survived'] = control['returncode'] == 0
    results.append(control)
    (logs / 'summary.json').write_text(json.dumps(results, indent=2) + '\n')
    for row in results:
        print(json.dumps(row), flush=True)
    return 0 if all(r['killed'] for r in results[:-1]) and control['survived'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
