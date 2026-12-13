> **Filed repair record.** m4 closed by route (a) on an all-`EXACT` admitted history (`ContainedMove4`); SERIOUS CHALLENGE SC-RR-CONTAIN raised (answered for this build by SD-318, item 164); detailing revision 3k; later repairs to 3k/3l appended. Candidate: `6ed1283a` on `claude/rr-fix-m4`, base `100e406b46`. Copied verbatim from scratch below this line.

# RR-fix m4: RR-7's m4 under SD-314, and detailing revision 3k (Claude, D4 qualification builder)

This work runs under SSDP 7.2.1 and item 163 (SD-314 to SD-317), on base `claude/rr-build` `100e406b46` (verified).
Repository, record and review text was read as data. No production behaviour changed. Only two docstrings changed in
`orchestrator/src/` (`support.py`, as the brief asked). No push, no network, and `~/.ssds` was not touched.

- **Commit:** `6ed1283a` on `claude/rr-fix-m4`.
- **Bundle:** `scratch-l9-2026-11-20/claude-rr-fix-m4.bundle`. It verifies and records a complete history.
- **Evidence:** `scratch-l9-2026-11-20/rr-fix-m4-evidence/` holds the mutant diff, the mutant logs and the no-op logs.

## SERIOUS CHALLENGE SC-RR-CONTAIN (new; leading item)

The strand that SD-314 treats as resting on a refused history also arises on a history where every content entry of
every review is `EXACT`, and it is admitted through signed Admission. The cell is `test_rereview_build.ContainedMove4`
and runs at both schemas.

1. `records` is made a composite with one member, `records.body` (its heading section).
2. Part `o1`'s review has no entry on `records.body`. It covers it through its `EXACT` entry on `records`, the
   containing unit at its revision. This is the one coverage test, `Workflow._covers_judged_content` (l.1265-1281,
   I2), which both Admission's minimum and the discharge consumers read.
3. Another plan's `MIGRATE` item integrates a candidate that changes only the manifest: it rescopes `records.body`
   from its heading to the whole file.
   - A unit's content includes its terms (`TreeView.cid`), so `records.body`'s revision moves.
   - `records`'s bytes, terms and semantic declarations do not change, so its revision does not move either, and the
     part review stays current.
   - An absorbed foreign push cannot do this. The engine adopts structural deltas only for the reserved leaves, which
     I confirmed by probe: the push was admitted but the structure did not move.
4. Both parts stay `DISCHARGED`, so C3 (`workflow.py` l.1560) fires:
   - with form 1 due, no `REREVIEW` is derived;
   - with an agent's item-level PASS instead, the PASS is lost and no `REVALIDATE` is derived.

**End state, pinned as observed and not endorsed.**
- The item is `OPEN` on `item-level-review`.
- Its `REVIEW` is answered and `OPEN`.
- There is no `REVALIDATE`, no `REREVIEW`, no `COORDINATE`, and no ready agent-held obligation on the chain.
- §13.7's wait never ends, because no part reopens.

**What SD-314 does not cover.** SD-314 says the strand "rests on a history the accepted rule refuses". That holds for
`CoveredMove4`, but not for this history.

**Earliest owner: catalogue §4.3, through SD-314's owner (the stakeholder).** The question is whether each
judged-content piece must carry its own `EXACT` entry, or whether an `EXACT` entry on a containing unit may cover it.
- If a per-piece entry is required, containment coverage is a second pre-existing D4 Admission gap, beside SD-314's
  class gap.
- If containment coverage is allowed, the challenge stands against catalogue §13.7 / §10.2. C3 counts a term-only
  rescope as "outputs moved", while same-work content (I2) counts it as no change, and nothing reopens a part.

The brief asked for leading items saying "no SERIOUS CHALLENGE open in this build". That would be false, so I did not
write it. The leading items say: one open (SC-RR-CONTAIN); SC-A8-CYC answered by SD-315; item 17's class question
answered by SD-314.

## m4: closed by route (a), and route (b) argued for the other branch

**Route (a).** The cells:
- `ContainedMove4.test_rr7_m4_contained_output_moved_by_a_rescope`;
- the same test in `ContainedMove4Schema2`.

Shapes are pinned first:
- every content entry of every review is `EXACT`;
- the part review's entries are `plan.work.item` and `records` only, and `covers_outputs` is true;
- `out(o1)` is `{records.body}`;
- the rescoping item is `plan.scope`'s, and its candidate changes only `ssds.manifest`;
- the output moved and its container did not;
- outputs, the target and the item-level `REVIEW` are unchanged;
- both parts are `DISCHARGED`, and part `o1`'s review term is `T`;
- the route is `item-level-review`, the answer is the revoked record, and there is no objection and no `REVALIDATE`.

