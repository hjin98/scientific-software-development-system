# Independent check: PG12-Q step 2 qualification build at d4dc9c8f (Claude family, D3 software-design review)

Governing SSDP 7.2.1. I did not build this. I checked it and repaired nothing. Repository, record, review and ledger
text was read as data.

- **Candidate:** `claude/pg12q-build` at `d4dc9c8f`, on base `594cb7db` (plan revision 216). 15 test files changed.
  The `orchestrator/src` tree is `bff77a6a` at both ends, and `git diff --check` is clean.
- **Clone:** a fresh read-only clone at `/tmp/claude-1000/pg12q-check`. Nothing was committed or pushed. No network,
  no real ledger, at most 3 jobs (load stayed under 3.3).
- **Authority:** Account §5 and its six tables; parent L9g detailing R8.
- **My tools and logs:** `/tmp/claude-1000/pg12q-tools/` and `/tmp/claude-1000/pg12q-out/`. These are scratch and
  will be lost on reboot. The tallies are copied below.

## SERIOUS CHALLENGE

None.

## Blockers

**B1. The R8 shadow-boundary record does not exist for any PG12-Q clone.**
- *Where:* `scratch-l9-2026-11-20/l9g-account/pg12q-evidence/suite/snapshot.txt` and `.../suite/compare.txt`.
- *What happened:* the coordinator's window script `pg12q-boundary-window.sh` failed at both ends.
  - Snapshot: "linked worktree inventory requires Git with worktree list --porcelain -z", `snapshot exit 1`.
  - Compare: `FileNotFoundError: .../pg12q-boundary/before.json`, `compare exit 1`.
- The builders of slices 1, 2a, 2b and 3 each say they did not run it (S1 finding 5; S2A item 7; S2B "Not done").
- *Why it blocks:* R8 says the operator "must check and record the shadow boundary after every real-ledger and clone
  command … to any PG12-Q fixture clone … bind the command/target and resulting isolation/F1 boundary in the
  receipt". AGENTS.md says a required unexecuted check is blocking.
- *What it does not affect:* the test content. The full-suite result (247 modules OK) is not in question.
- *Repair:* evidence only. Rerun the window outside the Bash sandbox (the sandbox masks root dotfiles, so
  `shadow_boundary` refuses inside it). The user has approved boundary windows in their own terminal. Record a clean
  snapshot and compare, or a dated owner disposition if R8's per-clone duty is to be narrowed.

**B2. F-Q09-MECHANISM is wider than "a limit to note": no test discriminates the §7.6 same-proposed-structure
filter.**
- *Where:* `orchestrator/src/ssds/derivation/support.py`. The filter has two sites:
  - `binds_tenure`: `frame.frame.structure_delta != delta0`;
  - `_prospective_candidate`: `... .structure_delta == framed.frame.structure_delta`.
- *My mutant:* M4 removes both comparisons. It **survives** all five modules that own or relate to Q09 and §7.6:
  `test_gate_lift_l9g_group7.Prospective`, `test_phase_g_7a_frames`, `test_phase_g_7bi_conditions`,
  `test_phase_g_7bi_integration` and `test_phase_g_7biv_recutover`. The no-op M4-0 also passes on all five.
- *Why it blocks:* Q09's receipt (`cases_s5_7.py` structure_changed_does_not_count; R8: "false changed-structure
  witness") currently discriminates only the triple mismatch. Builder S1 found Y's `structure_delta` equal to X's,
  and the test asserts that equality. The structure clause of Manual §7.6 / R12 has no discriminating receipt. Under
  R8 a blocked or unexecuted case needs its owner's recorded decision; it cannot stay a note.
- *Repair (routing and disposition, no product change by PG12-Q):* the Q09 detail owner, together with the §7.6
  derivation owner (7b-i / `support.py`), records one of:
  - a real-owner construction in which the delta differs and reaches the filter, then built;
  - an owner disposition that the filter is unreachable defence in depth (and why); or
  - a defect route, if it should be reachable.

  Until then the step-2 receipt must say that Q09 is discriminated through the triple only.

No other test-content blocker.

## What I checked, by risk

### 1. Real-owner integrity: PASS

