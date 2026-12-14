# L9g.4 residual cases: test coverage report (Claude, D4 implementer)

Governing SSDP version 7.2.1. Clone `/tmp/claude-1000/l9g4-residual`, branch `claude/l9g4-residual`, from `662da165`; final commit `12b41b5bf783ac3ca734f9645ff0c856759e7a5a`. One file added, `orchestrator/tests/ssds/test_gate_lift_l9g4_residual.py`. Nothing under `orchestrator/src` and no plan, Manual, catalogue, register or stakeholder record was changed. No group pass, gate acceptance or closure is claimed.

## 1. Mismatches and contradictory text (read first)

No production defect is established. Two cases (#42 and S-5 #69) do not give their expected value, so neither was pinned. Items 3 to 5 need an owner's read.

1. **#42, both elements: the model's value conflicts with the accepted rule for an adverse review.**
   - History (signed Admission, `ssds-rules/1` fixtures): `X` states a route-1 uncertainty `NO_ACCEPTED_PUBLICATION`; an admitted reviewer `REVIEW(X)` `NO_PASS`; the cause drifts to `UNPARSEABLE`. Run once with an item's candidate and once with a principal's `CONTRACT` candidate (there the cause drifts before the review).
   - Expected: `(("PENDING", None), ("PENDING", None))`.
   - Observed: `X` is not pending; it ended `4 adverse review`. The item's route is `re-dispatch`, `CONTRACT` is `READY`, and no `REVALIDATE` exists. For the item this already held before the drift.
   - Accepted text agrees with the build: catalogue §10.4 (`orchestrator/docs/ssds-8.0-mechanism-catalogue.md:1406`) and the integration design's end 4 (`workplans/active/SSDS-8.0-G2-INTEGRATION-DESIGN.md:168-172`), realized at `orchestrator/src/ssds/derivation/items.py:431-432`. The model uses `NO_PASS` as shorthand for "no passing review". Owner: the G2 register's S-28 row and its model.
2. **S-5 #69: the known open question P1.**
   - History: unit `p` (with `u`) leaves `LEGACY` `s1` for `UNGOVERNED` `s2` by a legal crossing with no transition record, then integration is requested.
   - Expected: `STRUCT_MODE_MIXED`. Observed: `REJECT` with `ENACTMENT_MISSING` and `OBLIGATION_PREDICATE_UNMET`, no structural finding, carrier still pending, on `/3` and `/4`. This is the first observation of the exact `LEGACY` to `UNGOVERNED` case; it behaves like the cases P1 already lists.
3. **The Account and one docstring are wrong about 441cf5c N8.** Account §5.10 (`workplans/active/SSDS-8.0-G2-L9G-2-ACCOUNT-DRAFT.md:402-403`) and `test_gate_lift_l9g_group7::StructuralOnly` say no N8 `ABSORB` is admissible, so both "until" legs are unexecuted. That is true only of a delta that changes a kind or domain (F16). A governance-affecting *scope* delta is adopted and realigned through the real Admission, and both legs are now built.
4. **Possible gap, not settled here: agent acceptance in a carrier's frame.** If the carrier changes the subject, production reads the judged content's authors as `UNKNOWN`, so `ACCEPT` waits on "no eligible judge" unless a human qualifies for the domain. Catalogue line 866 counts an actor whose *admitted record* authored the content, and the candidate's `TASK_RESULT` is admitted. Reading R71 (`workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md:2545`) fixed this same effect for a frame `ASSESS` only. It fails closed. I worked around it in the #68 cells by integrating an authored edit first. Owner: the authorship rule (§5.10 (b)) and `workflow.judged_authors`.
5. **#27 condition 5 is never false alone.** Production reads conditions 5 and 6 from the one admitted record, and the closed form refuses a record without its quiescence list. The cell therefore shows the missing list refused at the record, then the carrier waiting with both false. "Isolated" holds for the input fault, not for production's condition vector.

## 2. Dispositions

Names without a module are in `test_gate_lift_l9g4_residual`. "suite" means the full suite at `fb4f12fb77`; I read those tests and their suite log but did not rerun them. CIP = signed Admission through integration; LIFE = signed lifecycle Admission.

| Case | | Test, or blocking owner | Expected value | Result |
|---|---|---|---|---|
| #3 el. 1 | B | `CutoverRecordForm.test_3_4_5_…` (LIFE) | `SCHEMA_RECORD` | ok |
| #4 el. 1 | B | same | `SCHEMA_RECORD` | ok |
| #5 el. 1 | B | same | `SCHEMA_RECORD` | ok |
| #5 el. 2 | B | same (bare-string run) | `SCHEMA_RECORD` | ok |
| #10 | B | `RollbackRecordForm.test_10_…` (LIFE, after a CIP cutover) | `OK` | ok |
| #14 "out of" with S-5 #74 | B | `RollbackRecordForm.test_14_s5_74_…` (LIFE) | `REF_MODE` | ok |
| #20 el. 5 | B | `TwoStays.test_20_5_…` (CIP) | `ADMIT` | ok |
| #21 el. 3 | B | `TwoStays.test_21_3_…` (LIFE after CIP) | `ENACTMENT_ROLLBACK` | ok |
| #21 el. 4 | B | `TwoStays.test_21_4_…` (LIFE after CIP) | `ENACTMENT_ROLLBACK` | ok |
| #22 | R | `test_phase_g_7bi_consumers::Consumers::test_t16_positive_gate_disclosed_unexecuted_sd257`, `::test_t16_d1_…`, `::test_t21_…`. Despite the names these are ordinary passing tests; they publish and assert `(NATIVE, k, T)` and the gate decision | `ENACT`, gated D1/D2 | suite OK |
| #23 el. 1 | B | `FrameObligations.test_23_1_and_3_…` (frame derivation over admitted records) | `frozenset()` | ok |
| #23 el. 3 | B | same, D4 without a gate | `{ACCEPT(s)}` | ok |
| #24 el. 1 | B | `UnitWaits.test_24_1_…` (CIP, unit form) | `PENDING` | ok |
| #25 el. 2 | B | `CutoverRecordForm.test_25_2_…` (LIFE) | refused: `AUTH_ACTOR` | ok |
| #27 condition 5 | B | `UnitWaits.test_27_…` (LIFE and CIP); limit in §1 item 5 | `PENDING` | ok |
| #28 el. 2 | B | `ConditionTwo.test_28_2_…` (CIP) | `False` | ok |
| #32 el. 1 | B | `ConditionTwo.test_32_1_…` (CIP) | `False` | ok |
| #32 el. 2 | B | `ConditionTwo.test_32_2_…` (CIP) | `False` | ok |
| #39 | B | `ItemInterim.test_39_40_3_41_3_…` (CIP) | `("INTEGRATE", [])` | ok |
| #40 el. 3 | B | same | integrates | ok |
| #40 el. 4 | B | `ContractInterim.test_40_4_41_4_…` (CIP) | integrates | ok |
| #41 el. 1 | B | `ItemInterim.test_41_1_…` | `PENDING`, no route | ok |
| #41 el. 2 | B | `ContractInterim.test_41_2_…` | `PENDING`, no route | ok |
| #41 el. 3 | B | `ItemInterim.test_39_40_3_41_3_…` | `PENDING`, no route | ok |
| #41 el. 4 | B | `ContractInterim.test_40_4_41_4_…` | `PENDING`, no route | ok |
| #42 el. 1 | X | G2 register S-28 row and model; `items.py:431-432`, catalogue `:1406` (§1 item 1) | `("PENDING", None)` | observed: ended `4 adverse review` |
| #42 el. 2 | X | same | `("PENDING", None)` | observed: ended `4 adverse review` |
| #45 | B | `TwoUncertainParts.test_45_…` (signed Admission, both parts integrated) | `(True, True)`: nothing carried | ok |
| #46 | B | `CarriedOnceMore.test_46_…` (hand-built ledger) | `[]` | ok |
| #47 | B | `CarriedOnceMore.test_47_…` (hand-built ledger) | `[]` | ok |
| #48 | B | `CarriedOnceMore.test_48_…` (hand-built ledger) | `[]` | ok |
| S-5 #62 unit leg | B | `UnitWaits.test_s5_62_…` (CIP) | `False` (wait, `ENACTMENT_CUTOVER`) | ok |
| S-5 #63 | R | `test_gate_lift_l9g_group7::Replay::test_group7_and_a10_replay_receipts`, RP-63.1, RP-63.2, RP-63.3: integrates at minimum `PARTIAL`; integrates when `RECONSTRUCTED`; otherwise `missing == (1,)` and `("REJECT", {"ENACTMENT_CUTOVER"})` | as quoted | suite OK |
| S-5 #68 el. 1 | B | `DesignatedStatus.test_s5_68_the_designated_…` (CIP) | `PARTIAL` counts | ok |
| S-5 #68 el. 2 | B | `DesignatedStatus.test_s5_68_another_…` (CIP) | `OPAQUE` | ok |
| S-5 #69 | X | P1, the G2 S-5/GL owner: `SSDS-8.0-G2-L9G-DETAILING-DRAFT.md:350`, hand-back `:447` and S14; code at `derivation/mode_moves.py:212` | `STRUCT_MODE_MIXED` | observed: `ENACTMENT_MISSING` |
| S-5 #71 el. 1, `UNGOVERNED` source | B | `UngovernedSourceFrame.test_s5_71_1_…` (LIFE, then CIP; `/3`) | `ENACTMENT_FRAME` | ok |
| S-5 #71 el. 2, `UNGOVERNED` source | R | the `Replay` test above, RP-71.2-U: both wrong frames refused `ENACTMENT_FRAME` | `ENACTMENT_FRAME` | suite OK |
| S-5 #73/#78, unit-exit control | B | `UnitExitDomain.test_s5_73_78_…` (carrier derivation); see §3 | `STRUCT_DOMAIN_RELEASE`, built as `SCHEMA_UNSUPPORTED` | ok |
| S-5 #79, composed return | R | the `Replay` test above, RP-79d: second entry refused `{"ENACTMENT_RELEASE"}` until the actual source's release, then integrates; cold replay equal | as quoted | suite OK |
| D34, assembly rerun | R | see §4 | reruns pass | suite OK |
| 441cf5c N8 "until adopted", scope delta | B | `StructuralOnlyUntil.test_441cf5c_n8_until_adopted` (signed `ABSORB`) | `ok = F` until adopted | ok |
| 441cf5c N8 "until realigned", scope delta | B | `StructuralOnlyUntil.test_441cf5c_n8_until_realigned` | `ok = F` until realigned | ok |
| 441cf5c N8 "until adopted", the Account's kind delta | X | A12 / F16: no record expresses the old owner's release, `derivation/structural.py:214-215` | adopted | fails closed `SCHEMA_UNSUPPORTED` |

**Counts by row: 5 R, 35 B, 4 X.** #78's positive move stays with SD-111, as your request already states.

## 3. What each cell does and does not show

- **Controls.** Every negative cell holds a positive control on the same history, except those covered by the mutations below.
- **Mutations tried** (in memory only; no file changed):

| Mutation | Cell | Result |
|---|---|---|
| The first NATIVE stay decides the origin | #21 el. 3, el. 4 | both fail, as they should |
| The same | #20 el. 5 | still passes: both stays left a `LEGACY` subject, so the expected `ADMIT` holds either way. It is a positive case and the control for #21 |
| Carry already-recorded uncertainties | #45 | fails |
| Read every iteration, at the cause it stated | #46 | fails |
| Read every iteration, in the current state | #46 | still passes: the ended iteration currently states no uncertainty. The cell guards the first form only |
| Read the first integration | #47 | fails |
| Read the first result | #48 | fails |
| Treat "no current uncertainty" as drift | #39, #40 el. 3-4, #41 el. 3-4 | fail |

- **#46 to #48** use hand-built ledgers, read by the real derivation and Admission's template-5 clause. #47's earlier integration cannot be admitted since SD-227. #46 and #48 reuse those histories, and I did not try signed ones.
- **#24 el. 1** is the unit form. In the subject form, a new iteration without its own record requests no cutover at all, so it cannot wait on condition 6.
- **S-5 #73/#78.** The refusal set is exactly `{SCHEMA_UNSUPPORTED, STRUCT_MODE_MIXED}`. I had written only the first; the run showed the second. I accepted it because `derivation/structural.py:220-221` gives that code to any cross-mode move with no legal crossing. So that second code was observed first and justified after.
- **#42's underlying rule** has two extra cells, with no review at all: `X` stays pending with no route. They are labelled as not being #42.

## 4. The revision-11 assembly rerun (D34)

D34 names no test list. Its source (`SSDS-8.0-G2-L9G-DETAILING-DRAFT.md:330`) says the F-W1 merged reruns already passed and "only revision-11 assembly rerun remains owed", and an earlier draft (`10111c64`, line 268) calls it "rerun affected imports". My reading of what that covers, with the suite's record at `fb4f12fb77`:

| Module | Suite record |
|---|---|
| `test_gate_lift_l9e_reruns` (L9e-R8's selected reruns) | 61 tests, OK |
| `test_phase_g_7a_derived`, including `Revalidation::test_cutover_uses_revision11_review_recovery_and_carries_its_revocation` | 16 tests, OK |
| `test_gate_lift_g2r11_*`, `l7e`, `l7f_contract`, `l9b`, `l9c`, `l9c_derivation`, `l9d_*` (the imported modules) | all OK |

So yes: the full suite at `fb4f12fb77` already ran them. F-W1 and revision 11's assembled tree are both ancestors of that commit. Since then, `662da165` changed only three test files and no source. If D34's owner meant a narrower or wider list, that is not recorded.

## 5. Not done

- No full suite, no whole large module and no rerun of the R tests.
- No signed version of #46 to #48; no subject form of #24 el. 1 or #27 condition 5 beyond the notes above.
- #42, S-5 #69 and the N8 kind delta are not pinned to what production does.
- No plan, Account or hand-back text was corrected; §1 items 1 to 4 are for their owners.
- Nobody independent has checked the new cells.

## 6. Answers asked for

**Material findings.** §1, items 1 to 5. I launched no agents.

**Realized results and gate evidence.** Yes: I ran software tests and prepared gate-lift test evidence. No scientific results were produced, run or reviewed. Examined: the new module's cells, the scratch probes for #42 and S-5 #69, the mutations above, the R tests' bodies, and the suite's summary at `fb4f12fb77`. Not examined, so nothing here speaks to it: the rest of the suite's logs, every other row of the hand-back, installed or live behaviour, real ledgers, and performance.

**More than one variant.** Not of an analysis, pipeline, preprocessing, model or parameter, and no data or held-out set was used. Tests did change after I saw results. The known count is four fixture or helper repairs (an invalid run shape; a token parser; a scope naming a missing file; unknown authorship in #68, in three tries) and two changed assertions (S-5 #73/#78's second code; N8's affected set, which also holds `ssds.unclassified`). The mutations were nine patch-and-cell pairs, one of them in two forms. The choice was always whether the cell ran the stated history; no expected value was taken from output except the second code disclosed in §3. All work is this one session's, part of it before a context summary, so the count is a lower bound for small edits.

## 7. Run record

`PYTHONPATH=src /tmp/claude-1000/ssds-runtime-20261115/bin/python -B -m unittest -v tests.ssds.test_gate_lift_l9g4_residual`, at the committed bytes: 30 tests in 549 s, OK. Logs and scratch scripts: `/tmp/claude-1000/l9g4-residual-scratch/` (`final.log`, `mut.log`, `mutate.py`, `probe_42_69.py`). Bundle: `/home/samjin/agent-skills/scientific-software-development-system/scratch-l9-2026-11-20/claude-l9g4-residual.bundle`.
