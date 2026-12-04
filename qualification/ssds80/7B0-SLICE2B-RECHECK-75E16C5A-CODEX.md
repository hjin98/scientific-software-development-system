<!-- Verbatim record, saved by Claude for plan revision 234, from scratch-l9-2026-11-20/7b0-slice2/CODEX-2B-FINAL-RECHECK.md (trailing whitespace stripped). -->
# NO-PASS — bounded final recheck of slice 2b

**Build `75e16c5a` cannot receive whole-build PASS.** Claude's shared scanner exemption conflicts with the accepted detector-preservation boundary (new B4-FINAL-SCAN below). B3 remains unresolved, and required assembled/per-subcell qualification is not completely supplied. G10's formerly missing real-U/duplicate-claim contrast is closed. G07's wrong-revision and loss contrasts now execute successfully on D1 and, through this review's extension, D2; those observations do not authorize the detector change or close the entire G07 matrix.

**Serious Challenge status:** no new Serious Challenge is established by this bounded recheck. SC-7B0S2-W1 remains outside this engagement's adjudication, as in the build review; nothing here resolves it or the unknown-authorship question. SD-285's accepted, narrowed C1 challenge is the basis for the existing representation contract, not permission to change its detector. The new executable/authority mismatch below is a D4 blocker against that contract. If its owners cannot reconcile loss showing with the preserved detector and mandatory semantic rows, that specific incompatibility needs an owning Challenge rather than an unapproved exemption.

## Binding, identity and authority

Governing SSDP: **7.2.1**. Product: SSDS 8.0 G2 gate-lift, plan revision 233, slice 2b. This is technical review evidence only; it grants no stakeholder acceptance, integration, G2/G3/G4 closure, installation or production authority.

Reviewer/asserter: Codex, GPT-family AI, engaged as **gpt-6.1-sol**. The runtime identifies as GPT-6-based Codex without independently attested suffix information; this report does not certify that suffix. No agents were launched. This context made no candidate edits. The prior GPT repair, inherited GPT detailing, Claude fixtures/review, common authorities, Git and Python limit epistemic independence; no blindness is claimed.

- Candidate: `75e16c5a5d3d1a5f830643b6b86628ccad125ed1`, detached and clean in local non-hardlinked clone `/tmp/codex-2bfinal`.
- Immediate baseline: `d4e37f0b4c30dd70632038b01d7ebad75f0bff73`; original reviewed assembly: `013fc966303dee2aa13098280fcded65dd773adf`.
- Main checkout remained `e5383ffef79f5aeda88c26be7d14cc63ad9c42ee`; its tracked state was clean. Only this report was written there; unrelated untracked files were preserved.
- Root release state independently resolves accepted/public SSDP source `aaeaf8b6b2121b9fb8aba31917c8265649c43954`, recovery `efdd1b59a7592b1cecef0a0013c35b54a7a6315d`. Loaded role/kernel/architecture/workflow/testing/definition/evidence sources match that public source.

Owner paths below resolve at the candidate; line numbers are candidate-local.

| Owner | Git blob |
|---|---|
| `orchestrator/docs/ssds-8.0-architecture.md` | `008927f030dfa10e45789a45510c947b10ea2169` |
| `orchestrator/docs/ssds-8.0-mechanism-catalogue.md` | `316b11bf94f1455de2850dc920ccce3c58e12e2a` |
| `workplans/active/SSDS-8.0-G2-7B0-SLICE2-DETAILING-DRAFT.md` | `183d5df2f2cd19b3e14d260860984e562a9d1f29` |
| `workplans/active/SSDS-8.0-G2-7B0-DETAILING-DRAFT.md` (D01) | `36eabb8431a6fb9b779d4d02b59b3970c9f4f7a7` |
| `workplans/active/SSDS-8.0-G2-7B0-SLICE2-C1-ADDENDUM-DRAFT.md` | `375005ae0512d756fa6f5d63cce7898fa0d08939` |
| `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md` | `b93e603c2a7e3e55697aeacc3cc24465f6b51424` |
| `qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md` | `20d78a97f756a1e932196510d9b080359700b8f8` |

Handoff SHA-256: `8582d329161d581b8ec2c870430f95f5b2c0007c0ecb1d809c538ec3f8e618c5`.

## New B4-FINAL-SCAN — global identity exemption exceeds the accepted security/compatibility boundary

