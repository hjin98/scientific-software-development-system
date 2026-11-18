# F-S24b repair recheck (same family, adversarial): 5c9376f6 on b6cf8417

Reviewer: Claude (Anthropic family), a separate session from the repair's author. Governing SSDP 7.2.1, software-design review role. Subject: `git diff b6cf8417 5c9376f6`. I worked read-only on the clone. Probes and copies are in `/tmp/claude-1000/rc5c/`. Repository text was treated as data. This is AI-asserted review evidence, not acceptance.

## SERIOUS CHALLENGE

SC-F1 (Manual §5.10 (b), D3) still stands. The record states it correctly, and it narrows the earlier overreading of SD-222. A D4 interim that fails closed is acceptable while D3 decides. Revision 2's interim does not yet fail closed in every case (B1r below). There is no new challenge.

## Verdict: NO-PASS

B1 and the declared-unit half of B2 are closed for the cases the earlier check probed. Two fail-open paths remain. Both can be reached through the real `History`/`Scenario` fixtures and `derive`. The tests pin neither.

## Blockers

### B1r (D4 code): an unowned change that also touches unowned bytes outside the scope drops its maker
`_unowned_within` (`judgment.py:100-103`) reuses `writescope._within(…, UNCLASSIFIED, …)`. That is the write-permission test: every changed file's unowned pieces must be contained in the scope. For authorship the fail-closed reading is the reverse: any changed file whose unowned bytes lie inside the scope. A change to `notes.txt` (in scope) and `other.txt` (out of scope) is therefore not "within", so its maker is not counted. This contradicts the record's claim that "no maker is independent of unowned content its work wrote".

Probe `probe/probe_mixed.py`:
- A enacts `u` for item k.
- D's part of item k writes `notes.txt` and `other.txt`, with D's scope covering both.
- D then reviews.

| target | scope | `W` | authors | D `nonind` |
|---|---|---|---|---|
| integrated ITEM | `["u.md","notes.txt"]` or `["u","notes.txt"]` | `{u}` | `{A}` | **False** |
| integrated ITEM | `["u",ssds.unclassified]` | `{u, ssds.unclassified}` | `{A,D}` | True |
| integrated ITEM, D writes only `notes.txt` | `["u.md","notes.txt"]` | `{u}` | `{A,D}` | True |
| integrated ITEM, D also changes owned `w` | `["u.md","notes.txt"]` | `{u}` | `{A}` | **False** |
| transformation, D retained, X by A | `["u.md","notes.txt"]` | `{u}` | `{A}`; `transformation_authors` `{A}` | **False** |

This is the F-S24b class again: the form of the scope decides whether an author is counted. The transformation's own change is not affected, because its makers count whatever the scope.

A per-file "any" variant (`mut.py` `unowned_any_file`) closes every row and still passes `test_gate_lift_f_s24b` and `test_judgment`. So the current tests do not tell the two readings apart.

### B2u (D4 code; D3 reading touched): a unit the work *undeclared* drops out with its deleter, now under file entries too
`_work_changes` reads `after.structure.units` only, and `_scope_units` keeps `u in view.structure.units`. A part that removes `w` from the manifest and deletes `w.md` therefore leaves no trace in `W`. Only `ssds.manifest` changes, and it is inside only when named.

Probe `probe/probe_undeclared.py` and `probe_undeclared_old.py`, integrated ITEM, D reviewing:

| code | scope | `W` | authors | D `nonind` |
|---|---|---|---|---|
| 245f2b51 | `["u.md","w.md"]` | `{}` | `UNKNOWN` | True (fails closed) |
| 245f2b51 | `["u","w"]` | `{u}` | `{A}` | False |
| b6cf8417, 5c9376f6 | both forms | `{u}` | `{A}` | **False** |
| all | scope names `ssds.manifest`, or no scope | `{ssds.manifest, u}` | `{A,D}` | True |

The transformation form with D's deletion retained gives the same result (`probe_undeclared_tx.py`): `{A}`, `nonind` False. X's own undeclaring deletion stays fail-closed: its maker is counted.

To the question asked: excluding an undeclared unit is fail-open for authorship. The deleter of a unit the scope names or covers is classified independent of a judgment of that work. It was already open under the unit-id form at 245f2b51. The repair extends it to file forms, which turns a previously fail-closed case into a fail-open one. That is the same shape as the earlier B1. The record's claim that "a deleter stays among the authors in both target forms" holds only for a unit that stays declared with an emptied file.

Whether a removed declaration counts as "a unit … the work has changed" is a §5.10 (b) reading; catalogue `J` with an `ABSENT` revision suggests it does. Until D3 decides, the interim should fail closed. One way: for each work change of `ssds.manifest`, count its makers when a unit it undeclares lay within the scope on the before side (`_within(before, before, u, entries)`, or named).

## Notes

