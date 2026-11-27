"""PG12-Q step 2, slice 1 (L9g.2Q build; governing SSDP 7.2.1): group 7's frame merge, roles, prospective
acceptance and structural-only cases at their real owners.

Detail: ``workplans/active/SSDS-8.0-G2-L9G-2-ACCOUNT-DRAFT.md`` §5.1-§5.10 and
``SSDS-8.0-G2-L9G-2-ACCOUNT-TABLES/Q07-Q16-CORE-AND-RP.md`` §A-§B; parent L9g detailing R8 (the PG12-Q table and step 2's
rules). Every history below is built through the real owners on signed scratch ledgers below TMPDIR: the Dispatcher's
issue key, Admission (records, lifecycle and integrating requests), its publisher and the absorption of a real foreign
commit. Nothing is seeded, no ledger entry is fabricated, no predicate is replaced and no obligation is hand-built. No
real ledger, SSDS home or governed product repository is touched (F1).

Expected values are literal data citing their owner: ``qualification/ssds80/models/cases_s5_7.py`` (the S5 catalogue §7
cases), Manual §7.2-§7.6, §18.2/§18.5 and §19.5, catalogue §1.6/§7.3-§7.5, the integration design I1/I6 (R98) and the
PG §4 441cf5c N8 row, never the code under test. Where a cell pins today's observed behaviour rather than an owner's
expected value, its docstring says so.

Fixtures: **F-MERGE** is ``MergeCarrier`` below, the signed ``/2`` carrier of ``test_gate_lift_l8i_integration``
(``SignedCarrier``) with a real foreign commit pushed to the product's integration ref between submission and
integration and absorbed by the publisher's procedure when Admission decides the integrating request (the pattern of
``test_gate_lift_l7f::OneRequest::test_the_merge_branch``), so Admission's frame trial computes ``Y`` by the ``icommit``
merge. **F-COND** is ``test_phase_g_7bi_conditions.fixture()`` (the ``/4`` ``CutoverFixture`` with its ``Premises``
helpers). Q10's ledger is a signed ``RequestFixture`` over ``test_phase_g_step2b``'s ``DOC`` manifest.
"""

from __future__ import annotations

import functools
import json
import unittest
from contextlib import contextmanager
from dataclasses import replace
from pathlib import Path
from unittest import mock

from ssds.admission.engine import Admission, BoundaryRefused, integration_frame, shadow_boundary
from ssds.admission.genesis import admit_genesis, prepare_genesis
from ssds.admission.request import EntryInvalid, request_id, request_message
from ssds.content import Entry, merge_text
from ssds.content.structure import decl_to_json
from ssds.content.git import read_tree
from ssds.derivation import F, Support, Workflow, cutover, derive, icommit_spec, queries, transformation_of
from ssds.derivation.frames import frame_at, frame_of
from ssds.derivation.s3 import Consequences
from ssds.derivation.workflow import INVESTIGATOR
from ssds.derivation.state import Policy
from ssds.ledger.read import (human_key_id, read_chain, record_violations, transformation_id, verify_chain,
                              with_id)

from . import test_assessment as assessment
from . import test_gate_lift_l8i_integration as l8i
from . import test_gate_lift_l8k_subject_transition as l8k_subject
from . import test_ledger
from . import test_phase_f_step9d_iii as f9d
from . import test_phase_f_step10b
from . import test_phase_g_step2a as step2a
from . import test_phase_g_step2b as step2b
from . import test_phase_g_step2c as step2c
from . import test_s3
from . import test_phase_g_step4 as step4
from . import test_phase_g_step8b as step8b
from . import test_phase_g_step8c_ii as step8c_ii
from ._cutover_fixture import CutoverFixture
from . import test_phase_f_step4c as structure_fixture
from ._fixtures import absorption_body, chain_of, commit, git, human_key, manifest, record, sshsig, tree
from ._scenario import HUMAN_B, Scenario, attested, content, judgment
from .test_admission_genesis import GenesisFixture
from .test_admission_requests import RequestFixture, finding
from .test_gate_lift_l7d import INTEGRATION_REF
from .test_phase_g_7a_schema import LEGACY, NATIVE
from .test_phase_g_7bi_conditions import fixture
from .test_briefs import renderer
from .test_phase_g_step2b import DOC, FILES as DOC_FILES
from .test_support import TWO

MANIFEST = ".ssds/manifest.toml"
#: Q02: two top-level units over disjoint heading spans of one file, so a foreign change to one span is no move of the
#: other (I1 end 3 is a head move of a unit of ``Δ_F(X)``: a both-sides change inside one unit ends ``X`` first)
LINES = """
[[unit]]
id = "lines.one"
kind = "D3"
scope = [{ file = "lines.md", heading = ["One"] }]
[[unit]]
id = "lines.two"
kind = "D3"
scope = [{ file = "lines.md", heading = ["Two"] }]
"""
#: Q05: unit ``u``'s scope written one term per line, so two sides' added terms merge as text (test_frames' fixture)
U_ONE = '    scope = [{ file = "pkg/sub/u.py" }]\n'
U_MULTI = '    scope = [\n      { file = "pkg/sub/u.py" },\n    ]\n'
U_HEAD = '    scope = [\n      { file = "pkg/sub/u.py" },\n      { prefix = "pkg/sub/h/" },\n    ]\n'
U_CANDIDATE = '    scope = [\n      { prefix = "pkg/sub/c/" },\n      { file = "pkg/sub/u.py" },\n    ]\n'


class MergeCarrier(l8i.SignedCarrier):
    """F-MERGE. The base adds test_frames' ``B`` under ``pkg/`` (``a.py``, the binary ``bin``, ``m.toml``), the
    heading-split ``lines.md`` and a one-term-per-line scope for ``u``; the item's write scope adds ``lines.two``."""

    AUTHOR_SCOPE = '["ssds.manifest","s1","design","lines.two"]'
    BLOCK = l8i.author_block("work", scope=AUTHOR_SCOPE)
    INITIAL = l8i.NESTED.replace(U_ONE, U_MULTI) + LINES
    EXTRA_FILES = {**structure_fixture.NESTED_FILES, "pkg/a.py": "x\ny\n", "pkg/bin": "\x001", "pkg/m.toml": "k=1\n",
                   "lines.md": "# One\nx\n# Two\ny\n"}

    def setUp(self):
        super().setUp()
        self.assertIn(U_MULTI, (self.product / MANIFEST).read_text())
        self.assertEqual(read_tree(self.product, self.head())["pkg/bin"], Entry("100644", b"\x001"))

    def push_foreign(self, files: dict[str, str]) -> str:
        """A foreign commit on the head pushed to the integration ref, for the publisher's procedure to absorb (§22.3:
        anything else is an absorption of L). The working checkout is returned to the ledger's head."""

        head = self.head()
        git(self.product, "checkout", "-q", "--detach", head)
        for path, text in files.items():
            (self.product / path).parent.mkdir(parents=True, exist_ok=True)
            (self.product / path).write_text(text)
        moved = commit(self.product, "a foreign push")
        git(self.product, "checkout", "-q", "--detach", head)
        git(self.product, "update-ref", INTEGRATION_REF, moved)
        self.assertNotEqual(moved, head)
        return moved

    def submitted(self, files: dict[str, str]) -> str:
        """The item's AUTHOR result for ``files`` admitted (its frame existing, conformance clean), then reviewed; the
        integration due. Returns the head it was submitted on."""

        self.prepare_candidate("item", files)
        self.review()
        self.assertTrue(self.due().due, self.due())
        return self.head()

    def integrate_after(self, foreign: dict[str, str], records=()):
        """The Dispatcher's integrating request (built at the head it read) decided by a composed Admission after a
        foreign commit lands on the ref; returns ``(decision, moved)``."""

        req = self.integrating_request()
        if records:
            req["records"] = list(records)
            req["binding"] = self.task.binding(req)
        moved = self.push_foreign(foreign)
        return self.composed(set_ref=False).admit(req), moved

    def assert_merged(self, base: str, foreign: dict[str, str], changes: dict[str, bytes]):
        """ACCEPT on the merge branch: ``integrates == id(Y)``, ``Y = X'_{B_n}``, the published tree equal to the base
        tree with exactly ``changes`` and the foreign paths, and ``X``'s frame merged with no conflict."""

        before = self.state()
        mode, tenure = before.mode_spec("s1"), before.tenure("s1")
        got, moved = self.integrate_after(foreign)
        self.assertEqual((got.decision, got.reasons), ("ACCEPT", ()), got)
        section = self.last().entry["admission"]
        s = self.state()
        x = transformation_of(s, self.x)
        spec = icommit_spec(x, moved, self.trees, MANIFEST, "demo")
        self.assertEqual(spec.branch, "merge")
        y = transformation_id(moved, spec.commit)
        self.assertEqual((section["base_commit"], section["admitted_commit"], section["integrates"]),
                         (moved, spec.commit, y))
        self.assertEqual(s.h.rebased(y, s.n), self.x, "Y = X'_{B_n}, read back from its entry")
        self.assertEqual(self.ref(), section["admitted_commit"], "the publisher's compare-and-swap landed")
        published = read_tree(self.product, self.ref())
        expected = read_tree(self.product, base).replace(
            {**{path: text.encode() for path, text in foreign.items()}, **changes})
        self.assertEqual(published, expected, "the whole published tree: every path, entry mode and bytes")
        frame = frame_of(s, x)  # X's frame, fixed at k - 1: the absorbed head its integration merged onto
        self.assertEqual((frame.conflict, frame.merged), (None, published))
        self.assertEqual((s.mode_spec("s1"), s.tenure("s1")), (mode, tenure), "an ordinary integration: no mode move")
        return got

    def assert_no_frame_refusal(self, foreign: dict[str, str]):
        """Q03-Q05: the frame trial finds no frame. REJECT with ``STRUCT_MERGE_CONFLICT`` (§7.4: no frame, so nothing
        integrates) and ``OBLIGATION_PREDICATE_UNMET`` (I1 end 3a latched at the absorption, so ``X`` is no longer the
        claimed obligation's pending candidate: the integration design I6 (3), R98); ``integrates`` null; nothing
        published (the ref and head stay at the absorbed foreign commit); no mode or tenure change; only the request's
        never-lost report salvaged."""

        before = self.state()
        mode, tenure = before.mode_spec("s1"), before.tenure("s1")
        count = len(self.entries())
        report = self.bind(finding(units=("s1",), note="pg12q never-lost report"), self.task)
        got, moved = self.integrate_after(foreign, records=[report])
        self.assertEqual((got.decision, set(got.reasons)),
                         ("REJECT", {"STRUCT_MERGE_CONFLICT", "OBLIGATION_PREDICATE_UNMET"}), got)
        self.assertEqual(tuple(got.admitted), (report["id"],), "only the never-lost report is salvaged")
        kinds = [e.entry["entry_kind"] for e in self.entries()[count:]]
        self.assertEqual(kinds, ["ABSORPTION", "ADMISSION"], "the foreign push absorbed, then the refusal entry")
        self.assertIsNone(self.last().entry["admission"]["integrates"])
        self.assertEqual((self.ref(), self.head()), (moved, moved), "nothing published")
        s = self.state()
        self.assertEqual((s.mode_spec("s1"), s.tenure("s1")), (mode, tenure))
        self.assertEqual(self.w().items.of(self.o.id).candidate_end[0], "3a no frame (conflict)")
        self.assertNotIn(self.task.envelope["task_id"], s.integrated)
        frame = frame_of(s, transformation_of(s, self.x))
        self.assertIsNone(frame.merged)
        return frame


