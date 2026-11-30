"""SD-287 (Q37 option A): the shared independence check on ``ssds-rules/4``.

Manual §5.10 (f): an author of the judged content is never independent; a ``NON_AUTHORSHIP_ATTESTATION`` admits a
human only where authorship is unknown. Repaired on ``/4`` only; ``/1``-``/3`` stay frozen (SD-229, SD-267) with the
attested-author reach, disclosed at L10, and each matrix cell asserts that contrast unchanged on ``/3``.

The matrix drives the real derivation owner (``Judgments``: ``nonind``, the admission-time classification every
reader shares) over ledger histories built by the ``_scenario`` harness, whose genesis names the system ruleset. The
distinct real paths (signed fixtures through the real Admission and Dispatcher) are in ``RealPaths``.
Expected values come from Manual §5.10 (f) and SD-287, never from production output.
"""
from __future__ import annotations

import unittest

from ssds.derivation.judgment import UNKNOWN
from ssds.ledger.read import with_id

from ._scenario import challenge, content, integrate, judgment
from .test_judgment import History, actor, key, policy

AUTHOR, OTHER = actor("H"), actor("O")


def attestation(rec: dict) -> dict:
    return judgment("NON_AUTHORSHIP_ATTESTATION", {"record": rec["id"]}, "NOT_AUTHOR", actor=rec["actor"])


def ledger(system: str) -> History:
    """`H` and `O` qualified humans, `O` the owner and adjudicator: `H` never takes the SD-48 owner exception."""
    h = History(policy=policy("O", "O", ("H", "O")))
    genesis = h.sc.entries[0]["lifecycle"]
    h.sc.entries[0]["lifecycle"] = with_id({k: v for k, v in {
        **genesis, "ruleset": {**genesis["ruleset"], "system": system}}.items() if k != "id"})
    return h


def _subject(kind):
    def build(h, judge):
        h.enact("a", "k", {"u": 1}, "H")
        t = h.sc.triple("u")
        return judgment(kind, t, "PASS", actor=judge, basis=[content("u", t["rev"])])
    return build


def _work(kind):
    def build(h, judge):
        sc = h.sc
        h.enact("a", "k", {"u": 1}, "H")
        x = h.candidate({"u": 2}, "H", "k", ["u"])
        integrate(sc, x, sc.entries[-1]["records"][0]["target"]["candidate"])
        if kind == "REVIEW":
            return judgment("REVIEW", {"transformation": x}, "PASS", actor=judge, frame={"transformation": x})
        return judgment("CONFORMANCE", {"transformation": x, "item": {"unit": "plan", "rev": sc.rev("plan")}},
                        "CONFORMANT", actor=judge, frame={"transformation": x})
    return build


def _plan_acceptance(h, judge):
    h.enact("plan-author", "planning", {"plan": 1}, "H")
    item = {"unit": "plan", "rev": h.sc.rev("plan")}
    return judgment("PLAN_ACCEPTANCE", {"units": ["plan"]}, "ACCEPTED", actor=judge,
                    fields={"objective": item, "items": [item]})


def _equivalence(h, judge):
    h.enact("a", "k", {"u": 1}, "H")
    first = h.sc.rev("u")
    h.enact("a", "k", {"u": 2}, "H")
    return judgment("EQUIVALENCE", {"unit": "u", "from": first, "to": h.sc.rev("u"), "class": "EDITORIAL"},
                    "EQUIVALENT", actor=judge)


def _completeness(h, judge):
    h.enact("a", "k", {"u": 1}, "H")
    view = h.sc.view()
    return judgment("COMPLETENESS", {"scope": ["u"], "classes": ["EXEC"], "membership": view.membership_digest(("u",))},
                    "COMPLETE", actor=judge, basis=[content("u", view.rev("u"))])


def _failing(h):
    sc = h.sc
    h.enact("a", "k", {"u": 1}, "H")
    realization = judgment("REALIZATION", {"spec": {"unit": "z", "rev": sc.rev("z")},
                                           "claim": [{"unit": "u", "rev": sc.rev("u")}]}, "COMPLETE",
                           actor="machinery:dispatcher@ed25519:test", actor_class="MACHINERY", fields={"execution": {}})
    fields = {"mode": "ORDINARY", "reading": {"unit": "z", "rev": sc.rev("z")}}
    target = {"realization": realization["id"], "obligation": "e"}
    fail = judgment("EVIDENCE_ASSESSMENT", target, "FAIL", actor=actor("N"), actor_class="AGENT", fields=fields)
    sc.admit(realization, fail)
    return target, fields, fail


