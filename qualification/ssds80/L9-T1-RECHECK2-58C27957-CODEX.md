# SERIOUS CHALLENGES

**SC-L9T1-1 remains open.** Earliest owner: Manual D3, §19.1/§19.5/§19.7 composed with §31.1 G4 and §32.2. The requirement to demonstrate rollback for each subject still conflicts with the absence of rollback for an ex-`UNGOVERNED` subject. SD-226's baseline and fixture-only continuation remain explicit; this review does not qualify those subjects for G4. Batch 10 and plan revision 184 retain T2, W1-W3 and the mixed-origin history for the later Manual batch. In particular, the earlier E-B1 history involving a unit originally cut over from `UNGOVERNED` within a legacy-origin subject remains an unresolved Manual question, not a qualified rollback permission.

**SC-L9f-1 remains open pending the specified G2 workplan amendment and acceptance.** Earliest owner: the G2 register's S-10/template-5 row and the gate-lift plan's L2e reading, not Manual §16.11(g). SD-227 selects option A and preserves the item/principal branches, no-current-uncertainty control, and route-2/C7 exclusions. Item 141 explicitly says the Challenge closes when the register revision is accepted. The existing G2 workplan has not changed in this delta. The revision-number error in note A1 below must not be used to mistake its already accepted revision 9 for this still-owed amendment.

No new independent Serious Challenge is raised. These inherited open Challenges constrain the verdict below; neither is adjudicated by this report.

# Verdict: PASS

**Bounded technical PASS for `c49cbce5..58c27957`, with four non-blocking record-accuracy notes.** R1 and R2 are closed for the described input families; N1 and N2's current claims are corrected. The six SD entries faithfully preserve the supplied recommended answers and their material limits. No new executable regression or blocking semantic defect was found. This is not a statement that every sentence of the records is accurate: A1-A4 identify the remaining corrections.

This verdict covers the two model repairs, their evidence, and the recording of C53-C58. It is not a fresh acceptance of the entire first tranche, an acceptance of a future G2 revision, integration permission, G2/G3/G4 qualification, an F1 lift, deployment approval, or a new authorization to implement. Later relabeling of cases must follow their actual owner and decision, not the blanket label statement identified in A2.

Only this report was written in the supplied repository. Candidate execution and additional evidence are in `/tmp/ssds-l9-t1-recheck2-review` and `/tmp/ssds-l9-t1-recheck2-evidence`. No commit, push, production ledger operation, or communication to another person was performed.

# Findings and dispositions

Locations are relative to candidate `58c2795782b5b88a43df9cbacde71e5e1ae4f2a0`, unless marked external. Asserter: this AI reviewer, Codex/GPT family. The notes are direct textual or executable observations, not incidence estimates.

## A1 — The pending G2 amendment reuses an already accepted revision number

**Severity: low, non-blocking coordination accuracy. Earliest owner: gate-lift plan's revision/next-action record.** `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md:6`, `:6876`, `:7115` call the owed batch-10 amendment “G2 workplan revision 9.” But `workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md:8`, `:12`, `:51`, `:327` already bind revision 9 to S-24/SD-221, accepted on blob `8c0ccd28` at `e68a4a88`.

Use the next distinct revision identity, normally revision 10, and bind its actual frozen artifact when it exists. Do not overwrite or treat existing revision 9's acceptance as batch-10 acceptance. This does not block the present recheck because the same next-action text explicitly requires the **new S-10/S-5/§19 rows**, both-family checking and acceptance; SD-227 also leaves closure conditional. The naming error changes none of the six answers.

## A2 — Not every `proposed` case is a recommendation the stakeholder selected

**Severity: low, non-blocking evidence classification. Earliest owner: batch-10 case-label summary.** `qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md:1193` says the cases labeled `proposed` are recommended branches, now decided, and will become `settled` on G2 acceptance; `:1273` repeats the recommendation description. The newly added `qualification/ssds80/models/cases_gl_cutover.py:273` is explicitly a diagnostic of the **unselected** `needs_equivalence_on_unchanged` alternative, though its harness key is `proposed` at `:279`.

SD-232 selects the exemption, not that alternative. The diagnostic remains useful and now computes the alternative correctly; evaluating it does not adopt it. Qualify the summary and any future relabeling to distinguish selected policy cases from retained alternative diagnostics. No model-output change is needed for this note. It is non-blocking here because SD-232, the neighboring alternative description, and the case's own rationale unambiguously identify the actual choice; no register promotion has occurred.

