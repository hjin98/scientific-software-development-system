"""Phase G step 4: dispositions on a quarantined delta (plan §3.4; readings GR23-GR25, GR4 amended; SD-70).

Expected values come from Manual §18.3 (the nine outcomes), §18.4 and catalogue §18.4 ("Admission admits an
INTAKE_DISPOSITION only on an intake object for which an INTAKE obligation has been derived at some position … The
rule concerns targets, never timing"; "Admission refuses an ABSORB of a delta on which an adverse disposition already
stands, so neither order lets enactment outrun a standing objection"), Manual §5.10(d) (an adverse judgment "counts
by existence … needs no independence") and §5.10(e) (the author's reassessment), and readings GR23-GR25; never from
the code under test. Step 4b's ``QUARANTINE`` (catalogue §5.5's ``ok``: "no unit of s is under a standing QUARANTINE
disposition"; §18.4: its paths, "a subject is under it while it owns any byte of those paths in the observed tree
(innermost ownership)", "A QUARANTINE follows paths, not content"; reading GR24) is ``Quarantine`` and the
``AtAdmission`` cases that name it.
"""

from __future__ import annotations

import unittest

from ssds.admission.engine import adoptable, shadow_boundary
from ssds.derivation import derive
from ssds.ledger.read import read_chain, record_violations, with_id

from ._fixtures import record
from ssds.derivation import F, T, Workflow, queries

from ._scenario import HUMAN_B, OWNER, Scenario, adjudication, agent, attested, challenge, integrate, judgment, submit
from .test_admission_requests import RequestFixture, finding
from .test_phase_f_step4c import LAYERED, LAYERED_FILES, NESTED, NESTED_FILES, RecordsOnlyAdoption
from .test_support import accept

OUTCOMES = ("REJECT", "RECONCILE", "SPLIT", "ARCHIVE", "RETAIN_AS_EVIDENCE", "MARK_GENERATED", "DISPOSABLE")


class Adoptable(unittest.TestCase):
    """GR23 and GR25 at the owner (``admission.engine.adoptable``), on a fixture with a quarantined delta."""

    def setUp(self) -> None:
        holder = RecordsOnlyAdoption()
        self.sc = holder.quarantined()
        element = holder.element(self.sc)
        self.target = {"absorption": element["absorption"], "key": ["doc", "scope"]}

    def absorb(self, **extra):
        return judgment("INTAKE_DISPOSITION", self.target, "ABSORB", **extra)

    def test_a_non_independent_objection_blocks(self) -> None:
        """GR23: an unattested human's REJECT counts by existence, as an adverse judgment does."""

        self.assertTrue(adoptable(self.sc.derive(), self.absorb()))
        self.sc.admit(judgment("INTAKE_DISPOSITION", self.target, "REJECT", actor=OWNER))  # not attested
        self.assertFalse(adoptable(self.sc.derive(), self.absorb()))

    def test_an_objection_in_the_same_request_blocks(self) -> None:
        absorb = self.absorb()
        reject = judgment("INTAKE_DISPOSITION", self.target, "REJECT", actor=OWNER)
        self.assertFalse(adoptable(self.sc.derive(), absorb, [absorb, reject]))
        self.assertTrue(adoptable(self.sc.derive(), absorb, [absorb, finding()]), "an unrelated record does not")
        other = judgment("INTAKE_DISPOSITION", {**self.target, "key": ["doc", "kind"]}, "REJECT", actor=OWNER)
        self.assertTrue(adoptable(self.sc.derive(), absorb, [absorb, other]), "an objection to another delta does not")

    def test_the_absorb_that_reassesses_the_objection(self) -> None:
        """GR25: the objection the ABSORB itself supersedes does not block it; Admission step 3 judges its authority.
        Admitted, the objection no longer stands."""

        reject = self.sc.admit(*attested(judgment("INTAKE_DISPOSITION", self.target, "REJECT", actor=OWNER)))[0]
        self.assertFalse(adoptable(self.sc.derive(), self.absorb()))
        reassessed = self.absorb(actor=OWNER, supersedes=[reject["id"]])
        self.assertTrue(adoptable(self.sc.derive(), reassessed))
        self.sc.admit(*attested(reassessed))
        self.assertFalse(self.sc.derive().j.stands_adverse(reject["id"]))

    def test_another_objection_still_blocks(self) -> None:
        first = self.sc.admit(*attested(judgment("INTAKE_DISPOSITION", self.target, "REJECT", actor=OWNER)))[0]
        self.sc.admit(judgment("INTAKE_DISPOSITION", self.target, "ARCHIVE", actor="human:SHA256:other"))
        self.assertFalse(adoptable(self.sc.derive(), self.absorb(actor=OWNER, supersedes=[first["id"]])),
                         "two objections by different actors; the ABSORB supersedes one")

    def test_an_objection_superseded_by_another_record_of_the_request_still_blocks(self) -> None:
        first = self.sc.admit(*attested(judgment("INTAKE_DISPOSITION", self.target, "REJECT", actor=OWNER)))[0]
        absorb = self.absorb()
        for name, superseder in (("another ABSORB", self.absorb(actor=OWNER, supersedes=[first["id"]])),
                                 ("an unrelated record", {**finding(), "supersedes": [first["id"]]})):
            with self.subTest(name):  # only the ABSORB's own supersession excuses an objection (GR25)
                self.assertFalse(adoptable(self.sc.derive(), absorb, [superseder, absorb]))


