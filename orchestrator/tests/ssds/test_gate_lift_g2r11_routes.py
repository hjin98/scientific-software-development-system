"""G2 revision 11 row 1: part members, supersession and open-only waits.
Expected routes: SD-241/245; S-30 interim. Signed scratch Admission only (F1).
"""
from ssds.dispatcher.requests import integration_request
from ssds.ledger.read import with_id
from ._fixtures import record
from ._scenario import content
from .test_gate_lift_l9c import ItemLevelBuild
from .test_gate_lift_l9_review_family import Revocation
from .test_gate_lift_l8b import partition_spent

READ_UNIT = '\n[[unit]]\nid = "extra.read"\nkind = "EVIDENCE_RECORD"\nscope = [{ path = "read.md" }]\n'

class PendingPartBuild(Revocation, ItemLevelBuild):
    EXTRA_FILES = {**ItemLevelBuild.EXTRA_FILES, "read.md": "Before.\n"}
    EXTRA_UNITS = ItemLevelBuild.EXTRA_UNITS + READ_UNIT

    def pending_part(self):
        partition_spent(self)
        self.maker = self.issue_for(self.w().items.all[0].parts[0].obligation)
        self.result, self.x = self.part_result(self.maker, {"records.md": "# Records\nCandidate.\n"})
        self.assertEqual(self.put(self.signed(self.maker, [self.result])).decision, "ACCEPT")
        self.review_o = self.review_obligation(self.x)

    def human_signed(self, records):
        got = self.human_put(*records)
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)

    def challenge(self, rid, blocking=True):
        c = record("CHALLENGE", target={"record": rid}, actor=self.human(),
                   fields={"blocking": blocking, "serious": False, "inquiry": "CONFIRMATORY"})
        self.human_signed([c])
        return c

    def review_pass(self, o=None, read=False, human=False, supersedes=()):
        verdict = self.part_verdict(self.x)
        if read:
            verdict = with_id({**verdict, "basis": verdict["basis"] + [content("extra.read", self.w().s.cur("extra.read"))]})
        verdict = with_id({**verdict, "supersedes": list(supersedes)})
        if human:
            verdict = with_id({**verdict, "actor": self.human(), "actor_class": "HUMAN"})
            self.human_signed([verdict])
        else:
            got, verdict, _ = self.by_reviewer(o or self.review_o, verdict)
            self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        return verdict

    def move_read(self):
        self.foreign({"read.md": "After.\n"})
        got = self.put(self.human_request_at_head(), set_ref=False)
        self.assertEqual(got.decision, "ACCEPT", got)

    def revalidations_of_x(self):
        w = self.w()
        return [o for o in w.obligations if o.kind == "REVALIDATE" and
                w.s.record(o.target["record"])["target"] == {"transformation": self.x}]

    def complete(self, route):
        self.assertEqual(self.w().readiness(route).state, "READY", "SD-241: a usable recovery route")
        r = self.review_pass(route)
        w = self.w()
        self.assertEqual(w.discharge(self.review_o), "DISCHARGED")
        self.assertFalse(self.revalidations_of_x(), "SD-241: a qualifying review ends every sibling route")
        got = self.put(integration_request(self.maker, self.result["target"]["candidate"], w.s.n, self.head()))
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        return r

