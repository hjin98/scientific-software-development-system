<!-- Record, verbatim apart from stripped trailing whitespace: independent Codex Astra recheck of 31d8b801; source scratch-l9-2026-11-20/7b0-slice2/CODEX-REV16-RECHECK.md. -->

PASS — bounded independent GPT-family recheck of proposed G2 revision 16 / S-43 at `31d8b8011d20e6f1bb890426dec5a28adf6471ea`.

No new SERIOUS CHALLENGE or surviving blocker was established in this recheck. The original GPT B1 and Claude B1/B2 are closed **as proposal-review findings**. This does not accept revision 16, decide the SD-281 narrowing, accept the whole slice-2 detailing, authorize resuming the build, or qualify runtime behavior. The separate Claude-family recheck and stakeholder acceptance of the checked text remain required; this run supplies neither. SC-GP-R1 and the other slice-2a build blockers remain at their owners.

## Decision evidence

All paths and line numbers below refer to the repaired candidate unless explicitly stated otherwise. `D` is `workplans/active/SSDS-8.0-G2-7B0-SLICE2-DETAILING-DRAFT.md`; `S` is `qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md`. These aliases name the exact blobs in the custody section.

| Question | Observed result and disposition |
|---|---|
| GPT B1: excluding CONFLICT/CARRY | **Closed.** D §4, lines 406–419, and §6, lines 519–520, retain the original excluding class for CONFLICT, including CARRY, and independently retain unknown carry coverage. S R43-3/R43-4, lines 4068–4069, now says this explicitly. `gate_codes_gl.py:87–100` implements both terms. Both excluding classes produce both step-7 codes with the same root identity. |
| Claude B2: non-excluding root conflict | **Closed.** Manual/catalogue §16.6 requires unknown coverage for other unresolved conflicts. The model derives coverage directly from the CONFLICT root, without a supplied cause string. All three non-excluding classes were exercised with DIRECT and CARRY. The carried case yields one root occurrence in the coverage diagnostic. |
| Claude B1: unreachable old-system SCHEMA_POLICY | **Closed as a disclosure/decision-route defect.** S lines 4070–4079 and the second revision-16 row at workplan line 829 expressly restrict reachable emission to malformed `/4` grammar and identify the SD-281 narrowing as unaccepted. They require stakeholder confirmation or owner reconciliation. The narrowing itself remains undecided. |
| Catalogue index / Claude N1 | **PASS.** The 29-line unapplied draft is now an optional five-name/step index with one detailed S-43 route. Catalogue §8.4 already delegates the members; the index grants no delegation and replaces no full vocabulary. This also corrects the first GPT check's stronger claim that a catalogue insertion was needed. |
| Preservation | **PASS.** All 192 table lines before S-43 in the register, including revision-14/15 rows, match base and original draft exactly. Pre-S-43 Stage S body matches base, excluding front matter and terminal whitespace. Manual, catalogue, detailing, stakeholder record, production code and earlier model files are unchanged. |
| Required runs | **PASS.** Full design runner: exit 0, final `OK`. S-43: 82 proposed cases, no reference misses, no unreproduced refutations. `git diff --check ccb4be30..31d8b801`: exit 0. |

### Root-state evidence and the original GPT B1

The original counterexample was a carried excluding assertion with incompatible effective target-local dispositions, such as RECLASSIFY-to-NON_MATERIAL_LIMITATION and RECOVERED, neither replacing the other. D §4 projects `CONFLICT/CARRY` with the original assertion class. The old model omitted the class diagnostic. The repair chooses the literal detailing rule suggested as one repair route in the original review; it does not silently narrow D.

D §4 distinguishes the following inputs, which the recheck supplied to the untouched model. D §6 imports that distinction into the exact code binding. Each emitted diagnostic below is at step 7 and attributes the supplied root `r`.

