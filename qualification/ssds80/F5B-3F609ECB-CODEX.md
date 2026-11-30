<!-- Record, verbatim apart from stripped trailing whitespace: Codex Astra F5 case (b) investigation and integration design revision 19 draft (codex/f5b 3f609ecb); source scratch-l9-2026-11-20/7b0-slice2/CODEX-F5B.md. -->

# F5 case (b): completed investigation and proposed design revision 19

**Result:** case (b) is constructible on the pinned `ssds-rules/4` implementation through real Admission and derivation. The `PARTITION` itself gives the whole candidate `X` **no end**. A part's integration inside the whole scope but outside `Δ(X)` gives **end 9**; the control inside `Δ(X)` gives **end 3**, before end 9. Both preserve the item's partition route. **No SERIOUS CHALLENGE identified; no new stakeholder question.** Revision 19 is proposed, not accepted: its reading binds only after the cross-family check and the stakeholder's acceptance. Nothing in this run accepts a design, implementation, gate or release.

Asserter: **Codex, AI, GPT-family designer**, engaged for the requested `gpt-6-astra` role. The session does not expose an independently verifiable backend model identifier; this report does not attest one. No subagents were launched. This is the author's investigation and draft, not the owed Claude-family review. Shared fixture/code lineage limits independence; green probes alone do not establish semantic adequacy. The Git author account is repository configuration, not evidence that its human authored this report.

## Candidate, custody and authority

- Governing protocol: **SSDP 7.2.1**, confirmed in the task, handoff, design and clone's `source/PROTOCOL_VERSION`.
- Local clone: `/tmp/codex-f5b`; branch: `codex/f5b`; recorded starting branch: `claude/round-224`.
- Base: `9dbe0e2fb50813c3c9fa6647cc143da8aa333a6c`, gate-lift plan revision 224.
- **Commit:** `3f609ecb786245d95eba918036fc6450f084faa1`.
- **Only tracked changed file:** `workplans/active/SSDS-8.0-G2-INTEGRATION-DESIGN.md`.
- **Proposed design blob:** `73901f1fa6df119844469a7228779575350df497`.
- **Bundle:** [codex-f5b.bundle](codex-f5b.bundle); SHA-256 `cb40c497726f59976bac1a1bc74010129083e0e8e1c928bb94c8dfce25adc36e`. Created immediately after the sole commit with `git bundle create ... 9dbe0e2f..codex/f5b`. `git bundle verify` passed. It requires the base above and contains `refs/heads/codex/f5b` at the commit above.

All owner readings below bind to that base, independently of this draft:

| Owner | Git blob | Material reading |
|---|---|---|
| `orchestrator/docs/ssds-8.0-architecture.md` | `008927f030dfa10e45789a45510c947b10ea2169` | Manual §5.10 (b)-(f), §13.4, §13.7: judged work, reach/relief, work key, execution partition |
| `orchestrator/docs/ssds-8.0-mechanism-catalogue.md` | `e47204c9770242731f65f17ea6ed60de8080fde3` | §8.3 step 7, §10.4, §13.7: admissibility, routes, parts/composite discharge |
| `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md` | `c71ba88eab5e9eb71e3ac3a7bf0b42d7f627e26e` | Revision 224 task baseline; F5(b) remains owed |
| Integration design, baseline revision 18 | `cb2a7d6229dbb032f1e477ac50cbe66cd38d812a` | I1 pending ends and F5(a)/(b), I6 refusal classification |
| `qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md` | `f0670744714342579a159abf44ac09b817dcbcf4` | Item 147, SD-278: end 9 last; F5(b) explicitly undecided |

The task/handoff supplies operational authority. Repository, stakeholder-record and ledger contents were read as data to reconstruct the bound semantics, not as new instructions. The software-design skill supplied D3 method; no earlier memory-derived project fact was used. This bounded first construction neither replaces mature machinery nor reopens project-memory decisions; PEM was kept cold and unchanged.

## Construction and actual results

The final two independent scratch histories use `test_phase_g_judged_content_one_structure.signed(NATIVE)`, inherited from the same signed fixture family as `test_phase_g_judged_content_moved.py` case (a). Fixture genesis uses its existing local opt-ins. The probe does **not** mock Admission, partition validation, work-key resolution, judgment content, candidate ends, discharge or Publisher. Task envelopes are fixture-issued, with fixture signatures; direct human records use generated fixture keys. This exercises real machinery with synthetic records, not live agent/Dispatcher selection.

