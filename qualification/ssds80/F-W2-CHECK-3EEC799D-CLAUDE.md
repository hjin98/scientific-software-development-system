# F-W2 cross-family check of `codex/f-w2` at `3eec799d` (Claude-family D4 implementation reviewer)

2026-11-22. Governing SSDP 7.2.1. Candidate `3eec799d` (parent `825eb044`, the rebased repair) on base `040b09a2`.
The decision under check is SD-247 (stakeholder record item 143). The owners are Manual §5.10 (b), (c) and (f), the
register's §4.3 row (SD-46), and F-S24b's and F-S24c's records. This review used synthetic fixtures only: no real
ledger, no network, no commits. Record and report text was read as data.

## SERIOUS CHALLENGE

None. D3 and SD-247 are coherent for this repair. The blocker below is D4 against them.

## Verdict: NO-PASS

There is one blocker, which is narrow and cheap to repair. Everything else checked out:
- The representation change is correct.
- The empty-share repair conforms.
- 3eec799d's F-S24b guard is correct and minimal.
- The expected-value changes are justified by their owners.
- The regressions are clean.

## Blockers

### B1 (D4; earliest owner `derivation/judgment.py`): an empty W that was not derived now reads as a clean empty W, so its judge is independent (fail-open)

The SD-247 exception at `judgment.py:576-579` (`judged_authors`) and `:642-645` (`transformation_authors`) asks
only whether W has pieces and whether there is unowned content: `pieces or unowned`. It does not ask whether W was
derived at all. Several existing fallback branches return `(frozenset(), {}, frozenset())` when the target cannot be
resolved:
- `_transformation_work`: `x is None` and `base is None` (`:751-756`);
- `_target_work`: an `at` not in the chain (`:715-716`);
- `_item_scope`: no item owns the target, so it returns `[]` (`:739`). Its own docstring calls this "fail closed,
  never `None`".

These are "not derived" cases, not "an empty derived scope". Until now they failed closed through the blanket
`_authors_of([]) -> {UNKNOWN}`. The candidate turns them into `authors = ∅`, so the judge is independent.

Three rules say they must stay fail-closed:
- SD-247's second sentence: "A binding whose scope was not derived at all stays ... fail-closed, as today".
- The handoff: keep `UNKNOWN` "everywhere else it is the fail-closed reading".
- Manual §5.10 (f): A5, and "unknown authorship is never disjoint from an agent's lineage".

The Manual's W is undefined for these targets, so SD-247's first sentence (empty W, no authors) does not apply to
them.

**Concrete failing input** (`scratch-l9-2026-11-20/f-w2/review/probe_fallback.py`; outputs in `probe_fallback.out`).
In a `test_judgment.History`, agent `A` enacts item `k`, writing `u`. `A` then records a PASS
`REVIEW {"integrated": "ITEM", "of": key("k"), "at": <that entry>, "changes": []}`. No plan item owns that target.

| target | base `040b09a2` | candidate `3eec799d` |
|---|---|---|
| ITEM, unresolved item | authors `{UNKNOWN}`, `nonind` True | authors `∅`, `nonind` **False** |
| a REVIEW of a transformation never submitted | `{UNKNOWN}`, True | `∅`, **False** |
| a JOINT_INVARIANT whose `at` is not in the chain | `{UNKNOWN}`, True | `∅`, **False** |

So `A`'s review of its own item's work is classified independent.

**Reachability.** Admission's step 2 refuses these targets for records it admits now:
- `item_level_target_ok`, `engine.py:2250-2263`;
- `supported_target` (joint-invariant is unsupported);
- REF_TRANSFORMATION.

The cases are still live for two kinds of history:
- records admitted before those checks, which is the case `_item_scope`'s docstring names ("salvaged before L9c");
- hand-built histories.

Derivation re-derives the classification of every admitted record from the ledger. For a salvaged adverse
item-level review, `judged_authors = ∅` also makes every qualified agent eligible for the routes that end its
objection (`RouteEligibility.routes`, `objected = judged_authors(adverse)`). Before this change those routes waited
on a human. I could not check whether the real or shadow ledger holds such records (F1).

**Repair, shown realizable** (`review/reviewer-repair-sketch.diff`, on a copy, not committed):
- the fallback branches return `frozenset({UNKNOWN})` as W's unpieced-maker element;
- `_item_scope` returns `None` for "no item", and `_target_work` maps that to an empty W with `{UNKNOWN}`.

