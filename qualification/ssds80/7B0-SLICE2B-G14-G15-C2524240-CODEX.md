<!-- Verbatim record, saved by Claude for plan revision 234, from scratch-l9-2026-11-20/7b0-slice2/CODEX-2B-G14-G15.md (trailing whitespace stripped). -->
# Slice 2b G14/G15: bounded test completion

**PASS for the bounded tests below. No new product defect or Serious Challenge found; no product repair made.** This receipt supplies the requested loss replay and F1 route matrix. It does not establish whole-slice/G2 acceptance, stakeholder acceptance of proposed detailing §12.5, or production qualification. The authority/evidence limits in `CODEX-2B-B4-LOSS.md` remain outside this task; they were not adjudicated here.

## Binding and delivery

- Governing SSDP: **7.2.1**. Scope: `CODEX-HANDOFF-2B-G14-G15.md` and its imported G14/G15 requirements from `CODEX-2B-B4-LOSS.md` part 3.
- Base: `355356dddaf65353e78cf70a596104a545b5bdc4`, local `claude/2b-build`.
- Isolated, non-hardlinked local clone: `/tmp/codex-2bg14`; branch `codex/2b-g14-g15`.
- Delivered commit: **`c2524240728fbac88f535759350201d9e965ba1a`**. Author and committer: `hjin98 <86921078+hjin98@users.noreply.github.com>` as requested.
- Only committed change: `orchestrator/tests/ssds/test_gate_slice2b_g14_g15.py` (148 added lines, two test methods). SHA-256: `235620c4f9add1a866a6fb8cb4f35cd1dc696de8b24a332cc33dcaae16d4585b`.
- Bundle: `scratch-l9-2026-11-20/7b0-slice2/codex-2b-g14-g15.bundle`; SHA-256 `4ec002762172084ca4f9219bf49fc63a54a4e4497a89ac611a9ca2598fc7fb8f`. Created immediately after the sole commit, using `355356dd..codex/2b-g14-g15`. `git bundle verify` passed in the original repository; advertised branch tip and required base match the identities above.
- Asserter/implementer: Codex, GPT-family AI. Requested engagement/model tag: `gpt-6.1-sol`; this session identifies as GPT-6 and exposes no independently attested suffix. The requested commit trailer is preserved verbatim as supplied attribution, not independent model attestation. No agents were launched.

The root release-state file resolves accepted/public SSDP source to `aaeaf8b6b2121b9fb8aba31917c8265649c43954` and recovery to `efdd1b59a7592b1cecef0a0013c35b54a7a6315d`. The selected repository D4 role/kernel/specification/testing/workflow files have no diff from that public source. The software-implementation skill was used; project PEM stayed cold for this bounded first test completion. No historical memory result supplied a verdict.

## Cell table

Test aliases (both in `tests.ssds.test_gate_slice2b_g14_g15`):

- **L** = `LossReplay.test_g14_signed_loss_preserves_old_core_and_replays_fresh_core`.
- **B** = `F1Routes.test_g15_default_and_fixture_refuse_the_route_matrix_before_effects`.

| Cell | Test | Result on delivered test revision |
|---|---|---|
| G14 signed rollback/loss, fresh retained /28 REJECT | L | PASS: real signed lifecycle admission and signed decision; gate `(F, REFUSED)` |
| G14 loss projection and retained source | L | PASS: exact projected loss in both adverse/state and disclosure sections, omitting only human-key text; signed source retains key text, fingerprints and approval |
| G14 cold vs checkpoint before loss and at final head | L | PASS: exact retained old/new core bytes and all history/source/run/term/answer/discharge/veto/inspector readouts equal |
| G14 pending /27 | L | PASS: new submission refused `REF_OBJECT` after restoration of /28, before the later loss |
| G14 admitted /27 | L | PASS: unchanged core bytes; `(P, OPEN)` remains before loss and at its historical prefix; loss withholds its present support without rewriting history |
| G15 Q | B, `Q` | PASS in default and fixture-F1 compositions: `BoundaryRefused` mentioning F1 |
| G15 U | B, `U` | PASS in both compositions: same refusal |
| G15 REJECT | B, `REJECT` | PASS in both compositions: same refusal |
| G15 TASK_RESULT | B, `TASK_RESULT` | PASS in both compositions: same refusal; real task-issued signed request |
| G15 mixed | B, `mixed` | PASS in both compositions: human-signed FINDING followed by Q; no salvage |
| G15 candidate | B, `candidate` | PASS in both compositions: signed request names an existing product commit as candidate |
| G15 lifecycle smuggled through ordinary request | B, `lifecycle-in-request` | PASS in both compositions: F1 boundary refusal |
| G15 dedicated lifecycle entry | B, `lifecycle-entry` | PASS: production default refuses unenabled kind with `EntryInvalid`; opted-in fixture with F1 refuses with `BoundaryRefused` |

