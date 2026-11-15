# Area B: carrier semantic consumers, fence and late recovery

Candidate: `review-l8n` at `7f7d8259`, read-only clone. All probes ran on a private copy (`$TMPDIR/areab/wc`). Reviewer: Claude family, independent.

## Verdict: PASS for area B

No D4 blocker and no SERIOUS CHALLENGE in this area. There are non-blocking findings. N1 and N4 should be closed, or their demonstrations recorded, before freeze.

## SERIOUS CHALLENGE

None.

## Blockers

None. Every consumer I could reach behaves correctly for the human carrier. Every SD-204 condition I probed holds through the real signed Admission and Publisher.

## Consumer map (draft bullet 4)

The 50927c8b list is re-checked here.

| Consumer | Reads the shared pair? | Status |
|---|---|---|
| Admission principal-result (`engine.py:1355-1361`) | `carrier_pair` sets `one` | Resolved |
| R121 step 2, non-COMPLETE (`engine.py:1404-1408`, `1478-1480`) | carrier-specific `CONFORMANCE_RESULT` | Resolved. Two guards; mutant M6 alone survives, M6+M6b is killed |
| R119 reverse coupling (`coupling_codes`) | no; only `principal_system` results | Covered instead by `carrier_pair` requiring exactly one AMEND and one result, and by `gated` refusing any other unbound result |
| `gated` / R23 (`engine.py:2247-2255`) | `carrier.result` exemption only | Resolved |
| C8 `_carries_plan_change` (`legality.py:284-311`) | `carrier_for_record` | Resolved; the written owner must equal `carrier.plan` |
| R136 `condition_codes` (`legality.py:263-279`) | `carrier_for_record` | Code present, but unreachable (N3) |
| Conformance `bound`, `contract`, `principal_plan` (`conformance.py:340-388`) | `human_carrier.obligation` from the held predecessor | Resolved |
| Conformance `route` (`conformance.py:1111`) | carrier gives 2 | Resolved |
| Conformance memory and slots (`conformance.py:356`, `792-809`) | carrier | Resolved: claims only, voluntary memory refused (mutant M3 killed) |
| State `submissions` / `enactment`, History makers | `target.task`, which is the verified fresh carrier identity | Acceptable: the key is admission-verified and unique. Area A owns the identity internals |
| Item settling `_settled` (`items.py:1251-1264`) | **no**: `binding.task` gives `None == None` | **N1** |
| Reports `_realign_wait` (S-1, `reports.py:834`) | `_amend_transformations`, via `admitted_carrier` | Resolved, and probed positive (see below) |
| Reports `_amends` (`reports.py:1290-1311`) | `_amend_transformations` | Resolved: the old position-free `None == None` join is gone |
| Reports `_admission_plan_uncached` (`reports.py:1241-1245`) | `admitted_carrier` | Resolved |
| Fence context (`workflow.py:301-331`), `fence_attention` plan | `target.task == enactment` (the carrier task); `_admission_plan` | Equivalent to the agent route |
| `AUTH_PROTECTED` (`engine.py:2449-2452`) | agent-only, by design | Matches the draft |
| `_task_codes`, `findings_of`, `plan_of`, `items.py:706`/`1618`, `offers.py:232` | need `binding.task` or `binding.obligation` | Demonstrably agent-only |

## Bullet 3 rules

All of these were exercised through real signed Admission.

| Rule | Evidence |
|---|---|
| Normal final Y | Existing test (rebase Y≠X) |
| C8 write-to-plan | Existing test (non-plan edit gives `OBLIGATION_PLAN_CHANGE_MISSING`) |
| R118 scope | Probe: plan plus `records.md` gives REJECT `AUTH_WRITE_SCOPE` and `CONFORMANCE_FAILED`, unenacted, decision still open |
| C34 | Probe: removing the Objective gives REJECT `SCHEMA_UNSUPPORTED`, unenacted |
| Non-COMPLETE | Existing test (`CONFORMANCE_RESULT`, report salvaged) |
| Missing claims slot | Probe: REJECT `CONFORMANCE_RESULT`, no answered AMEND |
| Never-lost salvage on an integration-stage refusal | Probe: report admitted alone |
| SD-133(b) | Existing test; mutant M3 killed |

