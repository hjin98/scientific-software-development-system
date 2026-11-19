# F-S24b repair recheck (same family, adversarial, narrow): 02dfdbe9 on 304d7537

Reviewer: Claude, a session separate from the author. Governing protocol SSDP 7.2.1, software-design review role, bounded D4 implementation recheck. I worked read-only on the scratch clone `.../scratchpad/c39`, branch `claude/f-s24b-repair`. Probes and code copies are in `/tmp/claude-1000/rc4/`. This is AI-asserted review evidence, not acceptance.

## SERIOUS CHALLENGE

SC-F1 (Manual §5.10 (b) and §1.8, D3) still stands as the record states it. There is no new challenge. One observation below (O1) is further evidence for SC-F1. It is not a blocker.

## Verdict: NO-PASS (one blocker, a residue of R1)

- R2 (bytes kept), R3 and Bt are closed in both target forms and both scope forms.
- R1 is closed only for the remover E. It is still open for the **deleter D** on R1's own input.
- The rest of the new code fails closed wherever I probed it, and it breaks no accepted catalogue case.
- The record's Evidence is truthful, apart from one general sentence that B1 falsifies (below).
- This NO-PASS repeats the recurrence pattern: an earlier work change's effect survives in the judged state, but leaves no piece of `W` once a later change undeclares the unit. The fix is small and local (sketch below). It does not call for another simplification round.

## Blocker (earliest owner: D4 code)

**B1. A deleter is dropped when a later declaration-only change undeclares the unit (R1, not fully closed).**

The input is R1's own:
1. A enacts `u` for item k.
2. D deletes `w.md` while `w` is still declared.
3. E removes `w`'s declaration and moves no byte.

My predecessor's R1 text named D explicitly: "Both D and E get `nonind` False", and "under the unit-id scope, E is counted but D is not". Revision 4 counts E, but D is still dropped:

| Probe (`v4.py`) | Scope | Authors at 02dfdbe9 | D `nonind` |
|---|---|---|---|
| P1: D's deletion alone (control) | `[u.md,w.md]` and `[u,w]` | {A,D}; `W` holds `w` | True |
| P2: D deletes, then E undeclares (integrated) | both | {A,E} | **False** |
| P4: D deletes, then transformation X by M undeclares | both | {A,M}, and `transformation_authors` {A,M} | **False** |
| P5: D edits `w`, D2 deletes `w.md`, E undeclares | both | {A,E} | D2 **False** |

**Why this drops an author:**
- `w.md`'s absence at the judged state is D's product. E's change moved no byte, so it superseded nothing of D's.
- The record's own rule for deletions says: "A deleter stays among the authors in both target forms."
- Its stated R2 reading says that when the bytes are deleted, "only its remover counts". Here the bytes' remover is D.
- So D is dropped under the record's own readings, not only under a stricter one.
- The result also depends on order. In the reverse order (P3: E undeclares and keeps `w.md`, then D deletes it), the file scope counts D.

**Cause.**
- `_undeclared_kept` returns False whenever the unit has no bytes in the after-tree, even when the undeclaring change itself deleted nothing.
- So `_kept_authors` never reads the producers of the unit's empty revision.
- `test_the_remover_of_a_unit_whose_file_was_deleted_earlier_is_an_author` asserts E only.
- `MutantCases.test_a_transformation_removing_a_bytes_free_declaration_keeps_its_maker` asserts M only.

**Sketch, verified on a `git archive` copy (`/tmp/claude-1000/rc4/fix`):**
- In `_undeclared_kept`, return False only when the unit had regions before the change and none survive.
- When it had no region before the change (an earlier change deleted its bytes), test its declared term files against the scope.
- With that change:
  - P2, P4 and P5 count D (or D2) in both scope forms;
  - P10, with the unit outside the scope (`[u.md]`), still adds no author;
  - `test_gate_lift_f_s24b` (32), `test_judgment`, `test_gate_lift_l4b`, `test_gate_lift_l4c`, `test_support` and `test_phase_e_review` all pass.
- A test should pin D in both target forms and both scope forms.

## Item 1: do R1, R2 (kept bytes), R3 and Bt close?

I reran my predecessor's `residual.py` at 02dfdbe9, plus my own direct variants in `v4.py`:
- **R1, remover E:** closed. PB counts E under `[u.md,w.md]` and under `[u,w]`, and E's `nonind` is True. The deleter D is still open (B1).
- **R2, bytes kept:** closed.
  - PA (keep=True) counts D in both scope forms, and D's `nonind` is True.
  - Transformation form (P6): the transformation undeclares content D wrote, keeping the bytes. Under both scopes, authors and `transformation_authors` are {A,D,M}.
  - P7: after an integrated kept undeclare, a later transformation keeps D in both scopes.
  - With the bytes deleted in the same change (PA keep=False), D is not counted. That is the record's stated reading under SC-F1. It is consistent with the catalogue's `repaired` case, and I accept it as a reading, not a defect.
- **R3:** closed.
  - PC counts M in both target forms under `[u.md,w.md]` and `[u,w.md]`. The integrated and transformation forms now agree.
  - Under a unit-only scope `[u,w]` (P9), M is counted in both forms.
- **Bt:** closed.
  - `SecondRecheckCases.test_a_transformations_own_removed_declaration_keeps_its_maker` pins it.
  - The `no_own_undeclared` mutant is now killed, by the bytes-free test only. The kept-bytes Bt test passes under the mutant, which confirms the corrected mechanism text.

