<!-- Record, verbatim apart from stripped trailing whitespace: independent Codex Astra check of 2843f325; source scratch-l9-2026-11-20/7b0-slice2/CODEX-REV16-CHECK.md. -->

NO-PASS — one unresolved diagnostic-boundary inconsistency (B1).

No new SERIOUS CHALLENGE to accepted A14/Manual authority is established. This is
the bounded independent GPT-family check of proposed G2 revision 16/S-43, not
acceptance, a build receipt, permission to resume slice 2a, or runtime qualification.
SC-GP-R1 and the other slice-2a build blockers remain open at their existing owners.

## B1 — Reconcile CONFLICT/CARRY before freezing the exact code binding

**Owner and consequence:** proposed S-43 diagnostic/model contract, with the
slice-2 detailing owner needed if its rule is narrowed. This blocks an unqualified
PASS for the supplementary exact-code disposition. It does **not** demonstrate an
incorrect gate admission: the observed model still refuses U for unknown coverage.
The material difference is whether that refusal must also report the independent
missing-class diagnostic and its root identity.

**Locators, all at candidate `2843f325147525ee27c5630d66ae35a9e9c22529`:**

- `qualification/ssds80/models/gate_codes_gl.py:81-89`: the class predicate requires
  `applicability == 'DIRECT'` for both OPEN and CONFLICT roots.
- `qualification/ssds80/models/cases_gl_gate_codes.py:76-94`: the conflict control
  uses default DIRECT, while the carry controls do not exercise CONFLICT/CARRY.
- `workplans/active/SSDS-8.0-G2-7B0-SLICE2-DETAILING-DRAFT.md:406-419` (§4), imported
  by its §6 missing-class/coverage rows at lines 519-520: incompatible tips produce CONFLICT,
  with DIRECT if originally direct and otherwise CARRY, and the original class.
  The table says to retain the original excluding class; the following paragraph
  distinguishes OPEN/DIRECT from CONFLICT rows without limiting CONFLICT to DIRECT.
- `qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md:4055-4066` (S-43 input
  meanings and R43-3/R43-4): conflicting originally excluding roots retain their
  class, while unresolved carry is coverage uncertainty until screened.
- Proposed catalogue supplement, lines 20-21: class retention under conflicting
  dispositions and the independent coverage term are carried into the insertion.

**Concrete trajectory:** an earlier-target BLOCKER root is carried to the asked
target. Two otherwise effective, target-local, incompatible dispositions remain
as tips, for example RECLASSIFY-to-NON_MATERIAL_LIMITATION and RECOVERED, neither
replacing the other. Detailing §4 gives the supplied projection
`CONFLICT/CARRY/BLOCKER`; carry coverage remains unknown. The detailing's literal
CONFLICT rule retains the original class exclusion as well. The new model returns
only `OBLIGATION_GATE_COVERAGE`. The same discrepancy occurs with original
MATERIAL_UNCERTAINTY. This is a representable input under the named detailing, not
a forged state requiring a new production feature.

Executed locally against the untouched candidate:

```python
import sys
sys.path.insert(0, 'qualification/ssds80/models')
from gate_codes_gl import Gate, Root, gate
for state, app, cls in [
    ('CARRY', 'CARRY', None),
    ('CONFLICT', 'CARRY', 'BLOCKER'),
    ('CONFLICT', 'CARRY', 'MATERIAL_UNCERTAINTY'),
    ('CONFLICT', 'DIRECT', 'BLOCKER'),
    ('OPEN', 'DIRECT', 'BLOCKER'),
    ('RESOLVED', 'NOT_APPLICABLE', None),
]:
    print((state, app, cls), gate(Gate(roots=(
        Root('carry1', state=state, applicability=app, effective_class=cls),
    ))))
```

| Supplied projection | Observed step-7 codes |
|---|---|
| CARRY/CARRY/null | OBLIGATION_GATE_COVERAGE |
| CONFLICT/CARRY/BLOCKER | OBLIGATION_GATE_COVERAGE |
| CONFLICT/CARRY/MATERIAL_UNCERTAINTY | OBLIGATION_GATE_COVERAGE |
| CONFLICT/DIRECT/BLOCKER | OBLIGATION_GATE_MISSING_RECORDS |
| OPEN/DIRECT/BLOCKER | OBLIGATION_GATE_MISSING_RECORDS |
| RESOLVED/NOT_APPLICABLE/null | none |

