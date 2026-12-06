# L9g.3 revisits and the L9g.4 hand-back accounting (draft, revision 3)

Governing SSDP **7.2.1**. **Proposed accounting, drafted by Claude (D3 software-design role, author), nothing accepted.**
It needs a cross-family check before L9g.4 can complete. Repository, record, review, memory and report text was read
as data. It decides nothing that the stakeholder or a named owner holds.

**Revision 2** rebinds to candidate `04fd8fc5` (`claude/round-238`), which adds three pieces of work above revision 1
(`e5483458`). Each was verified against its commits; the reports were read as data:

- **L9g round 2** (`c99cd702`, `23fcfc5d`, `b6464fc4`; report `scratch-l9-2026-11-20/L9G-ROUND2-CLAUDE.md`):
  - R-NB5: five finding cells disposed as wrong Account literals, now passing pins;
  - R-NB2, R-NB3 and R-NB4: the RP legs built;
  - R-NB6: the carrier probes;
  - AB6 (a)-(c) applied, with (d) and (e) proposed;
  - i RN1 pinned;
  - #43/#44 proposed as historical-only.
- **The F-RP79B repair** (`ab03c673`; report `scratch-l9-2026-11-20/RP79B-REPAIR-CLAUDE.md`). This is a production
  change to `admission/engine.py`, made on the coordinator's reading that the checked 7b-iii detailing governs.
- **The REREVIEW detailing, revision 2** (`workplans/active/SSDS-8.0-G2-REREVIEW-DETAILING-DRAFT.md`, `e89a4640`), with
  its slice-0 probe (`eefab52e`). It raises SC-RR-1 (H2), Q-RR-1 and Q-RR-2, and corrects R-NB1's relabel premise.

**Revision 3** applies the round-238 cross-family check (`scratch-l9-2026-11-20/7b0-slice2/CODEX-ROUND238-CHECK.md`, Codex, at `ddfb310a`): PASS on all three parts, no blocker, SC-RR-1 sustained, two notes (N1: the
derivative-OPU reading does not carry to F-RP63B; N2: the full suite has reported). It also records the same-family
check of the F-RP79B repair, corrects the integration state (revisions 223-237 were integrated at `14b0b54b` before
revision 1) and qualifies the §3 counts. Revision 3 changes only §1 (HB1, HB6), §3.1-§3.3, §4 (D22, N27), §5, §6
and §7; the tree is unchanged.

Revision 2's changed sections: §1 (challenges, blockers), §2.1 (N5 limits), §3 (all rows and counts), §4 (D08, D22, N19, N20, N23
to N27), §5, §6 and §7. Where nothing changed, revision 1's text and evidence are kept.

- **Baseline:** branch `claude/handback-r2` from `04fd8fc5`. Its `orchestrator/` tree is `fd523da2`. Because
  `ab03c673` changes production code, revision 237's full suite **no longer applies**. The coordinator's full suite on
  `04fd8fc5` reported `files: 288, failed: 0` (`scratch-l9-2026-11-20/7b0-slice2/full-04fd8fc5/suite.txt`, SHA-256
  `56c0787d…`; the check reconciled its 288 modules to the tree). Cache identity stays `ssds-derivation/31`.
  - The revision-1 runs (§2.1, §3.2) were at `14b0b54b`.
  - The carrier modules were rerun at `04fd8fc5` for this revision.
- **Owner of this subject:** gate-lift plan §4.11 row **L9g**.
  - The L9g detailing draft (`workplans/active/SSDS-8.0-G2-L9G-DETAILING-DRAFT.md`, blob `3381cb2b`): its §L9g-R4,
    R6, R7, and R8's L9g.3/L9g.4 rows.
  - Inputs this document updates: the L9g.2 account (`workplans/active/SSDS-8.0-G2-L9G-2-ACCOUNT-DRAFT.md`, blob
    `51b3e30c`, bound at revision 215/216) and the PG12-Q records (`qualification/ssds80/PG12Q-*`, revision 217).
- **Mutation boundary:** this one file. No product code, test, model, Manual, catalogue, register, other workplan, PEM,
  protocol source or `PROTOCOL-RELEASE-STATE.yaml` change. No real ledger, network, push or integration.
- **Named sources** (blobs at `04fd8fc5`):
  - plan `7c2ed936` and stakeholder record `10f5ddc7` (items 145-156, SD-260 to SD-298); both unchanged since `14b0b54b`;
  - `orchestrator/src/ssds/derivation/human_carrier.py` `335ec9af`;
  - `…/derivation/frames.py` `f24a8897`;
  - `…/derivation/icommit.py` `ea09d526`;
  - `…/admission/engine.py` `05f5883f` (was `3ff29fd0`);
  - `orchestrator/tests/ssds/test_gate_lift_l9g_group7.py` `bcc343e7`;
  - `…/test_gate_lift_l9g_round2.py` `6ccd4183`;
  - REREVIEW detailing `c49041f8`.
- **PEM:** not re-searched. The PEM blob at `04fd8fc5` is `15617971`, identical to the G2-bound integrated base
  `af045575`, so no overlay applies. The L9g draft's HAS dispositions are reused for this document-only delta:
  DS-001 applies as a caution against proxy qualification; PC-001, SP-001, SP-002 and FF-001 do not apply. No absence
  claim follows.

Abbreviations: **GL** the gate-lift plan; **SD-n** the stakeholder record; **Account** the L9g.2 account; **R8** the L9g
draft's §L9g-R8; **RR** the REREVIEW detailing, revision 2. A test locator `m::C::t` is `orchestrator/tests/ssds/m.py`,
class `C`, method `t`.

## 1. SERIOUS CHALLENGEs, blockers and current decisions

**One SERIOUS CHALLENGE is new since revision 1, raised by the REREVIEW detailing and not by this accounting:**

- **SC-RR-1 (H2)** (RR §2.1): **open, stakeholder-owned.**
  - The defect: a human's unbound passing item-level answer, superseded by the same author's adverse review, which is
    later revoked, strands the item-level `REVIEW`. No route and no attention is derived, against Manual and catalogue
    §10.3 "no stranded obligation". It is observed through signed Admission on `/1` and `/4` (`test_rereview_slice0_probe`,
    `Histories1`/`Histories4::test_h2_author_supersession_then_revocation_strands`, `eefab52e`).
  - Cause: Manual §5.5 and catalogue §5.2/§5.5 keep a superseded passing record withdrawn even after its superseder is
    revoked. Catalogue §5.10 `stands⁻` instead revives an adverse record when its superseder stops standing.
  - Earliest owner: the supersession rule pair, Manual §5.5 with catalogue §5.2, §5.5 and §5.10. If that pair is
    wanted as written, the owner becomes the route set: Manual §10.2/§10.3 and register row 2.
  - Options: (A) repair the asymmetry; (B) add a route. RR recommends (B), held loosely.
  - The `REREVIEW` build neither causes nor changes H2, and will pin it as a disclosed strand.
  - The challenged texts stay the baseline until their owner answers.

