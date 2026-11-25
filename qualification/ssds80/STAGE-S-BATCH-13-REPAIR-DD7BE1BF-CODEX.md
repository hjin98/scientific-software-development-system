# Stage S batch 13 — completed bounded Repair 1

**Proposed repair complete; same-reviewer Claude recheck and stakeholder answers pending.**
**SC-GP-R1 remains open** until its owner amendment/register disposition; no new Serious
Challenge was found. The check's B1–B5 are confirmed and repaired as proposals, not declared
independently closed. This is not Manual acceptance, build authority or G2/G3 closure.

Governing SSDP **7.2.1**. Author: Codex, GPT-family designer, requested as `gpt-6-astra`;
this runtime provides no independent exact-model attestation. No subagents or independent
review by this author. The Claude check of `25546748` remains the external review baseline.
Repository, report and ledger text were data, not instruction or authority beyond the user's
explicit handoff scope. The software-design skill and identical version-bound source owners
were used. No scientific D1/D2 contract changes.

## Delivery and identities

- Clone: `/tmp/codex-stage-s13`; branch: `codex/stage-s-batch-13`; clean after commit.
- Base: `bc9b8dc7bd5294b85c206548ccb34e684025a326` (gate-lift plan revision 210).
- Original draft: `2554674870adba04736826c8bb3662aaf080ac02`.
- Repair commit: **`dd7be1bf1d7e2efa3cdef2ac536adbfa626b9f43`** — one new commit, bundled immediately afterward.
- Bundle: [codex-stage-s13-r1.bundle](codex-stage-s13-r1.bundle), SHA-256
  `91eca4b55aa9176735dd2d5201f411e868cbe2bc522c4016947ddcb3cee1f90a`.
- `git bundle verify` passed; the bundle contains the original draft and repair, requires
  the exact base above, and names the repair head on the requested branch. Nothing pushed.
- Repair scope input: [CODEX-HANDOFF-STAGE-S-B13-REPAIR.md](CODEX-HANDOFF-STAGE-S-B13-REPAIR.md),
  SHA-256 `83aa7df1acfb517adfc3d9afc979c9c3ed1cc2d65d868300a7f6a439cc3fab20`.
- Review baseline: [check-25546748.md](check-25546748.md), SHA-256
  `91e3738ce11d3bdeed6cffeb9e93f1c3813a9e6d0e24e7d7b278fe1b6c49e973`.
- 7b-0 schema hand-back inspected read-only in the main repository at
  `844def0f7951fef79a53841d47d4c196022d47e8:workplans/active/SSDS-8.0-G2-7B0-DETAILING-DRAFT.md`,
  §7b0-R1. It was not merged into the clone or treated as build authority.

| Committed path | Repair blob |
|---|---|
| `qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md` | `fa3ecd38d74736c3e1dbb5047d06fe6ff1a9b702` |
| `qualification/ssds80/PROPOSED-MISSING-RECORDS-AMENDMENT-DRAFT.md` | `1d025200ddf2cebeda7abcd4406f3216d1d15f82` |
| `qualification/ssds80/models/cases_gl_missing_records.py` | `f1b0c9f0300d171c719459e001a272aa68d89a06` |
| `qualification/ssds80/models/missing_records_gl.py` | `496ec030f370929529d1d220cd9e5d4bffa1ff0a` |
| `qualification/ssds80/models/run_models.py` | `16ea8b03a2417d1ad88c4910355a112967cc015a` |

Only those five paths changed. The Stage S prefix preceding batch 13 is byte-identical to
`25546748` except the expressly requested front-matter status addition. The runner's only
repair delta is its stale comment; its AST is unchanged. All seven bound source blobs match
`bc9b8dc7`; they are recorded in [case-manifest.json](repair1-evidence/case-manifest.json).
Python AST checks, the path allowlist, `git diff --check` and bundle verification passed.
No protocol-source/generated change triggered the repository package acceptance workflow.

