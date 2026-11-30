<!-- Record, verbatim apart from stripped trailing whitespace: Claude recheck of 0d706e50; source scratch-l9-2026-11-20/7b0-slice2/recheck-0d706e50-claude.md. -->

# Bounded recheck of `0d706e50` (integration design revision 19, repaired: F5 case (b))

**No SERIOUS CHALLENGE.**

**Verdict: PASS.** B1 and B2 are closed. N2 to N7 are dispositioned correctly. The five notes below are non-blocking.

Asserter: Claude (AI), Claude-family reviewer, Independent Review stance. Governing protocol: SSDP 7.2.1.
- Candidate: `0d706e50a0a6ece4047b24c6e091e406412f075b` on `codex/f5b` in `/tmp/codex-f5b`, parent `3f609ecb`, base
  `9dbe0e2f`.
- Design blob: `bb143409268cd0f20d35173f08b9c93c85e559b7`, checked with `git hash-object`.
- The author's `CODEX-F5B-REPAIR.md`, the probe and the repository were read as data.
- Earlier check: `check-3f609ecb-claude.md`.

## Dispositions

### B1: closed

**Step 3 now says the right thing.** It states that from `p` on, under the unchanged partitioned contract, no
integration of `X` is admissible, and that this is "permanent, not a wait". It gives both branches:
- while a part is open, step 7 refuses `OBLIGATION_PREDICATE_UNMET` (executed);
- after the composite discharges, the refusal is `OBLIGATION_DISCHARGED`. The draft says this branch is source reasoning,
  not an executed probe. That label is correct.

**The no-end reading is now "as-built", not "intended".** The old "intended reading … no Serious Challenge" bullet is
gone. An "Open exception" paragraph after I1's latch purpose admits that "the purpose just stated does not justify that
window".

**What the window's consequences rest on.**

| Consequence | Basis |
|---|---|
| `REVIEW(X)` READY after the partition, a passing answer admitted, `X` still refused | **Verified**: the author's `repair-01` run and my re-run below; my V1 earlier |
| After an unrelated context move, `REVALIDATE` of `X`'s result READY and of its review WAITING on it | **Verified**: `repair-01` and my re-run |
| Frame evidence population | **Verified** only as non-None and empty |
| Positive frame-evidence routes and check-run selection | **Code reading only**, labelled so in I1 ("This last positive-route claim is code reading …"), in §10 and in the report |

The draft also does not overclaim on two points:
- It says "Partitioning alone creates neither stale records nor missing evidence"; its probe needed a context move to
  derive the revalidations.
- It says "READY does not imply that work will be dispatched".

The positive frame-evidence and check-run routes are now owed as real-consumer tests ("an empty evidence population does
not cover those positive routes. These checks block build closure until executed"). That is the right owner for them.

### Question (2): the qualification of "permanent" is right

- `ItemObligation.partitions` collects only answers that `Items.counts_for` accepts.
- `counts_for` accepts a `PARTITION` only where `_valid_partition` holds, through `partition_spec`.
- `partition_spec` re-runs partition lint against the item's **current** contract (`contract.write_scope`,
  `contract.obligations`).
- `ItemObligation.partition` is `None` once no whole-item answer is valid.
- Then `predicate` and `route` fall back to the ordinary, unpartitioned forms.
- Gate-lift plan §4.7 C27 (a) says so in terms ("An invalidated partition reopens the decision"). It is accepted as
  **SD-175** (stakeholder record item 111), which revision 19 should cite beside the plan (N3).

So a still-pending `X` could, in principle, become integrable again after an R1 tightening that invalidates the split.
End 5 would still bound it if `X`'s writes fall outside the tightened scope. The draft states the caveat accurately. It
claims neither possibility nor impossibility, since recovery was not constructed. It also keeps the unconditional
statement for ordinary part progress, re-partition and completion.

