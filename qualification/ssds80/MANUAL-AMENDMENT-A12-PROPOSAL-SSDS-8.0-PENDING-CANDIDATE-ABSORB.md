---
kind: architecture-manual-amendment-proposal
amendment: A12
amends: orchestrator/docs/ssds-8.0-architecture.md (SSDS-ARCHITECTURE-MANUAL 1.0.0, accepted-current, A1-A11), blob 38f75696a94a3eb8565fccb3f09f2eba6bbc09c9 at eb24780f; the catalogue text it carries, orchestrator/docs/ssds-8.0-mechanism-catalogue.md, blob 90bf3eae031966bc7f2324082428ef33c381fd46
status: proposed, revision 2: revision 0 (597d9d1b) checked same-family, fresh context, NO-PASS (B1-B4, notes 1-8), repaired in revision 1 (4e08aa7e); revision 2 (e213821a) takes the integration design's two alignments (I11), checked same-family NO-PASS (B1, notes 1-8), repaired here (§9); not re-checked, not Reviewed, not accepted
protocol_version: 7.2.1
target_system_version: 8.0.0
decision: SD-161 (stakeholder decision record item 107, C13 (a))
design_input: qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md (batch 6, S-14; batch 1, S-1, S-2, S-2b; batch 4, S-8); workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md (§4.3's R32, §4.4's C13 and L4d; §4.4's R37 and R38, withdrawn at revision 31 or later, as at d1b29a57 on branch ssds-8.0-graph-native-architecture); workplans/active/SSDS-8.0-G2-INTEGRATION-DESIGN.md revision 7 (5efbdfc7, branch ssds-8.0-graph-native-architecture; accepted for detailing, C18-C24 as SD-164 to SD-170, record item 109): I1 end 7, I5, I6, I11; workplans/active/SSDS-8.0-G2-PHASE-F-PLAN.md's F35
model: qualification/ssds80/models/a12_model.py, qualification/ssds80/models/cases_a12_model.py (revision 2: 50 cases, settled misses 0, 16 refutations of 12 readings, all reproduced; 4 compared readings; revision 1's 15 mutants and revision 2's 8 killed or equivalent)
review: revision 0 same-family check NO-PASS (B1-B4), repaired in revision 1; revision 2 same-family check NO-PASS (B1), repaired (§9); then a different-family Review, as A11 had, and the stakeholder's acceptance, as SD-161 says
d4: not authorized; L4d keeps every adopting integration SCHEMA_UNSUPPORTED until A12 is accepted, and building it is not part of A12
active_serious_challenge: S-14 (gate-lift Stage S round, batch 6), which SD-161 routes to this amendment; open until A12 is accepted and applied
---

# SSDS 8 Manual amendment A12 (proposed): the adoption a pending candidate proposes

```text
STATUS:      PROPOSED, revision 2. Revision 0 was checked same-family NO-PASS (B1-B4); revision 1 repaired
             each. Revision 2 takes the integration design's two alignments (I11: the rebase under C18; a
             candidate whose adoption can no longer hold ends in derivation, F35 kept). Its same-family check
             was NO-PASS on one blocker (B1), repaired (§9), not re-checked. Not Reviewed, not accepted. Nothing here is applied to the Manual or the
             catalogue, and no production code changes.
DECISION:    SD-161 (item 107, C13 (a)): the A11 offer pattern for a pending candidate's A. An independent
             human's ABSORB of a delta that a pending candidate's A names enacts nothing at its own admission,
             stands while the candidate is pending, and enacts at that candidate's integration, where the
             authored and adopted changes are validated together. Until A12 is accepted, an adopting
             integration stays refused, and L3's R32 admission of a result's A stays as built.
             A12 reads "an ABSORB of a delta that a pending candidate's A names" as the ABSORB recorded for
             that candidate. An admitted-frame ABSORB of such a delta keeps its records-only meaning. That
             departs from SD-161 read literally; the stakeholder confirms it (§10, decision 2).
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

**Manual.** S5 (absence proves nothing); C5 (closed schema); §1.6 (effective structure changes only by authored or adopted changes); §5.2 (acting records, enactments); §5.10 (a), (d)-(h) (adverse dispositions object by existence; independence; adjudication; invariants 1, 4, 5); §7.1-§7.6 (transformations, frames, prospective acceptance, rebase); §8.1, §8.3 steps 2-4 and 7; §10.4 (a pending candidate's routes); §11.5; §18.3-§18.5; the A11 offer text in §18.1, §18.3 and §8.3 step 7, the pattern copied.

**Catalogue.** §7.1, §7.5, §7.6, §8.1, §8.3 steps 2, 4 (a) and 6, §10.4, §11.5, §18.4.

**Stakeholder decisions.** SD-69 (the delta target, the record `frame` field with `base`, `candidate`, `adopts`, `rebases`); SD-106 (`neutral_auto` off); SD-113 (realignment restores the value before the adoption); SD-115 to SD-117 (dispositions of foreign content, the human step, owners, F-b); SD-136 (the Stage S register rows, S-1, S-2b, S-8 among them); SD-159 (C11, R9 on every ledger); SD-161 (this amendment).

**Stage S settlements and gate-lift readings.** S-1 (realignment after an upheld objection to an enacted `ABSORB`); S-2 (standing: only an attested human's `ABSORB` stands); S-2b (the echo rule); S-8 (the element form `{absorption, key, value}` and the rebase rule `A' = A` while each delta is current); S-11 and S-13 (a rebase is a distinct `X'`; a head change to an own unit is a new iteration); S-14; R32 (a result's `A` admitted with no `ABSORB`); R37 and R38, withdrawn after the L4 detailing's check (gate-lift plan §4.4, as at `d1b29a57`; this branch's copy, at `eb24780f`, predates the withdrawal); L4d.

**Phase F and the integration design.** F35 (a REJECT ends a pending candidate only when every reason judges the candidate itself; any other refusal leaves it pending), kept as built. The integration design, accepted for detailing (SD-164 to SD-170): I1 (a pending candidate's ends; end 7, adoption lost, once A12 is accepted), I5 (`icommit`'s three branches: at a moved head the integration is of the rebase `X'_H`, in `X`'s enactment, except for an empty change, which integrates `X` itself; C18, SD-164), I6 (F35's merit codes, and the adoption condition's refusals among the waits), I11 (how A12 composes, and its two alignments, taken in revision 2).

