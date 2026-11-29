"""7b-i-R13: a plan's mode-only cutover (SD-260; Stage S batch 14 S-39 to S-41, accepted with SD-273 = C77 option B).

Oracles: SD-260 (a plan's units change mode only at its cutover integration, authorized by the carrier's admitted
cutover record; every content, declaration or membership change to a plan unit stays refused), SD-273 (an ``ACCEPT``
is derived for a plan only inside its own cutover frame, answered only by an actor an explicit ``[domains.plan]
acceptors`` list names; with none named the cutover waits: F1b closed), SD-277 (record item 147, option A: on
``/4`` that absent-list refusal reaches every plan-domain ``ACCEPTANCE``, in a cutover frame or not), batch 14's rows S-39 (N1-N14, P1-P6), S-40,
S-41 and acceptance rows T29-T43, on ``ssds-rules/4`` only (SD-229). Real signed ``/4`` compositions: lifecycle
Admission with signature verification, the integrating Admission, publisher, History, Support and Workflow; nothing is
seeded. Where a row names a case that no real input can produce (a mode effect with no acting record), the test says
it is a synthetic guard at the shared predicate and supplies that input explicitly.

T29 and T30 live in ``test_phase_g_7bi_integration``; T43 in ``test_phase_g_7bii_plan_pending``; T41's mutants are run
against these modules (they are not a test of their own).
"""
from unittest import TestCase, mock

from ssds.admission.request import EntryInvalid
from ssds.derivation import State, Support, Workflow
from ssds.derivation.cutover import integration_effect, records
from ssds.derivation.frames import frame_state
from ssds.derivation.writescope import cutover_authorized, outside_scope
from ssds.ledger.read import human_key_id
from ._plan_cutover_fixture import (D4Beside, Earlier, EarlierNoAcceptors, MANIFEST, NoAcceptors, OtherAcceptor, AgentAcceptors,
                                    Overtaken, PLAN_FILE, PLAN_UNITS, PlanCut, Rebased, TwoPlans, plan_fixture)
from .test_phase_g_7a_schema import LEGACY, NATIVE
from .test_phase_g_7bi_replay import history
from ._fixtures import record
from ._scenario import attested, content

SCOPE = {"AUTH_WRITE_SCOPE", "CONFORMANCE_FAILED"}
#: Admission's request trial adds §10.4's refusal of the claimed discharge on a nonconforming output (the pre-repair
#: premise test pinned the same set); the scope codes themselves are integration_codes' exact set.
TRIAL = {"OBLIGATION_PREDICATE_UNMET"}
OBJECTIVE = ("Adaptive solver.\n", "Adaptive solver, changed.\n")


def ready(f, files=None, *, record=True, accept=True):
    """A carrier whose candidate writes ``files`` (None: the unchanged tree), with plan.work's record, the exact
    MIGRATION equivalence a changed plan needs for condition 2, the frame acceptance and the review: every §19.5
    condition held, so a refusal is the scope check's alone."""
    if files is None:
        f.prepare()
    else:
        f.submit_files(files)
    if record:
        f.cutover(f.cutover_record(subject="plan.work"))
    frame = f.frame()
    if record and frame.exists and frame.head_view.rev("plan.work") != frame.view.rev("plan.work") \
            and frame.head_view.scope_id("plan.work") == frame.view.scope_id("plan.work"):
        f.plan_equivalence()
    if accept and frame.exists:
        f.acceptance("plan.work", frame=frame)
    if frame.exists:
        f.review()
    return f.frame()


def refused(t, f, codes=frozenset(SCOPE), admitted=None):
    """The exact integration_codes set, then the actual Admission: REJECT with no mode, tenure, ref or integrates
    change."""
    t.assertEqual(f.codes(), set(codes))
    got, prior = f.attempt()
    t.assertEqual(got.decision, "REJECT", got)
    t.assertEqual(set(got.reasons), set(admitted) if admitted is not None else set(codes) | TRIAL)
    t.assertEqual(f.snapshot()[:3], prior[:3], "mode, tenure and product ref unchanged")
    t.assertIsNone(f.last().entry["admission"]["integrates"])
    return got


def synthetic_mode_effect(frame, units):
    """SYNTHETIC GUARD INPUT (rows N5, N7, N8, N10): a mode-only write-set entry for ``units`` that no real frame
    can produce without an acting record, supplied over the frame's real write set (its cached value is replaced)."""
    written = dict(frame.write_set)
    for u in units:
        written.setdefault(u, frozenset({"PLAN"}))
    frame.__dict__["write_set"] = written
    return frame


