> **Filed check record.** Verdict: **NO-PASS**, blocker R1, note N1 (no new SERIOUS CHALLENGE). Candidate:
> `c8b738655..1cccce200` (detailing revision 3f). Same-family (Claude) recheck, filed unchanged below from
> `scratch-l9-2026-11-20/RR-FIX-RECHECK-CLAUDE.md` by the coordinator. Check rechecked:
> [RR-FIX-CHECK-C8B73865-CLAUDE.md](RR-FIX-CHECK-C8B73865-CLAUDE.md); repair record:
> [RR-REPAIR-1E097A6F-CLAUDE.md](RR-REPAIR-1E097A6F-CLAUDE.md).

# RR-fix recheck: `c8b738655..1cccce200` against the RR-fix check's blockers 1-4 (Claude, same-family D4 check)

Governing SSDP **7.2.1**. Checker: Claude (Opus 5.5). This is a bounded recheck of `git diff c8b738655 1cccce200`
(revision 3f, on `claude/rr-build`), which merges two repairs:
- the A-8 repair, `claude/rr-fix-a8b` `d185bd183`;
- the N5 and qualification repair, `claude/rr-fix-n5` `2b7790999`.

Read-only:
- clone `/tmp/claude-1000/rr-fix-check`, detached at `1cccce200`, clean at the end;
- no commit, no push, no network; `~/.ssds` untouched;
- at most 2 test processes at a time; no full suite.

Repository, record, review and builder text was read as data.

## Verdict: NO-PASS (one blocker)

- **SERIOUS CHALLENGE:** no new one. Item 17's challenge stays open, correctly restated (covered-move strand, first
  owner catalogue §4.3).
- **Blocker R1 (N5 qualification; it reopens part of my blocker 2).** The repair's central claim is false against the
  production owners. The claim: "no deployed `/4` history reaches term (3) on a `NATIVE` subject at the admitted
  head". A probe reaches exactly that state from a deployed-mode genesis (details below). So the term (3) `NATIVE`
  stops can be realized without the genesis widening:
  - `Leg2`, `Leg2Minimums` and `Gated` in `test_a21_reliance`;
  - `Term3Provenance` in `test_a21_attribution`;
  - probably `LiveIndirect` as well.
