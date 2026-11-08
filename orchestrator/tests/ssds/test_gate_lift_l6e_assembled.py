"""Gate-lift plan L6e, assembled (plan §4.8, R89; the integration design I10; catalogue §22.3, §31.4; Phase F plan
step 6's row, group 4).

- One real-Admission scenario (R89; plan §4.8 "L6e: ... one real-Admission scenario (hand-appended integration and
  fence, ``NOT_SETTLED``, then settlement and an admitted decision)"): a scratch ledger, never a real shadow ledger
  (F1: ``HUMAN_DECISION`` is outside ``_BOUNDARY_KINDS``; no ``entry_policy`` is passed), whose integrating
  admission ``n`` and fencing absorption ``k`` are appended by hand with ``ssds.ledger.append.append_entry`` (as
  ``test_phase_f_step7c``), ``F_k`` made in the scratch product repository as §22.3 specifies it. The decision is
  submitted, human-signed, through the real ``Admission``.
- The group 4 cases at fixture level (R89): 362af9f N6, 61cd09b N6 and 730490d N2's fence form, on hand-built
  ledgers through the real derivation and ``admission.engine.integration_frame``.
- The admitted, no-fence obligation dump unchanged against the pre-L6 source (89f1bee7, plan revision 79).

Expected values come from the texts cited, never from the code under test.
"""

from __future__ import annotations

import hashlib
import json
import unittest

from ssds.admission.engine import Admission
from ssds.derivation import Workflow
from ssds.derivation.obligations import obligation_id
from ssds.ledger.read import read_chain, transformation_id, with_id

from ._fixtures import commit, entry, git, record, sshsig, unmoved_integration
from .test_admission_requests import RequestFixture


# -- one real-Admission scenario --------------------------------------------------------------------------------