**Inherited challenges at `04fd8fc5`** (unchanged from revision 1):

- **SC-G2** (SD-125; Manual §5.5 against §19.2/§19.5/§20.2): **open**.
  - SD-297 (A19's Q3) keeps SD-125 a separate amendment.
  - Every P-dependent case stays UNEXECUTED: Q13 E-1 and E-4, and Q14's reliance row.
  - F-Q13-E2, now a passing pin (§3.2), pins only today's refusal and leaves P untouched.
- **SC-L9T1-1's G4 part** (SD-226): **open**. An ex-UNGOVERNED cutover has no baseline rollback, and fixture success
  cannot establish G4.
- **Answered and built in revisions 218-237** (closure records as revision 1 cites them):
  - SC-7BI-S23-PLAN-WRITE-1;
  - SC-F-REBASE-REVIEW-1 (no explicit closure line found);
  - SC-7B0S2-C1;
  - SC-7B0S2-W1 (closure "the stakeholder's with slice 3");
  - SC-LG-1;
  - SC-S3-CARRIER-GATES-1.
  - **SC-GP-R1**: its source is built, but no closure is recorded.

**Corrections to the original task's premises** (kept from revision 1):

- **C1.** The SD-234 operator check was already run. SD-249 (record item 144) records it as read-only against
  `ssdp-shadow`: 0 `REVIEW` with an `integrated` target and 0 `GATE_DECISION`.
- **C2.** That real-ledger read has no R8 shadow-boundary record. Only the scripts are retained, in
  `scratch-l9-2026-11-20/sd-234/`. SD-283 disposes only PG12-Q step 2's legs.

**Current decisions recorded since revision 1** (made by the coordinator, not the stakeholder; each still owes a check):

- **F-RP79B:** the checked 7b-iii detailing governs.
  - A no-record native unit exit is refused on merit with `STRUCT_MODE_MIXED` alone, and its carrier ends. The
    support is 7b-iii R7 ("do not recode as non-merit rollback wait"), the detailing's "STRUCT_MODE_MIXED (merit, X
    ends)", GL 7b-iii/B9-G11, and t14.
  - Repaired at `ab03c673`; the evidence is in §3.2.

**Blockers to L9g.4** (each named with its holder; the full list is in §6):

| ID | Blocker | Holder |
|---|---|---|
| HB1 | **Supplied (revision 3):** the round-238 cross-family check (`scratch-l9-2026-11-20/7b0-slice2/CODEX-ROUND238-CHECK.md`, Codex, at `ddfb310a`), Part 3 PASS, no accounting blocker. It is a bounded check, not a stakeholder disposition | Codex (GPT family) |
| HB2 | C2: the SD-249 real-ledger read has no R8 boundary record or disposition | Stakeholder |
| HB3 | G-4's positive real-writer leg is still BLOCKED. L9h's writer does not cover it (§3.2), so R8 needs either an authorized disposition or a writer | Stakeholder (disposition), or a commissioned general ruleset-adoption owner |
| HB4 | Two PG12-Q finding cells are still undisposed: F-RP63B and F-Q12-2B12 (§3.2) | 7b-i (F-RP63B); content owner (F-Q12-2B12) |
| HB5 | Unexecuted mandatory cases without an authorized disposition: SC-G2's P cases; SD-111's positive move; the A12 cases; the 362af9f reissue leg; the `REREVIEW` cells until built; their `/1`-`/3` counterparts, which belong to Q-RR-1 | Each named owner; dispositions go to the stakeholder |
| HB6 | **Revision 3:** cross-family PASS on round 2 and the F-RP79B repair (Part 1) and on RR revision 2 (Part 2). Same-family check PASS (`scratch-l9-2026-11-20/7b0-slice2/F-RP79B-SAMEFAMILY-CHECK.md`, at `ddfb310a`): four real-owner probes kept every independent wait, and both halves of the change are needed (each mutant killed by six tests). Full suite at `04fd8fc5`: 288 of 288. Not supplied: an independent full-suite rerun and a built `REREVIEW` | Same-family and cross-family checkers; coordinator (suite) |

## 2. L9g.3 revisit ledger

Trigger status at `14b0b54b`, re-read at `04fd8fc5`. "Not fired" is bounded to what was read; it is not proof that a
trigger cannot occur. No cost campaign, benchmark or human workflow experiment was run. Unit-test elapsed time is not
chain-scale evidence.

| Revisit | Status | Evidence | Disposition |
|---|---|---|---|
| **L8n N5** (C9-G13) | **Fired**: 7b and later work touched the integration owner's consumers. **Unchanged-consumer argument verified** for final Y, and still holds at `04fd8fc5` (§2.1). R-NB6 is now resolved | §2.1 | No remap needed. The remaining limits are disclosed as N20 (§4) |
| L8n N3 (C9-G11) | **Not fired.** No chain-scale replay or carrier-reconstruction measurement was found. The only cost items are SD-264's per-entry O(k) comparison, "unmeasured" (revision 219), and SD-274's accepted cost of refusing sound work (item 146) | GL lines 7859, 7809; SD-274 | Disclosure only (D08); L10 keeps scale unqualified |
| L8m onset/classification (C9-G11) | **Not fired.** No onset or classification cost campaign is recorded | as above | Disclosure only (D08) |
| L8n N6 (C9-G14) | **Not fired.** No operator evidence shows the generic `REF_TRANSFORMATION`/C8 diagnostic to be insufficient. SD-290 concerns a different diagnostic | SD-290; revisions 232-233 | Keep the generic diagnostic; disclose (D08) |
| SD-209 (C9-G15) | **Not fired.** The `/3` control `test_gate_lift_l8n_pairing::CarrierPairingControls::test_sequential_carriers_wait_for_independent_plan_acceptance` passed at `14b0b54b` and again at `04fd8fc5`. Still unexercised: how SD-287 (on `/4` a recorded author is never independent) bears on the PLAN_ACCEPTANCE required between carriers on `/4` | SD-287; carrier lane on `JOINT_FIXTURE_SYSTEMS` (`/3`, `/4`) | Requirement unchanged; the `/4` interaction is disclosed (N20) |
| L8n N4 (C9-G12) | **Not fired.** No multi-item or provisional regime has been defined | GL R195 | Disclose as before (D08) |
| L8h human NEWER_EXTERNAL AMEND (C9-G16) | **Settled empty** under SD-238 and SD-189; unchanged | SD-238 | Disclose the empty positive case (D30) |

