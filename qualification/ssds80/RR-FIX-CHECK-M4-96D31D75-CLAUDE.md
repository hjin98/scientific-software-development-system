> **Filed check record.** Verdict: **NO-PASS**, one blocker B1 (accepted text already admits containment coverage: SD-165 C19 (a), I2, SD-268 (a); SC-RR-CONTAIN re-owned to Manual §10/§13.7); the strand confirmed; m4 discriminated. Repaired at `b753438aa4`. Candidate: `96d31d7583`. Copied verbatim from scratch below this line.

# RR-fix check of m4 closure, detailing revision 3k, SC-RR-CONTAIN (Claude, D4 same-family checker)

**Verdict: NO-PASS, one blocker (B1).** The code and cells in this delta pass, and m4 is discriminated. The blocker is in the detailing: it asks the stakeholder a question that accepted text already answers, and it names the wrong earliest owner for SC-RR-CONTAIN.

Scope of the check:
- Governing SSDP **7.2.1**. Item 163 (SD-314 to SD-317) is read as accepted authority.
- **Delta:** `claude/rr-build` `100e406b46..96d31d7583` (`6ed1283a`, `96d31d75`).
- **Workspace:** a new clone, `/tmp/claude-1000/rr-fix-check-m4`, made from the bundle. The coordinator's `/tmp/claude-1000/rr-build` was not touched.
- **Constraints kept:** read-only, nothing committed, no push, no network, `~/.ssds` untouched, and one test process at a time.
- The builder report (`RR-FIX-M4-CLAUDE.md`) was treated as data and checked against source.

## SERIOUS CHALLENGE: SC-RR-CONTAIN is real, but owned elsewhere

**The strand is real.** I tried to falsify it and could not.

**But the question the detailing puts to catalogue §4.3 is already decided by accepted text.** The question is: "must each judged-content piece carry its own `EXACT` entry, or may an `EXACT` entry on a containing unit cover it?" Accepted text says containment coverage is admissible:

- **SD-165, C19 (a)** (stakeholder record item 109, "Accept all seven"). It accepts the pending candidate's ends and waits "as I1 and I2 state", including the listed point "coverage by containment" (`qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md` about l.1120-1127).
- **Integration design I2, "Coverage reads containment"** (`workplans/active/SSDS-8.0-G2-INTEGRATION-DESIGN.md` l.675-678). This is the accepted text C19 (a) refers to: "A review's coverage of `Δ(X)` (§4.3's output entries) is read by scope containment: an output entry on a unit covers every unit of `Δ_F(X)` whose region it contains, at its recorded revision."
  - It reads catalogue §4.3's output-entry minimum explicitly.
- **SD-268 (a)** (item 145, about l.1995-1999). "the review minimum's coverage helper compare **content and containment under one structure**, as Manual §1.5, §5.10 (b), R14, RR-2, I2 and row 3 already state". This was built as `Workflow.covers_outputs` (its docstring cites SD-268 (a) and I2).
- **SD-314** (item 163) says only that judged-content entries take `EXACT`. It is silent on containment, so it does not displace the three rules above.

So the detailing's first branch ("if a per-piece entry is required, containment coverage is a second pre-existing Admission gap") is excluded by accepted authority. The §4.3 question should not go to the stakeholder.

**What remains is a conflict among accepted rules, centred on the Manual.** On an admissible all-`EXACT` history, four accepted rules interact:

1. **Catalogue §1.5 `cid`** (`orchestrator/docs/ssds-8.0-mechanism-catalogue.md` about l.282) hashes `term_kind ‖ term_args`. So a term-only rescope moves the piece's revision. Here the container's revision does not move.
2. **Manual §10, "Routes of an item obligation"** (`orchestrator/docs/ssds-8.0-architecture.md` l.821):
   - outputs "have **moved** while some current revision differs";
   - "a holding predicate is discharge";
   - re-dispatch, "drift when its outputs moved", comes only otherwise.
3. **Manual §13.7** (`orchestrator/docs/ssds-8.0-architecture.md` l.957): the item-level review "waits while a part's outputs have moved". It is "derived anew when a part integrates again".
4. **Coverage by containment** (SD-165, SD-268 (a)): the part's review is covered through the container and stays current.

The result:
- the part's predicate holds, so per Manual §10 its route is discharge, not drift;
- the item-level review waits on a re-integration that no route ever derives.

Catalogue §13.7's example, "if a later change moves `a`'s outputs, `a` reopens and is dispatched", assumes that moved outputs make the part's review non-current. Rules 1 and 4 together break that assumption for a term-only move.

- **Earliest owner: Manual §10 / §13.7** (the G1 architecture, through the stakeholder). The owners of SD-165 and SD-268 (a) are co-affected.
- **Candidate repairs** are the owner's to choose, for example:
  - read "moved" as same-work content (content and containment, as SD-268 (a) does for coverage);
  - reopen a part whose outputs moved even while its predicate holds;
  - make containment coverage hold only at the piece's own revision (this narrows SD-165/SD-268 (a));
  - accept the strand as a disclosed limitation.

Points (a) and (b) as asked:
- **(a) Coverage and admission are as the builder says.**
  - Admission's review minimum calls the same `w.covers_outputs` (`admission/engine.py` l.2060).
  - `covers_outputs` reads `_covers_judged_content` with the containment test (`workflow.py` l.1265-1281).
  - The cell admits each record through signed Admission (`self.admitted`) and asserts `covers_outputs` is true. It also asserts that every review content entry is `EXACT` after the rescope.
