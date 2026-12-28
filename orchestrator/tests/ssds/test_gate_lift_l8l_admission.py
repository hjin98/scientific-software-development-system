"""Signed human offer and staged CONTRACT through Admission and Publisher."""

import json
import os
import subprocess
import sys
from dataclasses import replace
from functools import partial
from pathlib import Path
from unittest import mock

from ssds.admission.engine import shadow_boundary
from ssds.admission.genesis import admit_genesis
from ssds.admission.request import BoundaryRefused, request_message
from ssds.content import GitReadError, commit_parents, read_tree
from ssds.derivation.frames import frame_of, transformation_of
from ssds.derivation.offers import integration_offer_check
from ssds.derivation.queries import intake_object
from ssds.dispatcher.collection import CollectionRefused, Collector
from ssds.dispatcher.journal import Journal
from ssds.dispatcher.runner import Workspaces
from ssds.dispatcher.schedule import issue, would_issue
from ssds.ledger.read import L8KN_RULESET, with_id

from . import test_admission_requests as requests
from ._fixtures import git, record, sshsig
from ._scenario import attested, content, on_record
from .test_gate_lift_l7f import CLAIMS
from .test_gate_lift_l7f_contract import ContractLedger


class SignedOffer(ContractLedger):
    MODES = {"*": {"mode": "NATIVE", "ruleset": L8KN_RULESET}}

    def spec(self, **overrides):
        return super().spec(system=L8KN_RULESET, **overrides)

    def setUp(self):
        with mock.patch("tests.ssds.test_gate_lift_l3c.admit_genesis", partial(admit_genesis, fixture_ruleset=True)):
            super().setUp()

    def composed(self, set_ref=True):
        return replace(super().composed(set_ref), fixture_offers=True)

    def trees(self, identity):
        try:
            return super().trees(identity)
        except GitReadError:
            return read_tree(self.home.ledger_repository("demo"), identity)

    def issue_for(self, obligation, contract=None, route="HARNESS"):
        self.branches += 1
        issued = self.issuer.issue(
            task_id=f"t-{self.branches}-{obligation.kind}",
            obligation_id=obligation.id,
            role=obligation.holder,
            contract_revision=contract or self.wf().contract_revision(obligation),
            governs={"mode": "NATIVE", "ruleset": L8KN_RULESET},
            route=route, issued_at_position=len(self.entries()) - 1,
        )
        self.issued = [*getattr(self, "issued", []), issued]
        return issued

    def bind(self, rec, issued, keep_id=False, keep_actor=False):
        rec = with_id({**rec, "governs": issued.envelope["governs"]})
        return requests.RequestFixture.bind(self, rec, issued, keep_id, keep_actor)

    def human_request(self, records):
        request = self.request(records, base_commit=self.head(), base_position=len(self.entries()) - 1)
        request["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(request))}}
        return request

    def offered(self, files, *, stated_base=None):
        head = self.head()
        commit = self.candidate_on(head, files)
        offer = record("INTAKE_OFFER", target={"commit": commit, "base": stated_base or head}, actor=self.human())
        offer = with_id({**offer, "provenance": {"locator": "fixture:isolated-human-offer"}})
        return offer, self.put(self.human_request([offer]))

    def test_exact_copy_stages_clean_contract_and_human_review_integrates_same_x(self):
        files = self.contracted()
        base = self.head()
        offer, decision = self.offered(files)
        self.assertIn(offer["id"], decision.admitted, decision)
        self.assertEqual(self.ref(), base)
        result, record_, x, cand, issued = self.first(files, slots=CLAIMS, candidates=True)
        self.assertEqual((result.decision, result.reasons), ("ACCEPT", ()), result)
        self.assertIn(record_["id"], result.admitted)
        self.assertIsNone(self.section()["integrates"])
        s = self.state()
        frame = frame_of(s, transformation_of(s, x))
        basis = [content(unit, frame.candidate_rev(unit)) for unit in sorted(frame.changed)]
        review = record("REVIEW", target={"transformation": x}, outcome="PASS", actor=self.human(),
                        frame={"transformation": x}, basis=basis, fields={"offer_acceptance": ["plans/work.md"]})
        incomplete = with_id({**review, "fields": {}})
        refused = self.put(self.human_request(attested(incomplete)))
        self.assertEqual(dict(refused.refused)[incomplete["id"]], ("REF_REVIEW",))
        self.assertIsNotNone(self.wf().contract_pending(x))
        reviewed = self.put(self.human_request(attested(review)))
        self.assertIn(review["id"], reviewed.admitted, reviewed)
        integrated = self.put(self.integrating(issued, cand))
        self.assertEqual(integrated.decision, "ACCEPT", integrated)
        self.assertEqual(self.section()["integrates"], x)
        self.assertEqual(self.ref(), cand)

    def test_unmatched_content_keeps_clean_contract_atomic(self):
        offer, received = self.offered({"unrelated.md": "an exact blob under a different path\n"})
        self.assertIn(offer["id"], received.admitted, received)
        got, _, x, cand, _ = self.first(slots=CLAIMS, candidates=True)
        self.assertEqual(got.decision, "ACCEPT", got)
        self.assertEqual(self.section()["integrates"], x)
        self.assertEqual(self.ref(), cand)


    def test_offer_never_salvages_and_f1_still_refuses_it(self):
        base = self.head()
        offered = self.candidate_on(base, self.contracted())
        offer = record("INTAKE_OFFER", target={"commit": offered, "base": "a" * 40}, actor=self.human())
        offer = with_id({**offer, "provenance": {"locator": "fixture:isolated-human-offer"}})
        note = record("FINDING", target={"units": ["plan.work"]}, actor=self.human(),
                      fields={"materiality": "ROUTINE", "blocking": False})
        request = self.human_request([offer, note])
        bounded = replace(self.composed(), entry_policy=shadow_boundary)
        with self.assertRaises(BoundaryRefused):
            bounded.admit(request)
        got = self.put(request)
        self.assertEqual(got.decision, "REJECT", got)
        self.assertIn(note["id"], got.admitted, got)
        self.assertEqual(dict(got.refused)[offer["id"]], ("REF_BASE",))
        self.assertNotIn(offer["id"], self.state().records)
        self.assertEqual(self.head(), base)

    def test_independent_absorb_clears_only_the_exact_matching_offer(self):
        files = self.contracted()
        offer, got = self.offered(files)
        self.assertIn(offer["id"], got.admitted, got)
        target = {"offer": offer["id"]}
        basis = [on_record(offer["id"], mode="identity")]
        disposition = record("INTAKE_DISPOSITION", target=target, outcome="ABSORB", actor=self.human(), basis=basis)
        cleared = self.put(self.human_request(attested(disposition)))
        self.assertIn(disposition["id"], cleared.admitted, cleared)
        got, _, x, cand, _ = self.first(files, slots=CLAIMS, candidates=True)
        self.assertEqual(got.decision, "ACCEPT", got)
        self.assertEqual(self.section()["integrates"], x)
        self.assertEqual(self.ref(), cand)


    def test_retained_offer_is_read_after_product_object_is_gone(self):
        original_position = len(self.entries()) - 1
        offer, got = self.offered(self.contracted())
        self.assertIn(offer["id"], got.admitted)
        offered = offer["target"]["commit"]
        git(self.product, "branch", "-D", f"principal-{self.branches}")
        git(self.product, "reflog", "expire", "--expire=now", "--all")
        git(self.product, "gc", "--prune=now")
        with self.assertRaises(GitReadError):
            read_tree(self.product, offered)
        self.assertIn("plans/work.md", read_tree(self.ledger, offered))
        detail = intake_object(self.wf(), {"offer": offer["id"]})
        # This records-only admission leaves the same head at a later position.
        self.assertEqual(self.head(), offer["target"]["base"])
        self.assertGreater(len(self.entries()) - 1, original_position)
        self.assertEqual(detail["base_position"], original_position)
        got, _, x, _, _ = self.first(self.contracted(), slots=CLAIMS, candidates=True)
        self.assertEqual(got.decision, "ACCEPT", got)
        self.assertIsNone(self.section()["integrates"])
        self.assertIsNotNone(self.wf().contract_pending(x))

    def test_intake_keeps_entry_changes_that_give_no_new_blob(self):
        base = self.head()
        git(self.product, "switch", "-c", "mode-only-offer", base)
        git(self.product, "update-index", "--chmod=+x", "plans/work.md")
        git(self.product, "commit", "-m", "Change only the plan file mode")
        offered = git(self.product, "rev-parse", "HEAD").strip()
        git(self.product, "switch", "--discard-changes", "--detach", base)
        offer = record("INTAKE_OFFER", target={"commit": offered, "base": base}, actor=self.human())
        offer = with_id({**offer, "provenance": {"locator": "fixture:mode-only-offer"}})
        got = self.put(self.human_request([offer]))
        self.assertIn(offer["id"], got.admitted, got)

        detail = intake_object(self.wf(), {"offer": offer["id"]})
        self.assertEqual(detail["paths"], ["plans/work.md"])
        accepted, _, x, cand, _ = self.first(slots=CLAIMS, candidates=True)
        self.assertEqual(accepted.decision, "ACCEPT", accepted)
        self.assertEqual(self.section()["integrates"], x)
        self.assertEqual(self.ref(), cand)

    def test_late_offer_for_an_unreviewed_path_ends_the_carrier_on_merits(self):
        files = self.contracted()
        # Independent clearance initially removes the matching path from the review requirement.
        files["plans/work.md"] += "\nA later interaction changes the review obligation.\n"
        offer, got = self.offered(files)
        self.assertIn(offer["id"], got.admitted)
        staged, _, x, cand, issued = self.first(files, slots=CLAIMS, candidates=True)
        self.assertEqual(staged.decision, "ACCEPT", staged)
        clearance = record("INTAKE_DISPOSITION", target={"offer": offer["id"]}, outcome="ABSORB",
                           actor=self.human(), basis=[on_record(offer["id"], mode="identity")])
        self.assertIn(clearance["id"], self.put(self.human_request(attested(clearance))).admitted)
        state = self.state()
        frame = frame_of(state, transformation_of(state, x))
        review = record("REVIEW", target={"transformation": x}, outcome="PASS", actor=self.human(),
                        frame={"transformation": x},
                        basis=[content(unit, frame.candidate_rev(unit)) for unit in sorted(frame.changed)])
        self.assertIn(review["id"], self.put(self.human_request(attested(review))).admitted)
        adverse = record("INTAKE_DISPOSITION", target={"offer": offer["id"]}, outcome="REJECT",
                         actor=self.human(), basis=[on_record(offer["id"], mode="identity")])
        self.assertIn(adverse["id"], self.put(self.human_request([adverse])).admitted)
        response = self.put(self.integrating(issued, cand))
        self.assertEqual((response.decision, response.reasons), ("REJECT", ("REF_REVIEW",)), response)
        self.assertEqual(self.section()["integrates"], x)
        self.assertIsNone(self.wf().contract_pending(x))


class DispatcherCollection(SignedOffer):
    test_exact_copy_stages_clean_contract_and_human_review_integrates_same_x = None
    test_unmatched_content_keeps_clean_contract_atomic = None
    test_offer_never_salvages_and_f1_still_refuses_it = None
    test_independent_absorb_clears_only_the_exact_matching_offer = None
    test_retained_offer_is_read_after_product_object_is_gone = None
    test_intake_keeps_entry_changes_that_give_no_new_blob = None
    test_late_offer_for_an_unreviewed_path_ends_the_carrier_on_merits = None

    def issue_workspace(self, obligation, *, cli=False):
        admission = self.composed()
        chain = admission.held_head()
        held = admission.qualification(chain)
        task = next(task for task in would_issue(chain, self.trees, held, ancestry=self.graph,
                                                  parents=commit_parents(self.product))
                    if task.obligation_id == obligation.id)
        journal = Journal(self.home, "demo")
        workspaces = Workspaces(journal.home)
        issued = issue(journal, self.issuer, task, held, governs={"mode": "NATIVE", "ruleset": L8KN_RULESET},
                       route="HARNESS", workflow=self.wf())
        if cli:
            report = self.dispatcher_cli("--handoff-task", task.task_id)
            self.assertEqual(report["base"], self.head())
            return issued, Path(report["workspace"])
        collector = Collector(journal, self.issuer, admission.publisher, workspaces)
        handoff = collector.handoff(self.state(), task.task_id)
        self.assertEqual(collector.handoff(self.state(), task.task_id), handoff)
        return collector, workspaces, issued, handoff

    def dispatcher_cli(self, *args, status=0):
        env = {**os.environ, "SSDS_HOME": str(self.home.root)}
        completed = subprocess.run(
            [sys.executable, "-c", "from ssds.cli import main; raise SystemExit(main())",
             "dispatcher", "serve", "--ledger", "demo", "--repository", str(self.product),
             "--observed-ref", "integration", "--governed-repository", str(self.governed), *args],
            env=env, capture_output=True, text=True, check=False, timeout=40,
        )
        self.assertEqual(completed.returncode, status, completed.stdout + completed.stderr)
        return json.loads(completed.stdout)

    def test_serve_handoff_and_collection_with_signed_candidate(self):
        issued, workspace = self.issue_workspace(self.o, cli=True)
        self.assertEqual(self.dispatcher_cli("--handoff-task", issued.envelope["task_id"])["workspace"], str(workspace))
        request, result, _, _, candidate, _ = self.principal(
            self.o, files=self.contracted(), slots=CLAIMS, decision=None, candidates=True, issued=issued,
        )
        for path, contents in self.contracted().items():
            (workspace / path).write_text(contents)
        (workspace / "leftover.md").write_text("unreported fixture work\n")
        self.assertIn("admitted harness task result", self.dispatcher_cli("--collect-result", result["id"],
                                                                         status=1)["refused"])
        self.assertIn(result["id"], self.put(request).admitted)
        before = len(self.entries())
        outcome = self.dispatcher_cli("--collect-result", result["id"])
        self.assertEqual(outcome["collection"], "ACCEPT", outcome)
        (offer,) = outcome["decision"]["admitted"]
        self.assertEqual(len(self.entries()), before + 1)
        journal = Journal(self.home, "demo")
        task_id = issued.envelope["task_id"]
        self.assertNotIn(task_id, {entry["task_id"] for entry in journal.open_tasks()})
        held = self.composed(set_ref=False).qualification(self.composed(set_ref=False).chain())
        self.assertTrue(held.current)
        self.assertIsNone(held.provisional)
        detail = intake_object(self.wf(), {"offer": offer})
        self.assertEqual((detail["base"], detail["paths"]), (candidate, ["leftover.md"]))
        self.assertEqual(commit_parents(self.ledger)(detail["commit"]), (candidate,))
        self.assertEqual(self.ref(), candidate)
        self.assertEqual(git(self.product, "rev-parse", "refs/ssds/offer/" + result["id"][7:]), detail["commit"])
        git(self.product, "update-ref", "-d", "refs/ssds/offer/" + result["id"][7:])
        git(self.product, "reflog", "expire", "--expire=now", "--all")
        git(self.product, "gc", "--prune=now")
        with self.assertRaises(GitReadError):
            read_tree(self.product, detail["commit"])
        self.assertEqual(intake_object(self.wf(), {"offer": offer})["paths"], ["leftover.md"])
        replay = self.dispatcher_cli("--collect-result", result["id"])
        self.assertEqual(replay["decision"]["admitted"], [offer])
        self.assertFalse(replay["decision"]["appended"])
        self.assertEqual(len(self.entries()), before + 1)
        self.assertEqual(sum(entry["kind"] == "FINISHED" and entry["task_id"] == task_id
                             for entry in journal.entries()), 1)

    def collected_candidate_task(self, *, collect=True):
        issued, workspace = self.issue_workspace(self.o, cli=True)
        request, result, _, _, candidate, _ = self.principal(
            self.o, files=self.contracted(), slots=CLAIMS, decision=None, candidates=True, issued=issued,
        )
        for path, contents in self.contracted().items():
            (workspace / path).write_text(contents)
        (workspace / "leftover.md").write_text("first\n")
        self.assertIn(result["id"], self.put(request).admitted)
        if collect:
            outcome = self.dispatcher_cli("--collect-result", result["id"])
            self.assertEqual(outcome["collection"], "ACCEPT", outcome)
        return issued, workspace, result

    def offers(self):
        state = self.state()
        return [rid for rid in state.records if state.record(rid)["kind"] == "INTAKE_OFFER"]

    def signed_collections(self, issued, result, *contents):
        """Dispatcher-signed offers for ``result``, one per content, each on its own isolated ref."""

        import hashlib

        from ssds.content import Entry
        from ssds.core.api.v1 import canonical_json
        from ssds.derivation import collected_offer_spec, collected_task, collection_record

        state = self.state()
        task = collected_task(state, result["id"])
        admission = self.composed()
        proof = canonical_json({"ledger": "demo", "result": result["id"], "issued_at": task.issued_at})
        digest = "sha256:" + hashlib.sha256(proof).hexdigest()
        records = []
        for index, data in enumerate(contents):
            snapshot = state.h.trees(task.base).replace({"other.md": Entry("100644", data)})
            spec = collected_offer_spec("demo", result["id"], task.base, snapshot)
            admission.publisher.materialize(spec, "offer/" + f"{index:x}" * 64)
            records.append(collection_record(state, self.issuer.key_id, issued.envelope["task_id"], result["id"],
                                             spec.commit, task.base, digest))
        request = self.issuer.sign({"base_position": state.n, "base_commit": state.h.head(state.n), "claims": [],
                                    "candidates": [], "adopted_deltas": [], "records": records,
                                    "objects": {digest: proof.decode()}})
        return admission.admit(request), records

    def test_second_dispatcher_offer_for_a_collected_task_is_refused(self):
        """§18.1 records a stopped task's workspace once (cross-family review of 15ec4f3c, B2)."""

        issued, _, result = self.collected_candidate_task()
        decision, (second,) = self.signed_collections(issued, result, b"another offer\n")
        self.assertEqual(dict(decision.refused)[second["id"]], ("REF_TARGET",))
        self.assertEqual(len(self.offers()), 1)

    def test_two_dispatcher_offers_for_one_task_in_one_request_are_refused(self):
        issued, _, result = self.collected_candidate_task(collect=False)
        decision, records = self.signed_collections(issued, result, b"one\n", b"two\n")
        refused = dict(decision.refused)
        self.assertEqual([refused.get(r["id"]) for r in records], [("REF_TARGET",)] * 2)
        self.assertEqual(self.offers(), [])

    def test_lost_completion_record_reuses_the_ledger_collection(self):
        issued, workspace, result = self.collected_candidate_task()
        envelope = self.state().record(result["id"])["binding"]["envelope"]
        journal = Journal(self.home, "demo")
        journal.home.path(("state", "demo", "offer-completion", envelope.removeprefix("sha256:") + ".json")).unlink()
        git(self.product, "update-ref", "-d", "refs/ssds/offer/" + result["id"][7:])
        (workspace / "leftover.md").write_text("second, different\n")
        before = len(self.entries())
        self.dispatcher_cli("--collect-result", result["id"])
        self.assertEqual(len(self.entries()), before)
        self.assertEqual(len(self.offers()), 1)
        self.assertNotIn(issued.envelope["task_id"], {entry["task_id"] for entry in journal.open_tasks()})

    def test_handoff_after_a_later_entry_binds_the_issue_position(self):
        """A later admitted request never strands a handed task (cross-family review of 15ec4f3c, B3)."""

        admission = self.composed()
        chain = admission.held_head()
        held = admission.qualification(chain)
        task = next(task for task in would_issue(chain, self.trees, held, ancestry=self.graph,
                                                  parents=commit_parents(self.product))
                    if task.obligation_id == self.o.id)
        journal = Journal(self.home, "demo")
        issued = issue(journal, self.issuer, task, held, governs={"mode": "NATIVE", "ruleset": L8KN_RULESET},
                       route="HARNESS", workflow=self.wf())
        base = self.head()
        self.put(self.human_note())
        report = self.dispatcher_cli("--handoff-task", task.task_id)
        self.assertEqual(report["base"], base)
        self.assertEqual(self.dispatcher_cli("--handoff-task", task.task_id), report)
        workspace = Path(report["workspace"])
        request, result, _, _, candidate, _ = self.principal(
            self.o, files=self.contracted(), slots=CLAIMS, decision=None, candidates=True, issued=issued,
        )
        for path, contents in self.contracted().items():
            (workspace / path).write_text(contents)
        (workspace / "leftover.md").write_text("after a later entry\n")
        self.assertIn(result["id"], self.put(request).admitted)
        outcome = self.dispatcher_cli("--collect-result", result["id"])
        self.assertEqual(outcome["collection"], "ACCEPT", outcome)
        (offer,) = outcome["decision"]["admitted"]
        self.assertEqual(intake_object(self.wf(), {"offer": offer})["paths"], ["leftover.md"])
        self.assertNotIn(task.task_id, {entry["task_id"] for entry in journal.open_tasks()})

    def test_serve_collection_uses_original_issue_base_after_branch_moves(self):
        offered, received = self.offered({"intake.md": "investigate\n"})
        self.assertIn(offered["id"], received.admitted)
        obligation = next(o for o in self.wf().obligations if o.kind == "INTAKE"
                          and o.target == {"offer": offered["id"]})
        base = self.head()
        issued, workspace = self.issue_workspace(obligation, cli=True)
        moved = self.foreign({"concurrent.md": "change while executor worked\n"})
        self.put(self.human_note(), set_ref=False)
        result = self.bind(record("TASK_RESULT", target={"task": issued.envelope["task_id"]}, outcome="NONE_FOUND",
                                  fields={"slots": {}}), issued)
        (workspace / "leftover.md").write_text("unreported fixture work\n")
        decision = self.put(self.signed(issued, [result], base_commit=self.head()))
        self.assertIn(result["id"], decision.admitted, decision)
        later = self.foreign({"unexpected.md": "another unobserved move\n"})
        before = len(self.entries())
        refusal = self.dispatcher_cli("--collect-result", result["id"], status=1)
        self.assertIn("differs from the qualified ledger head", refusal["refused"])
        self.assertEqual(len(self.entries()), before)
        self.assertEqual(self.ref(), later)
        git(self.product, "update-ref", "refs/heads/integration", moved, later)
        outcome = self.dispatcher_cli("--collect-result", result["id"])
        self.assertEqual(outcome["collection"], "ACCEPT", outcome)
        (offer,) = outcome["decision"]["admitted"]
        detail = intake_object(self.wf(), {"offer": offer})
        self.assertEqual((detail["base"], detail["base_position"], detail["paths"]),
                         (base, issued.envelope["issued_at_position"], ["leftover.md"]))
        self.assertEqual(self.ref(), moved)

    def test_serve_collection_refuses_a_different_branch_and_keeps_the_task_open(self):
        issued, workspace = self.issue_workspace(self.o, cli=True)
        request, result, _, _, candidate, _ = self.principal(
            self.o, files=self.contracted(), slots=CLAIMS, decision=None, candidates=True, issued=issued,
        )
        self.assertIn(result["id"], self.put(request).admitted)
        for path, contents in self.contracted().items():
            (workspace / path).write_text(contents)
        git(self.product, "branch", "other-branch", candidate)
        before = len(self.entries())
        refusal = self.dispatcher_cli("--collect-result", result["id"], "--observed-ref", "other-branch", status=1)
        self.assertIn("different repository or integration branch", refusal["refused"])
        self.assertEqual(len(self.entries()), before)
        outcome = self.dispatcher_cli("--collect-result", result["id"])
        self.assertEqual(outcome["collection"], "EMPTY")
        self.assertEqual(len(self.entries()), before)
        self.assertEqual(self.dispatcher_cli("--collect-result", result["id"]), outcome)

    def test_serve_collection_refuses_the_governed_repository(self):
        self.composed()  # establish the observed branch so the protected-repository guard decides
        before = len(self.entries())
        refusal = self.dispatcher_cli("--handoff-task", "fixture-task", "--governed-repository", str(self.product),
                                      status=1)
        self.assertIn("refuses the governed product repository", refusal["refused"])
        self.assertEqual(len(self.entries()), before)
        self.assertFalse(Journal(self.home, "demo").path.exists())

    def test_signed_handoff_uses_the_exact_admitted_result_candidate_and_retries(self):
        collector, workspaces, issued, handoff = self.issue_workspace(self.o)
        request, result, _, _, candidate, _ = self.principal(
            self.o, files=self.contracted(), slots=CLAIMS, decision=None, candidates=True, issued=issued,
        )
        for path, contents in self.contracted().items():
            (handoff.workspace.root / path).write_text(contents)
        (handoff.workspace.root / "leftover.md").write_text("unreported change\n")
        self.assertIn(result["id"], self.put(request).admitted)
        other = workspaces.materialize("demo", self.trees(handoff.base))
        with self.assertRaisesRegex(CollectionRefused, "exact task"):
            collector.collect(self.state(), result["id"], replace(handoff, workspace=other))
        with self.assertRaisesRegex(CollectionRefused, "admitted harness task result"):
            collector.collect(self.state(), "sha256:" + "0" * 64, handoff)
        private = handoff.workspace.root / "private.txt"
        private.write_text("-----BEGIN " + "PRIVATE KEY-----\n")
        with self.assertRaisesRegex(CollectionRefused, "credential-shaped"):
            collector.collect(self.state(), result["id"], handoff)
        private.unlink()
        collected = collector.collect(self.state(), result["id"], handoff)
        offer = collected["records"][0]
        self.assertEqual(offer["target"]["base"], candidate)
        self.assertEqual(commit_parents(self.product)(offer["target"]["commit"]), (candidate,))
        forged = with_id({**offer, "target": {**offer["target"], "base": handoff.base}})
        wrong = self.issuer.sign({**collected, "records": [forged]})
        self.assertEqual(dict(self.put(wrong).refused)[forged["id"]], ("REF_TARGET",))
        collected_admission = replace(self.composed(), publisher=collector.publisher)
        self.assertIn(offer["id"], collector.submit(collected_admission, result["id"], handoff).admitted)
        self.assertEqual(self.ref(), candidate)
        detail = intake_object(self.wf(), {"offer": offer["id"]})
        self.assertEqual(detail["paths"], ["leftover.md"])
        workspaces.remove(handoff.workspace)
        self.assertEqual(collector.collect(self.state(), result["id"], handoff), collected)
        self.assertFalse(collector.submit(collected_admission, result["id"], handoff).appended)

    def test_collection_without_candidate_uses_issued_base_and_cold_replay(self):
        offered, received = self.offered({"intake.md": "investigate\n"})
        self.assertIn(offered["id"], received.admitted)
        investigator = next(o for o in self.wf().obligations if o.kind == "INTAKE" and o.target == {"offer": offered["id"]})
        collector, _, issued, handoff = self.issue_workspace(investigator)
        task_id = issued.envelope["task_id"]
        self.foreign({"concurrent.md": "the observed head moved after workspace handoff\n"})
        self.put(self.human_note(), set_ref=False)
        self.assertNotEqual(self.head(), handoff.base)
        result = self.bind(record("TASK_RESULT", target={"task": task_id}, outcome="NONE_FOUND",
                                  fields={"slots": {}}), issued)
        decision = self.put(self.signed(issued, [result], base_commit=self.head()))
        self.assertIn(result["id"], decision.admitted, decision)
        (handoff.workspace.root / "leftover.md").write_text("unreported change\n")
        collected = collector.collect(self.state(), result["id"], handoff)
        offer = collected["records"][0]
        self.assertEqual(offer["target"]["base"], handoff.base)
        self.assertIn(offer["id"], self.put(collected).admitted)
        detail = intake_object(self.wf(), {"offer": offer["id"]})
        self.assertEqual(detail["base_position"], issued.envelope["issued_at_position"])
        self.assertEqual(detail["paths"], ["leftover.md"])

    def test_same_obligation_keeps_collected_author_and_lineage(self):
        collector, _, issued, handoff = self.issue_workspace(self.o)
        req, result, _, first_x, _, _ = self.principal(
            self.o, files=self.contracted(), slots=CLAIMS, decision=None, outcome="BLOCKED", issued=issued,
        )
        self.assertIn(result["id"], self.put(req).admitted)
        for path, contents in self.contracted().items():
            (handoff.workspace.root / path).write_text(contents + "\nCollected plan output.\n")
        offer = collector.collect(self.state(), result["id"], handoff)
        self.assertIn(offer["records"][0]["id"], self.put(offer).admitted)
        files = {path: (handoff.workspace.root / path).read_text() for path in self.contracted()}
        req, next_result, _, x, candidate, _ = self.principal(
            self.o, files=files, slots=CLAIMS, decision=None, candidates=True,
        )
        self.assertIn(next_result["id"], self.put(req).admitted)
        self.assertNotEqual(x, first_x)
        self.assertEqual(self.section()["integrates"], x)
        state = self.state()
        view = self.wf()
        frame = frame_of(state, transformation_of(state, x))
        check = integration_offer_check(view.d, frame, next_result)
        self.assertEqual(check.shared.own_authors, {"plans/work.md": {result["actor"]}})
        self.assertEqual(check.shared.own_lineage, {"plans/work.md": {issued.attestation["session"]}})
        self.assertFalse(check.review_required)
        self.assertEqual(self.ref(), candidate)
        self.assertIn(result["actor"], state.authors("plan.work", state.cur("plan.work")))
        self.assertIn(issued.attestation["session"], state.authors("plan.work", state.cur("plan.work")))
