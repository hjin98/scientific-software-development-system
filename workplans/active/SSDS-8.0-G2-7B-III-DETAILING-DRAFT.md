# Phase G part 7b-iii: version rollback

Governing SSDP **7.2.1**. **proposed detailing; C-7b-iii-1/2 answered (stakeholder record item 144, SD-250 and SD-251) and the draft rebound to them and to gate-lift plan revision 211 (Claude-family designer, branch `claude/7b-rebind`); Codex cross-family review NO-PASS on B1 (gate dependency), Repair 1 applied, recheck owed.** Before the rebinding: cross-family recheck PASS; closeout notes applied; recorded at gate-lift plan revision 203 (Claude closeout review `qualification/ssds80/7B-DETAILING-CLOSEOUT-REVIEW-61E9BC4A-CLAUDE.md`).
See **Rebinding to record item 144** below for every change; the Closeout, Repair 1 and original-probe sections are historical and keep their wording.
Drafted by Codex Astra (assigned GPT-family designer role); nothing built or accepted.
The author designation is the assigned designer role, not a runtime-model attestation or independent Review.
Baseline: step-1 reconciliation commit `cd6eb0854179e64a4b8208db6d43eeecf0ab1ace`, on
`codex/7b-iii-detailing` in `/tmp/codex-7b-iii`. This contains repaired **proposed** 7b-i (`da36ccba`) and
reconciled **proposed** 7b-ii; neither is accepted by this run. Semantic/product-code baseline remains
`de7ed2e0e8070058e46ffd04331559920f3d4ad8`. Repair 1 starts at `f4c9040533f298dc285583cb7c570b291deb0e96`
in `/tmp/codex-7b-r2`, branch `codex/7b-ii-iii-repair`, after the Claude NO-PASS check of `f4c90405`.
It consumes 7b-ii Repair 1 on this branch, bound below. Repair 1 was rechecked PASS with RN1-RN3; stakeholder acceptance remains owed.

## Closeout

Bounded closeout from `2d7d3e26868058b9a878004129727fab44c94e29` in `/tmp/codex-7b-close`, branch
`codex/7b-closeout`. Applied RN1 and RN3 from `recheck-7b-iii-a7baebe9.md`: R3 limits the mixed-origin set to
units whose effective subject at k-1 is s, T6 adds the still-nested-subject positive control, and R11
discloses the no-record/ineligible-record native-exit asymmetry and its build obligation. RN2 is already
closed as a document handoff: 7b-iv at input `2d7d3e26` binds repaired iii blob
`5ce0ab73022af6b0b439285950fee7cd6895186b` and carries T15 into T26, both C1/C2 interims and the freeze; no
new build qualification is implied. Rechecks resolve in source-repository
`scratch-l9-2026-11-20/7b-detailing/`; PASS describes those input rechecks, not review of this closeout diff.
Sibling references retain their historical bindings plus the bounded Closeout deltas in the four drafts at
this same delivery commit. Claude-family review of this diff remains required before recording; owner
questions, interims and unexecuted build obligations remain open.

Owner: gate-lift plan (GL) §4.11 **7b-iii**, **B9-G14/B9-G15/B9-G19 (`ENACTMENT_ROLLBACK`)**, with
B9-G11's non-merit reading; Phase G plan (PG) step 7b and group 7; SD-192; register revision-10 rows 1/3.
This detailing follows 7b-ii as the task requires; GL's shorter prerequisite cell names 7b-i and S-25's baseline.
No production code, tests, real ledger, network, push or acceptance action is authorized here.

## SERIOUS CHALLENGEs and blockers first

**No new Serious Challenge is established, including by the item-144 rebinding.** Inherited:

- **SC-L9T1-1** — earliest owner Manual §19.1/§19.5/§19.7 composed with §31.1 G4 and §32.2; SD-226 and
  register revision-10 introduction. **Still open for its G4 part** (SD-226, later Manual batch): a subject/unit
  entering NATIVE from UNGOVERNED lacks a baseline process to resume, so those fixture cutovers stay never
  G4-qualifiable under today's text. **Its mixed-origin whole-subject question (C-7b-iii-1) is decided by SD-251:**
  a subject may not roll back while it covers content whose native stay began from UNGOVERNED, over the units
  whose effective subject is the rolling-back subject. R3 applies that bar at lifecycle admission using R4's
  derived origin; no lifecycle trick, hidden permanent origin flag or invented baseline is used.
- **SC-G2** — earliest owner Manual §19.2/§5.5, SD-125: the missing-legacy-acceptance `P` promise conflicts
  with the existing `F` derivation. Rollback excludes old imports and needs a fresh import. We can test those
  membership facts without claiming the disputed `P`; downstream cases whose oracle needs it stay unqualified.
- **SC-7BI-S23-PLAN-WRITE-1** (plan revision 211, stakeholder question Q10; upheld by
  `qualification/ssds80/7B-I-S23-PLAN-WRITE-CHECK-CLAUDE.md`): a PLAN subject's cutover writes PLAN units, which
  §13.2 forbids its non-principal MIGRATE carrier. **Decision pending.** 7b-iii keeps PLAN refused as 7b-i does;
  see R9's kinds paragraph. No PLAN positive row exists here.

**Build prerequisites (reconciled with plan revision 211).** Built and recorded: 7a slices 1-4 (revision 208),
revision-11 rows 1, 2(a), 3 (revision 206), 7b-i slices 1-3 for D1-D4 at `687da9a3`, merged on `claude/round-211`
(revision 211, not integrated): six conditions at integration, `ENACTMENT_CUTOVER` non-merit wait, the mode/tenure
fold at the ACCEPT admission whose `integrates` names the carrier, cache `ssds-derivation/6`, 7a-R8's guards
replaced. **Dependencies only, not consumed or judged here:** 7b-ii is being repaired (`codex/7b-ii-build`); the
passing-gate chain below, 7b-0 slices 1-3 and Stage S batch 13. Bind the completed, reviewed 7b-ii build, and for
gate-bound cells the completed chain, before assembled qualification. Revision-11 row 2(b) still waits for its
Manual amendment. Only detailing is delivered; all future test rows below are unexecuted. Required unexecuted tests
block build acceptance, not completion of this proposed detailing.

**Passing-gate chain (Repair 1; the one owner of this dependency in this draft).** No passing `GATE_DECISION`
of either qualification exists until **7b-0 slice 2**, the combined QUALIFIED and UNQUALIFIED producer
(`workplans/active/SSDS-8.0-G2-7B0-DETAILING-DRAFT.md`, blob `36eabb8431a6fb9b779d4d02b59b3970c9f4f7a7` at
`ae5a8e32`, §1 and §4; plan §9 revision 211). 7b-0 **slice 1**, now being built, is projection, retention, refusals
and valid-only REJECT (SD-258/SD-259) and admits no ACCEPT of either qualification. Slice 2 needs, at exact
assembled identities:
- completed 7b-0 slice 1;
- Stage S **batch 13** (S-35 to S-38, the typed `missing_records` slot SD-255 commissions;
  `qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md` batch 13 and `STAGE-S-BATCH-13-*`; proposed,
  repaired and rechecked PASS at `dd7be1bf`) **accepted**, which includes the stakeholder's answers to **C75 (Q11)**
  and **C76 (Q12)**, both open;
- its Manual §13.5/§16.6 amendment and schema treatment;
- its source **built and qualified**;
- 7b-0's single core contract, row adapters and exclusion-code binding.

The chain carries **SC-GP-R1** (Manual §16.6 refuses an UNQUALIFIED ACCEPT on a missing record classified material
uncertainty or blocker, and no accepted design produces that classification; SD-255 commissions the design, it does
not close the challenge). A QUALIFIED ACCEPT has at most `P` support and cannot discharge GATE. 7b-0 **slice 3**
(consumer hand-back, with bound 7b-i slices 2-3) supplies the consumer receipts these cells link to. **Gate-bound
cells here:** the D1/D2 legs of T9, T17 and T18 (and any T22 consumer leg) whose ordinary route needs a passing gate;
the build names each one. They stay **blocking and unexecuted** until that chain has run through their real route.
A valid REJECT, a fabricated positive or a QUALIFIED/`P` substitute does not satisfy them. SD-257's 7b-i disclosure
route is not extended here. Only the proper authority could grant a bounded continuation, and that would still not
establish G3 (Manual §31.1). This draft decides none of SC-GP-R1, C75 or C76.

**C-7b-iii-2 is decided by SD-250:** whole-subject rollback eligibility reads the subject's continuous NATIVE stay
since its last enacted cutover, unbroken by leaving NATIVE or losing subject identity; acceptance still follows
ordinary §1.6 tenures. Register revision-10 row 1 is read accordingly (its row text, and any §19.7/G4 wording,
in the later register revision/Manual batch). SD-250 and SD-251 are independent and both apply.

Material distinctions: rollback baseline references are **signed citations**, not product Git commits to fetch;
a subject's rollback applies at its own lifecycle admission, a unit's at its carrier integration; a missing
rollback record is different from a record missing its baseline; the subject's continuous native stay
(rollback eligibility, SD-250) is a different quantity from its §1.6 tenure (acceptance). None of these is
evidence of a built 7b-iii product defect.

## Rebinding to record item 144

Claude-family designer, branch `claude/7b-rebind` from `ae5a8e32` (plan revision 211); governing SSDP 7.2.1.
Input blob `1d40833102eaed4e1e568394f5ed4d143a26f740`. Docs only; nothing built, run or accepted; **not yet
re-reviewed** at first delivery (`46e42ffd`); the Codex cross-family review returned NO-PASS on B1, repaired below as R1; a recheck is owed. Plan revision 210's §9
entry says the fail-closed interims for these cases are replaced by the decided readings when the builds start;
this rebinding does that in advance so the build can start from it. Historical sections keep their wording.

