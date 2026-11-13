# Independent Codex review — L8g detailing and build

Review date: 2026-11-13. Reviewer: Codex primary agent `/root`. The candidate was authored in the Claude-family work recorded by the plan; this reviewing context made no implementation or governing-contract changes. A separate Codex context reviewed L8f. Shared source, fixtures and interpreter remain common-mode dependencies; context/family separation is not proof of epistemic independence.

**PASS for bounded L8g detailing/build conformance and Challenge review. No new blocker or SERIOUS CHALLENGE.** Final assembled regression receipt is appended below. This review does not accept the complete gate lift or authorize real-ledger use, deployment, campaigns, G3/G4, or the outstanding L8/L9/L10 work.

## Subject and authority

- Assembled candidate: `2d79e8d8b564425170109702385ce0845e623dc1`, plan revision 153. L8g merged implementation: `1b1ae093558cb313d48a93a2db0e23985f089fcf` (built as `57d07e9b`). Its first parent contains merged L8f. No tracked implementation changed during this review.
- Governing protocol: SSDP **7.2.1**, from the governing plan and `PROTOCOL-RELEASE-STATE.yaml`, semantic source `aaeaf8b6b2121b9fb8aba31917c8265649c43954`, recovery `efdd1b59a7592b1cecef0a0013c35b54a7a6315d`.
- Plan: `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md` §4.10 R167–R172 and L8g tests owed, blob `177c8e8b795de30eafb59993933183e125f52099`.
- Reconstructed parents: accepted Manual §3.5, §19.9 and §20.1–20.4 (`orchestrator/docs/ssds-8.0-architecture.md`, blob `38f75696a94a3eb8565fccb3f09f2eba6bbc09c9`); G2 register S-6 (`workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md:243`, blob `c18f33c994b174c532d9e5a39402f7b777f3dc0f`); A11 §4.7–4.8, §4.11–4.12 and §8 discriminators 11–14; stakeholder SD-138/SD-140/SD-187. The Stage S S-6 draft is historical design input where A11 replaces it. Catalogue statements bind only through the accepted register.
- Read A11 model `declared`, `forbidden`, `admit_identity` and consultation primitives as design evidence. They do not stand in for the authenticated Admission, actual Dispatcher, record schema or consumer import state.
- Entered `source/roles/software-design/SKILL.md` and `source/roles/software-implementation/SKILL.md`, with shared abstraction, architecture, specification, workflow, testing, definition and triggered PEM owners. No D1/D2 meaning or durable D3 contract is changed.

## Conformance and Challenge examination

1. **R167: lifecycle admission and authorization.** `admission/engine.py:1033–1039` applies `record_violations` and `identity_problems` after the named rooted human's verifying approval. `identity_problems` (`admission/lifecycle.py:239–268`) refuses an unparseable policy, enforces designation on both kinds, scans locators and checks all source-history locators before the latest fork. The caller reads policy at the held head, not genesis. `OPT_IN_LIFECYCLE` adds the kinds only to explicitly opted fixture compositions. Production compositions and F1 remain closed.

2. **R168: the list in force.** `repository_lists`/`repositories_at` (`derivation/history.py:620–646`) read lifecycle entries through the readable prefix and requested position. Replacement is exact and ordered; a fork's empty list yields none. No identity list was added to the checkpoint fold, so the existing derivation-cache format/version is unchanged. `pem.declared_repositories` consumes this reader at the evaluated state's position. The fixtures test historical positions and the design-model comparison; neither helper equivalence nor model counts alone establish the real Admission contract.

3. **R169: Dispatcher construction.** `dispatcher/consult.py:62–64,88–105` refuses a non-git pin before external reads, checks identity at the qualified head, and records link failure as NOT_ACCEPTED with `repository`, `head`, one reason and no `of`. The same producer/consumer path proves prior imports become non-current by mandatory adverse supersession. Qualified declared repositories map through `consulted`; `_pin_reading` (`derivation/queries.py:723–744`) supplies COMMIT_NOT_HELD versus NO_SINGLE_SUBJECT. Non-reading outcomes keep no repository. The shared-genesis-fork test retains a positive mapping control and verifies producer bytes, so a missing link cannot masquerade as a failed commit/path lookup.

