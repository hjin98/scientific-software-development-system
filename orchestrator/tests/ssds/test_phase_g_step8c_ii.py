"""Phase G step 8c-ii: imports, consultations and mandatory supersession (plan §3.7 8c-ii; Manual §20.2, §19.1,
§25.2; catalogue §5.5, §8.3 step 3; readings GR36, GR38).

On a fixture ledger whose genesis declares ``model``, an ``EXTERNAL`` unit with a git pin: the Dispatcher's
``ACCEPTED`` consultation of ``model``'s triple, then a human's import naming it, make ``model`` valid, and a
consumer's ``validity`` entry on it current. An adverse consultation must supersede exactly every standing
consultation of the triple, and then the import is non-current; ``UNQUALIFIED`` and ``ACCEPTED`` supersede nothing.
An ``EXTERNAL`` subject counts its imports alone, owes no ``ACCEPT``, and refuses an ``ACCEPTANCE``. A consultation
whose issue key is later declared compromised from its position supports no import (8c-i's check, N1).
"""

from __future__ import annotations

import unittest
from unittest import mock

from ssds.derivation import F, T, Workflow, derive
from ssds.derivation.workflow import REVISING_REVIEW as REVISING
from ssds.ledger.read import read_chain, with_id

from . import test_admission_genesis
from ._fixtures import record, sshsig
from ._scenario import content, on_record, validity
from .test_admission_requests import RequestFixture
from .test_phase_g_step8a import GIT, external, toml
from .test_phase_g_step8b import FORMS, reason_of
from .test_phase_g_step8a import FORMS as PIN_FORMS

FORMS_PKG = PIN_FORMS[1]
#: ``lib``'s own git pin (gate-lift plan L8g, test item 9): a reading consultation of ``lib`` names this repository
GIT_LIB = {"git": "https://example.org/lab/lib.git", "commit": GIT["commit"], "path": "src/lib.py"}

PINNED = test_admission_genesis.MANIFEST + external(GIT).replace("[[unit]]", "\n[[unit]]", 1)


class External(RequestFixture):
    MANIFEST = PINNED
    def setUp(self) -> None:
        with mock.patch.object(test_admission_genesis, "MANIFEST", self.MANIFEST):
            super().setUp()

    # -- state and requests ------------------------------------------------------------------

    def state(self):
        return derive(read_chain(self.home.ledger_repository("demo"), "demo"), self.trees)

    def triple(self, subject: str = "model") -> dict:
        s, scope, rev = self.state().s.subject_triple(subject)
        return {"subject": s, "scope_id": scope, "rev": rev}

    def admitted(self, decision, rid) -> tuple:
        return rid in decision.admitted, tuple(sorted(set(decision.reasons) | set(dict(decision.refused).get(rid, ()))))

    def dispatch(self, rec: dict, issuer=None):
        req = self.request([rec], base_position=len(self.entries()) - 1)
        return self.admitted(self.admission.admit((issuer or self.issuer).sign(req), self.baseline), rec["id"])

    def as_human(self, *records):
        from ssds.admission.request import request_message

        req = self.request(list(records), base_position=len(self.entries()) - 1)
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        return self.admission.admit(req, self.baseline)

    def pin_git(self, subject: str) -> str | None:
        """The ``git`` of ``subject``'s local pin, or None (no pin, or a pin of another form)."""

        pins = [t.to_json() for t in self.state().s.view.structure.units[subject].scope if t.is_pin]
        return pins[0].get("git") if pins else None

    def consultation(self, outcome="ACCEPTED", supersedes=(), target=None, issuer=None, n=0) -> dict:
        # Each distinct record keeps its distinction through a permitted field: an ACCEPTED one its head, any other its
        # recorded_at, which no reader reads. Never a reason for that: R159 closes a consultation's reasons to three
        # tokens, exactly one on a NOT_ACCEPTED naming no triple (required since L8g, R170). A reading outcome names
        # the target unit's own pin's git as its repository, as Admission checks (L8g, R170; same-family N4)
        target = target or self.triple()
        fields = dict(FORMS[outcome])
        if outcome == "ACCEPTED":
            fields["head"] = "sha256:" + f"{n:064x}"
        if "repository" in fields and self.pin_git(target["subject"]) is not None:
            fields["repository"] = self.pin_git(target["subject"])
        rec = record("EXTERNAL_CONSULTATION", target=target, outcome=outcome, fields=fields,
                     actor=f"machinery:dispatcher@{(issuer or self.issuer).key_id}", actor_class="MACHINERY",
                     supersedes=list(supersedes), reason=reason_of(outcome, fields))
        return with_id({**rec, "recorded_at": f"2026-10-19T00:00:00.{n}Z"}) if n and outcome != "ACCEPTED" else rec

    def importing(self, consultation: str | None, target=None, actor=None, actor_class="HUMAN", n=0) -> dict:
        t = target or self.triple()
        basis = [content(t["subject"], t["rev"])] + ([on_record(consultation)] if consultation else [])
        return record("EXTERNAL_ACCEPTANCE", target=t, outcome="IMPORTED", basis=basis, actor=actor or self.human(),
                      actor_class=actor_class, reason=[str(n)] if n else ())

    def imported(self) -> tuple[str, str]:
        """An ``ACCEPTED`` consultation and the human's import naming it, both admitted."""

        c = self.consultation()
        self.assertEqual(self.dispatch(c), (True, ()))
        i = self.importing(c["id"])
        self.assertEqual(self.admitted(self.as_human(i), i["id"]), (True, ()))
        return c["id"], i["id"]


