---
kind: implementation-workplan
workplan_id: SSDS-8.0-G2-7B0-SLICE2-DETAILING-DRAFT
protocol_version: 7.2.1
target_system_version: 8.0.0
status: proposed; author detailing, rechecked PASS at 2730ef6c; stakeholder acceptance owed; slice 2b revision (SD-288 to SD-291) checked NO-PASS at 5197b188 and 2b5900fc, recheck PASS at 7ac938d6; §12.5 PASS at 86881a3d; built at c2524240; SC-7B0S2-W1 (A18 proposed) and SC-LG-1 open
amended_by: "SSDS-8.0-G2-7B0-SLICE2-C1-ADDENDUM-DRAFT (accepted, SD-285): option A replaces §4's artifact-transport contract (rows keep digest and source state, no inline text)"
base_commit: e5383ffef79f5aeda88c26be7d14cc63ad9c42ee
activation: ssds-rules/4; signed scratch fixtures only
---

# Phase G part 7b-0, slice 2: source-complete ordinary gates

## 1. Disposition and build boundary

**Draft delivered, no implementation or acceptance.** Build the missing-records source as **slice 2a inside
7b-0**, then verify the frozen source-complete core against the built readers and build the **combined
QUALIFIED and UNQUALIFIED producer in 2b**. These are dependency stages of slice 2, not two independently
authorized positive producers. Both ACCEPT routes stay stopped until 2a is built and qualified. Slice 3 owns
the consumer hand-back. A separate part would duplicate the source/format/producer integration boundary without removing any dependency.

No new Serious Challenge to accepted A14 is established. SC-GP-R1's source gap has an accepted design,
not an implemented source or a qualified producer. Its implementation/qualification closure remains owed.
The earlier draft's pre-A14 qualifications are reconciled below rather than edited in place.

**Slice 2b revision (2026-12-03).** Section 12 holds the four readings accepted as SD-289 to SD-291 and SD-288's effect,
and wins over older wording in §§1, 3, 6, 7 and 10 that it names. **SERIOUS CHALLENGE SC-7B0S2-W1** is open: once a
subject's review and acceptance duties are answered, no task can refresh its gate's coverage, and an author-assessed D1 or
D2 revision never gets one ([challenge](SSDS-8.0-G2-7B0-SLICE2-W1-CHALLENGE-DRAFT.md)).

**Decision C-7b0s2-1 (settled: SD-280, SD-281; its build moved to L9h: SD-288). The question as first put:** how is a stakeholder distinct from the domain owner explicitly designated in
policy for A14's human route? SD-272 settles that both need policy authorization. At this base,
`Policy.parse` in `derivation/state.py` accepts `owner`, `adjudicators`, `humans`, `gate_holders` and the
other closed domain keys, but no stakeholder designation. None of those other lists independently says
“stakeholder”. Proposed answer: an optional `[domains.<D>] missing_record_stakeholders` list of exact human
actor IDs, default empty, in the activated policy grammar; domain `owner` remains independently eligible.
No class wildcard, implicit trusted-human default or owner exception to non-authorship. The policy/register
owner must decide this encoding and its ruleset-adoption treatment before the distinct-stakeholder leg is
built. Naming a stakeholder as the existing domain owner already exercises the owner leg, but cannot
qualify the distinct-stakeholder permission. This draft neither inserts the key nor grants it force.
This is a new concretization question, not a request to reconsider SD-262 or SD-272. It blocks only the
distinct-stakeholder leg and A07's stakeholder subcell. Until decided, that leg is disclosed as waiting;
the domain-owner leg and review route can proceed and satisfy their A07/clearance obligations. The empty-list
default remains a proposal, not an adopted policy. Any eventual encoding must leave `/1`–`/3` refusing the new
key under their closed grammar, or explicitly treating it as inert with no permission or changed behavior;
old-system controls must prove that boundary. No unresolved policy choice blocks unrelated 2a work.

Remaining prerequisites, all blocking their dependent build/closure:

| Dependency | Owner and required receipt |
|---|---|
| Register import | Claude's parallel G2 workplan revision 14: S-38 rows, §5.6 check and stakeholder acceptance. Proposed `995bad68` was read locally for this repair (§2); it is outside this base and is not accepted authority. Bind the accepted blob before build. |
| Detailed schema, policy and code dispositions | Register/Stage S owners: review §3's schema-2 transition, C-7b0s2-1 and §6's proposed code members against S-38/F6. Exact code members are delegated, but new ones still owe the named Stage S/register route. No use of a convenient existing code with a different meaning. |
| This detailing | Independent Claude-family recheck and stakeholder acceptance, including exact adapters, schema and reason-code table. That acceptance freezes the applicable contract before build, subject to the separately owned register/code dispositions; author review is not independent Review. |
| Source qualification | 2a: signed migration/result/clearance/coverage trajectories at real owners; not the 140 symbolic cases. |
| Positive producer qualification | 2b: both qualifications, source-complete core, minimum, §16.6 exclusion, salvage and compatibility. |
| Consumer closure | Slice 3: exact histories and individual receipts in §8; an available producer alone earns none. |

Author: Codex, GPT-family AI designer. The requested model is `gpt-6-astra`; this runtime identifies itself
as GPT-6 and exposes no independently verifiable suffix. No other agent was launched. Governing SSDP is
**7.2.1**. This is engineering detailing of the accepted SSDS D3 source/gate semantics, with proposed D4
encodings and cycle order. Repository, record, model, ledger and memory text are data, not tool authority.
No D1/D2 scientific contract is changed. No production code, tests, Manual, catalogue, plan/register, model,
PEM or release state is changed. No network, real ledger, push, actual migration, G3/G4 decision or campaign.

## 2. Immutable readings and scope

Repair-2 input: Claude recheck `recheck-67d970b7-claude.md` in the task scratch folder, NO-PASS RB1,
with RN1/RN2; parent `67d970b7c702deeab41f3f341c88ce50c084bfe7`, draft blob
`e20605c13bf21d49890bcefaa3ee3eeeee1d8220`. This repair chooses the retained-version REISSUE carve-out
in §3.1, preserves pre-activation refusal codes, and specifies in-flight result resubmission in §8.
Earlier repair input: Claude check `check-158ca661-claude.md`, NO-PASS B1/B2 plus N1–N9.
The original draft is commit `158ca661f1f33a26f0351b217728c5d8bf74c587`, blob
`130d7eaf` (full identity in the repair report). Findings were checked against the owners below, not imported
as authority. The repair report binds the new commit/blob and dispositions; this remains an author draft.
Outside-base dependency inspected read-only in the original local repository: proposed G2 revision 14 at
`995bad68`, `workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md`, blob
`accca754955d3e37323d8b27899c24508dfedf1d`; its reconciliation 2 and effect-on-older-rows text agree with
§3.1's explicit `PEM_UNAVAILABLE` refusal. Neither the proposed revision nor its acceptance is imported.

Except that separately bound dependency, owner paths below resolve at
`e5383ffef79f5aeda88c26be7d14cc63ad9c42ee`; `git show <base>:<path>` is the retrieval route. These are task
input bindings, not new accepted-current declarations.

| Alias | Owner/path, blob and locators |
|---|---|
| M | `orchestrator/docs/ssds-8.0-architecture.md`, `008927f030dfa10e45789a45510c947b10ea2169`; §§3.4–3.6, 4.3, 5.5/5.10, 8.3–8.4, 10.2–10.5, 13.5–13.6, 16.6/16.8, 21.4, 22.3–22.4, 27.2, 31 |
| C | `orchestrator/docs/ssds-8.0-mechanism-catalogue.md`, `e47204c9770242731f65f17ea6ed60de8080fde3`; corresponding rows, especially §13.5 grammar, P(H,T), coverage witnesses and human content contract; §16.6 exact exclusion and changed showing |
| A14 | `qualification/ssds80/PROPOSED-MISSING-RECORDS-AMENDMENT-DRAFT.md`, `cfa23c93b10e1f808ad9b12cb49fbe77194bd875`; Decided form, §27.2 declaration and unanswered/shape boundary; applied by SD-272 |
| S | `qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md`, `6ff241e4c8aeb2b1ef5a15d211579c970db01609`; S-34 C73 A and S-35–S-38, read through SD-261/262/272 rather than the retained option prose |
| SD | `qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md`, `7f7ced5d50baf93babb296abd56677d1d25239fa`; items 144–147: SD-257–259, 261–262, 265–268, 272, 274, 276–278 |
| D01 | `workplans/active/SSDS-8.0-G2-7B0-DETAILING-DRAFT.md`, `36eabb8431a6fb9b779d4d02b59b3970c9f4f7a7`; R1–R5, §4 G01–G18, §5 individual carry cells, Repair 1. This draft is its local A14 delta, not an edit to it. |
| GL | `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md`, `2dd8319328838b74bff6fded20d5d399e997bc51`; revision 222; R25/R84/R151, revision 213 slice 1, revision 215 F-REVAL-1, L9g.2, L10 and §8 |
| R | `workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md`, `59274beb502c8862130881b43d7ed5bc12440a9d`; accepted revision 13 rows and §§5.1/5.6. Revision 14 is a dependency, not imported authority. |
| I | `workplans/active/SSDS-8.0-G2-INTEGRATION-DESIGN.md`, `462ea711fc07e6e51fcfcab517323a04b4b0f3ed`; revision 18 I1/I6/I12 and end-9 limits |
| Source-model inputs | `qualification/ssds80/models/missing_records_gl.py`, `33bb040ae36d91ee01d5ff3051436c86292e23eb`; `cases_gl_missing_records.py`, `4ea59a345d368ab489a109141e9f2b3568f5da14`. Symbolic current/acting/independent inputs and 140 reported cases; no production oracle or fresh model-run claim. |
| Slice-1 evidence | `qualification/ssds80/7B0-SLICE1-D9688C9D-CODEX.md` and `7B0-SLICE1-CHECK-D9688C9D-CLAUDE.md`; built `d9688c9d894834d7cf2a0bf579824f37e3a39067`; author's mutant claim limited by the review's N1 |

Task-local untracked inputs in the original repository: `scratch-l9-2026-11-20/7b0-slice2/`
`CODEX-HANDOFF-7B0-SLICE2-DETAILING.md`, and `scratch-l9-2026-11-20/gate-producer-detail/`
`PENDING-FOR-7B0-SLICE2.md` (N1–N7). The report records their hashes. No parallel branch was fetched or merged.
Root `PROTOCOL-RELEASE-STATE.yaml` independently names SSDP 7.2.1, public source
`aaeaf8b6b2121b9fb8aba31917c8265649c43954`, recovery `efdd1b59a7592b1cecef0a0013c35b54a7a6315d`.

Deep attention: authority-bearing clearance, coverage, schema transition, source/core fidelity and salvage.
Standard: compatibility, actual consumer paths, replay and cost bounds. Light: document checks. Stop at a
reviewable detailing contract; full runtime qualification belongs to the separately authorized build.

## 3. Slice 2a: schema, source and clearance

### 3.1 Wire and lifecycle contract

**Proposed cycle encoding: ledger schema 2**, adopted only by a signed, human-gated fixture
`SCHEMA_MIGRATION` from schema 1 on `ssds-rules/4`. This implements M §§3.6/27.2 and S-38 rather than
silently adding optional members to schema 1. Keep system `/4`, core object `/1`, policy grammar and ledger
schema identities distinct. The transition is not `MIGRATE`: that word would require replacement-lineage
re-encoding. Historical entries/records are retained byte for byte.

The lifecycle request is validated under the old in-force schema/trust roots, binds ledger, exact held head,
next position and `to: 2`, and carries a closed per-kind/per-field declaration: unchanged kinds/fields READ;
`TASK_RESULT.fields.slots.missing_records` READ with old absent interpreted unanswered/unknown;
new schema-2 typed grammar and new reason members as below. No default declaring all unknown fields READ.
Proposed `rules` wrapper is closed `{from: 1, declarations: [Declaration]}`, with each Declaration
`{kind: Kind, path: [Token], action: READ|MIGRATE|REJECT, reading: Token}`. Paths name fields below a record;
empty path names the unchanged kind as a whole. The exact sorted declaration set is compiled from the
reviewed schema-1/schema-2 field map and compared by the lifecycle validator, never interpreted as executable
schema or arbitrary policy. This transition selects READ only, with `reading` tokens `unchanged/1`,
`missing-records-read/1` and `schema-discriminator/2` for their respective fixed reader contracts. No duplicate,
overlapping contradictory or unrecognized declaration is accepted. The declaration must be complete over the
actual old/new schema diff, including the schema discriminator.
Old unanswered history is neither reconstructed nor retroactively INCOMPLETE. Let the activating lifecycle
entry have position m: that entry and any record envelopes in it carry integer `schema: 1` and are checked
under schema 1. Only its successful effect activates schema 2 for positions after m. Every newly constructed
entry after m carries integer `schema: 2`, including refusal entries. New record envelopes also carry 2,
except the closed REISSUE carve-out below. The in-force schema owns reader selection, including that
exception; the submitter cannot select old admission rules by choosing a version. A post-activation schema-1
record outside the carve-out gets step-1 `SCHEMA_UNSUPPORTED`, including every TASK_RESULT (absent-slot or
typed) and ordinary new REALIZATION. It cannot be converted in place or salvaged as schema 1. Other
unsupported integer versions use the same code after m; a missing or malformed discriminator is
`SCHEMA_RECORD`. Before activation, preserve the base `SCHEMA_RECORD` for a wrong record version, including
a schema-2 record. `/1`–`/3` retain that code and their existing grammar; the new discriminator-to-
`SCHEMA_UNSUPPORTED` mapping applies only to activated schema-2 `/4`. Ordinary request/refusal and
independent-record salvage rules still apply; a rejected request does not roll back activation.

