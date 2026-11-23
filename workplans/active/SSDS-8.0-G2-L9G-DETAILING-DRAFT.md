# L9g: Phase G group 7 hand-back, revisits and L10 disclosures

Governing SSDP **7.2.1**. **Proposed detailing, drafted by Codex Astra (GPT family), nothing built or accepted; Claude cross-family check NO-PASS, repaired, rechecked PASS; recorded at gate-lift plan revision 204 with closeout notes RN1-RN3 applied.**
Repair 1 baseline: plan revision **203**, `16aa15164d50743168bea3fe349d6d046013ad06`; private clone
`/tmp/codex-l9g-r1`, branch `codex/l9g-repair`. Original draft `10111c64eec646df32ff8cd6fa86ec1811efb1af`
(blob `232ec55f`) was merged onto this baseline before repair. The author designation is the assigned gpt-6-astra
designer role, not independently
verified runtime-model identity. This is author detailing, not independent Review. Claude-family check is owed.

Owner: gate-lift plan §4.11 **L9g**, gaps **B9-G20, C9-G11, C9-G13–G15, A9-G27**; Phase G §3 step 12 and §4.
Only this draft is a tracked change relative to revision 203. No production code, tests, other drafts, plans,
authority, PEM or release state changes. No real ledger, network, push, integration or stakeholder acceptance is authorized by this document.

## SERIOUS CHALLENGEs and decision-sensitive limits first

No new SERIOUS CHALLENGE or C-L9g question is raised. The following inherited challenges remain open:

- **SC-L9T1-1**: Manual §19.1/§19.5/§19.7, §31.1 G4 and §32.2, routed by SD-226. An ex-UNGOVERNED cutover has
  no baseline rollback; fixture success cannot establish G4. C-7b-iii-1 independently governs mixed-origin
  whole-subject rollback. C-7b-iii-2 separately asks whether rollback eligibility uses signature tenure or a
  continuous native stay. Neither question closes the other.
- **SC-G2**, SD-125: Manual §19.2/§19.5/§20.2 promise provisional reliance where §5.5 currently yields F without
  acceptance. Its P-dependent cases stay **UNEXECUTED**, awaiting an accepted Manual amendment; reconstruction
  status alone does not supply that amendment. Providing acceptances in an independent positive control does not
  execute the missing-acceptance case.
- **SC-7b-iv-1 / C-7b-iv-1**: Manual §19.5/§32.2's unconditional invalidity after a fenced/overtaken cutover and
  its two recovery exits conflict with ordinary validity. Carry both the unchanged-subject counterexample and
  B1's third exit: native acceptance of returned legacy bytes without reapplication or rollback.
- **SC-7b-iv-2 / C-7b-iv-2**: catalogue §19.5's universal fresh acceptance/gate wording versus ordinary native
  D3/D4 reapplication in the same tenure. A new task does not itself exclude old exact-triple records.

**Acceptance withholding is not a runtime veto.** For the two iv challenges, the supplied draft explicitly says
ordinary fixture derivation can realize the permissive reading. No guard quarantining those outputs is claimed.
Dependent tests/closure are blocked, while independently meaningful mode/tenure/run observations may proceed.
C-7b-iv-3 instead proposes an explicit producer interim excluding an own pending pre-rollback witness.

**Unavailable dependencies:** revision-11's repaired build and completed Review; reviewed 7a slices 1–3 plus
unbuilt slice 4; all 7b builds; F-GR29's completed repair/review. The **7b-i Repair 2 and 7b-iv Repair 1
rechecks are recorded PASS**, with their notes applied by closeout `61e9bc4a` and recorded at revision 203;
these are detailing verdicts, not build qualification (R5). Revision-11 recheck is in progress; its revision-204
record remains a required dependency, not a result inferred here.
The supplied reports establish work/status at their identified candidates, not assembled qualification here.
L9g can be detailed now; its actual completed hand-back is not delivered by this draft.

## Source binding and interpretation

All tracked locators below resolve at the baseline above. Abbreviations are routes, not replacement authority.

| Name | Repository path | Blob |
|---|---|---|
| M | `orchestrator/docs/ssds-8.0-architecture.md` | `38f75696a94a3eb8565fccb3f09f2eba6bbc09c9` |
| C | `orchestrator/docs/ssds-8.0-mechanism-catalogue.md` | `90bf3eae031966bc7f2324082428ef33c381fd46` |
| G2 | `workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md` | `d08bc4b1b132f10e77f616132387c68f036da871` |
| GL | `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md` | `82ff0bd5eba52dd82621f15b8044a6b2a66dd2db` |
| PG | `workplans/active/SSDS-8.0-G2-PHASE-G-PLAN.md` | `b44f903e1906f1e354fd769ab62e1cf59e2ffcb1` |
| SD | `qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md` | baseline path; exact blob in repair1/source-bindings.json |
| Index / Addendum | `qualification/ssds80/L9A-CASE-INDEX-1B4F00DE-CLAUDE.md` / `L9A-CASE-INDEX-ADDENDUM-5BD71A21-CLAUDE.md` | baseline paths; retain their own older evidence bindings |
| 7a | `workplans/active/SSDS-8.0-G2-7A-DETAILING-DRAFT.md` | `4f9311630f2839f0a07b8ae8f8bf4e6650194e70`; detailing recorded at revision 202 |
| i | `workplans/active/SSDS-8.0-G2-7B-I-DETAILING-DRAFT.md` | `1f1a5bb8cfce7e152cbef1fd95f896a6dd821158`; proposed detailing, rechecked PASS, closeout applied, recorded at revision 203; records `qualification/ssds80/7B-*` (R5) |
| ii | `workplans/active/SSDS-8.0-G2-7B-II-DETAILING-DRAFT.md` | `7abe00713eb5b61e0ca93d5752b9c8c48b6c297b`; proposed detailing, rechecked PASS, closeout applied, recorded at revision 203; records `qualification/ssds80/7B-*` (R5) |
| iii | `workplans/active/SSDS-8.0-G2-7B-III-DETAILING-DRAFT.md` | `1d40833102eaed4e1e568394f5ed4d143a26f740`; proposed detailing, rechecked PASS, closeout applied, recorded at revision 203; records `qualification/ssds80/7B-*` (R5) |
| iv | `workplans/active/SSDS-8.0-G2-7B-IV-DETAILING-DRAFT.md` | `7b666b1d674a97c129fda977c2a6ae4ee0c78c96`; proposed detailing, rechecked PASS, closeout applied, recorded at revision 203; records `qualification/ssds80/7B-*` (R5) |

The scratch evidence home is `/home/samjin/agent-skills/scientific-software-development-system/scratch-l9-2026-11-20/l9g/`.
`repair1/source-bindings.json` records revision-203 identities and the repair inputs; the original
`source-bindings.json` and `inputs/` retain the prior draft's evidence snapshot and are not rebound in place.
`S:` below means the original repository's `scratch-l9-2026-11-20/`; snapshots retain that relative layout.
The inventory is broader than the sections substantively read; it is not a full-file review claim. Tracked
qualification records at revision 203 supersede scratch status summaries for the rechecks and F-GR29 finding.
`PROTOCOL-RELEASE-STATE.yaml` remains the sole release identity owner, unchanged. Source is SSDP 7.2.1.

G2's accepted register replacements, SD-227–232 and SD-241–247, govern their stated scope; newest-file preference
is not used to reconcile conflicts. In particular revision 11 row 2(b) is conditional on its Manual amendment.
S-25's forms and S-26's signed decision replace the older ambiguous gate mechanism, but do not settle iv freshness.

**Material meanings retained:** a subject's signature tenure changes with role/scope/kind/domain/mode (M §1.6);
a part has no independent acceptance/status/tenure (M §19.3); prospective acceptance binds at its own enactment's
integration at most once (M §7.6), distinct from counting in a pending frame; mode enactment is at carrier integration
except whole-subject rollback at lifecycle admission (M §19.1/§19.7). F/P/T are ordered support values, not prose
confidence labels (M §5.5). Publication/fencing does not erase the integrating entry or silently undo its mode.

PEM was activated by G2 §1's explicit binding, not by the rollback vocabulary. Its exact accepted project state is
`af0455753e20ee54a969c844872e29e270007211`, independently confirmed on project-designated `main` (observed tip
`af02a1ac6236e51e99fec3b981f88c0fa3317699`). PEM blob `1561797125622f355f84eb27319f87e8fa4227d9` is identical
at that bound state and this clone: no task overlay. Its old internal candidate-overlay label is retained as
historical metadata; it does not override the workplan's integrated-base selection. Repair 1 rechecked the ancestry
and identical PEM blob, reran schema validation and retained the original
`HAS.yaml` dispositions against this unchanged accepted basis; schema 1 validation passed,
5 canonical families/0 notices; coverage remains PARTIAL. `HAS.yaml` records all five dispositions: DS-001 applicable
as evidence-only caution about proxy qualification; PC-001, SP-001, SP-002, FF-001 not applicable to this document-only
non-release change. No preservation capability is promoted or PEM edited. No absence claim follows from that search.

