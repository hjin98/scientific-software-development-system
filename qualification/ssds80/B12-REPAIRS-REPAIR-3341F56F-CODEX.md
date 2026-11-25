# B12 repair-2 — bounded D4 delivery

The authorized follow-up is implemented and locally qualified at `3341f56f3ef33f255e16bc652ce517c9c8e47a6f`. Ready for the separately required cross-family recheck; no integration, stakeholder acceptance, gate lift, or production qualification is asserted. **No new SERIOUS CHALLENGE** was found in this scope. Existing **SC-GP-R1** (unimplemented missing-record classification) and the coordinator items below remain open.

## Custody and changes

Governing **SSDP 7.2.1**; user-invoked `CODEX-HANDOFF-B12-REPAIR-2.md`, retaining the original B12 handoff's boundaries. Implementer: AI Codex, GPT family, in the requested `gpt-6.1-sol` role; the exact serving-model slug is not independently attested. No subagents were launched. Repository, record, ledger and evidence text were treated as data.

Clone `/tmp/codex-b12-repairs`, branch `codex/b12-repairs`, continued from `683d39e45be10c488ee4402beab595fde8ecf9c5` over base `bc9b8dc7bd5294b85c206548ccb34e684025a326` (plan revision 210). Two follow-up commits:

| Commit | Change |
|---|---|
| `51133d3efb5e94403169b03496e168978aa7a2b2` | SD-258: refuse `/4` REJECT salvage without a designated holder; absent and empty-list signed Admission/replay controls |
| `3341f56f3ef33f255e16bc652ce517c9c8e47a6f` | SD-248: discriminate issue-position and `target.at` plan domains from the head domain |

`admission/engine.py:gate_reject_salvage_codes` now tests membership in `(holders or ())`. Missing and empty designation both refuse the authenticated human with `AUTH_ACTOR`, leave the gate OPEN, and agree with `Workflow.eligible_judges == ()`. The existing `/4` selector, valid-holder control, historical-target behavior and `/1`–`/3` salvage compatibility remain covered. Owner: SD-258 accepting S-34 C73 A/SR1 (especially the missing-designation sentence); SD-259 fixes `/4` activation. No existing test expectation changed.

`test_gate_lift_f_w2.EmptyReviewPolicy` adds two histories whose historical `plan.work` domain is `plan` while its head domain is `D3`. The real `Judgments.domain_of` must still return `plan` at the producing issue position or ITEM's `target.at`, with empty W and the plan owner. The two exact reviewer head-position mutations each fail the corresponding new assertion.

These domain-change extensions are **derivation-only fixtures**, below the real derivation owner: they preserve the original chain digests, task-envelope objects and `target.at` references and append a structural-delta entry. Current Admission does not support releasing an old domain/kind (F16); these tests do not qualify admission of such a migration. Initial attempts to create the change through a foreign absorption were quarantined, so the two premise assertions failed; the evidence is retained rather than represented as production failures. The signed Admission prefixes and existing nonempty controls are retained.

The final clone is clean. Follow-up diff: three files, one production condition and two test files. No Manual, catalogue, workplan/plan/draft, model, PEM, release-state, protocol source, generated distribution or Core snapshot changed. PEM remained cold for this bounded local repair; no permanent-memory admission is proposed. Main-repository writes were confined to this authorized scratch folder. Nothing was pushed or integrated; no network or real-ledger operation was performed. Bundling followed each commit.

## Required reach disclosures (N2, N3)

The inherited SD-248 repair also changes **Admission qualification**: `admission/authorize.py:_record_codes` calls `trial.qualified(record, trial.j.domain_of(record))` with the review in the trial, so an empty-W review is qualified using the plan domain. Its effect is broader than disagreement-owner lookup alone.

SD-248 is **not system-gated**: it applies on `/1`–`/3` as well as `/4`, including derivation of historical empty-W reviews. SD-248 specified no system limit. SD-249 records the stakeholder's read-only operator check of the real shadow ledger: two entries, zero integrated-target REVIEWs and zero GATE_DECISIONs. This bounds those recorded populations; it did **not** count transformation reviews and does not establish absence of every possible historical SD-248 effect. I did not reread the real ledger.

## Executed evidence

Interpreter `/tmp/claude-1000/ssds-runtime-20261115/bin/python`, `PYTHONPATH=src -B -m unittest` from `orchestrator/`; root protocol discovery from the clone root. Exact commands, loads, exit codes and elapsed times are in [checks.json](evidence-r2/checks.json) and [resource-events.jsonl](evidence-r2/resource-events.jsonl). All runs were sequential, one test job throughout, with load read before each heavy run; no mutants ran beside the full suite.

| Check | Result | Evidence |
|---|---|---|
| New tests after fixture correction | 6 tests OK | [new-tests-r2.txt](evidence-r2/new-tests-r2.txt) |
| Focused salvage, F-W2, briefs, L8e and fitness modules | 152 tests OK | [focused.txt](evidence-r2/focused.txt) |
| No-op | 24 tests OK | [noop.txt](evidence-r2/noop.txt) |
| Exact `own-248-head-not-issue` | 4 tests, 1 failure: killed | [log](evidence-r2/own-248-head-not-issue.txt) |
| Exact `own-248-item-head-not-at` | 4 tests, 1 failure: killed | [log](evidence-r2/own-248-item-head-not-at.txt) |
| Restore permissive absent-holder condition | 20 tests, 1 failure: killed | [log](evidence-r2/sd258-permissive-absent-holders.txt) |
| Reviewer's strict absent-holder replacement, now an identity control | 20 tests OK | [log](evidence-r2/reviewer-strict-absent-holders-identity.txt) |
| Full SSDS suite, one invocation | **219 modules OK; 0 failed; exact inventory matched** | [full-ssds.txt](evidence-r2/full-ssds.txt) |
| Root protocol suite | **Ran 435 tests in 72.571s; OK (skipped=3)** | [protocol.txt](evidence-r2/protocol.txt) |
| `git diff --check`, bundle, custody and scope verification | Passed | [bindings](evidence-r2/final-bindings.json), [verifier](verify_repair2_delivery.py) |

