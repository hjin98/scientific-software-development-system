# Claude cross-family check of the L9g detailing draft at `10111c64`

Governing SSDP **7.2.1**. Reviewer: a Claude-family model (Opus), cross-family to the GPT-family author (Codex
Astra), under the `software-design` Review contract. Repository, report, log and model text was read as data only.
No tracked edit, branch change, push, network or real ledger. The only files written are this check and the probe
files under `review/`.

**Candidate.** `workplans/active/SSDS-8.0-G2-L9G-DETAILING-DRAFT.md`, blob `232ec55f`, the only change in
`2d7d3e26..10111c64` (local `codex/l9g-detailing`). `git diff --check` is clean. The blob is identical to the copy in
`/tmp/codex-l9g`.

**Recorded state compared.** Gate-lift plan revision 203 at `16aa1516` (local `claude/7b-detailing`). Between the
draft's base and `16aa1516`, the Phase G plan, the G2 register, the Manual, the catalogue, the models and
`orchestrator/` are unchanged. The 7a draft is unchanged (`4f931163`). What changed:
- the four 7b drafts (closeout `61e9bc4a`, then the recording header): i `961ed362`→`1f1a5bb8`, ii `0d3be9c3`→`7abe0071`,
  iii `5ce0ab73`→`1d408331`, iv `c94dba0c`→`7b666b1d`;
- the gate-lift plan (`843b5439`→`82ff0bd5`);
- new records `qualification/ssds80/7B-*` and `F-GR29-FINDING-5CE7068E-CODEX.md`.

## SERIOUS CHALLENGE

None. I found no reading in the draft that changes a D3 or Manual meaning. The inherited challenges (SC-L9T1-1,
SC-G2, SC-7b-iv-1, SC-7b-iv-2) are carried with their owners. Their acceptance withholding is stated honestly: it
does not act as a runtime veto.

## Blockers

**B1. B9-G20's replay condition is not carried (owner: GL §4.11 L9g gap B9-G20; Survey B §B9-G20).**
- **Owner text.** Survey B's B9-G20 is one of the draft's own gaps. It requires "The S5 §19 case and the six
  review-named discriminators (§1.9). A11 #8, #9's `NATIVE` legs and #10 at the real Admission on fixture ledgers,
  with the derived index discarded and replay identical."
