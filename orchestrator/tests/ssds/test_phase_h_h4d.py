"""Phase H §3.8 (revision 93), SD-407. Fresh readers and Admission use local bare Git witnesses."""

from __future__ import annotations

import itertools
import unittest
from functools import partial
from unittest import mock

from ssds.admission.engine import Admission, AdmissionHalted, EntryInvalid, RetirementRefused, Source
from ssds.admission.genesis import AdmissionHome, admit_genesis
from ssds.admission.request import request_id, request_message
from ssds.cli import HomeAccess
from ssds.derivation import Consequences, F, T, Workflow, derive
from ssds.interface.operations import Session, qualified
from ssds.ledger.qualification import GitWitness, currentness, lineage_witnesses
from ssds.ledger.read import ChainRejected, ledger_ref, read_chain, with_id

from . import test_phase_h_h1b as h1b, test_phase_h_h1c as h1c, test_phase_h_h2c as h2c
from . import test_phase_h_h3b as h3b
from . import _rollback_fixture, test_admission_genesis
from . import test_gate_lift_l8i_integration as l8i
from ._fixtures import admission_body, commit, git, record, sshsig
from ._scenario import adjudication, attested, challenge, content
from .test_admission_requests import RequestFixture, finding
from .test_gate_lift_l9h_adoption import AdoptionFixture
from .test_phase_g_step8c_ii import External


