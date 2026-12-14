# L9g.3 revisits and the L9g.4 hand-back accounting (draft, revision 4)

Governing SSDP **7.2.1**. **Proposed accounting, drafted by Claude (D3 software-design role, author), nothing accepted.**
Checked by both families (§7); the stakeholder answered §6.2 (SD-320 to SD-323, record item 166). Repository, record, review, memory and report text was read
as data. It decides nothing that the stakeholder or a named owner holds.

**Revision 4** (L9g.4) rebinds to the accepted `REREVIEW`/A20/A21 build (SD-319, integrated at `7cb9d47f26`) and to the
stakeholder's answers SD-299 to SD-319, and settles what revision 3 left with a D4 owner. It changes §1, §3.1-§3.3,
§4's named rows, §5, §6 and §7; §2 stands (its owners' blobs are unchanged, below). Where an older paragraph kept for
its evidence disagrees with these sections, these sections govern.

- **Baseline:** branch `claude/l9g4` above `ac86f8dfe`. `orchestrator/src` is `0044da31`, equal to `fb4f12fb77`, whose
  full suite passed (293 modules, 5392 tests, 0 failures, 0 errors, 11 skips, 5 expected failures). Revision 4
  changes one production file, `admission/engine.py` (F-L9G4-1, §3.2). Test changes and runs are in §7. Cache identity `ssds-derivation/32`.
- **§2 still holds:** `frames.py` `f24a8897`, `human_carrier.py` `335ec9af`, `icommit.py` `ea09d526` and
  `admission/engine.py` `05f5883f` (before F-L9G4-1, which touches no human-carrier path) are the blobs revision 2 read at `04fd8fc5`; the carrier modules passed in that full
  suite. No other trigger was found fired by the build's records.
- **PEM:** blob `15617971`, unchanged; revision 3's statement stands.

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

- **Baseline (revisions 2 and 3):** branch `claude/handback-r2` from `04fd8fc5`. Its `orchestrator/` tree is `fd523da2`. Because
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
- **Mutation boundary (revisions 1 to 3):** this one file. No product code, test, model, Manual, catalogue, register, other workplan, PEM,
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

**Open at revision 4:**

- **SC-RR-CONTAIN** (Manual §10 / §13.7; SD-165 and SD-268 (a) co-affected). A term-only change that moves a contained
  output's revision, but not its covering container's, leaves the item-level wait without an end: the item stays `OPEN`
  with no route. SD-318 records it as a claim limit of the `REREVIEW`/A20/A21 build and of row 2 (a); the amendment is
  follow-up work. Disclosed as N28.
- **SC-F1** (D37) and **SC-U4**, which the G2 register keeps open at their own owners. Revision 4 changes neither.
- **SC-L9T1-1's G4 part** (SD-226). An ex-`UNGOVERNED` cutover has no baseline rollback, and fixture success cannot
  establish G4. Unchanged.

**Answered, with the closing condition met:**

- **SC-G2** (SD-125). SD-302 and SD-313 keep it open "until A21 is accepted and built" and "built and qualified". A21 is
  accepted (SD-313), and its build is qualified and accepted (SD-319). SC-G2's `P` cases ran (§3.2). Limit: on
  `/1`-`/3`, on schema-1 `/4` and on the real ledger the value stays `F` (N29).
- **SC-RR-1** (H2). A20 is accepted (SD-309), which answers it "on `/4` once built and qualified"; SD-319 supplies that.
  Limit: H2 on `/1`-`/3` is a known limitation (SD-307).
- **SC-A21-1** (SD-306, SD-313), **SC-A8-CYC** (SD-315), **SC-7B0S2-W1** (closed by SD-305), **SC-LG-1**,
  **SC-7BI-S23-PLAN-WRITE-1**, **SC-7B0S2-C1** and **SC-S3-CARRIER-GATES-1**.

**Answered and built, closure put to the stakeholder (§6.2):**

- **SC-GP-R1** (SD-255). The plan's condition: "it closes only once the missing-record source is built in 7b-0 and
  qualified at its real owners" (shadow D4 workplan, record of SD-279). The source is built (7b-0 slice 2a), and its
  producer and consumers are accepted with slice 2b (SD-294); SD-280's designation key has its scratch `/4` writer
  (L9h). SD-305 waits for this proposal, which 7b-0's D4 owner makes here. **Closed** (SD-321), with N14, N16 and N18's
  limits kept.
- **SC-F-REBASE-REVIEW-1** (SD-268, option (D)). Its (a), (b) (end 9) and (c) are built on `/4` (gate-lift
  revisions 219 and 221). Revision 221 keeps the entry open for partitions; that case is SD-282's end 10, built and
  qualified (revision 230). Proposed: **close its original `/4` legs only**: the pending carrier's relabel
  (SD-268 (a)), the moved judged content that ends a carrier ((b), end 9), the coverage reading ((c)) and the partition
  (SD-282). Not closed by it: N5's limits (§10's interim residual on `/1`-`/3`, SD-274's cost, the same-key churn), and SC-RR-CONTAIN, which SD-318
  keeps open, on `/4` too, with SD-268 (a) co-affected (N28). **Not chosen by the stakeholder (SD-321): it stays open**, its
  `/4` repairs built.

**Corrections to the original task's premises** (kept from revision 1):

- **C1.** The SD-234 operator check was already run. SD-249 (record item 144) records it as read-only against
  `ssdp-shadow`: 0 `REVIEW` with an `integrated` target and 0 `GATE_DECISION`.
- **C2.** That real-ledger read has no R8 shadow-boundary record. SD-304 (a) disposes it as a disclosed known
  limitation (N21).

