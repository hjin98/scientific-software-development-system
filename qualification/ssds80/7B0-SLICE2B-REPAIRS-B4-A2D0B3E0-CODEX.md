<!-- Verbatim record, saved by Claude for plan revision 233, from scratch-l9-2026-11-20/7b0-slice2/CODEX-2B-B4-RECHECK.md (trailing whitespace stripped). -->
# Slice 2b: bounded B4 recheck

**PASS for build `a2d0b3e0` within this recheck's repair scope, carrying forward the earlier B1–B3 dispositions.** B4's attribution as a newly introduced availability regression is withdrawn. The deciding unavailable-candidate trajectory already fails on `5197b188`, which has no `carries`. Claude is right to leave its repair with its existing owners rather than contain only the new search. This is not whole-build, G2, integration or production acceptance.

**SERIOUS CHALLENGE retained: SC-7B0S2-W1.** The earlier review's unresolved coverage-refresh challenge remains open; neither this recheck nor its bounded PASS resolves it, accepts an option, or lifts either ACCEPT stop. No new Serious Challenge is raised: the availability and retention failures below violate coherent D3 obligations and belong to D4.

## Answer and material finding

**Yes, B4 is pre-existing. It remains a material availability weakness, with an independently demonstrated retention gap.** The new search introduces an earlier read site, but not the deciding request's dependence on the submitted candidate. I found no request in this bounded examination that the new search alone breaks while the baseline returns a controlled outcome under the same missing-tree condition. This does not prove equivalence for every possible request.

On both immutable revisions I used real signed fixture Admission to activate schema 2, admit a BLOCKER root for `guide`, and admit a BLOCKED result submitting a clean `guide` → `guide.next` candidate without integration. A later signed typed result names the existing, unrelated `ssds.policy` target. The request is issued while the candidate is readable; only its subsequent Admission attempt encounters the missing tree.

| Condition | Baseline `5197b188` | Build `a2d0b3e0` |
|---|---|---|
| Candidate readable | Recorded ACCEPT of the result | Recorded REJECT, `REF_TARGET` |
| Only candidate reader raises production `GitReadError` | Exception through recurrence | Exception through `carries` |
| Candidate actually removed by pruning in disposable product repository | Same recurrence exception | Same `carries` exception |

The readable baseline outcome differs because its reference behavior predates the repair. It is not a baseline `REF_TARGET` control. The availability comparison asks whether Admission returns a recorded decision at all; both missing-tree executions fail before appending. Both final probes assert that the ledger head remains unchanged after each failure.

Baseline stack: `Admission.validate → authenticate.retained → historical Workflow.obligations → Reports._delegate_floor → Conformance.contract → Conformance.bound → Workflow.binding_index → Reports.recurrence_identities → _revert_recurrence → frame_at → Frame → history.trees(candidate)`. Relevant source: `derivation/conformance.py:420`, `workflow.py:1111`, `reports.py:595,620`, `frames.py:474,74`.

Build stack: `Admission.validate:1321 → missing_records.reference_codes:161 → carries:103 → frame_state → frame_at → Frame → history.trees(candidate)`. Containing only `carries` cannot establish that the underlying availability problem is fixed; the baseline supplies a separate, already executable dependency.

### How serious, and what keeps a candidate readable?

The consequence is **high-impact availability loss for operations that derive these obligations**, rather than a demonstrated permissive acceptance or corruption of the ledger chain. One unavailable, unintegrated historical candidate can prevent an unrelated signed result from receiving any recorded decision. This is a concrete failure, not merely a hypothetical reader exception. I did not establish that every ledger operation is blocked or that recovery is impossible.

There are real protections, but their scope matters:

- A live isolated candidate ref keeps its objects reachable. On both final probes, `git gc --prune=now` with the candidate branch still present preserves the candidate, and the production `read_tree` reads it successfully. Ordinary GC does not erase a still-reachable candidate.
- Manual §7.1 requires a candidate on an isolated ref. Manual §§21.2/21.4 and catalogue §21.2 additionally require the ledger to keep every newly referenced candidate commit reachable, independently of product-ref deletion. `ledger.append.append_entry` implements that capability for commits passed in `referenced`; `import_commits` copies absent objects from the local product repository.
- **Result-only submission does not supply that guarantee in this examined path.** With `Admission.product` explicitly set, each final probe admits the candidate-submitting result, then observes that the dedicated ledger repository does not even contain the candidate commit (`git cat-file -e` fails); the submission entry has only its preceding ledger entry as parent. No separate candidate parent is present. Static inspection of `_admit_once` confirms retention for observed/integrated content and accepted offers, without general retention of the candidate named by this admitted result.
- This gap is already explicitly recorded: the G2 plan's **R117, “candidates at result admission (carried)”**, at lines 3373–3376 of the build, says the candidate is not imported at result admission, predates L7, and is carried to L10 with §21.2's owner. R95 retains candidates at integration. This recheck corroborates R117; it does not create a new design obligation or silently close its carry.

