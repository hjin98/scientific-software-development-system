# Proposed amendment A19 — separate approvals for LEGACY content

**Accepted as amendment A19 (SD-297, record item 156) with Q3 as recommended, and applied word for word to Manual §§5.5, 10.4, 11.5 and 19.2 and catalogue §§5.5, 10.2, 10.4, 11.5 and 19.2.** The text below is kept as accepted. Detailing and build are owed.

Proposed under SSDP 7.2.1 and SD-296; not accepted, applied or authority to build.
The legacy process accepts its content; SSDS approves its item's work on it.
Use existing imports and gates, with their existing exact-triple reuse rules.
An item's gates do not apply to a plan, the manifest, policy, or unclassified or external content; every other check on those stays.
No new work binding, record, basis requirement or evidence-core format is needed.
SC-LG-1 stays open pending text acceptance, implementation and qualification of both effects.

**Q3 — SD-125 now?** Recommend a separate complete amendment: its missing-acceptance `sat(validity)` rule also covers reconstruction and external acceptance (§§19.5, 20.2), needs the reconstructed-ancestor condition and must preserve adverse/loss/quarantine restrictions. A19 supplies no partial fallback and does not close that debt.

Author: Codex, GPT-family AI, requested as `gpt-6-astra`; runtime variant not independently attested. Base: `5474907de5dad746982f0463b2da5b6499c99076`. **M** = `orchestrator/docs/ssds-8.0-architecture.md`; **C** = `orchestrator/docs/ssds-8.0-mechanism-catalogue.md`, at that base. This text assumes Q3 as recommended; it supersedes the draft at `0fc790b0`.

## Exact owner edits

Append to **C §5.5** after the support definitions:

> **A19 effect 1 — LEGACY subject validity.** In `valid(s)` only, the conjunction over required human gates is empty (`T`) when the evaluated state's mode is `LEGACY(p)`. `ACC(s)` still requires the exact-triple, current-tenure `LEGACY_ACCEPTANCE`; every other support factor is unchanged. An SSDS gate contributes no LEGACY subject-validity term.

In **C §5.5**, replace the sentence beginning “A holder who accepts with a stated material limitation” with:

> A holder's QUALIFIED decision contributes `P` wherever this gate is required: subject support follows the mode rule above, and item discharge follows §10.4; provisional continuation remains limited by §10.5.

Append to **C §10.4**:

> **A19 effect 2 — SSDS work approval.** The gates an item requires on LEGACY subjects are derived and decidable as on NATIVE subjects, using the existing `GATE` obligation, exact gate/subject triple, eligible human holder, showing, `GATE_DECISION` and minimum `gterm`. On LEGACY subjects these gates are read by the item's gate term only; the holder approves SSDS work, not legacy-content acceptance. No additional import prerequisite is imposed on the gate: until a current legacy acceptance is imported, the changed content lacks that acceptance for validity, without adding a new integration condition. Existing required premises still apply. Existing acting, supersession, currency, revalidation and qualification rules apply; only NATIVE D1/D2 subjects bind a revision run. An eligible native decision surviving rollback counts for the item's gate on the unchanged triple; old acceptance imports do not revive. Required gates on retained subjects remain owed. All remaining discharge, review, conformance, evidence and integration terms, and §5.10's adverse reach and relief rules, are unchanged.

> **A19 effect 3 — item gate population.** In §10.4's item gate conjunct only, omit subjects of kinds `PLAN`, `MANIFEST`, `POLICY`, `UNCLASSIFIED` and `EXTERNAL`. For every other subject in `subject(o)`, including `LEGACY(p)`, the item's gates remain required even when no `GATE` obligation is open. Keep `subject(o)` and every other item term unchanged, including authorization, review, plan acceptance, protected-surface and mode/enactment requirements.

Append to **C §10.2** after the obligation-kind table: “LEGACY item gates follow §10.4's A19 rule; this derives no native acceptance or native revision-run duty for those subjects.”

## Manual and integration routes

In **M §5.5**, replace “every required human gate's term” with “every required human gate's term applicable under catalogue §5.5's A19 mode rule”. Append to **M §10.4**: “LEGACY item gates follow catalogue §10.4's A19 rule; the remaining discharge terms and unlatched discharge are unchanged.”

Append to **M §11.5’s Integration passage and C §11.5 step 3**: “Evaluate LEGACY item gates under catalogue §10.4's A19 rule. Mixed-mode work satisfies §19.1's union of applicable obligations in the evaluated frame, including ordinary native terms for prospective cutover subjects; no gate substitutes for a required mode transition, legacy release or cutover condition.”

In **M and C §19.2**, keep all three sentences and append: “Catalogue §§5.5 and 10.4 own A19's subject and item rules. The missing-acceptance provisional-reliance direction of SD-125, including §§19.5 and 20.2, remains owed as a separate amendment; A19 supplies no such fallback.”

**Inspectability within proposed scope:** existing gate briefs and inspector views expose the import and its evidence, SSDS decision, qualifying records, failures and waiting reasons, distinguishing content acceptance from work approval. No new field or format. **Before any build:** Claude's check and stakeholder acceptance, then affected Stage S/G2 registration and qualification. Only the under-development schema-2 `ssds-rules/4` scratch route changes; frozen `/1`–`/3`, F1, old receipts and §27.3's separately governed existing-ledger adoption stay unchanged. No unrelated gate is closed.

## Acceptance cells — proposed, all unexecuted

Use signed scratch histories through real import, support, item, prepare/show/sign, Admission, integration and replay consumers; cold/warm derivation must agree. No hand-seeded obligations or replacement oracle. Missing execution blocks implementation acceptance.

| Cell | Required trajectory and contrast |
|---|---|
| Subject | D1–D4 LEGACY exact current import, required gate absent: otherwise valid support and a real native validity consumer reach `T`. Remove/stale/wrong-scope/old-tenure import: no `T` or new `P` fallback; a gate never substitutes. |
| Work | A gated item changes LEGACY content: policy-required and item-only required gates can be prepared, shown, signed and read by real integration. Missing gate blocks. Gate/integration may precede import when all other terms hold; content remains invalid until import. |
| Reuse and rollback | Eligible same-triple decision counts across items and tenure restart, including a surviving native decision after rollback. Fresh legacy import is separately needed for validity. Changed triple, stale premises, abandoned frame and native D1/D2 new run keep their ordinary exclusions. |
| Mixed modes | LEGACY and NATIVE subjects in one item satisfy the union; omitting either required gate blocks. Prospective cutover retains native run/acceptance requirements and required releases; no meaning-change shortcut. |
| Item gate population | An item whose work also changes the manifest integrates once its other subjects' gates pass; a missing gate on a subject that can be accepted still blocks. Slice 3's four structural unit cells (7b-ii T23, 7b-iii T9/T17/T18, D1 and D2) pass. |
| Safeguards and compatibility | Required judgments/evidence, quarantine, loss, scope/tenure, challenge/revocation and adverse judgments retain their restrictions. Stale/QUALIFIED holders enter the minimum; another pass cannot erase them. Unauthorized holder or stale showing fails. Replay frozen `/1`–`/3` unchanged; old cores/receipts acquire no new meaning. |
