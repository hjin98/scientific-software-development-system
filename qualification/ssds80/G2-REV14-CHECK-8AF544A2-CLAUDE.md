Verbatim report of the Claude same-family check of G2 workplan revision 14 at 8af544a2; NO-PASS on B1; repaired at f42bbdfe. AI-asserted.

# Same-family check: G2 workplan revision 14, proposed (Claude, Opus 5.5)

Governing SSDP 7.2.1. Independent same-family check. It is not a Review, an acceptance or build authority.

- Candidate: `8af544a2` on `claude/g2-rev14`, base `e5383ffe`. Only `workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md` changed, blob `2b8e0875` (confirmed).
- Clone: `/tmp/claude-1000/check-g2-rev14`, read only, nothing committed.
- Sources at `e5383ffe`: Manual blob `008927f0`, catalogue blob `e47204c9` (both confirmed; the candidate changes neither); Stage S round batch 13 (l.3174-3360); the A14 draft (header, §16.6, companion texts, "Before build", "Decided form"); stakeholder record SD-255, SD-257 to SD-262, SD-272; the register's §4.2 format, §5.6 and revision 13's block; `models/missing_records_gl.py`; `orchestrator/src/ssds`.
- I reconstructed the rows from the sources first. I read the author's report last.

## Verdict: NO-PASS (one blocker, B1; small textual repair)

No SERIOUS CHALLENGE. A14 as applied is not contradictory or unrealizable on anything I checked. Its leftovers ("proposed", "this draft", `GapRef`) are wording only. `GapRef` is described inline ("the strictly earlier result/entry identity"), and its meaning is the grammar's `Resolution.gap` pair.

## Blockers

### B1: `PEM_UNAVAILABLE` and "a typed `NONE` reason" are put on the unanswered side, against the model's `slot_shape` that row 4 names as today's only fixer of that boundary

- **Workplan l.731-732:** "`missing_records` takes no general `NONE` reason, `PEM_UNAVAILABLE` included."
- **Workplan l.667-669 (reconciliation 2):** "Absent, null, an untyped empty value, a general `NONE` reason, a typed `NONE` reason and a narrative-only reference are all unanswered disclosures, `INCOMPLETE`".
- **What they contradict:**
  - The register's own S-10 §13.5 slots row (l.325) makes `PEM_UNAVAILABLE` "the memory slots' only `NONE` reason, beside the general slots' `NONE_FOUND`, `NONE_MADE` and `NOT_APPLICABLE`". So it is not a general `NONE` reason. `orchestrator/src/ssds/ledger/schema.py:326-327` agrees: `GENERAL_NONE_REASONS` and `MEMORY_NONE_REASON` are separate.
  - Row 4 (l.766) and the decided form's §27.2 paragraph read as unanswered only "absent or null; an untyped empty value ...; a bare narrative reference; or a general `NONE` reason. Every other value that is not the exact typed form is a schema refusal". They say this boundary is "fixed today only by the design model's `slot_shape`".
  - I ran `slot_shape`. `{'none': 'NONE_FOUND'}` gives `UNANSWERED`, and `{'none': 'PEM_UNAVAILABLE'}` gives `SHAPE`, a schema refusal.
- **Why it matters:** l.731-732 calls `PEM_UNAVAILABLE` a general `NONE` reason. Read with row 4, that makes it a readable unanswered disclosure (`INCOMPLETE`), not a schema refusal. Reconciliation 2 lists "a typed `NONE` reason" as a second item beside the general one, which invites the same reading. That is a binding-text classification that A14 does not state and the model contradicts. Row 4 itself says unanswered versus schema refusal is a material distinction, owed to the `/4` wire schema.
- **Repair:**
  - At l.731-732, say that a general `NONE` reason (`NONE_FOUND`, `NONE_MADE`, `NOT_APPLICABLE`) is an unanswered disclosure (row 4). `PEM_UNAVAILABLE` is the memory slots' reason and is not part of this slot's form; the model's `slot_shape` reads it as a schema refusal, and 7b-0 detailing states the boundary.
  - In reconciliation 2, either drop "a typed `NONE` reason" as a separate item, or gloss it as the general enumerated reason, as catalogue §13.5's exception does before its colon.

