"""L9g round 2 (governing SSDP 7.2.1): the newly buildable PG12-Q legs of the hand-back draft
(``workplans/active/SSDS-8.0-G2-L9G-3-4-HAND-BACK-DRAFT.md`` §2.1, §3.3, §6.1), test code only.

- **R-NB2, R-NB3, R-NB4** (``RoundTwoReplay``): Q16 RP trajectories through the harness of
  ``test_gate_lift_l9g_group7`` (Account table ``Q07-Q16-CORE-AND-RP.md`` §C, imported and run as it is: every recorded
  ``ADMISSION`` request and every lifecycle attempt, admitted or refused, re-decided at its own head; ``rp`` equal for a
  cold history, a history resumed at every named prefix and a second cold history; plus each row's literal values) for
  7b-iv T8's D1/D2 second cutover through a passing gate (RP-f22's blocked leg), 7b-iii T9/T17/T18's D1/D2 unit exits
  (RP-79a's blocked leg) and RP-362's positive gate decision on the F-GATE fixture activated to schema 2.
- **R-NB6** (``HumanCarrierBranches``): the human carrier on ``icommit``'s empty branch, and a probe of the carrier lane
  on an activated schema-2 ``/4`` ledger (SD-261's ``missing_records`` slot).
- **i RN1** (``AlreadyAtHead``): 7b-i's S-16 already-at-head path with the actual token observed.

Every history is built through the real owners on signed scratch ledgers below TMPDIR (Dispatcher issue keys,
Admission, its lifecycle gate and publisher); fixtures are the passing cells' own, never edited or relabelled. No
ledger entry, accepted state, predicate or obligation is seeded. No real ledger, SSDS home or governed product
repository is touched (F1). Where a cell pins observed behaviour rather than an owner's literal, its docstring says so.
"""

from __future__ import annotations

import unittest
from contextlib import contextmanager

from ssds.derivation import F, T

from . import test_gate_lift_l9g_group7 as g7
from .test_phase_g_7a_schema import LEGACY, NATIVE


# -- R-NB2: RP-f22's D1/D2 second cutover through a passing gate (7b-iv T8) --------------------------------------------


def rp_f22_gated(t, domain):
    """RP-f22's blocked leg, now built (hand-back R-NB2): the sequence of ``test_phase_g_7biv_recutover::GateBound::
    positive`` (7b-iv T8, D1/D2 second cutover through a passing gate on schema-2 ``/4``) under the Q16 harness. Each
    cutover's ordinary gate is decided in its own run; ``k1`` NATIVE, ``kb`` LEGACY, ``k2`` NATIVE again with
    ``bind(accepted2) = k2``. Literal values: T8's (mode and tenure at ``k1``, ``kb``, ``k2``; ``acceptances == [j2]``;
    ``eligible_gate_decisions`` the run's own gate). Added by the RP rule: re-decision of every stored request and
    lifecycle attempt (the schema migration, both cutover records and the rollback among them), and membership,
    asserted equal cold, from every named prefix and second cold."""

    from ._gate_consumers import acceptance_task
    from ._gate_decisions import gated_recut
    from ._recutover_fixture import fixture
    from ._scenario import on_record

    with g7.built(t, fixture(gated_recut(domain))) as run:
        f = run.f
        run.mark("activated")

        def cutover(item, n):
            if item == "item":
                f.changed_cutover(item, {"pkg/a.py": "a = 2\n"})
            else:
                f.assessed_carrier(item, {"pkg/a.py": "a = 2\n"})  # its result precedes the record, in the earlier run
                f.cutover(f.cutover_record())
            run.mark(f"c{n}")
            t.assertEqual(f.gate(), (F, "OPEN"))
            revising = f.covering_review()
            run.mark(f"revising{n}")
            gate = f.admitted(f.decide())
            run.mark(f"gate{n}")
            t.assertEqual(f.gate(), (T, "DISCHARGED"))
            acceptance_task(f, "s1", frame=f.x)
            accepted = f.acceptance("s1", frame=f.frame(), basis=[on_record(revising["id"], mode="standing")])
            run.mark(f"j{n}")
            f.review()
            run.mark(f"review{n}")
            return revising, gate, accepted, f.o.id

        _, gate1, accepted1, o1 = cutover("item", 1)
        k1 = f.publish_change()
        t.assertEqual(run.mark("k1"), k1)
        kb = f.rollback()
        t.assertEqual(run.mark("kb"), kb)
        revising2, gate2, accepted2, o2 = cutover("again", 2)
        t.assertEqual(gate2["target"]["subject"], gate1["target"]["subject"], "the restored triple")
        t.assertEqual(f.frame_workflow().d.eligible_gate_decisions("s1", "ordinary"), [gate2["id"]])
        k2 = f.publish_change()
        t.assertEqual(run.mark("k2"), k2)
        d = f.derive()
        t.assertEqual((d.s.mode_spec("s1"), d.s.tenure("s1"), d.valid("s1")), (NATIVE, k2, T))
        t.assertEqual(d.acceptances("s1"), [accepted2["id"]])
        t.assertEqual(d.eligible_gate_decisions("s1", "ordinary"), [gate2["id"]])
        cold = run.replay(witnesses=(accepted1["id"], accepted2["id"]), items=(o1, o2), refused=0)
        t.assertEqual((g7.mode_tenure(cold, k1), g7.mode_tenure(cold, kb), g7.mode_tenure(cold, k2)),
                      ((NATIVE, k1), (LEGACY, kb), (NATIVE, k2)))
        t.assertEqual(cold[k1][0][0][4], (accepted1["id"],))
        t.assertEqual(cold[k2][0][0][4], (accepted2["id"],))
        t.assertEqual(cold[k1][0][0][5], (True, False), "j1 binds k1; j2 is not yet admitted")
        t.assertEqual(cold[k2][0][0][5], (False, True), "only j2 binds k2 (§7.6)")
        t.assertEqual(g7.membership(cold, k2), g7.membership(cold, kb), "a whole-subject round trip moves no unit")


