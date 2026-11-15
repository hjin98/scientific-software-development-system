PASS

# Bounded independent GPT-family re-review: L8l 326305b3

**Candidate:** `326305b3a04a7e67a2dfa997e58c63e3d2441062`, local branch `claude/l8l-sd206-rebuild`. **Reviewed delta:** `dab2246c1fb57a30d8a933b4c8e84abcbb3bb860..326305b3a04a7e67a2dfa997e58c63e3d2441062`, exactly one commit. **Governing protocol:** SSDP 7.2.1. **Reviewer/asserter:** Codex, GPT family, independently engaged by the stakeholder; 2026-11-15. No subagents were launched.

The four claimed repairs hold in the examined code and executable trajectories. The previous B1–B3 probes pass, the edited-take discriminator passes, and no new blocker was found. This PASS covers this repair delta and its affected consumers. It is not acceptance of all L8l, G2 exit, deployment authorization, or production qualification. I made no product repair, commit, push, release-state change or memory update.

## SERIOUS CHALLENGE and blockers

**The previously recorded brief-to-admission question remains open.** SD-206(b)/(c) refers to what the reviewer judged and an informed revalidation; the implementation anchors the context at the prefix immediately before admission. A change after the brief was issued can therefore count as judged. The stakeholder's handoff explicitly excludes that known window as a blocker unless this review finds an additional unsafe consequence. I found none beyond the already disclosed window. The existing movement-between-issue-and-admission control passes in the full regression; that verifies implementation behavior, not resolution of the stakeholder question. Its owner remains the stakeholder's SD-206 decision, with the current implementation and draft visibly retaining the question.

**No additional SERIOUS CHALLENGE and no blocking finding.** In particular, a revoked bound losing a review even when content has not moved conforms to SD-207's explicit non-pending-loss rule; it is not a reason to restore the old unchanged-tree shortcut.

## Repair findings and adversarial checks

All locations below refer to the pinned candidate. New probe source is retained at `/tmp/codex-l8l-rereview/orchestrator/tests/ssds/test_codex_l8l_rereview.py`; the prior probe was copied unchanged from the handoff's path.

| Repair | Finding and evidence |
|---|---|
| **B1: first judgment declaring a rebase** | `offer_basis.py:269–276` takes the matching transformation object from the caller's resolved frame, falling back to the ordinary state resolver only for another identity. `_bases` at lines 157–167 keys the result by prefix, original identity, judged identity/base/candidate/rebase and anchor. The previous signed first-declaration probe and the committed replay control pass. Reverting just this resolution again refuses the judgment with `STALE_BASIS`. |
| **B2: unchanged bounded context** | `OfferBasis.holds`, lines 46–56, now uses unchanged-tree equality only for an unbounded context; a bounded one still checks its selected certificates. The unchanged BLOCKED probe rejects integration with `OBLIGATION_PREDICATE_UNMET`, while keeping X pending. PROVISIONAL and moved-outside-bound controls pass. A new signed probe upholds the challenge with the required non-authorship attestation: the bound becomes REVOKED without changing the Git head, the review is lost, the principal's pending X ends, and integration is rejected. This matches SD-207 and Manual §§10.3/10.4. |
| **B3: completeness in the judged frame** | `_judged_support`, lines 117–130, and `_compute`, lines 182–194 and 224–235, use the judged frame's support at the anchor, or admitted support if X was already integrated there. The previous head-T/frame-F premise now produces an unbounded context. The reverse signed probe also passes: an earlier acceptance of `records` is F at the head after an intervening edit, but T in the carrier frame restoring that revision; a completeness certificate depending on it bounds the frame context. Reverting to head support fails the committed discriminator. |
| **B-R1: edited carried paths** | Lines 201–216 seed every offer-changed path also changed by the submitting carrier, with the carrier's actual entry; edited and untaken paths are separate. The committed edited-take test verifies disclosure and subsequent context loss. The new signed item-carrier deletion probe changes a path the offer edited into a deletion: `outputs == {'records.md': None}`, the brief names it as edited, not untaken, and the context widens. Removing edited paths from the seed fails the disclosure assertion. |

### Frame identity, integration and replay

I inspected the existing identity owners, rather than treating arbitrary constructed `Transformation` objects as admissible inputs: `frames.transformation_of`, `integration_target`, `integration_frame_at`, `frame_at`, `Currency.locate`, and Admission's `_rebase_frames` / `_rebase_frame_code` (`engine.py:1677–1735`). A submitted transformation is fixed by its result; a declared rebase is checked against the hash of its base/candidate/adoptions and the exact production integration merge. Thus a different validated transformation cannot simply reuse a matching ID with different content or adoptions. The `_bases` key omits `adopts` as a separate component, but the validated identity binds them. I found no admissible same-ID substitution, short of violating those existing identity assumptions.

