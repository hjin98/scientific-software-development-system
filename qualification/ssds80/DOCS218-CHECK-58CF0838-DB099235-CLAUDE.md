(Verbatim record, saved by the Claude subagent recording gate-lift plan revision 219: independent same-family check of the round-218 documents. Candidate: candidate 1 `58cf0838` PASS; candidate 2 `db099235` PASS. Author: Claude family (Anthropic; Opus 5.5 subagent). The body below, trailing blank lines aside, is unchanged from `scratch-l9-2026-11-20/round-218/check-docs-218-claude.md`, retained scratch that is not committed; its file names and relative links refer to that folder.)

Independent same-family check (Claude subagent, Opus 5.5) under HANDOFF-CHECK-DOCS-218.md. Governing SSDP 7.2.1, software-design (independent Review). I worked only in read-only clones `/tmp/claude-1000/chk-a13` (claude/a13-apply at 58cf0838) and `/tmp/claude-1000/chk-b13` (claude/b13-decided at db099235). No commits, no push, no network, no test suites. I ran the batch-13 model once.

**SERIOUS CHALLENGE: none.** The inherited ones stay open and neither candidate decides them: SC-L9T1-1, SC-F1 with SD-222, SC-GP-R1, SC-7BI-S23-PLAN-WRITE-1 and SC-G2.

---

## Candidate 1: A13 applied, G2 revision 12 proposed (58cf0838 above 53754860) — **PASS**

**Blockers: none.**

**What I checked against the authority (item 145: SD-263, SD-268 (c); proposal blob 1c8ba3f1 at b2dbaeda):**
- **Base blobs.** The Manual and catalogue at 53754860 are exactly the blobs A13 bound (38f75696, 90bf3eae). The draft file differs from 1c8ba3f1 only in its header lines.
- **Verbatim application.** A script extracted all 19 proposed passages from blob 1c8ba3f1 and compared them, whitespace-normalized, with the applied files. Every one is present after the change and absent before it:
  - A13.1 (a)-(d)
  - A13.2 (a), (b), (d)
  - A13.3 (b)
  - A13.4 (a), (c)
  - A13.6: B3, §19.7, §29.7
  - A13.7 (both)
  - A13.8: Manual and catalogue
  - A13.9
  - A13.10 (Manual)
- **"Same text" mirrors, checked by diff.** The catalogue §19.7 sentence carries no tag, as the draft says. The catalogue §29.7 row and the §15.1 `BLOCKER` row match the Manual's.
- **Placement.** Every hunk in both files is at an A13 anchor or a lifecycle line; nothing else changed. The `REREVIEW` row sits after `REVALIDATE(x)`, and the new §32.2 bullet sits after **Units.** No stale wording remains ("on legacy bytes", "the cutover gate", "discharges it (§10.4)" and others: 0 hits). The two remaining "fresh acceptance and gate" hits are consistent:
  - the §0.3 R12 cell, which revision 12 reads under SD-253;
  - §31.6 (O), which is D1/D2 only.
- **Lifecycle lines.** They follow §6 and A11's form:
  - `amendment_a13` is placed after `amendment_a11`.
  - The `amendments_accepted` entry names proposal blob 1c8ba3f1 and Manual blob 38f75696.
  - The STATUS paragraph follows A11's form, and the record it cites, `A13-RECHECK-B2DBAEDA-CODEX.md`, exists.
  - `active_serious_challenge` is unchanged.
  - The catalogue front matter is unchanged, and §6 requires no change there.
- **Revision 12 rows.**
  - Row 3's replacement text is word for word A13 §5.1, and the sentence it replaces is the one A13.5 quotes.
  - Row 1 matches §5.2, row 2 matches §5.3, and row 2 (b)'s "binds, no text change, not built" matches §5.4.
  - Row 4 states SD-268 (c) exactly and leaves (a) and (b) with their owners.
  - I found nothing undecided added to the dispositions.
- **Hygiene.** `git diff --check` is clean, and both front matters parse as YAML.

**The author's three points:**
- **(i) Rule 5's "is not decided" sentence against SD-266.** Keeping the accepted text verbatim is right: SD-263 accepts A13 as reviewed, and editing it would be an unaccepted amendment. The flag is prominent in revision 12. Two refinements:
  - The sentence is only partly stale. SD-266 decides the earlier-`LEGACY` case. Rule 5's wording ("admitted while `s` was not `NATIVE`") also covers an earlier `UNGOVERNED` period, which SD-266 does not name. That case looks unreachable today, because rollback from an ex-`UNGOVERNED` stay is refused (SD-228, provisional on SC-L9T1-1). I did not verify reachability. The later wording fix should therefore narrow the sentence, not delete it.
  - Row 1 binds rule 5 "as the catalogue reads at e6dcdf29", so the stale sentence binds through the register until that fix. An "as read under SD-266" note in row 1 would close the window without editing accepted text; SD-266 is decided, so this adds nothing undecided. Leaving it as the routed flag is also acceptable. This is a choice for the check.
