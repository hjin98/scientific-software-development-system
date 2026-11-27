(Saved by the coordinator from the repairing subagent's final message; content as reported.)

## Report: Claude repair of the L9g.2 account draft after Codex Astra's NO-PASS (check of dfbe28a9)

Governing SSDP 7.2.1. I was the D4 author repairing a document. No product code or tests changed. Nothing is built, checked or accepted.

### Serious Challenges and blockers
- **No new SERIOUS CHALLENGE.** The inherited ones stay at their owners: SC-G2/SD-125, SC-L9T1-1's G4 consequence, and SC-7BI-S23-PLAN-WRITE-1 (SQ10).
- **Blockers kept open:**
  - AB1 (7b-ii's two D1/D2 gate cells) is now routed to stakeholder **SQ19**. SQ19 is a question, not a decision.
  - AB2 (the passing-gate chain), corrected: 11 cells wait on it, 2 on PLAN (SQ10) and 3 on adverse REREVIEW (SD-243, A13).
  - AB3–AB5, plus the blocked legs listed under "Could not expand" below.
- **Step-1 recheck is owed.** The next step is a bounded cross-family recheck of B1–B4 and the changed mappings.

### Deliverables
- **Commit:** `4b056db5` on `claude/l9g-account-repair`, parent `dfbe28a9`.
  - In my clone `/tmp/claude-1000/-home-samjin-agent-skills-scientific-software-development-system/b40e5782-cd76-4a02-a1d4-96922b498644/scratchpad/l9g-repair`.
  - Author hjin98 with the Co-Authored-By trailer.
  - The orchestrator tree `b1c522a5` is unchanged.
- **Bundle:** `/home/samjin/agent-skills/scientific-software-development-system/scratch-l9-2026-11-20/l9g-account/claude-l9g-account-repair.bundle`, range `a0788afb..claude/l9g-account-repair`. Verified okay.
- **Evidence:** `/home/samjin/agent-skills/scientific-software-development-system/scratch-l9-2026-11-20/l9g-account/repair-evidence/`, with a `README.md`. Contents:
  - `diff-check.txt`
  - `locator-check.txt`
  - `link-check.txt`
  - `focused-run-2.log`
  - `a10-rows.json` and `tools/a10_map.py`
  - `delegated/`: the brief and the four delegated outputs, verbatim.
- **Files changed:** `workplans/active/SSDS-8.0-G2-L9G-2-ACCOUNT-DRAFT.md`, plus six new linked tables in `workplans/active/SSDS-8.0-G2-L9G-2-ACCOUNT-TABLES/`:
  - `Q07-Q16-CORE-AND-RP.md`
  - `Q11-Q15-PIN-AND-PHASE-F.md`
  - `Q12-SECTION18.md`
  - `Q13-SECTION19-OWED.md`
  - `Q14-SECTION20.md`
  - `Q16-A10-CASE24.md`
- **Pinned by SHA-256 in the draft:** the two earlier scratch tables, `q13-section19-agent.md` and `r3-s5-batch10-agent.md`.

### Repairs by blocker
**B1: Q11–Q16 expansion.** The draft's new §8 maps each finding to its changed rows.
- **Q11.** A real owner query exists, so the consequence is not returned to the owner as unavailable. Four proposed subtests on the 9d-iii fixture:
  - `explain["differed"] == [differing]`
  - `adverse(...) == [failing]`
  - `ADJUDICATE_DISAGREEMENT` held by `REVIEWER`
  - a genuine-fix control.
  - The assessment owner still has to confirm that a REVIEWER-held adjudication is the Manual's "owner".
- **Q12.** 119 rows, one per method of `ForeignChanges`, `WhatIsNoForeignChange`, `DeltaKeying`, the five 2d classes and the four classifier classes. Build-ready rows now cover:
  - the observe-only boundary composition;
  - the four delta-existence negatives through Admission, `("REF_TARGET",)`;
  - the classifier no-Git spy;
  - the objection cases, `("REF_DELTA",)` at step 2;
  - an eight-outcome effect test.
- **Q13.** Every owed or weak item, in 69 rows, including:
  - block B: each refusal gets an exact message pin, because GR29 and R198 allocate no catalogue token. Allocating one, if wanted, goes to the catalogue §8.4 owner.
  - block H: the nested governed subject, multi-root approvals, the signed `/3` NATIVE refusal, and a two-human owner discriminator.
- **Q14.** 159 rows. Resolved here:
  - both owed imports are refused `REF_RECORD`, with a fresh-ACCEPTED control;
  - the Boolean-only supersession and floor legs become `REF_RECORD` and `REF_TRANSFORMATION`;
  - a new `AUTH_SUPERSEDES` case is added that only the mandatory check can refuse.
- **Q15.** One row per method of every wildcard class. The source-mode finding is now located and asserted: `("STRUCT_MODE_MIXED","s1","cutover source differs from the admitted mode")` in `frame.structural.findings`, with a matching-source control.
- **Q16 A10.** All 82 `WholeLedgerReplay::test_NN_*` tests are listed by exact name, each with its builder and A10 §7 case. Every mechanical case (1–13 and 15–23) has at least one builder.

**B2: Q07.** The row is now PARTIAL/OWED. I searched and found no existing same-item receipt, so the same-item test is mandatory:
- **Test:** `Prospective::test_later_iteration_acceptance_at_admission`, subtests `premise`, `e1_only` and `e2_own`.
- **History:** e1 ends by a latched conflict; e2 is a new task for the same obligation; j1's triple is asserted equal to e2's frame triple.
- **Expected:** e1-only gives `REJECT {ENACTMENT_CUTOVER}`; e2-own gives ACCEPT, with j2 binding k and j1 not binding it.
- The foreign-witness receipts are kept as related evidence.

**B3: 63ddf91 (a).** The mapping is now PARTIAL.
- **Proposed negative:** `CutoverRecord::test_63ddf91_a_admitted_frame_refused_with_an_eligible_carrier`. After `prepare()`, with the carrier premise asserted, only the declaration changes to ADMITTED.
- **Expected:** the exact `ENACTMENT_FRAME` message, no append and no effect; then the transformation-frame positive is admitted.
- It is RP-63a in Q16. The unit-form receipt is not substituted.

**B4: RP trajectories.**
- **One harness:**
  - every input is captured, including refused lifecycle attempts;
  - cold, every-prefix-checkpoint and second-cold replays run after `discard_caches()`;
  - each ADMISSION request is re-decided through L9d's `Replaying`, and each lifecycle attempt through a fresh `admit_lifecycle`;
  - one projection compares modes, tenure, membership, binding/ACC, runs, obligations, `integrated` and item state.
- **26 trajectories**, each with fixture, events, named prefixes and literal expectations. They cover:
  - both halves of 63ddf91;
  - #63's three distinct cases;
  - #71 with an UNGOVERNED source;
  - #73;
  - #76, with membership asserted per position;
  - #79's four legs;
  - #81's quiescence, unauthorized signer and missing decision.
- Blocked positives stay blocked, and no negative is folded into them.

**Notes.**
- **N1:** `7B-I-SLICE1-REPAIR-READ-BDCFD81A-CLAUDE.md` is now named next to the slice-1 read PASS.
- **N2:** the questions file is rebound at `9b11ad85…c4ad`, and AB1 now points to SQ19.
- **N4:** the AB2 count is corrected.
- **N5:** the L9d boundary stays explicit: no publisher is composed, and lifecycle and publication entries are derivation replay only.
- **N6:** the limits are kept.

### Could not expand, with the owner
- **Expected codes not settled statically:**
  - `L8h::WrongTask`'s code returns to the L8h owner (R178).
  - `integration_codes`' full code set in an optional Q15 subtest stays with the integration owner.
- **Owner decisions or definitions missing:**
  - L8i items 1 and 4 (whether a frozen prospective triple is reachable through signed Admission; "stale evidence for changed structure" is undefined).
  - L8j/SD-200's envelope-only base, which has no stated expected code.
  - the EXTERNAL ADMITTED-frame rule, deferred to the 8c-ii owner (plan revision 57 N1).
- **Reissue leg:** the Dispatcher reissue (7a slice 4 N3) stays UNEXECUTED at the Dispatcher owner unless the real path issues one.
- **Blocked at owners:** the positive SD-111 move, RQ-3 (SQ17), PLAN (SQ10), `/1`–`/3` (SQ18) and i RN1 (7b-i).
- **Hypotheses to test, not results:** the RP-63b reason `{OBLIGATION_PREDICATE_UNMET}` and Q07's construction route. A different outcome at build returns to 7b-i; it is not repinned.

### Checks
- **Locators:** 795 existing locators match the 4,486 loaded test IDs, with 0 problems in all 7 files. 87 proposed locators are absent; the proposed module file does not exist.
- **Links:** all 14 relative links resolve. The only non-OK paths are fixture-internal files and the two explained commits.
- **Whitespace and boundary:** `git diff --check a0788afb..HEAD` is clean. The change is the draft plus the new table folder. The main repository is untouched at `bc9b8dc7`.

### Deviations
- **Delegation:** four read-only general-purpose agents drafted the Q12, Q13, Q14 and Q15+Q11 tables.
  - I normalized them: added module prefixes and removed `$CLONE` paths.
  - I spot-checked their decisive claims against the code: the 8c-ii lines, the `structural.py` finding and fields, and the `assessment.py` "differed" branch.
  - I checked their locators mechanically.
- **Stray file:** one agent wrote an extra scratch file, `q14ids.txt`, in my scratchpad. Nothing outside it was touched.
- **Test-module import:** I imported `test_gate_lift_l9d_replay` once to list its generated names. No test ran.

### Not done
- The step-1 cross-family recheck, the PG12-Q build and its check.
- I did not read every row of the delegated tables. 80–134 RECEIPT rows per table rest on the delegates' reading.
- No full regression.
- PEM not re-searched: the blob is unchanged and the change is document-only. The earlier HAS dispositions are reused.

### Required answers
1. **Material findings:**
   - B2 is confirmed: no same-item iteration history exists anywhere.
   - B3 is confirmed by code reading: `carrier()` returns None for either invalid premise.
   - The Q14 outside-set and pending-frame legs never reached the mandatory check; they are refused earlier, `REF_RECORD` and `REF_TRANSFORMATION`.
   - The 6b refusals carry no catalogue token.
   - From the delegated analyses:
     - the source-mode finding is located;
     - two 2d test names contradict their bodies, and one ForeignChanges test cannot fail;
     - the 4b `ok("guide")` oracle does not discriminate;
     - SD-115/SD-116 and offer intake were later built (L8d/L8f/L8l), so their "UNEXECUTED" rows may be stale and re-routing is owed to the gate-lift owner;
     - the L8j units form has no F1, so 6d's F1 stays LIMITED;
     - the new-protocol owner rule's citation is `L8K-L8N-SHARED-ACTIVATION.md`, not SD-201;
     - the human-AMEND label should be "empty under SD-189";
     - two stale docstrings and comments.
2. **Realized results or gate evidence:** I prepared PG12-Q step-1 engineering detail as gate evidence; it is not a scientific result or a gate decision. I ran one focused job: 5 existing tests, about 27 s, OK. They were the 7a Window ADMITTED test, 7b-i T17 and T20, 7b-iv `Loser` T3, and 7b-ii T3/T4.
   - **Null envelope, examined:** the check, the authority rows, the test bodies and fixtures cited for B2/B3/B4, the product owners `cutover.py`, `items.py` (candidate ends) and `structural.py`, L9d's harness, and the delegated families with sampling.
   - **Null envelope, not examined:** real ledgers; full regression; every body under the delegated RECEIPT rows; §4.5's bodies; chain-scale cost; G2/G3/G4.
   - Green unchanged tests do not establish a null for the unexamined surface.
3. **Variants:** zero analysis, pipeline, preprocessing, model or parameter variants, and no held-out data.
   - **This session:** one document repair round. Four delegated read-only analyses ran once each, with no reruns. One focused test job and one import-only enumeration.
   - **Fixes after seeing check output:** small normalization edits after my own locator and link checks (module prefixes, one fixture reference, removing `$CLONE`). None was made after seeing test results.
   - **Lineage:** the first draft (`dfbe28a9`: one correction round, five delegated analyses) is earlier history and is not recounted here.
