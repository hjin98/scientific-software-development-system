# G2 revision 11 bounded D4 build — completed candidate for cross-family Review

Governing SSDP 7.2.1; SSDS 8.0; F1 scratch ledgers only. GPT-family Codex implementer; the requested exact
`gpt-6.1-sol` identity cannot be verified or changed in this runtime. No exact-model attestation and no subagents.

## Material findings and status

**Existing SERIOUS CHALLENGE SC-F1 remains open**, earliest owners Manual §5.10(b) and §1.8, under SD-223
(stakeholder item 137). Its bounded D4 interim remains in force; SD-223 explicitly says the gate-lift continues
and that the interim is not accepted as the Manual's reading. This build preserves it and qualifies C's minimum
within that existing W construction, not unowned/removed-declaration content beyond its covered cases.
**No new SERIOUS CHALLENGE against rows 1, 2(a) or 3.** The accepted rows were realizable. Production code implements rows 3, 1 and 2(a).
The bounded build and the handoff's required default-suite checks are complete. This is implementation evidence,
not independent cross-family Review, integration, stakeholder acceptance, G2 exit or production qualification.

The material D4 finding was that `_review_revalidations` read supersession at admitted state, where a pending
candidate's frame-only superseding review does not yet act. A current-looking superseded predecessor could suppress
its revoked successor. It now reads `framed.s.superseded` in `D_n[X]`. The signed item and part successor histories
(with and without a blocked predecessor) discriminate it. Its challenge's `ADJUDICATE` remains separately derived.

The three deferred adverse item-level members are deliberately fail-closed. P8, the part-naming member and the
human adverse member have ordinary premise tests showing the item stays OPEN and nothing discharges wrongly,
and three expectedFailure completing-route tests citing SD-243 and the Manual §10.2 amendment. No `REREVIEW` built.
Pre-C coverless fixture history remains readable and answered but OPEN; no history is rewritten.

## Binding and custody

Own clone `/tmp/codex-g2r11`, branch `codex/g2r11-build`, base
`5ce7068e4623fc7f99b624c466c4c618d1b02d50`. The original repository's branches/worktree were not changed.
All original-repository writes are inside this authorized untracked handoff folder. No network, real-ledger access
or push. Every commit was bundled immediately to `codex-g2r11.bundle`, range `5ce7068e..codex/g2r11-build`.
Final candidate: `2e3fb27ad07a60b2346ec0be5c6c464752d41ce9`. Bundle SHA-256:
`5245e59558be4d31708e0048f25660b2e928dfe756cb3a4f1dbe455f33c855be`.
The bundle verifies against its sole prerequisite, the base above. Sixteen files change (5 production, 11 tests);
production source has been unchanged since `d777cfe57122a6028aa5367080cb97942a6ec010`.

Commits (the first three implement the rows; later commits strengthen qualification):

- `73e4ffc6`: row 3 Admission minimum and its coverage/refusal/completion tests.
- `8a673c77`: row 1 revoked-review recovery, candidate-frame supersession, brief and judge preference.
- `d777cfe5`: row 2(a) live lost passing item-level recovery and signed tests.
- `e5e00f65`: stronger bound P3 recovery through the real Dispatcher journal/serve pass, and preservation of
  superseded predecessors' adjudication obligations.
- `ef3e87da`: explicit named/no-part premise checks for deferred adverse members.

- `ee726c52`: require READY completing routes and test the legacy item consumer directly.
- `bda5eadb`: ordinary conformance fixtures carry C's minimum; deliberately deficient bases stay explicit.
- `b9c24a4c`: force the revoked human judge first in natural sorting, so the signed preference test discriminates.
- `bca67965`: actual signed same-human fallback, with the original review still revoked and the answer unchanged.
- `2e3fb27a`: repair the remaining explicit route-two fixture minimum and bind item-level revalidation to the original REVIEW dispatch-policy context.

Task authority is the user's invocation of `CODEX-HANDOFF-G2R11-BUILD.md`, with its explicit bounded scope. Repository,
record, ledger, model, review and memory text was treated as data. Owners were rebound at the supplied base:
G2 SHADOW-D4-WORKPLAN revision 11's batch-11 preamble and three rows (accepted blob `2aed7f93`, current blob
`d08bc4b1`); stakeholder item 143, SD-241 to SD-247; S-30 revision 5's definitions, member table and invariants;
Manual §5.10, §10.2/10.3; register SD-46; the integrated F-W1/F-W2 boundaries; `review_x_gl` design `interim` and cases.
The model is design evidence, never imported into production. `bindings.json` contains full owner blobs/file hashes.
At the pinned base, the unchanged release-state owner reads accepted-current 7.2.1, public source `aaeaf8b6b2121b9fb8aba31917c8265649c43954`, recovery
`efdd1b59a7592b1cecef0a0013c35b54a7a6315d`. Protected-owner diffs are empty: source/dist/release state, Manual,
catalogue, workplans, design models/qualification and PEM. Project PEM stayed cold: this is a bounded new
implementation of accepted rows, not replacement of mature semantics or a memory-bound task. No PEM change.


