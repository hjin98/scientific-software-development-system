<!-- Verbatim record, saved by Claude for plan revision 234, from scratch-l9-2026-11-20/7b0-slice2/CODEX-2B-B4-LOSS.md (trailing whitespace stripped). -->
# Slice 2b: bounded final loss-display recheck

**(1) PASS.** At the candidate below, the code implements proposed detailing §12.5 exactly. The rule is precise and the smallest adequate change for the demonstrated loss-record obstruction: omit only the public-key text at the named human-trust-root path, retaining its fingerprint, all other fields and the source-record route. It does not recursively rewrite other identity-shaped objects or weaken the detector.

**(2) PASS, conditional on stakeholder acceptance of §12.5.** B4-FINAL-SCAN is technically closed under that explicit condition. This review has not observed or established that acceptance. Until the actual owner accepts this delta, the previously accepted exact-record contract remains the baseline and unconditional authority closure is unavailable. Neither answer grants whole-slice, G2, integration or production acceptance.

No new Serious Challenge or implementation blocker was found in this bounded recheck. Existing SC-7B0S2-W1 remains unresolved by this report.

## Binding and evidence boundary

Governing SSDP: **7.2.1**. Asserter/reviewer: **Codex, GPT-family AI, engaged as gpt-6.1-sol**; runtime suffix is not independently attested. Claude authored the candidate. The primary coordinating agent launched this gpt-6.1-sol reviewer, prepared the isolated clone and will copy the final report; the primary performed file/delivery verification, not an independent second product review. Common authorities, author fixtures, prior GPT-family review framing, Git and Python limit independence; no blindness is claimed. No further agents were launched by this reviewer.

- Candidate: `355356dddaf65353e78cf70a596104a545b5bdc4`, branch `claude/2b-build`, local non-hardlinked clone `/tmp/codex-2bloss`.
- Proposed §12.5: `86881a3df5dd533e603b0bbd19cb587ed6dc22cf:workplans/active/SSDS-8.0-G2-7B0-SLICE2-DETAILING-DRAFT.md`, blob `61714f9f89dd58fd81e13d48422d4942075bac21`. Read from that exact commit; it is not assumed present in candidate HEAD.
- Prior representation baseline inspected: `4151a86e93007a5d8dba563bb84b776192707501`. Merged G07 tests: `ce6440eb5cafc6d29cd61efc8de38af388245a1d`, verified ancestor of candidate.
- Current `gate_core.py` blob: `8f97ead2e97764776c86d9d066ec5f1c94eaeee8`; `admission/checks.py`: `d6c10fea69a8ba875447de1572a884b876822c72`.
- Root release state resolves accepted/public protocol source `aaeaf8b6b2121b9fb8aba31917c8265649c43954`, recovery `efdd1b59a7592b1cecef0a0013c35b54a7a6315d`. Loaded repository role/kernel/architecture/workflow/testing/Python/security owners have no diff from that public source. External software-design skill is also 7.2.1. PEM stayed cold for this narrow local recheck; no historical memory claim supplies a verdict.

Owner evidence read includes C1 addendum §4(4), stakeholder SD-285/286, slice-2 detailing §8 and proposed §12.5, the prior final/G07 reports, and current projection/tests. SD-285 rejects a detector identity exemption and preserves required semantic rows; §12.5 explicitly proposes the narrow exception to that representation contract rather than claiming it already accepted.

## Why the repair passes

`derivation/gate_core.py::_shown` first selects `kind == LEDGER_LOSS`, then copies just the ancestors of `fields.controls.trust_roots.human_keys[]`, removing only each entry's `public_key` member. The source record is not mutated. Its two call sites are the `record` members in `adverse_and_states` and `disclosures`, only for source-complete `/1`; preview selects the identity function. There is no final recursive rewrite. Other row types cannot select a loss record as a counting TASK_RESULT or earlier GATE_DECISION/ACCEPTANCE. The source metadata and source-record identity remain unchanged, and the cache is `/28`.

The shared detector is byte-identical to the inspected pre-exemption baseline `d4e37f0b4c30dd70632038b01d7ebad75f0bff73`. Its arbitrary-object behavior therefore has not acquired the prior global key-token exemption. No new scanner or preview exception was found. The signed D1 and D2 loss tests verify exact projected loss records in both relevant sections, missing native-assessment refusal for fresh ACCEPT, stale-showing refusal, and admitted fresh REJECT. Removing only `_shown` in memory restores `SECRET_DETECTED` in both domains. A synthetic structural assertion also confirms preservation of other `public_key` members, nested data, non-loss records and the input object. This assertion is a scope check, not a substitute for the signed tests.

