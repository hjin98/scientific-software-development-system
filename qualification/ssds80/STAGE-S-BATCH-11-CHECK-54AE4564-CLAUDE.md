# Same-family check of Stage S batch 11 (S-30, C65-C69) at `54ae4564`

Reviewer: Claude (Anthropic family), independent of the author's session, as a D3 reviewer under
`source/roles/software-design/SKILL.md` ("Independent Review and Challenge"). Governing SSDP 7.2.1. Candidate
`claude/stage-s-review-x` at `54ae4564`, delta `b81769b0..54ae4564`. AI-asserted review evidence, not stakeholder
acceptance. No real ledger, no network, no commits.

## SERIOUS CHALLENGE

**No new SERIOUS CHALLENGE.** Both of the batch's challenges hold, and their earliest owners are correctly named:
- **SC-SX-1 holds.** Accepted texts contradict each other. Catalogue §10.3, §4.1 and the `REVALIDATE` row's trigger
  derive `REVALIDATE` for any acting non-current judgment that something depends on. The row's "only where §10.4's
  routes give it", §10.4's "a clean rebase", I4's "a context move" and catalogue §11.5 (3)'s "only where the
  review's basis no longer holds" together exclude revocation. §10.3 calls the result a defect.
  - No D4 reading resolves it. I1 end 4 needs a standing adverse review, which a revoked `PASS` is not.
  - The owner is right: catalogue §10.4. Manual §10.4 says routes are "stated once in catalogue §10.4", and the
    Manual's §11.5 (3) lacks the basis words, as Correction 1 says.
- **SC-SX-2 holds.** The passing half is a real ambiguity. "Item obligation" is defined for implementers and
  investigators, and §10.4's closing paragraph presupposes an item-level review that can wait on a revalidation.
  The adverse half is unrouted: route 4 needs a standing review.

## Verdict: NO-PASS

Four blockers, all in the batch's own designs, rows and questions. None of them is in accepted authority. Each has
a cheap repair.

## Blockers by earliest owner

**B1 (high). Batch 11, design B-ii and register row 2 (§13.7 / RR-6 REPLACE), and C66: the re-keyed item-level
`REVIEW` is not unanswered when the lost answer is a human's. The table also misses that member.**
- **Where:** the batch's "Change 2, B-ii" bullet; the row's "It is unanswered and dispatchable, step 7's answered
  refusal reads its own identity"; C66's "Computed: P7, P8 and both inferred members discharge".
- **The rule it runs into.** Under §10.3's answer rule, which the batch holds settled as invariant (v), an
  obligation is answered by the first judgment of its kind on its target "bound to it **or recorded on its target
  by an authenticated human**". B-ii keys the fresh obligation on the same target (the integrated result) plus the
  lost answer. A human's lost item-level answer therefore answers the re-keyed obligation at once, and the strand
  recurs. The row fixes only step 7 (binding), not `answer`'s human clause. `Workflow.answer` and `_answers` read
  every `REVIEW` on the target in exactly this way.
- **Probe at `b81769b0`** (`check-54ae4564-work/probe_check_human_il.py`, signed Admission on a scratch ledger):
  - A human's unbound covering item-level `PASS` is admitted, answers the item-level `REVIEW` and discharges the
    item.
  - After revocation it is still the answer: `REVOKED`, `OPEN`, item `OPEN`, route `item-level-review`, no
    `REVALIDATE`, no `COORDINATE`. That is a strand, a member not in the table. The human adverse variant follows
    the same way.
- **Why it matters for C66.** B-i (`REVALIDATE` has no answer kind) and `coord` do not have this defect.
  C66's recommendation and "computed" claims therefore rest on an unstated assumption.
- **The model cannot see it:** `complete` adds a fresh review without modelling the re-keyed obligation's answer.
- **Repair:** state how the re-keyed obligation is answered. Either it reads only judgments bound to it, plus a
  human's judgment admitted after the loss, or the lost answer becomes part of its target. Add the human member and
  a model case for it. Recompute C66.

**B2 (medium). Batch 11, design A2 and register row 3 (§4.3 / §8.3 / §10.3 REPLACE), and invariant (v): A2's
coverage is not bound to an admission-fixed state.**
- **What the batch says.** A2 "keeps (i)-(v), since coverage is fixed by `id(X)` or the target's `at` and the
  record". It then concedes that "a structural change under a transformation's frame could alter I2's containment:
  D4 must show it cannot, or re-read it at integration".