class Exception_(TestCase):
    """S-39's predicate: which writes it authorizes (P2-P5) and which it never does (N1-N4)."""

    def test_t31_n1_content_of_a_plan_unit(self):
        """T31 (N1): the Objective's bytes, beside an acting record and every condition held: only the unit whose
        bytes changed is outside E; it is refused exactly."""
        with plan_fixture() as f:
            frame = ready(f, f.edited(PLAN_FILE, *OBJECTIVE))
            self.assertEqual(f.one().conditions, (True,) * 6)
            self.assertIn("plan.work.objective", frame.write_set)
            self.assertNotIn("plan.work.objective", cutover_authorized(frame))
            self.assertEqual(outside_scope(frame, ()), ["plan.work.objective"])
            refused(self, f)

    def test_t31_n1_content_without_a_record(self):
        """T31 (N1, "with or without the cutover"): the same write with no record: E empty, refused exactly."""
        with plan_fixture() as f:
            frame = ready(f, f.edited(PLAN_FILE, *OBJECTIVE), record=False, accept=False)
            self.assertEqual(cutover_authorized(frame), frozenset())
            refused(self, f)

    def test_t32_n2_declaration_changes(self):
        """T32 (N2): a declaration key (``renamed_from``), a semantic declaration and a scope term of a plan part,
        each beside an acting record: refused exactly; E never holds the unit the declaration changed."""
        cases = {
            "renamed_from": ('id = "plan.work.objective"\n', 'id = "plan.work.objective"\nrenamed_from = ["plan.work.goal"]\n',
                             "plan.work.objective"),
            "semantic": ('scope = [{ file = "plans/work.md", heading = ["Objective"] }]\n',
                         'scope = [{ file = "plans/work.md", heading = ["Objective"] }]\n[unit.semantic]\n'
                         'defines = ["plan.goal"]\n', "plan.work.objective"),
            "scope term": ('id = "plan.work.objective"\npart_of = "plan.work"\nsubject = false\n'
                           'scope = [{ file = "plans/work.md", heading = ["Objective"] }]',
                           'id = "plan.work.objective"\npart_of = "plan.work"\nsubject = false\n'
                           'scope = [{ file = "plans/work.md", heading = ["Objective"] }, '
                           '{ file = "plans/work.md", heading = ["Objective"] }]',
                           "plan.work.objective"),
        }
        for label, (before, after, unit) in cases.items():
            with self.subTest(change=label), plan_fixture() as f:
                frame = ready(f, f.edited(MANIFEST, before, after))
                self.assertTrue(frame.exists, frame.structural.findings)
                self.assertIn(unit, frame.write_set)
                self.assertNotIn(unit, cutover_authorized(frame))
                refused(self, f)

    def test_t33_n3_membership_changes(self):
        """T33 (N3): an added part and a removed part of plan.work, beside an acting record: refused exactly."""
        def added(f):
            return {**f.edited(MANIFEST, '[[unit]]\nid = "plan.work.item"',
                               '[[unit]]\nid = "plan.work.extra"\npart_of = "plan.work"\nsubject = false\n'
                               'scope = [{ file = "plans/work.md", heading = ["Extra"] }]\n[[unit]]\nid = "plan.work.item"'),
                    PLAN_FILE: f.text(PLAN_FILE) + "\n## Extra\n\nMore.\n"}

        def removed(f):
            return f.edited(MANIFEST, '[[unit]]\nid = "plan.work.objective"\npart_of = "plan.work"\nsubject = false\n'
                                      'scope = [{ file = "plans/work.md", heading = ["Objective"] }]\n', "")
        for label, files, unit in (("added", added, "plan.work.extra"), ("removed", removed, "plan.work.objective")):
            with self.subTest(change=label), plan_fixture() as f:
                frame = ready(f, files(f))
                self.assertIn(unit, frame.write_set)
                self.assertNotIn(unit, cutover_authorized(frame))
                self.assertNotIn("plan.work", cutover_authorized(frame), "the composite's membership changed")
                refused(self, f)

    def test_t33_n3_moved_in_unit(self):
        """T33 (N3, F2's form): a part of a second LEGACY plan moves into plan.work beside plan.work's record. The
        record makes the destination prospective-NATIVE, so the frame owner also refuses the mode-mixed move
        (``STRUCT_MODE_MIXED``); the scope codes stand, nothing is excused and nothing changes."""
        with plan_fixture(TwoPlans) as f:
            m = f.edited(MANIFEST, 'id = "plan.b.note"\n    part_of = "plan.b"\n    subject = false\n'
                                   '    scope = [{ file = "plans/b.md", heading = ["Note"] }]',
                         'id = "plan.b.note"\n    part_of = "plan.work"\n    subject = false\n'
                         '    scope = [{ file = "plans/work.md", heading = ["Note"] }]')
            files = {**m, PLAN_FILE: f.text(PLAN_FILE) + "\n## Note\n\nA movable note.\n",
                     "plans/b.md": "# B\n\n## Objective\n\nA second plan.\n"}
            f.submit_files(files)
            self.assertTrue(f.frame().exists)
            self.assertEqual(f.w().items.of(f.o.id).candidate_end[0], "5 out of scope")
            f.cutover(f.cutover_record(subject="plan.work"))
            frame = f.frame()
            self.assertEqual(cutover_authorized(frame) & {"plan.b.note", "plan.b", "plan.work"}, frozenset())
            refused(self, f, SCOPE | TRIAL | {"STRUCT_MODE_MIXED"}, SCOPE | TRIAL | {"STRUCT_MODE_MIXED"})
            self.assertEqual(f.state().view.structure.subj("plan.b.note"), "plan.b")

    def test_n4_kind_change_refused_at_the_record(self):
        """N4: a kind change of the plan subject is refused at the record's own admission (7a-R3,
        ``ENACTMENT_FRAME``), so it never acts; nothing is excused."""
        with plan_fixture() as f:
            f.submit_files(f.edited(MANIFEST, 'id = "plan.work"\nkind = "PLAN"', 'id = "plan.work"\nkind = "D4"'))
            before = len(f.entries())
            with self.assertRaisesRegex(EntryInvalid, "ENACTMENT_FRAME"):
                f.cutover(f.cutover_record(subject="plan.work"))
            self.assertEqual(len(f.entries()), before)
            self.assertEqual(cutover_authorized(f.frame()), frozenset())

    def test_p3_clean_rebase_acts_through_the_enactment(self):
        """P3: a disjoint head move makes the integration a clean rebase Y of X; X's record acts in Y's frame through
        the enactment (7b-i-R2/R4), so E(Y) is the plan's units and Y integrates. Kills "match by transformation"."""
        from ssds.admission.engine import integration_frame
        with plan_fixture(Rebased) as f:
            ready(f, {"pkg/a.py": "a = 2\n"})
            saved = f.saved_carrier()
            f.prepare("concurrent", {"design.md": "# Design\n\nDisjoint head move.\n"})
            f.review(); f.publish_change(); f.restore_carrier(saved)
            final = integration_frame(f.cand, Support(f.state()))
            self.assertEqual(final.x.rebases, f.x)
            self.assertEqual(cutover_authorized(final), PLAN_UNITS | {"plan.work.concurrent"})  # its second item part
            self.assertEqual(f.codes(), set())
            k = f.publish_change(integrates=final.x.id)
            self.assertEqual((f.state().mode_spec("plan.work"), f.state().tenure("plan.work")), (NATIVE, k))

    def test_p2_carrier_item_in_another_plan(self):
        """P2: the carrier's item lives in plan.work and cuts over plan.b only: W and E are plan.b's units; the plan
        holding the item is not written and keeps its mode."""
        b_units = {"plan.b", "plan.b.objective", "plan.b.note"}
        with plan_fixture(TwoPlans) as f:
            f.prepare(); f.cutover(f.cutover_record(subject="plan.b"))
            frame = f.frame()
            self.assertEqual((set(frame.write_set), cutover_authorized(frame)), (b_units, b_units))
            f.acceptance("plan.b", frame=frame); f.review()
            self.assertEqual(f.codes(), set())
            k = f.publish_change()
            self.assertEqual((f.state().mode_spec("plan.b"), f.state().tenure("plan.b")), (NATIVE, k))
            self.assertEqual((f.state().mode_spec("plan.work"), f.state().tenure("plan.work")), (LEGACY, 0))

    def test_p5_in_scope_d4_write_beside_the_mode_effect(self):
        """P5: an in-scope ordinary D4 write beside the plan's mode effect integrates; W keeps the plan units and the
        D4 unit; E is exactly the plan units."""
        with plan_fixture(D4Beside) as f:
            frame = ready(f, {"pkg/a.py": "a = 2\n"})
            self.assertEqual(set(frame.write_set), PLAN_UNITS | {"s1"})
            self.assertEqual(cutover_authorized(frame), PLAN_UNITS)
            self.assertEqual(f.codes(), set())
            k = f.publish_change()
            self.assertEqual((f.state().mode_spec("plan.work"), f.state().tenure("plan.work")), (NATIVE, k))
            self.assertEqual(f.state().mode_spec("s1"), LEGACY, "the D4 unit's own mode is untouched")


