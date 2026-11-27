# Claude same-family recheck of the repaired L9g.2 account draft (4b056db5) against Codex Astra's B1-B4

## SERIOUS CHALLENGE

**None.** The parent L9g detailing R2/R3/R8 is coherent for this check. The inherited challenges stay with their
owners: SC-G2/SD-125, SC-L9T1-1's G4 consequence and SC-7BI-S23-PLAN-WRITE-1 (SQ10). Nothing here touches them.

**Verdict: NO-PASS for PG12-Q step 1 (detail/check), on one narrow residual of B1 (R1 below).** B2, B3 and B4 are
repaired. B1 is repaired in substance: every row I sampled, delegated ones included, is accurate against the code.
R1 is a status defect in Q12. Two cases are held BLOCKED/UNEXECUTED even though their owner's decision was recorded
and the behaviour is built, with signed receipts, at gate-lift L8f. The document can settle this itself. It is not an
owner question. The repair is small and document-only. A bounded recheck of R1 and of the required corrections
C1-C3 is enough; B2-B4 need not be re-examined.

This check authorizes no build, makes no stakeholder decision, integrates nothing, takes no G2/G3/G4 decision and
lifts no F1.

## Binding and independence

- **Governing protocol:** SSDP 7.2.1. Checker: Claude family, not the author. Delegation: none (no agents launched).
  Routing: D3 software-design, Independent Review and Challenge.
- **Candidate:** `claude/l9g-account-repair` at `4b056db58e2f8d9e02ce36b2bdcec284e9254eb3`, parent `dfbe28a9`,
  base `a0788afb`. The orchestrator tree is `b1c522a5`: no code delta from the base.
- **Read-only clone:** `/tmp/claude-1000/l9g-recheck` (`$TMPDIR`). The main repository stays at `bc9b8dc7`, untouched
  apart from this file and `recheck/`.
- **SHA-256 of the files read:**
  - Account `f6763cac…e37e`
  - `Q07-Q16-CORE-AND-RP.md` `9c43bee9…1f1f`
  - `Q11-Q15-PIN-AND-PHASE-F.md` `6a5912ef…cba0`
  - `Q12-SECTION18.md` `cea7ed92…e422`
  - `Q13-SECTION19-OWED.md` `8a53337e…6efe`
  - `Q14-SECTION20.md` `424bcb3f…04e79`
  - `Q16-A10-CASE24.md` `13f1a168…a66a9d`
- **Common-mode limits:**
  - Same model family as the author and as the four delegated table drafters.
  - Shared fixtures and owners.
  - The author's report and repair evidence were read as data, and decisive claims were rebuilt from code.
- **PEM:** kept cold. This is a bounded document recheck, and no history-sensitive trigger fires. No PEM read, update
  or absence claim.

## Per Codex blocker

### B1: Q11-Q16 expansion. Repaired in substance, except R1

What I sampled by risk, mostly delegated rows the author says he did not read, all checked against test bodies and
product code at `b1c522a5`:

- **Q14, the strongest new claims. All confirmed by code reading.**
  - **14.52** (outside-set leg). `guide` is never admitted, so its id is unknown. `checks.referenced_records`
    includes `supersedes`, and `engine.validate` step 2 adds `REF_RECORD` before `_external_codes` runs. The test
    asserts only `[0] is False`.
  - **14.53** (`AUTH_SUPERSEDES` reachable only through the mandatory check). For an EXTERNAL consultation,
    `_supersession_authorized` returns True when it is adverse and on the same target. Meanwhile
    `named=[a, full] != standing=[full]` (`authorize._external_codes`).
  - **14.60** (`REF_TRANSFORMATION`). The frame names an unfixed transformation, which hits `engine.py`'s
    `named not in fixed` branch.
  - **14.31 and 14.32** (`REF_RECORD`). The cited consultation must be `ACCEPTED` with `trial.base(c) != F`.
  - **14.40 and 14.41.** These RECEIPT bodies match their rows exactly.
- **Q15.** `StructuralCheck._release_and_modes` emits exactly
  `Finding("STRUCT_MODE_MIXED", subject, "cutover source differs from the admitted mode")`, with fields
  `code/unit/detail`. The proposed assertion is correct.
