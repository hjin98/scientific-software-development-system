"""Gate-lift plan §4.10, L8f: S-2, a foreign change's dispositions, and S-3's disposition step for a foreign change
(readings R161-R166; the register's S-2 row, SD-115, SD-117; C36, SD-187).

A foreign change is an ``ABSORPTION`` entry that moved the observed tree (``State.foreign_changes``; catalogue §18.4,
GR14). Its disposition names ``{absorption: a}`` (R160). L8f gives it an owner-less judgment (R161: SD-117's rule), its
own step-2 branch at Admission (R162: ``REF_TARGET``, ``BASIS_MINIMUM``, the dangling-identity ``REF_TARGET``,
``REF_PATHS``, each a refusal only, the chain continuing for a passing record), the supersession rule the existing
``supersession_target`` equality realizes (R163), the gates it lifts (R164: ``_ACCEPTED`` and the member guard for this
record alone), S-3's disposition step for a foreign change (R165: the mapping ``{change: a}`` to ``{absorption: a}``,
R146's wait lifted) and the views (R166).

Expected values come from the plan's R161-R166 text, the S-2 model (``qualification/ssds80/models/intake_gl.py``,
``foreign_disposition`` and ``stands``) and its 13 cases and S-3's three carried cases
(``cases_gl_intake.py``), each cited by name; never from the code under test. Admission cases run the real
``Admission`` with signed requests on a fixture ledger with real absorbed foreign changes (``Foreign``), and F1's
cases the F1-composed Admission (``entry_policy=shadow_boundary``). Derivation-only cases run L8d's scenario
(``test_gate_lift_l8d.Object``) or a scenario under a ``[domains.""]`` policy.
"""

from __future__ import annotations

import unittest

from ssds.admission.authorize import _record_codes
from ssds.admission.checks import REASONS, guarded_member
from ssds.admission.engine import Admission, shadow_boundary
from ssds.admission.request import BoundaryRefused, request_message
from ssds.content import decl_to_json
from ssds.derivation import Workflow, derive, queries
from ssds.derivation.queries import intake_object
from ssds.derivation.reports import Reports
from ssds.derivation.workflow import ANSWERED, HUMAN, READY, WAITING
from ssds.ledger.read import read_chain, record_violations, with_id

from ._fixtures import commit, record, sshsig
from ._scenario import HUMAN_B, OWNER, Scenario, agent, attested, judgment
from .test_admission_requests import RequestFixture, finding
from .test_briefs import renderer
from .test_gate_lift_l8d import Object
from .test_phase_g_step2b import DOC, FILES, digest
from .test_phase_g_step2d import quarantining

#: Manual §18.3's nine outcomes (R166)
OUTCOMES = ("ABSORB", "RECONCILE", "SPLIT", "ARCHIVE", "RETAIN_AS_EVIDENCE", "MARK_GENERATED", "QUARANTINE", "REJECT",
            "DISPOSABLE")
GHOST = "sha256:" + "4" * 64
NEVER_HELD = {"mode": "content", "target": {"unit": "guide", "rev": "sha256:" + "9" * 64}, "class": "EXACT"}


def identity(target: dict) -> dict:
    """An ``identity`` basis entry on ``target`` (R160's ``{absorption}`` type, or a delta's own)."""

    return {"mode": "identity", "target": target, "class": "EXACT"}


def on(a: str) -> dict:
    """The minimum basis entry on a foreign change's target (SD-115)."""

    return identity({"absorption": a})


