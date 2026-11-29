Verbatim author report of the Claude (Opus 5.5) subagent draft of G2 workplan revision 14 (proposed) at 8af544a2 (base e5383ffe). AI-asserted.

# G2 workplan revision 14 (proposed): author report (Claude, Opus 5.5)

Governing SSDP 7.2.1. This is author work. It is not a check, a Review or an acceptance.

## Identities
- Clone `/tmp/claude-1000/g2-rev14`, branch `claude/g2-rev14`, base `e5383ffe` (gate-lift plan revision 222). Not pushed.
- Commit `8af544a2d754726a3e24f3adfb8f1d32c44113d0`.
- Workplan blob `2b8e08759739584f2ee6ecedd129385608335151` (`workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md`). It is the only file changed: 156 lines added, 4 removed.
- `git diff --check e5383ffe` is clean (exit 0).
- Sources were read at `e5383ffe`: Manual blob `008927f0`, catalogue blob `e47204c9`, A14 draft blob `cfa23c93`, Stage S round blob `6ff241e4`.

## What changed
- Front matter: `revision_status` and `revision` lead with "revision 14, proposed". `revised_date` is now 2026-11-29. `active_serious_challenge` gains an SC-GP-R1 sentence saying it stays open until the rows are accepted and the source is built in 7b-0 and qualified.
- STATUS gains a REVISION 14 paragraph marked "proposed; not checked, not accepted".
- §4.2 gains a new block below revision 13's table. It is laid out like revision 13's: Sources, Reconciled to A14 as applied, Still open, Flagged for the check, Effect on older rows, Where they are built, Evidence, then the 4-row table.
- §8 gains a "Revision 14 (proposed; not checked, not accepted)" entry.

## The rows, one line each
1. **Typed shape and trigger.** Catalogue §13.5's exception, row and grammar shape, plus §13.6. Disposition: ACCEPT with REPLACE (SD-255, SD-261). The slot is required on every new `/4` `TASK_RESULT`, a typed empty inventory included. Absent, null, an untyped empty value, `NONE` and narrative-only values are unanswered, so the result is `INCOMPLETE` and every passing judgment and principal decision in the request is refused. Machinery fills provenance. The row also carries entries, descriptors and the five classes. Owed after the 7b-0 build: signed result admission and result-only conformance for every role and outcome, the negatives, and old-schema controls.
2. **Scoped roots and clearance routes.** The §13.5 rules, `P(H,T)`, witnesses and the human-route content contract. Disposition: ACCEPT (SD-261, SD-262). It covers:
   - target-local resolutions;
   - the review route, with §5.10 (f) independence from both the subject's authors and the gap asserter;
   - the human route (policy-authorized owner or stakeholder, SD-272), using a separate earlier `ANSWER`;
   - the currency departure from §8.3 step 6, conflicts without latest-wins, and the visible wait;
   - the finite population, and witnesses of kind `INVESTIGATE`, subject-triple `REVIEW` or `REVALIDATE`.

   Owed: S-38 row 2's real-owner list, plus A14's end-to-end resolution or a disclosed wait.
3. **The §16.6 exclusion, unknown coverage and projection.** §16.6 item 1, the Rules and the exact missing-class term; §4.3 is unchanged. Disposition: REPLACE (SD-255, SD-261). UNQUALIFIED `ACCEPT` is refused when `classes(H,T)` meets `{MATERIAL_UNCERTAINTY, BLOCKER}`, and separately when coverage is unknown or incomplete. QUALIFIED stays capped at `P`; `REJECT` follows SD-258. One projection serves both the renderer and Admission, the interim "not implemented" line applies until the build, and the core is retained. Owed: the Renderer, retained core, signed decide and Admission chain, with the core negatives.
4. **Schema treatment.** §3.6/§27.2 for `TASK_RESULT.missing_records`, the `/4` placement, 7b-0 (SD-259 as read) and F1. Disposition: ACCEPT as read. `READ`, no `MIGRATE`, no `REJECT`. An old absent slot is unanswered with unknown coverage. A new `/4` absent slot is `INCOMPLETE`, not a schema refusal. The wire schema and the unanswered-versus-malformed boundary are left to 7b-0 detailing. `/1`-`/3` are unchanged, F1 is unchanged, and there is no `/5`. Owed: the human-gated signed fixture `SCHEMA_MIGRATION` with its four controls, earlier-system refusals, and entry-boundary refusals.

The build owner is given as Phase G part 7b-0 under SD-259. The slicing is left to 7b-0's detailing.

