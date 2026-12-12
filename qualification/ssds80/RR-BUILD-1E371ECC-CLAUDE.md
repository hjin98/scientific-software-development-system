# REREVIEW, A20 and A21: build record, slices 1-3

**Built and checked by the same family (Claude) on signed scratch fixture ledgers; reviewed once by the other family
(Codex Sol: NO-PASS, blockers 1-4), repaired, not integrated, not accepted.** The Sol review is filed as
[RR-BUILD-REVIEW-62016C39-CODEX.md](RR-BUILD-REVIEW-62016C39-CODEX.md); the repairs, their checks and their state are
in [RR-REPAIR-1E097A6F-CLAUDE.md](RR-REPAIR-1E097A6F-CLAUDE.md), and the second round (Sol's narrow recheck, NO-PASS,
and the repairs to `75d905410`, detailing revision 3j) in
[RR-REPAIR2-75D90541-CLAUDE.md](RR-REPAIR2-75D90541-CLAUDE.md); the later record governs wherever they differ.
Governing SSDP 7.2.1. Plan: the build detailing
[`SSDS-8.0-G2-REREVIEW-DETAILING-DRAFT.md`](../../workplans/active/SSDS-8.0-G2-REREVIEW-DETAILING-DRAFT.md),
revision 3d, a proposed draft. It realizes three accepted G2 register rows: revision 11 row 2 (b) (A13's
`REREVIEW`), S-45 (A20's second form and SD-301's precedence) and S-46 (A21's provisional reliance). Claude (Opus 5.5)
built it as the D4 builder and wrote this AI-asserted record. The record adds no PASS of its own, and it is not
stakeholder acceptance.

**The candidate.** Branch `claude/rr-build` at `1e371ecc993dc27db6aa5a5cb7fa2f2b6c1c295a`, twelve commits on
`cf712cbd1` (detailing revision 3c), whose base is the integrated tip `1f5436bed` (plan revision 239). The full suite
ran at `1e371ecc9` with one F11 failure. The commit that files this record and the three check records
(`c4a2860ad`) changes only `qualification/ssds80/*.md`, which no SSDS test reads. The coordinator then repaired F11 at
`e8ebd1d044ced46c5dcc8eea032c8ae193916d6f`, the build's final code commit; the full suite ran again there with no
failure (see "Full suite"). This update and the slice-3 check record are filed in a later records-only commit
(`62016c390`). The repairs that followed run to `1e097a6f9` (detailing revision 3g), then to `75d905410` (revision
3j); apart from this paragraph and the leading items, the body below is as filed at `62016c390`.

## Leading items

- **SERIOUS CHALLENGE: two open since the repair rounds** (see the repair records): detailing §11 item 17, whether a
  `REVIEW`'s judged-content entries must be `EXACT` under catalogue §4.3; and SC-A8-CYC (§11 item 16), A-8's
  attribution on equivalence-hop graphs with an interior cycle. As built at `62016c390` none was raised: the
  accepted text of A13, A20 and A21 was built as written through the real owners, with no new refusal code, wire
  construct, record kind, schema or system ID. The cache key moved once, `ssds-derivation/31` -> `/32`.
- **Sol's review of `62016c390`: NO-PASS**, blockers 1-4 (A-8 attribution; B3; C2-10's controls and N5's genesis
  widening; m4), no SERIOUS CHALLENGE. All four were repaired to the same-family checks' satisfaction (recheck PASS
  at `7fcfddc9a`). Sol's narrow recheck of `c7441ce3a` is NO-PASS: blockers 1 and 2 closed, 4 conditional on item 17,
  3's N5 widening residual, plus an equivalence path limit; the second round's repairs to `75d905410` have a
  same-family PASS, and one narrow Sol check of that production delta is owed, then acceptance. State, open owner
  items and the full suite: [RR-REPAIR2-75D90541-CLAUDE.md](RR-REPAIR2-75D90541-CLAUDE.md).
- **B3 is no longer a stop.** RR-11's two edge variants are executed through signed Admission (`UNKNOWN` authorship
  by absorbing a part's output away and back), in both forms and at both schemas; §11 item 15 is closed.
- **Superseded below:** the m4 row's equivalence claim (replaced by the `CoveredMove4` discriminator, whose premise is
  item 17's open question); the N1 and N5 disclosures (C2-10's own-frame controls are built; every A21 `/4` cell now
  starts from a deployed-mode genesis, with the `/1`-`/3` and X4 stops left); A-8's first walk and item 16's
  "fails closed"; and the "owed" Sol review in "Checks" and "Not done".
