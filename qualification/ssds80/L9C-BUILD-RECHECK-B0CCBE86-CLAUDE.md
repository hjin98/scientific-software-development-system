# Bounded same-family recheck of `b0ccbe86` (RB1 and the check of `85be79bc`'s notes)

Governing SSDP 7.2.1. Date 2026-11-22. Reviewer: Claude (Anthropic family), the same-family checker of `85be79bc`,
not an author. The scope is `fb6961cc..b0ccbe86` and its siblings only. Record text was read as data. PEM stayed
cold.

- **Clone:** not edited. It is at `b0ccbe86` with a clean status.
- **Copies:** probes and mutants ran in `/tmp/claude-1000/rc` and `/tmp/claude-1000/mut-*`. The probes were copied
  from `check-85be79bc-probes/`.
- No real ledger, no network, nothing committed.

**SERIOUS CHALLENGE:** none.

**Verdict: PASS.** RB1 is closed as proposed, and N1-N5 are answered. The reconstruction `f57fa6b1` is the content I
reviewed at `85be79bc`. Nothing new blocks. Two low notes follow.

## (1) `f57fa6b1` against `85be79bc`

The diff `fb6961cc..f57fa6b1` has the same ten files and the same code as the `85be79bc` diff I reviewed:
- `engine.py`, `briefing.py`, `judgment.py`, `workflow.py`, `test_judgment.py`;
- `items.py`'s `integration_entries`, `owns_target` and `_item_level_records`;
- the `SameKeyCopy`, `SameKeyCopyAfter` and `SameKeyCopies` tests.

The only differences are docstring wording, plus the commit message's reconstruction paragraph:
- `owns_target` adds "A target naming no integration is no item's.";
- `item_of_target` reads "one item's work" where it read "one item's part";
- `SameKeyCopies`' test docstring is reworded.

No behavioural difference was found. The check report in the clone, `L9C-BUILD-CHECK-85BE79BC-CLAUDE.md`, is
byte-identical to my `check-85be79bc.md`.

## (2) The repairs

- **RB1: closed.** `integration_entries` (`items.py:1037-1055`) now collects the integration entry of every
  `TASK_RESULT` bound to an obligation in `_work_obligations`. That is the owner I proposed. It differs from my
  sketch in one way: it also counts the whole item's own obligation. That is right, since the whole item's enactments
  are also its work.
  - It cannot loosen step 2, because `item_level_target_ok` still requires equality with the derived target.
  - It cannot merge copies, because part obligation ids carry the unit.
  - For records it only adds hand-built targets naming the item's own whole-item integrations. Those then fail safe
    as no-part objections.
- **RB1's test.** `RTightening` asserts:
  - the premises: the key is kept, and the notes part is dropped from `_all_parts`;
  - that `item_of_target` resolves the old target to the item;
  - that the review is in `_item_level_records`;
  - that `no_part_objections == [it]` and `no_part_condition` is True.

  These are the owner inputs of `_composite_route`'s owed decision. The route itself is shown by my `p_r1b` below.
- **N2: closed.** `BothCopies.test_each_target_is_its_own_items`, in both orders, asserts:
  - each target is owned by exactly its own item;
  - PASS passes step 2 for each;
  - a target mixing both items' changes is owned by neither;
  - each item's records are exactly its own `NO_PASS`.
- **N3: closed.** Revision 192's sentence now reads "the recheck's 4 (S1, S2, S3, S5)". The revision-193 entry exists.
- **N4: closed.** The `integration_entries` docstring now states the work-obligation reading, R1 included.
- **N5: closed.**
  - C3: `test_the_carried_set_reads_the_targets_own_parts` spies on `current_result` and requires the set read to
    equal the target item's own parts' latest transformations.
  - C4: the mixed target.
- **N1: disclosed** in revision 193, under "A sibling, beyond Codex's ask", listed at L10 and under SD-234's operator
  check. See RN1 for two wording points.

## (3) Nothing new: executed evidence

Interpreter `/tmp/claude-1000/ssds-runtime-20261115/bin/python`, `-B`, with the environment inherited.

- **`p_r1.py` at `b0ccbe86`:** this matches `fb6961cc`'s row in my check.
  - the `NO_PASS` is in `_item_level_records`;
  - `_objections` and `no_part_objections` are `[it]`;
  - `no_part_condition` is True;
  - `item_of_target(old target)` is `plan.work.item`.
- **`p_r1b.py`:** after the re-partition the route is `COORDINATE:item-level-no-part`, as at `fb6961cc`. RB1's
  divergence is gone.