class FrameMerge(MergeCarrier):
    """Q01-Q05: the pinned merge (``cases_s5_7.py`` merge cases; Manual §7.2, §7.4) at Admission's frame trial."""

    def test_one_side_change_at_admission(self):
        """Q01 step B; cases_s5_7.py one_side_change: the changed side wins, every other entry unchanged; no conflict.
        The foreign commit touches an unrelated path so the merge branch is taken."""

        base = self.submitted({"pkg/a.py": "x\nY\n"})
        self.assert_merged(base, {"notes.md": "# Notes\nforeign\n"}, {"pkg/a.py": b"x\nY\n"})
        published = read_tree(self.product, self.ref())
        self.assertEqual({p: published[p] for p in ("pkg/a.py", "pkg/bin", "pkg/m.toml")},
                         {"pkg/a.py": Entry("100644", b"x\nY\n"), "pkg/bin": Entry("100644", b"\x001"),
                          "pkg/m.toml": Entry("100644", b"k=1\n")}, "test_frames' tightened step-A tree, under pkg/")

    def test_disjoint_lines_merge_at_admission(self):
        """Q02 step B; cases_s5_7.py disjoint_lines_merge: the foreign commit changes line 1 and the candidate line 2
        (each line in its own heading-span unit); ACCEPT, the published file holds both changes, every other entry
        unchanged."""

        base = self.submitted({"lines.md": "# One\nx\n# Two\nY\n"})
        self.assert_merged(base, {"lines.md": "# One\nX\n# Two\ny\n"}, {"lines.md": b"# One\nX\n# Two\nY\n"})

    def test_disjoint_lines_in_one_unit_end_by_own_unit_move(self):
        """Q02 companion, an observed pin (not an owner's merge expectation): the Account's literal construction, the
        foreign commit and the candidate changing different lines of ``pkg/a.py``, both inside unit ``s1``. Real
        Admission never reaches the merge: the head moved an own unit of ``X`` (I1 end 3, ``Frame.own_unit_moved``),
        so ``X`` ends and the request is refused. Reported to the L9g.2Q detail owner as an Account construction
        finding."""

        self.submitted({"pkg/a.py": "x\nY\n"})
        got, moved = self.integrate_after({"pkg/a.py": "X\ny\n"})
        self.assertEqual((got.decision, set(got.reasons)),
                         ("REJECT", {"OBLIGATION_PREDICATE_UNMET", "STALE_RETAINED"}), got)
        self.assertEqual(self.w().items.of(self.o.id).candidate_end[0], "3 own-unit move")
        self.assertIsNone(self.last().entry["admission"]["integrates"])
        self.assertEqual(self.ref(), moved)
        frame = frame_of(self.state(), transformation_of(self.state(), self.x))
        self.assertEqual((frame.conflict, frame.merged["pkg/a.py"]), (None, Entry("100644", b"X\nY\n")),
                         "the merge itself is clean")
        self.assertIn("s1", frame.own_unit_moved)

    def test_overlapping_hunk_conflict_at_admission(self):
        """Q03; cases_s5_7.py overlapping_hunk_conflict (True: no frame, K3); Manual §7.4. The derivation half stays
        ``test_frames::Merge::test_overlapping_hunk_conflict``."""

        self.submitted({"pkg/a.py": "x\nY2\n"})
        frame = self.assert_no_frame_refusal({"pkg/a.py": "x\nY1\n"})
        self.assertEqual(frame.conflict, "pkg/a.py: overlapping hunks")

    def test_binary_both_sides_conflict_at_admission(self):
        """Q04 step B; cases_s5_7.py binary_both_sides_conflict (True); Manual §7.2: binary content changed on both
        sides is a conflict."""

        self.submitted({"pkg/bin": "\x003"})
        frame = self.assert_no_frame_refusal({"pkg/bin": "\x002"})
        self.assertIsNotNone(frame.conflict)
        self.assertTrue(frame.conflict.startswith("pkg/bin:"), frame.conflict)

    def test_declaration_key_conflict_at_admission(self):
        """Q05; cases_s5_7.py declaration_key_conflict (True); Manual §7.2: unit ``u``'s scope changed to different
        values on both sides (the foreign commit adds ``pkg/sub/h/``, the candidate ``pkg/sub/c/``) is a conflict even
        though the manifest's lines merge as text."""

        text = (self.product / MANIFEST).read_text()
        head, candidate = text.replace(U_MULTI, U_HEAD), text.replace(U_MULTI, U_CANDIDATE)
        self.assertNotEqual(head, text)
        self.assertNotEqual(candidate, text)
        self.assertIsNotNone(merge_text(text.encode(), head.encode(), candidate.encode()),
                             "the manifest's lines merge cleanly, so the negative is the key rule")
        self.submitted({MANIFEST: candidate})
        frame = self.assert_no_frame_refusal({MANIFEST: head})
        self.assertIn("declaration key ('u', 'scope')", frame.conflict)


class FrameRoles(MergeCarrier):
    def test_roles_at_admission(self):
        """Q06; cases_s5_7.py roles; catalogue §7.3-§7.5: the role reader of the pending frame of the TASK_RESULT that
        Admission admitted (no foreign commit, no seeded post-decision state): ``u`` before, ``u`` after, the unchanged
        ``design`` and a foreign digest. ``test_frames::Roles::test_roles`` stays prior derivation evidence."""

        u_before = self.derive().s.view.rev("u")
        self.prepare_candidate("item", {"pkg/sub/u.py": "u = 2\n"})
        s = self.derive().s
        self.assertNotIn(self.task.envelope["task_id"], s.integrated, "the frame is pending")
        frame = frame_of(s, transformation_of(s, self.x))
        self.assertEqual(frame.n, s.n)
        u_after = frame.view.rev("u")
        self.assertNotEqual(u_after, u_before)
        self.assertNotIn("design", frame.changed)
        self.assertEqual((frame.role("u", u_before), frame.role("u", u_after),
                          frame.role("design", s.view.rev("design")), frame.role("u", "sha256:" + "9" * 64)),
                         ("before-image", "output", "context", "never"))


