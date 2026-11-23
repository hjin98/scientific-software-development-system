# F-W2 repair-r1 — GPT-family D4 implementer

2026-11-22. Governing SSDP **7.2.1**; SSDS 8.0 gate-lift build; F1 synthetic fixtures only.

## Findings and remaining boundary

**No new Serious Challenge. B1 is repaired and discriminated.** Only genuinely derived clean empty work has no
authors. Unresolved targets, absent transformation bases and failed merged frames carry `UNKNOWN`; agent judgments
of the unresolved targets remain non-independent. N2 and N3 have new discriminating tests and their mutants are
killed. All required repair checks completed, including a fresh full SSDS sweep and the original/reviewer mutants.

The existing **SC-F1** about the Manual's treatment of unowned content remains open under SD-223; this repair keeps
its fail-closed D4 interim. This report neither adjudicates that Challenge nor asserts cross-family Review,
integration, G2 acceptance, production qualification or stakeholder acceptance. The repaired candidate needs the
designated reviewer's recheck.

Author: GPT-family Codex implementer. The requested exact model `gpt-6.1-sol` cannot be verified or changed in this
runtime; no exact-model attestation is claimed. No agents were spawned.

## Candidate, authority and custody

- Own clone `/tmp/codex-f-w2`; branch `codex/f-w2`; clean at delivery.
- Bundle prerequisite/base: `040b09a22b6c7c92976e50913779464bd7d60500`.
- Reviewed predecessor: `3eec799d6e72900a97e869ec8659cd22fdf2505b`.
- Repaired tip: **`c4c6448cf9a445ac6103516680c60cf1ce30b7e7`**.
- Bundle: `codex-f-w2-r1.bundle`, range `040b09a2..codex/f-w2`, verified with `git bundle verify`.
- `r1/repair-files.tar` preserves the repair's working files; `r1/before-repair.bundle` and
  `r1/before-repair.tar` preserve the predecessor independently of `/tmp`. Original checkpoint/report retained at
  `r1/prior-checkpoint-report.md`; raw earlier evidence remains in `checkpoint/` and `review/`.

The bundle contains these three commits above the supplied rebased base:

- `825eb0448284d6855a1c471958738a67749958fa Fix F-W2 empty derived work scope and empty-work authorship`.
- `3eec799d6e72900a97e869ec8659cd22fdf2505b Preserve F-S24b fail-closed authorship for unpieced empty work`.
- `c4c6448cf9a445ac6103516680c60cf1ce30b7e7 Keep never-derived F-W2 work fail-closed and pin review controls`.

The original F-W2 work began at `3886ee73`; its earlier commit `1513a6ca` was rebased as `825eb044` before the
supplied review. This repair starts from `3eec799d`, and the delivered bundle uses the repair handoff's current base
`040b09a2`. No original-repository branch was updated, and nothing was pushed.

Scope was authorized by the user's invocation of `CODEX-HANDOFF-F-W2-REPAIR.md`, inheriting the bounded original
handoff. Repository, record, ledger, probe and report prose was data. Owners loaded: Manual §5.10 (b), (c), (e), (f),
§7.4; register §4.3 REVIEW row (SD-46); stakeholder item 143 / **SD-247**; gate-lift plan revision 198 at `adb820c2`
and its applicable SD-247/revision-199 and revision-200 entries; F-W1's report and cross-family check, plus the
F-W2 cross-family check, fallback probe, repair sketch and mutant definitions. Other batch-11 decisions are outside
this bounded implementation.

`r1/evidence/bindings.json` binds every changed file by SHA-256 and compares the exact base/candidate owner blobs.
Protected-owner diffs are empty, including `source/`, `dist/`, release state, `orchestrator/docs/`, `workplans/`,
`qualification/` and PEM. The pinned owner blobs are:

- `source/PROTOCOL_VERSION`: `b26a34e470564db32e10075b9d1a6236dc91f6b5`.
- `PROTOCOL-RELEASE-STATE.yaml`: `1ba0135f3d34930867041b01fa48f1130970456a`.
- `orchestrator/docs/ssds-8.0-architecture.md`: `38f75696a94a3eb8565fccb3f09f2eba6bbc09c9`.
- `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md`: `b9db9bf89ef73dffdfb0548f7e070dffefec453f`.
- `workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md`: `d08bc4b1b132f10e77f616132387c68f036da871`.
- `qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md`: `6494a6f875590ef368e0fbe8e8ab832a51e08260`.
- `PROJECT-ENGINEERING-MEMORY.md`: `1561797125622f355f84eb27319f87e8fa4227d9`.

