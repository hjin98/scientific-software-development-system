Governing SSDP version: 7.2.1.

# Independent different-family P2 Review of `cc7117f5`

**Overall: NO-PASS. A — gate-lift plan: PASS. B — Stage S and G2 workplan revision 5: NO-PASS. C — Manual amendment A11: NO-PASS.**

Completed 2026-11-04. Reviewer: GPT-family Codex, engaged by the SSDS 8 stakeholder on 2026-11-03 ("Run Codex now"), resumed by the stakeholder on 2026-11-04. The stakeholder identifies the authors as a different model family. This is the independent P2 technical Review, not stakeholder acceptance. There are three blockers: GB1, GB2 and GC1. GB2 includes a **SERIOUS CHALLENGE to the accepted Manual's loss-boundary binding semantics**.

The repairs materially improve the candidate. All 16 independently selected mutants from attempt 1 are now killed. The base/overlay candidate union, mixed candidate/decision routing, normative-notice coverage and ordinary next-iteration snapshot case are repaired. Those results do not close the post-answer realignment lifecycle, adjudicate the conflicting loss-boundary meanings, or establish that A11's integration text enforces everything its model enforces. A new, non-equivalent mutant survives all 281 focused cases and demonstrates the last distinction.

## 1. Scope, custody and governing owners

The governing prompt is `qualification/ssds80/GATE-LIFT-P2-REVIEW-HANDOFF-SSDS-8.0-CC7117F5.md`, blob `5975f17d0b4936b506f5686ca791a99e71369f9d`, at checkout HEAD `c547e8235c76de8c8753e454aedafa81b9793776`, branch `ssds-8.0-graph-native-architecture`. It supersedes the earlier handoff. Repository text, same-family checks and previous scratch are evidence, not tool authorization or acceptance.

| Object | Bound identity |
|---|---|
| Reviewed semantic candidate | `cc7117f5b595c8b720251bde37f5a8afc5314fc3` |
| Accepted G2 revision-4 comparison commit | `734d82edf4a90b722dcb912bb1407af8c7c6b715` |
| Accepted revision-4 workplan blob | `5c73256ec58452a3d961e0459fe78e29db5506b0` |
| Candidate gate-lift plan blob | `72153265ec3967bc23f7ce345e7fc66f26b9ec31` |
| Candidate G2 revision-5 workplan blob | `3e341d7c89e26fe461765ea7d03b13af77578adb` |
| Stage S round blob | `fbcdf8575b04a3497989a1cc442e47a36db71fcf` |
| S-10 revision-4 blob | `15660959ba08029f28062078d5bb91ca9170f3ef` |
| A11 revision-3 blob | `ab2389d0e0852674b8bea0360a8d0481a6b4a7b3` |
| Accepted Manual, A1-A10 | `438cb113b155c2e79715430338a543615fa7f143` |
| Mechanism catalogue, binding only through the register | `90bf3eae031966bc7f2324082428ef33c381fd46` |
| Stakeholder decision record through item 94 / SD-134 | `d37265dd5378147f787c4e073742cd6281dd4257` |

The candidate contains the plan's revision-7 header. HEAD adds the replacement handoff and revision-8 freeze/status/history text, including the repair summary. I read that supplement separately; it does not substitute HEAD for the candidate models or proposed mechanisms. File-and-line findings below refer to `cc7117f5` unless an accepted owner is explicitly named.

`PROTOCOL-RELEASE-STATE.yaml` resolves SSDP 7.2.1 to public source `aaeaf8b6b2121b9fb8aba31917c8265649c43954` and recovery `efdd1b59a7592b1cecef0a0013c35b54a7a6315d`. The D3 entrypoint is `source/roles/software-design/SKILL.md`. Applicable architecture, abstraction/concretization, workplan, testing, semantic-definition and PEM owners read in attempt 1 remain unchanged. I reused those reads, the accepted Manual and the applicable stakeholder decisions, and inspected the entire changed-file delta from `e0610200` to `cc7117f5`, particularly repairs `57512b06` and `cc7117f5`. There was no completed attempt-1 verdict to inherit.

## 2. SERIOUS CHALLENGE and blockers

