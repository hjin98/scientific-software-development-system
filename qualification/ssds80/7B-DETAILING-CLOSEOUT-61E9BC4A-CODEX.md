# 7b-i to 7b-iv bounded closeout

Governing SSDP **7.2.1**. Completed the handoff's documentation closeout; **proposed, not recorded or accepted**.
Asserter: Codex, assigned GPT-family designer (requested gpt-6-astra role); this is not a runtime-model attestation
or independent Review. No agents were launched. Prior Claude-family PASS verdicts belong to their bound inputs;
**Claude-family review of this closeout diff remains required before recording**.

## Serious Challenges and remaining boundaries

No new Serious Challenge or blocker was established by this bounded closeout. SC-L9T1-1, SC-G2,
SC-7b-iv-1/C1 and SC-7b-iv-2/C2 remain open at their existing owners, as do iii-C1/C2 and iv-C3.
The interims and owner-blocked cases remain explicit; no stakeholder answer, build acceptance, G2, G4,
L9g/L10 closure or runtime qualification is claimed. The S-16/R98 token distinction stays with integration;
#69/P1 and the previously routed GR29/6b freeze observation remain outside this closeout.

## Delivery and custody

- Clone: `/tmp/codex-7b-close`; branch: `codex/7b-closeout`.
- Parent: `2d7d3e26868058b9a878004129727fab44c94e29`.
- One commit: `61e9bc4afa911a338107c50f51fe9d3d122c2380` — `docs: apply bounded 7b detailing closeout notes`.
- Bundle: `codex-7b-closeout.bundle` in this report's directory; prerequisite is the parent above.
- Bundle SHA-256: `7c202277d63690edaa349ded5af768c96edffbf887d88d19bb29c02d8df3d234`.
- Exactly four committed paths: `workplans/active/SSDS-8.0-G2-7B-{I,II,III,IV}-DETAILING-DRAFT.md`.
  The report and bundle are the separately authorized scratch deliveries; no other repository file was changed
  by this task. No production code, generated source, ledger, release owner or PEM was edited; no network or push.
  `/tmp/codex-l9g` was not accessed. Project PEM remained cold for this bounded proposed-draft correction.

| Draft | Committed blob |
|---|---|
| 7b-i | `9ff61599f2a0a9c837a707a72e551970acb46e39` |
| 7b-ii | `d47ac35206476c7563ec82c9f5d79d22d031c397` |
| 7b-iii | `f04e3c163d5a6c926689e80fc06537a6c6474d08` |
| 7b-iv | `0707debcabcbacfd3e6a6c48bc6251a351371847` |

Each header now says `proposed detailing; cross-family recheck PASS; closeout notes applied; not recorded`.
Each draft has one Closeout paragraph binding the input, notes, sibling deltas and outstanding diff review.
Historical sibling blob bindings remain visible; their bounded closeout deltas are at this delivery commit.

## Note dispositions

Recheck names below resolve in this report's directory. All notes were applied or verified already complete;
**nothing was rejected or left unapplied**. iii-RN2 required no new semantic edit because its handoff was already done.

