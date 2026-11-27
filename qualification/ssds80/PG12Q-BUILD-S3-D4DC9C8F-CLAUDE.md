(Saved by the coordinator from the building subagent's final message; content as reported.)

# PG12-Q step 2, slice 3 (Q16): build report (Claude-family D4 builder, governing SSDP 7.2.1)

I built the RP replay harness, all 26 RP trajectories of table §D and the A10 case-24 binding. There is no SERIOUS CHALLENGE and no confirmed product defect. Three trajectories differ from the table's literal values. Each is held as a labeled `expectedFailure` cell in `ReplayFindings`. The group-7 module now has **8** expected failures (5 from earlier slices, 3 new). Nothing under `orchestrator/src/` changed. Every replay comparison and every re-decision was equal.

## The concurrent first attempt (settled)
The "interrupted" first attempt was in fact still running in the same clone. At 10:53 it inserted its own block after mine. When it found my PROGRESS.md it withdrew: it reset `claude/pg12q-build` to 69a30a45 and re-bundled.
- I checked the result before going on. `git diff` showed only my block plus my one import-line change. The branch and the bundle head were both at 69a30a45.
- I used nothing from its block and ignored its commit 16e156aa.
- One effect while both blocks were in the file: its later `rp` definition shadowed mine, which caused KeyErrors in one probe run. They went away once its block was removed.

## Findings (each differing case, observed value, owner)
1. **F-RP63B** (row RP-63b, which the table marks as a hypothesis). Owner: 7b-i, with `admission/checks.py`. The table returns this case to 7b-i rather than repinning it.
   - Table: the second carrier's latched-end refusal is exactly `{OBLIGATION_PREDICATE_UNMET}`.
   - Observed: `{CONFORMANCE_FAILED, OBLIGATION_PREDICATE_UNMET, STRUCT_MODE_MIXED}`. The decision is REJECT and not on merits.
   - The main row asserts the governed part: REJECT, `OBLIGATION_PREDICATE_UNMET` present, not on merits.
   - Cell: `test_gate_lift_l9g_group7::ReplayFindings::test_rp_63b_latched_end_is_obligation_predicate_unmet_alone`.
2. **F-RP73** (row RP-73). Owner: the L9g.2Q detail owner, for the literal.
   - Table: E1 (the result submission changing `s2` from D3 to D2) is REJECT with `SCHEMA_UNSUPPORTED`.
   - Observed: E1 is ACCEPT with reasons `[]`, and the result is admitted. `SCHEMA_UNSUPPORTED` appears only as a finding of the ill-formed frame, on `p` and `s2` ("a kind or domain change needs the old owner's release (Q-F6 (ii))"). That is what the bound 7b-ii geometry t5 test asserts.
   - The SD-111 claim itself holds and is asserted: the frame is ill-formed, `p` is not moved, and modes and membership are unchanged across E1.
   - Cell: `…::ReplayFindings::test_rp_73_domain_change_submission_is_rejected_schema_unsupported`.
3. **F-RP79B** (row RP-79b). Owner: the L9g.2Q detail owner for the literal, with 7b-iii and `checks.py`.
   - Table: the no-record native unit exit is refused with "on_merits True".
   - Observed: the decision's reasons are `(OBLIGATION_PREDICATE_UNMET, STRUCT_MODE_MIXED)`, so `on_merits` of the decision is False.
   - `on_merits({"STRUCT_MODE_MIXED"})` alone is True, which is what the bound t14 test asserts. The main row asserts that, the code itself and that nothing moves.
   - Cell: `…::ReplayFindings::test_rp_79b_no_record_exit_refusal_is_on_merits`.
4. **Hypotheses.** RP-19 L2's premise holds: a D4 `MIGRATE` carrier with no cutover integrates as an ordinary ACCEPT. RP-63b's hypothesis is F-RP63B above.
5. **Test-side construction fixes**, made before any expectation was judged:
   - The genesis is a LIFECYCLE entry from `admit_genesis`, so it is excluded from "every LIFECYCLE entry is a recorded attempt".
   - In RP-79b and RP-79c, `f.ref()` was read before `composed()` had created the integration ref; I now compose first.
   - RP-81.q needs the unit records owner, `ssds.derivation.unit_cutover.records`.
   - L8k's refusal message prints the list with double quotes, so the RP-71.1/72.2 assertion now uses a regex.
6. **Cost.** The Q16 test takes about 11 minutes (659 s); RP-79d alone takes about 240 s. The whole group-7 module now takes 952 s.

## What was built
Everything is in `orchestrator/tests/ssds/test_gate_lift_l9g_group7.py`, slice-3 section.

**Harness**
- `LifecycleRecorder` / `LifecycleAttempt`: a pass-through spy on `Admission.admit_lifecycle`. It records the record, signature, obs, head position and commit, and composition, plus the outcome: admitted position, `EntryInvalid` message, or other exception.
- Requests are recorded by L9d's `Recorder`, imported, not copied.
- `ReplayingLifecycle(l9d.Replaying)`: `held_head` (inherited) and `chain` both return the recorded prefix; `commit` raises `Captured`.
- `Run.replay`:
  - re-decides every ADMISSION entry through `l9d.WholeLedgerReplay.replay_admissions`, which includes build-entry check 8;
  - re-decides every lifecycle attempt at its own head: an admitted one must give the whole entry (except `incarnation_id`), its objects and its retained parents; a refused one must give the identical message;
  - requires every non-genesis LIFECYCLE entry to be a recorded admitted attempt, and the count of refused attempts to be as stated;
  - compares `rp(h, n)` at every position across a cold history, a history resumed from `cold.checkpoint(P)` at every named prefix and at every attempt position, and a second cold history, calling `discard_caches()` before each.
- `rp` projects per subject: mode, tenure, run, ACC and witness binds; then membership, `integrated`, the 7a `normalized` obligations, and per item (iterations, pending task, candidate_end).

**Trajectories** are in `Replay::test_group7_and_a10_replay_receipts`, one `subTest(trajectory=…)` per row, in table order, with the count of 26 asserted. Builder functions are `rp_*`:
- RP-19 (L1-L4)
- RP-63a, RP-63b, RP-61b, RP-61a/c ((a) agent and non-holder; (c) D4/D3 and D3/D2, with L1 and L3 covered by RP-19)
- RP-f03
- RP-f22 (T18's sequence plus e1's fresh request and its re-signed record)
- RP-362 (GATE obligation equal from scratch, at every checkpoint, and with an empty, contradictory or unreadable journal on another home; `reissues` asserted empty)
- RP-62, RP-63.1, RP-63.2, RP-63.3
- RP-71.2-U, RP-71.2-L, RP-72, RP-71.1/72.2 (L8kTokens' own two methods used as builders)
- RP-73
- RP-76 (membership asserted at every position)
- RP-79a, RP-79b, RP-79c (the KEY_LIFECYCLE compromise is a recorded lifecycle input), RP-79d
- RP-81.1-3, RP-81.q, RP-81.s, RP-81.d (asserts no trial of the integration frame)

**A10 binding:** `a10_case24` with the literals `A10_CASE24` and `A10_BY_CASE`, transcribed from `Q16-A10-CASE24.md`. It checks the following against L9d's `REPLAYED` and the generated `WholeLedgerReplay` tests:
- the count is 82 and the order matches;
- each builder's exact generated name, module, class, method, kwargs and label match;
- the by-case index matches;
- cases 1-13 and 15-23 each have at least one builder, and case 14 has none.

**Blocked or unexecuted legs stay blocked, with no negative folded in:**
- the AB2 positive gate decision;
- the Dispatcher reissue (UNEXECUTED; the real path issues none);
- the SD-111 positive move;
- the RQ-3 LEGACY-era own witness (SQ17) and a D1/D2 second cutover (SQ16/AB2);
- D1/D2 exits (SQ15/AB2);
- the /3 U→L pair (UNEXECUTED).

## Commits and bundle
All commits are on `claude/pg12q-build`, authored `hjin98 <86921078+hjin98@users.noreply.github.com>` with the Claude trailer. Each was bundled immediately.
- `50d3a125`: harness, RP-63a, the F-COND rows, F-RP63B
- `cb425db0`: RP-19, RP-61a/c, RP-f03
- `319243da`: the F-NU rows
- `d4dc9c8f`: RP-f22, RP-362, RP-72, RP-71.1/72.2, RP-73, RP-79a-d, the A10 binding, F-RP79B, F-RP73

Bundle: `/home/samjin/agent-skills/scientific-software-development-system/scratch-l9-2026-11-20/l9g-account/claude-pg12q-build.bundle` (range `594cb7db..claude/pg12q-build`, head d4dc9c8f, sha256 5589ee83…41e7), verified okay.

Clone: `/tmp/claude-1000/-home-samjin-agent-skills-scientific-software-development-system/b40e5782-cd76-4a02-a1d4-96922b498644/scratchpad/pg12q-s3`.

## Mutants
Run serially, each in its own copy. Results are in `mutants/SUMMARY.tsv`.
- **M0 (no-op comment in `history.py`):** survives on RP-63a, RP-63.2 and RP-76.
- **M1 (stale restored modes):** `History._resume` reads every restored position's modes from the first table entry. RP-63.2 kills it at checkpoint 9 (resumed LEGACY versus cold NATIVE). RP-63a and RP-76 pass under it as expected, since neither changes the mode table.
- **M2 (harness mutant: lifecycle re-decided at the later head):** killed by RP-63a and RP-81.s, which refuse "verifying approval" where the recorded outcome differs.
- **A10 negative control:** with two builders swapped, sub-test failures are recorded; with one dropped, the count assertion fails.

## Checks
- **Regression:** 7 modules all OK, at most 3 jobs (`regression/SUMMARY.tsv`). The group-7 module ran 83 tests (8 expected failures); `test_gate_lift_l9d_replay` and the 7a and 7b-i to 7b-iv replay modules all passed. No fixture module was touched.
- **Integrity** (`integrity.txt`): `git diff --check 594cb7db..HEAD` is clean, and the src tree is bff77a6a at both ends. The only changed file is the group-7 module. The only deleted line is `from dataclasses import replace`, which became `from dataclasses import dataclass, replace`.
- **Load:** stayed under 4 during my jobs. At 11:40, after all my jobs had finished, the load average read 26.5 from something not mine; I launched nothing after that.

## Evidence
Directory: `/home/samjin/agent-skills/scientific-software-development-system/scratch-l9-2026-11-20/l9g-account/pg12q-evidence/s3/`
- `PROGRESS.md`
- `replay-run-1.log` (the Q16 test plus the finding cells, OK with 3 expected failures)
- `findings.log` (why each cell fails)
- `mutants/`, `mutants-run.log`
- `regression/`
- `integrity.txt`
- `a10-negative-control.log`
- `tools/` (`one.py`, `pg12q_s3_mutants.py`, `pg12q_regress.sh`, `p_findings.py`, `a10neg.py`, the module list)

## Deviations
- Build-entry check 8 is applied to ADMISSION re-decision (inherited from L9d) but not to lifecycle re-decision; the table does not require it there.
- RP-61a/c (c) refers to RP-19's L1 and L3 instead of rebuilding them.
- In RP-362 the GATE obligation's values are asserted as present and equal, not as literals, because the table gives no literal values.
- Each finding cell rebuilds its trajectory without the replay. The F-RP79B cell omits the refused SCHEMA_RECORD attempt, which appends nothing.

## Not done
- No full suite, as required.
- No independent review of this slice.

## Required answers
1. **Material findings:** F-RP63B, F-RP73 and F-RP79B (table literals differ from the real owners; the governed claims hold), and the cost of the Q16 test. No SERIOUS CHALLENGE and no product defect. I launched no agents. My tools were my own probes, mutant runs and regression runs.
2. **Realized results / gate evidence:** I produced and ran test results that are qualification evidence for the PG12-Q step-2 Q16 receipt. This is not a scientific result and not a gate decision.
   - Examined: the 26 trajectories on scratch signed ledgers; every recorded ADMISSION request and lifecycle attempt in them; derivation replay at every position; the A10 binding against L9d's module; the 7 affected modules.
   - Not examined: real ledgers; the full suite; the blocked and unexecuted legs listed above; check 8 on lifecycle re-decision; element completeness of each A10 builder (stays with L9d slices 4-6); product source beyond the cited owners; G2/G3/G4.
3. **Variants:** none of analysis, pipeline, preprocessing, model or parameter kind, and no held-out data.
   - Changes after seeing results were test-side only: the four construction fixes above, recasting the three differing rows as finding cells, and reordering the trajectories to table order. No expected literal was changed to match an observation; each difference is held in its cell.
   - Mutants: 3 runs (M0, M1, M2), each run once, plus the A10 negative control.
   - Lineage: one builder (this second attempt), started at 69a30a45. The first attempt's block was not used. Its record is in the coordinator's note and the PROGRESS note.