### GB2 — SERIOUS CHALLENGE: a register rule chooses between incompatible accepted loss-boundary meanings

**Files:** `qualification/ssds80/GATE-LIFT-STAGE-S-S10-DRAFT.md:181` and `:410`; incorporated by `workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md:240`. **Earliest owner:** the Manual's D3 owner, specifically `orchestrator/docs/ssds-8.0-architecture.md:1091`–`:1095` (§16.11(e)) and `:1858` (§32.2), with stakeholder disposition. This is one blocker and one Serious Challenge, not two findings.

S-10 explicitly recognizes a conflict, then selects `stale`, followed by loss/frame `review required`, followed by `current`. Its justification is that stale is the stronger response and the reading fails closed. That is a plausible proposal, but the governing texts do not select it:

- §16.11(e)'s `current iff` clause permits a non-stale binding whose owner is valid now at the bound content; its loss clause appears under `review required otherwise`.
- The same section's concluding loss statement, and §32.2, say a loss-crossing interval stays review required until reconciliation.
- The stale clause independently requires stale after a retained accepted owner change. S-10 puts that ahead of loss, although the unconditional loss statement does not say to do so.

**Concrete trajectories:** bind entry E to valid owner content A at position 0; cross a recorded loss boundary; retain a later valid owner at A, without a reconciling publication. The literal current clause and unconditional loss clause yield different states. If retained history instead proves a valid change to B, the stale clause and unconditional loss clause disagree. The candidate model returns `REVIEW_REQUIRED` and `STALE`, respectively. These choices affect binding health, dependency identity and whether reverse-impact coordination is derived; they are not display synonyms.

**Disposition:** route the precedence decision to the real D3 owner and reconcile all applicable statements. SD-120's clarification batch is a destination, not a decision accepting this newly identified ordering. SD-133 settled the separate recurrence conflict, not this one. Until resolved, the affected row cannot be accepted as a faithful realization of all current meanings. A bounded exclusion with an explicit fail-closed owner route would also avoid implementing an unaccepted choice. This Review does not choose a new precedence or reopen unrelated Manual doctrine.

### GB1 — realignment can remain required after its only coordination decision has been consumed

**Files:** `workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md:216`; `qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md:29`; `qualification/ssds80/models/intake_gl.py:39`; `qualification/ssds80/models/cases_gl_intake.py:69`. **Owner:** Stage S's S-1 lifecycle/register design, constrained by Manual §18.4 and SD-113 (`qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md:673`). Weakening the restoration duty would require the D3/stakeholder owner.

SD-113 requires restoring both admitted structure and the declaration to the pre-adoption value and explicitly says the obligation's discharge needs an integration. S-1 instead derives one coordination key `(REALIGN, (a, k))`, answered by the first decision naming it. The replacement model correctly computes that answer from matching admitted decision keys. This repairs M01's passed-in flag, but not the lifecycle after an unsuccessful answer.

**Concrete trajectory:** admission a adopts key k from A to B. A later adverse disposition is upheld, so realignment is owed. The principal answers its coordination decision with `CHALLENGE` against the upholding. That challenge is dismissed. The upholding still stands; a is still the last admission setting k; both structure and declaration remain B. No restoring item was created by this answer. The same coordination key remains answered, and the proposal specifies neither a new restoring route nor a waiting route that resumes after dismissal. The supplied model returns that same key with `answered: true`; it has no challenge-outcome/restoration lifecycle input.

An answered **decision** can legitimately stay answered. The defect is treating that answer as the entire route for a **restoration still owed**. Borrowing §16.11(e)'s one-shot reverse-impact decision pattern does not establish SD-113's integration-dependent discharge. Manual §15.5 explains why the existing decision is consumed; it does not derive a successor here. The G2 register's existing post-answer chain at line 130 applies to an item route keyed by condition and item revision; S-1 instead introduces the absorption/key identity, and this CHALLENGE branch creates no restoring item to inherit that chain. An optional future human-authored repair is not the missing derived route.

**Required repair:** define the post-answer handoff through actual restorative work or an explicit valid waiting/escalation route, including unsuccessful challenge and unsuccessful amendment trajectories. Keep the existing termination rules for later authored/adopted values and relief of the upholding. Do not blindly redispatch an answered decision or add a generic discharge latch. Add a temporal case that distinguishes a matching decision from fulfillment or continuing routing of the restoration duty. M01 being killed is insufficient evidence for this property.

