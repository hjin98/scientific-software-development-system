# Proposed amendment A18 — coverage investigation on request

## Stakeholder summary

**PROPOSED: not accepted, applied, build authority or gate evidence of success.**
Governing SSDP **7.2.1**. SD-293 chose the direction; the choices below remain proposed.
SC-7B0S2-W1 remains open pending acceptance, implementation and qualification.
**Version boundary:** no new ledger schema is needed for this form, but changing retained-history
derivation requires §27.3's system-version adoption. A cache bump cannot authorize that change.
Recommend developing new disposable `/4`, schema-2 fixtures only; settle Q3 before any build.
Use an existing `FINDING` with reason `INSPECTABILITY_GAP` and one typed retained request object.
Any existing authenticated report producer may request; known authors may request their own coverage.
One request derives one exact-target `INVESTIGATE`, with one execution and one result at most.
Use a fresh reader outside the target's recorded authors and their known lineages.
Unknown authorship is disclosed; it does not bar this reading or become independent review.
The request is an earlier source to examine, not another self-exemption.
A failed result, loss, changed target or later uncovered source never generates a retry.
Another deliberate request can commission another reading. Simultaneous distinct requests stay distinct.
The result may witness coverage; it cannot relax a gap, accept authority or discharge a gate.
Keep report escalation floors, all other gate conditions, `/1`–`/3`, schema 1 and F1 unchanged.
Both W1 cases and the D1/D2 T9/T24 third exits need signed real-owner acceptance trajectories.
This draft supplies those cells; **none was executed here**.

## Open choices, with recommendations

1. **Q1 — requester and cost.** Recommend any producer already authorized to submit a report, including
   an authenticated human, with no additional policy key. Keep D1/D2 and material-report attention floors.
   An investigation commissioned by this rule cannot itself commission its successor. Distinct requests
   may each cost one execution; there is no global deduplication or automatic queue-draining campaign.
2. **Q2 — reader and one-shot lifecycle.** Recommend the known-author exclusion and no automatic retry,
   including after execution failure or loss, as specified below. Unknown author identities remain a
   disclosed limit. If separation from a *known* author's lineage cannot be established, wait. A broader
   self-reading permission or an automatic retry budget would need different text and acceptance.
3. **Q3 — version activation.** Recommend continuing `/4` only as an explicitly pinned, disposable fixture
   development line: generate new histories and retain earlier fixtures with their original implementation.
   Do not replay an old signed `/4` history under changed semantics and call it unchanged. For adoption in
   a retained lineage, §27.3 requires a distinct system-rules version and its adoption; its identifier and
   G2 disposition must be settled before build. No `/5`, migration or production activation is commissioned
   by this draft. If a single `/4` identifier must reproduce all existing fixtures with one reader, this
   smaller form is insufficient for that version constraint: use a successor version, not a host flag.

Author: Codex, GPT-family AI designer, requested as `gpt-6-astra`; this runtime provides no independent
exact-model attestation. Base `9067ee38aeecdc189c6ab07d9235eea5921274b7` on `claude/round-234`.
Code inspected separately at `75e16c5a5d3d1a5f830643b6b86628ccad125ed1` (`claude/2b-build`).
Aliases **M** and **C** below mean `orchestrator/docs/ssds-8.0-architecture.md` and
`orchestrator/docs/ssds-8.0-mechanism-catalogue.md` at the base. A17 is already allocated.
This is one proposed text, conditioned on Q1–Q3; neither the choice of direction nor this file accepts it.

## Exact Manual additions

Append to **M §10.2**, immediately before §10.3:

> **Coverage investigation on request (A18).** On the ruleset activating A18, an authenticated request
> in the retained form defined by catalogue §10.2 derives one `INVESTIGATE` bound to the exact subject,
> scope and revision, its evaluated frame/enactment and its revision run where applicable. Its holder is
> an investigator. It needs no accepted plan item, open review, unanswered acceptance or gate-coverage
> deficit. It is derived in S3 from the admitted request and earlier typed facts, never by calling the
> coverage projection. The request permits source reading only. Catalogue §10.2 owns its identity,
> eligibility, single-execution contract and lifecycle. Nothing is dispatched when no eligible reader
> exists; the wait and its reason are visible and routed through the existing human-attention mechanism.
> No author or principal may waive the eligibility rule by assigning a different execution id.