**B executes 16 subcells: eight routes × two compositions.** Default Admission is constructed through the unchanged real `Composition.admission()` with its actual boundary; the fixture is the existing admitted-head fixture with `engine.shadow_boundary` imposed. Ordinary requests enter `Admission.admit`; dedicated lifecycle calls enter `Admission.admit_lifecycle`. Every subcell asserts that validation, salvage eligibility, commit and low-level append guards were not called, and compares the complete readable chain entries/objects, all product and ledger refs, subject modes and publisher identities against the pre-call snapshot. Both compositions have no publisher. Production boundary logging in the isolated fixture's operator state is allowed; ledger immutability is the asserted contract.

Existing neighboring exact cells are named, not claimed as newly executed: `test_gate_slice2b.Admitted.test_g13_prepared_submitted_interrupted_and_retried` supplies the prepared-Q production entry leg; `Admitted.test_g14_replay_agrees_on_a_qualified_decision` supplies ordinary Q replay; `Repeatable.test_a09_five_classes_reclassification_and_conflict` supplies U/human-disposition replay. The new matrix strengthens the earlier direct Q/REJECT boundary test with the remaining routes and state/ordering assertions. This report's fresh receipt is only L/B.

## What the tests actually exercise

L uses the existing D1 native frame fixture and real prepared showings, human signatures, Admission, verified chain reader, derivation, frame/run/Support/Workflow owners, and Renderer. A real covering review allows a Q decision under the historical /27 configuration. Its display configuration is reconstructed from `8e4acdf43ba02e33421152ef2c9a81947b27226e`: version /27 and unmodified displayed records. Inspection of the exact `gate_core.py` diff established that this is the pre-/28 projection; the old projection is exercised before any loss. This is a bounded historical configuration inside the current build, not an execution of the entire historical software distribution.

After refusing another pending /27 showing under /28, the test appends a fixture report, rewinds only that fixture ledger ref by one entry, verifies `ROLLBACK`, and admits one genuinely signed loss. The new /28 REJECT retains the repaired loss projection. Replay compares records and retained objects, `queries.history`, complete missing-record source output, run and named-run identities, counting assessments, gate term, answer/discharge, eligible ACCEPT currentness, the distinct standing adverse-veto predicate, exclusions, qualified-head inspector output and qualified-gate rows. The retained loss is compared with the actual signed lifecycle record, including its approval. Checkpoints on both sides of the loss exercise folding through and resuming after the boundary. The real derivation/replay owner is not mocked.

B's downstream fail-fast guards deliberately stop validation/salvage/append if the real boundary leaks. They do not replace the boundary. U need not be coverage-admissible in this fixture: F1 must refuse before that validation. The lifecycle probe has intentionally unvalidated fields/signature; the production-default exception must identify the unenabled entry kind, and the opted-in fixture must identify F1, so later field/signature failure cannot masquerade as boundary success. These are refusal-order tests, not positive lifecycle/authentication receipts.

## Execution record

Every test invocation used one focused process at a time, from `/tmp/codex-2bg14/orchestrator`:

```sh
PYTHONPATH=src /tmp/claude-1000/ssds-runtime-20261115/bin/python -B -m unittest -v tests.ssds.test_gate_slice2b_g14_g15
```