- **What the code does.** `covers_outputs` reads `frame_of(self.s, x)`, which is the frame at the current head while
  `X` is unintegrated (`frames.py:315-322`), and that frame's containment (`candidate_view.inside`). Under C + A2,
  a review admitted as covering could later be skipped by `answer`, or a skipped one could start answering. Either
  way the answer is no longer monotone, which is the defect the batch uses to refute A1 and A3.
- **The row drops the condition.** It says "A passing review of those targets lacking its minimum answers nothing
  (A2)" with no evaluation state, so the D4 obligation is lost from the text that binds.
- **The model hides it.** `Review.covers` is documented as "fixed by id(X) and the record", which is not what the
  code reads.
- **Repair:** the row should say "lacking its minimum at its admission (the state C reads)", or carry the D4 proof
  obligation explicitly. Correct the model's comment.

**B3 (medium). Batch 11, C69 and the "Re-observed at `b81769b0`" input: the premise rests on a repair that has not
been reviewed, and the framing is not neutral.**
- **The undisclosed review state.** C69's recommended answer states "After NF-1's and NF-2's repairs none of them
  discharges wrongly or admits a second answer". Gate-lift plan revision 195 records for `b81769b0`: "Review owed: a
  bounded same-family check, then Codex's bounded recheck". The batch never says this.
  - L9c's "ready for integration on the stakeholder's yes" (revision 194) predates that change, so the
    stakeholder's yes needs the owed checks.
- **The framing.** "SD-237 orders Stage S before further additive repair of the family, not before unrelated
  integration" calls L9c unrelated. But L9c is where P7, P8 and the twin live, and NF-1's repair created the twin.
- **Repair:** state the owed checks as a precondition of C69's "no". Describe L9c as carrying the item-level
  members. Add the B1 member to the disclosed strands.

**B4 (medium). Batch 11, C68 and register row 1 (§10.4 REPLACE): the judge exclusion is misdescribed, and its owner
is misrouted.**
- **The row leaves a bypass.** It excludes "that review's judge" from `REVALIDATE(review)`. In P2, B derives
  `REVALIDATE(R1)` and `REVALIDATE(R2)`. R2's judge, whose review was just revoked, is not excluded from
  `REVALIDATE(R1)` and can discharge `REVIEW(X)` through it.
- **The model computes a stronger rule.** `complete` excludes any revoked review's judge from every route. P2's
  fixture never puts either judge in the eligible list, so the gap is not exercised.
- **The owner is misrouted.** C68 says "waits on an eligible judge (human attention, SD-51)". Eligibility is defined
  in Manual §5.10 (f) (SD-51, "only when" independent, acting, admissible basis). Adding an exclusion there is a
  Manual or actor-policy change, not "a D4 detail for confirmation", and that contradicts "No item stopped as a
  Manual question".
- **Repair:** make the exclusion cover the judges of every revoked review of `X`, or state the P2 consequence.
  Route the eligibility change to its owner, or reframe it as a holder-selection preference with no wait. Align the
  model and add a P2 case where the revoked judge is the only eligible one.

## Notes

- **N1. Quotes.**
  - The §10.3 adverse closure in SC-SX-2 ("a new target, the adverse judgment's own author's reassessment, or the
    owner's adjudication") matches neither text. The Manual says "a new target, the adverse judgment's author's
    reassessment or the owner's adjudication". The catalogue says "a new candidate or revision (a new target, hence
    a new obligation), the adverse judgment's own author's reassessment, or the owner's adjudication".
  - Invariant (ii) leaves out §10.4's "or where policy permits provisional continuation for o's kind".
  - Every other quote checked is exact and correctly attributed: 27 mechanically, plus I4's sentence apart from its
    case.
