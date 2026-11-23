# Claude cross-family check of the 7b-ii detailing draft at `cd6eb085`

Governing SSDP **7.2.1** (named by the brief). The reviewer is a Claude-family model (Opus), acting as the
independent cross-family reviewer. The candidate is GPT-family Codex Astra's
`workplans/active/SSDS-8.0-G2-7B-II-DETAILING-DRAFT.md` on local branch `codex/7b-iii-detailing`:
- commit `cd6eb085`, blob `83fbe311`;
- drafted at `d3b78614` on the unrepaired 7b-i, then reconciled at `cd6eb085` with the repaired 7b-i (`da36ccba`,
  blob `a0cff120`, byte-identical at `cd6eb085`);
- `git diff 8b58beb4 cd6eb085` touches only this draft, and `git diff --check` is clean.

I rebuilt the authority from the owners and did not rely on the drafter's rationale. I read the code at `de7ed2e0`
from a `git archive` export. 7b-iii was not reviewed. No tracked file, branch or worktree was changed. No push, no
network, no real ledger. Repository, report and log text was read as data only.

**Verdict: NO-PASS.** There are two blockers, B1 and B2. Both can be repaired in the draft. There is no SERIOUS
CHALLENGE. B1 sits on an existing, unresolved discrepancy between two accepted D4 texts (L9a index finding 4, "P1").
The draft must not settle that discrepancy silently.

## SERIOUS CHALLENGE

None. The inherited SC-L9T1-1 and SC-G2 stay with their Manual owners, and the draft says so correctly. Nothing I
found makes Manual §19.1/§19.5 (A11) or §7.6 contradictory or unrealizable for a unit entering `NATIVE`.

## Blockers

### B1: a legal native crossing with no record is mapped to `STRUCT_MODE_MIXED`, labelled "existing classification", against the built and accepted legal-geometry rule (R8 table row 10 and ¶4, T16; also R2's last paragraph)

**Draft.**
- R8 table: "Legal native crossing, no native-unit record | Integration `STRUCT_MODE_MIXED` (S-5); existing
  classification".
- R8 ¶4: "Missing-record STRUCT_MODE_MIXED retains the ordinary structural refusal classification ... Workflow must
  wait for its record instead of automatically submitting a known unapproved crossing".
- T16: "missing record STRUCT_MODE_MIXED/no move".

**Owner text and code it contradicts, or that it silently chooses between.**
- The L8k detailing (accepted, built, integrated): "On legal geometry, a missing, stale or inapplicable proof
  prevents the authorization trial and integration as a non-merit enactment wait. STRUCT_MODE_MIXED signals geometry
  that is ineligible for this path" (`SSDS-8.0-G2-L8K-DETAILING-DRAFT.md`, "Detailing", bullet 3).
- L9b's R198 record §4 (integrated `65e8d629`): "at integration, a missing or stale approval stays
  `ENACTMENT_MISSING` ... a non-merit wait the Dispatcher keys on (`dispatcher/requests.py:150`)".
- The code at `de7ed2e0`:
  - `cross_mode_moves` covers a legal crossing, and `_release_and_modes` then emits no `STRUCT_MODE_MIXED` for it.
  - `move_approval_code` returns `ENACTMENT_MISSING` when no approval matches (probe 2).
  - The Dispatcher's integration-due check waits only on `move_code == "ENACTMENT_MISSING"` or a preflight
    `waiting_for` (probe 4).
  - `on_merits({"STRUCT_MODE_MIXED"})` is `True`, because `STRUCT_` is a merit prefix. `ENACTMENT_MISSING` is not
    merit (probe 1).
- The existing test `SignedUnitMove.test_composite_waits_for_release_and_transition_then_integrates_the_same_carrier`
  asserts this classification for a legal `/3` crossing with no record: Dispatcher not due ("enactment" unmet),
  `REJECT` with `ENACTMENT_MISSING`, head and ref unchanged. I reran it and it passes. Codex's own `probe-baseline.log`
  ran the same family of tests.
- On the other side are the register's S-5 units row ("a move without its record `STRUCT_MODE_MIXED`") and the A11
  model (`unit_move(..., None)` gives `STRUCT_MODE_MIXED`, probe 7).
- The L9a index records the conflict between those two texts as possible finding 4 (P1), "outside R198", and it is
  unresolved. GL's 7b-iii row uses "staying `STRUCT_MODE_MIXED`" only for a move **out of** `NATIVE`. That move is
  not legal geometry, so it is a different case.

