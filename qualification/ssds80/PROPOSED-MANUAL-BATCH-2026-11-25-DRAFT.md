# Proposed Manual amendment A13 — the later Manual amendment batch (2026-11-25)

**PROPOSED, not accepted, and not build authority.** Governing SSDP 7.2.1. Base `900983277191415e72bb504d02a9dabe5e6992c6`
(gate-lift plan revision 211 with the rebound 7b-iii/7b-iv drafts), branch `claude/manual-batch`. Drafted by a
Claude-family (Anthropic) designer at the session's request; AI-asserted, no independent Review claimed. It needs a
GPT-family (Codex) cross-family D3 Review, as A11 had, and then the stakeholder's acceptance. Docs only: the Manual,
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

It decides nothing new. Every item below quotes the decision it applies. Three edits go one step past the named
texts, to keep neighbouring Manual and catalogue sentences consistent. Each is marked **optional** and listed under
Questions (Q2, Q3, Q4). Nothing is decided here for SERIOUS CHALLENGE SC-L9T1-1 (SD-226), SD-222, SD-223 or SD-255.
They stay pending with their owners (§4).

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

**No SERIOUS CHALLENGE.** Every item applies a recorded decision. None conflicts with another item, with the
accepted register rows, or with Manual text left unchanged, in a way its decision leaves unstated. SD-254 adds a
restriction catalogue §7.6 rule 4 does not state, and SD-254 itself records that. SC-L9T1-1 stays open and is not
touched (§4).

**Questions for the reviewer and the stakeholder.** None blocks the Review. Each has a recommended default.
- **Q1 (numbering).** A13 now, or a number fixed at acceptance? Recommended: A13, renumbered only if SD-255's
  amendment is accepted first.
- **Q2 (optional §10.3 next-step clause, item A13.1).** Manual §10.3 (line 733) and catalogue §10.3 (line 1325) say
  that after an adverse answer "the next step is a new target, the adverse judgment's author's reassessment or the
  owner's adjudication". Read as a complete list, that becomes false once `REREVIEW` exists. Recommended: add the
  one clause in §3.1 (d). This is not the answer definition SD-244 left unamended; that stays unchanged.
- **Q3 (optional Manual §7.6 clause, item A13.4).** Manual §7.6 (line 637) lists the conditions under which a
  prospective acceptance counts ("only if"). SD-254's restriction is consistent with an "only if" list but missing
  from it. Recommended: add the clause, so the Manual's summary does not understate the condition.
- **Q4 (optional SD-233 wording, item A13.10).** SD-233 says "The Manual's later batch may state it". Recommended:
  state it.
- **Q5 (`REREVIEW`'s holder for a human's lost adverse answer; a reading, no change).** Register revision-11 row 2 (b)
  says "held by a reviewer". Row 2 (a) holds a human's lost passing answer's `REVALIDATE` "by a human for a human's".
  This batch writes the decided holder. The Dispatcher preference (SD-245) applies to a re-review after a revocation.
  If the stakeholder wants a human to re-review a human's revoked `NO_PASS`, that needs a new decision. It is not
  folded into this text.