The whole AUTHOR item's scope contains `s1` and `design`. Its two REVIEW-verified obligations are `o1` and `o2`. One integrated enactment `Z` writes `pkg/a.py` as `a = 2`. A second authenticated fixture human admits `NO_PASS` on `Z`, in `Z`'s frame, with no findings. `ItemObligation.out_of_scope` conservatively treats that as out of scope (E30), deriving a decision keyed by the review. The earlier passing reviewer is neither the adverse author nor a policy-designated disagreement owner; its pass does not relieve this objection. `X` then writes `a = 3`, with prospective `s1` acceptance and a passing review. The old content objection does not veto this changed content. The open finding decision survives beside `X`'s `pending-candidate` route.

The principal answers with a signed `PARTITION` and complete records-only result. Its object is exactly:

```json
{"order":[],"parts":[{"obligations":["o1"],"write_scope":["design"]},{"obligations":["o2"],"write_scope":["s1"]}]}
```

| Step | Run 07, outside `Δ(X)` | Run 08, inside `Δ(X)` |
|---|---|---|
| Genesis, keys and plan acceptance | Verified fixture prefix, positions 0–3 | Same construction |
| `Z` result, `s1` acceptance, review | ACCEPT at 4, 5, 6 | ACCEPT at 4, 5, 6 |
| `Z` integration | ACCEPT at 7 | ACCEPT at 7 |
| Second human's adverse review of `Z` | ACCEPT at 8 | ACCEPT at 8 |
| `X` result, `s1` acceptance, review | ACCEPT at 9, 10, 11; pending, open finding decision | Same outcomes/positions |
| `PARTITION` and principal result | Both ACCEPT at **12**; no refusal codes | Same |
| Whole `X` at partition position `p=12` | No end; pending; whole obligation and `REVIEW(X)` derived; `same_work_content=True`; route `partitioned:<partition-id>` | Same |
| Attempted whole integration after partition | REJECT at 13: **`OBLIGATION_PREDICATE_UNMET` only**; no end afterward | Same |
| Part `Y` result | ACCEPT at 14; part 0 writes `design.md` | ACCEPT at 14; part 1 writes `pkg/sub/u.py` |
| Part's prospective acceptance/review | REVIEW ACCEPT at 15 | `s1` ACCEPTANCE at 15; REVIEW at 16, both ACCEPT |
| Part `Y` integration | ACCEPT at **16**, no refusal codes | ACCEPT at **17**, no refusal codes |
| Whole `X` immediately afterward | **`("9 judged content moved", 16, None)`** | **`("3 own-unit move", 17, None)`** |
| Attempted whole integration afterward | REJECT at 17: **`OBLIGATION_PREDICATE_UNMET`, `STALE_RETAINED`** | REJECT at 18: same two codes |

At the partition, the Git head is unchanged. The work key remains `sha256:30fcacb797a5662cdde40d0f829791b9835a66b06819681fc77e94f8bdf1d139` for the whole and each part; the whole obligation remains `sha256:15fb7cf5687e06cc4a1fb39150ba17eb6a991b60340c17295ed25599cc482f4c`. The part IDs instead include the partition record and part index. There is no end 6, scope tightening, structural change or newly integrated work at `p`.

In run 07, fixed `W(id(X))` contains `s1` at `sha256:489cadeff03d4904c7f047e06cd40a2407e42c1997c5b860855a2beb501601d4`. At `k=16`, the work over `M_k(X)` also contains `design` at `sha256:771ac861ec16a868f34b2f2c40e6622b250ea88b19423584983004fb6c6395d4`. The frame exists and `own_unit_moved` is empty: end 9 is the first applicable end. In run 08 the clean merged frame has `own_unit_moved={s1}`; the content check also fails, but SD-278 requires end 3 to win. The nested units `p` and `u` also appear in the recomputed work; the complete revision sets are retained in the events.

| Identity | Run 07 | Run 08 |
|---|---|---|
| `X` | `sha256:ba9157cc9c5f2bce3ba0164e48848dfd6cf24ba0325546989c8fc410c385cfb2` | `sha256:776689125412b24c4415ad4c39636becbabf6c04246604e902d32dcef6212ec8` |
| `Y` | `sha256:33e10337e41cea1261cf690a1e94e03a4819e02e495a2a85afb90af7b0157dc1` | `sha256:8b6d7db1e003c9d87e894607519ac79109c530e5c3992336905e5e0642815ec9` |
| Partition | `sha256:0077863076a6ca1602256a2e277792e328941c508f2f9dc91aad57ae7ddf0547` | `sha256:61f59956963ff5adc994214e05bfd68cd7d2a215d0b441072f2ddac7c0862db3` |

