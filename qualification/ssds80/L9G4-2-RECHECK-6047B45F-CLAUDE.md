> Filed 2026-12-13, verbatim below this line: the same-family recheck of F-L9G4-2's slice at `6047b45f` (plan revision 243).

# F-L9G4-2 (SD-323) recheck at `6047b45f`: PASS

Whole slice `30d6798f..6047b45f`, same-family recheck (Claude), 2026-12-13. No SERIOUS CHALLENGE and no blocker. B1 is
closed and N1 no longer arises from this slice.

## Answers

1. **B1 and the `mode_assignments` cases: unchanged from `30d6798f`.** With `None`, `judged_authors` falls through to
   the same line as before, and `eligible_judges` is not edited.
   - I ran both versions side by side. Results are equal for a promoted subject (edited, unchanged with unknown authors,
     narrowed by a completeness judgment), one declared over the source's bytes, a new subject, and the human-maker
     wrong-revision case.
   - B1 evidence 2 is `READY` again with the human eligible. B1 evidence 1 (hand-built this time) offers the fresh agent
     again. The edited genesis promotion is human only, as at `30d6798f`.
   - Outside `mode_assignments` I found no disagreement. Classification there reads the one piece `(subject, rev)` by
     the same `piece_authors` over the same candidate pieces. It can differ only by what is admitted between routing and
     the answer.
2. **N1: no repeated agent offer is newly created.** A new subject goes to a human while pending.
3. **New cells: they discriminate and their claims are true.** Each of these mutants fails the intended cell: D3 only
   (D4), no `mode_assignments` guard, makers only (restored content), and an agent offered under any policy.
   - **Your `produced.get(...) or piece_authors(...)` mutant is not equivalent.** See N1 below.
4. **One carrier that cuts `s2` over, changing it, and promotes `p` out of native `s1`: correct.** Run through the real
   Dispatcher and Admission:
   - `p` and `s1` have a known author: a fresh agent is dispatched for each acceptance, both are classified independent,
     and the carrier integrates.
   - Genesis content: `s2` goes to a fresh agent, `p` to the human, and the carrier integrates.
5. **Whole slice.** Only `ACCEPT`, in a frame, on `/4`, for D3 and D4 and outside `mode_assignments` changes. `/33` is
   still right.

## Is the narrower reading legitimate?

Yes. It is safe, and a bounded reading of SD-323 with disclosure is enough; I see no need for a decision first.

- It fails closed and equals the behaviour the stakeholder already had.
- It costs almost nothing that can complete:
  - A promoted subject from a native source, edited by its own carrier, cannot integrate as that carrier anyway. The
    source's scope includes the part, so the parent's `EXACT` acceptance is no longer current. From a legacy or
    ungoverned source no `ACCEPT` is derived.
  - A new subject's pending `ACCEPT` is not needed to integrate. Once integrated, it is routed by its recorded makers
    and a fresh agent is offered (run).
- SD-323's text has no such exception, so the disclosure should state it as a limit and not as "repaired for every
  changed D3 or D4 subject".

The method docstring, the module docstring and the version-33 comment are now true.

## Notes

- **N1 (add one cell; production code is right).** The surviving mutant is refuted as equivalent.
  `judgment.py:877` joins earlier producers only up to the candidate's base position. `piece_authors` joins them up to
  the current position. They differ when someone produces the same revision after the base and it is then undone:
  - Agent `m` submits `X`, which sets `pkg/a.py` to `a = 5`.
  - Human H integrates `a = 5` together with another file (so it is a different transformation), then another integration
    sets `a.py` back.
  - `X` is still pending: no own unit has moved and its frame exists.
  - The candidate and Admission read `{m, H}`, and H's acceptance is not independent. The mutant reads `{m}` and offers H.

  That sequence makes a short hand-built cell. The second file matters: without it H's change has `X`'s identity.
- **N2 (older gap, not from this slice; record with the limit).** For a promoted, unchanged `p` with a known author whose
  source has unknown authorship, routing offers a fresh agent, as at `30d6798f`. An acceptance citing the source, the
  default route, is then classified `UNKNOWN` and does not count, so the agent can be offered it again. A completeness
  judgment or a human's acceptance ends it. A carrier like that in answer 4 could dispatch it. I ran the routing and
  read the classification; I did not run the dispatch. "Keeps the admitted reading" should therefore not be disclosed
  as "always a human".
- **N3 (carry over).** The revising review's frame reading (N4 of the first report) is unchanged and still needs its own
  record. A sole human maker now waits with `no eligible judge`, which is right under SD-287.

## Ran

One process at a time; the clone is unmodified.

- On the candidate: the new module (8 tests, OK) and `test_fitness` (35, OK).
- 5 mutants on the affected cells: 4 fail, 1 survives (N1).
- 10 hand-built cells on both the candidate and `30d6798f`'s `workflow.py`. One, the later producer, was then corrected
  and rerun on the candidate and the mutant only. One more hand-built cell, the new subject after integration.
- 2 signed cells for answer 4. Files: `/tmp/claude-1000/p2/orchestrator/tests/ssds/test_zz_*.py`.

## Not examined

- The full suite and the affected modules.
- A declared rebase (`X'`), human-carrier results and intake offers were read, not run. A subject restored after an
  earlier tenure was not run; it takes the same unchanged line.
- B1 evidence 1 and the edited genesis promotion were not rerun through signed Admission.
- The real ledger and cross-family review.

## Required statements

- **Material findings:** no blocker. N1 (a missing cell, and the equivalence claim refuted) and N2 (older latent
  mismatch). I launched no agents.
- **Realized results or gate evidence:** software checks only; no realized scientific results and no gate evidence were
  produced, run or reviewed. Examined and not examined areas are as listed above.
- **Variants:** yes, software variants only: the candidate, the prior code and 5 mutants. Selection criterion: agreement
  of routing with Admission's classification, and whether a cell fails, on constructed cells. The later-producer cell was
  corrected once after its first result, because both changes had the same identity. Some cells are reused from my first
  check, which shaped this repair, so they are not an independent test of it. The answer-4, later-producer and
  after-integration cells are new. No held-out data and no delegated or resumed work beyond my own first check.
