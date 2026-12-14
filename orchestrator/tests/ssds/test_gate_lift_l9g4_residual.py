"""Gate-lift L9g.4 residual cells: batch-10 and Index S-5 cases the account left OWED, PARTIAL or UNEXECUTED.

Case IDs ``#n`` are batch 10's (``qualification/ssds80/L9A-CASE-INDEX-ADDENDUM-5BD71A21-CLAUDE.md``, model
``cases_gl_cutover.py``) unless prefixed ``S-5`` (``L9A-CASE-INDEX-1B4F00DE-CLAUDE.md``, model ``cases_a11_model.py``).
Expected values are those models'. The model's outcome "PENDING" is a REJECT with no merit code that keeps ``X``
pending (B9-G11). Most cells run signed records through the real Admission. #27 injects one malformed input, and #46-48
run the real derivation and trial readers over manufactured histories. Test only.
"""

from __future__ import annotations

import ast
import unittest
from dataclasses import replace

from ssds.admission.checks import on_merits
from ssds.admission.request import EntryInvalid
from ssds.content import decl_to_json
from ssds.derivation.state import F, T
from ssds.ledger.read import transformation_id, with_id

from . import test_gate_lift_l3d as l3d
from . import test_gate_lift_l7d as l7d
from . import test_gate_lift_l7f_contract as l7f_contract
from . import test_gate_lift_l8i_integration as l8i
from . import test_gate_lift_l8k_unit_transition as l8k
from . import test_gate_lift_l9b as l9b
from . import test_phase_g_step8c_ii as step8c
from ._fixtures import commit, git, record, sshsig
from ._rollback_fixture import OTHER, UNGOVERNED, Rollback
from ._recutover_fixture import NativeRecut, frame_workflow, native_fixture
from ._rollback_fixture import fixture as fixture_of
from ._scenario import HUMAN, attested, content, judgment
from ._unit_cutover_fixture import NativeUnit
from ._unit_rollback_fixture import Units, layout
from .test_gate_lift_l2a import ROOT_PATH, family, memory
from .test_gate_lift_l2e import GARBAGE, UNAVAILABLE_SLOTS
from .test_gate_lift_l8b import partition_spent
from .test_gate_lift_l8i_integration import author_block
from .test_gate_lift_l9c import NONE_FOUND, RETAINED, ItemLevelBuild
from .test_gate_lift_l9c_derivation import BriefBuild, CarriedBuild, MemPartFlow
from .test_gate_lift_l9g_group7 import Section18Ledger, holder
from .test_phase_g_7a_schema import LEGACY, NATIVE, fields
from .test_phase_g_7bi_conditions import Premises
from .test_phase_g_7bi_conditions import fixture as premises

RUN = {"run": {"kind": "BRANCH", "locator": "refs/heads/legacy-edit"}, "disposition": "PINNED"}  # the model's


def lifecycle_codes(t, f, rec, *, private=None) -> set[str]:
    """The exact set of code tokens the real lifecycle Admission refuses ``rec`` with; nothing is appended."""

    before, head = len(f.entries()), f.head()
    with t.assertRaises(EntryInvalid) as caught:
        f.admission.admit_lifecycle(rec, sshsig(private or f.private, f.admission.lifecycle_message(rec)), f.head())
    t.assertEqual((len(f.entries()), f.head()), (before, head), "nothing appended")
    problems = ast.literal_eval(str(caught.exception).partition("cannot be admitted: ")[2])
    return {problem.partition(":")[0] for problem in problems}  # a reason with no code would show as its text


def subject_record(f, value):
    """A cutover-form record on the pending carrier with exactly these fields."""

    r = record("MODE_TRANSITION", target=None, actor=f.human(), frame={"transformation": f.x}, fields=value)
    return with_id({**r, "ruleset": dict(f.state().h.ruleset(f.last().position))})


def assert_waits(t, f, reasons, *, subject="s1"):
    """The model's PENDING: the integrating request is refused with exactly ``reasons``, none a merit code; ``X`` stays
    its item's pending candidate, and the subject's mode, tenure and the ref do not move."""

    admission, state = f.composed(), f.state()
    prior = (state.mode_spec(subject), state.tenure(subject), f.ref(), f.head())
    got = admission.admit(f.integrating_request())
    t.assertEqual((got.decision, set(got.reasons)), ("REJECT", set(reasons)), got)
    t.assertFalse(on_merits(got.reasons))
    t.assertIsNone(f.last().entry["admission"]["integrates"])
    t.assertEqual(f.w().items.of(f.o.id).pending.transformation, f.x)
    state = f.state()
    t.assertEqual((state.mode_spec(subject), state.tenure(subject), f.ref(), f.head()), prior)
    return got


