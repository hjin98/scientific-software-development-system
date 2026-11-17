"""Gate-lift plan §4.10, L8m: derivation-only cases of the attention owner on ``ssds-rules/3`` (readings R182-R191;
SD-210, SD-213, SD-216). **Derivation-only:** these ledgers are synthetic chains (``_scenario.Scenario`` with its
genesis on ``ssds-rules/3``) whose records are written straight into admission entries, so no Admission step runs.
They pin what the real derivation derives for states signed Admission can reach (and, where a case says so, injected
ones it cannot: an equal-position tie). Signed-Admission cases are in ``test_gate_lift_l8m_admission``. Expected values
come from the detailing's text, S-19 to S-21 and the cases they name, never from the code under test.
"""

from __future__ import annotations

import unittest

from ssds.derivation import Attentions, Workflow
from ssds.derivation.attention import BUDGET, FE, NO_JUDGE, OFFER, REMEDY
from ssds.derivation.workflow import FE_WAIT_ATTENTION, READY, WAITING
from ssds.ledger.read import L8KN_RULESET, with_id

from ._fixtures import record
from ._scenario import HUMAN_B, OWNER, Scenario, adjudication, agent, attested, challenge, judgment, on_record
from .test_gate_lift_l8d import Object
from .test_gate_lift_l8f import on
from .test_phase_g_step2b import DOC, FILES, digest
from .test_phase_g_step2d import quarantining

HUMAN = "human:SHA256:test"


def rules3(sc: Scenario) -> Scenario:
    """The scenario's genesis on ``ssds-rules/3`` (as ``test_gate_lift_l8i_modes.scenario``); before any other entry."""

    assert len(sc.entries) == 1
    genesis = sc.entries[0]["lifecycle"]
    sc.entries[0]["lifecycle"] = with_id({**genesis, "ruleset": {**genesis["ruleset"], "system": L8KN_RULESET}})
    return sc


def hd(attention: str, outcome: str, *, actor: str = HUMAN, supersedes=(), frame="ADMITTED", note: int = 0) -> dict:
    fields = {"content_ref": {"digest": "sha256:" + "c" * 64}} if outcome == "ANSWER" else {}
    rec = record("HUMAN_DECISION", target={"obligation": attention}, outcome=outcome, actor=actor, fields=fields,
                 supersedes=supersedes, frame=frame)
    return with_id({**rec, "provenance": {"attempt": note}}) if note else rec


def finding(materiality: str = "MATERIAL", note: int = 1) -> dict:
    rec = record("FINDING", target={"units": ["doc"]}, actor=HUMAN, fields={"materiality": materiality})
    return with_id({**rec, "provenance": {"attempt": note}})


def attentions(w: Workflow) -> list:
    return [o for o in w.obligations if o.kind == "HUMAN_ATTENTION"]


def find(w: Workflow, **target):
    found = [o for o in attentions(w) if all(o.target.get(k) == v for k, v in target.items())]
    return found[0] if found else None