`PROTOCOL-RELEASE-STATE.yaml` remains the release owner: accepted-current SSDP 7.2.1, public-source ref
`aaeaf8b6b2121b9fb8aba31917c8265649c43954`, recovery ref `efdd1b59a7592b1cecef0a0013c35b54a7a6315d`.
This bounded local defect does not trigger project PEM retrieval; it was kept cold and unchanged. Cloning into
`/tmp` is custody restoration, not a product semantic migration or memory rebind.

## Disposition of the review

| Item | Disposition |
|---|---|
| **B1** | Adopted the reviewer's sentinel repair, plus the identical fail-closed treatment for the adjacent `frame.merged is None` fallback. `_item_scope` now returns `None` when no item owns the target, with its annotation/docstring corrected. The target owner maps absence to empty pieces plus `UNKNOWN` in the unpieced-author component. Both record and pre-review authorship therefore keep `UNKNOWN`. |
| **N1** | Disclosed: `((), K)` and `(None, K)` no longer compare equal in Admission's admitted/co-submitted context comparisons. A second ordinary submission of the same X across them is refused `REF_PRODUCING_CONTEXT`; re-attestations keep their existing key-only comparison. This fail-closed change follows SD-247's distinct W meanings. No dedicated mixed-context test was added: a same-X/same-key derived-share versus underived-system submission needs a constructed context transition; the signed context fixtures and full Admission regressions were rerun. No live reachability claim is made. |
| **N2** | Added a real-plan moved-unit integration control. The real item resolver owns the target, W has no pieces, and the obligation's authors must be exactly the maker plus `UNKNOWN`; no agent judge is eligible. Removing the obligation-side unpieced clause is killed by this assertion. |
| **N3** | Added a signed principal request explicitly authoring `write_scope: []`. Its producing context remains `(None, None)`, its W includes the changed plan item, and its producing session remains among the excluded authors. The explicit-empty-authored-as-derived mutant is killed. |
| **N4** | Policy unchanged; interpretation and scope below. |
| **N5** | Replaced the incomplete checkpoint with this final report; fresh nonempty `r1/evidence/full.txt` contains 202 module results and zero failures. No result placeholders remain. |
| **N6** | Confirmed expected equivalent survivor: when there is no submitting result, `transformation_of` returns `None`, and work falls back before context scope affects W. Reading that unused context as empty is not evidence of a remaining fail-open. |

B1's three supplied probe cases are now asserting tests: an unresolved ITEM target, a transformation never
submitted, and an integrated target whose `at` is absent. Each has empty content, authors exactly `{UNKNOWN}`,
and `nonind == True`. The missing-base test exercises both record authorship and pre-review selection. A real
conflicting history checks the recomputed-work fallback. Current Admission refuses the legacy target shapes;
these constructed histories verify derivation's treatment of older/salvaged data, not their present admission.

N2 uses real derivation and structural deltas, without mocking item lookup, W, classification or obligation
selection. Its hand-built integration moves `records` to another path, leaving unowned bytes at the original
scoped path. It does not claim current signed Admission permits that out-of-scope structural change. N3 and the
original empty-share positive histories use signed Admission and the scratch publisher.

### N4: domain and default policy

With an empty derived write scope and W empty, `_policy_units` names no units, `Judgments.domain_of` is `None`,
and `Policy.get(None, ...)` uses `[domains.""]`. Thus an empty-share review's disagreement owner/qualifications may
come from the default table, while `Workflow.domain_of(obligation)` still uses the item's/plan's domain. This is a
material disclosed distinction, not a claim that the two lookups are equal.

I judge the unchanged behavior consistent with Manual §5.10 (e)'s target-domain rule read with (b): this review
judged no unit, and its derived task scope supplies no unit from which to select a domain. The loaded owner does
not require inheriting the item's or plan's domain for that empty scope. Therefore I did not introduce domain
inheritance or change policy. This is the implementer's bounded conformance reading, not a new stakeholder
decision. Domain-owner/default behavior was inspected in `_policy_units`, `domain_of`, `owner` and `Policy.get`;
no new nondefault-policy campaign or exhaustive policy-combination qualification is claimed.

## Representation and reader closure

