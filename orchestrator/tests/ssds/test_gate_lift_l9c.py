"""Gate-lift L9c (plan §4.11; the L9c detailing draft, revision 2, with SD-224, SD-234 and SD-235): the item-level
review of an item revision's integrated result at Admission, ``ITEM`` targets only.

Through the real signed Admission and publisher on a scratch composition (``test_gate_lift_l7f.Principal``, R109):
``test_gate_lift_l8b``'s spent budget, its principal's ``PARTITION`` into ``o1`` (``records.md``) and ``o2`` (writing
nothing), each part submitted, independently reviewed and integrated (I6), so the item routes ``item-level-review``
and derives ``REVIEW(item_level_target)`` (Manual §13.7). T12 runs ``cli.py``'s real-ledger composition over a fixture
home (``test_gate_lift_l3b.RealComposition``'s form), never a real ledger (F1). The derivation-level tests are in
``test_gate_lift_l9c_derivation``. Expected values come from the texts each test cites, never from the code under
test.

Deviations from the detailing's T1-T14, recorded for the build's review:
- T1's dependent-item consumer (L9c-R1 item 2) is not built: the consumers read only the item's ``discharge()``,
  which T1 asserts, and the fixture's plan has one item.
- T5: the first answer discharges the item, whose route then derives no item-level ``REVIEW`` (unchanged by L9c), so
  the second review is refused ``OBLIGATION_NOT_DERIVED`` at the head. Step 7's ``OBLIGATION_ANSWERED`` is shown
  where the obligation stays derived (``test_an_answered_item_level_review_refuses_a_second``).
- T6's human-author case is derivation-level: no human can author a part's output through Admission before L8.
- T11 (the carried route) is not rebuilt at Admission: reaching it needs the principal's no-part decision answered
  and a spent part re-dispatched. Its review's target is the head's derived target, which T1 admits; the retirement
  itself is derivation's, unchanged, and ``test_phase_e_review.NoPartObjection`` covers it.
"""

from __future__ import annotations

import unittest

from ssds.admission.legality import RETAINED, Retained
from ssds.derivation import Workflow, derive, transformation_of
from ssds.derivation.frames import frame_of
from ssds.dispatcher.requests import integration_request
from ssds.ledger.read import read_chain, transformation_id, with_id

from ._fixtures import git, record
from ._scenario import content, retained_output_units
from . import test_gate_lift_l3b as l3b
from .test_gate_lift_l3c import ITEM_SLOTS, REF
from .test_gate_lift_l8b import FINDING_IN, SpentAtAdmission, partition_spent

NONE_FOUND = {"claims": [{"claim": REF}], "findings": {"none": "NONE_FOUND"}}
OTHER = "sha256:" + "9" * 64


