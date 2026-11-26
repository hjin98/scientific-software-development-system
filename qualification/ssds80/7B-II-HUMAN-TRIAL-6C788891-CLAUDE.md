# F-7BII-HUMAN-TRIAL-1: Claude D4 repair report (governing SSDP 7.2.1)

(Saved by the coordinator from the repairing subagent's final message; content as reported.)

## Serious Challenges and blockers
None. 7b-ii-R8 already requires extending 7b-i-R8's real request-trial suppression and tracing all callers, including
human/principal paths; only the code was wrong (D4).

## Finding beyond the handoff: the 7b-i analogue also crashed
Baseline 992b6f5f, a human-signed integrating request for another actor's pending native carrier:
- 7b-ii, no record: `Undecidable: unsupported native unit integration ... ENACTMENT_MISSING`.
- 7b-ii, record but conditions 1-3 unmet: same, `ENACTMENT_CUTOVER,ENACTMENT_RELEASE`.
- 7b-ii, record and acceptance, no release: same, `ENACTMENT_RELEASE`.
- 7b-i, subject cutover missing condition 1: `Undecidable: unsupported cutover integration ... ENACTMENT_CUTOVER missing [('s1', (1,))]`.
- Qualified 7b-ii and 7b-i controls: clean `REJECT ('AUTH_ENVELOPE',)`.
The 7b-iii native exit was already guarded; whole-subject rollback acts at its own lifecycle position (no carrier), so
the trial cannot fold it. The three History fold owners on /4 are the `integration_effect` functions in `cutover`,
`unit_cutover` and `rollback`; there are no others.

## Repair (commit 6c788891 on `claude/7b-ii-human-trial`)
Owner `Admission.validate`'s request-trial suppression, read against History's /4 fold owners' predicates (7b-i-R8/R9,
7b-ii-R8/R9, 7b-iii-R7/R8; Manual §19.5, §8.3).
- One shared rule `refused_native_effect(head, frame)` in `orchestrator/src/ssds/admission/engine.py`, true when
  `any(q.missing for q in cutover_conditions(head, frame))`, or `unit_cutover_codes(head, frame)` is non-empty, or both
  `rollback_exits(frame)` and `unit_rollback_codes(head, frame)` are non-empty: the predicates the three
  `integration_effect` owners raise on, on the same held prefix and exact final Y. The exit term keeps the 7b-iii guard's
  predicate.
- It replaces (not duplicates) the 7b-iii exit-only guard; still gated to `/4` (`CUTOVER_RULESET`); when it fires,
  `change = None`.
