(Verbatim record, saved by the Claude subagent recording gate-lift plan revision 219: independent same-family recheck of that repair. Candidate: `8185f955` PASS (notes R1-R5; R1 and R2 then closed by coordinator commit `cada46d9`). Author: Claude family (Anthropic; Opus 5.5 subagent). The body below, trailing blank lines aside, is unchanged from `scratch-l9-2026-11-20/round-218/recheck-f-7bii-r1-claude.md`, retained scratch that is not committed; its file names and relative links refer to that folder.)

Bounded recheck of the SD-264 repair, `claude/f-7bii-r1` `f9f0479a` → `8185f955`. Governing SSDP 7.2.1, `software-design` independent implementation Review. Read-only clone at `/tmp/claude-1000/rechk-f7bii-r1`, HEAD `8185f955` unchanged, clean tree. No commits, no push, no network. `~/.ssds` was not modified (last change 2026-10-19). One test job at a time.

## SERIOUS CHALLENGE
None.

## Blockers
**B1: CLOSED.** I rebuilt Admission's frame from `admission/engine.py` and compared it with `pretrial`.
- **One owner for both routes.** The principal path (R120/R121) and the direct-human path (L8n) both run `_one_request`, so `self._one` is set on both. `framing = self._one.pretrial` is `last`, the records-only trial at `obs`. Admission then calls `integration_frame(candidate, last, obs)`.
- **`pretrial` rebuilds the same inputs:**
  - the same prefix through k-1, resumed from a checkpoint recomputed from the same fold;
  - entry k admitted records-only: `admitted_commit = base_commit` (= `obs`), `integrates` null, `[]` deltas;
  - the committed records, which on ACCEPT equal the records Admission's trial used (`kept` = `passing`).
- **Equal deltas follow.** `Frame` reads only `tree(k)`, `sigma(k)` and X, so `tree(k)` = B_n and `sigma(k)` = `sigma(k-1)` on both sides. `held_carrier` in the pre-trial resolves Y by `integration_target` at B_n, and the deltas come from the same owner (`integration_fields`). Refusals, objects and the trial digest do differ, but nothing in `Frame`, `transformation_of`, `submissions` or `icommit` reads them.
- **R97 admits "X from the entry's own submitting result".** The plan text of R97 (`GATE-LIFT-PLAN.md` line 3081) says "or in entry `n` itself: I12's principal candidate is submitted and integrated in one entry; re-check M2". The code agrees: `submitted[named][1] <= n` and the pool `k <= n`.
- **No genuine mis-derivation found:**
  - Admission's own `/4` trial does not refuse its own output: the genuine one-request and human controls on `/4` fold and integrate.
  - A one-request entry decided records-only has null `integrates`, so it is not compared.
  - A held carrier is tried before a same-entry one, so a held geometry is unaffected.
  - The pre-trial's own fold cannot recurse: its entry has null `integrates` and `[]` deltas, so `integration_effect` returns at once.
- **No missed forgery found.**
  - A deltas-only forgery is caught.
  - Forging `integrates` or `admitted_commit` as well is R97/R116 corruption.
  - A rebase declared in the same entry cannot steer Y, because Y is built from the spec.
  - Native deltas meet the existing refusal.
- **M13 (pretrial without the human pair) is harmless in every geometry, not only the tested one.** The pair is read only by `carrier_for_record`'s consumers (conformance, legality, reports, items). No input to X, Y or `entry_deltas` reads it. The line is fidelity only.

**B2: CLOSED.**
- **Executed:** the first check's mutant, M8 ("skip when recorded deltas are empty" on the held strict check), is killed by `MergeBranch.test_dropped_deltas_on_the_merge_branch` on `/4` ("Undecidable not raised").
- **Coverage now present:**
  - a dropped held merge branch (`integrates = id(X')`), reported on `/1` with recorded `()` and the expected Y deltas, and `Undecidable` at k on `/4`, cold and warm;
  - a genuine merge-branch control on `/1` and `/4`, cold and warm;
  - same-entry drops: one-request on `/1` (reported) and `/4` (`Undecidable`); human carrier on `/3` (reported) and `/4` (`Undecidable`); genuine controls for each.

## New blockers from the delta
None.

