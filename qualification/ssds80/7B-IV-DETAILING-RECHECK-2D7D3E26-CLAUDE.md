# Bounded cross-family recheck of the 7b-iv repair at `2d7d3e26`

Governing SSDP **7.2.1**. Claude-family (Anthropic) independent reviewer under the `software-design` Review contract.
The repository was read only. The only file written is this recheck. No new probe was needed (see Executed
evidence).

## Candidate and custody

- **Branch.** Local `codex/7b-iv-repair` at `2d7d3e26`. The merge `e5739320` has parents `a7baebe9` (repaired
  ii/iii) and `42c87e09`, and the iv file in it is unchanged at blob `576efcef`.
- **What the repair changes.** From the merge onward only two files change: 7b-iv, now blob `c94dba0c`, and 7b-i,
  blob `961ed362`, through the Repair 2 delta. 7b-ii (`0d3be9c3` at `9df9de1c`), 7b-iii (`5ce0ab73` at `a7baebe9`),
  `orchestrator/` and `qualification/` are untouched.
- **Checks.** `git diff --check e5739320 2d7d3e26` is clean. Bundle `codex-7b-iv-r1.bundle` heads
  `refs/heads/codex/7b-iv-repair` at `2d7d3e26`, with SHA-256 `fb63f84c…968d`, as the report states.
- **Scope.** `git diff 42c87e09 2d7d3e26` on the 7b-iv path. I read the 7b-i Repair 2 delta only where 7b-iv
  depends on it: R3, R7, the R8 freeze row, T16 and T25.
- **Owners re-read.**
  - Record SD-165.
  - Code at `de7ed2e0`:
    - `admission/checks.py`: `FREEZE_SOURCE` is not merit (F35);
    - `derivation/structural.py:51`: `FROZEN = {REVOKED, BLOCKED, PROVISIONAL}`;
    - `items.py:_end_at`: freeze with `REVOKED` gives `3a no frame (REVOKED)`, otherwise a wait.
  - Repaired 7b-ii R7/R8, with the reasons `ENACTMENT_MISSING` and `ENACTMENT_RELEASE`.
  - Repaired 7b-iii R3: freeze `FREEZE_SOURCE` at lifecycle, the mixed-origin interim, and C2.
  - Both sibling rechecks, with their RN notes.

## SERIOUS CHALLENGE

None new. SC-7b-iv-1 and SC-7b-iv-2 stay upheld and open at the owners the draft now names correctly.

## Closure of the findings of `check-7b-iv-42c87e09.md`

| Finding | Status | Where checked |
|---|---|---|
| SC-7b-iv-1 | Retained, and widened to the third exit. The `(s,r,r)` self-equivalence is included. Lineage f03b15e N3 / `63ddf917` is cited without being treated as adjudication | SC block, C1 |
| SC-7b-iv-2 | Retained. The earliest owner is now the catalogue §19.5 sentence through the register for option 1, and the Manual for option 2. S-26 point 3 / SD-230 settle only the gate's identity | SC block, C2 |
| **B1** | **Closed.** R5 keeps the immediate missing-acceptance `F`, mode, tenure and fence run as settled. It puts behind C1 the derivation and dispatch of returned-triple ACCEPT/GATE/revising review, and validity after a native acceptance of r0. T9, T10 and T17 mark those legs; new T24 discriminates them. C1 option 1 states the consequence explicitly. Option 2 must say whether the recovery obligations are suppressed, nondispatchable or unable to clear invalidity. Deferral is recorded. L10 carries it | R5, T9/T10/T17/T24, C1, L10 |
| RC1 | **Closed.** R7 and T16 make the scope-change refusal provisional on iii-C2. T1 has no intervening signature change and holds under either answer | R7, T1, T16, L10 |
| RC2 | **Closed.** Re-cutover takes 7b-i Repair 2's held-triple freeze at the shared frame and integration: `FREEZE_SOURCE`, non-merit. Rollback takes iii-R3's lifecycle `FREEZE_SOURCE`. The SD-165 / I1 freeze-wait versus `REVOKED`-end split matches the baseline and the record. T25 covers BLOCKED, overridden PROVISIONAL, REVOKED, an equal-tree carrier, a later adverse record, and same-carrier resolution | R3, R7, R8, T25 |
| RC3 | **Closed.** A legal entry with no record, or none eligible, gives `ENACTMENT_MISSING` (non-merit). An exit with no record gives `STRUCT_MODE_MIXED`. This matches repaired ii-R8 (row at `ii:389`) and the GL 7b-iii row | R8, T7 |
| RC4 | **Closed.** ii-R7's settled / `base==T` / `cont` / signature / cutoff predicate applies before attribution. Controls cover a loss between the two cutovers, a loss before integration with and without continuity, and a cutoff before and after `p_c` | R4, T7 |
| RC5 | **Closed**, subject to RN1 below. The mixed-origin interim is asserted independently of iii-C2, including an own-subject cutover later demoted. Missing history grants nothing | R4, T7, T16 |
| N1-N4 | **Closed** | SC/C1/C2, L10 "Acceptance fail-closed is not a product veto" |
| N5 | **Closed** by C-7b-iv-3, with an interim (view below) | R2, T4, C3 |
| N6 | **Closed.** T14's unit leg blocks until a real frame realigns the tree against effective structure; otherwise it records the actual blocking owner | T14 |
| F-R1 | Consumed by 7b-iv as stated. The 7b-i Repair 2 text itself is for the 7b-i reviewer | R3, T25, R10 |

