# Independent Codex review — L8f detailing and build

Review date: 2026-11-13. Reviewer: Codex subagent `/root/review_l8f`; no further agents launched.

**PASS for the bounded L8f detailing/build conformance and Challenge review. No new blocker and no SERIOUS CHALLENGE found. The coordinating reviewer has completed the assembled regression receipt linked below; the complete gate lift remains OPEN. A required unfinished check is not a pass.** This record does not accept L8g, the complete gate lift, a real ledger operation, G2/G3/G4, scientific validity, or deployment.

## Frozen subject and authority

- Repository: `/home/samjin/agent-skills/scientific-software-development-system`.
- Reviewed assembled HEAD: `2d79e8d8b564425170109702385ce0845e623dc1` (plan revision 153).
- L8f merged implementation: `efe4be131d580ef4f24d45fcd499929af1168159`, built as `a5a62393`. Inspected its diff against its first parent and the subsequent changes through reviewed HEAD. The later changes in L8f-owning files concern L8g's consultation/identity functionality, not the foreign-disposition branches.
- Governing protocol: SSDP **7.2.1**, resolved from root `PROTOCOL-RELEASE-STATE.yaml`: public semantic source `aaeaf8b6b2121b9fb8aba31917c8265649c43954`, recovery `efdd1b59a7592b1cecef0a0013c35b54a7a6315d`. No reinterpretation under a different protocol version.
- Governing workplan: `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md` §4.10, **R161–R166**, tests owed items 1–10; HEAD blob `177c8e8b795de30eafb59993933183e125f52099`. The stale revision-145 brief was used as scope leads, never as candidate authority.
- Parent reconstruction: G2 register S-2/S-3 (`workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md:218-220`, blob `c18f33c994b174c532d9e5a39402f7b777f3dc0f`); Stage S round §S-2 and §S-3 (`qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md:101-133,164-199`, blob `7831afcd9d2607fa54d181683f024c4b2df50e9e`); real stakeholder decisions SD-114–SD-117 and SD-187 (`qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md:679-694,1363-1371`).
- Accepted Manual: `orchestrator/docs/ssds-8.0-architecture.md` §5.10 and §18, blob `38f75696a94a3eb8565fccb3f09f2eba6bbc09c9`; catalogue §18.3–18.4, blob `90bf3eae031966bc7f2324082428ef33c381fd46`, used only through the settled register, not as independent architectural authority.
- Models read: `qualification/ssds80/models/intake_gl.py:111-146` (foreign disposition and standing), `cases_gl_intake.py` S-2/S-3. These are design evidence, not production owners.
- Routing read: repository AGENTS, `source/roles/software-design/SKILL.md`, shared abstraction kernel, architecture, workflow, testing, definition and evidence owners. All executable probes remain ordinary D4 qualification under unchanged D1/D2/D3 contracts.

## Findings and Challenge pass

**No new blocking finding.** The protected outcome is a foreign change's disposition without structural enactment or policy-root ownership leakage, with S-3 discharge and safe staged admission. Literal workplan compliance was checked against the parent meaning as well as against the proposed mechanism.

1. **Ownerless foreign dispositions (R161) are coherent with S-2 and SD-117.** Exact `{absorption}` shape is unowned, while `{absorption,key}` remains a delta (`derivation/judgment.py:336-344`). `owner`, upholding and authorization consume that owner result; disagreement route adjudicators explicitly honor `unowned` (`judgment.py:958`). `eligible_judges` for a disagreement reads those actual routes (`workflow.py:1753-1760`). Focused tests exercise human reassessment, route-less agent objection, waiting/human attention, and refusal of root-owner supersession. The root-owner refusal test is at `_record_codes`, as the plan explicitly permits, not falsely described here as a signed Admission run.

2. **The Admission branch preserves the shared chain (R162).** `engine.py:1174-1204` calls the foreign helper only to emit refusals; a passing record proceeds to shared `REF_REVISION`. Each delta reader is type guarded. `engine.py:1730-1758` checks foreign intake existence, exact identity minimum, dangling pure-absorption identity, then exact changed/added path membership. Empty quarantine paths and paths on other outcomes remain step-1 `SCHEMA_RECORD` (`ledger/schema.py:745-748`). The foreign branch does not silently import delta adoption semantics. I separately instrumented all three delta readers to fail on use and admitted all nine outcomes through real Admission.

3. **The gate lift is narrow (R164).** The guard exemption requires both the disposition kind and exact absorption target (`checks.py:294-298`); other carriers still reach their guard. `_ACCEPTED` gains only absorption for this kind, leaving offer unsupported. The focused suite covers the F1-passing reserved-leaf delta with its absorption identity basis, and lifecycle/genesis guard paths. My additional F1 probe covered all nine foreign outcomes and checked no append; every one remained refused before Admission. F1 is the real production composition's policy, exercised here on isolated fixture ledgers, never a real ledger.

