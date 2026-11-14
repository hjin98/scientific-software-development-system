I don't accept this register as proposed. The common-effect text is sound in direction: it separates attending from unblocking, keeps answers scoped to exact identities and leaves floors with their owners. But three rows contradict the governing judgments, two rows describe an attention that nothing derives, and the model's 5 passing tests (`proposed-model.log`) run against a standalone function, not the code that actually decides these outcomes. I only read files; nothing was run or written.

## Serious challenges

**S1. REDIRECT on a human question breaks the floor rule.** Row 1 (draft line 18) allows REDIRECT on a human question. But a `HUMAN_QUESTION` is always a `CRITICAL` floor: Manual §15.4 at `architecture.md:925`, and in code `reports.py:173,177-178` sets `floor=True`. The draft's own rule says a floor stays with its original authority (line 11), and the model refuses REDIRECT on every floor (`l8m_attention_model.py:49`). The model's redirect test only passes because it builds the question with `floor=False` (`cases_…:35`), a state the runtime never produces. Under §15.6/A8, human attention is discharged only by a human judgment, so a REDIRECT to a principal-held COORDINATE would bypass that.
- **Repair:** in row 1, allow REDIRECT only for non-floor `MATERIAL` reports. Require the successor to be held by an authenticated human (R3) whenever the attention is a floor or `CRITICAL`. Build the test question with `floor=True`.

**S2. The draft contradicts itself on ACKNOWLEDGE for blocked routes.** Line 9 says ACKNOWLEDGE does not close on a blocked route. The rows for the disagreement, delegate and integrity floors (lines 21, 23-24) say it closes the notice, and so does the test `test_acknowledgment_can_close_notice_without_unblocking_work`, which closes an attention with `blocked=True`.
- **Repair:** decide one rule. My recommendation: ACKNOWLEDGE closes the attention only when it is notice-only, whether or not the dependent work is blocked. Rewrite line 9 to match.

**S3. "Notice-only" can't be determined, so ACKNOWLEDGE has no defined scope.** No runtime obligation carries a notice/question/decision class. The model uses `needs_answer`, which is a free input. The integrity row (line 21) defers to "the floor's owner requires notice alone", but no owner says that. §15.4 makes integrity halts `CRITICAL` and "any decision R3 owns".
- **Repair:** add a closed table, keyed on the attention's target form (`report`, `escalated`, `waiting`, `floor:integrity:*`, `floor:objective|criteria:*`, `floor:disagreement:*`, `floor:delegate:*`, `fence`, `pem`), giving the outcomes that close it. This is an authority choice and should be marked for stakeholder acceptance.

**S4. The register doesn't cover both ESCALATE forms in the runtime.** `_escalations` (`reports.py:363-379`) derives `{"escalated": c}` for every acting ESCALATE: report routes, item routes, stale-binding and realignment chains alike. So:
- **(a) Missing rows.** Row 2 covers "item-route ESCALATE" only. Report-route and held-chain escalated attentions have no row.
- **(b) Two attentions for one report.** A `MATERIAL` report that gets escalated carries both `{"report": rid}` (`:295`) and `{"escalated": c}`. Answering one leaves the other open, and §15.6 merge has no representation in the code (grep found none). Meanwhile line 7 says no attention is answered implicitly.
- **(c) Three objects in a realignment chain.** An ESCALATE in a realignment chain creates an escalated attention *and* a human-held next decision (`:806-807`, `:751-752`). Line 28 separates "held decision" from "item-route attention", but this third object, the chain ESCALATE's own attention, is unassigned.
- **Repair:** give rows for (i) report ESCALATE, (ii) item-route ESCALATE (§15.5: it does not answer the route), (iii) chain ESCALATE, keeping its attention distinct from the held decision answered by a human `COORDINATION_DECISION` under R142. Decide whether the duplicate report attention is answered jointly, by explicit merge, or separately.

**S5. F-e and spent-budget attentions don't exist yet.** `_intake_waits` (`workflow.py:466-480`) says outright that both cases derive no attention (R145, R147). The draft writes rows 8-9 without giving the attention's identity, holder or materiality, or how it is derived. Two further problems:
- The budget wait (`n >= budget`, `:478`) never decreases. After a closing ANSWER, the INTAKE task waits with no pending route, which §10.3 calls a defect ("no ready or waiting route").
- The "extant admissible alternate intake route" in REDIRECT doesn't exist: `INTAKE_CLASSIFICATION` producers are only the investigator or the static classifier (`catalogue:486`).
- **Repair:** specify the target, e.g. `{"intake": <INTAKE obligation id>, "wait": "fe"|"budget"}`. For budget, include the policy budget and `n` in params so a changed budget produces a new episode. State that ANSWER doesn't close it while the same wait persists, or that the wait string names the closed attention's ID. Drop REDIRECT from row 9 until a successor exists.