# -- R-NB3: RP-79a's D1/D2 unit exits (7b-iii T9/T17/T18) ----------------------------------------------------------------


def rp_79a_gated(t, domain):
    """RP-79a's blocked leg, now built (hand-back R-NB3): the sequence of ``test_phase_g_7biii_unit::GateBound::
    positive`` (7b-iii T9/T17/T18, a D1/D2 unit exit through a passing gate on schema-2 ``/4``, A19) under the Q16
    harness, with RP-79a's refused attempts made before the eligible record (as ``rp_unit_exit``): an ``ADMITTED``
    declaration and a foreign transformation (``ENACTMENT_FRAME``), a target of UNGOVERNED and a record without a
    baseline (``ENACTMENT_ROLLBACK``). The integration attempted before any record is refused ``STRUCT_MODE_MIXED``
    (B9-G11, "a gate cannot authorize the exit") and re-decided too. That attempt precedes ``REVIEW(X)``, so beside
    the merit code it carries the review's own ``OBLIGATION_PREDICATE_UNMET`` (``engine.review_codes``), an
    independent non-merit wait (F35): X stays pending and takes the later record. (``GateBound::positive`` now
    reviews first, so its no-record attempt is refused on merit and ends X: F-RP79B.) Literal values: the
    positive's (``u`` moves to ``s4`` at ``k``; ``s3`` and ``s4`` tenures start at ``k``; the residual acceptance
    binds ``s3``'s tenure; the native gate is the eligible one), and ``u``/``p`` in ``s3`` at ``k-1`` and ``s4`` at
    ``k``."""

    from ._a18_fixture import Investigation
    from ._gate_consumers import acceptance_task, legacy_work_gate, lint_clean, schema_two
    from ._rollback_fixture import UNGOVERNED as UNGOVERNED_TARGET, fixture
    from ._scenario import on_record
    from ._unit_rollback_fixture import gated
    from ssds.ledger.read import with_id

    with g7.built(t, fixture(schema_two(lint_clean(gated(domain)), "s3"))) as run:
        f = run.f
        t.assertTrue(f.w().issuable("plan.work.item"))
        old_t = f.acceptance("s4", legacy=True)
        run.mark("l0")
        f.exit_carrier(accept=False)
        run.mark("E1")
        early = g7.integrate_attempt(run, "no-record")
        t.assertEqual((early.decision, early.reasons), ("REJECT", ("OBLIGATION_PREDICATE_UNMET", "STRUCT_MODE_MIXED")))
        t.assertEqual(f.due().unmet, ("review",), "the unreviewed carrier waits on its review, not on the record")
        t.assertIsNotNone(f.w().items.of(f.o.id).pending)
        attempts = [("A1", "ENACTMENT_FRAME", lambda: f.cutover(f.unit_rollback_record(declaration="ADMITTED"))),
                    ("A2", "ENACTMENT_FRAME", lambda: f.cutover(f.unit_rollback_record(
                        declaration={"transformation": "sha256:" + "e" * 64}))),
                    ("A3", "ENACTMENT_ROLLBACK", lambda: f.cutover(f.unit_rollback_record(target=UNGOVERNED_TARGET))),
                    ("A4", "ENACTMENT_ROLLBACK", lambda: f.cutover(with_id({
                        **f.unit_rollback_record(), "fields": {"unit": "p", "from": NATIVE, "to": LEGACY}})))]
        for name, pattern, call in attempts:
            run.refused(name, pattern, call)
            t.assertEqual(f.state().view.structure.subj("u"), "s3")
        f.cutover(f.unit_rollback_record())
        run.mark("E2")
        Investigation.reading(f, Investigation.request_reading(f))
        run.mark("reading")
        gate = f.admitted(f.decide())
        run.mark("gate")
        t.assertEqual(f.gate(), (T, "DISCHARGED"))
        acceptance_task(f, "s3", frame=f.x)
        f.residual = f.acceptance("s3", frame=f.frame(), basis=[on_record(f.result["id"], mode="standing")])
        run.mark("residual")
        f.review()
        run.mark("E3")
        work = legacy_work_gate(f, "s4")
        run.mark("work-gate")
        t.assertEqual(f.due().unmet, ())
        k = f.integrate()
        t.assertEqual(run.mark("E4"), k)
        d = f.derive()
        t.assertEqual(d.s.view.structure.subj("u"), "s4")
        t.assertEqual((d.s.tenure("s3"), d.s.tenure("s4")), (k, k))
        t.assertEqual((d.acceptances("s3"), d.valid("s3")), ([f.residual["id"]], T))
        t.assertEqual(d.eligible_gate_decisions("s3", "ordinary"), [gate["id"]])
        cold = run.replay(subjects=("s3", "s4"), witnesses=(old_t["id"], f.residual["id"], work["id"]),
                          items=(f.o.id,), refused=len(attempts))
        t.assertEqual((g7.subj_pu(cold, k - 1), g7.subj_pu(cold, k)), (("s3", "s3"), ("s4", "s4")))
        t.assertEqual((g7.mode_tenure(cold, k, 0), g7.mode_tenure(cold, k, 1)),
                      ((NATIVE, k), (dict(LEGACY), k)))
        t.assertEqual(cold[k][0][0][4], (f.residual["id"],))
        t.assertEqual(cold[k][0][0][5], (False, True, False), "the residual acceptance binds s3's tenure at k")


