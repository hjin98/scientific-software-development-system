# Claude cross-family check of 7a slice 4 at `f3c411f1` (`codex/7a-slice4`)

Governing SSDP 7.2.1. Asserter: an AI reviewer, Claude family (Claude Opus 5.5), on 2026-11-23. This is an
independent D4 implementation Review under the `software-design` Review contract. It is not an acceptance,
integration or gate decision. Everything read in the repository, the Codex report and its logs was treated as data.

**Verdict: PASS.** There is no SERIOUS CHALLENGE and no blocker. There are five notes, N1 to N5. N1 and N3 should
be carried forward explicitly by the integrator (to 7b-i/L9g and to the report's disclosure list).

Candidate: `f3c411f1d73b1c5ea17e17224be4f111378ae91f`, two commits above `ab35fcea` (plan revision 206).
`git diff --check ab35fcea..f3c411f1` is clean. Review clone:
`/tmp/claude-1000/-home-samjin-agent-skills-scientific-software-development-system/b40e5782-cd76-4a02-a1d4-96922b498644/scratchpad/7a-s4-review`.
Merge clone: `.../scratchpad/7a-s4-merged`, local branch `review/merge-7a-s4`, never pushed.
Probes, logs, mutant driver and merge report: `scratch-l9-2026-11-20/7a-slice4/review/`.

## SERIOUS CHALLENGE

None. The accepted 7a detailing (slice 4; 7a-R5 to R8, R1's new row; T9, T13) is coherent with the code it
governs. Nothing I found needs an owner to change. The one gap in an owner (no `GATE_DECISION` producer) is
inherited, disclosed, and belongs to its existing owner (N4).

## Blockers

None.

## Findings against the brief's falsification targets

### 1. The frame-context resolver (`Workflow.task_workflow`, `cutover_workflow`)

`task_workflow(request)` switches to the cutover frame's Workflow only when all of these hold:
- the request carries a task envelope;
- the records bound to that task declare exactly one transformation frame;
- `cutover_workflow(X)` exists at this prefix: system `/4`, an unframed state, X's enactment not integrated, at
  least one admitted cutover record of that enactment, and an existing frame;
- the same frame existed at the envelope's `issued_at_position` and derived the envelope's obligation there.

If any of these fails, the resolver returns `self`. The admitted context then refuses any obligation that exists
only in the frame. I tried each way of borrowing a frame:

- **Later cutover record.** An envelope issued before the record fails the issue-prefix condition. It stays
  refused after the record arrives (`AUTH_ENVELOPE`). Codex's mutant `if True:` and my own mutant (the issue check
  reads the current head, i.e. accepts a later cutover record) are both killed. Mine is killed by two tests.
- **Another enactment.** Run-bearing obligation IDs include their parameters, and the run is
  `(s, 'enactment:' + task)`. A frame of another enactment therefore cannot derive the same `REVIEW_REVISION` or
  `ACCEPT` ID (`obligations.make` hashes `params`). The new-enactment test confirms that the run differs and that
  the old assessment does not count.
- **Integrated carrier, or a frame that no longer exists.** `cutover_workflow` returns None. The resolver then falls
  back to the admitted context, where the frame-only obligation is not derived. This fails closed. Integration is
  also still blocked by R8's guard.
- **Second answer after the repair.** Removing the "currently derived" condition does not let a second answer
  through. Probe P2, on real signed Admission after a claimed acceptance was admitted:
  - the same envelope again: `REJECT (AUTH_ENVELOPE, REF_OBLIGATION)`, plus `REF_DUPLICATE`;
  - a second envelope for the same frame obligation, issued concurrently at the same prefix, at a fresh base:
    `REJECT (AUTH_ENVELOPE, REF_OBLIGATION)`;
  - the same second envelope at its issue base: `REJECT (OBLIGATION_NOT_DERIVED, OBLIGATION_PREDICATE_UNMET,
    REF_OBLIGATION)`;
  - an unclaimed second answer: `REJECT (AUTH_ENVELOPE)`.

  Current derivation is checked separately, by authorization at the base and by `Legality`'s
  `OBLIGATION_NOT_DERIVED`, exactly as the repair comment says.
- **Obligation never issued in that frame.** It fails the issue-prefix condition and falls back to the admitted
  context. An admitted obligation whose identical ID is also derived in the frame (for example `REVIEW(X)`) is
  judged in the frame. This is the same obligation, and the revision-11 revalidation test exercises it.
- **Non-cutover paths.** Every old system returns `self` at `cutover_workflow`'s first condition, so the Workflow
  object is identical and so are Admission's results. On `/4` without a cutover record it also returns `self`
  (probe P4: `task_workflow(q) is w`, `cutover_workflow` None). `Legality(...)` without a request (`request or
  {}`) is unchanged. The merged full suite (216 modules, 0 failed) covers old-system behavior.

One caveat about consistency is recorded as N1.

### 2. `issued_obligation`'s historical frame recovery

The function reads `Workflow.historical(h, issued_at)` and only then applies the record's declared cutover frame.
So the frame is taken at the verified issue position, never at the head.
- For the legacy-issued carrier result, the bound contract is the same before the cutover, after it (admitted) and
  after it (in the frame), and its conformance is clean (probe P5).
- The early result keeps its run across the record. This is asserted in T9 and cold/warm in T13, and Codex's
  `position = s.n` mutant is killed.
- My mutant that removes the recovery is killed in two places. In T13 the counting result's `c.bound` becomes None
  ("names no contract"), and the claimed-discharge request is refused.

One narrow, unexercised edge is recorded as N2.

### 3. T9 and T13: owner-owned values and real trajectories

The trajectories are real:
- The carrier goes through signed Admission (`prepare_candidate`).
- The cutover goes through signed `admit_lifecycle`.
- The revising-review, `ACCEPT` and `REVALIDATE` tasks go through the production `ready` → `issuable` →
  `brief_for` → `issue` with the real `Journal` and issuer.
- Their results are admitted by normal signed Admission.
- The early acceptance is refused by real Admission (`OBLIGATION_REVIEW_OPEN`).
- The non-standing control is produced by a real admitted challenge.
- The revision-11 recovery runs through the real `_review_revalidations`, `Briefing.carried`, `select_judge` and a
  signed re-review.

Nothing seeds an obligation list or a discharge. Each docstring names its owner (catalogue §10.2/§13.5/§19.5,
R6's table, Manual §7.5/§7.6/§26.1, PG 362af9f N6), and the values agree with R6's table.

Probe P6 shows that the `/4` envelope pin is enforced by its owner, not only supplied by the fixture: a frame task
issued with `governs` set to `/3` is refused `AUTH_VERSION`. The same probe shows that default `ready` without
`frame` does not offer the frame obligation.

The one manufactured element is T9's earlier-run gate ineligibility. It is a negative assertion on a supplied,
unauthenticated `History`. `GATE_DECISION` is outside Admission's `_ACCEPTED` on every system (inherited staging),
so no admitted gate trajectory is possible today. Gate *readiness* is checked by the real Workflow. I judge this to
be within slice 4's acceptance as a disclosed derivation-owner diagnostic, not a gap that blocks it (N4).

T9's matrix has smaller limits, recorded in N5.

### 4. F1

- The production changes are in `engine.py` (two call sites), `legality.py`, `conformance.py`, `workflow.py`
  (`cutover_workflow` and `task_workflow`, both inert off `/4` and off a pending cutover) and `schedule.py` (a
  keyword-only `frame`, default None, with byte-identical behavior when it is absent).
- No production caller passes `frame=`. `would_issue`, `rerequest` and the CLI/`serve` path are unchanged.
- `Admission.lifecycle_kinds` defaults are untouched, and `/4` still needs fixture genesis opt-in.
- Nothing new is reachable on the real shadow ledger.
- `admit_lifecycle` is untouched by this candidate. F-GR29's freeze check sits in the non-cutover branch of
  `admit_lifecycle`, so it does not interact.

## Notes

- **N1 (consistency; carry to 7b-i/L9g).** `Legality.w` is now the task's frame Workflow. As a result,
  `_workflow(self.head)`, which `_frame_codes` uses for an `ADMITTED`-declared passing judgment ("an ADMITTED
  record's is the head", review 8230421 N1), returns the *frame* Workflow inside a frame-task request.
  - Probe P3: `Legality.w` is framed and `_workflow(head) is w`.
  - I found no change in verdict. For the envelope's frame-only obligation, the framed reading can only add
    `OBLIGATION_ANSWERED`. Both mixed-frame shapes I built (changed and unchanged tree) were rejected
    (`OBLIGATION_PREDICATE_UNMET`; `REF_REVISION` on the changed tree). An `ADMITTED` native acceptance does not
    discharge the frame's `ACCEPT` (P1).
  - The code comment's invariant is nonetheless no longer literally true. The owner should either keep an unframed
    head Workflow for `ADMITTED` records or record the deviation.
  - Similarly, `_one_request`'s `checking` and `final` `Legality` objects remain frame-unaware. They are unreachable
    for frame tasks, because that path needs an integrating candidate request and R8 blocks a cutover carrier's
    integration.
- **N2 (edge, not demonstrated).** `issued_obligation` falls back to the admitted obligation only when the frame is
  absent at issue, not when the frame exists but lacks the obligation. A result whose records declare a
  pending-cutover frame, while its obligation was admitted-only at issue, would get `bound = None`. I found no way to
  reach this now (the resolver would have judged it in the admitted context, and the known admitted obligations in
  the frame share IDs). It is worth a test when 7b widens frames (rebase of a cutover carrier).
- **N3 (disclosure).** The report says the default CLI/`serve`, frame-aware `open(task)` and read transports are not
  qualified. Two more Dispatcher consumers are frame-unaware and should be added to that list:
  - `dispatcher/requests.py:rerequest` reads `ready()` without a frame. After Admission's outcome for a frame task
    it returns None even when the frame obligation is ready again.
  - `reissues` reads only the admitted Workflow.

  Both fail closed (nothing wrong is issued), but the Dispatcher loop for frame tasks is not closed.
- **N4 (inherited limit; carry to L10 and the gate-producer owner).** There is no admitted positive gate trajectory.
  T9's "earlier-run gate decisions ineligible" is evidenced only by `Support.eligible_gate_decisions` on a
  manufactured history that bypasses chain authentication. The report labels this correctly.
- **N5 (test depth, minor).**
  - The absent, incomplete and `NONE` matrix runs on D2 only. The non-standing and changed-revision controls also
    run on D1.
  - The early result's run is asserted to be unchanged and to differ from the enactment run. It is not compared
    directly with the admitted run at `p_a`.
  - The report's full suite ran at `5fb2da27`. The merged-tree run below supersedes it for the final candidate.

## Merge report

- I merged `f3c411f1` onto `842c6d38` (plan revision 207, F-GR29) with `git merge --no-ff` in the separate clone.
  The result is `9f8ff795` on local `review/merge-7a-s4`, never pushed.
- **No conflicts.** ort auto-merged `orchestrator/src/ssds/admission/engine.py`. No resolution diff was needed.
- The slice-4 side of the merged tree has the same hunk content as `ab35fcea..f3c411f1`. Only the blob hashes
  differ, and the hunk offsets shift by +9 lines from F-GR29's insertion.
- `git diff --check 842c6d38..9f8ff795` is clean.
- Record: `review/merge-report.txt`.

## Executed evidence

| Check | Result | Receipt |
|---|---|---|
| Full SSDS suite on merged `9f8ff795`, 3 jobs, load about 4-7 | **216 modules, 0 failed** (214 on 842c6d38 + 2 new slice-4 modules) | `review/full-ssds-merged-9f8ff795.log` (11:44-12:19) |
| Review probes P1-P6 on `f3c411f1` (9 tests including the inherited one) | OK. Observations as above | `review/probe_7a4.py`, `review/probe_7a4.log` |
| No-op control on the merged tree (19 tests) | pass | `review/mutant-noop.log` |
| Codex mutant rerun: early result counts (`position = s.n`) | killed (assertion) | `review/mutant-early-result-counts.log` |
| Codex mutant rerun: early revising task accepted (`if True:`) | killed (assertion) | `review/mutant-early-revising-task-accepted.log` |
| Own mutant: issue check reads the current head (accepts a later cutover record) | killed by 2 tests | `review/mutant-issue-check-reads-later-cutover.log` |
| Own mutant: `issued_obligation` ignores the issued frame | killed by 2 tests | `review/mutant-conformance-ignores-issued-frame.log` |
| `git diff --check ab35fcea..f3c411f1` | clean | (command output) |

Mutants ran serially, each in its own copy with `os.environ` inherited (only `PYTHONPATH=src` set), after the full
suite finished. Never beside it. Driver and metadata: `review/run-review-mutants.py`, `review/review-mutants.json`.
I read `/proc/loadavg` before each heavy run; the 1-minute load stayed below 8.

## Not examined

- The protocol suite and `run_models.py --seeds` were not rerun. This candidate does not change protocol source or
  models, so Codex's runs at `5fb2da27` are reused for applicability only.
- Architecture fitness and the snapshot check on the merged tree: the fitness module is inside the full suite;
  the snapshot check was not run.
- A rebase of a cutover carrier, two concurrent cutover carriers, 7b-i integration, and the CLI/`serve`/`open(task)`
  transports. These are out of scope or owned by 7b/L9g.
- The gate-lift plan §9 revisions 202-207 were read through the plan's status line and the detailing's bindings, not
  in full. The Manual and catalogue sections were reached through the detailing's citations, not reread in full.
- Real shadow ledgers. No network was used.

## Required answers

- **Material findings:** No SERIOUS CHALLENGE and no blocker. Notes N1 to N5:
  - N1: inside a frame-task request, `ADMITTED`-frame judgments are read in the frame Workflow. No verdict change
    was found.
  - N2: `issued_obligation` has an unreached fallback edge.
  - N3: `rerequest` and `reissues` are frame-unaware and should be added to the disclosure.
  - N4: there is no admitted gate trajectory (inherited).
  - N5: minor gaps in matrix depth.

  No scientific finding. I launched no agents.
- **Realized results or gate evidence:** this was a technical Review that produced and inspected engineering test
  evidence (synthetic signed `/4` fixture histories, probes, mutants, and the merged full suite). It produced no
  scientific results and no G2/G4 gate acceptance. Null envelope:
  - Examined: the resolver and conformance recovery logic; T9/T13 trajectories and owners; second-answer, mixed-frame,
    no-cutover, `/3`-pin and default-scheduling probes; the merge; the full suite.
  - Materially unexamined: the items listed under "Not examined".
- **Variants:** I evaluated four mutant code variants plus one no-op control on the merged tree:
  - two reruns of Codex's mutants and two of my own;
  - selection criterion: discrimination at the weakest resolver and conformance boundaries;
  - all were killed.

  The probe module was edited three times after its first runs, to fix my own harness errors: a schema-invalid
  `claims` value, a `STALE_BASIS` basis choice, and a duplicate `base_position` argument. The same six probe
  scenarios were kept, and a sixth (P6) was added after reading. This is not a variant selection of product code.
  The data were synthetic fixtures, with no held-out data. Lineage: this single session, with no delegation or
  resumption. Earlier Codex mutant batches are theirs and are not double-counted here.