4. **Supersession, standing and discharge preserve parent semantics (R163/R165/R166).** Existing same-kind/same-target and author/owner authorization is retained (`authorize.py:357-379`). The mapping `{change:a}` → `{absorption:a}` is local to disposition lookup (`workflow.py:433-453`); the investigator identity remains unchanged and the human dispose brief is ready without an agent task (`workflow.py:466-480`). An adverse disposition stands by existence; an agent or unattested human ABSORB does not stand. The focused end-to-end test proves both steps answered by attested human ABSORB with Sigma, Q, governance and realignment unchanged (`test_gate_lift_l8f.py:470-500`). My added author-reassessment probe separately ends a standing foreign quarantine through attested human ABSORB without changing admitted structure or structural quarantine.

5. **Views expose the correct answer target.** `queries.py:274-284` supplies `{absorption:a}` and each matching disposition's id/outcome/actor/standing using the same standing lookup as S-3. The focused tests exercise view and brief rendering. The extra L7e dump pin is an intended consequence of R166; author and same-family evidence describe exactly eight intake-object rows. I inspected that report and the test diff but did not independently repeat its byte-normalization experiment; central regression includes the current dump test.

**Challenge examination and retained limitations:**

- The disclosed R166 asymmetry is real: foreign disagreement has no root owner/adjudicator, but a challenge targeting that disposition routes through the root policy under GR26. `probe_challenge.py` directly reconstructs it at the real derivation/authorization owners: no disagreement route, root-policy challenge judge, attested UPHELD authorized by `_record_codes`, adverse disposition ended, independent ABSORB standing restored. This is bounded Scenario evidence, not end-to-end Admission evidence. It matches the explicitly retained and L10-disclosed mechanism; no new contradiction or inadequacy requiring a separate Serious Challenge was established.
- A non-standing ABSORB can still generate a moot disagreement/attention under a standing adverse record. R166 keeps the Manual §5.10(g) rule that a vetoed non-independent passing judgment still derives disagreement; its attention semantics remain assigned to C37/L8m. L8f does not claim those human-attention answers built.
- C39's potential ADMISSION-entry foreign-intake form, offer dispositions (L8l), the broader identity-existence gap on pre-existing delta basis forms, and L10's code/wording reconciliation remain explicitly outside this lift. No extension or closure is inferred.
- No scale, live human workflow, campaign, latency, robustness under hardware/process failure, external repository, or production-ledger evidence was produced. Linear ledger scans in this small local mechanism do not by themselves justify speculative optimization.

## Executed evidence

Interpreter: `/tmp/claude-1000/ssds-runtime-20261112/bin/python` → Python **3.13.13**. All tests used `PYTHONDONTWRITEBYTECODE=1`; independent probes additionally used `TMPDIR=/tmp/ssds-codex-20261113/l8f`. Source was imported from `orchestrator/src` directly, never via `ssds.protocol`.

1. **Focused regression, directly executed: PASS, 233 tests in 89.329 seconds.** Log `targeted-tests.log`. Reproduce from `orchestrator/`:

   ```sh
   PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src /tmp/claude-1000/ssds-runtime-20261112/bin/python -m unittest tests.ssds.test_gate_lift_l8f tests.ssds.test_gate_lift_l8d tests.ssds.test_gate_lift_l8e tests.ssds.test_phase_g_step4 tests.ssds.test_phase_g_step2c tests.ssds.test_phase_f_step4c
   ```

2. **Independent real-Admission probes: PASS, four tests in 8.664 seconds.** `probe_independent.py`, `independent.log`. Reproduce from `orchestrator/`:

   ```sh
   TMPDIR=/tmp/ssds-codex-20261113/l8f PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src:. /tmp/claude-1000/ssds-runtime-20261112/bin/python /tmp/ssds-codex-20261113/l8f/probe_independent.py
   ```

   The four cases cover all-nine no-delta-reader admission; all-nine F1 refusal with no append; a dangling-record-basis refusal beside a valid co-record retained by Admission; and author reassessment of foreign quarantine without structural enactment. The first probe attempt contained two probe errors (malformed `refs` grammar instead of a record basis, and comparing Structure object identity instead of its declarations). Those were corrected without changing production code or expected governed outcomes. Initial output is retained as `independent-initial-fixture-errors.log`. An initial script invocation also lacked tests on PYTHONPATH; rerun used `src:.`. A shell invocation using unavailable `python` made no edits; the explicit interpreter was then used.

