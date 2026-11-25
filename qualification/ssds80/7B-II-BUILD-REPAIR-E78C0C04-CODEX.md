# Phase G 7b-ii: bounded D4 repair after the 8ff3cebe review

**SERIOUS CHALLENGE:** none newly established. Inherited SC-L9T1-1, SC-G2, the SD-257 gate cells and the native PLAN decision remain with their existing owners. This repair does not resolve or ratify them.

**Author disposition:** B1 and B2 are repaired/qualified on the candidate below; all required repair checks completed. Cross-family recheck and integration remain separate. An ordinary replay gap on `/1`–`/3` was confirmed and left open outside this repair. The historical SD-248 cache question receives a static, conservative disposition below, not a claimed reproduced stale-cache failure.

Governing SSDP **7.2.1**. AI asserter and implementer: GPT-family Codex, this session; no agents launched. The exact hosted model label `gpt-6.1-sol` cannot be independently attested here. This is implementation and self-check evidence, not independent Review or stakeholder acceptance.

## Candidate, scope and custody

- Clone: `/tmp/codex-7b-ii-build`; branch: `codex/7b-ii-build`.
- Repair baseline: `8ff3cebe`. One repair commit: **`e78c0c04c0344cbcdf6bbe1faaf3175160e25e55`**, “Reject smuggled native unit effects and qualify repair boundaries”. Tree: `f6e06f337154446c0bb88d04ab9993258df88233`.
- Bundle: [codex-7b-ii-r1.bundle](codex-7b-ii-r1.bundle), created immediately after the commit with `git bundle create … bc9b8dc7..codex/7b-ii-build`, then verified. It advertises the exact candidate branch and requires `bc9b8dc7bd5294b85c206548ccb34e684025a326`.
- Governing detailing: `workplans/active/SSDS-8.0-G2-7B-II-DETAILING-DRAFT.md`, blob `7abe00713eb5b61e0ca93d5752b9c8c48b6c297b`, SHA-256 `8643065dfcdf6d0c80cdab6c2c933d06f3d1f0dfddc18be45f6143e840e9ac77`; R8/R9/R10 and T5/T16–T22/T28 own this repair. Exact handoff, review and unchanged owner bindings are in [bindings.json](repair-evidence/bindings.json).
- Seven changed files, all under `orchestrator/src/ssds` or `orchestrator/tests/ssds`; [candidate.diff](repair-evidence/candidate.diff) is the complete repair delta. Runtime changes are confined to `derivation/unit_cutover.py` and the private cache version in `derivation/history.py`.

The clone is clean. The source repository remains at `bc9b8dc7` with no tracked changes. Writes there were confined to this authorized scratch folder. No push, network attempt or real ledger was used. No Manual/catalogue, plan/draft, model, PEM, release-state, canonical protocol, generated distribution, frozen snapshot or Core source changed. The parallel gate/salvage implementation was not edited or merged. Project PEM stayed cold: this is the first bounded repair of these local defects, not mature replacement or a memory-bound task. Generic prior-run memory supplied only a reminder to rebind identities; no old acceptance was reused.

## Finding dispositions

| Finding | Author disposition at the owning code/test |
|---|---|
| **B1 / R9 / T21** | Confirmed on both early returns; `unit_cutover.integration_effect` now refuses a recorded native effect with no Y and includes recorded native effects in Y identity/effect comparison even when Y is ordinary and has no native records; P1, its control and the targetless variant are signed cold/warm replay tests. |
| **B2 / R8 / T18** | Each `_matches` conjunct and the extra-root loop now has a legal-geometry discriminator, actual Admission/Workflow/budget assertions and an assertion-killed mutant; all clauses are live, so none was simplified away. |
| **N1 / T5 / T28** | Geometry tests require their specific structural code, `no_frame == 'ill-formed'` and absence of the proposed root; the new-destination case specifically requires `STRUCT_MODE_MIXED`. |
| **N2 / T16** | Adopted P2 with exact decision/reasons/position replay, no append/ref/membership/budget change, and successful fresh-request integration of the same pending carrier after relief. |
| **N3 / T19** | The second carrier now requires exactly `{REF_TARGET, OBLIGATION_PREDICATE_UNMET}`, no integration/ref/tenure restart and unchanged iteration/budget state. |
| **N4** | The three 7b-ii expected-failure cells remain decision pending; their ordinary companion tests still pin the SD-257 `SCHEMA_UNSUPPORTED` gate refusal and PLAN `5 out of scope` / `ENACTMENT_FRAME` / `AUTH_WRITE_SCOPE` / `CONFORMANCE_FAILED` boundary. |
| **N5** | Retained disclosure: continuity restoration is a host-signed derivation diagnostic after the real producer refuses `SCHEMA_UNSUPPORTED`; no recovered integration or independently discriminated settledness claim is made. |
| **N6** | The build moved `/6` → intermediate `/7` → final `/8`; this repair advances to **`ssds-derivation/9`** and tests rejection of `/5`–`/8`; standalone round-211 SD-248 needs the conservative invalidation disposition explained below. |
| **N7** | The review's merge observation is retained as historical evidence only; this repair changes no engine/salvage source, and no new combined round-211/7b-0 merged-tree qualification is claimed. |
| **N8** | The earlier Core pip/DNS attempts remain an inherited process deviation; this repair made no network attempt and ran no Core installation/test command. |
| **N9 / T17** | The test asserts `frame is None` at the real `Admission.trial` boundary **before** calling the real trial; `release_trial_not_suppressed` now dies by that assertion, independently of History's guard. |