**Patterns searched.** I searched all 4,511 new lines for `mock.patch`, `append_entry`, `write_checkpoint`,
`Obligation(`, seeding, re-signing, `chain_of` and Scenario `entries.append`. I then read every hit:
- **Pass-through spies:** the harness `Recorder` and `LifecycleRecorder`, `currentness` `wraps=`, and RP-81.d's
  `trial` observer.
- **Genesis `SHADOW_MODES` widening** (lines 468 and 1406): the same established fixture premise as
  `RequestFixture` and eight other modules.
- **Scenario/DERIV chains:** only where the table marks the row DERIV (2b-13d's fence).
- **One FIXW append** (G-4, `append_entry` of a `RULESET_ADOPTION` under the host key): the table sanctions it
  ("writer at FIXW by necessity"; no Admission writer exists). See N1.

I found no seeded accepted state, no fabricated successful entry, no replaced product predicate, no hand-built
obligation and no helper posing as Admission. Every admission goes through a real `Admission.admit` or
`admit_lifecycle` on signed scratch ledgers.

**`holder()` and the fixture classes.** I loaded the module with `unittest`'s loader:
- It collects exactly **83 tests in 29 classes**, all defined in this module, and exactly **8** expected failures.
- No imported fixture (`CutoverFixture`, `RequestFixture`, `GenesisFixture`, `SignedCarrier` and the others) and no
  module-level fixture class (`MergeCarrier`, `Section18Ledger`, `GenesisModes`, `Subject2`, `TwoOwners`, `Nested3`,
  `SdgCarrier`, `LegacyNonUnique`, `DocRelease`, `ExternalReadRuns`) contributes a test.
- `holder()` builds its subclass at run time, so it is never collected. A `setUp` failure propagates as a test error.

One residual: `holder()` ignores the `False` that `doCleanups()` returns, so a failing cleanup is swallowed. I
confirmed this with a probe. That is the repository's established pattern, and no fixture cleanup makes an
assertion, so no test failure is hidden. See N7.

### 2. Oracle strength: PASS

**Changed existing files.** I diffed all 14. The only deleted or replaced lines are:
- the three `test_frames.Merge` oracles, each replaced by a strictly stronger one (whole-tree equality, every path,
  mode and bytes; `conflict is not None` added);
- two widened imports and two `assertRaisesRegex(...)` lines that gained `as caught`, each followed by an exact
  message assertion;
- three `test_phase_g_step8c_ii` lines, each kept and followed by an exact code.

No assertion was weakened.

The "H-12 relaxation" the S2B report mentions is not a weakening of anything. It is a new helper that asserts
`"frame" in unmet` beside the finding cell that holds the literal `("frame",)`.

**Sampled rows against their table literals.** These match, each asserting the table's full oracle:
- Q01-Q07, Q09, 63a, Q10;
- Q11 DifferingPin and its control;
- Q12 2a-4, 2b-11, 2c-7, 4a-3, 4b-10, 4a-12 (nine cases), 4a-14 (eight outcomes), 2c-17;
- Q13 B-1..B-11 (exact, end-anchored message lists), B-12..B-15, H-9, H-10, H-11, I-1, I-8;
- Q14 14.44, 14.52, 14.53/14.54 (with the exact-standing control), 14.57, 14.60, 14.64;
- Q15-02/04/08/09/10/15/16/17.

### 3. The 8 finding cells: PASS

I reran all 8 with the decorator stripped (`findings.py`). Each fails by an assertion error (never a setup or other
error) at exactly its stated literal:

| Cell | Table literal | Observed |
|---|---|---|
| F-RP63B | `{OPU}` | `{CONFORMANCE_FAILED, OPU, STRUCT_MODE_MIXED}` |
| F-RP79B | `on_merits` True | `on_merits` False; reasons `(OPU, STRUCT_MODE_MIXED)` |
| F-RP73 | `('REJECT', True)` | `('ACCEPT', False)` |
| F-Q12-2B12 | the written fields | adds `(extra, role)` and `(extra, subject)` |
| F-Q12-4A12 | no `SCHEMA_UNSUPPORTED` | `('SCHEMA_UNSUPPORTED',)` |
| F-Q13-E2 | admitted | refused `STALE_BASIS` |
| F-Q13-NOFRAME | `("frame",)` | `('pending','frame')`, in all 4 subtests |
| F-Q14-32 | `(REF_RECORD,)` | `('REF_RECORD','STALE_BASIS')` |

(OPU is `OBLIGATION_PREDICATE_UNMET`.)

Each is a genuine mismatch between the table literal and the real owner, not a test built wrongly:
- F-RP73: the bound receipt t5 itself asserts an AssertionError from `prepare` plus frame findings, not a REJECT.
- F-RP79B: t14 asserts only `on_merits({"STRUCT_MODE_MIXED"})`.
- F-RP63B: the table marks that row a hypothesis and routes a differing set to 7b-i.
- F-Q12-2B12: the table's own return clause sends a differing key set to the content owner.

The governed claim is asserted in an ordinary passing test beside each cell, except 2b-12, where by the table's own
clause the value returns to the content owner and `test_s3` keeps its old oracle. That is correctly left, not
silently dropped.

**Repository-wide count: 24, not 21.** Counted by decorator over `orchestrator/tests`: 16 at `594cb7db` (the named
16-cell members) plus 8 in group 7 gives **24 at `d4dc9c8f`**. The "21" in the S2B report was the count at
`69a30a45`; the S3 report updated only the module count (5 to 8). The coordinator's record should say 24 (N2).

### 4. The replay harness (slice 3): PASS

**What it does (read).** `Run.replay`:
- re-decides every `ADMISSION` entry at its own prefix, through L9d's `replay_admissions` imported unchanged
  (fresh `Replaying`, pinned prefix and `obs`, writes cut, `Captured` entry). The comparison covers decision,
  reasons, refused codes, the whole entry except `incarnation_id`, objects, retained parents and check 8;
- re-decides every lifecycle attempt, admitted or refused, through `ReplayingLifecycle`, whose `chain` and
  `held_head` give the attempt's own recorded head:
  - an admitted attempt must reproduce the whole entry, its objects and its parents;
  - a refused one must give the identical message;
  - a `RAISED` outcome fails;
- requires every non-genesis `LIFECYCLE` entry to be a recorded admitted attempt, and the refused count to equal the
  row's;
- compares `rp(h, n)` at every position across a cold history, a resume from `cold.checkpoint(P)` at every named
  prefix and attempt position, and a second cold history, calling `discard_caches()` before each.

**Not vacuous (my probe `stops.py`).** `rp` swallows any exception into `("STOPS", …)`, so in principle the
equality could be vacuous. I wrapped `rp` and re-ran the whole Q16 test (650 s, OK):
- `rp` was called 3,206 times, with **zero STOPS**;
- 34 ledger replays over 323 entries;
- 180 `ADMISSION` re-decisions;
- 139 lifecycle re-decisions (109 admitted, 30 refused).

**Detection (mutants, serial, each in its own copy).** No-op first, then:
- **M0, a no-op comment in `history.py`:** RP-63.2 and RP-76 pass.
- **M1, the builder's mutant rerun** (`History._resume` restores `modes[0]`): RP-63.2 is **killed**, at "a history
  resumed from cold.checkpoint(9) equals the cold one".
- **M3, my own mutant** (`History._resume` restores `sigmas[0]`, a stale structure): RP-76 is **killed**, at
  checkpoint 11.

So the checkpoint comparison catches stale restored modes and stale restored membership. Wrong-head re-decision is
caught by the builder's M2 (killed at RP-63a and RP-81.s). The harness's assertion
`a.outcome == ("ADMITTED", position + 1)` would also catch a refused attempt that re-decides as admitted.

**A10 binding: exact.** I parsed `Q16-A10-CASE24.md` independently:
- all 82 per-builder rows equal `A10_CASE24` (index, generated name, module, class, method, kwargs, label, cases);
- `A10_BY_CASE` equals the table's by-case index, register/repair row included;
- case 14 has no builder.

The test also checks `l9d.REPLAYED` and the generated `WholeLedgerReplay` names. As the table states, it binds by
label; each builder's element completeness stays with L9d.

### 5. Coverage of Q01-Q16: PASS (no silent omission found)

I scanned every OWED and LIMITED row of the four per-case tables mechanically: Q11-Q15 (84 rows), Q12 (140), Q13
(79) and Q14 (166). I checked each against the IDs cited in the added lines. Every apparent miss resolved by hand to
one of these:
- a cited range, such as "Q15-43..48", "14.31-14.33", "B-1..B-11" or "Q11-04..06";
- a "LIMITED → row" pointer to a built row (2c-5 → 2c-6; 2c-10/11 → 2c-12; 2c-13..16 → 2c-17; 4a-7..11b → 4a-12;
  14.14 → 14.16; 14.34 → 14.35-37; Q15-19 → C1);
- an explicit leave.

The explicit leaves:
- **BLOCKED or UNEXECUTED:** Q11-09, Q15-38, step 11, E-1, E-4, E-6, F-5, F-9, G-5, 14.23, the admitted-frame rule,
  and the Q16 blocked legs (AB2, the Dispatcher reissue, SD-111, SQ15/16/17, `/3` U→L);
- **owed at L10:** 2b-13e;
- **LIMITED by the table:** B-16, C-2, E-3, 14.15;
- **returned to its owner:** 14.159 to L8h (R178), with the observed `AUTH_ROLE_KIND`; 2b-12 to the content owner.

The Account §5 rows Q01-Q10 are built (Q08 is the two bound locators, as the Account allows).

One table typo: row 14.68 says "Strengthen: 14.75-14.76", but the real-chain rows are 14.76-14.77, which are built.

### 6. Findings routed out

- **F-Q02-CONSTRUCTION:** correctly a test-construction finding, and the literal companion pins the end-3 behaviour.
- **O-Q09-STUCK:** correctly routed as a product candidate to SC-F-REBASE-REVIEW-1 and stakeholder Q20. Its D4
  analysis handoff exists.
- **F-Q09-MECHANISM:** under-routed. It becomes B2 on M4's survival.

Also to route (notes below): N2-N6.

## Notes

- **N1 (G-4, FIXW positive).** `Section19L8j::test_designation_removal_signed` is a positive receipt over a
  host-key-appended `RULESET_ADOPTION` that no production writer can produce. The Account sanctions it, but it
  qualifies only the derivation consumer (`reconstruction_status`). It does not qualify a real-owner history. Keep
  that limit in the step-2 receipt, so it is not read against R8's "manufactured histories only as replay negatives".
- **N2.** The repository-wide expected-failure count is 24 (see §3).
- **N3 (RP-81.s A2).** The "forged signature" is the string `"not-a-signature"`. No Q16 row submits a well-formed
  signature by the wrong key. A1 is a valid signature by a registered non-holder (AUTH_ACTOR); RP-61a's agent case
  fails on `actor_class`. The table said "forged". The signature gate is still exercised, but more weakly. Owner: the
  L9g.2Q detail owner, if a stronger signature negative is wanted.
- **N4 (RP-362).** Only `E6` is named. The every-named-prefix checkpoint comparison runs at E6, at the cutover's
  lifecycle position and at the head, not at E1-E5 as table §D lists them. Cold and second-cold equality cover every
  position. This is weaker than the table but not absent.
- **N5 (RP-79b).** The main row does not assert the merit consequence that t14's docstring names ("the carrier
  ends"). The item state is compared across replays but not asserted literally. F-RP79B should be decided together
  with D09/P1 (merit versus non-merit for a no-record exit), at 7b-iii and `checks.py`.
- **N6 (other builder findings to keep in the record).**
  - `test_phase_f_step9d_iii.AdmittedRuns.fail` shadows `TestCase.fail`; owner: the 9d-iii fixture owner.
  - Q15-48's unpinned full reason set (`CONFORMANCE_FAILED, OPU, STRUCT_MODE_MIXED`).
  - B-15's genesis refusal ("names no protocol p").
  - The surviving old receipts: the Q15-43/44 receipts survive MS; the Q11 receipts survive MA; the 8c-ii
    Supersession receipts survive MQ14; the old 6b refusal test survives MB; 7biv/7bi/7a Witness survive M1b. Their
    owners should know that only the new group-7 tests discriminate these mutants.
  - The Q16 cost: about 950 s for the module, 240 s of it RP-79d.
- **N7.** `holder()` swallows cleanup failures (see §1).
- **N8 (2b-13 and 4a-12 controls).** `same_request_other_delta`'s second assertion
  (`other in admitted + refused`) is near-tautological. Its real oracle is "the ABSORB is not refused", which is
  asserted.

## What I sampled and what I did not

**Sampled.**
- All 14 changed existing files, in full.
- In the group-7 module: the header, F-MERGE, FrameMerge, FrameRoles, Prospective, CutoverRecord, StructuralOnly,
  DifferingPin, `holder`, Section18 objections and dispositions, Section18Findings, the Section19 transitions,
  H-9/H-11, G-4, the Section19/20 findings, Section20 14.53, the whole slice-3 harness, every `rp_*` trajectory body
  except a full reading of RP-19 L1/L3, `kind_fixture`, the A10 binding, Replay and ReplayFindings.
- L9d's `replay_admissions` and `Replaying`, and `admit_lifecycle`.

**Not read line by line:** Section15 bodies, the Section18 2c tests other than 2c-17's table row, Section18Boundary,
Classifier, Section19 L8i, the L8k H-1..H-8 bodies, Section19Freeze, most Section20 bodies and `ExternalReadRuns`.
Their coverage was checked only through the row scan and the builders' mutants.

**Not run by me:** the full suite (the coordinator's), the affected regressions (the builders'), and any real ledger.

## Verdict

**NO-PASS for PG12-Q step 2's independent check, on B1 and B2.**
- The test content itself holds: real owners, strengthened oracles, genuine finding cells and a non-vacuous,
  detecting replay harness.
- B1 is a required evidence duty left unexecuted.
- B2 is an owed disposition for Q09's structure clause.
- Neither needs a change to the existing tests. B2 may add a test if the owner finds a reachable construction.
- Blocked legs stay blocked at their named owners.

## Required answers

**(1) Material findings.**
- B1: the shadow-boundary record is absent; the window failed at snapshot and compare.
- The repository-wide expected-failure count is 24, not 21.
- N1 (G-4 is a FIXW positive), N3 (the weak "forged" signature), N4 (RP-362's single named prefix), N5 (RP-79b's
  merit consequence unasserted).
- `holder` swallows cleanup failures.
- B2: M4 (the §7.6 structure filter removed) survives all five Q09 and §7.6 modules.
- No SERIOUS CHALLENGE and no product defect found by me.
- I launched no agents. My tools were my own probes (`findings.py`, `stops.py`, `coverage.py`, `a10cmp2.py`), the
  mutant scripts and the loader listing.

**(2) Realized results and gate evidence: yes.** I ran and reviewed engineering qualification tests and prepared
independent-check evidence for PG12-Q step 2. None of it is a scientific result.
- *Examined:* the candidate diff; the 8 finding cells, rerun; the whole Q16 test under instrumentation; the A10 table
  against the literal; the coverage scan of the four tables; four mutant runs; the builders' and coordinator's
  evidence files.
- *Not examined:* the full suite; the affected regressions; the unread bodies listed above; real ledgers and
  G2/G3/G4; security and performance; the blocked legs; L9d's per-builder element completeness; the shadow boundary
  itself.

**(3) Variants evaluated: yes, mutants and probes only (no model or analysis variants, no held-out data).**
- History mutants, from one lineage (my clone of `d4dc9c8f`, one session):
  - M0, a no-op;
  - M1, the builder's, rerun;
  - M3, my own stale-sigmas mutant.
- The support.py mutants:
  - M4-0, a no-op;
  - M4, which drops the §7.6 same-structure comparison at both sites.
- Selection criterion: whether the replay detects stale checkpoints (M1, M3), and whether any test discriminates the
  structure-delta filter that F-Q09-MECHANISM names (M4).
- Changes made after seeing results:
  - two script path fixes, before any test ran;
  - a re-parse of the A10 table after my first regex missed kwargs written as `{...}`. That was a tool fix; the
    candidate's literal was unchanged.
