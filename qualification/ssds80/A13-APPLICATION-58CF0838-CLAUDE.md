(Verbatim record, saved by the Claude subagent recording gate-lift plan revision 219: author report: Manual amendment A13 applied and G2 workplan revision 12 drafted. Candidate: `claude/a13-apply` commits `e6dcdf29`, `6e8b0736`, `58cf0838` above `53754860`. Author: Claude family (Anthropic; Opus 5.5 subagent). The body below, trailing blank lines aside, is unchanged from `scratch-l9-2026-11-20/round-218/CLAUDE-A13-APPLICATION.md`, retained scratch that is not committed; its file names and relative links refer to that folder.)

**SERIOUS CHALLENGE:** none raised. The inherited ones stay open and A13 decides none of them: SC-L9T1-1 (SD-226), SC-F1 (SD-223) with SD-222, SC-GP-R1 (SD-255), SC-7BI-S23-PLAN-WRITE-1 and SC-G2.

I applied A13 verbatim, with both optional texts, and drafted G2 workplan revision 12 as proposed. Nothing is pushed and no test suite was run.

**Commits** (clone `/tmp/claude-1000/a13-apply`, branch `claude/a13-apply`, on top of `53754860`):
- `e6dcdf29`: A13 applied to the Manual and the catalogue, with the lifecycle lines. Manual blob goes from 38f75696 to 812d4033; catalogue blob from 90bf3eae to 7646e1f1.
- `6e8b0736`: G2 workplan revision 12, proposed. Register blob goes from d08bc4b1 to 2c8490c3.
- `58cf0838`: the draft's header now says it was applied, naming both commits. The accepted text is unchanged.

**A13 items:** every anchor matched the draft's quoted current text exactly, so nothing differed and no item was stopped. A script confirmed all 22 inserted texts match the reviewed proposal blob 1c8ba3f1 at `b2dbaeda`, ignoring only line wrapping. Manual paragraphs are single lines, so the texts were unwrapped.
- **A13.1 (`REREVIEW`):** applied in Manual §10.2 and §10.3 (W-SX1 and the next-step clause), and in the catalogue §10.2 kinds table (new row after `REVALIDATE(x)`) and §10.3.
- **A13.2 / A13.3 (after a fenced carrier):** applied in Manual §19.5 (last sentence) and §32.2, and in catalogue §19.5 (the combined SD-252/SD-253 text) and its §32.2 mirror.
- **A13.4:** catalogue §7.6 rule 4 became rules 4 and 5 plus the new `bind(j)` paragraph. The optional Manual §7.6 clause (Q3) is in.
- **A13.6 (W1):** applied in Manual §0.4 B3, §19.7 and §29.7, and in catalogue §19.7 (without the inline tag, as the draft says) and §29.7. The Manual §29.7 row carries no inline tag because the draft's text has none.
- **A13.7 / A13.8 (W2, W3):** catalogue §19.5 conditions 2 and 6 and "the cutover gate"; Manual §19.5 condition (2).
- **A13.9 (T2):** new Manual §32.2 bullet "Subjects with no cutover", after the Units bullet.
- **A13.10 (Q4, `BLOCKER` flag):** applied in Manual and catalogue §15.1. The draft says the catalogue row "takes the same text", so I kept the inline `*[Amendment A13, SD-233.]*` tag there. It is the catalogue's only such tag; dropping it would match how the §19.7 mirror was handled, and that is your call.

**Front matter and STATUS:**
- New `amendment_a13` line, after `amendment_a11`: "accepted (SD-263; stakeholder decision record item 145) after the bounded different-family recheck of b2dbaeda passed it; `REREVIEW` (§10.2, catalogue §10.2), post-fence validity (§19.5, §32.2), the pre-cutover baseline per subject (§0.4 B3, §19.7, §29.7), cutover condition 2 (§19.5), the no-cutover disclosure (§32.2), §10.3's next step, §7.6, §15.1".
- `amendments_accepted` gains: "SD-263 (item 145), A13 Repair 1 passed by the bounded different-family recheck of b2dbaeda and accepted with both optional texts on proposal blob 1c8ba3f1d123567dfd0148871710e3e4fe92d4fc against Manual blob 38f75696a94a3eb8565fccb3f09f2eba6bbc09c9, applied verbatim with these lifecycle lines".
- A STATUS paragraph "AMENDMENT A13: ACCEPTED (SD-263, 2026-11-27), Repair 1, …" follows A11's form. It lists each item with its sections and decisions, and says the catalogue text binds through revision 12, which is proposed.
- `active_serious_challenge: none` is unchanged.

