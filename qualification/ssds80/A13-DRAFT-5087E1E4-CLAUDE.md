# Claude report: proposed Manual amendment A13 (the later Manual amendment batch)

Governing SSDP 7.2.1. Claude-family designer (AI-asserted; no independent Review claimed). Docs only.

## Delivery

- **Commit:** `5087e1e4311c584f7302f803fff9f139fa83b841` on `claude/manual-batch`. The base is `90098327` (plan
  revision 211 plus the rebound 7b-iii/7b-iv drafts), in a private clone at
  `/tmp/claude-1000/-home-samjin-agent-skills-scientific-software-development-system/b40e5782-cd76-4a02-a1d4-96922b498644/scratchpad/manual-batch`.
- **File:** `qualification/ssds80/PROPOSED-MANUAL-BATCH-2026-11-25-DRAFT.md`, the only file changed (585 lines). Blob
  `be52dd9dee5e26dcb92d7bada8d4956a16b03960`.
- **Bundle:** `scratch-l9-2026-11-20/manual-batch/claude-manual-batch.bundle` (`90098327..claude/manual-batch`).
  `git bundle verify` reports it okay; it requires `90098327`.
- `git diff --cached --check` was clean.

## Name and why

**A13**, content name "the later Manual amendment batch".
- A1-A11 are accepted.
- A12 is reserved for SD-161/C13 (a), adoption at integration. It is owed, not drafted and not accepted, and two
  records already say it is not reused (Stage S round, line 3196; the SD-255 draft).
- No Manual amendment uses A13.
- Caveat (Q1): SD-255's missing-records amendment is unnumbered on purpose. If numbers follow acceptance order and it
  is accepted first, this batch becomes A14.

## Items (one line each)

- **A13.1 (SD-243 + W-SX1).**
  - Manual §10.2 gains `REREVIEW(target, lost)` (holder: reviewer), and catalogue §10.2 gains a kinds-table row after
    `REVALIDATE`.
  - W-SX1 rewords Manual §10.3's "discharges it (§10.4)" to "as §10.4 states".
  - Optional (Q2): a §10.3 next-step clause in the Manual and the catalogue.
  - Unblocks register revision-11 row 2 (b) and its build: P8, the part-naming member, the human adverse member, and
    `c66b_table` plus the post-amendment aggregate case.
- **A13.2 (SD-252).** Manual §19.5's and §32.2's unconditional post-fence invalidity sentences are replaced. Validity
  follows the ordinary rules, an unchanged subject stays valid, and a changed subject gets three ways out, the
  accepted third one included. 7b-iv's T12, T24 and the legs of T9, T10 and T17 then have owner text matching their
  oracle.
- **A13.3 (SD-253).** Catalogue §19.5's fenced-carrier sentence is rewritten together with SD-252. Re-application
  uses ordinary admissibility. D1/D2 need fresh run-bound records for the new run; a D3/D4 record on the exact
  restored triple in the same tenure counts. The new-enactment requirement is kept. Covers 7b-iv's T14 and T15.
- **A13.4 (SD-254).** Catalogue §7.6 rule 4 gains the earlier-tenure frame-acceptance exclusion. Optional (Q3): a
  matching Manual §7.6 clause. Aligns 7b-iv's R2 and T4.
- **A13.5 (SD-250).** Proposed replacement text for register revision-10 row 1: the continuous `NATIVE` stay with its
  two breaks. It also carries SD-251's bar, because that row's text is pending. §31.1's G4 needs nothing. §19.7 is
  worded with SD-250 inside W1.
- **A13.6 (W1, SD-228).** The per-subject pre-cutover baseline goes into Manual §0.4 B3, §19.7 and the §29.7 row.
  The signer attests the release state, and Admission reads none.
- **A13.7 (W2, SD-230).** Catalogue §19.5 replaces "the cutover gate" with `s`'s ordinary gates, and condition 6
  becomes the signed record.
- **A13.8 (W3, SD-232).** Condition 2 is reworded in the Manual and the catalogue: (a)-(d), with (d) read as an
  unchanged revision (Q8). This makes SD-232 (d) D3 text, as W3 routed.
- **A13.9 (T2).** A new §32.2 disclosure: a subject with no enacted cutover, a genesis-`NATIVE` one included, has no
  version rollback. Whether that should change stays with SC-L9T1-1.
