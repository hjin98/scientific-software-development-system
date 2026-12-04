<!-- Verbatim record, saved by Claude for plan revision 235, from scratch-l9-2026-11-20/7b0-slice2/SLICE3-FOLLOWUP-CODEX.md (trailing whitespace stripped). -->
# Slice 3 follow-up: scheduling repair and bounded A19 check

**A19 effect 3 wording: NO-PASS; corrected text below.** The authorized scheduling defect is repaired. SC-S3-CARRIER-GATES-1 remains unresolved in executable production code: this follow-up builds none of A19 and closes none of the four structural positives. This is GPT-family implementer evidence, not independent Review, stakeholder acceptance, G3/G4 approval or runtime qualification.

## Binding and delivery

- Governing SSDP: **7.2.1**, as explicitly assigned. Scope: `CODEX-HANDOFF-S3-FOLLOWUP.md`, its inherited commit/test rules in `CODEX-HANDOFF-SLICE3.md`, and accepted slice-2 detailing §8.
- Resumed clean clone `/tmp/codex-s3`, branch `codex/7b0-slice3`, at `3429d85c71341ae16130aa45aeb647b028aa56bd`.
- New commit: **`1d5743631859afd82fd6b893ea0c66aebd420aed`**, `Restrict A18 frame scheduling to briefable obligations`.
- Author and committer: `hjin98 <86921078+hjin98@users.noreply.github.com>`; required trailer: `Co-Authored-By: Codex (gpt-6.1-sol) <noreply@openai.com>`.
- Report asserter: Codex, GPT-family AI implementer, requested as `gpt-6.1-sol`; the exact runtime model variant is not independently attested. No agents were launched in this follow-up. No different-family independence is claimed.
- Immediately after the commit, recreated `scratch-l9-2026-11-20/7b0-slice2/codex-7b0-slice3.bundle` with range `6744756a..codex/7b0-slice3`. Verification passes; prerequisite is `6744756a26219b50f7336d612508398e9b3de653`, advertised head is the new commit. Bundle SHA-256: `fed56241926167bc85dd100b5158046766750f90dfa116d1aa7671012956dd7f`.

The clone is clean and commit whitespace checks pass. No push, network, ledger command, install command or full-suite run occurred. Signed fixture execution used temporary homes; no real `~/.ssds` ledger was addressed. No Manual, catalogue, register, plan, PEM, release state, distribution or snapshot was edited. Only the bundle and this requested report were written back to the source repository.

## Repair and signed test

Production owner: `orchestrator/src/ssds/dispatcher/schedule.py::ready`. Enumeration now uses the same obligation-specific `Workflow.request_workflow(frame, obligation)` eligibility route as `brief_for`. A validated A18 request alone can expose its reading; it cannot expose unrelated ready duties in that frame. A pending cutover retains its existing fallback route. Default admitted-head scheduling remains available. Inline API descriptions were reconciled; no derivation, contract, cache-version or wire-format meaning changed.

This follows catalogue §10.2's A18 exact request/obligation binding and the explicit follow-up requirement; it grants no new frame-work authority.

Exactly one new signed regression was added:

`tests.ssds.test_a18_binding.Integration.test_request_only_frame_schedules_only_its_signed_reading`

It uses `_gate_consumers.schema_two`, `_unit_rollback_fixture.gated`, `_recutover_fixture.fixture` and `_a18_fixture.Investigation`. Through real signed migration, carrier result, rollback approval, human request, Dispatcher briefing/issuance and result Admission, it checks: no pending cutover; frame refusal before the request; unrelated ready frame obligations actually exist; only the requested coverage reading is listed; every listed task can be briefed; ordinary tasks remain available at the admitted head; and no frame task remains ready after the signed reading answers. No derived obligation or successful state was seeded.

Executed sequentially, reading `/proc/loadavg` before each test job, from `/tmp/codex-s3/orchestrator` with `/tmp/claude-1000/ssds-runtime-20261115/bin/python -B`:

