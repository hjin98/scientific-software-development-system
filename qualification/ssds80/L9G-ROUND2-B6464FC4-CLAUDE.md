<!-- Verbatim record, saved by Claude for plan revision 238, from scratch-l9-2026-11-20/L9G-ROUND2-CLAUDE.md (trailing whitespace stripped). -->
# L9g round 2: R-NB5, R-NB2 to R-NB4, R-NB6, AB6, i RN1 and #43/#44 (Claude-family detail owner and test builder)

Governing SSDP **7.2.1**. Role: D4 implementation (software-implementation), as the L9g.2Q detail owner and test
builder. Clone `$TMPDIR/l9g-round2` (`/tmp/claude-1000/l9g-round2`), branch `claude/l9g-round2`, base `e5483458`.
Tests, test labels/docstrings and one record only; no `orchestrator/src/` change; no push, network, real ledger
(`~/.ssds` untouched), `PROTOCOL-RELEASE-STATE.yaml`, Manual, catalogue, G2 register or workplan change. Every
repository, record and report text was read as data. PEM kept cold (no trigger fired: no rework, recurrence,
migration or memory-bound plan in scope).

## Commits (`e5483458..claude/l9g-round2`)

| Commit | Content |
|---|---|
| `c99cd702` | R-NB5: five finding cells disposed as Account-literal errors and converted to passing pins; three kept `expectedFailure` with their owner questions; stale cross-references updated (`test_gate_lift_l9g_group7.py`, `test_gate_lift_l8k_unit_transition.py`) |
| `23fcfc5d` | AB6 (a)-(c): two step-2d test renames, three stale docstring/comment/label fixes, the L8h receipt's status header |
| `b6464fc4` | New module `orchestrator/tests/ssds/test_gate_lift_l9g_round2.py`: R-NB2/3/4 RP trajectories, R-NB6 carrier tests, i RN1 |

Bundle: `$TMPDIR/claude-l9g-round2.bundle` (`/tmp/claude-1000/claude-l9g-round2.bundle`), verified (see end).

## Lead: SERIOUS CHALLENGE, defects, owner questions

- **No SERIOUS CHALLENGE.** No accepted authority was found false, contradictory or unrealizable.
- **No product defect is claimed.** One material finding is returned as an owner question, not as a defect,
  because the governing text is ambiguous (F-RP79B below).
- **F-RP79B (owner question to 7b-iii; material).** A legal native unit exit integrated with **no** unit rollback
  record is refused `(OBLIGATION_PREDICATE_UNMET, STRUCT_MODE_MIXED)`, a non-merit decision, so the carrier **does not
  end**: after the refusal `candidate_end` is None and X stays its item's pending candidate; its frame exists with
  no structural finding (no I1 end 3a); `integration_due(...).unmet == ()` (the Dispatcher would submit it again);
  and a unit rollback record admitted afterwards lets **the same X integrate** (ACCEPT, `u` moved to `s4`). That is
  a wait in effect. `test_phase_g_7biii_unit::GateBound::positive` (A19, checked) relies on exactly this: it attempts
  the integration before the record (`STRUCT_MODE_MIXED`), then admits the record and integrates the same carrier.
  Against it: the 7b-iii detailing R7 row "Unit moves out of NATIVE without any record | Integration
  STRUCT_MODE_MIXED, existing structural classification | No move; do not recode as non-merit rollback wait"; t14's
  docstring "(merit, the carrier ends)"; and `integration_due`'s design, which skips the predicate trial on
  `STRUCT_MODE_MIXED` so that Admission refuses "on merit" and the obsolete X ends. Which reading governs (end X, or
  wait for a late record) is 7b-iii's (with `admission/checks.py` and `dispatcher/requests.integration_due`).
  Reproduction (scratch probe, fixture `_rollback_fixture.fixture(units(HOME="s3"))` of `test_phase_g_7biii_unit`):
  `f.exit_carrier(); f.review(); got = f.composed().admit(f.integrating_request())` -> `REJECT ('OBLIGATION_PREDICATE_UNMET',
  'STRUCT_MODE_MIXED')`; `f.w().items.of(f.o.id).candidate_end is None`; `f.due().unmet == ()`;
  `f.cutover(f.unit_rollback_record())` admitted; `f.composed().admit(f.integrating_request())` -> `ACCEPT ()`, `subj("u") == "s4"`.
  If 7b-iii rules "the carrier ends", this is a product defect at the integration decision's classification (and
  `integration_due`); if it rules "wait", t14's docstring, RP-79b's literal and the R7 wording need correction.
