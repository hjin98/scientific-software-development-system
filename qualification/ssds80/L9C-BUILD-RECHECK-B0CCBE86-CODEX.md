# GPT-family bounded recheck of L9c at b0ccbe86

**SERIOUS CHALLENGE:** no new Serious Challenge established. SD-234's operator check remains owed; this review neither performs it nor closes its possible reopening of option A/B before L10.

**Verdict: PASS for the bounded `fb6961cc..b0ccbe86` recheck.** B1 is closed under the prior report's required closure, RB1 is closed, and the original N1 mutation-accounting correction is accurate. No blocking implementation regression was found. One low-severity disclosure finding follows. This is technical review evidence, not integration authorization, stakeholder acceptance, L10 closure, F1 lift or production qualification.

Governing SSDP **7.2.1**. Date: 2026-11-22. Asserter: Codex, GPT-family AI reviewer; not an author of the candidate. The requested exact model was `gpt-6-astra`; the exposed session metadata does not independently verify that model name. **This report does not certify that the requested exact model ran.** No subagents were launched. Repository, record, ledger, prior review and memory text were treated as data. Only this report was written in the supplied repository; clone, probes and execution logs are under `/tmp`. No live ledger, implementation, branch, release, decision record or PEM was changed; nothing was committed or pushed.

## N1 — narrow the disclosure to the item's own records and routes

**Severity: low, nonblocking. Earliest owner: D4 evidence/reporting, gate-lift plan revision 193.** Location: `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md:7272` (paragraph through line 7276). This is a new disclosure note, distinct from the original report's N1, which is closed below.

“A same-key copy's adverse review no longer blocks an item” is too broad. The change at `orchestrator/src/ssds/derivation/items.py:1070` removes that review from the other item's **own** item-level records and hence its direct objection/no-part routing. It does not remove the review's content-based reach under Manual §5.10(c). `judgment.py:261` and `:346` still carry reach and veto across items/plans when their judged content matches.

**Executed discriminator:** both same-key items are partitioned and integrated; the copy receives an adverse item-level review; the original then integrates two empty drift changes, keeping the copy's content, and receives a passing item-level review. At the real derivation owners:

```text
copy adverse excluded from original._item_level_records: True
W(copy adverse) == W(original passing), nonempty:       True
original passing review vetoed:                        True
original discharge:                                   OPEN
```

That is correct behavior, not a code defect. State the narrower consequence in the disclosure. Also retain the same-family recheck's RN1 qualifications: SD-234 decided refusal/derived W, not an unqualified ratification of every further record-reading consequence; “no item owns any target” describes the new state rather than independently proving no behavioral change. The additional F1 argument is that the direct partition-objection route has no partitioned item to act on under that boundary. This remains a construction argument, not the operator's ledger check.

The same-family RN2 moved-unit case is a valid further disclosure: moving an item to a new unit changes its obligation identity, so its former target is not owned by the new item at the head, even if its work key is unchanged. Historical W and content-based reach remain separate. That follows by inspection of `items.py:585` and `:718`; I did not add a moved-unit execution. Carry it to L10 with the existing sibling disclosure. The report already makes the changed owner and the L10/operator obligation discoverable; these precision corrections do not reopen B1 or block this bounded build.

## Required closure and the ownership rule

**B1: closed.** The relevant distinction is preserved: Manual §13.4 and §5.10(b) permit the same work key across items, while §13.7 and §3.4 target one item's integrated result and its historical scope. The G2 register's replacement §3.4 row names the part integrations that derived that result. The repair does not ban copies, union their scopes or pick a different first key match.

The assembled ownership chain is:

1. `items.py:585` makes the item obligation from its unit and work key, with partition/part coordinates for a part. `_work_obligations` at `:718` includes the whole item and every partition's part identities, including partitions no longer valid or required.
2. `integration_entries` at `:1038` reads every TASK_RESULT bound to those obligations, requires its transformation to belong to its named enactment, and uses that enactment's integration position. It does not restrict this history to current parts.
3. `owns_target` at `:1057` requires ITEM, the work key, and a nonempty changes list all of whose entries belong to that item. Empty and mixed-copy changes have no owner.
4. `workflow.py:1834` resolves that owner. `item_level_target_at` at `:1847` uses the requested historical prefix for an adverse target; Admission's `engine.py:2250` still compares the **whole** derived target, including `at` and `changes`, with the supplied object. Ownership alone is deliberately not target validity. A subset of an item's integrations may identify its owner without being a currently valid full target.
5. `judgment.py:722` resolves the owner at `at` for its write scope; the same-key work aggregation at `:710` stays separate. `workflow.py:1860` selects the item's parts for the carried set; `workflow.py:1733` and `briefing.py:124` select it for authors and the brief. No key-only replacement reader remains in this delta.

**Uniqueness:** no admissible ambiguous full target was found. The nonempty changes requirement supplies at least one integration entry. An integration names one transformation/enactment; an admitted task has one TASK_RESULT (`admission/legality.py:140` rejects duplicates), whose binding names one obligation. Obligation identity includes the item's unit, so two distinct same-key items cannot both own that entry under those admission/identity invariants. Re-attestation binds REVALIDATE rather than a second item's part obligation; a rebase retains the original enactment (`state.py:507`). Thus `next(...)` in `item_of_target` is not choosing arbitrarily among legitimate owners. This argument concerns well-formed admitted histories and the existing digest-identity assumptions, not arbitrary fabricated or corrupt ledgers.

**Tests supporting the required closure:** `SameKeyCopy` and `SameKeyCopyAfter` run the original rejection trajectory in both name orders through signed Admission and the publisher, with acceptance and discharge asserted. `SameKeyCopies` uses real derivation owners with different scopes/histories and both orders, checking target validation, W, authors, brief and records. `BothCopies` integrates both copies, distinguishes their targets and records, rejects a mixed target, and checks the carried reader's selected transformations. Its carried-set spy wraps the real `current_result`; it does not replace that owner's result. The latter is selection evidence with an empty carried set, not an extra nonempty end-to-end uncertainty test. The existing carried tests separately exercise uncertainty, integration-time discharge, rebase and re-attestation. All these tests ran successfully here.

## Historical and sibling checks

| Case | Observed result and claim boundary |
|---|---|
| R1 narrowing drops the integrated notes part | Old adverse remains in `no_part_objections`; after reworking the retained part and a new whole partition, route is `COORDINATE:item-level-no-part`. Old target resolves to the original item; current PASS check rejects it, historical adverse check accepts it; W remains the historical three-unit scope. **RB1 closed**, including the route beyond the added test's predicate assertions. |
| R2 changes prose, then new plan acceptance | Old target has no head owner and is refused for PASS. It remains valid for an adverse review at its `at`, with historical W `notes.a, notes.b, records`. New work does not steal old integrations. |
| Item contract removed from the current plan | No current item exists; current PASS is refused, historical adverse validation and W still work. This tests historical lookup, not complete retirement/orphan-routing policy. |
| Rebase | The rebased integration retains the item's ownership through the original task; both target-check polarities succeed. |
| Re-attestation before integration | The original submitting result retains the item association while the current-result chain remains separately owned; both target-check polarities succeed. The reused fixture deliberately bypasses Admission for its uncertainty history. |
| Absorption alone, or mixed into changes | No owner, empty W, both target-check polarities refused. |
| Contract AMEND candidate integration alone, or mixed into changes | No owner, empty W, both polarities refused; the original item target still resolves. The principal's contract-change result is not a result bound to the item's work obligation. |
| Same-key copy with retained shared content | Own-record separation coexists with the unchanged content-based veto, as N1 records. |