class AtAdmission(RequestFixture):
    """The real Admission: a foreign manifest change absorbed, its delta disposed of by a human."""

    def setUp(self) -> None:
        from ssds.admission.engine import Admission

        from ._fixtures import commit

        super().setUp()
        manifest = self.product / ".ssds" / "manifest.toml"
        manifest.write_text(manifest.read_text().replace('kind = "D3"', 'kind = "D2"', 1))
        self.observed = commit(self.product, "a foreign change to the manifest")
        self.real = Admission(self.home, "demo", self.trees, product=self.product)
        self.submit([with_id({**finding(), "actor": self.human()})])
        s = derive(read_chain(self.home.ledger_repository("demo"), "demo"), self.trees).s
        absorption, _ = s.current_delta(("guide", "kind"))
        self.target = {"absorption": absorption, "key": ["guide", "kind"]}

    def submit(self, records, adopted=()):
        from ssds.admission.request import request_message

        from ._fixtures import sshsig

        req = self.request(records, base_position=len(self.entries()) - 1, base_commit=self.observed,
                           adopted_deltas=list(adopted))
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        return self.real.admit(req, self.observed)

    def disposition(self, outcome: str, target=None, fields=None, **extra) -> dict:
        return with_id({**record("INTAKE_DISPOSITION", target=target or self.target, outcome=outcome,
                                 fields=fields or {}, **extra), "actor": self.human()})

    def test_each_outcome_on_a_delta_is_admitted(self) -> None:
        for outcome in OUTCOMES:
            with self.subTest(outcome):
                rec = self.disposition(outcome)
                decision = self.submit([rec])
                self.assertIn(rec["id"], decision.admitted, (decision.reasons, decision.refused))

    def test_a_delta_that_never_existed(self) -> None:
        """53669a5 B3 (iii): a disposition of what was never an intake object is refused."""

        ghost = {"absorption": "sha256:" + "4" * 64, "key": ["guide", "kind"]}
        rec = self.disposition("REJECT", ghost)
        self.assertEqual(dict(self.submit([rec]).refused).get(rec["id"]), ("REF_TARGET",))

    def test_paths_belong_to_quarantine_alone(self) -> None:
        for paths in ([], ["guide.md"]):
            with self.subTest(paths=paths):
                on_absorb = self.disposition("ABSORB", fields={"paths": paths})
                self.assertIn("a QUARANTINE names paths, and no other disposition does", record_violations(on_absorb))
                # PG12-Q Q12 row 4a-3: refused at the real Admission's step 1 too
                self.assertIn("SCHEMA_RECORD", dict(self.submit([on_absorb]).refused)[on_absorb["id"]])
        empty = self.disposition("QUARANTINE", fields={"paths": []})
        self.assertIn("a QUARANTINE names paths, and no other disposition does", record_violations(empty))
        self.assertIn("SCHEMA_RECORD", dict(self.submit([empty]).refused)[empty["id"]])  # PG12-Q Q12 row 4a-3
        on_reject = self.disposition("REJECT", fields={"paths": ["guide.md"]})
        self.assertIn("a QUARANTINE names paths, and no other disposition does", record_violations(on_reject))
        self.assertIn("SCHEMA_RECORD", dict(self.submit([on_reject]).refused)[on_reject["id"]])
        bare = self.disposition("QUARANTINE")
        self.assertIn("SCHEMA_RECORD", dict(self.submit([bare]).refused)[bare["id"]])

    def test_a_quarantine_names_paths_of_its_delta(self) -> None:
        """GR24: for ``(guide, kind)``, the files ``guide``'s scope terms resolve to, ``guide.md``, on either side;
        the manifest is not among them. Admitted, it takes effect on the subject that owns those bytes."""

        # PG12-Q Q12 row 4b-10: ``guide`` is already not ok through its own kind delta (aff(Q)), so only
        # ``quarantines`` discriminates the QUARANTINE's effect below
        d0 = derive(read_chain(self.home.ledger_repository("demo"), "demo"), self.trees)
        self.assertEqual((d0.quarantines("guide"), d0.ok("guide")), ((), False))
        outside = self.disposition("QUARANTINE", fields={"paths": ["guide.md", ".ssds/manifest.toml"]})
        self.assertEqual(dict(self.submit([outside]).refused).get(outside["id"]), ("REF_TARGET",))
        named = self.disposition("QUARANTINE", fields={"paths": ["guide.md"]})
        self.assertIn(named["id"], self.submit([named]).admitted)
        d = derive(read_chain(self.home.ledger_repository("demo"), "demo"), self.trees)
        self.assertEqual((d.quarantines("guide"), d.ok("guide")), ((named["id"],), False))

    def test_a_quarantine_of_the_governed_key(self) -> None:
        """GR24 for ``("governed", "ignore")``: the paths whose governed status the delta changes, here
        ``guide.md``, which a foreign manifest now ignores; another path of the tree is refused."""

        from ._fixtures import commit

        manifest = self.product / ".ssds" / "manifest.toml"
        manifest.write_text(manifest.read_text().replace("schema = 1\n", 'schema = 1\n[governed]\nignore = ["guide.md"]\n', 1))
        self.observed = commit(self.product, "a foreign ignore")
        self.submit([with_id({**finding(note="ignore"), "actor": self.human()})])
        s = derive(read_chain(self.home.ledger_repository("demo"), "demo"), self.trees).s
        target = {"absorption": s.current_delta(("governed", "ignore"))[0], "key": ["governed", "ignore"]}
        other = self.disposition("QUARANTINE", target, {"paths": [".ssds/manifest.toml"]})  # governed either side
        self.assertEqual(dict(self.submit([other]).refused).get(other["id"]), ("REF_TARGET",))
        named = self.disposition("QUARANTINE", target, {"paths": ["guide.md"]})
        self.assertIn(named["id"], self.submit([named]).admitted)

    def test_an_earlier_runs_delta_can_be_disposed_of(self) -> None:
        """"The rule concerns targets, never timing" (catalogue §18.4): a delta no longer current is still an intake
        object."""

        from ._fixtures import commit

        manifest = self.product / ".ssds" / "manifest.toml"
        manifest.write_text(manifest.read_text().replace('kind = "D2"', 'kind = "D1"', 1))
        self.observed = commit(self.product, "the same key changed again")
        self.submit([with_id({**finding(note="again"), "actor": self.human()})])
        s = derive(read_chain(self.home.ledger_repository("demo"), "demo"), self.trees).s
        self.assertNotEqual(s.current_delta(("guide", "kind"))[0], self.target["absorption"], "a later run")
        rec = self.disposition("REJECT")  # the first run's delta
        self.assertIn(rec["id"], self.submit([rec]).admitted)

    def test_the_authors_attested_reassessment_passes_step_three(self) -> None:
        """GR25 at the real owner: the objection's own author, attested, may supersede it with an ABSORB; step 3
        (``_supersession_authorized``) refuses nothing, and the ABSORB reaches the adoption check. The request then
        fails closed on this fixture's key, a kind change, which needs the old owner's release (reading F16, Q-F6
        (ii); ``derivation/structural.py``): that is not what this test judges."""

        reject = self.disposition("REJECT")
        self.assertIn(reject["id"], self.submit(attested(reject)).admitted)
        absorb = self.disposition("ABSORB", supersedes=[reject["id"]])
        element = {**self.target, "value": "D2"}
        decision = self.submit(attested(absorb), adopted=[element])
        self.assertEqual(dict(decision.refused).get(absorb["id"]), None, decision.refused)
        self.assertEqual(tuple(decision.reasons), ("SCHEMA_UNSUPPORTED",), "the kind change, not REF_ADOPTION")

    def test_a_reassessment_by_another_actor_or_unattested_is_refused(self) -> None:
        """GR25 cannot be abused: Admission step 3 admits a supersession only by the author or the owner, and
        independent (``_supersession_authorized``)."""

        reject = self.disposition("REJECT")
        self.assertIn(reject["id"], self.submit([reject]).admitted)
        absorb = with_id({**record("INTAKE_DISPOSITION", target=self.target, outcome="ABSORB",
                                   supersedes=[reject["id"]]), "actor": self.human()})
        decision = self.submit([absorb])
        self.assertNotIn(absorb["id"], decision.admitted, "the author, unattested")
        self.assertIn("AUTH_SUPERSEDES", dict(decision.refused).get(absorb["id"], ()))
        request, (bound,) = self.bound([record("INTAKE_DISPOSITION", target=self.target, outcome="ABSORB",
                                               supersedes=[reject["id"]])], base_commit=self.observed)
        decision = self.real.admit(request, self.observed)  # a reviewer agent, not the objection's author
        self.assertNotIn(bound["id"], decision.admitted)
        self.assertIn("AUTH_SUPERSEDES", dict(decision.refused).get(bound["id"], ()),
                      (decision.reasons, decision.refused))


