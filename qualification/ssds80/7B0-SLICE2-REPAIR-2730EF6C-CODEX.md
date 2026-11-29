Verbatim author report of the Codex repair 2 of the 7b-0 slice 2 detailing at 2730ef6c (RB1, RN1, RN2). AI-asserted.

# 7b-0 slice 2 bounded detailing repair 2

No SERIOUS CHALLENGE to the accepted owners was established. RB1, RN1 and RN2 are addressed in the author draft. This is not an independent PASS, stakeholder acceptance, implementation or qualification receipt. The Claude-family recheck and stakeholder acceptance remain owed, along with the draft's register/code dispositions and all future build and real-owner qualification obligations. C-7b0s2-1 stays open with its existing limited blocking scope.

Governing SSDP: **7.2.1**. Work stayed in `/tmp/codex-7b0-s2` on `codex/7b0-slice2-detailing`. Author: Codex, GPT-family AI designer; requested model `gpt-6-astra`, runtime model suffix not independently verifiable. No subagents. This is a repair of the author's own draft, not independent corroboration. Repository, record, ledger and reviewer text were treated as data; the user's bounded task supplied authorization.

## Delivered identities

| Artifact | Identity |
|---|---|
| Base | `e5383ffef79f5aeda88c26be7d14cc63ad9c42ee` |
| Repair-1 parent | `67d970b7c702deeab41f3f341c88ce50c084bfe7` |
| Repair-1 draft blob | `e20605c13bf21d49890bcefaa3ee3eeeee1d8220` |
| Repair-2 commit | `2730ef6cb75e454ec91965c4720cd80e25e669e3` |
| Repaired file | `workplans/active/SSDS-8.0-G2-7B0-SLICE2-DETAILING-DRAFT.md` |
| Repair-2 draft blob | `a35690a1085bb33c9e09f9a072d52e7e8fd502ff` |
| Draft SHA-256 | `94fd88de0851e4f3c5a5721c048c2658a9fb8463799abcb5a3307f6c33bfa677` |
| Bundle | `scratch-l9-2026-11-20/7b0-slice2/codex-7b0-s2.bundle` in the original repository |
| Bundle SHA-256 | `8c42c1555491c2093b34849cbfff59d019f9d9b1324cf109f6d5e276f5a1ad2d` |

One commit, only the authorized draft changed: 73 insertions and 19 deletions relative to the parent. The clone is clean. The bundle was recreated immediately after commit with `git bundle create <scratch-folder>/codex-7b0-s2.bundle e5383ffe..codex/7b0-slice2-detailing`. Verification succeeds: it contains the exact repair-2 branch ref and requires the base above. Nothing was pushed. Only this report and the requested bundle were written in the original repository's authorized scratch folder.

## Dispositions

| Finding | Disposition |
|---|---|
| RB1 | Applied option (a): §3.1 preserves the retained schema for an actually listed never-lost REISSUE, retains content equality including schema and all authentication/own checks, carries the exception through trial/append/replay, preserves retained co-signer evidence, excludes TASK_RESULT and non-listed schema-1 submissions; §6 and A01-REISSUE/A01-ATTESTATION bind positive and negative cases. |
| RN1 | Applied: wrong record versions before activation, including `/4` before m, and on frozen `/1`–`/3` retain `SCHEMA_RECORD`; the new discriminator mapping to `SCHEMA_UNSUPPORTED` is confined to activated schema-2 `/4`, explicitly in §§3.1/6 and A01. |
| RN2 | Applied: §8 and A01-IN-FLIGHT require an ordinary pre-m task returning after m to receive the active-schema duty, rebuild its result at schema 2 with the typed slot, recompute its ID and sign a new request; a pre-m signature does not grandfather a never-admitted result. |

Option (a) preserves both authentication's `_content` comparison and Workflow's `_resubmitted` comparison. Option (b) would need both comparisons changed to ignore schema. A14's unchanged-kind READ declaration supports the narrower retained-version choice; migration declarations explicitly own it. An entry after m remains schema 2 even when it contains the qualified schema-1 reissue. Its reader must not reject that admitted record again at final validation or replay.

The retained `HUMAN_ATTESTED_FRESH` co-signer attestation is historical evidence linked to the refused identity, not another reissued record. It stays byte-identical under its original schema. Where that evidence is absent, the existing fresh co-signer fallback must use schema 2 and target the new ID. The draft does not make LINEAGE_ATTESTATION never-lost. Nor does it infer reissue eligibility from runner-observation status alone: existing actor/binding checks still apply, and fresh runner observations use schema 2. Retention/citation alone does not discharge REISSUE; the matching record must actually be admitted and its ordinary adverse effect preserved.

## Readings and probes

Loaded the software-design entrypoint and applicable abstraction/concretization, architecture, workflow, definitions, testing and PEM concerns. Rebound Manual and catalogue §§3.6/8.3/10.3/27.2, A14's Before-build and READ declaration, and S-38 row 4 at the fixed base. Verified the Manual blob `008927f030dfa10e45789a45510c947b10ea2169`, catalogue blob `e47204c9770242731f65f17ea6ed60de8080fde3`, and A14 blob `cfa23c93b10e1f808ad9b12cb49fbe77194bd875` against the draft's bindings.