class Import(External):
    def test_an_import_naming_an_accepted_consultation_makes_it_valid(self) -> None:
        self.assertEqual(self.state().valid("model"), F, "no import yet: F on this frozen /1 fixture (R-3); A21 makes it P on schema-2 /4 (E-3, test_a21_reliance)")
        _, i = self.imported()
        d = self.state()
        self.assertEqual(d.acceptances("model"), [i])
        self.assertEqual(d.valid("model"), T)

    def test_a_second_accepted_consultation_supersedes_nothing(self) -> None:
        self.imported()
        self.assertEqual(self.dispatch(self.consultation(n=2)), (True, ()))
        self.assertEqual(self.state().valid("model"), T)

    def test_refused_imports(self) -> None:
        c = self.consultation()
        self.dispatch(c)
        fork = self.consultation("UNQUALIFIED")
        self.dispatch(fork)
        cases = {
            "no consultation": (self.importing(None), "REF_RECORD"),
            "an UNQUALIFIED one": (self.importing(fork["id"], n=1), "REF_RECORD"),
            "a non-EXTERNAL subject's triple": (self.importing(c["id"], target=self.triple("guide"), n=2),
                                                "REF_TARGET"),
            "no content entry": (with_id({**self.importing(c["id"], n=3), "basis": [on_record(c["id"])]}),
                                 "REF_REVISION"),
        }
        for name, (rec, code) in cases.items():
            with self.subTest(name):
                admitted, codes = self.admitted(self.as_human(rec), rec["id"])
                self.assertFalse(admitted)
                self.assertIn(code, codes)

    def test_only_a_humans_import_qualifies(self) -> None:
        c, _ = self.imported()
        for actor, cls in (("machinery:x@k", "MACHINERY"), ("agent:task-1/1", "AGENT")):
            with self.subTest(cls):
                self.assertFalse(self.state().qualified(self.importing(c, actor=actor, actor_class=cls, n=4),
                                                        "external"), "HUMAN_FLOOR (GR36)")

    def test_an_acceptance_on_an_external_subject_is_refused_and_no_accept_derived(self) -> None:
        t = self.triple()
        acceptance = record("ACCEPTANCE", target=t, outcome="PASS", basis=[content("model", t["rev"])],
                            actor=self.human())
        self.assertIn("REF_TARGET", self.admitted(self.as_human(acceptance), acceptance["id"])[1])
        accepts = [o for o in Workflow(self.state()).obligations if o.kind in ("ACCEPT", "GATE", "REVALIDATE")
                   and o.target.get("subject") == "model"]
        self.assertEqual(accepts, [], "an EXTERNAL subject owes no acceptance (GR36)")