- **Q6 (SD-254's scope; not decided).** The rebound 7b-iv draft's RQ-3 leaves one case open: an acceptance admitted
  in a prospective native frame while `s` was in an earlier `LEGACY(p)` tenure, which ordinary exact-triple terms do
  not exclude. This batch states only SD-254's decided case. The open case stays with the prospective-witness owner.
- **Q7 (SD-250's "subject identity"; a reading, no change).** The rebound 7b-iii draft's RQ-1 reads a kind or domain
  change as a §1.6 tenure change, not a break in the stay. That route is refused at baseline today. The register row
  text in §5.1 carries SD-250's two breaks only.
- **Q8 (SD-232 (d)'s wording; a reading).** SD-232 says "a carrier with an unchanged tree". The checked 7b-i
  detailing (`7B-I-DETAILING-RECHECK-DA36CCBA-CLAUDE.md`), S-27 (d) and the register's W3 label read it as an
  unchanged revision of the subject, with a whole unchanged tree as one sufficient case. W3's text (item A13.8)
  follows that reading. Recommended: confirm it.
- **Q9 (the SD-120 clarification batch).** SD-120 sends a separate Manual clarification batch at Phase G's exit. Its
  items are GR2, GR16, GR14's removal reading, GR17's trigger, GR21's breadth, SD-113's meaning and SD-114's wording,
  and SD-240 adds catalogue §13.7 and §14.4. This batch does not absorb it. Recommended: keep the two separate.

## 3. Bound sources

All at the base commit. Code is not read as authority. No model or test is run.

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
> it (the role of `x`'s kind); `REREVIEW(target, lost)` for a partitioned item's item-level review whose adverse
> answer an upheld challenge revoked, which no judgment answers and a qualifying review bound to it discharges
> (reviewer) *[Amendment A13, SD-243.]*; `REALIZE`, `RERUN`, `REISSUE` and `RECONSULT` (Dispatcher);

The list's closing sentence ("The triggers are catalogue §10.2.") already routes the trigger and end conditions to
the catalogue row in (c).

### (b) Manual §10.3, Answered judgment obligations (l. 733): W-SX1

**Current:** "An answered obligation is never dispatched again: a passing answer discharges it (§10.4); an adverse
answer closes it undischarged, and the next step is a new target, the adverse judgment's author's reassessment or the
owner's adjudication."

**Proposed (W-SX1 only):** "An answered obligation is never dispatched again: a passing answer discharges it as §10.4
states *[Amendment A13, SD-243 (W-SX1).]*; an adverse answer closes it undischarged, and the next step is a new target, the
adverse judgment's author's reassessment or the owner's adjudication."

### (c) Catalogue §10.2 kinds table: a new row after `REVALIDATE(x)` (l. 1287)

| Kind | Trigger (S3) | Holder role (§12.3) |
|---|---|---|
| `REREVIEW(target, lost)` | a partitioned item's item-level `REVIEW` (§13.7) whose answer `lost` is adverse and `REVOKED` by an upheld challenge, whether it names no part or a part, a human's included (SD-243). It has no answer kind: no judgment answers it, and a review bound to it is admissible, since §8.3 step 7's answered refusal reads the item-level `REVIEW`, not it. A qualifying re-review bound to it discharges the item-level `REVIEW` (§10.4). It ends when that `REVIEW` discharges, when a standing adverse item-level review exists (then route 4 or the named parts' routes, §10.4), or when a part's outputs move (§13.7's wait). Its brief carries the challenge and its upholding, and its judge follows the Dispatcher's preference after a revocation (SD-245) | reviewer |

### (d) Optional conforming clause (Q2): Manual §10.3 and catalogue §10.3

Manual §10.3, after "...or the owner's adjudication": add "; for a partitioned item's item-level review whose
adverse answer an upheld challenge revoked, the re-review `REREVIEW` derives (§10.2) *[Amendment A13, SD-243.]*".
Catalogue §10.3 (l. 1325), after "...or the owner's adjudication.": add "A partitioned item's item-level review whose
adverse answer is revoked by an upheld challenge takes `REREVIEW` (§10.2)." The answer rule itself is not touched
(SD-244: "No Manual §10.3 amendment follows" concerns C67's answer definition).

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
- **Tests:** `orchestrator/tests/ssds/test_gate_lift_g2r11_item_level.py`, class `AdverseStopped`, which has three
  `expectedFailure` completing-route tests citing SD-243. Batch 11 also records two `expectedFailure` cells in
  `test_gate_lift_l9_review_family.py`. The record says the completing-route tests replace those cells; that file was
  not read here, so its current state is unchecked.
- **L10:** the adverse-strand disclosure (SD-243, SD-246) is replaced by the built route once built.
- **No other Manual section** names the system kinds exhaustively. §31.2's program carries register RR-1/RR-2 cases
  and needs no edit.

### What it changes for the build

It unblocks row 2 (b): a bounded D4 build of the `REREVIEW` derivation, its issue and its end conditions, with
completing-route tests for P8, the part-naming member and the human adverse member, both families' checks, and the
mutant controls batch 11 lists. **Left to that build's detailing (not this batch):** the system ID that carries the
new derived kind (SD-229 and SD-259 are the precedents). A new kind changes derivation on any ledger whose system
derives it.

**Classification:** an alignment of a decided D3 change. SD-243 itself is the D3 meaning change (a new system kind).
It was decided as a Manual question, and the stakeholder accepted that. W-SX1 is wording only. Q2's clause is a
conforming edit.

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

**Other places:** register §19 row (l. 209, ACCEPT) cites "f03b15e N3 cost (§19.5, §32.2)". The next G2 revision
replaces its §19.5 fenced-carrier part (§5.3). No other Manual section restates the sentence. The sentence's origin is
the f03b15e Review N3 (as the 7b-iv draft records). That is lineage, not a conflict.

**Build:** 7b-iv's T12, T24 and the recovery legs of T9, T10 and T17 already use SD-252 as their oracle (rebound
draft). Once accepted, the owner text and the oracle agree, and L10's "accepted text and decided oracle differ" entry
for SD-252 closes. No predicate is added: there is no blanket veto and no publication-status test.

**Classification:** an alignment of a decided D3 change. The current sentence is D3 text, and SD-252 changes its
meaning explicitly, the third way out included.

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

**Build:** 7b-iv's T14 and T15 (the D3/D4 old-only counterpart counts; D1/D2 fresh run-bound) already use SD-253 as
their oracle. The pending-wording L10 entry closes on acceptance.

**Classification:** catalogue alignment of a decided mechanism reading. The D1/D2 new-run requirement is unchanged
(§10.2's run rule). No Manual meaning changes beyond A13.2.

## 3.4 Item A13.4 — an earlier-tenure frame acceptance does not carry into a later cutover (SD-254)

**Decision (l. 1914-1916), verbatim:**
> **SD-254 (C-7b-iv-3):** option 1. An acceptance used in a native frame of an earlier tenure is excluded from a later
> cutover of the same carrier even without a bind; a new acceptance after the rollback is required, specified at the
> prospective-witness owner. This adds a restriction catalogue §7.6 rule 4 does not state; recorded as such.

### (a) Catalogue §7.6 rule 4 (l. 1171)

**Current:** "4. **First enactment**: `j` has not counted for any earlier tenure. `bind(j)`, the first admission at
which 1-3 held and that started a tenure, is a function of the ledger."

**Proposed:** "4. **First enactment**: `j` has not counted for any earlier tenure. `bind(j)`, the first admission at
which 1-3 held and that started a tenure, is a function of the ledger. For a cutover, `j` also must not have been used
in a native frame of an earlier tenure of the subject. An acceptance in the carrier's frame while the subject was
`NATIVE` in a tenure before the rollback that ended it is excluded from a later cutover of the same carrier, even
though it never bound. A new acceptance after the rollback is required (SD-254)."

The "iff" that introduces the rules (l. 1166) then covers rule 4 as amended.

### (b) Optional Manual §7.6 clause (Q3) (l. 637)

**Current:** "...its basis holding at integration, and it has not counted for an earlier tenure; so it counts for at
most one tenure."

**Proposed:** "...its basis holding at integration, and it has not counted for an earlier tenure, nor, for a cutover,
been used in a native frame of an earlier tenure of the subject *[Amendment A13, SD-254.]*; so it counts for at most
one tenure."

**Other places:**
- Register §7.6 row (l. 189, **ACCEPT**) becomes a REPLACE at the next G2 revision (§5.2).
- Catalogue §19.5's "A re-cutover after rollback is a new task, so a new enactment and run" (l. 2010) is consistent
  and unchanged.
- Q6's open case (RQ-3) is not covered by this text.

**Build:** the 7b-iv draft's R2 specifies this at the shared preflight witness owner (`enactment_preflight` /
`_cutover_proof`, `Support.prospective_witnesses`, `Support.binds_tenure`). Eligibility is filtered before witness
selection, and with `jpre` the only witness the integration is refused `ENACTMENT_CUTOVER`. That is affected
regression on 7b-i's condition-3 tests and a cache bump. Accepting this batch makes the owner text match R2's
decided rule, and the L10 "beyond rule 4" disclosure closes.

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

**Build:** 7b-iii's R3 and its T5, T6 and T16, and 7b-iv's R7 with T1 and T16, already use SD-250 and SD-251. The
register row makes them the register's reading. Accepting this batch adds the §19.7 wording.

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

**Other places:** §19.1's unit rule (l. 1228) already says a unit leaving `NATIVE` goes only to a `LEGACY(p)`
subject. Register revision-10 row 1 and the §19 row stay as they are, except for §5.1.

**Build:** none. 7b-iii is already built to SD-228 and SD-250 in its draft. **Classification:** wording alignment of
SD-228 and SD-250.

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

**Build:** none. 7b-i's R4/T7 (built) read (d) on the unchanged revision (Q8).

**Classification:** wording alignment of SD-232. Accepting it makes SD-232 (d), today a register reading, into D3
text, which is what W3 routed here. It is stated here, not hidden.

## 3.9 Item A13.9 — T2: a subject with no cutover has no rollback (disclosure)

**Routed text** (round batch 10, l. 1265-1266, verbatim): "**T2, conditional on C53 (c)'s recommended reading:** a
subject `NATIVE` at genesis has no version rollback, and §32.2 does not disclose it."

**Decision:** C53 (c)'s recommended reading was taken (SD-228, l. 1709-1717: "T2 (a subject `NATIVE` at genesis then
has no rollback) goes to the later Manual batch"). Register row 1: "with no cutover ... it is refused".

### Manual §32.2: new bullet after "**Units.**" (l. 1909)

**Proposed:** "- **Subjects with no cutover.** A subject with no enacted cutover of its own, including one `NATIVE` at
genesis, has no version rollback: §19.7 resumes only the `LEGACY(p)` a subject's last enacted cutover came from. Its
units can still leave by unit rollbacks into `LEGACY(p)` subjects (§19.1). *[Amendment A13, SD-228.]*"

**Not decided, left with SC-L9T1-1 (SD-226):** whether such subjects should have a rollback route, and how G4's
per-subject "demonstrated rollback" applies to them. **Classification:** disclosure of a decided consequence. No
meaning changes.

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

**Build:** none. L9e is built to SD-233. **Classification:** wording alignment.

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

**5.2 §7.6 row (l. 189), ACCEPT to REPLACE:** add catalogue §7.6 rule 4's SD-254 restriction (A13.4 (a)).
Evidence: 7b-iv's T4 (`jpre` sole witness refused `ENACTMENT_CUTOVER`; `jpost` counts; count-`jpre`, exclude-`jpost`
and record-age mutants).

