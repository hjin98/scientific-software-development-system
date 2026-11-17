# L8m build review: `fe273e90..8ff984a4` (same-family, Claude)

Governing SSDP 7.2.1. This is an independent same-family review of the build on `claude/l8m-build` (commits
`682ea8cf` and `8ff984a4`). Claude (Anthropic family, Opus 5.5) wrote this review. The build was authored in another
Claude session. I checked the build against the frozen detailing `workplans/active/SSDS-8.0-G2-L8M-DETAILING-DRAFT.md`
(revision 4, R181-R192), SD-210 to SD-218, and batch 8 (S-18 to S-23) of
`qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md`. I read the author's notes and `mutants.py` as claims to
check, not as findings. I edited nothing in the build checkout or the main repository. All probes ran in copies under
`/tmp/claude-1000/review-l8m/`.

## SERIOUS CHALLENGE

None. The accepted authority is coherent and realizable for this build. One small gap in the authority (N6 below) is
a note for its owner, not a Challenge.

## Verdict: NO-PASS

There are two blockers: B1 (conformance) and B2 (tests that R192 owes).

## Blockers

### B1. An answered notification that later leaves the derived set loses its answered state in Admission

- **Where:** `orchestrator/src/ssds/derivation/attention.py:467-492` (`classification`, `notifications`), together
  with `derivation/reports.py:310` (`withdrawn and not floor: continue`).
