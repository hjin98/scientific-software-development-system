<!-- Verbatim record, saved by Claude for plan revision 234, from scratch-l9-2026-11-20/7b0-slice2/2B-BUILD-REPAIR-CODEX.md (trailing whitespace stripped). -->
# Slice 2b bounded build repair — Codex

**B3 remains blocked at the handoff's authority stop; B1 is only partly qualified.** B2's NATIVE item-only gate
route is repaired. The loss-withheld G07 attempt is stopped by showing/security checks, and no successful
task-envelope-bound G10 gate-discharge claim is qualified. The exact refusals are retained as tests. This is a
bounded implementation handback, not Review PASS, stakeholder acceptance, G2/G3/G4 ratification, production
qualification or permission to install. SC-7B0S2-W1 remains outside this repair.

Asserter: Codex, GPT-family AI; no subagents. The runtime identifies itself only as GPT-6-based Codex; I cannot
verify the requested `gpt-6.1-sol` identity. The expressly requested coauthor trailer is preserved as requested
attribution, not evidence of runtime model identity. Reused GPT-authored detailing/fixtures and adaptive test
development limit independence; no blindness or independent review is claimed.

## Binding and custody

- Governing SSDP **7.2.1**, explicit user authority plus the named repair handoff; parent gate-lift workplan
  revision **233**. Handoff SHA-256: `cc4b0305b59c2e925a4d3f4f2284e68865e3eb344f1894268db31c50cb442d52`.
- Baseline `013fc966303dee2aa13098280fcded65dd773adf`, locally cloned from `claude/2b-build` into
  `/tmp/codex-2bfix`; branch `codex/2b-build-repair`. Final commit: **d4e37f0b4c30dd70632038b01d7ebad75f0bff73**.
- Author and committer: `hjin98 <86921078+hjin98@users.noreply.github.com>`.
- Bundle: `scratch-l9-2026-11-20/7b0-slice2/codex-2b-build-repair.bundle`, range
  `013fc966..codex/2b-build-repair`; SHA-256 **c0fb00bc31d25290cdc18386a295dd201a1920c9fb83847ce43ebfc55c1f4cba**.
- No push, network attempt, install or real-ledger command. `~/.ssds` was not used. All runtime histories are
  temporary signed fixtures. Only this report and the required bundle were written in the main repository;
  its pre-existing untracked work was preserved. The clone and `/tmp` evidence are retained.

All semantic inputs below are unchanged blobs at the baseline:

| Owner | Git blob |
|---|---|
| `orchestrator/docs/ssds-8.0-architecture.md` | `008927f030dfa10e45789a45510c947b10ea2169` |
| `orchestrator/docs/ssds-8.0-mechanism-catalogue.md` | `316b11bf94f1455de2850dc920ccce3c58e12e2a` |
| `qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md` | `20d78a97f756a1e932196510d9b080359700b8f8` |
| `workplans/active/SSDS-8.0-G2-7B0-SLICE2-DETAILING-DRAFT.md` | `183d5df2f2cd19b3e14d260860984e562a9d1f29` |
| `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md` | `b93e603c2a7e3e55697aeacc3cc24465f6b51424` |

## Repair and its warrant

`Workflow.gate_names`, backed by `_item_gates` in `derivation/workflow.py`, now adds applicable item-declared
gates to policy demand on activated schema-2 `/4` NATIVE subjects. Applicability requires a current accepted,
lint-clean item. It reads that item's retained integrated output subjects and, in its own frame, its actual
effect-keyed write set. Authenticated task/enactment and work-obligation identities prevent borrowing another
item's or candidate's gate. Mode-only effects remain work; mere possible write scope grants no gate.

The existing exact triple/run constructor is retained. Subject obligation discovery and `required_gate` use
the shared names. Existing preparation, core reconstruction and ACCEPT reference diagnostics already call
`required_gate`; no parallel permission rule was added there. REJECT's historical reference/salvage check now
calls it too. The qualified-gate inspector reads the same names, keeping item-only Q limitations visible.

