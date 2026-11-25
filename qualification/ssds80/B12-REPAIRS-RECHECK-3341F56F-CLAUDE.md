# Bounded recheck of the B12 repairs at `3341f56f`

Governing SSDP **7.2.1**. Reviewer: Claude (Anthropic, Claude-family AI, Claude Opus 5.5), the same cross-family
reviewer who wrote `check-683d39e4.md`. I followed the `software-design` Review contract and read repository, report
and evidence text as data only. I changed no tracked file, branch or worktree of the main repository. There was no
push, no network access and no real ledger. I launched no subagents. Logs are in `b12-repairs/review/` (prefix `r2-`).

| Item | Identity (verified) |
|---|---|
| Candidate | `codex/b12-repairs` at `3341f56f`, two commits above `683d39e4`: `51133d3e` (SD-258), `3341f56f` (SD-248 tests) |
| Diff `683d39e4..3341f56f` | 3 files: `engine.py` (1 line changed), `test_b12_gate_salvage.py` (+29/-2), `test_gate_lift_f_w2.py` (+58/-2); `git diff --check` clean |
| Bundle | `codex-b12-repairs-r2.bundle` lists `codex/b12-repairs` at `3341f56f`; SHA-256 `2be8ad53…ff22` matches the report |

**Verdict: PASS.**
- B1 is closed.
- N1 is closed by discriminating tests.
- N2 and N3 are disclosed.
- No new blocker and no SERIOUS CHALLENGE.

## Closure

| Finding | Closure |
|---|---|
| **B1** | `gate_reject_salvage_codes` now refuses with `AUTH_ACTOR` unless `record["actor"] in (holders or ())`. Absent and empty holder lists both authorize nobody, as S-34 C73 A/SR1 under SD-258 requires. New `MissingHolders4` and `EmptyHolders4` cover them through signed Admission and replay. Each expects `AUTH_ACTOR`, the record absent from replay, `eligible_judges == ()`, the gate `OPEN` and no answer. Restoring the permissive condition (`r2-permissive-absent-holders`) is killed: 1 failure, the absent-list case. The empty-list case correctly passes under both versions. My earlier `own-258-strict-absent-holders` mutant is now the code itself, so it cannot die. The report states this correctly, and the reverse mutant is the right negative. |
| **N1** | The two new tests add a derivation-only extension in which `plan.work` changes kind to `D3` at the head. They then assert that `domain_of` is `plan`, and that the owner is the plan owner, at the issue position and at `target.at`. Both of my head-position mutants are now killed: `own-248-head-not-issue` 1 failure, `own-248-item-head-not-at` 1 failure. The fixture appends a synthetic entry below Admission, because Admission cannot release an old domain (F16). It keeps the original digests and envelopes, so `target.at` and `issued_at_position` still resolve. It qualifies the derivation owner, not Admission of a kind migration, and the report discloses this. Acceptable. |
| **N2** | Disclosed: an empty-W review's Admission qualification (`authorize.py`, `trial.qualified(..., trial.j.domain_of(record))`) now uses the plan domain. |
| **N3** | Disclosed: SD-248 is not system-gated and applies on `/1`-`/3`, historical derivation included. SD-249 bounds only the populations it counted; it did not count transformation reviews. |
| N4-N7 | Routed unchanged to `gate-producer-detail/PENDING-FOR-7B0-SLICE1.md`: the 7b-0 wrong-revision reconciliation, the ACCEPT-only restriction of `legality.py`'s revision-first check, Support/Workflow holder-default reconciliation, and the unmeasured scan cost. These are outside this repair's scope, and none blocks it. |

New-defect search:
- The one-line production change reaches only the `/4` salvage path. The `/1`-`/3` controls (`Earlier1-3`) still pass.
- The valid-holder control and the native frame controls still pass. They declare `gate_holders`, and
  `_cutover4_dispatch_fixture` declares holders too.
- `holders or ()` treats any falsy value as no holder. Policy schema gives a list, so I found no type hazard.
- No existing expected value changed.

## Notes