class ItemLevelBuild(SpentAtAdmission):
    """The partitioned item with both parts integrated, and its item-level review's requests. No ``test_`` method."""

    # -- the parts (§13.7; I6) ------------------------------------------------------------------------------------

    def part_verdict(self, x: str) -> dict:
        s = self.derive().s
        frame = frame_of(s, transformation_of(s, x))
        # Register §4.3 (SD-46), Manual §5.10 (b): retained outputs come independently from
        # integrated before/after history, never from judged_content or the coverage predicate.
        worked = set(frame.changed) | retained_output_units(s, x, frame.view)
        basis = [content("plan.work.item", s.view.rev("plan.work.item"))] + \
            [content(u, frame.view.rev(u)) for u in sorted(worked) if u in frame.structure.units]
        return self.verdict(x, "PASS", basis=basis)

    def part_result(self, issued, files: dict[str, str]) -> tuple[dict, str]:
        """The part task's result submitting a candidate made on the head (an empty one when ``files`` is empty)."""

        git(self.product, "checkout", "-q", "--detach", self.head())
        if files:
            return self.submission(issued, files=files)
        cand, head = self.candidate({}), self.head()
        x = transformation_id(head, cand)
        rec = record("TASK_RESULT", target={"task": issued.envelope["task_id"], "candidate": cand, "base": head,
                                            "transformation": x}, outcome="COMPLETE", frame={"transformation": x},
                     fields={"slots": dict(ITEM_SLOTS)})
        return self.bind(with_id({**rec, "governs": {"mode": "NATIVE", "ruleset": "ssds-rules/1"}}), issued), x

    def work_part(self, index: int, files: dict[str, str]):
        """A part's task: its candidate, an independent passing review, then the Dispatcher's integrating request."""

        part = self.w().items.all[0].parts[index]
        issued = self.issue_for(part.obligation)
        result, x = self.part_result(issued, files)
        self.assertEqual(self.put(self.signed(issued, [result])).decision, "ACCEPT")
        req, _, _ = self.reviewer_request(x, self.part_verdict(x), slots=NONE_FOUND)
        self.assertEqual(self.put(req).decision, "ACCEPT")
        got = self.put(integration_request(issued, result["target"]["candidate"], len(self.entries()) - 1,
                                           self.head()))
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        return issued, x

    def parts_integrated(self) -> dict:
        partition_spent(self)
        self.issued0, self.x0 = self.work_part(0, {"records.md": "# Records\nThe part.\n"})
        self.issued1, self.x1 = self.work_part(1, {})
        item = self.w().items.all[0]
        self.assertEqual(([p.discharge() for p in item.parts], item.discharge(), item.route.route),
                         (["DISCHARGED", "DISCHARGED"], "OPEN", "item-level-review"), "the premise (L9c-R1)")
        return item.item_level_target

    def reintegrate_part0(self) -> dict:
        """A foreign push moving part ``o1``'s output, absorbed (catalogue §8.6), reopens it; it is worked again, so
        the item's integrated result moves on (§13.7: "derived anew when a part integrates again")."""

        self.foreign({"records.md": "# Records\nmoved by someone else\n"})
        self.assertEqual(self.put(self.human_request_at_head(), set_ref=False).decision, "ACCEPT")
        self.assertEqual(self.w().items.all[0].parts[0].discharge(), "OPEN", "the premise: its output moved")
        self.issued0, self.x0 = self.work_part(0, {"records.md": "# Records\nThe part, again.\n"})
        return self.w().items.all[0].item_level_target

    # -- the item-level review ------------------------------------------------------------------------------------

    def item_review(self):
        (o,) = [o for o in self.w().obligations if o.kind == "REVIEW" and "integrated" in o.target]
        return o

    def item_verdict(self, target: dict, outcome: str = "PASS", frame="ADMITTED", fields=None, actor=None,
                     basis=None) -> dict:
        """An item-level review of ``target``, carrying by default its mechanical minimum: a content entry on every
        unit the item's parts' integrations output (the register's §4.3 row: every unit of ``W``; survey NF-1)."""

        if basis is None:
            item = next((i for i in self.w().items.all if i.unit == "plan.work.item"), None)
            outputs = {u: rev for part in (item.parts if item else ()) for u, rev in part.outputs.items()}
            basis = [content(u, rev) for u, rev in sorted(outputs.items())]
        return record("REVIEW", target=dict(target), outcome=outcome, frame=frame, fields=fields, basis=list(basis),
                      **({"actor": actor} if actor else {}))

    def reviewer_signed(self, o, verdict: dict, slots=None, issued=None):
        """The reviewer's signed request on its issued task for ``o``, at the head: the verdict and its own result."""

        issued = issued or self.issue_for(o)
        bound = self.bind(verdict, issued)
        own = self.bind(record("TASK_RESULT", target={"task": issued.envelope["task_id"]}, outcome="COMPLETE",
                               fields={"slots": dict(slots or NONE_FOUND)}), issued)
        return self.signed(issued, [bound, own]), bound, own

    def by_reviewer(self, o, verdict: dict, slots=None, issued=None):
        req, bound, own = self.reviewer_signed(o, verdict, slots, issued)
        return self.put(req), bound, own

    def human_request_at_head(self, records=None) -> dict:
        from ssds.admission.request import request_message

        from ._fixtures import sshsig

        if records is None:
            records = [self.report()]
        req = self.request(list(records), base_position=len(self.entries()) - 1)
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        return req

    def human_put(self, *records):
        return self.put(self.human_request_at_head(list(records)))

    def report(self, units=("records",)) -> dict:
        """A human's distinct report on ``units``."""

        from .test_admission_requests import finding

        self.notes += 1
        return with_id({**finding(units=units, note=f"l9c {self.notes}"), "actor": self.human()})

    def human_verdict(self, target: dict, outcome: str) -> dict:
        return self.item_verdict(target, outcome, actor=self.human())

    def assert_ref_target(self, got, rec: dict) -> None:
        self.assertEqual(dict(got.refused).get(rec["id"]), ("REF_TARGET",), got)
        self.assertNotIn(rec["id"], self.state().records, "not in the replayed chain")


