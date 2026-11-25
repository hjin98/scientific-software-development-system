"""SD-258/SD-259, item 144: bounded /4 REJECT salvage, real signed fixture Admission.

No gate ACCEPT producer, live ledger, publication or network. The earlier-system controls retain R151.
Core bytes are synthetic retained data; this repair checks presence, not their semantic adequacy.
"""
from dataclasses import replace
from functools import partial
from unittest import mock

from ssds.admission.genesis import admit_genesis
from ssds.admission.request import BoundaryRefused, request_message
from ssds.derivation import Workflow
from ssds.interface.render import Renderer
from ssds.ledger.read import CUTOVER_RULESET, human_key_id, record_violations, with_id

from ._cutover4_dispatch_fixture import Cutover4DispatchFixture
from ._fixtures import commit, git, human_key, record, sshsig
from .test_admission_requests import stored
from .test_gate_lift_l8e import D, Ledger


def rendered_core(w, gate):
    head = {"label": "QUALIFIED", "position": w.s.n, "digest": w.s.h.chain.entries[w.s.n].digest}
    brief = Renderer(w, head, lambda *_: None).brief(gate)
    return stored({"evidence_core": dict(brief.sections)["1. Evidence core"]})


class GateLedger(Ledger):
    SYSTEM = CUTOVER_RULESET

    def setUp(self):
        # Existing fixture opt-in; the production genesis restriction remains in force.
        with mock.patch("tests.ssds.test_admission_requests.admit_genesis",
                        partial(admit_genesis, fixture_ruleset=True)):
            super().setUp()

    def holder_policy(self):
        return f'gate_holders = ["{self.human()}"]\n'

    def spec(self, **overrides):
        self.private_b, self.public_b = human_key(self.root, "non-holder")
        (self.product / ".ssds/policy.toml").write_text(
            'schema = 1\n[domains.D3]\ngates = ["ordinary"]\n' + self.holder_policy())
        self.baseline = commit(self.product, "fixture gate policy")
        overrides["modes"] = {"guide": {"mode": "NATIVE", "ruleset": self.SYSTEM},
                              "*": {"mode": "UNGOVERNED"}}
        return super().spec(system=self.SYSTEM, human_keys=(self.public, self.public_b), **overrides)

    def reject(self, *, gate="ordinary", core=D, actor=None, adequacy="INADEQUATE"):
        return record("GATE_DECISION", target={"gate": gate, "subject": self.triple(), "core": core},
                      outcome="REJECT", actor=actor or self.human(),
                      fields={"adequacy": adequacy, "qualification": "UNQUALIFIED"})

    def send(self, *records, objects=None, private=None, actor=None):
        req = self.request(list(records), base_position=len(self.entries()) - 1)
        req["objects"] = objects or {}
        req["binding"] = {"human": {"actor": actor or self.human(),
                                    "signature": sshsig(private or self.private, request_message(req))}}
        return self.admission.admit(req, self.baseline)

    def assert_dropped(self, rec, code, **kwargs):
        self.assertEqual(record_violations(rec), [], "schema-valid counterexample first")
        got = self.send(rec, **kwargs)
        self.assertEqual(got.decision, "REJECT", got)
        self.assertIn(code, dict(got.refused).get(rec["id"], ()), "SD-258/SD-259: its own check refuses it")
        self.assertNotIn(rec["id"], got.admitted)
        self.assertNotIn(rec["id"], self.replayed())
        return got