| Supplied projection | Observed codes for fresh UNQUALIFIED ACCEPT |
|---|---|
| OPEN/DIRECT, BLOCKER or MATERIAL_UNCERTAINTY | `OBLIGATION_GATE_MISSING_RECORDS` |
| CONFLICT/DIRECT, either excluding class | `OBLIGATION_GATE_MISSING_RECORDS` |
| CONFLICT/CARRY, either excluding class | `OBLIGATION_GATE_MISSING_RECORDS` and `OBLIGATION_GATE_COVERAGE` |
| OPEN/DIRECT, any of the other three classes | none |
| CONFLICT/DIRECT or CONFLICT/CARRY, any of the other three classes | `OBLIGATION_GATE_COVERAGE` |
| CARRY/CARRY/null, no effective screening | `OBLIGATION_GATE_COVERAGE` |
| RESOLVED/DIRECT/null or RESOLVED/NOT_APPLICABLE/null | none |

The 18 valid projection rows represented by this table were crossed with U, Q and REJECT: **54 assertions passed**. Fresh Q and REJECT receive none of these U-only diagnostics. An excluding class alone still does not manufacture a coverage failure. The model accepts an already-computed S3 projection; these probes do not construct dispositions or qualify their eligibility.

This closes the exact-diagnostic discrepancy, not a broader applicability theorem. The accepted Manual/catalogue retain the unresolved-applicable-root condition; D supplies this cycle's conservative conflict projection. An unscreened CARRY/null row is not asserted applicable or assigned an invented class. A disagreement with D's explicit carried-conflict treatment must return to the detailing owner; this review does not accept or amend D.

The new `carried_conflict_blocker` and `carried_conflict_material_uncertainty` cases refute `conflict_direct_only` and `first_exclusion_only`. The three direct non-excluding-conflict cases refute `ignore_root_conflicts` and `empty_means_complete` (`cases_gl_gate_codes.py:82–103`). Thus the repairs have discriminators for the omitted branches, rather than only new expected labels.

### Policy reach and remaining stakeholder decision

The restriction was reconstructed from D §3.1, lines 107–136 (schema 2 activates only on `/4`), `derivation/history.py:842–848` (no system change to or from a joint-fixture system), and `ledger/schema.py:20–27` (`/3` and `/4` are those systems). SD-281, record item 149, lines 2129–2141, records the old-system key refusal and proposed code binding while leaving the adoption owner unbuilt.

Observed symbolic controls:

| Input | Result; selected policy remains prior policy |
|---|---|
| Owner unbuilt | `OWNER_UNBUILT` |
| Built owner, schema 2, `/4` to `/1`, `/2` or `/3` | `SCHEMA_UNSUPPORTED`, before grammar diagnosis |
| Built owner, schema 1, each `/1`–`/3` staying on itself, invalid key grammar | `SCHEMA1_NO_NEW_CODE` |
| Built owner, schema 2, `/4`, content absent | `REF_OBJECT` |
| Built owner, schema 2, `/4`, invalid grammar | `SCHEMA_POLICY` |
| Built owner, schema 2, `/4`, valid grammar | `CONTINUE_CHECKS`, not admission |

All **10 targeted policy probes passed**. `OWNER_UNBUILT`, `SCHEMA1_NO_NEW_CODE` and `CONTINUE_CHECKS` are model-only statuses, not new reason members or real receipts. Current `admit_lifecycle` and `_content_problems` retain unsupported/unbuilt `EntryInvalid` boundaries. Schema-2 reservation supplies no lifecycle producer, refusal carrier or permission.

The proposal now puts the real decision plainly: `/1`–`/3` must still refuse forbidden key presence and preserve prior policy, but cannot emit this schema-2 member under the bound transition contract. The stakeholder must confirm that narrower code binding or direct schema/transition-owner reconciliation. No accepted S-42 row or SD-281 record was rewritten to imply that decision already occurred.

### Regression, Challenge Pass and notes

I reconstructed the class, coverage, evidence, historical-reading and schema boundaries from their owners before composing the additional probes. A mixed input with one excluding carried conflict, a resolved root, a non-excluding direct conflict, bad required evidence and an uncovered source returned all three distinct step-7 diagnostics:

```text
OBLIGATION_GATE_EVIDENCE        -> (e,)
OBLIGATION_GATE_MISSING_RECORDS -> (conflict,)
OBLIGATION_GATE_COVERAGE        -> (source, conflict, benign)
```

Three variants of that input tested earlier boundaries: showing drift plus missing basis minimum returned both step-2 diagnostics and no step-7 diagnostic; failed original reconstruction returned only step-2 `REF_OBJECT`; failed present basis returned step-6 `STALE_BASIS`. These **four composition/precedence probes passed**. They challenge the omission/merging risk outside the author's individual case decomposition. No surviving contrary trajectory or new upstream Serious Challenge resulted within this scope.

