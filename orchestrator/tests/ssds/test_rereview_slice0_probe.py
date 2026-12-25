"""REREVIEW: the slice-0 probe, converted by the build's slice 1 (REREVIEW detailing revision 3c, §7.6).

Governing SSDP 7.2.1. Slice 0 built a test-local ``ssds-rules/4`` variant of the item-level fixture, ran ``Passing``
and the ``AdverseStopped`` premises on it, and ran SC-RR-1's supersession histories through signed scratch Admission
on ``/1`` and ``/4``. Slice 1 builds ``REREVIEW`` (A13's form 1, A20's form 2, S-45's precedence) on ``/4`` only.

On ``/4`` the cells below are acceptance of that build (RR-1 to RR-3, RR-10, RR-13, A20-1, A20-2, A20-4, A20-5), at
schema 1 and on activated schema 2. On ``/1`` they keep the base's values: SD-300 (and SD-307 for H2) keeps the
strand there as a known limitation. Records are synthetic signed fixture trajectories, and the real derivation,
Dispatcher, Admission and Judgments owners read them with no seeded facts or patched owners. The ``/4`` variant uses
the existing fixture-only genesis opt-in (``fixture_ruleset=True``), as ``test_gate_lift_l8l_admission.SignedOffer``
and ``test_b12_gate_salvage`` do. No signed fixture is edited.
"""
from dataclasses import replace
from functools import partial
from unittest import mock

from ssds.admission.genesis import admit_genesis
from ssds.admission.request import request_message
from ssds.content.git import commit_parents
from ssds.derivation.workflow import AGENT_ROLES
from ssds.dispatcher import select_judge
from ssds.dispatcher.journal import Journal
from ssds.dispatcher.schedule import issue, ready
from ssds.ledger.evolution import active_schema, read_declarations
from ssds.ledger.read import CUTOVER_RULESET, read_chain, with_id

from . import _fixtures
from . import test_gate_lift_g2r11_item_level as g2r11
from ._fixtures import record, sshsig
from ._scenario import content
from .test_admission_requests import RequestFixture
from .test_gate_lift_l3c import REF
from .test_gate_source_schema2 import SchemaFixture

ADVERSE_SLOTS = {"claims": [{"claim": REF}],
                 "findings": [{"finding": REF, "materiality": "ROUTINE", "units": ["records"]}]}


class ItemLevelBuild4(g2r11.ItemLevelBuild):
    """``g2r11.ItemLevelBuild`` with genesis, every ``NATIVE`` mode and every envelope's ``governs`` on ``/4``.

    Draft §6.2 (1). Only the ruleset differs. The plan, the partition, both parts' work and integration, and the
    item-level ``REVIEW`` come from the same signed owners. ``PlanLedger`` hard-codes ``ssds-rules/1`` in
    ``issue_for`` and ``bind``, so both are re-stated here for ``SYSTEM``."""

    SYSTEM = CUTOVER_RULESET
    MODES = {"pem": {"mode": "UNGOVERNED"}, "*": {"mode": "NATIVE", "ruleset": CUTOVER_RULESET}}

    def spec(self, **overrides):
        return super().spec(system=self.SYSTEM, **overrides)

    def setUp(self):
        with mock.patch("tests.ssds.test_gate_lift_l3c.admit_genesis", partial(admit_genesis, fixture_ruleset=True)):
            super().setUp()

    def issue_for(self, o, contract=None, route="HARNESS"):
        self.branches += 1
        issued = self.issuer.issue(task_id=f"t-{self.branches}-{o.kind}", obligation_id=o.id, role=o.holder,
                                   contract_revision=contract or self.w().contract_revision(o),
                                   governs={"mode": "NATIVE", "ruleset": self.SYSTEM}, route=route,
                                   issued_at_position=len(self.entries()) - 1)
        self.issued = [*getattr(self, "issued", []), issued]
        return issued

    def bind(self, rec, issued, keep_id=False, keep_actor=False):
        return RequestFixture.bind(self, with_id({**rec, "governs": dict(issued.envelope["governs"])}), issued,
                                   keep_id, keep_actor)


class Schema2:
    """Mixin: after both parts integrate, a signed ``SCHEMA_MIGRATION`` activates schema 2, and later records and
    results take its form. This follows ``_gate_decisions.SchemaTwo``: a ``missing_records`` slot on every
    ``TASK_RESULT``, and the retained inventory object on every request."""

    def setUp(self):
        super().setUp()
        self.activate_schema_two()

    def activate_schema_two(self):
        kinds = self.admission.lifecycle_kinds
        self.admission = replace(self.admission, lifecycle_kinds=frozenset({"SCHEMA_MIGRATION"}))
        rec = record("SCHEMA_MIGRATION", target=None, actor=self.human(),
                     fields={"to": 2, "rules": read_declarations()})
        self.admission.admit_lifecycle(rec, sshsig(self.private, self.admission.lifecycle_message(rec)), self.head())
        self.admission = replace(self.admission, lifecycle_kinds=kinds)
        patch = mock.patch.object(_fixtures, "RECORD_SCHEMA", 2)
        patch.start()
        self.addCleanup(patch.stop)
        self.assertEqual(active_schema(self.entries()), 2)

    inventory = SchemaFixture.inventory

    def request(self, records, **overrides):
        request = super().request(records, **overrides)
        if _fixtures.RECORD_SCHEMA == 2:
            request["objects"] = {**self.inventory()[1], **request.get("objects", {})}
        return request

    def bind(self, rec, issued, keep_id=False, keep_actor=False):
        if _fixtures.RECORD_SCHEMA == 2 and rec["kind"] == "TASK_RESULT":
            value, _ = self.inventory()
            slots = {**rec["fields"]["slots"], "missing_records": value}
            rec = with_id({**rec, "refs": [value["coverage"]["basis"]], "fields": {**rec["fields"], "slots": slots}})
        return super().bind(rec, issued, keep_id, keep_actor)


