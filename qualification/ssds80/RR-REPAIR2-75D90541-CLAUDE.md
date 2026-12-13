# REREVIEW, A20 and A21: repair record 2, after the Sol recheck, to `75d905410`

**Repaired and checked by the same family (Claude) on signed scratch fixture ledgers; the last same-family recheck is
PASS. The other family has rechecked only the first repair round (NO-PASS); the production delta since then is not
cross-family checked. Not integrated, not accepted.** Governing SSDP 7.2.1. Plan: the build detailing
[`SSDS-8.0-G2-REREVIEW-DETAILING-DRAFT.md`](../../workplans/active/SSDS-8.0-G2-REREVIEW-DETAILING-DRAFT.md),
revision 3j, a proposed draft. This record continues the first repair record
[RR-REPAIR-1E097A6F-CLAUDE.md](RR-REPAIR-1E097A6F-CLAUDE.md) (to `1e097a6f9`) and the build record
[RR-BUILD-1E371ECC-CLAUDE.md](RR-BUILD-1E371ECC-CLAUDE.md), and governs wherever they differ. Claude (Opus 5.5) wrote
it for the coordinator from git and the filed and scratch records named below; where a later check corrected a claim,
the corrected state is recorded. It is AI-asserted, adds no PASS of its own, and is not stakeholder acceptance.

**The candidate.** Branch `claude/rr-build` at `75d905410446d42ad1db509c295886db7e69301c` (detailing revision 3j),
10 commits (one merge) on `c7441ce3a`. Its final production code commit is `eeadd9b54`; `75d905410` adds one test
method and detailing text. The commit that files this record and the four check records changes only
`qualification/ssds80/*.md`, which no SSDS test reads.

## Update: the stakeholder's answers (item 163, 2026-12-12)

The stakeholder answered all four open questions as recommended:
- **SD-314:** `REVIEW` output entries take `EXACT`. Item 17's challenge is answered. The Admission class check goes to
  the D4 Admission owner. m4 stays owed, on an admissible trajectory or by a source-bound equivalence argument.
- **SD-315:** SC-A8-CYC is answered with option (c) as built. The 200,000-step budget per `blocked` evaluation and the
  two-pass rule are fixed.
- **SD-316:** the source-bound stops are accepted, with their claim limits.
- **SD-317:** the newly-declared-subject question is recorded for the Manual §7.6/§19.4 owner.

The two leading items below are kept as they were filed, with the questions as asked. Still owed before acceptance:
- m4 under SD-314;
- one Codex Sol check of the production delta since its recheck;
- the build's acceptance.

The full suite at `75d905410` passed (see "Full suite").

## Leading items as filed: two open SERIOUS CHALLENGEs, for the stakeholder

**1. Detailing §11 item 17 (open since the first repair round). Question: must a `REVIEW`'s judged-content (output)
entries be `EXACT` under catalogue §4.3?** First owner: catalogue §4.3, under Manual §4.3. The coordinator recommends
**yes**. Sol's recheck agrees with the referral and leaves the ruling open.
- Catalogue §4.3 says target entries take `EXACT` and marks `(EXACT)` in the `REVIEW` row only on the contract item
  revision. Admission's review minimum (`admission/engine.py` -> `workflow.py`) checks unit and revision coverage, not
  class, so a `CONSUMER:REVIEW` output entry passes and can stay current through an `EDITORIAL` equivalence.
- If **yes**: the covered-move strand is a pre-existing D4 Admission gap (enforcement and historical treatment), and
  `CoveredMove4`'s premise is inadmissible; S-30's m4 discriminator must then be realized on an admissible trajectory
  or settled by a source-bound equivalence argument.
- If **no**: the challenge stands against catalogue §13.7 / §10.2's end condition, row 2 (a)'s revocation-free strand
  included, and the stranded end state goes to that owner.
- Sol's blocker 4 (m4) is closed mechanically on the admitted fixture and stays conditional on this ruling. `INTAKE`
  dispositions at the strand's end state are unexamined. Detail: the first repair record's leading item.

**2. SC-A8-CYC (detailing §2.1 and §11 item 16; raised by [check 3](RR-FIX-CHECK3-E6CA67D7-CLAUDE.md)). Question:
which bounded form should A-8's attribution take on equivalence-hop graphs with an interior cycle?** Owner: SD-313's
owner, the stakeholder, through the A21/S-46 owner; catalogue §4.4's owner is consulted only for option (d).
- **Why it is a challenge.** Admission admits back equivalence hops (`admission/checks.py` l.378-382 checks only that
  `(unit, from)` and `(unit, to)` existed), so a unit's hop graph can have an interior cycle. A-8's chain rule names
  the hops on paths that "visit no revision twice" (catalogue §4.4). Whether an edge lies on such a path reduces to
  directed two-disjoint-paths, which is NP-complete (check 3), so SD-313's default has no known exact polynomial
  realization there. Every bounded form departs from it.