The existing non-merit and neighboring-code boundaries remain sound in the examined sources. None of the five names is in current `REASONS`, `MERIT_CODES` or a merit prefix. Current `on_merits` still requires every reason to be a merit reason; S-43 preserves that rule. Required-evidence, missing-class and coverage codes remain distinct from claimed discharge, stale present basis, missing minimum, malformed schema and unanswered result conformance. No new ACCEPT-only exclusion is imposed on REJECT; Q remains capped at P under its owner.

The original **68 fixtures**, loaded in memory from `2843f325` and evaluated against the repaired model, had **zero reference misses and zero unreproduced refutations**. This directly checks preservation of the prior examined behaviors; it does not reuse the old review verdict as current evidence.

Non-blocking notes:

1. **N2 partly remains as historical presentation residue.** Stage S front matter, runner comment, workplan `revision_status` and §8 revision-15 entry now report settled S-42 cases. However, workplan lines 105–106 still say the 76 relabels are owed; the preserved older row/surrounding prose at lines 796–813 also contains proposal-era wording. SD-281, the updated status and the actual 217-case settled suite resolve the current state. This is not an acceptance reversal or S-43 semantic blocker. A later editorial reconciliation can correct the stale summary while preserving the accepted row's substantive obligations.
2. **N3 addressed within declared limits.** The combined step-2 case now discriminates `first_reference_only`, consistently with Manual §8.4's one-code-per-failed-check rule. The model still does not enumerate every reference check or authenticate a showing; S line 4112 says so.
3. **N4 strengthened, still symbolic.** Historical tests use noncanonical JSON spacing/order, distinguish a showing-drift refusal from a discharge refusal, and retain an already-schema-2 control. The wrong upgrade changes schema/receipt and remaps only the showing-drift reason. Reference outputs preserve the original bytes/receipt. This is stronger finite discrimination, not actual retained-refusal replay qualification.

## Custody, identity and independence

- Governing protocol: **SSDP 7.2.1**, independently read from `PROTOCOL-RELEASE-STATE.yaml`; public source `aaeaf8b6b2121b9fb8aba31917c8265649c43954`, recovery `efdd1b59a7592b1cecef0a0013c35b54a7a6315d`.
- Base: `ccb4be30b3da6137f65d0bf03b7ce86af4f9f621`.
- Original draft: `2843f325147525ee27c5630d66ae35a9e9c22529`.
- Rechecked repair: `31d8b8011d20e6f1bb890426dec5a28adf6471ea`; tree `13cfe7717ac1d6dbd93373c32a6c78821d3db1d7`.
- Review checkout: existing `/tmp/codex-rev16-check`, initially clean at the original draft; locally fetched the specified bundle with automatic Git maintenance disabled, then detached at the repair. No network fetch. No access to `/tmp/codex-s43` or `/tmp/codex-7b0-s2a`.
- Reviewer: independent Codex GPT-family designer context, requested as `gpt-6-astra`; runtime identifies as GPT-6, exact suffix not independently attested. This context did not author or modify either candidate. No model switch, subagent or parallel agent was used. Prior GPT/Claude findings and the repair report were read as hypotheses and scope evidence, then checked against the sources and behavior. Shared GPT family, source corpus, Python/Git toolchain and authored model/oracles limit epistemic independence. This is not the Claude-family recheck.
- Pinned software-design entrypoint, abstraction kernel and applicable architecture, workflow, testing, semantic-definition and evidence owners were read locally. Personal memory supplied review-boundary/path orientation only; substantive authority was rebound locally. Project PEM remained cold for this bounded local proposal recheck; no historical capability or integrated memory was used to decide it.

Exactly six files differ from base. Verified candidate blobs:

| Path | Blob |
|---|---|
| qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md | `78b84fdd8da79cf8cc12c5af022b4d4d21898651` |
| qualification/ssds80/PROPOSED-SCHEMA2-GATE-CODES-AMENDMENT-DRAFT.md | `be7729ada8247bb6498f6d9bdf1e6ae7130c4d1f` |
| qualification/ssds80/models/cases_gl_gate_codes.py | `79eb128164461c149fb90585d9239bb675894562` |
| qualification/ssds80/models/gate_codes_gl.py | `ee3c80e86420d915e68daa3d4cb18b9907217ba9` |
| qualification/ssds80/models/run_models.py | `39ab21702be7b32a22e8a551cdfbd5112040dfbe` |
| workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md | `410271f5e7b27997f6f95393a48a27763625d288` |