# -- 1. the fixture on /4 -------------------------------------------------------------------------------------------

class Fixture4(ItemLevelBuild4):
    def test_item_level_chain_reaches_ssds_rules_4(self):
        """Draft §6.2 (1), §10 slice 0's stop condition, and R11.

        Steps: genesis on ``/4`` (schema 1), the plan accepted, the partition, both parts worked and integrated.
        Observed: the ruleset in force is ``/4``. The item routes to ``item-level-review``. The item-level ``REVIEW`` is
        ``READY``, held by ``REVIEWER``, and its contract is ``{system: REVIEW, version: ssds-rules/4}``. The chain is
        reachable on ``/4``, so the stop condition does not fire and R11 is not reopened."""
        w = self.w()
        self.assertEqual(w.s.h.ruleset(w.s.n)["system"], CUTOVER_RULESET)
        self.assertEqual(self.admission.chain().genesis["ruleset"]["system"], CUTOVER_RULESET)
        self.assertEqual(w.items.all[0].route.route, "item-level-review")
        self.assertEqual((w.readiness(self.o).state, self.o.holder), ("READY", "REVIEWER"))
        self.assertEqual(w.contract_revision(self.o), {"system": "REVIEW", "version": CUTOVER_RULESET})
        self.assertEqual(self.o.target["integrated"], "ITEM")


class Fixture4Schema2(Schema2, ItemLevelBuild4):
    def test_item_level_answer_admitted_on_activated_schema_2(self):
        """R11's alternative (A19's activated schema-2 ``/4``) and R11's "any schema".

        Steps: the ``/4`` fixture, activation of schema 2 after the parts integrate, then the reviewer's adverse
        item-level answer. Observed: the answer is admitted as a schema-2 record. The item-level ``REVIEW`` reads
        ``REFUSED``. The chain is reachable on activated schema-2 ``/4`` as well."""
        r = self.answer_item(outcome="NO_PASS")
        w = self.w()
        self.assertEqual(w.s.record(r["id"])["schema"], 2)
        self.assertEqual(active_schema(self.entries()), 2)
        self.assertEqual(w.discharge(self.o), "REFUSED")


# ``Passing`` on /4 keeps /1's values after the build (RR-13). The ``AdverseStopped`` cells on /4 are acceptance of
# A13's form 1 (RR-1 to RR-3): the premise cells and the completing cells are overridden under their inherited names
# (a renamed copy would leave the inherited ``expectedFailure`` method collected, and it would then fail as an
# unexpected success). ``g2r11`` is imported as a module, so its /1 classes are not collected here a second time.

class Dispatch:
    """The Dispatcher's real path for an obligation at the qualified head: ``schedule.ready`` lists its task and
    ``schedule.issue`` issues it with the journal written ahead (§9, reading F65)."""

    def dispatched(self, o):
        chain = read_chain(self.ledger, "demo")
        held = self.composed(set_ref=False).qualification(chain)
        self.assertTrue(held.current, held)
        tasks = [t for t in ready(chain, self.trees, held, self.graph, commit_parents(self.product))
                 if t.obligation_id == o.id]
        self.assertEqual([(t.kind, t.holder, t.contract_revision) for t in tasks],
                         [(o.kind, o.holder, {"system": o.kind, "version": CUTOVER_RULESET})])
        issued = issue(Journal(self.home, "demo"), self.issuer, tasks[0], held,
                       governs={"mode": "NATIVE", "ruleset": self.SYSTEM}, route="HARNESS",
                       workflow=self.w())
        self.issued = [*getattr(self, "issued", []), issued]
        return issued


