"""7b0 G09/G11-G14/G17, SD-258/259; bounded reader diagnostics are labelled.

Seeded passing history tests eligibility only, never positive Admission.
"""
import dataclasses
import hashlib
import json
import time
import unittest
from unittest import mock

from ssds.admission import engine
from ssds.content import TreeView
from ssds.admission.currency import Currency
from ssds.admission.legality import Legality
from ssds.admission.request import AdmissionHalted, request_message
from ssds.derivation import F, Workflow, derive, gate_preview
from ssds.interface.operations import Refused
from ssds.ledger.read import human_key_id, transformation_id, with_id

from . import test_gate_producer_slice1 as s1
from . import test_gate_lift_l6e_assembled as l6
from . import test_b12_gate_salvage as b12
from ._fixtures import lifecycle_body, record, sshsig, git, commit
from .test_admission_requests import stored


def policy_trial(fixture, chain, text):
    """Reader boundary; this slice builds no policy lifecycle producer."""
    digest = "sha256:" + hashlib.sha256(text.encode()).hexdigest()
    initial = Workflow(derive(chain, fixture.trees)).s.h.ruleset(len(chain.entries) - 1)
    adoption = record("RULESET_ADOPTION", target=None, actor=fixture.human(), fields={**initial, "policy": digest})
    entry = lifecycle_body(len(chain.entries), adoption, obs=fixture.baseline)
    entry["prev"] = chain.entries[-1].digest
    return fixture.admission.trial(chain, entry, {digest: text.encode()})


class TwoHolders(s1.GateFixture):
    def holder_policy(self):
        return 'gate_holders = ' + json.dumps([self.human(), human_key_id(self.public_b)]) + '\n'

    def test_g09_peer_cannot_supersede_but_author_can_reassess(self):
        rec, objects = self.valid()
        self.send(rec, objects=objects)
        actor = human_key_id(self.public_b)
        peer = with_id({**rec, "actor": actor, "supersedes": [rec["id"]]})
        got = self.send(peer, objects=objects, private=self.private_b, actor=actor)
        self.assertEqual(dict(got.refused).get(peer["id"]), ("AUTH_SUPERSEDES",))
        self.assertNotIn(peer["id"], got.admitted)
        replacement_core = stored({"present": "a newly shown opaque reassessment"})
        own = with_id({**rec, "target": {**rec["target"], "core": next(iter(replacement_core))},
                       "supersedes": [rec["id"]], "fields": {"adequacy": "ADEQUATE", "qualification": "UNQUALIFIED"}})
        got = self.send(own, objects=replacement_core)
        self.assertEqual((got.decision, got.admitted), ("ACCEPT", (own["id"],)))
        self.assertTrue(self.workflow().s.superseded(rec["id"]))

    def test_g09_author_cannot_supersede_a_different_real_triple(self):
        rec, objects = self.valid()
        self.assertIn(rec["id"], self.send(rec, objects=objects).admitted)
        (self.product / "guide.md").write_text("# Guide\nA different real target.\n")
        moved = commit(self.product, "new real target for supersession contrast")
        self.admission = dataclasses.replace(self.admission, product=self.product)
        self.admission.admit(self.human_request([]), moved)
        self.baseline = moved
        different = with_id({**self.reject(core=rec["target"]["core"]), "supersedes": [rec["id"]]})
        self.assertNotEqual(different["target"]["subject"], rec["target"]["subject"])
        got = self.send(different)
        self.assertNotIn(different["id"], got.admitted)
        self.assertEqual(dict(got.refused).get(different["id"]), ("AUTH_SUPERSEDES",))
        self.assertFalse(self.workflow().s.superseded(rec["id"]))

    def test_g09_removed_holder_keeps_admitted_reject_veto(self):
        rec, objects = self.valid()
        self.send(rec, objects=objects)
        data = 'schema = 1\n[domains.D3]\ngates = ["ordinary"]\ngate_holders = ["' + human_key_id(self.public_b) + '"]\n'
        d = policy_trial(self, self.admission.chain(), data)
        w = Workflow(d)
        (gate,) = w.of_kind("GATE")
        self.assertNotIn(self.human(), w.eligible_judges(gate))
        self.assertEqual(w.discharge(gate), "REFUSED")
        self.assertTrue(d.j.stands_adverse(rec["id"]))
        self.assertIn(rec["id"], {r["source_record"] for r in gate_preview(w, gate, {})["adverse_and_states"]["rows"]})


