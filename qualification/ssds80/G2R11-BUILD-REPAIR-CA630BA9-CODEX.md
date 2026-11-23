# G2 revision 11 bounded D4 repair at `ca630ba9`

**Ready for the same Claude-family reviewer's recheck; no acceptance or integration claimed.**
B1 is reproduced and repaired. No new `SERIOUS CHALLENGE`. The inherited SC-F1 interim (SD-223),
SD-243's three adverse stopped members, N3 and N6, and N1's retained-unit rebase strand remain disclosed below.

Governing SSDP **7.2.1**. Implementer: Codex, GPT family, this session. The task labels the implementer
`gpt-6.1-sol`; this session's exact model identity cannot be certified or switched, so that identity is **not claimed**.
No sub-agents were launched. This is implementation evidence, not independent Review.

## Candidate, authority and custody

- Clone `/tmp/codex-g2r11`, branch `codex/g2r11-repair`, clean worktree.
- Input build `2e3fb27ad07a60b2346ec0be5c6c464752d41ce9`; baseline
  `5ce7068e4623fc7f99b624c466c4c618d1b02d50`.
- One repair commit: `ca630ba99e4ecaa62671ad2e5fd4c1605496e3db` — Repair G2r11 item-level challenge waits and narrow review policy.
  The bundle includes the ten inherited build commits plus this repair.
- Bundle [codex-g2r11-r1.bundle](codex-g2r11-r1.bundle), range
  `5ce7068e..codex/g2r11-repair`, created immediately after the commit, verified with `git bundle verify`.
  SHA-256 `c957980bf409a4e69ca123619cad68bb7c7885b99252b37911c6dca50e6781cf`.
- Exact authority blobs and release-state binding: [bindings.json](repair/bindings.json).
  Owners: accepted revision-11 register batch-11 preamble and rows **1, 2(a), 3**;
  SD-241–SD-247, stakeholder record item 143; S-30 definitions and invariants (i)–(v);
  Manual blob `38f75696a94a3eb8565fccb3f09f2eba6bbc09c9`, catalogue
  `90bf3eae031966bc7f2324082428ef33c381fd46`, integration design
  `c05e3980c0594c2bc6d04a3e600d8f661c1c8582`. `review_x_gl` design `interim` is design-oracle
  evidence only; no model is imported by production. Root release state independently resolves 7.2.1;
  no branch-name/version inference establishes authority.
- Writes in the original repository are confined to this authorized scratch deliverable directory; development
  scripts and mutant copies used isolated `/tmp` paths. No push,
  external network operation, real-ledger access, or message to another reviewer was performed.

## Findings and disposition

| Finding | Disposition and real owner |
|---|---|
| **B1** | **Repaired.** `Workflow._item_level_revalidations` now suppresses recovery while another acting, unsuperseded, passing, independent, covering review on the target has no loss apart from an open challenge; revocation, veto, supersession, or an independently failed basis/context does not suppress. S-30(ii), row 2(a), SD-242. |
| **N1 / A4** | **Applied.** A real derivation/Admission-helper test declares clean rebase X′ and verifies unchanged W, coverage and `review_minimum_codes`, including frame-X′ reviews with the same basis. `History.rebased` returns id(X), not X′. No coverage-owner change was needed. |
| **N2 / M5** | **Restored.** F-W1's direct item/part review-term counterfactual is now a pre-C partial-basis integration trial containing the rejected review. It reads retained W and requires `predicate_terms["review"] == 0`, independently of C. SD-244/SD-46, Manual §5.10(b). |
| **N3** | **Disclosed, unchanged.** `select_judge` still has no production caller. Its tests qualify the real selector and signed histories that use its choice, not automatic selection by `serve`/`issue` or a human-held end-to-end issuance route. |
| **N4** | **Narrowed.** HUMAN selection is restricted to the post-revocation work-review preference returned by `revoked_reviews`. Without revocation, pre-build selection is restored. With revocation, select another eligible human when available, the same human when necessary, and retain the original eligible set if there are no humans. This last fallback follows SD-245's “any eligible judge” and prevents selector-only waiting while readiness is READY. Eligibility/readiness are unchanged. |
| **N5** | **Narrowed.** The moved-read carry applies only to REVALIDATE of transformation/ITEM reviews, rows 1/2(a). Transformation reviews use their frame Support; ITEM reviews use their target/head support. ACCEPT/GATE/PLAN_ACCEPT and TASK_RESULT receive no added “review” carry. Actual stale and frame-only TASK_RESULT fixtures and an ACCEPTANCE fixture pin the exclusion; review positives remain. |
| **N6** | **Disclosed, unchanged.** Row 1 can still derive a recovery for a stale/revoked non-independent PASS. It cannot answer/discharge, predates this build, and remains outside this repair. |
| **N7** | **Retained.** Candidate-frame supersession, head-status revocation and principal O1 behavior are unchanged; full regression and the inherited candidate-frame mutant discriminate them. |
| **N8** | **Retained.** C's scope, adverse exemption, admission-time minimum, shared coverage consumers and monotone answering are unchanged; inherited mutants rerun. |
| **N9** | **Retained.** Completing-route tests and the three explicit SD-243 expected failures remain. N2's previously omitted assertion deletion is corrected in the change table below. |