class Prospective(unittest.TestCase):
    """Q07, Q09: a prospective acceptance at actual cutover integration (Manual §7.6, §19.5 condition 3; R12)."""

    def test_later_iteration_acceptance_at_admission(self):
        """Q07 (Account §5.7; table §A rows Q07-1..3); cases_s5_7.py later_iteration_needs_its_own_acceptance (False):
        the same item obligation, two enactments, the same structure. e1's prospective acceptance j1 does not count for
        e2's integration; e2's own j2 does and binds, while j1 does not. Same requester is not same enactment."""

        with fixture() as f:
            # E1, E2: e1 of the item records its cutover and frame acceptance j1
            f.proposal()
            f.prepare("item", {"pkg/a.py": "a = 1\n", "design.md": "# Design\n\nIteration one.\n"})
            f.cutover()
            j1 = f.acceptance("s1", frame=f.frame())
            p1 = f.last().position
            f.review()
            e1 = f.saved_carrier()
            x1, t1, o1 = e1[4], e1[2].envelope["task_id"], e1[1].id
            # E3: an ordinary foreign integration of design.md latches e1's conflict end
            f.prepare("concurrent", {"design.md": "# Design\n\nForeign head.\n"})
            f.review()
            f.publish_change()
            f.restore_carrier(e1)
            ended = f.w().items.of(o1)
            # E4: e2 of the same obligation, through the slots-complete path (frame exists, conformance clean)
            f.prepare("item", {"pkg/a.py": "a = 1\n"})
            f.cutover()
            f.review()
            with self.subTest(step="premise"):
                self.assertEqual(ended.candidate_end[0], "3a no frame (conflict)")
                self.assertIsNone(ended.pending)
                item = f.w().items.of(f.o.id)
                self.assertEqual(f.o.id, o1, "e2 resolves e1's obligation by unit")
                self.assertEqual(item.iterations, 2)
                self.assertNotEqual(f.task.envelope["task_id"], t1, "a new task: a new enactment")
                self.assertEqual(item.pending.task, f.task.envelope["task_id"])
                frame = f.frame()
                self.assertEqual(j1["target"], {"subject": "s1", "scope_id": frame.view.scope_id("s1"),
                                                "rev": frame.view.rev("s1")}, "j1 judged the triple e2 integrates")
                s = f.state()
                self.assertEqual(frame_at(s.h, p1, transformation_of(s, x1), t1).structure_delta,
                                 frame.structure_delta, "the same proposed structure: only the enactment differs")
                self.assertEqual(s.mode_spec("s1"), LEGACY)
            with self.subTest(step="e1_only"):
                self.assertEqual((f.one().missing, f.one().acceptance), ((3,), None))
                prior = f.state().tenure("s1")
                a = f.composed()
                ref = f.ref()
                got = a.admit(f.integrating_request())
                self.assertEqual((got.decision, set(got.reasons)), ("REJECT", {"ENACTMENT_CUTOVER"}), got)
                self.assertIsNone(f.last().entry["admission"]["integrates"])
                self.assertEqual((f.state().mode_spec("s1"), f.state().tenure("s1"), f.ref()), (LEGACY, prior, ref))
                self.assertNotIn(j1["id"], f.derive().acceptances("s1"))
            with self.subTest(step="e2_own"):
                j2 = f.acceptance("s1", frame=f.frame())
                self.assertEqual(f.one().missing, ())
                k = f.publish_change()
                d = f.derive()
                self.assertEqual((d.s.mode_spec("s1"), d.s.tenure("s1")), (NATIVE, k))
                self.assertTrue(d.binds_tenure(j2["id"], "s1", k))
                self.assertFalse(d.binds_tenure(j1["id"], "s1", k))
                self.assertEqual(d.acceptances("s1"), [j2["id"]])

    def test_changed_structure_acceptance_at_admission(self):
        """Q09 (Account §5.9); cases_s5_7.py structure_changed_does_not_count (False); Manual §7.6, R12: the same
        enactment's prospective acceptance j, made in X's frame under structure S, does not count once an ordinary
        admitted change alters a declaration on s1's scope and the rebased Y integrates under S2. The carrier writes
        ``design.md`` only (s1's bytes unchanged, so condition 2 holds without an equivalence and the review's judged
        content is the same in Y); condition 1 is re-supplied on the new triple, so condition 3 alone is missing. The
        clean-rebase control is ``test_phase_g_7bi_integration::Integration::test_t7_t9_changed_rebased_carrier_binds_
        its_original_enactment``; an own acceptance in the rebased frame is the in-test positive control.

        Observed mechanism (stated, not an owner's expected value): the refusal is reached through j's target triple
        (s1's ``scope_id`` and ``rev`` under S2); Y's declaration delta equals X's."""

        before, after = 'scope = [{ prefix = "pkg/" }]', 'scope = [{ prefix = "pkg/" }, { file = "pkg/a.py" }]'
        with fixture() as f:
            f.proposal()
            f.prepare(files={"design.md": "# Design\n\nThe carrier's own change.\n"})
            f.cutover()
            j = f.acceptance("s1", frame=f.frame())
            f.review()
            self.assertEqual(f.one().missing, ())
            saved = f.saved_carrier()
            f.prepare_change("concurrent", before, after)  # an ordinary admitted declaration change on s1's scope
            f.review()
            f.publish_change()
            f.restore_carrier(saved)
            final = integration_frame(f.cand, Support(f.state()))
            self.assertEqual(final.x.rebases, f.x, "the same enactment's rebase Y")
            self.assertIsNotNone(f.w().items.of(f.o.id).pending)
            self.assertNotEqual(j["target"], {"subject": "s1", "scope_id": final.view.scope_id("s1"),
                                              "rev": final.view.rev("s1")})
            self.assertEqual(final.structure_delta, f.frame().structure_delta)
            self.assertEqual(f.one().missing, (1, 3))
            f.proposal()
            self.assertEqual(f.one().missing, (3,))
            prior = f.state().tenure("s1")
            a = f.composed()
            ref = f.ref()
            got = a.admit(f.integrating_request())
            self.assertEqual((got.decision, set(got.reasons)), ("REJECT", {"ENACTMENT_CUTOVER"}), got)
            self.assertIsNone(f.last().entry["admission"]["integrates"])
            d = f.derive()
            self.assertEqual((d.s.mode_spec("s1"), d.s.tenure("s1"), f.ref()), (LEGACY, prior, ref))
            self.assertEqual(d.acceptances("s1"), [])
            j2 = f.acceptance("s1", frame=f.frame())
            self.assertEqual(f.one().missing, ())
            k = f.publish_change(integrates=final.x.id)
            d = f.derive()
            self.assertEqual((d.s.mode_spec("s1"), d.s.tenure("s1")), (NATIVE, k))
            self.assertTrue(d.binds_tenure(j2["id"], "s1", k))
            self.assertFalse(d.binds_tenure(j["id"], "s1", k))
            self.assertEqual(d.acceptances("s1"), [j2["id"]])


def product_ref(f) -> str:
    """The integration ref's value, or ``""`` while no composition has created it."""

    return git(f.product, "for-each-ref", "--format=%(objectname)", INTEGRATION_REF)


class CutoverRecord(unittest.TestCase):
    def test_63ddf91_a_admitted_frame_refused_with_an_eligible_carrier(self):
        """63ddf91 N5 (a) (table §B rows 63a-1, 63a-2); catalogue §19.5: with an admitted, pending, otherwise eligible
        carrier present, a cutover whose only change is an ``ADMITTED`` frame declaration is refused ``ENACTMENT_FRAME``
        and appends nothing; the transformation-frame cutover on the same ledger is then admitted and enacts nothing.
        ``test_phase_g_7a_admission::Window::test_carrier_must_be_admitted_and_frame_must_be_transformation`` stays as
        the two-premise (no admitted result) negative."""

        with fixture() as f:
            f.prepare()
            task = f.task.envelope["task_id"]
            with self.subTest(declaration="ADMITTED"):
                s = f.state()
                self.assertIsNotNone(cutover.carrier(s, {"transformation": f.x}), "an eligible carrier is present")
                self.assertEqual(cutover.records(s, task, "s1"), ())
                self.assertNotIn(task, s.integrated)
                self.assertTrue(f.frame().exists)
                before = (len(f.entries()), s.mode_spec("s1"), s.tenure("s1"), product_ref(f), f.head(),
                          s.of_kind("VIOLATION"))
                with self.assertRaisesRegex(EntryInvalid, r"ENACTMENT_FRAME: a cutover needs an admitted producing "
                                                          r"result in a transformation frame"):
                    f.cutover(f.cutover_record(declaration="ADMITTED"))
                s = f.state()
                self.assertEqual((len(f.entries()), s.mode_spec("s1"), s.tenure("s1"), product_ref(f), f.head(),
                                  s.of_kind("VIOLATION")), before, "no append, no effect")
                self.assertEqual(cutover.records(s, task, "s1"), ())
            with self.subTest(declaration="transformation"):
                previous = f.last().position
                mode, tenure = f.state().mode_spec("s1"), f.state().tenure("s1")
                p = f.cutover()
                self.assertEqual(p, previous + 1)
                s = f.state()
                self.assertEqual(len(cutover.records(s, task, "s1")), 1)
                self.assertEqual((s.mode_spec("s1"), s.tenure("s1")), (mode, tenure), "the record enacts nothing")


NATIVE1 = {"mode": "NATIVE", "ruleset": "ssds-rules/1"}


class StructuralOnlyLedger(RequestFixture):
    """A signed ledger over step 2b's ``DOC`` manifest and files (every subject NATIVE, as ``Scenario`` builds them),
    its genesis through the real writer under the fixture-native premise ``RequestFixture`` lifts."""

    def setUp(self):
        GenesisFixture.setUp(self)
        for gone in ("guide.md", "src/tool.py"):
            (self.product / gone).unlink()
        (self.product / MANIFEST).write_bytes(manifest(DOC))
        for path, text in DOC_FILES.items():
            (self.product / path).write_text(text)
        self.baseline = commit(self.product, "the DOC fixture")
        modes = {"arch": NATIVE1, "impl": NATIVE1, "doc": NATIVE1, "*": NATIVE1}
        with mock.patch("ssds.admission.genesis.SHADOW_MODES", ("LEGACY", "UNGOVERNED", "NATIVE")):
            prepared = prepare_genesis(self.spec(modes=modes), self.home, self.trees)
            self.assertTrue(prepared.valid, prepared.problems)
            admit_genesis(self.home, "demo", sshsig(self.private, prepared.message))
        self.admission = Admission(self.home, "demo", self.trees, product=self.product)

    def built(self):  # the method ``ledger()`` names: one ledger per Q10 subtest, never collected as a test
        pass

    def head(self) -> str:
        return Admission.expected_head(self.entries())

    def derived(self):
        return derive(read_chain(self.home.ledger_repository("demo"), "demo"), self.trees)

    def human_request(self, records):
        req = self.request(list(records), base_position=len(self.entries()) - 1, base_commit=self.head())
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        return req

    def absorb_structural_change(self, before: str, after: str):
        """An admitted acceptance of ``doc``, then a foreign commit changing only the manifest, absorbed by Admission
        deciding a human's signed request at the observed head. Returns ``(support, absorption digest, prior, after)``,
        the last two being ``doc``'s revision, triple, ``ACC``, the acceptance's currency and the routing of ``doc.a``."""

        support = self.derived()
        self.assertTrue(support.ok("doc"), "the fixture is well formed before the change")
        triple = support.s.subject_triple("doc")
        j = record("ACCEPTANCE", target={"subject": triple[0], "scope_id": triple[1], "rev": triple[2]},
                   outcome="PASS", actor=self.human(), basis=[content("doc", triple[2])])
        got = self.admission.admit(self.human_request(attested(j)), self.head())
        self.assertIn(j["id"], got.admitted, got)

        def facts(support):
            return (support.s.cur("doc"), support.s.subject_triple("doc"), support.acceptances("doc"),
                    support.current(j["id"]), support.s.view.structure.subj("doc.a"))

        prior = facts(self.derived())
        self.assertEqual(prior[2], [j["id"]])
        path = self.product / MANIFEST
        text = path.read_text()
        self.assertIn(before, text)
        path.write_text(text.replace(before, after))
        observed = commit(self.product, "a foreign change to structural declarations only")
        rec = with_id({**finding(units=("arch",), note="pg12q q10 carrier"), "actor": self.human()})
        count = len(self.entries())
        got = self.admission.admit(self.human_request([rec]), observed)
        self.assertIn(rec["id"], got.admitted, got)
        self.assertEqual([e.entry["entry_kind"] for e in self.entries()[count:]], ["ABSORPTION", "ADMISSION"])
        self.assertEqual(self.head(), observed)
        support = self.derived()
        return support, self.entries()[count].digest, prior, facts(support)

    def check_intake(self, support, absorption: str, keys) -> None:
        c = Consequences(support)
        self.assertEqual(sorted(o.about for o in c.obligations if o.kind == "INTAKE"),
                         sorted([("change", absorption)] + [("delta", absorption, *k) for k in keys]),
                         "one INTAKE per delta, and one for the foreign change (GR14)")
        (change,) = support.s.foreign_changes
        self.assertEqual(change.paths, (MANIFEST,))
        steps = [(json.loads(o.target_json), o.holder) for o in Workflow(support).obligations if o.kind == "INTAKE"]
        self.assertEqual(sorted(steps, key=json.dumps),
                         sorted([({"change": absorption}, INVESTIGATOR)]
                                + [({"absorption": absorption, "key": list(k)}, INVESTIGATOR) for k in keys],
                                key=json.dumps), "the investigator step per object; no disposition step yet")


