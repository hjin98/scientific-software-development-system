# Phase G part 7b-iv: re-cutover and fenced carriers

Governing SSDP **7.2.1**. **proposed detailing; C-7b-iv-1/2/3 and the inherited C-7b-iii-1/2 answered (stakeholder record item 144, SD-250 to SD-254) and the draft rebound to them and to gate-lift plan revision 211 (Claude-family designer, branch `claude/7b-rebind`); Codex cross-family review NO-PASS on B1 (gate dependency), Repair 1 applied, recheck owed.** Before the rebinding: cross-family recheck PASS; closeout notes applied; recorded at gate-lift plan revision 203 (Claude closeout review `qualification/ssds80/7B-DETAILING-CLOSEOUT-REVIEW-61E9BC4A-CLAUDE.md`).
See **Rebinding to record item 144** below for every change; the Closeout, Repair 1 and original-probe sections are historical and keep their wording.
Drafted by Codex Astra (assigned GPT-family designer role); nothing built or accepted.
The author designation is the assigned GPT-family designer role, not a runtime-model attestation or independent Review.
Repair 1 of draft **`42c87e09edf3b5e004cbd8c7c6c69adbdc74316e`**, input blob
`576efcef703f054eaf40c387553b34913c847e0c`.
Private clone `/tmp/codex-7b-r3`, branch `codex/7b-iv-repair`, based on repaired ii/iii at
`a7baebe98ba4b015eb950f69896ae1ad36b358a9` and the original iv merged locally.
Product-code/semantic baseline **`de7ed2e0e8070058e46ffd04331559920f3d4ad8`**.
All 7b drafts remain proposed. The 7b-i Repair 1 recheck PASS is historical evidence only; its bounded
Repair 2 added F-R1. The bound i-iv input rechecks passed with closeout notes; stakeholder acceptance and
Claude-family review of this closeout diff remain owed. The earlier Repair 1 changed this draft and the F-R1
delta in 7b-i; this closeout changes only the four detailing drafts, with no production code, tests, real ledger,
network or push. Original delivery baseline was `f4c90405`.

## Closeout

Bounded closeout from `2d7d3e26868058b9a878004129727fab44c94e29` in `/tmp/codex-7b-close`, branch
`codex/7b-closeout`. Applied RN1-RN4 from `recheck-7b-iv-2d7d3e26.md`: R4/T7/T16 consume iii-R3's
effective-subject coverage set with the still-nested-subject positive control; R8/T7/L10 distinguish a missing
native-exit record from an ineligible recorded approval; T7 asserts the exact legal-entry missing-record
reason set; C3 states that §7.6 rule 4's defined “counts for” favours option 2 while §1.6 favours option 1.
Rechecks resolve in source-repository `scratch-l9-2026-11-20/7b-detailing/`; PASS describes those input
rechecks, not review of this closeout diff. Sibling references retain their historical bindings plus the
bounded Closeout deltas in the four drafts at this same delivery commit. Claude-family review of this diff
remains required before recording; owner questions, interims and unexecuted build obligations remain open.

Owner: gate-lift plan (GL) §4.11 **7b-iv**, **B9-G16/B9-G17**, after 7b-iii; Phase G plan (PG) step 7b and §4
group 7, especially **f22b4dc N5**. B9-G20 and group accounting remain L9g; disclosures remain L10.

## SERIOUS CHALLENGEs and blocking limits first

**No new SERIOUS CHALLENGE is established by the item-144 rebinding.** SC-7b-iv-1 and SC-7b-iv-2 are decided
(SD-252, SD-253); their counterexamples below are kept as the rationale and as the fixtures of T12, T14, T15 and T24.

**SC-7b-iv-1 — unconditional post-cutover invalidity and the two-exit recovery rule conflict with ordinary validity. DECIDED by SD-252 (record item 144).**
Earliest owner **Manual D3 §19.5/§32.2**, composed with §5.2/§5.5/§7.6/§10.2/§22.2-§22.3; catalogue §19.5
as accepted by the register. AI asserter: Codex, assigned GPT-family designer. Documentary counterexample,
exploratory inquiry; no assembled `/4` result or new authority is claimed.

1. A same-domain accepted carrier names legacy subject `s`, cuts it over without changing its revision/scope,
   and changes an unrelated subject `v`. Both subjects' ordinary obligations are met. SD-232's unchanged-revision
   reading, repaired 7b-i-R4, permits condition 2 without self-equivalence; it does not require the entire carrier
   tree to be unchanged. Choose independent `s` with no basis dependency on `v`.
2. The carrier integrates at `k`: `s` has NATIVE mode, tenure `k`, and its own qualified prospective acceptance
   `j` binds at `k`. Its native revision is the same revision as before cutover. The nonempty `v` change gives a
   real publication effect, so this is not the impossible attempt to fence a records-only/equal-commit effect.
3. Another incarnation fences that effect and the fence settles. `s`'s bytes, scope, mode and tenure are unchanged;
   its original integration and `bind(j)=k` remain ledger facts. `j` still acts with its basis/target holding. For
   D3/D4, the ordinary §5.5 terms can all remain `T`. Even for D1/D2, no new subject revision or tenure event
   follows merely from a change to `v`; the existing run rule is subject-specific.
4. The literal §19.5/§32.2 claim says `s` is invalid until reapplication or rollback. The ordinary validity/run
   contracts do not supply that result. Adding a publication-status veto or new tenure/run event silently would
   change D3. Reading the invalidity sentence as conditional silently would also adjudicate its scope.

This counterexample also holds under SD-232(d)'s narrower unchanged-tree wording: supply a current
self-equivalence `(s,r,r)` of class MIGRATION instead of relying on the exemption. It therefore does not
depend on the proposed 7b-i-R4 reading. The sentence's origin is the f03b15e Review N3
(`qualification/ssds80/MANUAL-REVIEW-SSDS-8.0-F03B15E-NO-PASS.md`), applied by `63ddf9174c79d013fc555d16f55ef377a4b6e9df`:
a disclosure that returning legacy bytes makes s visibly invalid, not an independently defined veto. That
lineage supports the ordinary-reading recommendation but cannot narrow today's universal sentence by itself.

**B1, the changed-subject third exit:** after cutover r0→r1 and a settled fence back to r0, ordinary
`Workflow._subject_obligations` derives ACCEPT on the returned native triple without a valid acceptance;
for D1/D2 the fence run also supplies ordinary revising-review/gate duties. A qualifying native acceptance
of r0 (and all other required terms) can then make s valid in the same tenure, with neither reapplication nor
rollback, including after keep-fence or while reapplication is pending. Manual §19.5/§32.2 list only those
two exits. **SD-252 accepts this third exit explicitly**, together with ordinary validity for the unchanged subject.
The immediate missing-acceptance F, mode/tenure retention and revision-driven fence run hold as before;
derivation/dispatch of those recovery obligations and validity after they are met are now decided positives.

The cheap baseline diagnostic corroborates only the underlying distinction: two manufactured **native-genesis
`/1`** histories show that fencing retains native mode/tenure, that an unchanged subject keeps its run and current
acceptance, and that an old integrated enactment is refused `OBLIGATION_REENACTED`. They are not cutover histories
and do not prove the new feature defective. The canonical equations, not this probe, established the challenge.
**SD-252 decides it:** after a cutover carrier is fenced or overtaken, invalidity follows ordinary validity; native
governance stays, validity is re-evaluated, and new duties follow lost subject output, a changed run or quarantine.
T12 and T24, plus the dependent legs of T9/T10/T17, become rows with SD-252 as their oracle. The Manual §19.5/§32.2
unconditional sentence is amended in the later Manual batch; until then the build and L10 state that the oracle is
SD-252, not today's sentence. No blanket veto or publication-status predicate is built.

**SC-7b-iv-2 — fresh acceptance on ordinary native reapplication is not supplied by a new task alone. DECIDED by SD-253 (record item 144).**
Earliest owner **catalogue §19.5's “fresh acceptance and gate” sentence through the G2 register**,
read against Manual §19.5/§22.2/§10.2 and §5.2/§5.5/§7.6. Option 1 needs that mechanism/register correction;
option 2 needs the Manual D3 owner to define new freshness semantics. AI asserter: Codex, assigned GPT-family designer. Documentary, exploratory:

- A D3/D4 subject's first cutover changes r0 to r1, starts native tenure k, and binds prospective acceptance j1.
- A fence returns r0, keeping native tenure k. Immediately, with no qualifying native acceptance of r0, validity
  is F. That ordinary native acceptance may later make r0 valid without either named exit is SD-252's third exit.
- A new ordinary native enactment restores r1 with no scope/kind/mode change. It starts no new tenure. Original
  j1 still acts as an integrated-frame record, its exact triple/basis can hold again, and bind(j1) is still k.
  Old native gates can likewise count under their ordinary rules. §7.6's prohibition on binding to a **later
  tenure** does not exclude j1 from this **same** tenure. D3/D4 have no D1/D2 run restriction to force freshness.
- Thus a new task, by itself, cannot implement the explicit fresh-acceptance/gate requirement. Adding a recovery
  epoch, binding reset or special acceptance filter in D4 would change those owners. Supplying fresh records in
  a positive fixture alone would conceal the missing refusal of the old-only counterpart.

Stage S **S-26 point 3** (`qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md`) quotes this
reapplication sentence; **SD-230**, record item 141, adopts its gate as the native subject's ordinary gates.
That resolves which gate, not whether D3/D4 must provide fresh records when ordinary same-tenure records hold.
**SD-253 decides it:** ordinary native re-application uses ordinary admissibility. D1/D2 require fresh run-bound
records; a D3/D4 record on the exact restored triple in the same tenure may count if all its ordinary terms still
hold. Catalogue §19.5's "fresh acceptance and gate" wording is revised later (with the next G2 register revision);
until then the build and L10 state that the oracle is SD-253. No recovery epoch, binding reset or special filter
is added; no existing bound acceptance is deleted, rebound or made permanently non-current. Because the old-only
D3/D4 counterpart now **counts**, a positive fixture that supplies fresh D3/D4 records must also run that
counterpart (T14/T15). The second manufactured baseline history corroborated same-tenure D3 acceptance becoming
current again on returned bytes; it is not an actual cutover or reapplication qualification. SD-253 concerns
restored r1; SD-252's third exit separately concerns native acceptance of returned r0 without reapplication.

**Inherited:**

- **SC-L9T1-1**: Manual §19.1/§19.5/§19.7 with §31.1 G4 and §32.2, SD-226/register revision-10 introduction.
  **G4 part still open** (later Manual batch): ex-UNGOVERNED cutovers lack a rollback process; fixture success is
  never G4 qualification under today's text. Its mixed-origin part is decided by SD-251 (next bullet).
- **SC-G2**: Manual §19.2/§5.5, SD-125: missing legacy import derives `F` against promised `P`. Assert import
  exclusion/freshness without inventing `P`; every dependent expected-P case remains unexecuted.
- **C-7b-iii-1 — decided by SD-251:** a subject may not roll back while it covers content whose native stay
  began from UNGOVERNED, over the units whose effective subject is the rolling-back subject (rebound iii-R3,
  including own-subject cutover followed by demotion; nested effective subjects and their parts excluded). A
  legacy-origin subject containing ex-UNGOVERNED content is therefore never a positive re-cutover setup while it
  covers that content. This draft consumes iii-R3's decided bar.
- **C-7b-iii-2 — decided by SD-250:** subject-rollback eligibility reads the continuous NATIVE stay since the
  subject's last enacted cutover, unbroken by leaving NATIVE or losing subject identity; acceptance follows §1.6
  tenures (rebound iii-R3). A scope change inside the stay no longer refuses rollback. SD-250 and SD-251 are
  independent.
