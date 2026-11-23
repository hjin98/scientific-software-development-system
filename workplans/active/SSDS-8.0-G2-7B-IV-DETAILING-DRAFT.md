# Phase G part 7b-iv: re-cutover and fenced carriers

Governing SSDP **7.2.1**. **Proposed detailing, drafted by Codex Astra (GPT family), nothing built or accepted.**
The author designation is the assigned GPT-family designer role, not a runtime-model attestation or independent Review.
Baseline **`f4c9040533f298dc285583cb7c570b291deb0e96`**, clone `/tmp/codex-7b-iv`, branch
`codex/7b-iv-detailing`. Product-code/semantic baseline **`de7ed2e0e8070058e46ffd04331559920f3d4ad8`**.
7b-i through 7b-iii in this base are proposed. The 7b-i bounded cross-family recheck reports PASS; that does not
accept the draft. No outcome of a later 7b-ii/iii check is assumed. Claude-family check and stakeholder acceptance
remain owed. This run writes one new tracked draft only, no production code, tests, real ledger, network or push.

Owner: gate-lift plan (GL) §4.11 **7b-iv**, **B9-G16/B9-G17**, after 7b-iii; Phase G plan (PG) step 7b and §4
group 7, especially **f22b4dc N5**. B9-G20 and group accounting remain L9g; disclosures remain L10.

## SERIOUS CHALLENGEs and blocking limits first

**SC-7b-iv-1 — unconditional post-cutover invalidity does not follow for an unchanged subject. OPEN.**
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

The cheap baseline diagnostic corroborates only the underlying distinction: two manufactured **native-genesis
`/1`** histories show that fencing retains native mode/tenure, that an unchanged subject keeps its run and current
acceptance, and that an old integrated enactment is refused `OBLIGATION_REENACTED`. They are not cutover histories
and do not prove the new feature defective. The canonical equations, not this probe, establish the challenge.
**C-7b-iv-1 below asks the owner to choose.** The unchanged-subject fence acceptance oracle stays unavailable;
ordinary changed-subject fence cases can be detailed separately. No blanket veto or claimed exception is built.

**SC-7b-iv-2 — fresh acceptance on ordinary native reapplication is not supplied by a new task alone. OPEN.**
Earliest owner **Manual D3 §19.5**, composed with §5.2/§5.5/§7.6/§10.2 and catalogue §19.5's explicit
“fresh acceptance and gate”. AI asserter: Codex, assigned GPT-family designer. Documentary, exploratory:

- A D3/D4 subject's first cutover changes r0 to r1, starts native tenure k, and binds prospective acceptance j1.
- A fence returns r0, keeping native tenure k. With no native acceptance of r0 it is invalid, exactly as §19.5 says.
- A new ordinary native enactment restores r1 with no scope/kind/mode change. It starts no new tenure. Original
  j1 still acts as an integrated-frame record, its exact triple/basis can hold again, and bind(j1) is still k.
  Old native gates can likewise count under their ordinary rules. §7.6's prohibition on binding to a **later
  tenure** does not exclude j1 from this **same** tenure. D3/D4 have no D1/D2 run restriction to force freshness.
- Thus a new task, by itself, cannot implement the explicit fresh-acceptance/gate requirement. Adding a recovery
  epoch, binding reset or special acceptance filter in D4 would change those owners. Supplying fresh records in
  a positive fixture alone would conceal the missing refusal of the old-only counterpart.

**C-7b-iv-2** asks how this is intended to compose. D1/D2 changed-revision reapplication uses its real new-run
rule; D3/D4 old-only reapplication acceptance remains blocked pending the owner decision. No existing bound
acceptance is deleted, rebound or made permanently non-current here. The second manufactured baseline history
corroborates same-tenure D3 acceptance becoming current again on returned bytes; it is not an actual cutover
or reapplication qualification. This challenge is independent of C1's unchanged-subject case.

**Inherited, still open at their existing owners:**

- **SC-L9T1-1**: Manual §19.1/§19.5/§19.7 with §31.1 G4 and §32.2, SD-226/register revision-10 introduction.
  Ex-UNGOVERNED cutovers lack a rollback process; fixture success is never G4 qualification under today's text.
- **SC-G2**: Manual §19.2/§5.5, SD-125: missing legacy import derives `F` against promised `P`. Assert import
  exclusion/freshness without inventing `P`; every dependent expected-P case remains unexecuted.
