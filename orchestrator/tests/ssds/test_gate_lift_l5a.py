"""Gate-lift plan L5a, the derivation side: frame evidence routes (plan §4.7, R57, R58, R59; the integration design
I7; SD-70 lifted for frames of pending candidates by SD-167).

* R57: a pending candidate's frame derives its evidence routes, each addressed by ``frame: id(Y)``; the admitted
  state's own routes carry no ``frame`` member and are unchanged.
* R58: the population is the frame's subjects' required evidence and the candidate's current contract's evidence,
  by the claims its specification ``EVIDENCES``; an ended candidate's frame derives none.
* R59 / I5: ``Y`` is ``X`` on the unmoved and empty branches and ``X'_{B_n}`` on the merge branch, and the frame's
  commit is the one a run executes on.

Expected values come from the texts cited, never from the code under test. The frame records' own tests (a frame
realization's admission, its assessment's judges, ``RERUN`` on the frame's commit, roles of execution entries) need
L5c's Admission of frame records and are L5c's.
"""

from __future__ import annotations

import unittest

from ssds.ledger.read import transformation_id

from ._scenario import Scenario
from .test_gate_lift_l4d import EvidenceFlow
from .test_lint import FILES, MANIFEST, item_block, plan_text

EVIDENCING = dict(FILES)  # test_lint's specification `EVIDENCES` src (R72)
NO_CLAIM = {**FILES, "specs/conv.toml": FILES["specs/conv.toml"].replace("# ssds:rel EVIDENCES src\n", "")}


class ContractEvidenceFlow(EvidenceFlow):
    """An IMPLEMENT item whose contract requires ``tests.conv`` (by ``ci``), a specification that ``EVIDENCES``
    ``src``; no subject policy requires evidence, so only the contract does (R58's contract population)."""

    def __init__(self, files: dict[str, str] | None = None) -> None:
        self.sc = Scenario(MANIFEST, {**(files or EVIDENCING), "plans/work.md": plan_text(item_block(write_scope='["src/"]'))})
        self.accept_plan()
        self.counter = 0


def evidence(w, kind: str = "REALIZE") -> list:
    return [o for o in w.obligations if o.kind == kind]


class FrameRoutes(unittest.TestCase):
    def test_the_admitted_state_derives_no_frame_route_without_a_pending_candidate(self) -> None:
        """R57: nothing is addressed to a frame where no candidate is pending; no subject requires evidence here."""

        f = ContractEvidenceFlow()
        self.assertEqual(evidence(f.w()), [])

    def test_a_pending_candidate_s_contract_evidence_is_realized_in_its_frame(self) -> None:
        """R57, R58: the contract's specification ``tests.conv`` evidences ``src``, so its token is required in the
        frame; the route is addressed to ``id(Y)`` (here ``X``, the unmoved branch, I5) and names the frame's
        revisions of the specification and of the claim (the candidate's ``src``)."""

        f = ContractEvidenceFlow()
        x, cand = f.submit_src("def step():\n    return 2\n")
        w = f.w()
        (o,) = evidence(w)
        token = w.s.evidence.token("src", "tests.conv")
        self.assertEqual(o.target, {"obligation": token, "frame": x})
        view = f.sc.view(cand)
        self.assertEqual(o.params, {"spec": {"unit": "tests.conv", "rev": view.rev("tests.conv")},
                                    "claim": [{"unit": "src", "rev": view.rev("src")}]})
        self.assertNotEqual(view.rev("src"), f.sc.rev("src"), "the claim is the candidate's revision, not the head's")

    def test_a_specification_evidencing_no_claim_gives_no_route(self) -> None:
        """R58, R72: no claim, no token, so no ready ``REALIZE`` whose assessment Admission must refuse (R72's lint
        finding makes such an item not issuable; that half is the conformance side's)."""

        f = ContractEvidenceFlow(files=NO_CLAIM)
        self.assertNotEqual(f.w().s.plans.item_lint("plan.work.item"), (), "R72's finding")
        self.assertEqual(evidence(f.w()), [])

    def test_an_ended_candidate_s_frame_derives_none(self) -> None:
        """R58, I1: frame evidence only for a pending candidate; a non-COMPLETE result ends X (end 4)."""

        f = ContractEvidenceFlow()
        f.submit_src("def step():\n    return 2\n")
        self.assertEqual(len(evidence(f.w())), 1)
        f.submit_src("def step():\n    return 3\n")  # the next iteration's candidate is the pending one
        (o,) = evidence(f.w())
        self.assertEqual(o.target["frame"], f.item().pending.transformation)

    def test_after_an_unrelated_head_move_the_frame_is_the_rebase(self) -> None:
        """I5, R57, R59: at a moved head the merge branch's ``Y`` is ``X'_{B_n} = id(B_n, icommit(X, B_n))``, so the
        route is addressed to it, not to ``X``."""

        from ssds.derivation import icommit_spec
        from ssds.derivation.frames import transformation_of

        f = ContractEvidenceFlow()
        x, _ = f.submit_src("def step():\n    return 2\n")
        f.sc.absorb({"design.md": "# Design\nunrelated\n"})
        w = f.w()
        spec = icommit_spec(transformation_of(w.s, x), f.sc.head, w.s.h.trees, w.s.h.manifest_path, w.s.h.ledger_id)
        self.assertEqual(spec.branch, "merge")
        (o,) = evidence(w)
        self.assertEqual(o.target["frame"], transformation_id(f.sc.head, spec.commit))
        self.assertNotEqual(o.target["frame"], x)

    def test_admitted_routes_are_the_admitted_state_s_alone(self) -> None:
        """R57: every route with no ``frame`` member is the admitted state's own derivation (identities unchanged)."""

        f = ContractEvidenceFlow()
        f.submit_src("def step():\n    return 2\n")
        w = f.w()
        admitted = [o for o in w.obligations if o.kind in ("REALIZE", "ASSESS", "RERUN", "READING")
                    and "frame" not in o.target]
        self.assertEqual(admitted, w._evidence_routes(None, None, f.sc.head, ()))


if __name__ == "__main__":
    unittest.main()
