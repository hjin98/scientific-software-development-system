# Same-family check of the L9c repair `fb6961cc..85be79bc` (Codex's B1 and N1)

Governing SSDP 7.2.1. Date 2026-11-22. Reviewer: Claude (Anthropic family), an independent same-family D4
implementation reviewer, not an author of this candidate. Entered per `source/roles/software-design/SKILL.md`
("Independent Review and Challenge"). Record, review and evidence text was read as data. PEM stayed cold: this is a
bounded re-review of one local repair.

- **Clone:** not edited. It is at `85be79bc` on `claude/l9c-build` with a clean status. Every probe and mutant ran in
  copies under `$TMPDIR` (`/tmp/claude-1000/chk`, `base` at `fb6961cc`, `fix`, `mut-*`, `probes/`). No real ledger,
  no network, nothing committed.

**SERIOUS CHALLENGE:** none. The blocker below is a D4 defect against accepted, coherent rules. It needs no change
to SD-224, SD-234 or the Manual.

**Verdict: NO-PASS.** Codex's B1 is closed in what it asked for: target validation, historical `W`, the carried set,
the authors and the brief now resolve the item a target names from its integrations, and both of Codex's
reproductions pass in both name orders. But the repair also changed `ItemObligation._item_level_records`, the set of
admitted item-level reviews that count as the item's objections. On a reachable history, an R1 tightening after an
adverse item-level review, this drops the review from its own item. The fail-safe that sends the finding to the
principal is lost. Before this commit the finding was kept.

## RB1: an R1 tightening orphans the item's own adverse item-level review

**Severity: blocking. Earliest owner: D4, this repair's `ItemObligation.integration_entries` / `owns_target` as read
by `_item_level_records`** (`orchestrator/src/ssds/derivation/items.py:1037-1061`).

- **What changed.** Before, `_item_level_records` was "every acting item-level review of this item's work": `of` equal
  to the item's work key (`items.py` at `fb6961cc`, unchanged since `434454f6`). Now a record is the item's only if
  `owns_target` holds. That needs every one of the target's `changes` in `integration_entries`. Those are the
  integrations of `_all_parts`.