# -- R-NB4: RP-362's positive gate decision on the activated F-GATE fixture -------------------------------------------


def f_gate():
    """F-GATE as a class: ``test_phase_g_7bi_consumers.native_fixture("D2", gates=True)``'s ``Signed`` (that helper
    yields an instance, so its four lines are restated here, unchanged), for ``_gate_consumers.schema_two``."""

    from ._cutover4_dispatch_fixture import Cutover4DispatchFixture

    class Signed(Cutover4DispatchFixture):
        DOMAIN = "D2"
        GATES = ("ordinary",)

        def extra_policy(self):
            return super().extra_policy() + 'reconstruction_minimum = "OPAQUE"\n'
    return Signed


def rp_362_positive(t):
    """RP-362's blocked positive gate decision, now built (hand-back R-NB4): F-GATE activated to schema 2
    (``_gate_consumers.schema_two``, slice 2b), then RP-362's E1-E6 (``test_phase_g_7bi_consumers.assessed``'s steps,
    each prefix named), then
    the gate decided through the production composition (A18's reading request, ``Decisions.decide``: prepared,
    shown, signed by the holder, admitted). Literal values: before the decision the ``GATE`` obligation is OPEN with
    gate term F; after it the gate term is T and the obligation DISCHARGED; the obligation (id, kind, target, holder,
    readiness, waiting) and the 7a ``normalized`` obligations are equal from scratch, from every named checkpoint and on
    another home whose Dispatcher journal is empty, contradictory or unreadable (``rp_362``'s variants). The reissued
    cutover task stays UNEXECUTED at the Dispatcher owner (``reissues`` issues none)."""

    import shutil
    from dataclasses import replace

    from ssds.derivation.history import History
    from ssds.dispatcher.journal import Journal
    from ssds.dispatcher.requests import reissues
    from ssds.ledger.read import read_chain
    from ._a18_fixture import Investigation
    from ._gate_consumers import schema_two
    from ._scenario import on_record

    def make():
        from contextlib import contextmanager

        @contextmanager
        def made():
            f = schema_two(f_gate())("runTest")
            try:
                f.setUp()
                yield f
            finally:
                f.doCleanups()
        return made()

    with g7.built(t, make()) as run:
        f = run.f
        run.mark("activated")
        # RP-362's E1-E6, ``test_phase_g_7bi_consumers.assessed``'s steps, each prefix named (the check's N4)
        f.prepare_assessed()
        run.mark("E1")
        f.cutover()
        run.mark("E2")
        _, issued_review, _ = f.dispatch()
        run.mark("E3")
        revising = f.revising_result(issued_review)
        t.assertIn(revising["id"], f.admit(f.signed(issued_review, [revising])).admitted)
        run.mark("E4")
        f.acceptance("s1", frame=f.frame(), basis=[on_record(revising["id"], mode="standing")])
        run.mark("E5")
        f.review()
        run.mark("E6")

        target = f.gate_target()

        def gate(w):
            """The required gate's obligation (``Workflow.required_gate``, as ``Decisions.gate`` reads it): once
            decided it is no longer among ``of_kind("GATE")``'s open work, so it is named by its target."""
            o = w.required_gate(target)
            r = w.readiness(o)
            return (o.id, o.kind, o.target_json, o.holder, r.state, r.waiting_on, w.discharge(o))

        w0 = f.frame_workflow()
        before = gate(w0)
        t.assertEqual([o.id for o in w0.of_kind("GATE")], [before[0]], "RP-362's literal GATE obligation")
        t.assertEqual((before[1], before[6]), ("GATE", "OPEN"))
        t.assertEqual(f.gate()[0], F)
        Investigation.reading(f, Investigation.request_reading(f))
        run.mark("reading")
        decision = f.admitted(f.decide())
        run.mark("decided")
        t.assertEqual(f.gate(), (T, "DISCHARGED"))
        after = f.frame_workflow()
        here = (gate(after), g7.g7a_replay.normalized(after))
        t.assertEqual((here[0][0], here[0][6]), (before[0], "DISCHARGED"), "the same GATE obligation, discharged")
        t.assertEqual(after.of_kind("GATE"), [], "no open GATE work after the decision")
        t.assertEqual(after.d.eligible_gate_decisions("s1", "ordinary"), [decision["id"]])
        host = f.root / "other-host"
        shutil.copytree(f.home.root, host)
        other = replace(f.admission, home=type(f.home)(host))
        journal = Journal(other.home, "demo")
        journal.path.unlink()
        issued = f.issued[-1]
        for state in ("empty", "contradictory", "unavailable"):
            with t.subTest(journal=state):
                if journal.path.exists():
                    journal.path.unlink()
                if state == "contradictory":
                    journal.intent(issued.envelope["task_id"], "contradictory-obligation", 0, "sha256:" + "a" * 64)
                    journal.finished(issued.envelope["task_id"])
                    journal.intent("journal-only-task", "journal-only-obligation", 0, "sha256:" + "b" * 64)
                    journal.handed("journal-only-task")
                elif state == "unavailable":
                    journal.path.mkdir(mode=0o700)
                try:
                    h = History(other.chain(), f.trees, ancestry=f.graph, parents=other.parents)
                    w = f.frame_workflow(h)
                    t.assertEqual((gate(w), g7.g7a_replay.normalized(w)), here)
                finally:
                    if state == "unavailable":
                        journal.path.rmdir()
        chain = read_chain(f.ledger, "demo")
        held = f.admission.qualification(chain)
        t.assertEqual(reissues(chain, f.trees, held, f.graph, f.admission.parents), [],
                      "the real path issues no reissued cutover task: that leg stays UNEXECUTED")
        cold = run.replay(items=(f.o.id,), refused=0)
        t.assertEqual(len(cold), chain.readable_through + 1)
        for p in sorted(set(run.prefixes.values()) | {chain.readable_through}):
            with t.subTest(gate_checkpoint=p):
                g7.l9d.discard_caches()
                saved = run.history(chain).checkpoint(p)
                g7.l9d.discard_caches()
                w = f.frame_workflow(run.history(chain, saved))
                t.assertEqual((gate(w), g7.g7a_replay.normalized(w)), here)


