"""Revision 11 row 2(a), SD-242/245: lost passing item-level answers, signed scratch Admission.
SD-243's three adverse members: on ``ssds-rules/1`` to ``/3`` they stay a strand (SD-300), so their premises
are ordinary tests and only the completing route is expectedFailure. On ``ssds-rules/4`` the premise is
row 2 (b)'s ``REREVIEW`` (A13; ``test_rereview_slice0_probe``'s ``AdverseStopped4*`` complete it).
"""
import unittest
from ssds.admission.request import request_message
from ssds.dispatcher import select_judge
from ssds.ledger.read import CUTOVER_RULESET, human_key_id, with_id
from ._fixtures import human_key, record, sshsig
from ._scenario import content
from .test_gate_lift_g2r11_routes import PendingPartBuild
from .test_gate_lift_l9c import NONE_FOUND
from .test_gate_lift_l3c import REF

class ItemLevelBuild(PendingPartBuild):
    def extra_policy(self):
        self.second_private, self.second_public = human_key(self.root, "second")
        self.second = human_key_id(self.second_public)
        names = f'["{self.human()}", "{self.second}"]'
        return super().extra_policy() + f'[domains.D4]\nhumans = {names}\n[domains.plan]\nhumans = {names}\n'

    def setUp(self):
        super().setUp()
        self.key_lifecycle("REGISTER", {"role": "HUMAN", "id": self.second, "public_key": self.second_public})
        self.target = self.parts_integrated()
        self.o = self.item_review()
        # SD-245 discriminator: without preference, ordinary sorting must choose the revoked judge.
        self.original_second = self.second < self.human()

    def human_at(self, verdict, second=False):
        actor, key = (self.second, self.second_private) if second else (self.human(), self.private)
        verdict = with_id({**verdict, "actor": actor, "actor_class": "HUMAN"})
        req = self.request([verdict], base_position=len(self.entries()) - 1)
        req["binding"] = {"human": {"actor": actor, "signature": sshsig(key, request_message(req))}}
        got = self.put(req)
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        return verdict

    def answer_item(self, human=False, read=False, supersedes=(), outcome="PASS", part=None):
        verdict = self.item_verdict(self.target, outcome)
        if read:
            verdict = with_id({**verdict, "basis": verdict["basis"] + [content("extra.read", self.w().s.cur("extra.read"))]})
        verdict = with_id({**verdict, "supersedes": list(supersedes)})
        if human:
            return self.human_at(verdict, second=self.original_second)
        findings = [{"finding": REF, "materiality": "ROUTINE", "units": ["records"],
                     **({"part": part} if part is not None else {})}]
        got, verdict, _ = self.by_reviewer(self.o, verdict, slots=NONE_FOUND if outcome == "PASS" else
                                          {"claims": [{"claim": REF}], "findings": findings})
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        return verdict

    def recovery(self):
        return [o for o in self.w().obligations if o.kind == "REVALIDATE" and o.params.get("for") == self.o.id]

    def complete_item(self, route):
        w = self.w()
        self.assertEqual(w.readiness(route).state, "READY", "SD-242: a usable reviewer/human recovery route")
        # SD-245: preserve the original obligation's dispatch-policy context; the
        # record's content domain and the obligation's policy domain are distinct owners.
        self.assertEqual(w.domain_of(route), w.domain_of(self.o))
        eligible = w.eligible_judges(route)
        judge = select_judge(w, route)
        if route.holder == "HUMAN":
            lost_actor = w.s.record(route.target["record"])["actor"]
            other = self.human() if lost_actor == self.second else self.second
            self.assertEqual(judge.name, other, "SD-245 prefers another authenticated human")
            # Human-held obligations are briefs, not issued agent tasks (§9/§10.3).
            # A human's signed unbound judgment on the exact target completes the term.
            self.human_at(self.item_verdict(self.target), second=(other == self.second))
        else:
            got, _, _ = self.by_reviewer(route, self.item_verdict(self.target))
            self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        self.assertEqual(w.eligible_judges(route), eligible, "SD-245 changes selection, not eligibility")
        w = self.w()
        self.assertEqual(w.discharge(self.o), "DISCHARGED")
        self.assertEqual(w.items.all[0].discharge(), "DISCHARGED")
        self.assertFalse(self.recovery())

    def lost_adverse(self, human=False, part=None):
        r = self.answer_item(human=human, outcome="NO_PASS", part=part)
        self.assertEqual(self.w().discharge(self.o), "REFUSED")
        named = self.w().items.all[0]._named_parts(r["id"])
        self.assertEqual(bool(named), part is not None, "the named/no-part S-30 member premise itself")
        self.revoke(r["id"])
        w = self.w()
        self.assertEqual(w.answer(self.o), r["id"])
        self.assertEqual(w.discharge(self.o), "OPEN")
        self.assertEqual(w.items.all[0].discharge(), "OPEN")
        self.assertFalse(self.recovery())
        rereview = [(o.target, o.params, o.holder) for o in w.obligations if o.kind == "REREVIEW"]
        if w.s.h.ruleset(w.s.n)["system"] == CUTOVER_RULESET:
            # A13's row 2 (b) on /4 (RR-1 to RR-3's premise): exactly one REREVIEW(target, r), held REVIEWER
            self.assertEqual(rereview, [(self.target, {"lost": r["id"]}, "REVIEWER")])
        else:
            self.assertFalse(rereview, "SD-300: /1 to /3 keep the strand")
        self.assertFalse([o for o in w.obligations if o.kind == "REVIEW" and w.readiness(o).state == "READY"])
        return r

