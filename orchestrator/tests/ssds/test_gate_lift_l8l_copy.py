"""S-4 exact copied-content discriminators for the pure comparison owner."""

import json
import unittest

from ssds.content import Entry, Tree
from ssds.content import ancestry
from ssds.derivation import Workflow
from ssds.derivation.frames import Frame, Transformation
from ssds.derivation.history import History
from ssds.derivation.offers import (blobs_given, human_offer_base, integration_offer_check, offer_review_accepts,
                                    shared_offer_content)
from ssds.derivation.queries import intake_object
from ssds.dispatcher.requests import integration_due
from ssds.ledger.read import transformation_id, with_id

from ._fixtures import commit, git, record, sshsig
from ._scenario import Scenario, attested, judgment, on_record
from .test_admission_requests import RequestFixture
from ssds.admission.request import request_message


class BlobsGiven(unittest.TestCase):
    def test_change_compares_path_and_raw_blob_bytes(self):
        base = Tree({"delete": b"removed", "edited": b"old", "mode": b"same", "old-name": b"rename",
                     "stable": b"unmodified", "eol": b"line\r\n"})
        candidate = Tree({"edited": b"changed", "mode": Entry("100755", b"same"), "new-name": b"rename",
                          "stable": b"unmodified", "empty": b"", "eol": b"line\n"})

        self.assertEqual(blobs_given(base, candidate),
                         {"edited": b"changed", "empty": b"", "eol": b"line\n", "new-name": b"rename"})

    def test_link_has_a_blob_but_gitlink_points_to_a_commit(self):
        oid = b"a" * 40
        base = Tree({"with-blob": b"text", "with-gitlink": Entry("160000", oid)})
        candidate = Tree({"with-blob": Entry("160000", oid), "with-gitlink": oid,
                          "symlink": Entry("120000", b"relative-target")})

        self.assertEqual(blobs_given(base, candidate), {"with-gitlink": oid, "symlink": b"relative-target"})

    def test_held_only_blob_does_not_become_authored_after_rebase(self):
        old_base = Tree({"held": b"first"})
        original = old_base.replace({"authored": b"copied"})
        live_base = old_base.replace({"held": b"later"})
        rebased = original.replace({"held": b"later"})
        offers = {"authored": {"authored": b"copied"}, "held": {"held": b"later"}}

        original_share = shared_offer_content(blobs_given(old_base, original), offers)
        rebased_share = shared_offer_content(blobs_given(live_base, rebased), offers)
        self.assertEqual(original_share, rebased_share)
        self.assertEqual(rebased_share.matching, {"authored": {"authored"}})


class SharedContent(unittest.TestCase):
    def test_only_same_path_and_blob_match_including_empty_blob(self):
        shared = shared_offer_content({"empty": b"", "path": b"value", "renamed": b"value"}, {
            "empty": {"empty": b""}, "edited": {"path": b"edited"}, "exact": {"path": b"value"},
            "other-path": {"old-name": b"value"},
        })
        self.assertEqual(shared.matching, {"empty": {"empty"}, "path": {"exact"}})
        self.assertEqual(shared.required_paths, {"empty", "path"})

    def test_clearance_covers_only_an_exact_path_blob_from_a_matching_offer(self):
        shared = shared_offer_content({"covered": b"same", "uncovered": b"same", "only-named": b"same"}, {
            "unnamed": {"covered": b"same", "uncovered": b"same"},
            "cleared": {"covered": b"same", "uncovered": b"different"},
            "named": {"only-named": b"same"},
        }, named={"named", "cleared"}, cleared={"cleared"})
        self.assertEqual(shared.matching, {"covered": {"unnamed", "cleared"},
                                           "uncovered": {"unnamed"}, "only-named": {"named"}})
        self.assertEqual(shared.required_paths, {"uncovered"})

    def test_verified_same_obligation_adds_authors_without_exempting_unknown_offers(self):
        shared = shared_offer_content({"own": b"same", "mixed": b"same", "other": b"same"}, {
            "own-snapshot": {"own": b"same", "mixed": b"same"},
            "no-provenance": {"mixed": b"same"}, "different-obligation": {"other": b"same"},
        }, obligation="obligation", collected_from={
            "own-snapshot": ("obligation", "collector-task-actor"),
            "different-obligation": ("other-obligation", "other-task-actor"),
        })
        self.assertEqual(shared.required_paths, {"mixed", "other"})
        self.assertEqual(shared.own_authors, {"own": {"collector-task-actor"}, "mixed": {"collector-task-actor"}})