## SD-203

`test_atomic_human_amend_waits_for_independent_clearance` discriminates: mutant M2, which drops the `REF_REVIEW` atomic wait at `engine.py:2438`, is killed. The same-request self-clearance edge is covered by `test_copied_human_amend_cannot_clear_offer_in_its_own_request`.

Note: the clearing human is the same human who made the offer and who signs the AMEND. This matches the L8l draft's reading, "independently cleared via the offer route" / "separately admitted clearance". Whether "independent" should also exclude the AMEND's own signer is an L8l question, not settled here (reasoned-only).

## SD-204 recovery

All of these are reproduced unless marked.

- **Fence ACCEPT leads to reapplication under `plan.work`, held by PRINCIPAL.** The late ACCEPT counts the landed effect and the late REJECT opens revert. These are existing tests, and they pass.
- **Stale approval of the first fence, signed before any fence exists and submitted after settlement.** Refused `REF_BASE`. Probe `test_probe_stale_first_fence_approval_signed_before_the_fence`.
- **A fence approval does not answer a later late event of the same admission.**
  - After a fence ACCEPT, the original effect lands late.
  - `late_answer` is None, the late attention is derived, and the fence answer and the reapply coordination stand (I10).
  - A fresh, correctly based late ACCEPT then counts.
  - Probe `test_probe_fence_approval_does_not_answer_later_late_event`.
- **A fenced recovery attempt needs its own approval.** This is an existing test. Mutant M7, which makes the lineage only the direct carrier, is killed.
- **Approval revoked before use:**
  - Supersession of a fence `HUMAN_DECISION` is refused: `AUTH_SUPERSEDES` and `OBLIGATION_NOT_DERIVED`. The approval and the reapply coordination stand.
  - Through `COMPROMISED` with `from_position` at the approval's position, `fence_answer` becomes None and the reapply coordination disappears.
  - Probes `test_probe_superseded_fence_approval_withdraws_recovery` and `test_probe_compromised_approver_key_withdraws_recovery`.
- **Recovery scope stays the historical plan's current scope.** A reapply that writes outside `plan.work` is rejected `AUTH_WRITE_SCOPE`. Probe `test_probe_reapply_scope_stays_the_historical_plan`. Plan *replacement* after the fence was not staged; the fixture has a single plan.
- **The original AMEND never authorizes recovery.** True by construction: only a `HUMAN_DECISION` on the attention counts, and `assert_no_recovery` passes before approval.
- **Mutants:**
  - M4 (drop the SD-204 `REF_BASE` at `legality.py:157`) is killed by three tests.
  - M5 (drop `position > event` at `reports.py:1192`) is killed.

## S-1 realignment wait at its actual owner

**No committed test exercises it**, although the draft requires it ("Exercise the same restoration wait…"). My probes do:
- A human carrier AMEND adding a restoring REPAIR item (`plan.work.fix`).
- The held realignment decision stays WAITING with `awaiting-amendment:<AMEND>` and `plan.work.fix (waiting for its PLAN_ACCEPT)`, both unfenced and on a genuinely rebased final Y≠X.
- Mutant M1 (the carrier branch of `_amend_transformations` yields nothing) is killed.

## Non-blocking findings

- **N1: item settling is not on the shared pairing.**
  - What the code does: `items._settled` (`items.py:1251-1264`) still joins AMEND to result by `binding.task`, which is `None == None` for the carrier.
  - Why it holds today: it is correct only through the admission invariant that a carrier entry carries exactly one `TASK_RESULT` (`human_carrier.py:49-52`).
  - Why it matters: the draft names "item settling" as a consumer that must use the shared pairing or be shown agent-only. It is neither.
  - Coverage gap: item-chain decisions held by HUMAN after RECURRENCE (`items.py:1284-1290`, plan kept by `_held`) are admissible carrier targets, since `carrier_pair` accepts any HUMAN-held, READY COORDINATE with a plan. No test exercises an item-chain carrier.
  - Severity: no observable misbehaviour on an admissible ledger (reasoned-only).
  - Fix: route `_settled` through the same join (`admitted_carrier`), or record the invariant demonstration; add an item-chain test or narrow the scope.