## C-7b-iv-3: my view

It is a **genuine owner question**. It is posed with an owner, options and a recommendation, and it is fail-closed
meanwhile.

Two accepted clauses pull in different directions:

- **§7.6 points to option 2.** Rule 4 says `j` "has not counted for any earlier tenure", and "counts for" is defined
  only for an integration `k` that starts a tenure. Read literally, `jpre`, whose enactment never integrated in
  `k1`, never "counted for" `k1`, and rule 4 would let it bind at `k2`.
- **§1.6 points to option 1.** "Acceptance belongs to a tenure" suggests that `jpre`, made in a frame where `s` was
  in tenure `k1`, ended with it.

A D4 choice either way would decide that tension. The restrictive choice would add a rule that §7.6 does not state;
the permissive one would set §1.6 aside.

The interim is fail-closed:

- `jpre` is excluded;
- `ENACTMENT_CUTOVER` (non-merit) applies when `jpre` is the only witness;
- the earlier pending, frame or end boundary must be proved, not seeded;
- `jpost` after `kb` is the qualified control;
- T4's disputed leg stays unqualified.

Consequence is low: an edge trajectory, fixture-only under F1. So the question can be batched; it should not hold
the build.

The recommendation (option 1) is reasonable. It should state that rule 4's own defined term favours option 2, so the
owner sees the trade (RN4).

## New or remaining blockers

None.

## Notes (non-blocking)

- **RN1 (from the iii recheck's RN1).** R4, T7 and T16 say "every retained covered unit". If 7b-iii adopts its RN1 at
  closeout, the covered set becomes the units whose effective subject at `k-1` is `s`, excluding nested effective
  subjects. 7b-iv must then use that definition, and T16 should add the nested-subject positive control: `P` rolls
  back while ex-UNGOVERNED `A` stays nested and NATIVE. Today's wording fails closed (over-refusal).
- **RN2 (from the iii recheck's RN3).** R8 and T7 cover an exit with no record (`STRUCT_MODE_MIXED`) but not a native
  exit with a recorded but ineligible approval (loss or compromise), which gives `ENACTMENT_MISSING` (non-merit). Add
  that row and the merit/non-merit asymmetry to the L10 payload once 7b-iii closes out.
- **RN3 (from the ii recheck's RN2).** T7's legal entry with no record should assert the exact reason set: only
  `ENACTMENT_MISSING`, with no `ENACTMENT_CUTOVER` co-emitted from T's preflight entry when T's acceptance is also
  missing.
- **RN4.** C3's text should note that §7.6 rule 4's defined "counts for" literally supports option 2, beside §1.6's
  support for option 1.

## Executed evidence

- Custody and diff checks, as above: blob identities, merge parents, the paths the repair changes, the bundle head
  and hash, and whitespace.
- Code reads at `de7ed2e0`: `checks.py` merit sets; `structural.py` `FROZEN` and `_freeze`; `items.py` `_end_at`
  freeze handling.
- Text reads: SD-165 in the record, and repaired ii/iii R7/R8/R3 at their bound blobs.
- No new probe. Codex's run of my unchanged `probe-review.py` (`repair-iv-1/probe-review.log`) reports P1-P3 matching
  my original run. I did not re-execute it, because the repair changes no product code and no oracle depends on it.
  The 1-minute load average was 8.8, which matters only because nothing was run.

## Not examined

- 7b-i Repair 2 as a whole, beyond 7b-iv's dependence on it. That is the 7b-i reviewer's.
- Whether 7a's record window interacts with an already-held freeze.
- 7b-ii/iii text beyond the passages 7b-iv consumes.
- Any `/4` trajectory: all of T1-T28 is unexecuted.
- The assembled builds, regression and real ledgers.
- The GR29/6b lifecycle-freeze observation (gate-lift owner).
- The network.

## Verdict

**PASS** for the bounded repair scope. There is no blocker. RN1-RN4 can be applied at closeout or with the sibling
closeouts. SC-7b-iv-1/C1, SC-7b-iv-2/C2 and C-7b-iv-3 remain open for the stakeholder, together with the inherited
iii-C1/C2, SC-L9T1-1 and SC-G2. This PASS accepts nothing.

## Required answers

- **Material findings:** no new blocker or Serious Challenge. RN1-RN4 are notes; RN1-RN3 carry the sibling RN notes
  into 7b-iv. My view of C3 is above. No scientific findings, and no tools or agents launched.
- **Realized results or gate evidence:** none produced, run or prepared. I reviewed only Codex's engineering
  diagnostic log of my own probe. Null envelope: as "Executed evidence"; unexamined as "Not examined". Materiality
  basis: effect on mode, tenure, validity, permission, dispatch, budget or F1.
- **Variants:** none evaluated. No analysis, model or parameter variants and no re-runs. Lineage is the original check
  `check-7b-iv-42c87e09.md`, whose probe history is recorded there.
