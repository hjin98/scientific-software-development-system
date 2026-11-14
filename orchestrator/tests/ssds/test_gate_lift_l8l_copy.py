"""S-4 exact copied-content discriminators for the pure comparison owner."""

import unittest

from ssds.content import Entry, Tree
from ssds.content import ancestry
from ssds.derivation.history import History
from ssds.derivation.offers import blobs_given, human_offer_base, shared_offer_content

from ._fixtures import commit, git, record, sshsig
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


if __name__ == "__main__":
    unittest.main()
