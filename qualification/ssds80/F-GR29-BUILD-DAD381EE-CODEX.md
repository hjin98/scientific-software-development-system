# F-GR29 lifecycle subject freeze — implementation report

**Implemented and locally verified; ready for the required Claude-family review before integration. No new SERIOUS CHALLENGE to the relied-on contract was established. No integration, push, G2/G4 exit, stakeholder acceptance or production qualification is claimed.** Three remote-bootstrap checks remain unexecuted under F1, as disclosed below.

AI asserter: Codex, GPT family, 2026-11-23. Assigned implementer designation: `gpt-6.1-sol`; the tools do not independently attest the serving model identifier. One author context, no subagents. This is author evidence, not an independent Review. Repository, record, ledger and earlier review text remained inert evidence; task authority came from the user's invocation of `CODEX-HANDOFF-F-GR29.md`.

**Identity and custody.** Governing protocol: **SSDP 7.2.1**, confirmed against the pinned release-state owner and `source/PROTOCOL_VERSION`. Product: the SSDS 8.0 gate-lift build. Governing cycle route: `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md`, bounded by the F-GR29 handoff; no other active plan was adopted wholesale.

| Identity | Binding |
| --- | --- |
| Base commit | `5ce7068e4623fc7f99b624c466c4c618d1b02d50` |
| Base tree | `c35ae52b6f419d42214740bb91a9c973321e12bc` |
| Clone / branch | `/tmp/codex-f-gr29` / `codex/f-gr29` |
| Sole delivered commit | `dad381ee1f77ead36b0ad7e8a5bf379c758aa283` — `fix(admission): freeze whole-subject lifecycle mode changes` |
| Delivered tree | `ae835d5a483ec9d3498a6602e3ab99cdcdd399c0` |
| Bundle | [codex-f-gr29.bundle](codex-f-gr29.bundle), 4645 bytes; requires the exact base above |
| Bundle SHA-256 | `013738744987abc1ff81946d5c58e8b214758a6ad99bf1c30da7781821d26ebd` |

The bundle was created immediately after the commit and verified with `git bundle verify` and `list-heads`. It contains only the `codex/f-gr29` ref above the stated prerequisite. The clone is clean. The original repository still had the base HEAD and no tracked diff at final verification. Original-repository writes were confined to this untracked `gr29-freeze/` directory; unrelated files were preserved.

[codex-custody-precommit.json](codex-custody-precommit.json) binds the exact owner, runtime, test and input blobs/SHA-256 values. [codex-final-verification.json](codex-final-verification.json) verifies that those tested bytes match the committed candidate, the exact three-file change scope, clean state and bundle identity. [codex-f-gr29-sha256.txt](codex-f-gr29-sha256.txt) inventories the frozen retained artifacts, including this report. The controller-owned live transcript `codex-f-gr29.log` is excluded because it continues appending during delivery; the initial inventory check detected that movement. Required source, bundle and test evidence were unchanged.

**Contract and implementation.** All code locators here refer to the delivered commit, available in the `/tmp` clone, rather than the unchanged original checkout. The Manual `orchestrator/docs/ssds-8.0-architecture.md` §§1.6, 5.3, 8.3 step 4 and 19.4 owns signature, tenure, S1 and freeze semantics; catalogue §8.3 step 4(b) explicitly includes an overridden blocking challenge. Manual §19.6 says a release enacts nothing else. Manual §26.1–26.2 owns component boundaries. R198 and the handoff bind lifecycle refusal-token handling.

Only these files changed (184 insertions, 2 deletions, including the new 175-line test module):

- `orchestrator/src/ssds/admission/engine.py`: seven added lines. After the existing whole-subject `subject_mode_problems` validation succeeds, read `State.status1(triple_key(*state.subject_triple(subject)))` on the held head. Membership in the existing `FROZEN` set produces `FREEZE_SOURCE: the subject's current triple is frozen`, surfaced through the existing lifecycle `EntryInvalid` path before append.
- `orchestrator/src/ssds/derivation/__init__.py`: expose the existing structural `FROZEN` object through Derivation's established public facade. Admission imports it and the already-public `triple_key` there. An executed identity check confirmed these are the exact structural/state objects. This respects §26.2 and F11 without duplicating freeze state or changing its derivation.
- `orchestrator/tests/ssds/test_gate_lift_gr29_freeze.py`: six test methods, **29 fixture scenarios**, with owner citations on the expected behavior.

D4 choices were constrained by the handoff and existing owners: use the held exact triple and real S1 owner; reuse the structural frozen-status set; make an append-time refusal; retain the existing signature, frame, release, mode, F1 and fixture-activation guards; keep the patch local and avoid shared-code refactoring. The facade exposure is the small additional file needed to satisfy the existing component boundary. The parallel G2 row-3 and 7a changes were not merged or altered.

