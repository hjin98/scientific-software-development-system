"""A-8's attribution of A21's provisional support (REREVIEW/A20/A21 detailing revision 3e, §4 A-8; the cross-family
build review's blocker 1, ``scratch-l9-2026-11-20/7b0-slice2/CODEX-RR-BUILD-REVIEW.md``).

SD-313's default asks ``blocked`` to name the A21 subject whose missing acceptance makes a value provisional, directly
or through validity entries at ``P``, and for term (3) the counting status records. The lines come only from support
that carries the ``P`` at the evaluated head and frame: members of a satisfied term whose currency is ``P``, their
``validity`` entries on subjects at ``P`` and their ``record`` entries on records at ``P`` (``current(record)``).

- **False paths** (``FalsePathMembers``, ``FalsePathPendingImport``): an A21 subject in the basis of a member that
  does not act (Sol's extension of L13), is superseded, or is independently stale is not named.
- **Live indirect path** (``LiveIndirect``): an acceptance reading the currency of an earlier acceptance whose basis
  names an A21 subject names it.
- **Term (3) provenance** (``Term3Provenance``): a dependent line carries the status records.
- **Gate core** (``GateCore``): a signed gate core carries the corrected line and is admitted.
- **P guards** (``DependentGuard``, ``OwnGuard``): a subject at F gets no line, on either leg, even where a member's
  term is still P or ``reliance`` is set.

Every history is signed through the real Admission (``_a21_fixture.Ledger``, ``_recutover_fixture.Recut``); values
and lines are read from the real ``Support``, ``blocked``, ``stale`` and gate-core owners. Nothing is seeded or
patched. Each cell's mutant controls are listed in its docstring and run outside this module.
"""
import json
from dataclasses import replace
from unittest import TestCase

from ssds.derivation import F, P, T, Support, Workflow, queries
from ssds.derivation.state import triple_key

from ._a21_fixture import LEGACY, UNGOVERNED, Ledger, native, path_unit
from ._fixtures import record
from ._gate_decisions import Decisions, SchemaTwo
from ._recutover_fixture import Recut, fixture
from ._scenario import attested, challenge, content, on_record, validity

LINE = "no acting acceptance: provisional under A21 term ({})"
THROUGH = "provisional through {}: no acting acceptance (A21 term ({}))"


def a21_lines(reasons):
    return [r for r in reasons if "A21 term" in r]


def records(*rids):
    return f"; status records {', '.join(rids)}"


# -- false paths: members that carry nothing -------------------------------------------------------------------------


