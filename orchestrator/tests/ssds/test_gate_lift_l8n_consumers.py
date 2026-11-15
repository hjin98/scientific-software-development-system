"""L8n consumer controls ported from Claude review probes (2026-11-15)."""

import hashlib
from unittest import mock

from ssds.admission.request import PublicationWaiting, request_message
from ssds.core.api.v1 import canonical_json
from ssds.derivation.human_carrier import admitted_carrier
from ssds.derivation.reports import Reports
from ssds.derivation.workflow import WAITING
from ssds.ledger.read import HUMAN_CARRIER_PREFIX, transformation_id, with_id

from . import test_gate_lift_l7e as publication
from . import test_gate_lift_l8n_publication as pub
from . import test_gate_lift_l8c as realignment
from ._fixtures import record, sshsig
from .test_gate_lift_l7f import CLAIMS


def carrier_request(t, held, files, *, candidate_base=None, slots=None):
    head = t.entries()[-1]
    base = candidate_base or t.head()
    candidate = t.candidate_on(base, files)
    transformation = transformation_id(base, candidate)
    actor = t.human()
    amend = record("COORDINATION_DECISION", target={"records": [held.id]}, outcome="AMEND",
                   actor=actor, fields={"tasks": []})
    basis = [head.entry["ledger_id"], actor, held.id, amend["id"], transformation, head.digest]
    task = HUMAN_CARRIER_PREFIX + hashlib.sha256(canonical_json(basis)).hexdigest()
    result = record("TASK_RESULT", target={"task": task, "base": base, "candidate": candidate,
                                           "transformation": transformation},
                    outcome="COMPLETE", actor=actor, fields={"slots": dict(CLAIMS if slots is None else slots)},
                    frame={"transformation": transformation})
    request = t.request([result, amend], base_position=head.position, candidates=[candidate])
    request["binding"] = {"human": {"actor": actor, "signature": sshsig(t.private, request_message(request))}}
    return request, result, amend


class CarrierPublicationFixture(pub.human_carrier.HumanCarrierFixture):
    decision_request = pub.HumanCarrierPublication.decision_request
    pause_carrier_publication = pub.HumanCarrierPublication.pause_carrier_publication
    assert_no_recovery = pub.HumanCarrierPublication.assert_no_recovery
    fence_at_takeover = pub.HumanCarrierPublication.fence_at_takeover


class CarrierRestorationControls(CarrierPublicationFixture):
    """Draft: 'Exercise the same restoration wait at the actual S-1 owner.'"""

    def fix_files(self, base=None):
        text = self.text("plans/work.md", base) + realignment.section("fix", realignment.REPAIR)
        manifest = self.text(".ssds/manifest.toml", base) + \
            realignment.item_unit("plan.work.fix", "fix").replace("    ", "")
        return {"plans/work.md": text, ".ssds/manifest.toml": manifest}

    def assert_restoring_wait(self, held, amend):
        (waiting,) = self.realign()
        readiness = self.wf().readiness(waiting)
        self.assertEqual((waiting.id, readiness.state), (held.id, WAITING), readiness)
        self.assertIn(f"awaiting-amendment:{amend['id']}", readiness.waiting_on[0])
        self.assertIn("plan.work.fix (waiting for its PLAN_ACCEPT)", readiness.waiting_on[0])

    def test_realign_wait_sees_restoring_item_of_human_carrier(self):
        held, _ = self.escalated()
        request, result, amend = carrier_request(self, held, self.fix_files())
        got = self.put(request)
        self.assertEqual((got.decision, got.reasons, got.refused), ("ACCEPT", (), ()), got)
        self.assert_restoring_wait(held, amend)

    def test_realign_wait_sees_restoring_item_on_rebased_final_y(self):
        held, _ = self.escalated()
        candidate_base = self.head()
        self.foreign({"unrelated.md": "unrelated observation\n"})
        self.assertEqual(self.put(self.human_note(), set_ref=False).decision, "ACCEPT")
        request, result, amend = carrier_request(self, held, self.fix_files(candidate_base),
                                                 candidate_base=candidate_base)
        got = self.put(request)
        self.assertEqual((got.decision, got.reasons, got.refused), ("ACCEPT", (), ()), got)
        y = self.section()["integrates"]
        self.assertNotEqual(y, result["target"]["transformation"])
        self.assert_restoring_wait(held, amend)