This local ID is distinct from the earlier unavailable-candidate B4 whose regression attribution was withdrawn in `CODEX-2B-B4-RECHECK.md`; that withdrawn attribution is not reopened here.

**Locator:** `orchestrator/src/ssds/admission/checks.py:124–126,152–165`; consumers include `admission/request.py:247–278`, `admission/genesis.py:133–149` and `interface/render.py:147–190`.

**Authority:** Manual/catalogue §24.1 excludes fields whose grammar is a digest or identity from the entropy check; it does not independently authorize this global token exemption. More specifically, stakeholder **SD-285**, record lines **2200–2212**, accepts C1 option A with the detector and frozen `/1`–`/3` unchanged and explicitly records **“Rejected: an identity exemption in the detector”**. **SD-286**, lines **2213–2219**, again preserves the detector and threshold. C1 §4(4), lines 184–195, and C1-N3 at line 228 preserve `admission/checks.py`, preview and `/1`–`/3`. These specific accepted constraints must be reconciled; the broad identity wording does not silently supersede them.

**Observed scope and counterexamples:**

1. The new regular expression is in shared `secret_detected`, with no system/schema/field selector. It changes new request records, retained objects, parsed genesis values/analyzers and snapshot checks wherever that function is used, including `/1`–`/3`. It is not confined to authenticated loss-record trust-root fields or activated schema-2 `/4`.
2. With only the added `_EXEMPT` member disabled in memory, a canonical JSON object containing the fixture public key has `HIT`; with the candidate scanner it has `NO_HIT`. Through the actual `retained_object_check` and `gate_core_display`, an unchanged reference core correspondingly changes **WITHHELD → SHOWN**, with identical core bytes and prefix-shaped inputs. This is a synthetic retained-ADMISSION fixture, not proof that those bytes passed old intake or that a particular production historical showing exists. It demonstrates the old-core display reader's dependence on the changed scanner; it does not establish a reachable old signed-core campaign.
3. A synthetic `password` value comprising the fixed public-key-looking prefix plus a 40-character high-entropy synthetic secret and three padding characters loses its entropy hit. It need not occur in a public-key field or include `ssh-ed25519`. This demonstrates a new heuristic blind spot in arbitrary values, not leakage of a live credential or a completed signed unauthorized admission. Existing digest-shaped exemptions have their own limitations; they do not authorize this expansion.
4. Known credential patterns are checked before exemptions. Synthetic provider-token/private-key-header/connection-string controls still hit, as does a separate high-entropy public-key comment; an overlong key-like token still hits. Thus this is not a demonstrated bypass of all known credential patterns. It cannot justify a claim that real credentials are impossible to hide.

**Historical/replay distinction:** no signed entry, receipt, record, checkpoint encoding or core projection was edited by Claude's commit. Historical folds are not re-admitted merely by reading them. However, display-time security results are recomputed, not frozen in those signed core bytes; the experiment above changes that result. New old-system intake can also differ. Keeping derivation `/27` does not establish scanner/display behavioral parity. No cross-build production replay was run.

**Loss record and other fields:** the new scanner does let the tested real signed loss trajectory reach the assessment refusal. I independently repeated it on D2. The entire actual `LEDGER_LOSS` record scans clean under the candidate, and a **fresh post-loss REJECT** is admitted. Reinstating only the old exemption set makes that fresh showing refuse `SECRET_DETECTED`. I found no additional blocking lifecycle field in this trajectory. This is not qualification of every lifecycle kind, key comment, witness locator or control payload; arbitrary comments/other strings remain scanned, as they should.

**Minimal repair:** restore the accepted shared-detector/frozen-system boundary and resolve loss showing at its narrowly applicable representation/field-grammar/security owner, retaining required semantic rows, credential checks and ordinary refusal behavior. If that cannot be done under the accepted C1 contract, obtain an explicit owning amendment before broadening the detector. Qualify the actual loss path together with arbitrary-object negatives, frozen-system controls and old-core display behavior. Do not remove required rows, globally whitelist `public_key` keys, or treat the passing loss test as authority for the change. This review proposes no implementation and accepts no amendment.

## Original blocker dispositions

### B1 — qualification partly closed; blanket G07 closure is unsupported