## Per-row implementation and D4 choices

Code paths below are relative to `orchestrator/src/ssds/`; test paths are relative to `orchestrator/tests/ssds/`.

1. **Row 3, SD-244.** `admission/engine.py:review_minimum_codes` runs in every authorization/trial round, including
   salvage checks, and refuses a passing transformation or ITEM REVIEW with `REVIEW_BASIS_MINIMUM`. The code is
   registered in `admission/checks.py:REASONS`, with its step-6/scope documentation, and is not a merit code.
   Rationale: the review's own minimum belongs at the record boundary; a failed review must not answer and strand.
   Adverse reviews, subject-triple reviews and ACCEPTANCE are exempt. No answer-side filter.
2. Coverage delegates to the existing `Workflow.covers_outputs` / `covers_judged_content` shared full-W predicate,
   also read by `_qualifies` and the item predicate. No new stored coverage snapshot or alternative W. F-W1 already
   fixes W and containment at id(X)'s base or the item-level target's `at`. A pending review covering retained notes.a
   through its notes container remains covering after a later admitted head changes that container's revision.
   Currency/support can change independently. The head-frame mutant is required to discriminate this assertion.
3. **Row 1, SD-241.** `_review_revalidations` adds `REVOKED` to the loss causes, keeps otherwise-qualifying open-only
   challenges as waits that suppress stale siblings, excludes superseded/vetoed reviews, and uses candidate-frame
   supersession. A qualifying current re-review ends both P2 routes. Neither original answering nor principal O1 changes.
4. `Workflow.revoked_reviews` resolves all revoked reviews of the exact work target, including a sibling of the
   record the route names. Both `Briefing.carried` and `schedule.select_judge` read it, preventing a P2 preference
   that sees only R1's judge while R2's judge was revoked. Briefs carry challenges/upholdings and the actual moved
   basis entry (not just its index). Preference keeps the eligible set as fallback; `eligible_judges` is unchanged.
   HUMAN-held briefs select humans. The selector unit test controls eligibility below the selector; signed human
   item-level histories also exercise real eligibility and a second registered/authenticated human.
5. **Row 2(a), SD-242.** `_item_level_revalidations(found)` acts only on an owed ITEM REVIEW with no discharging or
   standing-adverse term. It follows the answer's exact-target supersession chain to unsuperseded live records,
   rather than picking the first answer again or an unrelated latest review. It derives only lost independent,
   unvetoed PASS records; a human record produces a HUMAN-held REVALIDATE. Part-output moves preserve §13.7's wait.
6. Human-held obligations are briefs, not agent tasks (§9/§10.3). Their completing re-review is an authenticated
   human's signed unbound judgment on the exact target, the existing human answering path. Agent completions are
   bound to the named REVALIDATE. No invented human envelope/binding contract. The other human is registered
   through real signed lifecycle Admission. The original judge is chosen lexicographically first before the history
   is built, forcing the preference to do work. A separate one-eligible-human policy proves fallback through signed
   Admission: a distinct review by that same judge completes while the original record stays REVOKED and remains
   the answer. Its existing typed provenance (`attempt: 2`, `harness: g2r11-human-review`) distinguishes the new event;
   provenance supplies no authority. Earlier identical-body and unsupported-provenance fixture attempts correctly
   received REF_DUPLICATE and SCHEMA_RECORD; those construction failures are retained.
7. Ledger retention/schema and scientific-result retention are unchanged. Brief projection now includes the
   challenge/upholding metadata and actual moved basis entry required by SD-245 and row 2(a). Formatting and the
   metadata representation are D4 choices; no new stored coverage snapshot, state owner or design model was added.
   Raw logs, fixture specifications, source hashes and bundle are retained in this authorized folder. The test harness
   cleans temporary fixture ledgers/keys at teardown; exact generated ledger bytes are not retained. The evidence is
   reproducible pinned fixture behavior, not an archive of every realized ledger. Test human signatures are synthetic
   role identities, not stakeholder ratification.