- **N2: the stale E3 premise is still in the docstring.** `items.py:131-134` still says "a human's answer carries no TASK_RESULT". The behaviour is right; the 50927c8b and cc5edb7a checks flagged the text.
- **N3: R136 cannot apply to a carrier.**
  - The carrier branch in `condition_codes` is unreachable: `rejection_coordinations` are always PRINCIPAL-held when they have a plan, while a carrier needs a HUMAN holder with a plan.
  - The draft's "applicable R136" is therefore vacuous for SD-189.
  - Disclose this rather than claim it is tested.
- **N4: owed tests are missing from the four L8n modules.**
  - The S-1 restoration wait (probed and passing, above).
  - Loss conditions (`LEDGER_LOSS`); not probed.
  - "Still in force" revocation; compromise probed and passing.
  - Non-held or already-answered decision, unrelated plan change, duplicate or mismatched decision, and unbound non-human route; I did not search area A's files for these.
  - A plan change between fence and reapplication; not staged.
- **N5: a fenced AMEND does not keep the realignment waiting.** With the fence open and undecided, the realignment wait ends and a next held decision is READY, while the fence attention is also open.
  - This is identical for the agent principal (probe pair `test_probe_fenced_*`). It is pre-existing R142 behaviour, not L8n's.
  - Flag only: a human could re-answer while a fence ACCEPT also re-applies.
- **N6: one admission can be fenced at several positions.** The fence event is `min(fences[n])`, and one admission was observed fenced twice (`{11: (12, 13)}`). An approval signed after the first fence counts. That is consistent with the event being "n fenced"; noted only.

## What I ran

- The three L8n modules: 15 tests, OK.
- 13 probes in `area-b/test_areab_probes.py`: all OK.
- 8 mutants via `area-b/mutants_run.py` (M1-M7, plus M6b applied on top of M6): all killed except M6 alone. M6 is redundant with M6b's guard, and M6 plus M6b together is killed.

## What I did not examine

- Pairing identity and authentication internals (area A).
- Cold replay with a mutated pair beyond the existing test.
- Loss boundaries.
- Plan replacement between fence and recovery.
- Real item-chain held carriers (N1).
- The `test_gate_lift_l8k_l8n_activation` and L8l modules beyond the two carrier-related tests.

## Probe files

Rerun from `orchestrator/` with `PYTHONPATH=src`, after copying into `tests/ssds/`. The mutants script takes the orchestrator path.

- `/home/samjin/agent-skills/scientific-software-development-system/scratch-l8n-review-2026-11-15/area-b/test_areab_probes.py`
- `/home/samjin/agent-skills/scientific-software-development-system/scratch-l8n-review-2026-11-15/area-b/mutants_run.py`

## Required answers

- **Material findings:**
  - N1 and N4 are the material ones. N3 and N5 are disclosures.
  - There are no blockers. I launched no agents.
- **Realized results and gate evidence:**
  - I ran fixture-only signed tests, probes and mutants. This is review evidence, not gate evidence.
  - Null envelope: area B consumers and SD-204 recovery on the single-plan /3 fixture.
  - Not examined: the areas listed above.
- **Variants evaluated:**
  - 8 code mutants, each judged on whether a test fails.
  - Probe staging revisions:
    - the late-after-fence probe, revised three times for fixture staging (PublicationWaiting, NOT_SETTLED);
    - the fenced-realign probe, reframed once into a human-versus-agent observation after seeing the result;
    - the supersession probe, reframed from skip to assertion after observing `AUTH_SUPERSEDES`.
  - Selection criterion: the probe stages the intended scenario. No data reuse, no held-out data, and no delegated or resumed work.
