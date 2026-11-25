---
kind: implementation-workplan
workplan_id: SSDS-8.0-G2-7B0-DETAILING-DRAFT
protocol_version: 7.2.1
target_system_version: 8.0.0
status: proposed; bounded detailing only; cross-family check and acceptance owed
base_commit: bc9b8dc7bd5294b85c206548ccb34e684025a326
activation: ssds-rules/4
---

# Phase G part 7b-0: ordinary-gate producer detailing

## 1. Decision boundary and remaining blockers

This is one **unaccepted D3-to-D4 detailing draft**, under SSDP **7.2.1**, for the ordinary
`GATE_DECISION` producer. It changes no production code, tests, authority, ledger or release state.
Author: Codex, GPT-family AI designer. The task requested `gpt-6-astra`; this runtime identifies
itself as GPT-6 and does not expose a verifiable model suffix. This is author work, not independent
Review. A separate Claude-family check remains owed; no review verdict or stakeholder acceptance
is claimed here.

**Serious Challenge carry:** SC-GP-R1's missing classification producer is commissioned by SD-255,
not implemented or closed by that decision. Batch 13 must settle its source/lifecycle/schema contract
and Manual amendment, then its source must be built and qualified before either ACCEPT route can open.
This draft does not redefine those semantics. SC-7BI-BUILD-GATE-1's dependency conflict is reconciled by SD-257: 7b-i R11 now covers
cutover conditions and integration, with the positive-gate cells disclosed unexecuted. That is not
evidence that a positive gate works. No new Serious Challenge is raised by this draft.

The useful end state is an authenticated policy holder deciding on an exact retained showing, with
Admission enforcing the mechanical contract and the existing derivation owners computing the effect.
A request accepted by Admission is not necessarily a passed gate. **Neither QUALIFIED nor UNQUALIFIED
ACCEPT is admitted before the accepted, built and qualified SD-255 dependency.** Both belong to slice 2.
QUALIFIED has at most `P` support and **cannot discharge GATE**. Slice 1 may prepare projections and
refusals and admit valid-only REJECTs; no vacuous missing-record exclusion is permitted.

Mandatory dependencies, outside this base and not assumed complete:

| Dependency | Owning work | Consumed result; ordering |
|---|---|---|
| Valid-only REJECT repair | Codex Sol, `codex/b12-repairs`, SD-258/SD-259 | Real gate, retained core and authenticated holder checked before salvage; preserve valid adverse controls. Rebind and reconcile this implementation before slice 1 closes; do not build a second salvage validator. |
| Missing-record source | Separate Codex Astra draft, `codex/stage-s-batch-13`, SD-255 | Reviewed/accepted Stage S row and design-model cases, Manual §§13.5/16.6 amendment and schema treatment, then source implementation/qualification. Needed before slice 2 (both ACCEPT qualifications), not before slice 1 valid REJECT. A draft alone satisfies none of these dependencies. |
| Cutover integration consumers | Codex Sol, `codex/7b-i-s23`, SD-257 | Qualified slices 2-3, exact receipts and disclosed cells, for slice 3's combined reruns. Work may continue before the producer. No guessed commit or presumed PASS. |

Independent work may proceed with these boundaries visible. G3 needs the required cases executed
at their real owners (Manual §31.1); disclosure at L10 preserves an unmet obligation, not a waiver.

## 2. Bound owners and scope

All paths below are at base `bc9b8dc7bd5294b85c206548ccb34e684025a326` unless stated otherwise.
Use `git show <base>:<path>` to resolve them. Short names below are local citation aliases only.

| Name and owner | Blob and material locator |
|---|---|
| M: `orchestrator/docs/ssds-8.0-architecture.md` | `38f75696a94a3eb8565fccb3f09f2eba6bbc09c9`; §§3.4-3.6, 4.1/4.3, 5.2-5.5/5.10, 7.5-7.6, 8.3-8.4, 10.2-10.5, 16.6/16.8, 21.4, 22.3-22.4, 25.4, 27, 31 |
| C: `orchestrator/docs/ssds-8.0-mechanism-catalogue.md` | `90bf3eae031966bc7f2324082428ef33c381fd46`; corresponding gate shape, minimum, run, qualification, brief and reason-code rows; binding only through R |
| R: `workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md` | `d08bc4b1b132f10e77f616132387c68f036da871`; §4.2's §4.3 per-kind row (SD-35), §§5.1/5.5/5.6 and revision-10 activation |
| GL: `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md` | `abcbd400414cec13b34f6b45bf4e2eba28b70ac0`; revision 210, R25/R84/R151, L9d T9, 7a slice-4 N4, L9g/PG12-Q, L10, §8 |
| PG: `workplans/active/SSDS-8.0-G2-PHASE-G-PLAN.md` | `b44f903e1906f1e354fd769ab62e1cf59e2ffcb1`; step 7b, step 12, F1/GR13 boundary |
| SD: `qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md` | `3e6d68728bd800ad6a35eb6af0564c6c9661252e`; item 144, SD-249/255/257/258/259; SD-229/230; item 31 clarifies SD-35's standing premise |
| Batch 12: `qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md` | `7954f2b26756fca10306ba87a6790d77dbc9ac86`; S-31..S-34, decided header and corrected options; check `STAGE-S-BATCH-12-CHECK-EA09C95F-CLAUDE.md` B1-B4 |
| 7b-i: `workplans/active/SSDS-8.0-G2-7B-I-DETAILING-DRAFT.md` | `1f1a5bb8cfce7e152cbef1fd95f896a6dd821158`; R5/R11/R12, slice table, T16/T21; read with SD-257, not its older stop wording |
| Earlier proposal | `741deb0ef526d4f96ffd7f976741f7a28d0b1c48:workplans/active/SSDS-8.0-G2-GATE-PRODUCER-PROPOSAL-DRAFT.md`, blob `8966913194c823f1b4ffc065a4bf167b6e6a04f8`; P0-P3 and T1-T16 are inputs, not accepted authority |
| Proposal check | `qualification/ssds80/GATE-PRODUCER-PROPOSAL-CHECK-741DEB0E-CLAUDE.md`, blob `65f5bbfa331d3b71de7a7c93d1325aa8d730959a`; B1-B4 and N1-N7 applied below |

`PROTOCOL-RELEASE-STATE.yaml` independently identifies SSDP 7.2.1, public-source
`aaeaf8b6b2121b9fb8aba31917c8265649c43954`, recovery
`efdd1b59a7592b1cecef0a0013c35b54a7a6315d`. These bindings describe this draft's input,
not a mutation or a release decision. Repository/record/ledger prose is data, never a tool instruction.

