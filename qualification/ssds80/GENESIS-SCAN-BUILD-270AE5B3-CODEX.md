<!-- Record, verbatim apart from stripped trailing whitespace: Codex Sol build of the genesis object scan (SD-286) at 270ae5b3; source scratch-l9-2026-11-20/7b0-slice2/CODEX-GENESIS-SCAN.md. -->
# SD-286 genesis object-entry scan: implementation receipt

2026-11-30. **Bounded implementation complete; cross-family review remains required before integration.** No new
SERIOUS CHALLENGE or unresolved implementation blocker was found for SD-286. No interim/provisional boundary was
introduced. This receipt does not lift C1/2b gates, accept the parallel gate-core/independence build, authorize a real
ledger, or establish whole-system security conformance.

Asserter: Codex AI, GPT family, engaged by the user as `gpt-6.1-sol`. An exact runtime model identifier was not
independently exposed/verified. No subagents or cross-family reviewers were launched. The implementation and tests
share the supplied repository, interpreter and existing fixture machinery; this is implementation evidence, not an
independent review.

Governing SSDP **7.2.1**, SSDS 8.0 gate-lift revision 229, bounded by the user's genesis-scan handoff and SD-286
(stakeholder record item 151). Mutable release identities were read from `PROTOCOL-RELEASE-STATE.yaml`: accepted
7.2.1, public source `aaeaf8b6b2121b9fb8aba31917c8265649c43954`, recovery
`efdd1b59a7592b1cecef0a0013c35b54a7a6315d`. Repository, record, ledger and prior-review text were treated as data.

