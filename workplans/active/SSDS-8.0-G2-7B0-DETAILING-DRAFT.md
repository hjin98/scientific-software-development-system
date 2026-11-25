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
and Manual amendment before the UNQUALIFIED route can be built. This draft does not redefine those
semantics. SC-7BI-BUILD-GATE-1's dependency conflict is reconciled by SD-257: 7b-i R11 now covers
cutover conditions and integration, with the positive-gate cells disclosed unexecuted. That is not
evidence that a positive gate works. No new Serious Challenge is raised by this draft.

The useful end state is an authenticated policy holder deciding on an exact retained showing, with
Admission enforcing the mechanical contract and the existing derivation owners computing the effect.
A request accepted by Admission is not necessarily a passed gate. The QUALIFIED path can be built
first, but has at most `P` support and **cannot discharge GATE**. The UNQUALIFIED path waits for the
accepted and implemented SD-255 dependency; no vacuous missing-record exclusion is permitted.

Mandatory dependencies, outside this base and not assumed complete:

| Dependency | Owning work | Consumed result; ordering |
|---|---|---|
| Valid-only REJECT repair | Codex Sol, `codex/b12-repairs`, SD-258/SD-259 | Real gate, retained core and authenticated holder checked before salvage; preserve valid adverse controls. Rebind and reconcile this implementation before slice 1 closes; do not build a second salvage validator. |
| Missing-record source | Separate Codex Astra draft, `codex/stage-s-batch-13`, SD-255 | Reviewed/accepted Stage S row and design-model cases, Manual §§13.5/16.6 amendment and schema treatment, then source implementation/qualification. Needed before slice 2U, not before valid REJECT or 2Q. A draft alone satisfies none of these dependencies. |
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
old admitted prefixes. New `/4` requests must meet the new own-check contract. No automatic MIGRATE or ruleset
adoption, either in this run or in the fixture producer. REJECT unsupported system/core versions at the input
boundary. Batch 13 owns the slot's schema READ/MIGRATE/REJECT decision under M §§3.6/27.2; `/4` alone is not
permission to add schema members. Rebind its exact accepted version before 2U. Old `/4` synthetic receipts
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

Canonical JSON bytes of a closed, versioned object (`format = ssds-gate-core/1` for 1/2Q) are retained and hashed by the
existing canonical-json/digest mechanism. No executable payload, arbitrary policy expression or inferred
classification. Use existing object/request size, depth and secret bounds; oversized material cannot silently
be truncated or called complete. Exact rendering is deterministic for this format and the complete object;
interpretation is separately labelled. Store the displayed non-narrative data, its provenance and any retained
interpretation reference before the holder signs the decision's digest. Re-show and re-sign if those bytes change.

| Closed member | Type, source and verification |
|---|---|
| `format` | Fixed token `ssds-gate-core/1` for the pre-source contract below; source-complete successor `ssds-gate-core/2` is frozen only with the accepted batch-13 import. Unknown format unsupported. |
| `context` | Ledger/genesis identity, exact entry digest and nonnegative position, system/ruleset and schema identity, protocol, qualified-head evidence reference, declared frame, subject triple `{subject,scope_id,rev}`, gate, and revision run or explicit null where not applicable. History/State/Workflow and existing qualification determine them; no position-only or cross-ledger binding. Run is a projection of `Runs`, not a new gate-record field (E19). |
| `required_evidence` | Sorted rows from `Briefing.required_evidence` and the actual assessment evidence term: obligation identity, claim/specification, value/status, each supporting assessment ID, all displayed assessment/history IDs and their reasons. No fabricated holding row. Multiple displayed passing admissible assessments are all supporting premises. |
| `revision_assessments` | Sorted rows for every `Workflow.counting(subject)` result in the named state: result/task/native asserter, exact subject/revision/run, machinery predecessor, recorded extension, proposed tension applicability and production route; nested-subject-only cause where applicable. For a refusing historical core, zero is allowed and disclosed. |
| `adverse_and_states` | Every standing adverse judgment reaching this gate/triple across frames/runs, plus applicable open challenges, disputed-evidence observations, provisional/override, loss, integrity and quarantine facts from their existing owners. Include IDs, asserters and status; do not filter by current supporting records. |
| `disclosures` | Source-located coverage, key data/trajectories, findings/tensions (all recorded statuses/bindings/native asserters), variant search, anomalies/uncertainty/alternatives and previous decisions. Existing result slots, reports, queries and retained artifact references are the sources. Each row identifies record, slot/entry or artifact digest and coverage of its selection. Unknown denominators/search history remain unknown, not zero. Narrative-only artifacts stay referenced data, with no guessed typed facts. |
| `earlier_decisions` | Exact earlier-enactment gate/acceptance records of this obligation on identical subject content, outcomes and qualifications. History/enactment identity bounds the population; same revision text alone is not a match. Passing history supports nothing in a replacement run; adverse reach is independently preserved. |
| `missing_records` | Format /1: exactly `{status: UNIMPLEMENTED, source_decision: SD-255}`, no asserted empty inventory. Format /2: exact version-bound projection supplied by batch 13, including sources, coverage, unresolved/conflicting classifications and resolution provenance. Its entry schema and applicability are imported, not invented here. |
| `interpretation_ref` | Null or retained labelled Channel-A artifact reference; no authority over the mechanical sections. |

