"""Amendment A21 (SD-125, SD-302, SD-306, SD-308, SD-311, SD-313; register S-46): provisional reliance on a subject
with no acting acceptance, on schema-2 ``ssds-rules/4`` (REREVIEW/A20/A21 detailing revision 3d, §4, §7.4).

Every history is signed: records go through the real Admission, and values are read from the real ``Support``,
status, ``blocked`` and brief owners. No support, mode, tenure or workflow fact is seeded. The two exceptions §7.1
allows are mutant runs (outside this module) and the one structural guard of C2-14 below. On ``/4`` a ``NATIVE``
subject is reached from a deployed-mode genesis: a cover subject is cut over and the subject is then declared over its
bytes (``_a21_fixture.Ledger``, N5, revision 3g). The frozen ``/1``-``/3`` contrasts (no cutover there) and X4's
``UNCLASSIFIED`` mode (no writer) keep a genesis-declared start with the claim limit the fixture states.
Cells that need a transformation frame (L13, L14, C2-8, C2-10, R11's pre-tenure acceptance) are in
``test_a21_frames``; the gate cells (C2-2, C2-11, C2-12, C2-10's P control, A21-I3's gate showing, A21-I4's
cross-process core) are ``Gated`` below.
"""
from unittest import mock

from ssds.derivation import F, P, T, queries
from ssds.derivation.state import RECONSTRUCTION_STATUSES
from ssds.ledger.read import with_id

from ._a21_fixture import LEGACY, UNGOVERNED, Ledger, native, path_unit
from ._fixtures import record, sshsig
from ._scenario import attested, challenge, content, validity

LINE = "no acting acceptance: provisional under A21 term ({})"
THROUGH = "provisional through {}: no acting acceptance (A21 term ({}))"


def a21_lines(reasons):
    return [r for r in reasons if "A21 term" in r]


# -- leg 1, LEGACY(p) ---------------------------------------------------------------------------------------------


class Leg1(Ledger):
    """``guide`` (D3) is ``LEGACY``, never imported; ``code`` (D4) is ``NATIVE`` and relies on it."""

    MODES = {"guide": LEGACY, "code": native(), "*": UNGOVERNED}

    def consumer(self, *, stamp=None):
        rec = self.relying("code", "guide", stamp=stamp)
        return rec, self.as_human(*attested(rec))

    def test_e1_l6_never_imported_is_provisional_and_n4_is_admitted_at_p(self):
        d = self.d()
        self.assertEqual((d.s.mode("guide"), d.acceptances("guide")), ("LEGACY", []))
        self.assertEqual((d.valid("guide"), d.reliance("guide").term), (P, 1))
        self.assertEqual(queries.status(self.w(), "guide"), "provisional")
        rec, got = self.consumer()
        self.assertEqual((got.decision, got.admitted), ("ACCEPT", (rec["id"], attested(rec)[1]["id"])), got)
        d = self.d()
        self.assertEqual((d.current(rec["id"]), d.acceptances("code"), d.valid("code")), (P, [rec["id"]], P))
        self.assertIsNone(d.reliance("code"), "an acting member: the ordinary equation")
        self.assertEqual(queries.status(self.w(), "code"), "provisional")

    def test_l7_an_import_of_an_older_revision_is_provisional(self):
        """GR6's L7: the import names an older revision (A19's stale import), so it leaves ACC and the fallback
        joins."""
        old = self.legacy_import("guide")
        d = self.d()
        self.assertEqual((d.acceptances("guide"), d.valid("guide"), d.reliance("guide")), ([old["id"]], T, None))
        self.move("guide.md", "# Guide\n\n## Introduction\n\nHello again.\n\n## Usage\n\nRun it.\n")
        d = self.d()
        self.assertNotEqual(d.s.cur("guide"), old["target"]["rev"])
        self.assertEqual((d.acceptances("guide"), d.valid("guide"), d.reliance("guide").term), ([], P, 1))

    def test_l4_a_challenged_or_superseded_import_stays_f_and_n5_is_refused(self):
        """L4 and N5: an acting import under a standing blocking challenge is not current, and an acting member
        disables the fallback (M-nonact); a consumer relying on it is refused STALE_BASIS."""
        imported = self.legacy_import("guide")
        self.assertEqual(self.d().valid("guide"), T)
        c = challenge({"record": imported["id"]}, actor=self.human_b())
        self.took(c, private=self.private_b, actor=self.human_b())
        d = self.d()
        self.assertTrue(d.s.acts(imported["id"]))
        self.assertEqual((d.acceptances("guide"), d.current(imported["id"])), ([imported["id"]], F))
        self.assertEqual((d.valid("guide"), d.reliance("guide")), (F, None))
        rec, got = self.consumer()
        self.assertIn("STALE_BASIS", dict(got.refused).get(rec["id"], ()), got)
        self.assertEqual(a21_lines(queries.blocked(self.w(), "guide")["reasons"]), [])

    def test_l3_an_import_withheld_by_a_loss_boundary_stays_f_and_n5_is_refused(self):
        imported = self.legacy_import("guide")
        self.lose_tip()
        d = self.d()
        self.assertTrue(d.s.acts(imported["id"]))
        self.assertFalse(d.s.cont(imported["id"]))
        self.assertEqual((d.acceptances("guide"), d.valid("guide"), d.reliance("guide")), ([imported["id"]], F, None))
        self.assertIn(f"acceptance {imported['id']} withheld by a loss boundary",
                      queries.blocked(self.w(), "guide")["reasons"])
        rec, got = self.consumer()
        self.assertIn("STALE_BASIS", dict(got.refused).get(rec["id"], ()), got)

    def test_l15_a_status_record_on_a_legacy_subject_changes_nothing(self):
        """C2-13's L15: term (1) gives P whatever the status; term (3) does not apply."""
        for n, status in enumerate(RECONSTRUCTION_STATUSES):
            with self.subTest(status):
                self.proposal(status, "guide", stamp=f"2026-12-11T00:00:0{n}Z")
                d = self.d()
                self.assertEqual((d.valid("guide"), d.reliance("guide")), (P, d.reliance("guide")))
                self.assertEqual(d.reliance("guide").term, 1)

    def test_a21_i1_subject_line_and_contrasts(self):
        w = self.w()
        self.assertEqual(a21_lines(queries.blocked(w, "guide")["reasons"]), [LINE.format(1)])
        imported = self.legacy_import("guide")
        self.assertEqual(a21_lines(queries.blocked(self.w(), "guide")["reasons"]), [], "T: no A21 line")
        c = challenge({"record": imported["id"]}, actor=self.human_b())
        self.took(c, private=self.private_b, actor=self.human_b())
        self.assertEqual(self.d().valid("guide"), F)
        self.assertEqual(a21_lines(queries.blocked(self.w(), "guide")["reasons"]), [], "F: no A21 line")

    def test_a21_i2_dependent_lines_name_the_a21_subject_transitively(self):
        rec, got = self.consumer()
        self.assertIn(rec["id"], got.admitted, got)
        w = self.w()
        self.assertEqual(a21_lines(queries.blocked(w, "code")["reasons"]), [THROUGH.format("guide", 1)])
        stale = queries.stale(w, "code")["failing_entries"]
        self.assertEqual([(e["record"], e["entry"]["mode"], e["sat"]) for e in stale], [(rec["id"], "validity", "P")])


    def test_a21_i3_t_contrast_relying_on_the_a21_subject_has_no_dependent_line(self):
        """A21-I3's T contrast at ``blocked`` (M-guard): ``code`` relies on ``guide`` through one acceptance and is
        T through another, so no dependent line; ``valid(code) == P`` guards the walk."""
        rec, _ = self.consumer()
        self.accept("code", stamp="2026-12-11T00:00:05Z")
        d = self.d()
        self.assertEqual((d.current(rec["id"]), d.valid("code")), (P, T))
        self.assertEqual(a21_lines(queries.blocked(self.w(), "code")["reasons"]), [])