- **Earliest owner:** D4, this build (the attention owner's classification).
- **What the build does:** it enumerates answered notifications only from the notifications that the head's own
  derivation builds (`Reports._notice` records each one in `_notifications`). Some notifications are not built at the
  head even though they were answered:
  - a non-floor report that its raiser withdrew;
  - a report reclassified to `ROUTINE`;
  - an integrity floor whose finding has gone (the author's choice 6).
  None of these is in the classification. So any later HD naming one gets `OBLIGATION_NOT_DERIVED`.
- **What the authority says:**
  - R186 says the owner "enumerates answered notifications historically from their retained source events". It
    reserves `OBLIGATION_NOT_DERIVED` for three cases: a target that never existed, a condition no longer derived,
    and an *unanswered* notification that left the derived set.
  - S-19 (SD-210) says the author's exception "resolves the historical target even after a notification leaves the
    open list".
- **Probe (signed Admission, `/3`, `Ledger3`):** a MATERIAL `FINDING` raised, its attention `ACKNOWLEDGE`d (admitted),
  then a `WITHDRAWAL` by its raiser (admitted).
  - A second answer was refused `{OBLIGATION_NOT_DERIVED}`. R186 requires `{OBLIGATION_ANSWERED}`.
  - The author's correction (`MOOT`, `supersedes` naming the counted answer) was refused `{OBLIGATION_NOT_DERIVED}`.
    R186 and S-19 require it to be admitted.
  - The probe is `test_zz_review_probes.Withdrawn.test_answered_then_withdrawn`.
- **Why it is a blocker:** author choice 6 calls this a D4 choice inside the readings. It is not one. R186 states
  where the enumeration comes from and which cases get `OBLIGATION_NOT_DERIVED`. The build fails closed, but it
  refuses an admissible correction and returns the wrong code.
- **A possible repair:** for the HDs naming a target, check whether a historical state derived that notification.
  For example, a notification is answered if its id is the target of a counted HD and was built at that HD's
  position.

### B2. Tests R192 owes are missing or weaker than their rows, and four modelled mutants survive

R192 says answers are admitted through real signed Admission, and lists tests T1 to T12 as owed. Required checks that
were not executed block a PASS (AGENTS.md). The author disclosed some gaps: T7's held chain and `pem.stale_binding`,
T8's budget rise, T3's ended PEM attention as "answered", and T11's `REF_BASE` left to L8n. The gaps below are not
disclosed unless marked.

| Row | What is missing or weaker than the row asks |
|---|---|
| T1 | Signed-Admission cells exist only for the two report kinds (`Table.test_question_cells`, `test_notification_cells`). Escalation, the four floor kinds and the four condition kinds are covered only by `Table19`, a constant-equality check of `OUTCOMES`. No `X` cell of those kinds is shown to give `OBLIGATION_OUTCOME_INVALID` through Admission. |
| T4 | "A mixed control and new-kind request failing at schema, authentication, reference and legality in turn admits no HD; never-lost reports salvaged in each" is missing. `test_a_refused_member_refuses_every_human_decision` covers only a legality failure, with no control-family HD in the request. |
| T3 | There is no Admission test of a *foreign* supersession (another human, or the owner, which catalogue R8's generic check allows). The "non-counted" case at `test_gate_lift_l8m_admission.py:266` supersedes a `FINDING`, not a non-counted answer. My mutant `correction_ignores_actor` drops the actor test in `answer_codes` (`attention.py:528-529`), and it **survives** all three L8m modules. |
| T8 | "For each of the four: onset at a genesis boundary; absent before first appearance; end and return giving a new id with the old answer not counted; cold versus reused history." The tests cover no-judge (genesis, absent-before, cold/warm) and budget (end and return). F-e and the offer have none of these four cases. No-judge has no end-and-return case, and budget has no genesis or cold/warm case. "A long-lived condition computes its onset without re-entering it" is not asserted. My probe shows it holds (see "What I ran"). |
| T7 | Held item chain and `pem.stale_binding` (disclosed). |
| T2, T5 | Only `/1` is exercised. `/2` is never run, for the step-1 `{SCHEMA_RECORD}` case or for the golden. |
| T10 | The per-kind inspector outcomes and effects are checked only for `REPORT_QUESTION`. |
| R186 call path | The final one-request integration round's classification (`engine.py:1512`, `final.classification`) is untested. My mutant `final_round_no_classification` passes `None` there, and it **survives** all three L8m modules. |
| R184 | My mutant `withheld_ignored_in_authorized` drops `s.acts(c)` from `Attentions.authorized` (`attention.py:309`), so a correction that does not act would still supersede. It **survives**. My mutant `correction_any_counted_supersedes` accepts a `supersedes` naming several records for counting (`attention.py:312`). It also **survives**, though that matters only for injected states, because Admission refuses such a record. |

**Mutants owed by R192:** every named mutant is present except the "resumption set built from a kind list" production
mutant. My kind-list version (`kind_list_resumption`) is killed, so this is only a note on the runner.

## Notes (not blockers)

- **N1. A `/3` display reader changed for a control family.** `render.py:1132` and `_attention_line`
  (`render.py:877-883`) read `Attentions.materiality` for every `HUMAN_ATTENTION` on `/3`. A `pem.unavailable`
  attention has no `materiality` param, so its inspector `evidence_core.materiality` and its brief line become
  `CRITICAL`, where the baseline has `None`. R182 says the control families keep their existing readers on every
  system. This is `/3` only, and found by code reading, not run. Earliest owner: D4 build.
- **N2. The resume gate is a third every-system change, and an L9 trap.** `dispatcher/journal.py:78-91` applies
  `resumption_blockers` on every system. On `/1` a blocking `HUMAN_QUESTION`'s attention is named as a blocker
  (probe `test_zz_review_resume1`), but R30/R82 refuse every HD that could answer it. So on `/1` and on the real ledger
  a suspended task with a blocking report can never resume.
  - Today no production path calls `suspend` or `resume`.
  - The detailing's list of every-system changes names only two.
  - L9's Dispatcher work (SD-218) will hit this.
  - Earliest owner: D4 build (disclose it), then L9.
- **N3. A `/1` content_ref HD is visible to step 2's rebase-frame pre-pass.** `_rebase_frames`
  (`engine.py:1166`, `1703`) runs before the per-record loop and checks only `record_problems`. A `/1` HD carrying
  `content_ref` now passes `record_problems`, so if it also declared a `rebases` frame, its rebase would be judged and
  could enter `fixed` for sibling records. The HD itself is still refused `{SCHEMA_RECORD}`. This contradicts "no
  later step sees the record" in a corner I did not see reached by any fixture. Earliest owner: D4 build; a remedy is
  to apply `content_ref_problems` in that pre-pass too.
- **N4. Onset is exact, but its cost grows superlinearly with a cold cache.** With a no-judge condition held from
  early in the ledger, a cold head derivation took 0.03 s, 0.12 s and 0.40 s at positions 20, 60 and 120. Each trial
  or historical state has its own cache and starts cold. This is disclosed, and `/3` is fixture-only, but L9/L10 or
  F1 will need a cost qualification before any real `/3`-like ledger.
- **N5. Test and doc hygiene.**
  - `_intake_waits`' docstring (`workflow.py:484-485`) still says "deriving no attention" with no `/3` qualifier.
  - `Floors.test_reads_the_event_owner` is a source-text test. The behaviour is tested properly in
    `Consumers.test_unfloored_failures_reads_the_latched_event` and `Consumers1`.
  - `mutants-run1.txt` predates the current `mutants.py`: it has no `reset_budget` line. My rerun of the current file
    kills all 31, NOOP survives, and `reset_budget` is killed.
- **N6. A small authority gap (detailing owner).** T8's "a budget rise ends it" cannot happen on `/3`. The policy is
  pinned by the ruleset digest (`state.py:69-80, 476-478`), and no `RULESET_ADOPTION` enters or leaves `/3`. The
  author disclosed this. The row should say "not reachable on `/3`" rather than owe a test. It is not a Serious
  Challenge, because no behaviour depends on it.

## What I confirmed against the authority

- **R181:** `attention.active` is the one predicate. Admission reads it only through `attention_active`, and there is
  no Admission flag.
- **R182:** one owner holds the kinds, the table, `UNCHANGED`, `REMEDY` and the inspector text. The control families
  come from `control_target`. `Table19` matches S-19 as decided by SD-214.
- **R183:**
  - Notifications on `/3` have empty `params`, and materiality is kept in a side table.
  - Conditions use the targets `{waiting}`, `{offer,adverse,vetoes}` and `{intake}`, with `reason` and `onset` in
    `params`.
  - `LATE_PUBLICATION` keeps the control constructor.
  - No onset-bearing attention is in `base_obligations` or the binding index.
  - Onset scans only non-attention facts, and the step's existence is required.
  - Instrumented, `Attentions.conditions` ran only at the head (`n=15`); there was no re-entry at historical
    positions.
- **R184:** candidates use `State.acts`; `REVOKED`/`BLOCKED` and `cont` exclude; outcome and fields are filtered;
  authorized correction is read at position − 1; equal-position ties conflict and later answers get
  `OBLIGATION_ANSWERED`. The surviving mutants are listed under B2.
- **R185:**
  - The schema member is optional and closed.
  - The step-1 rule runs in the engine, given the `/3` activation.
  - `referenced_objects` reads `content_ref`.
  - On `/1` the refusal is exactly `{SCHEMA_RECORD}` with no request reasons.
- **R186:**
  - Legality classifies at the held head, once per request.
  - The classification is carried into the ordinary round, the salvage round and the final round. The final round is
    untested (B2).
  - The R30 branch runs only for control targets.
  - The duplicate check is widened.
  - `NOT_SETTLED` still comes first.
  - `REF_BASE` is reached only for control families.
  - Probe codes: a two-record `supersedes` gives `{AUTH_SUPERSEDES, OBLIGATION_ANSWERED}`; an `X` outcome on a
    correction gives `{OBLIGATION_OUTCOME_INVALID}`; two HDs naming the same unknown id are each refused
    `{OBLIGATION_NOT_DERIVED}`, with no duplicate code.
- **R187:**
  - On `/3`, notifications are suppressed by the counted answer.
  - There is no S-1 duplicate escalation attention on `/3`, and the duplicate remains on `/1`.
  - R92's wait is not derived on `/3`.
- **R188:** conditions are `READY`, then `WAITING` with the answer named. `FE_WAIT_ATTENTION` and
  `BUDGET_WAIT_ATTENTION` name the attention.
- **R189:**
  - The predicate composes `Reports.obligations`, the challenge obligations and the escalation attentions.
  - The journal gate refuses while any blocker remains.
  - My kind-list mutant is killed.
  - N2 is the exception.
- **R190:** inspector `answer_state` and the outcomes text are present on `/3`. The `/1` text is unchanged.
- **R191:** I reran the search over the build's `src/ssds` with both quote styles. It found no reader beyond R191's
  rows and the new owner, and no reader that infers an event's absence from the open set. `unfloored_failures` reads
  `_disagreement_events`.

## `/1` and `/2` unchanged

- The golden JSON reproduces exactly when I run `snapshot()` against the baseline source (`git archive fe273e90`):
  `baseline==golden True`.
- I also ran my own `/1` differential (`tests/ssds/zz_differential.py` in my copy), baseline source against build
  source, using `_l8m_golden._view`, over 10 scenarios the golden does not cover:
  - an objective-change floor, unanswered and with an injected `ACKNOWLEDGE`;
  - withdrawn and moved reports;
  - an injected equal-position tie;
  - late and fence, unanswered and answered;
  - a kept-fence escalation;
  - a recurrence escalation;
  - a disagreement floor, unanswered and with an injected `ACKNOWLEDGE`.
- The output is byte-identical except one difference, in the answered disagreement floor: `unfloored_failures` and
  the digest drop "failure counted, no floor event". That is R191's disclosed exception.
- `/2` was not exercised.

## What I ran

All runs used `/tmp/claude-1000/ssds-runtime-20261115/bin/python` from a copy of the build's `orchestrator/` with
`PYTHONPATH=src` and unittest.

- `tests.ssds.test_gate_lift_l8m_admission`: OK (40 s).
- `tests.ssds.test_gate_lift_l8m_derivation`: OK, 27 tests.
- `tests.ssds.test_gate_lift_l8m_routes`: OK (8 s).
- The golden checked against the baseline source: equal.
- The `/1` differential described above.
- My probes:
  - `test_zz_review_probes`: B1, and the correction and duplicate codes;
  - `test_zz_review_onset`: re-entry and cost, N4;
  - `test_zz_review_resume1`: the `/1` resume gate, N2.
- The author's `mutants.py`, rerun on a clean copy: all 31 killed, NOOP survived, "ALL AS EXPECTED".
- My 10 extra mutants (`/tmp/claude-1000/review-l8m/mut/run.py`):
  - killed: `kind_list_resumption`, `pem_family_derived_only`, `conflict_not_answered`,
    `condition_materiality_in_params`, `escalation_r92_kept_3`, plus `reset_budget`;
  - survived: `final_round_no_classification`, `correction_ignores_actor`, `correction_any_counted_supersedes`,
    `withheld_ignored_in_authorized`.
- Afterwards I checked that the build checkout is unchanged (HEAD `8ff984a4`, clean) and that the mutant copies were
  restored.
- I read but did not rerun the author's run logs (`build-l3-suites*.txt` all OK; `build-full-1.txt`, partial, all
  OK).

## What I did not examine

- **Suites:** the full SSDS, Core and protocol suites, and `run_models.py --seeds`. Another full-suite run was in
  progress, and its result was not available to me.
- **Signed Admission for the condition kinds:** I built no signed fixture for no-judge, F-e, budget or offer.
- **N3:** I did not probe it.
- **The L8k/L8n `/3` suites:** I did not rerun them myself, and relied on the author's logs.
- **History search:** I did not search history or PEM for recorded tensions. No D1/D2 authority was relied on.
- **Scope of the read:** the Manual and catalogue text beyond what the detailing and batch 8 quote, and the
  qualification records of earlier rounds.

## Required answers

- **"Report your material findings, including from any tools or agents you launched, or state that you have none."**
  - Software findings: B1 and B2 (blockers) and N1 to N6 (notes), as above.
  - No material scientific finding. No D1/D2 authority is involved.
  - I launched no agents. The tools were local test runs, probes and mutants, and their results are reported above.
- **"Did your work ... produce, run or review realized results or prepare gate evidence? If so, give your null
  envelope."**
  - I ran software tests, probes and mutants on synthetic fixture ledgers and reviewed their outcomes. Those are
    software verification results, not scientific realized results.
  - I prepared no human scientific gate evidence. This review is technical evidence for L8m's implementation Review.
  - Null envelope:
    - examined: the build diff, the three new modules, the golden's provenance, a 10-scenario `/1` differential, the
      author's and my mutants, and the R191 reader search;
    - not examined: the items under "What I did not examine".
- **"Did your work ... evaluate more than one analysis, pipeline, preprocessing, model or parameter variant ...?"**
  - Yes, but only as software mutants and probes, not as scientific variants.
  - Count and kind: 31 of the author's mutants rerun, plus 10 of my own source mutants (one is NOOP; `reset_budget`
    duplicates the author's), so 40 distinct mutants and 1 control. There was also one probe-script fix after its
    first run: I added the assessment steps so the disagreement floor derives, before comparing.
  - Selection criterion: whether named tests kill each mutant. Nothing was selected or tuned against held-out data.
  - Lineage: all in this session, with no delegation and no resumed work.
  - I did not count the author's build iterations, which their notes describe as test-and-repair.