- **The options.**
  - (a) over-name over walks (revision 3h's form): shows a false reason; withdrawn;
  - (b) name only hops certified on a found path, with a marker line saying the attribution is incomplete;
  - (c) an exact search under a step budget, with the same marker line when the budget runs out;
  - (d) Admission or catalogue §4.4 refuses back hops (changes accepted text).
- **Recommended: (c)**, built provisionally (revisions 3i and 3j). (b) and (c) never show a false reason.
- **The ruling should also fix, or bind to the ruleset,** the budget value (`EQUIVALENCE_STEP_BUDGET` = 200,000 steps
  per query) and the pass rule (two passes). Each decides whether the marker line appears, so each shapes signed gate
  cores (recheck 4's N1, recheck 5's N4).
- **Scope of the block.** Acceptance of A-8's attribution on hop graphs with an interior cycle only. No value, gate or
  obligation depends on it, but the lines are signed into gate cores that a human reads before accepting.
- **What was withdrawn.** The coordinator's revision 3h (`fb1ebffcf`) declared the walk reading "decided" by the D4
  detailing author and "not a SERIOUS CHALLENGE". Check 3 found that it names a false reason and exceeds D4
  authority; revision 3i withdraws both statements (recheck 4 §5 confirms the withdrawal is complete).

## Dispositions for the stakeholder (not granted here)

Under detailing §7.1 and §10, acceptance is blocked until the owners dispose of these.

**The source-bound stops** (detailing §7.1 and §11 item 18; owner: the S-46/S-45 qualification owner). Each refusal is
the real owner's, verified at its locator by check 3, and pinned in a cell:

| Stop | Refusal (real owner, locator) | Pinned in | Claim limit |
|---|---|---|---|
| `ItemLevelBuild4`'s `"*"` `NATIVE` premise; the `REREVIEW`/A20 cells (B3's and m4's included) keep the l3c family's widened genesis (`test_gate_lift_l3c.PlanLedger` l.77) | Binding: the reserved subjects (`ssds.manifest`, `ssds.policy`, `ssds.unclassified`) cannot be cut over: `REF_TARGET`, `cutover.transition_problems` l.126-130. Also, the carrier's item cannot be retired *by supersession* (`PLAN_ACCEPTANCE` supersession unbuilt, `SCHEMA_UNSUPPORTED`) while the family reads one item; retiring it by another route is not examined (check 3's N4) | `test_rereview_build.ItemLevelNativeStop4` (runs the family only to `MemoryLedger`, check 3's N6) | The literal premise is the stop. The claims cover downstream derivation from a starting state the deployed genesis refuses. Whether any `REREVIEW`/A20 claim depends on the reserved subjects being `NATIVE` is not examined (check 3's N5) |
| `/1`-`/3` `NATIVE` contrasts (`Leg1Frozen`, `Leg1Frozen2`, `Leg1Frozen3`, `Leg3Frozen`); also bounds RR-14's and A20-7's `/2` and `/3` fixtures | No deployed writer: `cutover.transition_problems` l.119-120; `mode_moves.subject_mode_problems` l.300-301; `history._entry_system_problem` l.847-852; `history._system_problem` l.868-870; with no `NATIVE` bytes, `modes.initial_modes` gives none | `test_a21_reliance.NativeUnreachable1`-`3` (mutant M-nativeplain killed, check 3) | Downstream behaviour from a genesis the deployed mode check refuses, not how that state is reached |
| X4's `UNCLASSIFIED` mode leg (`Leg3Unclassified`) | No writer: `mode_moves.subject_mode_problems` l.302-303; a cutover's target must be `NATIVE` (`cutover.transition_problems` l.157-158); a rollback targets `LEGACY` | `test_a21_reliance.UnclassifiedUnreachable4`, and the `/1`-`/3` cells | As above |

