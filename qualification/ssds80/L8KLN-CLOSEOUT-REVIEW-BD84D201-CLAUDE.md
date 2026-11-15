# Cross-family review of the L8i–L8n closeout records `bd84d201`

SSDP 7.2.1, gate-lift plan revision 163. The author is Codex (GPT family, `gpt-6.1-sol`). The reviewer is Claude (Opus 5.5), working alone with no subagents, on 2026-11-15.

**Subject.** Commit `bd84d20101c81396e93db3d081201db8e56f538c` on local `codex/l8-closeout`, a child of `7ca3840d`. It adds:
- three detailing closeouts (`L8K-DETAILING-CLOSEOUT-148E7D09.md`, `L8L-DETAILING-CLOSEOUT-7F7D8259.md`, `L8N-DETAILING-CLOSEOUT-90AAD1B8.md`);
- the tranche receipt `L8KLN-BUILD-RECEIPT-7CA3840D.md`;
- plan revision 163.

This record is AI-asserted review evidence. It is not stakeholder acceptance.

## Verdict: PASS after the reviewer's repairs below

There is no SERIOUS CHALLENGE and no blocker. The records claim no more than the review chain supports. Where they differ from a stronger reading, they say so: L8k never had a pre-build detailing PASS, and the L8l and L8n drafts changed during build.

## Checked

- **Scope.** Exactly five files changed. No production code, test, draft byte, release state or PEM changed.
- **Identities.** I recomputed each one from git:
  - every draft's last-changing commit and SHA-256, for L8i, L8j, L8k, L8l, L8n and the shared activation;
  - that each is unchanged at `bd84d201`;
  - the tree of `7ca3840d` (`a66facb2…`).

  All match the records.
- **Metadata.** The baseline revision-162 `status` scalar fails YAML parsing because of an unquoted `: `. The quoted revision-163 scalar parses, and its earlier clauses are unchanged.
- **Decisions.** I compared the SD mappings in the plan and closeouts with register items 126–131. That covers SD-201 to SD-204 (item 126), SD-205 as review authorization only (item 127), and SD-206 to SD-209.
- **SD-208 test count.** The claim that the author reran 58 tests matches `L8L-BUILD-CHECK-SSDS-8.0-SD208-CLAUDE.md`.
- **Coverage statements.** The closeouts' statements of which review covered which change agree with the records I wrote or read in this session:
  - the L8n review and recheck;
  - the L8l review of `15ec4f3c` and the SD-208 check.
- **Links.** Every relative link in the changed files resolves.

## Findings, repaired by the reviewer in the follow-up commit

- **R1. A plan paragraph was dropped.** Revision 163 replaced the "L8i release and activation decisions (revisions 157–158)" paragraph instead of adding after it. The new text restates SD-194 to SD-196 only in summary: it loses the release's tenure, protocol and scope conditions and L8k's retained staged carve-out. The plan keeps each earlier revision's paragraph, as it does for L8h's revision 156. **Repair:** restored verbatim, before the revision-163 paragraph.
- **R2. §6 was stale after L8n.** "Fail closed until built" still listed the human unbound `TASK_RESULT` and the human-produced candidate as refused "until L8". L8n lifted both, but only for its paired direct-AMEND carrier on the signed `/3` fixture.
  - Admission's gate refuses every other unbound result (`engine.py`, the `carrier.result` exemption).
  - The L8n review's probe P23 shows that a records-only one on `/3` is still refused.

  **Repair:** both lines now state the exception and that the rest keeps its refusal.
- **R3. The receipt pointed at an uncommitted file.** The receipt sent its final-commit evidence to an untracked scratch report. **Repair:** the report is committed as `L8KLN-CLOSEOUT-AUTHOR-REPORT-BD84D201-CODEX.md`, with its clone-absolute links made relative, and the receipt's pointer links it.
- §9's revision-163 entry records these repairs.

## Open: the L8l SD-208 delta has no GPT-family review

The records state this accurately. SD-208's change at `7f7d8259` was authored on the Claude side and checked by a Claude subagent, so it has had a same-family check only. The change covers:
- one brief string in `render.py`;
- one control;
- register item 130;
- draft text.

Under the standing cross-family rule, a GPT review of that delta is owed. It is sent to Codex (`gpt-6-astra`), together with this follow-up commit's plan edits, which are also Claude-authored.

## Executed

- Repository regression on the follow-up commit: 435 tests OK, 3 inherited skips.
- `source/release_state.py`: coherent.
- `git diff --check`: clean.
- The YAML parse and link checks above.

The code bytes are unchanged from `90aad1b8`, where I ran SSDS 3,435 and Core 395. Codex's final runs at `bd84d201` report the same counts. I did not rerun the orchestrator suites on records-only commits.

## Not examined

- the content of every older L8i and L8j record beyond identity and the closeouts' characterization of them;
- Codex's `/tmp` evidence files;
- any real ledger.

## Scientific-check answers

- **Material findings:** R1–R3 and the open SD-208 coverage gap. Nothing else.
- **Realized results:** deterministic software regression only, and no gate evidence. The null envelope is the scope above.
- **Variants:** none. This was one records subject plus one repair.

## Addendum: GPT-family review of `b09447dd` and the B1 repair

Codex Astra reviewed SD-208 and this repair: [report](L8L-SD208-AND-REV163-REVIEW-B09447DD-CODEX.md).

- **SD-208, `326305b3..7f7d8259`: PASS.** That closes the open gap above.
  - The transcription of register item 130 was checked against the original exchange.
  - The brief's window text was checked against `offer_basis.py`.
  - A mutant that makes a failed certificate wait is killed by the new premise control; the sibling wait control survives.
  - SD-208's "takes" is part (3), not (4) as the handoff said. Both parts were examined.
- **Revision-163 repair, `b09447dd`: NO-PASS on B1.** Two more §6 clauses still excluded the L8n carrier: "a candidate claiming no item obligation stays `gated` unless it is principal-bound", and plan-unit write scope "for every binding but a principal's". Astra's signed probe shows that a non-principal, no-claims human carrier that writes `plans/work.md` is admitted ACCEPT. My PASS above missed this. I had checked only the two lines I edited.
- **Repair.** Both clauses now name the carrier's exception: its one candidate, and R118's scope over the exact held plan.
- **Check.** I verified the repair against Admission myself:
  - `engine.py:1356–1361` resolves the carrier only for a signed human request with no claims and one candidate.
  - `engine.py:2253–2257` applies the no-item gate only when `carrier is None`.

  Astra's probes exercise unchanged code bytes and passed at `b09447dd`.

  The repair is a two-clause text change that applies the closeout Astra asked for, so per the review allocation it is not sent for another full review.
- **Rest of §6.** I scanned the rest of §6 for principal-only or human clauses and found none left stale.

With B1 repaired, the verdict on both commits is PASS, with no SERIOUS CHALLENGE.