for _name in [n for n in dir(ItemLevelBuild) if n.startswith("test_")]:
    setattr(ItemLevelBuild, _name, None)  # SpentAtAdmission's fixtures' own tests run in their modules


class AtTheHead(ItemLevelBuild):
    """T1-T3, T5-T7, T14 at the head's derived target."""

    def setUp(self) -> None:
        super().setUp()
        self.target = self.parts_integrated()
        self.o = self.item_review()

    def test_t1_a_passing_independent_review_discharges_the_item(self) -> None:
        """Manual §13.7: "The item is discharged when every required part is and an item-level review of the
        integrated result has passed"; L9c-R1 items 1 and 2 read the item's discharge."""

        self.assertEqual((self.o.holder, self.w().readiness(self.o).state), ("REVIEWER", "READY"))
        got, verdict, _ = self.by_reviewer(self.o, self.item_verdict(self.target))
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        w = self.w()
        self.assertFalse(w.d.j.nonind(verdict["id"]), "independent of the parts' output authors (§5.10 (f))")
        self.assertEqual((w.answer(self.o), w.discharge(self.o)), (verdict["id"], "DISCHARGED"))
        self.assertEqual(w.items.all[0].discharge(), "DISCHARGED")

    def test_t2_a_given_scope_is_refused(self) -> None:
        """SD-224: an ``ITEM`` target carries no ``scope``; a given one is refused, ``PASS`` and ``NO_PASS`` alike, at
        step 2 (L9c-R2: the derived target carries none), so the ``NO_PASS`` is not salvaged."""

        for scope in (["records"], ["guide"]):
            for outcome in ("PASS", "NO_PASS"):
                with self.subTest(scope=scope, outcome=outcome):
                    slots = NONE_FOUND if outcome == "PASS" else {"claims": [{"claim": REF}], "findings": FINDING_IN}
                    got, verdict, _ = self.by_reviewer(self.o, self.item_verdict({**self.target, "scope": scope},
                                                                                 outcome), slots=slots)
                    self.assert_ref_target(got, verdict)

    def test_t3_each_member_and_the_frame(self) -> None:
        """Manual §8.3 step 2: "every identity, revision, task, obligation, target and named run exists and matches";
        §7.5: a frame record's target is its frame's, and a type-3 target names an admitted state."""

        entries = [e.digest for e in self.entries()]
        other_entry = next(d for d in entries if d not in self.target["changes"])
        changes = list(self.target["changes"])
        changes[0] = other_entry
        for name, target, frame in (("of", {**self.target, "of": OTHER}, "ADMITTED"),
                                    ("at", {**self.target, "at": other_entry}, "ADMITTED"),
                                    ("changes", {**self.target, "changes": changes}, "ADMITTED"),
                                    ("frame", self.target, {"transformation": self.x0})):
            with self.subTest(name):
                got, verdict, _ = self.by_reviewer(self.o, self.item_verdict(target, frame=frame))
                self.assert_ref_target(got, verdict)
        # an adverse review is checked in the state at its ``at`` (L9c-R2): each member there too, and an ``at``
        # naming an entry no part integrated (the same-family check of 88967448, N1); refused, so not salvaged
        genesis = entries[0]
        for name, target in (("of", {**self.target, "of": OTHER}), ("changes", {**self.target, "changes": changes}),
                             ("at", {**self.target, "at": genesis}),
                             ("unknown at", {**self.target, "at": OTHER})):
            with self.subTest(f"adverse {name}"):
                adverse = self.human_verdict(target, "NO_PASS")
                self.assert_ref_target(self.human_put(adverse), adverse)

    def test_t5_a_second_passing_review(self) -> None:
        """§10.3: an answered obligation takes no second answer. Both reviewers' requests are made at the head where
        the obligation is open (step 3 reads the envelope's obligation at the request's base). The first answer
        discharges the item, whose route then derives no item-level ``REVIEW`` (unchanged by L9c), so the second is
        refused ``OBLIGATION_NOT_DERIVED`` at the head before step 7's ``OBLIGATION_ANSWERED``, which the detailing's
        T5 named: a deviation recorded for the build's review."""

        first, _, _ = self.reviewer_signed(self.o, self.item_verdict(self.target))
        second = with_id({**self.item_verdict(self.target), "provenance": {"attempt": 2}})
        req, verdict, _ = self.reviewer_signed(self.o, second)
        got = self.put(first)
        self.assertEqual(got.decision, "ACCEPT", got)
        got = self.put(req)
        self.assertEqual((got.decision, got.reasons, got.admitted), ("REJECT", ("OBLIGATION_NOT_DERIVED",), ()), got)
        self.assertNotIn(verdict["id"], self.state().records)

    def test_t6_a_part_lineage_reviewer(self) -> None:
        """Manual §5.10 (f): a record with a requirement is independent only when its judge is not among the authors
        of the judged content; (a): the classification is fixed at admission; §13.7: an item-level review's
        independence is measured over the item's work's authors. A reviewer whose lineage holds part ``o1``'s
        producing session: admitted, ``nonind``, answering nothing, so the obligation and the item stay open."""

        from ssds.admission.request import binding_digest

        author = self.issued0.attestation["session"]
        self.branches += 1
        issued = self.issuer.issue(task_id=f"t-{self.branches}-review", obligation_id=self.o.id, role="REVIEWER",
                                   contract_revision=self.w().contract_revision(self.o),
                                   governs={"mode": "NATIVE", "ruleset": "ssds-rules/1"}, route="HARNESS",
                                   issued_at_position=len(self.entries()) - 1, input_sessions=[author])
        envelope = issued.envelope
        binding = {"task": envelope["task_id"], "obligation": envelope["obligation_id"], "role": envelope["role"],
                   "lineage": [issued.attestation["session"], author], "lineage_class": "ATTESTED_FRESH",
                   "envelope": binding_digest(issued.binding())}
        if isinstance(envelope.get("contract_revision"), dict):
            binding["item"] = envelope["contract_revision"]
        agent = {"actor": f"agent:{envelope['task_id']}/1", "actor_class": "AGENT",
                 "governs": {"mode": "NATIVE", "ruleset": "ssds-rules/1"}}
        verdict = with_id({**self.item_verdict(self.target), **agent, "binding": binding})
        own = with_id({**record("TASK_RESULT", target={"task": envelope["task_id"]}, outcome="COMPLETE",
                                fields={"slots": dict(NONE_FOUND)}), **agent, "binding": binding})
        got = self.put(self.signed(issued, [verdict, own]))
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        w = self.w()
        self.assertTrue(w.d.j.nonind(verdict["id"]))
        self.assertIsNone(w.answer(self.o))
        self.assertEqual((w.discharge(self.o), w.items.all[0].discharge()), ("OPEN", "OPEN"))

    def test_t7_template_5(self) -> None:
        """SD-227's S-10 template-5 row: an item-level review "carries only the work it judges, read on current
        results ... template 5 on it requires ``memory_uncertainty`` absent"; refused ones keep their bytes (R31)."""

        member = {"memory_uncertainty": {"obligation": self.o.id, "cause": "UNPARSEABLE"}}
        got, verdict, own = self.by_reviewer(self.o, self.item_verdict(self.target, fields=member))
        refused = dict(got.refused)
        self.assertIsInstance(refused.get(verdict["id"]), Retained, got)
        self.assertEqual(refused[verdict["id"]], RETAINED)
        self.assertNotIn(verdict["id"], self.state().records)
        self.assertIsNone(self.w().answer(self.o))
        got, verdict, _ = self.by_reviewer(self.o, self.item_verdict(self.target))
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), "absent: admitted")

    def test_the_minimum_is_needed_to_discharge(self) -> None:
        """The register's §4.3 row (SD-46's REPLACE): a judgment about work carries "a ``content`` entry on every unit of
        ``W`` for the target's type"; Manual §4.2: an actor "can add to the mechanical minimum, never remove from it".
        A passing item-level review without an entry on ``records``, the unit part ``o1`` output, is admitted (Admission
        does not check the minimum, as for ``REVIEW(X)``) but discharges nothing (the REVIEW(X) family survey, NF-1).
        That it then answers ``REVIEW`` and strands it is the family's (SD-237, Stage S)."""

        got, verdict, _ = self.by_reviewer(self.o, self.item_verdict(self.target, basis=[]))
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        w = self.w()
        self.assertFalse(w.covers_judged_content(verdict["id"]))
        self.assertEqual((w.discharge(self.o), w.items.all[0].discharge()), ("OPEN", "OPEN"))

    def test_an_answered_item_level_review_refuses_a_second(self) -> None:
        """Manual §8.3 step 7: "An answered judgment obligation refuses a later passing judgment bound to it"; §10.3.
        The first, coverless review answers without discharging, so the obligation stays derived; a second, covering
        one bound to it is refused ``OBLIGATION_ANSWERED`` (the REVIEW(X) family survey, NF-2)."""

        got, first, _ = self.by_reviewer(self.o, self.item_verdict(self.target, basis=[]))
        self.assertEqual(got.decision, "ACCEPT", got)
        self.assertEqual(self.w().answer(self.o), first["id"], "the premise: answered, not discharged")
        second = with_id({**self.item_verdict(self.target), "provenance": {"attempt": 2}})
        got, verdict, _ = self.by_reviewer(self.o, second)
        self.assertIn("OBLIGATION_ANSWERED", dict(got.refused).get(verdict["id"], ()), got)
        self.assertNotIn(verdict["id"], self.state().records)

    def test_t14_a_valid_adverse_review_is_salvaged(self) -> None:
        """R25; Manual §8.3 step 6: a never-lost record that passes its own checks is admitted whatever the request's
        fate. A co-submitted report naming a unit that does not exist is refused at step 2."""

        adverse = self.human_verdict(self.target, "NO_PASS")
        bad = self.report(("nowhere",))
        got = self.human_put(adverse, bad)
        self.assertEqual(got.decision, "REJECT", got)
        self.assertIn(adverse["id"], got.admitted, got)
        self.assertIn(adverse["id"], self.state().records)


