> Filed 2026-12-13, verbatim below this line: the same-family check of F-L9G4-2's slice at `b9a807eb` (plan revision 243).

# F-L9G4-2 (SD-323) check: NO-PASS (one blocker, small repair)

Candidate `b9a807eb` against `30d6798f`. Independent same-family check (Claude), 2026-12-13. No SERIOUS CHALLENGE.

The finding itself is repaired: for an ordinary changed D3 or D4 subject, and for a native cutover, routing and
classification agree. The blocker is in the added clause for promoted or restored subjects.

## Blocker

**B1. For a promoted or restored subject, routing always counts the source's authors. Admission counts them only when
the acceptance cites the source, and an accepted route does not cite it. The change therefore excludes valid judges
that the previous code offered.**

- Where: `orchestrator/src/ssds/derivation/workflow.py:2230-2233` (`_frame_acceptance_authors`), and its docstring,
  "the source content its prospective acceptance must cite (§19.4)".
- Authority:
  - Catalogue §19.4: the basis widens to `P`'s former scope "until a completeness judgment narrows it".
  - `derivation/enactment.py` `_judges_source` implements that, and
    `test_gate_lift_l8i_enactment::test_record_basis_widens_until_the_governing_closure_is_complete` pins it: the
    narrowed acceptance cites no source content and integrates.
  - `derivation/judgment.py:653-658`: classification counts the content entries that the record cites, and no others.
  - SD-323 and the commit's own claim: routed "by the authors Admission counts".
- Evidence 1, real signed Admission (the new test's `Promotion` with `PUSH=True`, plus a standing `COMPLETENESS` of
  `p` for DEF, WARRANT and GOVERNING):

  | Code | Routed authors of `ACCEPT(p)` | Eligible |
  |---|---|---|
  | `30d6798f` | `{maker}` | human, fresh agent |
  | `b9a807eb` | `{maker, UNKNOWN}` | human only |

  The narrowed acceptance is classified `{maker}` on both, and the promotion integrates (`ACCEPT`, no reasons). So the
  change newly creates on this path the mismatch that F-L9G4-2 describes.
- Evidence 2, hand-built `/4` ledger. The policy's only named human, H, wrote the rest of the source and never `p`; a
  standing completeness narrows `p`. The other acceptor is one specific agent that is not `class:AGENT`.
  - `30d6798f`: H is eligible and the obligation is `READY`.
  - `b9a807eb`: `eligible_judges` is `()` and the obligation is `WAITING: no eligible judge`.
  - H's attested acceptance is nevertheless independent, meets the enactment proof and discharges the obligation.
    A human who can validly answer is excluded, and the Dispatcher's obligation is stranded.
- Same clause, second error: it reads the source at `frame.head_view.rev(source)`. `_judges_source` requires
  `view.rev(source)`, the frame's revision. They differ when the carrier also edits the source or the part, since the
  source's scope includes the part.
  - Signed fixture (genesis source; the carrier promotes `p` and edits `pkg/a.py` and `pkg/sub/u.py`): routed
    `{UNKNOWN, maker}`, human only; classified `{maker}`.
  - Hand-built, human maker H, `p` unchanged: H is routed as eligible, but H's acceptance is classified `{a, H}` and is
    not independent. (The previous code did this too.)
  - Reach: routing only. A native promotion whose source revision changed cannot integrate, because the parent's `EXACT`
    acceptance is no longer current in the frame.
- Minimal repair: count what the enactment proof requires in that frame.
  - While `closure({subject}, {DEF, WARRANT, GOVERNING})` is not bounded by current completeness judgments, count the
    source at `s.cur(source)`.
  - Once it is bounded, count the closure's units at their frame revisions, not the source.
  - Use the same `bounds_on`/`closure` test as `_judges_source` (best one shared owner), and correct the docstring.
  - I tried this in a copy: both evidence cases and the human-maker case then agree with classification, and the six
    new tests still pass.
- Tests to add: the narrowed promotion (old and new routing differ on it) and a promotion whose carrier also edits the
  source.

## Notes

- **N1 (decide or disclose). A newly declared subject.** Its acceptance is also classified over every content entry it
  cites (`mode_assignments`, no source). Catalogue §4.3's `ACCEPTANCE` row asks for context `content` on the governing
  closure. Hand-built case: new D3 `w` that depends on genesis `gov`. Routing now gives `{maker}` and prefers a fresh
  agent (before: the human). An agent that cites `gov` as §4.3 asks is classified `UNKNOWN`, is not independent, and the
  obligation is offered to an agent again.
  - This stays a note: §5.10 (b) says an acceptance's authors are those of "the revision", so the breadth lies in the
    older classification code, not in this routing. Admission does not enforce that context entry, and the frame's
    `ACCEPT(w)` is not needed to integrate.
