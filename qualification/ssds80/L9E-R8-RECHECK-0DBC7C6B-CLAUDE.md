# Bounded recheck of `codex/l9e-r8` `0dbc7c6b` (repair of the NO-PASS on `236e64db`)

**Verdict: PASS.** B1 and B2 are closed. The exclusion is applied per submission, as my check conditioned, and no due
submission is dropped. N1 to N8 are dispositioned, and nothing new is blocking. There is no SERIOUS CHALLENGE.

## Scope and method

- **Who and under what.** Governing SSDP 7.2.1. Reviewer: a Claude-family subagent (Opus 5.5), the author of
  `check-236e64db.md`.
- **Scope:** `8ad1ba73..0dbc7c6b`, on the local branch `codex/l9e-r8`, two commits.
  - **`0b6e379c`** is `236e64db` cherry-picked; `git range-diff b4cf6171..236e64db 8ad1ba73..0b6e379c` reports them
    equal.
  - **`0dbc7c6b`** is the repair, saved as `recheck-0dbc7c6b/out/repair.diff`.
  - **Changed paths:** only `orchestrator/tests/ssds/test_gate_lift_l9e_reruns.py`. `git diff --check 8ad1ba73..0dbc7c6b`
    exits 0, and no production source changed.
- **Inputs read as data:** the branch and Codex's `CODEX-L9E-R8-REPAIR.md`.
- **Where the working files are:** under `scratch-l9-2026-11-20/l9e-r8/recheck-0dbc7c6b/` (untracked):
  - the scripts `setup.sh`, `run-all.sh`, `probe.py`, `analyze2.py`, `mutate.py` and my original
    `test_zz_r8_review_probe.py`;
  - the outputs in `out/`.
- **What I did not do:** commit anything or change any tracked file.

## Findings

**B1: closed.**
- **What was added:** `DriftReady.test_drift_rereview_then_integrates_through_the_pass`. It is the l9b drift history
  with the not-due probe omitted:
  - an R1 review recording `NO_ACCEPTED_PUBLICATION`;
  - the publish, after which the cause drifts to `UNPARSEABLE` (asserted);
  - a real `REVALIDATE(R1)` re-review that records the current cause;
  - an integrating request.
- **What it asserts:**
  - exactly one pass request;
  - `ACCEPT` with no reasons or refusals;
  - `s.integrated` names the producing task.
- **Expected-value owners cited:** S-28 #38 and #40's item branch.
- **Results:**
  - it passes in the module run;
  - my own independent probe (`test_zz_r8_review_probe.py`, unchanged from the first check) also passes on the
    repaired branch;
  - the seam-bypass and no-submission mutants both kill it.

**B2: closed.** These tests now assert their pass request count:
- `RouteOneReady`: exactly 1;
- `ContractReady`: exactly 1 for each first-request shape;
- `DriftReady`: exactly 1;
- `ReapplicationReady`: one more than the count just before the new enactment's submission, so an earlier pass cannot
  mask a bypass of the new one.

Rerunning my seam-bypass mutant (`:118`-equivalent, `RerunBuild.setUp` always calls `_ADMIT`):
- all six continuation outcomes fail (RouteOne, ContractReady ×2 subtests, ReapplicationReady ×2, DriftReady);
- so do both `ChainClass` tests and all ten guards: 18 failures in 17 tests (`out/mut-seam.log`);
- in the first check, four of these survived.

**Item 2: applied as conditioned.**
- **Exclusions are per submission.**
  - The ten `expectedFailure` markers are gone.
  - The ten stopped adapters are test-free `*Build` classes (`selected(..., [])`).
  - The module docstring lists each of the ten as an excluded Admission control, with its row and reason. It also names
    the due continuations, and says when the two diagnostics would rejoin R8.