class OfferBase(RequestFixture):
    def test_isolated_offer_uses_latest_admitted_ancestor_across_absorption(self):
        from dataclasses import replace

        ancestor = self.baseline
        git(self.product, "switch", "-c", "offer-different-ancestor")
        (self.product / "offer.md").write_text("offered")
        offered = commit(self.product, "offered")
        git(self.product, "switch", "-")
        (self.product / "new-head.md").write_text("observed")
        observed = commit(self.product, "observed")
        graph = ancestry(self.product)
        admission = replace(self.admission, product=self.product, ancestry=graph)
        report = record("FINDING", target=None, actor=self.human(),
                        fields={"materiality": "MATERIAL", "blocking": False})
        request = self.request([report])
        request["binding"] = {"human": {"actor": self.human(),
                                       "signature": sshsig(self.private, request_message(request))}}
        admission.admit(request, observed)
        chain = admission.chain()
        history = History(chain, self.trees, ancestry=graph)
        self.assertEqual(history.head(history.last), observed)
        self.assertEqual(human_offer_base(history, history.last, offered), ancestor)

    def test_unavailable_newer_ancestry_withholds_older_match(self):
        from types import SimpleNamespace

        history = SimpleNamespace(head=["ancestor", "unavailable"].__getitem__,
                                  ancestry=lambda base, _: True if base == "ancestor" else None)
        self.assertIsNone(human_offer_base(history, 1, "offer"))
        self.assertEqual(human_offer_base(history, 0, "offer"), "ancestor")
        self.assertEqual(human_offer_base(history, 1, "unavailable"), "unavailable")


