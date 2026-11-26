# Phase G part 7b-iv build (re-cutover and fenced carriers): Claude-family D4 build report

(Saved by the coordinator from the building subagent's final message; content as reported.)

Governing SSDP 7.2.1. One Claude-family author context, no subagents. Not the Codex cross-family review, integration,
stakeholder acceptance or G2/G3/G4.

## Serious Challenges, blocking cells and open owner questions

**No new SERIOUS CHALLENGE.** Inherited ones stay open: SC-L9T1-1 (G4 part), SC-G2, SC-7BI-S23-PLAN-WRITE-1/Q10 (PLAN
cutover still refused; no PLAN row built), SC-GP-R1 with C75/Q11 and C76/Q12.

**Gate-bound cells: BLOCKING and unexecuted.** Each is an `expectedFailure` test failing at gate admission, with an
ordinary companion pinning today's per-record refusal (`decision == "REJECT"`, `reasons == ()`,
`refused[gate] == ("SCHEMA_UNSUPPORTED",)`, gate not in state, `gates` unmet, integration refused, nothing moved).

| Cell | expectedFailure tests | Companion | Exact boundary |
|---|---|---|---|
| T8, D1/D2 second cutover | `test_phase_g_7biv_recutover.GateBound.test_t8_d1_…_blocking`, `test_t8_d2_…_blocking` | `GateBound.test_t8_gate_companion_pins_todays_refusal` | the second carrier's item declares the gate, so the first cutover integrates gate-free and the refusal lands at the second cutover's own gate; the policy-gate variant cannot get that far |
| T9/T10/T17/T24, D1/D2 third exit | `test_phase_g_7biv_fence.GateBound.test_t9_t24_d1_…_blocking`, `…d2…` | `GateBound.test_gate_companion_pins_the_earliest_boundary` | with a domain policy gate the earliest boundary is the first cutover's gate, so no fenced D1/D2 cutover is reachable today |

SD-257's route not extended.

**Open owner question RQ-3, reachable, not decided** (`evidence/rq3/probe_rq3.py`, `rq3.log`): an own acceptance `j0`
recorded in e2's frame during s1's first LEGACY tenure (before k1) survives every ordinary exclusion; with e2 pending
across k1 and kb, `j0` becomes the condition-3 witness at k2: the integration is ACCEPT and `bind(j0)=k2`. SD-254's
predicate covers only actual NATIVE mode, so this is outside it. The draft (R2, RQ-3) sends it to the
prospective-witness/SD-254 owner before the affected claim closes. No code changed for it.

## Commits on `claude/7b-iv-build` (base 29f8d9c1)

| Commit | Content |
|---|---|
| `bb3610cd` | slice 1: SD-254 at the shared witness owner, ACCEPT-answer coherence, cache `/13`, T1-T8 and T18/T19 portions |
| `8029f7e6` | slice 2, tests only: T9-T17, T21, T24-T27 |
| `0196f646` | slice 3, tests only: T20, T22, T23 |
| `5f24c2ff` | slice-2 test strengthening: validity read through `workflow()` |

13 files, +1776/-14, all under `orchestrator/`; `git diff --check 29f8d9c1..HEAD` clean. Bundle
`7b-iv-build/claude-7b-iv-build.bundle` (range `29f8d9c1..claude/7b-iv-build`, head 5f24c2ff, verified). Manual,
catalogue, register, workplans, models, PEM, protocol source, release state untouched; no main-repository commit, push,
network or real ledger.

## What was built

**Slice 1 (`derivation/support.py`, `workflow.py`, `history.py`):**
- `Support.earlier_native_tenure` is the SD-254 predicate, applied only where this frame cuts the subject over: an own
  acceptance whose mode, at the prefix it was admitted against, was NATIVE, with that tenure earlier than the held
  tenure, is excluded.
- It sits inside `_prospective_candidate`, the pure candidate filter shared by `prospective_witnesses` (hence
  `_cutover_proof`/`enactment_preflight`, `cutover.conditions`, `binds_tenure`'s preflight check,
  `prospectively_accepted`, frame ACC and replay's `integration_effect`); it runs before selection, so a later jpost
  wins. Nothing deleted or rebound; frames that do not cut the subject over keep ordinary semantics.
- 7b-iii's `native_continuation` exemption cannot admit jpre (a re-cutover's held mode is LEGACY and it starts a
  tenure); pinned by a test and a killed fully-opened-exemption mutant.
- `Support.counts_for_tenure` factors out ACC's tenure term; `acceptances()` unchanged.
- **D4 choice:** on `/4`, `Workflow._answers` for ACCEPT also requires `counts_for_tenure`. Before, an earlier-tenure
  acceptance on the exact returned triple discharged ACCEPT (j1 in the re-cutover frame; a legacy-era ADMITTED
  ACCEPTANCE after a fence), so no ACCEPT was derived or dispatched while condition 3 waited or validity stayed F,
  contradicting R2's "frame consumers coherent" and SD-252's "derived and dispatched". Shown failing on base
  (`evidence/prefix/accept-answer-and-jpost-on-base-29f8d9c1-product.log`). `/1`-`/3` unchanged.