## A3 — Aggregate counts are fixed, but S-27/S-28's local counts are still stale

**Severity: low, non-blocking evidence accounting. Earliest owner: the round record's local evidence summaries.** `qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md:1602`, `:1608` still report seven S-27 cases, five proposed and two settled. The current case file has **eight**, six with the `proposed` harness key and two settled. At `:1716`, S-28 is still twelve/six proposed; it is **thirteen/seven proposed**, with six settled. The aggregate at `:1268` is correct: **48 = 14 settled + 2 provisional + 32 proposed**.

Update those local counts. The same-family check's F1 explicitly included them, so that note was only partially applied. This is not missing execution: the harness actually ran all 48 cases with zero expected-value misses and zero missing refutations. Historical counts attached to earlier revisions need not be rewritten as tip counts.

## A4 — R1 predates the B4 repair

**Severity: low, non-blocking historical attribution. Earliest owner: gate-lift plan revision 183's repair history.** `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md:7130`–7131 says R1 and R2 were introduced by the B4 and B5 repairs. The permissive `any(e[0] in (subject, *parts) ...)` branch was already present at original candidate `2cb1889b`; the first recheck explicitly explained that B4 made it material as a retained viable alternative. R2 was in the newly added lifecycle helper.

Record R1 as a pre-existing alternative-model defect exposed by the changed evidence claim. The distinct-function observation is true; this correction does not establish a shared mechanism needing consolidation and does not reopen either repaired predicate.

## R1 — Closed in the stated model domain

**Former severity: medium, blocking design-evidence accuracy. Earliest owner: S-27's D4 model/oracle.** `qualification/ssds80/models/cutover_gl.py:320`–323 now requires exactly `(subject, before[subject], after[subject], "MIGRATION")`, excluding its veto. On an unchanged subject, the alternative changes only the exemption. Changed subjects continue through the original exact-equivalence path; unrelated evidence cannot supply the subject judgment, and one invalid judgment cannot invalidate a separate valid one except through the modeled veto.

The six original inputs now give `(False, True, False, False, False, False)`: no evidence, valid subject evidence, wrong class, wrong endpoints, vetoed evidence, and part-only evidence. The same committed case gives `(False, True, True, True, True, True)` on the baseline model. Thus its assertions discriminate the repaired defect.

An additional reviewer matrix exercised all 256 subsets of eight equivalence candidates, two subject endpoint pairs, two carrier kinds, four veto sets and five readings: **20,480 paired baseline/candidate evaluations**. All 4,096 evaluations of the repaired alternative matched the exact-pair/class/veto oracle; the baseline missed 1,264. The other 16,384 reading evaluations had zero baseline/candidate differences. Inputs included an unrelated unit, part-only evidence, a consumer class, `EDITORIAL`, wrong endpoints, reverse direction, a changed-subject control, valid evidence mixed with invalid evidence, and unrelated vetoes.

This bounds the closure to this model's representation of current equivalences and vetoes. It does not qualify production equivalence admission, basis currency, arbitrary malformed Python arguments, or all future combinations of policy alternatives.

## R2 — Closed for both holders, before and during an integration attempt

**Former severity: medium, blocking model error. Earliest owner: S-28's D4 lifecycle helper.** `qualification/ssds80/models/cutover_gl.py:447`–452 now determines review qualification from the current uncertainty and recorded review content. The attempt flag selects `INTEGRATE` versus `PENDING` only after qualification holds. A drifted unrecorded uncertainty takes the item or principal branch even before an attempt.

For a passing review recording `(o,A)`, both holders return `("PENDING", None)` when no attempt occurs and the current uncertainty is `(o,A)` or absent. With an attempt, both return `("INTEGRATE", None)`. With current `(o,B)` unrecorded, the item waits on `REVALIDATE(review)` and the principal ends `4 review lost`, regardless of attempt. A modeled restoring re-review restores qualification; `NO_PASS` preserves the existing pending-domain guard.

