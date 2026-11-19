# F-S24b narrow recheck (same family, adversarial): 7cd1d124 on 02dfdbe9, B1 only

Reviewer: Claude, a session separate from the author. Governing protocol SSDP 7.2.1, software-design review mode, bounded D4 implementation recheck of one repaired blocker. I worked read-only on `git archive` copies under `/tmp/claude-1000/`:
- `rc5/` holds 7cd1d124;
- `rc5old/` holds 02dfdbe9, with 7cd1d124's test module copied in;
- `rc5fix/` holds 7cd1d124 plus my one-hunk sketch.

I never ran anything in the scratch clone's working tree, and I made no commits, pushes or tracked edits. This is AI-asserted review evidence, not acceptance.

## SERIOUS CHALLENGE

None new. SC-F1 still stands as the record states it. O1 is unchanged: P3 under `[u,w]` still does not count D, as recorded.

## Verdict: NO-PASS (one blocker, a direct variant of B1)

- **B1 as recorded is closed.** This holds in both target forms, both scope forms and the edited-first variant. The outside-the-scope control adds no author.
- **No accepted case breaks.** The six modules pass, and every other probe either agrees with revision 4 or over-counts in a fail-closed way.
- **One direct variant of B1 is still open (B1v, below).** It goes through the same function and the same guard line. It was already open at 02dfdbe9, so it is a residue that revision 5 did not reach, not a regression. It falsifies the record's Deletions sentence again, just as B1 did.
- **A local, verified sketch closes B1v.** It generalizes revision 5's per-unit test of an earlier deletion to a per-file test. This is not a new case, and it does not call for another simplification round.

## Blocker (earliest owner: D4 code, `judgment._undeclared_kept`)

**B1v. If the undeclaring change also deletes the unit's remaining bytes, the earlier deleter of the unit's other file is dropped.**

Input (`v5.py`, V2). The unit `w` declares two files, `w.md` and `w2.md`:
1. A enacts `u` for item k.
2. D deletes `w.md`. `w` stays declared through `w2.md`.
3. E removes `w`'s declaration and deletes `w2.md`.

