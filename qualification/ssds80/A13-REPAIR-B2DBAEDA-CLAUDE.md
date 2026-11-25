# Claude report: Repair 1 of proposed Manual amendment A13 (Codex review of 5087e1e4)

Governing SSDP 7.2.1. Claude-family designer; AI-asserted. Docs only. This repair answers Codex Astra's cross-family
review `review-5087e1e4-codex.md`, which was NO-PASS on B1-B4 and raised no new SERIOUS CHALLENGE.

## Delivery

- **Commit:** `b2dbaedac1d3d557ab82972c82551c96b825765c` on `claude/manual-batch`, above `5087e1e4` and base
  `90098327`.
- **Clone:** `/tmp/claude-1000/-home-samjin-agent-skills-scientific-software-development-system/b40e5782-cd76-4a02-a1d4-96922b498644/scratchpad/manual-batch`.
- **File:** `qualification/ssds80/PROPOSED-MANUAL-BATCH-2026-11-25-DRAFT.md`, the only file changed. Blob
  `1c8ba3f1d123567dfd0148871710e3e4fe92d4fc`.
- **Bundle:** `scratch-l9-2026-11-20/manual-batch/claude-manual-batch-r1.bundle` (`90098327..claude/manual-batch`).
  `git bundle verify` reports it okay; it requires `90098327`.
- `git diff --cached --check` was clean. Nothing was pushed.

## Dispositions (one line each)

- **B1:** catalogue §7.6 gains rule 5, SD-254's actual-earlier-`NATIVE` predicate. `bind(j)` is now defined on rules
  1-3 and 5, so an excluded `jpre` never binds or enters `ACC(s)`, while `jpost` binds and counts. The §5.5 consumer
  is stated (text unchanged). Register ripple: §7.6 row REPLACE, §5.5 row reads amended `bind`, T4 evidence owed.
- **B2:** the §10.3 next-step clause is now part of A13.1 in the Manual and the catalogue, the catalogue with its own
  exact text. SD-244's answering definition is kept, and Q2 is withdrawn.
- **B3:** T2's unit sentence is limited to units §19.1 lets leave `NATIVE`, with the ex-`UNGOVERNED` "no way back"
  stated. No new rule, and SC-L9T1-1 is not decided.
- **B4:** each item, and a new §3.11 table, separates the decided oracle, detailing, built behaviour and executed
  qualification.
  - "7b-iii is already built" is removed.
  - The gate-bound cells need 7b-0 slice 2 after batch 13 is accepted (C75/C76), its Manual and schema treatment, a
    built and qualified source, and the slice-3 receipts.
  - A13 closes text discrepancies, not runtime cells or L10 qualification disclosures, and SD-257 is not extended.
  - The stopped cells are now named as `AdverseStopped`'s three `expectedFailure` methods
    (`test_gate_lift_g2r11_item_level.py` l. 175-185).
  - `test_gate_lift_l9_review_family.py` is read and has no `expectedFailure` left; it holds SD-241's completing
    routes.
- **N1:** the catalogue §10.3 excerpt and anchor now use its exact wording, final comma included.
- **N2:** rule 5 carries the actual-`NATIVE` distinction and keeps the Q6 case explicitly undecided in the operative
  text.
- **N3:** mirrors disposed:
  - catalogue §0.4 B3 is kept under the register's DROP row, because the Manual owns it;
  - catalogue §19.7 (l. 2020) and the §29.7 row (l. 2616) are aligned with A13.6;
  - the catalogue §32.2 fenced-carrier mirror (l. 2783) is aligned with SD-252;
  - the catalogue §15.1 `BLOCKER` row follows Q4;
  - no historical or version-pinned record is edited.
- **N4:** Q8's authority chain is recorded (SD l. 1693-1695, round l. 1594-1602, register l. 389), and the
  revision-10 row-4 summary is synchronized at the next G2 revision.
- **N5:** `REREVIEW` stays reviewer-held, now a recommendation rather than an open question.
- **N6:** the composition obligations for the `REREVIEW` build are listed. The Manual §10.2 wording now separates
  discharging the item-level review from ending `REREVIEW`.
- **N7:** the conditional reading of post-fence "invalid" is stated: a missing acceptance, not a publication-status
  veto, and no override of quarantine, challenges, evidence or gates.
- **"No SERIOUS CHALLENGE" wording:** it now reads "no new SERIOUS CHALLENGE from this draft". The inherited open
  challenges are listed: SC-L9T1-1, SC-F1/SD-222, SC-GP-R1, SC-7BI-S23-PLAN-WRITE-1 (Q10) and SC-G2. Accepting this
  subset does not complete "the later Manual batch".

## Questions as now posed (Codex digest adopted)

- **Q1, A13 or A14:** keep A13 provisionally and assign unique numbers at acceptance.
- **Q2, §10.3:** withdrawn; the clause is a conformance repair inside A13.1. Deferring all of A13.1 remains a separate
  scope choice.
- **Q3, Manual §7.6 clause:** recommended to include, with Q6's boundary kept. The catalogue `bind` correction is
  mandatory whatever is chosen.
- **Q4, the `BLOCKER` wording:** recommended to include, with its catalogue mirror.
- **Q5, the holder:** keep `REREVIEW` reviewer-held, as decided. A universal human holder would be a new question,
  not asked here.
- **Q6, an earlier `LEGACY` prospective frame:** unresolved. The boundary is kept in the operative text, and any
  reachable case goes to the prospective-witness owner.
- **Q7, subject identity:** keep SD-250's two breaks. No domain-change route is authorized.
- **Q8, unchanged revision:** use the unchanged-subject-revision reading, with the whole unchanged tree as a
  sufficient example, and the register summary synchronized.
- **Q9, the SD-120 batch:** keep it separate, with a visible route to its items.

## Required answers

- **"Report your material findings, including from any tools or agents you launched, or state that you have none."**
  The material findings are the review's B1-B4 and N1-N7, each repaired or disposed as above. I agree with all of
  them; none was rejected. In checking them I also found the catalogue §32.2 mirror of the fenced-carrier sentence
  (l. 2783), which neither the review nor the first draft listed; it is now aligned. No agents were launched. No
  scientific finding.
- **"Did your work, including any tools or agents you launched, produce, run or review realized results or prepare
  gate evidence? If so, give your null envelope: what you examined and what material areas you did not."** No. I
  produced, ran and reviewed no realized results and prepared no gate evidence; this is documentary D3 text.
  - Examined: the review, the catalogue (§5.5, §7.6, §10.3, §15.1, §19.7, §29.7, §32.2, §0.4), the register's §5.5,
    §7.6, §15, §29, §32 and DROP rows, the 7b-iii build-status line, the S-27 (d) text, the C57 answer, the plan's
    L9e records, and the two test files' source (read only, not run).
  - Not examined: product code, models, case files, test execution, and any ledger.
- **"Did your work, including any tools or agents you launched, evaluate more than one analysis, pipeline,
  preprocessing, model or parameter variant, including changes made after seeing results, even bug fixes? If so,
  give count and kind, selection criterion and data including held-out reuse, and lineage including delegated or
  resumed work, without double-counting overlapping trials; where earlier history is unavailable, a known lower bound,
  unknown interval and claim limit."** No. No analysis, pipeline, model or parameter variant was evaluated. This
  repair is a revision of my own proposed text in response to a review, in one lineage (`5087e1e4` then `b2dbaeda`).
  Its only after-the-fact edits were three status-wording corrections I made after checking the plan's records
  (removing an unverified "7a built" attribution; citing L9e's revisions 190-191).
