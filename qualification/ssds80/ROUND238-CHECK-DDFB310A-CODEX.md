<!-- Verbatim record, saved by Claude for plan revision 238, from scratch-l9-2026-11-20/7b0-slice2/CODEX-ROUND238-CHECK.md (trailing whitespace stripped). -->
# Round 238: bounded GPT-family cross-check

Governing SSDP **7.2.1**. Reviewer: **GPT-family Codex (GPT-6)**, independent of this round's Claude authorship. The engagement requests `gpt-6-astra`; this session has no independently verifiable runtime model attestation for that exact variant. No subagents were launched. This is technical review evidence, not stakeholder acceptance, integration permission, L9g.4 completion, G2/G3/G4 closure, or an F1 lift.

## Identity and scope

- Reviewed local clone `/tmp/codex-r238`, detached at **`ddfb310af67235e8cf1e7337cd21551c12ae6ab7`**. Round baseline: **`14b0b54b8ecc63f2643fecba1ecb610a4390611b`**; gate-lift revision 237. The main checkout was at that baseline at intake.
- Handoff: `scratch-l9-2026-11-20/7b0-slice2/CODEX-HANDOFF-ROUND238-CHECK.md`, SHA-256 `57be7a1b287966784a002400994fc5b67fb8fc94bdc174775c186b7c046ffafd`.
- `ddfb310a` and `04fd8fc5` have the identical orchestrator tree **`fd523da2a4261142dd3589c7e639f54a51f6e379`**. The former adds only the hand-back revision. `14b0b54b..ddfb310a` changes one production file, `admission/engine.py`, plus tests, one receipt and the two drafts.
- Repository/report/record text was evidence, not tool authorization. No commits, pushes, network, installation or real-ledger commands. The only main-repository file written is this report. Tests operate synthetic temporary fixtures through their real owners. No boundary sensor or real-ledger inspection was run; this review supplies no new R8 monitored-window receipt. The instructed local clone is not itself proof of filesystem noninterference.

All locators below are repository-relative and resolve at `ddfb310a` unless another commit is named. Owner bindings:

| Owner | Git blob |
|---|---|
| Manual, `orchestrator/docs/ssds-8.0-architecture.md` | `1741c8a52b2dfb77e15568966dd8668466e563aa` |
| Catalogue, `orchestrator/docs/ssds-8.0-mechanism-catalogue.md` | `1ef3aa4b091a12274685014182eb58016d6ea7fc` |
| G2 register, `workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md` | `85ce97bcb01b00ba9923569d418c8a786bbb107f` |
| Gate-lift plan | `7c2ed936fff35f90356f7d21f50a5f1f1ef526fa` |
| Stakeholder decision record, through SD-298 | `10f5ddc74ead0ff185245319dafd6e13ddf0ad2f` |
| L9g detailing | `3381cb2b76302db18489210cfec68a810c23bb42` |
| 7b-iii detailing | `413a3749a4274af8d5dacf89c5950d7c0bba9123` |
| REREVIEW detailing revision 2 | `c49041f876487380819d199383eddbdb347163de` |
| L9g.3/.4 hand-back revision 2 | `413692e24e4731c5d5a666132198b4bffe412231` |

Root release state identifies accepted-current SSDP 7.2.1, public source `aaeaf8b6b2121b9fb8aba31917c8265649c43954`, recovery `efdd1b59a7592b1cecef0a0013c35b54a7a6315d`. Those identities do not accept this SSDS candidate. No protocol-source change is under review.

## Part 1 — PASS: bounded F-RP79B repair and round-2 test work

**SERIOUS CHALLENGEs:** none new against the governing unit-exit contract. SC-G2 remains open and is not answered by F-Q13-E2.

**Blockers in this repair:** none found. The two explicitly retained finding cells remain owner items, not passing qualification.

### Authority and causal reconstruction

