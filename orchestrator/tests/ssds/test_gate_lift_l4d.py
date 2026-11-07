"""Gate-lift plan L4d: the pending candidate's ends and waits (plan §4.6, "L4 detailed"; the integration design I1;
SD-165; readings R39, R45-R49).

* Each end at its event: integration (1), merit refusal (2), own-unit move (3), no frame (3a, an ungoverned
  conflict included), an iteration route (4: an unclean result, an adverse review, an adverse prospective acceptance
  routing ``COORDINATE(plan)`` under R39), out of scope (5), unbindable (8).
* The latches: a revert revives nothing, and relief of an adverse review after end 4 revives nothing (R48).
* A state-dependent ``INCOMPLETE`` waits on its frame route (SD-165, R49, R68); a result-intrinsic one is the iteration
  route.
* ``REVIEW(X)`` is derived only while X is pending, and a ``REFUSED`` one stays derived (R47).

Expected values come from the texts cited, never from the code under test.
"""

from __future__ import annotations

import json
import unittest
from unittest import mock

from ssds.derivation.workflow import WAITING, Workflow
from ssds.ledger.read import transformation_id, with_id

from ._fixtures import admission_body, record, tree
from ._scenario import OWNER, agent, content, fresh, judgment
from .test_lint import item_block, plan_text
from .test_routes import SLOTS, Flow


class EvidenceFlow(Flow):
    """An IMPLEMENT item whose contract requires runner evidence (``tests.conv`` by ``ci``): its candidate's
    conformance is ``INCOMPLETE`` until a runner runs, a state-dependent ``INCOMPLETE`` (the design I1)."""

    def __init__(self) -> None:
        from ._scenario import Scenario
        from .test_lint import FILES, MANIFEST

        self.sc = Scenario(MANIFEST, {**FILES, "plans/work.md": plan_text(item_block(write_scope='["src/"]'))})
        self.accept_plan()
        self.counter = 0

    def submit_src(self, text: str) -> tuple[str, str]:
        self.counter += 1
        task = f"task-{self.counter}"
        base, cand, x, _ = self._candidate({"src/solver.py": text})
        item = self.item()
        result = record("TASK_RESULT", target={"task": task, "candidate": cand, "transformation": x, "base": base},
                        outcome="COMPLETE", actor=agent("maker"), actor_class="AGENT", frame={"transformation": x},
                        fields={"slots": SLOTS})
        result["binding"] = dict(fresh(agent("maker"), task), obligation=item.obligation.id,
                                 item={"unit": "plan.work.item", "rev": self.sc.rev("plan.work.item")})
        self.sc.admit(with_id(result))
        return x, cand


def submit_files(f: Flow, files: dict[str, str], envelope: bytes | None = None) -> tuple[str, str]:
    """A candidate result for the Flow item changing ``files``; with ``envelope``, its binding names a stored
    envelope (the bytes carried by the result's entry)."""

    import hashlib

    f.counter += 1
    task = f"task-{f.counter}"
    base, cand, x, _ = f._candidate(files)
    item = f.item()
    result = record("TASK_RESULT", target={"task": task, "candidate": cand, "transformation": x, "base": base},
                    outcome="COMPLETE", actor=agent("maker"), actor_class="AGENT", frame={"transformation": x},
                    fields={"slots": SLOTS})
    binding = dict(fresh(agent("maker"), task), obligation=item.obligation.id,
                   item={"unit": "plan.work.item", "rev": f.sc.rev("plan.work.item")})
    if envelope is not None:
        digest = "sha256:" + hashlib.sha256(envelope).hexdigest()
        binding["envelope"] = digest
        f.sc.objects[f.sc.position] = {digest: envelope}
    result["binding"] = binding
    f.sc.admit(with_id(result))
    return x, cand


def end(f: Flow):
    item = f.item()
    return item.candidate_end[0] if item.candidate_end else None


def reviews_of(f: Flow, x: str) -> list:
    return [o for o in f.w().obligations if o.kind == "REVIEW" and o.target.get("transformation") == x]