class Currentness(h3b.OnStores, h2c.Fixture):
    @h1b.each()
    def test_rewound_replica_with_no_mark(self, led):
        # L99/L100: leave the later checkpoints with the witnesses, and retain no local mark.
        older = led.chain().entries[-1]
        led.ordinary()
        self.assertEqual(led.read().head, 1)
        led.rewind()
        led.forget_mark()
        self.assertIsNone(led.home.high_water(led.name).get())
        self.assertEqual(led.ref, older.commit)
        held = led.read()
        self.assertEqual((held.state, held.head), ("ROLLBACK", None))
        with self.unmoved(led, "ROLLBACK"):
            led.ordinary()

    @h1b.each()
    def test_unwitnessed_request_lost_then_resubmitted(self, led):
        rec = with_id({**finding(units=("ssds.manifest",), note="unwitnessed"), "actor": self.human()})
        req = RequestFixture.request(self, [rec])
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        older = led.chain().entries[-1]
        self.kill(lambda: led.admission().admit(req, self.baseline), 0)
        vanished = led.chain().entries[1]
        self.assertEqual(vanished.entry["admission"]["request_id"], request_id(req))
        self.assertEqual(led.holders(1), [])
        led.move(older.commit)
        self.object(led, vanished.commit).unlink()
        held = led.read()
        self.assertEqual((held.state, held.head_digest), ("QUALIFIED", older.digest))
        decision = led.admission().admit(req, self.baseline)
        self.assertEqual((decision.decision, decision.position, decision.request_id), ("ACCEPT", 1, request_id(req)))
        self.assertIn(rec["id"], decision.admitted)
        again = led.admission().admit(req, self.baseline)
        self.assertEqual((again.position, again.appended), (1, False))
        self.assertEqual(derive(led.chain(), self.trees).s.h.boundaries, [])

    @h1b.each(*h1b.QUORUMS)
    def test_subquorum_trace_resolved_without_loss(self, led):
        led.read()
        submitted = led.register()
        self.kill(lambda: led.admit(submitted, obs=self.baseline), 1)
        stray = led.chain().entries[-1]
        self.assertEqual(led.holders(1), ["a0"])
        led.rewind()
        self.assertEqual(led.state(), "ROLLBACK")
        with self.unmoved(led, "ROLLBACK"):
            led.ordinary()
        res = led.resolution()
        self.assertEqual(res["fields"]["abandoned"],
                         [{"position": 1, "digest": stray.digest, "status": "PROVED_NEVER_ADMITTED"}])
        self.assertEqual(led.admit(res), 1)
        held = led.read()
        self.assertEqual((held.state, held.head), ("QUALIFIED", 1))
        after = derive(led.chain(), self.trees)
        self.assertEqual(after.s.h.boundaries, [])
        self.assertEqual(led.admit(submitted, obs=self.baseline), 2)
        resubmitted = led.chain().entries[2].lifecycle
        self.assertEqual(with_id({**resubmitted, "provenance": None}), submitted)
        self.assertEqual([o for o in Session(led.access(), self.trees).presented.workflow.obligations
                          if o.kind == "REQUALIFY"], [])

    def test_a_single_checkpoint_in_local_trust_is_admission(self):
        led = self.ledger()
        led.read()
        stray = led.stray("a0")
        self.assertEqual(led.state(), "ROLLBACK")
        self.assertEqual(led.resolution()["fields"]["abandoned"],
                         [{"position": 1, "digest": stray.digest, "status": "KNOWN_ADMITTED"}])
        with self.unmoved(led, "not proved never admitted|LEDGER_LOSS", error=EntryInvalid):
            led.admit(led.resolving(stray))

    @h1b.each()
    def test_fresh_clone_behind_then_fetches(self, led):
        clone_home = AdmissionHome(self.root / f"{led.name}-clone")
        repo = clone_home.ledger_repository(led.name)
        repo.parent.mkdir(parents=True)
        git(self.root, "clone", "--quiet", "--mirror", str(led.repository), str(repo))
        led.ordinary()
        fresh = HomeAccess(clone_home, led.name)
        self.assertIsNone(fresh.high_water())
        chain = fresh.chain()
        reports = fresh.witness_reports(lineage_witnesses(chain))
        self.assertEqual(currentness(chain, *reports, authoritative=False).state, "BEHIND")
        git(repo, "fetch", "--quiet", str(led.repository), f"+{ledger_ref(led.name)}:{ledger_ref(led.name)}")
        chain = fresh.chain()
        verdict = currentness(chain, *fresh.witness_reports(lineage_witnesses(chain)), authoritative=False)
        expected = led.chain().entries[1].digest
        self.assertEqual((verdict.state, verdict.head, verdict.head_digest), ("QUALIFIED", 1, expected))
        self.assertEqual(qualified(fresh)[-1].head_digest, expected)
        self.assertEqual(fresh.high_water().position, 1)

    @h1b.each()
    def test_fork_refuses_merge(self, led):
        own, other, source = self.forked(led, ["a0"], self.all(led))
        self.assertEqual(led.state(), "FORK")
        with self.unmoved(led, "FORK"):
            led.ordinary()
        self.assertEqual(led.ref, own.commit)
        self.assertEqual(git(source, "rev-parse", ledger_ref(led.name)), other.commit)

    @h1b.each()
    def test_fixture_ref_rewind_at_every_read_quorum(self, led):
        # Only the replica ref is rewound. No credentials, remotes or transported pushes.
        led.ordinary()
        led.read()
        led.rewind()
        led.forget_mark()
        for quorum in itertools.combinations(self.all(led), led.model["r"]):
            with self.subTest(quorum=quorum):
                silent = set(self.all(led)) - set(quorum)
                led.silence(*silent)
                try:
                    self.assertEqual(led.state(), "ROLLBACK")
                    with self.unmoved(led, "ROLLBACK"):
                        led.ordinary()
                finally:
                    led.answer(*silent)

    def test_any_one_hardened_witness_can_omit_the_admitted_head(self):
        # Three original holders, then a denying holder and a silent holder leave one honest holder in r.
        for denying, silent, absent_during_write in (("a0", "a1", "a2"), ("a1", "a2", "a3"),
                                                    ("a2", "a3", "a0"), ("a3", "a0", "a1")):
            with self.subTest(denying=denying):
                led = self.ledger("HARDENED")
                witness = led.at(denying).root
                ref = h3b.SSDS + led.name
                old = h3b.refs(witness)[ref]
                led.silence(absent_during_write)
                led.ordinary()
                led.answer(absent_during_write)
                self.assertEqual(led.holders(1), sorted(set(self.all(led)) - {absent_during_write}))
                h3b.raw(witness, "update-ref", ref, old)
                led.silence(silent)
                led.forget_mark()
                led.rewind()
                held = led.read()
                self.assertEqual((held.state, held.head), ("ROLLBACK", None))

    @h1b.each()
    def test_below_read_quorum_then_return(self, led):
        led.ordinary()
        self.assertEqual(led.read().head, 1)
        self.kill(lambda: led.ordinary(), 0 if led.cls == "LOCAL_TRUST" else 1)
        interrupted = led.chain().entries[-1]
        away = self.all(led)[led.model["r"] - 1:]
        led.silence(*away)
        self.assertEqual(led.state(), "UNQUALIFIED")
        with self.unmoved(led, "UNQUALIFIED"):
            led.ordinary()
        led.answer(*away)
        led.admission().held_head()
        held = led.read()
        self.assertEqual((held.state, held.head_digest), ("QUALIFIED", interrupted.digest))
        self.works(led)

    @h1b.each()
    def test_older_backup_restores_from_extending_clone(self, led):
        source, _, tip = h1c.Restores.rewound(self, led, "clone")
        with self.unmoved(led, "ROLLBACK"):
            led.ordinary()
        restored = led.admission().restore(Source(source))
        self.assertEqual((restored["restored"]["commit"], restored["state"], restored["head"], restored["gained"]),
                         (tip, "QUALIFIED", 2, 2))
        self.works(led)

    @h1b.each()
    def test_unauthenticated_entry_halts(self, led):
        led.ordinary()
        led.read()
        self.damages(led)["unauthenticated entry"]()
        with self.assertRaisesRegex(ChainRejected, "position 2: key not in force"):
            led.read()
        with self.unmoved(led, "key not in force|cut short", error=(ChainRejected, AdmissionHalted)):
            led.ordinary()

    @h1b.each()
    def test_lost_replica_restores_from_extending_clone(self, led):
        led.ordinary()
        self.assertEqual(led.read().head, 1)
        tip, source = led.ref, self.clone(led)
        self.lost(led)
        self.restored(led, Source(source), tip)
        self.assertEqual(led.read().head, 2)

    @h1b.each()
    def test_reader_does_not_serve_provisional_head(self, led):
        led.ordinary()
        admitted = led.chain().entries[-1]
        self.kill(lambda: led.ordinary(), 0)
        held = led.read()
        self.assertEqual((held.head, held.provisional), (1, 2))
        status = Session(led.access(), self.trees).status()
        self.assertEqual(status["head"], {"label": "QUALIFIED", "position": 1, "digest": admitted.digest,
                                          "qualification": "QUALIFIED"})
        self.assertEqual(status["provisional"], 2)
        self.assertEqual(led.home.high_water(led.name).get().position, 1)

    @h1b.each(*h1b.QUORUMS)
    def test_refuses_to_abandon_a_never_admitted_retirement(self, led):
        led.read()
        unheld = led.append(led.retirement())
        led.hold(unheld, "a0")
        led.rewind()
        self.assertEqual(led.state(), "ROLLBACK")
        self.assertEqual(led.statements(), [])
        self.assertEqual(led.holders(0), self.all(led))
        self.assertTrue(1 + led.model["f"] < led.model["q_a"])
        with self.unmoved(led, "retire", error=RetirementRefused):
            led.admit(led.resolving(unheld))


    @h1b.each()
    def test_replica_loss_without_an_extending_clone(self, led):
        self.grow(led)
        led.read()
        source = self.clone(led)
        lost = self.grow(led)
        self.assertEqual(led.read().head, 2)
        self.lost(led)
        with self.refused(led, "not prepared here", error=EntryInvalid):
            self.prepared(led, "REPLICA_REDESIGNATION", source)
        with self.refused(led, "takes a LEDGER_LOSS"):
            self.prepared(led, h1c.RESOLUTION, source)
        prepared = self.prepared(led, h1c.LOSS, source)
        self.assertEqual(prepared.record["fields"]["abandoned"],
                         [{"position": 2, "digest": lost.digest, "status": "KNOWN_ADMITTED"}])
        self.assertEqual(self.admitted(led, prepared), 2)
        held = led.read()
        self.assertEqual((held.state, held.head), ("QUALIFIED", 2))

    @h1b.each()
    def test_unavailable_referenced_content_refuses_a_current_answer(self, led):
        self.assertEqual(self.command(led, "status").exit_code, 0)
        tree = git(self.product, "rev-parse", f"{self.baseline}^{{tree}}")
        objects = [repository / "objects" / tree[:2] / tree[2:]
                   for repository in (self.product / ".git", led.repository)]
        saved = {obj: obj.read_bytes() for obj in objects}
        try:
            for obj in saved:
                obj.unlink()
            self.assertEqual(led.state(), "QUALIFIED",
                             "the authenticated ledger entries and their checkpoints are intact")
            status = self.command(led, "status")
            self.assertNotEqual(status.exit_code, 0, status.output)
            self.assertIn("cannot read", status.output)
        finally:
            for obj, data in saved.items():
                obj.write_bytes(data)

    @h1b.each()
    def test_witnesses_lost_beyond_bound_with_and_without_later_mark(self, led):
        led.ordinary()
        self.assertEqual(led.read().head, 1)
        away = self.all(led)[led.model["r"] - 1:]
        led.silence(*away)
        self.assertEqual(led.state(), "UNQUALIFIED")
        new = led.witnesses(led.cls, "b")
        self.assertEqual(led.admit(led.redesignation(new)), 2)
        self.assertEqual(derive(led.chain(), self.trees).s.h.boundaries, [])
        led = self.ledger(led.cls)
        led.ordinary()
        led.ordinary()
        admitted = led.chain().entries[2]
        self.assertEqual(led.read().head, 2)
        led.rewind()
        led.silence(*self.all(led)[led.model["r"] - 1:])
        self.assertEqual(led.state(), "UNQUALIFIED")
        fresh = led.witnesses(led.cls, "b")
        proposal = led.redesignation(fresh)
        with self.unmoved(led, "later head|LEDGER_LOSS", error=EntryInvalid):
            led.admit(proposal)
        original_set = led.chain().entries[0].digest
        loss = self.prepared(led, h1c.LOSS, witnesses=fresh, lost=[original_set])
        self.assertEqual(loss.record["fields"]["abandoned"],
                         [{"position": 2, "digest": admitted.digest, "status": "POSSIBLY_ADMITTED"}])
        self.assertEqual(self.admitted(led, loss), 2)
        self.assertEqual(derive(led.chain(), self.trees).s.h.boundaries, [2])

    @h1b.each(*h1b.QUORUMS)
    def test_provisional_only_and_one_silent_witness_no_boundary(self, led):
        led.ordinary()
        self.kill(lambda: led.ordinary(), 0)
        held = led.read()
        self.assertEqual((held.head, held.provisional), (1, 2))
        led.silence("a0")
        held = led.read()
        self.assertEqual((held.head, held.provisional), (1, 2))
        led.answer("a0")
        self.assertEqual(led.ordinary(), 3)
        self.assertEqual(derive(led.chain(), self.trees).s.h.boundaries, [])
        self.assertEqual([o for o in Session(led.access(), self.trees).presented.workflow.obligations
                          if o.kind == "REQUALIFY"], [])