class AdverseRoute4(Dispatch):
    """A13's ``REREVIEW`` on ``/4`` (RR-1 to RR-3), over ``g2r11.AdverseStopped``'s histories. On ``/4`` the SD-243
    "fail-closed premise" is the route: ``lost_adverse`` asserts exactly one ``REREVIEW(target, r)``, held
    ``REVIEWER``, and no ``REVALIDATE`` for the item-level ``REVIEW``."""

    def test_p8_fail_closed_premise(self):
        """RR-1's premise on /4: the revoked adverse no-part answer derives exactly one ``REREVIEW``, not a stop."""
        self.lost_adverse()

    def test_part_naming_fail_closed_premise(self):
        """RR-2's premise on /4: the revoked adverse part-naming answer derives exactly one ``REREVIEW``."""
        self.lost_adverse(part=0)

    def test_human_fail_closed_premise(self):
        """RR-3's premise on /4: a human's unbound revoked adverse answer derives exactly one ``REREVIEW``."""
        self.lost_adverse(human=True)

    def completing_route_owed(self, **kwargs):
        """RR-1's discriminator, for each of the three histories."""
        r = self.lost_adverse(**kwargs)
        w = self.w()
        (rr,) = [o for o in w.obligations if o.kind == "REREVIEW"]
        item = w.items.all[0]
        self.assertEqual((rr.target, rr.params, rr.holder, rr.plan, w.readiness(rr).state),
                         (self.target, {"lost": r["id"]}, "REVIEWER", item.plan, "READY"))
        self.assertEqual(w.contract_revision(rr), {"system": "REREVIEW", "version": CUTOVER_RULESET})
        self.assertEqual(w.eligible_judges(rr), w.eligible_judges(self.o), "R7: the item-level REVIEW's judges")
        issued = self.dispatched(rr)
        got, bound, _ = self.by_reviewer(rr, self.item_verdict(self.target), issued=issued)
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)  # no OBLIGATION_ANSWERED (R3)
        w = self.w()
        self.assertEqual((w.discharge(self.o), w.items.all[0].discharge()), ("DISCHARGED", "DISCHARGED"))
        self.assertFalse([o for o in w.obligations if o.kind == "REREVIEW"], "REREVIEW ends at discharge (R6)")
        self.assertEqual(w.answer(self.o), r["id"], "§10.3: answering stays monotone; the answer is still revoked")
        self.assertEqual(w.s.status1(r["id"]), "REVOKED")
        return r, rr

    def test_p8_completing_route_awaits_manual_10_2(self):
        """RR-1 (P8, no part), acceptance on /4: dispatched, a covering independent PASS bound to ``REREVIEW``
        discharges the item-level ``REVIEW`` and the item."""
        self.completing_route_owed()

    def test_part_naming_completing_route_awaits_manual_10_2(self):
        """RR-2 (part-naming), acceptance on /4: as RR-1, and after the revocation the named part's predicate holds
        and no other obligation re-derives the item-level review."""
        r = self.answer_item(outcome="NO_PASS", part=0)
        self.revoke(r["id"])
        w = self.w()
        item = w.items.all[0]
        self.assertEqual([p.discharge() for p in item.parts], ["DISCHARGED", "DISCHARGED"])
        self.assertEqual([(o.id, w.readiness(o).state) for o in w.obligations if o.kind == "REVIEW"
                          and o.target.get("integrated") == "ITEM"], [(self.o.id, "ANSWERED")])
        self.assertEqual(item.route.route, "item-level-review")
        self.completing_route_after(r)

    def completing_route_after(self, r):
        w = self.w()
        (rr,) = [o for o in w.obligations if o.kind == "REREVIEW"]
        self.assertEqual((rr.params, rr.holder, w.readiness(rr).state), ({"lost": r["id"]}, "REVIEWER", "READY"))
        issued = self.dispatched(rr)
        got, _, _ = self.by_reviewer(rr, self.item_verdict(self.target), issued=issued)
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        w = self.w()
        self.assertEqual((w.discharge(self.o), w.items.all[0].discharge()), ("DISCHARGED", "DISCHARGED"))
        self.assertFalse([o for o in w.obligations if o.kind == "REREVIEW"])
        self.assertEqual(w.answer(self.o), r["id"])
        return r, rr

    def test_human_completing_route_awaits_manual_10_2(self):
        """RR-3 (a human's adverse answer), acceptance on /4: held ``REVIEWER``, not ``HUMAN`` (Q-A20-6, SD-242 is for
        passing records); the Dispatcher's preference reads the revoked review and ``select_judge`` does not choose
        the revoked human while another judge is eligible; an agent re-review completes."""
        r = self.lost_adverse(human=True)
        w = self.w()
        (rr,) = [o for o in w.obligations if o.kind == "REREVIEW"]
        self.assertEqual(rr.holder, "REVIEWER")
        self.assertEqual(w.revoked_reviews(rr), (r["id"],), "R8: the preference reads every revoked review")
        eligible = w.eligible_judges(rr)
        self.assertIn(r["actor"], eligible, "the premise: the revoked human is itself eligible")
        self.assertTrue(set(eligible) - {r["actor"]})
        self.assertNotEqual(select_judge(w, rr).name, r["actor"])
        self.assertEqual(w.eligible_judges(rr), eligible, "SD-245 changes selection, not eligibility")
        self.completing_route_after(r)


class RowTwoA:
    """RR-13: a passing member's route is row 2 (a)'s ``REVALIDATE`` alone, after R13's refactor."""

    def complete_item(self, route):
        self.assertFalse([o for o in self.w().obligations if o.kind == "REREVIEW"], "RR-13: row 2 (a) only")
        super().complete_item(route)


class Passing4(RowTwoA, ItemLevelBuild4, g2r11.Passing):
    """Row 2 (a) on ``/4``, schema 1: /1's values after the build, and no ``REREVIEW`` (RR-13)."""


class AdverseStopped4(AdverseRoute4, ItemLevelBuild4, g2r11.AdverseStopped):
    """A13's form 1 on ``/4``, schema 1: acceptance (RR-1 to RR-3)."""


class Passing4Schema2(Schema2, RowTwoA, ItemLevelBuild4, g2r11.Passing):
    """Row 2 (a) on activated schema-2 ``/4``: /1's values, and no ``REREVIEW`` (RR-13)."""


class AdverseStopped4Schema2(Schema2, AdverseRoute4, ItemLevelBuild4, g2r11.AdverseStopped):
    """A13's form 1 on activated schema-2 ``/4``: acceptance (RR-1 to RR-3)."""


# -- 2. SC-RR-1's histories through signed Admission ----------------------------------------------------------------