## 3. Decisions in brief

### 3.1 What A12 decides

| Point | Decision | Text |
|---|---|---|
| 1. The record | The `ABSORB` recorded to adopt a delta for a candidate **declares the candidate's frame `id(X)`** (§7.5's list gains it), as a cutover `MODE_TRANSITION` a human records does. So by §5.2 it acts only in the frames of `X`'s enactment, and in the admitted state only once that enactment integrates. It enacts nothing at its own admission. Admission refuses one whose delta is not an element of `X`'s `A` that is still its key's current delta. An agent's or an unattested human's is admitted and stands for nothing, as S-2 says of every `ABSORB`. An `ABSORB` declaring the admitted frame is another record: it keeps its records-only meaning and enacts at its admission. | Manual §7.5, §18.4; catalogue §7.5, §18.4 |
| 2. Enactment | The integration of `X` adopts each delta of `A` only while three things hold: the delta is still its key's current delta (S-8, read at the integration); an independent `ABSORB` of it stands in `X`'s enactment's frame; and no adverse disposition of it stands in that frame, whatever frame the adverse one declares. Only an authenticated human presenting its non-authorship attestation is independent of a delta (§5.10 (f); F-b). A stale delta is refused with S-8's `REF_TRANSFORMATION`, checked at step 4 of the integration; any other failure with the enactment code. Neither judges the candidate itself, so neither is a merit code (F35): a request refused with either leaves `X` pending, and derivation ends `X` once the condition can no longer hold (point 8). This joins the **enactment condition** (§7.6), so the frame exists without it (§7.4): reviewers can review before the human disposes. A promotion the adoption makes still needs its prospective acceptance. The adopted and authored changes are validated together at that integration, under the ruleset then in force. | Manual §7.6, §11.5, §18.4; catalogue §7.6, §8.3 step 4 (a), §11.5 |
| 3. Pending and lapse | "Pending" is §5.2's: `X` is fixed and its enactment has not integrated. The `ABSORB` stands as §5.10 says: while it is independent and no authorized supersession of it (its author's reassessment, or the owner's adjudication upholding an adverse disposition, catalogue §8.3 step 3) and no upheld challenge acts in the state. It enacts only if and when its enactment integrates. A clean rebase is the same enactment (§5.2): at a moved head the integration is of the rebase `X'_H`, except for an empty change, which integrates `X` itself (integration design I5), and S-8 keeps `A' = A` while each delta is current. A conflict, a head change to an own unit (S-13), a merit refusal of its integration (F35), a lost adoption (point 8), a later iteration, a re-dispatch or a partition part is a new enactment, which needs its own `ABSORB`. | Manual §18.4 with §5.2, §7.6, §10.4; integration design I1, I5 |
| 4. Contrary dispositions | Before the integration, a standing adverse disposition of the delta vetoes the pending `ABSORB` (§5.10 (d)), so the integration is refused, and nothing has enacted. Its disagreement takes §5.10 (g)'s route where the `ABSORB` acts, in `X`'s frame: the owner's adjudication, or human attention for a delta with no owner (SD-117). **Relief** is an upheld challenge of the adverse disposition, or an independent superseding `ABSORB` (its author's reassessment, or the owner's adjudication) declaring frame `id(X)`. That superseder ends the adverse disposition only where it acts: in `X`'s frames, and in the admitted state once `X` integrates. A superseder declaring the admitted frame is a records-only adoption, which ends the candidate's adoption. The refusal of an `ABSORB` under a standing adverse disposition does not count the disposition that `ABSORB` supersedes. An agent owner is no eligible judge of a delta, so its disagreement waits with human attention (§5.10 (h) 4). An upholding owes no realignment (S-1 needs an adopting admission). After the integration, the accepted rule for an enacted `ABSORB` applies unchanged. | Manual §18.4; catalogue §18.4 |
| 5. S-2b | For a key that `A` names, step 4 (a)'s adoption branch decides: a merged value equal to the element's value is the adoption, and any other, `Σ`'s included, is `STRUCT_REVALIDATE` (R32). The echo rule does not apply to such a key. For every other key S-2b is unchanged. | catalogue §8.3 step 4 (a) |
| 6. R32 | It stays as built. A result's `A` is the proposal: it enacts and adopts nothing (F42), and the authority it lacked comes from point 2's condition at the integration. | catalogue §7.1, §8.1 |
| 7. The admitted state while pending | The frame `ABSORB` does not act there, so it discharges no `INTAKE` in the admitted state (SD-116 reads acting records). The `INTAKE`'s human step shows each pending candidate whose `A` names the delta, that its adoption needs an `ABSORB` declaring that candidate's frame, and any such `ABSORB` already recorded. | Manual §18.4 |
| 8. The Dispatcher | With review and conformance holding, it submits once the adoption condition holds. It waits while the condition can still come to hold: every delta is current, and either no adverse disposition of it stands in `X`'s frame (an `ABSORB` may still come) or a vetoed independent `ABSORB` stands there, whose adjudication is derived in that frame. Otherwise the candidate is a new iteration once the condition can no longer hold: derivation ends it (integration design I1 end 7, adoption lost), and the Dispatcher submits no integration. So no candidate waits on a condition that cannot hold, and no request is submitted that Admission must refuse (catalogue §10.3). | catalogue §11.5 (3); integration design I1, I6 |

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

