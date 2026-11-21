"""Gate-lift plan §4.11, L9d slice 1 (Judgments): L9d-R2, R3 and R4 at the real Admission and publisher on scratch
ledgers (detailing draft revision 2, ``workplans/active/SSDS-8.0-G2-L9D-DETAILING-DRAFT.md``; tests T1-T3).

- T1 (L9d-R2, A9-G2): chain class. On ``test_gate_lift_l7e.Lifted`` the item's ``ATTESTED_FRESH`` implementer
  integrates ``records`` through the real publisher, so its revision has a known author; an agent's upholding on an
  agent chain is admitted, and an agent's counter-upholding against a human upholding is refused alone
  ``AUTH_ACTOR`` with ``nonind`` false (``29da56e`` B1 (e); SD-103). Build-entry check 7 is its binding assertion.
- T2 (L9d-R3, A9-G3): S1's ``unknown_lineage_owner_agent`` with its known-lineage control (``cases.py:136-140``,
  ``:124-127``), the routes read at derivation from the ledger Admission wrote and the attention through ``Session``.
- T3 (L9d-R4, A9-G4; R194, R197): S1's ``policy_names_resolver`` in the transformation-review form on L8n's ``/3``
  human carrier, ``X`` authored by the human ``H`` (``cases.py:131-135``; SD-185; SD-189). Build-entry check 1 is its
  first assertion. The earlier-position relief is conditional on R194 (the SD-120 batch) and named so.

Every case step passes through ``Admission.admit`` (and, for the integrations, the real ``Publisher``) on a scratch
ledger (L9d-R1); derivation is ``derive(read_chain(...))`` of that ledger. A ``mock.patch.object(..., wraps)``-style
spy below only records what a production function computed inside ``admit`` (a tripwire, never an oracle). Expected
values come from the owners each test cites. No real ledger is touched (F1).
"""

from __future__ import annotations

import unittest
from unittest import mock

from ssds.admission import authorize
from ssds.admission.request import request_message
from ssds.cli import HomeAccess
from ssds.content.git import commit_parents
from ssds.derivation.frames import frame_of, transformation_of
from ssds.interface.operations import Session
from ssds.ledger.read import human_key_id, with_id

from . import test_gate_lift_l7e as l7e
from . import test_gate_lift_l8n_human_carrier as l8n
from ._fixtures import human_key, record, sshsig
from ._scenario import content
from .test_gate_lift_l3c import REF

#: a challenge that is blocking, not serious (a serious one is R3 by itself, ``chain_needs_human``)
CHALLENGE = {"serious": False, "blocking": True, "inquiry": "CONFIRMATORY"}
REVIEWER_SLOTS = {"claims": [{"claim": REF}], "findings": {"none": "NONE_FOUND"}}
NATIVE = {"mode": "NATIVE", "ruleset": "ssds-rules/1"}


def spying(module, name: str, record_value):
    """Patch ``module.name`` with a wrapper that calls the real function and records ``record_value(args, out)``
    in the returned list."""

    seen: list = []
    real = getattr(module, name)

    def spy(*args):
        out = real(*args)
        seen.append(record_value(args, out))
        return out

    return mock.patch.object(module, name, spy), seen


class _LiftedJudges(l7e.Lifted):
    """``Lifted`` with tasks issued under names the policy table can state before they exist."""

    def task_as(self, obligation, task_id: str, route: str = "HARNESS"):
        return self.issuer.issue(task_id=task_id, obligation_id=obligation.id, role=obligation.holder,
                                 contract_revision=self.workflow().contract_revision(obligation), governs=dict(NATIVE),
                                 route=route, issued_at_position=len(self.entries()) - 1)

    def bound_request(self, issued, records, result: bool = True):
        """The task's request carrying ``records`` bound to it, with its own ``TASK_RESULT`` when ``result``."""

        bound = [self.bind(r, issued) for r in records]
        own = [self.bind(record("TASK_RESULT", target={"task": issued.envelope["task_id"]}, outcome="COMPLETE",
                                fields={"slots": dict(REVIEWER_SLOTS)}), issued)] if result else []
        return bound, self.signed(issued, [*bound, *own])

    def one(self, kind: str, **target):
        found = [o for o in self.workflow().obligations
                 if o.kind == kind and all(o.target.get(k) == v for k, v in target.items())]
        self.assertEqual(len(found), 1, (kind, target))
        return found[0]

    def session(self) -> Session:
        return Session(HomeAccess(self.home, "demo"), self.trees, None, commit_parents(self.product))