class Rejects4(GateLedger):
    def test_a_valid_historical_gate_target_is_not_a_nonexistent_revision(self):
        """SD-258/SD-259; Manual §8.3 steps 2/6, §5.10 (d): existence, never currency for a REJECT."""
        w = Workflow(self.admission_support())
        (gate,) = w.of_kind("GATE")
        old = dict(gate.target["subject"])
        objects = rendered_core(w, gate)
        path = self.product / "guide.md"
        path.write_text(path.read_text() + "\nA later subject revision.\n")
        moved = commit(self.product, "a later fixture revision")
        self.admission = replace(self.admission, product=self.product)
        self.admission.admit(self.human_request([]), moved)
        self.baseline = moved
        self.assertNotEqual(self.triple()["rev"], old["rev"])
        rec = with_id({**self.reject(core=next(iter(objects))), "target": {**gate.target, "core": next(iter(objects))}})
        got = self.send(rec, objects=objects)
        self.assertIn(rec["id"], got.admitted, "SD-258/SD-259: a valid late REJECT remains never-lost")
        self.assertIn(rec["id"], self.replayed())
        w = Workflow(self.admission_support())
        (current,) = w.of_kind("GATE")
        self.assertIsNone(w.answer(current), "Manual §5.10: the old triple does not veto the new one")

    def test_r151_twin_drops_the_nonexistent_gate_and_core(self):
        """SD-258/SD-259 change only /4; R151's earlier fixture and expected value are untouched."""
        self.assert_dropped(self.reject(gate="g", adequacy="ADEQUATE"), "REF_TARGET")

    def test_coreless_holder_reject_is_refused(self):
        self.assert_dropped(self.reject(), "REF_OBJECT")

    def test_nonexistent_gate_with_a_retained_core_is_refused(self):
        objects = stored({"fixture": "retained core"})
        self.assert_dropped(self.reject(gate="not-a-gate", core=next(iter(objects))), "REF_TARGET", objects=objects)

    def test_authenticated_nonholder_cannot_veto(self):
        objects = stored({"fixture": "retained core"})
        actor = human_key_id(self.public_b)
        rec = self.reject(core=next(iter(objects)), actor=actor)
        got = self.assert_dropped(rec, "AUTH_ACTOR", objects=objects, private=self.private_b, actor=actor)
        w = Workflow(self.admission_support())
        (gate,) = w.of_kind("GATE")
        self.assertIsNone(w.answer(gate), "SD-258/SD-259: a non-holder has no veto")
        self.assertNotIn("AUTH_ENVELOPE", got.reasons, "trusted, authenticated human; holder check discriminates")

    def admission_support(self):
        from ssds.derivation import derive
        return derive(self.admission.chain(), self.trees)

    def test_valid_holder_reject_is_salvaged_and_core_survives_replay(self):
        """SD-258/SD-259 positive control; no revision-first/basis requirement on a REJECT."""
        objects = stored({"fixture": "retained core"})
        core = next(iter(objects))
        rec = self.reject(core=core)
        got = self.send(rec, objects=objects)
        self.assertEqual(got.decision, "ACCEPT", got)  # 7b0 slice 1: valid /4 REJECT's ordinary path is built.
        self.assertIn(rec["id"], got.admitted, "SD-258/SD-259: valid holder REJECT kept")
        s = self.admission_support().s
        self.assertIn(rec["id"], s.records)
        self.assertEqual(s.h.objects[core], objects[core].encode(), "SD-258: retain target.core without a refs alias")
        w = Workflow(self.admission_support())
        (gate,) = w.of_kind("GATE")
        self.assertEqual(w.discharge(gate), "REFUSED")
        second = self.reject(core=core, adequacy="ADEQUATE")
        got = self.send(second)  # core from the ledger alone, no resubmitted object
        self.assertIn(second["id"], got.admitted, "SD-258: an already-retained core is present")
        self.assertIn(second["id"], self.replayed())

    def test_invalid_gate_does_not_drop_an_unrelated_never_lost_finding(self):
        rec = self.reject()
        finding = self.as_human(record("FINDING", target={"units": ["guide"]},
                                      fields={"materiality": "ROUTINE"}))
        got = self.send(rec, finding)
        self.assertEqual(set(got.admitted), {finding["id"]}, "SD-258/SD-259: only the invalid REJECT is dropped")
        self.assertEqual(self.replayed() & {rec["id"], finding["id"]}, {finding["id"]})

    def test_core_bytes_must_match_their_digest(self):
        objects = stored({"fixture": "retained core"})
        core = next(iter(objects))
        self.assert_dropped(self.reject(core=core), "REF_OBJECT", objects={core: "wrong bytes"})

    def test_f1_still_refuses_both_gate_outcomes_before_validation(self):
        for outcome in ("REJECT", "ACCEPT"):
            rec = with_id({**self.reject(adequacy="ADEQUATE"), "outcome": outcome})
            with self.assertRaises(BoundaryRefused):
                self.f1().admit(self.human_request([rec]), self.baseline)


class MissingHolders4(GateLedger):
    def holder_policy(self):
        return ""

    def test_undesignated_authenticated_human_cannot_veto(self):
        """SD-258 / S-34 C73 A, SR1: absent designation authorizes nobody on /4 (SD-259)."""
        objects = stored({"fixture": "retained core"})
        actor = human_key_id(self.public_b)
        rec = self.reject(core=next(iter(objects)), actor=actor)
        got = self.assert_dropped(rec, "AUTH_ACTOR", objects=objects, private=self.private_b, actor=actor)
        from ssds.derivation import derive
        w = Workflow(derive(self.admission.chain(), self.trees))
        (gate,) = w.of_kind("GATE")
        self.assertEqual(w.eligible_judges(gate), (), "SD-258 / SR1: policy designates no holder")
        self.assertEqual(w.discharge(gate), "OPEN", "SD-258 / SR1: no unauthorized veto")
        self.assertIsNone(w.answer(gate))
        self.assertNotIn("AUTH_ENVELOPE", got.reasons, "authenticated human; holder check discriminates")