> a co-submitted product-scope acceptance, a cutover `MODE_TRANSITION` the transformation carries, a unit's `MODE_TRANSITION` for a move its structure change makes (§19.1) *[Amendment A11, SD-134.]*, and an `ABSORB` recorded to adopt a delta of its `A` at its integration (§18.4) declare frame `id(X)` *[Amendment A12, SD-161.]*

The list's following words, "every other record declares the admitted frame", are unchanged. An `ABSORB` recorded to adopt a delta now, in a records-only request, is such another record, whether or not a pending candidate names the delta.

### 4.3 Manual §7.6: the enactment condition

Accepted: "after full structural validation including the **enactment condition**: every promotion, restoration or cutover carries a prospective acceptance that counts for the tenure it starts, and a cutover meets its conditions (§19.5)." Proposed:

> after full structural validation including the **enactment condition**: every promotion, restoration or cutover carries a prospective acceptance that counts for the tenure it starts, a cutover meets its conditions (§19.5), and every delta its `A` names meets §18.4's adoption condition. *[Amendment A12, SD-161.]*

### 4.4 Manual §18.4: adoption with a candidate

Replace the paragraph's first sentence ("A quarantined delta becomes effective in exactly one way: an admission request carries an `ABSORB` disposition adopting it, which makes it part of its transformation's identity, and Admission validates it exactly as if the requester authored it now (challenge freezes, enactment condition, mode consistency, SDG integrity).") with:

> A quarantined delta becomes effective in exactly one way: an admission adopts it under an `ABSORB` disposition, which makes it part of its transformation's identity, and Admission validates the adopted change exactly as if the requester authored it now (challenge freezes, enactment condition, mode consistency, SDG integrity). *[Amendment A12, SD-161.]*

After the paragraph's "**Realignment** is an ordinary change that makes the declaration equal admitted structure.", break the paragraph and insert the two paragraphs below; the paragraph's remaining sentences, from "**Contrary dispositions.**" on, follow them as a paragraph of their own:

> **Adoption with a candidate [D3 decision; amendment A12].** An `ABSORB` declaring the admitted frame adopts its delta at its own admission, in a records-only request. A candidate adopts differently. Its task result's `A` names the deltas it proposes to adopt, and that proposal enacts and adopts nothing (§7.1). The disposition that adopts a delta for it is an `ABSORB` declaring the candidate's frame `id(X)` (§7.5), recorded in a request of its own. That `ABSORB` enacts nothing at its own admission: it acts in the frames of `X`'s enactment and, only once that enactment integrates, in the admitted state (§5.2). One whose delta is not an element of `X`'s `A` that is still its key's current delta is refused. The delta is adopted at that integration, validated together with the candidate's authored changes under the ruleset then in force (§8.3 step 4). It is adopted only where, at the integration, the **adoption condition** holds: the delta is still its key's current delta; an independent `ABSORB` of it stands in `X`'s enactment's frame; and no adverse disposition of it stands. A delta's authors are unknown, so only an authenticated human presenting its non-authorship attestation is independent of it (§5.10 (b), (f)). Otherwise the integration is refused (§7.6). The Dispatcher waits while the condition can still come to hold, and submits no integration Admission must refuse: the candidate is a new iteration once the condition can no longer hold (§10.4, §11.5). A promotion the adoption makes still needs its prospective acceptance in the frame (§7.6, §11.5).
>
> The `ABSORB` stands as §5.10 says. It enacts if and when its enactment integrates, and for no other enactment. A clean rebase of `X` is the same enactment (§5.2, §7.6), and keeps `A` while each delta is current. A later iteration, a re-dispatch or a partition part is a new enactment, which needs its own `ABSORB`. While `X` is pending, the `ABSORB` does not act in the admitted state, so it discharges no intake obligation there. The obligation's human step shows each pending candidate whose `A` names the delta, with any `ABSORB` declaring its frame. An `ABSORB` declaring the admitted frame still adopts at its own admission while a pending candidate names the delta; the delta is then no longer current, so that candidate's adoption can no longer hold and the candidate is a new iteration. *[Amendment A12, SD-161.]*

In the "**Contrary dispositions.**" sentence, after "so neither order lets enactment outrun a standing objection.", add:

> An `ABSORB` in a pending candidate's frame has enacted nothing. A standing adverse disposition of its delta, admitted before or after it and by anyone (§5.10 (d)), refuses that candidate's integration while it stands. Its disagreement takes the route of §5.10 (g) in the states where the `ABSORB` acts: the owner's adjudication, or, where the delta has no owner or no eligible judge, human attention (§5.10 (h) 4). It is relieved by an upheld challenge of the adverse disposition, or by an independent `ABSORB` superseding it (§5.10 (e)) that declares the candidate's frame. That superseder ends the adverse disposition where it acts, which is in the candidate's frames and, once the candidate integrates, in the admitted state. The refusal of an `ABSORB` under a standing adverse disposition does not count the one it supersedes. An upholding supersedes the `ABSORB`, with nothing to undo and no realignment owed. Once the integration has adopted the delta, the rule for an enacted `ABSORB` above applies. *[Amendment A12, SD-161.]*

### 4.5 Manual §8.1 and §11.5

1. **§8.1.** Accepted: "its candidate commits or none, the quarantined deltas it adopts and the records it submits." Proposed: "its candidate commits or none, the quarantined deltas it adopts or, in a task result, proposes to adopt at its candidate's integration (§18.4), and the records it submits."
2. **§11.5**, the review clause. Accepted: "a candidate that promotes, restores or adopts a subject also gets a prospective acceptance in the frame." Proposed: "a candidate that promotes, restores or adopts a subject also gets a prospective acceptance in the frame, and a candidate whose `A` names a delta gets an independent `ABSORB` of it in the frame from an authenticated human (§18.4)."
3. **§11.5**, the integration clause. Accepted: "once the claimed obligation's discharge would hold on the candidate, the Dispatcher submits an integration request carrying no new judgment". Proposed: "once the claimed obligation's discharge would hold on the candidate and its adoption condition holds (§18.4), the Dispatcher submits an integration request carrying no new judgment; a candidate whose adoption condition can no longer come to hold is a new iteration, and no integration of it is submitted (§18.4)".