class Notification(unittest.TestCase):
    """A report's attention on ``/3``: counting, acting, force and loss (T6)."""

    def setUp(self) -> None:
        self.sc = rules3(Scenario(DOC, FILES))
        self.report = finding()
        self.sc.admit(self.report)
        self.a = find(self.w(), report=self.report["id"])
        self.assertIsNotNone(self.a)

    def w(self) -> Workflow:
        return Workflow(self.sc.derive())

    def counted(self):
        return Attentions.of(self.w()).count(self.a.id, "REPORT_NOTIFICATION")

    def test_first_in_force_counts_and_closes(self) -> None:
        first, second = hd(self.a.id, "ACKNOWLEDGE"), hd(self.a.id, "MOOT")
        self.sc.admit(first)
        self.sc.admit(second)
        self.assertEqual(self.counted().counted, first["id"])
        self.assertIsNone(find(self.w(), report=self.report["id"]))

    def test_a_nonhuman_or_unallowed_record_never_counts(self) -> None:
        self.sc.admit(hd(self.a.id, "ACCEPT"))
        self.sc.admit(with_id({**hd(self.a.id, "ACKNOWLEDGE", actor=agent("x")), "actor_class": "AGENT"}))
        self.assertIsNone(self.counted().counted)
        self.assertIsNotNone(find(self.w(), report=self.report["id"]))

    def test_an_equal_position_tie_conflicts(self) -> None:
        """Injected (Admission never admits two answers to one attention in one request, R186)."""

        one, two = hd(self.a.id, "ACKNOWLEDGE"), hd(self.a.id, "MOOT")
        self.sc.admit(one, two)
        w = self.w()
        a = find(w, report=self.report["id"])
        self.assertIsNotNone(a, "no answer counts")
        self.assertEqual(Attentions.of(w).count(a.id, "REPORT_NOTIFICATION").conflict,
                         tuple(sorted((one["id"], two["id"]))))
        self.assertEqual(w.readiness(a).state, WAITING)
        self.assertIn("conflicting answers", w.readiness(a).waiting_on[0])

    def test_a_blocked_or_revoked_answer_reopens(self) -> None:
        answer = hd(self.a.id, "ACKNOWLEDGE")
        self.sc.admit(answer)
        self.assertIsNone(find(self.w(), report=self.report["id"]))
        blocking = challenge({"record": answer["id"]}, blocking=True, actor=HUMAN_B)
        self.sc.admit(blocking)
        reopened = find(self.w(), report=self.report["id"])
        self.assertIsNotNone(reopened, "a blocked answer stops counting")
        self.assertEqual(self.w().readiness(reopened).state, READY)
        self.sc.admit(adjudication(blocking["id"], "UPHELD"))
        self.assertIsNotNone(find(self.w(), report=self.report["id"]), "revoked: still reopened")

    def test_a_replacement_blocked_revives_nothing(self) -> None:
        first = hd(self.a.id, "ACKNOWLEDGE")
        self.sc.admit(first)
        second = hd(self.a.id, "MOOT", supersedes=[first["id"]])
        self.sc.admit(second)
        self.assertEqual(self.counted().counted, second["id"])
        self.sc.admit(challenge({"record": second["id"]}, blocking=True, actor=HUMAN_B))
        self.assertIsNone(self.counted().counted, "the corrected answer stays superseded")
        self.assertIsNotNone(find(self.w(), report=self.report["id"]))

    def test_a_foreign_supersession_is_ignored_for_counting(self) -> None:
        first = hd(self.a.id, "ACKNOWLEDGE")
        self.sc.admit(first)
        self.sc.admit(hd(self.a.id, "MOOT", actor=OWNER, supersedes=[first["id"]]))
        self.assertEqual(self.counted().counted, first["id"])

    def test_a_pre_loss_answer_is_withheld_and_the_attention_reopens(self) -> None:
        self.sc.admit(hd(self.a.id, "ACKNOWLEDGE"))
        self.assertIsNone(find(self.w(), report=self.report["id"]))
        self.sc.recovery()
        self.assertIsNotNone(find(self.w(), report=self.report["id"]), "withheld by the loss boundary (cont)")

    def test_matching_bytes_never_revive(self) -> None:
        answer = hd(self.a.id, "ACKNOWLEDGE")
        self.sc.admit(answer)
        self.sc.recovery()
        self.assertIsNone(self.counted().counted)


class Acting(unittest.TestCase):
    """T6: acting is Manual §5.2's (``State.acts``): a record declaring an integrated enactment's frame counts; one
    declaring a frame that is not integrated does not."""

    def test_an_integrated_frame_answer_counts_and_a_nonacting_one_does_not(self) -> None:
        sc = rules3(Scenario(DOC, FILES))
        report = finding()
        sc.admit(report)
        a = find(Workflow(sc.derive()), report=report["id"])
        _, result = sc.integrate({"doc.md": "# Doc\nchanged\n"}, agent("impl"), "t-1")
        x = result["target"]["transformation"]
        acting = hd(a.id, "ACKNOWLEDGE", frame={"transformation": x})
        self.assertTrue(sc.derive().s.acts(result["id"]))
        sc.admit(acting)
        self.assertEqual(Attentions.of(Workflow(sc.derive())).count(a.id, "REPORT_NOTIFICATION").counted, acting["id"])

        sc2 = rules3(Scenario(DOC, FILES))
        sc2.admit(report)
        nonacting = hd(a.id, "ACKNOWLEDGE", frame={"transformation": "sha256:" + "e" * 64})
        sc2.admit(nonacting)
        self.assertIsNone(Attentions.of(Workflow(sc2.derive())).count(a.id, "REPORT_NOTIFICATION").counted)


