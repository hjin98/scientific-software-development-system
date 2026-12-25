"""L4f: paths closed by plan §4.6 stay closed; C25 (a), SD-171's producer convention.

Expected refusals come from the plan, SD-161/162 and R42. Fixtures exercise the real
Admission/derivation/renderer owners; no real ledger or operator home is opened.
"""

from __future__ import annotations

import ast
from pathlib import Path
from types import SimpleNamespace
import unittest

from ssds.admission.engine import gated, integration_codes, integration_frame
from ssds.admission.request import envelope_digest, envelope_message, request_message
from ssds.content import Entry, Tree
from ssds.derivation import icommit_spec
from ssds.derivation.frames import Transformation, transformation_of
from ssds.dispatcher.schedule import Task, brief_for
from ssds.interface.render import Renderer, brief_digest
from ssds.ledger.read import transformation_id, with_id

from . import test_gate_lift_l4b as l4b
from . import test_phase_f_step4c as step4c
from . import test_phase_f_step8a as step8a
from ._fixtures import admission_body, chain_of, record, sshsig
from ._scenario import agent, fresh, judgment
from .test_briefs import renderer
from .test_routes import Flow


class ClosedPaths(unittest.TestCase):
    def fixture(self, kind):
        case = kind()
        case.setUp()
        self.addCleanup(case.doCleanups)
        return case

    def test_an_otherwise_clean_integration_is_no_longer_gated(self) -> None:
        """Gate-lift L7e (plan §4.9, R108): ``gated``'s ``candidates`` and item-claim terms are lifted together for a
        request claiming an item obligation, so this otherwise clean integration is refused by nothing; a candidate
        claiming no item obligation stays gated. The fixture's human actor on a task-bound result is a hand edit that
        lets a human binding authenticate the request; Admission refuses such a result at step 3 (``AUTH_ACTOR``), and
        a human-produced candidate stays refused at its owners (R23's gate on an unbound result; refusal 2)."""

        case = self.fixture(step4c.AdmissionRequests)
        f = Flow()
        roots = f.sc.entries[0]["lifecycle"]["fields"]["trust_roots"]
        roots["human_keys"] = [{"id": case.f.human(), "public_key": case.f.public}]
        f.sc.entries[0]["lifecycle"] = with_id(f.sc.entries[0]["lifecycle"])
        x, cand = f.submit("# Records\nDone.\n")
        result = f.sc.entries[-1]["records"][0]
        f.sc.entries[-1]["records"][0] = with_id({**result, "actor": case.f.human(), "actor_class": "HUMAN"})
        f.review(x, cand, "PASS")
        support = f.sc.derive()
        self.assertEqual(integration_codes(cand, support, {"envelope": {"task_id": "task-1"}}), set())
        frame = integration_frame(cand, support)
        self.assertEqual(frame.x.id, x)
        self.assertTrue(gated({"candidates": [cand]}, [], support, frame), "no item claim: still gated (R108)")
        self.assertFalse(gated({"candidates": []}, [], support, None), "the candidate triggers this gate")
        self.assertFalse(gated({"candidates": [cand], "claims": [f.item().obligation.id]}, [], support, frame),
                         "L7e: an item claim lifts it (R108)")
        # claiming the producing task's item obligation (R99), of which X is the pending candidate (R98, L7d)
        req = case.f.request([], base_position=f.sc.position - 1, base_commit=f.sc.head, candidates=[cand],
                             claims=[f.item().obligation.id])
        req["binding"] = {"human": {"actor": case.f.human(),
                                    "signature": sshsig(case.f.private, request_message(req))}}
        chain = chain_of("demo", f.sc.entries, f.sc.objects)
        adm = l4b._bare_admission(f.sc.trees.__getitem__)
        adm._key, adm.incarnation_id = SimpleNamespace(key_id="ed25519:test"), "i"  # the claim's trial entry (§8.3 step 7)
        reasons, refused, _, auth, _, _, _ = adm.validate(req, chain, list(chain.entries))
        self.assertTrue(auth.ok, "the real request authentication passed")
        self.assertEqual(refused, [])
        self.assertEqual(reasons, set(), "L7e: the integration gate no longer refuses it, and nothing else does")

    def test_a_declared_rebase_is_not_an_integration_candidate_until_l7(self) -> None:
        f = self.fixture(l4b.StepTwoOnAScenario)
        rec = f.review()
        self.assertIsNone(f.code(rec), "L4b admits this valid rebase declaration")
        f.sc.admit(rec)
        support = f.sc.derive()
        self.assertIsNotNone(transformation_of(support.s, rec["frame"]["transformation"]))
        self.assertEqual(integration_frame(f.spec.commit, support), "REF_TRANSFORMATION")
        self.assertEqual(integration_codes(f.spec.commit, support, None), {"REF_TRANSFORMATION"})

    def test_an_adopting_rebase_frame_is_unsupported_until_a12(self) -> None:
        f = self.fixture(l4b.StepTwoOnAScenario)
        cand = f.sc.add_tree(Tree({**f.sc.trees[f.h], "u.md": Entry("100644", b"3\n")}))
        x = transformation_id(f.h, cand, [l4b.ELEMENT])
        result = record("TASK_RESULT", target={"task": "task-a", "candidate": cand, "transformation": x,
                                               "base": f.h, "adopts": [l4b.ELEMENT]},
                        outcome="COMPLETE", actor=agent("maker"), actor_class="AGENT", frame={"transformation": x})
        result["binding"] = fresh(agent("maker"), "task-a")
        f.sc.admit(with_id(result))
        head = f.sc.absorb({"w.md": "7\n"})
        spec = icommit_spec(transformation_of(f.sc.derive().s, x), head, f.sc.trees.__getitem__, l4b.M, "demo")
        self.assertEqual(spec.branch, "merge")
        f.sc.trees[spec.commit] = spec.tree
        rec = judgment("REVIEW", {"transformation": x}, "PASS", actor=agent("reviewer"), actor_class="AGENT",
                       frame={"transformation": transformation_id(head, spec.commit, [l4b.ELEMENT]), "base": head,
                              "candidate": spec.commit, "adopts": [l4b.ELEMENT], "rebases": x})
        self.assertEqual(f.code(rec), "SCHEMA_UNSUPPORTED")

    def test_an_adopting_integration_is_unsupported_at_admission(self) -> None:
        case = self.fixture(step4c.AdmissionRequests)
        f = case.f
        req = f.request([], base_position=len(f.entries()) - 1, candidates=[f.baseline],
                        adopted_deltas=[l4b.ELEMENT])
        req["binding"] = {"human": {"actor": f.human(), "signature": sshsig(f.private, request_message(req))}}
        decision = f.admit(req)
        self.assertEqual((decision.decision, decision.reasons, decision.admitted),
                         ("REJECT", ("SCHEMA_UNSUPPORTED",), ()))
        self.assertIsNone(f.entries()[-1].entry["admission"].get("integrates"))

    def test_an_unmoved_frame_is_not_a_rebase_at_admission(self) -> None:
        case = self.fixture(l4b.RebaseAtAdmission)
        rec = case.framed(case.frame(transformation=case.x, base=case.f.baseline, candidate=case.cand))
        self.assertEqual(case.codes([case.result, rec], rec["id"]), ("REF_TRANSFORMATION",))

    def test_a_non_sha1_merge_has_no_spec_and_its_rebase_is_refused(self) -> None:
        f = self.fixture(l4b.StepTwoOnAScenario)
        head = "f" * 64
        f.sc.trees[head] = f.sc.trees[f.h]
        f.sc.entries.append(admission_body(f.sc.position, f.h, head))
        x = transformation_of(f.sc.derive().s, f.x)
        self.assertIsNone(icommit_spec(x, head, f.sc.trees.__getitem__, l4b.M, "demo"))
        rec = f.review(base=head, transformation=transformation_id(head, f.spec.commit))
        self.assertEqual(f.code(rec), "REF_TRANSFORMATION")
        # R42 restricts the merge branch, preserving the empty and unmoved branches.
        empty = Transformation("sha256:" + "1" * 64, head, head, ())
        self.assertEqual(icommit_spec(empty, head, f.sc.trees.__getitem__, l4b.M, "demo").branch, "empty")
        cand = "e" * 64
        f.sc.trees[cand] = f.sc.trees[f.c]
        unmoved = Transformation("sha256:" + "2" * 64, head, cand, ())
        self.assertEqual(icommit_spec(unmoved, head, f.sc.trees.__getitem__, l4b.M, "demo").branch, "unmoved")
        self.assertIsNone(icommit_spec(unmoved, f.h, f.sc.trees.__getitem__, l4b.M, "demo"))

    def test_head_moved_has_no_emitter(self) -> None:
        """SD-162: source scan, allowing only the inert refusal-code vocabulary declaration."""
        root = Path(__file__).resolve().parents[2] / "src" / "ssds"
        occurrences = []
        for path in root.rglob("*.py"):
            module = ast.parse(path.read_text())
            for node in ast.walk(module):
                if isinstance(node, ast.Constant) and node.value == "HEAD_MOVED":
                    declarations = [n for n in module.body if isinstance(n, ast.Assign)
                                    and any(isinstance(t, ast.Name) and t.id == "REASONS" for t in n.targets)]
                    vocabulary = path.relative_to(root).as_posix() == "admission/checks.py" and any(
                        node in ast.walk(n.value) for n in declarations)
                    self.assertTrue(vocabulary, f"HEAD_MOVED emitter/reference at {path}:{node.lineno}")
                    occurrences.append(path)
        self.assertEqual(len(occurrences), 1, "only the closed vocabulary retains HEAD_MOVED")

    def test_end_seven_is_inert_for_a_pending_candidate(self) -> None:
        f = Flow()
        x, _ = f.submit("# Records\nDone.\n")
        f.sc.absorb({"design.md": "# Design\nUnrelated.\n"})
        item = f.item()
        self.assertEqual(item.pending.transformation, x)
        self.assertIsNone(item.candidate_end)
        # End 7 has no implemented branch until A12. Adoption integration refusal
        # above is the real boundary; R32 still admits a result's own A (see report).
        from ssds.derivation.items import ItemObligation
        import inspect
        ends = ast.parse(inspect.getsource(ItemObligation).strip())
        self.assertFalse(any(isinstance(n, ast.Constant) and isinstance(n.value, str)
                             and n.value.startswith("7 ") for n in ast.walk(ends)))