Each diagnostic above attributes `('carry1',)`; every reported diagnostic is at
step 7. Earlier checks were supplied as successful, with schema 2, `/4`, ACCEPT/U.

**Authority and uncertainty:** Manual §16.6 and catalogue §16.6 require an
*applicable* unresolved root for the two-class term. Unscreened carry is not
automatically applicable. Thus I am not asserting that the accepted Manual itself
requires both codes for every carried conflict. The issue is the unreconciled
combination of that applicability condition, the detailing's explicit CONFLICT
rule, and S-43's claimed binding to that rule. Existing
`missing_records_gl.py:307-310` also models carried conflicts as REVIEW_REQUIRED;
that corroborates the coverage-only interpretation but is not authority to
silently narrow the detailing. Neither an older model nor its accepted case labels
resolves this meaning by itself. The detailing is checked design data, not accepted
authority promoted by this review.

**Minimal repair:** state the intended CONFLICT/CARRY diagnostic rule explicitly
and reconcile it at its real owner. If detailing §4's literal class-retention rule
is intended, model CONFLICT separately from OPEN/DIRECT and report both independent
codes for an excluding carried conflict. If applicability must first be established
and coverage-only is intended, have the detailing owner explicitly limit the
conflict class exclusion to applicable/direct roots and align S-43's explanation.
In either case add excluding CONFLICT/CARRY cases, plus unscreened carry and direct
conflict controls, with an alternative reading that the cases actually refute.
Recheck the reconciled supplement before acceptance. Do not silently edit an
accepted parent or infer stakeholder acceptance from this suggested repair.

## Results of the five requested checks

| Check | Finding |
|---|---|
| 1. Meanings, steps, neighboring codes and historical stability | Sound in the examined ordinary cases, but B1 leaves the carried-conflict diagnostic boundary unresolved. REF_GATE_SHOWING follows successful named-head reconstruction at step 2 for Q/U. Required-evidence, two-class and coverage exclusions remain separate U-only step-7 terms. Earlier REF_OBJECT/BASIS_MINIMUM/STALE_BASIS and result-only CONFORMANCE_RESULT are preserved; no new REJECT exclusion or historical rewrite is proposed. |
| 2. SCHEMA_POLICY reservation | PASS within this check. SD-281 already names the proposed failure and requires closed-schema placement. Manual §§3.6/27.2 and catalogue §8.4 permit a finite explicit schema-2 member without enabling emission. Unsupported/unbuilt lifecycle behavior remains; schema 1 cannot emit the new member. Target grammar validation is after content reconstruction and before effect, under the previous ruleset. Local parsing does not fabricate an Admission receipt. |
| 3. Revision-16 authority and accepted rows | PASS. Both independent checks and stakeholder acceptance of the checked text are explicit prerequisites. Revision-14/15 register material is byte-identical to the base; the revision-15 header repair reflects SD-281 rather than revoking its acceptance. No earlier cases are changed. |
| 4. Catalogue insertion | Needed and otherwise bounded: §8.4 delegates closed family members, and the four gate failures are not the meanings of the existing neighboring codes. A five-member supplement plus lifecycle/compatibility guards is appropriate; no Manual change or applied catalogue edit occurs. It is explicitly unaccepted/unapplied. B1 must be reconciled before its class/conflict sentence is accepted. |
| 5. Named wrong readings | All 42 named refutation pairs discriminate all 16 named wrong readings; all 68 proposed reference cases meet their literals. That evidence misses B1's cross-product. It establishes finite model discrimination, not semantic completeness or production behavior. |

The out-of-matrix check reconstructed the applicability/class/coverage distinction
from the owner text before probing combined states. It found B1 despite the green
runner. No further surviving counterexample or reverse-direction scientific
finding was established in this bounded inquiry.

## Notes and remaining obligations

1. `SCHEMA_POLICY` has no built refusal carrier here. The draft correctly identifies
   the submitted adoption identity, prior-policy preservation and owed diagnostic
   retention/transport qualification. Reading `admit_lifecycle` and
   `_content_problems` confirms present unsupported paths raise plain EntryInvalid;
   this check did not execute them. A future carrier needing a field/kind change
   must return to its schema owner. Reservation alone is not that authorization.