The new integration probe constructs the actual Y after movement outside a bounded context and asserts `Y.id != X.id`. Reading the old X judgment in Y's integration support preserves its original judged tree; it does not substitute Y's later tree. Its offer currency remains T, real Admission accepts the integration, and a cold derivation preserves both currency and the original context anchor. The new matching-frame shortcut therefore does not retarget that old judgment to an undeclared Y. The first-declared-rebase control separately exercises the matching-ID case where the held prefix cannot yet resolve the new declaration.

These are discriminating traces and source-level identity reasoning, not a universal admission/replay equivalence proof. Existing frame-after-integration, movement-before-admission, item REVALIDATE, and post-integration live-context tests also pass in the full suite.

### Recursion and cost

The historical support reads at `anchor = judgment_position - 1`. When it evaluates an earlier judgment, that judgment's anchor is strictly smaller. `_judged_support` retains the frame alongside its identity-keyed support, so Python object-ID reuse cannot alias a live cached support. `frame_at` reuses equivalent frames within a History; the support cache is not a cross-history validity cache. The decreasing prefix excludes semantic recursion cycles in this construction, but does not establish a safe maximum Python stack depth or a resource bound.

The unchanged prior signed chain passed all 12 cold prefixes, with T throughout; its last cold read took approximately 1.75 seconds. A new chain keeps X unintegrated, adds 16 successive frame acceptances, and uses a bounding certificate with a record premise current in that frame. Every prefix remained T with that certificate selected. Cold-read samples at lengths 1, 8 and 16 were approximately 0.17, 1.03 and 2.92 seconds. These are single diagnostic observations, partly concurrent with regression, not a performance comparison, asymptotic estimate or production SLA. Deep-stack/RSS qualification remains unperformed; `RecursionError` still propagates rather than silently becoming unresolved context.

### Brief honesty, widening and residual uncertainty

The edited-path field at `offer_basis.py:341` supplies the information deliberately excluded from `moved_since_offer_base`: the latter compares the base plus the carrier's actual outputs with the judged context. An edited output therefore need not appear twice. Untouched offer paths remain untaken; carrier deletions of offer-edited paths are edited and seed from the base region. Genuine offered deletions carried exactly compare as equal `None` entries and are not marked edited. That last exact-deletion classification is source reasoning plus the existing real-view deletion test, not a new signed deletion-offer integration.

Path intersection is conservative: even a carrier's substantially different replacement of an offer-changed path widens when the offer is named. SD-206 addresses uncertainty about the unobserved author's dependencies, and the carrier's explicit naming plus changed-path overlap supplies no defensible basis for inferring independence from final-byte inequality. I found no material over-widening contradiction under that rule. Different offers retain separate contexts; the existing partial/no-take and disagreement tests pass.

**Retained non-blocking uncertainty:** `OfferBasis.lost` at line 67 still treats a certificate as pending when its status is BLOCKED/PROVISIONAL, even if an independent loss cause also exists. This is the prior report's reasoned-only combined-cause limitation, not a new repair claim. I did not isolate that combined case, and do not claim it repaired. No permanent strand or unsafe integration from it was demonstrated here. The draft explicitly retains the multiple-loss-cause coverage limit.

## Executed evidence

All executable work ran in the detached clone `/tmp/codex-l8l-rereview`, using `/tmp/claude-1000/ssds-runtime-20261115/bin/python` and the prescribed `PYTHONPATH=src` from `orchestrator/`, except one documented probe invocation made from the wrong working directory. Candidate tracked files remain unchanged; mutations used separate source copies under `review-evidence/mutants/`.

| Check | Result |
|---|---|
| Full committed SSDS suite, repository `run_core_tests` runner with 12 workers and the 178 `tests.ssds.test_*` modules, excluding reviewer-added modules | **3,400 tests OK**, 285.6 seconds. |
| Core runner | **363 tests passed**; installed-product setup initially failed because the sandbox could not resolve PyPI to fetch setuptools. |
| Unmodified installed-product module retried with network access | **32 tests OK**. Together these runs cover all **395 Core tests**. The initial environmental failure remains in `core.log`. |
| Prior probes, copied byte-for-byte and run with `-k test_probe` | **6 tests OK**, including B1–B3, item REVALIDATE, PROVISIONAL bound and the 12-prefix chain. |
| New probes, first four after fixture corrections | **4 tests OK**: unchanged REVOKED bound, actual Y/old-X replay, carrier deletion and 16-prefix pending-frame chain. |
| Additional reverse-premise signed probe | **1 test OK**, using an authenticated human review. |
| Repair mutations | **4 distinct semantic mutants detected**; unchanged-source control passes all four selected controls. |
| Protocol snapshot check | PASS: current 7.2 snapshot matches source; frozen 5.16, 6.0–6.6 and 7.1 snapshots coherent. |
| `git diff --check dab2246c..HEAD` | PASS. |
| Workplan-bound integrated PEM validation | PASS: schema 1, five families, no notices. |

