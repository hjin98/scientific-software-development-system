"""Gate-lift plan L6: the discriminators of its whole-delta Codex check (K1-K4; plan §4.8, revision 86), written by
the reviewer (Codex ``gpt-6-astra``, ``/tmp/claude-1000/codex-l6final/probes/test_review_findings.py``) and
committed here (revision 87: the same-family re-check's B1, scratch tests are not repository evidence), with the
re-check's own probes (``/tmp/claude-1000/samefam-l6re4/probes/``) as tests below.
Fixture integrations are hand-appended, as L6 requires; admission checks use production owners.
"""
import hashlib
import unittest
from . import test_gate_lift_l6d as l6
from . import test_phase_f_step6d as pub
from .test_routes import PRINCIPAL, document_item
from ._scenario import fresh, judgment
from ._fixtures import record, admission_body, absorption_body, chain_of
from ssds.ledger.read import with_id
from ssds.derivation import Workflow, trial
from ssds.derivation.reports import Reports
from ssds.derivation.publication import Publication, publication_at
from ssds.admission.legality import Legality
from ssds.admission.currency import Currency

def coordinations(w):
    return [o for o in w.obligations if o.kind=='COORDINATE' and ('late' in o.target or 'reapply' in o.target)]

def amend_records(f,o,files,task):
    bind=dict(fresh(PRINCIPAL,task),role='PRINCIPAL',obligation=o.id)
    base,cand,x,_=f._candidate(files)
    decision=with_id(judgment('COORDINATION_DECISION',{'records':[o.id]},'AMEND',actor=PRINCIPAL,
        actor_class='AGENT',binding=bind,fields={'tasks':[]}))
    result=record('TASK_RESULT',target={'task':task,'base':base,'candidate':cand,'transformation':x},
        outcome='COMPLETE',actor=PRINCIPAL,actor_class='AGENT',frame={'transformation':x},
        fields={'slots':{'claims':[{'claim':{'store':'HOME','digest':'sha256:'+'c'*64,'media_type':'text/markdown'}}]}})
    result['binding']=bind
    return [decision,with_id(result)],(x,cand)

def initial_reapply(standing=False):
    f,n,_,_=l6.NonItem().fenced_plan_change()
    if standing:
        data=b'schema = 1\n[workflow]\nstanding_plan = "plan.work"\n'
        digest='sha256:'+hashlib.sha256(data).hexdigest()
        f.sc.objects.setdefault(0,{})[digest]=data
        genesis=f.sc.entries[0]['lifecycle']
        genesis['ruleset']['policy']=digest
        f.sc.entries[0]['lifecycle']=with_id({k:v for k,v in genesis.items() if k!='id'})
    f.sc.admit(l6.human(Reports(f.w()).fence_attention(n).id,'ACCEPT'))
    o=coordinations(f.w())[0]
    records,change=amend_records(f,o,{'plans/work.md':document_item(budget=2)},'bound-m')
    f.sc.admit(*records);f.integrate(*change)
    m=f.sc.position-1
    assert o.id not in {x.id for x in coordinations(f.w())}
    f.sc.fence(m);f.sc.refused()
    f.sc.admit(l6.human(Reports(f.w()).fence_attention(m).id,'ACCEPT'))
    o2=next(x for x in coordinations(f.w()) if x.id!=o.id)
    return f,o,o2

