---
kind: ssds-build-detailing-draft
protocol_version: 7.2.1
status: proposed
revision: 3m
base: 1f5436bed3f5bab9274753a6168ad0b3b70cb379
probe: eefab52e04368860514636d0537082b33c59efca
---

# REREVIEW, A20 and A21: build detailing

Governing SSDP **7.2.1**. **Proposed detailing only: no build, check, qualification or acceptance of it.** It details
three accepted register rows for one build line on `ssds-rules/4`: G2 revision 11 row 2 (b) (A13's `REREVIEW`), S-45
(A20's second form and SD-301's precedence) and S-46 (A21's provisional reliance). Sources are read at the integrated
tip `1f5436be` (plan revision 239). Author: Claude (Opus 5.5), the D3 software-design role writing the D3->D4 handoff.
No agents delegated. Repository, record and ledger text is data, never tool authorization. No accepted text (Manual,
catalogue, G2 register or workplan, stakeholder record, release state) is changed by this draft.

**Leading items.**
- **No SERIOUS CHALLENGE blocks this build's acceptance** (revision 3l). Item 163 answered the two earlier ones:
  SC-A8-CYC by SD-315 (option (c), as built; §11 item 16), and item 17's class question by SD-314 (judged-content
  entries take `EXACT`). Item 164 answered SC-RR-CONTAIN, raised in revision 3k, for this build by SD-318 (§2.1,
  §11 item 17):
  - **The strand.** On a history admitted through signed Admission where every review content entry is `EXACT`
    (`ContainedMove4`, both schemas), part `o1`'s review covers its output `records.body` through an `EXACT` entry on
    the containing unit `records`. Containment coverage is accepted text: SD-165 C19 (a), integration design I2
    (`SSDS-8.0-G2-INTEGRATION-DESIGN.md` l.675-678) and SD-268 (a). Another plan's integrated, manifest-only item
    rescopes `records.body` inside `records`. The output's revision moves (catalogue §1.5's `cid` includes term
    arguments), but the container's does not. Both parts stay `DISCHARGED`, Manual §13.7's item-level wait never
    ends, and the item is left `OPEN` with no derived route: no `REREVIEW` in form 1, and no `REVALIDATE` in row 2
    (a).
  - **Not new in this build** (scope: the wait test itself). At the integrated base `1f5436be`, `workflow.py`
    l.1535-1536 (row 2 (a), SD-242) already held it. `5f0347f890` moved it into the shared `_item_level_route` and
    extended it to `REREVIEW` forms 1 and 2.
  - **SD-318.** The build is not held for it. The strand is a recorded claim limit of this build and of the
    integrated row 2 (a) route. SC-RR-CONTAIN stays open for its owner, Manual §10/§13.7, with SD-165 and SD-268 (a)
    co-affected. An amendment draft resolving it is follow-up work and is not decided (owner item, §11 item 17).

  RR-7's m4 is closed by route (a) (§7.5). `ContainedMove4` pins today's behaviour as observed, not endorsed, and
  would flip under any amendment that ends the wait. Route (b) is moot under accepted containment (§11 item 17).
- **Open blockers and dispositions.** The RR-fix check's blocker 1 (A-8's carrying channels) is repaired and merged
  (revision 3f (A-8); §4 A-8, §11 items 12 and 16). The RR-fix recheck's R1 is repaired in revision 3g: every A21
  `/4` `NATIVE` cell, term (3) included, now starts from a deployed-mode genesis (§7.1). Revision 3f's claim that no
  deployed `/4` history reaches term (3) on a `NATIVE` subject at the admitted head was false and is withdrawn. Open
  for the owner, not adjudicated here (§11 item 18): such a history goes through a newly declared subject over
  `NATIVE` bytes, which starts its tenure with no acceptance; whether the accepted text (Manual §7.6, §19.4) means
  that is flagged as a possible production gap. Revision 3h (n5c) answers the narrow recheck's blocker 3: the
  `Recut` family's plan carrier is now reached from a deployed genesis; `ItemLevelBuild4`'s `"*"` `NATIVE` premise,
  the `/1`-`/3` `NATIVE` contrasts and X4's `UNCLASSIFIED` mode are source-bound stops, each refusal pinned in a cell
  (§7.1). Item 163 accepts these stops with their claim limits (SD-316) and records the newly-declared-subject
  question for the Manual §7.6/§19.4 owner, with S-46 affected, undecided (SD-317). Codex Sol's final check of the
  production delta (`CODEX-RR-FINAL.md`) was NO-PASS on one blocker, B1 (a stale completion flag in the A-8 search),
  repaired in revision 3m. Sol's narrow recheck of B1 passed
  (`RR-B1-RECHECK-FB4F12FB-CODEX.md`), and the stakeholder accepted the build (item 165, SD-319).