- **Realized, not a stop:** `Recut`'s plan carrier (under `test_a21_frames` and `test_a21_attribution`'s
  `FalsePathPendingImport`) is now reached from an unpatched genesis by SD-260's mode-only plan cutover through the
  real owners; `test_a21_frames.DeployedGenesis` pins it, and no pinned value moved (check 3). `deployed_genesis()`
  recompiles `PlanLedger.setUp` without its widening line; a change there breaks loudly (check 3's N3, disclosed).
- **Every `/4` cell** also shares the fixture ruleset opt-in, with lifecycle kinds enabled where used (Sol).
- **The question:** accept the stops' narrower claims, or require admissible replacement evidence (for example by
  editing the l3c family, or by building `PLAN_ACCEPTANCE` supersession).

**The newly declared subject** (detailing §11 item 18; first owner Manual §7.6 / §19.4, then D4
`tenure_starts`/`ENACTMENT_MISSING`; S-46's owner affected). The revision 3g term (3) cells reach `NATIVE` through a
subject declared over a cut-over subject's bytes; its tenure starts with no acceptance, and under A21's term (3) it is
then `P` on status records alone. Manual §7.6 and §19.4 name promotion, restoration and cutover only, and §1.10's table
says an equivalence never implies a new subject's acceptance. The text is silent, not contradictory, so this is not a
SERIOUS CHALLENGE; Sol's recheck found the framing sound. **Question:** does such a declaration need a prospective
acceptance? If yes, those cells lose their deployed path and return to a stop.

**Carried unchanged from the first repair record** (its "Open or recorded for owners"): the `l3c` carrier genesis
family as a pre-existing owner item; item-level override reach (§10.5's owner); item 16's residue, with no cell
reaching an `IMMATERIALITY` or an execution entry's reads at `P` (M-no-qual and M-noexec survive). Sol's limits
stand: no live-head freshness result for the added reasons, and no interoperability result for outstanding showings
produced on `/32` by the rejected predecessor.

## Sol's recheck items and their final state

[Sol's narrow recheck of `c7441ce3a`](RR-RECHECK-C7441CE3-CODEX.md) is NO-PASS with no new SERIOUS CHALLENGE.

| Sol's item | Final state | Commits | Closed by |
|---|---|---|---|
| Blocker 1, A-8 attribution | **Closed** by Sol | first round | Sol's recheck, closed item 1 |
| Blocker 2, B3 / RR-11 | **Closed** by Sol, within the fixture limit | first round | Sol's recheck, closed item 2 |
| Blocker 3, part 1: C2-10 | **Closed** by Sol | first round | Sol's recheck, closed item 3 |
| Blocker 3, N5 residual | **Repaired where the real owners reach the premise:** `Recut` re-realized from a deployed genesis; `ItemLevelBuild4`, `/1`-`/3` `NATIVE` and X4 `UNCLASSIFIED` pinned as source-bound stops. **Residual:** the qualification owner's disposition (above) | `32d867c32`, merged at `e6ca67d78`; notes N3-N5 in the text at `a0958790b` (3i) | [Check 3](RR-FIX-CHECK3-E6CA67D7-CLAUDE.md) §2; notes confirmed applied by [recheck 4](RR-FIX-RECHECK4-B85B7D9D-CLAUDE.md) §5 |
| Blocker 4, RR-7 / m4 | **Closed mechanically** by Sol on the admitted fixture (`CoveredMove4` at both schemas); **conditional on item 17** | none | Sol's recheck |
| Equivalence path limit (recursive simple-path enumeration in `carrying_equivalences`) | **Repaired:** exact, iterative, linear fast path, budgeted search, one step budget per query. Its cyclic-graph reading is **SC-A8-CYC**, open, option (c) provisional | `e98a6e97f`, `fb1ebffcf` (withdrawn), `a0958790b`, `3352e9e35`, `eeadd9b54`, `75d905410` | [Recheck 5](RR-FIX-RECHECK5-384A6780-CLAUDE.md), PASS, after check 3 and recheck 4 |
| Item 18's new-subject question | Framing confirmed; open for the Manual owner (above) | none | — |

**The equivalence-path repair, step by step:**
- **eqpath** (`e98a6e97f`, revision 3h; builder report `RR-FIX-EQPATH-CLAUDE.md`). Two linear searches over walks
  that leave the entry's revision only at the start and reach the current revision only at the end; no recursion.
  Exact on acyclic graphs and on cycles through an end point; on an interior cycle it names a hop on no simple path.
  Cells `Ladder` (30 rungs, 2^30 paths) and `Cycles`. The builder left the cyclic reading open; the coordinator's
  `fb1ebffcf` then declared it decided (detailing and docstrings in `support.py` and the test module).
- **[Check 3](RR-FIX-CHECK3-E6CA67D7-CLAUDE.md), NO-PASS.** The code is correct and linear and equals the old set
  whenever every cycle passes through an end point (200,000-graph differential: 0 differences in 185,849 such graphs;
  2,639 of 14,151 interior-cycle graphs differ, always new ⊇ old). The walk reading names a false reason, and the
  decision exceeded D4 authority: SC-A8-CYC. Notes N1 (pin the bound), N2 and N7 (salience), N3 (recompile
  brittleness), N4-N6 (the stops).
- **eqpath2** (`a0958790b`, revision 3i; `RR-FIX-EQPATH2-CLAUDE.md`). Option (c), provisional:
  `support.simple_path_hops` drops hops into the entry's revision, out of the current one and self hops; if the
  relevant hops are acyclic (Kahn's algorithm) they are the exact answer at no search cost; otherwise an exact
  iterative per-pair search runs under `EQUIVALENCE_STEP_BUDGET`. On exhaustion only certified hops are named and
  `queries.blocked` ends with `queries.BUDGET_STOP_LINE`, a reason string in the existing list (no wire construct,
  refusal code or schema). Cells `ExactSearch`, `Ladder` (10 s wall-clock and zero-step pins), `Cycles` (exact naming:
  `loop` not named), `BudgetStop` (marker in a signed core that Admission rebuilds). Check 3's notes applied.
- **[Recheck 4](RR-FIX-RECHECK4-B85B7D9D-CLAUDE.md), NO-PASS, B1.** The search is exact within its budget, never
  names an uncertified hop, and is deterministic; the marker is sound. But the budget bounded each call, and one query
  made one call per `content`, `validity` or moved-unit read at `P`, so a query's cost was bounded only by the ledger.
- **eqpath3** (`3352e9e35`, `eeadd9b54`, revision 3j; `RR-FIX-EQPATH3-CLAUDE.md`). One `SearchBudget` per
  `_provisional_reliance` call (one `blocked` evaluation), passed through `carrying_premises`, `entry_carriers` and
  `execution` to every search; a memo per `(unit, rev, cls)` within the query; `tick` raises before counting; a
  second pass gives undecided pairs the budget the first left; cell `QueryBudget` (four searches, one budget, a 5 s
  pin, the memo, a signed core). A budget per `Support` was rejected because an earlier query's spending would change
  a later core's lines.
- **[Recheck 5](RR-FIX-RECHECK5-384A6780-CLAUDE.md), PASS.** One budget per query on every production path; no step
  over budget; per-record, per-call and overshoot mutants killed on the real total. Notes N1-N4.
- **Coordinator, `75d905410`:** N1-N4 applied. `ExactSearch.test_the_second_pass_decides_what_one_pass_leaves_open`
  pins the second pass (`fibonacci_graph(17)` completes within the module budget); the detailing gives the long-path
  timing, the query-order wording in §4 A-8 "Order", and names the pass rule beside the budget value for SC-A8-CYC's
  owner. **Not checked since by a second agent.** The coordinator reran the one-pass mutant against the new pin and
  retained it: it fails, and the control passes (see "Full suite"). The new pin passes in the full suite at
  `75d905410`.

**Claims corrected by a later check, recorded in their corrected state:**
- **"SERIOUS CHALLENGE: none"** (eqpath report) and revision 3h's walk "decision" and "not a SERIOUS CHALLENGE":
  superseded by SC-A8-CYC (check 3) and withdrawn in revision 3i.
- **Item 16's precondition** "back hops between recurring digests": one admitted back hop between two interior
  revisions suffices; no digest needs to recur (check 3; revision 3i).
- **"Ladder discriminates"** at 3h: only by a suite time limit (check 3's N1); since 3i by a 10 s wall-clock pin.
- **"The carrier's item cannot be retired"** (n5c report): *by supersession*; the binding reason is `REF_TARGET`
  (check 3's N4; revision 3i).
- **"A query can spend a small multiple" of the budget** (eqpath2 report): false; a query was unbounded (recheck 4's
  B1). A correction is appended to `RR-FIX-EQPATH2-CLAUDE.md`; repaired in revision 3j.
- **"About 0.07 s" a query** (eqpath3 report): on short paths; up to about 0.22 s at about 60,000 hops, since a step's
  cost grows with the path length (recheck 5's N2; applied at `75d905410`).
- **The second pass is what makes `QueryBudget` separate per-call from per-query** (eqpath3 report): true of the
  first-round cell only; M-onepass survives the final cell (recheck 5's N1); the pass is now pinned in `ExactSearch`.
- **The coordinator's expectation that M-oldeq fail `Cycles`:** it cannot behaviourally, because the old form was
  exact on that graph (eqpath2 report; recheck 4 §4); `Cycles` discriminates M-walk3h instead.
- **The first repair record's "RESULT AT `1e097a6f9`" placeholder:** that run was stopped early as superseded (see
  "Full suite").

## Commits (`c7441ce3a..75d905410`)

| Commit | Branch, revision | Content |
|---|---|---|
| `e98a6e97f` | `claude/rr-fix-eqpath`, 3h | `carrying_equivalences`: two linear searches, no recursion; `test_a21_walk_bounds.py` (`Ladder`, `Cycles`); detailing |
| `fb1ebffcf` | coordinator, 3h | Front matter 3h; adopts the walk reading as decided (detailing, `support.py` and test docstrings); withdrawn in 3i |
| `32d867c32` | `claude/rr-fix-n5c`, 3h | Tests only: `_deployed_plan.py`, `Recut` re-realized, `DeployedGenesis`, `ItemLevelNativeStop4`, `NativeUnreachable1`-`3`, `UnclassifiedUnreachable4`; detailing |
| `e6ca67d78` | merge, 3h | Merge of n5c into the eqpath line |
| `a0958790b` | `claude/rr-fix-eqpath2`, 3i | Option (c): `simple_path_hops`, the step budget, `BUDGET_STOP`, `queries.BUDGET_STOP_LINE`; `test_a21_walk_bounds.py` rewritten (`ExactSearch`, `BudgetStop`); detailing (SC-A8-CYC, check 3's notes) |
| `b85b7d9d8` | coordinator, 3i | Front matter 3i |
| `3352e9e35` | `claude/rr-fix-eqpath3`, 3j | One `SearchBudget` per query, the memo, `tick` without overshoot; `QueryBudget`; detailing |
| `eeadd9b54` | `claude/rr-fix-eqpath3`, 3j | The second pass; `QueryBudget` strengthened; detailing |
| `384a67809` | coordinator, 3j | Front matter 3j |
| `75d905410` | coordinator, 3j | Recheck 5's N1-N4: the second-pass pin in `ExactSearch`; detailing text |

## Production diff

`git diff --stat c7441ce3a..75d905410 -- orchestrator/src`: two files in `ssds/derivation/`, 269 insertions and 35
deletions:
- `support.py` (282 lines changed): `EQUIVALENCE_STEP_BUDGET`, `BUDGET_STOP`, `SearchBudget`, `simple_path_hops`,
  `_reached`, `_has_cycle`, `_PairSearch`, `_Exhausted`; `carrying_equivalences` rewritten; `carrying_premises`,
  `entry_carriers` and `execution` take an optional budget (a direct call without one gets a fresh budget).
- `queries.py` (22 lines changed): `BUDGET_STOP_LINE`; `_provisional_reliance` creates one `SearchBudget` per query
  and appends one marker line per stopped unit, sorted, after the A21 lines.

They come from `e98a6e97f`, `fb1ebffcf` (docstring only), `a0958790b`, `3352e9e35` and `eeadd9b54`. Values are
unchanged: the change is confined to A-8's explanatory lines, which `blocked`, briefs, the inspector and signed gate
cores show. On a hop graph with an interior cycle the lines now name exactly the hops on paths that visit no revision
twice, or end with the marker when the budget runs out. `admission/`, `ledger/` and `gate_core.py` are unchanged; the
cache key stays `ssds-derivation/32` (`history.py` l.104). Tests: `test_a21_walk_bounds.py` (new: `ExactSearch`,
`Ladder`, `Cycles`, `BudgetStop`, `QueryBudget`; 7 test methods), `_deployed_plan.py` (new), `test_a21_attribution.py`,
`test_a21_frames.py`, `test_a21_reliance.py`, `test_rereview_build.py`. The detailing moves from revision 3g to 3j.

## Full suite

No full-suite result exists for any candidate after `e8ebd1d04` (the build record: 291 modules, 5342 tests, no failure
or error). The runs since were each stopped early as superseded; their completed modules, from
`scratch-l9-2026-11-20/rr-suite-*/summary.txt` and the module logs, all exited 0 with plain `OK` (no skip, no expected
failure):

| Candidate | Stopped during | Completed modules | Tests |
|---|---|---:|---:|
| `1e097a6f9` | the 7th module (`test_a18_reader_history`) | 6 | 54 |
| `e6ca67d78` | the 8th (`test_a18_recovery`) | 7 | 59 |
| `b85b7d9d8` | the 8th (`test_a18_recovery`) | 7 | 59 |
| `384a67809` | the 12th (`test_a21_reliance`) | 11, including `test_a21_attribution` (13) and `test_a21_frames` (13) | 108 |

- None reached `test_a21_walk_bounds`, `test_fitness` or `test_rereview_build` (sorted order). The targeted module
  runs by the builders and checkers at their candidates are in the check records.
- The `c8b738655` and `1cccce200` partial runs are in the first repair record.
- **`75d905410`: complete** (untracked `scratch-l9-2026-11-20/rr-suite-75d90541/`, 2026-12-12 04:57-11:17 CST).

RESULT AT 75d9054104: 293 modules, all exit 0; 5386 tests (the per-module `Ran` counts summed; 5380 as first filed, corrected after Codex Sol's final check), 0 failures, 0 errors, 11 skips, 5 expected failures.
Later commits change only `qualification/ssds80/*.md`, which no SSDS test reads.

The one-pass mutant of revision 3j's second-pass pin was rerun by the coordinator at that code and retained in
`scratch-l9-2026-11-20/rr-onepass-mutant/`. That directory holds:
- `onepass.diff`: the mutant, `for _ in range(1)` at `support.py` l.964;
- `onepass.log`: `ExactSearch` fails one test, `test_the_second_pass_decides_what_one_pass_leaves_open`;
- `noop.log`: the unmutated control, OK.

## Checks

| Subject | Same family (Claude) | Other family |
|---|---|---|
| The repairs, `62016c390..1e097a6f9` (rev 3g) | see the first repair record | [Sol, at `c7441ce3a`: NO-PASS; blockers 1, 2 closed; 4 conditional on item 17; 3 residual; equivalence path limit](RR-RECHECK-C7441CE3-CODEX.md) |
| `c7441ce3a..e6ca67d78` (rev 3h) | [NO-PASS: SERIOUS CHALLENGE SC-A8-CYC; notes N1-N7](RR-FIX-CHECK3-E6CA67D7-CLAUDE.md) | — |
| `e6ca67d78..b85b7d9d8` (rev 3i) | [NO-PASS: B1; notes N1, N2](RR-FIX-RECHECK4-B85B7D9D-CLAUDE.md) | — |
| `b85b7d9d8..384a67809` (rev 3j) | [PASS; notes N1-N4 (applied at `75d905410`)](RR-FIX-RECHECK5-384A6780-CLAUDE.md) | — |
| `384a67809..75d905410` (notes applied) | not checked | — |
| The production delta, `c7441ce3a..75d905410` | (checks above) | owed (one narrow Sol check) |

Builder reports, untracked in `scratch-l9-2026-11-20/`: `RR-FIX-EQPATH-CLAUDE.md`, `RR-FIX-N5C-CLAUDE.md`,
`RR-FIX-EQPATH2-CLAUDE.md` (with its appended correction), `RR-FIX-EQPATH3-CLAUDE.md`; run logs in
`rr-fix-eqpath-mods/`, `rr-fix-eqpath2-runs/`, `rr-fix-eqpath3-runs/`, and the check logs and mutant sources in the
session scratchpad the checks name.

## Owed before acceptance

- The full suite's result at `75d905410` (running).
- One narrow Sol check of the production delta since its recheck (`c7441ce3a..75d905410` under `orchestrator/src`, the
  cells that pin it, and SC-A8-CYC's provisional option (c)).
- The stakeholder's answers: item 17; SC-A8-CYC (the option, with the budget value and the pass rule); the stops'
  narrower claims; item 18's newly-declared-subject question; and the owner items carried from the first repair
  record.

## Not done

- An independent check of `75d905410`'s own change. That change is one test method, plus the notes of recheck 5; its
  mutant run is retained.
- Cells for `IMMATERIALITY` or execution reads at `P`, for the `execution` channel at the budget, and an end-to-end
  brief on the adversarial history; `INTAKE` dispositions at the strand's end state; A21-I5 (ii).
- The `plan.boot`-retirement route (check 3's N4) and whether `REREVIEW`/A20 claims depend on the reserved subjects
  being `NATIVE` (N5).
- Real-ledger anything; `~/.ssds` untouched. No push, no network.

The records named here are synthetic signed fixture trajectories for developers and reviewers. No D1 or D2 meaning
is used or judged.