Append to **M §13.6**:

> A18's requested investigation has an empty product/authority write scope, policy finding homes and
> the existing required result disclosures, including `claims`, `findings`, `unverified_assumptions`
> and the typed `missing_records` inventory. Its contract asks the reader to examine the finite source
> population for the exact target at a named qualified head; identify gaps, unavailable or unexamined
> sources, authorship limits and carry applicability; and retain the examined identities and reasons.
> It grants no review, acceptance, gap-clearance or revision-assessment authority. One execution and
> one result at most replace the generic iteration and operational-retry defaults for this duty only.
> The task may disclose failure or shortfall, but may not request its own replacement investigation.

Append to **M §13.5**, after the human-route paragraphs:

> A18 adds an issuance route for an investigation witness, not a new kind of witness or gap disposition.
> Its reader must satisfy catalogue §10.2's known-author exclusion when issued and when its result is
> used. Unknown authorship remains visible; this reading is not an independent judgment under §5.10(f).
> The earlier request and its retained object enter the population and must be examined. Only the
> eligible witness's own authenticated request/task has §13.5's existing recursive-examination exemption;
> that exemption neither hides gap entries nor grants disposition authority. A result witnessing COMPLETE
> enumeration is not a claim that every possible omission was discovered or that the gate should pass.

Append to **M §15.2**:

> The A18 reading duty added by a report follows its special one-shot lifecycle in catalogue §10.2.
> It is separate from the report's ordinary attention/coordination duties: its result does not resolve
> them, and their resolution does not answer or authorize another reading. Their existing persistence,
> loss and floor rules remain unchanged.

## Exact catalogue additions and replacements

### C §10.2 — replace the INVESTIGATE row and add its owner text

Replace only the `INVESTIGATE` row:

| Kind | Trigger (S3) | Holder role (§12.3) |
|---|---|---|
| `INVESTIGATE` | an accepted investigation item; an intake classification need; one admitted A18 coverage request under the rule below | investigator |

Insert immediately after the obligation table, before “Obligations belonging to no plan”:

