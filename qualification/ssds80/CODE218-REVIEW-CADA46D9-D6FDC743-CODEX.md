(Verbatim record, saved by the Claude subagent recording gate-lift plan revision 219: cross-family code Review of SD-264 and SD-268. Candidate: candidate 1 `cada46d9` (SD-264) PASS; candidate 2 `d6fdc743` (SD-268 (a)/(c) and design revision 17) PASS; end 9 not built. Author: GPT family (Codex, engaged as `gpt-6.1-sol`; the record states the runtime does not attest the exact model). The body below, trailing blank lines aside, is unchanged from `scratch-l9-2026-11-20/round-218/review-code-218-codex.md`, retained scratch that is not committed; its file names and relative links refer to that folder. Its links `review-code-codex/<file>` resolve to the sibling folder `CODE218-REVIEW-CADA46D9-D6FDC743-CODEX/<file>`, copied unchanged (its `SHA256SUMS.json` verifies). Since plan revision 232, `test_review_c1.py` in that folder is `test_review_c1.py.txt`, bytes unchanged; see `ARCHIVED-PROBES.md`.)

# Round 218 — independent GPT-family code Review

## SERIOUS CHALLENGE

None found in the bounded review. The broad composite-content guard reach remains the stakeholder's pending interpretation question; this Review does not decide it.

## Verdicts and blockers

- **Candidate 1 — PASS:** SD-264 at `cada46d96efcf1368c8d7d1617e7d452453603be` (`claude/f-7bii-r1`). No blocking D4 failure found.
- **Candidate 2 — PASS:** SD-268 (a)/(c) code and revision-17 design text at `d6fdc743fcfec53c9a9d7569ea6940f5f275416b` (`claude/f-rebase-repair`). No blocking D4 failure or defect in the scoped design amendment found. End 9 is **not built**; this verdict does not claim otherwise.

These are technical Review verdicts for the named deltas, not merged-candidate qualification, stakeholder ratification, phase/gate closure, production qualification, or authorization to use a real ledger. Existing unexecuted gate-bound cells remain blocking at their governing acceptance boundary under SD-265.

## Reviewer, identity and authority

Reviewer: current Codex session, GPT family, independent of candidate authorship; no agents launched. The engagement requests `gpt-6.1-sol`; this session does not expose an independently verifiable exact runtime model identifier, so this record **does not attest that specific model identity**. Independence is bounded by shared fixtures, interpreter, Git implementation, semantic owners and test oracles. Earlier Claude conclusions were treated as hypotheses/evidence and checked against the source, not adopted as authority.

Governing SSDP: **7.2.1**, using `software-design` for independent implementation Review. Common base: `537548603cebb897564b3c24d30dfec1d3d0ced5` (`claude/round-218`, gate-lift plan revision 218). Governing decisions: stakeholder record item 145, SD-264 and SD-268; Manual §1.5, §5.7, §5.10(b), §8.3 step 7 and §21.6; catalogue §10.4; integration design I1/I2/I6; detailing 7b-ii-R9/T21. Frozen-system constraints remain 7a-R1/SD-229.

The [bindings manifest](review-code-codex/bindings.json) records full commit identities, Git blobs and SHA-256 for the six named owner documents at base and both candidates. [Source hashes](review-code-codex/source-hashes.json) bind the principal executable owners. Both clones remained clean at their pinned tips: `/tmp/codex-review-code-218-1` and `/tmp/codex-review-code-218-2`.

## Candidate 1 — reconstructed behavior and falsification

**Old systems:** the fold's new strict invocation is guarded by `ruleset == CUTOVER_RULESET` in `History._fold`. On `/1`–`/3`, `carrier_deltas.mismatches` is read after folding and exported through `replay_mismatches`; it does not feed a derivation premise. The tests compare complete checkpoint bodies and the specified S3 projection before/after reporting and verify that recorded forged membership still folds. This establishes the tested report-only split, not universal equivalence of every possible historical ledger.

**Strict `/4`:** held carriers and same-entry carriers compare the complete recorded list with `integration_fields`' list, including empty/dropped and injected lists. A targetless carrier can supply no membership change. No-carrier/identity corruption remains with R97/R116; this patch does not claim a new detector for those cases. Genuine held, merge-branch, one-request and human integrations passed the new module, including its cold/warm cases.

**Pre-trial:** I traced Admission's `_one_request` and final writer: `_one.pretrial` is the records-only trial at `B_n`; the final entry takes its effect from `integration_frame`/`integration_fields`. Replay reconstructs that prefix, keeps entry-local records/objects/refusals, removes the effect, resumes at `k-1`, and supplies the human-carrier pair where applicable. Its own entry cannot recurse into an integration comparison because `integrates` is null and deltas empty. This is independent source reconstruction backed by genuine Admission controls; it is not a claim that all pre-trial-derived fields were compared byte-for-byte.

