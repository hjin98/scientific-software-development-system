(Saved by the coordinator from the drafting subagent's final message; content as reported.)

## Report: L9g.1 bind, L9g.2 account and L9g.2Q detail (Claude D4 author, SSDP 7.2.1)

### Serious Challenges and blockers
- **No new SERIOUS CHALLENGE.**
- **Inherited challenges, restated at revision 215:**
  - SC-L9T1-1: its questions C-7b-iii-1/2 were answered by SD-250/251. The G4 consequence stays open, and its Manual wording sits in A13 (SQ13).
  - SC-G2 / SD-125: open. Every P-dependent case is unexecuted.
  - SC-7b-iv-1/2 and C-7b-iv-1/2/3: answered by SD-252/253/254. The L9g draft's interims for them are superseded.
  - SC-7BI-S23-PLAN-WRITE-1 (SQ10): open.
  - SC-7BI-BUILD-GATE-1: answered by SD-257, which covers 7b-i only.
- **AB1, a new blocker that needs a coordinator or stakeholder decision.** 7b-ii's two D1/D2 gate cells are `expectedFailure`:
  - `test_phase_g_7bii_consumers::Consumers::test_t23_d1_positive_gate_sd257_disclosed`
  - `test_phase_g_7bii_consumers::Consumers::test_t23_d2_positive_gate_sd257_disclosed`
  - Why they are uncovered: the 7b-ii build record and revision 212 rest these cells on SD-257. SD-257's text says "7b-i's R11", and Codex's 7b-iii recheck says "SD-257 is confined to 7b-i". SQ15 covers 7b-iii and SQ16 covers 7b-iv; no question names 7b-ii. Revision 212 still recorded 7b-ii as PASS.
  - The draft holds both cells as **BLOCKED, owner decision missing**.
  - Proposed route: extend SQ15/SQ16 to 7b-ii, or record 7b-ii as a guarded partial.
- **Other blockers:**
  - AB2, the passing-gate chain: SQ11 and SQ12, then Stage S batch 13, then 7b-0 slice 2. It holds all 16 `expectedFailure` cells.
  - AB3: 7b-iii and 7b-iv are guarded partials (SQ15, SQ16).
  - AB4: PG12-Q is unbuilt.
  - AB5: SQ10, SQ13, SQ14, SQ17 and SQ18 remain open.
  - AB6, status drift in the L9g draft (corrected in the account; the L9g draft itself is not edited):
    - revision 11's completed record is at **revision 206**, not "revision 204";
    - "#17 is blocked by iii-C2" is stale, because SD-250 admits it;
    - #80 and #81 conditions 1-3 are already built at fixture level.

### What the draft binds, maps and expands
The file is `workplans/active/SSDS-8.0-G2-L9G-2-ACCOUNT-DRAFT.md` on `claude/l9g-account` at `dfbe28a9`, one commit above `a0788afb`. Its code tree `b1c522a5` is identical to `58b0ac1a`.

- **L9g.1 (§3).** Every prerequisite R8 names is bound to the exact commits and records on round-215. All of them are ancestors of `a0788afb`, checked.
  - **Satisfied:**
    - revision 11 rows 1, 2(a) and 3 (`2e3fb27a` → `ca630ba9` recheck PASS → `f002b6f9` read PASS; revision 206);
    - F-W2 (integrated in `5ce7068e`);
    - F-GR29 (`dad381ee`, PASS);
    - 7a slices 1-4;
    - the 7b-i and 7b-iv detailing PASS records and the `61e9bc4a` closeout;
    - 7b-0 slice 1;
    - F-REVAL-1 on `/4`;
    - F-7BII-HUMAN-TRIAL-1.
  - **Partial, with each blocked leg and the question that holds it:**
    - revision 11 row 2(b) (SD-243, SQ13);
    - 7b-i (SD-257 / AB2; PLAN under SQ10);
    - 7b-ii (AB1; SQ10; SQ14);
    - 7b-iii (SQ15);
    - 7b-iv (SQ16, SQ17);
    - F-REVAL-1 on `/1`-`/3` (SQ18).
  - **Missing:** nothing is genuinely missing.
- **L9g.2 (§4).**
  - Each of the 17 core cases is mapped to receipts whose test bodies I read, or to an owed entry.
    - **Receipts:** later_iteration, same_enactment_counts_once, 61cd09b, 63ddf91 (a), f22b4dc (including a row-specific replay receipt, 7b-iv T18).
    - **Partial:** structure_changed; the §19 case (inputs 2 and 4 are tested only at the default D3 AUTHOR fixture, not at the model's D4 MIGRATE and D2 AUTHOR kinds); 051cce3; 63ddf91 (b); f03b15e (mode unchanged and the further-iteration route are not asserted); 362af9f (the reissue and gate-identity legs).
    - **Owed:** the six frame cases, whose oracles are weak or which run only in derivation; and 441cf5c N8, which is derivation-only.
  - The supplemental families are mapped. The S-5 native delta and all 48 batch-10 IDs are mapped per element, with the full tables in evidence.
  - The composed closure rows, the 16 `expectedFailure` cells with their ordinary companions, and the R5 notes are each recorded as applied or open (i RN1 is open).
- **L9g.2Q (§5).** Q01-Q16 each list their subcases, locator (an existing exact one or a proposed `test_gate_lift_l9g_group7::…`), fixture, expected value with its owner, and replay comparisons.
  - Q11-Q16 are fully expanded, including the blocked and unexecuted legs at their owners.
  - Q16 binds L9d's case-24 receipt (`test_gate_lift_l9d_replay`, 85 tests). It flags for the checker that this harness composes no publisher.

### Other material findings
- **Replay coverage is weaker than B9-G20's wording.** Existing 7b replay tests compare cold and checkpoint derivation projections. They do not re-decide stored requests and they omit membership. Only f22b4dc and #76 have row-specific replay receipts. The draft specifies L9d's re-decision pattern for Q16.
- **The cutover source-mode clause's own finding is asserted nowhere.** No test checks `STRUCT_MODE_MIXED` with "cutover source differs from the admitted mode"; tests check only `ill-formed`.
- **Family gaps:**
  - `intake.neutral_auto` / machinery ABSORB has no test.
  - §18: no ABSORB of a delta is admitted through signed Admission; the `REF_DELTA` objection cases are tested only through a helper; per-outcome derived-obligation effects are untested.
  - §20: there is no Admission refusal for an import citing a NOT_ACCEPTED or superseded consultation.
  - 6b: lifecycle refusals assert bare `EntryInvalid`.
  - F-GR29's nine negatives are all receipted; its replay equality is checked per projection.

### Evidence
- Bundle: `/home/samjin/agent-skills/scientific-software-development-system/scratch-l9-2026-11-20/l9g-account/claude-l9g-account.bundle`, range `a0788afb..claude/l9g-account` = `dfbe28a9`. Verified okay.
- Evidence directory: `/home/samjin/agent-skills/scientific-software-development-system/scratch-l9-2026-11-20/l9g-account/evidence/`, with a `README.md`. Contents:
  - `diff-check.txt`: `git diff --check` clean, and the change is the one file;
  - `locator-check.txt`: 318 locators checked against the 4,486 unittest-loaded IDs, 12 proposed locators confirmed absent, 0 problems;
  - `link-check.txt`: the remaining non-OK lines are expected and explained in the file;
  - `focused-run-1.log`: `test_frames` and `test_phase_g_7a_replay`, 15 tests, OK;
  - `loader-ids-a0788afb.txt` and `inventory-a0788afb.txt`;
  - two verbatim delegated tables: `q13-section19-agent.md` and `r3-s5-batch10-agent.md`;
  - `tools/`, the scripts used.

### Deviations
- **Delegation.** Five read-only general-purpose agents expanded Q12, Q13, Q14 and Q15 and the S-5/batch-10 table. I checked their locators mechanically and sampled their oracles.
- **Two delegated outputs persisted; three not.** The Q12, Q14 and Q15 reports exist only in-session; their rows are carried in the draft.
- **Test-ID enumeration.** I ran a unittest loader once (an import, not a test run) to list the test IDs.
- **Test jobs.** I used 1 of the allowed 2.
- **Boundaries kept.** No main-repository commit, push, network, real ledger or other file edit.

### Not done
- L9g.2Q's step-1 cross-family detail check, the PG12-Q build and its independent check.
- Bodies under wildcard rows and §4.5's locators are bound by name, relying on their reviewers' verification.
- No full regression: I rely on revision 215's recorded 246 modules with 0 failed.
- PEM was not re-searched. I reused the L9g Repair 1 HAS dispositions, because the PEM blob is unchanged at `15617971`.

### Required answers
1. **Material findings:** AB1; the AB6 status drift; the replay coverage gap; the partial core rows and the missing source-mode finding assertion; the Q12-Q15 owed rows above. These include the delegated agents' findings, which I verified mechanically. No new SERIOUS CHALLENGE.
2. **Realized results or gate evidence:** I prepared engineering accounting as input to a later gate hand-back. There is no scientific result and no gate decision. One focused test job ran (15 OK).
   - **Null envelope, examined:** the authority set; the dependency records' verdicts; the cited test bodies (by me for §4.1 and §5.1-§5.11, by delegated agents with sampling for §5.12-§5.15 and §4.3-§4.4); mechanical locator, path and commit checks.
   - **Null envelope, not examined:** real ledgers; full regression; wildcard-row and §4.5 bodies; product source beyond the cited lines; chain-scale cost; G2/G3/G4.
3. **Variants:** zero analysis, pipeline, preprocessing, model or parameter variants, and no held-out data.
   - One document, with one post-check correction round: shorthand locators expanded, short paths completed, and two counts corrected (85 and 82).
   - Five delegated read-only analyses, each run once, no reruns. Earlier session history is not counted.
