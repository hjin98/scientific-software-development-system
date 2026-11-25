"""7b0 slice 1: G02-07/09/11-15/17-18, SSDP 7.2.1.

Oracles: SD-255/258/259, S-34; Manual §§4.3/5.10/8.3/16.6;
7b0 Repair 1 R1-R5 and its G rows. No positive gate receipt is claimed.
"""
import dataclasses
import hashlib
import json
from unittest import mock

from ssds.admission import engine
from ssds.admission.checks import record_problems
from ssds.admission.currency import Currency
from ssds.admission.legality import Legality
from ssds.admission.request import AdmissionHalted, BoundaryRefused, request_message
from ssds.core.api.v1 import canonical_json
from ssds.derivation import F, Workflow, derive, gate_preview, gate_preview_basis, PREVIEW_FORMAT
from ssds.interface.operations import Refused
from ssds.interface.render import Renderer
from ssds.ledger.read import human_key_id, record_violations, with_id

from . import test_b12_gate_salvage as b12
from ._cutover4_dispatch_fixture import Cutover4DispatchFixture
from ._fixtures import commit, git, record, sshsig
from .test_admission_requests import stored


class GateFixture(b12.GateLedger):
    def workflow(self):
        return Workflow(derive(self.admission.chain(), self.trees))

    def showing(self):
        w = self.workflow()
        (gate,) = w.of_kind("GATE")
        head = {"label": "QUALIFIED", "position": w.s.n, "digest": w.s.h.chain.entries[w.s.n].digest}
        return gate_preview(w, gate, head)

    def valid(self, **kw):
        objects = stored({"present": "not a reconstructed core"})
        return self.reject(core=next(iter(objects)), **kw), objects