class Findings(unittest.TestCase):
    def test_K1_records_only_late_reject_derives_no_revert(self):
        c=pub.Classification();c.setUp();sc=c.sc
        sc.trees[c.elsewhere]=sc.trees[c.base].__class__({})
        sc.entries.append(absorption_body(sc.position,c.elsewhere))
        sc.entries.append(absorption_body(sc.position,c.later));sc.head=c.later
        w=Workflow(sc.derive(ancestry=c.graph))
        decision=l6.human(Reports(w).late_attention(c.n).id,'REJECT')
        self.assertEqual(Legality(w.d).codes(decision),set())
        sc.admit(decision)
        w=Workflow(sc.derive(ancestry=c.graph))
        self.assertEqual(Reports(w)._units_changed(c.n),{})
        self.assertEqual(coordinations(w),[], 'R86: a records-only admission has no effect to revert')

    def test_K2_completed_reapplication_ends_original_pending_wait(self):
        # Standing plan neutralizes K3's wrong fallback, so both tasks still go to the intended principal.
        f,o,o2=initial_reapply(standing=True)
        self.assertEqual((o2.plan,o2.holder),('plan.work','PRINCIPAL'))
        records,change=amend_records(f,o2,{'plans/work.md':document_item(budget=2)},'bound-p')
        f.sc.admit(*records);f.integrate(*change)
        w=f.w()
        self.assertNotIn(o2.id,{x.id for x in coordinations(w)})
        self.assertNotEqual(Reports(w).fence_coordination_state(o)[0],'pending',
                            'R86/R91: reapplication is complete; original AMEND must not wait forever')

    def test_K3_fence_attention_keeps_nonitem_admission_plan(self):
        f,n,_,_=l6.NonItem().fenced_plan_change()
        r=Reports(f.w())
        self.assertEqual(r._admission_plan(n),'plan.work')
        self.assertEqual(r.fence_attention(n).plan,'plan.work','R80/R91: attention uses admission own plan')

    def test_K3_nested_reapply_keeps_admission_plan_and_principal(self):
        f,o,o2=initial_reapply()
        self.assertEqual((o2.plan,o2.holder),('plan.work','PRINCIPAL'),
                         'R91: admission bound to original event coordination retains its plan')

    def test_K4_amend_only_route_is_not_ready_when_its_only_answer_is_refused(self):
        """Flipped by L7f (gate-lift plan R126, K4 removed): the AMEND-only route is ready, its AMEND passing C8
        with ``candidates: [C]`` (R119); without them C8 refuses it. This fixture's bindings carry no stored
        envelope, so the result's contract and the real one-request integration are ``test_gate_lift_l7f``'s."""
        t=l6.Fenced();t.settle();t.go_late();t.decide_late('REJECT')
        f=t.f;sc=f.sc;w=t.w();o=t.coordination('late')
        records,(_,cand)=amend_records(f,o,{'plans/work.md':document_item(prose='Revert solver notes.\n')},'bound-late')
        body=admission_body(sc.position,sc.head,sc.head,records=records)
        tried=trial(chain_of('demo',sc.entries,sc.objects),sc.trees.__getitem__,body,None,ancestry=t.ancestry)
        legality=Legality(w.d,Currency(w.d).locate)
        self.assertEqual(legality.codes(records[0],tried),{'OBLIGATION_PLAN_CHANGE_MISSING'},'R119: no candidates')
        legality.candidates=(cand,)
        self.assertEqual(legality.codes(records[0],tried),set())
        self.assertEqual(w.briefing.decision_outcomes(o),['AMEND'])
        self.assertEqual(w.readiness(o).state,'READY','catalogue 10.3: its offered answer is admissible since L7f')


def late_rejected_nonitem():
    """A non-item late ``REJECT`` (SD-178): (flow, n, its coordination reader, the ancestry edges and fences)."""

    f, n, base, cand = l6.NonItem().fenced_plan_change()
    f.sc.absorb({})
    f.sc.entries[-1]["obs"] = cand
    f.sc.head = cand
    f.sc.files = {p: e.data.decode() for p, e in f.sc.trees[cand].items() if p != ".ssds/manifest.toml"}
    graph = {"edges": [(base, cand)], "fences": {f.sc.entries[n + 1]["absorption"]["fence"]["fence_commit"]}}

    def ancestry(a, b):
        return a == b or any(a == x and (b == y or b in graph["fences"]) for x, y in graph["edges"])

    w = lambda: Workflow(f.sc.derive(ancestry=ancestry))  # noqa: E731
    f.sc.admit(l6.human(Reports(w()).late_attention(n).id, "REJECT"))
    return f, n, w, graph


