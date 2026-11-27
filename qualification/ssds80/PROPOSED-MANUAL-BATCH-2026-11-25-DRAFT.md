# Proposed Manual amendment A13 — the later Manual amendment batch (2026-11-25)

**ACCEPTED 2026-11-27 (SD-263, stakeholder record item 145), both optional texts (Q3, Q4) included, after the Codex
recheck of `b2dbaeda` passed it (`A13-RECHECK-B2DBAEDA-CODEX.md`). APPLIED 2026-11-27: word for word to the Manual
and the catalogue, with the §6 lifecycle lines, at `e6dcdf29`; the §5 register rows as G2 workplan revision 12
(proposed, for its bounded cross-family check) at `6e8b0736`. The text below is the accepted proposal as reviewed; it
is not itself build authority.** Originally:
**PROPOSED, not accepted, and not build authority.** Governing SSDP 7.2.1. Base `900983277191415e72bb504d02a9dabe5e6992c6`
(gate-lift plan revision 211 with the rebound 7b-iii/7b-iv drafts), branch `claude/manual-batch`. Drafted by a
Claude-family (Anthropic) designer at the session's request; AI-asserted, no independent Review claimed. It needs a
GPT-family (Codex) cross-family D3 Review, as A11 had, and then the stakeholder's acceptance. **Repair 1** (§9)
answers the Codex review of `5087e1e4` (NO-PASS, B1-B4); its recheck is owed. Docs only: the Manual,
the catalogue, the G2 register, plans, drafts, code, models, PEM and release state are not edited by this file.

## What accepting this batch does (for the stakeholder)

Accepting it writes into the Manual and the catalogue what the stakeholder has already decided:
- **Lost adverse item-level reviews get a route (SD-243).** A new system obligation, `REREVIEW(target, lost)`, lets an
  item whose item-level `NO_PASS` was revoked by an upheld challenge be reviewed again and pass. Until this is
  accepted, those items stay stuck as disclosed fail-closed strands. The G2 register's revision-11 row 2 (b) then
  binds, so the three stopped members (P8, the part-naming member, the human adverse member) can be built.
- **A fenced cutover no longer makes a subject invalid by rule (SD-252, SD-253).** After a cutover's carrier is
  fenced or overtaken, validity follows the ordinary rules. A changed subject gets the third way out you accepted
  (an ordinary native acceptance of the returned bytes). Re-application uses ordinary admissibility: D1/D2 still need
  fresh records for the new run, and D3/D4 records on the exact restored triple in the same tenure may count.
- **An acceptance used before a rollback does not carry into a later cutover (SD-254),** stated where catalogue
  §7.6's "binds once" rule lives.
- **Rollback eligibility reads the continuous `NATIVE` stay (SD-250),** in the register's revision-10 row 1 and in
  §19.7's wording of the baseline.
- **Batch-10 wording points:** W1 (whose baseline a rollback resumes), W2 ("the cutover gate"), W3 (cutover
  condition 2), T2 (a subject with no cutover has no rollback, now disclosed), W-SX1 (§10.3's "discharges it"), and
  optionally SD-233's `BLOCKER` flag.

It decides nothing new. Every item below quotes the decision it applies. Some edits go one step past the named
texts, to keep neighbouring sentences consistent with a decision:
- §10.3's next-step clause, now part of A13.1 (Repair 1, B2);
- catalogue §7.6's `bind(j)` definition, now part of A13.4 (Repair 1, B1);
- the catalogue mirror sentences (Repair 1, N3).

Two remain **optional**: the Manual §7.6 clause (Q3) and SD-233's wording (Q4).

**What it does not do.** It does not build or qualify any route, does not complete any 7b part or the `REREVIEW`
build, does not accept missing-record classification, and lifts no gate. It closes **text and oracle discrepancies**
between accepted owner text and decided oracles. It does not close runtime cells or L10 qualification disclosures
(Repair 1, B4; §3.11).

**Not decided here, and still open:**
- SERIOUS CHALLENGE SC-L9T1-1 (SD-226);
- SD-222;
- SD-223 (SC-F1);
- SD-255 (SC-GP-R1, C75/C76);
- SC-7BI-S23-PLAN-WRITE-1 (Q10);
- SC-G2.

These stay with their owners (§4). Accepting this subset does not mark "the later Manual batch" complete.

## 1. Name and numbering

**This batch is proposed as amendment A13**, under the content name "the later Manual amendment batch".
- A1-A11 are accepted (Manual front matter, lines 19-29; STATUS block, lines 37-77).
- A12 is named for SD-161/C13 (a), adoption at integration. It is owed and neither drafted nor accepted. It stays
  reserved, and two records already say so (Stage S round, line 3196; `PROPOSED-MISSING-RECORDS-AMENDMENT-DRAFT.md`,
  line 12). The stakeholder record itself names it, at items 107-111 (lines 1073, 1091, 1163, 1209).
- No Manual amendment uses A13. The two "A13" hits in the repository are unrelated: an SSDP 6.5 reviewer's owner
  list (`qualification/ssdp65/reviewer-a/`) and list labels inside the gate-lift plan's R85.
- **Collision caveat (Q1).** SD-255's missing-records amendment (`PROPOSED-MISSING-RECORDS-AMENDMENT-DRAFT.md`) is in
  flight and on purpose has no number. If the stakeholder wants numbers to follow acceptance order, and that
  amendment is accepted first, this batch becomes A14. Nothing else in the text changes. Until then the inline tags
  read *[Amendment A13, SD-n.]*, in the style of the A10 and A11 tags.

## 2. SERIOUS CHALLENGE and questions first

**No new SERIOUS CHALLENGE from this draft.** That does not mean the inherited challenges have closed. These stay
open and are not decided here:
- **SC-L9T1-1** (SD-226): G4's demonstrated rollback for a subject cut over from `UNGOVERNED`. SD-251 decides only
  the mixed-origin bar. T2 (A13.9) does not resolve it.
- **SC-F1** (SD-223), with SD-222's question.
- **SC-GP-R1** (SD-255, C75/C76).
- **SC-7BI-S23-PLAN-WRITE-1** (Q10): this batch grants no PLAN cutover route.
- **SC-G2**: the missing-legacy-acceptance F/P limit the rebound 7b drafts preserve.

Every item applies a recorded decision. SD-254 adds a restriction catalogue §7.6 rule 4 does not state, and SD-254
itself records that.

**Questions** (Codex review digest adopted, Repair 1). None blocks the Review; each has a recommendation.
- **Q1, A13 or A14.** Numbering is an administrative preference. A12 is reserved by SD-161, and the SD-255 amendment
  deliberately has no number. **Recommended:** keep A13 provisionally and assign unique numbers at acceptance,
  renumbering if acceptance order requires it. No meaning changes.
- **Q2, §10.3.** Withdrawn as a question: the next-step clause is a conformance repair, now part of A13.1 in both
  owners (B2). SD-244's answering definition is kept. Deferring all of A13.1 is a separate, valid scope choice.
- **Q3, Manual §7.6.** The existing "only if" list states necessary conditions, not an iff, so leaving SD-254 out is
  not a contradiction. **Recommended:** add the concise matching restriction, with Q6's boundary kept. The catalogue's
  `bind` correction (B1) is mandatory whatever is chosen here.
- **Q4, the `BLOCKER` wording.** SD-233 expressly permits it. **Recommended:** include it, with its catalogue mirror.
  It chooses no new `BLOCKER` behaviour.
- **Q5, the holder for a human's adverse answer.** **Recommended:** keep `REREVIEW` reviewer-held, as decided (row 2
  (b)). A human-held `REVALIDATE` stays human-held. A universal human holder for adverse answers would be a new policy
  question, not asked here.