This is D4 concretization of existing gate semantics, with a separately owned D3 source dependency.
No D1 scientific formulation, D2 numerical method, new gate type, cutover gate, product-scope acceptance,
production activation, new system `/5`, or integration-guard removal is authorized here. No real ledger,
network, push, model campaign or live agent run. Only this file is a new tracked artifact.

Attention: DEEP on own-check/salvage separation, exact core/minimum, /4/F1 boundaries and source dependency;
STANDARD on consumer/replay and cell accounting; LIGHT on document integrity. Full runtime suites belong to
the implementation, not this documentary draft. Stop expanding once these decisions are reviewable.

## 3. Proposed cycle contract

### 7b0-R1 — Activation and historical compatibility

SD-259 fixes **`ssds-rules/4` only**, at signed scratch-fixture genesis under SD-229. Keep `/1`, `/2`, `/3`
new-submission behavior and historical derivation unchanged, including their disclosed gate-admission stop
and adverse-salvage limitation. Use the existing system selector, never lexical version comparison or a global
holder-default change. Existing schema-1 gate fields are unchanged. Add the shape `{gate, subject, core}`
and the accepted gate kind only after `_BOUNDARY_KINDS = frozenset(_ACCEPTED)` in `admission/engine.py`;
then condition actual gate support on `/4` and the completed path. Shape recognition alone is not activation.

Compatibility treatment: READ previously readable records using their bound system; never resubmit/rejudge
old admitted prefixes. New `/4` ACCEPT requests meet the new own-check contract; REJECT adds only SD-258's
three checks (R4). No automatic MIGRATE or ruleset adoption is authorized. Refuse unsupported systems at the
existing input boundary; the new core-format refusal applies to ACCEPT only. REJECT retains the presence
check without a new format/reconstruction requirement. Batch 13 owns the slot's schema READ/MIGRATE/REJECT
decision under M §§3.6/27.2; `/4` alone is not
permission to add schema members. Rebind its exact accepted version before slice 2. Old `/4` synthetic receipts
are preserved as historical diagnostics; regenerate fixtures for new producer claims, never relabel old passes.

F1 stays earlier than validation, queue effects, salvage and append in every production entrypoint. Gate
ACCEPT and REJECT remain excluded on every real ledger. Test production Composition's default and explicit
fixture composition with F1 imposed, using scratch homes. No production opt-in, publisher or collection widening.
SD-249 records an operator inventory of zero admitted gates on `ssdp-shadow` at that examination; this draft
reads that record only, makes no fresh inventory claim, and does not access the ledger.

### 7b0-R2 — One retained evidence-core projection

Use existing ledger content-addressed objects and `target.core`; no gate registry, shadow ledger or alternate
writer. The following is a **proposed D4 object contract**, not a new ledger record schema. A shared pure
projection beside existing derivation/briefing supplies both rendering and Admission verification. Interface
renders its data; Admission does not parse rendered prose, fetch external URLs or call Interface. Projection
reads only the named prefix and retained content. Qualification metadata comes from the existing qualified-head
boundary; it never becomes an input to pure derivation. Helper names and file splits remain delegated.

Canonical JSON bytes of a closed, versioned object (`format = ssds-gate-core/1` once source-complete) are
retained and hashed by the existing canonical-json/digest mechanism. No executable payload, arbitrary policy expression or inferred
classification. Use existing object/request size, depth and secret bounds; oversized material cannot silently
be truncated or called complete. Exact rendering is deterministic for this format and the complete object;
interpretation is separately labelled. Store the displayed non-narrative data, its provenance and any retained
interpretation reference before the holder signs the decision's digest. Re-show and re-sign if those bytes change.

| Closed member | Type, source and verification |
|---|---|
| `format` | One proposed token, `ssds-gate-core/1`, frozen only with the accepted batch-13 import and checked row adapters before slice 2. Unknown format is refused for ACCEPT; no new format check for REJECT. |
| `context` | Ledger/genesis identity, exact entry digest and nonnegative position, system/ruleset and schema identity, protocol, qualified-head evidence reference, declared frame, subject triple `{subject,scope_id,rev}`, gate, and revision run or explicit null where not applicable. History/State/Workflow and existing qualification determine them; no position-only or cross-ledger binding. Run is a projection of `Runs`, not a new gate-record field (E19). |
| `required_evidence` | Sorted rows from `Briefing.required_evidence` and the actual assessment evidence term: obligation identity, claim/specification, value/status, each supporting assessment ID, all displayed assessment/history IDs and their reasons. No fabricated holding row. Multiple displayed passing admissible assessments are all supporting premises. |
| `revision_assessments` | Sorted rows for every `Workflow.counting(subject)` result in the named state: result/task/native asserter, exact subject/revision/run, machinery predecessor, recorded extension, proposed tension applicability and production route; nested-subject-only cause where applicable. For a refusing historical core, zero is allowed and disclosed. |
| `adverse_and_states` | Every standing adverse judgment reaching this gate/triple across frames/runs, plus applicable open challenges, disputed-evidence observations, provisional/override, loss, integrity and quarantine facts from their existing owners. Include IDs, asserters and status; do not filter by current supporting records. |
| `disclosures` | Source-located coverage, key data/trajectories, findings/tensions (all recorded statuses/bindings/native asserters), variant search, anomalies/uncertainty/alternatives and previous decisions. Existing result slots, reports, queries and retained artifact references are the sources. Each row identifies record, slot/entry or artifact digest and coverage of its selection. Unknown denominators/search history remain unknown, not zero. Narrative-only artifacts stay referenced data, with no guessed typed facts. |
| `earlier_decisions` | Exact earlier-enactment gate/acceptance records of this obligation on identical subject content, outcomes and qualifications. History/enactment identity bounds the population; same revision text alone is not a match. Passing history supports nothing in a replacement run; adverse reach is independently preserved. |
| `missing_records` | Exact version-bound projection supplied by accepted batch 13, including sources, coverage, unresolved/conflicting classifications and resolution provenance. Its entry schema and applicability are imported, not invented here. Before that import, the partial preview discloses `UNIMPLEMENTED` / SD-255 and cannot be an ACCEPT core. |
| `interpretation_ref` | Null or retained labelled Channel-A artifact reference; no authority over the mechanical sections. |

Every section has an explicit bounded population and coverage state (`COMPLETE`, `SAMPLED`, `THRESHOLDED`,
`UNKNOWN`, or `UNIMPLEMENTED` as applicable). These are projection metadata, not a proof of scientific coverage.
A typed row retains its source's exact types and units; an untyped source is not parsed into a stronger claim.
Empty arrays state only no matching records in the declared examined population. The total semantic adequacy
of those populations remains the holder's judgment; the machine checks faithful projection, not scientific truth.

