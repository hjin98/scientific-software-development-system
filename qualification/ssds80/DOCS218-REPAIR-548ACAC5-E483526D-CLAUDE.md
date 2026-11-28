(Verbatim record, saved by the Claude subagent recording gate-lift plan revision 219: author repair answering that check's notes. Candidate: `548acac5` above `58cf0838` (G2 revision 12); `e483526d` above `db099235` (A14). Author: Claude family (Anthropic; Opus 5.5 subagent). The body below, trailing blank lines aside, is unchanged from `scratch-l9-2026-11-20/round-218/CLAUDE-REPAIR-DOCS-218.md`, retained scratch that is not committed; its file names and relative links refer to that folder.)

**SERIOUS CHALLENGE: none.** The inherited ones stay open and undecided: SC-L9T1-1, SC-F1 with SD-222, SC-GP-R1, SC-7BI-S23-PLAN-WRITE-1, SC-G2.

Both candidates are repaired and committed in my own clones. Nothing is pushed; the main repository, `PROTOCOL-RELEASE-STATE.yaml`, product code and tests are untouched, and no network was used. Accepted Manual and catalogue text is unchanged. Governing SSDP 7.2.1.

**Correction to the check's point (iii): it mixes up test numbers.** Each 7b part numbers its tests separately.
- The permanent-wait limit in revision 214 belongs to 7b-iii's T15. Revision 12 does not cite that test; its row 2 cites 7b-iv's T15.
- The continuity-leg limit in revision 215 belongs to 7b-iv's T7. Revision 12 cites 7b-i's R4/T7.
- 7b-iv's T15 has no remaining limit of its own: its route gap, F-REVAL-1, was repaired at revision 215.

I applied the "recorded built with its disclosed limits" wording and gave each limit to the part it belongs to, rather than copying the check's attribution.

## Commits
- `claude/a13-apply`, clone `/tmp/claude-1000/a13-r1`: **548acac5**, above 58cf0838. It changes only `workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md`.
- `claude/b13-decided`, clone `/tmp/claude-1000/b13-r1`: **e483526d**, above db099235. It changes only `qualification/ssds80/PROPOSED-MISSING-RECORDS-AMENDMENT-DRAFT.md`.

## Candidate 1: G2 revision 12
- **N1 (done, as new row 5).** SD-236 and S-10 item 8 together fix the wording, so it did not need to go on the open list.
  - The test docstring confirms the defect: production's admission check read only the "result-only" templates, which left out template 4.
  - Row 5 reads item 8 with SD-236's own sentence. For a co-submitted `TASK_RESULT` without a candidate, template 4's `INCOMPLETE` refuses the request's passing judgments and principal decisions alone (`CONFORMANCE_RESULT`, bytes retained, R31). The result is admitted with its `INCOMPLETE`, and results with a candidate are unchanged.
  - Evidence: `NineOwedSlot` and the settled case `pem_unavailable_only_while_unreadable`, recorded built at gate-lift plan revision 190 (`4f568303`), not re-verified.
  - The S-10 draft itself is not edited. An "Effect on older rows" bullet says the S-10 block's §16.11, §8.3 step 7 and §14.3 rows read item 8 as row 5.
  - The sources, header, front matter (`revision_status`, `revision`) and revision entry now name SD-236 (item 142), and the revision has five rows instead of four.
- **Point (i) (done).** Row 1 gains an "as read under SD-266" note on rule 5's last sentence.
  - The earlier-`LEGACY` case is decided: allowed.
  - The earlier-`UNGOVERNED` case stays as written; its reachability is not examined.
  - The flagged item now says the sentence is stale only in part, and routes its narrowing (not its deletion) through the Manual's amendment route.
- **Point (iii) (done, with the attribution correction above).**
  - Row 2's and row 3's evidence cells say "recorded built with its disclosed limits", citing revisions 211, 214 and 215.
  - Row 3 names 7b-iv's T16 limit (no isolated contrast while the old manifest is quarantined) and 7b-iii's retained-identity disclosure.
  - The "Where they are built" bullet lists every limit from revisions 214 and 215 and says the T-numbers are per part.
- **N3 (done).** The mapping now reads: rows 1, 2 and 3 are A13 §5.2, §5.3 and §5.1, in that order.

## Candidate 2: batch-13 decided form
- **Q2 (done).** A new section, "Proposed companion texts (Manual §13.6, catalogue §16.6)", marked PROPOSED.
  - Manual §13.6 gets one appended paragraph stating SD-261's requirement on `/4` and saying earlier schemas are unchanged.
  - Catalogue §16.6 takes the Manual's item-1 and Rules replacements word for word; it is identical to Manual §16.6 today, which I verified by diff.
  - The `classes(H,T)` term and the paragraphs around it are proposed for catalogue §16.6. The draft gives them no placement, so whether the Manual also carries them is left to the review.
  - The "Before build" line now points to this section.
- **N1 (done).** A change-table row lists the dropped "for disputed or stranded entries" preamble. Nothing widens: the operative rule had no such restriction, and SD-262 states none.
- **N2 (done).** §13.5 now says "an untyped empty value".
  - The §27.2 paragraph says the boundary is fixed today only by the model's `slot_shape`, and 7b-0 detailing must state it.
  - In `slot_shape`, these count as unanswered: absent or null, `''`/`[]`/`{}`, a bare narrative reference, or a general `NONE` reason. Every other non-exact value is a schema refusal, including a partly filled typed inventory.
  - So "partial" untyped values are not INCOMPLETE in the model, contrary to the check's phrasing. I flag it for the review.
  - Open question 3 and the change table record this.
- **Q1:** left open, unchanged.
- **Open question 2 is rewritten.** The texts are now drafted. Left to the review:
  - whether the Manual also carries the missing-class term;
  - whether catalogue §13.6's table needs a mirror of the Manual §13.6 sentence.

## Model run
One run, load average 4.34, using `/tmp/claude-1000/ssds-runtime-20261115/bin/python -B` from `qualification/ssds80/models`. Result: 137 cases, 177 evaluations, 18 wrong readings, no failures, `OK`. This is unchanged, since I did not edit the model.

## Answers
1. **Material findings.**
   - The check's point (iii) attribution error is the only material one.
   - Two notes for the reviewer:
     - The `slot_shape` boundary: the model makes a partly filled typed inventory a schema refusal, not INCOMPLETE.
     - The draft's "no owner may remain with the old all-slots-narrative exception": catalogue §13.5's general opening sentence still lists narrative and `NONE` alternatives for every slot. Only the Manual §13.5 text exempts this slot explicitly. I did not change it, as it is out of scope.
   - I launched no agents. The only tools were local scripts and the one model run.
2. **Realized results or gate evidence:** none produced, run or reviewed; this was document repair only. Null envelope:
   - Examined: the two candidate documents, item 145, SD-236 (item 142), the S-10 draft's item 8, gate-lift plan revisions 190, 191, 211, 214 and 215, the 7b-iii and 7b-iv repair records, `NineOwedSlot`'s docstring, the model's `slot_shape` and `result_status`, and the batch-13 model (a bounded thought experiment, not realized results).
   - Not examined: any ledger, build code or test outputs.
   - Materiality basis: the handoff's points.
3. **More than one variant:** no.