- **Q11.** `Workflow._disagreement_obligations` derives
  `make("ADJUDICATE_DISAGREEMENT", {"record": a}, {"obligation": obligation}, holder=REVIEWER)` for a failing,
  admissible, non-stale assessment whose disposition is F. The stale branch makes the genuine-fix control empty.
  - Q11-06's expected value is right for today's code.
  - Note 4 of the table hands the question of whether "REVIEWER" is §6.7/§6.9's "owner" back to the assessment owner.
    That is a legitimate explicit return. Q11-04 and Q11-05 do not depend on it.
- **Q13 B-1..B-11.**
  - The messages match `mode_moves.subject_mode_problems` and the
    `EntryInvalid(f"the lifecycle record cannot be admitted: {problems}")` wrapper. Lists are repr'd, single and
    double quoting included.
  - H-5's `/3` path really reaches `subject_mode_problems`: `fixture` is True only on `/4`.
  - H-1..H-12 are build-ready: each gives a fixture, a literal regex or code, and an owner.
- **Q12, delegated RECEIPT rows.** 2a-3 (16 forms, lone surrogate skipped) and 2c-2 (exact `("REF_TARGET",)` per
  subtest) match their bodies.
- **Q16 A10.** The A10 table binds L9d's `REPLAYED`/`BUILDERS` by exact generated name. A build-time equality
  assertion on count and order closes Codex's "count alone" objection, and the N5 boundary stays explicit.
- **Focused run.** One job, 8 existing tests, OK. Details below.

**R1 (new blocker, residual of B1; owner: Account §5.12 and `Q12-SECTION18.md`).** Two rows are labelled
"BLOCKED/UNEXECUTED at Phase G (Q-G11/SD-115, Q-G12/SD-116)" with receipt "none":

- row 4c-7, "a foreign change's disposition; INTAKE's disposition step";
- the §5.12 summary row "Foreign-change disposition; INTAKE's disposition step".

Neither case is blocked:

- **The decisions exist.** SD-115 and SD-116 are recorded and routed to gate-lift S-2/S-3.
- **The behaviour is built.** `admission/engine.py:2054` `foreign_disposition_code` implements R162 steps 1-4.
- **Signed receipts exist at real Admission.** `test_gate_lift_l8f::S2Cases` (15 methods), `CarriedS3`, `EndToEnd`,
  `TheQuarantineEffect`, `F1AndTheGuard`, `EachOutcome` and `Views`.
- **They pass.** `S2Cases::test_foreign_change_disposition_admitted` passed in my focused run.

The table's own Note 3 found all this. The Account turns it into "may be stale … kept blocked here until [the
gate-lift owner] records it". That holds a decided, built case at a blocked status that no owner holds. Two
standards forbid it:

- R8 step 2: "blocked cases need their named owner's recorded decision". The decision is recorded, and it unblocks
  the case.
- Codex B1: "keep genuine blocked cases at named owners".

It also contradicts the Account's own practice. AB6 corrected exactly this kind of drift for #80/#81 ("stale TO
EXECUTE"). Left as is, Q12 would mis-account a built §18 disposition boundary, which parent R3 line 179 requires Q12
to "preserve … every disposition".

**Correction for R1.**
- **4c-7:** either bind the L8f receipts as RECEIPT/PARTIAL rows with oracle and boundary, or state that they are
  qualified outside Q12 at L8f/S-2/S-3, citing those receipts and records. Do not keep them BLOCKED.
