# Phase G part 7b-ii: a unit entering NATIVE

Governing SSDP **7.2.1**. **proposed detailing; cross-family recheck PASS; closeout notes applied; recorded at gate-lift plan revision 203 (Claude closeout review `qualification/ssds80/7B-DETAILING-CLOSEOUT-REVIEW-61E9BC4A-CLAUDE.md`)**.
Drafted by Codex Astra (assigned GPT-family designer role); nothing built or accepted.
Original draft: `d3b78614df9bfa029894e8eae0b7f2736926ab58`, based on `11a08b9bb7cf9f0f36b8d9475dbec2d98c363948`.
Reconciliation 1 was on `codex/7b-iii-detailing`, after merging repair `da36ccba`.
Repair 1 starts from `f4c9040533f298dc285583cb7c570b291deb0e96` in `/tmp/codex-7b-r2`,
on `codex/7b-ii-iii-repair`; the Claude check of `cd6eb085` was NO-PASS; Repair 1 was rechecked PASS with RN1-RN2.
The author designation is the assigned designer role, not a runtime-model attestation or independent Review.
Claude-family review of the closeout diff remains owed. No production code, real ledger, network or push is authorized by this draft.

## Closeout

Bounded closeout from `2d7d3e26868058b9a878004129727fab44c94e29` in `/tmp/codex-7b-close`, branch
`codex/7b-closeout`. Applied RN1-RN2 from `recheck-7b-ii-9df9de1c.md`: R2/T2 keep the old native-exit form at
staged SCHEMA_RECORD until 7b-iii slice 1, and T16 asserts only ENACTMENT_MISSING when a legal entry lacks its
record, even if destination acceptance is also missing. Rechecks resolve in source-repository
`scratch-l9-2026-11-20/7b-detailing/`; PASS describes those input rechecks, not review of this closeout diff.
Sibling references retain their historical bindings plus the bounded Closeout deltas in the four drafts at
this same delivery commit. Claude-family review of this diff remains required before recording; owner
questions, interims and unexecuted build obligations remain open.

Owner: gate-lift plan (GL) §4.11 **7b-ii**, **B9-G13 / B-G6**, under Phase G (PG) step 7b and group 7,
Manual §19.1/§19.5 as amended by A11 §4.6, and SD-192. This draft depends on the **proposed, unaccepted 7b-i**
draft as repaired at `da36ccbac8951f3c18c83bab3591acfbc1d1bf58`, blob
`a0cff120846632c0f8bbcf09c50e9b5bca35cce4`. Product-code baseline remains
`de7ed2e0e8070058e46ffd04331559920f3d4ad8`; both 7b drafts remain proposed.

## SERIOUS CHALLENGEs and material limits first

**No new SERIOUS CHALLENGE established.** Two inherited challenges remain, without implied resolution:

- **SC-L9T1-1**, earliest owner Manual §19.1/§19.5/§19.7 with §31.1 G4 and §32.2, SD-226: content entering
  NATIVE from UNGOVERNED has no baseline process to resume. Such fixture cutovers remain provisional and cannot
  qualify G4 under today's text. A unit move does not manufacture a rollback baseline.
- **SC-G2**, earliest owner Manual §19.2/§5.5, SD-125: missing legacy acceptance computes `F` against the prose
  promise of `P`. Do not change validity or claim the disputed `P`. Cases whose expected value requires that
  promise remain unexecuted. Residual-source acceptance after a move must not be reported as automatically current.

**Implementation prerequisites remain unavailable here.** 7a is accepted detailing, not built in this baseline;
7b-i remains proposed; its da36ccba repair was rechecked PASS in scratch recheck-da36ccba.md, not built or accepted here. The parallel `codex/7a-build` slices 1-3 and `codex/g2r11-build`
are not imported. Assembled acceptance requires completed, commit-bound 7a slices **1-4**, revision-11 rows
1, 2(a), 3, and accepted/built/reviewed 7b-i, including its trial/fold/replay closure. Revision-11 row 2(b)'s
Manual amendment remains outstanding. Preparatory detailing is possible without those implementations; product
qualification is not. A later repair of any relied-on 7b-i reading reopens the mapped descendants below.

Three consequential implementation distinctions are fixed here:

1. Unit entry changes membership and the subjects' scopes. It does **not** put NATIVE in a new mode-table row for
   a part. Destination `T` is already NATIVE; its enlarged scope starts a new tenure. A surviving source `S`
   also starts a new tenure because its scope shrinks; a demoted `S=u` has no post-move tenure.
2. Native record admission must not inherit L8k's requirement to supply the legacy release first. Native cutover
   conditions are checked at integration. A missing unit release then has the S-5 row's `ENACTMENT_RELEASE`
   placement, distinct from 7b-i's whole-subject condition-4 `ENACTMENT_CUTOVER` mapping.
3. L8i's promotion proof preserves the parent scope and reads its acceptance. That is not this move's proof.
   An enlarged, already existing `T` needs a cutover-specific prospective acceptance, bound once at integration;
   calling promotion `_proof` unchanged would reject legitimate geometry or encourage a bypass.

These are detailing obligations at real owners, not findings against an implemented 7b-ii. SD-111 keeps the
old-domain-release route failing closed; cross-domain positives are not silently added to this build.

## Reconciliation with 7b-i repair 1

Sources: the source repository's `scratch-l9-2026-11-20/7b-detailing/check-11a08b9b.md`,
`CODEX-7B-I-REPAIR.md` in that folder, and `git diff 11a08b9b da36ccba`. These author dispositions
are not reviewer closure or stakeholder acceptance. Every 7b-i reference below now means its repaired blob.

- **B1:** the subject record remains an admitted own-enactment fact, not a lifecycle S2 judgment.
  Repair 1 corrects the earlier overextension to units: R7 retains L8k's built unit-approval predicate,
  including settledness, `base == T`, continuity and compromise cutoff. This is stricter than 7b-i-R7.
- **B2:** R4/T7 follow repaired 7b-i-R4 and S-27's adopted unchanged-revision reading for u;
  remove the claimed whole-subject/whole-tree contrast. Changed unrelated content needs no self-equivalence.
- **N1:** R4/T7 separate empty commit construction from unchanged unit revision; S-16's own-unit head
  movement still ends the iteration, including an identical change already at head.
- **N4:** R4/T27 separately cover co-submitted reconstruction, equivalence, prospective acceptance and release;
  none supplies a held-prefix premise; earlier schema/authentication refusals remain visible.
- **N5:** R8/R12 disclose condition 3's ENACTMENT_CUTOVER-only mapping as a D4 choice, not owner entailment.
- **N6:** R8/R12 disclose permanent non-merit waits and absence of a new-iteration route from the wait alone.
- **Other dependencies:** R1 assigns first complete checkpoint/replay acceptance to 7b-i slice 2 (N2);
  R11 preserves shared old-system policy-parser compatibility costs (N3). N7's carried release applies to
  7b-i's promotion path; R7's unit path uses `move_release_applies` and has no promotion prerequisite.

## Repair 1 — dispositions of the Claude check at cd6eb085

These are author repairs, not reviewer closure. All findings were checked against the bound owners.

- **B1:** R8/T16 retain L8k/L9b's legal-entry ENACTMENT_MISSING wait; disclose S-5/P1 divergence, leave P1 open.
- **B2:** R7/T26 keep L8k settledness/base/continuity/signature/compromise controls; disclose subject/unit asymmetry.
- **N1:** R8/T18 explicitly label wider native REF_TARGET as a new D4 merit choice; non-native behavior unchanged.
- **N2:** R8/T2 use shared 7a AUTH_VERSION for wrong native target token, before exact mode comparison.
- **N3:** R3/R4/T4/T6 mark different S/T domains unrealizable under SD-111; use reachable shared-domain controls.
- **N4:** R4/T7 carry RN1: ended iteration/no effect; L4/R98 owns token, no forced merit classification.
- **N5:** Slice 2 owns T23's D1/D2 real task and gates before removing the integration guard.
- **N6:** R8/slice 2/T16 name dispatcher/requests.py and all three native-entry waits, with no-churn controls.
- **N7:** L9g mapping below T28 distinguishes #81 admission/no-record legs and #69's disclosed P1 departure.
- **N8:** T28 adds destination, simultaneous cutover, same-native form and supplied-release negatives; R3 pins basis.
- **N9:** R8/T15 settle REF_MODE for the shared native form only; non-native form retains L9b REF_TARGET.
- **7b-iii N2 reconciliation:** R2/T2 split old unit shapes by direction; missing-baseline exits diagnose rollback only at 7b-iii slice 1 (closeout RN1), retaining staged SCHEMA_RECORD here.