> **Requested coverage (A18).** This rule applies only in the explicitly activated A18 system version
> and schema 2. Before activation, the same retained bytes have no requesting effect; no old admission
> is re-adjudicated and no earlier opaque object is retrospectively made a request. The activation
> disposition must name the version/prefix boundary under §§27.1–27.3. For the proposed disposable `/4`
> build, the boundary is the newly generated fixture's schema-2 activation; earlier fixtures remain
> bound to their original implementation.
>
> **Request.** A producer already authorized for reports may submit a nonblocking `FINDING` with the
> sole reason `INSPECTABILITY_GAP`. Its existing envelope `refs` contains exactly one ledger-stored
> JSON object of this closed form; other refs are ordinary narrative/evidence homes:
>
> ```text
> {kind: COVERAGE_INVESTIGATION_REQUEST, version: 1,
>  target: Target, frame: RequestedFrame, run: RunOrNull}
> ```
>
> `Target` is the existing exact `{subject, scope_id, rev}` triple, not an item or transformation.
> `RequestedFrame` is `ADMITTED` or the existing transformation frame descriptor. `run` is the existing
> revision-run identity of §10.2 for a NATIVE D1/D2 subject in that frame, otherwise null. At the report's
> admission prefix all three must match the named state. The object uses existing identity encodings;
> it is inert typed data, never a command, executable template or free-text selection rule.
>
> The report itself keeps §7.5's admitted frame. For requested `ADMITTED` state its envelope target is
> `units: [subject]`; for a requested transformation it is `records: [producing TASK_RESULT id]`, naming
> the strictly earlier admitted result that establishes that exact transformation (including a clean
> rebase). This permits a prospective subject without pretending it already exists in admitted structure.
> The retained object's target must exist in the requested frame at that prefix; frame/enactment identity
> comes from that earlier result, never from a claimed alias. A report with missing, duplicate, unreadable,
> malformed, wrong-version or mismatched request content derives no investigation and shows the defect;
> independently admissible report content and its normal routing survive. Untagged prose derives nothing.
> All existing authentication, report grammar, reference checks, supersession authority and materiality
> floors apply. In particular a D1/D2 request still has at least MATERIAL attention. A request is not a gap
> assertion or proof of a coverage deficit; asking again on already complete coverage is allowed.
>
> **Identity and binding.** Use §10.2's existing obligation identity construction for `INVESTIGATE`,
> with target `Target` and parameters `{purpose: COVERAGE, request: report_id, context: context_id,
> run: RunOrNull}`. `context_id` is `ADMITTED` for an admitted request, otherwise the producing enactment
> identity; the request retains its exact frame descriptor. These are derived obligation parameters,
> not new ledger-envelope fields. The request id separates otherwise identical requests. Its admitted
> prefix fixes target, applicable tenure and run; later evaluation may not retarget it. The task's signed
> binding names this obligation and the versioned A18 system contract; Admission recomputes that binding.
> Its result declares the requested frame (or a qualifying clean rebase); once integrated, the ordinary
> acting rule applies. It carries an identity reference to the earlier request and ordinary content basis
> for the exact target and required context. The frame/run and target checks apply even if bytes match.
>
> **Reader.** Use the recorded authors of the entire subject content at `Target`, computed by §5.10(b),
> including recorded restoring/reproducing authors. An investigator must have a positively attested fresh
> context under §12.2, must not be any known author, and its session/input closure must be disjoint from
> every known author's recorded lineage. Actor inequality alone is insufficient. Unknown author identities
> are reported as unknown and do not disqualify; absence of enough lineage evidence to establish separation
> from a known author does disqualify. The brief shows the known authors, lineage checks and unknown portion.
> Recheck at issuance, result admission and each use as a witness; later discovered overlap removes witness
> eligibility and is shown, without erasing the result or its gap assertions. Do not weaken the shared
> §5.10(f) independence predicate for any judgment. No eligible route means visible waiting and human
> attention naming the request and missing eligibility; policy may supply an eligible route but not waive
> the exclusion. Requesting and investigating are different permissions: an author may request.
> This contract uses the existing positively attested investigator-task route; a human's free-standing
> statement is not a witness. A human executing an investigator task must meet the same context/lineage
> checks. A result failing the reader check supplies neither discharge nor a witness, even if retained as data.
>
> **One-shot lifecycle.** The following rules override §§10.3–10.4, §13.7 and §15.2 only for this
> added reading duty. Its first admitted bound `TASK_RESULT`, whatever outcome or conformance, answers
> it by existence, even if that result later loses force. A current conformant COMPLETE task result
> discharges the reading duty; a partial, blocked, infeasible or nonconformant result leaves it answered
> without discharge. Answering never establishes coverage. No result means no answer; an execution that
> failed or whose outcome is unknown is shown as failed/unknown operational state, not successful work.
> Dispatcher issues at most one task and starts at most one execution for this obligation, using its
> existing intent/effect journal. It does not retry execution or issue a second task automatically.
> Exact signed submission replay remains idempotent; transport recovery may finish delivery of the same
> result and never rerun its producer. With an unreconciled launch or lost journal it waits for reconciliation,
> not guessed re-execution. Derived obligations do not depend on the journal.
>
> A deliberate new report identity authorizes one new investigation, including after failure or a later
> source. Identical admission-request replay adds nothing. Distinct simultaneous reports derive distinct
> duties; normal serialization/leases still apply. No automatic coalescing, supersession, follow-on request,
> iteration, `REVALIDATE` or `REQUALIFY` is derived from this request/result. Normal revalidation of a gate
> is unaffected and cannot mint an investigation. The first result's loss or revocation never resets the
> spent request. A new request need not wait for an older failed or unknown execution; its id and resulting
> costs remain separate and visible, and neither execution may submit two results.
>
> Withdrawal or supersession of the request by its authorized raiser ends its unperformed reading duty;
> it does not retract an already admitted result or its gaps. A changed target, scope, applicable tenure
> or run, a replaced/abandoned enactment, or a loss boundary after the request ends its reading permission
> permanently. Returning to earlier bytes does not restart it. A clean rebase of the same enactment keeps
> the same duty only while target/run and every required basis entry still hold; otherwise it ends.
> Integration of that enactment preserves the same duty/result when those checks hold, using §5.2's acting
> rule; a pending or abandoned frame supplies no admitted-state witness. No non-acting frame request can
> confer coverage merely because its carrier report is in the admitted frame. A request from an abandoned
> loss interval is unavailable, not reconstructible by guessing; a retained pre-loss request is ended,
> even if its result or whether it ran is unknown. A post-loss request may read what remains, but cannot
> restore unavailable evidence or evade ordinary loss withholding. Ordinary human-attention obligations
> remain governed by §15.2 and may reopen; they never restart this reading duty.
>
> Retired requests, answers and non-counting witnesses remain inspectable. End of reading permission
> prevents a late result from discharging the duty or supplying coverage; independently admissible
> never-lost reports are still retained through the normal salvage path. Results admitted before the end
> keep only the witness force allowed by their current target, frame/run, basis, eligibility and loss
> checks; a loss of that force supplies no automatic replacement. A later source alone does not revoke
> the old result: coverage is recomputed at the new head and can become incomplete.
> An ended target/scope/tenure/run or enactment binding never regains A18 witness force by returning to
> matching bytes. Withdrawal of the requesting report alone does not end a completed witness's force.

