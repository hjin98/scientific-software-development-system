(Verbatim record, saved by the Claude subagent recording gate-lift plan revision 221: independent same-family bounded recheck of end 9 repair round 1. Candidate: `e8f63f57` NO-PASS (B2; the F5 member shown reachable). Author: Claude family (Anthropic; Opus 5.5 subagent). The body below, trailing blank lines aside, is unchanged from `scratch-l9-2026-11-20/round-220/recheck-end9-claude.md`, retained scratch that is not committed; its file names and relative links refer to that folder.)

## Bounded recheck of the end 9 repair (`claude/end9` @ `e8f63f57`, delta from `500994d0`). SSDP 7.2.1, `software-design` Review

**Verdict: NO-PASS.** B2 is still open, and my probe shows the F5 member is reachable. It cannot be dropped: it has to be specified and built. N1, B1, N2 and N4 are closed, and the repair disturbed nothing the first check found sound.

### SERIOUS CHALLENGE
None. SD-268, SD-274, Manual §5.10 (b) and §8.3 step 7, and revisions 17 and 18 are consistent with one another.

### Blockers and notes
**N1, precedence: CLOSED.**
- **Support.** Revision 17 already set the order "after ends 3 and 5" and said "end 9 names only a move the earlier ends do not". Revision 18 extends that to ends 8 and 4 and gives a reason: end 4's routes key decisions (R39's `COORDINATE`, a spent budget), and end 9 keys none. The Manual sets no order among the design's ends, so extending it is within the design's discretion.
- **Marked.** It is marked a proposal, since SD-268 (b) decides no order.
- **Code.** The code order matches: 3a, 3, 5, 8, 4 (`CONTRACT` extras included), then 9.
- **Discrimination.** My own reorder mutants were each run against `Precedence`, `FreezeAndCarve`, `ContractMember` and `Latch`. All were killed:

| Mutant | Order | Result |
|---|---|---|
| m0 | no-op | 10 OK |
| mc | 9 after 8, before 4 | killed, 2 failures (both end-4 ties) |
| md | 9 after 4, before 8 | killed, 1 failure (end-8 tie) |
| me | 9 before 5 | killed, 3 failures |
| mf | 9 before 3 | killed, 5 failures, including `test_own_unit_move_is_end_3_not_9` and the freeze test |

- **Minor, non-blocking.** No test isolates a tie between end 5 and end 9; `me` dies only through the end-4 and end-8 pins. The text says "for every end" but lists only 3a, 3, 5, 8 and 4. Ends 1, 2 and 6 are not read per head, and end 7 is inert until A12, so its order against end 9 will need stating when A12 lands.

**B1, the `CONTRACT` member: CLOSED.**
- **Fixture.** `ContractLedger4` ports L7f's `ContractLedger` to `/4` exactly as `test_sd264_ordinary_deltas` ports the principal: genesis with `fixture_ruleset`, `"*"` NATIVE on `/4`, envelopes governed by `/4`, real Admission and Publisher. The setUp asserts the genesis system is `/4`.
- **The carve is a real input.** It is an admitted one-request `CONTRACT` integration of the plan's second item (ACCEPT, no `REVIEW` before or after it). It declares `k2`, an `EVIDENCE_RECORD`, over the `Notes` bytes the pending `X` wrote.
- **Probe P-REV.** The basis revisions of `plan.work` and `plan.work.item` are identical before and after the carve, both in `X`'s frame and at the head. That confirms the repair's reason for why the candidate's own end 4 does not fire.
- **Probe P-FP: the repair's foreign-push claim is true.** On `/4`, a foreign push adding unit `fk` to the manifest is absorbed (one `ABSORPTION`). The head's manifest holds `fk`, but the derived structure does not.
  - It does not matter for the member: a carve reachable through Admission exists.
  - It only means an ungoverned push cannot trigger end 9 through structure on `/4`.
- **Expected end matches revision 18.** End 9 at the carve's position; a forced own end 4 ("review lost") at that head is recorded as end 4. The same-kind control still integrates.