## Notes

- **N1. Locator, l.733 and l.765.** "The Rules' first two sentences" is A14's replacement instruction: in the draft's §16.6, "Replace the first two sentences of Rules". As applied, the replacing text runs from "Agents and machinery may request a gate" through the `REJECT`/SD-258 sentence. Today's first two sentences, read literally, are the unchanged synthesis and `INADEQUATE` sentences. Say "the Rules text A14 substitutes for the former first two sentences (to the SD-258 sentence)".
- **N2. The human-route flag, l.718-720.** I grepped `orchestrator/src/ssds`. The generic path is built:
  - `HUMAN_QUESTION` derives a `REPORT_QUESTION` attention (`derivation/attention.py:138`).
  - An `ANSWER` must carry `fields.content_ref`, and every other outcome must omit it (`attention.py:161-176`; Admission step 1, `admission/engine.py:1239`, R185).
  - The answer's content digest is reachable (`admission/checks.py:407-409`).
  - The predicate is active on `/3` and `/4` (`attention.py:102-105`; `JOINT_FIXTURE_SYSTEMS = {ssds-rules/3, ssds-rules/4}`, `ledger/schema.py:24-27`). This is L8m, gate-lift plan revision 173.

  What is not built: nothing in `src` names `MISSING_RECORD_QUESTION`, `MISSING_RECORD_DISPOSITION` or `missing_records`, apart from `derivation/gate_core.py:154`'s placeholder `{"state": "UNIMPLEMENTED", "owner": "SD-255", "coverage": "UNKNOWN"}`. The typed question/answer join, policy owner/stakeholder authorization and the two-sided non-authorship check are also unbuilt. The flag can say this instead of leaving it unverified. Separately, the S-18/S-19 row's "real answers still unbuilt" (l.361, revision 8) has been stale since L8m. That is pre-existing, outside this revision, but row 2 relies on that row.
- **N3. 7b-0 detailing.** `HUMAN_QUESTION`'s envelope target grammar is `units|records` (`ledger/schema.py:555`), while `MISSING_RECORD_QUESTION` carries a subject-triple `Target` in `refs`. This is realizable, because the envelope can target the gap's records, but 7b-0 must state which envelope target the question uses.
- **N4. SC-GP-R1's closure condition (l.23, l.95, l.704, l.1055).** Batch 13 says "SC-GP-R1 remains open until its owner amendment and reviewed register disposition". The revision says it closes only once the rows are accepted and the source is built and qualified. That is stricter and harmless, since nothing it blocks is named. But it differs from the owner text and from the register's own precedent: revision 13 resolved SC-7BI-S23-PLAN-WRITE-1 "at the register" on acceptance. Either cite why it is stricter, or split it: "answered at the register on acceptance; open as a build obligation until 7b-0 is qualified". The author's report notes this, but the workplan does not.
- **N5. Small fidelity drifts in the row summaries.** The rows adopt "as A14 states the catalogue text", so the applied text governs, but the summaries would read better exact:
  - Row 2, "neither reopened nor superseded": the Manual says "neither reopened nor silently superseded".
  - Row 2, "Admission checks only structure": catalogue §13.5 also lists existence, authorization and target compatibility for `RECOVERED`.
  - Row 2's witness sentence is singular. The catalogue allows "Multiple witnesses may jointly cover the population" and adds the carry-population target-local disposition requirement.
  - Omitted, though covered by the reference: `RECOVERED`'s evidence requirement ("a URI or digest alone is not recovery"); distinct roots for the same artifact; the refused co-submission cycle; revalidation recomputing the population; the human route's "same person may act earlier only if independently eligible" and "No answer here ends a separate objection ... or guarantees gate discharge"; the Manual's class-retention and proposed-continuation rules; "Any result author ... can raise the gap".

  None changes a rule, because the rows cite the applied text. If "The rows state the mechanism" (l.658) is meant to make the summaries self-sufficient, these should be added.