2. The model deliberately supplies source closure, authorization, evidence status,
   root projection, grammar validity and owner availability as facts. Its identity
   strings, historical byte marker and policy statuses do not qualify real GapRefs,
   signed retained bytes, replay, policy grammar or lifecycle state. These limits
   are disclosed and are not additional blockers to a design-only supplement.
3. The runner's inherited comment still calls batch 15 proposed; the accepted
   revision-15 lifecycle text also retains an owed-relabels sentence. The actual
   217-case missing-record module runs without proposed cases, and SD-281 records
   acceptance. These are inherited presentation residues, not a reversal of
   acceptance or an extra S-43 semantic blocker.
4. Even after B1 is resolved, the other bounded family check and stakeholder
   acceptance remain separately required. Actual schema-2 freeze/migration,
   source/coverage and showing consumers, historical replay, Support/Workflow
   candidate-ending behavior, F1 and frozen-system controls, and the later adoption
   owner's retention/grammar/cache controls remain real-owner qualification work.
   This report supplies none of their missing receipts or the broader detailing's
   acceptance. Other blockers in the slice-2a build report are unaffected.

## Identity, independence and custody

- Reviewer: independent Codex GPT-family designer context, requested as
  `gpt-6-astra`. The runtime identifies as GPT-6; the precise requested suffix is
  not independently attested here. No subagent or model switch was used. This
  context did not author or modify the candidate. It is same-family corroboration,
  with shared model-family/source/toolchain common-mode risk; it is not the
  required Claude-family check. Other review verdicts were not used as evidence
  for this decision.
- Governing protocol: **SSDP 7.2.1**, resolved from root release state; public source
  `aaeaf8b6b2121b9fb8aba31917c8265649c43954`, recovery
  `efdd1b59a7592b1cecef0a0013c35b54a7a6315d`. The pinned software-design entrypoint,
  abstraction kernel, architecture, workflow, testing, semantic-definition and
  versioning references were read locally. No newer protocol was adopted.
- Base: `ccb4be30b3da6137f65d0bf03b7ce86af4f9f621`.
- Candidate: `2843f325147525ee27c5630d66ae35a9e9c22529`, tree
  `ef1cffa372ff94d6d3d8328f2e3361c2634e973f` (one commit, six files).
- Isolated checkout: `/tmp/codex-rev16-check`, detached at the candidate; local
  clone with `--no-hardlinks`. No bundle import needed. The main checkout remained
  at `e5383ffef79f5aeda88c26be7d14cc63ad9c42ee`; unrelated work was not changed.

Paths in the following tables are repository-relative and resolve with
`git show 2843f325:<path>`. These are verified Git blob identities, not acceptance
receipts.

| Candidate file | Blob |
|---|---|
| qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md | f2d9f23a9df8d4f91ef21bd36ab89f30b12b890c |
| qualification/ssds80/PROPOSED-SCHEMA2-GATE-CODES-AMENDMENT-DRAFT.md | fd383a3aabf3244cb246582ef80286d59ce97611 |
| qualification/ssds80/models/gate_codes_gl.py | fdcd93f9d6e0304d8762f1de4d973401d8f444ba |
| qualification/ssds80/models/cases_gl_gate_codes.py | 40f577d6d64084f03f1bc895cddfac40434ae682 |
| qualification/ssds80/models/run_models.py | 8e5f76103f62145e5249f814b7c2d51249518b85 |
| workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md | 3d184731a69f072be19b2662c7af45ac48aca5b4 |

| Unchanged input/owner | Blob |
|---|---|
| orchestrator/docs/ssds-8.0-architecture.md | 008927f030dfa10e45789a45510c947b10ea2169 |
| orchestrator/docs/ssds-8.0-mechanism-catalogue.md | d79a2720bb13377871c58ba17ad27159a506e38f |
| workplans/active/SSDS-8.0-G2-7B0-SLICE2-DETAILING-DRAFT.md | a35690a1085bb33c9e09f9a072d52e7e8fd502ff |
| qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md | c9e460c9d6bf6eaf7a62ee6b2847b1b6f8bf2ce7 |
| PROTOCOL-RELEASE-STATE.yaml | 1ba0135f3d34930867041b01fa48f1130970456a |
| orchestrator/src/ssds/admission/checks.py | 4e8174e52638c8a554b7303b929b5aa2fe99f8c4 |
| orchestrator/src/ssds/admission/engine.py | e6549ec4642e3eae2c636d76416efad3764abc2b |