### C §13.6 — add one system-contract row

| Obligation kind | System contract |
|---|---|
| `INVESTIGATE` from an A18 request | Empty product/authority write scope; policy finding homes; `claims`, `findings`, `unverified_assumptions`, typed `missing_records` and all other triggered disclosures. Read `P(H,T)` at a qualified head and the requesting report/object; retain examined refs, gaps and reasons for unexamined/unavailable sources and carry screening. Record unknown authorship and semantic search limits in the existing disclosures. One execution, no automatic retry, one result; §10.2 owns the exceptions to generic budgets. No judgment, gap relief, revision-assessment authority or follow-on coverage request. |

### C §13.5 — append after the population/witness/revalidation paragraphs

> **A18 request inclusion.** Include the requesting report, its retained object and their typed source
> closure in `P(H,T)` for the exact bound target, including when the carrier targets the producing result
> of a prospective frame. All other population rules remain. An eligible A18 result must actually enumerate
> those earlier sources as examined; the requester's task/request is not the investigator's self-exemption.
> The investigator's own derived obligation is also an earlier source to examine, not exempted by its task.
> If a result or other source from the requester arrives later, ordinary population rules include it and
> may require another deliberate request. Recognizing the typed request adds only declared identity edges;
> it neither scans prose nor follows reverse consumers.
>
> The existing whole-witness-request/task exemption is unchanged. It applies only after that witness's
> eligibility is established without reading this S3 projection; an ineligible witness exempts nothing.
> A18 eligibility additionally reads §10.2's exact binding and reader rule. No S2 predicate reads coverage,
> request completion or the gate's disposition. S3 derives the request obligation independently of coverage,
> then computes populations/witnesses from already-established facts. Typed gap entries, carry screening,
> effective resolutions and conflicts keep A14's rules; an investigator's proposed resolution cannot clear
> a carried or direct root. Unreadable request content or another required source remains unknown coverage.
> Multiple eligible witnesses may jointly cover the finite population. Earlier gate decisions still enter
> it; the decision being prepared does not. No finite enumeration claim supplies scientific completeness.

### C §15.3 — add one row without replacing ordinary routing