# -- T1: chain class (L9d-R2; A9-G2) -----------------------------------------------------------------------------


class ChainClass(_LiftedJudges):
    """``29da56e`` B1 (e): an adjudication's "class not lower than the highest class in the chain"; "an R2
    counter-upholding against an R3 human upholding is refused or routed to R3"; SD-103; §4.11's chain class on a
    triple ``REVIEW``. Owner: ``authorize.py:94`` → ``_adjudication_eligible`` (``:126-133``), reading
    ``Judgments.nonind`` and ``chain_needs_human`` (``judgment.py:874-897``).

    The policy table (L9d-R2, N7) names the genesis human the D4 owner and the human and both agents' task actors
    adjudicators. Production reads a challenge's adjudicators from the challenge's own domain
    (``workflow.py:1905-1911`` through ``Judgments.domain_of``), which for a challenge of a record has no unit and is
    ``None`` (``judgment.py:443-479``), read as ``[domains.""]`` (``Policy.get``, ``state.py:204-205``; the table
    ``test_phase_f_step4b.py:846`` uses). So the same adjudicators are stated there too; the agents' ids are fixed
    task names (``RequestFixture.bind``: ``agent:<task id>/1``)."""

    C1, C2 = "t-l9d-adjudicate-c1", "t-l9d-adjudicate-c2"

    def extra_policy(self) -> str:
        h = self.human()
        adjudicators = f'adjudicators = ["{h}", "agent:{self.C1}/1", "agent:{self.C2}/1"]\n'
        return f'[domains.D4]\nowner = "{h}"\n{adjudicators}[domains.""]\n{adjudicators}'

    def eligibility(self):
        """A spy on ``_adjudication_eligible``: (record id, its result, ``nonind``, ``chain_needs_human`` of its
        challenge), all read on the trial Admission built."""

        return spying(authorize, "_adjudication_eligible", lambda args, out: (
            args[0]["id"], out, args[1].j.nonind(args[0]["id"]), args[1].j.chain_needs_human(args[0]["target"]["record"])))

    def root_and_c1(self):
        """Steps 1-2: the integration (``integrated()``, l7e:156), the root (an agent ``REVIEW PASS`` of the triple
        ``(records, scope_id, rev)`` at the integrated revision, bound to a reviewer task for ``ACCEPT(records)``,
        ``PlanLedger.issue_for``), and a human's ``CHALLENGE`` ``c1`` of it."""

        self.integrated()
        accept = self.one("ACCEPT", subject="records")
        subject, scope, rev = self.workflow().s.subject_triple("records")
        (root,), req = self.bound_request(self.issue_for(accept), [
            record("REVIEW", target={"subject": subject, "scope_id": scope, "rev": rev}, outcome="PASS",
                   basis=[content("records", rev)])])
        decision = self.admit(req)
        self.assertEqual((decision.decision, decision.refused), ("ACCEPT", ()), decision)
        self.assertNotIn("UNKNOWN", self.workflow().d.j.judged_authors(root["id"]), "a known author")
        c1 = record("CHALLENGE", target={"record": root["id"]}, actor=self.human(), fields=CHALLENGE)
        decision = self.by_human(c1, attest=False)
        self.assertIn(c1["id"], decision.admitted, decision)
        return root, c1

    def test_an_agent_upholding_on_an_agent_chain_is_admitted(self) -> None:
        """Step 3, the control: no human record is on the chain and ``records`` is D4, so the agent bound to
        ``ADJUDICATE(c1)`` (holder ``REVIEWER``, ``workflow.py:885``) is admitted, ``nonind`` false."""

        _, c1 = self.root_and_c1()
        adjudicate = self.one("ADJUDICATE", record=c1["id"])
        self.assertEqual(adjudicate.holder, "REVIEWER")
        self.assertIn(f"agent:{self.C1}/1", self.workflow().eligible_judges(adjudicate))
        (upheld,), req = self.bound_request(self.task_as(adjudicate, self.C1), [
            record("ADJUDICATION", target={"record": c1["id"]}, outcome="UPHELD")])
        patch, seen = self.eligibility()
        with patch:
            decision = self.admit(req)
        self.assertEqual((decision.decision, decision.refused), ("ACCEPT", ()), decision)
        self.assertIn(upheld["id"], decision.admitted)
        self.assertEqual(seen, [(upheld["id"], True, False, False)])
        j = self.workflow().d.j
        self.assertFalse(j.nonind(upheld["id"]))
        self.assertFalse(j.chain_needs_human(c1["id"]))

    def test_an_agent_counter_upholding_against_a_human_upholding_is_refused_alone(self) -> None:
        """Steps 4-6 on a second branch: the owner's (a human's) upholding of ``c1`` is admitted with no attestation
        (the author is known, §5.10 (f)); ``c2`` challenges it; the fresh agent bound to ``ADJUDICATE(c2)`` is refused
        alone with exactly ``("AUTH_ACTOR",)``, its request otherwise accepted. ``nonind`` is false, so independence is
        not what refuses it: the class term is (``chain_needs_human(c2)`` true, ``(c1)`` false), and
        ``ADJUDICATE(c2)``'s eligible judges hold only humans.

        Build-entry check 7: the envelope is bound to ``ADJUDICATE(c2)`` (holder ``REVIEWER``), its role permits
        ``ADJUDICATION``, the request carries only that record and the task's ``TASK_RESULT``, and the refusal comes
        from authorize's refused-alone path (the spy: ``_adjudication_eligible`` returned false) with no other code."""

        _, c1 = self.root_and_c1()
        human_upholding = record("ADJUDICATION", target={"record": c1["id"]}, outcome="UPHELD", actor=self.human())
        decision = self.by_human(human_upholding, attest=False)
        self.assertEqual((decision.refused, human_upholding["id"] in decision.admitted), ((), True), decision)
        c2 = record("CHALLENGE", target={"record": human_upholding["id"]}, actor=self.human(), fields=CHALLENGE)
        self.assertIn(c2["id"], self.by_human(c2, attest=False).admitted)
        j = self.workflow().d.j
        self.assertEqual((j.chain_needs_human(c1["id"]), j.chain_needs_human(c2["id"])), (False, True))
        adjudicate = self.one("ADJUDICATE", record=c2["id"])
        self.assertEqual(adjudicate.holder, "REVIEWER")
        judges = self.workflow().eligible_judges(adjudicate)
        self.assertEqual(judges, (self.human(),), "the policy's agents are filtered out: human only")
        issued = self.task_as(adjudicate, self.C2)
        self.assertTrue(authorize.role_permits(issued.envelope["role"], "ADJUDICATION", "UPHELD"))
        (upheld,), req = self.bound_request(issued, [
            record("ADJUDICATION", target={"record": c2["id"]}, outcome="UPHELD")])
        self.assertEqual([r["kind"] for r in req["records"]], ["ADJUDICATION", "TASK_RESULT"])
        patch, seen = self.eligibility()
        with patch:
            decision = self.admit(req)
        self.assertEqual((decision.decision, decision.reasons), ("ACCEPT", ()), decision)
        self.assertEqual(decision.refused, ((upheld["id"], ("AUTH_ACTOR",)),))
        self.assertEqual(seen, [(upheld["id"], False, False, True)], "refused alone: class, not independence")
        self.assertNotIn(upheld["id"], self.state().records)