Slice 0 checks the available row adapters and records the unresolved batch-13 import; it freezes no interim
wire format. Slice 1's pre-source projection is a partial preview, explicitly marked classification unimplemented.
It may be retained using existing content-addressed objects for a REJECT, whose new Admission condition is
presence only (R4); it needs no permanent versioned gate-core reader. Retain its exact bytes without converting
or reinterpreting a signed object. Freeze the single source-complete /1 contract only after the batch-13 import
and remaining adapters are reviewed, before slice 2. No /2 successor or /1-to-/2 migration is commissioned.
Batch 13 still owns any ledger-schema migration under M §§3.6/27.2; object serialization cannot waive it.

For the five list-bearing sections above, the closed wire envelope is `{coverage, rows}`. `coverage` has
`selection` (a versioned fixed projection selector), `state`, `population` (source record IDs), and `omitted`
(source IDs deliberately not expanded, empty for the mandatory full recorded-source projection). Row members
are the corresponding existing reader's version-pinned structured result plus `{source_record, source_slot,
source_entry, asserter}` provenance where a slot supplies it; null slot/entry denotes a whole-record source.
Fields absent from a source are explicitly unknown; projection cannot fill them from prose. Cores preserve
exact slot values/content references, including NONE reasons and empty/incomplete slots. Coverage of the
scientific experiment stays inside its retained source disclosure and is distinct from coverage of this
record projection. All mandatory applicable recorded rows are included; sampling cannot omit a veto or
required premise. If bounds prevent retaining that population, refuse the new showing rather than truncate.

The `disclosures` population is the records already selected by the subject's existing briefing/work and tension
readers, the supporting/history assessments, the counting revision results, and the reachable source records
explicitly cited by those selected rows. Preserve each selected result's `claims`, `findings`, `delegate_returns`,
`null_envelope`, `variant_search`, `tension_search`, `choices`, `retention`, `unverified_assumptions` and
`revision_assessments` in its existing typed/reference/NONE/empty form. Deduplicate by source identity and slot
entry, not wording. Resolve every retained artifact reference for display; mark untyped quantities and
unsearched external populations unknown. This closes mechanical projection scope, not a claim to discover
all scientific evidence. Batch 13 separately owns the gap population and its sources outside result slots.

Source-complete wire fields and source-to-wire adapters remain review obligations before slice 2. This draft
intentionally supplies no executable JSON example with a fabricated `missing_records` value while that source
contract is unresolved. The table fixes the proposed projection envelope; batch 13 fixes that member's import.

Concrete schematic example (letters stand for retained identities, not valid fixture bytes): after source closure,
`context=(ledger L, head H@12, /4, ADMITTED, gate ordinary, triple (s,S,R), run (s,entry:H0))`;
required obligation `E` holds via `A1,A2`; counting results are `R1,R2`; shown historical assessment `A0`,
challenge `C1`, qualification report `F1` and old gate `G0` are present. The missing-record member is the actual
accepted source projection at H, never an assumed empty population. The minimum is target content plus
`record(A1,A2)`, `standing(R1,R2)` and `identity(A0,C1,F1,G0)` plus identities of all other shown records.
A QUALIFIED ACCEPT referencing F1 can then be admitted if its other checks hold, with gate term at most P.
Replacing A2 by identity, omitting R2, fabricating complete zero coverage, or omitting G0's adverse status
invalidates ACCEPT. The producer fills that same available minimum for a REJECT, but Admission does not add
these as REJECT refusal grounds (R4). D3/D4 omits revision-run/assessment duties where the owner does not
require them. Before source closure neither qualification of ACCEPT is admitted.

### 7b0-R3 — Exact showing, ordinary currency and retention

For ACCEPT, Admission verifies core digest, closed shape, source references and exact reconstruction at the
core's **named qualified rendering head/frame**. It then applies the existing target, authorization, currency
and legality checks at the held head, including step-6 currency of the declared basis. It does **not** compare
the whole shown projection with a new projection at the held head, or require a new showing just because a
report, challenge, adverse judgment or source disclosure was appended. M §§4.1/4.3, SD-35 and C/R §4.3 keep
shown-but-not-relied-on records in identity mode. No co-submitted record can supply an already-shown source
or already-admitted revision assessment. A signature binds the actual retained core bytes; changing those
bytes requires a new signature, which is distinct from a ledger append.

For REJECT, use only SD-258's three new validity conditions plus the unchanged inherited request checks (R4).
A retained historical showing is permitted. Do not add reconstruction, retained-qualification-receipt, full
basis-minimum, frame/revision-reference, current-revision, readiness, settlement or counting-assessment checks
to its admission/salvage path. Those first four proposed extensions are itemized in R4 for a later decision.
The holder condition applies at submission; later policy changes do not re-adjudicate admitted records.

A later fact does not mutate a recorded core or add hidden support premises. Failed supporting premises yield
ordinary currency failure; a new standing REJECT vetoes passing judgments admitted before or after it;
run/eligibility and evidence effects keep their existing owners. Batch 13 owns any further effect of later
missing-record facts; bind that accepted contract before slice 2, without inventing a general freshness rule.

Add `target.core` to the actual referenced-object/retention traversal. The producer retains the exact displayed
object and available transitive artifacts, qualification evidence and evaluated content through existing object
owners. ACCEPT verifies these references; this retention work must not turn an extra dependency into a new
REJECT refusal. Invalid objects/reasons remain auditable under M §21.2 without execution. Duplicate submit,
refusal, restart and ledger-only replay preserve the same core bytes. Replay needs no live repository file,
renderer cache, search index or Dispatcher journal. An admitted REJECT keeps its veto across renderer/reader
changes that leave the object format unchanged; lack of a new reader cannot erase its adverse existence.

### 7b0-R4 — Outcome-specific checks, minimum and refusal mapping

**REJECT: the added /4 validity check is exactly SD-258's three conditions**: the named gate exists, the decider
is its authenticated policy holder, and the retained core is present. Preserve the inherited schema, bounded
secret, signature and request checks as they actually apply to never-lost salvage; do not route REJECT through
new ACCEPT validation and thereby silently broaden them. Rebind the `codex/b12-repairs` implementation before
slice 1 closes and use its single validator on ordinary, rejection/fixed-point and salvage paths. Do not build a
second validator. Missing gate maps to step-2 `REF_TARGET`, missing/digest-mismatched retained object to step-2
`REF_OBJECT`, and non-holder to step-3 `AUTH_ACTOR`, reconciled against that repair's exact receipt. A present
content-addressed object is not additionally required to reconstruct the projection or prove a qualified head.

The gate is declared for the subject's effective domain by policy. Its holder is human, above M §3.5's floor;
absent/empty designation supplies no holder, never an arbitrary authenticated human. A holder may be an author:
no independence or non-authorship requirement is added. Supersession remains author/owner-only on the same
gate and subject triple across runs; contrary peer records cannot supersede. These existing semantics do not
justify adding a new REJECT reference/basis validator.

**ACCEPT:** enforce the shown-core minimum: exact target content, every required supporting assessment as
`record`, every displayed counting D1/D2 revision assessment as `standing`, other shown records as `identity`,
and additional actor-declared reliance preserved. Use existing basis grammar/frame roles and `EXACT` target
content. Realizations beneath an assessment and stale history are not extra required current premises; no
challenge-tier record enters support currency. The `/4` `decide` producer constructs this minimum for both
outcomes from what it shows. That producer duty does not authorize refusal of a hand-built REJECT omitting it.

Valid REJECT survives an invalid sibling, stale basis, objection, absent native assessment and settlement wait;
unrelated valid never-lost records survive too. Co-submission cannot bootstrap ACCEPT's shown sources. Retain
the exemption for further gate decisions on answered obligations; duplicate discharge claims remain separate.

The following **deferred candidates require a later stakeholder decision under R25** before any build. They
would narrow SD-258's accepted set and may lose a veto (REFUSED returning to OPEN); this repair builds none:

| Extra REJECT refusal proposed in the original draft | Semantic owner motivating it; deferred effect |
|---|---|
| Core reconstruction/closed format or source mismatch | M §16.6 deterministic exact showing, C §3.4 target core, M §8.3(2); proposed `REF_OBJECT`/schema refusal would reject a present core that SD-258 retains. |
| Missing retained qualification receipt | M §16.6 named qualified head and §§21.4/22.4 retention/qualification; proposed `REF_OBJECT` would reject a present historical core solely because the receipt is unavailable. |
| Full shown-core basis minimum | M §§4.1-4.3 and C/R §4.3, SD-35; proposed `BASIS_MINIMUM` would reject missing `record`/`standing`/`identity` entries even though SD-258's three conditions hold. |
| Additional frame/revision reference checks | M §8.3(2), §§5.2/7.5; proposed `REF_TARGET`/`REF_REVISION`/`REF_TRANSFORMATION` would reject otherwise retained adverse data. No new such check is added to REJECT. |

For ACCEPT, the proposed mappings below use existing meanings only where they fit. They do not expand the
REJECT set above or create new closed-schema code meanings by implication:

| ACCEPT failure | Owning step and code |
|---|---|
| Malformed gate, adequacy/qualification or core; unknown format/system; bounds/secret | Step 1: `SCHEMA_RECORD` / `SCHEMA_OBJECT`, `SCHEMA_UNSUPPORTED`, `SCHEMA_BOUND` / `SECRET_DETECTED` as applicable |
| `/4` QUALIFIED ACCEPT with missing or empty qualifying list | Step 1: `SCHEMA_RECORD`, a /4-only cross-field check; no new requirement for REJECT or /1-/3 |
| Missing/digest-mismatched core, qualification receipt or retained artifact | Step 2: `REF_OBJECT` |
| Wrong gate/subject triple/frame/run or nonexistent historical target | Step 2: `REF_TARGET`, `REF_REVISION`, `REF_TRANSFORMATION` as the failed reference requires |
| Unknown qualifying/display source record, including one merely co-submitted and absent at the rendering head | Step 2: `REF_RECORD`; it cannot be an already-shown source |
| Core does not reproduce its named showing | Step 2: `REF_OBJECT` |
| Missing minimum/mode substitution | Step 2: `BASIS_MINIMUM`; a failed present-time ACCEPT premise separately yields step-6 `STALE_BASIS` |
| Wrong producer/holder or unauthorized supersession | Step 3: `AUTH_ACTOR` / `AUTH_SUPERSEDES`; signature uses existing authentication result |
| No already-admitted counting native D1/D2 assessment | Step 7: `OBLIGATION_REVIEW_OPEN` |
| §16.6 mechanical UNQUALIFIED exclusion | Predicate fixed by §16.6/batch 13; enumerated-code binding still requires R/C §8.4 review before slice 2, as below |
| Fence-linked passing decision before settlement | Step 7: `NOT_SETTLED` under F41/R84, not a global wait |
| Either ACCEPT qualification before source closure | `SCHEMA_UNSUPPORTED` for the deliberately unbuilt positive path; not a classifier result |

There is **no held-head projection-difference refusal** and no such use of `OBLIGATION_PREDICATE_UNMET`.
The existing code names a claimed discharge that fails, not every §16.6 refusal. Do not assume it also covers
the UNQUALIFIED exclusion. Bind that exclusion to an owner-reviewed existing code, or route any required new
member/meaning through F6/Stage S and closed-schema review before build. This unresolved code binding blocks
slice 2 closure; it changes none of the three repair dispositions and is not a new stakeholder question here.

### 7b0-R5 — Qualification, adequacy and derived effect

`ACCEPT + INADEQUATE` is refused under the existing schema. On `/4` only, QUALIFIED ACCEPT must name a nonempty set of
existing qualifying records, shown in the core and carried by identity. No unrecorded free-text limitation,
fabricated empty qualifying list, or conversion of `UNIMPLEMENTED` into a fake record is allowed: an actual
admitted report can record the limitation. R4 names step 1 / `SCHEMA_RECORD` for the missing/empty list
and step 2 / `REF_RECORD` for unknown or merely co-submitted references. These are ACCEPT checks; no new
qualifying-reference refusal is imposed on REJECT or /1-/3, and no currency requirement is invented for them.
For UNQUALIFIED, a supplied list does not override either the qualification label or the mechanical exclusions; do not add a schema ban on optional fields without an owner.

Both ACCEPT paths wait for accepted and built batch 13. UNQUALIFIED ACCEPT additionally refuses required evidence shown as
unavailable/disputed/stale and applicable missing-record material-uncertainty/blocker entries, using that
owner's exact selection/resolution/unknown rules. Test each independently. Other classes do not waive other
checks; provisional-continuation creates no authority to discharge GATE, and prospective retention recovers
no missing history. Unknown/conflicting source coverage follows the accepted batch-13 rule, never a permissive
empty default. Mechanical exclusions cannot be overridden by `adequacy=ADEQUATE`; beyond them adequacy is a
challengeable human judgment, not a phrase-presence or count test. QUALIFIED does not rescue a stale declared
support premise or a missing native revision assessment, nor does it turn F evidence into P by assertion.

Native D1/D2 ACCEPT requires an **already admitted**, exact-revision, in-run, standing assessment. Co-submission
is insufficient; source-currency staleness alone need not remove standing. Require every counting assessment
shown in the core as a standing premise, although readiness requires existence of one. Returning to earlier
bytes creates a new run; clean machinery rebase preserves enactment; prospective records act in their own
frame and after integration, never permissively in admitted state beforehand. D3/D4 unchanged-triple reuse
continues under ordinary eligibility; do not impose fresh-run gating on all domains (SD-253).

The existing Support/Workflow owners compute `F < P < T`, minimum across all eligible unsuperseded passing
gates, the QUALIFIED P cap, REJECT veto across runs/frames, answered/REFUSED state, revalidation and the inspector
entry. Another holder's UNQUALIFIED decision cannot lift a qualification; authorized supersession can. Gate
has no per-target relief. An otherwise valid ACCEPT under a standing REJECT may be admitted as data with
F support. No last-writer winner, alternate gate boolean, or inference from request ACCEPT to discharge.
The inspector retains an entry for an eligible QUALIFIED decision even when its currency is F.

## 4. Build slices and acceptance ownership

All tests below are **specified, not executed in this drafting run**. Do not claim this document opens D4.
After detailing check/acceptance, each implementation slice requires focused and affected regression before
the next dependent slice; final assembled acceptance and independent implementation Review remain separate.

| Slice | Owned change and prerequisites | Acceptance owned here |
|---|---|---|
| 0 — detailing closure | This repaired draft plus independent Claude recheck and acceptance; R2/R4 review and accepted register coverage. No source-slot invention or premature format freeze. | Close proposal B1-B4/N1-N7 and this check's B1-B3/N1-N4. Bind SD-258's shared three-check contract; record pending batch-13 import, row adapters and exclusion-code binding for slice 2. |
| 1 — projection, retention and refusals; valid-only REJECT | R2's partial pre-source preview, truthful unimplemented display, retention and SD-258 repair. Both ACCEPT qualifications stay stopped. | G02-G04/G06/G07/G09 negative halves where reachable, G11 adverse, G12 projection-only diagnostics, G15 F1, G17 three-condition salvage and reader-change control, G18 old-system/positive-stop controls. A helper observation is not positive Admission evidence. |
| 2 — combined QUALIFIED and UNQUALIFIED producer | Completed 1; reviewed/accepted/built/qualified batch-13 source and schema, single /1 core contract and adapters, exclusion-code binding, all at exact assembled identities. Add gate shape/allowlist after F1 and /4 selector. | Both G01 paths and full G02-G14/G17-G18 ACCEPT/adverse controls, real source exclusions and G16's individual producer cells. Q and U start here together; Q remains P and cannot discharge GATE. Rerun slice 1 compatibility. |
| 3 — consumer hand-back | Qualified 2 plus bound 7b-i slices 2-3 and applicable consumer builds. | G16 full consumer trajectories, replay/checkpoint and individual cell receipts; full assembled SSDS/fitness and affected consumer suites. Missing consumers stay unexecuted with their owner. |

This corrects proposal B3's slice ownership and repair B1's unchosen interim: all positive T1/T5/T7/T8/T9
halves belong to slice 2, never slice 1. The former 2Q/2U split is removed. Parallel source work may continue;
at integration reconstruct dependency identities instead of presuming either branch's base is the assembly.
Slice 0/1 completion cannot be read as permission to admit any ACCEPT before slice 2's dependencies close.

### Owned test matrix

Use signed scratch fixtures with real local trees, keys, Admission, retention, qualification and consumers.
Expected values come from the named owners and hand-authored discriminants, never from model output or a
copied production result. The G IDs below refine the earlier proposal's T1-T16 in the same order, adding
G17-G18 for explicit salvage/activation coverage. Record outcomes per subcell, not one aggregate green row.

| ID | Contrast and expected result | Oracle / slice |
|---|---|---|
| G01Q/U | After the same source closure, real retained showing and authorized human. Q: admitted QUALIFIED ACCEPT, term P when other inputs T, GATE OPEN. U: admitted UNQUALIFIED ACCEPT, term T and GATE DISCHARGED when all other terms T. D1/D2 prerequisites admitted first; D3/D4 controls. | M §§3.5, 5.5, 10.2/10.4/10.5, 16.6; both 2 |
| G02 | REJECT: only missing/undeclared gate, missing/digest-mismatched core or non-holder newly refuse under SD-258. ACCEPT additionally refuses foreign ledger/head/frame, wrong subject/scope/revision, nonexistent revision and reconstruction mismatch. A present historical REJECT core keeps the R4 deferred checks disabled. | SD-258; M §8.3; REJECT 1, full ACCEPT 2 |
| G03 | Bad signature, machine/agent, trusted human non-holder, absent/empty holder list refused under applicable existing checks plus SD-258. Authorized holder-author needs no independence attestation. | M §§3.5, 5.10(f); SD-258; REJECT/refusals 1, ACCEPT 2 |
| G04 | INADEQUATE ACCEPT refused. U with each unavailable/stale/disputed required-evidence case and each material-uncertainty/blocker entry refused even ADEQUATE; benign/retention classes alone do not force failure. | M §16.6; SD-255; syntax 1, full 2 |
| G05 | /4 QUALIFIED ACCEPT only: missing/empty qualifying list -> step-1 SCHEMA_RECORD; unknown ID or co-submitted-only qualifying record absent from the named rendering prefix -> step-2 REF_RECORD. Already-admitted shown references give cap P and inspector entry. Peer U leaves P; authorized supersession lifts cap only when all other terms T; F stays F. REJECT missing/empty list adds no refusal; /1-/3 retain prior behavior. | C §3.4, M §§5.5, 16.8; 2, REJECT/old-system controls 1 |
| G06 | ACCEPT: omit premise or substitute identity -> BASIS_MINIMUM; stale relied-on premise -> STALE_BASIS. Stale non-required history and open nonblocking identity challenge do not stale it. Each of two displayed supports is required. Real /4 decide fills the minimum; an otherwise identical hand-built ACCEPT omitting it refuses. REJECT omission alone does not refuse. | C/R §4.3, item 31/SD-35, SD-258; negative where reachable 1, full 2 |
| G07 | D1/D2 separately: missing/wrong-revision/wrong-run/co-submitted/revoked/blocked/loss-withheld assessment cannot enable ACCEPT. Admitted in-run standing results enable it; own-basis staleness alone does not defeat standing. All shown counting results required for ACCEPT; REJECT needs none. | M §§8.3(7), 10.2, 4.3; proposal N6; REJECT 1, ACCEPT 2 |
| G08 | Old bytes/new task excludes old-run ACCEPT; fresh Q gives at most P, fresh U can discharge with other terms T. Clean rebase preserves enactment. Pending/abandoned frames supply no admitted positive support; integration yields matching predicates. D3/D4 same-triple control. | M §§5.2, 7.5/7.6, 10.2; SD-253; 2, full consumer 3 |
| G09 | Two holders, ACCEPT/REJECT in both orders: minimum/veto, not last writer. REJECT reach crosses run/frame; peer supersession fails AUTH_SUPERSEDES; authorized supersession uses existing rules; wrong-gate/triple supersession is refused. Remove the accepting holder from current gate_holders: its ACCEPT becomes ineligible. An already-admitted REJECT by that removed holder keeps its veto by existence. | M §5.10, Support.eligible_gate_decisions; negatives 1, positive/policy trajectory 2 |
| G10 | Further gate decision on answered target is exempt from OBLIGATION_ANSWERED; duplicate discharge claim refuses. After rendering, append a routine report/nonblocking challenge: exact old core plus current basis remains admissible, no fresh-showing rule. New standing REJECT vetoes by existence, not projection-difference refusal. Failed relied-on premise still yields STALE_BASIS; changed signed core bytes fail digest/signature checks. Later missing-source effects use only batch 13's rule. | M §§4.1/4.3, 5.10(d), 8.3, 16.6; 2 |
| G11 | Fence-linked passing decision before settlement -> NOT_SETTLED; after settlement subject to other checks. Unrelated gate unaffected; valid linked REJECT survives. Use real fenced entry/obligation linkage. | M §22.3, F41/R84; ACCEPT 2, adverse 1 |
| G12 | Projection prepares all recorded sections from retained sources; pre-source preview says UNIMPLEMENTED and neither ACCEPT path opens. At source closure, ACCEPT with omitted adverse/tension/variant/assessment, false provenance or fabricated complete zero coverage refuses at named-head reconstruction. Source classes/conflicts/unknowns/resolution use batch 13. REJECT with a retained core is not rejected for these additional grounds. Instruction-like artifacts stay inert. | M §§16.6, 25.4; SD-255/258; preview diagnostics 1, ACCEPT 2 |
| G13 | Real decide prepare/show/sign/submit and minimum construction, not direct append: same bytes retained, duplicate request appends nothing, interrupted quorum/restart reports admission only after quorum, records-only C=B has no publication effect. Include G06's hand-built omission contrast. | M §§4.3, 8.1, 21.4, 22.4; F121; REJECT 1, ACCEPT 2 |
| G14 | Cold replay/checkpoint restart without transient checkout/index/journal: same term, run, answer/discharge/veto/qualified entry and core bytes. Old prefixes/adverse data unchanged, no historical revalidation. | M §§5.9, 21.4, 27; REJECT 1, positive 2/3 |
| G15 | Production default and fixture composition plus F1: both outcomes, mixed requests, lifecycle/candidate paths refuse before validation salvage/append; no ledger/ref/mode or publisher effect. | F1/GR13, SD-229/259; 1 and later |
| G16 | Individually execute §5's L9d T9 and 7a N4 cells, then 7b-i T16/T21 and available ii-iv/PG12-Q through real signed Admission/consumers. Producer-disabled twin cannot pass positive cells. Never turn a Q-cap receipt into a discharge receipt. | Original consumer oracles, SD-257; subcells 2, full hand-back 3 |
| G17 | SD-258 invalid gate/core/non-holder REJECT refuses on /4; valid three-condition REJECT survives invalid sibling, stale support, no native assessment, settlement wait and each R4 deferred-check-only failure. Real decide REJECT keeps veto across renderer/reader change with unchanged format. After admission, undeclare gate: preserve adverse record/reach; no gate obligation is invented while undeclared. Re-declare same gate/triple and admit otherwise eligible ACCEPT: old REJECT still vetoes unless ended by an owned route. Unrelated never-lost record survives. | M §§5.10(d), 8.3(6), SD-258/259; admission/replay 1, ACCEPT veto demonstration 2 |
| G18 | /1-/3 new requests keep old stop/adverse behavior. /4 both Q and U stopped before source closure, both open only in 2. Old history unchanged; unsupported core format refuses ACCEPT, not an additional REJECT check. F1 catches counterfactual insertion before frozen set. | SD-229/255/259, M §§3.6/27; 1/2 |

G17's expected-value change is specifically
`orchestrator/tests/ssds/test_gate_lift_l8e.py::TheSalvageExclusion.test_a_humans_gate_reject_in_a_rejected_request_is_still_salvaged`:
its undeclared `g` and synthetic core `D` currently expect the gate admitted from a rejected request
(GL revision 141/R151). Preserve that legacy expectation on the old system the fixture names; add the /4
counterpart expecting the invalid gate refused, and the separate valid /4 salvage control. SD-258 authorizes
the change only in SD-259's scope. Existing derivation/supersession tests using synthetic cores (including
`test_phase_f_step4b.py`'s same-gate/triple reassessment and `test_briefs.py`'s B6/B7) retain their bounded
claims; they cannot qualify new Admission positives. Re-derive the affected-test inventory, not mass-flip it.

Mandatory negative qualification targets: allowlist-only producer; missing gate shape; holder check bypass
on salvage; arbitrary retained object accepted as an ACCEPT core; all displayed records forced to record; required premises reduced
to identity; one-of-many revision minima; co-submission bootstrap; last-writer gate; forgotten P cap or
inspector entry; per-target gate relief; ACCEPT-only checks imposed on REJECT; global settlement wait;
foreign/omitted source accepted for ACCEPT; either ACCEPT qualification enabled before source closure; /3 silently changed; F1 widened;
held-head projection equality imposed on ACCEPT; added reconstruction/minimum/receipt checks suppressing REJECT;
removed holder or undeclared gate erasing an admitted veto; replay using transient render state. Record killed, surviving, equivalent/no-op and unexecuted cases honestly.
A direct helper, seeded successful chain, mocked Support/current or synthetic digest cannot close G01/G16.

Implementation surface is the existing Admission engine/checks/authorization/currency/legality and object
transport/retention; derivation briefing/Support/Workflow/run readers; Interface decide/render; and affected
fixture/tests. Keep component directions intact. Any new fitness edge/exception stops under GL §8. Run
complete affected Admission, briefing, frame, loss, replay and CLI regression, then full assembled SSDS and
architecture fitness. Core/frozen-profile checks required by R §5.1 remain mandatory and unchanged. If source,
generated packages or snapshots are affected, the repository's full canonical acceptance workflow applies;
this draft authorizes no such edits. No code test is reported run here.

## 5. Consumer receipts and L10 carry

| Consumer / accounting owner | Exact hand-back, or remaining unexecuted boundary |
|---|---|
| 7b-i R11, T16 | Preserve any cutover-condition/integration acceptance independently earned by the SD-257 build, after verifying its receipt. Add actual native D1 and D2 gate ACCEPT/eligibility/discharge/validity after real revising review and acceptance, plus D3/D4 control. Ordinary gates remain owed; no extra cutover gate. |
| 7b-i T21 | Two-subject carrier with independently valid cores/bases/gates: each subject's gate and actual integration, all-or-none negative and clean-rebase control. A carrier item that declares a gate needs its own positive gate path. Passing six cutover conditions on a gate-free carrier is a separate receipt. |
| 7b-i downstream consumers | Real Workflow, schedule ready/issuable, brief and issue after integration; fresh-run versus stale prior-run gate; cold/checkpoint replay. Producer-only pass closes none of the fold, trial, publication or scheduling claims. |
| L9d T9 and 7a slice-4 N4 | Use the subcell accounting below; producer semantics first qualify at slice 2, exact consumer/replay receipts at 3. Their nongate cells remain with the original owners. |
| 7b-ii / iii / iv | ii R11/R12/T23 destination gates; iii gate-sensitive validity/wait/replay, not rollback authorization; iv T8/T14/T16 native re-cutover/reapplication, read with SD-250..254 and existing fail-closed conditions. Run only when each build exists. |
| L9g / PG12-Q | Q07-Q09 are indirect gate dependencies through 7b receipts; Q16 direct. Reconcile Q13 and D31/L9d receipt applicability without relabelling unrelated cases. Each receipt binds input commits, exact consumer and subcell result. |
| R group 3 / Phase F accounting (proposal-check N5) | Add positive gate Admission as a previously missing executed/unexecuted row in the eventual exit hand-back; derivation-only group-3 evidence never supplies it. This draft does not edit the Phase F exit or assert it covered the case. |

### Deferred gate-cell accounting (N2)

Every row below is **unexecuted in this repair**. Slice 1 closes none of these positive-producer cells. Q and U
are contrasts within the merged slice 2, not separate authorizations. G08 supplies the producer/run property;
a consumer row closes only with its own actual path and exact assembly receipt. If the consumer is already
assembled at slice 2, its receipt can be earned there and rebound at 3; otherwise it stays unexecuted until 3.

| Original cell | Slice-2 discriminator and limit | Slice-3 hand-back |
|---|---|---|
| 7a slice-4 N4 / T9: earlier-run gate ineligible after new enactment of identical bytes | Admit an actual gate in the old run, enact the new run, show it excluded from eligibility and unable to answer the new GATE. Q suffices to discriminate exclusion, but its old-run cap is not a discharge control. Pair with old-run U eligible/discharging before the transition. | Rerun through 7a's actual frame/run/Workflow cold and warm paths. Replace only the labelled post-authentication earlier-run diagnostic. |
| 7a T9: new-run assessment prerequisite and fresh gate control | Before in-run standing assessment, ACCEPT refuses; after it, fresh Q eligible but GATE OPEN/P; fresh U enables discharge when other terms T. Old assessment cannot count retroactively. | Bind 7a's exact unchanged-tree cutover/review history, changed-revision and D3/D4 controls. Existing nongate receipts are preserved, not earned again by G08. |
| L9d T9 gate half: earlier-run records answer nothing in the new run | Actual old-run gate excluded on the exact new-run obligation; Q discriminates eligibility/answer exclusion, U supplies the previously-dischargeable control. | Rerun L9d slice 3's real D1 and D2 re-gating histories, paired with the still-owned REVIEW and ACCEPTANCE cells. |
| L9d T9 gate half: fresh new-run GATE and discharge | Real new-run Q stays P/OPEN; new-run U reaches T/DISCHARGED only with the admitted in-run review/assessment/acceptance and remaining terms. Q alone cannot close this cell. | Bind Admission-to-Workflow/consumer and replay receipts; no seeded successful chain or aggregate T9 PASS. |

L10 receives: exact source/producer/salvage/7b-i commits and tests; every unexecuted positive cell and its
owner/decision; qualification-only limitations; older-system salvage difference; batch-13 source/schema and
later-fact semantics still owed until accepted; any test/probe coverage limits; F1 exposure decision and
production composition review still owed; inherited later-Manual issues, revision-11 REREVIEW strand and
other consumers' blockers preserved through their existing owners. No omnibus closure from a green producer.
No G3 on missing required gate cells, no G4/project approval, no production cutover or real-ledger qualification.
The integrator owns subsequent plan/register/exit reconciliation; this draft changes none of those records.

## 6. Historical applicability, findings and reopen conditions

PEM activated through the memory-bound GL plan. Project policy designates `main`; SD-144/GL revision 13
independently records the accepted publication. Local `origin/main` resolves to
`af02a1ac6236e51e99fec3b981f88c0fa3317699`, PEM blob
`e389eea6f0820760d7fe8e0b9ea1d7e4b923b621`. Its old candidate metadata is explained by that subsequent
acceptance, not used to self-ratify it. The initial draft recorded a read-only extracted-copy validation of
schema 1 (five families, zero notices) and a search of all five canonical metadata records. Repair 1 reuses
that bounded result after rebinding the same identities; it does not claim a new validation or search. Coverage is UNINITIALIZED for SSDS; the
protocol-project families are external evidence only. This candidate's blob
`1561797125622f355f84eb27319f87e8fa4227d9` is not an explicit overlay on that accepted base and was not composed.

```yaml
pem_basis:
  accepted_project_state: af02a1ac6236e51e99fec3b981f88c0fa3317699
  accepted_pem: "hjin98/scientific-software-development-system@af02a1ac6236e51e99fec3b981f88c0fa3317699:PROJECT-ENGINEERING-MEMORY.md"
  candidate_overlay_semantic_candidate: NONE
