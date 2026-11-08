"""Gate-lift plan §4.9, L7d: the integrating request (R96, R98, R99, R105, R107's entry, R95's retention; the
integration design I5, I6 and I8; catalogue §8.3 steps 1-9, §11.5 (3), §21.2, §22.1-§22.3).

The scenarios run the real ``Admission`` over a scratch ledger and a scratch product repository below TMPDIR: L3c's
``PlanLedger`` (an accepted plan, an item obligation, its task's result and an independent review, each admitted by
Admission itself), composed with a real ``Publisher`` over the scratch repository's integration ref, the ledger
repository's graph and the product's parent reader, as an explicit scratch composition does (R109). ``gated`` is held
off only by a test seam (``mock.patch`` of ``ssds.admission.engine.gated``), since lifting it is L7e's. R105's case and
step 8's condition run at their derivation owners on scenario ledgers (L4e's re-attestation fixture, L5e's step-8
fixture). No real ledger, SSDS home or governed product repository is touched (F1). Expected values come from the
texts each test cites, never from the code under test.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path
from unittest import mock

from ssds.admission.engine import Admission, AdmissionHalted, integration_codes, integration_frame
from ssds.admission.publish import Publisher
from ssds.admission.request import PublicationWaiting
from ssds.content import ancestry as graph_of
from ssds.content import read_tree
from ssds.content.git import commit_parents
from ssds.derivation import Workflow, derive, frame_state, icommit_spec, transformation_of
from ssds.derivation.frames import frame_of
from ssds.derivation.publication import OVERTAKEN, Publication
from ssds.dispatcher.requests import integration_request
from ssds.ledger.read import ledger_ref, read_chain, transformation_id

from ._fixtures import commit, git, init_repo, record
from ._scenario import content
from .test_gate_lift_l3c import BLOCK, REF, PlanLedger
from .test_lint import item_block

INTEGRATION_REF = "refs/heads/integration"
NO_GATE = mock.patch("ssds.admission.engine.gated", return_value=False)  # L7e lifts it; held off here only
#: an item whose work owes a gate (§10.4: "every gate of the item"; reading E30)
GATES = item_block(kind="DOCUMENT", write_scope='["records.md"]', affected='["records.md"]', o1_verifier='"REVIEW"',
                   secondary="[]", dependencies="{}", extra_item='gates = ["records-gate"]')
#: an item writing ``src``, which ``tests.conv`` EVIDENCES (test_lint's manifest), under a policy requiring D4 evidence
EVIDENCE = item_block(kind="DOCUMENT", write_scope='["src/"]', affected='["src/"]', o1_verifier='"REVIEW"',
                      secondary="[]", dependencies="{}")


class Integrating(PlanLedger):
    """``PlanLedger`` with the item's candidate submitted, and a composition with a publisher (``composed``)."""

    FILES_X: dict | None = None

    def setUp(self) -> None:
        super().setUp()
        self.accept_plan()
        self.o = self.item_obligation()
        self.task = self.issue_for(self.o)
        self.result, self.x = self.submission(self.task, self.FILES_X)
        decision = self.admit(self.signed(self.task, [self.result]))
        self.assertEqual(decision.decision, "ACCEPT", decision)
        self.cand = self.result["target"]["candidate"]
        self.governed = init_repo(self.root / "governed")
        self.ledger = self.home.ledger_repository("demo")
        self.graph = graph_of(self.ledger)
        self.now = 0.0
        self.notes = 0

    # -- the review (§11.5 (3): "current review judgments"; §5.10 (b): its judged content) ---------------------------

    def review(self, outcome: str = "PASS"):
        (review_o,) = [o for o in self.w().obligations if o.kind == "REVIEW"
                       and o.target.get("transformation") == self.x]
        reviewer = self.issue_for(review_o)
        s = self.derive().s
        frame = frame_of(s, transformation_of(s, self.x))
        basis = [content("plan.work.item", s.view.rev("plan.work.item"))] + \
            [content(u, frame.candidate_rev(u)) for u in sorted(frame.changed)]
        verdict = self.bind(record("REVIEW", target={"transformation": self.x}, outcome=outcome,
                                   frame={"transformation": self.x}, basis=basis), reviewer)
        own = self.bind(record("TASK_RESULT", target={"task": reviewer.envelope["task_id"]}, outcome="COMPLETE",
                               fields={"slots": {"claims": [{"claim": REF}], "findings": {"none": "NONE_FOUND"}}}),
                        reviewer)
        decision = self.admit(self.signed(reviewer, [verdict, own]))
        self.assertEqual(decision.decision, "ACCEPT", decision)
        return review_o

    def human_request(self) -> dict:
        """A human's signed records-only request carrying one report, at the head."""

        from ssds.admission.request import request_message

        from ._fixtures import sshsig
        from .test_admission_requests import finding

        self.notes += 1
        rec = record("FINDING", target={"units": ["records"]}, outcome=None, actor=self.human(),
                     fields=finding(note=f"l7d {self.notes}")["fields"])
        req = self.request([rec], base_position=len(self.entries()) - 1)
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        return req

    # -- the scratch product repository and its integration ref ------------------------------------------------------

    def move_head(self, path: str = "notes.md", text: str = "# Notes\nmoved by someone else\n") -> str:
        """A foreign push at the head, absorbed (catalogue §8.6): the head moves."""

        git(self.product, "checkout", "-q", "--detach", self.head())
        (self.product / path).write_text(text)
        moved = commit(self.product, "a foreign change")
        git(self.product, "checkout", "-q", "-")
        self.admission.absorb(list(self.entries()), moved)
        self.assertEqual(self.head(), moved)
        return moved

    def foreign(self, parent: str) -> str:
        git(self.product, "checkout", "-q", "--detach", parent)
        (self.product / "foreign.md").write_text("# Foreign\n")
        pushed = commit(self.product, "a foreign push")
        git(self.product, "checkout", "-q", "-")
        return pushed

    def set_ref(self, commit_id: str | None = None) -> None:
        git(self.product, "update-ref", INTEGRATION_REF, commit_id or self.head())

    def ref(self) -> str:
        return git(self.product, "rev-parse", INTEGRATION_REF)

    def publisher(self) -> Publisher:
        return Publisher(self.product, INTEGRATION_REF, governed_product=self.governed, clock=lambda: self.now)

    def composed(self, publisher: Publisher | None = None, set_ref: bool = True) -> Admission:
        """The explicit scratch composition (R109): this ledger, its graph, the product's parent reader and a
        publisher over the scratch repository, its integration ref at the head."""

        if set_ref:
            self.set_ref()
        return Admission(self.home, "demo", self.trees, ancestry=self.graph, parents=commit_parents(self.product),
                         publisher=publisher if publisher is not None else self.publisher())

    def integrating(self, issued=None, **overrides) -> dict:
        issued = issued or self.task
        req = integration_request(issued, self.cand, len(self.entries()) - 1, self.head())
        req.update(overrides)
        req["binding"] = issued.binding(req)
        return req

    def integrate(self, admission: Admission | None = None, **overrides):
        admission = admission if admission is not None else self.composed()
        with NO_GATE:
            return admission.admit(self.integrating(**overrides))

    def state(self, trees=None, graph=None, parents=None):
        return derive(read_chain(self.ledger, "demo"), trees or self.trees, ancestry=graph or self.graph,
                      parents=parents if parents is not None else commit_parents(self.product)).s

    def last(self):
        return self.entries()[-1]

    def reachable_in_ledger(self, commit_id: str) -> bool:
        """``commit_id`` is reachable from the ledger's ref (§21.2: the entry commit lists it among its parents)."""

        return commit_id in git(self.ledger, "rev-list", ledger_ref("demo")).split()