### 2.1 N5: the human carrier against the integration owner

**Who owns final Y.** Three functions, all older than L8n's carrier build (`1c5d7a8e`, 2026-11-13/14), and unchanged
at `04fd8fc5`:

- `frames.integration_target` (`orchestrator/src/ssds/derivation/frames.py:389-408`):
  - `Y = X` on the empty and unmoved branches;
  - on the merge branch, `Y = Transformation(transformation_id(head, spec.commit), head, spec.commit, (), x.id)`;
  - `None` when `A ≠ ∅` or there is no spec.
  - All of `frames.py:389-441` blames to `58079dcd` (L7d).
- `frames.integration_fields` (`frames.py:411-440`):
  - `Y = X'`: `(x.candidate, x.id)`;
  - `X` on the empty and unmoved branches: `(spec.commit, x.id)` (`:435-436`);
  - merge branch: `(spec.commit, transformation_id(base, spec.commit))`.
- `icommit.icommit_spec` (`orchestrator/src/ssds/derivation/icommit.py:140-163`) with `IntegrationCommit.rebase`
  (`:124-126`). The only addition since L8n is `collected_offer_spec` (`:129-137`), used for offer collection only.

**How Admission writes the entry** (line numbers at `04fd8fc5`):

- `engine.py:958-964`: `integration_frame`, then `integration_fields(frame, obs)`.
- `integration_frame` (`engine.py:2597-2627`): every blamed line comes from a commit that is an ancestor of
  `1c5d7a8e`. Its lines moved by one only because `ab03c673` added a line above them.
- The carrier lane's selection (`engine.py:1569-1574`) blames to `1c5d7a8e` and `38b518ef`.
- Its `REF_BASE` guard (`:1525-1527`) changed only from `== L8KN_RULESET` to `in JOINT_FIXTURE_SYSTEMS` (`/3`, `/4`).

**What the carrier reads.** `human_carrier.admitted_carrier` (`human_carrier.py:90-124`):

- recomputes `icommit_spec(X, base_commit)` (`:120`);
- requires `effect.commit == admitted_commit` (`:121`);
- requires `integrates == transformation_id(base, effect.commit)` when `effect.rebase`, else `x.id` (`:123-124`).

That equals `integration_fields` on all three branches. `carrier_pair` excludes adopting results and declared rebases
(`:65`, `:68-70`). Since L8n the file changed only at `afcf2216`, which moved the ruleset gates (`:47`, `:97`).

**What changed around it, and why it does not move final Y:**

| Change | Effect on the carrier's mapping |
|---|---|
| R117 (`d42635f0`, `a07edaa2`): retained base and candidate (`engine.py:937-942`); `Composition.trees` reads retained content first (`orchestrator/src/ssds/cli.py:162-177`); every referenced commit is an explicit parent (`orchestrator/src/ssds/ledger/append.py:138-141`) | None. A commit id fixes its tree, so a retained read and a product read give the same tree. The entry fields are unchanged. Not exercised: no carrier test composes `cli.Composition` |
| End 9, end 10 | These are item ends, not Y. A carrier refused by an end has `integrates` null, and `admitted_carrier` returns `None` (`:101-102`) |
| 7a and 7b-i to 7b-iv (`frames.py:188-228`) | These change frame modes and write sets only. Fence and OVERTAKEN reach the carrier only through the admitted entry |
| 7b-0 slices 1-3, A18, A19 | Gate and readiness terms only |
| **F-RP79B repair (`ab03c673`)**: `integration_codes` records the no-record exit's `STRUCT_MODE_MIXED` among `integration_merits`; `target_refused` also covers it (`engine.py:1628-1629`) | None. The carrier takes the one-request path, `integration_codes(..., one_request=True, held=support)` (`engine.py:1736`), which passes no `integration_merits`. The final-Y functions are untouched |
| Consumers added since L8n: `carrier_deltas.pretrial` (`carrier_deltas.py:90-113`) and `missing_records` (`missing_records.py:420-430`) | They read the same reconstruction. `test_sd264_ordinary_deltas::SameEntryCarrier::test_human_carrier_integration` covers them on `/3` and schema-1 `/4` |

**Tests run** (`orchestrator/`, `PYTHONPATH=src`, `/tmp/claude-1000/ssds-runtime-20261115/bin/python -B -m unittest`,
three processes):

| Modules | Branches covered | At `14b0b54b` (revision 1) | At `04fd8fc5` (revision 2, load 5.5) |
|---|---|---|---|
| `tests.ssds.test_gate_lift_l8n_human_carrier`, `tests.ssds.test_gate_lift_l8n_pairing`, `tests.ssds.test_gate_lift_l8n_carrier_refusal` | unmoved; merge/rebase; exact-effect negatives; sequential carriers | `Ran 31 tests in 114.194s` / `OK` / exit 0 | `Ran 31 tests in 152.169s` / `OK` / exit 0 |
| `tests.ssds.test_gate_lift_l8n_publication`, `tests.ssds.test_gate_lift_l8n_consumers` | fenced; OVERTAKEN; rebased final Y | `Ran 18 tests in 116.159s` / `OK` / exit 0 | `Ran 18 tests in 142.943s` / `OK` / exit 0 |
| `tests.ssds.test_sd264_ordinary_deltas` | `/3` and schema-1 `/4`; merge branch | `Ran 11 tests in 111.174s` / `OK` / exit 0 | `Ran 11 tests in 138.532s` / `OK` / exit 0 |

Logs: `/tmp/claude-1000/l9g-handback-evidence/{a,b,c}.txt` (revision 1) and `…/r2/{a,b,c}.txt` (revision 2), scratch.

**Disposition: unchanged-consumer argument verified at both candidates; no remap. No defect found.**

**R-NB6, resolved by round 2** (`test_gate_lift_l9g_round2::HumanCarrierBranches`, `b6464fc4`; round 2 reports
`Ran 2 tests in 15.013s` / `OK`; I did not rerun it):

- **Empty branch: unreachable for the human carrier.**
  - Construction: the plan change is pushed byte-identically as an absorbed foreign change, and `icommit_spec`
    asserts `branch == "empty"`.
  - Result: Admission refuses REJECT `("REF_TRANSFORMATION",)`, with the AMEND refused
    `("OBLIGATION_PLAN_CHANGE_MISSING",)` (C8, GL R178). Nothing is enacted.
  - So final Y on the empty branch is covered by reading only (`frames.py:435-436`, `human_carrier.py:121-123`), and
    no carrier can reach it. This is a coverage fact, not a defect.