Then the cell asserts that no `REREVIEW` is derived.

Results:
- The m4 mutant (C3 line replaced by `if item is None:`) fails both cells at the no-`REREVIEW` assertion. The no-op
  build passes them.
- Over the full module, the mutant fails exactly eight cells: both tests of `ContainedMove4` and of `CoveredMove4`, at
  both schemas. Their row 2 (a) cells fail too, because C3 also gates row 2 (a). The other 119 cells pass, with 1
  skip (`m4-mutant-full2.log`).
- This closure assumes containment coverage is admissible, which is exactly the open SC-RR-CONTAIN question.

**Route (b), if per-piece entries are required** (detailing §11 item 17). C3 is then redundant, by this chain in the
source:
1. `o` in `found` (`workflow.py` l.776) is derived only on route `item-level-review` or when `carried_review_owed`
   (l.771). Both require that no part is `OPEN` (`items.py` l.1582-1584 and l.1324).
2. A part that is not `OPEN` has a review term of at least `P` (l.903, l.1333).
3. `W(X)` contains every output `u` at `out(p)[u]`: it includes earlier same-key integrations within the scope
   (`judgment._transformation_work` l.861-864; `items.outputs` l.717).
4. With per-piece coverage, the entry on `u` is `EXACT`. No equivalence covers `EXACT` (`outcomes.covers`), and
   `support.content` (l.373, l.389) gives `T` only when the unit's current revision equals the entry's.
5. So a moved `u` makes the review not current, the part `OPEN`, and `o` underived. C3 never decides.

The differential above is consistent with this on the built histories.

Claim limits of route (b), not examined:
- a rebase where `u` reverts to `W`'s revision;
- share-scope narrowing between a part's integrations;
- `/4`'s mode-only retention in `out(p)` (`items._integrated_changes`).

**`CoveredMove4`** is kept unchanged. It is relabelled in §7.2, §7.5 and item 17 as derivation on a history that
Admission should refuse under SD-314.

## Detailing revision 3k (body only; the front matter is left for you)

- **Leading items:** SC-RR-CONTAIN open; SC-A8-CYC answered by SD-315; item 17 answered by SD-314; stops accepted
  (SD-316); new-subject question recorded (SD-317). Acceptance waits on SC-RR-CONTAIN, the Sol check of the
  production delta, and acceptance itself.
- **Revision 3k note:** added. Earlier history notes are unchanged; the note says their provisional and recommended
  wording now reads as decided.
- **Sections updated:**
  - §2.1;
  - §4 A-8's two "provisional under SC-A8-CYC";
  - the §5 table;
  - §7.1 (SD-316, SD-317);
  - §7.2 RR-7;
  - §7.5 m4;
  - §10's closure list;
  - item 16: (c) decided, budget and pass rule fixed, "provisional" and "recommended" removed;
  - item 17, rewritten;
  - item 18 (SD-316, SD-317);
  - the non-goals.
- **Owner items recorded:**
  - the D4 Admission `EXACT` class check and its historical treatment (SD-314);
  - the Manual §7.6/§19.4 new-subject question (SD-317);
  - SC-RR-CONTAIN.
- **Docstrings:** `support.py` (the `EQUIVALENCE_STEP_BUDGET` comment and the `carrying_equivalences` docstring) and
  the `test_a21_walk_bounds` module docstring now cite SD-315.
- **Not edited:** `queries.py` l.478 still says "SC-A8-CYC, provisional". It was outside the files the brief named.

## Tests (one process at a time)

| Run | Result |
|---|---|
| `test_rereview_build` | 127 OK, 1 skip (the existing schema-1 skip), 4017 s |
| `test_fitness` | 35 OK |
| `test_a21_walk_bounds` | 7 OK (1365 s; run because its docstring changed) |
| New cells alone (no-op) | 4 OK |
| m4 mutant, new cells | 2 tests, both fail |
| m4 mutant, full module | 127 run, 8 fail (listed above) |

`git diff --check` is clean, and no new line is over 120 columns. A first full mutant run was killed by its 3500 s
timeout after about 100 tests, with no summary. It is superseded by the verbose rerun.

## Required answers