## D4 readings

### L9g-R1 — one accounting owner, three distinct completion claims

**Owners:** GL §4.11 L9g, PG step 12/§4, G2 §5.3/§5.5, M §31.1–§31.2.

L9g produces a case accounting and disclosure hand-back, not a new implementation mechanism or duplicate global
case registry. Preserve the Index/Addendum as historical evidence and attach the local deltas below. Each eventual
row needs: exact case/subcase, expected-value owner and revision, actual production entrypoint/consumer, implementation
and fixture identities, execution/receipt locator, observed outcome, applicability limit and remaining disposition.
An ID match or test name alone is insufficient. Reuse an old execution only with an explicit applicability argument.

Use **TO EXECUTE** for a named future slice, **BLOCKED** for an owner decision or missing prerequisite, and
**UNEXECUTED/DISCLOSED** for a deliberately unrun case with its reason and owner. A prior record may be labelled
**REPORTED PRIOR EVIDENCE**, never a new execution here. A subcase split preserves every original expected element.
A case executed only in a model or manually appended history never becomes an Admission pass by aggregation.

1. This detailing completes when the document and its author checks are delivered for cross-family Review.
2. L9g's later accounting completes when all rows have recoverable evidence or explicit unexecuted/blocked
   dispositions, the mandatory dependency/revisit records below exist, and the responsible owner records any
   permitted deferral. Mere absence is not a deferral decision. No unqualified group pass with missing checks.
3. PG step 12, L10, G2/G3/G4 and project acceptance remain separate decisions. PG expressly permits reporting a
   case unexecuted with its owner and decision; that is an honest hand-back, not acceptance of the missing behavior.

### L9g-R2 — group 7's complete named core

**Owners:** PG §4; G2 group 7. The core is nine S5 §7 cases, one S5 §19 case, and seven review-named discriminators.
Their subcases remain distinct; the §20 `ext` case is supplemental, not an eighteenth core discriminator.
Paths beginning `tests/` here are under `orchestrator/`. `7a.4`, `i.2`, etc. mean the named draft's build slice.

**PG12-Q** is L9g's proposed qualification-only slice, owned by **GL §4.11 L9g** under PG step 12's
“each case executed at its real owner, or reported unexecuted with its owner and decision”. It adds no product
semantics or authority. R8 specifies its detailing, check, build and check gates after the 7b builds. R8's Q01–Q16
are its named tests/receipt checks; this run writes and executes none. Reuse requires R1's applicability receipt;
missing coverage remains owed. A production defect returns to its existing owning build slice.

**Replay acceptance (RP).** Survey B B9-G20 requires the S5 §19 case, six review-named cutover discriminators
and A11 §8 #8, #9's NATIVE legs and #10 **at real Admission on fixture ledgers, with the derived index discarded
and replay identical**. Every RP-marked row below owes that assertion in its named slice, then assembled receipt
reconciliation in Q16. Compare the same signed prefix/content before and after rebuilding from scratch, including
historical/head modes, tenure, membership, binding/ACC, runs, obligations and decisions/refusal outcomes relevant
to the case. Record exact inputs, cache deletion and compared values. Reporting cold/warm results without asserting
equality does not pass. Tests already named in the sibling drafts are obligations, not executed receipts here;
any missing row-specific replay coverage is **owed by that slice**. A blocked trajectory remains blocked.

PG §4's full row text governs every abbreviated row here. In particular, 362af9f N6 additionally requires
carrier-frame REVIEW/ACCEPT/cutover-gate derivation **equal from scratch**, and a journal-reading implementation
must fail its discriminator. PG's added frame carrying a cutover record is covered by the 7a routes below; it
is not a separate eighteenth core row. The separate adopted-A frame is retained in R3.

The original `test_frames.py` Merge/Roles and `ProspectiveAcceptance` halves are **REPORTED PRIOR EVIDENCE**
at derivation only (PG §10), never Admission receipts. The three weak tests called out below are **not reusable
even for their derivation half until tightened** by PG12-Q; retain each original fixture and its expected tree.

| Core case | Expected value owner / retained outcome | Real owner; executing slice | Present status and evidence route |
|---|---|---|---|
| one_side_change | `models/cases_s5_7.py`, M §7.2: changed side wins | frame merge, Admission frame trial; PG12-Q Q01, i.3 compatibility | TO EXECUTE; Q01 tightens `test_frames.Merge.test_one_side_change` to whole-tree equality (including unchanged entries/modes) and no conflict before reuse, then exercises signed Admission |
| disjoint_lines_merge | same source: X/Y lines merge cleanly | frame merge, Admission frame trial; PG12-Q Q02 | TO EXECUTE; Q02 tightens `test_frames.Merge.test_disjoint_lines_merge` to whole-tree equality and no conflict before reuse; retain original fixture and expected tree |
| overlapping_hunk_conflict | same source: no frame, conflict true | frame merge, Admission trial; PG12-Q Q03 | TO EXECUTE; no permissive merge oracle |
| binary_both_sides_conflict | same source: binary conflict true | frame merge, Admission frame trial; PG12-Q Q04 | TO EXECUTE; Q04 tightens `test_frames.Merge.test_binary_both_sides_conflict` to assert merged is None **and conflict is non-None** before reuse |
| declaration_key_conflict | same source: unequal declaration values conflict even if lines merge | structural frame merge / Admission; PG12-Q Q05 | TO EXECUTE |
| roles | same source, C §7.3–§7.5: before-image/output/context/never | frame basis-role reader and Admission trial; PG12-Q Q06 | TO EXECUTE; `Roles.test_roles` is REPORTED PRIOR EVIDENCE at derivation only |
| later_iteration_needs_its_own_acceptance | same source/M §7.6: False for e1 witness on e2 | prospective proof/bind; 7a.3 T10, i.2, iv.1 T1–T4 | TO EXECUTE actual binding and recutover; do not substitute same requester for same enactment; PG12-Q Q07 reconciles signed Admission coverage; old `ProspectiveAcceptance` halves are REPORTED PRIOR EVIDENCE at derivation only |
| same_enactment_counts_once | same source/M §7.6: (True, False) | `Support.binds_tenure`/integration fold; i.2 then iv.1 | TO EXECUTE; old `test_same_enactment_counts`/`test_counts_for_at_most_one_tenure` are not cutover Admission evidence; PG12-Q Q08 reconciles signed Admission coverage; old `ProspectiveAcceptance` halves are REPORTED PRIOR EVIDENCE at derivation only |
| structure_changed_does_not_count | same source/M §7.6: False | preflight/rebase/Support; 7a.3 T10, i.2 and ii.2 T18 | TO EXECUTE changed-structure versus clean-rebase controls; PG12-Q Q09 reconciles signed Admission coverage; old `ProspectiveAcceptance` halves are REPORTED PRIOR EVIDENCE at derivation only |
| cutover_record_after_carrier_integrated_refused | `models/cases_s5_14_25.py`, C §19.5: (True, False, False, False) | signed `Admission.admit_lifecycle`; 7a.2 T5/T6, i.2 end-to-end | 7a slices 1–3 build reports local coverage; Review/assembled receipts still required. Fourth input is duplicate AUTHOR(D2), not illegal AUTHOR kind; **RP required**, 7a T15 + i T22; row-specific equality receipt owed |
| 051cce3 N5 | PG row/C §7.4/§19.5: second carrier loses frame/currentness, never integrates or restarts tenure; the work needs a new iteration | frame source-mode predicate + integration; 7a.3 T11, i.2, iv.1 stale-loser controls | TO EXECUTE full two-carrier trajectory; supplied post-cutover history is only derivation evidence; **RP required**, 7a T15 + i T22; row-specific equality receipt owed |
| 362af9f N6 (group-7 B) | PG row/M §26.1: identical obligations and step-2 verdicts for same ledger/different journals; ledger task identity required; reissued task's old record does not count; REVIEW/ACCEPT/cutover gate equal from scratch; journal-reading implementation must fail | real Workflow/Support/reference validation/Dispatcher; 7a.4 T9/T13, i.2 consumers | BLOCKED on completed revision-11 + 7a.4; journal absence/disagreement and actual reissue required; **RP required**, 7a T13/T15 + i T22; row-specific equality receipt owed |
| 61cd09b N6 | PG row: (a) designated authenticated human only; (b) conditions at integration, record can precede them **and integration is then refused**; (c) AUTHOR D1–D3, MIGRATE otherwise | 7a.2 T3/T5 and i.2 six-condition integration | TO EXECUTE assembled cases; record permission is not integration permission; PG (b) asserts nothing about a retry within the enactment; batch-10 #27 explicitly retains that limit, separate from i T17's later-integration assertion; **RP required**, 7a T15 + i T22; row-specific equality receipt owed |
| 63ddf91 N5 | PG row: ADMITTED-frame cutover refused; parallel second carrier never enacts | 7a.2 T4 / 7a.3 T11 / i.2 | TO EXECUTE record/frame/integration halves separately; **RP required**, 7a T15 + i T22; row-specific equality receipt owed |
| f03b15e N5 | PG row/C §19.5: record after carrier integration refused, no mode effect or VIOLATION from that refused record, further iteration/new item needed | lifecycle then real integration; 7a.2 T6, i.2 | TO EXECUTE full trajectory; no invented late-record VIOLATION; **RP required**, 7a T15 + i T22; row-specific equality receipt owed |
| f22b4dc N5 | PG row/C §19.5/M §7.6/§19.7: new task/enactment/run after rollback, no earlier-tenure acceptance or old legacy-import revival | rollback, integration, Support/runs; iii.1–2 then iv.1 T1–T8 | TO EXECUTE simple eligible trajectory; mixed-origin/tenure and own pending-witness legs BLOCKED by iii-C1/C2 and iv-C3; **RP required**, iii T19 + iv T18; row-specific equality receipt owed |
| 441cf5c N8 | PG row/M §18.2/§18.5: structural-only foreign change absorbed; quarantined keys classified; affected subjects ok=F, revision unchanged; INTAKE per delta | real absorption/intake/S0/Support/Workflow; PG12-Q Q10, PG steps 2/4 | Prior `test_phase_g_step2b.StructuralOnly` covers neutral/affecting variants using Scenario (Admission bypass); assembled real-writer receipt TO EXECUTE; do not claim it from FX alone |

