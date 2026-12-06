# L8h build and qualification receipt

**Status (reconciled in L9g round 2, Account AB6 (c)): checked.** Gate-lift plan revision 156 records "L8h checked":
both fresh family implementation checks (PASS, rows below) and the final regression dispositions are recorded in this
receipt. That closes the two Phase G step-8 disclosures for the opted-in shadow boundaries only; human AMEND (L8n),
attention answers (L8m), the unqualified F1 condition (L10) and final stakeholder acceptance stay open. The next
paragraph is this receipt's header as frozen, kept for the record.

**In progress (as frozen; superseded by the status above): frozen implementation candidate; broad regression is complete; final review closure is pending.** No L8h build acceptance, gate-lift exit, Phase G exit, stakeholder ratification or production capability is claimed by this draft.

Governing SSDP **7.2.1**, `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md` revision **155**, R173–R180. Frozen candidate **`212c9c24fc139aa210e6d81bf6c9b9f33a8d323d`**, parent `441df1be8851aa9091c2d0a6244627cc8874ba73`. Root Codex authored the implementation in an isolated shared clone at `/tmp/ssds-codex-20261113/l8h-build`; the attempted builder delegate stopped at a usage limit before editing. The root working checkout's implementation remains unchanged until required build reviews/checks complete. User authorization for Claude CLI reviews is SD-193 / stakeholder record item 119; it grants review tool use, not implementation acceptance.

## What the candidate implements

One shared query in `derivation/queries.py` reads the current local git EXTERNAL triple's standing consultations at `Support.base > F`, including explicitly provisional P and latest UNQUALIFIED. Workflow derives mechanical, advisory RECONSULT on no standing observation, latest UNQUALIFIED or inclusive configured local-position age. Dispatcher reads accepted `newer` from the same qualified producer derivation and same subject's current accepted triple through existing SD-128 `imported_status`. Admission lifts only the newer-member guard; F1 and unrelated guards stay unchanged.

Reports derives the exact `{external, newer}` advisory key using producer revision comparison, routed to the standing-plan principal or human. AMEND, DECLINE and ESCALATE count only through the existing acting/human/authenticated issue-role boundaries. The family stays outside the head binding index; issue-bound Conformance retains plan P across routing changes, answer and condition retirement. Real principal AMEND uses one actual integrating request and plan candidate. Briefing/render project the shared facts and staged waits. No semantic owner was duplicated in a renderer and no extra producer reader was added to Admission.

The literal latest-observation consequences are retained: later UNQUALIFIED or an unaccepted current producer tip can retire the advisory while an old pinned import remains current; an in-flight answer then refuses, and a later accepted observation can rederive the unanswered same key. An admitted AMEND consumes the key even if publication later fences/rejects its effect. No S-1 restoration chain or permanent subject latch is added.

## Eleven settled S-7 cases translated

Expected values come from the settled register and `qualification/ssds80/models/cases_gl_external.py`, with `external_gl.py` as the design construction, not from captured production output. The production translations in `test_gate_lift_l8h.py` are:

| Settled case | Production test |
|---|---|
| `reconsult_when_none_stands` | `Triggers.test_reconsult_when_none_stands` |
| `reconsult_after_unqualified` | `Triggers.test_reconsult_after_unqualified` |
| `no_reconsult_by_default_after_accepted` | `Triggers.test_default_accepted_and_adverse_no_automatic_reconsult` (ACCEPTED subcase) |
| `reconsult_after_policy_positions` | `Triggers.test_policy_positions_inclusive_and_applies_to_adverse` |
| `newer_recorded_only_when_different` | `Producer.test_newer_recorded_only_when_different_same_qualified_derivation` |
| `newer_revision_is_advisory` | `Advisory.test_newer_revision_is_advisory_with_distinct_local_keys`, plus `MultiRepository` actual integration with advisory still owed |
| `declining_answers_it_without_latching` | `Advisory.test_declining_answers_without_latching`, plus signed `AtAdmission` DECLINE |
| `reconsult_after_adverse_is_not_automatic` | `Triggers.test_default_accepted_and_adverse_no_automatic_reconsult` (each adverse subcase) |
| `reconsult_at_exactly_the_policy_limit` | `Triggers.test_policy_positions_inclusive_and_applies_to_adverse` (below/equal boundary) |
| `later_consultation_without_newer_discharges` | `Advisory.test_later_without_newer_retires_then_same_id_returns`, plus actual `LaterUnqualified` and `Producer` unaccepted-tip cases |
| `pin_moved_to_the_newer_revision_discharges` | `MoreStanding.test_pin_moved_and_frames_use_current_triple_without_io`, plus `MultiRepository.test_two_governed_integrations` actual pin integration/fresh consult/import |