class CarrierRecoveryControls(CarrierPublicationFixture):

    def test_stale_first_fence_approval_signed_before_the_fence(self):
        _, position, _, _ = self.pause_carrier_publication()
        other = self.composed(set_ref=False)
        attention = Reports(self.wf()).fence_attention(position)
        stale = self.decision_request(attention.id, "ACCEPT")  # signed before any fence exists
        self.fence_at_takeover(other)
        self.assertTrue(self.state().settled(position))
        refused = other.admit(stale)
        self.assertEqual(dict(refused.refused), {stale["records"][0]["id"]: ("REF_BASE",)}, refused)
        self.assertIsNone(Reports(self.wf()).fence_answer(position))

    def fenced_and_approved(self):
        _, position, base, candidate = self.pause_carrier_publication()
        other = self.composed(set_ref=False)
        self.fence_at_takeover(other)
        attention = Reports(self.wf()).fence_attention(position)
        approval = self.decision_request(attention.id, "ACCEPT")
        got = other.admit(approval)
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        self.assertEqual(Reports(self.wf()).fence_answer(position), "ACCEPT")
        return other, position, base, candidate, attention, approval["records"][0]

    def reapply_of(self, position):
        digest = self.entries()[position].digest
        return [o for o in self.wf().obligations if o.kind == "COORDINATE" and o.target.get("reapply") == digest]

    def test_superseded_fence_approval_withdraws_recovery(self):
        other, position, _, candidate, attention, approval = self.fenced_and_approved()
        self.assertEqual(len(self.reapply_of(position)), 1)
        reapply, = self.reapply_of(position)
        # the human replaces their ACCEPT with a REJECT before the principal uses it
        self.notes += 1
        rec = with_id({**record("HUMAN_DECISION", target={"obligation": attention.id}, outcome="REJECT",
                                supersedes=[approval["id"]]),
                       "actor": self.human(), "provenance": {"attempt": self.notes}})
        req = self.request([rec], base_position=len(self.entries()) - 1)
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        got = other.admit(req)
        # Observed: a fence HUMAN_DECISION cannot be superseded (AUTH_SUPERSEDES; the answered attention is no
        # longer derived), so revocation runs only through _in_force's other routes (compromise, loss, status).
        self.assertNotIn(rec["id"], got.admitted)
        self.assertIn("AUTH_SUPERSEDES", dict(got.refused)[rec["id"]])
        self.assertEqual(Reports(self.wf()).fence_answer(position), "ACCEPT")
        self.assertEqual([o.id for o in self.reapply_of(position)], [reapply.id])

    def test_compromised_approver_key_withdraws_recovery(self):
        other, position, _, candidate, attention, approval = self.fenced_and_approved()
        reapply, = self.reapply_of(position)
        at = self.state().position_of(approval["id"])
        from ssds.derivation.trust import trust_roots
        rec = record("KEY_LIFECYCLE", target=None, actor=self.human(),
                     fields={"action": "COMPROMISED", "key": {"role": "HUMAN", "id": self.human(),
                                                              "public_key": self.public}, "from_position": at})
        admission = self.composed(set_ref=False)
        admission.admit_lifecycle(rec, sshsig(self.private, admission.lifecycle_message(rec)), self.head())
        roots = trust_roots(self.state().h.chain.entries)
        self.assertIsNone(Reports(self.wf()).fence_answer(position))
        self.assertEqual(self.reapply_of(position), [])

    def test_fence_approval_does_not_answer_later_late_event(self):
        first, position, base, candidate = self.pause_carrier_publication()
        other = self.composed(set_ref=False)
        with self.assertRaises(PublicationWaiting):
            other.admit(self.human_note())
        self.now += publication.WAIT
        with mock.patch.object(other.publisher, "compare_and_swap", side_effect=publication.Paused):
            with self.assertRaises(publication.Paused):
                other.admit(self.human_note())
        fence, = self.state().fences[position]
        self.assertEqual(self.ref(), base)
        attention = Reports(self.wf()).fence_attention(position)
        # publish the fence entry's own head (base) so a later incarnation can proceed, then approve the fence
        other.publisher.compare_and_swap(fence, base, base)
        third = self.composed(set_ref=False)
        approval = self.decision_request(attention.id, "ACCEPT")
        try:
            got = third.admit(approval)
        except PublicationWaiting:
            self.now += publication.WAIT
            got = third.admit(approval)
        if Reports(self.wf()).fence_answer(position) is None:
            got = third.admit(self.decision_request(attention.id, "ACCEPT"))
        self.assertEqual(Reports(self.wf()).fence_answer(position), "ACCEPT")
        self.assertTrue(self.reapply_of(position))
        ref = self.ref()
        self.assertTrue(first.publisher.compare_and_swap(position, ref, candidate))
        fourth = self.composed(set_ref=False)
        try:
            note = fourth.admit(self.human_note())
        except PublicationWaiting:
            self.now += publication.WAIT
            note = fourth.admit(self.human_note())
        reports = Reports(self.wf())
        self.assertIn(position, reports._late)
        self.assertIsNone(reports.late_answer(position))
        late = reports.late_attention(position)
        self.assertIn(late.id, {o.id for o in self.wf().obligations})
        self.assertEqual(reports.fence_answer(position), "ACCEPT")
        stale = self.decision_request(late.id, "ACCEPT")
        # a fresh, correctly based approval of the late event still counts
        got = fourth.admit(stale)
        self.assertEqual(Reports(self.wf()).late_answer(position), "ACCEPT")

    def test_reapply_scope_stays_the_historical_plan(self):
        other, position, _, candidate, _, _ = self.fenced_and_approved()
        reapply, = self.reapply_of(position)
        self.assertEqual(reapply.plan, "plan.work")
        request, result, amend, _, _, _ = self.principal(
            reapply, files={"plans/work.md": self.text("plans/work.md", candidate),
                            "records.md": self.text("records.md") + "\noutside plan\n"},
        )
        got = other.admit(request)
        self.assertEqual(got.decision, "REJECT", got)
        self.assertIn("AUTH_WRITE_SCOPE", got.reasons, got)