### 4.6 What A12 leaves unchanged

Stated so that no reader infers more:
- **Records-only adoption** (`X = (B, B, A)`, SD-69, Phase F 4c-iv): unchanged; it still enacts at its admission.
- **`intake.neutral_auto`** stays off and unbuilt (SD-106). Whether its R0 disposition could declare a candidate's frame is for the decision that enables it.
- **S-1** after an enacted `ABSORB`: unchanged, an adopting integration included.
- **S-8's element form** `{absorption, key, value}` and its rebase rule (`A' = A` only while each delta is current, else `REF_TRANSFORMATION`): unchanged. A12 reads the rule again at the integration of `X`'s enactment (itself or its rebase, I5), at step 4 of that integration (I11). In I5's merge branch that integration is of the rebase `X'_H = (H, C', A)`, in `X`'s enactment, so the frame `ABSORB` declaring `id(X)` acts in its frame (§5.2); in the empty and unmoved branches it is of `X` itself.
- **The integrating request** (§11.5 (3)) still carries no judgment.
- **R32**: as built. It now reads as A12 states: a result's `A` is a proposal. Its admission-time checks (S-8's form, a current delta, no adverse disposition standing) stay as an early refusal; the integration reads them again.

### 4.7 Consequence edits

1. **§30**, "What the refinements changed", append: "Amendment A12 lets an `ABSORB` declare a candidate's frame, so that it adopts the delta at that candidate's integration; no kind, primitive, component, store or tier."
2. **§31.2**, append: "Amendment A12 adds the cases of §8 of its proposal (the adoption a pending candidate proposes)."
3. **§32.2 Residual risks**, new bullet:

   > - **Adoption with a candidate.** *[Amendment A12, SD-161.]*
   >   - Each new enactment needs its own human `ABSORB`, as it needs its own prospective acceptance: a conflict, an own-unit change at the head, a merit refusal of its integration, a lost adoption or a later iteration loses the earlier one.
   >   - A new run of the key, a realignment or a human's records-only `ABSORB` while the candidate is pending makes its adoption lost: the candidate is a new iteration, and no integration of it is submitted. So does an adverse disposition standing before any `ABSORB` of the delta in the candidate's frame, since no disagreement is derived to end it; a later relief does not revive that candidate.
   >   - Any actor's adverse disposition of the delta vetoes the pending `ABSORB` by existence, and a delta with no owner then waits with human attention.
   >   - While the candidate is pending, the delta's intake obligation stays open in the admitted state, its human step showing the candidate. A human answering it with a records-only `ABSORB` ends the candidate's adoption.
   >   - A superseder relieving an adverse disposition for the candidate ends it only in the candidate's frames until the candidate integrates; in the admitted state the adverse disposition still stands meanwhile.
   >   - The human's `ABSORB` judges the delta, not the candidate's authored change; their joint structure is checked mechanically at the integration, and their joint meaning is the review's (§9.4).
4. **§32.3 Reopen triggers**, new bullet: "*amendment A12:* adopting candidates are found routinely sent to a new iteration because the delta stopped being current or a records-only `ABSORB` enacted first, or `ABSORB`s of abandoned enactments become noise in intake briefs."

### 4.8 Catalogue text (not Manual text)

1. **§7.1.** Accepted: "`A` the exact set of quarantined structural deltas its producing request adopts by `ABSORB` dispositions (§18), possibly empty." Proposed: "`A` the exact set of quarantined structural deltas it adopts (§18.4), possibly empty, each element `{absorption, key, value}` (S-8): for a records-only transformation `(B, B, A)`, those its request's `ABSORB` dispositions adopt; for a candidate, those its task result proposes to adopt, which its integration adopts only under §18.4's adoption condition."
2. **§7.5**, the frame list. After "and a cutover `MODE_TRANSITION` that `X` carries (recorded by a human, §19.5)", insert ", and an `ABSORB` recorded to adopt a delta of `X`'s `A` at `X`'s integration (standing only from an attested human, §18.4)".
3. **§7.6.**
   - The enactment condition. Accepted: "every promotion, restoration or cutover carries a prospective acceptance that counts for the tenure it starts, and a cutover also meets its conditions 1-6 (§19.5)." Proposed: "every promotion, restoration or cutover carries a prospective acceptance that counts for the tenure it starts, a cutover also meets its conditions 1-6 (§19.5), and every delta of `A` meets §18.4's adoption condition."
   - The rebase paragraph. Accepted: "a record about structure (a prospective acceptance, a structural review)". Proposed: "a record about structure (a prospective acceptance, a structural review, an `ABSORB` of a delta of `A`)".
4. **§8.1.** Accepted: "any quarantined structural deltas it adopts;". Proposed: "any quarantined structural deltas it adopts, or, in a `TASK_RESULT`, proposes to adopt at its candidate's integration (§18.4);".
5. **§8.3 step 4 (a).** Accepted: "if `k ∈ Q_n` and the request carries an `ABSORB` disposition adopting `k`, `Σ_{n+1}[k] := decl(M)[k]`, validated exactly as if authored;". Proposed:

   > if `k ∈ Q_n` and the request adopts `k`'s current delta — a records-only request carrying an admitted-frame `ABSORB` of it, or an integration of `X` whose `A` names it while §18.4's adoption condition holds — `Σ_{n+1}[k] := decl(M)[k]`, validated exactly as if authored, with `decl(M)[k]` equal to the element's `value` (else `STRUCT_REVALIDATE`, R32); for a key `A` names this branch decides, and S-2b's echo rule does not apply; an integration whose `A` names a delta for which the adoption condition fails is refused (the enactment condition, §7.6);

6. **§11.5 (2).** After "a qualified reviewer also records the prospective acceptance in the frame (§7.6).", add: "When `A` is non-empty, each delta needs an independent `ABSORB` declaring the frame, recorded by an authenticated human in a request of its own (§18.4)."
7. **§11.5 (3).** Accepted: "clean conformance, current review judgments, required gates —". Proposed: "clean conformance, current review judgments, required gates, and §18.4's adoption condition for each delta of `A` —". After that sentence's "carrying no new judgment.", add: "With `A` non-empty, the Dispatcher waits while the adoption condition can still come to hold: each delta is its key's current delta, and either no adverse disposition of it stands in `D_n[X]` or an independent `ABSORB` of it stands there vetoed, its adjudication derived there. Otherwise the candidate is a new iteration once the condition can no longer hold: derivation ends it, and no integration is submitted (§10.3, §10.4)."
8. **§18.4.**
   - First sentence. Accepted: "an admission request carries an `ABSORB` `INTAKE_DISPOSITION` adopting it, which makes the delta part of its transformation's identity `A` (§7.1), and Admission validates the adopted change exactly as if the requester authored it now (§8.3 step 4): challenge freezes at source and destination, a prospective acceptance bound to the same admission for any promotion, mode consistency, SDG integrity." Proposed: "an admission adopts it under an `ABSORB` `INTAKE_DISPOSITION`, which makes the delta part of its transformation's identity `A` (§7.1), and Admission validates the adopted change exactly as if the requester authored it now (§8.3 step 4): challenge freezes at source and destination, a prospective acceptance that counts for that admission for any promotion, mode consistency, SDG integrity. A records-only request adopts at its admission through an admitted-frame `ABSORB`. A candidate adopts at its integration, through an `ABSORB` declaring its frame, under the adoption condition below."
   - New paragraphs after the realignment sentence ("**Realignment** is an ordinary change that makes `decl(T)[k] = Σ[k]`."): "**Adoption with a candidate [D3 decision; amendment A12].**" with the Manual's two paragraphs of §4.4, then: "Admission refuses an `ABSORB` declaring frame `id(X)` whose `{absorption, key}` is not an element of `X`'s `A` that is its key's current delta (`REF_TARGET`), or that names no fixed transformation (`REF_TRANSFORMATION`, step 2). One whose frame does not exist is stale (§7.4, step 6). An agent's or an unattested human's is admitted and stands for nothing (S-2). The adoption condition is checked at step 4 of the integration of `X`'s enactment, itself or its rebase `X'` (§7.6), in that transformation's frame. A delta no longer current is refused with S-8's `REF_TRANSFORMATION`; an `ABSORB` missing, not standing or vetoed, with the enactment code of §8.4 (the model's `ENACTMENT_ADOPTION`). Neither refusal judges the candidate itself, so neither ends it: a candidate whose condition can no longer hold has already ended in derivation (§10.4), and no integration of it is submitted."
   - "**Contrary dispositions.**" Accepted: "An `ABSORB` enacts at its admission (S0), so a later standing adverse disposition of the same delta (§5.10) vetoes the `ABSORB` record's support but does not undo the enactment". Proposed: "An admitted-frame `ABSORB` enacts at its admission (S0), and a frame `ABSORB` at its candidate's integration. After the enactment, a later standing adverse disposition of the same delta (§5.10) vetoes the `ABSORB` record's support but does not undo it". Insert the Manual's pending sentences (§4.4) immediately before "A `QUARANTINE` disposition names observed paths;", followed by: "Before the integration, the owner's adjudication obligation is derived in `D_n[X]`, as `REVIEW(X)` is, and shown on the pending candidate. Its owner is the delta's unit's domain owner under admitted structure at the head (SD-117), not under `Σ_n ⊕ Δ_Σ(X)`." In the sentence "Admission refuses an `ABSORB` of a delta on which an adverse disposition already stands", append ", other than an adverse disposition that `ABSORB` supersedes".