class SecondPlan(TestCase):
    """T34: N5 (a second plan is excused by nothing but its own acting record) and P4 (two records, all-or-none)."""

    def test_t34_n5_second_plan_content(self):
        with plan_fixture(TwoPlans) as f:
            frame = ready(f, f.edited("plans/b.md", "A second plan.", "A second plan, changed."))
            self.assertEqual(cutover_authorized(frame), PLAN_UNITS)
            self.assertIn("plan.b.objective", frame.write_set)
            refused(self, f)
            self.assertEqual(f.snapshot("plan.b")[:2], (LEGACY, 0))

    def test_t34_n5_second_plan_mode_effect_without_its_record_synthetic(self):
        """N5's mode-effect form, SYNTHETIC GUARD: no real frame gives plan.b a mode effect without its own record;
        supplied one, the predicate excuses none of plan.b's units, and the scope reader refuses them."""
        with plan_fixture(TwoPlans) as f:
            ready(f)
            frame = synthetic_mode_effect(f.frame(), ("plan.b", "plan.b.objective", "plan.b.note"))
            self.assertEqual(cutover_authorized(frame), PLAN_UNITS)
            self.assertEqual(outside_scope(frame, ()), ["plan.b", "plan.b.note", "plan.b.objective"])

    def test_t34_p4_two_records_all_or_none(self):
        """P4: each plan under its own acting record; one condition missing (plan.b's acceptance) refuses both with
        ENACTMENT_CUTOVER only; then both bind at one entry k."""
        with plan_fixture(TwoPlans) as f:
            f.prepare()
            f.cutover(f.cutover_record(subject="plan.work")); f.cutover(f.cutover_record(subject="plan.b"))
            frame = f.frame()
            both = PLAN_UNITS | {"plan.b", "plan.b.objective", "plan.b.note"}
            self.assertEqual((set(frame.write_set), cutover_authorized(frame)), (both, both))
            j1 = f.acceptance("plan.work", frame=frame); f.review()
            refused(self, f, {"ENACTMENT_CUTOVER"}, {"ENACTMENT_CUTOVER"})
            self.assertEqual(f.snapshot("plan.b")[:2], (LEGACY, 0))
            j2 = f.acceptance("plan.b", frame=f.frame())
            k = f.publish_change()
            d = f.derive()
            for subject, j in (("plan.work", j1), ("plan.b", j2)):
                self.assertEqual((d.s.mode_spec(subject), d.s.tenure(subject)), (NATIVE, k))
                self.assertTrue(d.binds_tenure(j["id"], subject, k))


