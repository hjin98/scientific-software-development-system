> **Filed repair record.** Repair of Codex Sol final-check B1: completion read from the pairs no found path certified; pure and signed discriminating cells; detailing 3m body. Candidate: `78033ad7f2` on `claude/rr-fix-eqpath4`, base `b1642ae4db`. Copied verbatim from scratch below this line.

# RR fix eqpath4: repair of Codex Sol final check B1 (A-8 false stop marker)

Builder: Claude (Opus 5.5), D4 implementation. The repair was requested by the coordinator. Codex Sol's report
`7b0-slice2/CODEX-RR-FINAL.md` ("Blocker") was read as data and checked against the source. No agents were delegated.
There was no push, network access, ledger command or `~/.ssds` write. At most one test process ran at a time.

## Result

- **Commit:** `78033ad7f2ecd82dc3dcfc3771d5fa68d900c2e4` on `claude/rr-fix-eqpath4`.
  - Parent: candidate `b1642ae4db929e28a86e074d31a3d082c4aa03f8`.
  - Clone: `/tmp/claude-1000/rr-fix-eqpath4`, made from `claude-rr-build.bundle`.
  - Author: `hjin98`, with the Claude co-author trailer.
- **Bundle:** `claude-rr-fix-eqpath4.bundle`.
  - SHA-256 `661075df39be64860eae19445ca1932c1857937ef189e079bd8f86947dfbbded`.
  - `git bundle verify`: complete history. Head `refs/heads/claude/rr-fix-eqpath4` = `78033ad7`.
- **Evidence:** `rr-fix-eqpath4-evidence/`. The full diff is `eqpath4.diff`.

## B1 confirmed in source

At `b1642ae4`, `support.simple_path_hops` returned `not asked` as `complete`. After pass 2, `asked` is that pass's
`undecided` list, which records pairs whose own search ran out. A later pair's found path can certify such a pair in
the same pass, but its entry is never removed.

The witness (below) reproduces the error:

- In the given order, pair `r3->r1` runs out in pass 2, and then `r0->r3` finds `r2 r0 r3 r1`, which certifies it.
  The old flag nevertheless gives `False`.
- In the reversed hop order, the same pair is certified before it is visited, and the old flag gives `True`.

This is order-dependent, as Sol stated.

## Repair (`orchestrator/src/ssds/derivation/support.py`)

- **The completion line.** It now reads:
  - `still_open = [pair for pair in asked if pair not in certified]`
  - return `not still_open` (with a two-line comment).
- **Docstring and comment.** The `simple_path_hops` docstring and the `BUDGET_STOP` comment now say that completion
  fails only for a pair that ran out in both passes and that no found path certified.
- **Unchanged.** The budget, the share rule `left // (len(asked) - i)`, the two passes, the named hops and the step
  count are all unchanged (SD-315).

## Tests (`orchestrator/tests/ssds/test_a21_walk_bounds.py`)

- **Witness `LATE`, budget `LATE_BUDGET = 26`.** Six hops:
  - `q0 r2->r0`, `q1 r3->r1`, `q2 r0->r3`, `q3 r3->r2`, `q4 r0->r1`, `q5 r3->r0`;
  - entry `r2`, current `r1`;
  - exact set `{q0,q1,q2,q4}`.
- **Trace** (`witness-trace.log`):
  - Pass 1: `r2->r0` finds a path in 4 steps; `r3->r1` and `r0->r3` run out at 5; `r3->r0` decides "no path" in 1.
  - Pass 2: `r3->r1` runs out at 5; `r0->r3` (share 6) certifies `r0->r3` and `r3->r1`.
  - Total 26 steps.
  - Reversed order: complete in 9 steps, same set.
- **`ExactSearch.test_a_pair_certified_after_its_share_ran_out_is_decided`** (pure). It asserts:
  - the result is `(exact, True, 26)`, with `exact` equal to `brute_force`;
  - the reversed hop order gives the same `(certified, complete)`.
- **`LateCertificate(Adversarial)`** (signed; the optional pin, done). It uses `RUNGS=3`.
  - **Setup:** `LATE` is mapped onto `c2`'s revisions `r2 r0 r3 r1`. The hops rely on `tt` and are admitted one per
    request, so that ledger order is `LATE`'s; the test asserts this. The gated `guide` is at `P`.
  - **Budget:** `SearchBudget`'s default is set to 26 with `mock.patch.object(SearchBudget.__init__, "__defaults__")`.
    This is a test-only setting, read by the production `blocked`, by gate-core composition and by Admission's rebuild.
  - **Assertions, all at once:**
    - search complete;
    - no `(BUDGET_STOP, "c2")` in `carrying_equivalences`;
    - no marker in `blocked`;
    - no marker in a signed core that Admission rebuilds and admits.
  - **Further assertions:** the named carriers are exactly the certified hops, and the A21 line is `THROUGH tt`.
  - **Scope:** I did not build a ledger realization at the production budget of 200,000 steps (Sol's 65,000-branch
    construction). The budget value is a fixture setting here.