The independent group-4 **362af9f N6** remains separately keyed: fenced **and OVERTAKEN** reapplication via real
publisher, L9d's fence/reapplication slices and L9e-R8 due submissions, then iv.2 for a cutover carrier. Its prior
non-cutover execution does not qualify group-7 cutover recovery. M §22.2/§22.3 owns publication; iv-C1/C2 block
only their dependent recovery assertions, not a rewrite of publication classification.

### L9g-R3 — supplemental group coverage and element-preserving mappings

**Owners:** PG §4's supplementary paragraphs; Index S-5 table, Addendum §1; G2 revision-10 rows.

| Supplemental family | Real owner / named slice and expected-value source | Status / preserved gap |
|---|---|---|
| S5 §6 differing_pin_goes_to_owner | assessment matching/route; PG12-Q Q11; `cases_s5_6.py`: False (failure not stale), register §6.5/§20 | Prior `test_assessment.py` and `test_phase_f_step9d_iii.py` named tests; re-cite with their exact boundary, not a new implementation or new core count |
| §18 intake/dispositions/classifier/offers | PG steps 2a–2d/3a–3c/4a–4c/5a and their §3 tables; PG12-Q Q12 verifies receipt coverage | Preserve paths, schema/authentication, advisory-only classifier, per-delta routes, every disposition and offer-refusal case. L8 offer extension evidence stays with L8/L9a; no automatic coverage from group total |
| §19 non-native mode, legacy import/release, refinement/locks | PG §3.6 6a–6c and GL L8i/j/k; PG12-Q Q13; M §19.1–§19.7 | Existing receipts remain scoped; F-GR29 separately repairs lifecycle freeze. Native entry/exit cases below remain owed |
| §20 pins/imports/consultations | PG §3.7 8a–8d, L8g/h; PG12-Q Q14; M §20.1–§20.4 | Keep all four pin forms, qualification/adverse supersession, imports/currentness, read-only producer boundary; non-git consultations, external reads and SC-G2 reliance remain unexecuted at their owners |
| Phase-F carries | PG §4 final paragraph and §6; PG12-Q Q15 receipt reconciliation | D-C7-OBJECTS closure, paths (8230421 N3), intake identity, source mode, integrating cutover and STRUCT_MODE_MIXED all retained. SD-82 periodic health, step-11 revision-fold/checkpoint pilot and neutral_auto are explicit exit disclosures, not native-build acceptance |
| PG §4 adopted-A candidate frame | frame derivation and Admission; PG §4 S5 §7 paragraph, SD-70/Q-G7(a), A12/I11 | UNEXECUTED/DISCLOSED: adoption with candidate stays refused until the canonical A form is settled; A=∅ or a cutover-record frame does not cover it. Separate from the six A9-G27 cases below |

**§19.4 frozen whole-subject lifecycle case (additional register-row coverage).** Owner M §1.6/§19.4,
PG §4's every-behaviour rule; `qualification/ssds80/F-GR29-FINDING-5CE7068E-CODEX.md` records the nine frozen
bypasses at `5ce7068e`. Existing 6b/L8k §19 receipts do **not** cover this freeze. **TO EXECUTE, owed from F-GR29's
build/review**, reconciled by Q13: LEGACY(p)→UNGOVERNED, UNGOVERNED→LEGACY(p), LEGACY(p)→LEGACY(q≠p), each with
BLOCKED, overridden-open PROVISIONAL and REVOKED at the held current triple. Real signed lifecycle admission
must refuse with the freeze token F-GR29's reviewed build adopts (proposed `FREEZE_SOURCE`; closeout RN1: defer to that build), no append, no mode/tenure change; CLEAR and resolved/withdrawn-challenge controls
must retain their otherwise legal transition. Include `/3` historical-replay compatibility: previously admitted
prefixes remain readable, never retroactively rejected by an append guard. This is separate from i T28's
frame/integration freeze and does not increase the 17 core-case count.

**A9-G27: six individual A12 cases.** Expected values below are the Index's model values, **not** present runtime
passes. Each row is **UNEXECUTED/DISCLOSED; fails closed until A12**, under A12/I11 and SD-70/SD-161. Existing
SCHEMA_UNSUPPORTED refusals demonstrate only the closed boundary. The tree half of l4 #2 retains its separate
prior evidence; no adopting half is thereby executed.

| Exact case / Index row | Expected value from Index and named model | Present disposition |
|---|---|---|
| `cases_gl_adoption_result` #5 `rebase_keeps_a_current_delta` | `A_KEPT` | UNEXECUTED/DISCLOSED; fails closed until A12; only SCHEMA_UNSUPPORTED refusal reported |
| `cases_gl_adoption_result` #6 `rebase_over_a_new_run_refused` | `REF_TRANSFORMATION` | UNEXECUTED/DISCLOSED; fails closed until A12; current SCHEMA_UNSUPPORTED is not that oracle |
| `cases_gl_adoption_result` #7 `rebase_over_a_realigned_key_refused` | `REF_TRANSFORMATION` | UNEXECUTED/DISCLOSED; fails closed until A12; current SCHEMA_UNSUPPORTED is not that oracle |
| `cases_gl_l4` #1 `a_rebase_frame_record_with_the_pinned_merge_is_admitted` | `ADMIT`, with nonempty A | UNEXECUTED/DISCLOSED; fails closed until A12; A=∅ variant is separate prior evidence |
| `cases_gl_l4` #2 `another_tree_or_adoption_set_is_refused` | `(REF_TRANSFORMATION, REF_TRANSFORMATION)` for tree and adoption-set halves | Adoption-set half UNEXECUTED/DISCLOSED; fails closed until A12; retain tree-half prior evidence separately |
| `cases_gl_l4` #11 `no_placement_of_the_absorb_admits_an_adopting_integration` | `(REF_TRANSFORMATION, NOT_STANDING, NO_NEW_JUDGMENT, NO_AUTHORITY)` | UNEXECUTED/DISCLOSED; fails closed until A12; existing refusal is no proof of the four per-placement outcomes |

**Index S-5 native delta** (`cases_a11_model.py`, not identically numbered PEM/attention tables):