- **5a-4 (offer intake, L8l), the same way.** The parent line 179 carve-out ("L8 offer extension evidence stays with
  L8/L9a") lets 5a-4 route by scope rather than by block. Name which of "step 5's rest" L8l actually built and which
  stays GR27/Q-G14.
- **2b-13 may stay BLOCKED.** The code still reads ABSORPTION entries only (`state.py:693`), so it is genuinely
  unbuilt. Its owner should still confirm whether SD-70/SD-105 hold it.

### B2: Q07 same-item test. Repaired

- **Status rows.** §4.1 and §5.7 mark the row PARTIAL/OWED. The different-item witnesses are kept only as related
  evidence, and the mandatory test is specified (`Q07-Q16-CORE-AND-RP.md` §A).
- **It discriminates.** `Support._prospective_candidate` admits a witness only if `s.enactment(made_in) == enactment`
  and the frame `structure_delta`s are equal. `State.acts` is also keyed on the frame's enactment.
  - The model's premises are the same item, the same obligation `o` (`prepare_candidate` resolves `o` by unit), the
    same `s1` triple (asserted) and a different enactment.
  - So an implementation that keys witnesses by item or obligation instead of by enactment would accept j1 at
    `e1_only` and fail the test.
  - `e2_own` is the positive control.
- **It is constructible.**
  - The e1 end follows the established "3a no frame (conflict)" latch (`items._end_at`). Both carriers edit
    `design.md` from the same base.
  - The item has budget 3 (`item_block`), so routing reaches `re-dispatch`.
  - A same-obligation re-issue through `issue_for(f.o)` is an established real path
    (`test_phase_g_7biv_recovery.reapply`, `test_gate_lift_l9d_publisher.reapply`).
- **C1 (required correction, not a blocker).** Q07-1 E4 as written is
  `f.submission(f.task, {"pkg/a.py": "a = 1\n"})` with no `slots`. That defaults to `ITEM_SLOTS` (`l3c.submission`),
  which lacks the AUTHOR block's required `o1_content`. Every same-fixture issuance passes `AUTHOR_SLOTS` (both
  `prepare_candidate` and `reapply`), so the E4 result is likely refused or unclean.
  - Simplest fix: use `f.prepare("item", {"pkg/a.py": "a = 1\n"})` for E4. It resolves the same `o`, passes
    `AUTHOR_SLOTS`, and asserts frame existence and clean conformance.
  - Narrow the construction-limit fallback. Only a refusal of a *correctly constructed* re-issue, or a real
    non-latch, goes to the 7b-i/items owner. A test-side construction error is fixed in the test.
  - Add the code's actual structure premise to `premise`:
    `frame_at(h, pos(j1), x1, e1).structure_delta == f.frame().structure_delta`. Without it, "same S" is only
    inferred from the triple. (By reading, both deltas are empty: neither candidate edits the manifest.)
- **Minor wording.** §A says "no test … builds a second enactment of the same item after a first ended". That is too
  broad: both `reapply` helpers do, after an integrated and fenced e1. The conclusion stands: no same-item
  prospective-witness receipt exists.

### B3: 63ddf91 (a). Repaired

- **The premise is isolated.** 63a-1 runs after `prepare()` has admitted the result, with the premise asserted:
  `cutover.carrier(state, {"transformation": x}) is not None` and `records(..., "s1") == ()`. Only the declaration
  becomes ADMITTED.
- **The expected message is right.** In `transition_problems`, `form_problems` and the subject check pass, then
  `carrier("ADMITTED")` returns None. The message is therefore exactly "ENACTMENT_FRAME: a cutover needs an admitted
  producing result in a transformation frame", inside the `cannot be admitted: [...]` wrapper. `assertRaisesRegex`
  searches, so the regex matches.
- **Rest of the repair:**
  - There is no append and no effect.
  - 63a-2's positive runs on the same ledger.
  - The unit form is not substituted.
  - RP-63a is present.

### B4: RP trajectories. Repaired

- **Coverage.** There are 26 trajectories, and they cover every case Codex listed:
  - both halves of 63ddf91 (RP-63a, RP-63b/051);
  - #63's three elements (RP-63.1/.2/.3);
  - #71 with an UNGOVERNED source (RP-71.2-U, attempted after `prepare()`, so isolated);
  - #81's quiescence, unauthorized signer and missing decision (RP-81.q/.s/.d), each with its SD-230 code and no
    append.
  - They also cover every parent RP mark at lines 158-164 and 213-223: the §19 case, the six discriminators, #62/#63,
    #71/#72, #73, #76, #79 and #81.
- **Form.** Each row names a fixture, events, prefixes and literal values. Most event sequences are spelled out; the
  rest reuse an existing test's sequence by locator, which is resolvable.
