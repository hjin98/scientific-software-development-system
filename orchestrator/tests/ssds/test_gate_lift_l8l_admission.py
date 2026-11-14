"""Signed human offer and staged CONTRACT through Admission and Publisher."""

from dataclasses import replace
from functools import partial
from unittest import mock

from ssds.admission.engine import shadow_boundary
from ssds.admission.genesis import admit_genesis
from ssds.admission.request import BoundaryRefused, request_message
from ssds.content import GitReadError, read_tree
from ssds.derivation.frames import frame_of, transformation_of
from ssds.derivation.queries import intake_object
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