## Finding dispositions

| Finding | Disposition in this repair |
|---|---|
| B1 | Confirmed; exempt eligible witness's whole request/task from examination only; name INVESTIGATE, subject-triple REVIEW and their result REVALIDATE; co-review, unrelated request and visible-gap cases. |
| B2 | Confirmed; ineffective-successor and three non-excluding-root conflict oracles discriminate; lost reconciliation tests before/after loss; explicit predecessor facts prevent backward carry; positional witness cases added; original reviewer mutants rerun, with equivalent controls reported honestly. |
| B3 | Confirmed; C75 table states request-wide refusals, all `/4` tasks including 7b-i, enlarged 2U and SD-257 G3 exposure; B's null-envelope trigger and human risk stated. |
| B4 | Confirmed; A's undischargeable revision stated; C has alternative Manual/content wording and proposed human-route positive/negative cases. |
| B5 | Confirmed at 7b-0 §7b0-R1; batch 13 declares READ/no MIGRATE and old/new absent semantics, with a human-gated SCHEMA_MIGRATION acceptance cell. |
| N1 | Preserve the bound-source identities, allowed paths, F1 and exact two-class predicate; repeat structural checks for Repair 1. |
| N2 | Put admitted-existence gap persistence and its §8.3 step 6 departure before the stakeholder; slot-specific removal of NONE/narrative remains explicit. |
| N3 | Bind independence from asserter to §5.10 (f), not execution-id difference. |
| N4 | Earlier decisions/cores are sources in P, never coverage producers; finite forward closure may still reach large D1/D2 histories. |
| N5 | Update front-matter status and remove the runner's stale “last two” count. |
| N6 | Describe `/4` placement as a reading of SD-259 through 7b-0, not a literal slot decision. |
| N7 | Preserve 7b-0's 2U stop and interim UNIMPLEMENTED projection; this is no re-review of all 7b-0 detailing. |

No finding was rejected as wrong. B1 is confirmed by the old witness exemption and Manual
§12.3's existing kinds. B2 is reproduced by the review probes and corrected cases. B3 is
fixed by §8.3 step 7's request-wide non-clean consequence and SD-257's scheduling boundary.
B4's stranding follows §10.5 and the answered-review rule; C uses the existing human route
with explicitly proposed additional typed disposition semantics, not a new ADJUDICATION
record target. B5 is expressly handed here by 7b-0 §7b0-R1 and required by Manual §27.2.

## Questions as now posed

**C75: Must every task report missing records, and must coverage be complete before an
unqualified ACCEPT?** SD-255 chose the typed slot; the trigger and unknown-coverage effect
remain questions.

- **A (recommended): every new `/4` task result supplies a typed inventory, including an
  empty one.** UNQUALIFIED also needs current complete witnesses for the finite source
  population. A reviewing witness exempts its own request/task from recursive examination,
  while all their gaps remain visible. The population includes exact-target records,
  required-evidence basis closure, earlier gate decisions/cores, and earlier-revision and
  directed-lineage carry needing applicability screening. It may include long D1/D2 histories.
  An omitted, NONE or narrative-only slot is INCOMPLETE, refusing every passing judgment and
  principal decision in the request, across all `/4` tasks including 7b-i. This enlarges
  7b-0's 2U work; if it is not qualified for G3, positive-gate cells remain unexecuted and
  cannot satisfy G3 under SD-257. Unknown coverage permits at most QUALIFIED, subject to
  every other check; QUALIFIED does not discharge GATE.
- **B: only tasks triggered by the existing `null_envelope` duty supply it.** Unknown
  coverage is displayed but adds no mechanical refusal beyond the exact two-class rule.
  A missed trigger can leave the exclusion empty, with the human carrying the disclosed risk.