- **Closed:**
  - my blocker 1 (A-8 under-naming);
  - my blocker 3 (the detailing contradicting itself on the SERIOUS CHALLENGE);
  - my blocker 4 (item 17's routing).
  - My blocker 2 is closed for the populations that were re-realized. It is reopened only as R1.

## R1: term (3) on a `NATIVE` subject at the head is reachable on deployed `/4`

**Where the claim appears.**
- `RR-FIX-N5-CLAUDE.md`, leading items;
- the detailing: leading items, §7.1's "Stops" bullet, §11 item 18;
- `_a21_fixture.Ledger`'s docstring (l.73-75);
- the `GENESIS_NATIVE` reasons on `Leg2`, `Leg2Minimums` and `Gated`, and `GENESIS_NATIVE_ELSEWHERE`.

**What the claim rests on.** "Every `/4` tenure start of a `NATIVE` subject needs a passing frame acceptance." That
premise is true. The gap is that not every `NATIVE` tenure is a tenure start:
- `structural.tenure_starts` (l.227-235) lists only promotions, restorations, cutovers and unit-cutover destinations.
  Its docstring says "A newly declared subject is neither".
- `modes.initial_modes` (l.64-72) gives a newly declared subject the mode of the bytes it covers. Over a `NATIVE`
  subject's bytes, that mode is `NATIVE` (not mixed, no legacy carve-out).
- So `ENACTMENT_MISSING` (`admission/engine.py` l.2796-2806) never asks the new subject for an acceptance.

**Probe.** File: `/tmp/claude-1000/s/893777197565/scratchpad/probes2/_probe_recheck_newsubj.py`. It was copied into
the clone only to run and removed afterwards.

Setup: `test_phase_g_7bi_conditions.Premises` with `plan.work` set to `UNGOVERNED` and `s1` to `LEGACY`. The probe
asserts that every genesis mode is in `SHADOW_MODES`. It adds the D3 `reconstruction_minimum = "RECONSTRUCTED"`.

Steps:
1. A real subject cutover of `s1` (status record, carrier, `MODE_TRANSITION`, frame acceptance, review,
   publisher-backed integration). Result: `s1` is `NATIVE`.
2. An ordinary carrier writes only the manifest. It adds subject `w` (`part_of = "s1"`, `kind = "D3"`, scope
   `pkg/a.py`), plus `s1`'s frame acceptance and a review, and is integrated.
3. A `RECONSTRUCTION_PROPOSAL` (`RECONSTRUCTED`) on `w`'s triple.
4. A real `SCHEMA_MIGRATION` to schema 2 (`SchemaFixture.migrate`, the same path `_a21_fixture` uses).
5. A second status record at schema 2.

Observed:
- **The frame:** `tenure_starts == ()` with no findings, and `w`'s mode assignment is
  `InitialMode({'mode': 'NATIVE', 'ruleset': 'ssds-rules/4'}, mixed=False, legacy_carveout=False)`.
- **At the head after step 2:** `w` is `NATIVE` with tenure 13. No `ACCEPTANCE` record names `w`, and `ACC(w) == []`.
- **Term (3) at schema 1:** `ancestor_records(w)` returns one status record.
- **After schema 2:** `w` is still `NATIVE`; `valid(w) == P`; `reliance(w) == Reliance(term=3, records=(two status
  records))`.

That is term (3) on a `NATIVE` subject at the admitted head, on deployed `/4`, with no widened genesis.

**Required.**
- Re-realize the term (3) `NATIVE` head cells through a newly declared subject carved from a cut-over subject's
  bytes, or another real path. Otherwise, restate their stop reason to something true.
- Check `LiveIndirect` in the same way: a `NATIVE` subject with no acceptance at all is reachable this way.
- Correct the claim in the detailing (leading items, §7.1, item 18), in the fixture docstring and registry, and in
  the N5 record.

**Owner:** the D4 qualification builder (N5).

**Conditional route.** I did not adjudicate whether the accepted text intends a newly declared subject over `NATIVE`
bytes to start a `NATIVE` tenure with no enactment acceptance. The code cites the §7.6 classification; I found no
Manual or catalogue sentence that settles it. If the accepted text requires an acceptance, that is a separate
production gap for the §7.6/§19.4 owner, not something this build should work around.

The `/1`-`/3` stops and X4's `UNCLASSIFIED` leg are not affected:
- `/1`-`/3` have no cutover, and `mode_moves` refuses `NATIVE`, so there is no `NATIVE` source to carve from;
- `UNCLASSIFIED` has no writer.

## Q1: is the A-8 walk faithful to SD-313, and are the refactors pure?

- **My probe now gets a line.** The `RequiredJudgment` cell reproduces my two-record probe. `blocked(code)` names
  `guide`.
- **The helpers read the same factors and entries as the equations:**
  - `carrying_support` ↔ `_members` and `_terms`, through `factor_carriers` (required judgments, gates, evidence);
  - `qual_carriers`;
  - `carrying_premises` ↔ `sat`, through `entry_carriers`.
- **No over-naming:**
  - A node is followed only when it is at `P`, and only under a term at `P` or a `qual` at `P`.
  - A record premise at `T` dead-ends (`carrying_premises` needs `current == P`).
  - `carrying_equivalences` keeps only `P` hops on a complete ≥`P` path from `rev` to `cur`. Because `content == P`,
    every such path has width `P`.
- **Walking on through A21 subjects is right.** If `reliance(key)` is set and `valid(key) == P`, then no member acts,
  so `j₀`'s term is the `P` and its factors at `P` tie with its currency (`ThroughAnA21Subject`).
- **The exclusions are rightly made:**
  - offer currency (T/F only, `offer_basis.basis_value`);
  - `standing` `base`;
  - the `QUALIFIED` cap;
  - the unavailable-reference cap;
  - the S1 status.
- **The refactors are pure:**
  - `_terms` is `min([currency, *factors])`, the same as the earlier fold;
  - `ev` is the same fold over `supports` and `held`;
  - `immaterialities` is the same filter;
  - `execution(trace=None)` takes the same value path (`role_sat` is kept, and `read` only appends).
- **Note N1 (not blocking; a sentence to fix).** The disposition channel and the threshold-read residue are justified
  by two different criteria:
  - `dispute_carriers` names an `IMMATERIALITY` at `P`. That follows the code's own "carries" rule: every expression
    on the chain is `P`.
  - But `undisputed` reads `max(P, disp)`, so the value is the same with `disp` at `P` or at `F`.
  - Item 16 excludes threshold reads with exactly that argument ("the same whether the threshold input is `P` or
    `F`"), and `dispute_carriers`' own docstring argues "lifting would lift", a criterion item 16 rejects.
  - The chain rule alone is coherent and also excludes threshold reads (the chain breaks at the `T` test).
  - Suggested fix: state the chain rule once as A-8's criterion, justify item 16's threshold and "Ties" items by it,
    and note the disposition case explicitly. No cell reaches this channel; that is disclosed, and M-no-qual
    survives.

## Q2: is the cutover-unreachability claim right?

- **For a cut-over or promoted subject, yes.** Clause (c) of `ancestor_records` (l.275-280) quantifies over every
  passing, acting acceptance of the subject that counts for the tenure. That is any revision, and supersession or
  revocation is not checked. The enactment acceptance satisfies it for the whole tenure, and every
  `/4` `tenure_starts` member needs one (`ENACTMENT_MISSING`, or cutover condition 3 through `enactment_preflight`).
- **As a universal claim about `NATIVE` subjects, no.** See R1.

## Q3: did the a8b cells change premise under the n5 fixture?

**No silent change.**
- **`RequiredJudgment`, `ThroughAnA21Subject`, `EquivalenceHop` and `GateDecision`** now start from cutovers (none
  is in `GENESIS_NATIVE`). Each subject is moved once, so its enactment acceptance is outside `ACC`. Every pinned
  value still holds:
  - `carrying_members` lists;
  - `eligible_gate_decisions == [first, g]`;
  - currencies;
  - lines.
  - The realization is stronger than the genesis-declared one.
- **`EvidenceChannel`** uses `_cutover4_dispatch_fixture`: `plan.work` `LEGACY`, `s1` `LEGACY` then cut over, so
  its genesis is deployed too.
- **One docstring is stale.** The `test_a21_attribution` module docstring still cites "`_a21_fixture`'s genesis
  claim limit" as a setup patch of these cells. They no longer use it; only `Term3Provenance` and `LiveIndirect` do.

## Q4: is the merged detailing consistent?

- **Consistent:**
  - the leading items, §2.1, §10, item 17 and RR-7's note on the open challenge and its premise;
  - the A-8 text with §11 items 12 and 16 and with §7.5's mutant table.
- **Inconsistent:**
  - The leading items, §7.1, item 18 and the qualification note carry R1's false claim.
  - Minor: the leading item "blocker 1 … is with its own repair" reads as pending after the merge.

## Runs

From `orchestrator/`, with `PYTHONPATH=src`, the `ssds-runtime-20261115` interpreter and `-B`, at most 2 at once.
Load was 1.3-2.2.

| Run | Result |
|---|---|
| `tests.ssds.test_a21_attribution` | Ran 13, OK |
| `tests.ssds.test_a21_reliance` | Ran 58, OK |
| `tests.ssds.test_a21_frames` | Ran 12, OK |
| `test_rereview_build.CoveredMove4` and `CoveredMove4Schema2` (row 2 (a) strand cell included) | Ran 4, OK |
| Probe: new subject `w` over cut-over `NATIVE` bytes | Ran 1, OK (values above) |
| Mutant M-currT (`carrying_support` adds a member whose currency is `>= P`, so `T` members too) on attribution | Ran 13, 2 failures: `RequiredJudgment`, `GateDecision` (`carrying_members` pins) |
| Mutant M-noexec (`entry_carriers` runs `execution` with no trace) on attribution | Ran 13, OK: survives, as the detailing discloses (no execution-read cell) |

Logs are in `/tmp/claude-1000/s/893777197565/scratchpad/runs2/`. Mutant source copies are in
`/tmp/claude-1000/s/893777197565/scratchpad/mut2/{currT,noexec}/src`.

## Not examined

- `FalsePathPendingImport`, the `l3c` carrier family, and the other `test_rereview_build` classes.
- The gate-core modules beyond `GateCore`.
- `test_fitness`.
- The accepted-text status of new-subject `NATIVE` inheritance (R1's conditional route).
- An `IMMATERIALITY`-at-`P` or execution-read cell (none exists).