Catalogue §11.3 requires inclusion of policy gates without forbidding additional item gates; §§10.4/11.5
require an item's gates for its work. §10.2 binds native D1/D2 revision runs; §5.5 permits further decisions
and preserves the minimum/Q cap. These support the NATIVE repair. Holders still come from domain policy;
source-complete showing, exact basis, revision-first checks, item gate terms, lint, veto and supersession
remain unchanged. No undeclared gate is opened. Detailing N4 is checked with the actual rendered outcomes.

The three small changes to `GateFrame` treat D4 like D3 for fixture ACCEPT-task issuance and assessment-slot
selection, allowing the owed D4 contrast without inventing D1/D2 assessment duties. New tests are in
`test_gate_slice2b_repair.py`, `test_gate_slice2b_bound_claim.py` and `test_gate_slice2b_mode_only.py`.

**Cache:** retained `ssds-derivation/27`. This changes fresh S3 discovery/reference/inspection, not the S0 fold,
S2 gate formula, checkpoint key/body or encoded historical facts. Item-only cores were previously unrenderable;
newly renderable targets do not reinterpret an old shown core. Cold/checkpoint replay agrees on the new
item-only history. `/1`–`/3` and schema-1 `/4` retain their item-gate discovery, including old refusal strings.
F1's frozen kind set and activation stops are unchanged. No claim is made about an unexamined live ledger.

## B3 question and recommendation

The policy-gated LEGACY fixture has a real imported `LEGACY_ACCEPTANCE`: that record is current T, but subject
validity is F because `Support._valid` also reads the domain's gate. The native item gate term is F and no
decision/preparation route exists. Opening that gate could therefore raise the LEGACY subject's own validity,
not just discharge the item. Catalogue §§5.5/19.2 and SD-252 do not settle an independent item-only judgment
on LEGACY content; SD-252 concerns continued NATIVE governance after a fenced/overtaken carrier. Per the
handoff I stopped, left this failing closed, and changed neither the item term nor legacy acceptance.

**Smallest stakeholder question:** May a native item's required gate on LEGACY content be decided solely for
item discharge, without changing that subject's legacy acceptance/validity?

**Recommendation:** preserve the legacy process's acceptance authority and have the D3 owner explicitly specify
the separate item judgment and its noninterference with legacy validity before D4 opens it. Until then B3 stays
blocked. This recommendation is proposed, not accepted; no restriction on admissible LEGACY-touching items was
silently added.

## Exact contrast receipts

Names below are under `tests.ssds.test_gate_slice2b_repair`, except the last row. A passing pin of a refusal
does not qualify the requested downstream check it never reaches.