class ProducerBriefs(unittest.TestCase):
    def issued_brief(self, f, task_id="task-producer") -> bytes:
        sc, o = f.sc, f.item().obligation
        chain = chain_of("demo", sc.entries, sc.objects)
        held = SimpleNamespace(head=sc.position - 1, head_digest="sha256:" + "e" * 64)
        task = Task(task_id, o.id, o.kind, o.holder, f.w().contract_revision(o))
        return brief_for(chain, sc.trees.__getitem__, held, task, "HARNESS", lambda source, path: None)

    def test_every_implementer_kind_names_the_issued_task(self) -> None:
        for kind in ("IMPLEMENT", "REPAIR", "MIGRATE", "AUTHOR", "DOCUMENT"):
            with self.subTest(kind=kind):
                from ._scenario import Scenario
                from .test_lint import FILES, MANIFEST
                from .test_routes import document_item
                f = Flow()
                text = document_item(3).replace('kind = "DOCUMENT"', f'kind = "{kind}"')
                if kind == "AUTHOR":
                    text = text.replace("[contract]", 'authority = "D3"\n[contract]', 1)
                f.sc = Scenario(MANIFEST, {**FILES, "plans/work.md": text})
                f.accept_plan()
                brief = self.issued_brief(f).decode()
                self.assertEqual(brief.count("SSDS-Envelope: <id>"), 1, "C25 (a) as accepted (R53)")
                self.assertNotIn("task-producer", brief.split("SSDS-Envelope:")[1].split("\n")[0],
                                 "the identity is the producer's to name, never interpolated")

    def test_drift_re_dispatch_names_its_new_task(self) -> None:
        f = Flow()
        x, cand = f.submit("# Records\nDone.\n")
        f.review(x, cand, "PASS")
        f.integrate(x, cand)
        f.sc.absorb({"records.md": "# Records\nSomeone else.\n"})
        self.assertTrue(f.item().moved)
        self.assertEqual(f.route(), "re-dispatch")
        self.assertIn("SSDS-Envelope: <id>", self.issued_brief(f, "task-drift").decode())

    def test_a_review_brief_carries_no_producer_convention(self) -> None:
        f = Flow()
        x, _ = f.submit("# Records\nDone.\n")
        w = f.w()
        (o,) = [o for o in w.of_kind("REVIEW") if o.target.get("transformation") == x]
        r = Renderer(w, {"label": "QUALIFIED", "position": w.s.n, "digest": "sha256:" + "e" * 64},
                     lambda source, path: None, {"task_id": "task-reviewer", "route": "HARNESS"})
        self.assertNotIn("SSDS-Envelope:", r.brief(o).text)
        self.assertNotIn("SSDS-Envelope:", renderer(w).brief(o).text)

    def test_the_trailer_line_is_covered_by_the_signed_envelope(self) -> None:
        fixture = step8a.Fixture()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        brief = self.issued_brief(Flow())
        old_brief = b"\n".join(line for line in brief.split(b"\n") if b"SSDS-Envelope:" not in line)
        args = dict(task_id="task-producer", obligation_id="obligation", role="IMPLEMENTER", contract_revision={},
                    governs={}, route="MANUAL", issued_at_position=0)
        issued = fixture.issuer.issue(**args, brief=brief)
        old = fixture.issuer.issue(**args, brief=old_brief)
        self.assertEqual(issued.envelope["brief"], brief_digest(brief))
        self.assertNotEqual(issued.envelope["brief"], old.envelope["brief"])
        self.assertNotEqual(envelope_digest(issued.envelope), envelope_digest(old.envelope))
        self.assertNotEqual(issued.signature, old.signature)
        fixture.issuer._key.public_key().verify(bytes.fromhex(issued.signature), envelope_message(issued.envelope))


if __name__ == "__main__":
    unittest.main()