class Leg1Transitive(Leg1):
    """A second consumer ``c2`` relying only on ``code`` (no ``reliance`` of its own) is named through it."""

    UNITS = path_unit("c2")
    FILES = {"c2.md": "c2\n"}
    MODES = {**Leg1.MODES, "c2": native()}

    def test_a21_i2_two_hops(self):
        rec, _ = self.consumer()
        second = self.relying("c2", "code")
        self.took(*attested(second))
        d = self.d()
        self.assertEqual((d.valid("code"), d.reliance("code"), d.valid("c2"), d.reliance("c2")), (P, None, P, None))
        self.assertEqual(a21_lines(queries.blocked(self.w(), "c2")["reasons"]), [THROUGH.format("guide", 1)])


class Leg1Required(Ledger):
    """L10 (M-R2): ``j0`` is bound by the domain's required judgment kinds: D3 requires a REVIEW, none exists, so
    the never-imported LEGACY ``guide`` stays F although term (1) holds."""

    MODES = Leg1.MODES
    DOMAIN_EXTRA = {"D3": 'required_judgments = ["REVIEW"]\n'}

    def test_l10_a_missing_required_judgment_kind_keeps_f(self):
        d = self.d()
        self.assertEqual(d.s.policy.get("D3", "required_judgments"), ["REVIEW"])
        self.assertEqual((d.acceptances("guide"), d.reliance("guide").term, d.valid("guide")), ([], 1, F))


class Leg1Frozen(Leg1):
    """C2-14's activation contrasts: frozen /1-/3 and schema-1 /4 keep F (R-3). The relying consumer is refused
    STALE_BASIS there, as before A21."""

    SYSTEM, SCHEMA2 = "ssds-rules/1", False

    def test_e1_l6_never_imported_is_provisional_and_n4_is_admitted_at_p(self):
        d = self.d()
        self.assertEqual((d.s.h.ruleset(d.s.n)["system"], d.s.h.schema(d.s.n)), (self.SYSTEM, 1 if not self.SCHEMA2 else 2))
        self.assertEqual((d.valid("guide"), d.reliance("guide")), (F, None))
        self.assertNotEqual(queries.status(self.w(), "guide"), "provisional")
        rec, got = self.consumer()
        self.assertIn("STALE_BASIS", dict(got.refused).get(rec["id"], ()), got)
        self.assertEqual(a21_lines(queries.blocked(self.w(), "guide")["reasons"]), [])

    test_l7_an_import_of_an_older_revision_is_provisional = None
    test_l4_a_challenged_or_superseded_import_stays_f_and_n5_is_refused = None
    test_l3_an_import_withheld_by_a_loss_boundary_stays_f_and_n5_is_refused = None
    test_l15_a_status_record_on_a_legacy_subject_changes_nothing = None
    test_a21_i1_subject_line_and_contrasts = None
    test_a21_i2_dependent_lines_name_the_a21_subject_transitively = None
    test_a21_i3_t_contrast_relying_on_the_a21_subject_has_no_dependent_line = None


class Leg1Frozen2(Leg1Frozen):
    SYSTEM = "ssds-rules/2"


class Leg1Frozen3(Leg1Frozen):
    SYSTEM = "ssds-rules/3"


class Leg1Schema1(Leg1Frozen):
    SYSTEM = "ssds-rules/4"


class NativeUnreachable1(Ledger):
    """Revision 3h (n5c), the source-bound stop of the ``/1``-``/3`` ``NATIVE`` contrasts. From a deployed-mode
    genesis (no ``NATIVE`` declared, so no widening), every writer of a subject's mode on ``/1``-``/3`` refuses
    ``NATIVE``, through the real lifecycle Admission (``engine.admit_lifecycle``):

    - the cutover form: ``cutover.transition_problems`` l.119-120, "SCHEMA_UNSUPPORTED: subject cutover requires the
      /4 fixture system" (and ``history._entry_system_problem`` l.850-852 on replay);
    - the plain subject form: ``mode_moves.subject_mode_problems`` l.300-301, "a transition to or from NATIVE is a
      cutover or a rollback (step 7)".

    The other writers cannot produce it either: genesis admits only ``SHADOW_MODES`` (``genesis.py`` l.61, 240, 413;
    the widened classes pin that refusal); a unit cutover and a rollback are ``/4`` only
    (``history._entry_system_problem`` l.847-852); the system cannot change to or from ``/3`` or ``/4``
    (``history._system_problem`` l.868-870); and a newly declared subject takes only a covering subject's admitted
    mode or the deployed ``"*"`` default (``modes.initial_modes`` l.65-74), so with no ``NATIVE`` subject there are no
    ``NATIVE`` bytes to inherit. ``NATIVE`` on ``/1``-``/3`` is therefore reachable only from a genesis the deployed
    genesis refuses, and the contrasts (``Leg1Frozen``, ``Leg1Frozen2``, ``Leg1Frozen3``, ``Leg3Frozen``) keep their
    claim limit. ``UNCLASSIFIED`` (X4's mode leg) is refused by the same plain-form owner (l.302-303) on every
    system, ``/4`` included (``UnclassifiedUnreachable4``)."""

    SYSTEM, SCHEMA2 = "ssds-rules/1", False
    MODES = {"guide": LEGACY, "code": UNGOVERNED, "*": UNGOVERNED}

    def lifecycle_refusal(self, fields, frame="ADMITTED"):
        from dataclasses import replace
        from ssds.admission.request import EntryInvalid
        before = self.admission
        self.admission = replace(before, lifecycle_kinds=before.lifecycle_kinds | {"MODE_TRANSITION"})
        try:
            rec = with_id({**record("MODE_TRANSITION", target=None, actor=self.human(), frame=frame, fields=fields),
                           "ruleset": dict(self.d().s.h.ruleset(len(self.entries()) - 1))})
            with self.assertRaises(EntryInvalid) as refused:
                self.admission.admit_lifecycle(rec, sshsig(self.private, self.admission.lifecycle_message(rec)),
                                               self.baseline)
            return str(refused.exception)
        finally:
            self.admission = before

    def test_no_writer_produces_native_from_a_deployed_genesis(self):
        from .test_phase_g_7a_schema import fields as cutover_fields
        d, entries = self.d(), len(self.entries())
        self.assertEqual(d.s.h.ruleset(d.s.n)["system"], self.SYSTEM)
        modes = {s: d.s.mode(s) for s, u in d.s.view.structure.units.items() if u.subject}
        self.assertNotIn("NATIVE", modes.values(), modes)
        for subject, source in (("code", UNGOVERNED), ("guide", LEGACY)):
            with self.subTest(subject=subject, form="cutover"):
                refused = self.lifecycle_refusal(
                    cutover_fields(subject=subject, **{"from": source, "to": native(self.SYSTEM)}),
                    frame={"transformation": "sha256:" + "0" * 64})
                self.assertIn("SCHEMA_UNSUPPORTED: subject cutover requires the /4 fixture system", refused)
            with self.subTest(subject=subject, form="subject"):
                self.assertIn("a transition to or from NATIVE is a cutover or a rollback", self.lifecycle_refusal(
                    {"subject": subject, "mode": native(self.SYSTEM)}))
            with self.subTest(subject=subject, form="unclassified"):
                self.assertIn("UNCLASSIFIED has no derived meaning for a subject yet", self.lifecycle_refusal(
                    {"subject": subject, "mode": {"mode": "UNCLASSIFIED"}}))
        self.assertEqual(len(self.entries()), entries, "nothing was admitted")


