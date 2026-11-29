(Verbatim record, saved by the Claude subagent recording gate-lift plan revision 221: author report: gate-lift plan revision 220 recorded (item 146, A14 and the A13 erratum applied, batch 14 decided, G2 workplan revision 13 proposed). Candidate: `claude/round-220` commits `3f9fb46d` to `b10202b0` above `7209d753` (batch 14's text, applied at `baf346b3`, was later reverted; see the correction). Author: Claude family (Anthropic; Opus 5.5 subagent). The body below, trailing blank lines aside, is unchanged from `scratch-l9-2026-11-20/round-220/CLAUDE-RECORD-220.md`, retained scratch that is not committed; its file names and relative links refer to that folder.)

## Round 220 record: Q22-Q27 answers recorded and the accepted documents applied

All of the handoff is done on `claude/round-220` in `/tmp/claude-1000/record-220`, above `7209d753`. Nothing is pushed or integrated, and the main repository, `PROTOCOL-RELEASE-STATE.yaml`, `~/.ssds`, code, tests and models are untouched. All 19 record-reading modules, `test_fitness` and `run_models.py` pass.

**SERIOUS CHALLENGE:** none. There is one authority point you should know about (finding 1 below): it is not a contradiction, but the Manual lines from batch 14 rest on a chain of decisions rather than one explicit acceptance.

### Commits (author hjin98, Co-Authored-By trailer)
- `3f9fb46d`: stakeholder record item 146, SD-270 to SD-275.
- `038ec5d7`: A14 applied to the Manual and the catalogue.
- `c7df9502`: the A13 erratum, the Manual's A13 STATUS line, and G2 revision 12 row 1.
- `baf346b3`: Stage S batch 14 marked decided; its Manual and catalogue text applied.
- `4902d2b5` and `6a65c62e`: G2 workplan revision 13, proposed.
- `18b5db1c` and `b10202b0`: gate-lift plan revision 220.

### Files changed (blob before -> after)
All under `/tmp/claude-1000/record-220/`:
- `orchestrator/docs/ssds-8.0-architecture.md`: 812d4033 -> 200d0ed9
- `orchestrator/docs/ssds-8.0-mechanism-catalogue.md`: 7646e1f1 -> 44be64cf
- `workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md`: a9bb3d21 -> b1ba5ec8
- `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md`: 0b0cf8a6 -> e345c0cd
- `qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md`: 2bb35acb -> 8bc3a898
- `qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md`: 888255f7 -> 7948967f
- `qualification/ssds80/PROPOSED-MISSING-RECORDS-AMENDMENT-DRAFT.md`: 56f1d87c -> 00d32e08

The Manual's bytes inside the shadow ledger's declared scope change, as they did for A13. No headings were added, and `git diff --check 7209d753 HEAD` is clean.

### What was applied, source and target
1. **Item 146.** Written in item 145's form, after item 145. The window-2 result is kept out of SD-270 and recorded only in revision 220. I did not extend the "Not covered" paragraph, because it stops at item 119 and never listed 144 or 145.

2. **A14 (SD-272).**
   - **Source:** the draft at `f59e644a` (blob 66e27444). Its applied sections are identical at `7209d753`; I checked that.
   - **Manual:** §13.5 gets `missing_records` in the vocabulary plus the amendment text; §13.6 gets the companion sentence; §16.6 gets the item-1 clause and the first two Rules sentences replaced.
   - **Catalogue:** §13.5 gets the exception appended to the opening paragraph, the row, the grammar, its three rules paragraphs, the gate population, the witnesses and witness kinds, and the human-route content contract. §16.6 gets the same item-1 and Rules texts, with the missing-class term after Rules.
   - **Scope reading:** I read SD-272's parenthesis "(Manual §13.6, catalogue §16.6, the catalogue §13.5 exception)" as the companion places in addition to the main §13.5 and §16.6 texts. Applying only the companions would have left them pointing at text that isn't there.
   - **Check:** a script confirmed all 76 inserted pieces against `f59e644a`, ignoring line wrapping.
   - **Deviations, lifecycle and placement only:**
     - "proposed A14" now reads "Amendment A14".
     - The content contract sits at the end of catalogue §13.5, under a bold lead, and says "the grammar above" instead of "the grammar in the following catalogue section".
     - The gate population is a bold-led paragraph rather than a heading.
     - The item-1 replacement absorbs the old clause's closing period.
     - Following the Codex review, the missing-class term is not duplicated in the Manual, and catalogue §13.6 gets no mirror.
   - **Lifecycle:** I added an `amendment_a14` front-matter line, an `amendments_accepted` entry and an A14 STATUS paragraph, in A13's form; the draft has no lifecycle-lines section of its own.
   - **Draft header:** marked ACCEPTED and APPLIED, keeping the original text after "Originally:". Its "Not settled" item 1 records SD-272's conservative reading; item 2 records where the texts were placed.

3. **A13 erratum (SD-271).** No erratum form existed, so I added a dated one-sentence note beside the last sentence of catalogue §7.6 rule 5:
   - the earlier-`LEGACY` case is decided, allowed (SD-266);
   - the `UNGOVERNED` case and the sentence itself stay as written.

   G2 revision 12 row 1 said "The accepted text is unchanged; its narrowing goes through the Manual's amendment route". I corrected only that clause.

4. **Manual A13 STATUS line.** Now reads "accepted on blob 720efe58 at 548acac5 (gate-lift plan revision 219)". The catalogue has no such line.

5. **Batch 14 (SD-273).**
   - **Source:** the round as at `52d062f8`, identical at HEAD.
   - **Manual:** a new §1.2 paragraph, the §13.2 parenthetical, and the unit-cutover sentence after §19.5's unit-cutover block.
   - **Catalogue:** a §1.2 paragraph, the words added to §8.3 step 3, the §13.2 parenthetical, the option-B clause appended to condition 3, and the unit-cutover sentence. Catalogue §19.5 has no unit-cutover paragraph, so that sentence goes at the end of §19.5.
   - **Not applied:** the A, C and D wordings.
   - **Deviations:** `[proposed; SD-260]` now reads `[SD-260, SD-273]`, and I dropped the bold that marked the inserted §8.3 words.
   - **Manual lifecycle:** a `stage_s_batch_14` line and a STATUS paragraph, with no amendment number.
   - **Round file:** a "Decided 2026-11-28" block in batch 11's form (C77 = B, rows S-39 to S-41 accepted), an updated heading and status, the front-matter status lines for batch 14 and batch 13, and batch 13's status now records A14's acceptance.
   - **G2 workplan revision 13, proposed,** in revision 12's proposed form (front matter, STATUS, §4.2 block, §8 entry). It has three rows: S-39's E(Y) as one shared predicate, C77's condition 3 under option B, and S-41's refusal. It is flagged for its checks on three points: row 2's holder-class default, the disclosed limitation of placing this on `/4`, and the plan-gate limit.
   - **T29-T43:** left as stated.

6. **Plan revision 220.**
   - Status line in revision 219's style.
   - The §4.11 7b-i cell now reads "PLAN cutover: 7b-i-R13 after batch 14…".
   - The 7b-ii cell now notes that a unit's entry into a native plan is refused (SD-260).
   - The §9 entry covers:
     - the Q7c integration;
     - SD-270 to SD-275;
     - each application above;
     - the L10 plan-cutover change and the Codex bundle disclosed as non-qualifying;
     - the window-2 result as the handoff states it;
     - end 9 and 7b-i-R13 commissioned on their own branches;
     - L10 disclosures owed for SD-264, SD-267, the SD-268 residual and SD-275;
     - still open: the revision-12 relabels (`round-218/run_models_relabelled.txt`), A14's S-38 register rows (so SC-GP-R1 stays open), revision 13's checks, window 3, and SC-7BI-S23-PLAN-WRITE-1.

### Not applied
Nothing was refused. Two items are outside this handoff and still owed: A14's register rows (S-38's deltas, under the register's §5.6), and the model case relabels for batches 13 and 14.

### Tests
Load was 2.7-4.1, with one job at a time, run serially after the last commit. All 19 record-reading modules passed; `tests.ssds.test_step5_review` skipped 4. `run_models.py --seeds` passed, with `cases_gl_missing_records` at 140 and `plan_cutover_gl` at 64, both all still `proposed`. `tests/test_protocol_80_orchestrator_consolidation.py` also passed (5 tests). YAML front matter parses in the Manual, the register and the plan. Logs are in `/tmp/claude-1000/tests220/`.

### Answers
1. **Material findings** (I launched no agents):
   - **Batch 14's Manual lines.** The batch labelled them "for the later Manual batch, not applied". Q25 and SD-273 accept "rows S-39 to S-41" and don't name the Manual text. I applied them on this handoff's instruction, on SD-260's commission ("then a Manual §1.2/§13.2 line"), and on the Codex recheck passing the batch. That review assessed S-39's predicate, not the wording of those lines. You may want to confirm this is what the stakeholder intended.
   - **Holder class.** Option B's holder-class default (HUMAN, else REVIEWER) is not named by SD-273. I carried it in revision 13 as a proposed default and flagged it.
   - **A13 draft header.** `PROPOSED-MANUAL-BATCH-2026-11-25-DRAFT.md` still calls revision 12 "proposed, for its bounded cross-family check". I left it because it is outside scope.
   - **Older stale lines.** The plan's `governing_architecture` front matter still says "A1-A11", and the 7b-ii row still says "not built". Both are older and left alone.
2. **Realized results or gate evidence:** no. This was documentation only. I ran repository record tests and design-model harnesses as conformance checks, which are not scientific results, so no null envelope is owed. I restated the window-2 boundary result from the handoff without re-verifying it.
3. **Variants:** one. Each accepted text was applied once, with script checks against its source. For batch 14, C77's A, C and D wordings were dropped as SD-273 directs; I compared no alternatives.