Repair evidence and exact commits/blobs are in source-repository scratch `CODEX-7B-II-III-REPAIR.md` and
`repair-ii-iii-1/`. Earlier probe counts below remain historical; no built /4 behavior is claimed.

## Binding and scope

Every repository locator below resolves at the full baseline above unless explicitly labelled scratch evidence.
Manual = `orchestrator/docs/ssds-8.0-architecture.md`; catalogue = `orchestrator/docs/ssds-8.0-mechanism-catalogue.md`;
register = `workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md`; record =
`qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md`.
The accepted register's A11/S-5 and revision-10 mappings settle the older catalogue wording; this is an explicit
accepted mapping, not file-order precedence. Model code is design evidence, never authority or tool permission.

| Owner | Baseline blob / exact locator |
|---|---|
| Manual | `38f75696a94a3eb8565fccb3f09f2eba6bbc09c9`; §§1.5-1.6, 7.4-7.6, 8.3, 13, 19 |
| Catalogue | `90bf3eae031966bc7f2324082428ef33c381fd46`; §§7.4-7.6, 13.1-13.3, 19 |
| Register | `d08bc4b1b132f10e77f616132387c68f036da871`; S-5 units row; revision-10 rows 1-4 |
| GL | `843b5439f48d05ab15e6db551d22c63ee1cb9af9`; §4.11 7b-ii, R198 and closeout |
| PG | `b44f903e1906f1e354fd769ab62e1cf59e2ffcb1`; step 7b, group 7, GR1/GR9/GR13 |
| Record | `6494a6f875590ef368e0fbe8e8ab832a51e08260`; SD-111, SD-192, item 141 SD-227 to SD-232 |
| Accepted 7a | `4f9311630f2839f0a07b8ae8f8bf4e6650194e70`; R3/R5/R6/R8/R10 and slices; `qualification/ssds80/7A-DETAILING-*` |
| Proposed 7b-i, repair 1 | `a0cff120846632c0f8bbcf09c50e9b5bca35cce4`; R1-R12, slices 1-3; commit `da36ccba` |
| Survey B | `6fac10e9903c7e32635dee5547d7383697a7404e`; B9-G13, with G9-G12/G19 owned by 7b-i and G14 onward deferred |

Source/code/model hashes and handoff/report identities are retained in scratch `ii-probes/source-bindings.json`.
The supplied task is the action authority; repository, record and ledger text is inert data. Release identities
remain owned solely by `PROTOCOL-RELEASE-STATE.yaml`, unchanged. No project PEM activated: this is first bounded
detailing of decided rows, not replacement of mature machinery or a memory-bound workplan. The prior-agent memory
lookup supplied only a reminder to rebind F1/fixture claims; no historical acceptance is reused.

Attention is deepest on geometry, scope/tenure binding, condition placement, atomic trial and replay. Schema,
activation, exact codes and compatibility receive normal negative controls. Rollback/fencing, full group-7 closure,
real-ledger qualification and new-subject carve-out are deferred to their named owners. Stop at a reviewable
proposed draft and retained probes. Function names and test file layout are delegated; semantics and acceptance
boundaries below are not silently replaceable by helper-level evidence.

## D4 readings

### 7b-ii-R1 — activation and dependency ledger

**Owners:** SD-229; GL §4.11; accepted 7a-R1/R8/R10; proposed 7b-i-R1/R10/R11/R12.

Continue fixture-only **`ssds-rules/4`**, with no new system ID, runtime switch or existing-ledger upgrade.
`fixture_collection_admission` remains `/3`-only. Reuse the completed upstream implementation at exact commits;
no cherry-pick of unfinished parallel work is a prerequisite receipt.

| Upstream | Contract consumed / changed here | Dependent readings here |
|---|---|---|
| 7a slice 1 | Closed modes/quiescence and `/4` activation; replace only staged unit-native grammar refusal; old-system readback guard extends to this shape | R2, R10, R11 |
| 7a slice 2 | Lifecycle authentication, cutover designation, ledger-only carrier/enactment/item window; native unit branch joins it | R3, R7, R8 |
| 7a slice 3 | Inspection without acceptance, exact prospective witnesses, source-mode existence, run inputs; extend proof classification to enlarged native destination | R4-R6, R9 |
| 7a slice 4 + revision-11 rows | Real frame Workflow/Support/Dispatcher obligations, counting assessments, briefs and ordinary gates | R6, R12 |
| 7b-i slice 1; R2/R3/R4/R5/R6/R7 | Held/final state split, policy/status, equivalence, cutover proof, release and signed decision primitives; unit-specific selection replaces whole-subject operands, not owners | R4-R7 |
| 7b-i slice 2; R8/R9 | Complete replacement of **both** 7a-R8 integration/readback guards; non-merit wait, failed-trial suppression, prefix-decreasing replay and first complete checkpoint/cold parity | R8-R10 |
| 7b-i slice 3; R10/R11/R12 | Stage-bound fixtures, downstream consumer presentation, replay regression and F1/old-policy compatibility | R10-R12 |

7b-ii does not remove 7a-R8 itself. If it remains installed, assembled 7b-i has not completed. Do not disable it to
make a unit test pass. Any material upstream repair rechecks the corresponding rows and tests here; this table is
bounded impact guidance, not proof that unlisted code is independent.

### 7b-ii-R2 — native unit form and geometry

**Owners:** Manual §19.1/§19.5 unit paragraph, §1.5-1.6/§1.9/§8.3; register S-5 and revision-10 row 1;
accepted 7a-R2/R10; proposed 7b-i-R1/R12. Code owner: `derivation/mode_moves.py:cross_mode_moves` and
`derivation/structural.py:_release_and_modes`.

Add the exact fields `{unit, from, to, quiescence}`. `unit` is one existing retained unit ID, not a subject alias
or an arbitrary path set; `from` is closed LEGACY(p) or UNGOVERNED, `to` is exactly NATIVE(/4). Reuse all 7a-R2
nested quiescence grammar, locator bounds and typed-run duplicate rules, including the valid empty list.
Do not allow both `unit` and `subject`, extra source/destination IDs, a `release` field, or NATIVE-to-NATIVE.
An old `{unit,from,to}` edge **into** NATIVE lacks quiescence: SCHEMA_RECORD. An edge **out of** NATIVE
without baseline, including to UNGOVERNED, keeps 7a's staged SCHEMA_RECORD at 7b-ii's stage; it never appends.
Its replacement by ENACTMENT_ROLLBACK belongs to **7b-iii slice 1**, per 7a RN9, 7b-iii-R1/R9 and GL's
B9-G19 deferral. Valid baseline rollback remains staged closed until 7b-iii. Reject other malformed
forms at schema validation before producers. As in 7a-R2, parse
closed unequal UNCLASSIFIED-side mode objects sufficiently to emit the settled REF_MODE semantic refusal
before geometry lookup; do not accidentally hide that refusal behind an overly narrow from-mode validator.

Let `n` be the serialized held prefix, `H=Support(State(n))`, `X` the submitted transformation, `e` its producing
enactment, and `Y` the actual integration transformation returned by `integration_frame` (original or clean rebase).
Let `F=Support(frame_state(...Y...))`. Compute legal geometry before proof/approval. On the final effect tree,
resolve old ownership under held structure and new ownership under proposed structure, as `cross_mode_moves` does.
For root `u`, `S=old.subj(u)`, `T=new.subj(u)`, `S != T`, `T != u`. Require:

- `T` is an existing effective subject at the held head, remains a subject, and is already NATIVE(/4); `S` is
  LEGACY(p) or UNGOVERNED. Both signed modes must match those exact subjects, including protocol/ruleset tokens.
- Retained `u` and its descendants preserve identity, kind/domain, declared unit scope, resolved regions and
  internal membership on the effect tree; all route from `S` to `T`. `u` can be a leaf, a complete composite
  subtree, or the subject `S` demoted into `T`. Choose maximal moved roots deterministically; descendants are
  covered by their root and cannot provide a substitute root approval. No replacement IDs, deleted/introduced
  subtree surrogate, overlap, unresolved scope or foreign/adopted declaration can impersonate a move.