class ReCheck(unittest.TestCase):
    """The same-family re-check of ``cd8ba6cb`` (B1's untested repairs, B2)."""

    def test_a_late_plan_change_takes_its_late_decision(self):
        """``_fenced_change``'s late half: undecided pending, ``ACCEPT`` stands, ``REJECT`` dead (revision 86)."""

        expected = {None: "pending", "ACCEPT": "integrated", "REJECT": "dead"}
        for outcome, state in expected.items():
            f, n, w, graph = late_rejected_nonitem()
            (late,) = [o for o in w().obligations if o.kind == "COORDINATE" and "late" in o.target]
            _, change = f.decide(late, "AMEND", plan_change={"notes.txt": "reverted\n"})
            before = f.sc.head
            f.integrate(*change)
            m, mc = f.sc.position - 1, f.sc.head
            graph["edges"].append((before, mc))
            graph["fences"].add(f.sc.fence(m))
            f.sc.refused()
            f.sc.absorb({})
            f.sc.entries[-1]["obs"] = mc  # C_m lands late
            f.sc.head = mc
            if outcome is not None:
                f.sc.admit(l6.human(Reports(w()).late_attention(m).id, outcome))
            self.assertEqual(Reports(w())._fenced_change(m)[0], state, outcome)

    def test_the_hold_covers_any_integration_of_the_item(self):
        """R86's held route: ``n1`` fenced and re-applied, the item re-integrated at ``n2``, then ``C_n1`` late and
        rejected: the item routes ``COORDINATE:late-revert``, not drift's re-dispatch."""

        t = l6.Fenced()
        t.settle()
        t.decide_fence("ACCEPT")
        fence_head = t.f.sc.head
        x, cand2 = t.f.submit("# Records\nThe solver adapts, again.\n")
        t.f.review(x, cand2, "PASS")
        t.f.integrate(x, cand2)
        old = t.ancestry
        t.ancestry = lambda a, b: old(a, b) or (a == fence_head and b == cand2)
        t.go_late()
        t.decide_late("REJECT")
        self.assertEqual(t.route(), "COORDINATE:late-revert")

    def test_an_overtaken_unfenced_plan_change_does_not_answer_the_revert(self):
        """B2 (R87's reading): an ``OVERTAKEN`` change never landed, so the revert it would perform stays owed, and
        the coordination is ready for another ``AMEND`` (S2)."""

        f, n, w, graph = late_rejected_nonitem()
        (late,) = [o for o in w().obligations if o.kind == "COORDINATE" and "late" in o.target]
        _, change = f.decide(late, "AMEND", plan_change={"notes.txt": "reverted\n"})
        before_files = dict(f.sc.files)
        f.integrate(*change)
        f.sc.files = before_files  # a foreign push from before m: C_m never reached
        f.sc.absorb({"other.txt": "foreign\n"})
        self.assertIn(late.id, {o.id for o in w().obligations})
        # it can never be fenced (n is settled): ready again, not waiting forever (final same-family re-check S2)
        self.assertIsNone(Reports(w()).fence_coordination_state(late)[0])

    def test_undoes_holds_when_nothing_n_changed_still_exists(self):
        """B2 of the whole-delta check (revision 86): R86's "each unit n changed that still exists" is vacuous when
        none does, so the revert is not stranded."""

        from unittest import mock

        f, n, w, _ = late_rejected_nonitem()
        reports = Reports(w())
        with mock.patch.object(Reports, "_units_changed", lambda self, n: {"gone.unit": "sha256:" + "0" * 64}):
            self.assertTrue(reports._undoes(n, w().s.n))


from ssds.derivation.publication import Publication,publication_at