| Report | Derived obligation | Holder |
|---|---|---|
| Valid activated A18 request in a `FINDING` | One coverage `INVESTIGATE` under §10.2, in addition to all ordinary report/floor routing | eligible investigator; no eligible reader routes visible human attention |

## Acceptance cells and affected owners — proposed, all unexecuted

Every positive below needs an authenticated scratch history through real retained-content validation,
Admission, S3 obligation derivation, Dispatcher selection/issue, result admission, coverage, gate rendering
and the ordinary signed human-decision consumer. No seeded obligations, monkeypatched author sets or
injected coverage answers qualify a cell. Compare cold replay and warm cached derivation at material heads.
Fixture signing keys are disposable; no production ledger or key is needed. Observed earlier refusal remains
a failure to reach the cell, not a passing substitute. Owners are semantic components, not invented assignees.

| Cell | Signed trajectory and required contrast | Acceptance owners |
|---|---|---|
| A18-1 — W1, no duty | For D1 and D2, admit an AUTHOR result with counting in-run revision assessment, so no revising review is owed; separately construct an answered acceptance/review history. After a new same-target source, show U refused for coverage. Admit request q, issue exact-T investigation, admit its conformant COMPLETE result reading q and all required sources, freshly render/sign U and obtain ordinary gate discharge with all other terms T. Repeat after that gate becomes a source: no task appears until q2; q2's reader examines the earlier gate/core. Include a policy-gated D3/D4 counterpart. | M/C §§10.2, 13.5, 16.6; `derivation/{workflow,runs,missing_records}.py`, Dispatcher, gate Admission/brief consumer; slice 2b |
| A18-2 — W1, unknown authors | A genuinely unknown-author genesis/import target, then an unrecorded restore of known bytes: independent agent review supplies no witness; q permits a fresh investigator separated from every known author and disclosing UNKNOWN. Its result witnesses coverage; an otherwise eligible human's U can pass. Negative: known author or overlapping lineage, mere new actor id, missing known-author lineage proof, or investigator self-relief leaves the affected check unsatisfied. Control: recorded restore of wholly recorded content includes producer and restorer, without manufacturing UNKNOWN. | M §5.10(b),(f); C §§10.2, 13.5; `history.py`, lineage/selection, Admission, missing-record projection |
| A18-3 — 7b-iv T9 | For **each D1 and D2**, signed changed-subject r0→r1 cutover with its own real U/acceptance, crash before publication, incarnation change, actual fence and settlement returning r0. Assert retained native tenure/integration, fence-entry run and immediate F. Obtain counting r0 revision assessment; when agent review is not a witness, q supplies the eligible investigation. Native r0 acceptance plus fresh U yields valid T and DISCHARGED in that retained tenure, without reapplication or rollback. Old r1/old-run gate, missing assessment and missing gate each leave the ordinary failing term. | 7b-iv R5/T9; SD-252; M §§7.6, 19.5, 22.3; publication/history/run owners and slice-2 gate chain |
| A18-4 — 7b-iv T24 | Independently run **D1 and D2 × keep-fence and reapply-pending** histories. Settled r0 is unaccepted in continuing native tenure; keep-fence alone gives no validity. Before any reapplication integrates, admit r0's assessment, q/investigation, native acceptance and U; third exit is valid T, GATE DISCHARGED, same tenure. Pre-cutover legacy import, lost-r1 acceptance, foreign/other-tenure acceptance, old-run gate, absent assessment or absent gate must not substitute. Preserve the positive in both branches; an expected failure or a “two exits only” oracle does not close it. | 7b-iv T24/R5, SD-252; `test_phase_g_7biv_fence.GateBound` consumers, native acceptance/run and gate owners; slice 2b, rebind at slice 3 |
| A18-5 — request/binding | Real agent report and authenticated human report; admitted and prospective-new-subject frames. Missing/duplicate/malformed/unavailable object, wrong version, nonexistent or mismatched T/frame/run, unknown tag in narrative, unauthorized submitter and co-submitted rather than earlier producer never issue work. Floors and ordinary attention survive; no gate-deficit or open-review prerequisite. | schema/content reader, Admission steps 1–3, report routing, frame/history, system-contract/brief owner |
| A18-6 — single execution | Identical request replay, two distinct simultaneous requests, two dispatchers racing on one duty, COMPLETE/PARTIAL/BLOCKED/INFEASIBLE/incomplete disclosure, failed/unknown launch, lost journal, repeated result and transport replay. At most one task/execution/result per q; no automatic replacement/iteration; q2 is distinct. Result revocation or loss cannot reopen q; request withdrawal cannot erase admitted gaps. | Dispatcher intent/leases/collection, Admission step 7, workflow/result and report persistence |
| A18-7 — frame/loss/eligibility | Clean same-target rebase preserves one identity; changed target/scope/run, abandon/replacement, return to old bytes and loss do not restart it. Integrate the same enactment: applicable witness starts acting admitted without issuing another duty. Foreign frame does not act. Pre-loss retained q and abandoned-interval q never dispatch again; q2 after loss exposes missing sources. Later known-author overlap withholds witness force. | M/C §§5.2, 7, 10.2, 23.6; lifecycle/history, eligibility, witness projection and cache |
| A18-8 — population and separation | q and retained object must be examined; q's co-submitted unrelated report/result is not exempt. Eligible witness's own request remains narrowly exempt. A late source/earlier gate requires fresh reading, not a self-trigger; unreadable content, an unresolved carried BLOCKER and conflicting dispositions remain excluding/unknown under their owners. Empty investigator resolutions never relax a root. Prove no S2→S3 coverage dependency. | C §13.5; source links, missing-record projection, support dependency boundary, U gate exclusion |
| A18-9 — compatibility | Newly generated activated fixture positive; schema 1, `/1`–`/3`, pre-activation retained object and wrong ruleset remain inert/refused by their existing boundary. Replay preserved signed histories with their pinned original version. F1 still refuses forbidden kinds before salvage and no coverage route opens a producer. Old cache is rejected and cold/warm results match on new fixtures. | M/C §§3.6, 27; Stage S/G2 register, version/schema readers, F1 and cache owner |