- **SC-7BI-S23-PLAN-WRITE-1** (plan revision 211, Q10): a PLAN cutover writes plan units that §13.2 forbids its
  non-principal carrier. **Decision pending.** PLAN cutover stays refused here as in 7b-i, so no PLAN
  re-cutover, fenced PLAN carrier or PLAN reapplication-after-cutover trajectory exists (R10's kinds paragraph).

**C-7b-iv-3 (N5) — decided by SD-254 (option 1):** an own pending carrier's acceptance used in a native frame of
tenure k1, before rollback, is excluded from that carrier's re-cutover at k2 even without a bind; a new acceptance
after the rollback is required, specified at the prospective-witness owner (R2). SD-254 records that this adds a
restriction catalogue §7.6 rule 4 does not state.

**Build prerequisites (reconciled with plan revision 211):** built and recorded 7a slices **1-4** (revision 208),
revision-11 rows **1, 2(a), 3** (revision 206) and 7b-i slices 1-3 for D1-D4 at `687da9a3` (revision 211, merged on
`claude/round-211`, not integrated). **Dependencies only, not consumed or judged here:** 7b-ii, being repaired on
`codex/7b-ii-build`; the passing-gate chain below (7b-0 slices 1-3 and Stage S batch 13); and the rebound 7b-iii
build. Revision-11 row 2(b) still needs its Manual amendment. All future test rows here are unexecuted and block
their build acceptance.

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
cells here:** the D1/D2 gate legs of T8 (second cutover), T9, T10 and T17 (valid T after the third exit), T14
(reapplication) and T24 (third exit), plus any D3/D4 leg whose fixture declares a gate. They stay **blocking and
unexecuted** until that chain has run through their real route. A valid REJECT, a fabricated positive or a
QUALIFIED/`P` substitute does not satisfy them. SD-257's 7b-i disclosure route is not extended here. Only the
proper authority could grant a bounded continuation, and that would still not establish G3 (Manual §31.1). This
draft decides none of SC-GP-R1, C75 or C76.

## Rebinding to record item 144

Claude-family designer, branch `claude/7b-rebind` from `ae5a8e32` (plan revision 211); governing SSDP 7.2.1.
Input blob `7b666b1d674a97c129fda977c2a6ae4ee0c78c96`. Docs only; nothing built, run or accepted; **not yet
re-reviewed** at first delivery (`46e42ffd`); the Codex cross-family review returned NO-PASS on B1, repaired below as R1; a recheck is owed. Plan revision 210's §9
entry says the fail-closed interims for these cases are replaced by the decided readings when the builds start;
this rebinding does that in advance. Historical sections (Closeout, Repair 1, original probes) keep their wording.

| # | Change | Authority |
|---|---|---|
| 1 | Header status: questions answered, draft rebound, not yet re-reviewed | SD-250 to SD-254 |
| 2 | SC section opener: no new challenge; SC-7b-iv-1/2 decided, counterexamples kept as rationale/fixtures | SD-252, SD-253 |
| 3 | SC-7b-iv-1: DECIDED; B1's third exit accepted; T12/T24 and T9/T10/T17 legs get SD-252 as oracle; Manual §19.5/§32.2 amendment pending | SD-252 |
| 4 | SC-7b-iv-2: DECIDED; old-only D3/D4 counterpart now counts and must be run with the fresh-record positive; rationale bullet's C1/B1 pointer updated | SD-253, SD-252 |
| 5 | Inherited list: SC-L9T1-1 G4 part open, mixed-origin part decided; iii-C1 and iii-C2 decided; SC-7BI-S23-PLAN-WRITE-1 added, decision pending | SD-251, SD-250, SD-226; revision 211 / Q10 |
| 6 | C-7b-iv-3 paragraph: decided, owner named, restriction beyond rule 4 recorded | SD-254 |
| 7 | Build prerequisites reconciled with what is built; 7b-ii, 7b-0 and rebound 7b-iii named as dependencies; gate-bound D1/D2 cells (T8, T14, T24) need 7b-0, SD-257's route bound to 7b-i | revision 211 §9; SD-257, SD-259 |
| 8 | Binding table: rebinding rows (record, GL, 7b-i S23 records, rebound 7b-iii) | item 144, revision 211 |
| 9 | R2: jpre exclusion becomes the decided rule at the prospective-witness owner (`derivation/cutover.py` condition-3 query / 7a witness), exact predicate, ENACTMENT_CUTOVER if sole witness, affected 7b-i regression, cache bump; RQ-3 scope note | SD-254 |
| 10 | R3 condition-3 row: jpre added to the excluded witnesses | SD-254 |
| 11 | R4: iii's mixed-origin interim becomes SD-251's bar, isolatable under SD-250; unit exit cites iii-R4/§19.1 | SD-251, SD-250 |
| 12 | R5: changed-subject recovery obligations, dispatch and third-exit validity decided; publication class is not an invalidity predicate; unchanged subject stays valid | SD-252 |
| 13 | R7 reapply: ordinary admissibility, D1/D2 fresh run-bound, D3/D4 same-tenure reuse, paired counterparts, catalogue wording pending | SD-253, SD-252 |
| 14 | R7 rollback: eligibility by continuous stay and SD-251 bar; scope change inside the stay no longer refuses; renewal reads c2 | SD-250, SD-251 |
| 15 | R8 table: new row for the jpre-only re-cutover (ENACTMENT_CUTOVER, non-merit) | SD-254 |
| 16 | R9: cache bump names built `/6`, 7b-ii, 7b-iii; SD-254 counted as a semantic change | SD-254; revision 211 |
| 17 | R10 dependency table: 7b-i rows built, with fold owner, review N9/N4 and SD-254's landing point; 7b-ii being repaired; 7b-iii rebound; new 7b-0 row; new kinds-outside-D1-D4 paragraph (PLAN decision pending, others staged) | revision 211; SC-7BI-S23-PLAN-WRITE-1, PLAN-write check F1/F2, review N1/N2/N4/N9; SD-259 |
| 18 | L10 payload: interims replaced by decided readings and their pending owner wording; PLAN/staged kinds; 7b-0 cells; N9 | SD-250 to SD-254; revision 211 |
| 19 | "Acceptance fail-closed is not a product veto" paragraph replaced: ordinary reading now decided; SD-254 needs a product change shown failing first | SD-252, SD-253, SD-254 |
| 20 | Slices 1-2: SD-254 owner change in slice 1; dependencies updated; slice 2 closes T12/T24/T14/T15 under the SDs, gate legs need 7b-0; row-oracle and probe-output sentences updated | SD-252 to SD-254; revision 211 |
| 21 | T1: SD-250 eligibility; **new positive** (scope change inside the first stay); later rollback reads c2 | SD-250 |
| 22 | T4: jpre leg decided (expected ENACTMENT_CUTOVER if sole witness); **new negatives** (count-jpre, exclude-jpost and record-age mutants) | SD-254 |
| 23 | T7: mixed-origin assertion now SD-251's bar with the stay query passing | SD-251, SD-250 |
| 24 | T8, T14, T24: gate legs marked as needing 7b-0 | SD-259; revision 211 |
| 25 | T9, T10, T17: recovery legs **changed from owner-blocked to expected** values | SD-252 |
| 26 | T12: **changed expected value** (s valid T, no extra duty); **new negatives** (blanket-invalidity mutant; ordinary-term break control) | SD-252 |
| 27 | T14: D3/D4 leg **changed to expected** (same-tenure j1 counts); D1/D2 fresh run-bound | SD-253 |
| 28 | T15: D3/D4 old-only counterpart **counts**; **new negatives** (other tenure, other triple, broken basis, D1/D2 old run) | SD-253 |
| 29 | T16: scope-change control **changed to admitted**; identity-broken stay is the **new refusal control**; SD-251 bar in isolation | SD-250, SD-251 |
| 30 | T24: **changed to a positive acceptance row**; **new negatives** (lost-r1 acceptance, old legacy import, foreign/other tenure, D1/D2 without review or gate, two-exits mutant) | SD-252 |
| 31 | Mutant paragraph: rejected alternatives become discriminating mutants | SD-250 to SD-254 |
| 32 | Stakeholder questions section replaced by the decided answers; reopen list wording updated | SD-252, SD-253, SD-254 |
| R1 | **Repair 1 (Codex review `scratch-l9-2026-11-20/7b-rebind/review-46e42ffd-codex.md`, NO-PASS on B1):** the passing gate is 7b-0 **slice 2**, not slice 1. Changes: new passing-gate-chain paragraph after the build prerequisites, naming 7b-0 slices 1-3, Stage S batch 13's acceptance, Manual amendment and built, qualified source, and SC-GP-R1, C75/Q11 and C76/Q12 as open dependency state; R10 dependency rows split by slice; slice 1-2 prerequisites; T8/T14/T24 gate legs, and the D1/D2 gate legs of T9/T10/T17 named in the chain, blocking and unexecuted; L10 entry; no SD-257 extension. N1: R2 adds the real-owner evidence and reopen limit for jpre/jpost. N2: R2 names the shared preflight owner (`enactment_preflight`/`_cutover_proof`, `Support.prospective_witnesses`, `Support.binds_tenure`) and requires filtering before witness selection; slice 1 file list updated. N3: no further change. Rows 1-32 record the first delivery; where they say 7b-0 (slice 1), this row supersedes them | B1, N1-N3; 7b-0 draft §1/§4; revision 211; SD-255 |

**Scope note for the reviewer (RQ-3, SD-254):** the predicate in R2 covers the decided case: an own acceptance
admitted while s was actually NATIVE in an earlier tenure. An acceptance admitted in a prospective native frame
during an earlier *legacy* tenure of s, not already excluded by ordinary exact-triple terms, is not decided here;
if a build finds it reachable, it reports it to the prospective-witness owner. iii's RQ-1/RQ-2 apply to R7's
rollback leg unchanged.

**No SERIOUS CHALLENGE.** SD-250 to SD-254 apply without changing a D3/Manual meaning beyond what they state, and
they do not conflict with each other or with an accepted owner in a way they leave unacknowledged: SD-252 and
SD-253 themselves schedule the Manual §19.5/§32.2 and catalogue §19.5 wording changes, and SD-254 itself records
the restriction beyond catalogue §7.6 rule 4. Until those owner texts change, the accepted text and the decided
build oracle differ; L10 discloses that difference, and it does not by itself block the build (plan revision 210).

## Repair 1 — dispositions of the check at `42c87e09`

Inputs: source scratch `check-7b-iv-42c87e09.md`, `review-7b-iv/probe-review.py`, and
`CODEX-7B-II-III-REPAIR.md`. Findings were checked at the owners below; none is rejected. These are author
dispositions, not independent finding closure. Later ii/iii changes require a separate reconciliation.

| Finding | Disposition |
|---|---|
| SC-7b-iv-1, B1 | Upheld and widened C1 to both unchanged-subject validity and native re-acceptance of returned legacy bytes; R5/T9/T10/T17/T24 separate invariant observations from owner-blocked obligations/validity. |
| SC-7b-iv-2 | Upheld C2, with the earliest mechanism owner corrected and ordinary gate identity preserved. |
| RC1 | R7/T1/T16 and L10 consume iii-C2 and its provisional literal-tenure refusal. |
| RC2 | R3/R7/T25 consume both subject integration freeze (i Repair 2) and lifecycle rollback freeze (iii-R3); neither has an emergency exemption. |
| RC3 | R8/T7 split missing unit record by direction; native entry ENACTMENT_MISSING/non-merit, native exit STRUCT_MODE_MIXED. |
| RC4 | R4/T7 retain ii-R7 settled/base/cont/signature/compromise checks before dynamic attribution, including second-stay loss controls. |
| RC5 | R4/T7/T16 assert iii's mixed-origin interim guard on the rollback/re-cutover route. |
| N1 | SC1/C1 cite f03b15e N3 and `63ddf917`, disclosure lineage without semantic adjudication. |
| N2 | SC2/C2 cite S-26 point 3 / SD-230; mechanism correction versus Manual amendment distinguished. |
| N3 | SC1 includes `(s,r,r)` self-equivalence under the narrow SD-232(d) reading. |
| N4 | L10 explicitly discloses that unguarded fixture derivation realises the ordinary reading for both SCs and B1; acceptance is blocked, product is not thereby quarantined. |
| N5 | R2/T4/C3 distinguish an own pending carrier from a foreign witness; new owner question and explicit exclusion interim, with post-rollback control. |
| N6 | T14 keeps actual unit realignment geometry as a blocking acceptance condition. |
| F-R1 | Bounded 7b-i Repair 2 owns held-signature freeze in shared frame/integration; R3/T25 consume it. No new 7a record-window condition; shared frame reconciliation and SD-165 non-merit freeze-wait/revocation-end controls remain owed. |
| ii/iii report remainder | R4/R8/R10 and T26/T27 carry identity-drift witness, form precedence, signer/domain limits, fresh-import/loss controls, Dispatcher waits, slice ownership, #69/P1 and #81 accounting. |

## Binding and scope

Paths resolve in the pinned clone unless labelled source-repository scratch. Manual =
`orchestrator/docs/ssds-8.0-architecture.md`; catalogue = `orchestrator/docs/ssds-8.0-mechanism-catalogue.md`;
register = `workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md`; record =
`qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md`.

| Owner/input | Git blob; used locators |
|---|---|
| Manual | `38f75696a94a3eb8565fccb3f09f2eba6bbc09c9`; §§1.6, 5.2/5.5, 7, 8.3, 10.2, 13, 18, 19, 21.6, 22, 32.2 |
| Catalogue | `90bf3eae031966bc7f2324082428ef33c381fd46`; §§7.4-7.6, 19, 22.2-22.3 |
| Register | `d08bc4b1b132f10e77f616132387c68f036da871`; accepted §7/§19 rows, revision-10 introduction/rows 1-4, revision-11 boundary |
| GL | `843b5439f48d05ab15e6db551d22c63ee1cb9af9`; §4.11 7b-iv, R198, L9g and L10 |
| PG | `b44f903e1906f1e354fd769ab62e1cf59e2ffcb1`; step 7b, §4 group 7, GR1/GR9/GR13 |
| Record | `6494a6f875590ef368e0fbe8e8ab832a51e08260`; SD-192; item 141 SD-227–SD-232 |
| Accepted 7a | `4f9311630f2839f0a07b8ae8f8bf4e6650194e70`; R3-R6/R8-R10, T4-T6/T10-T12/T15 |
| Proposed repaired 7b-i | `961ed3620c03df49aa316951dd1bae546df60fa1` at `a750509087f4c414601fc8335bc9ce3ed47632d2`; **Repair 2**, R1-R12; R2/R4-R10 for re-cutover, R9/R12 for fences |
| Proposed reconciled 7b-ii | `0d3be9c30ff9d67994b8c26e040ed4dcf5325126` at `9df9de1cf754564c8dd0dcc28a0d9cfcb13bd28c`; **Repair 1, R1-R12**, especially R2-R10 for retained membership, release, run and replay |
| Proposed 7b-iii | `5ce0ab73022af6b0b439285950fee7cd6895186b` at `a7baebe98ba4b015eb950f69896ae1ad36b358a9`; **Repair 1, R1-R11 and C1/C2**, especially R3-R8/R11 for eligible rollback and its boundary |
| Survey B | `6fac10e9903c7e32635dee5547d7383697a7404e`; B9-G16/G17, G20 hand-back |
| **Rebinding:** record | `3e6d68728bd800ad6a35eb6af0564c6c9661252e` at `ae5a8e32`; item 144, **SD-250 to SD-254** (SD-255 to SD-259 for the 7b-i, 7b-0 and batch-13 dependencies) |
| **Rebinding:** GL | `ebca2e60a33c66e1ecdbf1005f3eadfa08264985` at `ae5a8e32`; §9 revision 210 ("What binds") and revision 211 entries |
| **Rebinding:** 7b-i S23 records | build `02d427ed`, review `c9b7f979` (N1-N9), PLAN-write check `00197c6a` (F1/F2), stop `4b6d32c9`; `qualification/ssds80/7B-I-S23-*` at `ae5a8e32` |
| **Rebinding:** 7b-iii | the rebound 7b-iii draft delivered in the same `claude/7b-rebind` commit as this draft (R3 under SD-250/SD-251, R9 kinds paragraph); the Repair 1 row above stays its historical input |

Rows above the rebinding rows keep their original bindings; the rebinding consumes only the rows marked so.
The Manual, catalogue and register blobs are unchanged at `ae5a8e32`.

The register expressly replaces older catalogue baseline/signature wording; this is an accepted mapping, not
latest-file priority. SD-232 is **condition 2**, SD-230 the signed cutover decision, SD-231 the rollback holder.
7a review lineage is `qualification/ssds80/7A-DETAILING-{DRAFT-61F6FAC2-CODEX,CHECK-61F6FAC2-CLAUDE,
REPAIR-D4E8F74D-CODEX,RECHECK-D4E8F74D-CLAUDE}.md`. The accepted draft includes RN9's rollback-form correction.
Source-repository scratch `CODEX-7B-I-DETAILING.md`, `CODEX-7B-I-REPAIR.md`, `check-11a08b9b.md`,
`recheck-da36ccba.md`, `CODEX-7B-II-DETAILING.md` and `CODEX-7B-III-DETAILING.md` provide proposed-draft lineage.
The Repair 1 bindings above replace both original ii/iii identities; the repair report's reconciliation list
is carried below. No recheck result or newer sibling text is imported by implication.
Recheck RN1 leaves S-16 versus R98 exact token attribution at the integration owner; it is not resolved here.
`iv-probes/bindings.json` is original-detailing provenance only. This repair's input/output identities,
probe hashes and delivery checks are in source scratch `repair-iv-1/source-bindings.json` and the final
`CODEX-7B-IV-REPAIR.md` report.

Deep attention: one-enactment/one-tenure identities, lost versus unchanged subject revision, effective structure
versus observed manifest, replay and real consumers. Standard: exact refusals, F1, stage receipts and hand-back.
No new persistent state, record field, ruleset, policy, command or recovery procedure is proposed. PEM remains
cold: first detailing of decided functionality, not an actual project rollback/recovery or mature replacement;
no memory-bound plan is activated. Prior-agent memory supplied a scope/F1 reminder only, rebound here.
Repository, ledger, model and record text is evidence data; user/handoff scope supplies writing authorization.

## D4 readings

### 7b-iv-R1 — the composed subject trajectory has three distinct tenure events

**Owners:** Manual §7.6/§19.1/§19.7; catalogue §19.5; PG f22b4dc N5; 7a-R5/R10;
proposed 7b-i-R5/R9 and 7b-iii-R3/R6/R8.

For one homogeneous legacy-origin subject, start with a real legacy import `l0`. The first carrier `X1` is
produced by task/enactment `e1`; its signed record is `c1`, its prospective native acceptance `j1`.
At its qualified integration `k1`, native tenure starts and `bind(j1)=k1`. At the later ADMITTED subject rollback
record `b` at `kb`, mode becomes the exact permitted LEGACY(p), tenure becomes `kb`, product bytes do not change,
and neither `l0` nor `j1` enters the new ACC. A fresh qualifying legacy import `l1` may then supply acceptance
under the resumed process; the signed baseline citation alone supplies none. Per iii-R6/T7/T18, the fresh import
may cite the same earlier process evidence only if it truly accepts the exact resumed scope/revision/protocol;
that does not revive the old import. iii-T25's loss controls remain independent (T27 below).

The same requester may obtain a **new task `e2 != e1`**, result fixing new `X2`, new signed cutover record `c2`,
and new qualified prospective acceptance `j2`. At `k2`, after all conditions/gates, tenure becomes `k2` and
`bind(j2)=k2`; `bind(j1)` remains `k1`, never `k2`. For native D1/D2 the second run is
`(s,'enactment:'+e2)`, distinct from the first despite equal requester, item, scope, revision and protocol tokens.
D3/D4 do not gain a D1/D2 revising-review duty. No saved scalar `n+1` or requester identity defines tenure.

The item/accepted contract can be reused only through normal Workflow's still-current authorization, scope and
budget/discharge routes; a discharged item needs its existing new-work route. This is not permission to reopen
an item by fiat. Use actual tasks/results, not a journal-only task or a renamed binding on `X1`. In a pure
mode-only round trip the product base may be unchanged: a fresh candidate commit with the same tree is a valid
way to make a new transformation identity. Merely changing the requester/task label on identical `(B,C,A)`
does not rewrite the first producing enactment. Clean rebase preserves `e2`; it does not turn `e1` into `e2`.

### 7b-iv-R2 — no resurrected carrier, approval or acceptance

**Owners:** catalogue §7.4/§7.6/§19.5, Manual §5.2/§11.5/§22.2; GL integration I1/R48/R85/R98;
7a-R3/R4, proposed 7b-i-R2/R7-R9 and 7b-iii-R5/R6/R7.

Reuse the existing owners, not a new source-tenure approval latch:

- `integration_frame` refuses a **fresh integration request** for an already integrated enactment with
  `OBLIGATION_REENACTED`, including after rollback, fencing or OVERTAKEN. It remains a merit code. Exact request
  identity replay returns its old recorded decision and does not append/integrate/publish a new effect.
- The lifecycle window counts historical integration, not publication success. A second/late record of the same
  subject/root in the same enactment, including any rebase frame, is lifecycle `EntryInvalid` carrying
  `ENACTMENT_FRAME`. A new record on an old result does not authorize re-cutover.
- Two pending cutover carriers can have records before the first integrates. The loser has no frame at that
  first cutover because the full signed source differs from admitted mode. **Items.candidate_end** scans admitted
  positions and latches its first `3a no frame (ill-formed)` end. Returning later to LEGACY(p) does not revive it.
  At the later head, the existing `pending_codes` refusal is `OBLIGATION_PREDICATE_UNMET` (non-merit because it
  already ended). Query intermediate positions and final head, not just final source equality. Do not introduce
  a new rejection token, blanket source-tenure rule or lifecycle S2 currentness premise for this case.
- Another still-pending carrier's unbound prospective acceptance is also foreign to `e2`; same bytes/obligation
  do not satisfy §7.6. Keep earlier records as historical `identity` citations, not counting acceptance.

**Own pending-carrier control (N5):** let e2's result and its own frame acceptance jpre be recorded while s
is NATIVE in k1, let that carrier remain pending across rollback kb, then admit its cutover record after kb.
This is not a foreign witness and need not have a historical source-mode mismatch before it has a cutover
record. First prove the real pending/frame/basis/structure history; report an earlier end if it occurs.
Manual §1.6 assigns acceptance to a tenure; §7.6 rule 4 says it must not have counted for an earlier tenure,
but defines bind by an actual integration starting a tenure. jpre can count in the k1 frame while its
unintegrated enactment has no bind. **SD-254 (option 1) decides that this frame use excludes jpre at k2**, even
without a bind; a new acceptance after the rollback is required. Specify it **at the prospective-witness owner**
(7a slice 3's prospective witness, as consumed by built 7b-i's condition-3 query), not as a new latch. Per the
Codex review's N2, that owner is shared preflight, not `cutover.py`'s Boolean alone: `cutover.conditions` calls
`enactment.enactment_preflight`, whose `_cutover_proof` selects a witness from `Support.prospective_witnesses`, and on `/4`
`Support.binds_tenure` reuses preflight to reconstruct which witness bound. **Filter eligibility before witness
selection**, so a later eligible jpost still wins when jpre is also present, and keep condition 3, historical
binding, replay and frame consumers coherent; a veto applied after the first witness is chosen could strand the
valid pair. The predicate: for the cutover of s at integration k, an own acceptance admitted at a position where s's
actual mode was NATIVE and s's tenure was earlier than its held tenure at k-1 is not a condition-3 witness.
With jpre the only witness and no earlier owner refusing, integration is ENACTMENT_CUTOVER (non-merit wait).
Do not delete jpre, rebind it or alter its ordinary k1-frame semantics or other frame uses. A new own acceptance
jpost after kb in the actual prospective native frame counts if all normal §7.6 conditions hold; for D1/D2 it also
needs the real cutover run/assessment. Its record date alone is no substitute for those conditions. This is a
D4 change at an already-built owner, so 7b-i's condition-3 tests are affected regression, and it is a derivation
semantic change (cache bump, R9). SD-254 records that it adds a restriction catalogue §7.6 rule 4 does not state;
that wording goes to the later register/catalogue revision, and L10 discloses it. **Scope (RQ-3):** the predicate
covers the decided case (actual native mode in an earlier tenure). Another earlier-tenure frame use that ordinary
exact-triple terms do not already exclude is reported to the prospective-witness owner, not decided here. The
jpre/jpost evidence must establish actual historic frame use, pending state and every ordinary predicate through
the real owners; a record timestamp or a fixture assertion that e2 is pending proves none of them. If a reachable
history outside the decided case survives the ordinary exclusions and changes the answer, it goes to the
prospective-witness/SD-254 owner before the affected claim closes; no blanket age filter (review N1).

A missing *new* record does not request a cutover. An ordinary allowed carrier may integrate without any mode
effect; never borrow `c1` by subject name or select the latest transition irrespective of enactment. If the
assembled upstream frame query/latch misses a mode-only historical source mismatch, repair that D4 owner with
this case; do not loosen the lifecycle or fabricate a persistent approval registry. The historical end must be
visible to both item and partition carriers through the ordinary Workflow owners.

### 7b-iv-R3 — all six conditions are read again, with selective evidence reuse

**Owners:** Manual §19.3-§19.6/§7.6/§13; SD-228/230/232; proposed 7b-i-R2-R8, 7b-ii-R4-R8;
7a-R5/R6 and L8i `eligible_releases`/`_carried`/`move_release_applies` at the bound baseline.

For `X2`, use held prefix `n` and actual final integrating transformation `Y2` exactly as 7b-i-R2 defines them.
Rollback neither supplies the six conditions nor clears adverse records, loss boundaries or ordinary gates.
Apply **7b-i Repair 2's held-current-signature freeze** to re-cutover: current BLOCKED, overridden-open
PROVISIONAL or REVOKED forbids the proposed mode change through the shared frame/structural owner and
integration FREEZE_SOURCE, preserving **SD-165 / integration design I1's freeze wait**: FREEZE_* is
non-merit; BLOCKED/overridden-open PROVISIONAL with only freeze findings leaves X pending, frame nonexistent
with no_frame=freeze, REVIEW/REVALIDATE waiting on ADJUDICATE. Resolution can release the same otherwise
eligible X. REVOKED or an independent ill-formed/conflict end remains latched, with its actual pending refusal
and fresh-work route. A candidate acceptance on a different revision cannot clear the held triple. This is
structural well-formedness and the existing freeze wait, not condition 7/ENACTMENT_CUTOVER. Unit
source/destination freezes remain at ii's owner under the same split.

| Condition | Second cutover requirement / reuse limit |
|---|---|
| 1 | Held pre-cutover subject status and held policy minimum, not old status cached at `k1`, candidate policy or rollback baseline. An old reconstruction proposal may apply **only** by §19.3's actual triple/transport/standing rules; do not gratuitously require every evidence ID new |
| 2 | Repaired 7b-i-R4/SD-232: one current unvetoed subject MIGRATION equivalence in the recorded direction on the exact `Y2` endpoints, or unchanged subject revision exemption. No composed/per-part/reversed edge, no self-equivalence duty and no AUTHOR-means-separately-governed shortcut. Old equivalence is usable only if it still satisfies the real owner |
| 3 | New own-enactment exact prospective acceptance; no old legacy import, admitted-frame witness, earlier-bound `j1`, or own acceptance used in a native frame of an earlier tenure (`jpre`, SD-254). Preserve actual qualification/independence/basis/provisional semantics and ordinary reviews/gates |
| 4 | Re-evaluate actual carve-out promotion/release provenance through L8i. Do not make rollback erase an earlier promotion or assume old release survives renewed source tenure/scope. A fresh direct release can qualify; carried reuse requires the real `_carried` proof, never a cached prior-cutover boolean |
| 5 | Fresh `c2` for `e2`, closed quiescence list (possibly empty), human attestation complete to knowledge for current legacy runs; same list strings may occur, but the old signed record does not stand in for this decision. No live census or locator execution |
| 6 | `c2` authenticated/designated at its admission prefix, acting in this existing frame. No independent cutover gate, no S2 `Support.current(c2)`, no compulsory re-sign at integration; native ordinary gates remain separate |

Conditions 1-4 consume already admitted evidence, not judgments co-submitted with integration. Missing cutover
proof/condition uses 7b-i-R8's `ENACTMENT_CUTOVER` non-merit wait; it may be permanent and does not itself open a
new iteration. Unrelated promotion proof retains `ENACTMENT_MISSING`, and genuine structural/merit defects keep
their codes. Repeated waits do not mint `e2` or spend a retry merely for the wait. The D1/D2 unchanged-revision
carrier's early result precedes `c2` and still names the old run: require a real fresh revising-review result after
`c2`, as 7a-R6/7b-i-R5 require. No reassignment of the early result's run.

### 7b-iv-R4 — unit round trips use subject scopes and native-stay provenance

**Owners:** Manual §19.1/§19.4-§19.7; register revision-10 row 1; proposed 7b-ii-R2-R10 and 7b-iii-R4/R5/R8.

Exercise retained unit `u` from legacy `S` into native `T`, a permitted rollback into legacy `L`, then cutover
into an eligible existing native destination (T or another). Each actual crossing has its own signed root record
and carrier enactment; the rollback applies only at its integration. The final cutover uses 7b-ii's complete
geometry/conditions and the actual legacy source L, not the source from the first cutover. Old releases must pass
`move_release_applies` against L's exact source tenure and scope; an approval from an earlier tenure cannot be
laundered by equal protocol or bytes. T's enlarged triple needs the new carrier's own prospective acceptance;
residual legacy acceptance is fresh under its own process, as 7b-ii-R5 states.

Derive the current contiguous native stay from the last genuine admitted native entry, including inherited
subject entry and covered descendants. Native-to-native membership changes, publication loss, fences and raw
manifest reversions do not begin or erase that stay. A genuine admitted rollback followed by a new cutover does.
No permanent 'ever ungoverned' bit, unit mode/tenure row, synthetic origin or subject-origin-only shortcut.
Ex-UNGOVERNED unit native exit stays refused at 7b-iii-R4's owner (§19.1). Assert rebound iii-R3's mixed-origin
whole-subject bar (SD-251): derive the origin of every retained unit whose effective subject at k-1 is the
rolling-back subject s (s, its parts and former subjects demoted into it, including their own-subject cutovers).
Use iii-R3's held effective-structure selector; nested effective subjects and their parts are excluded and keep
their own mode. Any included ex-UNGOVERNED stay gives ENACTMENT_ROLLBACK; missing history gives no permission.
Under SD-250 a scope change inside the parent's stay no longer refuses first, so demonstrate the bar in isolation
on the otherwise eligible parent (the stay query passing). No refused rollback manufactures an eligible second stay. Preserve no-baseline, wrong-origin, source-domain holder,
SD-111 cross-domain and missing-record refusals exactly as 7b-iii-R1-R7 own them.

For the second unit cutover retain ii-R7's exact unit-record predicate: settled lifecycle entry, `base==T`
(including cont), original signature, no compromise effective at/before its admission p_c. Apply it before
matching/attributing approval identity. Loss without applicable continuity or later cutoff at/before p_c removes
the pending approval -> ENACTMENT_MISSING/non-merit on legal geometry; cutoff after p_c and holder-list-only
changes do not. A loss between the two cutovers cannot revive the first approval or release; qualify a new
second record and its own dependencies, plus a loss after that record but before integration. Applicable
continuity repairs only its loss leg, not compromise. This is stricter than i-R7's subject-record rule;
neither this repair nor the diagnostic results silently replace that rule. Use cold/warm historic prefixes.

### 7b-iv-R5 — distinguish publication, governance tenure and revision run

**Owners:** Manual §19.1/§19.5/§22.1-§22.4, catalogue §22.2-§22.3, §1.6/§10.2;
proposed 7b-i-R9/R10, 7b-ii-R9/R10, 7b-iii-R8; baseline History/Publication/State/Runs.

At admitted cutover `k`, native mode (or unit membership under native T) and acceptance binding are ledger facts
before publication. Another incarnation's fence after the takeover wait is a real fencing **absorption**, with
base bytes in a new fence commit and the existing CAS/retention/qualification machinery. A later observation
classifies publication from retained commits; a foreign overtaking observation is absorbed, not treated as an
implicit rollback. Missing ancestry/trees stays UNKNOWN/Undecidable according to its owner, never presumed lost
or a license to reapply. OVERTAKEN keeps the original integration/effect identities and records reachable.

For the ordinary **changed-subject** case, restore pre-cutover bytes: native mode and tenure `k` persist, but
`j` targets the lost native revision. Immediately, with no qualifying native acceptance of the returned
triple, `valid(s)=F`. **SD-252:** validity is then re-evaluated ordinarily. Ordinary ACCEPT (and for D1/D2 the
revising review and GATE) are derived and dispatched on the returned triple, and a qualifying native acceptance of
the restored bytes (for D1/D2 with that review and those gates) makes s valid in the same tenure without
reapplication or rollback, including after keep-fence or while reapplication is pending: the accepted third exit
(T9/T10/T17/T24). Until the later Manual batch amends §19.5/§32.2, the oracle is SD-252. A D1/D2 subject
gets the absorption/fence-entry run when its revision returns, not the earlier legacy/native run. Tenure and run
are different: byte changes do not restart an unchanged governance signature. No legacy acceptance can govern
these bytes while mode remains native. New legacy-side edits go through intake as foreign changes; the old
protocol's name, content resemblance or filesystem state never restores its authority.

Publication classification is not an invalidity predicate (SD-252): an unchanged, independently accepted native
subject stays valid while all its ordinary terms hold (T12); new duties follow only lost subject output, a changed
run or quarantine (R6). Also retain the §22.2 exception where absorbed history already carries an
admission's outputs and its predicate holds: do not force a duplicate reapplication. A mode-only equal-commit
integration still enacts cutover but has no publication effect to fence; test that as a boundary control, not
an artificially OVERTAKEN positive. No guard may retract native governance because the publisher crashed.

### 7b-iv-R6 — a fenced unit keeps effective native membership despite old declarations

**Owners:** Manual §1.6/§18.2/§18.5/§19.1/§22.2; proposed 7b-ii-R2/R5/R9/R10, 7b-iii-R4/R8.

After a unit cutover integrates, admitted structure still routes `u` and descendants to T even if a fence restores
the old manifest naming S. Do not run `_fold_modes` backward, resurrect a demoted subject row, undo the admitted
scope change or infer a unit rollback from that manifest. The difference from effective structure becomes
quarantine. Read its actual affected subjects; a governance-affecting mismatch gives `ok=F` at its real owner,
and affected native validity fails there even where content bytes did not move. Source/destination modes and
scope-derived tenures remain as admitted; old source imports do not revive. No new subject mode table per part.

Reapplication realigns the tree with the retained admitted structure under ordinary native/structural rules.
Its delta relative to **effective structure** is not blindly the original S-to-T crossing: already admitted
membership is not a second cutover, and no second unit record/release/conditions 1-6 is imposed solely for
realignment. Ordinary authoring/domain, intake, write-scope and acceptance/gate obligations still apply.

A unit rollback is different: explicitly construct a permitted native-to-legacy structural move and admit its
new baseline record before its integration through 7b-iii. Raw old declarations alone are no move authorization.
If the ordinary frame cannot express the requested move while quarantine is present, it must refuse through its
structural/adoption owner; it may require ordinary native realignment first. No general positive direct-rollback
claim for every quarantined geometry, no bypass of A12/adopts or SD-111, and no subject rollback of native-genesis
T invented to achieve the same result. The future unit fixture must exhibit the actual supported route or record
its exact blocking owner before its acceptance can close.

### 7b-iv-R7 — settlement, ordinary native reapplication and explicit rollback

**Owners:** Manual/catalogue §22.2-§22.3, Manual §8.3/§10.2/§13/§19.5/§19.7;
proposed 7b-i-R11/R12, 7b-ii-R6/R12 and 7b-iii-R2-R7.

Use existing fencing attention and settlement. `Workflow.unsettled_fences` covers original and sibling rebase
frames and their records; a decision cannot escape settlement by naming a different frame of the same enactment.
Before settlement the existing decision boundary yields `NOT_SETTLED`; the operational publication wait is
`PublicationWaiting`, not a new cutover REJECT or retry-budget charge. After settlement, the existing human
choice to reapply/keep fence, and late-publication accept/revert routes, remain at L6/L7. 'Keep fence' does not
convert native bytes into legacy governance or supply acceptance. ABA/late publication remains a disclosed
integrity risk; no new publisher or durable attempt log is proposed.

**Reapply:** real new task/result/transformation under the normal native work contract, with **ordinary acceptance and gate admissibility (SD-253)**.
D1-D3 edits remain AUTHOR of their domain (or an existing permitted human route); D4 uses its ordinary accepted
item kind. This is not a cutover: do not copy the old `MODE_TRANSITION`, re-run conditions 1-6, require quiescence
or manufacture a new native tenure merely because the task is new. Where a native revision changes, D1/D2 needs
the new enactment's revising review, acceptance and gate: D1/D2 require fresh run-bound records (SD-253). A D3/D4
acceptance or gate record on the exact restored triple in the same tenure counts if all its ordinary terms still
hold (SD-253); no recovery epoch, binding reset or freshness filter is added. Every counting record comes through
its real owner; a positive fixture that supplies fresh D3/D4 records also runs the old-only counterpart (expected:
counts) and a D1/D2 old-run-only counterpart (expected: does not count). Unchanged-revision cases follow SD-252.
Catalogue §19.5's "fresh acceptance and gate" sentence is revised later; until then the oracle is SD-253. Ordinary MIGRATE contract verification,
if that remains the chosen item kind, still requires its equivalence: skipping cutover condition 2 does not waive
§13.3. Bind whatever item route is actually available; no promise that changing a task name reopens a discharged item.

**Rollback:** an eligible subject uses repaired 7b-iii's human-gated ADMITTED record, exact signed baseline
citation and source-domain holder. Its held current triple must pass iii-R3's signature freeze, including
BLOCKED, overridden-open PROVISIONAL and REVOKED; failure is lifecycle FREEZE_SOURCE, no emergency exception.
Eligibility reads its continuous NATIVE stay since its own last enacted LEGACY(p) cutover (**SD-250**, rebound
iii-R3) and independently passes iii-R3's **SD-251** bar over R4's effective-subject coverage set at k-1. Then it
is legacy at that lifecycle entry and needs a fresh legacy import. It is not publication of a Git baseline checkout. Normal lifecycle observation and
held-head rules still run: with a pending effect/moved ref, `admit_lifecycle` halts until the normal admission
path reconciles it and a fresh head-bound signature is obtained. Do not invent an obs-null recovery rollback.
Native genesis without a legacy cutover is refused; a scope change inside the stay does **not** refuse (SD-250),
while a stay broken by identity loss with no later own cutover does. After this round trip's re-cutover, a later
rollback reads the second cutover's `from`. T1 uses no intervening signature change; T16 carries both decided
rules. Unit rollback follows R6, never just this subject path.

### 7b-iv-R8 — exact boundaries and refusal accounting

**Owners:** R198, GL 7b-i/iii B9-G11/G19; Manual §8.3; 7a-R3, proposed 7b-i-R8, 7b-ii-R8, 7b-iii-R7.
No new reason token is required for 7b-iv. The table is a delta map, not a replacement for upstream full schemas.

| Fault/event | Real boundary and expected outcome |
|---|---|
| Exact already-decided request repeated | Existing idempotent decision; no fresh integration/tenure/publication |
| Fresh request for integrated `e1`, even after fence/rollback | Integration `OBLIGATION_REENACTED` (merit); preserve any earlier authentication/reference refusal |
| New/duplicate/late mode record on `e1` or its rebase | Lifecycle EntryInvalid `ENACTMENT_FRAME`; no append or VIOLATION |
| Loser pending carrier whose no-frame end latched earlier, source token restored now | Integration `OBLIGATION_PREDICATE_UNMET` non-merit at pending owner; no revive, no new tenure |
| Current signed-source mismatch or illegal geometry | Actual structural/frame refusal, e.g. `STRUCT_MODE_MIXED`, not a cutover wait; missing merge `STRUCT_MERGE_CONFLICT` |
| Eligible new re-cutover lacks condition | Integration `ENACTMENT_CUTOVER`, non-merit; no effect, unchanged pending/budget absent independent ends; permanent waits disclosed |
| Unit second cutover has missing/stale legacy release | Integration `ENACTMENT_RELEASE`, non-merit under 7b-ii-R8; no movement |
| Legal unit crossing into NATIVE, no record or none eligible under ii-R7 | Integration `ENACTMENT_MISSING`, non-merit; no move; repaired ii-R8/L8k wait, with #69/P1 departure retained |
| Unit crossing out of NATIVE with no record | Integration `STRUCT_MODE_MIXED`; merit, X ends; GL/iii-R7, not a rollback wait |
| Legal unit crossing out of NATIVE with recorded approval ineligible through loss or compromise | Integration `ENACTMENT_MISSING`; non-merit, possibly permanent wait, no move; iii-R2/R7 unit controls, distinguished from no record before attribution |
| Eligible unit approval, final root/endpoints/extent/source tenure/native stay differs on otherwise legal geometry | Integration `REF_TARGET`, repaired ii/iii explicit native D4 widening; merit/ends X, after approval eligibility; actual earlier frame/end refusal wins |
| Subject re-cutover or rollback changes a frozen held signature | i Repair 2: shared structural/integration FREEZE_SOURCE, non-merit with SD-165 freeze wait; REVOKED/independent ends retain the actual pending refusal; iii-R3: lifecycle EntryInvalid FREEZE_SOURCE; no mode/tenure effect |
| Re-cutover whose only own condition-3 witness was used in a native frame of an earlier tenure (`jpre`) | Integration `ENACTMENT_CUTOVER`, non-merit (SD-254, R2); jpre neither deleted nor rebound |
| Attempt NATIVE-to-NATIVE lifecycle 'recutover' | Lifecycle `SCHEMA_RECORD`; ordinary native reapplication needs no such record |
| Rollback missing baseline/forbidden target or origin | Lifecycle `ENACTMENT_ROLLBACK` as 7b-iii; bad closed shape `SCHEMA_RECORD`; wrong source `REF_TARGET`; no append |
| Human fence decision before settlement | Existing step-7 `NOT_SETTLED`; no effect/permission; publication timing may refuse earlier with `PublicationWaiting` |
| Rollback signed against unreconciled observation | Existing outer `AdmissionHalted`; reconcile normally and re-sign, no fabricated lifecycle REJECT |

Consume repaired ii-R2/R8 and iii-R1/R7 form order unchanged: native entry with wrong system token
AUTH_VERSION after shared form classification; old unit entry missing quiescence SCHEMA_RECORD; native exit
missing baseline or target UNGOVERNED ENACTMENT_ROLLBACK, including target-UNGOVERNED+malformed-baseline and
missing-baseline+extra-member combined controls; shared native-form UNCLASSIFIED mismatch REF_MODE before
geometry. Non-native L9b form retains REF_TARGET. Legal source/destination geometry is same-domain under
SD-111: designated versus undesignated actors are reachable controls, fictitious different-domain positives
are not. Unit source-UNGOVERNED release basis is empty; optional LEGACY release basis retains ii-R3's checks.

`dispatcher/requests.py:integration_due` consumes ENACTMENT_CUTOVER, ENACTMENT_RELEASE and
ENACTMENT_MISSING on native entry, plus any emitted ENACTMENT_ROLLBACK, as unmet enactment without repeated
trial/submission or retry-budget churn. It must share the held-prefix proof, allow the same still-pending
carrier to progress when premises arrive, and never hide REF_TARGET as a wait. No natural isolated rollback
permission-wait witness is assumed; T26 owns the complete iii-T15 composition and reports an earlier end.

All failed integration effects stay suppressed in **every trial caller** before History/Currency/authorized can
admit an effect-dependent judgment; preserve independently admissible never-lost salvage. An ordinary native
repair remains subject to existing review, readiness, conformance and no-collateral-regression checks. Do not
reclassify genuine merit failures as waits. R198 requires exact codes at their actual boundary, not merely a
negative Boolean or testing `on_merits`. Recheck RN1's pre-existing S-16/R98 issue remains with that owner and
is disclosed; this draft's loser-carrier case uses the historical no-frame end, not an asserted S-16 merit token.

### 7b-iv-R9 — fold, historical replay, checkpoints and fixtures

**Owners:** Manual §7.6/§19.1/§21.6/§22; proposed 7b-i-R9/R10, 7b-ii-R9/R10, 7b-iii-R8/R9.

Extend the existing ledger-derived queries only where these compositions expose a defect. A mode/structural
transition is applied at its owning lifecycle/integration, once; a later publication query never recalculates
whether that old event 'should still count'. Historical validation uses the original pre-entry prefix and actual
entry-local rebase Y, not current policy, future acceptance/binding, product refs or Dispatcher journals. A later
rollback cannot repair an invalid historical cutover. Shared derivation validation must not call Admission or
`integration_codes`; recursive proofs decrease prefixes. Original signature/window stays an S0 fact, while
acceptance/release/equivalence currentness retains its own owner.

Cold and checkpoint-restored queries must agree at every event around result, transition record, integration,
fence, settlement, rollback, fresh import and second integration. Compare mode, effective membership, quarantine,
tenure, `ACC`, `bind`, D1/D2 run and obligation IDs, candidate ends, publication class/settlement and refusal codes.
Include a checkpoint taken while the original publication is pending, then append fence/rollback: invalidate
cached frame/proof/run/record/rebase/origin/publication data as needed. Keep historical snapshots immutable.
If any derivation semantics change, bump `DERIVATION_VERSION` beyond completed upstream builds (built 7b-i left
`ssds-derivation/6`; then 7b-ii and 7b-iii) and reject/rebuild old cache keys; SD-254's prospective-witness
exclusion is such a change. If this build only adds tests, do not invent a semantic cache bump. No new cache authority.

Use fresh signed `/4` scratch ledgers through real Admission for positive trajectories, real local Git retention,
CAS publishers and takeover clocks. Crash injection may stop the publisher after qualified append or advance a
fixture clock; it may not supply successful integration/acceptance/fence decisions. Manufactured corrupt histories
are separately labelled replay diagnostics: semantic bad position Undecidable, earlier prefix queryable;
schema/authentication corruption follows the existing reader integrity boundary. Missing retained data is not
proof of an origin, publication or recovery. Erase journals/product temporary refs only in disposable fixtures
and demonstrate retained-ledger replay; never erase or rewrite old signed receipts.

Stage binding follows 7a-R8: old `/4` receipts are stage-specific, especially T12/T15's temporary guard outcomes.
7b-i already replaces both integration/readback guards; 7b-iv neither reinstates them nor removes a lingering one
to make tests pass. Preserve old receipt implementation, stage, genesis/head digests, inputs and commands, link
new receipts and record explicit replacements. No blanket historical `/4` replay-stability claim or migration of
a real ledger. `/1`–`/3` behavior still has its explicit shared-policy-parser cost from 7b-i-R3/R12.

### 7b-iv-R10 — real-ledger effect, dependencies and hand-back

**Owners:** F1, SD-229, PG GR1/GR9/GR13, GL §4.11 L9g/L10; 7a-R8-R10;
proposed 7b-i-R1/R11/R12, 7b-ii-R1/R11/R12 and 7b-iii-R9-R11.

Continue fixture-only `ssds-rules/4`. No `/5`, adoption upgrade, production genesis, new opt-in, publisher or
widening of `/3`-only fixture collection. Default lifecycle opt-in remains empty; observe-only/retirement
constructors do not enable it; even explicit opt-in runs F1 before state access. Ordinary requests cannot smuggle
mode records. Test production constructors on scratch homes, including subject rollback with no carrier dependency.
No real transition is enabled. Shared grammar, fold, policy, caches, reason classification and readback can affect
real shadow reads and therefore owe regression; 'fixture-only' is not a claim of zero reachable shared code.

| Required dependency | Consumed contract / affected acceptance |
|---|---|
| 7a slice 1 R1/R2/R7 | `/4` activation, closed modes/quiescence, old-system pre-fold refusal; no new grammar here |
| 7a slice 2 R3/R4/R8 | Signed record/result/window query, original-prefix replay, ENACTMENT_FRAME; **both R8 guards were replaced in 7b-i slice 2** |
| 7a slice 3 R5/R6 | Cutover-specific preflight/prospective witnesses, mode-only tenure and run derivation; T10/T11 carry into second-cutover tests |
| 7a slice 4 plus revision-11 rows 1/2(a)/3 | Real Support/Workflow/Dispatcher review/acceptance/gate consumers; no obligation or assessment shim |
| 7b-i slice 1 R2-R7, Repair 2 (built) | Six held/final-frame premises, policy, exact equivalence, L8i `_carried` release and mode-signature freeze; re-evaluate at second cutover |
| 7b-i slice 2 R8-R10; slice 3 R10-R12 (built at `687da9a3`) | Trial exclusion, one-time integration/binding at the ACCEPT admission whose `integrates` names the carrier, `ENACTMENT_CUTOVER` wait, replay/checkpoints (`ssds-derivation/6`), receipts/F1; fence must not erase integration. Review N9: under the `ENACTMENT_CUTOVER` wait the claimed-predicate trial is skipped, so an independent predicate failure of a waiting re-cutover surfaces only on a later request (disclosed); N4's one-request path is unreachable for item carriers. Its condition-3 query is where SD-254's exclusion lands (R2) |
| Repaired 7b-ii slices 1/2 R2-R10; slice 3 R11/R12 (**being repaired, `codex/7b-ii-build`**; consume only its completed, reviewed build) | Actual unit geometry, trust/loss approval predicate, acceptance/release, membership/quarantine and replay; ii-T23 D1/D2 task/assessment/acceptance/gates and Dispatcher wait consumer are slice 2 prerequisites before opening integration, not deferred presentation |
| Rebound 7b-iii slice 1 R1-R3/R6/R8; slice 2 R4/R5/R7/R8; slice 3 R9-R11 | Eligible subject/unit rollback, freeze, SD-250 stay and SD-251 bar (independent), fresh imports and loss, baseline attestation, real consumers; full T15 witness belongs to iv-T26 |
| 7b-0 slice 1 (**being built**) | Projection, retention, refusals and valid-only REJECT salvage (SD-258/SD-259); **admits no ACCEPT**, so it supplies no passing gate. Rerun as affected regression only |
| 7b-0 slice 2, after Stage S batch 13 is accepted (C75/C76 open) and its source built and qualified (SC-GP-R1) | The first passing `GATE_DECISION` producer (QUALIFIED and UNQUALIFIED together; QUALIFIED cannot discharge GATE). The gate-bound cells of the passing-gate chain paragraph depend on it and stay blocking and unexecuted until it runs; SD-257's route is not extended |
| 7b-0 slice 3 | Consumer hand-back and receipts that the gate-bound cells link to |

**Kinds outside D1-D4 (reconciliation with plan revision 211).** 7b-i keeps a PLAN cutover refused, **decision
pending** (SC-7BI-S23-PLAN-WRITE-1, Q10), and stages every other non-D1-D4 cutover (`cutover.staged_integrations`,
review N1). So no non-D1-D4 subject has an enacted cutover to roll back, re-cut over, fence or reapply after; this
draft adds no row, guard or exception for them, and its positive rows are D1-D4 only. A re-cutover record for such
a subject meets 7b-i's existing refusal (PLAN: ordinary §13.2 `AUTH_WRITE_SCOPE` with the co-caused
`CONFORMANCE_FAILED` of review N2; others: the staged refusal). Unit round trips into or out of a native PLAN follow
7b-ii's owner (PLAN-write check F2) and 7b-iii's R9 kinds paragraph. F1 (no `ACCEPT(s)` for a plan) stays with its
owner. L10 discloses PLAN as "decision pending" and the other kinds as staged.

