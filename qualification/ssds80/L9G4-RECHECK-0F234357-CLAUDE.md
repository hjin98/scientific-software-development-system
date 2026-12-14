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