class NoJudge(unittest.TestCase):
    """T8's no-eligible-judge condition (SD-213; R183, R188): an agent's foreign ``REJECT`` vetoing an attested
    ``ABSORB`` derives a route-less disagreement waiting on "no eligible judge" (L8f's R161 case), on ``/3``."""

    ROOT = "human:SHA256:root"
    POLICY = f'schema = 1\n[domains.""]\nowner = "{ROOT}"\nadjudicators = ["{ROOT}"]\n'

    def setUp(self) -> None:
        self.sc = rules3(Scenario(DOC, {**FILES, "notes.md": "n\n"}, policy=self.POLICY))
        quarantining(self.sc)
        self.position_before = self.sc.position
        a = digest(self.sc, 1)
        absorb = judgment("INTAKE_DISPOSITION", {"absorption": a}, "ABSORB", actor=HUMAN_B, basis=[on(a)])
        self.sc.admit(*attested(absorb))
        self.reject = judgment("INTAKE_DISPOSITION", {"absorption": a}, "REJECT", actor=agent("x"),
                               actor_class="AGENT", basis=[on(a)])
        self.onset = self.sc.position
        self.sc.admit(self.reject)

    def w(self) -> Workflow:
        return Workflow(self.sc.derive())

    def disagreement(self, w):
        found = [o for o in w.of_kind("ADJUDICATE_DISAGREEMENT") if o.target == {"record": self.reject["id"]}]
        return found[0] if found else None

    def test_ready_then_waiting_with_the_veto_kept(self) -> None:
        w = self.w()
        o = self.disagreement(w)
        self.assertIsNotNone(o)
        self.assertEqual(w.readiness(o).waiting_on, ("no eligible judge",))
        a = find(w, waiting=o.id)
        self.assertEqual(a.params, {"onset": self.onset})
        self.assertEqual(w.readiness(a).state, READY)
        self.sc.admit(hd(a.id, "MOOT"))  # an X cell: never counts
        self.assertEqual(self.w().readiness(find(self.w(), waiting=o.id)).state, READY)
        answer = hd(a.id, "ACKNOWLEDGE")
        self.sc.admit(answer)
        w = self.w()
        a2 = find(w, waiting=o.id)
        self.assertEqual(a2.id, a.id, "the same occurrence")
        self.assertEqual(w.readiness(a2), type(w.readiness(a2))(
            WAITING, (f"answered by {answer['id']} (ACKNOWLEDGE); still waits on {REMEDY[NO_JUDGE]}",)))
        self.assertEqual(w.readiness(self.disagreement(w)).waiting_on, ("no eligible judge",), "the veto stands")

    def test_onset_absent_before_first_appearance_and_cold_equals_warm(self) -> None:
        cold = Workflow(self.sc.derive())
        a = find(cold, waiting=self.disagreement(cold).id)
        self.sc.admit(finding(note=5))  # an unrelated admission keeps the occurrence
        warm = self.w()
        warm.at(self.sc.position - 2).obligations  # noqa: B018 - warm the history's cache
        self.assertEqual(find(warm, waiting=self.disagreement(warm).id).id, a.id)
        earlier = Workflow.historical(self.sc.derive().s.h, self.onset - 1)
        self.assertIsNone(self.disagreement(earlier), "the obligation is not derived before its onset")
        self.assertFalse([o for o in attentions(earlier) if o.target == {"waiting": self.disagreement(cold).id}])
        self.assertEqual(a.params["onset"], self.onset)

    def test_no_onset_bearing_attention_in_base_obligations_or_the_binding_index(self) -> None:
        w = self.w()
        bearing = {o.id for o in attentions(w) if "onset" in o.params}
        self.assertTrue(bearing)
        self.assertFalse(bearing & {o.id for o in w.base_obligations})
        self.assertFalse(bearing & set(w.binding_index()))


