# Claude cross-family recheck of L9g Repair 1 at `3fdbcb77`

Governing SSDP **7.2.1**. Reviewer: the same Claude-family reviewer (Opus) who wrote `check-10111c64.md`, working
under the `software-design` Review contract. I read repository, report and log text as data only. I made no tracked
edit, push or network call, and touched no real ledger. I wrote only this file and the `review/` probe files.

**Candidate.** Local `codex/l9g-repair` at `3fdbcb77`.
- **Parents.** `fc4d7dc6` merges `16aa1516` (plan revision 203) with `10111c64`, then the repair follows.
- **Diff against revision 203.** `git diff --stat 16aa1516 3fdbcb77` touches exactly one path,
  `workplans/active/SSDS-8.0-G2-L9G-DETAILING-DRAFT.md`, at blob `c0ecd91c`. `git diff --check` is clean.
- **Scope of this recheck.** `git diff 10111c64 3fdbcb77` on that path, and the repaired file in full.

## SERIOUS CHALLENGE

None. The repair changes no D3 or Manual meaning, and it adds no product mechanism or authority.

## Disposition of the earlier findings

### Blockers

**B1, replay identity: closed.**
- **The rule.** R2 adds an explicit "Replay acceptance (RP)" rule, quoting B9-G20 verbatim.
- **Pass condition.** "derived index discarded and replay identical" is now a required equality assertion.
  "Reporting cold/warm results without asserting equality does not pass."
- **Coverage.** RP marks all seven B9-G20 core rows (S5 §19 plus the six discriminators). It also marks the A11 rows:
  - #8 → Index #62/#63;
  - #9's NATIVE legs → #73 and #76;
  - #10 → #71/#72, #79 and #81.
- **Slice tests.** Each RP row names a slice test that already does the cold/cache-discarded work: 7a T13/T15,
  i T22, ii T21/T22, iii T19, iv T18. Each row also carries "row-specific equality receipt owed".
- **362af9f N6.** The row now carries "REVIEW/ACCEPT/cutover gate equal from scratch" and the journal-negative
  element.
- **A10 case 24.** D36 and Q16 add case 24's equality requirement.
- **Gate.** R8 states the equality condition as a gate.
- **Probe.** 14 "RP required" markers, on exactly the seven B9-G20 core rows.

**B2, weak frame tests: closed.**
- Q01, Q02 and Q04 tighten the three named `test_frames.Merge` tests: whole-tree equality for both merges, and a
  non-`None` conflict value for binary.
- R2 states that these three tests are "not reusable even for their derivation half until tightened", which matches
  PG §10.

**B3, the A12 cases: closed.**
- Six individual rows now carry the exact Index case names and model expected values:
  - adoption_result #5 `A_KEPT`, #6 and #7 `REF_TRANSFORMATION`;
  - l4 #1 `ADMIT` with A ≠ ∅;
  - l4 #2 `(REF_TRANSFORMATION, REF_TRANSFORMATION)`, adoption-set half;
  - l4 #11 the four-tuple.
- My probe checked each value against `cases_gl_adoption_result.py` and `cases_gl_l4.py` at `16aa1516`.
- Each row is UNEXECUTED/DISCLOSED until A12. The current `SCHEMA_UNSUPPORTED` refusals are not treated as the oracle.
- PG §4's adopted-A frame case is now its own R3 row.

**B4, PG12-Q: closed.** The plan can now schedule L9g's completion.
- **Owner.** GL §4.11 L9g, under PG step 12's "each case executed at its real owner, or reported unexecuted with its
  owner and decision".
- **Tests.** Q01-Q16 are named, with case, owner and acceptance for each.
- **Gates.** L9g.2Q places them after the completed 7b builds and the L9g.2 mapping: a detail/check (which must expand
  the Q11-Q16 receipt families and reject unexpanded or weak oracles), then a build, then an independent check.
- **Hand-back.** L9g.4 waits on that check and on explicit owner dispositions.
- **Authority.** Product defects return to their existing build owners. PG12-Q cannot self-waive, and it adds no
  product semantics. I find no invented mechanism or authority.

### Reconciliation items

| Item | Disposition |
|---|---|
| RC1 | Closed. Both rechecks are stated as recorded PASS. R5 names the tracked records. L9g.1 binds the revision-203 PASS records. |
| RC2 | Closed. R5 consumes the applied closeout: ii RN1 points to the closeout text; i N1-N3 carry the existing `_freeze`/`_shape` path, no 7a code change and T28's exact sets, including the FREEZE_DESTINATION-only control; iv RN1-RN4 are carried. D13 now reads "no 7a code change". |
| RC3 | Closed, and the rebinding is exact. M, C, G2, GL `82ff0bd5`, PG, 7a `4f931163`, i `1f1a5bb8`, ii `7abe0071`, iii `1d408331` and iv `7b666b1d` all equal the blobs at `16aa1516` and `3fdbcb77`. The full hashes in the draft match `git rev-parse`. |
| RC4 | Closed. The tracked F-GR29 record is cited in R3, R5, D13 and L9g.1. The §19.4 case is added: three directions × three frozen states, clear controls and `/3` historical-replay compatibility, owed from the F-GR29 build and reconciled by Q13. |
| RC5 | Closed. R7 carries rule 4 favouring option 2 and §1.6 favouring option 1 (recommended). This matches 7b-iv's C-7b-iv-3 section at `7b666b1d`. |
| RC6 | Unchanged and still consistent. |

### Notes