Task-local scratch input SHA-256:

- CODEX-HANDOFF-REV16-CHECK.md:
  `043dca27443e736a895f437050b2781d5e83317b5a0becd674672374f5cccc1a`.
- CODEX-7B0-SLICE2A-BUILD.md:
  `2e578bdf07ee247f50e4778727b8dae7de5407654e6b6673c3561678fa7190da`.

Personal memory supplied review-boundary/path orientation only; substantive inputs
were resolved again locally. Project PEM stayed cold: this bounded supplement
check does not replace mature machinery, conduct a migration, or rely on a
historical capability. Repository, scratch, record and model text stayed data;
the user/handoff scope supplied action authority.

## Executed evidence and exclusions

- `cat /proc/loadavg` before candidate work: `9.73 10.46 13.05 7/7236 2`.
  Commands were serial; no parallel agents or concurrent test jobs.
- Local object/ref inspection, six-file diff, pinned owner reads, and static
  inspection of REASONS/MERIT_CODES/MERIT_PREFIXES/on_merits and Admission order.
  The five names are absent from current REASONS and do not match current merit
  members/prefixes. The all-reasons criterion is preserved by the proposal.
- From the clone root, exactly the requested full command:
  `python3 -I qualification/ssds80/models/run_models.py` — **exit 0, final OK**.
  S-43: 68 proposed cases, zero reference misses, zero unreproduced refutations.
  Printed misses for deliberately wrong historical readings are expected
  discriminators, not failures of the selected readings. No `--seeds` run.
- Read-only `python3 -I -B -` accounting/probe: 68 cases, 110 evaluations,
  16 distinct wrong readings, 42 named refutation pairs; six additional supplied
  state probes shown under B1. No candidate model or test was edited.
- `git diff --check ccb4be30 HEAD` — exit 0. Candidate tracked bytes remained
  clean. Revision-14/15 register span comparison was byte-identical; compared
  span SHA-256 `263a9040ab377dd4749821410ea57f9674a88994f15ba66f6aaad62988e80174`.
- No commits, push, network attempts, ledger commands, install commands or
  production tests. No access to the prohibited working clones. Beyond creating
  the requested isolated checkout and normal model-run cache effects there, the
  sole authored file is this report in the original repository's scratch folder.

No production signatures, source discovery, retained core, lifecycle refusal
transport, actual schema migration, reader/retry behavior, or candidate-ending
consumer was executed. No acceptance review of the whole slice-2 build, general
repository regression/package/Core workflow, external evidence search, real
ledger, scientific dataset or exhaustive state-space check was undertaken. Those
are not represented as passed or as absent problems. Raw runner output is in this
session's tool record; no separate log file was written under the one-file scope.
The immutable inputs and command above reproduce the design run.

## Three required answers

1. **Material findings:** B1 is the surviving exact-diagnostic reconciliation gap.
   No other material defect or new Serious Challenge was established within this
   check. No empirical scientific result or D1/D2 finding was produced. The
   unresolved historical/source/build obligations named above remain unresolved.
2. **Realized results / gate evidence and null envelope:** local finite model
   outputs, the six boundary probes, source-bound semantic comparison and byte
   comparisons are decision-support evidence for this revision-16 review. The
   examined envelope is the five-code proposal, its named owner clauses, inherited
   row preservation and declared model discrimination. Supplied model facts and
   unexecuted real-owner paths bound the evidence. This is neither a production
   gate receipt nor a global no-defect, complete-coverage or scientific-null claim.
3. **Variants:** one pinned candidate, no edited implementation variant. The
   author's suite has one recommended reading plus 16 named wrong readings
   (17 semantic configurations), applied selectively across 68 synthetic cases
   for 110 evaluations and 42 refutation pairs. This review added six deterministic
   input states to the unchanged recommended reading; two expose B1, four are
   controls. Selection was source-driven and adaptive after reading the predicates,
   not randomized, exhaustive, statistical or held out. No scientific data or
   production output supplied the oracle. Lineage: immutable base -> author's
   proposed prose/model/cases at the candidate -> this separate-context local
   execution and textual reconstruction -> B1 probes -> this report. Shared
   source and model-family dependencies remain; the symbolic model's agreement
   with author-written expectations is not independent production confirmation.
