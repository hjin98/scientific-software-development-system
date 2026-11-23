# 7b-i slice 1 stopped: admitted PLAN subject has no specified reconstruction minimum

**SERIOUS CHALLENGE SC-7BI-SLICE1-PLAN-MIN-1 — unresolved. Slice 1 is not qualified or complete.**

The new query cannot evaluate an admitted subject kind that its detailing inherits from 7a. A real signed
`/4` fixture admits a mode-only `MIGRATE` result of an accepted item naming the existing `PLAN` subject
`plan.work`, then admits its designated human's cutover record. Its prospective frame exists. The subject's
domain is `plan`, not `D1`–`D4`. Calling the new `cutover.conditions` raises **`KeyError: 'plan'`**.
All 218 full-suite modules passed before this additional type-boundary probe exposed the gap; that green
result does not establish completion.

**Earliest affected owner:** the coverage/type contract of
`workplans/active/SSDS-8.0-G2-7B-I-DETAILING-DRAFT.md`, **R2/R3 and T1/T2**, consuming
`SSDS-8.0-G2-7A-DETAILING-DRAFT.md` **R3 steps 1–2**. R2 takes subjects admitted under 7a-R3; that reading
excludes reserved/EXTERNAL kinds and requires `MIGRATE` otherwise than D1–D3, so it includes `PLAN`.
R3 supplies reconstruction defaults only for D1–D4. Manual **§0.6/§19.3/§19.5** supplies no `plan` default,
and §19.3's reconstruction-status meaning is for authority-bearing subjects. The existing L8j owner
explicitly restricts its counting scope to D1–D4. This is a challenge to the detailing's complete predicate
coverage within the authorized build, not a claim that the scientific authority is false.

The eager dictionary lookup is also a **D4 implementation defect**. Replacing that exception alone would
not establish the missing semantic rule. I have not invented a `plan` minimum, treated `PLAN` as D4,
declared condition 1 exempt, excluded a previously admitted kind, or chosen a new unsupported/wait rule.
Those would conceal the unresolved owner choice. The handoff requires stopping when the detailing needs
such a repair; the supplied candidate remains available for inspection, with the defect intact.

**Required resolution:** define how condition 1 applies to the `PLAN` domain (including the status meaning
and minimum/default), or explicitly reconcile that kind's cutover eligibility/staging with 7a-R3. Resolve at
the earliest affected semantic owner; a D4 detailing edit cannot invent a D3 meaning. Then rebind, repair the
accessor/query and qualify the chosen case before calling slice 1 complete. The existing
**SC-7BI-BUILD-GATE-1** still blocks slice 2 independently; neither challenge lifts `GATE_DECISION ACCEPT`.
Inherited SC-G2 and SC-L9T1-1 are unchanged.

## Identity, authority and preserved boundary

- Governing **SSDP 7.2.1**; SSDS 8.0 Phase G 7b-i **slice 1 only**.
- Asserter: Codex, GPT-family AI implementer. Assigned role: `gpt-6.1-sol`; this session exposes no exact runtime
  model attestation. No independent Review and no subagents.
- Clone `/tmp/codex-7b-i-build`, branch `codex/7b-i-build`.
- Baseline `514344de541f4ae499157b6aae2ed64b8bf92110` (plan revision 208).
- Sole commit **`5f1a7a0c954c1ec42b910858aa5247aa6bb82039`**, “Build 7b-i slice 1 cutover premises behind existing guards”.
  It is an **unqualified partial build**, not an accepted slice.
- Bundle created immediately after that commit and verified:
  `codex-7b-i-build.bundle`, SHA-256
  `49d378f53188d0b4119003e082740994e54087063a880f748eb230382fcde21e`.
  It contains the branch above and requires the exact baseline above.
- Both 7a-R8 guards and all of `admission/engine.py` and `derivation/history.py` are byte-identical to baseline.
  Admission's `_ACCEPTED` table and `GATE_DECISION` handling are untouched. No cutover fold, trial, integrating
  consumer, replay/checkpoint acceptance or positive gate was built. No push or real-ledger operation occurred.
- Manual, catalogue, workplans, models, PEM, release state, protocol source and generated distributions are
  unchanged. The original repository was written only inside this authorized scratch folder; its tracked HEAD
  remains `5ce7068e4623fc7f99b624c466c4c618d1b02d50`. Clone tracked status is clean.