class Foreign(RequestFixture):
    """A ``RequestFixture`` ledger (``guide`` NATIVE) after three pushes, each absorbed by the real Admission:

    - ``a0``: an empty push, an ``ABSORPTION`` that moved nothing, so no foreign change (``absorption_without_intake``);
    - ``a``: a foreign change that changes ``.ssds/manifest.toml`` (``ssds.policy``'s scope term, the reserved-leaf
      delta SD-69 adopts), adds ``src/added.py`` and removes the governed ``src/tool.py`` (item 6b);
    - ``b``: a second foreign change, of ``guide.md`` (item 6b's supersession negative; item 4's quarantine).
    """

    def setUp(self) -> None:
        super().setUp()
        self.real = Admission(self.home, "demo", self.trees, product=self.product)
        self.a0 = self.push("an empty push")
        manifest = self.product / ".ssds" / "manifest.toml"
        manifest.write_text(manifest.read_text().replace('scope = [{ file = ".ssds/policy.toml" }]',
                                                         'scope = [{ path = ".ssds/policy.toml" }]', 1))
        (self.product / "src" / "added.py").write_text("x = 1\n")
        (self.product / "src" / "tool.py").unlink()
        self.a = self.push("a foreign change")
        guide = self.product / "guide.md"
        guide.write_text(guide.read_text() + "\nMore.\n")
        self.b = self.push("another foreign change")
        changes = {c.absorption: c for c in self.state().foreign_changes}
        self.assertEqual(set(changes), {self.a, self.b}, "the fixture: a0 moved nothing")
        self.assertEqual((changes[self.a].paths, changes[self.a].removed),
                         ((".ssds/manifest.toml", "src/added.py"), ("src/tool.py",)), "the fixture")
        self.assertTrue(changes[self.a].base.governed("src/tool.py"), "the fixture: a governed removed path")
        self.assertEqual((changes[self.b].paths, changes[self.b].removed), (("guide.md",), ()), "the fixture")

    def push(self, message: str) -> str:
        """A push absorbed by the real Admission (its request's own decision does not matter); its entry's digest."""

        self.observed = commit(self.product, message)
        self.submit([with_id({**finding(note=message), "actor": self.human()})])
        chain = read_chain(self.home.ledger_repository("demo"), "demo")
        (found,) = [e.digest for e in chain.entries
                    if e.entry.get("entry_kind") == "ABSORPTION" and e.entry["obs"] == self.observed]
        return found

    def f1(self) -> Admission:
        """The F1-composed Admission: the real shadow ledger's entry policy on this fixture ledger."""

        return Admission(self.home, "demo", self.trees, product=self.product, entry_policy=shadow_boundary)

    def human_request(self, records, adopted=()) -> dict:
        req = self.request(list(records), base_position=len(self.entries()) - 1, base_commit=self.observed,
                           adopted_deltas=list(adopted))
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        return req

    def submit(self, records, adopted=(), admission=None):
        return (admission or self.real).admit(self.human_request(records, adopted), self.observed)

    def as_agent(self, records):
        """The records bound to a reviewer task's envelope and submitted by its agent with the task's one
        ``TASK_RESULT`` (§25.1; R9's request, C11): (decision, the bound records). Any ``REVIEWER`` envelope may
        dispose (R166's disclosure; ``roles.py``)."""

        issued = self.issue()
        bound = [self.bind(r, issued) for r in records]
        own = self.bind(record("TASK_RESULT", target={"task": issued.envelope["task_id"]}, outcome="COMPLETE",
                               fields={"slots": {"claims": {"none": "NONE_MADE"}, "findings": {"none": "NONE_FOUND"}}}),
                        issued)
        decision = self.real.admit(self.signed(issued, [*bound, own], base_commit=self.observed), self.observed)
        return decision, bound

    def state(self):
        return derive(read_chain(self.home.ledger_repository("demo"), "demo"), self.trees).s

    def support(self):
        return derive(read_chain(self.home.ledger_repository("demo"), "demo"), self.trees)

    def workflow(self) -> Workflow:
        return Workflow(self.support())

    def foreign(self, outcome: str = "REJECT", a: str | None = None, basis=None, fields=None, supersedes=(),
                **extra) -> dict:
        """A human's ``INTAKE_DISPOSITION`` of foreign change ``a`` (default ``self.a``) with its minimum basis;
        ``extra`` overrides record members (``recorded_at``)."""

        a = self.a if a is None else a
        return with_id({**record("INTAKE_DISPOSITION", target={"absorption": a}, outcome=outcome, fields=fields or {},
                                 basis=[on(a)] if basis is None else basis, supersedes=supersedes),
                        "actor": self.human(), **extra})

    def quarantine(self, paths, a: str | None = None, **extra) -> dict:
        return self.foreign("QUARANTINE", a, fields={"paths": list(paths)}, **extra)

    def code(self, rec: dict, adopted=(), admission=None):
        """The record's own refusal codes, or None when it is admitted."""

        decision = self.submit([rec], adopted, admission)
        return None if rec["id"] in decision.admitted else dict(decision.refused).get(rec["id"], decision.reasons)

    def admitted(self, *records) -> None:
        decision = self.submit(list(records))
        for rec in records:
            self.assertIn(rec["id"], decision.admitted, (decision.reasons, decision.refused))

    def admission_entry(self) -> str:
        chain = read_chain(self.home.ledger_repository("demo"), "demo")
        return next(e.digest for e in chain.entries if e.entry.get("entry_kind") == "ADMISSION")

    def steps(self, a: str, w: Workflow | None = None) -> dict:
        w = w or self.workflow()
        return {o.params.get("step", "investigate"): o for o in w.obligations
                if o.kind == "INTAKE" and o.target == {"change": a}}

    def classify(self, paths=("src/added.py",)) -> dict:
        """A human's ``INTAKE_CLASSIFICATION`` bearing on ``a`` (an advisory record; GR19), admitted."""

        rec = with_id({**record("INTAKE_CLASSIFICATION", target={"paths": list(paths)}, outcome="PROPOSED",
                                fields={"kind": "D4"}), "actor": self.human()})
        self.admitted(rec)
        return rec


# -- item 1: S-2's 13 cases at the real Admission ------------------------------------------------------------------


