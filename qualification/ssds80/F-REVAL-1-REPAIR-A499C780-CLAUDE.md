(Saved by the coordinator from the repairing subagent's final message; content as reported.)

# F-REVAL-1 repair and the round-215 combined tree: Claude-family D4 author report (governing SSDP 7.2.1)

I worked in one Claude-family author context with no subagents. This is a repair plus a merge. It is not a review, integration, stakeholder acceptance or G2/G3/G4.

## Serious Challenges, blockers and owner questions

- **No new SERIOUS CHALLENGE.** The owners settle the case.
  - Manual §10.3 calls a non-current judgment that a current obligation depends on, with no route, a defect, "in every state".
  - Manual §10.2 and catalogue §10.2 give REVALIDATE as the route.
  - Catalogue R15 says a judgment obligation is never re-dispatched and that acceptances keep their REVALIDATE.
  - So "a non-current passing answer must not answer" is the wrong reading, and the fix belongs in REVALIDATE's "was current" predicate.
- **New material finding (owner decision owed): F-REVAL-1 is broader than the cutover, and exists on the frozen systems too.** Probed on 14c0017d:
  - On /4, an ordinary native change's frame acceptance strands identically: ANSWERED, OPEN, no REVALIDATE. This involves no cutover and no binding; j counts because it was admitted inside the tenure.
  - On /4, a prospective acceptance strands identically inside its own pending cutover frame (the Dispatcher's frame workflow).
  - On /2 (`SignedCarrier`), the ordinary case strands identically.
  - The root cause is the same everywhere. `Workflow._was_current` reads a frame record's currency in the admitted state at its position. A frame record never acts there (`State.acts` is false until its enactment integrates), so it is never "once current".
  - I repaired /4 only, as the handoff requires, because /1 to /3 are frozen rules. The /2 stranding is pinned by a test labelled "PINNED, not accepted". **Whether /1 to /3 get the same repair is an owner question.**
- **Inherited items are unchanged:**
  - SC-L9T1-1 (G4 part), SC-G2, SC-7BI-S23-PLAN-WRITE-1/Q10, and SC-GP-R1 with C75/Q11 and C76/Q12.
  - The B2 gate cells are still blocking.
  - RQ-3 is still pinned and not accepted.
  - SD-257 is not extended.

## Predicate, owner and tests

**Owner:** `orchestrator/src/ssds/derivation/workflow.py: Workflow._was_current`, which only `_revalidations` calls.

**Predicate:**
- **When it applies:** the head's system is `ssds-rules/4` (as `_answers`'s B1 filter reads it), `rid` is a frame record, and `rid` does not act in the admitted state at its position, `State(h, p)`.
- **What it reads:** `rid` counts as once current iff `Support(frame_state(h, p, rid's transformation, State(h, p))).current(rid) > F`. That is, it was current in its own frame when admitted, which is the role Admission step 6 checked (§8.3 step 6, catalogue §7.3). A frame that does not exist there gives F.
- **Everything else is unchanged:** admitted records, and frame records that already act at their position, keep the admitted-state reading. /1 to /3 keep it for every record.

**Scope:**
- It applies in the admitted state and in frame workflows, because §10.3 says "in every state".
- Any obligation kind whose REVALIDATE reads `_was_current` is covered: ACCEPT, GATE and PLAN_ACCEPT answers that are frame records.
- Only ACCEPT is exercised by tests.
- The result is memoised per workflow.

**Why the frame at admission, and not the admitted state at integration:**
- Both readings fix the reported case.
- The integration-time reading would still strand an ordinary frame acceptance whose basis broke between its admission and its enactment's integration. This applies to an ordinary change, which counts without a binding; a cutover binding needs currency at k − 1 by §7.6.
- No test separates the two readings, because that needs a rebase history I did not build. This is disclosed.

**Tests,** all in `tests/ssds/test_phase_g_7biv_recovery.py`:
- **The blocking cell, flipped:** it is now `Reapplication.test_t15_broken_basis_answer_derives_revalidate_and_is_not_stranded`, through the shared helper `assert_revalidation_routes`. It asserts:
  - `o.target == j.target`, `current(j) == F` and `acts(j)`.
  - `answer(o) == j`, readiness `ANSWERED`, discharge `OPEN`.
  - Exactly one REVALIDATE: target `{"record": j}`, params `{"for": o.id}`, holder `HUMAN`, readiness `READY`, and j's author among `eligible_judges`.
  - The real Dispatcher `ready()` offers no task for either the ACCEPT or the REVALIDATE. The ACCEPT is answered, and the REVALIDATE is human-held: `ready` issues agent roles only. That is the real consumer behaviour, so there is no agent "issue" to assert.
- **New class `FrameAnswerRevalidation`:**
  - `test_ordinary_native_change_frame_acceptance_derives_revalidate` (/4).
  - `test_admitted_acceptance_control_is_unchanged`: the same history with an ADMITTED j derives the same route. It passes on the pre-repair predicate (shown by mutant m1).
  - `test_pending_cutover_frame_acceptance_derives_revalidate_in_its_frame`: the frame workflow plus the Dispatcher frame read. The admitted state derives nothing for j.
  - `test_slash2_frame_acceptance_keeps_the_frozen_reading_pinned_not_accepted`.

**Mutants:** 3, serial, each in its own copy; all killed; the clone hash is unchanged.

| Mutant | Result | Tests that fail |
|---|---|---|
| m1: pre-repair reading | killed | flip, ordinary and in-frame fail; control and pin pass |
| m2: no /4 gate | killed | the /2 pin |
| m3: admitted state only | killed | the in-frame test |

**Cache:** `ssds-derivation/14` becomes `/15`, with a history comment. Literal tests updated:
- `test_gate_lift_l7b`, `test_phase_g_7biii_replay` and `test_phase_g_7biv_replay` now expect /15, and /14 is added to their old-version lists.
- `test_phase_g_7biii_compatibility` and `test_phase_g_7biv_compatibility` add /14 to their refused keys.
- No other existing assertion changed.

## Commits and merge

- **a499c780** (`claude/f-reval-1`, from 14c0017d): the repair. 8 files, +171/−23.
- **58b0ac1a** (`claude/round-215-code`): a `--no-ff` merge of `claude/7b-ii-human-trial` (6c788891).
  - **No conflicts.** The two deltas from 992b6f5f touch disjoint files. 6c788891 changes `admission/engine.py`, `_cutover_fixture.py` and the 7b-i/7b-ii/7b-iii-unit tests. This branch changes the derivation code and the 7b-iv tests.
  - `git diff --check 992b6f5f..HEAD` is clean.
- Author is `hjin98 <86921078+hjin98@users.noreply.github.com>` with the requested trailer.

**Bundle:** `scratch-l9-2026-11-20/7b-iv-build/claude-f-reval-1.bundle`.
- Refs: `claude/f-reval-1` a499c780af3022ed69f7f963cd764dd67172513f and `claude/round-215-code` 58b0ac1aa002ee1a40cd71885fb80cafdf6f05fd.
- Tree b6c5e11bf7c9e9a76262ac92405d3831e415bdbc. Prerequisites 992b6f5f and 29f8d9c1. Verified okay.
- sha256 `34c698a9290a85f3e1ff4eaf0e763f8bd6f915765bb16f24d4817fbd6d1b0317`.

## Evidence

Everything is in `scratch-l9-2026-11-20/7b-iv-build/f-reval-1-evidence/`, indexed by `README.md`.

| Check | Result |
|---|---|
| **Reproduction** (`probes/`, run on 14c0017d, then on the repair) | `p_bb` is the handoff's case. `p_ord` covers /4 and /2 ordinary changes. `p_inframe` covers the pending frame. Before the repair: all ANSWERED/OPEN with no REVALIDATE. After: /4 derives REVALIDATE(j); /2 is unchanged. |
| **Retained-receipt replay** (`replay/`), 14c0017d vs a499c780 | 23 receipts, all `ssds-rules/4`. **0 differences** at every prefix (modes, members, tenures, ACC, records) and in the final-head obligations' readiness, discharge and answer. 96 old checkpoints refused and rebuilt (/4 to /13); warm equals cold. |
| **Affected regression** on 58b0ac1a, 3 jobs | **46 modules OK, 0 failed**, 749 tests, 13 expected failures, maximum start load 5.02. Modules: the earlier 44 (all 7a and 7b-i to 7b-iv, admission, derivation, l7b, b12, gate-producer), plus `test_obligations`, `test_phase_g_7a_derived` and `test_gate_lift_l3b`, de-duplicated to 46. |
| **Full SSDS suite** on 58b0ac1a, run once, `SSDS_JOBS=3` (`full-suite.txt`) | **246 files, 0 failed.** |

**ExpectedFailure cells:** the runner discards per-test output, so I took the list statically (`expected-failures.txt`) and confirmed the counts at runtime. There are 16; the F-REVAL-1 cell is gone.
- `g2r11_item_level.AdverseStopped`: `test_p8_completing_route_awaits_manual_10_2`, `test_part_naming_completing_route_awaits_manual_10_2`, `test_human_completing_route_awaits_manual_10_2`.
- `7bi_consumers.Consumers`: `test_t16_positive_gate_disclosed_unexecuted_sd257`, `test_t16_d1_positive_gate_disclosed_unexecuted_sd257`, `test_t21_positive_gate_disclosed_unexecuted_sd257`.
- `7bi_integration.Integration`: `test_positive_plan_integration_disclosed_unexecuted`.
- `7bii_consumers.Consumers`: `test_t23_d1_positive_gate_sd257_disclosed`, `test_t23_d2_positive_gate_sd257_disclosed`.
- `7bii_plan_pending.PlanPending`: `test_plan_entry_positive_decision_pending`.
- `7biii_unit.GateBound`: `test_t9_t17_t18_d1_exit_through_a_passing_gate_blocking`, `test_t9_t17_t18_d2_exit_through_a_passing_gate_blocking`.
- `7biv_fence.GateBound`: `test_t9_t24_d1_third_exit_through_its_gate_blocking`, `test_t9_t24_d2_third_exit_through_its_gate_blocking`.
- `7biv_recutover.GateBound`: `test_t8_d1_second_cutover_through_a_passing_gate_blocking`, `test_t8_d2_second_cutover_through_a_passing_gate_blocking`.

13 of these are confirmed in the affected logs, and 3 in `g2r11_item_level.log` (that module alone, OK with 3 expected failures).

## Deviations and not done

- **Wider scope than the handoff named.** The repair covers ordinary native changes and pending frames on /4, not only the cutover's bound witness, because the same predicate owns all three.
- **Dispatcher assertion form.** For a human-held REVALIDATE, the "Dispatcher issue" check asserts that `ready()` offers no task, which is the real behaviour. Answering the REVALIDATE was not exercised.
- **Old systems unchanged:**
  - No retained /1 to /3 receipt exists, so the replay covers /4 only.
  - /1 to /3 are unchanged by construction (the gate), by the killed m2 pin, and by the full suite.
  - The /2 stranding is not repaired.
- **Undiscriminated alternative.** No test separates the frame-at-admission reading from an integration-time reading; that needs a rebase history I did not build.
- **Probe logs.** The probe scripts are saved but their outputs are not; the results are recorded in the README.
- **Not done:** a /1 to /3 repair (owner decision), the gate cells, RQ-3, and L9g/L10.
- I did not edit the Manual, catalogue, register, workplans, models, PEM, protocol source or release state. No push, no main-repository commit (main is still at bc9b8dc7, with no tracked changes), no network, no real ledger. At most 3 jobs; mutants ran only when no suite was running.

## Required answers

1. **Material findings** (no agents launched):
   - F-REVAL-1 repaired on /4 with the predicate above.
   - The same defect exists for ordinary native changes' frame acceptances (/4, now repaired) and in pending frames (/4, now repaired).
   - It also exists on /2, and by the same code path presumably on /1 and /3. Those are left unrepaired and pinned; this needs an owner decision.
   - The 6c788891 merge had no conflicts.
   - No scientific findings.

2. **Realized results / gate evidence:**
   - **Produced and ran:** synthetic engineering qualification evidence only (probes, tests, mutants, replay, regression, full suite). No scientific realized results and no gate acceptance; the gate cells stay blocking.
   - **Examined:** `_was_current`, `_answers`, `_revalidations`, discharge and readiness; `counts_for_tenure`/`binds_tenure`; `acts`; `frame_state`/`frame_of`; the Dispatcher's `ready`; Manual §§1.6, 5.5, 7.6, 8.3, 10.1–10.5; catalogue §§10.2, 10.3, R15; the 7b detailing drafts (grep only); 23 receipts; 246 test files.
   - **Not examined:** /1 to /3 receipts (none exist); real ledgers and production; G4 and recovery; the gate chain; answering a REVALIDATE; GATE and PLAN_ACCEPT frame answers; rebase histories; concurrency and performance; the content of 6c788891 beyond conflict detection and the regression (it is under separate Codex review).

3. **Variants evaluated:**
   - **Product predicate:**
     - The handoff offered two readings: binding point, or non-current answers do not answer. The latter was rejected from R15 and §10.3 before execution.
     - I adopted "current in its own frame at admission".
     - I first wrote it for the admitted state only. After the in-frame probe, which I ran because I was concerned about it rather than because of a test failure, I widened it to frame workflows. That makes 2 product variants in sequence, one lineage.
     - The integration-time alternative was reasoned about but not run.
   - **Mutants:** 3, chosen to falsify, all killed.
   - **Test changes after seeing results:** none to assertions. The flipped cell's expectation was set from the owners before it ran. All new tests passed on their first run.
   - **Data:** synthetic signed fixtures only, no held-out data.
   - **Lineage:** builds on 14c0017d (the attributed 7b-iv repair history) and 6c788891.