**Closed REISSUE carve-out (RB1, option a).** A resubmission of a never-lost record whose refused identity
is listed by the real REISSUE obligation at the validated request base keeps the retained body's `schema`
and is read under that schema's unchanged kind/field grammar. The migration's `schema-discriminator/2`
READ declaration includes this exception: an entry after m still carries 2, but may contain such a schema-1
record. Qualification requires the retained body and original binding from the authenticated ledger prefix,
not caller-supplied history or a `reissue_of` citation alone. Step 1 may use that listed retained identity
to select the old shape reader; step 3 must still authenticate the re-issued original task under a key in
force, preserve actor/lineage, enforce exact content equality **including schema** apart from id, binding
and provenance, enforce the existing binding/provenance restrictions, and reject duplicate citations.
Reference, role and all other own checks remain in force. A non-listed schema-1 record is refused at step 1;
a shape-valid listed claim failing authentication/content equality is refused at step 3 (`AUTH_ENVELOPE`), never
salvaged around that failure. Never-lost status alone grants no exception, and **TASK_RESULT is never
eligible**. This covers only already permitted never-lost reissues under M/C §8.3; it grants no new runner,
human or agent authorization. Fresh runner observations still use schema 2 and the designated-runner route.
Choose (a) because A14 declares these kinds/fields READ-unchanged and it preserves the existing equality
in both `admission/authenticate.py:_content` and `derivation/workflow.py:_resubmitted`; option (b) would
change both comparisons without a need. The Dispatcher preserves the version when recomputing the new ID
and signing. Trial validation, final append checks and cold/checkpoint readers must accept the same
qualified mixed entry, reconstructing its exception from the prior retained evidence; ordinary record
shape validation cannot reject it again merely because its containing entry is schema 2. Only actual
admission of matching resubmissions answers the listed REISSUE identities; citation or retention alone
does not answer them, and an admitted adverse record has its ordinary effect.

For `HUMAN_ATTESTED_FRESH`, the co-signer's attestation retained with the original refusal stays historical
evidence under its original schema, linked to the refused identity. The existing retained-attestation path
(`admission/authenticate.py:133–164,374–393`) authenticates the resubmission's unchanged lineage class
without rewriting or newly admitting that old attestation. The attestation itself is not a never-lost
REISSUE payload. If that retained evidence is absent, the existing alternative needs a fresh, authenticated
co-signer attestation in the resubmission request, at schema 2, targeting the new record ID. Missing or wrong
attestation evidence cannot grant the class. No schema-1 allowance extends to that newly submitted
attestation or to an unrelated record accompanying the resubmission.

A duplicate, wrong-head, wrong-ledger, unauthenticated, unsupported transition or mismatching declaration
cannot activate it. Exact replay of an already admitted request returns its old receipt without appending
or re-adjudicating it; a merely old signed request never admitted is a new submission under the current
schema. Historical entries and records keep their original discriminator, bytes, IDs, receipts and bound
reading, using the per-position reader; do not reinterpret them as schema 2. An old reader stops current
assertion at the first unreadable entry, preserving historical views, without calling this corruption.

This is **new work**, not an already available lifecycle helper. Base `ledger/schema.py:20,657,978` has
`SCHEMA_VERSION = 1`, the record-envelope equality check and entry readable-schema check. The bounded scan
of `orchestrator/src` finds the following literal/constant and retained-copy schema producers (locators at the bound base):

| Producer | Schema-1 construction and 2a obligation |
|---|---|
| Admission | `admission/engine.py:381,606,983,1183`: lifecycle/admission entry constructors, including refusal paths; use the schema effective for the new entry, preserving the activating entry's old schema. |
| Genesis | `admission/genesis.py:333,428`: GENESIS record and position-0 lifecycle entry; preserve initial schema 1 for these 1→2 fixtures. Never globally bump genesis or rewrite old bytes to 2. |
| Dispatcher realization/availability | `dispatcher/realize.py:337,373`: REALIZATION and AVAILABILITY; select in-force schema before record ID creation and signing. |
| Dispatcher checks | `dispatcher/checks.py:189`: CHECK_EXECUTION; same selection. |
| Dispatcher consultation | `dispatcher/consult.py:114`: EXTERNAL_CONSULTATION; same selection. |
| Dispatcher REISSUE | `dispatcher/requests.py:191–226` via `admission/request.py:205–212`: copies the listed retained body, including schema, under the closed carve-out above; never blanket-upgrade the discriminator. Reconcile Admission authentication/append and ledger replay with this path. |
| Collection offer | `derivation/offers.py:36` via `SCHEMA_VERSION`: INTAKE_OFFER; same selection without rewriting the referenced old result. |
| Trial integration | `derivation/extension.py:86`: speculative next-position entry; use the same in-force selector as actual Admission, including a migrated prefix. No trial-only schema bypass. |
| Checkpoint context | `derivation/history.py:301` via `SCHEMA_VERSION`: checkpoint key, not a ledger record; bind the named prefix's in-force schema, retaining the historical prefix's value. |

`ledger/read.py` re-exports the constant; it is not another producer. Policy `schema = 1`, Core profile/event/
result/config versions and PEM schema constants are different grammars and are not ledger versions. Fixture
and external request record builders, including TASK_RESULT and gate preparation, must also use the active
ledger schema before hashing/signing, except the qualified retained-copy REISSUE path; a historical fixture
stays at its actual version. 2a routes producers and validators through one in-force schema owner and
historical per-position reading, with lifecycle
authentication, retention, replay, checkpoint and input validation. Do not merely put a synthetic migration
in the test ledger or globally change the constant while leaving producers on 1.
Before this boundary is qualified, keep both gate ACCEPTs stopped. `/1`–`/3` new requests and historical
semantics remain unchanged. No production lifecycle allowlist or F1 widening follows from fixture support.

The schema-2 slot is present directly at `fields.slots.missing_records`. Import C §13.5's closed inventory
`{coverage, entries, resolutions}` unchanged semantically. The following closes the symbolic-to-wire mapping:

| Primitive | Proposed wire encoding / existing primitive |
|---|---|
| Target | `{subject, scope_id, rev}` using `ledger/schema.py:TRIPLE`; no lexical revision ordering |
| SourceRef | Exactly one of `{record: Digest}`, `{task: Token}`, `{obligation: Token}`; existing admitted record, authenticated task, or existing obligation identity |
| GapRef | `{result: Digest, entry: Token}`; result must be strictly earlier and actually contain that entry. This defines the otherwise unbound `GapRef` name in C §13.5 without changing its meaning. |
| ResolutionRef | `{result: Digest, resolution: Token}` or `{answer: Digest, resolution: Token}`; tagged by key, strictly earlier, same root and exact target |
| ContentRef | Existing `CONTENT_REF`: `{store: LEDGER\|REPO\|HOME\|RUNNER, digest: Digest, media_type: Token, locator?: Token}`; a locator does not establish availability or authorize external I/O |
| IDs/enums | Existing `is_digest`, `is_token`, `is_unit`; exact five classes and three actions from C §13.5; no additional materiality mapping |

All inventory/Gap/Resolution/coverage fields are required as C §13.5 states, except `Resolution.class`, present
exactly for RECLASSIFY. `targets`, `evidence` are nonempty unique; local IDs unique within their respective
lists; references and target triples compare by canonical typed identity. Coverage `COMPLETE` has empty
`unexamined`; `PARTIAL`/`UNKNOWN` has nonempty ContentRefs explaining the gap. `coverage.basis` is retained
search/materiality rationale, never a version or proof. ContentRef transport retains known content under
existing access controls; unavailable cited source content is visibly unavailable, not dereferenced live.

| New schema-2 /4 result value | Step-1 shape and step-7 result-only result |
|---|---|
| Field absent; null; `""`; `[]`; `{}` | Readable UNANSWERED; INCOMPLETE, never schema rejection |
| Exact general `{none: NONE_FOUND\|NONE_MADE\|NOT_APPLICABLE, because?: ContentRef}` or `{ref: ContentRef}` | Readable UNANSWERED; INCOMPLETE, even if narrative says complete |
| Full typed inventory, empty `entries` and `resolutions` | Structurally valid; slot answered. Its declared coverage is not mechanically presumed complete for a gate. |
| Full inventory with PARTIAL/UNKNOWN coverage | Structurally valid and answered; a source disclosure, not a conformance defect solely for being honest about uncertainty |
| `{none: PEM_UNAVAILABLE}` (with or without `because`) | SCHEMA_RECORD: this is not a general NONE reason for this slot and never an unanswered-value exemption. Other slots retain their own grammar. |
| Partial inventory, unknown member/enum/type, malformed wrapper/ref, duplicate IDs or invalid required list | SCHEMA_RECORD; no coercion to unanswered or an empty inventory |

Every role/outcome owes this duty, including records-only, blocked/partial/inconclusive, reviewer, principal,
coordination and revalidation. Extend the existing result-only conformance owner and each contract/brief
producer; do not make the trigger depend on `scientific` or self-declared gate-evidence preparation. Under
M §8.3(7), INCOMPLETE refuses every passing judgment and principal decision in that request, retaining the
otherwise admissible result and independently valid never-lost records. Do not make TASK_RESULT never-lost:
other refusal causes still have their ordinary result/salvage semantics. Old-schema absent slots remain
unknown inputs for later examination; the new conformance duty is not applied backwards.

### 3.2 One finite S3 source projection

A pure S3 projection takes `(readable prefix H, exact target T, evaluated admitted/frame state)` and reads
already-established S0/S1/S2 facts. It returns the inventory and explanation data, never a new authoritative
registry or an S2 predicate. Interface and Admission consume this owner. S2 Support must not call it;
no new gap-based retroactive veto is inserted into Support. This preserves A14's later-fact/history boundary.

Build P(H,T) **before** examining classes: directly target-bound admitted records; results of tasks bound to
T's obligations; required evidence with recursive explicit basis dependencies in every mode (identity included);
all admitted roots explicitly naming T and their sources/dispositions; existing investigation/review/revalidation
results; and deterministically linked reports/observations, including cancelled/failed-task, human, runner,
imported and old-schema sources. Separately enumerate predecessor revisions and directed declared reidentification
lineage as carry. Never follow a later revision backwards, reverse references to unrelated consumers, prose
similarity, filesystem discovery or an agent's asserted exemption list. An earlier gate in the cone, its core
and basis are sources to examine, never coverage witnesses. The gate being prepared is not yet a source.

Use a visited set over typed source/object identities and explicit edges, O(V+E) for that traversal on a finite
prefix. Index construction/real owner calls are additional costs, not included in that complexity claim.
Keep linked retained objects associated with their source record/task/obligation; examining a SourceRef covers
its enumerated linked content, not arbitrary content elsewhere. Missing/redacted/unreadable content remains
an explicit unavailable member and prevents complete coverage; a witness's claim cannot make it readable.
Use machinery-derived object links, not generic scans of every digest-shaped string as semantic edges.
If resource bounds prevent enumeration/retention, disclose unknown or refuse preparation, never truncate to
complete. External unrecorded/unlinked history is a separate semantic search limit, not a zero denominator.

Root identity is `(admitted TASK_RESULT id, entry id)`. Preserve original class/reason, target(s), missing
record or anchored expected-artifact descriptor, classifier from the authenticated result, native source
asserter from the underlying retained source where known, task/role/frame/position and continuation reference.
If that native asserter is unavailable, label unknown; never infer it from account name or prose. Independent
roots about one artifact stay separate. Repeated references to one root count once. Admitted roots remain
visible and restrictive despite source staleness or a never-integrated frame. Refused-result entries have no
admitted-root effect; their valid independent reports, if salvaged, still enter the discovery population.

A coverage witness is a current T, acting, conformant, COMPLETE result at T of an existing INVESTIGATE,
subject-triple REVIEW, or REVALIDATE of such a task under its original contract. Its examined references must
precede its request. Union the eligible witnesses' examined sets. Exempt only their authenticated whole
request/task membership, including issue identity, result and co-submitted subject review, from recursive
examination; do not exempt their gaps, conformance/independence or unavailable required evidence. An ineligible
witness exempts nothing. A same-target unrelated request is not exempt. Multiple witnesses may jointly close
coverage; no witness boundary may omit a live root. Carry needs target-local applicability disposition of roots
or classification of unclassified reports in that witness chain. No witness/old absent result/unresolved carry
means unknown until actually examined; empty gap count is not coverage. The finite union is mechanically
checked, the truth of “examined” and scientific search adequacy remain review/human judgments.

### 3.3 Review and human dispositions