| Check | Result | Retained log |
|---|---|---|
| `PYTHONPATH=src ... -m unittest tests.ssds.test_a18_binding.Integration.test_request_only_frame_schedules_only_its_signed_reading -v` | PASS, 1 test, 10.131 s | `/tmp/codex-s3-followup-test.log` |
| `PYTHONPATH=src ... -m unittest tests.ssds.test_a18_binding tests.ssds.test_fitness -v` | PASS, 40 tests, 92.617 s | `/tmp/codex-s3-followup-regression.log` |
| Same new regression with the saved baseline scheduler loaded only in memory | Expected assertion failure: six unrelated obligation IDs leak into the selected set | `/tmp/codex-s3-ready-baseline-check.log` |

The first baseline-check harness attempt errored because loading a second module also created a different `NotIssuable` class. The scratch harness was corrected to retain the public exception identity; the rerun then reached the intended enumeration assertion. Both attempts are retained (`/tmp/codex-s3-ready-baseline-harness-error.log` and the final log). No product/test oracle was weakened. The only edit after the 40-test run was the `brief_for` docstring clarification.

## A19 effect 3: exact verdict and smallest replacement

Reviewed the requested document at **`d7e3675c5c7c0bc4355426b973efed714fb2c5a7`**, blob **`599e39121b2a3e0028e545c18ea3a1c60e77efc5`**, not a moving branch tip. Its proposal status remains unaccepted. The file self-attributes GPT-family Codex authorship; the handoff calls it Claude-authored. This check does not establish authorship or independent review lineage.

**NO-PASS as written.** “Subjects that can hold an acceptance” / “subjects no one accepts” is not the right discriminator. A plan has `PLAN_ACCEPTANCE` (§11.2) and its own cutover-frame `ACCEPT` (§19.5 condition 3; `Workflow._plan_cutover_accept`). Also, absence of a currently open `GATE` obligation is not an exemption: an answered gate's minimum remains owed. The exception must identify kinds and only the gate conjunct, without narrowing the retained `subject(o)` union used by the other terms.

Replace effect 3 with:

> **A19 effect 3 — item gate population.** In §10.4's item gate conjunct only, omit subjects of kinds `PLAN`, `MANIFEST`, `POLICY`, `UNCLASSIFIED` and `EXTERNAL`. For every other subject in `subject(o)`, including `LEGACY(p)`, the item's gates remain required even when no `GATE` obligation is open. Keep `subject(o)` and every other item term unchanged, including authorization, review, plan acceptance, protected-surface and mode/enactment requirements.

**Integration answer:** effects 2 and 3 remove the observed population deadlock, conditional on actually supplying the eligible legacy work approvals effect 2 permits. No other current predicate term or Dispatcher integration wait blocks the four examined states. The four existing positive histories do **not** pass unchanged: they currently supply only the native gate, so they still need real prepare/show/sign/admit legacy work-gate trajectories. Effect 2 creates a valid route, not an automatic approval. No such trajectory was manufactured here.

An external scratch script `/tmp/codex-s3-a19-predicate-probe.py` reran each existing signed structural setup to its actual final trial, then varied only `ItemObligation._subject_term_parts` in memory. It preserved the actual status, evidence, conformance and review results. The combined case **assumed**, rather than forged, otherwise eligible `T` legacy work approval; no patched signed integration or A19 implementation was attempted.

| Cell | Actual retained subjects | Baseline | Effect 3 alone | Effects 2+3, with eligible legacy approval assumed |
|---|---|---|---|---|
| 7b-ii T23 D1 | `s1` LEGACY, `s2` NATIVE, manifest | gates `F`; due `gates` | same legacy-gate wait | all six terms `T`; due empty |
| 7b-ii T23 D2 | same identities, independent D2 history | same | same | same |
| 7b-iii T9/T17/T18 D1 | `s3` NATIVE, `s4` LEGACY, manifest | gates `F`; due `gates` | same legacy-gate wait | all six terms `T`; due empty |
| 7b-iii T9/T17/T18 D2 | same identities, independent D2 history | same | same | same |

Raw output: `/tmp/codex-s3-a19-predicate-probe.jsonl`, four records; stderr empty. Here `F=0`, `T=2`. This is a conditional predicate discriminator, not proof that A19's producers, admissibility checks or signed integrations work.

