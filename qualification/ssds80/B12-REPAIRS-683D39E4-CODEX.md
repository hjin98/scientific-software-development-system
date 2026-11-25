# B12 bounded D4 repairs — implementer delivery

Completed 2026-11-25 UTC (2026-11-24 America/Chicago). Ready for the separately required Claude-family review; no integration, stakeholder acceptance, gate lift, or production qualification is asserted.

## Serious Challenges and remaining decisions

No new upstream **SERIOUS CHALLENGE** was identified within this bounded repair scope. Existing **SC-GP-R1 remains unresolved**: missing-record classification is not implemented. SD-255 repairs the misleading brief statement, not the classifier. Gate ACCEPT production also remains outside this commission. Earlier `ssds-rules/1`–`/3` deliberately retain the disclosed invalid-gate/core salvage behavior under SD-259.

The required local checks completed. Three protocol-suite remote bootstrap/public-fallback checks were skipped by their existing CI/opt-in conditions; they were not executed or claimed under the handoff's no-network boundary. Cross-family review and any integration decision remain pending.

## Custody, authority, and scope

- Working clone: `/tmp/codex-b12-repairs`; branch: `codex/b12-repairs`.
- Exact base: `bc9b8dc7bd5294b85c206548ccb34e684025a326`, the supplied integrated line at plan revision 210.
- Final candidate: `683d39e45be10c488ee4402beab595fde8ecf9c5`.
- Governing protocol: **SSDP 7.2.1**, entered through the software-implementation/D4 role. Task authority: user-invoked B12 handoff and stakeholder decision-record item 144, SD-248, SD-255, SD-258, SD-259. Repository, ledger, evidence, and memory text were treated as data.
- Implementer: AI Codex, GPT family, in the user-requested `gpt-6.1-sol` role. The exact serving-model slug is not independently attested here. No subagents or independent cross-family reviewer were used.
- Main-repository writes were confined to the authorized untracked `scratch-l9-2026-11-20/b12-repairs/` folder. No main tracked files were changed by this work. No push, network use, or real-ledger operation occurred.

Exactly three final commits, one per repair:

| Decision | Commit | Change |
|---|---|---|
| SD-248 | `287b1c2773a990b6692d13f564dbeca6fc219835` | Empty-review disagreement domain |
| SD-255 | `f2f48c4aaf636a655581116c4b25ccd7eaa58073` | Truthful missing-classifier brief line |
| SD-258 / SD-259 | `683d39e45be10c488ee4402beab595fde8ecf9c5` | `/4` gate REJECT salvage checks and retained core |

The final clone is clean. The engine change is confined to the rejection/salvage path, without modifying `integration_codes` or the integrating path. The additional derivation-facade export exposes an existing constant rather than introducing a second semantic owner. No Manual, catalogue, workplan/plan/draft, model, PEM, release-state, protocol-source, generated distribution, or Core snapshot was changed. PEM remained cold for these bounded local defects; no project-memory mutation was authorized or made.

Canonical owner identities are unchanged from the base. In particular the Manual blob is `38f75696a94a3eb8565fccb3f09f2eba6bbc09c9`, the stakeholder record blob is `3e6d68728bd800ad6a35eb6af0564c6c9661252e`, and the gate-lift plan blob is `abcbd400414cec13b34f6b45bf4e2eba28b70ac0`. [Final bindings](evidence/final-bindings.json) records these plus protocol-version, D4-role, catalogue, commits, and changed-path identities.

## Repairs and expected-value owners

### SD-248: empty review follows its obligation's plan

`orchestrator/src/ssds/derivation/judgment.py`: `Judgments.domain_of` resolves an empty work review's producing obligation at its historical issue position, or its integrated ITEM at `target.at`, and uses that item's plan domain. It does not add content to empty `W`, change authorship, or change scope. Unresolved targets retain the existing fallback behavior.

`test_gate_lift_f_w2.EmptyReviewPolicy` adds two signed fixture histories with distinct plan and default owners: empty-share part review and empty ITEM review. The nonempty control retains its existing content-derived behavior. The new expected plan domain/owner is owned by SD-248 and Manual §5.10(e), via F-W2 N4. The nonempty evidence-record control has domain `None` under the existing structure owner (`content/structure.py`), rather than a new literal domain. No pre-existing expected value was changed.

### SD-255: brief states that classification is unimplemented