class RoundTwoReplay(unittest.TestCase):
    """Q16 RP rows for the legs the hand-back lists as newly buildable (R-NB2 to R-NB4), one test per row, each a
    ``subTest`` per domain. Rows and literal values: Account table ``Q07-Q16-CORE-AND-RP.md`` §C/§D (RP-f22, RP-79a,
    RP-362); the positive sequences are the passing 7b cells', run unchanged under the two spies."""

    maxDiff = None

    def test_rp_f22_d1_d2_second_cutover_through_a_passing_gate(self):
        for domain in ("D1", "D2"):
            with self.subTest(trajectory=f"RP-f22-{domain}"):
                rp_f22_gated(self, domain)

    def test_rp_79a_d1_d2_unit_exit_through_a_passing_gate(self):
        for domain in ("D1", "D2"):
            with self.subTest(trajectory=f"RP-79a-{domain}"):
                rp_79a_gated(self, domain)

    def test_rp_362_positive_gate_decision_on_schema_2(self):
        with self.subTest(trajectory="RP-362-gate"):
            rp_362_positive(self)


# -- R-NB6: the human carrier on the empty branch and on activated schema-2 /4 -------------------------------------------


def carrier_fields(t, f, decision, base, candidate):
    """The integrating entry's ``admitted_commit``/``integrates`` against the integration owner's
    ``frames.integration_fields`` for ``X = (base, candidate)`` at the entry's own ``base_commit`` (hand-back §2.1), in
    ``X``'s frame fixed at the head its integration merged onto (``frames.frame_of``), and
    ``human_carrier.admitted_carrier``'s reading of the same entry; returns the entry's admission section."""

    from ssds.derivation import transformation_of
    from ssds.derivation.frames import frame_of, integration_fields
    from ssds.derivation.human_carrier import admitted_carrier
    from ssds.ledger.read import transformation_id

    state = f.state()
    k = decision.position
    section = state.h.chain.entries[k].entry["admission"]
    x = transformation_of(state, transformation_id(base, candidate))
    t.assertIsNotNone(x, "X is submitted")
    fields, _ = integration_fields(frame_of(state, x), section["base_commit"])
    t.assertEqual((section["admitted_commit"], section["integrates"]),
                  (fields["admitted_commit"], fields["integrates"]), "final Y is integration_fields'")
    pair = admitted_carrier(state.h, k)
    t.assertIsNotNone(pair, "the carrier reads its own integration back")
    t.assertEqual(pair.transformation, section["integrates"])
    return section