@contextmanager
def ledger():
    f = StructuralOnlyLedger("built")
    try:
        f.setUp()
        yield f
    finally:
        f.doCleanups()


class StructuralOnly(unittest.TestCase):
    """Q10, 441cf5c N8 (PG §4 row; Manual §18.2/§18.5; catalogue §1.6): a foreign change to structural declarations
    only, absorbed by real Admission (the writer of ``test_phase_g_step2c::ADeltaAtAdmission``: a human's signed
    request at an observed moved head). ``test_phase_g_step2b::StructuralOnly`` (Scenario) stays prior evidence. The
    disposition half is not executed here: an ``ABSORB`` of an N8 delta fails closed ``SCHEMA_UNSUPPORTED`` (F16), so
    "until adopted" is UNEXECUTED at A12/F16's owner and "until realigned" is UNEXECUTED here for the same reason."""

    def test_structural_only_foreign_change_at_writer(self):
        with self.subTest(delta="neutral"), ledger() as f:
            support, absorption, prior, after = f.absorb_structural_change(
                'scope = [{ file = "doc.md", heading = ["A"] }]',
                'scope = [{ file = "doc.md", heading = ["A"] }, { file = "doc.md", heading = ["C"] }]')
            s0 = support.s.s0
            self.assertEqual(set(s0.quarantine), {("doc.a", "scope")})
            self.assertEqual({k: s0.governance_affecting(k) for k in s0.quarantine}, {("doc.a", "scope"): False})
            f.check_intake(support, absorption, [("doc.a", "scope")])
            self.assertEqual(after, prior, "cur(doc), its triple, its revision assessments and routing unchanged")
            self.assertEqual(s0.affected_subjects, frozenset())
            self.assertTrue(support.ok("doc"))
        with self.subTest(delta="affecting"), ledger() as f:
            support, absorption, prior, after = f.absorb_structural_change(
                'subject = false\npart_of = "doc"', 'kind = "D2"\npart_of = "doc"')
            s0 = support.s.s0
            keys = {("doc.a", "kind"), ("doc.a", "subject")}
            self.assertEqual(set(s0.quarantine), keys)
            self.assertEqual({k: s0.governance_affecting(k) for k in s0.quarantine}, dict.fromkeys(keys, True))
            f.check_intake(support, absorption, sorted(keys))
            self.assertIn("doc", s0.affected_subjects)
            for subject in s0.affected_subjects:
                self.assertFalse(support.ok(subject))
            self.assertEqual(after, prior, "the revision unchanged; routing still by the admitted structure")



# -- slice 2a: Q11 (S5 §6 differing_pin_goes_to_owner) ------------------------------------------------------------------


class DifferingPin(f9d.AdmittedRuns):
    """Q11 (account §5.11; table Q11-Q15 §D rows Q11-04..Q11-07): what "goes to owner" is at the real owners, on
    9d-iii's signed ``AdmittedRuns`` ledger. Expected values: ``cases_s5_6.py`` ``differing_pin_goes_to_owner``
    (``False``: c1 holds, c2 fails because the differing run ``D`` is linked on⁻ to the failing content) and
    ``genuine_fix_is_stale`` (``True``), Manual §6.6-§6.7. ``Assessments.explain`` says which branch decided;
    ``Assessments.adverse`` keeps the unstale failure counting; ``Workflow`` derives the reviewer-held
    ``ADJUDICATE_DISAGREEMENT`` for it. Whether that reviewer adjudication is §6.7/§6.9's "owner" is the assessment
    owner's mapping (table note 4); the ``differed`` and ``still_adverse`` legs hold either way. No-RERUN stays at its
    Scenario receipt ``test_phase_f_step9c_ii_iv::Rerun::test_never_when_it_differed_or_the_closure_is_unbounded``
    (Q11-08: with ``R`` and ``H`` present RERUN is empty with or without ``D``, so it would not discriminate here)."""

    #: ``AdmittedRuns.fail`` records a FAIL assessment and shadows ``TestCase.fail``, so an assertion failure would
    #: surface as a TypeError; here the assessment helper is ``failed`` and ``fail`` is unittest's again
    failed = f9d.AdmittedRuns.fail
    fail = unittest.TestCase.fail

    def adjudications(self, d, failing: dict) -> list:
        return [(o.params, o.holder) for o in Workflow(d).of_kind("ADJUDICATE_DISAGREEMENT")
                if o.target == {"record": failing["id"]}]

    def test_differing_pin_receipt_applicability(self):
        t0 = self.tree("T0")
        failing = self.failed(self.realize(t0, f9d.BAD))
        reproduction = self.realize(t0, f9d.BAD)
        differing = self.realize(t0, f9d.GOOD, pins=("p2",))
        t1 = self.tree("T1", **{"a.py": "v = 2\n"})
        self.realize(t1, f9d.GOOD)
        self.assertFalse(self.stale(failing, "T1"), "cases_s5_6 differing_pin_goes_to_owner: False")
        d = self.derive()
        with self.subTest(case="differed"):
            e = d.a.explain(failing["id"], d.base)
            self.assertIn(reproduction["id"], e["reproduced"], "c1 holds: the failure was reproduced")
            self.assertEqual(e["differed"], [differing["id"]], "c2 fails on D alone (H is not on⁻ T0)")
        with self.subTest(case="still_adverse"):
            self.assertEqual(d.a.adverse("code", f9d.OBL, d.base), [failing["id"]], "never dropped (§6.6-§6.7)")
        with self.subTest(case="adjudication"):
            self.assertEqual(self.adjudications(d, failing), [({"obligation": f9d.OBL}, "REVIEWER")])

    def test_genuine_fix_control(self):
        """Q11-07: the same reads on ``genuine_fix_is_stale`` (no ``D``): nothing differed, nothing adverse, no
        adjudication for the failure."""

        t0 = self.tree("T0")
        failing = self.failed(self.realize(t0, f9d.BAD))
        self.realize(t0, f9d.BAD)
        t1 = self.tree("T1", **{"a.py": "v = 2\n"})
        self.realize(t1, f9d.GOOD)
        self.assertTrue(self.stale(failing, "T1"), "cases_s5_6 genuine_fix_is_stale: True")
        d = self.derive()
        self.assertEqual(d.a.explain(failing["id"], d.base)["differed"], [])
        self.assertEqual(d.a.adverse("code", f9d.OBL, d.base), [])
        self.assertEqual(self.adjudications(d, failing), [])


class DifferingPinScenario(unittest.TestCase):
    """Q11-01's strengthening (table §D): the Q11-04..Q11-07 reads on ``test_assessment.Runs``' Scenario inputs, so
    ``test_assessment::Staleness::test_differing_pin_goes_to_owner``'s bare ``False`` is tied to the differed branch."""

    def reads(self, r, failing: dict):
        d = r.sc.derive()
        return (d.a.explain(failing["id"], d.base), d.a.adverse("code", assessment.OBL, d.base),
                [(o.params, o.holder) for o in Workflow(d).of_kind("ADJUDICATE_DISAGREEMENT")
                 if o.target == {"record": failing["id"]}])

    def test_differing_pin_receipt_applicability(self):
        r = assessment.Runs()
        t0, t1 = r.tree("T0"), r.tree("T1", **{"a.py": "v = 2\n"})
        failing = r.fail(r.run(t0, assessment.BAD))
        reproduction = r.run(t0, assessment.BAD)
        differing = r.run(t0, assessment.GOOD, pins=("p2",))
        r.run(t1, assessment.GOOD)
        self.assertFalse(r.stale(failing, "T1"))
        e, adverse, adjudications = self.reads(r, failing)
        self.assertIn(reproduction["id"], e["reproduced"])
        self.assertEqual(e["differed"], [differing["id"]])
        self.assertEqual(adverse, [failing["id"]])
        self.assertEqual(adjudications, [({"obligation": assessment.OBL}, "REVIEWER")])

    def test_genuine_fix_control(self):
        r = assessment.Runs()
        t0, t1 = r.tree("T0"), r.tree("T1", **{"a.py": "v = 2\n"})
        failing = r.fail(r.run(t0, assessment.BAD))
        r.run(t0, assessment.BAD)
        r.run(t1, assessment.GOOD)
        self.assertTrue(r.stale(failing, "T1"))
        e, adverse, adjudications = self.reads(r, failing)
        self.assertEqual((e["differed"], adverse, adjudications), ([], [], []))



# -- slice 2a: shared holders --------------------------------------------------------------------------------------


@contextmanager
def holder(cls, **attributes):
    """A fresh fixture instance of ``cls`` (its own ``setUp`` and cleanups) that the loader never collects: a test
    case class with tests of its own is used as a fixture only this way (Q12 table, "Do not subclass ...")."""

    h = type(cls.__name__, (cls,), dict(attributes))("runTest")
    try:
        h.setUp()
        yield h
    finally:
        h.doCleanups()