9. **§8.4.** One code for the adoption condition's failures other than a stale delta, or `ENACTMENT_MISSING` reused: the catalogue's choice (§10, decision 7).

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
- **Submitting the integration before the `ABSORB` stands**: Admission must refuse it, and the refusal, not a merit code (F35), leaves `X` pending (`dispatcher_waits_for_the_absorb`).
- **Submitting once the condition can no longer hold, and relying on the refusal** (revision 1): under F35 that refusal leaves `X` pending, stranded (`a_stale_delta_sends_the_candidate_to_a_new_iteration`, reading `submit_when_lost`, refuted; `a_new_run_of_the_key_ends_the_adoption_in_derivation`, reading `refusal_ends`, refuted). Derivation ends `X` instead (integration design I1 end 7).
- **A rebase as an enactment of its own**, so that a frame-`X` `ABSORB` would not act at a moved head: against §5.2's "clean machinery rebases" and I5 (`absorb_holds_at_a_moved_head_while_the_delta_is_current`, reading `rebase_new_enactment`, refuted).
- **C13 (b), (c), (d)**: not chosen (SD-161). (b) would lose "validated together", (c) would change `Σ` before review, and (d) would leave S-14 open.

## 7. Weighed against

- **Where the condition sits.** In step 7 (legality), as A11's offer condition does, or in the enactment condition (§7.6). The enactment condition is chosen: the adoption is structural, step 4 already checks the enactment condition for an integration, and the frame then exists without the `ABSORB`, so review is not held up.
- **Making the adoption condition's refusals merit codes** (F35 widened), so that a submitted integration would end `X`. The integration design weighed it and did not take it (I11): the Dispatcher would submit a request it knows Admission must refuse. Compared as reading `merit_codes`; decision 9 (c).
- **Whose independence.** Any R2 disposition, as §18.4's last sentence words it, or a human's. F-b and SD-117 make only a human's stand for content of unknown authors; A12 states it.