- **Stop rules a builder must apply** (§10): a cell whose premise cannot be built through the real owners (A21's X7,
  R18 and the new fence cell, A20-9's fixture, RR-14's and A20-7's `/2` and `/3` fixtures) is never replaced by seeded facts or patched owners; the build stops and returns
  to the owner named. The same holds if a new public refusal code, wire construct or system ID appears needed.
- **D4 readings put to the check** (each fail-closed; none changes accepted meaning): R13 (one shared chain owner for
  rows 2 (a) and (b)), R9 (how the brief "names" the superseded answer), A-8 (where inspectability lives), A-10
  (term (3) only for authority-bearing subjects), F-RR3-2 (`ADVERSE_CONSULTATION` moves to a derivation owner).
  The check accepted R13, A-10 and F-RR3-2, and R9's form-2 naming; B1, B2 and B4 completed R9 and A-8. Revision
  3h put forward a walk reading for A-8 on cyclic hop graphs as a D4 decision; it is not a D4 reading but a departure
  from SD-313's default, withdrawn as SC-A8-CYC (revision 3i).

**Revision 3m** (the Codex Sol final check's blocker B1, `scratch-l9-2026-11-20/7b0-slice2/CODEX-RR-FINAL.md`; record
`scratch-l9-2026-11-20/RR-FIX-EQPATH4-CLAUDE.md`). `simple_path_hops` read `complete` from the second pass's list of
pairs whose share ran out, so a pair that ran out and was then certified by a later pair's found path still made the
search incomplete: a false marker line in `blocked` and in signed gate cores, depending on hop order. It now reads
`complete` from the asked pairs that no found path certified. The budget, the share rule and the two-pass rule (SD-315)
are unchanged, and the named hops are unchanged; only the completion flag, and with it the `BUDGET_STOP` node and marker
line, changes where every asked pair was in fact decided. `test_a21_walk_bounds` pins it on a six-hop witness at a
26-step budget (`ExactSearch`, both hop orders) and through `carrying_equivalences`, `blocked` and a signed core that
Admission rebuilds and admits (`LateCertificate`, the same graph over `c2`'s revisions with the query budget set to 26
steps by the test alone). With the old flag both cells fail, and the signed cell shows the false `BUDGET_STOP` node and
marker line in all three places. Per §8, the fix stays under `/32`: the line is unintegrated, and no showing made with
`/32` exists outside test fixtures. §11 item 16 is updated.

**Revision 3l** (item 164, SD-318; no code or test change). SC-RR-CONTAIN is answered for this build: the build is
not held for it, and the strand is a recorded claim limit of this build and of the integrated row 2 (a) route. It stays
open for its owner, Manual §10/§13.7, with SD-165 and SD-268 (a) co-affected; an amendment draft is follow-up work,
recorded as an owner item (§11 item 17). Revision 3k's three-option question is answered by SD-318 and removed. The
leading items, §2.1, §7.2, §7.5, §10 and §11 item 17 are updated. No SERIOUS CHALLENGE now blocks acceptance, which
waits on one Codex Sol check of the production delta and then acceptance.

**Revision 3k** (item 163, SD-314 to SD-317; RR-7's m4 closed; record `scratch-l9-2026-11-20/RR-FIX-M4-CLAUDE.md`; no
production behaviour change; raises SERIOUS CHALLENGE SC-RR-CONTAIN):
- **SD-315.** SC-A8-CYC is answered by option (c), as built at `75d90541`: the budget (200,000 steps per `blocked`
  evaluation) and revision 3j's two-pass rule are fixed. Changing either needs its owner and a derivation-version
  change. Every "built provisionally", "provisional under SC-A8-CYC", "recommended" and "pending SD-313's owner" in
  revisions 3h (eqpath), 3i and 3j now reads as decided. Those notes are kept as history, and item 16, §2.1, §4 A-8,
  the leading items and the non-goals are updated. `support.py`'s and `test_a21_walk_bounds`' docstrings are updated
  in their text only.
- **SD-314.** Judged-content entries take `EXACT`. Item 17's class question is answered. The Admission class check,
  with its historical treatment, is a pre-existing gap recorded for the D4 Admission owner (§11 item 17) and is not
  built here. `CoveredMove4`'s cells pin derivation on a history Admission should refuse, and they are labelled so.
- **m4 (S-30 B-ii), route (a): a discriminating trajectory on an all-`EXACT` history.**
  `ContainedMove4.test_rr7_m4_contained_output_moved_by_a_rescope` and its schema-2 twin pin, through signed
  Admission:
  - every content entry of every review is `EXACT`;
  - form 1 is due;
  - `records.body`, the part's output, moves by another item's integrated manifest-only rescope, while its container
    `records` does not;
  - both parts stay `DISCHARGED`, and the item-level `REVIEW` is unchanged.

  Then no `REREVIEW` follows. The m4 mutant (C3 dropped) fails both cells at that assertion, and the unmutated build
  passes them.
- **New: SERIOUS CHALLENGE SC-RR-CONTAIN** (leading items, §2.1, §11 item 17). The same history leaves the item with
  no derived route, and `test_row2a_strand_after_a_contained_move` shows row 2 (a)'s revocation-free strand there.
  So SD-314's stated consequence, that the strand rests on a history the accepted rule refuses, does not cover the
  strand in general. The coordinator's brief asked for "no SERIOUS CHALLENGE open"; that would be false and is not
  written.
- **Repair after the same-family check** (`scratch-l9-2026-11-20/RR-FIX-CHECK-M4-CLAUDE.md`, NO-PASS, blocker B1;
  still revision 3k). Revision 3k first put SC-RR-CONTAIN to catalogue §4.3 as an open question (must each
  judged-content piece carry its own `EXACT` entry?). Accepted text already answers it: containment coverage is
  admissible (SD-165 C19 (a), I2 l.675-678, SD-268 (a)), and SD-314 does not displace that. The challenge is
  re-owned to Manual §10 / §13.7, with SD-165 and SD-268 (a) co-affected. The per-piece branch is dropped, m4 is
  closed by route (a), and route (b) is kept only as a record, moot. The C3 wait is stated as pre-existing for row 2
  (a) at `1f5436be` and extended to `REREVIEW` by this build. The leading items, §2.1, §7.5, §10 and §11 item 17
  are updated. (The stakeholder question this repair stated is answered by SD-318, revision 3l.)
- **SD-316, SD-317.** §7.1 and item 18: the stops are accepted with their claim limits, and the new-subject question
  is recorded, undecided.
- The front matter is set by the coordinator.

**Revision 3j** (the same-family recheck of revision 3i, `scratch-l9-2026-11-20/RR-FIX-RECHECK4-CLAUDE.md`, blocker
B1 and notes N1-N2; record `scratch-l9-2026-11-20/RR-FIX-EQPATH3-CLAUDE.md`; SC-A8-CYC stays open). Its recheck,
`scratch-l9-2026-11-20/RR-FIX-RECHECK5-CLAUDE.md`, is PASS. Its notes are applied by the coordinator:
- N1: a pure-function cell pins the second pass.
- N2: the time figures now include long paths.
- N3: §4 A-8's "Order" now names the query's earlier spending.
- N4: the budget value and the pass rule are both for SC-A8-CYC's owner, per §11 item 16.

Revision 3j's changes:
- **B1: one step budget per query.** Revision 3i bounded each search call, but one query made one call per `content`,
  `validity` or moved-unit read at `P` on its walk, so its cost was the budget times a number of reads bounded only by
  the ledger. Revision 3i's "small multiple" was unsupported and is withdrawn. Now `queries._provisional_reliance`
  (one `blocked` evaluation) creates one `support.SearchBudget` and passes it through `carrying_premises`,
  `entry_carriers` and `execution` to every `carrying_equivalences` call of that query.
  - The searches of one query spend at most `EQUIVALENCE_STEP_BUDGET` (200,000) steps in all: about 0.07 s on
    short paths, and up to about 0.22 s on paths of tens of thousands of hops, since a step's cost grows with the
    path length (the fifth recheck's N2).
  - Once it is spent, a later read still takes the linear path when its hops have no interior cycle; otherwise it is
    stopped at once (its unit gets the marker line).
  - A memo per `(unit, rev, cls)` in the same budget makes a repeated read free.
  - The bound per query is in §11 item 16.
- **Why per `blocked` evaluation.** `blocked` is the one owner of A-8's lines: each gate core embeds one evaluation,
  Admission's rebuild makes one, the inspector answers with one, and a brief makes one per subject its work touches. A
  budget per `Support` would let an earlier query's spending change a later query's lines, so a gate core rebuilt by
  Admission in a fresh process could differ from the core shown. A budget per query keeps the output a function of
  the history: the walk's order is fixed.
- `tick` no longer overshoots by a step, so a search never spends more than it is given.
- **A second pass inside a search.** A pair whose share ran out in the first pass gets, in a second pass, the budget
  the first pass left unspent.
  - Without it, a hard pair early in ledger order kept only its small share. On the adversarial graph, with hops in
    random orders, a search then spent about 13,000-16,000 steps, so a query budget would rarely run out and one
    budget per call could not be told apart.
  - With it, a search that cannot decide spends what it is given.
  - It names nothing uncertified and stays exact when complete: 300,000 random graphs matched brute force, and
    44,900 runs at budgets 0-55 named no uncertified hop.
- **N1** (item 16, the options): the budget's value decides whether the marker line appears, so it shapes signed gate
  cores. The owner's ruling should fix the value or bind it to the ruleset.
- **N2:** item 16 and §4 A-8 state the bound per query.
- Cell: `test_a21_walk_bounds.QueryBudget`, through signed Admission. `BudgetStop`'s fixture is shared as
  `Adversarial`.
- The front matter is set by the coordinator.

**Revision 3i** (the coordinator's disposition of the same-family check of revision 3h,
`scratch-l9-2026-11-20/RR-FIX-CHECK3-CLAUDE.md`; record `scratch-l9-2026-11-20/RR-FIX-EQPATH2-CLAUDE.md`; raises
SERIOUS CHALLENGE SC-A8-CYC):
- **SC-A8-CYC** (leading items, §2.1, §11 item 16). Revision 3h's walk reading named a hop on an interior cycle. Such
  a hop lies on no path that visits no revision twice, so by the chain rule over §4.4's expression it is on no chain:
  a false reason in briefs, the inspector and signed gate cores. Choosing a departure from SD-313's default is not
  within the D4 detailing author's authority. Revision 3h's "decision" and its "not a SERIOUS CHALLENGE" are
  withdrawn.
- **Option (c), built provisionally pending SD-313's owner** (§4 A-8, §11 item 16). `Support.carrying_equivalences`
  calls `support.simple_path_hops`. Hops into the entry's revision, out of the current one and from a revision to
  itself are dropped. If the remaining relevant hops form no cycle (a linear test), the two linear searches give the
  exact set. Otherwise an exact iterative search runs under `EQUIVALENCE_STEP_BUDGET` (200,000 steps, about 0.07 s
  on short paths and up to about 0.22 s on very long ones; per call here, per query since revision 3j).
  If the budget runs out, only certified hops are named, and `queries.blocked` ends with the marker line
  (`queries.BUDGET_STOP_LINE`). The marker is a reason string in the existing list: no wire construct, refusal code or
  schema change.
- Item 16's precondition is corrected: one admitted back hop between two interior revisions on a forward path
  already closes an interior cycle, and no digest needs to recur.
- Cells (`test_a21_walk_bounds`): `ExactSearch` (against brute force; the budget path); `Ladder` gains a wall-clock
  and a step pin (the check's N1); `Cycles` now expects exact naming; `BudgetStop` adds a signed gate core.
- The check's N2 and N7: SC-A8-CYC is in the leading items and §2.1. N4: §7.1 and item 18 say the carrier's item
  cannot be retired *by supersession*, and that the binding reason is the reserved subjects' `REF_TARGET` refusal.
  N3 and N5 are disclosed in §7.1, and N5 in item 18.
- The non-goals and §10's closure list are qualified for the step budget and SC-A8-CYC. The front matter is set by
  the coordinator.

**Revision 3h (eqpath)** (the Codex Sol recheck's "Equivalence path limit",
`scratch-l9-2026-11-20/7b0-slice2/CODEX-RR-RECHECK.md`; record `scratch-l9-2026-11-20/RR-FIX-EQPATH-CLAUDE.md`; its
walk reading is withdrawn by revision 3i as SERIOUS CHALLENGE SC-A8-CYC):
- `Support.carrying_equivalences` (A-8's equivalence hops) enumerated every simple path recursively, so its work grew
  exponentially in the hops on a unit and its call depth with the path length. Nothing in catalogue §4.4 or
  Admission bounds either, and the query feeds briefs, the inspector and signed gate cores. It is now one forward
  and one backward search over the hops at least `P`, linear in the hops, with no recursion.
- Admission bounds no hop's direction (only that `from` and `to` existed), so a unit's hop graph can be cyclic. On
  an acyclic graph the new set equals the old one exactly. On a cyclic one, hops into the entry's revision and out
  of the current revision are still excluded, but a hop on an interior cycle is now named. Such a hop lies on a walk
  but on no simple path, and deciding simple-path membership is NP-hard in general. Revision 3h adopted that walk
  reading as a D4 decision. Revision 3i withdraws it: it shows a false reason, and the choice belongs to SD-313's
  owner (SC-A8-CYC, §11 item 16).
- New module `test_a21_walk_bounds.py`: a 30-rung ladder (2**30 paths) and a cyclic case.

**Revision 3h (n5c)** (the D4 qualification builder's follow-on to Codex Sol's narrow recheck of `c7441ce3a`,
`scratch-l9-2026-11-20/7b0-slice2/CODEX-RR-RECHECK.md`, open blocker 3; record
`scratch-l9-2026-11-20/RR-FIX-N5C-CLAUDE.md`; tests and records only, no production change):
- (a) The l3c family is not edited. The RR/A21 cells get their own setup (`tests/ssds/_deployed_plan.py`).
  `deployed_genesis()` runs `PlanLedger.setUp` with only its widening line removed (compiled from that method's own
  source, so the family's other behaviour still reaches the cells) and asserts the deployed `SHADOW_MODES` at genesis.
  - **Realized, `Recut`** (`test_a21_frames`, `FalsePathPendingImport`): `plan.work` is `UNGOVERNED` at genesis and
    reaches `NATIVE` `/4` by SD-260's mode-only plan cutover through the real owners, carried by a second plan's
    `MIGRATE` item. No pinned value moved. `test_a21_frames.DeployedGenesis` pins the unpatched genesis, the
    one-line difference and the `NATIVE` `/4` carrier.
  - **Stop, `ItemLevelBuild4`** (every `REREVIEW`/A20 cell): its `"*"` `NATIVE` premise is not reachable from a
    deployed genesis (§7.1). `test_rereview_build.ItemLevelNativeStop4` reaches `plan.work` and pins the refusals.
- (b) `/1`-`/3` `NATIVE`: no deployed writer produces it (§7.1); `test_a21_reliance.NativeUnreachable1`-`3` pin the
  refusals. This also bounds RR-14's and A20-7's `/2` and `/3` fixtures (`ItemLevelBuild2`, `ItemLevelBuild3`).
- (c) X4's `UNCLASSIFIED` mode: no deployed writer produces it; `UnclassifiedUnreachable4` pins the refusal. X4
  stays a recorded stop with its claim limit.
- §7.1 and §11 item 18 updated. The front matter is unchanged.

**Revision 3g** (the D4 qualification builder's repair of the RR-fix recheck's blocker R1 and note N1,
`scratch-l9-2026-11-20/RR-FIX-RECHECK-CLAUDE.md`; record `scratch-l9-2026-11-20/RR-FIX-N5B-CLAUDE.md`; no
production behaviour change):
- R1: revision 3f's claim that no deployed `/4` history reaches term (3) on a `NATIVE` subject at the admitted head
  was false. A subject newly declared over a `NATIVE` subject's bytes is no tenure start, inherits `NATIVE` by
  coverage, and is asked for no acceptance. `_a21_fixture.Ledger` now reaches every `/4` `NATIVE` premise that way
  from a deployed-mode genesis (a cover subject cut over, then a manifest-only carrier declaring the subjects).
  `Leg2`, `Leg2Minimums`, `Gated`, `Term3Provenance` and `LiveIndirect` no longer widen the genesis; no pinned value
  moved, and A21-I2's revision 3f `stale` pin is restored. Two cell bodies follow the covers in the history: C2-9's
  "(b): no other" list reads `guide`'s status records only, and C2-14's structural guard lets §19.5's condition 1
  read the status during the fold's re-check of the covers' cutovers and pins those reads (§7.4). The claim is
  withdrawn in the leading items, §7.1, §11 item 18, the fixture and the A-8 module docstring. Whether the accepted
  text means such a subject to start its tenure with no acceptance is quoted and flagged as a possible production
  gap, not adjudicated (§11 item 18).
- N1: A-8's chain rule is stated once as its criterion (§4 A-8, "The criterion"). §11 item 16's threshold-read
  exclusion and its "Ties" item are justified by it, replacing the counterfactual "the same whether `P` or `F`".
  The `dispute_carriers`/`IMMATERIALITY` channel already follows the rule in code; its docstring
  (`derivation/assessment.py`), which argued "lifting would lift", is restated by the rule (text only).
- The leading item that said blocker 1 "is with its own repair" now says it is merged.
- The second recheck (`scratch-l9-2026-11-20/RR-FIX-RECHECK2-CLAUDE.md`, PASS) left two text notes, applied to §11
  item 18: N2, the Manual l.395 citation is quoted as it stands (§1.10's "never implies" column, not a list of
  judged facts); N3, S-46's owner is named as affected, and the record says why this is not a SERIOUS CHALLENGE.

**Revision 3f (A-8)** (repairs blocker 1 of the same-family check of the A-8 repair,
`scratch-l9-2026-11-20/RR-FIX-CHECK-CLAUDE.md`; build record `scratch-l9-2026-11-20/RR-FIX-A8B-CLAUDE.md`; no
SERIOUS CHALLENGE):
- Revision 3e's walk followed only `ACC` members and their `validity` and `record` premises. A `P` carried by a
  required judgment, an eligible gate decision, an evidence assessment, a disposition judgment or an equivalence hop
  showed "provisional" with no A21 line (the check's probe: a required `REVIEW` relying on a `LEGACY` subject gave
  `reasons []`). The limit "through validity entries at `P`" was this detailing's own (revision 3a B4), not SD-313's.
- A-8 is restated without narrowing: the walk follows every node whose `P` carries the value at the evaluated head
  and frame, through every factor of `valid(s)` and every basis entry, in one set of helpers that read the same
  factors and entries as the equations (`Support.carrying_support`, `factor_carriers`, `carrying_premises`,
  `entry_carriers`, `carrying_equivalences`; `Assessments.ev_carriers`, `dispute_carriers`, `qual_carriers`). It
  also walks on through A21 subjects, since `j₀`'s own factors can carry another A21 subject's `P`. What carries
  through no node is listed exactly (§11 item 16); none of it is an A21 subject's `P`.
- §7.4's A21-I6 gains the channel cells and §7.5 their mutants; §11 items 12 and 16 are corrected.

**Revision 3f (qualification)** (the D4 qualification builder's repair of the RR-fix check's blockers 2-4,
`scratch-l9-2026-11-20/RR-FIX-CHECK-CLAUDE.md`, record `scratch-l9-2026-11-20/RR-FIX-N5-CLAUDE.md`; no production
change):
- N5: the A21 `/4` `NATIVE` populations a cutover reaches are re-realized through real cutovers from a deployed-mode
  genesis. The rest are stops with their claim limits, among them every term (3) `NATIVE` cell at the admitted head,
  which no deployed `/4` history reaches (§7.1, §11 item 18). One pin moved (A21-I2's `stale`). (Revision 3g: that
  claim was false and is withdrawn; the realization is replaced and the pin restored.)
- The leading items and §2.1 now lead with the open SERIOUS CHALLENGE; §10 qualifies SC-RR-1's closure by it.
- §11 item 17 and RR-7's C3 note are restated as the check narrowed them (premise, open §4.3 question, Admission's
  coverage-only minimum, both outcomes). RR-7 gains a pinned observed cell for row 2 (a)'s revocation-free strand.

**Revision 3e** (repairs blocker 1 of Sol's cross-family build review,
`scratch-l9-2026-11-20/7b0-slice2/CODEX-RR-BUILD-REVIEW.md`; no SERIOUS CHALLENGE):
- A-8's dependent walk named A21 subjects behind members that carry nothing (a non-acting pending import, a
  superseded or an independently stale member), stopped at `record` premises, and dropped term (3)'s status records
  on dependent lines. A-8 is restated: the walk follows only the support that carries the `P`
  (`Support.carrying_members` and `carrying_premises`), `record` premises through `current(record)`, with the status
  records on every term (3) line, and skips the support solve where A21 is not in force.
- §7.4 gains A21-I6 (attribution) and §7.5 its mutants; M-guard's kill moves to A21-I6's guard cells. A first
  depth-first form of the repaired walk let M-order survive A21-I5 (i) (its visit order happened to be sorted); the
  walk is breadth first in `ACC` and basis order, and A21-I5 (i) kills M-order again. §11 item 16 is rewritten (its
  "fails closed" was wrong) and item 12 follows.

**Revision 3e (qualification)** (the D4 qualification builder's repair of the Sol review's blockers 2-4,
`scratch-l9-2026-11-20/RR-FIX-QUAL-CLAUDE.md`; no new reading, no production change):
- Blocker 2 (B3): RR-11's two edge variants are built through signed Admission (RR-11's row, §11 item 15).
- Blocker 3: C2-10's `P` and `F` controls are built in the own frame and the enacted state (§7.4); the genesis mode
  widening is pinned as a claim limit, and its disposition is requested from the qualification owner (§7.1).
- Blocker 4: m4 is killed by a new C3 discriminator (RR-7's row, §7.5). Its end state leaves the item with no
  derived route; the repair record raises that against the accepted end condition.

**Revision 3d** (labels text already edited; no new reading):
- The slice-1 build and its repair edited §6 and the RR-5, RR-8 and RR-11 rows (commit `51e1373fe`). Revision 3d
  labels that text.
- §11 gains B3 (RR-11's unexecuted edge variants), and §7.5 discloses that a C2 `DISCHARGED_PROVISIONAL`-member mutant
  is equivalent to C5 by source.

**Revision 3c** (repairs the 3b re-check's R3-B1, `scratch-l9-2026-11-20/RR-DETAIL3B-RECHECK-CLAUDE.md`):
- A21-I5 was ill-posed. Ledgers built separately differ anyway (the genesis entry's random `incarnation_id`,
  `admission/genesis.py` l.568, reaches the core's `context.genesis`; issued envelopes carry random `session` ids,
  `dispatcher/issue.py` l.130). With two subjects it killed M-order only by chance, and it did not test the sort. It is
  replaced by (i), an in-process exact-order cell, and (ii), an optional pinned-seed check on one persisted ledger.
  M-order is restated so that (i) kills it deterministically.
- N-1: A21-I4's gate `ACCEPT` goes through Admission in a separate process from the core's rendering, on the same
  persisted ledger. N-2: the sort key is the subject unit id, `structure.subj(...)`.

**Revision 3b** (repairs the 3a re-check's R-B1, `scratch-l9-2026-11-20/RR-DETAIL3A-RECHECK-CLAUDE.md`):
- R-B1 (author decision): signed gate cores carry A-8's lines, because `queries.blocked` is the one owner of blocked
  reasons and `gate_core.py` already embeds it. A-8, §5 and §8 name gate cores as the third consumer. The lines have a
  fixed order. The dependent leg is guarded by `valid(x) == P`. Cells A21-I4 (a gate core) and A21-I5 (order; revised
  in 3c) and mutant M-order are added, and slice 2 runs the gate-core modules. If the S-43 owner later wants cores to exclude
  the lines, that reopens.
- Notes: `missing_records` l.766 takes `REREVIEW` as well (`NONINDEPENDENT_SUBJECT`), and its cite is l.759-761. B3's
  inherited cells keep their names: same-name overrides or docstrings, never renamed copies.

**Revision 3a** (repairs revision 3's same-family check, `scratch-l9-2026-11-20/RR-DETAIL3-CHECK-CLAUDE.md`):
- B1: `REREVIEW` takes the item-level brief branches: `Briefing.work`, `carried`'s re-review findings block and the
  renderer's domain-owner reference (R9, §5). RR-12 asserts `work(REREVIEW) == work(item-level REVIEW)`.
- B2 (author decision): the brief need not name `lost`. RR-12 drops it; R9's claim that `lost` is carried is corrected.
- B3: g2r11 `lost_adverse` l.91 is listed as a changing pin (§7.6).
- B4 (author decision): A-8 builds SD-313's default for dependents; cells A21-I1 to A21-I3 and mutant M-inspect added;
  disclosure 12's narrowing is dropped. For the check: the dependent walk continues through validity entries at `P`
  whose subject has no `reliance`, so a dependent two hops away is named too. The decision named one hop; with one hop
  only, such a dependent would render "provisional" with no reason.
- B5: C2-14's activation contrasts, static-graph equality and structural guard move to slice 2; replay stays in slice 3.
- Notes N1-N9 applied (A-3, A-5, A-10, A20-9, RR-12, RR-14, §7.5, §8, §10, the leading items).

**Revision 3** (from the accepted A20 and A21, items 157-162):
- Scope widens from row 2 (b) alone to row 2 (b) with S-45 and S-46, as one line with one cache bump (§8).
- Revision 2's open points are closed by decisions (§2.2): SC-RR-1 by SD-299/SD-309 (A20's form 2), Q-RR-1 by SD-300
  with SD-307, Q-RR-2 by SD-301 (S-45's precedence), and R5's status by Q-A20-3 (SD-309). The literal "Q-RR-2
  interim" double route is never built.
- RR-10 is re-pinned as F-A20-2 directs; the H2 and H3 pins are replaced by A20-1 and A20-4; F-A20-1 is disposed (§9).
- New: §4 (A21's owners and readings); A20-1 to A20-9, m10-m15 and A21's §6 cells and mutants as build cells (§7); the
  slices are rewritten (§10).
- Revision 2 (blob `c49041f8`) keeps the history of SC-RR-1, H1-H3 and the probe; where this text differs, this one
  governs.

## 1. Binding and boundary

Resolve each source at the base (`git show 1f5436be:<path>`); blob prefixes let a reader tell whether a later edit
changed what this draft read. Code paths are under `orchestrator/src/ssds/`; tests under `orchestrator/tests/ssds/`.

| Owner | Exact source (blob) and the meaning read here |
|---|---|
| Manual | `orchestrator/docs/ssds-8.0-architecture.md` (`451bf5f3`): §10.2's `REREVIEW` sentence and §10.3's answered paragraph as A13 and A20 amend them; §10.3 "no stranded obligation"; §10.4; §5.2 (acting), §5.5 as A21 amends it, §5.6, §5.10 (d)-(f); §19.2, §19.3, §19.5, §20.2 (A21); `amendment_a20`, `amendment_a21` |
| Catalogue | `orchestrator/docs/ssds-8.0-mechanism-catalogue.md` (`5a87a961`): §10.2's `REREVIEW` row (line 1323, the single trigger definition of both forms; checked verbatim against A20 §3); §10.3; §5.5's "A21 — reliance on a subject with no acting acceptance" (line 781); §7.6; §19.3; §19.5; §20.2 |
| Register | `workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md` (`207303b7`): revision 11 rows 1, 2 (a), 2 (b) (S-30); revision 12's build bullet; S-45 (revision 19) and S-46 (revision 20), each with its lifecycle paragraph; S-5's reconciled threshold phrase |
| Decisions | `qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md` (`db8bf000`): items 157-162, SD-299 to SD-313; SD-125 (item 90); SD-229, SD-259, SD-267, SD-287 (the frozen systems); SD-242, SD-243, SD-245 (item 143) |
| A20 | `qualification/ssds80/PROPOSED-REREVIEW-ROUTE-AMENDMENT-DRAFT.md` (`b5495190`, accepted revision 2a): §2 (the detailed reading S-45 links), §5 (worked table), §6 (A20-1 to A20-9, m10-m15), §8 (F-A20-1, F-A20-2) |
| A21 | `qualification/ssds80/PROPOSED-LEGACY-RELIANCE-AMENDMENT-DRAFT.md` (`5f5ed5a9`, accepted revision 5d): §2 (R-1 to R-6), §3, §4 (owner text, inspectability), §5 (populations), §6 (build changes, pins, cells C2-1 to C2-15, mutants, cache), §7, §8 |
| Checks | `qualification/ssds80/A20-A21-CHECK-C55C386E-CODEX.md` (`3ff519dd`; B1, F-A20-1, F-A20-2), `A20-A21-RECHECK-CB8F6C21-CODEX.md` (`ed7758ce`), `A21-5C-DELTA-B1434633-CODEX.md` (`d5a2fbb2`; C2-10's controls, R18's route) |
| Batch 11 | `qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md` (`883d4903`), S-30: invariants (i)-(v) and B-ii's mutant-control rule |
| Code read | `derivation/workflow.py` (`f093ea4c`), `derivation/support.py` (`72c67946`), `derivation/reconstruction.py` (`384d8816`), `derivation/state.py` (`3c5b7b25`), `derivation/judgment.py` (`2c88c37d`), `derivation/briefing.py` (`95d7cce8`), `derivation/queries.py` (`80e6d1bd`), `derivation/outcomes.py` (`a46afabf`), `derivation/history.py` (`00ec0e4a`, `ssds-derivation/31`), `admission/authorize.py` (`a0056bb0`), `admission/legality.py` (`901a5423`), `interface/render.py` (`8c64f9cd`), `dispatcher/schedule.py` (`364033f7`). Since revision 2's base `e5483458`, only `admission/engine.py` changed under `src/` (F-RP79B), which this build does not touch |
| Tests | `test_rereview_slice0_probe.py` (`5fcc336a`, slice 0 plus A20's four premise cells); `test_gate_lift_g2r11_item_level.py` (`f840c629`, `AdverseStopped`); `test_a18_edges.py` (`1b855fae`, `Tenure`: the `SchemaTwo`+`Recut` composition) |
| Model | `qualification/ssds80/models/review_x_gl.py` (`b386e0d9`), `cases_gl_review_x.py` (`db607679`) |

**Scope.** The smallest D4 that realizes the three rows. `REREVIEW` is one derived obligation kind in the item-level
family beside row 2 (a)'s `REVALIDATE(lost)`, reusing the item-level `REVIEW`, discharge, Admission, Dispatcher and
brief machinery. A21 is one extra member `j₀` in `Support._valid`'s join, keyed by an S0/S1 predicate `prov(s)`. There
is no new component, record kind, wire field, schema, refusal code, static support edge or system ID. Row 2 (a), row
1, row 3, route 4, §13.7's waits, supersession (§5.2, §5.5, §5.10) and the derived reconstruction status are
unchanged. PEM stays cold: a new bounded owner beside mature machinery, with no replacement, recurrence, migration or
memory-bound workplan.

## 2. SERIOUS CHALLENGE, decisions applied and findings

### 2.1 SERIOUS CHALLENGE: none blocks this build (revision 3l)

**Answered: SC-A8-CYC** (§11 item 16). Item 163's SD-315 chose option (c), as built at `75d90541`: exact naming on paths
that visit no revision twice, one step budget of 200,000 steps per `blocked` evaluation with the two-pass rule, and,
when the budget runs out, only certified hops plus the line "attribution incomplete: ...". The budget value and the
pass rule are fixed; changing either needs its owner and a derivation-version change.

**Answered: item 17's class question.** SD-314: a `REVIEW`'s judged-content (output) entries take `EXACT` (catalogue
§4.3). `CoveredMove4`'s non-`EXACT` premise is a history the accepted rule refuses. Admission not checking the class
is a pre-existing D4 Admission gap, recorded for its owner.

**Answered for this build: SC-RR-CONTAIN** (§11 item 17; raised in revision 3k, answered by item 164's SD-318). The
strand also arises when every review entry is `EXACT`. A part review may cover an output through an `EXACT` entry on a
containing unit. That is decided as admissible: SD-165 C19 (a), I2 "Coverage reads containment"
(`SSDS-8.0-G2-INTEGRATION-DESIGN.md` l.675-678) and SD-268 (a); SD-314 does not displace it. A manifest-only rescope,
integrated by another item, then moves the output's revision (catalogue §1.5's `cid` hashes term arguments) without
moving the container's. The part's predicate holds, so it stays `DISCHARGED`, C3 fires, and the item has no derived
route: `REREVIEW` in form 1, `REVALIDATE` in row 2 (a) (`ContainedMove4`, both schemas).
- **Earliest owner:** Manual §10 ("moved while some current revision differs"; a holding predicate is discharge) and
  §13.7 (the item-level review "waits while a part's outputs have moved"), the G1 architecture, through the
  stakeholder. The owners of SD-165 and SD-268 (a) are co-affected.
- **Not new in this build** (scope: the C3 wait itself). At `1f5436be`, `workflow.py` l.1535-1536
  (`_item_level_revalidations`, revision 11 row 2 (a), SD-242) already waits on the same test, so row 2 (a)'s strand
  is pre-existing in integrated code. `5f0347f890` moves the wait into the shared `_item_level_route` and extends it
  to `REREVIEW` forms 1 and 2.
- **SD-318.** The build is not held for it. The strand is a recorded claim limit of this build and of the
  integrated row 2 (a) route: when a term-only change moves a contained output's revision but not its covering
  container's, the item-level wait does not end and the item stays `OPEN` with no route. SC-RR-CONTAIN stays open
  for its owner, Manual §10/§13.7, with SD-165 and SD-268 (a) co-affected. An amendment draft resolving it is
  follow-up work, not decided here.

The rest of this section is the trace of the other rules.

Each other accepted rule was traced to the owner that would realize it (§3, §4). None is contradictory, ambiguous in a
decision-changing way, or unrealizable at D4:
- A20's two forms, common conditions and precedence are a function of state the existing chain walk, `answer`,
  `discharge`, `_qualifies` and `_objections` already compute (R2, R13). The catalogue row's corrected admissibility
  sentence (B1) is today's Admission (R3).
- A21's `prov(s)` reads only S0/S1 facts that existing owners expose (`State.acts`, `superseded`, `status1`, `cont`,
  `Support.base`, `Judgments.stands_adverse`, `Support.counts_for_tenure`), so §5.6 holds and the static support
  graph is unchanged (A-6). SD-308's tenure test is exactly `Support.counts_for_tenure` (A-7).
- A20 and A21 touch disjoint owners (the item-level workflow family; `Support._valid`). They meet only in the cache
  identity (§8) and in ordinary derived composition: on schema-2 `/4` an A21 `P` can keep a review's validity basis
  above `F` where it was `F`, which can change whether a review is lost. That is derived state, not a conflict.

Two places leave a D4 reading. Both are resolved fail-closed and put to the check, not patched around: A-10 (a
non-D1-D4 domain with an explicit `reconstruction_minimum`) and R9 (how a brief "names" the superseded answer).

### 2.2 Decisions applied (revision 2's open points, closed)

| Revision 2 point | Decision | Effect here |
|---|---|---|
| SC-RR-1 (H2 strands) | SD-299 (option B, A20), accepted SD-309 | Form 2 (R2). H2 on `/4` derives `REREVIEW(target, A2)` (A20-1). SC-RR-1 is answered on `/4` once built and qualified |
| Q-RR-1 (`/1`-`/3`) | SD-300; SD-307 adds H2 | `/4` only (R11). The three `/1` completing cells stay `expectedFailure` with a reason citing SD-300 (§7.6). H2 on `/1`-`/3` stays a strand (A20-7) |
| Q-RR-2 (H3's double route) | SD-301 (precedence), bound by S-45; form 2 beside a lost passing tip by SD-309 (Q-A20-5) | C6 in R2. H3 derives `REVALIDATE(P2)` only (A20-4). The "Q-RR-2 interim" is never built |
| R5 (S-30 (ii) "for the check") | Q-A20-3, SD-309: stated in the row for both forms | C5 in R2 is accepted text, not a reading |
| Probe gap (owner of a domained target) | A20 keeps it as A20-9 | §7.3 |
| F-A20-2 | directs this revision | RR-10's control is re-pinned (§7.2) |
| F-A20-1 | model owner; no decision | §9 |
| A21 sub-questions | SD-311 (R-5 yes), SD-312 (R-5b no), SD-313 (threshold, R-1 to R-4, R-3 scope, kinds partition, term (2), discharge, inspectability, one row, X8) | §4 |

### 2.3 Findings routed to their owners (no decision needed)

- **F-RR-1, residual.** The register's revision-12 Evidence paragraph still says "these relabels are still owed"
  (`207303b7`, around line 603); `d190b076` made them. The hand-back's R-NB1 is already corrected. Route to the G2
  register owner's next revision. Not edited here.
- **F-RR-2, widened.** Row 2 (a) runs on `/1`-`/4`; both `REREVIEW` forms on `/4` only. Disclosed (§11), unchanged.
- **F-RR3-1 (new), the brief's carried uncertainty.** `Briefing.memory_uncertainties` reads the item-level carried
  set (`Workflow.item_level_carried`) only for `o.kind == "REVIEW"`. Admission's template 5
  (`legality.py`, the item-level branch around line 475) reads that set for every `REVIEW` record on an item-level
  target, a `REREVIEW`-bound one included. So the `REREVIEW` brief must carry what Admission reads (R9). There is no
  observable change today: the set is empty on every reachable history (the owner's docstring, SD-227).
- **F-RR3-2 (new), one owner for the adverse consultation outcomes.** `ADVERSE_CONSULTATION` lives in
  `admission/authorize.py`, and no `derivation/` module imports `ssds.admission` (checked). Term (2) needs the set in
  S2. It moves to `derivation/outcomes.py`, and `authorize.py` imports it from there; Admission is byte-equal (§5).
- **F-RR3-3 (new), document updates A21 §6 names.** The hand-back (§3 SC-G2 and SC-A21-1, HB5, S1), Q13's E-1, E-3 and
  E-4 rows, Q14's reliance row, the Phase G plan's GR6 and the gate-lift plan's SD-125 lines are owners' texts. Slice 3
  routes them (§10); the build commits edit none of them.

## 3. `REREVIEW`: D4 readings (A13 form 1, A20 form 2, S-45)

- **R1 Identity and shape (unchanged).** Kind `REREVIEW`; target the item-level `REVIEW`'s own target
  (`ItemObligation.item_level_target`, type 3 `{integrated: ITEM, of, at, changes}`); parameters `{lost: <record id>}`;
  identity `obligations.obligation_id` (rule id `ssds-rules/1#REREVIEW` under the existing convention); holder
  `REVIEWER`; `plan` the item's plan; contract the default `{system: REREVIEW, version: ssds-rules/4}`. Both forms have
  this shape. They cannot collide: form 1's `lost` is the answer, form 2's is a successor of a passing answer.
- **R2 Trigger: two forms under common conditions (replaces revision 2's literal R2).** Catalogue §10.2's row is the
  single definition; A20 §2 is the detailed reading. Over each item-level `REVIEW` `o` in `found` (the population row
  2 (a) reads), let `a = answer(o)`. Common conditions:
  - C1: the system in force at the state's position is `ssds-rules/4`, at any schema (R11);
  - C2: `discharge(o)` is not `DISCHARGED`, `DISCHARGED_PROVISIONAL` or `REFUSED`;
  - C3: the item resolves (`item_of_target`) and no part's outputs have moved (§13.7);
  - C4: the item has no standing adverse item-level review (`ItemObligation._objections` empty);
  - C5: S-30 (ii): no review on the target is unsuperseded, unvetoed, not `REVOKED`, not lost (`judgment_lost`) and
    `_qualifies` (exactly `_item_level_revalidations`' short-circuit);
  - C6: precedence (S-45): row 2 (a) derives no `REVALIDATE` for `o` (R13).

  Then:
  - **form 1:** `a` is a `REVIEW` with outcome `NO_PASS` and `status1(a) == REVOKED`: one `REREVIEW(target, a)`,
    whether `a` names no part or a part, a human's unbound record included, superseded or not;
  - **form 2:** `a` is a `REVIEW` with outcome `PASS` and `superseded(a)`: one `REREVIEW(target, t)` for each live
    successor `t` of `a` (R13's chain) that is a `REVIEW` with outcome `NO_PASS` and `status1(t) == REVOKED`.

  The forms are disjoint by `a`'s outcome. `status1 == REVOKED` with a contested upholding leaves `lost` standing
  (`upheld` needs it uncontested), so `o` is `REFUSED` and C2 fails: A20's counter-challenge case needs no extra term.
- **R3 No answer kind (wording per B1).** `REREVIEW` is in neither `ANSWER_KIND` nor `INDEPENDENT`, so `answer()` is
  None for it. §8.3 step 7 (`Legality._frame_codes`) reads the judgment's bound obligation, so a review bound to
  `REREVIEW` clears `OBLIGATION_ANSWERED`, while a passing review bound to the item-level `REVIEW` (answered by `lost`
  in form 1, by the superseded passing answer in form 2) is refused `OBLIGATION_ANSWERED` unless it is a supersession
  step 3 authorizes. No Admission change.
- **R4 Discharge through the existing predicate (unchanged).** A re-review bound to `REREVIEW` is a `REVIEW` on the
  item-level target, so `_answers`, `_qualifies`, `discharge` and `ItemObligation._composite_predicate` already read it.
  A qualifying one discharges `o` whatever the answer's state (A20 §2: P1 stays superseded and never current).
- **R5 S-30 (ii) (now accepted text).** C5. Not derived while an otherwise-qualifying passing review on the target
  waits on an open challenge (`BLOCKED`, or `PROVISIONAL` outside an override); a result from a task issued before the
  challenge opened is refused because the obligation is not derived (§6). A sibling that also fails a basis, context
  or uncertainty term, or is superseded, suppresses nothing.
- **R6 Ends are state, not a latch.** Derivation is S3 (§10.1), so `REREVIEW` exists exactly while R2 holds. With the
  same `lost` it keeps its identity and its iterations accumulate. It ends when `o` discharges, when a standing adverse
  item-level review exists (C2/C4: route 4 or the named parts' routes), when a part's outputs move (C3), when row 2
  (a) starts deriving (C6), while C5 holds, and, in form 2, when `lost` is no longer a revoked adverse live successor
  (for example its author supersedes it with `P3`). A result bound to one no longer derived is refused (§6).
- **R7 Eligibility and independence.** `REREVIEW` joins `JUDGED`. `judged_authors` reads the item-level `REVIEW` on
  `o.target` (the branch `o.kind == "REVIEW" and "integrated" in target` takes `REREVIEW` too); `domain_of` already
  returns the plan's domain from `o.plan`. `eligible_judges` then follows the generic path, exactly as for that
  `REVIEW`; `REVALIDATE`'s own-author addition does not carry over.
- **R8 Holder and preference (Q-A20-6).** `REVIEWER` in both forms, a human's lost record included (SD-242's human
  holder is for revalidating a passing record). `revoked_reviews` takes `REREVIEW` with `o.target` as the work
  target, so `select_judge` prefers a judge other than the judge of every revoked review of the target and falls back
  to any eligible judge (SD-245). In H2 that avoids A2's author, who is also P1's. Eligibility is unchanged; the
  selector still has no production caller.
- **R9 Brief.** A review brief: `REREVIEW` joins `briefing.REVIEW_BRIEF_KINDS` and the renderer's `REVIEW_KINDS`,
  with `JUDGMENT_OUTCOMES["REREVIEW"] = "PASS, NO_PASS"`. Slots are the generic `JUDGMENT_SLOTS` (plus
  `missing_records` on schema 2). It carries, through the existing `Briefing.carried`:
  - every revoked review of the target with its challenge and `UPHELD` adjudication (via `revoked_reviews`);
  - **D4 reading, for the check:** in form 2, the superseded passing answer `a`, with the why-text "the superseded
    passing answer the revoked review withdrew (A20)". That is how the brief "names the superseded answer" (catalogue
    row) with no new field.

  `lost` itself is not carried in either form: `carried` adds the challenge and upholding of each revoked review, not
  the revoked review, and the header renders the obligation's kind, id and target, not `params`. The catalogue row
  requires the challenge, its upholding and, in form 2, the superseded answer; it does not require naming `lost`
  (author decision on the check's B2).

  **The item-level branches (B1).** Every brief branch keyed on the item-level `REVIEW` takes `REREVIEW` too, so a
  re-reviewer sees what the original reviewer saw:
  - `Briefing.work` (`briefing.py` l.123): `o.kind in ("REVIEW", "REREVIEW") and o.target.get("integrated") ==
    "ITEM"` resolves the item, part and plan through `item_of_target`. Without it `REREVIEW` falls to the default
    branch (no item, no contract, the plan's domain, no written subjects, so a narrower section 6);
  - `Briefing.carried`'s re-review findings block (l.208): earlier unresolved findings on the plan;
  - `Briefing.memory_uncertainties` (l.486; F-RR3-1);
  - the renderer's domain-owner reference (`render.py` l.373, `judged`).

  The other `o.kind == "REVIEW"` brief branches (`briefing.py` l.111, l.379, l.419) key on a `transformation`
  target, which neither the item-level `REVIEW` nor `REREVIEW` has, so they stay unchanged. Record-kind branches
  read the bound review, which is a `REVIEW` record either way. One more obligation-kind branch was found while
  repairing B1: `missing_records._witness_rows`. Its kind test (l.759-761) accepts a `TASK_RESULT` witness bound to
  `REVIEW` but would mark one bound to `REREVIEW` `WRONG_KIND`, and l.766 adds `NONINDEPENDENT_SUBJECT` only for
  `REVIEW`, `REVIEW_REVISION` and `ACCEPT`. The builder adds `REREVIEW` at both lines, so the two bindings give equal
  reasons, and RR-12 compares them. The binding is the expected case: the reviewer's role template permits
  `TASK_RESULT`, and schema 2 owes `missing_records` on every review task. Eligibility is unchanged either way:
  `_witnesses` needs a subject-triple target, which an item-level target never is, so both are `WRONG_TARGET`. Only the
  reasons list changes, and it also appears in gate cores. If Admission refuses a `TASK_RESULT` bound to either kind,
  RR-12 pins that refusal instead and the branch stays.
- **R10 A fresh adverse re-review.** A `NO_PASS` bound to `REREVIEW` is admitted (adverse reviews are exempt from row
  3) and stands: `o` reads `REFUSED`, `REREVIEW` ends, and the item takes route 4 (no part) or the named parts' routes.
  It is not on the answer's chain. If it is later revoked, the original form re-derives with the same `lost`: form 1
  the answer, form 2 the revoked tip.
- **R11 System gating (unchanged).** `/4` only, at any schema: no wire construct, so schema-2 activation has no effect
  (slice 0 confirmed the chain on both). `/1`-`/3` keep today's derivation (SD-229, SD-259, SD-267, SD-287; SD-300,
  SD-307). No new system ID.
- **R12 Row 2 (a) behaviour unchanged.** Its derivations stay byte-equal on every system (RR-13). R13 refactors its
  code only to share the walk.
- **R13 One chain owner, and the precedence (D4 reading, for the check).** A20 defines the chain as "exactly the
  records `_item_level_revalidations` walks". The build makes that one owner: the per-`o` body of
  `_item_level_revalidations` becomes `Workflow._item_level_route(o, found)`, which applies C2, C3 and C5 once, walks
  the chain once (the existing walk over `State.supersessions`, which holds acting superseders only, filtered to `o`'s
  target), derives (a)'s `REVALIDATE`s exactly as today and, only when it derived none, applies C1 and C4 and derives
  `REREVIEW` by R2. `base_obligations` calls the replacing `_item_level_routes(found)` where it called
  `_item_level_revalidations(found)`. C6 is therefore "this call derived no `REVALIDATE` for `o`", read from the same
  owner, not from `found`'s parameters. The alternative (a separate `_item_level_rereviews(found)` reading `REVALIDATE`
  obligations with `params["for"] == o.id` in `found`) is admissible but couples the precedence to a parameter key.
- **R14 Multiple tips (Q-A20-2).** One `REREVIEW` per revoked adverse live successor, each with its own identity,
  order-independent (the walk's order does not reach the obligation set, which is keyed and sorted). One qualifying
  re-review bound to any of them discharges `o` and ends all; a later result bound to another is refused (§6). A
  current passing tip that does not qualify suppresses nothing; a lost passing tip takes (a)'s route and, by C6, no
  `REREVIEW` is derived for any tip (Q-A20-5).

## 4. A21: D4 readings and owners (schema-2 `ssds-rules/4`)

- **A-1 Activation.** A21 is in force exactly where A19 is: `state.a19(s)` (activated schema 2 on `/4` at the
  state's position), in admitted and frame states alike. Elsewhere `_valid` keeps today's path, early `return F` on an
  empty `ACC` included, so `/1`-`/3` and schema-1 `/4` are byte-equal (R-3, C2-14).
- **A-2 The acting test and `j₀` (`Support._valid`).** With `acc = self.acceptances(s)`:
  - if some member of `acc` acts (`State.acts`), or A21 is not in force, the ordinary equation runs unchanged. An acting
    member that is not current contributes `current = F` and is never replaced by `P` (X9, L3, L4, N3);
  - else, if `prov(s)` holds (A-3), the join gains `j₀` with `current(j₀) = P`. `j₀`'s term binds the required
    judgment kinds and the required evidence as any member does (R-2; SD-312), and the gates by A19's mode rule (empty
    for a `LEGACY` subject), except under term (3), where they are empty (R-5, SD-311). Members that do not act stay
    in the join at `F`. `base(triple)`, `ok` and `qual` are applied as today, now also when `acc` is empty;
  - else today's value (`F` with an empty join).
- **A-3 `prov(s)` and `j₀`'s presence: one new memoized owner, `Support.reliance(s)`.** It returns `None` unless `j₀`
  joins: A21 is in force, no member of `ACC(s)` acts, and `prov(s)` holds. Otherwise it returns the term that holds
  and, for term (3), the status records it read. `_valid` (A-2) and `queries.blocked` (A-8) both read it. Every input is
  an S0/S1 fact or an earlier integration's derivation, so it is an S2 constant, computed once per `Support` instance
  (a per-subject cache), never inside `value(...)`. Partition, by kind first (`structure.kind`), then mode
  (`State.mode`):
  - kind `UNCLASSIFIED`, or mode `UNCLASSIFIED`: none;
  - kind `EXTERNAL`: term (2) (A-4);
  - mode `LEGACY`: term (1), with no further condition;
  - mode `NATIVE` or `UNGOVERNED`: term (3) (A-5);
  - otherwise (any other mode value, an empty one included): none.

  `reconstruction.py` imports `Support` at module level, so `Support.reliance` imports the term (3) helper inside the
  function, as `workflow.py` already does for `queries` (N1).
- **A-4 Term (2).** It holds unless some `EXTERNAL_CONSULTATION` whose target is the subject's current triple, with
  outcome in `ADVERSE_CONSULTATION` (`NOT_ACCEPTED` whatever its reason, `FORK`, `ROLLBACK`, `RETIRED`), acts and is
  unsuperseded. Any such one blocks, not only the latest (X8, SD-313). The set moves to `derivation/outcomes.py`
  (F-RR3-2).
- **A-5 Term (3), the reconstructed ancestor.** Its owner is a new S0/S1 helper in `derivation/reconstruction.py`
  beside `reconstruction_status`, named by the builder (for example `ancestor_records(support, subject, minimum)`).
  - **Minimum.** `state.policy.reconstruction_minimum(domain)` (the policy key, else §0.6's default, as `cutover.py`
    reads it). `None` means no reconstructed ancestor.
  - **Shared applicability.** `reconstruction_status`'s per-record loop is factored into one generator both callers
    use. It covers: the record is a status `RECONSTRUCTION_PROPOSAL` (`_is_status`); it stands (`_superseded` by its own
    author on the same target, or `status1 == REVOKED`, excludes it); it names the current scope within the scope
    interval (`_scope_interval`); its revision occurs there before its admission; per-unit scope and hop endpoints match
    (`_vector`, `_same_meaning`); and it counts (`HUMAN`, policy acceptor or cutover holder). The generator takes two
    parameters: the hop predicate and whether `cont` filters.
  - **The status keeps its behaviour.** It uses `support.current(q) == T` hops and filters `cont`;
    `reconstruction_status`'s results stay byte-equal.
  - **(a).** Some yielded record names the exact current triple, is counting, holds `cont`, and has a status of at
    least the minimum.
  - **(b).** Every counting record yielded with hops `Support.base(q) > F` and **no** `cont` filter (withheld lower
    records still count) has a status of at least the minimum. A record on the exact triple is bridged by definition.
  - **(c).** No `ACCEPTANCE` `j` whose target names `s` (any scope, any revision) has `counts_for_tenure(j, s)` while
    being adverse (`outcomes.adverse`), or passing and `State.acts(j)` (A-7).
  - **(d).** No `ACCEPTANCE` that is adverse, and no `GATE_DECISION` with outcome `REJECT`, on the exact current
    triple has `Judgments.stands_adverse`. There is no acting test, as A21's C2-10 note says.
  - **Order.** Evaluate cheapest first: minimum, (d), (a), (b), then (c), since `binds_tenure` may build earlier
    integrations' frames.
- **A-6 S0/S1 only; the static graph is unchanged.** `reliance` and the helper read `State` facts, `Support.base`,
  `Judgments.stands_adverse` and `counts_for_tenure`. `counts_for_tenure` reads, through `binds_tenure`, only earlier
  integrations' derivations. They never call `reconstruction_status`, `Support.current`, `Support.valid` or `value`.
  `Support.deps(("valid", s))` is not edited: `j₀`'s term reads only kinds, gates and evidence, whose nodes are already
  there, so `static_deps`, `static_forced` and `grows_a_cycle` are unchanged (C2-14). The inspector's
  `interface/operations.py` reader and the cutover conditions (`cutover.py`, `unit_cutover.py`) keep calling
  `reconstruction_status`.
- **A-7 SD-308's tenure test.** `ten(j)` is `Support.counts_for_tenure(j, s)` verbatim. Where
  `State.prospective_tenure(s)` holds (a `/4` frame with `Frame.starts_tenure(s)`), it is the own-enactment filter
  `_prospective_candidate` (same unintegrated enactment, same structure delta, SD-254's exclusion), for both outcomes
  and every triple. Otherwise it is admitted at or after `τ(s)` or `binds_tenure`. Passing `j` counts only if it acts;
  adverse `j` counts whether or not it acts. A frame that changes `s`'s signature without starting a tenure keeps the
  admitted `τ(s)` reading (fail-closed for old-tenure records). The intervening-signature edge stays unexamined (§11).
- **A-8 Inspectability (SD-313's default, built as accepted; author decision on the check's B4).**
  - `queries.status` already returns "provisional" for `valid = P`.
  - **The subject itself.** `queries.blocked(w, x)` adds a reason line when `reliance(s)` is set and `valid(s) == P`:
    "no acting acceptance: provisional under A21 term (n)", and for term (3) the status records `reliance` read.
  - **Dependents (revisions 3e, 3f).** Only when `valid(x) == P`, `blocked(w, x)` also names the A21 subjects
    reached through the nodes that carry that `P` at the evaluated head and frame, read from the existing values and
    basis semantics (§5.5's disjunction, its factors, `qual` and `sat`), never from a list of potential dependencies.
    - **The criterion: the chain rule (revision 3g states it once; every exclusion and tie below follows from it).**
      A node (a record's currency or a subject's validity) is named exactly when every expression on the chain from it
      to the value explained (the root) is at `P`, the node's own value included. Nothing else decides it: in
      particular not a counterfactual such as "the value would rise if this node were `T`" or "the value is the same
      whether this input is `P` or `F`". S2 combines values by minimum and maximum only, so in a minimum every
      argument at `P` is named, in a maximum at `P` every argument at `P` is named (ties), and a node at `T` or `F`
      ends its chain. Two kinds of step end a chain without a node: a constant (a cap, `j₀`, an S1 status, which is
      no node), and a read through a `T` test or as a boolean (the expression above it is `F` or a boolean, never
      `P`).
    - **A subject at `P`** (`Support.carrying_support(s)`). When the disjunction's best term is `P` (none reaches
      `T`), for each member whose term is `P`: the member itself when its currency is `P` (`j₀` is no node), and each
      of its term's factors at `P` (`factor_carriers`):
      - a required judgment kind: its required judgments at `P`;
      - a gate: its eligible decisions at `P`;
      - an evidence obligation (`Assessments.ev_carriers`): the supporting assessments at `P` when the best support
        is `P`, and, when the obligation is disputed at `P`, the `IMMATERIALITY` judgments at `P` of each counting
        failing assessment whose disposition is `P` (`dispute_carriers`). By the chain rule: `undisputed` is the
        minimum of `max(P, disp(a))`, and `disp(a)` is a maximum that reads each `IMMATERIALITY` judgment's currency.
        The chain `undisputed = P`, `max(P, disp(a)) = P`, `disp(a) = P`, `current(d) = P` is all `P`, so `d` is named
        even though the `P` cap ties with it. A `disp(a)` at `F` ends the chain (the `P` is then the cap's).

      Then, when `qual(s)` is `P`, the same disposition judgments for each obligation `qual` reads at `P`
      (`qual_carriers`). A member that does not act (a pending or replaced frame import or acceptance), is superseded
      or is otherwise not current has currency `F`. Its term is `F`, so neither its basis nor its factors are read.
    - **A record at `P`** (`carrying_premises(r)`, through `entry_carriers`). Each basis entry whose `sat` is `P`:
      - a `record` entry: that record, so a `record` premise is followed through `current(record)`;
      - a `content` or `validity` entry: the covering equivalence judgments at `P` on a path from the entry's
        revision to the current one that visits no revision twice and whose every hop is at least `P`
        (`carrying_equivalences`, §4.4's widest path), and a `validity` entry's subject when it is `P`. Without an
        interior cycle, one forward and one backward search find them in linear time. With one, an exact search runs
        under `EQUIVALENCE_STEP_BUDGET`, one budget shared by every search of the query (revision 3j). If the budget
        runs out, only hops seen on a found path are named and the walk records a stop for the marker line (revision
        3i; decided by SD-315, §11 item 16);
      - an `execution` entry: each read of `execution_current` at `P` (a moved unit's equivalences as above, a
        bounding judgment at `P`).
    - **The walk.** From `x`'s carrying support, breadth first, through records' premises and subjects' carrying
      support, with a visited set over the `valid` and `current` nodes. A subject `t` reached at `P` with
      `reliance(t)` set is an A21 subject (no member of `ACC(t)` acts, so `j₀` carries its `P`) and gets a line. The
      walk then continues through `t`'s own carrying support, since a factor of `j₀`'s term can carry another A21
      subject's `P`. Support is visited in reading order (members in `ACC` order, then their factors) and premises in
      basis order, so A21-I5 (i)'s fixture still visits its subjects in the reverse of sorted order and kills
      M-order. Each line names the A21 subject reached, not the intermediate ones: "provisional through <t>: no
      acting acceptance (A21 term (n))", and for term (3) "; status records <ids>", the records `reliance(t)` read,
      in ledger order, as on the subject line.
    - **No node to follow** (§11 item 16). Some `P`s are no record's currency or subject's validity. These are a
      record's `base` or a triple's status at `P` (a `PROVISIONAL` S1 status, the risk override of §10.5), a
      `standing` entry's `base`, a `QUALIFIED` gate cap, an unavailable needed reference's cap on an assessment, the
      `P` cap of an undisposed counting failing assessment, and `j₀` itself. `identity` entries are `T`. Offer
      currency, a bounding completeness judgment's premises (§6.5 `bound`) and an adverse assessment's staleness read
      values only through `T` tests or as booleans, so a `P` there yields `F` or a boolean, never `P`: by the chain
      rule the chain ends there. None of these is an A21 subject's `P`.
    - An `x` that is `T`, or `F` for another cause, gets no dependent line; `carrying_support` repeats the guard.
    - **Activation.** Where A21 is not in force (`a19` false: frozen `/1`-`/3` and schema-1 `/4`) no `reliance`
      exists, so `blocked` returns no A21 line without asking for the support solve. The output there was already
      empty and stays byte-equal.
  - **Order (fixed, never set iteration).** The A21 lines follow the existing reasons. The subject line comes first,
    with its term (3) status records in ledger order. Then come the dependent lines, one per A21 subject reached,
    deduplicated and sorted by the subject unit id (the string `structure.subj(...)` returns). Sorting is chosen over ledger and basis order because
    it does not depend on the order of `acceptances`, on the walk's visiting order, or on several entries reaching the
    same subject. A core rebuilt by Admission in another process is then byte-equal. Last, when an equivalence search
    the walk made stopped at its budget, one marker line per unit, sorted by unit id: "attribution incomplete: the
    equivalence search on <unit> stopped at its step budget; only hops found on a path that visits no revision twice
    are followed" (revision 3i; SD-315). The search depends only on the admitted hops, their
    ledger order, the budget and, since revision 3j, what the query's earlier searches spent, which follows the
    walk's fixed order; so the line is reproducible.
  - **Three consumers.**
    - The brief's section 6 (`render._open_states`, every subject the work touches).
    - The inspector's blocked query.
    - **Signed gate cores.** `gate_core.py` l.99 calls `queries.blocked(w, subject)` and l.223 embeds the result in
      `adverse_and_states.blocked`. Admission rebuilds every schema-2 `/4` gate `ACCEPT`'s core and compares exact
      JSON (`admission/checks.py` `gate_reference_diagnostics` l.560, through `reconstruct_gate_core`, `gate_core.py`
      l.361-364). A difference refuses `REF_OBJECT`. A gate core is the gate holder's brief, so carrying the lines
      realizes SD-313's default (author decision on R-B1). Gate cores exist only on schema-2 `/4`, where A21 is in
      force, so cores elsewhere are byte-equal.
  - `queries.stale` still lists the `sat = P` entries.
  - No new field, format or retained datum: the lines are strings in the existing `reasons` list.
- **A-9 Admission and discharge unchanged (R-4).** Admission's stale test is `F` only, so a consumer relying on an
  A21 `P` subject is admitted at `P` (N4), and its obligations discharge only provisionally, where §10.4 and §10.5
  allow. No Admission code moves; only decisions that previously refused `STALE_BASIS` on N4's shape change.
- **A-10 Authority-bearing subjects only (D4 reading, for the check).** Manual §19.3 gives a reconstruction status to
  authority-bearing subjects. The code's `_subject_scope` yields none outside domains D1-D4, while the policy schema
  accepts `reconstruction_minimum` in any domain table. The helper reuses `_subject_scope`, so a non-D1-D4 domain with
  an explicit minimum has no reconstructed ancestor (`F`). This is the fail-closed reading of "records that meet these
  applicability conditions of §19.3's status". It is not A21 §5's row R13, which is a domain with no minimum at all.
  Admission already refuses a status record on a subject outside D1-D4 (`REF_TARGET`, through
  `reconstruction_reference_code`, `admission/engine.py` around l.1533), so the population is reachable only if a
  subject leaves D1-D4 after its record was admitted.

## 5. What is built where

| Owner (real) | Change | Slice |
|---|---|---|
| `derivation/workflow.py` `Workflow.base_obligations`, `_item_level_revalidations` | `_item_level_routes(found)` replaces the call; per-`o` `_item_level_route` applies C2, C3, C5, walks once, derives (a) unchanged, then `REREVIEW` by R2 (R13) | 1 |
| `workflow.JUDGED`; `judged_authors`; `revoked_reviews` | add `REREVIEW` (R7); its item-level branch; `o.target` as the work target (R8). Not `ANSWER_KIND` or `INDEPENDENT` (R3) | 1 |
| `derivation/briefing.py` | `REVIEW_BRIEF_KINDS`; `work`'s item-level branch; `carried`'s form-2 answer entry and re-review findings block; `memory_uncertainties`' branch (R9, B1, F-RR3-1) | 1 |
| `interface/render.py` | `REVIEW_KINDS`, `JUDGMENT_OUTCOMES`, the domain-owner reference's `judged` (R9, B1) | 1 |
| `derivation/missing_records.py` `_witness_rows` | `REREVIEW` beside `REVIEW` in the kind test (l.759-761) and in `NONINDEPENDENT_SUBJECT`'s kinds (l.766) (R9) | 1 |
| `derivation/history.py` | `DERIVATION_VERSION` `ssds-derivation/31` -> **`/32`** with its docstring; older checkpoints rejected (§8) | 1 |
| Docstrings | `workflow.py`'s module docstring (the derived kinds); `_item_level_revalidations`' "SD-243's adverse leg is deliberately unbuilt" | 1 |
| `derivation/support.py` `Support._valid`; new `Support.reliance` | `j₀` and the acting test (A-2); `prov` (A-3, A-4) | 2 |
| `derivation/reconstruction.py` | the shared applicability generator; the term (3) helper (A-5); `reconstruction_status` byte-equal | 2 |
| `derivation/outcomes.py`; `admission/authorize.py` | `ADVERSE_CONSULTATION` moves to `outcomes.py`; `authorize.py` imports it (F-RR3-2) | 2 |
| `derivation/queries.py` `blocked` | A21 reason lines for the subject and, when `valid(x) == P`, its dependents, in A-8's fixed order. Consumers: briefs, the inspector and signed gate cores (`gate_core.py` l.99, l.223, unedited) | 2 |
| `derivation/support.py` `carrying_equivalences`, `simple_path_hops`, `EQUIVALENCE_STEP_BUDGET`, `SearchBudget`; `queries.BUDGET_STOP_LINE` | A-8's equivalence hops: linear without an interior cycle, else an exact search under one step budget per query with a marker line (revisions 3h, 3i, 3j; decided by SD-315) | 2 |
| Model wording | `cases_gl_review_x.py` (the "until row 2 (b) is built" clauses; §9) | 3 |
| **No change** | Admission's checks and codes, `admission/legality.py`, Dispatcher scheduling (`select_judge` reads `revoked_reviews`), `items.py`, wire schema and records, `roles`, `conformance`, `Support.deps`, supersession, row 2 (a)'s behaviour, route 4, §13.7 | - |

## 6. Refusals (existing codes only)

| Boundary | Existing code or treatment |
|---|---|
| Result bound to a `REREVIEW` not derived at the request's base (ended; suppressed by C5 or C6; never derived on `/1`-`/3`) | the request is rejected with `AUTH_ENVELOPE` (the envelope's obligation is not derived at the base) |
| Derived at the base, not at the head (the other tip's task after one qualifying re-review; a task issued before a challenge opened) | the request is rejected with `OBLIGATION_NOT_DERIVED` |
| Envelope role not `REVIEWER`, or contract not `{system: REREVIEW, version}` | `AUTH_ENVELOPE` |
| Kind or outcome outside the reviewer template; unqualified actor | `AUTH_ROLE_KIND`; `AUTH_ACTOR` |
| Passing re-review without a `content` entry on every unit of `W` | `REVIEW_BASIS_MINIMUM` (row 3) |
| Passing review bound to the answered item-level `REVIEW` itself | `OBLIGATION_ANSWERED`, unless a supersession step 3 authorizes |
| Duplicate result, ended task, missing result, stale basis | `OBLIGATION_RESULT_DUPLICATE`, `OBLIGATION_TASK_ENDED`, `OBLIGATION_RESULT_MISSING`, `STALE_BASIS` |
| Review bound to `REREVIEW` but on another target | admitted, inert: it judges nothing the item reads and `REREVIEW` stays derived (disclosed, §11) |
| A21: consumer relying on an L3, X3, X5 or R4 subject (N5) | `STALE_BASIS`, unchanged. N4's shapes are now admitted at `P` (A-9) |

No new refusal code. `checks.REASONS` and `SCHEMA2_GATE_REASONS` stay byte-equal (RR-15). A boundary that seems to need
a new public code stops the build and goes to the code register's owner.

## 7. Acceptance cells (all owed; none executed by this draft)

### 7.1 Rules for every cell

- **Owners.** Signed scratch Admission through the real derivation, Dispatcher, Admission, status and brief owners. No
  seeded facts and no patched owners, except a mutant run and the one structural guard in C2-14.
  - **Genesis modes (revisions 3f and 3g; the stops accepted with their claim limits by SD-316).** The deployed
    genesis admits only `LEGACY` and `UNGOVERNED` (`admission/genesis.py` l.61, 240, 413).
    - **Realized (revision 3g, the RR-fix recheck's R1).** On `/4`, `_a21_fixture.Ledger` declares no `NATIVE`
      subject at genesis and patches no `SHADOW_MODES`. The scope terms of each `NATIVE` subject (with its parts)
      belong at genesis to a cover subject of its kind, `nat3` (D3) or `nat4` (D4), `UNGOVERNED`. Through the real
      owners, each cover is cut over (an accepted plan item, D3 `AUTHOR` or D4 `MIGRATE`; the task's result in a
      transformation frame; a counting status record; the signed `MODE_TRANSITION` by lifecycle Admission; the frame
      acceptance; a review; the publisher-backed integration). A second carrier of the same kind then writes only the
      manifest, declaring each subject as the class's manifest has it, `part_of` its cover. A newly declared subject
      is no tenure start (`structural.tenure_starts` l.227-235: "A newly declared subject is neither"), so
      `ENACTMENT_MISSING` (`admission/engine.py` l.2796-2806) asks it for no acceptance, and `modes.initial_modes`
      (l.64-72) gives it the mode of the bytes it covers: `NATIVE`. `Ledger.carve` pins, per subject, `NATIVE` at
      `/4`, tenure starting at that integration, no `ACCEPTANCE` or `LEGACY_ACCEPTANCE` naming it, `ACC == []` and
      its `part_of`. So every `/4` `NATIVE` premise, term (3) at the admitted head included, is reached: all classes
      of `test_a21_reliance` on `/4` (`Leg2`, `Leg2Minimums` and `Gated` included) and all `/4` classes of
      `test_a21_attribution` (`Term3Provenance` and `LiveIndirect` included). Revision 3f's cutover-per-subject
      realization and its two traces (the enactment acceptance acting and counting for the tenure, and `stale`
      listing it) are gone, and so is A21-I2's moved `stale` pin; every pin is the one before revision 3f.
    - **Withdrawn (revision 3f's false claim).** "No deployed `/4` history reaches term (3) on a `NATIVE` subject at
      the admitted head" was false: it held only for subjects whose `NATIVE` tenure a cutover starts. Whether the
      accepted text means a newly declared subject over `NATIVE` bytes to start its tenure with no acceptance is
      recorded for the Manual §7.6/§19.4 owner, with S-46 affected, and not decided (SD-317, §11 item 18).
    - **Stops (genesis-declared start kept, claim-limited to downstream derivation from a start the deployed genesis
      refuses; each cell pins that refusal; accepted as bounded evidence with these limits, SD-316).**
      - `/1`-`/3` `NATIVE` (`Leg1Frozen`, `Leg1Frozen2`, `Leg1Frozen3`, `Leg3Frozen`; also RR-14's and A20-7's
        `ItemLevelBuild2`/`ItemLevelBuild3`): no writer produces it (revision 3h). The cutover form is refused
        "SCHEMA_UNSUPPORTED: subject cutover requires the /4 fixture system" (`cutover.transition_problems`
        l.119-120); the plain subject form "a transition to or from NATIVE is a cutover or a rollback (step 7)"
        (`mode_moves.subject_mode_problems` l.300-301); a rollback and a unit cutover are `/4` only
        (`history._entry_system_problem` l.847-852); the system cannot change to or from `/3` or `/4`
        (`history._system_problem` l.868-870); so there are no `NATIVE` bytes to declare a subject over
        (`modes.initial_modes` l.65-74). Pinned through lifecycle Admission from a deployed genesis by
        `test_a21_reliance.NativeUnreachable1`, `NativeUnreachable2`, `NativeUnreachable3`.
      - X4's `UNCLASSIFIED` mode leg (`Leg3Unclassified`): no deployed writer at all. The plain form is refused
        "UNCLASSIFIED has no derived meaning for a subject yet" (`mode_moves.subject_mode_problems` l.302-303) on
        every system; a cutover's target must be `NATIVE` at the held system (`cutover.transition_problems`
        l.157-158). Pinned by `UnclassifiedUnreachable4` (and on `/1`-`/3` by the cells above). The cell is
        defensive; its claim is limited to the refusal it pins.
      - `ItemLevelBuild4`'s `"*"` `NATIVE` premise (every `REREVIEW`/A20 cell on `/4`; revision 3h). `plan.work` is
        reached (as for `Recut`, below), but the rest is not, for two reasons:
        - The reserved subjects it makes `NATIVE` (`ssds.manifest`, `ssds.policy`, `ssds.unclassified`) cannot be cut
          over: "REF_TARGET: a cutover names an effective non-reserved subject" (`cutover.transition_problems`
          l.126-130). Being declared at genesis, they cannot be newly declared over `NATIVE` bytes either. (An
          `EVIDENCE_*` cutover would also be staged and refused at integration: `staged_integrations` l.284-292,
          `integration_effect` l.329-330.)
        - The plan carrier's own item stays derived after its cutover integrates, because superseding its
          `PLAN_ACCEPTANCE` is unbuilt (`judgment.CONDITIONAL_SUPERSESSION` l.1315; `authorize._supersession_unbuilt`
          l.274-283, `SCHEMA_UNSUPPORTED` at l.202-204; the l3c family pins it). The family reads its items as one
          item in its own setups (`test_gate_lift_l3c` l.119-120, `test_gate_lift_l8b` l.104), and its cells read
          `items.all[0]`. So the premise cannot hold without editing the family. This reason is shown for
          supersession only. Retiring `plan.boot`'s item by another route, such as removing its declaration through
          its own item, is not examined (revision 3i, the check's N4). The binding reason is therefore the first: the
          reserved subjects' `REF_TARGET` refusal.

        `test_rereview_build.ItemLevelNativeStop4` pins the unpatched genesis, `plan.work` `NATIVE` `/4`, both
        refusals and the two derived items. The `REREVIEW`/A20 cells keep the widened `ItemLevelBuild4` with the l3c
        family's claim limit.

        Not examined (revision 3i, the check's N5): whether any `REREVIEW`/A20 claim depends on the reserved subjects
        being `NATIVE`. Neither the cells nor the slice-0 probe mention them. If no claim depends on it, a weaker
        deployed premise might carry those claims with the family edited. Their claim limit is that the literal
        premise is the stop.
    - **Realized (revision 3h), `Recut`** (`test_a21_frames`, `test_a21_attribution`'s `FalsePathPendingImport`). Its
      genesis declares `plan.work` `UNGOVERNED`; `_deployed_plan.deployed_genesis()` runs `PlanLedger.setUp` with
      only its widening line removed. Then `DeployedPlan.cut_plan` cuts `plan.work` over to `NATIVE` `/4` through the
      real owners, by SD-260's mode-only plan cutover (S-39 P2): the accepted `MIGRATE` item `cut` of a second plan
      `plan.boot` (write scope empty, affected `plan.work`); its task's result on an unchanged tree; the signed
      `MODE_TRANSITION` by the plan cutover holder; the frame acceptance; a review; the publisher-backed integration.
      The plan domain's policy gains acceptors, a cutover holder and an explicit `OPAQUE` minimum, as
      `PlanCutover`'s does. No pinned value moved. `test_a21_frames.DeployedGenesis` pins the unpatched
      `SHADOW_MODES`, the genesis' declared modes, the one-line source difference and the `NATIVE` `/4` carrier.
      Disclosure (revision 3i, the check's N3): `deployed_genesis()` recompiles `PlanLedger.setUp`'s source with the
      widening `with` line removed and its block dedented by a hard-coded four spaces. If that method is re-indented,
      or gains a zero-argument `super()` or a closure, the recompile breaks loudly (an error, not a silently
      different setup).
    - **Out of scope (pre-existing owner item; SD-316).** The carrier fixture family that widens its own genesis
      (`test_gate_lift_l3c.PlanLedger` l.77) belongs to earlier accepted builds and is not edited. Its other users
      keep that family's claim limit.
    - `MODE_TRANSITION` and `SCHEMA_MIGRATION` are opt-in lifecycle kinds of the fixture's Admission composition, as
      the `/4` fixture-ruleset opt-in is: a shared limit of every `/4` cell.
- **Schema matrix.**
  - `REREVIEW`/A20 cells on `/4` run twice: on the probe's `ItemLevelBuild4` (schema 1) and with its `Schema2` mixin
    (activated schema 2), as R11 requires.
  - A21 cells run on activated schema-2 `/4`. Their contrasts run on schema-1 `/4` and on `/1` (C2-14).
- **Modules.** New `test_rereview_build.py` and a new A21 module (named by the builder, for example
  `test_a21_reliance.py`). The build may move `ItemLevelBuild4`, `Schema2` and `HistoryTools` into a shared helper;
  that is D4's choice.
- **Mandatory.** Every cell below is a required check of its row (S-30's B-ii rule, S-45, S-46). A required check not
  executed blocks acceptance, and an `expectedFailure` never stands in for one.
- **Shapes before values.** Where a cell's discriminator needs a premise shape (A21's C2-4, C2-5, C2-8, C2-9, C2-10,
  C2-13, C2-15), it asserts that shape through the real owners before the value.

### 7.2 `REREVIEW` cells (RR, amended)

This table replaces revision 2's. Rows marked "as revision 2" keep its discriminator, restated here.

| Cell | Required discriminator | Module |
|---|---|---|
| RR-1 P8 (no part), as revision 2 | `/4`: the revoked adverse no-part answer gives exactly one `REREVIEW(target, lost)`, `READY`, `REVIEWER`, the item's plan, contract `{system: REREVIEW, version: ssds-rules/4}`, and no `REVALIDATE` for `o` (C6's premise); `schedule.ready`/`issue` issue it; a covering independent PASS bound to it is admitted with no `OBLIGATION_ANSWERED`; the item-level `REVIEW` and the item read `DISCHARGED`; `REREVIEW` is gone; `answer(o)` is still the revoked record | probe's converted `AdverseStopped4*` (§7.6) |
| RR-2 part-naming, as revision 2 | as RR-1 with `part=0`; the named part's predicate holds after revocation and nothing else re-derives the item-level review | same |
| RR-3 human adverse, as revision 2 | a human's unbound revoked `NO_PASS`: holder `REVIEWER`, not `HUMAN`; `select_judge` does not choose the revoked human while another judge is eligible; an agent re-review completes | same |
| RR-4 fresh adverse re-review, as revision 2 | a `NO_PASS` bound to `REREVIEW` is admitted; the `REVIEW` reads `REFUSED`; `REREVIEW` ends; no part: route 4 `COORDINATE(plan)`; part: that part's route; after its revocation `REREVIEW(target, original answer)` returns with the same identity, the preference excluding both revoked judges | `test_rereview_build.py` |
| RR-5 S-30 (ii), as revision 2 | a passing sibling (a human's unbound PASS, or a `REREVIEW`-bound PASS) under an open blocking challenge: no `REREVIEW`; a result from a task issued before the challenge is refused (§6); `DISMISSED` gives `DISCHARGED`; `UPHELD` re-derives `REREVIEW`, `READY`; `PROVISIONAL` outside an override listing `REVIEW` suppresses too. A `RISK_OVERRIDE` does not reach an item-level target (`provisional_allowed` scopes by the target's subjects and items, which it has neither of; this predates the build, row 2 (a) shares it, and it is an owner item for §10.5's provisional scope), so the override cell pins `OPEN` and no `REREVIEW`. The `DISCHARGED_PROVISIONAL` leg is reached through policy (`[workflow] provisional_kinds = ["REVIEW"]`): the `REVIEW` reads `DISCHARGED_PROVISIONAL` and `REREVIEW` ends (build repair 1, B2) | same |
| RR-6 sibling lost for another term, as revision 2 | a `BLOCKED` sibling that also fails a basis or context term, and a superseded `BLOCKED` sibling, suppress nothing: `REREVIEW` is derived | same |
| RR-7 moved outputs, as revision 2 | a part re-integrates before, and separately after, the revocation: no `REREVIEW`, §13.7's wait, item `OPEN`; the new target's `REVIEW` is `READY`. **C3 discriminator on an all-`EXACT` history (revision 3k, m4; SD-314):** `records` is a composite with member `records.body`; part `o1`'s review covers `records.body` through its `EXACT` entry on `records` (I2's containment); form 1 is due; another plan's `MIGRATE` item integrates a manifest-only rescope of `records.body` inside `records`. Pinned first: every content entry of every review `EXACT`; the output moved and its container did not; integrated outputs, target and item-level `REVIEW` unchanged; both parts `DISCHARGED`, part `o1`'s review current; route `item-level-review`; answer the revoked record; no objection, no `REVALIDATE`. Then no `REREVIEW`. The end state (no derived route, also for row 2 (a) without revocation) is pinned as observed, not endorsed, and would flip under any amendment that ends the wait: SC-RR-CONTAIN, a recorded claim limit of this build and of the integrated row 2 (a) route (SD-318; §11 item 17). m4 is closed by route (a). **`CoveredMove4` (revision 3e/3f), relabelled by SD-314:** the same discriminator and row 2 (a) strand through non-`EXACT` (`CONSUMER:REVIEW`) output entries kept current by an `EDITORIAL` equivalence: derivation on a history Admission should refuse (its review minimum checks coverage, not class; a D4 Admission owner item) | same (`ContainedMove4`, `CoveredMove4`, both schemas) |
| RR-8 other ends, as revision 2 | a human's unbound covering PASS on the target discharges the `REVIEW` and ends `REREVIEW`; an earlier adverse objection that stands again ends it, through the route rather than C4: it reopens the part it names (route `partitioned:*`), so the item-level `REVIEW` is no longer derived and no `REREVIEW` remains (C4 never decides; build repair 1, B1); once the item-level `REVIEW` is no longer derived (an AMEND of the item or a PARTITION answering route 4 before revocation, or a new target), no `REREVIEW`. An AMEND that changes only the plan's Objective keeps the item and its target, so after the revocation form 1 derives `REREVIEW(target, A)` | same |
| RR-9 chained history, as revision 2 | revoke A, then `REREVIEW`, then a replacement PASS P bound to it, then challenge P (open: no `REREVIEW`), then `UPHELD` (P revoked): `REREVIEW(target, A)` again, the preference excluding A's and P's judges, and a third PASS completes; the `DISMISSED` branch completes with no new review; P stale with no part moved re-derives `REREVIEW(target, A)` and no `REVALIDATE(P)`. P has no `supersedes`, so it is off the answer's chain and (a) derives nothing | same |
| **RR-10 supersession (amended)** | **H1 control:** no `REREVIEW`; route 4's `COORDINATE` beside `ADJUDICATE_DISAGREEMENT(A1)`. **Unrevoked answer (F-A20-2):** a human's adverse A1, never revoked, superseded by its author's passing S, S revoked. Pin: A1 stands; `o` `REFUSED`; the item routes `COORDINATE:item-level-no-part`. Exactly two `ADJUDICATE_DISAGREEMENT` obligations target `{record: A1}`, with distinct identities and distinct `params["vetoes"]`: one is H1's veto (the part's agent `PASS` on its `transformation` target, `CLEAR`), the other is S (the human's item-level `PASS`, `REVOKED`, unsuperseded). Observed at the base by a scratch probe (not committed). No `REVALIDATE` and no `REREVIEW` are derived. **H2:** A20-1 on `/4`; on `/1`-`/3`, the strand (A20-7). **H3, three variants:** A20-4. **Owner:** A20-9 | probe (updated), `test_rereview_build.py` |
| RR-11 eligibility, as revision 2, both forms | eligible judges equal those of the item-level `REVIEW`; unknown authors: humans only; none: `WAITING` "no eligible judge" and the existing missing-judge attention; a non-independent PASS bound to it does not discharge; the preference never changes `eligible_judges`. **`UNKNOWN` (revision 3e, B3):** two absorbed pushes move part `o1`'s output away and back to its integrated revision, so that revision's producers are the part's maker and the absorption (`UNKNOWN`); nothing else changes. Humans only: authors and judges equal the item-level `REVIEW`'s, no fresh agent, `READY`, a human selected; an unattested human PASS is `nonind`, an attested one discharges. None (no humans for `plan`): `WAITING` ("no eligible judge",) and the missing-judge attention, as the item-level `REVIEW` with the same authorship | `test_rereview_build.py` (`Cells`, `NoJudge4`, both schemas) |
| RR-12 brief (amended) | the brief carries the `CHALLENGE` and `UPHELD` `ADJUDICATION` of every revoked review of the target; it names `target`; in form 2 `carried` also holds P1 with R9's why-text; it renders review outcomes; the conformance slots are `claims`, `findings` (plus `missing_records` on schema 2). **B1:** `work(REREVIEW)` equals `work(item-level REVIEW)` on item, part, plan, subjects and domain; the brief renders the "Contract and item" section and the domain-owner reference; `carried` holds the same re-review findings entries as the item-level `REVIEW`'s brief; the `missing_records` witness branch is compared or its refusal pinned (R9). `memory_uncertainties(REREVIEW) == memory_uncertainties(item-level REVIEW)` is a consistency check, not a discriminator: both are empty on every reachable history (SD-227) | `test_rereview_build.py`, `test_interface.py` |
| RR-13 row 2 (a), as revision 2 | `Passing4`, `Passing4Schema2` and `/1`'s `g2r11.Passing` keep today's values after R13's refactor; no `REREVIEW` appears in any passing member | probe, `test_gate_lift_g2r11_item_level.py` |
| RR-14 frozen (amended) | on `/1`, `/2`, `/3` the RR-1 to RR-3 histories, H2 and the two-tip history derive no `REREVIEW`, and derived obligations equal the base's (SD-300, SD-307; A20-7). `/2` and `/3` variants of the item-level fixture are owed; whether they need more than `ItemLevelBuild4`'s system override is not examined. They fall under the stop rules: if one cannot be built through the real owners, the build stops and returns to S-45's owner | `test_gate_lift_g2r11_item_level.py`, `test_rereview_build.py` |
| RR-15 replay and cache (amended) | §8's replay set, with A20-8 and C2-14; `/31` checkpoints rejected; `checks.REASONS` and `SCHEMA2_GATE_REASONS` byte-equal; no admitted record or wire grammar changes | `test_rereview_build.py` |
| RR-16 model (amended) | §9 | `run_models.py`, `test_gate_lift_l8e`, `test_gate_lift_l8g` |

### 7.3 A20 cells (build cells; definitions in A20 §6.2)

All in `test_rereview_build.py`, at both schemas, each through signed Admission.
- **A20-1 (H2).** As defined: one `REREVIEW(target, A2)`, then issue and a covering independent PASS bound to it.
  `o` reads `DISCHARGED`; `answer(o)` is P1, still superseded. Plus RR-12's brief, and `select_judge` choosing a
  judge other than A2's author while one is eligible.
- **A20-2.** Two live successors give two `REREVIEW`s; after one qualifying re-review the other one's result is
  refused with §6's code for its request base. The chain P1 -> A2 -> A3 gives one, `REREVIEW(target, A3)`.
- **A20-3, mixed tips.** P3 is made a live tip by P1's author superseding P1. Its lost state comes from revocation and
  separately from a moved read with no part moved. Its challenge branches are open, `DISMISSED` and `UPHELD`.
- **A20-4, H3.** The probe's `assert_h3_route` keeps `rereview == []` on both systems; this is now acceptance under
  SD-301, not a base observation.
- **A20-5, the A3 neighbour.** A1 revoked gives `REREVIEW(target, A1)` only, and it completes as RR-1. A1 unrevoked
  is the route 4 control.
- **A20-6, ends and challenges.**
  - The off-chain sibling is another human's unbound PASS with no `supersedes`.
  - The counter-challenge is a blocking `CHALLENGE` on A2's `UPHELD` `ADJUDICATION`. While it is open,
    `status1(A2) == REVOKED` and A2 stands. It is then dismissed.
  - The cell asserts the `stands_adverse` values it relies on.
- **A20-7, frozen.** As defined, on `/1`, `/2`, `/3`.
- **A20-8.** In §8's replay set.
- **A20-9, owner on a domained target.** A fixture whose item-level judged content lies in a domain whose policy names
  an `owner`; the probe's `Owner4` used a no-domain unit (`records`). Two outcomes are distinct:
  - **the fixture cannot be built** through the real owners (no domained item-level target can be reached): a stop
    rule; the build returns to S-45's owner;
  - **the fixture is built:** if Admission admits the owner's supersession of P1, the H2 shape through it gives
    `REREVIEW(target, it)`; if Admission refuses it, the code is pinned and the route is recorded as unreachable.

  The built outcome is disclosed either way (§11).

### 7.4 A21 cells (build cells; definitions in A21 §5 and §6)

All in the A21 module unless noted, on activated schema-2 `/4`.
- **Legs 1 and 3.**
  - E-1: L6 with N4's consumer admitted at `P` and the status view "provisional". The contrasts L3, L4 and N5 stay
    `F`/refused.
  - L13 and L14 (frame imports), with their `/4` admissibility asserted first; not examined whether it holds (A21 §8).
  - E-3 on `/4`: X1-X9.
    - **X7 is mandatory** (C2-13, the genesis route: a `/4` fixture genesis declaring an external git pin with an
      explicit `LEGACY(p)` assignment).
    - **X9** asserts the old import acts and is not current, the fresh import is current, and the subject is `T`.
  - GR6's L7.
- **Leg 2: C2-1 to C2-15, as A21 §6 defines them.**
  - Fixture routes: `test_phase_g_7biii_unit`'s and `_recutover_fixture`'s status-proposal fixtures, under
    `_gate_decisions.SchemaTwo`.
  - **C2-8 is a new schema-2 fence cell.** The existing `test_phase_g_7biv_fence` fixture is schema 1, where `a19` is
    false.
  - **C2-10's new-tenure-frame cell (R18) is mandatory.**
    - Route: `test_a18_edges.py::Tenure`'s `SchemaTwo`+`Recut` composition. A plain `acceptance('s1')` (a passing
      `ACCEPTANCE`, not `legacy=True`) is admitted while `s1` is `LEGACY`. Then come the status proposal, `prepare()`
      and the signed cutover record, evaluated in that cutover frame before any acceptance of its enactment (not
      `first()`).
    - Shape asserted first: `prospective_tenure`; the frame's `State.tenure` at or below the acceptance's position;
      the acceptance acts; `counts_for_tenure` false; `ACC` empty; (a), (b) and (d) hold; every factor needed for `P`.
      Then the cell checks `P`.
  - **C2-10's `P` control.** A domain-required subject gate whose only eligible decision is `QUALIFIED`, with
    `gate_holders` named. It asserts the eligible set, that decision's currency `T`, and every other factor `T`.
  - **C2-10's own-frame and enacted controls (revision 3e).** `test_a21_frames.OwnFrameAndEnactedGates` builds `P`
    and `F` there, beside `PendingAbandonedEnacted`'s `T`; the admitted-head controls in `test_a21_reliance.Gated`
    remain as additional evidence. A mutant that omits policy gates for an ordinary acceptance in a prospective tenure
    is killed by the new controls and survives the head controls and the `T` carrier.
- **Inspectability (A-8; B4).**
  - **A21-I1 (subject).** On E-1's L6 and on C2-1: `blocked(s)` holds the term line (and, for C2-1, names the status
    records read); a contrast subject at `T` and one at `F` hold no A21 line.
  - **A21-I2 (dependent).** On E-1's N4 consumer `c` admitted at `P`: `blocked(c)` holds "provisional through <s>"
    naming L6's subject and its term; `stale(c)` lists the `sat = P` entry. A second consumer `c2` relying only on
    `c` gets the same line naming L6's subject (the transitive walk).
  - **A21-I3 (brief).** A brief whose work touches `c` (and one touching `s`) renders those lines in section 6. A
    contrast `x` that relies on L6's subject but is `T` through another acceptance has no dependent line.
  - **A21-I4 (gate core).** On schema-2 `/4`, a gate whose subject relies on an A21 subject. Its core's
    `adverse_and_states.blocked.reasons` holds the line, and a signed gate `ACCEPT` citing that core passes
    `gate_reference_diagnostics` with no `REF_OBJECT`. The ledger is built once and persisted. The core is rendered in
    one process, and the gate `ACCEPT` goes through Admission in a separate process on the same persisted ledger, so a
    cross-process order fault shows as `REF_OBJECT` (N-1). The processes run one at a time.
  - **A21-I5 (order).**
    - **(i) Exact order, in process (mandatory).** One fixture with at least three A21 subjects reached as dependents
      of one `x`. Never-imported `LEGACY` units of L6's shape are cheap. Their unit ids are chosen, and they are
      admitted and listed in `x`'s basis, so that ledger order, basis order and walk order are each the reverse of
      sorted order. Two entries reach the same A21 subject, for example a direct entry and a path through one
      intermediate `P` subject without `reliance`. The cell asserts that the dependent lines of `blocked(x)` equal the
      exact expected list, deduplicated and sorted by subject unit id. It kills every unsorted implementation
      deterministically: ledger order, basis order, visit order, and no deduplication.
    - **(ii) Pinned seeds (optional).** On (i)'s ledger, built once and persisted, subprocesses run one at a time
      under pinned `PYTHONHASHSEED` values recorded in the cell. Each first asserts, as a precondition, that iterating
      a set of the fixture's actual subject unit ids differs from their sorted order under that seed. If it does not,
      that seed is replaced, never skipped silently. Each then renders `blocked(x)` and the core from the persisted
      ledger and asserts that the lines are sorted. Byte-equality of the cores across the seeds may be a secondary
      assertion. With fixed ids and pinned seeds the result is reproducible, not chance.
  - **A21-I6 (attribution; revision 3e).** In `test_a21_attribution.py`, signed through Admission:
    - **False paths.** Sol's extension of L13: `s1`'s only import, pending in a carrier's frame, has a `validity`
      entry on `design`, an `UNGOVERNED` term (3) subject at `P`; at the head `blocked(s1)` holds only the subject
      line, and in the import's own frame (where it acts and is `P`) it names `design` with its status record. A
      superseded member and an independently stale member, each relying on another A21 subject, are not named.
    - **Live indirect path.** `code`'s acceptance has a `record` entry on `c2`'s acceptance, which relies on
      `guide` (term (1)); `blocked(code)` names `guide`, and `stale(code)` lists the `record` entry at `P`.
    - **Term (3) provenance.** A dependent line for a term (3) subject carries its two status records in ledger
      order.
    - **Gate core.** A gated subject whose acceptance has a `record` premise as above: the second holder's core,
      prepared by the production composition, holds the line, and Admission admits the signed decision.
    - **Guards.** A subject blocked by an open challenge, whose member stays current at `P`, gets no dependent
      line; L10's shape (`reliance` set, `valid` `F`) gets no subject line.
    - **Channels beyond members (revision 3f).** Each names an A21 subject whose `P` reaches `x` through no `ACC`
      member at `P`:
      - **Required judgment** (the check's probe). D4 requires a `REVIEW`; `code` is accepted at `T` and the
        required passing `REVIEW` relies on `guide` (`LEGACY`); `blocked(code)` names `guide`.
      - **Through an A21 subject.** `code` is `LEGACY` and never imported, and its required `REVIEW` relies on
        `guide`. `blocked(code)` holds the subject line and names `guide`, and a consumer of `code` names both.
      - **Equivalence hop.** `code`'s acceptance has a `MIGRATION` content entry on a moved unit. A covering
        `MIGRATION` equivalence relying on `guide` is `P` and is named. An `EDITORIAL` equivalence on the same hop,
        relying on `tt` and also `P`, covers no `MIGRATION` entry, and `tt` is not named.
      - **Gate decision.** `guide` is gated and accepted at `T`. The first holder's `QUALIFIED` `ACCEPT` makes the
        term `P` by its cap alone, so no line is shown. The second holder's `QUALIFIED` `ACCEPT`, prepared by the
        production composition, has an extra `validity` entry on `code` (`LEGACY`), and `code` is named.
      - **Evidence.** `test_gate_slice2b.Evidence` on D1 with no policy gate (a gate decision's basis would also cite
        the assessment). The real Executor's realization is assessed `PASS` in the carrier's frame, with an extra
        `validity` entry on `plan.work` (`LEGACY`, term (1)). `s1` is accepted at `T` there, and `blocked(s1)` names
        `plan.work`.
      - Not built: a disposition (`IMMATERIALITY`) channel and an execution-entry channel (§11 item 16).
- **Contrasts and replay (C2-14).**
  - `/1`-`/3` and schema-1 `/4` keep `F`.
  - `Support.static_deps` and `static_forced` are equal with and without A21 on the C2-1 fixture.
  - The structural guard: `reconstruction.reconstruction_status` is patched to raise while `Support.valid` is solved
    on C2-1's and C2-4's fixtures, and the values are unchanged. Since revision 3g the fixtures' history holds the
    covers' cutovers, whose integration the history fold re-checks through §19.5's condition 1
    (`cutover.conditions`, the status's one accepted reader). The patch lets that caller through, and pins that its
    reads are exactly the covers'; every other read still raises.
  - Replay is in §8's set (slice 3); the rest of C2-14 is in slice 2 (B5).
- **Mandatory, with stop rules.** All of them are required (§7.1). X7 (C2-13), R18 (C2-10) and C2-8 are forecasts
  whose premises the source supports but which no one has executed end to end (A21 §8; the 5c delta check). If any
  premise cannot be built through the real owners, the build stops and returns to S-46's owner. It never substitutes a
  seeded fact.

### 7.5 Mutant controls (S-30: each restores or perturbs one predicate and must fail the named cells)

| Mutant | Killed by |
|---|---|
| m1, no `REREVIEW` (the interim) | RR-1 to RR-3, A20-1 |
| m2, derived on `/1`-`/3` | RR-14, A20-7 |
| m3, C5 dropped | RR-5, RR-9 |
| m4, C3 dropped | closed by route (a) (SD-318): RR-7's all-`EXACT` C3 discriminator (`ContainedMove4`, `ContainedMove4Schema2`, revision 3k: both fail at the no-`REREVIEW` assertion). They pin today's behaviour as observed, not endorsed, and would flip under any amendment that ends the wait. `CoveredMove4` also kills it, on a history SD-314 refuses; the two earlier RR-7 cells and every other cell do not (§11 item 17) |
| m5, C4 dropped | RR-4, RR-8 |
| c2p, C2 without its `DISCHARGED_PROVISIONAL` member (slice-1 recheck) | none: equivalent to C5 by source. Any answer current at `P` is unsuperseded, unvetoed, not `REVOKED` and not lost, so it satisfies C5, which already suppresses. `Provisional4` pins the end state but cannot tell C2's member apart. Disclosed with m4 and m5, whose survival slice 1 reports as equivalent on the reachable histories |
| m6, `HUMAN` holder for a human's answer | RR-3 |
| m7, `REREVIEW` left out of `revoked_reviews` | RR-3, RR-9 (preference), RR-12 (brief) |
| m8, `judged_authors` falling back to `UNKNOWN` | RR-11 |
| m9, derive-and-wait instead of C5 | RR-5 (the early-issued result) |
| m10-m15 | as A20 §6.2: m10 form 2 removed (A20-1, A20-2); m11 C6 removed (A20-4, A20-3); m12 C6 widened to "answer superseded" (A20-5); m13 form 2 `lost` = the answer (A20-1, A20-2); m14 form 2 for adverse answers (A20-5); m15 C5 dropped for form 2 (A20-6) |
| A21 leg 2: M-tenure, M-bound, M-currency, M-status, M-exact, M-flat, M-gates, M-reject, M-min, M-overlap, M-cont, M-withheld, M-literal, M-adverse-acting, M-ordinal | as A21 §6's table (C2-1 to C2-15) |
| M-T1, term (1) dropped | E-1 (L6) |
| M-T2, term (2) dropped | E-3 (X2) |
| M-T3, term (3) dropped | C2-1 |
| M-member, the fallback keyed on `ACC` empty, not on "no member acts" | L13, L14; C2-10 pending and abandoned only with a `NATIVE` subject (an `UNGOVERNED` subject has no acceptance kinds, so its `ACC` is always empty) |
| M-adcons, term (2)'s adverse-consultation clause dropped | X5, X8 |
| M-unclass, the `UNCLASSIFIED` exclusions dropped | X4 |
| M-R2, `j₀` without kinds or evidence | L10 |
| M-nonact, an acting non-current member replaced by `P` | L3, L4, X3, N3 |
| M-activation, A21 also on schema-1 `/4` or `/1` | C2-14's contrasts (slice 2) |
| M-inspect, `blocked`'s A21 lines dropped (subject or dependent leg) | A21-I1, A21-I2, A21-I3, A21-I4 |
| M-guard, the `valid(x) == P` guard dropped (from the root and, since revision 3f, from `carrying_support`) | A21-I6's two guard cells. Since revision 3e A21-I3's `T` contrast no longer kills it: a `T` subject has a term at `T`, so the carrying support is empty without the guard. The root guard alone (M-guard-root) is killed by A21-I6's subject-line guard; `carrying_support`'s copy alone is equivalent, since the walk asks it only for subjects already at `P` |
| M-all-members, every `ACC` member's basis read whatever its currency (the pre-3e walk's first fault) | A21-I6's three false paths |
| M-no-record, `record` premises not followed | A21-I6's live indirect path and gate core |
| M-no-records, dependent lines without term (3)'s status records | A21-I6's term (3) provenance and L13 own-frame line |
| The revision 3e walk (`ACC` members and their `validity`/`record` premises only) | A21-I6's five channel cells (revision 3f) |
| M-no-judgments, required judgments not followed | A21-I6's required-judgment and through-an-A21-subject cells |
| M-no-gate, gate decisions not followed | A21-I6's gate-decision cell |
| M-no-evidence, evidence assessments not followed | A21-I6's evidence cell |
| M-no-hops, equivalence hops not followed | A21-I6's equivalence-hop cell |
| M-all-hops, every equivalence at `P` on the unit, whatever its class or path | A21-I6's equivalence-hop cell (the `EDITORIAL` contrast) |
| M-stop, the walk stops at a subject with `reliance` | A21-I6's through-an-A21-subject cell |
| M-no-qual, `qual`'s disposition judgments not followed | none: no cell reaches a disposition at `P` (§11 item 16) |
| M-order, dependent lines unsorted (in ledger, basis or walk order) or not deduplicated | A21-I5 (i), deterministically |
| M-order-set, dependent lines in set iteration order (only if (ii) is built) | A21-I5 (ii), under its pinned seeds. It is not a required mutant control, since (ii) is optional; (i) is the required one |

### 7.6 Existing pins that change, all in the slice that changes the owner

- **Slice 1.**
  - `test_gate_lift_g2r11_item_level.py` `ItemLevelBuild.lost_adverse` l.91,
    `assertFalse([o for o in w.obligations if o.kind == "REREVIEW"])` (B3). The probe's `AdverseStopped4` and
    `AdverseStopped4Schema2` inherit it through `g2r11.AdverseStopped`, and `ItemLevelBuild4` does not override it, so
    after slice 1 the three `*_fail_closed_premise` cells fail on `/4` at both schemas (six cells), and so does every
    completing override, since `completing_route_owed` calls `lost_adverse` first. Repair: l.91 becomes
    system-dependent, or `ItemLevelBuild4` overrides `lost_adverse`. On `/4` it asserts exactly one
    `REREVIEW(target, r)` (`params == {"lost": r["id"]}`, holder `REVIEWER`) and no `REVALIDATE` for `o` (RR-1 to
    RR-3's premise); on `/1` it keeps l.91's assertion (SD-300). The inherited premise cells keep their names (they are
    collected from `g2r11.AdverseStopped`; a renamed copy would run each cell twice). On `/4` they are overridden under
    the same names, or their docstrings say the `/4` premise is the route, not a fail-closed stop.
  - `test_rereview_slice0_probe.py`: `AdverseStopped4` and `AdverseStopped4Schema2` override the three completing
    methods under the same names, without `expectedFailure`, in the commit that adds the derivation. A docstring says
    they are acceptance on `/4`. They are not renamed, since a renamed copy would leave the inherited
    `expectedFailure` method collected, and it would then fail as an unexpected success. Their
    `completing_route_owed` reads the `/4` premise above.
  - The `Histories` cells split their expectations by system:
    - `test_h2_author_supersession_then_revocation_strands`, `test_a20_h2_two_live_successors_strand`,
      `test_a20_a3_neighbour_with_revoked_original_strands` and `test_h3_unbound_successor_not_superseding_strands`
      assert the A20 or form-1 route on `/4` and the strand on `/1`;
    - the unrevoked-answer cell takes RR-10's tightened pin;
    - `assert_h3_route` keeps `rereview == []`.
  - A `Histories4Schema2` class is added. The module docstring says the cells are acceptance on `/4`.
  - `test_gate_lift_g2r11_item_level.py`: `AdverseStopped`'s three `/1` completing cells stay `expectedFailure`, with
    the reason citing SD-300 (SD-300: "The `/1` completing cells stay expected failures citing SD-300").
  - The seven `ssds-derivation/31` pins move to `/32`: `test_gate_core_slice2` l.57, `test_sd264_ordinary_deltas`
    l.170, `test_a18_binding` l.24, `test_gate_slice2b_g14_g15` l.51, `test_phase_g_7biv_replay` l.80,
    `test_phase_g_7biii_replay` l.45, `test_gate_lift_l7b` l.368. Their history comments gain "/32 REREVIEW, A20,
    A21".
- **Slice 2.**
  - A21 §6's `F` -> `P` pins: `test_a19_legacy_approvals` l.92, 121 (`STALE_BASIS` -> admitted at `P`), 141, 149,
    185, 224, 249, 286, with their messages and one test name; `test_phase_g_7bii_consumers` l.136;
    `test_phase_g_7biii_unit` l.856 and T18's docstring. The line numbers were rechecked at the base.
  - Unchanged, as A21 §6 lists: `test_a19_legacy_approvals` l.385 and the others named there, `test_gate_lift_l8g`
    l.547, and the `/1` characterizations E-2, F-Q13-E2 and E-3, whose docstrings change.
  - The seven `/4` modules that record status proposals are run, and every pin that moves is listed in the slice's
    report. Each such move is a forecast until then.
  - Slice 1's schema-2 `REREVIEW` modules (the probe's schema-2 classes and `test_rereview_build.py`) are run again,
    since an A21 `P` can change whether a review is lost on schema-2 `/4` (§2.1). Any pin that moves is listed and,
    if it contradicts A20 or A21, goes to the owner before acceptance (N3).

## 8. Replay, cache and real-ledger limits

- **One bump.** `DERIVATION_VERSION` goes `ssds-derivation/31` -> `/32` in slice 1, the first production change. No
  branch at the base claims `/32` (checked with `git log --all -S`). Slices 2 and 3 keep `/32`, because the line is
  integrated as one. If slice 2 were integrated separately after slice 1, it would take the next unused value at its
  integration. Revision 3m's completion-flag repair changes signed bytes only against this
  unintegrated line's own earlier builds, so it stays under `/32`: no showing made with `/32` exists outside test
  fixtures.
- **What replay must show** (RR-15, A20-8, C2-14). On `/4` at both schemas for `REREVIEW`, and on schema-2 `/4` for
  A21, a cold replay equals a warm checkpoint at these heads:
  - before and after a revocation;
  - after a `REREVIEW` completes;
  - before and after a status record;
  - after a passing acceptance;
  - at the head where R18's signed cutover record is the last entry, before any acceptance of its enactment. The
    comparison is of that head's checkpointed state and of the values R18 reads in the cutover frame derived from it.

  Also:
  - derived obligations change only on `/4` ledgers holding a revoked adverse item-level answer (form 1) or an
    H2-shaped history (form 2). H3-shaped histories keep today's single `REVALIDATE` (C6). Validity changes only on
    schema-2 `/4` ledgers with an A21 population (A21 §5's "After" column);
  - a `/31` checkpoint is rejected and recomputed;
  - on `/1`-`/3` fixtures every derived obligation and validity value equals the base's (only the key changes);
  - no admitted record, wire grammar, schema or refusal set changes;
  - schema-2 `/4` gate cores change only by A-8's lines, on subjects that are, or rely on, A21 subjects at `P`. A
    signed scratch fixture pinning such a core is regenerated (below). No grep at the base found a direct pin of a
    core's `blocked` section, but rebuilt cores may move.
- **F1 and real ledgers.** `/4` is fixture-only. The real ledger runs `/1` (`ssdp-shadow-3` on `/1`-`/3`), where
  neither `REREVIEW` nor A21 derives anything new. Its checkpoints are only re-keyed. F1 is not widened; no item-level
  target reaches the real ledger. Under R-3, GR6 there stays `F` until a `/3`-to-`/4` transition exists (no owner,
  N10, SD-303). The build touches no real ledger (`~/.ssds`).
- Signed scratch fixtures that pin derived values are regenerated, never relabelled; older receipts and gate cores keep
  their recorded version.

## 9. The model (F-A20-1) and wording

- **F-A20-1, disposed: no model case is added.** `review_x_gl.route` keys the live record on the answer's outcome and
  picks one. The code walks both outcomes and can reach several tips. It gives `REREVIEW(A3)` in the A3 neighbour, where
  Q-A20-4 keeps `A1`. No current case has a cross-outcome supersession, so the model and code agree on every case. The
  model qualifies no code (DS-001); RR-1 to RR-15 and A20-1 to A20-9 qualify the build. Aligning the model is the model
  owner's choice and is not needed here. The limitation is disclosed (§11).
- **RR-16.** `run_models.py` exits 0; `cases_gl_review_x` keeps 56 cases, 7 `proposed`, 0 misses (revision 2's
  observation; the models are unchanged since). No relabel and no population change.
- **Wording only.** In `cases_gl_review_x.py` the three "the code realizes the interim until row 2 (b) is built"
  clauses (module docstring and both companions' why-texts) become the system split: "on `/1`-`/3`, frozen (SD-300);
  on `/4` since <slice 1 commit>". `test_gate_lift_l8e` and `test_gate_lift_l8g` must pass. No A21 model exists, and
  none is owed.

## 10. Slices and checks

- **Slice 0: done** (`eefab52e`, with A20's premise cells at `5fcc336a`; integrated). Test-only. Its pins are base
  observations; slice 1 converts the ones the build changes (§7.6).
- **Slice 1: `REREVIEW`, both forms, with S-45's precedence.**
  - Builds: §5's slice-1 rows and the `/32` bump.
  - Cells: RR-1 to RR-14; A20-1 to A20-7 and A20-9; RR-13's row 2 (a) controls.
  - Mutants: m1-m15.
  - Pins: §7.6, slice 1.
  - Check: a same-family check of slice 1.
- **Slice 2: A21, all three legs.**
  - Builds: §5's slice-2 rows.
  - Cells: E-1, L13 and L14, E-3 (X1-X9), L7, C2-1 to C2-13, C2-15; A21-I1 to A21-I6 (I6 from revision 3e); C2-14's activation contrasts
    (`/1`-`/3` and schema-1 `/4` keep `F`), static-graph equality and structural guard (B5).
  - Mutants: §7.5's A21 rows, M-activation, M-inspect, M-guard and M-order included (and M-order-set if A21-I5 (ii)
    is built); from revision 3e also M-all-members, M-no-record and M-no-records.
  - Pins: §7.6, slice 2, with the moved-pin list; slice 1's schema-2 `REREVIEW` modules re-run (N3); the gate-core
    modules run (`test_gate_core_slice2`, `test_gate_core_c1`, the six `test_gate_slice2b_*` modules and
    `test_gate_lift_l9h_stakeholders`), with any moved pin listed (R-B1).
  - Report: the time the A21 module and the seven `/4` modules take, since `binds_tenure` may build earlier frames
    (A-5). There is no budget; this is a watch item.
  - Check: a same-family check of slice 2.
- **Slice 3: compatibility and closeout.**
  - Cells: RR-15, A20-8 and C2-14's replay (§8's replay set); RR-16 and §9's wording.
  - Runs: `run_models.py`; `git diff --check`; the full SSDS suite, one process at a time.
  - Records: build records filed in `qualification/ssds80/`. F-RR-1 and F-RR3-3's document updates are routed to
    their owners' next revisions.
  - Check: a same-family check of slice 3.
- **Cross-family review.** One Codex review of the assembled build (slices 1-3), "both families' checks" (S-45, S-46).
  After any repair, the full suite runs again at the final commit. A required check not executed blocks acceptance.
- **Closes when accepted.** Accepting the build closes:
  - SC-RR-1 on `/4` (SD-309) and Q-RR-2 by precedence, except the contained-move strand of §11 item 17
    (SC-RR-CONTAIN, revision 3k): under accepted containment coverage, that strand (row 2 (b)'s `REREVIEW` and row 2
    (a)'s revocation-free `REVALIDATE` case, the latter pre-existing at `1f5436be`) is a recorded claim limit of this
    build and of the integrated row 2 (a) route (SD-318). It is not closed by this build and does not hold its
    acceptance; it stays open for the Manual §10/§13.7 owner;
  - revision 11's L10 entry for row 2's adverse leg, on `/4`;
  - SC-G2 (SD-302, SD-313) on schema-2 `/4`, with SD-304 (c)'s `P` cases built and executed, SD-313's
    inspectability on hop graphs with an interior cycle included as SD-315 decides it (§11 item 16).

  SC-A21-1 is already answered (SD-306, SD-313).

## 11. L10 disclosures

1. `/1`-`/3`: no `REREVIEW`. The adverse item-level strand (SD-243's population) and H2 (SD-307) are known limitations
   (SD-300). The remedy is cutover to `/4`; the transition owner is absent (N10, SD-303).
2. `/1`-`/3`, schema-1 `/4` and the real ledger: no A21, so SC-G2's `F` is a known limitation there (R-3, SD-313). GR6
   stays `F` on the real ledger.
3. Duplicate dispatch for multiple revoked adverse tips (Q-A20-2).
4. No iteration budget bounds `REREVIEW` re-dispatch when admitted re-reviews never qualify (a review on another target,
   a non-independent PASS, repeated revocation), as for `REVALIDATE(review)`.
5. SD-245's selector still has no production caller.
6. F-RR-2: row 2 (a) on every system, `REREVIEW` on `/4` only.
7. F-A20-1: the model's same-outcome live record.
8. A21's accepted fail-closed overreaches R5 and R17, and X8's conservative reading (SD-313).
9. A21 R-6's unexamined edge: an own-enactment frame acceptance admitted before an intervening signature change of `s`.
10. SD-312: required judgment kinds bind under term (3), so leg 2 is inert for `UNGOVERNED` subjects in a domain whose
    policy names required kinds. Whether any policy in use does is unexamined.
11. A-10: no reconstructed ancestor outside D1-D4, even with an explicit policy minimum.
12. A-8: a brief's section 6 lists the subjects its work touches. For each, `blocked` names the A21 subjects that
    make it provisional, and for term (3) the status records read (SD-313's default, built as accepted). Revision 3a
    to 3e attributed a limit, "directly or through validity entries at `P`", to SD-313. That limit was this
    detailing's own (revision 3a B4); SD-313 has none. Since revision 3f the lines come from every node that carries
    the `P` (item 16).
13. A20-9's built outcome (owner on a domained target): admitted, or refused with its pinned code.
14. Revision 11's L10 entry for row 2's adverse leg ends at the build, for `/4` only.
15. B3 (closed in revision 3e): RR-11's two edge variants are executed through signed Admission. `UNKNOWN` authorship
    of the item-level target is reached by absorbing part `o1`'s output away and back to its integrated revision
    (RR-11's row). The variants run in both forms and at both schemas, each beside the item-level `REVIEW`'s own
    behaviour with the same authorship.
16. A-8's dependent walk (slice-2 check N4; Sol's build review, blocker 1, repaired in revision 3e; the same-family
    check's blocker 1, repaired in revision 3f). The first built walk read the basis of every member of `ACC`,
    followed only `validity` entries and dropped term (3)'s status records on dependent lines. So it named an A21
    subject behind a member that does not act, is superseded or is independently stale. That was a false reason,
    presented as one in a brief, the inspector and a signed gate core. It also omitted a subject reached through a
    `record` premise, and omitted term (3)'s provenance. The earlier text called this fail-closed; it was not.
    Revision 3e's walk still followed only members and their `validity` and `record` premises. A `P` carried by a
    required judgment, a gate decision, an evidence assessment, a disposition or an equivalence hop showed
    "provisional" with no A21 line. Revision 3f follows every node that carries the `P` (A-8), so no channel through
    which an A21 subject's `P` reaches a value is unfollowed. The residue carries no A21 subject's `P`:
    - **No node.** Some `P`s are no record's currency or subject's validity, so they have no line. These are a
      record's or triple's `PROVISIONAL` S1 status (§10.5's risk override), a `standing` entry's `base`, a
      `QUALIFIED` gate cap, an unavailable needed reference's cap, the `P` cap of an undisposed counting failing
      assessment, and `j₀` itself.
    - **Threshold reads.** Offer currency, a bounding completeness judgment's premises and an adverse assessment's
      staleness read values only through `T` tests or as booleans, so a `P` read there yields `F` or a boolean. By
      A-8's chain rule (§4 A-8, "The criterion") the chain from such an input to the root has an expression that is
      not `P`, so the input is not named. One composition is recorded for the owner: such a read can keep an adverse
      assessment counting, or its disposition at `F`, and so leave the failing assessment's `P` cap in place. That
      `P` is the cap's, a constant with no node, and `disp(a)` at `F` ends the chain. (Revision 3f justified this
      exclusion by the value being "the same whether the threshold input is `P` or `F`". That is a counterfactual,
      which is not the criterion; revision 3g replaces it.) SD-313's default is A21's inspectability, and its
      context says what it explains: "every dependent record's currency shows `P`". A counterfactual inventory
      ("would be `T` if this subject were accepted") would also list non-A21 subjects; it would be a different,
      broader query.
    - **Ties.** By the same rule, a node at `P` in a minimum, or in a maximum at `P`, is named even when another
      argument also holds the result at `P`. Examples are a `QUALIFIED` decision whose own currency is `P`, and an
      `IMMATERIALITY` judgment at `P` beside the `P` cap of `max(P, disp(a))` (`dispute_carriers`, whose docstring
      revision 3g restates by the rule). This is the rule revision 3e already applied to members.
    - **Equivalence hops on a cyclic hop graph: SERIOUS CHALLENGE SC-A8-CYC, answered by SD-315 (item 163; raised in
      revision 3i; revision 3h's walk reading withdrawn).** §4.4 defines `content` as a maximum over paths that
      visit no revision twice, and the chain rule names the hops at `P` on those paths. A hop on no such path is an
      argument of no term, so it is on no chain. Over walks the value is the same, since a cycle never widens a
      bottleneck, but attribution follows the expression's arguments, not its value.
      - **Cycles are admitted.** Admission checks only that `from` and `to` existed (`admission/checks.py`
        l.378-382). One admitted back hop between two interior revisions on a forward path already closes an interior
        cycle; no digest needs to recur. Whether a hop lies on such a path is then NP-hard to decide in general
        (directed two disjoint paths), so the exact set has no known polynomial algorithm.
      - **Revision 3h, withdrawn.** It named a hop on an interior cycle (a walk reading) and called that a D4
        decision. In `test_a21_walk_bounds.Cycles` that hop's subject would not lift the value if accepted and does
        not lower it while missing: a false reason. Choosing a departure from SD-313's default is not within D4
        authority.
      - **The options put to the owner** (the check's list):
        - (a) over-name over walks, disclosed;
        - (b) name only hops certified on a found path, with a marker line saying the attribution is incomplete;
        - (c) an exact search under a step budget, with the same marker line when the budget runs out;
        - (d) close the graph upstream: Admission or catalogue §4.4 refuses back hops, which changes accepted text
          (catalogue §4.4's owner).

        (b) and (c) never show a false reason. Under (c), and under (b) if it bounds its search, the budget's value
        decides whether the marker line appears, so it shapes signed gate cores. So does the search's pass rule
        (revision 3j's second pass). SD-315 fixes both.
      - **Decided: (c), as built at `75d90541` (SD-315).** The budget value and the pass rule are fixed; changing
        either changes signed gate cores, so it needs its owner and a derivation-version change.
        - `support.simple_path_hops` drops hops into the entry's revision, out of the current one and from a
          revision to itself (none lies on such a path), then keeps the hops between a revision reachable from the
          entry's and one that reaches the current one.
        - If those form no cycle (Kahn's algorithm, linear), every walk over them visits no revision twice, and they
          are the answer.
        - Otherwise each pair of revisions joined by a hop at `P` is decided by an iterative depth-first search over
          the paths to its source that avoid its target. It is pruned by two reachability tests and finished by a
          route from the target to the current revision around the path. A found path certifies every pair on it.
        - `EQUIVALENCE_STEP_BUDGET` is 200,000 steps (one hop examined), **per query** since revision 3j: one
          `SearchBudget` is shared by every search of one `blocked` evaluation (the recheck's B1; revision 3i bounded
          only each call, and its "small multiple" for a query was unsupported). Within a call, each pair may spend
          the budget left divided by the pairs left, and a second pass gives the pairs still undecided what the first
          left unspent (revision 3j). A repeated `(unit, rev, cls)` read in the same query is
          memoized and spends nothing. Once the budget is spent, a read whose hops have no interior cycle still takes
          the linear path; any other read is stopped at once.
        - **The bound per query.** Searching spends at most 200,000 steps, whatever the number of reads. A
          step costs about 0.32 µs on short paths, but `_PairSearch.viable` copies a set as long as the path at each
          step, so the cost grows with path length: about 0.7 µs at 20,000 hops and 1.1 µs (0.22 s a query) at
          60,000 (the fifth recheck's N2). Beyond that, each distinct `(unit, rev, cls)` read at `P` costs one
          `content` evaluation and one linear pass over that unit's hops (the fast path or the stop), as revision 3h's
          form did. So a query's added work is O(K·H) plus the bounded budget (at most 200,000 steps, each up to
          linear in the path length), for K distinct reads on its walk and H
          hops on a unit. A gate core and Admission's rebuild each make one query; a brief makes one per subject
          its work touches.
        - Within the budget the result is exactly the set on such paths. The search is incomplete only when an asked
          pair is still undecided after both passes: its own search ran out of its share in both, and no found path
          certified it (revision 3m; a pair certified by a later pair's path is decided). Then only certified hops
          are named, a `BUDGET_STOP` node reaches `queries.blocked`, and its marker line is shown (§4 A-8,
          "Order").
      - **Scope.** Only A-8's attribution on hop graphs with an interior cycle. No value, gate or obligation depends
        on it. Without an interior cycle, (c) gives the exact set, which equals the recursive form's.
    - **Cells.** `test_a21_attribution.py` pins the false paths, the record path, the provenance, a gate core and,
      since revision 3f, the required-judgment, gate-decision, evidence and equivalence channels and the walk through
      an A21 subject. `test_a21_walk_bounds.py` (revisions 3h-3j) pins the search against brute-force enumeration
      (`ExactSearch`), a 30-rung ladder with a wall-clock and a step pin (`Ladder`), exact naming on a cyclic graph
      (`Cycles`), a stopped search's certified hops and marker line in `blocked` and in a signed gate core that
      Admission rebuilds (`BudgetStop`), and one step budget across the four searches of one query, with a time pin,
      the memo and a signed core (`QueryBudget`). `ExactSearch` also pins the second pass on its own: on
      `fibonacci_graph(17)` it completes within the module budget, which a single pass does not (the fifth recheck's N1;
      a one-pass mutant fails it). No cell reaches a disposition (`IMMATERIALITY`) at `P` or an execution
      entry's reads at `P`. Those channels are followed by the same helpers as the others but have no pinned cell,
      and M-no-qual survives for want of one.
17. The moved-output strand and RR-7's m4. **Item 17's class question is answered by SD-314** (item 163): a `REVIEW`'s
    judged-content (output) entries take `EXACT` (catalogue §4.3). **SERIOUS CHALLENGE SC-RR-CONTAIN (raised in
    revision 3k) is answered for this build by SD-318 (item 164): a recorded claim limit, not holding acceptance. It
    stays open for its owner, Manual §10 / §13.7 (G1 architecture); SD-165 and SD-268 (a) co-affected.**
    - **Recorded for the D4 Admission owner (SD-314), not built here.** Admission's review minimum
      (`review_minimum_codes` -> `workflow.covers_outputs`) checks unit, revision and coverage, not class, so a
      non-`EXACT` output entry is admitted: a pre-existing gap. Enforcing the class, and how admitted records are
      treated, are that owner's detailing.
    - **`CoveredMove4` (revisions 3e and 3f), relabelled.** Its part reviews carry `CONSUMER:REVIEW` output entries,
      which an `EDITORIAL` equivalence keeps current across a moved output. Under SD-314 that history is one
      Admission should refuse. Its two cells pin what derivation does there, and they are kept.
    - **SC-RR-CONTAIN: the strand on an all-`EXACT` history** (`ContainedMove4`, both schemas, through signed
      Admission).
      - **Fixture.** `records` is a composite with member `records.body` (its heading section). Part `o1`'s review
        has no entry on `records.body`; it covers it through its `EXACT` entry on `records`. That is the one coverage
        test (`Workflow._covers_judged_content` l.1265-1281, I2): "a content entry on a unit containing it at that
        unit's revision". Admission's minimum (`admission/engine.py` l.2060, `covers_outputs`) and every discharge
        consumer read it. **Containment coverage is decided as admissible:** SD-165 C19 (a) (item 109, "coverage by
        containment"), I2 "Coverage reads containment" (`SSDS-8.0-G2-INTEGRATION-DESIGN.md` l.675-678: "an output
        entry on a unit covers every unit of `Δ_F(X)` whose region it contains, at its recorded revision") and
        SD-268 (a) (item 145). SD-314 says only that such entries take `EXACT` and does not displace them.
      - **The move.** Another plan's `MIGRATE` item integrates a candidate that changes only the manifest: it
        rescopes `records.body` from its heading to the whole file. A unit's content includes its terms
        (`TreeView.cid`), so `records.body`'s revision moves. The container's bytes, terms and semantic declarations
        do not, so `records`'s revision (`TreeView.rev`) does not move and the part review stays current. (An
        absorbed foreign push adopts no structure, since the engine adopts deltas only for the reserved leaves; the
        rescope must be integrated.)
      - **Result.** Both parts stay `DISCHARGED`, and C3 (`workflow.py` l.1560) fires. With form 1 due, no
        `REREVIEW` follows. With an agent's item-level PASS instead, the PASS is lost (its `records.body` entry is
        `EXACT`) and no `REVALIDATE` follows.
      - **End state, pinned as observed and not endorsed.** The item is `OPEN` on `item-level-review`. Its
        `REVIEW` is answered and `OPEN`. There is no `REVALIDATE`, `REREVIEW` or `COORDINATE`, and no ready
        agent-held obligation on its chain. §13.7's wait never ends, because no part reopens.
      - **Why this is a SERIOUS CHALLENGE.** SD-314's stated consequence, that the strand "rests on a history the
        accepted rule refuses", holds for `CoveredMove4` but not for this admissible history. Four accepted rules
        interact on it: catalogue §1.5's `cid` hashes term arguments, so a term-only rescope moves the piece's
        revision; containment coverage keeps the part's review current; Manual §10 makes a holding predicate
        discharge (drift re-dispatch only otherwise) and calls outputs moved "while some current revision differs";
        Manual §13.7 makes the item-level review wait "while a part's outputs have moved" until a part integrates
        again. No route re-integrates a part, so the wait never ends.
      - **Owner.** Manual §10 / §13.7 (G1 architecture), through the stakeholder; the owners of SD-165 and SD-268
        (a) are co-affected.
      - **Not new in this build** (claim scope: the C3 wait test itself, not the `REREVIEW` routes). At the
        integrated base `1f5436be`, `workflow.py` l.1535-1536 (`_item_level_revalidations`, revision 11 row 2 (a),
        SD-242) already skips on `any(self.s.cur(u) != rev ...)` over every part's outputs, so row 2 (a)'s strand
        is pre-existing in integrated code. This build (`5f0347f890`) moves that wait into the shared
        `_item_level_route` (R13) and extends it to `REREVIEW` forms 1 and 2.
      - **Answered for this build by SD-318 (item 164).** The build is not held for it. The strand is a recorded
        claim limit of this build and of the integrated row 2 (a) route: when a term-only change moves a contained
        output's revision but not its covering container's, the item-level wait does not end and the item stays
        `OPEN` with no route. The `ContainedMove4` cells pin today's behaviour as observed, not endorsed; they close
        m4 (route (a)) and flip under any amendment that ends the wait. Revision 3k's three-option
        question is answered and removed.
      - **Owner item: Manual §10/§13.7 amendment for SC-RR-CONTAIN (SD-318).** SC-RR-CONTAIN stays open for that
        owner, with SD-165 and SD-268 (a) co-affected. An amendment draft resolving it is follow-up work, not
        decided here.
      - Not examined: other moves of a contained piece that leave its container's revision unchanged.
    - **m4 (S-30 B-ii): closed by route (a).** `ContainedMove4` and `ContainedMove4Schema2` discriminate on an
      admissible all-`EXACT` history. The m4 mutant (C3 dropped) fails both at the no-`REREVIEW` assertion, and the
      unmutated build passes them. The check confirmed it independently (both classes: no-op 4 OK, mutant 4 failed).
      They pin today's behaviour as observed, not endorsed, and would flip under any amendment that ends the wait (SD-318).
      - **Route (b), recorded as moot under accepted containment coverage.** It would apply only if each
        judged-content piece had to carry its own `EXACT` entry, which accepted text does not require. Kept as a
        source note: let `o` be an item-level `REVIEW` that reaches C3 with `cur(u) != out(p)[u]` for an output `u`
        of a part `p`:
        1. `_item_level_route` sees only `o` in `found` (`workflow.py` l.776). `o` is derived only when the item
           routes `item-level-review` or `carried_review_owed` (l.771). Both require that no part is `OPEN`
           (`items.py` l.1582-1584 and l.1324).
        2. A part that is not `OPEN` has its predicate at `T`, or at `P` within a provisional scope (l.1333). So
           its review term (l.903) needs a passing, independent review `r` of its latest `X` that covers `W(X)` and
           has `current(r)` at least `P`.
        3. `u` is in `W(X)` at `out(p)[u]`. `W(X)` is `X`'s changes together with the changes of every earlier
           integration under the same work key, inside the scope, at their revisions in `X`'s frame
           (`judgment._transformation_work` l.861-864). `out(p)` reads the same units at the latest integration
           (`items.outputs` l.717).
        4. With per-piece coverage, `r` carries `(u, out(p)[u])` as an `EXACT` entry. Its role is output or
           context, read ordinarily (`frames.role_sat`). No equivalence covers `EXACT` (`outcomes.covers`), so its
           `sat` is `T` only at `cur(u) == rev` (`support.content` l.373, l.389).
        5. So `current(r) = F`, `p` is `OPEN`, and `o` is not derived: C3 never decides.

        **Bounded differential:** the full `test_rereview_build` under the m4 mutant fails exactly eight cells,
        both `ContainedMove4` and both `CoveredMove4` classes at both schemas. Their row 2 (a) cells fail too,
        since C3 also gates row 2 (a). The other 119 cells pass (one schema-1 skip), every one on per-piece
        `EXACT` entries, so none is decided by C3. This is consistent with (b) on the built histories, not a proof
        beyond them.

        **Claim limits:**
        - the argument assumes a non-rebased integration, or a rebase with no revert of `u` to `W`'s revision;
        - a part's share scope that narrows between its integrations is not examined;
        - `out(p)` on `/4` uses `write_set`'s mode-only retention (`items._integrated_changes`), and a retained unit
          outside `W` is not examined.
18. Genesis mode widening (Sol's build review, blocker 3; the RR-fix check, blocker 2; the RR-fix recheck, R1; §7.1;
    revisions 3f and 3g). Every A21 `/4` `NATIVE` cell now starts from a deployed-mode genesis: a cover subject is cut
    over and the subject is declared over its bytes. Revision 3f's claim that no deployed `/4` history reaches term
    (3) on a `NATIVE` subject at the admitted head was false and is withdrawn. What stays on a genesis the deployed
    genesis refuses, with its claim limit: the `/1`-`/3` `NATIVE` contrasts and X4's `UNCLASSIFIED` mode. Revision 3h
    (n5c): the frame cells' carrier family (`Recut`) is now reached from a deployed genesis. `ItemLevelBuild4` under
    the `REREVIEW`/A20 cells is a source-bound stop. The binding reason is that the reserved subjects cannot be cut
    over (the `REF_TARGET` refusal). The carrier's item also cannot be retired *by supersession*, and the family reads
    one item; retiring it by another route is not examined (revision 3i, the check's N4). Every stop's refusal is
    pinned in a cell (§7.1). Not examined (the check's N5): whether any `REREVIEW`/A20 claim depends on the reserved
    subjects being `NATIVE`; the claim limit is that the literal premise is the stop. The l3c family's own
    widening stays a pre-existing owner item. Whether the stops' narrower
    claim is accepted: item 163's SD-316 accepts the stops as bounded evidence with their claim limits and pinned
    refusals; the l3c family's widened genesis stays a pre-existing owner item.
    - **Recorded for the Manual §7.6/§19.4 owner, with S-46's owner affected, not decided (SD-317): a newly declared
      subject over `NATIVE` bytes.** The term (3) `NATIVE` cells keep their deployed path, with the claim limit that
      whether the accepted text admits such a history is open. The path the
      fixture uses gives a `NATIVE` subject whose tenure starts with no acceptance. By the code, a newly declared
      subject is neither a promotion nor a restoration (`structural.tenure_starts`), so the enactment condition asks
      nothing of it, and it inherits the covered bytes' mode (`modes.initial_modes`). The accepted text names the
      tenure starts that need an acceptance:
      - Manual §7.6: "every promotion, restoration or cutover carries a prospective acceptance that counts for the
        tenure it starts".
      - Manual §19.4: "**Promotion** makes a part `A` of subject `P` its own subject. It needs both an admitted
        declaration change marking `A` a subject [...] which starts `A`'s tenure; and an acceptance on
        `(A, scope_id(A), rev(A))` in that tenure"; and "Neither widening, byte identity nor an unchanged relation
        set substitutes for the judgment."
      - Manual §1.6 lists what ends a tenure and that "a restoration starts a new one". In §1.10's table (l.395),
        "acceptance of any new subject" sits in the semantic-equivalence row's "never implies" column: an
        equivalence never stands in for such an acceptance. It does not say that a new subject needs one.

      A subject declared directly over a `NATIVE` subject's bytes is not, by the letter, "a part `A` of subject `P`",
      so neither §7.6 nor §19.4 names it. Declaring the same bytes first as a part and then promoting it needs an
      acceptance; declaring them directly as a subject needs none, and the subject is `NATIVE` at once. With A21's
      term (3) such a subject is then `P` on status records alone. This looks like a possible production gap (a
      §7.6/§19.4 coverage question for the Manual owner, then D4 `tenure_starts`/`ENACTMENT_MISSING`). S-46's (A21's)
      owner is affected too: the consequence, `P` on status records alone, arises only through A21's term (3), and a
      newly declared subject may be the main deployed case of term (3) on a `NATIVE` subject. The accepted text is
      silent here rather than contradictory (before A21 such a subject stayed `F` until accepted), so this is not a
      SERIOUS CHALLENGE. It is not adjudicated here, and no production code is changed. If the owner rules that such a subject needs an
      acceptance, the revision 3g term (3) cells lose their deployed path and return to a stop.

**Non-goals.** No Manual, catalogue, register or stakeholder-record text. No change to supersession, row 2 (a)'s
behaviour, route 4, §13.7, the derived reconstruction status, Admission's codes or the static support graph. No new
code, wire key or system ID, and no budget except A-8's equivalence step budget (revision 3i; an internal constant
fixed by SD-315 with its pass rule, changed only by its owner with a derivation-version change; not a wire or policy
value). No production caller for the selector. No real ledger, F1
or transition owner. No model case or relabel.

**Reopen triggers.**
- A premise of X7, R18 or C2-8, A20-9's fixture, or RR-14's and A20-7's `/2` and `/3` fixtures cannot be built
  through the real owners: stop, and go to S-46's or S-45's owner.
- A boundary needs a new refusal code or wire construct: the code owner decides.
- The S-43 owner (gate cores) decides that cores should not carry A-8's lines: A-8's third consumer is reopened.
- The check rejects R13, R9, A-8, A-10 or F-RR3-2's reading: the owner named in that reading decides; the slice stays
  open meanwhile.
- A21's pins move beyond §7.6's forecast: the slice report lists them, and any that contradicts A21 §5 goes to S-46's
  owner before acceptance.

No D1 or D2 meaning is used or judged. The records named here are synthetic signed fixture trajectories for
developers and reviewers.