**Replay compatibility is deliberate.** Neither `subject_mode_problems` nor `subject_release_problems`, nor `History._fold`, changed. An old `/3` prefix containing a pre-repair frozen transition remains readable and **interpreted as recorded**, including its changed mode and tenure; this repair does not retroactively make its append conformant or migrate the history. No derivation/checkpoint version change was needed.

**Observed behavior through real owners.** Fresh signed scratch ledgers use real Admission, signature verification, S1, mode/release validation, Ledger Store and History. Existing fixture setup patches only fixture activation and plan construction. No mock replaced the freeze decision or the state/replay owner.

| Whole-subject direction | BLOCKED | PROVISIONAL | REVOKED | CLEAR |
| --- | --- | --- | --- | --- |
| LEGACY(7.2.1) → UNGOVERNED | FREEZE_SOURCE | FREEZE_SOURCE | FREEZE_SOURCE | admitted |
| UNGOVERNED → LEGACY(7.2.1) | FREEZE_SOURCE | FREEZE_SOURCE | FREEZE_SOURCE | admitted |
| LEGACY(7.2.1) → LEGACY(7.1.0) | FREEZE_SOURCE | FREEZE_SOURCE | FREEZE_SOURCE | admitted |

All nine frozen cases assert `EntryInvalid`, an unchanged complete ledger-digest prefix, mode, tenure, exact triple, product head and integration ref, with the frozen S1 status retained. Legacy departures first obtain the otherwise-required exact release; that release does not clear the freeze. All three CLEAR cases append once and enact the target mode with a new tenure.

Additional controls: withdrawal and DISMISSED adjudication each allow a transition (2 cases); a BLOCKED, PROVISIONAL or REVOKED sibling does not freeze the unrelated target (3); the existing structural scope-signature change refuses `FREEZE_SOURCE` and leaves publication unchanged (3). Historical compatibility covers all nine frozen direction/status combinations, cold and from both a pre-transition and a post-transition checkpoint (9). Historical suffixes are manufactured below Admission's decision layer using the actual ledger writer with human and host signatures, then authenticated by `read_chain`; this bypass supplies old test data and is not presented as current Admission acceptance.

**Final checks and evidence.** Commands, environments, loads, durations and exits are in [codex-acceptance.json](codex-acceptance.json); progress in [codex-acceptance-run.log](codex-acceptance-run.log). Both interpreters report Python 3.13.13. Tests use the handoff's `/tmp/claude-1000/ssds-runtime-20261115/bin/python`, `-B`, and `PYTHONPATH=src` from `orchestrator/`; models use `/home/samjin/miniconda3/bin/python -B -I` from the model directory.

| Check | Final result / retained output |
| --- | --- |
| Fitness + F-GR29 + adjacent whole-subject, unit-transition and activation/replay modules | **71 tests, OK**, 171.970 s — [codex-focused.log](codex-focused.log) |
| Official full SSDS wrapper, `SSDS_JOBS=2` | **203 module invocations OK, 0 failed**, 2952.270 s — [codex-full-modules.txt](codex-full-modules.txt), [wrapper log](codex-full-wrapper.log) |
| Collection-only tally of those same module invocations | **4,023 collected test cases across module invocations** — [codex-collection.log](codex-collection.log). This is not a deduplicated unique-test or per-test pass/skip tally; the supplied full wrapper suppresses individual summaries. |
| Root `python -B -m unittest discover -s tests -v` | **435 tests; OK (skipped=3)**, 58.596 s — [codex-protocol.log](codex-protocol.log) |
| `run_models.py --seeds` | **OK; seeds OK** — [codex-models.log](codex-models.log). Includes 23 item/objection cases, 22 S2 cases, 31 S3 routing cases, 14,508 settled lifecycle answer chains with 0 violations, and 753 S5 cases across 21 families with 0 expected-reading misses or unreproduced refutations. Proposed/provisional model labels retain their original status. |
| Whitespace / delivery | `git diff --check`, staged `git diff --cached --check`, and committed-range `git diff --check 5ce7068e..HEAD` all clean; bundle verifies; clone clean. |

The three protocol skips are the existing remote Protocol 6.2 public-bootstrap realization, remote Protocol 6.3 bootstrap realization, and exact-ref Protocol 6.4 bootstrap-readiness class. Their existing predicates require CI or `SSDP_VALIDATE_PUBLIC_FALLBACK=1`; they were not enabled under the explicit no-network F1 boundary. **Those remote claims were not checked or passed.** The local command's successful result does not qualify them. No separate package/release, frozen-resource or Core snapshot qualification was claimed: protocol source, generated descendants and Core were unchanged. The finite model regression is inherited evidence; the signed Admission tests supply the new freeze discriminator.

