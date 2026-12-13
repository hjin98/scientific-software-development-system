> **Filed check record.** Verdict: **PASS**; notes N1 (script runs overlapped the test process; disclosed) and N2 (a provenance line for the N1 rewording in item 164, applied in plan revision 240). Candidate: `b1642ae4db..fb4f12fb77`. Copied verbatim from scratch below this line.

# RR-fix check of eqpath4: the repair of Sol's B1 (completion flag), detailing 3m (Claude, D4 same-family checker)

**Verdict: PASS.** Sol's B1 is closed. The new cells catch the old line, and production changes only where a false marker line appeared. The text edits are accurate. There are two non-blocking notes.

Scope of the check:
- Governing SSDP **7.2.1**.
- **Delta:** `claude/rr-build` `b1642ae4db..fb4f12fb77` (`78033ad7f`, `fb4f12fb7`).
- **Workspace:** fetched from the refreshed bundle into my clone `/tmp/claude-1000/rr-fix-check-m4`, checked out detached at `fb4f12fb7`. `/tmp/claude-1000/rr-build` was not touched.
- **Constraints kept:** nothing committed, no network, `~/.ssds` untouched, one test process at a time.
- `git diff --check` is clean.

## 1. B1 is closed

The production change is one line. `simple_path_hops` now returns `not still_open`, where `still_open = [pair for pair in asked if pair not in certified]`, instead of `not asked`. Here `asked` is the second pass's list of exhausted pairs.

**Source trace of the new rule.** A pair is left open only when all three hold:
- its search exhausted its share in pass 1;
- it was not certified before its pass-2 turn (otherwise `continue` skips it);
- it exhausted again in pass 2 and no later pass-2 path certified it.

A pair whose search returned `None` in either pass is decided, so it is never open. A pair certified at any point is never open. That is exactly "complete iff every asked pair is certified or decided".

The old line missed one case: a pair exhausted in pass 2 and certified later in pass 2. A pair certified later in pass 1 was already handled by the skip.

**Nothing else changes.** Only the return of `complete` is touched:
- the budget, the share rule `left // (len(asked) - i)`, the two passes and the `tick` rule are unchanged;
- the certified set, and so the named hops, are unchanged;
- `steps` (`budget - left`) is unchanged.

So SD-315's fixed rule is intact.

**Predicate differential** (`eq/late.py`). I wrapped `_PairSearch.run` to record each pair's outcome. On random multigraphs at budgets 0-89 (seed 20261213, 38,841 searches that reached the exact search), I checked `complete == (no called pair is undecided and uncertified)`:

| Version | Predicate mismatches | Complete-but-wrong | Unsound names | Over budget |
|---|---|---|---|---|
| new | **0** | 0 | 0 | 0 |
| old line | **22** (false stops) | 0 | 0 | 0 |

**Sol's production-budget witness** (`eq/sol.py`), built as described: 65,000 `s→eᵢ→a` branches, 24,999 `a→uᵢ→a` cycles, and pairs B, A, C, D, E. This was never run by Sol or the builder.

| Hop order | Old line | New |
|---|---|---|
| original | `complete` False, all five named, 190,002 steps | `complete` True, same names and steps |
| A and B swapped | True, 130,004 steps | True, 130,004 steps |

This reproduces Sol's trace exactly (9,998 steps left), and the repair closes it at 200,000.

## 2. The cells catch the old line, and the 26-step budget is a fair scope limit

I ran only `ExactSearch` and `LateCertificate`, one process at a time:

| Run | Result |
|---|---|
| as built | Ran 5, OK (208 s) |
| old line restored | Ran 5, **FAILED (failures=2)** |

With the old line restored:
- `ExactSearch.test_a_pair_certified_after_its_share_ran_out_is_decided` fails with `({…}, False, 26) != ({…}, True, 26)`;
- `LateCertificate` fails with `(False, True, True, True) != (True, False, False, False)`. The false `BUDGET_STOP` node and marker line appear in `carrying_equivalences`, in `blocked` and in the Admission-rebuilt signed core.

**Fairness of the patched budget of 26.**
- `SearchBudget.__init__`'s default is the only way production makes a budget: `queries._provisional_reliance` calls `SearchBudget()`.
- The patch applies inside the shown, signed and admitted calls, so the shown core and Admission's rebuild both run at 26 and agree.
- The pure cell pins the completion logic on the same six hops in ledger order.
- At the production budget this graph decides at once. A signed production-budget witness would need Sol's roughly 180,000-hop history, which is impractical as a ledger cell.
- My pure run of Sol's witness above covers the flag at 200,000 steps.
- The test-only setting is disclosed in the class docstring and the 3m note.