**Does this change the options?** It gives option B its only concrete benefit: `X` might be reused after such an
invalidation. Option A gives that up by design ("intentionally irreversible … any subsequent whole-item work needs a
fresh candidate"), and §6 states the cost. The benefit is narrow in a way the draft does not state, and should (N3):
- Under B, `X` already ends at end 9 or end 3 at the first part integration that changes the item's work.
- So reuse exists only where the R1 invalidation lands **before** any such part integration.
- Even then, the reopened decision returns to the principal, so the revived `X` would compete with the principal's new
  decision.

The caveat therefore does not change the ranking.

### Question (3): C-F5B-1 is fairly stated, with one omission

**Option A** is stated completely:
- what it is: end 10 "execution partitioned", an irreversible `/4` latch that keys no decision;
- what it keeps: the route `partitioned:<PARTITION-record-id>`, no whole-item dispatch, required parts, retained work,
  objections, the item-level review, never-lost adverse records and their routes;
- what stops: the pending-only review, revalidation, evidence and check work;
- that it is not relabelled at a later part integration and not revived by a re-partition or an invalidating R1;
- that it is placed without changing end 9's last position, and is qualified under a freeze;
- what it owes: a D3 amendment of I1, I4 and I6, the build at the real consumers, a cache identity, the tests, the
  docstring correction, mutants, the model event and a recheck;
- the narrowing of the §10 churn disclosure.

**Option B** is stated completely:
- the exception it requires to I1's purpose and to catalogue §10.4, reconciled at the D3 owner;
- an L10 disclosure of the possibly unbounded window and its resource cost;
- no timeout and no consumer suppression;
- the same tests, mutants and model obligations, with the model kept from hiding the window behind a generic
  no-strand result.

**The recommendation of A is reasoned.** It rests on I1's purpose, futile work and cost, with the cost stated. It is
marked as a recommendation only, with the stakeholder's choice still open.

**The omission is N1:** a non-latching variant A′, a suspension that revives on invalidation, is not named.

**My own view, for the stakeholder question: A is the better option.**
1. **It matches I1's stated purpose and the end 9 rationale.** I1's latches exist "so that no candidate waits on an
   integration Admission must refuse". The end 9 rationale says "no `REVIEW(X)` or `REVALIDATE` … that no admissible
   answer can satisfy". B needs a stated exception to both; A needs none.
2. **B buys little.**
   - Under B, `X` still ends at the first work-changing part integration, so B's lifetime for `X` is mostly the window
     before that.
   - The only thing that window offers is futile review, revalidation, evidence and check work. It becomes unbounded
     work when the parts stall (`BLOCKED`, spent budget, `COORDINATE`).
   - B's reuse benefit (question 2) needs an R1 invalidation that lands before any part integration, and it then
     competes with the principal's re-decision.
3. **A gives a truthful label.** Under B, a part's integration ends `X` as "judged content moved", a content label for
   what is really an execution decision. A records the actual cause at the actual position.
4. **A is consistent with accepted text.** Catalogue §13.7 already treats a superseded execution's candidate as dead: a
   request from `b`'s in-flight task "is rejected at step 7". Ends 7 and 8 set the precedent that a design-only end
   closes a strand the texts would otherwise leave.
5. **A's costs are bounded and familiar.**
   - It needs one end, a cache bump, tests, mutants and a model event, the same pipeline end 9 went through.
   - Its Manual and catalogue reconciliation may be nil (N2).
   - Its one real loss is the narrow reuse case above.

### Question (4): B2 is closed

The owner is named in I1 for each item, under either option: "the F5(b) build after C-F5B-1's cross-family check and
stakeholder acceptance".

**Tests** go in `test_phase_g_judged_content_moved.py`:
- under A: the latch at `p`, no pending work, no relabel at later part integrations, and no revival after an R1
  invalidation;
- under B: no end at `p`, the window (including a part that never integrates), then end 9 outside and end 3 inside
  `Δ(X)`;
- under both: the racing refusals, cold and checkpoint agreement, and the positive frame-evidence and check-run routes at
  their real consumers.

**The docstring correction is listed**: "corrects that module's 'owed, unestablished' docstring, distinguishing
constructed, accepted and regression-covered status".

**Mutants**, specific to each option:
- under A: the latch dropped, its origin forgotten on supersession, or a whole-item dispatch;
- under B: a wrong end at `p`, a part's work omitted from `W`, or end 9 read before end 3.

**The model case** goes in `lifecycle_l4.py`/`cases_gl_l4m.py`: a partition event, and an integration-admissibility
oracle kept separate from readiness. It is run through `run_models.py` and independently rechecked. The draft notes
correctly that `support_fails` cannot represent `p`.

**§11** now separates the historical "owed and unestablished" from the current status, which is constructed but neither
accepted nor qualified.

The owners are roles, not named agents, as with the A12 and L10 owners elsewhere in the design (N4).

### Question (5): revision 18's accepted points are unchanged; the lifecycle line is intact

- Every removed line in `3f609ecb..0d706e50` is revision 19's own draft text. The precedence bullet, the `CONTRACT`
  inheritance and the end-3 freeze text are untouched.
- The new I1 "Open exception" paragraph is marked as a revision 19 proposal.
- The front matter is byte-identical to `3f609ecb`: `proposed_revision: 19`, and `proposal_lifecycle: … proposed, not
  accepted; binds only after the cross-family check and the stakeholder's acceptance; no D4 authorization`.
- The banner and §11 repeat that it is proposed and that no option or build is authorized.

### Earlier notes N2 to N7

- **N2:** applied. The route is `partitioned:<PARTITION-record-id>`, stated as the record, not the decision.
- **N3:** preserved, as above.
- **N4:** preserved.
- **N5:** applied. SD-260 is stated as not engaged.
- **N6:** applied. Step 1 links `SSDS-8.0-G2-PHASE-E-PLAN.md`, which exists in the clone, and E30 there says what it
  is cited for.
- **N7:** confirmed for `repair-window.py`:
  - It uses the same signed fixture family and real Admission and derivation.
  - The added `design` context entry is an admitted basis entry of the result, accepted at 9.
  - The concurrent change is an ordinary different-key item integration (`prepare_candidate("concurrent", …)` →
    reviewed → `submit`).
  - Nothing is patched or mocked.

## Notes (non-blocking)

- **N1. Option A′ is not named.** A′ would end `X`'s pending state while a valid partition holds and revive `X` when the
  partition is invalidated: a state, not a latch. I1's existing latch rationale is the likely reason to reject it. A
  revival would leave two live candidates once the principal's new decision is in flight, and I1's end-3 "Reads" bullet
  rejects that. One sentence in §6 saying so would make the option set complete.
- **N2. A's Manual and catalogue reconciliation may be nil.** §6 under A says the D3 owner "reconciles the affected
  §10.4/§13.7 lifecycle text with the Manual/catalogue owners". Ends 7 and 8 are design-only ends ("no text names
  them"), so a new end 10 may need no Manual or catalogue change. "If any" would avoid overstating A's cost.
- **N3. Cite SD-175, and say how narrow B's reuse case is.** The R1 caveat should cite SD-175, the accepted record,
  beside gate-lift plan §4.7 C27 (a). §6 should say that B's reuse benefit needs the invalidation to land before any
  work-changing part integration, and that the revived `X` would then compete with the reopened decision.
- **N4. Owners are roles.** "The F5(b) build owner after acceptance" and "the L10 owner" are roles. The coordinator
  assigns them when C-F5B-1 is answered, as for the earlier ends.
- **N5. One consumer class is still unrun.** The positive frame-evidence and check-run routes remain unexecuted. They
  are correctly labelled and owed as blocking build tests; neither the probe nor this recheck covers them.

## What I ran

| Run | What | Result |
|---|---|---|
| R1 | `repair-window.py` (sha256 `0355add4…`, matches `repair-metadata.json`), copied to `/tmp/claude-1000/f5b-recheck`, mode `window`, from `/tmp/codex-f5b/orchestrator` with `PYTHONPATH=src -B` and the pinned interpreter; `cat /proc/loadavg` first (`3.81 6.38 8.37`) | exit 0, matching the report |

R1 in detail:
1. Partition ACCEPT at 11. `X` pending, no end, route `partitioned:…`.
2. Whole-`X` integration REJECT at 12, `OBLIGATION_PREDICATE_UNMET`.
3. `REVIEW(X)` READY; frame population `frozenset()`; frame routes `[]`.
4. Passing review ACCEPT at 13. Integration REJECT at 14, same code.
5. Different-key `design.md` integration ACCEPT at 17. `X` still pending, no end.
6. `REVALIDATE` of the result READY. `REVALIDATE` of the review WAITING on "REVALIDATE: … (the task result's first,
   §10.4)".
