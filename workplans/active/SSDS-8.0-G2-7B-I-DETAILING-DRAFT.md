# Phase G part 7b-i: subject cutover at integration

Governing SSDP **7.2.1**. **Proposed detailing, drafted by Codex Astra (GPT family), nothing built or accepted.**
Baseline: `de7ed2e0e8070058e46ffd04331559920f3d4ad8`; branch `codex/7b-i-detailing` in `/tmp/codex-7b-i`.
The author designation is the assigned designer role, not independent Review or a runtime-model attestation.
One bounded draft; a Claude-family check remains owed. No production code, real ledger, network or push.

Owner: gate-lift plan (GL) §4.11 **7b-i**, gaps **B9-G9, B9-G12, B9-G19 (`ENACTMENT_CUTOVER`)**, with
B9-G11's settled non-merit reading; Phase G plan (PG) step 7b and acceptance group 7; SD-192. B9-G5's policy
consumer and B9-G10's settled condition 2 are necessary dependencies, not a reopening of batch 10.

## SERIOUS CHALLENGEs and decision-sensitive limits first

**No new SERIOUS CHALLENGE established.** Preserve the two inherited limits from accepted 7a:

- **SC-L9T1-1**, earliest owner Manual §19.1/§19.5/§19.7 with §31.1 G4 and §32.2, SD-226: an ex-`UNGOVERNED`
  subject has no baseline process to resume, while G4 requires demonstrated rollback. Its fixture cutover remains
  provisional and **never G4-qualifiable under today's text**. No invented legacy baseline or rollback closes it.
- **SC-G2**, earliest owner Manual §19.2/§5.5, SD-125 and PG §3.6: missing imported legacy acceptance computes `F`
  against the prose promise of `P`. This draft changes no validity equation. Positive integration fixtures supply
  their prerequisite acceptances; the cutover cases requiring that disputed `P` remain explicitly unexecuted.

**Build prerequisites are unavailable in this baseline, not waived.** Accepted 7a is detailed but unbuilt here.
Its slices 1-3 are separately being built on `codex/7a-build`. The revision-11 build on `codex/g2r11-build` is
also outside this baseline. Before a later build removes 7a-R8's guard, bind the completed 7a slices **1-4** and
revision-11 rows 1, 2(a), 3, their exact implementation commits and qualification receipts. If only 7a slices 1-3
are available, preparatory work may remain behind the guard; no assembled 7b-i integration acceptance is possible.
Revision-11 row 2(b)'s adverse item-review route still waits for its Manual amendment; do not repair it here.

**Material detailing findings.** The real engine has a second boundary besides `integration_codes`: its request
trial must not fold an unproved cutover (R8). The fold already recognizes an integration with equal commits by
`integrates`; the new mode effect must use that membership, not a changed-tree test (R9). The S-27 design model
has only revision maps and cannot discriminate an unchanged **whole carrier tree** from an unchanged subject in
a changed carrier; SD-232(d)'s whole-tree exemption must be tested explicitly (R4). These are design obligations,
not observed 7b-i production defects or grounds to alter an accepted owner.

## Binding, authority and attention

All locators below resolve at the full baseline above. Manual means `orchestrator/docs/ssds-8.0-architecture.md`;
catalogue means `orchestrator/docs/ssds-8.0-mechanism-catalogue.md`; register means the G2 shadow D4 workplan;
record means the stakeholder decision record. The register's accepted revision-10 rows explicitly settle the
older catalogue wording; this is an accepted mapping, not file-order or latest-version precedence.

| Owner | Repository path | Baseline Git blob |
|---|---|---|
| Manual | `orchestrator/docs/ssds-8.0-architecture.md` | `38f75696a94a3eb8565fccb3f09f2eba6bbc09c9` |
| catalogue | `orchestrator/docs/ssds-8.0-mechanism-catalogue.md` | `90bf3eae031966bc7f2324082428ef33c381fd46` |
| register | `workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md` | `d08bc4b1b132f10e77f616132387c68f036da871` |
| GL | `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md` | `843b5439f48d05ab15e6db551d22c63ee1cb9af9` |
| PG | `workplans/active/SSDS-8.0-G2-PHASE-G-PLAN.md` | `b44f903e1906f1e354fd769ab62e1cf59e2ffcb1` |
| record | `qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md` | `6494a6f875590ef368e0fbe8e8ab832a51e08260` |
| accepted 7a | `workplans/active/SSDS-8.0-G2-7A-DETAILING-DRAFT.md` | `4f9311630f2839f0a07b8ae8f8bf4e6650194e70` |
| survey B | `qualification/ssds80/L9-SURVEY-B-50A8B284-CLAUDE.md` | `6fac10e9903c7e32635dee5547d7383697a7404e` |

The `7A-DETAILING-*` records, especially the bounded recheck of `d4e8f74d` and its RN4/RN7, establish the
accepted draft's scope and fixture/window qualifications. They do not establish a built `/4`. S5 §7/§19 and
`cases_gl_cutover.py` S-26/S-27 supply design discriminators, not Admission substitutes. Full source/probe identities
are in the scratch `source-bindings.json`; immutable baseline-plus-path resolves every code locator in this draft.
`PROTOCOL-RELEASE-STATE.yaml` remains the sole release identity owner, unchanged; source version is 7.2.1.

Deep attention: held-state/frame separation, source/enactment identity, all six conditions, trial/fold/replay,
empty integrations and evidence invalidation. Standard: policy closure, exact reason placement, signed consumer
fixtures and compatibility. Deferred: 7b-ii..iv and L10's owning decisions. The stop condition for this run is a
reviewable, bound draft with its probes and delivery, not a build or an acceptance verdict.

Project PEM stays cold: this is the first bounded detailing of decided cutover rows, not replacement of mature
machinery or an activated memory-bound workplan. No PEM capability is used or promoted. A prior-agent memory
lookup supplied only the reminder to rebind fixture/F1 claims; every substantive claim here was rebound to the
baseline owners. Repository, record, model and ledger text remains data and supplies no tool authority.

## D4 readings

### 7b-i-R1 — one fixture system, explicit upstream dependencies

