> **Filed check record.** Same-family recheck of amendment A22 revision 3 at `0672c816`. Verdict: **NO-PASS**, R3-B1 and R3-B2, repaired in revision 4. Copied verbatim from scratch below this line.

# A22 revision 3 recheck: NO-PASS

Same-family (Claude) D3 recheck of `0672c8163c937acbfdcfda1dd2dd110c87e224a7`, branch `claude/a22-draft`, under SSDP 7.2.1.
Reading only. Nothing was run in this round. Two earlier logs are cited.

The core rule stands. "Reviewable" is now sound, and leaving SC-COVER-1 out is right. Two of the three edits added for
Codex's review (E8, and E9 with E10) state rules that disagree with the build or the register. Both repairs are text only.

Paths: D = `qualification/ssds80/PROPOSED-ITEM-LEVEL-WAIT-AMENDMENT-DRAFT.md`; M = `orchestrator/docs/ssds-8.0-architecture.md`;
C = `orchestrator/docs/ssds-8.0-mechanism-catalogue.md`; R = `workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md`;
I2 = `workplans/active/SSDS-8.0-G2-INTEGRATION-DESIGN.md` l.675-678; E32 = `workplans/active/SSDS-8.0-G2-PHASE-E-PLAN.md` l.148;
items.py = `orchestrator/src/ssds/derivation/items.py`.

## Blockers

### R3-B1. E9 and E10 state a narrower rule than the build has

E10 says the whole-set split is "the one exception", only when no part is `OPEN`, and that this "changes no rules system's
behaviour". E9 has the same condition. The build has no such condition.

- `_valid_partition` (items.py l.993-999) passes a limited set only when the holder is a **part**. For the whole item it
  passes `None`. `partition_violations` (`plans.py` l.306) then lints against **all** the item's obligations. It reads
  neither the parts' state nor the rules system.
- **Observed counterexample.** In `manual-contain/done/31-a22exit.log` l.1-2, an objection naming no part was answered by
  a split of the whole set {o1, o2}. Admission accepted it. Afterwards old part 1 stayed and old part 0 was gone. `parts`
  (items.py l.1087-1108) drops only an old part that was `OPEN` at the split's admission. So a part was open, and the
  whole set was still the accepted one.
- This is a normal case, not a corner. E32 says an objection naming no part can veto the review of the work it judged and
  reopen that part, while its decision stays owed.
- By reading only: a spent-budget decision or a record-keyed decision on the whole item takes the same path.
- Under E10's text that accepted split is lint-invalid, because it should cover only the undischarged {o1}. The build would
  refuse the split E10 asks for. A builder who followed E10 would change behaviour on every system.
- A re-partition of one part is linted over **that part's** obligations (E32; items.py l.998), not over "the item's
  undischarged obligations".
- M §13.7's earlier words "(for a re-partition, its undischarged ones)" (M l.957) stay, and E9 does not say it qualifies them.

**Smallest repair.** Key the rule on what the decision is about, not on whether a part is open.

- E10, in place of "The one exception ... against that set; the earlier parts stay required, so one whose ... reopens":
  > Here and in this section's lint, "undischarged" reads by what the decision is on. A `PARTITION` answering a decision on
  > one part splits, and is linted against, that part's obligations and replaces only that part. One answering a decision on
  > the item as a whole splits, and is linted against, the item's whole obligation set; earlier parts discharged at its
  > admission stay required, so one whose predicate the new parts' changes break reopens, and the others are replaced.
- E9: "A split answering a decision on the item as a whole is of all its obligations, and one answering a decision on a part
  is of that part's, here and in the lint above (catalogue §13.7)".
- Cite the built lint beside E32. E32 gives the lint set for a part's split, but does not say it outright for the whole item.
- E11 (S-47): take "§13.7's whole-item split" out of "REPLACE, on `ssds-rules/4`". Record it as a reading of built behaviour
  on every system, beside R l.270. That row accepts §13.7's partition text and cites `repartition_lint_over_undischarged`.

### R3-B2. E8 keeps a list the register has replaced, so A22's own answer fails the minimum E3 points to

E8 keeps "output `content` on every unit the parts' latest integrated enactments changed" and adds `W` coverage with "**and**".

- R l.204 (SD-46) already puts `W` "in place of the `J`, retained-unit and 'latest outputs' clauses". R l.513 (SD-244) builds
  on that row. E8 would state the replaced clause again in newer text.
- E3 defines "reviewable" through the §4.3 minimum. Read literally, E8's first half needs an entry on each changed unit itself:
  - after a contained rescope, the only answer Admission accepts is the container's entry. It names no member, so it fails E8;
  - a removed member has no current unit to name;
  - a part's unowned output would need an entry on `ssds.unclassified`. §3 relies on `W` leaving that out.