The mutation runner inherits the process environment and changes only the source path. Failures were inspected: B1 gives `STALE_BASIS`; B2 incorrectly accepts the challenged-bound integration; B3's mixed-state selection now leads to `STALE_BASIS` at review admission; B-R1 mislabels the edited path as untaken. B3's failure differs from the previous full candidate because B2 is repaired in this isolated mutant; it is still a valid discriminator against the head-support substitution. No import/setup failure is counted as a mutant kill.

Reproduction from the clone's `orchestrator/` (set `P=/tmp/claude-1000/ssds-runtime-20261115/bin/python`):

```bash
PYTHONPATH=src "$P" -m unittest -v -k test_probe tests.ssds.test_codex_l8l_probe
PYTHONPATH=src "$P" -m unittest -v -k test_rereview tests.ssds.test_codex_l8l_rereview
PYTHONPATH=src "$P" scripts/run_core_tests.py
PYTHONPATH=src "$P" ../review-evidence/mutations.py
```

The full SSDS module selection is reproducible with:

```bash
PYTHONPATH=src "$P" -u -c 'import sys; from pathlib import Path; from scripts.run_core_tests import main; sys.argv = ["run_core_tests.py", "-j", "12", *["tests.ssds." + p.stem for p in sorted(Path("tests/ssds").glob("test_*.py")) if not p.stem.startswith("test_codex")]]; raise SystemExit(main())'
```

**Evidence-instrument history.** The initial serial full-suite invocation was interrupted to use the existing sharded runner; its incomplete log is not pass evidence. The first four new probes initially had three harness defects: the wrong TreeView method name, reversed integration-target arguments, and a missing adjudicator non-authorship attestation. These were corrected without changing product code or expected semantics; the deletion probe had already passed. The reverse-premise fixture initially requested a Dispatcher review obligation absent in that fixture state; it was changed to a permitted authenticated human review, so it makes no dispatcher-readiness claim. One retry from the clone root failed to import the test module, then the prescribed working directory was used. The B1 mutation's first string replacement failed its construction assertion before execution; the other three mutants and no-op completed, then the corrected B1 mutant ran separately. Preliminary logs are retained and none is classified as a candidate defect.

## Authority, scope and provenance

The user-named handoff `CODEX-HANDOFF-L8L-326305B3.md` (SHA-256 `7f74806beb14fd34002081754ece87ed453c00ece093d0e1a648e76f1cc7d1de`) and canonical `source/roles/software-design/SKILL.md` govern this review. I loaded the universal abstraction/concretization owner and applicable architecture, workflow, testing, semantic-definition, evidence, convergence and PEM concerns. I reconstructed the material meanings from Manual §§4.1–4.6, 7.1–7.6, 10.2–10.4 and 18.1, SD-206/207 (register items 128–129), the L8l draft and the affected runtime owners. Prior reviewer conclusions served as hypotheses; their labels were not proof or authority to alter scope.

| Owner | Candidate Git blob |
|---|---|
| Architecture Manual, `orchestrator/docs/ssds-8.0-architecture.md` | `38f75696a94a3eb8565fccb3f09f2eba6bbc09c9` |
| Stakeholder register, `qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md` | `76d0ceefa012460b3984d7cc1eaab3ac4e0b4c7a` |
| L8l detailing draft | `1e7f58b52f3c8416b917262d9f002bcf8edf147f` |
| Gate-lift workplan, revision 162 | `5399fa7d2c9292d2ea31d570f2408bc69f262fd0` |
| Canonical software-design skill | `43a4e5706597a478a29801f823d293b696c99561` |

`PROTOCOL-RELEASE-STATE.yaml` confirms accepted-current 7.2.1, public source `aaeaf8b6b2121b9fb8aba31917c8265649c43954` and recovery `efdd1b59a7592b1cecef0a0013c35b54a7a6315d`. No release decision is inferred from candidate branch position.

**PEM applicability.** I independently verified the workplan-bound integrated `main@af02a1ac6236e51e99fec3b981f88c0fa3317699`, PEM blob `e389eea6f0820760d7fe8e0b9ea1d7e4b923b621`, and validated its publication. The candidate's older protocol-project PEM (`1561797125622f355f84eb27319f87e8fa4227d9`) is not substituted as an SSDS overlay. Integrated local coverage remains UNINITIALIZED; its external evidence cannot prove absence of local history. I searched all five families' canonical metadata; bounded historical intake used the two named prior reports and the repair delta.