class CutoverRecordForm(unittest.TestCase):
    """S-25's closed form, subject leg, at lifecycle Admission."""

    def test_3_4_5_subject_quiescence_faults_are_schema_record(self) -> None:
        """#3, #4, #5 (both elements): an absent list, one run with two dispositions, a disposition outside the three,
        and a bare-string run are each ``SCHEMA_RECORD``. Control: the well-formed run is admitted."""

        with premises() as f:
            f.prepare()

            def rec(quiescence):
                value = fields(subject="s1")
                value.pop("quiescence")
                if quiescence is not None:
                    value["quiescence"] = quiescence
                return subject_record(f, value)

            for case, quiescence in (
                    ("#3 absent", None),
                    ("#4 listed twice", [RUN, {**RUN, "disposition": "DRAINED"}]),
                    ("#5.1 ABANDONED", [{**RUN, "disposition": "ABANDONED"}]),
                    ("#5.2 bare-string run", [{"run": "legacy-edit", "disposition": "PINNED"}])):
                with self.subTest(case=case):
                    self.assertEqual(lifecycle_codes(self, f, rec(quiescence)), {"SCHEMA_RECORD"})
            n = len(f.entries())
            f.cutover(rec([RUN]))
            self.assertEqual(len(f.entries()), n + 1, "control: the same record, well formed, is admitted")

    def test_25_2_an_acceptor_who_is_not_a_holder_is_refused(self) -> None:
        """#25 element 2: human ``b`` is an eligible D3 acceptor and not a cutover holder: ``AUTH_ACTOR``. Control: the
        designated holder's record on the same carrier is admitted."""

        class Case(Rollback):
            def extra_policy(self):
                b = self.other_human()
                return super().extra_policy().replace(f'acceptors = ["{self.human()}"]',
                                                      f'acceptors = ["{self.human()}", "{b}"]')

        with fixture_of(Case) as f:
            f.prepare()
            b = f.other_human()
            policy = f.state().policy
            self.assertIn(b, policy.get("D3", "acceptors", ()))
            self.assertNotIn(b, policy.get("D3", "cutover_holders", ()))
            self.assertEqual(lifecycle_codes(self, f, f.cutover_record(actor=b), private=f.private_b), {"AUTH_ACTOR"})
            f.cutover(f.cutover_record())


class RollbackRecordForm(unittest.TestCase):
    """S-25's baseline and unit-form rows, at lifecycle Admission."""

    def test_10_a_baseline_without_a_public_source_names_none(self) -> None:
        """#10 (``OK``): a subject cut over from ``LEGACY(6.0.0)`` rolls back to it with baseline
        ``{6.0.0, NONE, recovery}``. Control (#11's rule): the same baseline naming 7.2.1 is ``ENACTMENT_ROLLBACK``."""

        old = {"mode": "LEGACY", "protocol": "6.0.0"}

        class Case(Rollback):
            MODES = {**Rollback.MODES, "s1": old}

        with fixture_of(Case) as f:
            f.proposal()
            f.prepare()
            f.cutover(f.cutover_record(**{"from": old}))
            f.acceptance("s1", frame=f.frame())
            f.review()
            f.publish_change()
            self.assertEqual(f.state().mode_spec("s1"), NATIVE)
            baseline = {"protocol": "6.0.0", "public_source": "NONE", "recovery": "b" * 40}
            wrong = f.rollback_record(to=old, baseline={**baseline, "protocol": "7.2.1"})
            self.assertEqual(lifecycle_codes(self, f, wrong), {"ENACTMENT_ROLLBACK"})
            f.rollback(f.rollback_record(to=old, baseline=baseline))
            self.assertEqual(f.state().mode_spec("s1"), old)

    def test_14_s5_74_no_unit_transition_out_of_native_into_unclassified(self) -> None:
        """#14 "out of" and S-5 #74: a unit record ``NATIVE`` to ``UNCLASSIFIED`` is ``REF_MODE``, with and without a
        baseline. Control: the same carrier's record to its real LEGACY destination is admitted."""

        with fixture_of(type("Case", (Units,), {"HOME": "s3"})) as f:
            f.exit_carrier()
            unclassified = {"mode": "UNCLASSIFIED"}
            bare = {"unit": "p", "from": NATIVE, "to": unclassified}
            self.assertEqual(lifecycle_codes(self, f, subject_record(f, bare)), {"REF_MODE"})
            self.assertEqual(lifecycle_codes(self, f, f.unit_rollback_record(target=unclassified)), {"REF_MODE"})
            f.cutover(f.unit_rollback_record())


class TwoStays(unittest.TestCase):
    """S-25 (c), units: the cutover that began the current NATIVE stay decides the origin (D3)."""

    def exit(self, f, item, destination, target):
        f.exit_carrier(item, destination)
        f.cutover(f.unit_rollback_record(target=target))
        f.review()
        f.integrate()

    def ungoverned_s4(self, f):
        f.transition("s4", UNGOVERNED, f.release("s4"))
        self.assertEqual(f.state().mode_spec("s4"), UNGOVERNED)

    def test_20_5_subject_stay_then_unit_stay_rolls_back(self) -> None:
        """#20 element 5 (``ADMIT``): native by its subject's cutover from ``LEGACY(7.2.1)``, rolled back, native again by
        its own cutover from ``LEGACY(other)``: the second rollback, into ``LEGACY(other)``, is admitted and
        integrates."""

        with fixture_of(type("Case", (Units,), {"HOME": "s2", "TARGET": OTHER})) as f:
            f.s2_native()
            self.exit(f, "concurrent", "s4", OTHER)
            f.unit_in("s2")
            self.assertEqual(f.state().view.structure.subj("p"), "s2")
            self.exit(f, "demote", "s4", OTHER)
            self.assertEqual(f.state().view.structure.subj("p"), "s4")

    def test_21_3_legacy_unit_stay_then_ungoverned_subject_stay(self) -> None:
        """#21 element 3 (``ENACTMENT_ROLLBACK``): the first stay, by the unit's own cutover from LEGACY, ended by a
        rollback, does not lift the second, by its subject's cutover from UNGOVERNED."""

        with fixture_of(Units) as f:
            f.s2_native()
            f.unit_in("s2")
            self.exit(f, "concurrent", "s4", LEGACY)
            self.ungoverned_s4(f)
            f.prepare_candidate("demote", {"fourth.txt": "fourth subject\n"})
            f.cutover(f.cutover_record(subject="s4", **{"from": UNGOVERNED}))
            f.proposal(subject="s4")
            f.acceptance("s4", frame=f.frame())
            f.review()
            f.publish_change()
            self.assertEqual(f.state().mode_spec("s4"), NATIVE)
            f.exit_carrier("restore", "s1")
            self.assertEqual(lifecycle_codes(self, f, f.unit_rollback_record(target=LEGACY)), {"ENACTMENT_ROLLBACK"})

    def test_21_4_legacy_subject_stay_then_ungoverned_unit_stay(self) -> None:
        """#21 element 4 (``ENACTMENT_ROLLBACK``): the first stay, by its subject's cutover from LEGACY, does not lift
        the second, by the unit's own cutover from UNGOVERNED. ``test_20_5`` is the LEGACY-second control."""

        with fixture_of(type("Case", (Units,), {"HOME": "s2"})) as f:
            f.s2_native()
            self.exit(f, "concurrent", "s4", LEGACY)
            self.ungoverned_s4(f)
            f.unit_in("s2")
            f.exit_carrier("restore", "s1")
            self.assertEqual(lifecycle_codes(self, f, f.unit_rollback_record(target=LEGACY)), {"ENACTMENT_ROLLBACK"})