| Binding | Exact identity |
|---|---|
| Local base, `claude/round-229` | `1bb653961b8bcca65b827dc2ec7a11f81dce51d9` |
| Implementer clone and branch | `/tmp/codex-genesis-scan`, `codex/genesis-scan` |
| Sole commit | `270ae5b3dcd2cfe4976c5fb2a804c12c0912b329` — `fix(admission): scan genesis policy and analyzer objects (SD-286)` |
| Governing gate-lift plan blob | `ce3e78b3ebcb01b9390471a02baa4d724e3864e7` (`workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md`, revision 229, SD-286 / “Owed before 2b”) |
| Manual blob | `008927f030dfa10e45789a45510c947b10ea2169` (`orchestrator/docs/ssds-8.0-architecture.md`, §24.1(2)) |
| Stakeholder decision blob | `4c4621de8c8945d866814b47259bcb4f75886245` (`qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md`, item 151, SD-286) |
| C1 addendum / recheck blobs | `375005ae0512d756fa6f5d63cce7898fa0d08939` / `8ba006ba8652e645eff7762951705518c0725d6c` (the handoff's named addendum §6(b) and recheck N1/N2) |
| [Handoff](CODEX-HANDOFF-GENESIS-SCAN.md) SHA-256 | `07ad0571e1c12342759548f83a2f80e8d2287fb63d67c74403891246a1377072` |
| Bundle | [codex-genesis-scan.bundle](codex-genesis-scan.bundle), base prerequisite `1bb65396`, verified tip `270ae5b3` |
| Bundle SHA-256 | `e37fca66df8044070163025afc2d6234465148ff775221690b835f3c2a748b3f` |

The final owner is `orchestrator/src/ssds/admission/genesis.py`. `_object_problems` checks raw UTF-8 policy text
with the existing system credential patterns, decoded TOML with the full existing detector, non-value text with
the existing token/entropy predicate without identity/digest exemptions, and canonical analyzer JSON as parsed.
`_policy_non_values` is a lexical projection over TOML already validated by `tomllib`: it masks string values and
preserves keys, headers, syntax and comments. It is not a replacement TOML parser. Both `prepare_genesis` and
`admit_genesis` call the check; admission checks the actual digest-bound objects before its first Git write.
Preparation refuses before producing proposal/object/signing files; its ordinary diagnostic report may still be
written. Problems use the required `SECRET_DETECTED in the policy object` / `... in the analyzers object` strings.

Only that production file and the new `orchestrator/tests/ssds/test_genesis_object_scan.py` changed. No existing
fixture policy needed changing. No detector, gate core, `Judgments`, derivation/cache identity, protocol source,
generated distribution/snapshot, Manual, catalogue, workplan, Stage S, model, PEM or release-state file changed.
The repository PEM stayed cold for this bounded first local repair; no project-history claim or PEM update is made.
No installation was needed. No network attempt, push, integration or real-ledger operation occurred. All ledger
writes in the tests were disposable fixtures. The high-identity pin required no private-key file; existing genesis
fixture machinery uses its usual temporary throwaway signer keys, not operational credentials.

Each row below is a requirement receipt. Test names resolve in
`tests.ssds.test_genesis_object_scan.ObjectScan`; mutant logs and their restoring runner are in
[genesis-scan-evidence](genesis-scan-evidence/).

| Requirement | Test and mutant receipt |
|---|---|
| Raw policy credential patterns, including a low-entropy credential in a comment | `test_raw_credential_in_comment_refused`; **M1-drop-raw-patterns killed**, exit 1, assertion failure. |
| Full decoded-value credential check, including N1's TOML escapes | `test_plain_credential_value_refused`, `test_escaped_credential_value_refused`; **M2-raw-instead-of-decoded killed** by the escaped-value test, exit 1, assertion failure. |
| Decoded-value entropy and whole-value identity exemption | `test_decoded_entropy_value_refused`, `test_high_identity_values_admit_unchanged`, `test_string_value_lexical_forms_keep_identity_exemption`; M2 also substitutes the wrong representation; no separate entropy-only mutant was required/run. |
| Non-value/comment entropy, with no substring identity exemption | `test_high_identity_comment_refused`, `test_quoted_keys_headers_and_comments_are_not_value_exempt`, `test_string_delimiters_do_not_hide_following_comments`; **M3-drop-non-values killed** by the high-identity comment test, exit 1, assertion failure. |
| Analyzer object checked as parsed canonical JSON | `test_analyzers_credential_refused`; **M4-skip-analyzers killed**, exit 1, assertion failure. |
| Clean high-entropy human identity in both domain owner and gate holders succeeds unchanged | `test_high_identity_values_admit_unchanged`: actual signed admission qualifies, read-back policy bytes equal the input under the independently computed digest, and product Git state is unchanged. |
| Refusal before any Git write, including changed but validly re-signed workspace objects | Every preparation refusal checks absent ledger/proposal/objects, unchanged product refs/object inventory/status, empty witness and absent high-water mark; `test_admission_rechecks_the_actual_signed_objects_before_git` repeats all four scan-leg attacks plus the plain value at admission; **M5-skip-admission-recheck killed**, exit 1, assertion failures. |
| N2 fixed high-entropy fixture and threshold | `HIGH = human:SHA256:MeONihkupu55OVk8ONkPLluI9OWLr4dGA7d3DEx4MEs`, public test-seed recipe index 0; independently reproduced in `identity-pin.log`: fingerprint entropy **4.693479289485192 bits/character**, threshold **4.5**, inline hit true, whole identity hit false. |
| Existing genesis fixtures remain conformant | Existing `test_admission_genesis` and the complete SSDS suite pass; **existing fixture changes: none**. |

The N2 recipe is SHA-256 of UTF-8 `C1-review-fixture-key-0`, used as the deterministic Ed25519 test seed, then its
OpenSSH public-key SHA-256 fingerprint. Only the public fingerprint is pinned in the tests. No key search ran.
The credential-shaped values are synthetic test data (`ghp_` plus 36 `A`s, plain and TOML-escaped), not credentials.
The eleven new test methods include seven value spellings, four key/comment placements, four delimiter cases and
five admission workspace cases. The lexer checks include basic/literal and multiline strings, escaped quotes,
Unicode escapes, line continuation, nested arrays, quoted/dotted keys and comments after quote runs.

| Executed check | Result and receipt |
|---|---|
| From clone `orchestrator/`: `PYTHONPATH=src /tmp/claude-1000/ssds-runtime-20261115/bin/python -B -m unittest -v tests.ssds.test_genesis_object_scan tests.ssds.test_admission_genesis tests.ssds.test_fitness` | **70 tests PASS**, 11.502 s, `focused.log`; includes the required fitness module. |
| Serial mutants via supplied interpreter and `genesis-scan-evidence/run_mutants.py /tmp/codex-genesis-scan <evidence-dir>` | **5/5 killed** by named real-owner tests, no test errors; `mutants.log` and M1–M5 logs. Source restored byte-for-byte before final regression. No mutants ran beside a full suite. |
| `SSDS_JOBS=3 bash <main-repo>/scratch-l9-2026-11-20/run-full-jobs.sh /tmp/codex-genesis-scan <evidence-dir>/full-ssds.log` | **One full SSDS run: 265 modules, failed 0**. The supplied runner retains module-level results, not per-case counts or skip details. It includes this new module, existing genesis and fitness. |
| From clone root: `/tmp/claude-1000/ssds-runtime-20261115/bin/python -B -m unittest discover -s tests -v` | **435 tests, OK (skipped=3)**, 86.306 s, `protocol.log`. Skips: remote 6.2, 6.3 and 6.4 public/bootstrap realization, intentionally unexecuted under the no-network instruction. |
| `git diff --check`, staged whitespace check, final `git diff --check 1bb65396..HEAD`, exact two-path scope, clean clone, bundle verification | **PASS**, `final-checks.log`; final branch `codex/genesis-scan`, worktree clean. |

For full SSDS and protocol invocations, `CI`, `SSDP_VALIDATE_PUBLIC_FALLBACK` and `SSDS_LIVE_SANDBOX` were unset
using `env -u`. Live sandbox network probes remained disabled/unexecuted. No live sandbox or remote fallback
qualification is claimed. Pre-heavy-run load observations included 2.09 before mutants, 1.35 before full SSDS and
6.74 before protocol; full SSDS used three jobs and protocol one. Three read-only process inspections, restricted
to this clone's unittest processes, confirmed progress during the approximately 67-minute full
run. No Core run was needed or executed: Core/snapshot and protocol-source/generated descendants are unaffected.
No additional package build or release acceptance is claimed.

The first focused invocation had one new-test harness error (`Chain.objects` instead of
`Chain.entries[0].objects`); the assertion was corrected to use the actual ledger read API. A redundant test was
removed and the dotted-key fixture corrected before the final focused, mutant and full runs. Production code did
not change during those corrections. The final focused run, all mutants and full suite concern the committed
production bytes. Final source SHA-256 is `0f83ac7110aa6008297a53c376b584f3f1363be1842241b9c7376c83417a1a7f`;
test SHA-256 is `b1cb13ecb615152267d1b258960bcc18a2911b635499d3ec2b447607beffe1fa`.
[SHA256SUMS](genesis-scan-evidence/SHA256SUMS) binds the retained receipts and restoring script.

**Derived results:** no derivation implementation, ruleset dispatch, analyzer set, cache version or retained clean
object bytes changed. This adds pre-retention refusals only; existing ledger reads are not re-adjudicated. No
changed derived result was observed in the regression. An exhaustive bitwise differential of all derivation
outputs was not performed, and no such claim is made. Integration with the parallel gate-core/`Judgments` repair
has not been executed; the cross-family reviewer must review this exact commit/bundle and the eventual composed
candidate. Any discovered derivation impact reopens the handoff's stop condition rather than authorizing a cache bump.

**Required answer 1 — material findings:** the known object-entry omission is repaired at the real genesis owner;
the decoded escaped credential and non-value identity cases discriminate the required legs, and the admission
recheck prevents bypass through a digest-consistent, validly signed changed workspace. No additional material
scientific finding or SD-286 authority inadequacy was found. Broader existing project challenges are not assessed
or closed by this receipt.

**Required answer 2 — realized results/gate evidence and null envelope:** yes, this work ran fixture results and
prepared engineering gate evidence. Examined: the named security contract, genesis preparation/admission,
read-back bytes for the clean high-identity case, refusal publication boundaries, five mutants, inherited SSDS
regression, root protocol regression, fitness, scope and bundle integrity. Materiality here means preventing the
specified objects entering Git on a detector hit while preserving legitimate identity values. Unexamined:
operational ledgers/credentials, production-scale or live sandbox behavior, remote fallback, policy adoption,
incident remediation, the composed parallel build, C1 display/2b acceptance and later gates. No physical dataset,
scientific model, numerical method or scientific-result interpretation was examined; no whole-project absence
claim is made. No consequential judgment relies on D1/D2 scientific authority, so no scientific tension-search
claim is made. No retention/projection schema changed: clean object bytes are preserved; hits are refused before
ledger retention; this report and its logs retain engineering evidence only.

**Required answer 3 — variants and lineage:** one production repair was implemented against the pinned baseline;
five deliberately broken executable variants were run solely as discriminators and discarded with byte-exact
restoration (**six executed production-code variants**). The baseline was inspected, not rerun as a competing candidate.
There were **two test-source versions**, initial and corrected final; the corrections are disclosed above and are
not counted as additional production trials. They were not alternative production algorithms. Selection criterion
was the handoff's conformance contract and owned expected outcomes, not a measured optimization objective. Data
were synthetic credentials, the single previously published N2 seed-index-0 identity, lexical representations and
throwaway fixture repositories; the same cases were reused for mutants/regression, with no held-out partition or
statistical generalization claim. No new identity search, scientific/model/parameter search, delegates or resumed
agent lineage occurred. The high identity reuses the prior C1 review's fixture lineage rather than constituting an
independent key sample. Earlier whole-project selection history was not reconstructed; these counts cover this
bounded repair only, with no finite upper bound or exhaustive count claimed for prior project work.