class AfterReintegration(ItemLevelBuild):
    """T4, and T14 at an earlier result: a part integrates again, so the item's integrated result moves on."""

    def setUp(self) -> None:
        super().setUp()
        self.earlier = self.parts_integrated()
        self.later = self.reintegrate_part0()

    def test_t4_an_earlier_result(self) -> None:
        """Manual §5.10 (d): an adverse judgment is never-lost and needs no independence; §3.4: the target names the
        admitted state it judges, which existed (§8.3 step 2); RRB3's precedent: a passing record for an integrated
        result no longer current is refused."""

        self.assertNotEqual(self.earlier, self.later, "the premise: a newer integrated result")
        adverse = self.human_verdict(self.earlier, "NO_PASS")
        got = self.human_put(adverse)
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        self.assertIn(adverse["id"], self.state().records)
        passing = self.human_verdict(self.earlier, "PASS")
        self.assert_ref_target(self.human_put(passing), passing)

    def test_t14_a_valid_adverse_review_of_an_earlier_result_is_salvaged(self) -> None:
        adverse = self.human_verdict(self.earlier, "NO_PASS")
        bad = self.report(("nowhere",))
        got = self.human_put(adverse, bad)
        self.assertEqual(got.decision, "REJECT", got)
        self.assertIn(adverse["id"], self.state().records)