### B1: final owner and replay boundary

The repaired owner is `unit_cutover.integration_effect`, called by `History._fold` before structural membership changes. When Y is absent, a recorded native effect itself requires refusal, even without records. When Y exists, a recorded native effect prevents the ordinary-carrier early return, so the existing canonical `integration_fields(Y)` comparison runs before any fold. Ordinary non-native behavior remains outside this new native check.

`Replay.test_t21_ordinary_carrier_cannot_smuggle_native_deltas` covers ordinary X2's own fields as a positive control, native deltas borrowed under X2, and native deltas borrowed under a conflicting X2 with no integration target. Both corrupt variants reproduced on the baseline (`b1-red-corrected.log`: two assertion failures). On the repair, cold and checkpoint-resumed histories stop at the offending position with the expected `Undecidable` reason, while the prior p/u membership remains readable as `s1`. Existing T21 premise/window/signature negatives remain covered.

`DERIVATION_VERSION` is `/9` because an old checkpoint could already contain B1's bad folded membership. The only changed pre-existing expected value is `test_gate_lift_l7b.EquivalentSuccessors.test_the_checkpoint_resume`'s `/8` → `/9` key assertion, owned by R10 and Manual §5.9's cold/warm equality requirement. This is global private-cache invalidation, not an old-system ledger/ruleset migration.

### B2: independent clause discrimination

The new integration test uses real signed producers and concurrent integrations, then a clean rebase. A retained child `w` owns a pre-existing file; removing its declaration leaves that file owned by p and preserves legal geometry and S's scope/tenure. The endpoint leg changes T's legal `renamed_from` declaration and supplies its concurrent prospective acceptance.

| Leg | Move equality | Source-tenure equality | Endpoint `_effect` equality | Real result |
|---|---|---|---|---|
| Remove declared child w | false | true | true | Native codes exactly `{REF_TARGET}`; Admission `{REF_TARGET, STALE_RETAINED, OBLIGATION_PREDICATE_UNMET}`. |
| Change T's endpoint declaration | true | true | false | Same exact native and Admission code sets. |
| Source mode round trip | true | false | true | Native `{REF_TARGET}`; Admission `{REF_TARGET, OBLIGATION_PREDICATE_UNMET}`. |
| Competing carrier has already moved p | No legal move root remains; its record is still `_current_approval`-eligible | — | — | Extra-root loop alone supplies native `{REF_TARGET}`; Admission `{REF_TARGET, OBLIGATION_PREDICATE_UNMET}`. |

The tests preserve the actual earlier L4 endings: `3 own-unit move` on the first, second and fourth legs, and `3a no frame (ill-formed)` on the source-tenure leg. They assert no pending candidate, unchanged iteration/budget state across the refusal, no ref move/integration and no additional membership or tenure effect. They do **not** attribute those already-latched endings to a newly executed REF_TARGET budget transition. These are independent Boolean-clause discriminators, not exhaustive independent mutations of every field inside `Move`.

### Open out-of-scope finding F-7BII-R1-ORDINARY-DELTA

**Observation, AI asserter Codex:** on this exact candidate, the real signed replay consumer also accepts another carrier's ordinary membership deltas on each of `/1`, `/2` and `/3`. The probe prepares an all-UNGOVERNED same-mode p/u move, then an ordinary design-only X2, and manufactures a host-signed diagnostic admission naming X2 with the first carrier's deltas. Controls keep u in `s1`; forged deltas move u into `s2`, with no `Undecidable`, cold and warm. This is six synthetic fixture histories and twelve cold/warm observations, not twelve independent histories.

Evidence: [probe-ordinary-deltas.py](repair-evidence/probe-ordinary-deltas.py) and [its log](repair-evidence/probe-ordinary-deltas.log). D4 owners: `History._fold`'s accepted `adopted_deltas` application and `frames.integration_fields`' canonical carrier/effect identity; relation to the bound integration/replay contract is Manual §§7.6/21.6 and the I8 field owner. **Interpretation:** the ordinary replay consumer trusts the signed entry's deltas without the corresponding Y comparison. This is an authenticated corrupt-history diagnostic that deliberately bypasses Admission, not a demonstrated ordinary request producer exploit or a production incident.

