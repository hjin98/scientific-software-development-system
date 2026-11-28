(Verbatim record, saved by the Claude subagent recording gate-lift plan revision 219: independent same-family check of the SD-264 build. Candidate: `f9f0479a` NO-PASS (B1, B2). Author: Claude family (Anthropic; Opus 5.5 subagent). The body below, trailing blank lines aside, is unchanged from `scratch-l9-2026-11-20/round-218/check-f-7bii-r1-claude.md`, retained scratch that is not committed; its file names and relative links refer to that folder.)

Independent check of the SD-264 repair (F-7BII-R1-ORDINARY-DELTA), `claude/f-7bii-r1` at `f9f0479a` above `53754860`. Governing SSDP 7.2.1, `software-design` independent implementation Review. Read-only clone at `/tmp/claude-1000/chk-f7bii-r1`. No commits, no push, no network, `~/.ssds` untouched, one test job at a time, no full suite.

## SERIOUS CHALLENGE
None. The authority (SD-264, 7b-ii-R9, Manual §5.7 and §21.6) is coherent enough to review against. The gaps below are about how much of SD-264 is delivered, not about the authority being wrong.

## Blockers

**B1. SD-264 is implemented only for carriers held at k-1. Integrations whose carrier is submitted in the same entry are neither compared strictly on `/4` nor reported on `/1`-`/3`.** Owner: the D4 replay owner (`unit_cutover.integration_effect` and `carrier_deltas`). If the scope is to be narrowed instead, the coordinator takes that to the stakeholder as an SD-264 scope decision.
- **What SD-264 says.** Record item 145: "a host-signed integration entry whose membership changes differ from its carrier's". It is not limited to held carriers.
- **Why the excluded class matters.** It is the principal's one-request path (R120/R121; SD-179 "chose the one-request path"), plus human-carrier integrations. Admission builds that frame from `self._one.pretrial` (`admission/engine.py` around line 930). This is a production integration route, not a corner case.
- **Executed on `/1`.** I used the real composed Admission on an L7f one-request AMEND that adds `plan.work.two` (4 genuine deltas), and forged `adopted_deltas = []` at commit time. Result:
  - The entry folds and `plan.work.two` is absent from the structure.
  - `undecided` is None and `delta_mismatches` is `()`.
  - The unforged control records 4 deltas and also reports nothing.
- **`/4`, by code reading (not executed).** `held_carrier` reads `transformation_of(State(k-1), X)`, which is None because X's TASK_RESULT is in entry k. So `integration_effect` falls through to `if native_effect: raise` and returns. A forger on `/4` gets past the strict check just by putting the carrier's submitting result in the forged entry. For native effects the same case is already refused ("lacks a held producing carrier").
- **The author's reason is unsupported.** The report says these entries are skipped "to avoid flagging genuine entries", but nothing shows that comparing them would flag genuine ones. R97's readback (`History._readback_through`) already reconstructs a same-entry X to check `admitted_commit`, so the comparison is not obviously infeasible.
- **Why this blocks.** It leaves `/4`'s strict comparison bypassable on a main route, so I do not accept it as a reasonable bounded scope without an owner decision.