- **N6. "Applied word for word" (l.655).** The decided form records that one drafting-note sentence was not applied (N3 of the `a49431af` check). `d6af2586` then changed the catalogue's "below" to "above". The workplan names `d6af2586`, but "word for word" should say "with the decided form's recorded non-application of its drafting note".
- **N7. Case names (l.763-766).** The rows cite cases without the model's `mr_` prefix, for example `shape_*` against `mr_shape_*`, and `conflict_no_latest_win` against `mr_conflict_no_latest_win`. Every cited name resolves with the prefix; the wrong readings are unprefixed and all exist. Consider stating the prefix once.
- **N8. Model counts confirmed.** I ran the decided form's command (`python3 -B`, the case module only). Result: 140 cases, 182 evaluations, 19 wrong readings, 42 refutation pairs, no failures. That matches l.755-756. `all_slots_narrative`, `c75_b_trigger_only`, `self_relief`, `review_only_a` and `retroactive_incomplete` are wrong readings.
- **N9. Historical blocks left as written.** l.493 and l.597 still say SC-GP-R1's "amendment text owed" and "S-38's register rows owed". This matches the precedent that earlier revision blocks keep their own time: revision 12's "SD-260's Stage S row owed" also stands. I am not asking for a repair.
- **N10. Outside this file.** `models/run_models.py`'s comment "A14 still proposed", which the author noted, and the Stage S round's "S-38's register rows stay owed" are left alone. That is correct while the rows are only proposed.

## Falsification items, answered

1. **Coverage.** All four S-38 rows appear, in S-38's order (l.763-766). Each has catalogue/Manual owner sections, behaviour and "Real-owner acceptance owed after the 7b-0 build". Each acceptance list carries S-38's list in full. Additions, each traced:
   - row 2's end-to-end resolution or disclosed wait comes from A14's "Before build";
   - row 3's SD-257 unexecuted cells come from S-38's closing paragraph;
   - row 4's "named acceptance cell, not met by selecting `/4` alone" comes from the decided form's §27.2 paragraph.

   No material A14 obligation is missing from the rows read with their "as A14 states" anchor (N5). The only obligation added beyond A14 is B1's classification.
2. **Fidelity.** I checked all 14 reconciliations against the sources.
   - 1, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12 and 13 hold as stated. I checked catalogue §13.5's exception, the Manual §13.6 sentence, the decided form's "Not settled" item 2, `038ec5d7`'s hunks (no Manual §5, §3.6 or §27.2 text) and `d6af2586`.
   - 2 holds in substance, apart from B1.
   - 14 is a sound consistency reading of Manual §3.6: "a missing required field" is a schema refusal, so the slot must be a conformance requirement, not a schema-required field. It does fix a wire-schema property that row 4 otherwise leaves to 7b-0. It is consistent with A14, so this is not a finding.