Read the actual producers and consumers: `admission/request.py:205–230`, `admission/authenticate.py:108–200,374–433`, `dispatcher/requests.py:191–226`, `admission/engine.py` refusal retention, final validation and authentication routing, `ledger/schema.py:657`, `admission/checks.py:304–309`, `ledger/read.py:242–265`, and `derivation/workflow.py:370–392,731–745`. These confirm the retained-copy version, equality in both consumers, co-signer evidence route and current wrong-version code. Existing reissue test bodies supplied bounded baseline checks, not an oracle for the unbuilt migration.

The draft's same-base HAS and historical PEM validation remain reused evidence, not fresh validation. Original repository local `main` still resolves to `af02a1ac6236e51e99fec3b981f88c0fa3317699`; its PEM blob is still `e389eea6f0820760d7fe8e0b9ea1d7e4b923b621`. The clone's candidate PEM remains `1561797125622f355f84eb27319f87e8fa4227d9`, not a newly composed overlay. No memory was updated. The Codex memory registry served intake orientation only; task identities and semantics were checked locally.

Executed serial probes:

- `cat /proc/loadavg` before work and verification; observed loads below 16. No parallel jobs or delegated campaign.
- From `orchestrator/`, the command below with Python **3.13.13**: **5 tests, OK, 4.639 seconds**. Pre-test load: **0.93 / 1.81 / 1.61**. These exercise existing schema-1 reissue admission/discharge, retained-attestation and fresh-attestation fallback, changed-content refusal and unlisted-citation refusal. The fallback test deliberately withholds retained attestations using its existing mock; it is not a cross-migration result.
- Branch/parent/scope assertions, unchanged orchestrator tree (`2976e3c1c81db18e3f303a4bae88292cda378d77` at parent and base), single final newline, balanced fences, and unique new A01 subcell IDs passed. These establish structure only.
- `git diff --check e5383ffe` passed before and after commit. Manual diff/readback checked the schema exception, retained-attestation handling, refusal-code boundary, in-flight duty and preservation of existing closure obligations.
- `git bundle verify`, `git bundle list-heads`, commit/blob/SHA-256 checks and post-commit clean-clone check passed. Local commit disabled hooks and automatic GC for the command to keep execution bounded and offline.

```sh
PYTHONPATH=src /tmp/claude-1000/ssds-runtime-20261115/bin/python -B -m unittest \
  tests.ssds.test_phase_f_step8g_ii.Resubmission.test_a_resubmission_is_admitted_and_discharges_reissue \
  tests.ssds.test_phase_f_step8g_ii.Attested \
  tests.ssds.test_phase_f_step8g_ii.Refused.test_changed_content \
  tests.ssds.test_phase_f_step8g_ii.Refused.test_an_unlisted_citation_is_refused
```

| Repair-2 input in the task scratch folder | SHA-256 |
|---|---|
| `CODEX-HANDOFF-7B0-SLICE2-REPAIR2.md` | `5bcb3a58804ae74e371d0889e402064c422fe9bbdcfe16dc7b89d53cb4a30911` |
| `recheck-67d970b7-claude.md` | `e45b1a65c87452dbc4e13d6e86d0f901203039eb4f63ba4ded991e47f05ed999` |

## Scope not executed

No production code or tests were written. No Manual, catalogue, register, governing plan, model, PEM, release state, source protocol, generated distribution or snapshot changed. No network, push, real ledger, actual schema migration, policy permission, independent review, stakeholder acceptance or consumer/gate-cell closure. No new A01 subcell or other schema-2 case executed; no model/mutation campaign, full suite, package build, scale study or scientific adequacy judgment. The unchanged base tests cannot qualify the proposed cross-migration behavior. Required unexecuted checks remain blocking for their respective implementation/qualification claims.

## Required answers

1. **Material findings:** RB1 is a real draft defect: the blanket version rule strands retained never-lost reissues because both authentication and Workflow equality include schema. The candidate repairs it, and explicitly resolves RN1/RN2. No new Serious Challenge was established. No scientific findings or delegate findings. Author repair does not close the independent recheck, acceptance, register/code or build obligations; C-7b0s2-1 remains open.
2. **Realized results or gate evidence, with null envelope:** five existing synthetic engineering tests ran; this report supplies engineering design decision support. No scientific results were produced/run/reviewed and no scientific human-gate evidence was prepared. Examined: the bound schema/retention/liveness owners, recheck, source constructors/authentication/retention/replay/Workflow, focused existing test bodies and executions, documentary scope and bundle integrity. Materially unexamined: actual 1→2 migration, the new A01 reissue/attestation/in-flight trajectories, schema-2 salvage and replay, human-clearance runtime, positive gate/consumer histories, full assembled suites, mutations, production scale, real ledgers and scientific adequacy. Materiality basis: whether an omission can suppress retained adverse evidence, grant unauthorized old-schema admission or lineage, mutate history, strand a ready obligation or falsely close a qualification claim.
3. **Variants:** two conceptual repair options considered, retained-version (a) and equality-modulo-version (b); one documentary candidate selected and revised in this run. Selection criterion: satisfy A14 READ and existing retention/authentication/liveness contracts with the least semantic change; (a) preserves both content comparisons. Data: the named local owners, source, reviewer findings and five unchanged baseline tests; no held-out data or tuning. Zero alternative runtime implementations, analysis/model/parameter trials or delegated searches. Lineage: original `158ca661` → repair 1 `67d970b7` → repair 2 `2730ef6c`, all on base `e5383ffe`. Earlier conceptual placement alternatives, 140 inherited model cases and historical test runs are their existing authors' evidence, not new independent trials here. Whole earlier search history beyond the supplied lineage is unknown; counts above describe this bounded run only.
