# Phase G part 7a: subject cutover record and prospective frame

Governing SSDP **7.2.1**. **Proposed detailing, drafted by Codex Astra (GPT family), nothing built or accepted.**
Baseline: `5ce7068e4623fc7f99b624c466c4c618d1b02d50`. Draft branch: `codex/7a-detailing` in `/tmp/codex-7a`.
The author designation is the assigned designer role; this artifact is not independent Review. The Claude-family
check of `61f6fac2` was **NO-PASS (B1-B3)**. This repair addresses B1-B3 and N1-N8; the Claude-family bounded
recheck of `d4e8f74d` **PASSED** (RB1-RB3 closed, RN1-RN8 applied), and its wording note RN9 is applied at closeout
(gate-lift plan revision 202). Records: `qualification/ssds80/7A-DETAILING-*`.

Owner: gate-lift plan §4.11 **7a**, gaps **B9-G1, B9-G8**, under Phase G §3 step 7a and §4 group 7; SD-192.
This document proposes a bounded D4 build, not amendments to the Manual, catalogue, register or either plan.

## SERIOUS CHALLENGEs and decision-sensitive limits first

**No new SERIOUS CHALLENGE found. Two inherited challenges remain material; neither closes here.**

- **SC-L9T1-1**, earliest owner Manual §19.1/§19.5/§19.7 with §31.1 G4 and §32.2; SD-226 and G2 register
  revision 10's introductory scope. Cutover from `UNGOVERNED` has no rollback to a baseline process, whereas G4
  requires demonstrated rollback. A fixture may exercise its prospective frame under today's text, but the
  ex-`UNGOVERNED` leg is provisional and **never G4-qualifiable under that text**. No invented baseline, implicit
  `LEGACY`, or rollback permission repairs it. Resolution belongs to the later Manual batch.
- **SC-G2**, earliest owner Manual §19.2/§5.5, also relevant to §19.5's provisional reliance; Phase G §3.6 and
  SD-125. Missing legacy acceptance gives `F` under the acceptance disjunction, against prose promising `P`.
  This draft does not change `valid()`. Positive controls provide their prerequisite acceptances. Cases requiring
  the disputed `P` are identified as **unexecuted**, not recast as successful cutover tests; L10 retains them.

**Build boundary requiring an explicit guard.** Opening framed subject records and native obligations before 7b
must not let a carrier integrate without conditions 1-6 or fold a mode at the record's lifecycle entry. 7a therefore
retains a fail-closed integration boundary for a carrier with a subject cutover record, and rejects unsupported
cutover integration on replay. It does not implement `ENACTMENT_CUTOVER` or the integrating mode fold (7a-R8).

**Dependencies, not workarounds.** L9f's answers and revision-10 register are bound at this baseline; L9e is present.
Revision 11's rows 1, 2(a), 3 bind, but their build is separately owned on `codex/g2r11-build`. 7a consumes that
work's final `workflow.py`, `briefing.py`, `admission/legality.py`, `dispatcher/schedule.py` behavior for affected
lost-review, item-review and judged-content paths. A baseline strand is not a new 7a design decision. Positive
7a cases must not evade the dependency using a permissive replacement workflow or a seeded discharge.
**Slice 4 build precondition:** bind the completed revision-11 build and its qualification evidence at an exact
commit, then assemble it with slices 1-3 before starting slice-4 acceptance. That build is not present in this
clone. Slices 1-3 can establish only their local properties; neither their baseline Workflow behavior nor a
hand-built obligation set qualifies the assembled strand. Lost transformation review, passing item-review
revalidation and judged-content/holder selection must use rows 1, 2(a), 3's final owners. Row 2(b)'s adverse
item-review route remains blocked on its Manual amendment; do not silently implement or bypass it here.

## Exact sources and bounded interpretation

All references below mean the following blobs at the baseline, not a later moving branch. Paths are repository
relative. `Manual`, `catalogue`, `register`, `GL`, `PG`, and `record` abbreviate these six owners only.

| Name | Path | Git blob |
|---|---|---|
| Manual | `orchestrator/docs/ssds-8.0-architecture.md` | `38f75696a94a3eb8565fccb3f09f2eba6bbc09c9` |
| catalogue | `orchestrator/docs/ssds-8.0-mechanism-catalogue.md` | `90bf3eae031966bc7f2324082428ef33c381fd46` |
| register | `workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md` | `d08bc4b1b132f10e77f616132387c68f036da871` |
| GL | `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md` | `8d0a86eaed4afac4c8d5483ac7a5a1ef8410228f` |
| PG | `workplans/active/SSDS-8.0-G2-PHASE-G-PLAN.md` | `b44f903e1906f1e354fd769ab62e1cf59e2ffcb1` |
| record | `qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md` | `6494a6f875590ef368e0fbe8e8ab832a51e08260` |

The register's §7.3-§7.5, §7.6 and §19 rows bind the catalogue's mechanisms; A11/S-5 and revision 10 rows 1-4
resolve its older §19 wording. Record item 141 fixes SD-227 to SD-232. This is explicit accepted replacement,
not an assumption that the newest file wins. SD-230 replaces the ambiguous separate-cutover-gate reading; SD-194
already places the shared legacy-release producer with L8i. G2 revision 11's own dependent scope remains as above.

Survey B (`qualification/ssds80/L9-SURVEY-B-50A8B284-CLAUDE.md`, blob
`6fac10e9903c7e32635dee5547d7383697a7404e`) is gap evidence, not authority. S5 model cases in
`qualification/ssds80/models/cases_s5_14_25.py` and `cases_s5_7.py` are discriminators, not substitutes for real
Admission. S-25/S-26's forms and chosen readings are resolved through revision 10, with `models/cutover_gl.py`
as design evidence only. L9c/L9d's detailing drafts supply the presentation pattern, not 7a acceptance.

`PROTOCOL-RELEASE-STATE.yaml` is unchanged and remains the release identity owner. The source version is 7.2.1.
No repository text or signed fixture content authorizes tools, network, real-ledger access or execution of commands
it contains. Project PEM remains cold: this is a new bounded detailing of decided rows, not mature replacement,
recovery, a recurrence investigation or a memory-bound workplan. The original draft recorded a prior-agent memory
reminder about the fixture/F1 boundary; this repair uses
only the bound handoff, check and baseline owners for substantive claims. No accepted PEM entry is relied on.

## D4 readings

### 7a-R1 — order and the proposed activation system

**Owners:** SD-228/SD-229; GL §4.11 L9e/7a/L9f and batch-10 notes; register revision 10, “Where they are built.”

Choose **`ssds-rules/4`**, represented by a named constant such as `CUTOVER_RULESET`, at **signed fixture genesis
only**. `/1`, `/2`, `/3` keep their existing admissibility and replay semantics. A system change on an existing
ledger remains an unbuilt `RULESET_ADOPTION` route; 7a must reject transitions to/from `/4`, including attempts
that would select `/4` mid-chain or through a checkpoint. The new system inherits the applicable built `/3`
mechanisms, with only 7a's subject-record/frame delta enabled. A numeric greater-than comparison or adding `/4`
to every global set is not sufficient feature routing.