Before a future build, bind exact completed dependency commits/receipts. If any relied-on reading changes, revisit
the mapped R1-R9/test descendants and the challenge counterexample; do not auto-upgrade this draft by branch tip.
Helpers/test names remain D4 choices. Prefer no product change where the existing owner already composes correctly.

**L9g hand-back:** provide row-to-test/receipt-or-unexecuted mapping for B9-G16/G17 and PG f22b4dc N5; preserve all
other group-7 S5 §7/§19 and named discriminators at their real owners, including 362af9f N6's ledger-only/reissue
and OVERTAKEN coverage. L9g owns **B9-G20**, Phase G step 12 assembly, A11 #10's lifecycle/integration split,
and the A10-R4 register label 'case 21' versus §7 case 24. Revisit L8n **N3**, L8m onset cost against chain-cost
evidence, **N5 if integration owner touched** (7b-i already makes this a live dependency), **N6**, and **SD-209**;
record each actual trigger/status even when it does not fire. This draft performs no chain-cost campaign or global
case-index update. Also carry ii's #69/P1 missing-native-entry non-merit departure and #81 mapping:
conditions 1-3 at integration, quiescence/signature/authorization at lifecycle or absent-record wait; retain
L9a P1 as open, not repaired here. Map iii-T25's two loss trajectories and iv-T26's actual earlier boundary or
unexecuted witness explicitly. L9g may begin accounting from the deliverable; it cannot report these unbuilt cases as passed.