Material unchanged owners, verified equal at base and repair:

| Path | Blob |
|---|---|
| orchestrator/docs/ssds-8.0-architecture.md | `008927f030dfa10e45789a45510c947b10ea2169` |
| orchestrator/docs/ssds-8.0-mechanism-catalogue.md | `d79a2720bb13377871c58ba17ad27159a506e38f` |
| workplans/active/SSDS-8.0-G2-7B0-SLICE2-DETAILING-DRAFT.md | `a35690a1085bb33c9e09f9a072d52e7e8fd502ff` |
| qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md | `c9e460c9d6bf6eaf7a62ee6b2847b1b6f8bf2ce7` |
| PROTOCOL-RELEASE-STATE.yaml | `1ba0135f3d34930867041b01fa48f1130970456a` |
| orchestrator/src/ssds/admission/checks.py | `4e8174e52638c8a554b7303b929b5aa2fe99f8c4` |
| orchestrator/src/ssds/admission/engine.py | `e6549ec4642e3eae2c636d76416efad3764abc2b` |
| orchestrator/src/ssds/derivation/history.py | `35d1314363ca71fddf9ded1106fdfd4e452e1fe1` |
| orchestrator/src/ssds/ledger/schema.py | `a19324b46b127ed0712426f0bde822d9858bdc22` |

Scratch evidence SHA-256, all in this report's directory:

| Input | SHA-256 |
|---|---|
| CODEX-HANDOFF-REV16-RECHECK.md | `115170117e9ba6e3a6f224f882d6361df3ef26f21c97db7d450fec8a14de6a8d` |
| CODEX-HANDOFF-REV16-CHECK.md | `043dca27443e736a895f437050b2781d5e83317b5a0becd674672374f5cccc1a` |
| CODEX-REV16-CHECK.md | `b6bdd0b9e77e843bfdf76ef4acb887cdf2a19b24f49bb22eb597063d42f8a69a` |
| check-2843f325-claude.md | `6b63f95f3a73ae2b9076bdb8143d7c85b0261b483ece67f545367208939f2043` |
| CODEX-S43-REPAIR.md | `0c1de8159602e689c5ac723d982bc1ebd4cedc62ed3aaf084b87163856e01616` |
| codex-s43.bundle | `e19c5def6ef00042c508170886e8a245db48fae08a1ca3312634982029f86553` |

## Executed checks and limits

- Initial required load check: `cat /proc/loadavg` -> `7.62 8.07 10.18 8/7169 2`. Commands were serial; no concurrent test jobs.
- From the clone root: `python3 -I qualification/ssds80/models/run_models.py`, once, **exit 0 / OK**. The inherited runner prints expected misses for deliberately wrong historical readings; the reference readings and required refutations pass. S-43 has 82 proposed cases; the inherited missing-record module has 217 settled cases. No `--seeds` run.
- Read-only `python3 -I -B -` accounting confirmed **82 cases, 135 evaluations, 19 distinct wrong readings and 53 named refutation pairs**, with zero reference misses and zero unreproduced refutations. It also executed the 54 root/context, four composition/precedence and 10 policy probes above; three authored historical controls were inspected again.
- A separate in-memory run of the original 68-case fixture source against the repaired model passed its original expectations and named refutations. No source or test was edited.
- `git diff --check ccb4be30..31d8b801` passed. The review checkout remained clean, including no untracked report there. The full runner may refresh ignored Python caches in that checkout.
- Register comparison: take text before `### 4.3 Stop rules`, remove the new S-43 section where present, retain every line starting `|` including line endings. All three refs have the same **192 lines / 99,775 bytes**, SHA-256 `c36af28f58fb98deb64e6d61a57484c207b6ae5d4a7eeb084a63edd5d3b1a40c`. An initial helper incorrectly compared the base's later tables too and failed its assertion; the corrected common section bounds above passed. That was a review-helper scope error, not a candidate failure or an ignored failing check.
- Stage S comparison: exclude YAML front matter and new batch 16, strip terminal whitespace only. Base and repair have the same **360,351 bytes**, SHA-256 `6de1517059c9a9ee2cc0e327108c77be9b439b2d531ed95357e6e3ed62e7a496`.
- No commits, push, network attempts, ledger or install commands. The only authored repository file is this report. No protocol source, generated distribution, production implementation, accepted record, ledger, PEM or unrelated worktree state was changed.