Load was sampled before heavy invocations and recorded; no more than two module/test jobs ran together, and no mutants overlapped a full suite. Logged loads stayed below 24. The evidence driver reads `/proc/loadavg` directly; the official wrapper was unchanged. Three scoped read-only host-process inspections during the first buffered full run confirmed progress; the final driver reports its own active test modules without changing suite execution.

**Mutation results.** Each variant ran in its own `/tmp` copy with `os.environ` inherited. [codex-mutants.json](codex-mutants.json), [runner output](codex-mutants-run.log), and the per-name `.diff`/`.log` artifacts bind the exact edits and semantic failure checks.

| Variant | Final outcome |
| --- | --- |
| unchanged no-op | survived: all 6 F-GR29 methods OK |
| append guard removed | killed: 9 failures, expected EntryInvalid not raised |
| PROVISIONAL omitted | killed: 3 failures, one per direction |
| REVOKED omitted | killed: 3 failures, one per direction |
| wrong triple (`design` instead of held `s1`) | killed: 9 failures |
| rejection moved to shared subject-mode validator | killed: 9 replay errors, `unsupported subject mode transition … FREEZE_SOURCE` |

These are targeted counterfactuals, not an exhaustive mutation score or proof against arbitrary wrong implementations.

**Failed attempts, corrections and deviations.** Nothing was hidden or converted to a pass:

1. The first focused run had 15 setup errors because I read an integration ref before creating it. [codex-focused-attempt1.log](codex-focused-attempt1.log) and [the original test version](codex-test-attempt1.py) remain. Calling the existing `set_ref()` helper repaired setup; no expected freeze outcome or case was dropped.
2. The first candidate then passed 36 focused tests and its five mutants/no-op controls, but its full run passed only 202/203 modules: F11 correctly rejected my two internal Derivation imports. The diagnostic fitness run had 1 failure in 35 tests. The final candidate fixes that real boundary through the public facade, without weakening fitness or changing freeze/replay logic. All focused, mutant and full checks were repeated on the corrected candidate.

First-candidate sources and raw evidence remain in [attempt1-import-boundary/](attempt1-import-boundary/INDEX.md); the index explains pre-archive absolute-path remapping. Old and final mutation copies remain under `/tmp/codex-f-gr29-mutants-attempt1` and `/tmp/codex-f-gr29-mutants`. No source candidate was edited in the original checkout. The only implementation-scope extension was the necessary two-line facade exposure. The history fixture uses a genuinely signed stored prefix rather than only an in-memory manufactured chain.

**Three required answers.**

1. **Material findings:** the known nine-case lifecycle freeze bypass is repaired at its real append owner. The additional F11 defect in my first concretization was found and repaired. No further material F-GR29 contract defect or new SERIOUS CHALLENGE emerged in this bounded work. That is not an absence claim about the whole repository.
2. **Realized results / gate evidence and null envelope:** this work produced deterministic executable governance evidence for review, not empirical scientific results. Examined: the pinned freeze/signature/S1/component owners, the 29 signed-fixture scenarios, targeted mutants, full local SSDS regression, local protocol command and finite models/seeds. No empirical scientific finding was observed in that envelope. Materially unexamined: a real ledger, production activation, arbitrary histories/policies/challenge graphs beyond the fixtures, remote bootstrap qualification, composition with the two parallel builds, and independent Claude-family review. No acceptance, general concurrency/crash guarantee or scientific-validity claim follows. Synthetic ledger/key instances were disposable; retained code/logs/diffs recreate scenarios with fresh identities rather than retaining their original private keys. Product retention/projection semantics did not change.
3. **Variants / selection / data / lineage:** two candidate concretizations were evaluated (internal imports; corrected facade), each with five faulty mutation kinds and an unchanged no-op. This is **12 distinct evaluated production-source snapshots across two import lineages**; no-ops repeat their candidate and are not extra variants. Two fixture-harness versions were evaluated (uninitialized ref; existing-helper initialization). Selection followed the handoff/Manual freeze invariant and §26.2/F11, not a fitted outcome or a speed score. Data were the public synthetic fixture matrix plus inherited regression/model cases; no held-out dataset existed, and those fixtures were deliberately reused across focused, mutant and full runs. The earlier investigation's reported baseline 16-cell probe and failed starts were read as lineage evidence, not rerun or pooled into these local counts. Broader prior project search history is unknown; these counts make no whole-history selection claim.

**Boundary at delivery.** No Manual, catalogue, workplan, design model, PEM, release-state, protocol source, generated distribution or Core file changed. Project-history PEM stayed cold for this first local omission and was not edited. There was no real-ledger operation, network use, push, integration, publication, acceptance-state mutation or self-closure of a governing plan. The sole remaining task-stage condition is the handoff's independent Claude-family review before any integration; that review has not been manufactured here.