| Item | Test name(s) | Observed status |
|---|---|---|
| B2 / N4 | `ItemOnly.test_b2_native_item_gate_all_owners` | PASS: policy gates empty; discovery/actual brief/prepare/retained-core reconstruction/signed Q/U/REJECT/Admission/support/inspector agree. Q P/OPEN; refreshed U T/DISCHARGED; REJECT F/REFUSED; cold/checkpoint replay equal. |
| B2 bounds | `ItemOnly.test_b2_undeclared_gate_and_unrelated_subject_refused` | PASS: undeclared gate refuses at prepare and Admission; unrelated subject gets no gate. |
| B2 bounds | `Unworked.test_b2_another_items_gate_does_not_apply_to_this_frame` | PASS: a different accepted gated item has its own result, but its gate cannot be borrowed by this frame. |
| B2 bounds | `Unworked.test_b2_unaccepted_control_loosening_does_not_authorize_gate` | PASS: work key survives a real absorbed control loosening; without renewed plan acceptance it grants no gate. |
| Compatibility | `Recut.test_b2_historical_systems_and_unactivated_four_keep_item_gate_state` | PASS separately on `/1`, `/2`, `/3`, schema-1 `/4`. |
| B3 | `Legacy.test_b3_legacy_policy_gate_stays_closed_pending_authority`; `Legacy.test_b3_legacy_item_only_gate_names_stay_with_policy` | Refusal pins pass; **B3 NOT REPAIRED**, authority stop above. |
| G01 | `D4.test_g01_d4_frame_q_and_u` | PASS: actual D4 frame Q P/OPEN, then fresh witness and authorized superseding U T/DISCHARGED. |
| G03 | `RecordedAuthor.test_g03_recorded_author_holder_accepts_and_rejects` | PASS: real Issuer lineage records the holder as a candidate-content author; real Judgments confirms membership; signed Q ACCEPT and REJECT allowed. No unknown-authorship inference is used for that membership. Q does not claim completeness for unchanged genesis pieces. |
| G07 wrong revision | `Native.test_g07_wrong_revision_assessment` | PASS on D1: admitted real result assesses the preceding revision; counting list empty; ACCEPT refuses `OBLIGATION_REVIEW_OPEN`; REJECT admitted. |
| G07 loss | `Native.test_g07_loss_withheld_assessment` | **Downstream assessment-first contrast NOT QUALIFIED.** Real signed loss retains the assessment but withholds continuity; counting list becomes empty. Pre-loss shown ACCEPT refuses `REF_GATE_SHOWING`; new preparation refuses `SECRET_DETECTED`; retained pre-loss REJECT is admitted. No security/showing bypass. |
| G10 human binding | `AdmittedU.test_g10_u_claim_and_duplicate_at_admitted_head` | Signed HUMAN request at its actual ADMITTED target claims U and is admitted, gate T/DISCHARGED. Duplicate refuses `OBLIGATION_PREDICATE_UNMET` + `REF_OBLIGATION` because discharged gate leaves discovery. This does **not** exercise the dedicated `OBLIGATION_DISCHARGED` branch. |
| T8 stronger item-only control | `Recut.test_t8_item_only_second_cutover_d1_d2` | PASS D1/D2: item gates in both runs, no policy gate; equal triple, distinct run, old gate excluded, fresh review/U and second integration; integrated demand retained. |
| T8 original item-only configuration | `Recut.test_t8_original_item_only_second_cutover_d1_d2` | PASS D1/D2: first item ungated, follow-up item declares ordinary, policy empty throughout. Restored triple/new run; second gate term F before fresh witness/U, then real integration succeeds. |
| B2 mode-only discriminator | `tests.ssds.test_gate_slice2b_mode_only.ModeOnly.test_b2_mode_only_cutover_retains_item_gate` | PASS: first ungated item authors and integrates LEGACY bytes with recorded authorship; follow-up cuts over those exact bytes, with `s1` absent from `frame.changed` but present in `frame.write_set`; its item gate requires fresh witness/U and the real mode-only integration succeeds. |
| G10 task envelope | `tests.ssds.test_gate_slice2b_bound_claim.BoundClaim.test_g10_task_bound_integration_cannot_claim_gate` | **Successful task-bound gate claim NOT QUALIFIED.** With real U currency restored in the exact integration trial and ordinary integration due, adding GATE to the task's claims refuses `OBLIGATION_PREDICATE_UNMET`: §11.5(3)/`pending_codes` requires each claim to own that pending item enactment. The ordinary item-only request then integrates and U becomes T; a later task-bound duplicate including the gate refuses `REF_OBLIGATION`. This is a pinned contract boundary, not a positive receipt. |

G10's admitted-history setup supplies one bounded external, host-signed policy-adoption input using the existing
fixture pattern in `test_gate_source_review_repairs.replace_owner`. The policy producer is unbuilt and is **not
qualified here**. The real reader folds it; no gate decision, eligibility, currency, coverage or discharge is
seeded. Authoring, witnesses, showing, signing and gate requests use their real owners. The task-bound extension
adds a declared content reliance, observes its loss, and restores the exact support bytes through an ordinary
DOCUMENT task, so its refusal is independent of a failed gate/support premise.

## Validation, mutants and raw evidence

All tests used `/tmp/claude-1000/ssds-runtime-20261115/bin/python -B`, from the clone's `orchestrator/`,
`PYTHONPATH=src`, one test job at a time, with `/proc/loadavg` read before each launch. Full suites are left to
Claude as directed. No package installation was performed.

- Affected regression: **16 tests OK**, `/tmp/codex-2bfix-affected-regression.log`: new item-only replay;
  existing D1 U/D2 Q, Q minimum/supersession, actual N4 outcomes, unactivated N4, real F1 refusal,
  prepare/submit/interruption/retry, replay, final salvage, `/1`–`/3` holder readiness and `/4` controls.