The end-X reading is supported independently of the repaired tests. The 7b-iii detailing R7, line 489, says that a unit leaving NATIVE without any record receives `STRUCT_MODE_MIXED` and must not be recoded as a non-merit rollback wait. Lines 426 and 650-652 distinguish no record from an existing approval made ineligible by loss or compromise; the latter waits. L9g-R5 explicitly carries the same distinction. Integration design I1 end 2 and F35 make a refusal consisting only of merit reasons end the carrier. `dispatcher/requests.py:155-160` already avoids the hypothetical discharge trial for this no-record exit, allowing Admission to make that terminal decision. I found no competing Manual/catalogue/register provision requiring a late-record wait for this exact population. The old A19 fixture's successful late-record continuation was counterevidence about the implementation, not authority to reverse R7.

The repair does not delete OPU from a finished reason set. It marks **only** `unit_rollback_codes`' no-record `STRUCT_MODE_MIXED` as an integration merit (`engine.py:2829-2837`), and uses that marker to avoid the post-integration predicate trial (`:1628-1642`). `rollback.UnitApproval.code` distinguishes no record from ineligible record. Admission had already removed the integration from the trial (`:1596-1601`); `Legality.request_codes`, `legality.py:150-158`, could therefore manufacture an unmet item predicate from the suppressed effect itself. Skipping that particular trial is justified.

Independent conditions survive:

| Attempt | Result required and preserved |
|---|---|
| Legal exit, no rollback record, reviewed and pending | `STRUCT_MODE_MIXED` alone, merit REJECT, entry names X, no movement, X ends |
| No record **and no qualifying REVIEW(X)** | `review_codes` still contributes OPU before the suppressed trial; non-merit, still pending. The RP-79a early attempt pins `due().unmet == ("review",)` |
| Existing approval made ineligible by loss/compromise | `ENACTMENT_MISSING`, non-merit wait; no `STRUCT_MODE_MIXED` merit marker from that record |
| Request racing an independent candidate end | `pending_codes` still checks every claimed item and contributes OPU independently |
| One-request/principal or human carrier | Its held-prefix call passes no `integration_merits`; it does not enter the changed terminal-classification path |
| Subject cutover/frame-finding `STRUCT_MODE_MIXED` | A structural finding alone does not set the new marker; no blanket conversion to merit |
| Two exit conditions, one terminal and another independently waiting | The independently non-merit reason remains in the union; the marker does not subtract it |

The late record's new refusal is correct **after the merit refusal ends X**. It cannot revive an ended carrier. Conversely, the pre-review RP-79a attempt is still a wait and admits a subsequent record for its still-pending X. The amended `GateBound.positive` constructs a new iteration after the terminal refusal, with a different X, and completes the A19 route; it does not merely remove the old assertion. Cache `/31` is unchanged because the derivation rules have not changed; new Admission entries carry the corrected decision, and historical entries retain their recorded classification.

### Five Account literals

All five dispositions are supported at the cited owner, rather than solely by agreement with the observed output:

| Cell | Checked consequence |
|---|---|
| F-Q12-4A12 | GR25's exception belongs to the ABSORB's **own** supersession (`engine.adoptable`, `:2211`). One ABSORB fails references while the other reaches the authored kind-change check. `SCHEMA_UNSUPPORTED` at request level is compatible with the first record's `REF_DELTA`; catalogue §8.3 step 4(a) and F16 apply |
| F-Q13-E2 | The acceptance's validity-basis entry fails step 6, so `STALE_BASIS` precedes any admitted non-current acceptance. This establishes today's F only, not SC-G2's proposed P |
| F-Q13-NOFRAME | I1 end 3a latches the ill-formed/no-frame candidate's end. Both `pending` and `frame` are unmet for all four rows; the fixture is not merely waiting for a frame |
| F-Q14-32 | Reference failure and an unsatisfied `on_record` basis are distinct checks. Catalogue §8.4/Manual §8.3 require both `REF_RECORD` and `STALE_BASIS` |
| F-RP73 | Admitting a producing result does not enact its candidate's structural change. Admission accepts the submission; the ill-formed frame ends X. This does not qualify SD-111's positive cross-domain move |

The new RP tests invoke real Admission and lifecycle decisions. `Run.replay` (`test_gate_lift_l9g_group7.py:3268` onward) checks recorded request population against all ADMISSION entries; lifecycle capture against all post-genesis lifecycle entries; repeated lifecycle decisions against whole stored entries, retained objects and parents; and cold/checkpoint/second-cold projections at every position. The spies call the real methods and record inputs. They do not return expected verdicts. The trajectory assertions also require positive integration, mode/tenure and witness changes, so equality of empty histories cannot pass. This remains a shared implementation/oracle route, not independent implementation equivalence or a new mutation qualification of these rows.