- Cache `ssds-derivation/12` → `/13`.

**Slices 2 and 3:** no product change needed; the existing owners composed once slice 1 landed.

## Tests by row

50 new methods in 6 modules (4 `expectedFailure`); fixture `tests/ssds/_recutover_fixture.py`; real signed Admission,
Git publisher with paused process and takeover clock, History, Support/Workflow, Dispatcher; nothing seeded.

- T1: three distinct tenures, `bind(j1)=k1` never k2, `bind(j2)=k2`; l0 and j1 excluded; fresh import counts; later
  rollback reads c2; new positive (SD-250) scope change inside the first stay keeps eligibility; D1/D2 runs differ,
  early result keeps its old run.
- T2: exact replay returns the earlier decision, no new entry; fresh request for e1 OBLIGATION_REENACTED (merit);
  re-signing c1 ENACTMENT_FRAME.
- T3: loser's `3a no frame (ill-formed)` end latches at k1; pending None; OBLIGATION_PREDICATE_UNMET (non-merit).
- T4 (SD-254): jpre sole witness gives exactly `("ENACTMENT_CUTOVER",)` non-merit; frame ACC excludes it, the frame owes
  and the Dispatcher can issue an ACCEPT, carrier pending; jpost binds k2 with jpre present (incl. jpost admitted after
  kb before c2); old-bound and foreign witnesses excluded; rule frame-specific.
- T5: condition 2 needs its own exact equivalence (reversed edge does not count); unrelated-change exemption holds;
  lower held status gives condition 1 missing.
- T6: after p's rollback r1 no longer qualifies (ENACTMENT_CUTOVER on condition 4 alone); fresh direct release
  integrates.
- T7: second unit entry needs L's release (ENACTMENT_RELEASE, non-merit) and T's own acceptance; origin is the new
  entry; legal entry with no record gives exactly `{ENACTMENT_MISSING}`.
- T8: D3 no revising-review duty; gate cells above.
- T9/T24/T17: after the fence OVERTAKEN, NATIVE, tenure n, `bind(j)=n` stay; validity F immediately, ACCEPT derived on
  r0; third exit gives valid T in tenure n in the reapply-pending branch and after keep-fence; keep-fence alone gives
  nothing; negatives (lost-r1 acceptance, legacy import, earlier-tenure acceptance of r0) leave F; D1/D2 fence-entry run
  with ACCEPT and REVIEW_REVISION owed.
- T10: a foreign push gives OVERTAKEN/F or PUBLISHED/T; never implicit rollback.
- T11: equal-commit re-cutover (`c == b`) enacts the tenure, nothing pending, no fence; readback keeps the mode.
- T12: unchanged s1 stays valid T with no extra duty while v gets its own ACCEPT; REVOKED control F via status term.
- T13: fenced unit entry keeps `u→s2`, modes, tenure; old manifest on the tree; `ok(s2)` and validity F.
- T14/T15 (SD-253): old-only same-tenure j counts after reapplication (no copied transition, same tenure); fresh D3
  records a second positive; without a review OBLIGATION_PREDICATE_UNMET; NATIVE→NATIVE SCHEMA_RECORD; r0's acceptance
  does not count for r1; D1/D2 reapplication owes new-run REVIEW_REVISION and ACCEPT, frame validity F.
- T16: settled fence → rollback → fresh import → re-cutover; a rollback signed against an unreconciled observation meets
  AdmissionHalted; after takeover reconciles, a fresh signature admitted.
- T18: cold = warm at every position, checkpoints at seven events incl. the cached negative; `/11`, `/12` keys refused.
- T19: manufactured jpre-only and borrowed-j1 integrations Undecidable (ENACTMENT_CUTOVER) cold and warm, k-1 readable
  as LEGACY.
- T20: default, F1/shadow boundary, observe-only and ordinary-request smuggling refuse the re-cutover record.
- T21: journals inert; routing follows held mode around the round trip.
- T22: a waiting re-cutover leaks no trial effect; replay adds nothing; the independent record admissible on its own.
- T23: round trip replays; `/8`-`/12` keys refused; warm = cold; inspector shows the rollback citation.
- T25: BLOCKED and PROVISIONAL wait non-merit; same X integrates after DISMISSED; REVOKED ends X (latched).
- T26 (complete iii-T15 witness): X pending through s2's rollback, UNGOVERNED departure and re-cutover to the same
  token, then REF_TARGET (merit per `integration_merits`); nothing moves.
- T27: loss plus rollback excludes the pre-loss import and j1; a new carrier after the loss meets an earlier boundary,
  ENACTMENT_FRAME (no bound accepted item: the plan acceptance has no continuity), so the re-cutover leg is unreachable
  there.

**Changed existing expected values:** only cache literals `/12`→`/13` in `test_gate_lift_l7b`,
`test_phase_g_7biii_replay`, `test_phase_g_7biii_compatibility` (the latter two also refuse `/12`). Owner R9, SD-254.

## Mutants (`evidence/mutants/`)