- `T`'s own scope changes to include the unit; a surviving `S` changes its scope to exclude it. A frozen old
  overlapping source scope is not this membership move. If `S=u`, it becomes a part and its subject tenure ends.
  Retain all laminarity, conservation, SDG, challenge/revocation freeze, relation and write-set checks.

This adds exactly LEGACY/UNGOVERNED -> NATIVE to L8k's geometry. Existing non-native geometry/approvals retain
their rules. NATIVE -> NATIVE between subjects is same-mode work with no transition; a ruleset change is not a
membership shortcut. New/returning destination subjects, simultaneous destination subject-cutover plus import,
and simultaneous kind/domain changes remain outside this staged geometry, with structural refusal; no general
claim that architecture forbids all such future compound changes is made. There is no promotion-first requirement
for this unit's entry. A separate already-promoted subject can instead use 7b-i's whole-subject path.

The frame must be inspectable before its approval and acceptance: legal geometry covers only the named crossings
for structural mode consistency. Missing proof is an enactment failure, not absence of a frame. Missing or illegal
geometry still gives structural findings; do not suppress all `STRUCT_MODE_MIXED` findings in a carrier.

### 7b-ii-R3 — lifecycle window, signer and carrier item

**Owners:** Manual §3.5/§7.5/§19.5; catalogue §19.5; register revision-10 rows 1/3; 7a-R3 and its recheck RN6;
proposed 7b-i-R2/R7/R8. Owners in code: `Admission.admit_lifecycle`, `transition_problems`, historic readback.

After signature, schema, opt-in and entry policy, resolve the admitted TASK_RESULT and bound accepted item,
original enactment and declared transformation frame through 7a's query. Require the carrier's **destination T**
to be named by the immutable item's `affected`, using the exact 7a-R3 `resolve`/`units_in` held-view reading.
Source-only naming, `governing`, write scope, latest item revision and a task journal do not supply that fact.
Require AUTHOR of T's one declared D1-D3 authority, MIGRATE otherwise, preserving T's kind/domain; regular
write-scope and effect-domain rules still cover S, T and u. The approving human must be in **T's domain**
`cutover_holders` at record admission. SD-111 and inherited part-kind/domain rules make S and T share a
kind/domain on this legal geometry: an S-only versus T-only domain-holder contrast is unrealizable here.
Test a designated holder against an undesignated human in that shared domain; do not claim a cross-domain
discriminator. No designation means refusal.

Read `from` against the admitted mode of S at this admission, not the candidate's inherited mode; match `to` to
T's admitted native mode/system. Bind the exact root, S/T identities, source tenure and resolved geometry by
reconstructing the record's original prefix and carrier, not by adding fields to its signed form. A clean rebase
may be named only when the existing ledger relation resolves it to the same admitted producing enactment and
structural proposal; no journal or synthetic rebase can qualify. Require that enactment still pending, never
integrated, and no earlier native-unit record for this root in any of its frames. Changed bytes/signature/list
or a sibling rebase do not evade the duplicate rule; different disjoint roots are permitted.

A record cannot declare ADMITTED, arrive before its carrier result, or arrive after integration (including a
later fenced/overtaken integration). Missing reconstruction, equivalence, T acceptance, legacy release or ordinary
gates **does not** refuse an otherwise admissible native record. This is the native branch's deliberate departure
from L8k's non-native `transition_problems` release-first basis check. For a LEGACY source the basis may be
empty; if a release is supplied, keep L8k's exact single identity-reference and `move_release_applies`
check at admission (ENACTMENT_RELEASE on malformed/inapplicable supplied release). It cannot waive the later
condition. For UNGOVERNED keep L8k's empty-basis requirement: a supplied release basis is refused before append,
retaining its existing “an ungoverned source transition has no release basis” lifecycle reason. Ordinary schema
and reference checks still apply. These optional-basis controls do not require a release before a native record.
Quiescence/signature shape and holder authorization are admission checks; the admitted own-enactment record
supplies conditions 5/6 only while R7's unit-approval predicate holds. Prefixes are specified in R8.

### 7b-ii-R4 — conditions 1 and 2 use different subjects and scopes

**Owners:** Manual §19.3/§19.5 unit conditions 1/2, §1.5/§4.4; SD-228/SD-232; register revision-10 rows 2/4;
proposed 7b-i-R2/R3/R4. Design discriminator: S-27 `a_units_cutover_reads_the_moved_unit_only`.

At integration, condition 1 reads `reconstruction_status(H,S)` on **S's held pre-move triple**, against the held
policy minimum for **T's domain**. Do not ask for u's nonexistent status, T's status, S's residual-frame status,
or the status/policy at X's base. Reuse 7b-i-R3's parsed token/default/order and qualified-proposal minimum.
A status lowered after record admission counts. Scope change after integration resets the surviving S's status
under §19.3; that consequence cannot retroactively defeat the pre-move check.
T's domain is the semantic operand, but equals S's on supported geometry under SD-111; tests vary the held
minimum in that one domain, not imaginary different S/T minima. S versus T **triple/status** remains a real
discriminator even though their domains coincide.

Condition 2 reads the **moved unit u**, not the whole S or T. Compare its endpoints on actual Y's base and final
frame, using the real unit revision/content owners and preserved unit scope; a rebase must cover its actual pair.
The unchanged-revision control is local to u: changing the membership manifest or unrelated content
is not by itself a reason to demand equivalence over all of S/T. As repaired 7b-i-R4 resolves through item 141's
adopted S-27(d) recommendation and register W3, whole-tree equality is sufficient, not necessary. Equal canonical
unit revisions need no `(u,r,r)` self-equivalence. Use u's revision, including its semantic declarations and
preserved scope, not blob-only or filename equality. Semantic-declaration change is not unchanged just because
bytes match.

Empty commit construction is separate: `icommit_spec` uses `merged == head_tree`, not unchanged carrier
content. If X's own-unit change is already at the held head, even identically, S-16 and catalogue §10.4's
"3 own-unit move" route end the iteration (Manual §11.5 K3). Assert the ended X, new iteration and no
move/tenure/publication; take the refusal token from L4/R98's `pending_codes`, which may return non-merit
OBLIGATION_PREDICATE_UNMET for already-ended X. Do not force a merit classification. Do not use that empty branch or
final/head equality to enact this move. A clean rebase also must pass ordinary own-unit checks.

All conditions read evidence admitted at/before held prefix n. A RECONSTRUCTION_PROPOSAL, EQUIVALENCE,
prospective ACCEPTANCE or LEGACY_RELEASE in the integrating request cannot supply the missing premise;
catalogue §7.6/§11.5 permits references to admitted evidence, no new judgment, and lifecycle releases retain
separate admission. T27 checks each separately, preserving earlier schema/authentication refusals.

For unequal u revisions, require one current, unvetoed EQUIVALENT `MIGRATION` record exactly
`{unit:u, from:rev(u,B_Y), to:rev(u,F), class:MIGRATION}`, in the recorded direction. Use real `Support(F).current`
with qualified independent judgment, basis roles, standing objections, trust/loss and revocation. Adopt proposed
7b-i-R4's `T`-current requirement, not merely `P`. S/T equivalences, descendant-only equivalences for a composite
root, reversed edges, EDITORIAL/REPRESENTATION/consumer classes and two-hop paths do not substitute. No equivalence
transports acceptance between S's or T's old/new scopes. A semantic change in the carrier is not "separately
governed" by being AUTHOR; it must be governed separately before this representation-only move.

S-27 operates on revision maps; it does not qualify real tree identity, structural effects, basis roles or
independence. The real-owner test must change only the membership declaration and also vary u's semantic
content, so the unchanged discriminator cannot hide a byte-only shortcut.

### 7b-ii-R5 — destination acceptance and subject tenures

**Owners:** Manual §§1.5-1.6, 7.6, 19.1, 19.3-19.5; catalogue §7.6; accepted 7a-R5/R10;
proposed 7b-i-R5/R9. Code: `enactment_preflight`, `Support.prospective_witnesses`, `binds_tenure`, `State.tenure`.