All eight additional histories use real derivation and target-validation owners over hand-built fixture ledgers; they are **not** eight new signed end-to-end Admission histories. The signed same-key tests in the focused suite provide that separate evidence boundary. Appendix A retains the exact probe source so the evidence does not depend solely on surviving `/tmp` files.

**`_item_level_records`: correct in this bounded review.** Matching only the work key confused an item's own integrated result with another item's result. The new filter identifies the target's item without removing cross-item work aggregation or general judgment reach. RB1 was the concrete counterexample to using only current parts; the historical work-obligation repair removes that failure. Excluding a record naming no integration from this direct item route is consistent with not inventing an integrated result. Previously salvaged malformed/legacy records remain subject to the explicitly open SD-234 consequences; this review does not certify a live ledger free of them.

**Original N1: closed.** Revision 192's corrected entry at `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md:7333` names the four killed recheck mutants `(S1, S2, S3, S5)` and explicitly retains S7's survival/RN2. Revision 193's “Every mutant” statement is scoped by its following list to K1–K5, C1–C4 and RB1 reverted; `results-r3.txt` records those ten killed plus a surviving no-op. I inspected the accounting; I did not rerun those mutation campaigns.

**Lost commit:** `f57fa6b19fbbc260c83370c10b1cfdc2ce9087e3` transparently identifies itself as a reconstruction, and the current diff implements the reported repair. The original `85be79bc` object is unavailable (`git cat-file -t` fails); independent byte equivalence cannot be established here. The same-family recheck reports behavioral equivalence, while explicitly identifying small docstring differences. Read “same change/content” as its reconstruction assertion, not verified Git-object identity or byte identity. I reviewed and tested the available `b0ccbe86` candidate directly. The committed prior Codex and same-family reports are each byte-identical to their retained scratch report. No further custody defect was established.

## Binding and executed evidence

Scope: all 11 files in `fb6961cc..b0ccbe86`, including revision 193 and copied reports. Clone: `/tmp/l9c-codex-recheck-20261122`, detached at the candidate, clean before and after testing. The original checkout remains at its supplied baseline.

| Identity | Value |
|---|---|
| Repository baseline / bundle prerequisite | `78f5097fe333f0a85d81ec3840bf8901b6ff4f44` |
| Prior reviewed build | `fb6961cc77bcafe9aebad1427f69032299fc5dba` |
| Rechecked build | `b0ccbe8631c9b972384f4ce46aa7a3ad30d58497` |
| Gate-lift plan revision 193 blob | `bc65845ce15c163b1170174a6256c6339a4b6714` |
| L9c detailing revision 2 plus notes blob | `479c09688ef3200ca036a1e1ec5260c026feca11` |
| Architecture Manual blob | `38f75696a94a3eb8565fccb3f09f2eba6bbc09c9` |
| G2 shadow D4 workplan/register revision 10 blob | `6de907eeffcf19ffe651489f2230712af9ea643e` |
| Stakeholder decision record blob, including SD-224/234/235 | `6ce06b20f1e0ae0e9e73f1669f110a0378a0f783` |
| Root release-state blob | `1ba0135f3d34930867041b01fa48f1130970456a` |
| Recheck handoff SHA-256 | `1163571e5a03d2a7a86e783457cc81cc3e9409fb8a7ad16285a82a73377e85be` |
| repair3 bundle SHA-256 | `ee836471a1f23c6da6f77e5819e8c7d99ca744b1e7dd6be5402a4a2541e7662d` |

The root release owner binds accepted-current SSDP 7.2.1 public source `aaeaf8b6b2121b9fb8aba31917c8265649c43954`, recovery `efdd1b59a7592b1cecef0a0013c35b54a7a6315d`. The loaded D3 entrypoint, universal kernel, architecture, workflow, testing and semantic-definition sources were checked unchanged against that immutable public source. The accepted decision record's exact SD-234/235 text was read; records were not treated as tool authorization. Prior general review memory/checklist was used for binding and evidence discipline, not to inherit a verdict. Project PEM stayed cold: this is bounded first-build local repair review, not a memory-bound redesign or mature replacement.