**Protection answer:** effect 3 deliberately removes the item-gate conjunct currently imposed on a manifest, policy or plan subject. Today that conjunct is an unanswerable fail-closed barrier when such a subject is changed by an item requiring a gate: `ItemObligation._subject_term_parts` requires it, while `Workflow.required_gate` excludes those kinds. It is therefore inaccurate to call the change behavior-preserving. It removes that refusal; it does not waive a currently usable subject-gate producer for those kinds. It must preserve all other protections. In particular, status/`ev`/`qual` still read the complete retained subject union; ordinary review/conformance still apply; catalogue §25.3's policy protected-surface and human lifecycle rules remain; §§11.2–11.4 plan acceptance/lint/amendment duties and §19.5's plan-cutover acceptance remain; manifest effects still require Admission. Omitting those subjects from the whole predicate, or using “no open GATE” as the exception, would wrongly drop protection. The proposed replacement confines the intentional change to the gate term. Acceptance of that normative change remains with its owner.

## Required answers and limits

1. **Material findings, including tools/agents:** the A18 enumeration/briefing defect is repaired and detected by the baseline discriminator. The A19 wording defects and intentional removal of the otherwise unanswerable item-gate refusal are reported above. There is no additional observed blocker in the four conditional final predicates. SC-S3-CARRIER-GATES-1 stays open pending accepted semantics, real implementation and qualification. No agents were launched; no scientific-domain result or additional scientific finding was produced.
2. **Realized results / gate evidence and null envelope:** yes, engineering fixture results were run/reviewed and this report prepares bounded decision evidence. Examined: the exact scheduler path, its signed regression, A18 binding regression, architecture fitness, pinned A19 effect 3 with effect 2 as a condition, and all four structural final trial predicates/`integration_due` states. Materiality basis: whether scheduling advertises an unbriefable duty, or the proposed exception changes integration/approval protection. Unexamined: A19 implementation/admission/source-core/legacy gate producer or reuse/rollback qualification; full A19 effect 1 and SD-125; signed integration and downstream replay under A19; broad policy/plan/manifest negative qualification; the seven already accepted slice-3 cells as a whole; full suite, production F1 runtime, real ledgers, native issues/network sources, and scientific D1/D2 authority or domain results. No consequential scientific conclusion relied on D1/D2 accepted authority. No retention/projection change. Raw follow-up evidence remains in `/tmp`; only this report and the bundle are delivered to the repository. No claim of complete findings coverage or gate acceptance follows.
3. **Variants, selection and lineage:** yes. Two scheduler behaviors were evaluated: resumed baseline and one repair; the sole implementation survivor was selected by the explicit request/briefability contract and signed regression, not a statistical metric. One new signed test design passed without revision; its baseline experiment had two scratch-harness versions (exception-identity error, then corrected loader). For A19, three predicate interpretations were evaluated on each of four domain/family histories (12 state evaluations, not 12 implementation candidates): actual baseline, effect-3-only gate omission, and combined omission plus assumed eligible legacy work approval. No A19 candidate was implemented or selected. Data are synthetic signed fixtures, reused for comparison; no independent held-out data or held-out claim. The same final implementation test also ran in the focused regression, not as a new variant. Lineage resumes `3429d85c` and its existing fixture helpers from the prior two slice-3 commits; earlier search history is not reconstructed or counted as a new local trial, and its aggregate variant count remains unknown. This follow-up reports only its bounded local counts, with no statistical generalization or cross-family independence claim.

## Evidence hashes

| Artifact under `/tmp/` | SHA-256 |
|---|---|
| `codex-s3-followup-test.log` | `da0742ee1757a40c8ec22d64e27f4c938d7f92830e6c6b39bfd7b8a5f1453a24` |
| `codex-s3-followup-regression.log` | `7a76cb636d90f59fd2f8345069cd7f0b40db8859806b7ce73c4f3b5f146b6cfa` |
| `codex-s3-ready-baseline-check.log` | `b0f78d07db61b23f3fa0525fa53478458a8a68424095c173a79732be4a1bd19e` |
| `codex-s3-a19-predicate-probe.py` | `55edeec33aad517d8a4baf5fd00cd597fffa73bc578c21f8d2a79ec7a38dc141` |
| `codex-s3-a19-predicate-probe.jsonl` | `6585b2c7c8ad87fcf2a98460b0eba4896020b34929dee20a09e6a7dcd31c65ad` |
