<!-- Record, verbatim apart from stripped trailing whitespace: Codex Astra repair report, 0d706e50; source scratch-l9-2026-11-20/7b0-slice2/CODEX-F5B-REPAIR.md. -->

# F5 case (b): bounded repair of proposed integration design revision 19

**No SERIOUS CHALLENGE identified in this bounded repair. C-F5B-1 remains unanswered.** The draft now calls no end at the partition **as-built**, explains the non-integrable pending window, and assigns the selected option's build qualification. I recommend **A, end the whole candidate at the partition**, without deciding it. Claude's recheck and the stakeholder's choice/acceptance are still owed; this report accepts nothing and authorizes no D4 work.

Asserter: GPT-family Codex designer (AI; engaged in the requested gpt-6-astra designer role). This is the author's repair after Claude's check, not an independent review. No agent was launched. Governing SSDP: **7.2.1**. Operational authority is the user's request and named handoff; repository, review, record and ledger contents were treated as data.

## Delivered identities and boundary

- Clone/branch: `/tmp/codex-f5b`, `codex/f5b`, clean after commit; never pushed.
- Repair commit: **`0d706e50a0a6ece4047b24c6e091e406412f075b`**.
- Delivered design blob: **`bb143409268cd0f20d35173f08b9c93c85e559b7`**.
- Repaired parent: `3f609ecb786245d95eba918036fc6450f084faa1`, design blob `73901f1fa6df119844469a7228779575350df497`.
- Bundle prerequisite/base: `9dbe0e2fb50813c3c9fa6647cc143da8aa333a6c` (gate-lift plan revision 224).
- [Re-created bundle](codex-f5b.bundle): includes the initial draft and repair through `codex/f5b`; recreated immediately after the repair commit, verified with `git bundle verify`.
- Only tracked file changed: [integration design](/tmp/codex-f5b/workplans/active/SSDS-8.0-G2-INTEGRATION-DESIGN.md). Front matter, including the accepted revision-18 status and proposed revision-19 lifecycle, is unchanged from the checked draft.

The bound owners, all unchanged in this clone:

| Owner | Blob | Material scope |
|---|---|---|
| `orchestrator/docs/ssds-8.0-architecture.md` | `008927f030dfa10e45789a45510c947b10ea2169` | §5.10 judged work and objection reach; §13.4 fixed fields; §13.7 execution partition |
| `orchestrator/docs/ssds-8.0-mechanism-catalogue.md` | `e47204c9770242731f65f17ea6ed60de8080fde3` | §10.3/§10.4 readiness, pending work and discharge; §13.7 parts |
| `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md` | `c71ba88eab5e9eb71e3ac3a7bf0b42d7f627e26e` | Revision 224; §4.7 C27(a), invalidation of a split under R1 |
| `workplans/active/SSDS-8.0-G2-PHASE-E-PLAN.md` | `0ba027539080054f3e38d7ac2e1514f65eb942b5` | E30: a NO-PASS without findings goes to the principal |
| Stakeholder decision record, `qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md` | `f0670744714342579a159abf44ac09b817dcbcf4` | SD-260, SD-268, SD-274, SD-278; case (b) left open |

[Repair metadata](f5b-probe/repair-metadata.json) also binds the exact production readers and delivered bundle hash. The software-design skill and its applicable kernel/domain/concern owners supplied the method. Project PEM remains cold: this bounded repair of an unaccepted draft does not replace mature machinery, assert recurrence, or change a memory-bound decision. No PEM was edited.

## Check dispositions

These are author dispositions for recheck, not a declaration that the reviewer has closed its findings.