def activate_at_head(t, f):
    """``SchemaTwo.activate`` for a composition whose integration head has moved past genesis: the same signed
    ``SCHEMA_MIGRATION`` lifecycle record (``to: 2``, the shipped declarations), observed at the fixture's own head
    through its own composition (``SchemaFixture.migrate`` observes ``baseline``, which this ledger left behind);
    then records are built at schema 2 (``_fixtures.RECORD_SCHEMA``), as ``activate`` does."""

    from dataclasses import replace
    from unittest import mock
    from ssds.ledger.evolution import active_schema, read_declarations
    from . import _fixtures
    from ._fixtures import record, sshsig

    admission = replace(f.composed(), lifecycle_kinds=frozenset({"SCHEMA_MIGRATION"}))
    rec = record("SCHEMA_MIGRATION", target=None, actor=f.human(), fields={"to": 2, "rules": read_declarations()})
    position = admission.admit_lifecycle(rec, sshsig(f.private, admission.lifecycle_message(rec)), f.head())
    t.assertEqual(f.entries()[-1].position, position)
    t.assertEqual(active_schema(f.entries()), 2)
    patch = mock.patch.object(_fixtures, "RECORD_SCHEMA", 2)
    patch.start()
    f.addCleanup(patch.stop)


class HumanCarrierBranches(unittest.TestCase):
    """R-NB6 (hand-back §2.1's two coverage limits; owner: the L8n carrier owner with 7b-0). Fixtures: L8n's
    ``HumanCarrierFixture`` (``/3``) and SD-264's ``human_class("ssds-rules/4")`` port, unchanged; schema 2 is activated
    by ``_gate_consumers.schema_two`` (the signed ``SCHEMA_MIGRATION`` lifecycle record). Either outcome of each probe
    is the receipt; the observed one is pinned and labelled as observed."""

    def test_empty_branch_human_carrier(self):
        """The empty branch, ``icommit(X, B_n)`` with ``merged == tree(B_n)`` (``C_n = B_n``): the carrier's plan change
        is already at the head, written byte-identically by a foreign push the publisher's procedure absorbed. The
        frame's branch is asserted ``"empty"`` before the request.

        Observed and pinned (R-NB6, round 2): the carrier is refused, so the empty-branch integration is not reached
        by the human carrier lane. Its AMEND is refused ``OBLIGATION_PLAN_CHANGE_MISSING`` (the AMEND needs its actual
        plan-unit change, R178's ``_carries_plan_change``; the write set is keyed on effect at the head, catalogue §1.2,
        and on the empty branch nothing differs from the head), so no transformation is submitted and the request
        reason is ``REF_TRANSFORMATION``. Nothing is enacted: neither record admitted, ``integrates`` null, head and
        ref unchanged. Final Y on this branch therefore stays covered by reading only (``frames.py`` empty branch,
        ``human_carrier.admitted_carrier``), which no carrier can exercise."""

        from ssds.derivation.icommit import icommit_spec
        from ssds.derivation.frames import Transformation
        from ssds.ledger.read import transformation_id
        from . import test_gate_lift_l8n_human_carrier as l8n

        f = l8n.HeldHumanCarrier("test_signed_carrier_integrates_both_records_and_reconstructs_plan")
        f.setUp()
        self.addCleanup(f.doCleanups)
        held, _ = f.escalated()
        base = f.head()
        amended = f.text("plans/work.md", base) + "\nHuman plan amendment.\n"
        f.foreign({"plans/work.md": amended})
        absorbed = f.put(f.human_note(), set_ref=False)
        self.assertEqual(absorbed.decision, "ACCEPT", absorbed)
        self.assertNotEqual(f.head(), base)
        request, result, amend = f.human_carrier(held, candidate_base=base)
        candidate, = request["candidates"]
        x = Transformation(transformation_id(base, candidate), base, candidate, ())
        spec = icommit_spec(x, f.head(), f.trees, ".ssds/manifest.toml", "demo")
        self.assertEqual((spec.branch, spec.commit), ("empty", f.head()), "the empty branch: C_n = B_n")
        head = f.head()
        decision = f.put(request)
        self.assertEqual((decision.decision, decision.reasons, dict(decision.refused)),
                         ("REJECT", ("REF_TRANSFORMATION",), {amend["id"]: ("OBLIGATION_PLAN_CHANGE_MISSING",)}))
        f.assert_unenacted(decision, request, result, amend, head)

    def test_schema_2_four_carrier_lane(self):
        """The carrier lane on ``ssds-rules/4`` after schema 2 is activated (SD-261: every new ``/4`` task result
        carries a typed ``missing_records`` slot). Two signed carriers, each on its own fresh ledger: the carrier's
        result as L8n builds it (``slots: CLAIMS``, SD-264's ``human_request``), and the same carrier whose result also
        carries a complete ``missing_records`` inventory (``SchemaFixture.inventory``, its retained object in the
        request). The observed outcome of each is pinned below; where one integrates, final Y equals
        ``frames.integration_fields``'s (``carrier_fields``).

        Observed and pinned (R-NB6, round 2): **the lane is reachable** on activated schema-2 ``/4``. Without the slot
        the request is REJECT ``CONFORMANCE_RESULT`` and the AMEND is refused ``CONFORMANCE_RESULT`` (Manual §8.3 step
        7: "a non-clean result refuses every passing judgment and principal decision in the request"; the result
        lacks SD-261's required slot), nothing admitted, nothing integrated. With the typed slot the carrier is ACCEPT
        with both records admitted, on the unmoved branch (``base`` is the head): ``admitted_commit`` the candidate,
        ``integrates`` ``id(X)``, equal to ``integration_fields``' and read back by ``admitted_carrier``. A carrier on
        the merge branch at schema 2 is not exercised here."""

        from ssds.ledger.read import transformation_id
        from .test_sd264_ordinary_deltas import human_request

        def carrier(f, typed):
            held, _ = f.escalated()
            base = f.head()
            candidate = f.candidate_on(base, f.add_item("plan.work.two", "plan.work"))
            if typed:
                value, objects = f.inventory()
                request, result, amend = typed_human_request(f, held, base, candidate, value, objects)
            else:
                request, result, amend = human_request(f, held, base, candidate)
            return base, candidate, (request, result, amend), f.put(request)

        with self.subTest(slots="CLAIMS only"), schema_two_carrier(self) as f:
            base, candidate, (request, result, amend), got = carrier(f, False)
            self.assertEqual((got.decision, got.reasons, got.admitted, dict(got.refused)),
                             ("REJECT", ("CONFORMANCE_RESULT",), (), {amend["id"]: ("CONFORMANCE_RESULT",)}))
            self.assertIsNone(f.section()["integrates"])
            self.assertNotIn(result["id"], f.state().records)
        with self.subTest(slots="CLAIMS and missing_records"), schema_two_carrier(self) as f:
            base, candidate, (request, result, amend), got = carrier(f, True)
            self.assertEqual((got.decision, got.reasons, got.refused), ("ACCEPT", (), ()), got)
            self.assertTrue({result["id"], amend["id"]} <= set(got.admitted))
            section = carrier_fields(self, f, got, base, candidate)
            self.assertEqual((section["admitted_commit"], section["integrates"]),
                             (candidate, transformation_id(base, candidate)), "the unmoved branch: Y = X")


