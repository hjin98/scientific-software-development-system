"""Gate-lift plan L3c: the kinds co-submitted with a result (plan §4.3; C6, SD-154; R22; C8, SD-156).

Through the real Admission, on ``PlanLedger``: a fixture ledger whose plan is accepted by a ``PLAN_ACCEPTANCE`` that
Admission itself admits, so an item obligation exists, with a designated runner and the Dispatcher's issue key.
- ``PLAN_ACCEPTANCE``: step 2's references (a plan the head holds, its objective and its items at their head
  revisions), step 3's independence from the item revisions' authors through ``nonind`` (C6's fail-closed default
  is met: ``nonind`` classifies it), its supersession ``SCHEMA_UNSUPPORTED`` (SD-103);
- the known deviation resolved: an item obligation's result is admitted and the item moves on to its review;
- F36 under R24: an envelope naming its item at a revision not current keeps ``OBLIGATION_CONTRACT_STALE``, the
  request's never-lost records salvaged;
- a ``REVIEW`` of a transformation, in ``X``'s frame, admitted with its reviewer's result, and refused
  ``REF_TRANSFORMATION`` while ``X`` is unfixed;
- a designated runner's ``CHECK_EXECUTION`` (R22): frame, candidate, obligation, ``(template, params)``, actor and
  salvage; conformance tells two parameter sets apart;
- C8: an ``AMEND`` without its plan change is refused ``OBLIGATION_PLAN_CHANGE_MISSING``; with it, it passes.

Expected values come from the plan's C6, C8 and R22 texts, catalogue §8.3 steps 2-3 and 7, §11.2 and §14.1, never
from the code under test.
"""

from __future__ import annotations

import textwrap
import unittest
from unittest import mock

from ssds.admission.engine import Admission
from ssds.admission.genesis import admit_genesis, prepare_genesis
from ssds.admission.request import request_message
from ssds.derivation import Workflow, derive
from ssds.derivation.workflow import READY
from ssds.ledger.read import read_chain, transformation_id, with_id

from ._fixtures import RESERVED_LEAVES, commit, git, record, sshsig
from .test_admission_requests import RequestFixture, finding
from .test_admission_genesis import GenesisFixture
from .test_lint import FILES, MANIFEST, item_block, plan_text
from .test_phase_f_step9a import RunnerKey

REF = {"store": "HOME", "digest": "sha256:" + "c" * 64, "media_type": "text/markdown"}
ITEM_SLOTS = {"claims": [{"claim": REF}], "unverified_assumptions": {"none": "NONE_MADE"},
              "deviations": {"none": "NONE_MADE"}}
MUTATION = "OBLIGATION.mutation_strength"
SECONDARY = f'[ {{ check = "{MUTATION}", params = {{ threshold = 1 }} }}, {{ check = "BOUNDARY.write_scope" }} ]'
BLOCK = item_block(kind="DOCUMENT", write_scope='["records.md"]', affected='["records.md"]', o1_verifier='"REVIEW"',
                   secondary=SECONDARY, dependencies="{}")
#: an item with no runner check: its result is clean at admission and its review is derived at once
PLAIN = item_block(kind="DOCUMENT", write_scope='["records.md"]', affected='["records.md"]', o1_verifier='"REVIEW"',
                   secondary="[]", dependencies="{}")
NATIVE = {"*": {"mode": "NATIVE", "ruleset": "ssds-rules/1"}}