def no_pass(t, f) -> None:
    """An admitted human ``NO_PASS`` of ``X``, which ends the iteration (I1 end 4)."""

    frame = f.frame()
    basis = [content(f.item, f.state().view.rev(f.item))]
    basis.extend(content(unit, frame.candidate_rev(unit)) for unit in sorted(frame.changed))
    verdict = record("REVIEW", target={"transformation": f.x}, outcome="NO_PASS", actor=f.human(),
                     frame={"transformation": f.x}, basis=basis)
    t.assertIn(verdict["id"], f.by_human(*attested(verdict)).admitted)
    t.assertIsNone(f.w().items.of(f.o.id).pending)


class UnitWaits(unittest.TestCase):
    """The unit form at the real integration (``unit_cutover.conditions``): ``p`` from LEGACY ``s1`` into NATIVE ``s2``."""

    def ready_but_for_the_record(self, f) -> None:
        f.acceptance("s2", frame=f.frame())
        f.review()
        self.assertEqual((f.one().record, f.one().conditions), (None, (True,) * 4 + (False,) * 2))

    def test_27_condition_5_a_record_without_its_list_is_a_wait(self) -> None:
        """#27 condition 5 (``PENDING``): the one fault is the missing quiescence attestation. The closed form refuses
        that record (#3), so conditions 1-4 hold and the integration waits; the same carrier integrates once the list
        is attested. Production reads 5 and 6 from the one admitted record, so 5 is never false alone."""

        with fixture_of(NativeUnit) as f:
            f.proposal()
            f.prepare()
            f.release("p")
            value = dict(f.cutover_record()["fields"])
            value.pop("quiescence")
            self.assertEqual(lifecycle_codes(self, f, subject_record(f, value)), {"SCHEMA_RECORD"})
            self.ready_but_for_the_record(f)
            assert_waits(self, f, {"ENACTMENT_MISSING"})
            f.cutover()
            f.publish_change()
            self.assertEqual(f.state().view.structure.subj("p"), "s2")

    def test_24_1_an_earlier_iterations_record_does_not_count(self) -> None:
        """#24 element 1 (``PENDING``), and element 2 as its control: e1's record does not serve e2, a new iteration of
        the same item; e2's own record lets it enact."""

        with fixture_of(NativeUnit) as f:
            f.proposal()
            f.prepare()
            f.release("p")
            f.cutover()
            e1 = f.task.envelope["task_id"], f.o.id
            no_pass(self, f)
            f.prepare()
            self.assertEqual(f.o.id, e1[1], "the same obligation")
            self.assertNotEqual(f.task.envelope["task_id"], e1[0], "another enactment")
            self.ready_but_for_the_record(f)
            assert_waits(self, f, {"ENACTMENT_MISSING"})
            f.cutover()
            f.publish_change()
            self.assertEqual(f.state().view.structure.subj("p"), "s2")

    def test_s5_62_a_later_lower_status_reaches_a_unit_cutover(self) -> None:
        """S-5 #62, unit leg (``False``): the source subject's status, lowered after the carrier's base, defeats
        condition 1 in the integrating state. Control: all six held before the lowering."""

        with fixture_of(NativeUnit) as f:
            f.qualify()
            f.review()
            f.proposal("PARTIAL")
            self.assertEqual((f.one().missing, f.one().reconstruction.status), ((1,), "PARTIAL"))
            assert_waits(self, f, {"ENACTMENT_CUTOVER"})
            self.assertEqual(f.state().view.structure.subj("p"), "s1")