4. **R170: coordinated schema, guard and consumer change.** `_consultation_problems` (`ledger/schema.py:813–840`) requires repository for subject-reading outcomes and exactly one closed reason only on NOT_ACCEPTED without `of`. `guarded_member` preserves L8f's narrow absorption exemption and keeps `newer` blocked. `_external_codes` (`admission/authorize.py:306–313`) checks exact git identity against the local pin in the trial state after target validation, including non-git rejection. Signed Admission cases discriminate ACCEPTED and both NOT_ACCEPTED forms. Changes landed in the same immutable implementation commit.

5. **R171/T-G1: retained `of` behavior.** The accepted Manual §20.3 requires no triple on *link failure*. Its general observation rule allows the identified subject/status to be recorded on a declared repository. R159, confirmed by SD-187, explicitly represents NOT_ACCEPTED with `of`. Keeping that case is consistent with these owners; A11 §8 item 11's broader last sentence remains an explicitly uncarried discriminator for L10. This review does not silently rewrite that sentence or claim it was tested as written.

6. **R171/T-G2: designation of a fork.** The fork also designates the effective repository list. The accepted Manual §3.5 policy floor and R171's explicit cycle decision justify applying the same designation restriction. Rooted signature approval remains necessary even for a designated actor. A fork can permanently forfeit historical locators, so dropping this restriction is material; the independent mutant was killed at signed Admission. The standing-authority decision stays in L10's stakeholder-facing report, as the plan requires.

7. **Out-of-matrix adequacy pass.** Temporarily disregarded the author's case decomposition and attempted a signed sequence that moves identities, restores them before a fork, forks twice, re-adds historical names and reuses current-fork names. Thirteen literal expected transitions were derived from Manual §19.9, then executed through the real Admission. Every admitted position had the expected historical/current list; each refused transition left entry digests unchanged. No locally compliant trajectory escaping the source-history exclusion survived. Also examined admitted `of`/reason forms, trial pin matching, supersession and readable-prefix consumption; found no new conflict or implementation bypass.

## Direct evidence

Python **3.13.13**, interpreter `/tmp/claude-1000/ssds-runtime-20261112/bin/python`. All product tests used `PYTHONDONTWRITEBYTECODE=1`. Fixture keys, products and ledgers are disposable local test data.

- Focused command from `orchestrator/`: `PYTHONPATH=src <python> -m unittest tests.ssds.test_gate_lift_l8g tests.ssds.test_gate_lift_l8e tests.ssds.test_phase_g_step8b tests.ssds.test_phase_g_step8c_ii tests.ssds.test_phase_g_step8d tests.ssds.test_gate_lift_l7b tests.ssds.test_fitness`.
- That command ran **239 tests in 85.322s**. Its only failure was repository fitness inspecting the pre-existing untracked `scratch-l8-2026-11-11/` source copies. It is retained as failed evidence, not relabeled a pass. The same candidate's clean local shared clone at `2d79e8d8` passed **all 35 fitness tests** in 4.088s. Existing scratch/home/config files were left intact.
- Additional independent signed-Admission trace: **1 test, 13 transitions, PASS** in 2.079s (`probe_stateful.py`, `probe_stateful.log`). An initial invocation omitted the test checkout from PYTHONPATH and never collected tests; the actual run used `PYTHONPATH=.:src`.
- Independent mutation spot check: **five semantic mutants killed, no-op survived** (`mutations.py`, `mutations.log`). Each mutant was built in scratch from unchanged source and run against the real source-owning boundary: fork designation removed (`Designated`); disjointness removed (`Disjointness`); link evaluated at genesis (`TheRepositoryMove`); Admission pin check removed (`TheAdmission`); repository made schema-optional (`TheAdmission`). Failures were assertion failures on the protected behavior, not import/syntax/setup failures.
- Central module-by-module shadow suite, full Core workflow, protocol snapshot/frozen-profile check and whitespace receipt: see appended assembled evidence below.