class TrialSpy:
    """Records each trial Admission builds (``Admission.trial``) with its frame: R96's "the claims trial and
    ``extension.trial`` take ``Y``"."""

    def __init__(self) -> None:
        self.calls: list[tuple] = []
        self.real = Admission.trial

    def __call__(self, admission, chain, entry, objects=None, frame=None):
        out = self.real(admission, chain, entry, objects, frame)
        self.calls.append((frame, out))
        return out


# -- R96, R107: Y for each of I5's branches, D_n[Y], and the entry ----------------------------------------------------


class Branches(Integrating):
    """I5's three branches through the real Admission: ``Y`` (R96) and I8's entry fields (R107), with ``C_n``
    retained (R95) and the post-admission compare-and-swap of the request's own effect (R101, L7c's ``_published``)."""

    def test_unmoved(self) -> None:
        """I5: "unmoved (icommit(X, H) = C, so H = B): Y = X, with C_n = C"; I8's entry; R95: "C_n in every branch
        with an effect, the unmoved C included"; R101: ``B_n -> C_n`` lands straight after the entry."""

        self.review()
        b = self.head()
        decision = self.integrate()
        self.assertEqual((decision.decision, decision.reasons), ("ACCEPT", ()), decision)
        body = self.last().entry
        section = body["admission"]
        self.assertEqual((section["base_commit"], section["admitted_commit"], section["integrates"], body["obs"]),
                         (b, self.cand, self.x, b), "base_commit = obs = B_n, admitted_commit = C, integrates = id(X)")
        self.assertEqual(section["adopted_deltas"], [], "frame.entry_deltas(): the candidate declares no change")
        self.assertIn(self.cand, self.last().parents, "§21.2: the entry commit lists C_n among its parents")
        self.assertEqual(self.ref(), self.cand, "the publisher's compare-and-swap B_n -> C_n landed")
        s = self.state()
        self.assertEqual(s.integrated, {self.task.envelope["task_id"]: self.last().position})
        self.assertEqual(s.h.corrupt, ())

    def test_merge(self) -> None:
        """I5: "merge (otherwise): Y = X'_H = (H, C', A)"; R96: built by Admission itself, rebased from X; R107:
        ``integrates = id(Y)``; R95: ``C_n`` materialized behind ``refs/ssds/integration/<hex id(Y)>`` before
        validation and retained; R97: derivation reads ``X'`` back and maps ``X``'s enactment."""

        self.review()
        b = self.move_head()
        x = transformation_of(self.derive().s, self.x)
        spec = icommit_spec(x, b, self.trees, ".ssds/manifest.toml", "demo")
        self.assertEqual(spec.branch, "merge")
        y = transformation_id(b, spec.commit)
        decision = self.integrate()
        self.assertEqual((decision.decision, decision.reasons), ("ACCEPT", ()), decision)
        body = self.last().entry
        section = body["admission"]
        self.assertEqual((section["base_commit"], section["admitted_commit"], section["integrates"], body["obs"]),
                         (b, spec.commit, y, b), "integrates = id(X'_{B_n}), never id(X)")
        self.assertNotEqual(y, self.x)
        isolated = git(self.product, "rev-parse", "refs/ssds/integration/" + y.removeprefix("sha256:"))
        self.assertEqual(isolated, spec.commit, "R95's isolated ref, I5's name")
        self.assertIn(spec.commit, self.last().parents)
        self.assertEqual(self.ref(), spec.commit, "B_n -> C_n landed")
        s = self.state()
        self.assertEqual(s.h.rebased(y, s.n), self.x, "X' read back with rebases = id(X) (R97)")
        self.assertEqual(s.integrated, {self.task.envelope["task_id"]: self.last().position})
        self.assertEqual(s.h.corrupt, ())

    def test_y_and_its_frame_at_b_n(self) -> None:
        """R96: "Steps 1-8 then run on Y in D_n[Y] ... integration_frame, the claims trial and extension.trial take
        Y"; R107: "the committed entry equals the trial entry"."""

        self.review()
        b = self.move_head()
        support = self.derive()
        frame = integration_frame(self.cand, support, b)
        y = frame.x
        spec = icommit_spec(transformation_of(support.s, self.x), b, self.trees, ".ssds/manifest.toml", "demo")
        self.assertEqual((y.id, y.base, y.candidate, y.adopts, y.rebases),
                         (transformation_id(b, spec.commit), b, spec.commit, (), self.x), "Y = X'_{B_n}")
        framed = frame_state(support.s.h, support.s.n, y.id, support.s, transformation=y)
        self.assertEqual(dict(framed.view.tree.items()), dict(spec.tree.items()), "D_n[Y]'s tree is tree(C_n)")
        self.assertEqual(integration_codes(self.cand, support, self.integrating()["binding"], b), set())
        spy = TrialSpy()
        with mock.patch.object(Admission, "trial", lambda adm, *a, **k: spy(adm, *a, **k)):
            decision = self.integrate()
        self.assertEqual(decision.decision, "ACCEPT", decision)
        (claims_trial,) = [(f, out) for f, out in spy.calls if f is not None]
        self.assertEqual(claims_trial[0].x, y, "the claims trial runs in D_n[Y]")
        tried = claims_trial[1].s.h.chain.entries[-1].entry["admission"]
        committed = self.last().entry["admission"]
        keys = ("base_commit", "admitted_commit", "integrates", "adopted_deltas", "decision")
        self.assertEqual({k: tried[k] for k in keys}, {k: committed[k] for k in keys})

    def test_the_committed_entrys_derivation_equals_the_trials(self) -> None:
        """Phase F 6c (R107): the trial is the entry step 9 appends; its derived head and integration agree."""

        self.review()
        spy = TrialSpy()
        with mock.patch.object(Admission, "trial", lambda adm, *a, **k: spy(adm, *a, **k)):
            self.integrate()
        (tried,) = [out for f, out in spy.calls if f is not None]
        s = self.state()
        self.assertEqual((tried.s.h.head(tried.s.n), tried.s.integrated), (s.h.head(s.n), s.integrated))


