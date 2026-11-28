(Verbatim record, saved by the Claude subagent recording gate-lift plan revision 219: independent same-family check of that repair. Candidate: `d60c87da`: part (a) NO-PASS (B1), part (b) NO-PASS (B2). Author: Claude family (Anthropic; Opus 5.5 subagent). The body below, trailing blank lines aside, is unchanged from `scratch-l9-2026-11-20/round-218/check-f-rebase-repair-claude.md`, retained scratch that is not committed; its file names and relative links refer to that folder.)

# Independent check of the SD-268 repair (a) and G2 integration design revision 17 (b) (Claude subagent; governing SSDP 7.2.1; `software-design` review)

Candidate: `claude/f-rebase-repair` at `d60c87da` (`c777835a` is part (a); base `53754860`).
- Read-only clone: `/tmp/claude-1000/chk-f-rebase`.
- Nothing was committed, pushed or networked, and no real ledger was touched.
- At most one test job ran at a time, always serially, and no full suite was run.
- I launched no agents.

**No SERIOUS CHALLENGE.** The authorities are consistent. The defect below is a realization gap.

## Blockers

**B1 (part (a); owner: D4, `orchestrator/src/ssds/derivation/judgment.py` `same_work_content` / `_owner_kinds`). The SD-268 (a) guard is read in the wrong tree, so a head change can move `X`'s bytes into a unit of another kind and still carry the old review across.**

*Why it happens:*
- `_owner_kinds` compares each judged byte's innermost owner in `fixed.view` (`tree(C)` under the base structure) with `there.candidate_view` (`tree(C)` under `F`).
- It never reads ownership in the state being integrated, `M_n(X)` under `F` (`there.view`).
- Ownership depends on the tree's bytes as well as on `Σ`. A unit whose terms resolve in `T_n` but not in `tree(C)` therefore escapes the guard.
- The typical case is an anchor term on anchor lines the head adds. Such a unit is also outside `Δ_F(X)` (it is `ABSENT` in both `tree(B)` and `tree(C)`), so it never enters `W_now`.
- Anchor lines are removed by `normalized`, so no revision changes and no own-unit move occurs (I2). Check 1 (content) and check 2 (containment) both hold.

*Trajectory, probe P1, executed:*
- Fixture: NATIVE `s1` (D3); a prior change makes `pkg/a.py` multi-line; `X` edits `a = 1` to `a = 2`; `X` is accepted and reviewed in its frame.
- Head change: adds `# ssds:begin k2` and `# ssds:end k2` around the file, with buffer lines so the merge is clean. It declares `k2` (part of `s1`, subject, kind `EVIDENCE_RECORD`) with scope `{ file = "pkg/a.py", anchor = "k2" }`.
- Result:
  - `exists=True`, `own_unit_moved=[]`;
  - in the integrated `M_n(X)` the `a = 2` line is owned by `('k2', 'EVIDENCE_RECORD')`; in `tree(C)` under `F` it is owned by `('s1.~', 'D3')`;
  - `W_fixed == W_now == {s1}`;
  - `supports_integration` is `[True]`, `due.unmet` is `()`, and the integrating request gets **`ACCEPT ()`**.
- Control P1c, the same carve with a file term: support `[False]`, `due ('review',)`, `REJECT ('STALE_RETAINED',)`.

So SD-268 (a)'s "a head change that moves `X`'s bytes into a unit of another domain or kind counts as changed (a support failure), never carrying the old review across" is not realized on `/4`.

*Not a regression:* the frozen label comparison (`/15`, and `/1` to `/3`) also integrates this case, since the labels are equal. It is an unrealized part of the repair the stakeholder decided.

*Repair direction (not implemented):* read the guard in `M_n(X)` under `F` as well, i.e. the innermost owner kind of the work's bytes there. Offsets differ between `M_n(X)` and `tree(C)`, so the comparison has to map bytes between the two trees, for example per unit over normalized bytes. Add P1 and a same-kind anchor control as tests.

**B2 (part (b); owner: D3, integration design §10, residual "End 9 until it is built"). The residual says "Nothing integrates wrongly in either case." B1 makes that false on `/4` until B1 is repaired.**
- The residual also understates the strand that the challenge's check recorded (F1, F8):
  - in the Dispatcher-driven flow, no integration attempt is ever made, because `integration_due` withholds it. So "until an integration attempt is refused on merit" depends on a manual request, and the wait is unbounded in practice;
  - an open `REVALIDATE` or `REVIEW(X)` that cannot be answered may be derived;
  - the other escape is an adverse human judgment, which then reaches the next iteration (F8).
- Earlier rounds of this design were NO-PASSed for a misstated residual, so I hold it to the same bar.

## Notes (non-blocking)

- **N1, guard reach (probe P2, executed):** a head carve of `EVIDENCE_RECORD` over `pkg/b.py`, a file inside `s1` that `X` never touched, gives support `[False]` and `REJECT STALE_RETAINED`.
  - The guard covers every byte of the judged `W`, here composite `s1`'s whole `pkg/` prefix, not only bytes `X` wrote.
  - That fails closed and is one reasonable reading of "`X`'s bytes". But once end 9 is built, any concurrent carve of another kind anywhere inside a composite that `X` changed ends `X`.
  - End 9's text should state this reach, and its churn should be disclosed, or the reading confirmed by the owner.
- **N2, test gap (mutant M1 survived):** removing `_judged_bytes`'s `absent` handling (units with no region, i.e. ones `X` deleted) is killed by no test in the new module.
  - That path is untested on `/4`.
  - By reading only: it compares absent units by id, so a head rename of a unit `X` deleted would be a support failure, unlike V4's label-only principle. It fails closed and was not executed.