| Index case(s) | Model expectation / actual boundary mapping | Executing slice / status |
|---|---|---|
| #62/#63 (A11 #8), #68 | held integrating source status against minimum; equality passes; designated holder's status counts | i.1 T1–T3, i.2; ii.2 T6. #68 prior L8j evidence, no substitute for native consumer; **RP required**, i T22 and ii T22 for #62/#63; #68 retained as its own control; applicable real-Admission/equality receipts owed |
| #69, P1 | Model/register say STRUCT_MODE_MIXED without record. Legal native entry uses ENACTMENT_MISSING/non-merit in ii-R8/T16; illegal geometry remains structural refusal | ii.2 T16, BLOCKED for literal model-match claim pending P1; recorded/native-exit absence split in iii.2 T14/T15. No model edit or quiet relabel |
| #70 | signed modes must match: lifecycle REF_TARGET; later eligible native attribution drift is ii's declared widened merit REF_TARGET | ii.1/2 T18/T26; iii.2; preserve L9b's prior mapping and actual reached boundary |
| #71/#72 (A11 #10 frame legs) | carrier-frame requirement regardless of mode; ENACTMENT_FRAME at lifecycle boundary | ii.1 T3, iii.2 T3/T11; 7a staged native support is not final rollback evidence; **RP required**, ii T21/T22 + iii T19; applicable real-Admission/equality receipts owed |
| #73 (A11 #9 NATIVE domain leg)/#78 | model domain-release requirement, SD-111 maps unsupported kind/domain change to SCHEMA_UNSUPPORTED | ii.2 T15 and iii.2 domain controls; positive cross-domain move UNEXECUTED/DISCLOSED under SD-111; **RP required**, ii T21/T22 (negative SD-111 control only; the positive cross-domain move stays blocked by SD-111, independently of A12); applicable real-Admission/equality receipts owed |
| #74 | native shared form's unequal UNCLASSIFIED endpoint -> REF_MODE; non-native old shape keeps L9b REF_TARGET; equal sides have S-25 form precedence | ii.1 T2/T15, iii.1/2 T2; no global token rewrite |
| #75/#76 (A11 #9 NATIVE release leg)/#77 | legacy departure needs release; UNGOVERNED departure does not. Native record may precede release; integration missing release -> ENACTMENT_RELEASE | ii.1 T28 optional-basis controls, ii.2 T11/T12; prior non-native L8k/L9b receipts separately retained; **RP required**, ii T21/T22 for #76; applicable real-Admission/equality receipts owed |
| #79 / A11 #10 exit legs | native exit without baseline or to UNGOVERNED -> lifecycle ENACTMENT_ROLLBACK/no append; eligible unit exit -> integration applies; **no unit record** -> STRUCT_MODE_MIXED/merit; **ineligible recorded approval** -> ENACTMENT_MISSING/non-merit | iii.1/2 T1–T3/T9–T18; iii recheck RN3. Origin/whole-subject tenure legs BLOCKED as applicable. No single rollback token claimed for every boundary; **RP required**, iii T19 + iv T18 for composed return; applicable real-Admission/equality receipts owed |
| #80 subject-based conditions | conditions read on S and T, no part-owned status/acceptance/tenure | ii.2 T6–T13/T23, TO EXECUTE |
| #81 (A11 #10) source_status_ok/equivalence/acceptance_of_T_new | model ENACTMENT_CUTOVER -> held-prefix integration ENACTMENT_CUTOVER for conditions 1–3 | ii.2 T6/T8/T9/T16/T27; TO EXECUTE; **RP required**, ii T21/T22; applicable real-Admission/equality receipts owed |
| #81 (A11 #10) quiescence/gate | model separate false booleans are not separate integration facts after SD-230: missing/malformed list -> lifecycle SCHEMA_RECORD; unauthorized signer -> AUTH_ACTOR; missing decision -> absent eligible record, legal crossing waits ENACTMENT_MISSING | ii.1 T1/T4, ii.2 T16; report mapping, **not literal model matches**. No record + missing T acceptance must not add ENACTMENT_CUTOVER (ii recheck RN2); **RP required**, ii T21/T22; applicable real-Admission/equality receipts owed |

**All 48 Addendum batch-10 IDs retained**, using their exact case names/expected tuples in Addendum §1 and the
baseline `models/cases_gl_cutover.py`. Grouping below is a lossless routing partition, not a claim that all are
production cases or unbuilt. Shared IDs have explicitly split subject/unit legs.

| Addendum IDs | Expected owner and slice | Status at this draft |
|---|---|---|
| 1–5, 12–13, 15–16, 23, 25–26 | S-25 forms/S-26 window and obligations; 7a.1–4; #1/#12 unit leg ii.1 | TO EXECUTE/reconcile 7a reported local results; #15 is definitional, covered by #16, no independent empirical pass; #23 needs 7a.4 |
| 6–11, 17–21 | S-25 baseline/rollback; iii.1/2 | TO EXECUTE; #18/#21 remain provisional under SC-L9T1-1. #17 subject scope-change extension blocked by iii-C2; #20 unit-origin controls preserved |
| 14, 35 | S-25 REF_MODE and S-27 moved-unit equivalence; ii.1/2, iii.1/2 for exit | TO EXECUTE; native/non-native distinction above |
| 22, 24, 27–29, 31–34 | S-26 decision/waits, S-27 literal equivalence; i.1/2 | TO EXECUTE; condition-3 token choice, same-request premise exclusion and permanent waits disclosed |
| 30 | unselected unchanged-alternative diagnostic | UNEXECUTED as production target; not a required implementation behavior and not counted as selected-branch qualification |
| 36, 43–44 | historical pre-SD-225 drift/uncertainty counterexamples | Historical evidence only; preserve old candidate identity. Do not demand the broken output at the assembled head; For #43/#44 this explicitly departs from Addendum §1's L9c assignment: both are facts about the broken rules at 1b4f00de, as #36 is; L9c records dispose of neither. Proposed historical-only disposition awaits L9g accounting check/owner recording, not silent L9c closure |
| 37–42 | S-28 interim/integration; L9b §5, L9d reruns, revision-11 row 1, L9e-R8 due-submission rerun | Prior partial real-owner evidence; final applicability/remaining elements TO EXECUTE at revision-11 repair/assembly. #38's real ServePass continuation is recorded in L9e-R8 repair |
| 45–48 | S-28 current-result/latest-integration carried set; L9c/brief, revision-11 dependent consumer checks | Prior L9c build evidence; final assembled applicability receipt owed, no stale first-result reader substitution |

**Additional composed closure rows:** iii.1 **T25** must cover both retained-cutover-plus-loss-then-version-rollback
and cutover lost inside an abandoned interval; continuity does not revive old-tenure imports. iv **T26** owns the
full stale-approval/re-cutover witness routed from iii-T15, with actual earliest refusal or an explicit unexecuted
witness. iv **T14** must exercise real unit realignment geometry; a convenient subject-only analogue is insufficient.
iv T12/T24 and dependent T9/T10/T17 remain owner-blocked by C1; D3/D4 T14/T15 freshness by C2; T4's own pending
witness by C3. None disappears into a generic “rollback passed” line.

### L9g-R4 — revisit triggers and dispositions

**Owners:** Survey C C9-G11–G15, L8n detailing/closeout, L8m build closeout, SD-209; GL R195/R196.
No chain-cost benchmark or human workflow experiment is performed by this drafting run. Unit-test elapsed time is
not chain-scale evidence. Absence of a trigger in the inspected reports is bounded, not proof it cannot occur.

| Revisit | Trigger / present finding | Required evidence and producing build | Disposition path |
|---|---|---|---|
| L8n N3 (C9-G11) | L9 chain-cost evidence of replay/carrier reconstruction cost; no qualifying cost measurement identified in the bound reports | L9d whole-ledger replay plus assembled 7b history lengths, carrier counts, cold/warm timing/query counts, hardware/interpreter and workload identity; later bounded measurement if needed | L9g records unavailable evidence; L10 retains unqualified scale. Optimize only if measured decision-sensitive, through human_carrier/Workflow owners; no speculative cache here |
| L8m onset/classification (same gap) | Same evidence trigger; no qualifying onset-cost campaign identified | attention onset/classification and replay costs from L9d/e/7b on matching chains, cold versus warm distinguished | Disclosure-only at present; L10 performance qualification remains owed, not waived by small fixture success |
| L8n N5 (C9-G13) | 7b touches integration owner: **scheduled trigger fires** in i.2/ii.2/iii.2. Actual changed frames.integration_target/icommit_spec interface must be checked on final commits | i.2 integration/trial/fold and final iii/iv receipts: original/merge/empty/rebase/fenced/OVERTAKEN human carrier, actual target and effect.rebase versus spec.branch mapping | Mandatory bounded remap or explicit verified unchanged-consumer argument. Cannot mark not fired just because no build is present here; consolidation is not automatic authorization for refactor |
| L8n N6 (C9-G14) | L9 human workflow evidence shows generic REF_TRANSFORMATION/C8 insufficient; no such operator evidence identified | L9d human-AMEND and L9e refusal presentation; future operator evidence, with exact attempted action and shown diagnostic | Keep generic diagnostic; L10 names trigger/status. New public codes/payloads go to interface owner/stakeholder, not invented here |
| SD-209 (C9-G15) | Real chains need consecutive human AMENDs; not demonstrated by the supplied fixture reports, no real-ledger access here | L9d/L8n pairing trajectory and future actual human workflow evidence | Current-Objective independent PLAN_ACCEPT still required between carriers. Stakeholder alone changes it; absence of demonstrated need is disclosed, not permanence proven |
| L8n N4 (C9-G12) | Multi-item/provisional regime; GL R195 states L9 defines none | R195 and unchanged carrier plan-acceptance prerequisite, not a fabricated regime | Trigger did not fire under this scope; L10 discloses prerequisite accepts P without covered() provisional restriction |
| L8h human NEWER_EXTERNAL AMEND (C9-G16) | R196 positive instance sought; SD-238 establishes none under SD-189 | L9d-R12 refused with plan/no-plan controls; principal owns AMEND with plan; human only DECLINE/ESCALATE | Disclose empty positive case, not passed. No-plan carrier remains refused; do not reopen the settled scope by drafting |