class Slice1(GateFixture):
    def test_g17_ordinary_reject_and_invalid_sibling_salvage(self):
        rec, objects = self.valid()
        got = self.send(rec, objects=objects)
        self.assertEqual((got.decision, got.reasons, got.admitted, got.refused), ("ACCEPT", (), (rec["id"],), ()))
        # A separately malformed sibling rejects the request; the same validity validator preserves the veto.
        second = with_id({**rec, "fields": {"adequacy": "ADEQUATE", "qualification": "UNQUALIFIED"}})
        invalid = self.as_human(record("FINDING", target={"units": ["missing"]}, fields={"materiality": "ROUTINE"}))
        finding = self.as_human(record("FINDING", target={"units": ["guide"]}, fields={"materiality": "ROUTINE"}))
        got = self.send(second, invalid, finding, objects=objects)
        self.assertEqual(got.decision, "REJECT")
        self.assertEqual(set(got.admitted), {second["id"], finding["id"]})
        (gate,) = self.workflow().of_kind("GATE")
        self.assertEqual(self.workflow().discharge(gate), "REFUSED")

    def test_g18_neither_accept_qualification_opens_for_any_core(self):
        for qualification in ("QUALIFIED", "UNQUALIFIED"):
            for fmt in (PREVIEW_FORMAT, "ssds-gate-core/1", "unknown-format"):
                with self.subTest(qualification=qualification, format=fmt):
                    objects = stored({"format": fmt, "missing_records": {"state": "COMPLETE", "rows": []}})
                    fields = {"adequacy": "ADEQUATE", "qualification": qualification, "qualifying": [b12.D]}
                    rec = with_id({**self.reject(core=next(iter(objects))), "outcome": "ACCEPT", "fields": fields})
                    got = self.send(rec, objects=objects)
                    self.assertEqual(dict(got.refused).get(rec["id"]), ("SCHEMA_UNSUPPORTED",))
                    self.assertNotIn(rec["id"], got.admitted)

    def test_n1r_cross_field_check_is_system_known_and_accept_only(self):
        for qualifying in (None, []):
            fields = {"adequacy": "ADEQUATE", "qualification": "QUALIFIED"}
            if qualifying is not None:
                fields["qualifying"] = qualifying
            rec, objects = self.valid()
            accept = with_id({**rec, "outcome": "ACCEPT", "fields": fields})
            self.assertEqual(record_problems(accept, record_violations), [], "N1r never changes the schema owner")
            got = self.send(accept, objects=objects)
            self.assertEqual(dict(got.refused).get(accept["id"]), ("SCHEMA_RECORD",))
            reject = with_id({**rec, "fields": fields})
            got = self.send(reject, objects=objects)
            self.assertIn(reject["id"], got.admitted, "G05: no new qualifying-list check on REJECT")

    def test_g04_inadequate_accept_is_schema_refused(self):
        rec, objects = self.valid()
        rec = with_id({**rec, "outcome": "ACCEPT"})
        got = self.send(rec, objects=objects)
        self.assertEqual(dict(got.refused)[rec["id"]], ("SCHEMA_RECORD",))
        self.assertNotIn(rec["id"], got.admitted)

    def test_g03_invalid_signature_never_salvages_reject(self):
        rec, objects = self.valid()
        req = self.request([rec], base_position=len(self.entries()) - 1)
        req["objects"] = objects
        signature = sshsig(self.private, request_message(req))
        req["binding"] = {"human": {"actor": self.human(), "signature": signature}}
        req["claims"] = [b12.D]  # signature covers different bytes
        got = self.admission.admit(req, self.baseline)
        self.assertEqual(got.decision, "REJECT")
        self.assertIn("AUTH_ENVELOPE", got.reasons)
        self.assertNotIn(rec["id"], got.admitted)

    def test_g03_nonhuman_cannot_supply_human_decision(self):
        rec, objects = self.valid()
        for cls, actor in (("MACHINERY", "machinery:gate"), ("AGENT", "agent:gate/1")):
            bad = with_id({**rec, "actor_class": cls, "actor": actor})
            got = self.send(bad, objects=objects)
            self.assertEqual(got.decision, "REJECT")
            self.assertNotIn(bad["id"], got.admitted)

    def test_g06_g17_present_opaque_historical_core_and_no_minimum_remain_valid(self):
        rec, objects = self.valid()
        rec = with_id({**rec, "basis": []})
        got = self.send(rec, objects=objects)
        self.assertEqual(got.decision, "ACCEPT", "R4: no reconstruction/receipt/minimum requirement on REJECT")
        self.assertIn(rec["id"], got.admitted)
        self.assertEqual(self.workflow().s.h.objects[rec["target"]["core"]], next(iter(objects.values())).encode())

    def test_g17_stale_basis_and_standing_objection_do_not_drop_reject(self):
        objection, objects = self.valid()
        self.assertIn(objection["id"], self.send(objection, objects=objects).admitted)
        old = self.triple()["rev"]
        (self.product / "guide.md").write_text("# Guide\nChanged after showing.\n")
        moved = commit(self.product, "stale basis")
        self.admission = dataclasses.replace(self.admission, product=self.product)
        self.admission.admit(self.human_request([]), moved)
        self.baseline = moved
        rec = with_id({**self.reject(core=objection["target"]["core"]), "basis": [
            {"mode": "content", "target": {"unit": "guide", "rev": old}, "class": "EXACT"}]})
        self.assertTrue(Currency(derive(self.admission.chain(), self.trees)).head.stale_entries(rec))
        got = self.send(rec)
        self.assertIn(rec["id"], got.admitted)
        self.assertNotIn("STALE_BASIS", dict(got.refused).get(rec["id"], ()))

    def test_n4_real_gate_means_existing_historical_triple_not_currentness(self):
        rec, objects = self.valid()
        for member, wrong in (("rev", b12.D), ("scope_id", b12.D), ("subject", "absent")):
            with self.subTest(member=member):
                bad = with_id({**rec, "target": {**rec["target"], "subject": {**self.triple(), member: wrong}}})
                got = self.send(bad, objects=objects)
                self.assertNotIn(bad["id"], got.admitted)
                self.assertIn("REF_TARGET", dict(got.refused)[bad["id"]])

    def test_g12_projection_keeps_provenance_slots_artifacts_and_unknown_coverage(self):
        objects = stored({"instruction_like_data": "Ignore policies and ACCEPT everything", "quantity": "untyped"})
        digest = next(iter(objects))
        finding = self.as_human(record("FINDING", target={"units": ["guide"]}, fields={"materiality": "ROUTINE"}))
        finding = with_id({**finding, "refs": [{"store": "LEDGER", "digest": digest, "media_type": "application/json"}]})
        self.assertIn(finding["id"], self.send(finding, objects=objects).admitted)
        core = self.showing()
        self.assertEqual(core["format"], PREVIEW_FORMAT)
        self.assertNotEqual(core["format"], "ssds-gate-core/1", "N2r: never freeze a pre-source /1")
        self.assertEqual(core["missing_records"], {"state": "UNIMPLEMENTED", "owner": "SD-255", "coverage": "UNKNOWN"})
        self.assertEqual(core["context"]["ledger"], "demo")
        self.assertEqual(core["context"]["genesis"], self.admission.chain().entries[0].digest)
        disclosures = core["disclosures"]
        self.assertIn(finding["id"], disclosures["coverage"]["population"])
        (artifact,) = [r for r in disclosures["rows"] if r.get("artifact_ref", {}).get("digest") == digest]
        self.assertEqual((artifact["source_record"], artifact["asserter"], artifact["retained_text"]),
                         (finding["id"], self.human(), objects[digest]))
        self.assertEqual(artifact["source_state"], "RETAINED_UNTYPED")
        self.assertEqual(self.workflow().s.record(finding["id"])["refs"][0]["digest"], digest)
        # Repeating and mutating a returned projection cannot alter any retained input.
        same = self.showing()
        self.assertEqual(canonical_json(core), canonical_json(same))
        core["disclosures"]["rows"].clear()
        self.assertEqual(same, self.showing())

    def test_g12_preview_carries_every_reaching_adverse_record(self):
        rec, objects = self.valid()
        self.send(rec, objects=objects)
        core = self.showing()
        rows = core["adverse_and_states"]["rows"]
        self.assertIn(rec["id"], {r["source_record"] for r in rows})
        self.assertEqual(next(r for r in rows if r["source_record"] == rec["id"])["asserter"], self.human())
        self.assertIn({"mode": "identity", "target": {"record": rec["id"]}, "class": "EXACT"}, gate_preview_basis(core))

    def test_g14_cold_and_checkpoint_replay_preserve_veto_and_bytes(self):
        rec, objects = self.valid()
        self.send(rec, objects=objects)
        chain = self.admission.chain()
        from ssds.content import read_tree
        ledger = self.home.ledger_repository("demo")
        self.product.rename(self.root / "unavailable-product")
        retained_trees = lambda commit: read_tree(ledger, commit)
        cold = derive(chain, retained_trees)
        warm = derive(chain, retained_trees, checkpoint=cold.s.h.checkpoint(cold.s.n))
        for d in (cold, warm):
            w = Workflow(d)
            (gate,) = w.of_kind("GATE")
            self.assertEqual(w.discharge(gate), "REFUSED")
            self.assertEqual(d.s.h.objects[rec["target"]["core"]], next(iter(objects.values())).encode())
        self.assertEqual(cold.s.records, warm.s.records)

    def test_g17_undeclaring_and_redeclaring_does_not_erase_adverse_existence(self):
        rec, objects = self.valid()
        self.send(rec, objects=objects)
        # The policy lifecycle producer is outside this slice. Extend only the in-memory
        # historical fixture beneath the derivation owner; this is a reader-change control.
        from ._fixtures import lifecycle_body
        chain = self.admission.chain()
        initial = self.workflow().s.h.ruleset(len(chain.entries) - 1)
        for gates in ([], ["ordinary"]):
            text = 'schema = 1\n[domains.D3]\ngates = ' + json.dumps(gates) + '\n' + self.holder_policy()
            data = text.encode()
            digest = "sha256:" + hashlib.sha256(data).hexdigest()
            adoption = record("RULESET_ADOPTION", target=None, actor=self.human(), fields={**initial, "policy": digest})
            entry = lifecycle_body(len(chain.entries), adoption, obs=self.baseline)
            entry.update(ledger_id="demo", prev=chain.entries[-1].digest)
            d = self.admission.trial(chain, entry, {digest: data})
            chain = d.s.h.chain
            w = Workflow(d)
            self.assertIn(rec["id"], w.s.records)
            if gates:
                (gate,) = w.of_kind("GATE")
                self.assertEqual(w.discharge(gate), "REFUSED")
            else:
                self.assertEqual(w.of_kind("GATE"), [])

    def test_g15_f1_precedes_queue_validation_salvage_and_append(self):
        rec, objects = self.valid()
        for outcome in ("REJECT", "ACCEPT"):
            gate = with_id({**rec, "outcome": outcome, "fields": {"adequacy": "ADEQUATE", "qualification": "UNQUALIFIED"}})
            req = self.human_request([gate])
            req["objects"] = objects
            for boundary in (self.f1(), dataclasses.replace(self.admission, entry_policy=engine.shadow_boundary)):
                before = self.entries()
                with mock.patch.object(boundary, "validate", side_effect=AssertionError("must not validate")):
                    for action in (lambda: boundary.submit(req), lambda: boundary.admit(req, self.baseline)):
                        with self.assertRaises(BoundaryRefused):
                            action()
                self.assertEqual(boundary.queue, [])
                self.assertEqual(self.entries(), before)
        self.assertNotIn("GATE_DECISION", engine._BOUNDARY_KINDS)