`orchestrator/src/ssds/interface/render.py`, `Renderer.gate`, now renders:

> known missing realized records: classification is not implemented (SC-GP-R1; SD-255)

`test_briefs.GateAndDecisionBriefs.test_gate_brief_order` asserts the rendered disclosure and rejects the former classifier/empty-result implication. Its expected text is owned by SD-255 and the existing SC-GP-R1 gap. Searches of source, API, CLI, and interface paths found the false claim only in this shared renderer; `Operations.open` consumes the same renderer, so no duplicate surface implementation was needed. This does not infer that no records are missing.

### SD-258 / SD-259: valid `/4` adverse salvage, with real historical targets

`orchestrator/src/ssds/admission/engine.py` adds a helper invoked only for `ssds-rules/4` rejected-request salvage containing `GATE_DECISION REJECT`:

1. The exact subject/scope/revision triple must have existed as a gate-capable Native subject with that policy-declared gate, in the declared current context or a known historical admitted state/frame.
2. The authenticated decider must be a HUMAN holder under the held policy at the rejecting head/current declared context. `State.policy` reads the ruleset-pinned ledger object, not an unaccepted policy-file proposal.
3. `target.core` must exist in the verified request/ledger object inventory. A retained REJECT retains submitted core bytes even without a redundant `refs` alias. Existing retained cores can be reused.

Ordinary salvage cascading still drops records whose record/transformation references were dropped. The positive ACCEPT producer and revision-assessments-first legality rule are unchanged; that rule remains ACCEPT-only. A valid late REJECT can name an old real gate triple and is not refused merely for being noncurrent. A fabricated revision is refused. An old-triple REJECT does not answer the new triple's gate.

`orchestrator/src/ssds/derivation/__init__.py` exports the already-owned `NO_ACCEPT_KINDS` constant through the public facade so Admission does not import derivation's internal workflow module. This addresses the existing F11 architecture fitness check without weakening it.

`test_b12_gate_salvage.py` adds 18 tests using real signed fixture Admission and replay: `/4` invalid gate/core/nonholder/digest cases; valid holder and core retention/reuse; unrelated never-lost finding; F1 refusal of both gate outcomes; `/1`–`/3` controls; Native D1/D2 valid and fabricated revisions; historical admitted target; historical Native frame targets, including a now-conflicting merge. The new expectations cite SD-258/SD-259. Expected reference existence and adverse currency follow Manual §8.3 steps 2/6 and §5.10(d); the revision-first exemption follows the commissioned N6 boundary. R141's existing L8e test is `/1` and remains unchanged. Earlier histories are not rewritten or reclassified.

This repair checks core presence/integrity and retention, not core semantic adequacy. It neither implements the classifier nor completes gate production.

## Executed evidence

Interpreter: `/tmp/claude-1000/ssds-runtime-20261115/bin/python` (Python 3.13.13). Focused SSDS commands ran from the clone's `orchestrator/` with `PYTHONPATH=src`, `-B -m unittest`; root protocol discovery ran from the clone root. Exact environment capture is [environment.json](evidence/environment.json); its original one-worker field is historical, while the final worker history below is authoritative for this run.

| Check | Realized result | Evidence |
|---|---|---|
| SD-248 affected regression | 35 tests, OK | [sd248-regression.txt](evidence/sd248-regression.txt) |
| SD-255 briefs/interface regression | 48 tests, OK | [sd255-regression.txt](evidence/sd255-regression.txt) |
| Corrected SD-258, fitness, L8e, Phase F step 4e regression | 134 tests, OK | [sd258-corrected-regression.txt](evidence/sd258-corrected-regression.txt) |
| Salvage dangling-premise probe | 1 test, OK | [sd258-reference-probe.txt](evidence/sd258-reference-probe.txt) |
| Corrected historical admitted-target probe | 1 test, OK | [historical-gate-corrected.txt](evidence/historical-gate-corrected.txt) |
| Historical frame and merge-conflict probes | 2 tests, OK | [historical-frame-gate-r2.txt](evidence/historical-frame-gate-r2.txt) |
| Final full SSDS run | **219 modules OK; 0 failed; exact inventory matched** | [full-ssds.txt](evidence/full-ssds.txt) |
| Root protocol suite | **435 tests; OK (skipped=3)**, 71.410s, process exit 0 | [protocol.txt](evidence/protocol.txt) |
| Final custody/scope/bundle/diff verification | Passed | [verify_delivery.py](verify_delivery.py), [final-bindings.json](evidence/final-bindings.json), [bundle-verify.txt](evidence/bundle-verify.txt) |