- **(ii) The inline tag kept on catalogue §15.1.** This is acceptable. It is the literal reading: the draft says the catalogue row "takes the same text", and contrasts that with "(without the inline tag)" for §19.7. It is a style inconsistency only, since no other catalogue line has inline amendment tags. Either choice is acceptable, and none blocks.
- **(iii) Citing the current build record instead of the draft's "built: nothing".** This is correct. Gate-lift plan revisions 214, 215 and 218 and SD-265 record 7b-iii and 7b-iv as built guarded partials, with gate-bound cells blocking. Revision 12 qualifies these as "not re-verified". This is status, not a decision. One refinement: the evidence cells say "recorded built" for T15 and T16 without the limits those builds disclosed. Revision 214 says T15's wait after a loss can be permanent; revision 215 says T16's rollback while the old manifest is quarantined is not isolated, and that T7's continuity legs stop at earlier boundaries. I suggest "recorded built with its disclosed limits".

**Notes:**
- **N1: an owed item missing from revision 12.** SD-236 (item 142) says "S-10 item 8's wording ... is reconciled at the next G2 workplan revision". Gate-lift plan revision 191 lists it as owed. The register mentions neither "S-10 item 8" nor SD-236 anywhere, so neither revision 11 nor revision 12 reconciles it, and revision 12's "Still open" and "Flagged" lists do not carry it. It is decided material, so listing it adds nothing undecided. It is not one of the handoff's criteria, so it does not block.
- **N2: A3 and A4.** Leaving them unapplied is right; they are check notes, not decisions. A4's rebase case is effectively answered by row 4 together with SD-268 (a): coverage is read in the admitted state, and the base-frame helper wording yields. A3 stays carried.
- **N3: row numbering.** "Rows 1-3 below are its §5.1-§5.3" reads as an ordered mapping, but the table order is §5.2, §5.3, §5.1. This is editorial.

---

## Candidate 2: batch 13 decided form, proposed A14 (db099235 above 53754860) — **PASS**

**Blockers: none.**

**What I checked against SD-261, SD-262 and Repair 1 (dd7be1bf, blob 1d025200, which is the blob at 53754860):**
- **The diff against blob 1d025200** shows only the changes the "Decided form" table lists.
- **No option-B or conditional residue.** A sweep of everything above "Decided form" finds no "C75-A", "C76-A", "if selected", "Under A/C", "optional" or "proposed extension". The only hits are the status and choices lines that record the decisions.
- **SD-261 is stated exactly:**
  - every new `/4` result carries the slot, an empty inventory included;
  - an omitted, `NONE` or narrative-only slot is INCOMPLETE, refusing every passing judgment and principal decision in the request;
  - unqualified ACCEPT needs coverage witnesses over `P(H,T)`, with the reviewing witness's request and task exemption and its gaps kept visible;
  - unknown coverage permits at most QUALIFIED, capped at `P`, and GATE never discharges provisionally;
  - unknown is never shown as zero; an old absent slot is read as unanswered or unknown, never retroactively INCOMPLETE; no `MIGRATE`; earlier systems and F1 are unchanged.
- **SD-262 is stated exactly:**
  - Review route: an independent passing subject-triple review, independent under §5.10 (f) of the subject's authors and the asserter, with RECOVERED, NOT_APPLICABLE or RECLASSIFY evidence.
  - Human route: through the existing question route, with a separate earlier `ANSWER`, typed root and target dispositions, non-authorship of both subject and asserter, and the gate holder unable to relax a gap inside the same decision or request.
  - The two routes are the only ways an entry's effect is lowered or cleared.
  - The §8.3 step 6 departure is recorded as accepted.
- **C76-C is integrated without widening.** The human-route rule text is unchanged from Repair 1's option C wording, apart from the listed cross-references.
- **The model keeps the decided reading and refutes the options not chosen.** My one run reproduced the author's result: 137 cases, 177 evaluations, 18 wrong readings, no failures. The not-chosen readings are refuted as follows:
  - **C75 B** (`c75_b_trigger_only`) by 6 cases: three untriggered `result_*` cases and three gate coverage cases.
  - **C76 B** (`self_relief`) by 2 cases, one of which has only `independent_of_asserter` false, so the exact asserter-self-relief reading is discriminated.
  - **C76 A without C** (`review_only_a`) by 2 human-route positives.
  - **`retroactive_incomplete`** by `result_old_absent`.
  - The removed C toggle (`option_c_enabled`) no longer gates the human route.