B1's signed reproduction before repair is retained at [b1-before-owner.log](repair/evidence/b1-before-owner.log):
revoked r1 → REVALIDATE(r1) → r3 → BLOCKED r3 → READY REVALIDATE(r1) → accepted fourth review,
with both item and item-level REVIEW DISCHARGED while r3 remains BLOCKED. The repaired histories stop at
ADJUDICATE instead. An open challenge with a separately stale basis, or on a superseded sibling, suppresses nothing.

**N1's unbuilt strand:** if a retained, non-own unit of W moves in B′, W can retain X's base revision while
frame X′ reads the new revision, leaving no frame-X′ review both current and covering. This is the reviewer's
pre-existing F-W1 strand, disclosed rather than built or qualified here. The clean-rebase test does not cover it.

## Changes, expected values and tests

Production delta is limited to `orchestrator/src/ssds/derivation/workflow.py::_item_level_revalidations`,
`orchestrator/src/ssds/dispatcher/schedule.py::select_judge`, and
`orchestrator/src/ssds/derivation/briefing.py::Briefing.carried`. These implement the sibling short-circuit,
scoped preference/fallback and scoped moved-read carry. No new state, obligation kind or semantic wrapper.

| Surface | Before / after and governing owner |
|---|---|
| B1 signed history | The reproduced READY bypass is now absent; item and REVIEW stay OPEN with ADJUDICATE derived. S-30(ii), row 2(a). This is a new regression test, not relaxation of an existing oracle. |
| F-W1 original `else:` branch | The build removed the direct partial/empty retained-basis item-consumer assertion when C began rejecting those reviews; the original build report omitted that deletion. Restored as a pre-C trial **before** the covering replacement, with review term F (0), item OPEN, explicit retained W. SD-244/SD-46. The ordinary C refusal and successful covering integration assertions remain. |
| Selector HUMAN, no revocation | Fresh eligible agent is selected as before the build; broad human-only filtering is removed. SD-245 applies only after revocation. Added scoped boundary test; no old expected literal changed. |
| Selector HUMAN, revoked, no humans eligible | Falls back to the eligible fresh agent instead of None; another/same human remains preferred when eligible. SD-245's unchanged eligibility, fallback and no-new-wait requirement. Added boundary test. |
| Non-review brief carry | No added “revalidated review's moved read” for ACCEPTANCE/TASK_RESULT. Rows 1/2(a) scope; positive review carries preserved. Added tests. |
| Clean rebase | Old and new frame reviews retain the same W/coverage/minimum-code values. Row 3 invariant (v), L4b mapping and Manual §5.10(b). Added test. |