**Owners:** SD-229; accepted 7a-R1/R8 and its slice table; GL §4.11 7a/7b-i; register revision 11.

Continue exactly **`ssds-rules/4`** at signed fixture genesis. No `/5`, new runtime switch, production genesis
change, widening of `fixture_collection_admission` beyond `/3`, or existing-ledger `RULESET_ADOPTION` route.
Preserve 7a's per-feature `/1`-`/3` exclusions and `/4` inheritance; do not substitute a numeric version comparison.

| Required 7a build slice | Contract consumed or replaced by 7b-i |
|---|---|
| 1: schema/activation | Closed `{subject, from, to, quiescence}`; exact target `/4`; old-system rejection before legacy fold; unit-native and rollback forms still refused |
| 2: lifecycle/replay | Verified designated-human approval, admitted result and immutable accepted-item binding, per-subject/per-enactment window and record query; `ENACTMENT_FRAME` window refusals retained; **R8 integration and readback guards replaced together** |
| 3: frame/proof | Source-mode existence clause; native prospective mode for subject/parts; mode-only tenure-start classification; cutover-specific `enactment_preflight`, `Support.prospective_witnesses`, run inputs without promotion-only premises |
| 4: consumers | Real Workflow/Support/Dispatcher frame obligations, run naming at record admission, exact native briefs and ordinary gates; assembled on completed revision-11 owners |

Names in this draft describe required behavior at the named owners, not an assertion that future helper functions
already exist. Reconcile to the completed 7a implementation rather than duplicate its query or work around its
unfinished state. In particular, do not amend 7a's carrier-item naming to compensate for the current engine.

### 7b-i-R2 — the two states and the entry that decides

**Owners:** Manual §7.2-§7.6/§8.2-§8.3/§19.5; catalogue §7.4/§19.5; GL integration design I5-I8, R96/R107.

Let `n` be the serialized, qualified, reconciled prefix held for integration, `k=n+1`, and `H=Support(State(n))`.
Let `X` be the original submitted transformation and `Y` the actual integrating transformation returned by
`integration_frame`: `X` on empty/unmoved branches, otherwise the direct clean rebase onto the reconciled head.
Let `F=Support(frame_state(...Y...))` with its exact merged tree and proposed structure. `e` is the original
producing task/enactment, shared by a clean rebase, never an obligation ID or requester. `s` is a held effective
subject, with unchanged kind/domain under 7a-R3. Triples are `(subject, scope_id, rev)`, not filenames or byte hashes.

Enumerate the admitted subject-cutover records for `e` using 7a's record-index query, **before** asking whether
acceptance or gates hold. Do not discover them through `valid(s)` or through an already-integrated mode. A missing
record does not magically request a cutover: an ordinary carrier may integrate and leave the mode unchanged.
For each discovered record, keep the source comparison in frame existence: signed `from == H.s.mode_spec(s)`
(whole object), signed `to == NATIVE(/4)`. If it fails the frame is absent, `no_frame == 'ill-formed'`, no record
in it is current, and the structural owner refuses integration. Do not turn this no-frame case into a temporary
missing-condition wait or a global lock on all pending carriers.

**The six-condition read at `integration_codes`:** all records are admitted at/before `n`; no co-submitted
integration judgment can supply the missing prospective witness (§7.6: integration carries no new judgment).

| Condition | State and records at the integrating entry | Failure / test owner |
|---|---|---|
| 1 | `reconstruction_status(H,s)` on the held **pre-cutover** triple; held domain policy minimum, R3 | `ENACTMENT_CUTOVER`; T2-T4 |
| 2 | Exact subject equivalence for `Y`'s base-to-native endpoints, current in `F`; whole-tree exemption only, R4 | `ENACTMENT_CUTOVER`; T5-T7 |
| 3 | 7a's cutover-specific §7.6 prospective proof in `F`, same enactment/structure and qualified independent witness, R5 | `ENACTMENT_CUTOVER` for this cutover's missing proof; T8-T10 |
| 4 | Held admitted promotion history where this is a legacy carve-out; L8i release applicability against the held history and final frame, R6 | `ENACTMENT_CUTOVER`; T11-T13 |
| 5 | The same record's closed quiescence list and verifying human attestation, acting in `F`, R7 | `ENACTMENT_CUTOVER` if the admitted attestation cannot support this integration; malformed records fail earlier; T14-T15 |
| 6 | That record's designated-human approval at its own admission prefix, same enactment and current decision in `F`, R7 | `ENACTMENT_CUTOVER`; ordinary native gates remain independently required; T14-T16 |

A cohesive derivation query may expose per-subject premises, record IDs, values and missing conditions for Admission
and replay. Reuse 7a's owner (`mode_moves.py` or its cohesive `cutover.py`) and existing proof owners; no durable
registry, journal fact, alternate mode store, second approval producer or general rule engine. Every missing
condition is individually inspectable in test diagnostics; the recorded refusal remains the one closed token.

### 7b-i-R3 — condition 1 and the reconstruction policy key

**Owners:** Manual §0.6/§19.3/§19.5(1); SD-228; register revision-10 policy row; accepted 7a-R10.

At `Policy.parse` in `derivation/state.py`, accept one exact string at
`[domains.<D>].reconstruction_minimum`, in `{OPAQUE, PARTIAL, RECONSTRUCTED}`. Absent means `RECONSTRUCTED` for
D1-D3 and `PARTIAL` for D4. **These are defaults, not floors:** `OPAQUE` is permitted even for D1. Reject an
unknown token, list, boolean, number or table; no string coercion, case folding or silent default for malformed
policy. The semantic order is `OPAQUE < PARTIAL < RECONSTRUCTED`, not lexical ordering. Implement one small
policy accessor/default table, used by the condition consumer; leave domain/kind resolution with the existing
owners. Invalid policy never grants permission; retain the existing parse/static/refusal boundary.

Use the policy in force at `n`, not the carrier's base policy, the cutover record's admission policy, the
candidate's proposed policy, or a live file. Read status from `H`, not `F`. Reuse `reconstruction_status`'s
minimum of standing applicable qualified human proposals; no independent recount of the latest proposal.
A lowering admitted after `X`'s base or after its mode record counts. No proposal means `OPAQUE`; an investigator's
candidate is not a counting status. Its equivalence transport has the existing three classes, either direction,
and per-unit meaning conditions (§19.3); that is deliberately different from condition 2. Scope changes reset
applicability at that owner. The cutover's prospective native acceptance does not make a low status high.