class Supersession(External):
    def test_each_adverse_outcome_needs_the_mandatory_supersession(self) -> None:
        c, i = self.imported()
        standing = [c]  # every consultation of the triple that acts and nothing supersedes, adverse ones included
        for n, outcome in enumerate(("NOT_ACCEPTED", "FORK", "ROLLBACK", "RETIRED"), start=10):
            with self.subTest(outcome):
                self.assertEqual(self.dispatch(self.consultation(outcome, n=n)), (False, ("AUTH_SUPERSEDES",)))
                adverse = self.consultation(outcome, supersedes=standing, n=n + 100)
                self.assertEqual(self.dispatch(adverse), (True, ()))
                d = self.state()
                self.assertEqual((d.valid("model"), d.current(i)), (F, F), "the import is non-current")
                fresh = self.consultation(n=n + 200)  # a later ACCEPTED one stands beside the adverse one
                self.assertEqual(self.dispatch(fresh), (True, ()))
                standing = [adverse["id"], fresh["id"]]

    def test_every_standing_consultation_and_only_those(self) -> None:
        a, _ = self.imported()
        b = self.consultation(n=2)
        self.dispatch(b)
        partial = self.consultation("FORK", supersedes=[a])
        self.assertEqual(self.dispatch(partial), (False, ("AUTH_SUPERSEDES",)), "one of two")
        guide = self.consultation("FORK", target=self.triple("guide"))  # refused itself, so stand in by id
        other = self.consultation("FORK", supersedes=[a, b["id"], guide["id"]], n=3)
        got = self.dispatch(other)
        self.assertEqual(got[0], False, "a record outside the triple's standing set")
        # PG12-Q Q14 14.52: ``guide`` was never admitted, so step 2 refuses the dangling ``supersedes`` id before the
        # mandatory check runs; the discriminating outside-set cases are group 7's Section20 (14.53, 14.54)
        self.assertEqual(got, (False, ("REF_RECORD",)))
        full = self.consultation("FORK", supersedes=[a, b["id"]], n=4)
        self.assertEqual(self.dispatch(full), (True, ()))

    def test_unqualified_and_accepted_supersede_nothing(self) -> None:
        c, i = self.imported()
        self.assertEqual(self.dispatch(self.consultation("UNQUALIFIED")), (True, ()))
        self.assertEqual(self.state().current(i), T, "network loss flaps nothing")
        for outcome in ("UNQUALIFIED", "ACCEPTED"):
            with self.subTest(outcome):
                naming = self.consultation(outcome, supersedes=[c], n=5)
                self.assertEqual(self.dispatch(naming), (False, ("AUTH_SUPERSEDES",)))

    def test_a_later_accepted_consultation_restores_nothing_by_itself(self) -> None:
        c, i = self.imported()
        # PG12-Q Q14 14.57: both set-up dispatches admitted (a refused fresh ACCEPTED would also leave F)
        self.assertEqual(self.dispatch(self.consultation("NOT_ACCEPTED", supersedes=[c])), (True, ()))
        self.assertEqual(self.dispatch(self.consultation(n=6)), (True, ()))
        self.assertEqual(self.state().valid("model"), F, "a fresh import is needed (GR38)")


