"""Slice-3 test-only real consumer/replay assertions; no successful state is seeded."""
from ssds.derivation import State, Support, Workflow
from ssds.derivation.history import History
from ssds.derivation.frames import frame_state
from ssds.dispatcher import brief_for, issue
from ssds.dispatcher.journal import Journal
from ssds.dispatcher.schedule import issuable, ready
from ssds.interface.render import Renderer

from ._gate_decisions import SchemaTwo


def schema_two(base, subject='s1'):
    class Activated(SchemaTwo, base):
        SUBJECT = subject

        def setUp(self):
            super().setUp()
            self.activate()
    return Activated


def lint_clean(base):
    """The same composition with its gated D1/D2 AUTHOR item's write scope lint-clean (§11.3, §13.2): without the D3
    unit ``design``, which no candidate writes. A19 derives an item's gates only for an accepted, lint-clean item
    (``Workflow._item_gates``, as for NATIVE subjects), so the structural cells need an issuable item."""
    class LintClean(base):
        AUTHOR_SCOPE = base.AUTHOR_SCOPE.replace('"design",', '')
        BLOCK = base.BLOCK.replace('"design",', '') if isinstance(getattr(base, 'BLOCK', None), str) else None
    if LintClean.BLOCK is None:
        del LintClean.BLOCK
    return LintClean


def acceptance_task(f, subject, *, frame=None, expected=True, agent_kind='REVIEW'):
    """Workflow -> qualified schedule -> serialization -> rendered brief -> actual journal/issuer."""
    chain = f.admission.chain()
    held = f.admission.qualification(chain)
    f.assertTrue(held.current)
    s = f.state()
    w = Workflow(Support(frame_state(s.h, s.n, frame, s))) if frame else f.w()
    tasks = ready(chain, f.trees, held, f.graph, f.admission.parents, frame=frame)
    mine = [o for o in w.of_kind('ACCEPT') if w.subject_of(o) == subject]
    scheduled = [t for t in tasks if t.obligation_id in {o.id for o in mine}]
    if not expected:
        f.assertEqual(scheduled, [], (subject, mine, tasks))
        f.assertTrue(all(w.discharge(o) == 'DISCHARGED' for o in mine), mine)
        f.assertTrue(w.d.acceptances(subject), subject)
        return None
    f.assertEqual(len(mine), 1, (subject, mine))
    obligation, = mine
    f.assertEqual((w.readiness(obligation).state, w.discharge(obligation)), ('READY', 'OPEN'))
    if obligation.holder == 'HUMAN':
        # D1/D2 acceptance is human-only (§10.2): rendering its brief is a real
        # consumer, but dispatching it as an agent task would be a product defect.
        f.assertEqual(scheduled, [])
        f.assertTrue(Renderer(w, {}, lambda *_: None).brief(obligation).text)
        if agent_kind is None:
            return obligation
        # The transformation review is an admitted-head obligation. An A18
        # reading request authorizes its own frame reader, not general frame work.
        frame, w = None, f.w()
        tasks = ready(chain, f.trees, held, f.graph, f.admission.parents)
        reviews = {o.id for o in w.of_kind('REVIEW') if o.target.get('transformation') == f.x}
        task, = [t for t in tasks if t.obligation_id in reviews]
        issued_obligation = next(o for o in w.obligations if o.id == task.obligation_id)
    else:
        f.assertEqual(len(scheduled), 1, (subject, mine, tasks))
        task, = scheduled
        issued_obligation = obligation
    journal = Journal(f.home, 'demo')
    allowed, _ = issuable(tasks, journal.open_tasks())
    f.assertIn(task, allowed)
    text = brief_for(chain, f.trees, held, task, 'HARNESS', lambda *_: None,
                     f.graph, f.admission.parents, frame=frame)
    f.assertTrue(text)
    issued = issue(journal, f.issuer, task, held, route='HARNESS', brief=text, workflow=w,
                   governs=Renderer(w, {}, lambda *_: None).governs(issued_obligation))
    f.assertEqual(issued.envelope['obligation_id'], issued_obligation.id)
    f.assertEqual(issued.envelope['governs']['mode'], 'NATIVE')
    return obligation


def followup_task(f, kind):
    """Issue the actual ordinary followup after a human fence decision."""
    chain = f.admission.chain()
    held = f.admission.qualification(chain)
    w, journal = f.w(), Journal(f.home, 'demo')
    tasks = ready(chain, f.trees, held, f.graph, f.admission.parents)
    allowed, _ = issuable(tasks, journal.open_tasks())
    task, = [t for t in allowed if t.kind == kind and t.obligation_id == f.o.id]
    o = next(o for o in w.obligations if o.id == task.obligation_id)
    f.assertEqual(w.readiness(o).state, 'READY')
    text = brief_for(chain, f.trees, held, task, 'HARNESS', lambda *_: None, f.graph, f.admission.parents)
    f.assertTrue(text)
    issued = issue(journal, f.issuer, task, held, route='HARNESS', brief=text, workflow=w,
                   governs=Renderer(w, {}, lambda *_: None).governs(o))
    f.assertEqual(issued.envelope['obligation_id'], f.o.id)
    # This fixture deliberately retains its plan's legacy governance. The item
    # task is governed by that plan; the work subject keeps its native tenure.
    f.assertEqual(w.subject_of(o), 'plan.work')
    f.assertEqual(w.s.mode_spec('plan.work'), {'mode': 'LEGACY', 'protocol': '7.2.1'})
    f.assertEqual((issued.envelope['governs']['mode'], issued.envelope['governs']['protocol']),
                  ('LEGACY', '7.2.1'))
    return issued