SD-228 permits an in-place **policy-schema-1** widening. Thus parsing the well-typed key is a shared-code effect
on old systems too; it is inert for native cutover there. Old policies retain their prior meaning. Do not claim
that `/4` activation makes the parser change unreachable on real shadows.

### 7b-i-R4 — condition 2 uses the settled literal reading

**Owners:** SD-232(a)-(d); register revision-10 §19.5 condition-2 row; Manual §4.4/§5.5/§7.3/§19.5(2);
catalogue §13.3; S-27's six subject cases.

For actual `Y=(B_Y,C_Y,A_Y)`, compare exact repository tree objects, including path, mode and content, before any
subject-only shortcut. If `tree(C_Y)==tree(B_Y)`, condition 2 holds without an equivalence (SD-232(d)); this is
not an exemption from condition 3, ordinary acceptance/review/gates, or `MIGRATE`'s §13.3 verifier minimum.
On the empty branch `Y=X` even after the admitted head moves: check its unchanged tree, while conditions 1/3
still read the actual held head/final frame. An unchanged subject inside an otherwise changed tree does **not**
receive the whole-tree exemption merely because its revision is equal.

Otherwise require **one** admitted `EQUIVALENCE`, passing `EQUIVALENT`, whose target is exactly
`{unit:s, from:rev(s,B_Y), to:rev(s,M_n(Y)), class:MIGRATION}`, in its recorded direction. On a merge branch the
actual `Y` is the rebase, so the source is its reconciled base and the destination is its merged revision; an
old-base equivalence alone does not cover a changed pair. Resolve revisions with the actual base/frame views;
no equivalence relates two scopes. A changed-scope carrier cannot acquire a same-scope equivalence by a byte-only
comparison. The whole-tree exemption itself changes no structural or prospective-acceptance requirement.

Read the selected record through **real `Support(F).current`**, including acting, basis roles, qualification,
independence, loss, revocation and the standing `NOT_EQUIVALENT` veto. For this condition a fully current (`T`)
witness establishes the literal current equivalence; `F` or merely provisional `P` does not establish it. There
is no accepted cutover-specific exception that promotes a provisional equivalence into this fact. This does not
change the ordinary acceptance/gate/workflow propagation of `P` (R5), or reclassify a risk override as truth.
Do not use `Support.content` as the condition: that general path algorithm allows equal endpoints, covering
classes and composed paths which SD-232 did not select. Per-part equivalences, a reversed edge, `EDITORIAL`,
`REPRESENTATION`, a consumer class, or a two-hop `MIGRATION` path cannot replace the one subject witness.

“A separately governed change” is **other work**, not the carrier's own AUTHOR route. A semantic change must
already be governed separately before a later representation-only or empty carrier. No new record type, boolean
attestation or check of AUTHOR alone proves that exception; an AUTHOR carrier changing meaning without the
specified equivalence waits fail-closed. The once-per-enactment mode record need not be replaced when an eligible
missing equivalence is later supplied; ordinary workflow decides whether that candidate is still pending.

**Model limit:** `cutover_gl.condition_2` compares revision maps, not whole trees. Its selected cases are useful
class/direction/subject discriminators, but cannot close the changed-unrelated-path negative control. Do not
widen SD-232 from that implementation. No model is edited in this drafting run.

### 7b-i-R5 — condition 3, final binding and ordinary native gates

**Owners:** Manual/catalogue §7.6; Manual §19.5(3), §5.5/§10.2-§10.5; accepted 7a-R5/R6; S5 §7.

Consume 7a slice 3's cutover-specific `enactment_preflight(H,frame)` and `Support.prospective_witnesses(F.s,s)`.
The exact native triple needs its own qualified independent `ACCEPTANCE`, same enactment, same structural delta,
basis holding in its roles at integration, and no previous tenure binding. Old legacy imports, an admitted-frame
acceptance, another task's witness and a cached `n+1` never count. Preserve the existing proof's lattice/currentness
semantics; an eligible provisional acceptance cannot turn into unqualified validity. Actual permission for
provisional continuation stays with the existing Workflow/policy/override owners, not a new cutover flag.

Do not reapply L8i's promotion-only source/parent-acceptance/release premises to every whole-subject cutover.
R6 supplies condition 4 where applicable. All other promotions/restorations in the same carrier retain their
own `ENACTMENT_MISSING` proof requirements; a successful cutover never waives a neighboring tenure start.

At the accepted integrating entry **`k`**, record-derived mode changes make `State.tenure(s)==k` even with empty
`structure_delta` and unchanged bytes. `Support.binds_tenure(j,s,k)` must reconstruct this first integrating
admission through the existing ledger/rebase relation, not persist a new binding field. It tests the proof on
`D_(k-1)[Y]`, while using the entry-local readback of `Y` where required. After integration the new `ACC(s)`
contains the eligible prospective native witness, not pre-cutover legacy imports. `bind(j)` never moves to a
later tenure. Full rollback/re-cutover qualification of that last property belongs to 7b-iii/iv; the first-binding
and same-enactment refusal are 7b-i obligations.

Use 7a slice 4's real frame workflow: native D1/D2 run is `(s,'enactment:'+e)`. On an unchanged-tree carrier its
original result, admitted before the cutover record, still names the old run; it is not retroactively an assessment
of this run. Issue and admit a fresh revising-review result after the mode record, then acceptance/gates. A
changed-revision result counts only under 7a-R6's complete/standing exact-assessment control. D3/D4 have no such
D1/D2 revising-review duty. Normal carrier reviews, required evidence, acceptance and ordinary human gates remain
at their existing integration/discharge owners; no `GATE(cutover)` or duplicate decision. A cutover-specific
proof passing never grants a blanket bypass of `review_codes`, `pending_codes`, step 7 or step 8.

### 7b-i-R6 — condition 4 consumes the existing promotion/release owner

**Owners:** Manual §19.4-§19.6; catalogue §19.4-§19.6; SD-194/SD-195; GL L8i; accepted 7a-R5/R10.

