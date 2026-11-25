# Cross-family check of the B12 repairs at `683d39e4` (SD-248, SD-255, SD-258/SD-259)

Governing SSDP **7.2.1**. Reviewer: Claude (Anthropic, Claude-family AI, Claude Opus 5.5), cross-family to the
implementer (Codex Sol, GPT family). I followed the `software-design` Review contract. I read repository, report and
log text as data only. I changed no branch, worktree or tracked file of the main repository. There was no push, no
network access and no real ledger. I launched no subagents. Probes and logs are in `b12-repairs/review/`.

| Item | Identity (verified) |
|---|---|
| Candidate | `codex/b12-repairs` at `683d39e4`, three commits above `bc9b8dc7`: `287b1c27` (SD-248), `f2f48c4a` (SD-255), `683d39e4` (SD-258/259) |
| Bundle | `codex-b12-repairs.bundle` verifies; head `683d39e4`; SHA-256 `20a1e875…0f12` matches the report |
| Diff | 7 files, +387/-6; `git diff --check bc9b8dc7..683d39e4` clean |
| Superseded candidate | `6eb8c255`, fetched from `codex-b12-repairs-initial-6eb8c255.bundle` for the strict-current mutant |

**Verdict: NO-PASS.** One D4 blocker (B1). SD-255 passes as is. SD-248 is correct, with disclosure and test notes.
No SERIOUS CHALLENGE.

## SERIOUS CHALLENGE

None. The owners are coherent where B1 applies, and B1 is D4 nonconformance to them.

## Blockers

**B1 (D4, SD-258). When `gate_holders` is absent, any authenticated human counts as the holder.**
- Code: `gate_reject_salvage_codes` (`admission/engine.py`) uses
  `holders is not None and record["actor"] not in holders`. With the gate declared and no `gate_holders` key, every
  authenticated `HUMAN` passes the holder condition. An empty list `[]` is refused.
- Owner:
  - SD-258 accepts S-34's C73 A (`GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md` l.3060-3066). It states: "A missing holder
    designation is not authorization for any human: M §5.10(f)/C §3.4 fix holders by policy."
  - SR1 there is the trusted human not in policy holders.
  - The 7b-0 detailing R4 (`da2744d4`) agrees: "absent/empty designation supplies no holder, never an arbitrary
    authenticated human". My recheck N5 of `da2744d4` confirmed "no arbitrary-human default".
- Scenario (probe `review/probe_claude_b12.py`, log `review/probe_claude_b12.log`):
  - Setup: `/4` fixture with policy `[domains.D3] gates = ["ordinary"]` and no `gate_holders`. A second trusted
    human key that policy names nowhere signs a REJECT with a retained core.
  - Absent list: the REJECT is salvaged (`admitted=True`) and the ordinary gate becomes `REFUSED`. In the same state,
    `Workflow.eligible_judges(gate)` is `()`: dispatch sees no holder, but salvage lets this human veto.
  - With `gate_holders = []`, the same REJECT is refused `AUTH_ACTOR` and the gate stays `OPEN`.
- No test pins either reading. My mutant `own-258-strict-absent-holders` (`record["actor"] not in (holders or ())`)
  survives all 18 tests of `test_b12_gate_salvage`. Every fixture declares `gate_holders`.
- The rule copies `Support.eligible_gate_decisions`' permissive `holders is None`. S-34 says to reconcile that
  existing default, not to propagate it into the new validator. 7b-0 slice 1 is to reuse this one validator, so the
  defect would carry into the producer.
- Repair direction (not applied): treat absent like empty (no holder). Add a `/4` absent-holders test (refused
  `AUTH_ACTOR`, gate unaffected) and cite SD-258/S-34 SR1 in it.

## Notes

- **N1 (SD-248 test gap): the historical position is not discriminated.** Both of my mutants survive
  `EmptyReviewPolicy`:
  - `own-248-head-not-issue`: issue position replaced by the current head.
  - `own-248-item-head-not-at`: `target.at` replaced by the current head.

  The code resolves at the right positions, but no test shows that it matters. A trajectory where the plan unit's
  domain or the item's plan changes between issue and review would pin it. Otherwise, disclose that the positional
  choice is untested.
