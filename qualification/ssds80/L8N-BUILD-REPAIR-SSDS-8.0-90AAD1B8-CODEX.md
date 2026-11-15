# L8n bounded pre-freeze repair report — 2026-11-15

**SERIOUS CHALLENGE: none found in this bounded repair. Blockers: none remaining after the checks below.** F1–F3 and the requested minor disclosures are addressed. Q1 is recorded as stakeholder item 131, SD-209, preserving the verbatim “Keep it fail-closed” decision and “No admitted record changes.” The explicit deferrals and fixture limits below remain visible; this author report does not freeze the detailing, accept G2, qualify production, or authorize integration/release.

Author: Codex, GPT-6 family, acting as the stakeholder-engaged L8n author. No subagents or external AI reviewers were launched. The prior Claude review is input evidence; this repair and its validation are author work, not independent review.

- Governing protocol: SSDP 7.2.1. Authority routes: the named handoff; gate-lift plan revision 162 §4.10/C38 and R118–R122/R136; L8n detailing draft; stakeholder decisions SD-189, SD-201–SD-204 and the newly transcribed SD-209.
- Baseline: `7f7d82597079c2c9366d88fbf7e73ee847daa6ce`, cloned from this repository's local `codex/l8-next`.
- Repair clone and branch: `/tmp/codex-l8n-repair`, `codex/l8n-repair`.
- Repair commit: `90aad1b824d50f179214e2ef9fdd9d3e6af4434c`.
- No push. No real ledger or `PROTOCOL-RELEASE-STATE.yaml` changes. No protocol-source, generated distribution, or frozen Core snapshot changes. In the source repository, only this named report was written.

A carrier here is the exact one-request human AMEND/result/candidate pairing authenticated by Admission; replay reconstructs it from the committed admission and its immutable predecessor. A records-only pretrial is Admission's internal validation state before assigning the final integration. A fence prevents ordinary publication and requires its own event-specific recovery approval. These explanations orient this repair report; the draft and existing owners retain their meaning.

## Repairs and controls

**F1 — item settling.** `orchestrator/src/ssds/derivation/items.py::ItemObligation._settled` now reads `carrier_for_record` and settles the paired transformation. Its agent-binding fallback requires a non-absent task. An AMEND cannot establish its result relation by two absent binding fields.

`test_gate_lift_l8n_consumers.CarrierBoundaryControls.test_human_held_item_chain_carrier_settles_by_verified_pair` stages three real signed incomplete item attempts, then three signed principal AMEND integrations on the persistent budget-spent condition. The next chain decision is genuinely HUMAN-held with `plan.work` retained. A separate registered human re-accepts the plan; the human carrier then integrates. Cold derivation reconstructs the exact pair, settling invokes the real shared pairing reader, and the next human decision names the admitted AMEND. The pairing observer delegates to the real owner; it does not substitute an answer. Reverting F1 fails this control's explicit shared-reader assertion.

**F2 — Reports' trial consumers.** `Reports._amend_transformations`, `_admission_plan_uncached`, and `_human_recovery_lineage` now use `carrier_for_record`, selecting the same-entry result when a position is needed. This reads Admission's verified trial pair during R121's records-only pretrial; committed histories continue to reconstruct their own pair.

`test_gate_lift_l8n_pairing.CarrierPairingControls.test_reports_read_verified_pair_in_records_only_and_final_trials` observes the real `extension.trial` during signed Admission. It requires both a records-only and a final integration trial and checks all three Reports reads against the verified pair. Each individual call-site reversion is killed. The restored S-1 wait is separately exercised unfenced and on a genuinely rebased final Y distinct from submitted X.

**F3 — owed controls.** Two L8n modules add 34 assertion-based controls, ported from the named Claude probe files and extended for the missing cases. Observation-only probes, duplicated inherited tests, timing probes and probe-only skips were not imported. The mapping is:

| Owed surface | Committed control(s), under `orchestrator/tests/ssds/` |
|---|---|
| Wrong signer/actor | `test_gate_lift_l8n_pairing`: `test_wrong_signer_binding`, `test_signer_differs_from_record_actor` (P11/P20; signed refusal plus isolated pair check) |
| Answered or non-held decision | Pairing: `test_second_carrier_on_answered_decision_refused` (P03), `test_principal_held_decision_has_no_direct_human_carrier` |
| Task alias, stale predecessor, reused token | Pairing: `test_task_alias_existing_agent_task_id`, `test_prefixed_task_over_stale_predecessor_at_current_base`, `test_reuse_of_an_admitted_carrier_task_string` (P06–P08) |
| Duplicate/mismatched candidate or decision | Pairing: `test_two_carriers_in_one_request`, `test_request_candidate_differs_from_result_candidate`, `test_amend_naming_a_different_obligation_refused`, `test_task_mismatched_decision_in_digest` (P04/P05/P09/P10) |
| Unbound non-human/agent-envelope route; ordinary records-only R23 | Pairing: `test_unbound_nonhuman_result_has_no_carrier_route`, `test_agent_envelope_request_carrying_human_prefixed_pair`, `test_unbound_human_result_records_only_on_l8kn_keeps_r23` (P22/P23 plus new negative) |
| Mutated committed pair and cold/rebased replay | Pairing: `test_mutated_committed_pair`, `test_positive_cold_replay_equals_admission_pair`, `test_rebase_admission_pair_equals_cold_replay` (P01/P02/P13). Existing half-pair, records-only and wrong-integrates controls remain. |
| Sequential carriers/Q1 | Pairing: `test_sequential_carriers_wait_for_independent_plan_acceptance` (P24 rebuilt without the acceptance-relaxation mock). Refusal precedes a separate registered human's signed ordinary plan acceptance, then integration and cold replay of both distinct pairs. Independence and absence of the owner exception are explicitly checked. |
| Retained prior request | Pairing: `test_retained_prior_request_is_idempotent_and_cannot_be_rebound`: original retry returns its recorded decision without append; a fresh wrapper cannot reuse the admitted pair. |
| Actual S-1 restoration wait | Consumers, `CarrierRestorationControls`: `test_realign_wait_sees_restoring_item_of_human_carrier`, `test_realign_wait_sees_restoring_item_on_rebased_final_y` (area B). |
| R118/C34/claims/salvage | Consumers, `CarrierContractControls`: outside-held-plan scope, Objective removal, missing claims and report salvage on integration refusal (area B). |
| Fence versus late approval; stale fence; compromised approver | Consumers, `CarrierRecoveryControls`: corresponding area B controls, plus the preserved supersession refusal and historical scope control. Probe skips were removed. |
| LEDGER_LOSS | Consumers, `CarrierBoundaryControls.test_ledger_loss_withholds_fence_approval_and_recovery`: real rollback and signed loss lifecycle retain the approval record but withhold its continuity; the approval no longer authorizes recovery and attention reopens. |
| Plan replaced between fence and reapplication | Consumers, `CarrierBoundaryControls.test_plan_replaced_between_fence_and_reapplication_cannot_borrow_new_scope`: effective standing plan changes P→Q; attribution/recovery stay P, writing Q is refused, and reapplying the exact P effect succeeds. See the controlled-transition limit below. |
| Human-held item chain | The F1 control above; shared evidence for F1 and F3, counted once. |

**Minor findings.** The stale memory-slot docstring in `items.py` now includes L8n's result and accurately retains the claims-only human contract. The draft explicitly discloses that R136's carrier branch is unreachable: plan-rejection coordinations with a plan are PRINCIPAL-held, while this carrier requires HUMAN-held coordination with a plan. No human-carrier R136 execution is claimed.

Area A N3–N6 dispositions are recorded in the draft:

- N3: defer replay caching absent demonstrated scaling need; revisit with L9 chain-cost evidence.
- N4: preserve `Workflow.plan_acceptances`' existing current-greater-than-F reading, including P. This is a plan/Objective prerequisite, not `covered()`'s item dispatch authorization. No broader provisional-regime qualification is claimed; revisit with L9's provisional/multi-item regime.
- N5: defer final-Y owner consolidation. Existing `icommit_spec` validation and empty/unmoved/rebase identity remain; rebase and sequential replay controls pin present equivalence. Changes to the integration owner require remapping this reader.
- N6: defer new refusal codes/payloads; generic REF_TRANSFORMATION plus C8 remains fail-closed. Actionable diagnostics need a separately scoped observable-interface decision, revisited at L9.

## Validation and mutants

All runtime checks used `/tmp/claude-1000/ssds-runtime-20261115/bin/python`, with `PYTHONPATH=src` from the clone's `orchestrator/` directory.

| Check | Result |
|---|---|
| Six L8n/shared-activation modules | 65 tests, PASS; 31 inherited plus 34 new controls. Final assembled full-suite run also executes these modules. |
| Full SSDS, required `-j 12` command | 3,435 cases across 180 modules, PASS (350.7 s); inherited opt-in skips disclosed below. |
| Core default `scripts/run_core_tests.py` | 395 tests across 13 modules, PASS, including 32 installed-product/wheel tests. |
| `generate_protocol_snapshot.py --check` | PASS; current snapshot matches canonical source; frozen snapshots remain coherent. |
| `git diff --check` (including staged new files) | PASS. |
| Final mutation run | 22/22 harmful mutants killed; comment-only no-op survived all 21 distinct discriminating controls (139.126 s). |

The full-suite runner counts test cases, including ten inherited opt-in skips: six `SSDS_SLOW` lifecycle checks and four `SSDS_LIVE_SANDBOX` checks. Their declared names/reasons are retained in `.repair-evidence/declared-skips.json`; the runner does not expose dynamic skip totals for successful modules. No new L8n control contains a skip. These inherited opt-in regimes were not newly qualified.

The first Core attempt could not reach PyPI and executed 363 tests before installed-product setup failed. The network-enabled rerun completed all 395; no required check was replaced with an environment skip. Early fixture failures and mutation survivors informed the control refinements described below; they are not counted as passes.

Reproduction:

```bash
cd /tmp/codex-l8n-repair/orchestrator
export PYTHONPATH=src
PY=/tmp/claude-1000/ssds-runtime-20261115/bin/python
"$PY" scripts/run_core_tests.py -j 12 $(ls tests/ssds/test_*.py | sed 's#/#.#g; s#\.py$##')
"$PY" scripts/run_core_tests.py
"$PY" scripts/generate_protocol_snapshot.py --check
cd ..
"$PY" qualification/ssds80/l8n-repair/run_mutants.py
```

`qualification/ssds80/l8n-repair/run_mutants.py` makes disposable source copies inside the repair clone, never mutating the checkout being regression-tested. The committed `mutants.json` records the final outcomes and exact discriminating test names. Raw logs and earlier outcomes remain locally under `.repair-evidence/` in the repair clone, with suite logs copied there as well.

The 22 final harmful mutants comprise: F1 reversion; three independent F2 call-site reversions; wrong actor, non-held decision, task alias, mismatched candidate, committed-effect validation, retained-request idempotency, restoration join, required claims, stale fence approval, compromised approver, loss continuity, historical plan attribution, lapsed acceptance (Q1), duplicate pair, late/fence confusion, report salvage, plan scope and C34. Every kill requires an assertion failure in its named control, with no load/syntax error. A comment-only mutation survives the union of all 21 distinct discriminating controls. Editorial disclosures are reviewed as prose; their behavior-bearing claims use these controls, without adding a prose parser.

## Material findings, scope limits and required disclosures