class TrialAtTheReconciledHead(unittest.TestCase):
    """R96: "At the reconciled head B_n, Admission computes icommit_spec(X, B_n)"; I6 (1): ``B_n`` is the head step 9
    accepted, ``E`` or an accepted equivalent publication (§22.2), so the trial reads ``B_n`` from its entry's
    ``base_commit``, not from the head the prefix folds to. On L7b's merge fixture, an entry based on a commit ``Q``
    with the head's tree."""

    def test_the_trial_integrates_at_the_entrys_base(self) -> None:
        from ssds.derivation import Frame, trial

        from ._fixtures import admission_body, chain_of, commit_id
        from .test_gate_lift_l7b import MergeBranch

        m = MergeBranch()
        q = commit_id("an equivalent publication of the head")
        m.sc.trees[q] = m.sc.trees[m.head]
        s = m.sc.derive().s
        frame = Frame(s.h, s.n, m.t, s.enactment(m.x))
        entry = admission_body(m.sc.position, q, q)
        tried = trial(chain_of("demo", m.sc.entries, m.sc.objects), m.sc.trees.__getitem__, entry, None, frame).s
        at_q = icommit_spec(m.t, q, m.sc.trees.__getitem__, ".ssds/manifest.toml", "demo")
        section = tried.h.chain.entries[-1].entry["admission"]
        self.assertEqual((section["base_commit"], section["admitted_commit"], section["integrates"]),
                         (q, at_q.commit, transformation_id(q, at_q.commit)))
        self.assertNotEqual(at_q.commit, m.spec.commit, "icommit(X, Q) is not icommit(X, E)")


