# Cross-family recheck: Phase G 7b-ii repair at `e78c0c04`

**Verdict: PASS.** No blockers remain and I found no new defect. No SERIOUS CHALLENGE.

| | |
|---|---|
| Protocol | SSDP 7.2.1 |
| Reviewer | Claude-family (Claude Opus 5.5) |
| Candidate | local `codex/7b-ii-build` at `e78c0c04`, one commit above `8ff3cebe` |
| Repair delta | 7 files, +165/-10 |
| Runtime change | only `derivation/unit_cutover.py`, plus the private cache key in `derivation/history.py` |
| Earlier check | `check-8ff3cebe.md` (NO-PASS on B1 and B2) |

I read the report `CODEX-7B-II-REPAIR.md` and the evidence in `repair-evidence/` as data. Nothing was changed in the main repository's branches, worktree or tracked files. There was no push, no network access and no real ledger. My probes, mutants and logs are in `7b-ii-build/review/recheck/`.

## Blockers

None remain and none are new.

### B1: closed

**What changed.** `integration_effect` now refuses a recorded native effect in two cases where it used to return early:

- **No integration target:** when `Y is None`, the native effect alone is now enough to refuse.
- **Ordinary carrier:** when `Y` exists but is ordinary, the early return now also requires `not native_effect`. So a native effect always reaches the `integration_fields(Y)` comparison before anything is folded.

The cache key moved to `/9`. This was needed because an old checkpoint could already contain a fold made through the B1 hole.

**What I ran.** My own probes ran against `e78c0c04`, cold and resumed from a checkpoint. The logs are `recheck/probe-b1-e78c0c04.log` and `recheck/probe-original-e78c0c04.log`.