- **A13.10 (SD-233, optional, Q4).** Manual §15.1: a `BLOCKER` blocks whatever its blocking flag, which is inert on
  it.
- **Pending, not drafted (§4 of the file):**
  - SC-L9T1-1 (SD-226), an open SERIOUS CHALLENGE (owner: the Manual's §19.1, §19.5, §19.7, §31.1 and §32.2);
  - SD-222, a question (§13.3);
  - SD-223, SC-F1 (§5.10 (b), §1.8);
  - the Phase F plan's §1.5 candidate clarification, whose routing is unverified.
- **Referenced only:** SD-255 (its own draft), A12, the SD-120 clarification batch with SD-240, and SD-162.
- **§5 of the file:** proposed register-row texts for the next G2 workplan revision. They cover revision-10 row 1,
  the §7.6 row, the §19 row, and the binding of revision-11 row 2 (b).

## SERIOUS CHALLENGE and questions

**No SERIOUS CHALLENGE.** Each item applies a recorded decision. SD-254's extra restriction beyond rule 4 is
recorded as such by SD-254 itself.

Questions; none blocks the Review:
- **Q1:** the number (A13 or A14).
- **Q2:** the optional §10.3 next-step clause. Without it, §10.3's "the next step is ..." list reads as complete and
  becomes false once `REREVIEW` exists.
- **Q3:** the optional Manual §7.6 clause for SD-254.
- **Q4:** the optional SD-233 wording.
- **Q5:** `REREVIEW`'s decided holder is "a reviewer", while a human's lost passing answer is revalidated by a human.
  The asymmetry is noted, not changed.
- **Q6:** SD-254's undecided RQ-3 case stays with the prospective-witness owner.
- **Q7:** SD-250's "subject identity" reading (RQ-1).
- **Q8:** SD-232 (d), "unchanged tree" against "unchanged revision".
- **Q9:** keep the SD-120 clarification batch separate.

## What I did not do

- I edited none of these: the Manual, the catalogue, the register, plans, drafts, code, models, tests, PEM or release
  state.
- I ran no tests and no models, and touched no real ledger. No network use and no push.
- I did not draft text for SC-L9T1-1, SD-222, SD-223 or SD-255's §13.5/§16.6.
- I did not decide which system ID carries the `REREVIEW` derivation; that is left to its build detailing.
- I did not read `test_gate_lift_l9_review_family.py`, so I did not verify the state of its stopped cells.
- I did not touch Manual §31.1's G4 "human and project approval" wording, which SD-230 reads but does not route here.

## Required answers

- **"Report your material findings, including from any tools or agents you launched, or state that you have none."**
  No agents or tools were launched beyond reading the repository and git. Findings:
  1. Catalogue §19.5's one fenced-carrier sentence is the owner text for both SD-252 and SD-253, so it is rewritten
     once for both.
  2. Manual §10.3's adverse next-step list becomes incomplete under SD-243 (Q2).
  3. Manual §7.6's "only if" list understates SD-254 (Q3).
  4. SD-232 (d)'s "unchanged tree" wording is narrower than the checked unchanged-revision reading (Q8).
  5. W1's §19.7 text would bring back the corrected tenure reading unless it carries SD-250's stay, so it does.
  6. A separate SD-120 clarification batch exists, scheduled for Phase G's exit (Q9).

  No scientific finding.
- **"Did your work, including any tools or agents you launched, produce, run or review realized results or prepare
  gate evidence? If so, give your null envelope: what you examined and what material areas you did not."** No. I
  produced, ran and reviewed no realized results and prepared no gate evidence. This is D3 authority text drafted from
  documents only: the Manual, the catalogue, the register, the stakeholder record, the Stage S round, the gate-lift
  plan's §9, the 7b-i/iii/iv drafts and the G2R11 build record headers. I did not examine code, models, case files,
  tests or any ledger.
- **"Did your work, including any tools or agents you launched, evaluate more than one analysis, pipeline,
  preprocessing, model or parameter variant, including changes made after seeing results, even bug fixes? If so,
  give count and kind, selection criterion and data including held-out reuse, and lineage including delegated or
  resumed work, without double-counting overlapping trials; where earlier history is unavailable, a known lower bound,
  unknown interval and claim limit."** No. No analysis, pipeline, model or parameter variant was evaluated. The only
  post-draft changes were seven locator and wording corrections to my own text, after a verbatim-quote check against
  the bound sources. They were not result-driven selections.