So the draft departs from the built and accepted reading for a legal crossing, cites only the register text, and
calls the result "existing". It also creates a merit/non-merit split between native and non-native unit moves at the
same owner (`move_approval_code`). R2 itself says the frame must exist before the record precisely so that the record
can be admitted, which is L8k's reason for the non-merit wait. Finally, "Workflow must wait for its record" names no
owner and no predicate. The only built wait key is `ENACTMENT_MISSING`, and no slice lists `dispatcher/requests.py`.

**Scenario.**
1. Signed `/4` fixture: a `LEGACY(7.2.1)` subject `S` holds leaf `u`, and `T` is a `NATIVE` D4 subject.
2. A `MIGRATE` item names `T`. Carrier `X` widens `T`'s scope term to `u` and narrows `S`'s.
3. `X`'s result, an exact `LEGACY_RELEASE` of `u`, `S`'s status and an independent prospective acceptance of `T`'s
   new triple are all admitted. `u` is unchanged.
4. The designated human has not yet recorded the native unit record.
5. Under the draft, the Dispatcher's integration-due check finds no `ENACTMENT_MISSING`, and the preflight is
   satisfied, so it submits.
6. Admission returns `REJECT {STRUCT_MODE_MIXED}`, which is on merits. F35 names `X`, `X` ends and the retry budget
   is spent.
7. The human's record then arrives, but its carrier is no longer pending, so it is refused `ENACTMENT_FRAME`. The
   unit cutover is lost to a race.

Under the L8k rule, the same state waits (`ENACTMENT_MISSING`, nothing spent). The record is then admitted and the
same carrier integrates, exactly as the `/3` test shows for non-native moves.

**Repair.** Pick one and state it:
- **Recommended:** keep L8k's legal-geometry rule for native crossings. A missing native-unit record on legal
  geometry is a non-merit enactment wait at the existing `move_approval_code` owner, with its existing
  `ENACTMENT_MISSING` (or `ENACTMENT_CUTOVER`, stated as a D4 choice). The Dispatcher already keys on that wait.
  `STRUCT_MODE_MIXED` stays for ineligible geometry. Disclose the departure from the register's S-5 wording, as L8k
  did, cite L9a P1, and fix T16.
- Or, if the drafter holds that the register's `STRUCT_MODE_MIXED` binds for native crossings:
  - raise **C-7b-ii-1** at the GL/register owner of P1, with both options, since two accepted D4 texts conflict;
  - specify the Workflow/Dispatcher predicate that withholds submission, and its owner and file;
  - add the race above as a test.

Either way, remove "existing classification".

### B2: the reconciliation carries 7b-i's B1 into the unit case without reconciling it with the existing unit-approval owner that R8 still relies on (R7 ¶2, R8 table row 12 and ¶1, T26)

**Draft (as reconciled).**
- R7: "Lifecycle MODE_TRANSITION is not in `EVALUATED`; do not call `Support.current` on it or invent basis,
  standing, continuity or later-compromise tests."
- T26: "own admitted acting record in existing F supplies 5/6 ...".
- The R8 table, on the other hand, keeps: "Source mode still matches but signed root/S/T/extent/tenure identity no
  longer matches → Integration `REF_TARGET`, preserving L8k's dynamic merit attribution".
- R2 and R7 name `cross_mode_moves`, `move_release_applies` and the L8k unit path as the code owners.

**Owner text and code.** For subject records, 7b-i's check found no owner of such controls, and the 7b-i recheck
accepted dropping them. For **unit** records an owner exists. L8k's built approval predicate
`mode_moves._current_approval`, used by `move_approval_code` and `_matching_approvals`, requires all of the following
(probe 3):
- the entry is settled (`state.settled(position)`);
- `framed.base(rid) == T`, where `Support.base` includes `acts`, supersession, `status1`, `tgt`, veto, `nonind` and
  **`cont`**, the §23.6 loss boundary;
- the record was signed before the signer's compromise cutoff (`compromised_humans`, Manual §25.2);
- a replay of the signature.

The L8k detailing lists Manual §23.6 and §25.2 among its governing owners. L8k's dynamic `REF_TARGET` is computed
only for a record that `_current_approval` accepts. The draft therefore forbids the controls that the attribution it
"preserves" is built on, and it neither keeps nor rejects them explicitly for unit records. Manual §19.5 (A11), "The
unit's `MODE_TRANSITION` is recorded and admitted as a subject's cutover record is", fixes how the record is recorded
and admitted. It does not decide the record's validity at integration against this existing owner.