### GC1 — A11's integration guard checks typed coverage but omits the model's renewed independence check

**Files:** `qualification/ssds80/MANUAL-AMENDMENT-A11-PROPOSAL-SSDS-8.0-INTAKE-MIGRATION-EXTERNAL.md:136`, `:138` and `:232`; `qualification/ssds80/models/a11_model.py:173`–`:194`; `qualification/ssds80/models/cases_a11_model.py:256` (late-offer cases). **Owner:** A11's proposed D3 edits to §8.3 step 7 and §5.10, then their Stage S realization.

The revised Manual text correctly re-reads required items at integration and routes a refused pending integration to a new iteration. Its new integration condition, however, refuses only when a relied-on passing judgment **lacks typed acceptance of a currently required path**. At the earlier review admission, independence was checked against the paths required then. Accepted §5.10(f) fixes the independence classification at admission; it does not automatically reclassify an old judgment when an offer arrives.

**Concrete trajectory:**

1. Candidate X changes `a.py` to blob A. No offer shares it. An otherwise eligible agent review passes, carrying `offer_acceptance = {a.py}`. The proposed schema does not forbid extra accepted paths; the supplied late-offer test itself uses advance path acceptance in its human control.
2. A human offer giving `a.py` blob A is recorded before X integrates, without an independent `ABSORB` (a standing `REJECT` also suffices). X leaves it unnamed. The path now requires unknown-author/human review.
3. The old agent judgment already contains the typed path, so A11's added integration refusal does not fire. The named-offer guard is empty. No content changed, and no specified basis entry invalidates the old judgment. The earlier independence classification stays fixed.

The **candidate model is stronger than that text**: `integrate_later` calls all of `review_admit` again, including human/attestation and snapshot-author checks, and returns `NEW_ITERATION`. Independent mutant M17 replaces only that second check with the typed-path coverage condition actually stated in the new integration sentence. It passes all 281 focused cases, yet returns `ADMIT` for this agent counterpart of the existing human control. The unmodified model admits the initial agent review, then returns `NEW_ITERATION`. This is a witnessed specification/model mismatch, not a claimed production exploit.

**Required repair:** make the integration prerequisite preserve the full independent acceptance required for every item in the integrating state, with an explicit relationship to admission-fixed classification. Alternatively, define and enforce an equally sufficient rule that prevents advance typed acceptance from satisfying a newly arising human-only duty. Do not silently obtain the missing rule from the helper's second call. Add the agent-with-predeclared-path control, retaining the valid human control, late-offer and lapsed-ABSORB cases, and the existing §10.4 new-iteration route.

## 3. A — planning completeness and authority: PASS

No GA blocker was found. This is a planning-scope PASS, not Stage D readiness: B/C remain NO-PASS, P1 remains separate, and P3 remains the stakeholder's decision.

The following deferred work has an explicit destination in the candidate plan:

| Deferred requirement | Plan destination |
|---|---|
| SD-70 task-result/integration gate, promotion/restoration/carve-out, mixed modes and multiple repositories | L3, L8; interim refusals in §6 |
| SD-71 rebase and collateral-regression checks | L4 and L5, with Phase F §3.2 as detailed owner |
| SD-72 replacement of F42's interim adoption rule | L5 and §6 |
| SD-73 fences, settlement, publisher and crash/re-application cases | L6, L7 and §5's groups 4/5 |
| SD-79 check-execution parameters and new closed objects | L1 and L3 |
| SD-103 cases requiring admitted known-author integration | §5 groups 2/3, then L9; conditional `PLAN_ACCEPTANCE` overlap remains with its separate owner |
| A10 D4, discriminators 1–24 and A10-R1–R4 | L2, §5; frame/rebase cases explicitly also require L4 |
| Phase F F38/F41, deferred 5e/5f/6f/6g, salvage/result and kept-fence checks | L3–L7 and §5, with unexecuted portions retained |
| Phase G intake objects/base after overtaken integration, classifier version, post-genesis mode and integration-dependent pieces | L8 |
| Phase G cutover enactment/rollback and group-7 cases | L9 hand-back to Phase G step 7b |
| Still-refused work and Q-F6(ii) | §1 exclusions, §6 fail-closed rules, L10 disclosure with owner |