class NativeUnreachable2(NativeUnreachable1):
    SYSTEM = "ssds-rules/2"


class NativeUnreachable3(NativeUnreachable1):
    SYSTEM = "ssds-rules/3"


class UnclassifiedUnreachable4(NativeUnreachable1):
    """X4's mode leg on schema-2 ``/4``: the plain subject form refuses ``UNCLASSIFIED``
    (``mode_moves.subject_mode_problems`` l.302-303), and the cutover form's target must be ``NATIVE`` at the held
    system (``cutover.transition_problems`` l.157-158); a rollback's target is ``LEGACY``. So no deployed writer
    produces an ``UNCLASSIFIED`` mode, and ``Leg3Unclassified``'s mode leg stays a recorded stop with its claim
    limit (its kind leg, ``ssds.unclassified``, is reached from the deployed genesis)."""

    SYSTEM, SCHEMA2 = "ssds-rules/4", True

    def test_no_writer_produces_native_from_a_deployed_genesis(self):
        d = self.d()
        modes = {s: d.s.mode(s) for s, u in d.s.view.structure.units.items() if u.subject}
        self.assertNotIn("UNCLASSIFIED", modes.values(), modes)
        for subject in ("code", "guide"):
            with self.subTest(subject=subject):
                self.assertIn("UNCLASSIFIED has no derived meaning for a subject yet", self.lifecycle_refusal(
                    {"subject": subject, "mode": {"mode": "UNCLASSIFIED"}}))


# -- leg 3, EXTERNAL ----------------------------------------------------------------------------------------------


from .test_phase_g_step8a import GIT, external  # noqa: E402
from .test_phase_g_step8c_ii import External  # noqa: E402


class Leg3(Ledger):
    """``model`` is an ``EXTERNAL`` unit with a git pin, declared at genesis (``test_phase_g_step8c_ii``'s shape), on
    schema-2 /4. Consultations are the Dispatcher's (its registered issue key); imports and consumers a human's."""

    UNITS = external(GIT)
    MODES = {"guide": native(), "*": UNGOVERNED}
    consultation, importing, dispatch, imported, pin_git = (External.consultation, External.importing,
                                                            External.dispatch, External.imported, External.pin_git)
    admitted = External.admitted
    state = External.state

    def triple(self, subject="model"):
        return Ledger.triple(self, subject)

    def consumer(self, stamp=None):
        rec = self.relying("guide", "model", stamp=stamp)
        return rec, self.as_human(*attested(rec))

    def value(self):
        d = self.d()
        return d.valid("model"), d.reliance("model").term if d.reliance("model") else None

    def test_x1_an_acting_current_import_is_t(self):
        _, i = self.imported()
        self.assertEqual(self.d().acceptances("model"), [i])
        self.assertEqual(self.value(), (T, None))

    def test_x2_no_import_no_adverse_consultation_is_p_and_n4_admitted(self):
        d = self.d()
        self.assertEqual((d.s.view.structure.kind("model"), d.s.mode("model"), d.acceptances("model")),
                         ("EXTERNAL", "UNGOVERNED", []))
        self.assertEqual(self.value(), (P, 2))
        self.assertEqual(queries.status(self.w(), "model"), "provisional")
        rec, got = self.consumer()
        self.assertIn(rec["id"], got.admitted, got)
        d = self.d()
        self.assertEqual((d.current(rec["id"]), d.valid("guide")), (P, P))
        self.assertEqual(a21_lines(queries.blocked(self.w(), "guide")["reasons"]), [THROUGH.format("model", 2)])

    def test_x3_a_compromised_consultations_import_acts_and_stays_f(self):
        """X3 (and M-nonact): the import acts but is not current; an acting member disables the fallback."""
        c, i = self.imported()
        self.lifecycle("COMPROMISED", self.issuer.trust_root(), from_position=self.d().s.position_of(c))
        d = self.d()
        self.assertTrue(d.s.acts(i))
        self.assertEqual((d.acceptances("model"), d.current(c), d.current(i)), ([i], F, F))
        self.assertFalse([r for r in d.s.of_kind("EXTERNAL_CONSULTATION") if d.s.record(r)["outcome"] != "ACCEPTED"])
        self.assertEqual(self.value(), (F, None))
        rec, got = self.consumer()
        self.assertIn("STALE_BASIS", dict(got.refused).get(rec["id"], ()), got)

    def test_x3_a_mandatorily_superseded_consultations_import_stays_f(self):
        c, i = self.imported()
        self.assertEqual(self.dispatch(self.consultation("NOT_ACCEPTED", supersedes=[c])), (True, ()))
        d = self.d()
        self.assertTrue(d.s.acts(i))
        self.assertEqual((d.current(i), self.value()), (F, (F, None)))

    def test_x5_any_acting_unsuperseded_adverse_consultation_blocks(self):
        """X5 (and M-adcons): no import; each adverse outcome in turn is the acting, unsuperseded one."""
        standing = []
        for n, outcome in enumerate(("NOT_ACCEPTED", "FORK", "ROLLBACK", "RETIRED"), start=1):
            with self.subTest(outcome):
                adverse = self.consultation(outcome, supersedes=standing, n=n)
                self.assertEqual(self.dispatch(adverse), (True, ()))
                d = self.d()
                acting = [r for r in d.s.of_kind("EXTERNAL_CONSULTATION")
                          if d.s.acts(r) and not d.s.superseded(r)]
                self.assertEqual(acting, [adverse["id"]])
                self.assertEqual((d.acceptances("model"), self.value()), ([], (F, None)))
                standing = [adverse["id"]]
        rec, got = self.consumer()
        self.assertIn("STALE_BASIS", dict(got.refused).get(rec["id"], ()), got)

    def test_x6_only_unqualified_consultations_is_p(self):
        self.assertEqual(self.dispatch(self.consultation("UNQUALIFIED")), (True, ()))
        self.assertEqual(self.value(), (P, 2))

    def test_x8_an_accepted_reconsultation_after_an_adverse_one_stays_f(self):
        adverse = self.consultation("NOT_ACCEPTED")
        self.assertEqual(self.dispatch(adverse), (True, ()))
        self.assertEqual(self.dispatch(self.consultation(n=2)), (True, ()))
        d = self.d()
        self.assertFalse(d.s.superseded(adverse["id"]), "an ACCEPTED consultation supersedes nothing")
        self.assertEqual(self.value(), (F, None))

    def test_x9_a_restored_import_is_t(self):
        c, old = self.imported()
        self.assertEqual(self.dispatch(self.consultation("NOT_ACCEPTED", supersedes=[c])), (True, ()))
        fresh = self.consultation(n=3)
        self.assertEqual(self.dispatch(fresh), (True, ()))
        new = self.importing(fresh["id"], n=3)
        self.assertEqual(self.admitted(self.as_human(new), new["id"]), (True, ()))
        d = self.d()
        self.assertTrue(d.s.acts(old))
        self.assertEqual((d.current(old), d.current(new["id"])), (F, T))
        self.assertEqual(sorted(d.acceptances("model")), sorted([old, new["id"]]))
        self.assertEqual(self.value(), (T, None))