| Scope | 7cd1d124 authors | D `nonind` | V0 control (D's deletion, no step 3) |
|---|---|---|---|
| `[u,w]` | {A,E} | **False** | {A,D}, True |
| `[u.md,w.md,w2.md]` | {A,E} | **False** | {A,D}, True |
| `[u.md,w.md]` (part scope) | {A,E} | False | {A}, False (the accepted part-scope rule) |

At 02dfdbe9 the results are identical.

**Why this drops an author by the record's own readings:**
- `w.md`'s absence in the judged state is D's product. E did not touch `w.md`, so it superseded nothing of D's. That is exactly the rationale of the B1 bullet: "that deletion is the unit's current state and survives, so its deleter stays an author".
- The guard `if regions and not spans: return False` implements "When the change itself deletes the bytes, only its remover counts" per unit, not per file. So E's deletion of `w2.md` also erases D's surviving deletion of `w.md`.
- The Deletions sentence "A deleter stays among the authors in both target forms" is false here.
- The accepted same-change reading (PA keep=False, and its two-file analog V8: D edits `w.md`, then E deletes both files and undeclares) correctly drops D, because there E deleted D's bytes. B1v differs only in that E deletes bytes D never wrote.

**Sketch.** It is verified in `rc5fix/`; the diff is `judgment-b1v-sketch.diff`, next to this report.
- The change: in `_undeclared_kept`, add to the surviving spans each declared term file already absent from `before.tree`, and return False only when no span remains. This replaces both the `regions and not spans` guard and the `not regions` branch.
- Effect on the probes:
  - V2 counts D under all three scopes. V3, B1 itself on a two-file unit, still counts D.
  - V1 under the part scope `[u.md,w.md]` now counts D where its V0 control does not. That is over-counting, and it fails closed.
  - V5 and P10, the outside-the-scope cases, still add no author. V8 and PA keep=False still drop D.
  - `v4.py` and `residual.py` give byte-identical output to unmodified 7cd1d124.
- Tests: `test_gate_lift_f_s24b` (34), `test_judgment`, `test_gate_lift_l4b`, `test_gate_lift_l4c`, `test_support` and `test_phase_e_review` all pass.
- A test should pin V2 under `[u,w]` and the full file scope. V8 should stay as the same-change control.

I did not check the Manual's own text for B1v. I judged it by the same standard the previous recheck used for B1: the record's stated readings.

## Item 1: is B1 closed?

Yes. I copied `v4.py` and `residual.py` into `rc5/orchestrator` and ran them with `PYTHONPATH=src:.`:
- **P2, D deletes and then E undeclares:**
  - authors {A,D,E} with D `nonind` True, under both `[u.md,w.md]` and `[u,w]`;
  - at 02dfdbe9 the result was {A,E}.
- **P4, the transformation form:**
  - authors and `transformation_authors` {A,D,M}, with D `nonind` True, under both scopes.
- **P5, the edited-first variant (D edits, D2 deletes, E undeclares):**
  - authors {A,D2,E}, with D2 `nonind` True, under both scopes.
  - The new test's other edited-first order (D2 edits, then D deletes) passes in both scope forms.
- **The outside-the-scope controls (`[u.md]`):**
  - P10 (integrated, reviewer E) gives authors {A};
  - the new test's outside subtest (reviewer D) gives {A};
  - my V5 (the transformation form, reviewer D) gives {A,M}. M's own removal counts whatever the scope, and D is not added.
- **`residual.py`:**
  - PB counts D and E in both scope forms, for both reviewers.
  - PA keep=True counts D. PA keep=False drops D, the stated reading.
  - PC is unchanged ({A,M}).
- **Unchanged from 02dfdbe9:** P3 (O1), P6, P7, P8 (the rename) and P9.

## Item 2: does the change drop an author or break an accepted case?

- **Modules at 7cd1d124:** all pass.
  - `test_gate_lift_f_s24b`: 34 OK;
  - `test_judgment`: 20 OK;
  - `test_gate_lift_l4b`: 63 OK;
  - `test_gate_lift_l4c`: 20 OK;
  - `test_support`: 19 OK;
  - `test_phase_e_review`: 44 OK, 2 skipped.
- **The new branch adds no author outside the scope** (P10, V5, the new test's outside subtest). It over-counts only in a fail-closed way.
- **B1v**, above, is the one drop I found in a direct variant. It predates revision 5.
- **Part-scope controls V0, V1 and V4 under `[u.md,w.md]`** drop D both with and without the undeclare. V7 shows the same for a plain edit. This is the record's accepted rule, "A unit only partly covered is not inside", so it is not a defect of this change.
- **Two minor items, not blocking:**
  - `_kept_authors`' docstring still says "while keeping its bytes within the scope", which revision 5 widened.
  - The transformation-form B1 test pins the file scope only. P4 shows the unit-id form works.

## Item 3: is the record's new text truthful?

**Status.** "repair revision 5 on the scratch branch; not integrated" is true. HEAD is 7cd1d124, and `git diff --check 02dfdbe9 7cd1d124` is clean.

**The B1 repair bullet.** It is true for single-file units and for a multi-file unit whose bytes were all deleted earlier (V3). It does not hold for B1v. The Deletions paragraph's "A deleter stays among the authors in both target forms" is falsified by B1v.

**O1.** It is accurate: P3 under `[u,w]` gives {A,E}, and under the file scope {A,D,E}. The SC-F1 framing matches the third recheck.

**The discrimination at 02dfdbe9.** It is confirmed exactly: 7cd1d124's module run against 02dfdbe9's code gives 5 failures, and nothing else fails.
- The four integrated sub-cases fail: both scopes, with and without the earlier edit.
- The transformation case fails.
- The outside-the-scope control passes.

**The paused-mutant note.** It is consistent with the files:
- `mutants-run-r5-part1.txt` lists the no-op surviving and 19 killed, 20 entries in all;
- `resume-r5.sh` exists;
- `mutants-run-r5-part2.txt` exists and is empty.

I did not judge the mutant results, and I did not verify "Against this module alone, all 33 are killed". Neither did I verify that the uniform rule fails "two of this repair's own tests", which the third recheck reported. The full suite at revision 5 is honestly marked pending.

## Probes executed

- `v4.py` (P1 to P10) and `residual.py`: at 7cd1d124, and on the sketch, where the output is byte-identical to 7cd1d124's.
- My `v5.py` (V0 to V8: two-file units, the transformation form, the outside-scope transformation form, single-entry scopes, the part-scope edit control, and the same-change control). I ran it at 7cd1d124, at 02dfdbe9 (V0 to V3) and on the sketch.
- The six modules at 7cd1d124 and on the sketch.
- 7cd1d124's test module against 02dfdbe9's code.

`v5.py` and the sketch diff are next to this report.

## Not examined

- Admission's real refusals (the fixtures bypass Admission);
- span-form scopes. A zero-width `(file, 0, 0)` span meets a span atom only at offset 0;
- prefix or glob term files;
- rebases;
- `workflow.py`;
- the full suite;
- the mutant results;
- the Manual's text for B1v;
- SC-F1's routing, F-S24c, the binding grammar and O1's question.

## Answers

**"Report your material findings, including from any tools or agents you launched, or state that you have none."**
I launched no agents. The material findings are:
- B1 is closed as recorded.
- B1v is open: a direct, pre-existing variant on a two-file unit, where the undeclaring change also deletes the remaining file. It drops the earlier deleter, and D's `nonind` is False, under `[u,w]` and under the full file scope. A verified per-file sketch closes it.
- The Deletions sentence in the record is falsified by B1v.
- O1 and SC-F1 are unchanged. No accepted case breaks.

**"Did your work produce, run or review realized scientific results or prepare gate evidence? If so, give your null envelope."**
No scientific results. I ran tests and probes over synthetic ledger fixtures as D4 review evidence. The envelope is the 02dfdbe9..7cd1d124 diff of `judgment.py`, its tests and the record. The "Not examined" list lies outside it.

**"Did your work evaluate more than one variant of an analysis or parameter, including changes made after seeing results? If so, give count, kind and selection criterion."**
Yes, for falsification only:
- 3 code states: 7cd1d124, 02dfdbe9, and 7cd1d124 plus the sketch. I wrote the sketch after seeing V2.
- 3 probe scripts.

Every result is reported, with no selection.