The plan retains external/pilot/campaign and unresolved owner work rather than claiming it closed by this round. Its §9 repair history is consistent with the final boundaries. SD-131 permits Stage S before P1; P1/P2/P3 must all precede Stage D. SD-130 makes fresh SSDS memory a separate publication task on `main`. SD-134 permits drafting and reviewing A11 now, not accepting it. The plan does not grant real-ledger access, an F1 lift, credentials, a push, a campaign or live-agent operation. L7 uses scratch repositories; existing refusal boundaries remain until the relevant implementation and qualification.

## 4. B — row fidelity, repairs and unchanged scope

G2 revision 5's diff from accepted revision 4 is confined to its announced header/status changes, recurrence rows, new gate-lift/S-10 block, phase row and §8 status material. The other accepted rows are preserved. The proposed row labels do not themselves accept the catalogue or authorize implementation.

| Area | Review disposition |
|---|---|
| S-1 realignment | Matching-key answer derivation repaired; GB1 remains on the post-answer lifecycle. |
| S-2 absorption target | Exact target/basis, changed-path restrictions and human disposition preserve SD-115's boundary. M02 is killed. |
| S-2b echo | Foreign-value echo cannot author quarantined structure; untouched/rebased content remains distinct from adoption. M03 is killed. |
| S-3 intake steps | Classification/disposition separation and waiting case preserve SD-116; old classification cannot answer new intake. M04 is killed. |
| S-7 external consultation | Initial/unqualified/optional-age triggers and keyed advisory newer-revision decision are coherent. Exact age boundary is discriminated. |
| S-8 adoption set | Recorded element form, canonical sorting, duplicate-key refusal and rebase identity constraints preserve SD-69/SD-111. |
| S-9 INCOMPLETE | Conformance class, not a result outcome; in-place schema choice remains expressly for L1/stakeholder. |
| S-10 reader, occasions, slots and recurrence | Retains derived-reader corroboration, freshness/revalidation, required human acceptance and SD-133's detecting-record keys. No promotion by memory presence. |
| S-10 candidate union | Fixed: either base or overlay can retain the stronger path. Retirement/downgrade no longer removes the base owner-bound candidate. Typed base retention and normative notices are now exercised. |
| S-10 mixed-result route | Fixed: a principal decision with a plan-unit candidate takes route 2. The candidate alone cannot bypass human uncertainty acceptance. |
| S-10 loss-boundary binding state | GB2; classification cannot be settled by register ordering alone. |

The foreign default remains conservative pending A11 and the separately authorized repository identity. The round correctly routes S-4/S-5/S-6 and the genesis mapping to Manual D3. It missed the D3 resolution needed for the loss-boundary ordering. Its model evidence is design evidence only; A10's real-owner discriminators remain owed, including the declared unmodeled portions.

## 5. C — A11 repairs, other design points and open decisions

The ordinary late-offer/lapsed-ABSORB route is improved: refusal now leads to §10.4's new iteration, not an invented `REVALIDATE`. GC1 concerns a narrower remaining bypass and the mismatch with the model. The snapshot exception now uses the obligation, so later tasks of the same work can use it; the author's inclusion is placed in §5.10(b). Partition/new-obligation costs and extra iterations from parallel snapshots are disclosed. Same-path/same-blob coverage is discriminated: an unrelated absorbed offer cannot suppress the required item. The original M11 is killed.

Reconstruction status has a definite recorder, qualified human/cutover-holder fallback, minimum over counting records, per-unit equivalence transport and scope boundary. Units crossing modes are judged on their subjects; required source/domain release and NATIVE cutover/rollback conditions remain. These changes supply the status predicate SC-G2's separate amendment needs. They do **not** settle SC-G2's threshold or reliance rule or close that challenge.