# -- T2: unknown_lineage_owner_agent and its known-author control (L9d-R3; A9-G3) -----------------------------------


class _OwnerAgent(_LiftedJudges):
    """The shared ledger of T2 (no ``test_`` methods). S1 ``cases.py:136-140``: routes ``set()``, waiting ``True``, "an unknown-lineage agent never counts as
    independent". Owner: ``RouteEligibility.independent`` and ``routes`` (``judgment.py:1119-1180``), whose policy
    table is ``owner``, ``adjudicators``, ``humans`` and ``unattested_agents`` (``state.py:186-187``; the table
    ``test_judgment.py:207-213`` uses); the owner's ``ADJUDICATE_DISAGREEMENT`` judges (``workflow.py:1895-1904``) and
    readiness; at Admission, ``_independent`` for a non-fresh binding (``judgment.py:1024-1030``) as supersession
    authority reads it (``authorize.py:385-387``).

    The ledger, all through the real Admission and publisher: ``P``'s ``REVIEW PASS`` of ``{transformation: x}``
    (``Lifted.review``) and the item's integration; then ``N``'s adverse ``REVIEW NO_PASS`` of the same target framed
    in ``X``, bound to a reviewer task (for ``ACCEPT(records)``), admitted as never-lost. ``N`` follows the
    integration because before it a standing veto refuses the integration and ``X``'s pending records do not act in
    the admitted state, so no disagreement is derived there (L9d-R3's "both precede the integration" is not
    realizable; reported). The review's judged content spans ``records`` (D4) and ``plan.work.item``, so
    ``Judgments.domain_of`` is ``None`` (``judgment.py:443-448``) and policy is read from ``[domains.""]``: the table
    is stated there and under D4. ``U``'s actor id is its task's (``agent:t-l9d-U/1``)."""

    U_TASK = "t-l9d-U"
    U = f"agent:{U_TASK}/1"
    UNATTESTED = True
    ROUTE = "MANUAL"  # a non-HARNESS route: ``lineage_class: UNKNOWN`` (``RequestFixture.bind``)

    def extra_policy(self) -> str:
        unattested = f'"{self.U}"' if self.UNATTESTED else ""
        table = (f'owner = "{self.U}"\nadjudicators = ["{self.U}"]\nhumans = []\n'
                 f'unattested_agents = [{unattested}]\n')
        return f'[domains.D4]\n{table}[domains.""]\n{table}'

    def verdict(self, outcome: str, supersedes=()) -> dict:
        s = self.workflow().s
        frame = frame_of(s, transformation_of(s, self.x))
        basis = [content("plan.work.item", s.view.rev("plan.work.item"))] + \
            [content(u, frame.candidate_rev(u)) for u in sorted(frame.changed)]
        return record("REVIEW", target={"transformation": self.x}, outcome=outcome, frame={"transformation": self.x},
                      basis=basis, supersedes=list(supersedes))

    def objection(self):
        """The ledger above: returns ``(P, N, ADJUDICATE_DISAGREEMENT)``."""

        self.integrated()
        (passing,) = [r for r in self.workflow().s.of_kind("REVIEW")]
        (adverse,), req = self.bound_request(self.issue_for(self.one("ACCEPT", subject="records")),
                                             [self.verdict("NO_PASS")], result=False)
        decision = self.admit(req)
        self.assertEqual((decision.decision, decision.refused, decision.admitted), ("ACCEPT", (), (adverse["id"],)))
        j = self.workflow().d.j
        self.assertTrue(j.vetoed(passing))
        self.assertTrue(j.stands_adverse(adverse["id"]))
        self.assertNotIn("UNKNOWN", j.judged_authors(adverse["id"]), "known authorship, unlike step 12's RA test")
        disagreement = self.one("ADJUDICATE_DISAGREEMENT", record=adverse["id"])
        self.assertEqual(disagreement.params, {"vetoes": passing})
        return passing, adverse, disagreement

    def supersession(self, adverse: dict, disagreement):
        """``U``'s own superseding ``REVIEW PASS`` (route 2, the owner's) bound under ``ROUTE``; returns the decision,
        the record, and ``nonind`` of it as supersession authority computed it on the trial."""

        (superseding,), req = self.bound_request(self.task_as(disagreement, self.U_TASK, self.ROUTE),
                                                 [self.verdict("PASS", supersedes=[adverse["id"]])])
        patch, seen = spying(authorize, "_supersession_authorized",
                             lambda args, out: args[3].j.nonind(args[0]["id"]))
        with patch:
            decision = self.admit(req)
        return decision, superseding, set(seen)