## 8. Qualification discriminators to carry to G2

Each is a case that a shallow realization passes and a correct one fails, exercised at the real Admission, derivation and Dispatcher, with the derived index discarded and replay identical.

1. A human's frame-`X` `ABSORB` changes no `Σ` at its admission; the integration then adopts, and `Σ` changes in that entry only. A records-only `ABSORB` still adopts at its admission.
2. Refused at admission: a frame `ABSORB` whose delta `X`'s `A` does not name, or that is stale; one naming no fixed transformation; one under a standing adverse disposition it does not supersede, in either frame. An agent's admitted-frame `ABSORB`, or one of a stale delta, changes no `Σ`.
3. An integrating request is refused in each case below (a request for an ended `X` also meets step 7's `OBLIGATION_PREDICATE_UNMET`, integration design I6). No refusal is a merit code (F35), so none ends `X` by itself, and the Dispatcher submits none of them (6). `X` waits where the condition can still hold and is ended by derivation (adoption lost) where it cannot:
   - with no `ABSORB`, only an agent's or an unattested human's, or only one of an earlier iteration's frame: `X` waits;
   - after a new run of the key, a realignment or a records-only adoption while pending: `X` has ended;
   - with an agent's standing `REJECT` of the delta, in any frame: `X` has ended where no `ABSORB` stands in its frame, and waits on the adjudication where a vetoed one does;
   - with an agent owner's superseding `ABSORB` as the only relief: `X` waits with human attention;
   - for a promoting delta, without its prospective acceptance (`ENACTMENT_MISSING`, a wait), and with the acceptance but no `ABSORB`.
4. The integration adopts at a moved head while the delta is current: of the rebase `X'_H`, in `X`'s enactment, in I5's merge branch, and of `X` itself in its empty branch. With the delta stale, either is refused `REF_TRANSFORMATION`. It also adopts after the `REJECT` is relieved by an upheld challenge or by an attested human's superseding `ABSORB` in `X`'s frame. That superseder leaves the `REJECT` standing in the admitted state. A superseder in the admitted frame adopts at once and ends `X`'s adoption.
5. Two candidates name one delta: the first to integrate adopts it, and the second's adoption is then lost (a request of it is refused).
6. The Dispatcher does not submit before the `ABSORB` stands, nor while a vetoed `ABSORB` awaits adjudication. With a stale delta, or an adverse disposition standing and no `ABSORB` in the frame, derivation ends the candidate and the Dispatcher submits nothing; the candidate takes a new iteration.
7. While pending, the delta's `INTAKE` stays open in the admitted state and shows each pending candidate, before any `ABSORB` too; after the integration it is discharged. Superseded dispositions discharge nothing.
8. Upheld before the integration: no realignment decision is derived. Upheld after: S-1's decision is derived.
9. A disagreement before the integration derives the owner's adjudication in `D_n[X]`, or human attention for a delta with no owner. After the integration it is derived in the admitted state.
10. S-2b: an echo of a key `A` names is adopted, and an echo of any other key is still refused `STRUCT_REVALIDATE`. Another value over a named key, `Σ`'s included, is refused `STRUCT_REVALIDATE`; a conflicting one has no frame.
11. R32: a result with `A` and no `ABSORB` is admitted and changes no `Σ`; one naming a vetoed or stale delta is refused `REF_ADOPTION`.

## 9. Review record

**Revision 0** (`597d9d1b`), drafted under SD-161. Model: 34 cases, settled misses 0, 12 refutations of 10 readings, one compared reading.

**Revision 0, fresh-context same-family check: NO-PASS (B1-B4, notes 1-8).** All quotations were exact, and the model ran OK. Revision 1 repairs each finding as follows.
- **B1: stranding.** The Dispatcher waited on any unmet condition. It therefore waited forever once the delta was stale, or once an adverse disposition stood with no frame `ABSORB`: Admission refuses a later `ABSORB`, and with no vetoed passing judgment no adjudication is derived. Before any `ABSORB`, nothing showed that one was needed. Repair:
  - the Dispatcher waits only while the condition can still hold, and otherwise submits, so the refused integration is a new iteration (§3.1 point 8, §4.4, §4.5 (3), §4.8 (7));
  - the `INTAKE` human step shows each pending candidate whose `A` names the delta (§3.1 point 7, §4.4);
  - the residual is disclosed in §32.2;
  - cases `a_stale_delta_sends_the_candidate_to_a_new_iteration` and `an_adverse_disposition_with_no_absorb_sends_it_to_a_new_iteration` (refuting `wait_always`), `a_vetoed_absorb_waits_on_its_adjudication`, `intake_step_shows_a_candidate_before_any_absorb`;
  - decision 9.
- **B2: no record realized relief before the integration.** An admitted-frame superseder is a records-only adoption, and a frame one was refused as "an `ABSORB` under a standing adverse disposition". Repair:
  - relief is an upheld challenge, or an independent superseding `ABSORB` declaring frame `id(X)`;
  - the refusal does not count the disposition the `ABSORB` supersedes;
  - the superseder ends the adverse disposition only where it acts (catalogue §7.5);
  - an agent owner is no eligible judge (§3.1 point 4, §4.4, §4.8 (8));
  - cases `an_owners_frame_absorb_superseding_the_reject_relieves_it_for_x`, `an_admitted_frame_superseder_adopts_at_once_and_ends_the_candidates_adoption`, `an_upheld_challenge_of_the_reject_relieves_it_everywhere`, `an_agent_owners_superseder_relieves_nothing`;
  - decision 10.
- **B3: code and step.** A stale delta is refused with S-8's `REF_TRANSFORMATION` at step 4 of the integration (R38 integrates `X` itself, so step 2's rebase check never fires), and every other failure with the enactment code (§3.1 point 2, §4.8 (8), decision 7). For a key `A` names, the adoption branch decides, so a merged value equal to `Σ` is `STRUCT_REVALIDATE`, not a realignment (§3.1 point 5). Cases: `realigning_a_named_key_is_refused`, `a_conflicting_named_key_has_no_frame`.
- **B4: §7.5's entry.** The entry is reworded as "an `ABSORB` recorded to adopt a delta of its `A` at its integration", and §4.2 states that a records-only `ABSORB` is another record. The catalogue says "standing only from an attested human" in place of "recorded by a human". An agent's frame `ABSORB` is admitted and stands for nothing, as S-2 says (decision 11).
- **Notes.**
  - 1: the attestation wording is used throughout, and §4.5 (2) says "independent".
  - 2: standing is stated by supersession.
  - 3: the catalogue §18.4 placement is exact, and the owner is under admitted structure (SD-117).
  - 4: `echo_first` and `submit_on_review` are now compared, not refuted; `accepted` reuses `rebase_gl.adopting_integration`; the realignment case derives its adopting admission from a history.
  - 5: each surviving mutant class has a case. Fifteen mutants were re-expressed against revision 1, all killed (scratch `$TMPDIR/a12mut2/mut.py`).
  - 6: the DECISION block states decision 2's departure from SD-161's literal words.
  - 7: a frame `ABSORB` of a stale delta is refused `REF_TARGET`, and one whose frame does not exist is stale (step 6).
  - 8: decisions 9-11 are added.

