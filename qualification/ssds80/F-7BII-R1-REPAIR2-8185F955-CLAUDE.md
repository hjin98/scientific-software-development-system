(Verbatim record, saved by the Claude subagent recording gate-lift plan revision 219: author repair of the check's B1 and B2. Candidate: `8185f955` above `f9f0479a`. Author: Claude family (Anthropic; Opus 5.5 subagent). The body below, trailing blank lines aside, is unchanged from `scratch-l9-2026-11-20/round-218/CLAUDE-F-7BII-R1-REPAIR-2.md`, retained scratch that is not committed; its file names and relative links refer to that folder.)

## SERIOUS CHALLENGE / blockers
There is no SERIOUS CHALLENGE and no blocker. Both check findings (B1, B2) are repaired; I did not have to stop for any class of integration.

**For the trust owner (R116), not decided here:** a recorded I8 field that differs from its carrier now has two outcomes.
- An R97 readback mismatch (a wrong `admitted_commit` or a forged `integrates`) is §5.7 corruption through `corrupt_through`, which raises a CRITICAL integrity obligation.
- A deltas mismatch on `/4` is `Undecidable` (7b-ii-R9, T21). It raises no integrity obligation and offers no human-gated recovery route, the same as the existing native path.

Whether a forged signed entry, which implies a compromised host key, should also raise an integrity finding is left with the trust owner.

## Commits
In `/tmp/claude-1000/f7bii-r1`, on `claude/f-7bii-r1`. Not pushed.
- `8185f955` (this repair), on top of `f9f0479a`, on base `53754860`.
- Author `hjin98`, with the Co-Authored-By trailer.
- The cache stays at `ssds-derivation/16`.

## What changed and why
**B1: carriers submitted in the same entry are now compared.** This covers the principal's one-request path (R120, R121) and a direct human's carrier (L8n), on `/4` strictly and on `/1`-`/3` as a report.
- `orchestrator/src/ssds/derivation/carrier_deltas.py`:
  - `pretrial(history, k)` rebuilds R120's pre-trial from derivation's own inputs. It takes the prefix's fold, resumed at k-1 from a checkpoint recomputed from that same fold (so only one entry is folded again), and appends entry k admitted records-only (`admitted_commit = base_commit`, `integrates` null, no deltas) with its records, refusals and objects kept.
  - For a human carrier, it also sets `trial_human_carrier` to the committed pair (`admitted_carrier`), as Admission's trial does.
  - X is then read from the entry's own submitting result, as R97's readback admits a submission "at or before n". Y's frame is the one Admission built through `integration_frame` on `self._one.pretrial`.
  - `same_entry_carrier` and `carrier_of` (held at k-1 first, then same entry) and `expected_deltas` give both the report and the strict check one owner. The report's reason marks same-entry rows "(carrier submitted in the same entry)".
- `orchestrator/src/ssds/derivation/unit_cutover.py`: after the existing native refusal ("native unit effect lacks a held producing carrier"), a same-entry carrier whose recorded deltas differ from its Y's raises `Undecidable("ordinary integration deltas differ from final Y ...: carrier submitted in the same entry")`.
- An entry that names no carrier either way is left as before. R97/R116 already class it as corrupt.

**B2:** tests only; the code was already correct here, as the checker's probes showed.

**N4:** the module docstring now says the strict check is gated on `ssds-rules/4` exactly, and that a later system needs its own decision.

**N7:** the `test_phase_g_7biv_replay.py` docstring now names `/16`.

## Tests and mutants
Interpreter `/tmp/claude-1000/ssds-runtime-20261115/bin/python -B`, `PYTHONPATH=src`, one job at a time, load checked first.

**`tests/ssds/test_sd264_ordinary_deltas.py`: 10 tests, OK.** Forged entries are made either by `append_diagnostic` or by mutating the entry at `Admission.commit`. Both are host-signed but not Admission's semantic output, and are used only as replay negatives.
- **One-request** (`L7F.Principal`, an AMEND adding `plan.work.two`, 4 genuine deltas; ported to `/4` the way `_WithPlan3` ports it to `/3`):
  - forged `[]` on `/1`: reported, with recorded () and expected the genuine 4; derived unchanged and as recorded; inspector row present;
  - forged on `/4`: `Undecidable` at k, cold and warm, with k-1 readable;
  - genuine control on both: folds, adds the unit, no report.
- **Human carrier** (`HumanCarrierFixture`, with a candidate that adds an item), on `/3` and `/4`: the same pattern (reported, `Undecidable`, genuine control).
- **Held merge branch** (`integrates = id(X')`, 3 deltas): forged `[]` reported on `/1` and `Undecidable` on `/4`; genuine control on both, cold and warm.
- The forged `/1` merge test reads C' from the spec's overlay tree, because `append_diagnostic` never writes C'.
- The earlier cases still pass: old systems report and derive the same, `/4` is strict, targetless carriers, the version bump, and real-Admission matching entries on `/1`-`/4`.

**Neighbouring modules: 657 tests OK** (2 skipped, 13 expected failures, which are the existing gate-bound `expectedFailure` cells) in 4788 s. The run covered all 27 `test_phase_g_7b*` modules, `test_gate_lift_l7b`, every module that renders the inspector (`test_briefs`, `test_gate_lift_l8i_integration`, `l8m_routes`, `l9d_judgments`, `l9d_pem_foreign`, `l9d_replay`, `test_interface`, `test_phase_e_review`, `test_phase_f_step10a`, `test_program`) and the new module. I did not run the full suite.

**Mutants:** serial, each in its own `orchestrator/` copy, against the new module. M0 (no-op) passes. Killed:
- M1, held strict check off;
- M2, strict targetless branch off;
- M3, report off;
- M4, the report writes into the fold;
- M5, the report drops `/3`;
- M6, `carrier_deltas` always returns `[]`;
- M7, the report flags every entry;
- **M8, the checker's "skip when recorded deltas are empty" on the held strict check:** killed by the `/4` dropped merge-branch case;
- M9, same-entry strict check off: killed on `/4` one-request and human carrier;
- M10, same-entry report off: killed on `/1` one-request and `/3` human carrier;
- M11, same-entry strict check skips empty recorded deltas: killed on `/4` one-request and human carrier;
- M12, the pretrial drops the entry's records.

**Survived: M13, the pretrial without the human pair.** Setting `trial_human_carrier` has no observable effect on the deltas in the tested geometry. I kept the line because it reproduces Admission's own pretrial; this is a fidelity line and no test discriminates it.

## What I did not do
- **No-carrier entries:** an entry naming no carrier is left to R97/R116.
- **Ordinary `/4` entries compare deltas only.** The identity fields stay with R97/R116 and the entry-shape rule.
- **RN2 and RN3 stay open:** RN2 is a targetless ordinary entry with no deltas; RN3 is a native delta into a newly declared subject.
- **`rollback.integration_effect`'s duplicate resolution loop** is unchanged.
- **Untested geometries:** merge branches on `/2` and `/3`, a same-entry merge branch, and rebases declared through frame records.
- **Cost is unmeasured:**
  - Each same-entry integration now pays one checkpoint serialisation of the k-1 fold, plus one resumed fold of a single entry.
  - On `/4` that cost lands in replay and in Admission's own trial; on `/1`-`/3` it lands in each inspector render.
- **Real ledger:** not touched or measured. On it, rows reading "not comparable" (unreadable old trees) or genuine entries flagged because Y derivation changed across builds could appear in the inspector, while derived state stays unchanged.
- **L10 disclosure text** (the diagnostic, N3, and the cost above): not written.
- No network, no push, no agents launched. I did not touch `judgment.py`, `workflow.py`, `~/.ssds` or `PROTOCOL-RELEASE-STATE.yaml`.

## Answers
1. **Material findings:**
   - B1 and B2 are repaired, with the evidence above.
   - M13 survives as a fidelity-only line.
   - The R116 two-outcome question is left for the trust owner.
   - The cost and real-ledger exposure above are unmeasured.
   - No scientific findings. I launched no tools or agents beyond the listed test runs.
2. **Realized results or gate evidence:** none. I produced, ran and reviewed no realized scientific results and prepared no gate evidence. The tests and mutants are engineering regression checks on synthetic signed scratch fixtures.
3. **More than one variant:** no analysis, pipeline or model variants were evaluated. The fixture histories (systems, genuine or forged, held, merge or same-entry) and the 14 mutants are test cases, not candidates I selected among.
