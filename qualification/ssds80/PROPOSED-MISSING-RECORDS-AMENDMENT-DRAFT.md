# Proposed missing-records amendment — SD-255, Stage S batch 13

**PROPOSED, not accepted or build authority.** Governing SSDP 7.2.1; base
`bc9b8dc7bd5294b85c206548ccb34e684025a326`. Codex, GPT-family AI designer, requested as
`gpt-6-astra`; this runtime supplies no independent exact-model attestation. No independent
Review is claimed. The planned Claude cross-family check and stakeholder batch decision remain owed.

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
> schema refusal. Earlier schema records are not re-adjudicated.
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
> independent of the original gap asserter. Existing policy qualifications and R3 floors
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
> §16.6 restriction is proposed explicitly and does not make `TASK_RESULT` never-lost or a
> §5.10 adverse judgment. Gaps in refused results have no such ledger effect: their
> independent never-lost report is retained when valid, and requires classification later.
>
> Two incompatible effective dispositions are a conflict, not a latest-record winner.
> A successor disposition must explicitly name the prior disposition(s) it replaces and
> address the original gap for the same exact target; every named predecessor is strictly
> earlier. Only effective successors suppress predecessors. Different targets never
> replace each other. Conflicting tips keep the gap unresolved until a qualified review
> explicitly reconciles all conflicting tips. No omitted root is cleared by a batch answer.
>
> Ordinary review admission and answering rules still govern. A closed `REVIEW(s,r)`
> is not made ready again by inserting a resolution slot. Use an actually issuable initial
> review, authorized supersession or revalidation under its existing owner; a random fresh
> task with the same target is not a route. If none exists, this design deliberately waits
> rather than adding another `REREVIEW` variant. This limitation is part of C76-A's cost.
> No eligible review route means visible waiting on the qualified independent reviewer;
> the principal uses the existing review/plan and human-attention routes to arrange one,
> or seeks a scope/authority amendment. No automatic gate-preparation task kind, new
> disagreement registry, policy language or silent bypass is introduced. Automatic
> scheduling of a new review obligation is not claimed by this amendment.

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
sufficiency of the recovered object. The qualified review judges that sufficiency.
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
   carry population: retained gap roots and unclassified reports there require explicit
   applicability screening, not silent transfer or deletion. No text-similarity search.
4. Include reports and observations encountered above even without a `TASK_RESULT`:
   cancelled/failed tasks, human reports, imported evidence, runner output and historical
   records are not exempt from inventory because their producers lack slots. Include the
   results of the gate-preparation/review tasks whose obligation targets `T`.

Take a set union and a visited-set closure, never an unbounded recursive path enumeration.
Do not traverse reverse references to unrelated consumers. A bare gate decision and its
core are displayed under §16.6's earlier-decision section but are excluded as classification
coverage producers: a decision cannot attest that its own pre-decision core was complete.
Mechanically include all deterministically linked records, not just successful/current
results. Redaction/loss/unreadable sources are displayed as unavailable, with unknown
coverage. Unrecorded or unlinked outside history remains a declared semantic search limit.

For C75-A a **coverage witness** is a current, acting, conformant typed result at `T` with
`coverage.state = COMPLETE`. The union of its `examined` refs must cover `P(H,T)`, apart
from the witness results themselves; the typed entries in those witness results are read
in full and cannot escape the inventory. Sources in the carry population additionally
need a target-local disposition of their gap roots, or classification of unclassified
source records, in that witness chain. Multiple witnesses may jointly cover the population;
none may omit a live root by claiming a different search boundary. Completeness of the
finite enumeration is mechanically checked; the truth of an author's declaration that
it examined it is reviewable, not machine-proved.

The responsible existing investigation/review or gate-preparation task examines these
sources, adds explicit gap entries when needed, and records its examined ids. A raw report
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
> dispositions and their reviewers, continuation authority and applicability. Show separately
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
and reviewed design-before-build direction. SD-259 binds `/4` activation. No inferred default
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
Apply §3.6/§27.2 schema migration rules under SD-259's fixture `/4` system, not a new `/5`
and not a reinterpretation of earlier systems. Exact wire schema number is 7b-0 detailing,
not guessed here. F1 rejects TASK_RESULT and GATE_DECISION on the real ledger before salvage;
this work performs no migration and opens no producer. Existing SD-257 continuation and
L10 unexecuted positive-gate disclosures remain independent of this draft.

The design models are bounded executable thought experiments, not production schema,
Admission, review eligibility, discovery completeness, human adequacy or G3 qualification.
Any needed new task/authority route not expressible in the existing contract and review
owners must return to Stage S rather than be invented by the builder. Required real-owner
checks remain unexecuted until the later authorized build.