class HistoryTools:
    """Mixin over an item-level fixture. ``self.o`` is the item-level ``REVIEW``, and ``self.target`` its target."""

    def offer_human(self, verdict, second):
        """A human's signed unbound record, admitted or not: the receipt and the record."""
        actor, key = (self.second, self.second_private) if second else (self.human(), self.private)
        verdict = with_id({**verdict, "actor": actor, "actor_class": "HUMAN"})
        req = self.request([verdict], base_position=len(self.entries()) - 1)
        req["binding"] = {"human": {"actor": actor, "signature": sshsig(key, request_message(req))}}
        return self.put(req), verdict

    def superseding(self, outcome, rid, read=False):
        verdict = self.item_verdict(self.target, outcome)
        if read:
            verdict = with_id({**verdict, "basis": verdict["basis"] + [content("extra.read", self.w().s.cur("extra.read"))]})
        return with_id({**verdict, "supersedes": [rid]})

    def admitted(self, got):
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)

    def refused(self, got, rec, code):
        self.assertEqual(got.decision, "REJECT", got)
        self.assertEqual(dict(got.refused).get(rec["id"]), (code,), got)

    def routes(self):
        """What derivation offers the item: the item-level ``REVIEW`` (if derived), row 2 (a)'s ``REVALIDATE``s,
        any ``REREVIEW``, ``COORDINATE`` conditions on the item, disagreement targets, and every ``READY``
        agent-held obligation on the item's review chain (the population ``schedule.ready`` filters)."""
        w = self.w()
        item = w.items.all[0]
        mine = {r for r in w.s.of_kind("REVIEW") if w.s.record(r)["target"] == self.target}
        chain = [x for x in w.obligations
                 if (x.kind == "REVIEW" and x.target == self.target) or x.kind == "REREVIEW"
                 or (x.kind == "REVALIDATE" and x.params.get("for") == self.o.id)]
        return {
            "review": [w.readiness(x).state for x in w.obligations if x.kind == "REVIEW" and x.target == self.target],
            "revalidate": [(x.target["record"], x.holder, w.readiness(x).state) for x in chain if x.kind == "REVALIDATE"],
            "rereview": [x for x in chain if x.kind == "REREVIEW"],
            "coordinate": sorted(x.target.get("condition") for x in w.obligations
                                 if x.kind == "COORDINATE" and x.target.get("item") == item.unit
                                 and w.readiness(x).state == "READY"),
            "disagreement": sorted(x.target["record"] for x in w.obligations
                                   if x.kind == "ADJUDICATE_DISAGREEMENT" and x.target.get("record") in mine),
            "ready": [x.kind for x in chain if x.holder in AGENT_ROLES and w.readiness(x).state == "READY"],
            "item": (item.discharge(), item.route.route),
            "answer": w.answer(self.o),
            "discharge": w.discharge(self.o),
        }

    def facts(self, rid):
        s = self.w().s
        return s.record(rid)["outcome"], s.status1(rid), s.superseded(rid)

    def on_4(self):
        """Whether ``ssds-rules/4`` is in force: ``REREVIEW`` is derived there only (R11; SD-300)."""
        w = self.w()
        return w.s.h.ruleset(w.s.n)["system"] == CUTOVER_RULESET

    def assert_rereview_route(self, r, lost):
        """The ``REREVIEW`` route on /4 (A13, A20; S-45), or the base's strand on /1 (SD-300, SD-307)."""
        if self.on_4():
            self.assertEqual(sorted((x.target == self.target, x.params["lost"], x.holder) for x in r["rereview"]),
                             sorted((True, rid, "REVIEWER") for rid in lost))
            self.assertEqual((r["revalidate"], r["coordinate"], r["disagreement"], r["ready"]),
                             ([], [], [], ["REREVIEW"] * len(lost)))
        else:
            self.assertEqual((r["revalidate"], r["rereview"], r["coordinate"], r["disagreement"], r["ready"]),
                             ([], [], [], [], []))