- **The same condition elsewhere.**
  - PG §4's 362af9f N6 row requires "`REVIEW(s, r)`, `ACCEPT(s)` and the cutover gate are derived in the carrier
    frame, equal from scratch".
  - A10 §7 case 24 (A10-R4, which the draft's D36 cites) has the same "derived index discarded and replay identical"
    form.
- **The omission.**
  - No row in R2 or R3, and no stage in R8, makes a cold, cache-discarded replay that is identical to the live result
    a hand-back closure element for these cases.
  - R8 asks only that "cold/warm/checkpoint results" be reported "at their actual boundaries". That is a reporting
    duty, not the identity condition.
  - The 362af9f N6 row keeps "identical obligations … different journals" and drops "equal from scratch".
- **Fix.** Make "real Admission, derived index discarded, replay identical" an explicit required element of the
  B9-G20 rows: S5 §19, 051cce3, 362af9f, 61cd09b, 63ddf91, f03b15e, f22b4dc, and the A11 #8/#9/#10 rows. Then name,
  per row, the slice test that supplies it (7a T13/T15, i T22, ii T21/T22, iii T19, iv T18), or record it as owed.

**B2. Three S5 §7 receipts are known weak, and their row does not say so (owner: PG §10, "Group 7 trace").**
- **Owner text.** PG §10 lists "Weak existing tests to tighten when re-cited":
  - `test_binary_both_sides_conflict` never checks the conflict value;
  - `test_one_side_change` and `test_disjoint_lines_merge` assert only `a.py`, not the whole merged tree.
- **The tests are still weak.** At `16aa1516`, `orchestrator/tests/ssds/test_frames.py:30-45` is unchanged:
  - the binary test asserts only `merged is None`;
  - the other two compare only `merged["a.py"]`.
- **What the draft says.**
  - R2 makes the derivation tests the evidence route ("derivation coverage only").
  - PG12-Q "can reuse an applicable existing receipt".
  - Only `disjoint_lines_merge` says "retain original fixture and expected tree". `one_side_change` and
    `binary_both_sides_conflict` carry no tightening obligation.
- **Fix.** Carry PG §10's obligation in those three rows: whole-tree equality for both merges, and a non-`None`
  conflict value for binary. Until they are tightened, these receipts are not applicable at their own derivation
  half.

**B3. A9-G27's fail-closed cases are not identified (owner: Survey A A9-G27; L9a index, summary row "fails closed: A12").**
- **Owner text.**
  - A9-G27: "S-8's cases stay failing closed (A12) and must be reported unexecuted with that owner."
  - The index counts six A12 cases:
    - `cases_gl_adoption_result` #5 `rebase_keeps_a_current_delta`, #6 `rebase_over_a_new_run_refused` and #7
      `rebase_over_a_realigned_key_refused`;
    - `cases_gl_l4` #1 `a_rebase_frame_record_with_the_pinned_merge_is_admitted` (its `A ≠ ∅`);
    - `cases_gl_l4` #2 `another_tree_or_adoption_set_is_refused` (its adoption-set half);
    - `cases_gl_l4` #11 `no_placement_of_the_absorb_admits_an_adopting_integration` (S-14).
- **The omission.**
  - The draft's "S-8/A≠∅" row is family-level. Its route (A9-G27, A12/I11, SD-70) does not lead to these case
    identities.
  - This breaks R1's own rule ("exact case/subcase … An ID match or test name alone is insufficient").
  - The row also merges PG §4's separate adopted-`A` frame case into the same line.
- **Fix.** List the six cases, with expected values from the index, the A12 owner and UNEXECUTED/DISCLOSED status. Keep
  the PG §4 adopted-`A` frame case as its own row.

**B4. PG12-Q has no owner and no place in the schedule (owner: GL §4.11 parts discipline; handoff item 5; PG step 12).**
- **What the draft asks of it.**
  - R2 and R3 route at least twelve rows to PG12-Q for execution, among them all nine S5 §7 cases at the Admission
    frame trial, 441cf5c N8's real-writer receipt, and the §18 and §20 receipt reconciliation.
  - R8's L9g.2 requires "PG12-Q results where prior receipts insufficient".
- **What is missing.** PG12-Q's owner is only "its eventual owner". It has no detailing, no named tests and no
  check or build gate. GL §4.11 requires every part to be "detailed, checked, built and checked", and R8 does not
  schedule PG12-Q as such a part.
- **Consequence.** The plan cannot schedule L9g's completion from this draft. That was item 5 of the handoff.
- **Fix.** Name the owner (GL L9g, executing under PG step 12's "each case executed at its real owner") and the
  authorizing process (its detailing rows, then a check, a build and a check). List its rows. Place it in R8 after
  the 7b builds and before L9g.4. Otherwise mark those rows UNEXECUTED/DISCLOSED with an owner decision.

## Reconciliation with revision 203 (`16aa1516`)

**RC1. The two rechecks are recorded PASS.**
- The draft lists 7b-i Repair 2's and 7b-iv Repair 1's rechecks as "pending" in three places: "Unavailable
  dependencies", R5's last two rows, and L9g.1's "final i/iv recheck dispositions".
- Both are recorded PASS: `7B-I-DETAILING-REPAIR2-RECHECK-2D7D3E26-CLAUDE.md` (N1-N3) and
  `7B-IV-DETAILING-RECHECK-2D7D3E26-CLAUDE.md` (RN1-RN4).
- The draft's own captured inputs already held both PASS verdicts at 07:34:54
  (`inputs/7b-detailing/recheck-7b-i-repair2-2d7d3e26.md`, `recheck-7b-iv-2d7d3e26.md`).
- Codex's log shows no read of their content. So the statement was stale even at the captured state. The report's
  claim that they "remain dependency records owed at the captured state" is inaccurate.

**RC2. The closeout `61e9bc4a` (13 notes, reviewed PASS in `7B-DETAILING-CLOSEOUT-REVIEW-61E9BC4A-CLAUDE.md`)
supersedes parts of R5.**
- **ii RN1.** R5 says "This local route resolves the stage scheduling note without editing either draft". The
  closeout has now edited 7b-ii R2/T2. Point to that text.
- **i N1-N3 are missing from R5.**
  - Repair 2 qualifies the existing `structural._freeze`/`_shape` path through 7a's `mode_spec` at `34620741`, with
    no duplicate predicate and no 7a code change.
  - T28's exact code sets: `{FREEZE_SOURCE, FREEZE_DESTINATION}`, `FREEZE_SOURCE`-only, and the clear-r0/frozen-r1
    `FREEZE_DESTINATION`-only control under the inherited prospective-triple rule.
- **iv RN1-RN4 are missing from R5.**
  - The narrowed effective-subject set in R4/T7/T16.
  - The ineligible-approval exit row in R8/L10.
  - T7's exact reason set.
  - C3's owner-text balance.
- D13's "affected 7a frame" should read "the existing 7a frame/structural path to be qualified; no 7a code change"
  (7b-i closeout; plan revision 203).

**RC3. Rebind the source table.**
- Rebind the 7b-i..iv rows to the revision-203 blobs above, and the gate-lift plan to `82ff0bd5`. Mark each draft
  "recorded at revision 203" with its records (`qualification/ssds80/7B-*`).
- Re-verify the cited test and reading numbers at the new blobs. My spot check of iii T25, iv T14/T26/T4,
  ii T16/T28, i T17/T28 and 7a T5/T6/T9-T13 found the numbers unchanged.

**RC4. Cite the F-GR29 finding record.**
- It is now tracked: `qualification/ssds80/F-GR29-FINDING-5CE7068E-CODEX.md`.
- Cite it in R5, D13 and L9g.1, in place of only "S:gr29-freeze report/handoff".
- Its 9-of-9 frozen whole-subject lifecycle transitions are also a §19.4 register-row case. PG §4 says "each
  behaviour of Manual … §19.1-§19.7 … gets a case". It is now known to have been missing from 6b/L8k's receipts.
- Add this case to R3's §19 family as owed from the F-GR29 build:
  - negative append and tenure controls on three directions × three frozen states, plus the clear controls;
  - the `/3` historical-replay compatibility;
  - a flag that the existing §19 receipts do not cover §19.4's freeze.

**RC5. Carry the closeout's C-7b-iv-3 wording.** The closeout adds that "catalogue §7.6 rule 4's defined 'counts for'
favours option 2 and Manual §1.6 favours option 1". R7's C-7b-iv-3 row should carry it. The recommendation and the
interim are unchanged.

**RC6. Consistent with revision 203.** R7's register matches revision 203's six opened questions and
`QUESTIONS-2026-11-23.md` Q1-Q6. GL's L9g row still "waits on 7b-iv". R8's L9g.1-L9g.4 match revision 203's "Next"
order: revision-11 repair and recheck (revision 204), the 7a build review, F-GR29, 7a slice 4, the 7b builds, then
L9g. No other change is needed.

## Notes

- **N1. #43/#44 are re-owned without saying so.** The draft makes them "historical evidence only". The Addendum
  assigns them to L9c, and L9c's records dispose of neither.
- **N1, continued.** The reading is defensible. Both are settled "on the built rules" at `1b4f00de`, as #36 is. Say
  that it departs from the Addendum's owner assignment, and why.
- **N2. The A11 labels are wrong** (A11 §8, via Survey B §1.5):
  - "#80 / A11 #9" is mislabelled. A11 #9's `NATIVE` legs are Index #76 (release into `NATIVE`) and #73 (domain
    move, SD-111).
  - A11 #8 (Index #62/#63, the downgrade-after-base and exact-minimum cases) is unnamed, although B9-G20 names it.
  - A11 #10 spans Index #71/#72, #81 and #79, not #79 alone.
  - The cases themselves are all present (my probe found Index #62, #63, #68 and #69-#81). Only the labels need fixing.
- **N3. Core-row summaries drop elements.** The rows route to the PG row, so the elements are recoverable there. Still,
  state that the PG row's text governs, and keep:
  - 61cd09b N6 (b)'s "integration then refused", with batch-10 #27's "61cd09b N6 (b)'s test asserts nothing about a
    retry" kept separate from 7b-i T17's later-integration assertion;
  - 051cce3 N5's "the work needs a new iteration";
  - 362af9f N6's "an implementation reading the journal must fail".
- **N4. Prior evidence is not labelled.** For the S5 §7 rows, label the existing `test_frames.py` and
  `ProspectiveAcceptance` derivation halves as REPORTED PRIOR EVIDENCE (R1's own vocabulary). Also say that PG §4's
  "Group 7 adds a frame carrying a cutover record (step 7a)" is covered by the 7a rows, not by a separate row.
- **N5. A boundary check is not carried.** PG step 12's evidence includes "the shadow boundary checked after every
  real-ledger and clone command". If L9g hands back SD-234's real-ledger operator check, or PG12-Q clones anything,
  carry this check.
- **N6. Small gaps in the L10 list.** It claims to be complete, but it omits:
  - 7a's "temporary integration refusal" (the 7a-R8 guard, until 7b-i replaces it);
  - 7b-iii's "no native-source release requirement" for rollback, and its "unit trust/loss controls".
  D07 catches these in general, but they are named in the drafts' own L10 rows.
- **N7. D23 needs rebinding.** It omits revision-11 check N1 (the A4 rebase premise inverted; no rebase test), N2 (the
  consumer test weakened; mutant M5 survives), N4 and N5. Each may close in the repair. Rebind D23 to the
  revision-204 recheck rather than to the original check alone.
- **N8. D34 is partly done.** It says "rerun affected imports after F-W1". Revision 198 already records L9e-R8's reruns
  passing with F-W1 merged. Only the revision-11 assembly rerun remains.
- **N9. F-W2 N4's interim.** R7 says honestly that the current default lookup is not a fail-closed interim, and that
  is right. If you want parity with the other rows, add the question file's recommended option (A, inherit the
  obligation's domain).
- **N10. PG12-Q is not a new mechanism or authority.** It adds no product semantics. Its executing role is inside PG
  step 12's own scope ("each case executed at its real owner, or reported unexecuted with its owner and decision").
  It is a legitimate accounting and qualification bucket, once B4 gives it an owner and a gate.

## What I checked and found sound

- **The 17 core cases.** The 9 S5 §7 cases, the S5 §19 case and the 7 review-named discriminators each appear exactly
  once. Their names, and the 441cf5c N8 neutral/affecting variants, match PG §4. The expected values match
  `cases_s5_7.py`, `cases_s5_14_25.py` and `cases_s5_6.py`.
- **The Addendum IDs.** All 48 batch-10 IDs are partitioned exactly once, with no duplicates.
  `cases_gl_cutover.py` has 48 cases.
- **The revisits.** N3 and the onset cost, N5 (fired, as 7b-i's hand-back and GL's "if 7b touched the integration
  owner" both say), N6, SD-209, N4/R195 and R196/SD-238 match Survey C C9-G11 to C9-G16 and GL R195/R196. I found no
  invented firing. The D36 line from A10 §10 says "§7 case 21", and A10 §7 item 24 is A10-R4.
- **The PEM binding.** `af045575` is an ancestor of `main` (`af02a1ac`), and the PEM blob is equal at the base.

## Executed evidence

- `cat /proc/loadavg`: `6.32 7.13 7.62` (`review/load.txt`). One process at a time.
- `/home/samjin/miniconda3/bin/python -B -I run_models.py --seeds` in `qualification/ssds80/models` (working-tree models
  equal to `16aa1516`): every module 0 misses, `cases_gl_cutover` 48, `cases_a11_model` 101, "seeds: OK", "OK"
  (`review/run-models-seeds.log`).
- `review/probe-accounting.py` (log `review/probe-accounting.log`), a static read of the draft against PG:
  - each of the 17 core rows is present once;
  - the S-5 IDs include 62, 63, 68 and 69-81;
  - the Addendum IDs are 48, all unique, none missing;
  - there are 38 disclosure IDs;
  - the cited test names exist under `orchestrator/tests`.
- Git: `git diff --check 2d7d3e26 10111c64` is clean, and the diff touches one file. I diffed the base against
  `16aa1516` for the drafts, the plans and the code. I read `test_frames.py:30-57` at `16aa1516`.
- Read: GL §4.11 parts table, R195/R196 and revision 203; PG §3 step 12, §4, §6 and §10; Survey B §1.5/§1.9/§2/§5
  and B9-G20; Survey C C9-G11 to G16; the L9a index (S-5 table, A12 row, S-8/S-11/S-14 rows) and Addendum §1-§3;
  the 7a and 7b drafts' closeout and L10 sections at `16aa1516`; the closeout review; F-GR29's finding; the
  revision-11 check `check-2e3fb27a.md` notes; `QUESTIONS-2026-11-23.md`; the Codex handoff, report and inputs
  timestamps; the A10 proposal's §7 and §10 lines.

## Not examined

- The Manual and catalogue clauses beyond those quoted in owner records.
- The full text of the 7a/7b drafts outside their closeout, L10 and test tables.
- The 7a build `34620741` and its review; the revision-11 repair checkpoint; the F-GR29 build.
- The L9d and L9e build records beyond the GL summaries.
- Stakeholder record entries beyond the SD numbers cited.
- PEM content.
- Any runtime test, fixture or real ledger.
- Whether every D01-D38 source locator resolves. I spot-checked D36, D23, D34 and D13 only.

## Verdict

**NO-PASS** on B1-B4. Each fix is bounded and documentary. RC1-RC5 should be applied in the same repair, and RC6
needs nothing. No SERIOUS CHALLENGE. This check accepts nothing.

## Required answers

- **Report your material findings, including from any tools or agents you launched, or state that you have none.**
  B1-B4, RC1-RC5 and N1-N10 above. No scientific finding. No tools or agents were launched besides the two probes.
  One inspectability note: Codex captured the two PASS rechecks into its inputs but did not read them (RC1).
- **Did your work, including any tools or agents you launched, produce, run or review realized results or prepare
  gate evidence? If so, give your null envelope.** Yes, at engineering level only, and no gate evidence was prepared.
  - **Run:** the design-model seeds check (realized model outcomes, all 0 misses) and one static probe.
  - **Reviewed:** reported engineering results in the 7a/7b, revision-11 and F-GR29 records, as data.
  - **Not examined:** as listed under "Not examined" above. In particular: any SSDS runtime or test execution,
    assembled `/4` builds, real ledgers, and the pending repairs (revision 11, F-GR29, the 7a review).
  - **Materiality basis:** whether a finding could change a case's status, owner, expected value, schedule or L10
    disclosure.
- **Did your work, including any tools or agents you launched, evaluate more than one analysis, pipeline,
  preprocessing, model or parameter variant, including changes made after seeing results, even bug fixes?** No.
  - One probe script, written once and run once. One model-suite invocation with fixed seeds.
  - No variants, no re-runs and no selection. No delegated or resumed work.