class S2Cases(Foreign):
    """Item 1: the round's §S-2 cases (``cases_gl_intake.py``, ``intake_gl.foreign_disposition`` and ``stands``),
    each at the real Admission on the fixture's absorbed foreign change ``a``."""

    def test_foreign_change_disposition_admitted(self) -> None:
        """``foreign_change_disposition_admitted`` → ADMIT: a ``REJECT`` naming the foreign change's absorption, with
        its minimum basis (R162)."""

        rec = self.foreign("REJECT")
        self.assertEqual(record_violations(rec), [], "schema-valid first")
        decision = self.submit([rec])
        self.assertEqual((decision.decision, decision.admitted), ("ACCEPT", (rec["id"],)), decision)
        self.assertIn(rec["id"], self.state().records)

    def test_absorption_without_intake_refused(self) -> None:
        """``absorption_without_intake_refused`` → ``REF_TARGET`` (R162 step 1): ``a0``, an absorption that moved
        nothing, and an ``ADMISSION`` entry's digest are no intake object of the foreign kind."""

        for name, a0 in (("an absorption that moved nothing", self.a0), ("an ADMISSION entry", self.admission_entry()),
                         ("no entry", GHOST)):
            with self.subTest(name):
                self.assertEqual(self.code(self.foreign("REJECT", a0)), ("REF_TARGET",))

    def test_delta_target_is_not_the_absorption_target(self) -> None:
        """``delta_target_is_not_the_absorption_target`` → ``REF_TARGET`` through the delta branch, on a key that is
        no delta of ``a`` (item 6b). A marked substitution (R164): the model's default basis ``{absorption: a}`` is
        guarded on a delta disposition, so the record carries the delta's own identity entry. Its positive control,
        the key ``a`` did change, is admitted."""

        nokey = {"absorption": self.a, "key": ["guide", "scope"]}
        rec = with_id({**record("INTAKE_DISPOSITION", target=nokey, outcome="REJECT", basis=[identity(nokey)]),
                       "actor": self.human()})
        self.assertEqual(self.code(rec), ("REF_TARGET",))
        guarded = with_id({**rec, "basis": [on(self.a)]})
        self.assertEqual(self.code(guarded), ("SCHEMA_UNSUPPORTED",), "the model's default basis: R164's guard")
        key = {"absorption": self.a, "key": ["ssds.policy", "scope"]}
        delta = with_id({**record("INTAKE_DISPOSITION", target=key, outcome="REJECT", basis=[identity(key)]),
                         "actor": self.human()})
        self.assertIsNone(self.code(delta), "a delta of a: the control")

    def test_basis_minimum_is_the_target(self) -> None:
        """``basis_minimum_is_the_target`` → ``BASIS_MINIMUM`` (SD-115; R162 step 2): no basis."""

        self.assertEqual(self.code(self.foreign("REJECT", basis=[])), ("BASIS_MINIMUM",))
        self.assertIn("BASIS_MINIMUM", REASONS)

    def test_basis_on_another_target_is_not_the_minimum(self) -> None:
        """``basis_on_another_target_is_not_the_minimum`` → ``BASIS_MINIMUM``: the entry names a real ``ABSORPTION``
        entry other than the target (``a0``, which moved nothing, as the model's ``a0``; and ``b``), so the
        dangling-identity ``REF_TARGET`` cannot answer first (same-family N1)."""

        for name, other in (("a0", self.a0), ("b", self.b)):
            with self.subTest(name):
                self.assertEqual(self.code(self.foreign("REJECT", basis=[on(other)])), ("BASIS_MINIMUM",))

    def test_quarantine_names_changed_or_added_paths(self) -> None:
        """``quarantine_names_changed_or_added_paths`` → ADMIT (catalogue §18.4): the manifest it changed and
        ``src/added.py`` it added."""

        rec = self.quarantine([".ssds/manifest.toml", "src/added.py"])
        self.assertIsNone(self.code(rec))

    def test_quarantine_of_a_removed_path_refused(self) -> None:
        """``quarantine_of_a_removed_path_refused`` → ``REF_PATHS`` (R162 step 4; the model's ``removed_paths_too``
        reading is refused): ``src/tool.py``, which ``a`` only removed, alone and beside an added path; a path ``a``
        did not touch, and a directory prefix (exact membership)."""

        for paths in (["src/tool.py"], ["src/added.py", "src/tool.py"], ["guide.md"], ["src"]):
            with self.subTest(paths=paths):
                self.assertEqual(self.code(self.quarantine(paths)), ("REF_PATHS",))
        self.assertIn("REF_PATHS", REASONS)

    def test_empty_quarantine_paths_refused(self) -> None:
        """``empty_quarantine_paths_refused``: the model's ``REF_PATHS`` is ``SCHEMA_RECORD`` here (R162's mapping,
        marked): GR24's shared step-1 rule answers first, for every target."""

        rec = self.quarantine([])
        self.assertIn("a QUARANTINE names paths, and no other disposition does", record_violations(rec))
        self.assertIn("SCHEMA_RECORD", self.code(rec))

    def test_paths_only_on_quarantine(self) -> None:
        """``paths_only_on_quarantine``: the model's ``REF_PATHS`` is ``SCHEMA_RECORD`` here (R162's mapping, marked;
        GR24)."""

        rec = self.foreign("REJECT", fields={"paths": [".ssds/manifest.toml"]})
        self.assertIn("a QUARANTINE names paths, and no other disposition does", record_violations(rec))
        self.assertIn("SCHEMA_RECORD", self.code(rec))

    def test_supersession_across_target_types_refused(self) -> None:
        """``supersession_across_target_types_refused`` → ``AUTH_SUPERSEDES`` (R163, R160's mapping of
        ``REF_SUPERSEDES``): the author's attested ``ABSORB`` of ``{absorption: a}`` superseding the author's delta
        disposition of the same absorption, another target."""

        key = {"absorption": self.a, "key": ["ssds.policy", "scope"]}
        delta = with_id({**record("INTAKE_DISPOSITION", target=key, outcome="REJECT", basis=[identity(key)]),
                         "actor": self.human()})
        self.admitted(*attested(delta))
        absorb = self.foreign("ABSORB", supersedes=[delta["id"]])
        decision = self.submit(attested(absorb))
        self.assertNotIn(absorb["id"], decision.admitted)
        self.assertEqual(dict(decision.refused).get(absorb["id"]), ("AUTH_SUPERSEDES",))

    def test_supersession_names_the_same_target(self) -> None:
        """``supersession_names_the_same_target`` → ``AUTH_SUPERSEDES`` for another foreign change's disposition
        (``b``, item 6b); its positive control, the author's attested reassessment of the same target, is admitted
        (R163: with no owner and unknown authors, only the author, attested, may supersede)."""

        mine, other = self.foreign("REJECT"), self.foreign("REJECT", self.b)
        self.admitted(*attested(mine), *attested(other))
        across = self.foreign("ABSORB", supersedes=[other["id"]])
        self.assertEqual(dict(self.submit(attested(across)).refused).get(across["id"]), ("AUTH_SUPERSEDES",))
        same = self.foreign("ABSORB", supersedes=[mine["id"]])
        self.admitted(*attested(same))
        support = self.support()
        self.assertTrue(support.j.stands(same["id"]))
        self.assertFalse(support.j.stands_adverse(mine["id"]), "superseded by a standing reassessment")

    def test_only_a_human_absorb_stands(self) -> None:
        """``only_a_human_absorb_stands`` → ``(False, True, True)`` (SD-115, F-b; §5.10 (d)): an agent's ``ABSORB``
        is admitted and does not stand; an attested human's stands; an agent's ``QUARANTINE`` stands by existence."""

        decision, (agent_absorb,) = self.as_agent([self.foreign("ABSORB")])
        self.assertIn(agent_absorb["id"], decision.admitted, decision)
        decision, (agent_quarantine,) = self.as_agent([self.quarantine(["src/added.py"])])
        self.assertIn(agent_quarantine["id"], decision.admitted, decision)
        human = self.foreign("ABSORB", recorded_at="2026-10-19T00:00:01Z")
        self.admitted(*attested(human))
        j = self.support().j
        self.assertEqual((j.stands(agent_absorb["id"]), j.stands(human["id"]),
                          j.stands_adverse(agent_quarantine["id"])), (False, True, True))

    def test_only_a_human_absorb_stands_end_to_end(self) -> None:
        """``only_a_human_absorb_stands``, end to end (item 1; S-3's ``non_standing_absorb_discharges_nothing``): with
        a standing classification, the agent's admitted ``ABSORB`` discharges nothing: the disposition step stays
        ``READY`` for the human."""

        self.classify()
        decision, (agent_absorb,) = self.as_agent([self.foreign("ABSORB")])
        self.assertIn(agent_absorb["id"], decision.admitted, decision)
        w = self.workflow()
        steps = self.steps(self.a, w)
        self.assertEqual((w.discharge(steps["dispose"]), w.readiness(steps["dispose"]).state), ("OPEN", READY))
        self.assertEqual(w.intake_dispositions({"change": self.a}), [])

    def test_unattested_human_absorb_does_not_stand(self) -> None:
        """``unattested_human_absorb_does_not_stand`` → False (F-b): admitted, and standing for nothing."""

        rec = self.foreign("ABSORB")
        self.admitted(rec)
        self.assertFalse(self.support().j.stands(rec["id"]))
        self.assertEqual(self.workflow().intake_dispositions({"change": self.a}), [])