- **C-7b-iii-1**, carried without renumbering or closure: mixed-origin whole-subject rollback under SC-L9T1-1.
  A legacy-origin subject later containing ex-UNGOVERNED content must not become an assumed positive recutover
  setup. The prior draft recommends an explicit owner bar; this draft neither enacts that bar nor permits the case.

**Build prerequisites:** completed, bound 7a slices **1-4**, revision-11 rows **1, 2(a), 3**, and reviewed/accepted
7b-i, reconciled 7b-ii and 7b-iii implementations. The parallel 7a/G2 revision-11 branches are not imported or
judged. Revision-11 row 2(b) still needs its Manual amendment. All future test rows here are unexecuted and block
their build acceptance. An unresolved Challenge blocks unqualified closure of its dependent cases, not writing
this proposed draft or L9g's honest accounting of missing evidence.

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
| Proposed repaired 7b-i | `a0cff120846632c0f8bbcf09c50e9b5bca35cce4`; **R1-R12**, specifically R2/R4-R10 for re-cutover and R9/R12 for fences |
| Proposed reconciled 7b-ii | `83fbe311a9bd05be7bb45d218adf182441a197d9`; **R1-R12**, especially R2-R10 for retained membership, release, run and replay |
| Proposed 7b-iii | `7974a70c2242202512d5f1193bd00da85032bd63`; **R1-R11 and C1**, especially R3-R8/R11 for eligible rollback and its boundary |
| Survey B | `6fac10e9903c7e32635dee5547d7383697a7404e`; B9-G16/G17, G20 hand-back |

The register expressly replaces older catalogue baseline/signature wording; this is an accepted mapping, not
latest-file priority. SD-232 is **condition 2**, SD-230 the signed cutover decision, SD-231 the rollback holder.
7a review lineage is `qualification/ssds80/7A-DETAILING-{DRAFT-61F6FAC2-CODEX,CHECK-61F6FAC2-CLAUDE,
REPAIR-D4E8F74D-CODEX,RECHECK-D4E8F74D-CLAUDE}.md`. The accepted draft includes RN9's rollback-form correction.
Source-repository scratch `CODEX-7B-I-DETAILING.md`, `CODEX-7B-I-REPAIR.md`, `check-11a08b9b.md`,
`recheck-da36ccba.md`, `CODEX-7B-II-DETAILING.md` and `CODEX-7B-III-DETAILING.md` provide proposed-draft lineage.
The last report binds the reconciled 7b-ii blob, replacing the original ii report's draft identity for this use.
Recheck RN1 leaves S-16 versus R98 exact token attribution at the integration owner; it is not resolved here.
`iv-probes/bindings.json` records exact additionally inspected code/model/review identities and scratch hashes.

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
under the resumed process; the signed baseline citation alone supplies none.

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

| Condition | Second cutover requirement / reuse limit |
|---|---|
| 1 | Held pre-cutover subject status and held policy minimum, not old status cached at `k1`, candidate policy or rollback baseline. An old reconstruction proposal may apply **only** by §19.3's actual triple/transport/standing rules; do not gratuitously require every evidence ID new |
| 2 | Repaired 7b-i-R4/SD-232: one current unvetoed subject MIGRATION equivalence in the recorded direction on the exact `Y2` endpoints, or unchanged subject revision exemption. No composed/per-part/reversed edge, no self-equivalence duty and no AUTHOR-means-separately-governed shortcut. Old equivalence is usable only if it still satisfies the real owner |
| 3 | New own-enactment exact prospective acceptance; no old legacy import, admitted-frame witness or earlier-bound `j1`. Preserve actual qualification/independence/basis/provisional semantics and ordinary reviews/gates |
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
Ex-UNGOVERNED native exit remains provisionally refused at 7b-iii's owner; mixed-origin whole-subject rollback
is not used to manufacture an eligible second stay. Preserve no-baseline, wrong-origin, source-domain holder,
SD-111 cross-domain and missing-record refusals exactly as 7b-iii-R1-R7 own them.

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
`j` targets the lost native revision. With no other qualifying native acceptance, `valid(s)=F`. A D1/D2 subject
gets the absorption/fence-entry run when its revision returns, not the earlier legacy/native run. Tenure and run
are different: byte changes do not restart an unchanged governance signature. No legacy acceptance can govern
these bytes while mode remains native. New legacy-side edits go through intake as foreign changes; the old
protocol's name, content resemblance or filesystem state never restores its authority.