class RealAdmission(RequestFixture):
    """R89's real-Admission scenario. The fixture's genesis (``RequestFixture``: ``guide`` ``NATIVE``) and its issue
    key's ``KEY_LIFECYCLE`` come first; then, by hand, ``n`` admits ``B_n -> C_n`` and ``k`` fences it."""

    def setUp(self) -> None:
        from ssds.admission.genesis import host_key
        from ssds.ledger.append import append_entry, import_commits, write_checkpoint
        from ssds.ledger.qualification import FileWitness
        from ssds.ledger.schema import entry_violations

        super().setUp()
        ledger = self.home.ledger_repository("demo")
        key = host_key(self.home, "demo")
        witness = FileWitness(self.home.witness_root)
        self.base = Admission.expected_head(self.entries())  # B_n: the genesis baseline, the head nothing moved
        self.assertEqual(self.base, self.baseline)
        (self.product / "guide.md").write_text("# Guide\n\nchanged by n\n")
        self.candidate = commit(self.product, "C_n")  # C_n: an effect (C_n != B_n), R77
        tree_of_base = git(self.product, "rev-parse", f"{self.base}^{{tree}}")

        def append(body: dict, referenced: list[str]):
            head = self.entries()[-1]
            body = {**body, "position": head.position + 1, "prev": head.digest}
            self.assertEqual(entry_violations(body), [], "a hand-appended entry the ledger verifies")
            import_commits(ledger, self.product, referenced)
            appended = append_entry(ledger, body, key, head.commit, referenced=referenced)
            write_checkpoint(witness, appended.checkpoint)  # held by the LOCAL_TRUST witness quorum (§22.4)
            return appended

        # an unmoved integration of X = (B_n, C_n) submitted in the same entry, naming integrates = id(X) (I8; L7d:
        # an accepted admission with an effect and no integrates is corrupt)
        admission, records = unmoved_integration(self.base, self.candidate)
        # §22.1: an admission's obs is B; History registers it as an integration (its head moves, C_n != B_n)
        self.n = append(entry("demo", 0, None, key, kind="ADMISSION", admission=admission, obs=self.base,
                              records=records), [self.candidate]).position
        k = self.n + 1
        # §22.3: "A fence commit F_k for admission n, created by entry k, has tree(B_n), parent B_n and message
        # ssds fence <ledger_id> #<n> by #<k>"
        self.fence_commit = git(self.product, "commit-tree", tree_of_base, "-p", self.base, "-m",
                                f"ssds fence demo #{self.n} by #{k}")
        # I10: a fencing absorption has obs_k = B_n and fence section {base: B_n, fence_commit: F_k}
        self.k = append(entry("demo", 0, None, key, kind="ABSORPTION", obs=self.base,
                              absorption={"fence": {"base": self.base, "fence_commit": self.fence_commit}}),
                        [self.fence_commit]).position
        self.assertEqual(self.k, k)

    def workflow(self) -> Workflow:
        from ssds.derivation import derive

        return Workflow(derive(read_chain(self.home.ledger_repository("demo"), "demo"), self.trees))

    def attention(self) -> str:
        """R80: ``HUMAN_ATTENTION({"fence": <n's entry digest>})``, ``CRITICAL`` (§15.4): its identity from the text."""

        return obligation_id("HUMAN_ATTENTION", {"fence": self.entries()[self.n].digest}, {"materiality": "CRITICAL"})

    def decision_request(self, outcome: str = "ACCEPT") -> dict:
        """A human's signed request carrying one ``HUMAN_DECISION`` on the fence attention, bound to the held head
        (``base_commit`` is the expected head there: ``E_k = F_k``, I10)."""

        from ssds.admission.request import request_message

        rec = with_id({**record("HUMAN_DECISION", target={"obligation": self.attention()}, outcome=outcome),
                       "actor": self.human()})
        req = self.request([rec], base_position=len(self.entries()) - 1, base_commit=self.fence_commit)
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        return req

    def test_not_settled_then_settled_by_the_refusal_then_admitted(self) -> None:
        """§31.4: "Human decision while a fence is pending: rejected (NOT_SETTLED)"; §22.3: "a human decision on it
        is admissible only once n is settled", settled iff "some later admitted entry's obs is not B_n"; R78: the
        request's own entry does not count, the refusing entry then observes F_k and settles n, an identical replay
        returns its recorded refusal, and a fresh request bound to the later head is needed; R82: R30 widened for
        the fence attention, so the fresh decision is admitted."""

        w = self.workflow()
        attention = next((o for o in w.obligations if o.id == self.attention()), None)
        self.assertIsNotNone(attention, "raised when the first fencing absorption is admitted (I10, §15)")
        self.assertEqual((attention.kind, attention.holder), ("HUMAN_ATTENTION", "HUMAN"))
        self.assertEqual(w.readiness(attention).state, "WAITING", "decidable once it settles (I10)")

        admission = Admission(self.home, "demo", self.trees)  # no entry_policy: not the real shadow ledger (F1)
        first = self.decision_request()
        refused = admission.admit(first, self.fence_commit)  # the live ref shows F_k: the fence landed
        self.assertEqual(refused.decision, "REJECT")
        self.assertEqual(dict(refused.refused), {first["records"][0]["id"]: ("NOT_SETTLED",)})
        self.assertEqual(refused.admitted, ())
        self.assertEqual(refused.position, self.k + 1)
        self.assertEqual(self.entries()[-1].entry["obs"], self.fence_commit, "the refusing entry observes F_k")

        replay = admission.admit(first, self.fence_commit)
        self.assertEqual((replay.decision, replay.appended, replay.position), ("REJECT", False, refused.position),
                         "an identical replay returns its recorded refusal (R78)")

        w = self.workflow()
        attention = next(o for o in w.obligations if o.id == self.attention())
        self.assertEqual(w.readiness(attention).state, "READY", "settled: an observation away from B_n")
        fresh = self.decision_request("REJECT")
        admitted = admission.admit(fresh, self.fence_commit)
        self.assertEqual((admitted.decision, admitted.admitted), ("ACCEPT", (fresh["records"][0]["id"],)))
        self.assertNotIn(self.attention(), {o.id for o in self.workflow().obligations},
                         "the first decision that counts answers it (R81)")

    def test_the_real_shadow_ledger_refuses_it_before_validation(self) -> None:
        """F1 (GR13), unchanged by L6 (plan §4.8 "What L6 is not"): ``HUMAN_DECISION`` stays outside the real
        ledger's boundary kinds, so the composition root's entry policy refuses the request and appends nothing."""

        from ssds.admission.engine import shadow_boundary
        from ssds.admission.request import BoundaryRefused

        before = len(self.entries())
        real = Admission(self.home, "demo", self.trees, entry_policy=shadow_boundary)
        with self.assertRaises(BoundaryRefused):
            real.admit(self.decision_request(), self.fence_commit)
        self.assertEqual(len(self.entries()), before)


# -- group 4 at fixture level (R89; Phase F plan step 6's row) ---------------------------------------------------