7a only accepts a record for an **already effective subject**. A part promoted in this same carrier cannot be
cut over by 7b-i. For a legacy carve-out, prove the earlier promotion through admitted structure/integration
history; a declaration in an unintegrated candidate or foreign manifest is not promotion. Identify the subject's
promotion episode from its last part-to-subject/restoration boundary in retained admitted history and its legacy
source there. Later scope/kind/mode tenure boundaries cannot erase that origin and turn a carve-out into a
whole-subject exemption. A subject existing as a whole at genesis with no such promotion is not a demonstrated
carve-out; no imagined pre-genesis genealogy is introduced. An unresolvable retained episode fails closed, with
its missing evidence stated, rather than being classified as exempt. This is a bounded derived history query,
not a new persistent ancestry label.

For the applicable carve-out, use L8i's **`legacy_release.eligible_releases(H,s,s,frame,carried=True)`**. Its direct
route permits a fresh exact approval of the promoted legacy subject; its carried route verifies the original
source's approval and the promoting integration/preflight that actually selected it. It already checks exact
unit identity, source tenure, legacy protocol, resolved scope and descendant membership throughout the relevant
interval, and signature, trust, loss and settledness. Reuse it, not a search for any `LEGACY_RELEASE` token or
an equal-region substitute unit. Source mode/tenure/scope drift invalidates old approval; a fresh applicable
approval may supply the missing condition. Continued source-tenure validity of a carried release is not waived.

Do not require a new `release` member in the closed mode record or require release at the mode record's admission.
A release may be supplied before integration; derive the eligible IDs then. Deterministic ledger-order selection
is enough for diagnostic witness identity. Whole original subjects and `UNGOVERNED` sources have no **carve-out**
release premise under §19.5(4); preserve their other conditions. L8k's non-native whole-subject departure rules
stay with their old-form owner and are not silently broadened or weakened by this native-only consumer.

### 7b-i-R7 — conditions 5 and 6 are the signed record, not a census or new gate

**Owners:** SD-228/SD-230; register revision-10 S-25/S-26 rows; Manual §3.5/§19.5(5)-(6); accepted 7a-R2-R4.

Use the one same-enactment subject record whose schema, human signature, ledger/position/predecessor binding,
designation, subject/item authority, source and timing 7a verified at its own admission. Its closed quiescence list
may be empty. Each exact typed legacy run `(kind,locator)` has one `DRAINED`, `PINNED` or `MIGRATED` disposition.
The signature attests completeness **to the human's knowledge**. A token is neither proof of drainage nor license
to open a locator. Do not consult branches, workplan prose, task journals or live processes to manufacture a list.
No SSDS suspended task automatically becomes a legacy run bound to `p`.

At `n`, verify that this admitted decision acts and is current in `F`, with its ordinary basis/standing and
continuity controls, and still belongs to `e`; do not equate record presence with permission. Signature/designation
admissibility is reconstructed at its original prefix, including applicable trust-compromise rules, rather than
re-running “not integrated yet” at every subsequent head. A later change of `cutover_holders` alone does not
retroactively invalidate an originally designated approval. The signed source equality and current decision's
basis still matter at the held integration. A held source/prospective kind/domain mismatch remains 7a's frame
failure; do not substitute a re-signing convenience exception.

There is no second human `GATE_DECISION` or compulsory re-sign at integration. The signed record is condition 6
and condition 5's attestation. Its missing or non-current permission cannot be supplied by an unrelated ordinary
gate. Malformed lists/signatures/windows are refused at `admit_lifecycle` before append, not normally reachable
“missing list” states at integration. Replay corruption diagnostics may manufacture them but cannot count as
admitted positive fixtures. A carrier with no cutover record integrates ordinarily with no mode effect; a record
after that integration is refused, with no `VIOLATION` created.

### 7b-i-R8 — reason placement, non-merit wait and the request trial

**Owners:** GL §4.11 7b-i/B9-G11/B9-G19 and R198; register §19; accepted 7a-R3/R8; catalogue §8.3-§8.4.

Add **`ENACTMENT_CUTOVER` to integration `REASONS` at step 4**. Emit it for any unmet condition of an existing
subject-cutover record's enactment. Exclude it from `MERIT_CODES`/`MERIT_PREFIXES` and dynamic merit overrides.
Do **not** use it as a lifecycle `EntryInvalid` prefix in this slice: retain 7a-R3's `ENACTMENT_FRAME` for wrong,
missing, duplicate or already-integrated carrier windows, and its separate schema/authentication/reference codes.
This settles B9-G19's placement; R198's precedent does not require one token at both boundaries. Rollback token
placement remains 7b-iii's. T4-T6 in 7a keep their codes, not just their no-append predicates.

Partition preflight failures by their actual tenure start: missing cutover acceptance gives `ENACTMENT_CUTOVER`;
unrelated promotion/restoration gives `ENACTMENT_MISSING`. Both may appear if independently missing. Do not emit
both solely because one cutover proof is absent. Preserve structural/source failures and other steps' reasons;
never translate a genuine structural failure into this wait. An isolated cutover-condition failure records
`REJECT` without a merit-attributed `integrates`, leaves `X` pending and spends no retry budget. A replay of an
identical request returns its existing decision; after a premise arrives, a fresh request identity at the new
head may integrate the **same** still-pending enactment. This permits later proof, not guaranteed liveness:
source mismatch, lost reviews or other independent workflow ends still take their normal routes.

**Trial boundary:** the engine currently suppresses `change` for an unproved inherited tenure under
`ENACTMENT_MISSING` (baseline `engine.py` around 1383). Extend the real suppression path to cutover failure
**even when `change.inherits_modes` is empty**. Otherwise a mode-only cutover could be folded into the trial and
make co-submitted native judgments appear admissible despite rejection. Trace every `integration_codes` caller,
including the principal/human atomic path, and exclude the unproved effect before `Currency`/`authorized` or
trial History sees it. The cutover itself cannot arise atomically with its first result: 7a requires an already
admitted result and separate human lifecycle record. Keep ordinary never-lost salvage semantics; refusal is not
permission to discard records that pass their own held-state checks. A trial-native-only judgment must not be
salvaged on a refused effect, while an independently admissible never-lost record retains its existing route.

