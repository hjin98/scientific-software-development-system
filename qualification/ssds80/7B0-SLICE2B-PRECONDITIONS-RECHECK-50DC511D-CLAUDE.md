<!-- Record, verbatim apart from stripped trailing whitespace: Claude recheck of 50dc511d (PASS); source scratch-l9-2026-11-20/7b0-slice2/recheck-50dc511d-claude.md. -->
# Claude bounded recheck of `50dc511d` (repair of the NO-PASS on `b70dfbab`)

**Verdict: PASS.**
- B1, B2 and B3 are closed.
- Notes A1-A5 and N1-N4 are dispositioned correctly.
- Task A (integration design revision 21) is still bookkeeping only.
- The repair introduces no new blocker.
- There are five non-blocking notes (R1-R5). R1 answers your question about whether question 1 can be decided
  from its own text: it mostly can, and three short additions would make it complete.

**SERIOUS CHALLENGE: none established.** The draft now states A07's possible Serious Challenge as a conditional
option C, which is the right place for it.

Asserter: Claude (AI), Claude-family rechecker, Independent Review stance. Governing SSDP 7.2.1.
- Range: `b70dfbab..50dc511d` on `codex/2b-preconditions`, fetched into my clone from the main repository. Two paths
  changed.
- Read only. No commit, no network, and `~/.ssds` was not touched. The only write is this report.
- Astra's `CODEX-2B-PRECONDITIONS-REPAIR.md` was read as claims.

## B1 (F3): closed

- **Coverage:** draft §6 (lines 221-272) names both offending files:
  - `CODE218-…/test_review_c1.py:5-6`;
  - `ROUND220-…/probe_review.py:8`.
- **Masking:** the draft says the test reports only the first match. Its description of `_tracked_files` is correct:
  the helper lists tracked files plus untracked files that git does not ignore
  (`ls-files --cached --others --exclude-standard`, lines 36-44).
- **Custody (the manifest and path account):** honest and checked.
  - CODE218's `SHA256SUMS.json` has 11 entries, and I recomputed all 11: they match.
  - Line 8 is the `test_review_c1.py` key.
  - The CODE218 record's line 66 links that name.
  - ROUND220's header maps `review-codex/<file>` to that folder, and its line 51 names
    `review-codex/probe_review.py`. Both checked.
  - The draft keeps the manifest and the verbatim bodies unedited and adds a sidecar relocation map. It states that
    the old "manifest verifies" claim holds literally only for the historical snapshot. That is the honest form.
- **Post-rename fitness check, which Astra did not run:**
  - I took a throwaway clone at `50dc511d` and renamed both files to `.py.txt` with `git mv`, uncommitted.
  - `tests.test_layout_and_fitness` then gave **21 tests, OK**.
  - The clone was reset afterwards; status was clean before and after.
  - Earlier, renaming only CODE218 gave 1 failure, naming ROUND220. Archiving both is therefore sufficient in a clean
    tree.
  - The draft correctly says that this expectation was not executed by its author.

## B2 (A07): closed

**Authority.** Every locator the draft cites resolves and says what the draft claims:
- R:806: "slice 2 must implement and qualify S42-ADOPTION";
- Stage S:3957-3966;
- SD-281:2129-2142: "needs a ruleset-adoption owner that is not built yet";
- GL:7418 (RN1);
- GL:7281-7282 (end-10 N1);
- R:815-817 (the lifecycle note permits independent work, and the draft correctly says this does not waive closure);
- GL L2/C3:607-617 (`admit_lifecycle` "would be its own later work");
- R:835-836 (the owner build is kept separate).

**Reclassification.** The draft now calls this "a scoping decision, not scheduling". §1, §8 (the A07 row, the
"Combined 2b acceptance" row and order step (5)) and §9 say consistently that a wait allows independent progress
but cannot close the accepted row.

**Options.** A, B and C are fair and each has its cost stated:
- **A** honours the accepted row. The draft correctly adds that A does not authorize a `/3` -> `/4` transition. SD-284
  already refuses a ruleset change to or from `/3` or `/4`, so N1's real trajectory needs its own authority.
- **B** keeps "all S-42 / all A07" and G2 open, and requires a further decision for any move beyond G2.
- **C** is conditional, and the draft explicitly does not establish it.

**Search.** The bounded assignment search is disclosed together with its limits.

## B3 (N4): closed