Condition 3 is T's qualified independent prospective ACCEPTANCE of its **entire new exact triple** in F,
including u, from this enactment with unchanged proposed structure and a basis holding in its roles. Previous
acceptance of T's smaller scope, source legacy import, u's former acceptance if it was a subject, or an
acceptance from another pending/earlier enactment cannot supply it. Missing acceptance leaves an existing frame
and a wait. Integration carries no new judgment to fill this premise atomically.

Extend the cutover-specific proof category from 7a/7b-i to **receiving native subjects whose scope the legal
unit move enlarges**. Deduplicate by destination triple: two disjoint roots entering the same T require two unit
records and per-root conditions/releases, but one qualifying acceptance of the final enlarged T may satisfy
condition 3 for both. Do not run L8i promotion `_proof` on T: S's scope is deliberately not preserved and no
promotion parent-acceptance/widening/release-identity premise is imposed on T's acceptance. Keep those premises
for any actual unrelated promotion in the same carrier. Do not globally reclassify every scope edit as cutover.

At the successful integration k, T's scope signature changes and `tenure(T)==k`; the same-enactment witness binds
at k through the existing ledger integration/rebase relation and then enters ACC(T). Ensure `binds_tenure` selects
this proof through the new category, not an empty `structural.tenure_starts` list limited to promotions. No cached
`n+1`, stored binding field or a future post-state acceptance proves its own integration. A later unrelated
integration cannot bind the same witness again.

A surviving S has a new residual scope and `tenure(S)==k`; its old acceptance/import is excluded. It needs
acceptance of that residual triple under **its own mode**, not a native acceptance forced by the destination's
mode. For LEGACY that means a fresh LEGACY_ACCEPTANCE of the residual scope from the legacy process. The release
alone supplies no acceptance. "Each then needs" (§19.1) is an acceptance/currentness requirement, not an added
seventh cutover precondition requiring an otherwise inadmissible pre-integration residual import. Existing
ordinary gates, governing dependencies and no-collateral-regression can still block an individual carrier; no
exemption is added. Exercise a later fresh residual import, not a seeded ACC. UNGOVERNED keeps its ordinary
mode-specific semantics. Do not claim SC-G2's disputed P for the interim missing legacy import.

If S=u is demoted, `tenure(u)==None`, ACC(u) is empty and its prior acceptance is history. Parts have no acceptance,
status or tenure; validity on u routes to T, content remains unit-local. The integration changes no independent
per-part governance mode. No fresh source-subject acceptance is requested for an entity no longer a subject.

### 7b-ii-R6 — runs, ordinary gates and absence of a proof cycle

**Owners:** Manual §7.4-7.6/§10.2/§13/§19.5; catalogue §19.5 and SD-230; accepted 7a-R6 and slice 4;
proposed 7b-i-R5/R11.

T is already NATIVE and its scope changes in the proposal, so its frame run is `(T,'enactment:'+e)` from the
submitted structural carrier, **before** the unit record. A carrier result can name that run at its admission
if its exact revision assessment is complete, standing and otherwise eligible. Contrast with 7a's unchanged-tree
whole-subject mode-only cutover, whose early result names the old run. Preserve admission-time run naming;
never retroactively relabel a result after the unit record or integration. If no result counts, the actual
revising-review route supplies one; do not insert a second TASK_RESULT for the carrier.

D1/D2 REVIEW(T,r), ACCEPT(T), policy/item gates and all ordinary integration conditions remain. D3/D4 has no
D1/D2 revising-review duty. There is no new GATE(cutover): the signed record supplies decision 6; ordinary gates
remain distinct. Scope-derived prospective T and its obligations must exist without first proving acceptance,
release or reconstruction; otherwise no permitted record can satisfy the check. This extends 7a's inspection
contract, not its whole-subject mode overlay. Same ledger and different/unavailable journals derive identical
records, runs and obligations. Retain the existing treatment of provisional judgments; no new permission for P.

### 7b-ii-R7 — release, quiescence, decision and old-domain boundary

**Owners:** Manual §19.5 unit conditions 4-6, §19.6/§8.3/§13.2, §23.6/§25.2; register S-5/revision-10 row 3;
SD-111/SD-230; L8k detailing and `mode_moves._current_approval`; proposed 7b-i-R6/R7 (unit delta below).

For LEGACY(p) source, condition 4 requires a current, verified LEGACY_RELEASE of **u's exact scope** from the
policy-designated legacy process owner for p. No promotion first. At integration enumerate admitted releases and
use L8i's `legacy_release.move_release_applies(H,rid,move,Y)`: exact root identity (not equal-region substitute),
source subject/protocol/tenure, release designation/signature, settledness, loss/trust, scope and descendant routing
through the interval and final frame. Reuse that predicate, not 7b-i-R6's `eligible_releases(...carried=True)`
promotion-history path. Deterministic ledger order may select a witness for diagnostics; there is no new registry.
Release may arrive **after** the native transition record but must precede integration. Source-tenure or scope
movement can stale it; a fresh eligible release can answer the wait. UNGOVERNED has no legacy-release premise.

Condition 5 is the record's list of known in-flight legacy runs **touching u**, not every run on S or T. The
human signature attests completeness to the signer's knowledge (M6); even an empty list is permitted. It proves
no process drainage independently. No branch crawl, locator dereference, journal census or automatic suspended
SSDS-task enumeration is performed. Condition 6 is that same designated-human decision admitted at p_c <= n,
for u in this enactment, acting in existing F under §5.2/§7.5. **Retain L8k's unit controls**, not the weaker
7b-i subject-record predicate: exact lifecycle entry identity, admitted settled position, `Support(F).base(c)==T`
(acts, supersession, status1, target, veto/nonindependence and `cont` through the existing base owner), original
signature replay, and no signer compromise cutoff at or before p_c. This does not call `Support.current(c)`:
MODE_TRANSITION is not EVALUATED, and base is not a new S2 judgment. Use the same predicate for approval matching
and dynamic REF_TARGET attribution; do not bypass it on native edges. A later loss without applicable continuity
or a later compromise effective at/before p_c removes the pending approval and yields ENACTMENT_MISSING on
otherwise legal geometry. A cutoff strictly after p_c does not remove that signature. Replay reconstructs original
signature/designation/source/window at p_c-1; a later holder-list change alone does not revoke it. This controls
pending use, not a new rule retroactively undoing an already integrated effect. Test cold/warm historic prefixes.

This native **unit** predicate is deliberately stricter than repaired 7b-i-R7's **subject** record; L8k,
Manual §23.6 and §25.2 supply its existing owner. Disclose the asymmetry at L10 and to the 7b-i owner without
editing that draft or claiming a new finding against its passed recheck. Evaluated equivalence, acceptance and
L8i release retain their own validity controls. No second gate or holder re-signature is added.

Old-domain release is a **different** owner and a structural prerequisite. Under SD-111, a change of kind/domain
or a unit entering another domain remains refused by the existing `SCHEMA_UNSUPPORTED` structural path; do not
activate `STRUCT_DOMAIN_RELEASE` as a fictitious implemented positive route. A LEGACY_RELEASE or cutover signature
does not discharge that duty, even when one human holds both roles. Positive fixtures preserve domains. The model's
`STRUCT_DOMAIN_RELEASE` and hypothetical released positive remain unmatched as production evidence, with SD-111
and GL R198's explicit-placement pattern cited. This is an existing deferral, not a new stakeholder question.

### 7b-ii-R8 — exact refusal placement and request trial

**Owners:** register S-5/revision-10, GL R198 and B9-G11/B9-G19; accepted 7a-R3; proposed 7b-i-R8.