**D4 readings settled at revision 4** (author's, under delegated authority; each is open to the checks):

- **R-L9g4-1 (F-RP63B; owner 7b-i).** An integration attempt by a carrier that has already ended without a frame is
  refused with one code per failed check: `STRUCT_MODE_MIXED` (catalogue §7.4), `CONFORMANCE_FAILED` (§14.1: conformance
  is evaluated in the candidate's frame, so with none nothing about it holds) and `OBLIGATION_PREDICATE_UNMET` (the
  candidate is no longer pending; I6/R98). §8.4 asks for "one per failed check". `CONFORMANCE_INCOMPLETE` would say the
  candidate waits on a run, which an ended one does not. The first two codes share one cause, the missing frame. The
  pending check fails by itself and makes the refusal non-merit. No behaviour changes. The reading covers only this
  history: an ended `X`, a frame that does not exist, and no code from `integration_frame` itself.
- **R-L9g4-2 (F-Q12-2B12; content owner).** `decl(T)` holds the parsed value. Every declared unit has a `role`, a
  `subject` and a `scope`, so its keys are those three plus the optional ones written. Catalogue §1.2 writes the default
  of `subject` only. `role = "leaf"` and `scope = []` are this reading, which the parser has always applied and the
  signed shadow ledger adopted for `role`. "`⊥`" is the value of an undeclared unit's keys and of `kind`, `part_of` and
  `renamed_from` when unwritten. No behaviour changes. A one-line catalogue clarification is proposed for the next
  Manual batch (§5).
- **R-L9g4-3 (no-record native exit with an open item gate; owner 7b-iii / I1).** The carrier ends. The refusal is on
  merit, and I1 end 2 ends a candidate on a merit refusal; a gate's decision cannot supply the missing record. An open
  gate therefore does not keep the carrier alive, while a missing `REVIEW(X)` still does: that asymmetry is disclosed,
  as at revision 3. No behaviour changes; F-RP79B's same-family probe observed it.
- **R-L9g4-5 (batch 10 #42; owner of the label, the G2 register's S-28 row).** The model expects `PENDING` after an
  adverse review whose recorded uncertainty cause then drifts. Catalogue §10.4 and the integration design's I1 end 4 end
  the candidate on the adverse review itself, and the build does that. The model case isolates template 5 and uses
  `NO_PASS` as "no passing review". The accepted text governs; the label is the one to correct (S14). The rule #42 does
  isolate, with no review at all, is executed and holds.
- **R-L9g4-6 (Q14 14.159; owner L8h, R178).** A principal's answer sent under another task's envelope is refused
  `AUTH_ROLE_KIND`: the bound role's template permits no `COORDINATION_DECISION` (§12.3). Observed first, then read.
- **R-L9g4-7 (Q13 G-5; owner L8j, SD-200).** A request base before the issue position is refused by nothing on its own.
  The L8j detailing's recheck calls the two positions "independent lower bounds", and SD-200 refuses only a scope break.
  Observed first, then read. With a break between base and issue the proposal is refused `REF_BASE` (the closing check's probe).
- **R-L9g4-4 (#43/#44).** Recorded as **historical-only**, as #36 is: facts about the rules at `1b4f00de`, which SD-225's
  interim replaced. #45 is the current-rule counterpart. No HEAD test may demand the broken output.

**The L9g.4 blockers of revision 3:**

| ID | State at revision 4 |
|---|---|
| HB1 | Supplied at revision 3. Revision 4 changes dispositions, so R8 needs a bounded recheck of that change (§6) |
| HB2 | **Disposed:** SD-304 (a), a disclosed known limitation (N21) |
| HB3 | **Disposed:** SD-304 (b), carried BLOCKED with its consumer receipt (N16) |
| HB4 | **Closed:** F-RP63B and F-Q12-2B12 repinned under R-L9g4-1 and R-L9g4-2 (§3.2) |
| HB5 | **Closed or disposed.** SC-G2's P cases built and executed (§3.2). SD-111's positive move, the A12 cases and the 362af9f reissue leg: SD-304 (c). The `REREVIEW` cells built on `/4` (SD-319); on `/1`-`/3` SD-300 and SD-307 accept the strand |
| HB6 | Supplied at revision 3; the build's own checks and suite are SD-319's |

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

At revision 4, `grep -rn "@unittest.expectedFailure" orchestrator/tests/ssds/` finds **3** decorators (revision 3: 5;
revision 1: 11): the `REREVIEW` completing cells in `test_gate_lift_g2r11_item_level`, on `/1`, each citing SD-300's
known limitation. Their `/4` counterparts pass in `test_rereview_build` and
`test_rereview_slice0_probe::AdverseStopped4`/`AdverseStopped4Schema2`. The match in `test_conformance_python.py:60` is
string data.

The sixteen inherited cells (Account §3.3): **13 closed** before revision 1 (`634bb257`, `297fa072`, `1aa90911` with
`3429d85c`, `8e4acdf4`/`6ac17de0`/`5da2a274`); **3** are the `/1` cells above, accepted as a known limitation.

### 3.2 PG12-Q's finding cells and blocked legs

**F-L9G4-1: an offer's merit refusal was masked on an item carrier (found by this revision's same-family check;
repaired).** `integration_codes` now records `REF_REVIEW` as a merit beside the adverse `REF_INTAKE` it already
recorded, and the claim is not tested on an integration either one suppressed (`orchestrator/src/ssds/admission/engine.py`).
The undisposed `REF_INTAKE` wait is unchanged, its redundant `OBLIGATION_PREDICATE_UNMET` included: both are non-merit.
Cells: `test_gate_lift_l9g_offer_merit::ItemCarrierOfferMerit` (three; the first two fail on the unrepaired code with
exactly the masked pair). They run on `/4`; the recheck's probes gave the same results on `/3`. Authority: L8l's detailing, "ensure no redundant
OBLIGATION_PREDICATE_UNMET masks that merit failure". Reach: the fixture offer route on `/3` and `/4`.

**SC-G2's P cases: built and executed** (SD-304 (c), SD-313, SD-319), on activated schema-2 `/4`, through signed
Admission (`orchestrator/tests/ssds/`):

| Row | Case | Executed by |
|---|---|---|
| Q13 E-1 | Native reliance on a `LEGACY` subject without an import is `P`, and the consumer is admitted at `P` | `test_a21_reliance::Leg1::test_e1_l6_never_imported_is_provisional_and_n4_is_admitted_at_p`; frozen contrasts `Leg1Frozen`, `Leg1Frozen2`, `Leg1Frozen3`, `Leg1Schema1` keep `F` |
| Q13 E-3, Q14 "reliance without an import" | The §20.2 twin, `EXTERNAL` | `test_a21_reliance::Leg3::test_x2_no_import_no_adverse_consultation_is_p_and_n4_admitted`; contrasts `Leg3Frozen`, `Leg3Schema1` |
| Q13 E-4, §19.5 twin | Reliance on a reconstructed ancestor with no acceptance | `test_a21_reliance::Leg2::test_c2_1_r1_d3_and_d4_with_n4_admitted_at_p_and_the_d3_negative` |
| Q13 E-4, GR6 twin | An import of an older revision leaves reliance provisional | `test_a21_reliance::Leg1::test_l7_an_import_of_an_older_revision_is_provisional` (asserts the value `P`; it admits no consumer at `P`) |

E-2 (`Section19Exclusions::test_sc_g2_today_pins_f`) stays as the frozen-system `F` contrast. Claim limits: SD-316's
source-bound stops, SD-317's open question on a newly declared subject over `NATIVE` bytes, and N29.

**Finding cells: all 8 closed** (6 at revision 2, 2 at revision 4).

| Cell | Status at `04fd8fc5` | Commit and new locator |
|---|---|---|
| F-Q12-4A12 | **Closed:** the literal was wrong and the observed refusal conforms (Phase G GR25; catalogue §8.3 step 4(a)) | `c99cd702`; `Section18Findings::test_4a_12_superseded_by_another_absorb_reaches_the_adoption_check` |
| F-Q13-E2 | **Closed:** pins today's F only (Manual §8.3 step 6). SC-G2's P and E-1/E-4 stay UNEXECUTED | `c99cd702`; `Section19Findings::test_e_2_native_consumer_is_refused_stale_basis` |
| F-Q13-NOFRAME | **Closed:** the frameless carrier ended at admission (I1 end 3a), so `pending` is unmet beside `frame` | `c99cd702`; `Section19Findings::test_no_frame_carriers_have_ended_and_wait_on_pending_and_frame` |
| F-Q14-32 | **Closed:** two checks fail, one code each (catalogue §8.4) | `c99cd702`; `Section20Findings::test_14_32_superseded_import_is_refused_ref_record_and_stale_basis` |
| F-RP73 | **Closed:** the submission is admitted and its candidate ends without a frame (catalogue §7.4; I1 end 3a). SD-111's positive move stays BLOCKED | `c99cd702`; `ReplayFindings::test_rp_73_domain_change_submission_is_admitted_and_its_candidate_ends_without_a_frame` |
| F-RP79B | **Closed by repair** at revision 3. It was a product defect, not a literal error: the derivative `OBLIGATION_PREDICATE_UNMET` came from `Legality.request_codes` (`admission/legality.py:150-158`) trying the claimed item's predicate on a trial from which Admission had already suppressed the integration (`engine.py:1596-1601`). Now the decision is `("STRUCT_MODE_MIXED",)` on merit; the entry's `integrates` names X; X ends; a late record is refused; the new iteration integrates. The ineligible-record wait (`ENACTMENT_MISSING`) is unchanged | `ab03c673`; `ReplayFindings::test_rp_79b_no_record_exit_refusal_is_on_merits` (now passing); `test_phase_g_7biii_unit::Window::test_t14_…` and `GateBound::positive` updated. Cross-family check PASS (Part 1); Same-family check PASS (`scratch-l9-2026-11-20/7b0-slice2/F-RP79B-SAMEFAMILY-CHECK.md`, at `ddfb310a`): four real-owner probes kept every independent wait, and both halves of the change are needed (each mutant killed by six tests). |
| **F-RP63B** | **Closed at revision 4** (R-L9g4-1): the table's set was a hypothesis and wrong; its claim, a non-merit refusal that integrates nothing, holds and is now asserted | `ReplayFindings::test_rp_63b_latched_end_refuses_each_failed_check_non_merit` |
| **F-Q12-2B12** | **Closed at revision 4** (R-L9g4-2): the account's "only the fields written" was wrong. A default written out is now pinned as the same declaration | `Section18Findings::test_2b_12_quarantined_keys_are_the_declared_units_four_parsed_keys`; `test_s3::IntakeAndExplanation::test_each_quarantined_delta_has_an_intake_obligation`, whose weak oracle (`assertTrue`) now names the four keys |

**The evidence behind the two dispositions** (round 2's recommendations, the repair's finding (2) and check note N1) is
in `qualification/ssds80/L9G-ROUND2-B6464FC4-CLAUDE.md`, `RP79B-REPAIR-AB03C673-CLAUDE.md` and
`ROUND238-CHECK-DDFB310A-CODEX.md`. N1's caution is kept: `OBLIGATION_PREDICATE_UNMET` there comes from the independent
pending check, and R-L9g4-1 does not authorize removing it. N1's description of `CONFORMANCE_FAILED` as an
unavailable-frame sentinel, not an evaluated write-scope violation, is also kept: the code reports that the required
check could not hold, not that the write scope was exceeded.

**Runs reported for these cells.**

- Round 2 at `b6464fc4`: `tests.ssds.test_gate_lift_l9g_group7`, `Ran 85 tests in 950.678s` / `OK (expected failures=3)`.
- The repair at `ab03c673`: the same module, `Ran 85 tests in 947.957s` / `OK (expected failures=2)`.
- I did not rerun group7 at `04fd8fc5`. The coordinator's full suite covers it.

**Blocked legs of the PG12-Q check** (unchanged from revision 1):

- B1 (R8 boundary): **closed as disposed**. Window 3 closed the fresh-reproduction subleg, and SD-283 disposed of the
  remaining legs as N8.
- G-4's positive real-writer leg: **BLOCKED, disposed** by SD-304 (b).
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
| AB6 (d)-(e) | **Closed at revision 4**: round 2's proposed edits applied to `SSDS-8.0-G2-PHASE-G-PLAN.md` as corrections and dated "superseded" notes | with gate-lift L8c/L8d/L8f/L8l's records |

**The RP rows' legs:**

| Row / leg | Status now | Evidence |
|---|---|---|
| RP-f22: RQ-3 | **Closed** (revision 1) | SD-266; `d169e722` |
| RP-f22: D1/D2 second cutover (R-NB2) | **Closed: built** | `b6464fc4`, `test_gate_lift_l9g_round2::RoundTwoReplay::test_rp_f22_d1_d2_second_cutover_through_a_passing_gate`. The report gives 21 entries and 14 ADMISSION re-decided per domain, with membership, and `Ran 1 test in 184.618s` / `OK` |
| RP-79a: D1/D2 exits (R-NB3) | **Closed: built** | `…::test_rp_79a_d1_d2_unit_exit_through_a_passing_gate`. The report gives 18 entries, 13 re-decided and 4 refused lifecycle attempts re-decided. The repair pinned its early attempt's independent pre-review wait as `due().unmet == ("review",)` |
| RP-362: positive gate decision (R-NB4) | **Closed: built** | `…::test_rp_362_positive_gate_decision_on_schema_2`. The report gives 13 entries; each named prefix is checkpointed and the journals are varied |
| RP-362: reissued cutover task | **UNEXECUTED, disposed** by SD-304 (c) | R-NB4's run asserts that `reissues` issues none; `dispatcher/requests.py:176-204` is unchanged in frame handling |
| RP-73's positive move | **BLOCKED (SD-111), disposed** by SD-304 (c) | |
| RP-71.1/72.2 U→L pair on `/3` | **Closed at revision 4: built.** The recorded reason, "no `/3` U-source fixture", was wrong | `test_gate_lift_l9g_group7`, trajectory `RP-71.1/72.2-U` |

**Q-table blocked lists at revision 4:**

- **Closed:** Q13 E-1, E-3 and E-4 and Q14's reliance row (above); Q12's conditional returns (2c-17 `a5`/`a6`, 4a-13),
  which never fired: the real Admission took both fixture steps (`PG12Q-BUILD-S2A-7183008A-CLAUDE.md`). Revision 3
  still listed them as blocked; that was stale.
- **Disposed by SD-304 (c):** Q13 E-6 and H-4's positive (SD-111); the A12 cases.
- **Residual:** nine rows, unexecuted and **not named by SD-304**. Three of them owe no outstanding mandatory
  qualification at L9g.4: step 11's grammar tightening is optional (Phase G §10 D4) and its `revisions` resume conditional;
  D5's registry was one way to show closure, and the field checks show each listed field closed, not that the list is
  complete; S-24's pin is owed at L10. They are listed so that nothing is silent. Each needs a disposition before R8's last prerequisite
  is met (§6.2, S12). The last column says what was read at the source for this revision; the first drafts copied the
  accounts' older reasons, and four of those were false (the checks' R1 to R4).

| Case | Owner | Why unexecuted, and where that was read |
|---|---|---|
| Q14, Q11-09: runs that read an `EXTERNAL` unit | GR35 | Not built; refused (`test_phase_g_step8b::RecordedTermsAtAdmission::test_refused_not_raised`) |
| Q14: `RECONSULT` under F1; the F1 lift and repository identity | Stakeholder (GR37), F1 | F1's boundary refuses every answer; gated |
| Q14: consultations of non-git pins | GR37, R169 | Not built; nothing is read or submitted (`test_gate_lift_l8g::TheNonGitPin`) |
| Q15-38: periodic binding-health check | SD-82 / SD-129 | Not built: `report_availability` (`dispatcher/realize.py:360`) has no production caller |
| Q15: step 11's genesis `approval` grammar and `revisions` resume | Q-G3 (SD-107, SD-122, SD-143) | Gated on the permission request |
| Q11/Q15: the D5 object-member registry (§10) | Disclosure | Never built; closure is shown field by field |
| Phase G §4: the **integration** of a candidate whose own adopted set `A` is not empty | A12 / I11 (SD-70, SD-161) | Refused `SCHEMA_UNSUPPORTED` on every branch until A12 (`engine.integration_frame`). The L9g detailing keeps this apart from "the six A9-G27 cases", so SD-304 (c) is not read as naming it |
| 441cf5c N8 "until adopted", for a delta that changes a kind or domain | A12 / F16 | Refused `SCHEMA_UNSUPPORTED`: no record expresses the old owner's release (`structural.py:214-215`). Its "until realigned" is built (next table) |
| Q12 2b-13e: S-24's production pin | L10 | Assigned to L10 by the G2 S-24 row |

- **Moved out of the residual list at revision 4, each executed:**

| Case | State |
|---|---|
| Q13 F-5: a frozen prospective triple | **Built:** `Section19L8i::test_promotion_destination_freeze`. A never-effective triple cannot be challenged (`REF_TARGET`); a formerly effective one can, and gives the table's `FREEZE_DESTINATION` |
| Q13 F-9: "stale evidence for changed structure" | **Bound** to Q09's three signed cells (`Prospective::test_changed_structure_acceptance_at_admission`, `…::test_structure_clause_older_head_rebase_at_admission`, `…::test_structure_clause_native_continuation_binds_once`): an acceptance made under one structure does not count under another. The closing check's probe ran the case in L8i's own shape (`LegacyRebase`, a concurrent change to `p`'s scope), signed, with the same result (`L9G4-RECHECK-0F234357-CLAUDE.md`, closing check §2) |
| Q13 G-5: a base before the issue position | **Built** under R-L9g4-7: `Section19L8j::test_envelope_base_before_issue` |
| Q14 14.159 | **Pinned** under R-L9g4-6: `AUTH_ROLE_KIND` |
| Q15-48: the integration-refusal set | **Pinned:** the exact set, RP-63b's, under R-L9g4-1 |
| RP-71.1/72.2, the U→L pair | **Built** (above) |
| 441cf5c N8 "until realigned", for the account's own kind delta (`doc.a`'s `kind` and `subject`) | **Built:** `test_gate_lift_l9g_group7::StructuralOnly::test_structural_only_foreign_change_at_writer`, `until=realigned`. F16 stops only the adoption. Codex's recheck found this leg unlisted |
| Phase G §4: the **frame** of such an adopting candidate, and its review | **Bound:** `test_gate_lift_l7e::AdoptingX` (the decided review, and the integration's refusal unmoved, empty and merged). S-8 and L3's R32 supplied what the frame had waited for |

- **Executed, with accepted text still to settle** (questions for the next Manual batch, not unexecuted cases):
  - Q14's `ADMITTED`-frame rule for `EXTERNAL_*`. Both kinds are **admitted** in a real pending candidate's frame and refused
    in a frame no result fixes. While the candidate is pending, the admitted state does not change. Once it integrates, a
    framed import counts, as any frame acceptance does (`valid` goes `F` to `T`). F1 refuses both kinds on the real ledger. Pinned as a characterization: `test_gate_lift_l9g4_residual::ExternalInAFrame`. No accepted text requires
    the admitted frame; whether one should is the question (N37).
  - Q13 B-1 to B-15: catalogue §8.4 allocates no token for F-GR29's refusals; the exact reasons are pinned.
  - Q13 H-9 (6): GR29 reads from silence that the transition's signer needs no designation; pinned as a characterization.
  - §18.1's "basis" against "base", and whether intake discharge belongs among §8.3's integration conditions (GR27). GR27's
    advisory computation is a rejected alternative ("nothing would consume it"), not a case.

**Executed, and different from the model's label (S14, not S12):** batch 10 #42, both elements (R-L9g4-5), and Index S-5
#69 (P1): a unit's legal move from `LEGACY` to `UNGOVERNED` with no transition record, refused with exactly
`ENACTMENT_MISSING` and `OBLIGATION_PREDICATE_UNMET` on `/3` and `/4`, the carrier still pending.

**The account's own OWED, PARTIAL and UNEXECUTED legs (§4.3, §4.4, §5.10): settled at revision 4.** Revision 3 and this
revision's first draft left them out; the same-family check found that. 44 rows: **5** bound to existing tests, **35**
built, **4** not at their expected value (#42 twice, #69) or blocked (N8's kind delta, adoption only; its realignment was built later). The per-case table, with expected values,
limits and the mutations tried, is `L9G4-RESIDUAL-12B41B5B-CLAUDE.md` §2-§3 in `qualification/ssds80/`. The cells are
`test_gate_lift_l9g4_residual` (30 tests; a 31st covers the `EXTERNAL_*` frame). Summary:

| Legs | State |
|---|---|
| Batch 10 #3-#5, #10, #14, #20 el. 5, #21 el. 3-4, #23 el. 1 and 3, #24 el. 1, #25 el. 2, #27 condition 5, #28 el. 2, #32, #39, #40 el. 3-4, #41 el. 1-4, #45-#48 | **Built.** Limits: #46-#48 use hand-built ledgers; #24 and #27 use the unit form; #27's condition 5 is never false without condition 6, since both read one record |
| Index S-5 #62 (unit), #68, #71 el. 1, #73/#78 (unit exit), #74 | **Built.** #73/#78's second code was observed first and then justified from `structural.py:220-221` |
| 441cf5c N8 "until adopted" and "until realigned", for a scope delta | **Built.** The account's statement that no N8 `ABSORB` is admissible holds only for a kind or domain change |
| #22; Index S-5 #63, #71 el. 2, #79 | **Bound** to tests that the suite at `fb4f12fb77` ran |
| D34, the revision-11 assembly rerun | **Bound.** D34 names no test list; on the reading recorded there, that suite ran every module it can mean |

**F-L9G4-2, found while building #68 (pre-existing; fails closed; not repaired).** When a pending carrier changes a
D3 or D4 subject, `Workflow.judged_authors` reads the authors of that subject's frame revision as `UNKNOWN`, because it reads
admitted views only. So the frame's `ACCEPT` waits for a qualified human. Admission's classification of the same
judgment does count the candidate's makers (`Judgment._authors_for`), and catalogue §5.10 (a) counts every admitted
authoring record, which the `TASK_RESULT` is. R71 corrected the same difference for a frame `ASSESS` only. Routing and
classification should agree (`Judgment.piece_authors`: "routing and classification alike"). The repair would let a
fresh agent judge where only a human is routed today (D1 and D2 acceptance is a human's by rule, unaffected), and it changes derivation, so it is put to the stakeholder (S15).

**Other rows:** i RN1 is closed (`b6464fc4`); its observed token `("ENACTMENT_CUTOVER", "OBLIGATION_PREDICATE_UNMET")`
is an ended or waiting attempt's independent checks. #43/#44 are recorded historical-only (R-L9g4-4). R-NB1 is built
(SD-319); R-NB2 to R-NB6 are done. No other case in these lists was found buildable now.

**Counts.** The tables are the disposition; no total is claimed across them.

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
| D02 | **Changed (revision 4)** | SC-G2 is answered by A21 and built on schema-2 `/4`; `F` stays elsewhere (N29) |
| D03 | Changed (open) | The G4 gap and "no native-source release requirement" remain. 7b-iii's stale "PLAN rollback pending" label is corrected (revision 4) |
| D04, D05, D06 | Closed (limit kept) | SD-252/253/254 (with SD-266) |
| D07 | Kept | A12/S-8 unchanged |
| D08 | **Changed (revision 2)** | Replaced by §2. N5 is verified unchanged at both candidates. R-NB6 resolves the carrier legs: the empty branch is unreachable and schema-2 `/4` is reachable. N3, onset, N6, SD-209 and N4 have not fired |
| D09, D10, D12, D13, D14, D16, D17, D18, D19, D20, D23, D26, D27, D29, D30, D33, D34, D35, D37, D38 | Kept | as revision 1 |
| D11 | Changed | A15 (SD-276) gives condition 3 for plan cutovers in option B's wording |
| D15 | Changed | Cache `ssds-derivation/32` (revision 4). 7a-R8's staged refusal remains for non-D1-D4 kinds |
| D21 | Changed | A13 applied (SD-263). Whether it carries every batch-10 line is not verified |
| D22 | **Changed (revision 4)** | Row 2 (b)'s `REREVIEW`, both forms, is built on `/4` (SD-319), which ends row 2's adverse-leg entry there. `/1`-`/3` keep the strand, accepted (SD-300, SD-307) |
| D24 | Closed (pre-218) | SD-248 |
| D25 | Changed | The operator check ran (SD-249); its boundary leg is disposed (SD-304 (a); N21) |
| D28 | Changed | S-10 item 8 is G2 revision 12 row 5; `PEM_UNAVAILABLE` becomes a schema refusal (SD-279) |
| D31 | Changed | Gates are decidable on activated schema-2 `/4`. Whether L9d T9's gate half executes has not been checked |
| D32 | Changed | A13.10 (SD-263) |
| D36 | Changed | The Q16 A10 case-24 binding was executed at PG12-Q (`d4dc9c8f`) |

Counts at revision 4: **kept 21**, **changed 13**, **closed 4** (38 in all). D02 moves from kept to changed; D03, D15, D22
and D25 change content.

**New disclosures** (N23-N27 added at revisions 2 and 3, N28-N35 at revision 4; each changed row says so):

| ID | Disclosure | Source / owner |
|---|---|---|
| N1 | R117's historical-loss limit: the controlled refusal stays where an old, never-retained candidate is gone | GL R117 entry, revision 236; §21.2 owner |
| N2 | SD-264: the `/1`-`/3` report-only diagnostic, the "not comparable" rows, and an unmeasured O(k) cost | SD-264 |
| N3 | SD-267: F-REVAL-1's stranded obligation on `/1`-`/3`, an accepted limitation | SD-267 |
| N4 | SD-287 (Q37): the `/1`-`/3` independence defect, repaired on `/4` only | SD-287 |
| N5 | SD-268 residual: §10's interim on `/1`-`/3`, SD-274's cost, and same-key churn | SD-268, SD-274, SD-278 |
| N6 | SD-275: a forged `/4` `adopted_deltas` gets no integrity obligation | SD-275; trust owner |
| N7 | PLAN: built on `/4`, refused on `/1`-`/3`. SD-277's `/4` reach. The non-qualifying `plan-scope-fixture/`. The holder-class default binds (SD-305) | SD-260, SD-273, SD-277, SD-305 |
| N8 | SD-283: the uncovered PG12-Q step-2 boundary legs | SD-283 |
| N9 | Genesis scan N2: a false refusal on float-like text | revision 230 |
| N10 | End 10's real `/3`→`/4` trajectory is unqualified; no transition owner exists. Accepted for G2; the owner is commissioned before any F1 lift (SD-303) | SD-303; revisions 230, 236, 237 |
| N11 | F1 adapter residual: issue-base retention is not certified | revision 230 |
| N12 | SD-291 (R1): a version refusal had hidden a shape error; it is now restored beside the refusal | SD-291 |
| N13 | SD-285: artifacts shown by reference, with a safe summary when the scan is not clean | SD-285, SD-286 |
| N14 | A18 limits: manual human transport fails closed; unknown authors; unexamined configurations | `A18-BUILD-79606361-CODEX.md` |
| N15 | A19 limits: a quarantined `LEGACY` gate can be decided; areas left unexamined | revision 237; `A19-BUILD-B0148A0B-CLAUDE.md` |
| N16 | L9h limits: scratch-only `/4` adoption of `missing_record_stakeholders` only. So G-4's positive real-writer leg stays BLOCKED (SD-304 (b)) | `L9H-BUILD-D6FB6ECC-CODEX.md`; SD-304 |
| N17 | SD-266 (RQ-3): a `LEGACY`-era own frame acceptance may bind the later tenure | SD-266 |
| N18 | Slice 2b: the stops are lifted only on activated schema-2 `/4` scratch; §12.5's display | SD-294 |
| **N19** | **Closed at revision 4** as a finding-cell disclosure: all eight are disposed. What remains is R-L9g4-2's reading, that the catalogue does not write `role`'s or `scope`'s default | §1, §3.2 |
| **N20** | **Changed.** Human carrier: the empty branch is unreachable (refused by C8), so final Y there is covered by reading only. Activated schema-2 `/4` is reachable only with the typed `missing_records` slot. Still unexercised: a schema-2 carrier on the merge branch; SD-287 against SD-209 on `/4`; `cli.Composition` under a carrier | §2.1 |
| N21 | The SD-249 real-ledger read has no R8 boundary record: an accepted known limitation | C2; SD-304 (a) |
| N22 | SC-F-REBASE-REVIEW-1 stays open with its `/4` repairs built (SD-321). SC-GP-R1 (SD-321) and SC-7B0S2-W1 (SD-305) are closed | SD-321 |
| **N23** | **Changed.** H2 (SC-RR-1) has its route on `/4` (A20). On `/1`-`/3` it stays a strand, accepted as a known limitation; the exit is a human's signed unbound covering `PASS`, outside derivation | SD-299, SD-307, SD-309, SD-319 |
| **N24** | **Changed.** `REREVIEW` is `/4`-only; the `/1`-`/3` adverse item-level strand is an accepted known limitation, with cutover to `/4` as the remedy (N10). The F1 real-ledger default is `/1` | SD-300 |
| **N25** | **Closed.** SD-301's precedence is built as S-45: no double route | SD-301, SD-309, SD-319 |
| **N26** | **Changed.** The build's limits are owned and listed in the REREVIEW detailing §11 (revision 3m) and linked here, not copied: items 3-6 (duplicate dispatch, no re-dispatch budget, the selector without a production caller, F-RR-2's asymmetry), 7, 13 and 14 | REREVIEW detailing §11 |
| **N27** | **Changed: one case was a defect, repaired at revision 4 (F-L9G4-1).** On an item carrier, `REF_REVIEW` and a standing adverse `REF_INTAKE` were masked by `OBLIGATION_PREDICATE_UNMET` from testing the claim on the suppressed integration, so `X` never ended; L8l's detailing forbids that. Other merit refusals of a missing frame coincide with an end derivation already latches, so the pending check fails there by itself (R-L9g4-1). A code set on an unpinned history is not claimed | §1, §3.2; L8l merit wiring |
| **N28** | **New.** SC-RR-CONTAIN: after a term-only change to a contained output, an item can stay `OPEN` with no route, on `/4` and, for row 2 (a), on every system | SD-318; Manual §10/§13.7 owner |
| **N29** | **New.** A21 acts on activated schema-2 `/4` only. SC-G2's `F` stays on `/1`-`/3`, on schema-1 `/4` and on the real ledger, GR6 included | SD-313 (R-3) |
| **N30** | **New.** A21's accepted conservative results and unexamined edges: R5, R17 and X8 fail closed; R-6's own-enactment edge; required judgment kinds make leg 2 inert for `UNGOVERNED` subjects; no reconstructed ancestor outside D1-D4 | REREVIEW detailing §11 items 8-11; SD-312, SD-313 |
| **N31** | **New.** SD-314: a `REVIEW`'s judged-content entries take `EXACT`, but Admission does not check the class, so a non-`EXACT` entry is still admitted. The check and the treatment of admitted records are undetailed | D4 Admission owner |
| **N32** | **New.** SD-315: exact `P` attribution has a 200,000-step budget per `blocked` evaluation. On exhaustion a marker line says the attribution is incomplete; values are unaffected | SD-315 |
| **N33** | **New.** SD-316: the premises pinned as source-bound stops (`ItemLevelBuild4`'s widened `NATIVE`, the `/1`-`/3` `NATIVE` contrasts, X4's `UNCLASSIFIED`) are bounded evidence; l3c's widened genesis is a pre-existing owner item | SD-316; l3c owner |
| **N34** | **New.** SD-317: whether a subject newly declared over `NATIVE` bytes needs an acceptance is open; today it is `NATIVE` at once and can be `P` on status records alone | SD-317; Manual §7.6/§19.4 owner |
| **N35** | **New.** A provisional override cannot reach an item-level target; no cell covers `IMMATERIALITY` or execution reads at `P` | S-30 (ii), §10.5 owner; gate-lift revision 240 |
| **N36** | **New.** F-L9G4-2: acceptance of a D3 or D4 subject that its own carrier changed is routed to a human only, though the accepted authorship rule would allow a fresh agent | SD-323: repaired on `/4` before L10 (plan revision 243), except for subjects the candidate promotes, restores or newly declares, a disclosed limit at L10 (SD-324, record item 167); also a limit of `/1`-`/3` |
| **N37** | **New.** An `EXTERNAL_*` record is admitted in a pending candidate's frame, and an import there makes the external unit valid once the candidate integrates; no accepted text says whether either should be | §3.3; next Manual batch |

There are now **37** disclosures (revision 3: 27). Revision 4 closes N19 and N25, changes N7, N10, N16, N21-N24, N26
and N27, and adds N28-N37. The closed ones stay listed for their trace.

## 5. L9g-R7 question register, refreshed

**Answered since revision 3:** S1-S7 and S9-S11 of revision 3's list, by SD-299 to SD-305 (record items 157-158); S8, by
the integrations at `d7d9b1e9`, `1f5436be` and `7cb9d47f26`; and the build's questions, by SD-306 to SD-319 (items
159-165). SC-GP-R1's closure (part of S7) is SD-321.

**The L9g draft's R7 rows: 9 of 10 answered.** SC-G2/SD-125 joins the eight of revision 3. **P1**, the tenth, is since answered (SD-322).

**Put to the stakeholder, and their state** (S12-S15 answered by item 166: SD-320 accepts S12's cases as limitations; SD-321
closes SC-GP-R1 only; SD-322 confirms P1's code and leaves #42's label as a disclosure; SD-323 orders S15's repair):

| Question | Interim and what it blocks |
|---|---|
| **P1** (Index S-5 #69, `cross_mode_move_needs_the_units_record`): a unit's *legal* move between two non-native modes with no transition record. **The wait itself is decided:** SD-202 permits the frame "before transition approval and release" and enforces both at integration (gate-lift plan revision 181 says so; the L9g detailing kept P1 open without citing it). **Left open:** the register's S-5 row and the model still say `STRUCT_MODE_MIXED`, and SD-202 names no code. On `/3` and `/4` the build returns exactly `ENACTMENT_MISSING` (`mode_moves.py::move_approval_code`) and `OBLIGATION_PREDICATE_UNMET`, neither a merit code, for all three such moves (`LEGACY` to `UNGOVERNED`, to another `LEGACY`, and `UNGOVERNED` to `LEGACY`; the check's probe `p1.py`). Illegal geometry stays `STRUCT_MODE_MIXED` | The built behaviour stands, disclosed. Blocks only a literal model-match claim |
| The same register wording read onto a legal **native** entry with no cutover record, which waits too (7b-ii; `unit_cutover`'s owner) | The cutover owner's, with the register's next revision; not part of P1 or S14 |
| Closure of **SC-GP-R1** and **SC-F-REBASE-REVIEW-1** | Built; not closed (§1) |
| **S12**, the residual unexecuted cases (§3.3's table) | Each at its owner; blocks R8's last prerequisite |
| **S15**, F-L9G4-2: who may accept a D3 or D4 subject its carrier changed | Today's human-only routing, fail-closed (N36) |
| SD-317; SC-RR-CONTAIN's amendment (SD-318) | Claim limits (N34, N28); follow-up work, not L9g.4's |
| F1 lift, G2/G3/G4 | Later; not asked here |

**Open owner items** (no stakeholder question unless a check finds an authority conflict):

| Item | Owner | State |
|---|---|---|
| D4 Admission `EXACT` class check (SD-314) | D4 Admission | N31 |
| l3c's widened genesis; override reach to item-level targets | l3c; §10.5 scope owner | N33, N35 |
| Catalogue §1.2 clarification: write the defaults `role = "leaf"` and `scope = []`. §1.2 marks `kind` required and `subject` defaulted but leaves these two unmarked, so this changes accepted text and needs its normal acceptance | Catalogue owner, next Manual batch; stakeholder acceptance then | R-L9g4-2 |
| F-RR-1's residue (the register's revision-12 Evidence paragraph says relabels are owed; `d190b076` made them) and the register's and Manual's A21/S-46 lifecycle lines ("not built"; "SC-G2 stays open") | G2 register's and Manual's next revision | Both texts are accepted revisions, so they are not edited here |
| Wording questions of §3.3: the `EXTERNAL_*` frame rule, F-GR29's tokens, the transition signer, §18.1 | Next Manual batch | Behaviour pinned; text owed |
| The content contract's leftover wording | Content contract owner | Bookkeeping, carried |

## 6. L9g.4 readiness statement

| R8 L9g.4 prerequisite | State at revision 4 |
|---|---|
| PG12-Q check and dispositions completed | **Met.** B1 disposed (SD-283); all eight finding cells closed; G-4 disposed (SD-304 (b)) |
| Cross-family check of the assembled accounting draft | **Met.** Supplied at revision 3; revision 4's changed dispositions rechecked at `4ac7e4a683` (NO-PASS, three points) and confirmed repaired at `c65c7e30` (PASS) |
| Unresolved questions carry exact owners and interims | **Met** in §5 |
| Authorized disposition for any unexecuted mandatory case | **Met.** SD-304 covers the cases it names, SD-320 the residual list |

So L9g.4's accounting is **complete** (SD-320). The candidate that carries it still owes its full suite (§7).

### 6.1 Before L9g.4, without the stakeholder

For the accounting: the same-family check and the bounded cross-family recheck of revision 4. For the candidate that
carries it: the full suite (§7), since production code changed and SD-319's suite was bound to `fb4f12fb77`.

### 6.2 For the stakeholder (answered, record item 166)

The questions stand as put. Answers: S12 accept (SD-320); S13a close, S13b not chosen, so it stays open (SD-321); S14a confirm,
S14b not chosen, so a disclosure (SD-322); S15 repair on `/4` (SD-323).

- **S12.** Dispose the residual unexecuted cases of §3.3's table as disclosed known limitations at L10, each staying with
  its owner, as SD-304 did for the cases it names. Recommended: each of the nine is refused or gated by a decision already made,
  waits on a mechanism that is not built, or is assigned to L10. §3.3 says which, and where that was read.
- **S13a.** Close SC-GP-R1, with N14, N16 and N18's limits kept (§1). Recommended.
- **S13b.** Close SC-F-REBASE-REVIEW-1 for its original `/4` legs only: SD-268 (a) to (c) and the partition (SD-282).
  N5's limits stay (the wait on `/1`-`/3`, SD-274's cost, the same-key churn), and SC-RR-CONTAIN stays open (SD-318, N28). Recommended.
- **S14a (P1, #69).** SD-202 already lets a unit's legal move between two non-native modes wait for its approval and
  release. Confirm the code for that wait, `ENACTMENT_MISSING` with `OBLIGATION_PREDICATE_UNMET`, and bring the register's
  S-5 row and the model into line at the next G2 revision, for `ssds-rules/3` and later (SD-202 preserves the earlier
  systems); or leave both texts and carry the difference to L10 as a disclosure. Recommended: confirm. The move can still
  receive its record, so `STRUCT_MODE_MIXED` would misname it.
- **S14b (#42).** Correct the model's label only. The accepted catalogue already says what the build does (R-L9g4-5).
  Recommended.
- **S15.** F-L9G4-2: repair the routing on `/4` as its own checked slice before L10 (recommended: the accepted rule and
  Admission's own classification already agree on it), or keep human-only routing as a disclosed limitation.

**No unqualified group pass, gate acceptance, plan closure or F1 lift is claimed or implied.** Required unexecuted
checks stay blocking for the behavior they qualify; only their accounting can complete.

## 7. Draft checks and what was not done

**Revision 4:**

- **Runs:** `test_gate_lift_l9g4_residual` (30 tests, 549 s, OK) at `12b41b5b`. After F-L9G4-1's repair, all OK: the new
  `test_gate_lift_l9g_offer_merit` (3), `test_gate_lift_l8l_admission` (18), `…_l8l_intake_merit` (31), `…_l8l_copy` (17),
  `test_gate_lift_l8n_human_carrier` (7), `test_phase_g_7biii_unit` (32), `test_phase_g_7bii_integration` (14), and the
  strengthened F-RP63B cell. Logs: `scratch-l9-2026-11-20/l9g4/`.
- **Owed:** the full suite, since production code changed. The plan revision that records it binds its result.
- **Same-family check of the first draft** (`662da165`): NO-PASS, two blockers, both accepted and repaired here
  (F-L9G4-1; the account legs of §3.3). Record: `qualification/ssds80/L9G4-CHECK-662DA165-CLAUDE.md`.
- **Recheck** (`0f234357`): both blockers closed, NO-PASS on one row (RP-71.1/72.2's U→L pair was buildable). **Diff check**
  (`e0470e09`): NO-PASS on two more rows (F-5; the `EXTERNAL_*` frame). Cause: the table copied older reasons unprobed.
  Every row was then re-read at its source, which moved nine out of the list. **Closing check** (`7601d1c7`): NO-PASS on
  two statements (the adopting frame is executed; a framed import counts after integration), corrected here.
- **Cross-family recheck** (Codex, `4ac7e4a683`): NO-PASS on three accounting points: N8's kind-delta realignment was
  unlisted (now built), P1 named the wrong boundary, and S13's closures lacked their scope. All accepted and corrected
  here. It passed F-L9G4-1's repair, the seven readings, HB2-HB5 and the nine residual reasons. Record:
  `qualification/ssds80/L9G4-CHECK-4AC7E4A6-CODEX.md`.
- **Check of those repairs** (`1360dfc7`): NO-PASS on P1 only (SD-202 uncited; two of the three moves unnamed), corrected
  here with its two notes. Text only.
- **Cross-family confirmation** (Codex, `c65c7e30`): PASS, no blocker in scope. Record:
  `qualification/ssds80/L9G4-CONFIRM-C65C7E30-CODEX.md`.
- **New and changed cells of these repairs, run alone, all OK:** `RP-71.1/72.2-U`; `Section19L8i::test_promotion_destination_freeze`;
  `Section19L8j::test_envelope_base_before_issue`; `Section15::test_cutover_source_mode_finding`; `StructuralOnly`; `ExternalInAFrame`;
  14.159's and 14.60's cells. The changed modules are owed whole, with the full suite. Record: `qualification/ssds80/L9G4-RECHECK-0F234357-CLAUDE.md`.
- Relied on, not rerun: the build's records (`qualification/ssds80/RR-*`); PG12-Q's records; revision 2's carrier runs.
- Realized results: these are synthetic signed fixture trajectories. No scientific result was produced or reviewed.
- Variants: one repair of F-L9G4-1 was written; its two cells were also run on the unrepaired code and fail there. The
  residual cells' edits after a run are counted in their report §6.

**Revisions 1 to 3:**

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