class EmptyHolders4(MissingHolders4):
    def holder_policy(self):
        return "gate_holders = []\n"


class Earlier1(GateLedger):
    SYSTEM = "ssds-rules/1"

    def test_r151_invalid_gate_reject_remains_salvaged(self):
        """SD-259: earlier systems retain the disclosed invalid-gate/core salvage behavior."""
        rec = self.reject(gate="g", adequacy="ADEQUATE")
        got = self.send(rec)
        self.assertEqual((got.decision, got.reasons), ("REJECT", ("SCHEMA_UNSUPPORTED",)))
        self.assertIn(rec["id"], got.admitted, "SD-259: no earlier-system reclassification")
        self.assertIn(rec["id"], self.replayed())


class Earlier2(Earlier1):
    SYSTEM = "ssds-rules/2"


class Earlier3(Earlier1):
    SYSTEM = "ssds-rules/3"


class NativeD2(Cutover4DispatchFixture):
    def historical_frame_gate(self, conflict=False):
        self.prepare_assessed(changed=True)
        self.cutover()
        w = self.frame_workflow()
        (gate,) = [g for g in w.of_kind("GATE") if g.target["subject"]["subject"] == "s1"]
        old = dict(gate.target["subject"])
        objects = rendered_core(w, gate)
        git(self.product, "checkout", "-q", "--detach", self.head())
        if conflict:
            (self.product / "pkg/a.py").write_text("a = 3\n")
        else:
            (self.product / "pkg/sub/u.py").write_text("u = 2\n")
        moved = commit(self.product, "a later head changes the pending frame")
        req = self.request([], base_position=len(self.entries()) - 1)
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        self.admission.admit(req, moved)
        if conflict:
            self.assertFalse(self.frame().exists)
        else:
            self.assertNotEqual(self.frame_workflow().s.cur("s1"), old["rev"])
        s = self.state()
        self.assertFalse(any(s.h.view(k).rev("s1") == old["rev"] for k in range(s.n + 1)),
                         "the target existed only in a Native frame, not admitted content")
        rec = record("GATE_DECISION", target={**gate.target, "core": next(iter(objects))}, outcome="REJECT",
                     actor=self.human(), frame={"transformation": self.x},
                     fields={"adequacy": "INADEQUATE", "qualification": "UNQUALIFIED"})
        req = self.request([rec], base_position=len(self.entries()) - 1)
        req["objects"] = objects
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        got = self.admit(req)
        self.assertIn(rec["id"], got.admitted, "SD-258/SD-259: valid historical frame gate, not currency")
        self.assertIn(rec["id"], self.state().records)

    def test_historical_native_frame_gate_is_still_a_valid_target(self):
        """SD-258/SD-259; Manual §5.10 (d), §8.3 steps 2/6, in both D1 and D2."""
        self.historical_frame_gate()

    def test_historical_native_gate_survives_a_current_merge_conflict(self):
        """SD-258/SD-259: a once-existing gate is still a valid adverse target (§5.10 (d))."""
        self.historical_frame_gate(conflict=True)

    def test_wrong_frame_revision_is_refused_but_valid_native_reject_needs_no_revision_assessment(self):
        """SD-258/SD-259; GP-2 wrong-revision probe and N6's ACCEPT-only revision-first rule."""
        self.prepare_assessed()
        self.cutover()
        w = self.frame_workflow()
        (gate,) = [g for g in w.of_kind("GATE") if g.target["subject"]["subject"] == "s1"]
        objects = stored({"fixture": "native frame core"})
        rec = record("GATE_DECISION", target={**gate.target, "core": next(iter(objects))}, outcome="REJECT",
                     actor=self.human(), frame={"transformation": self.x},
                     fields={"adequacy": "INADEQUATE", "qualification": "UNQUALIFIED"})
        bad = with_id({**rec, "target": {**rec["target"], "subject": {**gate.target["subject"], "rev": D}}})
        for r, admitted in ((bad, False), (rec, True)):
            req = self.request([r], base_position=len(self.entries()) - 1)
            req["objects"] = objects
            req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
            got = self.admit(req)
            self.assertEqual(r["id"] in got.admitted, admitted, "SD-258/SD-259: exact frame gate target")
            if not admitted:
                self.assertIn("REF_TARGET", dict(got.refused)[r["id"]])
            else:
                self.assertNotIn("OBLIGATION_REVIEW_OPEN", dict(got.refused).get(r["id"], ()), "N6: REJECT exempt")
                self.assertIn(r["id"], self.state().records)
                self.assertEqual(self.frame_workflow().discharge(gate), "REFUSED")


class NativeD1(NativeD2):
    DOMAIN = "D1"