class Histories(HistoryTools):
    """SC-RR-1's histories (draft §2.1), each step through signed scratch Admission."""

    # -- H1 --------------------------------------------------------------------------------------------------------

    def test_h1_author_supersession_then_revocation_reads_route_4(self):
        """SC-RR-1 history 1, by a human author.

        Steps: a human's unbound adverse item-level answer A1. The same human's adverse A2 superseding A1. A2 revoked
        by a challenge with an ``UPHELD`` adjudication.
        Observed:
        - A2's supersession is admitted.
        - After the revocation, A1 is superseded but ``CLEAR``. Because A2 no longer stands, A1 stands adverse again
          (``stands⁻``: "no standing supersession chain", catalogue §5.10). The item-level ``REVIEW`` reads
          ``REFUSED`` and is no longer derived. The item routes ``COORDINATE:item-level-no-part``: route 4's
          ``COORDINATE`` is ``READY``, beside ``ADJUDICATE_DISAGREEMENT(A1)``. There is no ``REVALIDATE``.
        - The item is not stranded. §10.4's route 4 applies, and no ``REREVIEW`` is needed.
        Bears on: SC-RR-1 (history 1 does not strand); catalogue §5.2 ``superseded_G`` against §5.10 ``stands⁻``;
        the §10.2 ``REREVIEW`` row's end "a standing adverse item-level review exists"."""
        a1 = self.answer_item(human=True, outcome="NO_PASS")
        got, a2 = self.offer_human(self.superseding("NO_PASS", a1["id"]), self.original_second)
        self.admitted(got)
        before = self.routes()
        self.assertEqual((before["discharge"], before["disagreement"]), ("REFUSED", [a2["id"]]))
        self.revoke(a2["id"])
        self.assertEqual((self.facts(a1["id"]), self.facts(a2["id"])),
                         (("NO_PASS", "CLEAR", True), ("NO_PASS", "REVOKED", False)))
        self.assertTrue(self.w().d.j.stands_adverse(a1["id"]))
        r = self.routes()
        self.assertEqual((r["answer"], r["discharge"], r["review"]), (a1["id"], "REFUSED", []))
        self.assertEqual(r["item"], ("OPEN", "COORDINATE:item-level-no-part"))
        self.assertIn("item-level-no-part", r["coordinate"])
        self.assertEqual(r["disagreement"], [a1["id"]])
        self.assertEqual((r["revalidate"], r["rereview"]), ([], []))

    def test_h1_agent_answer_cannot_be_superseded(self):
        """SC-RR-1 history 1, by an agent's answer: the alternative authorizations.

        Steps: a reviewer task's adverse item-level answer A1, bound to the item-level ``REVIEW``. Then three tries
        at an adverse A2 superseding A1: (a) a new reviewer task bound to that ``REVIEW``; (b) A1's own task (its
        actor, A1's author), the verdict alone; (c) a human who did not author A1.
        Observed:
        - Once answered, the item-level ``REVIEW`` is no longer derived (the item routes ``COORDINATE``). So (a) and
          (b) are refused ``AUTH_ENVELOPE``: the envelope's obligation is not derived at the base.
        - (c) is refused ``AUTH_SUPERSEDES``.
        - A1's owner is None: its one judged unit, ``records``, has no domain, so ``domain_of`` is None. No owner can
          supersede in this fixture (``Owner4`` shows the same with an owner in policy).
        - History 1 is unreachable from an agent's answer. It is reachable only through a human author.
        Bears on: SC-RR-1's basis ("an author, or the owner"); catalogue §8.3 step 3's supersession authority."""
        a1 = self.answer_item(outcome="NO_PASS")
        self.assertEqual(self.routes()["review"], [])
        verdict = self.superseding("NO_PASS", a1["id"])
        got, bound, _ = self.by_reviewer(self.o, verdict, slots=ADVERSE_SLOTS)
        self.refused(got, bound, "AUTH_ENVELOPE")
        own = next(i for i in self.issued if i.envelope["obligation_id"] == self.o.id)
        self.assertEqual(a1["actor"], f"agent:{own.envelope['task_id']}/1")
        again = self.bind(verdict, own)
        self.refused(self.put(self.signed(own, [again])), again, "AUTH_ENVELOPE")
        got, rec = self.offer_human(verdict, self.original_second)
        self.refused(got, rec, "AUTH_SUPERSEDES")
        j = self.w().d.j
        self.assertEqual((j.domain_of(self.w().s.record(a1["id"])), j.owner(self.w().s.record(a1["id"]))), (None, None))

    # -- H2 --------------------------------------------------------------------------------------------------------

    def test_h2_author_supersession_then_revocation_strands(self):
        """SC-RR-1 history 2, by a human author.

        Steps: a human's unbound passing answer P1. Another human tries an adverse A2 superseding it, and is refused.
        P1's author's adverse A2 superseding P1 is admitted. A2 is revoked by an upheld challenge.
        Observed:
        - The non-author's A2 is refused ``AUTH_SUPERSEDES``. The author's A2 is admitted (``REFUSED`` meanwhile).
        - After the revocation, P1 is superseded and ``CLEAR``. A superseded record has no ``base``
          (``superseded_G`` needs only an acting superseder, and A2 still acts when revoked). So P1 discharges
          nothing. The item-level ``REVIEW`` is derived again, ``ANSWERED`` by P1, and ``OPEN``. The item is
          ``OPEN`` on ``item-level-review``.
        - Row 2 (a) derives no ``REVALIDATE``: its live record is A2, which is adverse. There is no ``COORDINATE``
          and no disagreement. No agent-held obligation on the chain is ``READY``.
        - The item is stranded at the base. Its only exit is the existing non-derived one: another human's unbound
          covering PASS discharges it.
        Bears on: SC-RR-1 history 2 (confirmed); catalogue §10.3 "no stranded obligation"; the asymmetry between
        §5.2 ``superseded_G`` (passing) and §5.10 ``stands⁻`` (adverse).
        Since slice 1, on ``/4``: A20's second form derives exactly one ``REREVIEW(target, A2)``, ``READY`` (A20-1's
        premise; SC-RR-1 answered there). On ``/1`` the strand stays (SD-307's known limitation)."""
        p1 = self.answer_item(human=True, outcome="PASS")
        verdict = self.superseding("NO_PASS", p1["id"])
        got, rec = self.offer_human(verdict, not self.original_second)
        self.refused(got, rec, "AUTH_SUPERSEDES")
        got, a2 = self.offer_human(verdict, self.original_second)
        self.admitted(got)
        self.assertEqual(self.routes()["discharge"], "REFUSED")
        self.revoke(a2["id"])
        self.assertEqual((self.facts(p1["id"]), self.facts(a2["id"])),
                         (("PASS", "CLEAR", True), ("NO_PASS", "REVOKED", False)))
        r = self.routes()
        self.assertEqual((r["answer"], r["discharge"], r["review"], r["item"]),
                         (p1["id"], "OPEN", ["ANSWERED"], ("OPEN", "item-level-review")))
        self.assert_rereview_route(r, [a2["id"]])  # A20-1's route on /4; SD-307's strand on /1
        got, _ = self.offer_human(self.item_verdict(self.target), not self.original_second)
        self.admitted(got)
        self.assertEqual(self.routes()["item"], ("DISCHARGED", "discharged"))
        self.assertEqual(self.routes()["rereview"], [], "R6: it ends when the REVIEW discharges")

    def test_h2_agent_answer_cannot_be_superseded(self):
        """SC-RR-1 history 2, by an agent's answer: the alternative authorizations.

        Steps: a reviewer task's passing item-level answer P1, which discharges the item. Then four tries at an
        adverse A2 superseding P1: (a) a new reviewer task; (b) P1's own task; (c), (d) each human, neither of whom
        authored P1.
        Observed: (a) and (b) are refused ``AUTH_ENVELOPE``, because the item-level ``REVIEW`` is no longer derived.
        (c) and (d) are refused ``AUTH_SUPERSEDES``. There is no owner (see the H1 agent cell). History 2 is
        unreachable from an agent's passing answer, and reachable only through a human author.
        Bears on: SC-RR-1's basis and population."""
        p1 = self.answer_item(outcome="PASS")
        self.assertEqual((self.routes()["item"], self.routes()["review"]), (("DISCHARGED", "discharged"), []))
        verdict = self.superseding("NO_PASS", p1["id"])
        got, bound, _ = self.by_reviewer(self.o, verdict, slots=ADVERSE_SLOTS)
        self.refused(got, bound, "AUTH_ENVELOPE")
        own = next(i for i in self.issued if i.envelope["obligation_id"] == self.o.id)
        again = self.bind(verdict, own)
        self.refused(self.put(self.signed(own, [again])), again, "AUTH_ENVELOPE")
        for second in (False, True):
            got, rec = self.offer_human(verdict, second)
            self.refused(got, rec, "AUTH_SUPERSEDES")

    # -- H3 --------------------------------------------------------------------------------------------------------

    def h3_lost_successor(self, revoke_first):
        a1 = self.answer_item(human=True, outcome="NO_PASS")
        if revoke_first:
            self.revoke(a1["id"])
        got, p2 = self.offer_human(self.superseding("PASS", a1["id"]), self.original_second)
        self.admitted(got)
        if not revoke_first:
            self.assertEqual(self.routes()["item"], ("DISCHARGED", "discharged"))
            self.revoke(a1["id"])
        self.assertEqual(self.routes()["item"], ("DISCHARGED", "discharged"))
        self.revoke(p2["id"])
        return a1, p2

    def assert_h3_route(self, a1, p2, p2_status):
        """H3 on every system: row 2 (a)'s ``REVALIDATE(P2)`` only. On ``/4`` ``rereview == []`` is acceptance of
        S-45's precedence (A20-4; SD-301), no longer a base observation."""
        self.assertEqual((self.facts(a1["id"]), self.facts(p2["id"])),
                         (("NO_PASS", "REVOKED", True), ("PASS", p2_status, False)))
        r = self.routes()
        self.assertEqual((r["answer"], r["discharge"], r["review"], r["item"]),
                         (a1["id"], "OPEN", ["ANSWERED"], ("OPEN", "item-level-review")))
        self.assertEqual(r["revalidate"], [(p2["id"], "HUMAN", "READY")])
        self.assertEqual(r["rereview"], [])

    def test_h3_successor_before_revocation_then_revoked(self):
        """SC-RR-1 history 3, the draft's order.

        Steps: a human's adverse answer A1. Its author's passing P2 superseding A1 (the item reads ``DISCHARGED``).
        A1 revoked (still ``DISCHARGED``). P2 revoked.
        Observed: exactly one route, row 2 (a)'s ``REVALIDATE(P2)``, held ``HUMAN``, ``READY``. The item is ``OPEN``.
        ``answer(o)`` is still A1: a ``NO_PASS`` that is ``REVOKED`` (and superseded). So R2 (4)'s literal premise
        also holds in this state, and a literal build would add ``REREVIEW(target, A1)``: the draft's double route.
        That second route is a forecast, not observed, because no ``REREVIEW`` exists at the base.
        Bears on: SC-RR-1 history 3 (premise confirmed); row 2 (a)'s live-record sentence; RR-10."""
        a1, p2 = self.h3_lost_successor(revoke_first=False)
        self.assert_h3_route(a1, p2, "REVOKED")

    def test_h3_successor_superseding_a_revoked_answer(self):
        """SC-RR-1 history 3, the other order: supersession of a revoked review (batch 11's "not examined").

        Steps: a human's adverse answer A1, revoked. Its author's passing P2 naming the revoked A1 in ``supersedes``.
        P2 revoked.
        Observed: P2's supersession of the already revoked A1 is admitted, and the item reads ``DISCHARGED``. After
        P2's revocation the state equals the draft's order: one ``REVALIDATE(P2)``, and the literal premise for
        ``REREVIEW(target, A1)``."""
        a1, p2 = self.h3_lost_successor(revoke_first=True)
        self.assert_h3_route(a1, p2, "REVOKED")

    def test_h3_successor_stale_with_no_part_moved(self):
        """SC-RR-1 history 3, with P2 stale instead of revoked.

        Steps: a human's adverse A1. Its author's passing P2 superseding A1, which also cites ``extra.read``. A1
        revoked. ``extra.read`` moves, and no part's outputs move.
        Observed: P2 is ``CLEAR`` but no longer current. The route is one ``REVALIDATE(P2)``, ``HUMAN``, ``READY``,
        with the same literal ``REREVIEW`` premise. §13.7's wait does not apply, because the outputs are unmoved."""
        a1 = self.answer_item(human=True, outcome="NO_PASS")
        got, p2 = self.offer_human(self.superseding("PASS", a1["id"], read=True), self.original_second)
        self.admitted(got)
        self.revoke(a1["id"])
        outputs = [dict(p.outputs) for p in self.w().items.all[0].parts]
        self.move_read()
        self.assertEqual(outputs, [dict(p.outputs) for p in self.w().items.all[0].parts])
        self.assert_h3_route(a1, p2, "CLEAR")

    def test_h3_unbound_successor_not_superseding_strands(self):
        """A neighbour of history 3: the successor does not supersede. This is RR-9's chain at the base.

        Steps: a human's adverse A1, revoked. The other human's unbound covering PASS P2, with no ``supersedes``,
        which discharges the item. P2 revoked.
        Observed: the item-level ``REVIEW`` is ``ANSWERED`` by A1 and ``OPEN``. Row 2 (a) derives no ``REVALIDATE``,
        because its live chain starts at the adverse A1 and P2 is not on it. There is no ``COORDINATE`` and no
        disagreement. This is SD-243's strand again. Unlike histories 1 and 2, R2 (4)'s literal premise (A1 a
        ``REVOKED`` ``NO_PASS``) holds, so the literal build covers it (RR-9).
        Bears on: R6/RR-9; Manual and catalogue §10.3 "no stranded obligation".
        Since slice 1, on ``/4``: form 1 derives ``REREVIEW(target, A1)`` (row 2 (a) derives none). ``/1``: SD-300."""
        a1 = self.answer_item(human=True, outcome="NO_PASS")
        self.revoke(a1["id"])
        got, p2 = self.offer_human(self.item_verdict(self.target), not self.original_second)
        self.admitted(got)
        self.assertEqual(self.routes()["item"], ("DISCHARGED", "discharged"))
        self.revoke(p2["id"])
        self.assertEqual((self.facts(a1["id"]), self.facts(p2["id"])),
                         (("NO_PASS", "REVOKED", False), ("PASS", "REVOKED", False)))
        r = self.routes()
        self.assertEqual((r["answer"], r["discharge"], r["review"], r["item"]),
                         (a1["id"], "OPEN", ["ANSWERED"], ("OPEN", "item-level-review")))
        self.assert_rereview_route(r, [a1["id"]])  # form 1 on /4 (RR-9's chain; (a) derives none); /1: SD-300

    # -- A20 draft premises (qualification/ssds80/PROPOSED-REREVIEW-ROUTE-AMENDMENT-DRAFT.md) --------------------------

    def test_a20_h2_two_live_successors_strand(self):
        """A20 premise: H2 with two live successors (the "multiple tips" SD-299 names).

        Steps: a human's unbound passing answer P1. Its author's adverse A2 superseding P1, and the same author's
        second adverse A2b (a different basis) also superseding P1. A2 revoked, then A2b revoked.
        Observed:
        - Admission refuses neither supersession: a record already superseded can be superseded again, so the
          chain row 2 (a) walks branches, and P1 has two live successors.
        - While either adverse successor stands, the item-level ``REVIEW`` reads ``REFUSED``.
        - Once both are revoked the state equals H2's: ``ANSWERED`` by P1, ``OPEN``, no route of any kind.
        Bears on: A20's "each live successor" (one route per revoked adverse live successor).
        Since slice 1, on ``/4``: two ``REREVIEW``s with distinct identities, one per tip (A20-2's premise). ``/1``:
        the strand (SD-307)."""
        p1 = self.answer_item(human=True, outcome="PASS")
        got, a2 = self.offer_human(self.superseding("NO_PASS", p1["id"]), self.original_second)
        self.admitted(got)
        got, a2b = self.offer_human(self.superseding("NO_PASS", p1["id"], read=True), self.original_second)
        self.admitted(got)
        self.assertEqual(sorted(self.w().s.supersessions[p1["id"]]), sorted([a2["id"], a2b["id"]]))
        self.revoke(a2["id"])
        self.assertEqual(self.routes()["discharge"], "REFUSED")
        self.revoke(a2b["id"])
        self.assertEqual([self.facts(x["id"]) for x in (p1, a2, a2b)],
                         [("PASS", "CLEAR", True), ("NO_PASS", "REVOKED", False), ("NO_PASS", "REVOKED", False)])
        r = self.routes()
        self.assertEqual((r["answer"], r["discharge"], r["review"], r["item"]),
                         (p1["id"], "OPEN", ["ANSWERED"], ("OPEN", "item-level-review")))
        self.assert_rereview_route(r, [a2["id"], a2b["id"]])  # one per revoked adverse live successor (Q-A20-2)
        if self.on_4():
            self.assertEqual(len({x.id for x in r["rereview"]}), 2, "distinct identities")

    def a3_neighbour(self, revoke_original):
        a1 = self.answer_item(human=True, outcome="NO_PASS")
        if revoke_original:
            self.revoke(a1["id"])
        got, p2 = self.offer_human(self.superseding("PASS", a1["id"]), self.original_second)
        self.admitted(got)
        self.assertEqual(self.routes()["item"], ("DISCHARGED", "discharged"))
        got, a3 = self.offer_human(self.superseding("NO_PASS", p2["id"]), self.original_second)
        self.admitted(got)
        self.assertEqual(self.routes()["discharge"], "REFUSED")
        self.revoke(a3["id"])
        return a1, p2, a3

    def test_a20_a3_neighbour_with_revoked_original_strands(self):
        """A20 premise: the round-238 check's A1 -> P2 -> adverse A3 -> revocation neighbour, A1 revoked.

        Steps: a human's adverse answer A1, revoked. Its author's passing P2 superseding A1 (the item reads
        ``DISCHARGED``). The same author's adverse A3 superseding P2 (``REFUSED`` meanwhile). A3 revoked.
        Observed: the answer is still A1, a ``REVOKED`` ``NO_PASS``. Row 2 (a) derives nothing, since its live record
        is the adverse A3. No route of any kind: SD-243's strand at the base. Revision 11 row 2 (b)'s literal
        premise holds, so the literal build gives ``REREVIEW(target, A1)``, and SD-301 keeps it (row 2 (a) supplies
        no route).
        Since slice 1, on ``/4``: exactly ``REREVIEW(target, A1)`` (A20-5; Q-A20-4), never one for A3. ``/1``: the
        strand (SD-300)."""
        a1, p2, a3 = self.a3_neighbour(revoke_original=True)
        self.assertEqual([self.facts(x["id"]) for x in (a1, p2, a3)],
                         [("NO_PASS", "REVOKED", True), ("PASS", "CLEAR", True), ("NO_PASS", "REVOKED", False)])
        r = self.routes()
        self.assertEqual((r["answer"], r["discharge"], r["review"], r["item"]),
                         (a1["id"], "OPEN", ["ANSWERED"], ("OPEN", "item-level-review")))
        self.assert_rereview_route(r, [a1["id"]])  # A20-5 on /4: form 1 only, never REREVIEW(target, A3)

    def test_a20_a3_neighbour_with_unrevoked_original_reads_route_4(self):
        """A20 premise: the same neighbour with A1 never revoked.

        Observed: the supersession chain's last record, A3, no longer stands, so A1 stands adverse again
        (``stands⁻``), as in H1. The item-level ``REVIEW`` reads ``REFUSED`` and the item takes route 4's
        ``COORDINATE`` beside ``ADJUDICATE_DISAGREEMENT(A1)``. No ``REREVIEW`` is wanted."""
        a1, p2, a3 = self.a3_neighbour(revoke_original=False)
        self.assertTrue(self.w().d.j.stands_adverse(a1["id"]))
        r = self.routes()
        self.assertEqual((r["answer"], r["discharge"], r["review"]), (a1["id"], "REFUSED", []))
        self.assertEqual(r["item"], ("OPEN", "COORDINATE:item-level-no-part"))
        self.assertEqual(r["disagreement"], [a1["id"]])
        self.assertEqual((r["revalidate"], r["rereview"]), ([], []))

    def test_a20_unrevoked_adverse_answer_with_revoked_passing_successor_reads_route_4(self):
        """A20 premise: the detailing's RR-10 "unrevoked answer" control, observed at the base.

        Steps: a human's adverse answer A1, never revoked. Its author's passing S superseding A1 (the item reads
        ``DISCHARGED``). S revoked.
        Observed: S no longer stands, so A1 stands adverse again (``stands⁻``), as in H1. The item-level ``REVIEW``
        reads ``REFUSED``, row 2 (a) derives nothing for it, and the item takes route 4's ``COORDINATE``. A1 derives
        two ``ADJUDICATE_DISAGREEMENT`` obligations, one per passing record it vetoes (catalogue §5.10 (f)): the one
        H1 shows, and one for S, which acts and is unsuperseded though revoked. RR-10's forecast ("``REVALIDATE(S)``
        only") does not match the base. (The first run pinned one disagreement; the pin was widened after it.)
        Since slice 1 this is RR-10's control, tightened per F-A20-2: exactly two, with distinct identities and
        distinct vetoes, and no ``REVALIDATE`` or ``REREVIEW`` on any system."""
        a1 = self.answer_item(human=True, outcome="NO_PASS")
        got, s = self.offer_human(self.superseding("PASS", a1["id"]), self.original_second)
        self.admitted(got)
        self.assertEqual(self.routes()["item"], ("DISCHARGED", "discharged"))
        self.revoke(s["id"])
        self.assertEqual((self.facts(a1["id"]), self.facts(s["id"])),
                         (("NO_PASS", "CLEAR", True), ("PASS", "REVOKED", False)))
        self.assertTrue(self.w().d.j.stands_adverse(a1["id"]))
        r = self.routes()
        self.assertEqual((r["answer"], r["discharge"], r["review"]), (a1["id"], "REFUSED", []))
        self.assertEqual(r["item"], ("OPEN", "COORDINATE:item-level-no-part"))
        self.assertEqual(r["disagreement"], [a1["id"], a1["id"]])
        # RR-10's pin (F-A20-2): exactly two, with distinct identities and distinct vetoes: H1's veto of the part's
        # agent PASS on its transformation target (CLEAR), and S (the human's item-level PASS, REVOKED, unsuperseded)
        w = self.w()
        found = [x for x in w.obligations if x.kind == "ADJUDICATE_DISAGREEMENT" and x.target == {"record": a1["id"]}]
        self.assertEqual(len({x.id for x in found}), 2)
        vetoes = sorted(x.params["vetoes"] for x in found)
        self.assertEqual(len(set(vetoes)), 2)
        (part,) = [v for v in vetoes if v != s["id"]]
        self.assertIn(s["id"], vetoes)
        part_record = w.s.record(part)
        self.assertEqual((part_record["kind"], part_record["outcome"], "transformation" in part_record["target"],
                          part_record["actor_class"], w.s.status1(part)), ("REVIEW", "PASS", True, "AGENT", "CLEAR"))
        self.assertEqual((w.s.status1(s["id"]), w.s.superseded(s["id"]), w.s.record(s["id"])["target"]),
                         ("REVOKED", False, self.target))
        self.assertEqual((r["revalidate"], r["rereview"]), ([], []))