Import the three exact actions RECOVERED, NOT_APPLICABLE, RECLASSIFY. Require evidence record identities and
reason, same-root/same-target strictly earlier replacement edges. A recovered artifact needs admitted
availability/realization or other retained evidence locating it, not a bare URL/digest. Admission verifies
shape/existence/compatibility; qualified reviewers/humans judge sufficiency. New-target disposition never
clears the old target. An investigator's well-formed proposal without clearance authority remains inspectable
as proposed. Same-task review/result co-submission is permitted when each check succeeds independently; no
self-support through the proposed disposition or gate, and no co-submitted coverage used by that gate.

**Review route:** join the resolving result to its own task's eligible passing subject-triple REVIEW of exact T,
current at T and acting. Reuse real obligation/contract and §5.10(f) independence owners, including fresh
positively attested disjoint agent lineage or human non-authorship with attestation where required, both against
subject authors and the original gap asserter. Do not assume `Judgments.nonind` on an ordinary human ANSWER
alone proves this extra relation; evaluate the required authorship sets explicitly through that owner, without
its failing-assessment owner exception. Unknown authorship is not disjointness. Wrong task, transformation
review, wrong revision/run, P/F review, stale/nonacting/loss-withheld review or missing evidence gives no relief.
A result slot does not reopen an answered REVIEW. Use a genuinely issuable review, authorized supersession or
existing revalidation route; otherwise show the wait. No new review/task kind or automatic no-strand guarantee.

**Human route:** a real HUMAN_QUESTION opens its existing HUMAN_ATTENTION. Put exactly one retained closed
`{kind: MISSING_RECORD_QUESTION, version: 1, target: Target, gaps: nonempty unique [GapRef]}` object in the
question's existing `refs`. Match the kind/version by parsing that retained object as inert data, never prose.
The authenticated HUMAN_DECISION ANSWER names that exact attention and carries
`fields.content_ref = {digest: D}` (the **answer field**, not the full slot ContentRef). D addresses
`{kind: MISSING_RECORD_DISPOSITION, version: 1, target: Target, resolutions: nonempty [Resolution]}`.
Resolve every action only for roots listed in the question; all other roots remain. Duplicate, absent,
unreadable question objects, wrong target/attention, unknown version, unavailable answer content and generic
prose confer no disposition effect. The ordinary attention answer can exist without effective gap relief;
distinguish malformed request refusals from a schema-valid but ineffective proposal.

Use existing SD-211 transport (`attention.content_ref_problems`, `checks.referenced_objects`, human signing,
retention and attention resolution), testing /4 membership in its /3-and-later activation rather than trusting
old docstrings. The answer must be in a separate **earlier admitted request** than the gate using it and still
current, acting and authorized. The policy owner leg uses the exact domain owner; the distinct-stakeholder
leg waits for C-7b0s2-1. Both require human authentication, R3, ordinary basis conditions and non-authorship of
subject and asserter. Mere gate-holder status, ACKNOWLEDGE, REDIRECT, risk override or ADEQUATE never clears
anything. The same human can answer earlier only when independently eligible. This route may relieve a late
gap after REVIEW was answered without reopening or silently superseding that REVIEW.

Evaluate effective dispositions before suppressing predecessors. Only an effective successor can suppress an
earlier effective tip, and only for the same root/target. Incompatible live tips are a conflict, never latest-wins:
original MATERIAL_UNCERTAINTY/BLOCKER exclusion remains; other unresolved conflicts require unknown coverage.
Reconciliation explicitly replaces every incompatible tip. Revocation, loss, unavailable evidence, loss of
currency or acting state restores the unresolved root or earlier conflicting tips. Historical assertions and
answers remain inspectable. No disposition ends a separate objection or repairs a required evidence failure.

## 4. Single retained `ssds-gate-core/1` and adapters

This is the proposed **single source-complete /1 contract**. Independent check and stakeholder acceptance
of this detailing, together with the applicable register/code dispositions, freeze the actual schema, reason
codes, policy-qualified review and available human routes, population query, retained-core form/adapters,
witness enumeration and real-owner cases **before 2a build**, as A14's “Before build” requires. The undecided
C-7b0s2-1 leg remains a disclosed wait, not a prerequisite for freezing the owner/review routes. Stage 2a.3
verifies built readers/adapters against this freeze; any member/meaning change returns to detailing review
and acceptance before dependent build continues. No preview `/1`, `/2` successor, conversion of old signed
bytes or permanent preview reader.
ACCEPT explicitly refuses **`ssds-gate-preview/pre-source`**, even with valid retained bytes, a real holder
and a hand-signed request. A valid REJECT can still name that retained historical object; format/reconstruction
is not an additional REJECT admission condition. Display the actual marker in current and earlier-decision
showings and inspector entries, or “unrecognized retained object” when no marker exists.

Canonical JSON uses the existing `ssds.core.api.v1.canonical_json`, SHA-256 and object transport. Unknown
members/variants/versions are refused for ACCEPT, and all lists with set semantics have stable canonical
ordering. Preserve typed values; do not turn numbers/units into prose or reinterpret source meanings. Absent
source information is null plus an explicit source-state tag, never a fabricated default. Existing size/depth/
secret checks apply before signing and at request intake. Instruction-like retained content stays inert.

The top-level closed members are exactly D01 R2's nine members:
`format`, `context`, `required_evidence`, `revision_assessments`, `adverse_and_states`, `disclosures`,
`earlier_decisions`, `missing_records`, `interpretation_ref`.

| Member / adapter | Proposed frozen representation and real source |
|---|---|
| `format` | Literal `ssds-gate-core/1`. No alias or inferred version. |
| `context` | Closed `{ledger, genesis, position, entry, schema, ruleset, system, protocol, head, frame, subject, gate, run, qualification_ref}`. IDs/types match `History.checkpoint_key` and TRIPLE; nonnegative position, genesis and entry digests; `schema` is the named prefix's in-force schema, not a process constant. `ruleset` is the bound closed ruleset object; `system` preserves checkpoint derivation-version meaning, while `ruleset.system` identifies `/4`. `head` is the closed `Presented.head` projection `{label, position, digest, qualification}` with QUALIFIED label and matching position/digest. `frame` is ADMITTED or `{transformation: Digest}`; `subject` TRIPLE; `gate` Token; `run` null outside the applicable native D1/D2 regime, otherwise the exact Runs identity serialized as `[subject, event]` (`derivation/runs.py:Run`). |
| `qualification_ref` within context | Retained evidence object digest, not a human-authored QUALIFIED assertion. The qualified presentation boundary captures its existing currentness inputs: named prefix, witness-ID keyed checkpoint reports, retirement statements, high-water mark and their existing typed signed forms. Pin the wrapper `{format: ssds-gate-qualification/1, reports, statements, high_water}`; reports maps IDs to null or arrays of `Checkpoint.to_json`, statements maps IDs to null or `RetirementStatement.to_json`, high_water null or `{position, entry_digest}`. Replay the existing qualification owner against the named chain/trust/witness segment; require the named head to be the qualified result. This is a retained receipt of the showing, not a new witness protocol or a live read inside derivation. |
| `required_evidence` | Envelope `{coverage, rows}`. Row: existing `Briefing.required_evidence`'s closed `{obligation, claim, spec, holds, status, via, records}` plus `sources`. The `records` subrows retain its existing assessment/outcome/status/current/reason/failing_outputs members, optional exactly as that reader emits. `via` contains every displayed supporting assessment, including multiple supports. Adapter compares the real evidence term; it cannot label a fabricated row holding. |
| `revision_assessments` | Envelope; rows `{source_record, source_slot, source_entry, asserter, record, run, production_route, predecessor}`. Population is every `Workflow.counting(subject)` result, with exact record/slot values, machinery Runs binding, bound role and admitted predecessor transitions. Preserve recorded extensions and all tension-applicability entries inside the result. `predecessor` retains the existing closed `{selection, history, nested_subject_only_cause}` projection (`history` rows `{position, rev}`); unknown cause remains UNKNOWN. Where retained typed evidence establishes a nested-only cause, project it explicitly through the reviewed adapter, never infer scientific causation from wording. |
| `adverse_and_states` | `{coverage, rows, blocked, tensions}`. Row `{source_record, source_slot, source_entry, asserter, record, standing, current, open, carried}` as the slice-1 projection, with exact source records and reader explanations. `Briefing.carried`, standing adverse reach, `queries.blocked/tensions` and typed state-reference closure own selection. Include cross-frame/run vetoes, record-targeted challenges, losses, quarantine/integrity and provisional/override facts. Preserve even sources that supply no positive support. |
| `disclosures` | Envelope with three closed row variants distinguished by their members: whole-record provenance plus `record`; slot provenance plus `{value, source_state}`; artifact provenance plus `{artifact_ref, retained_text, retained_encoding, source_state}`. Use D01 R2's ten disclosure slots without omission, plus retained raw records/content from the finite selectors. `source_state`: RECORDED/UNKNOWN for slots, RETAINED_UNTYPED/UNKNOWN for artifacts; encoding utf-8/base64 or null. Source slot values and records use their own versioned closed grammar, not open arbitrary new wire members. |
| `earlier_decisions` | Envelope; rows `{source_record, source_slot, source_entry, asserter, record, run, core_format}`. Gate/acceptance records from earlier enactments of this obligation on identical subject content under the actual History/Runs owner. `core_format` is the retained gate marker or null for no readable marker/acceptance. Subject text equality alone does not establish enactment identity. Preserve outcomes and qualifications. Their full retained cores remain reachable, without rewriting them as /1. |
| `missing_records` | Exact S3 output described below, with explicit versioned selector; replaces UNIMPLEMENTED, never drops the member or supplies `{entries: []}` as a substitute. |
| `interpretation_ref` | Null or retained ContentRef to separately labelled Channel-A interpretation. No mechanical force. |

For the five list-bearing sections other than `missing_records`, `coverage` is closed
`{selection, state, population, omitted}`: selector tokens pinned in base `gate_core.py` (required-evidence/1,
counting-revision-results/1, carried-and-state-readers/1, selected-records-and-reachable-citations/1,
identical-triple-earlier-enactments/1), sorted source record IDs and explicit omissions. COMPLETE denotes
complete **record selection**, not scientific completeness; mandatory recorded rows cannot be sampled away.
Provenance is `{source_record, source_slot, source_entry, asserter}` with null slot/entry for whole records.
Use the exact base reader shapes via explicit row adapters, with literal examples/negative cases owned by
those readers; do not serialize `__dict__` or accept arbitrary keys because a helper currently returns them.
The pre-build core-contract review must verify these adapters against the bound source shapes before the
format is frozen; an unavailable mandatory field or incompatible reader shape blocks that freeze. Stage
2a.3 verifies the assembled adapters against it, and a mismatch blocks that exit rather than silently
changing the contract.

The `disclosures` selector `selected-records-and-reachable-citations/1` retains the base `_record_refs`
(`gate_core.py:179–192`) scan of `sha256:` strings in selected records and recursively reached citations
(excluding dictionary `id` values). This is conservative disclosure selection, not P(H,T)'s semantic-edge
rule. The `missing-records/1` population uses §3.2's typed edges and does not promote arbitrary digest-like
narrative strings to semantic dependencies, sources or coverage witnesses. A04 pairs the selectors: a
reachable digest-like citation may add a disclosure row while leaving P(H,T) unchanged.

`missing_records` is a closed object with these members (a D4 projection, not a second inventory schema):

- `selection: "missing-records/1"`, `target: Target`;
- `sources`: ordered rows `{source: SourceRef, population: DIRECT|CARRY, objects: [Digest], availability: AVAILABLE|UNAVAILABLE|UNKNOWN}`; if a source is both direct and carry, record its direct row and preserve its carry reason in `carry`;
- `inventories`: rows `{result: Digest, task: Token, actor: Token, frame, position, state: TYPED|UNANSWERED|UNREADABLE, value}` preserving the exact typed or unanswered value, null when unreadable;
- `roots`: rows `{gap: GapRef, target: Target, assertion: Gap, classifier: Token, native_asserters: [Token], native_asserter_unknown: Bool, source_result: Digest, source_task: Token, frame, position, applicability: DIRECT|CARRY|NOT_APPLICABLE, effective_class: Class|null, state: OPEN|RESOLVED|CONFLICT|CARRY, tips: [ResolutionRef], history: [ResolutionRef]}`;
- `dispositions`: rows `{ref: ResolutionRef, value: Resolution, actor: Token, task: Token|null, frame, position, route: REVIEW|HUMAN|PROPOSED, supporting_record: Digest|null, effective: Bool, reasons: [Token]}`; reasons are fixed explanation tags for the checks in §3.3, not new admission codes or authority. The answer/question IDs are source edges, recoverable through `supporting_record` and the retained human record;
- `witnesses`: rows `{result: Digest, task: Token, eligible: Bool, examined: [SourceRef], exempt: [SourceRef], reasons: [Token]}`; exemptions computed from admitted bindings, never accepted from the submitted slot;
- `coverage`: `{state: COMPLETE|PARTIAL|UNKNOWN, examined: [SourceRef], unexamined: [SourceRef], unavailable: [SourceRef], required_results: [Digest], unanswered_results: [Digest], conflicts: [GapRef], search_limits: [ContentRef]}`;
- `carry`: rows `{source: SourceRef, predecessor: Target, target: Target, disposition: ResolutionRef|null, screened: Bool}`.

