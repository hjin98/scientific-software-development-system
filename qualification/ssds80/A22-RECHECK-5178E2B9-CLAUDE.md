> **Filed check record.** Same-family recheck of amendment A22 revision 1 at `5178e2b9`. Verdict: **NO-PASS**, one blocker (R1-B1), repaired in revision 2. Copied verbatim from scratch below this line.

# Narrow recheck of amendment A22 revision 1 (Claude, same-family D3 checker)

**Verdict: NO-PASS, one blocker (R1-B1).** One sentence repairs it. It comes from the wording I recommended for B2. The first check's B1 and B3 are closed. B2 is closed except for this gap. No SERIOUS CHALLENGE.

Candidate: `5178e2b9`, diffed from `4a0a6b98`. The first check is filed verbatim. Every quoted old text in E1 to E7 occurs once, in the right file. **M** = Manual, **C** = catalogue, **R** = G2 register.

## Blocker

**R1-B1. "Inside" has no answer for a judged unit the work deleted. Owner: the draft, §3 and E3.**

E3 now says "the containing unit resolves there and its region holds the unit's". A deleted unit has no region.
- **Such units are in `W`.** `_scope_units` keeps a unit "the work deleted" while it is still declared (`judgment.py` l.77-79, l.96-98).
- **The text can be read two ways.** The region test is either vacuously true or false.
  - The repository's own region test reads an absent region as not contained (`TreeView.region_contains`, `view.py`), and a builder would likely reuse it.
  - Today's helper counts the unit, by membership (`TreeView.inside`).
- **An ordinary history reaches the gap.** A part deletes a section of a composite. Another plan then removes the section's dead declaration. The composite's bytes, terms and semantic declarations are unchanged, so its revision is too. The judged unit no longer exists, so only the composite's entry could cover it.
- **If it reads as false:**
  - the result is "not reviewable" after a change that altered no content, and the principal is asked, by the narrow exit §3 describes;
  - if F-A22-3's repair puts the same reading in the shared helper, Admission refuses a part or item review that covers a deletion through its composite, which it accepts today. That contradicts the draft's "Containment coverage … unchanged";
  - if the helper isn't repaired, "reviewable" and Admission disagree, and §3's "holds exactly when" is false.
- I2 doesn't settle it. SD-268 (a)'s owner already treats deleted content separately (`same_work_content`, item 4), so a separate clause is in keeping.

*Smallest repair*, in §3 and E3: add "a unit whose terms resolve to nothing there is inside a composite that resolves there and has it as a member". A composite's terms cover its members' terms (C §1.4 rule 2), so content that comes back inside a resolving composite moves its revision. This does not readmit the bad case, where the member resolves and the container doesn't. Add one cell: a deleted member whose declaration is later removed is reviewable, and answered by the composite's entry. F-A22-3's repair should carry the same clause.

One residual for that cell's author: a composite with several terms, one of them unresolved, could keep its revision when a member under that term comes back.

## Were the first check's blockers closed?

| Blocker | Closed? | Why |
|---|---|---|
| B1, edits | Yes | E6 and E7 fill both closed lists. E3 owns the waiver and the `/4` limit, and E1, E2, E4, E6 and E7 point to §13.7 |
| B2, rationale | Yes, except R1-B1 | Both histories are stated. The unresolved container is excluded in the rule and recorded as F-A22-3 |
| B3, carried review | Yes | §3, E3 and S-47 cover it; A22-9 and its mutant discriminate it; §6.1 says what the prototype lacks |

Read together, E1 to E8 don't contradict each other or the unedited text I checked: M §10.2, §10.3, §15.5; C §10.2 to §10.4, §13.7, §15.5.

## The four places to look hardest

- **A deleted or absent judged unit:** R1-B1.
- **A composite whose own terms don't resolve:** right. It covers no member. If it is itself in `W`, an entry on it still counts, by "is", and any resolving member the work changed must be covered separately.
- **The `REFUSED` sentence:** it matches C §10.4 and contradicts no edit. But the build doesn't do it. With a standing objection naming no part, the item-level `REVIEW` is not derived (pinned: `test_rereview_slice0_probe.py` l.371-372). See N2.
- **The `/4` limit:** it closes the gap. "On `/1` to `/3` nothing changes" also settles the brief duty. See N3 for "and later".
- **The carried review when not reviewable:** right. The objection that makes it owed also makes route 4 apply, so the item has a route. "The decision already open" is loose: that chain can also be awaiting an amendment or a partition's work.

## Evidence wording and counts

Checked against the four logs:
- **The counts are right.** The author ran seven cells in nine executions. The check ran eight executions, two of which failed and were replaced.
- **§6.1's table and the schema 2 statement are right.** F-A22-3 says only what was observed or read.
- Three sentences in §3 say more than that. See N1.

## Does Q-A22-1 state the real cost? Not yet

It calls §3's unowned output "its known cost", as if there were one, and leaves the reader to look it up. Suggested text, before it is put to the stakeholder:
- a later byte change to content a part wrote outside every unit no longer holds the item, and no review covers it;
- in the rare non-reviewable case the principal must re-partition or amend. The re-partition exit seen to work needed an attested human reviewer. One that edits the content reopens the old part.

## Notes

- **N1. Wording in §3.**
  - "Because the absorbed content's author is unknown" was my reading, not an observation. The log shows only that `review` was unmet.
  - In the exit that reached `DISCHARGED`, an attested human also answered the new item-level review. Say so in §3 and A22-4.
  - Unowned content is "never in `W`" is too strong: it is in `W` when the write scope names `ssds.unclassified` (`judgment.py` l.81).
- **N2.** Say that the `REFUSED` sentence restates C §10.4 and asks for no build change. Otherwise S-47's "REPLACE" could be read as asking the builder to flip the existing pin.
- **N3.** E3 says "`ssds-rules/4` and later"; the header and S-47 say `/4` only. Use one. "Later" binds systems that don't exist yet.
- **N4.** "The part's discharge predicate … unchanged" holds for the rule. F-A22-3's repair would change what the shared helper returns for a part's review too, on `/4`. Say that where the claim is made.

## What I did, and the four required answers

Reading only. I ran no test or probe this round, and edited no repository.

1. **Material findings:** R1-B1 and N1 to N4. I launched no agents.
2. **Realized results:** I reviewed them; I produced none. Null envelope: I reread the author's two logs and my two, against §3, §6.1 and §8. Not examined: the deleted-member history at run time; whether an unresolved container can get through conformance; and everything in the draft's own "Not examined" list.
3. **Variants:** none evaluated this round. Earlier runs are counted in the first check and in the draft.
4. **Accepted D1/D2 authority:** none relied on; the question is D3/D4. I searched C §1.4, §1.5, §10 and §13.7, M §5.10 and §10, I2 and the register for tensions with the new wording. I found I2's silence on deleted units (R1-B1) and the built `REFUSED` behaviour against C §10.4 (N2). I did not search unfiled scratch.
