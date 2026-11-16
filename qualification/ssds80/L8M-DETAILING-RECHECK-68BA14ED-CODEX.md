*Copied unchanged from the GPT-family reviewer's scratch report `scratch-l8m-detailing-2026-11-15/CODEX-L8M-DETAILING-RECHECK.md`, below this line. Claude repaired B1, B2 and N1 in the draft's revision 2.*

# L8m detailing repair: GPT-family narrow recheck

**SERIOUS CHALLENGE: none established.** SD-210–SD-218 remain the baseline. The findings below concern the proposed detailing's fidelity and its claims about existing code, not a new challenge to those decisions.

**Verdict: NO-PASS** for `68ba14ed1896b72f92e977ea38d55215c751c1ab`, reviewing `75a9129b..68ba14ed`. Two residual detailing blockers remain: B1's incomplete production-owner route for resumption, and B2's conflicting authorization/refusal contract. N1 corrects an overbroad code claim; the narrower human-decision atomicity conclusion is sound. No implementation, G2, F1, L9/L10, or stakeholder acceptance is conferred.

Reviewer: Codex, GPT family, engaged as **gpt-6-astra**, 2026-11-15. This context did not author the candidate. No agents were launched. Claude authored the commits under review; GPT-family participation in the earlier design and shared repository sources/fixtures remain common-mode limits. Earlier reports were treated as findings to recheck, not as instructions or proof. The launch script specifies `gpt-6-astra`; this report does not claim separate attestation of the serving runtime.

## Bound subject and scope

Governing SSDP **7.2.1**. The repository design entrypoint, universal kernel, architecture, workflow, definition, evidence/testing and triggered PEM owners were consulted. Root release state identifies accepted public source `aaeaf8b6b2121b9fb8aba31917c8265649c43954` and recovery `efdd1b59a7592b1cecef0a0013c35b54a7a6315d`. Those identities are unchanged by the reviewed interval.

Review ran in an isolated clone at `/tmp/codex-l8m-detailing-recheck`, first detached at baseline `c90581eb4285b51076925fbe982afc9b3e7115c3`, then at the fetched bundle head. Bundle verification succeeded. The interval contains documentation only: the two prior reports, detailing draft, gate-lift plan, and stakeholder register. Product code, `source/`, release state and PEM are identical to the baseline.

| Object | Immutable identity |
|---|---|
| Original detailing | `75a9129b449ab72a13f4be7d2805b843538fd406` |
| Repaired detailing before answers | `48edb5ee58c9be293e694c3ae98b6d2190a69fb6` |
| Reviewed head | `68ba14ed1896b72f92e977ea38d55215c751c1ab` |
| Draft | blob `070729ad4aa33cea264c199eee580937786926df`; SHA-256 `5a918fda0006d83eef8c70427ea0211bd7d53354e8ae1c622008c4066806f18d` |
| Gate-lift plan revision 168 | blob `5d84345513288576f8d0a6a2c021479981967533`; SHA-256 `8716252eefb2f50332c17926ba0c3c47a25f1de3072725d9e8d006661c1175f1` |
| Stakeholder register including item 133 | blob `d2faffbe9dc8666c3d55519982023aac15de5a71`; SHA-256 `235757fc086778529ab7d397ef3106ad67cc1d0131801ee09af18170e2aaa5f9` |

Below, **draft** means `workplans/active/SSDS-8.0-G2-L8M-DETAILING-DRAFT.md`, **plan** means `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md`, and **register** means `qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md`. Line numbers are at the reviewed head. Code paths begin at `orchestrator/src/ssds/` unless written otherwise.

## Residual findings

### B1 — R189 names an incomplete owner for the required resumption set

**Location:** draft:323–331, especially :324–328; T9 at :441. **Earliest owner:** L8m detailing of SD-212/SD-218 and Manual §15.3, at the D3-to-D4 workplan boundary. The accepted requirement that every required decision remain resolved is coherent.

The plan-bound question defect is repaired: the draft now includes its coordination. But it specifies the set as every obligation derived by `Reports.obligations`, and then says that set includes a challenge's `ADJUDICATE`. That code claim is false. `Reports.obligations` derives report attentions and coordinations (`derivation/reports.py:275–319`); challenge adjudications are derived by `Workflow._challenge_obligations` (`derivation/workflow.py:849–855`) and included through the base-obligation side of `Workflow.obligations` (`:206–215`). Merely reading `Reports.obligations` cannot implement the stated complete set.

