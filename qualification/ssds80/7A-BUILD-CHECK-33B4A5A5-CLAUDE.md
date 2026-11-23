# Bounded check of `33b4a5a5` (N3 repair), Claude-family

**Verdict: PASS.**

- **Governing version:** SSDP 7.2.1.
- **What I read:** `git diff 5b7d6543 33b4a5a5`, which changes one file, `test_phase_g_7a_native_parity.py`.
- **What I checked it against:** the repair specified in `disposition-n3-5b7d6543.md`.
- **Rules followed:** I changed no tracked file in the main repository and did not push.
- **Where the evidence is:** `7a-build/review-33b4a5a5/`.

## Each repair property, and where the test asserts it

All of these run on `/4` with no cutover record, through the real trajectory, for both promotion and restoration.

| Property in the disposition | Asserted? | Where |
|---|---|---|
| Frame `rid(p)` is `(p, enactment:X)` and equals the run the acceptance names | yes | `frame_run == ("p","enactment:"+task)`, `frame_run == named_run` |
| That run equals the admitted `rid(p)` after the real integration | yes | `admitted.s.runs.rid("p") == frame_run`, and `named` is unchanged after integration |
| The acceptance is `in_run` after integration | yes | `admitted.s.runs.in_run(accepted, "p")` |
| Frame `ACC(p) == [j]`, the same as after integration | yes | `frame_acc == [j]`, `admitted.acceptances("p") == frame_acc` |
| Restoration excludes the former tenure's acceptance, in the frame and in the admitted state | yes | `former not in frame_acc`, `former not in admitted ACC`, `not binds_tenure(former)` |
| Integration, binding, preflight and `ENACTMENT_MISSING` assertions kept | yes | the unchanged lines: `ENACTMENT_MISSING` before j, `waiting_for == ()`, `proof.acceptance == j`, `publish_change`, `binds_tenure(j)` |
| No `/3` value used as an expected value | yes | `/3` is removed entirely; the docstring says "Built /3 values are not an oracle" |
| Correct owner citations | yes | catalogue §10.2/SD-25 for runs; Manual §7.5, catalogue §7.4-§7.6 and R5 for ACC; §19.4 for exclusion |

## Executed

- **The module, once at `33b4a5a5` with a clean worktree:** 2/2 pass in 19.6 s
  (`review-33b4a5a5/native-parity.log`). The 1-minute load was 4.45.
- **One discriminating mutant of my own:** in a copy that inherits `os.environ`, I narrowed
  `State.prospective_tenure` to `subject in self.frame.cutovers`. This is exactly the repair the disposition
  rejected. Both tests fail on it: the frame `rid` falls back to `entry:…` where `enactment:t-1-AUTHOR` is expected
  (`review-33b4a5a5/mutant-narrow-to-cutovers.log`).
- **The implementer's full-suite receipt:** read, not rerun. `full-suite/summary.json` reports 207 modules
  (206 plus the new module) and 4,067 tests, with `failed: []`. All 207 rows in `results.jsonl` have return code 0.
  `manifest.json` binds head `33b4a5a5`. I had no reason to doubt it, so I did not rerun the suite.

## Notes

- **N1:** the `/3` divergence diagnostic that the disposition allowed was dropped, not kept. That is acceptable.
  The evidence for F1 lives in `review-n3/n3-probe.log`, and F1 still needs its own route to the owner of the run
  derivation (SD-25/26) via the gate-lift plan or L10.
- **N2:** the class is still named `NativeParity`, but it no longer tests parity. Cosmetic only.
- **N3:** the R1-table row recording the D4 reading (repair step 3) is documentation-owner work. It is not in this
  commit and is still owed.

## Required answers

- **Material findings:** no new findings. The repair conforms to the disposition. F1 and the R1-table record are
  still open with their owners. No SERIOUS CHALLENGE, no scientific finding, and no agents launched.
- **Realized results or gate evidence:** engineering test evidence only: one module run, one mutant, and a reading
  of the full-suite receipt. No scientific results and no gate evidence. I examined the diff, the module, the
  mutant and the receipt files. Materially unexamined: the 4,067 per-module logs, and anything beyond this
  one-file diff.
- **Variants:** no analysis, pipeline, model or parameter variants. One candidate run and one mutant, the mutant
  chosen in advance as the rejected alternative repair. The criterion was the owners' properties; no held-out data
  was involved. Lineage: `34620741` → `5b7d6543` → `33b4a5a5`, plus my earlier review copies. Nothing was
  delegated or resumed.