class PlanLedger(RequestFixture):
    """A real Admission ledger: test_lint's plan, every subject ``NATIVE``, a designated runner class ``ci``."""

    BLOCK = PLAIN
    EXTRA_UNITS = ""
    EXTRA_FILES: dict = {}
    MODES = NATIVE

    def extra_policy(self) -> str:
        return ""

    def setUp(self) -> None:
        GenesisFixture.setUp(self)
        self.runner = RunnerKey()
        for gone in ("guide.md", "src/tool.py"):
            (self.product / gone).unlink()
        manifest = "schema = 1\n" + textwrap.dedent(MANIFEST) + self.EXTRA_UNITS + "".join(RESERVED_LEAVES.values())
        files = {**FILES, **self.EXTRA_FILES, "plans/work.md": plan_text(self.BLOCK), ".ssds/manifest.toml": manifest,
                 ".ssds/policy.toml": (f'schema = 1\n[runners.ci]\nkind = "DISPATCHER"\nkeys = ["{self.runner.key_id}"]\n'
                                       'attributes = []\nobserves_outside_reads = true\n' + self.extra_policy())}
        for path, text in files.items():
            (self.product / path).parent.mkdir(parents=True, exist_ok=True)
            (self.product / path).write_text(text)
        self.baseline = commit(self.product, "the plan fixture")
        with mock.patch("ssds.admission.genesis.SHADOW_MODES", ("LEGACY", "UNGOVERNED", "NATIVE")):
            prepared = prepare_genesis(self.spec(modes=self.MODES), self.home, self.trees)
            self.assertTrue(prepared.valid, prepared.problems)
            admit_genesis(self.home, "demo", sshsig(self.private, prepared.message))
        self.admission = Admission(self.home, "demo", self.trees, product=self.product)
        self.issuer = self.register_issue_key()
        self.lifecycle("REGISTER", self.runner.trust_root())
        self.branches = 0

    # -- the ledger ---------------------------------------------------------------------------------------

    def derive(self):
        return derive(read_chain(self.home.ledger_repository("demo"), "demo"), self.trees)

    def w(self) -> Workflow:
        return Workflow(self.derive())

    def by_human(self, *records, attest: bool = True):
        if attest:  # §5.10 (f): a human judging content of unknown authorship attests non-authorship
            records = list(records) + [record("NON_AUTHORSHIP_ATTESTATION", target={"record": r["id"]}, outcome="NOT_AUTHOR",
                                              actor=self.human()) for r in records if r["kind"] == "PLAN_ACCEPTANCE"]
        req = self.request(list(records), base_position=len(self.entries()) - 1)
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        return self.admit(req)

    def by_runner(self, *records):
        return self.admit(self.runner.sign(self.request(list(records), base_position=len(self.entries()) - 1)))

    def plan_acceptance(self, outcome="ACCEPTED", objective=None, items=None, units=("plan.work",), supersedes=()):
        s = self.derive().s
        objective = objective or {"unit": "plan.work.objective", "rev": s.view.rev("plan.work.objective")}
        items = [{"unit": "plan.work.item", "rev": s.view.rev("plan.work.item")}] if items is None else items
        return record("PLAN_ACCEPTANCE", target={"units": list(units)}, outcome=outcome, actor=self.human(),
                      basis=[{"mode": "content", "target": e, "class": "PLAN_CONTROL"} for e in [objective, *items]],
                      fields={"objective": objective, "items": items}, supersedes=list(supersedes))

    def accept_plan(self) -> dict:
        acceptance = self.plan_acceptance()
        decision = self.by_human(acceptance)
        self.assertEqual((decision.decision, decision.refused), ("ACCEPT", ()), decision)
        return acceptance

    def item_obligation(self):
        (item,) = self.w().items.all
        return item.obligation

    def issue_for(self, o, contract=None, route="HARNESS"):
        head = len(self.entries()) - 1
        self.branches += 1
        issued = self.issuer.issue(task_id=f"t-{self.branches}-{o.kind}", obligation_id=o.id, role=o.holder,
                                   contract_revision=contract or self.w().contract_revision(o),
                                   governs={"mode": "NATIVE", "ruleset": "ssds-rules/1"}, route=route,
                                   issued_at_position=head)
        self.issued = [*getattr(self, "issued", []), issued]
        return issued

    def candidate(self, files: dict[str, str]) -> str:
        self.branches += 1
        git(self.product, "checkout", "-q", "-b", f"work-{self.branches}")
        for path, text in files.items():
            (self.product / path).parent.mkdir(parents=True, exist_ok=True)
            (self.product / path).write_text(text)
        cand = commit(self.product, f"candidate {self.branches}")
        git(self.product, "checkout", "-q", "-")
        return cand

    def submission(self, issued, files=None, slots=None) -> tuple[dict, str]:
        """The item task's result submitting a candidate, bound to its envelope (§7.1)."""

        cand = self.candidate(files or {"records.md": "# Records\nDocumented.\n"})
        head = self.head()
        x = transformation_id(head, cand)
        rec = record("TASK_RESULT", target={"task": issued.envelope["task_id"], "candidate": cand, "base": head,
                                            "transformation": x},
                     outcome="COMPLETE", frame={"transformation": x}, fields={"slots": dict(slots or ITEM_SLOTS)})
        return self.bind(with_id({**rec, "governs": {"mode": "NATIVE", "ruleset": "ssds-rules/1"}}), issued), x

    def head(self) -> str:
        return Admission.expected_head(self.entries())

    def request(self, records, **overrides) -> dict:
        return super().request(records, **{"base_commit": self.head(), **overrides})

    def admit(self, request):
        return self.admission.admit(request, self.head())  # the observed head, which a test may move

    def bind(self, rec, issued, keep_id=False, keep_actor=False):
        return super().bind(with_id({**rec, "governs": {"mode": "NATIVE", "ruleset": "ssds-rules/1"}}), issued,
                            keep_id, keep_actor)


