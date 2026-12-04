# Proposed amendment A19 — separate approvals for LEGACY content

Proposed under SSDP 7.2.1; not accepted, applied or authority to build.
SD-296 chose separate approvals as a direction; the stakeholder still decides this text.
A legacy process approves its content; SSDS approves the work its item performed on it.
An imported legacy acceptance must no longer fail validity solely for a missing SSDS gate.
An SSDS work gate must be obtainable while the subject stays LEGACY.
Use the existing acceptance import, GATE obligation and GATE_DECISION, with an exact work binding.
A surviving native approval is history, not a substitute for that work binding.
Mixed-mode work satisfies each subject's applicable terms together.
All non-gate safeguards remain; SD-125's missing-acceptance amendment stays separately owed.
SC-LG-1 remains open pending acceptance, implementation and qualification of both effects.
The acceptance cells below are requirements, not executed successes.

## Open choices

1. **Q1 — acceptance before work approval?** Recommend requiring a current imported acceptance of each changed LEGACY triple before its work gate can ACCEPT. This makes both approvals explicit; the alternative would allow integration while the changed content remains unaccepted. An import at `P` permits only a QUALIFIED decision, where provisional continuation is allowed; an absent/non-current import supplies no approval. This additional prerequisite is proposed, not already decided by SD-296.
2. **Q2 — work approval reuse?** Recommend binding to the item obligation, producing enactment, subject triple and tenure. Clean machinery rebases may preserve it under existing rules; another item, iteration, tenure or restored-byte enactment needs its own approval. Reuse by unchanged subject triple alone would approve work the holder never saw. Keep the existing broader reach of adverse gates.
3. **Q3 — SD-125 now?** Recommend a separate complete amendment. It changes `sat(validity)` for missing acceptance, including §§19.5 and 20.2, and needs the reconstructed-ancestor condition and a rule that cannot promote revoked, quarantined, lost or stale support to `P`. Those are not gate terms and cannot fit in these sentences without silently widening A19. No part of SD-125 is claimed implemented or closed here.

Author: Codex, GPT-family AI, requested as `gpt-6-astra`; exact runtime model is not independently attested. Base: `5474907de5dad746982f0463b2da5b6499c99076`. **M** = `orchestrator/docs/ssds-8.0-architecture.md`; **C** = `orchestrator/docs/ssds-8.0-mechanism-catalogue.md`, at that base. This text assumes Q1–Q3 as recommended. Basis: SD-296, record item 155, and `qualification/ssds80/SC-LG-1-LEGACY-GATES-75E16C5A-CODEX.md`; its probes are prior evidence, not rerun here.

## Exact Manual edits

In **M §5.5**, replace “every required human gate's term” with “every required human gate's term applicable under catalogue §5.5's A19 mode rule”.

Append to **M §10.4**:

> For an item working on LEGACY content, catalogue §10.4's A19 work binding applies to its required gates. Plan lint and the remaining discharge terms are unchanged; lack of an eligible work decision is a missing check, and discharge remains unlatched.

Append to **M §11.5 step 3**:

> For a candidate changing LEGACY content in a gated domain, catalogue §10.4 identifies the two approving actors and binds their records to the candidate. Mixed-mode candidates use §19.1's union of obligations in the evaluated frame; a cutover's prospectively NATIVE subjects keep the ordinary native terms. No gate decision authorizes a mode transition or a meaning-changing cutover.

In **M §19.2**, retain the first two sentences and replace the last sentence with:

> Catalogue §5.5 owns the A19 gate exception; catalogue §10.4 owns SSDS item approval. Without a current imported acceptance, A19 supplies no validity or provisional-reliance fallback. The provisional-reliance direction in SD-125, including the related cases in §§19.5 and 20.2, still requires its separate amendment; an SSDS work approval cannot discharge that debt.

## Exact catalogue edits

### C §5.5 — append after the support definitions; amend the gate-term explanation as specified

> **A19 effect 1 — LEGACY subject validity.** In `valid(s)` only, the conjunction over required human gates is empty (`T`) when `mode_G(s) = LEGACY(p)`. The mode-appropriate acceptance remains the exact-triple, current-tenure `LEGACY_ACCEPTANCE` in `ACC(s)`. All other factors in `valid`, `current` and `sat`, including required judgment kinds, evidence, `base`, `ok` and `qual`, are unchanged. Thus an SSDS gate, whether a new work approval or a retained native decision, supplies no LEGACY subject-validity term; this changes neither the acceptance import nor the legacy process's own approvals.
>
> In the gate-term explanation, replace the sentence beginning “A holder who accepts with a stated material limitation” through its discharge consequence with: “A holder's QUALIFIED decision contributes `P` wherever this gate is required: native subject support follows `valid`, and item discharge follows §10.4; provisional continuation remains limited by §10.5.” Append to the sentence about unchanged-triple reuse across tenure restart: “This does not satisfy an A19 work binding; a native gate surviving rollback supplies no A19 work approval. Its history, challenges and adverse reach remain under §§5.10 and 19.7.”