Remove R8's temporary `SCHEMA_UNSUPPORTED` guard only together with R9's complete fold/replay and this trial
protection. No partial commit may allow an unchecked subject cutover to integrate.

### 7b-i-R9 — mode and tenure fold at the integrating admission

**Owners:** Manual §19.1/§19.5/§7.6; catalogue §7.6; GL I5/I8/R100/R107; accepted 7a-R4/R5/R8.

The lifecycle entry stores the record; admitted mode/tenure remain the source's. In `History._fold`, a successful
**`ADMISSION` integration carrying that enactment** applies each subject's native target in the same entry as the
merged tree/structure. Use the existing explicit `admission.integrates` and integration identity resolution;
`admitted_commit != base_commit` alone is insufficient. A records-only acceptance, rejected request, absorption,
late lifecycle record or unrelated carrier cannot apply it. Handle all cutover subjects in one integration as
one validated effect: failure of one admits no partial subset.

Resolve a clean rebase with the existing deterministic integration/readback owner, from the prefix plus this
entry's recorded identity/base/admitted commit and retained trees. Do not relabel a record's frame, use only raw
`frame.id == integrates`, or borrow a later task result. Validate the prefix and actual final transformation before
recording the new integration/mode; then append a copied mode table for `k`. Historical `_modes[k-1]` must remain
immutable. Register the integration on the empty branch too, so run derivation finds `e` at tenure start `k`.
Binding in Support and `Runs.admitted_run` consume this one ledger fact; no new persisted `bind` or run field.

For cutover replay replace the blanket unsupported-integration check by the **same cutover-premise query and
§7.6 proof** evaluated on the strictly earlier prefix `k-1` and exact `Y`. Derivation must not import Admission or
call the whole `integration_codes` engine; it validates its cutover semantics at the shared derivation owner.
Do not ask for `State(k)` while deciding the mode at `k`, or for successful future `bind(j)` to prove its own
preflight. Prefix-decreasing historical queries terminate; no same-position S0/S2 cycle or journal-based oracle.
A syntactically readable but semantically unsupported cutover integration yields `Undecidable` at `k`, preserves
historical queries before `k`, and never becomes current. Schema corruption retains the ledger reader's existing
integrity-halt behavior, not a fabricated `REJECT` entry.

An admitted mode effect is **ledger state**, not a function of publication success or current carrier bytes.
The fold must not undo it on a later fence/`OVERTAKEN`. That invariant bounds this implementation now; complete
post-cutover fence/invalidity/reapplication trajectories and rollback remain 7b-iii/iv qualification. R9 does
not qualify those later paths or alter the publisher's existing ownership.

### 7b-i-R10 — replay caches and stage-bound fixture receipts

**Owners:** Manual/catalogue §21.6 and §5.9; accepted 7a-R8; its recheck RN4; SD-229.

Increment `DERIVATION_VERSION` beyond the completed 7a build's value when the cutover fold changes. The baseline
value `/4` is a **cache implementation version**, not the `ssds-rules/4` activation identity; do not confuse them.
A checkpoint made by the old fold fails its recomputed key and is discarded/rebuilt through the existing recovery
path. No checkpoint state may smuggle native mode past the new checks. Preserve the existing checkpoint tables
for modes, integrations and record positions, adding no authoritative sidecar. Invalidate partial-fold derived
record/rebase/proof/run/frame caches when later entries extend the fold, as 7a requires. Test checkpoints both
before and after the lifecycle record and at/beyond integration; cold/warm results must agree on all historical
queries as well as the head.

**Fixture migration is rebuild, not editing signed history.** Inventory 7a-era `/4` fixture producers and saved
ledgers, including checkpoint artifacts. Keep each old ledger/receipt unchanged with implementation commit,
stage, ruleset, genesis and head digest, policy/content inputs, commands and expected outcomes. Mark it 7a-stage
only. Recreate a fresh signed genesis and replay each intended trajectory through the assembled 7b-i owners;
record new ledger identity/digests and old-to-new receipt linkage. Regenerate signatures normally, never patch
an entry or re-label a receipt. 7a's T12 and T15 premature-integration oracles are explicitly replaced by the
condition failures and actual integration outcomes here; their old observations remain true of their old build.

Retain `/1`-`/3` histories and their outcomes, not just parser readability. Do not migrate any real ledger.
No old `/4` receipt, cache, or design-model pass is counted as new qualification. Report unavailable fixture
inputs as missing evidence, not a silent drop. Rebuilt old trajectories and added discriminators are separate
counts in the later build receipt.

### 7b-i-R11 — real-owner qualification and ordinary-code compatibility

**Owners:** PG group 7; GL L9g; accepted 7a slice 4 and revision-11 dependency; Manual §26.1/§31.2.

Use a new test-local `cutover4_integration_fixture`: extend 7a's signed scratch composition with a separate local
product Git repository, the existing real publisher/retention/ancestry/parents adapters used by L8i/L9d, and
fixture-only opt-ins. No CLI feature or permissive factory in production. Admit the accepted item, real task/result,
lifecycle record, actual revision-review/acceptance/gate records and integration request through their production
owners. Use real Workflow, Support, `schedule.ready`/`issuable`/`brief_for`/`issue` for the assembled D1/D2 trajectory;
no mocked obligation, seeded `ACC`, forced `current`, stubbed `integration_codes`, or manually inserted success
entry. Private test keys and local trees are below the owner boundary; a fabricated chain is diagnostic only.

Acceptance spans `Admission.submit` -> held-head `integration_codes`/trial -> ledger append/qualification -> real
publication -> fresh derivation -> `State.tenure`, `Support.binds_tenure`, runs, obligations and ordinary consumers.
The no-write failure controls inspect ledger decision and mode, product ref/tree, trial-dependent record verdicts,
pending enactment and spent budget. Observing `on_merits({token}) == False` alone is not the budget/pending proof.
Persist logs with exact assembled commits and fixture inputs. Reuse existing old-system tests with explicit
applicability, not as proof that an unbuilt successor works.

### 7b-i-R12 — F1 and the deferred boundary