class ReaderDefaults(s1.GateFixture):
    def holder_policy(self):
        return ""

    def test_n6_seeded_history_is_ineligible_on4_old_systems_unchanged(self):
        rec, objects = self.valid(adequacy="ADEQUATE")
        rec = with_id({**rec, "outcome": "ACCEPT"})
        chain = self.admission.chain()
        entry = self.admission.admission_entry(chain.entries[-1], self.baseline, b12.D, "ACCEPT", (), [rec], (), self.baseline)
        d = self.admission.trial(chain, entry, {k: v.encode() for k, v in objects.items()})
        expected = [] if self.SYSTEM == "ssds-rules/4" else [rec["id"]]
        self.assertEqual(d.eligible_gate_decisions("guide", "ordinary"), expected)
        if not expected:
            self.assertEqual(d.gterm("guide", "ordinary", lambda _: 2), F)


class ReaderDefaults1(ReaderDefaults):
    SYSTEM = "ssds-rules/1"


class ReaderDefaults2(ReaderDefaults):
    SYSTEM = "ssds-rules/2"


class ReaderDefaults3(ReaderDefaults):
    SYSTEM = "ssds-rules/3"


class ProjectionAndRetention(s1.GateFixture):
    def test_g12_typed_slots_survive_without_prose_inference(self):
        issued = self.issue()
        slots = {name: {"none": "NONE_FOUND"} for name in ("claims", "findings", "delegate_returns", "null_envelope", "variant_search",
                                        "tension_search", "choices", "retention", "unverified_assumptions", "revision_assessments")}
        # Reader fixture beneath projection; no admission claim for these historical slot states.
        rec = self.bind(record("TASK_RESULT", target={"task": issued.envelope["task_id"]}, outcome="COMPLETE",
                               fields={"slots": slots}), issued)
        chain = self.admission.chain()
        entry = self.admission.admission_entry(chain.entries[-1], self.baseline, b12.D, "ACCEPT", (), [rec], (), self.baseline)
        w = Workflow(self.admission.trial(chain, entry))
        core = gate_preview(w, w.of_kind("GATE")[0], {})
        rows = {r["source_slot"]: r for r in core["disclosures"]["rows"] if r["source_record"] == rec["id"]}
        for name, value in slots.items():
            self.assertEqual(rows[name]["value"], value)
            self.assertEqual(rows[name]["asserter"], rec["actor"])
            self.assertEqual(rows[name]["source_state"], "RECORDED")

    def test_g13_quorum_interruption_restart_keeps_core(self):
        rec, objects = self.valid()
        req = self.request([rec], base_position=len(self.entries()) - 1)
        req["objects"] = objects
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        with mock.patch.object(self.admission, "distribute", return_value=None):
            with self.assertRaises(AdmissionHalted):
                self.admission.admit(req, self.baseline)
        appended = len(self.entries())
        restarted = dataclasses.replace(self.admission)
        got = restarted.admit(req, self.baseline)
        self.assertFalse(got.appended)
        self.assertEqual(got.admitted, (rec["id"],))
        self.assertEqual(len(self.entries()), appended)
        self.assertEqual(derive(restarted.chain(), self.trees).s.h.objects[rec["target"]["core"]], next(iter(objects.values())).encode())

    def test_g13_changed_prepared_core_requires_new_signature(self):
        from ssds.cli import Composition
        with mock.patch("ssds.cli.ssds_home", return_value=self.home.root):
            c = Composition("demo", self.product)
            rec = self.reject()
            unsigned = {k: v for k, v in rec.items() if k not in ("id", "actor", "actor_class", "binding")}
            folder, _ = c.prepare("decide", [unsigned], [], self.human())
            request = json.loads((folder / "request.json").read_text())
            (folder / "request-message.txt.sig").write_text(sshsig(self.private, request_message(request)))
            request["objects"][request["records"][0]["target"]["core"]] = '{"changed":true}'
            (folder / "request.json").write_text(json.dumps(request))
            with mock.patch.object(Composition, "boundary", return_value=None):
                got = c.admit_prepared(folder, git(self.product, "symbolic-ref", "--short", "HEAD"), command="decide")
            self.assertEqual(got["decision"], "REJECT")
            self.assertEqual(got["admitted"], ())
            self.assertIn("AUTH_ENVELOPE", got["reasons"])

    def test_n7_scan_cost_measured_without_unowned_threshold(self):
        currency = Currency(self.workflow().d)
        rec, objects = self.valid(gate="nonexistent")
        head = currency.head.s.n
        entry = self.admission.admission_entry(self.admission.chain().entries[-1], self.baseline, b12.D,
                                               "REJECT", (), [rec], (), self.baseline)
        trial = self.admission.trial(self.admission.chain(), entry, {k: v.encode() for k, v in objects.items()})
        started = time.perf_counter()
        with mock.patch.object(engine, "State", wraps=engine.State) as constructed:
            codes = engine.gate_reject_salvage_codes(rec, currency, trial)
        elapsed = time.perf_counter() - started
        self.assertEqual(codes, {"REF_TARGET"})
        self.assertEqual(constructed.call_count, head + 1)
        print(f"N7 observed: positions={head + 1}, State constructions={constructed.call_count}, seconds={elapsed:.6f}")


