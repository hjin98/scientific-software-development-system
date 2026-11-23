# G2 revision 11 repair 2 — HUMAN judge fallback

Governing **SSDP 7.2.1**. Asserter: AI, Codex GPT-family implementer; no delegates.
**No SERIOUS CHALLENGE.** Bounded D4 repair implemented; local checks pass. Independent recheck and acceptance are not claimed.

- Clone `/tmp/codex-g2r11`, branch `codex/g2r11-repair`.
- Commit **`f002b6f9330712a9d1aa9b2afb75d78e19abd7c6`**, parent `ca630ba99e4ecaa62671ad2e5fd4c1605496e3db`.
- Bundle [codex-g2r11-r2.bundle](codex-g2r11-r2.bundle), range `5ce7068e..codex/g2r11-repair`, created immediately after the commit and verified.
  SHA-256: `8b080e663870f2901c1e8099cad25ccbb7d3b4ed15c40db7883ebfc654e299b9`.
- Exact owner blobs: [bindings.json](repair-2/bindings.json). Revision 11 workplan blob `d08bc4b1b132f10e77f616132387c68f036da871`; Manual blob `38f75696a94a3eb8565fccb3f09f2eba6bbc09c9`.

## Owner reading and change

Verified before editing: Manual §10.2 assigns the holder; §10.3 permits an unbound answer only from an authenticated human and prohibits stranded dispatch. Admission `authorize.authorize` rejects an envelope unless its role equals the holder and belongs to `ROLE_TEMPLATES`; `HUMAN` is absent from those templates (`derivation/roles.py`). `Workflow.answer` implements the bound-or-human rule. SD-245's eligible fallback for a HUMAN holder therefore ranges over humans. The finding is correct; no authority amendment is needed.

Only `dispatcher/schedule.py::select_judge` and `SelectorScope` in `tests/ssds/test_gate_lift_g2r11_repair.py` changed. After revocation, a HUMAN holder now selects another eligible human, then the same eligible human, then `None`. The repair removes `or eligible` from the human filter and retains the existing revoked-judge preference. Eligibility, readiness, no-revocation behavior and every non-HUMAN path are unchanged.

**Expected-value scope reconciliation:** the handoff says to correct “two” values but explicitly preserves no-revocation behavior. Consequently only the post-revocation agent-only expectation changes, from `Judge(FRESH_REVIEWER, "HARNESS")` to `None`, with Manual §10.2/§10.3, Admission and SD-245 citations in the test. The no-revocation expectation remains the fresh agent, with an explicit scope comment; its pre-existing admissibility defect remains disclosed. Another-human preference stays unchanged. Added same-human fallback and non-HUMAN preservation tests, plus an empty-eligibility subcase. This supersedes the earlier repair report's interpretation of the agent fallback.

## Required limits

**N3 remains:** `select_judge` has no production caller; production references are its definition and exports only. No issuance/consumer qualification is claimed.

**READY with `None` is possible at the synthetic boundary.** [Readiness probe](repair-2/probe-readiness.py) builds a signed HUMAN-held recovery history. Actual eligibility includes humans: readiness is READY and selection succeeds. Replacing only eligibility with `(agent:fresh-reviewer,)` leaves the real `Workflow.readiness` READY while the real selector returns `None` ([output](repair-2/evidence/readiness.log)). Readiness checks eligibility independently. This does not establish a reachable no-human ledger history. Readiness was not changed.

## Executed evidence

SSDS commands use `/tmp/claude-1000/ssds-runtime-20261115/bin/python -B`, from the clone's `orchestrator/`, `PYTHONPATH=src` (probe: `src:.`).

| Check | Result | Evidence |
|---|---|---|
| Focused repair, rebase, item-level and routes modules | 42 tests; 3 inherited expected failures; no unexpected failures/errors | [focused.log](repair-2/evidence/focused.log) |
| SelectorScope alone | 5 tests OK | [selector-focused.log](repair-2/evidence/selector-focused.log) |
| Full SSDS, once, all `test_*.py` modules | **207 modules, 4067 selected tests: 4054 ordinary passes, 3 expected failures, 10 skips; no unexpected failures/errors** | [counts](repair-2/evidence/full/summary-counts.json), [module results](repair-2/evidence/full/results.json), [logs](repair-2/evidence/full/summary.txt) |
| Agent fallback restored mutant | KILLED: real assertion returns an agent where `None` is required | [fault log](repair-2/evidence/mutants/agent_fallback_restored.log) |
| No-op mutant | SURVIVED; all 5 selector tests pass | [no-op log](repair-2/evidence/mutants/noop.log) |
| Whitespace, protected surface, clean clone, bundle | PASS; exact two-file delta; main tracked files unchanged | [static.log](repair-2/evidence/static.log) |
| PEM schema | Valid: 5 families, 0 notices | [pem.log](repair-2/evidence/pem.log) |