## Notes (none blocking)
- **R1. Surviving mutant MA in the new same-entry branch.** MA changes the same-entry strict check to `len(recorded) < len(expected)`, and it passes all 10 tests. Every same-entry forgery drops deltas; none adds or alters one (changed value or `source`), which is the injection direction. The code is a single full-list `!=` against the I8 owner's list, so I treat this as a cheap test gap: add a same-entry `/4` forgery with an extra or altered ordinary delta.
- **R2. The docstring now contradicts SD-264's text.** The new docstring in `carrier_deltas.py` says "a later system needs its own decision". SD-264 (record item 145) says strict "on `ssds-rules/4` and later systems". No system after `/4` exists (`SUPPORTED_SYSTEMS` ends at `/4`), so behaviour is unaffected. Route to the D4 owner: align the text, or gate the strict check on `not in REPORT_ONLY_SYSTEMS`.
- **R3. N2 still holds with `pretrial` added.**
  - `history.checkpoint(k-1)` only serialises the in-memory tables, filtered to positions up to k-1. It writes nothing.
  - The pre-trial is a separate `History` with its own memos. `derive()` and the disk cache are not involved, and `icommit` has no cache.
  - What `pretrial` warms in shared state:
    - content-addressed tree reads;
    - on the human path, `admitted_carrier(main, k)` fills the main history's `_workflows_at[k-1]`. That memo is bounded by position. On `/4` it fills mid-fold, which has precedent: the native paths in `rollback` and `unit_cutover` already build a Workflow or Support mid-fold, and `/4` pops `_submitted` and the other caches after each entry.
  - On `/1`-`/3` the report still runs after the fold.
- **R4. The cache at `ssds-derivation/16` is sufficient.** This delta changes derived values only for forged same-entry `/4` entries. `/16` was introduced by the unaccepted, unpushed `f9f0479a`, so no accepted build wrote a `/16` checkpoint. A scratch `/16` checkpoint written by `f9f0479a` must not be reused.
- **R5. Cost is bounded.** Each same-entry integration pays O(k): one checkpoint serialisation plus resume, plus a one-entry fold.
  - That is the same order as the fold's existing per-entry work and Admission's genesis-fold trial.
  - The aggregate is O(n·m) for a cold `/4` replay, and per fresh-history inspector render on `/1`-`/3`, where m is the number of same-entry integrations. Each history memoises its own report.
  - It does not land on a path that must not pay it. The L10 disclosure and a measurement are owed, together with N3: same-entry entries on the real `/1`-`/3` ledger that older builds admitted are now in the report's scope.
- **Carried, not re-reviewed:** N1's R116 two-outcome question for the trust owner, and N9 (L10 text).

## Executed evidence
Interpreter `/tmp/claude-1000/ssds-runtime-20261115/bin/python -B`, `PYTHONPATH=src`, run serially. Load average was checked before each run (3.2 down to 1.8). Each run used its own `orchestrator/` copy in my scratchpad; the copies are now deleted.
- M0, a no-op identical to `8185f955`: `tests.ssds.test_sd264_ordinary_deltas`, 10 tests OK, 107.8 s.
- M8 (`unit_cutover.py:255`, skip when recorded deltas are empty), against `MergeBranch`: killed, 1 failure on `/4`.
- MA (`unit_cutover.py:275`, `len(recorded) < len(expected)`), against the full module: survived, 10 OK.

## Not examined
- Same-entry merge branch, executed. By reading it is consistent: R97's pool includes position k, and `integration_frame_at` reads the pre-trial's `_submitted`, which contains k.
- One-request integrations on `/2` and `/3`.
- Rebases declared through frame records.
- Neighbouring 7b modules and the full suite. I relied on the author's 657 OK and did not rerun them.
- The real ledger and real cost.
- A key-only or value-only comparison mutant.
- Everything outside B1, B2 and the not-disturbed checks.

## Verdict
**PASS.** B1 and B2 are closed; R1-R5 are notes.

## Answers
1. **Material findings:**
   - B1 and B2 are closed. B2's M8 kill is executed; B1's frame equivalence is read from the code and backed by the author's controls passing in my run.
   - R1: mutant MA survives (the same-entry added or altered direction is not tested).
   - R2: the docstring contradicts SD-264's "and later systems".
   - R3 to R5: no disturbance of the fold, caches or checkpoints; the cache version is sufficient; cost is bounded at O(n·m), with measurement owed for L10.
   - M13 is harmless in every geometry.

   No scientific findings. I launched no agents; the only tools were the test runs listed.
2. **Realized results or gate evidence:** none. I ran synthetic engineering regression tests and mutants on scratch signed fixtures. The forged entries are replay negatives only. Null envelope: no scientific data, observables, uncertainty estimates, real-ledger results or stakeholder decisions. I examined the delta in `carrier_deltas.py`, `unit_cutover.py` and the tests; Admission's one-request and human framing; `History` checkpoint, resume and readback; `Frame` inputs; the text of R97 and SD-264; and the three runs above. The material areas I did not examine are listed under "Not examined".
3. **More than one variant:** no analysis, pipeline, model or parameter variants were selected among. Diagnostic variants only: 3 code copies (no-op M0, mutants M8 and MA), each run once. The criterion was to discriminate B2's named wrong concretization (M8) and the new same-entry branch's direction coverage (MA). The data are the candidate's synthetic test fixtures, and the lineage is this clone of `8185f955` only.