class PlanAcceptance(PlanLedger):
    def test_an_independent_acceptance_is_admitted_and_derives_the_item(self) -> None:
        self.assertEqual(tuple(self.w().items.all), (), "no item before the plan is accepted")
        self.accept_plan()
        o = self.item_obligation()
        self.assertEqual(self.w().readiness(o).state, READY)

    def test_a_non_independent_acceptance_is_refused(self) -> None:
        acceptance = self.plan_acceptance()
        decision = self.by_human(acceptance, attest=False)  # the item revision's authorship is unknown (§5.10 (f))
        self.assertEqual(dict(decision.refused).get(acceptance["id"]), ("AUTH_ACTOR",))
        self.assertTrue(self.derive().j.nonind is not None)

    def test_references(self) -> None:
        s = self.derive().s
        stale = {"unit": "plan.work.item", "rev": "sha256:" + "0" * 64}
        objective = {"unit": "plan.work.objective", "rev": s.view.rev("plan.work.objective")}
        for name, rec in (("an item at another revision", self.plan_acceptance(items=[stale])),
                          ("no item", self.plan_acceptance(items=[])),
                          ("the objective as an item", self.plan_acceptance(items=[objective])),
                          ("another objective", self.plan_acceptance(objective={"unit": "plan.work.item",
                                                                                "rev": s.view.rev("plan.work.item")})),
                          ("a unit that is no plan", self.plan_acceptance(units=("src",))),
                          ("two plans", self.plan_acceptance(units=("plan.work", "plan.work")))):
            with self.subTest(name):
                self.assertEqual(dict(self.by_human(rec).refused).get(rec["id"]), ("REF_TARGET",))

    def test_its_supersession_is_unsupported(self) -> None:
        rejected = self.plan_acceptance("REJECTED")
        self.assertEqual(self.by_human(rejected).refused, ())
        again = self.plan_acceptance(supersedes=[rejected["id"]])
        self.assertIn("SCHEMA_UNSUPPORTED", dict(self.by_human(again).refused).get(again["id"]) or ())