class KnownLoss(h3b.GenesisFixture, External):
    """The real genesis and human gate with the existing external/request fixture operations."""

    def setUp(self):
        with mock.patch.object(test_admission_genesis, "MANIFEST", self.MANIFEST):
            test_admission_genesis.GenesisFixture.setUp(self)

    def start(self, cls, **spec):
        self.anew()
        model = self.named(cls)
        system = spec.get("system", "ssds-rules/1")
        modes = {"guide": {"mode": "NATIVE", "ruleset": system}, "*": {"mode": "UNGOVERNED"}}
        with mock.patch("ssds.admission.genesis.SHADOW_MODES", ("LEGACY", "UNGOVERNED", "NATIVE")), \
                mock.patch.object(h3b, "admit_genesis", partial(admit_genesis, fixture_ruleset=True)):
            signature = self.begin(model, modes=modes, **spec)
            self.finished(model, signature, list(h3b.places(model)))
        self.access = HomeAccess(self.home, "demo")
        self.admission = Admission(self.home, "demo", self.trees, product=self.product)
        self.issuer = self.register_issue_key()
        return model

    def admit_records(self, *records):
        decision = self.as_human(*attested(*records))
        self.assertEqual((decision.decision, decision.reasons, decision.refused), ("ACCEPT", (), ()), decision)
        self.assertTrue({r["id"] for r in records} <= set(decision.admitted), decision)

    def acceptance(self, *, supersedes=(), note=()):
        target = self.triple("guide")
        rec = record("ACCEPTANCE", target=target, outcome="PASS", actor=self.human(),
                     basis=[content("guide", target["rev"])], supersedes=list(supersedes), reason=list(note))
        self.admit_records(rec)
        self.assertEqual(self.state().current(rec["id"]), T)
        return rec

    def lose_suffix(self, *, position=None, newer_product=False, surfaced=False):
        """Plan §3.8, Manual §23.6. Actually admit the suffix, lose its replica, and sign a real loss."""
        if position is not None:
            while self.entries()[-1].position < position:
                n = self.entries()[-1].position + 1
                self.admit_records(with_id({**finding(note=f"retained {n}"), "actor": self.human()}))
        retained = self.entries()[-1]
        if position is not None:
            self.assertEqual(retained.position, position)
        product_at_r = git(self.product, "rev-parse", "HEAD")
        (self.product / "src" / "tool.py").write_text("import sys\n")
        newer = commit(self.product, "the product read by the lost entry")
        self.addCleanup(git, self.product, "reset", "--hard", product_at_r)
        self.admission.absorb(self.entries(), newer)
        lost = self.entries()[-1]
        self.assertEqual((lost.position, lost.entry["obs"]), (retained.position + 1, newer))
        self.assertEqual(qualified(self.access)[-1].head_digest, lost.digest)
        repository = self.home.ledger_repository("demo")
        side = None
        if surfaced:
            side = self.root / f"{self.home.root.name}-abandoned.git"
            git(self.root, "clone", "--mirror", "--quiet", str(repository), str(side))
        git(repository, "update-ref", ledger_ref("demo"), retained.commit)
        (repository / "objects" / lost.commit[:2] / lost.commit[2:]).unlink()
        if not newer_product:
            git(self.product, "reset", "--hard", product_at_r)
            self.assertEqual(git(self.product, "rev-parse", "HEAD"), product_at_r)
        self.assertEqual(qualified(self.access)[-1].state, "ROLLBACK")
        prepared = self.admission.prepare_recovery("LEDGER_LOSS", self.human())
        fields = prepared.record["fields"]
        self.assertEqual(fields["retained"], {"position": retained.position, "digest": retained.digest})
        self.assertEqual(fields["abandoned"], [{"position": lost.position, "digest": lost.digest,
                                                "status": "KNOWN_ADMITTED"}])
        objects = {} if prepared.scope is None else {"scope": prepared.scope}
        boundary = self.admission.admit_lifecycle(prepared.record, sshsig(self.private, prepared.message), None,
                                                  objects=objects, source=prepared.source)
        current = self.entries()[-1]
        held = qualified(self.access)[-1]
        self.assertEqual((boundary, current.entry["obs"], held.state, held.head_digest),
                         (retained.position + 1, None, "QUALIFIED", current.digest))
        self.assertEqual(derive(self.access.chain(), self.trees).s.h.boundaries[-1], boundary)
        return retained, lost, current, side

    def test_equal_restore_withholds_current_acceptance_and_enumerates_exactly(self):
        for cls in h1b.SHAPE:
            with self.subTest(cls=cls):
                model = self.start(cls)
                older = self.acceptance()
                acceptance = self.acceptance(supersedes=(older["id"],), note=("fresh",))
                self.assertEqual(self.state().current(older["id"]), F)
                retained, lost, boundary, _ = self.lose_suffix(position=10)
                after = self.state()
                self.assertEqual(after.s.h.view(boundary.position).tree, after.s.h.view(retained.position).tree)
                self.assertFalse(after.s.s0.quarantine)
                self.assertEqual(boundary.lifecycle["fields"]["controls"]["witnesses"], model)
                self.assertEqual(after.current(acceptance["id"]), F)
                self.assertFalse(after.s.cont(acceptance["id"]))
                prior = derive(self.access.chain(), self.trees, position=10)
                self.assertEqual((prior.current(older["id"]), prior.current(acceptance["id"])), (F, T))
                self.assertEqual([o.about for o in Consequences(after).obligations if o.kind == "REQUALIFY"],
                                 [(acceptance["id"],)])
                history = Session(self.access, self.trees).ask("history", "guide")
                self.assertEqual(history["head"]["digest"], boundary.digest)
                self.assertIn((acceptance["id"], "HISTORICAL"),
                              [(row.get("record"), row["label"]) for row in history["answer"]])
                self.assertNotIn(lost.digest, str(history))
                fresh = self.acceptance(note=("renewed",))
                self.assertEqual(self.state().current(fresh["id"]), T)
                self.assertEqual([o.about for o in Consequences(self.state()).obligations if o.kind == "REQUALIFY"], [])

    def test_product_newer_is_absorbed_without_reviving_authority(self):
        for cls in h1b.SHAPE:
            with self.subTest(cls=cls):
                self.start(cls)
                acceptance = self.acceptance()
                _, lost, boundary, _ = self.lose_suffix(newer_product=True)
                newer = lost.entry["obs"]
                req = self.request([], base_position=boundary.position, base_commit=newer)
                self.admission.admit(req, newer)
                self.assertEqual((self.entries()[boundary.position + 1].entry["entry_kind"],
                                  self.entries()[boundary.position + 1].entry["obs"]), ("ABSORPTION", newer))
                self.assertEqual(self.state().current(acceptance["id"]), F)
                git(self.product, "reset", "--hard", self.baseline)

    def test_an_import_current_at_the_retained_head_is_withheld(self):
        for cls in h1b.SHAPE:
            with self.subTest(cls=cls):
                self.start(cls)
                acceptance = self.acceptance()
                consultation, imported = self.imported()
                retained = self.state()
                self.assertEqual((retained.current(imported), retained.valid("model")), (T, T))
                self.lose_suffix()
                after = self.state()
                self.assertEqual((after.current(acceptance["id"]), after.current(imported), after.valid("model")),
                                 (F, F, F))
                self.assertFalse(after.s.cont(consultation))
                self.assertIn(imported, after.s.records)

    def test_dismissal_withheld_but_restrictive_upholding_stays(self):
        for cls, outcome in itertools.product(h1b.SHAPE, ("DISMISSED", "UPHELD")):
            with self.subTest(cls=cls, outcome=outcome):
                self.start(cls)
                a = self.acceptance()
                c = challenge({"record": a["id"]}, actor=self.human())
                self.admit_records(c)
                disposition = adjudication(c["id"], outcome, actor=self.human())
                self.admit_records(disposition)
                self.assertEqual(self.state().current(a["id"]), T if outcome == "DISMISSED" else F)
                self.assertFalse(self.state().s.open(c["id"]))
                self.lose_suffix()
                after = self.state()
                self.assertEqual(after.current(a["id"]), F)
                self.assertEqual(after.s.open(c["id"]), outcome == "DISMISSED")
                self.assertEqual(after.s.in_force(disposition["id"]), outcome == "UPHELD")
                self.assertEqual(after.s.status1(a["id"]), "BLOCKED" if outcome == "DISMISSED" else "REVOKED")

    def test_only_counter_challenge_upholding_is_withheld(self):
        for cls, outcome in itertools.product(h1b.SHAPE, ("DISMISSED", "UPHELD")):
            with self.subTest(cls=cls, outcome=outcome):
                self.start(cls)
                a = self.acceptance()
                c = challenge({"record": a["id"]}, actor=self.human())
                self.admit_records(c)
                upholding = adjudication(c["id"], "UPHELD", actor=self.human())
                self.admit_records(upholding)
                counter = challenge({"record": upholding["id"]}, actor=self.human())
                self.admit_records(counter)
                answer = adjudication(counter["id"], outcome, actor=self.human())
                self.admit_records(answer)
                self.assertFalse(self.state().s.open(counter["id"]))
                self.assertEqual(self.state().s.status1(a["id"]), "REVOKED" if outcome == "DISMISSED" else "BLOCKED")
                self.lose_suffix()
                after = self.state()
                self.assertIn(counter["id"], after.s.records)
                # Catalogue §5.3: only upholding the counter-challenge is permissive.
                self.assertEqual(after.s.open(counter["id"]), outcome == "UPHELD")
                self.assertEqual(after.s.in_force(answer["id"]), outcome == "DISMISSED")
                self.assertTrue(after.s.in_force(upholding["id"]))
                self.assertEqual(after.s.status1(a["id"]), "REVOKED")

    def test_attestation_scope_challenge_and_second_boundary(self):
        from ssds.ledger.append import append_entry, write_checkpoint

        for cls, form in itertools.product(h1b.SHAPE, ("COMPLEMENT", "EXPLICIT")):
            with self.subTest(cls=cls, form=form):
                model = self.start(cls)
                a = self.acceptance()
                other, imported = self.imported()
                _, _, loss, _ = self.lose_suffix()
                listed = [other, imported] if form == "COMPLEMENT" else [a["id"]]
                attestation = record("CONTINUITY_ATTESTATION", target={"loss": loss.lifecycle["id"]}, actor=self.human(),
                                     fields={"scope_form": form, "listed": listed, "evidence": []})
                decision = self.as_human(attestation)
                self.assertIn("SCHEMA_UNSUPPORTED", dict(decision.refused).get(attestation["id"], decision.reasons))
                # The workplan reserves continuity for derivation. Seed an authenticated fixture entry after
                # demonstrating the Admission refusal, and keep the boundary itself on the real recovery path.
                c = challenge({"record": attestation["id"]}, actor=self.human())
                records_at_head = [([attestation], T)]
                if form == "COMPLEMENT":
                    records_at_head.append(([c], F))
                for records, expected in records_at_head:
                    last = self.entries()[-1]
                    body = admission_body(last.position + 1, self.baseline, self.baseline, records=records)
                    key = self.admission.key
                    body.update(prev=last.digest, host_key_id=key.key_id, incarnation_id=self.admission.incarnation_id)
                    appended = append_entry(self.access.home.ledger_repository("demo"), body, key, last.commit)
                    for path in h3b.places(model).values():
                        write_checkpoint(GitWitness(path), appended.checkpoint)
                    self.assertEqual(self.state().current(a["id"]), expected)
                    self.assertEqual(self.state().current(imported), F)
                if form == "EXPLICIT":
                    self.assertTrue(self.state().s.in_force(attestation["id"]))
                self.lose_suffix()
                self.assertEqual(len(self.state().s.h.boundaries), 2)
                self.assertFalse(self.state().s.cont(attestation["id"]))
                self.assertEqual(self.state().current(a["id"]), F)

    def test_retirement_refuses_another_loss(self):
        for cls in h1b.SHAPE:
            with self.subTest(cls=cls):
                self.start(cls)
                a = self.acceptance()
                self.lose_suffix()
                rec = record("LINEAGE_RETIREMENT", target=None, actor=self.human(),
                             fields={"successor": h1b.SUCCESSOR})
                self.admission.admit_lifecycle(rec, sshsig(self.private, self.admission.lifecycle_message(rec)), None)
                self.assertEqual(qualified(self.access)[-1].state, "RETIRED")
                self.assertEqual(self.state().current(a["id"]), F)
                with self.assertRaises(RetirementRefused):
                    self.admission.prepare_loss()

    def test_surfaced_abandoned_chain_is_not_merged(self):
        for cls in h1b.SHAPE:
            with self.subTest(cls=cls):
                self.start(cls)
                a = self.acceptance()
                _, lost, boundary, side = self.lose_suffix(surfaced=True)
                self.assertEqual(read_chain(side, "demo").entries[-1].digest, lost.digest)
                with self.assertRaisesRegex(AdmissionHalted, "abandon|conflict") as refused:
                    self.admission.restore(Source(side))
                (finding, obligation), = refused.exception.surfaced
                about = (f"{boundary.position} {boundary.digest}", f"{lost.position} {lost.digest}")
                self.assertEqual((finding.code, finding.about), ("ABANDONED_ENTRIES_SURFACED", about))
                self.assertEqual((obligation.kind, obligation.about), ("INTEGRITY", about))
                self.assertEqual(self.entries()[-1].digest, boundary.digest)
                self.assertEqual(self.state().current(a["id"]), F)

    def test_evidence_unavailability_remains_adverse(self):
        for cls in h1b.SHAPE:
            with self.subTest(cls=cls):
                self.start(cls)
                acceptance = self.acceptance()
                digest = "sha256:" + "6" * 64
                availability = record("AVAILABILITY", target={"digest": digest}, outcome="UNAVAILABLE",
                                      actor=self.human())
                self.admit_records(availability)
                self.assertEqual(self.state().a.availability(digest), "UNAVAILABLE")
                self.lose_suffix()
                after = self.state()
                self.assertEqual(after.current(acceptance["id"]), F)
                self.assertEqual(after.a.availability(digest), "UNAVAILABLE")

    def test_consultation_names_qualified_head_and_refuses_adverse_imports(self):
        from ssds.dispatcher.consult import consult
        from .test_phase_g_step8a import external
        from .test_phase_g_step8d import PRODUCER_GIT, snapshot

        for cls in h1b.SHAPE:
            with self.subTest(cls=cls):
                producer = KnownLoss("runTest")
                producer.setUp()
                self.addCleanup(producer.doCleanups)
                model = producer.start(cls, repositories=(PRODUCER_GIT,))
                producer.acceptance()
                manifest = test_admission_genesis.MANIFEST + external(
                    {"git": PRODUCER_GIT, "commit": producer.baseline, "path": "guide.md"})
                (self.product / ".ssds" / "manifest.toml").write_text(manifest)
                self.baseline = commit(self.product, f"pin the {cls} fixture producer")
                self.start(cls)
                remote = producer.access

                def reports(chain):
                    return remote.witness_reports(lineage_witnesses(chain))

                for outcome in ("ACCEPTED", "UNQUALIFIED", "RETIRED"):
                    with self.subTest(outcome=outcome):
                        before = snapshot(producer.root)
                        decision = consult(self.state(), self.issuer, self.admit, "model",
                                           expected=remote.chain().entries[0].digest, read_chain=remote.chain,
                                           read_reports=reports, trees=producer.trees, recorded_at="2026-11-03T00:00:00Z",
                                           governs={"mode": "LEGACY", "protocol": "7.2.1"})
                        self.assertEqual((decision.decision, decision.refused), ("ACCEPT", ()), decision)
                        rec = self.state().s.record(self.state().s.of_kind("EXTERNAL_CONSULTATION")[-1])
                        self.assertEqual(rec["outcome"], outcome)
                        self.assertEqual(snapshot(producer.root), before)
                        importing = self.importing(rec["id"])
                        result = self.as_human(importing)
                        if outcome == "ACCEPTED":
                            self.assertEqual(rec["fields"]["head"], remote.chain().entries[-1].digest)
                            self.assertIn(importing["id"], result.admitted)
                            for path in h3b.places(model).values():
                                path.rename(path.with_suffix(".silent"))
                        else:
                            self.assertNotIn("head", rec["fields"])
                            self.assertIn("REF_RECORD", dict(result.refused).get(importing["id"], ()))
                            if outcome == "UNQUALIFIED":
                                for path in h3b.places(model).values():
                                    path.with_suffix(".silent").rename(path)
                                retirement = record("LINEAGE_RETIREMENT", target=None, actor=producer.human(),
                                                    fields={"successor": h1b.SUCCESSOR})
                                sig = sshsig(producer.private, producer.admission.lifecycle_message(retirement))
                                producer.admission.admit_lifecycle(retirement, sig, None)

    def test_acknowledged_or_reclassified_report_reopens(self):
        from .test_gate_lift_l8m_derivation import find
        from ssds.derivation.reports import Reports

        for cls, kind in itertools.product(h1b.SHAPE, ("HUMAN_DECISION", "MATERIALITY_RECLASSIFICATION")):
            with self.subTest(cls=cls, kind=kind):
                self.start(cls, system="ssds-rules/3")
                acceptance = self.acceptance()
                report = with_id({**finding(materiality="MATERIAL", note=kind), "actor": self.human()})
                self.admit_records(report)
                before = find(Workflow(self.state()), report=report["id"])
                self.assertIsNotNone(before)
                if kind == "HUMAN_DECISION":
                    closing = record(kind, target={"obligation": before.id}, actor=self.human(), outcome="ACKNOWLEDGE")
                else:
                    closing = record(kind, target={"record": report["id"]}, actor=self.human(), outcome="ROUTINE")
                self.admit_records(closing)
                self.assertIsNone(find(Workflow(self.state()), report=report["id"]))
                self.lose_suffix()
                after = Workflow(self.state())
                self.assertEqual(after.d.current(acceptance["id"]), F)
                self.assertEqual(find(after, report=report["id"]).id, before.id)
                self.assertEqual(Reports(after).materiality(report["id"])[0], "MATERIAL")
                self.assertFalse(after.s.cont(closing["id"]))


