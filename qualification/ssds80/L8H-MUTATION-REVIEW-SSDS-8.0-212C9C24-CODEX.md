# Independent L8h mutation and parent discrimination

**PASS within this bounded qualification scope: 34 final mutants killed, no-op survives. No unresolved survivor or new production blocker/Serious Challenge.** This is independent mutation/parent discrimination for R180/tests 8, not the complete implementation review or assembled acceptance. Whole-suite/Core/snapshot evidence remains owned by the coordinating reviewer. Staged L8n human AMEND, L8m attention answers and F1 limitations remain open as the plan declares.

Reviewer: Codex `/root/review_l8f`; no further agents launched. Date 2026-11-13; governing SSDP **7.2.1**, gate-lift plan revision 154/155 §4.10 R173–R180 and Tests owed (L8h) item 8. Product code was authored by the parent, not by this reviewer. Earlier two-integration feasibility work by this reviewer did not author the L8h implementation.

## Subject, snapshots and command

- Frozen candidate clone: `/tmp/ssds-codex-20261113/l8h-build`, commit **`212c9c24fc139aa210e6d81bf6c9b9f33a8d323d`**.
- Parent source: **`441df1be8851aa9091c2d0a6244627cc8874ba73`**, exported read-only with `git archive`. It contains the detailing but lacks L8h product behavior.
- Final L8h test SHA-256: `87e5d48648c86d00943274b263d90db9a0c1ff00d21152932c85853c1d028636`.
- `frozen-subject.json` records exact commit and SHA-256 of every source Python file plus the final test file. Its SHA-256 is `dfeb928335eca195755245972e5fdb1e88d781c3d0f0c271d1ac3d93c92df16a`.
- `source-snapshot/` was frozen before mutation preparation; its contents exactly matched the final candidate source (no source drift). Tests were refreshed after the parent's explicit stable signal; `test-snapshot-preliminary/` retains the initial test corpus, and `test-snapshot/` is final. No test or source was edited in the build checkout. Its tracked status was clean at final inspection.
- Interpreter `/tmp/claude-1000/ssds-runtime-20261112/bin/python`, Python 3.13.13. Every child unittest process used `PYTHONDONTWRITEBYTECODE=1`, `PYTHONPATH=src:.`, cwd its own copied orchestrator, and a per-case TMPDIR. Four isolated workers run independent variants.

Reproduction (using the already-retained snapshots; do not use `--freeze-tests` to change them):

```sh
/tmp/claude-1000/ssds-runtime-20261112/bin/python /tmp/ssds-codex-20261113/l8h-build-evidence/mutants/run.py --run
/tmp/claude-1000/ssds-runtime-20261112/bin/python /tmp/ssds-codex-20261113/l8h-build-evidence/mutants/run-parent.py
```

A named case can be selected, e.g. append `M25_guard_retained` to the first command. `specifications.json` gives each exact source replacement and selected real tests; every case directory holds `change.patch` and complete `output.log`. `matrix.json`, `matrix.md` and `final.log` are the final machine/readable outcome matrix. Some snapshots/manifests include unrelated unchanged source because they are an executable copy, not an assertion that all those files are materially affected.

## Final observed result and coverage mapping

**35 named final variants:** one no-op, 33 product mutants, one qualification-instrument mutant. **34 killed / 1 survived (the no-op only).** Final matrix ran **215 unittest test executions**, including no-op's entire **38-test L8h module, PASS in 48.779 seconds**. The selected inherited L8e member/lifecycle/genesis guards run under the broad-guard mutant. No failure was a syntax, indentation, missing-import, missing-module or unittest-loader failure. Errors from an expected missing newer/decision or real recursive dependency are behavioral discrimination, with tracebacks retained.