Every section has an explicit bounded population and coverage state (`COMPLETE`, `SAMPLED`, `THRESHOLDED`,
`UNKNOWN`, or `UNIMPLEMENTED` as applicable). These are projection metadata, not a proof of scientific coverage.
A typed row retains its source's exact types and units; an untyped source is not parsed into a stronger claim.
Empty arrays state only no matching records in the declared examined population. The total semantic adequacy
of those populations remains the holder's judgment; the machine checks faithful projection, not scientific truth.

Freeze format /1 now as the QUALIFIED/REJECT object; it can never enable UNQUALIFIED, even after the source
lands. Freeze /2's imported `missing_records` member at the 2U dependency review, retain /1 read support and
never reinterpret an old showing under /2. New source-complete showings use /2; no automatic conversion of
signed /1 cores. The object format is a D4 serialization, not a waiver of batch 13's ledger-schema migration.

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

Serialized /1 **wire-shape illustration**, not fixture data: strings beginning `$` are metavariables expanded
from retained source/qualification identities before canonical serialization. Empty arrays here mean a D3
subject with no required evidence, counting revision result or adverse/earlier decision in the bounded fixture;
they cannot be copied into a live showing. `F1` is an already admitted limitation report, not the frozen-boundary
identifier. One QUALIFIED decision references `$F1`; a second REJECT uses the same showing without needing a
current supporting assessment. Wrong `$SCOPE` or an unretained `$QUALIFICATION` makes either invalid.

```json
{
  "format": "ssds-gate-core/1",
  "context": {
    "ledger": "$LEDGER", "genesis": "$GENESIS", "head": "$HEAD", "position": 12,
    "system": "ssds-rules/4", "ruleset": "$RULESET", "schema": 1,
    "protocol": "7.2.1", "qualification_ref": "$QUALIFICATION", "frame": "ADMITTED",
    "subject": {"subject": "$SUBJECT", "scope_id": "$SCOPE", "rev": "$REV"},
    "gate": "ordinary", "run": null
  },
  "required_evidence": {"coverage": {"selection": "required-evidence/1", "state": "COMPLETE", "population": [], "omitted": []}, "rows": []},
  "revision_assessments": {"coverage": {"selection": "counting-revisions/1", "state": "COMPLETE", "population": [], "omitted": []}, "rows": []},
  "adverse_and_states": {"coverage": {"selection": "gate-adverse-states/1", "state": "COMPLETE", "population": [], "omitted": []}, "rows": []},
  "disclosures": {"coverage": {"selection": "gate-disclosures/1", "state": "COMPLETE", "population": ["$F1"], "omitted": []}, "rows": [{"source_record": "$F1", "source_slot": null, "source_entry": null, "asserter": "$ACTOR", "value": {"record_ref": "$F1"}}]},
  "earlier_decisions": {"coverage": {"selection": "earlier-decisions/1", "state": "COMPLETE", "population": [], "omitted": []}, "rows": []},
  "missing_records": {"status": "UNIMPLEMENTED", "source_decision": "SD-255"},
  "interpretation_ref": null
}
```