class ConditionTwo(unittest.TestCase):
    """S-27 at the real integration: condition 2 is the only one missing, and the subject's own current MIGRATION
    equivalence is the control that lets the same carrier integrate."""

    def carrier(self, f, files):
        f.proposal()
        f.prepare(files=files)
        f.cutover()
        f.acceptance("s1", frame=f.frame())
        f.review()
        self.assertNotEqual(*f.one().endpoints)
        self.assertEqual(f.one().missing, (2,))

    def test_28_2_every_changed_parts_equivalence_is_not_the_subjects(self) -> None:
        """#28 element 2 (``False``): both parts of ``s1`` change, each with its own MIGRATION equivalence."""

        class TwoParts(Rollback):
            INITIAL = '''
    [[unit]]
    id = "s1"
    kind = "D3"
    role = "composite"
    scope = [{ prefix = "pkg/" }]
    [[unit]]
    id = "p1"
    part_of = "s1"
    subject = false
    scope = [{ file = "pkg/a.py" }]
    [[unit]]
    id = "p2"
    part_of = "s1"
    subject = false
    scope = [{ file = "pkg/sub/u.py" }]
'''
            AUTHOR_SCOPE = '["ssds.manifest","s1","design"]'
            BLOCK = author_block("work", scope=AUTHOR_SCOPE)

        with fixture_of(TwoParts) as f:
            self.carrier(f, {"pkg/a.py": "a = 2\n", "pkg/sub/u.py": "u = 2\n"})
            frame = f.frame()
            for part in ("p1", "p2"):
                before, after = frame.head_view.rev(part), frame.view.rev(part)
                self.assertNotEqual(before, after)
                f.equivalence(target={"unit": part, "from": before, "to": after, "class": "MIGRATION"})
            self.assertEqual(f.one().missing, (2,))
            assert_waits(self, f, {"ENACTMENT_CUTOVER"})
            f.equivalence()
            f.publish_change()
            self.assertEqual(f.state().mode_spec("s1"), NATIVE)

    def test_32_1_a_consumer_class_equivalence_is_not_enough(self) -> None:
        """#32 element 1 (``False``): ``CONSUMER:REALIZATION`` on the subject's exact endpoints."""

        with premises() as f:
            self.carrier(f, {"pkg/a.py": "a = 2\n"})
            before, after = f.one().endpoints
            f.equivalence(target={"unit": "s1", "from": before, "to": after, "class": "CONSUMER:REALIZATION"})
            assert_waits(self, f, {"ENACTMENT_CUTOVER"})
            f.equivalence()
            f.publish_change()
            self.assertEqual(f.state().mode_spec("s1"), NATIVE)

    def test_32_2_a_vetoed_equivalence_is_not_enough(self) -> None:
        """#32 element 2 (``False``): the exact MIGRATION equivalence holds condition 2, then a ``NOT_EQUIVALENT`` on the
        same target vetoes it (§4.4). The control is the state before the veto, and element 1's integration."""

        with premises() as f:
            self.carrier(f, {"pkg/a.py": "a = 2\n"})
            f.equivalence()
            self.assertEqual(f.one().missing, ())
            f.equivalence(outcome="NOT_EQUIVALENT")
            assert_waits(self, f, {"ENACTMENT_CUTOVER"})


class FrameObligations(unittest.TestCase):
    """S-26 #23: the subject's own obligations in the carrier's frame."""

    @staticmethod
    def kinds(f):
        w = frame_workflow(f)
        return sorted(o.kind for o in w.obligations if w.subject_of(o) == "s1")

    def test_23_1_and_3_none_before_the_record_then_the_subjects_own(self) -> None:
        """#23 element 1 (``frozenset()``) on gated D2, with element 2 as its control, and element 3 (``{ACCEPT(s)}``)
        on D4 with no gate."""

        for domain, gated, after in (("D2", True, ["ACCEPT", "GATE", "REVIEW_REVISION"]), ("D4", False, ["ACCEPT"])):
            with self.subTest(domain=domain), native_fixture(domain, gated=gated) as f:
                if domain == "D2":
                    f.assessed_carrier("item")
                else:
                    f.prepare_candidate("item", {"pkg/a.py": "a = 1\n"})
                self.assertEqual(self.kinds(f), [])
                f.cutover(f.cutover_record())
                self.assertEqual(self.kinds(f), after)


class DesignatedStatus(unittest.TestCase):
    """S-5 #68 at its native consumer, condition 1 of an integrating cutover: no human qualifies for D3 (``acceptors``
    names only agents), so the cutover's designated human records the status. An integrated edit first gives ``s1`` a
    known author: a fresh agent may accept nothing whose author is unknown."""

    def carrier(self, f, *, holder_signs):
        files = {"pkg/a.py": "a = 2\n", "pkg/sub/u.py": "u = 2\n"}
        f.prepare_candidate("again", files)
        f.review()
        f.publish_change()
        f.proposal("PARTIAL")
        f.prepare_candidate("item", files)
        if holder_signs:
            f.cutover(f.cutover_record())
        else:
            f.cutover(f.cutover_record(actor=f.other_human()), private=f.private_b)
        _, issued, _ = f.dispatch("ACCEPT")
        w = f.frame_workflow()
        (o,) = w.of_kind("ACCEPT")
        verdict = f.bind(record("ACCEPTANCE", target=o.target, outcome="PASS", frame={"transformation": f.x},
                                basis=[content("s1", w.s.cur("s1"))]), issued)
        result = f.bind(record("TASK_RESULT", target={"task": issued.envelope["task_id"]}, outcome="COMPLETE",
                               frame={"transformation": f.x}, fields={"slots": dict(NONE_FOUND)}), issued)
        got = f.admit(f.signed(issued, [verdict, result]))
        self.assertIn(verdict["id"], got.admitted, got)
        f.review()

    def case(self, *, designated):
        class Case(NativeRecut):
            DOMAIN = "D3"
            query, one, proposal, other_human = Premises.query, Premises.one, Premises.proposal, Rollback.other_human

            def extra_policy(self):
                holder = self.human() if designated else self.other_human()
                return (f'[domains.D3]\nacceptors = ["class:AGENT"]\ncutover_holders = ["{holder}"]\n'
                        'reconstruction_minimum = "PARTIAL"\n')

            def setUp(self):
                super().setUp()
                self.admission = replace(self.admission, entry_policy=lambda req: None)

        return fixture_of(Case)

    def test_s5_68_the_designated_humans_status_counts_for_condition_1(self) -> None:
        """Element 1 (``PARTIAL``): the holder's status meets the minimum and the cutover integrates."""

        with self.case(designated=True) as f:
            self.carrier(f, holder_signs=True)
            self.assertEqual((f.one().reconstruction.status, f.one().missing), ("PARTIAL", ()))
            f.publish_change()
            self.assertEqual(f.state().mode_spec("s1"), NATIVE)

    def test_s5_68_another_humans_status_does_not(self) -> None:
        """Element 2 (``OPAQUE``): the same status by a human who is not the holder is a candidate only, and condition 1
        alone keeps the cutover waiting."""

        with self.case(designated=False) as f:
            self.carrier(f, holder_signs=False)
            self.assertEqual((f.one().reconstruction.status, f.one().missing), ("OPAQUE", (1,)))
            assert_waits(self, f, {"ENACTMENT_CUTOVER"})