[Full driver](repair-2/run-full.py) uses the prescribed helper's identical module selection/interpreter/commands, retaining output and counts. At most two test jobs total; full driver used one while focused tests ran, then two, with one above load 24. Full launch loads ranged 4.37–10.26. Mutants ran serially, in separate local clones inheriting `os.environ`, before the full run. [Mutant driver](repair-2/run-mutants.py), exact patches and [results](repair-2/evidence/mutants/results.json) are retained; the kill is a semantic assertion, not an environment/import failure.

Setup errors remain visible: the initial focused invocation added a nonexistent `test_dispatcher_judges` module after 42 real tests ([record](repair-2/evidence/focused-initial.log)); the clean four-module rerun above supersedes it. The probe initially lacked `.` in PYTHONPATH ([error](repair-2/evidence/readiness-setup-error.log)); corrected execution passed. Neither error caused a product change or counted as a mutant kill.

## Boundaries and required answers

No push, network or real ledger. No Manual, catalogue, workplan, model, PEM, release-state, protocol-source, distribution or Core edits. No G2 exit, SD-234 check, deployment or stakeholder acceptance. Earlier protocol/model checks and the earlier mutant batch were not rerun or claimed current here; inherited strands, N6 and opt-in checks remain as disclosed in [the parent report](CODEX-G2R11-REPAIR.md).

PEM remains bound to the workplan's integrated base `af0455753e20ee54a969c844872e29e270007211`, memory blob `1561797125622f355f84eb27319f87e8fa4227d9`, independently verified on designated `main`; no branch overlay. All five canonical family metadata sections were considered. [HAS](repair-2/HAS.yaml): DS-001 applicable to bounded evidence claims; PC-001, SP-001, SP-002 and FF-001 outside this mutation scope. Coverage is PARTIAL, not absence evidence. No memory promotion/update or plan lifecycle closure is warranted or performed.

1. **Material findings:** the post-revocation HUMAN agent fallback is repaired. The preserved no-revocation defect, absent production caller and synthetic READY/None mismatch remain above. No scientific findings or new Serious Challenge.
2. **Results/evidence/null envelope:** prepared bounded D4 recheck evidence for the gate-lift build; no scientific realized results or G2 gate acceptance. Examined: real selector with controlled eligibility, signed human recovery histories, real readiness with an explicitly synthetic eligibility substitution, full SSDS regression, two mutants and static custody checks. Materiality: preserve an admissible HUMAN answer and the authorized mutation boundary. Unexamined: production selection/issuance, reachable no-human history, real ledger, operator qualification, empirical scientific validity, concurrency/scale qualification and inherited skipped/deferred obligations. Logs, scripts, patches and bundle are retained as AI-reported evidence; temporary fixture ledgers are not archived. No scientific-result retention or product-projection change. No consequential judgment relies on D1/D2 scientific authority; no scientific tension-search claim.
3. **Variants/data/lineage:** one repaired production candidate; two mutant configurations (candidate-identical no-op and restored agent fallback), **two distinct local executable source configurations**, five selector test methods per mutant. The probe examines actual and agent-only eligibility on one history. Selection follows task-fixed holder semantics and boundary discrimination, not a fitted metric. Synthetic scratch ledgers and reused development fixtures; no held-out scientific data or scientific analysis/model/parameter search. Test reruns overlap and are not independent variants. Earlier lineage is retained in the parent report's required answer 3 and [build report](CODEX-G2R11-BUILD.md): three earlier repair configurations, 18 overlapping mutant kinds and an earlier lower bound of ten substantive production/fixture configurations; these counts must not be summed. Unknown transient/pre-base search intervals remain; the local count is not an exhaustive whole-history count. No delegates.

[SHA-256 manifest](repair-2/sha256-manifest.json) binds this report, inputs, bundle and retained repair-2 evidence.