**G01/D4 and G03 recorded-author:** the repair's actual D4 Q→U frame and recorded-author holder ACCEPT/REJECT controls pass in this recheck. These close the specifically missing contrasts in the original review, within their fixture boundaries.

**G07:** `test_gate_slice2b_repair.Native` exercises D1 wrong revision and loss. The original `test_gate_slice2b.NativeD2` inherits from the original Native, not the repair Native; it therefore does not automatically run those new methods. I ran an external subclass of the repair Native with `DOMAIN='D2'`: both wrong revision and loss reach the expected `OBLIGATION_REVIEW_OPEN`, and the loss extension also admits fresh REJECT. The repaired D1 loss test now reaches the intended downstream check, so the earlier repair report's “not qualified” observation is superseded for this exact candidate's behavior. Its warrant remains blocked by B4-FINAL-SCAN.

The whole row still needs **per-subcell** accounting. Slice-2 detailing lines **577–578,588** retains D01's full contrasts; **D01 line 341 explicitly requires D1/D2 separately** for missing/wrong-revision/wrong-run/co-submitted/revoked/blocked/loss-withheld, standing/basis-staleness and showing-population controls. Claude's short check does not bind complete receipts for that population. This bounded recheck executes the two newly missing assessment cases in both domains; it does not certify the remaining full row through inference from shared code or a green aggregate.

**G10:** the missing real-U/duplicate-claim contrast **is closed**. `AdmittedU.test_g10_u_claim_and_duplicate_at_admitted_head` reaches an actual admitted-head U, claims the real GATE obligation through a signed HUMAN-bound request, observes T/DISCHARGED, then refuses a duplicate with `OBLIGATION_PREDICATE_UNMET` and `REF_OBLIGATION`. Detailing line **591** and D01 line **344** require duplicate refusal, not a particular reason code or the dedicated `OBLIGATION_DISCHARGED` branch. A successful task-envelope-bound GATE claim is not an added requirement of those rows; its absence is not retained as a blocker. The test's externally supplied signed policy-adoption input leaves that producer unqualified, as its author discloses. Other G10 contrasts retain their existing owners/receipts; this is not a fresh whole-row campaign.

**Remaining acceptance evidence:** D01 lines **373–378** require complete affected regression, assembled SSDS/fitness and applicable Core/frozen-profile evidence. The handoff leaves the full suite to Claude; no complete exact-`75e16c5a` result was supplied or located in the inspected scratch receipts. The inspected `full-2b-repairs/suite.txt` says `FAIL test_*`; its `run.log` records a directory/argument invocation failure and has no candidate binding. That is a failed harness receipt, not evidence of a candidate test failure and not completed acceptance. I did not repair/restart it. A later properly bound completed receipt can discharge the relevant evidence obligation without repeating this review's work.

**Minimal repair for B1:** supply the full G07 subcell ledger and exact assembled required results, executing missing real-owner cells where necessary; distinguish the present successful observations from acceptance of B4-FINAL-SCAN's mechanism. Keep slice-3 consumers with slice 3. No full-suite result alone substitutes for a missing discriminating subcell.

### B2 — bounded NATIVE item-only repair passes; unchanged authority limits remain

Inspection and focused tests support `_item_gates`/`gate_names` (`workflow.py:886–925`): applicable accepted/lint-clean item demand is added on schema-2 `/4` NATIVE subjects, using retained output subjects and this enactment's effect-keyed write set. Preparation/reconstruction/Admission/support/qualified inspector agree in the tested item-only history; undeclared/unrelated controls refuse. All four historical-system/unactivated controls pass. No new B2 counterexample was found. The prior mode-only, T8, mutant and larger repair receipts were read as limited author evidence, not rerun or promoted into whole-build qualification.

### B3 — failing closed and disclosed is not whole-build closure

The two LEGACY refusal pins pass. The policy-gated case retains a current `LEGACY_ACCEPTANCE`, yet subject validity and the item's gate term are F; `required_gate` returns None and no GATE is due. These tests preserve the obstruction rather than repair it (`test_gate_slice2b_repair.py:114–139`; `workflow.py:911–925`; `items.py:919–931`). Opening a shared gate can affect legacy subject validity as well as native item discharge, so a reviewer cannot silently choose that semantics. Manual/catalogue §§5.5, 10.4, 11.3/11.5 and 19.2 remain the relevant owners.