- Second change, after seeing results: once suppressed, human-path requests returned `('AUTH_ENVELOPE',
  'OBLIGATION_PREDICATE_UNMET')`; the second code came from testing the integration claim's discharge on a trial that
  never integrated. Per the existing comment ("A suppressed integration has no post-integration discharge predicate to
  test"), `refused_effect` added to `cutover_wait`. Every human-path variant now returns exactly `('AUTH_ENVELOPE',)`, as
  the qualified control. On the producing path whenever the rule fires, `native_wait`, `ENACTMENT_CUTOVER`/
  `ENACTMENT_RELEASE` or `target_refused` already held, so nothing changes there; both codes non-merit, no budget change.
- Older reason-based suppression clauses kept (they also serve /3 L8k `ENACTMENT_MISSING` with `inherits_modes` and the
  merits paths). No cache bump (no derivation changed). Cost about 0.012 s per admit of about 0.7 s.

## Tests
- 7b-ii: `test_phase_g_7bii_integration.py::test_f_7bii_human_trial_1_human_request_never_trials_a_refused_entry`, real
  signed, the three waits plus a qualified control: exactly `('REJECT', ('AUTH_ENVELOPE',))`, no exception; no integration
  frame reaches `Admission.trial`; exactly one REJECT entry with integrates null; the never-lost human note admitted;
  head, ref, s2 tenure, pending task, iterations and budget unchanged; `p` stays in s1. Ordinary-path control: the
  producing-bound request still returns its effect-dependent wait; the qualified case reaches the trial, is refused
  identically on the human path, then integrates.
- 7b-i: `test_phase_g_7bi_integration.py::test_f_7bii_human_trial_1_human_request_never_trials_a_refused_subject_cutover`,
  same checks for missing condition 1, missing condition 3 and a qualified control; s1 stays LEGACY with its tenure; the
  producing request keeps `ENACTMENT_CUTOVER`.
- 7b-iii T16 now pins exactly `('REJECT', ('AUTH_ENVELOPE',))`; its "frames == {None}" check became "no non-None frame
  reached the trial" (no trial runs at all now).
- 7b-ii T17 and 7b-i T18 salvage controls unchanged and green. Helpers `human_integrating_request`,
  `observed_human_refusal` in `tests/ssds/_cutover_fixture.py`.

## Mutants
Unmutated control passes all three pinning tests. M1 guard removed: kills all three (`Undecidable`). M2 subject-cutover
term removed: kills only 7b-i. M3 unit-entry term removed: kills only 7b-ii. M4 exit term removed: kills only T16. M5
trial suppressed but discharge still tested: kills all three (extra `OBLIGATION_PREDICATE_UNMET`). A first attempt was
invalid (SSDS home fell inside the repository); discarded, log kept.

## Evidence (`scratch-l9-2026-11-20/7b-ii-human-trial/`; commands `evidence/commands.txt`, `evidence/SHA256SUMS`)
- Bundle `claude-7b-ii-human-trial.bundle`, range 992b6f5f..claude/7b-ii-human-trial, head 6c788891.
- Probes `evidence/probes/`: baseline raised in all 4 unmet variants; after repair all `REJECT ('AUTH_ENVELOPE',)`;
  `guard-cost.log`.
- The 7b-iii recheck's `inherited_probe.py` on 6c788891 now fails with "Undecidable not raised"
  (`probes/inherited-observer-6c788891.log`).
- Mutants `evidence/mutants/run_mutants.py`, `mutants.log`, `mutants-attempt1-invalid-env.log`.
- Affected regression 30/30 modules OK, 2 workers (7b-i/7b-ii/7b-iii, admission, L8k, L8l/L8m admission,
  trial-extension; expected failures unchanged): `evidence/affected/run-6c788891/tally.txt`.
- Full suite once, `SSDS_JOBS=3`, load ~4.8 at start: **240 files, 0 failed**, 2558 s (`evidence/full-suite-6c788891.txt`).

## Deviations
- "Nothing appended": the ordinary AUTH_ENVELOPE refusal records one REJECT entry (integrates null, only the never-lost
  record admitted), exactly as the qualified control; pinned that, unchanged. Reviewer to confirm the reading.
- The `cutover_wait`/discharge change goes beyond the strict guard; disclosed, pinned by M5.

## Not done
- Records-only adoption (absorption) frames with a native effect not probed: the rule evaluates on adoption frames, but
  History's owners refuse such adoptions unconditionally, so that path is outside this repair; the old exit guard's
  incidental coverage of adoption exits is kept.
- No test for a stale native entry record with no crossing left (REF_TARGET-only); covered by the predicate only.
- No main-repository commit, push, network or real ledger; no Manual, catalogue, register, workplan, model, PEM,
  protocol-source or release-state edits.

## Required answers
1. Material findings: defect reproduced on 992b6f5f in all three 7b-ii waits; the 7b-i subject-cutover analogue also
   raised `Undecidable`; both repaired by one shared rule; the suppressed path's spurious `OBLIGATION_PREDICATE_UNMET`
   removed (pre-existing T16 had it, asserting only `assertIn`). No agents launched.
2. Realized results / gate evidence: software tests and probes only; no scientific results or gate evidence. Examined:
   Admission human and producing-bound paths on /4 fixtures (7b-i subject cutover, 7b-ii unit entry, 7b-iii unit exit)
   and the full suite. Not examined: adoption frames with native effects, the REF_TARGET-only entry case, principal
   one-request variants beyond T16/T17, real ledger, live runs.
3. Variants: 2 sequential code variants ((a) guard alone; (b) guard plus refused effect treated as suppressed
   integration, after seeing (a)'s extra code); criterion: the expected ordinary-owner refusal and the existing in-code
   rule; data: fixture probes. 1 test fix (T16 frames assertion after it failed under (b)). 5 mutants plus control.
   Lineage: one commit 6c788891 on 992b6f5f.