class Consumer(External):
    def test_a_validity_entry_on_the_external_subject(self) -> None:
        """A consumer's acceptance resting on ``validity(model)`` is current exactly while ``model`` is valid."""

        from ._scenario import attested

        g = self.triple("guide")
        m = self.state().s.subject_triple("model")[2]
        acceptance = record("ACCEPTANCE", target=g, outcome="PASS", actor=self.human(),
                            basis=[content("guide", g["rev"]), validity("model", m)])
        refused = attested(acceptance)
        decision = self.as_human(*refused)
        self.assertNotIn(acceptance["id"], decision.admitted, "STALE_BASIS: model not yet valid")
        # PG12-Q Q14 14.44 (L9g.2 account table Q14 §3): the refusal's code itself (admission/currency.py)
        self.assertIn("STALE_BASIS", dict(decision.refused).get(acceptance["id"], ()), decision)
        c, _ = self.imported()
        acceptance = with_id({**acceptance, "reason": ["again"]})
        decision = self.as_human(*attested(acceptance))
        self.assertIn(acceptance["id"], decision.admitted, decision)
        self.assertEqual(self.state().current(acceptance["id"]), T)
        self.dispatch(self.consultation("FORK", supersedes=[c]))
        self.assertEqual(self.state().current(acceptance["id"]), F, "the import non-current, so the consumer's entry")


class Compromise(External):
    def test_a_consultation_under_a_later_compromised_key_supports_nothing(self) -> None:
        c, i = self.imported()
        self.assertEqual(self.state().valid("model"), T)
        at = self.state().s.position_of(c)
        self.lifecycle("COMPROMISED", self.issuer.trust_root(), from_position=at)
        d = self.state()
        self.assertEqual((d.current(c), d.valid("model")), (F, F))

    def test_a_compromise_after_it_leaves_it(self) -> None:
        c, i = self.imported()
        self.lifecycle("COMPROMISED", self.issuer.trust_root(), from_position=self.state().s.position_of(c) + 1)
        self.assertEqual(self.state().valid("model"), T)




def _adopting():
    from .test_phase_g_step6 import Adopting

    return Adopting


class PinChange(_adopting(), External):
    """A pin change is an ordinary local change (§20.1): here a foreign manifest's, adopted records-only (SD-69). It
    gives ``model`` a new triple, so the old import leaves ``ACC`` (8c-ii's row)."""

    def setUp(self) -> None:
        from ssds.admission.engine import Admission

        super().setUp()
        self.real = Admission(self.home, "demo", self.trees, product=self.product)

    def test_the_old_import_leaves_acc(self) -> None:
        _, i = self.imported()
        before = self.triple()
        moved = PINNED.replace(GIT["commit"], "c" * 40)
        decision = self.adopt(self.foreign(moved, "the pin moved"))
        self.assertEqual((decision.decision, decision.reasons), ("ACCEPT", ()), decision)
        d = self.state()
        self.assertNotEqual(self.triple(), before)
        self.assertEqual((d.acceptances("model"), d.valid("model")), ([], F))


class BoundingScope(unittest.TestCase):
    """8a's second re-check, traced there and tested here: a realization bounded by a judgment whose scope holds an
    ``EXTERNAL`` unit is non-current once the pin changes, since the judgment's membership digest no longer holds."""

    def test_a_pin_change_makes_the_bounded_realization_non_current(self) -> None:
        from . import test_assessment as ta
        from .test_phase_f_step9f_ii_i import complete

        pinned = '\n    [[unit]]\n    id = "lib"\n    kind = "EXTERNAL"\n    scope = [' + toml(FORMS_PKG) + ']\n'
        with mock.patch.object(ta, "UNITS", ta.UNITS + pinned):
            r = ta.Runs()
            bound = complete(r, sorted(r.sc.derive().s.view.structure.units))
            real = r.run(r.trees["T0"], ta.GOOD, bounded_by=[bound])
        d = r.sc.derive()
        self.assertEqual((d.current(bound), d.current(real["id"])), (T, T), "the fixture")
        r.sc.manifest = r.sc.manifest.replace(FORMS_PKG["version"], "1.26.5")
        r.sc.absorb({})  # the foreign manifest observed: lib's scope a quarantined delta
        self.adopt(r.sc, ("lib", "scope"))
        d = r.sc.derive()
        self.assertNotEqual(d.s.view.rev("lib"), r.sc.view(r.trees["T0"]).rev("lib"), "the pin moved")
        self.assertEqual((d.current(bound), d.current(real["id"])), (F, F))

    def adopt(self, sc, key) -> None:
        """A records-only adoption of ``key``'s quarantined value (SD-69), as Admission would append it."""

        from ssds.content import decl_to_json

        from ._fixtures import admission_body
        from .test_phase_f_step4c import _decl_value

        absorption, value = sc.derive().s.current_delta(key)
        element = {"absorption": absorption, "key": list(key), "value": _decl_value(decl_to_json({key: value}), key)}
        sc.entries.append(admission_body(sc.position, sc.head, sc.head, deltas=[element]))