**Scenario.**
1. Signed `/4` fixture: a valid native unit record `c` is admitted at `p_c` by the designated `T`-domain holder `h`.
2. Either a later `KEY_LIFECYCLE` declares `h`'s key compromised from a position `<= p_c`, or a `LEDGER_LOSS`
   boundary falls after `p_c` with no `CONTINUITY_ATTESTATION`.
3. Every other condition holds.

Under R7/T26 as written, `c` supplies conditions 5 and 6 and the move integrates. Under the existing unit-approval
owner, `c` is not a current approval, so the integration waits and the `REF_TARGET` attribution is off. Two
conforming builders will produce different integration permissions for a trust-boundary case. The same choice also
decides whether the native path keeps a protection that the non-native path has.

**Repair.** State which integration predicate the native unit record uses, and make R8's `REF_TARGET` and
approval-identity rows consistent with it:
- **(a)** Keep L8k's `_current_approval` controls for unit records, settledness, `cont` and compromise cutoff
  included. Cite L8k, §23.6 and §25.2. Disclose at L10 that this is stricter than 7b-i's subject record. This is my
  recommendation, because it fails closed and reuses the existing owner.
- **(b)** Adopt 7b-i-R7's admission-verified own-enactment test. Restate the `REF_TARGET` attribution and the
  approval matching without `_current_approval`. Disclose that native unit approvals, unlike non-native ones, survive
  a later compromise or loss boundary. That weakens an existing control, so it may need a stakeholder question.

Either way, add T26 controls for a later compromise and for a loss boundary.

## Notes

- **N1 (R8 row 12): "preserving L8k's dynamic merit attribution" is inaccurate.** L8k returns `REF_TARGET` only when a
  current approval's root has no move, or its signed modes differ (`move_approval_code`). Drift of extent or effect
  (`_effect(original) != _effect(final)`) or of membership just stops `_matching_approvals` from counting the record,
  and the result is `ENACTMENT_MISSING`. Widening `REF_TARGET`, which is merit, to extent and tenure drift is a new
  D4 choice. It is defensible, because once-per-root makes a wait there permanent, but it should be labelled and
  disclosed that way.
- **N2 (R8 row 6, T2): wrong native ruleset.** The draft gives `REF_TARGET`. Accepted 7a-R3 gives `AUTH_VERSION` for
  the same field of the shared SD-228 form. Pick one with a reason. Manual "recorded and admitted as a subject's
  cutover record is" favours `AUTH_VERSION`. Or disclose the split.
- **N3 (R3, R4, T4, T6): the S-versus-T domain contrasts cannot be realized.** A part inherits its nearest subject's
  declared kind (`content/structure.py:145-149`), and `cross_mode_moves` skips any kind or domain change (probes 5
  and 6). So on legal geometry `S` and `T` share a kind and a domain. "Even if S has different holder lists", T4's "T
  holder versus only S holder" and the T-domain minimum have no realizable discriminator while SD-111 holds. Say the
  contrast is moot, or replace it with a reachable control.
- **N4 (R4, T7): the 7b-i recheck's RN1 was not carried.** The already-at-head S-16 case is written as "merit
  refusal". R98's built `pending_codes` may refuse it with `OBLIGATION_PREDICATE_UNMET`, which is non-merit. Assert
  the outcome (`X` ended, a new iteration, no move, no tenure, no publication) and take the token from the existing
  L4 owner.
- **N5 (slices): N2's pattern recurs.** Slice 2 removes the unit guard, but T23, the D1/D2 destination's real
  task/assessment/acceptance/gates trajectory, is first owned by slice 3. Move D1/D2 destination integration
  acceptance into slice 2, or keep the guard for D1/D2 destinations until slice 3.
- **N6 (slices, R8): the Dispatcher consumer is unnamed.** `dispatcher/requests.py`'s integration-due check knows
  neither the new integration `ENACTMENT_RELEASE` nor a native-unit `ENACTMENT_CUTOVER`. Without it, the Dispatcher
  keeps resubmitting refused integrations. They are non-merit, but they churn. Name the file and add a test. B1's
  repair touches the same owner.
- **N7 (case accounting): index #81's quiescence and gate legs.** Under the reconciled reading, the record supplies
  conditions 5 and 6. `unit_cutover_needs_each_condition`'s `quiescence`/`gate` → `ENACTMENT_CUTOVER` legs therefore
  have no integration-time state. They map to a lifecycle refusal or to no record (B1). State that mapping for L9g;
  #69's native leg depends on B1.