def checkpoint(f):
    h = History(f.admission.chain(), f.trees, ancestry=f.graph, parents=f.admission.parents)
    return h.checkpoint(h.last)


def carrier_gate_wait(f, blocked, omitted=('ssds.manifest',)):
    """Discriminate the structural-carrier gate blocker at the actual final trial and signed Admission.

    A19 (SD-297): the item's gate term omits the manifest (effect 3), and a LEGACY subject's item gate is decidable
    through the real producer (effect 2), so the carrier waits only on the LEGACY gate it still owes."""
    from ssds.admission.engine import integration_frame
    from ssds.derivation import F, T, integration_trial
    from ssds.interface.operations import Refused
    held = f.w().d
    after = Workflow(integration_trial(held, integration_frame(f.cand, held), f.head()))
    item = after.items.of(f.o.id)
    f.assertEqual(item.predicate_terms,
                  {'integration': T, 'conformance': T, 'review': T, 'status': T, 'evidence': T, 'gates': F})
    missing = {s for s in item.subjects if after.d.gterm(s, 'ordinary', after._value) == F}
    f.assertEqual(missing, set(blocked) | set(omitted))
    for subject in sorted(missing):
        f.assertEqual(item._subject_term_parts(frozenset({subject}))['gates'], T if subject in omitted else F)
        target = {'gate': 'ordinary', 'subject': dict(zip(('subject', 'scope_id', 'rev'),
                                                        f.frame_workflow().s.subject_triple(subject)))}
        gate = f.frame_workflow().required_gate(target)
        if subject in omitted:
            f.assertIsNone(gate)  # no producer for a system unit; its gate is no longer required either
            with f.assertRaisesRegex(Refused, 'policy requires no such gate'):
                f.shown(target=target)
        else:
            f.assertEqual(f.frame_workflow().s.mode(subject), 'LEGACY')
            f.assertIn(gate.id, {o.id for o in f.frame_workflow().of_kind('GATE')})
    f.assertEqual(f.due().unmet, ('gates',))
    admission = f.composed()
    before = (f.head(), f.ref(), tuple((s, f.state().tenure(s)) for s in sorted(item.subjects)))
    got = admission.admit(f.integrating_request())
    f.assertEqual(got.decision, 'REJECT', got)
    f.assertIn('OBLIGATION_PREDICATE_UNMET', got.reasons)
    f.assertIsNone(f.last().entry['admission']['integrates'])
    f.assertEqual((f.head(), f.ref(), tuple((s, f.state().tenure(s)) for s in sorted(item.subjects))), before)


def legacy_work_gate(f, subject):
    """A19 effect 2: the carrier item's gate on a LEGACY subject, prepared, shown, signed and admitted through the
    production composition and Admission, in the carrier's frame. Returns the admitted decision."""
    from unittest import mock
    from ssds.derivation import T
    from ._a18_fixture import Investigation
    with mock.patch.object(f, 'SUBJECT', subject):
        w = f.gate_workflow()
        f.assertEqual(w.s.mode(subject), 'LEGACY')
        gate = w.required_gate(f.gate_target())
        f.assertIsNotNone(gate)
        f.assertEqual(gate.params, {}, 'a LEGACY gate binds no revision run')
        f.assertIn(gate.id, {o.id for o in w.of_kind('GATE')})
        f.assertFalse([o for o in w.of_kind('ACCEPT') if w.subject_of(o) == subject], 'no native acceptance is owed')
        Investigation.reading(f, Investigation.request_reading(f))
        decision = f.admitted(f.decide())
        f.assertEqual(f.gate(), (T, 'DISCHARGED'))
    return decision


def replay(f, subjects, witnesses, cache):
    """Cold/warm real ledger folds agree before/after integration/fence, including gate and Workflow values."""
    def history(saved=None):
        return History(f.admission.chain(), f.trees, saved, ancestry=f.graph, parents=f.admission.parents)

    def snapshot(h, n):
        s = State(h, n)
        d, w = Support(s), Workflow(Support(s))
        return (tuple((u, s.subject_triple(u), dict(s.mode_spec(u)), s.tenure(u), s.runs.rid(u),
                       tuple(d.acceptances(u)), d.valid(u),
                       tuple(d.eligible_gate_decisions(u, 'ordinary')),
                       d.gterm(u, 'ordinary', w._value),
                       tuple(r in s.records and d.binds_tenure(r, u, s.tenure(u)) for r in witnesses))
                      for u in subjects),
                tuple(sorted(s.integrated.items())),
                tuple((o.id, w.readiness(o).state, w.discharge(o)) for o in w.obligations))

    cold = history()
    # Include the original schema-1 prefix and each transition, not just the last snapshot.
    expected = [snapshot(cold, n) for n in range(cold.last + 1)]
    for saved in (cache, cold.checkpoint(cold.last)):
        warm = history(saved)
        f.assertEqual([snapshot(warm, n) for n in range(warm.last + 1)], expected)
    f.assertIsNone(cold.undecided)
    migration = next(e.position for e in cold.chain.entries
                     if e.lifecycle and e.lifecycle['kind'] == 'SCHEMA_MIGRATION')
    for entry in cold.chain.entries[migration + 1:]:
        for rec in entry.records:
            if rec['kind'] == 'TASK_RESULT':
                f.assertEqual(rec['schema'], 2)
                f.assertIn('missing_records', rec['fields']['slots'])