class FalsePathMembers(Ledger):
    """``guide`` and ``tt`` (LEGACY, never imported) are A21 subjects at P (term (1)); ``code`` (NATIVE) relies on
    them; ``zz`` (NATIVE) is accepted at T. Mutants: the pre-repair walk and M-all-members (every ACC member's basis
    is read) fail both cells."""

    UNITS = path_unit("tt", kind="D3") + path_unit("zz")
    FILES = {"tt.md": "tt\n", "zz.md": "zz\n"}
    MODES = {"guide": LEGACY, "tt": LEGACY, "code": native(), "zz": native(), "*": UNGOVERNED}

    def test_a_superseded_member_is_not_named(self):
        """``j1`` relies on ``tt``; ``j2``, by the same author on the same triple, supersedes it and relies on
        ``guide``. ``j1`` acts, stays in ACC and is not current, so ``code`` is P through ``j2`` alone and only
        ``guide`` is named."""
        j1 = self.took(*attested(self.relying("code", "tt")))
        j2 = self.acceptance("code", validity("guide", self.d().s.cur("guide")), supersedes=[j1["id"]],
                             stamp="2026-12-11T00:00:05Z")
        self.took(*attested(j2))
        d = self.d()
        self.assertEqual([(d.valid(t), d.reliance(t).term) for t in ("guide", "tt")], [(P, 1), (P, 1)])
        self.assertTrue(d.s.acts(j1["id"]) and d.s.superseded(j1["id"]))
        self.assertEqual(d.acceptances("code"), [j1["id"], j2["id"]], "both in ACC")
        self.assertEqual((d.current(j1["id"]), d.current(j2["id"]), d.valid("code"), d.reliance("code")),
                         (F, P, P, None))
        self.assertEqual(d.carrying_members("code"), [j2["id"]])
        self.assertEqual(a21_lines(queries.blocked(self.w(), "code")["reasons"]), [THROUGH.format("guide", 1)])

    def test_an_independently_stale_member_is_not_named(self):
        """``j1`` relies on ``tt`` and ``zz``; ``j2`` relies on ``guide``. ``zz`` then moves to a new revision, so
        ``j1``'s ``zz`` entry fails and ``j1`` is F although its ``tt`` entry is P. Only ``guide`` is named."""
        self.accept("zz")
        self.assertEqual(self.d().valid("zz"), T)
        j1 = self.took(*attested(self.relying("code", "tt", "zz")))
        j2 = self.took(*attested(self.relying("code", "guide", stamp="2026-12-11T00:00:05Z")))
        self.assertEqual(a21_lines(queries.blocked(self.w(), "code")["reasons"]),
                         [THROUGH.format("guide", 1), THROUGH.format("tt", 1)], "before: both carry")
        self.move("zz.md", "zz moved\n")
        d = self.d()
        self.assertEqual((d.valid("zz"), d.valid("tt"), d.reliance("tt").term), (F, P, 1))
        self.assertTrue(d.s.acts(j1["id"]) and not d.s.superseded(j1["id"]))
        self.assertEqual(d.acceptances("code"), [j1["id"], j2["id"]])
        self.assertEqual((d.current(j1["id"]), d.current(j2["id"]), d.valid("code")), (F, P, P))
        self.assertEqual(a21_lines(queries.blocked(self.w(), "code")["reasons"]), [THROUGH.format("guide", 1)])


class Signed(SchemaTwo, Recut):
    """``test_a21_frames.Signed``'s composition: 7b-iv's signed recut on activated schema 2."""

    def setUp(self):
        super().setUp()
        self.activate()
        self.admission = replace(self.admission, entry_policy=None)


class FalsePathPendingImport(TestCase):
    def test_l13_a_pending_imports_basis_is_not_named_at_the_head_and_is_in_its_own_frame(self):
        """Sol's extension of L13: ``s1`` is LEGACY and its only import is made in a carrier's frame, with a validity
        entry on ``design``, an UNGOVERNED D3 subject that a counting RECONSTRUCTED record makes P under term (3).
        At the head the import is in ACC and does not act, so ``s1`` is P from its own ``j0`` and only the subject
        line is shown. In the import's own frame it acts, carries ``design``'s P, and ``design`` is named with its
        status record. Mutants: the pre-repair walk and M-all-members fail the head assertion."""
        with fixture(Signed) as f:
            proposal = f.proposal(subject="design")
            f.prepare()
            view = f.frame().view
            triple = {"subject": "s1", "scope_id": view.scope_id("s1"), "rev": view.rev("s1")}
            rec = record("LEGACY_ACCEPTANCE", target=triple, outcome="IMPORTED", actor=f.human(),
                         basis=[content("s1", triple["rev"]), validity("design", view.rev("design"))],
                         fields={"legacy": ["fixture:exact-scope-acceptance"]}, frame={"transformation": f.x})
            got = f.by_human(rec)
            self.assertEqual((got.decision, got.admitted, got.refused), ("ACCEPT", (rec["id"],), ()), got)
            d = Support(f.state())
            self.assertEqual((d.s.mode("s1"), d.s.acts(rec["id"]), d.acceptances("s1")),
                             ("LEGACY", False, [rec["id"]]), "in ACC, not acting")
            self.assertEqual((d.valid("s1"), d.reliance("s1").term), (P, 1))
            self.assertEqual((d.s.mode("design"), d.valid("design"), d.reliance("design").records),
                             ("UNGOVERNED", P, (proposal["id"],)))
            self.assertEqual(d.current(rec["id"]), F)
            self.assertEqual(a21_lines(queries.blocked(Workflow(d), "s1")["reasons"]), [LINE.format(1)])
            own = f.frame_support()
            self.assertTrue(own.s.acts(rec["id"]))
            self.assertEqual((own.acceptances("s1"), own.reliance("s1"), own.current(rec["id"]), own.valid("s1")),
                             ([rec["id"]], None, P, P))
            self.assertEqual(a21_lines(queries.blocked(Workflow(own), "s1")["reasons"]),
                             [THROUGH.format("design", 3) + records(proposal["id"])])