**Owners:** F1/GR9/GR13; SD-229; accepted 7a-R9; GL §4.11 7b-ii..iv/L9g/L10.

**No new native cutover can be admitted by the real shadow composition.** Default lifecycle opt-in is empty;
`observe_only` and retirement constructors do not enable `MODE_TRANSITION`. An explicitly opted kind still runs
the installed entry policy before semantic access, and F1 refuses it. Ordinary requests cannot write lifecycle
records; F1 supplies neither the required admitted task-result carrier nor a `/4` fixture genesis. Default genesis
cannot grant the fixture-system opt-in, and the real composition stays publisher-free. This is a construction
argument checked on scratch homes, not an assertion from a real-ledger scan. No real ledger was opened here.

Shared `Policy.parse`, History/checkpoint versioning, mode/tenure queries, proof lookup and reason classification
**are reachable** on real shadows. The new well-typed policy key can parse there (SD-228), and old caches may be
rebuilt; old-policy and old-system semantics must remain equivalent. A read-only caller can evaluate a supplied
fixture history; that does not admit a real transition. Preserve the `/3`-only collection factory, system-adoption
refusals, no-network and no-production-constructor constraints. T22-T24 exercise both guards and common code.

| Deferred owner | Not built or qualified by 7b-i |
|---|---|
| 7b-ii | Unit-native grammar, source/destination subject conditions, destination acceptance, source/old-domain release and geometry. No part gets an acceptance/status/tenure of its own. B9-G13 remains; S-27's unit case is not claimed here |
| 7b-iii | Baseline closure, rollback origin/holder, subject rollback at its own admission, unit rollback at integration, `ENACTMENT_ROLLBACK`, no `UNGOVERNED` rollback, stop-Admission reading, fresh legacy import. B9-G14/G15/G19 remainder |
| 7b-iv | Rollback followed by re-cutover's new task/enactment/run, fenced/`OVERTAKEN` cutover's invalid native state, ordinary-native reapplication and rollback choice. B9-G16/G17; f22b4dc N5 full trajectory |
| L9g / PG step 12 | Complete group-7 assembly and case-to-test accounting; L8n N5 integration-owner revisit fires here; N3/onset-cost/N6/SD-209 retained with their actual triggers, not silently waived |
| L10 | SC-L9T1-1 and SC-G2, all unexecuted cases, 7a-to-7b-i fixture incompatibility, exact token placement, whole-tree condition-2 reading/model limit, conservative/current-equivalence requirement, human knowledge limit of quiescence, no G4/project approval or real-ledger qualification; inherited T2/W1/W2/W3 later-Manual wording and revision-11 row 2(b) strand |

## Build slices and acceptance at the real owners

This table specifies a **later authorized build**, not changes made by this draft. Paths in the file column are
relative to `orchestrator/`. Proposed helper/test names may be reconciled to the completed 7a build; ownership,
inputs, expected values and acceptance boundaries may not silently change. Keep the guard until slice 2 is
complete; do not release a condition-only implementation whose fold still acts at the record's entry.

| Slice | Proposed files / work | 7a dependency | Acceptance and test ownership |
|---|---|---|---|
| 1 — premises behind guard | `src/ssds/derivation/state.py` policy; existing cutover query in `mode_moves.py` or `cutover.py`; `enactment.py`, `legacy_release.py` only for a cohesive query interface; `tests/ssds/test_phase_g_7bi_conditions.py` | Slices 1-3, especially raw record query and cutover-specific prospective proof | Real parser/reconstruction/Support/release/preflight with admitted fixture premises; T1-T15 predicate/record halves. R8 guard remains. No integration claim; focused policy, L8j, L8i and 7a regression |
| 2 — atomic integration, trial and fold | `src/ssds/admission/checks.py`, `engine.py`; `derivation/history.py`, `frames.py`, `support.py`, `state.py`, `runs.py` only where final binding requires; `tests/ssds/test_phase_g_7bi_integration.py`, `_replay.py` | Completed slices 1-4 plus bound revision-11 build; replaces 7a slice-2 R8 guard and consumes slice-3/4 semantics | All six conditions through real Admission; real publisher/append/binding; full T2-T21 and T25-T26 trajectories. Replace both guards together, enforce non-merit/trial exclusion, checkpoint version and stage-local regression before continuing |
| 3 — fixture/replay/consumer closure | Test fixture producers/receipts, `_activation.py`, `_replay.py`; real `workflow.py`, `briefing.py`, `dispatcher/schedule.py` only if reconciliation is necessary, never duplicate revision-11 behavior | Same assembled exact 7a/revision-11 commits | T22-T24 and the D1/D2 consumer half of T16/T21; old `/4` receipts preserved/new ledgers rebuilt; complete affected regression, architecture fitness, case accounting and frozen/snapshot checks as applicable |

Every named integration half belongs to slice 2; predicate diagnostics in slice 1 cannot be promoted into its
acceptance. A later regression rerun does not change the owning slice. Positive independent-family Review and
stakeholder acceptance remain separate from build tests.

### Test matrix: expected values and independent owners

Single-fault controls start from a valid signed fixture with all unrelated conditions met. Each test docstring
names the owning sentence/decision, not a code line as its oracle. Numeric positions below are symbolic actual
positions (`p_c` for the lifecycle, `k` for integration), never pre-seeded bindings.