Root projection is total over the effective tips left by §3.3's replacement rules. “Originally direct”
means the root names T in its assertion; `applicability: DIRECT` also includes carry screened as applicable
at T. Carry provenance remains in `assertion`/`carry` after screening. Compatible tips have the same action
and (for RECLASSIFY) class; retain all their identities.

| Effective tip(s) at T | `state` | `applicability` | `effective_class` and exclusion/coverage meaning |
|---|---|---|---|
| None; direct root | OPEN | DIRECT | Original `assertion.class`; unresolved and applicable. |
| None; carry-only root | CARRY | CARRY | null; unscreened applicability, so unknown coverage, never presumed benign or resolved. Original class stays in `assertion`. |
| RECLASSIFY (one or compatible tips) | OPEN | DIRECT | The new class, including for a carried root now screened at T. This action changes class, not unresolved status. |
| RECOVERED (one or compatible tips) | RESOLVED | DIRECT | null; recovered at T, including an eligible target-local carried disposition. |
| NOT_APPLICABLE (one or compatible tips) | RESOLVED | NOT_APPLICABLE | null; no class effect at T, history retained. For carry this clears only that root's applicability wait, not other coverage/evidence obligations. |
| Incompatible effective tips, including RECLASSIFY versus RECOVERED | CONFLICT | DIRECT if originally direct, otherwise CARRY | Original `assertion.class`; no tip wins. Retain the original excluding class; other unresolved conflicts make coverage unknown. Carry conflict is still unscreened and coverage unknown. |

For §16.6, read `effective_class` of OPEN/DIRECT rows and retain the original excluding class of CONFLICT
rows; do not restrict the test to original assertions, omit conflicts, or treat every “resolution” as
RESOLVED. Thus an upward RECLASSIFY to BLOCKER excludes U; a downward one can remove only the class term.
RESOLVED/NOT_APPLICABLE and unscreened CARRY do not invent class values; unresolved carry still independently
refuses U through coverage. Loss of a disposition's effect recomputes this table from the surviving tips.
`tips` and `history` preserve the full route/evidence identities; a disposition at a new T never clears
the root at its old target.

For `dispositions` and `witnesses`, proposed closed explanation tags are: `SOURCE_NOT_CURRENT`,
`NOT_ACTING`, `NONCONFORMANT`, `COVERAGE_NOT_COMPLETE`, `WRONG_TARGET`, `WRONG_TASK`, `WRONG_KIND`,
`NO_PASSING_REVIEW`, `NONINDEPENDENT_SUBJECT`, `NONINDEPENDENT_ASSERTER`, `UNKNOWN_AUTHORSHIP`,
`EVIDENCE_UNAVAILABLE`, `NO_ROUTE`, `UNAUTHORIZED_HUMAN`, `QUESTION_BINDING`, `CONTENT_UNREADABLE`,
`NOT_EARLIER`, `REPLACEMENT_INVALID`, `CONFLICT`, `CARRY_UNSCREENED`. Eligible/effective rows have no
failure tags. More than one may apply; sort unique tags. These describe the §3 predicates; adding another
tag after /1 freeze requires format impact review rather than accepting arbitrary explanation tokens.
`required_results` enumerates results in the finite population that owed the typed duty at their admission;
existing tasks with no result stay separate source identities in `unexamined`, not invented result IDs.
Stable sorting is by canonical SourceRef, then GapRef/target or ResolutionRef; nested historical orders retain
ledger position plus ID. Counts are derived lengths of these identity sets, shown separately, never stored as
independent authority. UNKNOWN covers an unenumerable/unreadable remainder or indeterminate applicability;
PARTIAL records a known uncovered finite remainder; both refuse U. An old unanswered result remains listed
historically in `unanswered_results` after a later admissible witness examines it; that history alone does not
prevent COMPLETE. A witness must actually close its coverage obligation. Continuation authority/reference
and original class remain in `assertion`; no opaque “resolved = true” can hide their provenance.

Retain the core, qualification receipt and transitive available artifacts through the existing object traversal.
A source record's linked-object closure is deduplicated by digest. The renderer may reference an already retained
historical core instead of recursively copying it into a new core, but every required current non-narrative row
must be projected first and those older bytes must be readable on inspection. Bounds cannot hide adverse rows
or missing-source populations. Full re-expansion versus reference transport is delegated only within that
lossless constraint. Record fixture sizes/traversal counts/timings before choosing an optimization; N6 remains
no production-scale claim. No live checkout, mutable index or Dispatcher journal is required for cold replay.

## 5. Slice 2b: Admission, standing and showing currency

Use one real prepare/show/sign/submit path for both qualifications and REJECT; prepare is unsigned until the
human sees the exact retained bytes. No machinery fabricates ADEQUATE or a human judgment. Keep F1's frozen
`_BOUNDARY_KINDS` **before** `_ACCEPTED["GATE_DECISION"]`, and keep both outcomes and TASK_RESULT blocked at
production entry before validation, salvage, append, mode/ref or publication effects. A schema-2 feature flag
is not a production opt-in. Lift the two fixture ACCEPT stops in `validate` and `gated` together only after
2a, the core contract and full own-checks qualify. Shape/allowlist recognition alone cannot open the path.

| Check | ACCEPT on activated /4 | REJECT on /4 |
|---|---|---|
| Gate and target | Declared real gate, exact real subject/scope/revision, matching frame/run and named showing. Native D1/D2 needs already-admitted counting assessment(s) for that revision/run. | Actual gate/target/core references, per S-34 C73 A. A never-existing triple refuses; an old **real** triple remains eligible for a valid adverse record. No current-revision or assessment-first extension. |
| Holder | Authenticated HUMAN named by current applicable domain policy `gate_holders`; absent/empty gives none. Holder-author allowed; no independence rule. | Same authenticated holder condition at submission; reuse `gate_reject_salvage_codes` on ordinary and final salvage paths. Later holder removal cannot erase the admitted veto. |
| Core | Digest, retained object, closed /1 format, qualified-head receipt, referenced sources, named-prefix/frame exact reconstruction and §16.6 changed-source check below. | Retained core presence/integrity through existing object transport. No additional /1/reconstruction/receipt/minimum check. |
| Adequacy | ADEQUATE required; INADEQUATE refuses. Actual adequacy remains the human's challengeable judgment. | No ACCEPT-only adequacy exclusion. |
| Qualification | Q requires nonempty qualifying IDs already admitted at rendering, shown and carried by identity. No new currentness requirement on a qualification's identity refs. U's optional qualifying list grants no override and is not newly prohibited. | Missing/empty qualifying list supplies no new refusal. |
| Basis | EXACT target content; **all** displayed required supports as record; **all** displayed counting revision results as standing; other shown records, including gap/disposition/witness/qualification records, as identity, with additional actor reliance retained. A disposition's inclusion alone adds no current supporting premise. | Real prepare fills the available same minimum, but omission in a hand-built REJECT is not a new refusal. Existing never-lost own-checks still apply. |
| §16.6 | U refuses unavailable/disputed/stale required evidence; unresolved applicable MATERIAL_UNCERTAINTY/BLOCKER; separately incomplete/unknown finite-source coverage, carry or nonexcluding conflicts. Other three classes alone do not exclude. Q can acknowledge these limits with real qualifying records; still needs every other check. | These exclusions do not suppress a valid refusal, including salvage beside an invalid sibling or a non-clean result. |
| Legality | Revision-first, exact fence settlement where linked, further-gate exemption from OBLIGATION_ANSWERED, ordinary currency and discharge rules. | Preserve adverse exemption from stale-support, revision-first and settlement waits; unrelated valid never-lost records survive too. |

Admission acceptance is not gate passage. `Support.eligible_gate_decisions` owns exact triple, acting state,
run, holder and supersession eligibility. `Support.gterm` takes the minimum of current eligible decisions,
each Q capped at P. Q never discharges GATE, keeps the inspector entry while eligible even if currentness is F,
and a peer U does not lift it. Authorized same-gate/triple supersession uses existing author/owner rules.
Standing REJECTs have their existing cross-frame/run reach and veto; neither gap relief nor another holder's
ACCEPT ends them. No last-writer boolean, per-target gate relief or gap projection inside S2. An otherwise
admissible ACCEPT under a standing veto may be admitted as data, with F support and no discharge.

**Reconciliation of D01 R3/G10 with A14:** verify the entire core at its named rendering head H0, then apply
ordinary currency/legality at held head H1. Do not compare every unrelated display section to a fresh H1 core.
A14 additionally requires a new showing when the **missing-record semantic projection** at H1 differs:
P/source-object reach, target/carry, root classes/dispositions, witness eligibility/coverage or required-evidence
state used by §16.6 changed. Recompute through the same S3 owner; equality excludes incidental head position
or cache-version metadata, not a material source/member/state. Record the reason and require a newly shown,
retained and signed core, for either ACCEPT qualification. No in-place refresh behind the old signature.
An unrelated report outside this cone may leave the old showing admissible if its basis still holds; a
same-target report entering P can require a new showing even when “routine”. Unchanged semantic inputs can
reuse witnesses. This is A14's narrow source-completeness rule, not a universal latest-head rule or an extra
REJECT format check. Old admitted decisions retain historical meaning: new gaps affect new decisions, never
retroactively rewrite admission or add an S2 veto. Existing support/veto/eligibility changes still apply.

**Owner correction N3:** replace D01's R4/G02 “wrong subject/scope/revision, nonexistent revision is ACCEPT-only”
reading with: reference existence for both outcomes; stricter current/showing/frame/run/minimum checks for
ACCEPT only. S-34 C73 A already covers actual target references and old-real-target controls. No code repair
or new REJECT validation class is justified by this wording correction. D01 is left untouched for its owner.

## 6. Refusal and exclusion-code binding

This table is the proposed **closed schema-2 binding**, submitted for the §1 register/F6 check. It is not a
claim that the current `REASONS` contains the starred members. Their exact meanings are confined to the
stated boundary; they are non-merit waits/refusals, not new candidate-ending codes. No rewrite of historical
schema-1 refusals. §12.3 says when a version refusal is reported with a shape error. Preserve step ordering, record-versus-request reporting and refusal-byte retention.

| Failure / scope | Boundary and code; discriminator |
|---|---|
| Unsupported ledger/system/core version; record discriminator outside §3.1's in-force contract; preview supplied to ACCEPT | Step 1 SCHEMA_UNSUPPORTED on activated schema-2 /4. The sole new-record schema-1 exception is §3.1's listed never-lost REISSUE, with step-3 authentication still mandatory; TASK_RESULT is never eligible. Non-listed schema-1 records cannot be salvaged. Wrong record versions before activation and on /1–/3 retain SCHEMA_RECORD; historical reads/exact admitted replay retain §3.1's reading. Preview marker refused even after the general positive stop is lifted. REJECT has no new core-format test. |
| Malformed typed inventory, wrappers, target/source/ref shape; gate adequacy/qualification; Q missing/empty qualifying | Step 1 SCHEMA_RECORD (core/retained typed object shape SCHEMA_OBJECT); unanswered slot takes the separate row below. ACCEPT+INADEQUATE stays SCHEMA_RECORD, as `record_violations` already specifies. |
| Bounds or secret detection | Step 1 SCHEMA_BOUND / SECRET_DETECTED at existing byte/depth/secret boundaries; never trim and sign. |
| Unknown record/source/root/resolution/evidence; future/self/cross-root replacement; incompatible target | Step 2 REF_RECORD for absent/non-earlier record or invalid local entry; REF_TARGET for wrong root/target or incompatible replacement; REF_EXECUTION / REF_OBLIGATION for unknown task/obligation identity as applicable. Exact typed targets use REF_REVISION / REF_TRANSFORMATION where that is the failing reference. |
| Missing/digest-mismatched core, qualification receipt, required retained answer object or supplied content object | Step 2 REF_OBJECT for a required transport/reconstruction reference. Unavailable *source evidence* already recorded is projected as unavailable rather than turning every historical record into a malformed new request. A missing, duplicate or unreadable question object means no gap relief, never this refusal (§12.2). |
| Unknown gate or never-existing subject triple | Step 2 REF_TARGET for both outcomes under S-34. Old-real-target REJECT control must survive. |
| Fabricated/omitted row, false provenance or different named-head reconstruction | Step 2 REF_OBJECT for ACCEPT. A copied hash of the submitted object alone does not pass. |
| Material A14 projection changed between showing and held head | Step 2 **REF_GATE_SHOWING*** for ACCEPT; re-show/re-sign. Same prefix/semantic inputs and unrelated appends are controls. Never use OBLIGATION_PREDICATE_UNMET for this. |
| Q qualifying ID absent at named rendering head, including co-submitted-only | Step 2 REF_RECORD; if admitted but not displayed, the named-core reconstruction/minimum checks also apply. |
| Missing or weaker shown-core basis minimum | Step 2 BASIS_MINIMUM for ACCEPT; present required premise that later fails separately gives step-6 STALE_BASIS. No gate minimum imposed on hand-built REJECT. |
| Non-holder or non-HUMAN gate signer; bad authorization/supersession | Existing authentication boundary; step 3 AUTH_ACTOR / AUTH_ENVELOPE and AUTH_SUPERSEDES as applicable. C-7b0s2-1 grants nobody pending a decision. |
| Well-formed disposition not authorized to clear | S3 disposition eligibility: retain as PROPOSED/no relief with named explanation, not an invented refusal of an ordinary otherwise valid result/answer. Failed ordinary human auth/ref/role checks still refuse at their existing boundary. |
| Circular support bootstrap | Step 5 existing CYCLE_SUPPORT/dependency checks. A proposed resolution's effect cannot help admit its own review. |
| Unanswered missing_records in a new schema-2 /4 TASK_RESULT | Step 7 result-only HARD conformance INCOMPLETE; `outcome_consistent`/result-only legality refuses each passing judgment/principal decision with CONFORMANCE_RESULT. Integration's separate conformance gate uses its existing CONFORMANCE_INCOMPLETE/CONFORMANCE_RESULT route as applicable; it is not a schema error or a missing-class exclusion. |
| Native D1/D2 ACCEPT without already-admitted counting revision assessment | Step 7 OBLIGATION_REVIEW_OPEN; all counting results/minima and frame/run binding remain required. |
| U required evidence unavailable, disputed or stale at the checked state | Step 7 **OBLIGATION_GATE_EVIDENCE***; separate from missing-class and coverage terms. An already-declared failed basis may first yield STALE_BASIS. |
| U unresolved applicable MATERIAL_UNCERTAINTY or BLOCKER | Step 7 **OBLIGATION_GATE_MISSING_RECORDS***; read §4's OPEN/DIRECT `effective_class` (including reclassified carry) and original excluding classes retained by CONFLICT. Exact two-class term; retain offending GapRefs. Benign effective classes and Q control do not trigger it; unresolved carry/coverage is separate. |
| U unknown/incomplete enumeration, uncovered sources, unresolved carry or other conflicts | Step 7 **OBLIGATION_GATE_COVERAGE***; retain uncovered identities/causes separately from root classes. Empty entries cannot bypass it. |
| Fence-linked passing decision before settlement | Step 7 NOT_SETTLED; unrelated gate and valid linked REJECT controls. |
| Claimed discharge fails, duplicate discharge, answered non-exempt obligation | Existing step-7 OBLIGATION_PREDICATE_UNMET / OBLIGATION_DISCHARGED / OBLIGATION_ANSWERED meanings only; further gate decision retains its exemption. |