**B2. The new tests do not discriminate the strict check's main wrong concretizations.** Owner: the D4 tests in this candidate.
- **Surviving mutant.** In `unit_cutover.py` line 255 I changed the condition to `if admission["adopted_deltas"] and admission["adopted_deltas"] != carrier_deltas(...)`, so the check is skipped when the recorded list is empty. It survives `tests.ssds.test_sd264_ordinary_deltas` (6/6 OK; no-op copy also OK).
- **What it would let through.** Under the mutant, a `/4` merge-branch entry that drops its membership change (recorded `[]` against Y's 3) folds with no `Undecidable`. My probe kills it.
- **What the module never exercises.** The "dropped delta" direction, and ordinary merge-branch or rebased-Y resolution (`integrates = id(X')`). Its forged case always records the first carrier's non-empty deltas against the original X.
- **Behaviour is correct; qualification is not.** My probes show the code behaves correctly in both places. The fix is cheap: add a forged merge-branch `[]` case on `/1` (reported) and `/4` (`Undecidable`), and a genuine merge-branch control.

## Notes

**N1. The `/4` outcome comes from an owner, not from the author's choice.**
- 7b-ii-R9 (`workplans/active/SSDS-8.0-G2-7B-II-DETAILING-DRAFT.md` line 480): "A manufactured semantic violation makes replay `Undecidable` at k, leaving earlier prefix queries available; schema corruption uses its existing integrity halt."
- T21 (line 585) cites §21.6: "undecidable at offending position ... corruption schema halt distinguished".
- Manual §5.7 `INTEGRITY_HALT` covers "the closed schema, the entry-shape rule or a kind's syntactic constraints", which this mismatch is not.
- The code agrees: the native path in the same function already gives `Undecidable` for "integration identity/effect differs from final Y", and SD-264 points at the §21.6 replay owner. So the author's reading is the owner's.
- Caveat for the trust owner, not blocking: R116's `History.corrupt_through` classes an R97 readback mismatch (`admitted_commit` not the spec's `C_n`, or a forged `integrates`) as §5.7 corruption, which raises a CRITICAL integrity obligation. So two outcomes already exist for "a recorded I8 field differs from its carrier".
- `Undecidable` raises no integrity obligation and offers no human-gated recovery route, although a forged signed entry implies the host key was compromised (Manual line 1516: compromised-key entries give `FORK`/`INTEGRITY_HALT`). Whether such a forgery should also raise an integrity finding is a question for the trust owner. It is the same as on the existing native path.