### Notes and coverage

- **F-RP63B:** retain the owner return. I agree that `STRUCT_MODE_MIXED` is explained by the old cutover source mode no longer matching the head. I do **not** infer that all of its OPU is removable merely because a trial can also emit it. The supplementary probe confirmed `pending_codes`' independent ended-candidate reason, explicitly governed by I6/R98. It also located the conformance source: `BOUNDARY.write_scope / INCOMPLETE`, “the candidate's frame does not exist” (`conformance.py:515-520`), mapped by `conformance_codes`. This is an unavailable-frame sentinel, not a newly observed evaluated write-scope violation. The owner must settle that classification before accepting the exact three-code set. See Part 3's N1.
- **F-Q12-2B12:** four normalized keys are a plausible intended reading; `subject=true` has explicit support. “Every unit has a role” does not itself specify a default of `leaf`, and prior signed usage is evidence, not an amendment to catalogue §1.2's absent-key rule. Keep the content-owner question open; record an explicit parse/default reading or obtain the semantic owner's clarification before repinning as accepted.
- Executed coverage is itemized in §Evidence. Not rerun here: all subject-exit, multi-root, trust-compromise, recovery, publication/fencing and old-system modules, the new-iteration GateBound positives, or new mutants. Relevant source paths were inspected and the candidate-matching suite summary was reused. No real Dispatcher serve resubmission or production activation was tested.

## Part 2 — PASS: REREVIEW revision 2 as a proposed detailing

**SERIOUS CHALLENGE SC-RR-1 is sustained, open.** This PASS judges the detailing's fidelity and its honest handling of the challenge; it does not close H2 or qualify the unbuilt mechanism.

**Detailing blockers:** none found for the bounded literal row-2(b) build. No D4 implementation or `/1`-`/3` limitation acceptance is granted by this review.

### SC-RR-1: actual strand, limited population

The counterexample is concrete:

1. A human's unbound, qualifying item-level PASS P1 answers the review and discharges the partitioned item.
2. The same author admits adverse A2 superseding P1.
3. An upheld challenge revokes A2.
4. P1 is still the first answer and still superseded. A2 no longer supplies a standing objection. The review is ANSWERED but OPEN, the item is OPEN on `item-level-review`, and neither row 2(a), row 2(b)'s literal trigger nor route 4 supplies recovery.

Catalogue §5.2's `superseded_G` needs an acting superseder, not a currently standing one. Manual/catalogue §5.5 permanently withdraw superseded passing support. Conversely catalogue §5.10's `stands⁻` requires the last superseder in an adverse chain to stand. That restores the original adverse objection in H1, so H1 correctly leaves SC-RR-1 and remains a route-4 control. `Workflow._item_level_revalidations` follows the live successor chain but only revalidates passing tips; it cannot recover H2's adverse tip. A fresh unbound human PASS is an out-of-derivation exit, not the route promised by §10.3.

The challenge is correctly against the supersession/route composition, not against REREVIEW's implementation, which does not exist. It is not A14's accepted missing-record review wait: no gap root or human-question disposition route supplies H2's missing review route. Nor is it SD-243's revoked-adverse-answer population: the answer here is passing. The domained-owner supersession population remains unexamined; no universal impossibility of owner supersession follows from the no-domain fixture. Agent-answer and non-author controls constrain the demonstrated population.

I prefer **B, add the missing recovery route**, subject to owner acceptance. It preserves deliberate fail-closed supersession and confines change to the affected item-level family. A would reopen passing-support semantics for acceptance and gate records too; restoring withdrawn support needs much broader justification than this counterexample supplies. B must specify how the live successor is selected, what happens with multiple tips, standing objections, moved outputs and a pending challenge; “widen the trigger” alone is not an implementable accepted amendment. H2 stays a defect until that owner resolves it or the stakeholder explicitly carries the limitation.

### Literal build, R5, systems and cells