| Fault | Boundary / proposed code | Consequence |
|---|---|---|
| Malformed new shape; missing/invalid quiescence | Schema / lifecycle `SCHEMA_RECORD` prefix; malformed historic record halts authenticated read | No append/effect |
| New shape on /1-/3 | Lifecycle `SCHEMA_UNSUPPORTED`; readback unsupported before fold | Old behavior preserved |
| Bad signature/actor binding/head | Existing outer lifecycle authentication/observation exception | No invented recorded AUTH verdict |
| Undesignated human / no T-domain holders | Lifecycle `AUTH_ACTOR` prefix | No append |
| ADMITTED/bogus frame, no carrier result, wrong/unaccepted/nonnaming item, duplicate root in enactment, ended/integrated carrier | Lifecycle `ENACTMENT_FRAME` prefix | No append, no retry spend |
| Native target ruleset differs from held system | Lifecycle `AUTH_VERSION` prefix, shared 7a-R3 classification | No append; after shared form classification, before crossing/source comparison |
| Missing/forbidden root, signed modes unequal to exact S/T (after ruleset check) | Lifecycle `REF_TARGET` prefix | No append |
| Unequal closed modes with UNCLASSIFIED side | Lifecycle `REF_MODE` prefix before crossing lookup, per S-25 | No appeal to unreachable ordinary geometry |
| R7-eligible own record present, condition 1/2/3 not satisfied at integration | Step-4 integration `ENACTMENT_CUTOVER` | Non-merit wait; that eligible record supplies 5/6, not a separate S2 predicate |
| Valid native record, missing/stale exact LEGACY_RELEASE at integration | **Step-4 integration `ENACTMENT_RELEASE`**, add to REASONS, never merit | Non-merit wait; follows S-5 unit reading, not whole-subject R6 mapping |
| Legal native crossing, no native-unit record or none passing R7's unit controls | Integration `ENACTMENT_MISSING`, L8k/L9b non-merit wait | No move or budget spend; same pending enactment may progress after an admissible record/premise arrives |
| Signed source mode no longer matches admitted S | Frame absent, `no_frame=ill-formed`; integration `STRUCT_MODE_MIXED` | No record in this frame current; new iteration needed |
| Source mode still matches; R7-eligible record but signed root/S/T/extent/source-tenure identity no longer matches an otherwise legal move | Integration `REF_TARGET`, an explicit widened D4 attribution for native units | No retargeting; merit ends the obsolete carrier |
| Kind/domain change | Structural `SCHEMA_UNSUPPORTED` under SD-111 | No release bypass |

Enumerate native-unit records by enactment from the admitted ledger **before** testing acting or frame
existence. A signed source mismatch must not disappear because its frame is absent; do not query lifecycle S2
currency. Illegal geometry retains its own structural findings; the REF_TARGET row above concerns changed
approval identity on otherwise legal geometry. Classify missing/ineligible approval first for that root; do not
also count its absent decision as ENACTMENT_CUTOVER. With an eligible approval, evaluate conditions 1-4.
The missing-record check is integration-only, so it cannot prevent
the inspectable frame needed to admit the first record.

The widened native REF_TARGET row is **not existing L8k behavior**: L8k attributes a current approval's missing
root or changed signed modes, while member/effect mismatch merely fails matching and waits ENACTMENT_MISSING.
Here identity drift of an otherwise eligible native approval ends its obsolete carrier, because the root's
once-per-enactment record cannot be replaced. This proposed D4 choice changes merit/budget behavior, must be
qualified by T18 and disclosed at L10; non-native forms keep their existing attribution. Check R7 eligibility
before that dynamic attribution: loss/compromise alone gives the non-merit missing-approval wait, not REF_TARGET.

For unequal closed UNCLASSIFIED-side **native forms**, REF_MODE before geometry is this draft's settlement of
GL §4.11's open S-25/L9b point, following the shared 7a parser. Non-native `{unit,from,to}` keeps L9b's REF_TARGET
for a signed endpoint mismatch. Neither supplies actual UNCLASSIFIED geometry or changes old-system behavior.

Native condition-4 failure is **not** an `ENACTMENT_RELEASE` lifecycle precondition; the native record can precede
release. Existing non-native lifecycle `ENACTMENT_RELEASE` and integration `ENACTMENT_MISSING` remain unchanged.
7b-i's whole-subject condition-4 code stays ENACTMENT_CUTOVER. Where several independent checks fail, report their
codes; do not label the same missing destination proof both ENACTMENT_MISSING and ENACTMENT_CUTOVER. An unrelated
promotion can independently produce ENACTMENT_MISSING. Mapping missing condition 3 only to ENACTMENT_CUTOVER
is a D4 choice following repaired 7b-i-R8: §7.6 also groups prospective acceptance with ENACTMENT_MISSING.
Both are non-merit; avoid duplicate reasons for one absent proof, and disclose the choice at L10.
Rollback admission diagnostics follow the shared form boundary above; positive rollback remains 7b-iii's.

Keep ENACTMENT_CUTOVER and the new integration ENACTMENT_RELEASE outside static and dynamic merit sets. An
isolated such failure leaves the candidate pending, no merit-attributed `integrates`, no budget spend, and unchanged
product publication. A fresh request after the premise arrives can integrate that same pending enactment; exact
request replay returns its old decision. **Legal native entry without a record follows L8k's ENACTMENT_MISSING
wait.** This explicitly departs from the register S-5 row/model's unqualified STRUCT_MODE_MIXED wording,
preserving L8k's legal-geometry rule and L9b §4's built reading. L9a index possible finding P1 remains unresolved
at the register/GL owner; this draft does not close or rewrite it. STRUCT_MODE_MIXED remains for ineligible geometry;
7b-iii's no-record native exit has its separate explicit GL mapping.

`dispatcher/requests.py:integration_due` consumes the same held-prefix/final-Y proof: add `enactment` to unmet
if preflight has waiting_for **or** the native-unit proof emits ENACTMENT_MISSING, ENACTMENT_CUTOVER or
ENACTMENT_RELEASE. Preserve its independent unmet conditions and REF_TARGET handling. Do not trial or submit
a waiting move. Recompute after each admitted premise; no cached journal decision supplies permission. T16 tests
no due/no repeat submissions during each wait, an explicit premature request's non-merit refusal, and then
due/same-carrier integration after the record and release arrive. This consumer belongs to slice 2.
A non-merit wait can be permanent (for example a standing NOT_EQUIVALENT veto); a once-per-enactment approval
may never regain applicability. The wait alone supplies no new-iteration route or liveness guarantee. Retain
that limit at L10, without manufacturing a retry budget spend or automatic escape.

Extend 7b-i-R8's real request-trial suppression to **either native unit condition failure**, including the new
ENACTMENT_RELEASE, and to unapproved movement. A failed effect must not temporarily enlarge T, route u into NATIVE,
start T's tenure/run or make a co-submitted native judgment admissible in the trial. Trace all callers, including
human/principal paths. Never-lost salvage retains its normal held-state semantics; a rejected effect is not
permission either to lose independently admissible records or to admit effect-dependent passing ones.

### 7b-ii-R9 — integration and fold without part state

**Owners:** Manual §§1.6, 7.6, 19.1/19.5; catalogue §7.6; proposed 7b-i-R2/R5/R9.

The lifecycle entry stores approval only. At accepted integration k, validate all covered native unit roots against
prefix k-1 and exact Y, together with any subject cutovers and ordinary structural work. Failure of one moves
none. The one entry admits the final tree and effective structure; membership now routes u and its descendants
to T's already native mode. S and T keep their mode values; their scope changes produce new subject tenures.
`History._fold_modes` keeps effective-subject rows and removes a demoted subject row; do not add `modes[u]=NATIVE`
for a part, keep a separate unit tenure, or put an authoritative move registry in a checkpoint/journal.

Unlike 7b-i's mode-only path, there is no subject mode assignment to fold for the unit record. There is still
an integration-time semantic check: merely widening `cross_mode_moves` and schema would let a manufactured signed
history move the scope without the six conditions. Share the derived native-unit premise query between Admission
and `History._fold`, evaluated before the structural effect. No derivation import of Admission/integration_codes,
no State(k) query to establish a premise at k-1, and no use of the successfully bound acceptance as its own proof.
Entry-local rebase readback is the same bounded exception as 7b-i-R9, never a future result.

Reject, absorption, ordinary records-only entry, late approval and unrelated integration do not enact this move.
Historical queries before k retain S routing; at k they see T and the new exact subject signatures. A manufactured
semantic violation makes replay `Undecidable` at k, leaving earlier prefix queries available; schema corruption
uses its existing integrity halt. Do not emit a fabricated REJECT during replay.

### 7b-ii-R10 — checkpoints, stage compatibility and downstream boundary

**Owners:** Manual §21.6/§27.3; SD-229; 7a-R8/recheck RN4; proposed 7b-i-R9/R10/R12.

Bump DERIVATION_VERSION beyond the **completed 7b-i implementation's** value for changed proof/fold semantics;
this cache version is not the `/4` ruleset token. Existing checkpoint key rejection/rebuild must prevent a stored
post-move structure from bypassing checks. Invalidate frame/proof/run/rebase/record caches on append as required by
their existing owners. Test checkpoints before record, after record, after late release and at/after integration,
including historic queries. Discarding all caches must reproduce the same modes, memberships, tenures, ACC,
run IDs, pending/discharged obligations and refusal outcomes.