3. **Authority.** No acceptance, check or build is claimed anywhere: front matter l.8 and l.12, STATUS l.87-95, l.640-642, §8 l.1042-1055. 7b-0's slicing is explicitly not decided (l.747, l.1055). SC-GP-R1 stays open (l.23, l.95, l.704, l.1055). The binding condition (a GPT-family check, a same-family check and the stakeholder's acceptance) is conservative.
4. **Lifecycle.** Front matter `status: accepted`, with a proposed newest revision, follows revision 5's and 7's precedent. `revision_status`, `revision`, `revised_date` (2026-11-29), STATUS "REVISION 14 (2026-11-29, proposed; not checked, not accepted)" and §8's "Revision 14 (2026-11-29; proposed; not checked, not accepted)" agree. `active_serious_challenge` gains SC-GP-R1, which it did not list at `e5383ffe`. The block layout mirrors revision 13's (Sources, Still open, Flagged, Effect on older rows, Where built, Evidence, table), with "Reconciled" added. The record items are right: SD-255 is item 144, SD-261 and SD-262 are item 145, SD-272 is item 146. The STATUS line widths, 109 to 118, are in range.
5. **The author's flags.**
   - Row 4's `READ` has no applied text: confirmed. Manual §3.6 and §27.2 are untouched by `038ec5d7`. The decided form's §27.2 paragraph is the only statement, "owned by batch 13". The register is the right home. The before/after-activating-`SCHEMA_MIGRATION` reading of "old/new" is consistent with Manual §3.6 and §27.2.
   - Content-contract leftovers: confirmed verbatim in catalogue §13.5 at `e47204c9` ("These are proposed retained-content contracts", "this draft does not claim it already works", "GapRef is the strictly earlier result/entry identity defined below"). They change no meaning (see the verdict).
   - `HUMAN_DECISION` `ANSWER` path: see N2. The generic path is built on `/3` and `/4`; the typed missing-record objects, join and eligibility are not.
   - N5 of `DOCS222-CHECK-C5245262-CLAUDE.md`: confirmed fixed at `0575c5ec`. At `c5245262`, l.8 read "gate-lift plan revisions 221 and 222". At `e5383ffe` it reads "at gate-lift plan revision 221 and accepted at revision 222". l.12 never carried it, and no "revisions 221 and 222" remains in the workplan.
   - Reach over `/4` work, the "gate §4.3" reading and the disposition forms are all reasonable. The §4.3 per-kind row (SD-35) exists at l.201. 7b-0's draft cites "C/R §4.3" (l.189, l.248). "ACCEPT with REPLACE" has precedent at l.573 (revision 12).
6. **Hygiene.** `git diff --check e5383ffe` is clean (exit 0). The anchors `#batch-13` (round l.3174) and `#decided-form` resolve. The cited files `DOCS218-RECHECK-F59E644A-52D062F8-CODEX.md` and `SSDS-8.0-G2-7B0-DETAILING-DRAFT.md` (§7b0-R1 at l.81) exist. The older rows named in "Effect on older rows" exist at l.164-361 (§13.3/§13.5/§13.6, §16, §4.3 per-kind, §8.3 validation order, S-9 outcomes, §3.1-§3.6, §27, S-18/S-19, S-22, §5.10). The only stale text found is pre-existing (N2's l.361; N9).

## Not checked

- I did not run the full `run_models.py`. I did not check that each cited case's computation exercises the behaviour its row claims; I checked names, counts and failures only.
- I did not compare every sentence of the applied catalogue §13.5 against the row summaries beyond N5's sample. I read the whole applied §13.5, §13.6 and §16.6 of both documents once.
- I did not read the full 7b-0 detailing draft, the gate-lift plan's revision 220-222 text, or the Codex records (`DOCS218-RECHECK`, the `e483526d` review) beyond what the decided form quotes.
- I ran no tests of the built `ANSWER` path. N2 rests on source reading.
- I checked no other repository file for staleness beyond N10.

## Required answers

1. **Material findings:** B1, a misclassification of `PEM_UNAVAILABLE` and of a "typed `NONE` reason" on the unanswered side, against the register's l.325, `schema.py` and the model's `slot_shape`. Notes N1-N10 are non-blocking. No agents were launched. The tools used were `git`, `grep`, `sed`, `awk` and `python3 -B`: the model's case module, and `slot_shape` probes on four values.
2. **Realized results or gate evidence:** none. This is a document check. I ran a design model, which is a bounded thought experiment and not a realized result (DS-001). I prepared no gate evidence, so there is no null envelope.
3. **Variants:** one. I evaluated no alternative variants.
