(Verbatim record, saved by the Claude subagent recording gate-lift plan revision 221: author report: 7b-i-R13 check follow-ups N1 and N4. Candidate: `03b8ee1e` above `3a7cbb33`. Author: Claude family (Anthropic; Opus 5.5 subagent). The body below, trailing blank lines aside, is unchanged from `scratch-l9-2026-11-20/round-220/CLAUDE-BUILD-7BI-R13-FOLLOWUP.md`, retained scratch that is not committed; its file names and relative links refer to that folder.)

## 7b-i-R13 check follow-ups (N1, N4)

Both are done in one commit, `03b8ee1e` (author hjin98, Claude trailer), on `claude/7b-i-r13` in `/tmp/claude-1000/7bi-r13`, on top of `3a7cbb33`. Nothing is pushed. The working tree is clean, `git diff --check` is clean, and there are no edits beyond these.

**Test result:** the plan-cutover module plus plan_pending ran `34 tests in 128.9s`, `OK`.

**Mutant result:** each mutant ran in its own `orchestrator/` copy, no-op first, against `test_phase_g_7bi_plan_cutover.EarlierSystems`.

| Mutant | Result |
|---|---|
| k0 no-op | OK |
| k1 (`/4` key dropped from the absent-list rule) | FAILED, 3 failures: the `/1`, `/2` and `/3` subtests of `test_t37_n10_absent_plan_acceptors_still_qualify_on_earlier_systems`. Killed. |

### N1: holder wording
- `orchestrator/src/ssds/derivation/workflow.py`, `_plan_cutover_accept` docstring, now reads: "Holder: batch 14 S-40's proposed default, `HUMAN` unless the list names a non-human class, else `REVIEWER`; SD-273 names no holder class, and the default is pending G2 revision 13's checks."
- That docstring was the only source comment or test docstring that tied the holder default to SD-273.
- I added the same proposed-default wording as a docstring on `test_t42_agent_class_named_gives_a_reviewer_holder`.
- I left the module docstring of `test_phase_g_7bi_plan_cutover.py` as it is. It says the rows S-39 to S-41 were "accepted with SD-273", which is SD-273's own text about the rows, not about the holder.

### N4: rule applies on `/4` only
- New test `test_t37_n10_absent_plan_acceptors_still_qualify_on_earlier_systems`, in `orchestrator/tests/ssds/test_phase_g_7bi_plan_cutover.py`.
- It builds a real signed fixture with no `[domains.plan] acceptors` key on each of `/1`, `/2`, `/3` and `/4`, and checks `Support.qualified` directly on a plan-domain ACCEPTANCE record.
  - It qualifies on `/1`-`/3` (frozen, SD-229).
  - It does not qualify on `/4` (F1b closed there only).
- New fixture class `EarlierNoAcceptors` in `orchestrator/tests/ssds/_plan_cutover_fixture.py`.

### Required answers
1. **Material findings:** none beyond those already reported for the main build.
2. **Realized results:** none scientific. This work produced software test and mutant evidence on synthetic signed fixtures only.
3. **More than one variant:** no. k0/k1 are falsification probes, not alternative implementations.