class EmptyBranch(Integrating):
    """I5: "empty (icommit(X, H) = H): the integration is of Y = X itself, with C_n = B_n" (§10.4: an empty drift
    candidate "is reviewed and integrated as an empty transformation (C_n = B_n)")."""

    def candidate(self, files):
        """A candidate with the base's tree (``tree(C) = tree(B)``, ``C ≠ B``)."""

        head = self.head()
        return git(self.product, "commit-tree", f"{head}^{{tree}}", "-p", head, "-m", "an empty drift candidate")

    def review(self, outcome: str = "PASS"):
        """An empty write set leaves only content of unknown authorship to judge (the plan item), so the independent
        review is a human's with its non-authorship attestation (§5.10 (f))."""

        s = self.derive().s
        verdict = record("REVIEW", target={"transformation": self.x}, outcome=outcome, actor=self.human(),
                         frame={"transformation": self.x},
                         basis=[content("plan.work.item", s.view.rev("plan.work.item"))])
        attested = record("NON_AUTHORSHIP_ATTESTATION", target={"record": verdict["id"]}, outcome="NOT_AUTHOR",
                          actor=self.human())
        self.assertEqual(self.by_human(verdict, attested, attest=False).decision, "ACCEPT")

    def test_empty(self) -> None:
        self.review()
        b = self.head()
        decision = self.integrate()
        self.assertEqual((decision.decision, decision.reasons), ("ACCEPT", ()), decision)
        section = self.last().entry["admission"]
        self.assertEqual((section["base_commit"], section["admitted_commit"], section["integrates"]), (b, b, self.x),
                         "C_n = B_n and integrates = id(X): no publication effect (§22.2)")
        self.assertEqual(self.ref(), b, "nothing to publish")
        self.assertNotIn(self.cand, self.last().parents, "an empty integration names no C_n")
        s = self.state()
        self.assertIn(self.task.envelope["task_id"], s.integrated, "an empty integration is still an integration")
        self.assertEqual(s.h.corrupt, ())


# -- L7b's routed findings (1) and (2), decided with R107's entry ---------------------------------------------------


class RoutedFindings(unittest.TestCase):
    """R107 and I8: "integrates = id(Y): id(X) in the empty and unmoved branches ...; id(X') in the merge branch";
    R97/R116: an accepted admission R97 cannot match is corrupt. On L7b's hand-appended merge-branch fixture."""

    def test_finding_1_an_entry_naming_x_on_the_merge_branch_is_corrupt(self) -> None:
        from .test_gate_lift_l7b import MergeBranch, history

        m = MergeBranch()
        n = m.append(integrates=m.x)  # at icommit(X, B')'s own C': id(X) where I8 names id(X')
        self.assertEqual(history(m.sc).corrupt, (n,))
        m = MergeBranch()
        n = m.append()  # id(X') at its own B' and C': read back
        self.assertEqual(history(m.sc).corrupt, ())

    def test_finding_1_a_declared_x_prime_at_another_base_is_corrupt(self) -> None:
        """A declared ``X' = (B', C', A)`` named by an entry whose ``base_commit`` is another head, even where its
        ``admitted_commit`` is ``icommit(X, base_commit)``: ``id(Y)`` hashes ``(B_n, C_n, A)`` (I5)."""

        from ._fixtures import admission_body
        from ._scenario import agent, judgment
        from .test_gate_lift_l7b import MergeBranch, history

        m = MergeBranch()
        frame = {"transformation": m.y, "base": m.head, "candidate": m.spec.commit, "adopts": [], "rebases": m.x}
        m.sc.admit(judgment("REVIEW", {"transformation": m.y}, "PASS", actor=agent("checker"), actor_class="AGENT",
                            frame=frame))
        later = m.sc.absorb({"numerics.md": "# Numerics\nmoved again\n"})
        spec = icommit_spec(m.t, later, m.sc.trees.__getitem__, ".ssds/manifest.toml", "demo")
        m.sc.trees[spec.commit] = spec.tree
        m.sc.entries.append(admission_body(m.sc.position, later, spec.commit, integrates=m.y))
        n = m.sc.position - 1
        self.assertEqual(history(m.sc).corrupt, (n,))

    def test_finding_2_an_effect_naming_no_transformation_is_corrupt(self) -> None:
        """An accepted admission with an effect (``C_n ≠ B_n``) and no ``integrates``: no submission's spec yields it
        (R97: "a forged entry"), so it is corrupt and the view halts from it (R116)."""

        from ._fixtures import admission_body, commit_id
        from .test_gate_lift_l7b import MergeBranch, halted_from, history

        m = MergeBranch()
        effect = commit_id("an effect naming nothing")
        m.sc.trees[effect] = m.spec.tree
        m.sc.entries.append(admission_body(m.sc.position, m.head, effect))
        n = m.sc.position - 1
        self.assertEqual(history(m.sc).corrupt, (n,))
        halted_from(self, m.sc, n)
        m = MergeBranch()
        m.sc.entries.append(admission_body(m.sc.position, m.head, m.head))  # records-only: no integration at all
        self.assertEqual(history(m.sc).corrupt, ())