Every owner is resolvable as baseline plus repository path. `evidence/slice1-bindings.json` and
`evidence/plan-domain-bindings.json` preserve exact baseline/candidate blobs; `final-integrity.json` records
the six-file mutation boundary. Earlier prerequisite Review receipts are input evidence, not acceptance here.
The previous untracked gate probe was moved into scratch before edits and was not rerun for this build.

## Counterexample and its limits

Reproduce from the clone's `orchestrator/`:

```bash
PYTHONPATH=src:. /tmp/claude-1000/ssds-runtime-20261115/bin/python -B \
  /home/samjin/agent-skills/scientific-software-development-system/scratch-l9-2026-11-20/7b-i-build/evidence/probe-plan-domain.py
```

`evidence/probe-plan-domain-bound2.log` records the fully bound repetition:

- `MODE_TRANSITION` admitted at position **5**, subject `plan.work`, kind `PLAN`, domain `plan`;
- immutable accepted item `plan.work.item`, kind `MIGRATE`, affected `['plan.work']`, empty write scope;
- genesis policy has authenticated `plan` acceptors/cutover holders and no reconstruction minimum;
- `frame.exists == True`; admitted mode remains `LEGACY(7.2.1)`, prospective mode is `NATIVE(ssds-rules/4)`;
- cutover record `sha256:f721b05b1ba2ab202286a0c51495fbbdebdde70e4143f697874b61b1d378aad0`;
- genesis `sha256:f78343759a985c25dfe1afd33711feaf4ebd1be73e775f202f7a4d76d49d0079`,
  head `sha256:aca0570980c6076aa563a0d4ca84d8ae6e2fb748a72db476ed518c805a5a7b99`;
- exception at `cutover.py:241` → `state.py:218`.

There is no patched status, seeded accepted entry, replacement Admission/proof owner, forced currency or positive
gate. The fixture reuses the accepted signed producers. Its L8j query returns `OPAQUE` with no counting records;
that API fallback is **not** asserted to establish an accepted reconstruction meaning for `PLAN`.
The probe demonstrates record/frame reachability and query failure. It does not claim this carrier passes its
other integration obligations, or that a PLAN cutover is G4-qualified. Generated fixture keys and homes are
ephemeral; logs retain public identities, bindings and reproduction source, not private keys or an authenticated
frozen-ledger replay receipt. Revisit this finding after owner resolution, not merely after removing the exception.

## What was built and D4 choices

| Owner/file under `orchestrator/` | Bounded change and choice |
|---|---|
| `derivation/state.py` | Exact `reconstruction_minimum` token parsing; D1–D3 RECONSTRUCTED/D4 PARTIAL defaults, not floors; shared parsing on all systems as R3 chooses. The accessor's uncovered `plan` lookup is the blocker above. |
| `derivation/reconstruction.py` | Reuses the same ordered status tuple; no second reconstruction calculator. |
| `derivation/cutover.py` | Cohesive volatile per-record diagnostics: held reconstruction/minimum, final direct exact subject MIGRATION, existing prospective preflight, retained promotion origin and real release eligibility, own admitted acting record for conditions 5/6, numbered missing conditions. No durable registry or second approval producer. |
| `admission/checks.py` | Registers `ENACTMENT_CUTOVER` in integration REASONS, outside merit codes/prefixes. No caller emits it yet. |
| Two new test modules | Predicate/record and existing frame/structural qualification, as mapped below. |

Delegated choices: use held pre-delta owned scope for the base endpoint so a changed scope cannot masquerade as
unchanged content; retain the last promotion/restoration episode across later scope/tenure changes; apply the
legacy carve-out premise only to a currently LEGACY source, preserving R6's UNGOVERNED exemption. The tests
found and corrected the initial owned-scope and UNGOVERNED-source errors before the commit. All six predicates
reuse existing semantic owners; the signature freeze and `_carried` implementations were not changed.

Shared old-system parsing deliberately widens previously rejected key-bearing policies. Historical replay T24
belongs to slice 3 and is not claimed here. Returning only ENACTMENT_CUTOVER for a missing cutover proof, permanent
non-merit waits, real trial suppression and guard removal remain slice-2 implementation obligations. No existing
test expected value was changed, deleted, weakened or marked expected-failure.

## Tests by assigned row