**5.3 §19 row (l. 209), ACCEPT to ACCEPT with REPLACE** of catalogue §19.5's fenced-carrier sentence (A13.3 (b)) and
of conditions 2 and 6 and "the cutover gate" (A13.7, A13.8, editorial). Evidence: 7b-iv's T9, T10, T12, T14, T15,
T17 and T24.

**5.4 Revision-11 row 2 (b) (l. 445):** no text change. It binds on this batch's acceptance. The status lines and
case labels change as A13.1 says.

## 6. Lifecycle lines to apply on acceptance (proposed)

- **Front matter:** `amendment_a13: accepted (SD-n; stakeholder decision record item m) after the different-family
  Review of <commit> passed it; REREVIEW (§10.2, catalogue §10.2), post-fence validity (§19.5, §32.2), the
  pre-cutover baseline per subject (§0.4 B3, §19.7, §29.7), cutover condition 2 (§19.5), the no-cutover disclosure
  (§32.2)[, §10.3's next step, §7.6, §15.1 as chosen]`. Append to `amendments_accepted` the proposal blob and the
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

A cross-family D3 Review of this file against the bound sources. It should check:
- each quotation is verbatim;
- each proposed text applies its decision and nothing more, with the three optional edits judged on their own;
- the register-row texts (§5) match the decisions;
- nothing in §4 is decided here.