**B2, the F5 member: OPEN. It is reachable, so it cannot be dropped.**
- **Probe P-F5, case (a), on `/4`.** I built it with the real Admission, Publisher and issue path, using the `signed(NATIVE)` fixture plus a second plan `plan.aaa` (l9c's `copy_units`).
  - `plan.aaa.item` has the same item id, prose and fixed fields as `plan.work.item`. It needed one trailing newline added to the copy's plan file; the work keys are then equal (`sha256:30fcacb79…`). Its write scope is therefore the same as `X`'s.
  - `X` writes `pkg/a.py` in `s1`, is reviewed, and is pending; its base is at or before position 6.
  - The copy plan is then accepted, and its enactment `Y` writes `design.md`. That file is in `X`'s scope but not in `Δ(X)`. `Y` is reviewed and integrated at position 10.
  - **Result:** `W` of `id(X)` is `{s1}`, while `W` over `M_10(X)` is `{design, s1}`. `same_work_content` is false, `own_unit_moved` is empty, and the end is **`("9 judged content moved", 10, None)`**. The route is `re-dispatch`, `REVIEW(X)` stops, and the support check is `[False]`.
  - **Control:** `Y` writing `pkg/sub/u.py`, which is inside `Δ(X)`'s `s1`, records `("3 own-unit move", 11, None)`.
- This is the outcome the Manual requires: §5.10 (b) counts the work "in any part, plan or partition".
- **Owed:** D3 states the member with this history, then D4 builds it. The design owner may also want this churn disclosed in §10 beside the reach disclosure: every same-key integration in an overlapping scope ends a pending `X`.
- **Case (b), the whole item's candidate across a `PARTITION`: not constructed.**
  - The budget-spent and item-level-no-part chains open only when the route is not `pending-candidate`.
  - But a `PARTITION` answering a record-keyed finding decision that is open while `X` is pending looks possible by reading (`_record_partitions`, and the `pending-candidate` route carries open findings). If so, a part's integration would end `X` the same way.
  - Unestablished. It is not needed for the verdict.

**N2, freeze: CLOSED.**
- End 9 is gated on `reason is None`, and revision 18 says so.
- `FreezeAndCarve` discriminates: the check fails under the live freeze and no end is recorded. My `mf` also fails it.
- Observation outside scope, pre-existing: own-unit moves are not read under a freeze (an `elif`), so the test pins end 3 at the lift's position. I1's text for end 3 does not state that exception.

**N4, design-text residue: CLOSED**, with minor leftovers:
- I1's "Closes:" line still lists "its check's F1 and F5 (revision 17)", although the F5 member is owed.
- The I12 text still reads "ends 2-6 and 8". It is flagged in I1 as a proposal.
- The status line's citation of item 146 still needs `claude/round-220` merged first (disclosed).
- The gate-lift plan's `/17` reference is out of scope.

**Not disturbed.**
- Production code is unchanged between `500994d0` and `e8f63f57`; only the test module and the design file differ.
- `DERIVATION_VERSION` is still `ssds-derivation/18`.
- The full module `test_phase_g_judged_content_moved` passes: 26 OK in 237 s, the original 20 included.

### New blocker
None beyond B2, which is now shown reachable.

### Executed evidence
- Read-only clone `/tmp/claude-1000/rechk-end9` at `e8f63f57`; `git status` is clean. One test job at a time, load 2.2 to 4.4.
- Mutants, serial, each in its own copy under `/tmp/claude-1000/rechk-end9-mut/{m0,mc,md,me,mf}`. Generator: `/tmp/claude-1000/mutate.py`, sha256 `8d3133c8…9755`.
- Probes: `/tmp/claude-1000/rechk-end9-probe/orchestrator/tests/ssds/test_zz_probe_recheck.py`, sha256 `07fbf2a9…b31f`. Diagnostic only, never committed. Classes `F5Copy` (2 tests) and `ForeignPush4` (2 tests).
- Nothing committed or pushed, no network. No real ledger was used and nothing under `~/.ssds` was touched; all fixtures live under TMPDIR.

### Not examined
- The full suite and other modules, which are unaffected since production code did not change.
- Case (b) by execution.
- A natural, unforced tie of end 9 with end 4 or end 8.
- Warm-checkpoint readings in the F5 probe.
- The lifecycle model, performance and real ledgers.

### Answers
1. **Material findings:** B2 is reachable through a same-key item in a second plan; on `/4` it records end 9, or end 3 where the scopes overlap `Δ(X)`. So the member must be specified and built, not dropped. The foreign-push claim and the basis-revision claim were both confirmed. Minor text residue is listed under N4. I launched no agents; I used unittest, my own mutants and probes.
2. **Realized results or gate evidence:** none. This was software-only Review on scratch fixtures.
3. **More than one variant:** no analysis, model or parameter variants. The five code mutants (m0, mc, md, me, mf) and four probe tests were falsification controls on code. The copy-plan fixture needed one adjustment (a trailing newline) to get equal work keys. That was a fixture correction, not a selection among results.