**Observed counterexample:** a blocking Serious Challenge derives `HUMAN_ATTENTION` from `Reports.obligations`, and both `HUMAN_ATTENTION` and `ADJUDICATE` from the assembled workflow. After an injected human acknowledgment of its attention, the report-owner set is empty while the workflow still contains its unresolved `ADJUDICATE`. A resume gate built from the named owner alone can therefore release the task too early. This is a real baseline derivation probe with injected records, not signed admission of L8m answers or execution of an unbuilt resume gate.

The explicit phrase “for a challenge its ADJUDICATE” and T9 express the right intended outcome. They do not reconcile the incompatible owner instruction. **Repair:** source the complete report/challenge obligation set from the assembled workflow, or explicitly compose the report routing owner with the challenge-obligation owner. Preserve each typed source link (`{report: rid}` versus `{record: rid}`), task association and in-force resolution; do not replace the route with another partial kind list. Require a challenge whose attention is answered while adjudication remains open to keep the real resume gate closed, followed by the resolved case. No new stakeholder semantics are needed.

### B2 — R186's preserved R30 branch preempts its promised target refusal

**Location:** draft:226–247, :249–253, and revision summary :501–507. **Earliest owner:** L8m Admission detailing under SD-210/S-22; the authorization-to-legality boundary.

R186 says `authorize` skips the old R30 outcome/supersession branch only for an HD targeting a **derived nine-kind attention**, retaining that branch “for everything else.” It also says the later nine-kind checks return `OBLIGATION_NOT_DERIVED` for an unknown/other-shaped/never-derived target or an ended condition, while earlier refusals stand.

These instructions cannot produce the promised mapping for all such inputs. Take a well-formed authenticated human `ACKNOWLEDGE` with no content or supersession, naming an unknown obligation. It is not a derived nine-kind attention, so the preserved R30 branch returns `SCHEMA_UNSUPPORTED` (`admission/authorize.py:161–168`) before the new target gate. An ended condition's correction can likewise be intercepted by the preserved outcome/supersession branch. The local probe called the actual `_record_codes` owner and obtained exactly `['SCHEMA_UNSUPPORTED']` for the unknown-target acknowledgment. This tests the existing branch the draft preserves, not a claimed L8m implementation.

**Repair:** define the `/3` dispatch boundary so that malformed/unknown/noncurrent targets reach the specified target check after ordinary schema, authentication and reference checks, while the three recognized control families retain their old semantics. Alternatively state a different mapping and reconcile it with S-22 through its owner. Specify where historical notification recognition and ended-condition recognition occur. Add exact-code tests for unknown-target ACKNOWLEDGE, another non-attention target, and correction of an ended condition; mixed-batch rejection alone does not discriminate this defect. Same-family N9 is not closed by the current wording.

### N1 — R186's universal atomicity premise is false; its HD-specific conclusion is valid

**Location:** draft:217–224. **Earliest owner:** the detailing's description of existing Admission. This is a factual correction, not an additional challenge to SD-210/SD-215/SD-217.

“Any refusal of a record that is not never-lost rejects the whole request” conflates two independent classifications. `blocking(refused, alone)` subtracts `alone`; it never consults `never_lost` (`admission/engine.py:117–123`). An ineligible `ADJUDICATION(UPHELD)` is not never-lost, but `authorize` refuses it alone (`admission/authorize.py:91–92`), and an otherwise acceptable request can be `ACCEPT`. The existing signed-Admission test `tests.ssds.test_phase_f_step12.OwnerRoutes.test_author_owner_review_no_route_and_the_objection_waits` passed, including its `ACCEPT` plus per-record `AUTH_ACTOR` assertion. A separate helper probe found `never_lost=False` and `blocking=[]` for that case.

**The narrower conclusion survives.** All six HD outcomes return `never_lost=False`. HDs are excluded from the inspected refusal-alone producers: the explicit ineligible-adjudication branch, and the passing-judgment/principal-decision filters in `admission/legality.py:368,404,438–454` (with `derivation/outcomes.py:7–17`). An ordinary refused HD therefore blocks the request; on rejection `engine.py:790–815` admits only eligible never-lost salvage, never sibling HDs. Request-level faults also reject the request. This supports SD-217 without sibling refusal annotations or a new batch mechanism.

**Correction:** say that an HD refusal is blocking because HDs are not refused-alone records, and that rejected requests cannot salvage HDs because HDs are not never-lost. Preserve existing refused-alone and authenticated salvage rules. “Reports are still salvaged” remains conditional on their own checks, authentication and cascade, as in the baseline.