### C §10.4 — insert after the discharge predicate, before the item-route paragraphs

> **A19 effect 2 — approval of SSDS work.** For each gate required by an accepted item's contract/policy on a subject that is LEGACY in the evaluated state, use the existing `GATE`/`GATE_DECISION` to approve that item's work only. The human gate holder approves SSDS conformance, review and required evidence for that work; the declared legacy process accepts the changed content, evidenced by the existing `LEGACY_ACCEPTANCE`. ACCEPT requires a current such import of the resulting exact triple in its evaluated tenure; `P` permits only QUALIFIED ACCEPT and only where the item's kind permits provisional continuation. No import, or an import at `F`, leaves ACCEPT unavailable; it does not prevent rendering a refusal or a conformant REJECT. An unchanged subject's applicable acceptance requirement is not waived.
>
> **Binding.** Use §10.2's existing obligation identity construction, kind `GATE`, ordinary gate/subject-triple target, and derived parameters `{item_obligation: o, enactment: e, tenure: t}`. Here `o` is the existing item-obligation identity, `e` its producing-task enactment identity (§5.2), and `t` the subject's tenure in the evaluated frame. Derive this gate for a pending candidate or for the latest integrated enactment whose work §10.4 still reads, including every retained subject/output; never narrow the accumulated subject set. Binding components come from authenticated task/result, structure and frame facts, never from discharge or coverage; S2 must not read S3. The exact binding is retained in the signed evidence core and recomputed by rendering, Admission and discharge. It is not a new record kind or human judgment class.
>
> For this item term, `elig(g)` contains only decisions with that exact binding, acting in the evaluated state, unsuperseded, authenticated by an eligible holder and on the exact gate/subject triple. Use the existing minimum `gterm`, currency, qualification and revalidation rules. A decision from a different item, enactment or tenure, or without this binding, is ineligible even if bytes match. A clean machinery rebase may reuse a decision only within the same enactment, with the same triple/tenure and all its premises still satisfied. A new iteration or reapplication is a new enactment. Pending/abandoned-frame decisions cannot support admitted state; integration preserves eligibility only through the ordinary acting rule.
>
> Mode and binding restrict positive use, never adverse reach: §5.10's gate REJECT, challenge, revocation, supersession and relief rules remain on the gate and triple across frames, runs, items and tenures. Item changes do not evade them. Any qualified holder's eligible passing decision enters the minimum; a stale one cannot be ignored in favor of a newer pass. A qualified decision cannot discharge GATE provisionally (§10.5); item continuation and revalidation use their existing rules. The legacy process's acceptance cannot supply this item gate, and its import must not depend on this gate or the item's discharge; ordinary support-cycle refusal remains.

### C §§4.3, 10.2 and 16.6 — append the following owner-local consequences

To **C §4.3**, append to the GATE_DECISION basis row:

> An A19 ACCEPT additionally carries `record` premises on the resulting triple's imported legacy acceptance and on the bound enactment's producing TASK_RESULT and current required transformation review(s); `content` on the accepted item revision with `PLAN_CONTROL` consumption (§11.2). The retained core identifies the exact §10.4 binding. Ordinary basis, loss and acting rules apply; no permissive premise is inferred from narrative or identity-only evidence. REJECT keeps its existing minimum and adverse force.

To **C §10.2**, append after the obligation-kind table:

> Required gates on LEGACY item work are derived with §10.4's A19 binding; producer lookup and human answering distinguish concurrent bindings on the same gate/triple. They derive no native acceptance or native revision-run obligation merely from the subject's D1/D2 label. Existing AUTHOR/reviewer duties still apply to the work. Waiting, answered, revalidation, budget and holder rules remain unchanged; missing prerequisites are shown, never treated as passes.

To **C §16.6**, append:

> An A19 core asks approval of the identified SSDS work and shows item, enactment, triple, tenure, mode, legacy acceptance and its evidence, required work reviews/evidence, and every existing adverse/coverage disclosure. It must not label this decision legacy-content acceptance. The existing adequacy, qualification, required-evidence, missing-record, coverage, independence, holder and secret-boundary checks all remain. Historical decisions retain their original scope; old cores with no work binding cannot supply it. Stage S must register a versioned core-format extension for this binding and its recomputation; never reinterpret retained `ssds-gate-core/1` bytes.

### C §§11.5 and 19.2 — local routes

Append to **C §11.5 step 3**:

> Evaluate LEGACY item gates under §10.4's A19 rule on the actual candidate; all other integration checks remain. A mixed-mode candidate satisfies the union of its subjects' applicable obligations in that frame, including native acceptance/run/gate requirements for a cutover. A native consumer may rely on the legacy import independently of that legacy subject's SSDS item-gate outcome, subject to all remaining support terms. Acceptance of one mode's work cannot substitute for another's approval or for a required release.

In **C §19.2**, make exactly the same last-sentence replacement as M §19.2 above. No change to absorption, reconstruction, promotion, releases, quiescence, rollback baselines or fresh-tenure acceptance rules in §§19.1, 19.3–19.7.

## Detailing and inspectability boundaries

**Before any build:** obtain the text's check and stakeholder acceptance, then settle/register the affected Stage S/G2 rows, obligation/core binding and loss/revalidation consumers. Continue only the under-development schema-2 `ssds-rules/4` scratch route, with new derivation/cache identity and regenerated qualification fixtures. Frozen `/1`–`/3`, F1 and old receipts remain unchanged; existing-ledger adoption is separately governed by §27.3. No envelope-field, record-kind, policy-key or judgment-class addition is proposed. If exact work binding cannot be represented and authenticated through existing records plus the registered core extension, return to D3 before implementation. A19 accepts none of the still-open unrelated gates.

**O1 — proposed within A19 product scope:** retain and expose the existing imports, work decisions, exact bindings, cores, review/evidence premises, failures and waiting reasons in existing gate/inspector views. Stakeholders and reviewers must be able to answer “who accepted this content?”, “which SSDS work was approved?” and “why does either approval no longer count?”. No scientific quantity store, new dashboard, destructive retention action or new scientific-result claim. This delivery adds only the draft and author report; product scope binds only on stakeholder acceptance.

## Acceptance cells — proposed; all unexecuted

Use signed scratch histories through the real import, support, item, prepare/show/sign, Admission, integration and replay consumers; cold and warm derivation must agree. All unrelated prerequisites hold in positive cases. No hand-seeded obligations or replacement oracle qualifies a cell. Missing execution blocks implementation acceptance, not this proposal's delivery.

| Cell | Required trajectory and contrast |
|---|---|
| A19-1 — subject effect | D1–D4 LEGACY exact current import, policy gate absent: validity and a real native validity-mode consumer reach `T` without an SSDS gate. Remove/stale the import: no `T` and no new `P` fallback. Gate-only approval never substitutes. |
| A19-2 — work effect | Gated item changes LEGACY content: legacy owner accepts resulting exact scope/revision; import, conforming result/review, fresh work gate and real integration succeed while LEGACY. Missing/stale/wrong-scope/old-tenure import or missing gate fails; absorbed legacy work is not an item receipt. |
| A19-3 — work identity | Same triple in two items, iterations, partition enactments, tenure restarts and restored-byte reapplication: no cross-use. Clean rebase preserves only eligible same-enactment support; changed premises require ordinary revalidation. Check retained outputs and post-integration reopening. |
| A19-4 — rollback | Surviving native gate plus fresh legacy import: subject validity ignores the gate; an SSDS item still needs its bound work approval. Old imports do not revive. Prior REJECT/challenge/revocation still bites, including after identical-byte return; recutover keeps native run rules. |
| A19-5 — mixed modes | One real item changes LEGACY and NATIVE subjects: both applicable approval paths compose and integrate; omit either side and refuse. Include prospective cutover, part/scope changes and required releases; no meaning-change shortcut. |
| A19-6 — safeguards | Missing required judgment/evidence, quarantine, loss/continuity, challenge/revocation, adverse review/gate, stale or QUALIFIED holder, missing coverage/root: each retains its existing exclusion or cap. Multiple holders use minimum; new pass cannot erase qualification. No circular import/work support. |
| A19-7 — compatibility | Replay frozen `/1`–`/3` unchanged. Old core/receipt cannot acquire an A19 binding; wrong/missing/tampered work binding, unauthorized holder, stale showing and abandoned frame fail. New core's binding is actually shown and signed, not an unsigned selector. F1 and real-ledger guards remain. |