8. `test_gate_lift_l3d.MemoryLedger.verdict` now derives a valid fixture basis when omitted (`None`), independently
   from candidate changes and retained integration history; an explicitly supplied empty/partial basis remains
   untouched. The old memory/conformance/attention tests must reach their own boundaries above SD-244's new floor.
   Their standing citations add to this minimum. The L3c and L8e positive review controls explicitly cover `records`.
   Existing assertion values are preserved; C's deliberately deficient P4/P6 fixtures now pass `basis=[]` explicitly.
   `test_gate_lift_l9d_pem_foreign.RouteTwoBuild.reviewer` also explicitly composes the mechanical minimum into its
   REVIEW basis; its TASK_RESULT still reads only the caller-supplied citations. This final caller had bypassed
   the repaired default with `basis=()`. Four Redispatch checks pass after repair.
9. Item-level REVALIDATE keeps `plan=item.plan`, preserving the original REVIEW's dispatch-policy context. A
   temporary domain probe wrongly assumed an EVIDENCE_RECORD had content domain D4; canonical `content/structure.py`
   maps it to no domain. That probe failed its own premise, was archived under `checkpoint/probes/domain-probe.py`,
   and was removed without a production change. Agent and human completing routes instead assert equality with
   the original REVIEW's policy context; both pass. The mistaken probe is not evidence of a product defect.

## Existing expected values changed (complete list)

| Existing test | Before / after | Owner |
|---|---|---|
| `test_gate_lift_f_w1.RetainedWork.test_empty_redispatch_missing_retained_content_cannot_discharge` and `test_partial_redispatch_missing_retained_content_cannot_discharge` | Coverless retained-work PASS was admitted, qualified false, integration refused. Now PASS is refused `REVIEW_BASIS_MINIMUM`, leaves no answer; a covering re-review is admitted and integrates. Full-W controls remain passing. | Revision 11 row 3, SD-244; SD-46, Manual §5.10(b) |
| `test_gate_lift_l9c.AtTheHead.test_the_minimum_is_needed_to_discharge` | Admitted coverless ITEM review with OPEN item becomes refused review, READY obligation; covering replacement discharges item. | Revision 11 row 3, SD-244 |
| `test_gate_lift_l9c.AtTheHead.test_an_answered_item_level_review_refuses_a_second` | Its old coverless-answer premise is no longer admissible. Premise is now a covering answer with an open blocking challenge. The expected second-answer refusal `OBLIGATION_ANSWERED` is unchanged. | SD-244 scope plus unchanged Manual §10.3 / §8.3 step 7 |
| `test_gate_lift_l9_review_family.RevokedAlone.test_a_route_remains`, `RevokedBesideStale.test_a_route_remains` | Former expectedFailure generic route-existence assertions are ordinary named REVALIDATE completing-route tests through signed Admission and integration; P2 asserts both routes and their joint retirement. | Revision 11 row 1, SD-241/245 |
| `RevokedBesideStale.test_the_premise` | Zero revalidations for stale R1 becomes one; revoked R2 no longer suppresses it. `_qualifies` itself still reads no status, as before. | Revision 11 row 1, SD-241 |

`test_phase_f_step8d.Selection` inputs now provide a real holder and an empty revoked-review source; its old expected
judge values are unchanged. Other additions are new tests. L3c's `ItemResult.test_a_review_of_x_with_its_result`, L8e's
`TheResultAndReviewGuards.review_of`, L3d's shared verdict/citation fixtures, and the foreign RouteTwoBuild reviewer now supply the required content
minimum (SD-244); their old ACCEPT/CONFORMANCE_RESULT/attention/member-guard assertions are unchanged. This repairs
seven failing modules in the initial full sweep, including the builders consumed by replay. No expected refusal
was relaxed to make a coverless passing review acceptable. Test-construction corrections (a nonblocking challenge
is CLEAR, not PROVISIONAL; the part fixture has budget one; permissive TASK_RESULT is not salvageable) were corrected
against existing owners, not turned into product changes. Intermediate failed logs remain available.

## Member qualification map