**Revision 1, model:** 47 cases, settled misses 0, 12 refutations of 9 readings, all reproduced, and 3 compared readings; `run_models.py --seeds` OK. Revision 1 is not re-checked, following the review allocation's stop rule (one same-family check, repair, stop); the different-family Review sees it.

**Revision 2: the integration design's two alignments** (I11, design revision 7 at `5efbdfc7`, accepted for detailing as SD-164 to SD-170). Revision 1's record above is kept as written; where it says otherwise, revision 2 governs.
- **Alignment 1, R38.** Revision 1's "where R38 integrates `X` itself at the moved head" (§4.6) and its B3 parenthetical ("R38 integrates `X` itself, so step 2's rebase check never fires") relied on R38, withdrawn (gate-lift plan §4.4). Under C18 (SD-164) the integration at a moved head is of the rebase `X'_H` in `X`'s enactment, except for an empty change, which integrates `X` itself (I5). §4.6 now reads "at the integration of `X`'s enactment (itself or its rebase, I5)", at step 4 of that integration (I11); the code and step of B3's repair are unchanged. Also: §2, §3.1 point 3, §4.4 (§5.2 cited), §4.8 (8) (the frame of the integrated transformation), §8 (4). Cases: `absorb_holds_at_a_moved_head_while_the_delta_is_current` now integrates `X'_H` and `X` (refuting `rebase_new_enactment`), `a_rebase_keeps_a_only_while_the_delta_is_current`.
- **Alignment 2, the refused integration.** Revision 1 relied on "that refusal, like every refused integration of a pending candidate, is a new iteration (§10.4)" (§4.4) and had the Dispatcher submit once the condition could no longer hold (point 8, §4.5 (3), §4.8 (7)). Under F35, as built and kept by I6, neither `REF_TRANSFORMATION` nor the enactment code is a merit code, so that refusal would leave `X` pending, stranded. Now the candidate is a new iteration once the condition can no longer hold: derivation ends it (I1 end 7), and nothing is submitted. Changed: §3.1 points 2, 3 and 8; §4.4 (both paragraphs); §4.5 (3), which no longer submits "or can no longer come to hold"; §4.7's §32.2 and §32.3 bullets; §4.8 (7), (8); §6; §7; §8 (3), (5), (6); decisions 2 (a), 7 and 9, with 9 (c), the merit-code route the design weighed, added. Revision 1's B1 repair line ("otherwise submits, so the refused integration is a new iteration") is superseded. Cases: `a_new_run_of_the_key_ends_the_adoption_in_derivation` (refuting `refusal_ends`), `only_merit_refusals_end_the_candidate`, `derivation_ends_a_candidate_only_once_the_adoption_is_lost`, and the two Dispatcher cases now refuting `submit_when_lost` and comparing `merit_codes`.
- **Not changed, and disclosed.** Manual §10.4 ("a refused integration is a new iteration") and §8.3 step 7 (A11) keep their accepted wording. A12's proposed text (§3.1 point 2, §4.8 (8)) says the adoption condition's refusals leave `X` pending, so it takes F35's reading of §10.4 for these codes, as the integration design's I6 does: a refusal ends the candidate only on its merits. Read literally, §10.4 and A12 now disagree for these codes. Review should see this; the wording of §10.4 belongs with F35's owner (the SD-120 batch or the design), not A12. How it reads beside F35 for A11's offer refusal is outside A12 and is not settled here.
- **Model, revision 2:** 50 cases, settled misses 0, 16 refutations of 12 readings, all reproduced, and 4 compared readings; `run_models.py --seeds` OK. Eight mutants of the new rules (`route_after_refusal`, `merit`, `enactment_of`, `adoption_lost`, `dispatcher`): six killed, two equivalent within the model (an empty `A` already can still hold; the condition-holds branch yields no merit refusal).