class EachEndAtItsEvent(unittest.TestCase):
    """The design I1's ends 1-8 (catalogue §10.3, §10.4)."""

    def test_a_candidate_is_pending_until_an_event(self) -> None:
        f = Flow()
        x, _ = f.submit("# Records\nThe solver adapts.\n")
        f.sc.absorb({"design.md": "# Design\nunrelated\n"})
        self.assertEqual((f.route(), end(f)), ("pending-candidate", None))
        self.assertEqual(len(reviews_of(f, x)), 1)

    def test_integration_ends_it(self) -> None:
        f = Flow()
        x, cand = f.submit("# Records\nThe solver adapts.\n")
        f.integrate(x, cand)
        self.assertIsNone(f.item().pending)

    def test_a_merit_refusal_ends_it(self) -> None:
        f = Flow()
        x, cand = f.submit("# Records\nThe solver adapts.\n")
        f.sc.entries.append(admission_body(f.sc.position, f.sc.head, f.sc.head, integrates=x, decision="REJECT"))
        self.assertIsNone(f.item().pending)
        self.assertEqual(f.route(), "re-dispatch")

    def test_an_own_unit_move_ends_it_and_a_revert_revives_nothing(self) -> None:
        f = Flow()
        x, _ = f.submit("# Records\nThe solver adapts.\n")
        f.sc.absorb({"records.md": "# Records\nThe solver adapts.\n"})  # the head makes X's own change (S-13)
        self.assertEqual((end(f), f.route()), ("3 own-unit move", "re-dispatch"))
        self.assertEqual(reviews_of(f, x), [], "R47: an ended X derives no REVIEW(X)")
        f.sc.absorb({"records.md": "# Records\n"})  # the head reverts to tree(B)
        self.assertEqual(end(f), "3 own-unit move", "a latch: a revert does not revive X (the design I1)")

    def test_a_conflict_ends_it_by_3a(self) -> None:
        """I1 end 3a, checked before end 3: every conflict (the ungoverned one is test_gate_lift_l4c's)."""

        f = Flow()
        f.submit("# Records\nmine\n")
        f.sc.absorb({"records.md": "# Records\ntheirs\n"})
        self.assertEqual(end(f), "3a no frame (conflict)")

    def test_an_out_of_scope_candidate_ends_at_its_admission(self) -> None:
        f = Flow()
        submit_files(f, {"records.md": "# Records\nmine\n", "loose.txt": "mine\n"})
        self.assertEqual(end(f), "5 out of scope")

    def test_an_unclean_result_ends_it(self) -> None:
        f = Flow()
        f.submit("# Records\nHalf.\n", outcome="PARTIAL")
        self.assertIsNone(f.item().pending)
        self.assertEqual(f.route(), "re-dispatch")

    def test_an_adverse_review_ends_it_and_relief_revives_nothing(self) -> None:
        """I1 end 4; R48: relief of the adverse review after the end does not revive X."""

        f = Flow()
        x, cand = f.submit("# Records\nWrong.\n")
        adverse = f.review(x, cand, "NO_PASS", findings=[{"obligation": "o1", "units": ["records"]}])
        self.assertEqual(end(f), "4 adverse review")
        self.assertEqual(len(reviews_of(f, x)), 1, "R47: a REFUSED REVIEW(X) stays derived")
        from ._scenario import adjudication, attested, challenge

        c = challenge({"record": adverse["id"]})  # relief by route 4: an upheld challenge (§5.10 (d))
        f.sc.admit(c)
        f.sc.admit(*attested(adjudication(c["id"], "UPHELD")))
        self.assertFalse(f.w().d.j.stands_adverse(adverse["id"]), "the relief holds at the head")
        self.assertEqual(end(f), "4 adverse review", "R48: end 4 latched at the head where it held")

    def test_an_adverse_prospective_acceptance_coordinates(self) -> None:
        """R39 (catalogue §10.2): an adverse answer to an acceptance obligation routes ``COORDINATE(plan)``, keyed on
        the acceptance record."""

        f = Flow()
        x, cand = f.submit("# Records\nThe solver adapts.\n")
        view = f.sc.view(cand)
        acceptance = judgment("ACCEPTANCE", {"subject": "records", "scope_id": view.scope_id("records"),
                                             "rev": view.rev("records")}, "FAIL", actor=OWNER,
                              frame={"transformation": x}, basis=[content("records", view.rev("records"))])
        f.sc.admit(acceptance)
        self.assertEqual(end(f), "4 adverse prospective acceptance")
        self.assertEqual(f.route(), f"COORDINATE:acceptance:{acceptance['id']}")

    def test_an_out_of_scope_tightening_ends_it(self) -> None:
        """I1 end 5: an R1 tightening of the write scope that the candidate's write set no longer fits."""

        from .test_routes import document_item

        f = Flow()
        f.submit("# Records\nThe solver adapts.\n")
        f.sc.absorb({"plans/work.md": document_item(write_scope='["design.md"]')})
        self.assertEqual(end(f), "5 out of scope")

    def test_a_retired_issue_key_ends_it(self) -> None:
        """I1 end 8: the producing envelope's issue key no longer in force, so no integrating request can
        authenticate (§8.3 step 3, §11.5 (3))."""

        from ssds.derivation.trust import TrustRoots

        f = Flow()
        envelope = json.dumps({"envelope": {"issue_key_id": "issue:k1", "issued_at_position": 1}}).encode()
        submit_files(f, {"records.md": "# Records\nkeyed\n"}, envelope=envelope)
        retired_from = f.sc.position
        f.sc.absorb({"design.md": "# Design\nlater\n"})

        def roots(entries):
            if len(entries) > retired_from:
                return TrustRoots(retired={"issue:k1": ("00" * 32, frozenset())}, retired_at={"issue:k1": retired_from})
            return TrustRoots(issue={"issue:k1": "00" * 32})

        with mock.patch("ssds.derivation.trust.trust_roots", roots):
            self.assertEqual(end(f), "8 unbindable")
        with mock.patch("ssds.derivation.trust.trust_roots", lambda entries: TrustRoots(issue={"issue:k1": "00"})):
            self.assertIsNone(end(f), "a key in force binds")
        with mock.patch("ssds.derivation.trust.trust_roots",
                        lambda entries: TrustRoots(compromised={"issue:k1": 0})):
            self.assertEqual(end(f), "8 unbindable", "a compromised key binds nothing")
        with mock.patch("ssds.derivation.trust.trust_roots", lambda entries: TrustRoots()):
            self.assertIsNone(end(f), "never retired: end 8 is a key that no longer verifies, not an unknown one")