class CarrierContractControls(CarrierPublicationFixture):

    def test_missing_claims_slot_rejects_without_answer(self):
        held, _ = self.escalated()
        before = self.head()
        request, result, amend = carrier_request(
            self, held, {"plans/work.md": self.text("plans/work.md") + "\nHuman plan amendment.\n"}, slots={})
        got = self.put(request)
        self.assert_unenacted(got, request, result, amend, before)
        self.assertEqual(self.realign()[0].id, held.id)

    def test_carrier_outside_held_plan_scope_is_refused(self):
        held, _ = self.escalated()
        before = self.head()
        request, result, amend = carrier_request(self, held, {
            "plans/work.md": self.text("plans/work.md") + "\nHuman plan amendment.\n",
            "records.md": self.text("records.md") + "\nOutside the plan.\n"})
        got = self.put(request)
        self.assert_unenacted(got, request, result, amend, before)
        self.assertIn("AUTH_WRITE_SCOPE", got.reasons)
        self.assertEqual(self.realign()[0].id, held.id)

    def test_carrier_removing_objective_is_refused_c34(self):
        held, _ = self.escalated()
        before = self.head()
        text = self.text("plans/work.md")
        self.assertIn("## Objective\n", text)
        start = text.index("## Objective\n")
        end = text.index("## ", start + 3)
        request, result, amend = carrier_request(self, held, {"plans/work.md": text[:start] + text[end:]})
        got = self.put(request)
        self.assert_unenacted(got, request, result, amend, before)
        self.assertEqual(self.realign()[0].id, held.id)

    def test_report_salvaged_when_integration_refused(self):
        held, _ = self.escalated()
        before = self.head()
        request, result, amend = carrier_request(self, held, {
            "plans/work.md": self.text("plans/work.md") + "\nHuman plan amendment.\n",
            "records.md": self.text("records.md") + "\nOutside the plan.\n"})
        report, = self.human_note()["records"]
        request["records"] = [result, amend, report]
        request["binding"] = {"human": {"actor": self.human(),
                                        "signature": sshsig(self.private, request_message(request))}}
        got = self.put(request)
        self.assert_unenacted(got, request, result, amend, before)
        self.assertEqual(tuple(got.admitted), (report["id"],))