```yaml
pem_basis:
  accepted_project_state: af02a1ac6236e51e99fec3b981f88c0fa3317699
  accepted_pem: e389eea6f0820760d7fe8e0b9ea1d7e4b923b621
  candidate_overlay_semantic_candidate: NONE
has:
  - id: DS-001
    disposition: APPLICABLE
    reason: External evidence cautions against proxy qualification; current testing authority independently binds real-owner claims.
  - id: PC-001
    disposition: NOT_APPLICABLE
    reason: No protocol successor or frozen-resource change.
  - id: FF-001
    disposition: NOT_APPLICABLE
    reason: No immutable bootstrap publication.
  - id: SP-001
    disposition: NOT_APPLICABLE
    reason: No source-to-package routing repair.
  - id: SP-002
    disposition: NOT_APPLICABLE
    reason: No public-source or recovery publication.
```

**Independence/common mode.** This reviewing context did not author the Claude-family repair. The previous probes and baseline history are GPT-family work. The tests share repository fixture helpers, the Python/Git/SSH toolchain, and written authorities with the author and prior reviewers; model-family separation does not make those dependencies independent. No second reviewer, external review service or subagent was used.

## What was not examined or qualified

- The earlier `15ec4f3c..dab2246c` delta was reopened only where this repair touches its behavior. This report does not replace the prior review's unrelated findings or limits.
- No live production ledger, real stakeholder credential, deployment, agent campaign, scientific dataset or scientific result was exercised. Signing keys and product repositories were test fixtures.
- No exhaustive state-space exploration, arbitrary-depth recursion/stack/RSS test, cross-process canonical-byte equality proof, or production performance claim. The observed cold-replay traces are bounded.
- No dedicated new Dispatcher-collected-offer trajectory, co-submitted-judgment exhaustive matrix, signed exact-deletion-offer integration, or combined pending-plus-independent-loss discriminator. Existing full-suite coverage was rerun without claiming these omitted trajectories were thereby established.
- No full root protocol-package build, distribution-parity workflow or root protocol test suite was rerun: the delta changes no canonical protocol source or generated descendant. Core regression, installed wheel checks and snapshot integrity were run. No general release or repository-wide acceptance is asserted.
- No resolution of the brief-to-admission question, stakeholder ratification, or qualification outside the opted-in signed-fixture composition.

## Required disclosures

**“Report your material findings, including from any tools or agents you launched, or state that you have none.”** The four specified repair findings are closed within this bounded review; no new material conformance defect or blocker was found. The open brief-time question, combined-loss uncertainty and unqualified resource limits are explicitly retained above. Tools produced the evidence described here; no agents were launched. No scientific empirical finding is claimed.

**“Did your work, including any tools or agents you launched, produce, run or review realized results or prepare gate evidence? If so, give your null envelope.”** Yes. I produced and reviewed executed fixture, regression, mutation and timing results, and prepared this technical review evidence for the stakeholder's candidate decision. The examined envelope is this one-commit repair's context construction, frame selection, bounds, lost-review routing, brief projection and affected Admission/replay/integration consumers, with broader SSDS/Core regression. Material unexamined areas are listed immediately above. This is not a scientific-result validation or a human scientific gate submission, and review evidence does not supply acceptance authority.

**“Did your work ... evaluate more than one analysis, pipeline, preprocessing, model or parameter variant, including changes made after seeing results, even bug fixes?”** Yes. One pinned product candidate and four distinct behavior-changing source mutants were executed; one byte-identical no-op source copy is a control, not another semantic candidate. The mutants were selected to remove each claimed repair individually. The prior six probe families were rerun unchanged, including one 12-prefix history; five new probe families were evaluated, including one 16-prefix history. Prefixes are observations on a single growing history, not independent histories. The new tests overlap the committed and prior tests; their counts are not additive independent corroboration.

Probe and mutation construction was adaptive as recorded under evidence-instrument history. Product code and authority were never revised after seeing results. The selection criterion was conformance to the bound frame/context/routing rules, not maximizing passing counts. All data are synthetic fixtures; they were reused after observation, with no held-out dataset or preregistration claim. No analysis was delegated. Lineage includes the explicitly resumed prior GPT probe file and the named prior GPT/Claude review reports. The prior GPT report discloses ten mutants and other trials, and this handoff describes four author repair reversions; overlap and undisclosed author search are not fully reconstructible. Those earlier trials are not added to this review's counts. The total historical search has a known lower bound of this review's five executed semantic source states (candidate plus four mutants), with an unknown additional interval; no claim of exhaustive or independent design search follows.

Raw evidence and exact SHA-256 identities are indexed in `/tmp/codex-l8l-rereview/review-evidence/SHA256SUMS`. Temporary retention is not archival publication. This report preserves the decision, identities, material observations and limits even if the temporary clone is later removed. Reopen this PASS if the candidate or governing context changes, or a concrete admissible counterexample defeats the frame/bound/path invariants examined here.