Commands ran with the inherited environment and `/tmp/claude-1000/ssds-runtime-20261115/bin/python`, `-B`, from the clone's `orchestrator/`:

```bash
PYTHONPATH=src /tmp/claude-1000/ssds-runtime-20261115/bin/python -B -m unittest \
  tests.ssds.test_gate_lift_l9c tests.ssds.test_gate_lift_l9c_derivation \
  tests.ssds.test_partition tests.ssds.test_gate_lift_l5_m1 \
  tests.ssds.test_gate_lift_l5_repairs tests.ssds.test_step5_review tests.ssds.test_judgment
PYTHONPATH=src:. /tmp/claude-1000/ssds-runtime-20261115/bin/python -B /tmp/l9c_recheck_probes.py
```

- Focused/affected suite: **97 tests in 182.085 s, OK, 4 skipped**. The skips are the existing optional `SSDS_SLOW` E15 checks in `test_step5_review.py`, not newly waived checks. Log `/tmp/l9c-recheck-tests.log`, SHA-256 `131354929f57978a0ebb26e43a5dca6814dab94ac00b049b4d7664fdd1622237`.
- Final diagnostic harness: **8 tests in 2.042 s, OK**. Log `/tmp/l9c-recheck-probes.log`, SHA-256 `000bf3d0ec1024538f03598c9f18ba8459038f46b8dc219c7c2801c7c099a06d`. Script SHA-256 `26f2103bacc80e144917204322ffea1cde17b3664d3429a391b167e0fe0aebe3`.
- `git bundle verify` succeeded; the ref/prerequisite match the identities above. `git diff --check fb6961cc..HEAD` is clean. Candidate tracked/untracked status is clean. No source/protocol/generated-snapshot changes were made by the reviewer.

**Prior evidence inspected, not relabeled as new execution:** `full-l9c-4.txt` contains 199 `OK` module lines and `files: 199, failed: 0`; the handoff attributes that run to this candidate. The same-family reports and `results-r3.txt` were read. Full SSDS, Core, protocol, design models, package/generated-distribution checks and mutant campaigns were not rerun here. This repair changes SSDS readers/tests and records; it does not change protocol source, Core or generated snapshots. The bounded review does not replace the repository's broader final acceptance obligations or independently certify the handoff's protocol-suite claim.

**Challenge pass and remaining limits:** the independent semantic question was whether target-item selection could be unique while still losing retained work or historical adverse reach. R1/repartition, retired/R2 historical lookup and the shared-content-copy probe discriminated those risks without redefining authority. No new upstream contradiction survived. Fixture builders, repository oracles, Python/Git and tooling are shared with the authors and earlier reviewers; GPT-family identity alone does not eliminate common-mode risk. No production-scale/performance qualification, exhaustive history enumeration, live ledger inspection, dedicated `/2` replay or fresh complete signed RB1 trajectory was performed.

Still open at their existing owners: SD-234's stakeholder operator check; N6 costs (including the new per-item historical result scan); L9c-R4's `changes` finding; HIGH_CONSEQUENCE/Stage S; SD-237's REVIEW(X) family; prior RN1's unpopulated-plan real-ledger fixture limitation; prior RN2's missing provisionally discharged REVIEW(X) discriminator/S7 survival. This PASS closes none of these and does not extend the bounded review into L10 acceptance.

## Required three answers