- **The full suite's F11 failure is repaired.** At `1e371ecc9`, 5342 tests ran with 1 failure: `test_fitness`'s F11
  import rule, because slice 2's F-RR3-2 move made `admission/authorize.py` import the internal module
  `ssds.derivation.outcomes`. The coordinator (Claude, D4 author) repaired it at `e8ebd1d04` by the route this record
  proposed: `ADVERSE_CONSULTATION` is exported from `ssds.derivation`'s public API and imported from there, keeping its
  one owner in `outcomes.py`. The full suite at `e8ebd1d04`: 5342 tests, no failures or errors.

## Commits

| Commit | Slice | Content |
|---|---|---|
| `5f0347f89` | 1 | Production: `REREVIEW` forms 1 and 2 on `ssds-rules/4` under S-45's precedence (R13's single chain owner, `_item_level_routes`); `JUDGED`, `judged_authors`, `revoked_reviews`; briefing, `missing_records`, renderer; `/32`. The g2r11 and probe pins converted (§7.6) |
| `db97053ce` | 1 | `test_rereview_build.py`: RR-4 to RR-14, A20-1 to A20-7, A20-9 |
| `f749838df` | 1 | RR-8's item-changing AMEND cell |
| `51e1373fe` | 1, repair 1 | RR-8's re-standing objection (B1), RR-5's `provisional_kinds` leg (B2), B3's stop recorded, note 7 (`Briefing.carried`'s loop keys `REREVIEW` as `REVIEW`) |
| `1b1a4d292` | detailing | Revision 3d: labels slice 1's detailing edits; discloses B3 and C2's equivalent member |
| `2df3d76f3` | 2 | Production: A21's terms in S2 (`Support.reliance`, `_prov`, `j₀`; `reconstruction.ancestor_records`, `_applicable`), the A-8 `blocked` lines, `ADVERSE_CONSULTATION` moved to `outcomes.py`; the forecast `F` -> `P` pin moves |
| `acfe4c2c0`, `a520cc051` | 2 | `test_a21_reliance.py`, `test_a21_frames.py`, `_a21_fixture.py`: the A21 cells |
| `1e43413bb` | 3 | The slice-2 check's N2 cell (`OutOfTenureAdverse`, kills MC3); N3's docstring and `REF_TARGET` pin |
| `4072ec247` | 3 | RR-15, A20-8 and C2-14's replay cells; `_rr_replay.py`; RR-15's refusal-set and declaration digests |
| `cedbb614f` | 3 | §9's model wording (`cases_gl_review_x.py`) |
| `1e371ecc9` | 3 | Detailing §11 item 16 (the slice-2 check's N4) |
| `c4a2860ad` | 3 | This record and the three check records (records only) |
| `e8ebd1d04` | 3, repair | F11: `ADVERSE_CONSULTATION` exported from `ssds.derivation` (`derivation/__init__.py`) and imported from there in `admission/authorize.py` |

Production changes are confined to four commits under `orchestrator/src/ssds/`: `5f0347f89`, `51e1373fe` (note 7's
one line in `briefing.py`), `2df3d76f3` and `e8ebd1d04` (F11's export). Together they touch
`admission/authorize.py` (one import), and in `derivation/` `__init__.py` (one export), `briefing.py`, `history.py`, `missing_records.py`,
`outcomes.py`, `queries.py`, `reconstruction.py`, `support.py` and `workflow.py`, plus `interface/render.py`
(293 insertions, 85 deletions against `1f5436bed`). `admission/checks.py`, `admission/legality.py`, `ledger/`, the
Dispatcher and the wire schema are unchanged.

## Checks

| Subject | Same family (Claude) | Other family |
|---|---|---|
| Slice 1, `cf712cbd1..f749838df` | [NO-PASS: B1, B2, B3](RR-SLICE1-CHECK-F749838D-CLAUDE.md) | — |
| Slice 1 repair 1, `f749838df..51e1373fe` | [PASS (bounded); B3 a recorded open stop](RR-SLICE1-RECHECK-51E1373F-CLAUDE.md) | — |
| Slice 2, `51e1373fe..a520cc051` | [PASS; notes N1-N5](RR-SLICE2-CHECK-A520CC05-CLAUDE.md) | — |
| Slice 3 with the F11 repair, `a520cc051..e8ebd1d04` | [PASS; notes C1-C5](RR-SLICE3-CHECK-E8EBD1D0-CLAUDE.md) | — |
| The assembled build | — | owed (one Sol review, §10) |

## Cells

Every cell goes through signed scratch Admission and the real derivation, Dispatcher, Admission, Judgments, status,
`blocked` and brief owners, with no seeded facts and no patched owners. The exceptions are the ones §7.1 allows:
mutant runs (outside the modules) and C2-14's structural guard. `REREVIEW`/A20 cells on `/4` run at schema 1
(`Build4`) and on activated schema 2 (`Build4Schema2`). A21 cells run on activated schema-2 `/4`.

**Slice 1 (`test_rereview_build.py`, `test_rereview_slice0_probe.py`, `test_gate_lift_g2r11_item_level.py`).**
- RR-1 to RR-3 (P8, part-naming, human), RR-10 (the H1 control, the unrevoked answer's tightened pin, H2 and H3) and
  RR-13 (row 2 (a) unchanged) in the converted probe; RR-4 to RR-9, RR-11, RR-12, RR-14 and A20-1 to A20-7 and A20-9
  in the build module. The `/2` and `/3` fixtures were built by overriding `SYSTEM` and `MODES` only.
- A20-9's built outcome: the domain owner's adverse supersession of an agent's passing answer is admitted, and once it
  is revoked exactly `REREVIEW(target, it)` is derived and completes (§11 item 13).
- §6's boundaries are request-level rejections (`AUTH_ENVELOPE`, `OBLIGATION_NOT_DERIVED`), as §6 now says.
- Findings recorded in the detailing rows: RR-5's `RISK_OVERRIDE` does not reach an item-level target (it predates
  the build, row 2 (a) shares it, owner item for §10.5's provisional scope), and the provisional leg is reached through
  `[workflow] provisional_kinds`; RR-8's re-standing objection ends `REREVIEW` through the route, not C4; an
  Objective-only AMEND keeps the target, so form 1 derives.

**Slice 2 (`test_a21_reliance.py`, `test_a21_frames.py`).**
- Leg 1: E-1 (L6, N4's consumer at `P`), L3, L4 and N5 refused `STALE_BASIS`, L7 (GR6), L10, L15.
- Leg 3: X1-X9, X7 (C2-13, mandatory) through genesis.
- Leg 2: C2-1 to C2-13 and C2-15. R18 (C2-10's new-tenure frame, mandatory) and C2-8 (a new schema-2 fence cell,
  mandatory) were built end to end.
- A21-I1 to A21-I4 (A21-I4 renders the core in one process and admits a gate `ACCEPT` citing it in a second process on
  the same persisted ledger, with no `REF_OBJECT`), and A21-I5 (i). A21-I5 (ii) is optional and was not built.
- C2-14: the frozen `/1`-`/3` and schema-1 `/4` contrasts, static-graph equality, and the structural guard.

**Slice 3.**
- **RR-15 and A20-8** (`Cells.test_rr15_replay_form_1`, `Cells.test_a20_8_replay_form_2`, at both schemas;
  `FrozenCells.test_rr15_replay_frozen_form_1` and `test_a20_8_replay_frozen_h2` on `/1`, `/2`, `/3`). Through
  `_rr_replay.assert_replay`: at the heads before and after the revocation and after the `REREVIEW` completes, the
  cold replay of the ledger prefix equals the warm derivation from a checkpoint at that head, and the history resumed
  from that checkpoint equals the cold head. The observation covers every derived obligation with its discharge and
  readiness, every item route, every subject's validity, reliance and `blocked` reasons, and every record's currency
  and status. A checkpoint keyed `ssds-derivation/31` is rejected (`CheckpointInvalid`). On `/4` the replayed values
  are the build's (`REREVIEW` derived at the revocation's head only, `lost` the revoked answer); on `/1`-`/3` no
  `REREVIEW` at any head.
- **RR-15's cache and codes** (`Cache`): `checks.REASONS` (75 codes) and `SCHEMA2_GATE_REASONS` (5) and the record
  declaration map are pinned to SHA-256 digests computed at the base `1f5436bed`.
- **C2-14's replay** (`Leg2.test_c2_14_replay`): heads before and after a status record, after a consumer admitted at
  `P`, and after a passing acceptance; `F`, `P` through term (3) with its `blocked` line, then `T`.
- **R18's head** (`NewTenureFrameReplay`): the signed cutover record is the last entry, before any acceptance of its
  enactment. The cold and warm states at that head are equal, and the cutover frame derived from each gives R18's
  shape facts and `P (3, the status record)`. A `/31` checkpoint is rejected.
- **N2** (`OutOfTenureAdverse`): `s1` `UNGOVERNED` with a counting `RECONSTRUCTED` record on r0. Enactment e1 (changed
  bytes, r1) records its cutover and a `FAIL` frame `ACCEPTANCE` of r1 is admitted (`F` in the admitted state, R10a's
  shape). A second carrier e2 (unchanged bytes) records its cutover. In e2's frame the adverse acceptance stands on
  another triple, is outside the new tenure and not bound to it (`counts_for_tenure` false), and the value is
  `P (3, the status record)`.
- **N3:** `Gated.test_c2_11`'s docstring now says the cell asserts no adverse `ACCEPTANCE` and points to
  `test_a21_frames.PreTenureAdverse` for (d)'s adverse-`ACCEPTANCE` leg; C2-3's R13 cell asserts Admission's `REJECT`
  with `refused == ((rid, ("REF_TARGET",)),)`.
- **RR-16 and §9:** `run_models.py` exits 0; `cases_gl_review_x` keeps 56 cases, 7 `proposed`, 0 misses; the output
  is byte-identical before and after the wording change. The three "until row 2 (b) is built" clauses now give the
  system split (`/1`-`/3` frozen under SD-300; `/4` since `5f0347f89`). `test_gate_lift_l8e` (53 OK) and
  `test_gate_lift_l8g` (41 OK) pass.

**Slice-3 differential against the base (§8, "on `/1`-`/3` ... equals the base's").** Scripted, not a committed cell,
because it needs the base's source tree. Each frozen-system cell builds its ledger with the build's source; the
persisted ledger is then observed at every position in two subprocesses, one on the build's `src` and one on
`git archive 1f5436bed orchestrator/src`, and the observations are compared, together with the final checkpoint's
body, digest and key without `system`. Result: see "Differential" below.

## Mutant controls

Each mutant is a copied `src` tree with exact one-occurrence edits; tests run from the clone with `PYTHONPATH` set to
the copy, and subprocesses inherit it.

| Mutant | Verdict | Killing cells, or the reason it survives |
|---|---|---|
| m0 no-op (slice 1) | survived | control |
| m1 no `REREVIEW` | killed (8) | RR-1 to RR-3, A20-1, probe H2 |
| m2 derived on `/1`-`/3` | killed (22) | RR-14, A20-7, `Histories1`, the g2r11 premises |
| m3 C5 dropped; m3p on `Provisional4` | killed (6); killed | RR-5, RR-9; RR-5's policy leg |
| **m4 C3 dropped** | **survived** | equivalent on the reachable histories: a part output moved by a foreign write reopens that part, so the item-level `REVIEW` is not derived and C3 never decides (row 2 (a) has the same structure). The slice-1 checker accepted this with a caveat: no exhaustive search was made for a history in which outputs move and the part stays discharged |
| **m5 C4 dropped; m5r on B1's cell** | **survived** | equivalent by source: with a standing item-level objection the item-level `REVIEW` is derived only through `carried_review_owed`, which needs no reviews on the target, so it has no answer; B1's cell ends `REREVIEW` through the route |
| **c2p, C2 without `DISCHARGED_PROVISIONAL`** (the slice-1 recheck's) | **survived** | equivalent to C5 by source: an answer current at `P` is unsuperseded, unvetoed, not `REVOKED` and not lost, so C5 already suppresses (§7.5) |
| m6 `HUMAN` holder | killed (2) | RR-3 |
| m7 `revoked_reviews` without `REREVIEW` | killed (4) | RR-3, RR-9, RR-12 |
| m8 `judged_authors` falling back to `UNKNOWN` | killed (2) | RR-11 |
| m9 derive-and-wait | killed (5) | RR-5 (the first assertion, no `REREVIEW`; the early-issued-result check comes later in those cells and was not isolated) |
| m10-m15 | all killed | A20-1, A20-2 (m10, m13); A20-4, A20-3 (m11); A20-5 (m12, m14); A20-6 (m15) |
| `nonlive` (the slice-1 check's form 2 over visited records) | killed | A20-2's chain cell |
| **`n7`, note 7 reverted** | **survived** | RR-12's loop comparison is a consistency check, not a discriminator: the loop is empty for both kinds on the built histories |
| slice-2 no-op | survived | control |
| M-T1, M-T2, M-T3, M-member, M-adcons, M-unclass, M-R2, M-nonact, M-activation, M-gates, M-overlap, M-tenure, M-bound, M-ordinal, M-exact, M-flat, M-reject, M-min, M-cont, M-withheld, M-literal, M-adverse-acting, M-inspect (both legs), M-guard, M-order (unsorted; no deduplication) | all killed | as A21 §6 and §7.5 name them (slice-2 report) |
| **M-currency, M-status** | **killed by error** | they put `Support.current` or `reconstruction_status` inside term (3), and the S2 solve recurses (`RecursionError`) on C2-4 and C2-5. The slice-2 check's value-level variant MC1 (currency from a side solve with A21 off) is **killed by value** at C2-4 and C2-5 |
| MC2 (the check's; (c) on the exact triple only) | killed | C2-9, R10a |
| **MC3** (the check's; adverse acceptances without `ten(j)`) | survived slice 2; **killed in slice 3** | `OutOfTenureAdverse` gets `F` instead of `P` |
| M-cache (slice 3; `_resume` ignores the key's `system`) | killed (4) | the four replay cells, "CheckpointInvalid not raised" |
| slice-3 no-ops (on N2 and `test_a21_frames`; on the four replay cells) | survived | controls |

M-order-set is not built: A21-I5 (ii) is optional and was not built.

## Pins moved

All moves were forecast by §7.6; no unforecast pin moved.
- Slice 1: the seven `ssds-derivation/31` pins -> `/32` (`test_gate_core_slice2` l.57, `test_sd264_ordinary_deltas`
  l.170, `test_a18_binding` l.24, `test_gate_slice2b_g14_g15` l.51, `test_phase_g_7biv_replay` l.80,
  `test_phase_g_7biii_replay` l.45, `test_gate_lift_l7b` l.368); g2r11 `lost_adverse` l.91 made system-dependent; the
  probe's completing and premise overrides under their inherited names; the `Histories` cells split by system;
  `Histories4Schema2` added; the three `/1` completing cells stay `expectedFailure` citing SD-300.
- Slice 2: `test_a19_legacy_approvals` l.92, 121 (admitted at `P`, then `T`; one test renamed), 141, 149, 185, 224,
  249, 286; `test_phase_g_7bii_consumers` l.136; `test_phase_g_7biii_unit` l.856 and T18's docstring; docstrings only
  for E-2, F-Q13-E2 and E-3. Before the pin edits the seven `/4` status-proposal modules failed only at those lines.
  Slice 1's schema-2 `REREVIEW` modules were re-run under A21: no pin moved.
- Slice 3: none.

## Module results

| Module | Result | Where |
|---|---|---|
| `test_rereview_slice0_probe` | 65 OK | slice 2 tip |
| `test_rereview_build` | 95 OK, skipped 1 (the schema-1 class skips the schema-2-only `missing_records` cell) | slice 2 tip; slice 3's new cells: `Build4` and `Build4Schema2` replay cells 4 OK, `Frozen1`-`Frozen3` and `Cache` 22 OK |
| `test_gate_lift_g2r11_item_level` | 14 OK, expected failures 3 (SD-300) | slice 1 |
| `test_a21_reliance` | 58 OK | slice 3 |
| `test_a21_frames` | 10 OK | slice 3 |
| `test_a19_legacy_approvals`, `test_phase_g_7bii_consumers`, `test_phase_g_7biii_unit` | 22, 5, 32 OK | slice 2, after the pin edits |
| `test_phase_g_7bi_consumers`, `test_phase_g_7biv_fence`, `test_phase_g_7biv_recutover`, `test_gate_lift_l9g_round2` | 7, 18, 22, 6 OK | slice 2 |
| Gate-core modules (`test_gate_core_slice2`, `test_gate_core_c1`, `test_gate_slice2b` and its six `_*` modules, `test_gate_lift_l9h_stakeholders`) | 14, 21, 40+1+14+2+1+9+16, 21 OK | slice 2 |
| `test_gate_lift_l8e`, `test_gate_lift_l8g` | 53, 41 OK | slice 3 |
| Root `tests.test_protocol_80_orchestrator_consolidation` | 5 OK | slice 3 (detailing body edit) |

Slice 2 watch item (A-5): the A21 module took 157 s and the seven `/4` modules 153-638 s each. No budget is set.

## Full suite

**At the final code commit `e8ebd1d044ced46c5dcc8eea032c8ae193916d6f`** (after the F11 repair), in a fresh local clone,
by the same script and runtime as below, one module at a time, 11:57 to 17:32 on 2026-12-11. **Totals: 291 modules,
5342 tests, all 291 modules OK. Failures 0, errors 0, skipped 11, expected failures 5, unexpected successes 0.** The
skips and expected failures are the ones listed below. Logs and summary: untracked
`scratch-l9-2026-11-20/rr-suite-e8ebd1d0/`.

**The earlier run, at `1e371ecc993dc27db6aa5a5cb7fa2f2b6c1c295a`,** in a fresh local clone, one module at a time (one process), each module
as `PYTHONPATH=src <runtime> -B -m unittest -v tests.ssds.<module>` from `orchestrator/`, over every
`tests/ssds/test_*.py` in sorted order. The runtime is `/tmp/claude-1000/ssds-runtime-20261115/bin/python`. The run
went from 06:19 to 11:55 on 2026-12-11 (20180 s summed over modules).

**Totals: 291 modules, 5342 tests; 290 modules OK, 1 module FAILED. Failures 1, errors 0, skipped 11, expected
failures 5, unexpected successes 0.**

- **The failure:** `test_fitness.RealRepositoryTests.test_repository_has_no_fitness_violation` reports
  `Violation(code='F11', path='orchestrator/src/ssds/admission/authorize.py', detail='line 46: ssds.derivation.outcomes
  is internal to derivation')`. Cause: slice 2's F-RR3-2 move (`2df3d76f3`) made `authorize.py` import
  `ADVERSE_CONSULTATION` from `ssds.derivation.outcomes`, which is not a public module of the `derivation` component
  under the repository's fitness rules. At the base `authorize.py` defined the set itself, so the violation is new
  with this build. It is not a forecast pin, so it is reported and not patched here (it was not in slice 2's module
  runs). The likely repair keeps F-RR3-2's single owner: export `ADVERSE_CONSULTATION` from `ssds.derivation`'s
  public API (`derivation/__init__.py`, beside `adverse` and `passing` from `.outcomes`) and import it from
  `ssds.derivation`. The detailing's §5 row ("`authorize.py` imports it from there") does not name the module path,
  so that repair conforms to it. Owner: the D4 author, before acceptance. **Repaired at `e8ebd1d04` by this route.**
- **Skipped (11):** `test_rereview_build` 1 (the schema-1 class skips the schema-2-only `missing_records` cell, by
  design); `test_phase_e_review` 2, `test_phase_f_step9f_ii_iii` 1, `test_phase_f_step9f_ii_ii_live` 2,
  `test_phase_f_step9g_iii` 1 and `test_step5_review` 4, all outside this build's modules.
- **Expected failures (5):** `test_gate_lift_g2r11_item_level` 3 (the `/1` completing cells, citing SD-300);
  `test_gate_lift_l9g_group7` 2, outside this build.
- The build's modules in the run: `test_rereview_build` 106 tests OK (skipped 1); `test_rereview_slice0_probe`,
  `test_a21_reliance`, `test_a21_frames` and every module with a moved pin are OK.

## Differential

**Result: 56 ledgers, 934 positions, every observation equal to the base's; only the checkpoint key's `system`
moves (`ssds-derivation/31` -> `/32`), and the checkpoint body and digest are equal.** The ledgers are the end states
of the cells of `Frozen1`, `Frozen2`, `Frozen3` (7 each), the probe's `Histories1` (12), g2r11's `Passing` (7) and
`AdverseStopped`'s three premise cells (its three `expectedFailure` cells were skipped), `Leg1Frozen`,
`Leg1Frozen2`, `Leg1Frozen3`, `Leg3Frozen` (one each), and as schema-1 `/4` contrasts `Leg1Schema1`, `Leg3Schema1`
(one each) and the probe's `Passing4` (7; RR-13's row 2 (a) on `/4`). Every cell ran clean and no observation
raised. Each observation holds every derived obligation (kind, target, params, id, holder, plan, discharge,
readiness), every item's discharge and route, every subject's validity and `blocked` reasons, and every record's
currency and status.

Positive control: `Build4.test_rr15_replay_form_1` and `Build4.test_a20_8_replay_form_2` (`/4`, schema 1) differ
from the base at exactly one position each, the revocation's head, where the build alone derives the `REREVIEW`
obligation; every other position and the checkpoint body are equal.

Command (from `orchestrator/`): `PYTHONPATH=src <runtime> -B diff_base.py <out> <classes...>`, with the base source
from `git archive 1f5436bed orchestrator/src`. The script, its observer, the log and the summary are kept untracked
in `scratch-l9-2026-11-20/rr-s3-evidence/`. A21's schema-2 `/4` validity changes are not part of this comparison;
they are the cells' (A21 §5's "After" column).

The slice-3 checker re-ran the comparison with the same script (only its two path constants changed) and extended it:
`Passing4Schema2` (7 ledgers, all equal), and `Histories4` and `Histories4Schema2`, which differ from the base only
where `REREVIEW` is added, at heads with a revoked adverse answer (form 1) or an H2 history; their H3 end states equal
the base's. Its A21 control (Leg1 E-1) differs in `valid` and `blocked`, so the observer does see A21's changes. The
script's `History` is built without ancestry or parents (slice-3 check note C5). Replay fixtures include no loss
boundary, which §8 does not ask for (note C3).

## Disclosed realizations (slice-2 check notes)

- **N1.** C2-10's own-frame `P` and `F` controls are realized at the admitted head (`Gated`), not in the own frame.
  `P`: an acting acceptance plus a `QUALIFIED` gate decision, the eligible set exactly that decision, its currency
  `T`, the acceptance `T`, `gterm` `P`, no `j₀`. `F`: C2-12 (R15). The own frame and the enacted state are covered
  by the `T` control (`PendingAbandonedEnacted`), where `j₀` is absent. The check judged this a deviation from the
  literal placement with no loss of discriminating power; the detailing author decides.
- **N5.** The leg-2 `NATIVE` subjects are declared at genesis through the widened `SHADOW_MODES` patch that
  `RequestFixture` and about a dozen existing modules use. That is a genesis-admission patch §7.1's exception list
  does not name. The derivation reads only the admitted mode, and the frame cells reach `NATIVE` through real
  cutovers.
- **N2, N3, N4** are disposed in slice 3: N2 and N3 as cells (above), N4 as §11 item 16.
- Other slice-2 disclosures: A21-I3's `T` contrast is asserted at `queries.blocked`, its subject and dependent legs
  in the rendered gate showing; term (3)'s subject line lists its status records in ledger order; "abandoned or
  replaced" is built as "replaced"; M-overlap is killed at X7's term-identity assertion.

## Routed, not edited (non-goals)

- **F-RR-1, residual:** the G2 register's revision-12 Evidence paragraph still says "these relabels are still owed"
  (`207303b7`, around line 603); `d190b076` made them. Route: the G2 register owner's next revision.
- **F-RR3-3:** the document updates A21 §6 names — the hand-back (§3 SC-G2 and SC-A21-1, HB5, S1), Q13's E-1, E-3 and
  E-4 rows, Q14's reliance row, the Phase G plan's GR6 and the gate-lift plan's SD-125 lines. Route: each owner's next
  revision.
- No Manual, catalogue, register or stakeholder-record text was edited. The detailing draft's body was edited three
  times by the build (slice 1's §6 and RR rows, labelled by revision 3d; slice 3's §11 item 16), its front matter
  never; the detailing author labels slice 3's edit.

## Closing list (§10) and disclosures (§11)

Accepting the build would close SC-RR-1 on `/4` (SD-309) and Q-RR-2 by precedence; revision 11's L10 entry for row
2's adverse leg, on `/4`; and SC-G2 (SD-302, SD-313) on schema-2 `/4`, with SD-304 (c)'s `P` cases built and
executed. SC-A21-1 is already answered (SD-306, SD-313). The known limitations are the detailing's §11 items 1-16,
B3 (item 15) and A-8's walk (item 16) among them.

## Not done

- The Sol review (owed, §10).
- RR-11's two edge variants (B3).
- A21-I5 (ii) and M-order-set (optional).
- A `NATIVE`-subject C2-10 pending or abandoned variant, and own-frame gated C2-10 controls (N1).
- Real-ledger anything; `~/.ssds` untouched. No push, no network.

The records named here are synthetic signed fixture trajectories for developers and reviewers. No D1 or D2 meaning
is used or judged.