class NarrowReCheck(unittest.TestCase):
    """Codex's narrow re-check of ``cd8ba6cb`` (M1, M2 and its closure checks; revision 87), committed from
    ``/tmp/claude-1000/codex-l6re3/probes/test_additional.py``."""

    def test_M1_completed_reapplication_stands_when_ancestor_lands_late(self):
        f,o,o2=initial_reapply()
        m=next(e.position for e in f.sc.derive().s.h.chain.entries if e.digest==o2.target['reapply'])
        mc=f.sc.entries[m]['admission']['admitted_commit'];mb=f.sc.entries[m]['admission']['base_commit']
        fc=f.sc.entries[m+1]['absorption']['fence']['fence_commit']
        records,change=amend_records(f,o2,{'plans/work.md':document_item(budget=2)},'finish')
        f.sc.admit(*records);f.integrate(*change);p=f.sc.position-1
        self.assertEqual(Reports(f.w()).fence_coordination_state(o)[0],'answered')
        f.sc.observe(mc)
        anc=lambda a,b:a==b or (a==mb and b in (mc,fc))
        w=Workflow(f.sc.derive(ancestry=anc));r=Reports(w)
        self.assertIn(m,r._late);self.assertNotIn(p,w.s.fences)
        self.assertEqual(r.fence_coordination_state(o2)[0],'answered')
        self.assertEqual(r.fence_coordination_state(o)[0],'answered','I10: completed reapplication remains an independent standing change')

    def test_M2_retired_event_binding_preserves_admission_plan(self):
        t=l6.Fenced();t.settle();t.go_late();f=t.f
        f.sc.integrate({'plans/work.md':document_item(prose='Revert solver notes.\n')},PRINCIPAL,'prior-r2')
        t.decide_late('REJECT');o=t.coordination('late')
        self.assertEqual(o.plan,'plan.work')
        records,change=amend_records(f,o,{'plans/work.md':document_item(prose='Revert solver notes with a new plan.\n')},'after-r2')
        f.sc.admit(*records)
        self.assertIsNone(t.coordination('late'))
        f.integrate(*change);m=f.sc.position-1
        self.assertEqual(Reports(t.w())._admission_plan(m),'plan.work','R91: the admission retains the bound obligations plan even after its answer')

    def test_cache_call_order_is_invariant(self):
        for setup in ['late','reapply']:
            if setup=='late':
                t=l6.Fenced();t.settle();t.go_late();t.decide_late('REJECT');derive=t.w
            else:
                f,o,o2=initial_reapply();derive=f.w
            expected=None
            for order in ['early','normal','index']:
                with self.subTest(setup=setup,order=order):
                    w=derive();r=Reports(w)
                    if order=='early':r._fence_coordinations()
                    if order=='index':w.binding_index()
                    value=(w.obligations,w.decision_attentions(),w.unsettled_fences())
                    cached=r._fence_coordinations()
                    del w.__dict__['_fence_coordinations']
                    self.assertEqual(r._fence_coordinations(),cached)
                    if expected is None:expected=value
                    self.assertEqual(value,expected)

    def test_older_late_integration_holds_the_item_route(self):
        t=l6.Fenced();t.settle();t.decide_fence('ACCEPT')
        x,c=t.f.submit('# Records\nReapplied with another wording.\n')
        t.f.review(x,c,'PASS');t.f.integrate(x,c)
        p=t.f.sc.position-1
        t.go_late();t.decide_late('REJECT')
        self.assertNotEqual(t.n,p)
        self.assertEqual(t.w().items.all[0].latest_integrated.integrated,p)
        self.assertEqual(t.route(),'COORDINATE:late-revert')

    def test_publication_cache_is_bounded_by_position_and_history(self):
        t=l6.Fenced();t.settle();k=t.w().s.n;t.go_late();w=t.w();h=w.s.h
        head=publication_at(h,w.s.n);old=publication_at(h,k)
        self.assertIsNot(head,old)
        self.assertNotIn(t.n,old.late);self.assertIn(t.n,head.late)
        self.assertIs(head,publication_at(h,w.s.n))
        self.assertIsNot(head,publication_at(t.w().s.h,w.s.n))
        for pos in (k,w.s.n):
            direct=Publication(h,pos);cached=publication_at(h,pos)
            self.assertEqual((direct.classes,direct.late,direct.violations),(cached.classes,cached.late,cached.violations))

    def test_absent_changed_units_are_vacuous_but_require_integrated_amend(self):
        from tests.ssds.test_routes import Flow
        from tests.ssds.test_gate_lift_l4c import head_manifest
        f=Flow(budget=1);f.iterate_adverse()
        decision=next(o for o in f.item().route.decisions if o.target.get('condition')=='budget-spent')
        base=f.sc.head
        records,change=amend_records(f,decision,{'records.md':'# Records\nA non-item change.\n'},'initial-change')
        f.sc.admit(*records);f.integrate(*change);n=f.sc.position-1;cand=f.sc.head
        fence=f.sc.fence(n);f.sc.refused()
        f.sc.observe(cand)
        f.sc.files={p:e.data.decode() for p,e in f.sc.trees[cand].items() if p!='.ssds/manifest.toml'}
        anc=lambda a,b:a==b or (a==base and b in (cand,fence))
        derive=lambda:Workflow(f.sc.derive(ancestry=anc))
        f.sc.admit(l6.human(Reports(derive()).late_attention(n).id,'REJECT'))
        o=next(x for x in coordinations(derive()) if 'late' in x.target)
        manifest=f.sc.manifest.rsplit('[[unit]]',1)[0]
        assert 'id = \"records\"' not in manifest
        head_manifest(f.sc,manifest)
        self.assertIn(o.id,{x.id for x in coordinations(derive())})
        records,change=amend_records(f,o,{'plans/work.md':document_item(budget=2)},'vacuous')
        f.sc.admit(*records)
        self.assertEqual(Reports(derive()).fence_coordination_state(o)[0],'pending')
        f.integrate(*change);m=f.sc.position-1;r=Reports(derive())
        self.assertTrue(r._units_changed(n))
        self.assertFalse(any(u in r.s.h.view(m-1).structure.units for u in r._units_changed(n)))
        self.assertTrue(r._undoes(n,m));self.assertEqual(r.fence_coordination_state(o)[0],'answered')


