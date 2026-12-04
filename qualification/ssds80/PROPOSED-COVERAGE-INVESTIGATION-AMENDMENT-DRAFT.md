# Proposed amendment A18 — coverage investigation on request

**Accepted as amendment A18 (SD-295, record item 155) with Q1 and Q2 as recommended, and applied word for word to Manual §§10.2, 13.5 and 13.6 and
catalogue §§10.2, 13.5, 13.6 and 15.3.** The text below is kept as drafted. The Stage S and G2 register row, the detailing and the build are owed.

Proposed under SSDP 7.2.1; not accepted, applied or authority to build.
SD-293 chose investigation on request; the stakeholder still decides the text and two choices below.
SC-7B0S2-W1 remains open until acceptance, implementation and qualification.
An authorized report producer requests a reading of an exact subject revision, frame and run.
The request derives one ordinary investigation obligation, with the existing lifecycle and budget.
Known authors may request; the reader must be fresh and outside known authors and their lineages.
Unknown authorship is disclosed; this reading is not an independent review.
The request itself is a source to examine, not another exemption.
Coverage never triggers work: a later source needs another deliberate request.
An investigation may supply coverage, but cannot clear a gap or pass a gate.
Existing report attention floors, revalidation and all other gate conditions stay in force.
The nine acceptance cells below are required evidence, not executed successes.

## Open choices

1. **Q1 — who may request?** Recommend any producer already authorized to submit reports, including an authenticated human and the target's authors, with no new policy key. Distinct requests commission distinct obligations under the ordinary budget; report attention floors still apply.
2. **Q2 — who may investigate?** Recommend a positively attested fresh investigator outside every known content author's identity and recorded lineage. Unknown authorship is disclosed, not a veto; inability to establish separation from a known author is a veto. Humans executing investigator tasks meet the same rule.

Author: Codex, GPT-family AI, requested as `gpt-6-astra`; exact runtime model is not independently attested. This replaces draft `4a07c3f0`; base `9067ee38aeecdc189c6ab07d9235eea5921274b7`. **M** = `orchestrator/docs/ssds-8.0-architecture.md`; **C** = `orchestrator/docs/ssds-8.0-mechanism-catalogue.md`, both at that base. Text below is conditioned on Q1–Q2, not accepted by SD-293.

## Exact Manual additions

Append to **M §10.2**, before §10.3:

> **Coverage investigation on request (A18).** An authenticated request in catalogue §10.2's retained form derives one ordinary `INVESTIGATE` for its exact subject, scope, revision, evaluated frame/enactment and applicable revision run. It requires neither a plan item nor an open review, unanswered acceptance or coverage deficit. S3 derives it from the request and earlier typed facts, never from coverage. Catalogue §10.2 owns request identity, binding and reader eligibility; §§10.3–10.4, 13.7 and 15.2 keep their existing lifecycle, budgets and report-persistence rules. No eligible reader means visible waiting and human attention, not a waived exclusion. Coverage alone never starts or repeats work; a later source needs another deliberate request.

Append to **M §13.6**:

> A requested coverage investigation has an empty product/authority write scope, policy finding homes and all required result disclosures, including `claims`, `findings`, `unverified_assumptions` and typed `missing_records`. It examines the finite source population at a qualified head for its exact target, records examined identities, gaps, unavailable or unexamined sources, carry applicability and authorship limits. It grants no judgment, acceptance, gap-clearance or revision-assessment authority. Its contract creates no follow-on coverage request.

Append to **M §13.5**, after the human-route paragraphs:

> A18 adds an issuance route for an existing investigation witness. The earlier requesting report/object and derived obligation are sources to examine; only §13.5's existing whole-witness-request/task exemption applies. Catalogue §10.2's reader rule is checked at issue, result admission and witness use; it does not weaken §5.10(f) independence. Unknown authorship remains visible. COMPLETE enumeration neither establishes scientific completeness nor discharges a gate. Existing witness, revalidation and gap-disposition rules remain in force.

## Exact catalogue additions