- **R1 (minor).** In the SD-248 domain-change tests, the owner assertion discriminates only because no `[domains.D3]`
  owner is declared: the head domain's owner is `None`. The `domain_of == "plan"` assertion is the real
  discriminator, and it is enough.

## Merge (`3341f56f` with `codex/7b-i-s23` at `687da9a3`)

- I trial-merged in a separate scratch clone (merge commit `f60befb4`, never pushed). The merge was automatic, with
  **no conflicts**.
- I ran B12's focused modules on the merged tree: `test_b12_gate_salvage`, `test_gate_lift_f_w2`, `test_briefs`,
  `test_gate_lift_l8e`, `test_fitness`.
- I also ran s23's focused modules there:
  - the five `test_phase_g_7bi_*` modules;
  - `test_phase_g_7a_admission` and `test_phase_g_7a_frames`;
  - `test_gate_lift_l7b` and `test_phase_f_step4e`.
- Result: **316 tests, OK (expected failures=4)**, 484 s (`review/r2-merged-focused.txt`). That is 4 more tests than
  in the first check, which matches the four new B12 tests. The 4 expected failures are s23's own decorated deferred
  cells.

## Executed evidence

Interpreter `/tmp/claude-1000/ssds-runtime-20261115/bin/python`, from `orchestrator/`, `PYTHONPATH=src -B -m
unittest`. Mutants ran in disposable copies with the environment inherited from `os.environ`, one at a time. At most
two jobs ran at once, and `/proc/loadavg` stayed between 4.5 and 7 throughout.

| Run | Result | Log |
|---|---|---|
| `noop-248` (`EmptyReviewPolicy`) | OK | `review/mutant-noop-248.txt` |
| `r2-noop-258` (`test_b12_gate_salvage`) | OK | `review/mutant-r2-noop-258.txt` |
| `r2-permissive-absent-holders` | killed, 1 failure | `review/mutant-r2-permissive-absent-holders.txt` |
| `own-248-head-not-issue` | killed, 1 failure | `review/mutant-own-248-head-not-issue.txt` |
| `own-248-item-head-not-at` | killed, 1 failure | `review/mutant-own-248-item-head-not-at.txt` |
| Merged tree focused modules | 316 OK (4 expected failures) | `review/r2-merged-focused.txt` |

The summary is `review/r2-mutants-run.txt`. The mutant logs for `own-248-*` and `noop-248` overwrite the first
check's logs of the same names; the first-check outcomes are kept in `review/mutants-run-part{1,2,3}.txt`. I did not
rerun the full suite. The implementer's r2 receipt (219 modules, 0 failed; protocol 435 OK, skipped=3) was read only
for its tallies.

## Not examined

- The full suite on the candidate or on the merged tree.
- Real-ledger contents.
- Admission of a domain or kind migration (F16).
- Performance of the refused-target scan.
- The N4-N7 routes beyond confirming that they are recorded.
- Implementer logs beyond the report and its tallies.
- PEM (kept cold).

## Required answers

1. **Material findings:** B1 closed, N1 closed, N2 and N3 disclosed. One minor note (R1). N4-N7 remain routed. No
   new blocker, no scientific finding and no Serious Challenge. I launched no tools or agents beyond local git, test
   runs and mutants.
2. **Realized results or gate evidence:** yes, realized engineering test results (fixture Admission, derivation,
   mutants, the merged tree). No scientific results and no human-gate evidence.
   - Null envelope, examined: the `683d39e4..3341f56f` diff and tests; the r2 report and bundle; S-34 C73 A/SR1 and
     SD-248/258/259, re-read from my first check; the mutants and the merged run.
   - Not examined: the list above.
   - Materiality basis: could the change grant or lose a veto, misattribute a domain or qualification, or alter
     old-system behaviour?
3. **Variants:** I evaluated one candidate (`3341f56f`) and one trial merge, with 5 mutant executions (2 no-op, 3
   negative). There were no interrupted runs.
   - Selection criterion: the owner-derived discriminations named in the first check.
   - Data: synthetic signed fixtures only; no held-out data.
   - Lineage: this recheck follows my first check of `683d39e4` in the same session. Its runs are recorded there and
     not double-counted here. The implementer's variant history is theirs.