def read_with(records) -> object:
    """``verify_chain`` over a fixture ledger whose position 1 is an ``ADMISSION`` entry carrying ``records``, re-signed
    by the host key (``test_phase_g_step2a::AtRead``'s helpers, used without its tests)."""

    with holder(test_ledger.LedgerFixture) as h:
        raws = test_ledger.ChainVerification.raws(h)
        body = step2a.AtRead.body(h, raws, list(records))
        return verify_chain("demo", [raws[0], test_ledger.ChainVerification.resigned(h, raws[1], body)])


# -- slice 2a: Q15 (Phase-F carries) -------------------------------------------------------------------------------

SOURCE_MODE = ("STRUCT_MODE_MIXED", "s1", "cutover source differs from the admitted mode")
EXEC = {"mode": "execution", "target": {}, "class": "EXACT"}


class SourceModeCarrier(CutoverFixture):
    """Q15-45's fixture: ``test_phase_g_7a_frames::Prospective``'s ``CutoverFixture`` with its ``legacy_owners``
    policy and the release and whole-subject transition producers it borrows."""

    def extra_policy(self):
        return super().extra_policy() + f'\n[legacy_owners]\n"7.2.1" = "{self.human()}"\n'

    release = l8i.LegacyReleaseCarrier.release
    transition = l8k_subject.WholeSubjectTransition.transition

    def changed_source(self):
        self.prepare()
        self.cutover()
        self.acceptance("s1", frame=self.frame())
        self.admission = replace(self.admission, lifecycle_kinds={"MODE_TRANSITION", "LEGACY_RELEASE"})
        released = self.release("s1")
        self.transition("s1", {"mode": "LEGACY", "protocol": "other"}, released)


def findings(frame) -> set:
    return {(f.code, f.unit, f.detail) for f in frame.structural.findings}


class Section15(unittest.TestCase):
    """Q15 (account §5.15; table Q11-Q15 §B-§C): the Phase-F carries owed at their real owners."""

    def test_cutover_source_mode_finding(self):
        """Q15-43..Q15-48; catalogue §7.4: a cutover whose ``from`` differs from the admitted mode is the structural
        owner's literal finding (``ssds.derivation.structural.StructuralCheck._release_and_modes``), asserted at
        ``Frame.structural.findings``; Q15-43/44's receipts checked only ``no_frame == "ill-formed"``."""

        with self.subTest(case="prospective"), holder(SourceModeCarrier) as f:
            f.changed_source()
            frame = f.frame()
            self.assertIn(SOURCE_MODE, findings(frame))
            self.assertEqual(frame.no_frame, "ill-formed")
            with self.subTest(case="integration_codes"):
                # Q15-48 (optional): the producing task's integrating request at the composed Admission
                before = (len(f.entries()), f.head())
                got = f.composed().admit(f.integrating_request())
                self.assertEqual(got.decision, "REJECT", got)
                self.assertIn("STRUCT_MODE_MIXED", got.reasons, got)
                self.assertEqual((len(f.entries()), f.head()), (before[0] + 1, before[1]), "a REJECT entry only")
        with self.subTest(case="conditions"), fixture() as f:
            f.prepare(); f.cutover()
            released = f.release("s1")
            f.transition("s1", {"mode": "LEGACY", "protocol": "other"}, released)
            self.assertIn(SOURCE_MODE, findings(f.frame()))
            self.assertEqual(f.frame().no_frame, "ill-formed")
        with self.subTest(case="matching_source"), holder(CutoverFixture) as f:
            f.prepare(); f.cutover()
            frame = f.frame()
            self.assertNotIn(SOURCE_MODE, findings(frame))
            self.assertEqual(frame.structural.findings, ())
            self.assertTrue(frame.exists)

    def test_external_acceptance_triple_is_closed(self):
        """Q15-49..Q15-52 (D-C7-OBJECTS step 8; PG §3.7 8b; Manual §20.2): the import's triple target is closed; at
        Admission the violation is ``SCHEMA_RECORD`` (``admission/checks.py::record_problems``, step 1)."""

        message = "target outside the EXTERNAL_ACCEPTANCE target types ['triple']"
        triple = step8b.TRIPLE
        for case, target in (("extra_member", {**triple, "note": "x"}),
                             ("missing_rev", {k: v for k, v in triple.items() if k != "rev"}),
                             ("rev_not_digest", {**triple, "rev": "main"})):
            with self.subTest(case=case):
                self.assertIn(message, record_violations(with_id({**step8b.imported(), "target": target})))
        with self.subTest(case="closed"):
            self.assertEqual(record_violations(step8b.imported()), [])
        with self.subTest(case="at_admission"), holder(step8c_ii.External) as f:
            c = f.consultation()
            self.assertEqual(f.dispatch(c), (True, ()))
            valid = f.state().valid("model")
            self.assertEqual(valid, F)
            i = with_id({**f.importing(c["id"]), "target": {**f.triple(), "note": "x"}})
            self.assertEqual(f.admitted(f.as_human(i), i["id"]), (False, ("SCHEMA_RECORD",)))
            self.assertEqual(f.state().valid("model"), valid, "unchanged")

    def test_neutral_auto_off_and_machinery_absorb_refused(self):
        """Q15-53..Q15-55 (PG §6: ``intake.neutral_auto`` stays off and unbuilt through G2, SD-106; a machinery
        ``ABSORB`` is refused). "Off" is the closed policy schema; the refusal token is ``admission/authenticate.py``'s
        (PG §6 names none). Q15-56's human control is ``test_phase_g_step4::AtAdmission::
        test_the_authors_attested_reassessment_passes_step_three``."""

        with self.subTest(case="policy_refuses_intake_table"):
            with self.assertRaisesRegex(ValueError, "policy schema 1 has only schema"):
                Policy.parse(b"schema = 1\n[intake]\nneutral_auto = true\n")
            self.assertFalse(hasattr(Policy.parse(b"schema = 1\n"), "neutral_auto"))
        for case in ("dispatcher_absorb", "machinery_actor_under_human_binding"):
            with self.subTest(case=case), holder(step4.AtAdmission) as h:
                rec = with_id({**record("INTAKE_DISPOSITION", target=h.target, outcome="ABSORB"),
                               "actor": f"machinery:dispatcher@{h.issuer.key_id}", "actor_class": "MACHINERY"})
                adopted = [{**h.target, "value": "D2"}]
                if case == "dispatcher_absorb":
                    req = h.request([rec], base_position=len(h.entries()) - 1, base_commit=h.observed,
                                    adopted_deltas=adopted)
                    decision = h.real.admit(h.issuer.sign(req), h.observed)
                else:
                    decision = h.submit([rec], adopted=adopted)
                self.assertEqual(dict(decision.refused).get(rec["id"]), ("AUTH_ACTOR",), decision)
                self.assertNotIn(rec["id"], decision.admitted)

    def test_intake_execution_basis_halts_reading(self):
        """Q15-57..Q15-60 (GR15; F125): an intake record with an execution basis halts authenticated reading at its
        position (``verify_chain``), as Q15-57's admission half refuses it."""

        for case, make in (("classification", step2a.classification), ("disposition", step2a.disposition)):
            with self.subTest(case=case):
                chain = read_with([with_id({**make(["guide.md"]), "basis": [EXEC]})])
                self.assertEqual((chain.halt, chain.readable_through), (1, 0), chain.halt_reasons)
                self.assertIn("record: an intake record carries no execution basis", chain.halt_reasons)
        with self.subTest(case="no_basis"):
            chain = read_with([with_id(step2a.classification(["guide.md"])), with_id(step2a.disposition(["guide.md"]))])
            self.assertIsNone(chain.halt, chain.halt_reasons)



# -- slice 2a: Q12 (Manual §18 intake, dispositions, classifier) ---------------------------------------------------

GUIDE_KIND = ("guide", "kind")


class Section18Ledger(RequestFixture):
    """The Q12 ``Section18`` fixture (table Q12, "Proposed classes"): ``RequestFixture``'s signed ledger with a second
    human key (as ``test_b12_gate_salvage``), the real Admission with its product, and human-signed requests at the
    observed head. Foreign commits are absorbed by Admission deciding a human's signed finding (§8.6)."""

    def spec(self, **overrides):
        if not hasattr(self, "private_b"):
            self.private_b, self.public_b = human_key(self.root, "second-human")
        return super().spec(**{"human_keys": (self.public, self.public_b), **overrides})

    def setUp(self):
        super().setUp()
        self.real = Admission(self.home, "demo", self.trees, product=self.product)
        self.observed = self.baseline
        self.notes = 0

    def human_b(self) -> str:
        return human_key_id(self.public_b)

    def submit(self, records, adopted=(), private=None, actor=None):
        req = self.request(list(records), base_position=len(self.entries()) - 1, base_commit=self.observed,
                           adopted_deltas=list(adopted))
        req["binding"] = {"human": {"actor": actor or self.human(),
                                    "signature": sshsig(private or self.private, request_message(req))}}
        return self.real.admit(req, self.observed)

    def absorb(self, files=None, *, manifest=None) -> str:
        """Commit ``files`` (and ``manifest``'s text, when given) and have Admission absorb the commit; returns the
        ``ABSORPTION`` entry's digest and leaves the finding's ``ADMISSION`` entry's digest in ``self.finding_entry``."""

        for path, text in (files or {}).items():
            (self.product / path).parent.mkdir(parents=True, exist_ok=True)
            (self.product / path).write_text(text)
        if manifest is not None:
            (self.product / MANIFEST).write_text(manifest)
        self.observed = commit(self.product, f"a foreign change {self.notes}")
        self.notes += 1
        rec = with_id({**finding(note=f"pg12q q12 {self.notes}"), "actor": self.human()})
        count = len(self.entries())
        got = self.submit([rec])
        self.assertIn(rec["id"], got.admitted, got)
        kinds = [e.entry["entry_kind"] for e in self.entries()[count:]]
        self.assertEqual(kinds, ["ABSORPTION", "ADMISSION"])
        self.finding_entry = self.entries()[count + 1].digest
        return self.entries()[count].digest

    def manifest_text(self) -> str:
        return (self.product / MANIFEST).read_text()

    def derived(self):
        return derive(read_chain(self.home.ledger_repository("demo"), "demo"), self.trees)

    def disposition(self, outcome, target, fields=None, actor=None, **extra) -> dict:
        return with_id({**record("INTAKE_DISPOSITION", target=target, outcome=outcome, fields=fields or {}, **extra),
                        "actor": actor or self.human()})

    def kind_delta(self) -> dict:
        """``AtAdmission``'s setUp: a foreign manifest change of ``guide``'s kind D3 -> D2, absorbed; its target."""

        self.absorb(manifest=self.manifest_text().replace('kind = "D3"', 'kind = "D2"', 1))
        absorption, value = self.derived().s.current_delta(GUIDE_KIND)
        self.assertEqual(value, "D2")
        return {"absorption": absorption, "key": list(GUIDE_KIND)}


