# 7a bounded D4 test follow-up 2 — owner properties and full regression

**The requested test follow-up is complete, with qualified regression evidence.** Governing SSDP **7.2.1**.
N3 is implemented per disposition **(b)**: the `/4` production behavior stays unchanged; its two incorrect
cross-system parity oracles are replaced by owner-property tests. All 50 focused tests pass. The full SSDS suite
ran **once**: **207 modules, 4,067 cases: 4,055 pass, 10 skipped, 2 expected failures; no unexpected failures**.

**Existing limits remain open.** The two expected failures reproduce the inherited revoked-review routing issue
in `test_gate_lift_l9_review_family.py`, whose record assigns repair to Stage S under SD-237/I4. The reviewer's
separate `/3` run-identity finding **F1** remains with its real owner; this follow-up neither repairs nor
independently re-executes it. Neither a passing default regression nor this report closes those findings,
inherited project Challenges, G2, stakeholder acceptance or production qualification. No new SERIOUS CHALLENGE
or new scoped production defect was found.

## Bound candidate and delivery

- Implementer/asserter: GPT-family Codex, this session; no subagents and no independent Review claimed. As in the
  prior report, the requested exact runtime label `gpt-6.1-sol` cannot be independently attested here.
- Clone and branch: `/tmp/codex-7a-build`, `codex/7a-tests`; initially clean at
  `5b7d6543af803f6d4c3c902c2a25ae885136f0f6`.
- One new commit: **`33b4a5a57d417686e6662585d71d07cf323a93de`**,
  `Assert owner-defined 7a native tenure frame properties`.
- Only changed file in this follow-up: `orchestrator/tests/ssds/test_phase_g_7a_native_parity.py`
  (32 insertions, 30 deletions). The production semantic subject remains
  `346207417aefe3c5919f11126312fb15f67e6e0e`; the evidence-realization descendant is `33b4a5a5`.
- [codex-7a-tests.bundle](codex-7a-tests.bundle) was regenerated immediately after the commit and verified again
  after regression. Head: `33b4a5a57d417686e6662585d71d07cf323a93de`; prerequisite:
  `de7ed2e0e8070058e46ffd04331559920f3d4ad8`. SHA-256:
  `1c2d85eefb2768817d45ae19058f55ab63a371aa0cabb807a17a431be03b8bd4`.
- The clone is clean. No push, network operation, real-ledger operation, production or revision-11 file edit,
  Manual/catalogue/workplan/model/PEM/release-state edit, or generated-resource change was made. Main-repository
  writes are confined to this authorized scratch folder. Project PEM remained cold for this bounded local
  evidence-instrument correction; global agent memory supplied orientation only, with substantive bindings
  re-established from the current handoff and pinned owners.

[source-bindings.json](tests-followup-2/source-bindings.json) binds the handoffs, disposition, protocol, detailing,
Manual, catalogue and production owners. Their hashes match the prior follow-up bindings. Manual blob:
`38f75696a94a3eb8565fccb3f09f2eba6bbc09c9`; catalogue blob:
`90bf3eae031966bc7f2324082428ef33c381fd46`; detailing blob:
`4f9311630f2839f0a07b8ae8f8bf4e6650194e70` at `de7ed2e0` (revision 202).
The release-state owner confirms accepted-current SSDP 7.2.1; branch position was not used as version authority.

## Rewritten tests and their owners

`NativeParity` now exercises only signed `/4` fixtures, with no cutover record. It retains the real
Admission/Publisher integration, qualified prospective acceptance, source basis, preflight proof, single-tenure
binding and pre-witness `ENACTMENT_MISSING` checks. No production owner is mocked or replaced.