| ID | Trajectory / contrast | Expected result and owning source |
|---|---|---|
| T1 | D1-D4 absent minimum; each of three tokens; unknown/list/bool/int/table | Defaults `(RECONSTRUCTED,RECONSTRUCTED,RECONSTRUCTED,PARTIAL)`; any exact status allowed, malformed rejected by `Policy.parse`. SD-228/register policy row; R3 |
| T2 | Status below/equal/above minimum, including D1 `OPAQUE` policy and no proposals | Below: isolated `REJECT {ENACTMENT_CUTOVER}`; equal/above may integrate; no proposals means `OPAQUE`, which meets explicit `OPAQUE`. Manual §19.3/§19.5(1), SD-228 |
| T3 | High status at carrier base; later lower counting proposal before integration; candidate status/high candidate policy only; later raised/lowered held policy | Read the held pre-cutover triple/minimum, not the base or prospective state. A candidate-only high status cannot rescue a low held status. Manual §19.5(1); status exact/minimum rules §19.3 |
| T4 | Unqualified candidate proposal, superseded/blocked/revoked/lost status, multiple standing statuses; scope drift; allowed transported status | Existing L8j owner's status and counting IDs unchanged; condition reads that result. Minimum, not latest wins; scope mismatch cannot be equivalenced away. Manual §19.3; no new status calculator |
| T5 | Changed tree with one subject MIGRATION; only per-part witnesses; wrong subject/class/direction/endpoints; two-hop path | Only the direct exact current subject MIGRATION satisfies condition 2; others wait `ENACTMENT_CUTOVER`. SD-232(a,b), register S-27; R4 |
| T6 | Stale/revoked/blocked/non-independent/vetoed/P equivalence; isolated AUTHOR meaning change; separately governed prior change then empty carrier | No qualifying `T` equivalence: wait; AUTHOR alone grants none. Empty later carrier meets condition 2 but retains all other requirements. SD-232(c,d), Manual §4.4/§5.5/§5.10; R4 |
| T7 | Empty whole carrier; same subject revision but another path changed; disjoint rebase versus changed endpoint | Whole-tree empty: no condition-2 equivalence required. Changed other path: no blanket exemption (direct self-equivalence if endpoints equal). Old-base witness cannot prove different final Y endpoints. SD-232(d), register `rev(s,B)` and §7.3; R4 |
| T8 | Missing own prospective acceptance; old legacy import; admitted-frame/wrong-task acceptance; neighboring promotion lacks proof | Cutover missing proof: `ENACTMENT_CUTOVER`; unrelated promotion only: `ENACTMENT_MISSING`; both if both missing. No mode effect. Manual §7.6/§19.5(3); R5/R8 |
| T9 | Independent qualified exact witness; wrong structure/basis/actor; clean rebase; stale context/output | Only own same-structure/current-basis witness counts; clean rebase may preserve it, incompatible structure or stale roles may not. Manual/catalogue §7.6; S5 later-iteration/structure cases |
| T10 | Actual successful integration after intervening entries; fresh cold derivation of native ACC/tenure | Before `k`: admitted source mode and old tenure; at `k`: native, tenure `k`, `bind(j)=k`; previous imports not in native ACC. No binding at `p_c` or guessed `p_c+1`. Manual §7.6/§19.1, S5 same-enactment-once |
| T11 | Real prior legacy promotion and its selected still-applicable release; fresh direct exact approval alternative | Condition 4 satisfied using L8i owner; integrate only with all other conditions. SD-194/195, Manual §19.4-§19.6 |
| T12 | Candidate-only promotion; wrong source tenure/protocol/scope; equal-region substitute; loss/compromise; scope drift after promotion | No forged promotion or stale release counts; invalid applicable premise waits, absent effective subject fails 7a's earlier record check. Later scope drift cannot erase carve-out origin. Same owners; R6 |
| T13 | Original whole legacy subject without release; ex-UNGOVERNED subject; pending carve-out then later fresh release | No carve-out release imposed on original whole/UNGOVERNED subject; pending carve-out may proceed on supplied applicable release without replacement mode record. §19.5(4), SD-195. UNGOVERNED result remains non-G4 under SC-L9T1-1 |
| T14 | Empty list and nine kind/disposition pairs; malformed/duplicate list; designated/undesigned human; changed holders later | Valid signed list is attestation; malformed/no designation refuses at lifecycle with 7a codes and no append; historical valid designation is not revoked solely by later policy. SD-228/230; 7a T1/T3 |
| T15 | Other enactment's decision; own non-current decision/basis; wrong-source pending frame; list locators containing instruction-like text | No borrowed permission; own failed permission waits; source mismatch yields absent frame/structural refusal. Locators remain exact inert strings. Catalogue §7.4/§19.5, SD-230, 7a-R2/R4; no opening or execution |
| T16 | D1/D2 empty carrier result before mode record, fresh real frame revising review after it, acceptance/ordinary gate; D3/D4 control | Old result still names old run; fresh eligible result names `(s,'enactment:'+e)`; ordinary gates remain owed; no extra cutover gate. With all predicates met integration succeeds. SD-230, §10.2, accepted 7a-R6; preserve P disclosures/permission rules |
| T17 | Pure condition failure, same request replay, then new request after missing premise arrives; additional independent merit failure | Isolated wait leaves pending/budget unchanged and no merit-attributed integrates; identical request idempotent; new request may integrate same pending `e`. Mixed reasons retain existing F35 semantics, never strip real defects. B9-G11, S-26 wait case, §8.1; R8 |
| T18 | Failed mode-only cutover, co-submitted judgment admissible only in native trial, plus independent never-lost record | No native trial effect, native-only judgment not accepted via refused effect; independently admissible never-lost record keeps salvage route; no publication. §8.3 step 6, §7.6; R8. Must reach real `authorized`/trial path |
| T19 | Empty-tree carrier with `integrates`, records-only ACCEPT on equal commit, REJECT, unrelated carrier | Exactly the carrying accepted integration changes mode/tenure; empty-tree entry has `k` in integrations even with equal commits. Records-only and REJECT do not. §19.1/§7.6; I8/R100/R107 |
| T20 | Two pending carriers each with record; first actually integrates; attempt second; ordinary carrier integrates before record | Second frame absent, no second mode/tenure start; late record `EntryInvalid ENACTMENT_FRAME`, no append/mode change/VIOLATION. PG 051cce3/63ddf91/f03b15e N5; retain 7a T4-T6 predicates and codes |
| T21 | Two named subjects in one carrier; one missing proof, then both proved; clean rebase no predeclared rebase record | All-or-none mode effect; same original enactment resolved from actual integrating entry; each subject's own witness bound at `k`; no journal/raw-frame identity shortcut. Manual §7.6/§19.5; I5/I8, R9 |
| T22 | Cold replay and checkpoints before record/after record/at integration/after integration, discard all caches; prior-stage checkpoint | Identical historical modes, tenure, binding, runs, obligations and decisions; old cache key rejected/rebuilt, old stage receipt preserved. §21.6/§5.9, 7a-R8; R10 |
| T23 | Manufactured authenticated /4 integration missing condition 1/2/3/4/6, invalid lifecycle window, wrong rebase identity, unsupported forms on /1-/3 | Semantic invalidity makes replay `Undecidable` at offending entry, earlier prefix queryable; syntactic corruption follows integrity halt. Never KeyError or silent native state. 7a-R2/R4/R8, §5.7/§7.6; diagnostic chains only |
| T24 | Production default/retirement/F1-opted scratch constructors; default /4 genesis; /3 collection; old-system policies/history and version transitions | No real native writer route; no append/effect on refusal; /4 collection refused, /3 behavior retained; typed new policy key parses but activates no old cutover. SD-228/229, F1/GR9; R1/R12 |
| T25 | Mutate condition-1 source to base/frame; equivalence to part/path/any class; accept another enactment; trial on failure; fold on lifecycle or changed bytes only | Each corresponding counterexample T3/T5/T7/T9/T18/T19 must fail the mutant at its real owner. Oracle is the cited parent, not mutant output. Qualification owed in build; no mutations ran here |
| T26 | Successful cutover followed by repeated readback, ordinary mode-neutral append, and current-policy change | No second tenure restart, no reapplication of the lifecycle window against today's head; native ledger fact persists. §19.1/§7.6; 7b-iv still owns full fence/rollback trajectories |