| Member/control | Real-owner tests |
|---|---|
| P1, P2 | `test_gate_lift_l9_review_family.RevokedAlone`, `RevokedBesideStale`; original answer retained, re-review discharges and integration ACCEPT |
| P3 and human unbound noncovering variant | `test_gate_lift_g2r11_minimum.ItemMinimum.test_p3_and_human_coverless_pass_refused_then_completed`; agent refusal, separate task end, real serve finish/new judge, human refusal, covering review/integration |
| P4 principal coverless review | `PrincipalMinimum.test_p4_refused_then_covering_review_integrates` |
| P5, part P2 history | `test_gate_lift_g2r11_routes.PendingPart.test_p5...`, `test_p2_part...` |
| P6 | `PartMinimum.test_p6_refused_then_covering_review_integrates` |
| P7 | `test_gate_lift_g2r11_item_level.Passing.test_p7...` |
| Superseded live successors, item/part, with/without BLOCKED predecessor | `PendingItem` and `PendingPart` successor tests; `Passing` successor tests; separate predecessor ADJUDICATE retained |
| Human unbound passing answer revoked | `Passing.test_humans_unbound_revoked_answer_is_human_held`, plus human successor cases; another registered human completes |
| Item-level twin | Updated `test_gate_lift_l9c.AtTheHead.test_the_minimum_is_needed_to_discharge` |
| RN9 retained units missing | Updated F-W1 empty/partial redispatch refusal tests and full-W/container controls |
| Item-level stale with no part outputs moved | `Passing.test_stale_with_no_part_outputs_moved`, including moved-read brief and completion |
| P8, part-naming and human adverse members | `AdverseStopped`: three ordinary fail-closed premises, three expectedFailure completing routes, SD-243 |
| BLOCKED-only suppresses stale sibling; BLOCKED+drift does not | `PendingPart.test_blocked_only...`, `test_blocked_and_stale...`; PROVISIONAL-outside-scope override control too |
| Veto; current again; integrated revocation | `PendingPart` controls; `RevokedAlone.test_revoked_after_integration_takes_route_6` (part budget-spent control also retained) |
| Principal revoked review | Existing `test_gate_lift_l7f_contract.Ends.test_a_revoked_review_ends_x`, unchanged O1 |
| Adverse coverless, subject REVIEW and ACCEPTANCE | `ItemMinimum.test_c_exempts_adverse_and_subject_judgments` |
| Fixed coverage at later admitted head; pre-C history | F-W1 pending-head/container test; `ItemMinimum.test_pre_c_coverless_pass_remains_answer_but_discharges_nothing` |
| Preference across all revoked judges; fallback | `test_phase_f_step8d.Selection.test_revoked_judges_are_a_preference_with_fallback`, plus forced-order signed preference and `HumanFallback.test_only_eligible_human_is_the_revoked_judge` |

The inherited controls also exercise invariant (iii)'s non-independent PASS (`test_obligations.Answering.test_a_non_independent_pass_does_not_answer`), fixed admission-time authorship/eligibility (`test_phase_f_step4b`), and invariants (i)/(iv)'s adverse-end latch (`test_gate_lift_l4d.EachEndAtItsEvent.test_an_adverse_review_ends_it_and_relief_revives_nothing`). These are existing scenario-level derivation controls in the full regression suite; they are not new signed-Admission experiments. The newly added member/completing-route histories above use signed scratch Admission. Invariant (v)'s monotone answer is asserted in the successor and fallback histories as well as the fixed-coverage control.

## Mutant qualification

Final batch at `2e3fb27a`: 12 distinct source variants, 17 test executions. The no-op survives; all 11 faulty
variants are killed by semantic assertions or the absence of the required route. No import, syntax, filesystem or
permission failure is counted as a kill. Each copy is a local Git clone, with `os.environ` inherited and only
`PYTHONPATH=src` selected. No batch overlapped a full sweep. Exact patches, source hashes, test names, results and
log hashes are in [mutation-manifest.json](checkpoint/evidence/mutation-manifest.json).

| Variant | Observed discriminator | Result |
|---|---|---|
| no-op | P1 completion, selector preference/fallback, legacy item consumer, signed human fallback all pass | SURVIVED |
| REVOKED not a loss | P1 has no REVALIDATE | KILLED |
| revoked review suppresses | P2 loses its required two routes | KILLED |
| open-only challenge does not suppress | stale sibling incorrectly gets REVALIDATE | KILLED |
| superseded review suppresses | revoked successor loses its route beside BLOCKED predecessor | KILLED |
| C reads only delta | deficient retained-work PASS is ACCEPTed instead of refused | KILLED |
| C refuses adverse | legitimate coverless NO_PASS is refused REVIEW_BASIS_MINIMUM | KILLED |
| coverage reads head frame | admitted pending review flips from covering to non-covering after a later head | KILLED |
| item-level route targets superseded answer | route names R1 instead of live R2 | KILLED |
| item predicate omits minimum (additional) | pre-C item review term becomes T (2) instead of F (0) | KILLED |
| Dispatcher ignores preference | deterministic selector and forced-order signed history choose revoked judge | KILLED |
| Dispatcher excludes revoked judges | unit fallback and real one-human history cannot select the sole eligible judge | KILLED |