- **Q6, an earlier `LEGACY` prospective frame.** An unresolved scope and reachability case, not decided by accepting
  SD-254's earlier-`NATIVE` case. **Recommended:** keep the boundary in the operative text (rule 5, A13.4) and route
  any reachable case to the prospective-witness owner. No option is chosen for it.
- **Q7, subject identity.** **Recommended:** keep SD-250's two breaks, leaving `NATIVE` or losing subject identity.
  A same-identity kind, domain or signature change may start a tenure without breaking the stay; no blocked
  domain-change route is thereby authorized. A concrete identity ambiguity goes to that owner, not into an added break.
- **Q8, unchanged tree or unchanged revision.** **Recommended:** use the unchanged-subject-revision reading, with a
  whole unchanged tree as a sufficient example. Its authority chain is the accepted C57 recommendation (SD record
  l. 1693-1695, "All as recommended"), S-27 (d) "An unchanged revision" (round l. 1594-1602) and the register's W3
  label (l. 389). The register summary is synchronized (§5.3). The rejected equivalence-on-unchanged alternative stays
  rejected, and the prior checks are corroboration, not authority.
- **Q9, the SD-120 batch.** **Recommended:** keep it separate, as SD-120 and SD-240 route it, with a visible route to
  GR2, GR16, GR14, GR17, GR21, SD-113, SD-114 and the `INCOMPLETE` wording.

## 3. Bound sources

All at the base commit. Code and tests are not read as authority. No model or test is run.

| Input | Path | Blob | Locators used |
|---|---|---|---|
| Manual | `orchestrator/docs/ssds-8.0-architecture.md` | `38f75696a94a3eb8565fccb3f09f2eba6bbc09c9` | front matter; §0.4 (l. 197); §7.6 (l. 637); §10.2 (l. 719); §10.3 (l. 733); §15.1 (l. 898); §19.1 (l. 1228); §19.5 (l. 1256); §19.7 (l. 1275); §29.7 (l. 1803); §31.1 (l. 1850); §32.2 (l. 1895, 1909) |
| Catalogue | `orchestrator/docs/ssds-8.0-mechanism-catalogue.md` | `90bf3eae031966bc7f2324082428ef33c381fd46` | §7.6 rule 4 (l. 1171); §10.2 `REVALIDATE` row (l. 1287); §10.3 (l. 1325); §19.5 conditions 2, 6 (l. 2004, 2008), carrier paragraph (l. 2010), fenced sentence (l. 2012) |
| G2 register | `workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md` | `d08bc4b1b132f10e77f616132387c68f036da871` | §7.6 row (l. 189); §19 row (l. 209); revision 10 preamble and rows (l. 348-390); revision 11 preamble and rows (l. 397-446) |
| Stakeholder record | `qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md` | `3e6d68728bd800ad6a35eb6af0564c6c9661252e` | SD-222/223 (l. 1602, 1614), SD-226 (l. 1663), SD-228 (l. 1709), SD-230 (l. 1721), SD-232 (l. 1726), SD-233 (l. 1768), SD-240 (l. 1804), item 142's close (l. 1811), SD-243 (l. 1847), SD-250 to SD-254 (l. 1900-1916) |
| Stage S round | `qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md` | `fa3ecd38d74736c3e1dbb5047d06fe6ff1a9b702` | batch 10 (l. 1188-1290, 1794); batch 11 S-30 (l. 1797-1960, 2120-2160, 2251-2312); batch 13 (l. 3196) |
| Gate-lift plan | `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md` | `ebca2e60a33c66e1ecdbf1005f3eadfa08264985` | §9 revisions 210-211 (l. 7255-7320) |
| 7b-iii draft (rebound) | `workplans/active/SSDS-8.0-G2-7B-III-DETAILING-DRAFT.md` | `413a3749a4274af8d5dacf89c5950d7c0bba9123` | Rebinding, RQ-1/RQ-2, R3 |
| 7b-iv draft (rebound) | `workplans/active/SSDS-8.0-G2-7B-IV-DETAILING-DRAFT.md` | `4b19fa0ab49b9a3bbc0cdcaf8857d11455115fd4` | SC section, Rebinding, RQ-3, R2, R7 |
| Tests (read as test source, not authority; Repair 1) | `orchestrator/tests/ssds/test_gate_lift_g2r11_item_level.py`; `orchestrator/tests/ssds/test_gate_lift_l9_review_family.py` | `f840c629254090d5d3cf7b1b7304ef89cd4dbfb5`; `b869ef83278922d996f60e8b830ff46cc778ffe6` | `AdverseStopped` l. 175-185; no `expectedFailure` in the second |
| SD-255 draft (referenced only) | `qualification/ssds80/PROPOSED-MISSING-RECORDS-AMENDMENT-DRAFT.md` | `1d025200ddf2cebeda7abcd4406f3216d1d15f82` | header |

The 7b-iii/iv drafts are proposed detailing with a recheck owed. They are read only for the exact form of the
decisions' consequences, never as authority. Where this batch uses their wording, it says so.

## 3.1 Item A13.1 — `REREVIEW(target, lost)` (SD-243), with W-SX1

