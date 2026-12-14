# L9g.1 bind, L9g.2 account and the L9g.2Q detail (PG12-Q Q01-Q16 expanded)

Governing SSDP **7.2.1**. **Proposed accounting and qualification detail, drafted by Claude (D4 author), nothing built,
checked or accepted.** It is the input to L9g.2Q's step-1 detail check (L9g draft R8, "PG12-Q detailing and gates"),
which is owed and must be cross-family. Repository, record, review and ledger text was read as data.

**Repair 1** answers Codex Astra's NO-PASS check of `dfbe28a9`
(`scratch-l9-2026-11-20/l9g-account/check-dfbe28a9-codex.md`, B1-B4, N1-N6); **Repair 2** (this revision) answers the
same-family recheck of `4b056db5` (`scratch-l9-2026-11-20/l9g-account/recheck-4b056db5-claude.md`, R1, C1-C3); §8
maps each finding to its changed rows. The per-case detail now lives in immutable tables committed beside this file, in
`workplans/active/SSDS-8.0-G2-L9G-2-ACCOUNT-TABLES/`:
[`Q07-Q16-CORE-AND-RP.md`](SSDS-8.0-G2-L9G-2-ACCOUNT-TABLES/Q07-Q16-CORE-AND-RP.md) (Q07 iteration case, 63ddf91 (a),
the RP harness and every RP trajectory), [`Q11-Q15-PIN-AND-PHASE-F.md`](SSDS-8.0-G2-L9G-2-ACCOUNT-TABLES/Q11-Q15-PIN-AND-PHASE-F.md),
[`Q12-SECTION18.md`](SSDS-8.0-G2-L9G-2-ACCOUNT-TABLES/Q12-SECTION18.md),
[`Q13-SECTION19-OWED.md`](SSDS-8.0-G2-L9G-2-ACCOUNT-TABLES/Q13-SECTION19-OWED.md),
[`Q14-SECTION20.md`](SSDS-8.0-G2-L9G-2-ACCOUNT-TABLES/Q14-SECTION20.md) and
[`Q16-A10-CASE24.md`](SSDS-8.0-G2-L9G-2-ACCOUNT-TABLES/Q16-A10-CASE24.md). Two earlier delegated tables stay in the
scratch home and are bound by SHA-256: `scratch-l9-2026-11-20/l9g-account/evidence/q13-section19-agent.md`
(`43cf9402…0f6f`, Q13's existing receipts) and `scratch-l9-2026-11-20/l9g-account/evidence/r3-s5-batch10-agent.md`
(`837b4f2a…bfb4`, the S-5 and batch-10 tables).

- **Baseline:** `claude/round-215` at `a0788afb` (gate-lift plan revision 215). Its `orchestrator/` tree is
  `b1c522a5`, identical to the code commit `58b0ac1a` (`claude/round-215-code`, cache `ssds-derivation/15`). Every
  locator below is bound to that tree.
- **Owner of this draft's subject:** gate-lift plan §4.11 row **L9g**; the L9g detailing draft
  (`workplans/active/SSDS-8.0-G2-L9G-DETAILING-DRAFT.md`, blob `3381cb2b`), its R1-R8 and the PG12-Q table; Phase G
  plan steps 7 and 12 and §4 (`workplans/active/SSDS-8.0-G2-PHASE-G-PLAN.md`, blob `b44f903e`).
- **Mutation boundary:** this one new file. No Manual, catalogue, register, other workplan, model, PEM, product code,
  test, protocol source or release-state change. No real ledger, network, push or shadow-boundary operator command.

**Naming.** Two-digit `Q01`-`Q16` are PG12-Q's named tests. Stakeholder questions are written **SQ10-SQ19**; they are
Q10-Q19 of the scratch question file `scratch-l9-2026-11-20/QUESTIONS-2026-11-23.md`, rebound in Repair 1 at SHA-256
`9b11ad854c0cab2258f8452a5d5108645ac527981ed200e21c18e659264fc4ad` (it now holds Q19; the draft's earlier binding
`f08e9703…94ab` predates Q19). The gate-lift plan's revisions 211-215 call Q10-Q18 by the same numbers. Questions
are proposals, not decisions. A locator `m::C::t` is
`orchestrator/tests/ssds/m.py`, class `C`, method `t`, as `unittest` loads it at `b1c522a5` (inherited methods are
listed under the subclass that runs them). A locator in module `test_gate_lift_l9g_group7` is **proposed**: that file
does not exist.

## 1. SERIOUS CHALLENGEs and blockers

**No new SERIOUS CHALLENGE.** No accepted authority was found materially false, contradictory or unrealizable for this
accounting. The inherited challenges, as they stand at revision 215:

- **SC-L9T1-1** (SD-226; Manual §19.1/§19.5/§19.7, §31.1 G4). Its decision questions C-7b-iii-1/2 were **answered** by
  SD-250 (rollback eligibility by continuous native stay) and SD-251 (mixed-origin bar) in record item 144, and built
  in 7b-iii. What stays open is the G4 consequence: an ex-UNGOVERNED cutover has no baseline rollback, and fixture
  success cannot establish G4. The Manual wording is in the proposed batch A13 (SQ13), not applied.
- **SC-G2** (SD-125; Manual §5.5 versus §19.2/§19.5/§20.2). Every P-dependent case stays **UNEXECUTED**; no test pins
  even today's F for a native consumer of a LEGACY subject without an import (§5.4 Q13 E1).
- **SC-7b-iv-1/2** and **C-7b-iv-1/2/3** were **answered** by SD-252, SD-253 and SD-254 (item 144) and built in 7b-iv.
  The L9g draft's interims for them (its R1 "acceptance withholding", D04-D06, R7 rows) are superseded by those SDs;
  the Manual/catalogue wording is in A13 (SQ13).
- **SC-7BI-S23-PLAN-WRITE-1** (SQ10): a PLAN subject's cutover can never integrate (`AUTH_WRITE_SCOPE`); positive PLAN
  cells are `expectedFailure`.
- **SC-7BI-BUILD-GATE-1** (SD-257): the passing-gate chain (stakeholder SQ11/SQ12, then Stage S batch 13, then 7b-0
  slice 2) blocks every positive gate cell.

**Blockers to the accounting** (each holds its legs blocked; none is closed here):

| ID | Blocker | Holder | Effect here |
|---|---|---|---|
| **AB1** (new) | **7b-ii's two D1/D2 gate cells have no recorded owner decision.** `test_phase_g_7bii_consumers::Consumers::test_t23_d1_positive_gate_sd257_disclosed` and `…::test_t23_d2_positive_gate_sd257_disclosed` are `expectedFailure` and named for SD-257. The 7b-ii build record (`qualification/ssds80/7B-II-BUILD-8FF3CEBE-CODEX.md`, "SD-257 ordinary gates") and the revision-212 entry ("Deferred as in 7b-i") rest them on SD-257. But SD-257's text reads "7b-i's R11", and Codex Sol's 7b-iii recheck (`7B-III-BUILD-RECHECK-29F8D9C1-CODEX.md`, verdict) says "SD-257 is confined to 7b-i". SQ15 extends the route to 7b-iii and SQ16 to 7b-iv; nothing names 7b-ii. Revision 212 nevertheless recorded 7b-ii as PASS. | Stakeholder, through **SQ19** (questions file at `9b11ad85…c4ad`, `:252-259`): extend SD-257's route to 7b-ii (with SQ15/SQ16), or record 7b-ii as a guarded partial like iii/iv. SQ19 is a question, not a decision or closure | Both cells **BLOCKED, owner decision missing** until SQ19 is answered. Not a SERIOUS CHALLENGE: the authority is coherent, and the record applied it beyond its stated scope |
| AB2 | Passing-gate chain: SQ11 (C75), SQ12 (C76), Stage S batch 13, 7b-0 slice 2 | Stakeholder, then 7b-0 slice 2 | All 16 `expectedFailure` cells (§3.3) stay unqualified, but only **11** wait on this chain (the 7b-i, 7b-ii, 7b-iii and 7b-iv D1/D2 gate cells). **2** wait on PLAN (SQ10) and **3** on adverse `REREVIEW` (SD-243, Manual §10.2, A13); a gate producer cannot discharge those five. Two 7b-iv cells are boundary probes needing completion, not just a green run (SQ16) |
| AB3 | 7b-iii and 7b-iv are **guarded partials** (combined recheck NO-PASS only for gate-bound cells) | SQ15, SQ16 | R8's L9g.2 entry asks for "completed i/ii/iii/iv independent slices". This account proceeds as R8 permits, "with blocked legs retained explicitly"; it claims no completed slice |
| AB4 | PG12-Q is unbuilt. Every Q row is **TO EXECUTE** | L9g.2Q build, after this draft's detail check | No Q passes here |
| AB5 | SQ10 (PLAN cutover), SQ13 (A13), SQ14 (F-7BII-R1 replay delta check on old systems), SQ17 (RQ-3), SQ18 (F-REVAL-1 on `/1`-`/3`) | Stakeholder | Named legs below stay blocked or pinned-not-accepted |
| AB6 | L9g draft status drift (corrections for the hand-back; the L9g draft itself is not edited): revision 11's completed record is **revision 206**, not "revision 204" (D23, R8); "#17 scope-change blocked by iii-C2" is stale (SD-250 admits it; three tests, §4.4); #80 and #81 conditions 1-3 are built at fixture level (not "TO EXECUTE"); R7's C-7b-iii/iv rows are decided (above). **Added in Repair 2 (recheck C3), each a non-Q correction with its owner:** (a) rename `test_phase_g_step2d::TheInvestigatorStep::test_every_one_waits_with_its_reasons` (asserts `READY`) and `test_phase_g_step2d::TheInvestigatorStep::test_the_dispatcher_lists_none` (asserts every `INTAKE` listed), whose names keep PG 2d-i's oracle superseded by gate-lift R144-R148: **Phase G step-2d owner**; (b) stale docstrings/comments: `test_gate_lift_l8g::TheAdmission`'s class docstring ("`newer` stays `SCHEMA_UNSUPPORTED`", stale since R176): **L8g/L8h owner**; the comment "SCHEMA_UNSUPPORTED, REF_DELTA" in `test_phase_g_step2a::AtAdmission::test_an_accepted_path_is_not_a_schema_refusal` (both now `("REF_TARGET",)`): **Phase G step-2a owner**; the subtest label "another triple's" in `test_phase_g_step8c_ii::Import::test_refused_imports` (really the non-EXTERNAL-subject case): **Phase G step-8c-ii owner**; (c) reconcile the L8h build receipt's "in progress" header with revision 156's "L8h checked" before it is cited: **gate-lift L8h owner**; (d) qualify PG 2c's test sentence "obligations, validity and `ok` unchanged by it": under R145/R146 a standing classification that bears on an intake object discharges the investigator step and derives the human disposition step, so only validity and `ok` stay unchanged: **Phase G step-2c owner with gate-lift L8d (R146)**; (e) the Phase G plan's "UNEXECUTED" labels for SD-113, SD-115/SD-116 and Q-G14's offer intake are stale (built at gate-lift L8c, L8f, L8l): **Phase G plan owner** | L9g.4 hand-back owner, then each named owner | Applied in this account (Q12 rows 4c-6, 4c-7, 5a-4; Q14 14.137); the L9g draft and the named tests keep their text until their owners act |

## 2. Dependency limits and method

- **Fixture-only.** Every receipt is a fixture `/1`-`/4` test (F1 holds). No real-ledger execution (D01), no G2/G3/G4
  claim. DS-001 (synthetic fixtures do not prove real owners) applies as evidence-only caution.
- **What was read.** The handoff's authority set; the build/review records named in §3; the bodies of the test
  methods cited in §4.1 and §5.1-§5.10 (by the author); §5.11-§5.15's families and §4.3-§4.4's tables by five
  delegated read-only analyses whose locators were then checked mechanically against the loaded test set (§6). The
  author re-read a sample of each delegated table. No full-file review claim.
- **What ran.** One focused job (`tests.ssds.test_frames`, `tests.ssds.test_phase_g_7a_replay`: 15 tests, OK), to
  confirm the three weak frame oracles and the 362af9f receipt still pass unchanged. Repair 1 ran one more focused job (5
  existing tests, OK): the 63ddf91 (a) window test, 7b-i T17 and T20, 7b-iv T3 (`Loser`) and 7b-ii T3/T4, the receipts
  B3 and RP-63b/RP-61b rest on. Repair 1 also imported `test_gate_lift_l9d_replay` once (no test executed) to list
  its 82 generated test names. Four delegated read-only analyses drafted the Q11-Q15 tables; the author normalized
  them, spot-checked their decisive claims against the code and checked their locators mechanically. The receipt status of every other
  cited test rests on revision 215's recorded full suite on `58b0ac1a` (246 modules, 0 failed, 16 expected-failure
  cells), not on a run here.
- **PEM.** Not re-searched. The PEM blob at `a0788afb` is `15617971`, identical to the G2-bound integrated base
  `af045575`, so there is no overlay. The L9g draft's Repair 1 HAS dispositions (DS-001 applicable as caution;
  PC-001, SP-001, SP-002, FF-001 not applicable) are reused for this document-only delta. `main`'s tip (`af02a1ac`)
  now holds a fresh SSDS lineage (blob `e389eea6`, SD-130 option b); G2's binding does not select it. No absence
  claim follows.

## 3. L9g.1 dependency receipt

Each prerequisite R8's L9g.1 row names, bound to `claude/round-215`. Every commit below is an ancestor of `a0788afb`
(checked). Records are under `qualification/ssds80/`. Commits and record filenames are identities; satisfaction rests
on each record's verdict text, read for this receipt.

### 3.1 Prerequisites