- **Harness inputs.** The harness captures refused lifecycle attempts as inputs.
- **No negative is folded into a blocked positive.** RP-73, RP-79a, RP-f22 and RP-362 keep their negatives
  executable. RP-362's journal-variant negative is retained.
- **C2 (required correction, not a blocker).** §C step 4 says "a fresh `Admission` … against the pinned prefix".
  A lifecycle signature covers ledger, position and head digest, and `admit_lifecycle` reads `self.chain()`, then
  `self.held_head()`. Name the mechanism: `Replaying`'s `held_head` and `commit` overrides, or an equivalent subclass
  pinned through `held_head`. Otherwise a builder using a plain fresh `Admission` gets a "verifying approval" refusal
  at the later head, and the re-decision fails for the wrong reason.
- **N (not blocking).**
  - RP-61a/c (c) replays only D4 MIGRATE (admitted) and D2 MIGRATE (refused), plus RP-19 L4's D2 AUTHOR. Adding the
    `CarrierKinds` `("D4", "D3", "AUTHOR", False)` and `("D3", "D2", "AUTHOR", False)` ledgers would cover the other
    refusal direction cheaply.
  - RP-19 L2 publishes a D4 MIGRATE carrier with no cutover. I did not verify that this is admissible. If it is
    refused, it is a fixture finding for the builder, not an expectation change.

## "Could not expand" list

| Item | Disposition |
|---|---|
| `L8h::WrongTask` code | Genuine owner question. R178 gives no code, and static reading leaves `AUTH_ROLE_KIND` vs a principal-decision rule open |
| L8i items 1 and 4 | Genuine (an undefined owner predicate) |
| L8j/SD-200 envelope-only base | Genuine (no stated code) |
| EXTERNAL ADMITTED-frame rule | Genuine (8c-ii N1 deferral) |
| Dispatcher reissue | Genuine (7a slice 4 N3) |
| `integration_codes` full set | Optional subtest, acceptable |
| RP-63b `{OBLIGATION_PREDICATE_UNMET}` | Acceptable as flagged. The owner is R98 / design N14 (an ended candidate has no pending predicate). `Loser` T3 asserts only `assertIn`, so the exact set and `on_merits` False are hypotheses. Both are disclosed, and a different set goes back to 7b-i |
| **4c-7 SD-115/SD-116 (and 5a-4)** | **Not an owner question; R1 above** |

## Delegated findings: routed or lost

| Finding | Disposition |
|---|---|
| `ForeignChanges` unfailable test | Routed inside Q12 (2b-5 LIMITED, 2b-5s proposed) |
| 4b `ok("guide")` | Routed inside Q12 (`quarantines()` discriminates) |
| Two 2d test names contradicting their bodies | Named "rename owed to the 2d owner" in §5.12 and Note 1, but **not entered in AB6 or the L9g.4 hand-back list** |
| Stale UNEXECUTED rows (L8d/L8f/L8l) | Not routed: R1 |
| Stale docstrings; L8h receipt-header reconciliation; "new-protocol owner" citation | Only in table notes and §5.13/§5.14 prose |

**C3 (required correction, not a blocker).** Add each non-Q item to AB6, the L9g.4 hand-back corrections, with its
owner, so that it is discoverable and not lost: the 2d renames, the stale-docstring and comment fixes, the L8h header
reconciliation and the R146 qualification of 2c's "enacts nothing".

## Sampled and not sampled

**Sampled:**
- The Account (whole); `Q07-Q16-CORE-AND-RP.md` (whole); the Q11 rows; Q12 parts A, B, C and F/G with its notes;
  Q13 parts A, B and H; the Q14 supersession, floors and import rows; the Q16 A10 header and tail.
- Parent R2/R3 RP marks and R8.
- Product code:
  - `cutover.py` `carrier`, `transition_problems`, `conditions`;
  - `enactment._cutover_proof`;
  - `support._prospective_candidate` / `prospective_witnesses`;
  - `state.acts`;
  - `items.pending` / `candidate_end` / `_end_at` / `route`;
  - `engine.admit_lifecycle` (MODE_TRANSITION branch) and step 2;
  - `authorize._external_codes` / `_supersession_authorized`;
  - `structural._release_and_modes`;
  - `mode_moves.subject_mode_problems`;
  - `unit_cutover.transition_problems`;
  - `workflow._disagreement_obligations`;
  - `engine.foreign_disposition_code`.