class ItemResult(PlanLedger):
    def setUp(self) -> None:
        super().setUp()
        self.accept_plan()
        self.o = self.item_obligation()

    def test_the_known_deviation_is_resolved(self) -> None:
        """Phase G's known deviation: item obligations were ``READY`` while Admission refused their results."""

        issued = self.issue_for(self.o)
        result, x = self.submission(issued)
        decision = self.admit(self.signed(issued, [result]))
        self.assertEqual((decision.decision, decision.admitted), ("ACCEPT", (result["id"],)), decision)
        w = self.w()
        self.assertIn(x, w.s.submissions)
        reviews = [o for o in w.obligations if o.kind == "REVIEW" and o.target.get("transformation") == x]
        self.assertEqual(len(reviews), 1, "the item moves on: REVIEW(X) is derived")
        self.assertIsNotNone(w.items.all[0].pending, "the candidate is pending its review")

    def test_f36_under_r24_keeps_the_stale_contract_refusal(self) -> None:
        stale = {"unit": "plan.work.item", "rev": "sha256:" + "0" * 64}  # its own item, at a revision not current
        issued = self.issue_for(self.o, contract=stale)
        result, _ = self.submission(issued)
        report = self.bind(finding(units=("records",), note="kept"), issued)
        decision = self.admit(self.signed(issued, [result, report]))
        self.assertEqual(dict(decision.refused).get(result["id"]), ("OBLIGATION_CONTRACT_STALE",))
        self.assertIn(report["id"], decision.admitted, "the never-lost records are salvaged (F31)")
        other = self.issue_for(self.o, contract={"unit": "plan.work.objective", "rev": stale["rev"]})
        decision = self.admit(self.signed(other, [self.bind(finding(units=("records",), note="x"), other)]))
        self.assertIn("AUTH_ENVELOPE", decision.reasons, "another unit: R24")

    def test_a_review_of_x_with_its_result(self) -> None:
        from ._scenario import content

        issued = self.issue_for(self.o)
        result, x = self.submission(issued)
        unfixed = self.issue_for(self.o)
        early = self.bind(record("REVIEW", target={"transformation": x}, outcome="PASS", frame={"transformation": x}),
                          unfixed)
        self.assertEqual(dict(self.admit(self.signed(unfixed, [early])).refused).get(early["id"]),
                         ("REF_TRANSFORMATION",), "X is unfixed")
        self.admit(self.signed(issued, [result]))
        (review_o,) = [o for o in self.w().obligations if o.kind == "REVIEW" and o.target.get("transformation") == x]
        reviewer = self.issue_for(review_o)
        cand = result["target"]["candidate"]
        rev = self.trees(cand) and self.derive().s.h.view(len(self.entries()) - 1).rev("plan.work.item")
        from ._fixtures import view
        from ssds.derivation.frames import transformation_of
        candidate_view = view(self.trees(transformation_of(self.derive().s, x).candidate))
        verdict = self.bind(record("REVIEW", target={"transformation": x}, outcome="PASS", frame={"transformation": x},
                                   # SD-244 row 3: preserve this test's result/member boundary with a covering PASS.
                                   basis=[content("plan.work.item", rev), content("records", candidate_view.rev("records"))]), reviewer)
        own = self.bind(record("TASK_RESULT", target={"task": reviewer.envelope["task_id"]}, outcome="COMPLETE",
                               fields={"slots": {"claims": [{"claim": REF}], "findings": {"none": "NONE_FOUND"}}}),
                        reviewer)
        decision = self.admit(self.signed(reviewer, [verdict, own]))
        self.assertEqual((decision.decision, set(decision.admitted)), ("ACCEPT", {verdict["id"], own["id"]}), decision)