- **N2 (test gaps, with surviving mutants).**
  - No D4 cell: restricting the method to D3 passes all six tests. My D4 cutover probe shows the behaviour is right.
  - No restored-content cell: dropping the admitted producers of a revision the candidate re-produces passes all six.
    That mutant would route a restored revision's earlier human author. The real code is right: routed `{maker, H}`,
    H excluded.
  - Source at the frame's revision instead of the head's passes all six (B1).
  - No cell where a human made the candidate, or where policy names humans only. Both behave correctly.
- **N3 (wording).** The module docstring's "reads the same authors", the promotion test's "acceptance cites its source's
  content" and the version-33 comment hold only outside B1 and N1. `test_d2_acceptance_stays_a_humans` covers D2, not D1.
  The other test claims I examined are true.
- **N4 (separate gap, worth recording; fails closed; outside SD-323). `REVIEW_REVISION` in a frame has the same old
  reading.** D2 cutover whose carrier changed `s1`, with no counting assessment: routed `{UNKNOWN}` while the maker is
  known, so human only, and the brief is marked R3. With no human named for the domain it waits with `no eligible
  judge`. Revising reviews are not human-only by rule. Its answer is a `TASK_RESULT`, which carries no independence
  classification, so there is no Admission reading for it to disagree with.
- **N5 (no action).** A move made only by declaration (a unit into a native destination, bytes unchanged) reads
  `UNKNOWN` in both routing and classification, so it stays with a human.

## Answers

1. **Same authors?** Yes for a subject outside `mode_assignments`: ordinary change, content restored to an earlier
   revision, unchanged subject (known or unknown authorship), moved head, native cutover on D3 and D4, unit destination.
   No for promotions and restorations of a subject (B1), and not always for new subjects (N1). A subject cannot be
   promoted and cut over by one carrier: `cutover.py` requires it to be a subject already at the head. With several
   sources or none, no source is counted, by reading.
2. **Who may judge?**
   - A maker's own agent session is routed only as "fresh agent", and its answer is classified as not independent.
   - Unknown authorship offers no agent. A human-only policy offers only humans.
   - On `/4` a human maker is now excluded. That is right under SD-287; a sole human maker therefore waits with
     `no eligible judge`.
   - The "fresh agent" entry is not checked against `unattested_agents`. That is older behaviour, the same in the
     admitted state; classification refuses an unattested lineage. Read, not run.
   - A human who could validly answer is newly excluded in B1.
3. **Scope.** Nothing outside SD-323 changed: the method applies to `ACCEPT` only, in a frame, on `/4`, for D3 and D4.
   `/1`-`/3`, D1 and D2, plans, the admitted state, `GATE` and the revising review keep their reading. The `/3`, D2 and
   domain mutants fail the tests. The revising review's gap is N4.
4. **Version.** `/33` is right. Every earlier change to a derived value was bumped, including `/4`-only ones, and this
   changes readiness and eligible judges. Checkpoint bodies do not change. The pins are updated consistently. If the
   repair lands on this unintegrated slice, `/33` can stand.
5. **Tests.** They discriminate on reversion, the `/4` gate, the domain gate, the source clause, whole-transformation
   authorship and lost makers (7 of 10 mutants fail). Gaps are in N2.

## Ran

One process at a time, `/tmp/claude-1000/ssds-runtime-20261115`, copies only; the clone is unmodified.

- The new test module against 10 mutants and against my trial repair (6 tests, OK). I did not rerun it on the unmutated
  candidate: the author's log shows 6 OK.
- 17 probe cells of my own in `/tmp/claude-1000/fl9g42-probe/orchestrator/tests/ssds/test_zz_probe*.py`: signed fixtures
  through real Admission, and hand-built `/4` ledgers. The B1 evidence also ran on `30d6798f`'s `workflow.py` and on the
  trial repair (`/tmp/claude-1000/fl9g42-fix`).

## Not examined

- The full suite and the affected-module run (running elsewhere; I only read its partial summary).
- A restoration of a subject, a legacy promotion, an adopting or declared rebase (`X'`), a human-carrier result and an
  intake offer were read in code, not run. The moved-head case ran on `X`, with an unrelated file pushed.
- A carrier that cuts one subject over and promotes another out of a native source, which is where a fresh agent could
  be dispatched a promoted subject's acceptance.
- My trial repair beyond the cells named above: its cost, and a closure that reaches other subjects.
- The real ledger and cross-family review.

## Required statements

- **Material findings:** B1, N1 and N4; N2's test gaps. I launched no agents.
- **Realized results or gate evidence:** software checks only; no realized scientific results and no gate evidence were
  produced, run or reviewed. Examined and not examined areas are as listed above.
- **Variants:** yes, software variants only. 10 mutants of the candidate, the prior code, and one trial repair, written
  after I saw B1 and not changed afterwards. Selection criterion: agreement of routing with Admission's classification on
  my own constructed cells. The repair was written for and tried on the same cells, so they are not an independent test
  of it. No held-out data and no delegated or resumed work.