**Outcome versus §5.7:** no contradiction found. §5.7 specifies integrity halt for syntactic/schema/entry-shape corruption. R9/T21 explicitly assigns `Undecidable` to manufactured shape-valid semantic violations, with the earlier prefix readable. The new delta mismatch follows that distinction.

**Independent negative:** I changed only one same-entry delta's `source` from `AUTHORED` to `ADOPTED`, leaving its key, value and list length unchanged, on host-signed scratch histories. `/1` folded the recorded structure and reported the exact genuine expected list; `/4` became `Undecidable` at position 6. This discriminates provenance-sensitive equality from key/value-only or length-only comparisons. The production comparison was not replaced.

**Cost:** the added same-entry construction serializes/resumes prefix metadata and folds one records-only entry; it does not replay genesis recursively. Added metadata copying is linear in the prefix size per same-entry integration, plus existing carrier/frame queries. Across many such entries it can accumulate quadratically in history length. The report is memoized per History, but a fresh History pays again. This is structural reasoning, not a production cost measurement or resource qualification.

## Candidate 2 — reconstructed behavior and falsification

The support check compares candidate versus integrated revisions under the same structure `F`, compares original versus recomputed coverage on the same `tree(C)`, checks ownership kind/domain there and across trees, and reads deleted content on `tree(B)`. Across trees `_term_runs` follows `TreeView.content`/`cid`: resolutions in declared term order, rather than file offsets or coalesced span indices. Equality of the revisions first constrains each term's normalized content; the guard then compares its kind/domain runs. Entry modes and semantic declarations remain in the revision owner. I found no surviving escape or additional placement refusal in this inspection.

Admission's `review_codes` and Dispatcher's `integration_due` consume the same `supports_integration` check. Coverage is bound to the review's admission position and the system in force there; the frozen branch remains separate. A literal content entry for every fixed piece of W still satisfies the minimum; otherwise coverage uses the admitted frame and recomputed W after the sameness check. Admissibility of a review and support for a later integration remain separate claims.

The module passed its genuine integrations, changed-content and changed-kind refusals, anchor-only-at-integrated-state guard, deleted-content cases, coalescing in both directions, heading reorders, renewed coverage and frozen-system controls.

**Independent placement:** I built a signed history with a top-level D3 unit scoped by two Python-symbol terms. X edits the middle of the second function; the head moves the first function after it. The merge exists, no own unit moved, candidate/integrated revisions agree, support is `[True]`, Dispatcher has no unmet integration term, and real Admission accepts. This extends the heading-placement evidence to symbol resolution without changing the guard or substituting its consumer.

**Design text:** I1's end 9 and I6's bounded-wait amendment express SD-268(b)'s next iteration when the repaired check fails. Its latch, `/4` scope and interim unbounded wait are explicit. Precedence among simultaneous ends, CONTRACT propagation and frozen-system disclosure choices are visibly proposals. The text states the build is owed and not authorized by this revision. Its composite reach is explicitly the reading taken, for the owner to confirm; neither code nor text presents confirmation as obtained. The design-only PASS does not implement the latch or eliminate the interim wait.

## Notes and retained decisions

1. **Stakeholder/semantic owner:** retain N1's broad guard reach over every byte of judged composite W, including bytes X never wrote, with its churn consequence. No narrowing or ratification here.
2. **Trust owner, R116:** identity/readback corruption raises integrity machinery, while the new semantic delta violation follows existing `Undecidable` behavior without that recovery/CRITICAL route. This inherited distinction is disclosed, not adjudicated here.
3. **D4 test hardening:** the module does not independently pin cross-tree ownership changes over an untouched file inside a judged composite. The final Claude recheck reports P2a executing that case successfully. I reused that as reported supplementary evidence, inspected the generic per-term implementation, and did not rerun P2a or its suggested narrowed-to-changed-paths mutant. No actual narrowing defect was found.
4. **L10 owner:** actual old-ledger comparability, diagnostic exposure, fresh-history reporting cost and the frozen systems' strands still need their scoped disclosure/measurement. No real-ledger claim is made here.
5. **Integration owner:** both isolated branches use derivation cache `/16`; the handoff's merged `/17` remains outside scope. Earlier scratch `/16` builds are not interchangeable evidence. No cache was read from the real ledger.

## Executed evidence and execution deviation

All completed tests used `/tmp/claude-1000/ssds-runtime-20261115/bin/python -B -m unittest`, from the respective clone's `orchestrator/`, with `PYTHONPATH=src` (plus the review scratch path for probe imports). One test job at a time; no full suite and no product mutants.

| Run | Result | Raw record |
| --- | --- | --- |
| Candidate 1 new module `tests.ssds.test_sd264_ordinary_deltas` | 11 tests OK, 141.395 s | [log](review-code-codex/candidate-1-tests.log) |
| Candidate 2 new module `tests.ssds.test_phase_g_judged_content_one_structure` | 19 tests OK, 335.643 s | [log](review-code-codex/candidate-2-tests.log) |
| Reviewer `test_review_c1` | 1 test, two systems, OK, 4.884 s | [probe](review-code-codex/test_review_c1.py), [log](review-code-codex/candidate-1-source-probe.log) |
| Reviewer `test_review_c2` | 1 test OK, 7.453 s | [probe](review-code-codex/test_review_c2.py), [log](review-code-codex/candidate-2-symbol-probe.log) |
| `git diff --check` for each complete base-to-candidate delta | clean | executed directly |