### C §10.2 — replace the INVESTIGATE row and insert the following after the table

| Kind | Trigger (S3) | Holder role (§12.3) |
|---|---|---|
| `INVESTIGATE` | an accepted investigation item; an intake classification need; an admitted A18 request under the rule below | investigator |

> **Activation.** A18 continues the under-development `ssds-rules/4`, schema 2, on signed scratch fixtures only (SD-229, SD-259; 7a-R8, 7b-i-R1/R10, 7b0-R1), with a derivation/cache-version increment and regenerated qualification fixtures; old receipts retain their implementation binding, `/1`–`/3` and F1 stay unchanged, and existing-ledger adoption remains §27.3's separate route.
>
> **Request.** A producer already authorized for reports may submit a nonblocking `FINDING` with sole reason `INSPECTABILITY_GAP`. Its envelope `refs` contains exactly one retained JSON object of this closed form; other refs are ordinary narrative/evidence homes:
>
> ```text
> {kind: COVERAGE_INVESTIGATION_REQUEST, version: 1,
>  target: Target, frame: RequestedFrame, run: RunOrNull}
> ```
>
> `Target` is the existing exact `{subject, scope_id, rev}` triple. `RequestedFrame` is `ADMITTED` or the existing transformation frame descriptor; `run` is §10.2's revision-run identity for a NATIVE D1/D2 subject in that state, otherwise null. At the report's admission prefix the target must exist in that frame and all three must match it. Existing canonical identity encodings apply; the object is data, never executable instructions.
>
> The report itself declares the admitted frame (§7.5). For requested `ADMITTED` state its envelope target is `units: [subject]`; for a transformation it is `records: [producing TASK_RESULT id]`, naming the strictly earlier admitted result establishing that transformation, including a clean rebase. This permits prospective subjects absent from admitted structure; a claimed alias or co-submitted producer is insufficient. Missing, duplicate, unreadable, malformed, wrong-version or mismatched request content derives no investigation and shows the defect; independently admissible report content retains ordinary routing. Untagged prose derives nothing. Authentication, report grammar, reference checks, supersession authority and materiality floors remain, including at least MATERIAL attention for D1/D2. Requesting does not assert a gap or require incomplete coverage.
>
> **Identity and binding.** Use the existing obligation identity construction with kind `INVESTIGATE`, target `Target`, and parameters `{purpose: COVERAGE, request: report_id, context: context_id, run: RunOrNull}`; `context_id` is `ADMITTED` or the producing enactment identity. These are derived parameters, not ledger-envelope fields. Request replay adds no obligation; distinct requests remain distinct. The admission prefix fixes the binding; later evaluation never retargets it. Derive it while the named state holds that target and applicable tenure/run, using ordinary frame, clean-rebase and acting rules (§§5.2, 7, 10.2). Integration preserves the binding only under those rules; a pending or abandoned frame supplies no admitted-state coverage.
>
> The signed task binding names this obligation and the A18 system-contract revision; Admission recomputes it. The result declares the requested frame (or qualifying clean rebase), carries identity reference to the earlier report and content basis for the exact target and required context. Equal bytes alone cannot substitute for frame, tenure or run. Ordinary §§10.3–10.4, 13.7 and 15.2 apply unchanged: one result per task, bounded iterations, operational retries, coordination outside a plan through §12.5, and existing loss, withdrawal and revalidation rules. Coverage state is not task outcome: coverage alone creates no iteration, replacement task or follow-on request. An otherwise current result can remain current while a later source makes coverage incomplete.
>
> **Reader.** Compute known authors of the entire target content by §5.10(b), including recorded restoring/reproducing authors. The investigator must not be a known author, must have positively attested fresh context under §12.2, and its session/input closure must be disjoint from every known author's recorded lineage. Different actor ids alone are insufficient. Unknown authors are disclosed and do not disqualify; missing evidence of separation from a known author does. The brief shows authors, lineage checks and unknown portions. Apply this rule to any human executing the investigator task too; a free-standing human statement is no witness.
>
> Check reader eligibility at issuance, result admission and each witness use. A failed check supplies neither discharge nor coverage; later discovered overlap withholds witness force without erasing retained results or gaps. No eligible route means visible waiting and human attention naming the request and missing eligibility. Policy may provide an eligible route, not waive the rule; assigning another execution id cannot waive it. Requesting and investigating are separate permissions. This reading is not an independent judgment; §5.10(f) and all gap-relief permissions remain unchanged.

