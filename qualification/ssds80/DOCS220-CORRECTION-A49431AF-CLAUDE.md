(Verbatim record, saved by the Claude subagent recording gate-lift plan revision 221: author report: batch 14's Manual and catalogue text reverted and held as proposed amendment A15. Candidate: `claude/round-220` commits `1da087ff` and `a49431af`. Author: Claude family (Anthropic; Opus 5.5 subagent). The body below, trailing blank lines aside, is unchanged from `scratch-l9-2026-11-20/round-220/CLAUDE-RECORD-220-CORRECTION.md`, retained scratch that is not committed; its file names and relative links refer to that folder.)

## Correction done: batch 14's Manual and catalogue text reverted and held as proposed amendment A15

All three steps are done on `claude/round-220` in `/tmp/claude-1000/record-220`; nothing is pushed or integrated. The serial rerun after the last commit is all OK.

**SERIOUS CHALLENGE:** none.

### Commits (author hjin98, Co-Authored-By trailer)
- **`1da087ff`:** your staged reversal, plus the new draft `qualification/ssds80/PROPOSED-MANUAL-BATCH-2026-11-28-DRAFT.md` (blob 20a83d62), in one commit.
  - The Manual and catalogue are back to their `c7df9502` bytes (Manual blob b1dbd18b, catalogue blob bdc2e3b0). I checked that the staged index matched those bytes before committing. A14 and the A13 erratum are untouched.
- **`a49431af`:** the record corrections.
  - `GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md` (blob b4e0c19e): batch 14's front-matter status line, and the decided block's "Applied" bullet, which now says "Text proposed, not applied". It notes SD-273 accepts the rows and not the wording, and that the text was applied at `baf346b3` and reverted at `1da087ff`.
  - `SSDS-8.0-G2-GATE-LIFT-PLAN.md` (blob ddb7aca2): the revision 220 status line, the §9 commit list, the batch 14 bullet ("rows accepted, text not applied", applied in error and reverted, held as A15), and A15/Q28 added to "Still open".
  - `SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md` (blob 12bda925), revision 13: the front matter, the STATUS paragraph, the Sources bullet, the "Effect on older rows" bullets (now under "Once A15 is accepted and applied"), the three table cells that cited `baf346b3`, and the §8 entry. The rows themselves are unchanged.

### The draft (A15)
- **Number:** A15 is provisional. A13's own draft proposed its number at draft time ("This batch is proposed as amendment A13"), A12 stays reserved, and A13 and A14 are accepted.
- **Marking:** PROPOSED, not accepted, not applied, not build authority. Drafted under SD-260's commission and SD-273, which accepts the rows only. It awaits a bounded cross-family check of the wording and the stakeholder's acceptance (Q28), as A13 had.
- **Content:** each text `baf346b3` inserted or changed, verbatim, option B only. That is three Manual items (§1.2, §13.2, §19.5) and five catalogue items (§1.2, §8.3 step 3, §13.2, §19.5 condition 3, §19.5's new final paragraph). For each changed clause it gives the exact old and new text, and every "Old" text occurs exactly once at the base.
- **Lifecycle lines:** the ones I wrote earlier are now its proposed lifecycle lines: `amendment_a15`, with SD and review placeholders, and the STATUS paragraph as written.
- **Marks that differ from batch 14:** the tags read `[SD-260, SD-273]` instead of `[proposed; SD-260]`, and the bold that marked the inserted §8.3 words is dropped. The draft states both.

### Tests
Run serially, one job, after `a49431af`; load was about 4.0-4.2.
- All 19 record-reading modules passed; `tests.ssds.test_step5_review` skipped 4.
- `test_fitness` passed.
- `run_models.py --seeds` passed: every S5 module had 0 misses and 0 unreproduced readings, and seeds were OK.
- `git diff --check 7209d753 HEAD` is clean, and the YAML front matter parses in all four files with front matter.

### Answers
1. **Material findings** (I launched no agents):
   - The authority point I raised earlier, which you confirmed, is now corrected.
   - G2 revision 13's rows still state the mechanism; their catalogue text is pending until A15 is accepted.
   - Still outstanding from earlier: the A13 draft's header still calls revision 12 "proposed", which I left as out of scope.
2. **Realized results or gate evidence:** no. This was documentation only, and the test runs are repository conformance checks, so no null envelope is owed.
3. **Variants:** one. The reverted text was transcribed once into the draft by script from `baf346b3` against `c7df9502`; I compared no alternatives.