# -- R98: step 7's pending check -------------------------------------------------------------------------------------


class PendingCheck(Integrating):
    def test_an_ended_x_is_refused_predicate_unmet(self) -> None:
        """R98: "X must be the claimed obligation's pending candidate (Items.pending). Otherwise the request is
        refused OBLIGATION_PREDICATE_UNMET, a non-merit refusal": nothing waits on an ended X (N14), so the REJECT
        names no transformation (F35). Here X ends by I1's end 3 (an own-unit move: the head made X's change
        itself), which leaves a clean merge."""

        self.review()
        changed = read_tree(self.product, self.cand)["records.md"].data.decode()
        self.move_head("records.md", changed)
        item = self.w().items.of(self.o.id)
        self.assertIsNone(item.pending)
        self.assertEqual(item.candidate_end[0], "3 own-unit move")
        decision = self.integrate()
        self.assertEqual(decision.decision, "REJECT")
        self.assertIn("OBLIGATION_PREDICATE_UNMET", decision.reasons)
        self.assertIsNone(self.last().entry["admission"]["integrates"], "non-merit: X is not named (F35)")
        self.assertEqual(self.state().integrated, {}, "nothing integrates")

    def test_a_request_claiming_nothing_or_another_obligation(self) -> None:
        """R98 with R108's cases: a candidate request whose claims are empty, or name an obligation X is not pending
        for, is refused at step 7, non-merit."""

        review_o = self.review()
        for claims in ([], [review_o.id]):
            with self.subTest(claims=claims):
                decision = self.integrate(claims=claims)
                self.assertEqual(decision.decision, "REJECT")
                self.assertIn("OBLIGATION_PREDICATE_UNMET", decision.reasons)
                self.assertIsNone(self.last().entry["admission"]["integrates"])

    def test_a_merit_refusal_still_names_x(self) -> None:
        """R107: "integrates' two meanings stay distinct by decision: on a merit REJECT it names the refused X (F35);
        on ACCEPT it names Y". At a moved head (Y = X'), a demonstrated fall at step 8 (``REGRESSION``, the merit
        code no I1 end precedes) names ``id(X)``. Step 8's verdict is seamed here; its own fixture is L5e's."""

        self.review()
        self.move_head()
        with mock.patch("ssds.admission.engine.step8_codes", return_value={"REGRESSION"}):
            decision = self.integrate()
        self.assertEqual((decision.decision, decision.reasons), ("REJECT", ("REGRESSION",)))
        self.assertEqual(self.last().entry["admission"]["integrates"], self.x, "the refused X, never Y")


# -- R105: step 3's write scope after a covered loosening ------------------------------------------------------------


class StepThree(unittest.TestCase):
    """R105: "Step 3 checks Y's write set against the contract X's current result is bound to, resolved as I3/R40
    resolve it. So I1's end 5 and step 3 agree after a covered loosening." On L4e's re-attestation scenario: a budget
    loosening (SD-52: a tightenable field, the obligation kept), covered by a new plan acceptance, ``x2``
    re-attesting ``X`` under it, and the head moved by the plan change, so ``Y = X'``; ``C'`` is never written there,
    so ``D_n[Y]`` reads the spec's tree (R96)."""

    def test_step_three_after_a_covered_loosening(self) -> None:
        from .test_gate_lift_l4e import Reattesting

        f = Reattesting(budget=3)
        x, cand, result = f.submit_x()
        f.tighten(budget=5)
        f.accept_plan()
        (o,) = f.revalidations()
        x2 = f.reattest(result, o)
        f.review(x, cand, "PASS")
        support = f.sc.derive()
        w = Workflow(support)
        self.assertEqual(w.current_result(x), x2["id"])
        contract = w.conformance(x2["id"]).contract[0]
        self.assertEqual(contract.budget, 5, "x2's contract: the covered, loosened revision (I3)")
        item = f.item()
        self.assertIsNone(item.candidate_end, "end 5 does not hold: X is within its current item's write scope")
        self.assertIsNotNone(item.pending)
        head = support.s.h.head(support.s.n)
        frame = integration_frame(cand, support, head)
        self.assertEqual(frame.x.rebases, x, "the plan change moved the head: Y = X'_{B_n}")
        codes = integration_codes(cand, support, {"envelope": {"task_id": support.s.enactment(x)}}, head)
        self.assertNotIn("AUTH_WRITE_SCOPE", codes, "step 3 agrees with end 5")


# -- R95, R107: retention, OVERTAKEN, and replay from the ledger repository -----------------------------------------