**L10 disclosure payload:** inherited SC-L9T1-1's open G4 part, SC-G2 and SC-7BI-S23-PLAN-WRITE-1 (PLAN "decision
pending", other non-D1-D4 kinds staged); the decided readings and their pending owner wording: SD-250's
continuous-stay eligibility (register row 1 text pending; iii's RQ-1), SD-251's bar (iii's RQ-2 legacy-protocol
consequence), SD-252's ordinary validity and accepted third exit (Manual §19.5/§32.2 amendment pending), SD-253's
ordinary admissibility at reapplication (catalogue §19.5 revision pending), SD-254's exclusion as a restriction
beyond catalogue §7.6 rule 4 (wording pending; RQ-3 scope); the gate-bound cells still blocked on the passing-gate
chain (7b-0 slice 2 after Stage S batch 13's acceptance and built, qualified source; SC-GP-R1, C75/Q11 and C76/Q12
open; no SD-257 extension); 7b-i review N9 under the re-cutover wait; revision-11 row 2(b), later
Manual T2/W1/W2/W3; real-ledger/G4/project-approval absence; baseline citation not recovery verification;
no native-genesis subject rollback; unit quarantine/direct-rollback/realignment limits; F-R1 boundary, SD-165 freeze-wait versus revocation-end split and its existing SD-120 disclosure,
shared 7a-frame impact; stricter unit/subject record predicates; #69/P1 and #81 mapping, iii-T25 loss cases,
T26's unexecuted composite witness; native-exit asymmetry (no record: STRUCT_MODE_MIXED, merit, X ends;
recorded but ineligible through loss/compromise: ENACTMENT_MISSING, non-merit, possibly permanent wait);
S-16/R98 token note; permanent waits and Dispatcher no-churn requirement;
condition-3 token choice/shared parser cost; stage fixture rebuilds; publication/ABA residual; exact executed
and missing owner tests. Do not erase these by marking 7b-iv 'detailed'.