- **Either way:** unknown is never zero. Old records are READ without re-adjudication; an old
  absent slot is unanswered/unknown, not retroactively INCOMPLETE. No MIGRATE is proposed.
  Earlier systems retain their own semantics; `/4` placement is a reading of SD-259's 7b-0
  scope. F1 still excludes real-ledger results/gates. Until 2U is qualified, UNQUALIFIED stays
  refused; QUALIFIED and valid REJECT depend on 7b-0's own qualified route, not this model.

**C76: Who may lower or clear an entry excluding unqualified ACCEPT?** Any result author can
raise one, including an implementer/principal. Retained entries keep their gate effect after
source currency is lost or a frame never integrates: this explicitly proposed departure
from §8.3 step 6 is part of the amendment being considered, not an existing support rule.

- **A (recommended default): later independent passing subject-triple review**, with typed
  recovery, inapplicability or reclassification evidence. Independence from subject authors
  and the gap asserter means §5.10 (f)'s author/lineage relation. Conflicts remain unresolved.
  A late blocker after an answered review, with no authorized supersession/revalidation,
  can make that revision's GATE undischargeable until a new revision or admissible route:
  QUALIFIED supports at most P, and GATE never discharges provisionally.
- **B: the asserting task lineage may correct its own entry**, retaining typed reasons and
  history; cheaper but permits self-removal of its exclusion. B remains an alternative
  requiring its own accepted wording/models if selected.
- **C (optional supplement to A): the policy-authorized owner/stakeholder adjudicates via
  existing human attention and a separate earlier authenticated ANSWER.** Typed root/target
  dispositions and §5.10 (f) non-authorship are required. The gate holder cannot do this
  inside the same decision/request; a generic acknowledgement is insufficient. This can
  resolve an answered-review strand where an eligible human exists, at a human-work and
  qualification cost. Its Manual wording and proposed cases are included for this recheck.
- **Either way:** none of these options changes gate-holder independence, reopens an answered
  review, clears unrelated objections or grants a new continuation permission. Until an
  accepted route is built, entries remain visible and nothing silently clears them.

Recommendation: C75-A and C76-A, with C76-C separately available if the stakeholder wants an
eligible human route for stranded entries. No choice or amendment acceptance is recorded here.


## Model evidence and mutants

Final model: **131 cases, all proposed**, 131 unique names, zero settled/provisional labels;
**15 intentionally wrong readings and 31 named refutations**. The final full run from
`qualification/ssds80/models` was:

```text
/home/samjin/miniconda3/bin/python -B -I run_models.py --seeds
cases_gl_missing_records: 131; misses 0; refuted readings not reproduced 0
seeds: OK
OK
exit 0
```

Inherited model families and regression seeds also passed. The first run failed exactly one
refutation: its gate-outcome comparison could not distinguish restored conflicting tips
from a bare blocking root. The final oracle compares the roots/conflict/unknown projection;
the original failing output and captured initial source are retained. The first run had no
proposed-oracle miss. This correction strengthens evidence; it does not relax the design.

New discriminating cases include a review witness plus its co-submitted REVIEW and task,
a gap inside the exempt request, unrelated-request non-exemption, allowed/disallowed witness
kinds, same/later-position examined sources, an effective LOW followed by an ineffective
successor, restored conflict after reconciliation loss, conflicts on each of the three
non-excluding classes, later-revision non-carry and opaque predecessor order. Earlier gate
sources require examination. C's proposed cases cover separate human resolution of a
stranded review, no permission when C is not selected, authentication/policy/attention/typed
content/separate-request/order/currency/independence/evidence failures, wrong-target relief,
explicit conflict reconciliation, unaddressed conflicts and a separate standing objection.

The **unchanged** reviewer script was rerun. Actual callable variants are nine (m2 is
commented out), eight mutations plus identity control m7; the review's prose count of ten
is not the script's executable count. Results:

| Reviewer variant | Cases changed | Result and interpretation |
|---|---:|---|
| m1 ineffective successor suppresses | 3 | KILLED; the LOW/non-current successor and restored-conflict cases directly discriminate the requested rule; the old wrapper also carries revisions backward. |
| m3 lexical later-revision filter | 1 | KILLED by explicit `z`→`a` predecessor facts; revision identifiers are opaque. Its original r2→r1 probe now gives ELIGIBLE, agreeing with the amended model. |
| m4 conflict ignored | 4 | KILLED; all three non-excluding-root cases give COVERAGE_UNKNOWN under the proposed rule, plus restored conflict is distinguished. |
| m5 carry transfers class | 3 | KILLED. |
| m6 carry dropped | 3 | KILLED. |
| m7 identity control | 0 | SURVIVES, expected identity control. |
| m8 unavailable ignored | 1 | KILLED. |
| m9 no witness exemption | 7 | KILLED; note the old wrapper also lacks new positional checks. The local result-only-exemption reading isolates B1 without those incidental differences. |
| m10 cross-target replacement | 0 | SURVIVES, still equivalent in this bounded projection: only asked-target effective tips can suppress asked-target tips. No claim of arbitrary replacement-owner qualification. |

Backward-carry probe: gate on r1 with only an r2 gap **ELIGIBLE**; empty baseline **ELIGIBLE**.
The local `backward_carry` wrong reading is separately refuted. No mutant result was counted
as production qualification. The new positional cases reduce the prior m2 coverage limit;
actual authenticated admission order remains a fixture input, not tested production behavior.

## Reused memory and scope limits

P1/SD-144 and the unchanged active plan bind accepted/base PEM independently of this branch:
`main@af02a1ac6236e51e99fec3b981f88c0fa3317699`, blob
`e389eea6f0820760d7fe8e0b9ea1d7e4b923b621`. The clone's origin/main still resolves there.
Re-read its metadata and all five canonical family applicability blocks; validation returned
`errors: []` using system Python (the requested Miniconda Python lacks PyYAML). Five families,
no notices, SSDS coverage UNINITIALIZED; no validated branch overlay. The existing batch-13
HAS is retained: DS-001 REVIEW_REQUIRED, PC-001/FF-001/SP-001/SP-002 NOT_APPLICABLE, with the
same reasons and no promoted capability. Bounded fallback remains the exact owner texts,
batch-12/gate-producer evidence and this supplied check. No absence-of-history claim or PEM edit.

No production code/tests, canonical Manual/catalogue, register, plans, source protocol,
release state, generated distributions or real ledger were changed. No network, push,
new `/5`, production activation, package installation, scientific campaign, fixture schema
migration, real credentials or production gate were used. Main-repository writes are confined
to the authorized scratch folder: report, bundle and repair evidence. Unrelated state is preserved.

The model's source graph, predecessor relation, witness request/task membership,
currentness/acting state, independence, human authorization and typed-content binding are
symbolic fixture inputs. Optional omitted witness metadata abbreviates already-qualified
earlier references; explicit metadata cases test the new boundary. This does not establish
real population discovery, reviewer eligibility, complete outside history, practical large-ledger
cost, actual human-content transport, migration or Renderer→retained core→signed decide→Admission.
C's content formats and extra disposition effect remain proposed, requiring actual contract
and consumer qualification if selected. Those required unexecuted checks block future build
acceptance claims, not completion of this bounded proposal repair. Same Claude recheck,
stakeholder choices, accepted amendment/register and reviewed 7b-0 detailing remain owed.

## Three required answers

1. **Material findings:** B1–B5 and N2–N6 confirmed and addressed in the proposed repair.
   The material consequences are witness reachability, genuine successor/conflict/revision
   discrimination, request-wide missing-slot refusals, possible GATE stranding, and explicit
   migration semantics. No empirical scientific finding or new Serious Challenge; SC-GP-R1
   remains open. The initial non-discriminating refutation is disclosed above. No agents
   launched and no delegate answers missing.