class Leg3Unclassified(Leg3):
    """X4: an ``EXTERNAL`` subject in ``UNCLASSIFIED`` mode, and any ``UNCLASSIFIED``-kind subject, get no fallback
    (M-unclass)."""

    MODES = {**Leg3.MODES, "model": {"mode": "UNCLASSIFIED"}}

    def test_x4_unclassified_mode_or_kind_is_f(self):
        d = self.d()
        self.assertEqual((d.s.mode("model"), d.s.acceptance_kinds("model")), ("UNCLASSIFIED", ()))
        self.assertEqual(self.value(), (F, None))
        unit = d.s.view.structure.units["ssds.unclassified"]
        self.assertEqual((unit.subject, d.s.view.structure.kind("ssds.unclassified")), (True, "UNCLASSIFIED"))
        self.assertEqual((d.valid("ssds.unclassified"), d.reliance("ssds.unclassified")), (F, None))

    test_x1_an_acting_current_import_is_t = test_x2_no_import_no_adverse_consultation_is_p_and_n4_admitted = None
    test_x3_a_compromised_consultations_import_acts_and_stays_f = None
    test_x3_a_mandatorily_superseded_consultations_import_stays_f = None
    test_x5_any_acting_unsuperseded_adverse_consultation_blocks = test_x6_only_unqualified_consultations_is_p = None
    test_x8_an_accepted_reconsultation_after_an_adverse_one_stays_f = test_x9_a_restored_import_is_t = None


class Leg3Legacy(Leg3):
    """C2-13's X7, through genesis: an ``EXTERNAL`` unit with a git pin and an explicit ``LEGACY(p)`` assignment; term
    (1) excludes ``EXTERNAL``, so an acting adverse consultation keeps F (M-overlap)."""

    MODES = {**Leg3.MODES, "model": LEGACY}

    def test_x7_legacy_mode_external_with_an_adverse_consultation_is_f(self):
        d = self.d()
        self.assertEqual((d.s.h.mode(d.s.n, "model")["mode"], d.s.acceptance_kinds("model")),
                         ("LEGACY", ("EXTERNAL_ACCEPTANCE",)))
        self.assertEqual(self.value(), (P, 2), "term (2), never term (1)")
        adverse = self.consultation("NOT_ACCEPTED")
        self.assertEqual(self.dispatch(adverse), (True, ()))
        d = self.d()
        self.assertEqual(d.acceptances("model"), [])
        self.assertTrue(d.s.acts(adverse["id"]) and not d.s.superseded(adverse["id"]))
        self.assertEqual(self.value(), (F, None))

    test_x1_an_acting_current_import_is_t = test_x2_no_import_no_adverse_consultation_is_p_and_n4_admitted = None
    test_x3_a_compromised_consultations_import_acts_and_stays_f = None
    test_x3_a_mandatorily_superseded_consultations_import_stays_f = None
    test_x5_any_acting_unsuperseded_adverse_consultation_blocks = test_x6_only_unqualified_consultations_is_p = None
    test_x8_an_accepted_reconsultation_after_an_adverse_one_stays_f = test_x9_a_restored_import_is_t = None


class Leg3Frozen(Leg3):
    """C2-14: E-3's X2 on frozen /1 keeps F."""

    SYSTEM, SCHEMA2 = "ssds-rules/1", False

    def test_x2_no_import_no_adverse_consultation_is_p_and_n4_admitted(self):
        self.assertEqual(self.value(), (F, None))
        rec, got = self.consumer()
        self.assertIn("STALE_BASIS", dict(got.refused).get(rec["id"], ()), got)

    test_x1_an_acting_current_import_is_t = None
    test_x3_a_compromised_consultations_import_acts_and_stays_f = None
    test_x3_a_mandatorily_superseded_consultations_import_stays_f = None
    test_x5_any_acting_unsuperseded_adverse_consultation_blocks = test_x6_only_unqualified_consultations_is_p = None
    test_x8_an_accepted_reconsultation_after_an_adverse_one_stays_f = test_x9_a_restored_import_is_t = None


class Leg3Schema1(Leg3Frozen):
    SYSTEM = "ssds-rules/4"


# -- leg 2, reconstructed ancestor (NATIVE or UNGOVERNED) -----------------------------------------------------------


GUIDE_2 = "# Guide\n\n## Introduction\n\nHello.\n\n## Usage\n\nRun it, edited.\n"  # guide.intro keeps its revision
GUIDE_3 = "# Guide\n\n## Introduction\n\nHello.\n\n## Usage\n\nRun it, edited twice.\n"


