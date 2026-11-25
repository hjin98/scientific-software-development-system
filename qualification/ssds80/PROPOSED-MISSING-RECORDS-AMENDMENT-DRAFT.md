# Proposed missing-records amendment — SD-255, Stage S batch 13

**PROPOSED, not accepted or build authority.** Governing SSDP 7.2.1; base
`bc9b8dc7bd5294b85c206548ccb34e684025a326`. Codex, GPT-family AI designer, requested as
`gpt-6-astra`; this runtime supplies no independent exact-model attestation. No independent
Review is claimed. The Claude check of `25546748` was NO-PASS. This Repair 1 awaits the same reviewer's recheck and the stakeholder batch decision.

**SC-GP-R1 remains open.** SD-255 chose a typed result slot and commissioned this design;
it did not settle the new population, relaxation or coverage rules below. C75 and C76 in
[batch 13](GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md#batch-13) select those rules. This file is the
single detailed proposed owner; the round carries the questions, register deltas and tests.
A12 is already SD-161/C13(a)'s adoption-at-integration amendment (GL §4.4/L4d); this file
uses its content name and assigns no amendment or SD number.

## Proposed Manual §13.5 text

Retain the existing paragraph and vocabulary, adding `missing_records`. Append:

> **Missing realized records (SD-255; proposed).** `missing_records` is a typed inventory
> of assertions about missing realized records, their examined population and explicit
> dispositions. It is not a finding materiality, a judgment outcome, an evidence assessment,
> an override, or an assertion that all possible omissions have been discovered. The task's
> authenticated result author supplies it at the end of the task; machinery fills provenance
> from the task binding and admitted record and never classifies narrative text.
>
> Under C75-A it is required on every new `TASK_RESULT`, including blocked, partial,
> inconclusive, records-only, reviewer, principal and revalidation returns. The typed empty
> inventory says only that no gap was identified in the declared examined population.
> Partial and unknown coverage are valid disclosures, never empty complete coverage. This
> requirement also augments each §13.6 system contract; it does not depend on `scientific`
> or a task admitting that it prepared gate evidence. It creates no second result for a task.
>
> For this slot the general §13.5 narrative-reference and `NONE` alternatives do not satisfy
> the typed obligation. Absent, null, empty, `NONE` and narrative-only values remain readable
> as unanswered disclosures and are `INCOMPLETE` where required, following §8.3 step 7;
> they are never synthesized into an empty inventory. Unknown field/enum/type remains a
> schema refusal. Earlier schema records are not re-adjudicated. A required unanswered
> slot makes the result non-clean: §8.3 step 7 refuses every passing judgment and principal
> decision in the request. Under C75-A this reaches every task on the activated `/4`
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
> Under C76-A, an explicit disposition in a later review task result can recover, reclassify
> or declare a gap inapplicable to a specified judgment. It has effect only with that task's
> eligible independent passing `REVIEW`, at `T`, on the exact affected subject triple,
> addressing the named assertions and disposition evidence. Its actor must also be
> independent of the original gap asserter by §5.10 (f): positively attested fresh, disjoint
> agent lineage, or an authenticated non-author human (with a valid non-authorship
> attestation where required). A different execution id alone is insufficient; unknown
> authorship is not disjointness. Apply this relation both to the subject authors and the
> assertion author; no failing-assessment owner exception is imported. Existing policy qualifications and R3 floors
> apply; a principal, peer implementer, gate `adequacy`, acknowledgement or later empty
> result cannot discharge the gap. This is a new, narrowly scoped disposition permission
> for these assertions, not an extension of the four objection-ending routes in §5.10.
>
> Disposition and assertion records remain inspectable after an iteration, rebase,
> supersession, challenge, loss, revision or withdrawal. Affirmative absence claims and
> dispositions count only while their source and required review are current at `T` and
> acting in the evaluated state. Loss of their permissive force restores the unresolved
> assertion. Retained gap assertions remain disclosure inputs by admitted existence,
> even if their source result loses currency or its frame never integrates; this conservative
> §16.6 restriction deliberately departs from ordinary support-tier currency in §8.3
> step 6. It is proposed explicitly and does not make `TASK_RESULT` never-lost or a
> §5.10 adverse judgment. Gaps in refused results have no such ledger effect: their
> independent never-lost report is retained when valid, and requires classification later.
>
> Two incompatible effective dispositions are a conflict, not a latest-record winner.
> A successor disposition must explicitly name the prior disposition(s) it replaces and
> address the original gap for the same exact target; every named predecessor is strictly
> earlier. Only effective successors suppress predecessors. Different targets never
> replace each other. Conflicting tips keep the gap unresolved until a qualified review (or, if selected,
> C's eligible human answer) explicitly reconciles all conflicting tips. No omitted root is cleared by a batch answer.
>
> Ordinary review admission and answering rules still govern. A closed `REVIEW(s,r)`
> is not made ready again by inserting a resolution slot. Use an actually issuable initial
> review, authorized supersession or revalidation under its existing owner; a random fresh
> task with the same target is not a route. If none exists, this design deliberately waits
> rather than adding another `REREVIEW` variant. This limitation is part of C76-A's cost.
> A late BLOCKER or MATERIAL_UNCERTAINTY after an answered review, with no authorized
> supersession/revalidation route, leaves that revision's GATE undischargeable: QUALIFIED
> supports at most `P`, and GATE never discharges provisionally. Any result author, including
> an implementer or principal, can raise the gap; only eligible review can relax it under A.
> Relief then needs a new revision or an admissible route. No eligible review route means visible waiting on the qualified independent reviewer;
> the principal uses the existing review/plan and human-attention routes to arrange one,
> or seeks a scope/authority amendment. No automatic gate-preparation task kind, new
> disagreement registry, policy language or silent bypass is introduced. Automatic
> scheduling of a new review obligation is not claimed by this amendment.

## C76-C alternative Manual §13.5 wording (only if selected)

C supplements A with an existing human-attention route for disputed or stranded entries;
it is not an unqualified owner exemption or a new gate type. Add the following to the
Manual only if C is selected; otherwise A's review-only rule above governs:

> An authenticated human whom policy authorizes as the domain's owner or stakeholder may
> adjudicate named missing-record entries through an existing `HUMAN_ATTENTION` obligation
> raised by a `HUMAN_QUESTION`. The question identifies the exact target and entries needing
> resolution. A `HUMAN_DECISION` with outcome `ANSWER` on that obligation carries, through
> its existing `content_ref`, the typed disposition content defined below. Acknowledgement,
> generic prose, REDIRECT, a risk override or gate adequacy never clears a gap.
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
> the same as A's resolutions. Every incompatible tip must be explicitly reconciled; an
> owner label never wins by itself. No answer here ends a separate objection, repairs missing
> required evidence, changes the gate holder's independence rules, or guarantees gate discharge.

**Proposed catalogue content contract for C.** The existing HUMAN_DECISION `content_ref`
points to a retained closed object:

```text
{kind: MISSING_RECORD_DISPOSITION, version: 1, target: Target,
 resolutions: nonempty [Resolution]}
```

Each Resolution has the grammar in the following catalogue section, an id unique in this answer, and the same exact
`target` as the object and the human question. The accepted question/answer binding must
name the gap roots being adjudicated; it is not recovered from narrative text. Human
resolutions are identified by `(HUMAN_DECISION id, local id)`; if C is selected, `replaces`
becomes a tagged union of earlier task-result and human-answer resolution identities, still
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

C costs another human decision, typed content handling and qualifications at real owners.
It can relieve an answered-review strand if an eligible human exists; it is not a no-strand
guarantee. Cases in this repair exercise the proposed effect and refusals, with human
eligibility and exact content/attention bindings supplied as symbolic fixture facts.

## Proposed catalogue §13.5 text

Add the row and the following closed semantic form. Concrete digest/target encodings reuse
existing schema primitives; the model uses symbolic ids, not production encodings.

| Slot | Content | Triggered by |
|---|---|---|
| `missing_records` | coverage, immutable classified assertions and scoped dispositions, in the form below | every new `TASK_RESULT` on the activated schema (C75-A), irrespective of outcome or scientific flag |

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
  replaces: unique [(strictly earlier TASK_RESULT id, resolution id)]
}
```

All object fields above are required except `Resolution.class`, required exactly for
`RECLASSIFY`; unknown keys are rejected. Ids are unique within their respective list;
source refs and targets are canonical tagged unions using existing target primitives.
The surrounding result supplies author, role, task, binding, frame and ledger position.
A content ref is retained content, never executable instructions. `coverage.basis` names
the semantic search boundary and materiality rationale, not a schema version or a proof.
`COMPLETE` requires empty `unexamined`; `PARTIAL`/`UNKNOWN` require a nonempty stated gap.
An empty examined population is legitimate only as a bounded assertion of no applicable
sources; it cannot satisfy a nonempty mechanically derived gate population.

`RECOVERED` must cite admitted availability/realization or other retained evidence that
locates the recovered artifact; a URI or digest alone is not recovery. Admission checks
reference shape, existence, authorization and target compatibility, not the scientific
sufficiency of the recovered object. The qualified review (or eligible human under C, if selected) judges that sufficiency.
`NOT_APPLICABLE` is target-local and requires its reason; it never deletes the historical
gap. `RECLASSIFY` replaces the class for that target only and retains the original class
and asserter in history. A new independent gap about the same artifact remains a distinct
root; content equality, labels and matching paths never merge roots or clear them.
A resolution may carry an old root to a new exact triple by `RECLASSIFY`, or judge it
`NOT_APPLICABLE` there, but does not alter its status at the old target.

Admission accepts only structurally sound references (strictly earlier, no self/future or
cross-root replacement); schema acceptance does not make a resolution effective. The
S3 projection joins each resolving result to its own task's passing subject-triple review,
whose target is `Resolution.target`; all §5.10 independence/currency rules still apply,
plus independence from the gap asserter. A result with no such review is a visible proposed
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

For C75-A a **coverage witness** is a current, acting, conformant typed result at `T` with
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
to relax a gap: C76 separately controls that effect. A raw report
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
> dispositions and their reviewers (or eligible human adjudicator under selected C),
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
> Under C75-A it **also** refuses UNQUALIFIED ACCEPT when classification coverage of the
> enumerated population is unknown/incomplete, including unresolved carry applicability.
> This last refusal is a proposed extension, not a reading that changes the five classes.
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

Unknown coverage is a separate C75-A term; it is not a sixth gap class. Classification of
required evidence as non-material cannot suppress the separate required-evidence term.
Resolution is scoped to the gap, not to its separate findings, objections or assessments.
The same deterministic projection supplies rendering and Admission's recomputation. An
omitted entry, changed population, substituted target or edited core cannot pass by hashing
an author-supplied list. A stale retained showing is not silently updated behind the human's
signature: regenerate/show the changed core and obtain a fresh decision. Historical decisions
retain their historical core and meaning; later gaps affect a new decision, never rewrite
admission history or automatically revoke an older judgment. Existing support/veto rules
can independently change what that older judgment supports.

## Consequential choices and acceptance boundary

C75-A and C76-A are agent-recommended, unaccepted choices; SD-255 binds only the typed source
and reviewed design-before-build direction. Placing this slot on `/4` is our reading of
SD-259: that decision names the gate producer and SD-258 repair, and the slot is built
inside 7b-0. It is not an independent literal slot-version decision. No inferred default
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

Before build: answer C75/C76; obtain the independent cross-family check; accept and apply
this Manual amendment and its companion catalogue §16.6 / §13.6 routes; settle and Review
register rows under §5.6; freeze 7b-0's actual schema, reason codes, policy-qualified review
route, population query, retained-core form, witness enumeration and real-owner cases.
The builder must demonstrate an admitted end-to-end resolution, including an already
answered review target, or disclose that member as waiting: it cannot substitute a boolean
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
under C75-A's result-only check, not a schema-`REJECT`. Malformed supplied typed shapes,
unknown members/enums and unreadable schemas retain their ordinary schema refusals.
All unchanged kinds/fields remain `READ` under their existing bound-system meaning.
C's optional content contracts use existing content-reference fields; no additional record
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