Raw logs/probes were written under `/tmp/ssds-codex-20261113/l8g/` and mirrored under `scratch-l8-2026-11-11/codex-20261113/`. The mirror remains untracked by the existing scratch-retention policy. This durable record retains identities, commands, observations, material limits and semantic-owner locators; raw scratch is supporting evidence rather than an authority source.

## Evidence reused with limits

The same-family build record (`scratch-l8-2026-11-11/l8g-survey/l8g-buildcheck-record.md`) reports 34 semantic mutants plus a no-op, partial-order mutants, parent-source discrimination, 20,000 random admitted-chain comparisons, 3,169 shadow tests and moved fixture checks. These are author-family evidence, not my executions. I independently inspected the assembled implementation and strengthened it with signed stateful history and the five mutation checks above. The surviving policy-at-genesis mutant is equivalent on histories Admission currently builds; direct caller inspection supports the held-head claim, while a hand-built RULESET_ADOPTION discriminator remains optional L10 hardening. No additional performance work is justified by fixture-scale linear scans.

## Project-memory basis and coverage

```yaml
pem_basis:
  accepted_project_state: af02a1ac6236e51e99fec3b981f88c0fa3317699
  accepted_pem: hjin98/scientific-software-development-system@af02a1ac6236e51e99fec3b981f88c0fa3317699:PROJECT-ENGINEERING-MEMORY.md
  candidate_overlay_semantic_candidate: NONE
has:
  - id: DS-001
    disposition: APPLICABLE
    reason: External evidence-only hypothesis about model/proxy proof; independently resolved current testing authority requires the actual Admission and Dispatcher boundaries.
  - id: FF-001
    disposition: NOT_APPLICABLE
    reason: No protocol bootstrap or public-source fallback publication.
  - id: SP-002
    disposition: NOT_APPLICABLE
    reason: No protocol release or self-referential immutable fallback designation.
  - id: PC-001
    disposition: NOT_APPLICABLE
    reason: No frozen-profile/source generation change; the current workplan independently requires inherited Core regression.
  - id: SP-001
    disposition: NOT_APPLICABLE
    reason: No conditional source router or generated skill package mutation.
```

Resolved designated integrated `main` independently of the candidate branch under AGENTS and SD-144. Accepted PEM blob `e389eea6f0820760d7fe8e0b9ea1d7e4b923b621` validated with `source/project_engineering_memory.py`: **schema 1 valid, five families, zero notices**. Searched canonical metadata for all five entries, not just summary/temperature. They remain external EVIDENCE_ONLY with REVIEW_REQUIRED binding health; none supplies normative force here. The branch's inherited protocol-project memory is not a valid same-branch SSDS overlay and was not composed. Base coverage is UNINITIALIZED. Bounded intake covered L8e's all-entry-path gate repair, L8g revisions 149–150 and its same-family records, current A11/register/Manual meanings and these owners' consumers; no absence-of-history claim is made. No memory record was changed and no new recurring failure or promotion was inferred from repeated test runs.

## Scope and remaining obligations

No scientific results, dataset/model conclusions, human scientific gate, or scientific parameter/analysis variants were produced or reviewed. Software scenarios and mutants are deterministic engineering qualification cases. No D1/D2 acceptance judgment is made. Real-ledger operations, external-repository access, live agent campaigns and push remain unauthorized; no such operation occurred. Required package dependencies for the Core acceptance environment were installed separately by the coordinating agent from the repository's declared requirements; this is not a production or external-project consultation.

All L10 disclosures remain open, including identity self-assertion, fork forfeiture, link-failure reason/code overloads, T-G1/T-G2 and the optional held-policy discriminator. `newer` and RECONSULT remain for L8h. A PASS here closes the bounded Codex review obligation, not the remaining gate-lift acceptance work.


## Assembled evidence receipt

The shared [acceptance receipt](L8FG-ACCEPTANCE-RECEIPT-SSDS-8.0-2D79E8D8-CODEX.md) records the completed 3,169-test shadow regression, 395-test Core regression, initial scratch-contamination failure and clean fitness rerun, snapshot/frozen-resource check and final evidence boundaries. No required test in that declared workflow remains unexecuted. This does not close the remaining gate-lift tasks.