The split matches detailing §3.3 (lines 312-314) and catalogue §13.5:
- **Refused at Admission:** a resolution whose target or root is incompatible with its gap or replacement. This is
  C's "target compatibility" and D §6's `REF_TARGET`.
- **No effect:** an answer whose target or attention fails the join to its question. This is D §3.3.
- **Two different boundaries for missing content:** unavailable answer content at projection has no effect, while a
  missing required answer `content_ref` object at Admission under SD-211 is a separate case (`REF_OBJECT`).
- **Kept:** D §3.3's full no-effect list.
- **Not proposed:** any blanket `REF_TARGET`.

The reconciliation and the test oracles stay with the detailing owner, who must record them before the oracles
freeze (§4, lines 163-167).

## Notes A1-A5 and N1-N4: dispositioned correctly

**Task A notes:**
- **A1:** `status` now begins "accepted for detailing at revision 10; revision 21: …; revision 20: …". The text from
  "revision 18:" onward equals the parent's byte for byte, and the parsed `decision` is unchanged.
- **A2:** I1 "Closes" (lines 636-638) and the §5 row (line 1508) now point to the receipts.
- **A3:** §6 separates "the coordinator's recorded reading" from the accepted decisions and cites GL:7400-7403. I
  verified that citation: "Recorded as a reading, not a new decision".
- **A4:** §10 names the m20 and m12 residuals and cites build Owed:190-193 and review Residuals:68. Both verified.
- **A5:** §10 now says the verdict is admitted and the task result is not (`REJECT`, `OBLIGATION_NOT_DERIVED`).

**Task B notes:**
- **N1:** §3 reads P(H,T) step 1, "directly targeting `T`", and makes discovery breadth the owner's reading. See also
  note R2 below.
- **N2:** R1 now gates only the version/shape diagnostic subcase (§8, the G01-G18 row and order step (5)).
- **N3:** the locators are corrected (catalogue 1198-1238 and 1559-1649; `WRONG_TARGET` at 683; detailing 507-508),
  and the draft treats C as binding and D as proposed. There is one small slip in R4.
- **N4:** the draft now covers `REVIEW_REVISION`. Catalogue line 1302 binds `REVIEW(s, r)` to
  `(s, scope_id(s), r)`, `runs.py:29` and `missing_records.py:678` both check out, and exact-T `REVIEW_REVISION`
  controls are owed.

**Task A remains bookkeeping only.** The diff from `b70dfbab` touches the front matter, the banner, I1 "Closes",
the §5 row, the end of §6, the §10 bullets and §11. None of these changes a latch, the order, the freeze exception,
the late-result rule, a consumer, frozen behaviour or an obligation. Both front matters parse.

## New in the repair

Nothing blocking. The only new semantic content is the N9 recommendation now to *exclude* "unjustified unit-only
direct seeds". That is the subject of R2.

## Notes (non-blocking)

**R1. Question 1 (A07 / slice-2 closure) can mostly be decided from its own text.** It states the conflict, the
missing owner, the three options with their costs, the recommendation, and that C is not established. A stakeholder
deciding from the question alone would still lack three things. I suggest adding:
- **(a) A plain statement of what is at stake.** For example: "Without that owner, no ledger can adopt a policy
  naming distinct stakeholders, so the distinct-stakeholder human route for missing-record gaps cannot be used.
  The owner route and the review route are unaffected."
- **(b) The planning precedent.** The gate-lift plan's L2/C3 (GL:607-617) already deferred `admit_lifecycle` to
  "its own later work", and R:835-836 keeps the owner build separate. This history bears on choosing between A and B.
- **(c) What the decision does not gate.** For example: "Under every option, 2b's independent cells start now; this
  decision gates only combined slice-2 closure." Under B, also say who would name the later G2 package, for example
  the coordinator, so the stakeholder is not approving an unnamed package.

The draft's §7 contains (c) and part of (b), but question 1 as delivered does not.

**R2. N9 discovery: narrowing discovery is the direction that can fail open.** Excluding unit-only direct seeds
shrinks P(H,T), and with it the set of sources a COMPLETE witness must examine. The draft properly leaves this as
the owner's reading "before these oracles freeze". That reading should positively show that each excluded class of
seeds cannot hide a material source. One example is review records whose judged pieces lie inside T (the
`_piece_names` path at lines 360-362), which may fall under catalogue §13.5's "Mechanically include all
deterministically linked records". It should not rest only on the absence of a matching clause.