class NotActing(TestCase):
    """T35: N6 (no record; a D4 record only) and N7 (a refused record; another enactment's record)."""

    def test_t35_n6_d4_record_excuses_no_plan_unit(self):
        class D4Record(D4Beside):
            def extra_policy(self):
                return super().extra_policy().replace("[domains.D3]", "[domains.D4]")
        with plan_fixture(D4Record) as f:
            f.submit_files(f.edited(PLAN_FILE, *OBJECTIVE))
            f.proposal(); f.cutover(f.cutover_record(subject="s1"))
            frame = f.frame()
            self.assertIn("s1", frame.cutovers)
            self.assertEqual(cutover_authorized(frame), frozenset())
            f.acceptance("s1", frame=frame); f.review()
            refused(self, f)
            self.assertEqual(f.snapshot("s1")[:2], (LEGACY, 0))

    def test_t35_n7_refused_records_act_nowhere(self):
        """A non-holder (AUTH_ACTOR), a wrong source (REF_TARGET) and a non-MIGRATE carrier (ENACTMENT_FRAME): each
        refused at its admission with nothing appended; the carrier's frame then has no plan mode effect, E is empty,
        and an actual plan write by it is refused exactly."""
        class AuthorToo(PlanCut):
            FOLLOWUPS = ("other",)
        with plan_fixture(AuthorToo) as f:
            f.submit_files(f.edited(PLAN_FILE, *OBJECTIVE))
            other = human_key_id(f.public_b)  # a second key the composition's spec registered, no cutover holder
            for code, rec, key in (
                    ("AUTH_ACTOR", f.cutover_record(subject="plan.work", actor=other), f.private_b),
                    ("REF_TARGET", f.cutover_record(subject="plan.work", **{"from": {"mode": "UNGOVERNED"}}), None)):
                with self.subTest(code=code):
                    before = len(f.entries())
                    with self.assertRaisesRegex(EntryInvalid, code):
                        f.cutover(rec, private=key)
                    self.assertEqual(len(f.entries()), before)
            self.assertEqual(f.frame().cutovers, {})
            self.assertEqual(cutover_authorized(f.frame()), frozenset())
            f.review()
            refused(self, f)
            saved = f.saved_carrier()
            f.submit_files({"pkg/a.py": "a = 1\n"}, item="other")  # an AUTHOR D3 item naming no plan
            with self.assertRaisesRegex(EntryInvalid, "ENACTMENT_FRAME"):
                f.cutover(f.cutover_record(subject="plan.work"))
            self.assertEqual(cutover_authorized(f.frame()), frozenset())
            f.restore_carrier(saved)

    def test_t35_n7_another_enactments_record(self):
        """Carrier A's admitted, pending record acts only in A's frame: carrier B (another enactment) has no plan
        mode effect, its plan write is refused exactly; SYNTHETIC GUARD: even a supplied mode effect in B's frame
        is excused by nothing, since A's record does not act there."""
        with plan_fixture(Overtaken) as f:
            units = PLAN_UNITS | {"plan.work.concurrent"}  # this composition's plan has a second item part
            f.prepare(); f.cutover(f.cutover_record(subject="plan.work")); a = f.saved_carrier()
            self.assertEqual(cutover_authorized(f.frame()), units)
            f.submit_files(f.edited(PLAN_FILE, *OBJECTIVE), item="concurrent")
            f.review()
            frame = f.frame()
            self.assertEqual(frame.cutovers, {})
            self.assertEqual(cutover_authorized(frame), frozenset())
            self.assertEqual(cutover_authorized(synthetic_mode_effect(f.frame(), units)), frozenset())
            refused(self, f)
            f.restore_carrier(a)
            self.assertEqual(cutover_authorized(f.frame()), units, "A's record still acts in A's own frame")