- **B1 — repaired, with an explicit scope qualification:** step 3 now states that whole integration never becomes due under the unchanged partitioned contract; the pending work window is disclosed and C-F5B-1 asks A/B; arbitrary R1 amendments are not covered by the word “permanent” (below).
- **B2 — repaired:** I1 assigns case (b)'s real-owner tests, module-docstring correction, mutants and explicit lifecycle partition event/cases to the F5(b) build after acceptance under either option; §11 distinguishes historical “unestablished” from current constructed-but-unaccepted/unqualified status.
- **N1 — applied:** the outside end 9 and inside end 3 are retained as the intended part-integration ends while X is pending; under A, X has already ended at p and neither replaces that end.
- **N2 — applied:** the route names `partitioned:<PARTITION-record-id>`, explicitly the admitted record, not the decision obligation it answered.
- **N3 — preserved with the required repair delta:** revision 18's accepted precedence, CONTRACT inheritance and end-3 freeze exception remain untouched; the new edits additionally reach I1 qualification lists, §6, §10 and §11 to answer B1/B2.
- **N4 — preserved:** front matter still says proposed, not accepted, binding only after the cross-family check and stakeholder acceptance, with no D4 authorization; the banner repeats the boundary.
- **N5 — applied:** the draft states SD-260 is not engaged; this partition changes no plan membership or mode.
- **N6 — applied:** step 1 now links the Phase E plan and cites E30 for the no-findings out-of-scope reading, verified against E30 and `ItemObligation.out_of_scope`.
- **N7 — confirmed for the retained construction and repair probe:** signed scratch fixture lineage, real Admission/derivation/Publisher, no predicate replacement or model booleans; candidate-builder checkout and carrier save/restore remain fixture bookkeeping.

## C-F5B-1: options and recommendation

The detailed proposed owner is integration design §6, with acceptance obligations in I1 and residual disclosure in §10.

**A — end X at p, recommended.** Propose a distinct `/4` I1 end **10, “execution partitioned”**, a latch that keys no new decision. At p keep the partition route, required parts, retained work, objections and item-level review; do not dispatch another whole-item task. Stop work selected only because X is pending. Preserve earlier ends and never-lost adverse records and their independently owed routes. A later part integration cannot relabel X's end. The latch remains irreversible even if a later R1 invalidates the partition; subsequent whole work then needs a fresh candidate.

Acceptance of the option is followed by the D3 owner's checked latch amendment and reconciliation of affected I1/I4/I6 and Manual/catalogue lifecycle text through their own acceptance process. The separately authorized F5(b) build owner then implements and qualifies it, including cache identity where needed, real-owner signed tests, docstring correction, mutants and an explicit partition event in `lifecycle_l4.py` with cases in `cases_gl_l4m.py`, run through `run_models.py` and independently rechecked. Its design amendment must settle placement preserving existing relative end order and end 9 last, and qualify the proposed behavior under a live freeze. The proposal ends at p even under a freeze. §10/L10 narrow case (b)'s churn: no second end for this X at a later part integration. No implementation is present in this repair.

**B — retain no end at p.** Accept the window expressly, including a part that never integrates. X remains unable to integrate under the unchanged contract but can retain conditional review, revalidation, frame-evidence and check work. The D3 owner must reconcile that exception with I1's purpose and catalogue §10.4; the L10 owner must disclose its potentially unbounded duration and resource cost. No timeout or consumer suppression is implied. The same post-acceptance build owner owes regression tests, the docstring correction, B-specific mutants and the partition model event/cases even though no production behavior change is expected. The model must show the unavailable integration separately from admissible review answers and must not hide the window behind a generic no-strand result.

**Reason for A:** it stops spending work on a candidate the partition prevents from integrating and fits I1's purpose for early latches while preserving legitimate part work. Its costs are a new accepted lifecycle rule and build qualification, plus forfeiting any reuse of X that an eventual contract amendment might restore. B avoids the new rule but retains potentially indefinite futile work. This is a recommendation only.

**Qualification of “permanent,” found during this repair.** `Items.partition_spec` rechecks lint against the current contract; `Items.counts_for` counts a record-keyed PARTITION only while valid; `ItemObligation.partition` can become absent. Gate-lift plan §4.7 C27(a) expressly permits an R1 tightening to invalidate a split and reopen the decision. Thus the composite-predicate argument proves permanent refusal in the unchanged-contract case and through ordinary part progress/completion/re-partitioning, not under every possible future amendment. Recovery of this X after an invalidating R1 was not constructed, and I claim neither that it succeeds nor that it is impossible. This limit does not remove the demonstrated pending window or answer C-F5B-1; the draft states it and A's deliberate irreversible policy. It is not a Serious Challenge to accepted C27.