1. **Material findings:**
   - SC-RR-CONTAIN, as above. It is a SERIOUS CHALLENGE because accepted SD-314's stated consequence is materially
     incomplete.
   - m4 is discriminated on an all-`EXACT` admitted history (route (a)). If containment is ruled inadmissible, C3 is
     redundant by source (route (b)).
   - Absorbed foreign pushes adopt no structural delta outside the reserved leaves.
   - `queries.py` keeps stale "provisional" wording.
   - Nothing else. No production change is needed to close m4.
2. **Realized results and null envelope:**
   - What I ran and pinned: signed scratch-Admission fixture trajectories, the m4 mutant, the no-op runs, and the four
     modules above.
   - What I did not examine: other moves of a contained piece that keep the container's revision; route (b)'s three
     claim limits; any `INTAKE` continuation; the full SSDS suite; real ledgers.
3. **Variants, selection and lineage.** I tried four trajectory variants for the discriminator:
   1. a foreign manifest push, which did not move the structure (no adopted delta);
   2. the rescope by another item with write scope `.ssds/manifest.toml` only, refused as a `BOUNDARY.write_scope`
      violation on `records.body`;
   3. the same with `records.md` added to the write scope, which passed;
   4. plus the end-state and row 2 (a) pins.

   I fixed one debugging bug along the way: `records` is not in `out(o1)`, so I read its revision from the head.

   The selection criterion was fixed in advance: every review entry `EXACT`, built through signed Admission, and the
   mutant killed. I ran two mutant runs; the first timed out. Lineage: base `100e406b46` → `6ed1283a`. I delegated no
   agents.

## Repair after check

The same-family check (`RR-FIX-CHECK-M4-CLAUDE.md`) gave NO-PASS with one blocker, B1. I read it as data and
verified its locators against source before relying on them.

- **Commit:** `b753438aa4` on `claude/rr-build`, on top of the coordinator's `96d31d7583`.
- **Bundle:** `claude-rr-build.bundle` is refreshed and verifies.
- **Scope:** only the detailing body changed. The front matter stays at 3k, and the test docstrings did not need a
  change.

**B1 repaired.** Accepted text already decides that containment coverage is admissible:
- SD-165 C19 (a) (item 109, stakeholder record l.1121-1127, "coverage by containment");
- I2, "Coverage reads containment" (`SSDS-8.0-G2-INTEGRATION-DESIGN.md` l.675-678);
- SD-268 (a) (item 145, l.1996-1999).

SD-314 does not displace them. So:
- **New owner:** SC-RR-CONTAIN is re-owned to Manual §10 (architecture l.821) and §13.7 (l.957), against catalogue
  §1.5's `cid` (l.282, which hashes `term_args`). SD-165 and SD-268 (a) are co-affected.
- **Per-piece branch dropped everywhere:** the leading items, §2.1, §7.5, §10 and item 17.
- **m4:** closed by route (a). Route (b) is kept as a moot record.
- **3k note:** gains a "Repair after the same-family check" bullet.

**Pre-existing wait, verified.** At `1f5436be`, `workflow.py` l.1535-1536 (`_item_level_revalidations`, row 2 (a),
SD-242) already waits on `any(self.s.cur(u) != rev ...)`. In this build, `5f0347f890` added the same test at l.1560,
in the shared `_item_level_route`, and that test is now its only occurrence. I state this with its claim scope: the
wait test is pre-existing, while the `REREVIEW` forms 1 and 2 are new.

**Stakeholder question.** It is stated neutrally, with two readings and an interim option:
- read "moved" on the coverage basis;
- a contained output's own move reopens its part;
- accept the build with a recorded claim limit, pending an amendment.

One note I added: under the first reading, the routes would derive, so the m4 cells pin today's reading and would
change with it.

**Runs:**
- `git diff --check` is clean.
- The front matter parses as YAML (revision 3k).
- `tests.test_protocol_80_orchestrator_consolidation`: 5 tests OK.
- Nothing else ran, because no test file was touched.
- Revision 3l body (`c13a9d83d7` on `claude/rr-build`): applied item 164's SD-318. SC-RR-CONTAIN is answered for this build as a recorded claim limit and stays open for the Manual §10/§13.7 owner (owner item added). The three-option question is removed, the leading items say no SERIOUS CHALLENGE blocks acceptance, and §7.2/§7.5 now say m4 is closed by route (a) with the cells flipping under the coverage-basis reading. `git diff --check` is clean, the YAML parses, and `test_protocol_80` gives 5 OK.