class Leg2(Ledger):
    """``guide`` (D3, minimum ``RECONSTRUCTED``) and ``code`` (D4, minimum ``PARTIAL``) are ``NATIVE``, never
    accepted; ``doc`` (D3) is another ``NATIVE`` subject, ``c2`` (D4) a consumer. Status records are the fixture
    human's, whom policy names an acceptor (counting); ``human_b`` is a trusted human the policy does not name."""

    UNITS = path_unit("doc", kind="D3") + path_unit("c2")
    FILES = {"doc.md": "doc\n", "c2.md": "c2\n"}
    MODES = {"guide": native(), "code": native(), "doc": native(), "c2": native(), "*": UNGOVERNED}

    def value(self, subject="guide"):
        d = self.d()
        reliance = d.reliance(subject)
        return d.valid(subject), (reliance.term, reliance.records) if reliance else None

    def test_c2_1_r1_d3_and_d4_with_n4_admitted_at_p_and_the_d3_negative(self):
        self.assertEqual(self.value("guide"), (F, None), "N2: no record, no acceptance")
        g = self.proposal("RECONSTRUCTED", "guide")
        c = self.proposal("PARTIAL", "code")
        self.assertEqual((self.value("guide"), self.value("code")), ((P, (3, (g["id"],))), (P, (3, (c["id"],)))))
        self.assertEqual(queries.status(self.w(), "guide"), "provisional")
        rec = self.relying("c2", "guide", "code")
        got = self.as_human(*attested(rec))
        self.assertIn(rec["id"], got.admitted, got)
        d = self.d()
        self.assertEqual((d.current(rec["id"]), d.valid("c2")), (P, P))
        # D3 negative (M-min): an exact-triple PARTIAL record is below D3's minimum.
        self.proposal("PARTIAL", "doc")
        self.assertEqual(self.value("doc"), (F, None))

    def test_a21_i1_term_3_line_names_the_status_records(self):
        g = self.proposal("RECONSTRUCTED", "guide")
        again = self.proposal("RECONSTRUCTED", "guide", stamp="2026-12-11T00:00:01Z")
        reasons = queries.blocked(self.w(), "guide")["reasons"]
        self.assertEqual(a21_lines(reasons), [LINE.format(3) + f"; status records {g['id']}, {again['id']}"])
        self.assertEqual(a21_lines(queries.blocked(self.w(), "doc")["reasons"]), [], "F: no A21 line")

    def test_c2_3_below_minimum_opaque_and_not_counting_are_f(self):
        """R3 and R12: an exact-triple record below the minimum or OPAQUE, or only a record the policy does not count
        (a trusted human it names neither acceptor nor cutover holder), keeps F."""
        self.proposal("PARTIAL", "guide")
        self.assertEqual(self.value("guide"), (F, None))
        self.proposal("OPAQUE", "doc")
        self.assertEqual(self.value("doc"), (F, None))
        self.proposal("RECONSTRUCTED", "code", actor=self.human_b(), private=self.private_b)
        from ssds.derivation.reconstruction import reconstruction_status
        status = reconstruction_status(self.d(), "code")
        self.assertEqual((status.counting, len(status.candidates)), ((), 1), "not counting")
        self.assertEqual(self.value("code"), (F, None))

    def test_c2_9_r9_an_acting_acceptance_in_the_tenure_cuts_off_the_fallback(self):
        """R9 (M-tenure): ``guide`` accepted in its tenure, then edited; a fresh exact-triple record at the minimum,
        (b) and (d) holding, and the earlier passing acceptance acting in the ongoing tenure: only (c) fails."""
        accepted = self.accept("guide")
        self.assertEqual(self.value("guide"), (T, None))
        self.move("guide.md", GUIDE_2)
        record_ = self.proposal("RECONSTRUCTED", "guide")
        d = self.d()
        self.assertEqual(d.acceptances("guide"), [], "the acceptance names the old revision")
        self.assertEqual(record_["target"]["rev"], d.s.cur("guide"))
        self.assertTrue(d.s.cont(record_["id"]))
        # (b) is about guide's records; since revision 3g the ledger also holds the covers' cutover status records.
        self.assertEqual([r for r in d.s.of_kind("RECONSTRUCTION_PROPOSAL")
                          if d.s.record(r)["target"]["subject"] == "guide"], [record_["id"]], "(b): no other")
        self.assertFalse([r for r in d.s.of_kind("ACCEPTANCE", "GATE_DECISION") if d.s.record(r)["outcome"] != "PASS"
                          and d.s.record(r)["outcome"] != "ACCEPT"], "(d): nothing adverse")
        self.assertTrue(d.s.acts(accepted["id"]))
        self.assertTrue(d.counts_for_tenure(accepted["id"], "guide"))
        self.assertEqual(self.value("guide"), (F, None))

    def test_c2_15_r16_a_withheld_exact_record_then_requalified(self):
        """R16 (M-cont): the only exact-triple record at the minimum is admitted before a recorded loss boundary and
        withheld, no other is held and no lower record is bridged: F, and §19.3's status is OPAQUE. Requalified by a
        fresh record after the loss: P."""
        from ssds.derivation.reconstruction import reconstruction_status
        old = self.proposal("RECONSTRUCTED", "guide")
        self.assertEqual(self.value("guide"), (P, (3, (old["id"],))))
        self.lose_tip()
        d = self.d()
        self.assertFalse(d.s.cont(old["id"]))
        self.assertEqual(reconstruction_status(d, "guide").status, "OPAQUE")
        self.assertEqual(self.value("guide"), (F, None))
        fresh = self.proposal("RECONSTRUCTED", "guide", stamp="2026-12-11T00:00:02Z")
        self.assertEqual(self.value("guide"), (P, (3, (old["id"], fresh["id"]))))

    def test_c2_15_r17_a_withheld_lower_record_still_counts(self):
        """R17 (M-withheld): a held exact-triple record at the minimum (post-loss), plus a withheld exact-triple
        PARTIAL record from another counting author (pre-loss): (b) counts the withheld one, so F."""
        lower = self.proposal("PARTIAL", "guide", actor=self.human_b(), private=self.private_b)
        self.lose_tip()
        held = self.proposal("RECONSTRUCTED", "guide")
        d = self.d()
        self.assertEqual((d.s.cont(lower["id"]), d.s.cont(held["id"])), (False, True))
        self.assertEqual(lower["target"], held["target"])
        self.assertEqual(self.value("guide"), (F, None))

    # -- bridges (C2-4 to C2-7): ``guide`` is D3 (minimum RECONSTRUCTED); the hop's basis relies on ``doc`` --------

    def hop(self, before, *, outcome="EQUIVALENT", actor=None, private=None, supersedes=()):
        d = self.d()
        rec = record("EQUIVALENCE", target={"unit": "guide", "from": before, "to": d.s.cur("guide"),
                                            "class": "MIGRATION"},
                     actor=actor or self.human(), outcome=outcome, basis=[validity("doc", d.s.cur("doc"))],
                     supersedes=list(supersedes))
        return self.took(*attested(rec), private=private, actor=actor)

    def block(self, rid):
        """A blocking challenge by ``human_b``: the challenged record stays acting and is no longer current."""
        self.took(challenge({"record": rid}, actor=self.human_b()), private=self.private_b, actor=self.human_b())

    def c2_1(self):
        """C2-1's history: ``guide`` (D3) RECONSTRUCTED and ``code`` (D4) PARTIAL, a consumer ``c2`` relying on both."""
        self.proposal("RECONSTRUCTED", "guide")
        self.proposal("PARTIAL", "code")
        self.took(*attested(self.relying("c2", "guide", "code")))

    def c2_4(self):
        """C2-4's history, up to ``g`` failing."""
        self.proposal("PARTIAL", "guide")
        before = self.d().s.cur("guide")
        self.move("guide.md", GUIDE_2)
        self.proposal("RECONSTRUCTED", "guide")
        g = self.accept("doc")
        self.hop(before)
        self.block(g["id"])

    def solved(self):
        """Every subject's value and every record's currency, from a fresh derivation."""
        from ssds.ledger.read import read_chain
        from ssds.derivation import derive
        d = derive(read_chain(self.home.ledger_repository("demo"), "demo"), self.trees)
        subjects = sorted(u for u, unit in d.s.view.structure.units.items() if unit.subject)
        return {**{("valid", x): d.valid(x) for x in subjects}, **{("current", r): d.current(r) for r in d.s.records}}

    def test_c2_14_the_static_graph_is_unchanged_with_and_without_a21(self):
        """C2-14: ``static_deps`` of every node and ``static_forced`` are equal with A21 and with its entry point
        (``Support.reliance``) answering None, on C2-1's fixture; the values do differ (the contrast is live)."""
        from ssds.derivation.support import Support
        self.c2_1()

        def graph():
            d = self.d()
            nodes = [("valid", x) for x in sorted(d.s.view.structure.units)] + [("current", r) for r in d.s.records]
            return {n: d.static_deps(n) for n in nodes}, d.static_forced, d.valid("guide")
        with_a21 = graph()
        with mock.patch.object(Support, "reliance", lambda self, subject: None):
            without = graph()
        self.assertEqual(with_a21[:2], without[:2])
        self.assertEqual((with_a21[2], without[2]), (P, F))

    def guard(self, build, guide):
        """The derived status raises for every reader but one: §19.5's cutover condition 1 (``cutover.conditions``),
        which the history fold re-checks at each cover's cutover integration (revision 3g: the ``NATIVE`` subjects
        are declared over cut-over covers). Those reads are pinned to be exactly the covers'."""
        import sys
        from ssds.derivation import reconstruction
        from ._a21_fixture import COVER
        build()
        before = self.solved()
        self.assertEqual(before["valid", "guide"], guide, "term (3) is evaluated")
        real, condition_1 = reconstruction.reconstruction_status, []

        def status(head, subject):
            caller = sys._getframe(1)
            while caller.f_globals.get("__name__") == "unittest.mock":
                caller = caller.f_back
            if (caller.f_globals.get("__name__"), caller.f_code.co_name) != ("ssds.derivation.cutover", "conditions"):
                raise AssertionError("S2 read the derived status")
            condition_1.append(subject)
            return real(head, subject)
        with mock.patch("ssds.derivation.reconstruction.reconstruction_status", side_effect=status):
            self.assertEqual(self.solved(), before)
        self.assertEqual(set(condition_1), {COVER[k] for k in self.kinds})

    def test_c2_14_replay(self):
        """C2-14's replay (§8; slice 3): on schema-2 ``/4``, heads before and after a status record, after a
        consumer is admitted at P relying on it, and after a passing acceptance. At each, the cold prefix replay
        equals the warm checkpoint and the resumed history equals the cold head (``_rr_replay``); a ``/31``
        checkpoint is rejected. The replayed values are A21's: F, then P through term (3) with its ``blocked``
        line, then T once the acceptance acts."""
        from ssds.ledger.read import read_chain
        from ._rr_replay import assert_replay

        def head():
            return len(self.entries()) - 1
        before = head()
        g = self.proposal("RECONSTRUCTED", "guide")
        after = head()
        rec = self.took(*attested(self.relying("c2", "guide")))
        relied = head()
        accepted = self.accept("guide")
        done = head()
        seen, last = assert_replay(self, read_chain(self.home.ledger_repository("demo"), "demo"), self.trees,
                                   [before, after, relied, done])

        def guide(h):
            return next(v for v in seen[h]["valid"] if v[0] == "guide")[1:]
        self.assertEqual([guide(h) for h in (before, after, relied, done)],
                         [(F, None), (P, (3, (g["id"],))), (P, (3, (g["id"],))), (T, None)])
        lines = dict(seen[after]["blocked"])["guide"]
        self.assertEqual(a21_lines(lines), [LINE.format(3) + f"; status records {g['id']}"])
        self.assertEqual(next(r for r in seen[relied]["records"] if r[0] == rec["id"])[1], P)
        self.assertEqual(next(r for r in seen[done]["records"] if r[0] == accepted["id"])[1], T)
        self.assertEqual(last, seen[done])

    def test_c2_14_structural_guard_on_c2_1(self):
        """C2-14's structural guard (the one patched owner §7.1 allows): ``reconstruction_status`` raises while
        every value is solved on C2-1's fixture, and the values are unchanged."""
        self.guard(self.c2_1, P)

    def test_c2_14_structural_guard_on_c2_4(self):
        self.guard(self.c2_4, F)

    def test_c2_4_r4_a_bridged_lower_record_keeps_f_when_g_fails(self):
        """R4 (M-currency, M-status): the lower PARTIAL record is below D3's minimum and bridged by an acting,
        unvetoed equivalence; F with ``g`` (doc) valid, and still F once a blocking challenge makes ``g`` invalid,
        since the hop's base stays above F while its currency drops."""
        lower = self.proposal("PARTIAL", "guide")
        before = self.d().s.cur("guide")
        self.move("guide.md", GUIDE_2)
        exact = self.proposal("RECONSTRUCTED", "guide")
        g = self.accept("doc")
        self.assertEqual(self.d().valid("doc"), T)
        hop = self.hop(before)
        d = self.d()
        self.assertEqual((d.current(hop["id"]), lower["fields"]["status"]), (T, "PARTIAL"))
        self.assertEqual(self.value("guide"), (F, None))
        self.block(g["id"])
        d = self.d()
        self.assertEqual((d.valid("doc"), d.s.acts(hop["id"])), (F, True))
        self.assertGreater(d.base(hop["id"]), F)
        self.assertLess(d.current(hop["id"]), T)
        self.assertEqual(self.value("guide"), (F, None))
        self.assertNotEqual(exact["target"], lower["target"])

    def test_c2_5_r5_an_acting_non_current_hop_keeps_f(self):
        """R5: the hop's basis is only provisional (``doc`` under term (3)), so it acts with base above F and
        currency below T; the lower record stays bridged: F (the accepted fail-closed overreach)."""
        self.proposal("PARTIAL", "guide")
        before = self.d().s.cur("guide")
        self.move("guide.md", GUIDE_2)
        self.proposal("RECONSTRUCTED", "guide")
        self.proposal("RECONSTRUCTED", "doc")
        self.assertEqual(self.value("doc")[0], P)
        hop = self.hop(before)
        d = self.d()
        self.assertTrue(d.s.acts(hop["id"]))
        self.assertGreater(d.base(hop["id"]), F)
        self.assertEqual(d.current(hop["id"]), P)
        self.assertEqual(self.value("guide"), (F, None))

    def test_c2_6_r6_an_unbridged_lower_record_gives_p(self):
        """R6 (M-flat): the lower record's revision is meaning-changed (no equivalence): P."""
        lower = self.proposal("PARTIAL", "guide")
        self.move("guide.md", GUIDE_2)
        exact = self.proposal("RECONSTRUCTED", "guide")
        self.assertNotEqual(lower["target"]["rev"], exact["target"]["rev"])
        self.assertEqual(self.value("guide"), (P, (3, (exact["id"],))))

    def test_c2_6_r6_a_vetoed_hop_leaves_the_lower_record_unbridged(self):
        lower = self.proposal("PARTIAL", "guide")
        before = self.d().s.cur("guide")
        self.move("guide.md", GUIDE_2)
        exact = self.proposal("RECONSTRUCTED", "guide")
        self.accept("doc")
        hop = self.hop(before)
        self.assertEqual(self.value("guide"), (F, None))
        self.hop(before, outcome="NOT_EQUIVALENT", actor=self.human_b(), private=self.private_b)
        d = self.d()
        self.assertTrue(d.j.vetoed(hop["id"]))
        self.assertEqual(d.base(hop["id"]), F)
        self.assertEqual(self.value("guide"), (P, (3, (exact["id"],))))
        self.assertNotEqual(lower["target"], exact["target"])

    def test_c2_7_r7_a_carried_record_alone_keeps_f(self):
        """R7 (M-exact): no record on the exact triple; a record at the minimum carried by a current equivalence:
        F with ``g`` valid and with it invalid."""
        self.proposal("RECONSTRUCTED", "guide")
        before = self.d().s.cur("guide")
        self.move("guide.md", GUIDE_2)
        g = self.accept("doc")
        hop = self.hop(before)
        self.assertEqual(self.d().current(hop["id"]), T)
        self.assertEqual(self.value("guide"), (F, None))
        self.block(g["id"])
        self.assertEqual(self.value("guide"), (F, None))

    def policy(self):
        # human_b counts as a cutover holder in D3 (R17's other counting author), not in D4 (C2-3's R12)
        text = super().policy()
        return text.replace(f'[domains.D3]\nacceptors = ["{self.human()}"]\ncutover_holders = ["{self.human()}"]',
                            f'[domains.D3]\nacceptors = ["{self.human()}"]\n'
                            f'cutover_holders = ["{self.human()}", "{self.human_b()}"]')