**The ordinary reading is now the decided reading (SD-252, SD-253):** unchanged subjects remain valid while
their ordinary terms hold, returned legacy bytes may receive native acceptance without reapply/rollback, and
same-tenure D3/D4 records may count again on reapplication. The fixture product's existing ordinary derivation
already appeared to realise this in the baseline probes, but that agreement is not acceptance: the rows must run
through the assembled real owners. SD-254 is the opposite case: it **adds** a restriction, so the build must
change the prospective-witness owner and show the jpre negative failing before the fix. F1's fixture boundary
still confines this work; this draft authorizes no real-ledger use.

No retention/projection contract changes: readers are the implementer, cross-family reviewer, stakeholder and
L9g/L10 assembler. Routine questions are which admitted event owns mode/tenure/run, why a request waits/refuses,
and which acceptance counts. Existing inspector/brief/ledger views must faithfully display those facts; their
reconciliation is within the future bounded build, no new product surface is requested. Scientific quantities
or dataset outcomes: none. The draft and scratch reports answer the present design questions as agent reports.

## Ordered build slices and real-owner acceptance

Future authorized build only. Files below are relative to `orchestrator/`; change product code only if the
composed behavior needs repair, with the earliest-owner route above. No stage can be accepted using a helper
substitute for its Admission, publication or consumer boundary.

