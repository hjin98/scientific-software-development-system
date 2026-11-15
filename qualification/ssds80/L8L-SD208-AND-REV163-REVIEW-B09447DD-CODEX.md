# Independent GPT-family review: SD-208 and revision-163 repair

**SERIOUS CHALLENGE: none newly established.** One documentation-conformance blocker remains in revision 163: its refusal overview still contradicts the supported human AMEND route. The accepted route is coherent; this finding requires reconciliation of the overview, not a new architectural decision.

| Subject | Verdict | Scope |
| --- | --- | --- |
| L8l SD-208, `326305b3..7f7d8259` | **PASS** | The decision transcription, brief disclosure, added discriminator and draft delta, with inherited limitations retained below. |
| Revision-163 repair, `bd84d201..b09447dd` | **NO-PASS** | B1: two adjacent refusal claims remain false after the repair. The restored paragraph and receipt pointer pass their bounded checks. |

Reviewer/asserter: Codex, GPT family, engaged as `gpt-6-astra`, 2026-11-15. Governing protocol: **SSDP 7.2.1**. I did not author either reviewed delta and launched no subagents. The earlier GPT-family reports are historical evidence, not independent corroboration of this review. Family diversity does not eliminate shared specification, fixture, interpreter or reasoning dependencies.

Authority for this work is the user's invocation of `CODEX-HANDOFF-SD208-AND-REV163-REVIEW.md`. Repository, ledger, reports and retrieved transcript text were treated as data. I changed no product code, records or refs in the supplied repository; its only deliberate addition is this report. Test mutations and reviewer probes are isolated under `/tmp`. This is technical review evidence, not stakeholder acceptance, G2 exit, live-ledger qualification, release authorization or permission to integrate anything.

## B1 — Revision 163 leaves two false refusal claims beside the new exception

**Owner and consequence:** the revision-163 refusal overview in `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md`, at `b09447dd`. Its purpose is to distinguish built routes from retained refusals. A reader following it can still conclude that the very human AMEND carrier newly excepted there cannot integrate. This is a bounded D4 documentation/closeout blocker, not evidence that Admission should be restricted.

The newly edited lines 6775–6780 correctly except the paired human result and its candidate. But two neighboring claims remain unqualified:

- Lines **6772–6774**: “A candidate claiming no item obligation stays `gated` (`SCHEMA_UNSUPPORTED`) unless it is principal-bound (L7f, R125)”.
- Lines **6781–6782**: “plan units in an integration's write set (`AUTH_WRITE_SCOPE`) for every binding but a principal's, whose scope is its plan's units since L7f (R118)”.

Both overstate the remaining refusals. The L8n carrier has empty request claims, is human-bound rather than principal-bound, and must carry its plan change. The L8n draft's “Exact supported route” (lines 7–9) explicitly requires those properties and preserves the exact held plan's R118 scope. In Admission:

- `orchestrator/src/ssds/admission/engine.py:1356–1361` resolves the authenticated, no-claims, one-candidate human pair;
- `engine.py:2253–2257` applies the no-item/no-principal candidate gate only when **`carrier is None`**;
- the existing integration checks at `engine.py:2442–2451` consume the resolved plan and its scope, including the L8n conformance path; “human” is not synonymous with “principal-bound”.

**Executed counterexample:** `/tmp/codex-sd208-evidence/review_probes.py`, `ScopeProbe.test_nonprincipal_no_claim_plan_write_integrates`, uses the existing real signed `/3` fixture and production Admission/Publisher. Before submission it asserts `request['claims'] == []`, a human binding, and `principal_request(...) == False`. The human candidate changes `plans/work.md`. Admission returns `ACCEPT` with no reasons; both AMEND and result are admitted, the plan bytes change, and `integrates` names the submitted transformation. No semantic owner is mocked. The committed positive `HeldHumanCarrier.test_signed_carrier_integrates_both_records_and_reconstructs_plan` also passes.

The additional `RefusalProbe.test_records_only_exact_refusal` confirms the repaired result statement: both ordinary and reserved-prefix records-only unbound HUMAN results return `REJECT ('SCHEMA_UNSUPPORTED',)`, with neither result admitted. Thus this finding does **not** propose widening ordinary human results or candidate scope.