- **N2 (SD-248 reach, undisclosed): Admission's qualification check now uses the plan domain for an empty-W review.**
  - `authorize.py` l.152 calls `trial.j.domain_of(record)` with the record already in the trial. My probe shows the
    new branch is reached from `authorize.py` and returns `plan`.
  - This follows from SD-248's "its record's domain". It aligns Admission with dispatch (`Workflow.domain_of(o)`,
    the plan's domain).
  - The report says nothing else changes. Say that qualification also changes, and consider a test.
- **N3 (SD-248 is ungated by system).**
  - The repair applies on `/1`-`/3` as well, including derivation of historical empty-W reviews. SD-248 sets no system
    scope, so this conforms.
  - SD-249's operator check (2 entries, no integrated `REVIEW`, no `GATE_DECISION`) bounds the real-ledger effect.
    It did not count transformation reviews. The report should disclose the all-systems reach.
- **N4 (7b-0 consistency: wrong revision).**
  - B12 refuses a REJECT that names a triple which never existed (`REF_TARGET`; my `own-258-no-triple` mutant is
    killed, 2 failures). This follows S-34 C73 A, "check actual gate/target/core references", and GP-2's
    frame-revision probe. The implementation also keeps old real targets valid.
  - The 7b-0 draft's G02 and R4 list wrong subject/scope/revision as ACCEPT-only, and defer frame/revision reference
    checks for REJECT. Its "gate exists" is only the policy declaration.
  - The two products disagree. Reconcile at 7b-0 slice 1's rebind, with the owner (S-34 text) deciding. This is not a
    B12 blocker.
- **N5 (revision-first rule).**
  - `legality.py` l.369-378 still adds `OBLIGATION_REVIEW_OPEN` regardless of outcome (GP check N6). B12's
    `assertNotIn("OBLIGATION_REVIEW_OPEN", …)` is non-discriminating, because salvaged records do not reach legality
    today.
  - The rule is effectively ACCEPT-only on the salvage path. 7b-0 must restrict it to passing outcomes before
    `GATE_DECISION` enters `_ACCEPTED`.
- **N6 (S-34 remainder outside the handoff).** C73 A also asks to reconcile `Support.eligible_gate_decisions`' permissive
  default with Workflow's empty holder set, and to display the missing-holder wait. B12 did neither, and the handoff
  did not ask for it. Route it to 7b-0 or the coordinator.
- **N7 (performance, unmeasured).** For a refused (`REF_TARGET`) REJECT, `historical()` walks every admitted position,
  and every frame of the declared transformation, down to genesis. This is D4-delegated and fixture-only today.
  Measure it, or bound it, before real-ledger activation.
- **SD-255 (no issue).** The false claim is gone from every product surface I searched (source, `api/`, `cli.py`,
  interface and tests). The remaining "Admission classifies" text is in qualification records and an unrelated
  catalogue line. `Operations.open` uses the same renderer. Manual §16.6 still requires classification, which SD-255
  commissions.
- **Confirmed sound:**
  - Only `/4` is affected, through the existing selector `CUTOVER_RULESET`.
  - The L8e pinned test is `/1` and unchanged. Its `/4` twin (`test_r151_twin…`) and the `/1`-`/3` controls are
    present.
  - Valid holder REJECTs keep their veto, the core is retained without a `refs` alias, and an already-retained core
    is reused.
  - An invalid REJECT does not drop an unrelated never-lost finding.
  - F1: `GATE_DECISION` is in neither `_ACCEPTED` nor `_BOUNDARY_KINDS`, and the test refuses both outcomes.
  - The probes for a non-holder (declared list), no core, a nonexistent gate and a wrong revision all refuse.
  - The `NO_ACCEPT_KINDS` facade export is benign.

## Merge report (`codex/b12-repairs` with `codex/7b-i-s23` at `687da9a3`, same base `bc9b8dc7`)

- I trial-merged in a separate clone (`scratchpad/merge`, merge commit `6c256f32`, never pushed).
- The merge was automatic, with **no conflicts**. The two `engine.py` edits are disjoint: salvage versus
  `integration_codes`/the integrating path. `derivation/__init__.py` also merged cleanly.
- s23 also changes `_cutover4_dispatch_fixture.py`, which B12's Native tests use. It adds a `GATES = ()` default and
  leaves `gate_holders` unchanged.
- I ran B12's focused modules (`test_b12_gate_salvage`, `test_gate_lift_f_w2`, `test_briefs`, `test_gate_lift_l8e`,
  `test_fitness`) and s23's (`test_phase_g_7bi_{build_scope,compatibility,consumers,integration,replay}`,
  `test_phase_g_7a_admission`, `test_phase_g_7a_frames`, `test_gate_lift_l7b`, `test_phase_f_step4e`) on the merged
  tree.