If new report data arrive after this snapshot, append their exact identity and re-evaluate the affected row in the
later accounting. Do not merge or silently replace a bound dependency while claiming this draft's unchanged evidence.

### L9g-R5 — recheck notes that the later assembly must consume

**Owners:** the revision-203 records in `qualification/ssds80/`: `7A-DETAILING-RECHECK-D4E8F74D-CLAUDE.md`,
`7B-I-DETAILING-RECHECK-DA36CCBA-CLAUDE.md`, `7B-II-DETAILING-RECHECK-9DF9DE1C-CLAUDE.md`,
`7B-III-DETAILING-RECHECK-A7BAEBE9-CLAUDE.md`, **`7B-I-DETAILING-REPAIR2-RECHECK-2D7D3E26-CLAUDE.md` (PASS)**,
and **`7B-IV-DETAILING-RECHECK-2D7D3E26-CLAUDE.md` (PASS)**. All thirteen closeout notes were applied by
`61e9bc4a`, checked PASS in `7B-DETAILING-CLOSEOUT-REVIEW-61E9BC4A-CLAUDE.md`, and recorded in GL revision 203.
The table consumes that applied text; its executable obligations remain owed, not newly executed here.

| Note | Concrete closeout/build obligation |
|---|---|
| 7a RN3/RN4/RN5/RN9 | Bind completed revision-11 before slice 4; preserve stage-specific `/4` receipts; T9/T13 are slice 4; native-source quiescence is staged SCHEMA_RECORD until iii's rollback boundary, not permanently “not rollback” |
| i RN1 and N7 | S-16 already-at-head path: assert ended X/new iteration/no mode/tenure/publication; observe L4/R98's actual token instead of prescribing merit. i.1 T11 must exercise real legacy_release._carried with no direct fallback masking it |
| ii RN1 | ii.1 old `{unit, from:NATIVE, to:LEGACY or UNGOVERNED}` keeps 7a-stage SCHEMA_RECORD; replacement ENACTMENT_ROLLBACK belongs to **iii.1**. Closeout already applied this route in ii R2/T2; consume that recorded text |
| ii RN2 | ii.2 T16 checks exact reason set: missing/ineligible native-entry record is ENACTMENT_MISSING before conditions 1–4; no extra ENACTMENT_CUTOVER from the destination's missing acceptance |
| iii RN1 | Mixed-origin guard checks units whose **effective subject at k−1 is s**, excluding nested effective subjects. iii.1 T6 must allow P rollback while ex-UNGOVERNED nested subject A remains independently NATIVE, then test A's demotion into P. If no isolated guard discriminator is reachable, retain the unmet coverage obligation |
| iii RN2/RN3 | iv consumes repaired iii blob, independent C1/C2 interims and freeze; preserve no-record STRUCT_MODE_MIXED/merit versus ineligible-record ENACTMENT_MISSING/non-merit, with no new iteration promised for the latter |
| i Repair 2 / iv Repair 1 | Rechecks PASS, notes applied at closeout. F-R1 at shared frame/integration owner, not record admission; SD-165 keeps BLOCKED/PROVISIONAL freeze-only X pending, REVOKED/genuine latched end stays ended. Real admitted-challenge qualification remains owed |
| F-GR29 | `qualification/ssds80/F-GR29-FINDING-5CE7068E-CODEX.md`: separate whole-subject non-native pre-append freeze guard; all R3 §19.4 negative/clear controls and `/3` historical replay owed from F-GR29 build. Not a substitute for i integration freeze; Q13 reconciles receipts |
| i Repair 2 N1–N3 | Applied in i Repair 2/T28: qualify existing `structural._freeze`/`_shape` through 7a `mode_spec`/`tenure_starts` at `34620741`; no duplicate predicate and no 7a code change. Frozen held+prospective triples: exact structural set {FREEZE_SOURCE, FREEZE_DESTINATION}, both source details; frozen r0/clear r1: FREEZE_SOURCE-only; clear r0/BLOCKED or REVOKED r1: FREEZE_DESTINATION-only and no_frame=freeze under inherited prospective-triple rule. Preserve earlier latched ends. T28 frame half i.1, integration/trial/replay i.2 |
| iv Repair 1 RN1–RN4 | Applied in iv R4/T7/T16: only units whose effective subject at k−1 is parent, excluding nested effective subjects, with nested-A positive and demoted-A negative controls. R8/L10: no exit record STRUCT_MODE_MIXED/merit versus ineligible approval ENACTMENT_MISSING/non-merit. T7 legal entry without record asserts exactly {ENACTMENT_MISSING}, no destination ENACTMENT_CUTOVER even with missing acceptance. C3 retains rule-4/§1.6 trade (R7) |

### L9g-R6 — consolidated L10 disclosure delta

**Owner:** GL L9g/L10. One entry below owns each disclosure theme; case/question/revisit rows link here rather than
creating duplicate findings. Each source is recoverable at the baseline or in the captured scratch inputs. This is
L9's additive hand-back: it does **not** replace L10's existing global obligations or PG §6. All are open as disclosures
until L10's responsible owner records disposition; a technical repair can close a defect without deleting its limits.