class Fenced(TestCase):
    """T36: N8 (fenced re-application), its P6 control, and N9 (overtaken)."""

    def fenced(self, f):
        f.prepare(files={"pkg/a.py": "a = 2\n"})
        e1 = f.task.envelope["task_id"]
        f.cutover(f.cutover_record(subject="plan.work"))
        f.acceptance("plan.work", frame=f.frame())
        first, other, n, b, c, k, fence = f.fenced()
        got = other.admit(f.decision_request(f.fence_attention(n), "ACCEPT"))
        self.assertEqual(got.refused, (), got)
        self.assertEqual(f.route(), "re-dispatch", "reapplication is owed")
        s = f.state()
        self.assertIn(e1, s.integrated)
        self.assertEqual((s.mode_spec("plan.work"), s.tenure("plan.work")), (NATIVE, n), "SD-252: NATIVE persists")
        old, = records(s, e1)
        return old, n

    #: No REVIEW(X) is admitted for e2 (the row claims nothing about the re-application's review or integration), so
    #: review_codes' wait is in every e2's set; the P6 control is exactly it, and each actual write adds exactly SCOPE.
    UNREVIEWED = {"OBLIGATION_PREDICATE_UNMET"}

    def test_t36_n8_fenced_reapplication_actual_writes(self):
        """e2's Objective content, ``renamed_from`` declaration and added-part membership writes: each adds exactly
        {AUTH_WRITE_SCOPE, CONFORMANCE_FAILED} to the unchanged-tree control's set; e1's record admitted and acting
        nowhere."""
        with plan_fixture(D4Beside) as f:
            old, n = self.fenced(f)
            f.submit_files({"pkg/a.py": "a = 1\n"})
            self.assertEqual(f.codes(), self.UNREVIEWED, "the P6 control's set")
            writes = {
                "content": lambda: f.edited(PLAN_FILE, *OBJECTIVE),
                "declaration": lambda: f.edited(MANIFEST, 'id = "plan.work.objective"\n',
                                                'id = "plan.work.objective"\nrenamed_from = ["plan.work.goal"]\n'),
                "membership": lambda: {**f.edited(MANIFEST, '[[unit]]\nid = "plan.work.item"',
                                                  '[[unit]]\nid = "plan.work.extra"\npart_of = "plan.work"\n'
                                                  'subject = false\nscope = [{ file = "plans/work.md", heading = ["Extra"] }]\n'
                                                  '[[unit]]\nid = "plan.work.item"'),
                                       PLAN_FILE: f.text(PLAN_FILE) + "\n## Extra\n\nMore.\n"},
            }
            for label, files in writes.items():
                with self.subTest(write=label):
                    f.submit_files(files())
                    frame = f.frame()
                    self.assertIn(old.record["id"], f.state().records)
                    self.assertEqual((frame.cutovers, cutover_authorized(frame)), ({}, frozenset()))
                    self.assertEqual(f.codes(), SCOPE | self.UNREVIEWED)
            self.assertEqual((f.state().mode_spec("plan.work"), f.state().tenure("plan.work")), (NATIVE, n))

    def test_t36_p6_unchanged_tree_control_and_no_new_record(self):
        """P6 (scope terms only): an unchanged-tree e2, with e1's old record admitted: W holds no plan unit, neither
        scope code, no new mode effect. A new record is refused at its source mode. No claim that e2 integrates.
        SYNTHETIC GUARD: a fresh mode effect supplied beside e1's old record is excused by nothing."""
        with plan_fixture(D4Beside) as f:
            old, n = self.fenced(f)
            f.submit_files({"pkg/a.py": "a = 1\n"})
            frame = f.frame()
            self.assertEqual(set(frame.write_set) & PLAN_UNITS, set())
            self.assertEqual(frame.cutovers, {})
            self.assertEqual(f.codes(), self.UNREVIEWED, "neither scope code")
            for code, rec in (("REF_TARGET", f.cutover_record(subject="plan.work")),
                              ("SCHEMA_RECORD", f.cutover_record(subject="plan.work", **{"from": NATIVE}))):
                with self.assertRaisesRegex(EntryInvalid, code):
                    f.cutover(rec)
            self.assertEqual(cutover_authorized(synthetic_mode_effect(f.frame(), PLAN_UNITS)), frozenset())
            self.assertEqual((f.state().mode_spec("plan.work"), f.state().tenure("plan.work")), (NATIVE, n))

    def test_t36_n9_overtaken(self):
        """N9: another carrier cut plan.work over first: this carrier has no frame; the frame owner's refusal is
        unchanged and mode and tenure stay the first carrier's."""
        with plan_fixture(Overtaken) as f:
            f.prepare(); f.cutover(f.cutover_record(subject="plan.work")); f.acceptance("plan.work", frame=f.frame())
            f.review(); first = f.saved_carrier()
            f.prepare("concurrent"); f.cutover(f.cutover_record(subject="plan.work"))
            f.acceptance("plan.work", frame=f.frame()); f.review(); second = f.saved_carrier()
            f.restore_carrier(first); k = f.publish_change()
            f.restore_carrier(second)
            frame = f.frame()
            self.assertEqual((frame.exists, frame.no_frame), (False, "ill-formed"))
            self.assertEqual(cutover_authorized(frame), frozenset())
            got, prior = f.attempt()
            self.assertEqual(got.decision, "REJECT")
            self.assertIn("STRUCT_MODE_MIXED", got.reasons)
            self.assertEqual((f.state().mode_spec("plan.work"), f.state().tenure("plan.work")), (NATIVE, k))


class EarlierSystems(TestCase):
    """T37 (N10): on ``/1``-``/3`` no subject-cutover record is admissible, so E is empty; the plan write's refusal
    and its replay are unchanged; the predicate is keyed on ``/4`` itself (synthetic guard)."""

    def test_t37_n10_earlier_rulesets(self):
        for system in ("ssds-rules/1", "ssds-rules/2", "ssds-rules/3"):
            with self.subTest(system=system), plan_fixture(type("E", (Earlier,), {"SYSTEM": system})) as f:
                f.prepare()
                before = len(f.entries())
                with self.assertRaisesRegex(EntryInvalid, "SCHEMA_UNSUPPORTED"):
                    f.cutover(f.cutover_record(subject="plan.work"))
                self.assertEqual(len(f.entries()), before)
                f.submit_files(f.edited(PLAN_FILE, *OBJECTIVE)); f.review()
                self.assertEqual(cutover_authorized(f.frame()), frozenset())
                refused(self, f)
                h = history(f)
                cache = h.checkpoint(h.last)
                for cached in (None, cache):
                    replay = State(history(f, cached))
                    self.assertEqual((replay.mode_spec("plan.work"), replay.tenure("plan.work")), (LEGACY, 0))
                    self.assertFalse(replay.h.integrations)

    def test_t37_n10_absent_plan_acceptors_still_qualify_on_earlier_systems(self):
        """SD-229 (frozen /1-/3): SD-273's absent-list rule is a /4 rule. With no ``[domains.plan] acceptors`` key, a
        plan-domain ACCEPTANCE still qualifies at the real owner (``Support.qualified``) on /1, /2 and /3, as it did
        before the repair; the same record on /4 does not (F1b closed there only)."""
        from ._fixtures import record
        from ._scenario import content
        for system in ("ssds-rules/1", "ssds-rules/2", "ssds-rules/3", "ssds-rules/4"):
            with self.subTest(system=system), plan_fixture(type("E", (EarlierNoAcceptors,), {"SYSTEM": system})) as f:
                s = f.state()
                self.assertEqual(s.h.ruleset(s.n)["system"], system)
                self.assertIsNone(s.policy.get("plan", "acceptors", None))
                _, scope, rev = s.subject_triple("plan.work")
                rec = record("ACCEPTANCE", target={"subject": "plan.work", "scope_id": scope, "rev": rev},
                             outcome="PASS", actor=f.human(), basis=[content("plan.work", rev)], frame="ADMITTED")
                self.assertEqual(Support(s).qualified(rec, "plan"), system != "ssds-rules/4")

    def test_t37_n10_predicate_keyed_on_4_synthetic(self):
        """SYNTHETIC GUARD: a real ``/4`` frame whose record acts (its cutovers read and cached), then read as if the
        history's system were ``/3``: the predicate itself answers empty."""
        with plan_fixture() as f:
            f.prepare(); f.cutover(f.cutover_record(subject="plan.work"))
            frame = f.frame()
            self.assertEqual(cutover_authorized(frame), PLAN_UNITS)
            frame.cutovers  # read under /4 and cached
            real = frame.h.ruleset
            with mock.patch.object(frame.h, "ruleset", lambda n: {**real(n), "system": "ssds-rules/3"}):
                self.assertEqual(cutover_authorized(frame), frozenset())