- **Module docstring:** extended with the two new cells.

## Discrimination (mutant = the old `not asked` line restored, tests unchanged)

| Run | Result | Log |
| --- | --- | --- |
| New cells, old flag | 2 FAIL. Pure: `(.., False, 26) != (.., True, 26)`. Signed: `(False, True, True, True) != (True, False, False, False)`. So the false node and marker reach `carrying_equivalences`, `blocked` and an admitted signed core. | `unrepaired-cells.log` |
| New cells, repaired | 2 OK (run before the signed cell's assertions were reordered into one tuple; the full run below covers the final form) | `repaired-cells.log` |
| `test_a21_walk_bounds`, full, repaired, final tests | 9 tests OK, 1486 s | `walk-bounds-full.log` |
| `test_support` | 19 tests OK | `support.log` |

The mutant diff is `unrepaired-mutant.diff`.

## Pinned output

- **Where the marker is pinned.** `attribution incomplete`, `BUDGET_STOP`, `BUDGET_STOP_LINE` and
  `equivalence-budget-stop` appear only in `queries.py`, `support.py` and `test_a21_walk_bounds.py`. No other test
  module pins them.
- **Existing marker pins.** `BudgetStop` and `QueryBudget` are genuine stops, and both still pass with the marker
  unchanged.
- **Differential check on small graphs.** `witness-search-differences.py` compared the old and repaired code on 20,000
  seeded small multigraphs, each at budgets 1-39 (seed 1):
  - the certified set and the step count were identical every time (asserted);
  - only the flag differed, in 63 cases, every one old `False` → new `True`.
- **Signed bytes.** Signed-core bytes change only where a false marker line was shown, which is now dropped. No pinned
  reason line in the repository changes.

## Detailing (`workplans/active/SSDS-8.0-G2-REREVIEW-DETAILING-DRAFT.md`, body only)

- A revision 3m note, placed before 3l.
- §11 item 16's completion bullet now reads: incomplete only when an asked pair is still undecided after both passes
  and no found path certified it.
- §8's "One bump" now states that the fix stays under `/32`: the line is unintegrated, and no showing made with `/32`
  exists outside test fixtures.
- The front matter was left for the coordinator. The leading items still say acceptance waits on one Codex Sol check;
  the coordinator may want a recheck reference there.

## Required answers

1. **Material findings.**
   - B1 is confirmed in source and repaired. The false `BUDGET_STOP` node and marker line reached `blocked` and an
     admitted signed core on the witness with the old flag.
   - The repair changes only the completion flag. The named hops, steps, budget, share and pass rules are unchanged.
   - No other module pins the marker.
   - No new SERIOUS CHALLENGE. The `/32` disposition follows §8 as stated above.
2. **Realized results, and the null envelope.**
   - **Run:** the two new cells against the old flag (2 FAIL) and the repaired code (2 OK); `test_a21_walk_bounds` in
     full (9 OK); `test_support` (19 OK); the two seeded witness searches; the per-pair trace.
   - **Not run:**
     - the full suite, or any other module;
     - a ledger realization at the production budget of 200,000 steps (the signed cell sets the budget to 26 in the
       test);
     - Sol's 65,000-branch construction;
     - a live ledger;
     - any reexamination of outstanding showings beyond the §8 statement;
     - any other review.
3. **Variants.**
   - **Code variants: two.** The repaired line and the old `not asked` line (mutant). Both were run against the same
     cells.
   - **Witness selection: two seeded random searches over small multigraphs.**
     - *Search 1:* seed 1, 20,000 graphs, budgets 1-39. It found 63 flag differences.
     - *Search 2:* seed 2, 60,000 graphs, budgets 1-59. It picked the smallest (hop count, budget) case where the old
       flag is False, the new flag is True, the result equals `brute_force`, and the reversed order gives the same
       `(certified, complete)`.
     - Both scripts and logs are in the evidence directory.
   - **Selection data:** the witness is development fixture data, used both for selection and for the pin. There is
     no held-out set.
   - **Test edits after a run.**
     - The signed cell first failed on a fixture assumption (one multi-hop request did not keep `LATE`'s ledger
       order), so hops were then admitted one per request.
     - Its assertions were then gathered into one tuple, so that the mutant run reports all four observations. The
       code under test was not changed by either edit.
   - **Lineage:** `b1642ae4` → `78033ad7`.