There are five list-bearing sections in this illustration; `missing_records` uses its separately tagged
contract, not an empty list. The full reader-shaped row definitions and source-to-wire adapters must be
checked against these bound production readers before slice 0 freezes; the example is not an executable
schema validator or an adequate scientific gate core by itself.

Concrete schematic example (digest letters stand for existing retained identities, not valid fixture bytes):
`context=(ledger L, head H@12, /4, ADMITTED, gate ordinary, triple (s,S,R), run (s,entry:H0))`;
required obligation `E` holds via `A1,A2`; counting results are `R1,R2`; shown historical assessment `A0`,
challenge `C1`, qualification report `F1` and old gate `G0` are present; missing source is `UNIMPLEMENTED`.
The corresponding minimum is target content plus `record(A1,A2)`, `standing(R1,R2)` and
`identity(A0,C1,F1,G0)` plus identities of all other shown records. A QUALIFIED ACCEPT referencing `F1`
can be admitted if the other checks hold, but its gate term is at most P. UNQUALIFIED remains stopped.
Replacing `A2` by an identity entry, omitting `R2`, claiming `missing_records=[]/COMPLETE`, or showing `G0`
without its adverse status is invalid. A D3/D4 example omits revision-run/assessment obligations where the
owner does not require them; it does not invent a universal D1/D2 gate rule.

### 7b0-R3 — Showing, freshness and retention

Admission verifies core digest, closed shape, all source references and exact reconstruction at its named
qualified rendering head/frame. It separately checks the submitted decision against the held head and the
record's actual frame. For a new ACCEPT, compare the R2 decision-bearing projection at showing versus held
state: target/gate/policy eligibility/run, required-evidence rows, counting revision assessments, adverse/state
rows, source disclosures, prior decisions and (when implemented) missing-record projection. A difference
requires a fresh showing/signature. Normalize away only head position/digest/qualification receipts and
irrelevant ledger additions that change none of those projected facts; do not reject every unrelated append.
The new gate itself is not part of the already-admitted source population. No co-submitted assertion can
bootstrap the already-shown core or revision assessment.

For REJECT, validate the exact **historical showing and real target** and current signature/holder authority;
do not demand current target revision, current basis, readiness, settlement or a counting revision assessment.
A stale legitimate showing remains evidence of what the holder rejected. A nonexistent revision/frame/core is
not a historical target. A changed holder policy is checked at submission for authorization; old decisions
keep their historical authorization facts and ordinary state-dependent eligibility, without re-adjudication.

A later relevant fact does not mutate an already recorded core or add a hidden support premise. Ordinary
currency/veto/run/eligibility rules determine its effect. Batch 13 must explicitly settle any new effect of
later missing-record facts; until that accepted contract is loaded, 2U stays closed. Freshness for new decisions
and continuing support for old decisions are distinct checks.

Add `target.core` to the actual referenced-object/retention traversal, not just the display. Retain transitive
core artifacts, showing qualification evidence and evaluated content through the existing object owners;
record references resolve to admitted ledger records. Invalid record objects/reasons remain auditable under
M §21.2 without execution. Duplicate submit, refusal, restart and ledger-only replay must retain the same core
bytes. No live repository file, renderer cache, search index or Dispatcher journal may be needed for replay.

### 7b0-R4 — Own checks, mechanical minimum and refusal mapping

Both outcomes pass schema/bounds/secrets, signature authentication, exact gate/subject triple/frame and
object/record reference checks. The gate must be declared for that subject's effective domain by policy, and
the signer must be a designated human `gate_holders` member above M §3.5's floor. Absent or empty designation
means no authorized holder and a visible wait, never any authenticated human. A gate holder may be an author;
no new independence or non-authorship requirement is imposed on gates. Supersession remains author/owner-only
on the same gate and subject triple, independent of core digest/run; a peer's contrary record is not supersession.