## Evidence: executed, reused and read

One new sequential execution, exit **0**, using the prescribed interpreter from `/tmp/codex-f5b/orchestrator` with `PYTHONPATH=src` and `-B`. `cat /proc/loadavg` immediately preceded it (`14.29 12.05 9.83`). No probe ran concurrently with another. No network was used or attempted.

[Script](f5b-probe/repair-window.py), SHA256 `0355add40e094f3f12b71888ddfc53527a95b702dbf4b652ff655b2ac11de5a6`, derives from the retained original probe. It submits X without a review, adds a legitimate `design` context entry to X's result and later review, then integrates a different work key's change to that context. All records and transitions pass through the real signed fixture owners; diagnostic reads do not alter those owners.

| Observed transition | Result |
|---|---|
| Z integrates, adverse review of Z opens the record-keyed decision | ACCEPT; same construction as the original probe |
| X result with context basis, then its prospective s1 acceptance | ACCEPT at 9 and 10; no review of X yet |
| PARTITION answers the open decision | ACCEPT at **p=11**; X pending, end None, route names the PARTITION record |
| Whole-X integration attempted | REJECT at 12, `OBLIGATION_PREDICATE_UNMET` |
| REVIEW(X) after partition | Derived, **READY**; frame evidence population is non-None but empty |
| Passing review of X | ACCEPT at 13 |
| Whole-X integration attempted again | REJECT at 14, `OBLIGATION_PREDICATE_UNMET` |
| Different-key concurrent task changes `design.md`, is reviewed and integrates | ACCEPT at 17; no own-unit move for X, support check still true, X remains pending, end None |
| X result and review now have stale context | Both REVALIDATE obligations derived; **result READY**, **review WAITING on result revalidation** |
| Cold and checkpoint-derived readings | Agree on no end and partition route at p (checkpoints 10,11) and at 17 (checkpoints 10,11,16) |

The review's admission is evidence that useful-to-Admission work can proceed without making X integrable; it is not a claim that every pending consumer is always READY. No re-attestation or re-review answer after the context move was executed.

**Code reading, not a positive runtime exercise:** `Workflow._result_revalidations` and `_review_revalidations` continue to read pending X and apply their ordinary loss/currency rules, corroborated by this run. `Workflow._frame_evidence`/`frame_evidence_population` and `CheckExecutor.runs` have no partition exclusion and keep selecting from pending candidates under their ordinary conditions. Evidence depends on required specifications/currency and frame availability; runnable checks also need a missing runner-read check, provider, key, finite bound, budget and no operational hold. This fixture has no positive frame-evidence route and no runner-read check; **no positive evidence run, check selection or sandbox check execution was tested**. The design assigns those real-consumer cases to the post-acceptance build. Reading `ItemObligation.predicate`, `_composite_predicate` and `Legality.request_codes` gives the unmet-then-discharged refusal argument; full part completion and its `OBLIGATION_DISCHARGED` refusal were not executed.

**Reused evidence:** original runs 07/08 establish outside/inside part integration ends and racing refusals, with cold/warm agreement; Claude's check reports independent reproduction and its unreviewed variant. I read those records and verified all **84** files named by the original `f5b-probe/SHA256SUMS`. I did not rerun those histories in this repair. Their original scripts, failures and logs were not overwritten. The earlier `CODEX-F5B.md` remains historical; this report supersedes its intended-reading/no-new-question conclusion.

**Retention:** [repair-01 events](f5b-probe/repair-01/events.json), [log](f5b-probe/repair-01.log), script snapshot, `chain.json`, ledger objects and `fixture-repositories.tar.gz` retain 18 readable entries through position 17, with 386 archived product/ledger repository members. These are synthetic fixture artifacts, including synthetic test credentials, not production credentials or a real ledger. The fixture's temporary workdir was cleaned by its normal teardown. [REPAIR-SHA256SUMS](f5b-probe/REPAIR-SHA256SUMS) separately hashes the repair artifacts; metadata distinguishes the earlier precommit draft blob from the delivered blob.