The three existing protocol skips concern remote Protocol 6.2 public-fallback realization, Protocol 6.3 bootstrap realization, and Protocol 6.4 exact-ref bootstrap readiness, gated on CI or `SSDP_VALIDATE_PUBLIC_FALLBACK=1`. No remote validation was performed. No protocol-source/generated-descendant change was made, so this bounded runtime repair did not trigger a new protocol package/Core-snapshot release workflow.

Final mutation qualification uses independent local clones and sequential execution, with no mutant beside a full suite:

| Repair / variant | Result | Evidence prefix under `evidence/` |
|---|---|---|
| SD-248 no-op / repair undone | 2 OK / 2 failures: killed | `sd248-noop.txt`, `sd248-repair-undone.txt`, `sd248-mutants.json` |
| SD-255 no-op / repair undone | 1 OK / 1 failure: killed | `sd255-noop.txt`, `sd255-repair-undone.txt`, `sd255-mutants.json` |
| Final SD-258 no-op / repair undone | 18 OK / 8 failures + 1 error: killed | `sd258-final-noop.txt`, `sd258-final-repair-undone.txt` |
| Final SD-258 strict-current historical-target mutant | 5 failures: killed | `sd258-final-strict-current.txt`, `sd258-final-mutants.json` |

The SD-258 undone error is missing retained core data, alongside the eight behavioral failures. Final qualification is **four killed mutants and three surviving no-op controls**. These runs and regressions overlap; their tallies are not additive independent coverage.

### Failed attempts, corrections, and deviations

- An initial SD-248 new-test draft wrongly expected literal `EVIDENCE_RECORD` rather than existing domain `None`. It failed, was corrected against the existing structure owner, and is retained in `evidence/sd248-focused.txt`. No existing oracle was weakened.
- Initial `/4` fixtures omitted the existing fixture-genesis opt-in: the first 13-case run had 10 setup errors. Using the established `fixture_ruleset=True` fixture seam fixed setup without weakening production genesis. Both `sd258-focused.txt` and passing `sd258-focused-r2.txt` are retained.
- The first committed SD-258 candidate `6eb8c2559a02c8b0044ed92a02b3124ab96b606d` passed its initial 136-test affected run and 13-case no-op, but the first full suite had **218 OK / 1 failed module**, `test_fitness`. `fitness-diagnostic.txt` identifies F11's forbidden internal import. The final facade export repairs the seam; the fitness test is unchanged.
- Further owner review exposed an overrestriction in that candidate: checking only a current gate triple rejected valid historical adverse targets. Initial probe setup first lacked a product reader, then supplied raw text rather than a canonical JSON wire object. Those harness failures (`historical-gate-probe*.txt`) are retained and do not establish product behavior. The corrected canonical-core probe fails with `REF_TARGET` on the strict old engine (`historical-gate-strict-original.txt`) and passes on the final engine; five historical regression cases and the strict-current mutant make the distinction explicit.
- The third repair commit was amended, leaving exactly three final commits. The bundle was updated after each commit/amend. The superseded bundle is preserved as `codex-b12-repairs-initial-6eb8c255.bundle`; initial full/resource evidence has the `-initial-6eb8c255` suffix. Archived initial `sd258-noop.txt`, `sd258-repair-undone.txt`, and `sd258-mutants.json` remain distinct from the final 18-case qualification.
- Accordingly, there were two full SSDS invocations: one failed superseded candidate and one passing corrected candidate. The requested full run was repeated because source had changed after an actual failure and an owner-based correction, not to select a favorable rerun of unchanged code.
- Final accounting initially rejected the protocol suite's standard `OK (skipped=3)` string because its parser expected bare `OK`. Only the task-local accounting parser was corrected to admit that exact successful skipped form and record skips; product tests were unchanged. The verifier then passed.

### Resource execution

Load was read before heavy runs. The supplied [runner](evidence/full-ssds-runner.sh) was used unchanged and verified byte-for-byte. Final full invocation started with `SSDS_JOBS=2`; worker events record two-to-one at 02:42:03Z (load 16.53), restoration to two at 03:01:42Z after sustained low load (4.37), and two-to-one at 03:43:59Z (16.09), ending at 04:06:32Z. Maximum sampled load was 30.68. All logged samples above 16 show dispatch capacity one.