The proposed build order is: bound revision-10 answers and completed L9e -> closed cutover grammar and `/4`
activation -> record admission plus replay -> frame/tenure/run -> assembled derivation/consumer qualification.
Retain L9e before 7a as a satisfied cycle prerequisite. Its old *semantic reason* is withdrawn: quiescence names
legacy runs bound to `p`; an SSDS suspended task is not thereby one. No Dispatcher journal census or suspension
rule is introduced. This settles the ordering explicitly left to 7a in GL's L9e row; SD-228 does not itself say
that a suspended SSDS task populates quiescence.

At `/4`, retain `/3` attention, human-carrier, offer/provenance, mode inheritance and non-native move semantics
where those mechanisms are consumed. The following are **explicit revisions of `/3`-exact D4 readings for
this successor**, authorized by SD-229's fixture system; they do not alter the old systems:

| Existing owner | `/4` reading | Old-system counterexample required (T2) |
|---|---|---|
| L8m detailing R181, attention activation | `attention_active` applies on exactly `/3` and `/4` | The same widened attention answer remains unavailable on `/1` and `/2`; `/3` keeps its current answer |
| L8m R186, held-head request classification | `/4` uses the same single held-head HD classification, atomic refusal and salvage rules as `/3` | `/1` and `/2` do not acquire nine-kind HD answers; an invalid HD on `/3` still refuses the request's HDs |
| L8m R189 with SD-212/SD-218/SD-219, resume gate | `/4` uses the blocking-report/serious-challenge decision predicate and same-task new attempt | On `/1` and `/2` no `/3` attention gate is injected; `/3` still cannot resume across unresolved decisions |
| GL R193 and L9e's per-system suspension | `/4` selects the `/3` blocking-report branch, including serious challenges and re-suspension | `/1` and `/2` retain F67's BLOCKER/coordination branch, not the broader blocking-report trigger |
| `admission/request.py:fixture_collection_admission`, L8l `/3` entry | **No widening**: still exactly `/3`; `/4` uses the named scratch composition in R6 | `/4` is refused by this factory, `/1` and `/2` remain refused, `/3` retains offer-only behavior |
| `State.prospective_tenure` / catalogue §10.2, Manual §7.5 (recorded at plan revision 205 from the build review's N3 disposition) | `/4` uses the `(subject, enactment)` prospective tenure for **every** tenure start, promotions and restorations included, not only cutovers: the frame rid equals the run after integration (§10.2, SD-25) and the frame's ACC equals the integration's (§7.5), as R5's shared tenure-start classification requires | `/3` (and by code `/1`, `/2`) keep their built frame run, which for a byte-unchanged promotion departs from §10.2 (finding F-RUN, routed to the run-derivation owner; not patched here) |

Audit the corresponding guards individually, including:

- `history.py` lifecycle proof, cache invalidation, record routing and readback; `mode_moves.py`, `structural.py`;
- `authenticate.py` signed bindings and the synthetic human-carrier exclusion; `human_carrier.py`, `attention.py`;
- `offers.py`, `offer_basis.py`, `reports.py`, and `engine.py` consumers;
- `realization.py` execution-system compatibility: adding `/4` to `SUPPORTED_SYSTEMS` must not silently expand an
  older system's accepted execution contexts. Preserve the old matrix; new `/4` observations pin `/4`, and a
  historical-context reuse rule is qualified explicitly, not inferred from the new constant;
- `ledger/schema.py`, exports through `ledger/read.py`, and `admission/genesis.py` fixture activation.

Keep `fixture_collection_admission`'s `/3` entry boundary unchanged: 7a uses an explicit scratch composition,
not a new CLI switch or widening of L8l collection. No change to `SYSTEM_RULESET`'s default or production genesis.
A source inventory is saved with the probes; it is a search aid, not proof that the impact set is complete.

### 7a-R2 — D-C7-OBJECTS is met for `mode`; new objects must close first

**Owners:** PG §10 D-C7-OBJECTS D1-D5, §3.6 6a, GR28; SD-228 and register revision 10 row 1.

At `5ce7068e`, `ledger/schema.py:is_mode` (lines 135-139) is a closed union; `MODE_TRANSITION.mode`, `from` and `to`
use it (lines 525-526). `record_violations` reaches it on both Admission and authenticated reading. The retained
Phase G 6a tests cover a malformed mode halting `verify_chain`. Thus the **old `mode` precondition is met**, not
an unperformed audit. Ten focused baseline tests and the diagnostic below support this narrow conclusion.

Before any `/4` producer is enabled, add and qualify the **subject-cutover** form:

```
fields = {subject: unit-id, from: closed-mode, to: closed-mode, quiescence: list}
closed-mode = {mode: LEGACY, protocol: token} | {mode: UNGOVERNED}
            | {mode: NATIVE, ruleset: token} | {mode: UNCLASSIFIED}
from, to: each any closed-mode (shape, not transition permission)
quiescence entry = {run: {kind: WORKPLAN | BRANCH | TASK, locator: string},
                    disposition: DRAINED | PINNED | MIGRATED}
```

Every object has exactly those keys. A missing or null list, wrong member type, unknown enum, extra member,
duplicate `(kind, locator)` or both `subject` and `unit` is malformed (`SCHEMA_RECORD`). The empty list is valid.
After closed-object validation and system activation, the shared form check used by Admission and replay applies
S-25's settled ordering: equal `from`/`to` objects -> `SCHEMA_RECORD`; otherwise an `UNCLASSIFIED` side ->
`REF_MODE`; otherwise two `NATIVE` sides -> `SCHEMA_RECORD` (including different rulesets); otherwise this
quiescence form requires `to.mode == NATIVE` and `from.mode` in `{LEGACY, UNGOVERNED}`, else `SCHEMA_RECORD`.
Thus `UNCLASSIFIED -> NATIVE` and `LEGACY -> UNCLASSIFIED` reach `REF_MODE`, not a parser rejection. From a
`LEGACY` or `UNGOVERNED` source, a non-native target carrying quiescence without an `UNCLASSIFIED` side is
malformed, not rollback. From a `NATIVE` source the same form is rollback (`ENACTMENT_ROLLBACK` in the settled S-25
model and register revision 10 row 1): 7a refuses it `SCHEMA_RECORD` as a staged refusal only, tagged for 7b-iii
(the recheck of `d4e8f74d`, RN9). Shape and
transition legality are separate checks at this one shared owner; `record_violations` must not narrow the closed
mode union to the legal source/target pair and swallow `REF_MODE`. Adopt the selected
S-25 model's delegated bound of **1..4096 characters** for `locator`, compared exactly, never normalized, opened,
executed or treated as proof of completeness; this is a string identity, not `is_token` or a filesystem path.
Two different `kind` values with the same locator are different run identities. Distinct spellings are distinct
identities. No record ID or list entry proves that a real legacy run has drained.

One canonical grammar in `ledger/schema.py` serves Admission and authenticated reading. Keep the existing
non-native forms. Restrict the new semantic activation to `/4`; older-system schema-1 readability is not native
admission permission. Preserve historical readable records: if enforcing the new form restriction would reject
an older readable form, the system-aware activation check must retain that older interpretation instead of
rewriting history. The old shape predicate may continue to recognize all four modes; a `/4` native transition in
6b's `{subject, mode}` spelling is refused `SCHEMA_RECORD` at its activation boundary. Tests distinguish shape
recognition, version admission, and readback rather than conflating them.

**Grammar boundary:** 7a adds only `{subject, from, to, quiescence}`. It does **not** add
`{unit, from, to, quiescence}` or either `{subject|unit, from, to, baseline}` form. Such unit/rollback forms give
`SCHEMA_RECORD` in 7a at `record_violations`, including on `/4`; no unreachable `SCHEMA_UNSUPPORTED` oracle is
specified for them. Existing unit `{unit, from, to}` remains non-native only. This is staged non-support, not a
new decision about rollback validity. Their accepted forms remain SD-228's; unit-native grammar closure is owed
before 7b-ii's producer, baseline closure before 7b-iii's. Tag these negative tests for replacement by those slices.

For the new **shape-valid subject form**, lifecycle activation refuses every system other than `/4` with
`SCHEMA_UNSUPPORTED`. In `derivation/history.py:_entry_system_problem`, detect that form and return an unsupported-system
problem on **each of `/1`, `/2`, `/3`**, before the old `_fold` can access `fields['mode']` or apply a source mode.
Authenticated derivation therefore reports `Undecidable`, never `KeyError`, on a manufactured old-system history
with this new form. Keep existing readable old forms unchanged. New malformed input still halts authenticated
reading at schema validation. T2 checks the activation boundary; T15 checks actual cold/warm replay.

No real-ledger precheck is authorized. PG 6a's construction argument plus unchanged F1/GR9 establish that the real
shadow composition cannot have admitted the affected native lifecycle form. That is a boundary argument, not a
claim to have scanned the real ledger. Fixture corpus compatibility is checked locally, with no rewriting.

### 7a-R3 — record admission, exact identity and refusals

**Owners:** Manual §3.5/§19.1/§19.5; catalogue §19.5; register §19 and revision-10 rows 1/3; PG group-7 cases.

Admission is `Admission.admit_lifecycle` at the serialized held head. Reuse its verifying human approval, bound to
ledger ID, next position and predecessor digest, secret checks, observation checks, opt-in and entry policy.
No agent task or ordinary record request becomes a lifecycle writer. After authentication and closed shape:

1. Resolve `subject` as an effective held-head subject, excluding parts and GR29's reserved/EXTERNAL kinds.
   It must remain the named subject in the carrier frame. A carve-out promotion is already admitted, not combined
   here with promotion or a unit move.
2. Resolve `id(X)` and its original producing task from the admitted `TASK_RESULT`, at or before this head.
   Resolve the item's immutable revision from that result's binding through plan facts, with its acceptance;
   require `AUTHOR` for D1-D3 with **`item.authority == kind(s)`**, `MIGRATE` otherwise. Bind “names `s`”
   to **the bound item's `affected`**, resolved in the held-head admitted content view `V`:
   `(A, problems) = resolve(V, item.affected)` must give `problems == []` and `s in units_in(V, A)`
   (the plan resolver's region-intersection semantics, catalogue §13.1/§13.2). Only effective subjects qualify in step 1; an affected part
   covers its subject only through that resolver, never by inventing a new subject. `governing`, contract
   `write_scope`, and the item's integrated subjects are not alternative naming facts. The bound accepted item
   revision is fixed by the carrier result; do not read the latest item's `affected` instead. An unchanged tree
   and empty write scope do not waive the explicit authority check: catalogue §19.5 assigns even a mode-only
   D1-D3 cutover to its own §13.2 authoring route. Do not select an item by prose,
   candidate bytes, requester identity, a current unrelated revision, or a journal entry. Rebase frames resolve
   through the existing enactment relation to that same producing task.
3. Require no admitted integration of that enactment and no already-admitted cutover record **of this subject**
   in any frame of that enactment. Different record bytes, timestamps, quiescence lists, a fresh signature or a
   clean rebase do not evade once-per-enactment. Another subject named by the same item is not a duplicate of `s`.
4. Read `kind(s)` and `domain(s)` from the **held-head admitted subject**, and require the carrier to preserve
   both; a simultaneous kind/domain change is outside this 7a carrier route (`ENACTMENT_FRAME`). A same-domain
   scope change still undergoes the normal structural/write-set checks and exact-triple prospective acceptance;
   it does not select a different designation domain. Require the authenticated human in the held policy's
   `[domains.<domain(s)>].cutover_holders`; absent designation refuses, even
   if this human is an acceptor. Require signed `from` equal to the **entire held source-mode object** and `to`
   equal to `{mode: NATIVE, ruleset: held-system}`. A ruleset-only `NATIVE` move is neither cutover nor rollback.
5. Require a transformation frame, never `ADMITTED`. Admission of this record does not require reconstruction,
   equivalence, prospective acceptance or ordinary gate completion. Those may still be missing; 7b checks them.

D4 chooses the following **lifecycle `EntryInvalid` reason prefixes**. They are diagnostic reasons on a no-append
path, not entries in integration `REASONS`, not conformance violations and not retry-budget expenditure. Existing
signature and outer-boundary failures keep their existing exception/message behavior. No new token is necessary.
Each single-fault test starts from a validly signed, otherwise valid fixture so precedence cannot hide its guard.

| Refusal | Prefix / boundary | Existing token and proposed mapping | Test |
|---|---|---|---|
| Agent, unknown human, invalid approval, wrong head/ledger | Existing lifecycle authentication `EntryInvalid`; moved held observation may be `AdmissionHalted` | Preserve existing authentication boundary; do not call it a recorded `AUTH_ACTOR` verdict | T3 |
| Authenticated but undesignated human; no `cutover_holders` | `AUTH_ACTOR`, after subject/domain resolution | Existing token, new cutover lifecycle mapping | T3 |
| Malformed form, nested field or old spelling with a native target on `/4` | `SCHEMA_RECORD`, shared grammar/activation | Existing token; lifecycle does not append a refusal record | T1/T2 |
| Frame is `ADMITTED`, or no resolvable submitted carrier/enactment | `ENACTMENT_FRAME` | Existing lifecycle prefix, extending the carrier-frame check | T4/T5 |
| Carrier item unaccepted, wrong kind/authority, does not name `s` through bound `affected`, names another revision's item, or changes kind/domain | `ENACTMENT_FRAME`, descriptive detail | Same prefix, catalogue's `ENACTMENT_*` family; no invented item authority | T5 |
| Carrier already integrated, even if subsequently fenced/overtaken | `ENACTMENT_FRAME`, descriptive detail | Same prefix; integration membership, not publication success | T6 |
| Another cutover of `s` already admitted in this enactment's frames | `ENACTMENT_FRAME`, descriptive detail | Same prefix; semantic duplicate check precedes generic byte-duplicate check | T6 |
| Missing/part/reserved/external subject; signed source differs from held mode | `REF_TARGET` | Existing token, S-25's source comparison and GR29 target constraints | T7 |
| `UNCLASSIFIED` side of unequal closed `from`/`to` (R2 ordering) | `REF_MODE` | Existing lifecycle prefix from L9b/R198 | T7 |
| Native target ruleset differs from held system | `AUTH_VERSION` | Existing token, GR29 constraint made operative; also normal envelope authentication | T7 |
| Native unit or rollback form on `/4` before its 7b slice | `SCHEMA_RECORD` at `record_violations` | R2 grammar excludes these forms until their owning slices | T2 |
| New shape-valid subject form on `/1`, `/2`, `/3` | `SCHEMA_UNSUPPORTED` at lifecycle activation; `Undecidable` at `_entry_system_problem` on replay | SD-229 old-system boundary, checked before legacy fold | T2/T15 |

Ordinary request-path lifecycle refusals stay unchanged. `ENACTMENT_CUTOVER`/`ENACTMENT_ROLLBACK` placement is
explicitly **not** decided by this table; B9-G19 remains with 7b-i/iii. Tag T4-T6's 7a window prefixes for
possible recoding at 7b-i; keep their no-append/window predicates. The register already assigns rollback-window
failures at the rollback record's own admission to `ENACTMENT_ROLLBACK`; 7a does not move them to integration.

### 7a-R4 — admitted evidence, replay and the source-mode clause

**Owners:** catalogue §7.4/§19.5; Manual §5.2/§7.5/§21.6/§26.1; PG 362af9f N6 and 051cce3 N5.

Keep one ledger-derived query for cutover records of a subject in an enactment. It returns admitted records with
resolved carrier/enactment and signed source/target; it must not depend on prospective acceptance, `valid()`,
workflow discharge, or `Frame.exists` to discover the record. This prevents the circular definition “native only
if its native acceptance is already current.” Use the real record index and existing rebase/enactment relation.

Replay validates the lifecycle at its **pre-entry prefix**, including approval, designation, source and window.
It records the cutover fact but leaves admitted mode and admitted tenure unchanged. Do not run today's admission
window against an old accepted record at every later head. Do not let `History._fold` execute
`fields['mode']` on the new form, nor substitute `fields['to']` there: the latter enacts too early. Checkpoints
retain/reconstruct the facts and invalidate partial-fold caches as the current `/3` path does; no sidecar index
becomes authoritative.

For a pending carrier's frame, inspect only its enactment's subject-cutover records. Each signed source must
still equal that subject's **admitted** mode at the evaluated head (whole object, including legacy protocol).
Mismatch makes `Frame.exists == False`, `Frame.no_frame == 'ill-formed'`, and `frame_state(...) is None`.
No record in that nonexistent frame is current. Put the finding in the structural/existence owner used by both
queries, e.g. existing `STRUCT_MODE_MIXED` with subject detail; do not make `exists` and `no_frame` disagree.

A second carrier is allowed its own record while both see the same legacy source; 7a does not invent a global
“one pending cutover” lock. After a first cutover has integrated (7b history), the other pending frame fails the
source comparison. 7a's source-mismatch diagnostic may use an explicitly constructed derivation-only history or
an admitted non-native source-mode change; the end-to-end first-cutover integration remains 7b evidence. An
integrated carrier's historical record is not treated as a newly pending transition.

### 7a-R5 — prospective mode, structural coverage and tenure

**Owners:** Manual §7.5/§7.6/§19.5; catalogue §7.4-§7.6; register §7.6 and §19.

In a valid pending carrier frame, `Frame.mode_spec(s)` returns the signed native target, inherited by parts under
M3. Admitted `State.mode(s)` remains legacy/ungoverned. Unrelated frames do not see the prospective native mode.
`State.acceptance_kinds(s)` consequently becomes `('ACCEPTANCE',)` there; no new acceptance kind is required.

Simply overriding `mode_spec` is insufficient: `StructuralCheck._release_and_modes` currently reports
`STRUCT_MODE_MIXED` for a mode difference even when old and new subject identities are equal. Cover **only**
the authorized subject-cutover scope and its parts in this check. Preserve checks for an unrelated membership
move, cross-domain change, reserved subject, mixed new subject and hidden rename. This is a whole-subject mode
transition, not permission for the native unit moves deferred to 7b-ii.

Make the frame's tenure-start set include cutover subjects even with empty `structure_delta` and unchanged bytes.
Share this classification between the frame's prospective-acceptance selection, `enactment_preflight` and run
selection. Keep admitted `State.tenure`'s integer ledger-position contract. Do not fake the record's admission
position as the future tenure start, or persist `n+1` as a binding: more records can arrive before integration.
In a frame the prospective tenure is identified by `(subject, enactment)`; existing acceptance consumers must
use that branch, restricting to the same-enactment prospective witnesses, rather than reuse an ended/native or
legacy tenure's scalar start. An implementation may expose this through a small derived frame predicate/query;
no new persistent tenure registry or journal state is needed.

`enactment_preflight` must distinguish a whole-subject cutover from promotion/restoration. Today `_proof` is a
promotion proof: it requires `source_subject`, preservation of the parent's scope, and sometimes parent acceptance
and legacy release in the prospective judgment's basis. A whole-subject cutover needs **its own native prospective
acceptance**, not those promotion-only premises. Reuse the four §7.6 witness conditions (same enactment, same
structure, basis/currentness, never counted before), with qualified independent acceptance of the exact merged
triple; branch the promotion-specific requirements on actual promotion/restoration. Carve-out promotion and its
release still belong to condition 4 at 7b, using L8i's existing owner.

Thus a missing acceptance appears as a missing proof, but does not make the frame nonexistent. `bind(j)` stays a
function of the first integrating ledger entry; actual cutover binding and the new admitted tenure are exercised
end to end at 7b-i, not claimed by 7a's preflight. A clean rebase preserves the enactment only with matching
structural delta and current basis; later iterations cannot borrow the witness.

### 7a-R6 — revision run and ordinary obligations, from ledger alone

**Owners:** catalogue §19.5 (“The run the cutover starts is X's enactment”), §7.5/§10.2; Manual §7.5;
register revision-10 row 3 (SD-230); PG 362af9f N6.

For native D1/D2 in the prospective frame, `rid_G(s) = (s, enactment-event(X))`. In the current representation this
is `(s, 'enactment:' + producing_task_id)`. `Runs.rid` currently detects revision, scope and kind changes but not
a pure mode change; add the shared cutover-tenure-start predicate. An unchanged-tree cutover still starts this
run. `Support.eligible_gate_decisions`, `Runs.named`/`in_run`, the counting revision-assessment premise and the
workflow's run parameters must all agree. A reissued/new producing task is a different enactment even with the
same actor and bytes; no first task's judgment counts for it.

Use `Workflow` on the real `frame_state`, not an independently constructed list. Before eligible answers:
`ACCEPT(s)` is derived; native D1/D2 also derives `REVIEW(s,r)` when no counting assessment already answers it;
policy-required ordinary gates and carrier-item gates retain their existing predicates. **Run naming is fixed at
the assessment record's admission, not at the later head** (catalogue §10.2, SD-25). Let `a` be the carrier's
original result, `p_a` its position, `c` the cutover record (`p_c > p_a`), `r` the candidate revision, and `r_old`
the admitted run at `p_a`. For the unchanged revision/scope/kind control with no intervening related change:
counting at a later head still tests acting/standing there; only the named run is immutable.

| State or record | Required run/counting consequence |
|---|---|
| `a` at `p_a`, even if its slot names `(s,r)` | `Runs.named(a,s) == r_old`; no cutover record exists yet |
| Carrier frame after `c` | `Runs.rid(s) == (s, 'enactment:' + producing_task_id)`; `a` is not in this run and cannot count |
| Fresh result `b` answering this frame's `REVIEW(s,r)`, admitted after `c` | `b` names the new run; it counts only with complete exact assessment, acting and standing (`base != F`) |

Keep `REVIEW(s,r)` (represented as `REVIEW_REVISION`) derived/open until such a counting record answers it.
`ACCEPT(s)` and required ordinary gates wait on that premise; then normal basis, qualification and independence
requirements still apply. The proposed positive path is an actual new revising-review task in this same frame,
issued and answered after `c`. Do not append another result to the already-ended producing task, retarget an old
assessment, relabel an envelope, or mutate cached/persisted run names. Replaying `a` later still uses `p_a`.

For a **changed-revision** carrier, its original result already names X's enactment at `p_a`, and retains that
name after `c`. A complete, standing exact `(s,r)` assessment in it can therefore count after cutover. Catalogue
§13.5 and `plans.required_slots` require the D1/D2 AUTHOR contract's `revision_assessments` independent of mode;
however a LEGACY-governed issued brief takes `Renderer._legacy` (frozen Core route), not the native slot-rendering
branch. Do not claim that brief already supplied a native assessment or widen it here. T9 explicitly supplies
and qualifies a complete assessment for this changed-revision control; with absent/incomplete/non-standing
assessment it must instead take the later revising-review route. A filled `NONE` is not an exact assessment.
D3/D4 get no D1/D2 revising-review obligation. No unconditional obligation is demanded after discharge.

The signed mode record is condition 6's decision and condition 5's attestation. No `GATE(cutover)`, new system
obligation, duplicated gate-decision record or automatic G4/project approval is introduced. Derivation can show
its identity and scope from the ledger; it cannot infer that the human's enumeration of legacy work is complete.

Two fresh histories fed the same qualified prefix, content trees, policy and recorded bindings must yield the
same frame existence/mode, run, prospective witnesses, normalized obligation identities/targets/parameters/holders,
discharge states and record-validation verdicts, regardless of journal content or absence. Pin the recorded
observation for validation; no live ref or clock is an input to this determinism assertion. Exercise the real
Dispatcher/brief consumer with those derived obligations as well as comparing derivation. Mock neither Workflow,
Support, frame construction, qualification nor Admission to make the assertions pass. Journals may affect issue
selection, not the derived obligations or step-2 reference verdicts.

**Named T13 composition: `cutover4_dispatch_fixture` (test-local).** Use a temporary signed `/4` genesis with
fixture opt-in, the real `AdmissionHome` and `Admission` with `lifecycle_kinds={MODE_TRANSITION}`, local content,
ancestry/parents and recorded observation, and no publisher. Use fixture trust roots, real qualification/readback,
`Dispatcher`'s production `schedule.ready` -> `issuable` -> `brief_for` -> `issue`, its real `Journal` and issuer,
then the normal signed request validation/submission path for the returned revising-review/acceptance records.
A test-local entry policy permits only the required scratch records; it grants no production opt-in. This is
not `fixture_collection_admission`, which must still reject `/4`, and not a synthetic obligation/envelope shim.
Build the carrier and cutover prefix through Admission. Compare derivation with contradictory/empty/unavailable
journals; exercise issue on a fresh journal with available serialization surfaces. Only scheduling may differ.
No CLI entry, collection publisher or production constructor is added.

### 7a-R7 — native target ruleset is not an arbitrary token

**Owners:** GL 7a's GR29 constraint; PG GR29 latent difference; SD-229; Manual §27.3 and task-envelope rules.

`is_mode` proves shape only. A proposed native target must pin the exact system in force, `/4` on these fixtures;
`NATIVE(/3)` on `/4` is refused before append and likewise rejected by replay. The source is compared in full.
Normal signed task authentication already checks `governs.ruleset == system` under `MODE_INHERITANCE_SYSTEMS`;
ensure `/4` selects that check. All derived native obligation briefs and envelopes must name `/4`, while a
legacy carrier task remains pinned to the process under which it was issued. Do not relabel its old binding as
native or manufacture a new run from a ruleset-only difference. Test the actual `brief_for`/envelope/Admission
path, not just a parser or token equality helper.

### 7a-R8 — partial build must stay safely partial

**Owners:** PG 7a/7b split; GL §4.11 7b-i; Manual §19.1/§19.5/§7.6; SD-229 F1 unchanged.

7a admits a record and derives its prospective frame. Until 7b-i implements all conditions and the integrating
fold, a carrier with such a record is **not integrable**, including unchanged-tree and rebased carriers. Keep an
explicit `SCHEMA_UNSUPPORTED` non-merit integration guard in `engine.integration_codes`, reached before any
publisher effect. Reject a manufactured accepted integration of that carrier in `/4` readback as unsupported
(`Undecidable`), including cold/checkpoint-resumed derivation. The latter is a malformed-history diagnostic, not
an accepted integration fixture. Do not implement the mode change simply to make that diagnostic read.

The guard is temporary within the staged build: 7b-i replaces it with the real `ENACTMENT_CUTOVER` conditions and
mode fold in one coherent slice. Its test is explicitly tagged for that replacement; no new runtime flag or
policy setting owns the staging boundary. `/4`'s admitted-integration/readback meaning changes in place at
7b-i (as fixture-only L8m did on `/3`): **7a-era `/4` fixture ledgers are not replay-stable across 7b-i**. Preserve
these receipts with their implementation commit and stage; rebuild/requalify fixtures for 7b-i. Tag T12 and T15's
premature-integration assertions for replacement, never silently reinterpret an old receipt. A carrier without a
cutover record may integrate normally; a later record then fails R3's already-integrated window, leaves mode unchanged, and creates no `VIOLATION` (f03b15e N5).

### 7a-R9 — real-ledger effect and inherited controls

**Owners:** F1/GR13, GR9 as amended, R109, SD-194 and SD-229; Manual §26.1.

No native cutover functionality becomes reachable through the real shadow composition: default
`Admission.lifecycle_kinds` is empty; neither `observe_only` nor the retirement constructor opts in. An explicitly
opted kind still runs its installed entry policy before state access; F1 refuses `MODE_TRANSITION`. Normal request
submission refuses lifecycle-tier records, and native cutover needs an admitted `TASK_RESULT` carrier unavailable
on F1. `/4` additionally requires signed fixture genesis with the existing fixture opt-in, which production
`admit_genesis` does not grant. The real composition remains publisher-free. L8i already owns `LEGACY_RELEASE`;
7a neither rebuilds it nor opens it in production.

Shared code **is** reachable: schema/readers, old-system dispatch, frame queries on old records, authentication,
and ordinary derivation. Their old behavior and F1 refusal must be regression-tested; “new system” does not prove
zero impact on them. No real shadow ledger was opened to make this argument. Test production constructors on
scratch homes with valid signatures, both default and deliberately opted-with-F1, with no append/no mode effect.
A replacement of equality guards by `SUPPORTED_SYSTEMS` without old-system counterexamples is not acceptance.

### 7a-R10 — downstream work and disclosure stay with their owners

**Owners:** GL §4.11 7b-i..iv/L9g; PG §4 group 7; register revision 10.

| Owner | Owed work not built by 7a |
|---|---|
| 7b-i | All conditions 1-6 at `integration_codes`; condition 1 at the held pre-cutover triple and domain minimum (including policy parsing decision); SD-232 condition 2; §7.6 final binding; earlier promotion plus applicable release for carve-out; quiescence and signed decision as integration premises; `ENACTMENT_CUTOVER` placement/non-merit wait; mode/tenure fold at the integrating entry, including empty-tree integration and replay/checkpoints |
| 7b-ii | Native unit-entry form/geometry, conditions on source/destination subjects, destination's new acceptance, source release, old-domain release; no acceptance or tenure invented for a part |
| 7b-iii | Baseline object closure, rollback signer and origin, subject rollback at its own admission versus unit rollback at integration, `ENACTMENT_ROLLBACK` boundary, `UNGOVERNED` refusal, “stop Admission” reading; fresh legacy acceptance, no revived imports |
| 7b-iv | Re-cutover as a new task/enactment/run; post-cutover fencing/`OVERTAKEN`, retained native mode on legacy bytes, invalidity, ordinary-native reapplication or rollback; requester identity cannot reuse the old tenure |
| L9g / Phase G step 12 | Group-7 assembly at real owners, especially two carriers after actual cutover and late record after ordinary integration, cold/checkpoint replay; inherited review/revisit triggers |
| L10 | SC-L9T1-1 and SC-G2 limits; all unexecuted 7b halves until performed; temporary integration refusal; legacy enumeration as human attestation; no G4/project approval or real-ledger qualification; T2/W1/W2/W3 later Manual wording; revision-11 dependent strands and its adverse item-review Manual precondition; B9-G19's remaining token placement and other inherited disclosures |

## Build slices and acceptance at the real owners

This is a proposal for a later authorized build. Paths below are proposed affected surfaces, not changes in this
commit. Preserve one tracked detailing file in this run. Within a later build, no slice continues past failed
stage checks, and no hand-written history closes an Admission claim.

| Order | Proposed files / work | Acceptance boundary and tests |
|---|---|---|
| 1 | `ledger/schema.py`, `ledger/read.py`, `admission/genesis.py`; close subject-cutover objects and add `/4`; install old-system refusal in `admission/engine.py` and `history.py:_entry_system_problem` before widening readable shapes; audit version dispatch in the R1 list (including execution compatibility). Add `tests/ssds/test_phase_g_7a_schema.py` and `_activation.py` | Real `record_violations`, authenticated `verify_chain`, signed `prepare_genesis`/`admit_genesis`; old systems retain behavior, fixture opt-in required; T1-T2. Do not enable native producers before closure |
| 2 | `derivation/mode_moves.py` (shared record/window query), `admission/engine.py:admit_lifecycle`, `derivation/history.py` pre-entry replay/cache/checkpoint handling; install R8 integration/readback guard in the same slice. Add `_admission.py` | Signed fixture Admission appends exactly one valid lifecycle, no mode/tenure change; every refusal appends nothing. Cold/warm replay agrees and detects invalid historic proof. T3-T7/T12/T14/T15 |
| 3 | `derivation/frames.py`, `structural.py`, `state.py`, `enactment.py`, `support.py`, `runs.py`; add prospective mode, covered subject scope, tenure-start classification and cutover-specific §7.6 proof without promotion baggage. Add `_frames.py` | `frame_state`, real Support/Workflow and preflight on admitted signed records; missing acceptance leaves a frame and a missing proof; no false mixed-mode finding; no unit-native leakage. T8/T10/T11 (structural/prospective witness assertions only; assembled counting is T9) |
| 4 | `derivation/workflow.py`, `briefing.py` and `dispatcher/schedule.py` only where their real frame consumers need the delta; normal Admission target/authentication path. Requires the exact completed revision-11 build bound above; reconcile it rather than duplicate it. Add `_derived.py` and `_replay.py` | Ledger-only obligations, targets, holders, run parameters, eligible gates, brief/envelope and reference verdicts; same ledger/different journals. T9/T13. Gate readiness follows real predicates, not manually inserted answers |

Small shared queries may stay in the existing owner or a cohesive `derivation/cutover.py` if that reduces cycles;
its exact filename is delegated D4, not a new architectural component. No duplicate mode store, persistent
cutover registry, new plan language or journal-owned semantic fact is proposed.

Each test has one owning slice at the first complete real-owner boundary: slice 1 T1/T2; slice 2
T3-T7/T12/T14/T15; slice 3 T8/T10/T11; slice 4 T9/T13. Slice 3 may inspect frame/preflight predicates using
explicitly qualified premises, but only slice 4's admitted assessment trajectory qualifies assembled readiness.
Re-running a prior test as regression does not move its owner.

### Test matrix: expected values come from the owners

Every new test cites the owner and discriminator in its docstring. The table fixes semantic outcomes; refusal
prefixes are the proposed D4 mapping in R3, not values harvested from the baseline. Existing baseline failures
of newly required behavior are diagnostics, never accepted expected outputs.

| ID | Fixture/action | Expected value and independent owner |
|---|---|---|
| T1 | All four closed mode shapes; extra/missing/wrong nested members; valid empty quiescence, all 3 run kinds × 3 dispositions; duplicate exact run with differing disposition; distinct kind/same locator; limits 0/1/4096/4097 | GR28/D-C7: mode shapes recognized, malformed mode rejected; SD-228/S-25: empty list and each valid pair accepted, duplicate rejected, different typed identity allowed; R2 delegated locator bound; malformed incoming record `SCHEMA_RECORD`, authenticated malformed chain halts at its position with previous readable prefix |
| T2 | R1 per-reading old-system counterexamples; signed `/4` genesis, default genesis, `/1`-`/3` native record submissions, attempted `RULESET_ADOPTION` both directions, unit/rollback native forms excluded from grammar; new subject form on each old system | SD-229: `/4` only with fixture opt-in, no old-system native activation or in-place upgrade; R2: unit/rollback forms `SCHEMA_RECORD`; new shape-valid subject form on `/1`-`/3` `SCHEMA_UNSUPPORTED` at activation; no append/effect. Old systems' known valid records keep exact derived behavior |
| T3 | Designated human; agent; unknown/bad-signature human; registered non-holder; absent designation; holder change at held head; replay at original prefix | Manual §3.5, SD-230/S-26: only verified designated human admits; R3 failure mapping; admission-time policy is used for historic admissibility, later policy never rewrites that fact |
| T4 | No admitted result (journal alone knows task); bogus frame; admitted frame; carrier result then valid record | Catalogue §19.5 and 362af9f N6: first three refuse `ENACTMENT_FRAME`, last may admit, no mode change; lifecycle not admitted via ordinary request |
| T5 | S5 §19's four inputs; additional positive AUTHOR D1/D2/D3, negative AUTHOR D4, MIGRATE D1/D2/D3, wrong/missing subject in `affected`, subject only in `governing`, only in another item's `affected`, wrong-domain AUTHOR on empty write scope, carrier domain change, unaccepted/wrong item binding | S5 `cutover_record_after_carrier_integrated_refused`: `(True, False, False, False)`; Manual/catalogue §19.5 and 61cd09b N6(a,c): §19.5's authoring route and §13.2's one-domain rule plus R3's explicit `affected` binding: each missing/wrong-subject or authority-mismatch single fault gives `ENACTMENT_FRAME`, no append; correct-domain AUTHOR with resolved `affected` admits even with unchanged tree/empty write scope. Merely governing `s` never suffices. The fourth S5 case fails duplication, not AUTHOR-kind legality; isolate both |
| T6 | Second record with changed bytes; record in clean rebase's frame of same enactment; different subject same carrier; already integrated carrier with no prior cutover; fenced/overtaken already integrated carrier | Catalogue §19.5: duplicate of `s` refused across frames; distinct named subject not duplicate; late record refused, admitted mode unchanged, no new `VIOLATION`. First-cutover publication trajectories are 7b fixtures only; ordinary carrier integration can exercise late-window refusal now |
| T7 | Entire signed `from` differs (including legacy protocol); wrong native ruleset; native-to-native ruleset change (same or distinct token); non-native target with quiescence; reserved/part/external target; UNCLASSIFIED side | SD-228 source binding, GL 7a/GR29 and Manual §19.1: R3 refusals, no append/effect: unequal modes with UNCLASSIFIED side `REF_MODE`; NATIVE-to-NATIVE or non-native target with quiescence and no UNCLASSIFIED side `SCHEMA_RECORD` (from a `NATIVE` source, a staged refusal of the rollback form, tagged for 7b-iii: RN9). A shape-valid wrong-system native token is not silently accepted |
| T8 | Valid record for unchanged-tree whole subject; another pending frame; unrelated unit membership move alongside it; missing acceptance | Catalogue §7.4/§19.5, M3: own frame exists, mode native for subject and parts, unrelated frame/admitted state stays source mode; unsupported unit move remains structurally refused. Missing acceptance leaves frame existing but preflight waiting |
| T9 | Unchanged-tree D1/D2 carrier result with exact assessment before cutover, then cutover, then actual revising-review task/result after it; changed-revision AUTHOR control with complete counting slot; absent/incomplete/non-standing slot; new enactment identical bytes; D3/D4 | Catalogue §10.2 admission-time naming and §19.5: R6 table's exact runs; early result stays `r_old`, cannot count; REVIEW open and acceptance/gates waiting until later standing in-run result counts. Changed-revision result names X throughout and may count; LEGACY brief stays frozen Core, contract slot still required by §13.5. New enactment cannot borrow old run; D3/D4 no revising-review; earlier-run gate decisions ineligible. Repeat cold/warm to exclude retroactive naming |
| T10 | D3/D4 control with qualified independent exact-triple prospective acceptance; wrong enactment/structure/basis/actor; clean rebase preserving all; whole legacy subject without promotion-only release/basis | Manual §7.6/§19.5: current qualifying witness only; same-enactment clean rebase can reuse, later iteration/changed structure/stale basis cannot. Whole-subject cutover has no promotion-only prerequisite. No admitted native tenure until 7b integration |
| T11 | Source legacy protocol changes after record, or supplied post-cutover derivation history with parallel carriers | Catalogue §7.4 and 051cce3/63ddf91 N5: second pending frame absent, `no_frame='ill-formed'`, records cannot be current, no second tenure. Supplied native history is derivation-only, not an Admission pass; complete two-carrier test owed to 7b |
| T12 | Conditions 1/2/3/ordinary gates unmet while record is otherwise admissible; attempted carrier integration after record | Manual §19.5: record admits before conditions; R8 staged implementation: integration refused `SCHEMA_UNSUPPORTED`, no publisher effect/mode change, no merit retry spent. It does not assert `ENACTMENT_CUTOVER` or condition-1 threshold correctness |
| T13 | Two independent histories, same signed prefix/content, contradictory/empty/unavailable journals; checkpoint discarded/resumed; issue actual native frame task | Manual §26.1, PG 362af9f N6: identical normalized obligations/discharges/run/reference verdicts; briefs/envelopes pin `/4`; journal-only identity cannot satisfy references; actual Admission validates the records produced by the real task path |
| T14 | Default `observe_only`/retirement constructors on scratch homes, valid transition; opt-in combined with F1; default signed `/4` genesis | F1/GR9/SD-229: refuse before semantic mutation, ledger length and mode unchanged, F1 logged once when invoked; publisher absent; no production constructor supplies opt-in |
| T15 | Same-prefix old-system cold/warm replay; manufactured new subject form on `/1` and `/2` and `/3`; new `/4` record replay, corrupted approval/designation/source/window, manufactured premature cutover integration, context-system compatibility matrix | Manual §7.6/§21.6/§27.3 and SD-229: cold/warm equality; old systems with new form `Undecidable` before fold, never `KeyError`; invalid new historic semantics undecidable, premature integration unsupported, earlier admitted semantics unchanged; older execution contexts do not gain `/4` readability solely because a supported-system set grew |

For T10 the actual cutover `bind(j)=k` and its one-tenure-only property remain 7b-i/iv acceptance; 7a tests the
prospective proof and re-cites S5 §7's model. T10 uses D3/D4 so it does not bypass the D1/D2 assessment
sequence assigned to T9 at slice 4. Do not seed the bound acceptance and claim the binding path tested.
T13's reference checks use the production validation entrypoint with recorded observation and prefix, no
publisher; publication-dependent outcomes are not replayed by pretending current live refs are historic inputs.

**Discriminating mutants owed in the later build:** remove designation (T3); use `governing` or latest item for
naming, or omit AUTHOR authority equality on empty write scope (T5); use task journal for carrier/run
(T4/T13); key duplicates on record bytes or frame ID instead of subject/enactment (T6); enact native mode at the
lifecycle record (T8/T15); skip source comparison or leave `no_frame` inconsistent (T11); omit mode-only run start
(T9); recompute earlier assessment run with post-cutover visibility (T9); import old acceptance through the
admitted tenure (T10); apply promotion `_proof` to cutover (T10); exempt
all mixed-mode findings (T8); use a global supported-system set for old execution behavior (T15); remove either
F1 or the lifecycle opt-in (T14); permit integration before 7b (T12/T15). These are tests of the future build,
not mutations performed during this drafting run.

**Regression owed to that build:** focused tests after each slice, then the complete affected SSDS suite file by
file, architecture fitness, signed lifecycle/authentication/replay/checkpoint and existing frame/L8i/L8k/L8n/L9e
coverage, and the accepted model seed suite. Run repository-prescribed inherited protocol checks for assembled
handoff without changing protocol source. No protocol package regeneration is warranted by this document alone.
Any newly necessary production-source or generated-source change routes through its own acceptance workflow.
One process at a time; read `/proc/loadavg` first, keep one job while the 1-minute load exceeds 24, no campaigns.

## Stakeholder questions and reopen conditions

**No new C-7a question is required by this draft.** SD-228 to SD-232 already settle the forms, designation,
activation choice, ordinary-gate reading and condition-2 decisions. `/4`'s name, diagnostic prefix reuse, ordering,
local helper placement and the temporary guard are proposed D4 choices. No empty numbered question is invented.

The inherited SC-L9T1-1/SC-G2 decisions remain with their named Manual owners, not new C-7a questions. Stop a
later build and formulate a concrete `C-7a-1` with alternatives only if these readings cannot preserve an accepted
parent, an older system's history, or an actual required consumer. In particular: no new architectural state or
authentication exception to break a frame/acceptance cycle; no owner change to make a failing test pass; no
real-ledger access; no unstated rule for legacy-run completeness; no absorption of a 7b condition into 7a.
The Claude-family check may identify a new question; nothing here pre-decides its answer.

## Probes, evidence envelope and delivery

Scratch evidence home (the only permitted source-repository write location):
`/home/samjin/agent-skills/scientific-software-development-system/scratch-l9-2026-11-20/7a-detailing/`.

| Artifact | Execution/result | Claim limit |
|---|---|---|
| `source-bindings.json` (original draft run) | Baseline, handoff SHA-256, source blobs and SHA-256 hashes recorded | Identity binding, not semantic approval |
| `activation-inventory.txt` | 81 source lines matching exact system/opt-in markers | Bounded search inventory, not complete dependency proof |
| `probe-baseline.py`, `.log` | Closed-mode positives/negatives; current SD-228 form rejected; real signed `/3` lifecycle refuses old native spelling and new form; fixture position `3 -> 3`, mode stays `LEGACY(7.2.1)` | Baseline feasibility/refusal observations; no `/4` build or acceptance |
| `probe-regression.log` | 10 tests passed in 2.817s: `test_phase_g_step6.TheModeObject`, `.AtRead`, `.TheGuard`, `test_gate_lift_l8k_l8n_activation.SharedGenesis` | Existing closure/read/authentication/guard behavior on scratch fixtures; not 7a positive qualification |
| `probe-models.py`, `.log` | 10 selected `settled` cases matched: all 9 S5 §7 cases plus S5 §19's cutover-window case | DS-001 design evidence; alternative readings not run; no real-owner replacement |

The original draft run's commands ran from `/tmp/codex-7a/orchestrator`, with `PYTHONPATH=src`,
`PYTHONDONTWRITEBYTECODE=1` and
`/tmp/claude-1000/ssds-runtime-20261115/bin/python`; scripts and outputs are retained above. The regression command
was `python -m unittest -v tests.ssds.test_phase_g_step6.TheModeObject tests.ssds.test_phase_g_step6.AtRead
tests.ssds.test_phase_g_step6.TheGuard tests.ssds.test_gate_lift_l8k_l8n_activation.SharedGenesis`, using that exact
interpreter/environment. Load checks before the three diagnostic executions were 3.77, 3.78 and 3.89 for the
1-minute load; no jobs ran concurrently. Small metadata/file checks used ordinary local tools. No network.

**Repair evidence (this run).** `repair/source-bindings.json` binds this handoff, the cross-family check,
its reviewed candidate and the exact owners/code read. `repair/probe-repair.py` / `.log` ran 11 selected S-25
form controls, then the real baseline scope/slot/run owners on two derivation fixture histories (unchanged and
changed revision). All matched: unchanged result names the admitted run; changed result names its producing
enactment; bound `affected` resolves the positive/wrong/empty cases; D2 AUTHOR requires the assessment slot.
These fixture histories do not test Admission. `repair/probe-runs.log` records **9 existing run tests passed in
0.206s** (`tests.ssds.test_runs.RunCurrency` and `.RunGates`), real derivation coverage only. Each process used the
same interpreter/environment above, sequentially, after `cat /proc/loadavg` (1-minute loads 5.26 and 5.32).
The cross-family check's `review/probe-forms.py` / `.log` was read; its relevant values were independently rerun
among the 11 controls. No future `/4` or post-cutover behavior was executed. The source has not changed, so the
original baseline diagnostics above are retained as prior evidence, not reported as rerun here.

**Required disclosure answers.**

- **Material findings:** B1-B3 are repaired in this proposed text: bound `affected` and AUTHOR authority;
  separated shape/semantic refusal and explicit staged grammar; admission-time run naming with later counting
  assessment. N1-N8 are applied. The original positive `mode` closure evidence remains applicable. No new
  SERIOUS CHALLENGE or stakeholder question; SC-L9T1-1/SC-G2 remain open, and the revision-11 build precondition
  remains unfulfilled in this clone. No scientific finding is asserted. The repair awaits cross-family recheck.
- **Realized results / gate evidence, null envelope:** no scientific results or G2/G3/G4 acceptance evidence
  produced or reviewed. Engineering diagnostics were produced/inspected: exact owners, the cross-family check,
  11 form controls, two baseline run histories with scope/slot controls, and 9 existing tests. Materially
  unexamined: built `/4`, new carrier/signature guards, post-cutover assessment/Dispatcher trajectory, actual
  integration/rollback/re-cutover, full regression, real shadow history and independent repair Review. Those
  omissions prevent qualification or acceptance claims; T1-T15 are future build obligations, not passes here.
- **Variants:** two successive draft candidates in the known lineage (`61f6fac2` and this repair), one unchanged
  production baseline, zero implementation variants and no delegated runs. This repair used 11 selected settled
  form controls, two deterministic run-history controls and 9 existing tests. The three `affected` controls and
  required-slot check were repeated on both histories, not six independently selected variants. Selection was by
  B1-B3 and N1-N8, not performance. No scientific dataset or held-out reuse. Original run: ten focused tests, ten
  settled model cases and its logged shape/refusal controls; reviewer: six form cases, overlapping this run's
  11 (overlap is not additional unique variants). Historical exploration before the pinned baseline is unknown;
  no whole-history trial count or independent empirical corroboration is claimed. Changed/unchanged histories
  are discriminators, not rival implementations selected for a winning outcome.

No retention/projection product change: only this proposed draft and scratch diagnostics are delivered. Intended
readers are the cross-family reviewer and later builder. Routine questions about what was inspected, what remains
unbuilt, which owner fixes an expected value and which decision is still open are answered by this artifact and
its logs. No new product inspectability surface is proposed; findings and probe results are answered through this agent report only. No production source, tests, Manual, catalogue,
register, plans, models, PEM, release state, real ledger or remote ref was changed by this run.
