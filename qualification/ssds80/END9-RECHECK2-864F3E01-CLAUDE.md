(Verbatim record, saved by the Claude subagent recording gate-lift plan revision 221: independent same-family bounded recheck 2 of the end 9 repair. Candidate: `864f3e01` PASS (B2 closed for this build; F5 case (b) owed). Author: Claude family (Anthropic; Opus 5.5 subagent). The body below, trailing blank lines aside, is unchanged from `scratch-l9-2026-11-20/round-220/recheck2-end9-claude.md`, retained scratch that is not committed; its file names and relative links refer to that folder.)

## Bounded recheck 2 of the end 9 repair (`claude/end9` @ `864f3e01`). SSDP 7.2.1, `software-design` Review

**Verdict: PASS. B2 is closed for this build.** Case (b) stays owed: it is unestablished and disclosed, and I judge that non-blocking (item 4).

**SERIOUS CHALLENGE:** none.

### Your five questions
1. **The design's case (a) text is the history I built, and its expected ends are right.** I checked `b190d154`'s I1 text against probe P-F5:
   - **History:** `plan.aaa` is accepted while `X` is pending. Its item has the same item id, prose and fixed fields, so the two share a work key, and the same write scope. `X` writes `pkg/a.py` in `s1`, is reviewed, and is pending. `Y` writes `design.md`, inside `X`'s scope and outside `Δ(X)`, is reviewed, and integrates at `k`.
   - **`W`:** `{s1}` for `id(X)`, `{design, s1}` over `M_k(X)`.
   - **Ends:** `("9 judged content moved", k, None)` with `REVIEW(X)` stopped. Where `Y` writes inside `Δ(X)` (`pkg/sub/u.py`), end 3 at `k`.
   - **Manual:** the wording follows §5.10 (b), "in any part, plan or partition".
   - **Disclosure:** §10's same-key churn disclosure is a correct generalization of the mechanism.
   - **Residue:** fixed. The "Closes" line now says F5 case (a) is built and case (b) owed. The precedence text now says ends 1, 2 and 6 are not read per head and leaves end 7's order to A12.
2. **`SameKeyEnactment` tests that history, not a weaker proxy, and passes.**
   - It runs the real issue path, Admission and Publisher on `/4`, with the same steps and files as my probe.
   - It asserts that the two work keys are equal, that the copy plan's acceptance alone ends nothing, that `Y` is integrated, both `W` sets, and that `own_unit_moved` is empty.
   - Through `assert_ended` it checks end 9 cold and warm at `k - 1` and at `k`, with no integration attempted, `REVIEW(X)` and every `REVALIDATE` about `X` gone, and route `re-dispatch`. It also checks warm from a checkpoint before the copy plan's acceptance.
   - The end-3 control is included.
   - On my clone it passes: 2 OK.
3. **`mw` rerun myself:** each mutant in its own copy under `/tmp/claude-1000/rechk2-end9-mut/`, serially, against `SameKeyEnactment`.

| Mutant | Result |
|---|---|
| m0, no-op | 2 OK |
| mw, the repair's patch applied to my copy | killed: the case (a) test fails on its `W` assertion |
| mwp, my own variant restricting same-key integrations to `X`'s own plan (plan read from the structure's subject of the submitting result's contract unit) | killed the same way |

4. **Keeping case (b) owed is acceptable for this build, and not a blocker.**
   - End 9 adds no partition-specific code. Any same-key integration reaches it through the same `_work_changes` and `same_work_content` path, and case (a), `mw` and `mwp` now pin that path.
   - What is left in case (b) is whether a `PARTITION` can be admitted while the whole item's candidate is pending, and which end, if any, the partition itself gives that candidate. That is a question about partition and the pending candidate, which existed before end 9, not about end 9's build.
   - Without end 9 that history would strand in the old F5 way; end 9 can only end it.
   - The text discloses it and does not claim it closed.
   - Condition: it must stay a tracked owed item, with the owner or a later check building case (b) or stating why it cannot arise. Neither F5 nor SC-F-REBASE-REVIEW-1 should be reported closed for partitions until then.
5. **Nothing else is disturbed.**
   - `git diff 500994d0 864f3e01 -- orchestrator/src` is empty, so production code is unchanged.
   - `DERIVATION_VERSION` is still `ssds-derivation/18`.
   - The full module `test_phase_g_judged_content_moved` passes: 28 OK in 247 s.
   - The clone is clean.

### Status of the first check's items
- **B2: CLOSED** for this build: case (a) is specified, built and pinned; case (b) is owed and disclosed.
- **N1, B1, N2 and N4:** stay closed, as in recheck 1.

### Evidence
- Fresh read-only clone `/tmp/claude-1000/rechk2-end9` at `864f3e01`. One test job at a time, load 2.7 to 3.6.
- Mutant copies: `/tmp/claude-1000/rechk2-end9-mut/{m0,mw,mwp}`. The `mwp` generator is `/tmp/claude-1000/mutate2.py`.
- Nothing committed or pushed, no network. No real ledger was used and nothing under `~/.ssds` was touched.

### Not examined
- Case (b) by execution.
- The full suite. Production code is unchanged, so other modules are unaffected.
- Real ledgers.

### Answers
1. **Material findings:** none new. Case (a) matches the probe exactly, and both own-plan mutants are killed. Case (b) stays an owed, tracked item. I launched no agents; I used unittest and mutants only.
2. **Realized results or gate evidence:** none. This was software-only Review on scratch fixtures.
3. **More than one variant:** no analysis, model or parameter variants. The mutants m0, mw and mwp are falsification controls on code.