- **Direct probes:** a typed empty inventory on `/4` is CONFORMANT; `[]` and `{}` on `/4` are INCOMPLETE; on `/3` any value is READ_AS_RECORDED.

**The three open questions:**
- **Q1 (who the "stakeholder" is on the human route): real, not settled by the SDs.** Batch 13's option C text says "policy-authorized authenticated human owner/stakeholder" (round, the S-36 options table and the C76 digest). SD-262 paraphrases it as "the policy-authorized owner or the stakeholder". The operative text already takes option C's conservative reading, that policy authorizes both. Only the stakeholder can loosen it.
- **Q2 (companion texts for §13.6 and catalogue §16.6 not drafted): real and not settled by the SDs, but it is owed drafting, not a question.** For acceptance to be applied verbatim as A13 was, these texts should be drafted and put in front of the Codex review. Otherwise the application step writes unreviewed text. This was carried over from Repair 1, which passed with it, so it does not block; it bears on readiness for acceptance.
- **Q3 (`/4` wire schema, reason codes, the SD-211 content-ref transport and join, any no-strand guarantee needing its own §10.2 decision): real, and correctly left to 7b-0 detailing and a later decision.**

**Notes:**
- **N1: an unlisted wording change.** The decided form dropped "for disputed or stranded entries" from C's former preamble. The operative rule was already unrestricted, and SD-262 states no restriction, so nothing widens. But the change table's "only these wordings changed" should list it.
- **N2: what "empty" means.** In §13.5, "Absent, null, empty, `NONE` ... are `INCOMPLETE`" means an untyped empty value. In the model that is `[]` or `{}`, which is distinct from the typed empty inventory SD-261 admits. "An untyped empty value" would be clearer. The boundary between an empty or partial untyped value (INCOMPLETE) and a malformed typed shape (schema refusal, §27.2) is fixed only by the model's `slot_shape`, so 7b-0 should state it. This predates the decided form.
- **N3: an unsourced characterization.** "On the options as Repair 1 states them" matches the round's line 3178, but not item 145's own text. It is harmless.

---

**Evidence executed:**
- Read: item 145; A13 blob 1c8ba3f1 in full; the CLAUDE-A13-APPLICATION report; the diffs of all changed files in both candidates.
- Ran the verbatim-extraction script (in my session scratchpad, `s/chk.py`), which matched all 19 passages, and checked §5.1 against row 3.
- Checked: residual-wording greps; register and plan greps for A3/A4, S-10 item 8 and SD-236; plan revisions 214, 215 and 218; round S-36 and the C76 digest; the model's `slot_shape`, `result_status` and refutation map.
- Ran `git diff --check` on both candidates (clean) and parsed both front matters as YAML.
- Ran the batch-13 model once (load 3.29), plus four `result_status` probes in the same process.

**Not examined:**
- The content of the A13 recheck and review records.
- A line-by-line comparison of batch 13's S-35 population text with SD-261's reference to it.
- The full `run_models.py`, any test suite, and the 7b-iii/7b-iv code.
- Whether the earlier-`UNGOVERNED` case under rule 5 is reachable.
- The round file's YAML.
- The catalogue §10 and §15 register rows beyond what revision 12 states.

**Answers:**
1. **Material findings:**
   - No blockers and no SERIOUS CHALLENGE.
   - The substantive findings are Candidate 1's N1 (SD-236's S-10 item 8 reconciliation is owed and missing from revision 12) and its point (i) refinement: rule 5's sentence is stale only for `LEGACY`, the `UNGOVERNED` residual is unverified, and the stale sentence binds through row 1 until fixed.
   - For Candidate 2, Q2 (companion texts) matters for acceptance readiness.
   - I launched no agents or tools beyond local scripts and the one model run.
2. **Realized results or gate evidence:** none produced, run or reviewed; this was document review only. Null envelope:
   - Examined: the two candidates' document diffs against the stakeholder decisions, and the batch-13 design model (a bounded thought experiment, not realized results, not gate evidence).
   - Not examined: any ledger, code or test outputs, or build records beyond the plan's recorded status.
   - Materiality basis: the handoff's acceptance criteria.
3. **More than one variant:** no. One review pass per candidate, with no selection among alternatives. The model's 18 wrong readings are the candidate's own built-in refutation readings; I executed them, but they were not variants I chose between.

I relied on no accepted D1/D2 authority for a consequential judgment, so no tension search was owed.

**Paths:**
- Clones: `/tmp/claude-1000/chk-a13`, `/tmp/claude-1000/chk-b13`
- Scripts and extracted blobs: `/tmp/claude-1000/-home-samjin-agent-skills-scientific-software-development-system/b40e5782-cd76-4a02-a1d4-96922b498644/scratchpad/s/`