class UnknownLineageOwnerAgent(_OwnerAgent):
    """``unknown_lineage_owner_agent``: ``U`` named in ``unattested_agents`` and bound under a non-``HARNESS``
    route."""

    def test_the_unattested_owner_agent_waits_and_its_supersession_is_refused(self) -> None:
        passing, adverse, disagreement = self.objection()
        w = self.workflow()
        self.assertEqual(w.eligible_judges(disagreement), (), "routes set()")
        self.assertEqual(w.readiness(disagreement).state, "WAITING", "waiting True")
        session = self.session()
        (shown,) = [o for o in session.status()["obligations"] if o["id"] == disagreement.id]
        self.assertEqual(shown["readiness"], "WAITING")
        attention = [e for e in session.inspect()["answer"]["entries"] if e["kind"] == "HUMAN_ATTENTION"
                     and e["evidence_core"].get("waiting") == disagreement.id]
        self.assertEqual(len(attention), 1, "the human attention is shown")
        decision, superseding, nonind = self.supersession(adverse, disagreement)
        self.assertEqual(decision.refused, ((superseding["id"], ("AUTH_SUPERSEDES",)),), decision)
        self.assertEqual(nonind, {True}, "unknown lineage never counts as independent")
        self.assertTrue(self.workflow().d.j.stands_adverse(adverse["id"]))