**Answer:** a specifically scoped NATIVE repair can receive a bounded technical receipt while this distinct owner question waits. **The whole slice-2b build cannot receive unqualified PASS merely because B3 fails closed and is disclosed.** Its missing legitimate route remains an applicable blocker unless the real authority explicitly accepts a narrower/provisional scope or resolves the separate legacy/item contract and the resulting implementation is qualified. A drafted stakeholder question is neither that disposition nor acceptance. Keep the existing failing-closed behavior until the owner answers; do not bypass legacy acceptance or remove the item's required gate.

## Executed evidence and limits

All test executions used `/tmp/claude-1000/ssds-runtime-20261115/bin/python -B`, from `/tmp/codex-2bfinal/orchestrator`, `PYTHONPATH=src`, one test job at a time. Temporary signed fixture API calls use temporary repositories/homes; no ledger CLI or production ledger was used. **21 test executions across five sequential batches passed**, including one repeated loss test strengthened after the first probe batch:

| Batch | Selection / result | Log |
|---|---|---|
| 1 | repair `Native`, `PublicKeys`, `AdmittedU`: 4 OK, 27.818 s | `/tmp/codex-2bfinal-key-native-claim.log` |
| 2 | repair `D4`, `RecordedAuthor`, `ItemOnly`, `Legacy`, `Recut.test_b2_historical_systems_and_unactivated_four_keep_item_gate_state`: 7 OK, 47.975 s | `/tmp/codex-2bfinal-repair-owners.log` |
| 3 | retained display differential, synthetic password/known-pattern controls, D2 wrong revision and D2 loss/fresh REJECT: 4 OK, 18.306 s | `/tmp/codex-2bfinal-probes.log` |
| 4 | C1 `BaseBehaviour`, `NoResult`, `CredentialGenesis`, `Display.test_c1_n1_new_request_content_is_still_scanned`, `Display.test_c1_hit_is_refused_before_retention_and_never_displayed`: 5 OK, 7.590 s | `/tmp/codex-2bfinal-c1-regression.log` |
| 5 | D2 loss strengthened with old-detector fresh-showing refusal: 1 OK, 12.713 s | `/tmp/codex-2bfinal-loss-original-check.log` |

The probe lives at `/tmp/codex-2bfinal-probes.py`. Run it without arguments for batch 3, or with `D2.test_loss_lifecycle_fields_and_fresh_reject` for batch 5. Batch-3's script differed only by omission of batch-5's extra old-detector showing assertion and command-line selection. No failed execution was hidden and no production mutation campaign was run. In-memory removal of the one new exemption isolates Claude's change; it is not a full execution of the older build.

SHA-256:

```text
66c90feb8b42db2599d46f8d73c2e004db5d07508c65c1e1c6c78474bbf7237b  /tmp/codex-2bfinal-probes.py
b23d603c86c8fee0572f8aeb7068a14de3f0eb3ab5f87a0a54affcb608f5cfab  /tmp/codex-2bfinal-key-native-claim.log
8ad905af50bbe79f48aa0afc8b842809d27823a89ca5dfc3cda287f5ff13af93  /tmp/codex-2bfinal-repair-owners.log
b00c9825f826b0347c57fb6dc03742df28795b661d3d838156c418084387d265  /tmp/codex-2bfinal-probes.log
49cb5a9f8f65fca657cee09a6db2c357380aa35e2a694a283a832815d945d7a9  /tmp/codex-2bfinal-c1-regression.log
b7f75be12d3edc7bc947f96bebf92e129afe3cf4ebc07b7c9b5080197de1ca85  /tmp/codex-2bfinal-loss-original-check.log
```

`git diff --check 013fc966..75e16c5a` passed. Candidate/main tracked trees stayed clean. Protocol source/dist, ledger schema, History checkpoint owner and gate-core projection have no changes in that interval. This does not establish all runtime historical behavior unchanged.

**Not examined or certified:** full SSDS/Core/fitness or package suites; complete G/A/N matrices; all G07 remaining subcells; independent repetition of prior mutants/T8/mode-only/consumer campaigns; all lifecycle kinds/control payloads; naturally reachable old signed-core/display migration; frozen `/1`–`/3` behavioral replay; production scale, concurrency, recovery, policy producer, actual cutover/installation or scientific D1/D2 validity. No network attempt, project commit, push, install command or real-ledger command ran; `~/.ssds` was untouched. No source/distribution change calls for running the protocol-release acceptance workflow in this report-only task. Unexecuted required build checks remain owed.