class Waits(TestCase):
    """T38 (N11): with the exception applied, a missing condition is ENACTMENT_CUTOVER only (T17's non-merit wait)."""

    def test_t38_n11_condition_3_missing(self):
        with plan_fixture() as f:
            ready(f, accept=False)
            self.assertEqual(f.one().missing, (3,))
            self.assertEqual(cutover_authorized(f.frame()), PLAN_UNITS)
            item = f.w().items.of(f.o.id)
            before = (item.pending.task, item.iterations, item.budget_spent)
            got = refused(self, f, {"ENACTMENT_CUTOVER"}, {"ENACTMENT_CUTOVER"})
            from ssds.admission.checks import on_merits
            self.assertFalse(on_merits(got.reasons))
            item = f.w().items.of(f.o.id)
            self.assertEqual((item.pending.task, item.iterations, item.budget_spent), before)
            self.assertIsNone(item.candidate_end)
            self.assertEqual((f.state().mode_spec("plan.work"), f.state().tenure("plan.work")), (LEGACY, 0))


class Retained(TestCase):
    """T39 (N12-N14). N12 (a mode-only D3 carrier with an empty scope) and the nested plan are
    ``test_phase_g_7bi_integration``'s unchanged tests; N13's staged kinds are ``test_phase_g_7bi_build_scope``'s,
    unchanged. Here: the predicate excuses nothing outside a PLAN subject, and N14."""

    def test_t39_n14_unnamed_evidence_specification_beside_a_plan_cutover(self):
        with plan_fixture() as f:
            frame = ready(f, {"specs/conv.toml": f.text("specs/conv.toml") + "# more\n"})
            self.assertEqual(cutover_authorized(frame), PLAN_UNITS)
            self.assertIn("tests.conv", frame.write_set)
            refused(self, f)

    def test_t39_n12_d3_mode_only_carrier_gets_no_exception(self):
        """N12 at the predicate: a D3 subject's acting record and mode-only write set: E is empty (§1.2 kept)."""
        from .test_phase_g_7bi_conditions import fixture
        with fixture() as f:
            f.proposal(); f.prepare(); f.cutover()
            frame = f.frame()
            self.assertEqual(set(frame.write_set), {"s1", "p", "u"})
            self.assertEqual(cutover_authorized(frame), frozenset())


class Replay(TestCase):
    """T40: replay and checkpoint parity across the plan cutover integration; integration_effect validates; a
    pre-repair recorded REJECT stays recorded."""

    @staticmethod
    def observe(h, n):
        s = State(h, n)
        d = Support(s)
        w = Workflow(d)
        return (dict(s.mode_spec("plan.work")), s.tenure("plan.work"),
                tuple(sorted((o.id, w.discharge(o)) for o in w.obligations)))

    def test_t40_cold_and_every_prefix_parity(self):
        with plan_fixture() as f:
            f.prepare()
            before = f.last().position
            c = f.cutover(f.cutover_record(subject="plan.work"))
            j = f.acceptance("plan.work", frame=f.frame()); f.review()
            caches = [history(f).checkpoint(before), history(f).checkpoint(c)]
            k = f.publish_change()
            h = history(f)
            caches.append(h.checkpoint(k))
            self.assertEqual(integration_effect(h, k, h.chain.entries[k].entry["admission"]),
                             {"plan.work": dict(NATIVE)})
            expected = [self.observe(h, n) for n in range(h.last + 1)]
            for cache in caches:
                warm = history(f, cache)
                self.assertEqual([self.observe(warm, n) for n in range(warm.last + 1)], expected)
            self.assertEqual((h.mode(k - 1, "plan.work"), h.mode(k, "plan.work")), (LEGACY, NATIVE))
            self.assertTrue(Support(State(h)).binds_tenure(j["id"], "plan.work", k))

    def test_t40_pre_repair_reject_stays_recorded(self):
        """A REJECT recorded by pre-repair Admission (DIAGNOSTIC: the request is decided with the shared predicate
        withheld, exactly the pre-repair reading; every reader afterwards is the real repaired one) stays as recorded:
        cold and warm replay read the same REJECT, mode stays LEGACY through it, and it is never re-decided."""
        import ssds.admission.engine as engine
        import ssds.derivation.writescope as writescope
        with plan_fixture() as f:
            ready(f)
            none = lambda frame: frozenset()
            with mock.patch.object(engine, "cutover_authorized", none), \
                    mock.patch.object(writescope, "cutover_authorized", none):
                got, prior = f.attempt()
            self.assertEqual((got.decision, set(got.reasons)), ("REJECT", SCOPE | TRIAL))
            r = f.last().position
            recorded = f.entries()[r].entry
            h = history(f)
            cache = h.checkpoint(h.last)
            for cached in (None, cache):
                replay = history(f, cached)
                self.assertEqual(replay.chain.entries[r].entry, recorded)
                self.assertEqual(replay.chain.entries[r].entry["admission"]["decision"], "REJECT")
                self.assertIsNone(replay.chain.entries[r].entry["admission"]["integrates"])
                self.assertEqual(replay.mode(r, "plan.work"), LEGACY)
                self.assertEqual(State(replay).tenure("plan.work"), 0)