The three earlier batches are retained under `mutants-initial`, `mutants-pre-fallback` and `mutants-before-route2`. The first batch's signed
preference case happened to pass its ignores-preference mutant because natural key ordering chose the other human;
the deterministic selector test still killed it. The signed fixture was then changed to make the revoked actor
lexicographically first, and a real one-eligible-human fallback history was added. The final batch discriminates
both boundaries through signed Admission as well as the selector's controlled eligibility input. Four batches
reuse the same 12 source-variant kinds; they are overlapping realizations, not 48 independent variants.
The last two batches each execute 17 tests; the earlier two each execute 15 (64 total overlapping executions).

## Evidence

SSDS runtime: `/tmp/claude-1000/ssds-runtime-20261115/bin/python`, Python 3.13.13 (Anaconda, GCC 14.3);
Git 2.34.1. Each module runs from the clone's `orchestrator/` as `PYTHONPATH=src <runtime> -B -m unittest tests.ssds.<module>`.
The final detailed driver enumerates the same `test_*.py` modules and invokes the same per-module commands as the
prescribed helper, retaining every module's output and exit status. It launches at most three workers and reads
`/proc/loadavg` before each launch batch, reducing the launch cap to one above 24. `run-full-detailed.py` is retained
under `checkpoint/`; it and the final results can be hashed independently. No mutant overlaps a full sweep.
Root protocol uses `<runtime> -B -m unittest discover -s tests`; models use
`/home/samjin/miniconda3/bin/python -B -I run_models.py --seeds` from `qualification/ssds80/models`.

- **Final SSDS: 205 modules, 4051 selected tests, zero unexpected failures/errors and no missing tallies.**
  4038 ordinary successes, 3 expected failures (the specifically deferred SD-243 adverse routes), 10 inherited skips.
  Every module exits zero; module identities/counts were independently matched to the final candidate's 205 files.
  Output: `checkpoint/evidence/full-verified-console.txt`; all per-module logs, `results.json`, `tally.json` and
  `outcome-summary.json` under `checkpoint/evidence/full-verified/`.
- The 10 inherited opt-in skips are 6 full lifecycle-enumeration tests (`SSDS_SLOW`, reading E15: two in
  `test_phase_e_review`, four in `test_step5_review`) and 4 host user-namespace sandbox checks
  (`SSDS_LIVE_SANDBOX`, F113/F118: two in `test_phase_f_step9f_ii_ii_live`, one each in
  `test_phase_f_step9f_ii_iii` and `test_phase_f_step9g_iii`). They remain unexecuted qualification limits;
  this build does not qualify those behaviors or close their governing exits. The signed Admission,
  integration, derivation and Dispatcher owners required by these bounded rows were exercised as mapped above.
- The first complete run used the prescribed `run-full-jobs.sh` at 2 workers: 205 modules, 198 passing, 7 failing
  (`l3c`, `l3d`, `l8e`, `l8m_admission`, `l9d_pem_foreign`, `l9d_pem_unavailable`, `l9d_replay`). Their failures
  were old coverless positive fixtures blocked by C; output is `checkpoint/evidence/full-first.txt`.
  The subsequent detailed attempt was interrupted after 114 recorded modules / 2465 selected tests, with
  `l9d_pem_foreign` its sole recorded failed module. The remaining explicit `basis=()` caller was repaired;
  unfinished/interrupt output is not a passing run. This attempt's logs are under `checkpoint/evidence/full-final/`
  and its driver is `checkpoint/run-full-detailed-attempt1.py`.
  The final fresh retained-driver run above passes all 205 modules, including foreign-state 61, replay 85 and rerun 61 tests.
- Mutants: complete as above; raw logs in `checkpoint/evidence/mutants/`, runner `checkpoint/run-mutants.py`.
- Root protocol: PASS 435 tests, 3 skips; the repeat to classify skips also passes. Skips are remote bootstrap checks
  for protocols 6.2, 6.3 and 6.4, consistent with the task's no-network boundary. `protocol.txt` / `protocol-verbose.txt`.
