(Verbatim record, saved by the Claude subagent recording gate-lift plan revision 221: independent same-family check of the round-220 documents. Candidate: `a49431af` PASS with notes N1-N8 (its N1 and N3 answered at `d6af2586`). Author: Claude family (Anthropic; Opus 5.5 subagent). The body below, trailing blank lines aside, is unchanged from `scratch-l9-2026-11-20/round-220/check-docs-220-claude.md`, retained scratch that is not committed; its file names and relative links refer to that folder.)

Independent check of the round-220 documents (Claude subagent, software-documentation, SSDP 7.2.1)

Clone: /tmp/claude-1000/chk-docs-220, branch claude/round-220, head a49431af, base 7209d753. I only read and ran tests. Nothing was edited or committed, and ~/.ssds is untouched (its mtime is still 2026-10-19).

**SERIOUS CHALLENGE:** none.

**Blockers:** none.

**Verdict: PASS**, with the notes below. None of them changes meaning.

## Notes, by risk

**N1. Item 146, SD-274 (Q26) adds words that are not in the questions file's recommendation.**
- The added clauses are "end 9 ... is built under that reach, with the P2a reach test" and "the narrower reading B remains a possible later decision". Q26's recommendation A says neither.
- The P2a test is not new: integration design revision 17 already owed it with end 9 (at base, `SSDS-8.0-G2-INTEGRATION-DESIGN.md` around line 1858). The "B remains possible" clause is harmless, but it is agent wording inside a stakeholder decision.
- In the same way, SD-273 turns Q25's "lets the 7b-i repair ... be built on ssds-rules/4" into "is built on ssds-rules/4".
- I cannot see the in-session recommendation text, so I cannot rule out that these words were in it. The coordinator should confirm against what Claude said in the session. If they were not, move these clauses out of the SD texts (for example into revision 220's entry).
- There are no misquotes. Both quoted phrases ("Give me the recommendation to this", "Accept all six") and the Q7c "Yes, integrate" are recorded. The window-2 result is correctly kept out of SD-270. SD-271, SD-272 (with the conservative human-route reading) and SD-275 match their recommendations.

**N2. SD-272's parenthesis looks like a complete list but is not.** It reads "applied as its lifecycle lines state (Manual §13.6, catalogue §16.6, the catalogue §13.5 exception)".
- A14's own lifecycle line says "accept and apply this Manual amendment as A14 with its companion texts". That covers the main Manual §13.5 and §16.6 texts and the catalogue §13.5 row, grammar, rules, gate population and witnesses.
- So applying the main texts beyond the parenthesis does match A14's lifecycle text (your question 1).
- The parenthesis repeats Q24's wording, so it is not a misquote. It just undercounts.

**N3. A14 application (`038ec5d7`): every quoted Manual text is present exactly once, word for word up to wrapping.** I checked this with a script that splits each draft paragraph into sentences. The catalogue texts are present too. The listed deviations are presentation only:
- "proposed A14" now reads "Amendment A14";
- the content contract got a new heading and was moved after the grammar, and the gate-population heading became a bold-led paragraph;
- the missing-class term is not duplicated in the Manual. A14 left that to the review. The Codex review of `e483526d` allowed it, and Manual line 132 makes the catalogue non-authoritative mechanism, so no meaning is lost.

Three small leftovers the author did not report:
- (a) One sentence was not applied and is not listed among the deviations: "Concrete digest/target encodings reuse existing schema primitives; the model uses symbolic ids, not production encodings." In the draft it sits in the instruction line before the grammar. Its first half is already covered by "using existing target primitives". The revision-220 claim that "a script confirmed every inserted text" passes over it.
- (b) After the move, the content contract still says "(`ResolutionRef` below)" and "GapRef ... defined below", but both now come above it. GapRef is still never defined by that name (the draft's own looseness).
- (c) The text was kept verbatim, so the now-accepted catalogue still says "These are proposed retained-content contracts", "this narrowly proposed additional disposition effect" and "this draft does not claim it already works".
- Also, the draft's note on "Not settled" item 2 says the Codex review "found neither duplication needed". The review actually said "need not be duplicated ... if its normative prose remains equivalent", which is conditional.

Otherwise the commit changes only the stated parts:
- the front matter (`amendment_a14` and the `amendments_accepted` entry);
- the A14 STATUS paragraph, which states the conservative reading ("policy authorizes both") without widening it;
- Manual §13.5, §13.6 and §16.6, and catalogue §13.5 and §16.6;
- the draft's header and "Not settled" items 1 and 2.

Other confirmations:
- The proposal blob `66e27444` is the draft as at `f59e644a`, and the Manual blob `812d4033` matches the base.
- Manual §16.6 and catalogue §16.6 now differ only by the missing-class term block.

**N4. A13 erratum (`c7df9502`).**
- It is one dated italic sentence beside the end of catalogue §7.6 rule 5. It narrows only the earlier-`LEGACY` case, cites SD-266 and SD-271, and keeps the `UNGOVERNED` case as written. The Manual has no such sentence.
- G2 revision 12's row 1 changes only the clause that became false ("The accepted text is unchanged" becomes "was unchanged at this revision; SD-271 has since narrowed it ...").
- That edit sits inside an already-accepted revision (blob `720efe58`). It cites revision 220, but revision 13's entry does not mention it. This is acceptable as an erratum note; just be aware of it.
- The Manual's A13 STATUS line now reads "accepted on blob 720efe58 at 548acac5". I confirmed that blob at that commit. The catalogue has no A13 STATUS line.

**N5. Batch 14 and A15.**
- The Manual and catalogue at HEAD are byte-identical to `c7df9502`, the pre-batch-14 state (`b1dbd18b` and `bdc2e3b0`).
- The round's decided block says rows S-39 to S-41 are accepted, C77 = B, and the text is held as proposed A15, not applied. The rest of batch 14 is unchanged apart from its status paragraph.
- The new draft `PROPOSED-MANUAL-BATCH-2026-11-28-DRAFT.md` carries batch 14's option-B and option-independent texts verbatim, up to the two disclosed marks (the tag reads `[SD-260, SD-273]` instead of `[proposed; SD-260]`, and the bold in step 3 is dropped). Every "Old" anchor occurs exactly once at base. The file is marked "PROPOSED, not accepted, not applied, and not build authority".
- Two minor points: its front-matter lifecycle line is restated as `amendment_a15` rather than the `stage_s_batch_14` line `baf346b3` wrote, so "holds exactly what that commit inserted" is slightly loose. Its STATUS template still opens "STAGE S BATCH 14 TEXT: ACCEPTED (SD-273 ...)", though the draft says that line is to be restated.
- The round's "7b-i-R13 ... is built on `ssds-rules/4` on its own branch" uses an ambiguous tense. Revision 220 says "Neither is built here".

**N6. G2 workplan revision 13, proposed.**
- It states S-39 (`E(Y)`, the one shared predicate, readers, what it waives, negatives and positives), C77 option B and S-41 faithfully against batch 14 as repaired at `52d062f8`.
- It claims no acceptance anywhere: front matter, STATUS paragraph, rows block and §8 entry. Its rows "bind on the text a bounded GPT-family check of this application passes".
- It flags option B's holder-class default (HUMAN, else REVIEWER) as proposed, noting that SD-273 named none.
- "Effect on older rows" and "Evidence" are written as proposed readings, and no model case is relabelled.

**N7. Plan revision 220.**
- The status line, the §4.11 7b-i and 7b-ii cells, and the §9 entry are true of the commits.
- The L10 PLAN-disclosure change is recorded only in the §9 entry. That is consistent with the plan's practice, since there is no separate L10 ledger.
- The "Still open" list is complete: Q28; A15; revision 13's checks; window 3; the end 9 and R13 builds (commissioned, not built); the revision-12 relabels; A14's S-38 register rows (SC-GP-R1 stays open); and L10 disclosures for SD-264, SD-267, the SD-268 residual and SD-275.
- The window-2 facts match the retained evidence summary: 247 files, 0 failed; compare CHANGED, exit 1; 6691 `objects/... changed` lines. I did not verify the ctime-only claim myself.

**N8. Hygiene.**
- `git diff --check 7209d753 HEAD` is clean.
- Front matter parses (YAML) in every changed file that has it. The two draft files have no front matter.
- No private data in the added lines. The only paths are `/tmp/claude-1000/wt-l*` worktree names and scratch evidence routes.

## What I ran
- The 19 record-reading modules, one at a time from `orchestrator/`: all exit 0. That is 700 tests, all OK, with 4 skips in `test_step5_review`. `test_fitness` is one of the 19: 35 tests, OK.
- `qualification/ssds80/models/run_models.py`: exit 0, OK. `cases_gl_missing_records` 140 cases and `plan_cutover_gl` 64 cases, all still proposed, 0 misses.
- Comparison scripts in `$TMPDIR/chk/` (`cmp.py` and `b14.py`), plus blob and ancestry checks.

## Not examined
- The in-session recommendation text.
- The models' internal case content.
- Window 2's ctime claim beyond the evidence summary.
- `PROPOSED-MISSING-RECORDS-AMENDMENT-DRAFT.md` beyond its header and the A14 texts.
- The full suite.

## Answers
1. **Material findings:** none blocking. N1 to N7 are non-blocking documentation findings. N1 (agent wording in SD-274, and SD-273's "is built") is the one most worth correcting before integration if the session text does not contain those words. I launched no agents.
2. **Realized results or gate evidence:** none produced or reviewed. The model runs and tests are document and record regression checks. Nothing scientific is involved and no null envelope is owed.
3. **More than one variant:** no. I checked one candidate (a49431af) against one source each: the A14 draft at `f59e644a`, and batch 14 at `52d062f8`.