Require the shown-core mechanical minimum for either outcome: exact target content, every required supporting
assessment as `record`, every displayed counting D1/D2 revision assessment as `standing`, all other shown records
as `identity`, and additional actor-declared reliance preserved. Classes/roles follow the existing basis grammar
and frame-role resolution; target content is `EXACT`. Neither realizations beneath an assessment nor stale
history become extra required current premises. No challenge-tier record enters support currency. A REJECT
must carry the minimum for what its historical core actually showed, but failure of those entries to hold now
is exempt under never-lost; no current assessment is required to manufacture a new minimum for it.

Record-local checks run on the ordinary path **and every rejection/fixed-point/salvage path**, after the
relevant references resolve. If a co-submitted source is refused it cannot leave its dependent gate admitted.
Valid REJECT survives an invalid sibling request, stale basis, objection or settlement wait; an invalid REJECT
is itself refused, while unrelated valid never-lost records survive. Integrate SD-258's validator here; do not
patch only `gated` or the successful branch. Preserve the gate exemption for further decisions on answered
obligations; duplicate discharge claims remain refused separately.

Proposed code mapping uses existing families/codes where their meaning fits. These mappings are part of the
reviewed detailing, not permission to create schema meanings during implementation:

| Failure | Owning step and code |
|---|---|
| Malformed gate, adequacy/qualification or core object; unknown format/system; bounds/secret | Step 1: `SCHEMA_RECORD` / `SCHEMA_OBJECT`, `SCHEMA_UNSUPPORTED`, `SCHEMA_BOUND` / `SECRET_DETECTED`, respectively |
| Missing/digest-mismatched core or retained artifact | Step 2: `REF_OBJECT` |
| Wrong gate/subject triple/frame/run or historical target that never existed | Step 2: `REF_TARGET`, `REF_REVISION`, `REF_TRANSFORMATION` as the failed reference requires |
| Unknown qualifying/display source record | Step 2: `REF_RECORD` |
| Core does not reproduce its declared showing | Step 2: `REF_OBJECT`; the digest exists but is not the claimed evidence object |
| Missing minimum/mode substitution | `BASIS_MINIMUM`, following its existing step-2 structural-minimum use; failed present-time premise on ACCEPT separately yields step-6 `STALE_BASIS` |
| Wrong producer/holder or unauthorized supersession | Step 3: `AUTH_ACTOR` / `AUTH_SUPERSEDES`; bad signature follows existing authentication result |
| No counting native D1/D2 assessment | Step 7: `OBLIGATION_REVIEW_OPEN`, **ACCEPT only** |
| Decision-relevant showing changed; §16.6 mechanical UNQUALIFIED exclusion | Proposed gate-specific step-7 use of `OBLIGATION_PREDICATE_UNMET`, with exact failed condition and source identities retained; not a merit rejection or generic demand that the whole gate already discharge |
| Fenced admission's linked passing decision before settlement | Step 7: `NOT_SETTLED` under F41/R84; not a global ledger wait |
| UNQUALIFIED path before source qualification | `SCHEMA_UNSUPPORTED` for the deliberately unbuilt path, with SD-255 dependency shown; not a claim that the classifier found nothing |

The last legality reuse must be checked against the existing closed code and non-merit classification before
freeze. If the reviewer/owning register requires a new code instead, route through F6/Stage S before build;
do not disguise a semantic failure as malformed syntax or silently extend the closed schema. This is a
review obligation, not an unanswered stakeholder semantic choice.

### 7b0-R5 — Qualification, adequacy and derived effect

`ACCEPT + INADEQUATE` is refused under the existing schema. QUALIFIED ACCEPT must name a nonempty set of
existing qualifying records, shown in the core and carried by identity. No unrecorded free-text limitation,
fabricated empty qualifying list, or conversion of `UNIMPLEMENTED` into a fake record is allowed: an actual
admitted report can record the limitation. Supplied qualifying references on any decision are checked; no
currency requirement is invented for them. For UNQUALIFIED, a supplied list does not override either the
qualification label or the mechanical exclusions; do not add a schema ban on optional fields without an owner.

