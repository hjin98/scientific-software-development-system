"""L8j signed Admission and Interface qualification (including SD-200)."""

from dataclasses import replace
from unittest.mock import patch

from ssds.admission.engine import Admission, shadow_boundary
from ssds.admission.genesis import admit_genesis, prepare_genesis
from ssds.admission.request import BoundaryRefused, request_message
from ssds.cli import HomeAccess
from ssds.derivation import reconstruction_status
from ssds.derivation.state import T
from ssds.interface.operations import Session
from ssds.ledger.append import AppendRefused
from ssds.ledger.read import human_key_id, with_id

from . import test_admission_genesis as genesis
from . import test_admission_requests as requests
from . import test_phase_g_step6 as adoption
from ._fixtures import commit, human_key, record, sshsig, view


ALT_SCOPE = genesis.MANIFEST.replace('scope = [{ path = "guide.md" }]',
                                     'scope = [{ file = "guide.md" }]')


class SignedReconstruction(adoption.Adopting, genesis.GenesisFixture):
    entries = requests.RequestFixture.entries
    request = requests.RequestFixture.request
    human = requests.RequestFixture.human

    def setUp(self) -> None:
        super().setUp()
        self.peer_key, peer_public = human_key(self.root, "peer")
        self.candidate_key, candidate_public = human_key(self.root, "candidate")
        self.peer = human_key_id(peer_public)
        self.candidate = human_key_id(candidate_public)
        (self.product / ".ssds" / "policy.toml").write_text(
            f'schema = 1\n[domains.D3]\nowner = "{self.human()}"\n'
            f'acceptors = ["{self.human()}", "{self.peer}"]\n'
            f'[domains.D4]\nacceptors = ["class:AGENT"]\ncutover_holders = ["{self.peer}"]\n'
        )
        self.baseline = commit(self.product, "configure human signers")
        spec = self.spec(human_keys=(self.public, peer_public, candidate_public))
        prepared = prepare_genesis(spec, self.home, self.trees)
        self.assertTrue(prepared.valid, prepared.problems)
        admit_genesis(self.home, "demo", sshsig(self.private, prepared.message))
        self.real = Admission(self.home, "demo", self.trees, product=self.product)

    def signed(self, records, *, actor=None, key=None, **overrides):
        state = self.chain_state().s
        request = self.request(records, **{"base_position": state.n, "base_commit": state.h.head(state.n), **overrides})
        request["binding"] = {"human": {"actor": actor or self.human(),
                                         "signature": sshsig(key or self.private, request_message(request))}}
        return request

    def proposal(self, status="PARTIAL", subject="guide", *, triple=None, actor=None, supersedes=()):
        subject, scope, rev = triple or self.chain_state().s.subject_triple(subject)
        return record("RECONSTRUCTION_PROPOSAL", target={"subject": subject, "scope_id": scope, "rev": rev},
                      outcome="PROPOSED", fields={"status": status}, actor=actor or self.human(),
                      supersedes=supersedes)

    def submit(self, proposal, *, actor=None, key=None):
        request = self.signed([proposal], actor=actor, key=key)
        return self.real.admit(request, request["base_commit"])

    def assert_admitted(self, result, *records):
        for rec in records:
            self.assertIn(rec["id"], result.admitted, result)

    def status(self, subject="guide"):
        return reconstruction_status(self.chain_state(), subject)

    def session_status(self):
        return self.session().status()

    def session(self):
        return Session(HomeAccess(self.home, "demo"), self.trees)

    def observe_content(self, content, note):
        (self.product / "guide.md").write_text(content)
        observed = commit(self.product, note)
        report = with_id({**requests.finding(note=note), "actor": self.human()})
        self.assert_admitted(self.real.admit(self.signed([report], base_commit=observed), observed), report)
        return observed

    def change_scope(self, manifest, note):
        observed = self.foreign(manifest, note)
        result = self.adopt(observed)
        self.assertEqual(result.decision, "ACCEPT", result)
        return observed

    def test_signed_scope_return_refuses_old_status_and_preserves_report(self):
        triple = self.chain_state().s.subject_triple("guide")
        proposal = self.proposal(triple=triple)
        report = with_id({**requests.finding(note="co-submitted scope report"), "actor": self.human()})
        request = self.signed([proposal, report])

        self.change_scope(ALT_SCOPE, "alternate guide scope")
        self.assertNotEqual(self.chain_state().s.subject_triple("guide")[1], triple[1])
        observed = self.change_scope(genesis.MANIFEST, "return original guide scope")
        returned = self.chain_state().s
        self.assertEqual(returned.subject_triple("guide"), triple)
        self.assertGreater(returned.tenure("guide"), request["base_position"])

        result = self.real.admit(request, observed)
        self.assertEqual(result.decision, "REJECT")
        self.assertNotIn("REF_BASE", result.reasons)
        self.assertEqual(dict(result.refused).get(proposal["id"]), ("REF_BASE",))
        self.assert_admitted(result, report)
        held = self.chain_state().s
        self.assertIn(report["id"], held.records)
        self.assertNotIn(proposal["id"], held.records)
        self.assertEqual(self.status().status, "OPAQUE")

        rewritten = {**request, "base_position": held.n, "base_commit": observed}
        self.assertNotEqual(request_message(rewritten), request_message(request))
        rejected = self.real.admit(rewritten, observed)
        self.assertIn("AUTH_ENVELOPE", rejected.reasons, rejected)
        self.assertNotIn(proposal["id"], self.chain_state().s.records)
        self.assert_admitted(self.submit(proposal), proposal)
        self.assertEqual((self.status().status, self.status().counting), ("PARTIAL", (proposal["id"],)))

    def test_retry_rechecks_scope_at_the_new_held_head(self):
        proposal = self.proposal()
        report = with_id({**requests.finding(note="report from the retried request"), "actor": self.human()})
        request = self.signed([proposal, report])
        original = self.real
        writer = replace(original)
        attempts = []

        def intervening_commit(entry, *args, **kwargs):
            accepted = proposal["id"] in {rec["id"] for rec in entry["records"]}
            attempts.append(accepted)
            if len(attempts) == 1:
                self.assertTrue(accepted)
                self.change_scope(ALT_SCOPE, "intervening scope")
                self.change_scope(genesis.MANIFEST, "return scope")
                # CAS loss is the test seam. The competing writer uses real witnessed Admission.
                raise AppendRefused("competing writer won")
            return original.commit(entry, *args, **kwargs)

        def reconcile_at_current_head(chain, entries, support, obs, **kwargs):
            state = self.chain_state().s
            return reconcile(chain, entries, support, state.h.head(state.n), **kwargs)

        reconcile = writer._reconcile
        with patch.object(writer, "commit", side_effect=intervening_commit), \
                patch.object(writer, "_reconcile", side_effect=reconcile_at_current_head):
            result = writer.admit(request, request["base_commit"])

        self.assertEqual(attempts, [True, False])
        self.assertEqual(dict(result.refused).get(proposal["id"]), ("REF_BASE",))
        self.assert_admitted(result, report)

    def test_quarantined_manifest_declaration_cannot_supply_a_subject_target(self):
        declaration = genesis.MANIFEST.replace('id = "guide"', 'id = "unadopted"').replace(
            'part_of = "guide"', 'part_of = "unadopted"')
        observed = self.foreign(declaration, "propose replacement subject")
        state = self.chain_state().s
        self.assertIn("guide", state.view.structure.units)
        self.assertNotIn("unadopted", state.view.structure.units)
        self.assertTrue(state.s0.quarantine)
        # Construct the would-be exact target from the observed manifest, outside effective structure.
        proposed = view(state.view.tree)
        triple = ("unadopted", proposed.scope_id("unadopted"), proposed.rev("unadopted"))
        proposal = self.proposal(triple=triple)
        request = self.signed([proposal], base_commit=observed)
        result = self.real.admit(request, observed)
        self.assertEqual(dict(result.refused).get(proposal["id"]), ("REF_TARGET",), result)
        self.assertNotIn(proposal["id"], self.chain_state().s.records)

    def test_target_must_exist_at_signed_base_in_its_current_scope_interval(self):
        initial = self.chain_state().s.subject_triple("guide")
        original = (self.product / "guide.md").read_text()
        self.change_scope(ALT_SCOPE, "scope break")
        self.observe_content(original + "\nText changed without editing a declaration.\n", "change guide content")
        self.change_scope(genesis.MANIFEST, "restore original guide declaration")
        base = self.chain_state().s
        self.assertEqual(base.subject_triple("guide")[:2], initial[:2])
        self.assertNotEqual(base.subject_triple("guide")[2], initial[2])
        self.assertTrue(all(base.h.view(pos).rev("guide") != initial[2]
                            for pos in range(base.tenure("guide"), base.n + 1)))
        proposal = self.proposal(triple=initial)
        request = self.signed([proposal])

        returned = self.observe_content(original, "restore original guide bytes")
        state = self.chain_state().s
        self.assertEqual(state.subject_triple("guide"), initial)
        self.assertEqual(state.tenure("guide"), base.tenure("guide"))
        refused = self.real.admit(request, returned)
        self.assertEqual(dict(refused.refused).get(proposal["id"]), ("REF_TARGET",))
        self.assertNotIn(proposal["id"], self.chain_state().s.records)
        self.assert_admitted(self.submit(proposal), proposal)
        self.assertEqual(self.status().counting, (proposal["id"],))

    def test_counting_and_candidates_use_the_signed_actor_and_domain_policy(self):
        initial = self.session_status()
        self.assertEqual(initial["subjects"]["guide"]["reconstruction"],
                         {"status": "OPAQUE", "counting": (), "candidates": ()})
        self.assertNotIn("reconstruction", initial["subjects"]["ssds.manifest"])
        candidate = self.proposal("OPAQUE", actor=self.candidate)
        self.assert_admitted(self.submit(candidate, actor=self.candidate, key=self.candidate_key), candidate)
        forged = self.proposal(actor=self.peer)
        self.assertEqual(dict(self.submit(forged).refused).get(forged["id"]), ("AUTH_ACTOR",))

        high = self.proposal("RECONSTRUCTED")
        low = self.proposal("PARTIAL", actor=self.peer)
        self.assert_admitted(self.submit(high), high)
        self.assert_admitted(self.submit(low, actor=self.peer, key=self.peer_key), low)
        self.assertEqual(self.chain_state().j.owner(low), self.human())
        owner_override = self.proposal("RECONSTRUCTED", supersedes=(low["id"],))
        self.assertEqual(dict(self.submit(owner_override).refused).get(owner_override["id"]), ("AUTH_SUPERSEDES",))

        status = self.session_status()
        self.assertEqual(status["subjects"]["guide"]["reconstruction"],
                         {"status": "PARTIAL", "counting": (high["id"], low["id"]),
                          "candidates": (candidate["id"],)})
        self.assertEqual(status["subjects"]["guide"]["status"], initial["subjects"]["guide"]["status"])
        self.assertEqual(status["obligations"], initial["obligations"])

        same_author_low = self.proposal("OPAQUE")
        self.assert_admitted(self.submit(same_author_low), same_author_low)
        self.assertEqual(self.status().status, "OPAQUE")
        self.assertEqual(self.status().counting, (high["id"], low["id"], same_author_low["id"]))
        owner_replacement = self.proposal("RECONSTRUCTED", supersedes=(same_author_low["id"],))
        self.assert_admitted(self.submit(owner_replacement), owner_replacement)
        peer_replacement = self.proposal("RECONSTRUCTED", actor=self.peer, supersedes=(low["id"],))
        self.assert_admitted(self.submit(peer_replacement, actor=self.peer, key=self.peer_key), peer_replacement)
        self.assertEqual(self.status().status, "RECONSTRUCTED")
        self.assertEqual(self.status().counting, (high["id"], owner_replacement["id"], peer_replacement["id"]))

        code_candidate = self.proposal("OPAQUE", subject="code")
        self.assert_admitted(self.submit(code_candidate), code_candidate)
        holder = self.proposal("PARTIAL", subject="code", actor=self.peer)
        self.assert_admitted(self.submit(holder, actor=self.peer, key=self.peer_key), holder)
        status = self.session_status()["subjects"]["code"]["reconstruction"]
        self.assertEqual(status, {"status": "PARTIAL", "counting": (holder["id"],),
                                  "candidates": (code_candidate["id"],)})

    def test_open_challenge_leaves_proposal_standing_and_upholding_disposes_it(self):
        low = self.proposal("PARTIAL", actor=self.peer)
        self.assert_admitted(self.submit(low, actor=self.peer, key=self.peer_key), low)
        high = self.proposal("RECONSTRUCTED")
        self.assert_admitted(self.submit(high), high)
        challenge = record("CHALLENGE", target={"record": low["id"]}, actor=self.candidate,
                           fields={"blocking": True, "serious": False, "inquiry": "CONFIRMATORY"})
        self.assert_admitted(self.submit(challenge, actor=self.candidate, key=self.candidate_key), challenge)
        self.assertEqual(self.status().counting, (low["id"], high["id"]))

        upheld = record("ADJUDICATION", target={"record": challenge["id"]}, outcome="UPHELD", actor=self.human())
        attested = record("NON_AUTHORSHIP_ATTESTATION", target={"record": upheld["id"]}, outcome="NOT_AUTHOR",
                          actor=self.human())
        request = self.signed([upheld, attested])
        self.assert_admitted(self.real.admit(request, request["base_commit"]), upheld, attested)
        self.assertEqual((self.status().status, self.status().counting), ("RECONSTRUCTED", (high["id"],)))

    def test_original_units_form_and_admitted_frame_boundary(self):
        state = self.chain_state().s
        units = record("RECONSTRUCTION_PROPOSAL", target={"units": ["guide.intro"]}, outcome="PROPOSED",
                       actor=self.human())
        self.assert_admitted(self.submit(units), units)
        self.assertEqual(self.status().counting, ())
        held = self.chain_state().s
        for unit in ("ssds.manifest", "guide.intro"):
            with self.subTest(unit=unit):
                proposal = self.proposal(triple=(unit, held.view.scope_id(unit), held.view.rev(unit)))
                result = self.submit(proposal)
                self.assertEqual(dict(result.refused).get(proposal["id"]), ("REF_TARGET",), result)

        proposal = self.proposal()
        candidate = with_id({**proposal, "frame": {"transformation": state.h.chain.entries[0].digest}})
        result = self.submit(candidate)
        self.assertEqual(dict(result.refused).get(candidate["id"]), ("SCHEMA_UNSUPPORTED",), result)

        bounded = replace(self.real, entry_policy=shadow_boundary)
        request = self.signed([proposal])
        with self.assertRaisesRegex(BoundaryRefused, "later phase"):
            bounded.admit(request, request["base_commit"])
        self.assert_admitted(self.real.admit(request, request["base_commit"]), proposal)

    def test_signed_equivalence_carries_status_with_a_stable_member_vector(self):
        proposal = self.proposal()
        self.assert_admitted(self.submit(proposal), proposal)
        before = self.session()
        original = (self.product / "guide.md").read_text()
        self.observe_content(original.replace("Run it.", "Run the tool."), "edit guide usage")
        state = self.chain_state().s
        scope, revision = state.subject_triple("guide")[1:]
        target = proposal["target"]
        self.assertEqual(scope, target["scope_id"])
        self.assertNotEqual(revision, target["rev"])
        self.assertEqual(self.status().status, "OPAQUE")

        equivalence = record("EQUIVALENCE", target={"unit": "guide", "from": revision, "to": target["rev"],
                                                    "class": "EDITORIAL"}, outcome="EQUIVALENT", actor=self.human())
        attested = record("NON_AUTHORSHIP_ATTESTATION", target={"record": equivalence["id"]}, outcome="NOT_AUTHOR",
                          actor=self.human())
        request = self.signed([equivalence, attested])
        self.assert_admitted(self.real.admit(request, request["base_commit"]), equivalence, attested)
        support = self.chain_state()
        self.assertEqual(support.current(equivalence["id"]), T)
        warm = self.session()
        status = warm.status()
        self.assertEqual(status["subjects"]["guide"]["reconstruction"],
                         {"status": "PARTIAL", "counting": (proposal["id"],), "candidates": ()})
        self.assertEqual(warm.status(), status)
        self.assertEqual(self.session_status(), status)
        self.assertLess(before.status()["head"]["position"], status["head"]["position"])
        self.assertEqual(before.status()["subjects"]["guide"]["rev"], target["rev"])
        self.assertEqual(before.status()["subjects"]["guide"]["reconstruction"],
                         status["subjects"]["guide"]["reconstruction"])

    def test_a_signed_request_at_a_byte_preserving_refinement_remains_valid(self):
        proposal = self.proposal()
        request = self.signed([proposal])
        initial = self.chain_state().s.subject_triple("guide")
        observed = self.change_scope(genesis.MANIFEST + adoption.REFINED_PART, "add a guide part")
        refined = self.chain_state().s
        self.assertIn("guide.usage", refined.view.structure.units)
        self.assertEqual(refined.subject_triple("guide"), initial)
        self.assert_admitted(self.real.admit(request, observed), proposal)
        self.assertEqual(self.status().counting, (proposal["id"],))