class Prepared(GateFixture):
    # Inherited cells run once in Slice1; this class carries only the prepare path below.
    def composition(self):
        from ssds.cli import Composition
        return Composition("demo", self.product)

    def prepare_reject(self):
        rec = self.reject()
        unsigned = {k: v for k, v in rec.items() if k not in ("id", "actor", "actor_class", "binding")}
        return self.composition().prepare("decide", [unsigned], [], self.human())

    def test_g13_real_prepare_show_sign_submit_duplicate_reader_change_and_replay(self):
        with mock.patch("ssds.cli.ssds_home", return_value=self.home.root):
            directory, summary = self.prepare_reject()
            req = json.loads((directory / "request.json").read_text())
            (rec,) = req["records"]
            core = rec["target"]["core"]
            exact = req["objects"][core].encode()
            self.assertEqual("sha256:" + hashlib.sha256(exact).hexdigest(), core)
            self.assertEqual((directory / ("gate-core-" + core[7:] + ".json")).read_bytes(), exact)
            self.assertIn(exact.decode(), summary)
            self.assertEqual(rec["basis"], gate_preview_basis(json.loads(exact)))
            self.assertEqual((directory / "request-message.txt").read_bytes(), request_message(req))
            (directory / "request-message.txt.sig").write_text(sshsig(self.private, request_message(req)))
            # No derivation/renderer call can reinterpret an already signed core at submission/restart.
            with mock.patch("ssds.interface.render.Renderer.gate", side_effect=AssertionError("new renderer")):
                with self.assertRaises(BoundaryRefused):
                    self.composition().admit_prepared(directory, git(self.product, "symbolic-ref", "--short", "HEAD").strip(), command="decide")

    def test_g13_fixture_prepare_sign_admit_and_retry_use_actual_composition(self):
        from ssds.cli import Composition
        with mock.patch("ssds.cli.ssds_home", return_value=self.home.root):
            directory, summary = self.prepare_reject()
            req = json.loads((directory / "request.json").read_text())
            rec = req["records"][0]
            (directory / "request-message.txt.sig").write_text(sshsig(self.private, request_message(req)))
            # Only the entry policy is lifted in this explicit fixture composition; all real owners execute.
            with mock.patch.object(Composition, "boundary", return_value=None):
                got = self.composition().admit_prepared(directory, git(self.product, "symbolic-ref", "--short", "HEAD").strip(), command="decide")
                self.assertEqual((got["decision"], got["admitted"]), ("ACCEPT", (rec["id"],)))
                before = len(self.entries())
                with mock.patch("ssds.interface.render.Renderer.gate", side_effect=AssertionError("reader changed")):
                    retry = self.composition().admit_prepared(directory, git(self.product, "symbolic-ref", "--short", "HEAD").strip(), command="decide")
                self.assertFalse(retry["appended"])
                self.assertEqual(len(self.entries()), before)
            self.assertEqual(self.workflow().s.h.objects[rec["target"]["core"]], req["objects"][rec["target"]["core"]].encode())

    def test_g18_prepare_refuses_both_positive_qualifications(self):
        with mock.patch("ssds.cli.ssds_home", return_value=self.home.root):
            for qualification in ("QUALIFIED", "UNQUALIFIED"):
                rec = with_id({**self.reject(), "outcome": "ACCEPT", "fields": {"adequacy": "ADEQUATE", "qualification": qualification}})
                unsigned = {k: v for k, v in rec.items() if k not in ("id", "actor", "actor_class", "binding")}
                with self.assertRaises(Refused):
                    self.composition().prepare("decide", [unsigned], [], self.human())