# -- item 2: the owner ---------------------------------------------------------------------------------------------


class TheOwner(unittest.TestCase):
    """Item 2 (R161, SD-117's rule for S-2's target): under a policy with a ``[domains.""]`` owner and adjudicators,
    a foreign change's disposition has no owner, so its disagreements route only to the adverse author's reassessment,
    and the ``[domains.""]`` owner may not supersede."""

    ROOT = "human:SHA256:root"
    POLICY = f'schema = 1\n[domains.""]\nowner = "{ROOT}"\nadjudicators = ["{ROOT}"]\n'

    def setUp(self) -> None:
        self.sc = Scenario(DOC, {**FILES, "notes.md": "n\n"}, policy=self.POLICY)
        quarantining(self.sc)
        self.a = digest(self.sc, 1)
        self.absorb = judgment("INTAKE_DISPOSITION", {"absorption": self.a}, "ABSORB", actor=HUMAN_B,
                               basis=[on(self.a)])
        self.sc.admit(*attested(self.absorb))

    def reject(self, actor: str, actor_class: str = "HUMAN") -> dict:
        rec = judgment("INTAKE_DISPOSITION", {"absorption": self.a}, "REJECT", actor=actor, actor_class=actor_class,
                       basis=[on(self.a)])
        self.sc.admit(rec)
        return rec

    def disagreement(self, w: Workflow, rec: dict):
        (o,) = [o for o in w.of_kind("ADJUDICATE_DISAGREEMENT") if o.target == {"record": rec["id"]}]
        self.assertEqual(o.params, {"vetoes": self.absorb["id"]})
        return o

    def test_no_owner(self) -> None:
        """R161: ``owner`` is None for an ``{absorption}`` record, though ``[domains.""]`` names one."""

        d = self.sc.derive()
        self.assertIsNone(d.j.owner(self.absorb))
        self.assertTrue(d.j.unowned(self.absorb))

    def test_a_human_authors_veto_routes_to_reassessment_only(self) -> None:
        """R161: a human's foreign ``REJECT`` vetoing the attested ``ABSORB`` derives a disagreement whose only route
        is ``1:reassessment``."""

        rec = self.reject(OWNER)
        w = Workflow(self.sc.derive())
        self.assertTrue(w.d.j.vetoed(self.absorb["id"]))
        o = self.disagreement(w, rec)
        self.assertEqual(w.eligible_judges(o), ("1:reassessment",))
        self.assertNotIn("no eligible judge", w.readiness(o).waiting_on)

    def test_an_agent_authors_veto_has_no_route_and_waits_with_human_attention(self) -> None:
        """R161: an agent's foreign ``REJECT`` derives a route-less disagreement, waiting "no eligible judge" with
        human attention (unanswerable until L8m, C37; SD-117's ownerless delta)."""

        rec = self.reject(agent("x"), "AGENT")
        w = Workflow(self.sc.derive())
        o = self.disagreement(w, rec)
        self.assertEqual(w.eligible_judges(o), ())
        self.assertEqual(w.readiness(o), type(w.readiness(o))(WAITING, ("no eligible judge",)))
        self.assertIn({"waiting": o.id}, [a.target for a in w.obligations if a.kind == "HUMAN_ATTENTION"])

    def test_the_root_owners_supersession_is_refused(self) -> None:
        """R161, R163: the ``[domains.""]`` owner's attested supersession of the adverse disposition is refused
        ``AUTH_SUPERSEDES`` at step 3 (``authorize._supersession_authorized``, through ``_record_codes``)."""

        rec = self.reject(agent("x"), "AGENT")
        sup = judgment("INTAKE_DISPOSITION", {"absorption": self.a}, "ABSORB", actor=self.ROOT, supersedes=[rec["id"]],
                       basis=[on(self.a)])
        self.sc.admit(*attested(sup))  # the trial state holds the request's records, as Admission's does
        self.assertEqual(_record_codes(sup, None, self.sc.derive(), None, None), {"AUTH_SUPERSEDES"})


