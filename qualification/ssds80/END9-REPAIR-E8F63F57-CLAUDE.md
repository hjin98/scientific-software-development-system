(Verbatim record, saved by the Claude subagent recording gate-lift plan revision 221: author report: end 9 repair round 1 (integration design revision 18; B1, N1, N2, N4). Candidate: `claude/end9` commits `bafc2e70`, `e8f63f57` above `500994d0`. Author: Claude family (Anthropic; Opus 5.5 subagent). The body below, trailing blank lines aside, is unchanged from `scratch-l9-2026-11-20/round-220/CLAUDE-REPAIR-END9-1.md`, retained scratch that is not committed; its file names and relative links refer to that folder.)

## Repair round 1 of the end 9 build (SSDP 7.2.1; `software-design` for revision 18, then `software-implementation` for the tests)

The end 9 code as built is correct; the repair needed no production change. Revision 18 now states end 9's precedence and its `CONTRACT` member's expected end, and the new tests kill both of the check's surviving mutants. B2 (F5) stays open.

### SERIOUS CHALLENGE and open questions
- **No SERIOUS CHALLENGE.**
- **Open question: the F5 member (B2).** Its record does not name a reachable history, so revision 18 keeps the member owed and gives the reason (below). The design owner, or the next check, must name that history or drop the member.

### Commits
On `claude/end9` in `/tmp/claude-1000/end9-r1`, from `500994d0`. Not pushed. Author is hjin98 with the noreply address, and both commits carry the trailer.
- `bafc2e70`: design revision 18.
- `e8f63f57`: the tests.

`DERIVATION_VERSION` is unchanged at `/18`, because no derivation behaviour changed.

### Files changed
- `workplans/active/SSDS-8.0-G2-INTEGRATION-DESIGN.md`:
  - the status line;
  - I1: the reach, the precedence, the freeze rule, the build heading, the `CONTRACT` expected end, the tests, the mutants and the F5 paragraph;
  - §10's reach disclosure;
  - a new history entry for revision 18.
- `orchestrator/tests/ssds/test_phase_g_judged_content_moved.py`: the module docstring, plus three new classes, `Precedence`, `FreezeAndCarve` and `ContractMember`. The last runs on a new `/4` port of the L7f `ContractLedger` (real Admission and Publisher, as `test_sd264_ordinary_deltas` ports the principal).

### Blockers and notes
- **N1, precedence: closed.**
  - The text does support reading end 9 last. Revision 18 states the order: after 3a (a freeze that can no longer lift included), 3, 5, 8 and 4, with a `CONTRACT` candidate's added ends counted as end 4.
  - The reason given: end 4's routes key decisions (R39's `COORDINATE`, a spent revalidation budget), while end 9 keys none. P5 showed that putting end 9 first pre-empts them. Against end 8 only the label changes.
  - The order is still marked a proposal, because SD-268 (b) decides no order.
- **B1, the `CONTRACT` member: closed** (what the fixture showed is below).
  - The expected end is stated from the built member, and revision 17's test line is corrected.
  - I12's adoption of end 9 stays a proposal for its owner, marked as such.
- **B2, the F5 member: open, owed with its reason.**
  - What the record determines: `W` over `M_k(X)` reads the same-work-key integrations through `k` (`_work_changes`). So a same-key integration after `X`'s base fails content check 1, and end 9 fires there unless an earlier end holds.
  - What is missing is a reachable history giving such an integration while `X` is pending:
    - `X`'s own obligation cannot supply one (only its latest candidate is pending, and end 1 refuses a re-enactment).
    - By my reading, sibling partition parts cannot either: their write scopes are pairwise disjoint and `W` is filtered by `X`'s own share's scope.
    - Two cases remain unestablished: another item with the same id, prose and fixed fields and an overlapping scope, or the whole item's candidate across a `PARTITION`.
- **N2: closed.** End 9 is stated as not read under a freeze, and the freeze-plus-carve test kills `mb`.
- **N4: closed.**
  - I1's reach and §10 now cite SD-274: option A decided, B possible later.
  - The "Build owed ... not authorized" heading is replaced, since end 9 is now built.
  - The status line's citation of record item 146 is kept; it still merges with `claude/round-220`.
  - The gate-lift plan's `/17` reference is outside this scope and was not touched.

### What the `CONTRACT` fixture showed
- **Setup:** the plan has two items without a contract and a `## Notes` section owned by `plan.work` itself.
  - `X` is the first item's `CONTRACT` candidate (case C, so pending). It writes that item's contract and the notes, and is reviewed. Its `W` is `{plan.work, plan.work.item}`.
  - A foreign push cannot change structure on `/4` (it was absorbed, but no unit appeared). So the carve is the second item's clean one-request `CONTRACT` integration, which declares `k2` as an `EVIDENCE_RECORD` subject, part of `plan.work`, over `Notes`.
- **Result:** the recorded end is **`9 judged content moved`** at the carve's position.
  - No end 4 of the candidate's own fires there: `_iteration_end` at `k` is `None`, because the carve keeps every revision named in the result's and the review's basis.
  - No own-unit move, and no end 5.
  - `CONTRACT` is `READY` again, and its next task's one-request integration is admitted.
- **Controls:**
  - a `k2` of the plan's own kind leaves `X` pending, and `X` then integrates;
  - a forced tie with its own "4 review lost" records that end 4.

### Mutants
Each ran serially in its own copy under `/tmp/claude-1000/end9-r1-mut/`, against the repaired module. The `ma` source is byte-identical to the check's, and `mb` was copied from the check's tree.

| Mutant | Result |
|---|---|
| m0, no-op | OK, 26 tests |
| ma, end 9 read before ends 8 and 4 | killed, 3 failures: `Precedence` end-4 tie, `Precedence` end-8 tie, `ContractMember` end-4 tie |
| mb, end 9 read under a freeze | killed, 4 failures: `FreezeAndCarve`, cold and at checkpoints 10 and 11, plus the lift assertion |

### Tests run
Load stayed below 2.5 throughout, one job at a time.
- New module before committing: the three new classes, 6 OK; then the full module, **26 OK** (225.8 s).
- `tests.ssds.test_fitness`: **35 OK**.
- No other module imports what changed. Production code is unchanged.

### Not done
- The F5 member (owed, as above).
- A natural, unmocked same-head tie of end 9 with end 4 or end 8. Both ties are forced at their owner, and the description says so. The freeze test's lift does give a natural tie of end 3 with end 9, and end 3 is recorded.
- In the freeze member, end 9 itself does not fire after the lift, because end 3 is recorded first: both the head and `X` changed the manifest.
- The full suite, the lifecycle model and real ledgers.
- The new module has one 122-character line (line 465). I left it so the mutant runs match the committed file exactly.

### Answers
1. **Material findings:**
   - no production defect;
   - B2 stays open with the stated gap;
   - on `/4` an absorbed foreign push does not change structure, so the `CONTRACT` carve has to come from a principal's integration.
   I launched no agents; I used unittest, mocks and mutants only.
2. **Realized results or gate evidence:** none. This was software-only work on signed scratch fixtures under TMPDIR; no real ledger was touched and `~/.ssds` is untouched.
3. **More than one variant:** no analysis, model or parameter variants were evaluated. The mutants (m0, ma, mb), the carve kinds (`EVIDENCE_RECORD` against same-kind) and the forced ties are falsification controls on code, not result variants. The probe file was deleted and never committed.