- Fixtures: `CutoverFixture`, `SignedCarrier`, `Premises`, `CarrierKinds`, l9d `Replaying`, and the
  `Loser`/`t20`/`Window` tests.

**Not sampled:**
- Most Q12/Q13/Q14 RECEIPT rows (I read roughly a dozen of about 300).
- Q15 rows Q15-01..60 except the source-mode rows.
- The pinned scratch tables `q13-section19-agent.md` and `r3-s5-batch10-agent.md`.
- Every RP-row event sequence's executability.
- §4.3-§4.5 bodies.
- The L9d builder internals.
- Real ledgers, full regression, security and performance, G2/G3/G4, and D1/D2 scientific adequacy.

## Execution

- **Load before the run:** `/proc/loadavg` `0.33 0.67 0.82`.
- **One job, serial:** `/tmp/claude-1000/ssds-runtime-20261115/bin/python`, `PYTHONPATH=src -B -m unittest`, from the
  clone's `orchestrator/`. It ran:
  - `test_gate_lift_l8f.S2Cases.test_foreign_change_disposition_admitted`
  - `test_phase_g_step8c_ii.Supersession` (4 tests)
  - `test_phase_g_step8c_ii.TwoExternal.test_the_standing_set_is_the_triples_own`
  - `test_phase_g_step2c.ByAHuman.test_a_target_that_does_not_exist_is_refused`
  - `test_phase_g_7bi_conditions.ConditionPredicates.test_t15_source_mismatch_is_no_frame_not_permission`
- **Result:** 8 tests, 9.79 s, OK, exit 0. Log: `scratch-l9-2026-11-20/l9g-account/recheck/focused-recheck.log`.
- **What it shows:** these are unchanged tests. They show that the receipts still pass and that the L8f behaviour R1
  rests on is live. They do not test any proposed expected value.
- **Not run:** mutants, probes and the full suite.

## Required answers

1. **Material findings:**
   - **Blocker:** R1.
   - **Required non-blocking corrections:** C1 (the Q07 E4 slots and fallback, plus the structure-delta premise),
     C2 (the lifecycle re-decision pinning) and C3 (hand-back routing of the delegated findings).
   - **Notes:** RP-61a/c (c) direction; RP-19 L2 admissibility unverified; the over-broad "no second enactment"
     sentence.
   - B2, B3 and B4 confirmed repaired; B1 repaired except R1.
   - No SERIOUS CHALLENGE, and no scientific finding.
   - No agents launched. The only tool output with findings is the focused run above.
2. **Realized results or gate evidence:**
   - **Yes, gate evidence.** This recheck is PG12-Q step-1 decision evidence. It is not a scientific result, a gate
     decision or a build.
   - **Null envelope, examined:** what is listed under "Sampled" plus the 8-test run.
   - **Null envelope, not examined:** what is listed under "Not sampled".
   - Materiality was judged against R8's concrete-expansion, exact-oracle, real-owner, genuine-block and RP
     requirements. Green unchanged tests give no null for the unexamined surface.
3. **Variants:**
   - **One candidate reviewed.** Zero analysis, pipeline, preprocessing, model, parameter or mutant variants. No
     held-out data.
   - **One focused test invocation**, chosen before the run by risk to the delegated claims and to R1's premise. No
     rerun, and nothing was changed after seeing results.
   - **Lineage:** the prior Codex check, the author's repair and its four delegated analyses are earlier work. They
     were read as data and not recounted. Their search histories are unverified by me, so this count covers this
     recheck only.

**Return route.** The author repairs R1 and C1-C3 in a document-only revision. That needs a bounded recheck of the
changed Q12 rows, Q07 §A E4 and premise, §C step 4 and AB6; cross-family or same-family, as the review allocation
decides. Product behaviour is unchanged, and there is nothing to return to a build slice.