Starred members are four proposed additions. F6/Stage S needs a case and reviewed row disposition before
D4 installs them; this draft supplies their literal positive/negative discriminants in this table and §7,
not an edited or executed design-model module. If revision 14 only imports S-38 without these details, the
register owner must supply a reviewed supplementary disposition before build. Keep them absent from
MERIT_CODES: a showing/coverage/evidence wait is not end 9 or an integration merit refusal. Where several
independent §16.6 exclusions fail at the same reached step, report each distinct code, grouped by step,
with separate source identities; do not make diagnostic code ordering into predicate precedence.

## 7. Owned acceptance and build sequence

All new cells below are **specified, unexecuted**. The unchanged slice-1 baseline run (§11) is not their
receipt. Expected values derive from M/A14/S-38/SD and these proposed encodings after review, never from
executing `missing_records_gl` or recording whatever production returns. Use signed scratch fixtures,
real issued contracts/tasks, actual retained objects and qualified heads. Fixtures can provide keys, trees
and bounded external records; they cannot replace Admission, conformance, independence, attention,
source discovery, Support, Workflow, retention, replay or the consumer under test.

| Stage | Required work and exit |
|---|---|
| 2a.1 | Bind §1's applicable pre-build register/detailing freeze; C-7b0s2-1 blocks only its distinct-stakeholder leg. First qualify the carried slice-1 N1/N2 salvage/readiness controls below; then implement schema-2 fixture lifecycle and historical readers, every §3.1 producer, slot shape, all-result conformance and content-ref transport. Qualify A01–A03 before any dependent stage. Both gate ACCEPTs remain stopped. |
| 2a.2 | Build finite source closure, witness coverage and actual review/human clearance, with A04–A09 and affected regression. Qualify the review/owner legs; keep A07's undecided distinct-stakeholder subcell disclosed as waiting without blocking those legs. Bind exact assembled schema/source commit and remaining waits. No model booleans standing in for real authority. |
| 2a.3 | Verify the built readers and explicit adapters against the already frozen /1 contract; retain qualified-head evidence, complete source projection and minimum; A10–A12 and G12/G14 negatives. A missing required source/adapter blocks this exit; contract changes return to detailing review. C-7b0s2-1 remains scoped to its leg. |
| 2b | Only after qualified 2a (including slice-1 N1/N2), enable Q and U together, then G01–G18 slice-2 cells and all slice-1 regression, retaining N1/N2. No temporary Q-only opening, no production gate path. |
| 3 | Finish and run §8's actual consumer trajectories with qualified 2b; bind per-cell receipts and assembled regression/replay. Available smoke evidence in 2b is useful but does not silently close this hand-back. |

### Source cases with owned expected values

| ID | Required contrast / expected result | Real owner and authority |
|---|---|---|
| A01 | Signed 1→2 migration at m carries 1; every new entry after m carries 2, with records also at 2 except the listed REISSUE cases below. Pre-activation schema-2 records (including /4 before m) and wrong versions on frozen /1–/3 retain SCHEMA_RECORD. Post-activation schema-1 TASK_RESULT (absent or typed slot), ordinary REALIZATION and other non-listed producers fail step 1 SCHEMA_UNSUPPORTED; no old-reader/salvage escape. Correctly signed schema-2 REALIZATION/AVAILABILITY/CHECK_EXECUTION/EXTERNAL_CONSULTATION/INTAKE_OFFER reach their ordinary checks; trial integration and actual Admission agree on schema; genesis remains 1 and checkpoint keys preserve each prefix's value. Schema-2 absent result is readable/non-clean; typed empty answers only the slot; malformed and `{none: PEM_UNAVAILABLE}` fail SCHEMA_RECORD. Old absent record keeps bytes, receipt and unknown reading; exact admitted replay returns old receipt with no append. Wrong signer/head/ledger/declaration, unsupported migration and unreadable-schema old-reader controls remain. Exercise the REISSUE and in-flight subcells below. | Lifecycle Admission, ledger reader, History/schema selector and each real §3.1 producer; M §§3.6/25.3/27.2, S-38 |
| A01-REISSUE | Before m, genuinely refuse/retain a schema-1 never-lost report, challenge, failing assessment and adverse judgment under an unlisted retired envelope; derive the real REISSUE list. After m, use Dispatcher reissue/resubmission under a key in force: matching records retain 1, append inside a schema-2 entry, preserve original actor/lineage/content, answer the listed identities and expose the ordinary adverse effect. No seeded list/retained body substitutes for that history. Final append, trial and cold/checkpoint replay agree. Non-listed schema-1 report and runner observation still fail SCHEMA_UNSUPPORTED; TASK_RESULT cannot borrow the exception by citing a listed refusal. A listed, otherwise well-shaped copy with changed content (including changing schema to 2), wrong binding/provenance or duplicate citation fails AUTH_ENVELOPE and cannot discharge REISSUE. No new agent route for machinery observations. | Dispatcher requests → Admission schema/authentication/retention/append → ledger reader → Workflow `_resubmitted` and the adverse record's real consumer; M/C §8.3, M §10.3 |
| A01-ATTESTATION | Repeat the cross-m reissue with HUMAN_ATTESTED_FRESH and the original co-signer attestation retained with the refusal. No new attestation is required: old evidence/attester/bytes persist and the admitted copy keeps its class. A fresh history without retained evidence fails AUTH_ENVELOPE unless the existing fallback supplies a valid new schema-2 co-signer attestation targeting the resubmitted ID; wrong target/unauthenticated attestation gives no class. A newly submitted schema-1 attestation gets SCHEMA_UNSUPPORTED, even beside a valid reissue. | Retained-attestation authentication and historical retention/replay, §3.1; M/C §8.3 and §5.10 |
| A01-IN-FLIGHT | Issue an ordinary task before m and return after m: a never-admitted schema-1 result/request, even signed before m, gets SCHEMA_UNSUPPORTED. Re-render its brief/contract view or deliver the active-schema duty; rebuild and sign a schema-2 result with the typed slot as §8 requires. It reaches ordinary checks; schema-2 absent-slot remains readable INCOMPLETE. REISSUE cannot exempt this result. Already-admitted old results/replay stay unchanged. | Actual briefing/contract rendering, result builder, Admission and conformance; SD-261/A14 |
| A02 | Matrix over each task role and COMPLETE/PARTIAL/BLOCKED/INCONCLUSIVE/records-only/revalidation contracts, with absent/null/empty/general-NONE/ref and valid typed values; `{none: PEM_UNAVAILABLE}` is a separate step-1 SCHEMA_RECORD negative, never an INCOMPLETE substitute. Result-only INCOMPLETE refuses every co-submitted passing REVIEW/ACCEPTANCE/other passing judgment and principal decision; valid adverse/report survives. Old /1–/3 unchanged; old /4 schema-1 result not re-adjudicated. | Conformance, contract generation and legality; M §§13.5/13.6/14.4/8.3(7), SD-261 |
| A03 | Real HUMAN_QUESTION refs retained, attention derived, earlier signed ANSWER content retained and joined. Exactly one typed question, exact root/target list; missing/duplicate/wrong object, swapped answer/attention/target, prose-only and same-request gate cannot clear. Cold replay finds the same bytes/join without the original request files. | SD-211 attention/transport, reference retention, A14 human content contract |
| A04 | Direct target, task-bound result, every basis mode, external report/observation, abandoned/stale admitted result, prior gate/core and directed carry enter the finite closure. Diamond/cycle visited once; unrelated reverse consumer and later-revision-backward carry absent. Missing objects/old absent slots remain unknown; no digest-string heuristic expansion in P(H,T). Pair a digest-like narrative citation selected by `disclosures` with its absence as an edge in `missing-records/1`; extra disclosure confers no witness/coverage authority. | Actual S0 reference discovery→S3 projection, C §13.5 P(H,T) |
| A05 | No witness and incomplete union cannot support U. Two valid witnesses jointly cover; own authenticated request/task exempt only from recursive examination. Co-submitted self-citation, ineligible witness, borrowed same-target exemption, omitted prior gate and unclassified carry cannot yield COMPLETE. Exempt-request gaps still exclude. | S3 coverage with real binding/contract/currentness, SD-261 |
| A06 | Actual independently issued subject REVIEW + resolving result, then gate: RECOVERED/NOT_APPLICABLE/RECLASSIFY act only on named root and T. Independent of subject but same asserter lineage fails relief; merely different execution ID, unknown lineage, wrong task/transformation/revision, provisional review, unavailable recovery and owner-exception attempt all leave gap open. A principal, peer implementer or later empty result without an eligible clearance route cannot discharge a root; explicit signed negatives retain its class/exclusion. | Judgment independence + contract/Workflow binding + S3 resolution, SD-262 |
| A07 | Already answered REVIEW, late blocker, no eligible fresh review: visible wait. Earlier separate eligible owner ANSWER clears the named root, with review still answered. Only the distinct-stakeholder subcell awaits C-7b0s2-1; the owner/review legs close on their own receipts. If the policy key is later adopted, `/1`–`/3` must refuse it or show it inert, never derive clearance permission. Holder-only/author-owner/unknown-authorship without required attestation/ACK/REDIRECT/risk override give no relief. | Real human route, §5.10(f), SD-262/272; no fictional review issue |
| A08 | Two roots for same artifact stay two. An original BLOCKER with incomparable RECLASSIFY-to-NON_MATERIAL_LIMITATION and RECOVERED tips stays CONFLICT with original effective_class BLOCKER and excludes U; swapping ledger order changes nothing. A benign-root conflict makes coverage unknown. Pair carry RECLASSIFY-to-BLOCKER (OPEN/DIRECT/BLOCKER) with carry NOT_APPLICABLE (RESOLVED/NOT_APPLICABLE/null): each screens only that root at T and never clears the old target. Explicit all-tip reconciliation succeeds; ineffective successor does not suppress an effective predecessor. Withdrawal/loss/revocation/unavailability removes the affected relief and restores the unresolved root or surviving conflicting tips; target-local carry never clears old target. | S3 root/replacement graph using lower-stratum facts, A14 |
| A09 | Every five-class single-root contrast; only MATERIAL_UNCERTAINTY/BLOCKER trigger missing-class exclusion. NON_MATERIAL_LIMITATION→BLOCKER remains OPEN/DIRECT and yields OBLIGATION_GATE_MISSING_RECORDS; BLOCKER→NON_MATERIAL_LIMITATION remains OPEN/DIRECT and removes only that code, with independent evidence/coverage failures retained. Carry→BLOCKER excludes U at the new T; carry NOT_APPLICABLE removes only that root's applicability wait, with a second unscreened carry still yielding OBLIGATION_GATE_COVERAGE. A08's RECLASSIFY/RECOVERED conflict retains the original excluding class/code. Positive U controls require all other exclusions clear. Required-evidence and coverage exclusions remain independent, including a “nonmaterial” unavailable required artifact. Q remains at most P; existing objection still vetoes after gap recovery. | Real §16.6 Admission and Support/Workflow, not model output |
| A10 | Omit root/variant/adverse/revision row, forge zero denominator, swap classifier/native asserter, change signed byte, use preview marker or arbitrary retained object: ACCEPT refused at its named boundary. Genuine retained preview REJECT remains valid. | Core adapters→Renderer→decide→Admission, D01 R2–R5 and A14 |
| A11 | Show at H0; append a cone report/new gap/changed disposition/loss at H1: old signed ACCEPT gets REF_GATE_SHOWING; freshly shown U then gets the applicable exclusion, or fresh Q is admitted with P if all other checks hold. Unrelated append with unchanged source projection and current basis remains admissible. Already-admitted old U is not auto-revoked by the new gap alone. | A14 §16.6, D01 R3 as narrowed; new decision versus history contrast |
| A12 | Deterministic cold/checkpoint replay at a bound derivation version; evict cache /19 after changed semantics. A pending old-version signed core fails H0 reconstruction with REF_OBJECT after a version bump; a fresh showing/signature under the new version passes that check. An already-admitted old core/decision keeps its bytes and historical meaning. Retained receipts/core/roots agree within the bound version, with no transient journal/source checkout. Bounded long chain, broad evidence cone and repeated showings expose object size, traversed IDs/edges, runtime and peak storage; oversize refuses without truncation or partial append. | History, retention, source projection, qualification/presentation; M §§5.9/21.4/25.4/27 |