## Reconciliations to A14 as applied, one line each
1. "All-result trigger" becomes every **new** `TASK_RESULT` on the activated `/4` schema. Earlier schemas are not re-adjudicated.
2. "Absent vs empty": a typed empty inventory is valid. An untyped empty value, absent, null, `NONE` (general or typed) and narrative-only values are all unanswered.
3. "M/C §13.5": the catalogue §13.5 exception (C2-B1) also binds. Every other slot keeps the general alternatives.
4. "M §13.6": catalogue §13.6 gets no mirror, because the §13.5 row's trigger carries it.
5. "Native provenance": provenance comes from the task binding and admitted record, or the `HUMAN_DECISION` on the human route. Asserter and classifier are shown separately.
6. "M §5": §5.10 is not amended. §5.10 (f) is read, the owner exception is not imported, and the routes are "a new, narrowly scoped disposition permission".
7. The human route's actor is A14's applied wording with SD-272's reading. The closed `MISSING_RECORD_QUESTION` and `MISSING_RECORD_DISPOSITION` objects apply, and relief in the same decision or submission is excluded.
8. Replacement: `replaces` is the tagged `ResolutionRef` union ("above" since `d6af2586`).
9. The exact missing-class term is in catalogue §16.6 only. The Manual states it in prose.
10. S-37's "any effective … root" becomes `classes(H,T)` over **unresolved applicable** roots, with the conflict rule.
11. Unknown coverage includes unresolved carry applicability. It is "an extension SD-261 decided", not a sixth class.
12. "Gate §4.3": A14 adds no `record` premise, so the §4.3 per-kind row (SD-35) stands unchanged.
13. "M §§3.6/27.2": A14 applies no text there. The `READ` declaration is batch 13's, from the decided form's §27.2 paragraph and SD-261, and row 4 is its register home.
14. "Not schema-REJECT" fits Manual §3.6 only because the slot's requirement is conformance (§14.4, §8.3 step 7), not a required schema field.

## Candidate SERIOUS CHALLENGEs
None found. I found nothing in S-38 or A14 as applied that is contradictory or unrealizable. Points I flagged for the check instead, none of them designed around:
- Row 4's declaration has no applied Manual text. I read "old" and "new" as before and after the activating `SCHEMA_MIGRATION`'s position.
- The content contract still says "proposed" and "this draft", and `GapRef` is "defined below" but never defined by that name. These are known leftovers, owed to 7b-0 detailing or an erratum.
- The human route depends on the `HUMAN_DECISION` `ANSWER` path being built. Revision 8's S-18/S-19 row says "real answers still unbuilt", and I did not verify it either way.
- Reach over existing `/4` tests and fixtures. This is batch 13's B3 cost.
- I read S-38's "gate §4.3" as the §4.3 per-kind row.
- The disposition forms are my choice; S-38 gives none.

Minor observations, not in the workplan:
- Batch 13 states SC-GP-R1's closure as "until its owner amendment and reviewed register disposition". The brief and this revision use the stricter "accepted rows, and the source built and qualified".
- The `run_models.py` module comment still says "its amendment A14 still proposed". That file is a model, outside my scope.

## N5
N5 from `DOCS222-CHECK-C5245262-CLAUDE.md` was already repaired at `0575c5ec`. At `e5383ffe`, `revision_status` reads "built as 7b-i-R13 on ssds-rules/4 at gate-lift plan revision 221 and accepted at revision 222". The recheck `DOCS222-RECHECK-0575C5EC-CLAUDE.md` confirms this and notes that the `revision` field had no matching wording. No text in the workplan still says "revisions 221 and 222", so I made no further change for N5. (The gate-lift plan's open item "the docs check's N5 refresh" is a different N5, from the round-220 docs check about catalogue byte identity. I did not touch it.)

## Not done
- No check or Review of this revision. No acceptance is claimed.
- No model case relabelled, and the model not re-run. The evidence counts (140 cases, 182 evaluations, 19 wrong readings, 42 pairs) are quoted from the decided form.
- No change to the Manual, catalogue, plans, stakeholder record, code, tests, models, PEM or `PROTOCOL-RELEASE-STATE.yaml`.
- No 7b-0 slicing decided.
- No real ledger touched, no `~/.ssds`, no network, no push, no subagents.
- PEM was kept cold. This is a bounded register application under named decisions, and memory could not change it.

## Required answers
1. **Material findings:** none that block. The flags and observations above are for the check.
2. **Realized results or gate evidence:** none. This is document drafting only. I produced, ran and reviewed no realized results and prepared no gate evidence, so there is no null envelope.
3. **Variants:** one. I evaluated no alternative variants.