class Waits(unittest.TestCase):
    """SD-165, R49: a state-dependent INCOMPLETE leaves X pending, shown waiting; a result-intrinsic one ends it."""

    def test_missing_runner_evidence_is_a_wait_on_its_frame_route(self) -> None:
        """R49, re-derived under R68 (gate-lift plan §4.7): the wait names the frame REALIZE that restores it."""

        f = EvidenceFlow()
        x, _ = f.submit_src("def step():\n    return 2\n")
        item = f.item()
        self.assertIsNotNone(item.pending, "R49: not discarded, no budget spent")
        self.assertEqual(f.route(), "pending-candidate")
        (review,) = reviews_of(f, x)
        w = f.w()
        readiness = w.readiness(review)
        self.assertEqual(readiness.state, WAITING)
        (realize,) = [o for o in w.obligations if o.kind == "REALIZE" and o.target.get("frame") == x]
        self.assertIn(f"frame evidence: REALIZE {realize.id[:19]}", readiness.waiting_on)
        self.assertFalse(any("bounded at L5" in why for why in readiness.waiting_on), "R49 ends")

    def test_a_result_intrinsic_incomplete_ends_it(self) -> None:
        """I1: ``slots_filled``'s INCOMPLETE is a fixed fact of the result, the iteration route at its admission."""

        f = Flow()
        x, _ = f.submit("# Records\nThe solver adapts.\n", slots={})
        self.assertTrue(end(f).startswith("4 "), end(f))  # with COMPLETE, outcome_consistent's DISCREPANCY too
        self.assertIsNone(f.item().pending)