class Intake(unittest.TestCase):
    """T8's F-e and spent-budget conditions (R188): the attention is derived and named by the step's wait, which
    stays."""

    def test_fe_restores_its_attention_and_keeps_the_wait(self) -> None:
        sc = rules3(Scenario(DOC, FILES))
        sc.manifest = "schema = [\n"
        sc.absorb({})
        w = Workflow(sc.derive())
        step = next(o for o in w.obligations if o.kind == "INTAKE" and o.target.get("absorption") == "")
        a = find(w, intake=step.id)
        self.assertIsNotNone(a, "S-3's waits: HUMAN_ATTENTION, restored (R147's carried assertion)")
        self.assertEqual(a.params, {"reason": "F-e", "onset": sc.position - 1})
        self.assertEqual(w.readiness(step), type(w.readiness(step))(WAITING, (FE_WAIT_ATTENTION.format(attention=a.id),)))
        self.assertEqual(w.readiness(a).state, READY)
        answer = hd(a.id, "ANSWER")
        sc.admit(answer)
        w = Workflow(sc.derive())
        self.assertEqual(w.readiness(step).state, WAITING, "the F-e impossibility remains")
        self.assertEqual(w.readiness(find(w, intake=step.id)).state, WAITING)
        self.assertIn(answer["id"], w.readiness(find(w, intake=step.id)).waiting_on[0])

    def test_budget(self) -> None:
        sc = rules3(Scenario(DOC, {**FILES, "notes.md": "n\n"}, policy="schema = 1\n[workflow]\nbudget = 1\n"))
        quarantining(sc)
        ob = Object.__new__(Object)
        ob.sc, ob.a, ob.counter = sc, digest(sc, 1), 0
        ob.delta = {"absorption": ob.a, "key": ["doc.a", "scope"]}
        (step,) = [o for o in Workflow(sc.derive()).obligations if o.kind == "INTAKE" and o.target == ob.delta]
        ob.result(step)
        w = Workflow(sc.derive())
        a = find(w, intake=step.id)
        self.assertIsNotNone(a)
        self.assertEqual(a.params["reason"], "budget")
        self.assertIn(a.id, w.readiness(step).waiting_on[0])
        sc.admit(hd(a.id, "ACKNOWLEDGE"))
        w = Workflow(sc.derive())
        self.assertEqual(w.intake_iterations(step), 1, "an answer never resets the count")
        self.assertEqual(w.readiness(step).state, WAITING)
        ob.classify(ob.delta)
        w = Workflow(sc.derive())
        self.assertIsNone(find(w, intake=step.id), "a standing classification discharges the step first")


class BudgetEpisodes(unittest.TestCase):
    """T8 and T3 for a spent budget: discharge ends the condition; its return is a new occurrence, with a new id, that
    the old answer does not answer (``reuse_episode``); the ended occurrence's answer cannot be corrected
    (``OBLIGATION_NOT_DERIVED``, the D4 reading of S-22's exception); a second answer to the waiting one is
    ``OBLIGATION_ANSWERED``. Codes are read from the real ``Legality`` and authorization owner at this head, with its
    classification (R186)."""

    def setUp(self) -> None:
        self.sc = rules3(Scenario(DOC, {**FILES, "notes.md": "n\n"}, policy="schema = 1\n[workflow]\nbudget = 1\n"))
        quarantining(self.sc)
        ob = Object.__new__(Object)
        ob.sc, ob.a, ob.counter = self.sc, digest(self.sc, 1), 0
        ob.delta = {"absorption": ob.a, "key": ["doc.a", "scope"]}
        self.ob = ob
        (self.step,) = [o for o in Workflow(self.sc.derive()).obligations
                        if o.kind == "INTAKE" and o.target == ob.delta]
        ob.result(self.step)
        self.first = find(Workflow(self.sc.derive()), intake=self.step.id)
        self.answer = hd(self.first.id, "ACKNOWLEDGE")
        self.sc.admit(self.answer)

    def codes(self, rec: dict) -> set[str]:
        from ssds.admission.authorize import _record_codes
        from ssds.admission.legality import Legality

        legality = Legality(self.sc.derive())
        classification = legality.classification
        self.sc.admit(rec)
        try:
            return _record_codes(rec, None, self.sc.derive(), None, None, frozenset(), classification) \
                | legality.codes(rec)
        finally:
            self.sc.entries.pop()

    def test_a_second_answer_to_the_waiting_condition(self) -> None:
        self.assertEqual(self.codes(hd(self.first.id, "ANSWER")), {"OBLIGATION_ANSWERED"})
        self.assertEqual(self.codes(hd(self.first.id, "ANSWER", supersedes=[self.answer["id"]])), set(),
                         "the author's correction is admissible")
        self.assertEqual(self.codes(hd(self.first.id, "MOOT")), {"OBLIGATION_OUTCOME_INVALID", "OBLIGATION_ANSWERED"})

    def test_end_and_return(self) -> None:
        c = self.ob.classify(self.ob.delta)
        self.assertIsNone(find(Workflow(self.sc.derive()), intake=self.step.id), "discharged: the condition ended")
        self.assertEqual(self.codes(hd(self.first.id, "ANSWER", supersedes=[self.answer["id"]])),
                         {"OBLIGATION_NOT_DERIVED"}, "an ended condition's answer is not corrected")
        self.sc.admit(challenge({"record": c["id"]}))
        w = Workflow(self.sc.derive())
        second = find(w, intake=self.step.id)
        self.assertIsNotNone(second, "the condition returned")
        self.assertNotEqual(second.id, self.first.id, "a new occurrence, a new onset")
        self.assertEqual(second.params["onset"], self.sc.position - 1)
        self.assertEqual(w.readiness(second).state, READY, "the old answer does not answer it")