16 mutants + 1 no-op, serial, each in its own `orchestrator/` copy. 13 killed, 3 survived.
- Killed: jpre counted (option 2); exclusion by record age; veto after selection; every own acceptance in cutover frames
  excluded; exemption fully opened; ACCEPT answering any tenure; blanket fence invalidity / "two exits only" (after the
  reader fix); D3 freshness filter; stay read from `tenure(s)` (SD-250).
- Survived (equivalent on reachable histories): the `then < held` clause (NATIVE at admission against a non-native held
  mode implies a different tenure); partial exemption opening (`mode_key` equality still guards); removing the D1/D2 run
  check in `_answers` (the D1/D2 evidence/run term also refuses; disclosed, not a pass on that guard).
- The first blanket fence-invalidity run survived because tests read validity without ancestry; re-run after the fix.

## Evidence (`7b-iv-build/evidence/`)

| Check | Result |
|---|---|
| Slice-1 affected regression | 87 modules, 1544 tests, 0 failed, max load 6.54 (`slice1-affected/`) |
| Slice 2/3 new modules | 3/3 OK; reader-fix rerun 2/2 OK (`slice2-3-new/`, `slice2-rerun/`); slices 2-3 changed no product code |
| Full SSDS suite on 5f24c2ff, `SSDS_JOBS=3` | **246/246 OK, 0 failed**, max load 8.46 (`full-suite-final.txt`) |
| Pre-fix proof | on base the jpre and jpost tests fail and the ACCEPT-answer assertion fails (`prefix/`) |
| 18 retained receipts | 0 differences base vs final; 78 old checkpoints refused and rebuilt; warm = cold (`replay/`) |
| 2 fresh 7b-iii-stage fixtures | 0 differences; 6 refused and rebuilt |
| 3 fresh 7b-iv-stage fixtures | cold = warm at 12 current-key checkpoints (`fixtures-7biv/`, `replay/new-stage-7biv-*`), produced at 0196f646 |
| Probes | T26, T14 unit leg, RQ-3 |

Protocol suite and models not run (unchanged).

## Deviations and not done

- **T14 unit leg still blocking:** after the fenced unit entry the reapplication frame exists against the effective
  structure (no tenure start, no cutover), but the fixture's REVIEW is refused REVIEW_BASIS_MINIMUM, so the integration
  stays OBLIGATION_PREDICATE_UNMET; recovery unqualified; the review-basis requirement not diagnosed.
- Narrower than the draft: T2 task relabel; T7 loss/compromise around the second unit record; T10 missing-ancestry
  UNKNOWN; T15 other-tenure and broken-basis; T16 identity-broken and unit-geometry contrasts (left to 7b-iii); T17
  NOT_SETTLED, late publication, duplicate discharge (left to L7e); T19 future-result and impossible-unit; T21 brief_for
  and issue not run.
- Not done: L9g/L10 hand-back documents; 7b-ii's human-path trial crash; PLAN rows.
- Process: fixture edited additively during slice-1 regression (7b-iv modules re-run after); slice-2 reader fix after
  the slice-3 commit; redundant background waiters.

## Three required answers

1. **Material findings:** SD-254 built, shown failing before; a pre-existing ACCEPT-answer incoherence repaired; RQ-3
   reachable (a legacy-era own frame acceptance binds k2), reported to the SD-254 owner; T26 gives REF_TARGET; T27's loss
   blocks new carriers through plan-acceptance continuity; T14 unit leg blocked at REVIEW_BASIS_MINIMUM; three guards
   redundant on reachable histories; a plain `derive()` reader without ancestry cannot see OVERTAKEN. No scientific
   findings; no agents.
2. **Realized results / gate evidence:** synthetic engineering fixture results only; no gate evidence. Examined: the
   13-file delta and owners, T1-T27 as mapped, 87-module regression, full suite, 17 mutant runs, 23 replayed histories.
   Not examined: real ledgers, production, G4/recovery, D1/D2 passing-gate routes, the narrower cells, RQ-3's resolution,
   PLAN. Materiality: anything that could change mode, tenure, binding, ACC, validity, dispatch, merit/wait or F1.
3. **Variants:** no analysis/model/parameter variants, no data, no held-out reuse. One lineage in 4 commits. Product
   changes after results: the SD-254 filter first only in condition 3 and `prospective_witnesses`; then a narrow SD-254
   skip in `_answers`, replaced (j1, an earlier tenure, was the real cause) by the general `/4` `counts_for_tenure`;
   criterion coherence with R2/SD-252. Test fixes after results: `on_merits` scope; status proposal for s2; missing
   review; distinct `recorded_at` for the second rollback; item-gate core placeholder; `publish_after_fence`; D2 entry
   policy widened; T11 expected value (assumed a fence; the equal-commit owner says no effect); T16 PublicationWaiting →
   AdmissionHalted per R8; T27 narrowed to the observed earlier boundary; D2 changed carrier owes no revising review;
   validity reader → `workflow()` after a surviving mutant. 7 probes; 16 mutants + 1 no-op in two batches. Upstream
   history bound only through retained receipts.