class AstraChecks(unittest.TestCase):
    """The L4c-L4d check's blockers K1-K5 (Codex Astra, on 1f0e6370), each from the design's text."""

    def test_end_5_reads_the_item_at_each_position_and_latches(self) -> None:
        """K1, I1 end 5: the narrowing ends X where it is admitted; restoring the scope revives nothing."""

        from .test_routes import document_item

        f = Flow()
        f.submit("# Records\nThe solver adapts.\n")
        self.assertIsNone(end(f))
        narrowed_at = f.sc.position
        f.sc.absorb({"plans/work.md": document_item(write_scope="[]")})
        self.assertEqual(f.item().candidate_end[:2], ("5 out of scope", narrowed_at))
        f.sc.absorb({"plans/work.md": document_item()})  # the accepted item restored
        self.assertEqual(f.item().candidate_end[:2], ("5 out of scope", narrowed_at), "a latch (I1)")

    def test_a_revocation_by_adjudication_alone_latches(self) -> None:
        """K2, I1 end 3a (R45): a freeze on a subject a challenge's adjudication REVOKES ends X at that
        adjudication, though it moves no head and names no transformation; later relief revives nothing."""

        from ssds.ledger.read import transformation_id

        from ._scenario import Scenario, adjudication, attested, challenge
        from .test_lint import FILES, MANIFEST, item_block, plan_text

        f = Flow()
        scope = '["records.md", "extra.md", ".ssds/manifest.toml"]'
        plan = plan_text(item_block(kind="DOCUMENT", write_scope=scope, affected=scope, o1_verifier='"REVIEW"',
                                    secondary="[]", dependencies="{}"))
        f.sc = Scenario(MANIFEST, {**FILES, "extra.md": "extra\n", "plans/work.md": plan})
        f.accept_plan()
        widened = MANIFEST.replace('scope = [{ path = "records.md" }]',
                                   'scope = [{ path = "records.md" }, { path = "extra.md" }]')
        base = f.sc.head
        cand = f.sc.add_tree(tree(f.sc.files, widened))  # the candidate widens the records unit's region
        x = transformation_id(base, cand)
        result = record("TASK_RESULT", target={"task": "t", "base": base, "candidate": cand, "transformation": x},
                        outcome="COMPLETE", actor=agent("maker"), actor_class="AGENT", frame={"transformation": x},
                        fields={"slots": SLOTS})
        result["binding"] = dict(fresh(agent("maker"), "t"), obligation=f.item().obligation.id,
                                 item={"unit": "plan.work.item", "rev": f.sc.rev("plan.work.item")})
        f.sc.admit(with_id(result))
        self.assertIsNone(end(f), "clean and pending")
        c = challenge(f.sc.triple("records"))
        f.sc.admit(c)
        self.assertIsNone(end(f), "a live freeze waits")
        (review,) = reviews_of(f, x)
        readiness = f.w().readiness(review)
        self.assertEqual(readiness.state, WAITING)
        self.assertTrue(any(w.startswith("ADJUDICATE(c)") for w in readiness.waiting_on),
                        "shown waiting on the adjudication (SD-165), not on frame evidence")
        revoked_at = f.sc.position
        f.sc.admit(*attested(adjudication(c["id"], "UPHELD")))
        self.assertEqual(f.item().candidate_end[:2], ("3a no frame (REVOKED)", revoked_at))
        upheld = next(r for e in f.sc.entries for r in e["records"] if r["kind"] == "ADJUDICATION")
        counter = challenge({"record": upheld["id"]})
        f.sc.admit(counter)
        f.sc.admit(*attested(adjudication(counter["id"], "UPHELD")))
        f.sc.admit(*attested(adjudication(c["id"], "DISMISSED")))
        self.assertEqual(f.item().candidate_end[:2], ("3a no frame (REVOKED)", revoked_at), "a latch (I1 end 3a)")
        self.assertEqual(reviews_of(f, x), [], "R47")

    def test_an_r2_amendment_derives_no_review_of_the_old_candidate(self) -> None:
        """K3, I1 end 6, R47: the old obligation is no longer derived, so X has ended; no REVIEW(X) is derived
        unless a standing adverse answer keeps it."""

        from .test_routes import document_item

        f = Flow()
        x, cand = f.submit("# Records\nThe solver adapts.\n")
        self.assertEqual(len(reviews_of(f, x)), 1)
        f.sc.absorb({"plans/work.md": document_item(prose="Document the solver differently.\n")})  # R2
        self.assertEqual(reviews_of(f, x), [])

    def test_an_r2_amendment_keeps_a_refused_review(self) -> None:
        from .test_routes import document_item

        f = Flow()
        x, cand = f.submit("# Records\nWrong.\n")
        f.review(x, cand, "NO_PASS", findings=[{"obligation": "o1", "units": ["records"]}])
        f.sc.absorb({"plans/work.md": document_item(prose="Document the solver differently.\n")})
        self.assertEqual(len(reviews_of(f, x)), 1, "a finding is never retired (§10.4)")

    def test_a_compromise_after_the_envelope_is_issued_does_not_end_it(self) -> None:
        """K4, catalogue §25.2: envelopes signed from the declared position are untrusted, not earlier ones."""

        from ssds.derivation.trust import TrustRoots

        f = Flow()
        envelope = json.dumps({"envelope": {"issue_key_id": "issue:k1", "issued_at_position": 1}}).encode()
        submit_files(f, {"records.md": "# Records\nkeyed\n"}, envelope=envelope)
        with mock.patch("ssds.derivation.trust.trust_roots",
                        lambda entries: TrustRoots(issue={"issue:k1": "00"}, compromised={"issue:k1": 2})):
            self.assertIsNone(end(f), "issued at 1, compromised from 2: it still authenticates")
        with mock.patch("ssds.derivation.trust.trust_roots",
                        lambda entries: TrustRoots(issue={"issue:k1": "00"}, compromised={"issue:k1": 1})):
            self.assertEqual(end(f), "8 unbindable", "issued at the compromised position")

    def test_an_adverse_acceptance_of_an_unrelated_subject_does_not_end_it(self) -> None:
        """K5, I1 end 4: only "a subject its enactment condition needs"; the candidate changes records, not
        design."""

        f = Flow()
        x, cand = f.submit("# Records\nThe solver adapts.\n")
        view = f.sc.view(cand)
        acceptance = judgment("ACCEPTANCE", {"subject": "design", "scope_id": view.scope_id("design"),
                                             "rev": view.rev("design")}, "FAIL", actor=OWNER,
                              frame={"transformation": x}, basis=[content("design", view.rev("design"))])
        f.sc.admit(acceptance)
        self.assertIsNone(end(f))
        self.assertEqual(f.route(), "pending-candidate")


if __name__ == "__main__":
    unittest.main()