The new six-output discriminator passes at the candidate and fails at the baseline. A reviewer matrix of four recorded/current uncertainty values (including none and a different obligation), two review outcomes, two attempt flags, two re-review flags and two holders exercised **256 paired evaluations**: candidate misses zero, baseline misses 46. The real owners were read directly: `Workflow.review_records_uncertainty`, `_review_revalidations`, and `ContractCandidate._extra_end`. Their source is unchanged in this delta. The focused real-Admission L9b tests also pass. No state-only model result is claimed as independent proof of derivation, dispatch, or issuability.

## N1/N2 — Current claims corrected; historical reports remain historical

N1's unsupported `sat` rationale is removed from the model docstring, the round's C57(d), and the external questions draft. The equal-revision judgment is explicitly possible; the exemption is a choice, not a consequence of §4.4. SD-232 accurately records that choice as decided, not pre-existing owner text. The source's `proposed`/unaccepted terminology is read under the batch header's still-owed G2 acceptance, subject to A2.

N2 is closed for the current batch disclosure: the bindings at `qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md:1309` distinguish no **empirical scientific** result from realized synthetic diagnostics. The supplied latest same-family check gives its diagnostic envelope. Earlier external reports' historical “no realized results” wording is not retroactively made true or claimed to have been edited. Their executions remain realized evidence, and the present disclosure supersedes that interpretation when they are reused.

# Decision-record check

The comparison basis is the supplied revision-4 questions draft, batch-10 recommendations, item 141's quoted selections, and the handoff's statement that all recommendations were taken. The full historical question dialog was not independently available or authenticated in this review. This is a faithfulness check against supplied evidence, not a new stakeholder decision.

| Answer | Recorded meaning checked | Result |
|---|---|---|
| C58 / SD-227 | Option A; item revalidation versus principal end; no-current-uncertainty control; route 2/C7 unchanged; single-object member; register change and subsequent acceptance required for Challenge closure | Faithful; SC-L9f-1 still open |
| C53 / SD-228 | Shared forms and baseline/quiescence structures, reconstruction minimum/defaults, subject's own legacy baseline; unit-origin restriction provisional; T2 carried | Faithful via explicit incorporation of batch recommendations, including exact locators/full commit identities |
| C54 / SD-229 | New system ID at signed fixture genesis; name delegated; prior systems retain refusals; upgrades remain with `RULESET_ADOPTION`; F1 unchanged | Faithful |
| C55 / SD-230 | Signed designated-human record supplies decision/attestation; ordinary subject gates; project approval remains outside SSDS | Faithful; no G4 qualification claimed |
| C56 / SD-231 | Departing native subject's domain `cutover_holders`, refusing absent designation | Faithful |
| C57 / SD-232 | Migration only, subject pair, separately governed change other than carrier, selected unchanged-tree exemption; W3 carried | Faithful; (d) explicitly a decided proposal, not existing owner text |

Batch 10's “decided” status is justified by those recorded choices. It preserves two provisional cases and later Manual questions. Plan revision 184 retains unintegrated status and requires the new register rows to be checked by both families and accepted. A1/A2 prevent a blanket “every recording detail is accurate” answer. They do not supply grounds to infer that any new register amendment already governs.

No unrelated meaning change was found in the six-file delta: two model files, round text, decision record, plan text, and a byte-identical committed copy of the previous GPT report. Production code/tests, Manual, catalogue, G2 register, protocol source, distributions, Core, release state and root PEM are unchanged. The earlier B1-B5 dispositions are not newly requalified wholesale; their existing scope and residual limits remain recoverable in the committed first-recheck report.

# Identity and authority binding

Reviewer: Codex, GPT family, engaged under the requested **gpt-6-astra** identity. The host's underlying model identifier was not independently attested by a tool. No delegate was launched. This context did not author the candidate. It used the software-design skill and pinned SSDS falsification-review procedure. Shared source, fixtures, harnesses, Python/Git, prior reviews and inherited framing limit epistemic independence despite family separation from the Claude author/checker.

Governing SSDP: **7.2.1**, fixed by the task and plan. Candidate `source/` is Git-identical to public-source ref `aaeaf8b6b2121b9fb8aba31917c8265649c43954`; the release owner records recovery `efdd1b59a7592b1cecef0a0013c35b54a7a6315d`. These are protocol identities, not SSDS 8.0 gate acceptance.