- `/tmp/codex-2bfix-repair-final.log`: 13 tests, 12 passed; its remaining failure was my expectation of
  `OBLIGATION_DISCHARGED` for the duplicate rather than the actual earlier reference refusal. No production
  change concealed it. Corrected G10 and strengthened Unworked controls: **3 OK**,
  `/tmp/codex-2bfix-final-corrected-controls.log`; updated Unworked and original T8: **3 OK**,
  `/tmp/codex-2bfix-t8-original-final.log`. Final task-envelope refusal and restored legacy strings: **3 OK**,
  `/tmp/codex-2bfix-bound-and-legacy-final.log`.
- Mode-only control: **1 OK**, `/tmp/codex-2bfix-mode-only.log`. Final restoration check: **4 tests OK, 46.002 s**,
  `/tmp/codex-2bfix-restored-final.log`.
- Earlier development logs preserve failed fixture premises: empty-list vs tuple, coverage not refreshed after
  Q, head-only authorship lookup for a candidate, an undispatchable GATE task, post-loss showing/security stops,
  omitted observation graph/publisher mismatch, editing policy bytes without policy adoption, overwritten
  fixture witness population, stale duplicate base, and expecting a premature `integration_due` gate label
  before enactment prerequisites. These are adaptive test-development history, not passing receipts.
- Static/whitespace/frozen-boundary checks and restored final state: **PASS: seven changed Python files compile; unstaged/staged whitespace checks pass; eight adjacent semantic/cache/interface owners remain byte-identical; F1 kind-definition AST equals baseline and freezes before GATE_DECISION extension; protected source/docs/plans/release/Core/PEM paths unchanged. Bundle verified against the baseline in the main repository; clone clean after commit**.

**13 distinct one-edit production mutants were each killed after strengthening coverage; 14 trials total, with 13 kills and the retained initial M07 survival**. The initial M07 survived because both T8 cutovers changed bytes; those tests did not
discriminate a genuinely mode-only effect. No production code was changed to hide the survival. The new
recorded-content mode-only history passes on the repair and kills the identical edit in trial M07b. The runner
is `/tmp/codex-2bfix-mutants.py`; each trial makes one production edit, compiles it,
runs one focused test and restores exact original bytes in `finally`. Results and each edit/test/log are in
`/tmp/codex-2bfix-mutants/results.json` and `M01.log`–`M13.log`. The first run stopped before M03 because its edit
selector matched twice; no M03 edit ran then. The corrected runner resumes after the two completed trials.

| Mutant | One changed condition/consumer | Killing test (module `test_gate_slice2b_repair`) |
|---|---|---|
| M01 | Omit all item demand | `ItemOnly.test_b2_native_item_gate_all_owners` |
| M02 | Remove `/4` + schema-2 activation boundary | `Recut.test_b2_historical_systems_and_unactivated_four_keep_item_gate_state` |
| M03 | Accept unaccepted/lint-invalid item control | `Unworked.test_b2_unaccepted_control_loosening_does_not_authorize_gate` |
| M04 | Borrow another enactment | `Unworked.test_b2_another_items_gate_does_not_apply_to_this_frame` |
| M05 | Borrow another item | Same Unworked test |
| M06 | Omit prospective work | `ItemOnly.test_b2_native_item_gate_all_owners` |
| M07 / M07b | Use revision changes instead of mode-aware effects | Original T8 test **SURVIVED**; same edit **KILLED** by `test_gate_slice2b_mode_only.ModeOnly.test_b2_mode_only_cutover_retains_item_gate` |
| M08 | Forget retained integrated output demand | Same T8 test |
| M09 | Remove native filter from gate names | `Legacy.test_b3_legacy_item_only_gate_names_stay_with_policy` |
| M10 | Disconnect required lookup/reconstruction | `ItemOnly.test_b2_native_item_gate_all_owners` |
| M11 | Disconnect GATE discovery | Same ItemOnly test |
| M12 | Keep REJECT reference/salvage policy-only | Same ItemOnly test |
| M13 | Hide eligible item-only Q in inspector | Same ItemOnly test |

