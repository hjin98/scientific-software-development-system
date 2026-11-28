(Verbatim record, saved by the Claude subagent recording gate-lift plan revision 219: author report: SD-268 (a)/(c) built and integration design revision 17 (SD-268 (b)) written. Candidate: `claude/f-rebase-repair` commits `c777835a` (part (a)), `d60c87da` (part (b)) above `53754860`. Author: Claude family (Anthropic; Opus 5.5 subagent). The body below, trailing blank lines aside, is unchanged from `scratch-l9-2026-11-20/round-218/CLAUDE-F-REBASE-REVIEW-1-REPAIR.md`, retained scratch that is not committed; its file names and relative links refer to that folder.)

**No SERIOUS CHALLENGE.** Part (a), the SD-268 (a)/(c) repair on `ssds-rules/4`, is built and tested. Part (b), design revision 17, is written but not checked or built. Each is in its own commit.

## Commits
Clone `/tmp/claude-1000/f-rebase-repair`, branch `claude/f-rebase-repair`, based on `claude/round-218` at `53754860`. Nothing is pushed; the working tree is clean.
- `c777835a`: part (a), the D4 repair (src, tests, cache version).
- `d60c87da`: part (b), revision 17 of `workplans/active/SSDS-8.0-G2-INTEGRATION-DESIGN.md`.

`git diff --check 53754860..HEAD` is clean. Nothing reached the network, a real ledger, `~/.ssds` or `PROTOCOL-RELEASE-STATE.yaml`.

## Part (a): what changed and why
- **One new owner**, `Judgments.same_work_content(X, p)` (`orchestrator/src/ssds/derivation/judgment.py`, memoized per instance). Under the structure F of `D_p[X]` it checks three things:
  1. **Content:** each unit of W, recomputed over `M_p(X)`, has the same revision under F in tree(C) as in `M_p(X)`. This is I2's `rev_F`, so term spelling and unit names are never compared.
  2. **Containment:** the bytes that W of id(X) covers in tree(C) under its base frame equal the bytes the recomputed W covers in tree(C) under F (`_judged_bytes`, using the public `TreeView.region_union`).
  3. **Guard:** each judged byte's innermost owner has the same kind and domain under both structures (`_owner_kinds`). So bytes moved into a unit of another domain or kind fail support.
- **Support:** `supports_integration` uses that owner when the head's system is `/4`. Admission's `review_codes` and the Dispatcher's `integration_due` call it unchanged, so the gate reads the same check.
- **Coverage:** on `/4`, `Workflow.covers_outputs` reads coverage in the state the review is admitted in (SD-268 (c)), via the new `_covers_where_admitted`. A literal entry for every piece of W passes, as before. Otherwise W is read in `D_p[X]` at the review's own position p, requiring `same_work_content(X, p)` and every piece covered there.
  - The system is the one in force at p, so Admission's trial and every later consumer read one position; no later head or ruleset adoption flips coverage. This choice is mine; SD-268 doesn't fix it.
- **Cache:** `DERIVATION_VERSION` goes from `ssds-derivation/15` to `/16` (`history.py`); the literal pins in five test files are updated.

## Ruleset scoping
- The check is ruleset-scoped as F-REVAL-1's was: support reads the head's system, coverage the system at the review's position. `/4`-only needed no new authority.
- `/1` to `/3` keep the built behaviour exactly: label equality, and coverage in the base frame. The SC-F-REBASE-REVIEW-1 strand stays on those systems. It is pinned and labelled frozen (7a-R1, SD-229), not as accepted, since no decision accepts it.

## Tests and mutants
New module `orchestrator/tests/ssds/test_phase_g_judged_content_one_structure.py`, real owners on signed scratch fixtures, 9 tests:

| Member | Result on `/4` |
|---|---|
| V1, split adding a part | old review supports; `due` empty; integrates |
| V2, term-only rescope | renewed review admitted, which the old coverage refused; integrates |
| V3, new unit over bytes X created | integrates |
| V4, rename (my reading of "the label-only member") | renewed review; integrates |
| Guard: head carves `pkg/a.py` into a nested `EVIDENCE_RECORD` subject | unsupported; `due` shows `review`; integration refused `STALE_RETAINED` |
| Guard control: same carve, kind D3 | integrates |
| Content moved (an own-unit move) | unsupported |
| Frozen pin: V1's split | refused `STALE_RETAINED` on `/1`, `/2` and `/3`; integrates on `/4` (control) |

