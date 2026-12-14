# NO-PASS: recheck of L9g.4 at 0f234357, on one narrow blocker

Same-family recheck, SSDP 7.2.1. Diff `662da165..0f234357`, read in `/tmp/claude-1000/l9g4-recheck`. "HB" is
`workplans/active/SSDS-8.0-G2-L9G-3-4-HAND-BACK-DRAFT.md`.

**SERIOUS CHALLENGE to accepted authority: none found.**

- **First B1 (masked offer refusals): closed.** The repair holds on every history I ran.
- **First B2 (incomplete account): closed except for one row.** That row is the blocker below.
- The blocker needs one small cell or a corrected row. Nothing else has to be reopened; a check of that diff is enough.

## Blocker

### R1. One S12 row has a buildable case, so S12's premise is false for it

**Claims.**
- HB §3.3's residual table lists "RP-71.1/72.2: the `UNGOVERNED` to `LEGACY` pair on `/3`", and gives only "Disclosed" as
  the reason it is unexecuted.
- HB §3.3 says "Nothing else in these lists is known to be buildable now."
- S12 recommends accepting every row as a limitation, because each is refused or gated, waits on an unbuilt mechanism,
  has no defined construction or value, or is assigned to L10: "§3.3 says which." "Disclosed" is none of these.

**Evidence.** The recorded reason is "no `/3` U-source fixture" (`Q07-Q16-CORE-AND-RP.md:118`; `rp_71_1_72_2`'s docstring,
`test_gate_lift_l9g_group7.py:4255-4259`). That is not so:
- the fixture exists: `test_gate_lift_l8k_unit_transition::UngovernedSourceMove` (`:188`);
- this candidate's own new cell `UngovernedSourceFrame.test_s5_71_1_…` already uses it on `/3` for exactly the two
  `ENACTMENT_FRAME` refusals.

Only the replay half was missing. I ran it with the group-7 harness (`built`, `holder`, `run.refused`, `run.replay`):

```text
[Q16 replay] test_u_l_replay: 8 entries, 4 ADMISSION re-decided, 3 admitted and 2 refused lifecycle attempts
re-decided, rp over 8 positions, checkpoints [0, 1, 5, 6, 7]   ... ok
```

**Why it blocks.** HB says L9g.4 completes when the stakeholder answers S12, so S12's grounds must be true for each row.
As written, the stakeholder would be asked to waive a required replay case that already passes.

**Owner and repair:** L9g.4 accounting / PG12-Q. Either add this trajectory beside `rp_71_1_72_2` and remove the row
(preferred; about 20 lines, seconds to run), or state the true reason. Correct the docstring either way. The probe is
`/tmp/claude-1000/l9g4-check-scratch/zz/probe4.py`, class `RP`.

I read the other S12 rows against their recorded reasons and found no second case of this kind. "Reachability
undetermined" (Q13 F-5) and "only if made mandatory" (Q15-48) are honest reasons, though S12's summary does not name
those two categories.

## Question 1: F-L9G4-1's repair

It holds. Item carriers, real signed Admission:

| History | Result | X |
|---|---|---|
| `/4`, clearance lost after review (repository cell) | `("REF_REVIEW",)` | ends |
| `/4`, late unnamed offer after the review | `("REF_REVIEW",)` | ends |
| `/4`, named offer rejected (repository cell) | `("REF_INTAKE",)` | ends |
| `/4`, two named offers, one rejected and one undisposed | `("REF_INTAKE",)` | ends, as L8l requires for the mixed set |
| `/4`, two named offers, none disposed | `REF_INTAKE` and OPU | stays pending |
| `/4`, two named offers, one absorbed and one undisposed | `REF_INTAKE` and OPU | stays pending |
| `/4`, unnamed offer, X not yet reviewed | OPU | stays pending |
| `/3`, clearance lost after review | `("REF_REVIEW",)` | ends |

(OPU is `OBLIGATION_PREDICATE_UNMET`.)

- **The cells discriminate.** Both pass on the candidate. Both fail against `662da165`'s source with exactly the masked
  pair.
- **No claim check is lost.** `Legality.request_codes` skips only the discharge predicate when no trial is given.
  `pending_codes` still checks every claim, and the already-discharged check still runs.