# -- item 3: S-3's carried cases, and an end-to-end run --------------------------------------------------------------


class CarriedS3(unittest.TestCase):
    """Item 3: S-3's cases carried from L8d, foreign form, at the real derivation (L8d's ``Object``: one foreign
    change ``{change: a}`` at position 1; a classification of its manifest path)."""

    def dispose(self, ob: Object, outcome: str = "ABSORB", actor: str = HUMAN_B, actor_class: str = "HUMAN",
                attest: bool = True) -> dict:
        rec = judgment("INTAKE_DISPOSITION", {"absorption": ob.a}, outcome, actor=actor, actor_class=actor_class,
                       basis=[on(ob.a)])
        ob.sc.admit(*(attested(rec) if attest else [rec]))
        return rec

    def test_non_standing_absorb_discharges_nothing(self) -> None:
        """S-3 ``non_standing_absorb_discharges_nothing`` (carried whole from L8d): an agent's ``ABSORB`` of the
        foreign change does not stand (S-2), so the disposition step is undischarged and ``READY``."""

        ob = Object()
        ob.classify({"paths": [".ssds/manifest.toml"]})
        self.dispose(ob, actor=agent("x"), actor_class="AGENT", attest=False)
        self.assertEqual(ob.summary(ob.change), (("dispose", "human", False), ("investigate", "investigator", True)))
        self.assertEqual(ob.w().readiness(ob.steps(ob.change)["dispose"]).state, READY)

    def test_standing_disposition_discharges_both(self) -> None:
        """S-3 ``standing_disposition_discharges_both``, foreign form (R165): an attested human's ``ABSORB``, and
        separately an agent's adverse disposition standing by existence (§5.10 (d)), each discharge both steps."""

        for name, kw in (("an attested human's ABSORB", {}),
                         ("an agent's REJECT", {"outcome": "REJECT", "actor": agent("x"), "actor_class": "AGENT",
                                                "attest": False})):
            with self.subTest(name):
                ob = Object()
                ob.classify({"paths": [".ssds/manifest.toml"]})
                self.dispose(ob, **kw)
                self.assertEqual(ob.summary(ob.change),
                                 (("dispose", "human", True), ("investigate", "investigator", True)))
                w = ob.w()
                self.assertEqual({w.readiness(o).state for o in ob.steps(ob.change, w).values()}, {ANSWERED})

    def test_disposition_without_classification_ends_investigation(self) -> None:
        """S-3 ``disposition_without_classification_ends_investigation``, foreign form: a standing disposition and
        no classification leave the investigator step alone, discharged."""

        ob = Object()
        self.dispose(ob)
        self.assertEqual(ob.summary(ob.change), (("investigate", "investigator", True),))

    def test_the_mapping_reads_the_foreign_target_only(self) -> None:
        """R165's mapping: ``{change: a}`` reads ``{absorption: a}``'s standing records, never a delta disposition of
        the same absorption, and the investigator step keeps its target and no ``params`` (R144)."""

        ob = Object()
        ob.classify({"paths": [".ssds/manifest.toml"]})
        ob.dispose("REJECT")  # the delta's disposition (L8d's helper), attested
        w = ob.w()
        self.assertEqual(w.intake_dispositions(ob.change), [])
        rec = self.dispose(ob, "REJECT")
        w = ob.w()
        self.assertEqual(w.intake_dispositions(ob.change), [rec["id"]])
        investigate = ob.steps(ob.change, w)["investigate"]
        self.assertEqual((investigate.target, investigate.params), (ob.change, {}))