class UngovernedSourceFrame(unittest.TestCase):
    def test_s5_71_1_an_ungoverned_source_transition_travels_in_the_carriers_frame(self) -> None:
        """S-5 #71 element 1 (``ENACTMENT_FRAME``), ``UNGOVERNED`` to ``LEGACY`` (``/3``, L8k's form): the admitted frame
        and a foreign one are refused. Control: the same record in the carrier's frame is admitted and the move
        integrates."""

        with fixture_of(l8k.UngovernedSourceMove) as f:
            f.prepare_change("item", l8k.INITIAL, l8k.MOVED)
            f.review()

            def transition(frame):
                r = record("MODE_TRANSITION", target=None, actor=f.human(), frame=frame,
                           fields={"unit": "p", "from": UNGOVERNED, "to": l8k.DESTINATION_MODE})
                return with_id({**r, "recorded_at": f"2026-01-01T00:00:{f.last().position:02d}Z"})

            for frame in ("ADMITTED", {"transformation": "sha256:" + "f" * 64}):
                with self.subTest(frame=frame):
                    self.assertEqual(lifecycle_codes(self, f, transition(frame)), {"ENACTMENT_FRAME"})
            rec = transition({"transformation": f.x})
            f.admission.admit_lifecycle(rec, sshsig(f.private, f.admission.lifecycle_message(rec)), f.head())
            f.publish_change()
            self.assertEqual(f.state().view.structure.subj("u"), "s2")


class UnitExitDomain(unittest.TestCase):
    def test_s5_73_78_a_unit_exit_into_another_domain_is_refused(self) -> None:
        """S-5 #73 and #78 element 1, the unit-exit (7b-iii) control: ``p`` leaves NATIVE ``s3`` (D3) for a LEGACY ``s4``
        declared D2. ``STRUCT_DOMAIN_RELEASE`` is the built ``SCHEMA_UNSUPPORTED`` (index note M2, SD-111): no frame, no
        move to approve, nothing moved. ``STRUCT_MODE_MIXED`` stands beside it because no legal crossing covers the
        move. Control: the same exit inside D3 is a legal crossing. #78's positive move stays with SD-111."""

        home = layout("s3")
        with fixture_of(type("Case", (Units,), {"HOME": "s3"})) as f:
            moved = layout("s4").replace('id = "s4"\nkind = "D3"', 'id = "s4"\nkind = "D2"')
            text = f.manifest()
            with self.assertRaisesRegex(AssertionError, "SCHEMA_UNSUPPORTED"):
                f.prepare_candidate("item", {".ssds/manifest.toml": text.replace(home, moved)})
            frame = f.frame()
            self.assertEqual((frame.no_frame, {x.code for x in frame.structural.findings}),
                             ("ill-formed", {"SCHEMA_UNSUPPORTED", "STRUCT_MODE_MIXED"}))
            self.assertNotIn("p", frame.structural.mode_moves[0])
            self.assertEqual(f.state().view.structure.subj("p"), "s3")
            control = f.exit_carrier()
            self.assertEqual(control.structural.mode_moves[0]["p"].destination, "s4")


# -- S-28: an uncertainty at X's integration (SD-225, SD-227) --------------------------------------------------------


class ItemInterim(l9b.UncertaintyDrift):
    """An item's route-1 candidate with a passing ``REVIEW(X)`` recording its uncertainty."""

    test_a_drifted_cause_waits_for_a_review_that_records_it = None

    def reviewed(self, cause):
        result, x = self.submitted()
        self.assertEqual(self.w().conformance(result["id"]).uncertainty, (self.item.id, cause), "the premise")
        issued = next(i for i in self.issued if i.envelope["task_id"] == result["binding"]["task"])
        recorded = {"obligation": self.item.id, "cause": cause}
        req, bound, _ = self.reviewer_request(x, self.verdict(x, uncertainty=recorded, basis=self.judged(x)))
        self.assertIn(bound["id"], self.admission.admit(req, self.head()).admitted)
        return result, x, issued

    def assert_pending_without_a_route(self, x) -> None:
        w = self.w()
        item = w.items.of(self.item.id)
        self.assertEqual((item.pending.transformation, item.candidate_end), (x, None))
        self.assertEqual([o for o in w.obligations if o.kind == "REVALIDATE"], [])
        self.assertEqual(w.discharge(self.review_obligation(x)), "DISCHARGED")
        self.assertEqual(w.s.integrated, {}, "no attempt yet")

    def test_41_1_a_recorded_current_cause_leaves_x_pending(self) -> None:
        """#41 element 1 (``PENDING``, no route). Control: the same history after the cause drifts derives
        ``REVALIDATE(review)`` (element 5)."""

        self.corrupt()
        _, x, _ = self.reviewed("NO_ACCEPTED_PUBLICATION")
        self.assert_pending_without_a_route(x)
        self.publish()
        self.assertEqual(len([o for o in self.w().obligations if o.kind == "REVALIDATE"]), 1)

    def test_39_40_3_41_3_no_current_uncertainty_pends_then_integrates(self) -> None:
        """#41 element 3 (``PENDING``, no route), then #40 element 3 and #39 (``INTEGRATE``, nothing carried): the
        review recorded ``UNPARSEABLE``, then the root was deleted, so ``X``'s result states no current uncertainty."""

        self.publish()
        self.corrupt()
        result, x, issued = self.reviewed("UNPARSEABLE")
        (self.product / ROOT_PATH).unlink()
        self.admission.absorb(self.entries(), commit(self.product, "the memory is removed"))
        self.assertIsNone(self.w().conformance(result["id"]).uncertainty, "the premise")
        self.assert_pending_without_a_route(x)
        got = self.integrate(self.admission_with_publisher(), issued, result)
        self.assertEqual((got.decision, got.reasons, got.refused), ("ACCEPT", (), ()), got)
        w = self.w()
        self.assertEqual(w.s.integrated, {issued.envelope["task_id"]: got.position})
        self.assertIsNone(w.conformance(w.current_result(x)).uncertainty, "nothing unaccepted is integrated")


    def test_42_rule_without_any_review_neither_branch_applies(self) -> None:
        """#42's rule only (``PENDING``, no route): the cause drifts while ``X`` has no review. #42's own input, a
        ``NO_PASS``, is not executed here: an adverse review ends ``X`` (I1 end 4)."""

        self.corrupt()
        _, x = self.submitted()
        self.publish()
        w = self.w()
        item = w.items.of(self.item.id)
        self.assertEqual((item.pending.transformation, item.candidate_end), (x, None))
        self.assertEqual([o for o in w.obligations if o.kind == "REVALIDATE"], [])