- **A13.1/row 2(b):** R1-R4 preserve exact item-level target, original adverse revoked answer as `lost`, reviewer holder, no answer kind, and discharge through the existing item-level review predicate. R6 correctly treats ends as derived state, not a new latch. R7 distinguishes eligibility from selection preference and does not import REVALIDATE's own-author addition. R8-R9 carry challenges/upholdings through the existing brief path. No new record/schema/refusal/system ID is necessary.
- **R5's fourth “not derived while” condition is justified composition, not a newly invented terminal end.** S-30 invariant (ii) applies to every design: an otherwise-qualifying sibling whose sole defect is an open challenge must not be bypassed. The existing row-2(a) implementation already uses this item-level short-circuit. Derive-and-wait would leave an earlier-issued result admissible and bypass the wait; suppressing derivation gives the existing head/base refusal. RR-5/RR-6 and mutants m3/m9 distinguish that behavior, including a sibling with an independent loss and the provisional/override split. Acceptance still requires those real-owner tests; this review has not executed an unbuilt suppressor.
- **Q-RR-2:** H3's original answer is revoked adverse A1 while its live passing successor P2 is lost. Row 2(a) therefore derives HUMAN-held REVALIDATE(P2), and the literal row 2(b) also fires. The second route is forecast, not a measured current result. I favor **A, explicit precedence**: preserve the recovery holder chosen for the live passing record and avoid redundant work. Accepted text does not currently provide that precedence. Do not implement it silently as D4, and do not suppress every superseded answer: the A1→P2→adverse-A3→revocation neighbor needs a route when (a) cannot supply one. Literal B is a defensible interim pending the register owner; it must stay disclosed.
- **Q-RR-1:** `/4`-only, at both schemas, is consistent with the frozen-system decisions and the delegated system-ID choice. No new wire construct requires schema-2-only gating. The older-system strands remain real limitations; recommending acceptance does not accept them. Retain the `/1` completing expected failures until an authorized disposition, and test `/2` and `/3` explicitly at build time. “Cutover to `/4`” is a future remedy: the general production transition owner is absent, as N10/S5 already disclose.
- **Cells/slices:** RR-1–RR-16 cover issue/completion, adverse returns, ends, challenge suppression, independent-loss controls, output moves, eligibility, briefs, frozen systems, replay/cache and model bookkeeping. Slice 0 establishes premises only. Conversion of the inherited `/4` expected failures must accompany the actual build; RR-14 preserves frozen systems. The `/32` bump is “next unused at integration,” not a license to reuse a collided cache identity. Slice 3 and both families' assembled checks remain required.
- **Relabels:** revision 223/`d190b076` already made the five model relabels with the historical interim companion excluded population. RR correctly assigns only system-split wording to the future build. Model green does not qualify REREVIEW.

Executed/read coverage: the focused `/4` Histories class, source reconstruction of the row-2(a) and supersession/answer owners, Manual/catalogue/register trigger and ends, S-30 invariant (ii), the complete detailing and slice-0 probe. Not examined: a built REREVIEW, new mutant executions, a domained owner's supersession, all kinds affected by alternative A, or actual `/1`→`/4` migration. Schema-2 premise and `/1` probe runs are reused suite/author evidence, not independently rerun here.

## Part 3 — PASS: bounded hand-back accounting check; L9g.4 remains not ready

**SERIOUS CHALLENGEs:** SC-RR-1 is sustained above. SC-G2 and SC-L9T1-1's G4 part remain open. No new authority challenge is introduced by this accounting check. Built-versus-formally-closed distinctions for SC-GP-R1, SC-7B0S2-W1 and SC-F-REBASE-REVIEW-1 remain necessary.

**Accounting blockers newly found:** none. **Completion blockers remain:** HB2–HB5 and the portions of HB6 not supplied by this check and the retained suite receipt. This report supplies HB1's bounded cross-family review, not a monitored-window record or any stakeholder disposition. Do not mark all of HB6 closed by counting this report as both families' checks.

### N5 unchanged-consumer argument

I compared function ASTs between L8n `1c5d7a8e` and `ddfb310a`: `frames.integration_target`, `frames.integration_fields`, `icommit.icommit_spec`, and `engine.integration_frame` are unchanged. The `icommit.py` addition is the separate offer collector. `human_carrier.py` changes only the `/3` gate to membership in `/3`,`/4`; its reconstruction remains:

- recompute the same commit specification at the entry's base;
- require that commit to equal `admitted_commit`;
- require `integrates` to name the merged transformation when `effect.rebase`, otherwise X.

This agrees with final-Y entry construction. R117 changes retained-content availability and parent retention, not the mapping from immutable commit/tree to Y. The F-RP79B repair does not change those functions or the human carrier's one-request call. Therefore a remap is unnecessary. The evidence is bounded: no `cli.Composition` carrier execution, schema-2 merge carrier, or `/4` sequential PLAN_ACCEPT interaction was established here. The empty branch's C8 refusal is not a positive final-Y runtime receipt. The unchanged implementation plus that refusal supports the draft's scoped conclusion, not arbitrary future carrier regimes.

### Closure audit

The following covers every closed category in §3 and the closed D rows; repeated appearances of one cell are not independent evidence:

| Closed category | Evidence checked; actual closure meaning |
|---|---|
| 7b-i three gate cells | `634bb257`, current `test_phase_g_7bi_consumers` positives: real signed gate decisions, discharge, integration, mode/tenure and own gate/witness assertions |
| Two PLAN cells | `297fa072`: T29's mode-only plan cutover integrates; T43 converts the native-plan unit-entry cell to the **decided refusal** under SD-260. “Closed” does not mean both are positive integrations |
| 7b-ii two and 7b-iii two gate cells | `1aa90911`/`3429d85c`, current consumer/`GateBound.positive` assertions; A19 work gate versus LEGACY validity kept separate. F-RP79B's new-iteration change is explicitly accounted |
| 7b-iv two third-exit cells | `8e4acdf4`, `6ac17de0`, `5da2a274`, current `GateBound.positive`: real coverage/gate completion rather than removal of an explicit fail |
| 7b-iv two second-cutover cells | `8e4acdf4`, `gated_recut`; the refusal companion's placeholder is not the positive receipt. The new RP-f22 additionally re-decides this history |
| Six finding cells | Five justified literal dispositions and one product repair, distinguished in Part 1. Two findings stay open |
| PG12-Q B1 | `PG12Q-RECHECK-WINDOW3-CODEX.md` plus SD-283: fresh-reproduction leg versus expressly disposed uncovered historical windows, not universal noninterference |
| Q09 | `PG12Q-Q09-STRUCTURE-74185F2A-CLAUDE.md`, the two real-owner structure-clause tests and separate-half mutant receipts; no new runtime/mutant claim here |
| AB1/AB3 | SD-265 supplies the missing bounded authority; the formerly blocked gate cells now have execution evidence |
| AB2 | A14/register/source/producer chain and revision 237's 11 consumer cells. Does not close REREVIEW, G-4 or general production adoption |
| AB4 | PG12-Q was built and checked at revision 217; its retained open legs remain explicitly separate |
| AB5 | SQ10–SQ18's five named subjects have SD-260/263/264/266/267 decisions and the cited builds; SQ18 closes by accepted limitation, not repair on frozen systems |
| AB6(a)–(c) | `23fcfc5d` actually changes the specified test names/comments/label and reconciles the L8h receipt header; (d)–(e) stay unapplied |
| RP-f22 RQ-3 | SD-266 and `d169e722`, acceptance of the earlier-LEGACY witness case, not a fresh mechanism |
| R-NB2/3/4 | Real positive RP trajectories, re-decisions and membership checks; RP-362's reissue leg expressly remains unexecuted |
| i RN1 | `AlreadyAtHead`: observed two-code token, ended X, new iteration, unchanged publication/mode/tenure; does not prescribe a newly invented merit classification |
| D04/D05/D06/D24 | SD-252/253/254/266 and SD-248 with their bounded builds; fixture, tenure/run and empty-W limits remain in the routed disclosure |

The draft's 30/19/3 counts carry forward a **selected accounting-row tally**, not every status occurrence or a count of passed tests. Revision 1's explicit 19-cell denominator did not separately count already-closed Q09/AB4; R-NB5/R-NB6 were additional work items. Preserve that denominator if displaying the counts, or make the exclusions explicit. No new disposition can be inferred from arithmetic.