**Decision (record item 143, l. 1847-1851), verbatim:**
> **SD-243 (C66 (b), SC-SX-2's adverse leg):** B-ii's `REREVIEW(target, lost)`, through the later Manual amendment
> batch: a Manual §10.2 amendment and a catalogue §10.2 kinds-table row, routed with W-SX1.
> - **Until that amendment:** each lost adverse item-level answer is a disclosed fail-closed strand. It discharges
>   nothing wrongly, and the item cannot pass by any derived route.
> - **Disclosure:** at L10, with SD-237's stopped members.

**The decided design**, from register revision 11, row 2 (b) (l. 445), verbatim:
> **(b)** (SD-243, B-ii, binding only after a Manual §10.2 amendment and a catalogue §10.2 kinds-table row, routed with
> W-SX1) a lost adverse one (`REVOKED`, naming no part or a part, a human's included) derives `REREVIEW(target, lost)`,
> held by a reviewer, with no answer kind, so nothing answers it; a qualifying re-review bound to it discharges the
> item-level `REVIEW`; it ends when that `REVIEW` discharges, when a standing adverse item-level review exists (route 4
> or the named parts' routes), or when a part's outputs move. Until the amendment, (b)'s members are a disclosed
> fail-closed strand (SD-243). Route 4 and §13.7's waits are unchanged

**W-SX1, verbatim** (Stage S round, batch 11, l. 1950-1953):
> **One Manual wording point, not a precondition (W-SX1, the check's N2):** Manual §10.3's "a passing answer
> discharges it (§10.4)" is false read as universal (below). This batch reads it as the catalogue's "A passing answer
> discharges it per §10.4", a pointer to §10.4's predicate, which keeps the Manual unchanged; the wording goes to the
> later Manual amendment batch beside SC-L9T1-1, T2 and W1-W3.

Register revision 11's preamble says the same (l. 404-409).

### (a) Manual §10.2, Obligation kinds [D3 decision] (l. 719)

**Current text** (the fragment changed; the paragraph is otherwise unchanged):
> `REVALIDATE(x)` for an acting judgment no longer current that a current obligation depends on, never for a
> judgment that a standing objection vetoes, and for an item obligation's review or task result only as §10.4 routes
> it (the role of `x`'s kind); `REALIZE`, `RERUN`, `REISSUE` and `RECONSULT` (Dispatcher);

**Proposed text:**
> `REVALIDATE(x)` for an acting judgment no longer current that a current obligation depends on, never for a
> judgment that a standing objection vetoes, and for an item obligation's review or task result only as §10.4 routes
> it (the role of `x`'s kind); `REREVIEW(target, lost)` after a partitioned item's adverse item-level answer `lost`
> is revoked by an upheld challenge, which no judgment answers: a qualifying review bound to it discharges the
> item-level review, and it ends once that review discharges or as catalogue §10.2 states (reviewer)
> *[Amendment A13, SD-243.]*; `REALIZE`, `RERUN`, `REISSUE` and `RECONSULT` (Dispatcher);

The list's closing sentence ("The triggers are catalogue §10.2.") already routes the trigger and end conditions to
the catalogue row in (c).

### (b) Manual §10.3, Answered judgment obligations (l. 733): W-SX1 and the next-step clause

**Current:** "An answered obligation is never dispatched again: a passing answer discharges it (§10.4); an adverse
answer closes it undischarged, and the next step is a new target, the adverse judgment's author's reassessment or the
owner's adjudication."

**Proposed:** "An answered obligation is never dispatched again: a passing answer discharges it as §10.4 states
*[Amendment A13, SD-243 (W-SX1).]*; an adverse answer closes it undischarged, and the next step is a new target, the
adverse judgment's author's reassessment or the owner's adjudication, or, for a partitioned item's item-level review
whose adverse answer an upheld challenge revoked, the re-review `REREVIEW` derives (§10.2) *[Amendment A13,
SD-243.]*."

The answering definition earlier in the paragraph ("A judgment obligation is answered in a state by the first
judgment ...") is not touched. SD-244's "No Manual §10.3 amendment follows" concerns C67's change to that
definition, not this consequence of SD-243. The revoked answer still answers the item-level review, and `REREVIEW`
is a separate obligation with no answer kind.

### (c) Catalogue §10.2 kinds table: a new row after `REVALIDATE(x)` (l. 1287)

| Kind | Trigger (S3) | Holder role (§12.3) |
|---|---|---|
| `REREVIEW(target, lost)` | a partitioned item's item-level `REVIEW` (§13.7) whose answer `lost` is adverse and `REVOKED` by an upheld challenge, whether it names no part or a part, a human's included (SD-243). It has no answer kind: no judgment answers it, and a review bound to it is admissible, since §8.3 step 7's answered refusal reads the item-level `REVIEW`, not it. A qualifying re-review bound to it discharges the item-level `REVIEW` (§10.4). It ends when that `REVIEW` discharges, when a standing adverse item-level review exists (then route 4 or the named parts' routes, §10.4), or when a part's outputs move (§13.7's wait). Its brief carries the challenge and its upholding, and its judge follows the Dispatcher's preference after a revocation (SD-245) | reviewer |

### (d) Catalogue §10.3, Answered judgment obligations (l. 1325): the next-step clause (part of A13.1; Repair 1, B2)

**Current** (the catalogue's own wording, exact): "An adverse answer (§5.10) closes it undischarged: the next step is
a new candidate or revision (a new target, hence a new obligation), the adverse judgment's own author's reassessment,
or the owner's adjudication."

**Proposed:** "An adverse answer (§5.10) closes it undischarged: the next step is a new candidate or revision (a new
target, hence a new obligation), the adverse judgment's own author's reassessment, or the owner's adjudication; for a
partitioned item's item-level `REVIEW` whose adverse answer is `REVOKED` by an upheld challenge, `REREVIEW(target,
lost)` is derived (§10.2), and the item-level `REVIEW` stays answered by the revoked record."

The catalogue's "A passing answer discharges it per §10.4." already has W-SX1's wording and is unchanged. Its
answering definition is unchanged.

### Other places it touches

- **G2 register, revision 11, row 2 (b) (l. 445):** binds once this batch is accepted. The next G2 workplan revision
  records that and updates the revision-11 status lines (front matter `revision_status`, `revision`; STATUS block)
  that say "row 2(b) waits for the Manual §10.2 amendment". The row text needs no change (§5.4).
- **Catalogue §13.7 and §10.4 route 4:** already governed by register row 2 (REPLACE). Row 2 says "Route 4 and
  §13.7's waits are unchanged", so they get no catalogue edit.
- **Cases (`models/cases_gl_review_x.py`):** four `proposed` cases (P8, the part-naming member, the human adverse member
  and `c66b_table`) and the post-amendment aggregate `the_recommended_design_strands_no_member_and_no_component_closes_them`
  can be relabelled `settled` at that G2 revision. The interim companion
  `the_binding_interim_design_strands_exactly_the_disclosed_adverse_members` then pins history, not the binding design.
  Whether to keep or retarget it is the G2 revision's call.
- **Tests (corrected, Repair 1, B4):** the SD-243 cells are the three `expectedFailure` methods of `AdverseStopped`
  in `orchestrator/tests/ssds/test_gate_lift_g2r11_item_level.py` (l. 175-185):
  `test_p8_completing_route_awaits_manual_10_2`, `test_part_naming_completing_route_awaits_manual_10_2` and
  `test_human_completing_route_awaits_manual_10_2`. The class's ordinary premise tests pin the fail-closed strand.
  `test_gate_lift_l9_review_family.py`'s tests are already ordinary completing-route tests for SD-241 (revision 11,
  row 1); its docstring says only that the adverse item-level leg stays stopped under SD-243. Its two former
  `expectedFailure` cells do not await A13.
- **L10:** the adverse-strand disclosure (SD-243, SD-246) is replaced by the built route once built.
- **No other Manual section** names the system kinds exhaustively. §31.2's program carries register RR-1/RR-2 cases
  and needs no edit.

### What it changes for the build

Status, kept separate (Repair 1, B4):
1. **Decided oracle:** SD-243, as register revision-11 row 2 (b).
2. **Detailing:** row 2 (b)'s accepted register text; no `REREVIEW` detailing exists yet.
3. **Built:** rows 1, 2 (a) and 3 (G2R11 build records); no `REREVIEW`. The adverse members are a fail-closed strand.
4. **Executed qualification:** none for `REREVIEW`.

Accepting A13 makes row 2 (b) bind. It does not build the route. It opens a bounded D4 build: the `REREVIEW`
derivation, its issue and its end conditions, with completing-route tests that turn the three `AdverseStopped`
methods into passing tests, both families' checks, and the mutant controls batch 11 lists.

That build's adequacy must cover composition, not only the three basic positives (Codex review N6):
- S-30's no-bypass treatment of an otherwise-qualifying `BLOCKED` or `PROVISIONAL` sibling;
- a standing adverse re-review (route 4, or the named parts' routes);
- supersession;
- moved part outputs, and every end condition;
- the chained history the row-2 (a) build first missed: revoked answer, then a replacement `PASS`, then a challenge
  of the replacement, then another recovery around it (`G2R11-BUILD-CHECK-2E3FB27A-CLAUDE.md` B1, repaired through
  `ca630ba9` and `f002b6f9`).

The existing selector's no-production-caller limitation survives. **Left to that build's detailing:** the system ID
that carries the new derived kind (SD-229 and SD-259 are the precedents), since a new kind changes derivation on any
ledger whose system derives it.

**Classification:** an alignment of a decided D3 change. SD-243 itself is the D3 meaning change (a new system kind).
It was decided as a Manual question, and the stakeholder accepted that. W-SX1 is wording only. The §10.3 next-step
clause is the conforming consequence of the new route (B2). It is not optional, and it does not change the answering
definition.

## 3.2 Item A13.2 — post-fence validity follows ordinary validity (SD-252)

**Decision (record item 144, l. 1906-1910), verbatim:**
> **SD-252 (C-7b-iv-1, SC-7b-iv-1):** after a cutover carrier is fenced or overtaken, invalidity follows ordinary
> validity: native governance stays, validity is re-evaluated, and new duties follow lost subject output, a changed
> run or quarantine. Accepted explicitly: for a changed subject, an ordinary native acceptance (and for D1/D2 the
> revising review and gates) of the restored bytes is a third way out, without re-application or rollback. Manual
> §19.5/§32.2's unconditional sentence is amended in the later Manual batch.

### (a) Manual §19.5 (l. 1256), last sentence of the cutover paragraph

**Current:** "A cutover whose carrier is then fenced or overtaken leaves the subject `NATIVE` on legacy bytes and
invalid until re-applied as a new enactment or rolled back (§32.2)."

**Proposed:** "A cutover whose carrier is then fenced or overtaken leaves the subject `NATIVE` (mode is ledger state)
on the bytes the fence returns. Its validity then follows the ordinary rules (§5.5, §10.4): native governance stays,
validity is re-evaluated, and new duties follow lost subject output, a changed revision run or quarantine. A subject
the carrier left unchanged stays valid while its ordinary terms hold. A subject the carrier changed is invalid on the
returned bytes until an ordinary native acceptance of them (for D1/D2, with its revising review and gates, §10.2), a
re-application of the carrier as a new enactment, or a rollback (§19.7) (§32.2). *[Amendment A13, SD-252.]*"

### (b) Manual §32.2, Residual risks (l. 1895)

**Current:** "- A cutover whose carrying integration is fenced or overtaken leaves the subject `NATIVE` on legacy
bytes, invalid until re-applied or rolled back (§19.5)."

**Proposed:** "- A cutover whose carrying integration is fenced or overtaken leaves the subject `NATIVE` on the
returned bytes. A subject the carrier changed is invalid there until an ordinary native acceptance of those bytes
(for D1/D2 with its revising review and gates), a re-application or a rollback. A subject the carrier left unchanged
keeps its ordinary validity (§19.5). *[Amendment A13, SD-252.]*"

### (c) Catalogue §19.5 (l. 2012)

It is shared with SD-253, so the combined text is in A13.3 (b).

### (d) Catalogue §32.2 mirror (l. 2783; Repair 1, N3)

**Current:** "- A cutover whose carrying integration is fenced or `OVERTAKEN` leaves the subject `NATIVE` on legacy
bytes, invalid until the carrier is re-applied as a new enactment or a rollback `MODE_TRANSITION` is recorded (§19.5);
a carrier that integrates before its cutover record needs another iteration for the cutover."

**Proposed:** "- A cutover whose carrying integration is fenced or `OVERTAKEN` leaves the subject `NATIVE` on the
returned bytes. A subject the carrier changed is invalid there until an ordinary native acceptance of those bytes
(for D1/D2 with its revising review and gates), a re-application of the carrier as a new enactment, or a rollback
`MODE_TRANSITION` is recorded. A subject the carrier left unchanged keeps its ordinary validity (§19.5; SD-252). A
carrier that integrates before its cutover record needs another iteration for the cutover."

The register's §32 row (l. 225) has the Manual's §32 govern. This mirror is aligned so the two do not conflict.

**Other places:** register §19 row (l. 209, ACCEPT) cites "f03b15e N3 cost (§19.5, §32.2)". The next G2 revision
replaces its §19.5 fenced-carrier part (§5.3). No other Manual section restates the sentence. The sentence's origin is
the f03b15e Review N3 (as the 7b-iv draft records). That is lineage, not a conflict.

**Build status (Repair 1, B4):**
1. **Decided oracle:** SD-252.
2. **Detailing:** the rebound 7b-iv draft (proposed; Codex review NO-PASS B1 repaired, recheck owed) uses SD-252 as
   the oracle of T12, T24 and the recovery legs of T9, T10 and T17.
3. **Built:** nothing for 7b-iv.
4. **Executed qualification:** none. Those rows are unexecuted, and their gate-bound D1/D2 legs need the passing-gate chain: 7b-0 slice 2 after Stage S batch 13 is accepted (C75/C76), its separate Manual and schema treatment, a built and qualified source, and the slice-3 consumer receipts.

Accepting A13 closes only the discrepancy between accepted text and decided oracle (L10's "accepted text and decided
oracle differ" entry for SD-252). It closes no runtime cell or L10 qualification disclosure. SD-257's disclosure
permission stays bounded to 7b-i. No predicate is added: there is no blanket veto and no publication-status test.

**Classification:** an alignment of a decided D3 change. The current sentence is D3 text, and SD-252 changes its
meaning explicitly, the third way out included. "Invalid" means the missing-acceptance state the ordinary rules
derive, not a publication-status veto. Meeting one way out does not override quarantine, challenges, evidence or
ordinary gates (Codex review N7).

## 3.3 Item A13.3 — ordinary admissibility on re-application (SD-253)

**Decision (l. 1911-1913), verbatim:**
> **SD-253 (C-7b-iv-2, SC-7b-iv-2):** ordinary native re-application uses ordinary admissibility: D1/D2 require fresh
> run-bound records; a D3/D4 record on the exact restored triple in the same tenure may count if all its ordinary
> terms still hold. Catalogue §19.5's "fresh acceptance and gate" wording is revised accordingly.

### (a) Current owner text, catalogue §19.5 (l. 2012), verbatim

> ...with one disclosed exception: a cutover whose carrying integration is then fenced or `OVERTAKEN` (§22.2-§22.3)
> leaves `s` `NATIVE` (mode is ledger state) while the tree returns to the legacy bytes; `s` is then invalid in its
> native tenure (fail-closed), and the human either re-applies the carrier as a new enactment with fresh acceptance
> and gate or records a rollback `MODE_TRANSITION` (§32.2). A re-application is an ordinary `NATIVE` change, so
> conditions 1-6 are not re-checked; legacy work resumed while the legacy bytes were back arrives as foreign changes
> and goes to intake (§18).

### (b) Proposed (SD-252 and SD-253 together)

> ...with one disclosed exception: a cutover whose carrying integration is then fenced or `OVERTAKEN` (§22.2-§22.3)
> leaves `s` `NATIVE` (mode is ledger state) while the tree returns to the legacy bytes. `s`'s validity in its native
> tenure then follows the ordinary rules (§5.5, §10.4): native governance stays, validity is re-evaluated, and new
> duties follow lost subject output, a changed revision run or quarantine (SD-252). If the carrier left `s`
> unchanged, `s` stays valid while its ordinary terms hold. If it changed `s`, `s` is invalid on the returned bytes,
> which no native acceptance covers yet. It has three ways out: an ordinary native acceptance of those bytes (for
> D1/D2, with the revising review and gates of their run, §10.2); the human's re-application of the carrier as a new
> enactment; or a rollback `MODE_TRANSITION` (§19.7, §32.2). A re-application is an ordinary `NATIVE` change under
> ordinary admissibility, so conditions 1-6 are not re-checked (SD-253). For D1/D2, its new revision run needs fresh
> run-bound revising-review, acceptance and gate records (§10.2). A D3/D4 acceptance or gate record on the exact
> restored triple in the same tenure counts if all its ordinary terms still hold. Legacy work resumed while the legacy
> bytes were back arrives as foreign changes and goes to intake (§18).

The new-enactment requirement is kept: a re-application is a new task, so a new enactment, as SD-253's "ordinary
native work" and the 7b-iv draft's R7 read it.

**Other places:**
- Register §19 row (l. 209): its next-revision REPLACE carries this text (§5.3).
- Register revision-10 row 3 (S-26, l. 388) says "the cutover gate" is the native subject's ordinary gates (SD-230).
  That already covers "gate" here.
- The Manual §19.5 sentence in A13.2 is the D3 summary. No Manual text says "fresh acceptance and gate".

**Build status (B4):**
1. **Decided oracle:** SD-253.
2. **Detailing:** the rebound 7b-iv draft (proposed; recheck owed) uses it as the oracle of T14 and T15. In T14 and
   T15 the D3/D4 old-only counterpart counts and the D1/D2 counterpart needs fresh run-bound records.
3. **Built:** nothing.
4. **Executed qualification:** none. The gate-bound legs need the same passing-gate chain.

Acceptance closes only the pending-wording L10 entry.

**Classification:** catalogue alignment of a decided mechanism reading. The D1/D2 new-run requirement is unchanged
(§10.2's run rule). No Manual meaning changes beyond A13.2.

## 3.4 Item A13.4 — an earlier-tenure frame acceptance does not carry into a later cutover (SD-254)

**Decision (l. 1914-1916), verbatim:**
> **SD-254 (C-7b-iv-3):** option 1. An acceptance used in a native frame of an earlier tenure is excluded from a later
> cutover of the same carrier even without a bind; a new acceptance after the rollback is required, specified at the
> prospective-witness owner. This adds a restriction catalogue §7.6 rule 4 does not state; recorded as such.

### (a) Catalogue §7.6 rules 4-5 and `bind(j)` (l. 1171; repaired, Repair 1, B1 and N2)

**Current:** "4. **First enactment**: `j` has not counted for any earlier tenure. `bind(j)`, the first admission at
which 1-3 held and that started a tenure, is a function of the ledger."

**Why the first draft was wrong (B1).** It added the exclusion but kept `bind(j)` defined on rules 1-3. Take the own
pending carrier SD-254 addresses:
- `jpre` was usable in the carrier's frame while `s` was `NATIVE` in `k1`, and never bound;
- after the rollback, an eligible `jpost` is admitted;
- at the later cutover `k2`, both meet rules 1-3.

`jpost` permits the integration, yet the old definition still gives `bind(jpre) = k2`, putting `jpre` into `ACC(s)`
through §5.5. Binding must obey the exclusion at the same owner.

**Proposed** (replacing the quoted rule 4 with rules 4 and 5 and the binding definition):

> 4. **First enactment**: `j` has not counted for any earlier tenure.
> 5. **No earlier native-tenure use (cutover)**: for a cutover of `s` at `k`, `j` was not admitted at a position where
>    `s`'s admitted mode was `NATIVE` in a tenure of `s` earlier than the one `s` holds at `k-1`. Such a `j` is
>    excluded from every later cutover of the same carrier, although it never bound, and the cutover needs a new
>    acceptance admitted after the rollback (SD-254). This rule does not exclude an acceptance admitted while `s` was
>    not `NATIVE`. Whether any such earlier-tenure frame use should be excluded is not decided; a reachable history of
>    it goes to the prospective-witness owner before a claim that depends on it closes.
>
> `bind(j)`, the first admission at which 1-3 and 5 held and that started a tenure, is a function of the ledger, and
> rule 4 reads it. An acceptance rule 5 excludes therefore never binds at that cutover and never enters `ACC(s)`
> (§5.5). An eligible acceptance admitted after the rollback binds and counts exactly as before.

The "iff" that introduces the rules (l. 1166) then covers rules 1-5. The next sentence (l. 1173, "`j` therefore
counts for at most one tenure; when it ends, `j` leaves `ACC` permanently.") is unchanged. Rule 5 states only
SD-254's decided case: an acceptance admitted while `s` was actually `NATIVE` in an earlier tenure. The case Q6 and
RQ-3 leave open is kept in the operative text as not decided (N2).

### (b) The `ACC` consumer, catalogue §5.5 (l. 766-768)

**Current (unchanged):** "...or prospective acceptances j with bind(j) = τ(s) (§7.6),".

No text change. It reads `bind` as amended, so `jpre` stays out of `ACC(s)` after a later loss of a premise unique to
`jpost`. The register's §5.5 row (l. 179, ACCEPT) needs no change of text, but it now reads amended §7.6 (§5.2).

### (c) Optional Manual §7.6 clause (Q3) (l. 637)

**Current:** "...its basis holding at integration, and it has not counted for an earlier tenure; so it counts for at
most one tenure."

**Proposed:** "...its basis holding at integration, and it has not counted for an earlier tenure, nor, for a cutover,
been admitted while the subject was `NATIVE` in an earlier tenure *[Amendment A13, SD-254.]*; so it counts for at most
one tenure."

**Other places:**
- Register §7.6 row (l. 189, **ACCEPT**) becomes a REPLACE at the next G2 revision (§5.2).
- Register §5.5 row (l. 179): text unchanged, reading amended `bind`.
- Catalogue §19.5's "A re-cutover after rollback is a new task, so a new enactment and run" (l. 2010) is consistent
  and unchanged.

**Build status (B4):**
1. **Decided oracle:** SD-254.
2. **Detailing:** the 7b-iv draft's R2 (proposed; recheck owed) places it at the shared preflight witness owner
   (`enactment_preflight` / `_cutover_proof`, `Support.prospective_witnesses`, `Support.binds_tenure`). It filters
   eligibility before witness selection and keeps historical binding coherent, which is rule 5's `bind`. With `jpre`
   the only witness, the integration is refused `ENACTMENT_CUTOVER`; with `jpost` present it integrates and `jpost`
   binds. That means affected regression on 7b-i's condition-3 tests and a cache bump.
3. **Built:** nothing.
4. **Executed qualification:** none. T4 and its mutants are unexecuted. The real `jpre`/`jpost` pending, frame and
   basis history must be established through the real owners.

Acceptance closes only the text discrepancy (L10's "beyond rule 4" entry).

**Classification:** SD-254 is a decided restriction on D3/mechanism meaning beyond rule 4, recorded as such by SD-254.
This batch states it. It is not hidden in wording.

## 3.5 Item A13.5 — rollback eligibility reads the continuous `NATIVE` stay (SD-250)

**Decision (l. 1900-1903), verbatim:**
> **SD-250 (C-7b-iii-2):** whole-subject rollback eligibility reads the subject's **continuous `NATIVE` stay** since
> its last enacted cutover, unbroken by leaving `NATIVE` or losing subject identity; acceptance still follows ordinary
> Manual §1.6 tenures. The register's revision-10 row 1 is read accordingly (a register row and, if §19.7/G4 wording
> needs it, the later Manual batch).

**Current register text** (revision 10, row 1, l. 386, the sentences changed):
> A subject rolls back only to the `LEGACY(p)` its current `NATIVE` tenure was cut over from; with no cutover, or from
> `UNGOVERNED` (provisional on SC-L9T1-1), it is refused (`ENACTMENT_ROLLBACK`).

The proposed row text is in §5.1. It also writes SD-251's bar into the same row, because 7b-iii says the row-1 text
is pending and SD-251 is decided:
> **SD-251 (C-7b-iii-1, SC-L9T1-1):** a subject may not roll back while it covers content whose native stay began
> from UNGOVERNED (the bar, over the units whose effective subject is the rolling-back subject).

**Does the Manual need it?**
- **§31.1 G4 (l. 1850):** no. "demonstrated rollback (§19.7)" does not say which subjects are eligible.
- **§19.7 (l. 1275):** not for SD-250 alone, since the Manual nowhere ties eligibility to a tenure. But W1 (A13.6)
  writes the per-subject baseline into §19.7. Without SD-250's stay, that would reintroduce the "current tenure"
  reading SD-250 corrects. So A13.6's §19.7 text carries the stay.

**Build status (B4):**
1. **Decided oracles:** SD-250 and SD-251.
2. **Detailing:** the rebound 7b-iii draft (R3; T5, T6, T16) and 7b-iv draft (R7; T1, T16) use them. Both are
   proposed with a recheck owed. 7b-iii l. 59: "Only detailing is delivered; all future test rows below are
   unexecuted."
3. **Built:** nothing for 7b-iii or 7b-iv.
4. **Executed qualification:** none.

The register row (§5.1) makes the readings the register's, and A13.6 adds the §19.7 wording.

**Classification:** wording alignment. RQ-1/Q7 is a reading, not a change.

## 3.6 Item A13.6 — W1: whose baseline a rollback resumes

**Routed text** (round batch 10, l. 1267-1268, verbatim): "**W1:** "the pre-cutover baseline", repository-wide in §0.4
B3 and §29.7, beside a subject's own `LEGACY(p)` (S-25 (c))."

**Decision it aligns:** SD-228 (l. 1709-1717), in part: "A subject rolls back only to its own pre-cutover
`LEGACY(p)`". Also register revision-10's §19-row effect (l. 369-371): "the baseline that catalogue §19.7 resolves
from `PROTOCOL-RELEASE-STATE.yaml` is the signer's attestation: Admission checks the `baseline` member but reads no
release state". With SD-250 for which cutover counts.

### Manual §0.4, Compatibility (l. 197)

**Current:** "**B3** Protocol 7 inheritance is final at 7.2.1; the pre-cutover baseline is resolved from
`PROTOCOL-RELEASE-STATE.yaml`."

**Proposed:** "**B3** Protocol 7 inheritance is final at 7.2.1; a subject's pre-cutover baseline is the process of
the `LEGACY(p)` its last enacted cutover came from, with its public source and recovery resolved from `PROTOCOL-RELEASE-STATE.yaml`
(§19.7). *[Amendment A13, SD-228.]*"

### Manual §19.7 (l. 1275), first sentence

**Current:** "Rollback is version rollback to the immutable pre-cutover baseline (B2): stop Admission for the affected
scope, resume the pinned baseline process there (resolved from `PROTOCOL-RELEASE-STATE.yaml`, never guessed), repair
SSDS separately."

**Proposed:** "Rollback is version rollback to the immutable pre-cutover baseline (B2): for a subject, the `LEGACY(p)`
its last enacted cutover came from, while its `NATIVE` stay since that cutover is unbroken by leaving `NATIVE` or
losing subject identity (scope changes inside the stay start new tenures, §1.6, but do not break it). Stop Admission
for the affected scope, resume the pinned baseline process there (resolved from `PROTOCOL-RELEASE-STATE.yaml`, never
guessed, and attested by the rollback's signer; Admission reads no release state), repair SSDS separately.
*[Amendment A13, SD-228, SD-250.]*"

### Manual §29.7 (l. 1803), table row

**Current:** "| pre-cutover baseline | resolved from `PROTOCOL-RELEASE-STATE.yaml`, currently 7.2.1; public fallback and
recovery distinct | §19.7 |"

**Proposed:** "| pre-cutover baseline | per subject, the `LEGACY(p)` its last enacted cutover came from; resolved from
`PROTOCOL-RELEASE-STATE.yaml`, currently 7.2.1; public fallback and recovery distinct | §19.7 |"

"currently 7.2.1" is existing text and is kept unchanged. This batch adds no release identity.

**Catalogue mirrors (Repair 1, N3):**
- **Catalogue §0.4 B3 (l. 157):** kept unchanged. The register's row (l. 216) DROPs catalogue §0.1-§0.2 and §0.4-§0.5
  as mechanism, because the Manual §0 owns them, so the Manual text governs.
- **Catalogue §19.7 (l. 2020):** aligned. Its first sentence is word-for-word the Manual's current §19.7 sentence and
  is replaced by the same proposed sentence (without the inline tag). Register revision-10 row 1 and the §19 row
  govern it (§5.3).
- **Catalogue §29.7 row (l. 2616):** aligned to the same proposed row text. Register §29 row (l. 221) is ACCEPT as
  data.

**Other places:** §19.1's unit rule (l. 1228) already says a unit leaving `NATIVE` goes only to a `LEGACY(p)`
subject. Register revision-10 row 1 and the §19 row stay as they are, except for §5.1 and §5.3.

**Build status (B4):** a wording change only, with no runtime effect. Its oracles (SD-228's form;
SD-250's stay) are as A13.5 states; 7b-iii is detailed, not built. **Classification:** wording alignment of SD-228
and SD-250.

## 3.7 Item A13.7 — W2: "the cutover gate"

**Routed text** (round batch 10, l. 1269, verbatim): "**W2:** catalogue §19.5's "the cutover gate" (S-26)."

**Decision (SD-230, l. 1721-1723), verbatim:** "the designated human's signed cutover `MODE_TRANSITION` is condition
6's cutover decision and condition 5's attestation; "the cutover gate" is read as the native subject's ordinary
gates; §31.1's G4 human approval is condition 6, and its project approval stays the stakeholder's, outside SSDS."

### Catalogue §19.5 (l. 2010 and l. 2008)

- **Current (l. 2010):** "...so `REVIEW(s, r)`, `ACCEPT(s)` and the cutover gate are derived there like any frame
  obligation..."
  **Proposed:** "...so `REVIEW(s, r)`, `ACCEPT(s)` and `s`'s ordinary gates (`GATE(g)`; there is no separate cutover
  gate) are derived there like any frame obligation..."
- **Current (l. 2008):** "6. the human-gated cutover decision."
  **Proposed:** "6. the human-gated cutover decision: the designated human's signed cutover `MODE_TRANSITION` (below),
  which is also condition 5's attestation (SD-230)."

**Not drafted:** Manual §31.1's G4 "human and project approval". SD-230 reads it but does not route it to this batch.
Q9 territory if wanted.

**Other places:** register revision-10 row 3 (l. 388) is ACCEPT as read. Its "W2 stays open for the later Manual
batch" closes on acceptance. **Build:** none. **Classification:** wording alignment (catalogue).

## 3.8 Item A13.8 — W3: cutover condition 2

**Routed text** (round batch 10, l. 1270-1271, verbatim): "**W3:** §19.5 (2)'s class, its "a separately governed
change", and whether an unchanged revision needs an equivalence (S-27's C57 (a)-(d))."

**Decision (SD-232, l. 1726-1729), verbatim:** "condition 2, literally: (a) only `MIGRATION`-class equivalences count;
(b) one equivalence on the subject itself, from its pre-cutover revision to its native one; (c) "a separately
governed change" is a change other than the carrier, failing closed; (d) a carrier with an unchanged tree meets
condition 2 with no equivalence, a proposal decided here, not owner text. W3's wording goes to the later Manual
batch."

### Manual §19.5 condition (2) (l. 1256)

**Current:** "(2) a current `MIGRATION`-class equivalence stating that only representation changed, or a separately
governed change;"

**Proposed:** "(2) on the subject itself, from its pre-cutover revision to its native revision, a current, unvetoed
`MIGRATION`-class equivalence stating that only representation changed; a change of meaning is made by a separately
governed change, one other than the carrier, so a carrier that changes meaning fails this condition, and a carrier
that leaves the subject's revision unchanged needs no equivalence; *[Amendment A13, SD-232.]*"

### Catalogue §19.5 condition 2 (l. 2004)

**Current:** "2. a current `EQUIVALENCE` of class `MIGRATION` stating that representation changed and behavior and
meaning did not, or a separately governed change if they did;"

**Proposed:** "2. a current, unvetoed `EQUIVALENCE` of class `MIGRATION` on `s` itself, from its pre-cutover revision
to its native revision, in its recorded direction (§4.4), stating that representation changed and behavior and
meaning did not. A change of behavior or meaning is made by a separately governed change, one other than the carrier,
so a carrier that changes them fails this condition (failing closed). A carrier that leaves `s`'s revision unchanged
(a whole unchanged tree is one such case) needs no equivalence (SD-232);"

**Other places:** A11's unit item 2 ("the equivalence, or separately governed change, on the moved unit's content",
Manual l. 1261) is consistent with register row 4's "A unit's cutover reads the moved unit's content only" and is
left unchanged. Register revision-10 row 4 (l. 389) is ACCEPT as read. Its W3 note closes on acceptance.

**Register synchronization (Codex review N4):** revision-10 row 4's "(d) A carrier with an unchanged tree meets
condition 2 with no equivalence" is reworded at the next G2 revision to "(d) A carrier that leaves the subject's
revision unchanged (a whole unchanged tree is one such case) meets condition 2 with no equivalence" (§5.3). The
authority chain is the one in Q8.

**Build status (B4):** a wording change only. 7b-i's R4/T7 reading of (d) as an unchanged revision is recorded as
built for D1-D4 in 7b-i's slices 2-3 at `687da9a3` (gate-lift plan revision 211; merged on `claude/round-211`, not
integrated). This batch did not re-verify that code. T16's and T21's positive-gate cells stay deferred under SD-257.

**Classification:** wording alignment of SD-232. Accepting it makes SD-232 (d), today a register reading, into D3
text, which is what W3 routed here. It is stated here, not hidden.

## 3.9 Item A13.9 — T2: a subject with no cutover has no rollback (disclosure)

**Routed text** (round batch 10, l. 1265-1266, verbatim): "**T2, conditional on C53 (c)'s recommended reading:** a
subject `NATIVE` at genesis has no version rollback, and §32.2 does not disclose it."

**Decision:** C53 (c)'s recommended reading was taken (SD-228, l. 1709-1717: "T2 (a subject `NATIVE` at genesis then
has no rollback) goes to the later Manual batch"). Register row 1: "with no cutover ... it is refused".

### Manual §32.2: new bullet after "**Units.**" (l. 1909)

**Proposed:** "- **Subjects with no cutover.** A subject with no enacted cutover of its own, including one `NATIVE` at
genesis, has no version rollback: §19.7 resumes only the `LEGACY(p)` a subject's last enacted cutover came from.
Only those of its units §19.1 lets leave `NATIVE` can still leave, by unit rollbacks into `LEGACY(p)` subjects; a
unit that entered `NATIVE` from `UNGOVERNED` has no way back. *[Amendment A13, SD-228.]*"

Repair 1 (B3): the first draft said its units "can still leave", which overstated §19.1. A unit that entered
`NATIVE` from `UNGOVERNED` has no way back (§19.1; SD-228, provisional on SC-L9T1-1). The sentence now states that
exclusion and adds no unit-origin rule.

**Not decided, left with SC-L9T1-1 (SD-226):** whether such subjects should have a rollback route, and how G4's
per-subject "demonstrated rollback" applies to them. This disclosure does not settle G4 or SC-L9T1-1.
**Classification:** disclosure of a decided consequence. No meaning changes.

## 3.10 Item A13.10 (optional, Q4) — a `BLOCKER`'s blocking flag (SD-233)

**Decision (l. 1768-1772), verbatim:**
> **SD-233 (C59, SC-L9e-1):** option A. R189's blocking report counts every acting `BLOCKER` bound to the task,
> whatever its `blocking` flag, beside SD-219's `blocking: true` reports and serious challenges; the flag is inert on
> a `BLOCKER`, and L10 discloses it. This chooses between two readings of Manual §15.1: its table gives a `BLOCKER` no
> "if blocking" condition, while its "Can block" heading and its prose's blocking flag support R189's literal set
> (Codex's N1). The Manual's later batch may state it.

**Manual §15.1 table (l. 898):**
- **Current:** "| `BLOCKER` | support | `PREREQUISITE_UNAVAILABLE`, `ENVIRONMENT`, `AMBIGUITY` | the raising task |"
- **Proposed:** "| `BLOCKER` | support | `PREREQUISITE_UNAVAILABLE`, `ENVIRONMENT`, `AMBIGUITY` | the raising task
  (whatever its blocking flag, which is inert on a `BLOCKER`) *[Amendment A13, SD-233.]* |"

**Catalogue mirror (N3):** catalogue §15.1's `BLOCKER` row (l. 1658), identical today, takes the same text if Q4 is
taken. The register's §15 row (l. 205) is ACCEPT.

**Build status:** a wording change only. SD-233's reading is recorded as built at L9e (gate-lift plan revision 190, realized
within scope at revision 191's recheck); this batch did not re-verify it. **Classification:** wording alignment.

## 3.11 What acceptance closes, and what stays open (Repair 1, B4)

| Item | Decided oracle | Detailing | Built | Executed qualification | Closed by accepting A13 |
|---|---|---|---|---|---|
| A13.1 `REREVIEW` | SD-243 (register rev-11 row 2 (b)) | row text only | rows 1, 2 (a), 3; `REREVIEW` not built | none; `AdverseStopped`'s three `expectedFailure` methods | row 2 (b) binds; Manual and catalogue text; nothing at runtime |
| A13.2 / A13.3 post-fence, re-application | SD-252, SD-253 | 7b-iv (proposed, recheck owed) | no | none; gate legs need the passing-gate chain | text versus oracle discrepancy |
| A13.4 earlier-tenure acceptance | SD-254 | 7b-iv R2 (proposed) | no | none (T4) | text versus oracle discrepancy, `bind` coherence |
| A13.5 / A13.6 rollback stay, baseline | SD-250, SD-251, SD-228 | 7b-iii (proposed; "Only detailing is delivered") | 7b-iii/iv no | none | register row text; §19.7, B3, §29.7 wording |
| A13.7 / A13.8 W2, W3 | SD-230, SD-232 | 7b-i | 7b-i slices 1-3 for D1-D4 at `687da9a3` (merged, not integrated) | as revision 211 records; T16/T21 positive-gate cells deferred | wording |
| A13.9 T2 | SD-228 | n/a | n/a | n/a | disclosure |
| A13.10 `BLOCKER` | SD-233 | L9e | recorded built (plan revisions 190-191) | as recorded | wording |

SD-257's disclosure permission stays bounded to 7b-i and is not extended to 7b-iii or 7b-iv.

## 4. Owed items not drafted (pending, with owners) and items referenced only

| Item | Recorded routing | Status | Owner |
|---|---|---|---|
| **SC-L9T1-1** (SD-226, l. 1663) | "goes to the later Manual amendment batch with SC-F1 and SD-222, as the question of whether a subject cut over from `UNGOVERNED` can meet G4's per-subject demonstrated rollback" | **open SERIOUS CHALLENGE, undecided**; its mixed-origin part is decided by SD-251 | Manual §19.1, §19.5, §19.7 with §31.1 G4 and §32.2 |
| **SD-222** (F-S24a, l. 1602) | "goes as a question to the next Manual amendment batch, for example whether such an item owes a `REVIEW`" | question, undecided | Manual §13.3 |
| **SD-223** (SC-F1, l. 1614) | "goes to the later Manual amendment batch with SD-222, as the question of how unowned content and a unit whose declaration the work removed enter a judgment's `W`" | open SERIOUS CHALLENGE, undecided; fail-closed D4 interim holds | Manual §5.10 (b), §1.8 |
| Phase F plan's catalogue §1.5 note (`SSDS-8.0-G2-PHASE-F-PLAN.md`, "For Stage S and the next Manual amendment batch") | "a candidate clarification": the outermost owner's `content` in §1.5 | not decided by any SD found; routing unverified | Manual §1.5 / catalogue §1.5 |
| **SD-255** missing-records slot | Manual §13.5/§16.6 text waits on C75/C76 | referenced only; see `PROPOSED-MISSING-RECORDS-AMENDMENT-DRAFT.md` | that draft |
| **A12** (SD-161) | adoption at integration | owed, separate amendment | gate-lift plan L4d / I11 |
| **SD-120** clarification batch (+ SD-240) | sent as one batch at Phase G's exit | separate batch (Q9) | its own session |
| SD-162 / S-12 R101 | "waits for the stakeholder's end review" (l. 1811) | not a Manual-batch item | stakeholder |

C67's Manual alternatives (C + A2, A2 alone) and C68's eligibility exclusion were not chosen (SD-244, SD-245), so
nothing is owed for them.

## 5. Register rows for the next G2 workplan revision (proposed text; the register is not edited)

The catalogue is mechanism input carried to G2 (Manual §0.1). Its changes above bind through the register. Plan
revision 210 routes "the Manual §19.5/§32.2 and catalogue §19.5 wording changes and any register row" to this batch
and the next G2 workplan revision.

**5.1 Revision-10 row 1 (l. 386), proposed REPLACE** of the sentence quoted in A13.5:
> A subject rolls back only to the `LEGACY(p)` its last enacted cutover came from, and only while its `NATIVE` stay
> since that cutover is continuous: only the subject leaving `NATIVE` or losing subject identity breaks it, and scope,
> membership and other signature changes inside the stay start new §1.6 tenures, which govern acceptance, without
> breaking it (SD-250). With no such cutover, or from `UNGOVERNED` (provisional on SC-L9T1-1), it is refused
> (`ENACTMENT_ROLLBACK`). It is also refused (`ENACTMENT_ROLLBACK`) while any unit whose effective subject is the
> rolling-back subject, nested effective subjects and their parts excluded, has a current `NATIVE` stay that began
> from `UNGOVERNED` (SD-251).

**5.2 §7.6 row (l. 189), ACCEPT to REPLACE:** catalogue §7.6 rules 4-5 and `bind(j)` as A13.4 (a), so an acceptance
rule 5 excludes never binds. The §5.5 row (l. 179) keeps ACCEPT and reads amended `bind`.

Evidence owed, unexecuted: 7b-iv's T4 and its mutants (count-`jpre`, exclude-`jpost`, record-age):
- `jpre` as sole witness is refused `ENACTMENT_CUTOVER`;
- with `jpost`, the cutover integrates, `bind(jpost) = k2`, and `jpre` is not in `ACC(s)`;
- after a later loss of a premise unique to `jpost`, `jpre` supplies no acceptance;
- 7b-i's condition-3 regression.

**5.3 §19 row (l. 209), ACCEPT to ACCEPT with REPLACE.** It replaces:
- catalogue §19.5's fenced-carrier sentence (A13.3 (b));
- conditions 2 and 6 and "the cutover gate" (A13.7, A13.8, editorial);
- catalogue §19.7's first sentence (A13.6);
- the §32.2 mirror (A13.2 (d)).

It is synchronized with revision 10:
- row 3's W2 note closes;
- row 4's W3 note closes, with (d) reworded to the unchanged subject revision (A13.8);
- row 1 is as §5.1.

Evidence owed, unexecuted: 7b-iv's T9, T10, T12, T14, T15, T17 and T24, whose gate-bound legs need the
passing-gate chain.

**5.4 Revision-11 row 2 (b) (l. 445):** no text change. It binds on this batch's acceptance. The status lines and
case labels change as A13.1 says, and the historical interim evidence is retained.

## 6. Lifecycle lines to apply on acceptance (proposed)

- **Front matter:** `amendment_a13: accepted (SD-n; stakeholder decision record item m) after the different-family
  Review of <commit> passed it; REREVIEW (§10.2, catalogue §10.2), post-fence validity (§19.5, §32.2), the
  pre-cutover baseline per subject (§0.4 B3, §19.7, §29.7), cutover condition 2 (§19.5), the no-cutover disclosure
  (§32.2), §10.3's next step[, §7.6, §15.1 as chosen]`. Append to `amendments_accepted` the proposal blob and the
  Manual blob it was applied against.
- **STATUS block:** an "AMENDMENT A13: ACCEPTED (...)" paragraph in the A11 paragraph's form.
- **Catalogue:** the rows and sentences above, applied verbatim with the register revision that binds them.

## 7. Authority content, evidence and memory

- **Material realized record:** none of this batch's own. It changes which derived obligations and validity values
  the ledger's existing admitted records produce: a new derived kind, post-fence validity, and counting acceptances.
  No admitted record changes meaning retroactively except as each decision states. SD-249 found 0 admitted
  `GATE_DECISION` records and 0 `REVIEW` records with an `integrated` target on `ssdp-shadow`. F1 keeps all of this
  off real ledgers.
- **Intended reader and routine questions:** the stakeholder and reviewers, asking "why is this item or subject
  waiting or invalid, and what route frees it?". The inspector and briefs answer that through the existing surfaces.
  `REREVIEW`'s brief carries the challenge and its upholding.
- **Product inspectability surfaces:** none marked beyond the requested deliverable.
- **D1/D2:** no D1 or D2 authority is read, relied on or changed. **PEM:** cold. No trigger fires: this applies
  recorded decisions and reworks no mature mechanism. **Real ledger, network, push:** none.

## 8. Review requested

A cross-family recheck of Repair 1 against the bound sources and the Codex review of `5087e1e4`. It should check:
- B1-B4 and N1-N7 as §9 disposes them;
- each quotation is verbatim;
- each proposed text applies its decision and nothing more, with the two remaining optional edits (Q3, Q4) judged on
  their own;
- the register-row texts (§5) match the decisions;
- nothing in §4 is decided here.

## 9. Repair 1 (Codex review)

Codex Astra (GPT-family) reviewed `5087e1e4` cross-family
(`scratch-l9-2026-11-20/manual-batch/review-5087e1e4-codex.md`, untracked) and returned **NO-PASS** on B1-B4, with no
new SERIOUS CHALLENGE. This repair changes only this file.

| Finding | Disposition |
|---|---|
| **B1** `bind(j)` still binds the excluded `jpre` | Repaired in A13.4 (a). SD-254 is a new rule 5, and `bind(j)` is defined on rules 1-3 and 5, so an excluded acceptance never binds or enters `ACC(s)`. The §5.5 consumer is stated (b), and its text is unchanged. The register ripple is in §5.2 (the §7.6 row REPLACE; §5.5 row reads amended `bind`). `jpost` binds and counts. No epoch, deletion or age filter. |
| **B2** §10.3's next-step list contradicts `REREVIEW` | Repaired. The clause is now part of A13.1 in both owners: Manual (b), and catalogue (d) with its own exact text. SD-244's answering definition is kept. Q2 withdrawn. |
| **B3** T2's unit escape overstates §19.1 | Repaired in A13.9. The sentence is limited to units §19.1 lets leave `NATIVE`, with the ex-`UNGOVERNED` exclusion stated. No new unit-origin rule, and SC-L9T1-1 is not decided. |
| **B4** build account conflates detailing with built or qualified routes | Repaired. Each item separates oracle, detailing, built and executed (A13.1-A13.10, §3.11). "7b-iii is already built" is removed. The gate-bound cells need 7b-0 slice 2 after batch 13 and the rest of the chain. A13 closes text discrepancies, not runtime cells. SD-257 is not extended. The stopped-cell account now names `AdverseStopped`'s three `expectedFailure` methods (`test_gate_lift_g2r11_item_level.py` l. 175-185). `test_gate_lift_l9_review_family.py` is recorded as already completing routes (SD-241), confirmed by reading it: no `expectedFailure` remains. |
| **N1** quotation audit | The catalogue §10.3 excerpt and anchor are now its own exact text, final comma included (A13.1 (d)). The other quotations were confirmed by the review. |
| **N2** A13.4 scope | Rule 5 states the actual-earlier-`NATIVE` predicate and keeps the Q6 case explicitly undecided in the operative text. |
| **N3** mirror surfaces | Catalogue §0.4 B3 kept under the register's DROP row (Manual owns it). Catalogue §19.7 and §29.7 aligned (A13.6). The catalogue §32.2 fenced-carrier mirror is aligned (A13.2 (d)). The catalogue §15.1 `BLOCKER` row follows Q4 (A13.10). No historical or version-pinned record is edited. |
| **N4** Q8 authority chain | Recorded in Q8. The register's row-4 summary is synchronized (A13.8, §5.3). |
| **N5** Q5 holder | Kept reviewer-held, as decided. Q5 is now a recommendation, not an open question. |
| **N6** `REREVIEW` build adequacy | Composition obligations listed in A13.1. The Manual §10.2 wording now separates discharging the item-level review from ending `REREVIEW`. |
| **N7** conditional post-fence reading | Stated in A13.2's classification. |
| Inherited challenges, and "the later batch" not complete | Listed in §2 and the stakeholder summary. |
| Corrected question digest | Adopted in §2. |