Once batch 13 is accepted and built, UNQUALIFIED ACCEPT additionally refuses required evidence shown as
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
| 0 — detailing closure | This draft plus independent Claude check; exact assembled dependency identities and R2/R4 contract review; accepted register coverage. No source-slot invention. | Close corrections B1-B4/N1-N7 and any review findings. Record exact SD-258 shared contract. 2U remains conditional on SD-255, not implicitly accepted by accepting 2Q. |
| 1 — projection, retention and own checks behind positive stop | R2-R4 and SD-258 repair; truthful missing-source display; no positive allowlist lift. | G02-G04/G06 negative halves, G09 non-holder/supersession negatives, G12 projection/refusal, G15 F1, G17 valid-only salvage, G18 old-system controls. Valid REJECT round trips are real Admission; helper-only positive observations are diagnostics. |
| 2Q — QUALIFIED producer | Completed 1; gate shape/allowlist after F1; /4 selector and UNQUALIFIED stop; existing consumer reconciliation. | G01Q, G05, positive prerequisite construction for G07, QUALIFIED fresh-run/holder tests G08/G09, G10-G15 and G18 applicable halves. No GATE discharge claimed. |
| 2U — UNQUALIFIED producer | Completed 2Q plus reviewed/accepted/built batch-13 source and exact schema contract, bound at assembled commit. | G01U, full G04/G07-G09/G12 and G16 positive discharge; actual source records, exclusions and freshness controls, not fabricated empty cores. Re-run 2Q/REJECT compatibility. |
| 3 — consumer hand-back | Qualified 2U plus bound 7b-i slices 2-3 and applicable consumer builds. | Full G16 trajectories, replay/checkpoint and cell-to-receipt mapping; full assembled SSDS/fitness and affected consumer suites. Missing consumer implementations stay unexecuted with owner. |

This corrects proposal B3: positive T1/T5/T7/T8/T9 halves belong to slice 2Q or 2U, never slice 1.
2Q is useful qualification of the producer but unblocks **zero required positive gate-discharge cells**.
The source build can proceed in parallel; when integrated, reconstruct all dependency identities rather than
assuming either branch's base is still the assembled candidate.

### Owned test matrix

Use signed scratch fixtures with real local trees, keys, Admission, retention, qualification and consumers.
Expected values come from the named owners and hand-authored discriminants, never from model output or a
copied production result. The G IDs below refine the earlier proposal's T1-T16 in the same order, adding
G17-G18 for explicit salvage/activation coverage. Record outcomes per subcell, not one aggregate green row.

