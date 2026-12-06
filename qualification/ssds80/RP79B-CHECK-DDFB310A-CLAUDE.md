<!-- Verbatim record, saved by Claude for plan revision 238, from scratch-l9-2026-11-20/7b0-slice2/F-RP79B-SAMEFAMILY-CHECK.md (trailing whitespace stripped). -->
# F-RP79B same-family check (Claude), repair `ab03c673` at candidate `ddfb310a`

Governing SSDP 7.2.1. Checker: an independent Claude-family subagent, role software-design (review mode). The asserter
is an AI (Claude). This is a check record only. It accepts nothing and changes no authority.

## Verdict: PASS

No SERIOUS CHALLENGE. No blockers. Three notes (N1-N3) follow.

## 1. Authority, reconstructed independently

- **7b-iii detailing R7 table** (`workplans/active/SSDS-8.0-G2-7B-III-DETAILING-DRAFT.md:489`): "Unit moves out of
  NATIVE without any record | Integration STRUCT_MODE_MIXED, existing structural classification | No move; do not
  recode as non-merit rollback wait".
- **R5** (`:426`): no record at all stays STRUCT_MODE_MIXED. A recorded approval that is ineligible gives
  ENACTMENT_MISSING, and the Dispatcher waits.
- **R11** (`:650-652`): "native exit with no record gives STRUCT_MODE_MIXED (merit, X ends)". The ineligible record
  gives ENACTMENT_MISSING (non-merit, possibly a permanent wait). T14 and T15 must separate the two paths at the real
  owner.
- **Same mapping elsewhere:**
  - 7b-iv RC3, T7 and its table (`SSDS-8.0-G2-7B-IV-DETAILING-DRAFT.md:239, 562, 689, 738`): "merit, X ends".
  - GL's 7b-iii build summary (`SSDS-8.0-G2-GATE-LIFT-PLAN.md:8029`).
  - GL row 7b-iii (`:6914`). Its "any integration-time case non-merit (B9-G11)" covers ENACTMENT_ROLLBACK's
    placement. It does not cover the no-record STRUCT_MODE_MIXED: B9-G11 (`:6955-6956`) rules on
    ENACTMENT_CUTOVER and ENACTMENT_ROLLBACK only.
- **F35** (`orchestrator/src/ssds/admission/checks.py:92-96`): a rejection is on the merits only when every reason
  is a merit code. The `STRUCT_` prefix is a merit prefix.
- **I1 end 2** (`SSDS-8.0-G2-INTEGRATION-DESIGN.md:155`): an integrating request refused on merit codes only ends X.
  I1's "Waits, not ends" list (`:232-236`) covers only evidence, a stale HAS and reruns. Each of these surfaces as an
  `integration_codes` term (CONFORMANCE_INCOMPLETE, step 8), not through the claims predicate trial.
- **Dispatcher** (`dispatcher/requests.py:160-161`, not touched by the repair): already skips the predicate trial
  when `exit_codes & {REF_TARGET, STRUCT_MODE_MIXED}`, so that Admission refuses on merit.

**Q1 answered.** End-on-merit is the governed behaviour. No accepted text requires a wait for a no-record exit; R7
forbids recoding it as one. Before the repair, Admission disagreed with its own Dispatcher: X was due, yet it was
refused off the merits.