**N2. "Nothing derived changes" on `/1`-`/3`: adequate.**
- The compared projection is the checkpoint body plus S3 at the head (four units' subject and mode, obligation readiness and discharge). It does not cover briefs, integrity findings, other inspector keys or intermediate historical views.
- Structurally, the report runs after the fold and is never called by it. It writes only `history.__dict__["_delta_mismatches"]`.
- It warms memos that are bounded by position and kept out of checkpoint bodies (`_submitted`, the readback fold, frames). `icommit_spec` is pure and in memory.
- I found no path from the report into the fold, the caches or the checkpoints. The remaining gap is only that the projection test is not exhaustive.

**N3. Readability and drift on the real ledger are unmeasured.** The report turns any exception into a row reading "not comparable: ..." under `replay_mismatches`. On the real `/1` shadow, unreadable old trees, or Y derivation that has changed across builds (as the recheck warned), would show genuine entries in the inspector. What is derived stays unchanged. The L10 disclosure should cover this. The cost per inspector render is also unmeasured.

**N4. Docstring residue in `carrier_deltas.py`.** It says "every other supported system compares strictly", but the strict check is gated on `ruleset["system"] == CUTOVER_RULESET`. A future system after `/4` would get neither the strict check nor the report. True today, but residue for later.

**N5. The other bounded scopes are reasonable.**
- Comparing only the deltas on ordinary `/4` entries is fine: `admitted_commit` is covered on every system by R97/R116, `base_commit` by the entry-shape rule, and SD-264 is about membership changes.
- RN2 (a targetless entry with no deltas) is not a delta mismatch.
- RN3 is a native case and a separate finding.

**N6. Refactor equivalence.** `held_carrier` returns the first match, as the old loop did (every branch returned). The behaviour is equivalent, and the existing 7b replay suites exercise it (author's run).

**N7. Cache version and pins.**
- The bump from `/15` to `/16` is justified: `/4` derived values change for mismatching entries, and a `/15` checkpoint could hold a forged fold.
- The three pins are updated, and 7biv now refuses `/15`.
- Residue: the `test_phase_g_7biv_replay.py` line 7 docstring still ends at `/15`. Pre-existing: `test_phase_g_7biii_compatibility` lists versions only up to `/14`.

**N8. Genuine entries are never flagged, as far as executed.** Admission's own trial passes the strict check.
- The author's test covers the unmoved branch on `/1`-`/4`, and M6 shows the trial goes through the check.
- My probe ran a genuine ordinary merge-branch integration (3 deltas, `integrates = id(X')`) through the real composed Admission on `/1` and `/4`. It was ACCEPTed (so the trial passes), folded cold and warm, and produced no report row and no inspector key.
- `/2` and `/3` merge branches were not run.

**N9.** The L10 disclosure text is still owed, as the author says.

## Executed evidence
Interpreter `/tmp/claude-1000/ssds-runtime-20261115/bin/python -B`, `PYTHONPATH=src`, run from the clone's `orchestrator/`, serially. Load average was checked before each run (0.25 to 1.5). Probe scripts are in `/tmp/claude-1000/-home-samjin-agent-skills-scientific-software-development-system/b40e5782-cd76-4a02-a1d4-96922b498644/scratchpad/probe/`.
- `tests.ssds.test_sd264_ordinary_deltas`: 6 tests OK, 57.6 s.
- `probe_one_request.py` (L7f `Principal` with `add_item`, `/1`): control and forged both run. The forged entry (recorded 0, Admission's 4) folds with no report. This is the evidence for B1.
- `probe_merge.py`: genuine merge-branch integration on `/1` and `/4`, cold and warm. ACCEPT, no undecided, no mismatch, u in s2.
- `probe_merge_forged.py`: forged merge-branch `[]` deltas. On `/1` there is one row ("differs from the carrier's final Y", expected 3). On `/4`, `Undecidable` at position 9 ("ordinary integration deltas differ from final Y").
- Mutants, each in its own `orchestrator/` copy, run serially:
  - no-op: OK.
  - `recorded-empty-skip` against the new module: survived (6/6 OK).
  - `recorded-empty-skip` against `probe_merge_forged`: killed (`/4` undecided None).
  - The mutant copies were then removed.

## Not examined
- A forged one-request entry on `/4`, executed (code reading only).
- Human-carrier integrations, executed.
- Merge branches on `/2` and `/3`.
- Rebases declared through frame records.
- The 27 neighbouring 7b modules and the full suite. I relied on the author's report of 413 OK and did not rerun them.
- The real ledger and the report's cost there.
- Completeness of the projection over briefs and findings.
- `rollback.integration_effect`'s duplicate resolution loop.
- L10 text.
- The rest of plan 7b-ii beyond R9/T21.

## Verdict
**NO-PASS** (B1, B2).

## Required answers
1. **Material findings.** B1: the strict check and the report miss integrations whose carrier is in the same entry (one-request and human-carrier); executed on `/1`, read from code on `/4`. B2: the delivered tests miss the dropped-delta direction and merge-branch resolution (a mutant survived). Notes N1 (the outcome is owner-determined, with the R116 caveat), N3 (rows on the real ledger) and N4 (residue). These come from my own probes and mutant; I launched no agents.
2. **Realized results or gate evidence.** No scientific results and no gate evidence. I produced and ran synthetic engineering review evidence: real-owner signed scratch fixtures, forged host-signed entries used only as replay negatives, and one no-op/mutant pair. Null envelope: no scientific data, observable, uncertainty estimate, real-ledger result or stakeholder decision. Examined: the 9-file diff, the R9/T21 owner text, §5.7, §21.6, SD-264 and its findings, Admission's I8 write path, and the listed probes.
3. **More than one variant.** No candidates were selected among. Diagnostic variants:
   - three probe scripts (one-request control and forged on `/1`; genuine merge on `/1` and `/4` cold and warm; forged merge on `/1` and `/4`);
   - one no-op plus one mutant, each run once against the new module, with the mutant also run once against the forged-merge probe.

   The selection criterion was to discriminate the wrong concretizations of SD-264 most likely to matter. Data are synthetic repository fixtures. Their lineage is this candidate's clone only.