class ConditionThree(TestCase):
    """T42 (SD-273, C77 option B): ACCEPT(plan) only in the plan's own cutover frame after its record; answered only
    by a designated acceptor; an absent list waits; SD-254's exclusion; no ACCEPT(plan) in native state."""

    @staticmethod
    def plan_accepts(w, subject="plan.work"):
        return [o for o in w.obligations if o.kind == "ACCEPT" and o.target.get("subject") == subject]

    @staticmethod
    def frame_workflow(f):
        s = f.state()
        return Workflow(Support(frame_state(s.h, s.n, f.x, s)))

    def test_t42_derived_only_in_the_frame_after_the_record_and_never_native(self):
        with plan_fixture() as f:
            f.prepare()
            self.assertEqual(self.plan_accepts(self.frame_workflow(f)), [], "no record: no ACCEPT(plan)")
            f.cutover(f.cutover_record(subject="plan.work"))
            accept, = self.plan_accepts(self.frame_workflow(f))
            frame = f.frame()
            self.assertEqual(accept.target, {"subject": "plan.work", "scope_id": frame.view.scope_id("plan.work"),
                                             "rev": frame.view.rev("plan.work")})
            self.assertEqual(accept.holder, "HUMAN", "the list names no agent class")
            self.assertEqual(self.plan_accepts(f.w()), [], "the admitted state derives none")
            f.acceptance("plan.work", frame=frame)
            self.assertEqual(self.plan_accepts(self.frame_workflow(f)), [], "discharged by the designated acceptor")
            f.review(); f.publish_change()
            self.assertEqual(self.plan_accepts(f.w()), [], "a native plan owes no ACCEPT")

    def test_t42_native_plan_owes_no_accept_anywhere_but_its_cutover_frame(self):
        """A plan NATIVE since genesis, never accepted by an ACCEPTANCE: neither the admitted state nor another
        subject's cutover frame derives ACCEPT(plan.work) (an ACCEPT derived there would stay open, unlike the
        integrated case, where the bound acceptance would discharge it)."""
        from .test_phase_g_7bi_conditions import fixture
        with fixture() as f:
            self.assertEqual(f.state().mode_spec("plan.work")["mode"], "NATIVE")
            self.assertEqual(self.plan_accepts(f.w()), [])
            f.proposal(); f.prepare(); f.cutover()  # s1's (D3) cutover frame
            self.assertEqual(self.plan_accepts(self.frame_workflow(f)), [])
            self.assertEqual(self.plan_accepts(f.w()), [])

    def test_t42_absent_list_waits_and_designates_no_one(self):
        """F1b closed: with no ``[domains.plan] acceptors`` key, the human's acceptance is refused (AUTH_ACTOR),
        condition 3 waits with its reason, ACCEPT(plan) stays open and integration is ENACTMENT_CUTOVER only."""
        with plan_fixture(NoAcceptors) as f:
            self.assertIsNone(f.state().policy.get("plan", "acceptors", None))
            ready(f, accept=False)
            verdict, got = f.frame_acceptance()
            self.assertEqual(dict(got.refused).get(verdict["id"]), ("AUTH_ACTOR",))
            q = f.one()
            self.assertEqual(q.missing, (3,))
            self.assertIn("condition 3 has no designated plan acceptor", " ".join(q.diagnostics))
            accept, = self.plan_accepts(self.frame_workflow(f))
            self.assertEqual(accept.holder, "HUMAN")
            refused(self, f, {"ENACTMENT_CUTOVER"}, {"ENACTMENT_CUTOVER"})

    def test_t42_undesignated_human_does_not_count(self):
        with plan_fixture(OtherAcceptor) as f:
            ready(f, accept=False)
            verdict, got = f.frame_acceptance()
            self.assertEqual(dict(got.refused).get(verdict["id"]), ("AUTH_ACTOR",), "not in the explicit list")
            self.assertEqual(f.one().missing, (3,))
            self.assertEqual(f.one().diagnostics, ())
            self.assertEqual(len(self.plan_accepts(self.frame_workflow(f))), 1)

    def test_t42_agent_class_named_gives_a_reviewer_holder(self):
        """S-40's proposed holder default (not named by SD-273; pending G2 revision 13's checks): REVIEWER when the
        list names a non-human class."""
        with plan_fixture(AgentAcceptors) as f:
            f.prepare(); f.cutover(f.cutover_record(subject="plan.work"))
            accept, = self.plan_accepts(self.frame_workflow(f))
            self.assertEqual(accept.holder, "REVIEWER")

    def test_t42_sd254_earlier_native_tenure_acceptance_is_excluded(self):
        """SD-254 unchanged for a plan: e2's own frame acceptance j, admitted while plan.work was NATIVE (tenure k1),
        is not a witness for e2's cutover after a whole-plan rollback; a fresh acceptance is."""
        from ._rollback_fixture import Rollback

        class Recut(Overtaken):
            rollback_record = Rollback.rollback_record
            rollback = Rollback.rollback
        with plan_fixture(Recut) as f:
            f.prepare(); f.cutover(f.cutover_record(subject="plan.work"))
            f.acceptance("plan.work", frame=f.frame()); f.review()
            k1 = f.publish_change()
            f.prepare("concurrent")
            j = f.acceptance("plan.work", frame=f.frame())
            f.rollback(f.rollback_record(subject="plan.work"))
            self.assertEqual(f.state().mode_spec("plan.work"), LEGACY)
            f.cutover(f.cutover_record(subject="plan.work", **{"from": f.state().mode_spec("plan.work")}))
            s = f.state()
            framed = frame_state(s.h, s.n, f.x, s)
            self.assertTrue(Support(s).earlier_native_tenure(framed, j["id"], "plan.work"))
            self.assertEqual(f.one().missing, (3,))
            fresh, got = f.frame_acceptance(stamp="2026-11-28T00:00:01Z")
            self.assertIn(fresh["id"], got.admitted, got)
            self.assertNotEqual(fresh["id"], j["id"])
            self.assertEqual(f.one().missing, ())


