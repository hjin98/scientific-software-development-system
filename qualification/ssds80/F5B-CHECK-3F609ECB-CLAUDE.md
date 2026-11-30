<!-- Record, verbatim apart from stripped trailing whitespace: Claude cross-family check of 3f609ecb; source scratch-l9-2026-11-20/7b0-slice2/check-3f609ecb-claude.md. -->

# Cross-family check of `3f609ecb` (integration design revision 19, proposed: F5 case (b))

**No SERIOUS CHALLENGE.**

**Verdict: NO-PASS** (B1, B2).

Asserter: Claude (AI), Claude-family reviewer, Independent Review stance (software-design skill). Governing protocol:
SSDP 7.2.1. Candidate: commit `3f609ecb786245d95eba918036fc6450f084faa1` on `codex/f5b` in `/tmp/codex-f5b`, base
`9dbe0e2f`. Design blob `73901f1fa6df119844469a7228779575350df497` (I checked it with `git hash-object`). The repository,
the author's report, the handoff and the probe were read as data.

The construction is real, and I reproduced it. The two part-integration ends are the ones the accepted text gives. The
problem is the "no end at the partition" reading. Revision 19 calls it intended. But from the partition on, `X` can
never be integrated, and the derivation still treats it as live work: I showed that a `REVIEW(X)` stays `READY`. The
draft neither states this consequence nor gives it to the stakeholder as a decision.

I did not raise a SERIOUS CHALLENGE, for this reason. Accepted revision 18 says outright that "which end, if any, the
partition itself gives the whole item's candidate is not stated". So the accepted text leaves this question open; it
does not contradict itself. Revision 19 is the text that answers it, so the defect belongs to revision 19.

## Blockers

### B1. "No end at the partition" is called intended, but the window it leaves is not stated

**Locator.** Revision 19, I1 "The retained same-prose enactment member", case (b):
- step 3: "Integration of `X` is nevertheless not due: the whole item's composite discharge predicate needs its parts
  and item-level review (§13.7)";
- the "Intended reading, proposed for acceptance" bullet, with "no Serious Challenge is found";
- the banner and `CODEX-F5B.md`, which say "no new stakeholder question".

**What the owners give.**
- From the `PARTITION`'s admitted position on, the whole obligation's predicate is the composite
  (`ItemObligation.predicate` → `_composite_predicate`). The trial at Admission step 7 (`Legality.request_codes`)
  therefore refuses any whole-`X` integration while a part is open, with `OBLIGATION_PREDICATE_UNMET`.
- Once every part and the item-level review are discharged, the same claim meets `OBLIGATION_DISCHARGED` instead.
- `X`'s own integration cannot discharge any part.
- A later partition also leaves the item partitioned (catalogue §13.7).

So "not due" is permanent: no admissible integration of `X` exists after `p`. It is not a wait.

**Effect while `X` stays pending.** `Items.pending` stays non-None until a part's integration changes the work. It is
indefinite if no part ever does, for example a part that is `BLOCKED`, budget-spent or routed to `COORDINATE`. During
that time the derivation keeps doing work for `X`:
- Executed (my variant V1 below): with `X` unreviewed at the partition, `REVIEW(X)` stays derived and `READY` after the
  `PARTITION`. A passing review answering it is admitted, and `X`'s integration is still refused
  `OBLIGATION_PREDICATE_UNMET`.
- By code reading only, not executed: the same `pending` also drives
  - `REVALIDATE` of `X`'s result and of its review (`Workflow._result_revalidations`/`_review_revalidations`);
  - frame evidence routes (`_frame_evidence`);
  - the Dispatcher's check runs (`dispatcher/checks.py`).

**Authority this goes against.** Revision 19 calls this reading intended without addressing:
- I1's own statement of what its latched ends are for: "read before the Dispatcher submits, so that no candidate waits
  on an integration Admission must refuse (§10.3)";