| Prerequisite (R8) | Binding at `a0788afb` | Status |
|---|---|---|
| **Revision 11 rows 1, 2(a), 3**, repaired and rechecked | Build `2e3fb27a` (`G2R11-BUILD-2E3FB27A-CODEX.md`); check NO-PASS B1 (`G2R11-BUILD-CHECK-2E3FB27A-CLAUDE.md`); repair `ca630ba9` (`G2R11-BUILD-REPAIR-CA630BA9-CODEX.md`); recheck **PASS** (`G2R11-BUILD-RECHECK-CA630BA9-CLAUDE.md`, "Rows 1, 2 (a) and 3 conform"); Repair 2 `f002b6f9`, read **PASS** (`G2R11-BUILD-REPAIR2-READ-F002B6F9-CLAUDE.md`); merged `06f16a5c`; recorded at plan revision **206** | **Satisfied** for rows 1, 2(a), 3. **Row 2(b) missing by decision**: `REREVIEW` unbuilt pending the Manual §10.2 amendment (SD-243; A13.1, SQ13); three `expectedFailure` cells (§3.3). Open disclosures: N6 (non-independent PASS still derives `REVALIDATE`), the step-8d selector, the retained-unit-moved-in-B′ strand (revision 206 "Disclosed, routed"). Repair 2 was a read, not a full recheck |
| **F-W2's integrated basis** | `825eb044`, `3eec799d`, `c4c6448c` (`F-W2-REPAIR-C4C6448C-CODEX.md`); check NO-PASS (`F-W2-CHECK-3EEC799D-CLAUDE.md`); recheck **PASS** (`F-W2-RECHECK-C4C6448C-CLAUDE.md`); integrated in `5ce7068e` (revision 201, fast-forwarded 2026-11-22) | **Satisfied.** F-W2 N4 (empty-W domain) was answered by SD-248 and built in `3341f56f` (revision 211, `B12-REPAIRS-*`) |
| **F-GR29** build and review | Finding `F-GR29-FINDING-5CE7068E-CODEX.md`; build `dad381ee` (`F-GR29-BUILD-DAD381EE-CODEX.md`); review **PASS** (`F-GR29-BUILD-CHECK-DAD381EE-CLAUDE.md`, N1-N4); N1's probe adopted as `test_gate_lift_gr29_freeze_pre3`; revision 207 | **Satisfied** at its reviewed scope. N4 (open non-blocking challenge; superseded-revision challenge) is correct by reading, never executed (§5.13) |
| **7a slices 1-3** | Build `34620741` (`7A-BUILD-34620741-CODEX.md`); review **PASS** (`7A-BUILD-CHECK-34620741-CLAUDE.md`); tests `5b7d6543` (`7A-BUILD-TESTS-5B7D6543-CODEX.md`) stopped on N3; disposition `7A-BUILD-N3-DISPOSITION-5B7D6543-CLAUDE.md`; tests `33b4a5a5` (`7A-BUILD-TESTS-33B4A5A5-CODEX.md`), check **PASS** (`7A-BUILD-CHECK-33B4A5A5-CLAUDE.md`); revision 205 | **Satisfied.** F-RUN (the `/3` promotion run) is routed to the run-derivation owner, not repaired |
| **7a slice 4** (T9/T13) on revision 11 | Build `f3c411f1` (`7A-SLICE4-F3C411F1-CODEX.md`) above revision 206's `ab35fcea`; review **PASS** (`7A-SLICE4-CHECK-F3C411F1-CLAUDE.md`, N1-N5); revision 208 | **Satisfied.** N3 (`rerequest`/`reissues` ignore frames) leaves the 362af9f reissue leg unexecuted (§4.1). N4 (`GATE_DECISION` admitted on no system) is superseded for REJECT by 7b-0 slice 1; a passing gate is still unadmittable |
| **7b-i/7b-iv detailing PASS** and applied closeout | `7B-I-DETAILING-REPAIR2-RECHECK-2D7D3E26-CLAUDE.md` (PASS), `7B-IV-DETAILING-RECHECK-2D7D3E26-CLAUDE.md` (PASS); closeout `61e9bc4a`, read PASS (`7B-DETAILING-CLOSEOUT-REVIEW-61E9BC4A-CLAUDE.md`); revision 203. Also `7B-I-DETAILING-RECHECK-DA36CCBA-CLAUDE.md`, `7B-II-DETAILING-RECHECK-9DF9DE1C-CLAUDE.md`, `7B-III-DETAILING-RECHECK-A7BAEBE9-CLAUDE.md` | **Satisfied** as detailing verdicts (not build qualification). Rebinding of iii/iv to SD-250-SD-254: `7B-REBIND-46E42FFD-CLAUDE.md`, review NO-PASS, repair `90098327`, recheck PASS (`7B-REBIND-RECHECK-90098327-CODEX.md`), revision 212 |
| **7b-0 slice 1** | Build `d9688c9d` (`7B0-SLICE1-D9688C9D-CODEX.md`); review **PASS** (`7B0-SLICE1-CHECK-D9688C9D-CLAUDE.md`, N1-N7); merge reconciliation `a8f2f57c`; revision 213 | **Satisfied** for refusals, previews and valid-only REJECT. **Slice 2 missing by decision**: it waits on SQ11/SQ12 and batch 13 (AB2) |
| **7b-i** slices 1-3 | Slice 1 `5f1a7a0c` then `bdcfd81a` (stop `7B-I-SLICE1-STOP-PLAN-5F1A7A0C-CODEX.md`; check `7B-I-SLICE1-CHECK-5F1A7A0C-CLAUDE.md`; repair `7B-I-SLICE1-REPAIR-BDCFD81A-CODEX.md`, read **PASS as a guarded partial** in `7B-I-SLICE1-REPAIR-READ-BDCFD81A-CLAUDE.md`); gate stop `7B-I-BUILD-STOP-GATE-514344DE-CODEX.md` → SD-257; slices 2-3 `687da9a3` (`7B-I-S23-BUILD-687DA9A3-CODEX.md`), check **PASS** (`7B-I-S23-CHECK-687DA9A3-CLAUDE.md`, N1-N9); PLAN stop `7B-I-S23-STOP-PLAN-WRITE-BC9B8DC7-CODEX.md`, upheld (`7B-I-S23-PLAN-WRITE-CHECK-CLAUDE.md`); revisions 209, 211 | **Partial.** D1-D4 cutover conditions and integration satisfied. Blocked: three D1/D2 gate cells (SD-257, AB2) and the positive PLAN integration (SQ10). F-7BII-HUMAN-TRIAL-1's 7b-i analogue repaired (`6c788891`) |
| **7b-ii** | Build `8ff3cebe` (`7B-II-BUILD-8FF3CEBE-CODEX.md`); check NO-PASS B1/B2 (`7B-II-BUILD-CHECK-8FF3CEBE-CLAUDE.md`); repair `e78c0c04` (`7B-II-BUILD-REPAIR-E78C0C04-CODEX.md`); recheck **PASS** (`7B-II-BUILD-RECHECK-E78C0C04-CLAUDE.md`); revision 212; F-7BII-HUMAN-TRIAL-1 repaired `6c788891` (`7B-II-HUMAN-TRIAL-6C788891-CLAUDE.md`), Codex **PASS** in `ROUND-215-REVIEW-58B0AC1A-CODEX.md` part C | **Partial.** Two D1/D2 gate cells **BLOCKED, owner decision missing (AB1, routed to SQ19)**; PLAN entry cell (SQ10); F-7BII-R1-ORDINARY-DELTA routed to SQ14 |
| **7b-iii** | Build `cf56e0a6` (`7B-III-BUILD-CF56E0A6-CLAUDE.md`); review NO-PASS (`7B-III-BUILD-REVIEW-CF56E0A6-CODEX.md`); repair `29f8d9c1` (`7B-III-BUILD-REPAIR-29F8D9C1-CLAUDE.md`); recheck **NO-PASS only for the two gate-bound D1/D2 cells** (`7B-III-BUILD-RECHECK-29F8D9C1-CODEX.md`); revision 214 | **Partial**: two gate cells (SQ15, AB2). The binding owner's question on newly declared subjects stays open |
| **7b-iv** | Build `5f24c2ff` (`7B-IV-BUILD-5F24C2FF-CLAUDE.md`); review NO-PASS B1-B3 (`7B-IV-BUILD-REVIEW-5F24C2FF-CODEX.md`); repair `14c0017d` (`7B-IV-BUILD-REPAIR-14C0017D-CLAUDE.md`); combined recheck **NO-PASS only for the four gate-bound cells** (`ROUND-215-REVIEW-58B0AC1A-CODEX.md` part A); revision 215 | **Partial**: four gate cells (SQ16, AB2); RQ-3 pinned, not accepted (SQ17) |
| **F-REVAL-1** (found in 7b-iv's repair) | `a499c780` (`F-REVAL-1-REPAIR-A499C780-CLAUDE.md`); Codex **PASS**, bounded `/4` (`ROUND-215-REVIEW-58B0AC1A-CODEX.md` part B) | **Satisfied on `/4`**; `/1`-`/3` stranding pinned as defective, not accepted (SQ18) |
| **F-7BII-HUMAN-TRIAL-1** | as in the 7b-ii row | **Satisfied**, bounded |
| L9g detailing itself | `10111c64` → repair `3fdbcb77`, recheck PASS (`L9G-DETAILING-RECHECK-3FDBCB77-CLAUDE.md`), RN1-RN3 applied; revision 204 | Satisfied as detailing |
| L9d replay (A10 §7 case 24) | `orchestrator/tests/ssds/test_gate_lift_l9d_replay.py` (85 loaded tests: 3 coverage checks, 82 whole-ledger cases) | Present; bound in Q16 (§5.16) |
| Branch assembly | All of the above are on the single line `bc9b8dc7` (integrated) → `a0788afb`; revisions 211-215 are **not integrated** (SQ7b, the stakeholder's yes owed) | Accounting bound to the unintegrated candidate; it must be rebound if integration changes the tree |

**Nothing R8 names is genuinely missing.** Every non-satisfied leg is held by a recorded decision or question, except
AB1 (cells whose recorded decision does not cover them; now asked as SQ19).

### 3.2 Decisions this account reads (record item 141 and 144)

Item 141 is not re-read for content; its SDs are carried through item 142-144 as the plan records them. Item 144
(SD-248-SD-259): SD-250/251 (rollback; built 7b-iii), SD-252/253/254 (fence validity, reapplication, earlier-tenure
witness; built 7b-iv), SD-255 (missing-records slot, Stage S batch 13 proposed), SD-256 (condition 1 outside D1-D4,
`bdcfd81a`), SD-257 (7b-i only), SD-258/259 (valid-only REJECT salvage, 7b-0), SD-248 (empty-W domain), SD-249
(real-ledger checks run: no admitted integrated-target `REVIEW`, no admitted `GATE_DECISION` on `ssdp-shadow`;
SD-234's option A stands, D25's operator duty discharged as recorded).

### 3.3 The sixteen blocking `expectedFailure` cells

| Cell | Owner holding it |
|---|---|
| `test_gate_lift_g2r11_item_level::AdverseStopped::test_p8_completing_route_awaits_manual_10_2`, `…::test_part_naming_completing_route_awaits_manual_10_2`, `…::test_human_completing_route_awaits_manual_10_2` | SD-243, Manual §10.2 (A13.1, SQ13); row 2(b) build |
| `test_phase_g_7bi_consumers::Consumers::test_t16_positive_gate_disclosed_unexecuted_sd257`, `…::test_t16_d1_positive_gate_disclosed_unexecuted_sd257`, `…::test_t21_positive_gate_disclosed_unexecuted_sd257` | SD-257; AB2 |
| `test_phase_g_7bi_integration::Integration::test_positive_plan_integration_disclosed_unexecuted` | SQ10 |
| `test_phase_g_7bii_consumers::Consumers::test_t23_d1_positive_gate_sd257_disclosed`, `…::test_t23_d2_positive_gate_sd257_disclosed` | **AB1** (no decision covers them; SQ19 asks); AB2 |
| `test_phase_g_7bii_plan_pending::PlanPending::test_plan_entry_positive_decision_pending` | SQ10 |
| `test_phase_g_7biii_unit::GateBound::test_t9_t17_t18_d1_exit_through_a_passing_gate_blocking`, `…::test_t9_t17_t18_d2_exit_through_a_passing_gate_blocking` | SQ15; AB2 |
| `test_phase_g_7biv_fence::GateBound::test_t9_t24_d1_third_exit_through_its_gate_blocking`, `…::test_t9_t24_d2_third_exit_through_its_gate_blocking`, `test_phase_g_7biv_recutover::GateBound::test_t8_d1_second_cutover_through_a_passing_gate_blocking`, `…::test_t8_d2_second_cutover_through_a_passing_gate_blocking` | SQ16; AB2. T8 uses a placeholder core and the third-exit positive ends in an explicit fail: both need finishing when slice 2 lands |

Their ordinary companions pin today's refusal: `test_phase_g_7bi_consumers::Consumers::test_t16_gate_refusal_premise_and_wait`,
`…::test_t21_gate_refusal_premise_and_wait`, `test_phase_g_7bi_integration::Integration::test_plan_write_refusal_premise`,
`test_phase_g_7bii_consumers::Consumers::test_t23_gate_refusal_premise_is_ordinary_and_pinned`,
`test_phase_g_7bii_plan_pending::PlanPending::test_plan_refusal_premise_is_pinned_outside_expected_failure`,
`test_phase_g_7biii_unit::GateBound::test_gate_companion_pins_todays_refusal`,
`test_phase_g_7biv_fence::GateBound::test_gate_companion_pins_the_earliest_boundary`,
`test_phase_g_7biv_recutover::GateBound::test_t8_gate_companion_pins_todays_refusal`.

## 4. L9g.2 account

Status words follow L9g-R1: **RECEIPT** (an existing test at the real owner whose oracle was read), **PARTIAL**
(receipt for named elements; the rest owed), **OWED** (missing coverage, with the PG12-Q test that owes it),
**BLOCKED** (owner/question named), **UNEXECUTED/DISCLOSED**, **REPORTED PRIOR EVIDENCE**. Boundary words:
**SIGNED** (real `Admission.admit`/`admit_lifecycle` on a signed fixture ledger), **COMPOSED** (signed integration with
a publisher), **PRED** (a derivation predicate over a ledger whose entries passed signed Admission), **DERIV**
(Scenario or hand-built history; Admission bypassed), **HELPER**.

### 4.1 R2: group 7's seventeen named core cases

| Core case (expected value owner) | Receipts at `b1c522a5` (oracle read) | Status and owed element |
|---|---|---|
| **one_side_change** (`qualification/ssds80/models/cases_s5_7.py`: whole tree `{a.py:(x,Y), bin, m.toml}`, conflict None) | `test_frames::Merge::test_one_side_change`: DERIV/HELPER `merge3`; asserts only `merged["a.py"].data` and `conflict is None` | **OWED** Q01: tighten to whole-tree equality, then signed frame trial |
| **disjoint_lines_merge** (`(X,Y)` whole tree, None) | `test_frames::Merge::test_disjoint_lines_merge`: same weakness | **OWED** Q02. Related signed merge evidence, not this fixture: `test_gate_lift_l7f::OneRequest::test_the_merge_branch` (ACCEPT on the merge branch, `spec.branch == "merge"`) |
| **overlapping_hunk_conflict** (True: no frame) | `test_frames::Merge::test_overlapping_hunk_conflict`: `merged is None`, `conflict is not None` (HELPER) | **OWED** Q03 at signed Admission. Related: `test_gate_lift_l7f::OneRequest::test_a_conflict_at_the_head_rejects_the_whole_request` (`STRUCT_MERGE_CONFLICT`, `integrates` None, a different fixture) |
| **binary_both_sides_conflict** (True) | `test_frames::Merge::test_binary_both_sides_conflict`: asserts `merged is None` only, **conflict unasserted** | **OWED** Q04 |
| **declaration_key_conflict** (True) | `test_frames::Merge::test_declaration_key_conflict`: text merge non-None, `merged is None`, `"declaration key" in conflict` (HELPER) | **OWED** Q05 at signed Admission |
| **roles** (`(before-image, output, context, never)`) | `test_frames::Roles::test_roles`: exact tuple through `Frame.role` on a Scenario (DERIV) | REPORTED PRIOR EVIDENCE (derivation); **OWED** Q06 |
| **later_iteration_needs_its_own_acceptance** (False; M §7.6: same obligation `o`, same structure `S`, enactments e1≠e2) | `test_phase_g_7bi_conditions::ConditionPredicates::test_t8_t9_prospective_proof_no_legacy_or_other_enactment_substitute` (PRED: foreign/legacy witness `conditions[2]` False, own True, `acceptance == own`); `test_phase_g_7a_frames::WitnessControls::test_same_triple_in_other_enactment_cannot_supply_this_prospective_tenure` (preflight waits "prospective acceptance"; other-enactment acceptance absent from `acceptances("s1")`); `test_phase_g_7biv_recutover::Witness::test_t4_old_bound_and_foreign_witnesses_never_count` (`missing == (3,)`, `integrate().reasons == ("ENACTMENT_CUTOVER",)`). Prior: `test_frames::ProspectiveAcceptance::test_later_iteration_needs_its_own_acceptance` (DERIV) | **PARTIAL / OWED** (Repair 1, B2). The receipts are foreign-witness refusals over **different-item** histories (`concurrent`, `again`), kept as related evidence; none builds the named same-item history. Mandatory: Q07's same-item e1-ended/e2 test with e1-only refusal and e2-own positive control (`SSDS-8.0-G2-L9G-2-ACCOUNT-TABLES/Q07-Q16-CORE-AND-RP.md` §A). No existing exact receipt was found (searched) |
| **same_enactment_counts_once** ((True, False)) | True: `test_phase_g_7bi_integration::Integration::test_t10_t19_empty_carrier_integrates_and_binds_at_actual_entry` (`binds_tenure(witness, s1, k)` at the actual entry); False: `test_phase_g_7biv_recutover::RoundTrip::test_t1_rollback_then_second_cutover_has_three_tenures_and_two_binds` (`binds_tenure(j1, s1, k1)` True, `…k2` False; three distinct tenures). Prior DERIV halves: `test_frames::ProspectiveAcceptance::test_same_enactment_counts`, `…::test_counts_for_at_most_one_tenure` | **RECEIPT** for both elements at COMPOSED; Q08 reconciles |
| **structure_changed_does_not_count** (False) | Negative at preflight: `test_phase_g_7a_frames::WitnessControls::test_wrong_triple_actor_structure_and_stale_basis_cannot_supply_proof` (PRED). Clean-rebase controls: `test_phase_g_7bi_conditions::EndpointControls::test_t9_final_rebase_reuses_only_exact_current_same_structure_proof`, `test_phase_g_7bi_integration::Integration::test_t7_t9_changed_rebased_carrier_binds_its_original_enactment`, `test_phase_g_7a_frames::WitnessControls::test_clean_rebase_preserves_exact_witness_at_preflight_and_cutover_wait` | **PARTIAL.** No subject-form test where a rebase changes the proposed structure and the **integration** is refused. Q09 owes it |
| **cutover_record_after_carrier_integrated_refused** ((True, False, False, False); C §19.5) | Input 1 (D4 `MIGRATE`, not integrated): `test_phase_g_7a_admission::CarrierKinds::test_correct_authoring_kind_is_required_even_with_empty_writes`, subtest (D4, MIGRATE) admitted. Input 2 (after integration): `test_phase_g_7a_admission::Window::test_integrated_carrier_refuses_even_without_a_prior_cutover` (`ENACTMENT_FRAME.*already integrated`; VIOLATION set unchanged), **D3 `AUTHOR` default fixture, not D4 `MIGRATE`**. Input 3 (D2 `MIGRATE`): CarrierKinds subtest (D2, MIGRATE) refused `ENACTMENT_FRAME`. Input 4 (duplicate): `test_phase_g_7a_admission::Window::test_duplicate_is_subject_and_enactment_not_bytes` (`ENACTMENT_FRAME.*already admitted`), **D3 default, not D2 `AUTHOR`** | **PARTIAL**: inputs 1 and 3 exact; inputs 2 and 4 hold at a substituted kind. Q16 owes the exact four-input fixture and RP |
| **051cce3 N5** (second carrier: no frame, nothing current, never integrates, no restart, new iteration) | `test_phase_g_7bi_integration::Integration::test_t20_second_carrier_has_no_frame_after_first_cutover` (`frame().exists` False, `"ill-formed"`, REJECT, `tenure == k`, NATIVE kept; **reasons and currentness unasserted**). Frame half: `test_phase_g_7a_frames::Prospective::test_source_mode_change_kills_existence_and_currency_consistently` (prior acceptance `current == F`). New-iteration element, re-cutover variant only: `test_phase_g_7biv_recutover::Loser::test_t3_loser_stays_ended_after_the_mode_token_returns` (latched end `"3a no frame (ill-formed)"`, `item.pending` None) | **PARTIAL.** Owed in Q16: one two-carrier trajectory asserting reasons, X2's records non-current, X2's item ended, and RP |
| **362af9f N6 (group-7 B)** | `test_phase_g_7a_replay::Replay::test_journals_cannot_change_obligations_runs_or_reference_verdicts` (two homes, empty/contradictory/unreadable journals, three checkpoints: `normalized(w)` obligations, `runs.rid`, `runs.named`, `counting` and validation verdicts all equal; positive admission); `…::test_journal_only_record_identity_does_not_satisfy_a_reference` (`REF_RECORD`, no append); `…::test_no_revising_review_task_can_be_borrowed_from_before_the_record` (`AUTH_ENVELOPE`). Ran OK in this draft's focused job | **PARTIAL.** Receipt for journal independence and the ledger-held task identity. Owed (Q16): an **actual reissued cutover task** (blocked in production by 7a slice 4 N3: `orchestrator/src/ssds/dispatcher/requests.py` (`rerequest`) and `reissues` ignore frames; the test must construct the reissue through the real issue path or report the leg unexecuted at the Dispatcher owner); the **cutover gate** obligation's identity asserted explicitly in the from-scratch equality (today it is only inside `normalized(w)`, and a passing gate is unadmittable, AB2) |
| **61cd09b N6** (a) designated human; (b) record precedes conditions, integration then refused; (c) AUTHOR D1-D3, MIGRATE otherwise | (a) `test_phase_g_7a_admission::Window::test_authentication_and_designation_are_separate` (`AUTH_ACTOR`, "verifying approval" for agent/unknown, no append), `test_phase_g_7a_admission::NoDesignation::test_acceptor_is_not_implicitly_a_cutover_holder`. (b) `test_phase_g_7a_admission::Window::test_record_admits_before_conditions_without_enacting_mode` (mode/tenure unchanged, cold and two checkpoints) with `test_phase_g_7bi_integration::Integration::test_t2_t8_each_missing_premise_reaches_actual_admission` (`('REJECT', {'ENACTMENT_CUTOVER'})`, mode/tenure/ref unchanged). (c) CarrierKinds' nine subtests | **RECEIPT** at SIGNED/COMPOSED for (a)-(c). No retry within the enactment is asserted (PG (b)'s limit; batch-10 #27 retains it). RP owed in Q16 |
| **63ddf91 N5** (a) ADMITTED-frame record refused; (b) parallel second carrier never enacts | (a) `test_phase_g_7a_admission::Window::test_carrier_must_be_admitted_and_frame_must_be_transformation` (`declaration="ADMITTED"` → `ENACTMENT_FRAME`, but attempted **before** the result is admitted: two invalid premises). Unit-form `test_phase_g_7bii_records::NativeRecords::test_t3_t4_pending_frame_and_designated_holder` does not substitute. (b) as 051cce3 (t20) | (a) **PARTIAL** (Repair 1, B3): owed the isolated subject negative with an admitted eligible pending carrier, only the declaration ADMITTED, `ENACTMENT_FRAME`, no append or effect, plus the transformation-frame positive (tables `Q07-Q16-CORE-AND-RP.md` §B, 63a-1/63a-2) and its RP (RP-63a). (b) **PARTIAL** as 051cce3 (RP-63b) |
| **f03b15e N5** (late record refused, no mode effect, no VIOLATION, further iteration needed) | `test_phase_g_7a_admission::Window::test_integrated_carrier_refuses_even_without_a_prior_cutover` | **PARTIAL**: refusal and no-VIOLATION asserted; **mode unchanged and the further-iteration route unasserted**. Q16 owes them and RP |
| **f22b4dc N5** (new task/enactment/run after rollback; no earlier-tenure acceptance; no legacy-import revival) | `test_phase_g_7biv_recutover::RoundTrip::test_t1_rollback_then_second_cutover_has_three_tenures_and_two_binds`; `…::test_t1_t8_d1_d2_runs_differ_and_the_early_result_keeps_its_run`; `test_phase_g_7biv_recutover::Identity::test_t2_fresh_old_enactment_request_exact_replay_and_re_signed_record` (`OBLIGATION_REENACTED`; re-signed e1 record `ENACTMENT_FRAME`); `test_phase_g_7biii_subject::StopAdmission::test_t7_old_imports_never_revive_and_a_fresh_import_may_cite_the_same_evidence` (`REF_DUPLICATE`; fresh import only). RP: `test_phase_g_7biv_replay::Replay::test_t18_cold_and_warm_agree_around_every_round_trip_event` (seven checkpoints; per-position mode, tenure, binds, run, ACC, `integrated`, obligation readiness/discharge equal to cold) | **RECEIPT** for the simple trajectory, including a row-specific RP receipt. Formerly blocked legs are now decided: mixed-origin/stay (SD-250/251, `test_phase_g_7biii_subject::MixedOrigin::*`, `…::Stay::*`); own pending pre-rollback witness (SD-254, `test_phase_g_7biv_recutover::Witness::test_t4_jpre_is_excluded_from_k2_even_unbound`, `…::test_t4_jpost_after_the_rollback_binds_k2_while_jpre_is_present`). **BLOCKED**: the LEGACY-era own witness binding k2 is pinned, not accepted (`test_phase_g_7biv_recutover::OpenOwnerQuestion::test_rq3_pins_todays_legacy_era_own_frame_witness_binding_k2_not_accepted`, SQ17); the D1/D2 second cutover through a passing gate (SQ16) |
| **441cf5c N8** | `test_phase_g_step2b::StructuralOnly::test_governance_neutral`, `…::test_governance_affecting`: DERIV only (`sc.absorb` appends a hand-built absorption); quarantined keys asserted non-empty but never exactly; INTAKE keys taken from the code's own `s0.quarantine`; revision unchanged; ok=F over aff(Q) vacuous in the neutral variant | **OWED** Q10. No signed real-writer receipt exists for either variant (§5.10) |

### 4.2 R3: supplemental families

| Family | Expansion | Status summary |
|---|---|---|
| S5 §6 `differing_pin_goes_to_owner` | §5.11 (Q11) | Two prior receipts (DERIV and SIGNED inputs), both oracle-weak alone; routing consequence unasserted |
| §18 intake, dispositions, classifier, offers | §5.12 (Q12) | Per-case table; 14 OWED, 24 LIMITED; S-1/S-2/S-3/S-4 legs bound at gate-lift L8c/L8f/L8l; S-24's integration-uncovered-paths case is a settled negative (SD-221), its production pin owed at L10; unexecuted only where an owner holds it (GR15/F16 ABSORB, step 5's advisory computation) |
| §19 non-native mode, import/release, refinement/locks, freeze | §5.13 (Q13) | Broad receipts; F-GR29 nine negatives **RECEIPT**; SC-G2 and SD-111 unexecuted; weak 6b refusals |
| §20 pins, imports, consultations | §5.14 (Q14) | Broad receipts; two missing Admission refusals; non-git, external reads, SC-G2 unexecuted |
| Phase-F carries | §5.15 (Q15) | Receipts for D-C7-OBJECTS, paths, INTAKE identity, STRUCT_MODE_MIXED; source-mode code unasserted; `neutral_auto` untested |
| PG §4 adopted-A candidate frame | — | **UNEXECUTED/DISCLOSED** (SD-70, Q-G7(a), A12/I11); A=∅ and cutover-record frames do not cover it |
| A9-G27's six A12 cases (`cases_gl_adoption_result` #5, #6, #7; `cases_gl_l4` #1, #2 adoption-set half, #11) | — | **UNEXECUTED/DISCLOSED; fail closed until A12**, unchanged from the L9g draft. Existing `SCHEMA_UNSUPPORTED` refusals are the closed boundary only |
| §19.4 frozen whole-subject lifecycle (F-GR29) | §5.13 block I | **RECEIPT** (nine negatives, three clear controls, `/3` replay, pre-`/3` BLOCKED leg), with named gaps |

### 4.3 R3: Index S-5 native delta (#62-#81)

Full table with oracles: `scratch-l9-2026-11-20/l9g-account/evidence/r3-s5-batch10-agent.md` Table 1 (delegated,
author-sampled). Summary by row:

| Row | Receipts (principal) | Status |
|---|---|---|
| #62 (A11 #8) | `test_phase_g_7bi_conditions::ConditionPredicates::test_t3_later_lowering_and_held_policy_not_base_or_candidate`; `test_phase_g_7bi_integration::Integration::test_t3_later_lower_counting_status_defeats_base_status`; `test_phase_g_7biv_recutover::Conditions::test_t5_lower_held_reconstruction_after_c2`; unit `test_phase_g_7bii_conditions::Conditions::test_t6_held_source_status_not_destination_and_late_lowering` | RECEIPT (model False ↦ non-merit `ENACTMENT_CUTOVER`); unit leg PRED only. **RP owed**: no replay of a later lowering |
| #63 | `test_phase_g_7bi_conditions::ConditionPredicates::test_t2_equal_above_below_and_explicit_opaque`; `test_phase_g_7bi_integration::Integration::test_t2_t8_each_missing_premise_reaches_actual_admission` | PARTIAL: PARTIAL-at-PARTIAL is PRED only; single PARTIAL below RECONSTRUCTED not exact. RP owed |
| #68 | `test_gate_lift_l8j::SignedReconstruction::test_counting_and_candidates_use_the_signed_actor_and_domain_policy` | REPORTED PRIOR EVIDENCE (L8j); **native condition-1 consumer OWED**; element 2 (OPAQUE without designation) unasserted |
| #69/P1 | `test_phase_g_7biii_unit::Window::test_t14_no_record_is_struct_mode_mixed_and_nothing_moves`; `test_phase_g_7bii_integration::Integration::test_t16_all_waits_skip_trial_and_dispatch_submission`; `test_phase_g_7biv_unit::UnitRoundTrip::test_t7_legal_second_entry_without_a_record_waits_enactment_missing_only`; `test_gate_lift_l8k_unit_transition::UngovernedSourceMove::test_ungoverned_move_requires_transition_and_no_legacy_release` | **BLOCKED for a literal model match pending P1** (G2 S-5/GL owner); the exact L→U no-record case is untested |
| #70 | `test_gate_lift_l9b::L8kTokens::test_signed_modes_off_the_legal_crossing_are_ref_target`; `test_phase_g_7bii_records::NativeRecords::test_t2_t15_exact_modes_and_order`; `test_phase_g_7biii_unit::Approval::test_t13_changed_destination_mode_is_ref_target_and_merit` | RECEIPT (drift `REF_TARGET` is the declared widening, D12) |
| #71/#72 (A11 #10 frame legs) | `test_gate_lift_l9b::L8kTokens::test_a_wrong_frame_is_enactment_frame`; `test_phase_g_7bii_records::NativeRecords::test_t3_t4_pending_frame_and_designated_holder`; `test_phase_g_7biii_unit::Window::test_t12_bad_windows_and_signer`; `test_phase_g_7biii_subject::Immediate::test_t4_wrong_frame_is_enactment_frame`; RP `test_phase_g_7biii_unit::UnitReplay::test_t19_cold_warm_parity_across_record_integration_and_import` | #72 RECEIPT; #71 PARTIAL (no UNGOVERNED-source native frame refusal) |
| #73/#78 | `test_phase_g_7bii_geometry::Geometry::test_t5_replacements_extent_and_domain_cannot_impersonate_root` | PARTIAL: negative SD-111 control (`SCHEMA_UNSUPPORTED`); no 7b-iii unit-exit domain control found although the L9g draft names "iii.2 domain controls"; positive move **UNEXECUTED (SD-111)** |
| #74 | `test_phase_g_7bii_records::NativeRecords::test_t2_t15_exact_modes_and_order`; `test_phase_g_7a_admission::Window::test_source_target_and_form_refusals`; `test_phase_g_7biii_records::Envelopes::test_t2_each_envelope_refuses_at_lifecycle_admission` | PARTIAL: **unit NATIVE→UNCLASSIFIED OWED**; old shape `REF_TARGET` (L9b N1 mapping) |
| #75/#76/#77 | `test_phase_g_7bii_integration::Integration::test_t11_t13_t16_late_release_same_pending_carrier`; `…::test_t10_two_roots_one_acceptance_atomic_release`; `test_phase_g_7bii_records::NativeRecords::test_t28_optional_release_is_not_a_prerequisite`; `test_phase_g_7bii_boundaries::Boundaries::test_t28_optional_legacy_basis_and_ungoverned_empty_basis`; RP `test_phase_g_7bii_replay::Replay::test_t21_each_missing_premise_stops_without_half_state`, `…::test_t20_t22_checkpoint_and_no_other_fold_point` | RECEIPT including RP for #76 |
| #79 / A11 #10 exit legs | `test_phase_g_7biii_records::Envelopes::test_t2_each_envelope_refuses_at_lifecycle_admission`; `test_phase_g_7biii_unit::Origin::test_t9_t10_prior_unit_cutover_history_and_other_protocol`; `test_phase_g_7biii_unit::Window::test_t14_no_record_is_struct_mode_mixed_and_nothing_moves`; `test_phase_g_7biii_unit::Approval::test_t15_compromised_signer_makes_the_approval_ineligible_and_waits` | RECEIPT for D3; D1/D2 exits BLOCKED (SQ15). RP: unit parity T19 present; the L9g draft's "iv T18 for composed return" is a **subject** round trip, so a unit composed-return RP is OWED |
| #80 | `test_phase_g_7bii_conditions::Conditions::test_t6_held_source_status_not_destination_and_late_lowering`; `test_phase_g_7bii_integration::Integration::test_t13_subject_demotion_has_no_part_acceptance_tenure_or_mode`; `test_phase_g_7bii_consumers::Consumers::test_t23_d1_d2_real_tasks_and_carrier_assessment_run` | RECEIPT (stale "TO EXECUTE"); gated D1/D2 BLOCKED (AB1); PLAN entry BLOCKED (SQ10) |
| #81 conditions 1-3 | `test_phase_g_7bii_integration::Integration::test_t6_t7_t9_independent_conditions_and_same_carrier_relief`; RP `test_phase_g_7bii_replay::Replay::test_t21_each_missing_premise_stops_without_half_state` | RECEIPT at fixture level (source LEGACY, model U) |
| #81 quiescence/gate | `test_phase_g_7bii_records::NativeRecords::test_t1_closed_shape_and_quiescence`; `…::test_t3_t4_pending_frame_and_designated_holder`; `test_phase_g_7biv_unit::UnitRoundTrip::test_t7_legal_second_entry_without_a_record_waits_enactment_missing_only` | RECEIPT as the SD-230 mapping (`SCHEMA_RECORD`, `AUTH_ACTOR`, `{ENACTMENT_MISSING}` with no added `ENACTMENT_CUTOVER`, ii RN2), not literal model matches |

### 4.4 R3: the 48 Addendum batch-10 IDs

Full per-element table: the same evidence file, Table 2. By the L9g draft's routing partition:

| IDs | Status |
|---|---|
| 1-5, 12-13, 15-16, 23, 25-26 | RECEIPT for 1, 2, 12, 13, 16 (element 1), 25 (elements 1, 3, 4), 26. PARTIAL: #3/#4/#5 element 1 subject forms checked only by `record_violations` with no token; #23 element 3 lacks a gate-free exact set; #25 element 2 lacks the acceptor premise. **OWED**: #5 element 2 (bare-string run), #23 element 1. #12 element 3 is prior `/3` evidence only. #15 definitional (via #16); #16 element 2 an unselected reading |
| 6-11, 17-21 | RECEIPT for 6-9, 11, 17, 18, 19, 20 elements 1-4, 21 elements 1-2. PARTIAL: #10 (the 6.0.0 historical pair unexercised), #20 element 5 (origin query only). **OWED**: #21 elements 3-4. #18/#21 provisional under SC-L9T1-1. #17's scope-change extension is **admitted by SD-250** and tested: `test_phase_g_7biii_subject::Stay::test_t5_scope_changes_inside_the_stay_do_not_break_it`, `…::test_t5_incoming_scope_change_alone_is_admitted`, `test_phase_g_7biv_recutover::RoundTrip::test_t1_scope_change_inside_the_first_stay_keeps_eligibility` |
| 14, 35 | #35 RECEIPT; #14 PARTIAL (unit out-of-UNCLASSIFIED leg **OWED**, as #74; old shape `REF_TARGET` mapping) |
| 22, 24, 27-29, 31-34 | RECEIPT for 24 element 2, 27 conditions 1-4, 28 element 1, 29, 31, 33, 34. PARTIAL: #22 (gated D1/D2 BLOCKED, SD-257/AB2), #24 element 1 (no same-item new-iteration history; the S23 record says the condition-5 and condition-6 skip mutants each survive), #28 element 2 (one part witness), #32 (PRED only). **OWED**: #27 condition 5 as an isolated integration wait |
| 30 | UNEXECUTED as a production target (unselected alternative) |
| 36, 43-44 | Historical only; #43/#44's departure from the Addendum's L9c assignment still awaits owner recording |
| 37-42 | RECEIPT for 37, 38, 40 elements 1-2, 41 elements 5-6; PARTIAL #41 element 2. **OWED**: #39; #40 elements 3-4; #41 elements 1, 3, 4; #42 elements 1-2. Revision-11 assembly rerun owed (D34) |
| 45-48 | PARTIAL: #45 (single-part histories), #46 and #48 (brief reader only, shape differs). **OWED**: #47 |

### 4.5 Composed closure rows

| Row | Receipt | Status |
|---|---|---|
| iii **T25** (retained cutover, loss, then rollback; cutover lost inside the abandoned interval) | `test_phase_g_7biii_subject::LossBoundary::test_t25_retained_cutover_then_loss_then_rollback`, `…::test_t25_cutover_lost_inside_the_abandoned_interval` | Bound by locator; oracle verified by the 7b-iii recheck, not re-read here |
| iv **T26** (complete stale-approval witness) | `test_phase_g_7biv_recovery::CompleteWitness::test_t26_source_round_trip_through_ungoverned_refuses_the_pending_exit` | As above (7b-iv repair/recheck) |
| iv **T14** (real unit realignment geometry) | `test_phase_g_7biv_recovery::UnitReapplication::test_t14_unit_reapplication_with_retained_output_review_basis`, `…::test_t14_t16_unit_exit_after_the_recovered_fenced_entry` | As above; T16's direct rollback while the old manifest is quarantined is **not isolated** (disclosed, revision 215) |
| iv T12/T24, T9/T10/T17 (formerly C1-blocked) | `test_phase_g_7biv_fence::Unchanged::*`, `…::Lost::*`, `…::Overtaken::*`, `…::FenceDecisions::*` | Decided by SD-252; built. D1/D2 third exit BLOCKED (SQ16) |
| iv T14/T15 D3/D4 freshness (formerly C2) | `test_phase_g_7biv_recovery::Reapplication::*` | Decided by SD-253; built |
| iv T4 own pending witness (formerly C3) | `test_phase_g_7biv_recutover::Witness::*` | Decided by SD-254; built. RQ-3 pinned (SQ17) |

### 4.6 R5 recheck notes: applied or open

| Note | Disposition at `a0788afb` |
|---|---|
| 7a RN3 (slice 4 on completed revision 11) | Applied: slice 4 `f3c411f1` above revision 206's line |
| 7a RN4/RN5 (`/4` stage receipts; T9/T13 in slice 4) | Applied (slice 4); stage-bound `/4` caches rebuilt through `/15` (7b-iv T18 asserts the older keys refused) |
| 7a RN9 (native-source quiescence staged `SCHEMA_RECORD` until iii) | Applied: 7b-iii replaces it with `ENACTMENT_ROLLBACK` (`test_phase_g_7biii_records::Envelopes::test_t2_each_envelope_refuses_at_lifecycle_admission`) |
| i RN1 (S-16 already-at-head; observe the actual token) | **Open at 7b-i's owner**: no receipt was identified in this draft; Q16 must bind one or report it owed |
| i N7 (T11 real `legacy_release._carried`) | Applied: `test_phase_g_7bi_conditions::CarriedRelease::test_t11_real_selected_source_release_on_later_mode_only_frame` |
| ii RN1 (old unit form keeps `SCHEMA_RECORD` until iii.1) | Applied (7b-iii T2) |
| ii RN2 (exact `{ENACTMENT_MISSING}`, no destination `ENACTMENT_CUTOVER`) | Applied: §4.3 #81 row |
| iii RN1 (effective-subject coverage set; nested A positive, demoted A negative) | Applied: `test_phase_g_7biii_subject::MixedOrigin::test_t6_still_nested_ex_ungoverned_subject_is_outside_the_coverage_set`, `…::test_t6_demoted_ex_ungoverned_subject_is_barred_in_isolation` |
| iii RN2/RN3 (no-record merit versus ineligible-record non-merit) | Applied: §4.3 #79 rows |
| i Repair 2 / iv Repair 1 (F-R1 at the frame/integration owner; SD-165 freeze-only waits) | Applied: `test_phase_g_7bi_freeze::FrameFreeze::*`, `test_phase_g_7bi_integration::Integration::test_t28_freeze_at_integration_and_relief_on_same_carrier`, `test_phase_g_7biv_recovery::Freeze::test_t25_re_cutover_freeze_wait_and_relief`. "Real admitted-challenge qualification" is present in `test_phase_g_7a_frames::WitnessControls::test_admitted_blocking_challenge_freezes_mode_only_cutover_frame` |
| F-GR29 | Applied: built and reviewed; Q13 reconciles (§5.13) |
| i Repair 2 N1-N3 (exact freeze sets, no 7a change) | Applied: `test_phase_g_7bi_freeze::FrameFreeze::test_t28_frozen_held_r0_clear_candidate_r1_acceptance_cannot_unfreeze`, `…::test_t28_clear_held_r0_frozen_candidate_r1_is_destination_only`, `…::test_t28_latched_structural_end_remains_ended_after_source_returns`; no 7a code change was made for it |
| iv Repair 1 RN1-RN4 | Applied (7b-iv R4/T7/T16), with C3's trade now decided by SD-254 |

### 4.7 RP (replay acceptance) status

The existing 7b replay tests compare **cold derivation with checkpoint-resumed derivation** of per-position
projections. They do not re-decide stored requests with a fresh `Admission`, and the subject-level snapshots omit
membership. L9d's case-24 harness (`test_gate_lift_l9d_replay`) does re-decide each `ADMISSION` entry with fresh
objects and every cache cleared. RP therefore stands as follows:

| RP-marked row | Present receipt | Owed (Q16), as trajectory IDs of `SSDS-8.0-G2-L9G-2-ACCOUNT-TABLES/Q07-Q16-CORE-AND-RP.md` §D |
|---|---|---|
| §19 case (four inputs) | none row-specific | RP-19 (four ledgers; inputs 2 and 4 at the model's D4 MIGRATE and D2 AUTHOR kinds) |
| 63ddf91 (a) ADMITTED frame | none (the cited receipt is partial, B3) | RP-63a |
| 63ddf91 (b) / 051cce3 | Positive trajectory only: `test_phase_g_7bi_replay::Replay::test_t22_cold_checkpoint_and_old_fold_version` | RP-63b / RP-051 |
| 61cd09b (a)-(c) | as above | RP-61b, RP-61a/c |
| f03b15e | as above | RP-f03 |
| f22b4dc | `test_phase_g_7biv_replay::Replay::test_t18_cold_and_warm_agree_around_every_round_trip_event` | RP-f22 (binds T18; adds re-decision and membership) |
| 362af9f | `test_phase_g_7a_replay::Replay::test_journals_cannot_change_obligations_runs_or_reference_verdicts` | RP-362 (gate obligation identity; reissue leg UNEXECUTED at the Dispatcher owner unless the real path issues one) |
| #62; #63 elements 1-3 | none | RP-62, RP-63.1, RP-63.2, RP-63.3 |
| #71/#72, including the UNGOVERNED-source case | `test_phase_g_7biii_unit::UnitReplay::test_t19_cold_warm_parity_across_record_integration_and_import` | RP-71.2-U, RP-71.2-L, RP-72, RP-71.1/72.2 |
| #73 | none | RP-73 (negative only; positive BLOCKED, SD-111) |
| #76 | `test_phase_g_7bii_replay::Replay::test_t20_t22_checkpoint_and_no_other_fold_point`, `…::test_t21_each_missing_premise_stops_without_half_state` | RP-76 (membership asserted per position; re-decision) |
| #79 (exit legs, no record, ineligible approval, composed return) | `test_phase_g_7biii_unit::UnitReplay::test_t19_cold_warm_parity_across_record_integration_and_import` | RP-79a, RP-79b, RP-79c, RP-79d |
| #81 conditions 1-3; quiescence; unauthorized signer; missing decision | `test_phase_g_7bii_replay::Replay::test_t21_each_missing_premise_stops_without_half_state` | RP-81.1-3, RP-81.q, RP-81.s, RP-81.d |

Every refused lifecycle attempt in these trajectories is captured as an input and re-decided (§C step 1 and 4 of
that table), although it appends no entry.

## 5. L9g.2Q detail (PG12-Q step 1): Q01-Q16

Common rules for every Q (L9g R2/R8, repeated so the checker can hold each row to them):
- Fixtures are signed scratch ledgers built through the real owners; no seeded accepted state, fake ledger entry,
  replaced predicate or hand-built obligation. Manufactured histories appear only as replay negatives.
- Expected values are literal data in the test, citing the owner named in the row.
- Each RP comparison is: build the trajectory; record exact inputs (request bytes, observed heads); delete every
  derived cache and checkpoint (as `test_gate_lift_l9d_replay` does, including `cache_clear()` and new `Admission`,
  `History`, `State` objects); replay cold and from checkpoints at every named event; **re-decide each stored request
  at its recorded prefix** through `Admission.admit`/`admit_lifecycle`; assert equality of historical and head modes,
  tenure, membership (`structure.subj`), binding and ACC, runs, obligations (id, kind, holder, readiness, discharge),
  `integrated`, and each decision with its reasons. Reporting without asserting fails.
- A failing production behaviour is returned to its build slice; Q cannot add a mechanism.

Proposed new tests live in `orchestrator/tests/ssds/test_gate_lift_l9g_group7.py` (proposed). The fixture written
**F-MERGE** is the signed `/2` carrier of `test_gate_lift_l8i_integration` (`SignedCarrier`: `prepare_candidate`,
`publish_change`), with a real foreign commit on the product head between submission and integration (the pattern of
`test_gate_lift_l7f::OneRequest::test_the_merge_branch`), so Admission's frame trial computes `Y` by `icommit` merge.
**F-CUT** is `orchestrator/tests/ssds/_cutover_fixture.py`'s `CutoverFixture` (`ssds-rules/4`). **F-RT** is
`test_phase_g_7biv_recutover`'s round-trip fixture.

### 5.1 Q01 one_side_change

- **Step A (tighten, its own file):** `test_frames::Merge::test_one_side_change` asserts
  `(merged == t({"a.py": "x\nY\n", other B entries unchanged}) with modes, conflict is None)`: whole-tree equality,
  every path, entry mode and data.
- **Step B:** proposed `test_gate_lift_l9g_group7::FrameMerge::test_one_side_change_at_admission`. F-MERGE; base B,
  head side unchanged, candidate changes `a.py` line 2; the foreign commit touches an unrelated path so the merge
  branch is taken. Expected: ACCEPT, `integrates == Y`, the published tree equals the tightened Step-A tree plus the
  foreign path; `frame.merged` has no conflict.
- **Expected owner:** `qualification/ssds80/models/cases_s5_7.py` one_side_change; Manual §7.2. No RP mark.

### 5.2 Q02 disjoint_lines_merge

- **Step A:** tighten `test_frames::Merge::test_disjoint_lines_merge` to whole-tree equality incl. unchanged entries
  and modes; keep its fixture.
- **Step B:** proposed `test_gate_lift_l9g_group7::FrameMerge::test_disjoint_lines_merge_at_admission`: F-MERGE where the **foreign** commit
  changes `a.py` line 1 and the candidate line 2. Expected ACCEPT, published `a.py == "X\nY\n"`, every other entry
  unchanged. Owner: `qualification/ssds80/models/cases_s5_7.py`; Manual §7.2.

### 5.3 Q03 overlapping_hunk_conflict

- Proposed `test_gate_lift_l9g_group7::FrameMerge::test_overlapping_hunk_conflict_at_admission`: F-MERGE, foreign `Y1` and candidate `Y2` on
  the same line. Expected: decision REJECT with `STRUCT_MERGE_CONFLICT` in reasons (the frame-trial token,
  `orchestrator/src/ssds/admission/engine.py` "no frame, so nothing integrates (§7.4)"), `integrates` None, ref and head unchanged, no mode
  or tenure change, only never-lost records salvaged. Keep `test_frames::Merge::test_overlapping_hunk_conflict` as the
  derivation half. Owner: `qualification/ssds80/models/cases_s5_7.py` (True: no frame, K3); Manual §7.4.

### 5.4 Q04 binary_both_sides_conflict

- **Step A:** tighten `test_frames::Merge::test_binary_both_sides_conflict` to assert `merged is None` **and**
  `conflict is not None`.
- **Step B:** proposed `test_gate_lift_l9g_group7::FrameMerge::test_binary_both_sides_conflict_at_admission`: foreign `bin=\x002`,
  candidate `bin=\x003`. Expected as Q03.

### 5.5 Q05 declaration_key_conflict

- Proposed `test_gate_lift_l9g_group7::FrameMerge::test_declaration_key_conflict_at_admission`: F-MERGE with the manifest fixture of
  `test_frames::Merge::test_declaration_key_conflict` (foreign adds scope prefix `h/`, candidate `c/` to unit `u`).
  Assert first that the manifest lines merge as text (`merge_text` non-None) so the negative is the key rule, then
  expect REJECT `STRUCT_MERGE_CONFLICT` with no integration. Owner: `qualification/ssds80/models/cases_s5_7.py`; Manual §7.2.

### 5.6 Q06 roles

- Proposed `test_gate_lift_l9g_group7::FrameRoles::test_roles_at_admission`: a signed carrier (F-MERGE, no foreign commit) changes `u.md`;
  read the real frame-trial basis reader on the pending frame of the admitted `TASK_RESULT` (no seeded post-decision
  state). Expected exact tuple `("before-image", "output", "context", "never")` for (u before, u after, w, a foreign
  digest). Owner: `qualification/ssds80/models/cases_s5_7.py` roles; catalogue §7.3-§7.5. Keep `test_frames::Roles::test_roles` as prior derivation
  evidence.

### 5.7 Q07 later_iteration_needs_its_own_acceptance

- **Status PARTIAL / OWED; the same-item test is mandatory** (Repair 1, B2). Proposed
  `test_gate_lift_l9g_group7::Prospective::test_later_iteration_acceptance_at_admission`, subtests `premise`,
  `e1_only`, `e2_own`, fully specified in `SSDS-8.0-G2-L9G-2-ACCOUNT-TABLES/Q07-Q16-CORE-AND-RP.md` §A: on
  `test_phase_g_7bi_conditions.fixture()`, e1 of item `item` records its cutover and frame acceptance j1, then ends
  by a latched conflict (`"3a no frame (conflict)"`) after an ordinary foreign integration of `design.md`; e2 is a new
  task for the **same obligation** issued by `f.prepare("item", …)` (Repair 2: the slots-complete path), with the same
  `s1` structure (j1's triple and the two frames' `structure_delta` asserted equal).
  Expected: e1-only `missing == (3,)` and `("REJECT", {"ENACTMENT_CUTOVER"})` with nothing moved; e2-own j2 gives
  ACCEPT, `binds_tenure(j2, "s1", k)` True and `binds_tenure(j1, "s1", k)` False. A test-side construction error is fixed in the test; only
  real Admission refusing a correctly constructed history returns the case OWED to the 7b-i/items owner; it is never replaced by a different-item
  witness. Owner: `qualification/ssds80/models/cases_s5_7.py` (False), M §7.6, R12, f22b4dc B1. Same requester is
  not same enactment.
- Retained as related (different-item) evidence: COMPOSED
  `test_phase_g_7biv_recutover::Witness::test_t4_old_bound_and_foreign_witnesses_never_count`; PRED
  `test_phase_g_7bi_conditions::ConditionPredicates::test_t8_t9_prospective_proof_no_legacy_or_other_enactment_substitute`;
  own-enactment integration `test_phase_g_7bi_integration::Integration::test_t10_t19_empty_carrier_integrates_and_binds_at_actual_entry`.

### 5.8 Q08 same_enactment_counts_once

- Reuse: (True) `test_phase_g_7bi_integration::Integration::test_t10_t19_empty_carrier_integrates_and_binds_at_actual_entry`;
  (False) `test_phase_g_7biv_recutover::RoundTrip::test_t1_rollback_then_second_cutover_has_three_tenures_and_two_binds`.
  Q08's receipt row asserts the pair is read as `(True, False)` with the model's citation. Owner: `qualification/ssds80/models/cases_s5_7.py`
  same_enactment_counts_once; M §7.6.

### 5.9 Q09 structure_changed_does_not_count

- Proposed `test_gate_lift_l9g_group7::Prospective::test_changed_structure_acceptance_at_admission` on F-CUT: the prospective acceptance `j`
  is made in X's frame with structure S; a foreign admitted change alters the proposed structure (a declaration on
  `s`'s scope) so the rebased `Y` has structure S2. Expected: REJECT `{ENACTMENT_CUTOVER}` (condition 3 missing), no
  bind, `acceptances(s) == []`. Control: the clean-rebase receipt
  `test_phase_g_7bi_integration::Integration::test_t7_t9_changed_rebased_carrier_binds_its_original_enactment`.
  Owner: `qualification/ssds80/models/cases_s5_7.py` (False); M §7.6; R12.

### 5.10 Q10 441cf5c N8 (structural-only foreign change at the writer)

- Proposed `test_gate_lift_l9g_group7::StructuralOnly::test_structural_only_foreign_change_at_writer`, two subtests on a signed fixture whose
  product head is moved by a real foreign commit and absorbed by real `Admission` (the writer used by
  `test_phase_g_step2c::ADeltaAtAdmission::test_the_current_delta_is_admitted`):
  - **neutral**: add heading C to `doc.a`'s scope. Expected literal quarantined keys `{("doc.a","scope")}`, every
    key governance-neutral, one `INTAKE` per delta with target `{absorption, key}`, `cur(doc)` and its revision
    assessments unchanged, aff(Q) empty, `ok(doc)` True;
  - **affecting**: replace `subject = false` with `kind = "D2"`. Expected literal keys, at least that key
    governance-affecting, `doc` ∈ aff(Q) with `ok = F`, revision unchanged, routing still by admitted structure.
- Expected owner: PG §4 441cf5c N8 row; Manual §18.2/§18.5; catalogue §1.6. Prior DERIV receipts remain prior. The
  disposition half (step 4) is limited: an `ABSORB` of an N8 delta fails closed `SCHEMA_UNSUPPORTED` today (F16), so
  "until adopted" is **UNEXECUTED at A12/F16's owner**; "until realigned" is **UNEXECUTED** here only because no N8 `ABSORB` is admissible (F16); the realignment chain itself is built at gate-lift L8c (S-1, SD-113; Q12 row 4c-6). *(L9g.4: "until realigned" is built in this test, since restoring the declaration needs no `ABSORB`; for a scope delta both legs are built. Hand-back revision 4 §3.3.)*

### 5.11 Q11 S5 §6 differing_pin_goes_to_owner

Expanded receipt family (owner: `qualification/ssds80/models/cases_s5_6.py`, expected **False**: the failure is not
stale; register §6.5 and §20 rows; Manual §6.3-§6.6). The two existing `stale` oracles are **LIMITED**; their
strengthening is the proposed subtests below (per-case rows: [`Q11-Q15-PIN-AND-PHASE-F.md`](SSDS-8.0-G2-L9G-2-ACCOUNT-TABLES/Q11-Q15-PIN-AND-PHASE-F.md) §D):

| Subcase | Existing locator | Oracle / boundary | Disposition |
|---|---|---|---|
| Model fixture F, R, D(p2), H at T1 | `test_assessment::Staleness::test_differing_pin_goes_to_owner` | `assertFalse(stale(failing, "T1"))`; DERIV | Prior; oracle weak alone (several early exits also give False) |
| Same, inputs through Admission | `test_phase_f_step9d_iii::Staleness::test_differing_pin_goes_to_owner` | same oracle; runs and human records each asserted admitted `((), ())`; SIGNED inputs, derivation decides | Receipt for the input path; same weakness |
| Discriminating control (no D) | `test_assessment::Staleness::test_genuine_fix_is_stale`, `test_phase_f_step9d_iii::Staleness::test_genuine_fix_is_stale` | True | Required pair: Q11 cites both together |
| "goes to owner" consequence | none | — | **OWED, query resolved** (Repair 1, B1): proposed `test_gate_lift_l9g_group7::DifferingPin::test_differing_pin_receipt_applicability` on the 9d-iii `AdmittedRuns` fixture, subtests `differed` (`Assessments.explain`: reproduction in `"reproduced"`, `"differed" == [differing_id]`), `still_adverse` (`Assessments.adverse("code", OBL, base) == [failing_id]`), `adjudication` (`Workflow.of_kind("ADJUDICATE_DISAGREEMENT")` for target `{"record": failing_id}` gives `[({"obligation": OBL}, "REVIEWER")]`), `genuine_fix_control` (all three empty). No query routes the failure to "the owner of the differing pin" (grep evidence in the table); whether the `REVIEWER`-held adjudication is §6.7/§6.9's "owner" is the assessment owner's to confirm, and the `differed`/`still_adverse` legs hold either way. No-RERUN receipt: `test_phase_f_step9c_ii_iv::Rerun::test_never_when_it_differed_or_the_closure_is_unbounded` (Scenario). Rows Q11-01..Q11-09 in [`Q11-Q15-PIN-AND-PHASE-F.md`](SSDS-8.0-G2-L9G-2-ACCOUNT-TABLES/Q11-Q15-PIN-AND-PHASE-F.md) §D |
| §20.1 EXTERNAL pin feeding `ext` | none | the case uses §17.2 execution pins | **UNEXECUTED**: realizations cannot carry §20.1 pins (`test_phase_g_step8b::RecordedTermsAtAdmission::test_refused_not_raised`); the register §20 re-citation has no executed path |

### 5.12 Q12 §18 receipt coverage

Owner: PG §3.1-§3.5 tables and §9 build records; Manual §18.1-§18.5; catalogue §18.4. Boundary per row.

**Per-case detail (Repair 1, B1):** [`Q12-SECTION18.md`](SSDS-8.0-G2-L9G-2-ACCOUNT-TABLES/Q12-SECTION18.md), one row per existing method and per proposed
subtest (by status cell after Repair 4: 133 rows; 93 RECEIPT, 12 of them bound at gate-lift L8c/L8f/L8l, 24 LIMITED
each with its exact strengthening, 14 OWED, 1 SETTLED NEGATIVE, 0 BLOCKED, 1 mapped to Q10). It names every method of `ForeignChanges`, `WhatIsNoForeignChange`, `DeltaKeying`, the five 2d and the four
classifier classes, and gives build-ready rows for the observe-only boundary
(`test_gate_lift_l9g_group7::Section18Boundary::test_f1_intake_kinds_on_every_route`, after `test_phase_f_step10b::Boundary::test_a_candidate_on_every_route`:
three routes, three `boundary.jsonl` lines per case, one subtest per intake kind and non-ABSORB outcome), the four
delta-existence negatives through Admission (`test_gate_lift_l9g_group7::Section18::test_2c_delta_existence_through_admission`, exact
`("REF_TARGET",)`), the classifier no-Git case (`test_gate_lift_l9g_group7::Classifier::test_no_git_process_runs`, a subprocess spy with a
control that catches `ssds.content.git.read_tree`), the objection cases (`test_gate_lift_l9g_group7::Section18::test_4a_objections_at_admission`:
`("REF_DELTA",)` at step 2, before `SCHEMA_UNSUPPORTED`; no-objection control `("SCHEMA_UNSUPPORTED",)`) and the
per-outcome effect (`test_gate_lift_l9g_group7::Dispositions::test_section18_receipt_coverage`, eight outcomes). New findings it records: the
2d `WAITING` oracle superseded and two test names contradicting bodies (rename owed to the 2d owner);
`ForeignChanges::test_an_admitted_entry_is_no_foreign_change` cannot fail as written; 4b `ok("guide")` is
non-discriminating. **Repair 2 (recheck R1):** three rows were held blocked on owner decisions that are recorded
and built: the foreign-change disposition and its `INTAKE` step (SD-115/SD-116, gate-lift L8f), the realignment
chain (SD-113, gate-lift L8c) and step 5's offer intake (SD-124, gate-lift L8l). They are now bound at those
owners' exact receipts (rows 4c-6, 4c-7..4c-7i, 5a-4). **Repair 3 (Codex recheck R-B1):** 2b-13 is not a
blocked positive: **SD-221** (record item 136, replacing SD-190) and G2 revision 9's **S-24** settle that an
`ADMISSION` entry is never an intake object, whatever paths its change gives `ssds.unclassified`; no `INTAKE` is
settled behaviour and A-G25 closes with no part built. Rows 2b-13..2b-13e map S-24's four model cases
(`cases_gl_intake.py`): the integration negative is OWED as proposed
`test_gate_lift_l9g_group7::Section18Derived::test_s24_an_integrations_uncovered_paths_are_not_intake` (DERIV, with
an absorbed-content contrast), the records-only and fence cases map to existing receipts (2b-5, 2b-7), both LIMITED with
strengthenings (Repair 4: `intake == []`; a fence subtest with an uncovered path), the absorbed
case to 2b-2, and S-24's production pin stays owed at L10. The covered-path negative 2b-5s is kept distinct and
proves nothing about uncovered paths. The summary below is an index; the table is the build detail.

| Part / subcase | Locator(s) | Oracle and boundary | Disposition |
|---|---|---|---|
| 2a `paths` grammar, 9 accepted and 17 refused forms | `test_phase_g_step2a::Grammar::test_each_form`, `…::Grammar::test_both_sites_use_it` | literal true/false per form; HELPER | Receipt (4,096 limit imported, not literal) |
| 2a `SCHEMA_RECORD` at admission; accepted path not schema-refused | `test_phase_g_step2a::AtAdmission::test_a_path_outside_the_grammar_is_a_schema_refusal`, `…::test_an_accepted_path_is_not_a_schema_refusal` | assertIn; unbound request at real Admission | Receipt; the second is negative-only (weak) |
| 2a read halt | `test_phase_g_step2a::AtRead::test_a_path_outside_the_grammar_halts`, `…::test_an_accepted_path_reads` | `(1, 0)` with reason text | Receipt (4 forms) |
| 2b INTAKE per foreign change, uncovered flagged, removal, ADMISSION is no change, position scoping, fence/ungoverned/mode-only, delta keying | `test_phase_g_step2b::ForeignChanges::*` (6), `test_phase_g_step2b::WhatIsNoForeignChange::*` (3), `test_phase_g_step2b::DeltaKeying::*` (2), `test_s3::IntakeAndExplanation::test_each_quarantined_delta_has_an_intake_obligation` | literal keys; DERIV | Prior receipts. **Settled negative** (Repair 3): an integration's uncovered paths are not an intake object (SD-221, S-24); rows 2b-13..2b-13e, production pin owed at L10 |
| 2c human classification admitted; absent targets `REF_TARGET`; enacts nothing; no execution basis; real delta; role and machinery refusals | `test_phase_g_step2c::ByAHuman::*` (4), `…::ADeltaAtAdmission::test_the_current_delta_is_admitted`, `…::ByAnotherRole::test_a_role_whose_template_lacks_the_kind`, `…::ByMachinery::test_machinery_is_refused` | exact codes; SIGNED | Receipt. Weak: the real delta checked only as not-None; GR15's disposition half and read halt untested |
| 2c F1 for intake kinds | `test_phase_g_step2c::TheBoundary::test_a_classification_is_refused_there`, `…::test_dispositions_beyond_sd69_are_refused_there` | substrings; HELPER `shadow_boundary` | **OWED**: through the observe-only composition with `boundary.jsonl` (as `test_phase_f_step10b::Boundary::test_a_candidate_on_every_route` does for candidates) |
| 2c delta existence (A1/A3, unparsed manifest, run back to Σ, ADMISSION digest) | `test_phase_g_step2c::DeltaExistence::*` (4) | HELPER `delta_began` | **OWED**: each classification through Admission with exact `REF_TARGET` |
| 2d routing, views, brief, cost | `test_phase_g_step2d::TheInvestigatorStep::*`, `…::AnInvestigatorsEnvelope::*`, `…::TheViews::*`, `…::TheBrief::*`, `…::TheCost::test_each_position_is_diffed_once` | DERIV except the envelope (SIGNED) | Receipt. The plan's `WAITING`/"not in would_issue" oracle is **superseded** by gate-lift R144-R148 (PG §6); two test names contradict their bodies (`test_phase_g_step2d::TheInvestigatorStep::test_every_one_waits_with_its_reasons`, `test_phase_g_step2d::TheInvestigatorStep::test_the_dispatcher_lists_none`): rename owed to the 2d owner, not a coverage claim |
| 3 classifier classes, bound, never deserialized, proposals, renames, advisory-only | `test_phase_g_step3::ContentClass::*`, `…::TheProposal::*`, `…::RenamesAndTheQuery::*`, `…::Importing::*` | HELPER/DERIV | Receipt. **OWED**: "no Git process runs" (PG 3c) has no test here |
| 4a seven non-ABSORB outcomes admitted; never-existed delta; paths only for QUARANTINE; earlier run's delta | `test_phase_g_step4::AtAdmission::test_each_outcome_on_a_delta_is_admitted`, `…::test_a_delta_that_never_existed`, `…::test_paths_belong_to_quarantine_alone`, `…::test_an_earlier_runs_delta_can_be_disposed_of` | SIGNED, real absorb | Receipt |
| Per-outcome effect; no derived obligation for SPLIT/ARCHIVE/RETAIN_AS_EVIDENCE/MARK_GENERATED/REJECT/DISPOSABLE; RECONCILE derives nothing (SD-114) | none | — | **OWED**: proposed `test_gate_lift_l9g_group7::Dispositions::test_section18_receipt_coverage` asserts the derived obligation set after each admitted outcome equals the set before (except QUARANTINE's S2 effect) |
| GR23/GR25 objections block ABSORB | `test_phase_g_step4::Adoptable::*` (5), `test_phase_f_step4c::RecordsOnlyAdoption::test_a_superseded_delta_and_an_adverse_disposition` | booleans; HELPER | **OWED**: `REF_DELTA` through Admission for standing, same-request, two-objection and superseded-by-another cases. No ABSORB of a delta is admitted through signed Admission in this family |
| GR25 at real step 3; abuse controls | `test_phase_g_step4::AtAdmission::test_the_authors_attested_reassessment_passes_step_three`, `…::test_a_reassessment_by_another_actor_or_unattested_is_refused` | SIGNED | Receipt (ABSORB itself ends `SCHEMA_UNSUPPORTED`) |
| 4b QUARANTINE path sets, governed key, S2 effect, ends, ACCEPT waits | `test_phase_g_step4::Quarantine::*` (9), `test_phase_g_step4::AtAdmission::test_a_quarantine_names_paths_of_its_delta`, `…::test_a_quarantine_of_the_governed_key` | DERIV and SIGNED | Receipt; at SIGNED `ok(guide)` False is likely non-discriminating, `quarantines()` discriminates |
| 53669a5 B3 (i) veto; SD-117 upheld; no-owner cases | `test_phase_g_step4::Contrary::*` (4) | DERIV (hand-built enacted ABSORB), HELPER `_record_codes` | Prior receipts; UNCLASSIFIED and EVIDENCE_SPEC owner cases **OWED** |
| 53669a5 B3 (iii) | `test_phase_g_step4::AtAdmission::test_a_delta_that_never_existed` | `("REF_TARGET",)` SIGNED | Receipt |
| 53669a5 B3 (ii) adjudication and realignment | gate-lift L8c: `test_gate_lift_l8c::EndToEnd::test_2_the_chain_from_upholding_to_restoration` and the rows of table 4c-6 | SIGNED and DERIV, at L8c | **RECEIPT at gate-lift L8c** (S-1, SD-113 decided and built), bound by Q12, not re-qualified (Repair 2) |
| Foreign-change disposition; INTAKE's disposition step | gate-lift L8f, all 35 `test_gate_lift_l8f` methods by class: `S2Cases` (14), `TheOwner` (4), `CarriedS3` (4), `EndToEnd` (1), `TheQuarantineEffect` (1), `F1AndTheGuard` (4), `NoCrash` (4), `EachOutcome` (1), `Views` (2); table rows 4c-7..4c-7i | SIGNED at real Admission (`engine.foreign_disposition_code`), DERIV for S-3 | **RECEIPT at gate-lift L8f** (S-2/S-3, SD-115/SD-116 decided and built; Codex PASS `L8F-REVIEW-SSDS-8.0-2D79E8D8-CODEX.md`), bound by Q12, not re-qualified (Repair 2, R1) |
| F1 refuses every non-ABSORB outcome | `test_phase_g_step4::TheBoundary::test_every_other_outcome_is_refused_there` | HELPER | **OWED** through the composition, as above |
| 5a offer refused; SD-70 gate; F1 every route | `test_phase_g_step5::OfferedCandidate::*` (2), `test_phase_f_step10b::Boundary::test_a_candidate_on_every_route` | `("REF_TRANSFORMATION",)`, ref unmoved; real observe-only composition | Receipt |
| Step 5 rest (merge-base basis, touched-unit obligations, provenance, Case E) | gate-lift L8l (S-4, SD-124): `test_gate_lift_l8l_admission`, `test_gate_lift_l8l_copy`, `test_gate_lift_l8l_intake_merit`, exact methods per part in table row 5a-4 | SIGNED, at L8l | **Routed by scope to L8l** (parent R3: offer extension evidence stays with L8/L9a), built and checked there (Repair 2, R1). Not built: GR27's unconsumed advisory merge-base computation; §18.1 wording at the Manual clarification owner |

### 5.13 Q13 §19 receipt coverage

Existing receipts per method: `scratch-l9-2026-11-20/l9g-account/evidence/q13-section19-agent.md` (blocks A-I,
SHA-256 `43cf9402…0f6f`). Owner: PG §3.6 6a-6d; gate-lift L8i/L8j/L8k; F-GR29 records; Manual §19.1-§19.7.

**Every owed or weak item, build-ready (Repair 1, B1):** [`Q13-SECTION19-OWED.md`](SSDS-8.0-G2-L9G-2-ACCOUNT-TABLES/Q13-SECTION19-OWED.md), with
proposed classes `Section19ModeObject`, `…Transitions`, `…Guard`, `…Refinement`, `…Proposals`, `…Exclusions`,
`…L8i`, `…L8j`, `…L8k`, `…Freeze` and named subtests. Block B's replacement for the bare `EntryInvalid`: GR29 and
R198 allocate **no catalogue token** to the 6b refusals (only `SCHEMA_RECORD:` and `FREEZE_SOURCE:` lead with one),
so the strengthening pins each refusal's exact production message (`mode_moves.subject_mode_problems` or the
`admit_lifecycle` signature gate) per subcase B-1..B-10, plus the missing `ssds.policy` case B-11; a token
allocation, if wanted, goes first to the catalogue §8.4 / R160-R198 owner. Block H rows give fixtures and
expected values for the nested governed subject, multi-root approvals, the signed `/3` NATIVE-endpoint refusal
and a two-human `_TwoOwners` fixture that separates the 7.2.1 and 7.1.0 owners. Corrections it records: the
new-protocol owner rule is in `workplans/active/SSDS-8.0-G2-L8K-L8N-SHARED-ACTIVATION.md` ("Whole-subject
transition proof"), not SD-201; L8j's units-form proposal is admitted without `shadow_boundary`, so block D's F1
receipt stays LIMITED; `NativeReplacement::test_entire_replacement_subtree_cannot_bypass_transition` is loaded
(the evidence table's "not in inventory" note is stale). Blocked at owners: SC-G2/SD-125; SD-111; L8i items 1
and 4; L8j/SD-200's envelope-only base; the transition-signer designation (Manual clarification batch).

| Block | Receipts (principal) | Owed / unexecuted |
|---|---|---|
| A 6a mode object | `test_phase_g_step6::TheModeObject::*` (3), `test_phase_g_step6::AtRead::test_an_open_mode_halts_and_a_closed_one_reads` | Oracle weak (`"mode" in p`, not `SCHEMA_RECORD`); **OWED**: an open `mode` refused at signed `admit_lifecycle` |
| B 6b guard and transitions | `test_phase_g_step6::TheGuard::*` (5), `test_phase_g_step6::ModeTransition::*` (4) | **Weak**: `test_phase_g_step6::ModeTransition::test_the_refusals` asserts bare `EntryInvalid`; **OWED**: a reason token per refusal and the `ssds.policy` case; EXTERNAL/POLICY/UNCLASSIFIED-source only on a stub (`test_phase_g_step6::UnmovedKinds::*`); recovery kinds not shown still admitted |
| C 6c refinement, locks, parts | `test_phase_g_step6::RefinementAndLockOne::*`, `…::ModesOnly::*`, `…::Demotion::*`, `…::PartReliance::*`, `test_phase_f_step6c::Targets::test_a_legacy_import_meets_the_acceptance_rules` | Part reliance DERIV only |
| D 6d reconstruction proposals, Case D | `test_phase_g_step6::ReconstructionProposals::*`, `…::AnInvestigatorsProposal::*`, `…::CaseD::*` | F1 check is a bare `shadow_boundary` string. L8j composes F1 only for the triple status proposal; its units-form proposal is admitted with no F1, so 6d's units-form F1 receipt stays **LIMITED** until Q13 row D-1 is built (Q13 Note 2) |
| E SC-G2, Q-G7/SD-111 | — | **UNEXECUTED**: SC-G2 P reliance (SD-125), not even today's F pinned for a native consumer; §19.5 and GR6 twins; kind/domain change only DERIV (`test_phase_f_step4c::StructuralOwner::test_well_formedness_codes`) |
| F L8i | `test_gate_lift_l8i_integration::*`, `test_gate_lift_l8i_modes::*`, `test_gate_lift_l8i_release::*`, `test_gate_lift_l8i_mixed::*`, `test_gate_lift_l8i_enactment::*`, `test_gate_lift_l8i_execution::*` | **OWED**: missing-review control; LEGACY-source uncovered/mixed-source return; end-to-end length-changing release reuse; currentness/independence only in Phase F helpers; promotion freeze DERIV and BLOCKED only |
| G L8j | `test_gate_lift_l8j::SignedReconstruction::*`, `test_gate_lift_l8j_bindings::*`, `test_gate_lift_l8j_revisions::*` | **OWED**: peer-over-owner supersession; non-authorship exemption; cyclic walk; signed designation removal |
| H L8k and `/3` activation | `test_gate_lift_l8k_unit_transition::*` (incl. `…::NativeReplacement::test_entire_replacement_subtree_cannot_bypass_transition`), `test_gate_lift_l8k_subject_transition::*`, `test_gate_lift_l8k_l8n_activation::*`, `test_gate_lift_l9b::L8kTokens::*` | **OWED**: nested governed subject blocking a release; multi-root approvals; descendant domain change (SD-111); signed `/3` NATIVE refusal at the lifecycle writer; F1 refusal of the unit form; unit-move freeze under PROVISIONAL/REVOKED; records-only cross-mode adoption on `/3`; SD-201's new-protocol owner not discriminated (one human holds both designations) |
| I F-GR29 | `test_gate_lift_gr29_freeze::SubjectFreeze::test_three_directions_times_three_frozen_statuses_refuse_without_mutation` (nine subtests: L→U, U→L, L(7.2.1)→L(7.1.0) × BLOCKED, overridden PROVISIONAL, REVOKED; `EntryInvalid` matching `FREEZE_SOURCE:`; digest tuple, mode, tenure, triple, head, ref unchanged); `…::test_three_clear_directions_admit_and_end_tenure`; `…::test_resolved_challenges_allow_transition`; `…::test_frozen_sibling_does_not_freeze_unrelated_subject`; `…::test_structural_signature_control_still_refuses`; `…::test_pre_repair_prefix_replays_cold_and_from_checkpoints`; `test_gate_lift_gr29_freeze_pre3::Pre3Freeze::*` | **RECEIPT** for all nine negatives. **OWED**: token leads the reason (R198 form); resolved/sibling controls for U→L and L→L'; pre-`/3` PROVISIONAL/REVOKED and `/2`; N4's open-non-blocking and superseded-revision controls; whole-state (not per-projection) replay equality |
| Native entry/exit | §4.3 #69-#81 rows | as §4.3 |

### 5.14 Q14 §20 receipt coverage

Owner: PG §3.7 8a-8d; gate-lift L8g, L8h (R167-R180); Manual §20.1-§20.4; SD-127, SD-128.

**Per-case detail (Repair 1, B1):** [`Q14-SECTION20.md`](SSDS-8.0-G2-L9G-2-ACCOUNT-TABLES/Q14-SECTION20.md), 159 rows (by status cell: 134
RECEIPT, 10 LIMITED, 14 OWED, 1 BLOCKED), every method of the listed classes (all 41 of L8g and 40 of L8h) and
three classes the summary omitted (8a `Secrets`, 8c-ii `PackagePinned`, L8g `AtRead`). Resolved here: the two owed
imports (NOT_ACCEPTED and superseded consultation) are refused `REF_RECORD` by `authorize._external_codes` on the
`Import` fixture, with a fresh-`ACCEPTED` control; non-human imports at Admission give `AUTH_ACTOR` (Dispatcher,
runner) and `("AUTH_ACTOR", "AUTH_ROLE_KIND")` (agent under an envelope); the pre-import leg is strengthened to
`STALE_BASIS`. Supersession/floor strengthening (the check's lines 166-176, 421-427): the outside-set leg
supersedes a never-admitted id and is refused `REF_RECORD` at step 2, so it never reached the mandatory check;
assert `(False, ("REF_RECORD",))` and add the discriminating case (`NOT_ACCEPTED` naming `[a, full]` after a
`FORK` superseded `[a, b]`, and a non-consultation record) expecting `(False, ("AUTH_SUPERSEDES",))`; the pending
frame leg is refused `REF_TRANSFORMATION`, so assert `(False, ("REF_TRANSFORMATION",))`, and an EXTERNAL-specific
ADMITTED-frame rule stays deferred (plan revision 57 N1) and **BLOCKED at the 8c-ii owner**. `L8h::WrongTask`'s
expected code is undetermined statically and returns to the L8h owner (R178). Label correction: under SD-238 and
L9g D30 the positive human-AMEND set is empty under SD-189 (disclosed, not passed), not "UNEXECUTED (L8n)".

| Subfamily | Receipts (principal) | Owed / unexecuted |
|---|---|---|
| Four pin forms, refused forms, region, identity | `test_phase_g_step8a::Grammar::*` (3), `…::Static::*` (3), `…::Region::*` (4), `…::Admitted::*` (2), `…::Unchanged::test_tree_terms_parse_alike` | **OWED**: identity change for every pin member and form (only git `commit` varied); genesis secret refusal end to end (only `genesis_violations`) |
| External reads | `test_phase_g_step8a::ExecutionBasis::*` (3), `…::ScopeReached::*`, `test_phase_g_step8b::RecordedTermsAtAdmission::test_refused_not_raised` | **UNEXECUTED, refusal only** (GR35; no later owner named: L10); the Dispatcher's runnable-then-refused EXEC case **OWED** |
| Consultation schema and binding | `test_phase_g_step8b::Forms::*` (5), `…::AtRead::*`, `test_gate_lift_l8g::AtRead::*`, `test_gate_lift_l8e::TheConsultation::test_refused`, `test_phase_g_step8b::Gated::*`, `test_phase_g_step8c_i::Binding::*` (7), `test_phase_g_step8c_ii::Floors::test_a_humans_consultation_is_refused_at_authorization` | Receipt |
| Imports and currentness | `test_phase_g_step8c_ii::Import::*` (5), `…::TwoExternal::*`, `…::UnclassifiedExternal::*`, `…::NativeExternal::*`, `…::Consumer::*`, `…::PinChange::*`, `…::BoundingScope::*`, `…::Compromise::*` | **OWED** at Admission: an import citing a NOT_ACCEPTED consultation, and one citing a superseded consultation; agent/machinery import refusal only via `qualified`; pre-import refusal code unasserted |
| Mandatory supersession | `test_phase_g_step8c_ii::Supersession::*` (4), `…::Floors::*` | **LIMITED**, strengthening specified above and in table §4: `REF_RECORD`, `REF_TRANSFORMATION`, plus an `AUTH_SUPERSEDES` case that only the mandatory check can refuse |
| Read-only producer (8d) | `test_phase_g_step8d::Reading::*` (4), `…::Mapping::*`, `…::Equivalents::*` (2), `…::States::*` (2), `…::Reads::*` (3), `…::ReadFailures::*`, `…::Checkpoints::*`, `…::MalformedEntries::*` | **OWED**: "no high-water mark written"; real FORK and RETIRED producer chains (today `currentness` is mocked); SD-128's equality to the old triple (only inequality) |
| Repository link (L8g) | `test_gate_lift_l8g::*` (Designated, Undesignated, Unparseable, Disjointness, F1, TheListInForce, TheForeignPredicate, TheRepositoryMove, TheSharedGenesisFork, TheUndeclaredLedger, TheReadingReasons, TheUnreachedCommit, TheUnmatchedPath, TheAdmission, ThePackagePinnedUnit, TheNonGitPin, TheDesignModels) | Receipt; two tests skip if `qualification/ssds80/models` is absent. F1 lift and the S-6 identity are the stakeholder's |
| RECONSULT and `newer` (L8h) | `test_gate_lift_l8h::*` (Triggers, Compromised, SchedulingAndContinuity, MoreStanding, Producer, Advisory, AtAdmission, LaterUnqualified, MultiRepository, ProducerStructure, TypedObservation, PrincipalUpdates, PrincipalOtherAnswers, IssueBasis, FencedAnswer, WrongTask, HumanAndHistorical, NoPlanAmend) | Receipt; human AMEND **UNEXECUTED** (L8n, SD-238); attention ANSWER built on `/3` at L8m (`test_gate_lift_l8m_admission::NewerExternal3::test_the_escalation_attention_is_answered_end_to_end`; `/1` keeps the refusal; Repair 2); RECONSULT stranded under F1 (L10 beside R148). Reconcile the L8h build receipt's "in progress" header with revision 156's "L8h checked" before citing it |
| Non-git consultations; reliance without import | `test_gate_lift_l8g::TheNonGitPin::test_nothing_is_read_or_submitted` (refusal) | **UNEXECUTED** (GR37/R169; SC-G2/SD-125) |

### 5.15 Q15 Phase-F carry receipt coverage

Owner: PG §4 final paragraph, §6, §10; Phase F exit evidence.

**Per-case detail (Repair 1, B1):** [`Q11-Q15-PIN-AND-PHASE-F.md`](SSDS-8.0-G2-L9G-2-ACCOUNT-TABLES/Q11-Q15-PIN-AND-PHASE-F.md) §A-§C,
rows Q15-01..Q15-60, one per method of each wildcard class below, with exact strengthening messages from
`orchestrator/src/ssds/ledger/schema.py` for every LIMITED negative. Cross-references to Q12 now name Q12 table rows.
`Geometry::test_t5_leaf_and_subject_demotion` is a positive control, not a `STRUCT_MODE_MIXED` negative.

| Carry | Receipts | Disposition |
|---|---|---|
| D-C7-OBJECTS step 2 (no execution basis on intake records) | `test_phase_g_step2c::ByAHuman::test_an_execution_basis_is_refused` | Receipt; disposition half schema-only; no read-halt test |
| D-C7-OBJECTS step 6 | `test_phase_g_step6::TheModeObject::*`, `test_phase_g_step6::AtRead::test_an_open_mode_halts_and_a_closed_one_reads` | Receipt at validator and read; signed lifecycle refusal **OWED** (as Q13 A) |
| D-C7-OBJECTS step 7a and 7b-iii baseline | `test_phase_g_7a_schema::ClosedObjects::*` (5), `test_phase_g_7a_schema::AuthenticatedObjects::test_malformed_chain_keeps_previous_readable_prefix`, `test_phase_g_7a_admission::PrefixControls::test_malformed_incoming_objects_are_schema_record_without_append`, `test_phase_g_7biii_records::ClosedBaseline::test_t1_malformed_baselines_are_schema_and_never_normalized`, `test_phase_g_7biii_records::AuthenticatedBaseline::test_t1_t20_stored_malformed_baseline_is_an_integrity_halt` | Receipt |
| D-C7-OBJECTS step 8 | `test_phase_g_step8a::Grammar::*`, `test_phase_g_step8b::Forms::*`, `test_phase_g_step8b::AtRead::test_an_open_form_halts_and_a_closed_one_reads`, `test_phase_g_step8b::RecordedTermsAtAdmission::test_refused_not_raised` | Receipt; `EXTERNAL_ACCEPTANCE` triple extra-member negative **OWED** |
| D-C7-OBJECTS step 11 (genesis `approval` grammar) | none | **UNEXECUTED**: step 11 blocked on Q-G3 (SD-107/SD-122); `orchestrator/src/ssds/admission/genesis.py` still reads `approval` with `.get` |
| Intake beyond ABSORB | Q12 | as §5.12 |
| `paths` validator (8230421 N3) | Q12 2a rows; `test_phase_g_step2c::ByAHuman::test_a_target_that_does_not_exist_is_refused` | Receipt |
| INTAKE keyed by intake object | `test_phase_g_step2b::ForeignChanges::test_one_obligation_per_foreign_change_keyed_by_its_absorption`, `test_phase_g_step2b::DeltaKeying::*`, `test_phase_g_step2d::TheInvestigatorStep::test_one_per_intake_object_held_by_the_investigator`, `test_phase_g_step2d::AnInvestigatorsEnvelope::test_an_investigator_classification_is_admitted` | Receipt |
| Cutover source-mode condition (catalogue §7.4) | `test_phase_g_7a_frames::Prospective::test_source_mode_change_kills_existence_and_currency_consistently`, `test_phase_g_7bi_conditions::ConditionPredicates::test_t15_source_mismatch_is_no_frame_not_permission` | **LIMITED** (only `no_frame == "ill-formed"`). **OWED**, located: proposed `test_gate_lift_l9g_group7::Section15::test_cutover_source_mode_finding`, subtests `prospective` and `conditions` (the two fixtures above) asserting `("STRUCT_MODE_MIXED", "s1", "cutover source differs from the admitted mode") in {(f.code, f.unit, f.detail) for f in frame.structural.findings}` (emitted by `StructuralCheck._release_and_modes`, `orchestrator/src/ssds/derivation/structural.py`), and control `matching_source` (`prepare(); cutover()`: findings `()`, `exists` True). Rows Q15-43..Q15-48 |
| Cutover carried by an integration | `test_phase_g_7bi_integration::Integration::test_t10_t19_empty_carrier_integrates_and_binds_at_actual_entry`, `…::test_t17_condition_wait_is_idempotent_and_same_enactment_can_progress` | Receipt (D3; D4 in `…::test_t16_d4_migrate_retains_verifier_minimum`); PLAN BLOCKED (SQ10) |
| `STRUCT_MODE_MIXED` for a cutover | `test_phase_g_7a_frames::WitnessControls::test_membership_move_into_cutover_subject_is_not_covered`, `…::test_cutover_does_not_exempt_an_unrelated_membership_crossing`, `test_phase_g_7bii_geometry::Geometry::*`, `test_phase_g_7biii_unit::Window::test_t14_no_record_is_struct_mode_mixed_and_nothing_moves`, `test_phase_g_step6::ModesOnly::test_an_adopted_move_across_modes_alone_is_refused` | Receipt |
| SD-82 periodic binding-health check | step 9's built parts: `test_phase_g_step9::CompromisedRestorer::*`, `…::LedgerStored::*`, `test_phase_f_step9g_iii::Recorded::*` | Built parts receipt; the periodic check **UNEXECUTED/DISCLOSED** (SD-82/SD-129; `report_availability` has no production caller) |
| `revisions` folding and checkpoint resume at real size (step 11) | none | **UNEXECUTED** (authorization-gated, Q-G3); fixture-scale parity tests are not this carry |
| `intake.neutral_auto` (SD-106) | none | **OWED**, specified: no code builds it; "off" is shown by `Policy.parse` rejecting an `[intake]` table (`ValueError`, "policy schema 1 has only schema"), and a machinery `ABSORB` of the real step-4 `AtAdmission` delta is refused `("AUTH_ACTOR",)` (Dispatcher-key and human-binding variants; token from `admission/authenticate.py`, PG §6 names none). Rows in table §C2 |
| D5 object-member registry (§10) | none | Never built; closure shown field by field (disclosure) |

### 5.16 Q16 group-7 and A10 replay receipts

Proposed `test_gate_lift_l9g_group7::Replay::test_group7_and_a10_replay_receipts`, one `subTest(trajectory=…)` per
row. Repair 1 (B3, B4, B1's A10 row) replaces the summary rows with two immutable tables:

- **Group-7 and S-5 RP trajectories:** [`Q07-Q16-CORE-AND-RP.md`](SSDS-8.0-G2-L9G-2-ACCOUNT-TABLES/Q07-Q16-CORE-AND-RP.md) §C gives the one
  harness (inputs captured, refused lifecycle attempts included; named prefixes; cold, every-prefix checkpoint and
  second-cold derivation after `discard_caches()`; re-decision of every `ADMISSION` request through L9d's
  `Replaying` and of every lifecycle attempt through a fresh `admit_lifecycle`; the projection `rp(h, n)` with
  modes, tenure, membership, binding/ACC, runs, obligations, `integrated`, item state and decisions), and §D the 26
  trajectories with fixture, event sequence and literal expectations: RP-19 (four inputs at the model's kinds),
  **RP-63a** (63ddf91 (a), the B3 case), RP-63b/RP-051, RP-61b, RP-61a/c, RP-f03, RP-f22, RP-362, RP-62, RP-63.1,
  RP-63.2, RP-63.3, RP-71.2-U (UNGOVERNED source), RP-71.2-L, RP-72, RP-71.1/72.2, RP-73, RP-76, RP-79a-d and
  RP-81.1-3/.q/.s/.d.
- **A10 §7 case 24:** [`Q16-A10-CASE24.md`](SSDS-8.0-G2-L9G-2-ACCOUNT-TABLES/Q16-A10-CASE24.md) binds L9d's harness as the detailed owner (no
  duplicate): each of the 82 generated `test_gate_lift_l9d_replay::WholeLedgerReplay::test_NN_*` tests by exact
  name, its builder (slice module, class, method, kwargs) and its A10 §7 case(s); every mechanical case 1-13 and
  15-23 maps to at least one builder; case 14 is a review discriminator. The compared owner projections are listed
  there. **Boundary kept explicit (check N5):** no publisher is composed; `ABSORPTION`, fence,
  `PublicationWaiting` and lifecycle entries are derivation replay, not renewed publication or lifecycle-admission
  decisions; the harness supplies none of the group-7 trajectories above, and the builder-label mapping does not by
  itself establish each case's element completeness, which stays with L9d slices 4-6's checked qualification.

**Blocked inside Q16:** every D1/D2 passing-gate leg (AB2; AB1 for 7b-ii, routed to SQ19); PLAN (SQ10); RQ-3
binding (SQ17, pinned only); `/1`-`/3` F-REVAL-1 (SQ18, pinned only); the SD-111 positive cross-domain move; the
Dispatcher reissue of a cutover task (7a slice 4 N3) unless the real path issues one; i RN1 (§4.6) stays open at
7b-i's owner. No negative is folded into a blocked positive.

## 6. Draft checks

Evidence: `scratch-l9-2026-11-20/l9g-account/evidence/` (the first draft) and
`scratch-l9-2026-11-20/l9g-account/repair-evidence/` (Repair 1).

- **Locators:** every `module::Class::method` token in this file and in each table was checked against the 4,486 test
  IDs `unittest` loads from `orchestrator/tests/ssds/` at `b1c522a5` (`loader-ids-a0788afb.txt`); wildcard class rows
  were checked for class existence; proposed `test_gate_lift_l9g_group7` locators were checked **not** to exist.
  Repair 1's run is `repair-evidence/locator-check.txt`. The 82 L9d generated names were checked exactly.
- **Links and paths:** every relative link resolves, every cited repository path exists at the repair commit and every
  cited commit is an ancestor of `a0788afb` (`repair-evidence/link-check.txt`).
- **Whitespace and boundary:** `git diff --check a0788afb..HEAD` clean; the change is this file plus the new files of
  `SSDS-8.0-G2-L9G-2-ACCOUNT-TABLES/` (`repair-evidence/diff-check.txt`).
- **Focused run:** first draft `focused-run-1.log` (15 tests, OK); Repair 1's job is recorded in
  `repair-evidence/focused-run-2.log`.
- Repair 2 reran the locator, link and diff checks at its own commit (`repair-evidence/*-r2.txt`) and one focused
  job over the newly bound L8c/L8f/L8m receipts (`repair-evidence/focused-run-3.log`).
- These are integrity checks, not proof of semantic completeness; the step-1 detail recheck is owed.

## 7. Required answers

- **Material findings.** AB1 (now routed to SQ19); AB2's count corrected (11 passing-gate, 2 PLAN, 3 adverse
  REREVIEW); the L9g draft's status drift (AB6). Repair 1 adds: Q07's core row is PARTIAL (no same-item iteration
  history exists anywhere; a mandatory test is specified); 63ddf91 (a)'s receipt is PARTIAL (two invalid premises);
  RP is owed row-specifically for every RP-marked case except the bound parity halves of f22b4dc and #76; the cutover
  source-mode finding is asserted nowhere (now located: `StructuralCheck._release_and_modes`); the
  `Supersession`/`Floors` Boolean legs are refused at step 2 by `REF_RECORD`/`REF_TRANSFORMATION`, so the mandatory
  supersession check had no discriminating negative; 6b refusals carry no catalogue token; several smaller
  oracle/label defects listed in each table's notes. No new SERIOUS CHALLENGE.
- **Realized results / gate evidence; null envelope.** Engineering accounting prepared as input to the step-1
  recheck; no scientific result and no gate decision. Examined: the check, the authority set, the cited test bodies
  for §4.1/§5.1-§5.11 and the RP trajectories (author), the product owners named for B2/B3, and §5.12-§5.15's
  families through four delegated read-only analyses (author-sampled, mechanically checked). Not examined: real
  ledgers; full regression (relied on revision 215's record); bodies under §4.5's locators; product source beyond
  the cited lines; chain-scale cost; G2/G3/G4.
- **Variants.** None of analysis, pipeline, preprocessing, model or parameter kind. One document drafted, then one
  correction round (first draft), then Repair 1, then Repair 2 (document edits after the recheck; no variant of
  any analysis). No held-out data.

## 8. Repair 1: the check's findings and the changed rows

| Finding | Repair | Changed rows |
|---|---|---|
| **B1** Q11-Q16 family labels | Per-case tables for Q11 (query resolved, not returned), Q12, Q13 (every owed/weak item), Q14, Q15 (source-mode test located) and Q16's A10 row (82 builders by exact name, reusing L9d's `REPLAYED`/`BUILDERS`); known weak receipts LIMITED with the exact assertion to add; blocked cases at named owners | §5.11-§5.16 and the tables |
| **B2** Q07 history mismatch | Row PARTIAL/OWED; foreign-witness receipts kept as related evidence; same-item e1-ended/e2 test mandatory (e1-only refusal, e2-own control); no exact receipt exists (searched) | §4.1 later_iteration; §5.7; table §A |
| **B3** 63ddf91 (a) premises | Mapping PARTIAL; signed subject negative with an admitted eligible pending carrier, only the declaration ADMITTED, `ENACTMENT_FRAME`, no append or effect, plus the transformation-frame positive; unit-form receipt not substituted; included in Q16 as RP-63a | §4.1 63ddf91; §4.7; table §B, RP-63a |
| **B4** RP trajectories | One harness and 26 trajectories with fixtures, events, named prefixes and literal expectations, refused lifecycle attempts captured; blocked positives stay blocked, negatives stay executable | §4.7; §5.16; table §C-§D |
| N1 | Slice-1 read record named | §3.1 7b-i |
| N2 | AB1 routed to SQ19; questions file rebound at `9b11ad85…c4ad` | Naming; §1 AB1; §3.1; §3.3 |
| N3 | Retained (revision 206; SD-250; #80/#81 built) | AB6 unchanged |
| N4 | AB2 count corrected | §1 AB2 |
| N5 | L9d boundary kept explicit | §5.16; A10 table |
| N6 | Limits kept (Q01/Q02/Q04, Q03/Q05/Q06, §19 inputs 2/4, 051cce3, f03b15e, F-GR29, i RN1, Dispatcher reissue, `/1`-`/3`, P reliance, non-git paths, deferred positives) | unchanged rows; §5.16 blocked list |

### Repair 2 (same-family recheck of `4b056db5`: R1, C1-C3)

| Finding | Repair | Changed rows |
|---|---|---|
| **R1** rows blocked on recorded, built decisions | Q12 4c-7 bound at gate-lift L8f (35 methods by class, rows 4c-7a..4c-7i); 5a-4 routed by scope to L8l with the exact L8l receipts per built part, and what stays unbuilt named; the sweep found two more: 4c-6 (SD-113 realignment, built at L8c) and Q14 14.137's `/3` attention ANSWER (built at L8m, `NewerExternal3`). 2b-13 was then kept BLOCKED in error (corrected in Repair 3) | §4.2 §18 row; §5.10; §5.12 lead and three summary rows; §5.14 L8h row; Q12 4c-6, 4c-7*, 5a-4, blocked list, notes 3-5; Q14 14.137 and its blocked list |
| **C1** Q07 E4 and fallback | E4 via `f.prepare("item", …)` (`AUTHOR_SLOTS`); `structure_delta` equality premise; fallback narrowed to real-Admission refusals; the `reapply` helpers named and why they supply no receipt | §5.7; table §A |
| **C2** lifecycle re-decision pinning | §C step 4 pins `held_head` and `commit` as L9d's `Replaying` does | table §C |
| **C3** hand-back routing | AB6 items (a)-(e) with owners | §1 AB6 |
| Optional | RP-61a/c (c) adds the D4/D3-AUTHOR and D3/D2-AUTHOR ledgers; RP-19 L2's ordinary D4 MIGRATE integration marked a hypothesis | table §D |

### Repair 3 (Codex cross-family recheck of `bb0dff31`: R-B1, N-R1, N-R2)

| Finding | Repair | Changed rows |
|---|---|---|
| **R-B1** S-24 kept as a blocked positive | 2b-13 bound to SD-221 / G2 S-24 / gate-lift C39 as a settled negative; the positive-mechanism blocker removed; S-24's four model cases mapped (2b-13a OWED proposed with its contrast, 2b-13b/c/d to existing receipts); S-24's production pin owed at L10 (2b-13e), not claimed run; 2b-5s kept distinct | Q12 2b-5s, 2b-13..2b-13e, blocked list, note 4, counts; §4.2 §18 row; §5.12 lead and 2b row; §8 Repair 2 R1 row |
| **Sweep** | Every BLOCKED/UNEXECUTED row of this file and the six tables was listed with the ids it cites (SD, GR, Q-G, SC, F, A12, L10, SQ); each id was searched in the stakeholder record and the G2, gate-lift and Phase G plans for a later replacing, superseding or deciding entry. Only S-24 (SD-221) superseded a row. Still held at their owners: A12 (SD-161), SD-111, Q-G3 (SD-143, deferred), SC-G2/SD-125, SD-82/SD-129, GR35/GR37 at L10, SD-70's adopted-A frame (A12), SQ10-SQ19 (open questions). SD-200 states a rule without a code (Q13 G row), which is an undetermined expected value, not a block | as above |
| **N-R1** 5a-4 boundaries | Each cited L8l test given its exact boundary (SIGNED, COMPOSED, HELPER or DERIV) | Q12 5a-4 |
| **N-R2** duplicate route and the L8j F1 claim | Q15-05 routed to Q13 A-2's `Section19ModeObject::test_open_mode_refused_at_admit_lifecycle` (no duplicate method); §5.13 block D now says the L8j units form has no F1 | Q15-05; §5.13 block D |

### Repair 4 (fresh same-family recheck of `4040d015`: PASS, notes N1-N6)

| Note | Repair | Changed rows |
|---|---|---|
| N1 | 2b-13c LIMITED: add `intake == []`; 2b-13d LIMITED: 2b-7 changes only covered `impl.md`, so a fence subtest with an uncovered path is added to the proposed 2b-13a method | Q12 2b-13c, 2b-13d, counts; §4.2; §5.12 lead |
| N2 | Duplicated "Prior receipts." removed | §5.12 2b row |
| N3 | Q15-02 cites Q13 A-2's `Section19ModeObject::test_open_mode_refused_at_admit_lifecycle` | Q15-02 |
| N4 | The human `NEWER_EXTERNAL` AMEND positive case moved out of Q14's blocked list to a "Settled dispositions" entry (empty under SD-238/SD-189) | Q14 lists |
| N5 | 5a-4's boundary text moved to the boundary column; `SignedOffer`/`NamedOffer` stated to run only with `fixture_offers=True` on a joint fixture ruleset | Q12 5a-4 |
| N6 | Q13 A-2 gains a closed-`LEGACY` admitted control subtest, citing the existing receipt `test_phase_g_step6::ModeTransition::test_it_acts_at_its_admission_and_ends_the_tenure` | Q13 A-2 |