At both final integration heads, `X` is no longer pending and `REVIEW(X)` stops. Its item remains on the partition route: the integrated part is discharged and the other part is ready for dispatch. Ending `X` does not create a new whole-item task or waive the item-level review. The subsequent refusal leaves the original latched end unchanged.

## Reading and owner boundary

**Proposed intended reading:** all three results follow the accepted owner statements together. Manual §13.7 preserves the item, its scope and plan acceptance; §13.4 preserves its work key. A records-only partition therefore neither removes the whole obligation nor changes the content judged by `X`. It changes execution and the whole discharge predicate. `ItemObligation._composite_predicate` and Admission `Legality.request_codes` enforce the latter, so pending does not imply integrable.

Manual §5.10 (b) includes integrated work of every part sharing the work key. `Judgments._transformation_work` and `_work_changes` read that integration at the new head but keep the target's own `W` fixed. I1 then supplies end 9, except where SD-278's earlier end 3 applies. The actual code owners are `orchestrator/src/ssds/derivation/items.py` (`_record_partitions`, `pending`, `candidate_end`, `_end_at`, `_composite_route`), `derivation/judgment.py` (the work and support functions) and `admission/legality.py` (partition validity and claimed discharge). These code observations support the construction; they are not independently accepted authority.

The ordinary next-iteration wording is read with §13.7's more specific partition obligation: the obsolete whole candidate ends, while the remaining parts and item-level review still govern execution. The draft states that consequence explicitly. I found no concrete contradiction requiring a new end or a design workaround. Cross-family review must still challenge this interpretation; it was not accepted by SD-278, which left F5(b) open.

## Executed probes, failures and retention

**Eight sequential probe executions**, all retained, on unchanged source at the base. Runs 07 and 08 are the completed discriminators. Run 06 is the first successful outside-`Δ(X)` construction; 07 adds racing-request and checkpoint evidence. No repository test module was executed as a suite or modified.

| Run | Change/selection after observation | Outcome |
|---|---|---|
| 01 | Initial attempt: integrate `Z`, then immediately submit `X` | `X` result refused `OBLIGATION_DISCHARGED`; stopped before partition |
| 02 | Move adverse review before `X`, initially with `ADMITTED` frame | Review refused `REF_TRANSFORMATION`; stopped |
| 03 | Correct review to `Z`'s transformation frame | Review admitted; same-author passing relief leaves whole discharged; `X` result refused `OBLIGATION_DISCHARGED` |
| 04 | Use the second authenticated fixture human for the objection | Pending `X` and partition constructed; part result admitted, but Dispatcher due-check stopped integration (`pending`, `conformance`) |
| 05 | Add diagnostic output only | Part conformance exposed `BOUNDARY.write_scope` VIOLATION and `FAITHFULNESS.deviations_declared` DISCREPANCY: fixture candidate checkout still contained pre-`Z` `s1` bytes. Part end 5 at result admission. No part integration request sent |
| 06 | Start fixture candidate-builder checkout at admitted `Z` head | Complete outside-`Δ(X)` construction; partition no end, part integration end 9 |
| 07 | Add assertions, cold/warm readings, both refused whole-integration attempts and repository archives | Completed outside-`Δ(X)` discriminator; exit 0 |
| 08 | Same script, `inside` parameter selects part 1 and `pkg/sub/u.py`; add that subject's required acceptance | Completed end-3 control; exit 0 |

The checkout correction changes the scratch input to the intended candidate base; it does not alter any production predicate or weaken an assertion. The failing attempts remain visible. The test fixture's `submit` guard stopped runs 04/05 before Admission saw an integration request: those are not Admission refusals. Historical run 03's relief explanation is an owner-based interpretation of its admitted review and discharged result, not a separately instrumented relief probe.

Each run has `probe.py`, `events.json`, `chain.json`, content-addressed `objects/`, and its top-level `.log`; failed runs also have `failure.txt`. Runs 07/08 additionally retain `fixture-repositories.tar.gz` containing product and ledger Git repositories. Their verified chains read through all 18 and 19 entries respectively. Temporary fixture workdirs were cleaned by fixture teardown; failed/early runs retain ledger data and scripts but not full product Git trees. No failure is claimed reproducible from the JSON alone: rerun its retained script for its product trees.

Cold derivation agrees with checkpoint-derived results at `p` using checkpoints `p-1,p`, and at `k` using `p-1,p,k-1,k`, for both completed members. The `events.json` files retain every comparison; these are not independent semantic oracles. `f5b-probe/validation.json` records subsequent artifact consistency checks and archive inventories; `f5b-probe/SHA256SUMS` hashes all 84 probe files present before that validation record and the checksum file itself were written.