3. **Independent Challenge route probe: PASS, one test in 0.022 seconds.** `probe_challenge.py`, `challenge.log`. Same command prefix as item 2, with `probe_challenge.py` as script. It tests production derivation plus `_record_codes`, with fixture-chain construction below those owners.

4. **Design models unchanged: PASS**, directly executed `PYTHONDONTWRITEBYTECODE=1 /home/samjin/miniconda3/bin/python -B -I run_models.py --seeds` from `qualification/ssds80/models/`. `models.log`: all settled misses zero, all specified refuted readings reproduced; intake has 45 cases; seeds OK.

5. `git diff --check efe4be13^ efe4be13`: PASS. Tracked worktree clean before and after. Existing untracked home/config/scratch residue was neither changed nor treated as candidate source.

6. **Coordinating receipt: complete.** The primary reviewer executed 159 shadow modules / 3,169 tests (10 existing skips). The initial checkout's only failure was fitness scanning pre-existing untracked scratch copies; the same candidate's 35 fitness tests passed in a clean local clone. The other 158 modules passed in the original checkout. All 395 Core tests / 13 modules, wheel/sdist installed-product checks, and protocol snapshot/frozen-profile checks also passed. These are coordination-supplied executions, not part of my 233 direct tests. See [L8FG-ACCEPTANCE-RECEIPT-SSDS-8.0-2D79E8D8-CODEX.md](L8FG-ACCEPTANCE-RECEIPT-SSDS-8.0-2D79E8D8-CODEX.md) for exact scope, failed-first-run disposition and reproducible commands.

## Reused author/reviewer evidence — not represented as my executions

Read `/tmp/claude-1000/l8f-buildcheck/claude/record.md` and checked its claims against parent contracts, current diff and focused coverage. It reports 21 mutants (20 killed, no-op surviving), parent discrimination, full tests.ssds pass, and L7e eight-row dump normalization. The type-guarded branch-order mutant is equivalent; unguarded-reader variants are the discriminating alternatives. I did not rerun that mutation campaign, parent-source campaign or dump-normalization experiment. My own direct boundary probes add separate qualification evidence without reimplementing the Admission owner. The author-reported two top-level environment errors are not automatically transferred to reviewed HEAD; the coordinating review owns current broad environment/acceptance disposition.

## PEM/HAS and historical applicability

The coordinating reviewer independently resolved and validated integrated memory on designated `main`: commit `af02a1ac6236e51e99fec3b981f88c0fa3317699`, accepted PEM blob `e389eea6f0820760d7fe8e0b9ea1d7e4b923b621` under SD-144; schema 1 valid, five families, zero notices. This is coordination-supplied provenance, not my independent validation. The branch's old protocol-project blob `1561797125622f355f84eb27319f87e8fa4227d9` is not a validated SSDS overlay and was not composed.

HAS supplied and adopted within this bounded review: DS-001 applicable as external EVIDENCE_ONLY design-model-versus-real-owner warning; the current testing owner independently requires the real-owner checks. FF-001 and SP-002 not applicable (no protocol release/bootstrap); PC-001 not applicable to changed product surfaces (inherited frozen Core suite remains mandatory centrally); SP-001 not applicable (no source-router/package generation mutation). All entries remain external evidence with EVIDENCE_ONLY/REVIEW_REQUIRED binding, never normative authority. Coverage is UNINITIALIZED, so no absence claim is made. Direct L8f stage history (revision-147 fall-through repair, L8e all-entry-path guard repair, current disclosures) provides bounded additional intake.

## Scientific and action scope

This work did **not** produce, run or assess realized scientific results, analyze a scientific dataset/model, or prepare a human scientific gate. The design model cases, deterministic software test inputs and possible software mutants are engineering qualification cases, not scientific analysis/pipeline/model/parameter variants; no scientific variant selection or historical-data search occurred. Consequently a scientific null envelope and scientific multiverse accounting are not applicable. Examined engineering envelope and unexamined limits are recorded above.

Tools used: `functions.exec` invoking local `exec_command`, `write_stdin`, Serena initial instructions; collaboration messages to coordinating parent. No network, external repositories, real ledger, `~/.ssh`, `~/.ssds`, `ssds.protocol` import, push, implementation/governing-plan edit, or additional agent launch. Scratch artifacts only under `/tmp/ssds-codex-20261113/l8f/`; test-managed disposable fixture repositories are local temporary qualification data.


Coordinator closeout: `/root`, 2026-11-13. Only the initial pending receipt was updated after its completion; the independent reviewer's substantive findings are preserved.
