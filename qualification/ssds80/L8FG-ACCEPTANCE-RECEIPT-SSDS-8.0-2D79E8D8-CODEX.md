# L8f/L8g — assembled Codex regression receipt

**Completed, 2026-11-13. No unresolved test failure in the declared workflows.** This receipt closes the regression evidence pending in the bounded L8f/L8g Codex reviews. It does not accept the complete gate lift, Phase G's exit, G3/G4, or any real-ledger operation.

Candidate: `2d79e8d8b564425170109702385ce0845e623dc1` on `ssds-8.0-graph-native-architecture`; governing plan `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md`, revision 153, SSDP **7.2.1**. Implementations: L8f `efe4be131d580ef4f24d45fcd499929af1168159`; L8g `1b1ae093558cb313d48a93a2db0e23985f089fcf`.

| Executed scope | Result | Limits |
|---|---|---|
| Shadow regression, every `orchestrator/tests/ssds/test_*.py`, separate unittest processes, four workers | 159 modules, **3,169 tests**, **10 existing skips**; initial fitness failure resolved below | Deterministic shadow/fixture qualification; skips remain skips |
| Exact candidate's clean-checkout fitness rerun | **35 tests PASS** | Original failure and clean rerun both retained |
| Prescribed `orchestrator/scripts/run_core_tests.py -j 3` | **395 tests across 13 modules PASS** in 37.7s | Includes scalar property tests and all 32 installed wheel/sdist product tests |
| `orchestrator/scripts/generate_protocol_snapshot.py --check` | **PASS** | Current snapshot matches canonical source; frozen 5.16, 6.0–6.6 and 7.1 resources immutable and coherent |
| L8f independent review/probes | **PASS** | [L8f record](L8F-REVIEW-SSDS-8.0-2D79E8D8-CODEX.md): 233 focused tests, four real-Admission probes, one derivation/authorization Challenge probe, design models with seeds |
| L8g independent review/probes | **PASS** | [L8g record](L8G-REVIEW-SSDS-8.0-2D79E8D8-CODEX.md): 13-transition signed-Admission trace, five semantic mutants killed, no-op survived |
| Implementation diff whitespace | **PASS** | Checked both immutable implementation commits against their respective first parents |

Counts from overlapping focused tests and mutants are not added to the broad-suite totals. This is engineering qualification, not scientific dataset/model evaluation, production-scale qualification, or evidence of live-agent performance.

## The original fitness failure remains visible

The original module-by-module run returned one failed module: `tests.ssds.test_fitness` (35 tests). It scans the real checkout and found pre-existing untracked program-source copies under `scratch-l8-2026-11-11/`, violating F9/F10. The affected source/test commits themselves were unchanged. The other **158 modules passed**.

A local shared clone at exact candidate `2d79e8d8`, excluding that untracked residue, ran the same 35 fitness tests and passed. No test assertion, production behavior, exclusion rule or source file was changed to obtain the pass; no user's scratch data was removed. Thus all 159 module scopes have executed passing evidence for the same tracked candidate, with the single environmental failure retained. The original working checkout still contains that scratch residue and can reproduce the fitness failure until its separately governed cleanup is done. This receipt does not claim that its original one-shot command returned success.

## Environment and reproduction

Python **3.13.13** at `/tmp/claude-1000/ssds-runtime-20261112/bin/python`. Set `PYTHONDONTWRITEBYTECODE=1`; shadow module runs used `PYTHONPATH=src`, with cwd `orchestrator/`. Each module was invoked as `<python> -m unittest tests.ssds.<module>`. The coordinator's small driver and its per-module result table are retained with the raw evidence.

The runtime environment initially lacked declared developer dependencies: `test_input_binding` failed during collection because optional Hypothesis decorators were unavailable; the installed-product build dependency was missing. Offline installation could not resolve them; the first sandboxed online attempt could not resolve PyPI DNS. The repository's own `orchestrator/requirements-dev.txt` was then installed into the temporary environment using approved network execution. Installed developer dependencies include `hypothesis==6.170.15`, `build==1.6.1`, and `pyperclip==1.11.0`. No repository dependency specification changed. The complete Core runner then passed, including actual isolated package build/install; the initial errors were not relabeled as successful executions.

Clean-checkout commands, from repository root unless a cwd is stated:

```sh
git clone --shared --no-checkout /home/samjin/agent-skills/scientific-software-development-system /tmp/ssds-codex-20261113/clean
git -C /tmp/ssds-codex-20261113/clean checkout --detach 2d79e8d8b564425170109702385ce0845e623dc1
# cwd: /tmp/ssds-codex-20261113/clean/orchestrator
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src /tmp/claude-1000/ssds-runtime-20261112/bin/python -m unittest tests.ssds.test_fitness
# cwd: /tmp/ssds-codex-20261113/clean
PYTHONDONTWRITEBYTECODE=1 /tmp/claude-1000/ssds-runtime-20261112/bin/python orchestrator/scripts/run_core_tests.py -j 3
PYTHONDONTWRITEBYTECODE=1 /tmp/claude-1000/ssds-runtime-20261112/bin/python orchestrator/scripts/generate_protocol_snapshot.py --check
```

The snapshot check was directly executed in the original tracked checkout; the clean clone has the same unchanged canonical/source/resource bytes. Core acceptance was executed in the clean clone, and its installed-product tests used disposable wheel/sdist environments outside that checkout. Package downloads are environment setup, not access to an external governed project or real SSDS ledger.

Raw evidence: `/tmp/ssds-codex-20261113/`, mirrored at `scratch-l8-2026-11-11/codex-20261113/`. Key files: `full-suite.log`, `full-suite/status.tsv`, each module log, `core-full.log`, `protocol-snapshot.log`, `l8g/fitness-clean.log`, and each review's probe/log files. Raw scratch stays untracked under the existing policy; durable review records retain decision-sufficient observations and exact source identities.

## Applicability and remaining work

Only review/evidence/handoff documents are added by this continuation. No implementation, test, accepted Manual, register, protocol source, generated distribution, snapshot or release identity changed. Semantic review and broad regression concern the tracked candidate above; later evidence-only documents do not turn it into a new semantic candidate. Documentation patch whitespace is checked separately at closeout.

The bounded Codex review obligation for L8f and L8g is complete, alongside their already-recorded same-family checks. L8h–L8n, the C37/C39 Stage S rounds, L9 and L10, Phase G's exit, final frozen-candidate Review and stakeholder acceptance remain with their owners. F1 stays frozen on real ledgers; no real-ledger access or push occurred. There is no new Serious Challenge or material scientific finding from these deterministic qualification runs.