Additional tests cover standing-base/continuity/compromise, same-position ties, producer identity/head/scope, schema/guard/F1, real answer authentication/staged refusals, issue-time contracts, publication rejection and actual retraction. No model-only result is counted as a production test.

## Scope-only producer-test refinement

Revision 154 explicitly requested a scope-only unequal-triple/equal-revision ordinary-producer case. A real path-to-file scope change retaining bytes produced a different revision. Canonical `content/view.py` establishes why: `cid` includes term kind/JCS arguments, `content` includes the ordered CID vector, `scope_identity` hashes the ordered scope terms, and `rev` hashes content and sem as separate length-delimited fields. Under collision resistance the ordinary scope change changes revision; the reserved `ssds.unclassified` construction is excluded from this argument.

Revision **155** records the narrow evidence refinement before treating the obligation closed: a real signed-intake producer scope change is consulted/admitted with its changed revision, while a distinct schema-valid synthetic scope-only/equal-revision observation crosses actual signed Admission and the advisory comparison. The latter is consumer-contract evidence, **not** evidence that the ordinary producer emitted it. The original producer case is structurally excluded/refined under the named construction, not executed, passed or universally impossible. R175/R177, schema and Manual meaning remain unchanged. The [independent Codex disposition](L8H-SCOPE-TEST-DISPOSITION-SSDS-8.0-CODEX.md) and final build reviews own the review of this refinement; no mocked hash/query substitutes for it.

## Executed evidence and review status

| Scope | Result at this draft | Claim boundary |
|---|---|---|
| Focused L8h tests | 38 PASS before freeze; independent Codex replay 38 PASS (46.602s), no-op 38 PASS (48.779s), final full-suite L8h 38 PASS (63.92s) | Real protected production owners plus labeled lower fixture transitions |
| Own-result dependency tripwire | Initial 1 PASS; final delegating spy PASS on no-op and kills the injected forbidden dependency | Detects forbidden Reports→own-result Conformance dependency, does not fabricate a recursion or replace Conformance |
| Two ordinary integrations | PASS in focused run | Actual producer DOCUMENT integration/acceptance and consumer DOCUMENT pin integration through Admission/Publisher; no ABSORPTION; AUTHORED pin delta is legitimate and is not adopted source content |
| Full shadow suite | **160 modules / 3,207 tests PASS, 10 existing skips**, all in the clean frozen-candidate checkout | Existing slow/live skips remain explicit; no weakened oracle/exclusion |
| Prescribed Core runner | **395 tests / 13 modules PASS**, including 32 installed wheel/sdist product tests | First sandbox run's installed-product build failed due PyPI DNS; retained separately, then full approved-network rerun passed |
| Unchanged design models with `--seeds` | **PASS** | Design evidence only, not production-owner evidence |
| Snapshot/frozen resources | **PASS** | Canonical snapshot and frozen profiles checked by repository generator; no generated edits |
| Diff whitespace | **PASS** on frozen build and evidence-only test follow-up | Evidence-document whitespace independently checked before committing |
| Independent parent/mutants | 35 variants: 33 production mutations + 1 qualification-instrument mutation killed; only no-op survives | 215 overlapping test executions, not added to broad-suite counts; parent 15-test batch has four intended missing-feature failures/errors and 11 controls pass |
| Focused follow-up | **106 tests PASS** at evidence-only descendant `f1071204`, including 40 L8h tests and all four named Phase G suites | No production or plan change. Re-executes both changed test modules and all affected consultation modules |
| Independent Codex build review | **PASS** for `212c9c24` and its final regression receipts | [Initial review and receipt closure](L8H-BUILD-REVIEW-SSDS-8.0-212C9C24-CODEX.md), with independently run 38-test replay |
| Independent Claude build review | **PASS** for implementation at `212c9c24` | [Original review](L8H-BUILD-REVIEW-SSDS-8.0-212C9C24-CLAUDE.md) preserves findings F1–F7 at time of inspection. The coordinator dispositions below record subsequent evidence |

