"""An item carrier refused on an offer's merits ends on that refusal (L8l detailing, "Integration and independent
review"; F35, C36): ``REF_REVIEW`` and a standing adverse ``REF_INTAKE`` are merit refusals, and no redundant
``OBLIGATION_PREDICATE_UNMET`` from testing the claim on the suppressed integration masks them. L8l's own cells use a
claimless CONTRACT, where that test never runs. Signed ``/4`` fixture with the offer route opened; no real ledger."""

import subprocess
import unittest
from contextlib import contextmanager
from dataclasses import replace

from ssds.ledger.read import with_id

from . import _recutover_fixture as rf
from ._fixtures import record
from ._scenario import attested, on_record

FILES = {"pkg/a.py": "a = 7\n"}


class ItemCarrierOfferMerit(unittest.TestCase):
    @contextmanager
    def opened(self):
        with rf.fixture() as f:
            repositories = [str(f.product), str(f.home.ledger_repository("demo"))]

            def ancestry(a, b):
                for repository in repositories:
                    code = subprocess.run(["git", "-C", repository, "merge-base", "--is-ancestor", a, b],
                                          capture_output=True).returncode
                    if code in (0, 1):
                        return code == 0
                return None

            f.admission = replace(f.admission, fixture_offers=True, entry_policy=lambda request: None,
                                  ancestry=ancestry)
            composed = f.composed
            f.composed = lambda *a, **k: replace(composed(*a, **k), fixture_offers=True)
            yield f

    def offered(self, f, commit, base, locator="fixture:item-carrier-offer"):
        offer = record("INTAKE_OFFER", target={"commit": commit, "base": base}, actor=f.human())
        offer = with_id({**offer, "provenance": {"locator": locator}})
        self.assertIn(offer["id"], f.by_human(offer).admitted)
        return offer

    def disposed(self, f, offer, outcome):
        disposition = record("INTAKE_DISPOSITION", target={"offer": offer["id"]}, outcome=outcome, actor=f.human(),
                             basis=[on_record(offer["id"], mode="identity")])
        sent = attested(disposition) if outcome == "ABSORB" else [disposition]
        self.assertIn(disposition["id"], f.by_human(*sent).admitted)

    def naming(self, f, count):
        """A carrier whose result names ``count`` admitted offers of the very commit it submits."""

        offers = []

        def submission(task, files, **kwargs):
            result, x = type(f).submission(f, task, files, **kwargs)
            target = result["target"]
            offers.extend(self.offered(f, target["candidate"], target["base"], f"fixture:named-{n}")
                          for n in range(count))
            fields = {**result["fields"], "offers": sorted(offer["id"] for offer in offers)}
            return with_id({**result, "fields": fields}), x

        f.submission = submission
        f.carrier("again", FILES)
        return offers

    def item(self, f):
        return f.w().items.of(f.o.id)

    def refused_on_merit(self, f, code):
        """The refusal carries ``code`` alone and names ``X``, which ends; the item awaits its next iteration."""

        self.assertEqual(self.item(f).pending.transformation, f.x)
        got = f.composed().admit(f.integrating_request())
        self.assertEqual((got.decision, got.reasons), ("REJECT", (code,)), got)
        self.assertEqual(f.last().entry["admission"]["integrates"], f.x)
        self.assertIsNone(self.item(f).pending)
        self.assertEqual(f.w().discharge(f.o), "OPEN")  # the item's next iteration, never a discharge

    def test_a_review_that_lost_an_offers_clearance_is_a_merit_refusal(self):
        with self.opened() as f:
            f.carrier("again", FILES)
            offer = self.offered(f, f.cand, f.result["target"]["base"])
            self.disposed(f, offer, "ABSORB")  # clears the copied path, so the review need not name it
            f.review()
            self.disposed(f, offer, "REJECT")
            self.refused_on_merit(f, "REF_REVIEW")

    def test_a_named_offer_waits_undisposed_and_is_a_merit_refusal_once_rejected(self):
        with self.opened() as f:
            offer, = self.naming(f, 1)
            waiting = f.composed().admit(f.integrating_request())
            self.assertEqual(waiting.decision, "REJECT")
            self.assertIn("REF_INTAKE", waiting.reasons)
            self.assertIsNone(f.last().entry["admission"]["integrates"])  # undisposed: a wait, X still pending

            self.disposed(f, offer, "REJECT")
            self.refused_on_merit(f, "REF_INTAKE")

    def test_one_rejected_offer_is_a_merit_refusal_beside_an_undisposed_one(self):
        """L8l: "including a mixed set of adverse and pending offers"."""

        with self.opened() as f:
            rejected, _ = self.naming(f, 2)
            self.disposed(f, rejected, "REJECT")
            self.refused_on_merit(f, "REF_INTAKE")


if __name__ == "__main__":
    unittest.main()