Publication classification alone is not a proposed blanket invalidity predicate. **SC-7b-iv-1** leaves the
unchanged-subject case unresolved. Also retain the §22.2 exception where absorbed history already carries an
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

**Reapply:** real new task/result/transformation and fresh acceptance/gates under the normal native work contract, subject to **SC-7b-iv-2** for D3/D4 freshness.
D1-D3 edits remain AUTHOR of their domain (or an existing permitted human route); D4 uses its ordinary accepted
item kind. This is not a cutover: do not copy the old `MODE_TRANSITION`, re-run conditions 1-6, require quiescence
or manufacture a new native tenure merely because the task is new. Where a native revision changes, D1/D2 needs
the new enactment's revising review, acceptance and gate. Fresh acceptance/gates required for the §19.5 recovery
trajectory must come through real owners, not be assumed from a positive fixture that supplies them; **C2**
blocks D3/D4 old-only exclusion until the owner settles its relation to same-tenure reuse; any ordinary D3/D4 reuse question for
an unchanged revision is covered by C1 rather than a silent blanket rule. Ordinary MIGRATE contract verification,
if that remains the chosen item kind, still requires its equivalence: skipping cutover condition 2 does not waive
§13.3. Bind whatever item route is actually available; no promise that changing a task name reopens a discharged item.

**Rollback:** an eligible subject uses 7b-iii's human-gated ADMITTED record, current native tenure's own LEGACY(p)
origin, exact signed baseline citation and source-domain holder; then it is legacy at that lifecycle entry and
needs a fresh legacy import. It is not publication of a Git baseline checkout. Normal lifecycle observation and
held-head rules still run: with a pending effect/moved ref, `admit_lifecycle` halts until the normal admission
path reconciles it and a fresh head-bound signature is obtained. Do not invent an obs-null recovery rollback.
A subject whose current tenure lacks its own eligible cutover (including native genesis or an intervening scope
change) is refused per 7b-iii-R3. Unit rollback follows R6, never just this subject path.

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
| Unit crossing has no record | Integration `STRUCT_MODE_MIXED`; never permission or a rollback wait |
| Attempt NATIVE-to-NATIVE lifecycle 'recutover' | Lifecycle `SCHEMA_RECORD`; ordinary native reapplication needs no such record |
| Rollback missing baseline/forbidden target or origin | Lifecycle `ENACTMENT_ROLLBACK` as 7b-iii; bad closed shape `SCHEMA_RECORD`; wrong source `REF_TARGET`; no append |
| Human fence decision before settlement | Existing step-7 `NOT_SETTLED`; no effect/permission; publication timing may refuse earlier with `PublicationWaiting` |
| Rollback signed against unreconciled observation | Existing outer `AdmissionHalted`; reconcile normally and re-sign, no fabricated lifecycle REJECT |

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
If any derivation semantics change, bump `DERIVATION_VERSION` beyond completed upstream builds and reject/rebuild
old cache keys; if this build only adds tests, do not invent a semantic cache bump. No new cache authority.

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
| 7b-i slice 1 R2-R7 | Six held/final-frame premises, policy, exact equivalence and L8i `_carried` release; re-evaluate at second cutover |
| 7b-i slice 2 R8-R10; slice 3 R10-R12 | Trial exclusion, one-time integration/binding, replay/checkpoints, receipts/F1; fence must not erase integration |
| 7b-ii slices 1/2 R2-R10; slice 3 R11/R12 | Actual unit root geometry, destination acceptance, move release, membership/quarantine and unit replay; no independent part state |
| 7b-iii slice 1 R1-R3/R6/R8; slice 2 R4/R5/R7/R8; slice 3 R9-R11 | Eligible subject/unit rollback, current-tenure/current-stay provenance, fresh imports, baseline attestation and real consumers; C1 stays open |

Before a future build, bind exact completed dependency commits/receipts. If any relied-on reading changes, revisit
the mapped R1-R9/test descendants and the challenge counterexample; do not auto-upgrade this draft by branch tip.
Helpers/test names remain D4 choices. Prefer no product change where the existing owner already composes correctly.