New modules are `tests/ssds/test_phase_g_7bi_conditions.py` (24 tests) and
`test_phase_g_7bi_freeze.py` (5 tests). Docstrings cite the independent owners.

| Rows | Evidence and bounded claim |
|---|---|
| T1–T2 | Exact defaults/tokens/malformed values; below/equal/above, explicit OPAQUE/no proposals including D1. **PLAN type coverage fails in the additional probe.** |
| T3–T4 | Held status/policy instead of base/candidate/live file; later lowering, supersession and unqualified candidates. Existing L8j standing, loss, scope/transport regressions run in the full suite. |
| T5–T7 | Direct subject/class/direction/endpoints; part and covering-class negatives; two separately current MIGRATION hops do not substitute; veto/BLOCKED/PROVISIONAL/REVOKED; unchanged subject with changed unrelated path; changed-scope negative. S-16 final-integration routing stays slice 2. |
| T8–T10 | Real prospective proof, no legacy/foreign-enactment substitute; final clean rebase and stale-context negative; proof alone changes no admitted mode/tenure/binding. Actual integrating binding remains slice 2. Other structural/witness controls remain covered by 7a regression. |
| T11–T13 | Actual admitted legacy promotion selects the original source release; on a later mode-only cutover frame, `eligible_releases(..., carried=True)` returns it through real `_carried`, with no direct fallback. Source scope/tenure drift removes it; fresh direct approval fills it without replacing the cutover record. Whole/UNGOVERNED exemptions, including an earlier permitted legacy departure. |
| T14–T15 | Own admitted record, inert nine-pair quiescence, empty lists in ordinary controls, prefix/foreign enactment absence, later designation, no lifecycle S2 currency; source mismatch is no frame. Existing 7a schema, signature, designation and window refusals run unchanged. |
| T27 | Four separate unadmitted request-premise controls for reconstruction, equivalence, acceptance and release. These are predicate halves, not integrating-request acceptance. |
| T28 | Real admitted challenges establish all three frozen S1 states; equal-tree source/destination findings, frozen r0/clear r1 and clear r0/frozen r1 split; no positive frame; non-merit; real item freeze wait, same-carrier resolution, REVOKED/independent latched end and fresh-carrier control. Integration/trial/replay/checkpoints remain slice 2. |

Recorded-policy changes in `with_policy` are **manufactured policy suffix diagnostics**, using real
Policy/State/Support. They are not claims that the staged RULESET_ADOPTION writer admitted them or that they are
authenticated replay fixtures. The candidate-only policy control is not a conforming AUTHOR-policy change;
it tests that the candidate's proposed policy cannot supply the held minimum. Ordinary legacy fixture
integrations used for release/rebase premises are not native cutover integrations.

## Executed evidence

Paths are relative to `evidence/`.

| Check | Result/artifact |
|---|---|
| Focused slice tests | 27 passed in `slice1-focused.log`; added direct-two-hop and UNGOVERNED-carve-out controls each passed separately. Final full suite includes both modules, all 29 new tests. Development failures are retained in `*-dev*.log`. |
| Required mutants | All **8 killed by assertions**: conditions 1–6 individually skipped, cutover classed merit, frame ignores `_freeze`. `mutants.json`, `mutant-*.log`, driver source. No import-error kill counted. |
| No-op controls | Initial copied suite: 28 passed; final committed-candidate copy: 7 discriminating targets passed, `final-noop/`. The initial no-op predates only the separately tested UNGOVERNED-source correction. |
| Full SSDS once on committed candidate | **218/218 modules, zero failures**, `full-ssds.log`; exact file inventory checked in `full-ssds-inventory.json`. Prescribed helper, `SSDS_JOBS=3`, no mutants alongside. Helper suppresses per-module unittest output, so no total-test tally is invented. |
| Protocol suite | **435 tests, OK, 3 skips**, `protocol.log`. Skips are the explicitly remote/CI-only 6.2/6.3/6.4 public-bootstrap realizations; not executed and not claimed passed under F1. Protocol surfaces remained unchanged through the final candidate. |
| Models | Prescribed isolated `run_models.py --seeds`: OK, zero reported misses, seeds OK, `models.log`. Design evidence only. |
| Snapshot/frozen resources | Coherent current snapshot and immutable historical resources, `snapshot.log`. No protocol-source/generated change requires new distribution generation. |
| Optional Core/package check | **395 tests, 13 modules, OK**, including wheel/sdist installed-product tests, `core-offline-final.log`. See deviations below. |
| Whitespace, custody, status | `slice1-diff-check.log`, `slice1-bundle-verify.log`, `slice1-clone-status.log`, `final-integrity.json`; commit diff clean, bundle verifies, clone clean. |
| New type-boundary probe | Admitted PLAN record/existing frame, then KeyError; `probe-plan-domain.log`, repeated `probe-plan-domain-bound.log`, fully bound `probe-plan-domain-bound2.log`. Expected red stopping evidence, not a passed slice test. |