- **Missing or unreadable offers stay waits.** `REF_INTAKE` is recorded as a merit only when neither occurs. By reading.
- **One-request and human-carrier paths are unaffected.** The merit set is passed only on the integrating-request path
  (`engine.py:1577`). By reading.
- **Freeze.** A frozen frame can give `REF_REVIEW` too, but its `FREEZE_` code keeps the refusal non-merit. By reading.
- **N27's remaining claim holds, by reading.** A merged or ill-formed frame is judged by the same test in
  `integration_codes` and in `candidate_end` (end 3a), at the same head. Merit refusals on an existing frame that
  Admission suppresses (`REF_TARGET`, a no-record exit) were already covered. I found no other masked merit refusal.

## Question 2: the residual cells

- **Accounting.** The record has 44 rows: 35 built, 5 bound, 4 not at the expected value. Every leg my first report listed
  now has a row.
- **Cells against the models.** I compared these with `cases_gl_cutover.py` and `cases_a11_model.py`: #20 element 5, #21
  elements 3-4, #23, #24, #27, #28, #32, #39-#42, #45-#48, S-5 #62, #68, #71, #73, #74. Histories and expected values
  match, with the limits the record states.
- **Runs.** Ten of them run alone: #21.3, #24.1, #28.2, #39 with #40.3 and #41.3, #41.1, #45, #47, both #68 cells, and
  N8 "until adopted". All pass. My mutant of #24.1 (a record from any iteration counts) is killed, at the second
  iteration's own record rather than at the wait assertion.