**Reviewer execution error:** the first C1 probe was launched before acting on a one-minute load of 33.11, contrary to the handoff's threshold. I immediately interrupted it (exit 130). Its `/1` subcase had printed a successful observation; `/4` and test completion were interrupted. [Aborted raw record](review-code-codex/candidate-1-source-probe-aborted.log) is retained, not counted as a pass. I waited as load fell through 31.12, 22.48 and 17.37, then restarted with an atomic launch guard rejecting a one-minute average above 16. Completed-run start averages were 7.11, 14.02, 14.02 and 12.36 respectively. The candidate and probe code did not change in response to that abort.

No network attempts, push, main-repository commit, candidate edits, or real-ledger operations. Pre-existing main-checkout untracked files were preserved. Test fixtures use temporary repositories/ledgers. The [checkpoint](review-code-codex/CHECKPOINT.md) records the execution lineage.

## Reused evidence, impact and coverage limits

Read the scoped author repair records and independent Claude checks/rechecks, especially `recheck-f-7bii-r1-claude.md`, `CLAUDE-F-7BII-R1-REPAIR-2.md`, `CLAUDE-F-REBASE-REVIEW-1-REPAIR-4.md` and `recheck-3-f-rebase-repair-claude.md`. Their reported neighboring-module regressions and mutant outcomes supplement this Review; they are **not reruns by this reviewer**. Earlier C1 evidence at `8185f955` is bounded to executable behavior preserved through the final documentation/test additions; final new-module execution was against `cada46d9`. The final C2 independent recheck binds `d6fdc743`.

Historical intake and independently resolved main-line accepted PEM are recorded in [HAS.md](review-code-codex/HAS.md). The accepted publication is `af02a1ac` / blob `e389eea6`, with UNINITIALIZED local historical coverage; the branches' foreign protocol-project PEM is not composed as an SSDS overlay. No absence-of-history inference or memory-derived authority is used. Personal historical notes supplied orientation only; all decision-bearing candidate/owner identities were resolved currently.

**Not examined/executed here:** full suites, all neighboring modules, merged `/17`, real ledgers, production cost, all possible signed corrupt histories, new product mutants, same-entry merge geometry across every old system, declared frame-X′ permutations, mid-history `/4` adoption, CONTRACT/partition paths, real D1/D2/D4 domain-transfer paths, and retained same-prose enactment F5. End 9's liveness/latch tests await its later build. Existing gate-bound expected failures remain unresolved. These limits prevent broader closure claims; no unexecuted check is represented as passing.

The bounded Challenge pass also looked beyond the new test matrix: corruption versus semantic replay outcomes; pre-trial recursion/owner substitution; content identity versus spatial position; and a locally accepted review that cannot support integration. No new architectural contradiction survived. The last case is the expressly disclosed interim until end 9 is built.

## Three required answers

1. **Material findings, including tools/agents:** no new blocker or Serious Challenge. Material retained matters are N1's pending reach interpretation, R116's trust/recovery distinction, the supplementary cross-tree test gap, production-cost/disclosure limits and the reviewer's aborted high-load launch. No scientific finding. No agents launched; tools produced the records listed above.
2. **Realized results or gate evidence / null envelope:** this produced engineering Review evidence on synthetic signed fixtures, not realized scientific results or a human scientific gate package. Examined: the two code deltas, named owner passages, relevant production consumers, two new modules, two independent probes, and specified historical repair evidence. Material unexamined areas are listed above. No scientific data, observables, uncertainty estimates, real-ledger outcomes or stakeholder decisions were created or qualified; technical PASS cannot serve as their null or acceptance.
3. **Variants, count, selection, data and lineage:** two immutable product candidates, selected by the task, both reviewed independently against the common base; no best survivor selected. Zero reviewer product mutants. Two reviewer probe designs produced three intended system/scenario histories (C1 `/1` and `/4`; C2 symbol reorder); 32 completed unittest methods total across four successful serial runs. One additional C1 attempt was aborted for load and then repeated unchanged, so it is not an independent variant or evidence replicate. Probe construction was refined before execution; no candidate/fixture was repaired after a product failure. Data are existing synthetic signed-fixture lineage plus the disclosed source-only alteration and symbol placement; no held-out population or scientific dataset. Earlier author/reviewer searches include V1–V4 and repaired B1/B3/B4 constructions and the recorded mutants; their exhaustive trial count and undisclosed selection history are unknown. Local counts do not describe that whole search, and repeated runs/overlapping histories are not independent corroboration.