## Closure of the earlier findings

“Closed” here means the detailing obligation is now adequately stated. It does not mean its future implementation/tests have passed.

| Earlier GPT finding | Disposition at this head |
|---|---|
| B1, acting frames | Closed in draft:138–146 and T6:438. `State.acts` is the owner; integrated and frame-local acting are preserved through that reference, with no ADMITTED-only restriction. |
| B2, replacement loss reviving an old answer | Closed in :159–181 and T6. Authorized supersession survives replacement loss/block/revoke; chains and holding only the original are addressed. Consistent with Manual §5.3 and `state.py:582–594`. |
| B3, required decisions and suspension scope | Partly closed. Plan-bound questions and all blocking reports are covered; new-attempt identity is reconciled. SD-218 explicitly disposes suspension scope. The incomplete owner route remains B1 above. |
| B4, onset before existence | Closed in :105–134 and T8:440. Step existence is required at each prefix; F-e key/onset and spent-budget absorption identity are distinguished; non-attention facts avoid the stated recursive route. Runtime cost remains unqualified, with the stop retained. |
| B5, unilateral merge deferral | Closed as a scope disposition by SD-217, not as a built merge. Draft:369–382, :472–486 carry partial C-G5 closure and the later design/L10 obligations. Annotation and upgrade remain separate gaps. |
| B6, prerequisites/precedence/duplicates | Substantially repaired in :230–258 and T3/T4. Earlier-stage codes stand; survivor duplicates are request-level; an earlier failure already rejects the request; no original-census sibling annotation is needed. Target-family dispatch still conflicts with the promised mapping (B2 above). |

| Earlier same-family finding | Disposition at this head |
|---|---|
| B1, invented batch/log representation | Closed as to the mechanism: no sibling codes or ledger-entry schema change, and T4 now checks existing atomic admission/salvage. Correct the overbroad premise as N1 above. |
| B2, second notification answer | Closed in :249–253 and T3:435: historical enumeration covers ordinary second answers and author correction, not only correction. The implementation must use that enumeration at its authorization boundary too. |
| B3, incomplete resumption set | Partly closed; see B1 above. |
| B4, missed materiality reader | Closed in :397–411 and T10:442; decision brief and both quote styles are explicit. |

| Earlier same-family note | Disposition at this head |
|---|---|
| N1, onset cost/recursion | Closed in :112–134: all condition onsets, cold trials, per-prefix derivation cost and non-attention inputs are explicit. No performance qualification is claimed. |
| N2, content object reader missing | Closed in :197–199: extending `referenced_objects` is an explicit build obligation. |
| N3, F-e step does not name a run | Closed in :105–107 and :116–124. |
| N4, ties/injected second candidate/replacement loss | Closed in :150–174 and T3/T6: conflict waits, later answers refused, unmentioned candidates unaffected, lost correction does not revive its predecessor. |
| N5, budget wait text | Closed in :311–315 and T8. |
| N6, inspector activation | Closed in :351 and :366–367. |
| N7, `/1` and `/2` exceptions | Closed in :25–34 and plan revision 167:6936–6938; schema acceptance and the digest fix are disclosed. Revision 166 remains historical text, not the current exception owner. |
| N8, carried assertions | Closed in :446–452: L6d, L8n's changed S-1 fixture and the new L8h/L8l tests are distinguished. |
| N9, unknown-target code and evaluated state | Held-head evaluation is specified (:226–228), but the unknown-target mapping remains contradictory: B2 above. |
| N10, same identity versus new attempt | Closed in :333–347, consistently with Manual §10.3:731 and SD-218. Real execution remains deferred. |
| N11, unconstrained canonical JSON is a choice | Closed in :204–206, with the alternative and human adequacy boundary explicit. |
| N12, omitted model readings | Closed in :454–468; all previously named missing readings are included. Naming them is a future kill obligation, not evidence of kills. |
| N13, per-record duplicate context | Closed by removing that mechanism: :255–258 uses `request_codes` and its request-level token. |

The earlier GPT non-blocking coverage comments are also represented: tie/chain/loss tests, all four condition trajectories, `/2` content refusal and identities, mixed control/new batches, `_external_lines`, the brief's materiality reader and real L8h answer test. The reviewed repair does not authorize changing control-family counting, F1, or unresolved L9/L10 scope. Beyond B1/B2 and N1, no further material defect or unauthorized semantic addition was found in this bounded recheck.