| ID | Contrast and expected result | Oracle / slice |
|---|---|---|
| G01Q/U | Same real retained showing and authorized human. Q: admitted QUALIFIED ACCEPT, gate term P when other inputs T, GATE OPEN. U: after source closure, admitted UNQUALIFIED ACCEPT, term T and GATE DISCHARGED when all other terms T. D1/D2 prerequisites admitted first; D3/D4 controls. | M §§3.5, 5.5, 10.2/10.4/10.5, 16.6; 2Q/2U |
| G02 | Missing object, digest mismatch, foreign ledger/head/frame, wrong subject/scope/revision, undeclared gate, nonexistent historical revision; both outcomes individually refused, no gate effect. A genuinely old target REJECT is the distinct valid control. | M §8.3 steps 1-3; 1 |
| G03 | Bad signature, machine/agent, trusted human non-holder, absent/empty holder list refused. Authorized holder-author succeeds without non-authorship attestation. | M §§3.5, 5.10(f); SD-258; negatives 1, positive 2Q/U |
| G04 | INADEQUATE ACCEPT refused. After source closure, UNQUALIFIED with each unavailable/stale/disputed required-evidence case and each material-uncertainty/blocker entry refused, even ADEQUATE; benign/retention classes alone do not force failure. | M §16.6; SD-255; negative syntax 1, full 2U |
| G05 | QUALIFIED with missing/empty qualifying list refused, unknown ID refused; valid references produce cap P and persistent inspector entry. Peer U leaves P; own/owner valid supersession lifts cap only if all other terms T; F remains F. | C §3.4, M §§5.5, 16.8; 2Q, U controls 2U |
| G06 | Omit a required premise or substitute identity: minimum refusal. Stale current premise: STALE_BASIS for ACCEPT. Stale non-required history and open nonblocking challenge in identity do not stale it. Two displayed supports each required. | C/R §4.3, item 31/SD-35; negative 1, positive 2Q |
| G07 | D1 and D2 separately: missing/wrong-revision/wrong-run/co-submitted/revoked/blocked/loss-withheld assessment cannot enable ACCEPT. Real admitted in-run standing results enable it; own-basis staleness alone does not defeat standing. All displayed counting results required; REJECT with no counting result still admitted if own checks pass. | M §§8.3(7), 10.2, 4.3; N6; adverse 1, Q 2Q, U 2U |
| G08 | Return to old bytes/new task excludes old-run positive gate; fresh gate works within its qualification cap. Clean rebase preserves enactment. Pending/abandoned frame never supplies admitted positive support; integrated frame yields matching gate predicates. D3/D4 same-triple control. | M §§5.2, 7.5/7.6, 10.2; SD-253; 2Q/U |
| G09 | Two holders and ACCEPT/REJECT in both orders: min and veto, not last writer. REJECT reaches same gate/triple across run/frame; peer supersession refused AUTH_SUPERSEDES, authorized same-target supersession permits relief only through existing rules, wrong gate/triple refused. | M §5.10; negative 1, positive 2Q/U |
| G10 | Further gate decision on answered target not rejected solely OBLIGATION_ANSWERED; duplicate claimed discharge refused. New relevant adverse/source fact demands new showing for ACCEPT; unrelated append preserving projection does not. A signature over old digest never applies to changed core bytes. | M §§8.3, 10.3, 16.6; 2Q/U |
| G11 | Actual fence-linked passing human decision before settlement: NOT_SETTLED; after settlement proceeds subject to other checks. Unrelated gate unaffected; valid linked REJECT survives rejection. Use actual fenced entry/obligation linkage. | M §22.3, F41/R84; 2Q/U, adverse 1 |
| G12 | Each core section is checked against its retained source; omit adverse/tension/variant/assessment, misbind provenance, or invent complete zero coverage: refused as nonmatching projection. Pre-source shows UNIMPLEMENTED; after source all five classes, conflicts/unknowns, resolution and source coverage follow batch 13. Instruction-like artifact stays inert. | M §§16.6, 25.4; SD-255; 1 and 2U |
| G13 | Real decide prepare/show/sign/submit, not direct appended record: same bytes/core retained, duplicate request appends nothing, interrupted quorum/restart returns admitted only after quorum, records-only C=B without publication effect. | M §§8.1, 21.4, 22.4; F121; 2Q/U |
| G14 | Cold replay and valid checkpoint restart after deleting transient source checkout/index/journal: same term, run, answer/discharge/veto/qualified entry and exact core bytes. Preserve old-system prefixes and old adverse data; no revalidation of history. | M §§5.9, 21.4, 27; 2Q/U, 3 |
| G15 | Production default and fixture composition plus F1: ACCEPT/REJECT, mixed requests, lifecycle/candidate paths refused before validation salvage/append; no ledger/ref/mode effect or production publisher. | F1/GR13, SD-229/259; 1 and every later slice |
| G16 | L9d T9 gate half and 7a N4, then 7b-i T16/T21 positive gate subcells and available ii-iv/PG12-Q consumers through real signed Admission and full consumer path. Same fixture with producer disabled cannot pass the positive cell. | Each consumer's original oracle plus SD-257; 2U/3 |
| G17 | SD-258 invalid gate/core/non-holder REJECT refused on /4; real gate+holder+retained historical core REJECT survives invalid sibling, stale support, absent native assessment and settlement wait; unrelated valid never-lost record also survives. Rejecting everything fails this row. | M §8.3(6), SD-258/259; 1 |
| G18 | Identical new producer request on /1-/3 retains old stop/adverse semantics; /4 Q admitted only after 2Q, U only after 2U. Old history unchanged; unsupported core format fails closed. Counterfactual insertion before frozen set must be caught by F1. | SD-229/259, M §§3.6/27; 1/2Q/2U |