### C §13.6 — add this system-contract row

| Obligation kind | System contract |
|---|---|
| `INVESTIGATE` from A18 | Empty product/authority write scope; policy finding homes; `claims`, `findings`, `unverified_assumptions`, typed `missing_records` and all other triggered disclosures. Examine `P(H,T)` at a qualified head, including the earlier report/object and derived obligation; retain examined refs, gaps, reasons for unexamined/unavailable sources, carry screening, unknown authorship and semantic search limits. Ordinary lifecycle and budget; no judgment, gap relief, revision-assessment authority or contract-generated follow-on request. |

### C §13.5 — append after population/witness/revalidation paragraphs

> **A18 source inclusion and witness eligibility.** Include the requesting report, retained object, derived obligation and typed source closure in `P(H,T)` at the exact bound target, also when the carrier names a prospective frame's producing result. The reader must enumerate these earlier sources as examined; the requester's own task/request is not the investigator's self-exemption. Typed identity edges add no prose parsing or unrelated reverse-consumer traversal. A later requester result or other source enters under the ordinary population rule and may require another deliberate request.
>
> The existing whole-witness-request/task exemption is unchanged and applies only after eligibility is established without reading coverage; ineligible witnesses exempt nothing. A18 eligibility additionally requires §10.2's binding and reader rule. S3 derives the obligation independently of coverage, then computes population/witnesses from already-established facts; no S2 predicate reads coverage or request completion. Carry screening, gap assertions, resolutions, conflicts, multiple-witness union and REVALIDATE remain as §13.5 defines them. Investigator proposals cannot clear roots. Unreadable required sources mean unknown coverage. Earlier gates enter the population; the decision being prepared does not.

### C §15.3 — add without replacing ordinary report routing

| Report | Derived obligation | Holder |
|---|---|---|
| Valid A18 request in a `FINDING` | One ordinary exact-target `INVESTIGATE`, in addition to existing report/floor duties | eligible investigator; unavailable reader means visible human attention |

### Detailing and inspectability boundaries

**Stage S/G2 before implementation:** register and review the typed-content effect, exact target/frame/run binding, reader rule, trigger/contract and population edges; reconcile S-38, S-43, slice-2 detailing and 7b-iv T9/T24. S-42 designation is unchanged. No new record kind, envelope field, reason enum, result slot, schema or policy key is proposed. Allocate the contract/cache revisions in detailing. If existing wire grammar or core format cannot carry this delta, return to that owner; do not silently widen it or invent diagnostic enum members. Old receipts are not new qualification.

**O1, proposed within A18 product scope:** retain request identity/target/frame/run, authenticated task bindings, results including shortfalls, examined/unexamined refs, unknown authorship, gaps and proposed dispositions in the existing ledger/objects; operational attempts stay in the journal. Existing task/inspector/gate views must let stakeholders, gate holders and reviewers see who requested/read what, why work waits or a result does not count, and remaining sources/gaps. No new dashboard, scientific quantity store or destructive retention action. This delivery is draft/report only; product changes await stakeholder acceptance, not technical review alone.

## Acceptance cells — proposed; all unexecuted

Use signed scratch histories through real retained-content validation, Admission, S3, Dispatcher issue/selection, result admission, coverage, gate rendering and the ordinary signed human-decision consumer. No seeded obligations, patched author sets, injected coverage answers or expected failures replace positive evidence. Compare cold replay and warm caches at material heads. **U** means an UNQUALIFIED gate acceptance; all other gate terms must hold independently. Required unexecuted cells block implementation acceptance, not delivery of this proposal.

