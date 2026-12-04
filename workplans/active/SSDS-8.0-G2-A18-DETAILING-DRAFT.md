---
kind: ssds-build-detailing-draft
protocol_version: 7.2.1
status: proposed
revision: 1
base: 5474907de5dad746982f0463b2da5b6499c99076
---

# A18 — coverage investigation build detailing

Governing SSDP **7.2.1**. **Draft only: no build, qualification or acceptance of this detailing.**
A18 is accepted and applied (SD-295, stakeholder record item 155); Q1 and Q2 are settled, not reopened.
No new Serious Challenge is established by this source inspection. SC-7B0S2-W1's implementation/qualification closure remains owed.
Author: Codex, GPT-family AI, requested as `gpt-6-astra`; exact runtime suffix is not independently attested.

## 1. Binding and boundary

All code references below are relative to `orchestrator/src/ssds/` at the base above; names marked **new** are proposed.
Authority: Manual §§5.2, 5.10(b),(f), 7, 10.2–10.4, 12.2/12.5, 13.5–13.7, 15.2, 16.6;
A18's applied catalogue §§10.2, 13.5, 13.6, 15.3; SD-295. The retained amendment
[acceptance cells](../../qualification/ssds80/PROPOSED-COVERAGE-INVESTIGATION-AMENDMENT-DRAFT.md#acceptance-cells--proposed-all-unexecuted)
remain mandatory in full. Its older proposal-era status and Q1/Q2 wording do not undo SD-295.
This details Stage S S-44 and proposed G2 revision 18; the Stage S/register check and detailing check precede build.
Continue only the under-development `/4`, schema 2, signed scratch-fixture regime. No real-ledger adoption or F1 activation.

Smallest design: one pure retained-request/binding/reader helper (**new** `derivation/coverage_requests.py`),
called by existing owners below. No service, persistent request queue, shadow ledger or second population engine.
Separate its prefix-bound facts and reader predicate from S3 population; neither may import `MissingRecords`.
Request and reader eligibility never read coverage, gate discharge or request completion. S2 stays independent of S3.

## 2. Request reader and binding

Reuse `missing_records.retained_objects` / `retained_json`, ledger target validators, `frames.transformation_of`,
`frame_at` / `frame_state`, `in_enactment_frame`, `State.enactment`, `Runs.rid` and historical prefix reconstruction.
The new reader returns either a bound request or display diagnostics; a parse defect is not a new refusal enum.
Recognize only admitted nonblocking `FINDING`, sole reason `INSPECTABILITY_GAP`, admitted envelope frame,
and exactly one tagged JSON object in `refs`: closed keys `kind, version, target, frame, run`, kind
`COVERAGE_INVESTIGATION_REQUEST`, integer version 1, exact triple `{subject, scope_id, rev}`.
Other refs remain ordinary evidence/narrative. Missing/duplicate/unreadable/malformed/wrong-version content,
prose that merely mentions the tag, or any binding mismatch produces no investigation; display the reason.
Ordinary report authentication, reference checks, persistence, supersession and attention are preserved.

Bind at the report's admission prefix, never at the latest head: `ADMITTED` requires `target.units == [subject]`;
a transformation requires `target.records == [producing TASK_RESULT id]`, strictly earlier and establishing that
frame/enactment (including clean rebase). Resolve prospective new subjects in that frame, not admitted structure.
Reject aliases, co-submitted producers and wrong scope/revision/frame/run; canonical NATIVE D1/D2 run is the
existing run encoding, otherwise null. Keep this bound context even after integration; no byte-only retargeting.
The report itself remains ADMITTED. `Reports._target_units` / `_domains` must include the validated requested
frame's target for materiality, so prospective D1/D2 keeps at least MATERIAL attention. Invalid content cannot
suppress otherwise applicable report floors. Unknown required content remains visible, never an empty population.

## 3. Obligation and ordinary lifecycle

Add request-derived obligations to `Workflow.base_obligations` before revalidation, using `workflow.make` and
`obligations.obligation_id`: kind `INVESTIGATE`, exact triple target, params exactly
`{purpose: COVERAGE, request: report_id, context: context_id, run: RunOrNull}`; holder `INVESTIGATOR`.
Context is `ADMITTED` or producing enactment identity. No plan/open-review/unanswered-acceptance/deficit prerequisite.
Replay gives the same id; distinct reports give distinct ids. Derive while the bound state has that exact target
and applicable tenure/run. Retain the admission-prefix tenure as a derived fact even where run is null.
Use the ordinary frame/acting, withdrawal, loss and revalidation rules, not a new cancellation or retention policy.

**Existing trap:** `Workflow.readiness`, `discharge` and `_open` currently treat every INVESTIGATE as an item;
`items.of` returns none for A18. Add the purpose-qualified system branch before those item branches, and reconcile
`binding_index`, `Conformance.bound` / `issued_obligation`, `task_workflow`, `subject_of`, and `serialization`.
Generalize the existing frame-resolution path only for a validated A18 request; `cutover_workflow` alone does not
cover every transformation allowed by A18. Share `frame_state` and issue-prefix checks, never seed obligations.
Keep ordinary answer/discharge prerequisites; a conformant result or COMPLETE coverage alone is no new discharge rule.
A PARTIAL/UNKNOWN inventory does not by itself invalidate completion, create another iteration or start a new request.
Keep `roles.ROLE_TEMPLATES`: investigator results are FOUND/NONE_FOUND/INCONCLUSIVE; BLOCKER reports and conformance
shortfalls retain their existing routes. Test disallowed result outcomes as refusals, never widen permissions; reuse
`Workflow.iterations`, policy `flow("budget")`, `Reports.principal` and existing coordination/attention constructors
for bounded iterations and exhaustion, including the standing-principal/human fallback outside a plan.
Reuse `schedule.issuable`, task ids, journal intents/recovery and `Legality.request_codes` for concurrent dispatch,
operational retries and one result per task. `serve`'s `_gone_or_answered` / `_eligibility` must recognize this branch.
A later source can invalidate coverage while this task remains answered; only another deliberate report requests work.

## 4. System contract, brief and retained record

Use `Workflow.contract_revision`'s existing wire revision `{system: INVESTIGATE, version: ssds-rules/4}`.
Its A18 contract instance is selected by the authenticated obligation's `purpose: COVERAGE`; the implementation
and cache identity below binds this stage of `/4`. Do not add a wire key, arbitrary version suffix or new kind.
Extend `conformance.system_slots` only for this system branch: `claims`, `findings`, `unverified_assumptions`,
typed `missing_records`, plus every other triggered disclosure. Reuse `Conformance.contract`'s empty write scope,
policy budget, `Briefing.work`, `owed_slots`, `governing`, `carried`, and the interface renderer's `task` / `brief`.
Show policy finding homes, q/object/obligation identity, exact target/context/run, qualified head, population refs,
authors and lineage decisions, unknown portions, carry screening, unexamined/unavailable reasons and semantic limits.
No candidate/product/authority writes, judgment, acceptance, gap relief or revision-assessment authority is granted.
No contract-generated follow-on request. Investigation resolutions remain proposals through the existing A14 owners.

Within A18 product scope (O1): existing ledger/objects retain request and signed task identities, bindings, returns
including shortfalls, examined/unexamined sources, gaps and proposed dispositions; journal retains operational attempts.
Existing task/inspector/gate views serve stakeholders, gate holders and reviewers asking who read what, why work waits,
why a result is ineligible, and which sources/gaps remain. No new dashboard, quantity store or destructive retention.
This delivery changes only detailing/register prose; these product surfaces are future build obligations.

## 5. Dispatch and reader eligibility

One **new** reader predicate uses the full target-content authorship from `Judgments.piece_authors` and candidate
maker context (`_authors_for` / `_candidate_pieces`), including recorded restoring/reproducing authors; check all
content, not just the delta. Reuse `authenticate.stored_attestations` and `lineage_closure` over authenticated bindings.
Known author identities AND every known author's recorded session/input closure must be disjoint from the reader's.
Require positive fresh-context attestation; a different actor/execution id, unknown input closure, missing separation
proof or known-author overlap fails. Unknown target authorship is displayed and alone does not fail this A18 predicate.
Keep `Judgments._independent`, `nonind`, `independent_of_subject` and `RouteEligibility.independent` unchanged:
A18 reading is not a judgment, and their UNKNOWN veto/human judgment exception is not this rule.

`schedule.ready` / `would_issue` expose only eligible routes, and `schedule.issue` rechecks at the held qualified head
before hand-out through `Issuer.issue`; validate the actual selected session/inputs, not merely an actor-name promise.
Expose no-reader WAITING plus HUMAN_ATTENTION naming q and the failed eligibility facts. Reuse the report notification
`Reports._attention({report: q}, ...)` / `_notice` and its retained answered display, with the investigation's wait
remaining visible after acknowledgement; do not rebrand the reader as a judge or add a tenth attention kind.
Policy may supply a route, never waive exclusions. A human executing a bound investigator task needs the same fresh
session evidence; an unbound human statement or NON_AUTHORSHIP_ATTESTATION alone is not an A18 witness.
The selected route's attestation and projection must be tested for both human and agent execution.

## 6. Result admission and refusal attribution

Reuse `authenticate.authenticate`, `authorize.authorize` / `_names_its_contract`, `Workflow.task_workflow`,
`Conformance.bound` / `contract`, `Legality.codes` / `request_codes`, and the ordinary ordered Admission pipeline.
Recompute obligation, contract and reader eligibility; require declared requested frame/qualifying clean rebase,
identity basis on the strictly earlier q and content basis on exact T plus required context. No borrowed run/tenure.
Use existing codes at their existing boundaries, retaining never-lost reports and nonconformant returns as prescribed:

| Boundary | Existing code / treatment |
|---|---|
| Bad wire/schema/system, credentials, role or envelope | Existing `SCHEMA_RECORD`, `SCHEMA_UNSUPPORTED`, authentication codes, `AUTH_ROLE_KIND`, `AUTH_ENVELOPE`; no A18 effect before them |
| Ordinary missing object, invalid target/frame or omitted required basis | `REF_OBJECT`, `REF_TARGET` / `REF_TRANSFORMATION`, `BASIS_MINIMUM` at step 2; malformed optional request content alone has display diagnostics, not blanket report refusal |
| Authenticated A18 result reader is ineligible | `AUTH_ACTOR` at authorization, with exact failed reader facts; task discharge and witness force both withheld; no reinterpretation as independent review |
| Bound obligation gone / duplicate result / duplicate discharge / false discharge claim | `OBLIGATION_NOT_DERIVED`, `OBLIGATION_RESULT_DUPLICATE`, `OBLIGATION_DISCHARGED`, `OBLIGATION_PREDICATE_UNMET` through step 7 |
| Contract/basis/conformance failure | Existing contract/basis checks (`OBLIGATION_CONTRACT_STALE` where applicable; `STALE_BASIS` at step 6); conformance reporting and `CONFORMANCE_RESULT` only for its existing dependent-record effect, not a fabricated request-parser code |
| Gate showing / U exclusions | S-43's `REF_GATE_SHOWING` at step 2; separate `OBLIGATION_GATE_EVIDENCE`, `OBLIGATION_GATE_MISSING_RECORDS`, `OBLIGATION_GATE_COVERAGE` at step 7; Q/REJECT controls unchanged |

No new refusal code is proposed; all independent reached-step failures and precedence remain. New internal display
reasons are not schema enum members or merit refusals. If the build needs new wire grammar, return to its owner.

## 7. Witness and population owners

Extend `MissingRecords._witness_rows` / `_witnesses` to resolve the A18 request binding and recompute this reader
predicate at each use, including REVALIDATE's original contract. Check eligibility without coverage first; only
then apply existing COMPLETE/enumeration/currentness/conformance checks and the authenticated whole-task exemption.
Later overlap removes witness/discharge force, not retained results/gaps; it cannot grant permission to read again.
Keep `Runs.named` / `in_run`, loss withholding, clean-rebase/integration rules and no-cross-tenure checks.
A prospective witness never covers admitted state unless the bound enactment integrates under those rules.

Extend `MissingRecords._build` / `_retained_edges` and existing typed `source_links` traversal: seed q, its retained
request object, derived obligation and typed source closure at the exact T, including a carrier targeting the earlier
producing result of a prospective subject. The requester task/request and earlier gates are examined sources, not
investigator self-exemptions. Link the obligation before any reader result exists; unavailable required objects stay
unknown. Do not traverse unrelated reverse consumers or parse prose. Keep `_resolution_rows`, carry screening,
conflicts, multiple-witness union, gate exclusions and the decision-being-prepared exclusion unchanged.
`project` and existing retained gate-core rendering expose the additional sources/eligibility; no new core format.
If typed refs or the core cannot carry this delta, stop at that owner rather than silently widening it.

## 8. Version, compatibility and qualification

Propose `history.DERIVATION_VERSION`: `ssds-derivation/28` → **`ssds-derivation/29`**, invalidating old checkpoints.
Keep the wire contract pair above, `/4`, schema 2 and all frozen vocabularies; increment again if /29 is occupied
at integration. Regenerate signed scratch fixtures; preserve old receipts with original implementation/stage binding.
Old opaque content under the old build is not retroactively A18 qualification. `/1`–`/3`, schema 1, F1, S-42 policy
and L9h adoption, SD-296 legacy-approval design, PEM, release state and production code are untouched here.
No test suites run in this author task. Every cell below is **unexecuted** and blocks build acceptance until passed
at real owners; synthetic seeded facts, patched authors/coverage and expected failures cannot substitute.
Cold replay versus warm caches is required at material heads, as are signed Admission/Dispatcher/result/gate consumers.
Test-module names are relative to `orchestrator/tests/ssds/`; `test_a18_*` modules are **new proposed owners**.

| Cell | Required acceptance (the retained A18 table above remains the full requirement) | Test module owner |
|---|---|---|
| A18-1: W1, no duty | D1 and D2: counting AUTHOR assessment/no revising review, and separately answered review/acceptance. New source prevents U; request q yields a conformant COMPLETE exact-target reading and U discharge. After the gate becomes a source, no coverage-driven task; q2 reads it and its core. Include policy-gated D3/D4. | `test_a18_gate_coverage.py` |
| A18-2: W1, unknown authors | Unknown-author genesis/import and unrecorded restore of known bytes: agent review is no witness; eligible q-reader discloses UNKNOWN, witnesses coverage and permits otherwise valid U. Known author, overlapping lineage, mere new id and missing known-lineage proof fail. Recorded restore includes producer/restorer without invented UNKNOWN. No investigator self-relief. | `test_a18_reader.py` |
| A18-3: T9 | Both D1/D2: signed r0→r1 cutover with its real acceptance/U, crash before publication, incarnation change before/after takeover wait, actual fence/settlement to r0; include reapply-pending. Keep native tenure/integration, fence-entry run and immediate F. Counting r0 assessment, q-reading where needed, native acceptance and fresh U yield T/DISCHARGED after settlement and while reapplication is pending, without reapplication/rollback. Old r1/old-run gate, missing assessment or missing gate cannot substitute. | `test_phase_g_7biv_fence.py` + `test_a18_recovery.py` |
| A18-4: T24 | D1/D2 × keep-fence/reapply-pending: settled unaccepted r0 in continuing native tenure stays invalid from fence alone; before reapplication integrates, assessment, q-reading, native acceptance and U give third exit T/DISCHARGED in that tenure. Legacy import, lost-r1 or foreign-tenure acceptance, old-run gate, missing assessment/gate fail. Both branches need successful positives. | `test_phase_g_7biv_fence.py` + `test_a18_recovery.py` |
| A18-5: request | Agent/human reports; admitted and prospective-new-subject frames. Replay is idempotent; distinct concurrent requests stay distinct. Missing/duplicate/malformed/unreadable/wrong-version object, wrong T/frame/run, narrative tag, unauthorized submitter or non-earlier producer yields no work; floors survive. No gate-deficit/open-review prerequisite. | `test_a18_request.py` |
| A18-6: ordinary lifecycle | Complete, partial, infeasible, blocked and incomplete returns, in-scope/out-of-scope findings, budget exhaustion, operational failure/retry, concurrent dispatch and result replay follow existing owners: one result/task, iterations within budget, then principal; report floors persist. Coverage PARTIAL alone causes no iteration. Loss/revocation, withdrawal and resolving-record loss retain their ordinary consequences; none creates a coverage-triggered request. | `test_a18_lifecycle.py` |
| A18-7: state and eligibility | Clean rebase, changed content/scope/tenure/run, abandoned/replaced frame, integration, return to earlier bytes, retained/lost request and later author overlap. No retargeting or cross-frame/run/tenure coverage; ordinary lifecycle and loss rules, including REVALIDATE under its original contract. Expose lost sources; missing-reader wait cannot be waived. | `test_a18_binding.py` |
| A18-8: population | Examine q/object/obligation, requester sources and earlier gates; only the eligible witness's own authenticated request/task is exempt. Late source causes no self-trigger. Unreadable sources, unresolved carried BLOCKER and conflicting dispositions remain excluding/unknown; empty investigator resolutions clear nothing. No S2→S3 coverage dependency. | `test_a18_population.py` |
| A18-9: compatibility | New signed `/4` schema-2 fixtures qualify the new semantics; preserve `/1`–`/3`, schema-1 boundaries and F1 before salvage/effects. Earlier opaque content has no A18 effect under its original build. Preserve old receipts with implementation/stage identity; regenerate, never relabel. Reject old cache; cold/warm agree. | `test_a18_compatibility.py` |

**Exact expected-failure conversion:** `test_phase_g_7biv_fence.py::GateBound` methods
`test_t9_t24_d1_third_exit_through_its_gate_blocking` and
`test_t9_t24_d2_third_exit_through_its_gate_blocking`: add the signed q → issued eligible reader → conformant reading
before fresh U/native acceptance, then remove `expectedFailure` only when both pass. Preserve the pre-q refusal
and Q=P contrast in `test_t9_t24_third_exit_gate_fails_closed_sc_7b0s2_w1`; A18 changes its post-q exit, not its premise.
These two methods alone do not cover A18-3/4: add both domains × keep-fence/reapply-pending, crash/incarnation/wait
contrasts, real settlement and old-run/missing-assessment/missing-gate negatives. Keep slice-3 rebind owed.
Affected regressions include existing `test_gate_source_slice2_controls.py`, `test_gate_codes_slice2.py`,
`test_gate_core_slice2.py`, slice-2b and all 7b-iv modules; run them only in the later authorized build.

## 9. Open detailing choices and hand-back

Recommend the shared helper, existing contract pair and /29 above; reviewer may choose an equivalent local placement.
Lifecycle completion must preserve §10.4, not infer discharge from the coverage slot; check the non-item branch explicitly.
Recommend reuse of q's report attention plus persistent WAITING display, avoiding a new attention family; check that
acknowledgement never hides the missing-reader condition. These are proposed concretizations, not new stakeholder policy.
Q1/Q2 stay as SD-295 decided. No scientific D1/D2 authority is changed or judged adequate here.
Claude's bounded check, any register acceptance required by the governing workplan, implementation and all acceptance
cells remain owed. Reopen only if real wire/core/lifecycle owners cannot realize A18; never mask that with an xfail.