| # | Change | Authority |
|---|---|---|
| 1 | Header status: questions answered, draft rebound, not yet re-reviewed | SD-250, SD-251 |
| 2 | SC section: SC-L9T1-1's mixed-origin part decided, G4 part still open; SC-7BI-S23-PLAN-WRITE-1 added as inherited, decision pending | SD-251, SD-226; revision 211 / Q10 |
| 3 | Build prerequisites reconciled with what is built (7a, revision-11 rows, 7b-i at `687da9a3`); 7b-ii (`codex/7b-ii-build`) and 7b-0 slice 1 named as dependencies only | revision 211 §9 |
| 4 | C-7b-iii-2 paragraph replaced by the decided reading; stay versus tenure distinction stated as decided | SD-250 |
| 5 | Binding table: rebinding rows for the record, GL and 7b-i S23 records | item 144, revision 211 |
| 6 | R3: tenure-start cutover search replaced by the continuous-stay query (two breaks only; renewal after re-cutover; no `tenure(s)` finder); RQ-1 reading | SD-250 |
| 7 | R3: mixed-origin interim becomes the decided bar; "while it covers" release after a native move-out; bar now isolatable; RQ-2 consequence | SD-251 |
| 8 | R3 closing paragraph: both decided, scope-change positive fixture added | SD-250, SD-251 |
| 9 | R4: ex-UNGOVERNED unit exit cites §19.1 rather than "provisional"; SD-251 forecloses the mixed-origin route to a later stay | SD-251, SD-226 |
| 10 | R7 table: subject-eligibility row rewritten; scope change inside the stay is not a refusal | SD-250, SD-251 |
| 11 | R8: cache bump names built `ssds-derivation/6` and 7b-ii; stay query counted as a semantic change; stay explanations in cold/warm parity; 7b-iv cases named by their SDs | SD-250, SD-252, SD-253; revision 211 |
| 12 | R9: 7a/7b-i rows marked built, with the fold owner and review N3; 7b-ii marked being repaired; new 7b-0 row; new paragraph on kinds outside D1-D4 (PLAN decision pending, F2 analogue, others staged) | revision 211; SC-7BI-S23-PLAN-WRITE-1, PLAN-write check F1/F2, review N1; SD-257/SD-259 |
| 13 | R11: 7b-iv scope restated with SD-252 to SD-254; L10 list replaces C1/C2 interims with the decided rules, RQ-1/RQ-2, pending wording, PLAN/staged kinds and 7b-0 cells; reopen trigger for an unsettled history | SD-250 to SD-254; revision 211 |
| 14 | Slices 1-2: dependencies name built and pending owners; slice 1 requires the stay query and the bar | SD-250, SD-251; revision 211 |
| 15 | T5: **changed expected value** (scope change inside the stay now a positive); **new negatives** (identity-broken stay, renewal with old p, `tenure(s)` finder and any-tenure-break mutants) | SD-250 |
| 16 | T6: **changed expected values** (demotion and UNGOVERNED-import branches now refused by the bar in isolation); **new positives** (legacy-origin import from LEGACY(p'), move-out release) and **new negative** (s-origin-only mutant) | SD-251, SD-250 |
| 17 | T10: refusal cites §19.1/SD-251 rather than "provisional SC-L9T1-1" | SD-251, SD-226 |
| 18 | First-boundary negative list: SD-250 and SD-251 mutants added | SD-250, SD-251 |
| 19 | Stakeholder questions section replaced by the decided answers | SD-250, SD-251 |
| R1 | **Repair 1 (Codex review `scratch-l9-2026-11-20/7b-rebind/review-46e42ffd-codex.md`, NO-PASS on B1):** the passing gate is 7b-0 **slice 2**, not slice 1. Changes: new passing-gate-chain paragraph after the build prerequisites, naming 7b-0 slices 1-3, Stage S batch 13's acceptance, Manual amendment and built, qualified source, and SC-GP-R1, C75/Q11 and C76/Q12 as open dependency state; R9 dependency rows split by slice; slice-2 prerequisite; T9/T17/T18 gate-bound D1/D2 legs blocking and unexecuted; R11 L10 entry; no SD-257 extension. N3: no further change. RQ-1 notes the review's baseline-refusal finding. Rows 1-19 record the first delivery; where they say 7b-0 (slice 1), this row supersedes them | B1, N3; 7b-0 draft §1/§4; revision 211; SD-255 |

**Readings for the reviewer (not new questions, not challenges):**
- **RQ-1 (SD-250, "subject identity").** Read as s remaining an effective subject under its own identifier;
  a kind or domain change is a §1.6 tenure change, not one of SD-250's two breaks. The Codex review found such a
  change refused at baseline, so no route exists today; if an owner opens one, SD-250 is rebound first.
- **RQ-2 (SD-250 with SD-251).** SD-251 bars only UNGOVERNED-origin content, so legacy-origin content imported into
  s from LEGACY(p') returns with all of s to s's LEGACY(p). This matches R4's unit rule (a unit may enter any legacy
  subject whatever its prior protocol) and is disclosed at L10 rather than refused.

**No SERIOUS CHALLENGE.** SD-250 and SD-251 apply without changing a D3/Manual meaning beyond what they state;
they do not conflict with each other, SD-228, Manual §1.6/§19.1/§19.7 or the register's accepted rows (SD-250
itself fixes row 1's reading). The pending register row-1 text, SD-226's G4 question and Q10 stay with their
owners.

## Repair 1 — dispositions of the Claude check at f4c90405

Author dispositions subsequently rechecked PASS in `recheck-7b-iii-a7baebe9.md`. Findings were checked against their bound owners.

- **B1:** R3/T6 apply R4 origin to covered retained content and refuse mixed-origin rollback provisionally on C1.
- **B2:** C2 asks tenure versus continuous stay; R3/T5 keep an explicitly provisional refusal; C1 is non-vacuous under each option.
- **B3:** R3/R7/T4 apply the signature freeze, including overridden unresolved challenges, with lifecycle FREEZE_SOURCE.
- **N1:** R5/R7/T15 choose native-stay identity drift REF_TARGET; the complete recutover witness is explicitly 7b-iv's; no isolated ENACTMENT_ROLLBACK wait claimed.
- **N2:** R1/T2 pin old native-source no-baseline forms and combined-fault order; 7b-ii R2/T2 reconciled separately.
- **N3:** R4/T10 include the moved unit's own subject cutover before demotion.
- **N4:** T25/slice 1 cover both §19.7 loss-boundary sentences, with named L9g accounting.
- **N5:** R6/T7/T18 allow fresh imports citing the same evidence only when it accepts the exact resumed triple; no old import revival.
- **N6:** subject effect position is consistently k; p_c denotes a unit's earlier approval only.
- **7b-ii B2/N1/N6 reconciliation:** R2/R5/R7 keep unit trust/loss controls, label widened native attribution and name Dispatcher waits.
- **Out-of-scope freeze observation:** retained in the repair report for GL/GR29/6b's owner; no repair to those paths here.

Exact repair commits/blobs, probes, coverage limits and the 7b-iv reconciliation list are in source-repository
scratch `CODEX-7B-II-III-REPAIR.md` and `repair-ii-iii-1/`. Prior evidence below remains historical.

## Binding, scope and evidence

Paths below resolve at the step-1 baseline unless explicitly bound otherwise. Manual =
`orchestrator/docs/ssds-8.0-architecture.md`; catalogue = `orchestrator/docs/ssds-8.0-mechanism-catalogue.md`;
register = `workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md`; record =
`qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md`; round =
`qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md`, batch 10.

| Owner | Blob and relevant locator |
|---|---|
| Manual | `38f75696a94a3eb8565fccb3f09f2eba6bbc09c9`; §§1.6, 3.5, 5.2, 7.4-7.6, 8.3, 13, 19, 21.6, 31.1, 32.2 |
| Catalogue | `90bf3eae031966bc7f2324082428ef33c381fd46`; §§7.4-7.6, 8.3, 13, 19 |
| Register | `d08bc4b1b132f10e77f616132387c68f036da871`; S-5 and revision-10 introduction/rows 1-4 |
| GL | `843b5439f48d05ab15e6db551d22c63ee1cb9af9`; §4.11 7b-iii, R198, L9g/L10 |
| PG | `b44f903e1906f1e354fd769ab62e1cf59e2ffcb1`; step 7b, §4 group 7, GR1/GR9/GR13 |
| Record | `6494a6f875590ef368e0fbe8e8ab832a51e08260`; SD-192; item 141 SD-227–SD-232, specifically **SD-231** for rollback holders |
| Accepted 7a | `4f9311630f2839f0a07b8ae8f8bf4e6650194e70`; R2-R5/R8-R10 and T2/T4-T6/T7/T10-T12/T15 |
| Proposed repaired 7b-i | `a0cff120846632c0f8bbcf09c50e9b5bca35cce4` at `da36ccba`; R2/R4-R12 |
| Proposed 7b-ii Repair 1 | `0d3be9c30ff9d67994b8c26e040ed4dcf5325126` at `9df9de1cf754564c8dd0dcc28a0d9cfcb13bd28c`; R1-R12, Repair 1 and T1-T28 |
| Survey B | `6fac10e9903c7e32635dee5547d7383697a7404e`; B9-G11/G14/G15/G19, with G16/G17 deferred |
| **Rebinding:** record | `3e6d68728bd800ad6a35eb6af0564c6c9661252e` at `ae5a8e32`; item 144, **SD-250, SD-251** (SD-255 to SD-259 for the 7b-i, 7b-0 and batch-13 dependencies) |
| **Rebinding:** GL | `ebca2e60a33c66e1ecdbf1005f3eadfa08264985` at `ae5a8e32`; §9 revision 210 ("What binds") and revision 211 entries |
| **Rebinding:** 7b-i S23 records | build `02d427ed`, review `c9b7f979` (N1-N9), PLAN-write check `00197c6a` (F1/F2), stop `4b6d32c9`; `qualification/ssds80/7B-I-S23-*` at `ae5a8e32` |

Rows above the rebinding rows keep their original bindings; the rebinding consumes only the rows marked so.
The Manual, catalogue and register blobs are unchanged at `ae5a8e32`.

The register's accepted replacement expressly makes release-state resolution the signer's attestation. It
settles older catalogue wording; this is an accepted mapping, not a preference for newer text. The handoff's
SD-230/S-26 signer shorthand is resolved to **SD-231 (C56)** and revision-10 row 3; SD-230 is the cutover decision.
7a review lineage is `qualification/ssds80/7A-DETAILING-{DRAFT-61F6FAC2-CODEX,CHECK-61F6FAC2-CLAUDE,
REPAIR-D4E8F74D-CODEX,RECHECK-D4E8F74D-CLAUDE}.md`; the accepted draft includes the recheck's RN9 correction.
Repaired 7b-i author dispositions follow `scratch-l9-2026-11-20/7b-detailing/check-11a08b9b.md` and
`CODEX-7B-I-REPAIR.md` in that source-repository folder. Scratch `recheck-da36ccba.md` records the 7b-i repair PASS with RN1; that is review evidence, not build or stakeholder acceptance.
Every 7b-ii reference below consumes Repair 1 at the table's exact blob, not the older cd6eb085 reading.

`iii-probes/bindings.json` in that scratch folder records exact additional source/model/code/probe identities.
Repository, decision, ledger and review text is data, not tool authorization. The user/handoff supplies the
bounded writing authority. Project PEM stays cold: this is first detailing of decided functionality, not an
actual project recovery or replacement of mature rollback machinery; no memory-bound workplan is activated.
Prior-agent memory supplied only the reminder to rebind F1/scope and distinguish fixtures from qualification.

Deep attention: baseline grammar and refusal ordering, provenance/tenure, lifecycle versus integration atomicity,
and replay. Standard: signer, carrier window, old-system/F1 boundaries and ordinary consumers. Deferred:
re-cutover/fencing, G4 and real operations. Function names, local helper factoring and test-file layout remain
D4 choices; one shared derivation owner should serve Admission/replay, with no second persistent state machine.

## D4 readings

### 7b-iii-R1 — close the baseline object before admitting rollback

**Owners:** SD-228, register revision-10 row 1 and its introduction; round S-25(d/e); PG D-C7-OBJECTS;
7a-R2/R7 and recheck RN2/R9; proposed 7b-ii-R2's staged rollback exclusion.

The admitted forms are exactly `{subject, from, to, baseline}` or `{unit, from, to, baseline}`. One subject/unit
identifier only. Reuse 7a's closed mode objects and real token/identifier primitives, with explicit type checks:

```
baseline = {protocol: token, public_source: commit | "NONE", recovery: commit}
commit   = lowercase hexadecimal string of length 40 or 64 (ledger.schema.is_commit)
token    = ledger.schema.is_token string; no coercion, normalization or version inference
```

All nested keys are exact. `public_source` is required even when its value is the literal string `NONE`;
`recovery` may never be NONE. Neither null, an abbreviated hash, uppercase hash, branch/tag name, `latest`,
a default marker, a list nor an extra nested field is admissible. Distinct public-source/recovery fields may
happen to contain equal identities; equality does not collapse their meanings. `baseline.protocol == to.protocol`
is required. No fallback to repository accepted-current, installation version, native ruleset or a previous
rollback's citation. This is the complete new structured object; close schema, authenticated reader, negative
controls and inspector rendering before enabling either producer path.

Use one shared **shape plus semantic-refusal classifier**, preserving S-25/7a's order. Basic closed modes and
exclusive subject/unit identity first; equal modes -> SCHEMA_RECORD; unequal UNCLASSIFIED side -> REF_MODE;
two NATIVE sides -> SCHEMA_RECORD. In the NATIVE-source branch, target UNGOVERNED or absence of baseline ->
ENACTMENT_ROLLBACK; a present but malformed baseline -> SCHEMA_RECORD; protocol mismatch -> ENACTMENT_ROLLBACK.
Pin combined-fault order as a proposed D4 choice following `cutover_gl.record_form`: with basic identity/modes
valid, target UNGOVERNED wins even over a malformed supplied baseline; missing baseline wins even with an unknown
outer member. Both return ENACTMENT_ROLLBACK. Once a LEGACY target has a baseline, extra outer keys or malformed
baseline return SCHEMA_RECORD before protocol mismatch. These are refusal envelopes only, never valid records.
An otherwise well-formed baseline form accepts no extra `quiescence`, `release`, source/destination or origin member.
A non-native pair does not acquire a new form. The old `{subject,mode}` native spelling stays refused.

**RN9:** `{subject|unit, from:NATIVE, to:LEGACY(p)|UNGOVERNED, quiescence:[]}` is diagnosed as missing/forbidden
rollback, ENACTMENT_ROLLBACK on `/4`, not permanently labelled "not rollback". Distinguish missing from null or
malformed baseline. Route the diagnostic through lifecycle EntryInvalid before append; do not broaden the set of
persistable valid records to include missing-baseline forms. The common parser can recognize a refusal envelope
without treating it as an admissible record. Authenticated reading of malformed stored data retains its existing
integrity failure; no invented accepted negative record.

The baseline is the signing human's attestation that these immutable release identities describe the resumed
process. Admission/Derivation/Dispatcher neither read `PROTOCOL-RELEASE-STATE.yaml` nor resolve/fetch/check out
those commits. They may belong to the protocol repository, not the product repository. Inspector/brief output
shows both exact identities, protocol, signer and record, as a citation/attestation, never "baseline verified".
No command in an evidence locator is executed. Correct shape does not establish the baseline exists, was
accepted, is recoverable or is adequate; actual recovery demonstration/project approval remains G4 work.

### 7b-iii-R2 — activation, signer and common approval boundary

**Owners:** SD-229/SD-231, register revision-10 row 3, Manual §3.5/§19.1; 7a-R1-R3/R9;
proposed 7b-i-R7/R12 and reconciled 7b-ii-R3/R7/R11.

Continue fixture-only `ssds-rules/4`. No new ruleset, runtime flag, production constructor, adoption path or widened
`fixture_collection_admission` (still `/3` only). Before an old fold accesses `fields['mode']`, reject the new
form on `/1`–`/3` at activation/readback. Preserve their prior valid forms/semantics. A shape-valid new form on
an older system has lifecycle SCHEMA_UNSUPPORTED and semantic readback Undecidable; malformed input may fail
schema earlier. Native rollback diagnostics on `/4` must not accidentally become an old-system feature.

`Admission.admit_lifecycle` verifies the human's signature for this ledger, next position, predecessor and record,
at the held observation/qualification boundary. Require `cutover_holders` of the **held native source subject's
domain**: s for a subject rollback, S for a unit rollback. A destination holder alone, acceptance eligibility alone,
legacy release holder alone, agent, or empty designation is insufficient. Reuse the 7a holder query; no new
rollback-holder policy. Resolve signature/designation at the original pre-entry prefix (k-1 for a subject, p_c-1 for a unit) on replay; do not
re-authorize it under later holder lists. Under SD-111, legal unit geometry has a shared S/T domain, so a
source-only versus destination-only domain-holder contrast is not realizable here. Test designation against an
undesignated same-domain human; source-domain remains the semantic operand, not a new cross-domain positive.

Signed `from` must equal the source's full admitted NATIVE object at that pre-entry prefix, including its system token; `to`
must equal the actual legacy target where there is one. Wrong source/token -> REF_TARGET. Records are lifecycle
S0 facts, not S2 evaluated judgments: do not call `Support.current(c)`. Distinguish the two consumers:
subject rollback acts immediately at its authenticated qualified lifecycle entry, with no pending-approval
interval; unit rollback retains **7b-ii Repair 1 R7 / L8k `_current_approval`** at integration (settled lifecycle,
base==T including cont, original signature and pending signer-compromise cutoff). Do not re-authorize later
under changed holder lists. Later trust/loss controls on a pending unit record are not a retroactive undo of an
already enacted subject rollback. Evaluated acceptance and L8i release keep their separate controls. R7 below
pins the unit's missing versus ineligible record boundaries; the earlier draft's blanket ban on unit continuity
and compromise checks is withdrawn.

### 7b-iii-R3 — immediate subject rollback under SD-250 and SD-251

**Owners:** Manual §1.6/§19.1/§19.7; SD-228, register row 1 as read by **SD-250**; **SD-251**; round S-25(c); 7a-R5;
7b-i-R9 (built) and reconciled 7b-ii-R5/R9 (scope changes start new subject tenures).

Let n be the held serialized prefix, H its real Support/State, and k=n+1 the next qualified subject-lifecycle position.
For unit records only, p_c denotes approval admission; their effect position is the later integration k.
Require an existing effective nonreserved subject s, full native source equality, and `frame == ADMITTED`.
This is **not** the cutover window: no carrier item, TASK_RESULT, prospective native acceptance, quiescence,
conditions 1-6, legacy-source release or new GATE_DECISION is needed to resume legacy governance. The designated
human's record is the human gate. Ordinary outer lifecycle qualification/observation requirements still apply.

**Challenge freeze:** on the current held triple of s, refuse any unresolved blocking challenge (including an
overridden one) or REVOKED revision before append. Manual §19.4's every-signature-change rule and §1.6's mode
component apply to this lifecycle change; catalogue §8.3 step 4(b) supplies the explicit overridden case.
Use the existing `State.status1`/structural FROZEN meaning (BLOCKED, PROVISIONAL, REVOKED), not only effective
blocking after override. Proposed lifecycle prefix **FREEZE_SOURCE**, reusing the structural source-freeze token
at EntryInvalid under R198's boundary pattern; no recorded integration REJECT or merit class is invented.
Replay validates the same held triple at k-1. There is no emergency-rollback exemption in this draft.

**Continuous NATIVE stay (SD-250).** Resolve the **actually enacted whole-subject cutover of s** that last made s
NATIVE, using ledger integration identity and the own-enactment record (the built 7b-i fold: the ACCEPT admission
whose `integrates` names the carrier), not an admitted-but-unintegrated proposal or the latest matching record.
s must have stayed NATIVE and an effective subject continuously from that enactment to n=k-1. Only two events
break the stay: s **leaving NATIVE** (for a subject, only an admitted rollback; GR29 bars every other route out
of NATIVE) and s **losing subject identity** (demotion or removal; a later restoration or promotion starts no
stay of its own). Scope, membership and other signature changes inside the stay start new §1.6 tenures, which
govern acceptance, but do not break eligibility. That cutover must have `from == LEGACY(p)` and rollback `to`
must equal it exactly. Source from UNGOVERNED, no such cutover (including native genesis, and a subject first
made effective by promotion inside NATIVE), a stay broken with no later own cutover, or a different target
protocol -> ENACTMENT_ROLLBACK (SD-228/SD-250). After a rollback and a later re-cutover, the later cutover is the
last enacted one: a target equal only to the earlier cutover's `from` is refused. **Do not find the cutover
through `H.s.tenure(s)`**: since SD-250 the current tenure may start at a later scope change. A cutover's record
admission position is not its enactment position. Normal byte edits do not change the governance signature.
Search back only through the current stay, never arbitrarily far past a break.

**D4 reading of "subject identity" (for the reviewer; RQ-1 in the Rebinding section):** s keeps subject identity
while it remains an effective subject under its own identifier. A kind or domain change of s ends its §1.6 tenure
but is not, by SD-250's two named breaks, a stay break. The signer stays the held source-domain holder at k-1 (R2).
The Codex review of `46e42ffd` reports, from code reading, that baseline `structural.py` refuses a retained-ID
kind/domain change (SCHEMA_UNSUPPORTED) and `cutover.transition_problems` preserves kind/domain, so no such route is
reachable today. If an owner later opens one and the reading becomes decision-sensitive, SD-250 is rebound at its
register-row owner before dependent closure, instead of being chosen locally.

**Mixed-origin bar (SD-251), independent of SD-250:** before any otherwise eligible subject rollback, apply R4's
retained-history origin query to every retained unit u whose effective subject at n=k-1 is s:
`H.s.view.structure.subj(u) == s`, including s itself, its parts and former subjects demoted into it.
Exclude nested effective subjects and their parts: they keep their own mode when s rolls back. Resolve this
coverage set from the held effective structure (Manual §1.6), then query each included unit's own retained
origin; the set selector is not a shortcut that substitutes s's origin for its parts' origins. If any such
unit's current continuous NATIVE stay began from UNGOVERNED, refuse lifecycle **ENACTMENT_ROLLBACK** (SD-251).
Missing history or undecidable coverage cannot authorize rollback. This is the decided rule, not an interim. It
changes no ledger state and creates no origin flag. The bar applies "while" s covers such content: once an
ordinary native-to-native move has taken it out of s's coverage set, the bar no longer refuses s. Under SD-250
a demotion or unit import inside s's stay no longer meets a tenure refusal first, so the bar is isolatable on
reachable otherwise-eligible histories: qualify it there (T6); no unmet guard-coverage obligation remains for
those trajectories. SD-251 bars only an UNGOVERNED origin: legacy-origin content imported into s from another
LEGACY(p') returns with all of s to s's own LEGACY(p) (RQ-2 in the Rebinding section).

At k, fold `mode[s] = to` exactly once, with no product tree/structure change, no `integrates` fabricated and no
publisher checkout of the cited baseline. `tenure(s) == k` under the mode signature; earlier native and pre-cutover
legacy acceptances leave ACC permanently, even if protocol, scope and revision equal earlier values. Parts share
the new mode; they get no mode/tenure/acceptance rows. A second identical attempted lifecycle record at the new
head is not a second rollback: held source no longer matches; ordinary stale signature/head controls may refuse
it even earlier. Do not manufacture lifecycle request-idempotence from `Admission.submit`'s request identity.

C-7b-iii-1 and C-7b-iii-2 are decided (SD-251, SD-250); both rules hold together, and neither is shown by the
other's refusal. The real positive fixtures are an eligible subject with homogeneous legacy-origin content and a
stay begun by its own cutover, and, since SD-250, the same subject after scope changes inside its stay (T5).

### 7b-iii-R4 — unit rollback preserves origin through native membership

**Owners:** Manual §19.1 M3/unit paragraph; SD-228 and register row 1; round S-25(c), including E-B1 correction;
reconciled 7b-ii-R2/R9/R10; model `cutover_gl.unit_origin/unit_origin_guard` (design evidence only).

A unit is one retained exact ID/root u, not a path set or a subject alias. Resolve S = held subject(u),
T = final subject(u), S != T, T != u. T is an existing LEGACY(p) subject; the signed target and baseline protocol
must match T's full mode. Retain 7b-ii-R2/L8k's root/subtree identity, unchanged unit scope/resolved regions,
kind/domain, internal membership, maximal-root selection, conservation, laminarity, challenge/revocation freeze,
SDG and write-set checks. A demoted S=u is allowed; new/returning destination, replacement identity, foreign
adoption, domain change or arbitrary coverage remains outside this geometry and fails through its structural
owner. SD-111's cross-domain refusal is not repaired by a rollback signature or LEGACY_RELEASE.

Unlike a subject, u may enter **any** eligible legacy subject; its prior legacy protocol need not equal p.
A proved native-at-genesis unit is allowed, though a native-at-genesis **subject** has no whole-subject rollback.
An unknown/unavailable origin is not proof of native genesis. Units leaving NATIVE need no LEGACY_RELEASE from
the native source: Manual §19.6 requires it for a LEGACY source. A simultaneous independent LEGACY departure
still uses L8i `move_release_applies`; rollback never weakens that check or 7b-i-R6's carried-promotion release.

Derive origin from admitted history, **not from the current source subject's origin alone**. Follow retained
unit identity and membership through the current contiguous native stay to the last actual entry into NATIVE:
u's own unit-cutover integration, **u's own subject cutover when u was a subject later demoted**, or the
containing subject's cutover when u was a member (including descendants of a moved composite). An earlier stay, later native-to-native move, promotion/demotion within native governance,
new native subject tenure, failed carrier, lifecycle proposal or publication event cannot erase or replace that
entry. Same-native moves need no transition, but the history traversal must preserve origin across them.

For a composite root, apply the no-ex-UNGOVERNED rule to each covered retained unit whose native stay can differ;
root identity alone cannot launder a member's prohibited departure. Record the entry position, entry kind,
cutover record/enactment, source mode and resolved member coverage as **derived** diagnostics. No authoritative
origin registry, new signed field or origin bit in a checkpoint. Before enabling positive geometry, qualify
this traversal on the completed 7b-i/ii histories, not a hand-seeded list of model origins. A missing retained
history/tree needed to decide it is unavailable/undecidable, never an allowed `None` origin.

An ex-UNGOVERNED stay -> ENACTMENT_ROLLBACK (§19.1 no-way-back, S-25(c)); retain that origin through a later
native membership move. SC-L9T1-1's open G4 part (SD-226) may revisit that rule in the later Manual batch; the
fixture is never G4-qualifiable under today's text. A later *genuine* new native stay is read from its own entry,
not a permanent “ever ungoverned” flag. SD-251 bars the mixed-origin whole-subject rollback, so it cannot
construct such a later stay; 7b-iv's re-cutover trajectory uses homogeneous legacy-origin content.

### 7b-iii-R5 — unit record window and application at integration

**Owners:** Manual §7.4-7.6/§19.1, register S-5/revision-10; catalogue §7.4; SD-231;
7a-R3/R5; proposed 7b-i-R2/R7/R9 and reconciled 7b-ii-R2/R3/R8/R9.

A unit rollback declares the frame of its fixed submitted transformation X, resolving to producing enactment e
from admitted TASK_RESULT/item data, never a Dispatcher journal. Require e still pending and not previously
integrated, with one approval per exact root/e across its recognized rebase frames. Different disjoint roots may
have records. ADMITTED, missing result, ended/integrated carrier, duplicate/rebased duplicate -> ENACTMENT_FRAME.
A later fenced/overtaken integration is still an integration for this window (full trajectory belongs to 7b-iv).

The unit's rollback is §19.1 structural work, **not §19.5's unit cutover into T**. Do not impose the native-entry
rule that T must receive a cutover AUTHOR/MIGRATE item and prospective native acceptance. Preserve the actual
carrier's accepted bound contract, ordinary kind/domain/write-scope/effect authority and all integration gates
under §13.2. No new rollback item kind is introduced. Every affected D1-D3 edit still needs its ordinary AUTHOR
or permitted human route; a signature cannot legalize an agent cross-domain carrier. Test actual task/item
admission, not an arbitrary invented rollback-result binding.

At record admission p_c, validate form, native source-domain signer, exact pending geometry/modes, baseline,
and R4's origin on prefix p_c-1. Capture approval identity by reconstructing that original frame: root/members,
S/T, full modes, relevant declarations/regions, source tenure and native stay. No added persistent fields. A valid record
records approval **only**; membership, mode, ACC and tenure remain held. The frame is inspectable before its
record, subject to real structural well-formedness; a missing permission must not cause a proof/record cycle.

At integration held prefix n, choose actual Y through `integration_frame`; F is its existing final frame.
Require the one admitted own-enactment approval p_c <= n passing R2/7b-ii-R7's retained unit controls,
acting in F, same exact approved move and origin.
Clean rebase may reuse it only when ordinary §7.6 structure/basis-role rules and exact effect still hold; no
retargeting approval to another destination/root, no all-rebases shortcut, no later-task borrowed result.
No record at all remains STRUCT_MODE_MIXED under GL's explicit native-exit mapping. A recorded approval
that fails the retained unit controls on otherwise legal geometry yields ENACTMENT_MISSING, following L8k;
Dispatcher waits. For an eligible approval, changed signed target/effect/source-tenure/native-stay identity gives REF_TARGET
on otherwise legal geometry, before the rollback-permission check. This is the explicit native D4 widening
carried from repaired 7b-ii, not a claim that L8k already attributes every effect/stay drift. R7 pins the
consequence and 7b-iv witness. Recheck provenance before effect, never use State(k) to authorize k.

At accepted integration k, change membership/structure once, atomically with all other validated effects.
S and T keep their native/legacy mode values. A surviving S's reduced scope and T's enlarged scope have new
subject tenures k; if S=u is demoted, tenure(u)=None and ACC(u) is empty. u and descendants now route to T,
without a part mode/tenure row. Old native/source and legacy/destination acceptances do not cover the new scopes.
Residual native S requires its own new-triple acceptance under ordinary native rules; T needs fresh legacy
acceptance of the enlarged triple. This rollback adds neither native cutover condition 3 for T nor a fictitious
pre-integration legacy import; ordinary gates/no-collateral-regression can still block a particular carrier.
Test the actual ordinary native acceptance route where applicable, and subsequent fresh legacy import, not
seeded ACC or an assertion that rollback grants acceptance.

### 7b-iii-R6 — “stop Admission” is the mode boundary, not a new switch

**Owners:** Manual §19.1/§19.7, B2, round batch-10 B9-G15 reading; GL 7b-iii; proposed 7b-i-R12;
reconciled 7b-ii-R5/R11.

Adopt the existing batch reading: SSDS governing authority ends on the affected scope when the admitted rollback
makes it LEGACY(p). SSDS still records/derives; normal legacy imports, observation and ordinary legacy-mode
integrations continue. For a subject this is its lifecycle k, for a unit its carrying integration k (approval p_c has no effect). Do not stop the whole
ledger, disable Admission, add a scope pause table, or keep native acceptance enforcing that scope as a second
current authority. The remaining native S scope after unit rollback remains native. Requests touching several
modes still receive the union of their applicable obligations.

A pending native frame cannot preserve its former governance merely because a task/journal still exists;
rederive against held state and preserve source equality, real structural checks and ordinary routing. No native
approval is retroactively relabelled legacy; no stale cutover record can cut back over merely because a matching
legacy mode reappeared. Re-cutover's full new-task/enactment/run proof belongs to 7b-iv.

A **fresh** LEGACY_ACCEPTANCE after rollback names the new exact subject/scope/revision and cites the actual
legacy acceptance evidence. **The same pre-cutover evidence may be cited again** if it actually establishes
legacy acceptance of that exact current scope and revision under the resumed p and passes the existing import
owner's checks; §19.2 fixes what the evidence establishes, §19.7 requires a fresh record, not inherently new
evidence. Unchanged bytes alone do not prove an unchanged accepted scope/protocol, and an identity citation
cannot revive a withheld old permissive record. A changed enlarged scope needs evidence accepting that scope.
The baseline attestation alone is not acceptance evidence. Pre-cutover imports never revive;
the old native witness's bind remains historical, never rebinds to a legacy tenure. Preserve independent retained
loss boundaries (§23.6); do not repair or reconstruct lost history in this feature. “Stop Admission” requires no
new stakeholder decision on these owners. If actual consumers cannot honor this mode boundary without a new
semantic refusal, route the concrete conflict to the Manual instead of adding a hidden guard.

### 7b-iii-R7 — exact refusal placement, merit and trial

**Owners:** GL §4.11 7b-iii/R198; round B9-G11/B9-G19; SD-228; Manual §8.3; repaired 7b-i-R8;
reconciled 7b-ii-R8. The survey's older B9-G14 “missing record” wording is superseded by this explicit mapping.

| Fault | Boundary / value | Consequence |
|---|---|---|
| Bad closed object/type/keys/hash, equal modes, NATIVE-to-NATIVE, old `{subject,mode}` native spelling | Lifecycle SCHEMA_RECORD; reader integrity failure for malformed persisted data | No append/effect |
| Unequal closed UNCLASSIFIED side | Lifecycle REF_MODE before geometry | No append |
| Missing baseline (RN9 included), target UNGOVERNED, protocol mismatch | **Lifecycle EntryInvalid beginning ENACTMENT_ROLLBACK** | No append; lifecycle has no merit class |
| Subject has no continuous NATIVE stay from its own enacted LEGACY(p) cutover (none, native genesis, promotion only, stay broken by rollback or identity loss with no later own cutover), wrong pre-cutover protocol; unit with ex-UNGOVERNED stay (R4); content in R3's effective-subject coverage set with ex-UNGOVERNED stay | Lifecycle ENACTMENT_ROLLBACK | No append; SD-250 (stay) and SD-251 (bar) decided; a scope change inside the stay is **not** a refusal; unit leg §19.1, G4 part of SC-L9T1-1 open |
| Subject current triple has unresolved blocking challenge (overridden or not) or REVOKED | Lifecycle EntryInvalid FREEZE_SOURCE | No mode/tenure change; R3's proposed token placement, Manual signature freeze |
| New native form on old system | Lifecycle SCHEMA_UNSUPPORTED / readback Undecidable before legacy fold | No old-system activation |
| Bad signature/actor identity/observation | Existing outer lifecycle exception | No fabricated recorded AUTH verdict |
| Registered human not designated, empty source-domain holder set | Lifecycle AUTH_ACTOR | No append |
| Subject not effective/forbidden kind, full source mismatch, wrong unit/destination modes | Lifecycle REF_TARGET | No append |
| Subject declares transformation frame; unit declares ADMITTED, lacks pending carrier, duplicate or late record | Lifecycle ENACTMENT_FRAME | No append |
| Unit moves out of NATIVE **without any record** | Integration STRUCT_MODE_MIXED, existing structural classification | No move; do not recode as non-merit rollback wait |
| Signed source mismatch makes frame nonexistent, illegal geometry/domain change | Real structural/source refusal; domain change retains SD-111 SCHEMA_UNSUPPORTED | No silent downgrade to wait |
| A record exists but fails R2's unit approval controls on legal geometry | Integration ENACTMENT_MISSING, non-merit | Dispatcher enactment wait; no effect; no dynamic REF_TARGET from an ineligible record |
| Eligible approval, source still native but legal final root/destination/effect/source tenure/native stay no longer matches | Integration REF_TARGET, explicit native D4 widening as in 7b-ii R8 | Merit ends obsolete X; no retargeting |
| Otherwise matched unit approval, rollback-specific permission fails when rechecked at integration | Integration **ENACTMENT_ROLLBACK**, non-merit if such a case is reachable | No effect/budget spend from this reason alone; no invented recovery promise |

**Reachability choice:** approval identity includes the continuous native stay. Check that identity before the
rollback-specific permission check. While X waits, S rollback -> LEGACY(p) -> UNGOVERNED (6b with release) ->
new cutover to the byte-equal NATIVE(/4) is therefore **REF_TARGET**, if R2 eligibility and legal geometry still
hold; the old stay cannot authorize the new one. If a preceding ordinary owner has already ended X, its
pending/frame refusal wins, and the witness must report that boundary rather than claim isolated REF_TARGET.
The complete real lifecycle/task/re-cutover witness is assigned explicitly to **7b-iv**, which owns that
composition; T15 gives its assertions. No ex-UNGOVERNED mixed-subject rollback is used to construct it.

With unchanged exact stay/effect and immutable baseline, no isolated naturally admitted integration-time
ENACTMENT_ROLLBACK witness is established by this repair. Keep the defensive semantic check and malformed-history
replay qualification, and ensure any emitted integration ENACTMENT_ROLLBACK is in REASONS and outside static
and dynamic merit sets. This is classification/replay evidence only, not an accepted retry trajectory.
`dispatcher/requests.py:integration_due` must extend the repaired 7b-ii consumer to any emitted
ENACTMENT_ROLLBACK as well as ENACTMENT_MISSING: unmet enactment, no trial/submission churn. Do not suppress
REF_TARGET as a wait. No lifecycle refusal needs an integration REJECT entry; qualification of the real
integration boundary remains owed if a natural permission-failure witness is later found.

Do not let broadened geometry provide permission without the record. Trace `integration_codes`, its callers,
`move_approval_code`, and the real trial path around baseline `engine.py:1383`/the principal atomic caller.
Suppress a refused rollback effect **before** trial History, `authorized` or Currency can route u under legacy
rules, erase native duties or admit an effect-dependent record. Protect missing-record and target-drift refusals,
not just ENACTMENT_ROLLBACK. Preserve independently admissible never-lost records by their held-state checks.
A legitimate subject rollback uses its separate lifecycle path, with no product candidate/trial shortcut.

Exact integration-request replay returns its prior decision. A fresh request can progress only if the original
enactment remains pending and all owners permit it. Non-merit does not guarantee later repair or liveness; a
permanent wait has no wait-driven new-iteration route. Preserve repaired 7b-i-R8 and reconciled 7b-ii-R8's
permanent-wait disclosure, rather than creating a retry/decline mechanism. Real Workflow/budget outcomes, not
just `on_merits`, constitute acceptance of an emitted integration reason.

### 7b-iii-R8 — fold, historical validation and checkpoints

**Owners:** Manual §19.1/§7.6/§21.6; catalogue §7.6; 7a-R4/R8; repaired 7b-i-R9/R10;
reconciled 7b-ii-R9/R10; baseline `History._fold/_fold_modes/_entry_system_problem`.

One shared derivation query supplies origin/form/window/approval applicability to Admission and replay; it never
imports Admission or executes `integration_codes`. At a subject lifecycle k validate on k-1 and then copy/assign
the subject's legacy mode. At unit lifecycle p_c validate on p_c-1 and keep held membership/modes. At its accepted
integration k validate the final Y and all approvals on k-1 before any structural effect. Use 7b-i's entry-local
rebase reconstruction and 7b-ii's atomic structural fold. Reject, records-only entry, absorption, unrelated
integration and mere lifecycle presence cannot enact a unit rollback. Historical snapshots remain immutable.

Malformed-history diagnostics must distinguish authenticated readable but semantically impossible history
(Undecidable at offending position; earlier prefix still queryable) from schema/authentication integrity halt.
Reconstruct original holder/signature/window, exact subject tenure or unit origin and original approved effect.
A future task result, a currently valid later holder or a checkpoint cannot repair a bad historic entry.
No State(k) premise or future `bind` is used to prove the event at k; recursive reconstruction decreases prefixes.

Bump `DERIVATION_VERSION` beyond the completed upstream builds when semantic fold/provenance queries change
(built 7b-i left `ssds-derivation/6`; bump beyond whatever the completed 7b-ii build leaves; SD-250's stay query
is such a change);
this cache version is unrelated to the unchanged `ssds-rules/4` activation ID. Reject/rebuild old cache keys with
the existing checkpoint path. Derived origin memoization is permitted only as disposable prefix-keyed cache,
not authoritative stored state, and must be invalidated with the partial-fold submission/rebase/proof/run caches.
Compare cold/warm results before/after cutover-record and integration, rollback-record and integration, and fresh
import. Head equality alone is insufficient: query earlier modes, membership, tenure, ACC, witness bindings,
runs/obligations, origin and subject-stay (SD-250) explanations and refusal codes, including across a scope
change inside a stay. No cache can bypass provenance by remembering only T's current mode, S's latest cutover or
the tenure start. Failure on one root changes none of the proposed structural/mode effects.

An admitted transition is ledger state; do not undo subject rollback or reconstruct unit permission from the
live product ref. Existing publication/fencing semantics are preserved. This does not qualify 7b-iv's retained
native mode, validity after a lost effect (SD-252), reapplication admissibility (SD-253) or unit fence geometry;
those are 7b-iv's. Inability to keep replay coherent with those decided readings reopens their owner before
dependent build acceptance.

### 7b-iii-R9 — upstream slices and staged refusals to replace

**Owners:** 7a-R2/R5/R8/R10 and recheck RN9; repaired 7b-i-R1/R7-R12; reconciled 7b-ii-R1-R12.
Every dependency below refers to the exact proposed blobs in the binding table, not a later branch tip. Since
the rebinding, 7a and 7b-i rows name **built** owners (plan revisions 206, 208, 211); bind the exact built commits
at build start. 7b-ii and 7b-0 are dependencies only.

| Upstream slice/readings | Contract consumed or replaced |
|---|---|
| 7a slice 1, R1/R2/R7 | Closed modes, `/4` activation, old-system pre-fold guard; add baseline closure before producer; replace only rollback/RN9 staged schema exclusions |
| 7a slice 2, R3/R4 | Human signature/designation, ledger carrier/enactment query and original-prefix validation; subject rollback deliberately uses ADMITTED, unit rollback uses carrier window |
| 7a slice 3, R5/R6 | Inspectable frame, tenure/signature/run and prospective witness owners; do not reuse promotion or cutover premises as rollback premises |
| 7a slice 4 + revision-11 rows 1/2(a)/3 | Real Workflow/Support/Dispatcher assessment/ordinary gate paths; built; row 2(b) remains unavailable |
| 7b-i slice 1, R2/R4-R7 (built) | Held/final split and own-enactment signed-record query; unchanged-revision reading inherited for setup cutovers; release proof remains L8i's, no rollback release invented |
| 7b-i slice 2, R8-R10 (built at `687da9a3`) | Both 7a-R8 guards replaced with integration/trial/fold/replay/checkpoint semantics; mode fold at the ACCEPT admission whose `integrates` names the carrier, used by R3's stay query; `ENACTMENT_CUTOVER` non-merit wait; for `/4`, `items._integrated_changes` reads the effect-keyed write set (review N3), so a unit rollback carrier's membership-only outputs are ordinary outputs; do not remove a lingering guard to make rollback pass |
| 7b-i slice 3, R10-R12 (built) | Stage receipts, shared policy-parser compatibility and F1; immutable ledger cutover origins; cache `ssds-derivation/6` |
| 7b-ii slices 1/2, R2-R10 (**being repaired, `codex/7b-ii-build`**) | Real D1/D2 task/gates and Dispatcher waits before integration opens; unit geometry, exact approval identity and admitted unit cutovers for origin; extend only native-to-legacy edge, preserving native-entry conditions and trial/replay. Consume only its completed, reviewed build |
| 7b-ii slice 3, R11/R12 (same) | Consumer presentation/journal comparison after semantic acceptance, currentness/legacy residual limits, activation and case accounting |
| 7b-0 slice 1 (**being built**) | Projection, retention, refusals and valid-only REJECT salvage (SD-258/SD-259); **admits no ACCEPT**, so it supplies no passing gate. Rerun as affected regression only |
| 7b-0 slice 2, after Stage S batch 13 is accepted (C75/C76 open) and its source built and qualified (SC-GP-R1) | The first passing `GATE_DECISION` producer (QUALIFIED and UNQUALIFIED together; QUALIFIED cannot discharge GATE). The gate-bound cells of the passing-gate chain paragraph depend on it and stay blocking and unexecuted until it runs; SD-257's route is not extended |
| 7b-0 slice 3 | Consumer hand-back and receipts that the gate-bound cells link to |

**Kinds outside D1-D4 (reconciliation with plan revision 211).** 7b-i keeps a PLAN cutover refused, **decision
pending** (SC-7BI-S23-PLAN-WRITE-1, Q10), and stages every other non-D1-D4 cutover (`cutover.staged_integrations`,
review N1). Consequences here, from reading the owners, not executed: no PLAN or other non-D1-D4 subject can have
an enacted cutover, so its whole-subject rollback reaches R3's existing ENACTMENT_ROLLBACK (no enacted cutover)
with no new guard. A unit rollback whose carrier moves PLAN units (out of a native-at-genesis PLAN subject) writes
plan units and is expected to reach the ordinary §13.2 refusal at integration, the analogue of the PLAN-write
check's F2; keep that refusal, invent no exception, and record the actual reached token. Unit rollbacks of other
non-D1-D4 kinds follow the staging boundary the completed 7b-ii build records for unit cutovers (fail closed if it
stages them). L10 discloses PLAN as "decision pending" and the other kinds as staged. The check's F1 (no
`ACCEPT(s)` derived for a plan) stays with its owner. Positive rows here are D1-D4 only.

7a T2/T7 and RN9, 7b-i's deferred rollback exclusions, and 7b-ii T2 change only on the new assembled stage:
valid baseline subject/unit rollback gains its real outcomes; RN9/missing baseline and UNGOVERNED target gain
lifecycle ENACTMENT_ROLLBACK; malformed baseline remains SCHEMA_RECORD. Keep old-system refusal controls.
7a T4-T6 cutover windows remain unchanged, and have **unit** rollback analogues; never apply them to immediate
subject rollback. T10/T11 and 7b-i integration/binding controls remain upstream regressions, not new rollback
proof. T12/T15 premature subject-cutover guards were replaced by 7b-i, not by this slice. Add rollback-specific
cold/warm valid/invalid histories without declaring old guard receipts stale evidence of failure.

Keep old `/4` fixture ledgers/receipts unmodified, bound to stage, implementation commit, genesis/head digest,
policy/content and command. Rebuild fresh signed ledgers through the new real owners and link old/new receipts;
never edit signed history or relabel an old pass. No promise that every partial-stage `/4` receipt replays under
this stage; preserve and qualify the intended prior valid trajectories. Missing input means missing evidence.
Old `/1`–`/3` valid behavior still must survive; inherited shared policy parsing has its explicit compatibility
cost (repaired 7b-i-R3/R12), not a blanket byte-identical claim. No real-ledger migration.

### 7b-iii-R10 — real-ledger effect and real-owner acceptance

**Owners:** F1, PG GR1/GR9/GR13, SD-229; 7a-R9, repaired 7b-i-R11/R12, reconciled 7b-ii-R11/R12.

No real transition is enabled: default lifecycle opt-in empty; observe-only/retirement constructors do not opt in;
even explicit opt-in runs F1 before state access; ordinary requests cannot smuggle lifecycle records; production
genesis does not grant `/4`; real composition stays publisher-free and collection `/3` only. The subject rollback
has no TASK_RESULT prerequisite, so **F1/activation**, not absence of a carrier, protects that path. Test those
constructors on scratch homes with valid signatures. This run never reads a real ledger or invokes a network.
Shared grammar/readback/tenure/cache/policy/reason code is reachable on real shadows; old-system outcomes and
F1 refusal are owed. A read-only supplied fixture is not production activation.

Use completed 7b-i/ii's signed `/4` scratch composition, with actual local Git publisher/retention/head
reconciliation for unit integration. Admit real tasks/items/results, lifecycle approvals, native acceptance/gates
and legacy imports through production owners. Subject rollback tests the separate `admit_lifecycle` qualified
append, no publication rewrite. Unit rollback tests submit -> held validation/trial -> qualified append -> real
publication -> fresh derivation. Use real Support/Workflow and production `schedule.ready/issuable/brief_for/issue`
for required D1/D2 consumers. Local keys/trees are permitted fixture boundaries; forged ACC, forced currentness,
stubbed integration predicates, inserted successful entries and synthetic obligation/envelope shims are not.
Diagnostic fabricated histories are labelled invalid replay inputs, never positive admission qualification.

### 7b-iii-R11 — deferred scope and reopen conditions

**Owners:** GL §4.11 7b-iv/L9g/L10, PG group 7; inherited SC-L9T1-1/SC-G2 and SD-111.

7b-iv owns **B9-G16/G17**: rollback then re-cutover by the same requester as new task/enactment/run, earlier
acceptance excluded (an own acceptance used in a native frame of an earlier tenure included, SD-254); post-cutover
fence/OVERTAKEN with native mode on legacy bytes and ordinary validity, including the third exit (SD-252),
ordinary-native reapplication under ordinary admissibility without another conditions-1–6 check (SD-253), or
rollback. The primitive rollback here is necessary but not evidence that the composed 7b-iv trajectory works. Preserve the needed identities without guessing fence rules.

L9g/PG step 12 owns complete group-7 case-to-test accounting, including S5 §7 and §19, A11 #10's lifecycle versus
integration mapping, and L8n N5's integration-owner revisit. Preserve N3/N6/onset-cost/SD-209 with actual trigger
status; no deferred case disappears because rollback tests pass. L10 discloses inherited challenges (SC-L9T1-1's
open G4 part, SC-G2, SC-7BI-S23-PLAN-WRITE-1 with PLAN rollback "decision pending" (superseded: decided by SD-260 and SD-273 and built on `/4`, `test_phase_g_7bi_plan_cutover`; a plan `NATIVE` from genesis still has no stay to roll back) and other non-D1-D4 kinds
staged), SD-250's continuous-stay eligibility with its RQ-1 "subject identity" reading and register row 1's
pending text, SD-251's bar with RQ-2's legacy-protocol consequence and its pending Manual/register wording, the
gate-bound cells still blocked on the passing-gate chain (7b-0 slice 2 after Stage S batch 13's acceptance and
built, qualified source; SC-GP-R1, C75/Q11 and C76/Q12 open; no SD-257 extension), signature freeze and unit trust/loss controls, signed citation limits, no actual baseline
recovery, no native-source release requirement, exact reason placement/reachability limits, permanent waits,
fresh-acceptance gaps, stage fixture compatibility, shared policy-parser effects, SD-111, revision-11 row 2(b),
and absence of real-ledger, G4 or project approval. In particular, native exit **with no record** gives
STRUCT_MODE_MIXED (merit, X ends), while an existing recorded approval made ineligible by loss or compromise
gives ENACTMENT_MISSING (non-merit, possibly a permanent wait). The build must distinguish absent from
ineligible records at the real owner: baseline `move_approval_code` returns ENACTMENT_MISSING for both, so
that token alone cannot establish the distinction. T14/T15 must qualify the two paths in the build.
T2/W1/W2/W3 remain later Manual wording work.

Reopen the earliest owner for an origin/stay/tenure conflict, a reachable history SD-250/SD-251 do not settle
(SD-250's register-row owner for RQ-1/RQ-2), inability to admit the required fresh acceptance through
its actual route, a need for new scope pause/fencing semantics, an unresolvable historic origin or new dependency
edge, or a counterexample showing rollback evades native/old-domain authority. Do not replace the owner with a
wrapper or make the predicate easier until green. Later repairs of relied-on 7b-i/ii readings reopen this bounded
map's descendants; the map is review guidance, not a proof of independent unlisted code.

## Ordered build slices and real-owner tests

Future authorized work only. Files are relative to `orchestrator/`; exact helper names follow completed upstream
builds. No stage opens a producer before its full applicable validation/replay boundary is present.

| Slice | Files / work | Dependencies | First complete acceptance |
|---|---|---|---|
| 1 — closed grammar and subject rollback | `src/ssds/ledger/schema.py`, `ledger/read.py`; `derivation/mode_moves.py` or upstream cohesive cutover owner, `history.py`, `state.py`; `admission/engine.py`; inspector's existing projection; `tests/ssds/test_phase_g_7biii_subject.py`, `_records.py`, `_replay.py` | Built 7a 1-4/revision-11 + 7b-i 1-3 (exact commits bound at start); 7b-ii complete and reviewed (being repaired on `codex/7b-ii-build`) as this task's assembly baseline. R1-R4 (SD-250 stay query, SD-251 bar)/R6/R8-R10 | T1-T2 shared grammar/subject lifecycle; T3 subject half; T4-T8 and T25; T19-T21 subject halves; T22 subject semantic routing and T23 subject/no-resolver half. The R4 derived-origin query, SD-250's stay query and SD-251's bar must be complete here, before any subject producer opens. Unit baseline syntax may parse, but explicit SCHEMA_UNSUPPORTED unit-admission/integration/readback guards keep that effect closed until slice 2; source modes do not leak into fold |
| 2 — unit origin, window and atomic rollback | `derivation/mode_moves.py`, `structural.py`, `frames.py`, `history.py`; `support.py`, `runs.py` only for required binding reconciliation; `admission/engine.py`, `checks.py`, `dispatcher/requests.py`; `_unit.py`, `_integration.py`, `_replay.py` tests | Slice 1; complete 7b-ii 1-3 geometry/trial/fold, built 7b-i query/replay and 7a frame/consumer owners; the passing-gate chain (7b-0 slices 1-3 after batch 13) for gate-bound D1/D2 cells, which otherwise stay blocking and unexecuted. R4-R8 | T1-T3 unit lifecycle halves, T9-T14/T16-T18 and T15 retained-approval/classification/replay controls (full recutover witness owed by 7b-iv, blocking composed closure), T19-T21 unit halves, T22 unit semantic routing and T23 unit/no-resolver half; remove both staged unit guards only with origin, exact approval, trial suppression, replay and checkpoints together. Full ordinary native consumer requirements run here, never deferred beyond first integration |
| 3 — fixture, presentation and compatibility accounting | Existing `interface/render.py`, `briefing.py`, `dispatcher/schedule.py`, `workflow.py` only where actual reconciliation is needed; `_compatibility.py` tests and receipt producers | Same exact assembled builds; no duplicated revision-11 routes | T22 downstream presentation/journal comparison, T23 citation display and T24 receipts; rerun T18-T23 semantic checks as affected regression, not first acceptance. Link immutable receipts and hand L9g/L10 the outstanding cases |

Every negative is otherwise valid and single-fault where possible. Exact expected values below come from cited
owners, not current baseline output. Subject/unit portions of shared rows are explicitly assigned above; model/provenance helper tests
cannot substitute for its real Admission boundary.

| ID | Trajectory / control | Expected value and owner |
|---|---|---|
| T1 | Subject/unit baseline with 40/64 hex, public_source NONE, equal source/recovery hashes; wrong types/keys/null/short hash/ref/uppercase; protocol mismatch | SD-228/S-25(d/e), R1: valid forms recognized; malformed SCHEMA_RECORD; mismatch ENACTMENT_ROLLBACK; no normalization or lookup |
| T2 | Missing baseline including old `{unit,from,to}` native-source shapes; RN9 quiescence-only; UNGOVERNED target with malformed baseline; missing baseline plus unknown outer member; baseline plus quiescence; unequal UNCLASSIFIED; NATIVE-to-NATIVE | Register row 1/7a RN9/R1: first four groups ENACTMENT_ROLLBACK; baseline plus quiescence SCHEMA_RECORD; UNCLASSIFIED REF_MODE; NATIVE-to-NATIVE SCHEMA_RECORD. The two combined-fault orders are the declared D4 model reading; nothing appends |
| T3 | Valid source-domain holder versus undesignated same-domain human, acceptance-only, legacy-owner-only, no designation, agent, bad signature; later holder change on replay; S/T domain contrast moot under SD-111 | SD-231/§3.5/R2: only designated authenticated source-domain human; AUTH_ACTOR for designation failure, outer signature failure unchanged; original admitted approval survives holder-list-only change |
| T4 | Simple legacy-origin subject native cutover, ordinary byte edit, ADMITTED rollback; named transformation instead | §19.1/19.7/register row 1: qualified lifecycle k changes mode/tenure at k, no tree/ref/integrates change; no new conditions 1-6; wrong frame ENACTMENT_FRAME. Separate otherwise-valid blocking CHALLENGE, overridden unresolved blocking CHALLENGE and REVOKED controls each give lifecycle FREEZE_SOURCE/no mode or tenure change; resolved challenge control follows its true owner, not an emergency exemption |
| T5 | Subject target differs from the stay's cutover p; unintegrated cutover record; native genesis; subject made effective by promotion inside NATIVE; **scope changes inside the stay** (incoming legacy-origin unit cutover into s, outgoing native-to-native unit move, both directions); **stay broken by identity loss** (s demoted, later restored, no later own cutover); **stay renewed** by rollback then re-cutover from a different LEGACY(p2); wrong full from/ruleset | SD-228/**SD-250**, R3: wrong p, no enacted cutover, genesis, promotion-only and identity-broken stays give ENACTMENT_ROLLBACK/no append. **Changed expected value:** a scope change inside the stay no longer refuses (was the C2 interim's ENACTMENT_ROLLBACK): rollback is admitted at k, mode LEGACY(p), tenure k, acceptances of both the cutover tenure and the post-scope-change tenure leave ACC (§1.6), fresh import needed. **New negatives:** after renewal, target p2 admitted and first cutover's p refused; identity-broken stay refused; mutant finding the cutover through `tenure(s)` must fail the scope-change positive; mutant treating any tenure start as a break must fail it too. Signed-source mismatch REF_TARGET. Ordinary byte-edit T4 control; no unqualified G4/rollback claim |
| T6 | Subject cut over from UNGOVERNED; still-nested-subject positive control; legacy-origin native P covering ex-UNGOVERNED former subject A demoted into P; later unit cutover from UNGOVERNED into P; **legacy-origin unit cutover from LEGACY(p') into P**; **ex-UNGOVERNED content moved out of P's coverage set** by an ordinary native-to-native move before rollback | **SD-251** (bar), SD-250, register row 1, R3: ex-UNGOVERNED content in P's effective-subject coverage set at k-1 gives ENACTMENT_ROLLBACK/no append. Construct nested A inside P's frozen declared scope after a released legacy carve-out to UNGOVERNED, then cut A over to NATIVE; P cuts from LEGACY. Positive control before demotion: otherwise eligible P rolls back to LEGACY while ex-UNGOVERNED A remains a nested effective subject and stays NATIVE; A and its parts are outside P's coverage set at k-1. Demotion branch: A demotes within NATIVE and enters that set; **changed expected value:** P's stay is unbroken (SD-250), so the bar is the isolated refusal: assert ENACTMENT_ROLLBACK from the origin query with the stay query passing (was: report a C2 refusal if P's tenure changed and leave guard coverage unmet). Unit cutover from UNGOVERNED into P: **changed**: P otherwise eligible under SD-250, SD-251 refuses (was a C2 refusal). **New positives:** the legacy-origin import from LEGACY(p'), p' possibly != p, does not block; P rolls back whole to LEGACY(p) (RQ-2 consequence, disclosed); after the move-out, P's rollback is admitted ("while it covers") and the moved unit keeps NATIVE under its new subject. **New negative:** mutant reading only s's own origin, not each covered unit's, must fail the demotion branch. Subject cut over from UNGOVERNED: SD-228 refusal. No G4 claim (SC-L9T1-1 G4 part open) |
| T7 | Pre-cutover legacy import, native witness, rollback with same legacy triple; fresh LEGACY_ACCEPTANCE later | §19.7/§7.6: old import/witness absent from new ACC; historical native bind unchanged; fresh qualifying import may cite the same actual pre-cutover acceptance evidence for an unchanged accepted scope/revision/protocol; old import itself never revives. Wrong scope/revision/evidence negative fails the real import owner. No assertion of disputed SC-G2 P |
| T8 | Rollback with unrelated native subject; subsequent legacy record/ordinary commit and pending pre-rollback task | §19.1/19.7/R6: no global halt, unaffected native obligations preserved, rolled scope derives legacy semantics; pending work revalidated, no stale native governance or implicit re-cutover |
| T9 | Native unit/root/composite into existing legacy T with p equal/different from prior origin; native-genesis unit; actual prior unit/subject-cutover histories | §19.1/SD-228/S-25(c): permitted origins can reach real integration; target equals T's LEGACY(p); no native-source LEGACY_RELEASE or native cutover condition 3 imposed. **Gate-bound D1/D2 legs** (Repair 1): blocking and unexecuted until the passing-gate chain runs |
| T10 | Own ex-UNGOVERNED unit entry, own subject cutover followed by demotion, inherited containing-subject entry; later native-to-native move/promotion; mixed-origin composite member | S-25(c)/§19.1 no-way-back: origin persists; lifecycle ENACTMENT_ROLLBACK for prohibited departure, including covered member (§19.1 for a unit; SD-251 for a covering subject); SC-L9T1-1's G4 part open, no G4 claim. Actual membership history, not seeded model list |
| T11 | Native genesis proven versus missing historical tree/origin; earlier native stay versus current entry | S-25(c), §21.6/R4: genesis absence is decidable allowed unit origin, unavailable is not; last genuine current-stay entry decides. Multi-stay synthetic query diagnostic labelled, full re-cutover reserved 7b-iv |
| T12 | Unit ADMITTED/bogus frame, journal-only result, ended/integrated carrier, duplicate across rebase, distinct roots | §7.5/19.1/R5: ENACTMENT_FRAME for each bad window, distinct disjoint roots can admit; no unit effect at lifecycle position; ordinary item authority retained |
| T13 | Real clean rebase preserving move; changed destination mode/ID, root extent/member identity, source mode, replacement subtree, domain change | §7.4/7.6/19.1/SD-111/R4-R7: exact rebase approval reusable; changed approval target REF_TARGET or owning structural refusal; source mismatch no valid frame; no broad exemption |
| T14 | Legal native exit without record; append malformed rollback attempt then resubmit carrier | GL 7b-iii/B9-G11: missing approval STRUCT_MODE_MIXED with existing classification; failed lifecycle appended nothing and cannot supply approval; no movement |
| T15 | Pending unit rollback X; source S rolls back, 6b to UNGOVERNED with release, recuts to same NATIVE token; separately loss/compromise of pending approval | R7 explicit choice: for still-pending X and otherwise eligible approval/legal geometry, changed stay -> REF_TARGET/merit/ended X/no move, not ENACTMENT_ROLLBACK. Complete composition/witness owned by 7b-iv; earlier pending/frame refusal must be reported if it prevents that isolation. Loss/compromise without identity drift -> ENACTMENT_MISSING/non-merit and Dispatcher waits under retained unit controls. Defensive ENACTMENT_ROLLBACK classification/replay checked, no natural isolated wait claimed |
| T16 | Failure plus co-submitted effect-dependent legacy judgment and independent never-lost record; ordinary and principal/human callers | §8.3/R7: trial cannot remove native duties or admit effect-dependent record; independently admissible never-lost salvage retained. No legacy routing/membership/tenure leak |
| T17 | Real successful unit integration, two roots with one bad approval, S survives versus S=u demoted | §19.1/§1.6/R5: all-or-none; at k S/T modes unchanged, scopes/tenures change; demoted u tenure None/ACC empty; root/descendants route T, no per-part state. **Gate-bound D1/D2 legs** (Repair 1): blocking and unexecuted until the passing-gate chain runs |
| T18 | Unit residual native S/new legacy T acceptance; old exact T import with equal bytes; unrelated subject control | §19.1/19.4/19.7: changed scopes exclude old acceptances; actual ordinary native requirements honored, fresh post-integration T import required; pre-cutover evidence reusable only if it actually accepts the new enlarged exact triple, not merely old equal bytes; unrelated acceptance preserved; legacy gap not declared P. **Gate-bound D1/D2 legs** of the residual native acceptance (Repair 1): blocking and unexecuted until the passing-gate chain runs |
| T19 | Cold/warm checkpoints immediately before/after record/integration/import; append after cached origin query; old cache key | §21.6/§7.6/R8: same historic/head mode, membership, tenure, ACC, bind/run/obligation/origin and codes; old key rebuild; no future or stale-origin permission |
| T20 | Shape-valid manufactured histories with wrong source/origin/window/signature, premature unit integration, missing permission; malformed stored baseline | §19.1/§21.6/R8: semantic bad position Undecidable with prior prefix readable and no half state; malformed/authentication corruption follows reader integrity owner; no positive qualification from fabricated chain |
| T21 | Scratch production constructors default and explicit opt-in+F1, ordinary-request smuggling, `/4` collection, old-system new form | F1/GR9/GR13/SD-229/R10: no native rollback append/effect, no production publisher; old-system activation refused before fold, collection stays /3; shared old valid behavior retained |
| T22 | Two derivation hosts with same ledger and different/absent journals; real brief/Dispatcher for native residual and legacy destination | §26.1/PG group 7/R10: same state/obligations/decisions; proper held-mode routing, baseline shown as attestation; no obligation shim or task-status oracle |
| T23 | Baseline citations point outside product repo or to unavailable local commits; change/delete local release-state file after signed record | Register row 1/S-25(e): form/protocol/origin govern Admission and replay; no fetch/read/default substitution and no claimed actual recovery; exact signed citations stay displayed |
| T24 | New-stage signed fixtures linked to immutable upstream receipts; preserved subject/unit cutover positives and non-native /1-/3 paths | 7a-R8/repaired 7b-i-R10/reconciled 7b-ii-R10/R9 here: replace only staged exclusions, preserve old receipts and supported semantics; explicit new parser compatibility cost, no silently rewritten ledger |
| T25 | Retained native cutover then admitted unrecoverable loss then version rollback; separately cutover only inside abandoned interval | Manual §19.7/§23.6: retained cutover permits only otherwise eligible rollback, whose new tenure excludes old imports independently of cont; continuity alone cannot revive an old-tenure import. Fresh post-boundary import uses its actual owner. Lost cutover has no retained effect: retained mode remains, pre-loss imports withheld until requalified/held; no ghost rollback of an abandoned cutover. Real signed loss/recovery fixture owner, no destructive incident or real ledger; cold/warm historic parity. Slice 1 subject case; L9g group-7 accounting must retain both sentences |

First-boundary negative qualification must distinguish: missing baseline swallowed as generic schema (T2);
destination instead of source signer (T3); subject lifecycle delayed until arbitrary integration or native genesis
subject allowed (T4/T5); cutover found through `tenure(s)`, a scope change inside the stay treated as a break, or a broken stay accepted (T5, SD-250); omit freeze or count override as resolution (T4); omit SD-251's bar, launder a demoted subject's origin, or keep refusing after the content left the coverage set (T6/T10); old imports revived (T7); global halt (T8); subject-only origin or permanent-ever flag (T10/T11);
borrowed/rebased/late approval (T12/T13); missing record changed to wait (T14); merit classification or unchecked
trial (T15/T16); lifecycle unit fold/per-part state (T17); future-state/self-binding/replay bypass (T19/T20);
F1 or collection widening (T21); journal origin (T22); filesystem baseline resolver (T23); revive old imports through continuity or an abandoned cutover (T25). These are future mutants
and owner checks, **not mutations run here**. No production mutant is killed by a model pass.

Stage-local affected regression includes L8i mode inheritance/promotion/release, L8k subject/unit moves, legacy
imports/tenure locks, 7a frame/window/run, 7b-i/ii integration/trial/replay, authentication/qualification, and
revision-11 consumers where affected. Final assembled checks include complete affected SSDS regression, fitness,
real signed Admission/publication/Dispatcher/replay/checkpoint trajectories and relevant design seeds. Reconcile
README/CI source/snapshot, package/parity, whitespace and frozen-resource obligations when affected by that later
build. This draft-only run changes no source/generated resource and claims no package or production acceptance.
Use one process at a time for future local probes, inspect /proc/loadavg first and retain that rule above load 24;
no campaign, scientific workload or network is authorized by this document.

## Stakeholder questions: decided (record item 144)

The full question text, options and recommendations are in this draft's pre-rebinding blob
`1d40833102eaed4e1e568394f5ed4d143a26f740` (at `ae5a8e32`). Both questions are now answered; R3 applies the answers.

**C-7b-iii-1 — mixed-origin whole-subject rollback (SC-L9T1-1). Decided by SD-251 (the recommended option 1).**
A subject may not roll back while it covers content whose native stay began from UNGOVERNED, over the units whose
effective subject is the rolling-back subject. The former option-3 interim (fail-closed refusal pending the owner)
is replaced by this rule with the same code, ENACTMENT_ROLLBACK, the same coverage set (nested effective subjects
and their parts excluded) and the same no-permission-from-missing-history boundary. SC-L9T1-1's other part (G4 for
an ex-UNGOVERNED cutover, SD-226) stays open at the later Manual batch.

**C-7b-iii-2 — §1.6 tenure or continuous NATIVE stay. Decided by SD-250 (the recommended option 2).**
Eligibility reads the subject's continuous NATIVE stay since its last enacted cutover, unbroken by leaving NATIVE or
losing subject identity; acceptance follows ordinary §1.6 tenures. Register revision-10 row 1 is read accordingly;
its row text and any §19.7/G4 wording come in the later register revision and Manual batch. The former literal-tenure
interim (scope-change refusal) is withdrawn; T5's scope-change leg is now a positive.

**Limits that remain.** Under SD-250 a history may combine both rules: the stay query and SD-251's bar run
independently, and neither refusal stands for the other. RQ-1 and RQ-2 (Rebinding section) are readings for the
reviewer, not new questions. No answer here closes SC-L9T1-1's G4 part, SC-G2, or SC-7BI-S23-PLAN-WRITE-1 (Q10).
The signature freeze is applied from its current owner, so no emergency-rollback exemption question arises.

## Original detailing probes and disclosure envelope (historical)

Scratch artifacts are under the source repository's `scratch-l9-2026-11-20/7b-detailing/iii-probes/`.
Run from this clone's `orchestrator/`, `PYTHONPATH=src`, `PYTHONDONTWRITEBYTECODE=1`, using
`/tmp/claude-1000/ssds-runtime-20261115/bin/python -B`. Exact commands are in `reproduce-probes.sh`.

| Artifact | Observed result | Claim limit |
|---|---|---|
| `probe-detailing.py` / `.log` | 24 named model cases matched (22 settled, two SC-L9T1-1 provisional); 12 fixed real primitive/lifecycle-tier and RN9 model controls matched | S-25 rollback/form/origin cases, all nine S5 §7 cases, one S5 §19 window case; no production rollback |
| `probe-baseline.log` | Four existing tests passed in 20.316 s: signed whole-subject legacy transition, exact unit clean rebase, changed-span refusal, old native subject replay refusal | Baseline mechanics/exclusion only, no assembled /4 cutover or rollback |
| `load-models.txt`, `load-baseline.txt` | One-minute loads 8.51 and 8.50; runs sequential | No parallel probe/campaign |
| `bindings.json`, delivery checks | Exact baseline/draft/source/probe identities; permitted-path diff and whitespace; bundle verified at delivery | Custody/document checks, not semantic acceptance |

**Material findings:** 7b-ii's B1/B2/N1/N4/N5/N6 reconciliation; rollback's distinct origin/time/absence-of-record
boundaries and inherited mixed-origin question above. No new scientific finding or independent review verdict.
No agents were launched. Self-check is not independent Review and corroborating model cases share the same
owner corpus; they do not independently validate the architecture or baseline attestation.

**Realized results / gate evidence, null envelope:** no scientific results or G2/G3/G4 qualification produced,
run or reviewed. Engineering diagnostic outputs cover bound owner/draft texts, the baseline lifecycle/integration,
mode/tenure/replay/release paths, selected models/primitives and four existing owner tests. Materially unexamined:
assembled 7a/revision-11/7b-i/ii/iii behavior, the proposed real-owner matrix (T1-T25 after repair), actual rollback origin traversal,
new baseline parser and inspector, fresh rollback imports through new owners, full regression, real ledgers,
actual recovery, re-cutover/fenced/OVERTAKEN composition and G4. Materiality is whether a missing check could
change rollback permission, authority/membership/tenure, evidence currency or F1. Those omissions preclude
implementation or gate-acceptance claims; this is reviewable detailing only.

**Variants:** two document changes (one reconciled successor of d3b78614 and one new 7b-iii draft) on the explicit
11a08b9b -> da36ccba / d3b78614 -> merge -> cd6eb085 lineage. One new diagnostic script run once, 24 selected
model cases plus 12 fixed controls; one baseline run with four tests. No alternative product implementation,
model reading, parameter tuning, scientific dataset or held-out reuse. Selection criterion: the named rollback
owners and inherited boundary obligations, fixed before execution, not favorable outcomes. Earlier 7a/7b-i/ii
and reviewer observations are lineage data, not new runs; overlapping cases are not additional distinct model
variants. Earlier whole-project search history is unaudited; no total historical exploration count is claimed.

No product retention/projection change is made by this run. The proposed existing-inspector rendering of the
signed baseline is within the register's requested inspector surface, not a new product data store; it retains
exact citations/status and makes no recovery claim. Intended readers are the cross-family reviewer and future
builder. Questions about scope, decisions, failed/missing checks and variants are answered through the draft
and agent report only. No additional scientific product inspectability requirement is proposed.


**Repair-1 evidence delta:** the two supplied reviewer probes were rerun unchanged and two existing L8k tests
passed serially; owner/code inspection and final document/scope checks are recorded in `CODEX-7B-II-III-REPAIR.md`
and `repair-ii-iii-1/`. No new /4 rollback, mixed-origin traversal, loss/recovery or re-cutover result is claimed.
This run repairs one successor of each draft, retaining all proposed real-owner rows as future obligations.
C1/C2 remain unanswered with explicit producer refusals; the author repair does not supply independent Review
or stakeholder acceptance. No production/model variant, scientific dataset or held-out reuse was introduced.
