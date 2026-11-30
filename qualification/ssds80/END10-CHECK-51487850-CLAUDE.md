<!-- Record, verbatim apart from stripped trailing whitespace: Claude check of 51487850; source scratch-l9-2026-11-20/7b0-slice2/check-51487850-claude.md. -->

# Cross-family check of `51487850` (integration design revision 19: SD-282 carried through, end 10 detailed)

**No SERIOUS CHALLENGE.**

**Verdict: NO-PASS** (B1 only). The rest of the detailing is sound.

Asserter: Claude (AI), Claude-family reviewer, Independent Review stance. Governing protocol: SSDP 7.2.1.
- Candidate: `514878507a4c8d9f4923396cb4002e9fb6065f1f` on `codex/end10-detail` in `/tmp/codex-end10`, base `a80a8577`.
- Design blob: `aa925882145cd2125c33e747b2faf4f5de75be0d`, checked with `git hash-object`.
- Authority: SD-282 (stakeholder record item 149, at `a80a8577`).
- The author's `CODEX-END10-DETAIL.md`, the handoff and the repository were read as data.

## B1. End 10 as detailed misses a whole candidate admitted after the partition

**Locator.** I1, "End 10: historical latch and build contract", bullet "Event and owner": "For each admitted position
`k` from `x`'s admission onward … The qualifying record was admitted at `k` … `p` is the first such position while
`X` has not ended." Item 10 of the end list and the §6 and §10 restatements say the same.

**Falsification (executed).** My scratch variant `/tmp/claude-1000/end10-check/late_whole.py` runs on the clone at
`a80a8577`. It uses the same signed fixture family, real Admission and real derivation, with no owner mocked:
1. `Z` integrates (7).
2. A second human admits an out-of-scope `NO_PASS` of `Z` (8). This opens the record-keyed decision; the route is
   `COORDINATE:finding:…`.
3. A whole-item task `T` is issued.
4. The principal's `PARTITION` is admitted (9).
5. `T`'s result `X2` is then admitted at **10**: ACCEPT, no reasons, nothing refused.
6. Result: `X2` is **pending** in the partitioned item. `candidate_end` is `None`, the route is
   `partitioned:<PARTITION id>`, `REVIEW(X2)` is **READY**, and `integration_due` is unmet `("review", "predicate")`.

No Admission rule refuses a whole-item result because its item is partitioned. `Legality._task_codes` and
`request_codes` check only that the obligation is still derived, and the whole obligation survives as the composite. So
`X2` sits in exactly the window SD-282 closed:
- it can never be integrated;
- its review, revalidation, frame evidence and check work stay live;
- the window has no bound if the parts stall.

The end-10 scan starts at `x2`'s own admission (10). The partition was admitted at 9, so no `k` qualifies and end 10
never fires. The detail's own claim, that `pending(X)` is absent from the partition on and no whole-item work stays
live while execution remains partitioned, is false for this candidate.

**Fidelity limit.** The fixture issues `T` while the route is `COORDINATE:finding`, where a real Dispatcher would issue
nothing. A real path is a task already in flight when the objection and partition arrive. For example: a drift
re-dispatch of the whole item is in flight, a human's out-of-scope `NO_PASS` of the integrated enactment arrives
(never-lost), and the principal partitions. I did not construct that path. Admission's acceptance of the late result
does not depend on when the task was issued, so the gap does not depend on that path.

**Authority.**
- SD-282's purpose: "no further whole-item task is dispatched"; the partition route and the parts govern.
- I1's latch purpose, which the revision itself restates: "no candidate waits on an integration Admission must refuse".
- The detail's own "Consumers" bullet.

SD-282's words, "ends the whole item's pending candidate at the partition's position", do not name a candidate that
first becomes pending after the partition. So the design owes an explicit rule for it. A test that only partitions an
already-pending `X` would miss this.

