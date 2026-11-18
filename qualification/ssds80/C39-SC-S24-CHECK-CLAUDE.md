# Same-family check of SC-S24 (C39's Stage S round)

**Verdict: the challenge is sound with corrections.** Governing SSDP 7.2.1. A Claude subagent (Anthropic family) did
this read-only adversarial check on 2026-11-17, at repository commit `af5a2c42`. It checked the draft of
[batch 9](GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md#batch-9-an-integrations-uncovered-paths-c39-s-24-raised-2026-11-17),
and the author applied its corrections before committing. This is AI-asserted review evidence, not stakeholder
acceptance, and not a cross-family check.

## Findings

1. **The quotes and locators hold.** All five blob ids match `git rev-parse af5a2c42:<path>`.
2. **Material correction: review of unowned content is conditional.**
   - Manual §13.3 requires a `REVIEW` for `IMPLEMENT` or `REPAIR` only when D4 units change, and `UNCLASSIFIED` has
     no layer.
   - §5.10 (b) judges "every unit inside its target's scope that the work has changed".
   - `derivation/judgment.py` builds `W` from `work & scope`, the set of scope entries, so `ssds.unclassified` falls
     out under a write scope that names paths.
   - The draft's "the work's review judges it" therefore overstated the case, and option B's cost was understated.
   - The checker read this statically and did not probe it. Point (c) may be a wider `W` defect.

   **Applied:** the gap paragraph, the corrected cost, and the routed findings F-S24a and F-S24b.
3. **Correction: "the only text" was false.** Phase G §6 ("An `ADMISSION` entry is not an intake object until the
   gate lift (GR14)") and its package table ("per foreign or unclassified change") also bear on it. Neither cites
   owner text. **Applied** in point 6.
4. **Support for B that the draft did not cite:**
   - §18's title;
   - the catalogue's minimum basis for a disposition, `identity` on the absorption entry;
   - §19.1's "derive only intake classification for uncovered paths";
   - GR14's Case C;
   - SD-120's routing of GR2.

   **Applied** in point 4, except SD-120, which routes GR2 to a clarification batch and does not accept it.
5. **The strongest text for A:**
   - In "an uncovered or foreign observed change", reading B makes "uncovered" redundant.
   - "Observed change" is undefined.
   - A pre-A9 origin explains the word.

   **Applied** as its own paragraph.
6. **An omitted case:** a structure change that leaves existing bytes unowned. Neither option covers it. **Applied.**
7. **Option B is consistent with what is built and accepted.** The draft's "what changes" list was incomplete.
   **Applied** in summary form; the list is to be made exact when the answer is applied.
8. **A third option was not considered:** B plus a non-intake prompt, or a rule that such an item must carry a review.
   **Applied** as "Not offered", routed with F-S24a.

## Scope

**Searched:**
- the Manual, the catalogue, the register, the Phase G and gate-lift plans and the stakeholder record, for
  "uncovered", "unclassified", "intake object", "not produced by", "observed change" and the entry forms;
- the Manual: §1.4, §1.8, §5.10 (a)-(b), §8.3, §8.6, §13.1, §13.3, §14.3, §18 and §19.1;
- the code: `writescope.py`, `judgment.py`, `state.py` and `s3.py`.

**Not read in full:** §16.5 and §31.

**Not checked:** whether the code enforces §18.5.

**Not run:** no tests and no probes.

**Answers to the delegation questions:**
- **Material findings:** 2, 5 and 6.
- **Realized results:** none produced, run or reviewed, and no gate evidence prepared.
- **Variants:** none evaluated.