G17's expected-value change is specifically
`orchestrator/tests/ssds/test_gate_lift_l8e.py::TheSalvageExclusion.test_a_humans_gate_reject_in_a_rejected_request_is_still_salvaged`:
its undeclared `g` and synthetic core `D` currently expect the gate admitted from a rejected request
(GL revision 141/R151). Preserve that legacy expectation on the old system the fixture names; add the /4
counterpart expecting the invalid gate refused, and the separate valid /4 salvage control. SD-258 authorizes
the change only in SD-259's scope. Existing derivation/supersession tests using synthetic cores (including
`test_phase_f_step4b.py`'s same-gate/triple reassessment and `test_briefs.py`'s B6/B7) retain their bounded
claims; they cannot qualify new Admission positives. Re-derive the affected-test inventory, not mass-flip it.

Mandatory negative qualification targets: allowlist-only producer; missing gate shape; holder check bypass
on salvage; arbitrary retained object as core; all displayed records forced to record; required premises reduced
to identity; one-of-many revision minima; co-submission bootstrap; last-writer gate; forgotten P cap or
inspector entry; per-target gate relief; ACCEPT-only checks imposed on REJECT; global settlement wait;
foreign/omitted source accepted; UNQUALIFIED enabled before source closure; /3 silently changed; F1 widened;
replay using transient render state. Record killed, surviving, equivalent/no-op and unexecuted cases honestly.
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
| L9d T9 and 7a slice-4 N4 | Replace disclosed gate half with real retained-core Admission positive/negative controls and replay at exact assembled commits. Their other cells remain with their original owners. |
| 7b-ii / iii / iv | ii R11/R12/T23 destination gates; iii gate-sensitive validity/wait/replay, not rollback authorization; iv T8/T14/T16 native re-cutover/reapplication, read with SD-250..254 and existing fail-closed conditions. Run only when each build exists. |
| L9g / PG12-Q | Q07-Q09 are indirect gate dependencies through 7b receipts; Q16 direct. Reconcile Q13 and D31/L9d receipt applicability without relabelling unrelated cases. Each receipt binds input commits, exact consumer and subcell result. |
| R group 3 / Phase F accounting (proposal-check N5) | Add positive gate Admission as a previously missing executed/unexecuted row in the eventual exit hand-back; derivation-only group-3 evidence never supplies it. This draft does not edit the Phase F exit or assert it covered the case. |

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
acceptance, not used to self-ratify it. A read-only extracted copy validates schema 1 (five families, zero
notices). All five canonical metadata records were searched. Coverage is UNINITIALIZED for SSDS; the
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

Material findings: the base still lacks positive Admission support, gate core retention in `referenced_objects`,
complete core-source validation and consistent absent-holder handling; its renderer still prints the inaccurate
classification claim. These are the already reported producer/source/SD-258 gaps, confirmed by source inspection,
not new runtime reproductions or fresh scientific findings. In particular, `Legality._frame_codes` must not
start applying revision-first to REJECT when routing is extended (proposal-check N6). No agent/delegate launched.

Reopen at the earliest owner if the core cannot faithfully represent M §16.6, the accepted source cannot
supply a needed class, a new schema member/authority/default is needed, a historical meaning would change,
real-owner positive tests stay unreachable, a new fitness dependency is needed, or a proposed shortcut would
widen F1. D4 may change internal helper names/layout, ordering of independent checks and equivalent caches;
it may not weaken minimum, salvage, exact target/run, qualified showing, P cap or human adequacy. No genuinely
new stakeholder question was identified; **C-7b0 questions: none**. Source and review dependencies above remain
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