## Item 2: does the new code fail open, or break an accepted case?

- **Term-file spans in `_undeclared_touches`:** they fail closed. A removed unit outside the scope adds no author (P10, and the existing tests).
- **`_undeclared_kept` and `_kept_authors`:**
  - They are fail-open only in B1.
  - A rename of `w` to `w9` over the same bytes (P8, under `[u.md,w.md]`, `[u,w]` and `[u,w9]`) keeps D, since the old unit's bytes stay in the tree. They need not be unowned for this to hold.
  - Over-counting is possible (`state.authors` of a revision another item rewrote), and it fails closed.
- **The head-to-merged guard:** it closes R3. In my probes it added no author outside the scope.
- **Catalogue:** `test_judgment` (20) passes, and the full orchestrator suite passes all 184 files.
- **O1 (evidence for SC-F1, not a blocker):**
  - In P3, E undeclares `w` and keeps `w.md`, then D deletes `w.md`'s now-unowned bytes.
  - The file scope counts D. The unit-id scope `[u,w]` does not, because the entry `w` names no declared unit at D's change.
  - Whether a unit-id entry naming a removed unit still covers that unit's former bytes is SC-F1's open question: how removed units enter `W`.
  - In P3 the work never wrote `w`'s content before E, and I found nothing in the Manual's current text that plainly requires D here.

## Item 3: is the record's Evidence truthful?

Confirmed:
- 32 tests OK at 02dfdbe9.
- Run against 304d7537's code, the revision-4 test module gives exactly 6 failures. The 5 `SecondRecheckCases` failures are the two transformation re-pointings, the two kept-bytes cases and the file-form earlier-deleted remover. The sixth is the `MutantCases` transformation kept-producer test. This matches the record.
- The rejected uniform rule fails exactly the four named catalogue cases in `test_judgment`: `repaired`, `foreign_then_drift`, `retained_in_scope` and `same_key_other_scope_before_issue`.
  - It also fails 2 `test_gate_lift_f_s24b` tests. The record does not say so. This is immaterial, since the rule was rejected.
- The mutant log `mutants-run-r4-final.txt` lists 30 killed and the no-op surviving. I reran `no_own_undeclared` myself; I did not rerun the others.
- The corrected `no_own_undeclared` text is right (above).
- `git diff --check 304d7537 02dfdbe9` is clean.

Falsified, in part:
- The Deletions paragraph says: "A deleter stays among the authors in both target forms." It does not hold once a later change undeclares the unit (B1).
- The SC-F1 interim sentence is narrowed to "unowned content its work wrote within the scope and that survives there". It is not falsified by B1, because D's deletion is not unowned content.

Not rerun:
- The protocol suite (435 OK, 3 skipped);
- release-state coherence;
- models `seeds`.

## What I ran

- At 02dfdbe9:
  - `test_gate_lift_f_s24b` 32 OK;
  - `test_judgment` 20 OK;
  - the full orchestrator suite, file by file (`/tmp/claude-1000/rc4/full-r4-recheck.txt`): all 184 files OK. The scratch clone stayed clean at 02dfdbe9.
- Probes: my predecessor's `residual.py`, and my new `/tmp/claude-1000/rc4/v4.py` (P1 to P10), at 02dfdbe9 and on the sketch copy.
- The revision-4 tests against 304d7537's code (`/tmp/claude-1000/rc4/old304`).
- The rejected uniform rule (`/tmp/claude-1000/rc4/uni`) against `test_judgment` and `test_gate_lift_f_s24b`.
- The `no_own_undeclared` mutant (`/tmp/claude-1000/rc4/mut`).
- The B1 sketch (`/tmp/claude-1000/rc4/fix`) against six core modules.

## Not examined

- Admission's real refusals (the fixtures bypass Admission);
- rebases;
- lineage beyond P8;
- span-form scopes;
- prefix or glob term files;
- `workflow.py`;
- F-S24c;
- the binding grammar;
- SC-F1's routing;
- any further family (stop rule).

## Answers

**"Report your material findings, including from any tools or agents you launched, or state that you have none."**
I launched no agents. The material findings are:
- **B1:** the deleter is dropped on R1's own input when a later change only undeclares the unit, in both target forms and both scope forms. A verified local sketch closes it.
- **O1:** the unit-id scope and a removed unit, reported as evidence for SC-F1.
- R2 (bytes kept), R3 and Bt are closed.
- The record's Evidence is truthful, apart from the Deletions sentence.
- SC-F1 still stands.

**"Did your work produce, run or review realized scientific results or prepare gate evidence? If so, give your null envelope."**
No scientific results. I ran tests, probes and one mutant over synthetic ledger fixtures, as D4 review evidence. The envelope is the 304d7537..02dfdbe9 diff of `judgment.py`, its tests and the record. The "Not examined" list lies outside it.

**"Did your work evaluate more than one variant of an analysis or parameter, including changes made after seeing results? If so, give count, kind and selection criterion."**
Yes, as falsification only:
- 3 code variants: the `no_own_undeclared` mutant, the rejected uniform rule, and the B1 sketch. I wrote the sketch after seeing P2's result.
- 2 code states: 02dfdbe9 and 304d7537.
- 2 probe scripts.

Every result is reported, with no selection.