- I1's end 9 rationale: "no `REVIEW(X)` or `REVALIDATE` about `X` is derived that no admissible answer can satisfy";
- catalogue §10.4: a `REVIEW(X)` is "derived only while what it judged can still be current".

The closest accepted analogue is catalogue §13.7's own example. A superseded part `b`'s in-flight request "is rejected
at step 7 (its bound obligation is no longer required)". There the superseded execution's candidate is dead. Revision
19's justification, that §13.7 keeps "the item, its plan acceptance and its scope" and §13.4 keeps the work key,
explains why no *content* end fires at `p`. It does not explain why a candidate that can never integrate should stay
pending. The author's own sentence, "pending does not imply integrable" (`CODEX-F5B.md`), names the gap without
disposing of it.

**Minimal repair** (a design-text repair; neither option is mine to choose):
1. Correct step 3. From `p` on, no integration of `X` is admissible, ever. It is not "not due".
2. State the window's consequences: `REVIEW(X)`, `REVALIDATE`, frame evidence and check runs stay derived and
   dispatchable until a part's integration ends `X`, possibly indefinitely.
3. Give the stakeholder a genuinely new question with two options:
   - **(A)** The partition ends the whole item's pending candidate at `p`. This is a new latch that keys no decision;
     the route stays `partitioned:…`. A design amendment follows, then its build, a test, a mutant and a model case.
     Under (A), the end-9/end-3 outcomes at `k` are not reached for `X`, and the §10 churn line narrows.
   - **(B)** Keep "no end" as revision 19 has it, with the window disclosed in §10 and at L10.
4. Until the answer, mark the case (b) reading as the as-built behaviour, not as "intended".

### B2. The repository test and model case owed for case (b) have no owner

**Locator.** Revision 19's "Evidence and limits" says the probe is "construction evidence, not repository regression or
gate acceptance". But:
- I1's "Tests" list still names only case (a): "(revision 18) the retained same-prose enactment member …, case (a)".
- The "Mutants" and "Models" bullets do not mention case (b).
- `orchestrator/tests/ssds/test_phase_g_judged_content_moved.py`'s docstring still says case (b) is "owed,
  unestablished".
- §11's revision-18 entry (near line 1965) still says "Case (b) … stays owed and unestablished". As history that line
  may stand, but nothing in revision 19 points from it to the new text.

**Authority.** I1's own pattern is that each end member gets a test "on `/4`, at real owners on signed scratch fixtures".
The AGENTS.md rule says required unexecuted checks are blocking and must be owned. The only evidence for case (b) is
untracked scratch.

**Minimal repair.**
- Add an I1 "Tests" bullet for case (b), owned by the build that follows acceptance. It covers:
  - the end or no-end at `p`, per B1's answer;
  - the refusal at `p`;
  - end 9 at a part's integration outside `Δ(X)`;
  - end 3 inside `Δ(X)`;
  - the route staying `partitioned:…`;
  - the racing refusal, cold and warm.
- Say whether the lifecycle model (`lifecycle_l4.py`) gains a partition event, or why it does not need one.
- Name the owner of both.

## Notes

- **N1.** The ends at a part's integration are the intended ones. Manual §5.10 (b) puts a part's integrated enactment
  in `X`'s work ("in any part, plan or partition"). §13.4 (last sentence) makes prose plus fixed fields the work key,
  and the citation is correct. SD-278 reads end 3 before end 9, and the inside-`Δ(X)` control records end 3 although
  the support check also fails. SD-268 (b) makes end 9 the next iteration, and SD-274's reach is not engaged here (no
  carve). The existing §10 "Same-key churn" disclosure already covers partitions. The label "judged content moved" is
  the content rule's, while the operational cause is the partition. Under option (A) of B1, `X` would already have
  ended at `p`.
- **N2.** "The route is now `partitioned:<decision>`": the built key is the `PARTITION` record's id (the probe asserts
  `"partitioned:" + answer["id"]`; `CODEX-F5B.md` writes `partitioned:<partition-id>`). "Decision" can be misread as
  the record-keyed decision obligation the partition answered. Name the record.