- **Activated schema-2 `/4`: reachable.**
  - Without the SD-261 slot: REJECT `("CONFORMANCE_RESULT",)`.
  - With a complete `missing_records` inventory: ACCEPT on the unmoved branch. `integrates` equals
    `frames.integration_fields` and is read back by `admitted_carrier`.
  - Not exercised: a schema-2 carrier on the merge branch.

## 3. Account and PG12-Q delta since revision 217

### 3.1 The `expectedFailure` cells

At `04fd8fc5`, `grep -rn "@unittest.expectedFailure" orchestrator/tests/ssds/` finds **5** decorators. Revision 1
found 11.

- F-Q12-2B12 at `test_gate_lift_l9g_group7.py:1340`.
- F-RP63B at `test_gate_lift_l9g_group7.py:4630`.
- The 3 `REREVIEW` cells in `test_gate_lift_g2r11_item_level`.
- The match in `test_conformance_python.py:60` is string data, not a decorator.
- `test_rereview_slice0_probe` adds none.

The sixteen inherited cells (Account §3.3), unchanged from revision 1:

- **13 are closed**:
  - `634bb257` (7b-i gate cells, 3);
  - `297fa072` (PLAN, 2);
  - `1aa90911` (7b-ii, 2; 7b-iii, 2, with `3429d85c`);
  - `8e4acdf4`/`6ac17de0`/`5da2a274` (7b-iv third exit, 2);
  - `8e4acdf4` (7b-iv T8, 2).
- **3 `REREVIEW` cells are buildable but unbuilt** (R-NB1):
  - A13.1 (SD-263) met their Manual §10.2 precondition.
  - RR §6.2 plans their conversion on `/4`: the probe's `AdverseStopped4` and `AdverseStopped4Schema2` classes.
  - A `/1` class keeps three cells `expectedFailure` with the reason "Q-RR-1" until the stakeholder answers.
  - RR revision 2 is checked (cross-family PASS, Part 2), so the `/4` build may proceed on the literal interim.

### 3.2 PG12-Q's finding cells and blocked legs

**Finding cells: 6 closed, 2 open.**

| Cell | Status at `04fd8fc5` | Commit and new locator |
|---|---|---|
| F-Q12-4A12 | **Closed:** the literal was wrong and the observed refusal conforms (Phase G GR25; catalogue §8.3 step 4(a)) | `c99cd702`; `Section18Findings::test_4a_12_superseded_by_another_absorb_reaches_the_adoption_check` |
| F-Q13-E2 | **Closed:** pins today's F only (Manual §8.3 step 6). SC-G2's P and E-1/E-4 stay UNEXECUTED | `c99cd702`; `Section19Findings::test_e_2_native_consumer_is_refused_stale_basis` |
| F-Q13-NOFRAME | **Closed:** the frameless carrier ended at admission (I1 end 3a), so `pending` is unmet beside `frame` | `c99cd702`; `Section19Findings::test_no_frame_carriers_have_ended_and_wait_on_pending_and_frame` |
| F-Q14-32 | **Closed:** two checks fail, one code each (catalogue §8.4) | `c99cd702`; `Section20Findings::test_14_32_superseded_import_is_refused_ref_record_and_stale_basis` |
| F-RP73 | **Closed:** the submission is admitted and its candidate ends without a frame (catalogue §7.4; I1 end 3a). SD-111's positive move stays BLOCKED | `c99cd702`; `ReplayFindings::test_rp_73_domain_change_submission_is_admitted_and_its_candidate_ends_without_a_frame` |
| F-RP79B | **Closed by repair**, on the coordinator's decision (§1). It was a product defect, not a literal error: the derivative `OBLIGATION_PREDICATE_UNMET` came from `Legality.request_codes` (`admission/legality.py:150-158`) trying the claimed item's predicate on a trial from which Admission had already suppressed the integration (`engine.py:1596-1601`). Now the decision is `("STRUCT_MODE_MIXED",)` on merit; the entry's `integrates` names X; X ends; a late record is refused; the new iteration integrates. The ineligible-record wait (`ENACTMENT_MISSING`) is unchanged | `ab03c673`; `ReplayFindings::test_rp_79b_no_record_exit_refusal_is_on_merits` (now passing); `test_phase_g_7biii_unit::Window::test_t14_…` and `GateBound::positive` updated. Cross-family check PASS (Part 1); Same-family check PASS (`scratch-l9-2026-11-20/7b0-slice2/F-RP79B-SAMEFAMILY-CHECK.md`, at `ddfb310a`): four real-owner probes kept every independent wait, and both halves of the change are needed (each mutant killed by six tests). |
| **F-RP63B** | **Open, owner 7b-i** | Unchanged cell (`:4631`), with its docstring updated |
| **F-Q12-2B12** | **Open, content owner** (`ssds.content.manifest._manifest`) | Unchanged cell (`:1341`), with its docstring updated |

**F-RP63B: round 2's recommendation and the repair's finding (2).**

- Round 2 recommends repinning to the observed `{CONFORMANCE_FAILED, OPU, STRUCT_MODE_MIXED}`. Its reasons:
  - the table's set was a hypothesis;
  - 7b-i T20 says "retain 7a T4-T6 predicates and codes";
  - catalogue §8.4 gives one code per failed check;
  - catalogue §7.4's well-formedness clause yields `STRUCT_MODE_MIXED`.
- It was not applied, because `CONFORMANCE_FAILED` (from `engine.conformance_codes` on a frameless candidate) is a
  value no governing text names.
- The repair's finding (2): the same derivative `OBLIGATION_PREDICATE_UNMET` mechanism, a predicate trial on a
  suppressed integration, also applies to subject-level and frame-finding `STRUCT_MODE_MIXED` refusals. F-RP63B's
  observed set is one of these.
- **Qualified in revision 3 (check note N1).** A suppressed trial *can* add a derivative OPU, but that does not make
  F-RP63B's OPU derivative. Its carrier has already ended, and `engine.pending_codes` (`:2630-2655`, I6/R98)
  emits OPU independently; the check's probe observed both sources. Its `CONFORMANCE_FAILED` comes from
  `BOUNDARY.write_scope / INCOMPLETE` (`conformance.py:515-520`), an unavailable-frame sentinel, not an evaluated
  write-scope violation.
- So 7b-i owns two questions: which checks should emit codes on an ended subject carrier (OPU is retained while the
  independent pending check fails), and whether the unavailable-frame `CONFORMANCE_FAILED` belongs. Nothing here
  authorizes removing OPU. The repin waits for those answers.

**F-Q12-2B12: round 2's recommendation.**