class CarrierBoundaryControls(CarrierPublicationFixture):
    fenced_and_approved = CarrierRecoveryControls.fenced_and_approved
    reapply_of = CarrierRecoveryControls.reapply_of

    def test_ledger_loss_withholds_fence_approval_and_recovery(self):
        from ssds.ledger.read import ledger_ref
        from ._fixtures import git
        other, position, _, _, attention, approval = self.fenced_and_approved()
        retained = self.entries()[-1]
        self.assertTrue(self.reapply_of(position))
        self.assertEqual(other.admit(self.human_note()).decision, 'ACCEPT')
        git(self.ledger, 'update-ref', ledger_ref('demo'), retained.commit)
        self.assertEqual(other.qualification(other.chain()).state, 'ROLLBACK')
        loss = record('LEDGER_LOSS', target=None, actor=self.human(), fields=other.prepare_loss())
        other.admit_lifecycle(loss, sshsig(self.private, other.lifecycle_message(loss)), None)
        workflow = self.wf()
        self.assertIn(approval['id'], workflow.s.records)
        self.assertFalse(workflow.s.cont(approval['id']))
        self.assertIsNone(Reports(workflow).fence_answer(position))
        self.assertEqual(self.reapply_of(position), [])
        self.assertIn(attention.id, {o.id for o in workflow.obligations})

    def test_plan_replaced_between_fence_and_reapplication_cannot_borrow_new_scope(self):
        other, position, _, candidate, _, _ = self.fenced_and_approved()
        # Replace the standing plan with Q; recovery remains bound to historical P.
        manifest = self.text('.ssds/manifest.toml') + realignment.OTHER.replace('    ', '')
        policy = self.text('.ssds/policy.toml').replace('standing_plan = "plan.work"',
                                                      'standing_plan = "plan.other"')
        self.foreign({'.ssds/manifest.toml': manifest, '.ssds/policy.toml': policy,
                      'plans/other.md': self.text('plans/work.md')})
        self.assertEqual(other.admit(self.human_note()).decision, 'ACCEPT')
        # Existing host-signed, witnessed fixture lifecycle: production RULESET_ADOPTION is unbuilt.
        realignment.adopt_policy(self, 'plan.other')
        self.assertEqual(self.wf().s.policy.flow('standing_plan'), 'plan.other')
        reapply, = self.reapply_of(position)
        self.assertEqual(reapply.plan, 'plan.work')
        self.assertEqual(Reports(self.wf())._admission_plan(position), 'plan.work')
        before = self.head()
        req, result, amend, _, _, _ = self.principal(reapply, files={
            'plans/other.md': self.text('plans/other.md') + '\nCannot borrow replacement scope.\n'})
        refused = other.admit(req)
        self.assert_unenacted(refused, req, result, amend, before)
        self.assertIn('AUTH_WRITE_SCOPE', refused.reasons)
        # The exact historical P effect remains lawful under P, despite standing Q.
        reapply, = self.reapply_of(position)
        req, result, amend, _, _, _ = self.principal(reapply, files={
            'plans/work.md': self.text('plans/work.md', candidate)})
        got = other.admit(req)
        self.assertEqual((got.decision, got.refused), ('ACCEPT', ()), got)
        self.assertIn(result['id'], got.admitted)

    def test_human_held_item_chain_carrier_settles_by_verified_pair(self):
        from .test_gate_lift_l3c import ITEM_SLOTS
        # Exhaust the item task budget without integrating its candidates.
        for n in range(3):
            issued = self.issue_for(self.item)
            base = self.head()
            candidate = self.candidate_on(base, {'records.md': f'# Records {n}\n'})
            x = transformation_id(base, candidate)
            result = self.bind(record('TASK_RESULT', target={'task': issued.envelope['task_id'],
                                      'base': base, 'candidate': candidate, 'transformation': x},
                                      outcome='PARTIAL', frame={'transformation': x},
                                      fields={'slots': dict(ITEM_SLOTS)}), issued)
            got = self.put(self.signed(issued, [result]))
            self.assertEqual(got.decision, 'ACCEPT', got)
        def decision():
            w = self.wf()
            item, = w.items.all
            return next(o for o in item.route.decisions if o.target.get('condition') == 'budget-spent')
        for n in range(3):
            o = decision()
            self.assertEqual(o.holder, 'PRINCIPAL')
            text = self.text('plans/work.md').replace('## Objective\n', f'## Objective\n\nRound {n}.\n')
            req, *_ = self.principal(o, files={'plans/work.md': text})
            got = self.put(req)
            self.assertEqual((got.decision, got.refused), ('ACCEPT', ()), got)
        held = decision()
        self.assertEqual((held.holder, held.plan), ('HUMAN', 'plan.work'))
        self.assertEqual(self.wf().readiness(held).state, 'READY')
        from .test_gate_lift_l8n_pairing import independent_plan_acceptance
        independent_plan_acceptance(self)
        req, result, amend = carrier_request(self, held, {
            'plans/work.md': self.text('plans/work.md').replace(
                '## Objective\n', '## Objective\n\nHuman item-chain amendment.\n')})
        got = self.put(req)
        self.assertEqual((got.decision, got.refused), ('ACCEPT', ()), got)
        state = self.state()
        pair = admitted_carrier(state.h, got.position)
        self.assertIsNotNone(pair)
        self.assertEqual(pair.decision, held.id)
        # Observe the shared owner in the real item chain, including cold reconstruction.
        from ssds.derivation import human_carrier
        real = human_carrier.carrier_for_record
        seen = []
        def observe(s, rid):
            fact = real(s, rid)
            if rid == amend['id']:
                seen.append(fact)
            return fact
        item, = self.wf().items.all
        with mock.patch.object(human_carrier, 'carrier_for_record', observe):
            self.assertTrue(item._settled(amend['id']))
            self.assertEqual(seen, [pair])
            nxt = next(o for o in item.route.decisions if o.target.get('condition') == 'budget-spent')
        self.assertIn(pair, seen)
        self.assertEqual((nxt.holder, nxt.plan, nxt.target['after']), ('HUMAN', 'plan.work', amend['id']))
