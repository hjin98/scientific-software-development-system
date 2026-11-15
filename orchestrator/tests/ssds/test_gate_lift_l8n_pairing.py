"""L8n signed pairing controls ported from Claude review probes (2026-11-15)."""

from unittest import mock

from ssds.admission.request import request_message
from ssds.derivation.extension import trial_chain
from ssds.derivation.history import History
from ssds.derivation.human_carrier import admitted_carrier, carrier_pair, carrier_task
from ssds.derivation.reports import Reports
from ssds.derivation.workflow import Workflow
from ssds.ledger.read import HUMAN_CARRIER_PREFIX, read_chain, transformation_id, with_id

from . import test_gate_lift_l8n_human_carrier as base_mod
from ._fixtures import record, sshsig
from .test_gate_lift_l7f import CLAIMS

Fixture = base_mod.HumanCarrierFixture


def independent_plan_acceptance(t):
    """A separate registered human accepts the current plan through ordinary signed Admission."""
    from ssds.ledger.read import human_key_id
    from ._fixtures import human_key

    private, public = human_key(t.root, 'plan-acceptor')
    actor = human_key_id(public)
    t.assertNotEqual(actor, t.human())
    register = record('KEY_LIFECYCLE', target=None, actor=t.human(),
                      fields={'action': 'REGISTER', 'key': {'role': 'HUMAN', 'id': actor, 'public_key': public}})
    admission = t.composed()
    admission.admit_lifecycle(register, sshsig(t.private, admission.lifecycle_message(register)), t.head())
    acceptance = with_id({**t.plan_acceptance(), 'actor': actor})
    attestation = record('NON_AUTHORSHIP_ATTESTATION', target={'record': acceptance['id']},
                         outcome='NOT_AUTHOR', actor=actor)
    req = t.request([acceptance, attestation], base_position=len(t.entries()) - 1)
    req['binding'] = {'human': {'actor': actor, 'signature': sshsig(private, request_message(req))}}
    got = t.put(req)
    t.assertEqual((got.decision, got.refused), ('ACCEPT', ()), got)
    t.assertFalse(t.wf().d.j.nonind(acceptance['id']))
    t.assertFalse(t.wf().d.j.common_mode(acceptance['id']))
    return acceptance