@contextmanager
def schema_two_carrier(t):
    """SD-264's ``human_class("ssds-rules/4")`` with ``SchemaTwo``'s schema-2 request and inventory adapters, activated
    at its own head (``activate_at_head``); cleaned up on exit, so the schema-2 record patch ends with it."""

    from ._gate_decisions import SchemaTwo
    from .test_gate_lift_l7f import AmendRefusals
    from .test_sd264_ordinary_deltas import human_class

    f = type("Activated", (SchemaTwo, human_class("ssds-rules/4")), {"add_item": AmendRefusals.add_item})("runTest")
    try:
        f.setUp()
        activate_at_head(t, f)
        t.assertEqual(f.state().h.ruleset(f.state().n)["system"], "ssds-rules/4")
        yield f
    finally:
        f.doCleanups()


def typed_human_request(f, held, base, candidate, inventory, objects):
    """SD-264's ``human_request`` (L8n's direct human carrier, built here at the head as that helper builds it), its
    result's slots adding the typed ``missing_records`` inventory, the inventory's basis among its ``refs`` and its
    retained object in the request (as ``SchemaTwo.bind`` does for a task-bound result)."""

    import hashlib
    from ssds.admission.request import request_message
    from ssds.core.api.v1 import canonical_json
    from ssds.ledger.read import HUMAN_CARRIER_PREFIX, transformation_id, with_id
    from ._fixtures import record, sshsig
    from .test_gate_lift_l7f import CLAIMS

    head = f.entries()[-1]
    transformation = transformation_id(base, candidate)
    actor = f.human()
    amend = record("COORDINATION_DECISION", target={"records": [held.id]}, outcome="AMEND", actor=actor,
                   fields={"tasks": []})
    task_basis = [head.entry["ledger_id"], actor, held.id, amend["id"], transformation, head.digest]
    task = HUMAN_CARRIER_PREFIX + hashlib.sha256(canonical_json(task_basis)).hexdigest()
    result = record("TASK_RESULT", target={"task": task, "base": base, "candidate": candidate,
                                           "transformation": transformation},
                    outcome="COMPLETE", actor=actor, fields={"slots": {**dict(CLAIMS), "missing_records": inventory}},
                    frame={"transformation": transformation})
    result = with_id({**result, "refs": [inventory["coverage"]["basis"]]})
    request = f.request([result, amend], base_position=head.position, candidates=[candidate])
    request["objects"] = {**request.get("objects", {}), **objects}
    request["binding"] = {"human": {"actor": actor, "signature": sshsig(f.private, request_message(request))}}
    return request, result, amend