| Test | Owner-derived discriminator |
|---|---|
| `test_promotion_frame_run_and_acceptance_survive_integration` | Catalogue §10.2/SD-25: frame `rid(p)` is `(p, enactment:X)`, equals the run named by the admitted prospective acceptance, and equals admitted `rid(p)` after real integration. The acceptance is then `in_run`. Manual §7.5, catalogue §7.4–§7.6 and 7a-R5: frame `ACC(p) == [j]`, equal to admitted ACC; the ACCEPT obligation is no longer open. |
| `test_restoration_frame_uses_fresh_run_and_acceptance` | The same run/ACC properties after promotion → demotion → restoration of the identical triple. Catalogue §19.4 and §7.6 condition 4: former acceptance excluded in both frame and admitted ACC, cannot bind the new tenure; the fresh acceptance binds and the new tenure is later. |

Both test docstrings and the module docstring now name these owners. `/3` values are absent from the oracle;
the earlier divergence observations remain discoverable in
[the disposition and its F1](disposition-n3-5b7d6543.md) and `review-n3/`. Removing the parity comparison follows
that disposition and independently loaded owner text; it does not bless behavior merely because it exists.

**D4 reading recorded here for the 7a build closeout and subsequent L10 disclosure:**

| Scope | Reading and owners |
|---|---|
| `/4` | Frame run and prospective ACC use the `(subject, enactment)` prospective tenure for **every** tenure start: promotion, restoration and cutover. Owners: catalogue §10.2 and §7.4–§7.6, Manual §7.5, 7a-R5. `/1`–`/3` keep their built values; F1 remains separately routed. |

This records the R1-table omission identified by the reviewer without editing the protected detailing or other
owners. Propagation into their later closeout/L10 artifacts remains with those owners.

**N7:** no optional strengthening was made. The existing adoption control remains unchanged: it constrains the
real constructor's `enactment=None` behavior and prevents borrowing a pending cutover there. It does not qualify
an adoption Admission/integration or prove a stronger contamination property. The admitted blocking-challenge
freeze test remains unchanged and passed in both regression runs. N1/N2 tests and prior N4–N6 disclosures are
unchanged; their detailed owner analysis and mutation receipts remain in [CODEX-7A-TESTS.md](CODEX-7A-TESTS.md).
No new mutant runs were required or launched in this continuation.

## Executed evidence and qualifications

Runtime: `/tmp/claude-1000/ssds-runtime-20261115/bin/python` (**Python 3.13.13**), `-B`, from the clone's
`orchestrator/`, `PYTHONPATH=src`. Load was read before heavy runs; the full-suite module launch loads ranged
from **6.56 to 10.26**. At most two module processes ran; the runner reduces new launches to one above 24.
No separate mutant run accompanied the full suite.

| Check | Result | Receipt |
|---|---|---|
| Focused schema, activation, admission, frames, native-parity modules | **50 pass**, 163.888 s | [focused.log](tests-followup-2/focused.log) |
| Full SSDS suite, one pass over every `tests/ssds/test_*.py` module | **207/207 modules**, 4,067 cases; **4,055 pass, 10 skip, 2 expected failures**, no unexpected failure; 3,135.152 s | [summary](tests-followup-2/full-suite/summary.json), [progress](tests-followup-2/full-suite-progress.log), [per-module receipts](tests-followup-2/full-suite/results.jsonl) |
| Receipt reconciliation | Exact module inventory, no duplicates/zero-test modules, one tally per log, all return codes zero, every log hash verified | [receipt-audit.json](tests-followup-2/full-suite/receipt-audit.json) |
| Whitespace checks | `git diff --check 5b7d6543 HEAD` and `git diff --check de7ed2e0 HEAD` pass | [delivery.json](tests-followup-2/delivery.json) |
| Protected paths, final clean tree, bundle verification | Pass; only the named test module changed in this follow-up | [delivery.json](tests-followup-2/delivery.json) |

The full run used [run-full.py](tests-followup-2/run-full.py), an evidence-only logging equivalent of the handoff's
`run-full-jobs.sh`: identical module discovery and pinned per-module unittest commands, adding `-v`, retaining
stdout/stderr and test tallies instead of discarding them, and applying the load-aware launch cap. The
[manifest](tests-followup-2/full-suite/manifest.json) binds committed `33b4a5a5` with an empty worktree diff.
This instrumentation change is the only execution-method deviation; no test selection, expectation, skip or
expected-failure marker was changed during or after these runs.