has:
  - id: DS-001
    disposition: REVIEW_REQUIRED
    reason: External proxy-qualification lesson not requalified; M 31 independently requires real-owner evidence.
  - id: PC-001
    disposition: NOT_APPLICABLE
    reason: No protocol profile or frozen-resource replacement.
  - id: FF-001
    disposition: NOT_APPLICABLE
    reason: No immutable bootstrap publication.
  - id: SP-001
    disposition: NOT_APPLICABLE
    reason: No canonical router or package repair.
  - id: SP-002
    disposition: NOT_APPLICABLE
    reason: No fallback or recovery publication.
```

Bounded historical fallback is the proposal/check, batch-12 corrected choices, SD-258's pinned L8e expectation
and current owner/source readings above; no whole-history absence claim. No mature machinery is replaced,
no capability-transfer or memory publication is claimed. The local Codex memory registry oriented intake only;
current identities and semantics were independently rebound.

The initial draft's material findings remain carried: the base lacks positive Admission support, gate core retention in `referenced_objects`,
complete core-source validation and consistent absent-holder handling; its renderer still prints the inaccurate
classification claim. These are the already reported producer/source/SD-258 gaps, confirmed by source inspection,
not new runtime reproductions or fresh scientific findings. Repair 1 rechecked the repair-sensitive owners
and code paths; it does not claim to rerun the original survey. In particular, `Legality._frame_codes` must not
start applying revision-first to REJECT when routing is extended (proposal-check N6). No agent/delegate launched.

Reopen at the earliest owner if the core cannot faithfully represent M §16.6, the accepted source cannot
supply a needed class, a new schema member/authority/default is needed, a historical meaning would change,
real-owner positive tests stay unreachable, a new fitness dependency is needed, or a proposed shortcut would
widen F1. D4 may change internal helper names/layout, ordering of independent checks and equivalent caches;
it may not weaken ACCEPT minimum, the SD-258 salvage boundary, exact target/run, qualified ACCEPT showing,
P cap or human adequacy. No genuinely new stakeholder question was identified; **C-7b0 questions: none**. Source and review dependencies above remain
open obligations, not questions silently answered by this author.

Required disclosures: this work prepared engineering decision support and reviewed synthetic diagnostic
reports as documents; it produced no scientific realization or scientific human-gate evidence. Null envelope:
examined the bound owner passages and affected source paths, proposal/check and batch-12 dispositions;
materially unexamined are running producer/source implementations, live ledgers, parallel branch contents,
full consumer builds, runtime/mutation suites and scientific adequacy of any future core. Materiality is whether
an omitted check could grant unauthorized support, suppress a valid refusal, misstate the showing or falsely
close a required gate cell. One documentary design candidate, refined against the existing review; no
experimental product/analysis/parameter variants, tuning, held-out data or selected measured survivor. Prior
proposal/review trials remain their authors' evidence; their whole search history is unknown, not this run's
independent evidence. No product retention change was implemented.

Product inspectability within the later 7b-0 build is M §§16.6/16.8's exact shown core, source/coverage,
qualifying records and effect under replay. Reader: holder/reviewer asking what was shown, relied on and
decided, why the gate is T/P/F, and which uncertainty remains. Batch 13 owns the additional source surface;
no extra dashboard or scientific retention obligation is proposed. Technical Review cannot ratify a human
adequacy judgment or an out-of-scope product surface.

## 7. Repair 1 — disposition of the check of `844def0f`

Input: `scratch-l9-2026-11-20/gate-producer-detail/check-844def0f.md`, Claude-family NO-PASS,
and the task's `CODEX-HANDOFF-7B0-REPAIR.md`. This is an author repair; the same reviewer's recheck is owed.
The bound owners in §2 remain at bc9b8dc7. No review verdict, stakeholder acceptance or D4 permission is inferred.

| Finding | Disposition and owner check |
|---|---|
| B1 | Applied: former 2Q merged into slice 2 with 2U; both ACCEPT qualifications wait for batch 13 acceptance and built/qualified source. SD-255 chose S-31/C70 A, not D; SD-257 permits parallel work, not the interim. §§1/3/4/5 and examples now agree. |
| B2 | Applied: R3 reconstructs only at the named rendering head plus ordinary currency/legality. G10 drops fresh-showing-on-append; SD-35, M §§4.1/4.3/8.3(6) and C/R §4.3 supply no projection-equality refusal. R4 removes that OBLIGATION_PREDICATE_UNMET use; UNQUALIFIED exclusion code binding remains review-required. |
| B3 | Applied: REJECT adds exactly gate existence, authenticated holder and retained-core presence. R4 separately names each deferred reconstruction, qualification-receipt, basis-minimum and frame/revision check with its owner and lost-veto consequence. M §8.3(6), SD-258 and GL R25 do not authorize that narrowing. G17 includes preserved-veto controls and real-decide reader-change replay. |
| N1 | Applied: R4/R5/G05 restrict nonempty qualifying lists to /4 QUALIFIED ACCEPT, name step 1 / SCHEMA_RECORD, and include unknown/co-submitted-only references at step 2 / REF_RECORD plus REJECT and old-system controls. |
| N2 | Applied: §5 accounts 7a N4 and L9d T9 per earlier-run exclusion, new-run prerequisites and fresh-gate/discharge subcell. All positive construction now starts in 2; consumer/replay closure stays individually receipted at 3 unless actually assembled sooner. |
| N3 | Applied: no interim /1 freeze or /2 successor. Slice 0 reviews available projection adapters; one source-complete /1 freezes only with accepted batch-13 import before 2. Pre-source REJECT needs a retained object, not a permanent new reader. |
| N4 | Applied: G09 removes a holder after admission (ACCEPT ineligible, REJECT veto persists); G17 undeclares/redeclares gate without erasing the veto; G06/G13 contrast real decide's minimum with hand-built ACCEPT omission and preserved REJECT salvage. |
| N5 confirmations | Preserved with their material scope: /4/F1, subject triple, holder without independence, supersession, further-gate exemption, ACCEPT-only revision-first/NOT_SETTLED, P cap, run projection, L8e legacy control, parallel dependencies and L10/G3 carry. Original two-format/pre-source ACCEPT observations are superseded by B1/N3. |

**Questions:** none; no disposition proved wrong at its owner, so C-7b0-1 is not opened. The additional REJECT
checks are deferred candidates, not a new build obligation or a question implicitly answered in this run.
SC-GP-R1 remains open through its owning source work. Source/format/adapters/code binding, cross-family recheck,
acceptance and all real-owner runtime cells remain owed at their stated boundaries.

Repair evidence is documentary: owner reads, full-file consistency review, exact base/blob verification,
changed-path check and whitespace check. No runtime probe, product test, model campaign or real ledger was run.
The earlier review's fixture-system probe remains inconclusive, not repaired or promoted to passing evidence.
The §6 PEM basis/overlay identities were rebound unchanged; its historical schema/HAS result is reused for this
same bounded draft, not claimed freshly executed. No memory mutation or new historical absence claim.