| ID | Disclosure and current disposition | Source record / responsible owner |
|---|---|---|
| D01 | All real-ledger executions absent; F1/GR9/C3/R109, fixture `/4`, `/3`-only collection, production publisher-free; no G4 or project approval | GL §4.11 “What L9 is not”; 7a-R1/R9, i-R12, iii-R10, iv-R10; PG12/L10 |
| D02 | SC-G2 P-dependent cutover reliance on a reconstructed but unaccepted ancestor, legacy-without-import, external-without-import twins UNEXECUTED; positive accepted controls do not cover them | SD-125; PG §3.6/§6; 7a limits; Manual amendment owner |
| D03 | Ex-UNGOVERNED rollback/G4 gap, mixed-origin interim, literal-tenure versus native-stay question; no native-genesis subject rollback, unit/subject asymmetry | SC-L9T1-1; iii-C1/C2/R3/R4, iii recheck RN1; Manual/G2 owners; iii L10 also carries **no native-source release requirement** for rollback |
| D04 | Unconditional post-fence invalidity, unchanged-subject case and returned-byte native-acceptance third exit; unguarded ordinary fixture behavior; blocked iv T9/T10/T12/T17/T24 legs | iv SC1/C1/R5/R10 and check B1; Manual §19.5/§32.2 |
| D05 | D3/D4 same-tenure old-record reuse versus fresh acceptance/gates; D1/D2 new-run proof is narrower, not universal recovery proof | iv SC2/C2/R7/R10; catalogue/register then Manual as required |
| D06 | Own pending pre-rollback acceptance counted in native frame but never bound: excluded provisionally, disputed T4 unqualified; post-rollback control required | iv C3/R2/T4; M §1.6/§7.6, C §7.6 rule 4 |
| D07 | Every unavailable/blocked test or prior-evidence limitation from R2/R3; A≠∅/S-8 remains refused; no model pass replaces real owner | Survey A A9-G27; Index/Addendum; GL L9; A12/PG12 |
| D08 | N3/onset cost unmeasured at chain scale; N5 mandatory remap; N6 no chosen diagnostic extension; SD-209 trigger not demonstrated; N4 no regime | R4; Survey C G11–G15; L8m closeout, L8n closeout; L10 and named owners |
| D09 | #69/P1 model-code mismatch remains open; #81 conditions split across lifecycle and integration; A11 #10 no-record/ineligible-record distinction | R3; Index S-5 #69/#79/#81; ii-R8/R12, iii recheck RN3; G2/GL |
| D10 | S-25 native REF_MODE versus old-shape REF_TARGET, staged rollback tokens, shared AUTH_VERSION; lifecycle EntryInvalid is not integration REJECT | L9b §4/Addendum §2; ii-R8, iii-R7, R5 notes; lifecycle/integration owners |
| D11 | Condition 3 ENACTMENT_CUTOVER-only is a proposed D4 mapping, not text entailment; permanent non-merit waits have no wait-only new-iteration route; Dispatcher must avoid churn | i-R8/R12, ii-R8/R12, iii-R7, iv-R8; i check N5/N6 |
| D12 | Unit approval's settled-entry/base/continuity/signature/cutoff controls are stricter than subject decision; eligible identity drift REF_TARGET is an explicit native attribution widening | ii-R7/R8, iii-R5/R7, iv-R8; ii check B2/N1; no Support.current on lifecycle records; iii R11/L10 explicitly retains unit trust/loss controls; no continuity cure for key compromise |
| D13 | Mode-signature freeze, SD-165 wait-versus-end split/SD-120 departure; existing 7a frame/structural path to be qualified, **no 7a code change**; F-GR29 append repair preserves previously admitted old replay | i Repair 2/N1–N3, iv F-R1/T25/T27; `qualification/ssds80/F-GR29-FINDING-5CE7068E-CODEX.md`; GL repair owner |
| D14 | Shared old-system reconstruction_minimum parsing newly accepts a typed key formerly refused; key-free parity does not imply parity for old invalid inputs | i-R3/R12/T24; ii-R11; old-system parser/replay owner |
| D15 | `/4` stage fixtures must be rebuilt through signed owners, never edited/relabelled; bump/reconcile cache versions; exact old/new receipts retained | 7a-R8, i-R9/R10, ii-R9/R10, iii-R8, iv-R9; 7a-R8 temporary non-merit SCHEMA_UNSUPPORTED integration/readback refusal remains until i replaces its guards with qualified real-owner checks |
| D16 | Unchanged **subject/unit revision** equivalence exemption is distinct from empty merge/S-16; exact directional single MIGRATION witness when required; no self-equivalence demanded; same-request new premises do not count | i-R2/R4/T27, ii-R4/T7/T27; SD-232; i recheck RN1; L4/R98 |
| D17 | Quiescence completeness is human knowledge/attestation, not an SSDS task census; baseline commits are signed citations, not verified recovery; no release-state resolver/network | SD-228–231; i-R7, iii-R1/R6, iv-R10; operator/Manual |
| D18 | Unit residual source needs own new acceptance/import; no part acceptance, no acceptance transport across scope; SD-111 cross-domain positive remains unbuilt | ii-R5/R12, iii-R4/R11; M §19.1/§19.4 |
| D19 | Unit fence retains effective native membership, quarantine/realignment geometry matters; direct rollback cannot bypass it; publisher ABA/late-publication residual remains | iv-R5–R9/T14/T26; M §22.3/§32.2; no new publisher authority |
| D20 | Loss and version rollback are separate; iii-T25 two histories and iv-T26 composite witness require explicit evidence or unexecuted record | iii recheck N4, iii-T25, iv-R10/T26 |
| D21 | Batch-10 T2/W1/W2/W3 later Manual wording remains; signature-tenure question is not resolved by that pending wording | G2 revision-10 preamble; i/iii/iv hand-backs; later Manual batch |
| D22 | Revision-11 rows 1/2(a)/3 build/recheck outstanding here; row 2(b) REREVIEW needs Manual §10.2 + catalogue kind; W-SX1 wording travels with that batch; P8/P8_part/human_il_adverse strands remain | G2 revision-11, SD-243/246; GL revisions 199–200; S:g2r11-build reports/checkpoint |
| D23 | At reviewed `2e3fb27a` (before repair), revision-11 build review B1 challenge-around-sibling repair awaits final evidence/recheck; retained-unit-moved-in-B-prime strand remains; N3: select_judge has no production issuance consumer, signed preference tests call it directly; N6: stale/revoked non-independent PASS can still derive unusable transformation REVALIDATE (item-level excludes it). N1: A4 rebase premise inverted, no rebase test; N2: retained-W item-consumer assertion weakened and mutant M5 survives; N4: human-only selector change extends beyond revocation, READY/None possible; N5: brief addition extends to non-review REVALIDATE and reads head support for frame-X TASK_RESULT, unprobed false-moved risk. Local repair status is not accepted integration; each needs its disposition rebound to the **revision-204 record/recheck**, currently in progress | S:g2r11-build/check-2e3fb27a.md B1/N1–N6 and repair/checkpoint.md; revision-204 build/recheck owner |
| D24 | F-W2 empty-W default domain versus plan-domain mismatch (N4) open; mixed empty/unknown producing context REF_PRODUCING_CONTEXT is fail-closed and untested | GL revision 201; S:QUESTIONS-2026-11-23.md Q1; judgment/domain owner |
| D25 | SD-234 corrected premise: adverse integrated reviews could be salvaged; ITEM scope/ref-target tightening; stakeholder operator check still owed, positive result reopens A/B before L10 | SD-234; L9c-R2/R3 and question; GL revision 199; no author real-ledger scan |
| D26 | ITEM only; JOINT_INVARIANT/HIGH_CONSEQUENCE mechanisms unchanged/unbuilt as SD-235 states; unknown-owner adverse/history effects stay disclosed | L9c-R6/questions; SD-235; later Stage S owner |
| D27 | Item-identity repair narrows own records/direct no-part routing, not content-based cross-item veto. Moved item loses own old-unit integrations; historical W remains. Lost 85be79bc reconstructed, not byte-equivalence proved | L9C-BUILD-RECHECK-B0CCBE86-CODEX.md N1/custody and Claude RN1/RN2; GL revisions 193–194 |
| D28 | SD-236 rejects passing judgments/principal decisions for false PEM_UNAVAILABLE, retains bytes; result alone can admit INCOMPLETE; candidate form lacks isolated discriminator; S-10 item 8 wording owed | SD-236; GL revisions 190–191; L9d-R16; conformance/register owner |
| D29 | SD-239 SSDS SOURCE grammar repaired to first @; protocol validator mismatch still routed; scp/userinfo ambiguity, UNRESOLVED-to-EXTERNAL consequence not universal URL support | GL revisions 190–191; L9d-R13 decision overlay; PEM validator/schema owner |
| D30 | R196 human NEWER_EXTERNAL AMEND positive set empty under SD-189; principal AMEND, human DECLINE/ESCALATE only; no-plan human carrier refused | SD-238; L9d-R12; GL R196 correction; R4 |
| D31 | L9d T9 gate half unexecuted; “neither integrated nor refused” branch unreachable under C8/R119; earlier-position transformation-review relief remains conditional on SD-120 answer; SD-240 carries catalogue §13.7/§14.4 wording to that batch | GL revisions 190–191; L9d-R9/R11 and GL R194; gate/route owner |
| D32 | L9e /1-/2 suspension covers BLOCKER only; ESCALATE/CHALLENGE resume choice and unanswered attention; /3 every BLOCKER counts irrespective of flag (SD-233) | L9e-R3/R4, SD-233; GL R193; later Manual batch |
| D33 | --handoff-task refuses suspended fixture tasks; WAITING may be permanent; Collector REJECT may leave current harness task without finisher; live attempt session/credential restart remains F8 adapter work | L9e-R3/R6/R7 and recheck notes; Collector/adapter owner |
| D34 | L9e-R8 negative submissions are withholding controls, not submissions through ServePass; two L7e FailurePoints remain direct Admission controls; ACCEPT-only seam has bounded scope; F-W1 merged reruns already recorded PASS at GL revision 198; only revision-11 assembly rerun remains owed | GL revisions 197–198; L9E-R8-REPAIR-0DBC7C6B-CODEX.md and recheck N2/N8; Dispatcher owner |
| D35 | L9b absent-envelope contract widening and F-S24c N5 duplicated issue-position reader remain later cleanup; ordinary-state INCOMPLETE combinations need exact dispositions from L9d rather than assumed closure | L9B-REPAIR-SSDS-8.0.md §1/§3; L9d-R11; conformance/GL owner |
| D36 | A10-R4 historical register line says “case 21”; current §7 **case 24** is real-owner replay qualification. Current case 21 keeps its separate uncertainty/salvage purpose; case 24 requires all its mechanical cases at real reader/derivation/conformance/Admission/interface owners, derived index discarded and replay identical; Q16 must bind L9d's actual receipt or mark missing coverage owed | `MANUAL-AMENDMENT-A10-PROPOSAL-SSDS-8.0-PROJECT-ENGINEERING-MEMORY.md` §10 Register entries and following renumbering paragraph; Index row 30; L9d replay. No frozen review edited |
| D37 | Existing L10 carries remain: SC-F1/E1–E3/SD-222–223, SD-221 production pin, SD-217 later §15.6 merge record, SD-219 divergences, SD-220 floor cells, SD-103 PLAN_ACCEPTANCE overlap | GL §4.11 “What L9 is not” and Survey C “Not L9”; keep exact existing owners, no L9g closure |
| D38 | PG §6 unbuilt work and authorization-gated steps 10/11 remain outside this draft: RECONCILE follow-on, external pilot, periodic health, neutral_auto and their owner decisions | PG steps 10–12/§6; SD-82/105–111/129; PG exit owner. Neither documentary hand-back nor missing pilot permission is pilot execution |

### L9g-R7 — stakeholder question register (carry, do not decide)

Full options/recommendations remain at the named draft question, captured report or SD record. References below
are one register for the hand-back, not new C-L9g IDs. “Interim” describes the bound proposal/current behavior and
its claim limit; where no fail-closed product guard exists, say so.