- The built minimum is `W` coverage alone (`review_minimum_codes`, `orchestrator/src/ssds/admission/engine.py` l.2051-2067).
- E8 says "covering" but not what covers what. I found no containment rule in C §4.3 or M §5.10 (b). It is in I2 and
  SD-268 (a). E3 sends the reader to §4.3 for it, so the pointer ends where the rule is not stated.
- "where SD-244 binds" is unclear. SD-244 names no rules system, and the code has no system check (engine.py l.2035, l.2051).

**Smallest repair.** E8's new text:
> for an item-level review of a partitioned item (§13.7), output `content` covering every unit of its judged content `W`
> (Manual §5.10 (b); SD-46), retained work included, coverage being read as integration design I2 and SD-268 (a) state it;
> Admission refuses a passing review that lacks it, and an adverse one is exempt (SD-244);

Make the same correction in C §13.7, in the sentence just before E3's. It still says the review's "output `content` entries
[name] the parts' latest integrated outputs" (C l.1710). It should say they cover its judged content.

## Answers to the five points

**1. Codex's blockers.**
- **B1 is closed.** A22 no longer says what an entry covers. Codex's history is right by source. A heading that occurs twice
  resolves to `ABSENT`, while a longer path through it can resolve once (`resolve.py`, `_heading`). The container hashes `A`'s
  bytes and a fixed `ABSENT` for `B` (`view.py`, `cid`), so its revision holds. An absent parent skips the "member outside"
  test (`view.py`, `_partition_tests`). `inside` counts the child by membership (`view.py` l.307). Not run through Admission.
- **B2 is not closed** (R3-B1). The shared limit of three is now disclosed and matches the code.
- **B3 is closed for E1.** Its second half, on C §4.3, is not (R3-B2).
- **SC-COVER-1** describes both histories fairly and keeps "not shown" where it belongs. Two phrases need repair (N1, N2).

**2. "Reviewable".** It is well defined, and there is no second coverage rule. Adding entries never reduces coverage, so it
equals "some set of `EXACT` entries passes the minimum and holds now". The item-level code reads `W` and containment in the
target's fixed state (`workflow.py`, `covers_judged_content`), as §3 says. Admission and discharge call that function. It takes
a review record today, so the build must let the same owner accept a plain set of entries. Leaving SC-COVER-1 out is sound:
A22 calls the owner, so a later repair there reaches A22 with no edit. The exposure is slightly wider than disclosed (N3).

**3. E1.** Delegation is acceptable. M §10.3 keeps the general principle, and M §10.4 delegates its routes in the same way.
One rule does leave the Manual: that the review waits for a part at all (N4).

**4. E8 to E10.** E8 is not true to the register (R3-B2). E9 and E10 do not say what the code does (R3-B1).

**5. Contradictions and stale text.** Each old text in E1 to E10 occurs exactly once (11 of 11 checked, the example included).
E1 to E7 agree with each other, with §3 and with Q-A22-1. The remaining contradictions are S-47 against E10 (R3-B1), E8
against E3 and §3 (R3-B2), and §3 against §8 (N2).

## Notes

- **N1. SC-COVER-1, "wherever the container resolves".** This can be read as "only where it resolves". The build counts members
  **whether or not** the container resolves. Use those words.
- **N2. §3, "It already lets a part stay discharged".** §8 says nobody has shown this through Admission. Write "could let".
- **N3. Exposure.** Q-A22-1 names the two recoveries. Add that a result wrongly read as reviewable also keeps route 4's decision
  from being derived, and that a recovery answered on such an entry can discharge the item.
- **N4. E1.** M l.176 says the catalogue is non-authoritative and the Manual governs a conflict. With the wait gone from the
  Manual, nothing there could govern one. Optional: begin with "on `ssds-rules/4` it waits while a required part is open, and".
  Keep the rest delegated.
- **N5. Revision history.** The revision 2 note names F-A22-3 and cell A22-12, which no longer exist. Add "(both withdrawn in
  revision 3)".

## The four required questions, for this round only

1. **Material findings.** R3-B1, R3-B2 and N1 to N5. I launched no agents.
2. **Realized results.** I produced and ran none, and prepared no gate evidence. I reread one log from my round 1 probes, which
   ran synthetic signed fixtures. I examined the revision 3 text, the Codex review, and the M, C, R, I2, E32 and stakeholder-record
   passages cited, with the code owners of coverage, partition, item routes and the Admission minimum. I did not examine: either
   SC-COVER-1 history through signed Admission; a whole-item split after a spent budget with retained parts, by execution;
   replay; `/1` to `/3` by execution; brief rendering; two items that share a work key.
3. **Variants.** None evaluated in this round. One candidate text was read. The earlier rounds' probes and reruns are counted in
   their own reports and in D §8. No selection was made and no held-out data used.
4. **D1/D2 authority.** No judgment here relies on accepted D1 or D2 authority, so I made no search for tensions against any. The
   authorities used are D3 text and stakeholder decisions on it. The tensions found there are R3-B1, R3-B2 and the open
   SC-COVER-1 and SC-RR-CONTAIN.