class ContractInterim(l7f_contract.Ends):
    """A principal's ``CONTRACT`` candidate with a passing ``REVIEW(X)`` recording its uncertainty."""

    def move_root(self, text) -> None:
        """A foreign push rewriting the memory root (deleting it for ``None``), absorbed by the procedure."""

        if text is not None:
            self.foreign({ROOT_PATH: text})
        else:
            git(self.product, "checkout", "-q", "--detach", self.head())
            (self.product / ROOT_PATH).unlink()
            git(self.product, "update-ref", l7d.INTEGRATION_REF, commit(self.product, "the memory is removed"))
        self.put(self.human_note(), set_ref=False)

    def recorded(self, cause):
        result, x, cand, issued = self.pending_x()
        self.assertEqual(self.wf().conformance(result["id"]).uncertainty, (self.o.id, cause), "the premise")
        got, _ = self.review(x, uncertainty={"obligation": self.o.id, "cause": cause})
        self.assertEqual(got.refused, (), got)
        return result, x, cand, issued

    def assert_pending_without_a_route(self, x) -> None:
        w, reading = self.wf(), self.candidate_reading()
        self.assertEqual((reading.pending.transformation, reading.candidate_end), (x, None))
        self.assertEqual([o for o in w.obligations if o.kind == "REVALIDATE"], [])
        self.assertNotEqual(w.readiness(self.o).state, "READY")
        self.assertNotIn(self.o.id, self.ready())
        self.assertEqual(w.s.integrated, {}, "no attempt yet")

    def test_41_2_a_recorded_current_cause_leaves_x_pending(self) -> None:
        """#41 element 2 (``PENDING``, no route). Control: the same history after the cause drifts ends ``X`` "4 review
        lost" with ``CONTRACT`` ready (element 6)."""

        self.move_root(GARBAGE)
        _, x, _, _ = self.recorded("NO_ACCEPTED_PUBLICATION")
        self.assert_pending_without_a_route(x)
        self.publish()
        self.assertTrue(self.candidate_reading().candidate_end[0].startswith("4 review lost"))
        self.assertEqual(self.wf().readiness(self.o).state, "READY")

    def test_40_4_41_4_no_current_uncertainty_pends_then_integrates(self) -> None:
        """#41 element 4 (``PENDING``, no route), then #40 element 4 (``INTEGRATE``)."""

        self.publish()
        self.move_root(GARBAGE)
        result, x, cand, issued = self.recorded("UNPARSEABLE")
        self.move_root(None)
        self.assertIsNone(self.wf().conformance(result["id"]).uncertainty, "the premise")
        self.assert_pending_without_a_route(x)
        got = self.put(self.integrating(issued, cand))
        self.assertEqual((got.decision, got.reasons, got.refused), ("ACCEPT", (), ()), got)
        self.assertEqual(self.wf().s.integrated, {issued.envelope["task_id"]: got.position})


    def test_42_rule_without_any_review_neither_branch_applies(self) -> None:
        """#42's rule only, the ``CONTRACT`` candidate (see ``ItemInterim``)."""

        self.move_root(GARBAGE)
        _, x, _, _ = self.pending_x()
        self.publish()
        self.assert_pending_without_a_route(x)


for _cls in (ItemInterim, ContractInterim):
    for _name in [n for n in dir(_cls) if n.startswith("test_") and n not in vars(_cls)]:
        setattr(_cls, _name, None)  # the inherited tests run in their own modules
del _cls, _name


class TwoUncertainParts(ItemLevelBuild):
    def uncertain_part(self, index, files, cause) -> None:
        """A part whose result states a route-1 uncertainty at ``cause``, its review recording it, then integrated."""

        from ssds.dispatcher.requests import integration_request

        part = self.w().items.all[0].parts[index]
        issued = self.issue_for(part.obligation)
        git(self.product, "checkout", "-q", "--detach", self.head())
        cand, head = self.candidate(files), self.head()
        x = transformation_id(head, cand)
        result = self.bind(record("TASK_RESULT", target={"task": issued.envelope["task_id"], "candidate": cand,
                                                         "base": head, "transformation": x}, outcome="COMPLETE",
                                  frame={"transformation": x}, fields={"slots": dict(l3d.UNAVAILABLE)}), issued)
        self.assertEqual(self.put(self.signed(issued, [result])).decision, "ACCEPT")
        c = self.w().conformance(result["id"])
        self.assertEqual((c.route, c.uncertainty), (1, (part.obligation.id, cause)), "the premise")
        verdict = self.part_verdict(x)
        verdict = with_id({**{k: v for k, v in verdict.items() if k != "id"},
                           "fields": {"memory_uncertainty": {"obligation": part.obligation.id, "cause": cause}}})
        req, bound, _ = self.reviewer_request(x, verdict, slots=NONE_FOUND)
        self.assertIn(bound["id"], self.put(req).admitted)
        got = self.put(integration_request(issued, cand, len(self.entries()) - 1, self.head()))
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)

    def test_45_two_recorded_uncertain_parts_leave_nothing_carried(self) -> None:
        """#45 (``(True, True)``: at most one, and none): two parts integrate uncertain results at two causes, each
        review recording its own; the cause of the first has drifted by the item-level review. Nothing is carried,
        so template 5 refuses a review carrying either member and admits one without it."""

        partition_spent(self)
        self.foreign({ROOT_PATH: GARBAGE})
        self.put(self.human_note(), set_ref=False)
        first = self.w().items.all[0].parts[0].obligation.id
        self.uncertain_part(0, {"records.md": "# Records\nThe part.\n"}, "NO_ACCEPTED_PUBLICATION")
        self.publish()
        second = self.w().items.all[0].parts[1].obligation.id
        self.uncertain_part(1, {}, "UNPARSEABLE")
        w = self.w()
        item = w.items.all[0]
        self.assertEqual(item.route.route, "item-level-review")
        self.assertEqual(w.item_level_carried(item.item_level_target), [])
        for obligation, cause in ((first, "NO_ACCEPTED_PUBLICATION"), (second, "UNPARSEABLE")):
            member = {"memory_uncertainty": {"obligation": obligation, "cause": cause}}
            got, verdict, _ = self.by_reviewer(self.item_review(), self.item_verdict(item.item_level_target,
                                                                                    fields=member))
            self.assertEqual(dict(got.refused).get(verdict["id"]), RETAINED, got)
        got, verdict, _ = self.by_reviewer(self.item_review(), self.item_verdict(item.item_level_target))
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        self.assertEqual(self.w().items.all[0].discharge(), "DISCHARGED")