class EndToEnd(Foreign):
    """Item 3's end-to-end scratch run, at the real Admission: a classified foreign change's disposition step is
    ``READY`` at once (R165: R146's wait lifted); an attested human's ``ABSORB {absorption: a}`` with its basis answers
    both steps, and enacts nothing (R166): Σ, ``Q`` and governance unchanged, no realignment duty."""

    def test_classify_dispose_and_nothing_enacted(self) -> None:
        self.classify()
        w = self.workflow()
        steps = self.steps(self.a, w)
        self.assertEqual((steps["dispose"].holder, w.readiness(steps["dispose"])),
                         (HUMAN, type(w.readiness(steps["dispose"]))(READY, ())))
        self.assertEqual(w.readiness(steps["investigate"]).state, ANSWERED)
        before = self.state()
        sigma, q = before.h.sigma(before.n), before.s0.quarantine
        governed, modes = before.view.governed_paths, {u: before.mode(u) for u in before.view.structure.units}
        absorb = self.foreign("ABSORB")
        decision = self.submit(attested(absorb))
        self.assertEqual(decision.decision, "ACCEPT", decision)
        self.assertIn(absorb["id"], decision.admitted)
        w = self.workflow()
        s = w.s
        self.assertTrue(w.d.j.stands(absorb["id"]))
        self.assertEqual({k: w.readiness(o).state for k, o in self.steps(self.a, w).items()},
                         {"dispose": ANSWERED, "investigate": ANSWERED})
        self.assertEqual((s.h.sigma(s.n), s.s0.quarantine), (sigma, q), "Σ and Q unchanged")
        self.assertIn(("ssds.policy", "scope"), s.s0.quarantine, "the delta of a is still quarantined")
        self.assertEqual((s.view.governed_paths, {u: s.mode(u) for u in s.view.structure.units}), (governed, modes))
        self.assertEqual(Reports(w).realignment_duties(), ())
        self.assertEqual(self.state().h.chain.entries[-1].entry["admission"]["adopted_deltas"], [])


# -- item 4: the QUARANTINE effect -----------------------------------------------------------------------------------


class TheQuarantineEffect(Foreign):
    """Item 4 (R166; ``support._quarantined_owners`` is target-agnostic): a foreign ``QUARANTINE`` of ``b``'s
    ``guide.md`` places ``guide`` under it, with its reason in ``queries.blocked`` and in its ``ACCEPT`` brief."""

    def test_the_owning_subject_is_quarantined(self) -> None:
        q = self.quarantine(["guide.md"], self.b)
        self.admitted(q)
        w = self.workflow()
        self.assertEqual((w.d.quarantines("guide"), w.d.ok("guide")), ((q["id"],), False))
        self.assertEqual(w.d.quarantines("code"), (), "code owns no byte of guide.md")
        self.assertIn(f"under QUARANTINE disposition {q['id']}", queries.blocked(w, "guide")["reasons"])
        (o,) = [o for o in w.obligations if o.kind == "ACCEPT" and o.target["subject"] == "guide"]
        self.assertIn(f"guide is under QUARANTINE disposition {q['id']}", renderer(w).brief(o).text)