- **`p_both.py`, `COPY=aaa` and `zzz`:** each target resolves to, and is owned by, its own item only. Step 2 holds
  for PASS and NO_PASS. `W` is `notes.a, notes.b, records`. The mixed target has no owner. Each item's records hold
  one review, its own. This is unchanged from `85be79bc`.
- **Focused modules on the copy:** `test_gate_lift_l9c`, `test_gate_lift_l9c_derivation`, `test_partition`,
  `test_gate_lift_l5_m1`, `test_gate_lift_l5_repairs`, `test_step5_review` and `test_judgment`. 97 tests, OK. The 4
  skips are the existing `SSDS_SLOW` checks.
- **Reviewer mutants on `b0ccbe86`** (`/tmp/claude-1000/rprobes/mut.py`). Each was applied alone to a fresh copy and
  run against `test_gate_lift_l9c` and `test_gate_lift_l9c_derivation`:

  | Mutant | What it changes | Outcome |
  |---|---|---|
  | C0 | no-op | survived (as it should) |
  | C1 | `_item_scope` takes the first item with the key, at `at` | killed by `SameKeyCopies` (both orders) |
  | C2 | `item_level_target_at` takes the first item with the key | killed by `SameKeyCopy` (real Admission), `SameKeyCopies` and `BothCopies` |
  | C3 | `item_level_carried` takes the first item with the key | killed by `BothCopies`' carried-set spy (the `aaa` order) |
  | C4 | `owns_target`'s `<=` becomes "any overlap" | killed by `BothCopies`' mixed target (both orders) |
  | R0 | RB1 reverted (`integration_entries` from `_all_parts`) | killed by `RTightening`, as an error at the `item_of_target(...).unit` assertion: `None` |

  C3 is killed in one order only. That is enough: in the `zzz` order the original item is already the first match,
  so first-key resolution gives the right answer there.

- **`git diff --check fb6961cc..b0ccbe86`:** clean.
- **Reused after checking applicability:** the author's full suite at `b0ccbe86`, 199 files with 0 failing
  (`full-l9c-4.txt`), and protocol OK. The delta since my green full run at `85be79bc` is one method and its tests.
  Also reused: the author's round-3 mutants (`results-r3.txt`: RB1 reverted, C1-C4 and K1-K5 killed, no-op survives),
  corroborated by my own reruns above.

## Notes

- **RN1 (low; owner D4, the revision-193 entry's N1 paragraph).** Two wording points:
  - "This changes no record SD-234 option A did not already re-read" is true of *which* records are affected, the
    admitted `ITEM` records. It can be read as saying SD-234 A accepted *this* consequence, which it did not. SD-234
    A accepted step-2 refusal and a derived `W`. Say that the records are the same ones SD-234 A re-reads, and that
    this further consequence is disclosed here and at L10.
  - The real-ledger reason "no item owns any target" describes the new state, not why the change has no effect.
    Before the change, a salvaged `NO_PASS` with a matching `of` was an item's record. The reason it has no effect is
    that `_objections` is read only for a partitioned item. Under F1 no partition can arise, because there is no
    budget-spent or out-of-scope decision without a `TASK_RESULT`.
  - Neither point changes behaviour or blocks. Correct them at the next touch of the entry.
- **RN2 (low; disclosure completeness).** An item moved to a new unit by a plan amendment has new obligation ids. Its
  old item-level reviews are therefore no item's now, where before they were the moved item's by key. This is the
  same class as N1's same-key copy. Name it in the L10 disclosure beside it. No test is needed.

## Not examined

- The full suite rerun by me at `b0ccbe86` (the author's was reused).
- The Core and protocol suites and `run_models`.
- RB1's history through the real signed Admission end to end.
- Rebase and re-attestation histories.
- The cost of scanning every `TASK_RESULT` per item per `integration_entries` (N6's family).
- The live ledger and SD-234's operator check.

## Closing questions

- **Material findings:** none blocking. RN1: the wording of the N1 disclosure. RN2: the moved-item case to name in
  the disclosure. No agents were launched. The tools I ran were the focused modules, three probes and the reviewer
  mutants.
- **Results, gate evidence and variants:** this work ran and reviewed software results only: tests, probes and
  mutants on fixture and hand-built ledgers. It is bounded review evidence for the L9c build decision, not
  scientific gate evidence, and it produced no scientific result. It evaluated code-fault mutants and two name orders
  of one probe. These are software test-adequacy variants, not analysis, pipeline, model or parameter variants.
