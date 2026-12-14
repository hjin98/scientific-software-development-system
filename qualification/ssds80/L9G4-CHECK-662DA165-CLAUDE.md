# NO-PASS: L9g.4, commit 662da165 (hand-back revision 4)

Same-family independent check, fresh context, SSDP 7.2.1. Candidate `662da165` on `claude/l9g4`, parent `ac86f8df`,
read in `/tmp/claude-1000/l9g4-check`. "HB" below is `workplans/active/SSDS-8.0-G2-L9G-3-4-HAND-BACK-DRAFT.md`;
"Account" is `workplans/active/SSDS-8.0-G2-L9G-2-ACCOUNT-DRAFT.md`.

**SERIOUS CHALLENGE to accepted authority: none found.**

Two blockers:

- **B1.** N27 is closed on a claim that execution refutes. The history behind it is also a live product defect.
- **B2.** The list the stakeholder is asked to dispose (S12) leaves out cases the Account marks OWED or UNEXECUTED.

What holds: the two repinned literals, the "no production change" claim, the SC-G2 and SC-RR-1 closures, and the
Q13/Q14 to A21 mapping.

## Blockers

### B1. R-L9g4-1's general claim and N27's closure are false

**Claims.**
- HB R-L9g4-1 (HB §1): "This also answers N27's theme: a code beside the pending check's is another failed check, not a
  derivative to suppress."
- HB N27 (HB §4): "Closed as a question by R-L9g4-1: codes beside an ended **or suppressed** integration each report a
  failed check."

**Counterexample, run through the real signed Admission.** The fixture is the repository's `/4` `_recutover_fixture`
with an AUTHOR item carrier. A named offer takes the same path and bytes as candidate X; it is absorbed and then
rejected by an admitted disposition. X has an admitted `REVIEW` PASS, and `integration_due` says `due=True, unmet=()`.
The integrating request then gives:

```text
review_codes  -> ['REF_REVIEW']
pending_codes -> []                              (X is still pending)
request_codes -> ['OBLIGATION_PREDICATE_UNMET']
INTEGRATE REJECT ('OBLIGATION_PREDICATE_UNMET', 'REF_REVIEW')  integrates None
afterwards: candidate end None; X pending; integration_due still True, ()
resubmitted: same REJECT, one more entry appended, X still pending
control (only the predicate trial suppressed): REJECT ('REF_REVIEW',) integrates X; X ended
```

The pending check passes here. `OBLIGATION_PREDICATE_UNMET` (OPU) comes only from trialling an *empty* entry after the
integration is suppressed: `orchestrator/src/ssds/admission/engine.py:1587-1603` sets `change = None`; the
`target_refused` exemption at 1628-1641 does not cover `REF_REVIEW`; `legality.py:150-158` then adds the code. So OPU
is not another failed check. It is a derivative, and it makes a merit refusal non-merit.

**Why it matters.** It is the behaviour L8l's detailing rules out.
`workplans/active/SSDS-8.0-G2-L8L-DETAILING-DRAFT.md:14-18` says `REF_REVIEW` is a merit failure starting a new
iteration, no redundant OPU may mask it, and a pending item must not be parked indefinitely.
`qualification/ssds80/L8L-DETAILING-RECHECK-DDC13EDD-CLAUDE.md:32,49` says the same. L8l's existing test
(`test_gate_lift_l8l_admission.py:188-212`) covers only a principal's claimless contract, where no trial runs. This is
the same defect class as F-RP79B, which was repaired.

**Reach.** The code predates this commit (the `REF_INTAKE`/`REF_REVIEW` line dates from `1c5d7a8e`, 2026-11-14). My
history used the fixture's `fixture_offers=True` switch and an opened `entry_policy`, so this is not shown to happen on
a deployed policy. By reading only, `REF_INTAKE` takes the same path; I did not run it.

**Owners and required repair.**
- *Accounting (L9g.4):* limit R-L9g4-1 to the observed no-frame history. Reopen N27 with this history. Correct
  "Nothing is newly buildable" (HB §3.3).
