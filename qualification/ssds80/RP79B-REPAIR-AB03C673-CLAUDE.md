<!-- Verbatim record, saved by Claude for plan revision 238, from scratch-l9-2026-11-20/RP79B-REPAIR-CLAUDE.md (trailing whitespace stripped). -->
# F-RP79B repair (Claude-family D4 implementer)

Governing SSDP **7.2.1**. Role: D4 implementation (repair). Clone `/tmp/claude-1000/rp79b-repair`, branch
`claude/rp79b-repair`, base `b6464fc4`. No push, network, real ledger, accepted-authority text or
`PROTOCOL-RELEASE-STATE.yaml` change. All repository and report text was read as data. PEM kept cold (no trigger).

## Lead

- **No SERIOUS CHALLENGE.** The coordinator's decision (no-record native unit exit: merit, carrier ends) matches the
  checked 7b-iii detailing (R7 row; line 426; line 651 "STRUCT_MODE_MIXED (merit, X ends)"), t14, GL 7b-iii/B9-G11's
  "merit reading" (gate-lift plan), and the L9g detailing's RN2/RN3 row. No Manual/catalogue text found against it.
- **Probe: the `OBLIGATION_PREDICATE_UNMET` was derivative**, not an independent obligation. Source:
  `Legality.request_codes` (`admission/legality.py:150-158`), the claimed item's discharge predicate tried on the
  request trial. Admission had already suppressed the integration from that trial (`engine.py:1596-1601`,
  `change = None` on `STRUCT_MODE_MIXED`), so the predicate could never hold; `review_codes` and `pending_codes`
  returned nothing (instrumented probe). With a valid record the same X integrates, so the code was caused by the
  missing record alone.
- **Related, not changed (owner 7b-i, F-RP63B):** the same derivative mechanism applies to any `STRUCT_MODE_MIXED` that
  sets `change = None` (e.g. the subject-level "cutover source differs" frame finding, observed
  `{CONFORMANCE_FAILED, OPU, STRUCT_MODE_MIXED}`). Kept unchanged as instructed; the 7b-i owner question stands.

## Repair (`orchestrator/src/ssds/admission/engine.py`)

- `integration_codes` (~2830-2835): with `integration_merits` present, record `exit_codes & {REF_TARGET,
  STRUCT_MODE_MIXED}` (previously `REF_TARGET` only). `exit_codes` is `unit_rollback_codes`, whose
  `STRUCT_MODE_MIXED` is only the no-record mapping (`rollback.UnitApproval.code`).
- `Admission` (~1628): `target_refused` also on `STRUCT_MODE_MIXED` in `_integration_merits`, so this terminal
  carrier refusal skips the post-integration predicate trial, as `REF_TARGET` already does.

Unchanged: F35's `on_merits` and its `merit_reasons` arithmetic (STRUCT_ is already merit); the ineligible record
(`ENACTMENT_MISSING`, a native wait); subject-level and frame-finding `STRUCT_MODE_MIXED`; the one-request/held path
(no `integration_merits` there); `integration_due` (its accepted design already skips the predicate trial on the
no-record exit, so it reports due and Admission now refuses on merit; after the refusal it reports `pending`).
No new public code. No derivation change: **cache version stays `ssds-derivation/31`**.

## Tests

- `test_phase_g_7biii_unit::Window::test_t14_...`: exact reasons `("STRUCT_MODE_MIXED",)`, `on_merits` True,
  `integration_merits == {STRUCT_MODE_MIXED}`, `due().unmet` `()` before and `("pending",)` after, entry `integrates`
  names X (a merit REJECT names X, F35/R107; the old `integrates is None` pin was the non-merit outcome), X no longer
  pending, late record refused `ENACTMENT_FRAME ... no longer pending`, resubmission refused off the merits, nothing
  moves.
- `GateBound::positive` (A19): the first iteration is reviewed, due, refused on merit `("STRUCT_MODE_MIXED",)`,
  names X and ends it; the late record is refused and appends nothing; the item's new iteration carries the record and
  the A19 gate route integrates (all A19 assertions kept).
- `test_gate_lift_l9g_group7`: `ReplayFindings::test_rp_79b_...` `expectedFailure` removed, now a passing pin
  (merit, X ends, `integration_due` agreement, late record refused, no integration); `rp_79b` replay row pins exact
  reasons, `integrates == X`, X not pending.
- `test_gate_lift_l9g_round2::rp_79a_gated`: its early attempt precedes `REVIEW(X)`, so it carries the review's own,
  independent `OBLIGATION_PREDICATE_UNMET` (non-merit, F35-correct) and X stays pending; now pinned exactly with
  `due().unmet == ("review",)` and docstring.
- Ineligible-record contrast: existing T15 (loss, compromise) and RP-79c pins stay `ENACTMENT_MISSING`, non-merit,
  X pending, `integration_merits` empty; all pass unchanged.

## Commit and bundle

`ab03c673` on `claude/rp79b-repair` (base `b6464fc4`). Bundle `/tmp/claude-1000/claude-rp79b-repair.bundle`,
`git bundle verify` okay (ref `ab03c673aa8c7379665b82e328352a05d205c9bc`, requires `b6464fc4`).

## Results (verbatim summary lines)

- test_phase_g_7biii_unit (full, before the `integrates` pin fix): Ran 32 tests in 509.969s / FAILED (failures=1), the
  t14 `integrates is None` pin (corrected to `integrates == X`); then Window + GateBound: Ran 7 tests in 208.247s / OK
- test_gate_lift_l9g_round2: Ran 6 tests in 417.652s / OK
- test_phase_g_7biii_compatibility: Ran 1 test in 4.768s / OK
- test_phase_g_7biii_records: Ran 9 tests in 36.108s / OK
- test_phase_g_7biii_replay: Ran 6 tests in 55.595s / OK
- test_phase_g_7biii_subject: Ran 24 tests in 536.139s / OK
- test_a19_legacy_approvals: Ran 22 tests in 355.056s / OK
- test_a18_binding: Ran 5 tests in 96.527s / OK
- test_gate_lift_l9d_requests: Ran 13 tests in 22.261s / OK
- test_phase_g_7biv_unit: Ran 6 tests in 434.980s / OK
- test_phase_g_7biv_recovery: Ran 24 tests in 649.764s / OK
- test_phase_g_7biv_compatibility: Ran 3 tests in 32.027s / OK
- test_phase_g_7biv_fence: Ran 18 tests in 310.283s / OK
- test_phase_g_7biv_recutover: Ran 22 tests in 437.601s / OK
- test_phase_g_7biv_replay: Ran 5 tests in 115.995s / OK
- test_admission_requests: Ran 98 tests in 65.402s / OK
- test_gate_lift_l9g_group7: Ran 85 tests in 947.957s / OK (expected failures=2)

`git diff --check` clean. Not run: the full suite (coordinator's), and the other `STRUCT_MODE_MIXED` modules not
touching unit exits (`test_gate_lift_l8i_modes`, `test_gate_lift_l8k_unit_transition`, `test_phase_f_step4c`,
`test_phase_g_7a_frames`, `test_phase_g_7a_admission`, `test_phase_g_7bi_plan_cutover`, `test_phase_g_step6`,
`test_phase_g_7bii_geometry`), which the change cannot reach (only `unit_rollback_codes`' no-record code is
recorded), but which are unexecuted here. Remaining `expectedFailure` in group7: F-Q12-2B12 and F-RP63B.