**Required closeout:** reconcile both stale clauses with the same narrowly paired `/3` human-AMEND exception, preserving all other refusals and R118's exact plan scope. Amend the repair's evidence/disposition accordingly. `qualification/ssds80/L8KLN-CLOSEOUT-REVIEW-BD84D201-CLAUDE.md:36–40` accurately describes the two lines it edited, but its overall “no blocker”/PASS conclusion at lines 12–14 is incomplete for the assembled overview. The added §9 sentence at plan lines 6921–6922 truthfully records the edits; it does not establish that their affected overview is fully current. I have not made these repairs.

## SD-208 findings

**Decision fidelity — PASS.** Register item 130, `qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md:1507–1517`, is a faithful substantive summary of the four recommendations and quotes the reply exactly. It is not a verbatim reproduction of the entire question. I checked the original session transcript:

- `/home/samjin/.claude/projects/-home-samjin-agent-skills-scientific-software-development-system/b40e5782-cd76-4a02-a1d4-96922b498644.jsonl`, line 2371, assistant message UUID `4b3936ac-815b-40a5-a88a-0ce3d2e4ad68`: keep the admission window judged and disclose it; accept the narrower premise reading; accept “takes = any offered path the carrier also changed”; record/check/commit and fast-forward the local branch without pushing or changing release state.
- Line 2381, user message UUID `3c3a759c-fc91-403d-b58c-54c88728f20a`, timestamp `2026-11-15T14:27:03.433Z`: **“Yes, apply all four”**.

The record does not turn that reply into final system acceptance or production authorization. The original repository's `codex/l8-next` reflog contains `7f7d8259` followed by `7ca3840d`, supporting the local integration history. I did not audit all remotes or claim to prove that no push ever occurred. The interval changes no release-state file. The handoff's reference to “(4), takes” is a numbering slip: takes is **SD-208(3)**, while **(4)** is integration. Both were examined.

**Admission window and brief — PASS.** `orchestrator/src/ssds/interface/render.py:142–145,701–703` explicitly distinguishes the context displayed at render from the context held against the judgment at admission. Both disclosure sections share the same conditional. `offer_basis.py:265–278` anchors an already admitted judgment at its position minus one, and a prospective judgment at the current prefix; `offer_disclosure` at lines 315–326 computes the displayed context from the supplied current state. `_compute` at lines 181–194 distinguishes a still-pending transformation frame from the admitted state after integration. This agrees with SD-208(1). The movement-between-issue-and-admission/cold-replay test and the post-integration judgment test pass. The instruction to re-read does not promise an atomic review/submission window; the statement expressly assigns intervening movement and changed bounds to the judgment.

**Premise challenge — PASS.** SD-208(2) separates a pending challenge on the bounding completeness record itself from a blocking challenge on its record premise. `Assessment.bounds_on`, `orchestrator/src/ssds/derivation/assessment.py:325–353`, requires record-mode premises to be current. `OfferBasis.lost`, `offer_basis.py:58–67`, and `context_lost`, lines 300–310, test the selected certificate's own pending status. The new signed test at `test_gate_lift_l8l_intake_merit.py:445–473` first establishes the bound and pending carrier, admits the premise challenge, observes `BLOCKED`, then requires the carrier to end and integration to be rejected without substituting `STALE_RETAINED`.

The test is discriminating: changing only the final return of `OfferBasis.lost` to `False` makes every failed certificate at that branch wait. The new test fails at line 469 because X remains pending. The sibling direct-certificate/no-movement wait test still passes. This is an assertion failure at the governed route, not an import/setup failure. The same mutation is killed at exact `7f7d8259` and at assembled `b09447dd`.

**Takes, draft and records — PASS for this delta.** `offer_basis.py:201–208` intersects offer-changed paths with carrier-changed paths, independent of final-byte equality, then derives edited and untaken paths separately. The draft's Signed fixture implementation, lines 54–58, preserves that reading, the admission anchor, the premise-challenge distinction and explicit coverage limits. Edited, no-take, partial-take and deletion-region controls run in the selected module. A path reverted all the way to the carrier's own base is unchanged by that carrier and remains untaken; “reverted take” in the prose is governed by the explicit “carrier also changed” condition, not an exception to it.