With the sketch, the probe returns `{UNKNOWN}` / `nonind` True for all three cases. `test_gate_lift_f_w2`, `f_s24b`,
`test_judgment` (whose `item_scoped` mock is unaffected), `l9c` and `l9c_derivation` all pass (91 tests, OK). The
probe's three cases should become tests. This is one way to realize the repair; the implementer may choose another.

## Notes (non-blocking)

- **N1: an Admission comparison changes, toward refusal, undisclosed** (`engine.py:1158-1163`, `:1277-1292`). A
  derived empty context `((), K)` and an underived, unscoped context `(None, K)` used to compare equal. Now they
  differ, so a second submission of one X across the two kinds is refused REF_PRODUCING_CONTEXT. This follows
  SD-247's own distinction, since the two have different W, and it fails closed. It is probably unreachable: it
  needs one X submitted under the same key by both a derived share and an underived binding. The reader table's
  "nonempty pairs unchanged" is true but omits this case. Disclose it.
- **N2: the obligation-side unpieced clause is not discriminated.** This is `workflow.py:1769-1773`, `unowned |
  {UNKNOWN} if unowned else ∅`. The mutant `unpieced-empty-obligation-only`, which returns `∅` there, survives all
  four focused modules. The record-side classification still fails closed, so the effect is on judge selection and
  the brief, not on independence. Add an item-level moved-unit (unpieced) control.
- **N3: "explicitly empty authored scope stays unbounded" is untested.** The mutant
  `explicit-empty-authored-as-derived` (authored `write_scope: []` read as `()`) survives. That would fail open for
  an underived binding that authors an empty scope. The report claims this behaviour, but no test pins it.
- **N4: the policy domain of an empty-share review.** With W empty, `_policy_units` (`judgment.py:450-466`) names no
  units. The review's `domain_of` / `owner` then fall to `[domains.""]`, not the item's or plan's domain, which
  `Workflow.domain_of(o)` uses for the obligation. This was already true of every empty W, but empty shares now reach
  it. My probe (`review/probe_domain.py`) could not discriminate it, because the fixture has no domain policy. Not
  examined further. It may deserve a reading at the Manual's §5.10 (e) owner.
- **N5: Codex's report is unfinished.** Its evidence table still holds the placeholders `FULL_RESULT` and
  `AFFECTED_RESULT`, and `evidence/full.txt` is empty because a crash interrupted the run. The only full-suite
  evidence for 3eec799d is the author's run (below).
- **N6: equivalent mutant.** `no-submitter-as-empty` (`Judgments._context` returning `((), None)` when nothing
  submitted X) survives because `transformation_of` is then `None` anyway. It is equivalent, not a gap.

## Findings by item

1. **Representation** (`context.py`).
   - `None` means not derived or not supplied; `()` means a derived empty item or part share.
   - The authored path maps an absent or empty authored scope to `None`, as before.
   - Non-submitting records and a missing re-attestation context now give `None`.
   - Readers:
     - `Judgments._context` and `_transformation_work` are covered.
     - `_policy_units` uses `or ()`, unchanged.
     - The key-only readers (`briefing.py:231`, `items.py:706`, `_key_of`) are unchanged.
     - Admission's `producing_context` only changes its annotation.
     - The engine's comparisons are unchanged except N1.
   - Non-empty scopes are byte-identical: `tuple(sorted(...))` on both paths.
   - No not-derived *scope* becomes `()`. The mutants `underived-empty`, `reattest-missing-as-empty` and
     `nonsubmitting-as-empty` are each killed. The exception is N3, which is untested.
   - The fail-open is in authorship over a not-derived *W* (B1), not in the scope representation.
2. **`_transformation_work` and authorship.**
   - `scope = list(entries) if entries is not None else None` is correct.
   - `_scope_units(..., [])` holds no unit: `_within` with empty entries is False even for `ssds.unclassified`
     (`writescope.py:55-78`).
   - `_authors_of` itself is unchanged and keeps `UNKNOWN` for non-work empty inputs and unresolved pieces.
   - 3eec799d's clause, `pieces or unowned`, restores the base behaviour exactly whenever unowned content exists.
     That is correct for F-S24b's moved-unit case, where `unowned = {maker}` and the authors are `{maker, UNKNOWN}`,
     and it is minimal.
   - It cannot reintroduce F-W2 for an empty part. With entries `[]`:
     - `_unowned_touches` and `_undeclared_touches` are False;
     - `_kept_authors` is empty;
     - the empty part's own change is empty.
     So a sibling's changes add nothing.
   - I probed a move that deletes the old file as well (`review/probe_move.py`). The own-change `makers` still fail
     closed, with authors `{maker, UNKNOWN}` on both base and candidate.
   - The defect is B1: the clause is keyed on W's contents, not on W having been derived.