class Retention(Integrating):
    def test_an_unmoved_integrations_c_is_imported_and_overtaken_reads_overtaken(self) -> None:
        """R95: "without it, an overtaken or fenced unmoved integration reads UNKNOWN, not OVERTAKEN (check B1's
        probe)"; §22.2: ``pub(n)`` is read from the first later entry carrying ``obs``."""

        self.review()
        b = self.head()
        admission = self.composed()
        self.assertEqual(self.integrate(admission).decision, "ACCEPT")
        n = self.last().position
        self.assertTrue(self.reachable_in_ledger(self.cand), "C retained by the integration entry")
        self.set_ref(self.foreign(b))  # a foreign force-push overtakes C_n
        later = admission.admit(self.human_request())
        self.assertEqual(later.decision, "ACCEPT")
        self.assertEqual(Publication(self.state().h).classes[n], OVERTAKEN)

    def test_a_fenced_unmoved_integration_reads_overtaken(self) -> None:
        """§22.3: another incarnation fences ``n`` after the takeover wait; ``obs_k = B_n`` does not reach ``C_n``,
        so ``pub(n)`` is ``OVERTAKEN`` (R95; I10), read from the ledger repository's graph."""

        self.review()
        b = self.head()
        first = self.composed()
        with mock.patch.object(Admission, "_published", lambda *a: None):  # a crash straight after the append
            self.assertEqual(self.integrate(first).decision, "ACCEPT")
        n = self.last().position
        self.assertEqual(self.ref(), b, "n's effect is pending at B_n")
        other = self.composed(set_ref=False)
        with self.assertRaises(PublicationWaiting):
            other.admit(self.human_request())
        self.now = 301.0
        decision = other.admit(self.human_request())
        self.assertEqual(decision.decision, "ACCEPT")
        fences = [e.entry for e in self.entries() if e.entry["entry_kind"] == "ABSORPTION"
                  and (e.entry["absorption"] or {}).get("fence")]
        self.assertEqual(len(fences), 1, "a fencing absorption of n")
        self.assertEqual(Publication(self.state().h).classes[n], OVERTAKEN)

    def test_replay_reaches_every_referenced_commit_from_the_ledger_repository(self) -> None:
        """R95 and revision 95's replay test: after the product's temporary refs are removed (the isolated ref, the
        work branches), every commit the entries name is reachable in the ledger repository, and derivation over
        trees, ancestry and parents read from the ledger repository alone gives the same integrated state."""

        self.review()
        b = self.move_head()
        self.assertEqual(self.integrate().decision, "ACCEPT")
        n = self.last().position
        section = self.last().entry["admission"]
        before = self.state()
        for ref in git(self.product, "for-each-ref", "--format=%(refname)", "refs/ssds/", "refs/heads/").split():
            if ref.startswith("refs/ssds/") or ref.startswith("refs/heads/work-"):
                git(self.product, "update-ref", "-d", ref)
        git(self.ledger, "gc", "--prune=now", "--quiet")
        for commit_id in (b, section["admitted_commit"], self.cand):
            self.assertTrue(self.reachable_in_ledger(commit_id), commit_id)
        ledger_trees = lambda c: read_tree(self.ledger, c)  # noqa: E731
        s = self.state(ledger_trees, graph_of(self.ledger), commit_parents(self.ledger))
        self.assertEqual((s.integrated, s.h.head(s.n), s.h.corrupt), (before.integrated, before.h.head(before.n), ()))
        self.assertEqual(s.h.rebased(section["integrates"], s.n), self.x)
        self.assertEqual(Publication(s.h).classes.get(n), Publication(before.h).classes.get(n))


class RerunCommits(Integrating):
    """R95: "the rerun commits the frame's realizations name (I8)"; I8: "The ledger's entry commit lists C_n and the
    rerun trees among its parents (§21), which keeps them reachable once the isolated ref is dropped". A designated
    runner's ``CHECK_EXECUTION`` in the rebase frame ``X'_m`` on ``C'_m``, written by the Dispatcher's rerun writer,
    before the head moves again and ``X`` integrates at ``n``."""

    BLOCK = BLOCK  # o1 names mutation_strength with threshold 1: a runner check conformance reads

    def checks(self, candidate: str, frame: dict) -> list[dict]:
        """The runner's executions of the check both obligations name, on ``candidate`` in ``frame``."""

        return [record("CHECK_EXECUTION", target={"obligation": o, "candidate": candidate}, outcome="CLEAN",
                       fields={"template": "OBLIGATION.mutation_strength", "params": {"threshold": 1}}, frame=frame,
                       actor=f"machinery:runner-ci@{self.runner.key_id}", actor_class="MACHINERY")
                for o in ("o1", "o2")]

    def test_a_frame_rerun_commit_is_retained(self) -> None:
        from ssds.dispatcher.effects import IntegrationCommitWriter

        self.assertEqual(self.by_runner(*self.checks(self.cand, {"transformation": self.x})).decision, "ACCEPT")
        self.review()
        writer = IntegrationCommitWriter(self.product, governed_product=self.governed)
        x = transformation_of(self.derive().s, self.x)
        reruns = {}
        for path in ("notes.md", "notes2.md"):  # a rerun at head m, then the head moves again and one at n (I7)
            head = self.move_head(path, f"# Notes\nmoved: {path}\n")
            spec = icommit_spec(x, head, self.trees, ".ssds/manifest.toml", "demo")
            y = transformation_id(head, spec.commit)
            reruns[y] = writer.write(spec, y)
            rerun = self.checks(reruns[y], {"transformation": y, "base": head, "candidate": reruns[y], "adopts": [],
                                            "rebases": self.x})
            decision = self.by_runner(*rerun)
            self.assertEqual((decision.decision, set(decision.admitted)), ("ACCEPT", {r["id"] for r in rerun}),
                             decision)
        (y_m, c_m), (y_n, c_n) = reruns.items()
        decision = self.integrate()
        self.assertEqual(decision.decision, "ACCEPT", decision)
        section = self.last().entry["admission"]
        self.assertEqual((section["admitted_commit"], section["integrates"]), (c_n, y_n), "C_n is the rerun at n")
        self.assertIn(c_m, self.last().parents, "the earlier rerun commit is among the entry commit's parents")
        self.assertIn(c_n, self.last().parents)
        for y in reruns:
            git(self.product, "update-ref", "-d", "refs/ssds/integration/" + y.removeprefix("sha256:"))
        git(self.ledger, "gc", "--prune=now", "--quiet")
        self.assertTrue(self.reachable_in_ledger(c_m) and self.reachable_in_ledger(c_n))


