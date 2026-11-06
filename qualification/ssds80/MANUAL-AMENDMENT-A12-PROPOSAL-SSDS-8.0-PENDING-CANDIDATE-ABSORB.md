---
kind: architecture-manual-amendment-proposal
amendment: A12
amends: orchestrator/docs/ssds-8.0-architecture.md (SSDS-ARCHITECTURE-MANUAL 1.0.0, accepted-current, A1-A11), blob 38f75696a94a3eb8565fccb3f09f2eba6bbc09c9 at eb24780f; the catalogue text it carries, orchestrator/docs/ssds-8.0-mechanism-catalogue.md, blob 90bf3eae031966bc7f2324082428ef33c381fd46
status: proposed, revision 0, drafted under SD-161; not checked, not Reviewed, not accepted
protocol_version: 7.2.1
target_system_version: 8.0.0
decision: SD-161 (stakeholder decision record item 107, C13 (a))
design_input: qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md (batch 6, S-14; batch 1, S-1, S-2, S-2b; batch 4, S-8); workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md (§4.3's R32, §4.4's C13, R37, R38 and L4d)
model: qualification/ssds80/models/a12_model.py, qualification/ssds80/models/cases_a12_model.py (revision 0: 34 cases, settled misses 0, 12 refutations of 10 readings, all reproduced; one compared reading)
review: a fresh-context same-family check of revision 0 (§9); then a different-family Review, as A11 had, and the stakeholder's acceptance, as SD-161 says
d4: not authorized; L4d keeps every adopting integration SCHEMA_UNSUPPORTED until A12 is accepted, and building it is not part of A12
active_serious_challenge: S-14 (gate-lift Stage S round, batch 6), which SD-161 routes to this amendment; open until A12 is accepted and applied
---

# SSDS 8 Manual amendment A12 (proposed): the adoption a pending candidate proposes

```text
STATUS:      PROPOSED, revision 0. Not checked, not Reviewed, not accepted. Nothing here is applied to the
             Manual or the catalogue, and no production code changes.
DECISION:    SD-161 (item 107, C13 (a)): the A11 offer pattern for a pending candidate's A. An independent
             human's ABSORB of a delta that a pending candidate's A names enacts nothing at its own admission,
             stands while the candidate is pending, and enacts at that candidate's integration, where the
             authored and adopted changes are validated together. Until A12 is accepted, an adopting
             integration stays refused, and L3's R32 admission of a result's A stays as built.
GOVERNING:   SSDP 7.2.1 (identities owned by PROTOCOL-RELEASE-STATE.yaml).
LEVEL:       architecture (D3). The catalogue text of §4.8 is carried as proposed material settled at G2.
EFFECT:      edits to Manual §7.1, §7.5, §7.6, §8.1, §11.5, §18.4, §30, §31.2, §32.2, §32.3, and catalogue
             §7.1, §7.5, §7.6, §8.1, §8.3 step 4 (a), §11.5 (2)-(3), §18.4. No new record kind, primitive,
             component, store, tier or obligation kind. One reason code (catalogue §8.4).
SERIOUS CHALLENGE: S-14, open until acceptance. A12 answers it; it raises none of its own.
```

## 1. Why A12 exists

Gate-lift step L4's Stage S batch found S-14, a SERIOUS CHALLENGE: an **adopting integration** cannot be realized under the accepted texts. That is a candidate whose `X` has `A ≠ ∅` adopting a governance-affecting quarantined delta. Every place its `ABSORB` could be recorded fails one text:

| Where the `ABSORB` is | Why it fails |
|---|---|
| a human's records-only `ABSORB`, admitted first | it enacts at its admission (catalogue §18.4), so at the integration the delta is no longer its key's current delta, and S-8 refuses `A` (`REF_TRANSFORMATION`) |
| an agent's `ABSORB` in the result's request | only a human's disposition stands (F-b, SD-117); no implementer template holds one (§12.3) |
| in the integrating request | that request carries no new judgment (catalogue §11.5 (3)) |
| nowhere, as L3's R32 admits a result's `A` | authority by presence (Manual §18.5) |