class Passing(ItemLevelBuild):
    def test_p7_revoked_agent_answer_completes(self):
        r = self.answer_item()
        self.revoke(r["id"])
        (route,) = self.recovery()
        self.assertEqual((route.target, route.holder), ({"record": r["id"]}, "REVIEWER"))
        self.assertEqual({c["kind"] for c in self.w().briefing.carried(route)}, {"CHALLENGE", "ADJUDICATION"})
        self.complete_item(route)

    def test_humans_unbound_revoked_answer_is_human_held(self):
        r = self.answer_item(human=True)
        self.revoke(r["id"])
        (route,) = self.recovery()
        self.assertEqual((route.target, route.holder), ({"record": r["id"]}, "HUMAN"))
        self.complete_item(route)

    def superseded(self, blocked):
        r1 = self.answer_item(human=True)
        r2 = self.answer_item(human=True, supersedes=(r1["id"],))
        if blocked:
            challenge = self.challenge(r1["id"])
        self.revoke(r2["id"])
        self.assertTrue(self.w().s.superseded(r1["id"]))
        self.assertEqual(self.w().answer(self.o), r1["id"], "§10.3 answering stays monotone")
        if blocked:
            self.assertTrue([o for o in self.w().obligations if o.kind == "ADJUDICATE" and
                             o.target == {"record": challenge["id"]}], "SD-241: predecessor challenge remains its own obligation")
        (route,) = self.recovery()
        self.assertEqual(route.target, {"record": r2["id"]}, "SD-242: live successor, never superseded answer")
        self.complete_item(route)

    def test_superseded_successor(self):
        self.superseded(False)

    def test_superseded_blocked_predecessor(self):
        self.superseded(True)

    def test_stale_with_no_part_outputs_moved(self):
        r = self.answer_item(read=True)
        outputs = [dict(p.outputs) for p in self.w().items.all[0].parts]
        self.move_read()
        self.assertEqual(outputs, [dict(p.outputs) for p in self.w().items.all[0].parts])
        (route,) = self.recovery()
        self.assertEqual(route.target, {"record": r["id"]})
        self.assertIn("extra.read", str(self.w().briefing.carried(route)))
        self.complete_item(route)

    def test_open_challenge_alone_is_a_wait(self):
        r = self.answer_item()
        c = self.challenge(r["id"])
        self.assertFalse(self.recovery())
        self.assertTrue([o for o in self.w().obligations if o.kind == "ADJUDICATE" and o.target == {"record": c["id"]}])
        self.assertEqual(self.w().items.all[0].discharge(), "OPEN")

    def test_moved_part_keeps_the_13_7_wait(self):
        r = self.answer_item()
        self.revoke(r["id"])
        self.foreign({"records.md": "# Records\nA later part output.\n"})
        self.assertEqual(self.put(self.human_request_at_head(), set_ref=False).decision, "ACCEPT")
        self.assertFalse(self.recovery())
        self.assertEqual(self.w().items.all[0].discharge(), "OPEN")