class PreparedBounds(s1.GateFixture):
    def test_g12_oversized_showing_refused_without_truncation(self):
        from ssds.cli import Composition
        from ssds.admission import checks
        with mock.patch("ssds.cli.ssds_home", return_value=self.home.root), mock.patch.object(checks, "MAX_OBJECT_BYTES", 32):
            rec = self.reject()
            unsigned = {k: v for k, v in rec.items() if k not in ("id", "actor", "actor_class", "binding")}
            with self.assertRaisesRegex(Refused, "SCHEMA_OBJECT"):
                Composition("demo", self.product).prepare("decide", [unsigned], [], self.human())
        self.assertFalse((self.home.root / "state/demo/requests").exists())


class Fence(l6.RealAdmission):
    SYSTEM = "ssds-rules/4"
    holder_policy = b12.GateLedger.holder_policy

    def spec(self, **kw):
        from ._fixtures import commit
        (self.product / ".ssds/policy.toml").write_text(
            'schema = 1\n[domains.D3]\ngates = ["ordinary"]\n' + self.holder_policy())
        self.baseline = commit(self.product, "fixture fence gate policy")
        kw["modes"] = {"guide": {"mode": "NATIVE", "ruleset": self.SYSTEM}, "*": {"mode": "UNGOVERNED"}}
        return super().spec(system=self.SYSTEM, **kw)

    def setUp(self):
        from functools import partial
        from ssds.admission.genesis import admit_genesis
        with mock.patch("tests.ssds.test_admission_requests.admit_genesis", partial(admit_genesis, fixture_ruleset=True)):
            super().setUp()

    def test_g11_linked_reject_survives_real_unsettled_fence(self):
        w = self.workflow()
        self.assertFalse(w.s.settled(self.n))
        (gate,) = w.of_kind("GATE")
        result = self.entries()[self.n].entry["records"][0]["id"]
        objects = stored({"historical": "shown before settlement"})
        reject = record("GATE_DECISION", target={**gate.target, "core": next(iter(objects))}, actor=self.human(),
                        outcome="REJECT", basis=[{"mode": "identity", "target": {"record": result}, "class": "EXACT"}],
                        fields={"adequacy": "INADEQUATE", "qualification": "UNQUALIFIED"})
        self.assertEqual(Legality(w.d)._unsettled_codes(reject), {"NOT_SETTLED"}, "linked counterfactual fires")
        req = self.request([reject], base_position=len(self.entries()) - 1, base_commit=self.fence_commit)
        req["objects"] = objects
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        got = self.admission.admit(req, self.fence_commit)
        self.assertEqual((got.decision, got.admitted), ("ACCEPT", (reject["id"],)))
        self.assertEqual(self.workflow().discharge(gate), "REFUSED")


class Minimum(unittest.TestCase):
    def test_g06_producer_uses_all_supports_all_counting_and_identity_history(self):
        from ssds.derivation import gate_preview_basis
        subject = {"subject": "s", "scope_id": b12.D, "rev": b12.D}
        def section(ids, rows=()):
            return {"coverage": {"population": ids}, "rows": list(rows)}
        # Owned expected modes, independent hand-authored showing; construction only, not Admission.
        core = {"context": {"subject": subject},
                "required_evidence": section(["a", "b", "old"], [{"via": ["a", "b"]}]),
                "revision_assessments": section(["r1", "r2"]), "adverse_and_states": section(["veto"]),
                "disclosures": section(["report"]), "earlier_decisions": section(["prior"])}
        got = gate_preview_basis(core)
        self.assertIn({"mode": "content", "target": {"unit": "s", "rev": b12.D}, "class": "EXACT"}, got)
        self.assertEqual({r["target"]["record"]: r["mode"] for r in got if "record" in r["target"]},
                         {"a": "record", "b": "record", "r1": "standing", "r2": "standing",
                          "old": "identity", "veto": "identity", "report": "identity", "prior": "identity"})