No expected literal or expectedFailure decorator in an existing test was changed by this repair.
The inherited build's other expected-value changes remain recorded in
[the build report's table](CODEX-G2R11-BUILD.md#existing-expected-values-changed-complete-list), corrected by the N2
removal/restoration disclosure above.

Added tests:

- `test_gate_lift_g2r11_repair.ItemLevelWait`: six signed-Admission histories — BLOCKED and PROVISIONAL
  reviewer siblings; each human-unbound twin; independently stale sibling; superseded BLOCKED sibling.
  The latter controls complete recovery through signed Admission.
- `SelectorScope`: three real-selector tests with controlled eligibility/revoked inputs below the owner:
  no-revocation behavior, another-human preference, no-human eligible fallback. They do not claim production issuance.
- `BriefScope`: four real-derivation/brief tests — stale TASK_RESULT exclusion, frame-only TASK_RESULT exclusion,
  transformation-review positive using frame Support, ACCEPTANCE exclusion. Existing signed ITEM moved-read test retained.
- `test_gate_lift_g2r11_rebase.CleanRebase`: one real derivation/Admission-helper case, covering and coverless reviews
  before and after a declared clean rebase, plus frame-X′ reviews and identical W. Scenario history, not signed Admission.
- Existing F-W1 empty/partial redispatch cases now directly assert the pre-C retained-W part-consumer trial.

## Executed evidence

All final evidence applies to `ca630ba99e4ecaa62671ad2e5fd4c1605496e3db`; the candidate clone stayed unchanged after its commit.
SSDS interpreter `/tmp/claude-1000/ssds-runtime-20261115/bin/python`, `PYTHONPATH=src`, from `orchestrator/`.
No mutant overlapped a full suite. `/proc/loadavg` was checked before heavy launches; full driver limits workers to
2, falling to 1 above one-minute load 24; mutants run serially and inherit `os.environ`.

| Check | Result | Output |
|---|---|---|
| New focused repair/rebase tests | 14 passed | [repair-focused-final.log](repair/evidence/repair-focused-final.log) |
| Full SSDS, unittest per `test_*.py` module | **207 modules, 4065 selected tests, 0 unexpected failures/errors; 3 expected failures, 10 skips** | [tally](repair/evidence/full/tally.json), [module results](repair/evidence/full/results.json), [per-module logs](repair/evidence/full/summary.txt) |
| Protocol, `python3 -B -m unittest discover -s tests` | 435 tests, OK, 3 inherited skips | [protocol.log](repair/evidence/protocol.log) |
| Models, `/home/samjin/miniconda3/bin/python -B -I run_models.py --seeds` | OK; seeds OK; S-30 56 cases, 44 settled / 12 proposed, zero misses | [models.log](repair/evidence/models.log) |
| Mutants | 18 variants, 28 selected test executions: no-op survives, all 17 faulty variants killed | [results](repair/evidence/mutants/results.json), table below |
| `git diff --check 5ce7068e..HEAD`; protected-surface diff; bundle verification | PASS | [static.log](repair/evidence/static.log) |
| Project-memory schema | Schema 1 valid, 5 families, 0 notices | [pem-validation-system.log](repair/evidence/pem-validation-system.log), [HAS](repair/HAS.yaml) |

The full driver uses the prescribed helper's same module selection and unittest commands while preserving per-module
output and counts; it dynamically enforces the tighter repair worker limit. It replaces the helper's suppressed-output
summary only for evidence retention, not the selected tests. Drivers and exact mutant patches are retained in
[run-full.py](repair/run-full.py) and [run-mutants.py](repair/run-mutants.py).

| Variant | Result | Output |
|---|---|---|
| `noop` | SURVIVED | [noop.log](repair/evidence/mutants/noop.log) |
| `revoked_not_loss` | KILLED | [revoked_not_loss.log](repair/evidence/mutants/revoked_not_loss.log) |
| `revoked_suppresses` | KILLED | [revoked_suppresses.log](repair/evidence/mutants/revoked_suppresses.log) |
| `blocked_does_not_suppress` | KILLED | [blocked_does_not_suppress.log](repair/evidence/mutants/blocked_does_not_suppress.log) |
| `superseded_suppresses` | KILLED | [superseded_suppresses.log](repair/evidence/mutants/superseded_suppresses.log) |
| `c_delta_only` | KILLED | [c_delta_only.log](repair/evidence/mutants/c_delta_only.log) |
| `c_refuses_adverse` | KILLED | [c_refuses_adverse.log](repair/evidence/mutants/c_refuses_adverse.log) |
| `c_head_frame` | KILLED | [c_head_frame.log](repair/evidence/mutants/c_head_frame.log) |
| `item_level_superseded_answer` | KILLED | [item_level_superseded_answer.log](repair/evidence/mutants/item_level_superseded_answer.log) |
| `item_predicate_omits_minimum` | KILLED | [item_predicate_omits_minimum.log](repair/evidence/mutants/item_predicate_omits_minimum.log) |
| `dispatcher_ignores_preference` | KILLED | [dispatcher_ignores_preference.log](repair/evidence/mutants/dispatcher_ignores_preference.log) |
| `dispatcher_excludes` | KILLED | [dispatcher_excludes.log](repair/evidence/mutants/dispatcher_excludes.log) |
| `item_level_suppression_removed` | KILLED | [item_level_suppression_removed.log](repair/evidence/mutants/item_level_suppression_removed.log) |
| `part_consumer_delta_only_M5` | KILLED | [part_consumer_delta_only_M5.log](repair/evidence/mutants/part_consumer_delta_only_M5.log) |
| `dispatcher_unscoped_human_filter` | KILLED | [dispatcher_unscoped_human_filter.log](repair/evidence/mutants/dispatcher_unscoped_human_filter.log) |
| `dispatcher_no_eligible_fallback` | KILLED | [dispatcher_no_eligible_fallback.log](repair/evidence/mutants/dispatcher_no_eligible_fallback.log) |
| `brief_unscoped_moved_read` | KILLED | [brief_unscoped_moved_read.log](repair/evidence/mutants/brief_unscoped_moved_read.log) |
| `head_frame_supersession` | KILLED | [head_frame_supersession.log](repair/evidence/mutants/head_frame_supersession.log) |

Every kill was inspected ([assessment](repair/evidence/mutant-assessment.json)) for an actual semantic assertion/required-route failure; import, syntax, missing file,
permission or environment errors are not counted as kills. Exact patches, candidate and source hashes, test names,
load at launch and durations are in the mutant results. [SHA-256 manifest](repair/sha256-manifest.json) binds the
retained evidence, scripts and bundle.

Intermediate failures remain visible: initial probe copy used the wrong relative directory (import/setup failure,
not B1 evidence); two PROVISIONAL fixtures incorrectly used a nonblocking challenge (CLEAR under §5.3), corrected
to a blocking challenge with an override permitting no REVIEW continuation; the initial rebase assertion indexed
`rebased` as a tuple although it returns the original id string, corrected against `History.rebased`'s owner.
`notes-focused.log` otherwise passed all six F-W1 cases. The first PEM validation attempt used miniconda without
PyYAML; system python3 validated it without installing anything. These failures were not accepted as mutant kills
or converted into product behavior.

## Boundaries, memory and required answers

**Not done:** no Manual/catalogue/workplan/design-model/PEM/release-state edits; no `source/`, `dist/`, frozen resources or
Core snapshot changes; no REREVIEW/adverse-row-2(b) build; no N3 consumer wiring, N6 behavior change or retained-unit
moved-rebase repair; no production activation, cutover, live-ledger/operator SD-234 check, G2 exit, stakeholder acceptance,
or independent recheck. The three expected failures remain SD-243's deferred adverse completion assertions; the
ordinary fail-closed premises pass. The ten inherited SSDS opt-in skips remain unexecuted. Independent Claude-family
recheck is the next review step, not claimed completed here. The inherited SC-F1 interim (SD-223) is unchanged and
not broadly requalified. Protocol-source/package generation and Core changes are absent; no new package or Core
qualification is claimed by this bounded SSDS repair.

PEM activation was limited to the explicitly memory-bound workplan. Independently verified base
`af0455753e20ee54a969c844872e29e270007211` is on project-designated main (current local main at intake
`af02a1ac6236e51e99fec3b981f88c0fa3317699`); memory blob `1561797125622f355f84eb27319f87e8fa4227d9`
is identical in the clone, with no same-branch overlay. Schema validated; all five canonical family metadata sections
were considered, not just the summary or warm entries. DS-001 applies to evidence limits; PC-001, SP-001, SP-002,
FF-001 are outside this bounded mutation scope, with reasons in HAS. Coverage is PARTIAL, not absence evidence.
Closeout learning assessment: this is an unaccepted bounded D4 repair, not an independently accepted recurrence or
new general capability; no permanent memory update is warranted or authorized. No lifecycle plan was closed or archived.

1. **Material findings:** B1 is a reproduced D4 defect and repaired; N2 is a restored discriminator; N4/N5 are narrowed
   scope departures. N1 clean-rebase invariance is confirmed. N3/N6 and the named strand remain limits. No new Serious
   Challenge or scientific finding. Findings and trial failures are retained in this authorized report/evidence home.
2. **Realized results / gate evidence and null envelope:** software qualification evidence for this bounded D4 repair
   and review preparation only, no scientific realized results or G2/production gate acceptance. Examined: signed scratch
   Admission, item-level recovery/discharge, actual retained-W part consumer, real selector, real brief derivation,
   clean-rebase coverage and minimum helper, full SSDS/protocol regressions, inherited models and 18 mutant realizations.
   Materiality criterion: prevent false item discharge around a pending challenge while preserving accepted recovery,
   shared coverage and task scope. Not examined: real ledger, operator check, production issuance of the selector,
   concurrency/crash/scale qualification, LEDGER_LOSS/REQUALIFY, retained-unit-moved rebase, provisional-inside-continuation semantics beyond
   inherited tests, deferred adverse completion, inherited opt-in checks, scientific D1/D2 validity or empirical SSDP
   effectiveness. No D1/D2 scientific authority supports a consequential scientific judgment here; no scientific
   tension-search claim. No scientific-result retention change; N5 narrows the brief projection as listed above, without changing ledger retention. Synthetic realized evidence is retained as agent reports.
3. **Variants and lineage:** three known production configurations were evaluated this session: inherited `2e3fb27a`
   in the B1 reproduction; B1-only during the initial focused run; and the final combined B1 + N4/N5 repair.
   This is a known lower bound, not an exhaustive count of transient file-write interleavings. Test construction was revised after failures: one initial PROVISIONAL construction corrected
   for both twins, and one rebase-return-shape correction; the wrong copy path was an execution/setup error. Fourteen
   added tests exercise synthetic histories/boundaries, with two restored retained-W counterfactuals in existing tests.
   Eighteen local mutant variants include one no-op and 17 faults, selected by the handoff and owner-boundary risks
   before execution; reruns are overlapping evidence, not new independent variants. Twelve source-variant kinds
   were inherited from the build batch, plus six additions (B1, M5, two selector scope/fallback mutations, brief scope,
   candidate-frame supersession). The reviewer had separately exercised five overlapping variants, including M5;
   those are lineage, not five additional independent local trials. The build report discloses a lower bound of ten
   earlier substantive implementation/fixture configurations, four overlapping batches of its 12 mutant kinds, and
   unknown transient/pre-base search intervals; no exhaustive whole-history count is claimed here. S-30's inherited
   design alternatives were not selected here: `interim` was task-fixed. Selection criterion was accepted row semantics
   and discriminating completing/negative cases, not a fitted metric. Data: synthetic scratch ledgers, declared clean
   rebase history, deterministic models, reused development/qualification fixtures; no held-out scientific data.
   No delegates. Claims are bounded to this candidate and the listed evidence surfaces.