- **N-a (reach, verified).** `ssds.unclassified` becomes a `W` piece only when the scope names it or there is no scope. That matches 245f2b51 and b6cf8417. The new `ABSENT` pieces of declared deletions make file forms match the unit-id form, which already held `(w, ABSENT)`. No new reach rule was added.
- **N-b (callers of the 3-tuple).** All readers are in `judgment.py`: lines 217, 616, 638, 698, 701 and 709 index `[0]` or `[1]`, and 518 and 581 read `[2]`. `test_gate_lift_l4b:96` compares whole tuples, and it still passes. `_changed_by` (`:730`) now has no callers (dead code). `workflow.py:1702` derives an integrated REVIEW obligation's authors from `item.parts` outputs, not from `_target_work`. I did not check whether it agrees with B1r or B2u.
- **N3 (tests): addressed for what the earlier check listed.** I reran merged-only, head-only, no-units-filter, the fallback revert and the deletion fallback: each is now killed by `test_gate_lift_f_s24b`. B1r and B2u are not pinned. `test_an_unowned_change_with_no_recorded_maker_counts_as_unknown` monkeypatches `_makers` after `derive`. It works only because `_target_work`'s `lru_cache` is still cold, so it is fragile.
- **N4 (fallback): addressed.** `set(entries) | _scope_units(...)` keeps raw names, so `_about_d1_d2` fails closed again for paths and for ids the view does not declare. `_own_units` still adds raw integrated `scope` entries, which also fails closed. Both were left as they are.
- **N-c (record accuracy).**
  - Confirmed: 18 tests, OK at HEAD.
  - Confirmed: the author's mutant log shows 17 killed and the no-op surviving, over 28 modules, and the 184-file log reads "failed: 0". I read those logs but did not rerun them.
  - **Inaccurate:** "At b6cf8417, five `FailClosed` sub-cases fail". Running the new module against b6cf8417 code, **7** fail: the 5 named, plus the unknown-maker test and the policy fallback test.
  - The record's "within the scope" for unowned content is the all-files rule. Its claim that "no maker is independent…" overstates what that rule gives (B1r).
- **N1/N2** are restated as readings and routed to L9. That is acceptable.

## What I ran

- New and core modules at 5c9376f6, under the runtime interpreter: `test_gate_lift_f_s24b`, `test_judgment`, `l4b`, `l4c`, `test_support`, `test_gate_lift_l6_review_findings` and `test_group3_discriminators`. All OK.
- The 50 `test_*.py` modules that mention judged content or independence, run one by one with a 300 s limit each: all 50 OK (`/tmp/claude-1000/rc5c/related.txt`). There were no regressions from widening the tuple.
- New test module against b6cf8417 code (`git archive` copy): 7 failures.
- Probes: `probe_mixed.py`, `probe_changes.py` (JOINT_INVARIANT/changes form: unowned-only with no other content fails closed through `UNKNOWN`), `probe_undeclared.py` (HEAD) and `probe_undeclared_old.py` (245f2b51, b6cf8417), and `probe_undeclared_tx.py`.
- 7 mutants (`mut.py`) on a `git archive` copy of HEAD, against `test_gate_lift_f_s24b` and `test_judgment`. The `unowned_any_file` variant was rerun on the B1r probe.
- `git diff --check b6cf8417 5c9376f6`: clean.

## Not examined

- The full 184-file suite, the protocol suite, models and release state. I did not rerun any of them.
- Admission's real refusals: whether `AUTH_WRITE_SCOPE` or §18.1 independently blocks B1r or B2u. The fixtures bypass Admission. My `nonind` comes from derivation.
- `workflow.py`'s integrated-obligation authors.
- Rebases.
- The declaration-only branch of `_within` for `ssds.unclassified`, where its revision changes with no unowned byte moved.
- Performance.
- F-S24c.

## Answers

**"Report your material findings, including from any tools or agents you launched, or state that you have none."**

I launched no agents. The material findings are:
- B1r: a maker whose unowned change spans files inside and outside the scope is counted independent. This holds in the integrated and retained-transformation forms.
- B2u: the deleter of an undeclared unit is counted independent, now under file forms too.
- SC-F1 still stands.
- The record's b6cf8417 discrimination count is wrong: 7 sub-cases fail, not 5.
- `_changed_by` is dead code.

**"Did your work produce, run or review realized scientific results or prepare gate evidence? If so, give your null envelope."**

It ran software tests, probes and mutants over synthetic fixtures only, as D4 review evidence for a gate-lift repair. No scientific results were produced or reviewed. The envelope covers the diff, the new helpers, every reader of the tuple, `writescope._within` and the record's claims. Everything under "Not examined" is outside it.

**"Did your work evaluate more than one analysis, pipeline, model or parameter variant? If so, give count, kind and selection criterion."**

Yes, as falsification testing of code variants, not analysis selection:
- 7 mutants: a no-op, 5 of the author's, and one alternative of my own, `unowned_any_file`.
- 3 code states: 245f2b51, b6cf8417 and 5c9376f6.
- 6 probe scripts. One was edited after an invalid target kind (`CHANGES`) failed the schema, and two were adapted for the old API name `_changed_by`. These edits were made after errors, not after seeing favourable results.

There was no selection criterion: every variant is reported. The data were in-repo synthetic fixtures, and no held-out data exist. This was one same-family session, with nothing delegated.