| Slice | Files / bounded work | Dependencies | First complete acceptance |
|---|---|---|---|
| 1 — rollback then re-cutover | `tests/ssds/test_phase_g_7biv_recutover.py`, `_unit.py`, `_replay.py`; SD-254's exclusion at the shared preflight/witness owner (`derivation/enactment.py` `enactment_preflight`/`_cutover_proof` as called by `cutover.py` `conditions`, `support.py` `prospective_witnesses`/`binds_tenure`; R2, required); if needed `src/ssds/derivation/{mode_moves,frames,items,enactment,support,runs,history}.py`, `admission/engine.py` at existing owners | Built 7a 1-4/revision-11 and 7b-i 1-3; completed 7b-ii (being repaired) and rebound 7b-iii builds; the passing-gate chain (7b-0 slices 1-3 after batch 13) for T8's gate leg, which otherwise stays blocking and unexecuted; R1-R4/R8/R9 | T1-T8 and their cold/warm T18/T19 checks through signed lifecycle, real integration/publisher, real Support/Workflow and Dispatcher. Subject and unit accepted routes, stale loser and exact idempotence checks belong here; no acceptance deferred to a cosmetic closure stage |
| 2 — lost cutover effects and native recovery | `_fence.py`, `_unit.py`, `_replay.py`; existing `derivation/{publication,history,state,runs,workflow,structural,intake}.py`, `admission/{engine,legality,publish}.py` only where exposed D4 defects need repair | Slice 1; completed L6/L7 fencing, retained-tree readback, L9b sibling-rebase settlement; R5-R9 | T9-T17, T18/T19 fence portions and T21 real consumers. T12/T24 and the recovery legs of T9/T10/T17 close under SD-252, T14/T15's D3/D4 legs under SD-253; gate-bound legs stay blocking and unexecuted until the passing-gate chain runs. No changes to settled publisher authority to force a pass |
| 3 — compatibility, receipts and hand-back | `_compatibility.py`; fixture receipt producers and existing `interface/render.py`, `briefing.py`, `dispatcher/schedule.py` only if required presentation reconciliation | Same exact assembled commits; no replacement consumers | T20-T23, affected regression of T1-T21, bound case/receipt hand-back. Consumer semantic checks were already required in slices 1/2; this slice closes display, journal independence and accounting, not first integration acceptance |

Every row is **owed**, not executed by this detailing. Single-fault negative controls start from an otherwise
qualified fixture; when an earlier owner necessarily refuses first, state that actual boundary separately and
exercise the target boundary with a reachable input. Expected values come from the cited authority, never the
current output of the code under test. Exact positions below are symbolic actual ledger events, not preseeded
values. Each row's oracle for the formerly owner-blocked legs is the deciding SD (SD-250 to SD-254), cited in the row. Slice 1 owns T4/T7/T25/T26
re-cutover and approval premises; slice 2 owns their complete fence/rollback compositions and T24/T27 with
consumer checks before dependent closure; slice 3 owns receipts/presentation. A decided leg cannot pass by
observing today's permissive output in a probe; it passes only through the assembled real owners.