- **N3, end 9's build location:** the design names `Item._end_at`. The method is `PendingReading._end_at`, which `ContractCandidate` (I12's principal candidate) also inherits.
  - Building end 9 there would end `CONTRACT` candidates too.
  - The design should say whether that is intended, and test it.
- **N4, I6 wording:** "while the support check holds at the head" sits beside a latch that fires "at some admitted head". After end 9 fires, a restored head holds the check but `X` has ended. The meaning is still clear; the wording could be tighter.
- **N5, coverage at the review's position `p` (examined by reading):** the trial state includes the record at the trial entry, so `position_of(review)` in the trial equals the admitted position. Every input is fixed at `p`:
  - `ruleset(p)`;
  - `frame_at(p)`;
  - `_work_changes(through=p)`;
  - `_context` from the submitting result;
  - `rebased`, which is stable for a declared `X'`.

  So no later head or ruleset adoption flips coverage. Reading SD-268 (c) as `D_p[X]` is consistent with SD-244's wording, and the author marked it as their own choice.

  One `/4` behaviour change: when `same_work_content(X, p)` is false, only literal entries on the fixed `W` cover; containing-unit relief is dropped. That is harmless, because such a review cannot support `X` anyway.
- **N6, `/4` scoping, frozen pins and cache:**
  - `/1` to `/3` branch off on `== CUTOVER_RULESET` in both helpers, and the default path of `_covers_judged_content` is unchanged. The frozen-system subtests pass.
  - `DERIVATION_VERSION` is `/16`. The only other user is the checkpoint key (`history.py:292`), and no stale `/15` pins remain (prior-version lists and dated historical mentions only).
  - Domain is a function of kind (`DOMAINS`), so the domain comparison is redundant but harmless. Kinds outside `DOMAINS` map to domain `None` and are still told apart by kind.
- **N7, part (b) text otherwise sound:**
  - End 9 states SD-268 (b) exactly: it fires when the repaired support check fails where `D_k[X]` exists, and routes the next iteration with the Manual §5.10 (b), §8.3 step 7 and catalogue §10.4 citations.
  - Making it a latch follows I1's discipline (end 3's no-revive reason applies equally). It is stricter than the integration-time reading, but within the design's authority.
  - It is read before submit, because `Items.pending` → `candidate_end` scans every admitted position from `x`'s admission.
  - Admission's step 7 `pending_codes` already reads `Items.pending`, so "no new Admission or Dispatcher code" holds.
  - The cache bump to `/17`, the tests and the mutants are realizable.
  - The number, the precedence and the L10 disclosure are correctly marked **Proposal** and not decided.
  - End 9's citation "built as `Judgments.same_work_content`" inherits B1 until B1 is repaired.
- **N8:** row 3's helper sentence in `SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md` still says "fixed base frame", which the author disclosed. Reconciling that text is owed by row 3's owner.

## Executed evidence

| Run | Result |
|---|---|
| `tests.ssds.test_phase_g_judged_content_one_structure` on the clone | 9 tests OK (91 s) |
| Probes in `/tmp/claude-1000/chk-f-rebase-probe/orchestrator/tests/ssds/test_probe_chk.py` (a copy, not the clone) | P1 `ACCEPT ()` (B1); P1c `REJECT STALE_RETAINED`; P2 `REJECT STALE_RETAINED` (N1). Full outputs quoted above |
| No-op mutant, `/tmp/claude-1000/chk-mut/noop` | 9 OK (95 s) |
| M1, `/tmp/claude-1000/chk-mut/m1` (absent-unit set dropped) | **survived**, 9 OK (95.5 s) |

The load average was checked before each job.

## Not examined
- the same-prose retained enactment member (F5);
- moves into a real other domain (D1, D2, D4);
- `CONTRACT` and partition parts, item-level reviews, and reviews declared in frame `X'`;
- a ledger adopting `/4` mid-history;
- the Admission trial path with `change` (a review admitted alongside its own transformation);
- the Dispatcher serve pass, performance (end 9 adds `same_work_content` per position per pending candidate), the full suite and the real ledger;
- other term kinds that resolve differently between `M_n(X)` and `tree(C)`. Only anchors were found by reading, since heading and symbol lines are content and would move a revision.

## Verdicts
- **(a): NO-PASS** on B1.
- **(b): NO-PASS** on B2. The end-9 text itself is sound (N7). B2 clears once B1 is repaired and the residual is restated (N1 and N3 to be addressed in the same pass).

## Required answers
1. **Material findings:** B1 and B2; N1 and N3 are material for end 9's build. I launched no tools beyond those listed and no agents.
2. **Realized results or gate evidence:** none prepared. I ran tests, probes and one mutant on scratch fixtures only.
   - Null envelope, examined: the new module; P1 (anchor carve, other kind); P1c (file-term control); P2 (carve over untouched composite bytes); M1 with its no-op.
   - Null envelope, not examined: the list above.
3. **Variants:**
   - One product mutant, M1 (the absent-unit comparison removed), plus a no-op.
   - Selection criterion: test discrimination on a path the module seemed not to cover. Nothing was selected; M1 is a diagnostic, not a candidate.
   - The probes are 3 scenarios, not product variants.
   - Data: signed scratch fixtures (`Premises` / `SignedCarrier`, the new module's lineage), with no held-out data.
   - Nothing was changed after seeing results.
