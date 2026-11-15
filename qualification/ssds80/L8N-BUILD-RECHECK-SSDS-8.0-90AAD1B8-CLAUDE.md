# L8n cross-family recheck of the pre-freeze repair `90aad1b8`

SSDP 7.2.1. The GPT family (Codex, `gpt-6.1-sol`) is the author. The reviewer is Claude (Opus 5.5), the lead, with no subagents. The recheck ran on 2026-11-15.

**Candidate:** `90aad1b824d50f179214e2ef9fdd9d3e6af4434c`, on the local branch `refs/heads/codex/l8n-repair`, one commit on top of `7f7d8259`. It is not pushed. The scope is the repair of findings F1–F3, the minor findings and Q1 from `L8N-BUILD-REVIEW-SSDS-8.0-7F7D8259-CLAUDE.md`.

This record is AI-asserted review evidence. It is not stakeholder acceptance and it does not freeze the L8n detailing.

## Verdict: PASS

There is no SERIOUS CHALLENGE and no blocker.

## Checked against the code

- **F1.** `items.ItemObligation._settled` (`items.py:1255-1260`) now reads `carrier_for_record` for an AMEND and settles on the paired transformation. Its agent fallback requires `task is not None`, so two absent bindings no longer join. A signed human-held item-chain control covers it, and reverting the file to `7f7d8259` makes that control fail.
- **F2.** The three Reports reads use `carrier_for_record`, which reads the trial pair:
  - the human-recovery lineage (`reports.py:1157`);
  - `_admission_plan_uncached` (`reports.py:1244`);
  - `_amend_transformations` (`reports.py:1321`).

  The control observes both the records-only trial and the final trial during signed Admission. Each of the three reversions is caught individually.
- **F3.** Codex added 34 controls in `test_gate_lift_l8n_pairing.py` and `test_gate_lift_l8n_consumers.py`.
  - They cover every surface the review listed as owed, plus the four that had no probe: a retained prior request, `LEDGER_LOSS`, a plan replaced between fence and reapplication, and a human-held item chain.
  - Each of the 21 harmful source mutants in `qualification/ssds80/l8n-repair/run_mutants.py` targets one control and is caught. A comment-only no-op survives.
- **Q1, SD-209.** Register item 131 transcribes the stakeholder's verbatim reply, "Keep it fail-closed", and states the decision. The draft states it too.
  - The control refuses the second carrier.
  - Then a separate registered human re-accepts the plan.
  - Then the second carrier integrates, and both distinct pairs replay cold.
  - The mutant `Q1_lapsed_acceptance` is caught.
- **Minor findings.**
  - The stale docstring is fixed.
  - The draft states that R136's carrier branch is unreachable.
  - N3–N6 are deferred with reasons and L9 revisit triggers. I accept these as author dispositions. Each one fails closed, and none changes a decision.

## What I ran

All of these ran in my own clone of `90aad1b8`.

- the six L8n and shared-activation modules: 65 tests OK (`lead-repair-modules.log`);
- Codex's mutant runner: 22 of 22 harmful mutants killed, the no-op survived (`lead-repair-mutants.log`);
- the full SSDS suite and Core (`lead-repair-full.log`, `lead-repair-core.log`); results are in the next section;
- `git diff --check`: clean.

## Results of the full suites

- **Full SSDS:** 3,435 tests across 180 modules, OK. This matches Codex's count.
- **Core:** 395 tests across 13 modules, OK.

## Not examined

- the four L9 deferrals beyond their reasons;
- performance;
- any real ledger.

The inherited opt-in skips (`SSDS_SLOW`, `SSDS_LIVE_SANDBOX`) are not newly qualified.

## Scientific-check answers

- **Material findings:** none beyond the above.
- **Realized results:** none. This was fixture-only software review, not gate evidence. The null envelope is the scope above.
- **Variants:** no scientific variants. I reran Codex's single mutant set once and did not vary it.

## Committed copies (2026-11-15)

The stakeholder approved integration ("Yes, integrate"). These records are committed in `qualification/ssds80/` on top of `90aad1b8`, and local `codex/l8-next` is fast-forwarded to that commit. Nothing is pushed.

| Scratch file | Committed as |
|---|---|
| `L8N-BUILD-REVIEW-SSDS-8.0-7F7D8259-CLAUDE.md` | same name |
| `AREA-A-PAIRING.md` | `L8N-BUILD-REVIEW-AREA-A-SSDS-8.0-7F7D8259-CLAUDE.md` |
| `AREA-B-CONSUMERS.md` | `L8N-BUILD-REVIEW-AREA-B-SSDS-8.0-7F7D8259-CLAUDE.md` |
| `CODEX-REPAIR-L8N.md` | `L8N-BUILD-REPAIR-SSDS-8.0-90AAD1B8-CODEX.md` |
| this record | same name |

The reports cite scratch file names and `/tmp` paths. Those were working locations and are not committed. The reviewer probes are ported as the committed controls in `test_gate_lift_l8n_pairing.py` and `test_gate_lift_l8n_consumers.py`. The logs, probe files and handoff stay in scratch.