class CarriedOnceMore(CarriedBuild, BriefBuild, unittest.TestCase):
    """#46-#48 at ``Workflow.item_level_carried`` and Admission's template-5 clause on the trial of an item-level review.
    The ledgers are hand-built (``test_gate_lift_l9c_derivation``), not admitted: #47's earlier integration carries an
    unrecorded uncertainty, which Admission refuses since SD-227; #46 and #48 reuse the same histories."""

    def assert_nothing_carried(self, f, member) -> None:
        target = f.item().item_level_target
        self.assertIsNotNone(target, "the premise: every required part has integrated")
        self.assertEqual(f.w().item_level_carried(target), [])
        self.assertEqual(f.refusals([self.item_review(target)]), set())
        present = self.item_review(target, uncertainty=member)
        self.assertEqual(f.refusals([present]), {present["id"]})

    def test_46_an_unintegrated_iteration_is_not_judged_work(self) -> None:
        """#46 (``[]``), the model's ``ITER2``: the part's first iteration states cause A and ends on a ``NO_PASS``; its
        second states cause B, recorded by its passing review, and integrates."""

        f = MemPartFlow(family("FF-001"))
        f.partitioned()
        f.sc.absorb({ROOT_PATH: GARBAGE})
        part = f.item().parts[0]
        x, cand, rid = f.part_result(part, {"records.md": "# Part, first\n"}, UNAVAILABLE_SLOTS)
        a = f.w().conformance(rid).uncertainty
        self.assertEqual(a, (part.obligation.id, "UNPARSEABLE"))
        before, after = f.sc.view(), f.sc.view(cand)
        changed = [u for u in after.structure.units if u not in before.structure.units or before.rev(u) != after.rev(u)]
        f.sc.admit(judgment("REVIEW", {"transformation": x}, "NO_PASS", actor=HUMAN, frame={"transformation": x},
                            basis=[content(u, after.rev(u)) for u in sorted(changed)]
                            + [content("plan.work.item", f.sc.rev("plan.work.item"))]))
        self.assertIsNone(f.item().parts[0].pending, "the first iteration ended")
        f.sc.absorb({ROOT_PATH: memory(family("FF-001"), schema="2")})
        x2, cand2, rid2 = f.part_result(f.item().parts[0], {"records.md": "# Part, second\n"}, UNAVAILABLE_SLOTS)
        b = f.w().conformance(rid2).uncertainty
        self.assertEqual(b, (part.obligation.id, "UNSUPPORTED_SCHEMA"))
        f.part_review(x2, cand2, {"obligation": b[0], "cause": b[1]})
        f.integrate(x2, cand2)
        y, ycand, _ = f.part_result(f.item().parts[1], {})
        f.part_review(y, ycand)
        f.integrate(y, ycand)
        self.assertEqual(len(f.item().parts[0].enactments), 2)
        self.assert_nothing_carried(f, {"obligation": a[0], "cause": a[1]})

    def test_47_only_the_latest_integration_of_a_part_is_judged(self) -> None:
        """#47 (``[]``): the part's first integration left its uncertainty unrecorded, which is carried (the control);
        the part integrates again with its uncertainty recorded, and nothing is carried."""

        f, _, found = self.uncertain_part(recorded=False)
        self.assertEqual(f.w().item_level_carried(f.item().item_level_target), [found])
        x, cand, _ = f.part_result(f.item().parts[0], {"records.md": "# Part, again\n"}, UNAVAILABLE_SLOTS)
        f.part_review(x, cand, found)
        f.integrate(x, cand)
        self.assertEqual(f.item().parts[0].latest_integrated.transformation, x)
        self.assert_nothing_carried(f, found)

    def test_48_a_re_attested_enactment_is_read_on_its_current_result(self) -> None:
        """#48 (``[]``): the first result states an uncertainty no review records; the current result, its
        re-attestation, states none. Control: ``test_47``'s first reading, the same unrecorded first result with no
        re-attestation, is carried."""

        f, _, _, (first, _), current = self.history()
        e = f.item().parts[0].latest_integrated
        c = f.w().conformance(first)
        self.assertEqual((e.result, f.w().current_result(e.transformation)), (first, current))
        self.assertEqual((c.route, c.uncertainty[1]), (1, "UNPARSEABLE"))
        self.assert_nothing_carried(f, {"obligation": c.uncertainty[0], "cause": c.uncertainty[1]})