def _reassessment(h, judge):
    target, fields, fail = _failing(h)
    return judgment("EVIDENCE_ASSESSMENT", target, "PASS", actor=judge, fields=fields, supersedes=[fail["id"]])


def _immateriality(h, judge):
    _, _, fail = _failing(h)
    return judgment("IMMATERIALITY", {"records": [fail["id"]]}, "IMMATERIAL", actor=judge)


def _adjudication(h, judge):
    h.enact("a", "k", {"u": 1}, "H")
    t = h.sc.triple("u")
    root = judgment("REVIEW", t, "PASS", actor=actor("P"), actor_class="AGENT", basis=[content("u", t["rev"])])
    objection = challenge({"record": root["id"]}, actor=actor("N"))
    h.sc.admit(root, objection)
    return judgment("ADJUDICATION", {"record": objection["id"]}, "UPHELD", actor=judge)


#: The independence-requiring kinds of Manual §5.10 (f) whose judged content `H` authors here.
AUTHORED = {
    "REVIEW (subject)": _subject("REVIEW"), "ACCEPTANCE": _subject("ACCEPTANCE"), "REVIEW (work)": _work("REVIEW"),
    "CONFORMANCE": _work("CONFORMANCE"), "PLAN_ACCEPTANCE": _plan_acceptance, "EQUIVALENCE": _equivalence,
    "COMPLETENESS": _completeness, "failing-assessment disposition": _reassessment,
    "IMMATERIALITY": _immateriality, "ADJUDICATION": _adjudication,
}


class SharedCheck(unittest.TestCase):
    def classify(self, system, build, judge, attest):
        h = ledger(system)
        rec = build(h, judge)
        h.sc.admit(rec, *([attestation(rec)] if attest else []))
        d = h.derive()
        self.assertEqual(d.s.h.ruleset(d.s.position_of(rec["id"]))["system"], system)
        self.assertTrue(d.j.requirement(rec))
        return d, rec

    def test_attested_recorded_author_never_independent_on_four_only(self):
        for name, build in AUTHORED.items():
            for system, repaired in (("ssds-rules/4", True), ("ssds-rules/3", False)):
                with self.subTest(kind=name, system=system):
                    d, rec = self.classify(system, build, AUTHOR, attest=True)
                    authors = d.j.judged_authors(rec["id"], d.s.position_of(rec["id"]))
                    self.assertIn(AUTHOR, authors, "H is a recorded author of the judged content")
                    self.assertEqual(d.j.nonind(rec["id"]), repaired)
                    self.assertEqual(d.j._independent(rec, authors), None if repaired else True)

    def test_non_author_positive_and_unattested_author_on_both(self):
        for name, build in AUTHORED.items():
            for system in ("ssds-rules/4", "ssds-rules/3"):
                with self.subTest(kind=name, system=system, judge="O"):
                    d, rec = self.classify(system, build, OTHER, attest=False)
                    self.assertNotIn(OTHER, d.j.judged_authors(rec["id"], d.s.position_of(rec["id"])))
                    self.assertFalse(d.j.nonind(rec["id"]), "a non-author of recorded content is independent")
                with self.subTest(kind=name, system=system, judge="H unattested"):
                    d, rec = self.classify(system, build, AUTHOR, attest=False)
                    self.assertTrue(d.j.nonind(rec["id"]))

    def test_unknown_authorship_still_admits_an_attested_human(self):
        """The attestation's own reach (§5.10 (f)): content no admitted record produced has UNKNOWN authors."""
        for system in ("ssds-rules/4", "ssds-rules/3"):
            for attest in (True, False):
                with self.subTest(system=system, attest=attest):
                    h = ledger(system)
                    h.sc.absorb({"u.md": "u pushed\n"})
                    t = h.sc.triple("u")
                    rec = judgment("REVIEW", t, "PASS", actor=AUTHOR, basis=[content("u", t["rev"])])
                    h.sc.admit(rec, *([attestation(rec)] if attest else []))
                    d = h.derive()
                    self.assertEqual(d.j.judged_authors(rec["id"]), frozenset({UNKNOWN}))
                    self.assertEqual(d.j.nonind(rec["id"]), not attest)

    def test_unknown_and_recorded_authors_together_never_admit_the_author(self):
        h = ledger("ssds-rules/4")
        rec = _subject("REVIEW")(h, AUTHOR)
        h.sc.admit(rec, attestation(rec))
        d = h.derive()
        self.assertIsNone(d.j._independent(rec, frozenset({AUTHOR, UNKNOWN})))
        self.assertTrue(d.j._independent(rec, frozenset({UNKNOWN})))
        self.assertTrue(d.j._independent(rec, frozenset({OTHER})))
        self.assertTrue(d.j.independent_of_collected(rec["id"], frozenset({OTHER})))
        self.assertFalse(d.j.independent_of_collected(rec["id"], frozenset({AUTHOR})))

    def test_owner_exception_is_unchanged_for_a_failing_disposition(self):
        """SD-48: an author who is the claim's owner, with no qualified human outside its authors, still disposes
        of a failing assessment, recorded as common-mode, on both systems."""
        for system in ("ssds-rules/4", "ssds-rules/3"):
            with self.subTest(system=system):
                h = History(policy=policy("H", "H", ("H",)))
                genesis = h.sc.entries[0]["lifecycle"]
                h.sc.entries[0]["lifecycle"] = with_id({k: v for k, v in {
                    **genesis, "ruleset": {**genesis["ruleset"], "system": system}}.items() if k != "id"})
                rec = _immateriality(h, AUTHOR)
                h.sc.admit(rec, attestation(rec))
                d = h.derive()
                self.assertFalse(d.j.nonind(rec["id"]))
                self.assertEqual(d.j.common_mode(rec["id"]), system == "ssds-rules/4")


