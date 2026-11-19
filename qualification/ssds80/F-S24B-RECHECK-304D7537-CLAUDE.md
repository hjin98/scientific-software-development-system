# F-S24b repair recheck (same family, adversarial): 304d7537 on 5c9376f6

Reviewer: Claude, a session separate from the author; SSDP 7.2.1, software-design review role. I worked read-only. Probes are in `/tmp/claude-1000/rc304/`. This is AI-asserted review evidence, not acceptance.

## SERIOUS CHALLENGE

SC-F1 (Manual §5.10 (b), D3) still stands, as the record states it. B2u's open reading (is a removed declaration "a unit ... the work has changed"?) extends to blockers R1 and R2 below. There is no new challenge.

## Verdict: NO-PASS

B1r and B2u are closed for the inputs that showed them. The earlier probes now give D `nonind` True in every row. No new fail-open path was opened: every failing input below fails the same way at 5c9376f6. But three paths in the same class remain open, reachable through real `History` fixtures and `derive`. They falsify the record's claim that "no maker is independent of content its work wrote within the scope". One mutant claim is also false.

## Blockers (earliest owner D4 code, all three)

**R1. Empty-region remover (B2u not fully closed).** `_undeclared_touches` reads the unit's region before the change. If an earlier change of the work deleted the file, that region is empty, and under file scopes the remover drops out.
- Input: A enacts `u` for item k. D deletes `w.md`, with `w` still declared. Then E undeclares `w`. Scope `["u.md","w.md"]`.
- Result: authors `{A}`. Both D and E get `nonind` False.
- Under the unit-id scope, E is counted but D is not.
- Control: when one change both deletes and undeclares, E is counted.

**R2. Earlier changers of a unit the work later undeclared.** `_scope_units` keeps only `u in view.structure.units`, and `_unpieced_makers` counts only the remover. So the work's earlier changers of `w` leave no trace.
- Input: A enacts `u`. D edits `w.md`. E undeclares `w`, with the file kept or deleted.
- Result: under both `["u.md","w.md"]` and `["u","w"]`, authors are `{A,E}` and D's `nonind` is False.
- With the file kept, D's bytes survive in the judged state as unowned content inside the scope.

**R3. The transformation's own declaration-only change of unowned content.** `own` tests `UNCLASSIFIED in frame.changed`. But `Δ(X)` (`frames.py:272`) compares base and candidate trees under the frame's after structure, so it misses unowned changes that come from declarations.
- Input: B integrates an unowned `w2.md`. A enacts `u`. X by M only re-points `w` to `w2.md`. Scope `["u.md","w.md"]` or `["u","w.md"]`.
- Result: `w.md`'s bytes become unowned, yet the transformation form gives authors `{A}`, `transformation_authors` `{A}`, and M's `nonind` False.
- The integrated form of the same change counts M, so the two target forms disagree.
- Sketch, verified: adding `or frame.head_view.rev(UNCLASSIFIED) != frame.view.rev(UNCLASSIFIED)` to `own` closes both rows. `test_gate_lift_f_s24b` and `test_judgment` still pass with it.

**Bt. Record and tests: `no_own_undeclared` is not equivalent.**
- The stated mechanism is wrong. The fixture manifest is wholly owned by `ssds.manifest` (`[(ssds.manifest, 0, 634)]`), so no unowned manifest bytes move.
- With `w.md` deleted, `ssds.unclassified ∈ Δ(X)` only because `Δ(X)` reads the base under the after structure, where `w.md` is unowned.
- With `w.md` kept, `ssds.unclassified ∉ Δ(X)`. There the own-undeclared rule is the only thing that counts M.
- Reachable input: A enacts `u`, then X by M undeclares `w` and keeps `w.md`, scope `["u.md","w.md"]`. HEAD gives authors `{A,M}` and `nonind` True. The mutant gives `{A}` and **False**.
- The mutant still passes `test_gate_lift_f_s24b`. A transformation-form undeclare test is missing.