| Object | Exact Git identity |
|---|---|
| Supplied repository HEAD | `1232260eb28509d137ff148ef0db59d4a569387f` |
| Recheck baseline | `c49cbce5857dfca992dd6f97b8d94f70ea77972d` |
| Candidate / detached `claude/l9-t1` tip | `58c2795782b5b88a43df9cbacde71e5e1ae4f2a0` |
| Candidate tree | `c427960d96ba786bd362c827f16438111831e6a6` |
| Gate-lift plan revision 184 | `33ac231d38fb1f086305ccce2181d4011190b917` |
| G2 shadow workplan, existing revision 9 | `ff133c5dbc51d7e2df50b0e4f03f95b164387c29` |
| Manual | `38f75696a94a3eb8565fccb3f09f2eba6bbc09c9` |
| Catalogue | `90bf3eae031966bc7f2324082428ef33c381fd46` |
| Stakeholder record | `2e98a6724437bb7e6820b09875773833863ce54c` |
| Stage S round | `91fdf7f3ad87a673ed63aad0cb4dc768f07e5fd4` |
| Cutover model | `6423a39255a6b5e61de96b0d6bea54286ab60f2f` |
| Cutover cases | `3787d7d58bc63c6cd1029140dd1ac1101a6a7664` |
| Release state | `1ba0135f3d34930867041b01fa48f1130970456a` |

The four delta commits are `f53b90b3`, `bf86ff31`, `6f39f2bb`, `58c27957`. Fetch and checkout occurred only in the isolated clone.

External inputs under `scratch-l9-2026-11-20/`, SHA-256:

| Input | SHA-256 |
|---|---|
| `CODEX-HANDOFF-L9-T1-RECHECK2.md` | `0eb3e89091ea1ececf7271b21402392d7ca222d0cc6cf6cda7c30c710b1fb612` |
| `l9-t1-recheck2.bundle` | `d33e7706c5b505d626b14bcb8637e85285c122c7f1fd929ea2d86af4c044c87c` |
| `CODEX-L9-T1-RECHECK.md` | `ce709dbcd8b55719ee82245607fd33e0c81db2dd5d90c054b59be6dda009ac3a` |
| `l9f/check-f53b90b3.md` | `de8f8dbfbc013f7a922b13dedfc40e986d1fd3efdafd9cddfcf2215d2b833e73` |
| `l9f/questions-draft.md` | `069fe464cefe9be3a47f61b180cf972332a4667df3f8f97b94fba4d0d46809ef` |

# Executed checks and limits

Interpreter: `/tmp/claude-1000/ssds-runtime-20261115/bin/python`, with `-B`; harnesses used `-I`. Tests ran from the clone's `orchestrator/` with `PYTHONPATH=src`.

| Check | Observed result |
|---|---|
| `-m unittest tests.ssds.test_gate_lift_l9b tests.ssds.test_fitness` | 54 tests passed (19 L9b + 35 fitness), no skips |
| `run_models.py --seeds`, from `qualification/ssds80/models/` | Exit 0, seeds OK; cutover 48 cases, zero expected-value misses, zero missing refutations |
| `finding_inventory_check.py` | Exit 0; zero headings absent under its parser, not corpus-completeness proof |
| Reviewer `probe.py` | 20,480 equivalence and 256 lifecycle paired evaluations; candidate assertions pass; exact new cases pass on candidate and fail on baseline |
| `source/project_engineering_memory.py` on the extracted exact accepted publication | Schema 1 valid, five families, zero notices |
| `source/release_state.py` | Release state coherent |
| `git diff --check c49cbce5 HEAD` | Clean |
| Git identity/delta checks and `cmp` of previous review | Six-file delta as described; protocol source matches pinned owner; no production/Core/root-PEM change; previous review copy identical; isolated clone clean |

Raw logs and reviewer probe source remain at `/tmp/ssds-l9-t1-recheck2-evidence/{models.txt,focused-tests.txt,probe.py,probe.txt,cutover_gl_baseline.py,accepted-pem.md}`. The decisive inputs/results are preserved in this report so its meaning does not depend on temporary files surviving. A preliminary ref lookup tried `main` in the fresh clone and failed because only `origin/main` existed there; the corrected lookup matched original local `main`, and ancestry/basis validation succeeded. This was an environment lookup error, not a candidate failure.