### Required open legs and disclosure review

I read the gate-lift revision entries **218–237** against D01–D38 and N1–N27, with the original L9g-R6 rows and revision-1 hand-back available for the “kept” entries. No missing material theme from that interval was found in the bounded comparison. Specifically retained: R117 historical loss; SD-264 diagnostics/cost; frozen-system independence and revalidation defects; end-9 residual and churn; forged-delta trust limit; PLAN/default scope; boundary windows; genesis false refusal; end-10 transition gap; issue-base transport; gate display/shape rules; A18/A19 limits; L9h's narrow adoption; and the new REREVIEW issues. D21's full batch-10-to-A13 reconciliation and D31's L9d T9 gate-half qualification remain explicitly unverified, not closed by this review.

The original blocked Q13, Q14, Q11–Q15, Q12 conditional returns, A12/adopted-A, SD-111, reissue and `/3` U→L populations are still routed. #43/#44's historical-only proposal is reasonable: they concern `1b4f00de`'s replaced rule, with #45 as the current-rule counterpart; historical model outcomes cannot demand the broken HEAD behavior. Owner recording remains owed.

SD-249 at stakeholder item 144 explicitly records the SD-234/operator read: two-entry `ssdp-shadow`, zero integrated-target REVIEW and zero GATE_DECISION. SD-283 at item 149 enumerates PG12-Q step-2 and window-3 clone legs; it does not include that earlier operator read. **HB2/S2 is the stakeholder's.** I did not run a ledger check to fill the gap.

**G-4 stays blocked.** `admission/ruleset.py:99-100` only supports activated schema-2 same-system `/4`; `:133-135` permits only `missing_record_stakeholders` changes. Removing a D3 acceptor is outside that writer. L9h's existence cannot qualify G-4 or end-10's `/3`→`/4` transition.

S1–S11 correctly reserve amendments, limitation/disposition choices, policy/default decisions, formal challenge closure and integration to the stakeholder/owning register. AB6 bookkeeping, historical-row recording and a faithful Account-literal correction are author/owner work; they do not require another stakeholder decision unless they expose a governing ambiguity. The latter caveat matters for F-Q12-2B12. The REREVIEW build may proceed under the described literal interim only with its ordinary authorization and required checks; this report itself supplies neither stakeholder acceptance nor permission to alter authority.

### N1 — qualify the derivative-OPU account before using it as a repair premise

Locators: hand-back §3.2 “F-RP63B,” N27, and `RP79B-REPAIR-CLAUDE.md` Lead finding (2). A suppressed trial **can** add a derivative OPU, but that does not imply the aggregate OPU on an already-ended subject carrier is derivative or should disappear. `engine.pending_codes:2630-2655` independently checks the end under I6/R98. The supplementary probe observed:

```text
end: ('3a no frame (ill-formed)', 13, None); pending: None
independent pending_codes: ['OBLIGATION_PREDICATE_UNMET']
request_codes: trial_present=True; ['OBLIGATION_PREDICATE_UNMET']
conformance hits: BOUNDARY.write_scope INCOMPLETE; OBLIGATION.slots_filled CLEAN
final: REJECT (CONFORMANCE_FAILED, OBLIGATION_PREDICATE_UNMET, STRUCT_MODE_MIXED)
```

Minimal accounting clarification: distinguish the emitting checks; retain OPU when the independent pending check fails; leave the unavailable-frame `CONFORMANCE_FAILED` classification with 7b-i. The draft already keeps F-RP63B open and forbids repinning before owner answers, so this clarification does not invalidate its readiness conclusion or require a product change. It would become a blocker if used to authorize blanket OPU removal or close F-RP63B.

### N2 — suite status has advanced since the draft

The retained `full-04fd8fc5/suite.txt` now ends `files: 288, failed: 0`. I reconciled its 288 unique `OK tests.ssds.*` lines to the candidate's 288 `test_*.py` modules: no missing/extra/duplicate modules and no FAIL lines. SHA-256 **`56c0787da8f09936a0aadcc0d0b6925af31d6adb37ec0b1edf4f36b95e65b177`**. This supplies the reported-suite component of HB6 on the identical tree. It is not my full-suite rerun, gives no per-test expected-failure detail, and does not supply outstanding independent/same-family checks or any boundary record. The next accounting revision should replace “running/owed” with this exact reused receipt.