| Probe | Result (cold and warm both) |
|---|---|
| **P1**, unchanged from my first check | `Undecidable: ... integration identity/effect differs from final Y` at the forged entry |
| **P1 control** (X2's own fields) | Folds normally |
| **P1y**, new: same forgery, but X2 has no target after a conflicting concurrent integration | `Undecidable: native unit integration has no target` at the forged entry |
| **P1y control** | Folds normally |

In each refused case:

- `undecided` sits exactly at the forged position.
- The prefix before it still reads `subj(u) = s1`.
- There is no half state.

Codex added the regression test `test_t21_ordinary_carrier_cannot_smuggle_native_deltas` with the same three variants. I built my probes independently rather than reusing its code.

### B2: closed

My original mutant, `claude_matches_tenure_only`, keeps only the source-tenure clause of `_matches`. I reran it on a fresh copy with an inherited environment, over the six native modules (43 tests).

- It is now **killed by assertion**, two failures: `test_t18_move_identity_and_endpoint_effect_have_independent_drift_legs`, legs `members` and `endpoint`.
- There were no import, syntax or uncaught-owner errors.
- The no-op control over the same 43 tests passed.
- Logs: `recheck/mutants/`, `results.json`.

The new tests line up with the clauses as follows:

| Leg | Clause it separates |
|---|---|
| Removing child `w` | move-identity equality |
| T `renamed_from` | endpoint `_effect` |
| Source-mode round trip | source tenure |
| Competing carrier, rewritten T19 | the extra-root loop |

Each leg holds the other conjuncts true and asserts the exact native code set and the Admission code set. Each also asserts that the iteration, budget, ref and tenure are unchanged.

## Notes

### Earlier notes, now strengthened

I read the code for each of these.

- **N1 (geometry assertions):** each invalid-geometry case now asserts its own structural code, `no_frame == 'ill-formed'`, and that `p` is absent from the legal roots. The new-destination case asserts `STRUCT_MODE_MIXED`.
- **N2 (request replay):** adopted as `test_t16_exact_request_replay_keeps_original_wait`. My probe P2 still agrees: REJECT is kept, nothing is appended, and a fresh request integrates.
- **N3 (T19):** the test now asserts exactly `{REF_TARGET, OBLIGATION_PREDICATE_UNMET}`, and that pending, iteration, budget, ref and `integrates` are all unchanged.
- **N9 (trial suppression):** the T17 observer now asserts `frame is None` at `Admission.trial` *before* calling the real trial. Trial suppression is therefore tested on its own, apart from the History guard. Codex reports its `release_trial_not_suppressed` mutant now dies by that assertion; I did not rerun that one.
- **N4, N5, N7, N8:** unchanged.

### New notes

None of these block.

- **RN1 — the widened `REF_TARGET` is never what ends the carrier on the realized legs.**
  - On every realized drift leg, an earlier ending has already closed the carrier before the widened native `REF_TARGET` applies: `3 own-unit move` (S-16) or `3a no frame (ill-formed)`.
  - So the clauses are discriminated at the native-code and Admission-code boundary, and the unchanged budget is asserted. But no realized case shows `REF_TARGET` itself ending an otherwise pending carrier. Codex states this.
  - Recommendation: disclose it at L10 with R8's widened-attribution item, so it is not read as a demonstrated merit and budget path.
- **RN2 — an ordinary integration with no target replays without complaint on `/4`.**
  - My P1y control shows it: an `integrates` naming a carrier with no target folds silently.
  - This is ordinary, non-native behaviour, and the same class as F-7BII-R1 below. Codex did not probe `/4` ordinary drift.
- **RN3 — the native-effect predicate only looks at existing NATIVE subjects.**
  - The predicate (`native_effect`) requires the destination to be an existing NATIVE subject at k-1.
  - Forged deltas that move a LEGACY unit into a *newly declared* subject are therefore not caught by the native guard. Whether such a subject would come out NATIVE depends on `initial_modes`.
  - This sits outside 7b-ii's legal geometry (R2/T28), so it is ordinary structural replay trust, i.e. F-7BII-R1's class. I did not probe it.
- **RN4 — B2's discriminators work clause by clause, not field by field.** They test each Boolean clause, not every field inside `Move`. Codex discloses this, and it is enough for R8/T18.

## The two findings

### F-7BII-R1-ORDINARY-DELTA

**What is confirmed.** Codex's probe shows that on `/1`, `/2` and `/3`, replay folds a host-signed admission whose `adopted_deltas` belong to another carrier. I agree with the observation; RN2 adds a related ordinary `/4` case.

**Reachability on the real `/1` shadow ledger under F1: not reachable through any producer.**

- Admission builds the entry's fields only through `frames.integration_fields`. That one owner serves both the trial and the committed entry, and `adoption_codes` checks request-supplied adoption deltas before append.
- So a mismatch can only come from three places:
  - a compromised host signing key, or a host-signed append made outside Admission;
  - a future Admission defect;
  - corrupted storage that still verifies, which is not a realistic case.
- It is a gap in defence-in-depth re-validation on replay. It is not a request-path bypass.
- I did not audit every Admission write path, and I did not open the real ledger.

**Repair route: not a D4 fix like F-GR29. It needs its owner, and the stakeholder.**

- F-GR29 tightened an *append-time* check under an existing contract. Its replay was left unchanged on purpose ("interpreted as recorded").
- An old-system fix here would change *replay*, i.e. how existing ledgers, including the real `/1` shadow, are derived:
  - A recorded entry that fails recomputation would make the ledger `Undecidable` from that point on.
  - `Y` derivation has changed across builds, so a strict recompute check could even catch genuine historical entries.
- That changes the accepted host-trust and replay model (Manual §21.6, with §23.6/§25.2's compromise handling) and old-system behavioural equivalence (7b-ii-R11). So it belongs to the replay/trust owner, with a stakeholder decision.
- A D4-only interim is possible: a non-mutating consistency diagnostic or audit that reports mismatches without changing what is derived.
- It does not block 7b-ii. R9's native obligation is met.

### N6 (SD-248 cache key on round 211)

**Not unsafe for the real `/1` shadow. A small defect for fixture checkpoints. Integrating with this line makes it moot.**

**What is at stake.** Admission does persist checkpoints durably (`engine.py:714`, `write_checkpoint`), keyed by `DERIVATION_VERSION`. So a build of round 211 alone would resume `/6` checkpoints written before SD-248.

**Why `/1` is safe (from reading the code, not from a run).** A checkpoint holds only fold state: heads, sigma, modes, rulesets and integrations. Judgments and `domain_of` are recomputed after resume. On `/1`, `_fold` runs no Support- or Workflow-based semantic check:

- mode-transition replay runs only on `JOINT_FIXTURE_SYSTEMS` (`/3`, `/4`);
- cutover and unit checks run only on `/4`;
- `_fold_modes` runs only from `/2` up.

So the fold state of `/1` cannot depend on SD-248, and resume matches cold derivation.

**Where a difference could appear.** Only on fixture `/3`-`/4` checkpoints, through a fold-time check that reaches `Support.current`, where SD-248's empty-REVIEW disagreement domain could in principle matter. Nothing in this cycle reproduces that.

**Recommendation.** Either give round 211 its own conservative bump when it is recorded alone, which is cheap and matches R10 practice, or integrate it together with this line. The merged tree is at `/9`, which rejects `/5` through `/8`. I do not consider round 211 unsafe to integrate alone for the real shadow.

## Merge report

- **Setup:** a fresh clone of `claude/round-211` at `ae5a8e32`, merged with `codex/7b-ii-build` at `e78c0c04`.
- **Result:** the `ort` strategy merged automatically into `00245c74`, with **no conflicts** and nothing resolved by hand. Only `admission/engine.py` and `derivation/__init__.py` were auto-merged; the repair touches neither.
- **Cache key:** `DERIVATION_VERSION` on the merged tree is `ssds-derivation/9`.
- **Where it lives:** only in the reviewer's scratch clone, `7bii-merged2`.

## Executed evidence

| Check | Tree | Result | Receipt |
|---|---|---|---|
| Full SSDS suite, 3 jobs, 04:43:47 to 05:25:53 | merged `00245c74` | **233/233 modules OK, 0 failed** | `recheck/full-suite-merged-00245c74.txt`, `load-full.txt` |
| `git diff --check 8ff3cebe e78c0c04` | candidate | clean | (this session) |
| P1 and P1y with controls, cold and warm | candidate | B1 closed as above | `recheck/probe-b1-e78c0c04.log` |
| Original P1 and P2 | candidate | P1: Undecidable at position 8. P2: REJECT kept, nothing appended, fresh request integrates | `recheck/probe-original-e78c0c04.log` |
| No-op, 43 tests | copy | OK | `recheck/mutants/noop.log` |
| `claude_matches_tenure_only`, 43 tests | copy | killed, 2 assertion failures | `recheck/mutants/claude_matches_tenure_only.log` |
| Custody | — | the bundle, full-suite receipt and `SHA256SUMS` digests match the report | — |

**Load and ordering.** The load stayed under 9. Probes and mutants ran only after the full suite had finished, one at a time.

**Reused without rerunning:** Codex's protocol, models and snapshot runs, its 232-module candidate suite, and its other mutants. Their inputs outside `orchestrator/src/ssds` and the tests are unchanged.

## Not examined

- Codex's other mutants: I reran only my own.
- Its drift-probe iterations.
- A probe of RN3 (a new destination through forged deltas).
- `/4` ordinary drift beyond RN2's control.
- An audit of every Admission write path behind the F-7BII-R1 reachability view.
- Any SD-248 cached-versus-cold counterexample on `/3`-`/4`.
- Performance.
- Anything involving a real ledger, rollback, fencing or production scale.

## Required answers

**"Report your material findings, including from any tools or agents you launched, or state that you have none."**

- B1 and B2 are closed.
- There are no new blockers.
- RN1-RN4 above.
- My views on F-7BII-R1 and N6 are above.
- I launched no agents.
- There are no scientific findings.

**"Did your work, including any tools or agents you launched, produce, run or review realized results or prepare gate evidence? If so, give your null envelope: what you examined and what material areas you did not."**

- **What it was:** engineering results only, and no gate evidence.
- **What I ran:** the merged full suite, four probe cases plus the original three, a no-op, and one mutant. I also reviewed Codex's receipts as data.
- **What I examined:**
  - the 7-file repair delta;
  - the replay owner `integration_effect` and its `History._fold` call;
  - the new and changed tests;
  - checkpoint persistence and resume, for N6.
- **What I did not examine:** the items under "Not examined".
- **Materiality basis:** whether a change could alter integration permission, membership or tenure folding, merit or budget attribution, or F1 exposure.

**"Did your work, including any tools or agents you launched, evaluate more than one analysis, pipeline, preprocessing, model or parameter variant, including changes made after seeing results, even bug fixes? If so, give count and kind, selection criterion and data including held-out reuse, and lineage including delegated or resumed work, without double-counting overlapping trials; where earlier history is unavailable, a known lower bound, unknown interval and claim limit."**

- **Variants:** yes, diagnostic variants only. Two mutation copies (one no-op, one mutant), each run once. Two probe files, each run once against `e78c0c04`. The recheck probe file was written before any run and not changed afterwards.
- **Selection criterion:** the coordinator's brief.
- **Data:** synthetic fixtures only, with no held-out data.
- **Lineage:** this session continues my `check-8ff3cebe` review. That review's variants (one no-op, three mutants, P1 and P2) are counted there, not here. Codex's 11 repair copies belong to its own lineage.