Preserve old 7a/7b-i fixture histories and receipts with exact implementation/stage/genesis/head identities. Rebuild
new stage fixtures through signed Admission; never edit signed history or relabel old observations. Replace the
7a/7b-i staged unit-native rejection oracles only on the new assembled stage. Replay unchanged older-stage valid
subject-cutover histories as regression where inputs are available, and qualify any incompatibility explicitly.
No blanket promise that all historical `/4` receipts survive each partial build; /1-/3 semantics must survive.

Rollback, re-cutover and the full fenced/OVERTAKEN trajectory stay **7b-iii/iv**. Retain enough ledger identity to
reconstruct u's admitted entry, its source mode (especially UNGOVERNED), root/descendant membership and source
subject without new persistent flags. Do not infer rollback eligibility from T's genesis mode alone. An admitted
entry is not erased because publication later fails; existing publication semantics remain. Unit-specific fence
geometry/invalidity and reapplication need their own 7b-iv qualification, not a guessed converse of this fold.
If implementing this slice requires deciding that deferred behavior, stop the affected implementation and route it.

### 7b-ii-R11 — F1 and real-ledger effect

**Owners:** F1, PG GR1/GR9/GR13, SD-229, R109; accepted 7a-R9; proposed 7b-i-R12.

No real ledger can admit this new transition through the authorized composition: MODE_TRANSITION remains outside
its allowed lifecycle path; default opt-in is empty, F1 entry policy still runs even with an explicit opt-in,
ordinary requests cannot smuggle lifecycle records, and signed `/4` genesis remains fixture-only. Real constructors
stay publisher-free and collection stays `/3`-only. Test the construction on scratch homes, without opening a real
ledger. No network or signer locator is followed.

Repaired 7b-i-R3/R12 chooses shared policy parsing: a well-typed reconstruction_minimum is newly readable on old
systems (formerly an unknown-key refusal), even though native activation remains refused. Carry its historical
policy replay controls; do not claim byte-identical acceptance for those formerly refused inputs.

Shared schema, policy access, History, cache version, Support, run and reason-classification code **is reachable**
on real shadows. New grammar may parse before activation rejects it; caches may rebuild. Therefore old-system
behavioral equivalence is owed, not just a claim that F1 makes every edit unreachable. No other product retention
or projection change is proposed.

### 7b-ii-R12 — real-owner acceptance and deferred disclosures

**Owners:** PG group 7; GL L9g/L10; Manual §26.1; accepted 7a slice 4; proposed 7b-i-R11/R12.

Extend the assembled 7b-i signed scratch integration fixture with real local product Git publication, held-head
reconciliation and real Admission/Workflow/Support/Dispatcher. Admit carrier items/tasks/results, native unit
record, source reconstruction/release, applicable equivalence, T's prospective acceptance and ordinary gates via
their production owners. Real acceptance includes submit -> trial/validation -> qualified append -> publisher ->
fresh derivation -> bindings/runs/obligations. Local keys/trees are allowed composition boundaries; forged ACC,
forced `current`, stubbed `integration_codes`, manufactured successful entries or modeled publisher are not.
Manufactured invalid histories are labelled replay diagnostics, never positive admission qualification.

L9g owes B9-G13 and group-7 case accounting at real owners, including the integration-owner revisit for L8n N5;
retain N3/N6/onset-cost/SD-209 with their actual trigger status. L10 must disclose inherited SC-L9T1-1/SC-G2,
SD-111 cross-domain non-support, L9a P1's disclosed non-merit legal-entry reading, R7's stricter unit approval,
the widened native REF_TARGET merit attribution, native REF_MODE versus non-native REF_TARGET and shared AUTH_VERSION,
all unexecuted future cases, release-token placement, condition 3
ENACTMENT_CUTOVER-only as a D4 choice, permanent non-merit waits, shared old-system policy parsing cost,
unit-local unchanged-revision condition 2 and separate S-16 empty-branch route, provisional-currentness limits, source residual acceptance gap until
its own process imports it, human-knowledge quiescence limit, fixture-stage compatibility, revision-11 row 2(b),
and absence of real-ledger/G4/project approval. No disclosure closes those owners.

## Ordered build slices and test matrix

This is a future authorized build, not work performed in this run. Paths below are relative to `orchestrator/`.
Exact helper names may follow the completed upstream build; do not create a second semantic owner.

| Slice | Files / change | Upstream dependency | Acceptance boundary / tests |
|---|---|---|---|
| 1 — closed form and inspectable unit frame behind a unit-integration guard | `ledger/schema.py`, `ledger/read.py`, `admission/engine.py`, `derivation/mode_moves.py`, `structural.py`, `frames.py`, `history.py:_entry_system_problem`; `tests/ssds/test_phase_g_7bii_records.py`, `_geometry.py` | 7a 1-3; assembled 7b-i query/window, not its unfinished branch | Real schema, signed lifecycle and frame derivation T1-T5, T15 and T26-T28 record halves; install explicit `/4` native-unit integration/readback guard before widening geometry, retain subject cutovers. Record can precede proof; no unit integration accepted in this stage |
| 2 — premises, trial, binding and atomic fold | `derivation/enactment.py`, `mode_moves.py` or upstream `cutover.py`, `legacy_release.py` only if a small query interface is needed, `support.py`, `state.py`, `runs.py`, `history.py`; `admission/checks.py`, `engine.py`, `dispatcher/requests.py`; `_conditions.py`, `_integration.py`, `_replay.py` tests | Completed 7a 1-4/revision-11 rows and 7b-i 1-3; consumes R1 ledger | Full real-owner T6-T14, T16-T23 and T26-T28 integration halves, including D1/D2 task/assessment/acceptance/gates and Dispatcher waits before guard removal. Remove slice-1 native-unit integration/readback guard only with all premises, trial suppression, bind/fold and cache version in the same coherent stage. No condition-only acceptance |
| 3 — consumers, compatibility and accounting | Existing `workflow.py`, `briefing.py`, `dispatcher/schedule.py` only for required consumer reconciliation; `_derived.py`, `_activation.py`, fixture producers/receipts | Same exact assembled commits; reconcile revision-11 implementation, do not duplicate it | T23 downstream presentation and two-journal equality (semantic task/gate acceptance already in slice 2); stage-rebuilt fixtures, F1/old systems T24-T25; affected regression and L9g case-accounting handoff |

Each row below has its first complete owning slice in the table above. Predicate halves do not close an integration
row. Every fixture is signed, otherwise valid and single-fault where a refusal is tested. Expected values come from
the cited semantic owners; proposed D4 prefix mappings are R8, never inferred from the baseline's output.