class StructuralOnlyUntil(Section18Ledger):
    """441cf5c N8's "until" legs (Phase G plan §4; Manual §18.2, §18.5): a foreign change to one structural
    declaration, governance-affecting, leaves ``aff(Q)`` with ``ok`` false until the delta is adopted or realigned. The
    delta is ``guide``'s scope gaining an unowned file, so it changes no domain and F16 does not apply."""

    KEY = ("guide", "scope")

    def delta(self):
        before = self.derived()
        self.assertTrue(before.ok("guide"))
        original = self.manifest_text()
        wide = original.replace('scope = [{ path = "guide.md" }]',
                                'scope = [{ path = "guide.md" }, { path = "notes.md" }]', 1)
        self.absorb({"notes.md": "notes\n"})
        self.absorb(manifest=wide)
        self.assert_quarantined(before.s.cur("guide"))
        absorption, value = self.derived().s.current_delta(self.KEY)
        return original, before.s.cur("guide"), {"absorption": absorption, "key": list(self.KEY)}, value

    def assert_quarantined(self, rev) -> None:
        d = self.derived()
        self.assertEqual(set(d.s.s0.quarantine), {self.KEY})
        self.assertTrue(d.s.s0.governance_affecting(self.KEY))
        self.assertIn("guide", d.s.s0.affected_subjects)
        for subject in d.s.s0.affected_subjects:  # ``ssds.unclassified`` too: the scope takes the file from it
            self.assertFalse(d.ok(subject), subject)
        self.assertEqual(d.s.cur("guide"), rev, "the revision is read by the admitted structure")

    def assert_released(self) -> None:
        d = self.derived()
        self.assertEqual((set(d.s.s0.quarantine), d.s.s0.affected_subjects, d.ok("guide")), (set(), frozenset(), True))

    def test_441cf5c_n8_until_adopted(self) -> None:
        """A human's attested ``ABSORB`` adopting the delta ends it; the ``REJECT`` it supersedes
        did not."""

        _, rev, target, value = self.delta()
        reject = self.disposition("REJECT", target)
        self.assertIn(reject["id"], self.submit(attested(reject)).admitted)
        self.assert_quarantined(rev)
        absorb = self.disposition("ABSORB", target, supersedes=[reject["id"]])
        element = {**target, "value": decl_to_json({self.KEY: value})["units"]["guide"]["scope"]}
        got = self.submit(attested(absorb), adopted=[element])
        self.assertIn(absorb["id"], got.admitted, got)
        self.assert_released()
        self.assertEqual(self.derived().s.h.sigma(self.derived().s.n)[self.KEY], value, "adopted into the structure")

    def test_441cf5c_n8_until_realigned(self) -> None:
        """A change restoring the declaration to the effective structure ends it; the ``REJECT`` asking for that change
        does not."""

        original, rev, target, _ = self.delta()
        sigma = self.derived().s.h.sigma(self.derived().s.n)[self.KEY]
        reject = self.disposition("REJECT", target)
        self.assertIn(reject["id"], self.submit(attested(reject)).admitted)
        self.assert_quarantined(rev)
        self.absorb(manifest=original)
        self.assert_released()
        self.assertEqual(self.derived().s.h.sigma(self.derived().s.n)[self.KEY], sigma, "the structure never moved")


class ExternalCarrier(l8i.SignedCarrier):
    """A signed ``/2`` carrier whose admitted tree also holds a git-pinned ``EXTERNAL`` unit, ``model``."""

    INITIAL = l8i.NESTED + step8c.external(step8c.GIT).replace("[[unit]]", "\n[[unit]]", 1)
    for _name in ("triple", "admitted", "pin_git", "consultation", "importing", "as_human"):
        locals()[_name] = getattr(step8c.External, _name)


class ExternalInAFrame(unittest.TestCase):
    def test_14_60_external_records_in_a_pending_candidates_frame(self) -> None:
        """Q14, the open ADMITTED-frame rule for ``EXTERNAL_*`` (8c-ii's check, N1). A characterization, not an accepted
        rule: no text requires the admitted frame, and both kinds are admitted in a real pending candidate's. While it
        is pending the admitted state's reliance is unchanged, and an admitted-frame import cannot rest on the frame's
        consultation. Once it integrates, the framed import counts, as any frame acceptance does."""

        with holder(ExternalCarrier) as f:
            parent = f.acceptance("s1")
            promoted, _ = f.prepare_change("item", l8i.NESTED, l8i.PROMOTED)
            f.review()
            f.acceptance("p", frame=promoted, basis=f.source_basis(parent))
            frame, admitted_state = {"transformation": f.x}, f.state
            f.state = f.derive  # the external helpers read a derivation

            def sent(rec):
                return f.composed().admit(f.issuer.sign(f.request(
                    [rec], base_position=len(f.entries()) - 1, base_commit=f.head())))

            framed = with_id({**f.consultation(n=11), "frame": frame})
            self.assertIn(framed["id"], sent(framed).admitted)
            resting = f.importing(framed["id"])
            refused = dict(f.as_human(resting).refused)[resting["id"]]
            self.assertIn("REF_RECORD", refused)
            observed = f.consultation(n=12)
            self.assertIn(observed["id"], sent(observed).admitted)
            before = f.derive().valid("model")
            imported = with_id({**f.importing(observed["id"]), "frame": frame})
            self.assertIn(imported["id"], f.as_human(imported).admitted)
            self.assertEqual((before, f.derive().valid("model")), (F, F), "pending: it acts in its frame only")
            f.state = admitted_state
            f.publish_change()
            self.assertEqual(f.derive().valid("model"), T, "integrated: no admitted-frame import exists, and it counts")


if __name__ == "__main__":
    unittest.main()
