"""G2 revision 11 repair: S-30 invariant (ii), rows 1/2(a), SD-241/242.
Signed Admission on scratch ledgers; an open-only challenge suppresses recovery of
lost siblings. Independent loss and supersession do not suppress that recovery.
"""
from ssds.ledger.read import with_id
from ._fixtures import record
from ._scenario import content
from .test_gate_lift_g2r11_item_level import ItemLevelBuild


class ItemLevelWait(ItemLevelBuild):
    def sibling(self, *, human=False, read=False):
        r1 = self.answer_item()
        self.revoke(r1["id"])
        (route,) = self.recovery()
        if human:
            r3 = self.answer_item(human=True, read=read)
        else:
            verdict = self.item_verdict(self.target)
            if read:
                verdict = with_id({**verdict, "basis": verdict["basis"] +
                                  [content("extra.read", self.w().s.cur("extra.read"))]})
            got, r3, _ = self.by_reviewer(route, verdict)
            self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        self.assertEqual(self.w().discharge(self.o), "DISCHARGED")
        return r1, r3

    def wait(self, *, blocking=True, human=False):
        r1, r3 = self.sibling(human=human)
        c = self.challenge(r3["id"])
        if not blocking:
            # §5.3: PROVISIONAL is a blocking challenge under an override, not
            # a nonblocking challenge (which leaves the record CLEAR). This
            # override permits no REVIEW continuation, so S-30(ii) still waits.
            override = record("RISK_OVERRIDE", target={"record": c["id"]}, actor=self.human(),
                              fields={"continuation": {"subjects": [], "items": [], "kinds": []}})
            self.assertIn(override["id"], self.human_put(override).admitted)
        w = self.w()
        self.assertEqual(w.s.status1(r1["id"]), "REVOKED")
        self.assertEqual(w.s.status1(r3["id"]), "BLOCKED" if blocking else "PROVISIONAL")
        self.assertEqual(w.answer(self.o), r1["id"], "S-30(v): answered is monotone")
        self.assertEqual(w.discharge(self.o), "OPEN")
        self.assertEqual(w.items.all[0].discharge(), "OPEN")
        self.assertTrue(any(o.kind == "ADJUDICATE" and o.target == {"record": c["id"]}
                            for o in w.obligations))
        self.assertFalse(self.recovery(), "S-30(ii): WAIT ADJUDICATE; no route around an open-only challenge")

    def test_blocked_sibling_suppresses_revoked_answer_revalidation(self):
        self.wait()

    def test_provisional_sibling_suppresses_revoked_answer_revalidation(self):
        self.wait(blocking=False)

    def test_human_unbound_blocked_sibling_suppresses_revalidation(self):
        self.wait(human=True)

    def test_human_unbound_provisional_sibling_suppresses_revalidation(self):
        self.wait(human=True, blocking=False)

    def test_blocked_and_stale_sibling_does_not_suppress(self):
        r1, r3 = self.sibling(read=True)
        self.challenge(r3["id"])
        self.move_read()
        (route,) = self.recovery()
        self.assertEqual(route.target, {"record": r1["id"]},
                         "S-30(ii): an independently lost sibling suppresses nothing")
        self.complete_item(route)

    def test_superseded_blocked_sibling_does_not_suppress(self):
        r1, r3 = self.sibling(human=True)
        r4 = self.answer_item(human=True, supersedes=(r3["id"],))
        self.challenge(r3["id"])
        self.revoke(r4["id"])
        (route,) = self.recovery()
        self.assertEqual(route.target, {"record": r1["id"]},
                         "S-30(ii): a superseded review cannot suppress recovery")
        self.complete_item(route)


# Selector inputs are controlled below the real selection owner; these do not
# claim issuance coverage (the inherited selector has no production caller, N3).
import unittest
from types import SimpleNamespace
from ssds.dispatcher import FRESH_REVIEWER, Judge, select_judge
from .test_gate_lift_l4e import Reattesting