class Quarantine(unittest.TestCase):
    """Step 4b at the real derivation owner: a foreign manifest widens ``doc``'s scope over ``src/a.py``, which
    ``code`` owns. ``doc`` is in ``aff(Q)``; ``code`` is not, so only the disposition can take its ``ok``."""

    KEY = ("doc", "scope")

    def setUp(self) -> None:
        self.sc = Scenario(LAYERED, dict(LAYERED_FILES))
        self.sc.admit(*attested(accept(self.sc, "code")))
        self.sc.manifest = LAYERED.replace('scope = [{ path = "doc.md" }]',
                                           'scope = [{ path = "doc.md" }, { path = "src/a.py" }]')
        self.sc.absorb({})
        d = self.sc.derive()
        self.assertEqual((d.s.s0.affected_subjects, d.valid("code")), (frozenset({"doc"}), T), "the fixture")
        self.absorption = d.s.current_delta(self.KEY)[0]
        self.target = {"absorption": self.absorption, "key": list(self.KEY)}

    def quarantine(self, paths=("src/a.py",), actor=OWNER) -> dict:
        return self.sc.admit(judgment("INTAKE_DISPOSITION", self.target, "QUARANTINE", actor=actor,
                                      fields={"paths": list(paths)}))[0]

    def test_the_paths_of_a_delta(self) -> None:
        """GR24's hand-derived sets: a scope key, the files ``doc`` resolves to on either side; the governed key,
        the paths whose governed status differs; no delta, none."""

        s = self.sc.derive().s
        self.assertEqual(s.delta_paths(self.absorption, self.KEY), {"doc.md", "src/a.py"})
        self.assertEqual(s.delta_paths(self.absorption, ("doc", "kind")), frozenset(), "not a delta of that key")
        self.assertEqual(s.delta_paths("sha256:" + "4" * 64, self.KEY), frozenset())

    def test_the_governed_key_either_way_at_its_position(self) -> None:
        """For ``("governed", "ignore")``, "the paths whose governed status the delta changes": a path newly
        ignored and a path no longer ignored alike, among the files of ``T_p``, whatever is later removed."""

        key = ("governed", "ignore")
        for before, after in (("[]", '["src/"]'), ('["src/"]', "[]")):
            with self.subTest(before=before, after=after):
                sc = Scenario(f"[governed]\nignore = {before}\n" + LAYERED, dict(LAYERED_FILES))
                sc.manifest = f"[governed]\nignore = {after}\n" + LAYERED
                sc.absorb({})
                s = sc.derive().s
                absorption = s.current_delta(key)[0]
                self.assertEqual(s.delta_paths(absorption, key), {"src/a.py"})
                later = dict(sc.files)
                del later["src/a.py"]
                sc.files = later
                sc.absorb({"theory.md": "# Theory 2\n"})
                self.assertEqual(sc.derive().s.delta_paths(absorption, key), {"src/a.py"}, "read at T_p")

    def test_both_sides_of_a_narrowing_delta(self) -> None:
        """"Before and after the delta" (catalogue §18.4): a file a narrowed scope drops is still quarantinable."""

        wide = LAYERED.replace('scope = [{ path = "doc.md" }]', 'scope = [{ path = "doc.md" }, { path = "more.md" }]')
        sc = Scenario(wide, {**LAYERED_FILES, "more.md": "m\n"})
        sc.manifest = LAYERED
        sc.absorb({})
        s = sc.derive().s
        absorption = s.current_delta(self.KEY)[0]
        self.assertEqual(s.delta_paths(absorption, self.KEY), {"doc.md", "more.md"})
        theory = LAYERED.replace('scope = [{ path = "doc.md" }]', 'scope = [{ path = "doc.md" }, { path = "theory.md" }]')
        transformation, candidate, _ = submit(sc, {}, agent("w"), "task", manifest=theory)
        integrate(sc, transformation, candidate)  # admitted structure moves on: Σ_n differs from Σ_p
        s = sc.derive().s
        self.assertNotEqual(s.h.sigma(s.n).get(self.KEY), s.h.sigma(1).get(self.KEY), "the fixture")
        self.assertEqual(s.delta_paths(absorption, self.KEY), {"doc.md", "more.md"}, "read under Σ_p")

    def test_the_set_is_read_at_the_deltas_position(self) -> None:
        """Both sides read ``T_p`` and ``Σ_p`` of the delta's own position ``p``: a later absorption that removes a
        file and gives the key another value leaves the earlier delta's set as it was."""

        later = dict(self.sc.files)
        del later["src/a.py"]
        self.sc.files = later
        self.sc.manifest = LAYERED.replace('scope = [{ path = "doc.md" }]',
                                           'scope = [{ path = "doc.md" }, { path = "theory.md" }]')
        self.sc.absorb({"src/b.py": "b = 1\n"})
        s = self.sc.derive().s
        self.assertNotEqual(s.current_delta(self.KEY)[0], self.absorption, "a later delta of the key")
        self.assertEqual(s.delta_paths(self.absorption, self.KEY), {"doc.md", "src/a.py"})

    def test_a_subject_under_a_standing_quarantine_is_not_ok(self) -> None:
        """An unattested human's ``QUARANTINE``: an adverse disposition needs no independence (§5.10(d), GR23)."""

        q = self.quarantine()
        w = self.sc.derive()
        self.assertEqual((w.quarantines("code"), w.ok("code"), w.valid("code")), ((q["id"],), False, F))
        self.assertEqual((w.quarantines("doc"), w.quarantines("theory"), w.ok("theory")), ((), (), True),
                         "doc owns no byte of src/a.py; theory is unrelated")
        work = Workflow(w)
        self.assertEqual(queries.status(work, "code"), "quarantined")
        self.assertIn(f"under QUARANTINE disposition {q['id']}", queries.blocked(work, "code")["reasons"])
        self.assertEqual(queries.explain(work, "code")["under_quarantine"], [q["id"]])

    def test_it_follows_paths_not_content(self) -> None:
        moved = dict(self.sc.files)
        del moved["src/a.py"]
        self.quarantine()
        self.sc.files = moved
        self.sc.absorb({"src/b.py": "a = 1\n"})  # the same bytes, now at a path the disposition does not name
        w = self.sc.derive()
        self.assertEqual((w.quarantines("code"), w.ok("code")), ((), True))

    def test_it_ends_only_by_a_standing_supersession_or_an_upheld_challenge(self) -> None:
        q = self.quarantine()
        self.sc.admit(judgment("INTAKE_DISPOSITION", self.target, "ARCHIVE", actor=OWNER, supersedes=[q["id"]]))
        self.assertEqual(self.sc.derive().quarantines("code"), (q["id"],), "an unattested reassessment does not stand")
        self.sc.admit(*attested(judgment("INTAKE_DISPOSITION", self.target, "RETAIN_AS_EVIDENCE", actor=OWNER,
                                         supersedes=[q["id"]])))
        self.assertEqual((self.sc.derive().quarantines("code"), self.sc.derive().ok("code")), ((), True))
        second = self.quarantine(actor="human:SHA256:other")
        c = self.sc.admit(challenge({"record": second["id"]}, actor=HUMAN_B))[0]
        self.assertEqual(self.sc.derive().quarantines("code"), (second["id"],), "an open challenge does not end it")
        self.sc.admit(adjudication(c["id"], "UPHELD"))
        self.assertEqual(self.sc.derive().quarantines("code"), ())

    def test_the_acceptance_waits_and_its_brief_says_why(self) -> None:
        """An unaccepted subject under it: its ``ACCEPT`` waits on ``ok`` (as for quarantined structure) and the
        brief's incompleteness notices name the disposition."""

        from .test_briefs import renderer

        sc = Scenario(LAYERED, dict(LAYERED_FILES))
        sc.manifest = self.sc.manifest
        sc.absorb({})
        target = {"absorption": sc.derive().s.current_delta(self.KEY)[0], "key": list(self.KEY)}
        q = sc.admit(judgment("INTAKE_DISPOSITION", target, "QUARANTINE", actor=OWNER,
                              fields={"paths": ["src/a.py"]}))[0]
        flow = Workflow(sc.derive())
        (o,) = [o for o in flow.obligations if o.kind == "ACCEPT" and o.target["subject"] == "code"]
        self.assertIn("code is ill-formed, carries quarantined structure or is under a QUARANTINE disposition",
                      flow.readiness(o).waiting_on)
        self.assertIn(f"code is under QUARANTINE disposition {q['id']}", renderer(flow).brief(o).text)

    def test_a_unit_of_the_subject_is_under_it(self) -> None:
        """"No unit of s" (catalogue §5.5): a composite subject is under a disposition whose paths a part of it, or
        its residual, owns bytes of."""

        theory = '\n    [[unit]]\n    id = "t"\n    kind = "D1"\n    scope = [{ path = "theory.md" }]\n'
        for path, owner in (("pkg/sub/u.py", "u"), ("pkg/a.py", "s1.~")):
            with self.subTest(owner=owner):
                sc = Scenario(NESTED + theory, dict(NESTED_FILES))
                sc.manifest = NESTED + theory.replace('{ path = "theory.md" }', f'{{ path = "theory.md" }}, {{ path = "{path}" }}')
                sc.absorb({})
                s = sc.derive().s
                absorption = s.current_delta(("t", "scope"))[0]
                self.assertEqual(s.view.ownership[path][0].owner, owner, "the fixture")
                q = sc.admit(judgment("INTAKE_DISPOSITION", {"absorption": absorption, "key": ["t", "scope"]},
                                      "QUARANTINE", actor=OWNER, fields={"paths": [path]}))[0]
                d = sc.derive()
                self.assertEqual((d.quarantines("s1"), d.quarantines("t")), ((q["id"],), ()))