**Execution deviations:** three optional Core invocations omitted `-j` and therefore used the runner's default
**13 workers**, exceeding the handoff's maximum three. The first two failed package setup; the last passed.
This cannot be retroactively called resource-compliant. The initial package setup also attempted index
resolution; DNS/network access failed and nothing was downloaded. All package reruns explicitly used
`PIP_NO_INDEX=1` and a `/tmp` wheelhouse recovered from the existing local pip cache; the initial offline
attempt lacked a reconstructed Python-3 wheel tag, corrected for the final run. `offline-wheel-manifest.json`
binds those cache artifacts. No successful external connection supplied evidence. All required full-suite work
used explicit three-job concurrency; later probes used one available job. A filtered read-only process check
confirmed only `test_step5_review` remained before the first PLAN probe was started.

## Unfinished scope and required answers

**No completed-slice acceptance report is written.** `CODEX-7B-I-SLICE1.md` remains absent because the owner gap
above prevents completion. This stop report, partial-build bundle and evidence are the delivery. No workplan
row, challenge disposition or acceptance state was edited. Slice 2's fold, every integration/trial caller,
7a slice-4 N1, positive D1/D2 gate trajectories, replay/checkpoint qualification and its mutants remain open.
Slice 3's activation/historical-policy replay, fixture receipts and downstream Dispatcher/presentation closure
remain open. Sibling 7b-ii/iii/iv, L9g/L10, G2/G4, production and stakeholder acceptance are not claimed.
PEM stays cold for this first bounded build; no memory capability was promoted. There is no production
retention/projection change; engineering logs, identities, hashes and the bundle are retained in this folder.

1. **Material findings:** new unresolved SC-7BI-SLICE1-PLAN-MIN-1, including the child KeyError and parent
   type/default gap, as detailed above. The initial owned-scope and UNGOVERNED-source errors were repaired.
   Execution deviations are disclosed. No material scientific finding; no delegate findings or unanswered
   delegate inquiries exist.
2. **Realized results / gate evidence and null envelope:** produced engineering qualification and stopping
   evidence from synthetic signed fixtures, not scientific results or human scientific-gate acceptance.
   Examined the bound handoffs/owners, six changed files, real parser/reconstruction/Support/preflight/release/
   structural/frame consumers, requested regressions and the additional PLAN trajectory. Materially unexamined:
   the deferred integration/trial/fold/replay/checkpoint/consumer surfaces above, accepted PLAN condition-1 meaning,
   real ledgers, deployment, positive gate production and G4. Materiality was whether a permitted record/frame
   can obtain a correctly typed, owner-supported six-condition decision without inventing authority.
3. **Variants / selection / lineage:** three production working versions (initial query; owned-scope correction;
   UNGOVERNED-source correction), one committed partial candidate; eight deliberately incorrect mutants and two
   no-op configurations. At least seven fixture/test edit states occurred during debugging/coverage additions;
   an exact whole-project fixture-history count is unavailable. One additional PLAN scenario ran three times in
   two probe-source versions, the latter adding bindings only; all reproduced the same failure. Three optional
   packaging environment attempts are listed above, not counted as product versions. Selection was by the
   accepted contracts and required discrimination, with post-result corrections/additions disclosed; no held-out
   data, scientific model search or threshold tuning. Data are synthetic trees/records and generated fixture
   keys. Earlier agents' search totals are unknown and not folded into a claimed global count. The prior stop's
   gate probes are retained historical input, not newly executed trials. The red PLAN result is retained and
   blocks the survivor's qualification rather than being excluded to preserve a green verdict.

Artifact hashes are in `evidence/slice1-artifact-manifest.json`; its report entry binds this stop report.