class FinalReCheck(unittest.TestCase):
    """Codex's final narrow re-check of ``9c5cb1ed`` (revision 88), committed from
    ``/tmp/claude-1000/codex-l6re4/probes/test_revision87.py``."""

    def test_accepted_late_change_counts_while_its_separate_reapplication_is_unfinished(self):
        """I10 keeps an accepted late ``C_m``; R91 counts the standing integrated AMEND, while the independent
        re-application stays owed."""

        f, parent, child = initial_reapply()
        m = next(e.position for e in f.sc.derive().s.h.chain.entries if e.digest == child.target["reapply"])
        body = f.sc.entries[m]["admission"]
        mc, mb = body["admitted_commit"], body["base_commit"]
        fc = f.sc.entries[m + 1]["absorption"]["fence"]["fence_commit"]
        f.sc.observe(mc)
        ancestry = lambda a, b: a == b or (a == mb and b in (mc, fc))  # noqa: E731
        derive = lambda: Workflow(f.sc.derive(ancestry=ancestry))  # noqa: E731
        r = Reports(derive())
        self.assertIn(m, r._late)
        self.assertEqual(r.fence_answer(m), "ACCEPT")
        f.sc.admit(l6.human(r.late_attention(m).id, "ACCEPT"))
        r = Reports(derive())
        self.assertEqual(r.late_answer(m), "ACCEPT")
        self.assertIn(child.id, {o.id for o in derive().obligations})
        self.assertEqual(r.fence_coordination_state(parent)[0], "answered")


    def test_an_accepted_late_change_answers_the_revert_while_its_reapplication_is_pending(self):
        """S1 (same family's final re-check): a non-item revert's AMEND change m is fenced and re-applied
        (fence ACCEPT), then C_m lands late and is accepted: the revert is answered by m itself (I10)."""

        f, n, w, graph = late_rejected_nonitem()
        (late,) = [o for o in w().obligations if o.kind == "COORDINATE" and "late" in o.target]
        _, change = f.decide(late, "AMEND", plan_change={"notes.txt": "reverted\n"})
        before = f.sc.head
        f.integrate(*change)
        m, mc = f.sc.position - 1, f.sc.head
        graph["edges"].append((before, mc))
        graph["fences"].add(f.sc.fence(m))
        f.sc.refused()
        f.sc.admit(l6.human(Reports(w()).fence_attention(m).id, "ACCEPT"))
        f.sc.observe(mc)  # C_m lands late
        f.sc.admit(l6.human(Reports(w()).late_attention(m).id, "ACCEPT"))
        self.assertNotIn(late.id, {o.id for o in w().obligations}, "m's revert is in the product")