Suggested interim, failing closed:
- R1: count the remover when the before region is empty.
- R2: count the makers of every work change of a unit that is undeclared at the judged state, when that change lay within the scope on either side (from `_views`).
- R3: use the head→merged revision test, as the integrated guard already does.

## Notes

- **Questions answered as asked:**
  - `_unowned_touches` uses a two-sided intersection. A wholly created file is caught on the after side and a wholly deleted one on the before side.
  - A scope naming `ssds.unclassified`, or no scope, returns True.
  - The integrated guard `before.rev(UNCLASSIFIED) != after.rev(UNCLASSIFIED)` cannot miss a byte change. The revision hashes `unclassified_owned` plus `sem`, and `changed` is derived from the same `unclassified_owned`.
  - The transformation-side guard can miss one (R3).
- **Declaration-only fallback.** With no byte moved, it falls back to `_within`, which keeps B1r's all-pieces shape. It looks reachable only through a semantic declaration on `ssds.unclassified`. I did not probe that.
- **Reach is unchanged (verified).** `ssds.unclassified` and undeclared units never become `W` pieces unless named, in every probe row.
- **The `select` refactor keeps behaviour.**
  - The predicates are unchanged. With `key` absent, `select` is always False, so both readers return empty, as before.
- **Over-count: none material.**
  - "Touches" tests all of a changed file's unowned pieces, not only the changed bytes. A span scope, or a unit declared on one side only (which resolves to whole files), can count a maker whose edit lay just outside. That fails closed and is no coarser than `_within`.
  - Changes wholly outside the scope add no author, in the tests and in my probes.
- **Record accuracy.** Confirmed: 25 tests, 7 failures at 5c9376f6, and the corrected b6cf8417 count of 7. I read the 23-of-24 mutant log but did not rerun it. False: the equivalence claim (Bt) and "no maker is independent…" (R1 to R3).

## What I ran

- The core modules at HEAD, all OK:
  `f_s24b` 25, `judgment` 20, `l4b` 63, `l4c` 20, `support` 19, `phase_e_review` 44 (2 skipped).
- The earlier probes at HEAD.
- New probes at HEAD and 5c9376f6: `residual.py` (R1 to R3), `own_tx.py` (Bt, also on the mutant), and diagnostics `frame.py`, `own.py`, `own2.py`.
- The HEAD test module against 5c9376f6 code: 7 failures.
- The `no_own_undeclared` mutant and the R3 fix sketch, each on a `git archive` copy.

## Not examined

- The full 184-file suite, the protocol suite, models and release state.
- Whether Admission's real refusals (`AUTH_WRITE_SCOPE`, §18.1) block R1 to R3. The fixtures bypass Admission.
- `workflow.py`'s integrated-obligation authors.
- Rebases.
- Lineage of renamed units.
- The declaration-only fallback for `ssds.unclassified`.
- Behaviour at 245f2b51 for R1 to R3.
- Performance.
- F-S24c.

## Answers

**"Report your material findings, including from any tools or agents you launched, or state that you have none."**

I launched no agents. The material findings are R1, R2 and R3, which are fail-open authorship paths of B2u's and SC-F1's class that were already open at 5c9376f6, and Bt, the false mutant-equivalence claim with its missing test. SC-F1 still stands.

**"Did your work produce, run or review realized scientific results or prepare gate evidence? If so, give your null envelope."**

No scientific results. I ran tests, probes and mutants over synthetic fixtures as D4 review evidence. The envelope is the diff, its helpers, `frames.Frame.changed` and `writescope`. The "Not examined" list lies outside it.

**"Did your work evaluate more than one analysis, pipeline, model or parameter variant? If so, give count, kind and selection criterion."**

Yes, as falsification only:
- 2 code variants: the `no_own_undeclared` mutant and the R3 sketch.
- 2 code states: HEAD and 5c9376f6.
- 5 new probe scripts.

Every result is reported, with no selection.
