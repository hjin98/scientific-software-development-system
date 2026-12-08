<!-- Verbatim record, saved by Claude for plan revision 239, from scratch-l9-2026-11-20/A21-REV5-RECHECK-CLAUDE.md (trailing whitespace stripped). -->
# Same-family recheck of A21 draft revision 5 (`ceb291e5`)

**PASS, with notes.** CB1 and CB2 are repaired, and so are the seven notes of my revision-4 check. No SERIOUS
CHALLENGE, and no new blocker. Two notes below concern C2-10's isolation wording, which partly comes from my own CB1
repair text, and should be fixed when convenient. One further note is minor.

Checker: Claude (Opus 5.5), Claude-family AI, independent same-family checker, governing SSDP 7.2.1. This is a
bounded recheck: `ceb291e5` (draft revision 5, `claude/a21-draft`) fetched into my clone `/tmp/claude-1000/a21-check4`
and diffed against `f30e2381`. Only the draft changed (+71/-34). `git diff --check` is clean. The owner blobs are
unchanged: Manual `1741c8a5`, catalogue `1ef3aa4b`.

## Repairs

- **CB1: repaired.**
  - §2 R-6 now says that in its own frame and once its enactment integrates, the acceptance acts. The fallback is off,
    by the acting test where the acceptance is in `ACC(s)` and otherwise by (c), and the value is ordinary validity.
  - R10's After column says the same.
  - C2-10 asserts that `j₀` is absent and that the value equals ordinary validity (`T` in the natural configuration).
  - *Modules to run* now says "keeps its value".

  These match my probe: `Recut` enacted state, `valid(s1) = T`. They no longer contradict N1 or the catalogue's
  join paragraph. The isolation sentence still has a flaw (note R1).
- **CB2: repaired.**
  - R18 now uses a cutover frame of `s`, with an `ADMITTED` passing acceptance from `s`'s pre-cutover tenure.
  - C2-10's new-tenure cell is mandatory, on schema-2 `/4`. It asserts the shape before checking `P`:
    `prospective_tenure`, a frame `State.tenure` at or below the acceptance's position, that the acceptance acts, and
    that (a), (b) and (d) hold.
  - M-ordinal's "if constructible" is gone.
  - §8 now leaves open only (a) and (b) inside a cutover frame, and whether a schema-2 `Recut`-style composition
    exists.

  This is the route my probe exercised.
- **Notes 1-7: applied.**
  - **Note 1:** R-6 has the bullet on old-tenure adverse acceptances, and S-46 carries the sentence.
  - **Note 2:** R10a is now restricted to the admitted state, its own frame and its own integration, and names the
    new-tenure exception.
  - **Note 3:** C2-10's adverse cell is on another triple, and the cell asserts the triples differ.
  - **Note 5:** the catalogue term and R-6 name the prospective-tenure classification (promotion, restoration,
    cutover, `NATIVE` unit-cutover destination). R-6 notes `None` for promotion and restoration.
  - **Note 6:** *Modules to run* marks the schema-1 modules.
  - **Note 4 (X7):** the `schema: 2` stamp is recorded.
  - **§8:** updated.
- **Term (3)(c) is unchanged in substance.** The catalogue wording only adds the classification, so my revision-4
  findings on SD-308, monotonicity and A11 carry over.

## Notes

- **R1. C2-10's "isolate (c)" options: the gate-missing option does not isolate (c).** (This was my error in the CB1
  repair text, carried into revision 5.)
  - With a missing gate, the acceptance is still in `ACC(s)` and acts. So `j₀` is off by the acting test whatever (c)
    says. The cell shows the ordinary value `F`, but a mutant of (c)'s passing branch survives it.
  - No listed mutant depends on this cell. C2-9/R9 kills (c)'s passing-acting branch, and the pending and abandoned
    states kill M-literal.
  - *Repair:* keep the gate-missing case as an "ordinary value `F`" check only, and drop "to isolate (c)" from it.
- **R2. "A passing acceptance of `s` that acts but is not in `ACC(s)` (for example on another triple)" works only in
  the enacted state.**
  - *Enacted state:* an `ADMITTED` passing acceptance on an older triple, admitted in the new tenure, is R9's shape.
  - *Own (cutover) frame:* a frame acceptance must name the current triple of its frame. Otherwise Admission refuses
    it `AUTH_TARGET_NOT_CURRENT` (`authorize._acceptance_target`). An `ADMITTED` one on another triple meets no `ten`
    there; that is R18.
  - So in the own frame, (c) is isolated only by an own-enactment passing acceptance excluded from `ACC` for another
    reason, such as an actor not qualified for acceptance, if Admission admits it. Otherwise the own-frame state is
    covered by the acting test, and (c) by C2-9.
  - *Repair:* say this, or restrict the "another triple" example to the enacted state.
- **R3. "Fails closed" for other signature changes is asserted, not shown (minor).**
  - R-6's "A frame that changes `s`'s signature in any other way keeps the admitted `τ(s)`, which fails closed
    against the state after its integration" holds for records of the old tenure.
  - It is not established for an own-enactment frame acceptance admitted before an intervening signature change of
    `s`. Such a record could bind at `k` after integration but count by position in the frame. That is `ACC`'s own
    inherited reading, it is exotic, and I did not examine it.
  - *Repair:* consider "keeps `ACC`'s admitted-`τ` reading (fail-closed for old-tenure records)".

## What I ran

- `git fetch` and `checkout` of `ceb291e5` in my clone.
- `git diff` and `git diff --check` against `f30e2381`, and the owner blob identities.
- A static re-read of the changed sections against the owners I had already read: `authorize._acceptance_target`
  (re-checked), `support.counts_for_tenure`, `structural.tenure_starts`, and `judgment.stands_adverse`.
- No probes this round (none was cheap and decisive). Nothing was committed, `~/.ssds` was not touched, and the clone
  is clean.

## What I did not examine

- Anything outside the revision 4 → 5 diff beyond what my revision-4 check covered.
- A21 is not built, no mutants were run, and the pin modules were not run.
- (a) and (b) end to end in a cutover frame.
- Whether a schema-2 `Recut`-style composition exists.
- Whether an unqualified actor's own-frame `ACCEPTANCE` is admissible.
- R3's exotic shape.
- A20 and S-45.

## Required answers

1. **Material findings.** Revision 5 repairs CB1, CB2 and notes 1-7. PASS with notes R1-R3; R1 corrects my own
   revision-4 repair suggestion. No tools or agents were launched other than git and file reads.
2. **Realized results and gate evidence.** None this round. No probes were run, and no gate evidence was prepared.
   This recheck relies on my revision-4 probe results (that report's null envelope applies). Nothing new was produced
   or reviewed beyond the draft text.
3. **Variants.** One candidate (`ceb291e5`) was compared with its predecessor (`f30e2381`). No alternative
   implementations or post-result fixes were made by me. Lineage: `f30e2381` → `ceb291e5`, answering
   `A21-REV4-CHECK-CLAUDE.md`.