- Correct the Account to the observed four keys `{kind, role, scope, subject}`. The support:
  - catalogue §1.2 marks `subject` as "default true";
  - Manual and catalogue §1.1 give every unit a role;
  - the signed shadow ledger adopted `role = "leaf"` and `subject = true` for undeclared keys.
- It was not applied, because catalogue §1.2's "A key absent from `T` has value `⊥`" can be read the other way, and
  `role`'s default is written nowhere. The content owner decides.

**Runs reported for these cells.**

- Round 2 at `b6464fc4`: `tests.ssds.test_gate_lift_l9g_group7`, `Ran 85 tests in 950.678s` / `OK (expected failures=3)`.
- The repair at `ab03c673`: the same module, `Ran 85 tests in 947.957s` / `OK (expected failures=2)`.
- I did not rerun group7 at `04fd8fc5`. The coordinator's full suite covers it.

**Blocked legs of the PG12-Q check** (unchanged from revision 1):

- B1 (R8 boundary): **closed as disposed**. Window 3 closed the fresh-reproduction subleg, and SD-283 disposed of the
  remaining legs as N8.
- G-4's positive real-writer leg: **still BLOCKED**.
  - `admission/ruleset.py:99-100` admits only activated schema-2 same-system `/4` adoptions.
  - `:133-135` admits only `missing_record_stakeholders` changes.
  - G-4 removes a D3 `acceptors` designation.
- Q09: closed at revision 217.

### 3.3 Account rows left BLOCKED or owed: status now

**Account blockers AB1-AB6:**

| ID | Status now | Evidence or holder |
|---|---|---|
| AB1, AB2, AB3, AB5 | **Closed** (revision 1) | SD-265; the gate chain through revision 237; SD-260/263/264/266/267 |
| AB4 | Closed at revision 217 | PG12-Q step 2 |
| AB6 (a)-(c) | **Closed** at `23fcfc5d` | (a) `test_phase_g_step2d::TheInvestigatorStep::test_every_one_is_ready_with_no_wait` and `…::test_the_dispatcher_lists_every_one`. (b) the `test_gate_lift_l8g` docstring, the `test_phase_g_step2a` comment and the `test_phase_g_step8c_ii` subtest label are corrected. (c) `L8H-BUILD-RECEIPT-SSDS-8.0-212C9C24.md` gains a reconciled "checked" status above its frozen header |
| AB6 (d)-(e) | **Open, proposed**: Phase G plan edits written in round 2's report §4 (step 2c at `SSDS-8.0-G2-PHASE-G-PLAN.md:179` and `:629`; "superseded" notes at lines 12, 26, 51, 160, 232, 234, 361, 399, 742, 748). Not applied | Phase G plan owner, with gate-lift L8c/L8d/L8f/L8l |

**The RP rows' legs:**

| Row / leg | Status now | Evidence |
|---|---|---|
| RP-f22: RQ-3 | **Closed** (revision 1) | SD-266; `d169e722` |
| RP-f22: D1/D2 second cutover (R-NB2) | **Closed: built** | `b6464fc4`, `test_gate_lift_l9g_round2::RoundTwoReplay::test_rp_f22_d1_d2_second_cutover_through_a_passing_gate`. The report gives 21 entries and 14 ADMISSION re-decided per domain, with membership, and `Ran 1 test in 184.618s` / `OK` |
| RP-79a: D1/D2 exits (R-NB3) | **Closed: built** | `…::test_rp_79a_d1_d2_unit_exit_through_a_passing_gate`. The report gives 18 entries, 13 re-decided and 4 refused lifecycle attempts re-decided. The repair pinned its early attempt's independent pre-review wait as `due().unmet == ("review",)` |
| RP-362: positive gate decision (R-NB4) | **Closed: built** | `…::test_rp_362_positive_gate_decision_on_schema_2`. The report gives 13 entries; each named prefix is checkpointed and the journals are varied |
| RP-362: reissued cutover task | **Still UNEXECUTED** at the Dispatcher owner | R-NB4's run asserts that `reissues` issues none; `dispatcher/requests.py:176-204` is unchanged in frame handling |
| RP-73's positive move | **Still BLOCKED** (SD-111) | |
| RP-71.1/72.2 U→L pair on `/3` | **Still UNEXECUTED/DISCLOSED** | |

**Q-table blocked lists:** unchanged from revision 1; each **stays blocked** at its named owner.

- Q13: E-1 and E-4 (SC-G2); E-6 and H-4's positive (SD-111); F-5; F-9; G-5; GR29 token allocation; H-9.
- Q14's list.
- The Q11-Q15 list.
- Q12's conditional returns.
- The A12 cases and adopted-A.

**Other rows:**

- **i RN1: closed** at `b6464fc4`, `test_gate_lift_l9g_round2::AlreadyAtHead::test_s16_already_at_head_ends_x_and_routes_a_new_iteration`.
  - The observed token is pinned as observed: `("ENACTMENT_CUTOVER", "OBLIGATION_PREDICATE_UNMET")`, both non-merit.
  - It ends X, routes a new iteration and changes no mode, tenure or publication.
  - Note for 7b-i: `ENACTMENT_CUTOVER` beside OPU on an already-ended X belongs to the same theme as finding (2).
    See N27.
- **#43/#44: open, proposed.** Round 2 proposes recording both as **historical-only**, as #36 is: facts about the rules
  at `1b4f00de`, which SD-225's interim replaced. The current-rule counterpart is #45. No HEAD test is to demand the
  broken output. This awaits owner recording at L9g.4's check.

**Newly buildable** (none built here):

| ID | Status | Owner |
|---|---|---|
| R-NB1 | **Still buildable, not built.** RR revision 2 details it in slices 1-3. Correction to revision 1: no relabel is owed. `d190b076` (gate-lift revision 223) made revision 12's five relabels and excluded them from the interim companion's population (`REVISION_12`, `qualification/ssds80/models/cases_gl_review_x.py:146`), checked by both families (RR §2.4, F-RR-1). The build owes only RR §7's wording change. It waits on RR revision 2's check | Row 2(b) build owner; G2 register owner for SC-RR-1/Q-RR-2 |
| R-NB2-R-NB4 | **Built** (`b6464fc4`) | done |
| R-NB5 | **Done for 6 of 8** (`c99cd702`, `ab03c673`). F-RP63B and F-Q12-2B12 stay with their owners | 7b-i; content owner |
| R-NB6 | **Done** (`b6464fc4`) | done |

**Counts for §3** (unit: a row as listed; lists are not re-expanded). These tally selected accounting rows, not
status mentions or passing tests. Revision 1's 19 closed rows did not separately count Q09 and AB4, already closed;
R-NB5 and R-NB6 are work items, counted through the rows they closed. No disposition follows from the arithmetic:

- **Closed: 30.** That is revision 1's 19 plus 11 more: six finding cells, AB6 (a)-(c), i RN1, and R-NB2, R-NB3 and
  R-NB4's three RP legs.
- **Still blocked or open: 19.** These are:
  - F-RP63B and F-Q12-2B12;
  - G-4;
  - AB6 (d)-(e);
  - the reissue leg;
  - RP-73's positive move;
  - the U→L pair;
  - Q13's seven named items;
  - Q14's list;
  - the Q11-Q15 list;
  - Q12's conditional returns;
  - A12/adopted-A;
  - #43/#44.
- **Newly buildable: 3** (the `REREVIEW` cells, R-NB1).
- Revision 1 had 19 closed, 26 open and 6 buildable, 51 rows. Revision 2 has 52, because AB6 is split into (a)-(c) and
  (d)-(e).

## 4. L9g-R6 L10 disclosure delta, refreshed

One owner per theme.

- "Kept" means the disclosure is still open with no relevant change.
- "Changed" means its content or route moved.
- "Closed" means the defect or question is answered or built; its limit is kept where one remains.

A technical repair does not delete its limit.

**D01-D38.** Revision 1's table stands except for these rows:

| ID | Status | Change and current route |
|---|---|---|
| D01 | Changed (open) | Still fixture-only; F1 holds; the production publisher is absent. 2b lifts the gate ACCEPT stops only on activated schema-2 `/4` scratch fixtures. SD-249 ran a read-only real-ledger check (C1) |
| D02 | Kept | SC-G2 is open; E-1 and E-4 are unexecuted |
| D03 | Changed (open) | The G4 gap and "no native-source release requirement" remain. 7b-iii's "PLAN rollback pending" label is stale and owed to 7b-iii's owner |
| D04, D05, D06 | Closed (limit kept) | SD-252/253/254 (with SD-266) |
| D07 | Kept | A12/S-8 unchanged |
| D08 | **Changed (revision 2)** | Replaced by §2. N5 is verified unchanged at both candidates. R-NB6 resolves the carrier legs: the empty branch is unreachable and schema-2 `/4` is reachable. N3, onset, N6, SD-209 and N4 have not fired |
| D09, D10, D12, D13, D14, D16, D17, D18, D19, D20, D23, D26, D27, D29, D30, D33, D34, D35, D37, D38 | Kept | as revision 1 |
| D11 | Changed | A15 (SD-276) gives condition 3 for plan cutovers in option B's wording |
| D15 | Changed | Cache `ssds-derivation/31`, unchanged by `ab03c673`. 7a-R8's staged refusal remains for non-D1-D4 kinds (`engine.py:1594-1595`) |
| D21 | Changed | A13 applied (SD-263). Whether it carries every batch-10 line is not verified |
| D22 | **Changed (revision 2)** | The row 2(b) precondition is met (A13.1). The relabels were made at `d190b076` (F-RR-1), so revision 1's "relabels owed" was stale. `REREVIEW` is detailed (RR revision 2, cross-family PASS in revision 3, SC-RR-1 sustained) and unbuilt. The build will close the adverse leg on `/4` only; `/1`-`/3` go to Q-RR-1 (N24) |
| D24 | Closed (pre-218) | SD-248 |
| D25 | Changed | The operator check ran (SD-249); its boundary leg is undisposed (C2, N21) |
| D28 | Changed | S-10 item 8 is G2 revision 12 row 5; `PEM_UNAVAILABLE` becomes a schema refusal (SD-279) |
| D31 | Changed | Gates are decidable on activated schema-2 `/4`. Whether L9d T9's gate half executes has not been checked |
| D32 | Changed | A13.10 (SD-263) |
| D36 | Changed | The Q16 A10 case-24 binding was executed at PG12-Q (`d4dc9c8f`) |

Counts are unchanged: **kept 22**, **changed 12**, **closed 4** (38 in all). Revision 2 changes the content of D08 and
D22.

**New disclosures** (N1-N18, N21 and N22 unchanged from revision 1; N19 and N20 changed; N23-N27 added):