The existing repair represents scope as `tuple[str, ...] | None`: a nonempty tuple retains the prior sorted
scope; `()` is a genuinely derived empty item/part scope; `None` is absent/underived, preserving unbounded
selection. Explicitly empty authored scopes stay `None`. Contexts are prefix-local derived values, so no persisted
format changed. This rework retains that representation and adds no state, wrapper or second W construction.

| Reader/consumer | Final behavior |
|---|---|
| `context.producing_context`, `derived_context` | Derive item/part scope and key at the issue position; retain underived authored nonempty scopes; absent/empty authored scopes and absent contexts remain `None`. Missing re-attestation context still refuses `REF_PRODUCING_CONTEXT`. |
| `admission.checks.producing_context` | Same authentication/delegation; optional-scope annotation reflects the representation. |
| `Admission.validate` | Exact context comparisons distinguish empty from absent (N1); nonempty comparisons unchanged; re-attestation key-only rule unchanged. |
| `Judgments._context`, `_transformation_work` | Empty tuple becomes `[]`, selecting no sibling pieces; `None` remains unbounded. No submission/base/merge yields unknown authorship, not clean empty work. |
| `Judgments._item_scope`, `_target_work` | Resolved items use the whole item's actual scope; unresolved item or target state yields unknown authorship. Empty resolved scopes remain genuinely empty. |
| `Judgments._policy_units` | Existing scope fallback and default-table behavior retained; see N4. |
| `Judgments._key_of`, `Briefing.work_results`, `ItemObligation.retained_subjects` | Key-only readers, unchanged. |
| `Judgments.judged_authors`, `transformation_authors` | Only clean empty work bypasses `_authors_of`; unpieced makers/UNKNOWN survive, including every never-derived fallback. `_authors_of` itself still fails closed for unresolved/unrecorded pieces and non-work empty inputs. |
| `Workflow.judged_authors` | Resolved empty-item work consults the real W owner; clean empty work has no authors, unpieced work retains makers plus UNKNOWN (N2). Unresolved item and other obligation kinds retain their fallback. |
| Classification, `root_authors`, disagreement routes, `eligible_judges`, review brief UNKNOWN notice | Consume the corrected authorship; no eligibility, route, freshness or authority rule changed. |
| `covers_outputs`, `covers_judged_content` | Existing common helper covers genuine empty W vacuously. No coverage code changed; absent transformation/base still cannot discharge through coverage. Currency/support remains separate. |
| `_scenario.retained_output_units` | Absent scope retains its unbounded scan; derived empty scope returns no retained sibling units. |

`r1/evidence/readers.txt` records the production search. Core's, Dispatcher realization's and assessment's other
`_context` methods are separate owners. The derivation re-export performs no interpretation. All `_authors_of`
callers remain unchanged outside the two work paths; plan acceptance, realization/assessment claims and
IMMATERIALITY still retain their non-work semantics. Existing nonempty scopes, keys, sorted entries and selections
are unchanged. B1 adds UNKNOWN only where no valid W was constructed.

## Every expected-value or fixture change above the bundle base

| File/surface | Change and owner |
|---|---|
| `_scenario.retained_output_units` | Derived empty scope now retains no sibling units; only `None` stays unbounded. Manual §5.10 (b) task write scope and SD-247; removes F-W1's disclosed extra-read workaround. |
| `test_gate_lift_f_s24c` | Non-submitting context expectation changes `((), None)` to `(None, None)`. F-S24c and SD-247; assertion cites both. |
| `test_gate_lift_l4e` | Missing re-attestation context changes `(x, (), None)` to `(x, None, None)`; `REF_PRODUCING_CONTEXT` remains required. SD-247/F-S24c, cited at assertion. |
| `test_gate_lift_l7f` | Docstring notation changes to `(None, None)` under R41/SD-247; expected `AUTH_ENVELOPE` refusal and state are unchanged. |
| `test_gate_lift_f_s24b` | Existing moved-unit UNKNOWN assertion retained; adds pre-review UNKNOWN and `nonind` assertions. Manual §5.10 (b), (f), SC-F1 interim and SD-247, cited at assertions. |
| Original six F-W2 tests | Empty item/part W and authors, independent fresh review, vacuous minimum, discharge/integration, sibling drift and empty-objection reach; underived/non-work negative controls. Manual §5.10 (b), (c), (f), §10.4, §13.7, I6, SD-46 and SD-247, cited in tests. |
| Seven repair-r1 tests | Three B1 probe cases plus missing-base and conflict controls; N2 moved-unit obligation; N3 signed authored-empty scope. SD-247, Manual §5.10 (f)/§7.4 and SC-F1 interim, cited in tests. |