def revert_amend(f, w, graph, late, files):
    """The principal's ``AMEND`` naming ``late``, integrated: (m, C_m, B_m)."""

    _, change = f.decide(late, "AMEND", plan_change=files)
    before = f.sc.head
    f.integrate(*change)
    m, mc = f.sc.position - 1, f.sc.head
    graph["edges"].append((before, mc))
    return m, mc, before


class Revision89(unittest.TestCase):
    """The narrow re-checks of revision 88 (``05b7ecad``; revision 89): Codex's M1 (from
    ``/tmp/claude-1000/codex-l6re5/probes/test_compositions.py``) and the same family's B1-B3 (from
    ``/tmp/claude-1000/samefam-l6re6/probes/``). An AMEND's change keeps every position where it stands, for the
    consuming coordination's own predicate; an ``OVERTAKEN`` unfenced change is dead only once settled."""

    def test_M1_a_qualifying_reapplication_answers_beside_an_accepted_late_original(self):
        """m (fenced, re-applied) does not undo n; its re-application p does; a merge then makes m late and its late
        decision is ``ACCEPT``: p still answers the revert (each choice of one position lost the other)."""

        f, n, w, g = late_rejected_nonitem()
        (parent,) = [o for o in coordinations(w()) if "late" in o.target]
        m, mc, _ = revert_amend(f, w, g, parent, {"plans/work.md": document_item(budget=2)})
        g["fences"].add(f.sc.fence(m))
        f.sc.refused()
        f.sc.admit(l6.human(Reports(w()).fence_attention(m).id, "ACCEPT"))
        (child,) = [o for o in coordinations(w()) if o.target.get("reapply") == w().s.h.chain.entries[m].digest]
        p, pc, _ = revert_amend(f, w, g, child, {"plans/work.md": document_item(budget=2), "notes.txt": "reverted\n"})
        f.sc.refused()
        r = Reports(w())
        self.assertFalse(r._undoes(n, m))
        self.assertTrue(r._undoes(n, p))
        self.assertEqual(r.fence_coordination_state(parent)[0], "answered")
        merged = "d" * 40
        f.sc.trees[merged] = f.sc.trees[pc]
        g["edges"].extend([(mc, merged), (pc, merged)])
        f.sc.observe(merged)
        f.sc.admit(l6.human(Reports(w()).late_attention(m).id, "ACCEPT"))
        r = Reports(w())
        self.assertEqual(r.late_answer(m), "ACCEPT")
        self.assertEqual(r._fenced_change(m)[:2], ("integrated", frozenset({m, p})))
        self.assertEqual(r.fence_coordination_state(child)[0], "answered")
        self.assertEqual(r.fence_coordination_state(parent)[0], "answered")
        self.assertNotIn(parent.id, {o.id for o in w().obligations})

    def test_B1_an_unsettled_overtaken_change_waits_for_its_fence(self):
        """R77 lets a plain absorption observing ``B_m`` (and refused requests) precede m's fence: m is
        ``OVERTAKEN`` but unsettled and still fenceable, so the revert waits (R86: no second task), before and after
        the fence lands."""

        f, n, w, g = late_rejected_nonitem()
        (late,) = [o for o in coordinations(w()) if "late" in o.target]
        before_files = dict(f.sc.files)
        m, mc, before = revert_amend(f, w, g, late, {"notes.txt": "reverted\n"})
        f.sc.head, f.sc.files = before, before_files
        f.sc.observe(before)
        f.sc.refused()
        r = Reports(w())
        self.assertEqual(publication_at(r.s.h, r.s.n).classes[m], "OVERTAKEN")
        self.assertNotIn(m, r.s.fences)
        self.assertFalse(r.s.settled(m))
        self.assertEqual(r.fence_coordination_state(late)[0], "pending")
        self.assertIn("awaiting the plan change", w().readiness(late).waiting_on[0])
        g["fences"].add(f.sc.fence(m))
        r = Reports(w())
        self.assertIn(m, r.s.fences)
        self.assertEqual(r.fence_coordination_state(late)[0], "pending")

    def test_B2_a_completed_faithful_reapplication_after_an_accepted_late_original(self):
        """S1's own scenario: m (the revert) is fenced and accepted, C_m lands late and is accepted, then the
        re-application p re-submits the same change: the revert stays answered (m stands, I10) and so does the
        re-application's coordination."""

        f, n, w, g = late_rejected_nonitem()
        (late,) = [o for o in coordinations(w()) if "late" in o.target]
        m, mc, _ = revert_amend(f, w, g, late, {"notes.txt": "reverted\n"})
        g["fences"].add(f.sc.fence(m))
        f.sc.refused()
        f.sc.admit(l6.human(Reports(w()).fence_attention(m).id, "ACCEPT"))
        f.sc.observe(mc)
        f.sc.files = {p: e.data.decode() for p, e in f.sc.trees[mc].items() if p != ".ssds/manifest.toml"}
        f.sc.admit(l6.human(Reports(w()).late_attention(m).id, "ACCEPT"))
        (child,) = [o for o in coordinations(w()) if "reapply" in o.target]
        p, _, _ = revert_amend(f, w, g, child, {"notes.txt": "reverted\n"})
        r = Reports(w())
        self.assertEqual(r._fenced_change(m)[:2], ("integrated", frozenset({m, p})))
        self.assertEqual(r.fence_coordination_state(late)[0], "answered")
        self.assertEqual(r.fence_coordination_state(child)[0], "answered")
        self.assertEqual(coordinations(w()), [])

    def test_B3_a_settled_overtaken_change_follows_its_late_decision(self):
        """S2's settled ``OVERTAKEN`` change reads dead (the revert ready again) until C_m lands late: undecided it
        waits, ``ACCEPT`` answers the revert, ``REJECT`` keeps it owed and owes m's own revert."""

        expected = {None: "pending", "ACCEPT": "answered", "REJECT": None}
        for outcome, state in expected.items():
            with self.subTest(outcome=outcome):
                f, n, w, g = late_rejected_nonitem()
                (late,) = [o for o in coordinations(w()) if "late" in o.target]
                before_files = dict(f.sc.files)
                m, mc, _ = revert_amend(f, w, g, late, {"notes.txt": "reverted\n"})
                f.sc.files = before_files
                f.sc.absorb({"other.txt": "foreign\n"})
                r = Reports(w())
                self.assertTrue(r.s.settled(m))
                self.assertIsNone(r.fence_coordination_state(late)[0])
                f.sc.observe(mc)
                if outcome is not None:
                    f.sc.admit(l6.human(Reports(w()).late_attention(m).id, outcome))
                r = Reports(w())
                self.assertIn(m, r._late)
                self.assertEqual(r.fence_coordination_state(late)[0], state)
                owed = sorted(w().items.entry_positions[o.target["late"]] for o in coordinations(w()))
                self.assertEqual(owed, [] if outcome == "ACCEPT" else [n, m] if outcome == "REJECT" else [n])


    def test_every_completed_reapplication_stands(self):
        """The union over re-applications (the check of revision 89, its B1): m does not undo n; its re-application
        p1 does not either and dies (settled ``OVERTAKEN``); p2 does and answers the revert. A merge keeping p2's tree
        then makes p1 late and it is accepted: both stand, and the revert stays answered (choosing the first
        re-application only reopened it)."""

        f, n, w, g = late_rejected_nonitem()
        (late,) = [o for o in coordinations(w()) if "late" in o.target]
        m, mc, _ = revert_amend(f, w, g, late, {"plans/work.md": document_item(budget=2)})
        g["fences"].add(f.sc.fence(m))
        f.sc.refused()
        f.sc.admit(l6.human(Reports(w()).fence_attention(m).id, "ACCEPT"))
        (child,) = [o for o in coordinations(w()) if o.target.get("reapply") == w().s.h.chain.entries[m].digest]
        before_files = dict(f.sc.files)
        p1, pc1, _ = revert_amend(f, w, g, child, {"plans/work.md": document_item(budget=2)})
        f.sc.files = before_files
        f.sc.absorb({"other.txt": "foreign\n"})
        self.assertIsNone(Reports(w()).fence_coordination_state(child)[0])
        p2, pc2, _ = revert_amend(f, w, g, child, {"plans/work.md": document_item(budget=2), "notes.txt": "reverted\n"})
        r = Reports(w())
        self.assertTrue(r._undoes(n, p2))
        self.assertFalse(r._undoes(n, p1))
        self.assertEqual(r.fence_coordination_state(late)[0], "answered")
        merged = "e" * 40
        f.sc.trees[merged] = f.sc.trees[pc2]
        g["edges"].extend([(pc1, merged), (pc2, merged)])
        f.sc.observe(merged)
        self.assertEqual(publication_at(Reports(w()).s.h, w().s.n).violations, ())
        f.sc.admit(l6.human(Reports(w()).late_attention(p1).id, "ACCEPT"))
        r = Reports(w())
        self.assertEqual(r._fenced_change(m)[:2], ("integrated", frozenset({p1, p2})))
        self.assertEqual(r.fence_coordination_state(late)[0], "answered")
        self.assertNotIn(late.id, {o.id for o in w().obligations})