def subjects_valid_ok(d) -> dict:
    return {u: (d.valid(u), d.ok(u)) for u, unit in d.s.view.structure.units.items() if unit.subject}


class Section18(Section18Ledger):
    """Q12's signed rows (table Q12 2a-5, 2c-4, 2c-6, 2c-17, 4a-12, 4a-13, 4b-12) at the real Admission."""

    def test_2a_widened_path_admitted(self):
        """2a-5; PG 2a: a repository path with a space and non-ASCII letters (which ``is_token`` would refuse) is a
        classification target Admission admits."""

        for path in ("a b/données.csv",):
            with self.subTest(path=path):
                self.absorb({path: "1\n"})
                rec = step2c.classification({"paths": [path]}, self.human())
                got = self.submit([rec])
                self.assertIn(rec["id"], got.admitted, got)

    def test_2c_classification_at_an_intake_object(self):
        """2c-4; Manual §18.2 with gate-lift R145/R146 (SD-116, S-3): a classification bearing on an intake object
        changes no validity or ``ok``, discharges the investigator step and derives the human disposition step
        (2c-3's "enacts nothing" holds only where nothing bears on an intake object)."""

        change = self.absorb({"notes.md": "a foreign file\n"})
        d0 = self.derived()
        w0 = Workflow(d0)
        (inv,) = [o for o in w0.of_kind("INTAKE") if o.target == {"change": change}]
        self.assertEqual((inv.holder, inv.params, w0.discharge(inv)), (INVESTIGATOR, {}, "OPEN"))
        ids0, vo0 = {o.id for o in w0.obligations}, subjects_valid_ok(d0)
        rec = step2c.classification({"paths": ["notes.md"]}, self.human())
        got = self.submit([rec])
        self.assertIn(rec["id"], got.admitted, got)
        d = self.derived()
        w = Workflow(d)
        self.assertEqual(subjects_valid_ok(d), vo0, "validity and ok unchanged")
        new = [o for o in w.obligations if o.id not in ids0]
        self.assertEqual([(o.kind, o.target, o.params, o.holder) for o in new],
                         [("INTAKE", {"change": change}, {"step": "dispose"}, "HUMAN")])
        (after,) = [o for o in w.obligations if o.id == inv.id]
        self.assertEqual(w.discharge(after), "DISCHARGED")

    def test_2c_execution_basis(self):
        """2c-6; GR15 (catalogue §4.1): the disposition half at the real Admission, and both kinds at read."""

        ghost = step2c.GHOST
        absorb = self.disposition("ABSORB", ghost, basis=[EXEC])
        with self.subTest(case="disposition_at_admission"):
            self.assertIn("an intake record carries no execution basis", record_violations(absorb))
            self.assertIn("SCHEMA_RECORD", dict(self.submit([absorb]).refused)[absorb["id"]])
        for case, rec in (("read_classification", step2c.classification({"paths": ["guide.md"]}, self.human(),
                                                                         basis=[EXEC])),
                          ("read_disposition", absorb)):
            with self.subTest(case=case):
                chain = read_with([rec])
                self.assertEqual((chain.halt, chain.readable_through), (1, 0), chain.halt_reasons)
                self.assertTrue(any("an intake record carries no execution basis" in r for r in chain.halt_reasons),
                                chain.halt_reasons)

    def test_2c_delta_existence_through_admission(self):
        """2c-17; F21, PG 2c, catalogue §18.4 ("never timing"): a classification names a delta exactly when an
        absorption began a run of the key's observed value that differs from Σ (``Admission.validate`` ->
        ``classification_target_exists`` -> ``State.delta_began``); every other target is ``("REF_TARGET",)``."""

        k = list(GUIDE_KIND)
        sigma = self.manifest_text()
        self.assertIn('kind = "D3"', sigma)
        a = [self.absorb(manifest=sigma.replace('kind = "D3"', 'kind = "D2"', 1))]
        first_finding = self.finding_entry
        a.append(self.absorb({"src/tool.py": "import sys\n"}))
        a.append(self.absorb(manifest=sigma.replace('kind = "D3"', 'kind = "D1"', 1)))
        a.append(self.absorb(manifest=sigma))
        a.append(self.absorb(manifest="schema = [\n"))
        a.append(self.absorb(manifest=sigma.replace('kind = "D3"', 'kind = "D2"', 1)))
        absorptions = [e.digest for e in self.entries() if e.entry["entry_kind"] == "ABSORPTION"]
        self.assertEqual(absorptions, a, "six absorptions, in order")
        cases = {
            "a3_current": ({"absorption": a[2], "key": k}, None),
            "a1_historic": ({"absorption": a[0], "key": k}, None),
            "a2_inside_run": ({"absorption": a[1], "key": k}, ("REF_TARGET",)),
            "a1_other_key": ({"absorption": a[0], "key": ["guide", "scope"]}, ("REF_TARGET",)),
            "a4_run_back": ({"absorption": a[3], "key": k}, ("REF_TARGET",)),
            "a5_unparsed": ({"absorption": a[4], "key": k}, ("REF_TARGET",)),
            "a6_after_unparsed": ({"absorption": a[5], "key": k}, None),
            "admission_digest": ({"absorption": first_finding, "key": k}, ("REF_TARGET",)),
        }
        for case, (target, refused) in cases.items():
            with self.subTest(case=case):
                rec = step2c.classification(target, self.human())
                got = self.submit([rec])
                if refused is None:
                    self.assertIn(rec["id"], got.admitted, got)
                else:
                    self.assertEqual(dict(got.refused).get(rec["id"]), refused, got)

    def test_4a_objections_at_admission(self):
        """4a-12; GR23, GR25, catalogue §18.4 ("neither order lets enactment outrun a standing objection"): an ABSORB
        with a standing, same-request, unrelieved-second or superseded-delta objection is refused ``("REF_DELTA",)``
        at step 2 (``Admission.validate``'s ``adoptable`` branch), before the ``SCHEMA_UNSUPPORTED`` of the
        unobjected control (the kind change, F16); a request whose only ABSORB naming the element was refused also
        carries ``REF_ADOPTION`` (``adoption_codes``)."""

        def case(name):
            return self.subTest(case=name)

        for name in ("control_no_objection", "standing_unattested", "standing_attested", "same_request",
                     "same_request_other_delta", "superseded_by_another_absorb", "superseded_by_unrelated_record",
                     "two_objections", "superseded_delta"):
            with case(name), holder(Section18Ledger) as f:
                target = f.kind_delta()
                element = {**target, "value": "D2"}
                absorb = f.disposition("ABSORB", target)
                blocked, sole = absorb, True
                if name == "control_no_objection":
                    got = f.submit(attested(absorb), adopted=[element])
                    self.assertIsNone(dict(got.refused).get(absorb["id"]), got)
                    self.assertEqual(tuple(got.reasons), ("SCHEMA_UNSUPPORTED",))
                    continue
                if name in ("standing_unattested", "standing_attested"):
                    reject = f.disposition("REJECT", target)
                    self.assertIn(reject["id"], f.submit([reject] if name == "standing_unattested"
                                                         else attested(reject)).admitted)
                    got = f.submit(attested(absorb), adopted=[element])
                elif name == "same_request":
                    got = f.submit([f.disposition("REJECT", target), *attested(absorb)], adopted=[element])
                elif name == "same_request_other_delta":
                    # no (guide, scope) delta exists on this fixture, so the table's fallback: a finding beside it
                    other = with_id({**finding(note="pg12q 4a-12 beside"), "actor": f.human()})
                    got = f.submit([other, *attested(absorb)], adopted=[element])
                    self.assertIsNone(dict(got.refused).get(absorb["id"]), got)
                    self.assertIn(other["id"], got.admitted + tuple(dict(got.refused)), got)
                    continue
                elif name == "superseded_by_another_absorb":
                    r1 = f.disposition("REJECT", target)
                    self.assertIn(r1["id"], f.submit(attested(r1)).admitted)
                    absorb_a = f.disposition("ABSORB", target, supersedes=[r1["id"]])
                    got = f.submit([*attested(absorb_a), *attested(absorb)], adopted=[element])
                    sole = False
                elif name == "superseded_by_unrelated_record":
                    r1 = f.disposition("REJECT", target)
                    self.assertIn(r1["id"], f.submit(attested(r1)).admitted)
                    unrelated = with_id({**finding(note="pg12q 4a-12 supersedes"), "actor": f.human(),
                                         "supersedes": [r1["id"]]})
                    got = f.submit([unrelated, *attested(absorb)], adopted=[element])
                elif name == "two_objections":
                    r1 = f.disposition("REJECT", target)
                    self.assertIn(r1["id"], f.submit(attested(r1)).admitted)
                    archive = f.disposition("ARCHIVE", target, actor=f.human_b())
                    got_b = f.submit(attested(archive), private=f.private_b, actor=f.human_b())
                    self.assertIn(archive["id"], got_b.admitted, got_b)
                    blocked = f.disposition("ABSORB", target, supersedes=[r1["id"]])
                    got = f.submit(attested(blocked), adopted=[element])
                else:  # superseded_delta: a later run of the key; the A1 delta is no longer current
                    f.absorb(manifest=f.manifest_text().replace('kind = "D2"', 'kind = "D1"', 1))
                    self.assertNotEqual(f.derived().s.current_delta(GUIDE_KIND)[0], target["absorption"])
                    got = f.submit(attested(absorb), adopted=[element])
                self.assertEqual(dict(got.refused).get(blocked["id"]), ("REF_DELTA",), got)
                self.assertNotIn(blocked["id"], got.admitted)
                self.assertEqual(got.decision, "REJECT")
                if sole:
                    self.assertNotIn("SCHEMA_UNSUPPORTED", got.reasons)
                    self.assertIn("REF_ADOPTION", got.reasons)
                # with a second, passing ABSORB naming the element the request's reasons are held as finding
                # F-Q12-4A12 (Section18Findings), not asserted here

    def test_4a_reassessing_absorb_admitted(self):
        """4a-13; GR25, PG 4a ("admitted with the objection then no longer standing"): the objection's attested author
        supersedes it with an ABSORB of a scope delta (no kind change, so no F16 release), which is admitted and
        adopts the delta."""

        with self.subTest(case="scope_delta"):
            wide = self.manifest_text().replace('scope = [{ path = "guide.md" }]',
                                                'scope = [{ path = "guide.md" }, { path = "notes.md" }]', 1)
            self.assertNotEqual(wide, self.manifest_text())
            self.absorb({"notes.md": "notes\n"}, manifest=wide)
            key = ("guide", "scope")
            absorption, value = self.derived().s.current_delta(key)
            target = {"absorption": absorption, "key": list(key)}
            r = self.disposition("REJECT", target)
            self.assertIn(r["id"], self.submit(attested(r)).admitted)
            absorb = self.disposition("ABSORB", target, supersedes=[r["id"]])
            element = {**target, "value": decl_to_json({key: value})["units"]["guide"]["scope"]}
            got = self.submit(attested(absorb), adopted=[element])
            self.assertIn(absorb["id"], got.admitted, got)
            d = self.derived()
            self.assertFalse(d.j.stands_adverse(r["id"]))
            self.assertNotIn(key, d.s.s0.quarantine)

    def test_4b_quarantine_takes_ok_at_admission(self):
        """4b-12; catalogue §5.5, GR23/GR24: a QUARANTINE of a delta's paths takes ``ok`` from the subject owning those
        bytes even when that subject is outside aff(Q) (4b-10's ``guide`` was already in it)."""

        wide = self.manifest_text().replace('scope = [{ path = "guide.md" }]',
                                            'scope = [{ path = "guide.md" }, { path = "src/tool.py" }]', 1)
        self.absorb(manifest=wide)
        d = self.derived()
        absorption, _ = d.s.current_delta(("guide", "scope"))
        self.assertEqual(d.s.s0.affected_subjects, frozenset({"guide"}))
        self.assertEqual((d.quarantines("code"), d.ok("code")), ((), True))
        q = self.disposition("QUARANTINE", {"absorption": absorption, "key": ["guide", "scope"]},
                             fields={"paths": ["src/tool.py"]})
        got = self.submit([q])
        self.assertIn(q["id"], got.admitted, got)
        d = self.derived()
        self.assertEqual((d.quarantines("code"), d.ok("code")), ((q["id"],), False))


