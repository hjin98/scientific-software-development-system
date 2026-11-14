"""L8j revision applicability at the real Derivation owner.

These fixtures supply synthetic admitted S0 facts. Signed Admission qualification
for proposals is exercised by the separate L8j Admission tests.
"""

from __future__ import annotations

import unittest

from ssds.derivation import F, P, T, ReconstructionStatus, reconstruction_status

from ._scenario import (
    HUMAN,
    HUMAN_B,
    OWNER,
    Scenario,
    adjudication,
    agent,
    attested,
    challenge,
    integrate,
    judgment,
    submit,
)
from .test_phase_f_step9c_ii_i import adopt
from .test_phase_g_step6 import PARTS, PARTS_FILES


PART = "arch.a"
SUBJECT = "arch"
UNITS = (SUBJECT, PART)


def proposal(sc: Scenario, status: str = "RECONSTRUCTED", *, actor: str = HUMAN) -> dict:
    rec = judgment("RECONSTRUCTION_PROPOSAL", sc.triple(SUBJECT), "PROPOSED",
                   actor=actor, fields={"status": status})
    sc.admit(rec)
    return rec


def edge(sc: Scenario, unit: str, first: str, last: str, cls: str = "EDITORIAL",
         *, outcome: str = "EQUIVALENT", frame: str | dict = "ADMITTED") -> dict:
    rec = judgment("EQUIVALENCE", {"unit": unit, "from": first, "to": last, "class": cls},
                   outcome, actor=HUMAN_B if outcome == "EQUIVALENT" else OWNER, frame=frame)
    sc.admit(*attested(rec))
    return rec


def revisions(sc: Scenario) -> dict[str, str]:
    return {unit: sc.rev(unit) for unit in UNITS}


def change(sc: Scenario, suffix: str) -> dict[str, str]:
    sc.absorb({"arch.md": f"# A\n\na {suffix}\n\n# B\n\nb\n"})
    return revisions(sc)


def restructure(sc: Scenario, manifest: str, task: str, files: dict[str, str] | None = None) -> None:
    transformation, candidate, _ = submit(sc, files or {}, agent("maker"), task, manifest=manifest)
    integrate(sc, transformation, candidate)
    sc.manifest = manifest


