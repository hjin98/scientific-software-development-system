# L9 survey A: the real-owner acceptance reruns (read-only, HEAD 50a8b284)

Scope: the gate-lift plan's (`workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md`, "the plan" below) §5 cases and every
other item the plan or its linked records send to L9 as a rerun or test "at its real owner". Out of scope: step 7b's
cutover and rollback build (survey B), and the design-level carries (N1, the scope grammar, L8n N3-N6, SD-209), which
are noted only where they overlap. Nothing was changed, committed or switched. Expected values are quoted from
register rows, Stage S cases and review records as written. No model was run.

Paths: `P:` = the plan; `Q/` = `qualification/ssds80/`; `M/` = `Q/models/`; `S/` = `orchestrator/src/ssds/`;
`T/` = `orchestrator/tests/ssds/`. Two delegated Explore agents surveyed the PEM rows (#1-#24, A10-R1..R4) and the
group 4-5 rows. I re-checked the load-bearing claims myself (see the last section).

## Summary

- **What "real owner" can mean now.** The production owners named below are reached only through explicit test or
  scratch compositions on fixture or scratch ledgers. The CLI composition root wires no publisher, ref reader or clock
  (R109, P:6831-6832; `S/cli.py:216-225`). F1 refuses every `TASK_RESULT`, candidate and plan-added kind on a real
  ledger (P:6846-6848). No existing ledger pins the PEM reader (C3, P:6835; `S/admission/genesis.py:65`).
  - So every L9 rerun is a production-owner rerun on scratch ledgers: real `Admission.admit`, the real `Publisher`,
    the Dispatcher's real functions. None is a real-ledger rerun.
  - G2 workplan §5.1 items 2 and 4 permit this reading: no credential moves a governed ref, and each group runs "at
    the production owner the catalogue names".
  - L9's detailing must state this reading explicitly (A9-G1).
- **Where coverage stands.** Since L7e, the integrating admission, the real publisher, fences and settlement are
  reachable on scratch ledgers (`T/test_gate_lift_l7e.py:88-217`).
  - Most §5 cases already run, but only partly at that level. Group 4 ran on hand-appended integrations (R89). Most
    PEM discriminators ran on `_scenario.Scenario` chains that bypass Admission. Group 2/3's SD-103 cases have only
    owner-level evidence.
- **Gaps.** I found 27 (A9-G1 to A9-G27), all listed below. Three may be findings against plan text or code:
  - A9-G7: #5's and #16's integration parts have no owner left.
  - A9-G14: the §6 line on template 5 is stale.
  - A9-G18: `unsettled_fences` misses sibling rebase frames.
- **Candidate SERIOUS CHALLENGEs.** There are two, given at the end:
  - SC-A1: SD-218's suspension trigger, against R30/R82 on `/1` and on real ledgers.
  - SC-A2: SD-185's open route-3 order question, for the transformation-review form of `policy_names_resolver`.

Test runs (read-only, scratch interpreter):
- `tests.ssds.test_gate_lift_l3d`, `test_gate_lift_l3b` and `test_judgment`: 81 tests, OK.
- `test_gate_lift_l7e`, `test_gate_lift_l6e_assembled`, `test_phase_f_step12` and `test_gate_lift_l2e`: the result is
  recorded at the end of the file.
- The two agents could not run tests, because the interpreter was missing while they ran. Their coverage statements
  come from reading the code.

## Table

Columns: Path? = a production path to the owner exists on scratch ledgers after L1-L8. Coverage: **RA** = through
the real Admission (and publisher where relevant); **FX** = a fixture chain (`Scenario`) or hand-appended
integration; **OL** = owner-level only (a decision function called directly); **none**.

### Groups 2 and 3 (SD-103, SD-70)

| ID | Source | Expected (cited) | Real owner | Path? | Coverage | Missing | Owner |
|---|---|---|---|---|---|---|---|
| G2-e chain class | P:6793; `Q/MANUAL-REVIEW-SSDS-8.0-29DA56E-NO-PASS.md:123,155` (B1 (e)); SD-103 (`Q/STAKEHOLDER-DECISION-…WORKFLOW-LAYER.md:568-575`) | "class not lower than the highest class in the chain"; "an R2 counter-upholding against an R3 human upholding is refused or routed to R3" | `S/admission/authorize.py:126-133` `_adjudication_eligible`; `S/derivation/judgment.py:874` `chain_needs_human`; `nonind` :1009 | yes: an admitted integration now gives a known author (L7e) | OL: `T/test_phase_f_step4b.py:611` `AdjudicationEligibility`, on `Scenario.integrate` | **A9-G2**: an integration admitted through RA with a known agent author, an R3 human upholding, then an agent counter-upholding. The class rule must be the one that refuses, not independence | L9 |
| S1 `unknown_lineage_owner_agent` | P:6793; `M/cases.py:136-140` | routes `set()`, waiting `True`: "an unknown-lineage agent never counts as independent" | same as above; `S/derivation/judgment.py` `owner` | yes, as above | OL and RA without discrimination: `T/test_phase_f_step12.py:494-500` says "reachable but not discriminating" | **A9-G3**: a known-author control, so that the refusal is shown to come from unknown lineage and not from every root being unknown | L9 |
| S1 `policy_names_resolver`, route 3 and the transformation-review form | P:6794, P:973; `M/cases.py:131-135` | routes {2:owner-supersession, 3:relief-by-owner}, not waiting; "the author adjudicator still cannot uphold a challenge" | route 3: `S/derivation/judgment.py:355-380` `relieved`/`relieved_on` (author or owner); a `REVIEW` of `X` admitted since L3c (C6) | yes | RA for the subject-review analogue at routes 2 and 4 only (`T/test_phase_f_step12.py:533-560`, whose docstring still says route 3 and the transformation form "are not run"). Route 3 for a transformation review: none | **A9-G4**: route 3 and the transformation-review form through RA. **A9-G5**: plan claims at P:1255 ("L3c: group 3's transformation-review form runs") and P:1308 ("`test_phase_f_step12.py:373` and `:535`: group 5 runs with `tr`, and group 3's transformation-review form runs") are not realized: neither line changed in `23cf471d`/`3190fef6`. Possible finding against the L3 closeout. The expected value at route 3 also depends on SC-A2 | L9 (SC-A2 to SD-120) |
| f03b15e `PLAN_ACCEPTANCE` overlap (SD-103's third) | SD-103; `T/test_phase_f_step12.py:424-439` | its supersession fails closed | `S/admission/authorize.py` (`SCHEMA_UNSUPPORTED`) | the refusal only (C6) | RA, the refusal only | not in §5; stays failing closed until the conditional supersession target's owner is built | other: unowned (L10 disclosure) |

### Group 4 (SD-73; R89 sends the fixture runs to L9)

| ID | Source | Expected (cited) | Real owner | Path? | Coverage | Missing | Owner |
|---|---|---|---|---|---|---|---|
| 362af9f N6 | P:6795; `Q/MANUAL-REVIEW-SSDS-8.0-362AF9F-NO-PASS.md:265-268`; `M/cases_gl_l6.py:659-664` `reapplication_is_a_new_enactment` | ("OBLIGATION_REENACTED", True, "INTEGRATES") | `S/admission/engine.py:2301` `integration_frame`; `S/derivation/items.py:1425` `_fence_route`; `Items.out` for `OVERTAKEN` | yes | FX `T/test_gate_lift_l6e_assembled.py:155-188` (stops at the frame, fenced `ACCEPT` only); RA up to `re-dispatch` (`T/test_gate_lift_l7e.py:711-739`) | **A9-G15**: the re-dispatched task integrating onto `F_k`, the old enactment's request refused `OBLIGATION_REENACTED`, and the `OVERTAKEN` form (untested at any level, though P:8722 records N6 covered) | L9 |
| 61cd09b N6 | P:6795; `Q/MANUAL-REVIEW-SSDS-8.0-61CD09B-NO-PASS.md:262-266,282`; `M/cases_gl_l6.py:653-658` | ("r1", "k", {REVIEW(s, r1), ACCEPT, GATE}): a new run identified by the fencing absorption, re-gated even if kept | `S/derivation/runs.py:45-75` `admitted_run` | likely; needs a real integration of a NATIVE D1/D2 subject (an `AUTHOR` item) | FX `T/test_gate_lift_l6e_assembled.py:191-231` | **A9-G16**: a real integration of a D1/D2 subject, then a takeover fence. Whether the scratch harness can host an `AUTHOR` item is unverified | L9 |
| 730490d N2, fence form | P:6795; `Q/WORKPLAN-REVIEW-SSDS-8.0-730490D-NO-PASS.md:107-111`; `M/cases_gl_l6.py:639-645` | (True, True, [("late","READY")], "OBLIGATION_NOT_DERIVED"), kept and not kept | `S/derivation/publication.py` `late`; `S/derivation/reports.py:1139`; `S/admission/publish.py:135` | yes | FX `T/test_gate_lift_l6e_assembled.py:234-267`; RA on other trajectories (`T/test_gate_lift_l7e.py:741-789`) | **A9-G17**: `F_k` landed (optionally kept), then a foreign reset to `B_n`, then the stale publisher's swap, on the real publisher | L9 |
| 8a75346 N2 | P:6795; `Q/WORKPLAN-REVIEW-SSDS-8.0-8A75346-NO-PASS.md:259-265`; `M/cases_gl_l6.py:601-605` | (PENDING, RECORD, PUBLISHED), (PENDING, ABSORB, PUBLISHED), (PENDING, ABSORB, OVERTAKEN) | `S/admission/engine.py:488` `_reconcile`, :736 `admit` | yes | RA `T/test_gate_lift_l7e.py:558-582` (R89 gave it to L7) | the PENDING-before-restart element is not asserted (minor). Real-ledger: F1/R109 | L9 (assert); other (F1) |
| `NOT_SETTLED` | P:6795; R84 P:2752-2761; `M/cases_gl_l6.py:570-575,611-616,627-638` | decisions naming the enactment's records, its `X`/`X'` records, `id(X)` or `id(X')` are refused `NOT_SETTLED` while `n` is unsettled; never-lost exempt | `S/admission/legality.py:194-207` `_unsettled_codes`; `S/derivation/workflow.py:305-340` `unsettled_fences` | yes | FX/RA with hand-appended `n`, `k` (`T/test_gate_lift_l6c.py:25-95`, `T/test_gate_lift_l6e_assembled.py:103-136`); a real fence only in the fence-attention form | **A9-G18**: through the real publisher: `basis`/`id(X)` naming, other kinds, the never-lost exemption, and `fence_publisher_paused`'s NOT_SETTLED (unasserted at `T/test_gate_lift_l7e.py:682-701`). Possible code finding: `unsettled_fences` collects `ids = {x, rebased(x) or x}` (`S/derivation/workflow.py:326-338`), so a `REVIEW` in a sibling rebase frame `X'_m` of the same enactment is not named. That would be against R84's "its frame `X` and `X'` records". Plausible from reading, not run | L9 |
| machinery-rebase `X'` `NOT_SETTLED` | L6 closeout P:8968-8969; R84 P:2758 | as R84, for `X'` (I5's merge branch) | `S/derivation/workflow.py:324-338` | yes: a merge-branch integration exists at `T/test_gate_lift_l7e.py:458` | none at any level | **A9-G19**: a merge-branch integration with a paused publisher, a takeover, then a decision on `id(X')` | L9 |

### Group 5 (SD-70, SD-73)

| ID | Source | Expected (cited) | Real owner | Path? | Coverage | Missing | Owner |
|---|---|---|---|---|---|---|---|
| S5 §8 `unclean_result_refuses_passing_judgments` | P:6796; `M/cases_s5_8_13.py:20-23` | admits {tr, rep, fail, adv} | `S/admission/engine.py:736`; `S/admission/legality.py:157` | yes | RA `T/test_gate_lift_l3b.py:89-94`: {tr, rep, adv}. `fail` is left out because the envelope fixture holds no realization (l3b:14-15) | **A9-G20**: the model's whole REQ with `fail` through RA | L9 |
| S5 §8 `clean_request_admits_all` | P:6796; `M/cases_s5_8_13.py:24-25` | admits {tr, pass, rep, fail, adv} | same | yes | RA `T/test_gate_lift_l3b.py:96-100`: without `fail` | A9-G20 | L9 |
| `rejected_request_salvages_never_lost` with its `tr` | P:6796; `M/cases_s5_8_13.py:14-19` | admits {rep, fail, adv} | same, `never_lost` | yes | split across two tests: with `tr`, no `fail` (l3b:81-87); with `fail`, no `tr` (`T/test_phase_f_step12.py:372-386`, whose comment still gives the pre-L3 reason) | A9-G20; A9-G5 (P:1308's claim) | L9 |
| five S3 kept-fence cases | P:6797; `M/cases_s3.py:108,117,121,127,172` | `fence_awaiting` → `human-decision:fence`; `kept_fence_decline_resumes` → `re-dispatch`; `kept_fence_decline_then_budget` → `COORDINATE:budget-spent`; `kept_fence_amend_elsewhere_integrated` → `COORDINATE:kept-fence` naming d1; `kept_fence_recurrence_human_decline_resumes` → `re-dispatch` | `S/derivation/items.py:1425` `_fence_route`, :1280 `chain` | yes | FX `T/test_gate_lift_l6e.py:34-72`; RA for three of them (`T/test_gate_lift_l7e.py:735,789`; `T/test_gate_lift_l8b.py:367-396`) | **A9-G21**: `decline_then_budget` and `amend_elsewhere`'s `after == d1` route through RA; E15's P7 per fence (FX only, `T/test_gate_lift_l6e.py:75-92`) | L9 |

### PEM: A10 §7 #1-#24 and A10-R1..R4 (SD-66)

Source of the expectations: `Q/MANUAL-AMENDMENT-A10-PROPOSAL-SSDS-8.0-PROJECT-ENGINEERING-MEMORY.md:251-281` (§7),
:314-321 (register entries). Owning parts: P:419-445. Every row's real-owner rerun is confined to scratch ledgers until
a human-gated ruleset adoption pins the reader (C3) and F1 is lifted.

| ID | Expected (A10 line) | Real owner | Coverage | Missing (gap) | Owner |
|---|---|---|---|---|---|
| #1 | :255 one `pem_activation` per occasion; none owes none; no owner text | `S/derivation/plans.py:383,422`; `S/interface/render.py:322` | FX (l2b); RA only for a restoration (`T/test_gate_lift_l8i_integration.py:267-286`) | A9-G6: the four occasions and the no-occasion brief through RA and the Dispatcher's issued brief | L9 |
| #2 | :256 `memory.bind` owes a HAS; all-false owes none | `plans.py:422`; `S/derivation/conformance.py:936` | FX (l2b, l2e) | A9-G6: a HAS-bearing result through RA (L3d's item has no `memory.bind`) | L9 |
| #3 | :257 a missing disposition is `INCOMPLETE`, against the recorded brief | `conformance.py:936` | FX (l2e `TemplateTwo`) | A9-G6, with the Dispatcher's recorded envelope | L9 |
| #4 | :258 a revert owes `closeout_learning`; a partial revert does not | `conformance.py:729`; `S/derivation/frames.py:230` | FX (l2b); RA restoration only (l8i) | A9-G6: a real revert and the partial negative through RA | L9 |
| #5 | :259 a change before integration makes the rebased candidate `INCOMPLETE`; after, nothing; unrelated, nothing | `conformance.py:967-976` `has_fresh`; `S/admission/engine.py:2410` `integration_codes` → :2367 `conformance_codes` | FX (l2e `TemplateThree`; l4e `Memory`) | **A9-G7**: the integrating part has no owner (below) | L9, after an owner is named |
| #6, #7 | :260-261 a stale binding plus one `COORDINATE` per binding; EDITORIAL current; A→B→A while unparseable | `S/derivation/pem.py:894,918,966`; `S/derivation/reports.py:679` | FX (l2d) | A9-G8: owner changes, `EQUIVALENCE` and answers through RA | L9 |
| #8 | :262 an external route; a foreign root makes every entry foreign | `pem.py:150,587` | FX (l2a, l2d, l8g) | A9-G8; and **A9-G9**: L9 must name which root it qualifies. At 50a8b284 this branch's root (blob 1561797, the protocol repository) is foreign, while l2a freezes `main`'s blob e389eea6, whose `repository` is this one (`T/test_gate_lift_l2a.py:58`) | L9 |
| #9 | :263 `PEM_UNAVAILABLE` refused while `READABLE`, accepted while `UNREADABLE`; a required review item | `conformance.py:1008` (template 4); `S/admission/legality.py:409` (template 5) | FX (l2e); RA (l3d `TemplateFive`, `ReaderTransitions`; l7e `Seventeen`; l7f_contract :377-419) | the "refused while READABLE" reading is an admitted `INCOMPLETE` (l3d `ReaderTransitions`); L9 should cite it as a reading. Template 5, see A9-G14 | L9 |
| #10, #11 | :264-265 owner-bound candidates survive the cap; a retired base entry is still a candidate, marked | `pem.py:343,1059`; `S/derivation/briefing.py:362` | FX plus the real renderer | A9-G6: the Dispatcher-issued brief on an RA ledger | L9 |
| #12 | :266 `NOT_MATERIAL` derives nothing; `UPDATE_PROPOSED` a principal decision, nothing written | `reports.py:1052`; `plans.py:413` | FX (l2f) | A9-G8: the decision and its answer through RA | L9 |
| #13 | :267 no lesson text; removing the memory templates changes no non-memory admission decision | `legality.py:409`; `conformance.py:64` | FX (l2c, l2f); RA (l3d `Unchanged`, three requests) | **A9-G10**: P:1282 says "across the Admission tests' requests"; the test covers three. Possible finding against the L3 closeout | L9 |
| #14 | :268 semantic | review | review-side (P:441, P:6798) | none executable; the L10 review judges it | L10 review |
| #15 | :272 no publication from a candidate or absorption; with no acceptance, `UNREADABLE`; candidate-only owner bytes review required | `pem.py:291,449` | FX (l2a, l2d); RA (l2a `TheUngovernedPublication`; l3d `MemoryLedger`) | A9-G8: the "later real acceptance" transition and review-required binding through RA | L9 |
| #16 | :273 assessment-only changes stale the HAS at the next evaluation (rebase, integration revalidation, after an absorption) | `pem.py:670`; `conformance.py:976`; `engine.py:2410` | FX (l2e, l3b `SD152`, l4e `Memory`) | A9-G7 | L9, after an owner is named |
| #17 | :274 the principal's `DECLINE` is not an answer; accept/reject; an implementer integrates only after a review recording the acceptance | `legality.py:409`; `reports.py:1099-1121`; `S/derivation/workflow.py:1494` | RA (l3d `Seventeen`; l7e `Seventeen.test_route_one` with the real publisher) | the interface display of the attention on an RA ledger (A9-G6) | L9 |
| #18 | :275 a `memory.terms` change is R2; `bind`/`change_intent` R1 | `plans.py:204` | FX (l2b) | A9-G8: an `AMEND` through RA (L7f's path exists, but no memory-terms case uses it) | L9 |
| #19, #20, #22, #23; A10-R2 | :276-280 | `pem.py:470,865,918`; `reports.py:679`; `S/admission/dependency.py:32`; `S/admission/loss.py` | FX (l2d) | A9-G8: through RA, including `CHALLENGE`/`ADJUDICATION` and a real `LEDGER_LOSS` | L9 |
| #21 | :278 both variants: result admitted, judgments refused, attention shown, dependents not issuable or ready; accept/reject | `legality.py:409`; `workflow.py:1494` | RA, subject `ACCEPTANCE` variant (l3d `SubjectAcceptance` :485); FX, `PLAN_ACCEPT` variant (l2e `ReviewerResult`, refusal "absent here") | **A9-G11**: the `PLAN_ACCEPTANCE` variant through RA, and dependents' readiness for both, sent to L9 at P:1483-1488 and P:1172. Old blockers: a non-independent agent plan acceptance on a fixture genesis (unknown authorship), and an `ACCEPT` with no judge. L7f's principal candidate now gives known plan-unit authorship on scratch ledgers, so the variant looks reachable (unverified) | L9 |
| #24; A10-R4 | :281 every mechanical case at the real reader, derivation, conformance, Admission and interface owners, caches discarded, replay identical | all of the above | FX replay (l2f `Replay`); RA one request (l3d `Revalidation`) | **A9-G12**: #24 is the sum of A9-G6/G8, plus a whole-ledger replay with caches discarded at Admission and interface | L9 |
| A10-R1 | :314 both reader transitions, recovery, accept/reject, cause change, redispatch, every rebase/integration/absorption check, historical freshness | `S/derivation/workflow.py:245,252`; `engine.py:2410` | FX (l2e); RA (l3d `ReaderTransitions`, `Revalidation`, `SubjectAcceptance`) | A9-G7 (integration and absorption checks); **A9-G13**: actual redispatch by the Dispatcher, not a `READY` label. **Note**: P:1430-1433 ("through Admission only for the cause change") is stale against P:1497-1498 and l3d `ReaderTransitions` (:620) | L9 |
| A10-R3 | :314 level; standing citation per permissive record | `legality.py:409` `_cites` | RA (l3d `RouteTwo`) | C7's standing citation through RA: stub-only today (`T/test_gate_lift_l3d.py:359` `RouteTwoWithACandidate`; `C7Waits` is FX). L7f's principal plan-unit candidate now makes it reachable (A9-G8) | L9 |

**A9-G7.** #5's and #16's integration parts and A10-R1's "every rebase/integration check" have no owner left.
- The L2 split (P:429) and the first L4 split (P:1810, P:1841-1843) gave them to L4c.
- The integration design rebuilt L4. Nothing after P:1843 names #5, #16 or A10-R1 at an integrating admission.
- §5 (P:6798) still says "5 and 16 need L4", and L4 is built.
- The production path exists: `integration_codes` → `conformance_codes` (`engine.py:2367-2379`, 2410-2441).
- Unverified: a template-3 hit is not `waits` (`_waits`, `engine.py:2360-2364`), so a stale HAS at the integrating
  admission reads `CONFORMANCE_FAILED`, a merit. Whether that is the `INCOMPLETE` route A10's decision 5 chose, or
  whether I3's `REVALIDATE` (l4e `Memory`) intercepts it first, is not shown.

### Items sent to L9 outside §5's table

| ID | Source | Expected (cited) | Real owner | Path? | Coverage | Missing | Owner |
|---|---|---|---|---|---|---|---|
| Template 5 on item-level and integrated-result reviews | P:972, P:1226, P:6843 ("unreachable until L9 (each needs an integration)") | R28: every passing `REVIEW` of `X` needs the matching `memory_uncertainty` | `S/admission/legality.py:409` | yes | RA with the real publisher: item-level (`T/test_gate_lift_l7e.py:793-840`, R114) and a principal's integration (`T/test_gate_lift_l7f_contract.py:377-421`) | **A9-G14**: §6's line is stale for item-level reviews since L7e. "Integrated-result reviews" is defined nowhere I found; SD-40 says the post-integration revalidation of a result or review is none (P:1849-1850). L9 must define it or close the line | L9 (text) |
| Dispatcher's no-second-task trajectory | L6 closeout P:8968; R86 P:2811-2814, P:2895 | the late/reapply coordination waits "awaiting the plan change of AMEND <id>", so no second task is issued; a refusal or a kept fence readies it | `S/derivation/workflow.py:1530-1536`; `S/derivation/reports.py:1312-1445`; `S/dispatcher/schedule.py:53-100` | half: the "fenced, not kept" branch is reachable through an AMEND's one-request integration and a takeover. The "neither integrated nor refused" branch is unreachable (C8, R119) | FX readiness only (`T/test_gate_lift_l6d.py:160-200`; `T/test_gate_lift_l6_review_findings.py:385-405,503-535`); no test runs `schedule.ready`/`issuable` against a fence | **A9-G22**: RA plus `schedule.issuable` on a fenced AMEND integration. Possible text finding: the comment at `S/derivation/workflow.py:1534-1535` ("unreachable on ledgers Admission writes") is too broad, since `_fenced_change` returns "pending" while a fence is undecided (`S/derivation/reports.py:1339-1340,1396`) | L9 |
| "Full Admission continuations" | L6 closeout P:8969 only | not defined anywhere | the fence/late outcomes continued through `admit` | yes | partly RA: `T/test_gate_lift_l7f.py:708-807`; `T/test_gate_lift_l8b.py:343-396`; `test_gate_lift_l8n_publication`/`_consumers` | **A9-G23**: an undefined expected value. L9 must state what it means before it can be run (A9-G15 and A9-G21 cover the open parts) | L9 (definition) |
| Issuing integration requests from `dispatcher serve` | R99 P:3098 ("Issuing requests from `dispatcher serve` is L9's"), P:3791, R125 P:4125 | I6: the Dispatcher submits when `integration_due` holds | `S/dispatcher/requests.py:58-` `integration_due`, `integration_request`; `S/cli.py` serve | function yes; serve wiring no (`integration_due` has no caller in `S/` outside its package export) | RA through explicit scratch compositions (L7e/L7f) | **A9-G24**: wiring serve to submit on scratch/fixture compositions only (F1 keeps serve observe-only on real ledgers; R109 keeps the composition root publisher-free) | L9 (build); other: F1, R109 |
| R189's suspension trigger; re-suspension after an answer's loss; new-attempt execution | SD-218 (`Q/STAKEHOLDER-DECISION-…:1554-1557`); `workplans/active/SSDS-8.0-G2-L8M-DETAILING-DRAFT.md:440-449,581,593`; P:7070, P:7076, P:7095 | Manual §15.3: "any blocking report suspends the raising task"; SD-212's resumption end to end | `S/dispatcher/journal.py:78-91` (resume gate); `Journal.suspend`/`resume` (no production caller) | no: no production path suspends | the resume gate only, on a directly journaled suspension (L8m) | **A9-G25**: a build, not a rerun ("L9's Dispatcher real-owner work"). See SC-A1: on `/1` a suspended task with a blocking `HUMAN_QUESTION` can never resume (`Q/L8M-BUILD-REVIEW-8FF984A4-CLAUDE.md:82-89`, N2) | L9 (build), SC-A1 |
| #21's `PLAN_ACCEPTANCE` variant | P:1172, P:1483-1488 | as #21 | see #21 | see #21 | see #21 | A9-G11 | L9 |
| SD-103's two cases | P:974 | as group 2/3 | see above | yes | OL | A9-G2, A9-G3 | L9 |
| "§5's cases end to end" | P:975 | all of §5 | — | — | — | the whole table | L9 |
| Each Stage S item's cases from §3, once its row is settled | P:6801; P:126-149 | the cases as written in `M/cases_gl_*.py`, `M/cases_a11_model.py`, `M/cases_s2.py`, `M/cases_s3.py` | the L8 tranche owners | yes for S-1..S-7 and S-9/S-10 as built (L3, L8a-L8n). S-8's `A ≠ ∅` and adoption with a candidate fail closed until A12 (P:6823-6827) | not assessed per case. As a weak proxy, many case names are not cited by name anywhere in `T/`: `cases_gl_offer_mode` 0/21, `cases_gl_external` 0/16, `cases_gl_l4` 0/11, `cases_gl_l4b` 0/9, `cases_gl_l4m` 0/27, `cases_gl_l6` 3/21, `cases_a11_model` 8/103, `cases_s2` 3/15. Tranches cite by register row (B-G*, C-G*) instead, so this proves no gap | **A9-G26**: no case-to-test index exists for the Stage S cases. L9 needs one, at the real-owner level, before claiming "each Stage S item's cases". **A9-G27**: S-8's cases stay failing closed (A12) and must be reported unexecuted with that owner | L9 (index); other: A12 (S-8) |
| Group 7 (cutover discriminators needing an integrating admission) | P:6799; Phase G plan §5.3 group 7, step 12 (`workplans/active/SSDS-8.0-G2-PHASE-G-PLAN.md:55,165`) | Phase G §4 | step 7b's owners | no (7b unbuilt) | — | overlap only: survey B / step 7b | 7b |
| The `CHECK_EXECUTION` producer | P:961, P:6842 | §14.1, §14.5 | — | no | — | not L9's: L5 took it or L10 discloses it. Noted because §6 lists it next to the L9 line | other: L5/L10 |

Gap **A9-G1**, the reading: L9's detailing has to state that a "real-owner rerun" means the production function
through its production entrypoint on a scratch or fixture ledger, with the CLI composition root still observe-only
(R109, F1, C3). Every case must also be reported unexecuted on a real ledger, with F1, C3 and R109 as its owners.
Without that statement, DS-001 ("fixtures alone qualify only mechanical properties") and §5's "at their real owners"
leave the acceptance bar ambiguous.

## Proposed grouping of L9's rerun work (in order)

1. **L9a: the reading and the index.**
   - Covers A9-G1, A9-G23 and A9-G26.
   - State the scratch real-owner reading and define "full Admission continuations" and "integrated-result reviews"
     (A9-G14).
   - Build the case-to-test index for §5 and the settled Stage S cases, citing each expected value.
   - No code. It fixes what every later part must show.
2. **L9b: groups 2, 3 and 5 at Admission.**
   - Covers A9-G2 to A9-G5 and A9-G20.
   - An integration admitted with a known agent author unblocks chain class and `unknown_lineage_owner_agent`.
   - Add route 3 and the transformation-review form, and S5 §8's whole REQ with `fail`.
   - Needs only L7e's harness. SC-A2's answer must come first for route 3's ordering.
3. **L9c: PEM at Admission and the interface.**
   - Covers A9-G6 to A9-G13 and #9's reading.
   - First name an owner for A9-G7.
   - Then rerun #1-#4, #6-#8, #10-#12, #15, #18-#23, #21's `PLAN_ACCEPTANCE` variant with readiness, and C7 through
     the real Admission, using a scratch genesis that pins the reader.
   - Finish with #24's whole-ledger replay, caches discarded.
4. **L9d: group 4 and the fence trajectories on the real publisher.**
   - Covers A9-G15 to A9-G19, A9-G21 and A9-G22.
   - Re-application onto `F_k`, including the `OVERTAKEN` form; D1/D2 re-gating; 730490d's fence form;
     `NOT_SETTLED`'s full set with `X'`, checking the sibling-frame reading first; the kept-fence budget and
     elsewhere routes; the no-second-task trajectory through `schedule.issuable`.
5. **L9e: Dispatcher wiring.**
   - Covers A9-G24 and A9-G25.
   - Wire `serve` to submit, on scratch only. Build the suspension trigger, re-suspension and the new attempt.
   - These are builds, not reruns, so each needs its own detailing and check. SC-A1 must be settled first.
   - Then rerun §5's integrating cases through `serve`'s submitter where that changes the owner.
6. **Hand-back to 7b (survey B).** Group 7 runs after 7b is built.
   - L10 discloses every row that stays unexecuted on a real ledger (F1, C3, R109) and S-8's cases (A12).

## Candidate SERIOUS CHALLENGEs (not resolved)

- **SC-A1, SD-218's suspension trigger against R30/R82.**
  - SD-218 sends the suspension trigger to L9.
  - The resume gate built at L8m applies `resumption_blockers` on every system (`S/dispatcher/journal.py:78-91`).
  - On `/1`, and so on every real ledger, a blocking `HUMAN_QUESTION`'s attention is a blocker, but R30/R82 refuse
    every `HUMAN_DECISION` that could answer it (`Q/L8M-BUILD-REVIEW-8FF984A4-CLAUDE.md:82-89`).
  - Building the trigger on every system as Manual §15.3 states it ("any blocking report suspends the raising task")
    would therefore suspend tasks that can never resume. SD-212's resumption clause would be unrealizable there.
  - The accepted decisions (SD-218 placing it in L9, R30/R82's refusals, §15.3) look jointly unrealizable on `/1`.
  - Earliest owner: L9's detailing of R189, under SD-218, then the stakeholder. A `/3`-only trigger or a widened R30
    would each be a decision.
- **SC-A2, SD-185's open route-3 question for transformation reviews.**
  - SD-185 narrowed §5.10 (d) route 3 (relief only from a later position) for `PLAN_ACCEPTANCE` only.
  - Whether transformation `REVIEW` and `CONFORMANCE` need the same rule was left as a question in the SD-120 batch
    (`Q/STAKEHOLDER-DECISION-…:1316-1322`).
  - S1 `policy_names_resolver`'s expected route set includes "3:relief-by-owner" with no order condition
    (`M/cases.py:131-135`), and `relieved_on` applies no order outside plan acceptances (`S/derivation/judgment.py:363-380`).
  - L9's route-3 rerun on a transformation review therefore has no settled expected value for a relief at an earlier
    position. If the batch adopts the order rule, both the case and the code change.
  - Earliest owner: the SD-120 Manual clarification batch, which is the stakeholder's.

Not raised as challenges: A9-G5, A9-G10, the stale P:1430-1433 note and A9-G14. These are plan text that disagrees
with tests or with itself. Their owner is L9's detailing or the plan revision. A9-G7 is an allocation gap; its owner
is L9's detailing.

## Required answers

**Report your material findings, including from any tools or agents you launched, or state that you have none.**
- I found 27 gaps, A9-G1 to A9-G27, listed above.
- Three may be findings against plan text or code:
  - A9-G7: #5's and #16's integration parts have no owner, and a stale HAS at integration may read
    `CONFORMANCE_FAILED`.
  - A9-G18: `unsettled_fences` may miss sibling rebase frames `X'_m`.
  - A9-G14: §6's template-5 line is stale.
- Plan claims not realized in tests:
  - A9-G5: P:1255 and P:1308 say group 3's transformation-review form and group 5 with `tr` run in
    `test_phase_f_step12`; they do not.
  - A9-G10: #13 is tested over three requests, not "across the Admission tests' requests".
  - P:1430-1433 is a stale note.
  - P:8722 records 362af9f N6 as covered, but the `OVERTAKEN` form is untested.
- Possible text findings: the `workflow.py:1534-1535` comment, and A10's line 314 labelling A10-R4 as "case 21" where
  §7 numbers it 24.
- A9-G9: #8's root differs between this branch and the l2a fixture.
- Two candidate SERIOUS CHALLENGEs: SC-A1 and SC-A2.
- The two Explore agents' findings are folded in above. I re-checked these claims myself against the code and
  records: the sibling-frame claim, the `workflow.py` comment, the l3b/step12 group 5 sets, P:1308, the l7e and
  l7f_contract template 5 tests, `_waits`/`conformance_codes`, and the agents' line citations for `relieved_on` and
  `_adjudication_eligible`. I did not re-check every other line citation of theirs.

**Did your work, including any tools or agents you launched, produce, run or review realized results or prepare gate
evidence? If so, give your null envelope: what you examined and what material areas you did not.**
- Yes, I ran existing committed tests read-only:
  - `test_gate_lift_l3d`, `test_gate_lift_l3b` and `test_judgment`: 81 tests, OK.
  - `test_gate_lift_l7e`, `test_gate_lift_l6e_assembled`, `test_phase_f_step12` and `test_gate_lift_l2e`: result
    recorded below.
- These runs show only that the committed tests pass at 50a8b284. They are not L9 evidence and prepare no gate
  evidence.
- Examined: the plan's §3, §4 rows, §5 and §6, and its L2, L3, L4, L6 and L7 passages located by grep; A10 §7 and
  §10; the cited review records and model case definitions (read, not run); the owner code named above; and the test
  modules cited.
- Not examined:
  - the full 9000-line plan;
  - every Stage S case's coverage. Only a name-citation proxy was used, which proves nothing.
  - L8a-L8n tranche receipts case by case;
  - the Manual and catalogue text directly. I relied on the plan's and records' quotations of them.
  - every test module's content;
  - any real ledger;
  - the models' executable behaviour;
  - step 7b and group 7.
- The agents could not run tests (no interpreter at the time). Their coverage claims come from reading code.

**Did your work, including any tools or agents you launched, evaluate more than one analysis, pipeline, preprocessing,
model or parameter variant, including changes made after seeing results, even bug fixes? If so, give count and kind,
selection criterion and data including held-out reuse, and lineage including delegated or resumed work, without
double-counting overlapping trials; where earlier history is unavailable, a known lower bound, unknown interval and
claim limit.**
- No. There was one read-only survey, with two delegated read-only Explore agents covering disjoint scopes (PEM
  rows; group 4-5 rows).
- No variant was compared, nothing was selected on results, and no code or test was changed.
- The only post-result step: after the interpreter became available I ran committed tests once per module set. No
  rerun or selection followed from what they showed.

Recorded result of the second run: `test_gate_lift_l7e`, `test_gate_lift_l6e_assembled`, `test_phase_f_step12`, `test_gate_lift_l2e`: 127 tests, OK.