- **Every negative submission in those histories is guarded.**
  - Each of the ten ordinary guards (`WITHHELD`, `stop_guard`) runs the unchanged original history on its builder.
  - At each intercepted submission:
    - the real pass runs first;
    - a withheld control must carry the declared kind (`review`, `conformance`, `ended` or `finished`) and add no pass
      request;
    - it must manufacture no Admission entry or journal `REQUEST` (`through_pass`'s existing checks);
    - only then does the original control reach Admission directly, so its original assertions still run.
  - The guard requires the exact count.
- **The counts match the originals.** My probe of the original modules gives the same 16 REJECT submissions:
  - CaseC 4 (2 per shape);
  - #16 2 (unmoved, then after absorption);
  - Reapplication 2 per form;
  - six others with 1 each.

  See `out/analysis.txt`, "declared vs rejects".
- **No due submission is dropped.** The due submissions in these histories are:
  - RouteOne 1, CaseC 2, UncertaintyDrift 1 and Reapplication 2 per form;
  - within the guards, each still goes through `through_pass`: one real pass, byte-equal to `integration_request` from
    the same `Issued`, `ACCEPT`, `PENDING`;
  - each also has a standalone continuation (RouteOneReady, ContractReady ×2, DriftReady, ReapplicationReady ×2).
- **The mutants discriminate.**
  - Ignore-due kills the seven `review` and `conformance` guards. The other three are the `ended` and `finished` kinds,
    which do not depend on the due gate.
  - I added a mutant that disables R7's step (iv) finishing (`nofinish`). It kills the `ended` guard (PrincipalReview),
    so that kind is discriminating too. The `finished` kind is structural: the old task is no longer open.
- **No selected test has a REJECT submission left in it,** according to the analysis.

**N1: closed.** `l9d_pem_unavailable.WithACandidate.test_unchanged` is named in the docstring as an excluded not-due
control (row 23, PEM #9).

**N2: closed by disclosure.** The two L7e `FailurePoints` tests are now explicitly out, with the reason that neither
makes its cited row RA. That is consistent with the draft.

**N3: closed.** Every withheld submission is checked: 16 in all, not just the first of each history.

**N4: closed.**
- The candidate is rebuilt on `8ad1ba73`, which includes `b81769b0`'s NF repair.
- The two new `AtTheHead` tests are selected dynamically and named in the docstring.
- The probe shows every selected original makes an integrating submission. That includes the new L9c tests.

**N5: unchanged and acceptable.**

**N6: closed.** If `report.submitted` carries `waiting`, the seam now fails with an explicit "the pass's own submission
raised PublicationWaiting". I did not run Codex's injected-wait mutant.

**N7: holds.** No builder has a callable `test_`. Originals are invoked as `getattr(cls.original_fixture, name)(fixture)`,
so the imported classes are not mutated.

**N8: closed by disclosure.** The docstring states that the ACCEPT-only seam would need an owner-cited oracle before any
merit-REJECT case could join R8.

**Nothing new blocks.** Two observations that are not blockers:
- **O1.** The guards' direct controls are fixture progression, and the docstring says so. They are not pass decisions,
  and they are not counted as R8 reruns.
- **O2.** A docstring scan matches `AdoptingX.test_merge` as "named". That is a substring artifact of my scan, not a
  defect. `AdoptingX` stays outside the §5 citation.

The unselected integrating submitters are the same 53 as in the first check. Each is dispositioned or lies outside the
§5 citation, the L7e qualifier, or the replay owner.

**For the draft owner (unchanged from the first check).** Record the per-submission reading on L9e-R8, as a revision 3
or when the draft merges into the plan. Codex did not edit the draft, which is correct.

## Executed evidence

All runs used `/tmp/claude-1000/ssds-runtime-20261115/bin/python` with `PYTHONPATH=src -B`, from a fresh clone at
`0dbc7c6b`. Logs are in `out/`.

**Rerun module:** 61 tests, OK, no expected failures (538 s).

**Full SSDS suite** (`run-full.sh` at `0dbc7c6b`): 200 files, 0 failed (`out/full.txt`).

**Mutants** (in copies, inheriting the environment):

| Mutant | Targets | Result |
|---|---|---|
| Seam bypass | 5 continuations, `ChainClass` ×2, 10 guards | all killed (18 failures in 17 tests) |
| No submission | 5 continuations, `ChainClass` (one), RouteOne and UncertaintyDrift guards | all killed (9 failures in 8 tests) |
| Ignore-due | 10 guards | 7 killed (every `review` and `conformance` guard); the 3 survivors are the `ended` and `finished` guards, which do not depend on the due gate |
| No R7 finishing | PrincipalReview guard (`ended`) | killed |

**Reviewer probes:**
- my DriftReady probe: OK;
- the selection probe over the 14 original modules: 0 errors. The analysis is in `out/analysis.txt`.

## Not examined

- Codex's changed-request, dropped-issue, injected-`PublicationWaiting` and no-op mutants, and its `/tmp` evidence.
- The protocol suite. There is no protocol-source delta.
- Real ledgers, the CLI wiring and live harnesses (F1), and group 7 (L9g).