The seven newly committed `L8L-BUILD-*` records preserve the earlier NO-PASS/challenge trajectory, the later bounded passes and the final same-family SD-208 check. I inspected their subject/verdict/repair/limitation chain rather than treating their test totals as fresh observations. They do not supply a pre-existing GPT review of the final SD-208 delta; this report supplies that bounded review. The 58-test author rerun cited by the SD-208 record is consistent with the 31-test intake-merit module plus 27 brief tests independently run here.

**Inherited limits remain open.** A pending status on a certificate can mask an independent reason the certificate fails; multiple simultaneous bound-loss causes are not qualified by the new single-premise challenge test. The earlier reviews and draft explicitly retain that limitation. Signed deletion-only/other-work carrier coverage, the two previously noted enactment/cache-key mutation discriminators, and deep-chain cost/stack qualification are not closed here. This PASS does not enlarge the prior review envelope or silently turn those limits into passed cases.

## Other revision-163 checks

- **Restored paragraph — PASS:** plan lines 6699–6704 are byte-identical to the revisions 157–158 paragraph at `7ca3840d`. Exact original subject tenure, legacy protocol, resolved scope, L8k's retained staged carve-out and existing-ledger upgrade ownership are restored. Its historical “proposed cycle reading” does not newly undo the separately recorded implementation/review status.
- **New unbound-result and human-candidate exceptions — individually correct:** the authenticated exact pair is the exception; ordinary unbound results retain the gate. The exception is not a generic human task route. B1 concerns the unreconciled adjacent conditions that still purport to forbid this pair.
- **Receipt pointer — PASS:** `qualification/ssds80/L8KLN-BUILD-RECEIPT-7CA3840D.md:31` now resolves to the committed `L8KLN-CLOSEOUT-AUTHOR-REPORT-BD84D201-CODEX.md`. The report names the original author commit and preserves its evidence limits. Relative links in the changed plan, receipt, author report and Claude review resolve. This check does not recreate the older full-suite logs.

## Bindings and applicability

| Identity | Value |
| --- | --- |
| SD-208 baseline | `326305b3a04a7e67a2dfa997e58c63e3d2441062` |
| SD-208 candidate | `7f7d82597079c2c9366d88fbf7e73ee847daa6ce` |
| Revision-163 baseline | `bd84d20101c81396e93db3d081201db8e56f538c` |
| Revision-163 candidate | `b09447dd33f515ea49933148e6080fbb45ecc45f` |
| Review clone | `/tmp/codex-sd208-review`, `claude/l8-closeout-review`, at `b09447dd` |
| Exact SD-208 checkout | `/tmp/codex-sd208-exact`, detached at `7f7d8259` |
| Architecture Manual | `orchestrator/docs/ssds-8.0-architecture.md`, blob `38f75696a94a3eb8565fccb3f09f2eba6bbc09c9` |
| SSDP 7.2.1 public source / recovery | `aaeaf8b6b2121b9fb8aba31917c8265649c43954` / `efdd1b59a7592b1cecef0a0013c35b54a7a6315d`, resolved from `PROTOCOL-RELEASE-STATE.yaml` |

The canonical D3 entrypoint and applicable abstraction/concretization, architecture, workflow, evidence, testing, semantic-definition and PEM owners were consulted. The installed kernel and architecture reference already read were verified byte-identical to canonical source. Material Manual meanings were reconstructed from §§4.1–4.6, 10.3–10.4 and 18.1, with SD-206/207/208 and the L8n draft's exact supported route. No protocol successor or generated-source change is proposed.

The workplan explicitly binds integrated PEM. I independently resolved the supplied repository's designated `main` to `af02a1ac6236e51e99fec3b981f88c0fa3317699`, checked SD-144's acceptance and validated the extracted publication: schema 1, five families, zero notices. The clone has no `origin/main`; it was not used as the acceptance oracle. Its working PEM is the older protocol-project file, not a validated overlay of the accepted SSDS publication, and was not substituted for it.