**Revision 12** (new §4.2 block after batch 11's table, front matter `revision_status`/`revision`/`revised_date`/`active_serious_challenge`, a STATUS paragraph, the revision 11 STATUS and front-matter lines updated to "row 2(b) waited for the Manual §10.2 amendment, which A13 supplies", and a §8 entry; all in revision 11's proposed form; SD-263 and SD-268 are its decisions):
1. **§7.6 row:** ACCEPT becomes REPLACE with rules 4-5 and `bind(j)`. The §5.5 row stays ACCEPT and reads the amended `bind`. Evidence: 7b-iv T4 and its mutants.
2. **§19 row:** ACCEPT with REPLACE for the catalogue §19.5 fenced-carrier sentence, conditions 2 and 6 and the ordinary gates, the §19.7 first sentence and the §32.2 mirror.
3. **Revision 10 row 1:** its subject-rollback sentence is replaced by the draft's §5.1 text, word for word (SD-250 stay, SD-251 bar).
4. **SD-268 (c):** revision 11 row 3's coverage is read "in the state the review is admitted in", and its helper sentence's "in `X`'s fixed base frame" yields to it. SD-268 (a) and (b) are left to their owners.
- **Effect on older rows:** revision 10's W1, W2, W3 and T2 notes close, and row 4's (d) is reworded to the unchanged subject revision. Revision 11 row 2 (b) binds on A13's acceptance with no text change; `REREVIEW` is not built, so its members stay a disclosed fail-closed strand and the L10 disclosure lasts until the build. The §10.1-§10.2, §10.3, §15 and §29 ACCEPT rows read the amended catalogue text. The §0.3 R12 cost cell is read under row 2, per the recheck's N8. Catalogue §0.4 B3 stays under the DROP row.
- **Case labels:** the four `REREVIEW` cases and the post-amendment aggregate become `settled` only at acceptance. I propose keeping the interim companion as a history pin, with retargeting as the alternative.
- **Build status, where I departed from the draft:** the draft calls 7b-iii and 7b-iv "built: nothing" and their T4/T9-T24 rows "unexecuted", as of plan revision 211. Since then, gate-lift plan revisions 214 and 215 and SD-265 record them as built guarded partials, with gate-bound cells blocking. The revision 12 evidence cells cite that current record and say it is not re-verified.

**Tests or checks that read the changed files:**
- `tests/test_protocol_80_orchestrator_consolidation.py` loads the register's front matter with YAML and checks `workplan_id`, `protocol_version`, `status: accepted` and `implementation_handoff`. Those values are unchanged and the front matter parses. My first draft had a colon that broke the YAML; it is fixed.
- `.ssds/manifest.toml` scopes the Manual by its Part headings; no heading changed. Note that this changes the Manual's bytes inside the shadow ledger's declared scope.
- No test pins these files' blob hashes. Only docstrings mention the Manual and catalogue.
- Checks I ran: `git diff --check 53754860 HEAD` is clean, and YAML parses for both front matters.

**What I did not do:**
- No code, models, tests, PEM, release state or `dist/` changes, no push, no network, no real ledger.
- Revision 11's carried check notes A3 and A4 (row 3 wording) are not applied; they are flagged for the revision 12 check.
- The recheck's N8 suggestion (a pointer from catalogue §0.3's R12 cost cell to §19.5) is not added, because it is not accepted text.

**Answers:**
1. **Material findings:** one.
   - SD-266 (Q17/RQ-3, the same record item) decided the earlier-`LEGACY` frame case: such an acceptance may bind. But A13's catalogue §7.6 rule 5, applied verbatim as accepted, still ends "Whether any such earlier-tenure frame use should be excluded is not decided; … goes to the prospective-witness owner".
   - The rule's behaviour agrees with SD-266, since it doesn't exclude those acceptances. Only that sentence is now stale.
   - I left the accepted text alone and flagged it in revision 12 for a later wording fix through the amendment route.
   - The 7b-iii/7b-iv status drift above is a second, smaller point. I launched no agents.
2. **Realized results or gate evidence:** no. This was documentation only; I produced, ran and reviewed no realized results and prepared no gate evidence. I read existing build and check records only for their recorded status, without re-verifying them.
3. **Variants:** one, the accepted text applied once. My scripts checked anchor matches and verbatim matches against the reviewed blob; that was transcription checking, with no alternatives compared. Scripts are in `/tmp/claude-1000/a13-scripts/`.