Omitting the redundant key text while retaining the fingerprint and resolvable record is adequate for this declared display purpose. Omitting a broader object would hide governed facts; changing the detector would exceed its owner boundary. This judgment does not promise that arbitrary comments, witness locators or other retained strings always scan clean. Their ordinary security refusals remain applicable.

## (3) What still blocks slice 2b

The merged G07 contrasts remove the previously named missing native-assessment test work; this review does not rerun or expand that entire matrix. Its inherited receipt remains the exact prior report's 22-test run, including its Q-only stale-basis/two-result and co-submission authentication limits. Current signed D1/D2 loss cells were rerun here.

**Whole-slice closure still needs the actual §12.5 acceptance and exact-assembly required qualification receipts.** Specifically:

- **G14 loss-core replay is needed now**, because the repair changes signed core bytes and derivation cache identity. Smallest adequate added trajectory: one real signed loss and fresh retained `/28` showing/decision using the repaired projection; cold and checkpoint reconstruction compare exact core bytes, loss/source history, run, term, answered/discharge, veto and qualified inspector. Preserve the actual retained loss record and fingerprint route. Include an old pending `/27` showing refused on reconstruction and an already-admitted historical core preserving bytes/meaning; the existing patched-version test alone is not an authentic cross-version loss-core receipt. D1 and D2 signed loss behavior is already separately observed; shared replay machinery need not acquire a duplicate full campaign without a discriminator. I did not execute this additional history here.
- **G15's declared full route matrix is needed for slice-2 closure**, although this local projection repair does not itself change F1. The inspected test exercises fixture Q/REJECT, and the neighboring production composition test exercises prepared Q. Those do not establish every declared cell. Smallest adequate completion is a table-driven boundary test over production/default composition and fixture composition with F1 imposed: Q, U, REJECT and TASK_RESULT, plus mixed, lifecycle and candidate routes that actually reach their respective entrypoints. Assert rejection before validation/salvage/append and unchanged ledger/ref/mode/publisher. Supply any already-existing exact-assembly receipts instead of rerunning equivalent coverage. I did not run or implement this matrix.
- The mandated assembled regression/fitness/applicable Core/frozen/package evidence remains the named build owner's responsibility. I did not inspect or certify Claude's full-suite results at this candidate. This is an evidence limit, not a reported test failure or proof no receipt exists. Other inherited A/G/N receipts retain their original scopes; no whole-matrix PASS follows from this recheck.

**Owned elsewhere or waiting is not resolved:** B3/SC-LG-1 remains the stakeholder's LEGACY/item-gate authority question; SC-7B0S2-W1/A18 remains the stakeholder's coverage-refresh question with affected positives failing closed; S42-ADOPTION/A07's distinct-stakeholder leg is L9h under SD-288; the eleven consumer hand-backs belong to slice 3; R117 retention/availability and production-scale qualification remain with L10. I agree these need not become new implementation work in this bounded B4 repair. They must stay visible on any broader acceptance claim; a question asked is not an accepted scope disposition, and fail-closed is not a missing positive receipt. In particular, B3 still prevents an unqualified whole-slice claim unless its real owner resolves it or explicitly accepts the narrower scope.

## Executions and omissions

One focused runtime process at a time, from `/tmp/codex-2bloss/orchestrator`, with `PYTHONPATH=src` and `/tmp/claude-1000/ssds-runtime-20261115/bin/python -B`. No test file or implementation was modified.

1. `-m unittest -v tests.ssds.test_gate_slice2b_repair.Native.test_g07_loss_withheld_assessment tests.ssds.test_gate_slice2b_repair.NativeD2.test_g07_loss_withheld_assessment`: **2 tests OK, 31.921 s**.
2. Stdin synthetic `_shown` exact-scope assertion: **1 test passed** in a 3-test harness run whose other two tests errored before their bodies because the inherited-test suppression helper replaced the mixin test with `None`. The synthetic test deep-copied a loss with public_key members at unrelated/nested paths, deleted only the expected human-key member, compared exact output/input, and checked a non-loss control.
3. Corrected stdin counterfactual: **2 tests OK, 19.797 s**. Exact executable body below, using the same environment/interpreter with `-`:

```python
import unittest, importlib
from unittest.mock import patch
from ssds.interface.operations import Refused
a = importlib.import_module('ssds.derivation.gate_core')
from tests.ssds.test_gate_slice2b_repair import Native, NativeD2
class D1(Native):
    def test_counterfactual(self):
        with patch.object(a, '_shown', side_effect=lambda r: r):
            with self.assertRaisesRegex(Refused, 'SECRET_DETECTED'):
                Native.test_g07_loss_withheld_assessment(self)
class D2(D1):
    DOMAIN = 'D2'
suite = unittest.TestSuite([D1('test_counterfactual'), D2('test_counterfactual')])
r = unittest.TextTestRunner(verbosity=2).run(suite)
raise SystemExit(not r.wasSuccessful())
```

An earlier stdin attempt stopped at import with `ModuleNotFoundError: ssds.interface.prepare`; corrected to `ssds.interface.operations`. These are two harness mistakes, not candidate failures. The failed discovery run was 3 tests in 4.996 s: one pass, two errors. Total successful technical assertions: the two candidate signed tests, one synthetic test and two counterfactual tests; do not count the failed run as clean qualification.

Static commands included `git rev-parse HEAD`, `git merge-base --is-ancestor ce6440eb HEAD` (success), `git diff d4e37f0b..HEAD -- orchestrator/src/ssds/admission/checks.py` (empty), `git diff 4151a86e..HEAD -- orchestrator/src/ssds/derivation/gate_core.py`, source parity comparison to the accepted public source, and `git diff --check` (clean). One initial `git show` guessed a detailing filename without `-DRAFT` and failed; the corrected exact owner path above was then loaded.

Not examined/executed: full suites, complete inherited subcell matrix, additional G14/G15 histories above, natural historical signed loss-core migration, comprehensive frozen-system runtime replay, production ledgers, concurrency/crash/recovery, scale, all possible lifecycle payloads, policy adoption, L9h/slice-3/L10 consumers or scientific validity. No network, ledger CLI, install, commit or push ran. Tests used isolated temporary signed fixtures only. Only this authorized report was written in the clone; original checkout was not modified by this reviewer.

## Three required answers

1. **Material findings, including tools:** the narrow repair conforms to proposed §12.5 and closes B4-FINAL-SCAN conditional on its actual stakeholder acceptance. No new material defect or empirical scientific finding was identified. Remaining authority/evidence blockers and all harness failures are reported above. No further agents were launched by this reviewer.
2. **Realized results / gate evidence and null envelope:** yes, this work ran/reviewed technical fixture results and prepares bounded engineering gate evidence. Examined: selected exact authority/representation contracts, changed projection/call sites/cache, detector parity, signed D1/D2 loss/native-refusal/REJECT paths, synthetic preservation and counterfactual preparation failure, and the prior G07/remaining-coverage inventory. Materiality basis: unauthorized or unavailable gate outcomes, altered required facts, detector weakening and false qualification/acceptance claims. Materially unexamined areas are explicitly listed above. No scientific dataset/model or empirical interpretation was evaluated, and no accepted D1/D2 scientific claim was used for a consequential judgment; no tension search against scientific authority was triggered. No product retention/projection change was made by this reviewer. This report retains AI assertions and fixture observations, not stakeholder acceptance.
3. **Variants and lineage:** yes. One unchanged product revision was executed, with its ordinary projection and one in-memory identity-projection counterfactual; the latter is a deliberately disabled rule, not a repair selected for delivery. Static comparisons inspected the earlier recursive representation at `4151a86e` and scanner baseline `d4e37f0b`; they were not executed. There were three successive stdin harness forms: import failure; corrected import plus exact-scope assertion but invalid inherited-test suppression; corrected two-domain counterfactual. The existing signed-test invocation was separate. Selection criterion was discrimination of exact rule scope and whether removing only that rule restores the original obstruction. Synthetic author fixtures were reused after harness failures; no held-out data or held-out validation exists. Product lineage includes the prior `4151a86e` representation, merged tests `ce6440eb`, and current `355356dd` repair; no product modification followed these observations. Earlier author/reviewer search history is partially known through reports and not reconstructed; these local counts are not the whole campaign count. No delegated trials were double-counted.

Revisit on a material candidate/contract change, actual stakeholder disposition, or newly supplied discriminating replay/boundary evidence. This report supersedes only the bounded prior B4 representation NO-PASS under the explicit §12.5 acceptance condition.