- **N8 (missing negatives).** Add tests for:
  - a new or returning destination;
  - `T` cut over in the same carrier;
  - a `NATIVE`→`NATIVE` unit form;
  - an `UNGOVERNED` source with a supplied release basis. L8k refuses it ("an ungoverned source transition has no
    release basis"). R3's "any supplied basis retains ordinary schema/reference checks" leaves undecided whether the
    native branch keeps that refusal, or L8k's applicability check of a supplied release.
- **N9 (R2, R8, T15): GL's open `REF_MODE` point.** GL §4.11 left S-25's `REF_MODE` versus L9b's `REF_TARGET` to
  7b-ii/iii. The draft settles `REF_MODE` for the native unit form through 7a-R2's ordering. It should say that this
  is the settlement, and that the non-native `{unit, from, to}` form keeps L9b's `REF_TARGET`.
- **Routed observation (not a 7b-ii finding).** If B2 is repaired by (a), native unit approvals become stricter than
  7b-i's subject records against later compromise and loss. The owner of 7b-i may want to revisit the asymmetry. I
  make no finding against the passed 7b-i recheck.

## What I checked and found consistent

- **Form and geometry (R2).** The draft adds exactly `LEGACY`/`UNGOVERNED` → `NATIVE` to `cross_mode_moves`, which
  today skips `NATIVE` (probe 5).
  - The code already enforces each geometry requirement the draft names: an existing held destination subject; both
    scopes changing; retained root identity, scope, regions and descendants; maximal roots; demotion `S = u`; no
    nested subject.
  - The inspectable frame comes before the record, as in L8k.
  - Source-mode mismatch falls under frame existence, extending 7a-R4 under catalogue §7.4 and Manual §19.5 (A11).
- **The three distinctions.**
  - (1) Scope change restarts `T`'s tenure and a surviving `S`'s, and nothing is created for a part (Manual §1.6,
    §19.3, §19.4; `_fold_modes` keeps only subject rows).
  - (2) Admitting the native record before the release fits §19.6 ("required before ... any unit leaves") and §19.5
    (conditions checked at integration). `ENACTMENT_RELEASE` for a unit's condition 4 matches the settled A11 case
    `move_from_legacy_into_native_needs_the_release` (probe 7).
  - (3) L8i's `_proof` cannot serve `T`. It needs `source_subject` and `_preserves_source`, and for `T` it returns
    `("source",)`. `binds_tenure` takes its proof from `enactment_preflight`, so `T` must join that set, as R5 says.
- **Conditions 1-6 on the subjects.**
  - Condition 1 reads `S`'s held pre-move triple (§19.5 unit (1)).
  - Condition 2 reads the moved unit only, through `rev(u)` = content plus the semantic declarations inside `u`,
    which do not include `part_of`. So the unchanged-`u` leg of S-27's `(True, False, True)` is reachable.
  - Condition 3 is the final `T` triple.
  - Condition 4 is `move_release_applies`, an exact single root.
  - Conditions 5 and 6 are the signed record (subject to B2).
  - The surviving source's residual acceptance is post-move currentness, not a seventh precondition. That agrees
    with Manual §19.1 and L8k ("A surviving LEGACY endpoint needs an exact import of its changed triple").
- **The old domain's release.** It stays fail-closed under SD-111, through the existing `SCHEMA_UNSUPPORTED` at
  `structural.py:197-198`, matching the L9a index's #73/#78 mapping.
- **Reconciliation.**
  - B2, N1, N4, N5 and N6 of 7b-i are carried into R4, R8, R12, T7 and T27.
  - B1 is carried but not reconciled with L8k (my B2).
  - N2's and N3's dependencies are updated.
  - Apart from B2's interaction and the uncarried RN1 (N4), the reconciliation introduces nothing new.
- **Fold, replay and checkpoints (R9, R10).** One validated effect at `k`, prefix `k-1` and exact `Y`, the shared
  derivation query, a `DERIVATION_VERSION` bump and stage-bound receipts, all consistent with 7b-i-R9/R10.
- **Boundaries.**
  - With 7b-i: nothing is duplicated, and the condition-4 token divergence is disclosed.
  - With 7b-iii/iv: rollback, re-cutover and fencing are deferred, and enough lineage is retained.
  - F1: consistent with 7a-R9 and 7b-i-R12, and the shared code that real shadows reach is disclosed.

## Executed evidence

All runs were serial. The 1-minute load was 7.17 to 7.70.
- **`review-7b-ii/probe-7b-ii-review.py` and `.log`.** This is a read-only probe over the `git archive de7ed2e0`
  export, run with `/tmp/claude-1000/ssds-runtime-20261115/bin/python -B` and `PYTHONPATH=src`. It found:
  - (1) `STRUCT_MODE_MIXED` is merit, `ENACTMENT_MISSING` is not, and neither `ENACTMENT_RELEASE` nor
    `ENACTMENT_CUTOVER` is in `REASONS`;
  - (2) `move_approval_code` returns `ENACTMENT_MISSING` when no approval matches;
  - (3) `_current_approval` checks `base == T`, the compromise cutoff and settledness, and `Support.base` includes
    `cont`;
  - (4) the Dispatcher's due check keys on `ENACTMENT_MISSING` and names neither new token;
  - (5) `cross_mode_moves` skips `NATIVE` edges and kind/domain changes;
  - (6) a part's kind is its subject's;
  - (7) the A11 model gives L→NATIVE with no record `STRUCT_MODE_MIXED`, with no release `ENACTMENT_RELEASE`, and
    with no quiescence `ENACTMENT_CUTOVER`.
- **`review-7b-ii/l8k-baseline-tests.log`.** Two existing L8k tests passed in 10.35 s:
  `SignedUnitMove.test_composite_waits_for_release_and_transition_then_integrates_the_same_carrier`, which asserts
  `ENACTMENT_MISSING` and the Dispatcher wait for a legal crossing with no record, and
  `UngovernedSourceMove.test_ungoverned_move_requires_transition_and_no_legacy_release`.
- **`review-7b-ii/run-models-seeds.log`.** `/home/samjin/miniconda3/bin/python -B -I run_models.py --seeds` ran in
  the repository's models directory, which is byte-identical to `de7ed2e0`. Exit 0, `seeds: OK`; `cases_a11_model`
  101 cases and `cases_gl_cutover` 48 cases, with 0 misses.
- **Reading.**
  - The draft and the reconciliation diff.
  - GL §4.11, including R198 and the L9a closeout.
  - PG step 7b and §4.
  - Manual §1.5-1.6, §7.4-7.6, §8.3, §19, §23.6 and §25.2.
  - Catalogue §7.4-7.6 and §19.
  - The register's S-5 and revision-10 rows.
  - SD-111 and SD-227..232.
  - Survey B, B9-G13 and §1.4-1.5.
  - The L9a index (#69-#81, P1) and its addendum.
  - The L9b record §4 and the L8k detailing.
  - Accepted 7a R1-R10.
  - Repaired 7b-i, its check and its recheck.
  - The code: `mode_moves.py`, `legacy_release.py`, `enactment.py`, `structural.py` `_release_and_modes`,
    `history.py` `_fold`/`_fold_modes`, `support.py` `base`/`binds_tenure`, `checks.py` `REASONS`/`MERIT_*`,
    `engine.py` `integration_codes`, `dispatcher/requests.py`, and `content/view.py` `rev`/`sem`.

## What I did not examine

- 7b-iii, the 7a build (`codex/7a-build`) and the revision-11 build, and any built 7b behavior.
- The publisher, Admission step 9, and checkpoint code in detail.
- `cases_s5_14_25.py` and `cases_s5_7.py` case by case; they were covered only by the seed run.
- The `7A-DETAILING-*` review records.
- Catalogue §13.
- Codex's run logs and the `ii-probes/` outputs beyond their listing in the report.
- Whether `Support.base` behaves as assumed for a lifecycle record in a frame on `/4`. B2's scenario rests on L8k's
  `/3` tests passing, not on a `/4` run.
- Whether R98 or S-16 decides the N4 token.

## Required answers

- **Material findings.** B1 and B2 (blocking) and N1-N9, above. There is no SERIOUS CHALLENGE and no scientific
  finding. I launched no agents. The read-only probe, the two baseline tests and the model seeds produced the facts
  cited.
- **Realized results or gate evidence.** No realized scientific results and no G2/G3/G4 gate evidence were produced,
  run or reviewed. Null envelope:
  - examined: the draft, its bound owners, the baseline code paths listed, two existing L8k tests, and the model
    seeds;
  - not examined: the list above.
  - Materiality basis: whether an omission could change integration permission, merit class, trust or loss
    behavior, or F1.
- **Variants.** One review of one candidate. I wrote one probe script and ran it once, with no edits after seeing
  results. I ran two existing tests once and the model seed suite once. There was no selection, no held-out data, and
  no delegated or resumed work.