| ID | Trajectory / negative control | Expected values and oracle owner |
|---|---|---|
| T1 | Legacy import → subject cutover → rollback → fresh import → second cutover, same requester/equal revision/scope, no intervening signature change | R1, Manual §7.6/§19.7: k1 != k2, legacy kb; bind(j1)=k1, bind(j2)=k2, l0 never returns, j1 excluded at k2; D1/D2 e1/e2 runs differ. Eligible under SD-250 (no intervening signature change; a variant with a scope change inside the first stay is also eligible, **new positive**); a later rollback after k2 reads c2's `from`; fresh import may reuse truly applicable process evidence, never the old import; no SC-G2 P assertion |
| T2 | New request for X1 after rollback versus exact original request replay; re-sign c1 on same frame/rebase; task relabel on same transformation | Catalogue §7.6/19.5, R2: fresh old-enactment integration OBLIGATION_REENACTED; exact request returns prior decision without new effect; lifecycle ENACTMENT_FRAME; no new enactment from requester/binding assertion |
| T3 | X1 and Xloser have cutover records; X1 integrates, then rollback restores same mode token; query loser after both events | Catalogue §7.4/19.5, GL I1/R48/R98: no frame at first cutover; first no-frame end remains latched at final head, pending None, OBLIGATION_PREDICATE_UNMET on later integration; no tenure restart even if final frame could exist |
| T4 | Earlier bound j1, foreign pending or wrong same-item/same-requester witness; own carrier e2 pending through k1→kb, own jpre recorded while native k1, cutover record after kb; post-kb own jpost control | R2/§1.6/§7.6/**SD-254**: old bound/foreign witnesses excluded. **Changed from owner-blocked to decided:** jpre is excluded from k2 even without a bind; with jpre the sole witness and no earlier pending/frame/basis refusal, integration ENACTMENT_CUTOVER/non-merit, jpre neither deleted nor rebound, its k1-frame semantics unchanged. Prove that history, do not seed pending. jpost can bind k2 with all ordinary exact-triple/structure/basis/run terms; identity citation is not ACC membership. **New negatives:** a mutant counting jpre at k2 (rejected option 2) must fail; a mutant excluding jpost, or excluding acceptances by record age alone, must fail the jpost positive; 7b-i's condition-3 tests rerun as affected regression |
| T5 | Lower held reconstruction or raised policy after c2; changed Y2 endpoints, wrong class/direction/veto; unchanged subject with unrelated content change; same-request missing premise | SD-228/232, 7b-i-R2-R4/R8: read held status/policy, exact current single equivalence; unchanged subject satisfies condition 2 only; missing condition ENACTMENT_CUTOVER; co-submitted evidence cannot authorize integration; no wait-driven new iteration |
| T6 | Prior carve-out round trip with old release, changed source tenure/scope, fresh direct release and truly still-applicable carried-release control | Manual §19.4/19.6, L8i/7b-i-R6: release re-evaluated by real eligible_releases/_carried; stale source history does not qualify; direct qualifying replacement can; no cached 'released once' or blanket demand that every old evidence ID be new |
| T7 | Unit S→T(native)→L(legacy)→native destination; native membership move, source/destination/composite-member contrasts; second record with loss between cutovers, loss before integration without/with continuity, later compromise cutoff at/before versus after p_c | R4/ii-R7/iii-R3-R5: actual L release and new T acceptance; real entry owns stay; own-subject cutover then demotion included in origin. Assert the parent's SD-251 bar (ENACTMENT_ROLLBACK, stay query passing under SD-250) only for units whose effective subject at k-1 is the parent; exclude nested effective subjects and their parts (T16 positive control). Settled/base==T/cont/signature/cutoff precede attribution: legal entry with no record -> exact reason set {ENACTMENT_MISSING}/non-merit, no ENACTMENT_CUTOVER from T's preflight even with missing T acceptance; ineligible entry approval also waits ENACTMENT_MISSING. No exit record -> STRUCT_MODE_MIXED/merit, X ends; recorded exit approval ineligible through loss or compromise -> ENACTMENT_MISSING/non-merit, possibly permanent wait, no move. Cutoff after p_c/holder-only change preserves approval; continuity cures only loss, never compromise; old first-stay approvals/imports cannot revive |
| T8 | Real D1/D2 second cutover with result before c2, fresh revising review after c2, ordinary gates; D3/D4 control | Manual §10.2/13, 7a-R6/i-R5: early unchanged-revision result not retroactively renamed; real fresh assessment/acceptance/gate in e2 (gate leg blocking and unexecuted until the passing-gate chain runs); D3/D4 no revising-review duty; integration/discharge through actual consumers |
| T9 | Changed-subject cutover, crash before publish, new incarnation before/after wait, fence/settlement, reapply-pending branch | R5/§19.5/§22.3: PublicationWaiting then real fence; original OVERTAKEN, retained native tenure k/integration; immediate missing-acceptance F; D1/D2 fence-entry run. **SD-252, changed from owner-blocked to expected:** returned-triple ACCEPT (D1/D2 also revising review and GATE) derived and dispatched; after a qualifying native acceptance of r0 (D1/D2 with review and gates) valid T in tenure k, in both the reapply-pending branch and after settlement; T24 holds the negatives. **D1/D2 gate legs** (Repair 1): blocking and unexecuted until the passing-gate chain runs |
| T10 | Unfenced foreign observation overtakes changed-subject effect; reachable-equivalent publication and missing ancestry controls | §22.1/§22.2/R5: absorption and retained C; decidably not reached OVERTAKEN, equivalent reachable PUBLISHED, missing evidence UNKNOWN/Undecidable. No implicit rollback; immediate missing-acceptance F on returned bytes. Later recovery obligations/dispatch and validity after native acceptance follow SD-252 as in T9/T24. **D1/D2 gate legs** (Repair 1): blocking and unexecuted until the passing-gate chain runs |
| T11 | Pure unchanged-tree/equal-commit cutover integration | Manual §7.6/19.1/22.2, 7b-i-R9: explicit integrates enacts native tenure/binding despite equal commits; no publication effect and no manufactured fencing opportunity; readback never retracts mode |
| T12 | Cutover s unchanged, independent v changed, real fence returns v only; all s terms remain held; D1/D2 variant of s | **SD-252, changed from owner-blocked to expected:** s keeps NATIVE mode, tenure k, integration and `bind(j)=k`, and stays **valid T** with no extra recovery duty while all its ordinary terms hold (an unchanged D1/D2 s keeps its run); v's lost output gets v's ordinary duties. **New negatives:** a blanket publication-status invalidity mutant (the rejected literal reading) must fail this row; a control breaking one of s's ordinary terms (e.g., revoking j) gives F through that term's owner, not through the fence |
| T13 | Unit cutover then fence old manifest; same bytes, governance-affecting declaration mismatch, S survives/demoted variant | Manual §1.6/18.2/18.5/19.1/22.2, R6: effective u→T retained, modes/tenures retained, old manifest quarantined, affected ok/valid F; no resurrected demoted source row or old import; origin remains native entry |
| T14 | Settled subject/unit fence, real new native reapplication task/result/review/acceptance/gates/publication | §19.5/§22.2/R6/R7: no copied transition or conditions 1-6; unchanged-signature tenure persists, D1/D2 changed-revision run e. D1/D2 need fresh run-bound acceptance/review/gate records of e (gate leg blocking and unexecuted until the passing-gate chain runs) (SD-253). **D3/D4, changed from C2-blocked to expected (SD-253):** same-tenure j1 on the exact restored r1 counts if all its ordinary terms hold, so no fresh D3/D4 acceptance is required; a run with fresh records is a second positive, not the only one. Unit leg is blocking until a real supported frame computes against effective structure and realigns without a second crossing; if the actual structural/adoption owner refuses, record that boundary and leave recovery unqualified, never assert realignment as an unconditional positive |
| T15 | New native reapplication lacks acceptance/gate/review, has wrong domain/write scope, or tries NATIVE→NATIVE record | Manual §5.5/8.3/13, register row 1: existing real-owner ordinary refusal, no authority bypass; **SD-253:** the D3/D4 old-only same-tenure counterpart **counts** (paired positive with T14; a freshness-filter mutant must fail it); **new negatives:** a D3/D4 record of another tenure, on a different triple, or with a broken basis does not count by its ordinary owner; a D1/D2 old-run-only record does not count (exact reached token transcribed); lifecycle SCHEMA_RECORD for the record; no invented ENACTMENT_CUTOVER for ordinary native work; paired complete route T14 |
| T16 | Settled fence → otherwise eligible homogeneous subject rollback → re-cutover; scope-change/no-own-cutover control; retained ex-UNGOVERNED unit whose effective subject at k-1 is the parent; still-nested-subject positive control; pending observation and unit geometry contrasts | iii-R3/R7/R8 and i Repair 2: lifecycle rollback FREEZE_SOURCE on held frozen triple; integration re-cutover freeze separately. **Changed expected value (SD-250):** the scope-change-inside-the-stay control is now admitted (was ENACTMENT_ROLLBACK provisional on iii-C2), with fresh import after; an identity-broken stay is the new refusal control. Mixed-origin refusal by SD-251, independent; no second stay from any refusal. Eligible simple case legacy at b then fresh import, not baseline checkout. Prove SD-251's bar in isolation on otherwise eligible geometry (stay query passing). Positive control: otherwise eligible legacy-origin P rolls back while ex-UNGOVERNED A remains a nested effective subject and stays NATIVE; A and its parts are outside P's k-1 coverage set, unlike the demoted-A negative (iii-T6). Outer halt/re-sign, wrong source REF_TARGET, malformed baseline SCHEMA_RECORD, forbidden baseline/origin ENACTMENT_ROLLBACK and unit actual structural route retained |
| T17 | Human fence decision before/after settlement, sibling rebase, exact refused-request replay, keep-fence, late publication and duplicate discharge | §22.2/§22.3/L6/R7: NOT_SETTLED before held settlement; refusal entry may settle, exact replay remains refused, fresh later request may answer; sibling cannot evade. Keep-fence has no mode/acceptance effect. After keep-fence, returned-triple obligations are derived/dispatched and a qualifying native acceptance clears invalidity (SD-252, T24); keep-fence alone gives no validity. Preserve late finding/revert; actual already-discharged outputs OBLIGATION_DISCHARGED. **D1/D2 gate legs** (Repair 1): blocking and unexecuted until the passing-gate chain runs |
| T18 | Cold/warm checkpoint immediately before/after every transition, fence/settlement, import and k2; append after cached negative; compare historical prefixes | Manual §21.6, R9/upstream replay: exact equality of modes/membership/quarantine/tenures/ACC/binds/runs/obligations/end/publication/refusals; old semantic cache version rebuild when changed; no stale previous-tenure reuse |
| T19 | Manufactured semantically invalid second integration, borrowed approval/witness, future result, origin missing or impossible unit effect; malformed chain | Manual §5.7/7.6/19.1, upstream replay: offending semantic position Undecidable with earlier prefix readable; corruption uses integrity owner; no half mode/structure, no future binding or current release-state lookup. Fabricated histories never qualify positive Admission |
| T20 | Production constructors on scratch homes default/explicit opt-in+F1, ordinary-request smuggling, /4 collection, /1–/3 new forms, prior valid histories/policy key | F1/SD-229/PG GR9/GR13 and 7b-i-R3/R12: no native writer/production publisher, no append on refusal, collection stays /3, old activation refused before fold; explicit inherited shared-parser compatibility distinction, no receipt rewriting |
| T21 | Same admitted history with absent/different journals; real brief_for/ready/issuable/issue and held native/legacy routing before/after rollback/fence | Manual §26.1/10.2/19.1, R10: same derivation/obligations, native versus legacy duties correct; actual consumer, no seeded obligation/envelope/standing slot; F1 remains closed |
| T22 | Failed second cutover or unit rollback, trial-only judgment plus independent never-lost record; ordinary/principal paths | Manual §8.3, 7b-i-R8/ii-R8/iii-R7: no refused-effect trial leak into permission/currentness/membership; independently admissible salvage retained; same request replay no extra effect |
| T23 | Preserve old stage receipts, rebuild signed /4 round-trip/fence fixtures; read retained ledger after disposable product refs/journals removed | 7a-R8 and R9: exact stage/genesis/head/commit linkage, no edited signed histories, real retained-tree replay; no package/real-ledger qualification from fixtures; complete test-to-owner hand-back with unexecuted rows explicit |
| T24 | Changed-subject r0→r1 cutover, settled fence to unaccepted r0; separately keep-fence and reapply-pending; native acceptance of r0, D1/D2 assessment/gate counterparts | **SD-252, changed from owner-blocked to a positive acceptance row:** immediate F and retained tenure/run facts; ordinary ACCEPT (D1/D2 also revising review and GATE in the fence-entry run) derived and dispatched on r0; a qualifying native acceptance of r0 (D1/D2 with that review and gates) gives valid T in tenure k with neither reapplication nor rollback, after keep-fence and while reapplication is pending (the third exit). **New negatives:** acceptance of the lost r1 only, the pre-cutover legacy import of r0, a foreign or other-tenure acceptance, and for D1/D2 acceptance without the revising review or without the gate each leave F; a 'two exits only' mutant must fail the positive. D1/D2 gate legs blocking and unexecuted until the passing-gate chain runs |
| T25 | Re-cutover changed-revision and equal-tree carriers: held BLOCKED, overridden-open PROVISIONAL, REVOKED, adverse record after decision; frozen rollback, same-carrier challenge resolution and fresh-work controls after latched ends | i Repair 2 T28 / iii-R3: shared frame/integration FREEZE_SOURCE for cutover, lifecycle FREEZE_SOURCE for subject rollback, no effects. BLOCKED/PROVISIONAL with only freeze findings waits non-merit on ADJUDICATE and can progress with the same X after resolution; REVOKED/independent ends retain the actual pending token and need fresh work, no resurrection or candidate-r1 bypass of held r0; unit source/destination freezes retain their owners |
| T26 | iii-T15 complete witness: pending unit rollback X, source S subject rollback → released 6b departure to UNGOVERNED → fresh cutover to same NATIVE token; loss/compromise-only controls | R8/iii-R7: construct actual lifecycle/task/record history; if X and approval remain applicable on legal geometry, changed source-tenure/stay -> REF_TARGET/merit/end/no move. If historical no-frame or other owner ends X earlier, report that exact boundary; no mocked pending state or isolated ENACTMENT_ROLLBACK wait claim. Loss/compromise-only ineligible approval -> ENACTMENT_MISSING/non-merit/no churn. Full witness remains owed and blocks composed closure |
| T27 | iii-T25 loss cases in the round trip: retained native cutover then admitted loss boundary and rollback; cutover abandoned inside lost interval leaving retained legacy mode | §19.7/iii-R6/T25: mode-change tenure and loss independently exclude prior imports in first case; retained legacy mode in second still withholds pre-loss imports until requalified/attested. No old native witness/import revival, no live release-state lookup or actual baseline-recovery claim; cold/warm prefixes agree |

For T15 ordinary failures, transcribe the reached production contract token in the build receipt (e.g.
AUTH_WRITE_SCOPE or OBLIGATION_PREDICATE_UNMET); do not preassign a cutover reason to a native-only failure.
T19 does not require the replay owner to import all Workflow checks: validate the exact historical transition,
approval/tenure and effect constraints at their shared real owners. Whole-system invalid-chain acceptance is not
claimed from one local query.

Required discriminating negatives/mutants for the future build: requester-keyed acceptance reuse (T1/T4);
publication erases integration index (T2/T9); final-head-only candidate end (T3); old release by token equality
(T6/T7); old assessment retroactively renamed (T8); fold modes from live tree or inverse old manifest (T9/T13);
reapply copied mode record or full cutover conditions (T14/T15); settlement tested on request's own future entry
or raw frame ID (T17); cache keyed only at head (T18); future-prefix self-proof (T19); production opt-in leak
(T20); journal-derived origin/run (T21); effect leaking into trial (T22). Now decided, the rejected alternatives
become discriminating mutants: blanket fence invalidity or "two exits only" (T12/T24, SD-252); a D3/D4 recovery
freshness filter or D1/D2 old-run reuse (T14/T15, SD-253); jpre counted at k2 (T4, SD-254); rollback eligibility
read from `tenure(s)` or broken by a scope change (T16, iii-T5, SD-250); missing SD-251 bar (T7/T16). No
production mutations ran in this draft.

Stage-local focused and affected regression is required before dependent build work: L8i releases/promotion,
L8k mode moves, L9b historical ends/rebase settlement, 7a frames and 7b-i/ii/iii cutover/rollback/trial/replay,
L6/L7 publication/fences/retention, currentness/run/tenure and revision-11 consumers. Final assembled acceptance
includes complete affected SSDS regression, architecture fitness, real signed Admission/publisher/Dispatcher
compositions, replay/checkpoints, F1 and relevant model seeds. If protocol source/generated descendants become
affected, use README/CI's complete package, independent validation, parity, frozen integrity and Core snapshot/tests
workflow. This draft-only run changes none of those and owes no regeneration. Missing mandatory build checks
remain blocking; a model pass cannot close a production owner. Keep one process at a time; inspect /proc/loadavg
before probes, especially above one-minute load 24. No scientific campaign or network is authorized.

## Stakeholder questions: decided (record item 144)

The full question text, options and recommendations are in this draft's pre-rebinding blob
`7b666b1d674a97c129fda977c2a6ae4ee0c78c96` (at `ae5a8e32`). All three are answered; R2, R5, R7 and the T rows apply
the answers. Inherited iii-C1/C2 are answered too (SD-251, SD-250; rebound iii, Stakeholder questions section).

**C-7b-iv-1 — SC-7b-iv-1/B1's post-cutover invalidity and recovery exits. Decided by SD-252 (the recommended
option).** After a cutover carrier is fenced or overtaken, invalidity follows ordinary validity: native governance
stays, validity is re-evaluated, and new duties follow lost subject output, a changed run or quarantine. Accepted
explicitly: for a changed subject, an ordinary native acceptance (and for D1/D2 the revising review and gates) of
the restored bytes is a third way out, without re-application or rollback. Manual §19.5/§32.2's unconditional
sentence is amended in the later Manual batch.

**C-7b-iv-2 — SC-7b-iv-2's D3/D4 reapplication freshness. Decided by SD-253 (the recommended option).** Ordinary
native re-application uses ordinary admissibility: D1/D2 require fresh run-bound records; a D3/D4 record on the
exact restored triple in the same tenure may count if all its ordinary terms still hold. Catalogue §19.5's "fresh
acceptance and gate" wording is revised accordingly (later). The new-task requirement stays because reapplication
is ordinary native work (R7); SD-253 adds no other recovery protection, so none is added here.

**C-7b-iv-3 — N5's own pending acceptance across a rollback. Decided by SD-254 (option 1).** An acceptance used in
a native frame of an earlier tenure is excluded from a later cutover of the same carrier even without a bind; a new
acceptance after the rollback is required, specified at the prospective-witness owner (R2). SD-254 records that
this adds a restriction catalogue §7.6 rule 4 does not state. The former option-3 interim (exclude jpre pending the
owner) had the same refusal; what changes is its status (decided, not provisional) and that its owner is named.

No permission is requested for routine D4 factoring/test choices, and no further answer is inferred from this
draft. RQ-3 (Rebinding section) is a scope note for the reviewer, not a new question. Reopen other owners if actual
unit geometry cannot realize its promised recovery route, current-stay origin conflicts with a proposed rollback, a
required ordinary-native consumer cannot admit the records SD-253 counts, or retrospective history needs a new
authoritative state representation. Report the concrete blocked trajectory; do not solve it by replacing its
semantic owner or widening authority.

## Original detailing probes and disclosure envelope (historical)

The following records the original `42c87e09` run, not executions by Repair 1. Its T1-T23 range and original
delivery branch identify that earlier artifact. Repair 1 evidence follows it.

Source-repository scratch: `scratch-l9-2026-11-20/7b-detailing/iv-probes/`. Commands are recorded in
`reproduce-probes.sh`; exact sources/hashes in `bindings.json`. Interpreter
`/tmp/claude-1000/ssds-runtime-20261115/bin/python -B`, from this clone's `orchestrator/`, `PYTHONPATH=src` and
`PYTHONDONTWRITEBYTECODE=1`. Runs were serial; loads saved before each. No production code/test/model was edited.

| Artifact | Result | Limit |
|---|---|---|
| `probe-detailing-attempt1.py/.log` | Eleven settled cases matched; first native-validity precondition failed | Scratch harness omitted required NON_AUTHORSHIP_ATTESTATION for unknown authorship; preserved, no production defect claimed |
| `probe-detailing.py/.log` | Eleven settled model cases matched; two native-genesis manufactured histories queried real Support/State/Runs/integration_frame | Nine S5 §7, §19 window and §22 publication case. Added attestation only to harness; unchanged data/oracles. Native mode/tenure retained, D3 acceptance T (logged lattice value 2), old integration OBLIGATION_REENACTED; unchanged s keeps run, changed-and-returned s does not. Not /4 or cutover qualification |
| `probe-baseline.log` | Three existing tests passed in 7.329 s | Two real L7d Admission/publication tests for overtaken/fenced retained commits, one real run-owner revert test; no native cutover or complete recovery route |
| `load-*.txt`, `bindings.json`, document/bundle checks | Resource/identity/permitted-path/whitespace evidence | Custody checks, not semantic approval |

**Material findings:** SC-7b-iv-1/C1 and SC-7b-iv-2/C2; the existing historical no-frame end prevents a losing carrier from reviving
on mode-token restoration; unchanged versus lost subject output, unit effective structure versus observed
manifest, release-source tenure and immutable enactment/binding are the decision-sensitive distinctions. No
scientific finding or independent review verdict. No agents launched.

**Realized results / gate evidence, null envelope:** no scientific results or G2/G3/G4 qualification produced,
run or reviewed. Proposed detailing and engineering diagnostic evidence only. If used as human design decision
support, the null envelope covers the bound owners/drafts, selected baseline code paths, eleven fixed settled
model cases, two manufactured native `/1` histories and three baseline tests. Materially unexamined: assembled
7a/revision-11/7b-i–iv behavior, all future rows T1-T23, full regression, actual `/4` round trips/fences, runtime
cost/scale, real ledgers, actual baseline recovery, production or G4 approval. Materiality: ability to change
governance, acceptance/evidence currency, integration permission, replay integrity or F1. The Challenge is a
source-derived counterexample, not empirical measurement of an unbuilt product.

**Variants:** one proposed detailing candidate with local drafting/self-check edits, no competing product
implementation. Two scratch diagnostic harness versions: first lacked the required attestation and failed,
second added it without changing selected cases or expected values. Eleven unique settled model cases (executed
twice, not 22 independent cases), two completed manufactured histories, three selected existing tests once.
No alternative model branch, performance search, scientific dataset, held-out reuse or delegated agent trial.
Selection criterion was discriminating these owner boundaries, not favorable outcomes. Each question lists two
semantic alternatives and deferral without testing/selecting a product winner. Prior 7a/7b-i–iii drafts/reviews
are lineage context, not rerun evidence; broader project search history is not audited, so no total historical
variant count is claimed. No retention/projection change.

Original delivery: `codex/7b-iv-detailing`, bundle `codex-7b-iv.bundle`, report
`CODEX-7B-IV-DETAILING.md`. These remain historical input custody, not Repair 1 delivery.

## Repair 1 evidence and delivery

The unchanged supplied `review-7b-iv/probe-review.py` ran once against this clone's unchanged baseline product,
serially after `/proc/loadavg`, bytecode disabled. Source scratch `repair-iv-1/probe-review.log` records four
manufactured native-genesis /1 histories: P1's two fence cases, P2's changed/returned D3 triple, and P3's native
acceptance of returned bytes. P1 retains tenure/valid T and refuses old integration OBLIGATION_REENACTED;
P2 returns old j1 to current/valid T in the same tenure; P3 derives ACCEPT on returned r0 and validity F→T
without either named recovery exit. These confirm baseline mechanisms only, not actual cutover/fence Admission.
No product/test/model edits or /4 qualification occurred. F-R1/N5 are owner/source analysis, not executed exploits.

**Material findings:** both SCs remain open; B1 expands C1; C3 is the new pending-witness question. RC1-RC5,
N1-N6 and F-R1 have the dispositions above; inherited iii-C1/C2, SC-L9T1-1, SC-G2 and P1 remain open.

**Realized results / gate evidence, null envelope:** engineering design/diagnostic evidence only; no scientific
results or G2/G3/G4 qualification. Examined: pinned owner clauses, review lineage, supplied checks, repaired
siblings, baseline Support/Workflow/Structural/Admission predicates, one fixed probe and draft scope/presentation, plus SD-165/I1 and the existing freeze merit/wait/end owners.
Unexamined: actual /4 compositions (all T1-T27 owed, owner-blocked legs marked), 7a build/revision-11 integration,
real signed new freezes/pending-witness/identity-drift/loss controls, complete regression, real ledgers and recovery.
Materiality is whether an omission changes mode/tenure, validity, permission, loss/trust, dispatch, budget or F1.
These limits preclude build/gate closure, not delivery of an unaccepted repair for recheck.

**Variants:** two successor document artifacts (this Repair 1 and i Repair 2), one fixed supplied diagnostic
script run once with four manufactured histories, zero product/model/parameter variants or scientific data.
Selection followed the supplied findings and their owning predicates; no input/oracle change or favorable-result
selection. Three iv questions each compare two semantic options plus deferral, without experimental selection;
two inherited iii questions retain their own bound options. Prior probes/reviews are lineage, not new runs or
independence; broader project exploration is not audited. No agents launched; no new retention/projection surface.

Commit only on `codex/7b-iv-repair` and bundle `f4c90405..codex/7b-iv-repair` after every commit. The final
source-scratch `CODEX-7B-IV-REPAIR.md` binds full commits/blobs/bundle and every disposition/question. Only this
draft and the bounded i Repair 2 delta are changed; ii/iii, production code/tests, Manual/catalogue/register,
other plans, models, PEM, release state and generated resources remain unchanged. No source-repository branch
update, network, push, real ledger or acceptance. Nothing here closes Phase G, L9g, L10, G2 or G4.