**R3. N4 residual inside D.** D §6 maps a "required retained answer/question object" to `REF_OBJECT`. D §3.3 and
catalogue §13.5 ("duplicate/missing/unreadable question objects refusing relief") treat a missing question object
as giving no effect. The draft keeps the no-effect reading for question objects, which is right under C, but does
not name this conflict inside D §6. The detailing owner's reconciliation should list it explicitly.

**R4. A locator slip.** Draft §3 line 80 cites "C §13.5 (1620-1634)" for the population and witness text. Line 1620
is blank, and 1634 is the S3-projection paragraph. Step 1 is at about 1623 and the witness rule at 1630-1632, as the
repair report itself says.

**R5. The 21-pass result depends on a clean tree.** The test also scans untracked files that git does not ignore.
In the main working tree, the untracked `scratch-*` folders hold more than 20,000 `.py` files that import `ssds`
(mostly copied repository clones), so the check fails there regardless of F3. The "all 21 checks" receipt must come
from a clean clone or from the assembled candidate. The draft's "on the assembled candidate" implies this; saying it
explicitly would prevent a confusing failure.

## What I ran

Load was about 19-20, with one job at a time. Interpreter `/tmp/claude-1000/ssds-runtime-20261115/bin/python -B`.
- `git diff b70dfbab 50dc511d` for both files.
- YAML parses of both front matters: both pass. I compared the `status` suffix from "revision 18:" onward and the
  `decision` value against the parent: both equal.
- `tests.test_protocol_80_orchestrator_consolidation`: 5 tests OK.
- `git diff --check b70dfbab 50dc511d`: clean.
- In a throwaway clone at `50dc511d`: renamed both offending files with `git mv`, uncommitted, then ran
  `tests.test_layout_and_fitness` from `orchestrator/` with `PYTHONPATH=src`: **21 tests, OK**. Then reset (clean).
- Recomputed all 11 hashes in the CODE218 `SHA256SUMS.json`: all match.
- A read-only count of untracked, non-ignored outside-root `.py` files that import `ssds` in the main working tree.
  This was for R5 only and changed nothing.
- Source reading: R:806, 815-817 and 835-836; Stage S:3957-3966; SD-281/284; GL:607-617, 7281-7282, 7400-7403 and
  7418; catalogue 1302, 1325, 1331, 1620, 1634 and 2491; detailing 312-314 and 507-508; `missing_records.py:678`;
  `test_layout_and_fitness.py:36-47`; the ROUND220 record's lines 1 and 51; build Owed:190-193 and review
  Residuals:68.

## What I did not examine

- Draft text outside the changed sections, except where cited above. The §8 rows not touched by the repair were
  covered by my earlier check.
- Astra's PEM reuse and its whole-tree enumeration counts. Read as claims.
- Any execution of N9, N4 or R1.
- Whether some differently named G2 step assigns a ruleset-adoption owner. I did not extend the search beyond my
  earlier one and the draft's.
- Full SSDS, Core and protocol suites.

## Required answers

1. **Material findings:** B1-B3 are closed. Five non-blocking notes:
   - R1: question 1 needs three additions to be decidable on its own text;
   - R2: narrowing N9 discovery is the direction that can fail open;
   - R3: the question-object conflict inside D §6;
   - R4: a locator slip;
   - R5: the clean-tree requirement for the 21-pass receipt.

   No scientific finding. No agents were launched. Tools were local reads and the runs listed above.
2. **Realized results / gate evidence:** this was engineering review evidence for the coordinator. It produced no
   scientific realized result and no scientific gate evidence. I ran local structural checks: YAML, the
   consolidation test, the containment test under a scratch rename, and a manifest rehash. Null envelope: examined
   and not examined as listed above. Materiality basis: could a misstatement lead to an unsupported closure, a hidden
   failing check, or an accepted meaning changed silently? No product retention or projection change.
3. **Variants:** one fixed candidate (`50dc511d`). One diagnostic counterfactual: both offending files renamed,
   uncommitted, in a throwaway clone. It was chosen to test the draft's unexecuted claim that this restores all 21
   checks. Lineage: this extends my earlier one-file counterfactual on `b70dfbab`, which had 1 failure, so there are
   two counterfactual states in total across the two rounds. Data: repository files only, with no held-out data. I
   made no repair or post-result change. One mechanical slip: my first attempt ran on the `b70dfbab` tree because the
   checkout of `50dc511d` failed. It also gave 21 OK, but that tree differs only in the two Markdown files, so I did
   not count it. I reran on the correct `50dc511d` tree, and that run is the one reported.