class CheckExecution(PlanLedger):
    BLOCK = BLOCK  # each obligation names mutation_strength with threshold 1

    def setUp(self) -> None:
        super().setUp()
        self.accept_plan()
        issued = self.issue_for(self.item_obligation())
        self.result, self.x = self.submission(issued)
        self.assertEqual(self.admit(self.signed(issued, [self.result])).decision, "ACCEPT")
        self.cand = self.result["target"]["candidate"]

    def check(self, outcome="CLEAN", obligation="o1", template=MUTATION, params=None, candidate=None, actor=None,
              frame=None):
        fields = {"template": template, **({"params": params} if params is not None else {})}
        return record("CHECK_EXECUTION", target={"obligation": obligation, "candidate": candidate or self.cand},
                      outcome=outcome, fields=fields, frame=frame or {"transformation": self.x},
                      actor=actor or f"machinery:runner-ci@{self.runner.key_id}", actor_class="MACHINERY")

    def test_a_designated_runners_check_of_a_named_check_is_admitted(self) -> None:
        rec = self.check(params={"threshold": 1})
        decision = self.by_runner(rec)
        self.assertEqual((decision.decision, decision.admitted), ("ACCEPT", (rec["id"],)), decision)
        hits = {h.cls for h in self.w().conformance(self.result["id"]).hits if h.template == MUTATION and h.obligation == "o1"}
        self.assertEqual(hits, {"CLEAN"}, "conformance reads the observation of that check")

    def test_each_reference_is_checked(self) -> None:
        for name, rec in (("other parameters", self.check(params={"threshold": 2})),
                          ("no parameters", self.check()),
                          ("another obligation", self.check(obligation="o9", params={"threshold": 1})),
                          ("a check the obligation does not name", self.check(template="OBLIGATION.no_new_stubs")),
                          ("a check derivation computes", self.check(template="BOUNDARY.write_scope")),
                          ("another candidate", self.check(params={"threshold": 1}, candidate="0" * 40))):
            with self.subTest(name):
                self.assertEqual(dict(self.by_runner(rec).refused).get(rec["id"]), ("REF_TARGET",))
        unfixed = self.check(params={"threshold": 1}, frame={"transformation": "sha256:" + "7" * 64})
        self.assertEqual(dict(self.by_runner(unfixed).refused).get(unfixed["id"]), ("REF_TRANSFORMATION",))

    def test_only_a_designated_runner(self) -> None:
        stranger = RunnerKey()
        self.lifecycle("REGISTER", stranger.trust_root())
        rec = self.check(params={"threshold": 1}, actor=f"machinery:other@{stranger.key_id}")
        decision = self.admit(stranger.sign(self.request([rec], base_position=len(self.entries()) - 1)))
        self.assertEqual(dict(decision.refused).get(rec["id"]), ("AUTH_ACTOR",), decision)

    def test_a_violation_is_salvaged(self) -> None:
        violation = self.check("VIOLATION", params={"threshold": 1})
        stray = self.check(params={"threshold": 1}, obligation="o9")
        decision = self.by_runner(violation, stray)
        self.assertEqual(decision.decision, "REJECT")
        self.assertIn(violation["id"], decision.admitted, "a designated runner's observation is never lost")
        hits = {h.cls for h in self.w().conformance(self.result["id"]).hits if h.template == MUTATION and h.obligation == "o1"}
        self.assertNotIn("CLEAN", hits)


class Parameters(unittest.TestCase):
    """SD-79 at the conformance owner: two parameter sets of one template are two checks."""

    def test_an_observation_matches_its_parameters(self) -> None:
        from ._scenario import Scenario
        from .test_conformance import submit

        block = item_block(secondary=f'[ {{ check = "{MUTATION}", params = {{ threshold = 1 }} }} ]', o1_verifier='"REVIEW"')
        sc = Scenario(MANIFEST, {**FILES, "plans/work.md": plan_text(block)})
        from .test_routes import Flow

        Flow.accept_plan(type("F", (), {"sc": sc})())
        _, cand, result = submit(sc, {"src/solver.py": "def step():\n    return 2\n"})
        for params, expected in (({"threshold": 2}, {"INCOMPLETE"}), (None, {"INCOMPLETE"}), ({"threshold": 1}, {"CLEAN"})):
            fields = {"template": MUTATION, **({"params": params} if params is not None else {})}
            sc.admit(with_id(record("CHECK_EXECUTION", target={"obligation": "o1", "candidate": cand}, outcome="CLEAN",
                                    actor="machinery:runner-ci@ed25519:test", actor_class="MACHINERY", fields=fields,
                                    frame={"transformation": result["target"]["transformation"]})))
            w = Workflow(sc.derive())
            hits = {h.cls for h in w.conformance(result["id"]).hits if h.template == MUTATION and h.obligation == "o1"}
            self.assertEqual(hits, expected, params)