**Revision 2 (`e213821a`), fresh-context same-family check: NO-PASS on one blocker.** Both alignments were found applied; the touched quotations exact; the blobs as the frontmatter says; the run OK; no scope creep; seven of the checker's eight mutants killed, the eighth equivalent. Repaired here, without a new revision number:
- **B1:** decision 2 (a) still said the candidate's "adoption is refused at its integration", the withdrawn route. It now says the adoption is lost and the candidate is a new iteration, with no integration of it submitted; §9's change list names decision 2.
- **Notes.** 1: the disagreement with Manual §10.4's literal wording is disclosed above ("Not changed, and disclosed"). 2: §4.8 (8) says "no integration of it is submitted", since a racing request can still meet the codes. 3: §8 (3) names step 7's `OBLIGATION_PREDICATE_UNMET` for an ended `X`. 4: §6 attributes `refusal_ends` to its case. 5: `records_only_absorb_while_pending_ends_the_candidates_adoption` and `two_candidates_naming_one_delta_the_seconds_adoption_is_lost` (renamed) now also assert `adoption_lost`. 6: the gate-lift plan's withdrawal is pinned to `d1b29a57`. 7: the status lines record this check. 8: `adoption_lost`'s docstring says the model evaluates end 7 as a state, where the design latches it.
- Not re-checked, per the stop rule.

The expectations come from this proposal's text and the texts it cites, so a misreading shared by both sides would agree on both; Review checks that. The model reduces each rule to the facts its cases vary. It does not model frames' derivation, supersession chains beyond one step, loss boundaries, basis currency, the merge, `icommit` or any production owner; a rebase is modelled only by the transformation integrated and its enactment, and F35 only by its code list.

## 10. Open decisions for the stakeholder

1. **Where the candidate's `ABSORB` is recorded.**
   - (a) It declares the candidate's frame `id(X)`, a new entry in §7.5's list (this proposal).
   - (b) It declares the admitted frame with a new member naming `X`.
   - (c) It declares the admitted frame, unmarked, and counts for every pending candidate naming the delta.

   Recommended: (a). It reuses §5.2's acting rule, §7.6's rebase counting and a human cutover record's precedent, and needs no schema member. (b) needs its own lapse and rebase rules and breaks §5.10 (h) 5 in the admitted state. (c) cannot tell a candidate's adoption from a records-only one.
2. **An admitted-frame `ABSORB` of a delta that a pending candidate's `A` names.**
   - (a) It adopts at once, as today; the delta is then no longer current, so that candidate's adoption is lost and the candidate is a new iteration, with no integration of it submitted (this proposal).
   - (b) It is refused while any pending candidate names the delta: SD-161 read literally.

   Recommended: (a). (b) lets an agent's result block a human's records-only adoption, possibly forever (RR-7). The stakeholder confirms that (a) is what SD-161 means.
3. **S-2b's echo for a key `A` names.** (a) The adoption decides, and the echo rule does not apply (this proposal); (b) the echo is refused regardless, so an older-base candidate takes a new iteration. Recommended: (a). S-2b refuses an echo because no disposition adopts it, and here one does.
4. **The `INTAKE` while pending.** (a) Open in the admitted state, its human step showing each pending candidate (this proposal, following §5.2); (b) its human step shown waiting on the candidate, a readiness change in catalogue §10.3. Recommended: (a). (b) could hold the step for as long as a candidate is pending (RR-7). The cost of (a): a human may record a records-only `ABSORB` meanwhile, ending the candidate's adoption (§32.2).
5. **Where the disagreement's adjudication is derived before the integration.** (a) In `D_n[X]`, where the vetoed `ABSORB` acts, shown on the pending candidate (this proposal, following §5.2 and §5.10 (g)); (b) also in the admitted state. Recommended: (a). In the admitted state the standing adverse disposition already discharges the `INTAKE`.
6. **Where the condition sits.** (a) The enactment condition (§7.6; this proposal); (b) step 7's legality, as A11's offer condition. Recommended: (a) (§7).
7. **The reason code.** A stale delta keeps S-8's `REF_TRANSFORMATION` (this proposal). For the other failures: a new enactment code (the model's `ENACTMENT_ADOPTION`), or `ENACTMENT_MISSING` reused. That is catalogue §8.4's choice, confirmed at L1 with §4.9. Either way neither code is a merit code (F35; integration design I6).
8. **Review.** A different-family Review of A12 alone, as A11 had, before acceptance (SD-161). Recommended: yes, bounded to A12 and its cases.
9. **When the condition can no longer hold** (B1).
   - (a) The candidate is a new iteration once the condition can no longer hold: derivation ends it (integration design I1 end 7), and the Dispatcher submits nothing. This covers a stale delta, and an adverse disposition standing with no frame `ABSORB` (this proposal, revision 2).
   - (b) It waits, shown on the candidate, until a human acts.
   - (c) The Dispatcher submits, and the adoption condition's refusals are made merit codes, so the refusal ends `X` (F35 widened).

   Recommended: (a), the integration design's route. (b) leaves a candidate pending with no route (catalogue §10.3; RR-7). (c) has the Dispatcher submit a request it knows Admission must refuse (I11). Revision 1's route, submitting and relying on the refusal with F35 unchanged, strands the candidate and is withdrawn. The cost of (a): a later relief, or a records-only adoption by the human, does not revive the old candidate; its next iteration proposes again.
10. **Which record relieves before the integration** (B2).
    - (a) An upheld challenge, or an independent superseding `ABSORB` declaring frame `id(X)`, which ends the adverse disposition only in `X`'s frames until `X` integrates. The "under a standing adverse disposition" refusal does not count the disposition it supersedes (this proposal).
    - (b) Only an upheld challenge.

    Recommended: (a). It is §5.10 (e)'s routes 1, 2 and 4, placed where the veto is adjudicated, and it leaves the admitted state's discharge untouched until the integration.
11. **An agent's frame `ABSORB`** (B4). (a) Admitted, standing for nothing, as S-2 says of every agent `ABSORB` (this proposal); (b) refused at step 3. Recommended: (a), for one rule across frames. Its cost: such records show as noise in the brief.