**L9g hand-back:** provide row-to-test/receipt-or-unexecuted mapping for B9-G16/G17 and PG f22b4dc N5; preserve all
other group-7 S5 §7/§19 and named discriminators at their real owners, including 362af9f N6's ledger-only/reissue
and OVERTAKEN coverage. L9g owns **B9-G20**, Phase G step 12 assembly, A11 #10's lifecycle/integration split,
and the A10-R4 register label 'case 21' versus §7 case 24. Revisit L8n **N3**, L8m onset cost against chain-cost
evidence, **N5 if integration owner touched** (7b-i already makes this a live dependency), **N6**, and **SD-209**;
record each actual trigger/status even when it does not fire. This draft performs no chain-cost campaign or global
case-index update. L9g may begin accounting from the deliverable; it cannot report these unbuilt cases as passed.

**L10 disclosure payload:** inherited SC-L9T1-1, SC-G2 and C-7b-iii-1; new SC-7b-iv-1/C1 and SC-7b-iv-2/C2 with their unqualified
case gaps; revision-11 row 2(b), later Manual T2/W1/W2/W3; real-ledger/G4/project-approval absence; baseline citation
not recovery verification; no native-genesis subject rollback, current-tenure versus unit-stay asymmetry;
unit quarantine/direct-rollback limits; S-16/R98 token-attribution note; permanent non-merit waits; condition-3
token choice and shared parser compatibility cost; stage fixture rebuilds; publication/ABA residual; exactly which
real-owner tests, model cases and probes did/did not execute. Do not erase these by marking 7b-iv 'detailed'.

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
| 1 — rollback then re-cutover | `tests/ssds/test_phase_g_7biv_recutover.py`, `_unit.py`, `_replay.py`; if needed `src/ssds/derivation/{mode_moves,frames,items,enactment,support,runs,history}.py`, `admission/engine.py` at existing owners | All completed 7a 1-4/revision-11 + 7b-i/ii/iii slices in R10; R1-R4/R8/R9 | T1-T8 and their cold/warm T18/T19 checks through signed lifecycle, real integration/publisher, real Support/Workflow and Dispatcher. Subject and unit accepted routes, stale loser and exact idempotence checks belong here; no acceptance deferred to a cosmetic closure stage |
| 2 — lost cutover effects and native recovery | `_fence.py`, `_unit.py`, `_replay.py`; existing `derivation/{publication,history,state,runs,workflow,structural,intake}.py`, `admission/{engine,legality,publish}.py` only where exposed D4 defects need repair | Slice 1; completed L6/L7 fencing, retained-tree readback, L9b sibling-rebase settlement; R5-R9 | T9-T17, T18/T19 fence portions and T21 real consumers. T12 cannot close before C1; T14/T15's D3/D4 freshness legs cannot close before C2. No changes to settled publisher authority to force a pass |
| 3 — compatibility, receipts and hand-back | `_compatibility.py`; fixture receipt producers and existing `interface/render.py`, `briefing.py`, `dispatcher/schedule.py` only if required presentation reconciliation | Same exact assembled commits; no replacement consumers | T20-T23, affected regression of T1-T21, bound case/receipt hand-back. Consumer semantic checks were already required in slices 1/2; this slice closes display, journal independence and accounting, not first integration acceptance |

Every row is **owed**, not executed by this detailing. Single-fault negative controls start from an otherwise
qualified fixture; when an earlier owner necessarily refuses first, state that actual boundary separately and
exercise the target boundary with a reachable input. Expected values come from the cited authority, never the
current output of the code under test. Exact positions below are symbolic actual ledger events, not preseeded
values. No table row closes C1 by a test chosen to avoid its counterexample.