| ID | Case / action | Expected value and independent owner |
|---|---|---|
| T1 | Valid LEGACY/UNGOVERNED unit-native form; empty/list run forms; duplicate typed run; extra/missing/wrong nested fields; unit+subject; missing quiescence | SD-228/7a-R2: valid shape recognized; malformed SCHEMA_RECORD/no append; exact strings, no normalization |
| T2 | Native unit shape on /1-/2-/3; `/4` wrong native target token; old unit shapes into versus out of NATIVE; valid baseline rollback | SD-229/7a-R3/RN9/R2/R8: old systems SCHEMA_UNSUPPORTED before fold; wrong target token AUTH_VERSION; old shape into NATIVE SCHEMA_RECORD; native-source old shape to LEGACY/UNGOVERNED without baseline retains staged SCHEMA_RECORD here, replaced by ENACTMENT_ROLLBACK only at 7b-iii slice 1 (7a RN9, iii-R1/R9, GL B9-G19); valid baseline rollback stays staged closed until 7b-iii. Old non-native form unchanged |
| T3 | Journal-only carrier, missing result, ADMITTED frame, unaccepted/wrong-kind/wrong-authority/source-only affected item, latest-item substitution | §19.5/§13.2/7a-R3: ENACTMENT_FRAME; exact destination bound affected and authority admit |
| T4 | Designated shared-domain holder versus undesignated human/acceptor/agent; absent designation; bad signature; duplicate root across rebase/changed list; two disjoint roots | SD-230/§3.5: only designated verified T-domain human; duplicate ENACTMENT_FRAME; distinct roots can admit; no effect yet |
| T5 | Leaf, intact composite, subject demotion; replacement ID/subtree, moved descendant instead of maximal root, changed unit scope, unresolved/overlapping regions, SDG split or blocked S/T | §1.9/§19.1/R2: legal frame exists without acceptance; exact root geometry only; illegal moves retain structural refusal, never a global mode-mixing exemption |
| T6 | Low/absent/high S status; high T or fabricated u status; lower S status or change policy after base/record; frame residual S status | §19.3/§19.5(1)/SD-228: held S status against held T-domain minimum; independent failed control ENACTMENT_CUTOVER; status on wrong triple never substitutes |
| T7 | u unchanged while membership manifest/unrelated content change; u changed without equivalence; correct single u MIGRATION; changed X already identically at head versus eligible unchanged X | §19.5 unit (2), S-27/repair 7b-i-R4: `(True, False, True)` for condition 2 on canonical unit revisions; no self-equivalence. Empty commit construction does not exempt the S-16 own-unit move: X ends/new iteration, no move/tenure/publication; L4/R98 owns the token (possibly non-merit OBLIGATION_PREDICATE_UNMET), not a forced merit oracle; eligible unchanged X still meets ordinary gates |
| T8 | S/T/descendant-only witness, reverse edge, consumer/EDITORIAL class, two-hop path, veto, non-independent/stale/P witness; carrier AUTHOR claimed separate governance | §4.4/SD-232/R4: each fails condition 2; ENACTMENT_CUTOVER; no acceptance transport across scope |
| T9 | T old triple, former u acceptance, other-enactment witness, wrong structure/basis/actor versus exact independent prospective new T | §7.6/§19.5(3): only qualifying final T witness; missing ENACTMENT_CUTOVER, frame still exists; actual k binding and ACC(T) checked |
| T10 | Two roots into one T; one root lacks release/status; all premises later supplied | §19.5/§7.6: one final-T acceptance may cover both, each root's conditions necessary; atomic none/all effect, no partial native entry |
| T11 | Native record before any release; integrate; late exact release; fresh request | §19.5 unit (4), §19.6/S-5/R8: record admits, integration waits ENACTMENT_RELEASE non-merit, then same pending enactment can integrate; no required release basis on record |
| T12 | Wrong unit/equal regions/different p/source-tenure drift/descendant drift/lost or compromised release; UNGOVERNED control | §19.6/L8i exact release: wrong/stale fails ENACTMENT_RELEASE; ungoverned needs none; release not acceptance or domain release |
| T13 | Source remains subject versus S=u demoted; successful move and subsequent residual legacy import | §1.6/§19.1/§19.4: T tenure=k; surviving S tenure=k, old import excluded; demoted u tenure=None/ACC empty; no per-part row; fresh residual import tested through own owner, disputed SC-G2 P not asserted |
| T14 | Missing T proof in carrier also containing unrelated promotion with missing proof | §7.6/R5/R8: ENACTMENT_CUTOVER and independent ENACTMENT_MISSING; no promotion premises grafted onto T |
| T15 | Same-domain control versus another destination domain/kind change, even with legacy release and human signature; UNCLASSIFIED fields | §8.3/§19.1/SD-111: cross-domain stays structurally SCHEMA_UNSUPPORTED, no positive domain-release claim; S-25 unequal UNCLASSIFIED side REF_MODE |
| T16 | No record on legal crossing, including missing T acceptance at the same time; valid record missing one integration condition; retry identical/new request after proof | L8k/L9b §4/R8 (disclosed S-5/P1 departure): missing record exact reason set {ENACTMENT_MISSING}, non-merit, with no ENACTMENT_CUTOVER co-emitted from T's preflight even when its acceptance is missing; with eligible approval, conditions 1/2/3 ENACTMENT_CUTOVER, release ENACTMENT_RELEASE. Each makes Dispatcher not due and no repeated submissions; explicit premature request no merit integrates/budget spend or ref/tree move. Late record/proof makes same carrier due and integrable; exact request replay stays its prior decision |
| T17 | Failed release/acceptance with co-submitted native-only passing judgment and independently admissible never-lost record; all integration callers | §8.3/R8/7b-i-R8: no trial enlargement/routing/tenure/run leak, effect-dependent passing judgment cannot be salvaged; never-lost record follows its own held-state checks |
| T18 | Clean rebase with unchanged structural delta versus changed S tenure/mode, changed root extent/T identity or witness endpoints | §7.4/§7.6/R3-R5: exact clean proof reused only if still applicable; R7-eligible record with root/S/T/extent/source-tenure drift on legal geometry REF_TARGET (new native D4 attribution, merit ends X); lost/compromised approval ENACTMENT_MISSING; stale witness/release waits under its code; invalid source mode/geometry no frame. Check actual Workflow/budget outcomes, not just token membership |
| T19 | Two competing carriers for u; first integrates; late record/second integration; second carrier has a record already | §19.5/group 7: first applies once; late lifecycle ENACTMENT_FRAME, no VIOLATION; source/geometry mismatch prevents second move and tenure restart |
| T20 | Real integration with record earlier; record-only, REJECT, absorption, unrelated integration controls | §19.1/R9: only carrying accepted integration changes effective membership; u routes T, S/T modes unchanged, old prefix unchanged |
| T21 | Manufactured shape-valid historic integration omitting each premise, or forged source/window/signature; caches cold/warm | §7.6/§19.5/§21.6: undecidable at offending position, no half state, prefix readable; corruption schema halt distinguished; no manufactured positive ledger |
| T22 | Checkpoints at before/after record, release and integration; old cache version; append after warm proof query | §21.6/R10: old key rebuild; cold/warm identical historical/head membership, mode, tenure, ACC, bindings, runs, obligations and codes |
| T23 | Actual D1/D2 destination task/assessment/acceptance/gates; D3/D4 control; same ledger with different/absent journals | §10.2/SD-230/§26.1: scope-changing carrier already names T's enactment run, incomplete assessment waits for real revising review; no retroactive run assignment, ordinary gates required, no extra cutover gate |
| T24 | Scratch default genesis, observe-only/retirement, opt-in+F1, ordinary-request smuggling, `/4` collection attempt | F1/GR9/GR13/SD-229/R109: no native unit append/move/publication; old constructors and collection boundaries remain |
| T25 | Fresh signed stage fixtures and retained /1-/3 histories; 7a/7b-i staged refusals and accepted subject trajectories | SD-229/7a-R8/7b-i-R10: old systems same outcomes; new-stage native unit outcomes replace staged exclusions only with new receipts; inherited subject cutovers still qualify; unavailable fixtures reported missing |
| T26 | Own-enactment eligible record versus borrowed/future/unsettled; holder-list-only change; later compromise cutoff at/before versus after p_c; loss boundary without/with applicable continuity; source mismatch | L8k _current_approval, Manual §23.6/§25.2, R7: settled lifecycle, base==T and signature/cutoff controls required; no Support.current. Holder-only change and cutoff after p_c preserve approval; cutoff at/before p_c or unheld loss remove it: ENACTMENT_MISSING/non-merit, Dispatcher waits, no REF_TARGET from that record, no move. Qualifying continuity restores only its owned loss leg; no compromise bypass. Cold/warm prefixes agree; otherwise eligible identity drift follows T18 |
| T27 | Otherwise failing condition 1, 2, 3 or 4; co-submit respectively RECONSTRUCTION_PROPOSAL, EQUIVALENCE, prospective ACCEPTANCE or LEGACY_RELEASE with integration | Catalogue §7.6/§11.5, R4: each supplies no held-prefix premise, no move. Preserve each real schema/authentication/separate-lifecycle refusal; a valid reference-only request lacking 1/2/3 waits ENACTMENT_CUTOVER, lacking 4 waits ENACTMENT_RELEASE. In isolation non-merit/no budget spend; permanent veto control remains pending without promised automatic new iteration |
| T28 | New/returning T; T cut over in the same carrier; NATIVE-to-NATIVE unit record; UNGOVERNED with supplied release basis; LEGACY empty versus valid/inapplicable optional release basis | R2/R3/L8k/SD-111: first two outside legal geometry, structural refusal/no frame or move; same-native record SCHEMA_RECORD (same-mode membership remains ordinary work without transition); UNGOVERNED nonempty basis lifecycle refusal with L8k reason; LEGACY empty basis may admit before release, supplied applicable identity may admit, inapplicable supplied release ENACTMENT_RELEASE/no append. Record half slice 1, integration negatives slice 2 |