**Status:** OPEN, outside this repair; old systems were not repaired. Revisit under separately authorized ordinary replay-consistency work, with these controls as reproduction evidence. `/4` ordinary non-native drift was not separately probed. No general old-system/cross-mode or production exposure claim follows from the tested same-mode cases.

### N6: SD-248 on its standalone recorded line

Inspected `287b1c2773a990b6692d13f564dbeca6fc219835`: the `Judgments.domain_of` change was recorded with `/6` unchanged. **Conservative D4 answer: yes, that standalone change should have received its own bump unless cached-fold equivalence was established.** No such qualification is supplied here. It changes disagreement policy/owner semantics; saying judgments are not serialized is insufficient because `_resume` also skips `_fold`'s semantic checks, and fold-time validation can reach `Support.current` through `cutover._accepted_item`. Manual §5.9 requires resumed derivation to equal cold derivation.

This is a static impact inference and conservative invalidation disposition, **not** an executed SD-248 stale-checkpoint counterexample. Current `/9` rejects `/6` (and `/7`/`/8`), so this repair does not leave its current candidate on that old key. No standalone round-211 source or branch was changed; no standalone `/6` cache qualification is claimed.

## Executed evidence

Test interpreter throughout: `/tmp/claude-1000/ssds-runtime-20261115/bin/python`, `-B`; SSDS modules use `PYTHONPATH=src` from the clone's `orchestrator/`. Orchestration/receipt helpers also use system `python3`.

| Check | Result | Receipt |
|---|---|---|
| Full SSDS, once on final commit | **232/232 modules; 4,267 tests; zero failed modules; 10 declared skips and 10 expected failures**; all module tallies present | [full-suite-e78c0c04.txt](repair-evidence/full-suite-e78c0c04.txt), `full/{manifest,results}.json`, retained per-module logs |
| Protocol suite | **435 tests, OK, 3 skips** | [protocol.log](repair-evidence/protocol.log) |
| Models with seeds | **21 S5 families / 753 cases, zero S5 misses; seeds OK**; older/refuted readings retain their intentional misses | [models.log](repair-evidence/models.log) |
| Protocol snapshot | Current source match and frozen profiles coherent | [snapshot.log](repair-evidence/snapshot.log) |
| B1 + exact-request/trial focused regression | 10 tests, OK | `b1-regression.log` |
| Corrected N1 geometry regression | 3 tests, OK | `n1-final.log` |
| Mutants and no-op | **10/10 mutants killed by assertion; no setup/import/syntax/NameError or uncaught owner error used as a kill; 7-test no-op OK** | [mutants/results.json](repair-evidence/mutants/results.json), per-variant logs, `run-repair-mutants.py` |
| Whitespace, protected paths, hashes, custody | Clean for repair and `bc9b8dc7..HEAD`; all bound files match; clone clean; bundle verified/exact | [final-verification.json](repair-evidence/final-verification.json), `bundle-verification.log` |

The ten mutants are: the reviewer's `claude_matches_tenure_only`; reruns `codex_compromise_cutoff_omitted` and `codex_release_trial_not_suppressed`; separate omission of move identity, endpoint equality, source tenure and extra-root REF_TARGET; the ordinary-carrier and targetless early-return regressions; and acceptance of cache `/8`. Exact patches and selected tests are in the mutation JSON/script. Each copy inherited `os.environ`, ran serially, and was removed after its log was retained. Mutation completion preceded the full-suite start; no mutants ran beside it.

The full runner executes the same file-by-file unittest boundary as `run-full-jobs.sh`, retaining per-module output and tallies rather than discarding them. `run-full-repair.py` and `full/loads.jsonl` preserve the command and scheduling method. Maximum launched concurrency was three; maximum load at a launch was 15.89; every launch respected its sampled cap. **Resource departure:** at an observed load 16.62, two already-running modules were still draining. No additional module was launched then. Thus an instantaneous one-running-job cap was not achieved during that transition; `full/load-observations.jsonl` retains it. The one full run completed without restart in about 42.7 minutes.

No protocol-source/generated-descendant or Core change triggered package regeneration or a new Core suite. The protocol and snapshot checks above are newly executed; no prior Core receipt is relabelled as current-candidate execution. No Core run was made, so offline wheels/`-j 1` were not invoked. The original build's nine fresh/nine retained scratch histories were not separately rerun; no prior history receipt is claimed current for the changed fold. Current fresh fixture/replay evidence comes from the executed suite. A new merged-tree run, production scale, real ledgers, rollback/fencing/re-cutover, positive PLAN/SD-257 gates and a recovery producer remain unqualified.

## Failed probes and process disclosures