class NativeExternal(External):
    """An ``EXTERNAL`` subject in ``NATIVE`` mode (a fixture genesis): still no ``ACCEPT``, ``GATE`` or ``REVALIDATE``
    for it (B6), and its imports still count (GR36: any mode but ``UNCLASSIFIED``)."""

    MODE = {"mode": "NATIVE", "ruleset": "ssds-rules/1"}

    def spec(self, **overrides):
        modes = overrides.pop("modes", None)
        if modes is not None:
            modes = {**modes, "model": self.MODE}
            overrides["modes"] = modes
        return super().spec(**overrides)

    def test_no_accept_and_imports_count(self) -> None:
        self.assertEqual(self.state().s.mode("model"), "NATIVE", "the fixture")
        self.assertFalse([o for o in Workflow(self.state()).obligations
                          if o.kind in ("ACCEPT", "GATE", REVISING) and (o.target.get("subject") == "model")])
        _, i = self.imported()
        d = self.state()
        self.assertEqual((d.acceptances("model"), d.valid("model")), ([i], T))
        self.assertIn(("current", i), d.static_deps(("valid", "model")), "the cycle check sees the import's edge")


class UnclassifiedExternal(NativeExternal):
    """An ``EXTERNAL`` subject in ``UNCLASSIFIED`` mode: excluded from every acceptance basis until classified
    (Manual §19.1), so an import is refused and none would count (GR36)."""

    MODE = {"mode": "UNCLASSIFIED"}

    def setUp(self) -> None:
        """``RequestFixture``'s genesis, with ``UNCLASSIFIED`` among the fixture's modes."""

        from ssds.admission.engine import Admission
        from ssds.admission.genesis import admit_genesis, prepare_genesis

        from .test_admission_genesis import GenesisFixture

        with mock.patch.object(test_admission_genesis, "MANIFEST", PINNED):
            GenesisFixture.setUp(self)
        modes = {"guide": {"mode": "NATIVE", "ruleset": "ssds-rules/1"}, "*": {"mode": "UNGOVERNED"}}
        with mock.patch("ssds.admission.genesis.SHADOW_MODES", ("LEGACY", "UNGOVERNED", "NATIVE", "UNCLASSIFIED")):
            prepared = prepare_genesis(self.spec(modes=modes), self.home, self.trees)
            self.assertTrue(prepared.valid, prepared.problems)
            admit_genesis(self.home, "demo", sshsig(self.private, prepared.message))
        self.admission = Admission(self.home, "demo", self.trees)
        self.issuer = self.register_issue_key()

    def test_no_accept_and_imports_count(self) -> None:
        self.assertEqual(self.state().s.mode("model"), "UNCLASSIFIED", "the fixture")
        c = self.consultation()
        self.assertEqual(self.dispatch(c), (True, ()))
        i = self.importing(c["id"])
        self.assertEqual(self.admitted(self.as_human(i), i["id"]), (False, ("REF_TARGET",)))
        self.assertEqual(self.state().s.acceptance_kinds("model"), ())