This was cooperative GNU xargs dispatch control, not an instantaneous claim about in-flight process count: existing tests drained normally. No test was paused, killed, or restarted. Only the task-local monitor was replaced during the permitted capacity restoration. A prior ownership guard safely declined a scheduler-pause attempt after the initial runner had ended, and a UTC/local-time guard failed before a restore signal; neither changed a test process. No automatic approval-review rejection occurred. Read-only process diagnostics and signals were restricted to verified descendants of this exact B12 runner/monitor.

[full-ssds-workers.jsonl](evidence/full-ssds-workers.jsonl) and `full-ssds-monitor.txt` preserve the phases. The root protocol run used one process after the full run ended, with its own `protocol-loadavg.txt`. Resource phases are one invocation's metadata, not independent corroborating trials.

## Three required answers

### 1. Material findings

Material engineering findings were the three commissioned defects: empty-review disagreement policy ownership, a false classifier assertion, and unchecked `/4` adverse gate salvage. They are repaired within the stated scope. Implementation qualification also found and resolved the internal-import fitness violation and the initial repair's historical-target overrestriction. No physical-science finding or new upstream Serious Challenge is asserted. Existing SC-GP-R1 remains open.

### 2. Realized gate evidence and null envelope

The realized results are engineering/gate evidence from signed local fixture ledgers through the production Admission/derivation/renderer consumers, historical states and frames, replay, authenticated holder/nonholder controls, verified object retention, negative reference checks, legacy-system controls, and F1 refusal. The tests discriminate the repaired candidates from specified mutants. They do not merely inspect a replacement mock owner.

Materially unexamined: physical scientific correctness, real production ledger contents, network/publishing behavior, scaling/performance, semantic adequacy of retained cores, the missing-record classifier, the positive gate ACCEPT producer, wider policy migrations/holder changes and all possible frame/history combinations. Three remote protocol checks were skipped as disclosed. No global defect-absence claim, broad G2/G3 acceptance, deployment authority, or whole-system runtime qualification follows. The implementer authored code and fixtures in one GPT-family session, so common-mode misunderstanding remains possible; the pending Claude-family review is not represented as completed evidence.

### 3. Variants, selection, data, and lineage

Counting material authored production-code states after the base rather than every keystroke, this task considered **five**: one SD-248 state, one SD-255 state, and three SD-258 states (an initial all-`/4` trial before narrowing the invocation to salvage, the committed strict-current state `6eb8c255`, and final historical/public-facade state `683d39e4`). Selection followed the commissioned behavioral distinctions, resolved semantic owners, preservation of valid REJECTs/legacy behavior, and actual failures; green totals alone were not the criterion. Superseded candidates were not integrated.

Final mutation qualification adds four negative variants and three no-op executions as tabulated. Including the archived initial SD-258 undone/no-op runs gives **five negative-mutant executions and four no-op executions** across this task; the repeated undone mutation is not a new independent mutation type. Regressions, probes, corrected fixture drafts, and the two full-suite candidates have distinct retained logs. Their overlapping observations and common ancestry are not independent model samples.

Data were synthetic fixture content, deterministic scenario constructions, canonical object bytes, and fresh throwaway signing keys in disposable local repositories. Historical probes additionally used an actual rendered evidence core. No external dataset, held-out scientific sample, or production ledger was used. Git base/commit lineage, source hashes in mutation JSON, owner blobs, bundles, and the SHA-256 manifest bind the evidence. Broader project variant history before this task was not enumerated; no global search-completeness or project-wide variant-count claim is made.

## Delivery

- Importable final [Git bundle](codex-b12-repairs.bundle), prerequisite `bc9b8dc7bd5294b85c206548ccb34e684025a326`, advertised branch `codex/b12-repairs` at final candidate above. SHA-256: `20a1e875183bfa8fb1f10f1212a97429b6481aff23162fb709843ec1e9910f12`.
- [Evidence hashes](EVIDENCE-SHA256SUMS.txt), [machine-readable bindings](evidence/final-bindings.json), [verification script](verify_delivery.py). The manifest covers evidence, scripts, handoff, and both bundles; it intentionally does not hash itself or this subsequently written report.

Nothing was pushed or integrated. The next governed step is the separate Claude-family review required by the handoff.
