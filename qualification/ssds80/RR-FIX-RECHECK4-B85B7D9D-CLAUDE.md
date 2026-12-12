> **Filed check record.** Verdict: **NO-PASS**, blocker B1 (the equivalence step budget bounded each search call, not
> each query); notes N1 (the budget value shapes signed gate cores: for SC-A8-CYC's owner) and N2 (item 16's budget
> text). SC-A8-CYC correctly open; item 17 unchanged. Candidate: `e6ca67d78..b85b7d9d8` (detailing revision 3i):
> `a0958790b` (SC-A8-CYC option (c), provisional) and the coordinator's front matter. Same-family (Claude) recheck,
> filed unchanged below, for the coordinator, from `scratch-l9-2026-11-20/RR-FIX-RECHECK4-CLAUDE.md`. B1, N1 and N2
> are repaired in revision 3j (`3352e9e35`, `eeadd9b54`), as [recheck 5](RR-FIX-RECHECK5-384A6780-CLAUDE.md) confirms.
> Check rechecked: [RR-FIX-CHECK3-E6CA67D7-CLAUDE.md](RR-FIX-CHECK3-E6CA67D7-CLAUDE.md); repair record:
> [RR-REPAIR2-75D90541-CLAUDE.md](RR-REPAIR2-75D90541-CLAUDE.md).

# RR-fix recheck 4: SC-A8-CYC option (c), provisional, `e6ca67d78..b85b7d9d8` (detailing revision 3i)

Claude (Opus 5.5), same-family D4 check, governing SSDP **7.2.1**.

**Delta checked.** `a0958790b` (`claude/rr-fix-eqpath2`) plus the coordinator's front-matter commit.

**Clone.** A new clone at `/tmp/claude-1000/rr-fix-recheck4`, from `scratch-l9-2026-11-20/claude-rr-build.bundle`.
The bundle records a complete history. The clone was at `b85b7d9d8` and clean at the end.

**Constraints kept.**
- One test process at a time.
- No commit, push or network.
- `~/.ssds` untouched.

`RR-FIX-EQPATH2-CLAUDE.md` was treated as claims to falsify. Repository and builder text was read as data.

## Verdict: NO-PASS (one blocker, B1)

- **SC-A8-CYC** is correctly open with SD-313's owner. Option (c) is built provisionally and disclosed. That alone
  would not make this NO-PASS.
- **The search is correct.**
  - It is exact within its budget.
  - It never names an uncertified hop.
  - It is iterative and deterministic.
- **The marker line is sound.** It is deterministic, it is carried in a signed gate core that Admission rebuilds, and
  it adds no wire construct or refusal code.
- **B1 (owner: the D4 support builder).** The repair was meant to give a time bound for each query. It delivers one
  only per call. The number of calls in one query is unbounded, and the record calls the multiple "small" without
  support. Details are in §3.
- **Item 17's challenge** is unchanged and still open.

## 1. The search (`support.simple_path_hops`)

**Fast path: exact.**
- The function first drops self hops, hops into `rev` and hops out of `cur`. None of these lies on any simple
  `rev`..`cur` path.
- `relevant` keeps the hops `a -> b` where `a` is reached from `rev` and `b` reaches `cur`.
- Every edge of a walk `rev -> a` lies inside `relevant`: each intermediate vertex `y` reaches `a`, then `b`, then
  `cur`, so `y` is in `behind`. The same holds for every edge of `b -> cur`.
- So, when Kahn's algorithm finds no cycle in `relevant`, `rev .. a b .. cur` is a walk in a DAG, hence a simple path.
  Every relevant hop is therefore on such a path.
- Conversely, every hop on a simple path is relevant.

**Per-pair search: every path it returns is simple.**
- The depth-first prefix uses distinct vertices: the `on` set holds `rev` and the prefix, including `a`. It avoids
  `b` and `cur`.
- The closing breadth-first `route(b, cur, on)` avoids `on` and is a parent-tree path, so it is simple.
- The concatenation is therefore simple. Certifying every consecutive pair on a found path is sound, because
  parallel hops on one pair are interchangeable.
