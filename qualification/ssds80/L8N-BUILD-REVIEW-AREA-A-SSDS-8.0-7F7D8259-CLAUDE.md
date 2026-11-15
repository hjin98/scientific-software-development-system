# L8n review, area A: pairing, identity, authentication and replay

Reviewer: Claude family, independent. Candidate `review-l8n` at `7f7d8259`, governing SSDP 7.2.1. Read-only clone untouched; every probe ran in a private clone under `$TMPDIR/areaA/wc`.

## Verdict: PASS (area A)

No D4 blocker found in pairing, identity, authentication or replay. One draft-reading ambiguity is worth an owner decision (N1). It is fail-closed and below SERIOUS CHALLENGE.

## SERIOUS CHALLENGE

None.

## Blockers

None.

## Answers to the area questions

**`carrier_pair` against the draft's first two bullets** (`orchestrator/src/ssds/derivation/human_carrier.py:40-87`)

- **What it checks.**
  - The ruleset is `/3`.
  - There is exactly one `TASK_RESULT` and exactly one `COORDINATION_DECISION`.
  - Both are `HUMAN`, unbound, previously unadmitted, and by the signer.
  - The decision is an `AMEND` with an `ADMITTED` frame, naming exactly one record.
  - The result submits the request's candidate with no `adopts`, in its own transformation frame.
  - X is neither already submitted nor a registered rebase.
  - The task is the exact deterministic token, and no admitted result uses it.
  - The named obligation is a `COORDINATE` held by `HUMAN`, has a plan, and is `READY`.
  - The plan has an Objective, and a standing `ACCEPTED` plan acceptance names that Objective's current revision.
- **The plan-acceptance check (`:83-84`).**
  - `Workflow.plan_acceptances` keeps only `ACCEPTED` acceptances with `d.current > F`, so superseded or revoked ones (current `F`) do not pass.
  - The Objective unit is plan-specific (`plan.work.objective`). An equal `{unit, rev}` therefore names this plan's current Objective; another plan cannot match by equality.
  - Nuances:
    - a `P` acceptance passes without the provisional-scope test that `Workflow.covered` applies (N4);
    - a plan-unit change makes the acceptance current `F`, because item revisions are judged `EXACT` (N1).
- **R118 write scope** is verified elsewhere, not in `carrier_pair`:
  - `integration_codes` on R121's pretrial: `Conformance.bound = carrier.obligation`, `principal_plan = (plan,)`, then `outside_scope` (`engine.py:2443-2451`). Reproduced in P18: plan and `records.md` give `AUTH_WRITE_SCOPE`.
  - C8 (`legality.py:293-311`) additionally needs a write to `carrier.plan`'s own `PLAN` unit.
- **Non-held or answered decision:** refused. An answered realign decision is no longer derived, or its readiness is not `READY`. Reproduced in P03.
- **Signer = actor = AMEND actor = result actor:** yes.
  - `_human` (`authenticate.py:483-490`) refuses `AUTH_ACTOR` on any record whose actor is not the signer.
  - `carrier_pair` re-checks both records against `human["actor"]`.
  - `integration_codes`' producing test compares the human actor with the result actor.
  - Reproduced in P11 (carrier level) and P20 (forged binding actor gives `AUTH_ENVELOPE`).

**Exact held prefix** (`engine.py:1312-1314`)

- A signed request at a stale base with a prefixed unbound human result in `passing` is refused `REF_BASE` as a whole. Never-lost reports are salvaged (existing test; P12 for a records-only variant).
- An agent `HARNESS` request carrying the human prefixed pair has those records refused at authentication (`AUTH_ACTOR`/`AUTH_ENVELOPE`/`AUTH_VERSION`). The prefix condition therefore never fires, and agent stale-base behaviour is unchanged (P22).
- Non-`/3` ledgers never add the carrier `REF_BASE`.

**Task identity**

- `carrier_task` hashes JCS `[ledger_id, actor, decision, amendment id, X, predecessor digest]`. It is identical at admission (`state.n` = head) and on replay (`Workflow.historical(h, n-1)`).
- Each of these was refused, nothing enacted, head and ref unchanged:
  - an existing agent task id (P06);
  - a prefixed digest over a stale predecessor at the current base (P07);
  - reuse of an admitted carrier's task string (P08);
  - a digest naming a different decision (P05);
  - an AMEND naming a non-held or non-existent obligation (P04);
  - a request candidate different from the result's (P10);
  - two carriers, or one result with two AMENDs, or two results with one AMEND, or two candidates (P09, four variants).