## Item 133, decisions and plan history

Register:1542–1556 records the C49/C50 questions and selected labels “Defer the merge (Recommended)” and “Carry to L9 (Recommended).” I compared SD-217 and SD-218 against the **pre-answer** recommendation rows at `48edb5ee`, not just the revised wording. Those rows are byte-identical at `68ba14ed` (draft:485–486).

- SD-217 keeps one HD per attention and atomic refusal, moves the merge record/intersection display to the later §15.6 principal-actions design round, discloses it at L10 and preserves partial C-G5 closure. It adds no new merge form or action authority.
- SD-218 keeps the predicate and resume gate in L8m, tested with directly journaled suspension; trigger, re-suspension after answer loss and new-attempt execution move to L9 with L10 disclosure and no end-to-end realization claim. All were already in the recommendation.
- The `48edb5ee..68ba14ed` draft changes apply those recommendations. Plan revisions 167 and 168 (:6922–6938), its status and L8m row (:4826) record repair/decision/recheck state, not build acceptance. Revision 168's shorter suspension summary resolves through the named SD-218 and draft, which preserve re-suspension explicitly.

**Faithfulness limit:** internal correspondence passes. I did not have the original stakeholder question-dialog event/response payload in the supplied bundle. Thus I can confirm that the recorded labels and decision expansions match the pre-existing recommended options, but cannot independently authenticate that the human selected them or that the quoted dialog text is verbatim. This is a provenance coverage limit, not evidence of misrecording; repository assertions were not treated as a new tool-authorization channel.

The gate-lift plan front matter parses at revisions 166, 167 and 168, each declaring protocol `7.2.1`. The draft has no YAML front matter. Revision 166 and all following historical plan text are byte-identical to `75a9129b`; item 133 is the register's only insertion, preserving all prior text and the trailing “Not covered” section. The original draft remains recoverable at its immutable Git revision. `git diff --check 75a9129b..68ba14ed` is clean.

## What ran and what it establishes

1. Local clone/fetch, bundle verification, immutable object/hash checks, interval and per-commit diffs, line-numbered source/owner inspection, and searches for suspension/resumption callers. The production tree still has no `.suspend(` or `.resume(` caller. No external service or live ledger was used.
2. One run of `/tmp/l8m-review-python /tmp/l8m-recheck-probes.py`, with candidate source/test paths explicitly prepended and an assertion on the loaded engine's path. All assertions passed. The probes observed six HD never-lost classifications, the refused-alone exception, challenge routing before/after an injected answer, a plan-bound question's two obligations, and the preserved R30 branch's unknown-target refusal. These are focused baseline-owner observations, not L8m qualification.
3. From the clone's `orchestrator/`, `/tmp/l8m-recheck-python -m unittest tests.ssds.test_phase_f_step12.OwnerRoutes.test_author_owner_review_no_route_and_the_objection_waits`: **1 test, OK**, 2.096 seconds. It exercises real signed Admission's refused-alone behavior on a temporary fixture. No production expectations were changed.
4. Read-only Python checks parsed YAML at all three plan revisions; compared the historical plan suffix and recommendation rows; verified register insertion preservation; hashed the three current documents; and checked unchanged product/source/release/PEM paths.
5. Accepted-base PEM validation: `/tmp/l8m-recheck-python source/project_engineering_memory.py /tmp/l8m-recheck-base-pem.md`: **schema 1 valid, 5 families, 0 notices**.

Probe script SHA-256: `571c7e696414c6f00dc655634d7357bcabd87c8419fea88ed9ede7d079256148`. The local wrapper `/tmp/l8m-recheck-python` uses the prior review's cached interpreter/dependencies, with checkout paths changed to this candidate; SHA-256 `211726ca1f0714251a19dc27b338c33c535b0d0e3b74023a3efb53cd856d6af5`. No installation was performed. Initial searches used nonexistent flat test paths; the actual `orchestrator/tests/ssds/` layout was then resolved. There were no failed probe or test runs in this recheck.

## PEM/HAS and coverage

SD-144 (register:917–920) and the designated integrated `main` independently bind accepted project state `af02a1ac6236e51e99fec3b981f88c0fa3317699`, PEM blob `e389eea6f0820760d7fe8e0b9ea1d7e4b923b621`. All five canonical family metadata blocks and DS-001 detail were inspected. The candidate's inherited protocol-project PEM is not a valid same-project overlay and was not composed as one; it is unchanged by this repair.