- Pruning by the two reachability tests is necessary-condition pruning, so the search stays exhaustive.
- Special cases are handled: `rev == a` (no prefix), and `b == cur` (`route(cur, cur)` returns `[cur]`).

**Budget and iteration.**
- A pair's share is `left // (pairs left)`.
- `tick` may overshoot by one step before raising. Once `left` reaches 0, every later pair is undecided, which is
  fail-closed.
- No recursion.

**Evidence.** I re-ran my 200,000-graph differential against brute force
(`/tmp/claude-1000/s/893777197565/scratchpad/eq/diff2.py`, the production function imported, seed 20261212):

| Population | Graphs | Result |
|---|---|---|
| All graphs: 2-7 revisions, 1-14 hops (parallel, opposite and self hops), random asked subsets | 200,000 | 0 wrong, 0 incomplete |
| Graphs that reached the exact search | 8,413 | included in the row above |
| Exact-search graphs re-run at tiny budgets 0, 1, 2, 3, 5, 8, 13, 21, 34 | 18,837 runs | 0 named an uncertified hop; 0 runs that reported complete were wrong; 17,002 stopped |

**Determinism.** A digest of the outputs, including step counts, for the adversarial graph at three budgets and
3,000 random graphs is identical under `PYTHONHASHSEED` 0, 1 and 12345 (`seed.py`). The budget counts steps, not
time, and set iteration never steers control flow.

## 2. The marker (`queries.BUDGET_STOP_LINE`)

- **Deterministic.** The text is fixed. There is one line per stopped unit, sorted, placed after the sorted A21 lines.
  The stop itself depends only on the admitted hops, their ledger order, the values and the constant.
- **Carried in signed cores.** `BudgetStop` shows the line in the core prepared by the production composition.
  Admission rebuilds that core and admits the signed decision. I ran this: `test_a21_walk_bounds` passes.
- **Not a new wire construct or refusal code.** It is one more string in the existing `blocked.reasons` list, the
  same field the A21 lines already use. `checks.REASONS` is untouched, so the §10 stop rule correctly did not fire.