def fenced_reapplied_revert():
    """A non-item revert's ``AMEND`` change m that does not undo n, fenced and accepted: (flow, n, reader, ancestry
    graph, the revert, m, C_m, m's re-apply coordination)."""

    f, n, w, g = late_rejected_nonitem()
    (late,) = [o for o in coordinations(w()) if "late" in o.target]
    m, mc, _ = revert_amend(f, w, g, late, {"plans/work.md": document_item(budget=2)})
    g["fences"].add(f.sc.fence(m))
    f.sc.refused()
    f.sc.admit(l6.human(Reports(w()).fence_attention(m).id, "ACCEPT"))
    (child,) = [o for o in coordinations(w()) if o.target.get("reapply") == w().s.h.chain.entries[m].digest]
    return f, n, w, g, late, m, mc, child


class Revision91(unittest.TestCase):
    """Codex's check of revision 89 (``0ed088d2``; revision 91), committed from
    ``/tmp/claude-1000/codex-l6re6/probes/test_consolidation.py``: standing positions that do not undo n must not hide a
    re-application still in flight (R86's wait: no second task while it is pending). Pre-existing at ``05b7ecad``."""

    def test_a_nonqualifying_late_original_keeps_the_pending_wait(self):
        f, n, w, g, late, m, mc, child = fenced_reapplied_revert()
        f.decide(child, "AMEND", plan_change={"notes.txt": "reverted\n"})  # admitted, not integrated: pending
        f.sc.observe(mc)
        f.sc.admit(l6.human(Reports(w()).late_attention(m).id, "ACCEPT"))
        r = Reports(w())
        self.assertFalse(r._undoes(n, m))
        self.assertEqual(r._amends(child.id)[0][1], "pending")
        self.assertEqual(r._fenced_change(m), ("integrated", frozenset({m}), True))
        self.assertEqual(r.fence_coordination_state(late)[0], "pending")
        self.assertIn("awaiting the plan change", w().readiness(late).waiting_on[0])

    def test_a_nonqualifying_completed_sibling_keeps_the_pending_wait(self):
        f, n, w, g, late, m, mc, child = fenced_reapplied_revert()
        before_files = dict(f.sc.files)
        p1, pc1, _ = revert_amend(f, w, g, child, {"plans/work.md": document_item(budget=2)})
        f.sc.files = before_files
        f.sc.absorb({"other.txt": "foreign\n"})  # p1 settled OVERTAKEN: dead
        f.decide(child, "AMEND", plan_change={"plans/work.md": document_item(budget=2), "notes.txt": "reverted\n"})
        f.sc.observe(pc1)
        f.sc.admit(l6.human(Reports(w()).late_attention(p1).id, "ACCEPT"))
        r = Reports(w())
        self.assertEqual(publication_at(r.s.h, r.s.n).violations, ())
        self.assertFalse(r._undoes(n, p1))
        self.assertEqual([state for _, state, _, _ in r._amends(child.id)], ["integrated", "pending"])
        self.assertEqual(r.fence_coordination_state(child)[0], "answered")
        self.assertEqual(r.fence_coordination_state(late)[0], "pending")
        self.assertIn("awaiting the plan change", w().readiness(late).waiting_on[0])


if __name__ == "__main__":
    unittest.main()