- The prefix is reserved for agent envelopes by issue-position ruleset (`authenticate.py:328-331`). Existing activation tests cover `/3` refused and `/2` kept.

**Prefix outside `/3`**

- `/1` (P16) and `/2` (P17): `REJECT REF_TRANSFORMATION`, AMEND refused `OBLIGATION_PLAN_CHANGE_MISSING`, nothing enacted, no carrier `REF_BASE`.
- The identical probe at baseline `1878aa9b` (B16) gives byte-identical codes, so historical behaviour is unchanged. As at baseline, the earlier `REF_TRANSFORMATION` masks R23's own `SCHEMA_UNSUPPORTED`.
- On `/3`, a records-only unbound human `TASK_RESULT`, prefixed or not, is still refused `SCHEMA_UNSUPPORTED` (R23 kept; P23).

**Replay: `admitted_carrier` and `carrier_for_record`**

- **Positive and rebase.** A cold `History` from the committed chain reconstructs a pair exactly equal to the admission pair, and Conformance, `_admission_plan` and the AMEND join agree.
  - Covered for the positive case (P01) and the Y≠X rebase case (P02).
  - Covered for two sequential carriers (P24, with the lapsed acceptance counted).
- **Mutated committed entries.** Each of these replays as no carrier (P13): a retargeted AMEND, `admitted_commit` not equal to icommit, a second AMEND, a `REJECT` entry, a records-only entry (`integrates` null), wrong `integrates`, and a half pair (the last three are existing tests).
- **Declared boundary (`00109f28`).** A self-consistent mutation to an unregistered human actor, or a `PARTIAL` outcome inside a host-committed `ACCEPT`, does replay as a carrier (P13a, P13c).
  - This matches the declared boundary: the host's committed admission is the authentication fact, as for ordinary human judgments. Derivation never re-checks `roots.humans` for those either.
  - It is not a defect, but the lead should know the boundary is exactly that.
- **Trial override cannot leak.**
  - `trial_human_carrier` is set only by `extension.trial` on a freshly built trial `History`.
  - Committed reads always build a new `History` from the read chain, which has no attribute (P14).
  - The engine reuses the pretrial only for `integration_frame` and `_rerun_commits` before commit (`engine.py:860`), which is the intended in-memory pass.
  - The override is trusted beyond its membership check. A forged override with real ids and another plan would be served (P14), but only Admission sets it, from `carrier_pair`.
- **Recursion and cost.**
  - `admitted_carrier(h, n)` reads only `Workflow.historical(h, n-1)`, a strictly decreasing position, so there is no cycle.
  - Non-carrier positions exit before any historical workflow is built (ruleset, admission, `integrates` and prefix filters first).
  - The `reports.py:1153` lineage loop walks parent positions and only builds a workflow at carrier positions.
  - Measured: two `admitted_carrier` calls, at one position, in 0.11 s, for a cold head derivation with one carrier (P15). See N3 for the uncached cost.

## Non-blocking findings

- **N1. The plan-acceptance reading is stricter than R118/§13.6 (owner decision).**
  - The draft says "verify that exact accepted plan's current Objective". It is implemented as requiring a standing current `ACCEPTED` plan acceptance (`human_carrier.py:83-84`).
  - Any plan-unit change lapses that acceptance. So after one carrier AMEND, the next human-held S-1 decision in the same chain cannot be carried until an independent re-acceptance.
  - Reproduced in P24. The second carrier is `REJECT REF_TRANSFORMATION`, AMEND C8. With only that check relaxed, the same request is accepted.
  - The agent principal route (R118) has no such requirement. SD-189 does not state one either.
  - It is fail-closed, and R136 adverse-plan coordinations are never human-held with a plan (`Reports.principal`), so no R136 deadlock follows.
  - Ask the owner to confirm the intended reading.