| ID | Trajectory / negative control | Expected values and oracle owner |
|---|---|---|
| T1 | Legacy import → subject cutover → rollback → fresh import → second cutover, same requester and equal revision/scope | R1, Manual §7.6/§19.7, PG f22b4dc N5: native tenures `k1 != k2`, intermediate legacy tenure `kb`; `bind(j1)=k1`, `bind(j2)=k2`; `l0` never returns to ACC, `j1` excluded at k2; native D1/D2 runs e1/e2 differ; no asserted SC-G2 P |
| T2 | New request for X1 after rollback versus exact original request replay; re-sign c1 on same frame/rebase; task relabel on same transformation | Catalogue §7.6/19.5, R2: fresh old-enactment integration OBLIGATION_REENACTED; exact request returns prior decision without new effect; lifecycle ENACTMENT_FRAME; no new enactment from requester/binding assertion |
| T3 | X1 and Xloser have cutover records; X1 integrates, then rollback restores same mode token; query loser after both events | Catalogue §7.4/19.5, GL I1/R48/R98: no frame at first cutover; first no-frame end remains latched at final head, pending None, OBLIGATION_PREDICATE_UNMET on later integration; no tenure restart even if final frame could exist |
| T4 | Earlier bound j1; earlier pending carrier's unbound witness; wrong same-item/same-requester j; then eligible new j2 | Manual §7.6/7a-R5: none of the old/foreign witnesses supplies condition 3; ENACTMENT_CUTOVER, non-merit/no effect; only own e2 witness binds k2; identity citation allowed without ACC membership |
| T5 | Lower held reconstruction or raised policy after c2; changed Y2 endpoints, wrong class/direction/veto; unchanged subject with unrelated content change; same-request missing premise | SD-228/232, 7b-i-R2-R4/R8: read held status/policy, exact current single equivalence; unchanged subject satisfies condition 2 only; missing condition ENACTMENT_CUTOVER; co-submitted evidence cannot authorize integration; no wait-driven new iteration |
| T6 | Prior carve-out round trip with old release, changed source tenure/scope, fresh direct release and truly still-applicable carried-release control | Manual §19.4/19.6, L8i/7b-i-R6: release re-evaluated by real eligible_releases/_carried; stale source history does not qualify; direct qualifying replacement can; no cached 'released once' or blanket demand that every old evidence ID be new |
| T7 | Unit S→T(native)→L(legacy)→T/native destination; later same-native membership move; source/destination and composite-member contrasts | Manual §19.1, register row 1, 7b-ii-R2-R10/iii-R4: actual L status/release and new T triple acceptance, new subject scope tenures; last real native entry owns stay; no part tenure/ACC; ex-UNGOVERNED exit provisionally refused, mixed-origin parent route unqualified |
| T8 | Real D1/D2 second cutover with result before c2, fresh revising review after c2, ordinary gates; D3/D4 control | Manual §10.2/13, 7a-R6/i-R5: early unchanged-revision result not retroactively renamed; real fresh assessment/acceptance/gate in e2; D3/D4 no revising-review duty; integration/discharge through actual consumers |
| T9 | Changed-subject cutover admitted, crash before publish, new incarnation before/after takeover wait, fence and settlement | Manual §19.5/22.3, R5: PublicationWaiting before wait; real fence after; original OVERTAKEN; native mode and tenure k retained; legacy bytes, missing exact native acceptance ⇒ valid F; D1/D2 run becomes fence entry event; original integration remains indexed |
| T10 | Unfenced foreign observation overtakes changed-subject effect; reachable-equivalent publication and unavailable ancestry controls | Manual §22.1/22.2, R5: absorption, retained C; OVERTAKEN only when decidably not reached, equivalent reachable PUBLISHED, missing evidence UNKNOWN/Undecidable at owner; no implicit rollback. Return to legacy bytes gives changed-subject F under T9 premises |
| T11 | Pure unchanged-tree/equal-commit cutover integration | Manual §7.6/19.1/22.2, 7b-i-R9: explicit integrates enacts native tenure/binding despite equal commits; no publication effect and no manufactured fencing opportunity; readback never retracts mode |
| T12 | Cutover s unchanged, independent v changed, real fence returns v only; all s terms remain held | **SC-7b-iv-1/C1**: mode/tenure/integration retained is settled; expected s validity and extra recovery duties are **owner decision required**, not a positive acceptance row. Test records exact revision, bind/current, run and publication observations. No blanket invalidity oracle selected here |
| T13 | Unit cutover then fence old manifest; same bytes, governance-affecting declaration mismatch, S survives/demoted variant | Manual §1.6/18.2/18.5/19.1/22.2, R6: effective u→T retained, modes/tenures retained, old manifest quarantined, affected ok/valid F; no resurrected demoted source row or old import; origin remains native entry |
| T14 | Settled changed-subject/unit fence, human chooses reapply, actual new native task/result/review/acceptance/gate and publication | Catalogue §19.5/22.2, Manual §13, R6/R7: new e, no copied transition or conditions 1-6; subject native tenure unchanged if signature unchanged, D1/D2 changed revision run e; realigned unit structure clears relevant quarantine; D1/D2 new-run requirements permit integration when met; D3/D4 freshness acceptance is owner-blocked by C2 |
| T15 | New native reapplication lacks acceptance/gate/review, has wrong domain/write scope, or tries NATIVE→NATIVE record | Manual §5.5/8.3/13, register row 1: existing real-owner ordinary refusal, no authority bypass; D3/D4 old-only acceptance/gate counterpart is C2-blocked, not asserted to fail through a nonexistent freshness guard; lifecycle SCHEMA_RECORD for the record; no invented ENACTMENT_CUTOVER for ordinary native work; paired complete route T14 |
| T16 | Settled changed-subject fence followed by eligible subject rollback; pending effect/moved observation; wrong baseline/source and unit rollback geometry controls | Manual §19.1/19.7/22.1, 7b-iii-R1-R8: native until lifecycle b, legacy tenure b then fresh import; pending observation outer halt/re-sign, malformed baseline schema refusal and forbidden baseline/origin ENACTMENT_ROLLBACK; unit requires actual admitted structural route, no raw-manifest shortcut |
| T17 | Fence human decision before/after settlement; sibling rebase reference; exact rejected-request replay; keep fence; late publication and duplicate discharge | Manual §22.2/22.3, L6 R78/R84, R7/R8: NOT_SETTLED per record before held settlement; refusing entry may itself settle, exact replay stays refused, fresh later request may answer; sibling cannot evade; keep-fence no mode/acceptance effect; late finding/ordinary revert preserved, actual already-discharged outputs OBLIGATION_DISCHARGED |
| T18 | Cold/warm checkpoint immediately before/after every transition, fence/settlement, import and k2; append after cached negative; compare historical prefixes | Manual §21.6, R9/upstream replay: exact equality of modes/membership/quarantine/tenures/ACC/binds/runs/obligations/end/publication/refusals; old semantic cache version rebuild when changed; no stale previous-tenure reuse |
| T19 | Manufactured semantically invalid second integration, borrowed approval/witness, future result, origin missing or impossible unit effect; malformed chain | Manual §5.7/7.6/19.1, upstream replay: offending semantic position Undecidable with earlier prefix readable; corruption uses integrity owner; no half mode/structure, no future binding or current release-state lookup. Fabricated histories never qualify positive Admission |
| T20 | Production constructors on scratch homes default/explicit opt-in+F1, ordinary-request smuggling, /4 collection, /1–/3 new forms, prior valid histories/policy key | F1/SD-229/PG GR9/GR13 and 7b-i-R3/R12: no native writer/production publisher, no append on refusal, collection stays /3, old activation refused before fold; explicit inherited shared-parser compatibility distinction, no receipt rewriting |
| T21 | Same admitted history with absent/different journals; real brief_for/ready/issuable/issue and held native/legacy routing before/after rollback/fence | Manual §26.1/10.2/19.1, R10: same derivation/obligations, native versus legacy duties correct; actual consumer, no seeded obligation/envelope/standing slot; F1 remains closed |
| T22 | Failed second cutover or unit rollback, trial-only judgment plus independent never-lost record; ordinary/principal paths | Manual §8.3, 7b-i-R8/ii-R8/iii-R7: no refused-effect trial leak into permission/currentness/membership; independently admissible salvage retained; same request replay no extra effect |
| T23 | Preserve old stage receipts, rebuild signed /4 round-trip/fence fixtures; read retained ledger after disposable product refs/journals removed | 7a-R8 and R9: exact stage/genesis/head/commit linkage, no edited signed histories, real retained-tree replay; no package/real-ledger qualification from fixtures; complete test-to-owner hand-back with unexecuted rows explicit |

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
(T20); journal-derived origin/run (T21); effect leaking into trial (T22). C1/C2's alternative semantics are
**not** mutants with a selected winner before adjudication. No production mutations ran in this draft.