class AbsentListReach(TestCase):
    """SD-277 (Q29, option A; record item 147): on ``ssds-rules/4``, with no ``[domains.plan] acceptors`` list, no
    one is designated for any plan-domain ACCEPTANCE, in a cutover frame or not, and each is refused ``AUTH_ACTOR``
    at Admission; ``/1``-``/3`` are unchanged (SD-229). T42 pins the cutover frame; these pin the rest end to end:
    a human's signed request through the real lifecycle Admission, for an ACCEPTANCE of ``plan.work`` in the
    ordinary admitted frame and in a transformation frame that is no cutover frame (no subject-cutover record)."""

    def outside_cutover_frames(self, f):
        """The two non-cutover acceptances in order, each with its request's decision: (frame, verdict, decision)."""
        s = f.state()
        _, scope, rev = s.subject_triple("plan.work")
        verdict = record("ACCEPTANCE", target={"subject": "plan.work", "scope_id": scope, "rev": rev},
                         outcome="PASS", actor=f.human(), basis=[content("plan.work", rev)], frame="ADMITTED")
        yield "ADMITTED", verdict, f.by_human(*attested(verdict))
        f.prepare()
        frame = f.frame()
        self.assertTrue(frame.exists)
        self.assertEqual((dict(frame.cutovers), cutover_authorized(frame)), ({}, frozenset()), "no cutover frame")
        yield ("transformation", *f.frame_acceptance())

    def test_sd277_absent_list_refused_outside_a_cutover_frame_on_4(self):
        with plan_fixture(NoAcceptors) as f:
            s = f.state()
            self.assertEqual(s.h.ruleset(s.n)["system"], "ssds-rules/4")
            self.assertIsNone(s.policy.get("plan", "acceptors", None))
            for frame, verdict, got in self.outside_cutover_frames(f):
                with self.subTest(frame=frame):
                    self.assertEqual(got.decision, "REJECT", got)
                    self.assertEqual(got.admitted, ())
                    self.assertEqual(dict(got.refused).get(verdict["id"]), ("AUTH_ACTOR",))
                    self.assertNotIn(verdict["id"], f.state().of_kind("ACCEPTANCE"))

    def test_sd277_named_list_admits_outside_a_cutover_frame(self):
        """Control: the same acceptances, with a ``[domains.plan] acceptors`` list naming the human, are admitted."""
        with plan_fixture(PlanCut) as f:
            self.assertEqual(f.state().policy.get("plan", "acceptors", None), [f.human()])
            for frame, verdict, got in self.outside_cutover_frames(f):
                with self.subTest(frame=frame):
                    self.assertEqual(got.decision, "ACCEPT", got)
                    self.assertIn(verdict["id"], got.admitted)
                    self.assertIn(verdict["id"], f.state().of_kind("ACCEPTANCE"))

    def test_sd277_earlier_systems_unchanged(self):
        """Control (SD-229): with no list, the same acceptances are admitted on ``/1``, ``/2`` and ``/3``."""
        for system in ("ssds-rules/1", "ssds-rules/2", "ssds-rules/3"):
            with self.subTest(system=system), plan_fixture(type("E", (EarlierNoAcceptors,), {"SYSTEM": system})) as f:
                s = f.state()
                self.assertEqual(s.h.ruleset(s.n)["system"], system)
                self.assertIsNone(s.policy.get("plan", "acceptors", None))
                for frame, verdict, got in self.outside_cutover_frames(f):
                    with self.subTest(frame=frame):
                        self.assertEqual(got.decision, "ACCEPT", got)
                        self.assertIn(verdict["id"], got.admitted)
                        self.assertIn(verdict["id"], f.state().of_kind("ACCEPTANCE"))