class KnownLineageOwnerAgent(_OwnerAgent):
    """The control (L9d-R3): the same ledger and policy with ``unattested_agents = []`` and ``U`` bound under
    ``HARNESS`` (``ATTESTED_FRESH``): the routes are ``{2:owner-supersession, 3:relief-by-owner,
    4:upheld-challenge}``, as S1's ``non_author_owner`` reads them (``cases.py:124-127``), and ``U``'s supersession
    is admitted. So the refusal above comes from unknown lineage."""

    UNATTESTED = False
    ROUTE = "HARNESS"

    def test_the_attested_owner_agent_has_the_routes_and_supersedes(self) -> None:
        passing, adverse, disagreement = self.objection()
        w = self.workflow()
        self.assertEqual(w.eligible_judges(disagreement),
                         ("2:owner-supersession", "3:relief-by-owner", "4:upheld-challenge"))
        self.assertEqual(w.readiness(disagreement).state, "READY")
        decision, superseding, nonind = self.supersession(adverse, disagreement)
        self.assertEqual((decision.decision, decision.refused), ("ACCEPT", ()), decision)
        self.assertIn(superseding["id"], decision.admitted)
        self.assertEqual(nonind, {False})
        j = self.workflow().d.j
        self.assertFalse(j.stands_adverse(adverse["id"]))
        self.assertFalse(j.vetoed(passing))


# -- T3: policy_names_resolver in the transformation-review form (L9d-R4; A9-G4; R194, R197) -----------------------