class MaterialityUpgrade(unittest.TestCase):
    """T5: an amendment request whose target becomes D2 is upgraded MATERIAL -> CRITICAL; on ``/3`` its attention keeps
    its id and its answer (SD-216; ``materiality_rekeys``). On ``/1`` the baseline rekeys it, so it is asked again."""

    def scenario(self, three: bool):
        from ._scenario import integrate as integrate_change
        from ._scenario import submit
        from .test_reports import FILES as RFILES
        from .test_reports import MANIFEST, report

        sc = Scenario(MANIFEST, RFILES)
        if three:
            rules3(sc)
        t = report("AMENDMENT_REQUEST", ["arch"], materiality="MATERIAL", reasons=("AUTHORITY_DEFECT",))
        sc.admit(t)
        w = Workflow(sc.derive())
        (a,) = [o for o in attentions(w) if o.target == {"report": t["id"]}]
        sc.admit(hd(a.id, "ACKNOWLEDGE"))
        x, cand, _ = submit(sc, {}, agent("restructurer"), "t-1", manifest=MANIFEST.replace('kind = "D3"', 'kind = "D2"'))
        integrate_change(sc, x, cand)
        w = Workflow(sc.derive())
        return t, a, w

    def test_on_3(self) -> None:
        from ssds.derivation.reports import Reports

        t, a, w = self.scenario(True)
        self.assertEqual(Reports(w).materiality(t["id"])[0], "CRITICAL", "upgraded")
        self.assertEqual([o for o in attentions(w) if o.target == {"report": t["id"]}], [], "the answer still counts")

    def test_on_1(self) -> None:
        t, a, w = self.scenario(False)
        (again,) = [o for o in attentions(w) if o.target == {"report": t["id"]}]
        self.assertNotEqual(again.id, a.id, "the baseline's parameter hash rekeys it (unchanged on /1)")
        self.assertEqual(again.params, {"materiality": "CRITICAL"})


class Offer(unittest.TestCase):
    """T8's unowned-offer condition (L8l's triple): the answer is to the attention only, never a disposition."""

    def setUp(self) -> None:
        self.sc = rules3(Scenario('[[unit]]\nid = "work"\nkind = "D3"\nscope = [{file = "work.md"}]',
                                  {"work.md": "before"}))
        base = self.sc.head
        offered = self.sc.add_tree(self.sc.trees[base].replace({"work.md": b"copied"}))
        offer = with_id({**record("INTAKE_OFFER", target={"commit": offered, "base": base}),
                         "provenance": {"locator": "isolated:fixture"}, "recorded_at": "2026-11-14T00:00:01Z"})
        self.sc.admit(offer)
        self.offer = offer["id"]
        for outcome, attest in (("REJECT", False), ("ABSORB", True)):
            disposition = judgment("INTAKE_DISPOSITION", {"offer": self.offer}, outcome,
                                   basis=[on_record(self.offer, mode="identity")])
            disposition = with_id({**disposition, "recorded_at": f"2026-11-14T00:00:0{self.sc.position}Z"})
            self.sc.admit(*(attested(disposition) if attest else [disposition]))

    def test_ready_then_waiting_and_never_a_disposition(self) -> None:
        w = Workflow(self.sc.derive())
        a = find(w, offer=self.offer)
        self.assertIsNotNone(a)
        self.assertEqual(set(a.params), {"onset"})
        self.assertEqual(w.readiness(a).state, READY, "the 'awaits L8m' wait is not derived on /3")
        self.assertNotIn(a.id, {o.id for o in w.base_obligations})
        self.assertNotIn(a.id, w.binding_index())
        before = w.intake_dispositions({"offer": self.offer})
        self.sc.admit(hd(a.id, "ACKNOWLEDGE"))
        w = Workflow(self.sc.derive())
        self.assertEqual(w.intake_dispositions({"offer": self.offer}), before)
        self.assertEqual(w.readiness(find(w, offer=self.offer)).state, WAITING)
        self.assertEqual(Attentions.of(w).kind(find(w, offer=self.offer)), OFFER)


class Floors(unittest.TestCase):
    """R191: ``Briefing.unfloored_failures`` reads the latched floor events, never the open attention set."""

    def test_reads_the_event_owner(self) -> None:
        import inspect

        from ssds.derivation.briefing import Briefing

        source = inspect.getsource(Briefing.unfloored_failures)
        self.assertIn("_disagreement_events", source)
        self.assertNotIn("of_kind(\"HUMAN_ATTENTION\")", source)


if __name__ == "__main__":
    unittest.main()