def copy_units(name: str) -> str:
    """The manifest units of a second plan ``plan.<name>`` (``plans/<name>.md``), a copy of the fixture's plan."""

    from .test_lint import MANIFEST

    return MANIFEST[:MANIFEST.index('    [[unit]]\n    id = "src"')].replace("plan.work", f"plan.{name}") \
        .replace("plans/work.md", f"plans/{name}.md")


class SameKeyCopyBuild(ItemLevelBuild):
    """A second plan, ``plan.<COPY>``, whose one item has the same prose and fixed fields as ``plan.work.item``, so
    the same work key (Manual §13.4; §5.10 (b): work copied across items or plans). Accepted after the original item's
    parts integrate. No ``test_`` method (Codex's review of ``fb6961cc``, B1, its reproduction A)."""

    COPY = "aaa"

    def setUp(self) -> None:
        from .test_lint import plan_text

        self.EXTRA_UNITS = ItemLevelBuild.EXTRA_UNITS + copy_units(self.COPY)
        self.EXTRA_FILES = {**ItemLevelBuild.EXTRA_FILES, f"plans/{self.COPY}.md": plan_text(self.BLOCK)}
        super().setUp()

    def accept_copy(self) -> None:
        s, copy = self.derive().s, f"plan.{self.COPY}"
        acceptance = self.plan_acceptance(units=(copy,), objective={"unit": f"{copy}.objective",
                                                                    "rev": s.view.rev(f"{copy}.objective")},
                                          items=[{"unit": f"{copy}.item", "rev": s.view.rev(f"{copy}.item")}])
        got = self.by_human(acceptance)  # PlanLedger's: an authenticated human's, attested
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        items = self.w().items.all
        self.assertEqual((len(items), len({i.key for i in items})), (2, 1), "the premise: one work key, two items")