Focused counts overlap broad regression and are not added to it. Python 3.13.13: `/tmp/claude-1000/ssds-runtime-20261112/bin/python`. Shadow tests use cwd `orchestrator`, `PYTHONDONTWRITEBYTECODE=1`, `PYTHONPATH=src`. The complete module driver (`run-modules.py`) runs each `tests.ssds.test_*` in its own unittest process with four workers. Core uses `orchestrator/scripts/run_core_tests.py`; models use `-I qualification/ssds80/models/run_models.py --seeds`; snapshot uses `orchestrator/scripts/generate_protocol_snapshot.py --check`.

The 10 retained skips are: `test_phase_e_review` (2), `test_phase_f_step9f_ii_ii_live` (2), `test_phase_f_step9g_iii` (1), `test_phase_f_step9f_ii_iii` (1), and `test_step5_review` (4). They are inherited optional slow/live scope, not new L8h skips. `assembled-summary.json` binds counts and final test SHA256 `87e5d48648c86d00943274b263d90db9a0c1ff00d21152932c85853c1d028636`.

The clean checkout deliberately excludes original untracked `scratch-l8-2026-11-11/` source copies that caused the earlier L8f/L8g fitness scan failure. This does not remove the user's scratch or weaken fitness. The limitation remains applicable if acceptance is rerun in the original contaminated checkout.

## Review follow-up

The frozen product and governing plan retain the bytes at `212c9c24fc139aa210e6d81bf6c9b9f33a8d323d`. The evidence-only follow-up `f1071204515703f9afa38536060d82033003ef66` changes only `test_gate_lift_l8h.py` and `test_phase_g_step8d.py`. Its 106-test regression took 72.008 seconds. The L8h test module SHA-256 is `4f9976cda63b5a62553faab6235ec4377c32929daac03138a31c1b01df889ef6`. Earlier full-suite and mutant counts remain bound to the original frozen commit and its original tests.

- **F1:** The completed 160-module shadow suite includes all four Phase G modules the review found missing at its earlier cut. The exact candidate has 3,207 discovered tests with 10 inherited skips and zero failed modules. The focused follow-up covers both changed test files and all four Phase G modules.
- **F2:** The mutation record provides M20 and M28's exact applied patches and digests. The original machine specifications and execution outcomes are preserved.
- **F3:** The two-ledger test now restores the prior pin in a hypothetical frame, derives an advisory there and sends a signed answer at the real held head. The answer is refused with `OBLIGATION_NOT_DERIVED`, and the follow-on fresh consultation/import still executes.
- **F4:** Actual signed Admission refuses a schema-valid `newer` observation naming the wrong local repository and a principal's signed records-only AMEND lacking its plan candidate. Phase G's real Dispatcher-to-Admission qualification mapping now explicitly asserts no `newer` on all adverse and unqualified outcomes, with controlled inputs to the unchanged qualification boundary.
- **F5:** The exact parent selection is in `mutants/run-parent.py` and the full named test trace is in `mutants/parent441df1/output.log`. The short top-level log is a tail, with four expected feature failures/errors and eleven passing controls.
- **F6–F7:** Informational. The historical resolver path was inspected separately from the dependency tripwire. Generic one-open-coordination-task scheduling still applies. The real consumer integration passes with the advisory owed.

The original Claude-family review asked for the completed suite, evidence-document whitespace and the exact M20/M28 patches. These are present. The review's implementation subject is unchanged and the supplemental test delta only strengthens its evidence. A supplementary Claude rerun did not produce a verdict. The sandboxed CLI could not resolve the API server and auto-review rejected an escalated retry over source disclosure. Coordinator verification closes the objective evidence conditions above. The original Claude verdict has been preserved verbatim.

## Phase G step-8 disclosures and staged limits