class PlanChange(unittest.TestCase):
    """C8 (SD-156) at the legality owner: an ``AMEND`` integrates its plan change in the same request; tightened by
    gate-lift plan R119 (L7f): the request's ``candidates`` is exactly that result's candidate."""

    def test_an_amend_needs_its_plan_change(self) -> None:
        from ssds.admission.currency import Currency
        from ssds.admission.legality import Legality
        from ssds.derivation import trial

        from ._fixtures import admission_body, chain_of, tree
        from ._scenario import fresh
        from .test_partition import PRINCIPAL, PartFlow
        from .test_phase_f_step5b_iii import partition

        f = PartFlow()
        f.spend(f.item().obligation)
        decision = f.budget_decision(f.item())
        rec, _ = partition(f, decision.id, [])
        amend = with_id({**rec, "outcome": "AMEND", "refs": []})
        sc = f.sc
        head = sc.derive()

        def codes(*with_, candidates=None):
            entry = admission_body(sc.position, sc.head, sc.head, records=[amend, *with_])
            tried = trial(chain_of("demo", sc.entries, sc.objects), sc.trees.__getitem__, entry, None)
            legality = Legality(head, Currency(head).locate)
            legality.candidates = candidates  # the request's (R119)
            return legality.codes(amend, tried)

        def result(files, task="coord-x"):
            cand = sc.add_tree(tree(dict(sc.files, **files), sc.manifest))
            x = transformation_id(sc.head, cand)
            r = record("TASK_RESULT", target={"task": task, "candidate": cand, "base": sc.head, "transformation": x},
                       outcome="COMPLETE", actor=PRINCIPAL, actor_class="AGENT", frame={"transformation": x},
                       fields={"slots": {"claims": [{"claim": REF}]}})
            r["binding"] = fresh(PRINCIPAL, task, obligation=decision.id)
            return with_id(r)

        plan = sc.files["plans/work.md"] + "\nAmended.\n"
        # with no result of its task, C11 (SD-159, R9) refuses it too, beside C8 (§8.4: one code per failed check)
        self.assertEqual(codes(), {"OBLIGATION_RESULT_MISSING", "OBLIGATION_PLAN_CHANGE_MISSING"}, "no result")
        self.assertEqual(codes(result({"records.md": "# Records 2\n"})), {"OBLIGATION_PLAN_CHANGE_MISSING"},
                         "a candidate writing no plan unit")
        self.assertEqual(codes(result({"plans/work.md": plan}, task="another")),
                         {"OBLIGATION_RESULT_MISSING", "OBLIGATION_PLAN_CHANGE_MISSING"}, "another task's result")
        changed = result({"plans/work.md": plan})
        self.assertEqual(codes(changed), {"OBLIGATION_PLAN_CHANGE_MISSING"},
                         "R119: a request without candidates carries no integrable plan change")
        self.assertEqual(codes(changed, candidates=("c" * 40,)), {"OBLIGATION_PLAN_CHANGE_MISSING"},
                         "R119: another candidate")
        self.assertEqual(codes(changed, candidates=(changed["target"]["candidate"],)), set(),
                         "its plan change in the same request, its candidates exactly [C]")



class ResultAdoption(PlanLedger):
    """R32 through Admission (the check's N5): a result with a candidate whose ``A`` adopts a quarantined key's
    current delta is admitted; one naming a delta that is not current is refused ``REF_ADOPTION``."""

    def test_admitted_and_refused(self) -> None:
        from ssds.content import decl_to_json

        self.accept_plan()
        o = self.item_obligation()
        manifest = self.product / ".ssds" / "manifest.toml"
        manifest.write_text(manifest.read_text().replace('scope = [{ path = "records.md" }]',
                                                         'scope = [{ path = "records.md" }, { path = "notes.md" }]'))
        (self.product / "notes.md").write_text("notes\n")
        self.admission.absorb(self.entries(), commit(self.product, "a foreign widening"))  # ("records", "scope") in Q_n
        key = ("records", "scope")
        absorption, value = self.derive().s.current_delta(key)
        element = {"absorption": absorption, "key": list(key), "value": decl_to_json({key: value})["units"]["records"]["scope"]}
        issued = self.issue_for(o)
        cand = self.candidate({"records.md": "# Records\nDocumented.\n"})
        head = self.head()
        for adopts, expected in (([dict(element, absorption="sha256:" + "0" * 64)], ("REF_ADOPTION",)), ([element], None)):
            with self.subTest(expected=expected):
                x = transformation_id(head, cand, adopts)
                rec = record("TASK_RESULT", target={"task": issued.envelope["task_id"], "candidate": cand, "base": head,
                                                    "transformation": x, "adopts": adopts},
                             outcome="COMPLETE", frame={"transformation": x}, fields={"slots": dict(ITEM_SLOTS)})
                rec = self.bind(rec, issued)
                decision = self.admit(self.signed(issued, [rec]))
                self.assertEqual(dict(decision.refused).get(rec["id"]), expected, decision)
        self.assertIn(x, self.derive().s.submissions, "the adopting result fixes X")


if __name__ == "__main__":
    unittest.main()