class RevisionApplicability(unittest.TestCase):
    def setUp(self) -> None:
        self.sc = Scenario(PARTS, PARTS_FILES)

    def test_each_changed_unit_needs_its_own_mixed_class_bidirectional_walk(self) -> None:
        sc = self.sc
        first = revisions(sc)
        rec = proposal(sc)
        original_prefix = sc.position - 1
        middle = change(sc, "second")
        last = change(sc, "third")
        # This synthetic edge deliberately reuses another unit's endpoints.
        # Its S2 value alone cannot authorize a revision hop for that other unit.
        outside = edge(sc, "impl", first[PART], last[PART])
        parent_edges = [edge(sc, SUBJECT, middle[SUBJECT], first[SUBJECT], "REPRESENTATION"),
                        edge(sc, SUBJECT, middle[SUBJECT], last[SUBJECT], "MIGRATION")]
        excluded = edge(sc, PART, first[PART], last[PART], "CONSUMER:REALIZATION")
        present = sc.derive()
        self.assertEqual([present.current(e["id"]) for e in [*parent_edges, excluded]], [T, T, T])
        self.assertEqual(present.current(outside["id"]), T)
        self.assertEqual(reconstruction_status(present, SUBJECT), ReconstructionStatus("OPAQUE"))

        incomplete = sc.position - 1
        part_first = edge(sc, PART, first[PART], middle[PART])
        self.assertEqual(reconstruction_status(sc.derive(), SUBJECT), ReconstructionStatus("OPAQUE"),
                         "the bidirectional search terminates even with a disconnected edge")
        part_last = edge(sc, PART, last[PART], middle[PART], "REPRESENTATION")
        present = sc.derive()
        self.assertEqual([present.current(e["id"]) for e in (part_first, part_last)], [T, T])
        expected = ReconstructionStatus("RECONSTRUCTED", (rec["id"],))
        self.assertEqual(reconstruction_status(present, SUBJECT), expected)
        self.assertEqual(reconstruction_status(present, SUBJECT), expected)
        self.assertEqual(reconstruction_status(sc.derive(), SUBJECT), expected)
        self.assertEqual(reconstruction_status(sc.derive(original_prefix), SUBJECT), expected)
        self.assertEqual(reconstruction_status(sc.derive(incomplete), SUBJECT), ReconstructionStatus("OPAQUE"))

    def test_transitive_parts_count_but_an_independent_nested_subject_does_not(self) -> None:
        subpart = "arch.a.detail"
        nested = "arch.b"
        manifest = PARTS.replace('id = "arch.a"', 'id = "arch.a"\nrole = "composite"') + """
    [[unit]]
    id = "arch.a.detail"
    subject = false
    part_of = "arch.a"
    scope = [{ file = "arch.md", heading = ["A", "Detail"] }]
    [[unit]]
    id = "arch.b"
    kind = "D3"
    subject = true
    part_of = "arch"
    scope = [{ file = "arch.md", heading = ["B"] }]
"""
        original = "# A\n\na\n\n## Detail\n\nd\n\n# B\n\nb\n"
        sc = Scenario(manifest, {**PARTS_FILES, "arch.md": original})
        first = {unit: sc.rev(unit) for unit in (*UNITS, subpart, nested)}
        self.assertEqual(sc.view().structure.subj(subpart), SUBJECT)
        self.assertEqual(sc.view().structure.subj(nested), nested)
        rec = proposal(sc)
        sc.absorb({"arch.md": original.replace("d\n", "d changed\n").replace("b\n", "b changed\n")})
        for unit, rev in first.items():
            self.assertNotEqual(sc.rev(unit), rev)
        for unit in UNITS:
            edge(sc, unit, first[unit], sc.rev(unit))
        self.assertEqual(reconstruction_status(sc.derive(), SUBJECT), ReconstructionStatus("OPAQUE"))
        edge(sc, subpart, first[subpart], sc.rev(subpart))
        self.assertEqual(reconstruction_status(sc.derive(), SUBJECT).counting, (rec["id"],))

    def test_provisional_blocked_and_vetoed_equivalence_stop_carry(self) -> None:
        for disposition in ("provisional", "blocked", "vetoed"):
            with self.subTest(disposition=disposition):
                sc = Scenario(PARTS, PARTS_FILES)
                first = revisions(sc)
                rec = proposal(sc)
                last = change(sc, "changed")
                edge(sc, SUBJECT, first[SUBJECT], last[SUBJECT])
                hop = edge(sc, PART, first[PART], last[PART])
                before = sc.position - 1
                self.assertEqual(reconstruction_status(sc.derive(), SUBJECT).counting, (rec["id"],))
                if disposition == "vetoed":
                    edge(sc, PART, first[PART], last[PART], outcome="NOT_EQUIVALENT")
                else:
                    objection = challenge({"record": hop["id"]})
                    sc.admit(objection)
                    if disposition == "provisional":
                        sc.admit(judgment("RISK_OVERRIDE", {"record": objection["id"]}, None, actor=OWNER,
                                          fields={"continuation": {"subjects": [SUBJECT], "items": [], "kinds": []}}))
                present = sc.derive()
                self.assertEqual(present.current(hop["id"]), P if disposition == "provisional" else F)
                self.assertEqual(reconstruction_status(present, SUBJECT), ReconstructionStatus("OPAQUE"))
                self.assertEqual(reconstruction_status(sc.derive(before), SUBJECT).counting, (rec["id"],))

    def test_an_enacted_transformation_can_supply_current_equivalence(self) -> None:
        sc = self.sc
        first = revisions(sc)
        rec = proposal(sc)
        transformation, candidate, _ = submit(sc, {"arch.md": "# A\n\na changed\n\n# B\n\nb\n"},
                                               agent("maker"), "change-by-transformation")
        frame = {"transformation": transformation}
        hops = [edge(sc, unit, first[unit], sc.rev(unit, candidate), frame=frame) for unit in UNITS]
        before = sc.derive()
        self.assertEqual([before.current(hop["id"]) for hop in hops], [F, F])
        self.assertEqual(reconstruction_status(before, SUBJECT).counting, (rec["id"],))
        pending = before.frame_support(transformation)
        self.assertIsNotNone(pending)
        self.assertEqual([pending.current(hop["id"]) for hop in hops], [T, T])
        self.assertEqual(reconstruction_status(pending, SUBJECT), ReconstructionStatus("OPAQUE"),
                         "the candidate endpoint has no admitted revision evidence yet")

        integrate(sc, transformation, candidate)
        present = sc.derive()
        self.assertEqual([present.current(hop["id"]) for hop in hops], [T, T])
        self.assertEqual(reconstruction_status(present, SUBJECT).counting, (rec["id"],))

    def test_loss_holds_the_proposal_but_withholds_an_unheld_equivalence(self) -> None:
        sc = self.sc
        first = revisions(sc)
        rec = proposal(sc)
        last = change(sc, "changed")
        edge(sc, SUBJECT, first[SUBJECT], last[SUBJECT])
        hop = edge(sc, PART, first[PART], last[PART])
        self.assertEqual(reconstruction_status(sc.derive(), SUBJECT).counting, (rec["id"],))
        sc.recovery()
        loss, = sc.derive().s.of_kind("LEDGER_LOSS")
        attest = judgment("CONTINUITY_ATTESTATION", {"loss": loss}, None, actor=OWNER,
                          fields={"scope_form": "COMPLEMENT", "listed": [hop["id"]], "evidence": []})
        sc.admit(attest)
        present = sc.derive()
        self.assertTrue(present.s.cont(rec["id"]))
        self.assertEqual(present.current(hop["id"]), F)
        self.assertEqual(reconstruction_status(present, SUBJECT), ReconstructionStatus("OPAQUE"))

    def test_intermediate_revision_in_a_different_part_scope_cannot_bridge(self) -> None:
        sc = self.sc
        first = revisions(sc)
        subject_scope = sc.triple(SUBJECT)["scope_id"]
        part_scope = sc.view().scope_id(PART)
        rec = proposal(sc)
        switched = PARTS.replace('heading = ["A"]', 'heading = ["B"]')
        restructure(sc, switched, "change-part-scope")
        middle = sc.rev(PART)
        self.assertEqual(sc.triple(SUBJECT)["scope_id"], subject_scope)
        self.assertNotEqual(sc.view().scope_id(PART), part_scope)
        restructure(sc, PARTS, "restore-part-scope", {"arch.md": "# A\n\na changed\n\n# B\n\nb\n"})
        last = revisions(sc)
        self.assertEqual(sc.view().scope_id(PART), part_scope)
        parent = edge(sc, SUBJECT, first[SUBJECT], last[SUBJECT])
        through_other_scope = (edge(sc, PART, first[PART], middle), edge(sc, PART, last[PART], middle))
        present = sc.derive()
        self.assertEqual([present.current(e["id"]) for e in (parent, *through_other_scope)], [T, T, T])
        self.assertEqual(reconstruction_status(present, SUBJECT), ReconstructionStatus("OPAQUE"))
        edge(sc, PART, first[PART], last[PART])
        self.assertEqual(reconstruction_status(sc.derive(), SUBJECT).counting, (rec["id"],))

    def test_prior_vectors_include_every_partition_but_never_later_positions(self) -> None:
        for before_proposal in (False, True):
            with self.subTest(before_proposal=before_proposal):
                sc = Scenario(PARTS, PARTS_FILES)
                initial = sc.triple(SUBJECT)
                initial_part = sc.rev(PART)
                if not before_proposal:
                    rec = proposal(sc)
                refined = PARTS + """
    [[unit]]
    id = "arch.b"
    subject = false
    part_of = "arch"
    scope = [{ file = "arch.md", heading = ["B"] }]
"""
                restructure(sc, refined, "refine-parts")
                self.assertEqual(sc.triple(SUBJECT), initial)
                if before_proposal:
                    rec = proposal(sc)
                self.assertEqual(reconstruction_status(sc.derive(), SUBJECT).counting, (rec["id"],))
                last = change(sc, "changed")
                parent = edge(sc, SUBJECT, initial["rev"], last[SUBJECT])
                part = edge(sc, PART, initial_part, last[PART])
                present = sc.derive()
                self.assertEqual([present.current(e["id"]) for e in (parent, part)], [T, T])
                self.assertEqual(reconstruction_status(present, SUBJECT), ReconstructionStatus("OPAQUE"))
                # After restoring the original member set, only the original vector matches.
                # The refined vector blocks carry exactly when it was also seen before admission.
                restructure(sc, PARTS, "restore-member-set")
                self.assertNotEqual(sc.triple(SUBJECT), initial)
                expected = () if before_proposal else (rec["id"],)
                self.assertEqual(reconstruction_status(sc.derive(), SUBJECT).counting, expected)

    def test_same_scope_revision_return_and_subject_scope_return_differ(self) -> None:
        sc = self.sc
        initial = sc.triple(SUBJECT)
        rec = proposal(sc)
        before = sc.position - 1
        change(sc, "another revision")
        self.assertEqual(reconstruction_status(sc.derive(), SUBJECT), ReconstructionStatus("OPAQUE"))
        sc.absorb({"arch.md": PARTS_FILES["arch.md"]})
        self.assertEqual(sc.triple(SUBJECT), initial)
        self.assertEqual(reconstruction_status(sc.derive(), SUBJECT).counting, (rec["id"],))

        switched = PARTS.replace('scope = [{ path = "arch.md" }]', 'scope = [{ file = "arch.md" }]')
        restructure(sc, switched, "change-subject-scope")
        self.assertNotEqual(sc.triple(SUBJECT)["scope_id"], initial["scope_id"])
        restructure(sc, PARTS, "restore-subject-scope")
        self.assertEqual(sc.triple(SUBJECT), initial)
        self.assertEqual(reconstruction_status(sc.derive(), SUBJECT), ReconstructionStatus("OPAQUE"))
        self.assertEqual(reconstruction_status(sc.derive(before), SUBJECT).counting, (rec["id"],))