**Stage S/G2 before implementation.** Add a reviewed register disposition (number assigned by its owner)
for the existing report carrier's typed-content effect, new investigation trigger/contract, eligibility,
single-execution/loss exceptions, frame binding, population edges and version activation. Reconcile S-38
(population/witness), S-43 (boundary diagnostics), slice 2 detailing and 7b-iv T9/T24. S-42 stakeholder
designation is unchanged; holding a gate or requesting coverage grants no missing-record relief permission.
No new record kind, envelope field, reason enum, result slot, ledger schema or policy key is proposed.
Exact diagnostic membership is for the existing Stage S/register process: do not invent enum members in
schema 2. The object tag is a retained-content contract, not a ledger kind. If its proposed form needs a
closed wire-grammar addition in detailing, return to the schema owner instead of silently widening schema 2.
Bind the system-contract revision and bump the semantic derivation/cache identity (inspected code uses
`ssds-derivation/27`; allocate the next free identity at implementation, not by this draft). Cache invalidation
does not replace system-version adoption. No core-object format change is needed if existing coverage,
source identities and disclosures can expose the requested facts; otherwise return that need to its owner.

**Retention and inspectability (O1, proposed within the amendment).** The canonical realized record remains
the ledger and retained objects: request identity/T/frame/run, authenticated binding, result including failed
or partial outcome, examined/unexamined refs, unknown authorship, gaps and proposed dispositions. Operational
launch uncertainty stays in its existing journal and is displayed as operational. Stakeholders, gate holders
and reviewers must be able to ask through existing task/inspector/gate views: who requested and read what,
whether the duty ran or ended, why no reader/result counts, and which sources and gaps remain. These existing
product projections, with the A18 delta, are **within proposed product scope**, not implemented here. No new
dashboard, scientific quantity, raw-data store, destructive retention action or external source search is
proposed. Present deliverable: this draft and the agent report only. All product changes wait for acceptance.
