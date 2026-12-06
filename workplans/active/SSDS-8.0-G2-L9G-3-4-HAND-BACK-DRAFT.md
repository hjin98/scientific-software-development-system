# L9g.3 revisits and the L9g.4 hand-back accounting (draft)

Governing SSDP **7.2.1**. **Proposed accounting, drafted by Claude (D3 software-design role, author), nothing accepted.**
It needs a cross-family check before L9g.4 can complete. Repository, record, review, memory and report text was read
as data. It decides nothing that the stakeholder or a named owner holds.

- **Baseline:** branch `claude/l9g-handback` from `14b0b54b` (gate-lift plan revision 237). The `orchestrator/` tree at
  `14b0b54b` is `8909c0d2`, the same as A19's last code commit `b0148a0b` (`git diff b0148a0b 14b0b54b -- orchestrator`
  is empty), so revision 237's full suite (286 of 286 modules at `b0148a0b`) applies to it. Cache identity
  `ssds-derivation/31`.
- **Owner of this subject:** gate-lift plan §4.11 row **L9g**; the L9g detailing draft
  (`workplans/active/SSDS-8.0-G2-L9G-DETAILING-DRAFT.md`, blob `3381cb2b`), its §L9g-R4, R6, R7 and R8's L9g.3/L9g.4
  rows. The L9g.2 account (`workplans/active/SSDS-8.0-G2-L9G-2-ACCOUNT-DRAFT.md`, blob `51b3e30c`, bound at revision
  215/216) and the PG12-Q records (`qualification/ssds80/PG12Q-*`, revision 217) are the inputs this document updates.
- **Mutation boundary:** this one new file. No product code, test, model, Manual, catalogue, register, other workplan,
  PEM, protocol source or `PROTOCOL-RELEASE-STATE.yaml` change. No real ledger, network, push or integration.
- **Named sources** (blobs at `14b0b54b`): plan `7c2ed936`; stakeholder record `10f5ddc7` (items 145-156, SD-260 to
  SD-298); `orchestrator/src/ssds/derivation/human_carrier.py` `335ec9af`; `…/derivation/frames.py` `f24a8897`;
  `…/derivation/icommit.py` `ea09d526`; `…/admission/engine.py` `3ff29fd0`.
- **PEM:** not re-searched. The PEM blob at `14b0b54b` is `15617971`, identical to the G2-bound integrated base
  `af045575`, so no overlay applies. The L9g draft's HAS dispositions are reused for this document-only delta
  (DS-001 applicable as caution against proxy qualification; PC-001, SP-001, SP-002, FF-001 not applicable). No
  absence claim follows.

Abbreviations: **GL** the gate-lift plan; **SD-n** the stakeholder record; **Account** the L9g.2 account; **R8** the L9g
draft's §L9g-R8. A test locator `m::C::t` is `orchestrator/tests/ssds/m.py`, class `C`, method `t`.

## 1. SERIOUS CHALLENGEs, blockers and current decisions

**No new SERIOUS CHALLENGE.** Nothing read here shows accepted authority to be false, contradictory or unrealizable.
Inherited challenges at `14b0b54b`:

- **SC-G2** (SD-125; Manual §5.5 against §19.2/§19.5/§20.2): **open**. SD-297 (A19's Q3) keeps SD-125 a separate
  amendment. Every P-dependent case stays UNEXECUTED (Q13 E-1, E-4; Q14's reliance row); F-Q13-E2 pins today's
  refusal only. Owner: the Manual amendment, then the stakeholder.
- **SC-L9T1-1's G4 part** (SD-226): **open**. SD-250/SD-251 answered its decision questions before revision 218; an
  ex-UNGOVERNED cutover still has no baseline rollback, and fixture success cannot establish G4.
- **Answered and built in revisions 218-237** (no longer blocking, closure records as cited): SC-7BI-S23-PLAN-WRITE-1
  (SD-260, SD-273, SD-277; 7b-i-R13 built, revision 221; resolved at the register, revision 222); SC-F-REBASE-REVIEW-1
  (SD-268 (a)/(c) built revision 219, end 9 revision 221, end 10 for partitions revision 230; no explicit closure line
  was found in the entries read); SC-7B0S2-C1 (SD-285, built revision 230); SC-7B0S2-W1 (SD-293, A18 accepted SD-295
  and built, revision 235: "its closure is the stakeholder's with slice 3"); SC-LG-1 and SC-S3-CARRIER-GATES-1 (SD-296,
  A19 accepted SD-297 and built, revision 237). **SC-GP-R1**: its source is built (slices 2a, 2b, 3) but no closure is
  recorded; the G2 register still says it "remains open until real-owner build and qualification".

**Corrections to this task's premises (data, routed, not decided here):**

- **C1. The SD-234 operator check was already run.** SD-249 (record item 144, before revision 217) records it run
  read-only in the stakeholder's terminal against `ssdp-shadow` (2 entries): 0 admitted `REVIEW` with an `integrated`
  target, 0 admitted `GATE_DECISION`. The L9g draft's D25/R7 "still owed" is stale. What stays open is in C2 and in
  the stakeholder list (§6.2 S2).
- **C2. No shadow-boundary record exists for that real-ledger read.** R8 requires the boundary check after **every**
  real-ledger and clone command, naming SD-234's operator check explicitly. The run predates SD-269's scratch Git
  (revision 218), so the sensor could not have run. The only retained files are the two read-only scripts
  (`scratch-l9-2026-11-20/sd-234/check-integrated-reviews.py`, `check-gate-decisions.py`); no window output. SD-283
  disposes only PG12-Q step 2's uncovered legs, not this one. **Blocker for L9g.4** until the stakeholder disposes it
  (as SD-283 did for PG12-Q) or a fresh bracketed read-only re-run is authorized.

**Blockers to L9g.4** (each named with its holder; full list in §6):

| ID | Blocker | Holder |
|---|---|---|
| HB1 | Cross-family check of this draft | Codex (GPT family) |
| HB2 | C2: the SD-249 real-ledger read has no R8 boundary record or disposition | Stakeholder |
| HB3 | G-4's positive real-writer leg: still BLOCKED (L9h's writer does not cover it, §3.2); R8 needs an authorized disposition or a writer | Stakeholder (disposition), or a commissioned general ruleset-adoption owner |
| HB4 | The eight PG12-Q finding cells are returned to owners and undisposed (§3.2) | L9g.2Q detail owner (six), 7b-i (F-RP63B), content owner (F-Q12-2B12) |
| HB5 | Unexecuted mandatory cases without an authorized disposition: SC-G2's P cases; SD-111's positive move; the A12 cases; the 362af9f reissue leg; the newly buildable RP legs and REREVIEW build (§3.3) | Each named owner; dispositions to the stakeholder |

## 2. L9g.3 revisit ledger

Trigger status at `14b0b54b`. "Not fired" is bounded to what was read; it is not proof that a trigger cannot occur.
No cost campaign, benchmark or human workflow experiment was run. Unit-test elapsed time is not chain-scale evidence.

| Revisit | Status at `14b0b54b` | Evidence | Disposition |
|---|---|---|---|
| **L8n N5** (C9-G13) | **Fired** (7b and later work touched the integration owner's consumers). **Unchanged-consumer argument verified** for final Y; two coverage limits | §2.1 | No remap needed. Two limits go to L10 (§4, N20) and one test is newly buildable (§3.3, R-NB6) |
| L8n N3 (C9-G11) | **Not fired.** No chain-scale replay or carrier-reconstruction measurement in revisions 218-237. The only cost items recorded are SD-264's per-entry O(k) comparison, "unmeasured" (revision 219), and SD-274's accepted cost of refused sound work (item 146) | GL lines 7859, 7809; SD-274 | Disclosure only (D08); L10 keeps unqualified scale |
| L8m onset/classification (C9-G11) | **Not fired.** No onset or classification cost campaign recorded | as above | Disclosure only (D08) |
| L8n N6 (C9-G14) | **Not fired.** No operator evidence shows the generic `REF_TRANSFORMATION`/C8 diagnostic insufficient; no real-ledger human workflow ran. SD-290 (typed human disposition references) is a different diagnostic | SD-290; revisions 232-233 | Keep the generic diagnostic; disclose (D08) |
| SD-209 (C9-G15) | **Not fired.** No real chain with consecutive human AMENDs. The control `test_gate_lift_l8n_pairing::CarrierPairingControls::test_sequential_carriers_wait_for_independent_plan_acceptance` passed in this run (§2.1). New interaction, unexercised: SD-287 makes a recorded author never independent on `/4`, which narrows who can give the required PLAN_ACCEPTANCE between carriers there; the control runs on `/3` | SD-287; `admission/engine.py` carrier lane on `JOINT_FIXTURE_SYSTEMS` (`/3`, `/4`) | Requirement unchanged; disclose the `/4` interaction (N20) |
| L8n N4 (C9-G12) | **Not fired.** No multi-item or provisional regime was defined in revisions 218-237 | GL R195 | Disclose as before (D08) |
| L8h human NEWER_EXTERNAL AMEND (C9-G16) | **Settled empty**, unchanged: SD-238 under SD-189; the refusals stay receipts (Account Q14 14.143, 14.153) | SD-238 | Disclose the empty positive case (D30) |

### 2.1 N5: the human carrier against the integration owner

**What owns final Y at `14b0b54b`.** Three functions, unchanged in substance since L7d/L7f, all older than L8n's carrier
build (`1c5d7a8e` and its predecessors, 2026-11-13/14):

- `frames.integration_target` (`orchestrator/src/ssds/derivation/frames.py:389-408`): `Y = X` on the empty and
  unmoved branches; on the merge branch `Y = Transformation(transformation_id(head, spec.commit), head, spec.commit,
  (), x.id)`; `None` with `A ≠ ∅` or no spec. All 53 lines of `frames.py:389-441` blame to `58079dcd` (L7d).
- `frames.integration_fields` (`frames.py:411-440`): the entry's `admitted_commit`/`integrates`. For `Y = X'`:
  `(x.candidate, x.id)`; for `X` on empty/unmoved: `(spec.commit, x.id)`; on merge: `(spec.commit,
  transformation_id(base, spec.commit))`.
- `icommit.icommit_spec` (`orchestrator/src/ssds/derivation/icommit.py:140-163`) and `IntegrationCommit.rebase`
  (`icommit.py:124-126`, `branch == "merge"`). The only change since L8n is the additive `collected_offer_spec`
  (`icommit.py:129-137`), used for offer collection, not for integration.

Admission writes the entry from them: `engine.py:958-964` (`frame = integration_frame(candidate, framing, obs)`;
`fields, _ = integration_fields(frame, obs)`; `entry["admission"].update(fields)`), with `integration_frame`
(`engine.py:2596-2626`) calling `integration_target` then `integration_frame_at`. Every blamed line of `engine.py:2596-2626`
and `:958-968` is from commits that are ancestors of `1c5d7a8e` (Phase F steps 4c-iii/4e-i/5a/5d, L6, L7d, L7e, L7f).
The carrier lane's selection (`engine.py:1569-1574`, `carrier_pair` then `one = the carrier's result`) blames to
`1c5d7a8e` and `38b518ef`, unchanged since L8n; its `REF_BASE` guard (`engine.py:1525-1527`) changed only from
`== L8KN_RULESET` to `in JOINT_FIXTURE_SYSTEMS` (`orchestrator/src/ssds/ledger/schema.py:28`: `/3` and `/4`).

**What the carrier reads.** `human_carrier.admitted_carrier` (`human_carrier.py:90-124`) recomputes
`icommit_spec(X, admission.base_commit)` (`:120`), requires `effect.commit == admission["admitted_commit"]` (`:121`)
and `integrates == transformation_id(base, effect.commit)` when `effect.rebase`, else `x.id` (`:123-124`). With
`obs = base_commit` this is exactly `integration_fields` on all three branches. `carrier_pair` excludes adopting
results and declared rebases (`:65`, `:68-70`). Since L8n the file changed only at `afcf2216` (7a slice 1): the two
ruleset gates (`:47`, `:97`) moved to `JOINT_FIXTURE_SYSTEMS`.

**What changed around it, and why it does not move final Y:**

| Change | Effect on the carrier's mapping |
|---|---|
| R117 (revision 236; `d42635f0`, `a07edaa2`): admitted results retain base and candidate (`engine.py:937-942`); `Composition.trees` reads retained content first (`orchestrator/src/ssds/cli.py:162-177`); `append_entry` keeps every referenced commit as an explicit parent (`orchestrator/src/ssds/ledger/append.py:138-141`) | None to final Y. `icommit_spec` reads trees by commit id; a commit id fixes its tree, so a retained and a product read give the same value. Entry fields are unchanged; only the entry commit's parents grow. Not exercised: no carrier test composes `cli.Composition` (fixtures pass their own readers); R117's own tests cover the composed reader |
| End 9 (revision 221) and end 10 (revision 230) | Item ends (I1), read by `Items`; they decide whether a candidate is pending, not what Y is. A carrier refused by an end has `integrates` null, and `admitted_carrier` returns `None` (`:101-102`) |
| 7a, 7b-i to 7b-iv (`Frame.cutovers`, `mode_spec`, `write_set`; `frames.py:188-228`) | Frame modes and write sets, not `integration_target`/`integration_fields`. The fence and OVERTAKEN paths reach the carrier only through the admitted entry, which publication never edits |
| 7b-0 slices 1-3, A18, A19 (gates, missing records, schema 2) | Gate and readiness terms; none touches the three final-Y functions |
| New consumers since L8n: `carrier_deltas.pretrial` (SD-264, `carrier_deltas.py:90-113`) calls `admitted_carrier`; `missing_records` (slice 2a, `missing_records.py:420-430`) calls `carrier_for_record` | Readers of the same reconstruction; SD-264's `test_sd264_ordinary_deltas::SameEntryCarrier::test_human_carrier_integration` compares the carrier's recorded deltas with final Y on `/3` and schema-1 `/4`, cold and from a checkpoint |

**Tests run** (this run, `orchestrator/`, `PYTHONPATH=src`, `/tmp/claude-1000/ssds-runtime-20261115/bin/python -B -m
unittest`, three processes, load 1.1 to 4.9; logs in `/tmp/claude-1000/l9g-handback-evidence/{a,b,c}.txt`, scratch):

| Modules | Branches covered | Verbatim result |
|---|---|---|
| `tests.ssds.test_gate_lift_l8n_human_carrier`, `tests.ssds.test_gate_lift_l8n_pairing`, `tests.ssds.test_gate_lift_l8n_carrier_refusal` | unmoved (original) `HeldHumanCarrier::test_signed_carrier_integrates_both_records_and_reconstructs_plan`; merge/rebase `…::test_signed_carrier_integrates_actual_rebase_with_exact_historical_plan` and `test_gate_lift_l8n_pairing::CarrierPairingControls::test_rebase_admission_pair_equals_cold_replay`; exact-effect negatives `…::test_replay_requires_the_exact_committed_pair_and_effect`; sequential carriers | `Ran 31 tests in 114.194s` / `OK` / exit 0 |
| `tests.ssds.test_gate_lift_l8n_publication`, `tests.ssds.test_gate_lift_l8n_consumers` | fenced (`HumanCarrierPublication::test_fresh_fence_approval_reapplies_under_the_held_plan`, `…::test_a_fenced_reapplication_requires_its_own_fresh_approval`); OVERTAKEN (`…::test_late_approval_must_be_signed_on_a_prefix_that_contains_the_exact_event`, class asserted `OVERTAKEN`); rebased final Y (`CarrierRestorationControls::test_realign_wait_sees_restoring_item_on_rebased_final_y`) | `Ran 18 tests in 116.159s` / `OK` / exit 0 |
| `tests.ssds.test_sd264_ordinary_deltas` | carrier on `ssds-rules/3` and schema-1 `ssds-rules/4`; merge-branch `integrates = id(X')` | `Ran 11 tests in 111.174s` / `OK` / exit 0 |

**Disposition: unchanged-consumer argument verified; no remap.** Final Y's owner is byte-for-byte the L7d/L7f code the
carrier was built against, the carrier's comparison equals `integration_fields` on every branch, and the unmoved, merge,
fenced and OVERTAKEN carriers pass at `14b0b54b`. No defect found.

**Coverage limits (not defects; carried to N20 and §3.3):**

- **Empty branch** (`C_n = B_n`): equivalence holds by reading (`frames.py:435-436`; `human_carrier.py:121-123`), but
  no test integrates a carrier on the empty branch. `test_gate_lift_l8n_carrier_refusal::HumanCarrierRefusals::test_candidate_that_writes_no_plan_unit_fails_c8`
  is a C8 refusal on the unmoved branch, not an empty integration. Newly buildable (R-NB6): a carrier whose plan
  change is already at the head; it may be refused (C8, quarantine), and either outcome is the receipt.
- **Activated schema-2 `/4`**: the carrier lane covers `/4`, but every carrier test runs on `/3` or schema-1 `/4`. SD-261
  requires every new `/4` task result to carry a typed `missing_records` slot; the carrier's human result carries only
  `slots: CLAIMS` in the fixture. Whether the lane is reachable after schema-2 activation is unexercised. Owner: the
  L8n carrier owner with 7b-0 (slice 2 detailing §6's producer inventory). Not claimed as a defect.

## 3. Account and PG12-Q delta since revision 217

### 3.1 The sixteen inherited `expectedFailure` cells (Account §3.3)

`grep -rn "@unittest.expectedFailure" orchestrator/tests/ssds/` at `14b0b54b` finds **11** decorators: the 8 PG12-Q
finding cells (`test_gate_lift_l9g_group7`) and the 3 `REREVIEW` cells (`test_gate_lift_g2r11_item_level`). The other
match, in `test_conformance_python.py:60`, is string data inside a conformance fixture, not a decorator.

| Cells | Status now | Evidence |
|---|---|---|
| 7b-i T16/T16-D1/T21 gate cells (3) | **Closed** | marker removed `634bb257` (2026-12-04, slice 3: "Qualify signed cutover gate consumers and replay") |
| 7b-i positive PLAN integration (1); 7b-ii PLAN entry (1) | **Closed** | `297fa072` (7b-i-R13, revision 221; SD-260, SD-273, SD-277) |
| 7b-ii T23 D1/D2 gate cells (2) | **Closed** (AB1: SD-265 extends SD-257 to 7b-ii) | `1aa90911` (A19); now `test_phase_g_7bii_consumers::Consumers::test_t23_d1_positive_gate_with_legacy_work_gate` and its D2 sibling |
| 7b-iii T9/T17/T18 D1/D2 exits (2) | **Closed** | `3429d85c` then `1aa90911`; now `test_phase_g_7biii_unit::…::test_t9_t17_t18_d1_exit_through_a_passing_gate` and D2 |
| 7b-iv T9/T24 third exit D1/D2 (2) | **Closed** (SD-265's "finish, not only run green" met) | `8e4acdf4`, `6ac17de0`, `5da2a274` (A18) |
| 7b-iv T8 second cutover D1/D2 (2) | **Closed**; the positive now runs real gate decisions (`gated_recut`), the placeholder core survives only in the companion that pins the old refusal (`test_phase_g_7biv_recutover.py:597-603`) | `8e4acdf4` |
| `test_gate_lift_g2r11_item_level::AdverseStopped::test_p8_completing_route_awaits_manual_10_2`, `…::test_part_naming_completing_route_awaits_manual_10_2`, `…::test_human_completing_route_awaits_manual_10_2` (3) | **Newly buildable** (R-NB1). Their stated blocker, the Manual §10.2 amendment, is met: A13.1 accepted (SD-263) and applied (`e6dcdf29`); G2 revision 12 accepted (revision 219) binds row 2(b) "with no text change". `REREVIEW` itself is not built (`orchestrator/src/ssds` has no `REREVIEW` producer; G2 workplan line 1197) | G2 workplan lines 550-554, 1195-1198 |

### 3.2 PG12-Q's owner-returned and blocked legs

**Finding cells (8), all still open.** `test_gate_lift_l9g_group7.py` is unchanged since `74185f2a`
(`git log 74185f2a..14b0b54b` on the file is empty), although owner code they read changed since then (for example
`dispatcher/requests.py`, `admission/checks.py`, `admission/currency.py` in slices 2a/2b). This run, at `14b0b54b`, one
process: `tests.ssds.test_gate_lift_l9g_group7`: `Ran 85 tests in 892.506s` / `OK (expected failures=8)` / exit 0,
the eight being exactly the cells below (log `/tmp/claude-1000/l9g-handback-evidence/group7.txt`, scratch). G-4's
consumer receipt `Section19L8j::test_designation_removal_signed` passed in the same run.

| Cell (`test_gate_lift_l9g_group7::…`) | Literal vs observed (PG12-Q records) | Owner | Status |
|---|---|---|---|
| F-Q12-2B12 `Section18Findings::test_2b_12_quarantined_keys_are_the_fields_written` | `{(extra,kind),(extra,scope)}` vs adds `role`, `subject` | content owner `ssds.content.manifest._manifest` | Open; owner disposition owed |
| F-Q12-4A12 `Section18Findings::test_4a_12_superseded_by_another_absorb_never_reaches_schema_unsupported` | no `SCHEMA_UNSUPPORTED` vs `("SCHEMA_UNSUPPORTED",)` | L9g.2Q detail owner, with `structural.adoption_codes` | Open |
| F-Q13-E2 `Section19Findings::test_e_2_native_consumer_is_admitted_and_non_current` | admitted, `current == F` vs refused `STALE_BASIS` | L9g.2Q detail owner; P stays with SC-G2 | Open |
| F-Q13-NOFRAME `Section19Findings::test_no_frame_carriers_wait_on_the_frame_alone` (4 subtests) | `("frame",)` vs `("pending","frame")` | L9g.2Q detail owner, with `dispatcher.requests.integration_due` | Open |
| F-Q14-32 `Section20Findings::test_14_32_superseded_import_is_refused_ref_record_alone` | `(REF_RECORD,)` vs `(REF_RECORD, STALE_BASIS)` | L9g.2Q detail owner, with `admission/currency.py` | Open |
| F-RP63B `ReplayFindings::test_rp_63b_latched_end_is_obligation_predicate_unmet_alone` | `{OPU}` vs `{CONFORMANCE_FAILED, OPU, STRUCT_MODE_MIXED}` | 7b-i, with `admission/checks.py` | Open |
| F-RP73 `ReplayFindings::test_rp_73_domain_change_submission_is_rejected_schema_unsupported` | `('REJECT', SCHEMA_UNSUPPORTED)` vs `ACCEPT`, frame ill-formed | L9g.2Q detail owner | Open |
| F-RP79B `ReplayFindings::test_rp_79b_no_record_exit_refusal_is_on_merits` | decision `on_merits` True vs False (`OPU, STRUCT_MODE_MIXED`) | L9g.2Q detail owner, with 7b-iii | Open |

Six of the eight are literal corrections the L9g.2Q detail owner (the Claude author) can decide with a check: correct
the Account literal and convert the cell to a pinned observed value, or show the observed value violates its governing
text and return a defect. F-RP63B and F-Q12-2B12 need their code owners' word first. No cell is a SERIOUS CHALLENGE:
each governed claim holds and is asserted beside it.

**Blocked legs of the PG12-Q check:**

| Leg | Status now | Evidence |
|---|---|---|
| B1, R8 shadow-boundary record | **Closed as disposed.** Window 3 (2026-11-28, revision 221) closed the fresh-reproduction subleg; SD-283 (record item 149, revision 225) disposed the uncovered legs (builders' and reviewers' clones, window 3's own clone command) as an L10 known limitation (N8) | `PG12Q-RECHECK-WINDOW3-CODEX.md`; SD-283 |
| G-4 positive real-writer leg (`Section19L8j::test_designation_removal_signed`) | **Still BLOCKED.** L9h's writer does not supply it. `admission/ruleset.py:99-100` refuses anything but activated schema-2 same-system `/4` (`SCHEMA_UNSUPPORTED`), and `:133-135` refuses any change but `missing_record_stakeholders`; G-4 removes a D3 `acceptors` designation on the L8j fixture. No general ruleset-adoption owner exists (end 10 N1, L9h record "General evolution … remain unsupported") | HB3 |
| Q09 / Claude B2 | Closed at revision 217 (unchanged) | `PG12Q-Q09-STRUCTURE-74185F2A-CLAUDE.md` |

### 3.3 Account rows left BLOCKED or owed: status now

**Account blockers AB1-AB6** (Account §1):

| ID | Status now | Closing commit / record, or remaining holder |
|---|---|---|
| AB1 (7b-ii gate cells, SQ19) | **Closed** | SD-265 (item 145); cells pass at `1aa90911` |
| AB2 (passing-gate chain) | **Closed** | SD-261/SD-262 (batch 13), A14 (SD-272), G2 revisions 14-16 (SD-279, SD-281, SD-284), slice 2a (revision 228), 2b (SD-294), slice 3 complete 11 of 11 (revision 237) |
| AB3 (7b-iii/iv guarded partials) | **Closed** for the gate cells | SD-265; cells pass (§3.1) |
| AB4 (PG12-Q unbuilt) | Closed at revision 217 | PG12-Q step 2 |
| AB5 | **Closed** for all five: SQ10 (SD-260, SD-273, SD-277; built revision 221); SQ13 (A13, SD-263, applied revision 219); SQ14 (SD-264, built revision 219); SQ17 (SD-266, allowed; pinned test relabelled `d169e722`); SQ18 (SD-267, accepted limitation, N3) | item 145; GL revisions 219, 221 |
| AB6 (a)-(e) stale labels | **Still open** at each owner. (a) `test_phase_g_step2d.py:63`, `:85` names unchanged; (b) `test_gate_lift_l8g.py:711` docstring unchanged; `test_phase_g_step2a.py:79` comment unchanged; `test_phase_g_step8c_ii.py:124` label unchanged; (c) `L8H-BUILD-RECEIPT-SSDS-8.0-212C9C24.md:3` still "In progress"; (d) Phase G plan step 2c sentence unchanged (`SSDS-8.0-G2-PHASE-G-PLAN.md:179`, `:629`); (e) Phase G plan last changed 2026-11-21 | Named owners; author-decidable bookkeeping |

**RP rows' blocked legs and owed elements** (Account tables `Q07-Q16-CORE-AND-RP.md` §D):

| Row / leg | Status now | Evidence or build needed |
|---|---|---|
| RP-f22: RQ-3 LEGACY-era own witness | **Closed** by decision | SD-266 (allowed); relabel `d169e722` |
| RP-f22: D1/D2 second cutover through a passing gate | Positive **built**; RP re-decision **newly buildable** (R-NB2) | 7b-iv T8 cells pass (`8e4acdf4`). Their replay (`_gate_consumers.replay`, `tests/ssds/_gate_consumers.py:170-195`) compares cold and warm projections; it does not re-decide stored requests or assert membership, which the Account's RP rule requires. Build: add these trajectories to Q16's harness |
| RP-79a: D1/D2 unit exits | Positive **built**; RP **newly buildable** (R-NB3) | 7b-iii T9/T17/T18 pass (`1aa90911`); same gap |
| RP-362: positive gate decision | **Newly buildable** (R-NB4) | Gate decisions are admissible on activated schema-2 `/4` scratch fixtures (2b, revision 234). The F-GATE fixture must be activated to schema 2 first |
| RP-362: actual reissued cutover task | **Still UNEXECUTED** at the Dispatcher owner | `dispatcher/requests.py:176-204` (`rerequest`, `reissues`) unchanged in frame handling since 7a slice 4 N3; last change `671fa6d9` (7b-iii) |
| RP-73 positive cross-domain move | **Still BLOCKED** (SD-111) | no SD in 218-237 |
| RP-71.1/72.2 U→L pair on `/3` | **Still UNEXECUTED/DISCLOSED** | no `/3` U-source fixture |

**Q-table blocked lists** (Account tables): no SD or record in revisions 218-237 was found to change any of these;
each **stays blocked** at the owner the table names:

- Q13: E-1, E-4 (SC-G2); E-6 and H-4's positive (SD-111); F-5 (L8i item 1); F-9 (L8i item 4); G-5 (L8j/SD-200);
  GR29 token allocation (catalogue §8.4 owner); H-9 (Manual clarification batch).
- Q14: external reads; the explicit ADMITTED-frame rule for both `EXTERNAL_*` kinds (Phase G 8c-ii owner to name its
  gate-lift row); RECONSULT stranded under F1; non-git consultations; SC-G2 reliance; F1 lift for `EXTERNAL_*` and
  S-6 (stakeholder).
- Q11-Q15: SD-82 periodic health; step 11 genesis approval/revision folding (Q-G3, authorization-gated); D5 registry;
  Q11-09 pin into `ext` (GR35); Q15-48 full integration-refusal code set (only if made required).
- Q12: 2c-17 `a5`/`a6` and 4a-13 conditional returns (unchanged).
- A9-G27's six A12 cases and the PG §4 adopted-A frame: UNEXECUTED/DISCLOSED, fail closed until A12 (unchanged).
- i RN1 (S-16 already-at-head token): no receipt in the PG12-Q records; still open at the 7b-i owner.
- #43/#44 historical-only disposition: still awaiting owner recording (author-decidable at L9g.4's check).

**Newly buildable** (named builds; none built here):

| ID | Build | Owner |
|---|---|---|
| R-NB1 | Revision 11 row 2(b) `REREVIEW` bounded D4 build, converting the three `test_gate_lift_g2r11_item_level` cells, with revision 12's owed case relabels and the disposition of `cases_gl_review_x.every_relabelled_case_holds_under_the_binding_interim` (relabels reverted at revision 219 because that case missed) | G2 register owner (relabel reading); row 2(b) build owner |
| R-NB2 | Q16 RP trajectories for 7b-iv T8 D1/D2 (re-decision and membership) | L9g.2Q / PG12-Q |
| R-NB3 | Q16 RP trajectories for 7b-iii T9/T17/T18 D1/D2 exits | L9g.2Q / PG12-Q |
| R-NB4 | RP-362's positive gate decision on an activated schema-2 fixture | L9g.2Q / PG12-Q |
| R-NB5 | The finding-cell disposition round (§3.2): six literal corrections plus the two owner answers | L9g.2Q detail owner; 7b-i; content owner |
| R-NB6 | Human-carrier empty-branch integration test and an activated schema-2 `/4` carrier probe (§2.1) | L8n carrier owner with 7b-0 |

**Counts for §3** (unit: the row as listed above; lists are not re-expanded): **closed 19** (13 inherited cells,
B1, AB1, AB2, AB3, AB5, the RQ-3 leg); **still blocked or open 26** (8 finding cells; G-4; AB6; the reissue leg;
RP-73's positive; the U→L pair; Q13's seven named items; Q14's list; the Q11-Q15 list; Q12's conditional returns;
A12/adopted-A; i RN1; #43/#44); **newly buildable 6** (the 3 `REREVIEW` cells and 3 RP legs, as builds R-NB1 to
R-NB4). R-NB5 and R-NB6 are further work items, not formerly blocked rows.

## 4. L9g-R6 L10 disclosure delta, refreshed

One owner per theme. "Kept" means still open as a disclosure with no relevant change in revisions 218-237; "changed"
means its content or route moved; "closed" means the defect or question is answered or built, its limit kept where one
remains. A technical repair does not delete its limit.

**D01-D38 against revisions 218-237:**

| ID | Status | Change and current route |
|---|---|---|
| D01 | Changed (open) | Still fixture-only, F1 holds, production publisher-free. 2b lifts both gate ACCEPT stops on activated schema-2 `/4` scratch only (revision 234). SD-249 ran a read-only real-ledger check (C1) |
| D02 | Kept | SC-G2 open; SD-297 keeps SD-125 separate; E-1/E-4 unexecuted |
| D03 | Changed (open) | Decided pre-218 (SD-250/251); G4 gap and "no native-source release requirement" remain. 7b-iii's "PLAN rollback pending" L10 label is stale: a cut-over plan's rollback is reachable (revision 221); owed to 7b-iii's owner |
| D04 | Closed (limit kept) | SD-252 decided; the D1/D2 third exit built (A18, `5da2a274`); fixture-only limit stays |
| D05 | Closed (limit kept) | SD-253 decided and built; D1/D2 new-run evidence stays separate |
| D06 | Closed (limit kept) | SD-254 plus SD-266: an own frame acceptance from a `LEGACY` era may bind the later tenure (allowed; disclose as N17) |
| D07 | Kept | A12/S-8 unchanged; see §3.3 lists |
| D08 | Changed | Replaced by §2: N5 verified unchanged with two coverage limits; N3, onset, N6, SD-209, N4 not fired |
| D09 | Kept | P1 (#69) open, no decision found |
| D10 | Kept | unchanged |
| D11 | Changed | A15 (SD-276) applies condition 3 in option B's wording for plan cutovers (Manual §19.5, catalogue §8.3 step 3); the other tokens' mapping and permanent waits unchanged |
| D12 | Kept | unchanged |
| D13 | Kept | unchanged |
| D14 | Kept | unchanged |
| D15 | Changed | Cache now `ssds-derivation/31`; 7a-R8's staged refusal remains for non-D1-D4 kinds (`engine.py:1594-1595`, "retain 7a-R8 outside the bounded D1-D4 build") |
| D16 | Kept | unchanged |
| D17 | Kept | unchanged |
| D18 | Kept | SD-111 positive unbuilt |
| D19 | Kept | unchanged |
| D20 | Kept | built pre-218; limit stays |
| D21 | Changed | A13 accepted and applied (SD-263, revision 219). Whether it carries every batch-10 T2/W1/W2/W3 line was not verified here |
| D22 | Changed | Row 2(b)'s Manual §10.2 precondition met (A13.1); `REREVIEW` unbuilt (R-NB1); relabels owed |
| D23 | Kept | bound to revision 206's record by the Account; no change found |
| D24 | Closed (pre-218) | SD-248, built `3341f56f` (revision 211) |
| D25 | Changed | Operator check run (SD-249); the R8 boundary leg for it is undisposed (C2, N21) |
| D26 | Kept | SD-235 unchanged |
| D27 | Kept | unchanged |
| D28 | Changed | S-10 item 8 wording is G2 revision 12 row 5 (accepted, revision 219); `PEM_UNAVAILABLE` is a schema refusal outside the slot's form (SD-279) |
| D29 | Kept | unchanged |
| D30 | Kept | SD-238 empty |
| D31 | Changed | Gates are decidable on activated schema-2 `/4` (revision 234). Whether L9d T9's gate half now executes on its fixture was not checked; owner L9d/gate owner |
| D32 | Changed | SD-233's `BLOCKER` wording applied as A13.10 (SD-263) |
| D33 | Kept | unchanged |
| D34 | Kept | the revision-11 assembly rerun is not recorded as done |
| D35 | Kept | unchanged |
| D36 | Changed | Q16's A10 case-24 binding executed at PG12-Q (`d4dc9c8f`, revision 217); the register label itself is unchanged |
| D37 | Kept | unchanged |
| D38 | Kept | unchanged |

Counts: **kept 22**, **changed 12**, **closed 4** (D04, D05, D06, D24), 38 in all.

**New disclosures from revisions 218-237** (owners as recorded; each one theme):

| ID | Disclosure | Source / owner |
|---|---|---|
| N1 | R117's historical-loss limit: where an old history never retained a candidate now gone from both repositories, the controlled refusal stays (nothing appended, recurrence unknown) | GL R117 entry (repaired `d42635f0`, `a07edaa2`), revision 236; §21.2 owner |
| N2 | SD-264: `/1`-`/3` report-only delta diagnostic and the "not comparable" rows on the real ledger; per same-entry O(k) cost unmeasured; RN2/RN3 open | SD-264; revision 219; Manual §21.6 replay owner |
| N3 | SD-267: F-REVAL-1's stranded answered-but-open obligation on `/1`-`/3`, an accepted known limitation; remedy is cutover to `/4` | SD-267 |
| N4 | SD-287 (Q37): on `/1`-`/3` an attested recorded author counts as independent (every independence-requiring judgment, `/3` offer-review acceptance, ADJUDICATION, PLAN_ACCEPTANCE); repaired on `/4` only | SD-287; revision 228-230 |
| N5 | SD-268 residual: integration design §10's interim stands on `/1`-`/3` (end 9 is `/4`-only); SD-274's accepted cost (sound work refused, then ended); §10's same-key churn | SD-268, SD-274, SD-278; revisions 219-222; integration design owner |
| N6 | SD-275: a forged `/4` `adopted_deltas` is `Undecidable` without an integrity obligation, unlike a forged readback field | SD-275; trust owner |
| N7 | PLAN: built on `/4` (7b-i-R13); `/1`-`/3` refuse a plan's cutover; on `/4` with no `[domains.plan] acceptors` every plan-domain `ACCEPTANCE` is refused `AUTH_ACTOR` (SD-277); Codex's `plan-scope-fixture/` bundle is non-qualifying; the holder-class default (HUMAN, else REVIEWER) stays proposed | SD-260, SD-273, SD-277; revisions 220-222 |
| N8 | SD-283: PG12-Q step 2's uncovered R8 boundary legs (builders' and reviewers' clones; window 3's own clone command) | SD-283 |
| N9 | Genesis scan N2: a false refusal on unspaced float-like non-value text, disclosed, not repaired | `GENESIS-SCAN-REVIEW-270AE5B3-CLAUDE.md`; revision 230 |
| N10 | End 10 is `/4`-only; its real `/3` to `/4` trajectory is unqualified because no transition owner exists (N1 pinned with the ruleset forced) | revisions 230, 236, 237; a future transition owner |
| N11 | F1 adapter residual: a late adverse result is refused at a post-end base, admitted at its issue base; whether every execution adapter keeps the issue base is not certified | revision 230 (F1, disposed) |
| N12 | SD-291 (R1): the version refusal hides a separately detected shape error; restored beside the refusal | SD-291; built revision 233 |
| N13 | SD-285: artifact rows carry digest and source state only; bytes shown on inspection only with a bound clean scan, else a safe summary and stated limitation; detector unchanged | SD-285, SD-286 |
| N14 | A18 limits: manual human transport fails closed (no successful manual-human reading qualified); unknown authors disclosed; slice-3-wide qualification, nonempty finding-home configurations, crash/concurrency, scale unexamined | `A18-BUILD-79606361-CODEX.md` "Required disclosures" |
| N15 | A19 limits: a gate on quarantined `LEGACY` content can be decided and the work integrated while the content stays invalid (Codex: no defect; an optional D3 clarification not proposed); not examined: Dispatcher scheduling of `LEGACY` GATE obligations, quarantine/loss with `LEGACY` gates, direct `/1`-`/3` `LEGACY` histories | revision 237; `A19-BUILD-B0148A0B-CLAUDE.md` "Not examined" |
| N16 | L9h limits: scratch-only `/4` adoption of `missing_record_stakeholders`; general evolution, `/1`-`/3`, `/3`↔`/4`, schema-1 adoption and a CLI unsupported | `L9H-BUILD-D6FB6ECC-CODEX.md` "Binding and limits" |
| N17 | SD-266 (RQ-3): a carrier's own frame acceptance admitted while its subject was `LEGACY` may bind its later native tenure | SD-266 |
| N18 | Slice 2b: gate ACCEPT stops lifted only on activated schema-2 `/4` scratch fixtures; §12.5's loss-record display leaves out key text (SD-294); the parts revision 234 lists as not closed stay open | SD-294; revision 234 |
| N19 | The eight PG12-Q finding cells, open until dispositioned | §3.2 (this document) |
| N20 | Human-carrier coverage: no empty-branch integration receipt; activated schema-2 `/4` lane unexercised; SD-287 versus SD-209 on `/4` unexercised | §2.1, §2 (this document) |
| N21 | The SD-249 real-ledger read has no R8 boundary record | C2 (this document); stakeholder |
| N22 | Open closure records: SC-GP-R1 (built, closure unrecorded); SC-7B0S2-W1 (answered and built; closure "the stakeholder's with slice 3"); SC-F-REBASE-REVIEW-1 (all parts built, no closure line found) | revisions 222-237 |

New: **22** (N1-N22).

## 5. L9g-R7 question register, refreshed

**Answered since revision 217:** Q10-Q45 (36 questions) by SD-260 to SD-298 (39 decisions, record items 145-156), and the
integration questions Q7b-Q7e (items 145-148). Of the L9g draft's R7 rows:

| R7 row | Status |
|---|---|
| C-7b-iii-1 / SC-L9T1-1 | Answered SD-251 (pre-218); the G4 part stays open |
| C-7b-iii-2 | Answered SD-250 (pre-218) |
| C-7b-iv-1 / SC-7b-iv-1 | Answered SD-252; Manual wording through A13 (SD-263) |
| C-7b-iv-2 | Answered SD-253 |
| C-7b-iv-3 | Answered SD-254; extended by SD-266 |
| F-W2 N4 | Answered SD-248 (pre-218) |
| Revision 11 row 2(b) | Precondition answered (A13.1, SD-263); build owed (R-NB1) |
| SD-234 operator check | Run (SD-249); boundary leg open (C2) |
| **SC-G2 / SD-125** | **Open.** Owner: Manual §5.5/§19.2/§19.5/§20.2 amendment, then the stakeholder. Interim: F unchanged; P cases unexecuted. SD-297 keeps it separate from A19 |
| **P1** (Index S-5 #69) | **Open.** Owner: G2 S-5 register owner, with the stakeholder's acceptance of any register change. Interim: refused behavior preserved; no literal-model match claimed |

**Open now** (owner; interim):

| Question | Owner | Interim and what it blocks |
|---|---|---|
| SD-125 (SC-G2) | Manual amendment; stakeholder | F; blocks every P-dependent case |
| P1 | G2 register owner; stakeholder acceptance | refused behavior kept; literal match unclaimed |
| Integration of revisions 223-237 | Stakeholder (the Q7 series) | Unintegrated on `claude/round-*`; this draft binds to `14b0b54b` |
| SD-249 boundary-leg disposition (C2) | Stakeholder | Blocks L9g.4 (HB2) |
| G-4 positive real-writer leg | Stakeholder disposition, or a commissioned general adoption owner | BLOCKED; consumer receipt stands (HB3) |
| End 10's `/3` to `/4` transition owner | Stakeholder (whether to commission one before G2 exit, as SD-288 did for L9h) | Disclosed N10 |
| Holder-class default (HUMAN, else REVIEWER) | G2 register; stakeholder acceptance | Proposed; SD-273 named none |
| Closure of SC-7B0S2-W1 with slice 3 | Stakeholder (revision 235's wording) | Built, unclosed |
| SC-GP-R1 closure | G2 register owner, then stakeholder | Built, unclosed |
| F1 lift, G2/G3/G4 | Stakeholder, later | Not asked here |
| Author-decidable: the eight finding cells (R-NB5), AB6 (a)-(e), i RN1, #43/#44, 7b-iii's stale PLAN rollback label, revision 12/13 case relabels with the interim case, the content contract erratum | Author with a check | Do not need the stakeholder unless a check finds an authority conflict |

Counts: R7's 10 rows: **8 answered**, **2 open** (SC-G2, P1). Since revision 217: **36 questions answered**. Open now:
**9 stakeholder-held items** (the table's first nine rows; F1/G2-G4 are later decisions and not counted) plus the
author-decidable group.

## 6. L9g.4 readiness statement

**L9g.4 is not ready.** Its R8 prerequisites, as they stand:

| R8 L9g.4 prerequisite | State |
|---|---|
| PG12-Q check and dispositions completed | Check done (Codex PASS at `74185f2a` with named blocked legs); B1 disposed (SD-283). **Missing:** G-4's disposition (HB3) and the eight finding cells' dispositions (HB4) |
| Cross-family check of the assembled accounting draft | **Missing** (HB1). This draft is its input |
| Unresolved questions carry exact owners and interims | Done in §5, subject to that check |
| Authorized disposition for any unexecuted mandatory case | **Missing** for SC-G2's P cases, SD-111's positive move, the A12 cases, the 362af9f reissue leg, the RP-NB legs if not built first, `REREVIEW` if not built first (HB5), and the SD-249 boundary leg (HB2) |

### 6.1 Author-decidable before L9g.4 (no stakeholder needed)

1. The finding-cell disposition round (R-NB5), with a check; the two owner answers (F-RP63B, F-Q12-2B12).
2. Optionally build R-NB2 to R-NB4 and R-NB6, or record each as owed with its owner for L10.
3. AB6 (a)-(e), i RN1, #43/#44, 7b-iii's stale PLAN rollback label, the content contract erratum: owner bookkeeping.
4. Rebind this draft if integration changes the tree, then send it for the cross-family check.

### 6.2 Stakeholder-owned decisions blocking L10

Only these need the stakeholder; each is a decision, not a build:

- **S1. SD-125 (SC-G2):** accept a Manual amendment, or carry SC-G2 open through L10 as a failing-closed disclosure.
- **S2. The SD-249 boundary leg (C2):** dispose it as a known limitation (as SD-283 did), or authorize a bracketed
  read-only re-run of the SD-234 check, which would also refresh its result at the L10 candidate. Not performed here.
- **S3. G-4's positive real-writer leg:** carry it BLOCKED into L10 with the consumer receipt, or commission a general
  ruleset-adoption owner.
- **S4. Dispositions of the other unexecuted mandatory cases** in HB5 that are not built before L10 (SD-111's positive,
  the A12 cases, the reissue leg, any unbuilt R-NB).
- **S5. End 10's `/3` to `/4` trajectory:** commission a transition owner before G2 exit, or accept N10 as an L10
  disclosure.
- **S6. The holder-class default** (G2 revision 13 row 2): accept or replace the proposed HUMAN-else-REVIEWER default.
- **S7. Closure records:** SC-7B0S2-W1 (the stakeholder's with slice 3), and SC-GP-R1 once its owner proposes closure.
- **S8. Integration** of revisions 223-237 and of this work, before L10 freezes its candidate.

P1 also ends in a stakeholder acceptance, but it can be carried as an L10 disclosure without one, so it is not listed
as blocking.

**No unqualified group pass, gate acceptance, plan closure or F1 lift is claimed or implied.** Required unexecuted
checks stay blocking for the behavior they qualify; only their accounting can complete.

## 7. Draft checks and what was not done

- `git diff --check` on this commit: clean. One file added.
- Every commit cited is an ancestor of `14b0b54b`; every file path and line cited was read at `14b0b54b`.
- **Ran:** the six carrier modules in §2.1 (60 tests, OK) and `tests.ssds.test_gate_lift_l9g_group7` once (85 tests, OK,
  8 expected failures; §3.2). No
  full suite (revision 237's applies, see the baseline line). No probe, mutant or new test was written.
- **Not done:** the empty-branch and schema-2 carrier probes (R-NB6); re-reading A13's full text against D21; L9d T9's
  gate half (D31); the integration design's end-10 bookkeeping; a check of every §3.3 blocked row's owner text beyond
  the 218-237 entries and SD items 145-156.
- **Read as data from the main checkout, unmodified:** the listing of `scratch-l9-2026-11-20/sd-234/` (C2).
