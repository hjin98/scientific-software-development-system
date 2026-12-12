> **Filed check record.** Verdict: **PASS**, no blocker; notes N1 (the second pass is pinned by no test), N2 (time per
> step grows with path length), N3 (one stale sentence in §4 A-8 "Order") and the carried N4 (the budget value and the
> pass rule are for SC-A8-CYC's owner). SC-A8-CYC stays open and option (c) provisional. Candidate:
> `b85b7d9d8..384a67809` (detailing revision 3j): `3352e9e35`, `eeadd9b54` and the coordinator's front matter.
> Same-family (Claude) recheck, filed unchanged below, for the coordinator, from
> `scratch-l9-2026-11-20/RR-FIX-RECHECK5-CLAUDE.md`. N1-N4 are applied by the coordinator at `75d905410` (a second-pass
> pin in `ExactSearch`, the long-path timing, the query-order wording, the pass rule named for SC-A8-CYC's owner);
> no check has examined that commit. Check rechecked:
> [RR-FIX-RECHECK4-B85B7D9D-CLAUDE.md](RR-FIX-RECHECK4-B85B7D9D-CLAUDE.md); repair record:
> [RR-REPAIR2-75D90541-CLAUDE.md](RR-REPAIR2-75D90541-CLAUDE.md).

# RR-fix RECHECK5: the per-query equivalence step budget (B1 repair), detailing revision 3j (Claude, D4 same-family checker)

**Verdict: PASS.** RECHECK4's blocker B1 is repaired. There are no blockers. There are three non-blocking notes (N1-N3) and one carried note (N4). SC-A8-CYC stays open with the stakeholder, and option (c) stays provisional. That is not a ground for NO-PASS.

Governing SSDP **7.2.1**.

- **Delta checked:** `b85b7d9d81..384a678094` on `claude/rr-build`: `3352e9e35`, `eeadd9b54` and the coordinator's front-matter commit (`revision: 3j`).
- **Workspace:** a new clone, `/tmp/claude-1000/rr-fix-recheck5`, from `scratch-l9-2026-11-20/claude-rr-build.bundle`. The bundle verified, and HEAD is `384a6780`.
- **Constraints kept:** read-only, no commit, no push, no network, `~/.ssds` untouched, and one test process at a time.
- **Builder report:** `RR-FIX-EQPATH3-CLAUDE.md`, treated as a claim to falsify.

## 1. Scope of the budget

- **One budget per query.**
  - `queries._provisional_reliance` creates exactly one `SearchBudget` per call. It passes that budget through `carrying_premises(key, budget)`, then `entry_carriers(..., budget)`, then `carrying_equivalences` (content and validity) and `execution(..., trace, budget)`, which calls `content_sat` and then `carrying_equivalences`.
  - A grep of `src` shows no other production caller of `carrying_premises`, `entry_carriers` or `carrying_equivalences`.
  - The only other `execution` call (`support.py` l.311, `sat`) passes no trace, so it never searches.
  - `carrying_support`, `factor_carriers`, `ev_carriers` and `qual_carriers` do not reach the search.
- **Fresh budgets mid-query.** The `None`-means-fresh defaults are reached only by direct API calls, such as tests. No production path inside a query creates a fresh budget.
- **The builder's per-`Support` argument holds.**
  - `w.d` is shared across queries in one process. The brief loops `blocked` over the work's subjects, and `gate_core` calls `queries.tensions` and `blocked` on the same `w`.
  - Admission rebuilds the core in its own `Workflow(support)`, a separate `Support`.
  - A budget carried on `Support` would therefore make a core's marker line depend on which queries ran earlier. A budget per query does not.
- **Where the bound applies.** The bound is real for each `blocked` evaluation:
  - a gate core makes one evaluation (`gate_core.py` l.99);
  - Admission's rebuild (`reconstruct_gate_core`, then `gate_core`) makes one;
  - the inspector makes one;
  - a brief makes one per subject (`render._open_states`).

  So a brief's cost is the budget times its subject count. Item 16 says exactly this ("a brief makes one per subject its work touches").
- **Over-budget steps: none.**
  - `carrying_equivalences` passes `max(budget.left, 0)`.
  - `simple_path_hops` gives each pair `left // k` with `k >= 1`.
  - `tick` now raises before it counts.
  - So `left` never goes negative, and a query's `spent` never exceeds 200,000.
  - With nothing left, a cyclic graph that has a wanted relevant hop returns `(set(), False, 0)`. An acyclic graph still returns the exact linear answer.
- **Memo.**
  - The key is `(unit, rev, cls)`, and the memo lives on the query's budget only.
  - Every caller in a query reads `value = self._solved`, the one fixed solve, so a key fully determines the result.
  - The result is copied on store and on return. Execution's `trace.extend` cannot alias it.
  - A stopped result is memoized with its `BUDGET_STOP` node, so a repeated read still shows the marker.
  - The memo is confined to the query.

## 2. Second pass

- **Exactness and soundness.** The first pass is unchanged. The second pass only revisits pairs that were undecided, with the leftover budget, and only adds certifications from found paths. So the result is monotone: everything one pass certifies, two passes certify, and complete under one pass means complete under two.
- **Own differential** (`scratchpad/eq/diff3.py`, seed 20261213):
  - 200,000 random multigraphs gave 0 mismatches against brute force; 8,596 of them reached the search.
  - 21,490 runs at budgets 0-55 gave 0 uncertified hops named, 0 runs complete but wrong, and **0 runs over budget**. The `steps <= budget` check is new.
- **Determinism.**
  - The hash-seed digest (`seed.py`, PYTHONHASHSEED 0, 1 and 12345) is identical across seeds: `50d83e3b...`.
  - Order comes only from dict insertion and ledger order. Sets are used for membership only.
  - The query walk's order is fixed, as the builder states.
- **Effect** (`fibcmp.py`, `fibonacci_graph(m)` at the module budget):

  | `m` | Two passes | One pass (mutant) |
  |---|---|---|
  | 12-16 | complete | complete, same steps |
  | 17 | **complete** at 151,674 steps | stopped at 98,587 |
  | 18-22 | stopped at 200,000 | stopped at about 102-103k |

  So the second pass is strictly more decisive here. The builder's `m = 18` disclosure (a restart cost against an ideal single search) is accurate.

## 3. The `QueryBudget` cell and mutants

Both targeted modules pass at `384a678094`:

| Module | Result |
|---|---|
| `test_a21_walk_bounds` | Ran 6, OK (668 s) |
| `test_a21_attribution` | Ran 13, OK (245 s) |

**My mutants**, one change each to `support.py`, run on `QueryBudget` only and one at a time:

| Mutant | Change | Result |
|---|---|---|
| M-perrecord (mine) | `carrying_premises` gives each record a fresh `SearchBudget` | **killed**: "800000 not less than or equal to 200000", `[200000]*4` |
| M-percall | `carrying_equivalences` always makes a fresh budget, so no memo either | **killed**: same total |
| M-overshoot | the 3i `tick`, which counts and then raises | **killed**: "200001 not less than or equal to 200000", `[200001, 0, 0, 0]` |
| M-onepass | `range(1)`: no second pass | **survives** `QueryBudget`, and also `ExactSearch` (see N1) |

**The cell discriminates on the real total**, through the real `blocked`, gate-core and Admission owners.

**The 5 s pin is sound as a guard.**
- It uses a POSIX `ITIMER_REAL` on the main thread and covers only `blocked`.
- Searching takes about 0.07 s, so the margin is wide.
- It does not discriminate per-call (about 0.27 s). The step total does that, and the docstring says so.

## 4. Detailing

Checked: the 3j note, §4 A-8, §5, §11 item 16 with N1 and N2, the Cells bullet, the leading items and the non-goals.

- **"Small multiple"** appears only where it is withdrawn (l.64, l.1181).
- **The 3i note** now reads "per call here, per query since revision 3j".
- **N1 (recheck 4)** is in the options text. **N2 (recheck 4)** is in item 16's "bound per query" bullet and in §4 A-8.
- **SC-A8-CYC** is open in the leading items, §2.1 and item 16, and (c) is marked provisional throughout.
- `git diff --check` is clean.

## Blockers

None.

## Notes (non-blocking)

**N1: the second pass is pinned by no test.**
- M-onepass survives `QueryBudget` and `ExactSearch`. In the cell's ledger hop order, one pass already spends the whole budget in the first search, so the cell's `[200000, 0, 0, 0]` holds either way.
- The builder's rationale was that the second pass is what lets the cell separate per-call from per-query. That held for the first-round cell but not for the final one: the strengthened cell kills per-call without the second pass.
- The second pass is sound and monotone, and removing it only adds marker lines. But it changes signed output (for example, `fibonacci_graph(17)` is complete with it and stopped without it), and it is unpinned.
- **Owner: D4 builder.** A cheap pure-function pin would close it: at the module budget, `fibonacci_graph(17)` is complete under two passes and stopped under one. Alternatively, disclose the gap in item 16's Cells bullet, as is done for M-no-qual.

**N2: the time figures are measured on a small graph.**
- A step does not cost a constant time. `_PairSearch.viable` builds `(on - {at}) | {...}`, which is O(|path|) and not ticked. So time per step grows with the path length.
- My probe (`bigv*.py`) put a long prefix chain before the adversarial gadget:

  | Hops | Time per step | Time per query |
  |---|---|---|
  | about 2,000 | about 0.31 µs | 0.014 s |
  | about 20,000 | about 0.71 µs | 0.14 s |
  | about 60,000 | about 1.11 µs | **0.22 s** |

- The step bound holds. "About 0.07 s" and "O(K·H) plus the constant budget" understate the worst case: search time is up to O(budget · path length).
- **Owner: D4 builder, wording in item 16 and the 3j note.** No behaviour change is needed. Optionally, tick per element of the set copy.

**N3: one stale reproducibility sentence in §4 A-8 "Order" (about l.604).** It still says the search "depends only on the admitted hops, their ledger order and the budget". Since 3j it also depends on what the query's earlier searches spent, which depends on the walk's fixed order. Reproducibility still holds, as the 3j note and item 16 state. **Owner: detailing author;** a one-phrase fix.

**N4 (carried, recheck 4's N1):** the budget value, and now the pass rule (N1 above), shape signed gate cores. Both are for SD-313's owner through SC-A8-CYC. Item 16 records the value question. The pass rule could be named alongside it.

**Unchanged limits, as the builder disclosed:**
- no cell for the `execution` channel at the budget;
- no end-to-end brief on the adversarial history;
- the gate-core modules, `test_a21_reliance`, `test_rereview_build`, `test_a21_frames` and the full suite were not run here.

## The three required answers

1. **Material findings.**
   - B1 is repaired and pinned. Per-record, per-call and overshoot mutants are all killed on the real step total.
   - No blockers.
   - Notes:
     - N1: the second pass is unpinned (M-onepass survives).
     - N2: time per step grows with path length (0.22 s per query at 60,000 hops). The step bound holds.
     - N3: one stale sentence in §4 A-8 "Order".
     - N4: the budget value and pass rule are for SD-313's owner.
   - No agents or external tools were launched.
2. **Realized results.** Yes: review evidence for the coordinator.
   - **Examined:**
     - the full source and test delta;
     - every production caller of the budgeted functions;
     - `test_a21_walk_bounds` (6 OK) and `test_a21_attribution` (13 OK);
     - four mutants on `QueryBudget`, plus `ExactSearch` under M-onepass;
     - a 200,000-graph differential plus 21,490 tiny-budget runs, with the over-budget check;
     - the hash-seed digest under three seeds;
     - one-pass against two-pass decisiveness at `m` 12-22;
     - timing on long-path graphs;
     - the detailing text.
   - **Not examined:**
     - the full suite, the gate-core modules, `test_a21_reliance`, `test_rereview_build`, `test_a21_frames` and replay;
     - an end-to-end brief;
     - the `execution` channel at exhaustion;
     - other machines and Python versions.
3. **Variants.** Yes, as checks only; no variant was selected.
   - Four mutants of `support.py`: perrecord, percall, onepass, overshoot. Each was a single-site change chosen to falsify one claimed property.
   - Two pure-function variants, the tip and onepass, for decisiveness.
   - Data: seeded random graphs (seed 20261213, and seed 7 in `seed.py`), the tests' fixtures and constructed long-path graphs. No held-out set.
   - Lineage: all from clone `384a6780`. Mutants are in `scratchpad/mut6/`, logs in `scratchpad/runs6/`, scripts in `scratchpad/eq/`.