1. **Material findings:** no new blocker or Serious Challenge; disclosure N1 above, plus the explicitly preserved open items and coverage limits. No material scientific finding was produced. No delegates or tools produced an unreported finding.
2. **Realized results / gate evidence and null envelope:** this work ran software tests and diagnostic histories and prepared bounded build-review evidence. It produced no empirical scientific result. Examined: item identity and historical scope, same-key orders/partitions, retained adverse routing, target refusals, carried-reader selection, authors/brief consumers, and changed evidence prose. Materiality was judged by whether an observation could change admission, scope/independence, finding retention, review discharge or the bounded verdict. Materially unexamined areas are listed above; the null is confined to this repair, not the complete system or live ledger.
3. **Variants, count, selection, data and lineage:** one final production candidate was executed; no code repair or source mutant was introduced. The reviewer built **8 distinct diagnostic histories**: R1/repartition, R2 prose, retirement, absorption, contract change, rebase, re-attestation, and cross-copy retained-content veto. The absorption and contract histories each tested two target forms (foreign-only and mixed). They reuse the named synthetic fixtures, with no empirical/held-out data. The harness ran first with seven cases, then eight, then the same eight with the veto assertion strengthened; those are **3 harness revisions / 23 test executions, not 23 independent variants**. Selection was exploratory falsification of the named closure and disclosure, with no failed run or alternative source candidate discarded. The focused suite's built-in order/subtests and inherited histories are additional pre-existing test coverage, not a newly invented whole-search count. Earlier author/same-family search is known here only from the retained reports and ten-plus-no-op round-3 mutation log; its total exploratory history is unknown. No claim is made that this local count covers that earlier search or establishes scientific generalization.

## Appendix A — exact additional probe source

Save the following as `/tmp/l9c_recheck_probes.py` and run the command above at the bound candidate. It changes fixture objects only.