- **(b) The end state is stranded.** My probe (`tests/ssds/zz_probe_contain.py`, only in my clone) dumped every obligation after the rescope, for form 1 and row 2 (a):
  - the item-level `REVIEW` is `OPEN` / `ANSWERED`;
  - there is no `REREVIEW`, `REVALIDATE` or `COORDINATE`;
  - the item is `OPEN` on `item-level-review` with both parts `DISCHARGED`;
  - the only `READY` obligations are unrelated: `ACCEPT` on subjects `src` and `records`, `CONTRACT` for `plan.scope.rescope`, and five "no eligible judge" `HUMAN_ATTENTION` conditions (`attention.conditions`). None can come from an `ANSWERED` obligation.
  - The cell's `stranded()` pins only agent-held readiness, but no human-held route exists either.
  - Not examined: actions no route derives, such as a challenge, a re-partition or an amendment by the principal.

## Blocker

**B1. Detailing revision 3k misstates SC-RR-CONTAIN. Owner: the detailing author / coordinator (D3 handoff).**

Where it appears: the leading items (l.20-40), §2.1 (l.351-360), §11 item 17 (l.1261-1294) and the 3k note (l.85-89). In each, SC-RR-CONTAIN's earliest owner is given as "catalogue §4.3, through SD-314's owner", and the question is posed as open.

Accepted authority already decides that question: containment coverage is admissible (SD-165 C19 (a), I2 l.675-678, SD-268 (a)).

Repair:
- Re-owned to Manual §10 / §13.7, as above.
- State containment as decided, with these locators.
- Drop the "per-piece required" branch.
- Rewrite "m4 closed on either branch": m4 is closed by route (a). Route (b) is moot under accepted authority and can be kept only as a source note.

## m4 (question 2)

**Route (a): discriminated.** I ran only the two new classes, one process at a time:

| Run | Result |
|---|---|
| no-op (as built) | Ran 4, OK (195 s) |
| m4 mutant, `workflow.py` l.1560 changed to `if item is None:` | Ran 4, **FAILED (failures=4)** |

Under the mutant:
- both `test_rr7_m4_contained_output_moved_by_a_rescope` cells fail at the no-`REREVIEW` assertion (a `REREVIEW` is derived);
- both `test_row2a_strand_after_a_contained_move` cells fail with `['REVALIDATE'] != []`.

The builder's full-module mutant log (`rr-fix-m4-evidence/m4-mutant-full2.log`) agrees: exactly 8 failures (the `ContainedMove4` and `CoveredMove4` classes at both schemas), out of 127 run with 1 skipped. I read it and did not rerun it.

**Route (b): sound within its claim limits, but moot under B1.** I checked the five steps against source:
- the review term is unconditional in `predicate_terms` (`items.py` l.903-905);
- `EXACT` is never covered by an equivalence (catalogue §4.4);
- the item-level obligation needs no part to be `OPEN` (`items.py` l.1324; the route).

Its stated limits (rebase revert, a narrowing share scope, mode-only retention) are disclosed.

## Detailing 3k (question 3)

Apart from B1, the 3k text matches SD-314 to SD-317:
- **SD-314:** the class gap is recorded for the D4 Admission owner, and `CoveredMove4` is relabelled.
- **SD-315:** option (c) at `75d90541` is decided. That commit contains the two-pass rule (`eeadd9b54` is its ancestor). Source changed since then only in docstrings.
- **SD-316:** the stops are accepted with their limits (§7.1 l.721-796).
- **SD-317:** recorded for the owner and undecided (§7.1 l.742, item 18).

No residual "provisional", "recommended" or "pending SD-313" wording remains for the decided items:
- in `src/` and the A-8 test docstrings, the only hits are unrelated (`recommended_next_stage`, protocol resources);
- in the detailing, only l.144 (the 3i history note) remains, and l.67 says such history notes now read as decided.

## The three required answers

1. **Material findings.**
   - SERIOUS CHALLENGE SC-RR-CONTAIN: the strand is real. But its §4.3 question is already decided by accepted text (containment is admissible: SD-165 C19 (a), I2 l.675-678, SD-268 (a)). The remaining conflict belongs to Manual §10 / §13.7. This is blocker B1 against the 3k detailing.
   - m4 is discriminated by the new cells; the no-op passes and the mutant fails 4 of 4.
   - Route (b) is sound within its limits, but moot.
   - SD-314 to SD-317 are otherwise applied accurately, with no residual provisional wording.
   - No agents were launched.
   - Outside my own runs, the scratchpad already held `mut7/onepass` before this check. I did not use it.
2. **Realized results:** yes, as review evidence.
   - **Examined:**
     - the delta;
     - the coverage, Admission minimum and C3 source;
     - the item predicate;
     - accepted authority: Manual §10 and §13.7, catalogue §1.5, §4.3, §4.4 and §13.7, integration design I2, and SD-165, SD-268 and SD-314 to SD-317;
     - the two new classes, both as built and under m4;
     - an obligation-dump probe for form 1 and row 2 (a), at schema 1 only;
     - the builder's full-module mutant log;
     - the detailing sections listed in question 3.
   - **Not examined:**
     - the full `test_rereview_build` and the full suite (neither rerun);
     - the probe at schema 2;
     - routes no rule derives (challenges, re-partition, amendments);
     - other moves of a contained piece that leave its container's revision unchanged;
     - G2 register rows beyond the rows the detailing cites.
3. **Variants:** yes, as checks only; no variant was selected.
   - Two source variants: as built, and the m4 mutant (one line). The criterion was to falsify the claimed discrimination.
   - One read-only probe module, added to my clone only.
   - Data: the repository fixtures only; no held-out set.
   - Lineage: all from clone `96d31d75`. The mutant is in `/tmp/claude-1000/s/893777197565/scratchpad/mut7/m4`, and logs are in `/tmp/claude-1000/s/893777197565/scratchpad/runs7/`.