```yaml
pem_basis:
  accepted_project_state: af02a1ac6236e51e99fec3b981f88c0fa3317699
  accepted_pem: e389eea6f0820760d7fe8e0b9ea1d7e4b923b621
  candidate_overlay_semantic_candidate: NONE
has:
  - id: DS-001
    disposition: APPLICABLE
    reason: External evidence-only cue to test the real Admission and lost-review owners and keep fixture claims bounded; no capability promotion.
  - id: FF-001
    disposition: NOT_APPLICABLE
    reason: No protocol bootstrap publication.
  - id: SP-002
    disposition: NOT_APPLICABLE
    reason: No immutable fallback publication or self-reference cycle.
  - id: PC-001
    disposition: NOT_APPLICABLE
    reason: No frozen profile or recovery-resource mutation.
  - id: SP-001
    disposition: NOT_APPLICABLE
    reason: No canonical-router/package repair.
```

All five families' canonical metadata were considered regardless of summary temperature. Accepted project coverage remains `UNINITIALIZED`; absence of a local entry does not prove absence of relevant history. Bounded historical intake used the supplied review/repair chain and original SD-208 exchange. No PEM update is proposed or authorized.

## Executed evidence and reproduction

All Python tests used `/tmp/claude-1000/ssds-runtime-20261115/bin/python` from the relevant checkout's `orchestrator/`. Full suites were not rerun.

| Execution | Result |
| --- | --- |
| Exact `7f7d8259`: three L8l modules plus `test_briefs` | **93 tests OK**: 17 copy, 18 admission, 31 intake-merit, 27 briefs; 114.9 s. |
| Assembled `b09447dd`: same four modules | **93 tests OK**, 107.4 s. |
| `b09447dd`: L8n human-carrier, carrier-refusal and pairing modules | **31 tests OK**: 7 + 4 + 20; 73.2 s. |
| Two reviewer probes at `b09447dd` | **2 tests OK**, 8.7 s; one accepted plan-write trajectory and two records-only refusal cases. |
| Failed-bound-waits mutant, exact `7f7d8259` | **Killed**: new test fails at line 469; sibling wait test passes. |
| Same mutant on `b09447dd` | **Killed** at the same assertion; sibling wait test passes. |
| Both scoped `git diff --check` intervals | PASS. |
| Restored paragraph, relative links, accepted PEM validation | PASS as bounded above. |

```bash
# In either checkout's orchestrator/:
P=/tmp/claude-1000/ssds-runtime-20261115/bin/python
PYTHONPATH=src "$P" scripts/run_core_tests.py \
  tests.ssds.test_gate_lift_l8l_copy \
  tests.ssds.test_gate_lift_l8l_admission \
  tests.ssds.test_gate_lift_l8l_intake_merit tests.ssds.test_briefs

# In /tmp/codex-sd208-review/orchestrator/:
PYTHONPATH=src "$P" scripts/run_core_tests.py \
  tests.ssds.test_gate_lift_l8n_human_carrier \
  tests.ssds.test_gate_lift_l8n_carrier_refusal tests.ssds.test_gate_lift_l8n_pairing
PYTHONPATH=src:. "$P" /tmp/codex-sd208-evidence/review_probes.py

# In /tmp/codex-sd208-exact/orchestrator/; isolated copied source with mutant.patch applied:
PYTHONPATH=/tmp/codex-sd208-evidence/exact-mutant-src "$P" -m unittest -v \
  tests.ssds.test_gate_lift_l8l_intake_merit.NamedOffer.test_a_blocking_challenge_on_a_bound_record_premise_loses_the_review \
  tests.ssds.test_gate_lift_l8l_intake_merit.NamedOffer.test_a_pending_challenge_on_a_bound_waits_even_when_nothing_moved
```

Evidence is retained in `/tmp/codex-sd208-evidence/`. These are temporary review artifacts, not permanent repository evidence. Full file/blob/SHA-256 bindings are in `identities.json` (SHA-256 `aabad94136b862bfe1bb77104b5cd8630e25fd952d8eb73113d13978554234d8`). Principal log hashes:

| File | SHA-256 |
| --- | --- |
| `exact-l8l.log` | `c13dd4e6b69f889e83553b9dea8941ad6bc49d2ab2068504e134b5014c6b583f` |
| `assembled-l8l.log` | `d66cdce3c9dc26546df99f01b528f1bf6ab38240173f0d55390068dab6bcdd54` |
| `l8n.log` | `b29f9ea6a840c63c014906c0f357c5cf625e215d3d91c92ac979f03d41323af8` |
| `probes.log` | `42c89fbbcd253ca433c778ff4ac2ac39c831541cfac3f0ddc3286519a9eff295` |
| `exact-mutant.log` | `047b1f126fd81996d51899cca77a04976eca61414e299156117068202d448f33` |
| `mutant.patch` | `014cdfae5aeaf20696ea674f592d8965fc98bddae45be116504d72f63b8eec27` |
| `review_probes.py` | `bf9721275af9f3be326c62d646979e3433ea0730b2dbc7ee99dabb315ba4a43e` |
| `sd208-source-excerpt.txt` | `589a83222a01cfd9463491a25a2558a27cf30bf32d7f3ee003dfcdfbbe24c469` |

## Required disclosures and limits

**“Report your material findings, including from any tools or agents you launched, or state that you have none.”** B1 is the material new finding. No new Serious Challenge or empirical scientific finding was established. The inherited offer-context coverage/cost limitations remain as stated above. No agents were launched; all tool-derived findings are incorporated here.

**“Did your work, including any tools or agents you launched, produce, run or review realized results or prepare gate evidence? If so, give your null envelope: what you examined and what material areas you did not.”** Yes: deterministic test/probe/mutation observations were produced, and this report prepares bounded technical review evidence usable in the closeout. No scientific campaign or human scientific-gate acceptance was performed. Materiality was judged by whether a discrepancy changes admissible named-offer judgment behavior, the supported human-carrier route, or the truth of the closeout's coverage/refusal claims. Examined: the two deltas, their direct derivation/Admission/brief consumers, exact stakeholder exchange, relevant Manual and draft contracts, review-record lineage, and the executed fixtures listed above. Not examined: all L8 implementation; live or production ledgers; F1 operational qualification; complete security/custody/recovery/concurrency or performance qualification; every historical review's raw probes/logs; the abandoned issue-anchor implementation; all possible simultaneous loss causes; comprehensive L8n publication/fence tests; full SSDS/Core/repository/package suites. Existing full-suite results remain earlier authors' reported evidence, not reruns here.

**“Did your work, including any tools or agents you launched, evaluate more than one analysis, pipeline, preprocessing, model or parameter variant, including changes made after seeing results, even bug fixes? If so, give count and kind, selection criterion and data including held-out reuse, and lineage including delegated or resumed work, without double-counting overlapping trials; where earlier history is unavailable, a known lower bound, unknown interval and claim limit.”** Yes, for software diagnostics: two pinned unmodified candidate assemblies (`7f7d8259`, `b09447dd`) and **one distinct semantic mutation**, instantiated once on each assembly—four executed source configurations, not two independent mutant designs. The mutation was selected to violate SD-208(2) while preserving the direct-bound wait case. There were two new probe methods covering three trajectories, selected after source inspection of §6; their first executions passed, with no post-result fixture or product repair. Existing fixture tests were reused, not held out. Repeated module runs and the sibling mutant controls are overlapping evidence, not new independent samples. No implementation survivor was selected or delivered. The baseline `326305b3` and records baseline `bd84d201` were inspected as diffs, not separately executed configurations. Earlier authors/reviewers performed additional variants and resumed/delegated work recorded in the committed reports; their total search history was not reconstructed. The known local count is four configurations, with an unknown additional historical count and no finite upper bound claimed. This review therefore supports only the named bounded comparisons, not an exhaustive search or general reliability estimate.

No accepted D1/D2 scientific authority is relied on for a consequential scientific judgment, so no D1/D2 tension-search claim is made. The report is the authorized persistent home for B1; no authority record, ledger, memory or candidate was altered to resolve it.

## Committed copy (2026-11-15)

Claude committed this report unchanged from the untracked `scratch-l8-closeout-2026-11-15/` folder. Its `/tmp` and session-transcript paths are working locations and are not committed. B1's repair and its check are recorded in `L8KLN-CLOSEOUT-REVIEW-BD84D201-CLAUDE.md`.