class Leg2Minimums(Ledger):
    """C2-3's R13 and R14: an explicit policy minimum ``OPAQUE`` in D4 makes any counting exact record enough (the
    policy's choice, SD-228); a subject outside D1-D4 has no minimum, so no applicable record and no ancestor."""

    UNITS = path_unit("spec", kind="EVIDENCE_SPEC")
    FILES = {"spec.md": "spec\n"}
    MODES = {"guide": native(), "code": native(), "*": UNGOVERNED}
    DOMAIN_EXTRA = {"D4": 'reconstruction_minimum = "OPAQUE"\n'}

    def test_c2_3_r14_an_explicit_opaque_minimum_gives_p(self):
        rec = self.proposal("OPAQUE", "code")
        d = self.d()
        self.assertEqual(d.s.policy.reconstruction_minimum("D4"), "OPAQUE")
        self.assertEqual((d.valid("code"), d.reliance("code")), (P, d.reliance("code")))
        self.assertEqual((d.reliance("code").term, d.reliance("code").records), (3, (rec["id"],)))

    def test_c2_3_r13_no_minimum_outside_d1_d4_gives_f(self):
        d = self.d()
        domain = d.s.view.structure.domain("spec")
        self.assertNotIn(domain, ("D1", "D2", "D3", "D4"))
        self.assertIsNone(d.s.policy.reconstruction_minimum(domain))
        t = self.triple("spec")
        rec = record("RECONSTRUCTION_PROPOSAL", target=t, actor=self.human(), outcome="PROPOSED",
                     fields={"status": "RECONSTRUCTED"})
        got = self.as_human(rec)
        self.assertEqual((got.decision, got.admitted, got.refused), ("REJECT", (), ((rec["id"], ("REF_TARGET",)),)),
                         "Admission refuses it: no view in the (absent) scope interval carries the rev (N3)")
        d = self.d()
        self.assertEqual((d.valid("spec"), d.reliance("spec")), (F, None), got)