class AdmissionOwners(unittest.TestCase):
    """Admission's own independence checks read the one classification (Manual §5.10 (f): "Admission refuses an
    ADJUDICATION that is not independent ..."; C6, SD-154 for PLAN_ACCEPTANCE), and the offer review's (§18.1)."""

    def derived(self, system, build, judge=AUTHOR):
        h = ledger(system)
        rec = build(h, judge)
        h.sc.admit(rec, attestation(rec))
        return h.derive(), rec

    def test_adjudication_eligibility(self):
        from ssds.admission.authorize import _adjudication_eligible

        for system, eligible in (("ssds-rules/4", False), ("ssds-rules/3", True)):
            with self.subTest(system=system):
                d, rec = self.derived(system, _adjudication)
                self.assertEqual(_adjudication_eligible(rec, d), eligible)
                d, rec = self.derived(system, _adjudication, OTHER)
                self.assertTrue(_adjudication_eligible(rec, d), "a non-author adjudicates")

    def test_plan_acceptance_check(self):
        from ssds.admission.authorize import _record_codes

        for system, refused in (("ssds-rules/4", True), ("ssds-rules/3", False)):
            with self.subTest(system=system):
                d, rec = self.derived(system, _plan_acceptance)
                self.assertEqual("AUTH_ACTOR" in _record_codes(rec, None, d, d, None), refused)
                d, rec = self.derived(system, _plan_acceptance, OTHER)
                self.assertNotIn("AUTH_ACTOR", _record_codes(rec, None, d, d, None))

    def test_offer_review_acceptance(self):
        """``offer_review_accepts``' independence leg over the collected authors (its check is the input it reads;
        the collection owner that computes it is not replaced)."""
        from types import SimpleNamespace
        from ssds.derivation.offers import offer_review_accepts

        for system, accepted in (("ssds-rules/4", False), ("ssds-rules/3", True)):
            with self.subTest(system=system):
                d, rec = self.derived(system, _work("REVIEW"))
                for authors, expected in (({"u.md": {AUTHOR}}, accepted), ({"u.md": {OTHER}}, True)):
                    check = SimpleNamespace(unreadable=False, review_required=frozenset(),
                                            shared=SimpleNamespace(own_authors=authors, own_lineage={}))
                    self.assertEqual(offer_review_accepts(d, check, rec["id"]), expected, (system, authors))