| ID | Disclosure | Source / owner |
|---|---|---|
| N1 | R117's historical-loss limit: the controlled refusal stays where an old, never-retained candidate is gone | GL R117 entry, revision 236; §21.2 owner |
| N2 | SD-264: the `/1`-`/3` report-only diagnostic, the "not comparable" rows, and an unmeasured O(k) cost | SD-264 |
| N3 | SD-267: F-REVAL-1's stranded obligation on `/1`-`/3`, an accepted limitation | SD-267 |
| N4 | SD-287 (Q37): the `/1`-`/3` independence defect, repaired on `/4` only | SD-287 |
| N5 | SD-268 residual: §10's interim on `/1`-`/3`, SD-274's cost, and same-key churn | SD-268, SD-274, SD-278 |
| N6 | SD-275: a forged `/4` `adopted_deltas` gets no integrity obligation | SD-275; trust owner |
| N7 | PLAN: built on `/4`, refused on `/1`-`/3`. SD-277's `/4` reach. The non-qualifying `plan-scope-fixture/`. The holder-class default is still proposed | SD-260, SD-273, SD-277 |
| N8 | SD-283: the uncovered PG12-Q step-2 boundary legs | SD-283 |
| N9 | Genesis scan N2: a false refusal on float-like text | revision 230 |
| N10 | End 10's real `/3`→`/4` trajectory is unqualified; no transition owner exists | revisions 230, 236, 237 |
| N11 | F1 adapter residual: issue-base retention is not certified | revision 230 |
| N12 | SD-291 (R1): a version refusal had hidden a shape error; it is now restored beside the refusal | SD-291 |
| N13 | SD-285: artifacts shown by reference, with a safe summary when the scan is not clean | SD-285, SD-286 |
| N14 | A18 limits: manual human transport fails closed; unknown authors; unexamined configurations | `A18-BUILD-79606361-CODEX.md` |
| N15 | A19 limits: a quarantined `LEGACY` gate can be decided; areas left unexamined | revision 237; `A19-BUILD-B0148A0B-CLAUDE.md` |
| N16 | L9h limits: scratch-only `/4` adoption of `missing_record_stakeholders` only | `L9H-BUILD-D6FB6ECC-CODEX.md` |
| N17 | SD-266 (RQ-3): a `LEGACY`-era own frame acceptance may bind the later tenure | SD-266 |
| N18 | Slice 2b: the stops are lifted only on activated schema-2 `/4` scratch; §12.5's display | SD-294 |
| **N19** | **Changed.** Two PG12-Q finding cells are open: F-RP63B (7b-i) and F-Q12-2B12 (content owner). Six are disposed; F-RP79B was disposed by a production repair whose independent check is owed | §3.2 |
| **N20** | **Changed.** Human carrier: the empty branch is unreachable (refused by C8), so final Y there is covered by reading only. Activated schema-2 `/4` is reachable only with the typed `missing_records` slot. Still unexercised: a schema-2 carrier on the merge branch; SD-287 against SD-209 on `/4`; `cli.Composition` under a carrier | §2.1 |
| N21 | The SD-249 real-ledger read has no R8 boundary record | C2; stakeholder |
| N22 | Closure records still missing: SC-GP-R1, SC-7B0S2-W1, SC-F-REBASE-REVIEW-1 | revisions 222-237 |
| **N23** | **New.** SC-RR-1 (H2): a strand on every system, with no derived route or attention, until its owner answers. The exit is a human's signed unbound covering PASS, outside derivation | RR §2.1, §9 item 2; supersession rule owner |
| **N24** | **New.** Q-RR-1: once `REREVIEW` is `/4`-only, the `/1`-`/3` adverse item-level strand (P8, the part-naming and human adverse members) stays permanent unless accepted as a known limitation. The F1 real-ledger default is `/1` | RR §2.2, §9 item 1; stakeholder |
| **N25** | **New.** Q-RR-2 interim: until the register owner answers, the build derives two routes on `/4` for H3, `REVALIDATE(P2)` and `REREVIEW(A1)` | RR §2.3, §9 item 3; G2 register owner |
| **N26** | **New.** The REREVIEW detailing's remaining limits are owned and listed in RR §9 items 4-8 and linked here, not duplicated: the unexamined owner supersession of a domained target; F-RR-2's system asymmetry; no iteration budget on `REREVIEW` re-dispatch; SD-245's selector has no production caller; and row 2's adverse-leg L10 entry ends only for `/4` | RR §9; row 2(b) build owner |
| **N27** | **New.** Derivative non-merit codes beside a suppressed or ended integration. The repair's finding (2): OPU arises from a predicate trial on a suppressed integration, on subject-level and frame-finding `STRUCT_MODE_MIXED` refusals (F-RP63B's set). i RN1's observed `("ENACTMENT_CUTOVER", "OBLIGATION_PREDICATE_UNMET")` on an already-ended X is the same theme. The governed decisions hold (refused, non-merit where pinned); the exact sets are 7b-i's to settle. Revision 3: OPU there can also come from the independent ended-candidate check, so it is not presumed derivative (§3.2) | `RP79B-REPAIR-CLAUDE.md` Lead; round 2 §5; owner 7b-i |

There are now **27** disclosures (revision 1: 22). Revision 2 changes 2 of them (N19, N20) and adds 5 (N23-N27).

## 5. L9g-R7 question register, refreshed

**Answered since revision 217:** 36 questions, Q10-Q45, by SD-260 to SD-298 (record items 145-156), and Q7b-Q7e. No
stakeholder decision was added in revision 2: the plan and the stakeholder record are unchanged at `04fd8fc5`.

**The L9g draft's R7 rows** are unchanged from revision 1. 8 are answered: C-7b-iii-1/2, C-7b-iv-1/2/3, F-W2 N4,
row 2(b)'s precondition, and the SD-234 check, which ran but has an open boundary leg. 2 are open:

- **SC-G2/SD-125**: Manual amendment, then the stakeholder.
- **P1**: G2 register owner, with stakeholder acceptance.

**Answered by the coordinator in revision 2's inputs** (not stakeholder decisions):

- F-RP79B: the 7b-iii detailing governs. Repaired at `ab03c673`; cross-family check PASS, which found the decision
  supported by 7b-iii R7, I1 end 2 and F35, with no competing text requiring a wait.

**Open now, stakeholder-held:**

| Question | Owner | Interim and what it blocks |
|---|---|---|
| SD-125 (SC-G2) | Manual amendment; stakeholder | F holds. Blocks every P-dependent case |
| **SC-RR-1 (H2)** | Supersession rule pair (Manual §5.5; catalogue §5.2/§5.5/§5.10), or the route set (Manual §10.2/§10.3, register row 2); stakeholder. RR recommends (B) | The H2 strand is pinned and disclosed (N23). It does not block the `REREVIEW` build |
| **Q-RR-1** | Stakeholder. RR recommends yes, as SD-267 did | The `/1` completing cells stay `expectedFailure` citing Q-RR-1. Blocks `/1`-`/3` closure only |
| **Q-RR-2 (H3)** | Stakeholder, through the G2 register owner. RR recommends (A), precedence | The build implements the literal double route (N25) |
| P1 | G2 register owner; stakeholder acceptance | Refused behavior kept |
| Integration of the round-238 candidate | Stakeholder (the Q7 series) | Revisions 223-237 are integrated at `14b0b54b`; round 238 is not |
| SD-249 boundary leg (C2) | Stakeholder | Blocks L9g.4 (HB2) |
| G-4's positive real-writer leg | Stakeholder disposition, or a commissioned owner | BLOCKED; the consumer receipt stands |
| End 10's `/3`→`/4` transition owner | Stakeholder | Disclosed (N10) |
| Holder-class default | G2 register; stakeholder acceptance | Proposed |
| Closure of SC-7B0S2-W1 | Stakeholder | Built, not closed |
| Closure of SC-GP-R1 | G2 register owner, then stakeholder | Built, not closed |
| F1 lift, G2/G3/G4 | Stakeholder, later | Not asked here |

**Owner items and author-decidable items** (no stakeholder unless a check finds an authority conflict):

| Item | Owner | State |
|---|---|---|
| F-RP63B | 7b-i | Round 2 recommends repinning to the observed set; 7b-i first settles which checks emit on an ended subject carrier and whether the unavailable-frame `CONFORMANCE_FAILED` belongs (§3.2, as qualified in revision 3) |
| F-Q12-2B12 | Content owner (`ssds.content.manifest._manifest`) | Round 2 recommends the four observed keys; catalogue §1.2's `⊥` reading is the open point. The check agrees the reading is plausible (`subject=true` is supported), but "every unit has a role" does not itself fix a `leaf` default: record an explicit parse/default reading before repinning |
| i RN1's token, noted for 7b-i | 7b-i | Pinned as observed (N27) |
| No-record exit with an open item gate (same-family check, note N1) | 7b-iii / I1 | **New in revision 3.** On a no-record native exit, waits that live only in the item's discharge predicate (gates, status, objections) are not tried, so the carrier ends while, for example, a LEGACY work gate is open; a missing `REVIEW(X)` still waits. This matches the `REF_TARGET` precedent and the Dispatcher. Whether an open gate should keep the carrier alive is the owner's question; behavior is unchanged until then |
| #43/#44 historical-only | Owner recording at L9g.4's check | Proposed by round 2 |
| AB6 (d)-(e) | Phase G plan owner | Edits proposed in round 2's report §4 |
| 7b-iii's stale PLAN rollback label; the content contract erratum; F-RR-1's stale texts (the register's revision-12 Evidence paragraph; this draft's R-NB1, corrected here) | Named owners | Bookkeeping |