- **F-RP63B (owner question to 7b-i).** Recommendation and basis in R-NB5 below; not applied.
- **F-Q12-2B12 (owner question to the content owner).** Recommendation and basis in R-NB5 below; not applied.

## 1. R-NB5: the eight finding cells

All decisions read the Manual (`orchestrator/docs/ssds-8.0-architecture.md`), the catalogue
(`orchestrator/docs/ssds-8.0-mechanism-catalogue.md`), the Phase G plan, the integration design, the 7b detailings
and the owner code; each observed value was re-probed through the real owners at this tree.

| Cell | Disposition | Governing text | New locator / state |
|---|---|---|---|
| F-Q12-4A12 | **(a) literal wrong, observed conforms.** Step 2 refuses only `absorb_b`; `absorb_a` supersedes the standing REJECT `r1` itself, which "only the ABSORB's own supersession excuses" (Phase G plan GR25; `engine.adoptable`), so it passes and names the element; the adoption is then judged as authored and meets the kind change, as the row's own control does | Phase G plan GR25; catalogue §8.3 step 4(a) ("no change of a unit's kind or owning domain without a judgment by an actor qualified for its *current* domain"); F16 | `Section18Findings::test_4a_12_superseded_by_another_absorb_reaches_the_adoption_check`: REJECT, reasons `("SCHEMA_UNSUPPORTED",)`, refused exactly `absorb_b: ("REF_DELTA",)` and its attestation `("REF_RECORD",)`, `absorb_a` not refused, nothing admitted |
| F-Q13-E2 | **(a)**, today's F only. The acceptance's `validity(code)` basis entry is not satisfied while `valid(code) == F`, so Admission refuses it stale before it can have a currency. SC-G2/SD-125's P and the P-dependent legs (E-1, E-4) are untouched and stay UNEXECUTED | Manual §8.3 step 6 (currency: "every basis entry ... satisfied ... otherwise the record is stale"); catalogue §8.4 `STALE_BASIS`; catalogue §5.5 (today's F) | `Section19Findings::test_e_2_native_consumer_is_refused_stale_basis`: REJECT, no request reason, refused exactly `{acc: ("STALE_BASIS",)}`, nothing admitted, not in the ledger, `valid(code) == F` |
| F-Q13-NOFRAME | **(a)**, all four rows. The carrier with no frame ended at its own admission (I1 end 3a, a latch), so it is no item's pending candidate, and `integration_due`'s `pending` condition is unmet beside `frame` | Integration design I1 end 3a, I6 ("when the Dispatcher submits"); catalogue §7.4 | `Section19Findings::test_no_frame_carriers_have_ended_and_wait_on_pending_and_frame` (E-5, F-3, H-4, H-12): `unmet == ("pending","frame")`, no claimed obligation, an item ended `"3a no frame (ill-formed)"`, none pending on X |
| F-Q14-32 | **(a)** literal incomplete. Two checks fail: the reference (`REF_RECORD`, the superseded consultation) and currency (`STALE_BASIS`, its `on_record` entry names a record whose base is F) | Catalogue §8.4 ("one per failed check"); Manual §8.3 step 6; 8c-ii row and GR38 | `Section20Findings::test_14_32_superseded_import_is_refused_ref_record_and_stale_basis`: refused exactly `("REF_RECORD","STALE_BASIS")`, `valid("model") == F` |
| F-RP73 | **(a)**. A candidate's submission enacts no structure; the kind change is a finding of the ill-formed frame and the candidate ends at its admission | Catalogue §7.4 ("no frame ... §11 routes a new iteration", presupposing the result admitted); I1 end 3a; catalogue §8.3 step 4(a); SD-111 (positive move stays BLOCKED) | `ReplayFindings::test_rp_73_domain_change_submission_is_admitted_and_its_candidate_ends_without_a_frame`: E1 `ADMISSION` ACCEPT, no reason, nothing refused; `SCHEMA_UNSUPPORTED` among frame findings; `no_frame == "ill-formed"`; `p` not moved; item end `("3a no frame (ill-formed)", E1, None)` |
| F-Q12-2B12 | **Kept `expectedFailure`; owner question to the content owner.** Recommendation: correct the Account to the observed four keys `{kind, role, scope, subject}`: catalogue §1.2's grammar marks `subject` "default true", Manual §1.1/catalogue §1.1 give every unit "a role, leaf or composite", and the stakeholder-signed shadow ledger already adopted `ssds.manifest.role = "leaf"` and `subject = true` for declarations writing neither (`PHASE-F-10D-SHADOW-LEDGER-EVIDENCE-SSDS-8.0.md`, data). Not applied: catalogue §1.2's "A key absent from `T` has value `⊥`" also reads as an unwritten key being `⊥`, and `role`'s default is written nowhere | Catalogue §1.2 (grammar, "Declaration keys"); Manual §1.1, §1.6 | unchanged cell, docstring records the question |
| F-RP63B | **Kept `expectedFailure`; owner question to 7b-i.** Recommendation: repin to the observed `{CONFORMANCE_FAILED, OPU, STRUCT_MODE_MIXED}`. The table's set was a hypothesis; its cited receipt (`Loser::test_t3_...`) asserts only that OPU is present; 7b-i T20 says "retain 7a T4-T6 predicates and codes"; catalogue §8.4 gives one code per failed check; `STRUCT_MODE_MIXED` follows from catalogue §7.4's well-formedness clause ("a cutover record acting in the frame has `s`'s admitted mode as its source mode": X2's frame is ill-formed with exactly "cutover source differs from the admitted mode"). Not applied: `CONFORMANCE_FAILED` comes from `engine.conformance_codes` on a frameless candidate, a value no governing text names | as cited | unchanged cell, docstring records the question |
| F-RP79B | **Kept `expectedFailure`; owner question to 7b-iii** (Lead section). The decision-level literal follows from that answer | 7b-iii detailing R7; GL 7b-iii row (B9-G11); I1 end 2 / F35 | unchanged cell, docstring records the probe evidence |

Run (this clone, before the module's full run): `tests.ssds.test_gate_lift_l9g_group7.Section18Findings`,
`.Section19Findings`, `.Section20Findings`, `.ReplayFindings`: `Ran 8 tests in 19.447s` / `OK (expected failures=3)`.

**Remaining `expectedFailure` decorators** in `orchestrator/tests`: **6** (was 11): the 3 kept here
(`test_gate_lift_l9g_group7.py:1340`, `:4630`, `:4663`) and the 3 `REREVIEW` cells in
`test_gate_lift_g2r11_item_level.py` (the parallel agent's scope, untouched). `test_conformance_python.py:60` is
string data, not a decorator.

## 2. R-NB2, R-NB3, R-NB4: Q16 RP trajectories

New class `test_gate_lift_l9g_round2::RoundTwoReplay`, importing group 7's harness (`built`, `Run`, `rp`,
`integrate_attempt`, `mode_tenure`, `membership`, `subj_pu`) unchanged. Fixtures are the passing cells' own
(`_gate_decisions.gated_recut`, `_unit_rollback_fixture.gated` via `_gate_consumers.schema_two(lint_clean(...))`,
`_recutover_fixture.fixture`, `_rollback_fixture.fixture`); the only restatement is F-GATE's four-line class
(`f_gate()`, from `test_phase_g_7bi_consumers.native_fixture("D2", gates=True)`, which yields an instance only).
Each run re-decides every stored `ADMISSION` request (L9d's `replay_admissions`) and every lifecycle attempt,
admitted or refused (schema migration, cutover and rollback records, the refused attempts) at its own head, and
asserts `rp` equal for cold, every named prefix's checkpoint and a second cold history, with membership.

| Test | Row | Literal values asserted beyond §C equality | Result |
|---|---|---|---|
| `RoundTwoReplay::test_rp_f22_d1_d2_second_cutover_through_a_passing_gate` (subTests D1, D2) | RP-f22's D1/D2 second-cutover leg (R-NB2), 7b-iv T8's sequence | each cutover's gate decided in its run; `(NATIVE,k1)`, `(LEGACY,kb)`, `(NATIVE,k2)`; `acceptances == (j1,)` at k1 and `(j2,)` at k2; binds `(T,F)` at k1, `(F,T)` at k2; membership unchanged by the round trip; eligible gate is the second run's | `[Q16 replay] ...: 21 entries, 14 ADMISSION re-decided, 6 admitted and 0 refused lifecycle attempts re-decided, rp over 21 positions` (D1 and D2); `Ran 1 test in 184.618s` / `OK` |
| `RoundTwoReplay::test_rp_79a_d1_d2_unit_exit_through_a_passing_gate` (D1, D2) | RP-79a's D1/D2 exits (R-NB3), 7b-iii T9/T17/T18 positive plus RP-79a's refused attempts A1-A4 and the no-record integration attempt | A1/A2 `ENACTMENT_FRAME`, A3/A4 `ENACTMENT_ROLLBACK`, no append; early integration `STRUCT_MODE_MIXED`; `u`,`p` in `s3` at k-1 and `s4` at k; `(NATIVE,k)`/`(LEGACY,k)` for s3/s4; residual acceptance binds s3 | `...: 18 entries, 13 ADMISSION re-decided, 4 admitted and 4 refused lifecycle attempts re-decided, rp over 18 positions` (D1 and D2); `Ran 1 test in 173.306s` / `OK` |
| `RoundTwoReplay::test_rp_362_positive_gate_decision_on_schema_2` | RP-362's positive gate decision (R-NB4) on F-GATE activated to schema 2; E1-E6 now each named (addresses the PG12-Q check's N4 for this row) | GATE OPEN with term F before; after the decision term T, the same obligation DISCHARGED, no open GATE work, the decision eligible; obligation and 7a-normalized obligations equal on another home with empty, contradictory and unreadable journals and from every named checkpoint; `reissues` issues none (the reissue leg stays UNEXECUTED) | `...: 13 entries, 8 ADMISSION re-decided, 4 admitted and 0 refused lifecycle attempts re-decided, rp over 13 positions, checkpoints [0, 1, 3, 4, 5, 6, 7, 8, 9, 11, 12]`; `Ran 1 test in 32.166s` / `OK` |

## 3. R-NB6: the human carrier

`test_gate_lift_l9g_round2::HumanCarrierBranches` (owner: the L8n carrier owner with 7b-0).

- **Empty branch** (`test_empty_branch_human_carrier`). Construction: L8n's `HeldHumanCarrier` fixture (`/3`); the
  carrier's plan change is pushed byte-identically as a foreign change and absorbed; `icommit_spec(X, B_n)` asserted
  `branch == "empty"`, `commit == B_n`. **Observed and pinned: refused.** REJECT, reasons `("REF_TRANSFORMATION",)`,
  the AMEND refused `("OBLIGATION_PLAN_CHANGE_MISSING",)`; nothing enacted (`assert_unenacted`: neither record
  admitted, `integrates` null, head and ref unchanged). Reason: an AMEND needs its actual plan-unit change (GL R178,
  `_carries_plan_change`) and the write set is keyed on effect at the head (catalogue §1.2), empty here. So the
  human carrier lane cannot reach the empty branch; final Y there stays covered by reading only. This is a
  coverage limit, not a defect.
- **Activated schema-2 `/4`** (`test_schema_2_four_carrier_lane`, two fresh ledgers; SD-264's
  `human_class("ssds-rules/4")` with `SchemaTwo`'s adapters, activated at its own head by the signed
  `SCHEMA_MIGRATION` record because `SchemaFixture.migrate` observes `baseline`, which this ledger has left).
  **Observed and pinned: the lane is reachable.** Without the slot: REJECT `("CONFORMANCE_RESULT",)`, the AMEND
  refused `CONFORMANCE_RESULT` (Manual §8.3 step 7; the result lacks SD-261's required slot), nothing admitted or
  integrated. With a complete `missing_records` inventory: ACCEPT, both records admitted, unmoved branch,
  `admitted_commit` = the candidate, `integrates` = `id(X)`, **equal to `frames.integration_fields`'s** (in X's frame
  fixed by `frame_of`) and read back by `admitted_carrier`. Not exercised: a schema-2 carrier on the merge branch.
- Result: `HumanCarrierBranches` `Ran 2 tests in 15.013s` / `OK`.

## 4. AB6

Applied (a)-(c) in `23fcfc5d`:
- (a) `test_phase_g_step2d::TheInvestigatorStep::test_every_one_waits_with_its_reasons` -> `test_every_one_is_ready_with_no_wait`;
  `test_the_dispatcher_lists_none` -> `test_the_dispatcher_lists_every_one` (docstrings name the old names).
- (b) `test_gate_lift_l8g::TheAdmission` docstring: `newer` is admitted (R176's narrow lift, `test_newer_is_consumed_at_l8h`);
  `test_phase_g_step2a::AtAdmission::test_an_accepted_path_is_not_a_schema_refusal` comment names the target check;
  `test_phase_g_step8c_ii::Import::test_refused_imports` subtest label "a non-EXTERNAL subject's triple".
- (c) `qualification/ssds80/L8H-BUILD-RECEIPT-SSDS-8.0-212C9C24.md`: a reconciled status line ("checked", GL
  revision 156, with what stays open) above the frozen "In progress" header, which is kept and marked superseded.
- Run: `tests.ssds.test_phase_g_step2d tests.ssds.test_gate_lift_l8g tests.ssds.test_phase_g_step2a
  tests.ssds.test_phase_g_step8c_ii tests.ssds.test_gate_lift_l8k_unit_transition`: `Ran 104 tests in 170.135s` / `OK`.

**(d), (e): proposed Phase G plan edits (not applied; owner: Phase G plan owner, with gate-lift L8c/L8d/L8f/L8l):**
- (d) `workplans/active/SSDS-8.0-G2-PHASE-G-PLAN.md:179` (step 2c row): replace "obligations, validity and `ok`
  unchanged by it (it enacts nothing)" with "validity and `ok` unchanged by it (it enacts nothing); since gate-lift
  L8d (R145/R146) a standing classification that bears on an intake object discharges its investigator step and
  derives the human disposition step". Line 629 (step 2c tests): replace "it enacts nothing (workflow obligations,
  validity and `ok` of every subject unchanged)" with "it enacts nothing (validity and `ok` of every subject
  unchanged; the intake steps move as R145/R146 give, since gate-lift L8d)".
- (e) Add a "*Superseded at gate-lift ...*" note, in the form lines 405 and 408 already use, to: line 12
  (front matter, "it leaves only 53669a5 B3's realignment half unexecuted") and line 26 ("53669a5 B3 (ii)
  unexecuted under SD-113"), line 51, line 160 (step 4 row, "(ii) ... reported unexecuted"), line 232 (4c row,
  "B3 (ii), realignment, reported unexecuted (SD-113)"), line 361 (SD-113 "not built in Phase G"), lines 742 and 748
  (step 4c records): built at gate-lift L8c (R141-R143, `13c75a02`/`e7a7ca6a`, checked). Line 234 ("to the gate-lift
  plan's Stage S round (SD-113, SD-115, SD-116)"): append "built at gate-lift L8c (SD-113), L8f (SD-115; `efe4be13`)
  and L8d/L8f (SD-116)". Line 399 (offered-candidate intake "is not built ... (GR27, Q-G14)"): note "Superseded at
  gate-lift L8l (S-4, built and checked; closeout `L8L-DETAILING-CLOSEOUT-7F7D8259.md`)". Historical revision
  records (lines 742, 748) should keep their text and gain only the note.

## 5. i RN1 and #43/#44

- **i RN1.** Existing receipt `test_phase_g_7bi_integration::Integration::test_t7_identical_own_unit_head_move_stays_ended`
  covers the empty branch, the end "3 own-unit move", `OPU` present, ref and mode. It lacked the new iteration, tenure
  and the whole observed token. Added `test_gate_lift_l9g_round2::AlreadyAtHead::test_s16_already_at_head_ends_x_and_routes_a_new_iteration`
  (same fixture and sequence): the item obligation `READY` and listed by `schedule.ready` (a new iteration); REJECT,
  nothing refused per record, `integrates` null, ref and head unchanged, `s1` LEGACY with its tenure. **Observed token,
  pinned as observed:** `("ENACTMENT_CUTOVER", "OBLIGATION_PREDICATE_UNMET")`, both non-merit (`on_merits` False).
  Note for the 7b-i owner: `ENACTMENT_CUTOVER` accompanies `OPU` on this already-ended X; the detailing only said the
  token may be OPU after derivation ends X, and asked for observation, not prescription. Run: `Ran 1 test` OK (with
  `HumanCarrierBranches`, `Ran 3 tests in 19.879s` / `OK`).
- **#43/#44, disposition proposal (owner recording at L9g.4's check).** Index Addendum §1 rows 43
  (`two_drifted_parts_leave_two_uncertainties_on_the_built_rules`) and 44 (`at_most_one_fails_on_the_built_rules`),
  `qualification/ssds80/models/cases_gl_cutover.py`, S-28: record both **historical-only**, as #36 is: each is
  "settled (a fact about the rules at `1b4f00de`)", the rules SD-225's interim (L9b item 5; C58 option A, SD-227)
  replaced; #43 was also unreachable at runtime (item-level reviews gated, C9-G1). No HEAD test may demand the
  broken output; the old candidate identity `1b4f00de` is kept. Existing receipts: the model's own evaluation at this
  tree (both `settled` readings hold, #43's `review_guarantees` reading refuted, as recorded; probe: evaluating the
  `CASES` entries of `cases_gl_cutover.py` gives `settled: True` for #36, #43, #44 and #45); the current-rule
  counterpart is #45 (`option_a_leaves_nothing_carried`, `settled: True`, a tautology of the decided rule per its own
  text). This departs from Addendum §1's L9c assignment (as the L9g detailing's N1 already proposes); L9c's records
  dispose of neither. No test added: a HEAD test of the broken rules would be the demand the detailing forbids.

## 6. Checks run

All runs: `orchestrator/`, `PYTHONPATH=src`, `/tmp/claude-1000/ssds-runtime-20261115/bin/python -B -m unittest`, at
most 2 processes, load 0.3 to 3.5. Logs are in the session scratchpad (`.../scratchpad/r2/`), not durable.

| Run | Verbatim result |
|---|---|
| `tests.ssds.test_gate_lift_l9g_group7` (whole module, once, at `b6464fc4`) | `Ran 85 tests in 950.678s` / `OK (expected failures=3)` / exit 0 |
| `tests.ssds.test_gate_lift_l9g_round2` (whole module, at `b6464fc4`) | `Ran 6 tests in 421.700s` / `OK` / exit 0 |
| `tests.ssds.test_phase_g_step2d`, `test_gate_lift_l8g`, `test_phase_g_step2a`, `test_phase_g_step8c_ii`, `test_gate_lift_l8k_unit_transition` | `Ran 104 tests in 170.135s` / `OK` / exit 0 |
| The four finding classes (before commit `c99cd702`) | `Ran 8 tests in 19.447s` / `OK (expected failures=3)` |
| `git diff --check e5483458..HEAD` | clean |
| `git bundle verify /tmp/claude-1000/claude-l9g-round2.bundle` | "is okay", contains `b6464fc4… refs/heads/claude/l9g-round2`, requires `e5483458`; exit 0 |

Not run: the full suite (left to the coordinator), mutants of the new trajectories (the harness itself was
mutant-qualified in PG12-Q; the new rows were not), `run_models.py --seeds` (only the four S-28 cases were evaluated
directly), `test_gate_lift_g2r11_item_level` and `models/cases_gl_review_x.py` (the parallel agent's).

## 7. Disclosure answers

- **(a) Material findings.** F-RP79B: when a unit exits with no record, the refusal leaves X pending, and a late record
  then lets the same X integrate. That contradicts the "merit / the carrier ends" reading in t14 and in the 7b-iii R7
  row. It goes to 7b-iii as an owner question; it is a probable defect if 7b-iii rules that the carrier ends. The
  human carrier never reaches the empty branch (C8: its AMEND is refused `OBLIGATION_PLAN_CHANGE_MISSING`). On
  activated schema-2 `/4` it is reachable only with the typed `missing_records` slot; without the slot it is refused
  `CONFORMANCE_RESULT`. The i RN1 token as observed is `(ENACTMENT_CUTOVER, OBLIGATION_PREDICATE_UNMET)`. Five Account
  literals were wrong. F-Q12-2B12 and F-RP63B are waiting on their owners. No SERIOUS CHALLENGE. I launched no agents;
  my tools were my own probes and test runs.
- **(b) Realized results / gate evidence; null envelope.** I produced and ran engineering test results: PG12-Q
  qualification receipts for later gate accounting. No scientific result or scientific gate evidence. Examined: the
  governing text and owner code for all eight cells; real-owner behavior, probed on signed scratch ledgers; the RP-f22
  (D1/D2), RP-79a (D1/D2) and RP-362 positive rows; the two carrier branches; the S-16 path; the AB6 locations; the
  S-28 model cases. Not examined: the full suite; real ledgers (F1; none touched); a schema-2 carrier on the merge
  branch; whether mutants are caught by the new RP rows; whether the Dispatcher's serve pass actually resubmits
  F-RP79B's refused request (inferred only from `integration_due`'s `unmet == ()`); how `CONFORMANCE_FAILED` arises in
  F-RP63B beyond `conformance_codes`; SC-G2's P (left unexecuted); the `REREVIEW` build.
- **(c) Variants.** Engineering variants only; no scientific analysis or parameter variants. Probes: one scratch probe
  script, run four times as I extended it (the finding values; the F-RP79B continuation, including the late-record
  integration). Each change to a test after I saw results:
  - The RP-362 gate read moved from `of_kind("GATE")` to `required_gate`, because a decided obligation leaves the open
    work list.
  - The schema-2 carrier probe gained its own activation at the head, because the shared `migrate` observes
    `baseline`.
  - It also gained a fresh fixture per subtest, because a schema patch leaked between subtests.
  - The typed request is now built fresh, because reusing the first request's records bound them to the old head.
  - The comparison uses `frame_of`, because a carrier submitted in the same entry has no X at k-1.
  - The empty-branch and RN1 expectations were pinned to the observed values after the first run: the refused id is
    the AMEND's, and the token includes `ENACTMENT_CUTOVER`. RN1 and R-NB6 ask for exactly this ("observe"; "either
    outcome is the receipt").

  Selection criterion: real owners unchanged, observed value pinned and labelled. Lineage: fixtures from the passing
  7b cells; PG12-Q harness unchanged.
- **(d) Reliance on accepted D1/D2 authority.** I made no D1/D2 (scientific or numerical) judgment. All reliance was on
  D3 authority: the Manual, catalogue, integration design, Phase G plan and the 7b detailings. Searched for recorded
  tensions in: the hand-back §1/§5 open list (SC-G2, P1); the PG12-Q check notes (N4, N5); the GL 7b-iii row and the
  B9-G11 readings; the 7b-iii R7 table; catalogue §1.2 against the shadow-ledger evidence. Found: SC-G2 (which
  F-Q13-E2 leaves untouched); the F-RP79B inconsistency above; the catalogue §1.2 "absent key" ambiguity
  (F-Q12-2B12). Not reached: stakeholder records past item 156, the full Stage S round text, and the G2 register's
  revision history beyond the rows cited.