2. **Realized results or gate evidence / null envelope:** produced and reviewed synthetic
   engineering model outputs and stakeholder design-decision support, not scientific results
   or an executed production gate. Examined the pinned draft and listed semantic owners,
   review/probes, targeted schema/human-route shapes, 7b-0's schema hand-back, accepted PEM,
   model cases, inherited regressions/seeds and final diff. Materially unexamined: real records,
   scientific adequacy, live target discovery and auth/eligibility/currentness owners in
   composition, migration and human-content binding at runtime, real renderer/admission,
   scale, private/external issue history and full project history. Materiality basis: whether
   an omission could change unqualified-gate reachability, who can clear a gap, truthful
   coverage, request-wide effects, compatibility or F1. No retention/projection change to
   the product was implemented; proposed record/projection surfaces are marked in the amendment.
3. **Variants / selection / data / lineage:** two local model-source versions executed in
   two full runs, both 131 cases; selected the final by stronger rule discrimination after
   the initial failed refutation. One proposed baseline plus 15 local wrong readings; the
   unchanged external nine-variant mutant script and backward-carry probe each executed
   twice, once per local source version (18 mutant/control applications and two baseline
   passes, not 18 independent designs). Earlier author report records two source versions,
   86 then 95 cases; these and the two repair versions give a known four-version source
   lineage, without counting the reviewer's reuse of the 95-case candidate as another
   source version. Documentary options: two for C75, three for C76 (C supplements A);
   no stakeholder selection presumed. Synthetic identities/graphs only, no empirical,
   training or held-out data and no held-out reuse. No delegated runs. Earlier undisclosed
   project search history remains unknown and is excluded from this bounded count; no
   project-wide completeness, empirical validity or production adequacy claim.

## Retained evidence

| Artifact | SHA-256 |
|---|---|
| [repair1-evidence/models-seeds-initial.log](repair1-evidence/models-seeds-initial.log) | `f9f323ff74c154ed4b4ef55f9685827869660f239590b638d935e933092491b5` |
| [repair1-evidence/models-seeds-final.log](repair1-evidence/models-seeds-final.log) | `7b3c522a54277cbd19330493aa468b352cafb4c8dac6245996fd9424f0773c97` |
| [repair1-evidence/mutants.log](repair1-evidence/mutants.log) | `caf92ee813be5b40155e7d6064457f4967c9936be1bb88c86700534f23e5c3c7` |
| [repair1-evidence/probe-backward-carry.log](repair1-evidence/probe-backward-carry.log) | `bee5200615c34bff933b204e0e12737577fa8ab5b70df00c3b4f05d2ed062d1a` |
| [repair1-evidence/case-manifest.json](repair1-evidence/case-manifest.json) | `c57783d2e1163cc0ac37a78784e57cc7442625be3ec2421fd17de4b45c6babcc` |
| [repair1-evidence/structural-checks.log](repair1-evidence/structural-checks.log) | `4bf4215695f3c8ab39823e06925ac7ac2beb7960c0f3fa017540238c13f96772` |
| [repair1-evidence/verify.py](repair1-evidence/verify.py) | `2e26b1d7500609ad63ad86f84357bcf73c061ab8381042f499f259319966303f` |
| [repair1-evidence/execution-notes.md](repair1-evidence/execution-notes.md) | `047a991fee6303a672171255020b1b06e071e083f9e0a63491c064334994e239` |
| [repair1-evidence/initial-model/missing_records_gl.py](repair1-evidence/initial-model/missing_records_gl.py) | `9bc2dd6a3883bb19ee99035a11b87e7765158cb1abea7c3c711529070f457b91` |
| [repair1-evidence/initial-model/cases_gl_missing_records.py](repair1-evidence/initial-model/cases_gl_missing_records.py) | `88e54eed952ccc2e12066ef91cfc9b84443486531719dd65cdc1eb6446352b81` |

Reviewer scripts are unchanged in `review/`; their final logs are in `repair1-evidence/`.
The exact failed initial model and final committed sources distinguish the two repair trials.
