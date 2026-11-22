# Bounded recheck of the L9c repair `229cc773`

Governing SSDP 7.2.1. Claude (Anthropic family), the same-family reviewer of `88967448`
([check](L9C-BUILD-CHECK-88967448-CLAUDE.md)), rechecking the answer on branch `claude/l9c-build`.
- **Scope:** the delta `88967448..229cc773` (6 files) and its siblings only.
- **Clone:** not edited. It is at `229cc773` with a clean status. Mutants and probes ran in copies under
  `/tmp/claude-1000/rv/`.
- **Limits:** no real ledger, no network.

**Verdict: PASS.** B1 is closed. Each repair is correct, and each test the repair added kills the mutant it targets.
The repair introduces no new defect. There is no SERIOUS CHALLENGE and no blocker. Two minor notes follow.

## The items

- **B1 closed.**
  - The fix: `derivation/workflow.py:1882` now reads `discharge(review) in (DISCHARGED, DISCHARGED_PROVISIONAL)`.
    That is the integration's own criterion (`review_codes`, `admission/engine.py:2438`). So a `REFUSED`
    `REVIEW(X)` carries the uncertainty, as L9c-R6 and SD-227's fail-closed clause require.
  - The docstring now states the criterion and the `REFUSED` case.
  - The new test, `test_t8_a_refused_review_x_carries_the_uncertainty`, is my original probe built as a test: a
    human's `NO_PASS` of `X`, with `REFUSED` asserted as the premise. It expects `[found]` and the passing item-level
    review refused.
  - S1 (B1 reversed to `!= OPEN`) is **killed** by that test.
- **N1 closed.** T3 now submits adverse (`NO_PASS`) reviews through the real Admission with four perturbations:
  `of`, a `changes` element, `at` set to genesis (an entry no part integrated), and an unknown `at`. Each must be
  refused `REF_TARGET` and not salvaged.
  - The expected values follow L9c-R2 and §8.3 step 2: the target derived at `at` is either `None` or unequal.
  - S2 (adverse ignores `changes`) is **killed** by "adverse changes".
  - S5 (adverse ignores `of`) is **killed** by "adverse of".
- **N2 closed.** `test_t8_c_reliance_is_read_in_the_integrating_state`:
  - `X`'s recorded review is revoked after integration, by a blocking challenge upheld by a second, non-authoring
    human (§5.3);
  - the premises are asserted: the review is `REVOKED`, `REVIEW(X)` is not discharged at the head, and it is
    `DISCHARGED` at `e.integrated - 1`;
  - the expected carried set is `[]`.

  S3 (discharge read at the head) is **killed** by it.
- **N3 closed.** `_own_units` sets `listed = None` for `ITEM` (`judgment.py:522-523`), with a comment naming
  L9c-R3. The change is behaviour-neutral, since schema 1 forbids `units` on an integrated target.
- **N4 closed as asserted, but weak (note RN1).** T12 derives the real-ledger composition's chain and asserts that
  no item-level `REVIEW` obligation is derived.
- **N5 closed.**
  - `test_gate_lift_f_s24b.tearDownModule` clears `ITEM_SCOPES` after stopping the seam.
  - `test_judgment`'s RR-1 case registers `addCleanup(ITEM_SCOPES.clear)` per subtest iteration. That runs at test
    end, which is enough because each iteration sets its key before reading.
- **N6 and N7** are recorded and unchanged, as the commit message says. That is right: neither was a build change.

## Notes

- **RN1 (T12's new assertion cannot fail on its fixture).**
  - I probed it in a copy: the fixture home behind `l3b.Served` has **0 plan items** and 0 integrations. So "no
    item-level `REVIEW` obligation" holds because there is no item at all, not because no part can integrate.
  - L9c-R5's argument (F1 refuses every `TASK_RESULT`, so no part integrates) is therefore still argued by
    construction, not exercised.
  - Making the check bite needs a partitioned plan item on the real-ledger composition. That is beyond a bounded
    repair, and the draft's T12 did not demand one. Record it at L10 beside F1 rather than build it now.
- **RN2 (no `DISCHARGED_PROVISIONAL` case).**
  - S7 narrows the criterion to `DISCHARGED` only, and it **survived**. No test integrates a part whose `REVIEW(X)`
    is provisionally discharged. That needs a policy or override permitting provisional `REVIEW`, which
    `provisional_scope` allows.
  - S7's direction is fail-closed (it carries more). The repaired line matches the integration's criterion
    literally. So this is a coverage gap, not a defect.
- **Cosmetic.** `test_gate_lift_l9c.py:28-29` adds `from ssds.derivation import Workflow, derive` and
  `from ssds.ledger.read import read_chain` ahead of the existing `from ssds.derivation import transformation_of`.
  That leaves two imports from the same module, out of order. No acceptance check reads import order.

## Nothing new introduced

- The source changes are the two lines and docstrings above.
- `uncertain_part(refused=True)` builds the adverse review without `part_review`. `self.part_verdict` is set only on
  the passing path, and only `test_t8_c` reads it, after `recorded=True`.
- `git diff --check 88967448..229cc773` is clean. The lines over 120 characters in `workflow.py` predate the delta,
  and the repository enforces no line-length rule.

## Executed evidence

- **Full SSDS suite on the clone at `229cc773`** (`run-full.sh`): 199 files, 0 failing
  (`/tmp/claude-1000/rv/full-recheck.txt`). This agrees with the author's `full-l9c-2.txt`.
- **Reviewer mutants on `229cc773`** (`/tmp/claude-1000/rv/mut2/`). Each was applied alone to a fresh copy and run
  against `test_gate_lift_l9c`, `test_gate_lift_l9c_derivation`, `test_gate_lift_l2e`, `test_phase_f_step6c` and
  `test_gate_lift_l9b`.

  | Mutant | What it changes | Outcome |
  |---|---|---|
  | S0 | no-op | survived (as it should) |
  | S1 | B1 reversed | killed by T8 refused |
  | S2 | adverse ignores `changes` | killed by T3 adverse changes |
  | S3 | discharge read at the head | killed by T8-c |
  | S5 | adverse ignores `of` | killed by T3 adverse of |
  | S7 | `DISCHARGED` only | survived (RN2) |
- **Probe** (in a copy): T12's fixture has 0 plan items and 0 integrations (RN1).
- **Reused:** the author's rerun of the 11 derivation mutants on the repair. I checked that their updated strings
  for M2 and M5 name the repaired lines, so the rerun applies.
- **Not rerun:** the Core and protocol suites and `run_models`. The delta touches only `orchestrator/src/ssds`
  derivation and its tests. Core ran 363 tests at `88967448`, with one error, in `test_installed_product`, which
  needs pypi.org and was not reachable without network; the delta does not change that module.

## Closing questions

- **"Report your material findings, including from any tools or agents you launched, or state that you have none."**
  None material: B1 is closed, and N1-N5 are closed. The minor notes are RN1 (T12's new assertion cannot fail on a
  fixture with no plan items) and RN2 (no provisional-discharge case, mutant S7 survives, fail-closed direction). No
  agents were launched.
- **"Did your work, including any tools or agents you launched, produce, run or review realized results or prepare
  gate evidence? Did it evaluate more than one analysis, pipeline, model or parameter variant?"** No realized
  scientific results, and no gate evidence: the suite, the mutants and the probe are software qualification evidence
  for this recheck only. No analysis, pipeline, model or parameter variants were evaluated. The mutants are
  code-fault variants for test adequacy only.
