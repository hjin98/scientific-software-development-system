"""One offline review job; candidate remains read-only. No production imports."""
import importlib
import importlib.util
import pathlib
import subprocess
import sys
import types

ROOT = pathlib.Path('/tmp/codex-recheck-220')
HERE = pathlib.Path(__file__).resolve().parent
MODELS = ROOT / 'qualification/ssds80/models'
BASE = '26e9ed8c3e414283c3879518ae1bb8996c897eab'

def load_text(name, source):
    mod = types.ModuleType(name)
    mod.__file__ = str(MODELS / (name + '.py'))
    sys.modules[name] = mod
    exec(compile(source, mod.__file__, 'exec'), mod.__dict__)
    return mod

def old_source(name):
    return subprocess.check_output(
        ['git', '-C', str(ROOT), 'show', BASE + ':qualification/ssds80/models/' + name + '.py'],
        text=True)

print('CANDIDATE', subprocess.check_output(['git', '-C', str(ROOT), 'rev-parse', 'HEAD'], text=True).strip(), flush=True)
print('RUN_MODELS begin', flush=True)
result = subprocess.run([sys.executable, '-B', '-I', str(MODELS / 'run_models.py')],
                        cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
(HERE / 'run-models.log').write_text(result.stdout)
print(result.stdout, end='', flush=True)
print('RUN_MODELS exit', result.returncode, flush=True)
if result.returncode:
    raise SystemExit(result.returncode)

sys.path.insert(0, str(MODELS))
new_model = importlib.import_module('lifecycle_l4')
new_cases = importlib.import_module('cases_gl_l4m')
old_model = load_text('baseline_lifecycle', old_source('lifecycle_l4'))
sys.modules['lifecycle_l4'] = old_model
old_cases = load_text('baseline_cases', old_source('cases_gl_l4m'))
sys.modules['lifecycle_l4'] = new_model
by_name = {c.name: c for c in new_cases.CASES}
compared = 0
for c in old_cases.CASES:
    n = by_name[c.name]
    assert (c.expected, c.why) == (n.expected, n.why), c.name
    for reading, fn in c.compute.items():
        old, new = fn(), n.compute[reading]()
        assert old == new, (c.name, reading, old, new)
        compared += 1
print('LEGACY_CASES', len(old_cases.CASES), 'outputs', compared, 'identical', flush=True)

L = new_model
def probe(label, events, expected_end, expected_route=None):
    got = L.run(events)
    assert got is not None and got[2] == expected_end, (label, got)
    if expected_route is not None:
        assert got[1] == expected_route, (label, got)
    print('PROBE', label, repr(got), flush=True)

probe('restore_before_lift', ['freeze', 'support_fails', 'support_restored', 'unfreeze'], None,
      'WAITING pending-candidate')
probe('restore_after_lift_latches', ['freeze', 'support_fails', 'unfreeze', 'support_restored'], L.END9, 'ITERATE')
probe('end9_over_stale_result', ['context', 'support_fails'], L.END9, 'ITERATE')
probe('own_move_held', ['freeze', 'own_unit'], None, 'WAITING pending-candidate')
probe('own_move_lift', ['freeze', 'own_unit', 'unfreeze'], '3 own-unit move', 'ITERATE')
probe('own_move_revoke', ['freeze', 'own_unit', 'revoke'], '3a no frame (REVOKED)', 'ITERATE')
probe('restored_support_still_own_move', ['freeze', 'own_unit', 'support_fails', 'support_restored', 'unfreeze'],
      '3 own-unit move', 'ITERATE')
assert L.derive(L.apply(L.State(iterations=L.BUDGET), 'support_fails'))[1] == 'COORDINATE'
print('PROBE end9_spent_budget COORDINATE', flush=True)

for reading in ['no_end9', 'end9_state', 'end9_under_freeze', 'end9_before_8', 'end9_first']:
    named = [c for c in new_cases.CASES if reading in c.refutes]
    failures = [c.name for c in named if c.compute[reading]() != c.expected]
    assert failures and len(failures) == len(named), (reading, failures)
    print('REFUTED', reading, failures, flush=True)
print('KNOWN_SEMANTIC_DELTA freeze-own_unit',
      'baseline=', repr(old_model.run(['freeze', 'own_unit'])),
      'candidate=', repr(L.run(['freeze', 'own_unit'])), flush=True)
print('RECHECK_JOB OK', flush=True)
