# Claude cross-family bounded recheck of the 7b-ii detailing repair at `9df9de1c`

Governing SSDP **7.2.1**. The reviewer is a Claude-family model (Opus), the same reviewer as the check of
`cd6eb085`.

**Candidate.** Branch `codex/7b-ii-iii-repair`, commit `9df9de1c`, parent `f4c90405`.
- The only changed file is `workplans/active/SSDS-8.0-G2-7B-II-DETAILING-DRAFT.md`. Its blob is `0d3be9c3`.
- `git diff --check f4c90405 9df9de1c` is clean.
- The 7b-i blob is still `a0cff120`. Code, tests and models are unchanged from `de7ed2e0`.
- The matrix has rows T1-T28.

**Scope.** I rechecked B1, B2 and N1-N9 against the whole 7b-ii diff `cd6eb085..9df9de1c`. I read 7b-iii at
`a7baebe9` only where 7b-ii now depends on it: R1, R9 and slice 1. The repair report was read as data. No tracked
edit, no push, no network, no real ledger.

**Verdict: PASS.** B1 and B2 are closed at their owners, and N1-N9 are each closed or disclosed. There is no new
blocker. Two new notes, RN1 and RN2, should be applied at closeout or build. Neither changes an integration
permission or a state effect.

## SERIOUS CHALLENGE

None. SC-L9T1-1 and SC-G2 are unchanged. P1, the L9a index's possible finding 4, is now disclosed as open at the
register/GL owner. The repair neither adjudicates nor rewrites it.

## Closure of the earlier findings

**B1 (a missing record on a legal crossing): closed.**
- The R8 row now reads: "Legal native crossing, no native-unit record or none passing R7's unit controls →
  integration `ENACTMENT_MISSING`, L8k/L9b non-merit wait".
- Its owners are the L8k detailing's legal-geometry rule and L9b §4. The built `move_approval_code` agrees, and my
  rerun of the signed `/3` test confirms it.
- The S-5/model departure is stated explicitly, with P1 left open. `STRUCT_MODE_MIXED` stays for ineligible
  geometry, and "existing classification" is gone.
- `dispatcher/requests.py:integration_due` is named in slice 2. It marks `enactment` unmet for `ENACTMENT_MISSING`,
  `ENACTMENT_CUTOVER` and `ENACTMENT_RELEASE`, and keeps the existing `REF_TARGET` exclusion before the trial
  (probe B).
- T16 now tests "not due, no repeated submissions, explicit premature request non-merit, then the same carrier
  integrates". That removes the race in my original scenario.

**B2 (unit-approval controls): closed.**
- R7 now retains L8k's `_current_approval` controls:
  - exact lifecycle entry identity;
  - a settled position;
  - `Support(F).base(c) == T`, through the existing base owner, `cont` included;
  - a replay of the original signature;
  - no compromise cutoff at or before `p_c`.
- "A cutoff strictly after `p_c` does not remove that signature" matches the code's `position < cutoff` (probe A).
- The draft avoids calling `Support.current` on the record, and it does not add `MODE_TRANSITION` to `EVALUATED`.
- The same predicate gates approval matching and the dynamic `REF_TARGET`. "Check R7 eligibility before that dynamic
  attribution: loss/compromise alone gives the non-merit missing-approval wait". That removes the contradiction I
  found.
- Owners are cited: L8k, Manual §23.6 and §25.2. The asymmetry with 7b-i's subject record is disclosed to L10 and to
  the 7b-i owner, without editing 7b-i.
- T26 covers each case:
  - a cutoff at or before `p_c` versus one after it;
  - a loss boundary with and without continuity;
  - unsettled, borrowed or future records;
  - cold/warm agreement.
- Replay stays prefix-decreasing: `trust_roots(entries[:n+1])` and the base at `k-1` read nothing later than `k`.

**N1 (widened `REF_TARGET`): closed as a declared D4 choice.**
- R8 says plainly that this is "not existing L8k behavior", and gives the reason: the once-per-enactment record
  cannot be replaced.
- It states the merit and budget consequence, scopes the widening to native units only, and leaves non-native
  attribution unchanged.
- T18 checks the actual Workflow and budget outcomes. L10 discloses the choice.

**N2 (wrong native ruleset): closed.** The draft now uses 7a-R3's `AUTH_VERSION`, after the shared form
classification and before the geometry and source comparisons. T2 is updated.

**N3 (S-versus-T domain contrasts): closed.**
- R3, R4, T4 and T6 now state that S and T share a kind and a domain on legal geometry.
- T4 tests a designated holder against an undesignated human in that shared domain.
- R4 keeps the real S-versus-T triple and status contrast.

**N4 (the S-16 token): closed.** R4 and T7 assert the outcomes: `X` ended, a new iteration, and no move, tenure or
publication. The token is taken from L4/R98's `pending_codes`, which may give non-merit `OBLIGATION_PREDICATE_UNMET`.
This carries the 7b-i recheck's RN1.

**N5 (slice ownership): closed.** Slice 2 now owns T23's D1/D2 task, assessment, acceptance and gates, and the
Dispatcher waits, all before the guard is removed. Slice 3 keeps presentation and the two-journal comparison.

**N6 (the Dispatcher consumer): closed.** See B1.

**N7 (case accounting): closed.**
- The L9g delta maps index #81's first three premises to `ENACTMENT_CUTOVER` at integration.
- Quiescence maps to lifecycle `SCHEMA_RECORD`. The decision maps to an absent record or `AUTH_ACTOR`. A legal
  carrier without an eligible record waits `ENACTMENT_MISSING`.