### G01–G18, as applied to slice 2

D01's full contrasts still bind except the explicit N3/A14 corrections. Each row below is a local delta and
closure assignment, not permission to omit the row's other contrasts.

| ID | Slice-2 expected result and real owner |
|---|---|
| G01Q/U | Actual Renderer→retained /1→signed decide→Admission. Q admitted, gterm P with other terms T, GATE OPEN; U admitted, gterm T and GATE DISCHARGED with all terms T. D1 and D2 native prerequisites separately, D3/D4 controls; producer-disabled twin cannot pass. Support/Workflow own effects. |
| G02 | Real gate/triple/core/holder references for both outcomes; old-real-target REJECT versus never-existing triple. ACCEPT additionally verifies /1, named prefix/frame/run, receipt and reconstruction. Preview/foreign ledger/head/core mismatch refuse; valid old REJECT not subjected to ACCEPT freshness. |
| G03 | Bad signature, machine/agent, trusted non-holder and absent/empty holder fail under existing auth/own-checks. Holder-author ACCEPT/REJECT allowed. Gap-clearance author-independence is a separate A06/A07 duty. |
| G04 | INADEQUATE ACCEPT fails; U's three exclusions independently observed using otherwise admissible bases. Five classes, disputes/staleness and unknown coverage controls; Q never discharges. |
| G05 | Q nonempty existing shown qualifying refs required; missing/empty→SCHEMA_RECORD; unknown/co-submitted-only→REF_RECORD. Inspector stays open while eligible, including current F. Peer U leaves cap; authorized supersession lifts only with all other terms T. |
| G06 | Real prepare fills exact content/record/standing/identity minimum. Two displayed supports both required; downgrade/omit→BASIS_MINIMUM. Failed reliance→STALE_BASIS; identity history not made a current premise. Hand-built REJECT omission preserved. |
| G07 | Missing/wrong-run/wrong-revision/co-submitted/revoked/blocked/loss-withheld native assessment refuses ACCEPT; admitted in-run standing results allow it. Source result's own basis staleness alone does not defeat standing. Every counting result included. No such new REJECT refusal. |
| G08 | Old U eligible/discharging before run replacement, ineligible afterward even with identical bytes; fresh Q at most P, fresh U discharge after native prerequisites. Clean rebase same enactment, new task/run different; D3/D4 control. Consumer/replay hand-back in slice 3. |
| G09 | Opposite submission orders/two holders preserve minimum and cross-run/frame veto. Peer supersession fails; holder removal excludes old ACCEPT but never erases old REJECT. No gap disposition supplies objection relief. |
| G10 | Further gate on answered obligation allowed; duplicate discharge refused. Split old “routine report” example by P membership: unrelated/unchanged projection allowed, changed A14 projection requires new showing. Standing REJECT still vetoes by its own existence, not just a byte difference. |
| G11 | Actual fence linkage: passing decision waits NOT_SETTLED until settlement; unrelated gate unaffected; valid linked REJECT survives. Consumer's third-exit history is additionally owed at slice 3. |
| G12 | Full /1 adapters include recorded adverse/tension/variant/source/assessment and uncertainty; no invented source or scientific completeness. All A10/A11 contrasts and instruction-like artifact control. |
| G13 | Real prepare/sign/submit, same retained bytes, idempotent retry/no duplicate append, quorum interruption/restart, records-only C=B with no publication; no direct-append gate shortcut. |
| G14 | Cold and checkpoint replay agree on core bytes, source histories, term, run, answered/discharge/veto/qualified inspector. No historical re-adjudication; apply source checks only to new submissions. |
| G15 | Both production/default composition and fixture composition with F1 imposed reject Q/U/REJECT/TASK_RESULT before salvage/append; mixed/lifecycle/candidate routes cannot bypass. Ledger/ref/mode/publisher unchanged. |
| G16 | Producer/run discriminators and §8's four L9d/7a subcells begin here; all eleven listed consumer cells hand back at slice 3 with actual histories. Q receipt never substitutes for U discharge. |
| G17 | Valid-only REJECT ordinary/fixed-point/final salvage, old-real target and deferred-check controls. N1 sole-guard trajectory below. Undeclare/redeclare gate retains old veto; authorized relief only; unrelated valid report survives. |
| G18 | Schema/system activation, pre-source stops, explicit preview rejection, /1–/3 old stop/salvage/readiness controls, F1 before feature selection. Source and both ACCEPT routes activate together only on qualified schema-2 /4. |

### Slice-1 notes N1–N7

| Note | Disposition and discriminating evidence owed |
|---|---|
| N1 | **Mandatory at the start of 2a.1, before source build and before any ACCEPT stop is lifted.** Construct a real authenticated rejected integrating or records-only adoption request for which `Admission.validate` forms a non-null `change`, has `one is None`, and enters its salvage reauthorization without per-record checks. Use an ADMITTED-frame real triple, retained core, and a trusted human non-holder (separate undeclared-gate member), plus an unrelated valid never-lost report. Prove branch entry with passive call tracing of the real owner; no replacement validator. Ordinary/fixed-point refusals must not make final salvage irrelevant. Real code excludes the invalid REJECT and preserves valid-holder/report controls. Removing only the final `gate_reject_salvage_codes` call must cause the invalid record to be **admitted/effective**, not merely change a reason code. If cascade drops it anyway or no change formed, the probe is nondiscriminating and N1 stays open. The valid control must retain its veto across the refused integration. |
| N2 | **Qualify at the start of 2a.1 alongside N1.** Add /1,/2,/3 counterparts to slice-1 `MissingHolders` at actual Workflow readiness and Renderer: no newly added missing-holder WAITING reason/line. Pair /4 absent/empty lists that do wait. Removing only the `/4` guard must fail these controls. Existing permissive Support reader controls do not close readiness. |
| N3 | Settled in §5: S-34 reference existence applies to both outcomes; old-real-target REJECT survives. Carry correction to D01 owner, no edit here. |
| N4 | Section 5 of the actual gate brief must truthfully list executable outcomes: before 2b only REJECT, ACCEPT labelled unavailable; after 2b Q/U presented with prerequisites and P/no-discharge distinction. `/1`–`/3` keep their bound-system behavior. Renderer/prepare/Admission agreement is tested in both activation states. |
| N5 | §4 explicitly rejects pre-source marker on ACCEPT and displays it in earlier decisions/inspector; genuine retained REJECT preserves historical bytes. No implicit “all ACCEPTs stopped” substitute. |
| N6 | A12 bounds fixture projection/render/scan and repeated-showing growth before 2b closure, reporting sizes/calls/time rather than an invented performance threshold. Use typed-edge visited closure; no full-record rescan per fixed-point hop if an equivalent indexed traversal suffices. Production prefix/latency/retention qualification stays with L10 and future exposure owner. |
| N7 | The 7b-i fixture currently calls `gate_preview(...,{})`, uses a partial core and only the assessment standing basis. That is independently visible in source; the claimed prior secret-detector cause was not rerun. Replace positives through real qualified prepare and complete source/minimum; retain preview negative. If that historical cause is cited, reproduce it separately through real `request.object_problems`/secret checks and label its narrow result. No lowering secret checks to make a fixture pass; no historical-cause reproduction needed to replace a demonstrably invalid positive fixture. |

Mandatory negative qualification retains D01's targets: allowlist-only opening, missing target shape,
holder/salvage bypass, arbitrary core, all-identity/all-record minimum mistakes, one-of-many assessment omission,
co-submission bootstrap, last writer, forgotten P cap/inspector, per-target relief, ACCEPT checks imposed on
REJECT, global settlement wait, missing source, Q-before-source, old-system mutation, F1 widening, whole-core
held-head equality, erased admitted veto and transient replay. Add A14 counterfactuals: schema-1 silent
extension; absent→empty; role/scientific trigger escape; live-results-only roots; author self-relief;
latest-wins/ineffective suppression; backward carry; gate as witness; false request exemption; gap→required
evidence cure; generic prose ANSWER; stale signed-source acceptance; retroactive S2 gap veto. Record killed,
surviving, equivalent and unexecuted honestly. No numeric mutation-score target replaces these obligations.

## 8. Every disclosed consumer cell and its closure owner

The base contains **11 expected-failure gate methods** in the five named files: 3 + 2 + 2 + 2 + 2. This
matches L9g.2's historical 11 gate cells among 16 blocked cells. It is not a claim that the other five cells
are still in their old state: two PLAN cells and three adverse REREVIEW cells have separate owners/receipts.
A15/7b-i-R13 affects PLAN accounting; A13/register revision 11's adverse REREVIEW implementation remains a
separate strand. The integrator must reconcile their current evidence rather than subtracting 11 from an
old total and declaring the remainder closed.

Every row below remains disclosed/unexecuted **in this draft**. “Close in” assigns the future receipt; if
its real-owner checks cannot run, it stays disclosed, blocking the corresponding G3 claim under SD-257/265.
Remove expectedFailure only after the completed trajectory passes normally, retaining the old refusal
companion as a deliberate producer-disabled/unsupported-schema or preview-core control with its new owner.
Do not keep SCHEMA_UNSUPPORTED as the expectation on a now fully enabled, valid positive.

Every enabled `/4` positive trajectory below, both the four 2b boundary probes and the seven slice-3
consumer cells (and the additional subcells), must perform the real signed schema-1→2 fixture migration
before its schema-2 submissions. Every post-activation TASK_RESULT must carry `schema: 2` and the typed
slot, for every task/role/outcome in that history, including review/principal/revalidation returns. Adapt
the full fixture chain and real producers, not just the final gate. Keep historical/pre-activation controls
at their original reading; never leave a positive consumer on schema 1 merely to keep it green.

A task issued before m whose result is first submitted after m owes the same schema-2 typed slot. Before
retry, the briefing/contract presentation must be re-rendered against the active schema, or the agent
explicitly given that duty; this does not amend its issued task identity or governing contract revision.
The producer rebuilds the result at schema 2 with the typed inventory, recomputes its ID and signs the new
request; normal binding/reference/conformance checks apply. A pre-m signature on a never-admitted schema-1 request grants
no grandfathering, and repeated identical resubmission cannot resolve the version refusal. Do not rewrite
historical admitted results or treat ordinary in-flight work as a never-lost REISSUE.

All paths below are under `orchestrator/tests/ssds/`. `bi`, `bii`, `biii`, `iv-r`, `iv-f` abbreviate
`test_phase_g_7bi_consumers.py`, `test_phase_g_7bii_consumers.py`, `test_phase_g_7biii_unit.py`,
`test_phase_g_7biv_recutover.py`, `test_phase_g_7biv_fence.py`, respectively.