Stage-local focused and affected regression is required before dependent build work: L8i releases/promotion,
L8k mode moves, L9b historical ends/rebase settlement, 7a frames and 7b-i/ii/iii cutover/rollback/trial/replay,
L6/L7 publication/fences/retention, currentness/run/tenure and revision-11 consumers. Final assembled acceptance
includes complete affected SSDS regression, architecture fitness, real signed Admission/publisher/Dispatcher
compositions, replay/checkpoints, F1 and relevant model seeds. If protocol source/generated descendants become
affected, use README/CI's complete package, independent validation, parity, frozen integrity and Core snapshot/tests
workflow. This draft-only run changes none of those and owes no regeneration. Missing mandatory build checks
remain blocking; a model pass cannot close a production owner. Keep one process at a time; inspect /proc/loadavg
before probes, especially above one-minute load 24. No scientific campaign or network is authorized.

## Stakeholder questions

**C-7b-iv-1 — SC-7b-iv-1's post-cutover invalidity boundary.** Earliest owner Manual §19.5/§32.2, with §5.5,
§7.6, §10.2 and §22.2. C-7b-iii-1 remains at its existing owner.

- **Recommended:** clarify that losing the cutover effect retains native governance and re-evaluates ordinary
  validity; invalidity/new review duties follow lost subject output, changed run or quarantine. An unchanged,
  independently accepted native subject need not be deliberately invalidated solely because another output of
  the same carrier was lost. Amend the unconditional sentence and explicitly settle which fresh-acceptance/gate
  duties apply in that unchanged-subject recovery branch. This preserves the existing single validity/run owners.