The inherited qualifications are **not passes**:

- **Two expected failures:** `RevokedAlone.test_a_route_remains` and
  `RevokedBesideStale.test_a_route_remains` in `test_gate_lift_l9_review_family`. Both still exhibit the recorded
  stranded revoked-review family. The unchanged module records Stage S/SD-237/I4 as the repair route. Its premise
  tests pass. No repair or new disposition is made here.
- **Six slow-check skips:** two in `test_phase_e_review`, four in `test_step5_review`, gated by `SSDS_SLOW=1`
  (E15's exhaustive lifecycle check).
- **Four live-sandbox skips:** two in `test_phase_f_step9f_ii_ii_live`, one each in
  `test_phase_f_step9f_ii_iii` and `test_phase_f_step9g_iii`, gated by `SSDS_LIVE_SANDBOX=1` and user namespaces
  (F113/F118).

Exact case receipts and skip reasons are retained in the receipt audit and raw logs. These opt-in checks were
not executed; no slow-exhaustive or live-sandbox qualification is claimed. The requested default full-suite run
is fulfilled with these explicit limits. Protocol, model, package and Core suites were not rerun by this narrower
test-only handoff; no protocol source/generated descendant changed. Slice 4, T9's D1/D2 counting, 7b's integration,
folding and rollback, real shadow history and production concurrency/performance remain outside this follow-up.

## Three required answers

1. **Material findings:** no new scoped production defect, scientific finding or SERIOUS CHALLENGE. N3's old
   parity oracle was wrong; the owner-property replacement passes through real integration. The inherited
   revoked-review expected failures remain observed and open, and the reviewer's F1 remains separately routed.
   Materiality basis: authorized membership/mode boundaries, run identity across integration, witness selection,
   single-tenure binding and review-route liveness. The optional N7 control remains deliberately limited as above.
2. **Realized results / gate evidence and null envelope:** engineering test evidence for later technical review
   only; no scientific results or human scientific gate evidence. Examined: the pinned governing owners and
   disposition, the changed test and its signed trajectories, all 50 focused results, all 207 module receipts and
   their qualifications, protected-path/whitespace checks and the bundle. Materially unexamined: skipped slow/live
   checks; independent Review; exhaustive semantic review of every existing test oracle; F1's D1/D2 consequence
   and `/1`–`/2` executions; slice 4/7b and production behavior listed above. No accepted scientific D1/D2 authority
   is used for a scientific judgment, and no scientific tension search is claimed.
3. **Variants, data and lineage:** zero scientific analysis/pipeline/preprocessing/model/parameter variants.
   Locally: **one unchanged production candidate**, **one rewritten N3 test-source state**, **two trajectory
   kinds** (promotion; promotion → demotion → restoration), with three tenure-start executions per N3-module
   run. The focused and full runs repeat these same tests; repetitions are not independent variants. Zero new
   production alternatives, mutants or no-op copies. Selection was fixed by the supplied disposition and owners
   before the first execution; no test-source adjustment followed observed results. Data are fresh deterministic
   synthetic signed fixtures, with no scientific dataset, training or held-out selection/reuse. Lineage:
   `de7ed2e0` → prior 7a build `34620741` → test follow-up `5b7d6543` → this `33b4a5a5`, plus the supplied
   cross-family reviews. Prior mutation/probe exploration is recorded in its own reports, not added to these
   local counts. Earlier whole-project exploration remains unknown; this is no exhaustive-search or independent
   empirical-corroboration claim. Nothing was delegated.

No product retention/projection change. The deliverable retains committed tests, the updated bundle, raw
per-module logs, source bindings, the qualification inventory and this agent-authored report. Prior reports and
failure receipts remain intact. Technical review, stakeholder acceptance and production qualification retain
their separate owners.