- **N2. Reports does not consume the in-memory pairing in R121's records-only pretrial.**
  - `_amend_transformations`, `_admission_plan` and `_human_recovery_lineage` call `admitted_carrier`, not `carrier_for_record`.
  - In the pretrial (`integrates` null) the AMEND therefore joins no X. `_realign_wait` reads "absent change, next decision owed", whereas the agent path reads "awaiting-amendment" (P19).
  - In the final trial the reconstruction equals the override (P19), and no admission decision was observed to depend on the pretrial reading.
  - Routing Reports through `carrier_for_record` would make the draft's "trial receives the same verified pairing" literal.
- **N3. The replay path is uncached.**
  - Each `admitted_carrier` call at a carrier position reruns `carrier_pair` and `icommit_spec`, which is a full three-way merge (`icommit.py:147-163`).
  - It is called per AMEND join and per lineage step. Only `_admission_plan` is cached.
  - The cost is bounded by human AMENDs, so this is a cost note only.
- **N4. Provisional acceptances pass unconditionally.** A `P` plan acceptance passes `carrier_pair` without `covered()`'s provisional-scope test. It is low consequence and arguably moot under N1's owner decision.
- **N5. Y is re-derived rather than read from its owner.** `admitted_carrier` recomputes the final-Y identity (`transformation_id(base, C)` on the merge branch, else `id(X)`) instead of calling `frames.integration_target` or `integration_fields`. It is equivalent today (proved in P02 and P24) but duplicates the owner.
- **N6. Refusals are not diagnostic.** When `carrier_pair` returns None, the visible codes are a generic `REF_TRANSFORMATION` plus the AMEND's C8. This is fail-closed and correct, but nothing tells a human why (stale predecessor, alias, answered decision or lapsed acceptance).
- **N7. Owed tests the draft lists are absent from the suite.**
  - Missing: wrong signer; non-held or answered decision; task alias; duplicate or mismatched candidate and decision; an unbound non-human route; a retained prior request; a mutated committed pair beyond `integrates` and half-entry; sequential carriers.
  - The code passes all of these in my probes except the retained prior request, which I did not probe.
  - The P-series can be adopted as the owed tests.

## What I ran

- Baseline: the two L8n carrier modules, 11 tests, OK.
- Final run: all four L8n modules plus my probes, 104 tests in 304 s, OK.
- Probe set P01-P24 on `HumanCarrierFixture` through the real Admission and Publisher, plus cold replay.
- B16 on a `1878aa9b` worktree for the `/1` comparison.
- One mock-relaxation in P24 to isolate N1's cause.

## What I did not examine

- Recovery, fence and SD-204, Publisher fencing and late paths, which are area B.
- Conformance's memory-state choice for the carrier (`conformance.py:356`).
- The offer/S-4 composition.
- A retained prior request.
- "Unrelated plan change", which is review's semantic question.
- Ruleset-adoption upgrade into `/3`, reasoned only: the fixture is `/3` from genesis.

## Probe files

- `/home/samjin/agent-skills/scientific-software-development-system/scratch-l8n-review-2026-11-15/area-a/test_areaA_probes.py`. Place it in `orchestrator/tests/ssds/` and run `-m unittest tests.ssds.test_areaA_probes`.
- `/home/samjin/agent-skills/scientific-software-development-system/scratch-l8n-review-2026-11-15/area-a/test_areaA_baseline_probe.py`. Run it on a `1878aa9b` checkout.

## Required answers

- **Material findings:** N1 (stricter plan-acceptance reading, reproduced, owner decision) and N2 (the pretrial Reports join, reproduced). There are no blockers and no SERIOUS CHALLENGE. I launched no agents or tools beyond the local test runs.
- **Realized results or gate evidence:** none. This was software review with fixture probes only, and no scientific results were produced or reviewed.
- **Multiple variants:**
  - Not in the scientific sense: no analysis, pipeline, preprocessing, model or parameter variants were evaluated.
  - Probe iterations: three fixture corrections after seeing results. P03, P08 and P09 initially reused deterministic AMEND ids, which I fixed by a unique `recorded_at`. P16 and P17's expected code was changed to the observed `REF_TRANSFORMATION`, after the baseline confirmed it.
  - One diagnostic mock in P24.
  - No held-out data. All lineage is in this session.