- Require every cutover subject to become invalid on carrier fence/OVERTAKEN, even with the same triple and all
  ordinary terms holding. Specify the D3 predicate, its clearing event, subject/unit coverage, run/tenure relation,
  and treatment of already-carried outputs/duplicate discharge before D4 implements it. Do not add a hidden latch.
- Defer adjudication: keep T12 and every dependent unchanged-subject closure unqualified; continue only the
  independent, fully specified changed-subject trajectories. This draft adopts deferral as its status, not as
  an accepted product policy or a risk override.

**C-7b-iv-2 — SC-7b-iv-2's D3/D4 reapplication freshness.** Earliest owner Manual §19.5, with §5.2/§5.5,
§7.6 and §10.2; catalogue §19.5. Unlike re-cutover, ordinary native reapplication keeps the original tenure.

- **Recommended:** clarify that ordinary native reapplication uses ordinary acceptance/gate admissibility;
  D1/D2 require fresh run-bound records, while a D3/D4 record on the exact restored triple in the same tenure
  may count if all its ordinary terms still hold. Revise the unqualified fresh-record wording explicitly, retain
  the new-task and ordinary independent carrier-review requirements, and review whether those protections are
  adequate for the recovery purpose. This avoids introducing a second validity epoch but is an owner change,
  not a D4 interpretation already accepted here.
- Retain universal fresh acceptance/gate requirements. Specify exactly how old records are excluded at
  reapplication without pretending there is a new governance tenure, including frame/admitted state, gate minima,
  subject and unit scopes, and whether old records can later count again. A bounded D3 amendment precedes the
  resulting D4 predicates and negative tests.
- Defer: keep the D3/D4 old-only versus fresh-evidence comparison unqualified; the D1/D2 changed-run trajectory
  can proceed independently. No unqualified 'all fenced carriers recover' claim may use that narrower success.

This draft records deferral, not acceptance of either semantic option. The two recommendations minimize new
state while preserving ordinary owners, but only the stakeholder/Manual acceptance process can decide adequacy.

No permission is requested for routine D4 factoring/test choices, and no answer/acceptance is inferred from this
draft. Reopen other owners if actual unit geometry cannot realize its promised recovery route, current-tenure
origin conflicts with a proposed rollback, a required ordinary-native consumer cannot admit its fresh evidence,
or retrospective history needs a new authoritative state representation. Report the concrete blocked trajectory;
do not solve it by replacing its semantic owner or widening authority.

## Executed probes and disclosure envelope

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

Delivery is this file committed only on `codex/7b-iv-detailing`, immediately bundled as
`f4c90405..codex/7b-iv-detailing` to the source scratch `codex-7b-iv.bundle`. The final
`CODEX-7B-IV-DETAILING.md` report binds the commit/blob, questions, readings and executed evidence. No Manual,
catalogue, workplan/plan, earlier draft, code/test/model, PEM, release-state, generated resource or real ledger
change is part of this delivery. Nothing here closes Phase G, L9g, L10, G2 or stakeholder acceptance.