- **N3.** Revision 18's accepted points are unchanged. The diff touches only:
  - two front-matter fields (`proposed_revision`, `proposal_lifecycle`);
  - the banner;
  - the case (b) paragraph;
  - the "Closes" line.

  The precedence, the `CONTRACT` inheritance and the end-3 freeze text are untouched. The `status:` line still
  describes revision 18, which is right for a proposal. It should gain revision 19 only on acceptance.
- **N4.** The lifecycle line is adequate. Front matter: "proposed, not accepted; binds only after the cross-family check
  and the stakeholder's acceptance; no D4 authorization". The banner repeats it.
- **N5.** SD-260 is not engaged. It concerns a `PLAN` subject's mode-only cutover. A `PARTITION` leaves the plan,
  its acceptance and the item's scope unchanged (§13.7), and the construction changes no plan membership.
- **N6.** The step 1 citation "catalogue §13.7; `ItemObligation.out_of_scope`" for "no findings is out of scope" rests
  on reading E30 (the code's docstring). Catalogue §13.7 alone says only that an out-of-scope finding goes to the
  principal. Citing E30 would be more exact.
- **N7.** On fixture custody, the probe is legitimate:
  - It uses `test_phase_g_judged_content_one_structure.signed(NATIVE)` and `Members.carrier`, the same family as case
    (a).
  - Every transition goes through real `Admission` (`f.admit`, and `f.composed().admit` with a real `Publisher`),
    the fixture's existing `lifecycle_kinds={"MODE_TRANSITION"}` opt-in, and real derivation.
  - `f.o`/`f.task` re-pointing and `saved_carrier`/`restore_carrier` are fixture bookkeeping, exactly as case (a)'s
    `integrated_copy` does.
  - `_transformation_work` is read for diagnosis only.
  - The detached checkout of the candidate-builder repository at `Z`'s head only fixes the scratch input.
  - No predicate is patched, and no model boolean is fed.

## What I ran

| Run | Command (from `/tmp/codex-f5b/orchestrator`, `PYTHONPATH=src`, `-B`, `/tmp/claude-1000/ssds-runtime-20261115/bin/python`) | Result |
|---|---|---|
| R1 | author's `probe.py` (sha256 `1b780ef5…` = run-07/run-08's copy), copied to `$TMPDIR=/tmp/claude-1000/f5b-check`, mode `outside` | exit 0. Partition ACCEPT at 12, `X` no end, route `partitioned:<PARTITION id>`; whole-`X` integration REJECT at 13 `OBLIGATION_PREDICATE_UNMET`; part ACCEPT at 14, integration ACCEPT at 16; `X` `("9 judged content moved", 16, None)`; fixed `W`={s1}, head `W`={s1, design}, `own_unit_moved`=∅; cold and checkpoints 11, 12, 15, 16 agree; race REJECT at 17 `OBLIGATION_PREDICATE_UNMET`, `STALE_RETAINED` |
| R2 | same, mode `inside` | exit 0. Partition at 12, no end; REJECT at 13; part integration ACCEPT at 17; `X` `("3 own-unit move", 17, None)`; routes partitioned / other part dispatch / this part discharged; cold and warm agree; race REJECT at 18 with the same two codes |
| V1 | my own variant `/tmp/claude-1000/f5b-check/variant/unreviewed.py`: the same construction, with `X` accepted but **not reviewed** before the `PARTITION` | exit 0. Before: `REVIEW(X)` READY. After the `PARTITION` (ACCEPT at 11): `X` pending, no end, route `partitioned:…`, **`REVIEW(X)` still READY**, `integration_due` unmet `("review", "predicate")`; a passing review is admitted; `X` still pending; whole-`X` integration REJECT `OBLIGATION_PREDICATE_UNMET` |
| — | `git -C /tmp/codex-f5b diff --check 9dbe0e2f..HEAD` | exit 0, no output |
| — | `sha256sum -c` on `f5b-probe/SHA256SUMS`; `git status` of the clone; `find ~/.ssds -newer <stamp>`; `find f5b-probe -newer <stamp>` | all OK; clone clean at `3f609ecb`; `~/.ssds` and the probe folder untouched |