Authority-status caveat (not a blocker): the 7b-iii and 7b-iv detailings are labelled "proposed". The hand-back
records F-RP79B as a coordinator decision that still owes a check. Every place in the record set uses the same
mapping, and no open challenge (C-7b-iii-1/2, SC-L9T1-1, the rebinding's B1) touches it.

## 2. The production delta

- **`engine.py:2830-2835`.** `integration_codes` now adds `exit_codes & {REF_TARGET, STRUCT_MODE_MIXED}` to
  `integration_merits`. `exit_codes` is `derivation.rollback.integration_codes`. Its STRUCT_MODE_MIXED comes only
  from `UnitApproval.code` when a root has no records at all (`rollback.py:356-357`). An ineligible record gives
  ENACTMENT_MISSING, which is not marked.
- **`engine.py:1628`.** `target_refused` now also fires on the marker. Its only effect is `after = None`, so
  `Legality.request_codes` skips only the claim's discharge-predicate trial (`legality.py:152-158`). Every other
  request-level code still runs.
- **`engine.py:928`.** Here the marker is neutral for STRUCT_MODE_MIXED. The code is already a merit code, so
  removing it from `merit_reasons` never changes `merit`. I checked both the mixed case and the alone case.
- **Where the marker exists.** It is populated only on the `one is None` integrating path, under
  `JOINT_FIXTURE_SYSTEMS` (`engine.py:1576-1580`). The principal one-request path and the human-carrier path never
  pass `integration_merits` (`_one_request`, `engine.py:1725`), so they are unchanged. On those paths
  `integrates` stays null, as R120 and N14 require.

## 3. Falsification probes (Q2)

The probes were checker-local, run in the clone through the real owners (signed fixture, composed Admission,
Workflow, `integration_due`, the lifecycle gate), and then deleted.

| Probe | Result after repair | Governed? |
|---|---|---|
| Ineligible existing record (loss, compromise) | Existing T15 tests pass: `({ENACTMENT_MISSING}, merits set())`, non-merit, X pending | Yes (R5/R7) |
| P1: no-record exit, no REVIEW(X) | Codes `{OPU, SMM}`, merits `{SMM}`, due `("review",)`. REJECT `(OPU, SMM)`, `integrates` None, X pending. A late record, review and integrate then succeed (`u` in s4) | Yes: the review's OPU is an independent non-merit reason (F35) |
| P2: two roots, p with no record and q's record made ineligible by loss | Approvals `[(p, SMM), (q, ENACTMENT_MISSING)]`, merits `{SMM}`, due `("enactment",)`. REJECT `(ENACTMENT_MISSING, SMM)`, non-merit, X pending | Yes (F35, mixed) |
| P3: two roots, p with no record and q eligible | due `()`. REJECT `(SMM,)` exactly, `integrates` X, X ended | Yes (R7; tightens T17's `assertIn`) |
| P4: no-record exit with a claim X is not pending for | REJECT `(OPU, REF_OBLIGATION, SMM)`, non-merit, X pending | Yes: pending_codes and step 2 are not masked |
| Ended candidate (pending_codes) | t14's and rp_79b's second attempt: REJECT, not on merits | Yes (N14) |
| Subject-level and frame-finding STRUCT_MODE_MIXED | By construction: the marker reads only `exit_codes`, never `frame.structural.findings`. A non-existent frame has no approvals (`rollback.py:396`). The held-frame STRUCT_MODE_MIXED (`engine.py:2820`) exists only on the one-request path, which passes no merits set | Unchanged. Not probed at runtime (see "Not examined") |
| One-request, principal and human-carrier paths | Not reachable by the marker (§2). T16 (principal-held STRUCT_MODE_MIXED; a human-bound request for another's carrier gives AUTH_ENVELOPE with no trial) passes | Unchanged |

**No masking found.** Every independent non-merit reason I could construct still reaches the decision: review,
enactment, a stale or ended candidate, an unrelated claim.

## 4. Mutants (Q3)

Each mutant was applied to the clone's `engine.py`, its tests were run, and the file was restored from a saved
copy. `git status` was clean at `ddfb310a` afterwards.

**M1: `target_refused` without STRUCT_MODE_MIXED** (the marker kept). It is killed by:
- `test_phase_g_7biii_unit.Window.test_t14_no_record_is_struct_mode_mixed_and_nothing_moves`. Reasons are
  `(OPU, SMM)` instead of `(SMM,)`.
- `GateBound.test_t9_t17_t18_d1_exit_through_a_passing_gate` and `..._d2_...`, with the same tuple.
- `test_gate_lift_l9g_group7.ReplayFindings.test_rp_79b_no_record_exit_refusal_is_on_merits`.
- `test_gate_lift_l9g_group7.Replay.test_group7_and_a10_replay_receipts`, subTest `RP-79b`.
- Probe P3.

Survivors, as expected because they are wait cases: `test_gate_lift_l9g_round2.RoundTwoReplay.
test_rp_79a_d1_d2_unit_exit_through_a_passing_gate`, which pins `(OPU, SMM)` in either case, and probes P1, P2 and
P4. My invocation of `Atomic.test_t17_two_roots_all_or_none` named the wrong class and did not load. It was rerun
under M2 only.

**M2: the marker reverted to `exit_codes & {"REF_TARGET"}`** (the `target_refused` set kept). It is killed by the
same six:
- t14, which fails first at the direct pin `merits == {"STRUCT_MODE_MIXED"}`;
- GateBound D1 and D2;
- ReplayFindings rp_79b;
- Replay RP-79b;
- P3.

`Atomic.test_t17_two_roots_all_or_none` survives. It uses only `assertIn`, so it does not discriminate. P1, P2 and
P4 survive (wait cases).

**Each half is necessary and each is killed.** t14 discriminates M2 at the owner level (the merits set) as well as
at the decision.

## 5. The re-pinned tests (Q4)

**t14** (`test_phase_g_7biii_unit.py:188`) now asserts:
- the exact decision `(REJECT, (SMM,))`;
- `on_merits` of the actual reasons, not of a constant set (the old `on_merits({"STRUCT_MODE_MIXED"})` was a
  tautology);
- `integrates == X` (F35, R107);
- X no longer pending (I1 end 2);
- `integration_due`: due before, `("pending",)` after;
- the late record refused `ENACTMENT_FRAME ... no longer pending` (the R7 row for a record that "lacks pending
  carrier");
- a second attempt refused off the merits (N14);
- nothing moves.

Each comes from a governing text and is read at the real owner (Admission, Workflow items, the Dispatcher's due
reader, the lifecycle gate). The old `integrates is None` pin was wrong under F35 for a merit decision.

**GateBound positive.** The trajectory changed: the first iteration is now reviewed before its no-record attempt,
so it ends, and a new iteration carries the record and integrates. This is a scenario change, not a weakened
oracle:
- the early attempt's oracle got stronger (exact reasons, the end, the late record refused, no ledger growth on the
  refused lifecycle);
- the positive T9/T17/T18 assertions are unchanged and now apply to the second iteration;
- the old trajectory (an unreviewed early attempt, X waits and takes the later record) is still covered by
  rp_79a_gated and by my P1.

**rp_79b (group7) and ReplayFindings.** The `expectedFailure` was removed and the governed literal is pinned, plus
the end and the late-record refusal. `run.replay` re-decides every recorded ADMISSION and lifecycle attempt at its
own head, so the merit decision is re-derived rather than restated.

**rp_79a_gated (round 2).** It pins `(OPU, SMM)`, due `("review",)` and X pending. This is the governed F35 mixed
outcome and it matches P1. Its docstring explains the review's own OPU rather than relabelling observed output.

**Siblings, sampled.**
- `c99cd702`: the R-NB5 dispositions (F-Q12-4A12, F-Q13-E2, F-Q13-NOFRAME and others) each cite the governing text,
  and the NOFRAME check reads I1 ends through a fresh `derive` (`no_frame_end`).
- `b6464fc4`: rp_f22_gated and rp_79a_gated run through `g7.built`/`run.replay` with cold, resumed and second-cold
  equality.
- `23fcfc5d`: label and name corrections only, sampled by stat. Its diff was not read.

Within the sample, the new trajectory tests re-decide at real owners. They do not just restate expected values.

## 6. Notes

- **N1 (scope disclosure, not a defect).** For a no-record exit, waits expressed only through the item's
  discharge-predicate terms (`gates`, `status`, `objections`) are neither evaluated nor reported. This is because no
  integration trial can exist for a non-foldable exit. GateBound shows it: the first iteration ends while the
  LEGACY work gate is still open (due was `()`).
  - This follows the accepted REF_TARGET/STALE_RETAINED precedent and the Dispatcher's pre-existing skip.
  - It is consistent with R7's unconditional "merit, X ends".
  - I1's enumerated waits all surface outside the predicate trial, so none of them is masked.
  - There is an asymmetry. A missing REVIEW(X) keeps X pending, and X can then take a late record (P1), because
    `review_codes` is an `integration_codes` term. An open item gate does not keep X pending.
  - This is the F35-as-built reading. If the owner wants an open gate to keep the carrier alive for a late record,
    that is a 7b-iii/I1 question, not a D4 defect here. Worth one line in the hand-back's disclosure.
- **N2.** `Atomic.test_t17_two_roots_all_or_none(both=False)` still uses `assertIn("STRUCT_MODE_MIXED")` and
  asserts neither the end nor exact reasons, so it survives both mutants. Optional: tighten it as P3 does. It is not
  required, because t14 and the replay rows already kill both mutants.
- **N3.** The engine comment at 2831-2835 and the commit message are accurate. The 7b-iii detailing's status line
  still says "not built" and "recheck owed" in GL row 6914. These are stale labels and outside this delta.

## 7. Exactly what I ran

Clone: `git -c gc.auto=0 clone -q <repo> $TMPDIR/ff-r238-check; git checkout -q ddfb310a`. The interpreter was
`/tmp/claude-1000/ssds-runtime-20261115/bin/python -B` with `PYTHONPATH=src`, run from `orchestrator/`, one test
process at a time.

1. **Baseline at `ddfb310a`:** `-m unittest tests.ssds.test_phase_g_7biii_unit`. 32 tests, OK (502 s).
2. **Probes at `ddfb310a`:** `tests.ssds.test_zz_frp79b_probes`, a temporary copy of a scratchpad file, deleted
   afterwards. 4 tests, OK; output as in §3.
3. **M1:** t14, GateBound d1/d2, `Window.test_t17` (wrong class: load error), ReplayFindings rp_79b, the Replay
   group7 table, round2 rp_79a, and the probes. 11 run: 6 failures and 1 load error; round2 rp_79a passed (834 s).
4. **M2:** t14, GateBound d1/d2, `Atomic.test_t17`, ReplayFindings rp_79b, the Replay group7 table and the probes.
   10 run, 6 failures; t17 passed (704 s). A first M2 launch was killed with the sandboxed shell and produced no
   output. It was rerun.
5. **Restore:** `engine.py` restored from a saved copy and the probe file removed. `git status --short` was empty;
   HEAD is `ddfb310a`.

The full suite was not run, as instructed. Nothing was committed or pushed, `~/.ssds` was not touched, and nothing
was written in the main repository except this file.

## 8. Not examined

- A runtime probe of subject-level or frame-finding STRUCT_MODE_MIXED coexisting with a no-record exit. That case
  was decided by code reading only.
- The non-JOINT rulesets: the marker does not apply there, and rollback forms are refused there.
- Budget accounting for the ended iteration, beyond GateBound's new iteration being issued and integrating.
- The full group-7 table beyond RP-79b. It was run only under the mutants, where only RP-79b failed; the other 25
  rows passed under both mutants.
- `23fcfc5d`'s diff contents.
- The REREVIEW detailing and the hand-back draft beyond its F-RP79B lines.
- Any cross-family view.

## 9. Scientific-checks answers

1. **Material findings:** none beyond N1-N3. No subagents or tools beyond the commands above.
2. **Realized results or gate evidence:** this check ran test and probe executions over synthetic signed fixtures.
   These are software-behaviour results, not scientific realized results. It prepares review evidence for the
   L9g.4 hand-back's HB6, not a human scientific gate.
   - Null envelope: examined the four commits' test and engine deltas, the probes in §3 and the mutants in §4.
   - Not examined: as listed in §8.
3. **Variants:** two code mutants (M1, M2) and four probes, each fixed before it was run. The mutant tests were
   selected to cover the changed cells plus controls. No held-out data. No selection among variants and no fixes
   after seeing results, apart from rerunning M2 after the killed launch and correcting t17's class name. Lineage:
   this single checker run only.