- **N2. The Manual sentence called the family's root.** The batch calls Manual §10.3's "a passing answer discharges
  it (§10.4)" "false as a universal statement", yet routes nothing to the Manual. It should state the reading that
  keeps the Manual unchanged ("per §10.4", the catalogue's words), or route the sentence.
- **N3. Model guards, from my mutants.**
  - Five mutants survive, as the batch's harness rules allow: B-i's adverse branch changed to `REVALIDATE`; B-i's
    passing branch changed to `COORDINATE`; D's latch ignoring `was_revoked`; C refusing adverse reviews too; A2
    skipping adverse reviews too.
  - So the "computed" values the questions quote for alternatives are not pinned. The case
    `c65_..._not_under_d` does not check D's value.
  - The adverse exemption of C and A2 (part of invariant (i)) is exercised only through the standalone `c_refuses`
    helper, never through `acting` or `answer`.
  - Fix: pin each alternative's quoted value as a checked non-settled expectation, and add a non-covering `NO_PASS`
    case.
- **N4. The recorded mutation pass.** Correction 6's "a scratch mutant of the separate clause survives" is not in
  `draft/mutants_review_x.py` or in the batch's list of 10.
- **N5. A missing control.** A review revoked after its candidate integrated is not listed among the non-members. My
  probe shows the item `OPEN`, route `re-dispatch`, `READY` (route 6), `REVIEW(X)` no longer derived. It is not a
  member; it should be listed.
- **N6. C67's recommendation of A2.** It rests on pre-C records that "exist only on fixture ledgers".
  - The fixtures are already migrated (`b81769b0`), and A2 is where B2's monotonicity risk lives.
  - The family has recurred (F1, B1, then the twin created by NF-1's repair). The plan's §8 stop rule and SD-237
    therefore call for simplification before another additive repair. C67 should state A2's cost and weigh C alone
    on that basis.
  - `C_only` is offered while it strands the pre-C member, while the components are refuted for stranding. That is
    justified by fixture-only, but should be said as such.
- **N7. Row 1 embeds C68's recommended answer.** It says "held by a reviewer other than that review's judge" without
  stating C68's alternative. It should be conditional on C68.
- **N8. The literal "one predicate" proposal.** SD-237's stakeholder proposal (A1 or A3 in their literal form) is
  refuted. The reason belongs in C67 itself, so the stakeholder sees how their own proposal fared: it contradicts
  §10.3's "never ready again" and SD-227's row.
- **Verified sound:**
  - the real-ledger claim under F1, which rests on a code reading as the batch says. `_BOUNDARY_KINDS =
    frozenset(_ACCEPTED)` is taken at `engine.py:1990`, before `TASK_RESULT` joins at line 2001; `REVIEW` is in it;
    candidates are refused at `engine.py:146-147`;
  - `_revalidations` deriving `REVALIDATE` for a revoked `ACCEPT`, `GATE` or `PLAN_ACCEPT` answer;
  - invariant (iv) rests on R48 (end 4 latched, gate-lift plan line 2192), not on I1's own list of latches;
  - the refutations of A1, A3 and E hold, through §10.3's "never ready again" and SD-227's row. A2 escapes them only
    if B2 is repaired;
  - every blob binding (Manual `38f75696`, catalogue `90bf3eae`, I `c05e3980`, register `6de907ee`, record
    `6ce06b20`, plan `c903cf12`, survey `fec1792a`, Codex `b357a494` and `bad284dd`, code `fe92b374`, `a0a08517`,
    `043bb774`).

## Executed evidence

- **The model suite.** `run_models.py --seeds` at `54ae4564`: OK. `cases_gl_review_x` has 32 cases (14 settled, 18
  proposed), misses 0, and 20 refuted readings, all reproduced. Its output differs from `b81769b0`'s only by that
  module's line.
- **Other checks.** `finding_inventory_check.py`: 0 absent at both commits. `git diff --check`: clean.
- **The author's probes, re-run on `b81769b0`.** `probe_sx`, `probe_sx2`, `probe_sx3` and `probe_sx4`: 21 tests, all
  OK. Every row of the member table reproduced: P1, P2, P3, P4, P5, P6, P7 with its second `PASS` refused
  `OBLIGATION_ANSWERED`, P8, the twin with its covering `PASS` refused, P9, the `BLOCKED` controls and P12.
  `test_gate_lift_l9_review_family`: OK, 2 expected failures.
- **My own probes, on `b81769b0`.** `probe_check_human_il.py` gave B1's member. `probe_check_integrated.py` gave N5's
  control.
- **Mutation passes.** The author's pass reproduced exactly (8 killed; no-op and REFUSED-without-answered survive).
  My own pass: 19 mutants, 14 killed, 5 survive (N3).
- **Where the scratch work is:** `scratch-l9-2026-11-20/stage-s-review-x/check-54ae4564-work/`, containing
  `alts.py` (every design on every member), `mutants_check.py` and the two probes. Clones under `$TMPDIR`.

## Not examined

- the survey's not-examined set (supersession of a revoked review, `LEDGER_LOSS` and `REQUALIFY`, rebase frames,
  `JOINT_INVARIANT` and high-consequence, the other judgment kinds);
- a counter-challenge of an upholding adjudication (S1 semantics of the review's status), which C65's "current
  again" relies on;
- investigator items under B;
- the separate-clause mutant (N4);
- the survey text beyond the parts the batch corrects;
- whether `b81769b0`'s repair is itself sound. That repair's review is owed (B3).