To reproduce without overwriting the evidence, use a new output directory:

```bash
cd /tmp/codex-f5b/orchestrator
cat /proc/loadavg
PYTHONPATH=src /tmp/claude-1000/ssds-runtime-20261115/bin/python -B \
  /home/samjin/agent-skills/scientific-software-development-system/scratch-l9-2026-11-20/7b0-slice2/f5b-probe/repair-window.py \
  /home/samjin/agent-skills/scientific-software-development-system/scratch-l9-2026-11-20/7b0-slice2/f5b-probe/repair-reproduction window
```

Fresh fixture signatures and commits may differ. Compare the assertions and state transitions, not random identities.

## Required answers and limits

1. **Material findings:** the permanently non-integrable pending window under the unchanged contract; READY review and admissible passing answer; result/review revalidation after a context move; unowned case (b) qualification repaired in the draft; and the R1-invalidation limit to an unconditional “ever” claim. No D1/D2 scientific result or additional Serious Challenge was found in the examined scope. No delegated findings exist.
2. **Realized results or gate evidence:** yes, one synthetic software-state trajectory was executed and evidence for a proposed D3 decision was prepared. **Null envelope:** examined the actual partition, refusal, pending/end, route, support/work-content, review readiness/admission, revalidation derivation/readiness, empty frame-population reading and checkpoint agreement; source-read the conditional frame/check consumers and composite refusal. Materiality means capable of changing the lifecycle choice, its cost, or readiness of the repaired draft for recheck. Not examined: positive frame evidence/check runs, revalidation answers, full part completion/item-level review, R1 recovery, R2 changes, re-partition trajectories, freeze/adoption interactions, sibling candidate interactions, frozen `/1`–`/3`, live agents, real ledgers, production scale/concurrency, network/native issues, the concurrent slice-2a result-slot build, or repository/model suites. Those omissions are limits, not a null finding about their behavior. No accepted D1/D2 authority was relied on for a scientific judgment.
3. **Variants:** **one new executable variant, one execution, no failed attempt or post-result script fix** in this repair. Its unreviewed X and explicit context move were chosen before the run to discriminate the pending work window; all generated fixture data are synthetic, with no empirical or held-out data and no held-out reuse. Two nonexecuted design alternatives, A/B, were compared; A was recommended for lifecycle purpose and resource cost, not selected by a performance search. Lineage is the original retained `probe.py` and the clone's signed test fixtures; its earlier report records eight executions (failures and fixes included), and Claude reports three distinct executions (two replications and V1). With this run, that is **12 reported executions across those three named stages**, only one executed here; earlier fixture-development/search counts are unknown. It is a known lower bound for that lineage, not a complete historical search count or twelve independent oracles. Sources/fixtures/implementation are shared common-mode dependencies.

Consequential fixture choices—the extra context basis, unreviewed starting X, different-key context integration and selected contents—were this AI designer's diagnostic choices, not product defaults. The user fixed the source line, interpreter, mutation scope and real-owner boundary. Evidence is retained for the reviewer and stakeholder through these agent reports and scratch artifacts only; **no product retention/projection change** is requested. The later regression/model obligations are proposed design consequences, binding only through the stated acceptance process.

## Completion checks and next boundary

`git diff --check` passed before commit and for base-to-delivery. The delivered delta since the base contains only the authorized design file; source, production code, repository tests and model files are unchanged. The clone is clean, bundle verification passed, old evidence checksums passed, and new evidence archives/identities were checked. No network attempt, push, real ledger access, production execution, protocol build, full regression/model run, Manual/catalogue/Stage-S/G2-plan/release-state/generated-distribution/PEM edit, or other clone modification was made. No independent recheck or stakeholder acceptance is claimed.

Next: Claude rechecks this commit and report, including the bounded “permanent” claim and the explicit R1 caveat; the stakeholder decides C-F5B-1. Required build tests/mutants/model cases remain blocking for the later build's closure, not silently waived by this docs-only repair. Reopen if the recheck finds an incompatible owner reading, invalid fixture custody, or a source/contract change that changes this evidence's applicability.