class ShowingDepth(s1.GateFixture):
    def test_g12_preparation_applies_existing_depth_bound_to_object_contents(self):
        from ssds.admission.request import preparation_problems
        nested = {}
        for _ in range(70):
            nested = {"nested": nested}
        request = self.request([], base_position=len(self.entries()) - 1)
        request["objects"] = stored(nested)
        self.assertIn("SCHEMA_BOUND", preparation_problems(request))


class SalvageBeforeRound(s1.GateFixture):
    def test_g17_multi_candidate_withholding_keeps_inherited_no_salvage_boundary(self):
        rec, objects = self.valid(gate="not-declared")
        finding = self.as_human(record("FINDING", target={"units": ["guide"]}, fields={"materiality": "ROUTINE"}))
        req = self.request([rec, finding], base_position=len(self.entries()) - 1)
        req["candidates"] = [self.baseline, self.baseline]  # rejected before ordinary authorization rounds
        req["objects"] = objects
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        with mock.patch.object(self.admission, "authorized", side_effect=AssertionError("ordinary round must not run")):
            got = self.admission.admit(req, self.baseline)
        self.assertEqual(got.decision, "REJECT")
        # Existing validate's withheld branch means NO record passed step 3. This is
        # not a salvage-only-validator receipt; do not weaken it to reach that check.
        self.assertEqual(got.admitted, (), got)
        self.assertEqual(dict(got.refused), {r["id"]: ("SCHEMA_UNSUPPORTED",) for r in (rec, finding)})