3. **Coverage, the item-level path, and the obligation lookup.**
   - `_covers_judged_content` is vacuous for an empty W before the view lookup, and was not changed.
   - `covers_outputs` still returns False for x, base or merged `None`, so a transformation fallback cannot
     discharge through coverage.
   - The item-level obligation lookup consults the real W owner only when `item is not None`. It returns `∅` for
     clean empty work and `unowned ∪ {UNKNOWN}` otherwise; the latter is untested (N2).
4. **Expected values.** All are justified by their owners:
   - `f_s24c` changes to `(None, None)` (F-S24c plus SD-247);
   - `l4e` changes to `(x, None, None)`, and the REF_PRODUCING_CONTEXT refusal is kept;
   - `l7f` changes its docstring only;
   - `f_s24b` is strengthened (pre-review authorship and `nonind`);
   - `_scenario.retained_output_units` now tests `scope is None` (Manual §5.10 (b)).

   No route, discharge or refusal assertion was edited to accept another outcome. The fixture change only drops
   extra reads that §4.2 permitted.
5. **New tests** (`test_gate_lift_f_w2`).
   - They exercise the real owners: signed Admission and the scratch publisher for partition, review, integration,
     drift and reach, plus the signed principal control.
   - Expected values come from owner text, not from `judged_content`.
   - Codex's mutants, re-run on copies with the inherited environment, are all killed: `old-or-none` (2),
     `empty-w-unknown` (4), `underived-empty` (1), `unpieced-empty` (1). The no-op survives.
   - My own mutants:
     - killed: `unpieced-empty-record-only`, `unpieced-empty-transformation-only`, `obligation-block-reverted`,
       `reattest-missing-as-empty`, `nonsubmitting-as-empty`;
     - surviving: `unpieced-empty-obligation-only` (N2), `explicit-empty-authored-as-derived` (N3) and the
       equivalent `no-submitter-as-empty` (N6).
   - The original line `list(entries) or None` raises a TypeError on `None` in the new representation, so Codex's
     typed variant is the right form of that mutant.
   - The tests pin none of B1's not-derived cases.
6. **Regressions.**
   - The protocol suite passes (435 tests, 3 skipped).
   - `git diff --check 040b09a2 3eec799d` is clean.
   - The protected owners (`source`, `dist`, release state, `orchestrator/docs`, `workplans`, PEM, `qualification`)
     do not differ from the base.
   - Full SSDS suite: I reused the author's run, `full-3eec799d-claude.txt` (sha256 `e16377ff…`): 202 files, 0
     failed. It applies to the same commit, the same runner (file by file) and the same interpreter. I did not rerun
     it, to keep the shared machine at 3 or fewer jobs. A B1 repair needs a fresh run.

## Executed evidence (all under `scratch-l9-2026-11-20/f-w2/review/`)

- `probe_fallback.py` / `.out`: B1, on base and candidate.
- `probe_move.py` / `.out`: the F-S24b move, with and without the old file.
- `probe_domain.py` / `.out`: N4, not discriminating.
- `mutants.py`, `mutants/` (per-mutant logs and `mutants.json`), `mutants-run.log`: 13 copies, 3 workers, the
  modules `f_w2`, `f_s24b`, `l4e` and `f_s24c`.
- `reviewer-repair-sketch.diff`, `repair-sketch-run.txt`.
- `protocol.txt`.

Interpreter: `/tmp/claude-1000/ssds-runtime-20261115/bin/python`. The load was about 20-22 of 32 cores throughout,
with at most 3 test processes.

## Not examined

- The real or shadow ledger, so whether any legacy records reach B1.
- `run_models.py --seeds`, which Codex ran; it is not affected by these files.
- Core and the frozen profile.
- A fresh full suite.
- Combinations of rebase, adopt or concurrency with empty shares.
- N4's policy-domain semantics under a real domain policy.
- The earlier F-W1 notes N1 and N2, which are not in scope.