class GitGenesis(h3b.Spoiled):
    """Bind the existing signed fixtures to an H3b witness set."""

    def __init__(self, methodName="runTest", *, deployment_class="TEAM"):
        super().__init__(methodName)
        self.deployment_class = deployment_class

    def spec(self, **overrides):
        model = self.named(self.deployment_class)
        return super().spec(**overrides, witnesses=model, deployment_class=self.deployment_class)


class VersionOnGit(GitGenesis, _rollback_fixture.Rollback):
    pass


class DemotionOnGit(GitGenesis, l8i.SignedCarrier):
    INITIAL = l8i.PROMOTED
    MODES = {**l8i.SignedCarrier.MODES, "p": l8i.NATIVE}


class AdoptionOnGit(GitGenesis, AdoptionFixture):
    pass


class RetainedChanges(unittest.TestCase):
    def test_post_loss_version_rollback_keeps_old_authority_withheld(self):
        from .test_phase_g_7a_schema import LEGACY

        for cls in h1b.SHAPE:
            with self.subTest(cls=cls):
                with _rollback_fixture.fixture(partial(VersionOnGit, deployment_class=cls)) as f:
                    old = f.acceptance("s1", legacy=True)
                    f.native()
                    actual = f.acceptance("s1")
                    self.assertEqual(f.derive().current(actual["id"]), T)
                    f.access = HomeAccess(f.home, "demo")
                    KnownLoss.lose_suffix(f)
                    self.assertEqual(f.derive().current(actual["id"]), F)
                    rollback = f.rollback()
                    self.assertEqual((f.state().mode_spec("s1"), f.state().tenure("s1")), (LEGACY, rollback))
                    self.assertEqual(f.derive().acceptances("s1"), [])
                    self.assertFalse(f.state().cont(old["id"]))

    def test_demotion_and_restoration_keep_retained_structure_and_tenure(self):
        for cls, restored in itertools.product(h1b.SHAPE, (False, True)):
            with self.subTest(cls=cls, restored=restored):
                with _rollback_fixture.fixture(partial(DemotionOnGit, deployment_class=cls)) as f:
                    parent = f.acceptance("s1")
                    former = f.acceptance("p")
                    self.assertEqual(f.derive().current(former["id"]), T)
                    f.prepare_change("demote", l8i.PROMOTED, l8i.NESTED)
                    f.review()
                    f.publish_change()
                    if restored:
                        f.prepare_change("restore", l8i.NESTED, l8i.PROMOTED)
                        f.acceptance("p", frame=f.frame(), basis=f.source_basis(parent))
                        f.review()
                        restored_at = f.publish_change()
                    self.assertEqual(f.derive().current(parent["id"]), T)
                    f.access = HomeAccess(f.home, "demo")
                    KnownLoss.lose_suffix(f)
                    after = f.derive()
                    self.assertFalse(after.s.cont(parent["id"]))
                    self.assertEqual(after.s.view.structure.subj("p"), "p" if restored else "s1")
                    self.assertEqual(after.s.tenure("p"), restored_at if restored else None)
                    self.assertEqual(after.current(former["id"]), F)

    def test_ruleset_adoption_is_reestablished_by_loss(self):
        from ssds.admission.ruleset import digest
        from .test_gate_source_schema2 import at_schema

        for cls in h1b.SHAPE:
            with self.subTest(cls=cls):
                with _rollback_fixture.fixture(partial(AdoptionOnGit, deployment_class=cls)) as f:
                    data = f.policy([f.human()])
                    old_policy = f.history().ruleset(f.history().last)["policy"]
                    adoption, prepared = f.enact(data)
                    self.assertNotEqual(digest(data), old_policy)
                    self.assertEqual(f.history().ruleset(adoption)["policy"], digest(data))
                    target = f.triple()
                    acceptance = f.as_human(record("ACCEPTANCE", target=target, outcome="PASS",
                                                   basis=[content("guide", target["rev"])]))
                    acceptance, attestation = map(at_schema, attested(acceptance))
                    attestation = with_id({**attestation, "target": {"record": acceptance["id"]}})
                    decision = f.send(acceptance, attestation)
                    self.assertIn(acceptance["id"], decision.admitted, decision)
                    self.assertEqual(f.workflow().d.current(acceptance["id"]), T)
                    f.access = HomeAccess(f.home, "demo")
                    change = f.admission.prepare_recovery("WITNESS_SET_REDESIGNATION", f.human(),
                                                          witnesses=f.named(cls, "n"))
                    _, _, boundary, _ = KnownLoss.lose_suffix(f)
                    self.assertEqual(boundary.lifecycle["fields"]["controls"]["ruleset"], prepared.record["fields"])
                    # a record cites the adopted ruleset as every record does: by the digest of its analyzers
                    for rec in (change.record, boundary.lifecycle):
                        self.assertEqual(rec["ruleset"], prepared.record["ruleset"] | {"policy": digest(data)})
                        self.assertRegex(rec["ruleset"]["analyzers"], "^sha256:[0-9a-f]{64}$")
                    self.assertEqual(f.history().ruleset(boundary.position)["policy"], digest(data))
                    self.assertEqual(f.workflow().d.current(acceptance["id"]), F)

    def test_loss_withholds_required_assessment_at_git_witnesses(self):
        from . import test_gate_slice2b_repair as repair

        class EvidenceOnGit(GitGenesis, repair.Native):
            pass

        for cls in h1b.SHAPE:
            with self.subTest(cls=cls):
                with _rollback_fixture.fixture(partial(EvidenceOnGit, deployment_class=cls)) as f:
                    f.test_g07_loss_withheld_assessment()