# -- gates: C2-2, C2-10's P control, C2-11, C2-12, A21-I3 (gate brief), A21-I4 (gate core) ---------------------------


import json  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
from pathlib import Path  # noqa: E402

from ._gate_decisions import Decisions  # noqa: E402


class Gated(Decisions, Ledger):
    """D3 names the ``ordinary`` gate with two holders (the fixture human and ``human_b``); ``guide`` (D3) is
    ``NATIVE`` and gated, ``doc`` (D3) ``UNGOVERNED``, ``code`` (D4) ``LEGACY``. Gate decisions go through the
    production composition (``Composition.prepare('decide')``), are signed and are admitted at the head."""

    SUBJECT, gate_frame = "guide", False
    UNITS = path_unit("doc", kind="D3")
    FILES = {"doc.md": "doc\n"}
    MODES = {"guide": native(), "code": LEGACY, "*": UNGOVERNED}

    def policy(self):
        text = super().policy()
        head = f'[domains.D3]\nacceptors = ["{self.human()}"]\ncutover_holders = ["{self.human()}"]\n'
        assert head in text
        return text.replace(head, head + 'gates = ["ordinary"]\n'
                            f'gate_holders = ["{self.human()}", "{self.human_b()}"]\n')

    def finding(self):
        if not hasattr(self, "_finding"):
            rec = record("FINDING", target={"units": ["guide"]}, actor=self.human(), fields={"materiality": "ROUTINE"})
            self._finding = self.took(rec)
        return self._finding

    def qualified(self, **kw):
        return self.admitted(self.decide(qualifying=[self.finding()["id"]], **kw))

    def value(self, subject="guide"):
        d = self.d()
        reliance = d.reliance(subject)
        return d.valid(subject), (reliance.term, reliance.records) if reliance else None

    def test_c2_2_r2_gates_read_empty_under_term_3(self):
        """R2 (M-gates): an UNGOVERNED subject in a gated domain, and the gated NATIVE subject itself, are P with a
        counting RECONSTRUCTED record although no gate decision exists (R-5)."""
        w = self.w()
        self.assertEqual(w.d.gterm("guide", "ordinary", w._value), F, "the gate binds the ordinary equation")
        g = self.proposal("RECONSTRUCTED", "guide")
        u = self.proposal("RECONSTRUCTED", "doc")
        self.assertEqual(self.d().s.mode("doc"), "UNGOVERNED")
        self.assertEqual((self.value("guide"), self.value("doc")), ((P, (3, (g["id"],))), (P, (3, (u["id"],)))))

    def test_c2_11_r11_a_standing_gate_reject_or_adverse_acceptance_blocks(self):
        """R11 (M-reject): a standing gate REJECT on the exact triple of ``guide`` gives F, and a RECONSTRUCTED
        record on ``doc`` still gives ``doc`` P (the REJECT on ``guide`` does not reach it). This cell asserts no
        adverse ACCEPTANCE: (d)'s adverse-ACCEPTANCE leg is pinned by ``test_a21_frames.PreTenureAdverse``
        (slice-2 check N3)."""
        self.proposal("RECONSTRUCTED", "guide")
        self.assertEqual(self.value("guide")[0], P)
        rejected = self.admitted(self.decide("REJECT"))
        d = self.d()
        self.assertTrue(d.j.stands_adverse(rejected["id"]))
        self.assertEqual(self.value("guide"), (F, None))
        self.proposal("RECONSTRUCTED", "doc")
        self.assertEqual(self.value("doc")[0], P)

    def test_c2_12_r15_an_acceptance_without_its_gate_lowers_p_to_f(self):
        """R15 at the admitted head; also C2-10's ``F`` control there, additional evidence beside the own-frame and
        enacted controls in ``test_a21_frames.OwnFrameAndEnactedGates`` (the Sol review's blocker 3)."""
        self.proposal("RECONSTRUCTED", "guide")
        self.assertEqual(self.value("guide")[0], P)
        accepted = self.accept("guide")
        d = self.d()
        self.assertEqual((d.acceptances("guide"), d.current(accepted["id"])), ([accepted["id"]], T))
        self.assertEqual(self.value("guide"), (F, None))

    def test_c2_10_p_control_the_ordinary_equation_with_a_qualified_gate(self):
        """C2-10's P control at the admitted head: an acting acceptance in ACC, so no j0, and the value is the
        ordinary equation; the gate's only eligible decision is QUALIFIED, current T, every other factor T. Additional
        evidence: A21 §6 places the control in the own frame and the enacted state, where
        ``test_a21_frames.OwnFrameAndEnactedGates`` builds it (the Sol review's blocker 3)."""
        self.proposal("RECONSTRUCTED", "guide")
        accepted = self.accept("guide")
        decision = self.qualified()
        d = self.d()
        self.assertEqual(d.eligible_gate_decisions("guide", "ordinary"), [decision["id"]])
        self.assertEqual((d.current(decision["id"]), d.current(accepted["id"])), (T, T))
        w = self.w()
        self.assertEqual(w.d.gterm("guide", "ordinary", w._value), P)
        self.assertEqual(self.value("guide"), (P, None))

    def test_a21_i3_gate_brief_renders_subject_and_dependent_lines(self):
        """A21-I3: on schema-2 /4 the gate brief renders the signed source-complete core (``Renderer.gate`` with the
        receipt); the production composition's showing of a decision (``summary.txt``) touching a term-(3) subject
        holds its subject line; once ``guide`` relies on ``code`` (term (1)) and is P, it holds the dependent line.
        The T contrast is at ``blocked`` (``Leg1``): no brief with section 6 touches a T subject in this fixture."""
        g = self.proposal("RECONSTRUCTED", "guide")
        self.shown(qualifying=[self.finding()["id"]])
        summary = (self.workspace / "summary.txt").read_text()
        self.assertIn(LINE.format(3) + f"; status records {g['id']}", summary)
        self.assertNotIn("provisional through", summary)
        rec = self.relying("guide", "code")
        self.took(*attested(rec))
        self.qualified()
        d = self.d()
        self.assertEqual((d.current(rec["id"]), d.valid("guide"), d.reliance("guide")), (P, P, None))
        self.shown(qualifying=[self.finding()["id"]], actor=self.human_b())
        summary = (self.workspace / "summary.txt").read_text()
        self.assertIn(THROUGH.format("code", 1), summary)
        self.assertNotIn(LINE.format(3), summary)

    def test_a21_i4_a_cross_process_gate_core_carries_the_line_and_is_admitted(self):
        """A21-I4 (N-1): ``guide`` relies on ``code`` (term (1)); after a first QUALIFIED decision ``guide`` is P.
        A second holder's QUALIFIED ACCEPT: its core is rendered by the production composition in one process,
        and Admission (``gate_reference_diagnostics`` rebuilds the core) admits it in another process, on the one
        persisted ledger. The processes run one at a time."""
        rec = self.relying("guide", "code")
        self.took(*attested(rec))
        self.qualified()
        self.assertEqual(self.d().valid("guide"), P)
        finding = self.finding()["id"]
        given = {k: v for k, v in self.unsigned(qualifying=[finding], actor=self.human_b()).items()
                 if k not in ("id", "actor", "actor_class", "binding")}
        env = {**__import__("os").environ, "PYTHONPATH": str(Path(__import__("ssds").__file__).parents[1])}
        render = subprocess.run([sys.executable, "-B", "-c", RENDER, str(self.home.root), str(self.product),
                                 json.dumps(given), self.human_b()], capture_output=True, text=True, env=env,
                                check=True)
        shown = json.loads(Path(render.stdout.strip()).read_text())
        core = json.loads(shown["objects"][shown["records"][0]["target"]["core"]])
        self.assertIn(THROUGH.format("code", 1), core["adverse_and_states"]["blocked"]["reasons"])
        signed = self.sign(shown, self.private_b, self.human_b())
        admit = subprocess.run([sys.executable, "-B", "-c", ADMIT, str(self.home.root), str(self.product),
                                self.baseline, json.dumps(signed)], capture_output=True, text=True, env=env,
                               check=True)
        decision, admitted, refused = json.loads(admit.stdout.strip().splitlines()[-1])
        self.assertEqual((decision, admitted, refused), ("ACCEPT", [signed["records"][0]["id"]], []), admit.stdout)
        self.assertIn(signed["records"][0]["id"], self.d().s.records)


