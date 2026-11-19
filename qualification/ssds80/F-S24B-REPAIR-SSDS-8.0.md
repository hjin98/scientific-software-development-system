# F-S24b repaired: a work judgment's judged content under path-scoped write scopes

**Status: repair revision 6 on the scratch branch, frozen at `3edc764b`; the GPT-family review PASSED, with SC-F1 open and its counterexamples E1-E3 recorded ([report](F-S24B-REVIEW-3EDC764B-CODEX.md)); not integrated.** Governing
SSDP 7.2.1. Claude (Anthropic family) wrote the repair and this record on 2026-11-18, on `245f2b51` (C39's closed
round). It is AI-asserted build evidence, not stakeholder acceptance. The finding and its probe are in
[C39's batch 9](GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md#batch-9-an-integrations-uncovered-paths-c39-s-24-raised-2026-11-17)
and [Codex Astra's check](C39-DECISION-CHECK-E68A4A88-CODEX.md) (F-S24b, high consequence, earliest owner D4).
Revision 1, `b6cf8417`, failed its same-family check ([report](F-S24B-REPAIR-CHECK-B6CF8417-CLAUDE.md), NO-PASS
B1 and B2, a bounded SERIOUS CHALLENGE SC-F1). Revision 2, `5c9376f6`, failed its same-family recheck
(NO-PASS B1r and B2u, below; [report](F-S24B-RECHECK-5C9376F6-CLAUDE.md)). Revision 3, `304d7537`, failed its
second recheck (NO-PASS R1, R2, R3 and a false mutant claim, Bt; [report](F-S24B-RECHECK-304D7537-CLAUDE.md)).
Revision 4, `02dfdbe9`, failed its narrow third recheck on one residue of R1 (NO-PASS B1: an earlier deleter dropped
when a later change only removes the declaration; [report](F-S24B-RECHECK-02DFDBE9-CLAUDE.md)); that check found
R2's kept bytes, R3 and Bt closed and the rest of revision 4 failing closed. Revision 5, `7cd1d124`, closed B1; its
narrow probe recheck found one direct variant still open, which predates revision 5 (NO-PASS B1v: a removed unit
over two files; [report](F-S24B-RECHECK-7CD1D124-CLAUDE.md)). Revision 6 repairs it by a simplification, below.

**Why the rounds recur, and the simplification tried.** Each round found another kind of change that writes
content within the scope while leaving no piece in `W`: unowned bytes, deletions, removed declarations, then
earlier content of a removed unit and a declaration-only move. After the third NO-PASS, the convergence rule asked
for simplification before another additive repair. One uniform rule was tried: the makers of every work change
whose bytes or declarations meet the scope are authors. It fails four accepted catalogue cases in `test_judgment`
(`repaired`, `foreign_then_drift`, `retained_in_scope`, `same_key_other_scope_before_issue`). There, a maker
whose content a later change superseded is not an author: authorship follows current content, not every change
that touched the scope. It was rejected (kept as untracked `judgment-uniform-rule-rejected.py`; it also fails two
of this repair's own tests, the third recheck found). So the case
analysis is forced by SC-F1 itself: unowned content and removed units have no piece in `W`, so their current
content's authors must be found case by case. The recurrence is evidence for SC-F1, which only the Manual's owner
can close by saying how such content enters `W`. Five rounds now: the fourth NO-PASS (B1) was a residue of R1's own
input, not a new kind of change, and the third recheck reported its one further observation (O1, below) as
evidence for SC-F1 rather than a blocker.

**Revision 6's simplification.** The fifth NO-PASS (B1v) showed the per-case branches themselves were the defect:
revision 5 asked per unit whether the change deleted its bytes, while a unit's state survives per file. Revision 6
replaces those branches with one rule: a removed unit's producers stay authors while any of its files' state
survives within the scope, that is, its bytes that stay or a declared file an earlier change already deleted
(`_undeclared_kept`). Bytes the remover deletes do not survive. It passes the accepted catalogue and every earlier
probe unchanged. Under the review rule for a pre-existing defect, the next check is the reviewer's own probes and
the mutants against the fix, then one GPT-family review of the frozen candidate, rather than another same-family
pass. The five NO-PASS same-family rounds stay evidence for SC-F1: each found the same question, how removed and unowned content enters
`W`, from another side.

## SERIOUS CHALLENGE SC-F1: how unowned content enters judged content

Raised by the same-family check of `b6cf8417`, and accepted by the author as stated. **Earliest owner:** the
Manual's §5.10 (b), with §1.8 (D3). **Kind:** an ambiguity in accepted authority.

Manual §5.10 (b) judges "every unit inside its target's scope that the work has changed", and the work includes
"the transformation's own change". `ssds.unclassified` is one unit holding every unowned byte in the tree. The
section never says how it enters `W`. Each natural reading has concrete bad cases (not every input fails; Codex's
review of `3edc764b`, N1):
- **By containment**, it is inside a path scope only when the scope covers all of it, so once any unowned content
  lies outside, a change made only of unowned bytes is not judged and, with a nonempty `W` and no other author
  excluding it, its maker is independent. (The write-scope owner's permission test `writescope._within` reads
  unowned changes file by file; it is not this whole-unit containment.)
- **Whole**, as a piece `(ssds.unclassified, rev)`, it brings in unrelated content and its authors from the whole
  tree, and every reach then hangs on unrelated unowned bytes: an adverse judgment stops reaching a re-dispatch
  that kept the rejected content once anyone changes any unowned byte.

SD-222 does not decide this. It defers a different question: whether an item that writes only unowned content owes
a `REVIEW`. Revision 1 of this record read more into SD-222 than it says.

**The D4 interim, which fails closed.** `ssds.unclassified` is no piece of `W` unless the scope names it, as before,
so reach is unchanged. Instead the makers of every change of the work to unowned content that touches the scope
are authors of `W`. "Touches" means some changed file's unowned bytes meet the scope's byte regions on either side
(`_unowned_touches`). This is the fail-closed reading for authorship. It is not the write-scope owner's permission
test, which asks that every changed piece lie inside: revision 2 reused that test, so a change reaching both inside
and outside the scope dropped its maker (B1r). The transformation's own change to unowned content counts whatever
the scope. A change no transformation made counts as of unknown authors. This fails closed for the cases the tests and
probes cover, not universally: Codex's review found three counterexamples, E1-E3 below, whose missing inclusion
rule is SC-F1's own question. The interim holds until the Manual's owner settles SC-F1.

**Routing (SD-223, stakeholder record item 137, 2026-11-19).** SC-F1 goes to the later Manual amendment batch with
SD-222. The interim holds meanwhile and is disclosed at L10, with this record's stated readings: R2 with the bytes
deleted, N2, O1 and the partial-scope over-count, and with Codex's counterexamples E1-E3 below. SC-F1 stays open until that batch. The decision does not accept
the interim as the Manual's reading.

**Observation O1 (the third recheck; evidence, not repaired).** E removes `w`'s declaration and keeps `w.md`, so its
bytes become unowned; then D deletes those bytes. A file scope `[u.md, w.md]` counts D. A unit-id scope `[u, w]`
does not, because at D's change `w` names no declared unit. Whether a unit-id entry naming a removed unit still
covers that unit's former bytes is SC-F1's own question, how removed units enter `W`, and the Manual's current text
does not plainly require D here. It goes to the Manual's owner with SC-F1.

**Counterexamples E1-E3 (Codex's review of `3edc764b`; evidence for SC-F1, not repaired).** Each was reproduced
exactly in the author's clone (`scratch-c39-2026-11-17/f-s24b/codex-review-3edc764b/`). None bypasses Admission's
checks, and none is an authenticated exploit: they are schema-checked fixture histories.
- **E1, a re-pointed declaration.** A changes `u` for work k; another work supplies unowned `w2.md`; D changes
  `w.md` for k while `w` owns it; M, also for k, re-points `w` to `w2.md`, keeping D's bytes in `w.md`, now
  unowned. D reviews the integrated result in scope `[u.md, w.md, w2.md]`: `W` is `{u, w}`, the authors `{A, M}`,
  and D is independent. `_kept_authors` reads only removed units, and `w` is still declared. In the transformation
  form D is also missing from the explicit authors, but `UNKNOWN` is among them, so D is not independent.
- **E2, a foreign replacement of unowned content.** A changes `u` for k; D writes `notes.txt` for k; G replaces
  it for another work. G reviews k in `[u.md, notes.txt]`: the authors are `{A, D}` and G is independent. With a
  later transformation of k by M that keeps the file, the authors are `{A, D, M}` and G is still independent. The
  catalogue case `foreign_then_drift` follows the current producer of a declared unit; carrying that to unowned
  content needs SC-F1's missing construction.
- **E3, reach unchanged.** With `u` kept, an adverse review of a candidate with `notes.txt` "bad" and a later
  review with it "fixed" have the same `W`, `{u}`, under `[u.md, notes.txt]`, so the adverse judgment still
  reaches the repaired target. That is the interim's deliberate choice (reach unchanged), not content fidelity.

## The defect

`derivation/judgment.py` built `W` as `work & scope`, with `scope` the raw entries of the task's write scope
(`_transformation_work`) or of an integrated target's `scope` (`_target_work`). A write-scope entry may be a
unit, a file or a prefix (`plans.resolve`). So a unit covered only by a file entry fell out of `W`, and its authors
with it.

Codex's probe ran through the real fixture and `derive`:
- Under scope `["u.md"]`, both target forms had an empty `W` and `UNKNOWN` authors.
- Under `["u.md", "v"]`, a transformation review's `W` kept `v` and its author B, and dropped `u` and its author
  A.

## The repair (revision 6)

`judgment._scope_units` gives the units of the work inside the scope to both target forms and to the policy-domain
fallback. "Inside" is the one write-scope owner's rule (`writescope._within`, the rule `AUTH_WRITE_SCOPE` and
conformance's write-scope template read): a unit is inside when the scope names it, or when its region is contained
in the entries' byte regions on both sides. So:
- **Entry form.** A unit is inside whether the scope names it, a file holding it or a prefix above it.
- **Composites.** A scope naming a composite holds its members, since they lie inside its region, as I2's coverage
  by containment reads. This is a stated behaviour change: under a unit-id scope naming a composite, `W` now also
  holds the composite's changed parts, which widens `W` and its authors and fails closed. A scope naming a member
  does not hold the composite.
- **Partial cover.** A unit only partly covered is not inside. The write-scope owner refuses a write to such a unit
  in the enactment's own scope; for an integrated target, see N1 below.
- **Deletions (B2).** A unit with a region in neither of the target's views, one the work deleted, is inside when it
  lay within the scope at a change of the work that changed it, by the same rule (`_work_changes`, `_views`). A
  deleter stays among the authors in both target forms, and also after a later change removes the unit's
  declaration, by the surviving-state rule below (B1, B1v).
- **Removed declarations (B2u).** A unit whose declaration the work removed is no piece of `W`, as before, since
  the judged state does not declare it. Its remover's makers are authors of `W` when the scope names the unit or
  the unit's region before the change, or a file its declaration names, meets the scope (`_undeclared_touches`;
  the declared files cover a unit whose file an earlier change deleted, R1). The transformation's own removal
  counts whatever the scope.
- **A removed unit's surviving state (R2, B1, B1v).** When a change removes a unit's declaration, the unit's state
  before it survives file by file: its bytes that stay in the tree, as unowned content, and each declared file an
  earlier change already deleted, since that deletion still stands. If any of it survives within the scope and the
  work wrote the unit, its producers just before the change remain authors of `W` (`_undeclared_kept`,
  `_kept_authors`). Bytes the change itself deletes do not survive: for them only the remover counts. The rule
  reads the unit's producers as a whole, so a scope covering only part of the unit may count a producer of the
  other part, which fails closed.
- **A removed unit's surviving bytes (R2).** When a change removes a unit's declaration but keeps its bytes within
  the scope, its content survives as unowned content, and its producers just before the change remain authors of
  `W` if the work wrote it (`_undeclared_kept`, `_kept_authors`). Content the work never changed, such as genesis
  content, is not judged (§5.10 (b)). When the bytes are deleted too, the earlier content is gone and only its
  remover counts, as superseded content's makers do not in the catalogue's `repaired` case. This is a stated
  reading under SC-F1.
- **A declaration-only move of unowned content (R3).** `Δ(X)` reads the base under the merged structure, so it
  misses a change that only re-points a declaration. The transformation's own guard therefore also compares the
  head and merged revisions of `ssds.unclassified`, as the integrated reader does. Whether a removed declaration is "a unit ... the work has changed" (§5.10 (b)) is the
  Manual's reading; this fails closed meanwhile, and it is disclosed with SC-F1. Revision 2 left this open, and it
  extended the unit-id form's pre-existing gap to file forms.
- **Unowned content (B1, B1r).** It follows SC-F1's interim above (`_unowned_touches`). It and the removed
  declarations are counted by one reader, `_unpieced_makers`, over the work's selected changes. Both work-author
  readers, `judged_authors` and `transformation_authors`, read it.
- **The work filter is unchanged.** A covered unit the work did not change is not judged and does not widen the
  authors (§5.10 (b)'s "content in the scope that the work never changed").
- **The empty cases.** No scope still means every unit, and an empty integrated scope still holds none.
- **The policy-domain fallback** (used when `W` is empty) keeps the scope's raw names, as before, and adds the units
  inside the scope (N4).

**Readings for review.**
- **Both sides (N2).** A transformation's "inside" reads both sides, `Σ_n` and the merged tree, as the write-scope
  owner does, though §5.10 (b) names one state. A unit moved into the scope from outside it is therefore not inside,
  and `W` fails closed. Admission's write-scope check refuses such a write anyway.
- **An integrated target's own `scope` (N1).** Containment there relies on that field equalling the item
  revision's write scope (§5.10 (b)). Nothing checks this yet. Item-level and integrated-result reviews are L9's
  ("template 5 ... each needs an integration"), so L9 owes the check, or a disclosure.

## Tests

`orchestrator/tests/ssds/test_gate_lift_f_s24b.py` has 36 tests.
- **`ThroughDerivation`:** Codex's five probe cases as assertions, through the real fixture and `derive`, for the
  unit and file forms and both target kinds; the mixed scope keeps both authors. Also: a covered unit the work did
  not change is not judged; a composite scope holds its part, and a part scope not its composite.
- **`FailClosed`, the check's blockers:**
  - a maker whose work wrote only unowned content is not independent of it (`nonind`), under three scope forms;
  - another part's unowned content keeps its maker among the authors;
  - unowned content outside the scope adds no author;
  - an unowned change with no recorded maker counts as of unknown authors;
  - a deleted unit keeps its deleter, in both target forms;
  - a file-scoped judgment supports its unchanged integration.
- **`StructureCases`, the check's probes:**
  - a unit the work creates in a covered file is judged;
  - a unit moved in from outside fails closed;
  - a partly covered unit is not inside;
  - retained same-work content by file is judged, and another scope's is excluded;
  - the fallback keeps the scope's names and its units.
- **`RecheckCases`, the recheck's blockers:**
  - an unowned change reaching outside the scope keeps its maker, with and without an owned change, under file and
    unit forms, and for retained content in a transformation;
  - unowned content wholly outside the scope still adds no author;
  - a deleted unowned file in the scope keeps its deleter (the before side);
  - with unowned content named, an owned change outside the scope adds no author;
  - a unit the work undeclared keeps its remover, with its file deleted or kept, under both forms;
  - an undeclared unit outside the scope adds no author.
- **`SecondRecheckCases`, the second recheck's blockers:**
  - the remover of a unit whose file an earlier change deleted is an author, under both forms (R1);
  - content the work wrote and then undeclared keeps its producer while its bytes stay, and only its remover counts
    once they are deleted (R2 and the stated reading);
  - a declaration-only move of unowned content keeps its maker, in both target forms (R3);
  - a transformation's own removed declaration keeps its maker (Bt).
- **`MutantCases`, revision 4's first mutant run and the third recheck:**
  - an earlier deleter stays an author when a later change only removes the declaration, under both scope forms,
    with and without an earlier edit by another maker, and adds no author outside the scope (B1);
  - the same in the transformation form, under both scope forms (B1);
  - a transformation removing a declaration whose file an earlier change deleted keeps its maker: no byte moves, so
    only the removed-declaration guard says so;
  - a kept undeclared unit outside the scope adds no producer, under both forms;
  - a transformation undeclaring content its own item wrote keeps that content's producer.
- **`FileByFileCases`, the fifth recheck's B1v:**
  - a unit over two files: an earlier deletion of one file survives a change that removes the declaration and
    deletes the other, under both scope forms;
  - bytes the remover deletes keep only the remover, even when the work wrote them.
- **`ContainmentReading`, at the helper:**
  - a prefix and a nested path, which the ledger schema does not yet admit in a binding (below);
  - no scope and an empty scope;
  - a unit undeclared in the judged state is not judged, as before;
  - unowned content is a piece only when named.

**Discrimination:**
- **At `245f2b51`,** seven of revision 1's sub-cases fail: the file forms, the mixed scope, the uncovered-unit
  case, the composite scope, the prefix and the nested path.
- **At `b6cf8417`,** seven sub-cases fail: the deletions in both forms, two unowned forms, another part's unowned
  content, the unknown maker and the policy fallback (the recheck's count; revision 2 of this record said five).
- **At `5c9376f6`,** seven `RecheckCases` sub-cases fail: the four mixed unowned forms, the retained mixed change,
  and the undeclared unit with its file deleted under both forms. With the file kept, its bytes become unowned, so
  revision 2 already caught those two.
- **At `304d7537`,** five `SecondRecheckCases` sub-cases fail: the transformation-form re-pointing under both
  scopes, the kept bytes under both forms, and the earlier-deleted remover under the file form. Of the
  `MutantCases`, the transformation's kept producer fails there; the other two pass, because they pin guards
  `304d7537` already had against their mutants.
- **At `02dfdbe9`,** five sub-cases fail: B1's four integrated sub-cases and its transformation case. B1's
  outside-the-scope control passes there.
- **At `7cd1d124`,** B1v's two sub-cases fail; the remover-only case passes. The rechecks' probe scripts (`v4.py`,
  `residual.py`, `v5.py`) give identical output there and at revision 6, apart from `v5.py`'s B1v lines and two
  partial-scope lines, all of which now count the deleter.
- **Mutants:** `scratch-c39-2026-11-17/f-s24b/mutants_r6.py`, a source-replacement runner. It inherits the
  environment, a no-op must survive, and a replacement that does not apply is reported, never counted as killed. The
  results are under Evidence.

## Evidence

At revision 6, in the scratch clone (run logs in the untracked `scratch-c39-2026-11-17/f-s24b/`):
- **the GPT-family review of `3edc764b`** (Codex Astra, 2026-11-19, [report](F-S24B-REVIEW-3EDC764B-CODEX.md)):
  PASS for the bounded repair, no new blocker; SC-F1 sound and open, with counterexamples E1-E3 (above) and
  nonblocking corrections N1-N3, applied in this record, the plan and item 137. It reran the focused modules
  (299 tests OK, 2 skipped), the full suite (184 modules OK), the protocol suite, the models, the 34 mutants against
  this module, the earlier discriminators and the earlier reviewers' probes. Its logs are mirrored in
  `scratch-c39-2026-11-17/f-s24b/codex-review-3edc764b/`. Its accounting: six repair revisions, five same-family
  NO-PASS reports; revision 6 had the author's reruns of the reviewers' probes and the mutants instead. Against the
  current test module, `02dfdbe9` fails six sub-cases (the transformation test now also covers the unit-id scope),
  and the rejected uniform rule fails the four catalogue sub-cases and six repair sub-cases; the counts recorded
  under Discrimination belong to the test revisions current then.
- the new module: 36 tests OK; `test_judgment`, `test_gate_lift_l4b`, `test_gate_lift_l4c`, `test_support` and
  `test_phase_e_review` OK;
- the full SSDS suite, file by file: the 184 modules under `orchestrator/tests/ssds/`, none failed
  (`full-repair-r6.txt`); the Core test modules were not run (wording corrected after F-S24c's review, COV1);
- release state coherent; the protocol suite 435 tests OK, 3 skipped; models `seeds: OK`; `git diff --check`
  clean;
- mutants, over the 28 test modules that read judged content (`mutants_r6.py`, `mutants-run-r6.txt`):
  all 34 killed and the no-op survives (`run-r6.sh`); none failed to apply. This module alone kills all 34;
  `no_work_filter` is also killed by `test_judgment` and `test_phase_e_review`.
  - **Revision 6's mutants of the surviving-state rule:** the earlier deletion dropped, the per-unit guard put
    back (B1v's defect), the empty-state guard dropped, files deleted by this change counted, and the scope
    ignored.
  - **Revision 5's run** stopped twice unfinished, at the user's pause and when B1v made it obsolete
    (`mutants-run-r5-part1.txt`, 19 killed). `undeclared_named_only` was re-targeted there: in revision 4 its text
    also matched `_undeclared_kept`, the first occurrence, so it mutated that function; it was killed there all the
    same, and is now killed at its intended site.
  - **Revision 4** (`mutants-run-r4-final.txt`): all 30 killed, and the no-op survived.
  - **Revision 4's first run** (`mutants-run-r4.txt`) left three survivors, each now killed by a `MutantCases` test:
    - `no_own_undeclared`, the transformation's own removed declaration. Revision 3 of this record called it
      equivalent; that was wrong. When the bytes stay, the head-to-merged unowned guard catches the removal, so the
      survivor needs a declaration with no bytes, which only this guard sees.
    - `kept_scope_ignored`, a kept unit's producer counted wherever its bytes lie.
    - `no_own_kept`, a transformation's kept producers dropped.
  - **Earlier runs.** Revision 2's runs left two survivors, the declared-unit filter and the unknown maker.
    Revision 3's run left three; two were killed then, and the third is the first item above.

## Found on the way, not repaired here

- **F-S24c (D4; confirmed statically by the same-family check).**
  - **The defect.** `_binding` reads `item_key` and `write_scope` from the submitting result's own binding.
    Reading R41 says `item_key` is "derived, never read from the record". Admission refuses a binding whose values
    differ from the derived ones only when they are present (`admission/checks.py`, `_authored_differs`).
  - **The consequence.** A result that omits them is admitted. Derivation then judges with no work key, so with no
    same-work enactments, and with no scope, so every changed unit. Omitting the key would drop retained content
    and its authors from `W`, the same consequence as F-S24b. `derivation/briefing.py:206` reads the authored key
    the same way.
  - **The fix and when.** It belongs where the producing context is derived: one owner, read by Admission and by
    derivation, not a second reading in `judgment.py`. It is owed before L10, with a probe through a real item
    obligation first.
- **The binding grammar (Codex's prefix qualification).**
  - `ledger/schema.py` admits a result's `binding.write_scope` and an integrated target's `scope` only as
    unit-grammar names (`list_of(is_unit)`). So a prefix or a nested path is refused there, while a contract's
    write scope may hold them.
  - A task whose contract names such a scope cannot echo it in its binding. Under F-S24c's current reading it
    omits it.
  - This fails closed or widens `W`; it never narrows it.
  - Widening the grammar is an in-place schema-1 change. That needs the stakeholder's confirmation, as SD-187
    confirmed L8e's. It is best decided with F-S24c's repair.
- **`_own_units`** still adds an integrated target's raw `scope` entries to `judged_units`. That fails closed
  through `_about_d1_d2`, as the check found, and is left as it is.

PEM stays cold: this is a first repair of a local defect, with no recurrence. No D1 or D2 authority is read or
changed. The runs are over synthetic fixtures; no scientific result is produced or reviewed.