To demonstrate actual loss, the probe deletes only its temporary candidate branch, expires that fixture repository's reflogs, and runs pruning. The existing head, signed history and unrelated request remain intact; `read_tree(candidate)` now fails, and Admission fails as above. Thus **loss of the last product reference followed by GC can expose this defect**. GC with a live ref cannot. The probe deliberately accelerates reflog expiry and pruning; it does not measure an incidence rate or prove that a normal Dispatcher cleanup deletes such refs. No workspace-retirement campaign was run.

The production composition also deserves an explicit boundary: `cli.Composition.trees:160–164` reads the product repository and translates an unavailable tree to `Refused`; `retained_trees:166–174` is a separate reader. `dispatcher_collection:423–427` explicitly tries retained content first. I inspected these paths but did not execute the CLI or qualify every consumer. A retained object protects derivability only when the applicable consumer can actually read it. The fixture's uncaught `GitReadError` is not evidence that every CLI route emits an uncaught traceback.

### Owner and next step

Keep this finding open under **D4 recurrence/frame availability** (`Reports._revert_recurrence`, `Workflow.binding_index`, `Conformance.bound`, `Frame`) and the existing **R117/L10 Admission retention owner** (`_retain`, `_admit_once`, `ledger.append`, and the composed tree reader), governed by Manual §§8.3, 15.7, 21.2/21.4 and catalogue §21.2. D3 already supplies a coherent retention and Admission contract; no authority amendment is warranted by this evidence.

The next bounded owner task should resolve R117's result-admission retention and reader applicability, then test cold reconstruction after product-ref deletion using the actual composed consumer. Also test genuine unavailability of required retained content and obtain the owner's explicit controlled failure behavior. Preserve unknown versus proven non-reversion; returning an empty recurrence set or containing only `carries` would not close the finding. Retain the unrelated typed-result discriminator, signed controls, parent/reachability assertions and unchanged-head check. This report proposes that task; it makes no repair and does not authorize a new reason code, integration or ledger action.

## Binding, independence and evidence reuse

Governing protocol: **SSDP 7.2.1**. Reviewer/asserter: **Codex, GPT-family AI, engaged as gpt-6.1-sol**. The runtime identifies as GPT-6 without independently attested suffix evidence; this record does not certify the suffix. Claude authored the candidate. No agents were launched and no candidate source was edited. Author fixtures, earlier reviewer framing, shared authorities, Git and Python are common-mode dependencies; separate local reproduction does not remove them.

- Baseline: `5197b188ea143494af0f2200a19ee4df47f126a2`.
- Previously reviewed build: `97c1a041cefd1c72d46fd7b60b81dae1aa8ca5a7`.
- Current build: `a2d0b3e09b60a135b15f9ddd14ad55ce00a1204c`, detached in local, non-hardlinked clone `/tmp/codex-2b-b4-recheck`.
- `97c1a041..a2d0b3e0` changes only `test_gate_slice2b_readings.py`: one signed submitted-rename test and supporting imports. Production source is identical. B1's readable compatibility disposition and B2's diagnostics disposition are reused from `CODEX-2B-REPAIRS-RECHECK.md`; B3 and the detailing PASS remain bound to the separate text candidate `7ac938d61bbd7bf30a36e34197edbaef65f584f9`. Neither text review nor the broader B1/B2 matrix was repeated here.
- Manual blob: `008927f030dfa10e45789a45510c947b10ea2169`; catalogue: `316b11bf94f1455de2850dc920ccce3c58e12e2a`; build's G2 plan: `768b96f8ad71963f21a9dc76ec9970201393aecf`. The earlier text review's detailing/challenge blobs remain `7365428d8c5f03af75e768ae68ee97ed5fe8a7b1` / `4f75516db915dd4c2c4d5e21e639532b469f7498`.
- Root release state independently names accepted/public source `aaeaf8b6b2121b9fb8aba31917c8265649c43954` and recovery `efdd1b59a7592b1cecef0a0013c35b54a7a6315d`. Loaded repository software-design, kernel, architecture, workflow, testing, evidence and definition sources have no diff from that public source. Storage guidance was loaded for the retention check. PEM stayed cold: this is a bounded attribution/behavior recheck, not an implementation replacement or project-history-driven engineering choice. The personal-memory search supplied no slice-2b-specific evidence; all findings above were verified locally.

## What ran

One focused test process at a time, using `/tmp/claude-1000/ssds-runtime-20261115/bin/python -B` from the clone's `orchestrator/` with `PYTHONPATH=src`:

| Execution | Observation |
|---|---|
| `/tmp/codex-2b-b4-probe.py` on baseline, final harness | 1 test OK, 6.056 s; assertions confirm the expected injected and real-GC exceptions, rather than successful Admission |
| Same final probe on current build | 1 test OK, 5.985 s; same qualification |
| `-m unittest -v tests.ssds.test_gate_slice2b_readings.SubmittedRename` on current build | 1/1 pass, 5.573 s; submitted rename admitted and unrelated target refused |
| Static source/delta/authority checks | Production-source parity from prior reviewed build; accepted protocol-source parity for references listed above; `git diff --check` clean for baseline-to-build and prior-build-to-build |