# -- R95, R94: no publisher composed --------------------------------------------------------------------------------


class NoPublisher(Integrating):
    def test_the_merge_branch_halts_and_appends_nothing(self) -> None:
        """R94-R95: ``C_n`` in the merge branch is materialized by the composed publisher before validation, and
        Admission's writer is the publisher's own. With none composed, nothing can write ``C_n``: Admission halts
        (§22.4: appends stop, fail closed), appending nothing and keeping the request queued, and writes nothing."""

        self.review()
        self.move_head()
        plain = Admission(self.home, "demo", self.trees, product=self.product, ancestry=self.graph,
                          parents=commit_parents(self.product))
        before = len(self.entries())
        request = self.integrating()
        plain.submit(request)
        with NO_GATE, self.assertRaises(AdmissionHalted):
            plain.process(self.head())
        self.assertEqual(len(self.entries()), before, "nothing appended")
        self.assertEqual(plain.queue, [request], "the request stays queued")
        refs = git(self.product, "for-each-ref", "--format=%(refname)", "refs/ssds/").split()
        self.assertEqual(refs, [], "no integration commit written")

    def test_it_halts_even_where_the_dispatchers_writer_holds_c_n(self) -> None:
        """The reading chosen: without a publisher the merge branch halts before validation, even where the
        Dispatcher's rerun writer already wrote ``C_n`` (I5's "two writers": Admission's is ``admission.publish``,
        and it never adopts the other's object as its own write)."""

        from ssds.dispatcher.effects import IntegrationCommitWriter

        self.review()
        b = self.move_head()
        spec = icommit_spec(transformation_of(self.derive().s, self.x), b, self.trees, ".ssds/manifest.toml", "demo")
        writer = IntegrationCommitWriter(self.product, governed_product=self.governed)
        writer.write(spec, transformation_id(b, spec.commit))
        plain = Admission(self.home, "demo", self.trees, product=self.product, ancestry=self.graph,
                          parents=commit_parents(self.product))
        before = len(self.entries())
        with NO_GATE, self.assertRaisesRegex(AdmissionHalted, "written only by the composed publisher"):
            plain.admit(self.integrating(), b)
        self.assertEqual(len(self.entries()), before)

    def test_the_unmoved_branch_writes_nothing_and_is_admitted(self) -> None:
        """The unmoved branch writes nothing (R95), so a composition with no publisher admits it, as built: ``obs``
        is the caller's and nothing is published (R93); ``C`` is retained from the product repository."""

        self.review()
        b = self.head()
        self.set_ref(b)
        plain = Admission(self.home, "demo", self.trees, product=self.product, ancestry=self.graph,
                          parents=commit_parents(self.product))
        with NO_GATE:
            decision = plain.admit(self.integrating(), b)
        self.assertEqual(decision.decision, "ACCEPT", decision)
        self.assertEqual(self.last().entry["admission"]["admitted_commit"], self.cand)
        self.assertTrue(self.reachable_in_ledger(self.cand))
        self.assertEqual(self.ref(), b, "no publisher: nothing published")


# -- R99: the request's claims and the submitter function -------------------------------------------------------------


class Claims(Integrating):
    def test_the_request_claims_the_producing_tasks_item_obligation(self) -> None:
        """R99: "integration_request claims [o], the producing task's bound item obligation"; §11.5 (3): "claiming its
        obligation"; it carries no record and is signed by the producing task's credential."""

        req = self.integrating()
        self.assertEqual(req["claims"], [self.o.id])
        self.assertEqual(req["claims"], [self.task.envelope["obligation_id"]])
        self.assertEqual((req["records"], req["candidates"]), ([], [self.cand]))
        self.assertEqual(req["binding"], self.task.binding(req))


class DueReader:
    def due(self):
        from ssds.dispatcher.requests import integration_due

        return integration_due(Workflow(derive(read_chain(self.ledger, "demo"), self.trees, ancestry=self.graph,
                                               parents=commit_parents(self.product))), self.x)