- *Product (the Admission suppressed-integration owner, L8l's merit wiring):* repair it, or obtain a recorded
  disposition. Discriminating cell: an **item** carrier with a standing adverse named offer must give exactly
  `("REF_REVIEW",)` and end X.

F-RP63B's own disposition is not affected. On that history X has ended, so the pending check fails by itself.

### B2. The residual list for S12 is incomplete, and one attribution to SD-304 is too wide

HB §6 says L9g.4 completes when the recheck passes "and the stakeholder answers S12", and it presents §3.3's table as
"the residual list". R8 of the L9g detailing requires an "authorized disposition for any unexecuted mandatory case".
The table was built from the Q-table blocked lists only. The following are in neither the table nor SD-304.

1. **The Account's own R3 rows marked OWED** (Account §4.3 and §4.4). The L9g detailing (R3) retains all 48 batch-10 IDs
   and calls the remaining elements of #37-#42 "TO EXECUTE".
   - #5 element 2; #21 elements 3-4; #23 element 1; #27 condition 5 as an isolated integration wait;
   - #39; #40 elements 3-4; #41 elements 1, 3 and 4; #42 elements 1-2; #47;
   - #14/#74, unit `NATIVE` to `UNCLASSIFIED`; #68, the native condition-1 consumer.

   These are not in PG12-Q's Q01-Q16 families as such. I searched the hand-back's revisions 1 and 4, the PG12-Q
   records, the active plans and `orchestrator/tests/ssds` by case name and by ID, and found no later receipt or
   disposition. A test that covers one without naming it could have escaped that search. If so, the fix is to bind it.
2. **D34:** the revision-11 assembly rerun. Revision 1 said "not recorded as done"; revision 4 says only "Kept, as
   revision 1", so S12 does not show it.
3. **Account, 441cf5c N8:** the "until adopted" and "until realigned" legs, UNEXECUTED. The Q12 table's blocked list
   says the realignment chain was built later (L8c), so one of the two may only need a receipt bound.
4. **Q12's blocked list (line 201):** GR27's unconsumed advisory computation and the §18.1 wording questions, which
   "remain, at their owners".
5. **Account #69:** the exact `LEGACY` to `UNGOVERNED` no-record case is "untested". HB's P1 row carries only the code
   question, and S14 asks the stakeholder to accept the built code for it.

**Wrong attribution.** HB §3.3 lists "adopted-A" as disposed by SD-304 (c). SD-304 (c) names SC-G2's P cases, SD-111's
positive move, the A12 cases and the 362af9f reissue leg. The Account keeps the adopted-A frame as its own row,
separate from A9-G27's six A12 cases. If the author reads it as one of "the A12 cases", the row must say that is a
reading. Otherwise it belongs in S12.

**Consequence.** S12's recommendation says "none has a defined, buildable positive case today, or each is refused or
gated by a decision already made". That is not true of item 1: those cases have literal expected tuples in
`L9A-CASE-INDEX-ADDENDUM-5BD71A21-CLAUDE.md`, and most look buildable. Answering S12 as written would complete L9g.4
with mandatory cases unmentioned. The omission dates from revision 1 and was not caught by the round-238 checks.

**Owner:** L9g.4 accounting. Give every Account §4.1-§4.7 OWED, PARTIAL, BLOCKED or UNEXECUTED leg a receipt, a build or
a row in S12, then restate the recommendation and "Nothing is newly buildable".

## Notes

**D4 readings (question 1)**

- **N1, R-L9g4-2 holds as a D4 reading but is slightly overstated.** Catalogue §1.2 says keys are taken "for each
  declared `id`", with `⊥` for an absent key. That does not contradict the reading. §1.9's checks never make a missing
  `role` or `scope` an error, so nothing says a missing role is meant to be refused. But §1.2 marks `kind` required,
  `subject` defaulted, and `part_of`/`renamed_from` optional, and leaves `role` and `scope` unmarked. "Required" is
  therefore also open. The catalogue line needs the normal acceptance of accepted text, so §5 should say that rather
  than list it only as bookkeeping for the next batch.
- **N2, R-L9g4-3 follows** from I1 end 2, F35 and 7b-iii R7/R11. Revision 4 drops the asymmetry revision 3 disclosed: a
  missing `REVIEW(X)` keeps X pending, but an open item gate does not. Restore that line.
- **N3, R-L9g4-1's scope.** "A carrier that has already ended without a frame" is wider than its three-code set. When
  `integration_frame` returns a code, `integration_codes` returns only that code. Also, two of the "three independent
  checks" share one cause, the missing frame.
- R-L9g4-4 holds. None of the four decides something only the stakeholder may decide, apart from N1's clarification.

**The repinned cells (question 2)**

- **N4, RP-63b cannot show what its docstring says.** I forced `pending_codes` to return nothing, and the cell still
  passed, because the trial supplies the same OPU. It also passed with the trial suppressed. Its assertion
  `on_merits(set(got.reasons) - {OPU})`, labelled "the pending check decides", is a constant after the exact-set
  assertion. The literal is right; the attribution is untested. Assert `candidate_end` "3a" and `pending_codes`
  directly.
- 2b-12 and the strengthened `test_s3` assertion are sound: they use the real parser and quarantine, and 2b-12 also
  checks that writing the defaults out gives the same declaration. All three cells pass.

**Closures (question 3)**

- SC-G2 and SC-RR-1 meet their closing conditions (SD-302/304/313/319; SD-309/319), with limits stated.
- **N5, SC-F-REBASE-REVIEW-1 is ready to propose, but its locators are wrong.** End 9 was built at gate-lift revision
  221; revision 220 only commissioned it. The sentence keeping the entry open for partitions is in revision 221
  (about lines 7757-7788). HB §1 cites revision 220 for both.
- **N6, SC-GP-R1 is ready to propose, but two details are wrong.** The quoted condition is not verbatim: the source says
  "it closes only once the missing-record source is built ... and qualified at its real owners". The kept limits cite
  N7 (PLAN and the holder class); N14 (A18's limits) is the relevant one. SD-305 waits for its owner's proposal, so
  name the owner making it.
- The other dispositions I traced are supported: SC-LG-1, SC-S3-CARRIER-GATES-1, SC-7BI-S23-PLAN-WRITE-1, SC-7B0S2-C1,
  SC-7B0S2-W1, SC-A21-1 and SC-A8-CYC. The first few carry no citation in revision 4.
- **N7.** HB §1's "Open at revision 4" omits SC-F1 and SC-U4, which the G2 register keeps open. D37 carries SC-F1.

**A21 mapping (question 4)**

- It holds. The four named tests exist and pass (4 tests, OK). E-1, E-3 and Q14's reliance row have a consumer admitted
  at `P`. **N8:** GR6's twin (`test_l7`) asserts `valid == P` after the imported subject moves, but admits no consumer.
  Say so in the row.

**Text and counts (question 6)**

- Verified: 38 D rows (21 kept, 13 changed, 4 closed); N1-N35; the 11 closed rows; 3 `expectedFailure` decorators (a
  fourth grep match is test string data); `orchestrator/src` tree `0044da31`, identical to `fb4f12fb77`; the four blob
  ids; `13c75a02`, `e7a7ca6a` and `efe4be13` are ancestors and are what they are cited as.
- **N9.** The N-list header still says "N1-N18, N21 and N22 unchanged ... N23-N27 added", which contradicts its closing
  line.
- **N10.** §3.2's F-RP79B row still points to "the coordinator's decision (§1)", which revision 4 removed.
- **N11.** §7 says the three changed test modules are "in the runs above", but no run is given. The results are
  deferred to a plan revision, so this commit carries no receipt for its own tests.
- **N12.** The corrections in the Phase G plan, the 7b-iii detailing, the gate-lift plan and the tables are true where I
  checked them, and mostly dated annotations. A few Phase G status sentences (about lines 12, 26 and 44-52) are
  rewritten in place. That is acceptable for status text, but the old wording is now only in Git.
- The Phase G plan's front matter does not parse as YAML. It failed at the parent too, so this commit did not cause it.

## Not examined

- The full suite; whole modules, including group 7 and A21; the RP-63b cell inside its full module run.
- `REF_INTAKE` on an item carrier (reading only); B1 on a deployed policy or through the Dispatcher.
- Bodies of every test behind the Account's RECEIPT rows; whether an unnamed test already covers a B2 item.
- Each entry of the REREVIEW detailing §11 against N26 and N30; A13's text against D21; D31's gate half.
- Real ledgers, the network, the shadow boundary, PEM, performance, security, and G2/G3/G4 adequacy.

## Required answers

**"Report your material findings, including from any tools or agents you launched, or state that you have none."**
B1 and B2 above, and notes N1-N12. I launched no agents. The findings come from my reading, the repository's tests and
two probe scripts in `/tmp/claude-1000/l9g4-check-scratch/zz/` (`probe_offer.py` for B1, `probe63b.py` for N4).

**"Did your work, including any tools or agents you launched, produce, run or review realized results or prepare gate
evidence? If so, give your null envelope: what you examined and what material areas you did not."**
Yes, engineering check evidence only; no scientific result and no gate decision. I ran seven repository tests (3 and
4, all OK) and two probes, on synthetic signed fixtures. Examined: the commit's diff; HB revisions 1, 3 and 4; the
Account and its tables; the cited stakeholder decisions, plan and register passages; and the Admission, legality,
conformance and manifest code behind the readings. Not examined: the list above.

**"Did your work, including any tools or agents you launched, evaluate more than one analysis, pipeline, preprocessing,
model or parameter variant, including changes made after seeing results, even bug fixes? If so, give count and kind,
selection criterion and data including held-out reuse, and lineage including delegated or resumed work, without
double-counting overlapping trials; where earlier history is unavailable, a known lower bound, unknown interval and
claim limit."**
No scientific analysis or model variant. Five code-behaviour conditions were run: RP-63b as built, with the pending
check silenced, and with the trial suppressed (3); the offer history as built and with the trial suppressed (2). Each
was chosen to test a stated claim, and all are reported. At least two earlier runs of the offer probe failed on my
fixture (`REF_BASE`, no ancestry function) before reaching the target history; I fixed the fixture and changed no
expectation. The data are synthetic fixtures, with no held-out set. The work was resumed once after a context
summary, with nothing delegated. The author's earlier trials are known to me only as HB §7 reports them.