class SameKeyCopy(SameKeyCopyBuild):
    """B1: a same-work copy, whichever plan sorts first (``aaa`` here, ``zzz`` in ``SameKeyCopyAfter``), never
    changes which item a target names."""

    def test_the_original_items_review_is_admitted_beside_a_copy(self) -> None:
        """Manual §13.7: the review of the item revision's integrated result; §8.3 step 2: its target exists and
        matches. An unrelated item sharing the work key is not the item reviewed."""

        target = self.parts_integrated()
        self.accept_copy()
        o = self.item_review()
        self.assertEqual(o.target, target, "the premise: the original's review is still derived")
        got, verdict, _ = self.by_reviewer(o, self.item_verdict(target))
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        w = self.w()
        self.assertEqual(w.answer(o), verdict["id"])
        self.assertEqual(w.item_of_target(target).unit, "plan.work.item")
        original = next(i for i in w.items.all if i.unit == "plan.work.item")
        self.assertEqual(original.discharge(), "DISCHARGED")


class SameKeyCopyAfter(SameKeyCopy):
    """The order control: the copy's plan sorts after the original's."""

    COPY = "zzz"


class RealLedger(l3b.Served):
    """T12, L9c-R5 through ``cli.py``'s real-ledger composition (over a fixture home, never a real ledger, F1): no
    part can integrate there, so no item-level target is derived and step 2 refuses every ``ITEM`` review; the other
    two integrated kinds stay as before L9c (C-L9c-2 (A), SD-235)."""

    def test_t12_item_reviews_pass_the_boundary_and_are_refused(self) -> None:
        admission = self.composition().admission()
        target = {"integrated": "ITEM", "of": OTHER, "at": OTHER, "changes": [OTHER]}
        for outcome in ("PASS", "NO_PASS"):
            with self.subTest(outcome=outcome):
                rec = record("REVIEW", target=target, outcome=outcome, actor=self.human())
                got = admission.admit(self.human_request(rec), self.head())
                self.assertEqual(dict(got.refused).get(rec["id"]), ("REF_TARGET",), got)
                self.assertEqual(got.admitted, ())
        w = Workflow(derive(read_chain(self.home.ledger_repository("demo"), "demo"), self.trees))
        self.assertEqual([o for o in w.obligations if o.kind == "REVIEW" and "integrated" in o.target], [],
                         "no item-level REVIEW obligation is derived (L9c-R5 item 2)")

    def test_t12_the_other_kinds_are_unchanged(self) -> None:
        admission = self.composition().admission()
        for kind in ("JOINT_INVARIANT", "HIGH_CONSEQUENCE"):
            target = {"integrated": kind, "of": "k", "at": OTHER, "changes": []}
            with self.subTest(kind=kind):
                passing = record("REVIEW", target=target, outcome="PASS", actor=self.human())
                got = admission.admit(self.human_request(passing), self.head())
                self.assertIn("SCHEMA_UNSUPPORTED", got.reasons, got)
                self.assertEqual(got.admitted, ())
                adverse = record("REVIEW", target=target, outcome="NO_PASS", actor=self.human())
                got = admission.admit(self.human_request(adverse), self.head())
                self.assertIn(adverse["id"], got.admitted, "salvaged as before (R25)")


for _name in [n for n in dir(l3b.Served) if n.startswith("test_")]:
    setattr(RealLedger, _name, None)  # l3b's own tests run in their module


if __name__ == "__main__":
    unittest.main()