# -- a live indirect path through a record premise ---------------------------------------------------------------------


class LiveIndirect(Ledger):
    """``guide`` is LEGACY, never imported (term (1), P); ``c2`` (NATIVE) relies on it through ``r``; ``code``
    (NATIVE) is accepted by ``j``, whose basis reads ``r``'s currency (a ``record`` entry) and names no subject's
    validity. Mutants: the pre-repair walk and M-no-record (record entries not followed) fail it."""

    UNITS = path_unit("c2")
    FILES = {"c2.md": "c2\n"}
    MODES = {"guide": LEGACY, "code": native(), "c2": native(), "*": UNGOVERNED}

    def test_an_acceptance_reading_an_earlier_acceptances_currency_names_its_a21_subject(self):
        r = self.took(*attested(self.relying("c2", "guide")))
        j = self.took(*attested(self.acceptance("code", on_record(r["id"]))))
        d = self.d()
        self.assertEqual([e["mode"] for e in j["basis"]], ["content", "record"], "no validity entry")
        self.assertEqual((d.valid("guide"), d.reliance("guide").term, d.current(r["id"]), d.valid("c2")),
                         (P, 1, P, P))
        self.assertEqual((d.acceptances("code"), d.current(j["id"]), d.valid("code"), d.reliance("code")),
                         ([j["id"]], P, P, None))
        self.assertNotIn(r["id"], d.acceptances("code"), "r is no member of ACC(code)")
        w = self.w()
        self.assertEqual(a21_lines(queries.blocked(w, "code")["reasons"]), [THROUGH.format("guide", 1)])
        stale = queries.stale(w, "code")["failing_entries"]
        self.assertEqual([(e["record"], e["entry"]["mode"], e["sat"]) for e in stale], [(j["id"], "record", "P")])


# -- term (3) provenance on a dependent line -----------------------------------------------------------------------


class Term3Provenance(Ledger):
    """``guide`` (D3, NATIVE, never accepted) is a reconstructed ancestor through two counting RECONSTRUCTED records
    on its exact triple; ``c2`` relies on it. Mutants: the pre-repair walk and M-no-records (a dependent line drops
    ``Reliance.records``) fail it."""

    UNITS = path_unit("c2")
    FILES = {"c2.md": "c2\n"}
    MODES = {"guide": native(), "code": native(), "c2": native(), "*": UNGOVERNED}

    def test_a_dependent_line_for_a_term_3_subject_carries_its_status_records(self):
        g = self.proposal("RECONSTRUCTED", "guide")
        again = self.proposal("RECONSTRUCTED", "guide", stamp="2026-12-11T00:00:01Z")
        self.took(*attested(self.relying("c2", "guide")))
        d = self.d()
        self.assertEqual((d.valid("guide"), d.reliance("guide").term, d.reliance("guide").records),
                         (P, 3, (g["id"], again["id"])))
        self.assertEqual((d.valid("c2"), d.reliance("c2")), (P, None))
        self.assertEqual(a21_lines(queries.blocked(self.w(), "c2")["reasons"]),
                         [THROUGH.format("guide", 3) + records(g["id"], again["id"])])


# -- the P guard on each leg -----------------------------------------------------------------------------------------