class Dispositions(unittest.TestCase):
    """4a-14; Manual §18.3-§18.4, PG §3.4 GR4 amended, SD-114, gate-lift R146: each admitted outcome on a delta
    derives no obligation of its own, discharges the investigator step (an adverse disposition stands by existence),
    and blocks a later ABSORB; only QUARANTINE changes the S2 view. Each outcome on a fresh
    ``test_phase_g_step4::AtAdmission`` ledger (``guide`` kind delta, human-signed)."""

    OUTCOMES = ("SPLIT", "ARCHIVE", "RETAIN_AS_EVIDENCE", "MARK_GENERATED", "REJECT", "DISPOSABLE", "RECONCILE",
                "QUARANTINE")

    def test_section18_receipt_coverage(self):
        for outcome in self.OUTCOMES:
            with self.subTest(outcome=outcome), holder(step4.AtAdmission) as h:
                t = h.target

                def reads():
                    d = derive(read_chain(h.home.ledger_repository("demo"), "demo"), h.trees)
                    w = Workflow(d)
                    (inv,) = [o for o in w.of_kind("INTAKE") if o.target == t and o.params == {}]
                    return d, sorted(o.id for o in w.obligations), w.discharge(inv), subjects_valid_ok(d)

                d0, ids0, discharge0, vo0 = reads()
                self.assertEqual(discharge0, "OPEN")
                rec = h.disposition(outcome, fields={"paths": ["guide.md"]} if outcome == "QUARANTINE" else None)
                got = h.submit([rec])
                self.assertIn(rec["id"], got.admitted, got)
                d, ids, discharge, vo = reads()
                self.assertEqual(ids, ids0, "no obligation of its own (GR4 amended; SD-114 for RECONCILE)")
                self.assertEqual(discharge, "DISCHARGED", "R146")
                if outcome == "QUARANTINE":
                    self.assertEqual(d.quarantines("guide"), (rec["id"],))
                    self.assertEqual((d0.ok("guide"), d.ok("guide")), (False, False), "guide in aff(Q): see 4b-12")
                else:
                    self.assertEqual(vo, vo0)
                    self.assertEqual(d.quarantines("guide"), ())
                absorb = h.disposition("ABSORB")
                later = h.submit(attested(absorb), adopted=[{**t, "value": "D2"}])
                self.assertEqual(dict(later.refused).get(absorb["id"]), ("REF_DELTA",), later)


class Section18Derived(unittest.TestCase):
    """Q12's derivation rows (table Q12 2b-5s, 2b-13a/b/d, 4c-5) over hand-built ``Scenario`` chains."""

    def test_2b_admitted_integration_is_no_foreign_change(self):
        """2b-5s; GR14: an integration that moves only covered paths is no foreign change (the covered-path negative
        only; 2b-13a is the uncovered-path case)."""

        sc = Scenario(DOC, DOC_FILES)
        sc.integrate({"impl.md": "i2\n"}, "agent:implementer", "task-1")
        c = step2b.view(sc)
        self.assertNotEqual(c.s.h.head(sc.position - 1), c.s.h.head(0), "the head moved")
        self.assertEqual((c.s.foreign_changes, step2b.intake(c)), ((), []))

    def test_s24_an_integrations_uncovered_paths_are_not_intake(self):
        """2b-13a/b/d; S-24 (``cases_gl_intake.py``), SD-221 (an ``ADMISSION`` entry is never an intake object),
        Manual §18.1/§1.8/§18.5: the same uncovered file integrated is admitted work, absorbed is one flagged foreign
        change, and under a fence is none."""

        files = {"notes/a.txt": "n\n", "impl.md": "i2\n"}
        with self.subTest(case="integration_adding_unowned_file"):
            sc = Scenario(DOC, DOC_FILES)
            sc.integrate(files, "agent:implementer", "task-1")
            c = step2b.view(sc)
            n = sc.position - 1
            self.assertEqual(sc.entries[n]["entry_kind"], "ADMISSION")
            self.assertNotEqual(c.s.h.head(n), c.s.h.head(n - 1), "the integration moved the head")
            self.assertIn("notes/a.txt", c.s.view.unclassified_owned, "owned by ssds.unclassified")
            self.assertEqual((c.s.foreign_changes, step2b.intake(c)), ((), []))
        with self.subTest(case="absorbed_same_content"):
            sc = Scenario(DOC, DOC_FILES)
            sc.absorb(files)
            c = step2b.view(sc)
            (change,) = c.s.foreign_changes
            self.assertEqual(c.s.uncovered(change), ("notes/a.txt",))
            self.assertEqual(step2b.intake(c), [("change", step2b.digest(sc, 1))])
        with self.subTest(case="fence_with_uncovered_path"):
            sc = Scenario(DOC, DOC_FILES)
            sc.files.update(files)
            fenced = sc.add_tree(tree(sc.files, sc.manifest))
            sc.entries.append(dict(absorption_body(sc.position, sc.head),
                                   absorption={"fence": {"base": sc.head, "fence_commit": fenced}}))
            sc.head = fenced
            c = step2b.view(sc)
            self.assertEqual(c.s.h.head(1), fenced, "the fold moved the head")
            self.assertEqual((c.s.foreign_changes, step2b.intake(c)), ((), []))

    def test_4c_no_owner_kinds(self):
        """4c-5; GR26 (``UNCLASSIFIED``, ``EVIDENCE_SPEC`` map to no domain), SD-117: as 4c-4 for the two remaining
        no-domain kinds, on ``test_phase_g_step4::Contrary``'s enacted ``LAYERED`` fixture."""

        from ssds.admission.authorize import _record_codes

        for kind in ("UNCLASSIFIED", "EVIDENCE_SPEC"):
            with self.subTest(kind=kind), holder(step4.Contrary) as h:
                base = step4.LAYERED.replace('id = "doc"\n    kind = "D3"', f'id = "doc"\n    kind = "{kind}"')
                self.assertNotEqual(base, step4.LAYERED)
                wide = base.replace('scope = [{ path = "doc.md" }]', 'scope = [{ path = "doc.md" }, { path = "more.md" }]')
                sc, target, absorb = h.enacted(base, wide, ("doc", "scope"), [{"path": "doc.md"}, {"path": "more.md"}])
                q = sc.admit(*attested(judgment("INTAKE_DISPOSITION", target, "QUARANTINE", actor=HUMAN_B,
                                                fields={"paths": ["more.md"]})))[0]
                flow = Workflow(sc.derive())
                (o,) = flow.of_kind("ADJUDICATE_DISAGREEMENT")
                self.assertEqual((flow.d.j.owner(q), flow.eligible_judges(o)), (None, ("1:reassessment",)))
                rec = judgment("INTAKE_DISPOSITION", target, "REJECT", actor=h.ROOT, supersedes=[absorb["id"]])
                sc.admit(*attested(rec))
                self.assertEqual(_record_codes(rec, None, sc.derive(), None, None), {"AUTH_SUPERSEDES"})