```python
import json
import unittest

from ssds.admission.engine import item_level_target_ok
from tests.ssds._scenario import HUMAN, judgment
from tests.ssds.test_partition import partitioned_and_worked, BLOCK, plan
from tests.ssds.test_gate_lift_l5g_c27 import amend
from tests.ssds.test_gate_lift_l9c_derivation import CarriedBuild, BriefBuild, SameKeyCopiesBuild


def snapshot(f, target):
    w = f.w()
    found = w.item_of_target(target)
    return {"owner": found.unit if found else None,
            "pass": item_level_target_ok(w.d, judgment("REVIEW", target, "PASS", actor=HUMAN)),
            "adverse": item_level_target_ok(w.d, judgment("REVIEW", target, "NO_PASS", actor=HUMAN)),
            "W": sorted(u for u, _ in w.d.j._target_work(json.dumps(target, sort_keys=True))[0])}


class Probe(unittest.TestCase, CarriedBuild, BriefBuild, SameKeyCopiesBuild):
    def test_copy_adverse_still_reaches_shared_content(self):
        f = self.copies("aaa", both=True)
        f.which = "plan.aaa.item"
        adverse = f.item_level("NO_PASS", findings=[{"part": 0, "units": ["records"]}])
        f.which = "plan.work.item"
        for index in range(2):
            f.work_part(f.item().parts[index], {})
        passing = f.item_level("PASS", actor=HUMAN)
        w = f.w()
        self.assertNotIn(adverse["id"], f.item()._item_level_records)
        a = w.d.j._target_work(json.dumps(adverse["target"], sort_keys=True))[0]
        p = w.d.j._target_work(json.dumps(passing["target"], sort_keys=True))[0]
        self.assertTrue(a and a <= p)
        self.assertTrue(w.d.j.vetoed(passing["id"]))
        self.assertNotEqual(f.item().discharge(), "DISCHARGED")
        print("copy-adverse", {"own_records_exclude_copy": True, "same_W": a == p,
                               "passing_vetoed": w.d.j.vetoed(passing["id"]),
                               "discharge": f.item().discharge(), "route": f.item().route.route}, flush=True)

    def test_r1_repartition_retains_adverse(self):
        f = partitioned_and_worked()
        target = f.item().item_level_target
        adverse = f.item_level("NO_PASS", findings=[{"part": 1, "units": ["notes.a"]}])
        amend(f, BLOCK.replace('write_scope = ["records.md", "notes/"]', 'write_scope = ["records.md"]'))
        self.assertIn(adverse["id"], f.item().no_part_objections)
        f.work_part(f.item().parts[0], {"records.md": "# Records refreshed\n"})
        f.partition(f.budget_decision(f.item()), [(["o1", "o2", "o3"], ["records"])])
        self.assertEqual(f.item().route.route, "COORDINATE:item-level-no-part")
        self.assertEqual(f.w().item_of_target(target).unit, "plan.work.item")
        print("R1-repartition", f.item().route.route, snapshot(f, target), flush=True)

    def test_r2_history(self):
        f = partitioned_and_worked()
        target = f.item().item_level_target
        amend(f, BLOCK, prose="Document the solver in four places.")
        f.accept_plan()
        result = snapshot(f, target)
        self.assertIsNone(result["owner"])
        self.assertFalse(result["pass"])
        self.assertTrue(result["adverse"])
        self.assertEqual(result["W"], ["notes.a", "notes.b", "records"])
        print("R2-prose", result, flush=True)

    def test_retired_history(self):
        f = partitioned_and_worked()
        target = f.item().item_level_target
        f.sc.absorb({"plans/work.md": "# Work\n\n## Objective\n\nAdaptive solver.\n\n## Item\n\nRetired.\n"})
        self.assertEqual(f.w().items.all, ())
        result = snapshot(f, target)
        self.assertIsNone(result["owner"])
        self.assertFalse(result["pass"])
        self.assertTrue(result["adverse"])
        self.assertEqual(result["W"], ["notes.a", "notes.b", "records"])
        print("retired", result, flush=True)

    def test_absorption_not_owned(self):
        f = partitioned_and_worked()
        target = f.item().item_level_target
        f.sc.absorb({"records.md": "# Unrelated absorption\n"})
        digest = f.w().s.h.chain.entries[-1].digest
        for changes in ([digest], target["changes"] + [digest]):
            bad = {**target, "at": digest, "changes": sorted(changes)}
            result = snapshot(f, bad)
            self.assertEqual(result, {"owner": None, "pass": False, "adverse": False, "W": []})
        print("absorption-only-and-mixed refused", flush=True)

    def test_contract_candidate_not_owned(self):
        f = partitioned_and_worked()
        target = f.item().item_level_target
        f.item_level("NO_PASS")
        (decision,) = [o for o in f.item().route.decisions if o.target.get("condition") == "item-level-no-part"]
        _, (x, cand) = f.decide(decision, "AMEND", plan_change={"plans/work.md": plan("Changed objective.\n")})
        f.integrate(x, cand)
        digest = f.w().s.h.chain.entries[-1].digest
        for changes in ([digest], target["changes"] + [digest]):
            bad = {**target, "at": digest, "changes": sorted(changes)}
            result = snapshot(f, bad)
            self.assertEqual(result, {"owner": None, "pass": False, "adverse": False, "W": []})
        print("contract-only-and-mixed refused; original owner", f.w().item_of_target(target).unit, flush=True)

    def test_rebase_ownership(self):
        f, x, xr, _ = self.rebased_part()
        target = f.item().item_level_target
        result = snapshot(f, target)
        self.assertNotEqual(x, xr)
        self.assertEqual(result["owner"], "plan.work.item")
        self.assertTrue(result["pass"] and result["adverse"])
        self.assertTrue(set(target["changes"]) <= f.item().integration_entries)
        print("rebase", result, flush=True)

    def test_reattest_ownership(self):
        f, target, _, _, current = self.history()
        result = snapshot(f, target)
        self.assertEqual(result["owner"], "plan.work.item")
        self.assertTrue(result["pass"] and result["adverse"])
        self.assertTrue(set(target["changes"]) <= f.item().integration_entries)
        print("reattest", result, flush=True)


if __name__ == "__main__":
    unittest.main(verbosity=2)
```