The G2 register's S-7 row assigns **two** Phase G step-8 disclosures here: (1) RECONSULT's missing ledger-held trigger and (2) the newer-revision obligation. This candidate supplies both at their opted-in shadow derivation/producer/Admission/consumer boundaries. The recorded evidence applies to the opted-in shadow composition. It does not close all exclusions listed in Phase G §3.7: repository link was L8g; non-git consultation, realization pins, reliance without import, semantic correction/retraction events, ledger-only targets, agent imports and real-ledger use remain with their existing owners. The two normal local integrations qualify the specific §20.4 multi-repository path, not a transaction spanning ledgers.

**Human AMEND remains L8n-dependent:** the actual no-standing-plan human AMEND refuses `OBLIGATION_PLAN_CHANGE_MISSING`; its brief exposes the unavailable candidate path. Human DECLINE/ESCALATE pass. **Attention ANSWER remains L8m-dependent:** escalation derives the real waiting attention and its unbuilt answer refuses. Neither residual is hidden by a proxy integration or fabricated task binding.

**F1 remains frozen.** Derivation has no composition parameter, so a git EXTERNAL in an F1-composed ledger may owe RECONSULT permanently while F1 refuses every observation. This known unqualified §10.3 boundary remains owed at L10 beside R148; no source-tree search proves absent real subjects, no real ledger was read, and no production no-stranded-obligation claim is made. All code qualification here is fixture-local opted-in shadow behavior. No push occurred.

## Evidence integrity and inspectability

Raw logs, runners, exact mutant patches, parent copies and both review streams are under `/tmp/ssds-codex-20261113/l8h-build-evidence/`. Initial failed test logs are retained: early tests exposed fixture/API mistakes (including invalid selector content, missing inherited PEM fixture file, wrong import/API, missing principal TASK_RESULT and request issue timing), not suppressed product failures. Two inherited gate tests intentionally moved only their schema-valid newer guard expectation; unrelated guard expectations remain. No skip, bypass or weakened acceptance predicate was introduced.

This is deterministic software gate evidence, not empirical scientific/model/parameter evaluation. Materiality follows the affected authority/authentication, revision identity, publication and decision boundaries. No material scientific result is asserted. Examined: changed production owners and real fixture integrations, tests, model regressions and inherited completed Core/shadow scope. Unexamined: real SSDS ledgers/credentials, live campaigns, external repositories/network registries and production scaling; those are outside authorized shadow scope. No accepted D1/D2 consequential judgment is used, so no new scientific-authority tension conclusion is drawn.

Variant lineage: one implementation family by root Codex; no code variant was selected from an empirical performance search. At least nine focused test-suite iterations plus extra-case/dependency probes were run, changing diagnostic fixtures and adding discrimination after failures/independent feedback. The raw names retain those iterations and the original readiness/feasibility lineage; overlapping runs are not independent results. Earlier project-wide search counts are not reconstructed or claimed. Independent mutation family/counts and review alternatives are reported in [the mutation record](L8H-MUTATION-REVIEW-SSDS-8.0-212C9C24-CODEX.md), with [the complete matrix](L8H-MUTATION-MATRIX-SSDS-8.0-212C9C24.md). All local fixture data were generated for tests; no held-out scientific data were used or reused. Product choices are fixed by R173–R180 and existing parent contracts, with only the explicitly reviewed revision-155 evidence refinement. No scientific retention/projection contract changes.

PEM applicability reuses the independently resolved accepted `main` publication base `af02a1ac6236e51e99fec3b981f88c0fa3317699`, PEM blob `e389eea6f0820760d7fe8e0b9ea1d7e4b923b621`: schema 1, five families, zero notices; branch-inherited old protocol-project memory is not a validated SSDS overlay. DS-001 is applicable external EVIDENCE_ONLY model-vs-real-owner history; current testing authority independently binds the owner requirement. FF-001, SP-002, PC-001 and SP-001 are inapplicable to this changed scope (inherited frozen Core checks remain mandatory). Coverage UNINITIALIZED; no absence proof or authority promotion, no PEM edit.

## Remaining work

L8i–L8n, C37/C39 Stage S, L9/L10, Phase G exit, final Review/stakeholder acceptance remain open under their existing workplans.