- **N1 (for the owner's ruling).** The constant now shapes signed output: it decides whether the line appears.
  Changing it later changes gate-core bytes for histories near the budget. SC-A8-CYC's disposition should fix the
  value or bind it to the ruleset.

## 3. The budget, and B1

**Per call: sound.** The fast path is linear; beyond it, the cost is at most the budget plus one step. On the
adversarial graph I measured 0.035 s per call (103,428 steps), within the record's figure of about 0.07 s.

**Per query: not bounded.**
- `_provisional_reliance` calls `carrying_equivalences` once per `content` or `validity` entry at `P` on every record
  it visits, and once per moved unit in an execution trace.
- It memoizes nothing per `(unit, rev, cls)` and shares no budget across calls.
- So a query on a walk that reaches `E` such reads on units with interior cycles costs up to `E` × (0.035-0.07 s). `E`
  is bounded only by the ledger.

**The exposure.**
- A signer able to admit back equivalences (a qualified actor) and many records with entries on such a unit can make
  every brief, inspector call and gate showing slow. That includes Admission's rebuild of a gate core.
- Revision 3h was O(`E` × hops) here. Revision 3i raises the constant per call to the budget.
- The record's "a small multiple" is not supported, and its limits section says the multiple was not measured.

**The bound owed (B1).** One step budget per query, shared across all of that query's searches: per
`_provisional_reliance` call, or per `Support`.
- Every search after exhaustion keeps the linear fast path and otherwise reports its unit as stopped.
- The walk order is already deterministic, so the result stays deterministic.
- A memo per `(unit, rev, cls)` within one `Support` is a cheap complement, not a substitute: distinct revisions
  defeat it.
- Pin it with a cell in which many entries on one adversarial unit stay within a fixed total.

**Owner:** the D4 support builder. The A-8 text in item 16 and the 3i note must then state the bound per query.

## 4. M-oldeq and M-walk3h

**The builder's claim is right.** In 3i, `Cycles` expects `loop` not to be named. The old recursive form was exact
there, so it cannot fail `Cycles` behaviourally. I confirmed this: under the whole `c7441ce3a` `support.py`, with
import shims added for `BUDGET_STOP`, `Cycles`' carrier assertion passes, and the test then errors only at the
`simple_path_hops` import inside its `search` helper.

**M-walk3h** (`e6ca67d78`'s `support.py`, with shims) fails `Cycles` behaviourally: `loop` is named.

**`Ladder` discriminates M-oldeq behaviourally** through its 10-second wall-clock pin (`Overran`, after 100 s,
mostly setup). The zero-step check discriminates only by import under M-oldeq, but it does pin the linear path
against a future regression into the search.

**`BudgetStop` under my whole-file M-oldeq** errors at the same import, because `search` runs before the carrier
assertion. The builder's splice, which keeps `simple_path_hops`, fails it behaviourally on the missing marker.

## 5. The detailing (revision 3i)

**SC-A8-CYC is open, first owner SD-313's owner through A21/S-46.** It appears in:
- the leading items;
- §2.1 (the leading item says "two open (§2.1)");
- §11 item 16, with options (a)-(d), and (c) recommended and built provisionally.

The scope is stated: A-8's attribution on hop graphs with an interior cycle only.

**The withdrawal of the 3h decision is complete.**
- A search for "decided by the D4", "**Decision:", "author chose", "reads §4.4 over" and "not a SERIOUS CHALLENGE"
  in the detailing, `support.py`, `queries.py` and the test module finds only the withdrawal statements.
- One exception: l.139's "not a SERIOUS CHALLENGE" is about item 18's new-subject question, not the cyclic reading.
- The `support.py` docstring now says "provisional … SC-A8-CYC … open".

**Earlier notes are applied.**
- **N3** (recompile brittleness) and **N5** (reserved subjects) are disclosed in §7.1 and item 18.
- **N4:** "by supersession", with `REF_TARGET` as the binding reason.
- **Item 16's precondition** is corrected: "one admitted back hop between two interior revisions … no digest needs
  to recur".
- **N2/N7 salience:** SC-A8-CYC is in the leading items. The "D4 readings" list records that 3h's walk reading was
  not a D4 reading.

**The non-goal edit is within D4 and right as a disclosure, but see N1.** The non-goal now reads "no budget except
A-8's equivalence step budget (revision 3i; an internal constant, provisional under SC-A8-CYC, not a wire or policy
value)". It is the detailing's own non-goal, and the constant belongs to the provisional option being put to the
owner. Calling it "not a policy value" is accurate. Because it affects signed output, the owner's ruling should cover
its value.

**The §10 "Closes when accepted" edit is within D4 and right.** It narrows the build's own closure claim: SC-G2
closes "except SD-313's inspectability on hop graphs with an interior cycle". That removes a claim; it grants nothing.

**N2 (text).** Item 16's budget bullet says "A query makes one call per … read at P". It should state the per-query
bound once B1 is fixed, or until then say that no per-query bound exists.

## Runs (one process at a time; logs in `/tmp/claude-1000/s/893777197565/scratchpad/runs5/`)

| Run | Result |
|---|---|
| `tests.ssds.test_a21_walk_bounds` | Ran 5, OK (337 s) |
| `tests.ssds.test_a21_attribution` | Ran 13, OK |
| M-oldeq (`c7441ce3a` `support.py` plus shims) on `Ladder` | ERROR: `Overran`, 10 s pin |
| M-oldeq on `Cycles` | carrier assertion passed; ERROR at the `simple_path_hops` import |
| M-oldeq on `BudgetStop` | ERROR at the same import |
| M-walk3h (`e6ca67d78` `support.py` plus shims) on `Cycles` | FAIL: `loop` named |
| Differential (`diff2.py`), timing (`budget_time.py`), hash-seed check (`seed.py`) | as reported above |

Mutant sources are in `/tmp/claude-1000/s/893777197565/scratchpad/mut5/`.

## Not examined

- A measured multi-call query. B1 rests on the code path and the per-call timing.
- `test_a21_reliance`, `test_a21_frames`, `test_fitness`, `test_rereview_build`, and the full suite (the
  coordinator's run).
- The execution-trace channel at the budget. It has no cell, as the record discloses.