class Reapplication(unittest.TestCase):
    """362af9f N6: "re-application of a fenced or OVERTAKEN integration" (Phase F step 6's row)."""

    def test_a_fence_accept_is_a_new_task_and_enactment_and_the_old_one_cannot_integrate_again(self) -> None:
        """I10's table: ``ACCEPT`` re-applies ``n``, "the item is re-dispatched as a new task and enactment, an
        ordinary revalidated admission onto the fence (§22.2, §22.3, R12)"; "``OBLIGATION_REENACTED`` refusing the old
        enactment's second integration (SD-26)"; R85; R89: "Re-application is shown up to its pending candidate and
        ``integration_frame``, since integrations stay gated"."""

        from ssds.admission.engine import integration_frame
        from ssds.derivation.frames import Frame

        from .test_gate_lift_l6d import Fenced

        t = Fenced()
        old = transformation_id(t.base, t.candidate)
        t.settle()
        t.decide_fence("ACCEPT")
        self.assertEqual(t.route(), "re-dispatch", "re-dispatched: a new task")
        support = t.f.sc.derive(ancestry=t.ancestry)
        self.assertEqual(integration_frame(t.candidate, support), "OBLIGATION_REENACTED",
                         "one enactment, one integration (SD-26)")

        new, cand = t.f.submit("# Records\nThe solver adapts, re-applied onto the fence.\n")
        self.assertEqual(t.route(), "pending-candidate")
        support = t.f.sc.derive(ancestry=t.ancestry)
        s = support.s
        self.assertEqual(s.h.chain.entries[-1].entry["records"][0]["target"]["base"], t.fence_commit,
                         "onto the fence (§22.3)")
        self.assertNotEqual(s.enactment(new), s.enactment(old), "a new enactment (§5.2, R12)")
        frame = integration_frame(cand, support)
        self.assertIsInstance(frame, Frame, "the new enactment has its frame; its integration stays gated (L7)")
        self.assertEqual(frame.enactment, s.enactment(new))
        self.assertEqual(integration_frame(t.candidate, support), "OBLIGATION_REENACTED")


class KeptFenceRegating(unittest.TestCase):
    """61cd09b N6: "a kept fence and the D1/D2 re-gating" (Phase F step 6's row). Catalogue §22.3: "the fence
    restores tree(B_n), so every NATIVE D1/D2 subject n changed starts a new run at its earlier revision and needs a
    new revising review, acceptance and gate even if the fence is kept"; 61cd09b N2: it "reverts in a new run
    identified by the fencing absorption (§10.2)"."""

    def test_a_kept_fence_needs_a_new_review_acceptance_and_gate(self) -> None:
        from ssds.derivation import F, T

        from ._scenario import Scenario
        from .test_gate_lift_l6d import human
        from .test_runs import MANIFEST, POLICY, RUN_FILES, accept, author, gate
        from ssds.derivation.reports import Reports

        sc = Scenario(MANIFEST, RUN_FILES, policy=POLICY)
        r1 = author(sc, "v1\n", "task-1")
        earlier = sc.rev("numerics")
        sc.admit(accept(sc, r1["id"]), gate(sc, r1["id"], "human:SHA256:alice"))
        self.assertEqual(sc.derive().valid("numerics"), T, "accepted and gated in its run")
        author(sc, "v2\n", "task-2")  # n: a NATIVE D2 subject changed
        n = sc.position - 1
        sc.fence(n)
        k = sc.position - 1
        sc.refused()  # settles n (an observation of F_k)
        sc.admit(human(Reports(Workflow(sc.derive())).fence_attention(n).id, "REJECT"))  # the fence is kept

        d = sc.derive()
        w = Workflow(d)
        self.assertEqual(d.s.cur("numerics"), earlier, "tree(B_n): the earlier revision")
        run = ["numerics", f"entry:{d.s.h.chain.entries[k].digest}"]
        triple = sc.triple("numerics")
        (acceptance,) = [o for o in w.of_kind("ACCEPT") if o.target["subject"] == "numerics"]
        self.assertEqual((acceptance.target, acceptance.params), (triple, {"run": run}),
                         "a new run identified by the fencing absorption")
        self.assertIsNone(w.answer(acceptance), "the earlier run's acceptance answers nothing in the new run")
        (gating,) = [o for o in w.of_kind("GATE") if o.target["subject"]["subject"] == "numerics"]
        self.assertEqual((gating.target["gate"], gating.params), ("d2-gate", {"run": run}))
        (review,) = [o for o in w.of_kind("REVIEW_REVISION") if o.target["subject"] == "numerics"]
        self.assertEqual((review.target, review.params), ({"subject": "numerics", "rev": earlier}, {"run": run}),
                         "a new revising review of the earlier revision")
        self.assertEqual(d.valid("numerics"), F)