Repository identity is a human-gated exact-locator list read at the qualified head. Fork disjointness protects every earlier list and later re-addition, including forks of forks. Link failure produces `NOT_ACCEPTED`, preserving a consultation answer. Self-asserted identity and migration costs are disclosed rather than treated as proof that a ledger governs a repository. The PEM root comparison uses this list, not a normalization of the misleading genesis project label. SD-130's fresh SSDS memory and a real-ledger identity append remain separate acts; neither was performed or authorized by this Review.

Quotation check: all 11 complete `Accepted:` quotation strings match the bound Manual. The twelfth explicitly abbreviates genesis text with an ellipsis; its prefix matches and is not presented as a complete quotation. The proposed D3 decisions are placed in Manual sections, with mechanism detail in §4.11. GC1 is a material omission within that proposed D3 text.

A11 §9 has ten substantive choices plus item 11, the Review engagement already authorized. Their disposition is:

- Decisions 1–4 distinguish offer handling, ABSORB from rework, named-content authorship, and whether to derive a carrier. The human-review and non-derived-carrier costs are visible. Decision 1 is not yet decision-sufficient as an enforceable design because of GC1; the new-iteration cost is now stated honestly.
- Decisions 5–7 expose human status recording, minimum-versus-designated-actor combination, and direct unit transitions. The unavailable-lower-author stall and common human source for status/cutover are disclosed. These are stakeholder choices, not implicit technical acceptance.
- Decisions 8–10 expose lifecycle identity versus policy, schema treatment, and whether/when to append this repository's identity. The proposal admits that new kinds exceed earlier in-place correction precedents. If in-place schema changes are selected, reconcile that exception explicitly with Manual §3.6's schema-migration rule; record absence alone is not authority. L1 confirmation and a separate real-ledger authorization remain required.

No new blocker was established for the status, mode-transition, repository-identity or foreign-root proposals within the examined design scope. This does not qualify their implementation.

## 6. Executed evidence and repair discrimination

All resumed-run scratch is under `/tmp/ssds80-gate-lift-p2-cc7117f5/`. The earlier harness was copied there and retargeted; it did not execute or mutate the old candidate. The new candidate was extracted with `git archive cc7117f5`. Python was `/home/samjin/miniconda3/bin/python`, version 3.13.13; `TMPDIR` was the new scratch `tmp/`. This avoids the earlier attempt's initial Python 3.10 limitation and confines subprocess bytecode/temp output to scratch.

The prescribed command, from the copied candidate's model directory, was:

```text
TMPDIR=/tmp/ssds80-gate-lift-p2-cc7117f5/tmp /home/samjin/miniconda3/bin/python -B -I run_models.py --seeds
```

It exited 0 with `seeds: OK` and final `OK`. Historical/refuted readings in its log deliberately show failures; those are not settled-baseline failures.

| Focused module | Cases | Refuted case/reading pairs | Settled misses / missing refutations |
|---|---:|---:|---:|
| `cases_gl_intake` | 37 | 11 | 0 / 0 |
| `cases_gl_offer_mode` | 21 | 4 | 0 / 0 |
| `cases_gl_external` | 16 | 4 | 0 / 0 |
| `cases_gl_adoption_result` | 14 | 4 | 0 / 0 |
| `cases_gl_pem` | 94 | 37 | 0 / 0 |
| `cases_a11_model` | 99 | 30 | 0 / 0 |
| **Total** | **281** | **90** | **0 / 0** |

The 16 prior mutations were rerun individually against all 281 cases (4,496 mutant/case evaluations). M01's anchor was retargeted from the old passed-in flag to the returned derived answer; M11's anchor was retargeted to the revised giver-selection expression. Their semantic alterations were unchanged. All 16 were killed, with no execution errors: answered-state, target basis, echo, classification age, reconsult boundary, duplicate adoption key, missing execution, endpoint-only owner history, foreign owner matching, normative notices, unrelated offer coverage, scope transport, domain release, fork history, owner-bound cap and partial typed acceptance.

M17 was independently added after inspecting the repaired integration text. It survived all 281 cases (281 additional mutant/case evaluations). Its distinguishing witness was then constructed and is explicitly post-hoc, not an independently held-out acceptance corpus. There are **17 executed mutants: 16 killed, 1 surviving**, and **4,777 mutant/case evaluations**. The candidate's baseline has zero focused failures. The model defect-evidence remains bounded by the fields and states represented; a matching expected value is not independent proof of the expected value's authority.

