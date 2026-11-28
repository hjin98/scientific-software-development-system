# Proposed amendment A14 — missing realized records (SD-255, SD-261, SD-262; Stage S batch 13)

**ACCEPTED 2026-11-28 (SD-272, stakeholder record item 146), in its decided form as at `f59e644a` (blob `66e27444`),
after the Claude check and the Codex recheck of `f59e644a` passed it, with the conservative reading of the human
route: "the policy-authorized owner or the stakeholder" means policy authorizes both, and acting without a policy
entry would be a separate decision (item 1 of "Not settled" below). APPLIED 2026-11-28 (gate-lift plan revision 220):
word for word to the Manual (§13.5, §13.6, §16.6) and the catalogue (the §13.5 exception, row, grammar, rules, gate
population, witnesses and human-route content contract; §16.6), with the Manual's lifecycle lines. Its register rows
(S-38's proposed deltas) are owed under the G2 register's §5.6. The text below is the accepted proposal as reviewed;
it is not itself build authority.** Originally:
**PROPOSED, not accepted or build authority.** Governing SSDP 7.2.1; base
`bc9b8dc7bd5294b85c206548ccb34e684025a326`. Repair 1 (`dd7be1bf`) was written by Codex, a GPT-family AI designer,
requested as `gpt-6-astra`; this runtime supplies no independent exact-model attestation. The Claude check of
`25546748` was NO-PASS, and the same reviewer's recheck of `dd7be1bf` passed. This file is that text in its
**decided form**: brought to exactly SD-261 (C75 option A) and SD-262 (C76 option A with option C), stakeholder record
item 145, by Claude (Opus 5.5, an Anthropic-family AI) on branch `claude/b13-decided`. It adds no rule. The
cross-family (Codex) review of `e483526d` was NO-PASS on one blocker, C2-B1 (catalogue §13.5's general slot
alternative left unreconciled); the same Claude author repaired it on this branch (the C2-B1 row of the
[Decided form](#decided-form) table) at `f59e644a`, and the Codex recheck passed it
([DOCS218-RECHECK-F59E644A-52D062F8-CODEX.md](DOCS218-RECHECK-F59E644A-52D062F8-CODEX.md)). Still owed, before 7b-0's
slice 2 is detailed against it: the stakeholder's acceptance as A14.

**SC-GP-R1 remains open** until this amendment is accepted and its register disposition is reviewed. SD-255 chose a
typed result slot and commissioned this design. SD-261 and SD-262 then settled the population, coverage and relaxation
rules that [batch 13](GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md#batch-13) put as C75 and C76. This file is the single
detailed proposed owner; the round carries the questions, register deltas and tests.

**Number (proposed).** This file proposes amendment number **A14**. A12 stays reserved for SD-161/C13(a)'s
adoption-at-integration amendment (GL §4.4/L4d), and A13 is the later Manual amendment batch accepted by SD-263. The
number is proposed with the text and binds only when the stakeholder accepts it.

## Proposed Manual §13.5 text

Retain the existing paragraph and vocabulary, adding `missing_records`. Append:

> **Missing realized records (SD-255, SD-261, SD-262; proposed A14).** `missing_records` is a typed inventory
> of assertions about missing realized records, their examined population and explicit
> dispositions. It is not a finding materiality, a judgment outcome, an evidence assessment,
> an override, or an assertion that all possible omissions have been discovered. The task's
> authenticated result author supplies it at the end of the task; machinery fills provenance
> from the task binding and admitted record and never classifies narrative text.
>
> It is required on every new `TASK_RESULT` on the activated `ssds-rules/4` schema, an empty
> inventory included: blocked, partial, inconclusive, records-only, reviewer, principal and
> revalidation returns alike (SD-261). The typed empty
> inventory says only that no gap was identified in the declared examined population.
> Partial and unknown coverage are valid disclosures, never empty complete coverage. This
> requirement also augments each §13.6 system contract; it does not depend on `scientific`
> or a task admitting that it prepared gate evidence. It creates no second result for a task.
>
> For this slot the general §13.5 narrative-reference and `NONE` alternatives do not satisfy
> the typed obligation. Absent, null, an untyped empty value, `NONE` and narrative-only values remain readable
> as unanswered disclosures and are `INCOMPLETE` where required, following §8.3 step 7;
> they are never synthesized into an empty inventory. Unknown field/enum/type remains a
> schema refusal. Earlier schema records are not re-adjudicated. A required unanswered
> slot makes the result non-clean: §8.3 step 7 refuses every passing judgment and principal
> decision in the request. This reaches every task on the activated `/4`
> schema, including reviewers, coordination, revalidation and 7b-i's parallel work.
>
> The five classes are `NON_MATERIAL_LIMITATION` (a missing record judged not capable of
> changing the identified judgment), `MATERIAL_UNCERTAINTY` (the omission might change it,
> requiring qualification), `BLOCKER` (the current judgment lacks a necessary record),
> `PROVISIONAL_CONTINUATION` (continuation is proposed or independently allowed, with its
> exact authority and bounds shown), and `PROSPECTIVE_RETENTION_TRIGGER` (future retention
> action is needed). The last two never grant permission, cure current uncertainty, or
> reconstruct unretained history. A gap that remains materially uncertain or blocking is
> kept in that class; future retention and a proposed continuation may be described as
> consequences in its reason. A continuation class without an operative authority is
> displayed as proposed, with no continuation effect. All classes retain their rationale.
>
> Assertions are immutable entries identified by `(TASK_RESULT record id, local entry id)`.
> A reference to a missing record is either an existing record identity whose realized
> content is unavailable, or a descriptor of an expected artifact anchored in an existing
> task, realization, obligation or record. An artifact that was never retained has no
> invented ledger id. Classification and discovery coverage are separate assertions.
>
> **Review route (SD-262).** An explicit disposition in a later review task result can recover,
> reclassify or declare a gap inapplicable to a specified judgment. It has effect only with that task's
> eligible independent passing `REVIEW`, at `T`, on the exact affected subject triple,
> addressing the named assertions and disposition evidence. Its actor must also be
> independent of the original gap asserter by §5.10 (f): positively attested fresh, disjoint
> agent lineage, or an authenticated non-author human (with a valid non-authorship
> attestation where required). A different execution id alone is insufficient; unknown
> authorship is not disjointness. Apply this relation both to the subject authors and the
> assertion author; no failing-assessment owner exception is imported. Existing policy qualifications and R3 floors
> apply; a principal, peer implementer, gate `adequacy`, acknowledgement or later empty
> result cannot discharge the gap. This review route and the human route below are the only
> ways a gap's effect is lowered or cleared. Together they are a new, narrowly scoped disposition
> permission for these assertions, not an extension of the four objection-ending routes in §5.10.
>
> Disposition and assertion records remain inspectable after an iteration, rebase,
> supersession, challenge, loss, revision or withdrawal. Affirmative absence claims and
> dispositions count only while their source and required review (or, on the human route,
> answer) are current at `T` and
> acting in the evaluated state. Loss of their permissive force restores the unresolved
> assertion. Retained gap assertions remain disclosure inputs by admitted existence,
> even if their source result loses currency or its frame never integrates. This conservative
> §16.6 restriction deliberately departs from ordinary support-tier currency in §8.3
> step 6; SD-262 accepted that departure as part of this amendment. It does not make `TASK_RESULT` never-lost or a
> §5.10 adverse judgment. Gaps in refused results have no such ledger effect: their
> independent never-lost report is retained when valid, and requires classification later.
>
> Two incompatible effective dispositions are a conflict, not a latest-record winner.
> A successor disposition must explicitly name the prior disposition(s) it replaces and
> address the original gap for the same exact target; every named predecessor is strictly
> earlier. Only effective successors suppress predecessors. Different targets never
> replace each other. Conflicting tips keep the gap unresolved until a qualified review, or an
> eligible human answer on the human route, explicitly reconciles all conflicting tips. No omitted root is cleared by a batch answer.
>
> Ordinary review admission and answering rules still govern. A closed `REVIEW(s,r)`
> is not made ready again by inserting a resolution slot. Use an actually issuable initial
> review, authorized supersession or revalidation under its existing owner; a random fresh
> task with the same target is not a route. If none exists, the review route deliberately waits
> rather than adding another `REREVIEW` variant; this limitation is part of its cost, and the
> human route below is the supplement for that strand.
> A late BLOCKER or MATERIAL_UNCERTAINTY after an answered review, with no authorized
> supersession/revalidation route and no effective human-route disposition, leaves that revision's GATE
> undischargeable: QUALIFIED
> supports at most `P`, and GATE never discharges provisionally. Any result author, including
> an implementer or principal, can raise the gap; only an eligible review, or an eligible human on
> the human route, can relax it.
> Relief then needs a new revision, an admissible review route or an eligible human answer. With none
> of these the wait is visible, on the qualified independent reviewer or the eligible human;
> the principal uses the existing review/plan and human-attention routes to arrange one,
> or seeks a scope/authority amendment. No automatic gate-preparation task kind, new
> disagreement registry, policy language or silent bypass is introduced. Automatic
> scheduling of a new review obligation is not claimed by this amendment.
>
> **Human route (SD-262).** In addition to the review route, an authenticated human whom policy
> authorizes as the domain's owner or stakeholder may
> adjudicate named missing-record entries through an existing `HUMAN_ATTENTION` obligation
> raised by a `HUMAN_QUESTION`. This is not an unqualified owner exemption or a new gate type.
> The question identifies the exact target and entries needing
> resolution. A `HUMAN_DECISION` with outcome `ANSWER` on that obligation carries, through
> its existing `content_ref`, the typed disposition content defined in catalogue §13.5.
> Acknowledgement, generic prose, REDIRECT, a risk override or gate adequacy never clears a gap.
>
> The human must satisfy §5.10 (f)'s non-authorship relation against both the affected subject
> and the original gap asserter. Its failing-assessment owner exception does not apply.
> The ordinary authentication, policy, R3, currency, admissible-basis and acting-state
> conditions of this human route still apply. No eligible human means visible waiting.
> A policy-authorized human may use this route even when the review obligation was already
> answered; that review is neither reopened nor silently superseded.
>
> The answer and typed content must be admitted in a **separate earlier request** than the
> gate decision using them, and remain in force at the evaluated head. A gate holder cannot
> relax a gap inside the same decision or submission. The same person may act earlier only
> if independently eligible as owner/stakeholder; holding the gate alone confers no such
> authority. Loss, revocation, unavailability or loss of currency withholds this permissive
> force and exposes the unresolved assertion again. Historical answers remain inspectable.
>
> The typed actions, evidence, exact-target locality, replacement and conflict rules are
> the same as the review route's resolutions. Every incompatible tip must be explicitly reconciled; an
> owner label never wins by itself. No answer here ends a separate objection, repairs missing
> required evidence, changes the gate holder's independence rules, or guarantees gate discharge.

**Proposed catalogue content contract for the human route.** The existing HUMAN_DECISION `content_ref`
points to a retained closed object:

```text
{kind: MISSING_RECORD_DISPOSITION, version: 1, target: Target,
 resolutions: nonempty [Resolution]}
```

Each Resolution has the grammar in the following catalogue section, an id unique in this answer, and the same exact
`target` as the object and the human question. The accepted question/answer binding must
name the gap roots being adjudicated; it is not recovered from narrative text. Human
resolutions are identified by `(HUMAN_DECISION id, local id)`; `replaces` is therefore a tagged union of earlier
task-result and human-answer resolution identities (`ResolutionRef` below), still
same-root/same-target. The associated question's retained typed content uses
`{kind: MISSING_RECORD_QUESTION, version: 1, target: Target, gaps: nonempty unique [GapRef]}`;
The question carries exactly one such object in its existing envelope `refs`; its closed
kind tag selects the object, with duplicate/missing/unreadable question objects refusing
relief. GapRef is the strictly earlier result/entry identity defined below. An answer may
resolve only listed roots; unlisted roots keep their effects. Narrative explanations remain
data. These are proposed retained-content contracts, not a new record kind or a change to
ADJUDICATION's challenge target. The answer is read through existing `HUMAN_DECISION` /
`HUMAN_ATTENTION` owners (§§10.2, 12.3–12.4, 16.8; catalogue §3.4), with this narrowly proposed
additional disposition effect. `/4` detailing must bind and test the existing content-ref
transport (SD-211) and typed question/answer join; this draft does not claim it already works.

The human route costs another human decision, typed content handling and qualifications at real owners.
It can relieve an answered-review strand if an eligible human exists; it is not a no-strand
guarantee. The model cases exercise its effect and refusals, with human
eligibility and exact content/attention bindings supplied as symbolic fixture facts.

## Proposed catalogue §13.5 text

In the section's opening paragraph, retain its three sentences ("The delegation request is the work contract; ...
Each slot holds a typed value, or `NONE` with an enumerated reason, or a content reference to a narrative home. An
empty required slot without a typed reason is `INCOMPLETE` (§14.4).") and append to that paragraph:

> **Exception (SD-261; proposed A14).** On a new `TASK_RESULT` on the activated `ssds-rules/4` schema,
> `missing_records` holds only the typed inventory defined below. Neither general alternative above satisfies it,
> and neither does a typed `NONE` reason: absent, null, an untyped empty value, a general `NONE` reason and a
> narrative-only reference are readable unanswered disclosures, `INCOMPLETE` under the result-only check (§14.4,
> §8.3 step 7), which refuses every passing judgment and principal decision in the request. They are never
> synthesized into an empty inventory. Unknown field/enum/type remains a schema refusal. Results on earlier schemas,
> where this slot is not activated, keep their recorded reading and are not re-adjudicated (§27.2). Every other
> slot keeps the alternatives above.

Then add the row and the following closed semantic form. Concrete digest/target encodings reuse
existing schema primitives; the model uses symbolic ids, not production encodings.

| Slot | Content | Triggered by |
|---|---|---|
| `missing_records` | coverage, immutable classified assertions and scoped dispositions, in the form below | every new `TASK_RESULT` on the activated `/4` schema (SD-261), irrespective of outcome or scientific flag |

```text
missing_records = {
  coverage: {
    state: COMPLETE | PARTIAL | UNKNOWN,
    examined: [SourceRef], unexamined: [ContentRef],
    basis: ContentRef
  },
  entries: [Gap],
  resolutions: [Resolution]
}
SourceRef = admitted record id | existing task id | existing obligation identity
Target = exact subject triple (subject, scope_id, revision)
Gap = {
  id: local unique token,
  targets: nonempty unique [Target],
  missing: {record: admitted record id}
        | {expected: {anchor: SourceRef, locator: ContentRef, digest: known digest | null}},
  class: one of the five classes,
  reason: ContentRef,
  continuation: admitted authority record id | null
}
Resolution = {
  id: local unique token,
  gap: (strictly earlier TASK_RESULT id, entry id),
  target: Target,
  action: RECOVERED | NOT_APPLICABLE | RECLASSIFY,
  class: five-class token only for RECLASSIFY,
  evidence: nonempty unique [admitted record id], reason: ContentRef,
  replaces: unique [ResolutionRef]
}
ResolutionRef = (strictly earlier TASK_RESULT id, resolution id)
              | (strictly earlier HUMAN_DECISION id, resolution id)
```

All object fields above are required except `Resolution.class`, required exactly for
`RECLASSIFY`; unknown keys are rejected. Ids are unique within their respective list;
source refs, resolution refs and targets are canonical tagged unions using existing target primitives.
The surrounding result (or, on the human route, the `HUMAN_DECISION`) supplies author, role, task or
obligation, binding, frame and ledger position.
A content ref is retained content, never executable instructions. `coverage.basis` names
the semantic search boundary and materiality rationale, not a schema version or a proof.
`COMPLETE` requires empty `unexamined`; `PARTIAL`/`UNKNOWN` require a nonempty stated gap.
An empty examined population is legitimate only as a bounded assertion of no applicable
sources; it cannot satisfy a nonempty mechanically derived gate population.

`RECOVERED` must cite admitted availability/realization or other retained evidence that
locates the recovered artifact; a URI or digest alone is not recovery. Admission checks
reference shape, existence, authorization and target compatibility, not the scientific
sufficiency of the recovered object. The qualified review, or the eligible human on the human route, judges that sufficiency.
`NOT_APPLICABLE` is target-local and requires its reason; it never deletes the historical
gap. `RECLASSIFY` replaces the class for that target only and retains the original class
and asserter in history. A new independent gap about the same artifact remains a distinct
root; content equality, labels and matching paths never merge roots or clear them.
A resolution may carry an old root to a new exact triple by `RECLASSIFY`, or judge it
`NOT_APPLICABLE` there, but does not alter its status at the old target.

Admission accepts only structurally sound references (strictly earlier, no self/future or
cross-root replacement); schema acceptance does not make a resolution effective. The
S3 projection joins each resolving result to its own task's passing subject-triple review,
whose target is `Resolution.target`, and each human resolution to its `ANSWER`, question and
`HUMAN_ATTENTION` obligation under the human route's conditions; all §5.10 independence/currency rules still apply,
plus independence from the gap asserter. A result with no such review, or a human resolution failing a
human-route condition, is a visible proposed
resolution. An investigator may propose it but cannot give it permissive force. A review
on a transformation or a different revision cannot clear it. Results and review judgments
can be co-submitted, but their own checks must succeed without relying on the gate being
prepared or on their own proposed resolution; a cycle is refused, never bootstrapped.
No new `record` premise is added to a gate merely because a gap is displayed.

### Gate population, including sources outside TASK_RESULT

At head `H`, for exact gate target `T`, derive a finite source population `P(H,T)` from
existing typed facts, before reading classifications:

1. Every admitted record directly targeting `T`; each result of a task whose bound
   obligation targets `T`; and the required-evidence records and their explicit recursive
   basis dependencies. Follow every declared basis mode for inventory discovery, including
   identity-only references; membership alone does not grant evidential support.
2. Every admitted gap entry explicitly naming `T`, and its source result and resolutions,
   regardless of frame/currency. Include source records referenced by these entries.
3. Earlier revisions of the same subject and declared identity lineage are a separate
   carry population: “earlier” is the admitted predecessor relation at `H`, not lexical
   revision-id order or the mere existence of another revision. Follow directed declared
   reidentification lineage only toward the new identity. Never carry a later revision's
   gap backward solely because its subject identity matches. Retained gap roots and
   unclassified reports there require explicit
   applicability screening, not silent transfer or deletion. No text-similarity search.
4. Include reports and observations encountered above even without a `TASK_RESULT`:
   cancelled/failed tasks, human reports, imported evidence, runner output and historical
   records are not exempt from inventory because their producers lack slots. Include the
   results of existing investigation/review/revalidation tasks whose obligation targets `T`.

Take a set union and a visited-set closure, never an unbounded recursive path enumeration.
Do not traverse reverse references to unrelated consumers. Earlier `GATE_DECISION`s that
meet the population rule **are in P(H,T)**, with their retained cores and explicit basis
closure, and must be examined. They remain displayed in §16.6's earlier-decision section.
They are excluded only as coverage **producers**: a decision cannot attest that its own
pre-decision core was complete. The decision being prepared is not yet an admitted source.
At finite head H, each reachable identity is visited once; enumeration is bounded by the
admitted records, tasks, obligations and retained linked objects at H (O(V+E) traversal).
The cone may nevertheless include extensive D1/D2 acceptance histories. No numerical cap
silently truncates it; an unenumerated or unreadable remainder means unknown coverage.
Mechanically include all deterministically linked records, not just successful/current
results. Redaction/loss/unreadable sources are displayed as unavailable, with unknown
coverage. Unrecorded or unlinked outside history remains a declared semantic search limit.

A **coverage witness** (SD-261) is a current, acting, conformant typed result at `T` with
`coverage.state = COMPLETE`. The union of its `examined` refs must cover `P(H,T)`, apart
from records of each eligible witness's **whole authenticated request and task**, including
its issued task identity, result and co-submitted subject-triple `REVIEW`. Membership comes
from admitted request/task bindings, never an author-supplied exemption list. This exemption
is only from recursive examination: all their gap entries and dispositions still enter the
projection in full, their own conformance/independence checks still apply, and the exemption
cannot make unavailable required evidence available. Unrelated records with the same target
are not exempt. An ineligible witness exempts nothing. `examined` references must be admitted
strictly before the witness request; the request exemption allows a reviewing witness to
close coverage without a forbidden citation to its co-submitted review. Sources in the carry population additionally
need a target-local disposition of their gap roots, or classification of unclassified
source records, in that witness chain. Multiple witnesses may jointly cover the population;
none may omit a live root by claiming a different search boundary. Completeness of the
finite enumeration is mechanically checked; the truth of an author's declaration that
it examined it is reviewable, not machine-proved.

Admissible witness kinds are existing `INVESTIGATE`, subject-triple `REVIEW`, and
`REVALIDATE` of such a task's result under the original contract, with an exact target-bound
obligation and the checks above. `REVALIDATE` is not a free-standing new investigation.
There is no `GATE_PREPARATION` kind. These tasks examine the sources, add explicit gap
entries when needed, and record their examined ids. A witness need not itself have authority
to relax a gap: SD-262's review and human routes separately control that effect. A raw report
is never parsed into a five-class value. A human report can anchor a later typed entry;
that entry preserves the report's native asserter separately from its classifier. The
absence of a review task, a failed/cancelled task with no result, an old absent slot, an
unreadable object, or an unclassified carry is unknown until an admissible later witness
examines it. Nothing retrospectively edits those records. Required evidence unavailable,
stale or disputed still invokes its own exclusion even if a witness calls the omission
non-material. Claims of COMPLETE with incomplete record enumeration cannot supply coverage.

This population is S3 view/admission-check data, not an S2 support predicate. Disposition
eligibility reads only already-established S0/S1/S2 facts. No S2 function reads this S3
projection or a gate's current disposition. Revalidation recomputes the population and
witness eligibility at the new qualified head; identical material inputs may reuse an
old witness, but a new source, changed target, revoked review, loss or changed premise
invalidates the affected coverage/disposition. No wall clock, live file, network or text
interpretation enters deterministic projection.

## Proposed Manual §16.6 text

In evidence-core item 1 replace the clause beginning “known missing realized records” with:

> Known missing realized records, projected from §13.5's typed inventory at this qualified
> head: for each root, exact target and missing-record descriptor, class, native source
> asserter and classifier, result/task/frame identities, rationale, current/proposed/conflicting
> dispositions and their reviewers or human-route adjudicators,
> continuation authority and applicability. Show separately
> examined and unexamined source counts and identities, required-result coverage, carry
> awaiting applicability, unavailable sources and historical resolutions. The selection rule
> is catalogue §13.5's `P(H,T)`, without a success-only or current-result-only filter. Counts
> distinguish known entries from unknown coverage and do not count a repeated reference twice.
> “No identified entries in this examined population” is not “no records missing”. Until
> implemented show “missing-record classification not implemented; coverage unknown”, never
> “Admission classifies them” or an invented zero. The exact core shown is retained.

Replace the first two sentences of Rules with the following; retain the existing NATIVE
D1/D2 counting-assessment rule and inspector requirement:

> Agents and machinery may request a gate and prepare interpretation but cannot synthesize
> a human judgment. Admission refuses ACCEPT with `adequacy = INADEQUATE`. For ACCEPT with
> `qualification = UNQUALIFIED`, it refuses if any required evidence is unavailable, disputed
> or stale, or any unresolved applicable missing-record root has class
> `MATERIAL_UNCERTAINTY` or `BLOCKER`. A conflicting disposition of such a root leaves its
> original excluding class in force; other unresolved conflicts require unknown coverage.
> It **also** refuses UNQUALIFIED ACCEPT when classification coverage of the
> enumerated population is unknown/incomplete, including unresolved carry applicability (SD-261).
> This last refusal is an extension SD-261 decided, not a reading that changes the five classes.
> The remaining classes do not, by themselves, satisfy the two-class predicate. Whether
> they or semantic search limits could plausibly change the judgment remains the holder's
> challengeable adequacy judgment. No class, disposition or coverage witness overrides
> standing adverse judgments, other evidence minima, holder authority, revision assessments
> or any other admission condition. QUALIFIED ACCEPT remains capped at `P`, and GATE never
> discharges provisionally (§10.5). REJECT is not subject to the ACCEPT-only exclusion;
> it still needs its own valid gate, holder and retained core (SD-258).

Let `classes(H,T)` be the effective classes of unresolved applicable roots. The **exact
missing-class term** is:

```text
outcome == ACCEPT and qualification == UNQUALIFIED
and classes(H,T) intersects {MATERIAL_UNCERTAINTY, BLOCKER}
```

Unknown coverage is a separate term (SD-261); it is not a sixth gap class. Classification of
required evidence as non-material cannot suppress the separate required-evidence term.
Resolution is scoped to the gap, not to its separate findings, objections or assessments.
The same deterministic projection supplies rendering and Admission's recomputation. An
omitted entry, changed population, substituted target or edited core cannot pass by hashing
an author-supplied list. A stale retained showing is not silently updated behind the human's
signature: regenerate/show the changed core and obtain a fresh decision. Historical decisions
retain their historical core and meaning; later gaps affect a new decision, never rewrite
admission history or automatically revoke an older judgment. Existing support/veto rules
can independently change what that older judgment supports.

<a id="companion-texts"></a>

## Proposed companion texts (Manual §13.6, catalogue §16.6)

**PROPOSED, not accepted.** These are the companion texts that the Manual §13.5 text ("This requirement also augments
each §13.6 system contract") and the Manual §16.6 text above own as consequences. They are drafted so that the
cross-family review and a later verbatim application see every text. They add no rule beyond SD-261 and SD-262.

**Manual §13.6.** Append to the paragraph:

> On the activated `ssds-rules/4` schema, each of these contracts also requires the typed `missing_records` slot
> (§13.5) on every new `TASK_RESULT`, an empty inventory included, whatever the outcome or `scientific` flag. Its
> general narrative-reference and `NONE` alternatives do not satisfy it: an omitted, `NONE` or narrative-only slot is
> `INCOMPLETE` and refuses every passing judgment and principal decision in its request (§8.3 step 7). Contracts on
> earlier schemas are unchanged, and their records are read as recorded. *[Proposed amendment A14, SD-261.]*

**Catalogue §16.6.** Its text is identical to Manual §16.6 today, and it takes the same text:
- In evidence-core item 1, the clause beginning "known missing realized records" (to the end of its parenthesized
  class list) is replaced by the item-1 text proposed for Manual §16.6 above, word for word.
- In Rules, the first two sentences are replaced by the Rules text proposed for Manual §16.6 above, word for word,
  after the `Rules:` label. The sentence on a `NATIVE` D1/D2 revision without a counting revision-assessment record,
  and the inspector-entry sentence, are retained.
- After Rules, append the paragraph beginning "Let `classes(H,T)` be the effective classes", the exact missing-class
  term block and the paragraph beginning "Unknown coverage is a separate term", word for word as above. The Manual
  §16.6 section above states these without a placement instruction, so their placement in catalogue §16.6 is
  proposed here. Whether the Manual also carries them is for the review.

## Consequential choices and acceptance boundary

C75 and C76 are stakeholder decisions: SD-261 chose C75 option A and SD-262 chose C76 option A with
option C (record item 145), on the options as Repair 1 states them, after the agent recommendation of A and A
with C offered as a separate supplement. SD-255 binds the typed source and reviewed design-before-build
direction. The decisions bind the choices; this text applying them stays proposed until the stakeholder accepts
it as A14. SD-261 itself names the `ssds-rules/4` schema for the slot. That the slot is built
inside 7b-0 is our reading of SD-259, which names the gate producer and SD-258 repair. No inferred default
replaces an owner decision. This is an SSDS D3 mechanism, with no new scientific formulation
or numerical method and no changed project-science D1/D2 authority.

The material record is the inventory, source/target identities, classification history,
coverage and resolution evidence, plus every refusal/unknown state. Intended readers are
the human gate holder, reviewer and implementer. Routine questions: what is missing, who
asserted/classified it, why it matters, who could clear it, what was examined, what changed
since the showing, and what still excludes an unqualified decision. **Within the proposed
requested deliverable**: typed source and deterministic gate-core projection of that record.
**Beyond this drafting deliverable**: implementation, actual retention, inspector drill-down,
new automated task scheduling, campaigns and real-ledger activation. Their description here
is proposed D3 content, not technical Review or stakeholder acceptance. No raw scientific
record is recreated, destroyed or made publicly accessible by this draft; private source
content remains behind existing access/redaction controls, with limits displayed.

Before build: obtain the cross-family review of this decided form; accept and apply
this Manual amendment as A14 with its companion texts for Manual §13.6 and catalogue §16.6
([proposed below](#companion-texts)); settle and Review
register rows under §5.6; freeze 7b-0's actual schema, reason codes, policy-qualified review
and human routes, population query, retained-core form, witness enumeration and real-owner cases.
The builder must demonstrate an admitted end-to-end resolution, including an already
answered review target (through the human route where an eligible human exists), or disclose that member as
waiting: it cannot substitute a boolean
eligibility input like the model's. Any required automatic no-strand guarantee needs its
own §10.2 decision before implementation; none is claimed here.
Changes to §13.6 and catalogue §16.6 are consequences explicitly owned by the text above;
no owner may remain with the old all-slots-narrative exception or old exclusion formula.
**Proposed §27.2 declaration, owned by batch 13:** `TASK_RESULT.missing_records = READ`.
The new reader preserves old admitted records and their bound system semantics. An old
result with no slot reads as unanswered with unknown classification coverage; it is never
retroactively `INCOMPLETE`, empty-complete, resubmitted or re-adjudicated. No `MIGRATE` is
proposed: there is no data from which to reconstruct missing history and no replacement
lineage is required. No schema-`REJECT` of old absent-slot records is proposed. For a **new**
`/4` result, omission/NONE/narrative-only is a readable unanswered disclosure, `INCOMPLETE`
under SD-261's result-only check, not a schema-`REJECT`. Malformed supplied typed shapes,
unknown members/enums and unreadable schemas retain their ordinary schema refusals.
The boundary between an unanswered value (`INCOMPLETE`) and a malformed typed shape (a schema refusal) is fixed today
only by the design model's `slot_shape`. It reads as unanswered: absent or null; an untyped empty value (`''`, `[]`
or `{}`); a bare narrative reference; or a general `NONE` reason. Every other value that is not the exact typed form
is a schema refusal, including a partly filled typed inventory. No text above states this boundary, so 7b-0
detailing must state it in the `/4` wire schema.
All unchanged kinds/fields remain `READ` under their existing bound-system meaning.
The human route's content contracts use existing content-reference fields; no additional record
field migration is implied. Exact wire schema number/encoding is 7b-0 detailing, but its
human-gated signed fixture `SCHEMA_MIGRATION` must state this per-field declaration and
exercise old-absent, new-absent, new-empty and malformed controls. It is a named acceptance
cell, not satisfied by selecting `/4` alone. Earlier `/1`–`/3` submissions and historical
views retain their existing schema and rules; nothing activates this slot there. No `/5`. F1 rejects TASK_RESULT and GATE_DECISION on the real ledger before salvage;
this work performs no migration and opens no producer. Existing SD-257 continuation and
L10 unexecuted positive-gate disclosures remain independent of this draft.

The design models are bounded executable thought experiments, not production schema,
Admission, review eligibility, discovery completeness, human adequacy or G3 qualification.
Any needed new task/authority route not expressible in the existing contract and review
owners must return to Stage S rather than be invented by the builder. Required real-owner
checks remain unexecuted until the later authorized build.

<a id="decided-form"></a>

## Decided form

Base: this file at `dd7be1bf` (blob `1d025200ddf2cebeda7abcd4406f3216d1d15f82`). The changes apply SD-261 and SD-262
(record item 145) and add no rule.

| Passage | Change | Applies |
|---|---|---|
| Title, status and number | decided form stated; review and acceptance owed; number A14 proposed; "assigns no amendment number" removed | SD-261, SD-262; handoff numbering (A12 reserved, A13 by SD-263) |
| Manual §13.5, heading and second paragraph | "Under C75-A" removed: required on every new `ssds-rules/4` result, an empty inventory included | SD-261 |
| Manual §13.5, third paragraph | "Under C75-A" removed from the request-wide refusal's reach | SD-261 |
| Manual §13.5, review route | "Under C76-A" removed; review and human routes named as the only ways a gap's effect is lowered or cleared | SD-262 (option A) |
| Manual §13.5, currency paragraph | the §8.3 step 6 departure is recorded as accepted by SD-262, not "proposed explicitly"; "required review (or answer)" | SD-262 |
| Manual §13.5, conflicts | "or, if selected, C's eligible human answer" becomes the human route | SD-262 (option C) |
| Manual §13.5, waiting paragraph | "C76-A's cost" and "only eligible review under A" restated with the human route as the supplement for an answered-review strand | SD-262 (A with C) |
| Manual §13.5, human route | the former "C76-C alternative wording (only if selected)" section becomes part of §13.5. Its rule is unchanged; only these wordings changed: "In addition to the review route", "defined in catalogue §13.5" and "the review route's resolutions", and its "not an unqualified owner exemption" sentence moved in | SD-262 (option C) |
| Former C76-C preamble | its "C supplements A with an existing human-attention route for disputed or stranded entries" is dropped, with the rest of the preamble. "For disputed or stranded entries" is not carried into §13.5: the operative rule already had no such restriction, and SD-262 states none, so nothing widens | SD-262 (option C) |
| Manual §13.5, third paragraph; §27.2 declaration | "empty" becomes "an untyped empty value" (wording only, distinct from the typed empty inventory SD-261 admits); the §27.2 paragraph states that the unanswered-versus-schema-refusal boundary is fixed today only by the model's `slot_shape` and is owed to 7b-0 detailing | SD-261 (no rule added) |
| Companion texts | Manual §13.6's appended sentence and catalogue §16.6's same-text replacements drafted, proposed ([companion texts](#companion-texts)); the placement of the exact missing-class term in catalogue §16.6 is proposed for the review | SD-261, SD-262 |
| Catalogue content contract | "for C" becomes "for the human route"; "if C is selected, `replaces` becomes a tagged union" stated as the rule; C's cost note kept | SD-262 (option C) |
| Catalogue §13.5 opening paragraph (review C2-B1) | the exception appended to the paragraph: on a new `/4` result `missing_records` holds only the typed inventory; the general `NONE`/narrative alternatives and a typed `NONE` reason do not satisfy it (unanswered, `INCOMPLETE`, every passing judgment and principal decision in the request refused); earlier-schema results keep their recorded reading; other slots keep the alternatives. Composition checked across every text this draft changes: the only other all-slots alternative is Manual §13.5's opening sentence, already excepted by the appended Manual text; Manual §§13.6, 16.6 and catalogue §16.6 carry none | SD-261 (no rule added) |
| Catalogue §13.5 row, grammar and rules | trigger cites SD-261; `replaces: unique [ResolutionRef]` with the two-identity tagged union; the `HUMAN_DECISION` supplies human-route provenance; sufficiency judged by review or human; S3 joins human resolutions to their answer | SD-261; SD-262 (option C) |
| Coverage witness and witness kinds | "For C75-A" and "C76 separately controls" replaced by the SDs | SD-261; SD-262 |
| Manual §16.6 item 1 | "eligible human adjudicator under selected C" becomes human-route adjudicators | SD-262 |
| Manual §16.6 Rules and the separate term | "Under C75-A" and "a proposed extension" replaced by SD-261 | SD-261 |
| Consequential choices, Before build, §27.2 | choices recorded as decided; `/4` placement cited to SD-261 (built inside 7b-0 stays a reading of SD-259); "answer C75/C76" removed; the human route added to 7b-0's frozen routes and the end-to-end demonstration | SD-261, SD-262 |

**Options not chosen** (kept only as history and as wrong readings in the model):
- **C75 B:** the slot is required only on tasks under the `null_envelope` trigger, with unknown coverage shown but no refusal.
  The model's wrong reading is `c75_b_trigger_only`.
- **C76 B:** the asserting lineage may correct its own entry. The model's wrong reading is `self_relief`.
- **C76 A without C:** review-only relief. The model's wrong reading is `review_only_a`.

The round's options tables and stakeholder digest keep the original text.

**Model in the decided form.** `models/missing_records_gl.py` drops Repair 1's `option_c_enabled` selection toggle,
so the human route is part of the decided reading. It adds SD-261's result-only check (`result_status`) and the
three not-chosen readings, plus `retroactive_incomplete`, a wrong reading of SD-261's old-record rule. In
`models/cases_gl_missing_records.py`, `human_c_not_selected` is removed. `review_only_a` now refutes
`human_c_stranded_review` and `human_c_reconciles_conflict`, and `c75_b_trigger_only` refutes
`no_witness_is_unknown`, `new_outside_report` and `prior_gate_needs_examination`. Seven `result_*` cases are added.
Run from `qualification/ssds80/models` with the runner's S5 rule restricted to this module:

```text
/tmp/claude-1000/ssds-runtime-20261115/bin/python -B -c "import cases_gl_missing_records as m; C=m.CASES; bad=[(c.name,r) for c in C for r,f in c.compute.items() if (f()!=c.expected)!=(r in c.refutes)]+[(c.name,r) for c in C for r in c.refutes if r not in c.compute]; R=sorted({r for c in C for r in c.refutes}); print(len(C),'cases,',sum(len(c.compute) for c in C),'evaluations,',len(R),'wrong readings:',' '.join(R)); print('failures',bad); print('OK' if not bad else 'FAILED')"
```

The C2-B1 repair adds `request_outcome` (only the §8.3 step 7 refusal of a request's passing judgments, nothing else
of admission), the wrong reading `all_slots_narrative` (catalogue §13.5's general alternatives left applying to this
slot) and three `request_review_*` cases: the review's discriminator (a new `/4` review return with
`missing_records = {ref: ...}` and a co-submitted passing REVIEW is `INCOMPLETE`, the passing judgment refused), its
`NONE`-reason sibling, and the typed-empty control, whose REVIEW this check does not refuse.

Result: 140 cases (Repair 1 had 131; the decided form before C2-B1 had 137), 182 evaluations, 19 wrong readings
(Repair 1 had 15) and 42 case/reading refutation pairs, no failures, `OK`. Every
case is still under the `proposed` reading, because A14 is not accepted. The full `run_models.py` was not run. As
before, this is a bounded thought experiment, not a production oracle or a qualification of a real owner.

**Not settled by SD-261 or SD-262; left as questions, not decided here:**
1. **Who the "stakeholder" is on the human route.** SD-262 says "the policy-authorized owner or the stakeholder". Repair 1, whose option SD-262
   chose, says "policy-authorized authenticated human owner/stakeholder", and the text keeps that wording: policy
   authorizes both. Whether the stakeholder needs no separate policy authorization is for the review or the
   stakeholder to say. *Settled by SD-272 (record item 146): policy authorizes both; acting without a policy entry
   would be a separate decision.*
2. **Companion texts, now drafted.** The verbatim companion texts for Manual §13.6 and catalogue §16.6 are drafted,
   proposed, in [companion texts](#companion-texts). Left to the review: whether
   the Manual also carries the exact missing-class term, and whether catalogue §13.6's table needs a mirror of the
   Manual §13.6 sentence, given that the catalogue §13.5 row's trigger already names every new `/4` result. The
   register rows of S-38 are proposed deltas, to be settled and Reviewed under §5.6. *As applied (SD-272), following
   the Codex review of `e483526d`, which found neither needs duplicating provided the normative prose stays
   equivalent: the exact missing-class term is in
   catalogue §16.6 only, and catalogue §13.6 has no mirror. Also as applied (independent check of `a49431af`, N3): the instruction sentence
   "Concrete digest/target encodings reuse existing schema primitives; the model uses symbolic ids, not production
   encodings" is a drafting note and is not applied (its first half is carried by "using existing target
   primitives"); the content contract's "`ResolutionRef` below" reads "above" after its move; `GapRef` is still
   not defined by that name, and the applied text keeps its "proposed" and "this draft" wording verbatim, both
   owed to 7b-0 detailing or a later erratum, with no change of meaning.*
3. **Detailing and later decisions.** The exact `/4` wire schema, the reason codes and the content-ref transport and
   question/answer join (SD-211) are 7b-0 detailing, as is the boundary between an unanswered value and a malformed
   typed shape (see the §27.2 paragraph). Any automatic no-strand guarantee needs its own §10.2 decision.

**Review:** the Codex recheck of the C2-B1 repair (the catalogue §13.5 exception, its composition check and the
`request_review_*` cases) against SD-261 and the Codex review of `e483526d` passed at `f59e644a`
([DOCS218-RECHECK-F59E644A-52D062F8-CODEX.md](DOCS218-RECHECK-F59E644A-52D062F8-CODEX.md)). Still owed: the
stakeholder's acceptance as A14, before 7b-0's slice 2 is detailed against it.