| Obligation | Final cases | Protected boundary / observation |
|---|---|---|
| omit each RECONSULT trigger | M01–M03 | Production queries/workflow fail none/UNQUALIFIED/policy-age expected obligations. |
| wrong age bound/clock; suppress aged adverse | M04–M06 | Triggers fail inclusive/below-limit or every-outcome configured age behavior. |
| wrong latest/target; standing base and compromise | M07–M09, M30, M34 | Production latest reader, old/local triple separation, base/revoked/blocked/continuity/compromised-key behavior. |
| UNQUALIFIED supersedes old acceptance | M10 | Real consult/signed Admission path rejects inappropriate supersession; no proxy import result is used. |
| historical accepted vs current; wrong subject/head; omitted newer | M11–M14, M32 | Real Dispatcher producer/Admission and unaccepted-tip observations discriminate the bad newer source. |
| local EXTERNAL rev/Git commit vs producer rev; scope-only trigger | M15, M16, M31 | Advisory's signed/fixture observation comparison fails equal-producer-rev case; pin movement is not miscounted as comparison evidence. |
| omit e / add routing plan to semantic key | M17, M18 | Two local units/key identity and genuine principal issue/routing-change integration tests fail. |
| permanent latch | M19 | A fresh newer key is incorrectly suppressed; production decision list is missing where test expects the new decision. |
| advisory becomes a block | M20 | Actual consumer integrating request is withheld by mutated integration_due (`status` unmet), so the two-real-integration test fails. |
| wrong answer/display outcomes; ignored historical issue role | M21, M22, M29 | Production answer predicate, genuine signed principal/human paths, and rendered outcome set fail. |
| head-plan contract substitution / own-result dependency | M23, M24 | M23's live-head obligation lookup actually produces RecursionError in IssueBasis/PrincipalUpdates. M24's forbidden own-result conformance read is caught by a delegating dependency tripwire; no fake recursion is claimed for M24. |
| narrow guard retained / unrelated guards broadly dropped | M25, M26 | Real Producer + MultiRepository fail for retained newer gate; broad guard lift fails the real-schema-valid Admission/guard tests plus inherited guard surfaces. |
| advisory consumer missing | M27 | Producer emits and Admission accepts newer, then real source-to-decision tests find no advisory. |
| ABSORPTION substituted for owed integration | M28 | Disposable existing L7e fixture uses real nonpublisher Admission.absorb and final candidate ref; MultiRepository fails exactly `ABSORPTION != ADMISSION` at its entry assertion, not a final-tree comparison. |
| mechanical work becomes agent task | M33 | RECONSULT holder/scheduling separation fails. |
| no-op control | M00 | All 38 new-module tests pass; the changed/dependency-tripwire cases are not intrinsically failing. |

**The three explicit partial builds are directly exercised:**

- **M25:** producer writes newer but guard remains → real newer consultation refused; both Producer and MultiRepository fail.
- **M27:** producer + guard lift present, advisory consumer omitted → real accepted newer record exists, no decision follows; both classes fail.
- **M14:** advisory consumer + guard lift present, real producer omitted → actual consultation has no newer; both classes fail.

These are source-to-record-to-decision tests, not seeded newer-only witnesses. Their detailed logs preserve both the producer and actual two-governed-integration case failures.

M28 is deliberately a **qualification-instrument** mutation, not a claim that the implementation proposes absorption. The disposable fixture still executes the real absorption owner and makes the final product ref look right; the actual integrating-entry oracle detects the substitution. The owning build fixture/test/source remains unchanged.

## Preliminary survivor and repair to qualification

The preliminary matrix used the then-current tests and had one extra survivor: **M24**, a production dependency mutation that asks `Workflow.conformance(result_id).classes` inside the newer condition derivation. On the clean principal result it did not change observed output, so the original PrincipalUpdates test passed. I reported the exact patch and selected test to the parent before finalization. This is evidence of an uncovered dependency prohibition, not a production bug or an invented assertion that recursion occurred.

The parent added a delegating spy in `PrincipalUpdates.test_real_principal_amend_and_post_answer_contract`: it executes real `Reports._newer_externals`, delegates every conformance call to the original owner, and asserts the family's own answer TASK_RESULT is not requested. The no-op passes this; M24 fails the exact requested-id assertion. This tests the forbidden dependency while leaving its actual semantic owners executing. M23 separately demonstrates a real RecursionError from a plausible live-head short circuit, so recurrence protection is not justified by terminology alone.

The preliminary M28 first called absorb through a publisher-composed Admission and met its API refusal. I refined it to the existing nonpublisher Admission so actual absorption occurs and the intended entry-kind assertion kills it. That initial API failure is **not** counted as qualification of the ADMISSION-vs-ABSORPTION oracle. The preliminary outcome is retained in `preliminary.log`; `refined-absorption.log`, the frozen tests and the final case patch retain the successful entry-discriminating construction. The first API-rejected construction is described here and was not credited as a final kill.

## Applied patches for M20 and M28

The raw machine specification used identical placeholder replacements for these special cases. The runner applied the patches below. The JSON string preserves each exact patch, including its final newline and blank context lines. The raw specification and original verdicts are retained.

Raw specification SHA-256 `5aa38db116021c5bbc5823e1d8222f4f75c8e2b1f94c7237652bc8c914d50599`.

**M20_advisory_blocks**

Patch SHA-256 `e41bd0ed4a7a70250b92f96deca57d87651ac96d15d405a207de0210e04033ba`.

```json
"--- src/ssds/dispatcher/requests.py\n+++ src/ssds/dispatcher/requests.py\n@@ -108,6 +108,8 @@\n     s = workflow.s\n     head = s.h.head(s.n)\n     unmet: set[str] = set()\n+    if any(o.kind == \"COORDINATE\" and \"external\" in o.target for o in workflow.obligations):\n+        unmet.add(\"status\")\n     claimed = next((i for i in [*workflow.items.all, *(p for i in workflow.items.all for p in i.parts)]\n                     if i.pending is not None and i.pending.transformation == x), None)\n     contract = workflow.contract_pending(x) if claimed is None else None  # R125: case C's CONTRACT candidate\n"
```

**M28_absorption_proxy**

Patch SHA-256 `cb0e748a2adbd1cae4ba7f5e5d4445402a69fa914cd9828351011bf33c58466e`.