class Section18Findings(unittest.TestCase):
    """Labeled finding cells: the account's expected value differs from the observed owner behaviour. Each is
    ``expectedFailure`` with the account's value, so nothing here passes on today's code; the observed value and
    its owner are in the docstring."""

    @unittest.expectedFailure
    def test_2b_12_quarantined_keys_are_the_fields_written(self):
        """FINDING F-Q12-2B12 (owner: the content owner, ``ssds.content.manifest._manifest``, per the table's own
        return clause). Table row 2b-12 expects ``{("extra","kind"), ("extra","scope")}`` because "a declaration
        holds only the fields written". Observed: ``{("extra","kind"), ("extra","role"), ("extra","scope"),
        ("extra","subject")}``: the manifest parser always writes ``role`` (default ``"leaf"``), ``subject``
        (default ``True``) and ``scope`` (default ``()``), and only ``kind``, ``part_of`` and ``renamed_from`` when
        written. ``test_s3`` keeps its unstrengthened oracle until the owner settles the value."""

        sc = Scenario(TWO, {"arch.md": "a1\n", "impl.md": "i1\n"})
        sc.manifest = TWO + '\n    [[unit]]\n    id = "extra"\n    kind = "D3"\n    scope = [{ path = "extra.md" }]\n'
        sc.absorb({"extra.md": "x\n"})
        self.assertEqual(set(test_s3.view(sc).s.s0.quarantine), {("extra", "kind"), ("extra", "scope")})

    @unittest.expectedFailure
    def test_4a_12_superseded_by_another_absorb_never_reaches_schema_unsupported(self):
        """FINDING F-Q12-4A12 (owner: the L9g.2Q detail owner for table row 4a-12, with the structural owner
        ``ssds.derivation.structural.adoption_codes`` to confirm). Row 4a-12 expects, for every blocked case,
        ``"SCHEMA_UNSUPPORTED" not in decision.reasons`` ("step 2 refused it first"). In
        ``superseded_by_another_absorb`` the reassessing ``absorb_a`` passes step 2 and names the element, so the
        request's adoption is judged on it (``adoption_codes``, "judged on what passed step 3") and meets the kind
        change (F16). Observed: decision ``REJECT``, reasons ``("SCHEMA_UNSUPPORTED",)``, refused
        ``absorb_b: ("REF_DELTA",)`` and its attestation ``("REF_RECORD",)``. The governed claim (``absorb_b``
        refused ``REF_DELTA``, not admitted) holds and is asserted in ``Section18::test_4a_objections_at_admission``."""

        with holder(Section18Ledger) as f:
            target = f.kind_delta()
            element = {**target, "value": "D2"}
            r1 = f.disposition("REJECT", target)
            self.assertIn(r1["id"], f.submit(attested(r1)).admitted)
            absorb_a = f.disposition("ABSORB", target, supersedes=[r1["id"]])
            absorb_b = f.disposition("ABSORB", target)
            got = f.submit([*attested(absorb_a), *attested(absorb_b)], adopted=[element])
            self.assertEqual(dict(got.refused).get(absorb_b["id"]), ("REF_DELTA",))
            self.assertNotIn("SCHEMA_UNSUPPORTED", got.reasons)


class Section18Boundary(test_phase_f_step10b.Served):
    """2c-12; GR13, PG 2c and 4a: on the observe-only composition F1 refuses an intake classification, every
    non-ABSORB disposition (adopting or not) and an ABSORB with no SD-69 adoption, on all three routes, before any
    queue or append, each refusal logged once to ``boundary.jsonl`` (as
    ``test_phase_f_step10b::Boundary::test_a_candidate_on_every_route`` for a candidate)."""

    DELTA = {"absorption": "sha256:" + "4" * 64, "key": ["ssds.manifest", "kind"]}
    CLASSIFICATION = "a INTAKE_CLASSIFICATION record: its checks belong to a later phase (F1)"
    BEYOND = "a disposition beyond SD-69's ABSORB of a delta: not on the real shadow ledger (F1; GR13)"
    NO_ADOPTION = ("an ABSORB beyond SD-69's adoption, with no adopted delta of its own: not on the real shadow ledger "
                   "(F1; GR13)")

    def disposition(self, outcome, fields=None) -> dict:
        return with_id({**record("INTAKE_DISPOSITION", target=self.DELTA, outcome=outcome, fields=fields or {}),
                        "actor": self.human(), "actor_class": "HUMAN"})

    def cases(self):
        adoption = [{**self.DELTA, "value": "MANIFEST"}]
        yield "classification_paths", step2c.classification({"paths": ["a.py"]}, self.human()), (), self.CLASSIFICATION
        yield ("classification_delta", step2c.classification(self.DELTA, self.human()), (), self.CLASSIFICATION)
        for outcome in ("REJECT", "RECONCILE", "SPLIT", "ARCHIVE", "RETAIN_AS_EVIDENCE", "MARK_GENERATED", "DISPOSABLE",
                        "QUARANTINE"):
            fields = {"paths": [MANIFEST]} if outcome == "QUARANTINE" else None
            for adopted in ((), adoption):
                yield (f"{outcome.lower()}_{'adopted' if adopted else 'unadopted'}", self.disposition(outcome, fields),
                       adopted, self.BEYOND)
        yield "absorb_no_adoption", self.disposition("ABSORB"), (), self.NO_ADOPTION

    def test_f1_intake_kinds_on_every_route(self):
        from ssds.dispatcher.realize import Executor
        from ssds.ledger.qualification import Home

        admission = self.composition().admission()
        for name, rec, adopted, reason in self.cases():
            with self.subTest(case=name):
                req = self.human_request(rec, adopted=adopted)
                before, logged = len(self.entries()), len(self.logged("boundary.jsonl"))
                with self.assertRaises(BoundaryRefused):
                    admission.admit(req, self.head())
                with self.assertRaises(BoundaryRefused):
                    admission.submit(req)
                self.assertEqual(admission.queue, [], "refused before any queue")
                executor = Executor(Home(self.home.root), "demo", self.chain, self.trees, {},
                                    lambda r: admission.admit(r, self.head()), governs={})
                with self.assertRaises(BoundaryRefused):
                    executor.submit(req)
                self.assertEqual(len(self.entries()), before, "nothing appended")
                lines = self.logged("boundary.jsonl")[logged:]
                self.assertEqual([(line["request_id"], line["reason"]) for line in lines],
                                 [(request_id(req), reason)] * 3)
        with self.subTest(case="sd69_adoption"):
            absorb = self.disposition("ABSORB")
            req = self.human_request(absorb, adopted=[{**self.DELTA, "value": "MANIFEST"}])
            logged = len(self.logged("boundary.jsonl"))
            self.assertIsNone(shadow_boundary(req))
            admission.admit(req, self.head())  # passes the boundary; the decision itself is not this row's
            self.assertEqual(len(self.logged("boundary.jsonl")), logged)


class Classifier(unittest.TestCase):
    """3-19; PG 3c ("no Git process runs (the derivation fitness rules unchanged)"), GR22: the static classifier's
    query, its explanation and the intake brief run no subprocess, on an in-memory chain and on a real repository
    ledger whose trees are read before the window; the spy is shown to see ssds's own Git reads."""

    @contextmanager
    def spy(self):
        recorded = []

        def refuse(name):
            def call(*args, **kwargs):
                argv = args[0] if args else kwargs.get("args")
                recorded.append(list(argv) if isinstance(argv, (list, tuple)) else [argv])
                raise AssertionError(f"{name} ran {argv!r}")
            return call

        with mock.patch("subprocess.run", refuse("subprocess.run")), \
                mock.patch("subprocess.Popen", refuse("subprocess.Popen")), \
                mock.patch("os.posix_spawn", refuse("os.posix_spawn")), mock.patch("os.system", refuse("os.system")):
            yield recorded

    def shown(self, d, change: str) -> tuple[dict, dict]:
        w = Workflow(d)
        (c,) = [c for c in w.s.foreign_changes if c.absorption == change]
        direct = {p["path"]: p for p in queries.intake_proposals(w, c)}
        (o,) = [o for o in w.of_kind("INTAKE") if o.target == {"change": change} and o.params == {}]
        explained = {p["path"]: p for p in queries.explain(w, o.id)["intake"]["proposals"]}
        renderer(w).brief(o)
        return direct, explained

    def test_no_git_process_runs(self):
        with self.subTest(case="in_memory"):
            sc = Scenario(DOC, DOC_FILES)
            sc.files["notes/arch.md"] = sc.files.pop("arch.md")
            sc.absorb({})
            change = step2b.digest(sc, sc.position - 1)
            chain = chain_of("demo", sc.entries, sc.objects)
            with self.spy() as recorded:
                direct, explained = self.shown(derive(chain, sc.trees.__getitem__), change)
            self.assertEqual(recorded, [])
            self.assertEqual((direct["notes/arch.md"]["kind"], explained["notes/arch.md"]["kind"]), ("D3", "D3"))
        with self.subTest(case="real_repository"), holder(Section18Ledger) as f:
            (f.product / "lib").mkdir()
            git(f.product, "mv", "src/tool.py", "lib/tool.py")
            change = f.absorb()
            chain = read_chain(f.home.ledger_repository("demo"), "demo")
            trees = functools.lru_cache(maxsize=None)(f.trees)
            self.shown(derive(chain, trees), change)  # warms the trees outside the window
            with self.spy() as recorded:
                direct, explained = self.shown(derive(chain, trees), change)
            self.assertEqual(recorded, [])
            self.assertEqual(direct["lib/tool.py"]["kind"], "D4")
            self.assertIn("exact rename from src/tool.py, owned by code", direct["lib/tool.py"]["evidence"])
            self.assertEqual(explained["lib/tool.py"]["kind"], "D4")
            with self.subTest(case="spy_control"):
                with self.spy() as recorded, self.assertRaises(AssertionError):
                    read_tree(f.product, f.baseline)
                self.assertEqual(len(recorded), 1)
                self.assertEqual(Path(recorded[0][0]).name, "git")


if __name__ == "__main__":
    unittest.main()