class PolicyAndStanding(unittest.TestCase):
    def test_evaluated_policy_changes_counting_without_rewriting_the_prefix(self) -> None:
        sc = Scenario(PARTS, PARTS_FILES,
                      policy=f'schema = 1\n[domains.D3]\nacceptors = ["class:AGENT"]\ncutover_holders = ["{HUMAN}"]\n')
        former = proposal(sc, "PARTIAL")
        incoming = proposal(sc, actor=HUMAN_B)
        before = sc.position - 1
        expected_before = ReconstructionStatus("PARTIAL", (former["id"],), (incoming["id"],))
        self.assertEqual(reconstruction_status(sc.derive(), SUBJECT), expected_before)
        adopt(sc, f'schema = 1\n[domains.D3]\nacceptors = ["{HUMAN_B}"]\n')
        self.assertEqual(reconstruction_status(sc.derive(), SUBJECT),
                         ReconstructionStatus("RECONSTRUCTED", (incoming["id"],), (former["id"],)))
        self.assertEqual(reconstruction_status(sc.derive(before), SUBJECT), expected_before)

    def test_loss_withholds_a_low_proposal_and_cannot_revive_revocation(self) -> None:
        sc = Scenario(PARTS, PARTS_FILES)
        revoked = proposal(sc, "OPAQUE")
        eligible = proposal(sc, "PARTIAL", actor=HUMAN_B)
        objection = challenge({"record": revoked["id"]}, actor=OWNER)
        sc.admit(objection)
        self.assertEqual(reconstruction_status(sc.derive(), SUBJECT).status, "OPAQUE",
                         "an unresolved blocking challenge alone does not dispose of a proposal")
        verdict = adjudication(objection["id"], "UPHELD")
        sc.admit(verdict)
        self.assertEqual(reconstruction_status(sc.derive(), SUBJECT), ReconstructionStatus("PARTIAL", (eligible["id"],)))

        low = proposal(sc, "OPAQUE", actor=OWNER)
        sc.recovery()
        loss, = sc.derive().s.of_kind("LEDGER_LOSS")
        self.assertEqual(reconstruction_status(sc.derive(), SUBJECT), ReconstructionStatus("OPAQUE"))
        # EXPLICIT coverage follows the proposal's target path into its adjudication.
        # Use COMPLEMENT so the proposal itself is held, while its restrictive verdict is not held.
        attest = judgment("CONTINUITY_ATTESTATION", {"loss": loss}, None, actor=OWNER,
                          fields={"scope_form": "COMPLEMENT", "listed": [verdict["id"], low["id"]], "evidence": []})
        sc.admit(attest)
        present = sc.derive()
        self.assertTrue(present.s.cont(revoked["id"]))
        self.assertFalse(present.s.cont(verdict["id"]))
        self.assertFalse(present.s.cont(low["id"]))
        self.assertEqual(present.s.status1(revoked["id"]), "REVOKED")
        self.assertEqual(reconstruction_status(present, SUBJECT), ReconstructionStatus("PARTIAL", (eligible["id"],)))

    def test_lost_or_revoked_replacement_does_not_restore_superseded_proposal(self) -> None:
        for disposition in ("lost", "revoked"):
            with self.subTest(disposition=disposition):
                sc = Scenario(PARTS, PARTS_FILES)
                old = proposal(sc, "PARTIAL")
                other = proposal(sc, actor=HUMAN_B)
                replacement = judgment("RECONSTRUCTION_PROPOSAL", sc.triple(SUBJECT), "PROPOSED",
                                       actor=HUMAN, fields={"status": "OPAQUE"}, supersedes=[old["id"]])
                sc.admit(replacement)
                self.assertEqual(reconstruction_status(sc.derive(), SUBJECT),
                                 ReconstructionStatus("OPAQUE", (other["id"], replacement["id"])))

                if disposition == "lost":
                    sc.recovery()
                    loss, = sc.derive().s.of_kind("LEDGER_LOSS")
                    sc.admit(judgment("CONTINUITY_ATTESTATION", {"loss": loss}, None, actor=OWNER,
                                      fields={"scope_form": "COMPLEMENT", "listed": [replacement["id"]],
                                              "evidence": []}))
                    self.assertTrue(sc.derive().s.cont(old["id"]))
                    self.assertFalse(sc.derive().s.cont(replacement["id"]))
                else:
                    objection = challenge({"record": replacement["id"]}, actor=HUMAN_B)
                    sc.admit(objection)
                    sc.admit(adjudication(objection["id"], "UPHELD"))
                    self.assertEqual(sc.derive().s.status1(replacement["id"]), "REVOKED")
                self.assertEqual(reconstruction_status(sc.derive(), SUBJECT),
                                 ReconstructionStatus("RECONSTRUCTED", (other["id"],)))