#: The core's rendering process: the production composition prepares the decision request (``ssds_home`` patched to
#: the fixture home, as ``Decisions.shown`` does) and prints the request path.
RENDER = """
import json, sys
from pathlib import Path
from unittest import mock
from ssds.cli import Composition
home, product, given, actor = sys.argv[1:]
with mock.patch('ssds.cli.ssds_home', return_value=Path(home)):
    workspace, _ = Composition('demo', Path(product)).prepare('decide', [json.loads(given)], [], actor)
print(workspace / 'request.json')
"""

#: The admitting process: a fresh Admission on the persisted ledger admits the signed request.
ADMIT = """
import json, sys
from pathlib import Path
from ssds.admission.engine import Admission
from ssds.admission.genesis import AdmissionHome
from ssds.content import read_tree
home, product, baseline, request = sys.argv[1:]
admission = Admission(AdmissionHome(Path(home)), 'demo', lambda c: read_tree(Path(product), c), product=Path(product))
got = admission.admit(json.loads(request), baseline)
print(json.dumps([got.decision, list(got.admitted), [list(r) for r in got.refused]]))
"""


class Order(Ledger):
    """A21-I5 (i), the mandatory exact-order cell. Three never-imported ``LEGACY`` units of L6's shape, ``xx``,
    ``yy`` and ``zz``, are reached as dependents of ``x`` (NATIVE). ``x``'s first acceptance lists ``zz`` then ``yy``;
    its second, admitted later, lists ``xx`` then ``m``, an intermediate P subject with no ``reliance`` (its own
    acceptance relies on ``xx``). So ledger, basis and walk order each give ``zz, yy, xx``, the reverse of sorted
    order, and ``xx`` is reached twice (directly and through ``m``)."""

    UNITS = path_unit("zz") + path_unit("yy") + path_unit("xx") + path_unit("m") + path_unit("x")
    FILES = {f"{u}.md": f"{u}\n" for u in ("zz", "yy", "xx", "m", "x")}
    MODES = {"zz": LEGACY, "yy": LEGACY, "xx": LEGACY, "m": native(), "x": native(), "guide": native(),
             "*": UNGOVERNED}

    def test_a21_i5_i_dependent_lines_are_deduplicated_and_sorted_by_subject(self):
        self.took(*attested(self.relying("m", "xx")))
        first = self.relying("x", "zz", "yy")
        self.took(*attested(first))
        second = self.relying("x", "xx", "m", stamp="2026-12-11T00:00:09Z")
        self.took(*attested(second))
        d = self.d()
        self.assertEqual([(d.valid(u), d.reliance(u).term) for u in ("xx", "yy", "zz")], [(P, 1)] * 3)
        self.assertEqual((d.valid("m"), d.reliance("m"), d.valid("x"), d.reliance("x")), (P, None, P, None))
        self.assertEqual(d.acceptances("x"), [first["id"], second["id"]], "ledger order")
        self.assertEqual([e["target"]["unit"] for e in first["basis"] if e["mode"] == "validity"], ["zz", "yy"])
        self.assertEqual(a21_lines(queries.blocked(self.w(), "x")["reasons"]),
                         [THROUGH.format("xx", 1), THROUGH.format("yy", 1), THROUGH.format("zz", 1)])