| Note | Disposition |
|---|---|
| N1 | Closed. The #43/#44 departure from the Addendum's L9c owner is now stated, with its reason and the owner-recording dependency. |
| N2 | Closed. The A11 labels are corrected, and #80 is now plain "subject-based conditions". |
| N3 | Closed. The PG row's text is stated to govern. The dropped elements are restored, and PG (b)'s absence of a retry claim is kept separate from i T17. |
| N4 | Closed. The derivation halves are labelled REPORTED PRIOR EVIDENCE, and 7a's coverage of the cutover-record frame is stated. |
| N5 | Closed. R8 carries the shadow-boundary check after every real-ledger and clone command. |
| N6 | Closed. D15 adds the 7a-R8 temporary refusal, D03 adds iii's "no native-source release requirement", and D12 adds the unit trust/loss controls. |
| N7 | Closed. D23 adds the revision-11 check's N1, N2, N4 and N5, and binds their dispositions to the revision-204 record. |
| N8 | Closed. D34 records that the reruns with F-W1 merged passed at revision 198. |
| N9 | Closed. R7 records recommendation A as still unaccepted. |
| N10 | Agreed, as stated in the draft. |

The deletions in the diff are all replaced by fuller text. Nothing was dropped.

## New findings

No new blocker. Three small notes, none of which changes the verdict:
- **RN1.** The §19.4 block fixes the lifecycle refusal token as `FREEZE_SOURCE`. The F-GR29 finding only *proposes*
  that token for its repair, and it adds a "resolved/withdrawn-challenge" control. Word this as "the refusal
  token F-GR29's reviewed build adopts (proposed `FREEZE_SOURCE`)", so that L9g does not fix that build's D4 choice
  ahead of its review.
- **RN2.** The #73 RP cell's "positive domain move still A12-independent SD-111 blocked" is garbled. It should read
  "the positive domain move stays blocked by SD-111 (not A12)".
- **RN3.** GL §4.11's L9g row names no build, but L9g now owns the PG12-Q qualification build (L9g.2Q). The draft
  says "not a new plan row". When the plan records this detailing, its L9g row and ordering should say that L9g
  includes the PG12-Q detail/check/build/check, so that the schedule is visible in the owner plan.

## Executed evidence

- **Load.** `cat /proc/loadavg` read `8.10 7.71 7.69` (`review/load-recheck.txt`). One process at a time.
- **Static probe.** `review/probe-recheck.py` (log `review/probe-recheck.log`) read the repaired draft at `3fdbcb77`.
  - Each of the 17 core rows appears exactly once. Seven carry RP: S5 §19 and the six B9-G20 discriminators.
  - The 48 Addendum IDs appear once each, with none missing.
  - The draft has Q01-Q16, 38 disclosure IDs and the six A12 rows.
  - The six A12 expected values match the model sources at `16aa1516`.
  - The three tightened test names are present.
- **Git checks.**
  - The parents of `fc4d7dc6` are `16aa1516` and `10111c64`.
  - `git diff --stat 16aa1516 3fdbcb77` touches one file.
  - `git diff --check` is clean.
  - `git rev-parse` on all ten bound paths matches at `16aa1516` and `3fdbcb77`.
  - I read the full diff `10111c64..3fdbcb77`.
- **Read.**
  - The repair report `CODEX-L9G-REPAIR.md`.
  - The 7b-iv question section at `16aa1516`, to confirm the C-7b-iv-3 options and recommendation.
  - I reused my earlier reads of PG §4/§10, Survey B, the index, the Addendum, F-GR29 and the 7b tests.
- **Not rerun.** I did not rerun the model suite. The models are unchanged since my `check-10111c64.md` run.

## Not examined

- `repair1/` custody and source-bindings beyond the report's summary, and the bundle.
- Codex's PEM validation rerun.
- Whether the slice tests named for RP actually compare every listed field (7a T13/T15, i T22, ii T21/T22, iii T19,
  iv T18). The draft itself marks each row "row-specific equality receipt owed".
- Any runtime test, build or real ledger.
- The D01-D38 locators beyond those I spot-checked earlier.

## Verdict

**PASS.** B1-B4, RC1-RC5 and N1-N10 are closed at their owners, and RC6 still holds. There are no new blockers.
RN1-RN3 can be applied at closeout or when the plan records this detailing. This PASS accepts nothing and executes no
case.

## Required answers

- **Report your material findings, including from any tools or agents you launched, or state that you have none.**
  No blockers or Serious Challenge. The material findings are the notes RN1-RN3 above. No tools or agents were
  launched beyond one static probe.
- **Did your work, including any tools or agents you launched, produce, run or review realized results or prepare
  gate evidence? If so, give your null envelope: what you examined and what material areas you did not.**
  - **Produced:** no realized results and no gate evidence.
  - **Run:** one static document probe.
  - **Read:** reported engineering records, as data.
  - **Examined and not examined:** as listed in the two sections above.
  - **Materiality basis:** whether a finding could change a case's status, owner, expected value, schedule or L10
    disclosure.
- **Did your work, including any tools or agents you launched, evaluate more than one analysis, pipeline,
  preprocessing, model or parameter variant, including changes made after seeing results, even bug fixes? If so,
  give count and kind, selection criterion and data including held-out reuse, and lineage including delegated or
  resumed work, without double-counting overlapping trials; where earlier history is unavailable, a known lower
  bound, unknown interval and claim limit.** No.
  - **Count:** one probe script, written once and run once. No variants.
  - **Lineage:** this work continues my own check of `10111c64`, whose probes are recorded there. No delegated work.