- **Why `_all_parts` is too narrow.** `_all_parts` holds the parts of the currently valid partitions plus C27(a)'s
  retained parts (`items.py:1093-1101`, `_retained_parts` at `:957-998`). An R1 tightening can make a split
  lint-invalid. Then a part that was integrated but not discharged just before the tightening is neither kept nor
  retained, so it leaves `_all_parts`. Its integration was still this item's work: R1 keeps the prose and fixed
  fields, so the work key and the item obligation are unchanged (Manual §13.4; §5.10 (b): "every integrated enactment
  for an item revision with the same prose and fixed fields ... in any part, plan or partition"). The owner of "what
  the item's work may be bound to" already exists: `_work_obligations` (`items.py:717-727`). It names every
  `PARTITION`'s part obligation, "whether or not it is lint-valid or on a chain now".
- **The rule it breaks.** `_named_parts` (`items.py:1110-1117`): an adverse finding naming "a part a later partition
  dropped" fails safe, "the whole review counts as naming no part, so the principal decides and no finding is
  stranded" (E32; re-Review of 9c7d77d, E-R5). `_composite_route` (`items.py:1475-1481`): an objection naming no part
  owes the principal's decision (§10.4 route 4; re-Review of 49bebf3, E-R3). `_objections` (`:1146-1150`): "never
  retired by a later obligation whose judge did not see them" (§10.4; review 879fa490 B9). And A8: a finding is never
  lost. `orphan_decisions` (`items.py:1641-1670`) covers only adverse `REVIEW(X)` of orphaned obligations, so nothing
  else picks the record up.
- **Failing input** (`/tmp/claude-1000/probes/p_r1.py`, `p_r1b.py`; real derivation owners over
  `test_partition.partitioned_and_worked` and `test_gate_lift_l5g_c27.amend`, the same hand-built level as Codex's
  reproduction B):
  1. Partition the item into part 0 (`records`) and part 1 (`notes.a`, `notes.b`). Work and integrate both. Both are
     `DISCHARGED`.
  2. Admit an item-level `NO_PASS` of the derived target with finding `{"part": 1, "units": ["notes.a"]}`. Part 1 is
     now `OPEN`, by the objections term.
  3. Admit R1: the write scope tightened from `records.md, notes/` to `records.md`. The key is unchanged. The split is
     invalid. Part 0 is retained (C27(a)), and part 1 is dropped from `_all_parts`.

  | After step 3 | `fb6961cc` | `85be79bc` |
  |---|---|---|
  | the `NO_PASS` in `_item_level_records` | yes | **no** |
  | `_objections` / `no_part_objections` | `[it]` / `[it]` | **`[]` / `[]`** |
  | `no_part_condition` | `True` | **`False`** |
  | `item_of_target(old target)` at the head | (n/a) | `None` |

  Continue (`p_r1b.py`): rework the retained part, then answer the owed budget-spent decision with a new whole split
  `[(o1, o2, o3) -> records]`.
  - `fb6961cc` routes the item `COORDINATE:item-level-no-part`. The principal's decision is owed, and
    `render._no_part_triggers` lists the standing review and its findings.
  - `85be79bc` routes it `partitioned:<decision>`. No decision is owed. The item can then go on to the item-level
    review and to discharge with the finding unanswered at the item level.
- **Not established:** that the history runs end to end through the real signed Admission. Its parts (partition,
  part integration, an adverse ITEM review, a plan-file tightening) are each exercised at Admission elsewhere in the
  suite. No current test fails: `test_step5_review`'s B9 cases use no R1, and the C27 tests use no item-level review.
- **Repair direction (a suggestion, not a selection).** Read the item's integrations from its work, not from its
  current parts. In a copy (`/tmp/claude-1000/fix`) I computed `integration_entries` from the `TASK_RESULT`s bound to
  `_work_obligations` minus the whole item's own obligation. That restores `fb6961cc`'s rows above. The copy still
  separates two same-key items, since part obligation ids carry the item's unit. `test_gate_lift_l9c`,
  `test_gate_lift_l9c_derivation`, `test_partition`, `test_gate_lift_l5_m1` and `test_gate_lift_l5_repairs` pass on it
  (44 tests, OK). The full suite was not run on it.
  - Changing `<=` to "any overlap" is not enough. A `NO_PASS` naming both parts makes both `OPEN`, and R1 then drops
    both.
  - The record fix must not loosen step 2. `item_level_target_ok` still compares the whole target with the one derived
    at its `at`.
  - Add the R1 case as a test that fails on `85be79bc`.

## Notes

- **N1 (`_item_level_records` across copies: an unrequested meaning change, to disclose).** Apart from RB1, the
  change also means that a same-key copy's adverse item-level review is no longer an objection of the other item.
  - Before, a partitioned copy would also have counted the original's `NO_PASS` as a no-part objection. Its
    `_named_parts` finds none of its own parts in `changes`, so it fails safe to its principal.
  - The new reading is defensible: §13.7 makes an adverse item-level review "a standing adverse review of each part
    whose outputs its findings name", and §5.10 (b)'s cross-copy aggregation of `W`, the judgment layer's reach, is
    unchanged.
  - But Codex's closure asked to preserve same-key aggregation of work. It did not ask for this change, and SD-234's
    option A accepted step-2 refusal and a derived `W`, not a change in which item an admitted adverse record blocks.
  - The same holds for "a record naming no integration is no item's": a salvaged pre-L9c `NO_PASS` with `of` equal to
    a partitioned item's key no longer makes that item's route `item-level-no-part`.
  - On a real shadow ledger this is nil by construction, as for L9c-R5. F1 refuses every `TASK_RESULT`, so no
    budget-spent or out-of-scope decision, and so no partition, can arise there, and `_objections` is read only for a
    partitioned item.
  - **Owner:** D4. Record it in the plan's revision-193 entry and in L10's disclosure list beside R3's `W` change. It
    falls under SD-234's operator check: if that check finds an admitted `ITEM` review, this change joins the A/B
    question.
  - Today's `SameKeyCopies` asserts `copy_item._item_level_records == []` on an unpartitioned copy. That pins the new
    reading but shows no consequence of it.
- **N2 (test coverage against Codex's closure).**
  - `SameKeyCopy` / `SameKeyCopyAfter` are real Admission, both orders, with the same scopes, and the copy
    unpartitioned.
  - `SameKeyCopies` is derivation level, both orders, with different scopes, and the copy unpartitioned.
  - The expected values come from the owners. `W = notes.a, notes.b, records` is the item revision's write scope
    (§5.10 (b)). PASS and NO_PASS step-2 equality follows §8.3 step 2. The authors are the parts' producer.
  - **Missing:** both copies partitioned and integrated, each with its own target. My probe
    (`/tmp/claude-1000/probes/p_both.py`, `COPY=aaa` and `zzz`) shows that case is correct:
    - each target resolves to, and is owned by, only its own item;
    - step 2 holds for each target, PASS and NO_PASS;
    - a target mixing both items' `changes` is owned by neither;
    - each item's records hold only its own `NO_PASS`.

    Add it as a test, so Codex's "different partition/integration histories" is met by more than an unpartitioned
    copy.
  - **Per-reader mutants:** the author's K1 makes `owns_target` key-only for every reader at once. Mine replace one
    reader at a time. C1 (scope) and C2 (step 2) are killed. C3 (the carried set) and C4 (subset against overlap)
    survive (N5).
- **N3 (the plan's N1 correction).** The corrected sentence is true. The 6 Admission-level and 11 derivation-level
  mutants are killed, and the recheck's S1, S2, S3 and S5 are killed. S0, the no-op, survives, and S7 survives (RN2).
  - "the check's 4" is ambiguous. The check of `88967448` had its own mutants, R0-R5, of which R1, R2, R3 and R5
    survived. Write "the recheck's 4 (S1, S2, S3, S5)".
  - The entry says "Corrected in place at revision 193", but the plan's header and entries stop at revision 192. That
    is fine if the revision-193 entry is recorded with this repair's closeout. Record it there.
  - `results-r2.txt` holds both a stale `K5 ... SURVIVED` line and a later `killed` line. Mark the first as the run
    before the `changes: []` assertion was added.
- **N5 (two surviving reader mutants: test gaps, not code defects).**
  - **C3 survives.** No same-key test has a nonempty carried set. In the copy fixtures both items' carried sets are
    empty, so `item_level_carried` taking the first item with the key is not observed. Codex had named this reader
    "by inspection" only. It is correct by inspection now. Add a copy case where the original's part carries a
    route-1 uncertainty.
  - **C4 survives.** No test mixes changes, so nothing tells "every change is the item's" from "some change is". For
    step 2 the difference is masked, since equality with the derived target follows. For `_item_level_records` it
    matters only under RB1's repair. Decide that rule there, and pin it with a test.
- **N4 (docstrings).**
  - `integration_entries` ("required or not ... this item's alone") should say that it is the current and retained
    parts' integrations only, or, after RB1's repair, the item's work's.
  - `item_of_target`'s "at most one item owns a target, since each integration entry integrates one item's part" is
    true: part obligation ids carry the unit, and an enactment is bound by obligation id.
  - `_item_scope`'s "never for a record step 2 admits" remains true: step 2 resolves at the same `at`.

## Answers to the questions asked

1. **Is "each integration entry integrates one part of one item" true?**
   - **One item at most:** yes. An enactment is bound by `binding.obligation`, and a part obligation's id is
     `obligation_id(kind, {item: unit, partition, part}, {key})`. Two items have different units, so their entries
     are disjoint. A target cannot be owned by two items (`p_both.py`: the owners list has one entry, and a mixed
     target has none).
   - **A derived target is always owned by its own item.** `parts ⊆ _all_parts`, and each `latest_integrated` is in
     `part.integrated`, so `changes ⊆ integration_entries` by construction.
   - **Re-partition and replaced parts:** kept in `_all_parts` (every valid partition, replaced parts included), so
     they are still owned.
   - **R2 revision:** a new key, so `of` differs. That is new work under both readings, unchanged.
   - **Moved item (new unit):** new obligation ids. Its old reviews are no item's now. Before, they were the moved
     item's by key. This is N1's class, and RB1's repair direction keeps it that way.
   - **Contract candidates, absorptions, other integrations not bound to a part, and a target naming no
     integration:** not owned. This fails closed at step 2, and for `W` gives an empty scope.
   - **The exception is R1** (RB1): an integrated but undischarged part of an invalidated split leaves `_all_parts`
     while its integration is still the item's work.
   - **Rebase integrations:** read through the same `Enactment.integrated` position as `item_level_target`, so they
     are consistent. No dedicated rebase probe was run.
2. **Readers.**
   - `item_level_target_ok`, `item_level_target_at` (head and `at`), `_item_scope` (at `at`), `item_level_carried`,
     `judged_authors` and the brief's item all now go through `item_of_target`.
   - For non-`ITEM` integrated targets, `judged_authors` still returns `UNKNOWN`, since `owns_target` requires
     `ITEM`. That is unchanged.
   - Remaining key-only `ITEM` reads in `src/ssds`:
     - `briefing._unresolved_reviews` (`briefing.py:214-215`), `keyed.get(target["of"])`. This is the deliberate
       same-work re-review history (re-Review E-B2). It resolves work, not an item. Correct.
     - `judgment._target_work`'s `select` (`judgment.py:711-712`) selects the work by key, which §5.10 (b) requires.
       Correct.
     - `retained_subjects` reads by key. That is intended.
   - No other `.key ==` or `get("of")` item resolution was found.
   - `_item_level_records`: see RB1 and N1. It is not within B1's closure. It changes admitted records' meaning beyond
     SD-234 option A, and in RB1's case it breaks an accepted fail-safe.
3. **Tests:** see N2. The expected values come from the owners. The missing case is both copies partitioned and
   integrated (verified correct by probe). The R1 case (RB1) is untested.
4. **N1 correction:** true, with the wording ambiguity and pending revision-193 entry in N3.
5. **Regressions:** RB1. No other regression was found, and the full suite is green (199 files, 0 failing).

## Executed evidence

Interpreter `/tmp/claude-1000/ssds-runtime-20261115/bin/python`, `-B`, with the environment inherited.

- `git diff --check fb6961cc..85be79bc`: clean. The clone's status: clean.
- RB1 probes `p_r1.py` and `p_r1b.py` on `85be79bc` and on `fb6961cc`: the rows above.
- Copies probe `p_both.py`, `COPY=aaa` and `COPY=zzz`, on `85be79bc`: as in N2.
- Alternative-ownership copy `fix`: `p_r1.py` gives `fb6961cc`'s rows. Five modules, 44 tests, OK.
- Reviewer per-reader mutants on `85be79bc` (`probes/mut.py`), each alone in a fresh copy, run against
  `test_gate_lift_l9c` and `test_gate_lift_l9c_derivation`:

  | Mutant | What it changes | Outcome |
  |---|---|---|
  | C0 | no-op | survived (as it should) |
  | C1 | `_item_scope` takes the first item with the key, at `at` | killed by `SameKeyCopies` (both orders) |
  | C2 | `item_level_target_at` takes the first item with the key | killed by `SameKeyCopy` (real Admission) and `SameKeyCopies` |
  | C3 | `item_level_carried` takes the first item with the key | **survived** (N5) |
  | C4 | `owns_target`'s `<=` becomes "any overlap" | **survived** (N5) |

- Full SSDS suite on the copy at `85be79bc` (`run-full.sh`): 199 files, 0 failing (`/tmp/claude-1000/full-check-85be79bc.txt`). It agrees with the author's
  `full-l9c-3.txt` (199 files, 0 failing), which I reused only as corroboration.
- **Reused after checking applicability:** the author's K0-K5 (`mutants-r2.py`, `results-r2.txt`). Their
  replacement strings name this commit's lines.

## Not examined

- The real signed Admission end to end for RB1's history.
- Rebase-integration and re-attestation histories under `owns_target`.
- A hand-built ledger binding two results of one task to different obligations.
- `/2` paths.
- The Core and protocol suites and `run_models`: the delta touches only `orchestrator/src/ssds` derivation and
  Admission's one call, and its tests.
- The cost of `item_of_target` (one `_all_parts` discovery per item per call, N6's family).
- `judged_authors`' use of the item's parts' outputs rather than `W`'s authors. It predates L9c (`a3ae506e`) and is
  outside this delta.
- The live ledger and SD-234's operator check.

## Closing questions

- **Material findings:** RB1, blocking: an R1 tightening orphans the item's own adverse item-level review, so the
  no-part fail-safe is lost. N1: an undisclosed change in which item an admitted adverse review blocks, across copies
  and for records naming no integration. N2: the tests miss the both-partitioned copy case, which a probe shows is
  correct. N3: the wording of the N1 correction and the pending revision-193 entry. N4: docstrings. N5: reader
  mutants C3 (the carried set) and C4 (subset against overlap) survive; these are test gaps. No agents were
  launched. The tools I ran were the suites, five probes, one alternative-ownership copy and the per-reader mutants.
- **Results, gate evidence and variants:** this work ran and reviewed software results only: test suites, probes and
  mutants on fixture and hand-built ledgers. It prepares bounded review evidence for the L9c build's acceptance
  decision, not gate evidence for a scientific claim. No scientific result was produced or reviewed. It evaluated
  code-fault variants (mutants), one alternative-ownership code variant used to show the repair direction is
  realizable, and two name orders of one probe. These are software test-adequacy variants, not analysis, pipeline,
  model or parameter variants.