class ResolverTransformationForm(l8n.HumanCarrierFixture):
    """S1 ``cases.py:131-135``: routes ``{2:owner-supersession, 3:relief-by-owner}``, not waiting; "the author
    adjudicator still cannot uphold a challenge". SD-185: route 3 unchanged for transformation ``REVIEW``, so its
    relief is order-free (``test_gate_lift_l7g.py:680-702`` at derivation). Owners: ``Judgments.relieved`` and
    ``relieved_on`` (``judgment.py:355-391``), ``vetoed`` (``:345-353``), route 2 at Admission
    (``_supersession_authorized``), route 4 (``_adjudication_eligible``).

    The harness (N3): L8n's ``HumanCarrierFixture`` integrates the human ``H``'s candidate ``X`` through the real
    Admission and publisher (SD-189, ``HeldHumanCarrier``), so ``X``'s only author is ``H``. Three further humans
    ``O``, ``N`` and ``P`` are registered through ``KEY_LIFECYCLE``. The fixture's own policy keeps ``H`` the D4 owner
    (its realignment needs it); ``X`` changes ``plans/work.md``, so the reviews' domain is ``plan``, where the table
    names ``O`` the owner and ``adjudicators = ["<H>"]``. ``N`` and ``P`` are humans because no reviewer obligation can
    carry an agent's review of ``X``: it integrates in its own request with no ``REVIEW(X)`` (build-entry check 1).
    ``N`` being a human adds S1's ``human_adverse_author`` routes (``cases.py:141-145``: ``1:reassessment``,
    ``3:relief-by-author``) to the case's own."""

    OTHERS = ("O", "N", "P")

    def extra_policy(self) -> str:
        self.others = {}
        for name in self.OTHERS:
            path, public = human_key(self.root, f"l9d-{name}")
            self.others[name] = (human_key_id(public), path, public)
        return super().extra_policy() + \
            f'[domains.plan]\nowner = "{self.others["O"][0]}"\nadjudicators = ["{self.human()}"]\n'

    def setUp(self) -> None:
        super().setUp()
        for actor, _, public in self.others.values():
            self.key_lifecycle("REGISTER", {"role": "HUMAN", "id": actor, "public_key": public})

    def by(self, name: str, rec: dict):
        """``name``'s signed records-only request at the head carrying ``rec``: ``(record, decision)``."""

        actor, key = (self.human(), self.private) if name == "H" else self.others[name][:2]
        rec = with_id({**rec, "actor": actor})
        req = self.request([rec], base_position=len(self.entries()) - 1)
        req["binding"] = {"human": {"actor": actor, "signature": sshsig(key, request_message(req))}}
        return rec, self.put(req)

    def admitted(self, name: str, rec: dict) -> dict:
        rec, decision = self.by(name, rec)
        self.assertEqual((decision.decision, decision.refused), ("ACCEPT", ()), decision)
        self.assertIn(rec["id"], decision.admitted)
        return rec

    def review(self, outcome: str, supersedes=()) -> dict:
        s = self.state()
        frame = frame_of(s, transformation_of(s, self.x))
        return record("REVIEW", target={"transformation": self.x}, outcome=outcome, frame={"transformation": self.x},
                      basis=[content(u, frame.candidate_rev(u)) for u in sorted(frame.changed)],
                      supersedes=list(supersedes))

    def carried(self) -> str:
        """``H``'s ``X`` integrated by the carrier (``HeldHumanCarrier``'s path); returns ``x``."""

        held, _ = self.escalated()
        request, result, _ = self.human_carrier(held)
        decision = self.put(request)
        self.assertEqual((decision.decision, decision.refused), ("ACCEPT", ()), decision)
        self.x = self.section()["integrates"]
        self.assertEqual(self.x, result["target"]["transformation"])
        return self.x

    def objection(self):
        """Check 1, then ``N``'s ``NO_PASS`` and ``P``'s ``PASS`` of ``{transformation: x}`` framed in ``X``,
        admitted; they act since ``X``'s enactment is integrated (``RouteEligibility.acts``)."""

        self.carried()
        self.assertFalse([o for o in self.wf().obligations if o.kind == "REVIEW"], "no REVIEW(X) to carry agents")
        adverse = self.admitted("N", self.review("NO_PASS"))
        passing = self.admitted("P", self.review("PASS"))
        j = self.wf().d.j
        self.assertEqual(j.judged_authors(adverse["id"]), frozenset({self.human()}), "X's only author is H")
        self.assertEqual(j.domain_of(self.state().record(adverse["id"])), "plan")
        self.assertTrue(j.vetoed(passing["id"]))
        self.assertTrue(j.stands_adverse(adverse["id"]))
        return adverse, passing

    def test_check_1_and_the_routes(self) -> None:
        """Build-entry check 1 (a ``REVIEW`` of the integrated ``{transformation: x}`` admitted, hosting ``N``'s and
        ``P``'s reviews), and the owner's disagreement: not waiting, its routes S1's ``policy_names_resolver`` set
        with ``human_adverse_author``'s two (``N`` is a human), never ``4:upheld-challenge``."""

        adverse, passing = self.objection()
        w = self.wf()
        (disagreement,) = [o for o in w.obligations if o.kind == "ADJUDICATE_DISAGREEMENT"
                           and o.target == {"record": adverse["id"]}]
        self.assertEqual(w.eligible_judges(disagreement),
                         ("1:reassessment", "2:owner-supersession", "3:relief-by-author", "3:relief-by-owner"))
        self.assertEqual(w.readiness(disagreement).state, "READY", "not waiting")

    def test_route_3_at_a_later_position_relieves(self) -> None:
        """Route 3, later position (unconditional): ``O``'s ``PASS`` after ``N``'s ``NO_PASS`` relieves it on
        ``P``'s target; ``N`` still stands (relief is not supersession)."""

        adverse, passing = self.objection()
        self.admitted("O", self.review("PASS"))
        j = self.wf().d.j
        self.assertTrue(j.relieved(adverse["id"], passing["id"]))
        self.assertFalse(j.vetoed(passing["id"]))
        self.assertTrue(j.stands_adverse(adverse["id"]))

    def test_route_2_the_owners_supersession(self) -> None:
        adverse, passing = self.objection()
        self.admitted("O", self.review("PASS", supersedes=[adverse["id"]]))
        j = self.wf().d.j
        self.assertFalse(j.stands_adverse(adverse["id"]))
        self.assertFalse(j.vetoed(passing["id"]))

    def test_route_4_is_closed_to_the_author_adjudicator(self) -> None:
        """On a ``CHALLENGE`` of ``N``, ``H``'s ``ADJUDICATION UPHELD`` is refused alone with ``("AUTH_ACTOR",)``:
        ``H`` authored the chain's root content (``nonind``), and a human, so no role or class code arises.
        ``O``'s upholding is admitted as the control and ends ``N``'s standing."""

        adverse, passing = self.objection()
        challenge = self.admitted("O", record("CHALLENGE", target={"record": adverse["id"]}, fields=CHALLENGE))
        patch, seen = spying(authorize, "_adjudication_eligible",
                             lambda args, out: (out, args[1].j.nonind(args[0]["id"])))
        with patch:
            upheld, decision = self.by("H", record("ADJUDICATION", target={"record": challenge["id"]},
                                                   outcome="UPHELD"))
        self.assertEqual(decision.refused, ((upheld["id"], ("AUTH_ACTOR",)),), decision)
        self.assertEqual(seen, [(False, True)], "refused alone for its non-independence")
        self.assertTrue(self.wf().d.j.stands_adverse(adverse["id"]))
        self.admitted("O", record("ADJUDICATION", target={"record": challenge["id"]}, outcome="UPHELD"))
        self.assertFalse(self.wf().d.j.stands_adverse(adverse["id"]))

    def test_route_3_at_an_earlier_position_conditional_on_sd120_r194(self) -> None:
        """Route 3, earlier position, conditional on R194 and excluded from §5's acceptance count: ``O``'s ``PASS``
        admitted before ``N``'s ``NO_PASS`` still relieves it under today's text (SD-185: route 3 "Unchanged" for
        transformation reviews). If the SD-120 batch extends SD-185's later-position rule to transformation
        reviews, this expected value inverts and ``relieved_on`` changes with it."""

        self.carried()
        passing = self.admitted("P", self.review("PASS"))
        self.admitted("O", self.review("PASS"))
        adverse = self.admitted("N", self.review("NO_PASS"))
        j = self.wf().d.j
        self.assertTrue(j.relieved(adverse["id"], passing["id"]))
        self.assertFalse(j.vetoed(passing["id"]))


if __name__ == "__main__":
    unittest.main()