Reproduction: checkout either exact revision in the disposable clone, then execute the probe with the environment above. The probe imports the existing signed fixture and exercises the production owners; only the injected tree-provider control is doubled. Actual-GC controls use the real Git reader. Temporary fixtures generate their own Git commits and signed temporary ledger entries through APIs; no repository project commit or ledger CLI command was made.

Retained evidence and SHA-256:

```text
/tmp/codex-2b-b4-probe.py
  115144915b2ebb85b5a319da7663155627eceed591ad27c9692e3511bc18fadc
/tmp/codex-2b-b4-baseline-final.log
  3915158ae90f9aa0110ec4893e90ac0adf1a4cb98812d296d2cb1623f91d41b0
/tmp/codex-2b-b4-candidate-final.log
  d0007c632d3c20ffb6bd5a8bd1e80d13c4c0a64d65a9b74fb37590d065f4b600
/tmp/codex-2b-b4-signed-test.log
  97f4eb059421da16612b7d78ecf92e31e8aca19595e5d2df9fb0c993bcbdde1c
```

The initial probe wrongly expected baseline `REF_TARGET`, producing a harness `KeyError` before fault injection (`/tmp/codex-2b-b4-baseline.log`). The corrected probe records each readable outcome instead, then asserts the missing-tree behavior; its baseline/current runs are retained as `baseline-v2.log` / `candidate-v2.log` under the same `/tmp/codex-2b-b4-` prefix, with script `/tmp/codex-2b-b4-probe-v2.py`. The final harness additionally supplies `Admission.product` explicitly and proves live-ref GC protection. No product change followed these observations.

Handoff SHA-256: `b3df560050f4cc1b29d4d452ff2ec453a9f1b05141ab2a9502d1d26c652852b2`; prior review: `435cf9530610e7b5640e7d2b2eee7ab5b74ee09b53486226b3d08441789ec58e`.

**Not examined or certified:** full suite or complete slice acceptance matrices; all possible new-search-only failures; normal Dispatcher workspace/ref retirement; all retained-reader consumers; production missing-object recovery, crashes, witnesses, concurrency, scale or frequency; cross-build caches/frozen-system parity; renewed B1–B3 text/implementation review; the coverage-refresh design; positive gates; scientific D1/D2 validity. Existing broader required acceptance remains owed. No network, push, install or real-ledger command ran; `~/.ssds` was untouched. Main checkout remained `e5383ffef79f5aeda88c26be7d14cc63ad9c42ee` with tracked state clean; only this report was written in the main repository, preserving unrelated untracked work.

## Three required answers

1. **Material findings:** B4's regression attribution is disproved for its deciding trajectory. The actual missing-candidate availability failure and R117 retention gap remain open with the owners and next step above. SC-7B0S2-W1 remains unresolved. No material empirical scientific finding was identified. No agents were launched; material tool findings and the failed harness attempt are reported here.
2. **Realized results / gate evidence and null envelope:** yes, this work ran technical fixture results and prepares bounded review evidence. Examined: both revisions' signed unrelated-result behavior, injected and actual missing candidate trees, live-ref GC protection, dedicated-ledger candidate presence/entry parents, recurrence/frame/retention code, selected composed reader paths and the added signed test. Materiality basis: controlled Admission outcomes, replay availability and retention of referenced evidence. Materially unexamined areas are listed above. No scientific dataset, empirical result or scientific interpretation was evaluated; no consequential scientific judgment relies on accepted D1/D2 authority. No product retention/projection behavior was changed. This report and temporary logs retain AI assertions and fixture observations, not stakeholder acceptance.
3. **Variants, selection and lineage:** yes. Runtime comparison used **two unchanged product revisions**, baseline and current build; static reuse comparison additionally bound `97c1a041`. The probe had **three successive harness/input revisions** and **five invocations**: initial baseline failure; corrected baseline/current pair; final baseline/current pair with explicit product wiring and live-ref GC control. The added author test ran once, separately. Final probes each examine readable, injected-unavailable and real-GC states, with a live-ref control. Selection criterion was discrimination of regression attribution and retention protection, not favorable Admission outcomes. Fixture records were synthetic and reused author infrastructure; there was no held-out dataset, split or held-out validation. Probe lineage reuses the earlier signed review trajectory and `SchemaFixture`; product lineage is `5197b188 → 0ebdd59d → 97c1a041 → a2d0b3e0`. Earlier review/author search history is only partially available in the prior record; these are this turn's counts, not a total campaign count. No repair or conceptual option was implemented or selected, and no delegated trials were double-counted.

Asserter: Codex, GPT-family AI reviewer. Revisit the availability finding after its real owners supply retention/reader/failure-path evidence; revisit the bounded repair verdict if a new-search-only counterexample or a material source change appears. This record supersedes only the prior B4 regression attribution and its resulting bounded repair NO-PASS, preserving the observations, broader open obligations and authority boundaries.