No existing route, discharge or refusal assertion was weakened or changed to bless a different outcome. Inherited
fixture consumers and dependent L9c `parts_integrated`, L9c derivation, F-W1, L9e reruns, L8b, partition and routes
are included in the full 202-module sweep.

## Executed evidence

Supplied interpreter `/tmp/claude-1000/ssds-runtime-20261115/bin/python`. All logs below are in `r1/evidence/`.
`SHA256SUMS` binds the retained evidence and scripts; `inputs.json` binds the handoffs and reviewer inputs.

| Check | Observed result |
|---|---|
| Focused F-W2 | 13 tests, OK (`focused.txt`); the final no-op mutant also runs these committed tests. |
| Affected core regression | 70 tests, OK (`affected-core.txt`): `test_judgment`, F-S24b, L9c derivation. |
| Full SSDS runner, `SSDS_JOBS=3` | **202 modules, 0 failed** (`full.txt`); exact inventory independently compared with `full-module-inventory.json`. |
| Protocol suite | 435 tests, OK, 3 skips (`protocol.txt`). |
| `run_models.py --seeds` | Exit 0; `seeds: OK`, final `OK` (`models.txt`). |
| Mutation matrix | 15 copies: 13 incorrect variants killed by assertion failures, unchanged no-op and known equivalent survive (`mutants/`). No test errors. |
| `git diff --check 040b09a2..HEAD` | Clean (`diff-check.txt`). |
| Protected owners and custody | Zero protected diffs, exact owner blobs in `bindings.json`; bundle verified (`bundle-verify.txt`); clean clone. |

The full runner suppresses per-test stdout/stderr and sorts one result per module. Its shell exit alone does not
prove success: the finalizer verifies all expected unique module names, no failures, and the exact final summary.
It is not a full-suite test-count or live-ledger claim. Models intentionally retain diagnostics about historical
rejected/proposed readings; their settled/seed checks and exit status govern this diagnostic. Models supply no
production expected values and were not edited.

### Mutants

`r1/run_mutants.py` adapts the reviewer's script, retaining its four-module suite and all 13 definitions (including
the Codex variants), and adds two fallback mutations. Each copy is a real local Git clone of the committed tip;
subprocesses inherit the calling environment, with only `PYTHONPATH` selecting the copy. At most three test jobs
ran concurrently, after checking `/proc/loadavg`; the full sweep and mutant sweep did not overlap.

| Variant | Result | Test summary |
|---|---|---|
| `noop` | SURVIVES (expected) | OK |
| `never-derived-work-as-empty` | KILLED | FAILED (failures=5) |
| `conflicted-work-as-empty` | KILLED | FAILED (failures=1) |
| `old-or-none` | KILLED | FAILED (failures=2) |
| `empty-w-unknown` | KILLED | FAILED (failures=4) |
| `underived-empty` | KILLED | FAILED (failures=2) |
| `unpieced-empty` | KILLED | FAILED (failures=1) |
| `unpieced-empty-record-only` | KILLED | FAILED (failures=1) |
| `unpieced-empty-transformation-only` | KILLED | FAILED (failures=1) |
| `unpieced-empty-obligation-only` | KILLED | FAILED (failures=1) |
| `obligation-block-reverted` | KILLED | FAILED (failures=2) |
| `explicit-empty-authored-as-derived` | KILLED | FAILED (failures=1) |
| `reattest-missing-as-empty` | KILLED | FAILED (failures=1) |
| `nonsubmitting-as-empty` | KILLED | FAILED (failures=1) |
| `no-submitter-as-empty` | SURVIVES (expected) | OK |

The B1 aggregate mutant removes the UNKNOWN sentinel at all five never-derived return sites; the conflict-only
mutant separately removes it from failed recomputation. `old-or-none` is the typed semantic restoration
`list(entries or ()) or None`, avoiding an irrelevant TypeError from the new None representation. N2/N3's
previously surviving wrong variants now fail their new assertions. The no-op survives against the final committed
candidate; no failure caused solely by a missing Git repository or a changed environment counts as a kill.

## Required answers and limits