- The draft states that it claims no literal production match for the model's separate booleans.
- #69 carries P1.

**N8 (missing negatives): closed.**
- T28 adds:
  - a new or returning destination T;
  - T cut over in the same carrier;
  - a `NATIVE`→`NATIVE` record (`SCHEMA_RECORD`, per 7a-R2);
  - an `UNGOVERNED` source with a non-empty basis, refused with L8k's existing reason;
  - a `LEGACY` source with an empty, applicable or inapplicable optional basis.
- R3 pins the optional supplied release to L8k's single identity reference and `move_release_applies` check, without
  requiring a release before the record.

**N9 (`REF_MODE`): closed.** R8 states that the draft settles GL §4.11's open S-25/L9b point for the shared native
form only. The non-native `{unit, from, to}` form keeps L9b's `REF_TARGET`.

## New notes

- **RN1 (R2 and T2): the stage owner of the old-shape rollback diagnostic.**
  - R2 and T2 now expect the old `{unit, from: NATIVE, to: LEGACY | UNGOVERNED}` shape to give lifecycle
    `ENACTMENT_ROLLBACK`. That follows the 7b-iii check's N2, and the model's `record_form` agrees (probe C).
  - But T2 is owned by 7b-ii's slice 1, and 7b-ii is assembled before 7b-iii.
  - Accepted 7a-R2/RN9 tags that replacement for 7b-iii. 7b-iii-R9 at `a7baebe9` says "7b-ii T2 change[s] only on the
    new assembled stage", meaning 7b-iii's stage.
  - GL §4.11 also defers `ENACTMENT_ROLLBACK`'s placement (B9-G19) to 7b-iii.
  - As written, the 7b-ii slice-1 builder must either emit 7b-iii's token early, which absorbs it, or fail T2.
  - Either refusal appends nothing, so no permission is at stake. Still, the oracle should say: at 7b-ii's stage this
    leg keeps 7a's staged `SCHEMA_RECORD`; it becomes `ENACTMENT_ROLLBACK` at 7b-iii slice 1, per 7b-iii-R1/R9.
    Alternatively, assign that leg to 7b-iii explicitly.
- **RN2 (R5 and R8): which reasons a no-record carrier reports.**
  - R5 extends the cutover proof category by geometry: a receiving native subject whose scope the move enlarges.
  - R8 says to classify a missing or ineligible approval first, and not to evaluate conditions 1-4 without an
    eligible approval.
  - So when a legal-crossing carrier has no record and also lacks T's acceptance, the build must not also emit
    `ENACTMENT_CUTOVER` from T's preflight entry.
  - Both are non-merit and the outcome is the same. Assert the reason set in T16 so the two readings cannot drift
    apart.

## Executed evidence

The 1-minute load was 8.38 before the run. One process at a time.
- **`review-7b-ii/probe-recheck-9df9de1c.py` and `.log`.** A read-only probe over the `git archive de7ed2e0` export,
  run with `/tmp/claude-1000/ssds-runtime-20261115/bin/python -B` and `PYTHONPATH=src`. Results:
  - (A) `_current_approval` uses `position < cutoff`;
  - (B) `integration_due` keeps its `REF_TARGET` exclusion;
  - (C) the model's `cutover_gl.record_form` gives L→NATIVE in the old shape `SCHEMA_RECORD`, and NATIVE→L and
    NATIVE→UNGOVERNED in the old shape `ENACTMENT_ROLLBACK`.
- **Reading.**
  - The full 7b-ii diff `cd6eb085..9df9de1c`.
  - `CODEX-7B-II-III-REPAIR.md`: its 7b-ii table and its sibling-reconciliation paragraph.
  - 7b-iii-R1, R9 and slice 1 at `a7baebe9`.
  - The 7b-iii check's N2.
- **Reused from my check of `cd6eb085`.**
  - `review-7b-ii/probe-7b-ii-review.log` and `l8k-baseline-tests.log` (the two signed `/3` tests passed).
  - `run-models-seeds.log`; the models are unchanged.
  - Codex's `repair-ii-iii-1/` logs were read as data and not rerun.

## What I did not examine

- 7b-iii's repair beyond R1, R9 and slice 1. That draft is the other reviewer's.
- 7b-iv, the 7a and revision-11 builds, and any built behaviour on `/4`.
- Whether `Support.base` behaves as expected for a native lifecycle record inside a `/4` frame. The evidence for it
  is the `/3` L8k tests only.
- The repair report's routed GR29/6b freeze observation. It is outside 7b-ii.
- Real ledgers and publisher trajectories.

## Required answers

- **Material findings.** B1, B2 and N1-N9 are closed or disclosed. There are two new notes, RN1 and RN2, and no new
  blocker. There is no SERIOUS CHALLENGE and no scientific finding. I launched no agents.
- **Realized results or gate evidence.** None were produced, run or reviewed. Null envelope:
  - examined: the repaired draft and its diff, the cited owners and code paths, the 7b-iii passages named above, and
    one probe;
  - not examined: the items under "What I did not examine".
  - Materiality basis: whether an omission could change integration permission, merit or budget class, trust or loss
    behaviour, or F1.
- **Variants.** One recheck of one repaired candidate. I wrote one probe script and ran it once, with no edits after
  seeing results. Probes from the earlier check are reused, not rerun. There was no selection, no held-out data, and
  no delegated or resumed work.