```json
"--- tests/ssds/test_gate_lift_l7e.py\n+++ tests/ssds/test_gate_lift_l7e.py\n@@ -154,20 +154,12 @@\n         return fence\n \n     def integrated(self, paused: bool = False):\n-        \"\"\"The item's integration ``n`` by a composed incarnation (with its publisher paused, when asked): returns\n-        ``(admission, n, B_n, C_n)``. Its review is admitted first.\"\"\"\n-\n         self.review()\n         b = self.head()\n         admission = self.composed()\n-        if paused:\n-            with PAUSED:\n-                decision = self.submit(admission)\n-        else:\n-            decision = self.submit(admission)\n-        self.assertEqual((decision.decision, decision.reasons), (\"ACCEPT\", ()), decision)\n-        n = self.last().position\n-        return admission, n, b, self.last().entry[\"admission\"][\"admitted_commit\"]\n+        self.set_ref(self.cand)\n+        self.admission.absorb(self.entries(), self.cand)\n+        return admission, self.last().position, b, self.cand\n \n     def fenced(self, paused_fence: bool = False):\n         \"\"\"``n`` integrated by an incarnation paused before its swap; another incarnation fences it after the wait\n"
```

## Parent discrimination — intended failures, preserved controls

Final parent batch: **15 tests, 4 intended failures/errors, 11 controls pass**, 10.270 seconds. `parent441df1/output.log` and `command.json`, `run-parent.py`, `parent-final.log` retain exact command and observations.

- `Triggers.test_reconsult_when_none_stands`: no RECONSULT exists on the parent (empty result/unpack error).
- `AtAdmission.test_schema_valid_newer_is_admitted_other_guards_remain`: **first asserts `record_violations(rec) == []`**, then fails because parent guarded_member returns True. This is the intended member-gate discrimination, not a malformed-schema kill.
- `Producer.test_newer_recorded_only_when_different_same_qualified_derivation`: actual consultation emits no newer on the parent, producing the expected missing-field error after the existing source/Admission path.
- `MultiRepository.test_two_governed_integrations`: real producer integration runs, but actual consultation has no newer; the missing observation fails its source-path assertion. Its integrating-boundary feasibility is independently established by the prior unmodified-parent diagnostic, not inferred from this truncated test run.
- Unchanged F1 refusal and inherited schema/read/admission tests (`test_phase_g_step8b`, including imported inherited path cases) pass. Eleven passing controls are not represented as evidence of new behavior.

## Null envelope, variants, lineage and limits

**Engineering null envelope examined:** isolated, deterministic local fixture ledgers and products; expected unchanged current source; every chosen wrong change should alter its protected observable/forbidden dependency; the no-op should pass. Exact named alternative cases cover governing R180/tests 8 failure modes above, with current inherited guards and parent source as controls. Actual Admission, queries, producer, conformance, historical issue context, integration, publication and rendering execute where the selected claim requires them. No semantic owner was replaced to obtain an acceptance pass.

**Unexamined:** arbitrary alternative bugs, all combinations of mutants, every malformed schema outside the chosen guard controls, production scale/latency, real credentials/ledgers, network behavior, scientific/model outcomes, complete system review, total live process trajectories, and additional source variants not named here. The matrix cannot establish exhaustive correctness or independence from every common dependency. Killing all selected mutants supports this bounded qualification and does not manufacture acceptance of the broader plan.

**Variant accounting:** 35 manually selected named final engineering variants (1 no-op + 33 product + 1 instrument), derived from one frozen product snapshot and one final test snapshot. They are deterministic software qualification cases, not scientific analysis/model/parameter variants. Across this diagnostic the executed subprocess-test batches were 35 preliminary variants, 1 refined M28 rerun, 35 final variants and 2 parent batches = **73 unittest subprocess realizations**; logical cases are not counted as independent discoveries merely because rerun. M28 had two concrete constructions (initial API-rejected attempt, refined entry-discriminating proxy); M24's product source stayed unchanged while qualification added the tripwire. Source/tests/parent common lineage limits evidentiary independence. The total possible mutation search space is unknown and was not exhaustively sampled; no search-outcome superiority claim is made. Only final results above support the verdict; preliminary contradictory/surviving/instrument-error evidence remains disclosed.

This work produced no realized scientific result, scientific dataset/model analysis, D1/D2 inference or human scientific gate evidence. Scientific null/multiverse duties are not triggered; the engineering null and selection limits requested for this diagnostic are explicitly retained above.

Tools: `functions.exec` → local exec_command/write_stdin and Python subprocess/shutil/hashlib/difflib, read-only git archive/rev-parse/status, collaboration messages to parent. No subagents, model CLI, network, external repositories, real SSDS home/ledger, ~/.ssh, ~/.ssds, ssds.protocol import, build/root edits, commit/checkout/push or new fitness edge. Only disposable copies and their fixture repositories under `/tmp/ssds-codex-20261113/l8h-build-evidence/mutants/` were mutated. An initial runner syntax typo and initial non-existent cwd were corrected before the relevant executions; neither produced or was counted as a mutant kill. No remaining tool blocker or quota limitation.