Not rerun: full SSDS, Core, protocol/package acceptance, the historical 15-mutant campaign, and prior renderer/principal probes outside the focused test module. There is no protocol or product-source change requiring a new repository-wide release acceptance cycle for this recheck. No real/live ledger, production deployment, slow/live sandbox, scaling/cost qualification, later L9c-L9g/7a/7b implementation, or scientific D1/D2 validity was examined. SC-F1/SD-222 and earlier no-envelope/stale-HAS/nonqualifying-peer residuals retain their previous scope; none is silently closed here. Prior runs are historical evidence, not fresh execution at this tip.

## Project-memory applicability

The memory-bound plan and SD-144 select integrated `main@af02a1ac6236e51e99fec3b981f88c0fa3317699`, PEM blob `e389eea6f0820760d7fe8e0b9ea1d7e4b923b621`. Original `main` and clone `origin/main` resolve there. I validated the exact publication and searched canonical metadata for all five families. No branch overlay is composed. Coverage is `UNINITIALIZED` for SSDS lineage; imported bindings remain `REVIEW_REQUIRED` and confer no authority. Bounded history intake covers the prior findings, repair/check chain, current decision entries and the already accepted S-24 revision. It does not prove absence of other history.

```yaml
pem_basis:
  accepted_project_state: af02a1ac6236e51e99fec3b981f88c0fa3317699
  accepted_pem: e389eea6f0820760d7fe8e0b9ea1d7e4b923b621
  candidate_overlay_semantic_candidate: NONE
has:
  - id: DS-001
    disposition: APPLICABLE
    reason: Evidence-only proxy warning; testing and Manual owners independently bound the claims.
  - id: FF-001
    disposition: NOT_APPLICABLE
    reason: No immutable bootstrap publication.
  - id: PC-001
    disposition: NOT_APPLICABLE
    reason: No protocol successor or frozen-resource mutation.
  - id: SP-001
    disposition: NOT_APPLICABLE
    reason: No source-to-package router repair.
  - id: SP-002
    disposition: NOT_APPLICABLE
    reason: No self-referential release publication.
```

No PEM mutation, capability promotion, lifecycle closeout or active-plan retirement is performed.

# Required disclosures

**Material findings, including tools/agents:** no new blocking finding; R1/R2 closed, N1/N2's current claims corrected, four low-severity accuracy notes A1-A4. SC-L9T1-1 and SC-L9f-1 remain open under their stated limits. No agents were launched and no delegated answer is missing.

**Realized results / gate-evidence null envelope:** yes. This work ran and reviewed executable diagnostic and test results and prepares bounded technical gate-supporting evidence. No empirical scientific result or dataset was produced. Materiality was whether a result could change the repaired equivalence/lifecycle behavior, the selected C53-C58 meaning, the evidence's interpretation, or a Challenge/acceptance boundary. The inspected predicates, records, owners and executed checks are listed above; the materially unexamined areas are explicitly retained in the limits. D1/D2 authority is not used for a consequential scientific judgment. Synthetic diagnostics are realized evidence, not evidence of production qualification.

**Variants, selection, data and lineage:** two executable cutover-model variants were evaluated: baseline `c49cbce5` and candidate `58c27957`. One production-source candidate was executed in the 54 tests; production source is identical across the recheck delta. The reviewer matrix used 4,096 equivalence input configurations across five readings (20,480 paired evaluations) and 256 lifecycle configurations, plus four executions of the two committed discriminators across the two model variants. These are overlapping synthetic checks, not independent empirical trials. The committed full harness separately evaluates its existing case/readings and seeds; its 48 cutover cases are not 48 new model variants.

Selection was targeted, after reading the prior counterexamples and repairs: exact/mixed/invalid equivalence sets, veto sensitivity, changed/unchanged revisions, and attempt/qualification/restoration combinations. There is no held-out dataset or held-out reuse. No input or failing result was discarded, no candidate implementation was edited, and no empirical or selection-independent generalization is claimed.

This review resumes the supplied GPT-review lineage and reads the latest Claude check; it does not count their executions as rerun or independent. Historical lower bounds retained from the bound first-recheck record include L9b revisions 1-4, batch-10 revisions 0-4 plus later repairs, and 15 reported revision-3 mutants (including earlier mutants/retargetings, not an additional 27). The current delta adds four commits but only one repaired executable cutover-model state relative to its baseline; commits are not trial counts. Complete historical search counts and deduplication of unrecorded author/checker attempts remain unknown. No product retention/projection change was made; this report retains the decision-relevant observations and routes to raw diagnostics.