- **Bindings.** The bound tests exist and assert the stated values (#22, #63, #71 element 2, #79). The suite logs at
  `fb4f12fb` show their modules OK. D34's is real on the stated reading: `l9e_reruns` 61 tests OK, `7a_derived` 16 tests
  OK. D34 names no list, and the record says so.

## Question 3: readings and findings

- **R-L9g4-5 (#42) is right.** Catalogue §10.4 and the integration design's I1 end 4 end a candidate on a standing adverse
  review; the model uses `NO_PASS` to mean "no passing review". Correcting the register is left to S14, where it belongs.
- **F-L9G4-2 is real.** On a changed D4 subject, routing reads the authors as `UNKNOWN` and offers only the human; the
  classification rule gives the author's session. It fails closed, and S15 fairly leaves the choice to the stakeholder.
- **R-L9g4-1** is now limited to its history and true.
- **S13 and S14** are fairly put. S12 is not, for R1's row only.

## Question 4: the first report's notes

N1 to N11 are fixed. N12 needed no change. N4's cell now asserts the end and `pending_codes` directly.

## Notes on this revision

- **M1.** F-L9G4-2, N36 and S15 should say that the effect is on D3 and D4 acceptance. On D1 and D2 `ACCEPT` is
  human-only by rule, so the repair would not let an agent judge there.
- **M2.** The residual table is introduced as "unexecuted", but its last row (#42, S-5 #69) says "Executed". Move that row
  out, since it is S14's.
- **M3.** F-L9G4-1 has no `/3` item cell, though HB states its reach as `/3` and `/4`. My `/3` probe passes; a cell
  would be cheap. The mixed adverse-and-undisposed item case is also unpinned.
- **M4.** Q14's row 14.159 was "returned to the L8h owner", with the observed code `AUTH_ROLE_KIND` unpinned. HB does not
  mention it. Its refusal is tested; only the exact code is open. Add one line.
- **M5.** The undisposed-offer wait still carries a derivative OPU beside `REF_INTAKE`. It is harmless, since both are
  non-merit, but the set is not "one per failed check".
- **M6.** The full suite at this candidate is owed, as HB §7 says. This verdict does not stand in for it.

## Not examined

- The full suite (running, not read for a result) and whole large modules; the strengthened RP-63b cell was read, not
  rerun.
- The other 20 residual cells were read, not run. The author's nine mutations were not repeated.
- Missing or unreadable offers, the one-request and human-carrier paths, and a frozen frame with an offer: by reading only.
- F-L9G4-2 through the Dispatcher; what its repair would change elsewhere.
- Real ledgers, network, shadow boundary, PEM, performance, security, and G2/G3/G4 adequacy.

## Required answers

**Material findings, including from tools or agents launched.** R1, and notes M1-M6. I launched no agents. The findings
come from reading, repository tests and my probes in `/tmp/claude-1000/l9g4-check-scratch/zz/` (`probe_recheck.py`,
`probe3.py`, `probe4.py`, `mut_recheck.py`).

**Realized results or gate evidence; null envelope.** I ran engineering checks only, on synthetic signed fixtures. I
produced and reviewed no scientific result and no gate decision. Examined: the whole diff; the Admission, legality, offer,
item-end, frame and authorship code behind it; the model cases and account rows named above; and selected suite logs.
Not examined: the list above.

One process limit was broken once: a run moved to the background at its time limit while I started a short probe, so two
of my processes overlapped for under a minute.

**Variants.** No scientific analysis, pipeline, model or parameter variant. Engineering conditions run:
- the two offer cells on two source versions (candidate and `662da165`);
- six offer histories of my own (five on `/4`, with one ledger giving two of them, and one on `/3`);
- ten residual cells unmutated, and one mutant;
- one replay trajectory;
- one authorship probe on D4 and on D2. The D2 part took three tries: one fixture error, one carrier that changed nothing,
  then the intended one.

Each was chosen to test a stated claim, and every outcome is reported. No expected value was changed after a run. There is
no held-out data. This continues my first check of `662da165` (five probe conditions, reported there and not counted
again). The author's own trials are known to me only from the hand-back §7 and the residual record §6.

## Diff check e0470e09

**NO-PASS.** R1 is closed and the mixed-offer cell is right. Two other rows of §3.3's residual table do not have a true
reason: **R2** (Q13 F-5 is reachable and buildable) and **R3** (Q14's `EXTERNAL_*` frame row says "refused today", and the
case is admitted). No SERIOUS CHALLENGE. No production defect was shown. The diff changes no production file.

My recheck of `0f234357` missed both. It accepted F-5's "reachability undetermined" as an honest reason and did not
probe it, and it did not test the frame row's claim. Both rows were already wrong at that commit.

### Blocking

**R2. Q13 F-5, "Reachability undetermined".** It is determined by a short run, and the freeze is reachable through signed
Admission.

- *Never-effective triple:* a signed `CHALLENGE` of `p`'s prospective triple is refused `REF_TARGET`, before and after its
  prospective acceptance. This is the table's proposed construction, and it does not reach the freeze.
- *Formerly effective triple:* Admission accepts a target that any admitted position held (`engine.py`, `triples()`). On
  `l8i.NativeRestoration`: promote `p`, demote it, prepare, review and accept the restoration (the same triple), then
  challenge that triple through `by_human`. The challenge is admitted and the triple is `BLOCKED`.

| Demoted to | Findings | Signed integration | Σ | Control, no challenge |
|---|---|---|---|---|
| `ABSENT` | `FREEZE_DESTINATION` on `p`, "the prospective triple is frozen" | REJECT: `CONFORMANCE_FAILED`, `FREEZE_DESTINATION`, `OBLIGATION_PREDICATE_UNMET` | head and ref unchanged; `p` absent | ACCEPT |
| `NESTED` | the same, and `FREEZE_SOURCE` on `p` ("the current part's triple is frozen") | REJECT: the same three and `FREEZE_SOURCE` | head and ref unchanged; `p` in `s1` | ACCEPT |

The expected code is defined (catalogue §8.3 4(b), as for F-4), so none of S12's categories covers the row. Repair: build
it beside F-4 (the `ABSENT` form isolates `FREEZE_DESTINATION`), add the `REF_TARGET` negative, remove the row, and correct
`test_promotion_source_freeze`'s docstring and the Q13 table's F-5 entries. I ran `BLOCKED` only, not `PROVISIONAL` or `REVOKED`.

**R3. Q14, an explicit `ADMITTED`-frame rule for the `EXTERNAL_*` kinds, "Refused today by frame existence".** This is
true only of a transformation that no result fixes, which is all that row 14.60's cell tests. Its source (Phase G plan,
8c-ii check N1) gave the premise "no pending frame can exist under SD-70", and gate-lift L5 lifted that. On an `l8i.SignedCarrier`
(`/2`) with a git-pinned `EXTERNAL` unit and a real pending X:

| Record in X's frame | Result |
|---|---|
| `EXTERNAL_CONSULTATION`, `ACCEPTED` | admitted (a foreign frame gives `REF_TRANSFORMATION`) |
| `EXTERNAL_ACCEPTANCE` citing an admitted-frame consultation | admitted; `valid("model")` stays F while X is pending |
| Admitted-frame import citing X's consultation | refused, `REF_RECORD` and `STALE_BASIS` |
| Any of these kinds under F1's boundary | refused (`BoundaryRefused`; run with a consultation) |

I saw no unsafe effect, and F1 keeps it off the real ledger. I found no accepted text that requires the admitted frame, so
this is an open rule and not a defect. But the stakeholder would dispose the row in S12 on a false statement. Repair: state what
happens today; pin it, or put the rule to its owner as a question; and correct the docstring of `test_a_pending_frame_is_refused`
("neither kind is admitted outside the admitted frame").

### The four points

1. **R1: closed.** `RP-71.1/72.2-U` run alone: OK. 8 entries, 4 admissions, 3 admitted and 2 refused lifecycle attempts
   re-decided, and `rp` over 8 positions, the same as my own replay. Both refusals are `ENACTMENT_FRAME`, and the carrier's
   own frame is the control. The dict has 27 entries, so the pin is right. The account row and §3.3 are corrected.
2. **Mixed-offer cell: right.** One offer is rejected and one left undisposed; the result is `("REF_INTAKE",)` on merit and
   X ends. OK on the candidate. On `662da165`'s
   source it fails with `("OBLIGATION_PREDICATE_UNMET", "REF_INTAKE")`, so it discriminates.
3. **Notes.** M1 (S15, N36, F-L9G4-2), M2, M4 and M5 are fairly answered. M3 in part, and §3.3 says so correctly: the cells run on
   `/4`, and `/3` rests on my probes. M6, the full suite, is still owed and stated.
4. **Residual table.** R2 and R3 fail. Apart from the two notes below, I found the other reasons true and covered by S12.

### Not blocking

- **N1, Q13 G-5.** The case runs today: a `MANUAL` request based one position before its issue, with no scope break, is
  admitted. L8j's detailing calls the two positions "independent lower bounds", which supports that result on a reading. "No
  rule text gives the expected code" is arguable. Better: "needs a reading from the L8j owner; observed: admitted".
- **N2, Q15-48.** "Only if made mandatory" is true, but S12's sentence has no category for an optional case. Add one.

### Not examined

The two large modules as a whole and the full suite; F-5 under `PROVISIONAL` and `REVOKED`, and on `/3` and `/4`; what an X-frame
import does after X integrates, and the frame case on `/3` and `/4`; G-5 with a scope break between base and issue. The rows
whose reason is "not built" were checked by reading, not by a run.

### Required answers for this step

- **Material findings:** R2 and R3 above; N1 and N2 are minor. I launched no agents.
- **Realized results or gate evidence:** yes. I ran and reviewed synthetic signed-fixture runs that bear on L9g.4's acceptance. No
  scientific result. Null envelope: examined were the whole diff, the new trajectory, the mixed cell, the dict count, and the residual
  table (F-5, the frame row and G-5 by run, the others by reading). Not examined: the list above.
- **Variants:** no analysis or model variant, and no production or test file was changed. One unchanged candidate, plus one new
  cell on `662da165`'s source. Eight scratch scripts: one for the trajectory, three for F-5 (two challenge times; one early challenge
  that stopped at the frame; two demotions, each with a control), three for the frame row, and one for G-5 (two bases). The second and third F-5 scripts were written after seeing the earlier result. Criterion: the accepted code or the
  row's stated reason. Data: fixture ledgers only, no held-out data. Lineage: continues my two rounds on this step; their counts
  stand and are not repeated here. My first F-5 script also ran six imported test methods by accident (all OK), which I do not
  count as evidence. The author's own trials are known to me only from the records.

## Closing check 7601d1c7

**NO-PASS.** R2 and R3's cases are now executed, and every new or repinned cell is sound. Two statements in §3.3 are still
false: **R4** (the adopted-`A` frame is not unexecuted) and **R5** (a framed import does take effect). Both need text and small test
changes. No SERIOUS CHALLENGE, and no production defect was shown. The diff changes no production file.

### Blocking

**R4. "Phase G §4: a candidate frame with a non-empty adopted set `A`" is executable, and existing cells already execute it.** The
reason given ("Every integration is refused") is true of the integration, not of the frame. Phase G §4 made the frame wait for the
gate lift and for `A`'s element form. Both came: gate-lift S-8 settles the form, and L3's R32 admits a result with an `A`. I ran
`test_gate_lift_l7e::AdoptingX`'s fixture (signed, `/1`):

- the frame exists, with no structural finding;
- `records`' scope in the frame holds the adopted file, and its `entry_deltas` row reads `ADOPTED`;
- the key is quarantined in the admitted state and not in the frame;
- `REVIEW(X)` is admitted, is current in the frame and discharges its obligation.

`AdoptingX`'s own four tests already cover the decided review and the `SCHEMA_UNSUPPORTED` refusal on the empty, unmoved and merge
branches; `test_gate_lift_l4b::…test_an_adopting_rebase_frame_waits_for_a12` covers the rebase frame. Repair: bind the frame to these cells
(ideally with an assertion on the frame's structure), and keep only what does wait: an adopting **integration**, until A12
(SD-161). Say whether SD-304 (c)'s "A12 cases" already covers that. If it does, eight rows remain.

**R5. "Nothing effective follows from the framed record" is false once X integrates.** On the new cell's own `ExternalCarrier`, with
the carrier completed and published:

| Records | `valid("model")` while X is pending | After X integrates |
|---|---|---|
| Admitted consultation, import in X's frame | 0 (F) | **2 (T)**; the import is current |
| Neither (control) | 0 | 0 |
| Consultation in X's frame, import in X's frame citing it | the import is refused, `REF_RECORD` | 0 |

That is how any frame acceptance behaves, so it may well be right. But N37 asks whether the frame should be allowed, and the reader
is told that it has no effect. `ExternalInAFrame`'s docstring ("Nothing effective follows") and its assertion message ("a
frame record acts in its frame only") say the same. Repair: state the effect in §3.3 and N37, correct both texts, and extend the cell
through the integration. My last section listed this as not examined.

### 1. The nine rows

| Row | Result |
|---|---|
| Runs that read an `EXTERNAL` unit | Holds (read): no basis is derived for such a run, and a pin term is refused |
| `RECONSULT` under F1 | Holds: neither answer kind is in F1's accepted kinds; a consultation was refused when run |
| Non-git pins | Holds (read): `NotAGitPin` before any read |
| Q15-38 | Holds: `report_availability` has no caller |
| Step 11 | Holds (read): Q-G3 is still deferred |
| D5 registry | Holds: nothing in `orchestrator/src` |
| Phase G §4, adopted `A` | **Fails: R4** |
| N8, kind or domain delta | Holds. Run with a kind delta: a signed, attested `ABSORB` is refused `SCHEMA_UNSUPPORTED`. Restoring the declaration does release it |
| S-24's production pin | Holds (read): assigned to L10 |

### 2. The moved rows

- **F-5, G-5, `ExternalInAFrame`, 14.159, Q15-48, 14.60:** all pass (6 tests, 60 s). Three one-line mutants were each killed by their own
  cell: no freeze on the prospective triple; a base before the issue refused; a framed `EXTERNAL_*` refused. 14.159 and Q15-48 now pin
  exact codes, so they discriminate by construction. `ExternalInAFrame` stops too early (R5).
- **F-9: the binding is fair.** Cutover and promotion use the same filter (`_prospective_candidate`). I also ran the case in L8i's own
  shape (`LegacyRebase`: a concurrent admitted change to `p`'s scope after its prospective acceptance). The proof stops counting, and integration is
  refused (`ENACTMENT_MISSING`, `OBLIGATION_PREDICATE_UNMET`, `STALE_RETAINED`). That would make a cheap direct cell; optional.
- **H-9 (6), GR29's tokens, §18.1, GR27:** fairly called wording questions. GR27's quotation is accurate.
- **R-L9g4-6: supported** by catalogue §12.3 and §8.3 step 3. **R-L9g4-7: supported** by L8j's detailing itself, not only its
  recheck. I ran the leg it says was not run: with the base before a scope break and the issue after it, the proposal is refused `REF_BASE`; based at
  the issue, it is admitted. Both readings change no behaviour or accepted text, so they are within a D4 author's authority.

### 3. N37, counts, S12

- **N37:** the question is right; its stated effect is not (R5).
- **37 disclosures:** correct, N1 to N37, closed ones included. N37 is listed before N36.
- **Nine rows:** correct as listed, until R4 is applied. But **nine** rows left the list, not eight (18 before, 9 now): F-5, F-9, G-5,
  14.159, Q15-48, the `EXTERNAL_*` frame, GR29's tokens, H-9 (6), and §18.1 with GR27. Correct §7.
- **S12:** its three categories fit the other eight rows. They fit the ninth only as an adopting integration.
- Minor: §3.3 still gives `test_gate_lift_l9g4_residual` 30 tests; it has 31. §7 records no run of this revision's new cells.

### Not examined

The full suite and the large modules as a whole; F-5 under `PROVISIONAL` and `REVOKED`; the frame cases on `/3` and `/4`; an adverse consultation in
X's frame after X integrates; a domain-only N8 delta. Rows marked "read" were not run.

### Required answers for this step

- **Material findings:** R4 and R5. The miscounts are minor. I launched no agents.
- **Realized results or gate evidence:** yes, synthetic signed-fixture runs that bear on L9g.4's acceptance; no scientific result.
  Null envelope: examined were the whole diff, the six new or changed tests, the nine rows and the moved rows, as marked above. Not examined: the list
  above.
- **Variants:** no analysis or model variant. One unchanged candidate, plus one scratch copy of its source holding three one-line
  mutants, each aimed at one cell and all killed. Four scratch scripts with five cases: the adopted frame; G-5 across a break; F-9 in L8i's shape and
  the N8 kind delta; the framed import through integration (three arms). Criterion: whether the row's or cell's statement holds. Data: fixture
  ledgers only, no held-out data. The last script was written after the new cell had passed, because it stops before integration. Lineage: continues my three earlier sections on
  this step, whose counts stand and are not repeated. The author's own trials are known to me only from the records.

## Check 1360dfc7

**NO-PASS**, on one point: **R6**, the question S14a puts to the stakeholder. R4, R5 and Codex's blockers 1 and 3 are closed. No
SERIOUS CHALLENGE of mine; SC-RR-CONTAIN stays open as SD-318 left it. The diff changes no production file.

### Blocking

**R6. P1 and S14a omit the decision that already covers the case, and two of the three moves it concerns.** #69 itself is now stated
exactly. Two things are missing.

1. **SD-202 is not cited.** The stakeholder decided (item 126): "Permit an otherwise legal non-NATIVE unit-move carrier frame
   before transition approval and release; enforce both at integration." So such a move has a frame, and its missing record cannot be a
   structural finding. The gate-lift plan, revision 181, says of this same discrepancy that it is "settled by SD-202 … no
   question". The L9g detailing later kept P1 open (D09, its P1 row) without citing SD-202. S14a then presents the wait as a new change to an accepted
   rule. SD-202 does not name the refusal code; `ENACTMENT_MISSING` as a non-merit wait is L8k's detailing. What is left is to bring the register and model into line with
   SD-202, and to confirm that code.
2. **The scope is too narrow.** The register's sentence is "a move without its record `STRUCT_MODE_MIXED`", for any unit move, and SD-202
   covers every legal non-native one. I ran all three on `/3` and `/4`, with no record:

| Move | `/3` and `/4` |
|---|---|
| `LEGACY` to `UNGOVERNED` (#69) | REJECT, exactly `ENACTMENT_MISSING` and `OBLIGATION_PREDICATE_UNMET`; not on merit; X pending |
| `LEGACY(7.2.1)` to `LEGACY(7.1.0)` | the same |
| `UNGOVERNED` to `LEGACY(7.1.0)` | the same |

   The Case Index first raised P1 on the second of these. §5 and S14a name only the first, and the new extra row covers only native entry. An
   answer limited to #69 would leave the other two against the register with no owner.

Repair, text only: say "a unit's legal move between non-native modes" with #69 as the model's case; cite SD-202 and what it
leaves open; and scope the register correction to `/3` and later, since SD-202 preserves the earlier systems. I disagree
with Codex on this point only: its blocker 2 was right about #69, but it did not raise SD-202 or the other two moves. I missed both
too, in four earlier sections.

S14a's alternative (keep the text, carry the difference) is fairly put. If the rule is still presented as open, it should also
name the third choice, changing the build to match the register, and say that SD-202 speaks against it.

### The five points

1. **R4 and R5: closed.** The frame is bound to `AdoptingX`, and only the integration stays in the list. `ExternalInAFrame` now runs
   through integration (F, F, then T with no admitted-frame import) and passes; §3.3 and N37 say the same. **SD-304 (c) is read correctly:** the L9g detailing lists
   the adopting frame "separate from the six A9-G27 cases", and those six are named one by one.
2. **Codex blocker 1: closed.** The new leg restores both of `doc.a`'s keys through a signed admission, and checks quarantine, `ok(doc)`, the
   revision, the triple, the acceptances and an unchanged structure. It passes. A mutant that keeps the `kind` key quarantined fails in that
   leg. I found no other unlisted leg in account §5.10 or in the rows Codex sampled: the neutral delta has an empty `aff(Q)`,
   so it has no "until" leg.
3. **Codex blocker 2: #69 is exact; S14a is not ready (R6).** The native-entry row is fair: its own cells assert the wait, and it has another owner. S14b is right.
4. **Codex blocker 3: closed.** S13a keeps N14, N16 and N18. S13b keeps the `/1`-`/3` wait and SC-RR-CONTAIN, as SD-318 requires. See N1 below.
5. **"Three of them owe no outstanding mandatory qualification": supported in substance, loose in wording.** See N2.

### Not blocking; fix with R6

- **N1, S13b's legs.** "The pending carrier's relabel" names only SD-268 (a). The challenge also had the moved-content leg, which (b)'s end 9
  answers, and (c)'s coverage reading. §1 says that all three are built; the closing sentence and S13b should name them. N5 also holds SD-274's cost
  and the same-key churn, which S13b does not mention.
- **N2, the three rows.**
  - *Step 11:* the grammar is optional (Phase G §10 D4). The row's other half, `revisions` folding and resume at real size, is not mentioned. Phase
    G makes it conditional ("if the pilot's cost shows them needed"), so the conclusion holds; say so.
  - *D5:* it is a D4 design choice that adds no behaviour, so nothing mandatory is owed. But D5's own text says that coverage "can be asserted only if" the check gets an
    identity. The field checks show each listed field closed; they do not show that the list is complete.
  - *S-24:* the register says "a production pin owed at L10". It is outstanding, but not at L9g.4. Write "at L9g.4".

### Not examined

The full suite and the large modules as a whole; the records-only and native variants of P1; `/1` and `/2` behaviour for such moves (read only);
SC-GP-R1's and SC-F-REBASE-REVIEW-1's builds, whose records I relied on. I did not repeat Codex's runs.

### Required answers for this step

- **Material findings:** R6. N1 and N2 are minor. I launched no agents.
- **Realized results or gate evidence:** yes, synthetic signed-fixture runs that bear on L9g.4's acceptance; no scientific result. Null
  envelope: examined were the whole diff, the two changed cells, P1's three moves on two systems, account §5.10, the Codex report, and the owner text behind
  S13, S14 and the three rows. Not examined: the list above.
- **Variants:** no analysis or model variant. One unchanged candidate, plus one scratch copy of its source with one mutant, aimed at
  the realignment leg and killed. Its first form did not run (a name error) and is not counted as a result. One scratch script with six arms (three moves, two systems).
  Criterion: the accepted text and the hand-back's statement. Data: fixture ledgers only, no held-out data. Lineage: continues my four earlier sections
  on this step, whose counts stand and are not repeated. Codex's and the author's trials are known to me only from their records.