## Project-memory applicability

The named parent plan binds PEM. Independently resolved the designated integrated publication line, local `origin/main` at `af02a1ac6236e51e99fec3b981f88c0fa3317699`, and SD-144's accepted first publication, blob `e389eea6f0820760d7fe8e0b9ea1d7e4b923b621`. Extracted `/tmp/codex-2bfinal-accepted-pem.md` validates with candidate `source/project_engineering_memory.py`: schema 1, five families, zero notices. The candidate's inherited protocol PEM blob `15617971...` is not a validated same-branch overlay. The accepted file retains reconciliation metadata, but acceptance/publication comes independently from main/SD-144. Its SSDS coverage is UNINITIALIZED, and all five families remain external protocol-project evidence.

```yaml
pem_basis:
  accepted_project_state: af02a1ac6236e51e99fec3b981f88c0fa3317699
  accepted_pem: hjin98/scientific-software-development-system@af02a1ac6236e51e99fec3b981f88c0fa3317699:PROJECT-ENGINEERING-MEMORY.md
  candidate_overlay_semantic_candidate: NONE
has:
  - id: DS-001
    disposition: REVIEW_REQUIRED
    reason: External proxy-evidence hypothesis only; current real-owner and claim limits independently checked.
  - id: PC-001
    disposition: NOT_APPLICABLE
    reason: No protocol/profile replacement; frozen product-system controls derive from current task owners.
  - id: FF-001
    disposition: NOT_APPLICABLE
    reason: No immutable bootstrap publication.
  - id: SP-001
    disposition: NOT_APPLICABLE
    reason: No source-router/package repair.
  - id: SP-002
    disposition: NOT_APPLICABLE
    reason: No fallback/recovery publication.
```

All five canonical metadata blocks, not only the summary, were searched. The bounded historical fallback was the supplied build-review/repair/Claude-check lineage and accepted C1 decision/addendum/build-review records. No absence or recurrence count is inferred from incomplete memory, and no memory was updated. Personal Codex memory supplied the reminder to bind immutable owners and keep review separate from acceptance; no old verdict was treated as current evidence.

## Three required answers

1. **Material findings:** new B4-FINAL-SCAN, the unapproved global detector exemption and its cross-system/display impact, is blocking. G10's missing real-U/duplicate contrast is closed; G07's new D1/D2 contrasts pass within the stated bounds, with full qualification still owed. B2's bounded NATIVE repair passes; B3 remains unresolved. All material tool findings, including the unbound failed author-suite harness receipt, are reported above. No agents were launched. No empirical scientific finding was identified.
2. **Realized results / gate evidence and null envelope:** yes: technical fixture results were run/reviewed and this record prepares bounded review evidence. Examined the exact candidate deltas and relevant assembled gate-demand/preparation/Admission/support/inspector, loss-record, secret-scanner, retained-display and authority boundaries. Materiality basis: legitimate gate liveness, confidentiality withholding, immutable historical interpretation and required qualification. Materially unexamined areas are enumerated above. No scientific dataset/result or consequential scientific D1/D2 judgment was evaluated; no product retention/projection behavior was changed by this reviewer. The retained report/probe/logs are AI assertions and fixture observations, not stakeholder acceptance.
3. **Variants / selection / lineage:** yes. Static comparison covered three immutable build states, `013fc966 → d4e37f0b → 75e16c5a`; runtime tests executed only the final build plus two in-memory scanner configurations (candidate exemption set versus its exact prior set). The external probe had two source revisions: initial four-test probe; then the added old-detector fresh-loss-showing assertion and command-line selection, with only that strengthened case rerun. Cases were selected to distinguish the named contracts, not maximize passing counts. The display/password follow-ups were exploratory after inspecting the shared scanner; D2 reused the author fixture/methods. There was no held-out dataset, split, blind evaluation or held-out reuse. The prior repair's four production snapshots, 13 distinct mutants/14 trials, adaptive fixtures and earlier review history are inherited disclosures, not this turn's experiments; their total earlier search history remains unknown beyond the supplied records. Local counts are not whole-lineage counts, and no independent statistical or exhaustive-security claim follows.