# -- item 5: F1 and the guard ----------------------------------------------------------------------------------------


class F1AndTheGuard(Foreign):
    """Item 5 (R164): F1 still refuses every foreign disposition; the ``{absorption}`` identity-basis guard is lifted
    for a foreign disposition only, and stays on a delta disposition F1 passes, through the F1-composed Admission
    too."""

    def test_f1_refuses_every_foreign_disposition(self) -> None:
        """F1's delta-only disposition case, untouched (GR13): a foreign disposition with its basis, refused before
        Admission on the real ledger's composition."""

        for outcome in ("ABSORB", "REJECT", "QUARANTINE"):
            rec = self.quarantine(["src/added.py"]) if outcome == "QUARANTINE" else self.foreign(outcome)
            with self.subTest(outcome):
                self.assertIn("beyond SD-69", shadow_boundary(self.human_request([rec])))
                with self.assertRaises(BoundaryRefused):
                    self.submit([rec], admission=self.f1())
        self.assertNotIn(self.foreign()["id"], self.state().records)

    def sd69(self, basis, n: int = 0) -> tuple[dict, dict]:
        """The reserved-leaf delta's SD-69 ``ABSORB`` (``ssds.policy``'s scope, which ``a`` began) and its adoption
        element; ``n`` varies its ``recorded_at``."""

        s = self.state()
        key = ("ssds.policy", "scope")
        absorption, value = s.current_delta(key)
        self.assertEqual(absorption, self.a, "the fixture")
        target = {"absorption": absorption, "key": list(key)}
        element = {**target, "value": decl_to_json({key: value})["units"]["ssds.policy"]["scope"]}
        absorb = with_id({**record("INTAKE_DISPOSITION", target=target, outcome="ABSORB", basis=basis),
                          "actor": self.human(), "recorded_at": f"2026-10-19T00:00:0{n}Z"})
        return absorb, element

    def test_a_delta_dispositions_absorption_entry_stays_guarded(self) -> None:
        """R164: the SD-69 ``ABSORB`` with its adoption, carrying an ``{absorption}`` identity entry, passes F1 and is
        refused per record ``SCHEMA_UNSUPPORTED``, plain and F1-composed, neither admitted nor on the chain."""

        for n, (name, admission) in enumerate((("plain", None), ("F1", self.f1()))):
            with self.subTest(name):
                absorb, element = self.sd69([on(self.a)], n)  # each composition submits its own record
                self.assertEqual(record_violations(absorb), [], "schema-valid first")
                self.assertTrue(guarded_member(absorb))
                self.assertIsNone(shadow_boundary(self.human_request(attested(absorb), [element])), "F1 passes it")
                decision = self.submit(attested(absorb), [element], admission)
                self.assertEqual(decision.decision, "REJECT")
                self.assertEqual(dict(decision.refused).get(absorb["id"]), ("SCHEMA_UNSUPPORTED",))
                self.assertNotIn(absorb["id"], decision.admitted)
                self.assertNotIn(absorb["id"], self.state().records)

    def test_the_same_absorb_without_the_entry_is_admitted_through_f1(self) -> None:
        """R164's control: the guard is what refuses it: without the ``{absorption}`` entry the SD-69 ``ABSORB`` is
        admitted through the F1-composed Admission, and adopts its delta."""

        absorb, element = self.sd69([])
        decision = self.submit(attested(absorb), [element], self.f1())
        self.assertEqual(decision.decision, "ACCEPT", decision)
        self.assertNotIn(("ssds.policy", "scope"), self.state().s0.quarantine)

    def test_the_guard_on_other_carriers_and_entry_paths(self) -> None:
        """R164: ``guarded_member`` is lifted only for an ``INTAKE_DISPOSITION`` whose own target is ``{absorption}``,
        for every ``{absorption}`` entry of it; every other carrier, a delta disposition and a lifecycle record
        included, keeps it (L8e's ``TheMemberGuards``, ``TheLifecycleMemberGuard`` and ``TheGenesisMemberGuard`` stay
        unchanged)."""

        foreign = self.foreign("REJECT", basis=[on(self.a), on(self.b)])
        self.assertFalse(guarded_member(foreign))
        delta = {**foreign, "target": {"absorption": self.a, "key": ["ssds.policy", "scope"]}}
        lifecycle = record("KEY_LIFECYCLE", target=None, basis=[on(self.a)],
                           fields={"action": "REVOKE", "key": {"key_id": "k"}})
        finding_ = record("FINDING", target={"units": ["guide"]}, fields={"materiality": "ROUTINE"}, basis=[on(self.a)])
        for name, rec in (("a delta disposition", delta), ("a lifecycle record", lifecycle), ("a FINDING", finding_)):
            with self.subTest(name):
                self.assertTrue(guarded_member(rec))