class StaticReach(unittest.TestCase):
    def test_intake_disposition_authorship_is_unknown_by_the_authorship_owner(self):
        """INTAKE_DISPOSITION judges no unit content (`judged_authors` falls back to UNKNOWN), so its attested
        human is independent on every system and the attested-author negative cannot arise through classification;
        its offer-review reach is RealPaths'. Recorded as a static reach, not an executed negative."""
        from ssds.derivation.judgment import REQUIREMENT

        self.assertIn("INTAKE_DISPOSITION", REQUIREMENT)


if __name__ == "__main__":
    unittest.main()


from . import test_gate_source_review_repairs as review_repairs  # noqa: E402
from . import test_gate_lift_l9d_judgments as l9d  # noqa: E402
from ._fixtures import record  # noqa: E402
from .test_gate_source_schema2 import at_schema  # noqa: E402


def only(cls, *names):
    """Run only ``names`` of a real fixture's subclass; its inherited cells run in their own modules."""
    for name in dir(cls):
        if name.startswith("test_") and name not in names:
            setattr(cls, name, None)
    return cls


class FourAuthorAdjudication(review_repairs.SubjectAuthor):
    """Real signed /4 path: the clearance fixture's AUTHOR task lineage holds the human (a recorded author of
    ``s1``); the human's attested ``ADJUDICATION`` of a challenge to a review of ``s1`` is refused alone."""

    def test_q37_four_adjudication_by_attested_author_refused_alone(self):
        review = at_schema(record('REVIEW', target=self.target(), outcome='NO_PASS', actor=self.human(),
                    frame={'transformation': self.x}, basis=[{'mode': 'content',
                    'target': {'unit': 's1', 'rev': self.target()['rev']}, 'class': 'EXACT'}]))
        self.assertIn(review['id'], self.send_human([review]).admitted)
        objection = at_schema(record('CHALLENGE', target={'record': review['id']}, actor=self.human(),
                       fields={'blocking': True, 'serious': False, 'inquiry': 'CONFIRMATORY'}))
        self.assertIn(objection['id'], self.send_human([objection]).admitted)
        upheld = at_schema(record('ADJUDICATION', target={'record': objection['id']}, outcome='UPHELD',
                                  actor=self.human()))
        attested = at_schema(record('NON_AUTHORSHIP_ATTESTATION', target={'record': upheld['id']},
                                    outcome='NOT_AUTHOR', actor=self.human()))
        decision = self.send_human([upheld, attested])
        self.assertNotIn(upheld['id'], decision.admitted)
        self.assertIn((upheld['id'], ('AUTH_ACTOR',)), decision.refused)
        w = self.frame_workflow()
        self.assertIn(self.human(), w.d.j.root_authors(objection['id']))
        self.assertNotIn(upheld['id'], w.s.records)


only(FourAuthorAdjudication, "test_q37_four_adjudication_by_attested_author_refused_alone")


class ThreeAuthorAdjudication(l9d.ResolverTransformationForm):
    """The /3 contrast on a real signed path (L8n's human carrier, ``X`` authored by ``H``): ``H``'s attested
    upholding keeps the frozen attested-author reach, admitted, as before SD-287."""

    def test_q37_three_attested_author_adjudication_unchanged(self):
        from ssds.ledger.read import with_id

        adverse, passing = self.objection()
        objection = self.admitted("O", record("CHALLENGE", target={"record": adverse["id"]}, fields=l9d.CHALLENGE))
        upheld = with_id({**record("ADJUDICATION", target={"record": objection["id"]}, outcome="UPHELD"),
                          "actor": self.human()})
        attested = with_id({**record("NON_AUTHORSHIP_ATTESTATION", target={"record": upheld["id"]},
                                     outcome="NOT_AUTHOR"), "actor": self.human()})
        req = self.request([upheld, attested], base_position=len(self.entries()) - 1)
        from ssds.admission.request import request_message
        from ._fixtures import sshsig
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        decision = self.put(req)
        self.assertIn(upheld["id"], decision.admitted, decision)
        j = self.wf().d.j
        self.assertEqual(self.state().h.ruleset(self.state().n)["system"], "ssds-rules/3")
        self.assertIn(self.human(), j.root_authors(upheld["id"]))
        self.assertFalse(j.nonind(upheld["id"]), "/3 frozen: disclosed at L10")
        self.assertFalse(j.stands_adverse(adverse["id"]))


only(ThreeAuthorAdjudication, "test_q37_three_attested_author_adjudication_unchanged")