class Contrary(unittest.TestCase):
    """Step 4c: an adverse disposition after an enacted ``ABSORB`` (Manual §5.10(g), §18.4; catalogue §10.2, §10.3)
    and the owner of a delta (reading GR26, SD-117). The policy names ``doc``'s domain owner and, as the edge case
    Q-G13 recorded, a ``[domains.""]`` owner that must not answer for a delta."""

    ROOT = "human:SHA256:root"
    POLICY = f'schema = 1\n[domains.D3]\nowner = "{OWNER}"\n[domains.""]\nowner = "{ROOT}"\nadjudicators = ["{ROOT}"]\n'

    def enacted(self, manifest: str, after: str, key: tuple[str, str], value) -> tuple[Scenario, dict, dict]:
        """``after`` absorbed foreign, then an attested human's ``ABSORB`` of the delta enacted with its element."""

        from ._fixtures import admission_body

        sc = Scenario(manifest, {**LAYERED_FILES, "more.md": "m\n"}, policy=self.POLICY)
        sc.manifest = after
        sc.absorb({})
        target = {"absorption": sc.derive().s.current_delta(key)[0], "key": list(key)}
        absorb = judgment("INTAKE_DISPOSITION", target, "ABSORB")
        element = {**target, "value": value}
        sc.entries.append(admission_body(sc.position, sc.head, sc.head, records=attested(absorb), deltas=[element]))
        d = sc.derive()
        self.assertEqual((d.s.s0.quarantine, d.passing(absorb["id"]), d.current(absorb["id"])),
                         (frozenset(), True, T), "the fixture: adopted, its support current")
        return sc, target, absorb

    def scope_delta(self):
        wide = LAYERED.replace('scope = [{ path = "doc.md" }]', 'scope = [{ path = "doc.md" }, { path = "more.md" }]')
        return self.enacted(LAYERED, wide, ("doc", "scope"), [{"path": "doc.md"}, {"path": "more.md"}])

    def test_53669a5_b3_i_an_independent_quarantine_vetoes_the_enacted_absorb(self) -> None:
        sc, target, absorb = self.scope_delta()
        q = sc.admit(*attested(judgment("INTAKE_DISPOSITION", target, "QUARANTINE", actor=HUMAN_B,
                                        fields={"paths": ["more.md"]})))[0]
        d = sc.derive()
        self.assertTrue(d.j.vetoed(absorb["id"]))
        self.assertEqual(d.current(absorb["id"]), F, "its support vetoed; the enactment stays (Σ unchanged)")
        self.assertEqual(d.s.h.sigma(d.s.n)[("doc", "scope")], sc.derive().s.h.sigma(d.s.n - 1)[("doc", "scope")])
        flow = Workflow(d)
        (o,) = flow.of_kind("ADJUDICATE_DISAGREEMENT")
        self.assertEqual((o.target, o.params), ({"record": q["id"]}, {"vetoes": absorb["id"]}))
        self.assertEqual(d.j.owner(q), OWNER, "doc's domain owner (GR26), not the [domains.\"\"] owner")
        self.assertIn("2:owner-supersession", flow.eligible_judges(o))

    def test_upheld_the_owners_adverse_disposition_supersedes_the_absorb(self) -> None:
        """Catalogue §10.3: "the owner's adverse record superseding the vetoed passing judgment" ends the
        disagreement. Admission step 3's record codes (``authorize._record_codes``, which ``authorize`` applies to
        each record of a request) pass the owner's and refuse the ``[domains.""]`` owner's ``AUTH_SUPERSEDES``."""

        from ssds.admission.authorize import _record_codes

        for actor, codes in ((OWNER, set()), (self.ROOT, {"AUTH_SUPERSEDES"})):
            with self.subTest(actor=actor):
                sc, target, absorb = self.scope_delta()
                sc.admit(*attested(judgment("INTAKE_DISPOSITION", target, "QUARANTINE", actor=HUMAN_B,
                                            fields={"paths": ["more.md"]})))
                rec = judgment("INTAKE_DISPOSITION", target, "REJECT", actor=actor, supersedes=[absorb["id"]])
                sc.admit(*attested(rec))  # the trial state holds the request's records, as Admission's does
                trial = sc.derive()
                self.assertEqual(_record_codes(rec, None, trial, None, None), codes)
                if not codes:
                    self.assertEqual(Workflow(trial).of_kind("ADJUDICATE_DISAGREEMENT"), [], "it ends")

    def test_a_delta_with_no_unit_has_no_owner(self) -> None:
        """A new unit's delta, before adoption, and the governed key's, after it: no owner and no adjudicator,
        though the policy has a ``[domains.""]`` table."""

        new = LAYERED + '    [[unit]]\n    id = "extra"\n    kind = "D3"\n    scope = [{ path = "more.md" }]\n'
        sc = Scenario(LAYERED, {**LAYERED_FILES, "more.md": "m\n"}, policy=self.POLICY)
        sc.manifest = new
        sc.absorb({})
        target = {"absorption": sc.derive().s.current_delta(("extra", "scope"))[0], "key": ["extra", "scope"]}
        self.assertIsNone(sc.derive().j.owner(judgment("INTAKE_DISPOSITION", target, "REJECT", actor=HUMAN_B)))
        sc, target, absorb = self.enacted('[governed]\nignore = []\n' + LAYERED,
                                          '[governed]\nignore = ["more.md"]\n' + LAYERED,
                                          ("governed", "ignore"), ["more.md"])
        q = sc.admit(*attested(judgment("INTAKE_DISPOSITION", target, "QUARANTINE", actor=HUMAN_B,
                                        fields={"paths": ["more.md"]})))[0]
        d = sc.derive()
        flow = Workflow(d)
        (o,) = flow.of_kind("ADJUDICATE_DISAGREEMENT")
        self.assertIsNone(d.j.owner(q))
        self.assertEqual(flow.eligible_judges(o), ("1:reassessment",), "the objection's author only")

    def test_a_unit_whose_kind_has_no_domain_has_no_owner(self) -> None:
        """A delta of an admitted unit whose kind maps to no domain: no owner either, and the ``[domains.""]``
        owner's supersession of the ``ABSORB`` is refused at step 3."""

        from ssds.admission.authorize import _record_codes

        for kind in ("GENERATED", "EVIDENCE_RECORD"):
            with self.subTest(kind=kind):
                base = LAYERED.replace('id = "doc"\n    kind = "D3"', f'id = "doc"\n    kind = "{kind}"')
                wide = base.replace('scope = [{ path = "doc.md" }]', 'scope = [{ path = "doc.md" }, { path = "more.md" }]')
                sc, target, absorb = self.enacted(base, wide, ("doc", "scope"), [{"path": "doc.md"}, {"path": "more.md"}])
                q = sc.admit(*attested(judgment("INTAKE_DISPOSITION", target, "QUARANTINE", actor=HUMAN_B,
                                                fields={"paths": ["more.md"]})))[0]
                flow = Workflow(sc.derive())
                (o,) = flow.of_kind("ADJUDICATE_DISAGREEMENT")
                self.assertEqual((flow.d.j.owner(q), flow.eligible_judges(o)), (None, ("1:reassessment",)))
                rec = judgment("INTAKE_DISPOSITION", target, "REJECT", actor=self.ROOT, supersedes=[absorb["id"]])
                sc.admit(*attested(rec))
                self.assertEqual(_record_codes(rec, None, sc.derive(), None, None), {"AUTH_SUPERSEDES"})


class TheBoundary(unittest.TestCase):
    """GR13: the real shadow ledger still refuses every disposition but SD-69's adoption."""

    def test_every_other_outcome_is_refused_there(self) -> None:
        delta = {"absorption": "sha256:" + "4" * 64, "key": ["ssds.manifest", "kind"]}
        for outcome in OUTCOMES + ("QUARANTINE",):
            with self.subTest(outcome):
                fields = {"paths": [".ssds/manifest.toml"]} if outcome == "QUARANTINE" else {}
                rec = record("INTAKE_DISPOSITION", target=delta, outcome=outcome, fields=fields)
                request = {"binding": None, "claims": [], "base_position": 0, "base_commit": "0" * 40,
                           "candidates": [], "adopted_deltas": [], "records": [rec], "objects": {}}
                self.assertIn("beyond SD-69", shadow_boundary(request))


if __name__ == "__main__":
    unittest.main()