class CarrierPairingControls(Fixture):
    def resign(self, request, records=None):
        if records is not None:
            request["records"] = records
        request["binding"] = {"human": {"actor": self.human(),
                                       "signature": sshsig(self.private, request_message(request))}}
        return request

    def carrier_records(self, held, *, decision=None, task=None, candidate=None, base=None, predecessor=None,
                        actor=None):
        head = self.entries()[-1]
        base = base or self.head()
        candidate = candidate or self.candidate_on(base, {
            "plans/work.md": self.text("plans/work.md", base) + "\nProbe plan amendment.\n"})
        x = transformation_id(base, candidate)
        actor = actor or self.human()
        decision = decision or held.id
        amend = record("COORDINATION_DECISION", target={"records": [decision]}, outcome="AMEND",
                       actor=actor, fields={"tasks": []})
        self._k = getattr(self, "_k", 0) + 1
        amend = with_id({**amend, "recorded_at": f"2026-10-19T01:{self._k:02d}:00Z"})
        task = task or carrier_task(head.entry["ledger_id"], actor, decision, amend["id"], x,
                                    predecessor or head.digest)
        result = record("TASK_RESULT", target={"task": task, "base": base, "candidate": candidate,
                                               "transformation": x},
                        outcome="COMPLETE", actor=actor, fields={"slots": dict(CLAIMS)},
                        frame={"transformation": x})
        return result, amend, candidate

    def carrier_request(self, records, candidates):
        head = self.entries()[-1]
        req = self.request(records, base_position=head.position, candidates=list(candidates))
        return self.resign(req)

    def test_positive_cold_replay_equals_admission_pair(self):
        held, _ = self.escalated()
        request, result, amend = self.human_carrier(held)
        pair = carrier_pair(self.wf(), request["records"], request["candidates"][0], self.human())
        decision = self.put(request)
        self.assertEqual(decision.decision, "ACCEPT", decision)
        chain = read_chain(self.ledger, "demo")
        cold = History(chain, self.trees)
        self.assertEqual(admitted_carrier(cold, decision.position), pair)
        w = Workflow.historical(cold, decision.position)
        c = w.conformance(result["id"])
        self.assertEqual(c.human_carrier, pair)
        self.assertEqual(c.bound.id, held.id)
        self.assertEqual(Reports(w)._admission_plan(decision.position), "plan.work")
        self.assertEqual(tuple(Reports(w)._amend_transformations(amend["id"], amend)), (pair.transformation,))

    def test_rebase_admission_pair_equals_cold_replay(self):
        held, _ = self.escalated()
        candidate_base = self.head()
        self.foreign({"unrelated.md": "unrelated observation\n"})
        self.assertEqual(self.put(self.human_note(), set_ref=False).decision, "ACCEPT")
        request, result, amend = self.human_carrier(held, candidate_base=candidate_base)
        pair = carrier_pair(self.wf(), request["records"], request["candidates"][0], self.human())
        self.assertIsNotNone(pair)
        decision = self.put(request)
        self.assertEqual(decision.decision, "ACCEPT", decision)
        cold = History(read_chain(self.ledger, "demo"), self.trees)
        self.assertEqual(admitted_carrier(cold, decision.position), pair)
        y = self.section()["integrates"]
        self.assertNotEqual(y, pair.transformation)

    def test_second_carrier_on_answered_decision_refused(self):
        held, _ = self.escalated()
        request, _, _ = self.human_carrier(held)
        self.assertEqual(self.put(request).decision, "ACCEPT")
        before = self.head()
        result, amend, candidate = self.carrier_records(held)
        again = self.carrier_request([result, amend], [candidate])
        self.assertIsNone(carrier_pair(self.wf(), again["records"], again["candidates"][0], self.human()))
        got = self.put(again)
        self.assert_unenacted(got, again, result, amend, before)

    def test_amend_naming_a_different_obligation_refused(self):
        held, _ = self.escalated()
        before = self.head()
        other = next(o for o in self.wf().obligations if o.id != held.id)
        for decision in (other.id, "sha256:" + "b" * 64):
            result, amend, candidate = self.carrier_records(held, decision=decision)
            req = self.carrier_request([result, amend], [candidate])
            self.assertIsNone(carrier_pair(self.wf(), req["records"], candidate, self.human()))
            got = self.put(req)
            self.assert_unenacted(got, req, result, amend, before)

    def test_task_mismatched_decision_in_digest(self):
        # AMEND names the held decision but the task digest names a different decision id
        held, _ = self.escalated()
        before = self.head()
        head = self.entries()[-1]
        result, amend, candidate = self.carrier_records(held)
        x = result["target"]["transformation"]
        wrong = carrier_task(head.entry["ledger_id"], self.human(), "sha256:" + "c" * 64, amend["id"], x, head.digest)
        result = with_id({**result, "target": {**result["target"], "task": wrong}})
        req = self.carrier_request([result, amend], [candidate])
        got = self.put(req)
        self.assert_unenacted(got, req, result, amend, before)

    def test_task_alias_existing_agent_task_id(self):
        held, _ = self.escalated()
        before = self.head()
        agent_task = self.issued[-1].envelope["task_id"]
        result, amend, candidate = self.carrier_records(held, task=agent_task)
        req = self.carrier_request([result, amend], [candidate])
        self.assertIsNone(carrier_pair(self.wf(), req['records'], candidate, self.human()))
        got = self.put(req)
        self.assert_unenacted(got, req, result, amend, before)

    def test_prefixed_task_over_stale_predecessor_at_current_base(self):
        held, _ = self.escalated()
        old = self.entries()[-1].digest
        self.assertEqual(self.put(self.human_note()).decision, "ACCEPT")
        before = self.head()
        result, amend, candidate = self.carrier_records(held, predecessor=old)
        req = self.carrier_request([result, amend], [candidate])
        got = self.put(req)
        self.assert_unenacted(got, req, result, amend, before)

    def test_reuse_of_an_admitted_carrier_task_string(self):
        held, _ = self.escalated()
        request, first, _ = self.human_carrier(held)
        self.assertEqual(self.put(request).decision, "ACCEPT")
        before = self.head()
        result, amend, candidate = self.carrier_records(held, task=first["target"]["task"])
        req = self.carrier_request([result, amend], [candidate])
        got = self.put(req)
        self.assert_unenacted(got, req, result, amend, before)

    def test_two_carriers_in_one_request(self):
        held, _ = self.escalated()
        before = self.head()
        r1, a1, c1 = self.carrier_records(held)
        r2, a2, c2 = self.carrier_records(held)
        for records, cands in (([r1, a1, r2, a2], [c1]), ([r1, a1, a2], [c1]), ([r1, r2, a1], [c1]),
                               ([r1, a1, r2, a2], [c1, c2])):
            req = self.carrier_request(records, cands)
            self.assertIsNone(carrier_pair(self.wf(), records, cands[0], self.human()))
            got = self.put(req)
            self.assertEqual(got.decision, "REJECT", got)
            self.assertEqual((self.head(), self.ref()), (before, before))
            for r in records:
                self.assertNotIn(r["id"], self.state().records)

    def test_request_candidate_differs_from_result_candidate(self):
        held, _ = self.escalated()
        before = self.head()
        result, amend, candidate = self.carrier_records(held)
        other = self.candidate_on(before, {"plans/work.md": self.text("plans/work.md") + "\nOther.\n"})
        req = self.carrier_request([result, amend], [other])
        self.assertIsNone(carrier_pair(self.wf(), req["records"], other, self.human()))
        got = self.put(req)
        self.assert_unenacted(got, req, result, amend, before)

    def test_signer_differs_from_record_actor(self):
        held, _ = self.escalated()
        result, amend, candidate = self.carrier_records(held, actor="human:sha256:" + "d" * 64)
        self.assertIsNone(carrier_pair(self.wf(), [result, amend], candidate, self.human()))
        req = self.carrier_request([result, amend], [candidate])
        before = self.head()
        self.assert_unenacted(self.put(req), req, result, amend, before)
        # amend actor differs from result actor
        r2, a2, c2 = self.carrier_records(held)
        a2 = with_id({**a2, "actor": "human:sha256:" + "d" * 64})
        # Keep the token otherwise exact to isolate the actor check from identity checks.
        head = self.entries()[-1]
        task = carrier_task(head.entry['ledger_id'], self.human(), held.id, a2['id'],
                            r2['target']['transformation'], head.digest)
        r2 = with_id({**r2, 'target': {**r2['target'], 'task': task}})
        self.assertIsNone(carrier_pair(self.wf(), [r2, a2], c2, self.human()))
        req = self.carrier_request([r2, a2], [c2])
        self.assert_unenacted(self.put(req), req, r2, a2, before)

    def _synthetic(self, held, records, integrates, admitted_commit):
        state = self.state()
        history = state.h
        head = history.chain.entries[state.n]
        got = self.admission.admission_entry(head, self.head(), "trial:probe", "ACCEPT", (), records, (), self.head())
        got["admission"].update(integrates=integrates, admitted_commit=admitted_commit)
        chain = trial_chain(history.chain, got)
        return History(chain, history.trees), state.n + 1

    def test_mutated_committed_pair(self):
        held, _ = self.escalated()
        _, result, amend = self.human_carrier(held)
        x, c = result["target"]["transformation"], result["target"]["candidate"]
        h, n = self._synthetic(held, [result, amend], x, c)
        self.assertIsNotNone(admitted_carrier(h, n))
        # (b) AMEND retargeted, task not recomputed
        a3 = with_id({**amend, "target": {"records": ["sha256:" + "f" * 64]}})
        h3, n3 = self._synthetic(held, [result, a3], x, c)
        self.assertIsNone(admitted_carrier(h3, n3))
        # (d) admitted_commit differs from icommit
        h5, n5 = self._synthetic(held, [result, amend], x, self.head())
        self.assertIsNone(admitted_carrier(h5, n5))
        # (e) extra second AMEND committed
        a6 = with_id({**amend, "recorded_at": "2026-10-19T00:00:09Z"})
        h6, n6 = self._synthetic(held, [result, amend, a6], x, c)
        self.assertIsNone(admitted_carrier(h6, n6))
        # (f) REJECT decision
        state = self.state()
        got = self.admission.admission_entry(state.h.chain.entries[state.n], self.head(), "trial:probe", "REJECT",
                                             ("X",), [result, amend], (), self.head())
        got["admission"].update(integrates=x, admitted_commit=c)
        self.assertIsNone(admitted_carrier(History(trial_chain(state.h.chain, got), state.h.trees), state.n + 1))

    def test_wrong_signer_binding(self):
        held, _ = self.escalated()
        before = self.head()
        request, result, amend = self.human_carrier(held)
        request["binding"]["human"]["actor"] = "human:SHA256:" + "Z" * 43
        got = self.put(request)
        self.assert_unenacted(got, request, result, amend, before)

    def test_agent_envelope_request_carrying_human_prefixed_pair(self):
        held, _ = self.escalated()
        before = self.head()
        result, amend, candidate = self.carrier_records(held)
        other = next(o for o in self.wf().obligations if o.holder != "HUMAN")
        issued = self.issue_for(other)
        req = self.signed(issued, [result, amend], candidates=[candidate])
        got = self.put(req)
        self.assert_unenacted(got, req, result, amend, before)

    def test_unbound_human_result_records_only_on_l8kn_keeps_r23(self):
        held, _ = self.escalated()
        result = record("TASK_RESULT", target={"task": "plain-human-task"}, outcome="COMPLETE", actor=self.human(),
                        fields={"slots": dict(CLAIMS)})
        req = self.carrier_request([result], [])
        got = self.put(req)
        self.assertNotIn(result["id"], self.state().records)
        prefixed = with_id({**result, "target": {"task": HUMAN_CARRIER_PREFIX + "0" * 64}})
        req = self.carrier_request([prefixed], [])
        got = self.put(req)
        self.assertNotIn(prefixed["id"], self.state().records)


    def test_sequential_carriers_wait_for_independent_plan_acceptance(self):
        held, _ = self.escalated()
        request, first, amend = self.human_carrier(held)
        pair1 = carrier_pair(self.wf(), request['records'], request['candidates'][0], self.human())
        got1 = self.put(request)
        self.assertEqual(got1.decision, 'ACCEPT', got1)
        (nxt,) = self.realign()
        self.assertEqual((nxt.holder, nxt.plan, nxt.target['after']), ('HUMAN', 'plan.work', amend['id']))
        before = self.head()
        result, amend2, candidate = self.carrier_records(nxt)
        req2 = self.carrier_request([result, amend2], [candidate])
        self.assertIsNone(carrier_pair(self.wf(), req2['records'], candidate, self.human()))
        self.assert_unenacted(self.put(req2), req2, result, amend2, before)
        acceptance = independent_plan_acceptance(self)
        self.assertIn(acceptance['id'], self.wf().plan_acceptances)
        result, amend2, candidate = self.carrier_records(nxt)
        fresh = self.carrier_request([result, amend2], [candidate])
        pair2 = carrier_pair(self.wf(), fresh['records'], candidate, self.human())
        self.assertIsNotNone(pair2)
        got2 = self.put(fresh)
        self.assertEqual((got2.decision, got2.refused), ('ACCEPT', ()), got2)
        cold = History(read_chain(self.ledger, 'demo'), self.trees)
        self.assertEqual(admitted_carrier(cold, got1.position), pair1)
        self.assertEqual(admitted_carrier(cold, got2.position), pair2)
        self.assertNotEqual(pair1.task, pair2.task)

    def test_retained_prior_request_is_idempotent_and_cannot_be_rebound(self):
        held, _ = self.escalated()
        request, result, amend = self.human_carrier(held)
        accepted = self.put(request)
        self.assertEqual(accepted.decision, 'ACCEPT', accepted)
        self.assertEqual(self.put(self.human_note()).decision, 'ACCEPT')
        count, before = len(self.entries()), self.head()
        retried = self.put(request)
        self.assertFalse(retried.appended)
        self.assertEqual((retried.decision, retried.position, retried.admitted, retried.refused),
                         ('ACCEPT', accepted.position, accepted.admitted, ()))
        self.assertEqual((len(self.entries()), self.head()), (count, before))
        rebound = self.carrier_request([result, amend], request['candidates'])
        self.assertIsNone(carrier_pair(self.wf(), rebound['records'], request['candidates'][0], self.human()))
        refused = self.put(rebound)
        self.assertEqual(refused.decision, 'REJECT', refused)
        self.assertIsNone(self.section()['integrates'])
        self.assertEqual(self.head(), before)

    def test_unbound_nonhuman_result_has_no_carrier_route(self):
        held, _ = self.escalated()
        before = self.head()
        result, amend, candidate = self.carrier_records(held)
        result = with_id({**result, 'actor_class': 'AGENT', 'actor': 'agent:unbound'})
        req = self.carrier_request([result, amend], [candidate])
        self.assertIsNone(carrier_pair(self.wf(), req['records'], candidate, self.human()))
        self.assert_unenacted(self.put(req), req, result, amend, before)

    def test_reports_read_verified_pair_in_records_only_and_final_trials(self):
        from ssds.derivation import extension
        import ssds.admission.engine as engine
        held, _ = self.escalated()
        request, result, amend = self.human_carrier(held)
        pair = carrier_pair(self.wf(), request['records'], request['candidates'][0], self.human())
        seen = []
        real = extension.trial

        def capture(*args, **kwargs):
            support = real(*args, **kwargs)
            if kwargs.get('carrier') is not None:
                reports = Reports(Workflow(support))
                n = support.s.n
                seen.append(support.s.h.chain.entries[n].entry['admission']['integrates'] is not None)
                self.assertEqual(tuple(reports._amend_transformations(amend['id'], amend)), (pair.transformation,))
                self.assertEqual(reports._admission_plan(n), pair.plan)
                self.assertTrue(reports._human_recovery_lineage(n))
            return support

        with mock.patch.object(engine, 'trial', capture):
            got = self.put(request)
        self.assertEqual(got.decision, 'ACCEPT', got)
        self.assertIn(False, seen, 'must exercise R121 records-only pretrial')
        self.assertIn(True, seen, 'must exercise final integration trial')

    def test_principal_held_decision_has_no_direct_human_carrier(self):
        (o,) = self.realign()
        self.assertEqual((o.holder, o.plan), ('PRINCIPAL', 'plan.work'))
        before = self.head()
        result, amend, candidate = self.carrier_records(o)
        req = self.carrier_request([result, amend], [candidate])
        self.assertIsNone(carrier_pair(self.wf(), req['records'], candidate, self.human()))
        self.assert_unenacted(self.put(req), req, result, amend, before)