**S6. Signed obligation IDs change when materiality changes.** `make` hashes params (`workflow.py:78-82`), and attentions carry `{"materiality": m}`. That value is computed at the head (`reports.py:158-183`; escalation `:374`): a D1/D2 acceptance, a target reclassification, or a materiality upgrade under §15.6 mints a new ID. So the human's exact-ID decision silently stops closing, and line 28's claim that identifiers don't change is false. The reverse problem (ABA): integrity, waiting and floor keys (`:401`, `:388`, `:485`) don't include the episode, so an old decision closes a recurrence that should be fresh. R81 chose ABA persistence only for fences.
- **Repair:** decide per target form whether materiality leaves the identity (a migration question) or whether a decision on the prior ID carries over. State the ABA rule for each non-fence key.

## Closure, route, cycle and readiness holes

- **Closing ignores the outcome.** `_resolved_by_human` (`reports.py:263-265`) closes on any in-force human decision, whatever the outcome. If widened unchanged, ACKNOWLEDGE would close a question. The draft never names this owner. **Repair:** make it outcome-aware using the S3 table; keep `first_answer` for fence and late attentions.
- **ACKNOWLEDGE then ANSWER is unadmittable.** Admission refuses every non-ACCEPT/REJECT outcome (`authorize.py:165-166`), refuses supersession (`:167-168`), and refuses targets outside the pem/fence/late attentions (`legality.py:148-150`). The duplicate-answer guard covers fences and late publications only (`:114-118`). **Repair:** state the counting rule ("first closing outcome counts; non-closing outcomes may precede it") and extend the duplicate check to cover it.
- **REDIRECT has no time dimension.** The model returns `OPEN` for a non-current successor (`:51`), which merges "refuse at admission" with "reopen later". There is no "covered" state, cycles are a hand-set one-hop flag (`reaches_back`), and "retires the only route" isn't modeled. **Repair:** refuse at admission when the successor is absent or non-current. Reopen at derivation only if it lapses before covering the matter. Compute cycles over the successor graph.
- **Suspended reporter's resumption is unstated.** For a blocking report, ESCALATE itself resolves the COORDINATE (it is in the allowed outcomes, `reports.py:33,304`). The register doesn't say whether the Dispatcher resumes the suspended raiser at the ESCALATE or at the human's answer (§15.3, `architecture.md:914`).
- **Escalation ping-pong.** Row 2 ANSWER sends "directions" back to the principal, who may escalate again, giving a new `{"escalated": c2}` each time with no convergence. The register should say whether a human `COORDINATION_DECISION` may answer the item route directly (§12.4 allows moving up).
- **Two REDIRECT rows have no reachable target.** Row 3's target duplicates §10.3's derived restoring route. Rows 8-9 have no target that exists in the runtime.
- **R92's exit is unstated.** The escalated-attention wait (`workflow.py:1445-1446`) isn't stated as lifted by which part of the proposal.

## Source representation gaps

- **Report identity vs §15.2.** §15.2 says the resolving record targets the report by `identity`. Runtime `HUMAN_DECISION` targets only `target.obligation`, and the report ID sits inside the attention's hash. The draft's "identity basis names that report" and the model's `report_identity` field have no schema slot. Settle whether it is a basis entry, a target field, or derived from the obligation.
- **No fields for the free-text contents.** `REDIRECT.successor`, ANSWER's "actionable reason", and MOOT's "evidence of changed target" have no schema fields in what I reviewed. Model MOOT tests `triggered=False`; the runtime predicate is `changed_since_raised` (`reports.py:210-214`).
- **§15.6 merge** (one judgment answering a merged entry) is neither represented nor reconciled with line 7.

## Proposals, authority choices, and tests vs runtime owners

**Authority choices to label for stakeholder acceptance, not present as fact:**
- MOOT forbidden on floors. This is stricter than §15.2, which shows withdrawn floors as open and lets the decider answer MOOT.
- The S3 closure table.
- ESCALATE row assignments.
- Materiality-in-identity and the ABA policy.
- F-e and budget attention identity.
- Who may answer an item route after ESCALATE.

**Tests don't exercise any runtime owner.** `effect()` is standalone. `blocked` is never read, so `assertTrue(floor.blocked)` checks a constant. None of `_resolved_by_human`, `first_answer`, `decision_attentions`, `authorize.py:161-168`, `_intake_waits` or `readiness` is touched. Untested:
- ESCALATE in either form
- the no-eligible-judge case
- F-e and budget
- R30/R81 unchanged
- revision/MOOT against `changed_since_raised`
- multi-hop cycles
- lapse after coverage

All of these are acceptance cases listed at line 32. Present the model as illustrations, and require the later build's acceptance to run through signed Admission on real ledgers, as line 32 itself says.

## Precise repairs, in order

1. Rows 1-3 and the common text: apply S1, S2 and S4. Add the closure table (S3) as a proposed authority choice.
2. Name the runtime owners the proposal changes: `_resolved_by_human`, `authorize.py:161-168`, `legality.py:114-118,148-150`, `workflow.py:1445`, `_intake_waits`.
3. Specify F-e and budget attention targets with episode params, and state their non-stranding rule (S5).
4. Decide materiality-in-identity and per-key ABA (S6). Correct line 28.
5. Split REDIRECT into an admission check and a derived lapse. Compute cycles over the graph. Keep REDIRECT refused until the successor and report-identity fields exist (the draft's own fallback, line 11).
6. Re-scope the model: set `floor=True` for questions, drop `blocked` or derive it, and add the untested cases above.