| Note / recheck | Disposition |
|---|---|
| i RN1 — `recheck-da36ccba.md` | Applied in R4/T7: X ends, new iteration, no mode/tenure/publication effect; L4/R98 supplies the token, possibly non-merit OBLIGATION_PREDICATE_UNMET. |
| i N1 — `recheck-7b-i-repair2-2d7d3e26.md` | Applied in Repair 2: `_shape` already reads candidate mode; 7a at `34620741` supplies the overlay/tenure start; qualify the existing freeze path, no duplicate predicate or required 7a code change. |
| i N2 — same Repair 2 recheck | Applied in placement/T28: inherited prospective-triple owner retained; frozen held and prospective triples yield SOURCE and DESTINATION, with both SOURCE details; a clear prospective triple leaves SOURCE only. |
| i N3 — same Repair 2 recheck | Applied in T28: clear held r0 with BLOCKED/REVOKED r1 gives DESTINATION-only and no_frame=freeze under the inherited prospective-triple rule, preserving actual earlier ends. |
| ii RN1 — `recheck-7b-ii-9df9de1c.md` | Applied in R2/T2 and repair summary: old native-source unit shape retains staged SCHEMA_RECORD here; ENACTMENT_ROLLBACK replacement belongs to iii slice 1 under 7a RN9/iii-R1/R9/GL B9-G19. |
| ii RN2 — same ii recheck | Applied in T16: legal entry without record, even with missing T acceptance, asserts only ENACTMENT_MISSING, no T-preflight ENACTMENT_CUTOVER. |
| iii RN1 — `recheck-7b-iii-a7baebe9.md` | Applied in R3/T6, with R7/C1 references reconciled: only units whose effective subject at k-1 is s; positive control rolls P back while nested ex-UNGOVERNED A stays NATIVE. |
| iii RN2 — same iii recheck | Already closed, explicitly noted: input iv binds repaired iii blob `5ce0ab73022af6b0b439285950fee7cd6895186b`, carries T15 into T26, both interims and the freeze. |
| iii RN3 — same iii recheck | Applied in R11/L10: missing exit record is STRUCT_MODE_MIXED/merit; ineligible recorded approval is ENACTMENT_MISSING/non-merit, possibly permanent; build must distinguish them despite the baseline helper returning MISSING for both. |
| iv RN1 — `recheck-7b-iv-2d7d3e26.md` | Applied in R4/T7/T16 and dependent summaries/R7: iii's narrowed set, demoted-subject negative and still-nested-subject positive control. |
| iv RN2 — same iv recheck | Applied in R8/T7/L10: explicit ineligible recorded native-exit approval row and missing/ineligible merit asymmetry. |
| iv RN3 — same iv recheck | Applied in T7: legal entry with no record asserts only ENACTMENT_MISSING, even when T acceptance is missing. |
| iv RN4 — same iv recheck | Applied in C3: §7.6's defined counting at tenure-start integration favours option 2; §1.6 favours option 1; recommendation and fail-closed interim remain proposed. |

## Checks and coverage

Read the handoff, all five named rechecks and affected draft passages; inspected the changed diff and relevant
owners: unchanged Manual blob `38f75696a94a3eb8565fccb3f09f2eba6bbc09c9` (§1.6/§7.6), catalogue blob
`90bf3eae031966bc7f2324082428ef33c381fd46` (§7.6), GL blob
`843b5439f48d05ab15e6db551d22c63ee1cb9af9` (§4.11), accepted 7a grammar and iii stage/reason owners,
and structural/frame code at `de7ed2e0` and `34620741`, plus baseline unit-approval controls.

Passed: `git diff --check 2d7d3e26..61e9bc4afa911a338107c50f51fe9d3d122c2380`; exact four-path change boundary; branch/parent identity;
one Closeout and required status per draft; unchanged ordered T-row identities; one-commit delivery;
`git bundle verify` and bundle ref/prerequisite checks. The clone is clean after commit. These are documentary
and custody checks, not execution of the future test rows. No product tests, builds, model probes or production
trajectories were run; the prior recheck probes were not rerun. Protocol-source/generated acceptance workflows
are not invoked because neither protocol source nor generated descendants changed.

## Three required answers

1. **Material findings:** the 13 note dispositions above; no additional material finding or scientific finding.
   Existing Challenges, owner questions, unexecuted qualification and the missing/ineligible diagnostic distinction
   remain visible. The materiality basis is whether wording could alter mode, tenure, permission, reason/merit,
   iteration/budget, evidence applicability or F1.
2. **Realized results / gate evidence:** no scientific results produced, run or reviewed and no scientific gate
   evidence prepared. This is an engineering draft/review handoff. Null envelope: examined the documents,
   code excerpts and custody checks named above; materially unexamined are assembled `/4` Admission, actual
   admitted-challenge T28 trajectories, nested-subject rollback, complete re-cutover/fence/approval-loss paths,
   replay/checkpoint execution, real ledgers, G4 and stakeholder adjudication. All proposed test rows remain owed.
3. **Variants:** zero analysis, pipeline, preprocessing, model or parameter variants evaluated; one supplied
   four-draft candidate was corrected into one delivered commit. Selection criterion: faithful application of the
   named notes without deciding open owner questions or adding semantics. Data: bound repository documents/code
   and five rechecks only; no dataset or held-out reuse. Lineage: parent `2d7d3e26` and its recorded repair/recheck
   history, then this closeout; no delegated work, resumed experiments or new probe trials. Earlier probe histories
   remain in their original reports and are not counted as this run's trials; no aggregate historical search-count
   or runtime/model-independence claim is made.