class TwoExternal(External):
    """8c-ii's check, B1: a second ``EXTERNAL`` unit ``lib``, so a consultation of another triple is real. ``lib`` has
    its own git pin since L8g, whose Admission refuses a reading consultation of a package-pinned unit (R170);
    that case is ``PackagePinned``'s."""

    MANIFEST = PINNED + external(GIT_LIB, "lib")

    def test_an_import_citing_another_units_consultation_is_refused(self) -> None:
        """M1: the cited consultation must be of the import's own triple."""

        other = self.consultation(target=self.triple("lib"))
        self.assertEqual(self.dispatch(other), (True, ()))
        i = self.importing(other["id"])
        admitted, codes = self.admitted(self.as_human(i), i["id"])
        self.assertFalse(admitted)
        self.assertIn("REF_RECORD", codes)

    def test_the_standing_set_is_the_triples_own(self) -> None:
        """M5: a FORK of ``model`` supersedes ``model``'s consultations only; one naming ``lib``'s is refused."""

        mine, _ = self.imported()
        theirs = self.consultation(target=self.triple("lib"), n=7)
        self.assertEqual(self.dispatch(theirs), (True, ()))
        self.assertEqual(self.dispatch(self.consultation("FORK", supersedes=[mine, theirs["id"]], n=8)),
                         (False, ("AUTH_SUPERSEDES",)))
        self.assertEqual(self.dispatch(self.consultation("FORK", supersedes=[mine], n=9)), (True, ()))


class PackagePinned(External):
    """TwoExternal's former ``lib``, pinned to a package (gate-lift plan L8g, test item 9; R169-R170, G-G8): GR37 builds
    no package consultation, so no repository can match its pin, and Admission refuses an ``ACCEPTED`` or
    ``NOT_ACCEPTED`` of it ``REF_TARGET``, whatever ``repository`` it names; an outcome reading no subject is
    admitted as before."""

    MANIFEST = PINNED + external(FORMS_PKG, "lib")

    def test_a_reading_consultation_is_refused_and_a_fork_admitted(self) -> None:
        lib = self.triple("lib")
        for n, outcome in enumerate(("ACCEPTED", "NOT_ACCEPTED"), start=1):
            for repository in (FORMS["ACCEPTED"]["repository"], GIT["git"]):
                with self.subTest(outcome=outcome, repository=repository):
                    rec = self.consultation(outcome, target=lib, n=n)
                    rec = with_id({**rec, "fields": {**rec["fields"], "repository": repository}})
                    self.assertEqual(self.dispatch(rec), (False, ("REF_TARGET",)))
        self.assertEqual(self.dispatch(self.consultation("FORK", target=lib)), (True, ()))


class Floors(External):
    """8c-ii's check, B1 (M13, M6)."""

    def test_a_humans_consultation_is_refused_at_authorization(self) -> None:
        """8c-i deferred it here: it passes authentication under a human binding, and ``MACHINERY_FLOOR`` refuses it."""

        rec = with_id({**self.consultation(), "actor": self.human(), "actor_class": "HUMAN"})
        self.assertEqual(self.admitted(self.as_human(rec), rec["id"]), (False, ("AUTH_ACTOR",)))

    def test_only_a_consultation_supersedes_a_consultation(self) -> None:
        """Catalogue §8.3 step 3: "only by Admission's mandatory supersession on an adverse consultation"."""

        c, i = self.imported()
        g = self.triple("guide")
        acceptance = record("ACCEPTANCE", target=g, outcome="PASS", basis=[content("guide", g["rev"])],
                            actor=self.human(), supersedes=[c])
        from ._scenario import attested

        decision = self.as_human(*attested(acceptance))
        self.assertNotIn(acceptance["id"], decision.admitted)
        self.assertIn("AUTH_SUPERSEDES", dict(decision.refused).get(acceptance["id"], ()))
        self.assertEqual(self.state().current(i), T)

    def test_a_pending_frame_is_refused(self) -> None:
        """8c-ii's check, N1: neither kind is admitted outside the admitted frame."""

        frame = {"transformation": "sha256:" + "9" * 64}
        for rec in (with_id({**self.consultation(n=11), "frame": frame}),):
            got = self.dispatch(rec)
            self.assertFalse(got[0])
            # PG12-Q Q14 14.60: refused by frame existence at step 2 (``REF_TRANSFORMATION``); the explicit
            # ADMITTED-frame rule for both EXTERNAL_* kinds is BLOCKED at the gate lift (8c-ii check N1)
            self.assertEqual(got, (False, ("REF_TRANSFORMATION",)))


if __name__ == "__main__":
    unittest.main()