- The first B1 command targeted a not-yet-created evidence directory and executed no test. The first actual red test then reached the forged case but its targetless fixture called `integration_fields` on a refusal string; that setup error is retained in `b1-red.log`. The corrected baseline run (`b1-red-corrected.log`) has two genuine assertion failures, one per attack.
- Four drift-probe versions are retained (`probe-drift-v1.py` through `-v3.py`, final `probe-drift.py`, their logs). Early versions exposed invalid sibling overlap, a leaf parent, malformed manifest/context usage, and an unrelated unclassified-file conformance violation. The final version realizes the three legal cases. These exploratory failures were not treated as product defects or mutant kills.
- The first combined six-test B2/N1/N3 run had one overly strong new geometry assertion: a changed p could leave u individually eligible even though the whole frame was invalid. It was corrected to pin the specific structural refusal and p's absence as an eligible root. The other five methods passed; the corrected three-test geometry run and final complete suite pass. The failed combined receipt remains `b2-n1-n3-regression.log`.
- One incidental `run_models.py --help` invocation in the source tree executed models because that script does not implement help. Its console output was not saved as a standalone receipt and is not used for candidate qualification. The final-candidate `--seeds` run is retained separately. There was no network attempt.
- The exact requested model label was not runtime-attested; implementation is explicitly attributed only to this GPT-family Codex session. No independent reviewer/model-family claim is made.

## Three required answers

**1. Material findings.** B1 is confirmed and repaired at the shared pre-fold owner; B2's qualification gap is closed by independent legal clause discriminators and assertion kills. N1/N2/N3/N9 are strengthened as above. F-7BII-R1-ORDINARY-DELTA is a confirmed engineering finding left open on `/1`–`/3`; N6 is a static historical cache-impact disposition with the stated empirical limit. No scientific finding or new upstream Serious Challenge was established. All findings from this session's tools are included; no agents were used.

**2. Realized results / gate evidence; null envelope.** Yes: synthetic engineering implementation/Review evidence, comprising real signed fixture producers, Admission/publisher/ref behavior, manufactured negative replay, checkpoint outcomes, model checks, regressions and mutation controls. No scientific data, physical observable, scientific uncertainty estimate, empirical scientific adequacy claim, real-ledger result or stakeholder gate decision was produced. Examined: the seven-file repair, bound R8/R9/R10 owners, actual History/Admission/Workflow/cache consumers, ordinary `/1`–`/3` diagnostics and the listed suites. Materially unexamined: new combined gate/7b-0 integration, production/long-chain performance, exhaustive individual Move-field permutations, standalone SD-248 cached/cold counterexamples, recovered positive integration and deferred gates/PLAN/7b-iii/iv. Materiality basis: whether a behavior can change permission, membership/tenure, acceptance binding, refusal/budget attribution or F1/compatibility in the authorized repair. No product retention/projection or inspectability-surface change; these scratch artifacts are agent-authored evidence for the reviewer/stakeholder, not accepted product authority.

**3. Variants, selection, data and lineage.** One successor implementation commit on `8ff3cebe`, with precommit helper/test corrections disclosed above. Diagnostic variants: eleven isolated mutation/control copies (ten mutants and one no-op), each run once; four drift-probe versions, a geometry probe, two actual B1 baseline-red invocations and the ordinary replay probe (six generated histories, each cold/warm). Focused reruns overlap the one final full suite and are not added as independent samples. Protocol ran once; candidate models-with-seeds and snapshot ran once, with the separate incidental source-tree model invocation disclosed. Selection criterion was conformity to the task's pinned owners and discrimination of the review's proposed wrong concretizations, including corrections after observed fixture/oracle failures; no favorable-performance or scientific-result selection. Data are synthetic repository fixtures and unchanged model cases, with repeated/held-input reuse explicit and no held-out scientific dataset. Earlier build/reviewer mutation counts remain their own bound lineage in `CODEX-7B-II-BUILD.md` and `check-8ff3cebe.md`; they are not counted again here. Whole-project pre-baseline exploration is unknown, so no whole-history search count or independent population claim is made.

## Artifact digests

- Bundle SHA-256: `86a3a7371b7da960d5c8a246fa0c433dc3a6e32f5cb8aff7435a7638b6f1510d`.
- Full-suite receipt SHA-256: `4843e9c6b80206adac633537abdee3cc8ebb33f85acaf58566b0e719fedca76b`.
- [repair-evidence/SHA256SUMS](repair-evidence/SHA256SUMS): 278 evidence files; inventory SHA-256 `bcd39784b0cbab11b9d7e798d95ffcdd6729985816134ceb03e4d205c2829faa`.

This report was written after the required checks completed. The candidate and verified bundle are left unpushed for independent recheck. No active plan, acceptance state or ledger was closed or altered.