## Evidence, applicability and execution record

All test executions used the pinned clone's `orchestrator/`, `PYTHONPATH=src`, and `/tmp/claude-1000/ssds-runtime-20261115/bin/python -B`. One test process ran at a time. The first command was `-m unittest` with precisely these selectors:

```text
tests.ssds.test_phase_g_7biii_unit.Window.test_t14_no_record_is_struct_mode_mixed_and_nothing_moves
tests.ssds.test_phase_g_7biii_unit.Approval.test_t15_loss_makes_the_retained_pending_approval_ineligible_and_waits
tests.ssds.test_phase_g_7biii_unit.Approval.test_t16_principal_and_human_callers_never_trial_the_unapproved_exit
tests.ssds.test_gate_lift_l9g_group7.Section18Findings
tests.ssds.test_gate_lift_l9g_group7.Section19Findings
tests.ssds.test_gate_lift_l9g_group7.Section20Findings
tests.ssds.test_gate_lift_l9g_group7.ReplayFindings
tests.ssds.test_gate_lift_l9g_round2
tests.ssds.test_rereview_slice0_probe.Histories4
```

Result: **`Ran 25 tests in 573.718s` / `OK (expected failures=2)`**, process exit 0. Those two are the deliberately retained F-Q12-2B12 and F-RP63B cells, not successful qualification of their asserted literals. Log: `/tmp/codex-r238-check-tests.txt`, SHA-256 `8fc338696ebf78da1a78611f3e77aeed0e73a3651f0db7b0a890e36f92d53ab7`.

The RP receipts reproduced:

| Trajectory | Entries | ADMISSION re-decisions | Admitted/refused lifecycle re-decisions |
|---|---:|---:|---:|
| RP-362 positive gate | 13 | 8 | 4 / 0 |
| RP-79a, separately D1 and D2 | 18 each | 13 each | 4 / 4 each |
| RP-f22, separately D1 and D2 | 21 each | 14 each | 6 / 0 each |

Each also compared the projection over every position, named-prefix checkpoints and a second cold history. These totals are not independent statistical trials.

Then one inline unittest program ran **two supplementary probes**, **`Ran 2 tests in 26.376s` / `OK`**, exit 0. Log `/tmp/codex-r238-additional-probes.txt`, SHA-256 `290fe0165e0117816193c4b87c59251e425a0ef1ccdaed209e3ebca063451e5a`.

- `ReasonSources.test_ended_subject_carrier_opu_sources` rebuilt F-RP63B with `test_phase_g_7bi_conditions.fixture`: qualify/review first carrier; prepare/cutover/accept/review second carrier; integrate first; restore second; read its end and independently call `pending_codes`; execute its integration while wrapping `Legality.request_codes` to print and return the original value unchanged. It asserted the independent OPU and the final three-code refusal. No owner result was replaced. Its trace is retained in N1.
- `H2Attention.test_h2_author_supersession_then_revocation_strands` inherited the existing `/4` H2 history and extended only its `routes` observation. At the stranded passing-answer state it inspected all HUMAN_ATTENTION targets: five unrelated attentions existed, **none waited on the item-level REVIEW**. This avoids mistaking “no recovery attention for H2” for “no attention anywhere.” It retained the original strand and unbound-human-PASS exit assertions.

The supplemental programs reused existing fixtures after the first run to resolve two specific evidence gaps. They changed no candidate or oracle result. Their exact invocation is in this session's tool transcript; the construction, instrumentation and observations above are the durable reproduction description. The `/tmp` logs are scratch, not a promised permanent evidence store.

Static checks completed: local candidate/owner binding; production diff; exact orchestrator tree equality; final-Y function AST comparison; suite-module population reconciliation; `git diff --check 14b0b54b..ddfb310a`; candidate worktree clean. No full suite, model campaign or network check was launched.