# -- i RN1: 7b-i's S-16 already-at-head path -------------------------------------------------------------------------


class AlreadyAtHead(unittest.TestCase):
    """i RN1 (L9g detailing R5; 7b-i detailing T7): "S-16 already-at-head path: assert ended X / new iteration / no
    mode / tenure / publication; observe L4/R98's actual token instead of prescribing merit". The bound receipt
    ``test_phase_g_7bi_integration::Integration::test_t7_identical_own_unit_head_move_stays_ended`` asserts the empty
    branch, the end and ``OBLIGATION_PREDICATE_UNMET`` present, ref and mode unchanged; this adds the new iteration,
    tenure and the whole observed token, through the same fixture and sequence."""

    def test_s16_already_at_head_ends_x_and_routes_a_new_iteration(self):
        """The changed own-unit carrier whose identical change is already at the head (``merged == head_tree``,
        ``tree(C_X) != tree(B_X)``): X ends "3 own-unit move" (S-16, catalogue §10.4); the item's obligation is
        ``READY`` again, so the Dispatcher's next task for it is a new iteration (§11.5); the integration is refused
        with nothing enacted: no publication (ref and head unchanged, ``integrates`` null), ``s1`` LEGACY with its
        tenure. The token is observed, not prescribed (i RN1): pinned as observed at this tree, the decision's
        reasons ``("ENACTMENT_CUTOVER", "OBLIGATION_PREDICATE_UNMET")``, both non-merit, so not on merits (derivation
        already ended X; R98's ``pending_codes``), nothing refused per record."""

        from ssds.admission.checks import on_merits
        from ssds.derivation.icommit import icommit_spec
        from ssds.dispatcher.schedule import ready
        from ssds.ledger.read import read_chain
        from .test_phase_g_7bi_integration import fixture

        with fixture() as f:
            f.proposal(); f.prepare(files={"pkg/a.py": "a = 2\n"}); f.cutover()
            f.equivalence(); f.acceptance("s1", frame=f.frame()); f.review()
            tenure = f.state().tenure("s1")
            f.observe({"pkg/a.py": "a = 2\n"})
            self.assertEqual(icommit_spec(f.frame().x, f.head(), f.trees, ".ssds/manifest.toml", "demo").branch, "empty")
            self.assertNotEqual(f.frame().base_tree, f.frame().candidate_tree)
            w = f.w()
            item = w.items.of(f.o.id)
            self.assertIsNone(item.pending)
            self.assertEqual(item.candidate_end[0], "3 own-unit move")
            self.assertEqual(w.readiness(item.obligation).state, "READY", "a new iteration is due")
            chain = read_chain(f.ledger, "demo")
            held = f.admission.qualification(chain)
            self.assertIn(f.o.id, {t.obligation_id for t in ready(chain, f.trees, held, f.graph, f.admission.parents)})
            a = f.composed()
            ref, head = f.ref(), f.head()
            got = a.admit(f.integrating_request())
            self.assertEqual((got.decision, got.reasons, got.refused),
                             ("REJECT", ("ENACTMENT_CUTOVER", "OBLIGATION_PREDICATE_UNMET"), ()), got)
            self.assertFalse(on_merits(got.reasons))
            self.assertIsNone(f.last().entry["admission"]["integrates"])
            self.assertEqual((f.ref(), f.head()), (ref, head))
            s = f.state()
            self.assertEqual((s.mode_spec("s1"), s.tenure("s1")), (LEGACY, tenure))


if __name__ == "__main__":
    unittest.main()