These are bounded condition/consumer discriminators, not exhaustive mutation coverage or proof that every
mutant would admit a forbidden decision. Some pins discriminate discovery/inspection before Admission.
Evidence manifest: **`/tmp/codex-2bfix-evidence-manifest.json`, SHA-256 `78661cdf587a06fd5f51fb599b4ed05fd0d8536f658667a3efda700a30cb565c`**.

## Historical applicability, limits and three required answers

PEM is activated by the named parent plan. Independently verified the project-designated integrated line
`origin/main` at `af02a1ac6236e51e99fec3b981f88c0fa3317699`; extracted PEM blob
`e389eea6f0820760d7fe8e0b9ea1d7e4b923b621` validates with pinned `source/project_engineering_memory.py`:
schema 1, five families, zero notices. Read summary and all five canonical metadata blocks. No validated
same-branch overlay; the inherited candidate PEM is not composed. Task-local HAS: DS-001 REVIEW_REQUIRED
(external proxy-evidence hypothesis, real-owner obligations independently loaded); PC-001 NOT_APPLICABLE
(no frozen-profile replacement); FF-001 NOT_APPLICABLE (no bootstrap); SP-001 NOT_APPLICABLE (no router/package
repair); SP-002 NOT_APPLICABLE (no fallback/recovery publication). This is not proof of absence of local history.
No memory update is authorized or warranted by this unaccepted bounded repair.

1. **Material findings:** B2 repaired in the bound NATIVE/schema-2 scope; B3's legacy-acceptance interaction is
   unresolved; G07 loss is stopped before the requested downstream Admission contrast; G10 has a real human U
   claim/duplicate and a pinned task-envelope integration refusal, not a successful task-bound gate claim.
   No scientific finding or new permission to accept/install is asserted. All tools' material findings are
   included; no agents were launched. Earlier source showing/unknown-authorship challenges are not adjudicated.
2. **Realized results/gate evidence and null envelope:** yes, deterministic signed-fixture executions and
   implementation gate evidence. Examined the named gate discovery, holder/source/basis/run, prepare/render,
   reconstruction, Admission, support, inspector, replay and cutover surfaces. Materiality basis is the
   handoff's liveness, authorization and qualification obligations. Unexamined: real ledgers, full SSDS/Core
   suites, broad consumer handback, exhaustive partitions/renames/history, production scale/performance,
   security detector adequacy, scientific computations/data and any stakeholder acceptance. Full suites and
   independent Claude Review remain owed; no synthetic result proves accepted prose adequacy.
3. **Variants/selection/lineage:** yes. Four sequential production snapshots were evaluated: the shared NATIVE
   owner; the schema activation boundary; removal of a redundant empty-gate shortcut; restoration of historical
   refusal text. The final implementation is the fourth. There were 13 distinct production mutants over 14
   trials (M07 repeated unchanged after its original survival), and 19 non-mutant focused execution batches,
   including repeated validation. At least 12 materially different adaptive fixture/assertion revisions were
   exercised; their named failed premises and corrections are above. Intermediate harness source files were
   edited in place rather than separately frozen, so an exact byte-distinct harness snapshot count is not
   recoverable from the retained logs alone; this is an explicit count/retention limit, not a claim of only 12
   variants. Final survivor sources are immutable in the commit/bundle. All test and mutant development was
   adaptive on the
   same reused fixture/source population; no held-out dataset or blinded test set. Selection criterion was
   conformity to the loaded unchanged owners, exact positive/negative discrimination and preservation of
   explicit stops, never maximizing a pass count. No scientific parameter/model search occurred. All local
   variants descend from `013fc966`; earlier Claude/GPT development/review lineage is inherited and unenumerated,
   so local counts are not the total project search. Failed attempts are retained in `/tmp` logs and this report.

No Manual, catalogue, register, plan, release-state, generic protocol source/distribution, Core snapshot or PEM
was changed. Documentation/authority evolution is limited to this report; no successor release closeout is
triggered. Remaining acceptance blockers and the stakeholder question above must travel with this commit.