| Question | Owner and exact unresolved choice | Interim and what it blocks |
|---|---|---|
| C-7b-iii-1 / SC-L9T1-1 | M §19.1/§19.7/§32.2/G4; mixed-origin departure, bar/exception/defer; iii question section | Proposed origin refusal ENACTMENT_ROLLBACK, unknown history grants nothing; effective-subject coverage per RN1. Blocks affected rollback/G4, independently of C2 |
| C-7b-iii-2 | G2 rev10 row1/SD-228 at GL/Stage S, then Manual if needed; signature tenure versus continuous native stay/other rule | Proposed literal-tenure refusal after scope-change; blocks dependent whole-subject rollback and G4 claim; simple subject/unit controls do not settle it |
| C-7b-iv-1 / SC-7b-iv-1 | M §19.5/§32.2 with §5.5/§7.6/§10.2; ordinary validity including third exit versus new unconditional exclusion | Acceptance blocked T12/T24 and dependent T9/T10/T17. **No runtime veto** supplied; fixture-only ordinary behavior disclosed |
| C-7b-iv-2 / SC-7b-iv-2 | C §19.5 through G2, Manual if new exclusion; ordinary admissibility versus universal fresh records | D3/D4 T14/T15 freshness closure blocked; **no runtime exclusion** supplied. D1/D2 new-run evidence remains separate |
| C-7b-iv-3 | M §1.6/§7.6, C §7.6 rule4; prior native-frame counting versus first actual binding of own pending witness; catalogue rule 4's defined “counts for” favours **option 2**, Manual §1.6 favours **option 1** (recommended); no owner decision here | Proposed jpre exclusion; if alone, ENACTMENT_CUTOVER/non-merit unless earlier refusal; T4 disputed leg unqualified, jpost control owed |
| SC-G2 / SD-125 | M §5.5/§19.2/§19.5/§20.2; accepted amendment needed for P reliance | Existing F unchanged; missing-acceptance P cases unexecuted, amendment and dependent qualification blocked |
| P1 (Index S-5 #69) | G2 S-5/GL owner: STRUCT_MODE_MIXED versus legal-entry ENACTMENT_MISSING | Preserve refused behavior and disclosed non-merit draft reading; literal-model match not claimed; owner resolution remains open |
| Revision-11 row 2(b), SC-SX-2 adverse leg | Manual §10.2 + catalogue kind row under SD-243 | No REREVIEW implementation here; lost adverse item reviews remain fail-closed strands. Blocks those members, not unrelated passing routes |
| F-W2 N4 | M §5.10(e)/(b), §3.5 domain owner; obligation's plan domain versus domainless/default/no owner; question-file recommendation **A: inherit the obligation's domain** when W is empty, still unaccepted | Existing default lookup is **not proven conservative** (may be weaker). No new product guard; withhold stronger domain-consistency claim, retain fixture/F1 limit; stakeholder decision owed |
| SD-234 operator check | Stakeholder operator; any admitted REVIEW with integrated target on real shadow ledger? | Unperformed here. Must produce operator result before L10; a positive result reopens A/B. Construction argument cannot replace this explicit duty |

### L9g-R8 — schedulable completion, checks and hand-back

**Owners:** GL L9g ordering; PG step 12; rechecks and source-bound obligations above. Suggested accounting receipt
home for a later authorized closeout is `qualification/ssds80/L9G-HAND-BACK-<commit>.md`; it is a proposed route,
not an extra file written now. The future owner may use an existing equivalent home with immutable identity.

| Stage | Prerequisites / required record | Deliverable and stop condition |
|---|---|---|
| L9g.1 bind | Exact final revision-11 repaired/rechecked candidate, F-W2 integrated basis, reviewed F-GR29; checked 7a implementation; revision-203 i/iv PASS records and applied closeout; all sources and branch assembly identified | Dependency receipt with commits/blobs, check scope and missing records. Current reports are inputs only: g2r11 original 2e3fb27a had B1; checkpoint ca630ba9 is unfinished; 7a 34620741 is slices 1–3; F-GR29 finding is tracked at `qualification/ssds80/F-GR29-FINDING-5CE7068E-CODEX.md`, its build/review still owed; revision-11 completed dispositions must bind the revision-204 record/recheck |
| L9g.2 account | Complete 7a.4 on revision-11; completed i/ii/iii/iv independent slices, with blocked legs retained explicitly; final assembled affected regression and real-owner receipts | R2/R3 mapping including Q01–Q16 receipt applicability/missing-coverage map; PG12-Q execution follows in L9g.2Q; R5 notes applied or explicitly open at owner; no check inferred from model, fixture name, total suite count or an earlier partial stage |
| L9g.2Q qualify | After completed 7b builds and L9g.2 mapping: Q01–Q16 detail check, then fixture qualification build, then independent check (below); all owner-blocked legs kept blocked | PG12-Q signed real-owner receipts, three tightened derivation tests, RP equalities and receipt reconciliation; defects return to owning slice and affected checks rerun. No accounting hand-back before check or explicit owner dispositions |
| L9g.3 revisit | L9d/e and 7b final receipts, changed-owner diff and any actual chain/human evidence | R4 actual trigger ledger; N5 remap/unchanged-consumer evidence mandatory, other triggers bounded. Cost campaign not a fabricated prerequisite where no decision-sensitive trigger exists; missing scale evidence remains a limit |
| L9g.4 hand back | PG12-Q check/dispositions completed; cross-family check of the assembled accounting draft; unresolved questions carry exact owners/interims; authorized disposition for any unexecuted mandatory case | Phase G step-12 payload plus R6 L10 delta, question register, sources, failed/unexecuted checks and dependency limits. No unqualified group pass, gate acceptance, plan closure or F1 lift |

**PG12-Q detailing and gates (owned by L9g, not a new plan row).** The following names are proposed tests
in `orchestrator/tests/ssds/test_gate_lift_l9g_group7.py` for the later authorized qualification build; Q01/Q02/Q04
also tighten the three existing `test_frames.Merge` tests in their own file. The build may map a name to an existing
applicable test with an exact locator and identity, but must preserve its complete oracle and consumer boundary.

| ID / proposed test name | Required case, owner and acceptance |
|---|---|
| Q01 `test_one_side_change_at_admission` | R2 one_side_change; strengthen old whole-tree oracle first; signed frame trial must preserve the same complete merged tree and no conflict |
| Q02 `test_disjoint_lines_merge_at_admission` | R2 disjoint_lines_merge; strengthen old whole-tree oracle first, including unchanged entries/modes; signed frame trial matches it |
| Q03 `test_overlapping_hunk_conflict_at_admission` | R2 overlapping_hunk_conflict; no frame and conflict, real Admission refuses, no integration effect |
| Q04 `test_binary_both_sides_conflict_at_admission` | R2 binary_both_sides_conflict; old test asserts non-None conflict as well as no merge; same refusal through signed trial |
| Q05 `test_declaration_key_conflict_at_admission` | R2 declaration_key_conflict; text-merge-positive but unequal-key-conflict negative at actual frame/Admission |
| Q06 `test_roles_at_admission` | R2 roles; before-image/output/context/never exact tuple through real frame-trial basis reader, no seeded post-decision state |
| Q07 `test_later_iteration_acceptance_at_admission` | R2 later_iteration_needs_its_own_acceptance; false old-enactment witness at actual Admission, paired own-enactment control; reconcile 7a/i/iv receipts |
| Q08 `test_acceptance_binds_once_at_admission` | R2 same_enactment_counts_once; (True, False) via actual integration/binding; later-tenure record cannot revive; reconcile i/iv receipts |
| Q09 `test_changed_structure_acceptance_at_admission` | R2 structure_changed_does_not_count; false changed-structure witness, clean-rebase control through Admission; reconcile 7a/i/ii receipts |
| Q10 `test_structural_only_foreign_change_at_writer` | 441cf5c N8: actual absorption/intake writer, both neutral and affecting deltas, exact quarantined keys/per-delta INTAKE, unchanged revision, ok=F on aff(Q); Scenario-only receipt insufficient |
| Q11 `test_differing_pin_receipt_applicability` | R3 S5 §6: reconcile named assessment/phase-F receipt at real derivation owner, False as failure rather than stale; rerun if no applicable receipt |
| Q12 `test_section18_receipt_coverage` | R3 §18: expand PG steps 2a–2d/3a–3c/4a–4c/5a into exact case/test/oracle/writer receipt rows, retain every disposition/offer-refusal/advisory-only boundary; execute missing real-owner coverage |
| Q13 `test_section19_receipt_coverage` | R3 §19: expand PG 6a–6c and L8i/j/k receipts, include F-GR29's nine frozen negatives, clear/resolution controls and historical `/3` compatibility, then native entry/exit receipts; no old §19 total substitutes for freeze |
| Q14 `test_section20_receipt_coverage` | R3 §20: expand 8a–8d/L8g/h receipts across four pin forms, qualification/adverse supersession, import/currentness and read-only producer; missing/non-git/external/SC-G2 legs retain exact owner and unexecuted decision |
| Q15 `test_phase_f_carry_receipt_coverage` | R3 Phase-F carries: reconcile every named carry against its real-owner receipt or explicit owner disposition; keep SD-82, step-11 pilot and neutral_auto unexecuted; no pilot authority created |
| Q16 `test_group7_and_a10_replay_receipts` | R2/R3 RP-marked cases: each real-Admission receipt proves index discarded/replay identical with named 7a/i/ii/iii/iv tests; 362af9f REVIEW/ACCEPT/gate equal from scratch and journal negative; A10 §7 case 24 independently binds all mechanical cases' actual reader/derivation/conformance/Admission/interface equality receipts from L9d, or returns missing qualification to L9d; reporting alone fails |

1. **Detail/check:** after L9g.2, bind the exact assembled candidate and expand Q11–Q16's receipt families to
   concrete case/subcase, test locator, fixture and expected-value owner before the qualification build. The
   checker must reject unexpanded families, weak prior oracles, missing RP comparisons, or an isolated helper
   posing as Admission. This draft schedules that prerequisite; no complete receipt inventory is claimed now.
2. **Build/check:** the later authorized L9g builder tightens Q01/Q02/Q04 and executes missing Q01–Q16 coverage
   on signed scratch fixtures, preserving passing and failing outputs; run focused/affected checks, then the
   independent check verifies actual owners and equality assertions. Product defects reopen the existing build
   owner; PG12-Q cannot add a product mechanism. Blocked cases need their named owner's recorded decision.
3. **Hand-back:** L9g.4 waits on that check and on explicit dispositions for unexecuted cases. PG12-Q cannot
   self-waive a mandatory test or turn a disclosure into behavioral acceptance.

**Shadow-boundary evidence (PG step 12).** The future operator must check and record the shadow boundary after
**every real-ledger and clone command**. This applies to SD-234's separately authorized real-ledger operator check
and to any PG12-Q fixture clone. Bind the command/target and resulting isolation/F1 boundary in the receipt;
stop on a boundary violation. No real-ledger command is authorized or executed by this draft repair. Its own local
clone was checked for path, branch and source identity; all mutations stay in that clone or the authorized scratch home.

The later build must retain positive/negative controls at the real Admission/publisher/Support/Workflow/Dispatcher
owners. No seeded accepted state, fake successful ledger entry, replaced integration predicate or hand-built
obligation qualifies its consumer. Local keys/trees are allowed fixture inputs; invalid manufactured histories
are explicitly replay negatives. Report signature, lifecycle, integration, trial-salvage, pending/budget, publication,
tenure/run and cold/warm/checkpoint results at their actual boundaries; RP and A10 case 24 additionally
require asserted equality after derived-index discard, not merely a report of those results. New `/4` receipts bind the exact build stage.
Required unexecuted checks remain blocking for the behavior they qualify; only their accounting can complete.

**Draft-level verification:** source/baseline and branch binding, exhaustive named-core/Addendum-ID routing audit,
question/disclosure/revisit coverage, file-link existence, one-file mutation boundary and `git diff --check`.
These are document integrity checks, not proof of semantic completeness. No full test/model suite, benchmark,
package build or snapshot regeneration is warranted by this document-only delta. The later production builds
retain their repository acceptance workflows; this draft waives none. Probes use one process, `/proc/loadavg` first,
one job while load exceeds 24; no campaigns or real-ledger operator script here.

Reopen affected rows when an owning decision, dependency build, case oracle or required consumer changes; route
contradictions to that owner. Do not repair a missing semantic contract by a new cache, freeze flag, registry or
wrapper in L9g. Stop at the boundary of evidence actually available.

## Repair 1 — dispositions of the Claude check at 10111c64

Verified against revision-203 owners and records; no finding was rejected. “Applied” means this proposed draft
was repaired, not that a test ran or an independent recheck passed. RC6 requires no change.

| Finding | Disposition |
|---|---|
| B1 | Applied R2/R3 RP per-case slice routes, 362af9f equality/journal negative, D36/Q16 A10 case 24 and R8 equality gate |
| B2 | Applied Q01/Q02/Q04 and three R2 rows; weak derivation receipts not reusable until tightened |
| B3 | Applied six individually named A12 rows with exact model outcomes; separate PG adopted-A frame |
| B4 | Applied GL L9g ownership, Q01–Q16 detailing, check/build/check and L9g.2Q before hand-back |
| RC1 | Corrected both i Repair 2 and iv Repair 1 to recorded PASS; read the actual rechecks, not captured filenames |
| RC2 | Applied recorded closeout in R5: ii RN1, i N1–N3, iv RN1–RN4; D13 no required 7a code change |
| RC3 | Rebound source table/manifest to revision 203, four recorded draft blobs and GL blob; cited reading/test identities retained |
| RC4 | Cited tracked F-GR29 record in R3/R5/D13/L9g.1; added §19.4 lifecycle negative/clear/compatibility obligations owed from its build |
| RC5 | R7 carries catalogue rule 4 favouring option 2 and Manual §1.6 favouring option 1; recommendation/interim unchanged |
| RC6 | Verified compatibility with revision-203 ordering/questions; no additional change required |
| N1 | Explicit proposed departure from Addendum's L9c assignment of #43/#44, historical broken-rule reason and owner-recording dependency retained |
| N2 | Corrected A11 #8/#9/#10 labels and preserved separate #80 subject-based condition row |
| N3 | Full PG rows govern; restored new iteration, integration then refused, journal-negative oracle; kept the absence of a retry claim separate from later i T17 |
| N4 | Labelled derivation halves REPORTED PRIOR EVIDENCE and identified 7a's cutover-record frame coverage |
| N5 | Carried after-every-real-ledger/clone-command shadow-boundary duty in R8 for future operator/PG12-Q |
| N6 | D15 carries temporary 7a refusal; D03/D12 carry iii no native-source release and unit trust/loss controls |
| N7 | D23 includes revision-11 check N1/N2/N4/N5 and requires revision-204 recheck dispositions; no presumed closure |
| N8 | D34 records revision-198 F-W1 reruns PASS; revision-11 assembly rerun still owed |
| N9 | R7 records recommendation A for empty-W domain without claiming an accepted change or conservative current guard |
| N10 | PG12-Q is qualification/accounting within PG step 12; no new mechanism or authority |

## Evidence and required disclosure answers

- **Material findings:** the review's B1–B4, RC1–RC5 and N1–N10 are addressed as above; RC6 is consistent.
  No new scientific finding, SERIOUS CHALLENGE or C-L9g question. Inherited challenges, unavailable build evidence,
  exact case ownership and blocked qualification remain material. The prior author report's pending-i/iv claim
  was stale even at its captured snapshot; this repair explicitly supersedes it without rewriting that report.
- **Realized results / gate evidence and null envelope:** inspected reported engineering results and prepared
  proposed engineering detailing for recheck; no scientific result or scientific gate evidence, no new SSDS runtime
  result and no behavioral qualification. Examined revision-203 GL/PG scope, named survey/index/model case text,
  changed sibling readings/test rows, actual i/iv PASS rechecks and closeout records, F-GR29's reported matrix,
  revision-11 check notes, affected Manual/catalogue clauses, original weak test bodies, source identities and PEM
  binding. Static author/custody checks and PEM validation are the only executed probes. Materially unexamined:
  assembled `/4` execution, pending revision-204/7a/F-GR29 build reviews and actual repairs, real ledgers/SD-234,
  chain-scale cost, G4, full regression and independent recheck of this repair. Materiality is whether an omission
  changes permission, expected outcome, evidence applicability, ownership or completion; none of those gaps is
  closed by a count or phrase-presence check.
- **Variants:** one supplied L9g candidate (`10111c64`) repaired into one delivered Repair 1 proposal after the
  Claude check; zero scientific analysis/pipeline/preprocessing/model/parameter variants or runtime experiments,
  no delegates. Selection criterion: owner-faithful repair of the named findings. Data: pinned repository text and
  captured engineering reports, no scientific dataset or held-out reuse. Static probe changes/runs are disclosed
  in the repair report. Lineage includes the original draft and sibling rechecks, whose experiments were not
  rerun or counted as new independent trials; earlier exploration counts remain unknown, so no whole-history
  variant count or model-independence claim is made.

No product retention/projection behavior changes. The reviewer, stakeholder and later assembler can recover case
status, expected owner, dependency identity and omitted evidence from this draft and scratch receipt. Present
inspectability is **agent reports only**, within the requested deliverable; no new product surface is proposed.