class DependentGuard(Ledger):
    """The dependent leg's ``valid(x) == P`` guard where a member's term is still P: ``code`` relies on ``guide``
    (term (1)) and is then blocked by an open blocking challenge on its triple, so ``valid(code)`` is F while its
    member stays current at P. Mutant: M-guard (the guard dropped from the root and from ``carrying_members``)."""

    MODES = {"guide": LEGACY, "code": native(), "*": UNGOVERNED}

    def test_a_blocked_subject_with_a_p_member_gets_no_dependent_line(self):
        rec = self.took(*attested(self.relying("code", "guide")))
        self.assertEqual(a21_lines(queries.blocked(self.w(), "code")["reasons"]), [THROUGH.format("guide", 1)])
        c = challenge(self.triple("code"), actor=self.human_b())
        self.took(c, private=self.private_b, actor=self.human_b())
        d = self.d()
        self.assertEqual((d.current(rec["id"]), d.s.status1(triple_key(*d.s.subject_triple("code"))), d.valid("code")),
                         (P, "BLOCKED", F))
        self.assertEqual(d.acceptances("code"), [rec["id"]])
        reasons = queries.blocked(self.w(), "code")["reasons"]
        self.assertIn(f"open blocking challenge {c['id']}", reasons)
        self.assertEqual(a21_lines(reasons), [])


class OwnGuard(Ledger):
    """The subject line's guard (L10's shape): D3 requires a REVIEW and none exists, so ``guide`` keeps F although
    term (1) holds. Mutant: M-guard-root (the root guard dropped)."""

    MODES = {"guide": LEGACY, "code": native(), "*": UNGOVERNED}
    DOMAIN_EXTRA = {"D3": 'required_judgments = ["REVIEW"]\n'}

    def test_a_subject_with_reliance_at_f_gets_no_line(self):
        d = self.d()
        self.assertEqual((d.reliance("guide").term, d.valid("guide")), (1, F))
        self.assertEqual(a21_lines(queries.blocked(self.w(), "guide")["reasons"]), [])


# -- a signed gate core carries the corrected line -----------------------------------------------------------------


class GateCore(Decisions, Ledger):
    """``test_a21_reliance.Gated``'s policy (D3 names the ``ordinary`` gate with two holders) with a consumer ``c2``:
    ``guide`` (D3, NATIVE, gated), ``code`` (D4, LEGACY, term (1)). Mutants: the pre-repair walk and M-no-record fail
    it."""

    SUBJECT, gate_frame = "guide", False
    UNITS = path_unit("c2")
    FILES = {"c2.md": "c2\n"}
    MODES = {"guide": native(), "code": LEGACY, "c2": native(), "*": UNGOVERNED}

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

    def test_a_gate_core_carries_the_record_premise_line_and_is_admitted(self):
        """``guide``'s acceptance ``j`` reads the currency of ``c2``'s acceptance ``r``, which relies on ``code``.
        After a first QUALIFIED decision ``guide`` is P. The second holder's QUALIFIED ACCEPT is prepared by the
        production composition; its core's blocked reasons name ``code``, and Admission, which rebuilds the core
        (``gate_reference_diagnostics``), admits the signed decision."""
        r = self.took(*attested(self.relying("c2", "code")))
        j = self.took(*attested(self.acceptance("guide", on_record(r["id"]))))
        self.admitted(self.decide(qualifying=[self.finding()["id"]]))
        d = self.d()
        self.assertEqual((d.current(r["id"]), d.current(j["id"]), d.valid("guide"), d.reliance("guide")),
                         (P, P, P, None))
        shown = self.shown(qualifying=[self.finding()["id"]], actor=self.human_b())
        core = json.loads(shown["objects"][shown["records"][0]["target"]["core"]])
        self.assertEqual(a21_lines(core["adverse_and_states"]["blocked"]["reasons"]), [THROUGH.format("code", 1)])
        signed = self.sign(shown, self.private_b, self.human_b())
        got = self.admit(signed)
        self.assertEqual((got.decision, got.admitted, got.refused), ("ACCEPT", (signed["records"][0]["id"],), ()),
                         got)

