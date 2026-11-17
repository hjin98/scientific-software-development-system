# L8m build recheck: `8ff984a4..635acbdf` (same-family, Claude)

Governing SSDP 7.2.1. This is a bounded same-family recheck of the repair commit `635acbdf` on `claude/l8m-build`,
against my review of `8ff984a4` (`L8M-BUILD-REVIEW-8FF984A4-CLAUDE.md`). Claude (Anthropic family, Opus 5.5) wrote
it. The authority is the same as before: the frozen detailing R181-R192, SD-210 to SD-218, and batch 8 (S-18 to
S-23). Repository text, the author's notes and the mutant logs are data. I edited nothing in the build checkout
(HEAD `635acbdf`, clean). All probes and mutants ran in copies under `/tmp/claude-1000/recheck/`.

## SERIOUS CHALLENGE

None.

## Verdict: PASS

Both blockers are closed: B1 by the code change, and B2 by new tests together with honest disclosures. The notes I
asked to be repaired (N1, N2, N3, N5) are repaired. The delta adds no defect that blocks. Three new notes follow.

## Earlier findings: status

### B1: closed

**The repair.** `derivation/attention.py:481-503` (`classification`, `historical_notification`, `notification_map`).
For each target that admitted HDs name, and that is not derived now and not a control family, the owner builds the
notification in the state just before the first HD naming it (that HD's position − 1). The target counts as answered
when it is a notification kind and its counted answer stands at the head. This matches R186's "historically from
their retained source events".

**Probes, all through signed Admission on `/3` unless marked:**

| Case | Second answer | Author's correction |
|---|---|---|
| Answered, then withdrawn by its raiser (my B1 probe, rerun) | `{OBLIGATION_ANSWERED}` | admitted, with no reasons |
| Answered, then its report superseded by the raiser's new report (the old attention leaves the derived set) | `{OBLIGATION_ANSWERED}` | admitted |
| Answered, corrected, then withdrawn | — | correcting the current answer is admitted; correcting the stale first answer gives `{AUTH_SUPERSEDES, OBLIGATION_ANSWERED}` |
| Derivation-level (real `Legality` and `_record_codes`): answered, then withdrawn | `{OBLIGATION_ANSWERED}` | the correction yields no codes |

Two cases stay refused as R186 requires:
- An *unanswered* withdrawn notification is still `{OBLIGATION_NOT_DERIVED}`.
- An ended condition is still `OBLIGATION_NOT_DERIVED`, because `notification_map` holds notifications only. The
  existing `BudgetEpisodes` test passes.

Coverage of the other variants:
- **Reclassified to `ROUTINE`:** covered by the author's derivation test `AnsweredHistorically`.
- **An integrity floor whose finding has gone:** I did not probe it, and no test covers it. It takes the same
  generic historical path, so I expect it to behave the same.
- **A conflicted notification:** see N7.

### B2: closed or honestly disclosed

**New tests:**
- **T1, signed Admission:** `SignedCells` for the escalation and no-eligible-judge cells, including `MOOT` refused
  and a second answer giving `OBLIGATION_ANSWERED` on a `WAITING` condition.
- **T1, real step-3 and step-7 owners on hand-built chains:** `KindCells` for the disagreement and plan-amendment
  floors, F-e, a spent budget and the offer.
- **T4:** `PEMDecision3.test_a_mixed_request_failing_at_each_step_admits_no_human_decision` is signed. It covers a
  control-family `ACCEPT`, a nine-kind answer and a never-lost report, failing in turn at schema, reference,
  legality and authentication. No HD is admitted, and the report is salvaged wherever the request authenticates.
- **T3, signed:** `ForeignSupersession`, with a second human key: another human's supersession, a fresh answer by
  another human, and a supersession of an answer that no longer counts.
- **T8:** `Onsets`, per kind, including the no-re-entry assertion.
- **T2 and T5 on `/2`:** `Content2`, plus a `/2` golden. I regenerated both goldens from the baseline source
  (`git archive fe273e90`), and both are equal.
- **T10:** `OutcomesText`, per kind.
- **R186's third caller:** `FinalRound`, a signed L8n human-carrier integration that carries an `ANSWER`.

**Still not covered, and disclosed** in the updated `L8M-BUILD-NOTES.md`:
- the integrity and delegate floor cells, which are checked only through the table, for want of a fixture;
- T7's held chain and `pem.stale_binding`;
- T8's genesis case for F-e, the offer and the budget, which cannot hold at genesis;
- the budget rise, which cannot happen on `/3`;
- the "ended" PEM attention, exercised as an answered one;
- SD-204 `REF_BASE`, left to L8n's suites.

I accept these disclosures as honest and bounded. The integrity and delegate floors share the notification code path
that the report and escalation cells exercise.

**The mutants.** I reran my own versions of the earlier survivors against the three L8m modules at `635acbdf`. All
are now killed by assertion failures:
- `final_round_no_classification`, `correction_ignores_actor`, `withheld_ignored_in_authorized` and
  `correction_any_counted_supersedes`;
- `kind_list_resumption`;
- `control_reads_the_owner`, the author's mutant, also killed (by a `KeyError`; see N8);
- NOOP survived.

The author's claim that `withheld_ignored_in_authorized` is equivalent for counting is correct: `State.supersessions`
lists only acting records (`state.py:582-591`). `NonactingCorrection` tests the owner's method directly.

### Notes from the earlier review

- **N1, repaired.** `render.py:879`, `1076-1078` and `1133-1137` read the owner only for the nine kinds. A
  control-family attention keeps its baseline readers on `/3`, which
  `PEMDecision3.test_a_control_familys_inspector_reading_is_kept` asserts.
- **N2, repaired.** `dispatcher/journal.py:78-93` applies the gate only when `attention_active(workflow.s)` holds. R189
  needs the gate where those decisions can be answered, and R181 scopes the widened semantics to `/3`, so the gate
  stays where R189 needs it.
  - `ResumeGate` (`/3`) still refuses, then resumes.
  - `ResumeGate1` (`/1`) resumes as at the baseline, even though the predicate names the attention.
  - My `/1` probe confirms that the predicate still names a blocker on `/1`, which the journal now ignores.
  - Every-system changes are again exactly the two the detailing names.
- **N3, repaired.** `engine.py:1703-1705`: the rebase-frame pre-pass skips a record that `content_ref_problems`
  refuses, given the held head's `/3` activation.
- **N4: unchanged, and now disclosed as an owed cost qualification.**
- **N5, repaired.** The `_intake_waits` docstring is qualified by system (`workflow.py:482-488`), and the source-text
  test is gone.
- **N6: unchanged.** It is a note to the detailing's owner, and is disclosed.

## The delta itself

- **`engine.py:1782-1784`.** With no classification, `authorize` is called exactly as at the baseline, with five
  positional arguments. Note that `classification` is still `None` on `/1` and `/2`. The three test-double suites
  pass again: `test_phase_f_step4b` (55 tests), `test_phase_f_step4c` (74) and `test_phase_f_step4e` (28). So does
  `test_phase_f_step8c` (13).
- **The new tests are real.** Those that say "signed" go through signed `Admission` requests, with `sshsig` bindings
  and a second human key for T3. Those that do not are marked derivation-only or as using the "real step-3/step-7
  owners".
- **`/1` is unchanged.** My 10-scenario `/1` differential gives the same output at `635acbdf` as at `8ff984a4`, which
  was byte-identical to the baseline apart from R191's disclosed exception.

## New notes (not blockers)

- **N7. A conflicted notification that later leaves the derived set gets `OBLIGATION_NOT_DERIVED`.**
  - Where: `attention.py:485`. The historical enumeration requires `counted is not None`, so a conflict does not
    count as answered.
  - Probe: an injected equal-position tie (derivation-level). While the notification is derived, a later answer gets
    `{OBLIGATION_ANSWERED}`. After the report is withdrawn, it gets `{OBLIGATION_NOT_DERIVED}`.
  - Authority: R186's table treats a conflicted attention as answered.
  - Consequence: ties can only be injected, since Admission never admits one, and the request is refused either
    way. Only the code differs.
  - Earliest owner: D4 build. An optional fix is to use `.answered`.
- **N8. Two kills in the author's runner are not clean.**
  - The author's `correction_ignores_actor` in `mutants.py:122` removes a continuation line and leaves a trailing
    backslash, so it is "killed" by a `SyntaxError`, which is not a valid kill. My syntactically valid version is
    killed by `ForeignSupersession`'s assertion, so the reading is covered, but `mutants.py` should be fixed before
    its log is cited.
  - `control_reads_the_owner` is killed by a `KeyError`, from `OUTCOMES[CONTROL]` in `view`, rather than by the
    materiality assertion. That is a real crash of the mutant, so acceptable.
- **N9. Admission now pays one historical derivation per answered notification that is not derived now.**
  - Where: `attention.py:481-503`. The classification builds, for each such HD target, a full historical workflow at
    that HD's position − 1, on every `/3` request.
  - This is exact, and it sits within the cost qualification that N4 already owes, but it adds to it.
  - Earliest owner: D4, at the cost qualification for L9, L10 and F1.

## What I ran

Python `/tmp/claude-1000/ssds-runtime-20261115/bin/python`, run from a copy of `orchestrator/` at `635acbdf` with
`PYTHONPATH=src`.

- The L8m modules: `test_gate_lift_l8m_admission` 41 OK, `test_gate_lift_l8m_derivation` 41 OK,
  `test_gate_lift_l8m_routes` 36 OK.
- The Phase F suites: `test_phase_f_step4b`, `4c`, `4e` and `8c`, all OK.
- My earlier probes: `test_zz_review_probes` (B1 is now ANSWERED, and the correction is admitted) and
  `test_zz_review_resume1`.
- New B1 variant probes in `test_zz_recheck_b1`: 5 tests, results above.
- Both goldens regenerated against the baseline source: equal.
- The `/1` differential: unchanged.
- Mutants, on a fresh copy, all killed, NOOP surviving, and the copy restored afterwards:
  - mine: `kind_list_resumption`, `final_round_no_classification`, `correction_ignores_actor`,
    `correction_any_counted_supersedes` and `withheld_ignored_in_authorized`;
  - the author's `control_reads_the_owner`.
- I read the author's `mutants-run-635acbdf.txt` as a claim, and checked it against my own run.

## What I did not examine

- **Suites:** the full orchestrator, Core and protocol suites, and `run_models.py --seeds`. A run at `635acbdf` is in
  progress elsewhere, and I have not seen its result.
- **Mutant reruns:** I did not rerun the author's whole mutant set at `635acbdf`; I relied on their log plus my
  targeted reruns.
- **Variants not probed:**
  - the integrity floor whose finding has gone;
  - the signed reclassification variant (the author's derivation test covers reclassification).
- **Rerun suites:** I did not rerun the L8k and L8n `/3` suites.
- **Unchanged items:** I did not re-inspect what did not change since `8ff984a4`, beyond the delta's call sites.
- **History search:** I did not search history or PEM for tensions. No D1/D2 authority was relied on.

## Required answers

- **"Report your material findings, including from any tools or agents you launched, or state that you have none."**
  - B1 and B2 are closed. N1, N2, N3 and N5 are repaired.
  - New notes N7 to N9, none of them blockers.
  - No scientific finding.
  - I launched no agents.
- **"Did your work ... produce, run or review realized results or prepare gate evidence? If so, give your null
  envelope."**
  - Only software test, probe and mutant results on synthetic fixture ledgers. These are not scientific realized
    results, and I prepared no human scientific gate evidence.
  - Examined: the `8ff984a4..635acbdf` delta, the new tests, the B1 variants, the goldens' provenance, the `/1`
    differential and the targeted mutants.
  - Not examined: the items under "What I did not examine".
- **"Did your work ... evaluate more than one analysis, pipeline, preprocessing, model or parameter variant ...?"**
  - Yes, but only as software mutants, not as scientific variants.
  - Count: 7 distinct mutants (6 of mine, 1 of the author's) plus NOOP, in this recheck. Five of mine repeat
    mutants from my earlier review of `8ff984a4`, rerun against new code. Together with that review, the distinct
    mutants total 40 of my own and the author's, plus the author's 3 new ones, of which I reran 1.
  - Selection criterion: whether named tests kill each mutant. No data was held out and nothing was tuned.
  - Lineage: this session, with no delegation. It continues my earlier review in the same session.