R1 and R2 match the report's positions, codes and ends. Identities differ per run, as the report predicts. `cat
/proc/loadavg` came before each run (8.09, 9.16, 10.50 one-minute), and the runs were sequential. There was no network
use, no commit and no edit to the clone or the probe folder. This record is the only file I wrote outside `$TMPDIR`.

**Read:**
- Manual §5.10 (a)–(e), §13.4, §13.7;
- catalogue §10.3, §10.4, §13.7;
- I1 in full, including the ends, precedence, freeze, build, tests, models and the F5 member;
- §10's churn lines and §11's revision-18 entry;
- stakeholder record SD-260, SD-268, SD-274, SD-278;
- code: `derivation/items.py` (`pending`, `candidate_end`, `predicate`, `_composite_predicate`, `route`,
  `_composite_route`, `out_of_scope`), `admission/legality.py` (`request_codes`), and the `pending` readers in
  `derivation/workflow.py`, `frames.py` and `dispatcher/checks.py`;
- the fixtures `_cutover_fixture.py`, `test_gate_lift_l7e.py`/`l7d.py` (`submit`, `composed`, `integrating_request`),
  `test_admission_requests.py` (`signed`, `request`, `admit`, `bind`);
- case (a) in `test_phase_g_judged_content_moved.py`.

## What I did not examine

- Beyond `REVIEW(X)`, I did not execute the window's other consequences (`REVALIDATE`, frame evidence, check runs);
  they are code reading only.
- Not exercised: a part that never integrates (`BLOCKED`, budget-spent), re-partitions, full part completion with the
  item-level review, and a freeze across the partition.
- I did not examine `ssds-rules/1`–`/3`, slice 2a's result-slot enforcement (absent from this source), the repository
  test suite, the models, production scale or concurrency, or live agents.
- I did not search for recorded tensions beyond the stakeholder record, the design and the two documents named.

## Required answers

- **(a) Material findings.**
  - B1: from a `PARTITION` on, the whole item's pending `X` can never integrate, yet stays pending with `REVIEW(X)`
    READY (executed). The draft calls this intended without stating it and asks no question.
  - B2: no owner for the case (b) repository test and model case.
  - N1–N7 above.

  I launched no agents.
- **(b) Realized results or gate evidence.** Yes. I re-ran and reviewed synthetic software-state trajectories (fixture
  ledgers) that serve as evidence for a proposed D3 decision, which is not a gate.

  *Null envelope.* Examined:
  - admission outcomes and codes at every step;
  - the ends at `p` and `k`;
  - fixed and recomputed `W`;
  - the own-unit move;
  - routes;
  - cold and warm agreement;
  - `REVIEW(X)` readiness after the partition (V1);
  - fixture custody against case (a).

  Unexamined: the areas in "What I did not examine". Materiality basis: whatever could change whether case (b) arises,
  which end each head gives, or whether the draft's reading is complete enough to accept. No scientific (D1/D2) result
  is involved.
- **(c) Variants.** Three executions:
  - two replications of the author's unchanged script, its two pre-announced parameter cases `outside` and `inside`;
  - one variant of my own, V1, written before running it to test a falsification hypothesis from reading the owners
    (whether `REVIEW(X)` stays dispatchable after the partition).

  None was chosen after seeing results, and none was fixed and re-run. All data are synthetic fixture records; there is
  no held-out data. Lineage: the author's `probe.py` at sha256 `1b780ef5…` and the clone's signed test fixtures.
  `CODEX-F5B.md` reports the author's eight earlier runs. I do not include those in my count, and they do not overlap
  with mine.
