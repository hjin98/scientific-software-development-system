(Verbatim record, saved by the Claude subagent recording gate-lift plan revision 219: author report: SD-264 (F-7BII-R1-ORDINARY-DELTA) built. Candidate: `claude/f-7bii-r1` at `f9f0479a` above `53754860`. Author: Claude family (Anthropic; Opus 5.5 subagent). The body below, trailing blank lines aside, is unchanged from `scratch-l9-2026-11-20/round-218/CLAUDE-F-7BII-R1-REPAIR.md`, retained scratch that is not committed; its file names and relative links refer to that folder.)

## SERIOUS CHALLENGE / blockers
There is no SERIOUS CHALLENGE and no blocker. One reading the coordinator should confirm:

**Where the `/4` outcome comes from.** Manual §21.6 ("Derived index and operator-state boundary") does not say what happens to a mismatching entry. The 7b-ii replay owner (`unit_cutover.integration_effect`, called from `History._fold` on `/4`) does: an entry that differs from final Y gets `Undecidable`, with the message "integration identity/effect differs from final Y". The 7b-iii owner (`rollback.integration_effect`) gives the same outcome.
- I used that outcome, so the owner determined it and I did not choose among options.
- The only other candidate is Manual §5.7 `INTEGRITY_HALT`. I did not use it: §5.7 covers schema, entry-shape and syntactic violations, while this is a semantic comparison against a derived Y, which is the class the existing replay owner already handles.
- If the coordinator reads §21.6 as requiring `INTEGRITY_HALT`, that is a design question for the replay/trust owner, not a D4 change.

## Commit
`f9f0479a` on `claude/f-7bii-r1` in `/tmp/claude-1000/f7bii-r1`, based on `claude/round-218` `53754860`. Not pushed. Author `hjin98`, with the Co-Authored-By trailer.

## What changed and why
- **New owner `orchestrator/src/ssds/derivation/carrier_deltas.py`:**
  - `held_carrier` finds the carrier pending at k-1 that `integrates` names: X, its final Y, or a declared rebase. It uses the same resolution as the native owners.
  - `carrier_deltas(frame, base)` returns Y's `adopted_deltas` from `frames.integration_fields`, the I8 field owner Admission writes through. It returns `[]` when Y's frame does not exist or has no fields.
  - `mismatch` and `mismatches(history)` are the report-only diagnostic for `/1`-`/3`. It runs after the fold and never inside it, and it is memoised per History. Each report row gives position, system, integrates, carrier, reason, recorded deltas and expected deltas. If an input cannot be read, the row says "not comparable" instead of raising.
- **`/4` strict check, in `unit_cutover.integration_effect`:**
  - The carrier loop now uses `held_carrier`, with the same behaviour as before.
  - The early return for an ordinary carrier (no native effect, no crossing, no unit records) now first compares the recorded deltas with `carrier_deltas`. A difference raises `Undecidable("ordinary integration deltas differ from final Y ...")`.
  - A targetless held carrier with non-empty recorded deltas raises `Undecidable("... no integration target")`.
- **`DERIVATION_VERSION`** is now `ssds-derivation/16` (`history.py`), because derived values on `/4` change for mismatching entries. The three tests that pinned `/15` (`test_gate_lift_l7b.py`, `test_phase_g_7biii_replay.py`, `test_phase_g_7biv_replay.py`) now pin `/16`, and the 7biv one also refuses a `/15` checkpoint. The other builder may also bump the version, so the coordinator needs to reconcile.
- **Where the diagnostic is surfaced:**
  - The inspector view, `Renderer.inspector()` in `interface/render.py`, gets a `replay_mismatches` key listing rows up to the presented position. It appears only when there are rows, like the existing `rollbacks` key.
  - The replay-level report is `ssds.derivation.delta_mismatches(history)`, exported from `derivation/__init__.py`. No separate "replay report" artifact exists in the code, so this function is that report.
  - It is to be disclosed at L10. I did not write the L10 text; that is still owed.
- **Files kept clear:** I did not touch `derivation/judgment.py` or `workflow.py`.