class HeldOfferChecks(unittest.TestCase):
    """Use the actual derivation. The offer writer stays disabled, so entries here are seeded."""

    def setUp(self):
        self.sc = Scenario('[[unit]]\nid = "work"\nkind = "D3"\nscope = [{file = "work.md"}]',
                           {"work.md": "before"})
        self.base = self.sc.head
        prior = self.sc.trees[self.base]
        self.offered = self.sc.add_tree(prior.replace({"work.md": b"copied"}))
        self.candidate = self.sc.add_tree(prior.replace({"work.md": b"copied", "unused": b"different"}))

    def offer(self):
        offer = with_id({**record("INTAKE_OFFER", target={"commit": self.offered, "base": self.base}),
                         "provenance": {"locator": "isolated:fixture"},
                         "recorded_at": f"2026-11-14T00:00:{self.sc.position:02d}Z"})
        self.sc.admit(offer)
        return offer["id"]

    def dispose(self, offer, outcome, *, attest=False):
        disposition = judgment("INTAKE_DISPOSITION", {"offer": offer}, outcome,
                               basis=[on_record(offer, mode="identity")])
        disposition = with_id({**disposition, "recorded_at": f"2026-11-14T00:00:{self.sc.position:02d}Z"})
        self.sc.admit(*(attested(disposition) if attest else [disposition]))

    def check(self, *named, atomic=False):
        support = self.sc.derive()
        xid = transformation_id(self.base, self.candidate)
        frame = Frame(support.s.h, support.s.n, Transformation(xid, self.base, self.candidate), None)
        return support, integration_offer_check(support, frame, {"fields": {"offers": named}}, atomic=atomic)

    def test_named_offer_waits_for_independent_absorb_and_preserves_held_history(self):
        offer = self.offer()
        self.dispose(offer, "ABSORB")  # same outcome without the independent human attestation
        _, earlier = self.check(offer)
        self.assertEqual(earlier.intake_wait, {offer})
        self.assertTrue(earlier.dispatcher_wait)
        self.dispose(offer, "ABSORB", attest=True)
        _, later = self.check(offer)
        self.assertFalse(later.intake_blocked)
        self.assertTrue(earlier.intake_blocked)

    def test_adverse_and_wait_are_distinct_and_adverse_survives_loss(self):
        rejected, pending = self.offer(), self.offer()
        self.dispose(rejected, "REJECT")
        self.sc.recovery()
        _, result = self.check(rejected, pending)
        self.assertEqual(result.intake_adverse, {rejected})
        self.assertEqual(result.intake_wait, {pending})
        self.assertFalse(result.dispatcher_wait)

    def test_exact_match_still_requires_review_after_clearance_is_lost(self):
        offer = self.offer()
        self.dispose(offer, "ABSORB", attest=True)
        self.assertFalse(self.check()[1].review_required)
        self.sc.recovery()
        _, check = self.check(atomic=True)
        self.assertEqual(check.review_required, {"work.md"})
        self.assertTrue(check.atomic_wait)

    def test_missing_or_unreadable_offer_withholds_integration(self):
        missing = "sha256:" + "a" * 64
        self.assertEqual(self.check(missing)[1].missing_offers, {missing})
        offer = self.offer()
        del self.sc.trees[self.offered]
        _, check = self.check()
        self.assertEqual(check.unreadable, {offer})
        self.assertTrue(check.intake_blocked)
        self.assertTrue(check.dispatcher_wait)
        self.assertFalse(offer_review_accepts(self.sc.derive(), check, "unneeded"))

    def test_review_coverage_and_attestation_must_apply_to_one_record(self):
        self.offer()
        typed = judgment("REVIEW", {"transformation": transformation_id(self.base, self.candidate)}, "PASS",
                         fields={"offer_acceptance": ["work.md"]})
        attestation, = attested(typed)[1:]
        self.sc.admit(typed)
        self.sc.admit(attestation)  # correct digest, wrong entry
        other = with_id({**typed, "recorded_at": "2026-11-14T00:00:00Z"})
        self.sc.admit(*attested(other))
        support, check = self.check()
        self.assertFalse(offer_review_accepts(support, check, typed["id"]))
        self.assertTrue(offer_review_accepts(support, check, other["id"]))

    def test_dispatcher_waits_only_while_named_clearance_is_undecided(self):
        from .test_routes import Flow

        flow = Flow()
        self.sc = flow.sc
        self.base = flow.sc.head
        self.offered = flow.sc.add_tree(flow.sc.trees[self.base].replace({"records.md": b"# Records\nCopy.\n"}))
        offer = self.offer()
        x, candidate = flow.submit("# Records\nCopy.\n")
        result = flow.sc.entries[-1]["records"][0]
        flow.sc.entries[-1]["records"][0] = with_id({**result, "fields": {**result["fields"], "offers": [offer]}})
        flow.review(x, candidate, "PASS")
        waiting = integration_due(flow.w(), x)
        self.assertIn("intake", waiting.unmet)
        self.assertEqual(waiting.offer_check.intake_wait, {offer})
        self.dispose(offer, "REJECT")
        adverse = integration_due(flow.w(), x)
        self.assertNotIn("intake", adverse.unmet)
        self.assertEqual(adverse.offer_check.intake_adverse, {offer})

    def test_offer_opens_investigation_then_human_disposition(self):
        offer = self.offer()
        target = {"offer": offer}
        workflow = Workflow(self.sc.derive())
        investigator, = (o for o in workflow.obligations if o.kind == "INTAKE" and o.target == target)
        self.assertEqual((investigator.holder, workflow.readiness(investigator).state), ("INVESTIGATOR", "READY"))
        details = intake_object(workflow, target)
        self.assertEqual((details["base"], details["commit"], details["paths"]),
                         (self.base, self.offered, ["work.md"]))
        classification = judgment("INTAKE_CLASSIFICATION", target, "PROPOSED", fields={"kind": "D4"},
                                  basis=[on_record(offer, mode="identity")])
        self.sc.admit(classification)
        workflow = Workflow(self.sc.derive())
        steps = [o for o in workflow.obligations if o.kind == "INTAKE" and o.target == target]
        disposition, = (o for o in steps if o.params.get("step") == "dispose")
        self.assertEqual((disposition.holder, workflow.readiness(disposition).state), ("HUMAN", "READY"))
        self.assertEqual(workflow.readiness(investigator).state, "ANSWERED")
        details = intake_object(workflow, target)
        self.assertEqual(details["classifications"][0]["record"], classification["id"])
        self.assertEqual(details["classifications"][0]["label"], "CANDIDATE")
        self.dispose(offer, "REJECT")
        workflow = Workflow(self.sc.derive())
        self.assertEqual(workflow.readiness(disposition).state, "ANSWERED")
        self.assertTrue(intake_object(workflow, target)["dispositions"][0]["stands"])
        self.assertEqual(self.check(offer)[1].intake_adverse, {offer})

    def test_late_offer_routes_review_to_human_without_reclassifying_old_prefix(self):
        from .test_routes import Flow

        flow = Flow()
        self.sc = flow.sc
        self.base = flow.sc.head
        self.offered = flow.sc.add_tree(flow.sc.trees[self.base].replace(
            {"records.md": b"# Records\nCopy.\n", "only-offered.md": b"other content"}))
        x, _ = flow.submit("# Records\nCopy.\n")
        earlier = flow.w()
        review, = [o for o in earlier.obligations if o.kind == "REVIEW" and o.target == {"transformation": x}]
        self.assertIn("agent:fresh-reviewer", earlier.eligible_judges(review))
        offer = self.offer()
        self.dispose(offer, "REJECT")
        held = flow.w()
        self.assertEqual(held.offer_review_check(x).review_required, {"records.md"})
        from .test_briefs import renderer

        section = dict(renderer(held).brief(review).sections)["Offered content requiring independent review"]
        disclosed = json.loads(section)
        self.assertEqual(disclosed["offer_acceptance"], ["records.md"])
        self.assertEqual(disclosed["matching_offers"], {"records.md": [offer]})
        self.assertEqual(disclosed["standing_adverse_dispositions"][offer][0]["outcome"], "REJECT")
        self.assertNotIn("agent:fresh-reviewer", held.eligible_judges(review))
        self.assertIn("no eligible judge", held.readiness(review).waiting_on)
        self.assertIn("agent:fresh-reviewer", earlier.eligible_judges(review))

        del self.sc.trees[self.offered]
        unreadable = flow.w()
        self.assertIn(f"offer content unavailable: {offer}", unreadable.readiness(review).waiting_on)

    def test_standing_offer_disagreement_waits_for_human_attention(self):
        offer = self.offer()
        self.dispose(offer, "REJECT")
        self.dispose(offer, "ABSORB", attest=True)
        workflow = Workflow(self.sc.derive())
        attention, = [o for o in workflow.obligations if o.target.get("offer") == offer
                      and o.kind == "HUMAN_ATTENTION"]
        self.assertEqual((attention.holder, workflow.readiness(attention).state), ("HUMAN", "WAITING"))
        self.assertFalse(any(o.kind == "ADJUDICATE_DISAGREEMENT" for o in workflow.obligations))


if __name__ == "__main__":
    unittest.main()