class PendingPart(PendingPartBuild):
    def test_p5_revoked_part_review_completes(self):
        self.pending_part()
        r = self.review_pass()
        self.revoke(r["id"])
        (route,) = self.revalidations_of_x()
        self.assertEqual(route.target, {"record": r["id"]})
        self.complete(route)

    def test_p2_part_stale_then_revoked_successor_completes_both_routes(self):
        self.pending_part()
        r1 = self.review_pass(read=True)
        self.move_read()
        (route,) = self.revalidations_of_x()
        r2 = self.review_pass(route)
        self.revoke(r2["id"])
        routes = self.revalidations_of_x()
        self.assertEqual({o.target["record"] for o in routes}, {r1["id"], r2["id"]})
        self.complete(routes[0])

    def superseded_successor(self, blocked):
        self.pending_part()
        r1 = self.review_pass(human=True)
        r2 = self.review_pass(human=True, supersedes=(r1["id"],))
        if blocked:
            challenge = self.challenge(r1["id"])
        self.revoke(r2["id"])
        if blocked:
            self.assertTrue([o for o in self.w().obligations if o.kind == "ADJUDICATE" and
                             o.target == {"record": challenge["id"]}], "SD-241: predecessor challenge remains its own obligation")
        (route,) = self.revalidations_of_x()
        self.assertEqual(route.target, {"record": r2["id"]})
        self.complete(route)

    def test_superseded_successor(self):
        self.superseded_successor(False)

    def test_superseded_blocked_predecessor_never_suppresses(self):
        self.superseded_successor(True)

    def test_blocked_only_wait_suppresses_stale_sibling(self):
        self.pending_part()
        self.review_pass(read=True)
        self.move_read()
        (route,) = self.revalidations_of_x()
        r2 = self.review_pass(route)
        c = self.challenge(r2["id"])
        self.assertEqual(self.w().s.status1(r2["id"]), "BLOCKED")
        self.assertFalse(self.revalidations_of_x())
        self.assertTrue([o for o in self.w().obligations if o.kind == "ADJUDICATE" and o.target == {"record": c["id"]}])
        self.assertEqual(self.w().discharge(self.review_o), "OPEN")

    def test_provisional_only_also_waits(self):
        self.pending_part()
        r = self.review_pass()
        c = self.challenge(r["id"])
        override = record("RISK_OVERRIDE", target={"record": c["id"]}, actor=self.human(),
                          fields={"continuation": {"subjects": [], "items": [], "kinds": []}})
        got = self.human_put(override)
        # The F1-era unsupported request is rejected but this never-lost override is salvaged.
        self.assertIn(override["id"], got.admitted, got)
        self.assertEqual(self.w().s.status1(r["id"]), "PROVISIONAL")
        self.assertFalse(self.revalidations_of_x())

    def test_blocked_and_stale_is_lost_for_its_other_term(self):
        self.pending_part()
        r = self.review_pass(read=True)
        self.challenge(r["id"])
        self.move_read()
        (route,) = self.revalidations_of_x()
        self.assertEqual(route.target, {"record": r["id"]})
        self.complete(route)

    def test_review_current_again_ends_revalidate(self):
        self.pending_part()
        self.review_pass(read=True)
        self.move_read()
        self.assertTrue(self.revalidations_of_x())
        self.foreign({"read.md": "Before.\n"})
        self.assertEqual(self.put(self.human_request_at_head(), set_ref=False).decision, "ACCEPT")
        self.assertFalse(self.revalidations_of_x())
        self.assertEqual(self.w().discharge(self.review_o), "DISCHARGED")

    def test_revocation_after_integration_has_only_route_6(self):
        # SD-40, S-30 control: the integrated X has no REVIEW/REVALIDATE route.
        self.pending_part()
        r = self.review_pass()
        got = self.put(integration_request(self.maker, self.result["target"]["candidate"],
                                           self.w().s.n, self.head()))
        self.assertEqual(got.decision, "ACCEPT", got)
        self.revoke(r["id"])
        self.assertFalse(self.revalidations_of_x())
        w = self.w()
        self.assertNotIn(self.review_o.id, {o.id for o in w.obligations})
        self.assertEqual(w.items.all[0].parts[0].route.route, "COORDINATE:budget-spent",
                         "§10.4: the fixture part has already spent its one iteration")

    def test_veto_derives_no_revalidation(self):
        # Manual §5.10 / revision 11 row 1: the standing adverse route, no bypass.
        self.pending_part()
        self.review_pass()
        adverse = with_id({**self.part_verdict(self.x), "outcome": "NO_PASS", "actor": self.human(),
                           "actor_class": "HUMAN"})
        self.human_signed([adverse])
        self.assertFalse(self.revalidations_of_x())
        self.assertIsNotNone(self.w().items.all[0].parts[0].candidate_end)

class PendingItem(PendingPartBuild):
    def setUp(self):
        # The same real owner with an unpartitioned item, before the spent-budget history.
        from .test_gate_lift_l7f import Principal
        Principal.setUp(self)

    def pending_part(self):
        self.maker = self.issue_for(self.w().items.all[0].obligation)
        self.result, self.x = self.part_result(self.maker, {"records.md": "# Records\nCandidate.\n"})
        self.assertEqual(self.put(self.signed(self.maker, [self.result])).decision, "ACCEPT")
        self.review_o = self.review_obligation(self.x)

    superseded_successor = PendingPart.superseded_successor
    test_superseded_successor = PendingPart.test_superseded_successor
    test_superseded_blocked_predecessor_never_suppresses = PendingPart.test_superseded_blocked_predecessor_never_suppresses