## Tests (interpreter `/tmp/claude-1000/ssds-runtime-20261115/bin/python -B`, `PYTHONPATH=src`, one job at a time)
- **New module `tests/ssds/test_sd264_ordinary_deltas.py`:** 6 tests, OK in 56 s. Fixtures are signed scratch fixtures, with Codex's all-UNGOVERNED p/u-move geometry parametrised by system. The mismatching entry is made only by `append_diagnostic`, a host-signed append outside Admission, and is used only as a replay negative.
  - **`/1`, `/2`, `/3`, cold and warm:**
    - The control case reports nothing and adds no inspector key.
    - The forged case reports exactly one row, with the right position, system and carrier, recorded = the first carrier's deltas and expected = X2's own deltas, and the inspector shows that row.
    - Nothing derived changes. The derived projection is the complete S0 fold (the checkpoint body) plus S3 at the head (subjects, modes, obligation readiness and discharge). It is equal whether or not the report was computed first, and the recorded deltas still fold as before (u in s2, no undecided position).
    - On `/1`, a targetless carrier with deltas is reported and derives the same.
  - **`/4`, cold and warm:** the forged entry is `Undecidable` at k, the view at k-1 is unchanged, and the control case folds. A targetless carrier with forged deltas is `Undecidable`; one with no deltas is unchanged. The version is `/16` and a `/15` checkpoint is refused.
  - **Matching entries on all four systems:** a real composed-Admission integration with non-empty deltas folds (u in s2, no undecided position, no report), cold and warm.
- **Neighbouring modules:** all 27 `test_phase_g_7b*` modules plus `test_gate_lift_l7b`, `test_briefs`, `test_phase_e_review` and the new module. 413 tests OK (2 skipped, 13 expected failures, which are the existing gate-bound `expectedFailure` cells) in 3959 s. I did not run the full suite.
- **Mutants:** serial, each in its own `orchestrator/` copy, against the new module.
  - M0 (no-op) passes.
  - Killed:
    - M1, `/4` strict check off: killed by the `/4` forged case.
    - M2, strict targetless branch off: killed by the targetless test.
    - M3, report off: killed on `/1`, `/2`, `/3` and the targetless report test.
    - M4, the report writes into the fold's sigma: killed at the derived-projection equality assertion on all three old systems.
    - M5, the report drops `/3`: killed by the `/3` case.
    - M6, `carrier_deltas` always returns `[]`: killed on `/1`-`/3` by spurious report rows, and on `/4` because real Admission's own trial `Undecidable`s its genuine entry.
    - M7, the report flags every entry: killed by 7 failures.
  - M6 on `/4` also shows that Admission's trial entry passes through the strict check, and that a genuine `/4` entry matches.

## What I did not do
- **One-request and human-carrier integrations are not compared.** Their carrier is first submitted in the same entry, so nothing is held at k-1. They are skipped on purpose to avoid flagging genuine entries. An integration whose `integrates` resolves to no pending carrier also stays as it was on `/4` and is not reported on `/1`-`/3`.
- **Only the deltas are compared for ordinary `/4` entries.** The other identity fields (`admitted_commit`, `base_commit`, whether the enactment is already integrated) are not added; they stay compared only on the native paths.
- **RN2 and RN3 stay open:** RN2 is a targetless ordinary entry with no deltas, and RN3 is a native delta into a newly declared subject.
- **`rollback.integration_effect` keeps its own copy** of the carrier-resolution loop; I did not refactor it.
- **No real ledger:** I did not open `~/.ssds` or `PROTOCOL-RELEASE-STATE.yaml`, and I measured nothing on the real `/1` shadow ledger. The cost of the report there, in the inspector, is unmeasured.
- **No records written:** no L10 disclosure text, no plan entry and no qualification record.
- No network, no push, no agents launched.

## Answers
1. **Material findings:** the §21.6 outcome reading above (it has to be confirmed by the replay owner), and the coverage limits listed under "What I did not do". There are no scientific findings, and no tools or agents were launched.
2. **Realized results or gate evidence:** no. I produced, ran and reviewed no realized scientific results, and I prepared no gate evidence. The tests and mutants are engineering regression checks on synthetic signed scratch fixtures.
3. **More than one variant:** no analysis, pipeline or model variants were evaluated. The fixture histories (`/1`-`/4`, control, forged, targetless) and the 7 mutants are test cases, not candidates I selected among.