**Material findings:** F1 and F2 are repaired at their existing consumers; F3's missing coverage is supplied. Mutants revealed two additional control weaknesses, now corrected: the wrong-actor probe also had an inconsistent token, and a raw policy edit alone did not put a replacement standing plan in force. The actor probe now keeps its token otherwise exact. The replacement probe now asserts effective Q after the controlled lifecycle transition. Initial salvage mutation survived because adverse-report salvage is redundant with the report-kind branch; the final mutant disables FINDING salvage at the actual owner and is caught. No new product defect or SERIOUS CHALLENGE survived this bounded work. No tools or agents produced undisclosed findings; no agents were launched.

**Realized results / null envelope:** This work produced and inspected signed fixture execution outcomes, replay states, technical regression results and mutation evidence. It produced no scientific/model results and prepared no scientific gate evidence. Examined: the human AMEND pair's consumer reads, the named refusal/coupling/replay controls, restoration waits, current acceptance prerequisite, and single-ledger fixture loss/fence/late recovery. Materiality followed the handoff's concrete pre-freeze obligations: a wrong record relation or stale authorization could change whether an AMEND settles or authorizes recovery. Not examined/qualified: real-ledger activation, general human-dispatched tasks, no-plan bootstrap, complete multi-host/concurrent publication/crash regimes, production-scale performance, all provisional/multi-item chains, or scientific adequacy. Full regression passing is bounded evidence, not proof of those areas. No retention/projection policy changed.

**Controlled policy-transition limit:** The replacement control uses existing `test_gate_lift_l8c.adopt_policy`, which appends a host-signed RULESET_ADOPTION fixture entry and witnessed checkpoint. Production Admission does not yet admit that lifecycle kind. The initial carrier, fence approval, disallowed Q write and successful P reapplication use real signed Admission/Publisher; the intervening policy adoption is controlled fixture setup. No production ruleset-adoption qualification or substitute admission owner is claimed. Committed human-carrier replay retains the draft's existing host-admission authentication boundary; it does not reverify unavailable raw human request signatures.

**Variants and selection:** No scientific analysis, preprocessing, model or parameter search occurred. Software evidence was adaptive: reviewer probes were ported, assertions/staging were corrected after failures, and surviving mutants prompted stronger controls. In this session there were 22 final harmful mutation definitions and one earlier alternative salvage mutation (23 distinct deliberate harmful definitions total), plus the repaired implementation and one comment-only no-op: a known lower bound of 25 deliberate executable-source configurations. Repeated runs of the same mutation, overlapping tests, and shared F1/F3 or Q1/sequential evidence are not extra configurations. Intermediate test-staging snapshots were not all retained, so their exact count is unavailable; changes included request retry metadata, item-result bases/slots, persistent item revisions, isolated actor identity, effective policy adoption and a separate human plan acceptor. Selection criterion: faithfully stage the authorized scenario, preserve the real consumer, pass the specified unmutated behavior, and fail its harmful mutation. No held-out data existed or was reused; imported review probes and all controls are in-sample engineering evidence. Prior author/reviewer lineage reaches back through `7f7d8259` and the named area reports (which themselves disclose eight reviewer mutants and probe revisions); earlier whole-history counts/overlap are unavailable. The overall historical count is at least the local lower bound, with no finite upper bound established. No global search-count, statistical reliability or new independence claim is made.

**Left open:** the explicit N3/N5/N6 deferrals, N4's broader provisional-regime qualification, the existing production RULESET_ADOPTION boundary, and L9/L10/production/G2 acceptance remain with their owners. There is no remaining required unexecuted check for this bounded repair. Project Engineering Memory was not activated: these are local consumer/evidence repairs, not repository recovery or mature-owner replacement; no accepted memory was changed or promoted.

Input custody (SHA-256): handoff `a96de54823dadd8c3cc0604d8431f9f76176d934226b68435aac8447c0540c0e`; area A probes `2cde0f592dd5594e836070e9182b1bc02ef81f9a54b5d9457abc202e16454372`; area B probes `f13cb1c6b9850c0dc3ce1154798a2abe9c6b841521004f0e46ebcd3ef9429599`. Input files were read from the named review directory in the source repository and left unchanged.