The immutable model/fixture files plus the command above reproduce the required run. Direct probe inputs, expected distinctions and observed outputs are retained above; executable probe text and run output are in this session's tool record. No additional log was written under the one-report scope, and the author's `/tmp` repair logs were not used as execution evidence.

Not examined or executed: production Admission, source discovery or S3 projection; signature/lineage eligibility; actual policy grammar/adoption/refusal carrier; real schema migration; retained history, retry, cold/warm caches or reader behavior; Support/Workflow candidate-ending consumers; the whole slice-2 build or its other blockers; general repository regression/package/Core acceptance; external/native issue searches; scientific datasets or an exhaustive state space. Unchanged inherited models were run by the required runner but not independently audited in full. Supplied projection/grammar/authorization facts are not proof of those real owners.

Before dependent build/closure, S lines 4157–4166 retain the owner obligations: the two checks and stakeholder decision, actual schema-2 full-vocabulary freeze, D §7 A01/A02/A08–A12 and G04/G06/G10/G18, real showing/source/refusal/replay and candidate-ending paths, U exclusions separately and together, Q/REJECT and earlier-failure controls, all-five singleton/mixed-merit controls, schema-1 replay/REISSUE, F1 and frozen-system controls. S42-ADOPTION separately owes supported-operation checks, reconstructed grammar, refusal transport/retention, prior-policy preservation, authorization and historical/cache qualification. Required unexecuted checks remain blocking at those acceptance boundaries; this design-only PASS supplies none of their receipts.

## Three required answers

1. **Material findings or none.** No surviving material defect was established in the bounded repaired proposal. GPT B1 and Claude B1/B2 are closed with the source/behavior evidence above. The SD-281 narrowing is an explicit outstanding stakeholder decision, not an accepted fact or a new hidden exception. N2's stale summary is non-blocking. No empirical scientific result, D1/D2 finding or new reverse-direction Serious Challenge was established. No agents were delegated work.
2. **Realized results / gate evidence, with null envelope.** Yes: deterministic design-model observations and decision evidence for a human revision-16 gate. No scientific result or production gate receipt. Examined population: this six-file proposal and its repair delta, the five-code boundaries, owner passages listed above, conflict/carry combinations, policy reach, earlier-step composition, historical controls and accepted-row preservation. Materiality basis: hiding an independent exclusion or its identity, merging distinct failures, ending a candidate incorrectly, rewriting history, enabling an unbuilt owner or misstating an accepted decision. No additional missing realized record was identified that could change this bounded proposal-review verdict; that is not a global absence claim. Materially unexamined real-owner and broader acceptance evidence is listed above and remains owed. This report introduces no product inspectability or retention requirement; its record retains the review inputs, outputs, limitations and decision.
3. **Variants: count, kind, selection, data and lineage.** This context executed **one repaired candidate**, with one proposed reference reading and 19 authored wrong readings (**20 semantic configurations**), selectively evaluated in 82 synthetic cases / 135 evaluations / 53 refutation pairs. It also ran the original 68-fixture suite against that same repaired model, plus 68 targeted probe evaluations (54 root/context + 4 composition/precedence + 10 policy); the three repeated historical controls and displayed root outputs overlap those evaluations and are not independent samples. Inputs were selected to distinguish the owner rules and prior failures; they are synthetic, adaptive to the previous reviews, neither random nor held out. No competing implementation was authored or selected. Source lineage is base -> original `2843f325` -> GPT/Claude NO-PASS reports -> repair `31d8b801` -> this recheck. The repair report describes two intermediate repair snapshots and at least three known author snapshots including the original; this context did not reconstruct or execute those intermediate snapshots. Earlier author search and unrecorded probes remain an unknown interval. Inherited runner configurations and repeated suites share sources/oracles; their counts do not establish independent confirmation, statistical generalization, stakeholder acceptance or production validity.