# -- item 6: no crash, and the chain continues -----------------------------------------------------------------------


class NoCrash(Foreign):
    """Item 6 (R162, revision 147): a foreign disposition passes its own branch, reaches no delta reader
    (``delta_began``, ``delta_paths``, ``adoptable`` index ``target["key"]``) and falls through to the chain's
    remaining step-2 checks."""

    def test_absorb_reject_and_quarantine_pass_their_branch(self) -> None:
        for rec in (self.foreign("ABSORB"), self.foreign("REJECT"), self.quarantine(["src/added.py"])):
            with self.subTest(rec["outcome"]):
                self.assertIsNone(self.code(rec))

    def test_a_never_held_revision_is_refused_ref_revision(self) -> None:
        """Revision 147 (same-family B1): a foreign disposition with a ``content`` basis entry on a revision no
        position held is refused ``REF_REVISION``, as the delta form is."""

        rec = self.foreign("RETAIN_AS_EVIDENCE", basis=[on(self.a), NEVER_HELD])
        self.assertEqual(self.code(rec), ("REF_REVISION",))
        key = {"absorption": self.a, "key": ["ssds.policy", "scope"]}
        delta = with_id({**record("INTAKE_DISPOSITION", target=key, outcome="ARCHIVE", basis=[NEVER_HELD]),
                         "actor": self.human()})
        self.assertEqual(self.code(delta), ("REF_REVISION",), "the delta form's control")

    def test_an_offer_disposition_stays_unsupported(self) -> None:
        """R162: ``{offer}`` stays ``SCHEMA_UNSUPPORTED`` until L8l."""

        rec = with_id({**record("INTAKE_DISPOSITION", target={"offer": GHOST}, outcome="REJECT"),
                       "actor": self.human()})
        self.assertEqual(record_violations(rec), [], "schema-valid first")
        self.assertEqual(self.code(rec), ("SCHEMA_UNSUPPORTED",))

    def test_an_absorption_identity_entry_naming_no_absorption_is_refused(self) -> None:
        """R162 step 3 (Manual §8.3 step 2: every identity exists): beside the minimum, an ``{absorption}`` entry
        naming no ``ABSORPTION`` entry (no entry, an ``ADMISSION`` entry) is refused ``REF_TARGET``; one naming a real
        ``ABSORPTION`` entry that is no foreign change (``a0``) is admitted."""

        for name, other in (("no entry", GHOST), ("an ADMISSION entry", self.admission_entry())):
            with self.subTest(name):
                self.assertEqual(self.code(self.foreign("REJECT", basis=[on(self.a), on(other)])), ("REF_TARGET",))
        self.assertIsNone(self.code(self.foreign("REJECT", basis=[on(self.a), on(self.a0)])))


class EachOutcome(Foreign):
    """Item 6a (R166; same-family N3): each of Manual §18.3's nine outcomes is admitted on a foreign change, as on a
    delta (``test_phase_g_step4.AtAdmission.test_each_outcome_on_a_delta_is_admitted``)."""

    def test_each_outcome_on_a_foreign_change_is_admitted(self) -> None:
        for outcome in OUTCOMES:
            with self.subTest(outcome):
                rec = self.quarantine(["src/added.py"]) if outcome == "QUARANTINE" else self.foreign(outcome)
                self.assertIsNone(self.code(rec))


# -- item 7: views -------------------------------------------------------------------------------------------------


class Views(Foreign):
    """Item 7 (R166): ``intake_object`` for a foreign change names the target its dispositions name and lists them,
    each with its id, outcome, actor and whether it stands as the disposition step reads it (R165)."""

    def test_the_disposition_target_and_the_dispositions(self) -> None:
        obj = intake_object(self.workflow(), {"change": self.a})
        self.assertEqual((obj["disposition_target"], obj["dispositions"]), ({"absorption": self.a}, []))
        decision, (agent_absorb,) = self.as_agent([self.foreign("ABSORB")])
        self.assertIn(agent_absorb["id"], decision.admitted, decision)
        reject = self.foreign("REJECT")
        self.admitted(reject)
        self.admitted(self.foreign("REJECT", self.b))
        obj = intake_object(self.workflow(), {"change": self.a})
        self.assertEqual(obj["disposition_target"], {"absorption": self.a})
        self.assertEqual(obj["dispositions"], [
            {"id": agent_absorb["id"], "outcome": "ABSORB", "actor": agent_absorb["actor"], "stands": False},
            {"id": reject["id"], "outcome": "REJECT", "actor": self.human(), "stands": True}])

    def test_the_brief_of_the_disposition_step_shows_them(self) -> None:
        """The human-held step's brief carries the intake object (``render.py``), so it is answerable without
        reading code."""

        self.classify()
        w = self.workflow()
        text = renderer(w).brief(self.steps(self.a, w)["dispose"]).text
        self.assertIn('"disposition_target"', text)
        self.assertIn(self.a, text)


if __name__ == "__main__":
    unittest.main()