L9g accounting delta: L9a index #69's native-entry leg maps to T16's ENACTMENT_MISSING wait, with P1 still
open at its owner; illegal geometry retains STRUCT_MODE_MIXED. For #81, source status/equivalence/T acceptance
are integration ENACTMENT_CUTOVER (T6/T8/T9). Missing/malformed quiescence is lifecycle SCHEMA_RECORD (T1),
missing/unauthorized decision is absent record or AUTH_ACTOR (T4/T16); a legal carrier without an admitted
eligible record waits ENACTMENT_MISSING. The model's separate quiescence/gate -> ENACTMENT_CUTOVER booleans
have no additional integration-time state under SD-230. Do not claim literal production matches for those
legs; preserve the model-to-boundary mapping and future real-owner receipts.

Discriminating mutants owed to the build: status read on T or u (T6); blob-only unchanged test or witness on T
(T7-T8); promotion `_proof` on T or old-T acceptance reuse (T9); requiring release before native record or accepting
an equal-region substitute release (T11-T12); status/tenure attached to part (T13); omit domain refusal (T15);
missing record or ENACTMENT_RELEASE made merit, Dispatcher wait omitted, or failure left out of trial suppression (T16-T17); omit loss/compromise controls (T26); accept any rebase/destination (T18);
fold at lifecycle or omit replay checks (T20-T21); checkpoint bypass/stale proof cache (T22); retroactive run or
journal-derived carrier (T23); widen F1 (/4 collection) (T24). These are future negative qualifications, not mutants
run here. A model pass never kills a production mutant.

Future stage-local checks include existing L8i promotion/release, L8k non-native unit/subject, 7a/7b-i frame,
activation and replay, plus revision-11 consumers where affected. Then run complete affected SSDS regression
file by file, architecture fitness, signed lifecycle/replay/checkpoint/Dispatcher coverage and relevant model seeds.
Reconcile source/snapshot/frozen-resource and repository-required checks from README/CI for that assembled build.
This document-only run changes no protocol source/generated descendant, so package regeneration and production
acceptance suites are not claimed or required as evidence for the draft. Required future checks not executed
remain blockers to implementation acceptance. One process at a time; check /proc/loadavg before probes, especially
when one-minute load exceeds 24. No campaigns or network.

## Stakeholder questions and reopen triggers

**No new C-7b-ii question is required on the bound owners.** The author records ordinary D4 choices in R1-R12;
existing SD-111 and SC-L9T1-1/SC-G2 questions retain their owners. P1 remains an unresolved register/GL discrepancy; the repair selects
the handoff's recommended L8k non-merit wait with explicit disclosure, not silent adjudication. The cross-family recheck must particularly test
R7's retained unit controls and R8's eligibility-before-attribution and Dispatcher rules. They are proposed
readings, not ratified amendment text.

If a required trajectory cannot preserve the accepted contracts, stop that dependent build and raise
**C-7b-ii-1** with concrete alternatives and a recommendation at its earliest owner: for example, acceptance
cannot be obtained without inventing a native part/second judgment channel, owner text requires the source's
residual import before the only admissible entry can create its scope, or unit fence behavior must change to make
the first integration replayable. Those example reopen triggers have not been established; P1 remains disclosed above. Do not invent architecture, bypass
real semantic owners, weaken tests, or close 7b-iii/iv to make this row buildable.

## Original detailing probes and disclosure envelope (historical)

Scratch home:
`/home/samjin/agent-skills/scientific-software-development-system/scratch-l9-2026-11-20/7b-detailing/ii-probes/`.
The scripts run from `/tmp/codex-7b-ii/orchestrator` with `PYTHONPATH=src`, `PYTHONDONTWRITEBYTECODE=1` and
`/tmp/claude-1000/ssds-runtime-20261115/bin/python`. Commands are in `reproduce-probes.sh`.

| Artifact | Observed result | Limit |
|---|---|---|
| `probe-models.py` / `.log` | 11 selected settled cases matched: all nine S5 §7, S5 §19's cutover-window case and S-27's unit case; three baseline real-schema controls matched (non-native form valid, both native forms refused) | Model and baseline observations, not /4/native unit qualification |
| `probe-models-attempt1..3.py` / `.log` | Scratch harness errors retained: unmatched parenthesis; missing cwd import path; wrong with_id import. The last two reached the same 11 matching model cases before failing | Instrument corrections only, no changed oracle/input/product. Repeated observations not unique cases |
| `probe-baseline.log` | Six selected existing owner tests passed in 28.611 s: signed non-native composite move, clean rebase, changed-span refusal, native replacement refusal, ungoverned release-free move and native subject replay refusal | Baseline mechanics and exclusion only; no native positive claimed |
| `load-models.txt`, `load-baseline.txt` | Final successful runs began at one-minute load 6.94, sequentially | Single process; no scientific job interference campaign |
| `source-bindings.json` | Exact baseline/owner/code/model/handoff and parent-report identities | Custody and reproducibility, not acceptance |

**Material findings:** the three distinctions leading this draft, plus explicit SD-111/source-residual and
fixture/replay boundaries. No new scientific finding or Serious Challenge; inherited challenges remain. No agents
were launched. The author's self-check is not independent Review.

**Realized results / gate evidence, null envelope:** no scientific results and no G2/G3/G4 acceptance evidence
produced or reviewed. Engineering observations cover the bound owner texts, baseline code, selected model/schema
controls and six existing tests. Materially unexamined: assembled 7a/revision-11/7b-i implementations, built native
unit entry, its actual acceptance binding/trial/publisher/replay, the future test matrix (T1-T28 after repair), full regression,
real ledger, rollback/re-cutover and fenced/OVERTAKEN unit trajectories. Materiality is whether omitted behavior
could change integration permission, source/destination authority, evidence currency or protected F1 behavior.
Those omissions prevent implementation qualification; the deliverable is a proposed detailing for review.

**Variants:** one detailing candidate on the pinned 7b-i lineage, no alternative product implementations or
alternative model readings evaluated. Four scratch harness versions (three setup/import failures, one successful)
ran the same preselected data and oracles; the first ran no model cases, the next two repeated the same 11 before
failure. Unique completed selection: 11 settled model cases, three schema controls, six existing owner tests.
Selection criterion was task relevance, not favorable results or performance. No scientific dataset, held-out
reuse, delegated or resumed runs. Earlier 7a/7b-i probes/reviewer history were inspected as lineage context, not
rerun or added to these counts; broader pre-baseline exploration is unknown and no whole-history count is claimed.

No product retention/projection change. Intended readers: cross-family reviewer and future builder; routine
questions about binding, proof boundaries, failures and unexecuted work are answered through this draft and
agent scratch reports only. No new product inspectability surface is proposed. The original run added only this draft; reconciliation 1 modifies only this draft. No new production
file is added. Production code/tests, Manual/catalogue/register/GL/PG plans, 7a/7b-i drafts, models, PEM and release state
remain unchanged. No real ledger, network, push, source-repository commit or acceptance.


**Reconciliation-run evidence delta:** only owner/diff inspection and document/scope checks are newly claimed
here. The earlier ii-probes observations above are retained historical evidence, not reruns. This revision
adds no implementation results or gate evidence; T26/T27 and all changed future oracles remain unexecuted.
The reconciliation lineage and exact commit are recorded in `CODEX-7B-III-DETAILING.md` in the authorized scratch
folder at completion. One successor draft, selected for conformance to B1/B2/N1/N4/N5/N6; no product variants,
scientific dataset or held-out reuse. No new Serious Challenge or stakeholder decision is claimed.


**Repair-1 evidence delta:** owner/code inspection, the two supplied reviewer probes rerun unchanged and two
existing L8k tests rerun serially are retained in `repair-ii-iii-1/`; exact observations and reproduction commands
are in `CODEX-7B-II-III-REPAIR.md`. No implementation, native positive, full suite or gate qualification is claimed.
One repaired successor of this draft; no changed model oracle or product variant, no scientific/held-out data.
New dispositions are the Repair 1 list above; every future matrix row remains unexecuted at its /4 owner.