So this is a fair, disclosed scope limit: logic at the real budget (pure), plumbing at 26 (signed).

## 3. Effect on the rest of production

- **Signed bytes change only on the false-marker path.** The change can only turn `complete` from False to True. Names and steps are identical. So a reason line or signed byte changes only where the `BUDGET_STOP` node and marker were false.
- **Pinned true stops are unchanged.** `BudgetStop` and `QueryBudget` sit on `fibonacci_graph(22)`, whose cycle pairs lie on no simple path. Those pairs can never be certified and their searches exhaust, so they stay open and their pinned markers are unchanged. I traced this in source but did not run those classes, which is outside the bounded run.
- **Docstrings** in `support.py` changed text only.
- **§8 keeps `/32`.** The reason given is that the line is unintegrated and "no showing made with `/32` exists outside test fixtures". I did not verify that claim: it would need a look at the operator home, which I left untouched.

## 4. Text edits

- **3m note, leading items, §8 and §11 item 16:** accurate against source and against Sol's B1. The item-16 sentence states the completion rule exactly.
- **N1 wording** is applied in the leading items, §7.2, §7.5 and item 17 (four places), and in SD-318's bullet. A grep finds no remaining "coverage-basis".
- **RR-REPAIR2 l.230 correction to 5386** checks out. The `Ran` counts in `rr-suite-75d90541/*.log` sum to 5,386 across 293 module logs; the directory has 294 files, including `summary.txt`.
- **Editing SD-318's bullet in place is acceptable.**
  - Item 164 is unintegrated: commit `f08844c89` is on `claude/rr-build`, not `main`.
  - The edited sentence was the coordinator's prediction, not the stakeholder's choice.
  - The new wording is narrower and true.
  - But the record has no precedent for silent in-place edits of a decision bullet. Its "corrected in place" entries (SD-67, SD-69, SD-70) are decisions to correct schema text. See N2.

## Notes (non-blocking)

**N1. Pure-script runs overlapped a test process.** The pure differential and witness scripts ran while the background unittest process was running. They are not test processes, and the results are deterministic, but I am disclosing the overlap.

**N2. Add a provenance line to item 164.** Item 164 should record that SD-318's prediction sentence was reworded before integration, after check `RR-FIX-RECHECK-M4-CLAUDE.md` N1, with the original text kept or cited. Then the stakeholder record does not depend on git history to show the change. Owner: the coordinator, as record author.

## The three required answers

1. **Material findings:**
   - B1 is closed: the completion predicate is exact (0 mismatches against 22 for the old line), and nothing else in the search changed.
   - The cells catch the old line in pure, `blocked` and signed-core form.
   - Sol's 200,000-step witness flips from a false stop to complete.
   - Signed bytes change only on false-marker paths.
   - The text edits are accurate.
   - Notes N1 and N2.
   - No agents were launched.
2. **Realized results:** yes, review evidence.
   - **Examined:**
     - the source, test and text diff;
     - `ExactSearch` and `LateCertificate`, as built and with the old line;
     - the predicate differential (38,841 searches);
     - Sol's witness at the production budget, both orders;
     - the suite-count logs;
     - Sol's B1 section;
     - a list of the builder's evidence files.
   - **Not examined:**
     - the other walk-bounds classes, the full suite and replay;
     - a signed history at the production budget;
     - the `/32` showing claim (operator home untouched);
     - the builder's witness-search scripts (listed, not rerun).
3. **Variants:** yes, as checks only; none was selected.
   - Two source variants: as built, and the old completion line restored. The criterion was to test whether the cells catch the old line.
   - Pure scripts were run on both versions: the predicate differential (seed 20261213) and Sol's witness in two hop orders.
   - Data: fixtures and seeded random graphs; no held-out set.
   - Lineage: clone at `fb4f12fb7`. The mutant is in `/tmp/claude-1000/s/893777197565/scratchpad/mut8/old`, logs in `/tmp/claude-1000/s/893777197565/scratchpad/runs8/`, scripts in `/tmp/claude-1000/s/893777197565/scratchpad/eq/`.