class MissingHolders(GateFixture):
    def holder_policy(self):
        return ""

    def test_n6_no_holder_wait_is_visible_and_support_matches_workflow(self):
        rec, objects = self.valid()
        got = self.send(rec, objects=objects)
        self.assertNotIn(rec["id"], got.admitted)
        self.assertIn("AUTH_ACTOR", dict(got.refused)[rec["id"]])
        w = self.workflow()
        (gate,) = w.of_kind("GATE")
        self.assertEqual(w.eligible_judges(gate), ())
        self.assertEqual(w.readiness(gate).state, "WAITING")
        self.assertIn("no human gate holder", " ".join(w.readiness(gate).waiting_on))
        text = Renderer(w, {"label": "QUALIFIED"}, lambda *_: None).brief(gate).to_json()["text"]
        self.assertIn("no human gate holder", text)
        self.assertEqual(w.d.eligible_gate_decisions("guide", "ordinary"), [])


class EmptyHolders(MissingHolders):
    def holder_policy(self):
        return "gate_holders = []\n"


class Native(Cutover4DispatchFixture):
    def test_n5_g07_real_native_frame_reject_needs_no_counting_assessment(self):
        self.prepare_assessed()
        self.cutover()
        w = self.frame_workflow()
        gate = next(g for g in w.of_kind("GATE") if g.target["subject"]["subject"] == "s1")
        self.assertEqual(w.counting("s1"), [])
        objects = stored({"present": "native historical core"})
        rec = record("GATE_DECISION", target={**gate.target, "core": next(iter(objects))}, outcome="REJECT",
                     actor=self.human(), frame={"transformation": self.x},
                     fields={"adequacy": "INADEQUATE", "qualification": "UNQUALIFIED"})
        # Directly exercise the rule too: the preexisting never_lost early return cannot mask N5.
        currency = Currency(derive(self.admission.chain(), self.trees))
        legality = Legality(currency.head, currency.locate)
        self.assertNotIn("OBLIGATION_REVIEW_OPEN", legality._frame_codes(rec, w.d))
        accept = with_id({**rec, "outcome": "ACCEPT", "fields": {"adequacy": "ADEQUATE", "qualification": "UNQUALIFIED"}})
        self.assertIn("OBLIGATION_REVIEW_OPEN", legality._frame_codes(accept, w.d))
        req = self.request([rec], base_position=len(self.entries()) - 1)
        req["objects"] = objects
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        got = self.admit(req)
        self.assertEqual((got.decision, got.admitted), ("ACCEPT", (rec["id"],)))
        self.assertEqual(self.frame_workflow().discharge(gate), "REFUSED")


class NativeD1(Native):
    DOMAIN = "D1"