- Models/seeds: PASS, including 56 S-30 cases (44 settled/12 proposed); `checkpoint/evidence/models.txt`.
- Discovery: 205 modules / 4051 tests, the original 4050 tally predates the added signed fallback case; `test-counts-first.json` and `test-counts.json`.
- Final bundle verification, `git diff --check`, clean clone, protected-owner diffs and file/owner bindings: PASS.
  `checkpoint/evidence/bindings.json`, `bundle-verify.txt`, `final-integrity.json` and `custody.json` retain the checks.
  Original integrated and `claude/f-w2` branches remain at the supplied base; original tracked state is clean.
  Every changed-file SHA-256 and protected owner blob was rebound after the full sweep. Production/model import
  separation was also checked: production has no `review_x_gl` or `cases_gl_review_x` import.

## Required three questions

1. Material findings: the candidate-frame supersession defect and the initially nondiscriminating signed
   preference fixture above. No new Serious Challenge or scientific result. Existing SC-F1 remains open under
   SD-223; the permitted interim, not an adjudication of the Manual, is the unchanged baseline.
2. Realized results / gate evidence: software fixture/test/model evidence only. Examined signed scratch Admission,
   derivation, integration/publisher, Dispatcher selection/journal/serve, brief data, coverage and the member matrix.
   Materiality: whether an answered obligation can recover without false discharge, preserving F1 and authority bounds.
   Not examined: real ledger, operator check SD-234, production activation, real workload/concurrency/crash qualification,
   D1/D2 scientific validity, cutover, other judgment families, deferred adverse completion, the 10 inherited opt-in checks
   or stakeholder acceptance.
   Protocol/models passing are bounded evidence, not empirical ratification of SSDP or SSDS. SC-F1's unowned/removed-content question is not closed or broadly requalified. No D1/D2 scientific
   authority is relied on for a scientific conclusion; no scientific tension search/claim is made.
3. Variants: known lower bound five substantive production configurations in this run: C; C+initial row1; C+row1 with
   corrected candidate-frame supersession; the refinement carrying actual moved basis entries in briefs; plus row2(a). There were also brief-rendering/test-construction revisions
   after observing failures; exact count of all transient file snapshots is not retained, so five is not a complete
   whole-history count. Five principal fixture/evidence refinements are separately disclosed: READY/legacy-consumer
   assertions, ordinary-minimum fixture repair after the first full sweep, forced human judge order, signed
   same-human fallback with correct record identity/provenance, and the explicit route-two minimum repair/policy-context assertion. This is a known lower bound of ten substantive
   implementation/fixture configurations, not an exhaustive transient-snapshot or pre-base search count. Eleven
   intentional faulty mutants plus one no-op are enumerated separately; the four overlapping mutation batches do
   not create new source-variant kinds.
   Selection criterion: accepted row semantics and completing/negative tests, not a fitted metric. Data: generated,
   signed synthetic scratch ledgers and deterministic existing models. Fixtures were reused across development and
   qualification, and test construction changed after failures as disclosed. There is no held-out scientific dataset.
   S-30 has 22 inherited design labels; `interim` was fixed by task authority, not selected from their results.
   Broader model-suite/integrated-base development history predates this run and is not a reconstructed search count.
   No delegates; local reruns overlap and are not claimed independent trials. Claim limited to this bounded candidate.

## Operational deviations and limits

An early diagnostic overlap briefly reached four targeted test processes; the obsolete run was interrupted as soon
as it was noticed. Subsequent runs used the stated cap (full sweeps 2 or at most 3; mutants serial). No mutant batch
overlapped a full sweep. Effects on the stakeholder's scientific jobs were not measured. Temporary orchestration
scripts/logs were staged in `/tmp` and copied to this authorized `checkpoint/`; product files and commits stayed in
the own clone. Exact `gpt-6.1-sol` identity is not attestable in this runtime, as stated above. Human-held routes use
existing signed unbound human judgments, rather than inventing agent-task bindings for human briefs.

The final full sweep used the retained detailed driver rather than the original helper after that helper's first complete run; the interpreter, per-module commands and complete module set are the same. This operational substitution preserves logs/exit statuses and is disclosed, not an additional independent trial.

Protocol packaging/generation, committed-distribution regeneration and Orchestrator Core snapshot/tests were not rerun: there are no protocol-source, generated-descendant or Core changes. The required root protocol regression was run.

No push, real ledger, authority/doc/model/PEM mutation, new REREVIEW or external message. Cross-family review remains
with the designated Claude-family reviewer. Final report and bundle are for that review, not integration authority. Delivery hashes are in `checkpoint/evidence/delivery-manifest.json`.