| Cell | Required trajectory and contrast | Owners |
|---|---|---|
| A18-1: W1, no duty | D1 and D2: counting AUTHOR assessment/no revising review, and separately answered review/acceptance. New source prevents U; request q yields a conformant COMPLETE exact-target reading and U discharge. After the gate becomes a source, no coverage-driven task; q2 reads it and its core. Include policy-gated D3/D4. | §§10.2, 13.5, 16.6; workflow/runs, Dispatcher, gate consumer |
| A18-2: W1, unknown authors | Unknown-author genesis/import and unrecorded restore of known bytes: agent review is no witness; eligible q-reader discloses UNKNOWN, witnesses coverage and permits otherwise valid U. Known author, overlapping lineage, mere new id and missing known-lineage proof fail. Recorded restore includes producer/restorer without invented UNKNOWN. No investigator self-relief. | §5.10(b),(f); lineage, Admission, coverage |
| A18-3: T9 | Both D1/D2: signed r0→r1 cutover with its real acceptance/U, crash before publication, incarnation change before/after takeover wait, actual fence/settlement to r0; include reapply-pending. Keep native tenure/integration, fence-entry run and immediate F. Counting r0 assessment, q-reading where needed, native acceptance and fresh U yield T/DISCHARGED after settlement and while reapplication is pending, without reapplication/rollback. Old r1/old-run gate, missing assessment or missing gate cannot substitute. | 7b-iv R5/T9, SD-252; publication/history/runs and gate chain |
| A18-4: T24 | D1/D2 × keep-fence/reapply-pending: settled unaccepted r0 in continuing native tenure stays invalid from fence alone; before reapplication integrates, assessment, q-reading, native acceptance and U give third exit T/DISCHARGED in that tenure. Legacy import, lost-r1 or foreign-tenure acceptance, old-run gate, missing assessment/gate fail. Both branches need successful positives. | 7b-iv T24/R5; GateBound consumers; rebind at slice 3 |
| A18-5: request | Agent/human reports; admitted and prospective-new-subject frames. Replay is idempotent; distinct concurrent requests stay distinct. Missing/duplicate/malformed/unreadable/wrong-version object, wrong T/frame/run, narrative tag, unauthorized submitter or non-earlier producer yields no work; floors survive. No gate-deficit/open-review prerequisite. | content reader, Admission, report/frame binding |
| A18-6: ordinary lifecycle | Complete, partial, infeasible, blocked and incomplete returns, in-scope/out-of-scope findings, budget exhaustion, operational failure/retry, concurrent dispatch and result replay follow existing owners: one result/task, iterations within budget, then principal; report floors persist. Coverage PARTIAL alone causes no iteration. Loss/revocation, withdrawal and resolving-record loss retain their ordinary consequences; none creates a coverage-triggered request. | §§8.3, 10.3–10.4, 12.5, 13.7, 15.2; Dispatcher/Admission |
| A18-7: state and eligibility | Clean rebase, changed content/scope/tenure/run, abandoned/replaced frame, integration, return to earlier bytes, retained/lost request and later author overlap. No retargeting or cross-frame/run/tenure coverage; ordinary lifecycle and loss rules, including REVALIDATE under its original contract. Expose lost sources; missing-reader wait cannot be waived. | §§5.2, 7, 10.2, 13.5, 23.6; history/basis/coverage |
| A18-8: population | Examine q/object/obligation, requester sources and earlier gates; only the eligible witness's own authenticated request/task is exempt. Late source causes no self-trigger. Unreadable sources, unresolved carried BLOCKER and conflicting dispositions remain excluding/unknown; empty investigator resolutions clear nothing. No S2→S3 coverage dependency. | §13.5; source closure, support and U exclusion |
| A18-9: compatibility | New signed `/4` schema-2 fixtures qualify the new semantics; preserve `/1`–`/3`, schema-1 boundaries and F1 before salvage/effects. Earlier opaque content has no A18 effect under its original build. Preserve old receipts with implementation/stage identity; regenerate, never relabel. Reject old cache; cold/warm agree. | §§3.6, 27; Stage S/G2, readers/cache, production composition |