class PreparedNative(s1.Native):
    def test_g13_prepare_show_sign_submit_of_native_frame_reject(self):
        from ssds.cli import Composition
        self.prepare_assessed()
        self.cutover()
        w = self.frame_workflow()
        gate = next(g for g in w.of_kind("GATE") if g.target["subject"]["subject"] == "s1")
        rec = record("GATE_DECISION", target={**gate.target, "core": b12.D}, actor=self.human(),
                     outcome="REJECT", frame={"transformation": self.x},
                     fields={"adequacy": "INADEQUATE", "qualification": "UNQUALIFIED"})
        unsigned = {k: v for k, v in rec.items() if k not in ("id", "actor", "actor_class", "binding")}
        with mock.patch("ssds.cli.ssds_home", return_value=self.home.root):
            composition = Composition("demo", self.product)
            folder, summary = composition.prepare("decide", [unsigned], [], self.human())
            request = json.loads((folder / "request.json").read_text())
            prepared = request["records"][0]
            core = json.loads(request["objects"][prepared["target"]["core"]])
            self.assertEqual(core["context"]["frame"], {"transformation": self.x})
            self.assertEqual(core["context"]["subject"], gate.target["subject"])
            self.assertEqual(core["context"]["run"], list(w.s.runs.rid("s1")))
            self.assertIn(request["objects"][prepared["target"]["core"]], summary)
            request["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(request))}}
            got = self.admit(request)
            self.assertEqual((got.decision, got.admitted), ("ACCEPT", (prepared["id"],)))
            self.assertEqual(self.frame_workflow().discharge(gate), "REFUSED")


class PrepareRefusals(s1.GateFixture):
    def test_g02_g13_prepare_refuses_unavailable_head_unknown_target_and_frame(self):
        from ssds.interface.operations import prepare_gate_decision
        from ssds.cli import Composition
        with mock.patch("ssds.cli.ssds_home", return_value=self.home.root):
            shown = Composition("demo", self.product).session().presented
        rec = self.reject()
        for bad in ({**rec, "target": None}, {**rec, "target": {"gate": "absent", "subject": self.triple()}},
                    {**rec, "frame": {}}, {**rec, "frame": {"transformation": []}},
                    {**rec, "frame": {"transformation": b12.D}},
                    {k: v for k, v in rec.items() if k != "outcome"}):
            with self.subTest(bad=bad), self.assertRaises(Refused):
                prepare_gate_decision(shown, bad)
        with self.assertRaises(Refused):
            prepare_gate_decision(dataclasses.replace(shown, qualification=None), rec)


class RecordedStateClosure(s1.GateFixture):
    def test_g12_record_targeted_challenge_and_withdrawal_keep_status_and_asserter(self):
        reject, objects = self.valid()
        self.assertIn(reject['id'], self.send(reject, objects=objects).admitted)
        challenge = record('CHALLENGE', target={'record': reject['id']}, actor=self.human(),
                           fields={'blocking': False, 'serious': False, 'inquiry': 'CONFIRMATORY', 'materiality': 'ROUTINE'})
        self.assertIn(challenge['id'], self.send(challenge).admitted)
        rows = {r['source_record']: r for r in self.showing()['adverse_and_states']['rows']}
        self.assertIn(challenge['id'], rows)
        self.assertEqual(rows[challenge['id']]['asserter'], self.human())
        self.assertTrue(rows[challenge['id']]['open'])
        self.assertIsNone(rows[challenge['id']]['current'], 'challenge tier has no support-currency assertion')
        withdrawal = record('WITHDRAWAL', target={'record': challenge['id']}, actor=self.human())
        self.assertIn(withdrawal['id'], self.send(withdrawal).admitted)
        core = self.showing()
        rows = {r['source_record']: r for r in core['adverse_and_states']['rows']}
        self.assertIn(withdrawal['id'], rows)
        self.assertFalse(rows[challenge['id']]['open'])
        self.assertEqual(rows[withdrawal['id']]['asserter'], self.human())
        self.assertIn(withdrawal['id'], core['disclosures']['coverage']['population'])

    def test_g12_unrelated_record_challenge_is_not_falsely_projected_as_applicable(self):
        reject, objects = self.valid()
        self.send(reject, objects=objects)
        unrelated = self.as_human(record('FINDING', target={'units': ['ssds.policy']}, fields={'materiality': 'ROUTINE'}))
        self.assertIn(unrelated['id'], self.send(unrelated).admitted)
        challenge = record('CHALLENGE', target={'record': unrelated['id']}, actor=self.human(),
                           fields={'blocking': False, 'serious': False, 'inquiry': 'CONFIRMATORY', 'materiality': 'ROUTINE'})
        self.assertIn(challenge['id'], self.send(challenge).admitted)
        core = self.showing()
        population = set(core['adverse_and_states']['coverage']['population']) | set(core['disclosures']['coverage']['population'])
        self.assertNotIn(challenge['id'], population)
        self.assertNotIn(unrelated['id'], population)


class CoSubmittedFrame(s1.GateFixture):
    def test_new_unadmitted_frame_cannot_supply_a_salvaged_gate_target(self):
        w=self.workflow()
        (self.product/'guide.md').write_text('# Guide\n\nNot admitted new content.\n')
        candidate=commit(self.product,'a co-submitted candidate')
        x=transformation_id(self.baseline,candidate)
        triple={**self.triple(),'rev':TreeView(self.trees(candidate),w.s.view.structure).rev('guide')}
        result=record('TASK_RESULT',target={'task':'human-unbound','base':self.baseline,'candidate':candidate,'transformation':x},
                      actor=self.human(),outcome='COMPLETE',frame={'transformation':x},fields={'slots':{}})
        reject,objects=self.valid()
        reject=record('GATE_DECISION',target={**reject['target'],'subject':triple},actor=self.human(),outcome='REJECT',
                      frame={'transformation':x},fields=reject['fields'])
        req=self.request([result,reject],base_position=len(self.entries())-1)
        req['objects']=objects
        req['binding']={'human':{'actor':self.human(),'signature':sshsig(self.private,request_message(req))}}
        observations=[]
        real=engine.gate_reject_salvage_codes
        def observed(rec,currency,trial):
            codes=real(rec,currency,trial)
            if rec['id']==reject['id']:
                observations.append(sorted(codes))
            return codes
        with mock.patch.object(engine,'gate_reject_salvage_codes',side_effect=observed):
            got=self.admission.admit(req,self.baseline)
        self.assertNotIn(reject['id'],got.admitted)
        self.assertEqual(dict(got.refused).get(reject['id']),('REF_TARGET',))
        self.assertIn([],observations)
        self.assertIn(['REF_TARGET'],observations)