class Due(DueReader, Integrating):
    """R99: ``integration_due(workflow, x)`` evaluates I6's "when the Dispatcher submits": "clean conformance in
    D_n[Y], current review judgments, the required gates, the claimed obligation's evidence holding with any reruns
    (I7), and step 8 holding (I7)", through an explicit scratch composition (the ledger's derivation with its graph
    and the product's parent reader). Where it is due, the real Admission accepts the request it would submit."""

    def test_due_once_reviewed_and_admission_agrees(self) -> None:
        self.assertEqual(self.due().unmet, ("review",), "no current review judgment yet")
        self.review()
        due = self.due()
        self.assertTrue(due.due, due)
        self.assertEqual((due.obligation, due.integrates), (self.o.id, self.x))
        self.assertEqual(self.integrate().decision, "ACCEPT")

    def test_due_at_a_moved_head_names_y(self) -> None:
        self.review()
        b = self.move_head()
        due = self.due()
        self.assertTrue(due.due, due)
        spec = icommit_spec(transformation_of(self.derive().s, self.x), b, self.trees, ".ssds/manifest.toml", "demo")
        self.assertEqual(due.integrates, transformation_id(b, spec.commit))
        self.assertEqual(self.integrate().decision, "ACCEPT")

    def test_not_pending(self) -> None:
        """R98: an ended X (end 3, an own-unit move) is due for nothing."""

        self.review()
        self.move_head("records.md", read_tree(self.product, self.cand)["records.md"].data.decode())
        due = self.due()
        self.assertIn("pending", due.unmet)
        self.assertFalse(due)
        self.assertIsNone(due.obligation)

    def test_no_frame(self) -> None:
        """§7.4: a conflicting head move leaves no frame (it also ends X)."""

        self.review()
        self.move_head("records.md", "# Records\nanother change\n")
        self.assertIn("frame", self.due().unmet)

    def test_integrated_is_due_for_nothing(self) -> None:
        self.review()
        self.integrate()
        self.assertIn("pending", self.due().unmet)


class DueConformance(DueReader, Integrating):
    BLOCK = BLOCK  # o1 names a runner check: no CHECK_EXECUTION yet, so conformance waits (§14.3)

    def test_conformance(self) -> None:
        self.review()
        self.assertIn("conformance", self.due().unmet)
        self.assertIn("CONFORMANCE_INCOMPLETE", self.integrate().reasons, "Admission agrees")


class DueGates(DueReader, Integrating):
    BLOCK = GATES

    def test_gates(self) -> None:
        self.review()
        self.assertEqual(self.due().unmet, ("gates",))
        decision = self.integrate()
        self.assertEqual((decision.decision, decision.reasons), ("REJECT", ("OBLIGATION_PREDICATE_UNMET",)),
                         "Admission agrees: the claim's discharge predicate fails in the trial (§8.3 step 7)")


class DueEvidence(DueReader, Integrating):
    BLOCK = EVIDENCE
    FILES_X = {"src/solver.py": "def step():\n    return 2\n"}

    def extra_policy(self) -> str:
        return "[domains.D4]\nevidence = true\n"

    def test_evidence(self) -> None:
        self.review()
        self.assertEqual(self.due().unmet, ("evidence",), "ev(src, tests.conv) has no realization")
        decision = self.integrate()
        self.assertEqual((decision.decision, decision.reasons), ("REJECT", ("OBLIGATION_PREDICATE_UNMET",)))


class DueStepEight(unittest.TestCase):
    """Step 8 (catalogue §8.3 step 8; I7) at its owner, on L5e's fixture: a realization of ``code``'s evidence reads
    ``a.py`` at the head; a candidate changing it waits for a frame rerun, and a passing one keeps the term. That
    fixture has no item, so ``pending`` is unmet throughout; ``step 8`` is reported on its own."""

    def due(self, r, x):
        from ssds.dispatcher.requests import integration_due

        return integration_due(Workflow(r.sc.derive()), x)

    def test_step_eight(self) -> None:
        from .test_assessment import GOOD
        from .test_gate_lift_l5e import StepEight, assess

        case = StepEight()
        case.setUp()
        x = case.candidate({"a.py": "v = 3\n"})
        self.assertIn("step 8", self.due(case.r, x).unmet, "a fall for want of a frame rerun (UNRERUN)")
        assess(case.r, case.frame_run(x, GOOD), "PASS", frame={"transformation": x})
        self.assertNotIn("step 8", self.due(case.r, x).unmet, "a passing frame rerun keeps the term")
        quiet = StepEight()
        quiet.setUp()
        other = quiet.candidate({"other.txt": "1\n"})
        self.assertNotIn("step 8", self.due(quiet.r, other).unmet, "a change the evidence did not read")


class NotWired(unittest.TestCase):
    """R99: "Do not wire it into dispatcher serve; that is L9" (serve is observe-only under F1)."""

    def test_only_the_dispatchers_requests_module_names_it(self) -> None:
        root = Path(__file__).resolve().parents[2] / "src" / "ssds"
        found = sorted(str(p.relative_to(root)) for p in root.rglob("*.py")
                       if re.search(r"\bintegration_due\s*\(|import[^\n]*\bintegration_due\b", p.read_text()))
        self.assertEqual(found, ["dispatcher/__init__.py", "dispatcher/requests.py"])


if __name__ == "__main__":
    unittest.main()