class Histories1(Histories, g2r11.ItemLevelBuild):
    """SC-RR-1's histories on ``ssds-rules/1``, the F1 real-ledger default: the base's values (SD-300, SD-307)."""


class Histories4(Histories, ItemLevelBuild4):
    """SC-RR-1's histories on ``ssds-rules/4``, schema 1: acceptance of ``REREVIEW``'s forms and S-45's precedence
    where they derive (H2, two tips, the A3 neighbour, RR-9's chain), and the base's values elsewhere (H1, H3, route
    4, the agent-answer refusals)."""


class Histories4Schema2(Schema2, Histories, ItemLevelBuild4):
    """The same histories on activated schema-2 ``/4`` (R11: any schema)."""


class Owner4(HistoryTools, ItemLevelBuild4):
    """The owner as an alternative authorization: the policy names a human ``owner`` on ``D4`` and ``plan``."""

    def extra_policy(self):
        owner = f'owner = "{self.human()}"\n'
        return super().extra_policy().replace("[domains.D4]\n", "[domains.D4]\n" + owner) \
            .replace("[domains.plan]\n", "[domains.plan]\n" + owner)

    def test_owner_in_policy_still_cannot_supersede_an_agent_answer(self):
        """SC-RR-1's "or the owner", tried.

        Steps: the policy names a human as ``owner`` on ``D4`` and ``plan``. A reviewer task's adverse item-level
        answer A1. That human's adverse A2 superseding A1.
        Observed: the policy's ``D4`` owner is that human. A1's judged unit ``records`` has no domain, so
        ``domain_of(A1)`` and ``owner(A1)`` are None. A2 is refused ``AUTH_SUPERSEDES``. An item whose judged content
        lies in a domain with an owner is not examined here."""
        a1 = self.answer_item(outcome="NO_PASS")
        w = self.w()
        self.assertEqual(w.s.policy.get("D4", "owner", None), self.human())
        self.assertEqual(w.d.j._policy_units(w.s.record(a1["id"])), ["records"])
        self.assertIsNone(w.s.view.structure.domain("records"))
        self.assertEqual((w.d.j.domain_of(w.s.record(a1["id"])), w.d.j.owner(w.s.record(a1["id"]))), (None, None))
        got, rec = self.offer_human(self.superseding("NO_PASS", a1["id"]), False)
        self.refused(got, rec, "AUTH_SUPERSEDES")