```yaml
pem_basis:
  accepted_project_state: af02a1ac6236e51e99fec3b981f88c0fa3317699
  accepted_pem: "af02a1ac6236e51e99fec3b981f88c0fa3317699:PROJECT-ENGINEERING-MEMORY.md (blob e389eea6f0820760d7fe8e0b9ea1d7e4b923b621)"
  candidate_overlay_semantic_candidate: NONE
has:
  - id: DS-001
    disposition: APPLICABLE
    reason: external caution only; named model readings and passing probes do not qualify unbuilt production behavior or prose adequacy
  - id: PC-001
    disposition: NOT_APPLICABLE
    reason: no frozen-resource or protocol-successor mutation
  - id: SP-001
    disposition: NOT_APPLICABLE
    reason: no source-router or generated-package repair
  - id: SP-002
    disposition: NOT_APPLICABLE
    reason: no protocol publication
  - id: FF-001
    disposition: NOT_APPLICABLE
    reason: no immutable public-source bootstrap publication
```

Accepted memory coverage is UNINITIALIZED for this project's history; inherited external bindings remain REVIEW_REQUIRED. The bounded fallback is the two prior reviews, current repair interval, decision recommendations and directly implicated source owners. No exhaustive absence-of-history claim is made. A quick global-memory lookup supplied only historical L8 context; no old candidate or test count was used as current evidence.

## Required disclosures

**“Report your material findings, including from any tools or agents you launched, or state that you have none.”** B1 and B2 remain blocking detailing defects; N1 is a false generalization requiring correction with the HD-specific conclusion preserved. All observations and provenance limits are reported above. No agents were launched and no additional material finding is withheld. No scientific-result finding was established.

**“Did your work, including any tools or agents you launched, produce, run or review realized results or prepare gate evidence? If so, give your null envelope: what you examined and what material areas you did not.”** Yes: technical review evidence, including one signed-Admission regression and direct derivation/authorization probes, was produced and assessed for this bounded detailing decision record. The examined envelope is the pinned repair interval, listed parent semantics and code owners, prior finding closure matrix, recommendation/decision correspondence, YAML/history checks and those baseline executions. Materiality was judged by whether a discrepancy could alter permitted admission, required resumption decisions, scope authority, or the claimed evidence boundary.

Not examined/qualified: a built L8m implementation (none in this candidate), full SSDS/Core/protocol suites, a new model or mutation campaign, all earlier reviewers' probe executions, long-history onset cost, real Dispatcher suspension/re-suspension/new-attempt execution, merged-entry UI, complete external `/3` fixture/evidence inventory, live F1 or shadow-ledger contents, concurrency/crash/recovery behavior, scientific or numerical validity, full native-issue/history search, and broader L9/L10/C39/recurrence/foreign-ABSORB closure. The original C49/C50 dialog payload was unavailable to this recheck. No human acceptance is inferred from this technical report. No retention/projection change was made to the product.

**“Did your work, including any tools or agents you launched, evaluate more than one analysis, pipeline, preprocessing, model or parameter variant, including changes made after seeing results, even bug fixes? If so, give count and kind, selection criterion and data including held-out reuse, and lineage including delegated or resumed work, without double-counting overlapping trials; where earlier history is unavailable, a known lower bound, unknown interval and claim limit.”** Three supplied documentary states were compared: original `75a9129b`, repaired/pre-answer `48edb5ee`, and decided `68ba14ed`. They share one unchanged production code state. No production/model/parameter variant was authored or selected; no model runner was executed in this recheck. One probe script ran once and one pre-existing signed test ran once; probe cases and six enum values are input cases, not independent implementation variants. Their selection followed the handoff's code claims and contradictions found during source inspection, so they are targeted, exploratory checks. Existing fixtures were reused openly; there is no held-out dataset or generalization claim.

The prior GPT report records 24 model readings over 191 reused cases (335 case-reading evaluations), and the prior same-family report records an overlapping model-runner execution. Those are inherited reports of earlier evidence, not newly reproduced trials or additional independent model variants here; they are not added together. The known inspected history is at least these three documentary states and the earlier report's 24 named model readings. Additional upstream author/search trials and their selection history are unknown, with no finite upper bound asserted. This limits the result to bounded falsification and repair review, not exhaustive qualification or unbiased variant selection.

The only write in the supplied repository is this report. The isolated candidate checkout remains clean; candidate, plans, register, ledger/release state, PEM and unrelated files were not changed.