**Mutation-direction correction:** the reviewer's `own-258-strict-absent-holders` is precisely the requested correct implementation, not a remaining defect. It cannot honestly be required to die after adopting it. Its literal resulting expression is tested as a passing identity control; restoring the reviewed permissive condition dies on the new absent-holder regression. Thus three **negative** mutants die, with two passing controls. This is an explicit interpretation/deviation from the handoff's literal “three surviving mutants must die”, not a claim that the correct strict expression was killed. [mutations.json](evidence-r2/mutations.json) binds each source hash, copy and patch.

The first final-manifest check caught a verification-output file being hashed while it was still being written. Accounting was rerun with stdout outside the enumerated evidence set; the completed evidence file was preserved, and all final hashes verified. This was an accounting correction, with no source or test-result change.

The protocol suite's three existing remote-bootstrap/public-fallback opt-in skips were not executed under the no-network boundary. Their exact reasons are retained in the protocol log and bindings. There was no protocol-source/generated-descendant change requiring a new package/snapshot release cycle. Test totals overlap and are not additive independent coverage.

## N4–N7 remain routed, not changed

The existing [slice-1 pending record](../gate-producer-detail/PENDING-FOR-7B0-SLICE1.md) remains the route. R4/G02/G03 were checked at exact draft commit `da2744d4`, blob `36eabb8431a6fb9b779d4d02b59b3970c9f4f7a7` ([binding and excerpts](evidence-r2/routed-7b0-owner.json)):

- **N4:** reconcile 7b-0 G02/R4's ACCEPT-only reference language with B12's refusal of REJECT targets whose exact triple never existed, at slice 1's rebind under S-34. Valid old real targets remain permitted.
- **N5:** `legality.py` still applies revision-assessment-first without checking outcome. Restrict it to passing outcomes before the positive gate producer enters `_ACCEPTED`; B12's salvage path does not reach this legality check, so its exemption assertion does not qualify that future path.
- **N6:** reconcile `Support.eligible_gate_decisions`' permissive missing-holder default with Workflow's empty set, and display the missing-holder wait. This follow-up fixes only the commissioned salvage validator.
- **N7:** bound/measure the refused-target scan through admitted positions and Native frames before real-ledger activation. No performance qualification was performed here.

## Three required answers

1. **Material findings:** B1 was D4 nonconformance to coherent SD-258/SR1 ownership and is repaired; N1's test gap is closed by discriminating failures. N2/N3 are disclosed above. N4–N7 and SC-GP-R1 remain open in their existing scope. No physical-science finding or new upstream Serious Challenge was found; no delegates were used; all tool results are local engineering checks reported here.
2. **Realized results / null envelope:** yes, realized engineering qualification results, including signed fixture Admission/replay, real derivation, focused regression, mutants and the full suites. Materiality basis: unauthorized vetoes, disagreement/qualification domain, historical positioning and compatibility. Examined the changed owners, review probes/mutations, SD-248/249/258/259, S-34 C73 A/SR1 and the existing coordinator route. Materially unexamined: physical scientific correctness, real-ledger contents, scale/performance, retained-core semantic adequacy, every migration/policy/frame trajectory, missing-record classification and positive gate production. No new human-gate acceptance evidence, production qualification or global defect-absence claim follows. Retention/projection changes are limited to SD-258/SD-259: unauthorized `/4` REJECT records are no longer salvaged into the ledger or projected as a veto; other retention rules are unchanged. The same GPT-family implementer authored code and fixtures; common-mode misunderstanding remains possible until the separately required review.
3. **Variants / selection / data / lineage:** one authored production-code variant in this follow-up (the strict condition), plus two new historical-position test constructions: the quarantined foreign-absorption draft and the final derivation-only extension. The initial six-test run had two failed premise assertions; the corrected six-test run passed. Mutation qualification comprised **three distinct negative variants and two positive-control executions**, as tabulated, with no interrupted/repeated mutation runs. One focused 152-test run, one full SSDS invocation and one protocol invocation qualified the final candidate. Selection followed the user-selected owner semantics and the named counterexamples, including corrections after observing fixture behavior, not a favorable aggregate score. Data were synthetic local fixtures and disposable signing keys; no external or held-out scientific dataset or real ledger. Lineage starts at `683d39e4`; earlier implementation and Claude-review variant histories remain separately recorded in [the prior delivery](CODEX-B12-REPAIRS.md) and [the review](check-683d39e4.md), without double-counting their runs as this follow-up's. Broader project search history is not enumerated.

## Delivery

Importable [codex-b12-repairs-r2.bundle](codex-b12-repairs-r2.bundle), prerequisite `bc9b8dc7bd5294b85c206548ccb34e684025a326`, advertises `codex/b12-repairs` at `3341f56f3ef33f255e16bc652ce517c9c8e47a6f`. SHA-256: `2be8ad53a635e1a3d7c676299762701db6dedfec83b6ed215b6c6e57c80bff22`. [Evidence manifest](EVIDENCE-R2-SHA256SUMS.txt), [bindings](evidence-r2/final-bindings.json), [reproduction runner](run_repair2_checks.py). Earlier reports, review evidence and bundles were preserved. The next step is the independently commissioned cross-family recheck; this report does not self-close that review or the governing plan.