`intake.neutral_auto`'s R0 disposition could carry a governance-neutral delta, but SD-106 keeps it off and unbuilt. Meanwhile four texts name an adoption with a candidate and stay unrealized:
- catalogue §7.1 (`A` in a candidate's identity);
- catalogue §8.3 step 4 (a) (authored and adopted changes "validated together");
- Manual and catalogue §11.5 (2) (a candidate that "adopts a subject also gets a prospective acceptance in the frame");
- Manual §18.4's enactment condition.

The stakeholder chose C13 (a), SD-161: A11's offer pattern. In A11 an independent human `ABSORB` of an offer "enacts nothing" and lets a carrier integrate while it stands, and no adverse disposition stands (Manual §18.3, §8.3 step 7). A12 writes the same shape for a delta that a pending candidate's `A` names. That needs Manual §18.4 text, which is D3, so it is a Manual amendment.

## 2. Governing parents

**Manual.** S5 (absence proves nothing); C5 (closed schema); §1.6 (effective structure changes only by authored or adopted changes); §5.2 (acting records, enactments); §5.10 (a), (d)-(h) (adverse dispositions object by existence; independence; adjudication; invariants 1, 4, 5); §7.1-§7.6 (transformations, frames, prospective acceptance, rebase); §8.1, §8.3 steps 2-4 and 7; §10.4 (a refused integration of a pending candidate is a new iteration); §11.5; §18.3-§18.5; the A11 offer text in §18.1, §18.3 and §8.3 step 7, the pattern copied.

**Catalogue.** §7.1, §7.5, §7.6, §8.1, §8.3 steps 2, 4 (a) and 6, §10.4, §11.5, §18.4.

**Stakeholder decisions.** SD-69 (the delta target, the record `frame` field with `base`, `candidate`, `adopts`, `rebases`); SD-106 (`neutral_auto` off); SD-113 (realignment restores the value before the adoption); SD-115 to SD-117 (dispositions of foreign content, the human step, owners, F-b); SD-136 (the Stage S register rows, S-1, S-2b, S-8 among them); SD-159 (C11, R9 on every ledger); SD-161 (this amendment).

**Stage S settlements and gate-lift readings.** S-1 (realignment after an upheld objection to an enacted `ABSORB`); S-2 (standing: only an attested human's `ABSORB` stands); S-2b (the echo rule); S-8 (the element form `{absorption, key, value}` and the rebase rule `A' = A` while each delta is current); S-11 and S-13 (a rebase is a distinct `X'`; a head change to an own unit is a new iteration); S-14; R32 (a result's `A` admitted with no `ABSORB`); R37 and R38 (a reachable rebase keeps `Δ(X)` and `Δ_Σ(X)`; no materialized `C'`); L4d.

## 3. Decisions in brief

### 3.1 What A12 decides

| Point | Decision | Text |
|---|---|---|
| 1. The record | The `ABSORB` that a candidate's adoption needs **declares the candidate's frame `id(X)`** (§7.5's list gains it), as a cutover `MODE_TRANSITION` a human records does. So by §5.2 it acts only in the frames of `X`'s enactment, and in the admitted state only once that enactment integrates. It enacts nothing at its own admission. Admission refuses one whose delta `X`'s `A` does not name. An `ABSORB` declaring the admitted frame keeps its records-only meaning and enacts at its admission. | Manual §7.5, §18.4; catalogue §7.5, §18.4 |
| 2. Enactment | The integration of `X` adopts each delta of `A` only while three things hold: the delta is still its key's current delta (S-8, read at the integration); an independent `ABSORB` of it stands in `X`'s enactment's frame; and no adverse disposition of it stands, by anyone, in any frame. Only an attested human is independent of a delta (F-b). This joins the **enactment condition** (§7.6), so the frame exists without it (§7.4): reviewers can review before the human disposes. A promotion the adoption makes still needs its prospective acceptance. The adopted and authored changes are validated together at that integration, under the ruleset then in force. | Manual §7.6, §11.5, §18.4; catalogue §7.6, §8.3 step 4 (a), §11.5 |
| 3. Pending and lapse | "Pending" is §5.2's: `X` is fixed and its enactment has not integrated. The `ABSORB` stands as §5.10 says (until its author's reassessment, the owner's adjudication or an upheld challenge). It enacts only if and when its enactment integrates. A clean rebase is the same enactment, and S-8 keeps `A` while each delta is current. A conflict, a head change to an own unit (S-13), a refused integration, a later iteration, a re-dispatch or a partition part is a new enactment, which needs its own `ABSORB`. | Manual §18.4 with §5.2, §7.6, §10.4 |
| 4. Contrary dispositions | Before the integration, a standing adverse disposition of the delta vetoes the pending `ABSORB` (§5.10 (d)), so the integration is refused, and nothing has enacted. Its disagreement takes §5.10 (g)'s route where the `ABSORB` acts, in `X`'s frame: the owner's adjudication, or human attention for a delta with no owner (SD-117). An upholding owes no realignment (S-1 needs an adopting admission). After the integration, the accepted rule for an enacted `ABSORB` applies unchanged. | Manual §18.4; catalogue §18.4 |
| 5. S-2b | For a key that `A` names, a merged value equal to the delta's value is the adoption, and the echo rule does not apply. For every other key S-2b is unchanged. | catalogue §8.3 step 4 (a) |
| 6. R32 | It stays as built. A result's `A` is the proposal: it enacts and adopts nothing (F42), and the authority it lacked comes from point 2's condition at the integration. | catalogue §7.1, §8.1 |
| 7. The admitted state while pending | The frame `ABSORB` does not act there, so it discharges no `INTAKE` in the admitted state (SD-116 reads acting records). The human step shows the pending `ABSORB` with its candidate. | Manual §18.4 |
| 8. The Dispatcher | It submits the integration only once the adoption condition would hold, as it waits for review and gates. A refusal at the integration, say after an adverse disposition admitted in between, is a new iteration (§10.4). | catalogue §11.5 (3) |

### 3.2 The S-14 findings and how A12 answers them

| Finding | Answer |
|---|---|
| A records-only `ABSORB` admitted first enacts at once, and S-8 then refuses `A` | Unchanged for that placement. The candidate's adoption is recorded in its frame instead and enacts at its integration (`frame_absorb_enacts_nothing_at_its_admission`, `standing_human_absorb_enacts_at_the_integration`, refuting `enact_at_admission`) |
| An agent's `ABSORB` does not stand | Unchanged. It is admitted and counts for nothing (`agents_frame_absorb_admitted_and_counts_for_nothing`, refuting `any_actor`) |
| The integrating request carries no judgment | Unchanged. The `ABSORB` is admitted in its own request, before the integration, and the integration refers to it, as it refers to reviews |
| R32's `A` with no `ABSORB` is authority by presence | No longer: `A` alone adopts nothing (`a_alone_adopts_nothing`, refuting `no_absorb`; `result_with_a_and_no_absorb_admitted_and_adopts_nothing`) |
| A frame-`X` `ABSORB` is outside §7.5's closed list | §7.5's list gains it (§4.2) |
| The enumeration shows no placement adopts | `s14_one_placement_now_adopts`: under A12 exactly the attested human's frame `ABSORB` adopts; the others still do not (reading `accepted` refuted against SD-161) |

C13's re-check (B2) also required that the option keep §8.3 step 4 (a)'s "validated together": a delta well formed only together with an authored change (scope conservation, SDG members) is adoptable. Under A12 the adopted change is validated at the integration on the merged tree, with the authored change, and a promoting delta's prospective acceptance covers the merged content (`a_promoting_adoption_also_needs_its_prospective_acceptance`).

## 4. Proposed text

On acceptance each Manual edit is applied verbatim, each changed place marked *[Amendment A12, SD-161.]*, with an `amendment_a12` header line and an `AMENDMENT A12` status block as for A11. Catalogue text (§4.8) enters the catalogue as proposed material with a G2 register entry.

### 4.1 Manual §7.1: what `A` is

Accepted: "and `A` the exact set of quarantined structural deltas its request adopts (§18); `id(X)` hashes the three." Proposed:

> and `A` the exact set of quarantined structural deltas it adopts: for a records-only transformation, those its request's `ABSORB` dispositions adopt; for a candidate, those its task result proposes to adopt, which its integration adopts only under §18.4's condition; `id(X)` hashes the three.

### 4.2 Manual §7.5: the frame list

Accepted: "a co-submitted product-scope acceptance, a cutover `MODE_TRANSITION` the transformation carries, and a unit's `MODE_TRANSITION` for a move its structure change makes (§19.1) declare frame `id(X)` *[Amendment A11, SD-134.]*". Proposed:

> a co-submitted product-scope acceptance, a cutover `MODE_TRANSITION` the transformation carries, a unit's `MODE_TRANSITION` for a move its structure change makes (§19.1) *[Amendment A11, SD-134.]*, and an `ABSORB` of a quarantined delta its `A` names (§18.4) declare frame `id(X)` *[Amendment A12, SD-161.]*

### 4.3 Manual §7.6: the enactment condition

Accepted: "after full structural validation including the **enactment condition**: every promotion, restoration or cutover carries a prospective acceptance that counts for the tenure it starts, and a cutover meets its conditions (§19.5)." Proposed:

> after full structural validation including the **enactment condition**: every promotion, restoration or cutover carries a prospective acceptance that counts for the tenure it starts, a cutover meets its conditions (§19.5), and every delta its `A` names meets §18.4's adoption condition. *[Amendment A12, SD-161.]*

### 4.4 Manual §18.4: adoption with a candidate

Replace the paragraph's first sentence ("A quarantined delta becomes effective in exactly one way: an admission request carries an `ABSORB` disposition adopting it, which makes it part of its transformation's identity, and Admission validates it exactly as if the requester authored it now (challenge freezes, enactment condition, mode consistency, SDG integrity).") with:

> A quarantined delta becomes effective in exactly one way: an admission adopts it under an `ABSORB` disposition, which makes it part of its transformation's identity, and Admission validates the adopted change exactly as if the requester authored it now (challenge freezes, enactment condition, mode consistency, SDG integrity). *[Amendment A12, SD-161.]*

After the paragraph's "**Realignment** is an ordinary change that makes the declaration equal admitted structure.", break the paragraph and insert the two paragraphs below; the paragraph's remaining sentences, from "**Contrary dispositions.**" on, follow them as a paragraph of their own:

> **Adoption with a candidate [D3 decision; amendment A12].** An `ABSORB` declaring the admitted frame adopts its delta at its own admission, in a records-only request. A candidate adopts differently. Its task result's `A` names the deltas it proposes to adopt, and that proposal enacts and adopts nothing (§7.1). The disposition that adopts a delta for it is an `ABSORB` declaring the candidate's frame `id(X)` (§7.5), recorded in a request of its own. That `ABSORB` enacts nothing at its own admission: it acts in the frames of `X`'s enactment and, only once that enactment integrates, in the admitted state (§5.2). One whose delta `X`'s `A` does not name is refused. The delta is adopted at that integration, validated together with the candidate's authored changes under the ruleset then in force (§8.3 step 4). It is adopted only where, at the integration, the **adoption condition** holds: the delta is still its key's current delta; an independent `ABSORB` of it stands in `X`'s enactment's frame; and no adverse disposition of it stands. A delta's authors are unknown, so only an authenticated human is independent of it (§5.10 (b), (f)). Otherwise the integration is refused (§7.6), and that refusal, like every refused integration of a pending candidate, is a new iteration (§10.4). A promotion the adoption makes still needs its prospective acceptance in the frame (§7.6, §11.5).
>
> The `ABSORB` stands as §5.10 says. It enacts if and when its enactment integrates, and for no other enactment. A clean rebase of `X` is the same enactment (§7.6), and keeps `A` while each delta is current. A later iteration, a re-dispatch or a partition part is a new enactment, which needs its own `ABSORB`. While `X` is pending, the `ABSORB` does not act in the admitted state, so it discharges no intake obligation there; the obligation's human step shows it, with its candidate. An `ABSORB` declaring the admitted frame still adopts at its own admission while a pending candidate names the delta; that candidate's adoption is then refused at its integration, since the delta is no longer current. *[Amendment A12, SD-161.]*

In the "**Contrary dispositions.**" sentence, after "so neither order lets enactment outrun a standing objection.", add:

> An `ABSORB` in a pending candidate's frame has enacted nothing. A standing adverse disposition of its delta, admitted before or after it and by anyone (§5.10 (d)), refuses that candidate's integration while it stands. Its disagreement takes the route of §5.10 (g) in the states where the `ABSORB` acts: the owner's adjudication, or, where the delta has no owner, human attention (§5.10 (h) 4). An upholding then supersedes the `ABSORB`, with nothing to undo and no realignment owed. Once the integration has adopted the delta, the rule for an enacted `ABSORB` above applies. *[Amendment A12, SD-161.]*

### 4.5 Manual §8.1 and §11.5

1. **§8.1.** Accepted: "its candidate commits or none, the quarantined deltas it adopts and the records it submits." Proposed: "its candidate commits or none, the quarantined deltas it adopts or, in a task result, proposes to adopt at its candidate's integration (§18.4), and the records it submits."
2. **§11.5**, the review clause. Accepted: "a candidate that promotes, restores or adopts a subject also gets a prospective acceptance in the frame." Proposed: "a candidate that promotes, restores or adopts a subject also gets a prospective acceptance in the frame, and a candidate whose `A` names a delta gets an `ABSORB` of it in the frame from an authenticated human (§18.4)."
3. **§11.5**, the integration clause. Accepted: "once the claimed obligation's discharge would hold on the candidate, the Dispatcher submits an integration request carrying no new judgment". Proposed: "once the claimed obligation's discharge would hold on the candidate and its adoption condition holds (§18.4), the Dispatcher submits an integration request carrying no new judgment".

### 4.6 What A12 leaves unchanged

Stated so that no reader infers more:
- **Records-only adoption** (`X = (B, B, A)`, SD-69, Phase F 4c-iv): unchanged; it still enacts at its admission.
- **`intake.neutral_auto`** stays off and unbuilt (SD-106). Whether its R0 disposition could declare a candidate's frame is for the decision that enables it.
- **S-1** after an enacted `ABSORB`: unchanged, an adopting integration included.
- **S-8's element form** `{absorption, key, value}` and its rebase rule (`A' = A` only while each delta is current, else `REF_TRANSFORMATION`): unchanged. A12 reads the rule again at the integration, where R38 integrates `X` itself at the moved head.
- **The integrating request** (§11.5 (3)) still carries no judgment.
- **R32**: as built. It now reads as A12 states: a result's `A` is a proposal. Its admission-time checks (S-8's form, a current delta, no adverse disposition standing) stay as an early refusal; the integration reads them again.

### 4.7 Consequence edits

1. **§30**, "What the refinements changed", append: "Amendment A12 lets an `ABSORB` declare a candidate's frame, so that it adopts the delta at that candidate's integration; no kind, primitive, component, store or tier."
2. **§31.2**, append: "Amendment A12 adds the cases of §8 of its proposal (the adoption a pending candidate proposes)."
3. **§32.2 Residual risks**, new bullet:

   > - **Adoption with a candidate.** *[Amendment A12, SD-161.]*
   >   - Each new enactment needs its own human `ABSORB`, as it needs its own prospective acceptance: a conflict, an own-unit change at the head, a refused integration or a later iteration loses the earlier one.
   >   - A new run of the key, a realignment or a human's records-only `ABSORB` while the candidate is pending refuses its adoption at the integration, a new iteration.
   >   - Any actor's adverse disposition of the delta vetoes the pending `ABSORB` by existence, and a delta with no owner then waits with human attention.
   >   - While the candidate is pending, the delta's intake obligation stays open in the admitted state, its human step showing the pending `ABSORB`.
   >   - The human's `ABSORB` judges the delta, not the candidate's authored change; their joint structure is checked mechanically at the integration, and their joint meaning is the review's (§9.4).
4. **§32.3 Reopen triggers**, new bullet: "*amendment A12:* adopting candidates are found routinely refused at integration because the delta stopped being current or a records-only `ABSORB` enacted first, or `ABSORB`s of abandoned enactments become noise in intake briefs."

### 4.8 Catalogue text (not Manual text)

1. **§7.1.** Accepted: "`A` the exact set of quarantined structural deltas its producing request adopts by `ABSORB` dispositions (§18), possibly empty." Proposed: "`A` the exact set of quarantined structural deltas it adopts (§18.4), possibly empty, each element `{absorption, key, value}` (S-8): for a records-only transformation `(B, B, A)`, those its request's `ABSORB` dispositions adopt; for a candidate, those its task result proposes to adopt, which its integration adopts only under §18.4's adoption condition."
2. **§7.5**, the frame list. After "and a cutover `MODE_TRANSITION` that `X` carries (recorded by a human, §19.5)", insert ", and an `ABSORB` of a delta that `X`'s `A` names (recorded by a human, §18.4)".
3. **§7.6.**
   - The enactment condition. Accepted: "every promotion, restoration or cutover carries a prospective acceptance that counts for the tenure it starts, and a cutover also meets its conditions 1-6 (§19.5)." Proposed: "every promotion, restoration or cutover carries a prospective acceptance that counts for the tenure it starts, a cutover also meets its conditions 1-6 (§19.5), and every delta of `A` meets §18.4's adoption condition."
   - The rebase paragraph. Accepted: "a record about structure (a prospective acceptance, a structural review)". Proposed: "a record about structure (a prospective acceptance, a structural review, an `ABSORB` of a delta of `A`)".
4. **§8.1.** Accepted: "any quarantined structural deltas it adopts;". Proposed: "any quarantined structural deltas it adopts, or, in a `TASK_RESULT`, proposes to adopt at its candidate's integration (§18.4);".
5. **§8.3 step 4 (a).** Accepted: "if `k ∈ Q_n` and the request carries an `ABSORB` disposition adopting `k`, `Σ_{n+1}[k] := decl(M)[k]`, validated exactly as if authored;". Proposed:

   > if `k ∈ Q_n` and the request adopts `k`'s current delta — a records-only request carrying an admitted-frame `ABSORB` of it, or an integration of `X` whose `A` names it while §18.4's adoption condition holds — `Σ_{n+1}[k] := decl(M)[k]`, validated exactly as if authored, with `decl(M)[k]` equal to the element's `value` (else `STRUCT_REVALIDATE`, R32); for a key `A` names this branch decides, and S-2b's echo rule does not apply; an integration whose `A` names a delta for which the adoption condition fails is refused (the enactment condition, §7.6);

6. **§11.5 (2).** After "a qualified reviewer also records the prospective acceptance in the frame (§7.6).", add: "When `A` is non-empty, each delta needs an independent `ABSORB` declaring the frame, recorded by an authenticated human in a request of its own (§18.4)."
7. **§11.5 (3).** Accepted: "clean conformance, current review judgments, required gates —". Proposed: "clean conformance, current review judgments, required gates, and §18.4's adoption condition for each delta of `A` —".
8. **§18.4.**
   - First sentence. Accepted: "an admission request carries an `ABSORB` `INTAKE_DISPOSITION` adopting it, which makes the delta part of its transformation's identity `A` (§7.1), and Admission validates the adopted change exactly as if the requester authored it now (§8.3 step 4): challenge freezes at source and destination, a prospective acceptance bound to the same admission for any promotion, mode consistency, SDG integrity." Proposed: "an admission adopts it under an `ABSORB` `INTAKE_DISPOSITION`, which makes the delta part of its transformation's identity `A` (§7.1), and Admission validates the adopted change exactly as if the requester authored it now (§8.3 step 4): challenge freezes at source and destination, a prospective acceptance that counts for that admission for any promotion, mode consistency, SDG integrity. A records-only request adopts at its admission through an admitted-frame `ABSORB`. A candidate adopts at its integration, through an `ABSORB` declaring its frame, under the adoption condition below."
   - New paragraph after the realignment sentence: "**Adoption with a candidate [D3 decision; amendment A12].**" with the Manual's two paragraphs of §4.4, and: "Admission refuses an `ABSORB` declaring frame `id(X)` whose `{absorption, key}` is not an element of `X`'s `A` (`REF_TARGET`), or that names no fixed transformation (`REF_TRANSFORMATION`, step 2). The adoption condition is checked at the integration, in `D_n[X]`. A refusal for it carries the enactment code of §8.4 (the model's `ENACTMENT_ADOPTION`)."
   - "**Contrary dispositions.**" Accepted: "An `ABSORB` enacts at its admission (S0), so a later standing adverse disposition of the same delta (§5.10) vetoes the `ABSORB` record's support but does not undo the enactment". Proposed: "An admitted-frame `ABSORB` enacts at its admission (S0), and a frame `ABSORB` at its candidate's integration. After the enactment, a later standing adverse disposition of the same delta (§5.10) vetoes the `ABSORB` record's support but does not undo it". Then add the Manual's pending sentences (§4.4), with "the owner's adjudication obligation is derived in `D_n[X]`, as `REVIEW(X)` is, and shown on the pending candidate".
9. **§8.4.** One code for the adoption condition's failure, or `ENACTMENT_MISSING` reused: the catalogue's choice (§10, decision 7).

### 4.9 Schema

No kind or member is added. An `ABSORB` declaring a transformation frame uses the record `frame` field SD-69 added (`base`, `candidate`, `adopts`, `rebases`) and the `delta` target. L1 confirms that schema 1 lets an `INTAKE_DISPOSITION` declare a transformation frame, or corrects that in place as SD-69 did: no real ledger holds an `INTAKE_DISPOSITION` in a transformation frame, and F1 refuses every candidate there.

## 5. What acceptance further requires

- **Review and acceptance.** A different-family Review, as A11 had, then the stakeholder's acceptance (SD-161). The model cases are design evidence only.
- **The catalogue and the register.** §4.8 enters the catalogue as proposed material. Its register entry is drafted from A12's accepted text. S-14's row is then proposed: S-14 has none yet (round record batch 6).
- **The build.** Not authorized by A12. L4d keeps every adopting integration `SCHEMA_UNSUPPORTED` until A12 is accepted. After that, the adopting integration is built where integrations open (L7), with §8's discriminators, at the real Admission, derivation and Dispatcher owners.
- **Real ledgers.** None is reached. F1 refuses every candidate and every `TASK_RESULT` there, so no frame `ABSORB` or adopting integration can arise on one.
- **Lifecycle lines.** An `amendment_a12` header line and an `AMENDMENT A12` status block.

## 6. What is not carried, and why

- **An `ABSORB` in the admitted frame with a member naming the candidate.** It would need its own lapse and rebase rules where §5.2 already gives them. It would also make a pending enactment's record discharge an intake obligation in the admitted state, against §5.10 (h) 5 (decision 1).
- **Every `ABSORB` of a delta a pending `A` names enacting nothing**, the admitted-frame one included. That is SD-161 read literally. It is ambiguous when two candidates name one delta, and it lets an agent's result block a human's records-only adoption for as long as the candidate is pending, which may be forever (RR-7) (decision 2; `records_only_absorb_while_pending_ends_the_candidates_adoption`, reading `literal_pending`, compared).
- **The A11 offer's untied `ABSORB`.** An offer's `ABSORB` names no carrier because an offer's content is nowhere in the tree, so naming it enacts nothing. A delta's `ABSORB` in the admitted frame already means a records-only adoption, so the candidate's must be told apart: by its frame.
- **A result's `A` adopting at integration with no disposition** (R32 read as authority): presence (§18.5; `a_alone_adopts_nothing`).
- **Carrying an `ABSORB` to a later iteration**: §5.2 and R12 make it a new enactment (`absorb_of_an_earlier_iteration_does_not_carry`).
- **Realignment after an upholding before the integration**: nothing was adopted (S-1; `upheld_before_the_integration_owes_no_realignment`).
- **Vetoing only an enacted `ABSORB`**: an adverse disposition objects in every state (§5.10 (d); `an_agents_reject_vetoes_a_pending_absorb`).
- **Submitting the integration before the `ABSORB` stands**: its refusal would cost a new iteration (`dispatcher_waits_for_the_absorb`).
- **C13 (b), (c), (d)**: not chosen (SD-161). (b) would lose "validated together", (c) would change `Σ` before review, and (d) would leave S-14 open.

## 7. Weighed against

- **Where the condition sits.** In step 7 (legality), as A11's offer condition does, or in the enactment condition (§7.6). The enactment condition is chosen: the adoption is structural, step 4 already checks the enactment condition for an integration, and the frame then exists without the `ABSORB`, so review is not held up.
- **Whose independence.** Any R2 disposition, as §18.4's last sentence words it, or a human's. F-b and SD-117 make only a human's stand for content of unknown authors; A12 states it.

## 8. Qualification discriminators to carry to G2

Each is a case that a shallow realization passes and a correct one fails, exercised at the real Admission, derivation and Dispatcher, with the derived index discarded and replay identical.

1. A human's frame-`X` `ABSORB` changes no `Σ` at its admission; the integration then adopts, and `Σ` changes in that entry only. A records-only `ABSORB` still adopts at its admission.
2. Refused at admission: a frame `ABSORB` whose delta `X`'s `A` does not name; one naming no fixed transformation; one under a standing adverse disposition, in either frame.
3. The integration is refused, and the route is a new iteration:
   - with no `ABSORB`;
   - with only an agent's or an unattested human's `ABSORB`;
   - with only an `ABSORB` of an earlier iteration's frame;
   - after a new run of the key, a realignment or a records-only adoption while pending;
   - with an agent's standing `REJECT` of the delta, admitted before or after the `ABSORB`;
   - for a promoting delta, without its prospective acceptance, and with the acceptance but no `ABSORB`.
4. The integration adopts at a moved head while the delta is current, and after the `REJECT` is relieved.
5. Two candidates name one delta: the first to integrate adopts it, and the second is refused.
6. The Dispatcher does not submit before the `ABSORB` stands.
7. While pending, the delta's `INTAKE` stays open in the admitted state and shows the pending `ABSORB`; after the integration it is discharged.
8. Upheld before the integration: no realignment decision is derived. Upheld after: S-1's decision is derived.
9. A disagreement before the integration derives the owner's adjudication in `D_n[X]`, or human attention for a delta with no owner. After the integration it is derived in the admitted state.
10. S-2b: an echo of a key `A` names is adopted, and an echo of any other key is still refused `STRUCT_REVALIDATE`. Another value over a named key is refused `STRUCT_REVALIDATE`.
11. R32: a result with `A` and no `ABSORB` is admitted and changes no `Σ`; one naming a vetoed or stale delta is refused `REF_ADOPTION`.

## 9. Review record

**Revision 0**, drafted under SD-161. Model: `models/a12_model.py`, `models/cases_a12_model.py`, registered in `run_models.py`; `python3 -B -I run_models.py --seeds` (SSDS runtime interpreter, from `qualification/ssds80/models/`): A12 34 cases, settled misses 0, 12 refutations of 10 readings, all reproduced; every other module unchanged; seeds OK.

The expectations come from this proposal's text and the texts it cites, so a misreading shared by both sides would agree on both; Review checks that. The model reduces each rule to the facts its cases vary. It does not model frames' derivation, supersession chains, loss boundaries, basis currency, the merge, or any production owner.

## 10. Open decisions for the stakeholder

1. **Where the candidate's `ABSORB` is recorded.**
   - (a) It declares the candidate's frame `id(X)`, a new entry in §7.5's list (this proposal).
   - (b) It declares the admitted frame with a new member naming `X`.
   - (c) It declares the admitted frame, unmarked, and counts for every pending candidate naming the delta.

   Recommended: (a). It reuses §5.2's acting rule, §7.6's rebase counting and a human cutover record's precedent, and needs no schema member. (b) needs its own lapse and rebase rules and breaks §5.10 (h) 5 in the admitted state. (c) cannot tell a candidate's adoption from a records-only one.
2. **An admitted-frame `ABSORB` of a delta that a pending candidate's `A` names.**
   - (a) It adopts at once, as today, and that candidate's adoption is refused at its integration (this proposal).
   - (b) It is refused while any pending candidate names the delta: SD-161 read literally.

   Recommended: (a). (b) lets an agent's result block a human's records-only adoption, possibly forever (RR-7). The stakeholder confirms that (a) is what SD-161 means.
3. **S-2b's echo for a key `A` names.** (a) The adoption decides, and the echo rule does not apply (this proposal); (b) the echo is refused regardless, so an older-base candidate takes a new iteration. Recommended: (a). S-2b refuses an echo because no disposition adopts it, and here one does.
4. **The `INTAKE` while pending.** (a) Open in the admitted state, its human step showing the pending `ABSORB` (this proposal, following §5.2); (b) its human step shown waiting on the candidate, a readiness change in catalogue §10.3. Recommended: (a). (b) could hold the step for as long as a candidate is pending (RR-7). The cost of (a): a human may record a records-only `ABSORB` meanwhile, ending the candidate's adoption (§32.2).
5. **Where the disagreement's adjudication is derived before the integration.** (a) In `D_n[X]`, where the vetoed `ABSORB` acts, shown on the pending candidate (this proposal, following §5.2 and §5.10 (g)); (b) also in the admitted state. Recommended: (a). In the admitted state the standing adverse disposition already discharges the `INTAKE`.
6. **Where the condition sits.** (a) The enactment condition (§7.6; this proposal); (b) step 7's legality, as A11's offer condition. Recommended: (a) (§7).
7. **The reason code.** A new enactment code (the model's `ENACTMENT_ADOPTION`) or `ENACTMENT_MISSING` reused: for the catalogue's §8.4, confirmed at L1 with §4.9.
8. **Review.** A different-family Review of A12 alone, as A11 had, before acceptance (SD-161). Recommended: yes, bounded to A12 and its cases.