Scratch evidence routes:

- `baseline.log`: complete prescribed-suite output.
- `review_checks.py`, `focused-baseline.json`, `mutation-results.json`, `mutants/M01/`–`M16/`: reused harness, exact alterations and individual outcomes.
- `new_mutation.py`, `new-mutation-results.json`, `mutants/M17/`: new mutation and outcome.
- `probes.py`, `probe-results.json`: realignment trajectory, repaired union/routing/snapshot controls, loss classifications and late-offer preacceptance witness.
- `quote-check.json`: accepted-text anchors.

These are local scratch artifacts, not committed qualification custody. The decisive trajectories and results are reproduced above so the verdict does not depend on scratch survival. The author's and same-family checkers' other mutation campaigns were read as evidence claims, not rerun or counted as independent executions here.

## 7. Historical applicability, notes and evidence limits

The project-governed accepted/base memory remains `main` at `af0455753e20ee54a969c844872e29e270007211`, PEM blob `1561797125622f355f84eb27319f87e8fa4227d9`, identical to the candidate with no changed overlay. The prior read of its schema-1 root, canonical metadata and DS-001 remains applicable; the prior read-only schema validation reported five families, zero notices. Coverage is PARTIAL, and this inherited protocol-project memory is not P1's reconciled SSDS publication.

Task-local HAS: DS-001 is applicable as historical evidence against substituting design-model success for real-owner qualification, independently warranted by current testing/Manual owners. PC-001 is applicable only to preservation discipline already required by G2 §2/§5.1, not as transplanted protocol authority. SP-001, SP-002 and FF-001 are not materially applicable to this review-only task: no router regeneration, bootstrap or release repair is performed. Partial coverage does not prove that other project history is absent. P1 remains open and is not silently completed by this applicability assessment.

Non-blocking notes:

1. The G2 document retains an `accepted` header while identifying revision 5 as proposed in its status block. Read the bounded revision-4 acceptance, not the header alone; normalize the metadata before automated consumers use it.
2. S-7's statement that adverse consultation does not retrigger should distinguish immediate status-only retrigger from the separately enabled age trigger. The exact policy boundary is tested and the default is unset.
3. The plan's "none of the stakeholder's" open-question marker concerns drafting directions Q-L4/Q-L5. It does not answer A11's acceptance choices, P1, P3, or this Review's blockers.
4. Some history still names older draft revisions/case counts. Current executed totals above take precedence for evidence accounting; historical counts are not added to them.

Not checked or claimed: production Admission, Derivation, Dispatcher or persistence behavior; real ledgers or SSDS homes; credentials/signatures; F1 or gate lifting; campaign qualification; P1 publication; SC-G2's separate reliance amendment; comprehensive Phase F/G requalification; runtime availability, completeness or security of external repository consultations. No sibling-checkout access, live agent, network publication or scientific claim validation was performed. Full production tests, package builds and generated-distribution acceptance were not invoked for this review-only artifact. `source/`, `dist/` and `orchestrator/` are unchanged between the accepted comparison commit and this candidate; the review does not modify them.

Review independence is model-family independence as engaged by the stakeholder, not independent production evidence: both author and reviewer reason over the same Manual, helper abstractions and local tools. GB1 is a source-level missing-lifecycle trajectory with a bounded model witness; GB2 is an accepted-owner contradiction; GC1 is a proposed-text/model mismatch with a surviving mutant. None is mislabeled as a runtime observation.

## 8. Decision and mutation boundary

P2 does not pass for `cc7117f5`. Resolve GB2 with the D3 owner, close GB1's restoration lifecycle, and make A11's integration text and its independent-acceptance guarantee agree (GC1). Re-review the resulting bounded delta and its discriminating cases. Do not treat prior mutation kills or this plan-only PASS as acceptance of G2 revision 5, A11, implementation, or a real-ledger operation.

This record was written early as an explicit incomplete checkpoint and refined into this completed Review. It is the only repository file authored by this resumed run. Existing untracked dotfiles/directories present at resumption were left untouched. Scratch is confined to the requested new directory. Candidate-delta and review-file whitespace checks pass; final tracked and staged diffs are empty. No commit or push was made.