Neighbouring modules: 24 in job A and 33 in job C, all rc=0. The only `expectedFailure` cells are the pre-existing ones, with no unexpected successes. Job A ran before a behaviour-equivalent refactor of the helper (`_merge` to `region_union`). None of job A's modules reach the `/4` branch where that helper runs, and job C plus the mutant rerun used the final tree. The full suite was not run.

Mutants ran serially, each in its own `orchestrator/` copy, no-op first, against the new module. They ran twice (before and after the refactor) with identical results:

| Mutant | Result |
|---|---|
| no-op | passes |
| support half removed | killed by 6 tests |
| coverage half removed | killed by V2 |
| guard removed | killed by the guard test |
| `/4` branch on every system | killed by the 3 frozen-system subtests |
| content check removed | killed by the content-moved test |

Not run: a domain-only mutant. Domain is a function of kind (`DOMAINS`), so comparing kind already implies the domain check.

## Part (b): revision 17 of the G2 integration design
- **I1 end 9, "judged content moved":** a latch like ends 3, 3a, 5, 7 and 8. It fires when the repaired support check fails at an admitted head where `D_k[X]` exists, and sends the item to its next iteration (Manual §5.10 (b), §8.3 step 7, catalogue §10.4).
- **I6:** the bounded-waits list is amended to match.
- **Also added:** a §5 row, a §10 interim residual, the §11 entry and the front-matter status.
- **Build owed, stated in I1:**
  - where: `Item._end_at` in `derivation/items.py`, on `/4`, returning `("9 judged content moved", k, None)`;
  - no new Admission or Dispatcher code;
  - cache `/16` to `/17`;
  - tests, mutants, and the lifecycle model.
- **Marked as proposals:** the number 9, precedence after ends 3, 3a and 5, and the L10 disclosure of the frozen systems' strand.

## Not done
- End 9 is not built.
- The text of G2 revision 11 row 3 (in `SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md`) still has the "fixed base frame" helper sentence. SD-268 (c) is realized in code only.
- No full suite, Dispatcher serve pass, bundle or push.

## Answers
1. **Material findings:**
   - Until end 9 is built, a `/4` candidate whose content really moved (the guard member) still waits silently at the Dispatcher until an integration attempt is refused on merit. This is recorded as §10's interim residual.
   - A move into another real domain (D1, D2, D4) cannot be produced on the fixture. Conformance's write-scope domain rule refuses it, even with D1 authority, because `s1` (D3) is then in the write set. So the guard is exercised only with a domain-less kind.
   - V3's old review stays current and needs no re-review, unlike I2 bullet 2's REVALIDATE wording, because the new unit is a part of composite `s1`, whose revision doesn't change. This is not a conflict.
   - Content comparison by `rev_F` also counts a semantic-declaration change, which is consistent with I2's own-unit move.
   - No agents were launched.
2. **Realized results or gate evidence:** none; I prepared no gate evidence. I ran tests and diagnostic probes on scratch fixtures only (probes are in the scratchpad, not the repository).
   - Examined: V1–V4, the guard and its control, content moved, the `/1`–`/3` split pin, and 57 neighbouring modules.
   - Not examined: the full suite; real ledgers; the same-prose retained enactment member (the check's F5); moves into a real other domain; `CONTRACT` and partition parts; item-level reviews; reviews declaring frame `X'`; a ledger adopting `/4` mid-history; performance.
3. **Variants:**
   - Predicate: 2 shapes. A prototype (raw span set, kinds per unit) and the final one (coalesced union, kinds per byte of the innermost owner). Both gave the same result on the rescope and refinement histories. I chose the final one by reasoning: overlapping part spans and nested subjects of another kind would make the prototype wrong.
   - Guard fixture: 4 routes tried — a new D1 subject under LEGACY `s1` (needs a carve-out), D3 authority carving into D1 (conformance violation), D1 authority (`s1` outside D1), and `EVIDENCE_RECORD` (selected: buildable through real owners, and the guard alone decides).
   - V4 member: a rename, my interpretation.
   - Data: histories in the lineage of the challenge's probes (PG12-Q slice 2a), with no held-out data.