- Result: **312 tests, OK (expected failures=4)**, 626 s (`review/merged-focused.txt`). The 4 expected failures are
  s23's own decorated deferred cells, not B12's.

## Executed evidence

Interpreter `/tmp/claude-1000/ssds-runtime-20261115/bin/python`, from `orchestrator/`, `PYTHONPATH=src -B -m
unittest`. I read `/proc/loadavg` before each run.

| Run | Result | Log |
|---|---|---|
| Candidate: `test_b12_gate_salvage` + `test_gate_lift_l8e` | 71 OK | `review/focused-a.txt` |
| Candidate: `test_gate_lift_f_w2` + `test_briefs` + `test_fitness` | 77 OK | `review/focused-b.txt` |
| Probes P1 absent holders, P2 empty holders, P3 SD-248 authorize reach | observations above | `review/probe_claude_b12.log` |
| Reported mutants rerun (copies, env inherits os.environ) | `sd248-undone` 2 failures; `sd255-undone` 1 failure; `sd258-undone` 8 failures + 1 error; `sd258-strict-current` 5 failures: all killed. `noop-248` OK | `review/mutant-*.txt`, `review/mutants-run-part{1,2}.txt` |
| Own mutants | `own-258-no-triple` killed (2); `own-258-no-core-retention` killed (1 error); `own-248-head-not-issue` **survives**; `own-248-item-head-not-at` **survives**; `own-258-strict-absent-holders` **survives** (B1) | `review/mutants-run-part{2,3}.txt` |
| Merged tree | 312 OK (4 expected failures) | `review/merged-focused.txt` |

Resource note: when load passed 16 while two jobs ran, I stopped the mutant runner. The in-flight
`sd258-strict-current` run was interrupted, and I re-ran it alone later. One part-3 launch died with its shell before
producing any output, so I re-ran it in the foreground. Scripts: `review/run_claude_mutants.py`,
`review/probe_claude_b12.py`.

I did not rerun the full suite. The receipt's full run (219 modules, 0 failed) and protocol run (435 OK, skipped=3)
are the implementer's, and I read their tallies only.

## Not examined

- The full SSDS suite on the candidate or on the merged tree.
- Real-ledger contents.
- Performance of `historical()` on long ledgers.
- `Support`/`Workflow` holder reconciliation beyond reading the code.
- Batch 13 / the SD-255 source design.
- Every frame/policy-change trajectory, including holder changes between the gate's existence and the REJECT.
- The implementer's logs beyond their tallies and the report.
- PEM (kept cold: a bounded local repair review).

## Required answers

1. **Material findings:**
   - B1: an unnamed human can veto when `gate_holders` is absent, contrary to S-34 C73 A/SD-258. Shown by probe; no
     test pins the reading.
   - N1-N7 as above.
   - No scientific finding and no Serious Challenge. I launched no agents. My only tools were local git, test runs,
     probes and mutants.
2. **Realized results or gate evidence:** yes. I ran and reviewed realized engineering test results (fixture
   Admission/derivation/renderer runs, probes and mutants). No scientific results and no human-gate evidence.
   - Null envelope, examined: the three diffs and their tests; the owner text (SD-248/255/258/259, S-34 C73/C74, F-W2
     N4, GP-2/N6, the 7b-0 draft R1/R4/G02/G17 and recheck N1r/N2r, Manual §5.10/§8.3/§16.6 passages); probes;
     mutants; the merged tree.
   - Not examined: the "Not examined" list above.
   - Materiality basis: could the change grant or lose a veto, misattribute disagreement ownership, misstate missing
     records, or alter old-system/real-ledger behaviour?
3. **Variants:** I evaluated one candidate (`683d39e4`), plus the superseded `6eb8c255` only as a mutant, and one
   trial merge.
   - Mutant executions, counted separately from probes: 11 = 1 no-op + 4 reported mutants + 5 own mutants, plus 1
     interrupted run of `sd258-strict-current` that I repeated. Probes: 3, one fixture-setup error and fix in P1/P2
     before the observed run.
   - Selection criterion: owner-derived discriminations, not green totals.
   - Data: synthetic signed fixtures only; no held-out data.
   - Lineage: this session only; no delegated or resumed work. The implementer's variant history is theirs and is not
     recounted here.