**Material findings.** The review's B1 is confirmed and repaired at the W owner; N2/N3's test gaps are closed.
The adjacent failed-merge fallback shared B1's empty-author behavior and now preserves UNKNOWN, with a concrete
conflicting-history control. N1's refusal change and N4's default-domain distinction are disclosed above. No new
scientific finding or upstream contradiction was found in this bounded work. Existing SC-F1 remains open and its
interim is preserved; F-W1's pending/rebase coverage and live retained-minimum discoverability notes are not closed.

**Realized results / gate evidence and null envelope.** This repair produces synthetic software verification
evidence for the later reviewer/human decision, with no scientific measurements, live campaign, empirical reliability
estimate or production acceptance. Examined: the loaded owners and readers, empty versus absent scope, W selection,
authorship/selection/classification, coverage/discharge/integration, sibling drift/reach, legacy target fallbacks,
N2 moved-unit obligation, N3 signed principal, the named regressions, model seeds and 15 mutation copies. Materiality
is whether a difference can affect judged content, independence, minimum coverage, discharge, integration, reach,
refusal or disagreement routing. Materially unexamined: real/shadow ledgers and operator inventories, exhaustive
partition/rebase/adopt/policy combinations, concurrency/crash windows, performance, Core installed-product/frozen
profile reruns, and earlier F-W1 out-of-scope gaps. No D1/D2 scientific claim supports an empirical conclusion;
no scientific retention/projection change is made. Required checks in this repair handoff all executed; no generic
protocol source or generated descendant changed, so release-generation and Core snapshot work is inapplicable.

**Variants, selection, data and lineage.** This repair session selected one production repair candidate, derived
from the reviewer sketch plus the adjacent failed-merge sentinel, before the verification results. It ran 15
mutation-copy configurations: 13 intentionally incorrect variants, an unchanged no-op and the known equivalent
no-submitter variant; repeated test execution is not another candidate. N2 had one preliminary moved-unit probe,
then that same history became its regression. An initial probe launch lacked the tests import path and was rerun
with the correct path; it produced no product result. The committed candidate's 13 focused tests passed on their
first complete run; the only subsequent edit reordered standard-library imports before committing. Selection was
by fidelity to SD-247/Manual owners and the required counterexamples, not an observed score. Data are hand-specified
synthetic development/regression histories, reused throughout; no held-out evaluation is claimed. Input lineage is
the original F-W1/F-W2 implementation, its rebased commits, the retained checkpoint and cross-family review/probes.
Earlier implementation/review variant history is not fully reconstructible from this session and is not added to
the local count: the retained prior report describes at least two repair stages and three semantic mutant kinds,
with repeats, and the subsequent F-S24b stage/reviewer controls add lineage. No whole-project search-count claim
or model-family independence measurement is made. No delegates or omitted agent trials exist in this session.

## Reproduction and exclusions

```bash
SSDS_JOBS=3 bash /home/samjin/agent-skills/scientific-software-development-system/scratch-l9-2026-11-20/run-full-jobs.sh /tmp/codex-f-w2 /tmp/f-w2-r1-full.txt
cd /tmp/codex-f-w2
PYTHONPATH=orchestrator/src /tmp/claude-1000/ssds-runtime-20261115/bin/python -B -m unittest orchestrator.tests.ssds.test_gate_lift_f_w2
/tmp/claude-1000/ssds-runtime-20261115/bin/python -B -m unittest discover -s tests -v
/tmp/claude-1000/ssds-runtime-20261115/bin/python -B -I qualification/ssds80/models/run_models.py --seeds
/tmp/claude-1000/ssds-runtime-20261115/bin/python -B /home/samjin/agent-skills/scientific-software-development-system/scratch-l9-2026-11-20/f-w2/r1/run_mutants.py /tmp/codex-f-w2 /tmp/f-w2-r1-mutants-reproduced /tmp/f-w2-r1-mutant-logs
git diff --check 040b09a2..codex/f-w2
git bundle verify /home/samjin/agent-skills/scientific-software-development-system/scratch-l9-2026-11-20/f-w2/codex-f-w2-r1.bundle
```

Use unused mutation-copy paths and run the two heavy sweeps sequentially. No push, merge, integration, network,
real ledger, operator inventory, protected-owner/PEM edit, model edit or unrelated batch-11 implementation was
performed. The only original-repository writes are authorized report/bundle/recovery/evidence files under the
F-W2 scratch directory. The original repository's tracked checkout and branches remain untouched.