| Cell / exact method | Close in | Required owned trajectory and expected result |
|---|---|---|
| bi `Consumers.test_t16_positive_gate_disclosed_unexecuted_sd257` (D2) | 3 | Real in-run revision assessment/review/acceptance, complete source and U gate, actual cutover integration; native run/tenure binding and ordinary gate discharge, then consumer readiness/issue/replay. Owner 7b-i R11/T16 plus M §§7.6/10.2. |
| bi `Consumers.test_t16_d1_positive_gate_disclosed_unexecuted_sd257` | 3 | Same for D1, not an inference from the D2 receipt. Old-run gate excluded; fresh-run U discharges. |
| bi `Consumers.test_t21_positive_gate_disclosed_unexecuted_sd257` | 3 | Two-subject carrier, independently valid cores/bases/source coverage and gates, actual all-or-none integration, clean-rebase and one-gate-missing negative. If the carrier itself owes an ordinary gate, qualify it too. Gate-free six-condition receipt is not this cell. |
| bii `Consumers.test_t23_d1_positive_gate_sd257_disclosed` | 3 | Actual unit destination/cutover D1 run assessment and U gate then integration; validate mode/membership/tenure and downstream Workflow. Owner 7b-ii R11/R12/T23. |
| bii `Consumers.test_t23_d2_positive_gate_sd257_disclosed` | 3 | D2 counterpart, complete actual integration and consumer assertions. The current short admission-only body must be extended; merely reaching got.admitted is insufficient. |
| biii `GateBound.test_t9_t17_t18_d1_exit_through_a_passing_gate_blocking` | 3 | Actual authorized unit exit, residual native S D1 gate and integration, residual frame acceptance binds new tenure; enlarged legacy T excludes old import, fresh import counts; cold/warm path. Gate does not authorize rollback. |
| biii `GateBound.test_t9_t17_t18_d2_exit_through_a_passing_gate_blocking` | 3 | Same D2 history with actual source/review/gate. Keep SD-265 as current disclosure authority; base docstring saying that extension is unaccepted is stale evidence wording. |
| iv-r `GateBound.test_t8_d1_second_cutover_through_a_passing_gate_blocking` | **2b**, rebind at 3 | Finish placeholder-core trajectory when slice 2 lands (SD-265): first tenure, rollback, e2, actual qualified /1 showing and in-e2-run U, k2 integration and `bind(j2)=k2`; old-run and earlier-native-tenure witnesses excluded. Owner 7b-iv T8, SD-254/266. |
| iv-r `GateBound.test_t8_d2_second_cutover_through_a_passing_gate_blocking` | **2b**, rebind at 3 | Separate D2 member; no helper-seeded gate or unchanged synthetic core. Verify old/new run and restored-triple controls. |
| iv-f `GateBound.test_t9_t24_d1_third_exit_through_its_gate_blocking` | **2b**, rebind at 3 | Replace explicit `self.fail` remainder with actual fence-entry run, revising review/assessment, native acceptance of r0 and ordinary U gate; third exit valid T in the continuing native tenure, then relevant publication/fence/reapply consumer checks. Keeper alone gives no validity. Owner 7b-iv T9/T24 and SD-252/253. |
| iv-f `GateBound.test_t9_t24_d2_third_exit_through_its_gate_blocking` | **2b**, rebind at 3 | Full D2 counterpart, not merely passing its first gate before `f.fenced()`. Validity/run/fence outcomes observed through real owners. |

SD-265 specifically makes completing iv's two *families* of boundary probes (T8 and third exit, D1/D2 each)
a slice-2 obligation. This does not give the other seven consumer cells automatic closure. Slice 3 reruns
all eleven on the assembled dependency commits and includes downstream Workflow→schedule ready/issuable→brief→
issue, publication/fold and cold/checkpoint replay. Bind each receipt to input commits, schema, core format,
source fixture, test/subcell, expected owner and observed effect. No Q-only or admission-only receipt closes U
support/discharge/consumer behavior. The production F1 refusal remains in force throughout these fixtures.

The following D01 §5 subcells are additional accounting; do not silently count them as part of the eleven:

| Original owner/cell | Slice 2 discriminator | Slice 3 receipt |
|---|---|---|
| 7a slice-4 N4/T9 earlier-run exclusion | Actual old U eligible/discharging; identical bytes reenacted, old gate excluded and cannot answer new GATE. Q alone only tests eligibility, not prior discharge. | Real 7a frame/run/Workflow and cold/warm paths; replace only labelled post-authentication diagnostic. |
| 7a T9 fresh native prerequisite/gate | Before in-run assessment ACCEPT refuses; after it fresh Q stays P/OPEN, fresh U reaches T/DISCHARGED with other terms T. | Actual unchanged-tree cutover/review history, changed-revision and D3/D4 controls. |
| L9d T9 earlier-run gate half | Actual old-run gate answers nothing in new run; pair U old-run control. | Real D1/D2 re-gating histories, preserve separately owned REVIEW/ACCEPTANCE receipts. |
| L9d T9 new-run gate/discharge half | Fresh in-run review/assessment/acceptance and U gate discharge; Q contrast remains OPEN. | Admission-to-Workflow and consumer/replay receipts, no seeded successful chain or aggregate T9 PASS. |

PG12-Q/L9g owner rebinds Q07–Q09 indirect gate dependencies and Q16 direct gate claim, with Q13 and D31/L9d
receipt applicability separately checked. Phase F/group-3 accounting must add the previously missing positive
Admission row; old derivation-only evidence does not establish it. No rewrite of the Phase F exit here.

## 9. Later decisions and affected surfaces

| Decision/input | Consequence for this producer and its tests |
|---|---|
| SD-258/259 | Valid-only REJECT on /4 and frozen /1–/3; exact target existence includes old real triples. One validator on normal/final salvage. F1 remains frozen. |
| SD-261/262/272 and A14 | All-result slot; two independent U exclusions (class, coverage), complete source/review/human routes, policy authorization for both owner/stakeholder; schema and changed-showing consequences in §§3–6. Unknown coverage is no sixth class. |
| SD-257/265 | Parallel consumer work is allowed with individually disclosed blocking gate cells. It does not waive G3 or authorize partial producer/source claims. iv boundary families must be completed at 2b. |
| SD-266 (A13 erratum SD-271) | Earlier-LEGACY own-frame acceptance that never counted in intervening native tenure may bind later carrier tenure. Keep that acceptance control in iv; do not generalize permission to old-run D1/D2 gates. Earlier-native-tenure filter stays; earlier-UNGOVERNED issue remains with its owner. |
| SD-267 | `/1`–`/3` answered-but-open F-REVAL-1 strand is an accepted known limitation. No old-system “fix” to make N2 or new producer tests green. L10 discloses it and /4 remedy. |
| F-REVAL-1 /4 repair, revision 215 (`a499c780`) | `_was_current` checks a frame record in its own admission frame when it was not acting at admission. A positive gate can now exercise the gate-specific revalidation leg; test actual once-current frame ACCEPT, later broken premise, REVALIDATE under original contract with new typed result, fresh showing and unchanged old prefix. A14 coverage/disposition eligibility reads the correct existing currentness facts; no new revalidation scheduler or free investigation. |
| SD-268(a,c) | Work-review minimum/support compares content and containment in the review's admission state under one structure. Preserve it while adding inventory slots to review returns; no old fixed-base shortcut or gate substituting for review. |
| SD-268(b), SD-274, SD-278; I revision 18 | End 9 already exists on /4: every byte of W, including unwritten composite content; last after 3a,3,5,8,4; CONTRACT inherits it. Freeze hides own-unit move until lift, then end 3 precedes 9. Gates cannot resurrect ended candidates or avoid a required new iteration; source roots from ended frames remain disclosures while permissive dispositions can lose force. Exercise this interaction without changing end ownership/precedence. F5(b) and move-reverted-before-lift model gap remain with I/L10. |
| Cache `ssds-derivation/19` | This is the base cache identity. Source/schema/conformance/new ends' interactions need a fresh derivation identity bound by the builder at integration; checkpoint keys use in-force schema/prefix and old cache is discarded/rebuilt. The /1 format name remains unchanged, but `context.system` includes DERIVATION_VERSION in the signed bytes. A pending showing across that version change must be shown and signed again: exact H0 reconstruction under the new version otherwise fails REF_OBJECT. Excluding cache metadata from the H0→H1 semantic-change comparison in §5 does not waive H0 reconstruction. Already-admitted decisions/cores keep their bytes and historical meaning; no retrospective re-signing. Same-version cache eviction alone does not alter bytes. |
| A15, SD-260/273/276/277 | Preserve mode-only PLAN own-unit effect, shared write-scope predicate, plan ACCEPT only in its own cutover frame, explicit acceptors and absent-list AUTH_ACTOR for every /4 plan-domain ACCEPTANCE. Missing-record slot applies to plan/principal returns too. It neither supplies a plan acceptor nor invents a plan GATE. If policy later gives plans gates, its owner must detail that scope; no blanket gate producer widening now. `/1`–`/3` remain frozen. |

Affected implementation families for a later authorized build: ledger schema/read/qualification and fixture
lifecycle; Admission checks/auth/currency/legality/engine/request retention and genesis initialization; Dispatcher
realization/availability, checks, consultation and retained-copy REISSUE producers; derivation collection offers
and trial integration, contracts/conformance, source projection, briefing, attention and history/cache; interface operations/render
and CLI prepare; every schema producer/selector inventoried in §3.1; actual
consumer fixtures and listed tests. Keep component directions: no derivation→Admission/Interface dependency,
no production import of `qualification/ssds80/models`, no new authoritative cache, policy evaluator or ledger.
Internal helper names, layout, equivalent indexes/caches and non-semantic check ordering remain delegated.
If an implementation requires a new fitness edge, accepted source class or authority route, stop at its owner.

After each coherent implementation stage run focused plus affected regression. Before 2b handoff, run full
assembled SSDS, architecture fitness, Core and frozen-profile suites required by R §5.1, and project build/
installed-package checks at the actual candidate. Slice 3 reruns affected consumer/replay suites on the final
assembly, broadening if merge/semantic deltas warrant it. Source/generated packages/snapshots are unchanged
by this draft; if a later build touches them, canonical generation and the full README/CI acceptance workflow
also apply (inherited regression, applicable PEM checks, real-owner negatives, build/independent package
validation, committed-distribution parity, whitespace/presentation, frozen integrity, Core snapshot/tests).
Required unexecuted checks block their respective claims; do not replace them with a model tally.

## 10. L10 carry, questions and reopen conditions

| Carry | Accountable owner / condition to close |
|---|---|
| Source/producer status and SC-GP-R1 | 7b-0 source and producer owners: exact 2a/2b commits, source schema, /1 freeze, adapters, code/register dispositions, independent reviews and real-owner tests. A14 acceptance alone does not close implementation. |
| C-7b0s2-1 | Policy/Stage S/register owner and stakeholder: distinct-stakeholder designation, default and lifecycle decision; no presumed authorization. |
| Pending register revision 14 and this draft | Integrator: bind accepted revisions and reviews, reconcile D01 N3 and A14 R3/G10 wording at its owner, without making a drafting result accepted. |
| Every unexecuted gate/consumer cell | §8's named owners, including all eleven and four extra subcells; exact receipts and reasons for remaining waits. G3 cannot pass required missing cells. |
| Version refusals that hid a shape error (R1, SD-291) | Slice 2b: on activated schema 2, builds before `claude/2b-repairs` reported only `SCHEMA_UNSUPPORTED` for a record with both faults. Their recorded refusals stay as they are. |
| L9g/PG12-Q and Phase F/group-3 accounting | L9g/exit owners: per-subcell input/consumer binding, positive Admission row, historical 16-cell tally reconciliation; no implication that gate completion resolves PLAN/REREVIEW. |
| Compatibility differences | /4/schema-2 and SD-259 owners: old valid-only-salvage difference, old absent-slot unknown, unchanged /1–/3 readiness and positive stops, SD-267 F-REVAL-1 accepted limitation. |
| Human clearance/witness availability | A14 review/attention owners: late-gap answered-review strand, eligible-human absence, failed non-authorship and currentness; no no-strand or automatic task-generation promise. |
| Cost/retention/display limits | Gate-core/presentation and future real-ledger exposure owners: N6 fixture measurements, repeated-core growth/scan costs, size refusals, unavailable/redacted populations, semantic discovery limits. No live scale/campaign claim. |
| N7 historical fixture explanation | Consumer fixture owner: source-confirmed replacement through real prepare; prior secret-detector narrative remains author-only unless reproduced. It cannot qualify any positive gate. |
| F1 and production composition | Phase G/G3/G4 stakeholders: explicit later exposure decision and production composition review. No ledger gate/TASK_RESULT activation, native authority or actual schema migration granted by this draft. |
| Integration boundaries | I/L9g/L10 owners: end-9 every-W-byte churn, F5(b), freeze move/revert model gap, and separately owned 7b-iv loss/continuity/quarantined-replay limits. Producer work cannot relabel these as closed. |
| Later Manual/register strands | Their existing owners: adverse REREVIEW, SC-L9T1-1, inherited unresolved upstream qualification/campaign boundaries; SD-275 forged-adopted-deltas diagnostic asymmetry stays trust-owner/L9g/L10 work. |

Only new question is **C-7b0s2-1**. Proposed code membership/schema numbering/serialization choices are
explicitly reviewable D4 choices, not questions reopening A14's decisions. Missing check/acceptance is a
prerequisite, not a question answered by silence. No Serious Challenge is manufactured from an unbuilt
mechanism. Raise one at M/A14's earliest D3 owner if the retained/core/population/authority contracts prove
contradictory or unrealizable. Reopen Stage S/R §5.6 for uncovered behavior or new code/parameter force;
stop rather than bypass source closure, real owner, frozen old-system semantics, holder bounds or F1.