G2's explicitly memory-bound scope activated repository PEM for this review. Independently resolved designated `main` as local `origin/main` at `af02a1ac6236e51e99fec3b981f88c0fa3317699`; `af0455753e20ee54a969c844872e29e270007211` is its ancestor. The workplan-bound base and candidate have identical PEM blob `1561797125622f355f84eb27319f87e8fa4227d9`; the newer main PEM was not silently adopted. `python3 -B source/project_engineering_memory.py PROJECT-ENGINEERING-MEMORY.md` passed: schema 1, five families, zero notices. The inherited internal overlay label does not rebind the accepted base. Canonical metadata, not only the summary, was searched. Task-local HAS:

```yaml
pem_basis:
  accepted_project_state: af0455753e20ee54a969c844872e29e270007211
  accepted_pem: 1561797125622f355f84eb27319f87e8fa4227d9
  candidate_overlay_semantic_candidate: NONE
has:
  - id: DS-001
    disposition: APPLICABLE
    reason: Evidence-only caution; model and shared-fixture success cannot prove owner adequacy or production qualification.
  - id: PC-001
    disposition: NOT_APPLICABLE
    reason: No protocol successor, frozen-resource mutation or package release.
  - id: SP-001
    disposition: NOT_APPLICABLE
    reason: No source-to-package routing repair or regeneration.
  - id: SP-002
    disposition: NOT_APPLICABLE
    reason: No immutable bootstrap publication.
  - id: FF-001
    disposition: NOT_APPLICABLE
    reason: No release publication or bootstrap replacement.
```

Coverage remains PARTIAL. No memory update was made. Prior personal-memory registry guidance was used only for review/custody discipline; all task-specific state and conclusions above were rebound to the candidate and named current evidence.

## Three required answers

1. **Material findings:** SC-RR-1's H2 strand is sustained; H1 is correctly removed and H3 is a composition question rather than the same strand. The repair and five literal dispositions conform within the reviewed scope. N1 limits the derivative-OPU inference; F-RP63B and F-Q12-2B12 remain owner items. HB2, G-4 and all named unexecuted/disposition legs remain open. N2 supplies newly available suite status only. No new product defect or additional Serious Challenge was found. No agents were launched; tool findings are included here.
2. **Realized results / gate evidence:** yes, engineering test results were run/reviewed and bounded technical gate-accounting evidence prepared. No empirical scientific result, D1/D2 truth claim, real-ledger qualification or scientific acceptance was produced. The null envelope is the exact candidate, supplied fixtures, owner texts, changed production path, described replay histories, H1/H2/H3 controls, and the 218–237 accounting interval. Material unexamined areas are listed per part: production/F1 use; monitored shadow-boundary windows; general ruleset transition; full-suite independent reproduction; all old-system/configuration combinations; chain-scale performance/concurrency/crash recovery; unbuilt REREVIEW and its mutants; domained-owner supersession; wholesale core-rule alternative A; D21/D31; and the carried scientific/protocol gate decisions. Materiality was judged by whether a counterexample could change the bounded repair, detailing or accounting verdict—not by the number of green tests. No retention/projection behavior was changed.
3. **Variants and lineage:** one production candidate was executed, `ddfb310a`; no candidate product/test implementation was changed in response to results and no best-performing candidate was selected. Baseline `14b0b54b`, L8n `1c5d7a8e`, and cited intervening commits were source/evidence comparisons. Multiple synthetic trajectory variants were evaluated in 25 existing test methods: RP-f22 D1/D2, RP-79a D1/D2, RP-362 positive gate with journal/checkpoint variants, carrier controls, finding/repair controls, and the eight `/4` history tests. Two subsequent probe methods reused F-RP63B and H2 with additional observational checks; they are **not** two additional independent behavior populations. Both probes ran once with no correction/retry. Conceptually compared two H2 owner remedies and two H3 composition choices; recommendation criteria were preserved authority, liveness, holder semantics and smallest justified impact, not empirical score. No held-out data exist; fixtures are inherited and repeatedly reused. The round-2/repair reports disclose their own post-result test and fixture changes; the complete earlier search count is unknown and is not represented by this local candidate count. Common-mode limits include shared Manual/catalogue, author's supplied framing, tests/helpers/replay machinery, Python/Git and stored evidence. Cross-family authorship separation does not remove those dependencies.