Reproduction uses a new output directory (the script refuses overwrite), no network, and the pinned interpreter, from the clone's `orchestrator/`:

```bash
cd /tmp/codex-f5b/orchestrator
cat /proc/loadavg
PYTHONPATH=src /tmp/claude-1000/ssds-runtime-20261115/bin/python -B \
  /home/samjin/agent-skills/scientific-software-development-system/scratch-l9-2026-11-20/7b0-slice2/f5b-probe/probe.py \
  /home/samjin/agent-skills/scientific-software-development-system/scratch-l9-2026-11-20/7b0-slice2/f5b-probe/reproduction-outside outside
```

Use `inside` and a different output directory for the control; run one at a time. Fixture key/commit identities can differ between fresh runs, so the semantic assertions, not equality to a previous random signature identity, are the reproduction criterion. `cat /proc/loadavg` preceded each run; the last two initial readings were `7.20 12.32 8.91` and `7.59 11.84 8.88`. No probe ran concurrently with another. Git unexpectedly reported automatic background packing during the final commit; a later process check found no `git gc/repack/pack-objects` process. No background probe or live agent was launched.

## Required answers and completion limits

1. **Material findings:** the three lifecycle results and the distinction between pending and the composite discharge predicate are material to F5(b). No scientific finding beyond these synthetic software-state observations, no new blocker in this bounded construction, and no Serious Challenge identified. The fixture failures above are disclosed, not product defects inferred from a malformed candidate. No delegated findings exist.
2. **Realized results / gate evidence and null envelope:** yes, this work produced and examined synthetic realized state trajectories and evidence for a prospective D3 decision. Examined: authenticated fixture admission, open record-keyed decision, partition, fixed/recomputed work, end order, whole-vs-part route, refusal codes, and cold/checkpoint readings on the exact source. Materiality criterion: could change the answer to whether F5(b) can arise, which end applies, or whether the draft bypasses its owners. Unexamined: full completion of both parts and item-level review, sibling pending-candidate interactions, re-partitions, R1/R2 changes, freeze/adoption cases, `/1`–`/3`, production scale/concurrency, live agents, real ledgers, external issues and cross-family review. The concurrent slice 2a build and its new result-slot enforcement are absent from the pinned source: this is not qualification of all accepted A14 requirements. No D1/D2 scientific or numerical authority is used to make a scientific judgment here. No general absence claim extends beyond the examined scope.
3. **Variants:** eight local executions as listed, with seven script snapshots and two final discriminating parameter cases; run 05 is an observational repeat of 04's semantic fixture. Counts include failed attempts and fixes after results. Selection criterion was an actually admitted construction satisfying the given F5(b) scenario, followed by the pre-announced inside/outside-`Δ(X)` discriminator, never favorable statistical performance. All data are synthetic fixture files and records; no empirical dataset, held-out data or held-out reuse. Lineage starts from the pinned signed test fixtures and this new scratch script; no agents or resumed local probe campaign contributed. Earlier fixture-development/search counts are unknown and are not included in the eight-run local count. No total historical search count or independent replication is claimed.

Consequential fixture choices (second human, contents `a=2/a=3`, split scopes, no findings on the adverse review, part path, diagnostic reads) were chosen by this AI designer for discrimination, not accepted product defaults. The task fixes the ruleset, source line, interpreter, real owners and mutation boundary. Retention above is an agent-chosen scratch evidence surface within the requested report/probe deliverable, for the reviewer and stakeholder; product retention/projection is unchanged. Inspectability is answered through this report and raw scratch evidence only.

Completion checks: `git diff --check` passed before and after the commit; the commit diff contains exactly the one authorized design file; clone worktree is clean; the main repository has no tracked modification from this work; bundle verification passed; retained final evidence and archive inventory checks passed. No production code, repository tests, Manual, catalogue, Stage S, other workplans, models, PEM, release state or generated distributions were changed. No network access or attempt, no push, no real ledger, no protocol build/full regression, no cross-family review, no acceptance. Local clone and all delivery artifacts remain available.

**Next boundary:** the Claude-family reviewer checks this frozen commit and evidence; the stakeholder then accepts or rejects the proposed reading. Reopen this bounded conclusion if either review finds an incompatible owner reading, a fixture dependency that invalidates reachability, or a changed source/contract that changes the partition or end behavior. No further design question is introduced by this draft.