class AdverseStopped(ItemLevelBuild):
    def test_p8_fail_closed_premise(self):
        self.lost_adverse()

    def test_part_naming_fail_closed_premise(self):
        self.lost_adverse(part=0)

    def test_human_fail_closed_premise(self):
        self.lost_adverse(human=True)

    def completing_route_owed(self, **kwargs):
        """On ``/1`` (and ``/2``, ``/3``) no ``REREVIEW`` is derived (SD-300: "The ``/1`` completing cells stay
        expected failures citing SD-300"); ``/4``'s classes override the completing cells."""
        self.lost_adverse(**kwargs)
        routes = [o for o in self.w().obligations if o.kind == "REREVIEW"]
        self.assertEqual(len(routes), 1, "SD-300: /1 to /3 keep the strand; REREVIEW is derived on ssds-rules/4 only")
        got, _, _ = self.by_reviewer(routes[0], self.item_verdict(self.target))
        self.assertEqual(got.decision, "ACCEPT", got)
        self.assertEqual(self.w().items.all[0].discharge(), "DISCHARGED")

    @unittest.expectedFailure
    def test_p8_completing_route_awaits_manual_10_2(self):
        """SD-300: a known limitation on /1 to /3 (the remedy is cutover to /4)."""
        self.completing_route_owed()

    @unittest.expectedFailure
    def test_part_naming_completing_route_awaits_manual_10_2(self):
        """SD-300: a known limitation on /1 to /3 (the remedy is cutover to /4)."""
        self.completing_route_owed(part=0)

    @unittest.expectedFailure
    def test_human_completing_route_awaits_manual_10_2(self):
        """SD-300: a known limitation on /1 to /3 (the remedy is cutover to /4)."""
        self.completing_route_owed(human=True)

class HumanFallback(ItemLevelBuild):
    def extra_policy(self):
        policy = super().extra_policy()
        names = f'humans = ["{self.human()}", "{self.second}"]'
        return policy.replace(names, f'humans = ["{self.human()}"]')

    def setUp(self):
        super().setUp()
        self.original_second = False

    def test_only_eligible_human_is_the_revoked_judge(self):
        """SD-245: actual signed history, one eligible human, same-judge fallback completes.
        The fresh agent remains in eligible_judges, but the human-held brief selects a human.
        """
        old = self.answer_item(human=True)
        self.revoke(old["id"])
        (route,) = self.recovery()
        w = self.w()
        self.assertEqual(w.readiness(route).state, "READY")
        self.assertEqual({h for h in w.eligible_judges(route) if h.startswith("human:")}, {old["actor"]})
        self.assertEqual(select_judge(w, route).name, old["actor"])
        fresh = with_id({**self.item_verdict(self.target), "provenance": {"attempt": 2, "harness": "g2r11-human-review"}})
        self.human_at(fresh, second=self.original_second)
        self.assertEqual(self.w().s.status1(old["id"]), "REVOKED", "the old record never regains force")
        self.assertEqual(self.w().answer(self.o), old["id"], "answering stays monotone")
        self.assertEqual(self.w().items.all[0].discharge(), "DISCHARGED")
        self.assertFalse(self.recovery())