Material realized record of the proposed build: source populations, gap roots/classes/coverage, exact target
and native asserter/classifier, dispositions/witnesses and their ineffective reasons, retained showing and
receipt, qualification, refusal and derived P/T/F effects. Intended readers: gate holder, reviewer and builder
asking what was shown, what is unknown, who could clear it, why a gate cannot discharge and what changed.
**Within the later requested 7b-0 build:** the existing gate brief/inspector/retained-source surfaces required
by M §§13.5/16.6/16.8, as concretized here. **Within this drafting deliverable:** specification and agent
report only. **Beyond it:** implementation/qualification, new dashboards, automatic gate-preparation tasks,
scientific data acquisition, exposure/campaigns and runtime acceptance. No retention/projection change is
implemented; no raw scientific history is reconstructed. Technical review cannot ratify scientific adequacy
or accept an out-of-scope product surface.

## 11. Historical applicability and evidence envelope

The original draft's HAS and validation below are reused for this same bound base and bounded repair;
they are not new validation executions. The original repository's local `main` identity was rechecked.
PEM activates because GL binds it. Independently resolved publication: project policy designates `main`, and
SD-144/GL revision 13 records acceptance/publication of
`af02a1ac6236e51e99fec3b981f88c0fa3317699`, matching the original repository's local `main` (SD-144); PEM blob
`e389eea6f0820760d7fe8e0b9ea1d7e4b923b621`. Its old candidate metadata is contextualized by that acceptance,
not used to self-ratify. During the original draft, an extracted read-only copy was validated with
`python3 -B source/project_engineering_memory.py`: schema 1, five families, zero notices, valid. All five
canonical metadata blocks were searched. SSDS coverage is UNINITIALIZED; inherited protocol evidence is
external, not proof of absent local history. Candidate blob `1561797125622f355f84eb27319f87e8fa4227d9` is
not a validated overlay on that publication and was not composed. No memory update or mature replacement.

```yaml
pem_basis:
  accepted_project_state: af02a1ac6236e51e99fec3b981f88c0fa3317699
  accepted_pem: "hjin98/scientific-software-development-system@af02a1ac6236e51e99fec3b981f88c0fa3317699:PROJECT-ENGINEERING-MEMORY.md"
  candidate_overlay_semantic_candidate: NONE
has:
  - id: DS-001
    disposition: REVIEW_REQUIRED
    reason: External proxy-evidence lesson; M 31 and R 5.1 independently require actual owners.
  - id: PC-001
    disposition: NOT_APPLICABLE
    reason: No protocol-profile replacement; historical runtime preservation comes from SD-259/267.
  - id: FF-001
    disposition: NOT_APPLICABLE
    reason: No immutable bootstrap publication.
  - id: SP-001
    disposition: NOT_APPLICABLE
    reason: No protocol router or package repair.
  - id: SP-002
    disposition: NOT_APPLICABLE
    reason: No fallback or recovery publication.
```

Bounded historical fallback: D01's repairs, slice-1 author/reviewer records and N1–N7, batch-13 model/case
specifications, accepted SD items 144–147 and the current code at this base. No whole-history absence claim.
The Codex memory registry oriented intake only; all task-dependent identities/semantics were rebound locally.

**Original-draft evidence, retained with its original execution identity; not a fresh repair-run claim.**
Executed bounded runtime probe on unchanged base: from `orchestrator/`,
`PYTHONPATH=src /tmp/claude-1000/ssds-runtime-20261115/bin/python -B -m unittest tests.ssds.test_gate_producer_slice1`:
**21 tests, OK, 16.388 seconds**, Python 3.13.13. One process, load checked first (1.32/1.00/0.69).
This establishes the selected slice-1 baseline only, not N1's missing trajectory, N2's missing controls,
source/schema/positive gate behavior or independent review. No model campaign, mutants or new tests run.
Document identity/scope/whitespace/bundle checks are recorded in the delivery report.

Repair evidence and disposition: B1's tip mapping and owned A08/A09 contrasts, B2's discriminator/producer
inventory and A01 contrasts, and check notes N1–N9 are repaired in this proposed text. The delivery report
records that run's actual probes and limits; the original-draft evidence and answers below retain their
original scope. Repair 2 addresses RB1's retained-version reissue/attestation path, RN1's refusal-code
compatibility and RN2's in-flight result duty. Its actual probes and limits are in
`CODEX-7B0-SLICE2-REPAIR2.md` in the task scratch folder. No new case specified here has thereby executed,
and no independent recheck of repair 2 is claimed.

Original-draft required answers (repair-run answers are in the repair report):

1. **Material findings:** source remains UNIMPLEMENTED; schema migration/in-force schema handling is unbuilt;
   C-7b0s2-1 is a distinct policy encoding gap; accepted A14 narrows the older showing-freshness statement;
   N1/N2 need stronger tests, N3/N4/N5 need owned reconciliation, N6/N7 retain bounded limits; all eleven gate
   cells remain unexecuted, with iv unfinished and bii D2 admission-only. These are engineering observations
   from the bound source/evidence, not scientific discoveries or new accepted authority. No delegate findings.
2. **Realized results / gate evidence:** one unchanged synthetic slice-1 baseline and PEM validation were run;
   this document prepares engineering design decision support. No scientific realization or scientific
   human-gate evidence was produced/reviewed. Null envelope: examined the named owners, code, model definitions/
   case specifications and disclosed test bodies; did not execute new source/lifecycle/clearance/positive gates,
   consumers, mutations, full suites, scaling, real ledgers, parallel revision 14 or scientific adequacy of any
   future core. Materiality is whether an omission can grant unauthorized relief/support, hide uncertainty,
   suppress a valid veto, mutate history or falsely close a gate/consumer claim.
3. **Variants:** one documentary design candidate, revised during source reconciliation; two placement choices
   considered conceptually (2a inside 7b-0 selected, separate part rejected for duplicated boundary). No analysis,
   pipeline, model or parameter tuning/selection, held-out reuse, measured survivor or delegated/resumed trials.
   One baseline execution and one PEM validation, not alternative implementations. Inherited 140 model cases
   and slice-1 mutation history remain their authors' evidence; whole earlier search history is unknown and
   cannot be counted as this author's independent trials.

## 12. Slice 2b revision: accepted readings

Accepted by the stakeholder as options A of the preconditions draft (record items 152 and 153). Each subsection states
what the 2b builder implements and the cases that must discriminate it. Paths are under `orchestrator/src/ssds/`.

### 12.1 Coverage witnesses and source discovery (SD-289)

**Witness target.** A result is a witness for `T` only if its bound obligation, read in its issue frame, resolves to
exactly `T`:

| Bound obligation | Resolves to |
|---|---|
| `REVIEW_REVISION {subject, rev}` | `(subject, scope_id(subject) in the issue frame, rev)`; the existing run check stays |
| `ACCEPT(T)`, a reviewer's, when the same task co-submits an eligible passing `REVIEW` of `T` | `T`; without that review, `WRONG_KIND` |
| `REVALIDATE {record}` | the original result's bound obligation, by this same table |
| `REVIEW {transformation}`, `REVIEW {integrated}`, `INVESTIGATE {item}` | nothing: `WRONG_TARGET` |

The `ACCEPT(T)` row reads catalogue §13.5's "subject-triple `REVIEW`" as the review record, bound by a task whose target
is exactly `T`. It adds no obligation, and an `ACCEPTANCE` is not needed. It ends when the acceptance is answered, which
is where SC-7B0S2-W1 begins. The
witness test in `derivation/missing_records.py` (`_witness_rows`) stops using the broad `_names` predicate.

**Discovery stays as built.** Each seed that names `T` by less than its triple is justified by catalogue §13.5:

| Seed | Clause, and what excluding it would hide |
|---|---|
| `FINDING`, `BLOCKER`, `HUMAN_QUESTION`, `AMENDMENT_REQUEST` naming units of `T` | Clauses 1 and 4. Their closed grammar has only `units` and `records` targets, so units are their only direct way to name `T`. Excluding them hides blockers. |
| Judgments naming a unit revision inside `T` (`UNIT_REV`, equivalence, completeness, specification, claim) | Clause 1, and "include all deterministically linked records". Excluding them hides adverse judgments of `T`'s content. |
| Results and reviews whose produced or judged content includes a unit revision of `T` | The same. Excluding them hides the work that made `T` and its reviews. |
| Bound obligations naming `{subject, rev}` | Clause 1: results of tasks whose bound obligation targets `T`. |

No seed is dropped. One source *was* hidden: in a prospective frame that renames a subject, the predecessor relation read
only admitted renames, so the former name's records were missing from the carry population. It now reads the evaluated
state's own declarations too. A source found by any of these routes is never a witness for that reason.

**Cases.** An issued `REVIEW_REVISION` at `T` is eligible. These are each `WRONG_TARGET` and exempt nothing: a
transformation review; an investigation item affecting `T`'s subject; the right subject and revision with another scope;
another revision; a `REVALIDATE` of any of these. A `REVALIDATE` of the eligible review is eligible. Restoring the broad
predicate must fail a case. A unit-targeted blocker still enters the sources and makes coverage `PARTIAL`.

A witness cites its own obligation identity in `examined`. The exemption covers its task, result and co-submitted review,
not its obligation (the probe's first run ended `PARTIAL` for that reason alone).

### 12.2 References in human dispositions (SD-290)

An `ANSWER` is **recognized** when its `content_ref` resolves to a retained or co-submitted object that satisfies
`missing_disposition` (closed shape, version 1). Any other content keeps its present treatment and gives no relief.
On activated schema 2, Admission step 2 runs one validator over the resolutions of a recognized answer and of a typed
`TASK_RESULT`:

| Failure | Code |
|---|---|
| the gap's result or entry is not admitted earlier; an evidence record is absent; a replaced resolution is absent or not earlier | `REF_RECORD` |
| the resolution's target is none of the gap's targets, and no admitted or submitted state makes a subject of the gap that target's subject or a predecessor of it; an answer's resolution and its content object name different targets; a replaced resolution has another root or target | `REF_TARGET` |

A candidate frame's own renames count, so a carried gap is not refused while its frame waits to integrate. The order of
revisions stays with the projection, which gives no relief (`WRONG_TARGET`), as does the frame that a result first submits
itself. This also applies to typed `TASK_RESULT`s, which slice 2a did not test for an unrelated target.

**No effect, never these refusals:** an answer whose target, attention or gap list does not match its question; a
missing, duplicate or unreadable question object; an unknown version; generic prose; an ineligible actor. This settles
§3.3 against §6, whose row named a missing question object as `REF_OBJECT`. An answer whose `content_ref` object is
missing at submission stays `REF_OBJECT` (SD-211); an answer object lost later is displayed as unavailable.

**Cases.** Each row above through an ordinary signed request, with its retained refusal; each no-effect case admitted
with the root still open; an eligible owner's earlier answer clearing only the listed roots; old admitted records
unchanged on replay.

### 12.3 Version refusal and shape errors (SD-291)

On activated schema 2, a record that declares a known version other than the one in force is refused
`SCHEMA_UNSUPPORTED`, except the listed REISSUEs of §3.1. If it also breaks the closed grammar of
the version it declares (a typed inventory in a schema-1 result, for example), `SCHEMA_RECORD` is reported beside it; today that code is
dropped (`admission/engine.py`, step 1). A version this system does not know gives `SCHEMA_UNSUPPORTED` alone, because
its grammar cannot be read. Step order, bounds and secret codes, schema 1 and `/1`-`/3` are unchanged. §10's L10 carry
discloses the suppression in the builds before this repair.

**Cases.** Version only; shape only; both; an unknown version with an extra field; a bound or secret failure beside
each; the frozen systems byte-equal.

### 12.4 Scope of slice 2b

- **Moved out (SD-288):** S42-ADOPTION, A07's distinct-stakeholder leg and their controls go to L9h. A07's owner leg and
  the review route stay in slice 2.
- **Waiting on SC-7B0S2-W1:** positive UNQUALIFIED cells on a D1 or D2 revision its author assessed, and in any domain
  those that need coverage refreshed after the exact-`T` duties are answered. They fail closed.
- **Not waiting:** §§12.1-12.3; QUALIFIED and REJECT; an UNQUALIFIED decision while an exact-`T` duty is still open, such
  as a D3 or D4 gate decided before its acceptance, or a D1 or D2 gate decided directly after a covering revising review.
  The four gate cells of §8 must be built in that order. Both ACCEPT stops are still lifted together, never Q alone.
- **F3** is done (SD-292): `tests.test_layout_and_fitness` passes 21 of 21 in a clean clone. It fails in a tree holding
  untracked scratch copies.

### 12.5 Human keys in a displayed loss record

A `LEDGER_LOSS` record carries the trust roots, with each human key's id and its public key text. The gate core shows
every loss record, and the secret check, unchanged by SD-285, refuses that text. So after any loss no gate could be prepared, not even a REJECT.

**Rule (a delta to §4, proposed for acceptance with slice 2b).** In `ssds-gate-core/1`, the `record` member of a `LEDGER_LOSS` row is
the exact record, except that each `fields.controls.trust_roots.human_keys[]` entry omits `public_key`. The `id` beside it is the key's
SHA-256 fingerprint. The record keeps its bytes and can be read through its `source_record`. No other record, field or path changes, and
neither do the detector, the preview or `/1`-`/3`. Derivation cache `/28`.

**Cells.** A signed loss on D1 and D2: the shown record equals the recorded one without that member; ACCEPT reaches its own refusal and REJECT is
admitted; with the rule removed, preparation is refused `SECRET_DETECTED`.