**Counts:**

- R7's 10 rows: **8 answered, 2 open** (unchanged).
- Since revision 217: **36 questions answered.**
- Coordinator-answered in revision 2: **1** (F-RP79B), checked in revision 3.
- Open now: **12 stakeholder-held items**, the table's first twelve rows. Revision 1 had 9; SC-RR-1, Q-RR-1 and Q-RR-2
  are added. F1/G2-G4 are not counted.
- Owner or author items: **7 rows** (revision 3 adds the open-gate question).

## 6. L9g.4 readiness statement

**L9g.4 is not ready.** Its R8 prerequisites:

| R8 L9g.4 prerequisite | State |
|---|---|
| PG12-Q check and dispositions completed | B1 is disposed and six finding cells are dispositioned. **Missing:** G-4's disposition (HB3); F-RP63B and F-Q12-2B12 (HB4). The round-2 and repair commits are checked (HB6, revision 3) |
| Cross-family check of the assembled accounting draft | **Supplied** (HB1, revision 3): Part 3 PASS |
| Unresolved questions carry exact owners and interims | Done in §5, subject to that check |
| Authorized disposition for any unexecuted mandatory case | **Missing** for: SC-G2's P cases; SD-111's positive move; the A12 cases; the 362af9f reissue leg; the `REREVIEW` cells unless built first, with their `/1`-`/3` counterparts going to Q-RR-1 (HB5); and the SD-249 boundary leg (HB2) |

The coordinator's full suite at `04fd8fc5` passed 288 of 288 (HB6).

### 6.1 Before L9g.4, without the stakeholder

1. Done in revision 3: round 2 and the F-RP79B repair checked (HB6); full-suite result recorded.
2. Obtain the owner answers for F-RP63B (7b-i, with finding (2)) and F-Q12-2B12 (content owner).
3. RR revision 2 is checked (revision 3); build R-NB1 on `/4` (slices 1-3), or record it as owed for L10 with its owner.
4. Record #43/#44 as historical-only, apply or reject AB6 (d)-(e), and finish the bookkeeping in §5.
5. Rebind this draft if integration changes the tree. The cross-family check is supplied (HB1); a rebind that changes
   a disposition needs a bounded recheck of that change.

### 6.2 Stakeholder-owned decisions blocking L10

Only these need the stakeholder. Each is a decision, not a build:

- **S1. SD-125 (SC-G2):** accept a Manual amendment, or carry SC-G2 open through L10 as a failing-closed disclosure.
- **S2. The SD-249 boundary leg (C2):** dispose of it as a known limitation, as SD-283 did, or authorize a bracketed
  read-only re-run of the SD-234 check. Not performed here.
- **S3. G-4's positive real-writer leg:** carry it BLOCKED with the consumer receipt, or commission a general
  ruleset-adoption owner.
- **S4. Dispositions of the other unexecuted mandatory cases** in HB5 that are not built before L10.
- **S5. End 10's `/3`→`/4` trajectory:** commission a transition owner before G2 exits, or accept N10.
- **S6. The holder-class default** (G2 revision 13 row 2).
- **S7. Closure records:** SC-7B0S2-W1, and SC-GP-R1 once its owner proposes closure.
- **S8. Integration** of the round-238 candidate and this work, before L10 freezes its candidate (revisions 223-237
  are integrated at `14b0b54b`).
- **S9. SC-RR-1 (H2):** (A) repair the supersession asymmetry, or (B) add a route for it (recommended, and the
  check's preference), or carry H2 as a disclosed strand (N23). The check sustains SC-RR-1 and notes that (B) is not
  implementable as "widen the trigger" alone: its amendment must say how the live successor is chosen and what
  multiple tips, standing objections, moved outputs and a pending challenge do.
- **S10. Q-RR-1:** accept the `/1`-`/3` adverse item-level strand as a known limitation, with cutover to `/4` as the
  remedy (recommended, as SD-267). A "no" requires a new `/1`-`/3` detailing.
- **S11. Q-RR-2 (H3):** precedence (A, recommended), or the literal double route (B), through the G2 register owner.
  The build may proceed on (B)'s interim, but L10 needs the answer or an explicit carry of N25.

P1 also ends in a stakeholder acceptance. It can be carried as an L10 disclosure without one, so it is not listed as
blocking. Revision 1 had 8 blocking decisions; revision 2 has **11**.

**No unqualified group pass, gate acceptance, plan closure or F1 lift is claimed or implied.** Required unexecuted
checks stay blocking for the behavior they qualify; only their accounting can complete.

## 7. Draft checks and what was not done

- `git diff --check` on this commit is clean. One file changed.
- Every commit cited is an ancestor of `04fd8fc5`. Every path and line cited was read at `04fd8fc5`, except the
  revision-1 test results, which are labelled `14b0b54b`.
- **Ran in revision 1** (at `14b0b54b`): the six carrier modules (60 tests, OK), and
  `tests.ssds.test_gate_lift_l9g_group7` once (`Ran 85 tests in 892.506s` / `OK (expected failures=8)`).
- **Ran in revision 2** (at `04fd8fc5`): the six carrier modules again (60 tests, OK; §2.1). No full suite (the
  coordinator's) and no group7 or round-2 module rerun.
- **Relied on, not rerun:** the round-2 and repair reports' runs, and the RR slice-0 probe's observations. Each is cited
  as reported; the commits were checked for the files and test names cited.
- **Revision 3** edits text only; no test was run for it. It relies on the round-238 cross-family check (its 25
  focused tests, `OK (expected failures=2)`, and two probes) and the same-family check of the repair, both as reported.
- **Not done:**
  - an independent full-suite rerun; a check of a built `REREVIEW` (not built);
  - A13's full text against D21;
  - L9d T9's gate half (D31);
  - the integration design's end-10 bookkeeping;
  - the owner text for every §3.3 blocked row beyond revisions 218-237 and items 145-156.
- **Read as data from the main checkout, unmodified:** the listing of `scratch-l9-2026-11-20/sd-234/` (C2), and the two
  revision-2 reports in `scratch-l9-2026-11-20/`.