class LatePublicationAfterAFence(unittest.TestCase):
    """730490d N2's fence form (Phase F step 6's row; ``test_phase_f_step6d`` holds the records-only form). Catalogue
    §22.3's ABA policy: "After a fence, a foreign writer returning the ref to exactly B_n while a stale publisher
    resumes is outside SSDS's control: detected as LATE_PUBLICATION, never prevented"; §31.4: "Foreign return to
    exactly B_n after a fence, then a stale publisher resumes: LATE_PUBLICATION, CRITICAL"; 730490D N2: detection
    and CRITICAL attention, also after a human kept the fence."""

    def test_a_foreign_return_to_the_base_then_the_stale_publisher_is_late(self) -> None:
        from ssds.derivation import consequences
        from ssds.derivation.publication import Publication

        from ._fixtures import chain_of
        from .test_gate_lift_l6d import Fenced

        for kept in (False, True):
            with self.subTest(kept=kept):
                t = Fenced()
                t.settle()  # the fence landed and was observed
                if kept:
                    t.decide_fence("REJECT")
                t.f.sc.observe(t.base)  # a foreign writer returns the ref to exactly B_n
                t.go_late()  # the stale publisher's B_n -> C_n, observed
                w = t.w()
                self.assertEqual(Publication(w.s.h, w.s.n).late, (t.n,), "late(n), §22.2")
                findings = consequences(chain_of("demo", t.f.sc.entries, t.f.sc.objects), t.f.sc.trees.__getitem__,
                                        ancestry=t.ancestry).findings
                self.assertTrue(any(f.code == "LATE_PUBLICATION" and f.integrity for f in findings))
                late = t.reports().late_attention(t.n)
                found = next((o for o in w.obligations if o.id == late.id), None)
                self.assertIsNotNone(found, "its CRITICAL attention (§15.4, §22.2)")
                self.assertEqual((found.kind, found.holder, found.params), ("HUMAN_ATTENTION", "HUMAN",
                                                                              {"materiality": "CRITICAL"}))
                self.assertFalse([o for o in w.obligations if o.kind == "HUMAN_ATTENTION" and "fence" in o.target],
                                 "one event, one decision (I10)")


# -- the admitted obligation dump unchanged against pre-L6 source (plan §4.8 "L6e": "the no-pending admitted
# obligation dump unchanged") ----------------------------------------------------------------------------------------


def no_fence_states():
    """Admitted states of existing fixtures with no pending candidate and no fence: ``test_routes.Flow`` discharged and
    then drifted, its spent budget, ``test_runs``' accepted-and-gated run and its revert, and ``test_obligations``'
    joint-invariant change. Each yields ``(name, Workflow)``."""

    from ._scenario import Scenario, agent
    from .test_obligations import HUMANS, TWO
    from .test_routes import Flow
    from .test_runs import MANIFEST, POLICY, RUN_FILES, accept, author, gate

    f = Flow()
    x, cand = f.submit("# Records\nThe solver adapts.\n")
    f.review(x, cand, "PASS")
    f.integrate(x, cand)
    yield "flow-discharged", f.w()
    f.sc.absorb({"records.md": "# Records\nSomeone else edited this.\n"})
    yield "flow-drift", f.w()
    g = Flow(budget=1)
    g.iterate_adverse()
    yield "flow-budget-spent", g.w()
    sc = Scenario(MANIFEST, RUN_FILES, policy=POLICY)
    r1 = author(sc, "v1\n", "task-1")
    sc.admit(accept(sc, r1["id"]), gate(sc, r1["id"], "human:SHA256:alice"))
    yield "runs-accepted", Workflow(sc.derive())
    author(sc, "v2\n", "task-2")
    author(sc, "v1\n", "task-3")
    yield "runs-reverted", Workflow(sc.derive())
    sc = Scenario(TWO, {"arch.md": "a\n", "impl.md": "i\n", "spec.toml": "s\n"}, policy=HUMANS)
    sc.integrate({"impl.md": "i2\n"}, agent("maker"), "t-n")
    yield "joint-invariant", Workflow(sc.derive())


def dump() -> str:
    """Each state's obligations as (kind, target, params, holder, plan), canonical JSON."""

    out = {}
    for name, w in no_fence_states():
        out[name] = [[o.kind, o.target, o.params, o.holder, o.plan] for o in w.obligations]
    return json.dumps(out, sort_keys=True, indent=1) + "\n"


class AdmittedIdentity(unittest.TestCase):
    def test_the_no_fence_admitted_obligation_dump_is_unchanged(self) -> None:
        """Plan §4.8, L6e's tests: "the no-pending admitted obligation dump unchanged" (as L5g's ``AdmittedIdentity``
        for R57). The digest was generated independently by the same ``dump()`` run with 89f1bee7's archived
        ``orchestrator/src`` (L5 built, before L6), and matched the working source byte for byte."""

        for name, w in no_fence_states():
            self.assertFalse(any(i.pending for i in w.items.all), name)
            self.assertFalse(w.s.fences, name)
        self.assertEqual(hashlib.sha256(dump().encode()).hexdigest(), DUMP_DIGEST)


DUMP_DIGEST = "94fb77c3c0393588321e918d973c05f3b6ccc53676eac0d68c21ef894cbcd94c"


if __name__ == "__main__":
    unittest.main()