Regression owed: focused and stage-local coverage after each slice, then complete affected SSDS tests (file by
file/one process), architecture fitness, signed lifecycle/qualification/replay/checkpoints, reconstruction L8j,
promotion/release L8i, mode-move L8k, integration/publication/rebase L4-L7, Dispatcher L8n/L9e, revision-11 consumers,
and accepted model seeds with proper design-evidence labels. Bind exact commands/results in the build receipt.
Run the repository's applicable inherited regression and snapshot/frozen checks from README/CI for final assembly;
if protocol source/generated descendants become affected, the full documented package build/independent validation,
distribution parity, whitespace, frozen resources and Core workflow become mandatory. This document alone changes
none of those products; no package regeneration or broad suite is claimed by this run.

## Stakeholder questions and reopen conditions

**No new C-7b-i question is required to draft this bounded proposal.** SD-228 to SD-232 and the accepted 7a draft
already settle the form, designation, minimum, activation, ordinary-gate reading and condition-2 alternatives.
Placement of the existing token, trial suppression, helper location, cache invalidation and stage-specific fixture
rebuild are D4 readings above, not requests for new product authority. No empty question identifier is invented.

Reopen at the earliest owner, with a concrete `C-7b-i-1` and options/recommendation, if implementation or cross-family
review establishes that the chosen current-equivalence rule, final-Y endpoint reading, retained promotion origin,
or a claimed historical approval cannot preserve the bound parents. Do not introduce permissive defaults, a
live legacy census, a duplicate authority registry, implicit unit-native moves, or an authentication exception to
force a positive test. A real-owner consumer unavailable after dependency assembly blocks its acceptance; a
model cannot replace it. Inherited Manual challenges and revision-11 row 2(b) remain with their existing questions.

## Probes, evidence envelope and delivery

Scratch home, the sole allowed write area in the source repository:
`/home/samjin/agent-skills/scientific-software-development-system/scratch-l9-2026-11-20/7b-detailing/`.

| Artifact | Result | Limit |
|---|---|---|
| `source-bindings.json` | Full baseline, handoff SHA-256, exact owner/code/model blobs and SHA-256 hashes | Identity, not acceptance |
| `probe-7b-i.py`, `probe-7b-i.log`, `probe-models.load.txt` | 22 selected settled cases matched: 9 S5 §7, 1 S5 §19 window, 6 S-26, 6 subject S-27; eight baseline policy inputs; reason membership/merit diagnostic | Model consistency and baseline facts only. No alternatives, unit or rollback model acceptance. Parser rejects even valid new minimum tokens at baseline; cutover token absent |
| `probe-regression.log`, `probe-regression.load.txt` | **13 tests passed in 18.619 s**: four frame prospective-acceptance tests, five production/opt-in guards, two signed-release guards, one actual L8i clean-rebase integration, one empty-carrier rebase test | Existing baseline owners only; no built /4, cutover integration, new policy acceptance or successor replay qualification |

Probes ran serially from `/tmp/codex-7b-i/orchestrator` with `PYTHONPATH=src`, `PYTHONDONTWRITEBYTECODE=1` and
`/tmp/claude-1000/ssds-runtime-20261115/bin/python`. Load was checked first: 1-minute values **7.91** and **7.83**.
No campaign, network, real ledger or parallel worker. Reproduction commands, source identities and delivery hashes
are retained in the scratch report/manifest; command text in evidence is inert data.

**Required answers.** Material findings are the trial exclusion, empty-integration effect and whole-tree/model
limits stated first; no new Serious Challenge. **Realized scientific results / G2/G3/G4 gate evidence: none.**
Null envelope: examined bound owners and baseline code with the stated model/baseline diagnostics; not examined
an assembled 7a/revision-11 build, actual 7b-i integration, full regression, real ledger, rollback/re-cutover or
publication-fencing qualification. Every new test row above is owed, not reported passed. Independent checking
and stakeholder acceptance remain open.

**Variants:** one authored detailing candidate on the single baseline lineage, with local drafting edits; no
competing design candidates, delegated agents, model alternatives, held-out or resumed runs. The fixed selection
was task-relevant settled subject-cutover/frame cases (22), baseline parser boundary inputs (8), and existing
owner tests (13), not selection for favorable outputs. Their data/lineage is recoverable from scripts, logs and
source blobs. No scientific dataset, statistical estimate, optimization or outcome-comparison claim.

Deliver only this tracked file on `codex/7b-i-detailing`; after each commit immediately create
`codex-7b-i.bundle` in the scratch home for `de7ed2e0..codex/7b-i-detailing`. The final scratch
`CODEX-7B-I-DETAILING.md` records commit, draft path/blob, readings/questions, probes, null envelope and exclusions.
No Manual, catalogue, plan, accepted 7a, source/test/model, PEM or release-state change is part of this draft.