class SelectorScope(unittest.TestCase):
    def workflow(self, eligible, revoked=()):
        return SimpleNamespace(eligible_judges=lambda o: eligible,
                               revoked_reviews=lambda o: revoked,
                               s=SimpleNamespace(record=lambda r: {"actor": "human:a"}))

    def test_human_held_without_revocation_keeps_existing_selection(self):
        # SD-245 applies after revocation of a work REVIEW, not to every HUMAN
        # obligation (e.g. revalidation of an ACCEPTANCE). REPAIR-2 explicitly
        # preserves this pre-existing selector behavior, not its admissibility.
        w = self.workflow((FRESH_REVIEWER, "human:a"))
        self.assertEqual(select_judge(w, SimpleNamespace(holder="HUMAN")), Judge(FRESH_REVIEWER, "HARNESS"))

    def test_post_revocation_prefers_another_human_over_agent(self):
        w = self.workflow((FRESH_REVIEWER, "human:a", "human:b"), ("revoked-review",))
        self.assertEqual(select_judge(w, SimpleNamespace(holder="HUMAN")), Judge("human:b", "MANUAL"))

    def test_post_revocation_without_humans_selects_none(self):
        # Manual §10.2/§10.3: the holder answers; an unbound answer requires an
        # authenticated human. authorize.authorize rejects a HUMAN envelope
        # (HUMAN is absent from ROLE_TEMPLATES). SD-245's eligible fallback
        # therefore cannot be an agent for this holder (REPAIR-2, N4).
        for eligible in ((FRESH_REVIEWER,), ()):
            with self.subTest(eligible=eligible):
                w = self.workflow(eligible, ("revoked-review",))
                self.assertIsNone(select_judge(w, SimpleNamespace(holder="HUMAN")))

    def test_post_revocation_falls_back_to_same_human(self):
        # SD-245: prefer another human, then any eligible human, including the
        # revoked review's judge; eligibility itself is unchanged (§5.10(f)).
        w = self.workflow((FRESH_REVIEWER, "human:a"), ("revoked-review",))
        self.assertEqual(select_judge(w, SimpleNamespace(holder="HUMAN")), Judge("human:a", "MANUAL"))

    def test_nonhuman_holder_keeps_agent_fallback(self):
        # REPAIR-2 preserves every non-HUMAN path; SD-245 is a preference.
        w = self.workflow((FRESH_REVIEWER,), ("revoked-review",))
        self.assertEqual(select_judge(w, SimpleNamespace(holder="REVIEWER")), Judge(FRESH_REVIEWER, "HARNESS"))


class BriefScope(unittest.TestCase):
    def test_actual_stale_task_result_is_not_called_a_moved_review(self):
        f = Reattesting()
        _, _, result = f.submit_x()
        f.tighten(budget=2)
        (o,) = f.revalidations()
        w = f.w()
        self.assertTrue(w._frame_support(result["target"]["transformation"]).stale_entries(
            result, w.d.frame_of(result["id"])))
        self.assertFalse(any("revalidated review's moved read" in c["why"] for c in w.briefing.carried(o)),
                         "row 2(a)'s moved-review carry is not an I3 task-result carry")

    def test_frame_only_task_result_read_is_not_reported_moved(self):
        # Real derivation with an explicit frame-only read: current in D_n[X],
        # absent at the head. No signed Admission claim for this historical fixture.
        from ssds.derivation.workflow import make
        f = Reattesting()
        x, cand, result = f.submit_x()
        result = with_id({**result, "basis": result["basis"] + [content("records", f.sc.view(cand).rev("records"))]})
        f.sc.entries[-1]["records"][0] = result
        w = f.w()
        framed = w._frame_support(x)
        self.assertTrue(w.d.stale_entries(result, w.d.frame_of(result["id"])))
        self.assertFalse(framed.stale_entries(result, framed.frame_of(result["id"])))
        o = make("REVALIDATE", {"record": result["id"]}, {"for": f.item().obligation.id}, holder="IMPLEMENTER")
        self.assertFalse(any("revalidated review's moved read" in c["why"] for c in w.briefing.carried(o)))

    def test_work_review_moved_read_uses_its_frame(self):
        f = Reattesting()
        x, cand, _ = f.submit_x()
        review = f.review(x, cand, "PASS")
        f.tighten(budget=2)
        (o,) = f.revalidations("REVIEW")
        carried = f.w().briefing.carried(o)
        self.assertTrue(any(c["record"] == review["id"] and "plan.work.item" in c["why"] for c in carried),
                        "row 1/I4: the moved review read is retained")

    def test_acceptance_moved_read_is_not_called_a_review(self):
        from ._scenario import Scenario, HUMAN_B, attested, challenge, on_record
        from .test_obligations import TWO, HUMANS, accept, wf
        sc = Scenario(TWO, {"arch.md": "a\n", "impl.md": "i\n", "spec.toml": "s\n"}, policy=HUMANS)
        premise = accept(sc, "impl", actor=HUMAN_B)
        sc.admit(*attested(premise))
        decision = accept(sc, "arch", basis=[content("arch", sc.rev("arch")), on_record(premise["id"])])
        sc.admit(*attested(decision))
        sc.admit(*attested(challenge({"record": premise["id"]})))
        w = wf(sc)
        (o,) = [o for o in w.of_kind("REVALIDATE") if o.target["record"] == decision["id"]]
        self.assertTrue(w.d.stale_entries(decision, w.d.frame_of(decision["id"])))
        self.assertFalse(any("revalidated review's moved read" in c["why"] for c in w.briefing.carried(o)),
                         "rows 1/2(a) do not change ACCEPT/GATE/PLAN_ACCEPT carries")