**Minimal repair** (one rule, one test, one mutant):
- State in I1 that end 10 also holds when `x` is admitted while a counted, lint-valid whole-item `PARTITION` is in force
  in the historical state at `x`'s admission. The end then records `("10 execution partitioned", x's position,
  partition_record_id)`, the first position at which both hold.
- Add a signed real-Admission case: a whole task in flight across the partition, its result admitted after `p`, ended
  at its own admission, with no `REVIEW(X2)`.
- Add a mutant: the scan starts only at partitions admitted at or after `x`.

Alternatively, an Admission refusal of whole-item results while the item is partitioned would mirror catalogue §13.7's
superseded-part rule ("rejected at step 7 (its bound obligation is no longer required)"). That changes Admission and its
codes, and it may need catalogue text. The latch extension is the smaller repair.

The end position differs from SD-282's literal "the partition's position". The coordinator should therefore record the
extension as SD-282's reading, or put it to the stakeholder as a confirmation. I recommend recording it as a reading:
it serves SD-282's stated outcome and changes no other behaviour.

## Checks requested

### (1) A stated as decided everywhere; revision 18 unchanged; SD-282 stated faithfully: yes

A is stated as decided in every place it was open:
- the banner;
- I1 item 10;
- the "Partition window: decided, build owed" paragraph, which replaces the open exception;
- I1 case (b), now historical as-built evidence, with end 10 the expected end;
- the Tests, Mutants and Models bullets;
- the "Closes" line ("case (b)'s lifecycle choice is closed by SD-282");
- §5's new row;
- §6, where A is accepted and B and A′ are kept as history;
- §10, where the window is an as-built residual until the build is qualified;
- §11.

None of the diff's removed lines touches SD-278's three points:
- the precedence bullet is intact;
- the `CONTRACT` inheritance and end-9 `CONTRACT` build block are intact;
- the end-3 freeze text in end 3 is intact.

The author's region-preservation list agrees with my reading of the diff.

What is kept and what stops matches SD-282:
- kept: the partition route, required parts, retained work, objections, the item-level review;
- not done: dispatching any further whole-item task;
- given up: the reuse case B kept.

The detail's additions are consequences of the accepted revision 19 option A text, which SD-282 accepted. They are:
- end 10 under a live freeze (the accepted §6 A text: "ends at `p` even then");
- no revival after an R1 invalidation;
- the `REFUSED` adverse review kept.

They add nothing SD-282 excludes. See N1 for edits to older accepted sentences.

### (2) End 10 is realizable and coherent against `a80a8577`, apart from B1

- **Order.** `PendingReading._end_at` reads, at each position:
  1. 3a (unreadable, conflict or ill-formed, or a non-liftable freeze);
  2. 3 (`elif` when not frozen);
  3. 5 (only when the frame exists);
  4. 8;
  5. 4 (`_iteration_end`, which includes I12's `_extra_end`);
  6. 9 (only when nothing else is found and the frame exists).

  Placing 10 after 4 and before 9, read without a frame, is a local insertion. It keeps SD-278's "end 9 last", and 3a
  still wins at the same position.
- **Record.** `Partition.decision` is the record id (`partition_spec` builds `Partition(rid, …)`, and the route reads
  `self.partition.decision`), as the detail says.
- **Historical latch, without recursion.**
  - `_iteration_end` already reads `Workflow.historical(h, k)` through `_holder_at`.
  - `ItemObligation.partitions` reaches `_record_partitions`, then `_record_decisions(answered=True,
    identities=True)`. The `identities` path explicitly avoids reading `candidate_end`.
  - So a historical partition read at `k` needs no pending, route or end of the same candidate, and the detail's
    "must not depend recursively" can be met.
  - Reading validity at `p`, not through today's `partition`, is right: under SD-175, `partition` becomes `None` after
    an invalidating R1.
- **Consumers.** Every consumer the detail names stops on `pending is None`:
  - `Workflow._result_revalidations`, `_review_revalidations` and `_frame_evidence` loop over `item.pending`;
  - `frame_evidence_population` returns `None` for a non-pending transformation;
  - `CheckExecutor.runs` skips `pending is None`;
  - `integration_due` names `pending`.

  So "pending absent at `p`" stops them with no consumer-side filter, as the detail intends. What continues is not keyed
  on the whole candidate's pending state: `_composite_route`, the parts, the item-level review, and `REFUSED` retention
  under catalogue §10.4.
- **Reach.** Whole item only (`share is None`), and not `ContractCandidate`. This is realizable through a whole-holder
  hook, as `_extra_end` is for `CONTRACT`.
- **Composition at later heads.** `candidate_end` returns the first position's end, so a later part integration cannot
  replace end 10 with end 3 or 9. This is the existing latch mechanism.
- **`/1`–`/3`.** No end 10, with the as-built window kept and disclosed (I6, §10). This is consistent with 7a-R1 and
  SD-229.
- **Cache.** `DERIVATION_VERSION = "ssds-derivation/19"` in `derivation/history.py`. Requiring the next unused identity
  after merge, without reserving one while slice 2a is concurrent, is correct.

### (3) The build qualification is enough once B1's case is added

- Six owned case groups, with expected values written from SD-282 and I1, not from the code's output:
  1. at `p`, with unreviewed and reviewed `X` and negative controls;
  2. later heads, re-partition, R1 invalidation with `X` otherwise viable (so the latch is distinguished from A′), R2,
     and completion;
  3. order and freeze, including ties;
  4. consumers, positive before and absent after, with controls against blanket suppression;
  5. Admission races, with exact code sets;
  6. history, cache and compatibility, with `/1`–`/3` pinned.
- The docstring correction is listed.
- Mutants: 12, each tied to a discriminating assertion. A′ is one of them.
- Model: a `lifecycle_l4.py`/`cases_gl_l4m.py` partition event with provenance, and an integration-admissibility oracle
  kept separate from readiness. The as-built window is a refuted reading. Enumeration coverage is reported, and an
  independent recheck follows.
- The positive frame-evidence and check-run routes stay explicit blocking build tests (case 4), and the design says the
  earlier empty population, code reading and model do not cover them.
- Missing: the in-flight whole-result case and its mutant (B1).

### (4) My notes N1–N5 from `recheck-0d706e50-claude.md` are answered

| Note | Disposition |
|---|---|
| N1 | A′ is named and rejected in §6 on I1's latch rationale (two live candidates, as I1's end-3 "Reads" bullet rejects revival), and it is a mutant |
| N2 | The Manual and catalogue cost is "if any: none identified", with ends 7 and 8 as precedent and a route back to the owner if a conflict appears |
| N3 | SD-175 is cited beside C27(a), in I1's scope caveat and in §6, and B's reuse case is narrowed as I asked |
| N4 | Owners are roles the coordinator assigns |
| N5 | The positive routes are blocking build tests |

### (5) No Manual or catalogue text is owed; I agree

End 10 is a design-only latch like ends 7 and 8. Catalogue §10.4's pending-candidate definition is already refined by
I1's ends, and §13.7 says nothing about the whole item's candidate. The exception is B1's alternative repair: an
Admission refusal of whole results under a partition would change step 7's codes and would then owe catalogue §8.3
and §8.4 text. The latch extension owes none.

## Notes (non-blocking)

- **N1. Accepted sentences outside SD-278's points were rewritten, but §11 lists only the main changes.** Two older
  sentences were reworded:
  - The latch paragraph's "Admission reads the same latches at step 7 … nothing is admitted for a candidate derivation
    has ended (check N14)" (revision 17 and 18 text) now reads "the same pending state … no ended candidate integrates
    … Never-lost records … remain subject to their own admission rules".
  - The I6 `/4` bound sentence ("that is, while the support check has held …") was also reworded.

  The narrowing is probably needed: end 10's "in-flight returns meet ordinary Admission rules" would otherwise conflict
  with "nothing is admitted". The I6 rewording corrects an imprecise "that is". But both change accepted claims, and §11
  should list them as changes with that reason. I did not check whether the old N14 claim held as built for ends 3 to 9.
- **N2. "If more than one qualifies in one entry, use the existing `(position, record id)` ordering's first record."** I
  did not verify that `_discover` orders partitions this way; the build should pin it.
- **N3. Load.** The one-minute load was 15.65 when I started my one run. I ran it anyway, as a single process. I record
  it here, not as a reason the run is invalid.

## What I ran

| Run | What | Result |
|---|---|---|
| R1 | `late_whole.py` (above), from `/tmp/codex-end10/orchestrator` with `PYTHONPATH=src -B` and the pinned interpreter; `cat /proc/loadavg` first (`15.65 14.62 10.15`) | exit 0. `Z` 7, adverse 8, route `COORDINATE:finding:…`; `PARTITION` ACCEPT at 9; late whole result ACCEPT at 10; then `pending` true, `end` None, route `partitioned:…`, `REVIEW(X2)` READY, due unmet `("review", "predicate")` |
| — | `git -C /tmp/codex-end10 diff --check a80a8577..HEAD` | exit 0, no output |
| — | the clone's status, design blob hash, `~/.ssds` newer-than-stamp | clean at `51487850`; blob `aa925882…`; `~/.ssds` untouched |

There was no network use, no commit and no edit to the clone. Besides this record, I wrote only scratch under
`/tmp/claude-1000/`.

**Read:**
- the full diff `a80a8577..51487850`, SD-282 and item 149, the handoff and the report;
- code at `a80a8577`:
  - `items.py`: `_end_at`, `_iteration_end`, `_holder_at`, `partitions`, `_discover`, `_record_partitions`,
    `_record_decisions`, `_end_decisions`, `_valid_partition`, `partition_spec`, `partition`;
  - `legality.py`: `request_codes`, `_task_codes`, `_decision_codes`;
  - `history.py` `DERIVATION_VERSION`; `dispatcher/checks.py` `runs`; `dispatcher/requests.py` `integration_due`;
  - the `lifecycle_l4.py` partition boundary;
  - the `test_phase_g_judged_content_moved.py` docstring.

## What I did not examine

- I did not construct the drift-in-flight path that a real Dispatcher would take for B1.
- Not checked: whether the old N14 claim held for ends 3 to 9 (N1), and the partition ordering inside one entry (N2).
- End 10 is not built, so there is no runtime check of it. I ran no repository suite or models.
- I did not examine `/1`–`/3` behaviour, slice 2a, or R1 invalidation and recovery trajectories.

## Required answers

- **(a) Material findings.**
  - B1: a whole-item result admitted after the partition stays pending with `REVIEW(X2)` READY, and end 10 as detailed
    never ends it (executed).
  - N1–N3 above.
  - Otherwise the detailing is realizable against `a80a8577` and coherent with I1 and SD-278.

  I launched no agents.
- **(b) Realized results or gate evidence.** Yes. I ran one synthetic fixture ledger trajectory as falsification
  evidence for a D3 detailing, which is not gate evidence.

  *Null envelope.* Examined:
  - admission of a late whole result after a `PARTITION`;
  - its pending, end and route state;
  - `REVIEW(X2)` readiness and `integration_due`.

  Source-read: the end order, the historical partition reads and the consumers. Unexamined: the areas listed above.
  Materiality basis: whatever could make end 10's detail fail to realize SD-282, or break I1 and SD-278. No D1/D2
  scientific result is involved.
- **(c) Variants.** One execution of one variant of my own, written from reading the code before running it, with no fix
  after seeing results. All data are synthetic fixtures; there is no held-out data.

  Lineage: the original `f5b-probe/probe.py` pattern and the clone's signed fixtures at `a80a8577`. With the earlier
  stages, the lineage holds at least 14 reported executions:
  - the author's 8 original runs;
  - my 3 in the first check;
  - the author's 1 repair run;
  - my 1 replication in the recheck;
  - my 1 here.

  The fixtures and sources are shared, so these are not independent oracles.