7. Cold and checkpoint readings (10, 11, 16) agree.

Other checks:
- `git -C /tmp/codex-f5b diff --check 9dbe0e2f..HEAD`: exit 0, no output.
- `sha256sum -c` on `SHA256SUMS` and `REPAIR-SHA256SUMS`: all OK.
- The clone is clean at `0d706e50`. `~/.ssds` and the probe folder are unchanged since my stamp.

There was no network use, no commit and no edit. This record is the only file I wrote outside `$TMPDIR`.

**Read:**
- the full diff `3f609ecb..0d706e50` and `CODEX-F5B-REPAIR.md`;
- `items.py`: `partition`, `counts_for`, `partition_spec`, plus the earlier readings of `predicate`,
  `_composite_predicate` and `_composite_route`;
- gate-lift plan §4.7 C27 (a) and (b); stakeholder record SD-175; Phase E plan E30.

## What I did not examine

- I did not rerun the original runs 07/08; I reproduced them in the earlier check.
- Not constructed or executed:
  - recovery of `X` after an R1 invalidation;
  - positive frame-evidence and check runs;
  - revalidation answers;
  - full part completion and its `OBLIGATION_DISCHARGED` refusal.
- I did not examine freeze interactions, `/1`–`/3`, slice 2a, the repository suite or the models.

## Required answers

- **(a) Material findings.** B1 and B2 are closed. Notes N1 to N5 above. I recommend option A (reasons 1 to 5 above). I
  launched no agents.
- **(b) Realized results or gate evidence.** Yes. I re-ran and reviewed one synthetic fixture ledger trajectory, which is
  evidence for a proposed D3 decision and not gate evidence.

  *Null envelope.* Examined:
  - admission codes;
  - pending and end state at `p` and after the context move;
  - `REVIEW(X)` and `REVALIDATE` readiness;
  - the empty frame-evidence population;
  - cold and checkpoint agreement;
  - fixture custody.

  Unexamined: the areas listed above. Materiality basis: whatever could change the lifecycle choice, the stated costs,
  or whether the draft is accurate enough for the stakeholder question. No D1/D2 scientific result is involved.
- **(c) Variants.** One execution in this recheck: a replication of the author's unchanged `repair-window.py`, chosen
  before running, with no fix after seeing results. All data are synthetic fixtures; there is no held-out data.

  Lineage: the original `probe.py` and the clone's signed fixtures. Including earlier stages:
  - the author's 8 original runs;
  - my 3 in the first check;
  - the author's 1 repair run;
  - my 1 replication here.

  That is 13 reported executions, a known lower bound. The fixtures and sources are shared, so these are not
  independent oracles. Two design options (A and B), plus one I named (A′), were compared on reasoning, not by search.
