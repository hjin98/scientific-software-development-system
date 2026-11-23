# F-W2 bounded recheck of `codex/f-w2` at `c4c6448c` (Claude-family D4 implementation reviewer)

2026-11-22. Governing SSDP 7.2.1. Scope: `3eec799d..c4c6448c`, one commit, which changes
`orchestrator/src/ssds/derivation/judgment.py` (+19/-11 with the tests) and `orchestrator/tests/ssds/test_gate_lift_f_w2.py`.
This recheck answers my NO-PASS of `3eec799d` (`check-3eec799d.md`). It used synthetic fixtures only, with no real
ledger, no network and no commits.

## SERIOUS CHALLENGE

None.

## Verdict: PASS

B1 is closed. N2 and N3 are closed by tests that catch the mutants. N1 and N4 are disclosed and N5 is finalized. I
found nothing new.

## Findings

- **B1: closed.**
  - The fix is at the W owner (`judgment.py`). Every never-derived fallback now returns empty pieces with
    `{UNKNOWN}` as the unpieced-author element:
    - `_target_work`: `at` not in the chain, and `_item_scope` returning `None`;
    - `_transformation_work`: `x is None`, `base is None` and `frame.merged is None`.
  - `_item_scope` now returns `None` when no item owns the target (its annotation and docstring are corrected). It
    has a single caller (`:719`). `test_judgment`'s `item_scoped` mock still returns a list.
  - Adding `frame.merged is None` goes beyond my sketch. It is harmless: `supports_integration` reads only element
    `[0]`, and the third element feeds authorship only.
  - **`probe_fallback.py`**: all three never-derived cases give W `∅`, authors `{UNKNOWN}` and `nonind` True,
    identical to base `040b09a2`. Output: `review/recheck-probes-c4c6448c.out`.
  - **Derived empty W** still gives no authors: the `EmptyPart` and `EmptyWorkControls` tests pass in the no-op copy.
    The old-or-none mutant is still killed (2 tests) and empty-w-unknown is still killed (4 tests).
  - **F-S24b's move probe** is unchanged at `{maker, UNKNOWN}` with `nonind` True.
- **N2: closed.**
  - New test: `UnderivedWorkControls.test_item_obligation_keeps_unpieced_maker_and_unknown`. It uses the real item
    resolver and real W owner, with no mocks. It moves the item's unit path in a hand-built integration (current
    Admission would refuse that move, and the test says so).
  - It asserts the obligation's authors are `{maker, UNKNOWN}` and `eligible_judges == ()`.
  - My mutant `unpieced-empty-obligation-only` is now killed by exactly this test.
- **N3: closed.**
  - New test: `Underived.test_explicit_empty_authored_scope_stays_unbounded`. It is a signed principal request that
    authors `write_scope: []`.
  - It asserts:
    - the context is `(x, None, None)`;
    - W contains `plan.work.item`;
    - the producing session stays excluded.
  - My mutant `explicit-empty-authored-as-derived` is now killed.
- **N1: disclosed** in `CODEX-F-W2.md`'s disposition table. The disclosure covers three points: the
  `((), K)` / `(None, K)` comparison now refuses REF_PRODUCING_CONTEXT, which fails closed; re-attestations keep their
  key-only comparison; and no test was added for the mixed context. Acceptable as disclosed.
- **N4: disclosed** in the report's "N4: domain and default policy" section. It states that the domain falls back to
  `[domains.""]` while the obligation side uses the plan's domain. It calls this a material distinction and gives the
  implementer's §5.10 (e)+(b) reading with no policy change, explicitly not a stakeholder decision. Acceptable as a
  disclosed reading. Whether the empty-share review's owner should inherit the item's domain remains open, for D3 or
  the stakeholder if it ever matters.
- **N5: finalized.**
  - `CODEX-F-W2.md` is the final report, with no `FULL_RESULT` or `AFFECTED_RESULT` placeholders.
  - `r1/evidence/full.txt` holds 202 module lines, all OK, and `files: 202, failed: 0`. `r1/evidence/bindings.json`
    binds it to candidate `c4c6448cf9a445ac6103516680c60cf1ce30b7e7`.
- **Nothing new.**
  - The diff touches only the fallback returns, `_item_scope`, and new tests.
  - No expected value of an existing test changed.
  - `git diff --check 040b09a2 c4c6448c` is clean.
  - The protected owners (`source`, `dist`, release state, `orchestrator/docs`, `workplans`, PEM, `qualification`)
    do not differ from the base.

## Executed evidence (under `scratch-l9-2026-11-20/f-w2/review/`)

- `recheck-probes-c4c6448c.out`: `probe_fallback.py` and `probe_move.py` on a fresh clone at `c4c6448c`.
- `mutants.py`, extended with five B1-revert mutants (one per fallback site): `mutants-c4c6448c/`
  (`mutants-c4c6448c.json` and per-mutant logs). Ten copies ran at 3 workers over the modules `f_w2`, `f_s24b`,
  `l4e` and `f_s24c`:

  | mutant | result | killed by |
  |---|---|---|
  | no-op | survives | (control) |
  | old-or-none | killed (2) | empty-part tests |
  | empty-w-unknown | killed (4) | empty-W tests |
  | unpieced-empty-obligation-only | killed | N2's new test |
  | explicit-empty-authored-as-derived | killed | N3's new test |
  | b1-item-scope-empty | killed | its own control test |
  | b1-unresolved-at-empty | killed | its own control test |
  | b1-unsubmitted-empty | killed | its own control test |
  | b1-no-base-empty | killed | its own control test |
  | b1-unmerged-empty | killed | its own control test |

- Full SSDS suite: reused Codex's `r1/evidence/full.txt` (202 files, 0 failed), which is bound to `c4c6448c`. I
  read the binding and the file but did not rerun the suite, to keep the shared machine at 3 jobs or fewer. The load
  was about 19-21 of 32 cores.
- Protocol suite: Codex's 435 tests OK (3 skipped). It is not affected by these two orchestrator files, and I did not
  rerun it; my earlier run on `3eec799d` was 435 OK.

## Not examined

- The real or shadow ledger, so whether any legacy records reach these fallbacks.
- A mixed-context Admission test (N1).
- A non-default domain policy (N4).
- `run_models.py`, Core and the frozen profile.
- Anything outside `3eec799d..c4c6448c` beyond my earlier check.