| Run / successive test revision | Outcome | Time |
|---|---|---|
| 1, initial harness | 2 errors: absent `ledger` attribute in the admitted-head fixture; unsigned loss ID did not select signed lifecycle rows | 17.079 s |
| 2, corrected fixture path and signed loss identity | B passed; L errored because a loss also has a disclosure artifact row and the record-row selector was too broad | 20.171 s |
| 3, record-row selection and stronger replay assertions | B passed; L failed a wrong oracle that put REJECT among eligible passing ACCEPT decisions | 20.643 s |
| 4, final harness | **2 tests OK; all 16 B subcells passed** | **22.938 s** |

The run-3 oracle was corrected against `Support.passing`/`eligible_gate_decisions`, `Workflow.discharge` and `Judgment.stands_adverse`: the REJECT veto has a separate adverse route. The final test explicitly asserts that route and `(F, REFUSED)`; it does not remove the veto requirement. All earlier errors/failure were harness defects, not product defects. No product code was changed in response. No earlier failed invocation is counted as a clean qualification run.

Staged and committed `git diff --check` passed. The final diff against the pinned base contains only the new test file. The clone's final tracked/untracked status was clean after commit. The source checkout's existing work was preserved; only the requested report and bundle were delivered there. No network, push, ledger CLI or installation command ran; `~/.ssds` was not accessed. All signed ledger operations were test-fixture operations in temporary homes. No full suite ran.

## Findings, limits and required answers

1. **Material findings, including tools:** no new product defect, Serious Challenge or empirical scientific finding. The new evidence supports the bounded G14 trajectory and G15 route cells above. Four harness defects are disclosed in the execution record. No agents were launched, and there are no unreported delegated results. The actual owners remain Admission/composition, History/derivation, Support/Workflow/Judgment and Renderer; tests and this report add evidence, not authority.
2. **Realized results / gate evidence and null envelope:** yes, this work ran technical fixture results and prepares bounded engineering gate evidence. Examined: the pinned build, handoff/prior report, exact G14/G15 detailing rows, selected D4 concern owners, historical projection delta, signed D1 loss/old-Q/fresh-REJECT trajectory, its cold/two-checkpoint readouts, and 16 real Admission/composition boundary subcells. Materiality basis: lost/rewritten facts, changed historical meaning, false gate discharge/veto, F1 bypass, unintended publication/mutation and false completion claims. Materially unexamined: full assembled regression/fitness/Core/package/frozen-resource qualification, natural historical installation or migration, historical /27 checkpoint loading, D2 duplicate loss replay, every other lifecycle kind or payload combination, prepared U/REJECT UI submission legs, concurrency/crash/recovery/scale, production ledgers, all inherited A/G/N contrasts, and stakeholder/§12.5/B3/SC-7B0S2-W1/S42-adoption/slice-3/L10 decisions or receipts. No scientific dataset, numerical method or empirical interpretation was evaluated; no consequential accepted scientific D1/D2 judgment or scientific-authority tension search was made. No product retention/projection change was made. The test file and this report retain executable assertions and AI-reported run outcomes; generated keys and fixture ledgers are temporary and cleaned up by the existing fixtures, not delivered production evidence.
3. **Variants, selection and lineage:** yes. Four successive test-harness revisions were evaluated, each with the same two test methods, with repairs after observed results as listed above. One unchanged product revision (`355356dd`) was executed; there were no competing product repairs. L deliberately exercises two display/version configurations: the reconstructed /27 identity projection/version and the ordinary /28 implementation; /27 is historical input, not a proposed delivered product. Selection criterion was faithful discrimination of the handoff's named properties at their real owners; data were the same fixture families reused across revisions, regenerated with fresh keys/homes each run. There was no held-out dataset or held-out validation. Lineage is the named handoff and prior B4 report, inspected historical projection `8e4acdf4`, base `355356dd`, four local harness revisions, and final tests-only commit `c2524240`. Earlier author/reviewer campaign variants were not reconstructed; this local count is not a campaign-wide count. No delegated trials exist to double-count.

The wider acceptance limits remain with their real owners. Revisit this receipt if the product candidate, historical-display contract, replay owner or F1 entry routes materially change.
