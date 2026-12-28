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
import sys
import unittest
from contextlib import contextmanager, nullcontext
from dataclasses import dataclass, replace
from pathlib import Path
from unittest import mock

from ssds.admission.engine import Admission, BoundaryRefused, integration_frame, shadow_boundary
from ssds.admission.genesis import admit_genesis, prepare_genesis
from ssds.admission.request import EntryInvalid, request_id, request_message
from ssds.content import Entry, Term, merge_text
from ssds.content.structure import decl_to_json
from ssds.content.git import read_tree
from ssds.derivation import F, Support, T, Workflow, cutover, derive, icommit_spec, queries, transformation_of
from ssds.derivation.frames import Transformation, frame_at, frame_of, frame_state
from ssds.derivation.support import native_continuation
from ssds.dispatcher.effects import IntegrationCommitWriter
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
from ._scenario import HUMAN_B, Scenario, attested, content, judgment, on_record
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
        (s1's ``scope_id`` and ``rev`` under S2); Y's declaration delta equals X's. The structure clause alone is
        discriminated by ``test_structure_clause_older_head_rebase_at_admission`` and
        ``test_structure_clause_native_continuation_binds_once`` below."""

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

    def test_structure_clause_older_head_rebase_at_admission(self):
        """Q09's structure clause alone (check B2 of d4dc9c8f, F-Q09-MECHANISM); cases_s5_7.py
        structure_changed_does_not_count (False); Manual §7.6 ("with the same structure"; Rebase: "a structural record
        also needs unchanged proposed structure"); catalogue §7.6 condition 2, ``Δ_Σ(X) = Δ_Σ(X_0)``.

        History, every step through the real owners: an ordinary admitted change Z moves ``design``'s scope from
        ``path`` to ``file`` (head ``H0`` to ``H1``); the carrier X (base ``H1``) restores ``path`` and writes
        ``design.md``, so ``Δ_Σ(X) = {(design, scope)}``. The Dispatcher's rerun writer writes ``icommit(X, H0)``, the
        merge-branch rebase ``X'`` onto the older admitted head ``H0`` (catalogue §8.3 step 2: ``B'`` an admitted head),
        and j, an ACCEPTANCE of s1, declares frame ``X'``. ``H0`` already holds ``path``, so ``Δ_Σ(X') = {}``. The head
        never moves the manifest after X's result (no I1 end 3), Admission integrates ``Y = X`` (unmoved), and j names
        the very triple ``Y`` integrates, in X's own enactment, current in ``D_n[X]``: only the structure differs.

        Positive controls: j is a witness in its own frame ``D_n[X']``; X's own j2 in frame X makes condition 3 hold,
        integrates and binds, while j never binds."""

        manifest = ".ssds/manifest.toml"
        path, file = 'scope = [{ path = "design.md" }]', 'scope = [{ file = "design.md" }]'
        with fixture() as f:
            h0 = f.head()
            f.prepare_change("concurrent", path, file)  # Z: an ordinary admitted declaration change, not on s1
            f.review()
            f.publish_change()
            h1 = f.head()
            f.proposal()
            m1 = f.state().h.tree(f.state().n)[manifest].data.decode()
            f.prepare(files={"design.md": "# Design\n\nThe carrier's own change.\n",
                             manifest: m1.replace(file, path) + "# the carrier's note\n"})
            f.cutover()
            s = f.state()
            x = transformation_of(s, f.x)
            spec = icommit_spec(x, h0, f.trees, manifest, "demo")
            y = transformation_id(h0, spec.commit)
            written = IntegrationCommitWriter(f.product, governed_product=f.governed).write(spec, y)
            xp = Transformation(y, h0, spec.commit, (), f.x)
            rebased = frame_at(s.h, s.n, xp, s.enactment(f.x))
            triple = {"subject": "s1", "scope_id": rebased.view.scope_id("s1"), "rev": rebased.view.rev("s1")}
            j = record("ACCEPTANCE", target=triple, outcome="PASS", actor=f.human(), basis=[content("s1", triple["rev"])],
                       frame={"transformation": y, "base": h0, "candidate": spec.commit, "adopts": [], "rebases": f.x})
            got = f.by_human(*attested(j))
            self.assertIn(j["id"], got.admitted, got)
            f.review()
            s = f.state()
            final = integration_frame(f.cand, Support(s))
            with self.subTest(step="premise"):
                self.assertEqual((x.base, spec.branch, written), (h1, "merge", spec.commit))
                self.assertEqual((s.h.rebased(y, s.n), s.enactment(y)), (f.x, s.enactment(f.x)), "X's own enactment")
                self.assertIsNotNone(f.w().items.of(f.o.id).pending, "no I1 end: the head never moved the manifest")
                self.assertEqual((final.x.id, final.x.rebases), (f.x, None), "Y = X on the unmoved branch")
                self.assertEqual(j["target"], {"subject": "s1", "scope_id": final.view.scope_id("s1"),
                                               "rev": final.view.rev("s1")}, "j names the triple Y integrates")
                made_in = frame_at(s.h, s.position_of(j["id"]), transformation_of(s, y), s.enactment(y))
                self.assertEqual(made_in.structure_delta, {})
                self.assertEqual(final.structure_delta,
                                 {("design", "scope"): (Term(kind="path", file="design.md", arg=None),)})
                self.assertNotEqual(Support(frame_state(s.h, s.n, f.x, s)).current(j["id"]), 0, "j's basis holds")
                self.assertEqual(list(Support(s).prospective_witnesses(frame_state(s.h, s.n, y, s), "s1")), [j["id"]],
                                 "j is a witness under its own structure")
            with self.subTest(step="structure_only"):
                self.assertEqual((f.one().missing, f.one().acceptance), ((3,), None))
                self.assertFalse(Support(s).prospectively_accepted(f.x, "s1"))
                prior = s.tenure("s1")
                ref = f.ref()
                got = f.composed().admit(f.integrating_request())
                self.assertEqual((got.decision, set(got.reasons)), ("REJECT", {"ENACTMENT_CUTOVER"}), got)
                self.assertIsNone(f.last().entry["admission"]["integrates"])
                d = f.derive()
                self.assertEqual((d.s.mode_spec("s1"), d.s.tenure("s1"), f.ref()), (LEGACY, prior, ref))
                self.assertEqual(d.acceptances("s1"), [])
            with self.subTest(step="own_acceptance"):
                j2 = f.acceptance("s1", frame=f.frame())
                self.assertEqual(f.one().missing, ())
                k = f.publish_change()
                d = f.derive()
                self.assertEqual((d.s.mode_spec("s1"), d.s.tenure("s1")), (NATIVE, k))
                self.assertTrue(d.binds_tenure(j2["id"], "s1", k))
                self.assertFalse(d.binds_tenure(j["id"], "s1", k))
                self.assertEqual(d.acceptances("s1"), [j2["id"]])

    def test_structure_clause_native_continuation_binds_once(self):
        """``binds_tenure``'s structure clause alone (check B2 of d4dc9c8f): on ``/4`` a NATIVE s1 whose tenure restarts
        only because X changes its scope is no promotion, restoration or cutover (``native_continuation``), so no
        enactment proof filters its acceptances and catalogue §7.6 conditions 1-4 alone decide ``bind(j)`` (7b-iii-R5).
        Oracle: Manual §7.6, catalogue §7.6 condition 2; cases_s5_7.py structure_changed_does_not_count (False).

        The same older-head rebase as the test above: Z moves ``design``'s scope to ``file``; X restores ``path`` and
        widens s1's scope, so ``Δ_Σ(X) = {(s1, scope), (design, scope)}`` and ``Δ_Σ(X'_{H0}) = {(s1, scope)}``. j in
        frame ``X'`` and the control j2 in frame X name one triple; the integration of ``Y = X`` binds j2 and not j."""

        manifest = ".ssds/manifest.toml"
        path, file = 'scope = [{ path = "design.md" }]', 'scope = [{ file = "design.md" }]'
        narrow, wide = 'scope = [{ prefix = "pkg/" }]', 'scope = [{ prefix = "pkg/" }, { file = "pkg/a.py" }]'
        with fixture(source=NATIVE) as f:
            h0 = f.head()
            f.prepare_change("concurrent", path, file)
            f.review()
            f.publish_change()
            m1 = f.state().h.tree(f.state().n)[manifest].data.decode()
            f.prepare(files={manifest: m1.replace(file, path).replace(narrow, wide)})
            s = f.state()
            spec = icommit_spec(transformation_of(s, f.x), h0, f.trees, manifest, "demo")
            y = transformation_id(h0, spec.commit)
            IntegrationCommitWriter(f.product, governed_product=f.governed).write(spec, y)
            rebased = frame_at(s.h, s.n, Transformation(y, h0, spec.commit, (), f.x), s.enactment(f.x))
            triple = {"subject": "s1", "scope_id": rebased.view.scope_id("s1"), "rev": rebased.view.rev("s1")}
            j = record("ACCEPTANCE", target=triple, outcome="PASS", actor=f.human(), basis=[content("s1", triple["rev"])],
                       frame={"transformation": y, "base": h0, "candidate": spec.commit, "adopts": [], "rebases": f.x})
            got = f.by_human(*attested(j))
            self.assertIn(j["id"], got.admitted, got)
            j2 = f.acceptance("s1", frame=f.frame())
            f.review()
            s = f.state()
            with self.subTest(step="premise"):
                self.assertEqual(j["target"], j2["target"], "one triple")
                self.assertNotEqual(triple["scope_id"], s.view.scope_id("s1"), "s1's tenure restarts at integration")
                self.assertEqual(s.mode_spec("s1"), NATIVE)
                self.assertTrue(native_continuation(f.frame(), "s1"))
                self.assertEqual(set(rebased.structure_delta), {("s1", "scope")})
                self.assertEqual(set(f.frame().structure_delta), {("s1", "scope"), ("design", "scope")})
                self.assertNotEqual(Support(frame_state(s.h, s.n, f.x, s)).current(j["id"]), 0, "j's basis holds")
            k = f.publish_change()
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
    disposition half is not executed here: an ``ABSORB`` of this kind delta fails closed ``SCHEMA_UNSUPPORTED`` (F16;
    A12's owner); its "until realigned" is here. For a scope delta both are ``test_gate_lift_l9g4_residual``'s."""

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
            with self.subTest(until="realigned"):  # F16 stops only the adoption: restoring both fields needs no release
                path = f.product / MANIFEST
                changed = path.read_text()
                path.write_text(changed.replace('kind = "D2"\npart_of = "doc"', 'subject = false\npart_of = "doc"'))
                self.assertNotEqual(path.read_text(), changed)
                observed, n = commit(f.product, "the two declarations restored"), len(f.entries())
                rec = with_id({**finding(units=("arch",), note="n8 realignment carrier"), "actor": f.human()})
                got = f.admission.admit(f.human_request([rec]), observed)
                self.assertIn(rec["id"], got.admitted, got)
                self.assertEqual([e.entry["entry_kind"] for e in f.entries()[n:]], ["ABSORPTION", "ADMISSION"])
                back = f.derived()
                self.assertEqual((set(back.s.s0.quarantine), back.s.s0.affected_subjects), (set(), frozenset()))
                self.assertTrue(back.ok("doc"))
                self.assertEqual((back.s.cur("doc"), back.s.subject_triple("doc"), back.acceptances("doc"),
                                  back.s.view.structure.subj("doc.a")), (prior[0], prior[1], prior[2], prior[4]))
                self.assertEqual(back.s.h.sigma(back.s.n), support.s.h.sigma(support.s.n), "the structure never moved")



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
                # Q15-48: the producing task's integrating request at the composed Admission, its whole set: the
                # carrier has ended with no frame, as RP-63b's has (hand-back revision 4, R-L9g4-1)
                before = (len(f.entries()), f.head())
                got = f.composed().admit(f.integrating_request())
                self.assertEqual(got.decision, "REJECT", got)
                self.assertEqual(set(got.reasons), {"CONFORMANCE_FAILED", "OBLIGATION_PREDICATE_UNMET",
                                                    "STRUCT_MODE_MIXED"}, got)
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
                # with a second, passing ABSORB naming the element the request reaches the adoption check: F-Q12-4A12,
                # disposed at R-NB5 (Section18Findings::test_4a_12_superseded_by_another_absorb_reaches_the_adoption_check)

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
    """Q12 finding cells and their dispositions (R-NB5, L9g round 2). Each disposed cell pins the
    observed value, its docstring citing the governing text it conforms to; none is ``expectedFailure`` since L9g.4."""

    def test_2b_12_quarantined_keys_are_the_declared_units_four_parsed_keys(self):
        """F-Q12-2B12, disposed at L9g.4 (hand-back revision 4, reading R-L9g4-2): the account's literal, "a
        declaration holds only the fields written", was wrong. ``decl(T)`` maps a key to the value *parsed* from
        ``T`` (catalogue §1.2), and the parse gives every declared unit its ``role``, ``subject`` and ``scope``: §1.2
        marks ``subject`` "default true", and §1.1 gives every unit a scope and "a **role**, leaf or composite". So
        "a key absent from ``T`` has value ``⊥``" covers an undeclared unit and the keys with no default
        (``kind``, ``part_of``, ``renamed_from``). The defaults ``role = "leaf"`` and ``scope = []`` are written
        nowhere in the catalogue: they are the content owner's recorded reading, which the signed shadow ledger
        already adopted for ``role`` and ``subject``. Writing a default out is therefore no structural change."""

        sc = Scenario(TWO, {"arch.md": "a1\n", "impl.md": "i1\n"})
        sc.manifest = TWO + '\n    [[unit]]\n    id = "extra"\n    kind = "D3"\n    scope = [{ path = "extra.md" }]\n'
        sc.absorb({"extra.md": "x\n"})
        self.assertEqual(set(test_s3.view(sc).s.s0.quarantine), {("extra", k) for k in ("kind", "role", "scope", "subject")})
        from ssds.content.manifest import parse_manifest

        bare = b'schema = 1\n[[unit]]\nid = "extra"\nkind = "D3"\n'
        written = parse_manifest(bare + b'role = "leaf"\nsubject = true\nscope = []\n').decl
        self.assertEqual(parse_manifest(bare).decl, written, "a default written out is the same declaration")
        self.assertEqual(set(written), {("extra", k) for k in ("kind", "role", "scope", "subject")})

    def test_4a_12_superseded_by_another_absorb_reaches_the_adoption_check(self):
        """F-Q12-4A12, disposed at R-NB5 (round 2): the account's literal was wrong for this case; the observed value
        conforms. Row 4a-12 asserted, for every blocked case, ``"SCHEMA_UNSUPPORTED" not in decision.reasons`` ("step
        2 refused it first"). In ``superseded_by_another_absorb`` step 2 refuses only ``absorb_b``: ``absorb_a``
        supersedes the standing REJECT ``r1`` itself, and "only the ABSORB's own supersession excuses an objection"
        (Phase G plan GR25; ``engine.adoptable``), so ``absorb_a`` passes step 2 and names the adopted element. The
        adoption is then judged as authored (catalogue §8.3 step 4(a): "no change of a unit's kind or owning domain
        without a judgment by an actor qualified for its *current* domain"; F16, ``structural.adoption_codes``) and
        meets the kind change D3 -> D2, as the row's own control does (``reasons == ("SCHEMA_UNSUPPORTED",)``). The
        row's governed claim, ``absorb_b`` refused ``REF_DELTA`` and not admitted, is unchanged and asserted here and
        in ``Section18::test_4a_objections_at_admission``. Pinned observed: REJECT, reasons
        ``("SCHEMA_UNSUPPORTED",)``, refused exactly ``absorb_b: ("REF_DELTA",)`` and its attestation
        ``("REF_RECORD",)``, nothing admitted."""

        with holder(Section18Ledger) as f:
            target = f.kind_delta()
            element = {**target, "value": "D2"}
            r1 = f.disposition("REJECT", target)
            self.assertIn(r1["id"], f.submit(attested(r1)).admitted)
            absorb_a = f.disposition("ABSORB", target, supersedes=[r1["id"]])
            absorb_b = f.disposition("ABSORB", target)
            attesting_b = attested(absorb_b)[1]
            got = f.submit([*attested(absorb_a), *attested(absorb_b)], adopted=[element])
            self.assertEqual((got.decision, got.reasons, got.admitted), ("REJECT", ("SCHEMA_UNSUPPORTED",), ()), got)
            self.assertEqual(dict(got.refused), {absorb_b["id"]: ("REF_DELTA",), attesting_b["id"]: ("REF_RECORD",)})
            self.assertNotIn(absorb_a["id"], dict(got.refused), "absorb_a passes step 2 (GR25)")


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



def f9f_ii_iii_fixture():
    from . import test_phase_f_step9f_ii_iii

    return test_phase_f_step9f_ii_iii.Fixture


# -- slice 2b: Q13 (Manual §19 modes, transitions, refinement, reconstruction, L8i/L8j/L8k, F-GR29) -----------------

LEGACY_721 = {"mode": "LEGACY", "protocol": "7.2.1"}
UNGOVERNED_MODE = {"mode": "UNGOVERNED"}
NATIVE_1 = {"mode": "NATIVE", "ruleset": "ssds-rules/1"}
#: the ``admit_lifecycle`` signature gate's refusal (B-9, B-10): a bare message, not a problem list
SIGNATURE_GATE = r"^a lifecycle record needs its named human's verifying approval for this ledger, position and head$"


def step6():
    from . import test_phase_g_step6

    return test_phase_g_step6


def lifecycle_refusal(*problems: str) -> str:
    """The regex of ``admit_lifecycle``'s ``EntryInvalid`` (``the lifecycle record cannot be admitted: [<repr>...]``,
    table Q13 "Literal rule"), anchored at the end."""

    import re

    return re.escape("[" + ", ".join(repr(p) for p in problems) + "]") + "$"


class GenesisModes(step6().Guard, RequestFixture):
    """B-14/B-15's fixture (table Q13 §B): ``RequestFixture``'s product on the plain genesis ``MANIFEST`` with fixture
    genesis ``MODES`` (``SHADOW_MODES`` widened to the four modes, as ``test_phase_g_step8c_ii.UnclassifiedExternal``
    does on its pinned manifest). No tests of its own (used through ``holder()``)."""

    MODES = {"guide": NATIVE_1, "*": UNGOVERNED_MODE}

    def setUp(self) -> None:
        GenesisFixture.setUp(self)
        with mock.patch("ssds.admission.genesis.SHADOW_MODES", ("LEGACY", "UNGOVERNED", "NATIVE", "UNCLASSIFIED")):
            self.prepared = prepare_genesis(self.spec(modes=self.MODES), self.home, self.trees)
            if self.prepared.valid:
                admit_genesis(self.home, "demo", sshsig(self.private, self.prepared.message))
        if self.prepared.valid:
            self.admission = Admission(self.home, "demo", self.trees)
            self.issuer = self.register_issue_key()

    def derive(self):
        return derive(read_chain(self.home.ledger_repository("demo"), "demo"), self.trees)


def signed_human(f, records, **overrides) -> dict:
    """A request of ``records`` at ``f``'s head, bound by its human's signature (step 6's ``Adopting.signed``)."""

    req = f.request(list(records), base_position=len(f.entries()) - 1, **overrides)
    req["binding"] = {"human": {"actor": f.human(), "signature": sshsig(f.private, request_message(req))}}
    return req


class Section19ModeObject(unittest.TestCase):
    """Q13 block A (table Q13 §A; GR28, plan §10 D1, catalogue §4.1): the closed mode object and a reconstruction
    proposal's basis, refused at the signed writers."""

    def test_open_mode_refused_at_admit_lifecycle(self):
        """A-2: an open ``mode`` is refused by ``Admission.admit_lifecycle``'s MODE_TRANSITION branch with
        ``SCHEMA_RECORD``; the closed ``LEGACY`` form on the same fixture is admitted and ends the tenure
        (``test_phase_g_step6::ModeTransition::test_it_acts_at_its_admission_and_ends_the_tenure``'s oracle)."""

        message = r"cannot be admitted: \['SCHEMA_RECORD: kind field mode outside its grammar'\]$"
        for case, mode in (("extra_member", {**LEGACY_721, "note": "x"}), ("legacy_without_protocol", {"mode": "LEGACY"}),
                           ("not_an_object", "LEGACY")):
            with self.subTest(case=case), holder(step6().ModeTransition) as f:
                before = len(f.entries())
                with self.assertRaisesRegex(EntryInvalid, message):
                    f.transition(f.opted(), "code", mode)
                self.assertEqual(len(f.entries()), before)
                self.assertEqual(f.derive().s.mode("code"), "UNGOVERNED")
        with self.subTest(case="closed_legacy"), holder(step6().ModeTransition) as f:
            position = f.transition(f.opted(), "code", LEGACY_721)
            s = f.derive().s
            self.assertEqual((s.h.mode(position - 1, "code")["mode"], s.mode("code")), ("UNGOVERNED", "LEGACY"))
            self.assertEqual(s.tenure("code"), position)

    def test_reconstruction_execution_basis_refused_at_admit(self):
        """A-3 (catalogue §4.1; GR15's closure; plan §3.6 6a): a ``RECONSTRUCTION_PROPOSAL`` with an ``execution``
        basis is refused ``SCHEMA_RECORD`` by ``admission.checks.record_problems`` through ``Admission.admit``."""

        with self.subTest(case="execution_basis"), holder(step6().ReconstructionProposals) as f:
            rec = with_id({**record("RECONSTRUCTION_PROPOSAL", target={"units": ["guide.intro"]}, outcome="PROPOSED",
                                    basis=[{"mode": "execution", "target": {}, "class": "CONSUMER:REALIZATION"}]),
                           "actor": f.human()})
            decision = f.admission.admit(f.human_request([rec]), f.baseline)
            self.assertNotIn(rec["id"], decision.admitted)
            self.assertIn("SCHEMA_RECORD", dict(decision.refused).get(rec["id"], ()), decision)


class Section19Transitions(unittest.TestCase):
    """Q13 block B (table Q13 §B; GR29, Manual §3.5, the §3.6 6b row): each GR29 refusal at the signed lifecycle
    writer names its exact production reason (``mode_moves.subject_mode_problems`` or the ``admit_lifecycle``
    signature gate). No catalogue token is allocated to these refusals (table "Key finding for block B"), so the
    oracle is the exact message; a token allocation belongs first to the catalogue §8.4 / R160-R198 owner."""

    def test_each_gr29_refusal_names_its_reason(self):
        """B-1..B-11, replacing ``test_phase_g_step6::ModeTransition::test_the_refusals``' bare ``EntryInvalid``
        (kept); B-11 is the plan row's ``ssds.policy`` case, absent from today's."""

        from_native = lifecycle_refusal("a transition to or from NATIVE is a cutover or a rollback (step 7)")
        with holder(step6().ModeTransition) as f:
            _, stranger = human_key(f.root, "stranger")
            cases = (
                ("a_part", "guide.intro", LEGACY_721, {},
                 lifecycle_refusal("'guide.intro' is not an effective subject at the held head (a part has no mode)")),
                ("an_absent_unit", "nowhere", LEGACY_721, {},
                 lifecycle_refusal("'nowhere' is not an effective subject at the held head (a part has no mode)")),
                ("the_reserved_leaf", "ssds.unclassified", LEGACY_721, {},
                 lifecycle_refusal("a UNCLASSIFIED subject's mode is not changed by a MODE_TRANSITION")),
                ("the_manifest", "ssds.manifest", LEGACY_721, {},
                 lifecycle_refusal("a MANIFEST subject's mode is not changed by a MODE_TRANSITION")),
                ("the_same_mode", "code", UNGOVERNED_MODE, {}, lifecycle_refusal("code is already in that mode")),
                ("from_native", "guide", LEGACY_721, {}, from_native),
                ("to_native", "code", NATIVE_1, {}, from_native),
                ("to_unclassified", "code", {"mode": "UNCLASSIFIED"}, {},
                 lifecycle_refusal("UNCLASSIFIED has no derived meaning for a subject yet")),
                ("an_agent", "code", LEGACY_721, {"actor": "agent:x", "actor_class": "AGENT"}, SIGNATURE_GATE),
                ("an_unregistered_human", "code", LEGACY_721,
                 {"actor": human_key_id(stranger), "private": f.root / "stranger"}, SIGNATURE_GATE),
                ("the_policy_unit", "ssds.policy", LEGACY_721, {},
                 lifecycle_refusal("a POLICY subject's mode is not changed by a MODE_TRANSITION")),
            )
            admission = f.opted()
            for case, subject, mode, extra, expected in cases:
                with self.subTest(case=case):
                    before = (len(f.entries()), dict(f.derive().s.h.modes(f.derive().s.n)))
                    with self.assertRaisesRegex(EntryInvalid, expected):
                        f.transition(admission, subject, mode, **extra)
                    self.assertEqual((len(f.entries()), dict(f.derive().s.h.modes(f.derive().s.n))), before)

    def test_unmoved_kinds_on_signed_ledgers(self):
        """B-12..B-15 (GR29; §20.1-§20.2; GR2): the ``UnmovedKinds`` stub rows on real signed ledgers: an EXTERNAL
        subject and the POLICY kind keep their modes, an UNCLASSIFIED source is refused, and a current mode outside
        GR28's forms fails closed."""

        with self.subTest(case="external"), holder(type("_ExternalGuard", (step6().Guard, step8c_ii.External), {})) as f:
            before = len(f.entries())
            with self.assertRaisesRegex(EntryInvalid,
                                        lifecycle_refusal("a EXTERNAL subject's mode is not changed by a MODE_TRANSITION")):
                f.transition(f.opted(), "model", LEGACY_721)
            self.assertEqual(len(f.entries()), before)
            self.assertEqual(f.state().s.mode("model"), "UNGOVERNED")
        with self.subTest(case="policy"), holder(step6().ModeTransition) as f:
            before = len(f.entries())
            with self.assertRaisesRegex(EntryInvalid,
                                        lifecycle_refusal("a POLICY subject's mode is not changed by a MODE_TRANSITION")):
                f.transition(f.opted(), "ssds.policy", LEGACY_721)
            self.assertEqual(len(f.entries()), before)
        modes = {"unclassified_source": {"mode": "UNCLASSIFIED"},
                 "open_source_mode": {"mode": "LEGACY", "ruleset": "ssds-rules/1"}}
        for case, (target, expected) in {
                "unclassified_source": (LEGACY_721, lifecycle_refusal("UNCLASSIFIED has no derived meaning for a subject yet")),
                "open_source_mode": ({"mode": "LEGACY", "protocol": "8"}, lifecycle_refusal(
                    "code's current mode {'mode': 'LEGACY', 'ruleset': 'ssds-rules/1'} is outside the closed mode forms"))
        }.items():
            with self.subTest(case=case), holder(GenesisModes, MODES={"guide": NATIVE_1, "code": modes[case],
                                                                         "*": UNGOVERNED_MODE}) as f:
                if case == "open_source_mode":
                    # the table's precondition fails: fixture genesis refuses the open form, so that refusal is the
                    # receipt and the ``UnmovedKinds`` stub row (B-16) stays LIMITED (table B-15, Note 7)
                    self.assertFalse(f.prepared.valid)
                    self.assertEqual(f.prepared.problems, ("LEGACY mode of code names no protocol p",))
                    self.assertFalse(f.home.ledger_repository("demo").exists())
                    continue
                self.assertTrue(f.prepared.valid, f.prepared.problems)
                before = len(f.entries())
                with self.assertRaisesRegex(EntryInvalid, expected):
                    f.transition(f.opted(), "code", target)
                self.assertEqual(len(f.entries()), before)


class Section19Guard(unittest.TestCase):
    """Q13 B-17 (the §3.6 6b row: "a ``KEY_LIFECYCLE`` and the recovery kinds still admitted as before"; GR9;
    catalogue §22.1): the MODE_TRANSITION opt-in keeps Phase F's lifecycle kinds."""

    def test_opt_in_keeps_phase_f_kinds(self):
        from . import test_phase_f_step7a as f7a

        for case in ("key_lifecycle", "lineage_retirement"):
            with self.subTest(case=case), holder(f7a.Retirement) as f:
                admission = Admission(f.home, "demo", f.trees, lifecycle_kinds=frozenset({"MODE_TRANSITION"}))
                f.admission = admission
                if case == "key_lifecycle":
                    self.assertGreater(f.lifecycle("REGISTER", f.issuer_at("opted").trust_root()), 0)
                else:
                    before = f.entries()
                    position = f.retire(admission=admission)
                    self.assertEqual(position, len(before))
                    last = f.entries()[-1].entry
                    self.assertEqual((last["obs"], last["lifecycle"]["kind"]), (None, "LINEAGE_RETIREMENT"))
                    self.assertEqual(f.state(), "RETIRED")


class Section19Refinement(unittest.TestCase):
    """Q13 C-1 (Manual §19.3: "every validity reliance on a part routes to the subject"): after a byte-preserving
    refinement adopted at Admission, a signed acceptance's ``validity`` entry on the new part depends on the
    subject's validity (``Support.static_deps``)."""

    def test_validity_on_refined_part_routes_to_subject(self):
        from ._scenario import validity

        with self.subTest(case="refined_part"), holder(step6().RefinementAndLockOne) as f:
            from .test_admission_genesis import MANIFEST as GENESIS_MANIFEST

            f.accept("guide")
            obs = f.foreign(GENESIS_MANIFEST + step6().REFINED_PART, "a part declared")
            decision = f.adopt(obs)
            self.assertEqual((decision.decision, decision.reasons), ("ACCEPT", ()), decision)
            s = f.chain_state().s
            code, scope, rev = s.subject_triple("code")
            z = with_id({**record("ACCEPTANCE", target={"subject": code, "scope_id": scope, "rev": rev}, outcome="PASS",
                                  basis=[content("code", rev), validity("guide.usage", s.view.rev("guide.usage"))]),
                         "actor": f.human()})
            got = f.real.admit(f.signed(attested(z), base_commit=obs), obs)
            self.assertIn(z["id"], got.admitted, got)
            deps = f.chain_state().static_deps(("current", z["id"]))
            self.assertIn(("valid", "guide"), deps)
            self.assertNotIn(("valid", "guide.usage"), deps)


class Section19Proposals(unittest.TestCase):
    """Q13 D-2/D-3 (Manual §19.9 Case D; GR30): reconstruction proposals on a signed ledger."""

    def test_case_d_on_signed_ledger(self):
        """D-2: a production edit observed through Admission makes non-current exactly the proposal whose basis
        named the edited unit (``Support.current``)."""

        with self.subTest(case="code_edit"), holder(step6().ReconstructionProposals) as f:
            s = derive(read_chain(f.home.ledger_repository("demo"), "demo"), f.trees).s
            p_code = with_id({**record("RECONSTRUCTION_PROPOSAL", target={"units": ["code"]}, outcome="PROPOSED",
                                       basis=[content("code", s.view.rev("code"))]), "actor": f.human()})
            p_guide = with_id({**record("RECONSTRUCTION_PROPOSAL", target={"units": ["guide"]}, outcome="PROPOSED",
                                        basis=[content("guide", s.view.rev("guide"))]), "actor": f.human()})
            got = f.admission.admit(f.human_request([p_code, p_guide]), f.baseline)
            self.assertEqual(sorted(got.admitted), sorted([p_code["id"], p_guide["id"]]), got)
            d = derive(read_chain(f.home.ledger_repository("demo"), "demo"), f.trees)
            self.assertEqual((d.current(p_code["id"]), d.current(p_guide["id"])), (T, T))
            (f.product / "src" / "tool.py").write_text("import os\nimport sys\n")
            obs = commit(f.product, "a production edit")
            real = Admission(f.home, "demo", f.trees, product=f.product)
            note = with_id({**finding(note="edit"), "actor": f.human()})  # the Adopting.foreign pattern
            observed = real.admit(signed_human(f, [note], base_commit=obs), obs)
            self.assertIn(note["id"], observed.admitted, observed)
            d = derive(read_chain(f.home.ledger_repository("demo"), "demo"), f.trees)
            self.assertNotEqual(d.s.view.rev("code"), s.view.rev("code"), "the edit was absorbed")
            self.assertEqual((d.current(p_code["id"]), d.current(p_guide["id"])), (F, T))

    def test_reserved_leaf_targets_disclosed(self):
        """D-3 (GR30, disclosed): a reserved leaf is admitted as a proposal's target (no status is derived for it:
        ``reconstruction_status`` excludes reserved units, L8j). A characterization of GR30's disclosure."""

        for leaf in ("ssds.unclassified", "ssds.manifest", "ssds.policy"):
            with self.subTest(case=leaf), holder(step6().ReconstructionProposals) as f:
                rec = f.proposal([leaf])
                decision = f.admission.admit(f.human_request([rec]), f.baseline)
                self.assertIn(rec["id"], decision.admitted, decision)


class Section19Exclusions(unittest.TestCase):
    """Q13 block E (SC-G2/SD-125; SD-111). E-1, E-3 and E-4 run as A21's cells in
    ``test_a21_reliance`` (schema-2 ``/4``; SD-313, SD-319); E-6 stays BLOCKED (SD-111; no test)."""

    def test_sc_g2_today_pins_f(self):
        """E-2, characterization only: catalogue §5.5's F for a NATIVE consumer resting on a LEGACY subject without
        an import, on this frozen fixture's system, where A21 is not in force (R-3, SD-313). A21 (SD-125) makes it P
        on schema-2 /4 only; that is E-1 in ``test_a21_reliance``. This pins the frozen F, not P."""

        from ._scenario import validity

        with self.subTest(case="native_consumer_no_import"), holder(step6().ModeTransition) as f:
            f.transition(f.opted(), "code", LEGACY_721)
            d = f.derive()
            g, scope, rev = d.s.subject_triple("guide")
            acc = with_id({**record("ACCEPTANCE", target={"subject": g, "scope_id": scope, "rev": rev}, outcome="PASS",
                                    basis=[content("guide", rev), validity("code", d.s.view.rev("code"))]),
                           "actor": f.human()})
            got = f.admission.admit(signed_human(f, attested(acc)), f.baseline)
            d = f.derive()
            self.assertEqual(d.valid("code"), F)
            # today's F surfaces at the writer: the acceptance is refused ``STALE_BASIS`` (``admission/currency.py``),
            # so it has no derived currency; the table's "admitted, ``current == F``" was corrected at R-NB5
            # (F-Q13-E2: Section19Findings::test_e_2_native_consumer_is_refused_stale_basis)
            self.assertEqual(dict(got.refused).get(acc["id"]), ("STALE_BASIS",), got)
            self.assertNotIn(acc["id"], d.s.records)



def gr29():
    from . import test_gate_lift_gr29_freeze

    return test_gate_lift_gr29_freeze


def l8j():
    from . import test_gate_lift_l8j

    return test_gate_lift_l8j


class Section19L8j(unittest.TestCase):
    """Q13 block G (table Q13 §G; Manual §3.4, §19.3; catalogue §5.10(a); A11; the L8j draft)."""

    def test_envelope_base_before_issue(self):
        """G-5 (hand-back revision 4, R-L9g4-7): the request base and the issue position are independent lower bounds
        (the L8j draft; its recheck of ``b362b567``), so a base one position before the issue, with the subject's
        scope uninterrupted, refuses nothing by itself."""

        from .test_gate_lift_l8j_bindings import InvestigatorReconstruction

        for back in (1, 0):
            with self.subTest(positions_before_issue=back), holder(InvestigatorReconstruction) as f:
                issued = f.issue("MANUAL")
                proposal, result = f.status_proposal(issued), f.own_result(issued)
                request = f.envelope_request(issued, [proposal, result])
                request = {**request, "base_position": issued.envelope["issued_at_position"] - back}
                got = f.real.admit(request, f.observed)
                self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
                self.assertTrue({proposal["id"], result["id"]} <= set(got.admitted), got)

    def test_supersession_by_author_only(self):
        """G-1 (§19.3: "only the status proposal's own author supersedes it", ``admission.authorize``): a peer's
        proposal superseding the owner's is refused ``AUTH_SUPERSEDES`` and the owner's keeps counting."""

        from ssds.derivation import reconstruction_status

        for case, owners in (("peer_over_owner", "RECONSTRUCTED"), ("peer_over_owner_low", "OPAQUE")):
            with self.subTest(case=case), holder(l8j().SignedReconstruction) as f:
                high = f.proposal(owners)
                f.assert_admitted(f.submit(high), high)
                over = f.proposal("PARTIAL", actor=f.peer, supersedes=(high["id"],))
                result = f.submit(over, actor=f.peer, key=f.peer_key)
                self.assertEqual(dict(result.refused).get(over["id"]), ("AUTH_SUPERSEDES",), result)
                status = reconstruction_status(f.chain_state(), "guide")
                self.assertIn(high["id"], status.counting, status)
                self.assertNotIn(over["id"], f.chain_state().s.records)

    def test_status_proposal_carries_no_independence_requirement(self):
        """G-2 (catalogue §5.10(a) REQUIREMENT; A11; L8j draft "Cover non-authorship independence exemption"): a
        status proposal admitted with no ``NON_AUTHORSHIP_ATTESTATION`` has no independence requirement and counts;
        an ACCEPTANCE by the same human carries one."""

        with holder(l8j().SignedReconstruction) as f:
            high = f.proposal("RECONSTRUCTED")
            f.assert_admitted(f.submit(high), high)
            d = f.chain_state()
            with self.subTest(case="proposal"):
                self.assertIs(d.j.requirement(d.s.record(high["id"])), False)
                self.assertIs(d.j.nonind(high["id"]), False)
                self.assertEqual(f.status().counting, (high["id"],))
            with self.subTest(case="acceptance_contrast"):
                g, scope, rev = d.s.subject_triple("guide")
                acceptance = record("ACCEPTANCE", target={"subject": g, "scope_id": scope, "rev": rev},
                                    outcome="PASS", basis=[content("guide", rev)], actor=f.human())
                self.assertIs(d.j.requirement(acceptance), True)

    def test_cyclic_walk_terminates(self):
        """G-3 (L8j draft item 3: "terminate cyclic walks"; A11), at ``reconstruction_status`` (DERIV, the family's
        boundary): a part cycle with no bridge returns ``OPAQUE``; adding the bridge reconstructs."""

        from ssds.derivation import ReconstructionStatus, reconstruction_status

        from . import test_gate_lift_l8j_revisions as rv

        for case in ("cycle_only", "cycle_then_bridge"):
            with self.subTest(case=case):
                sc = Scenario(step6().PARTS, step6().PARTS_FILES)
                first = rv.revisions(sc)
                rec = rv.proposal(sc)
                middle = rv.change(sc, "second")
                last = rv.change(sc, "third")
                rv.edge(sc, rv.SUBJECT, first[rv.SUBJECT], last[rv.SUBJECT])
                rv.edge(sc, rv.PART, first[rv.PART], middle[rv.PART])
                rv.edge(sc, rv.PART, middle[rv.PART], first[rv.PART], "REPRESENTATION")
                if case == "cycle_only":
                    self.assertEqual(reconstruction_status(sc.derive(), rv.SUBJECT), ReconstructionStatus("OPAQUE"))
                else:
                    rv.edge(sc, rv.PART, middle[rv.PART], last[rv.PART])
                    self.assertEqual(reconstruction_status(sc.derive(), rv.SUBJECT),
                                     ReconstructionStatus("RECONSTRUCTED", (rec["id"],)))

    def test_designation_removal_signed(self):
        """G-4 (L8j draft: "a configured human whose designation is removed"; §27.1): on the signed ledger, a policy
        adoption removing the peer's D3 acceptor designation changes counting at the new head and leaves the prefix.
        The adoption is appended below Admission (``test_gate_lift_l8c.adopt_policy``'s pattern: Admission admits no
        ``RULESET_ADOPTION``); the consumer, ``reconstruction_status``, is real."""

        import hashlib

        from ssds.derivation import ReconstructionStatus, reconstruction_status
        from ssds.ledger.append import HostKey, append_entry, write_checkpoint
        from ssds.ledger.qualification import FileWitness

        from ._fixtures import entry

        with self.subTest(case="peer_removed"), holder(l8j().SignedReconstruction) as f:
            low = f.proposal("PARTIAL", actor=f.peer)
            f.assert_admitted(f.submit(low, actor=f.peer, key=f.peer_key), low)
            high = f.proposal("RECONSTRUCTED")
            f.assert_admitted(f.submit(high), high)
            before = f.chain_state().s.n
            prefix = f.status()
            self.assertEqual(prefix.status, "PARTIAL", prefix)
            self.assertEqual(set(prefix.counting), {high["id"], low["id"]}, prefix)
            policy = (f.product / ".ssds" / "policy.toml").read_text()
            data = policy.replace(f'acceptors = ["{f.human()}", "{f.peer}"]', f'acceptors = ["{f.human()}"]').encode()
            self.assertNotEqual(data, policy.encode(), "the designation is removed")
            digest = "sha256:" + hashlib.sha256(data).hexdigest()
            s = f.chain_state().s
            old = s.h.ruleset(s.n)
            rec = record("RULESET_ADOPTION", target=None, actor=f.human(),
                         fields={"system": old["system"], "policy": digest, "analyzers": ["ssds.analyzer.python/1"]})
            last = f.entries()[-1]
            key = HostKey.from_private_bytes((f.home.root / "keys" / "admission" / "demo.ed25519").read_bytes())
            made = append_entry(f.home.ledger_repository("demo"),
                                entry("demo", last.position + 1, last.digest, key, lifecycle=rec, obs=s.h.head(s.n)),
                                key, last.commit, objects={digest: data})
            write_checkpoint(FileWitness(f.home.witness_root), made.checkpoint)
            self.assertEqual(f.status(), ReconstructionStatus("RECONSTRUCTED", (high["id"],), (low["id"],)))
            chain = read_chain(f.home.ledger_repository("demo"), "demo")
            self.assertEqual(reconstruction_status(derive(chain, f.trees, before), "guide"), prefix, "the prefix")


class Section19Freeze(unittest.TestCase):
    """Q13 block I (table Q13 §I; Manual §5.3, §19.4; catalogue §8.3 4(b); F-GR29 review N4): the whole-subject
    freeze's controls in every direction, before ``/3`` and on ``/2``."""

    def test_resolved_challenge_every_direction(self):
        """I-2 (§5.3; §19.4): a withdrawn or DISMISSED challenge leaves the subject CLEAR in all three directions."""

        from ssds.derivation.state import triple_key

        g = gr29()
        for source, target in g.DIRECTIONS:
            for resolution in ("WITHDRAWAL", "DISMISSED"):
                with self.subTest(case=f"{source['mode']}->{target}x{resolution}"), g.signed_fixture(source) as f:
                    ch = g.establish(f, "BLOCKED")
                    verdict = (record("WITHDRAWAL", target={"record": ch["id"]}, actor=f.human())
                               if resolution == "WITHDRAWAL" else g.adjudication(ch["id"], "DISMISSED", actor=f.human()))
                    got = f.by_human(*attested(verdict))
                    self.assertIn(verdict["id"], got.admitted, got)
                    self.assertEqual(f.state().status1(triple_key(*f.state().subject_triple("s1"))), "CLEAR")
                    release = f.release("s1") if source["mode"] == "LEGACY" else None
                    position = f.transition("s1", target, release)
                    self.assertEqual(dict(f.state().mode_spec("s1")), target)
                    self.assertEqual(f.state().tenure("s1"), position)

    def test_sibling_every_direction(self):
        """I-3 (§8.3 4(b)): a frozen sibling leaves s1 free in all three directions, under each frozen status."""

        from ssds.derivation.state import triple_key

        g = gr29()
        for source, target in g.DIRECTIONS:
            for status in g.FROZEN_STATUSES:
                with self.subTest(case=f"{source['mode']}->{target}x{status}"), g.signed_fixture(source) as f:
                    g.establish(f, status, "design")
                    design_tenure = f.state().tenure("design")
                    release = f.release("s1") if source["mode"] == "LEGACY" else None
                    position = f.transition("s1", target, release)
                    after = f.state()
                    self.assertEqual(dict(after.mode_spec("s1")), target)
                    self.assertEqual(after.tenure("s1"), position)
                    self.assertEqual(after.status1(triple_key(*after.subject_triple("design"))), status)
                    self.assertEqual(after.tenure("design"), design_tenure)

    def test_pre3_every_frozen_status(self):
        """I-4 (``/1``) and I-5 (``ssds-rules/2``) (§19.4; catalogue §8.3 4(b), overrides included; "on every system",
        ``engine.py``): each frozen status refuses each direction with the exact ``FREEZE_SOURCE`` reason, with no
        append and the mode and tenure unchanged."""

        from ssds.derivation.state import triple_key

        from . import test_gate_lift_gr29_freeze_pre3 as pre3
        from .test_gate_lift_l8k_subject_transition import OTHER_LEGACY

        directions = (("U->L", None, LEGACY_721), ("L->U", LEGACY_721, UNGOVERNED_MODE), ("L->L'", LEGACY_721, OTHER_LEGACY))
        for status in gr29().FROZEN_STATUSES:
            for name, start, target in directions:
                with self.subTest(case=f"ssds-rules/1x{status}x{name}"), holder(pre3.Pre3Freeze) as f:
                    if start is not None:
                        f.transition(f.opted(), "code", start)
                    ch, decision = f.block("code")
                    self.assertIn(ch, decision.admitted, decision)
                    if status == "PROVISIONAL":
                        override = record("RISK_OVERRIDE", target={"record": ch}, actor=f.human(),
                                          fields={"continuation": {"subjects": ["code"], "items": [], "kinds": []}})
                        got = f.admission.admit(signed_human(f, [override]), f.baseline)
                        self.assertIn(override["id"], got.admitted, got)
                    elif status == "REVOKED":
                        verdict = gr29().adjudication(ch, "UPHELD", actor=f.human())
                        got = f.admission.admit(signed_human(f, attested(verdict)), f.baseline)
                        self.assertIn(verdict["id"], got.admitted, got)
                    s = f.derive().s
                    self.assertEqual(s.status1(triple_key(*s.subject_triple("code"))), status)
                    before = (len(f.entries()), s.mode_spec("code"), s.tenure("code"))
                    with self.assertRaises(EntryInvalid) as caught:
                        f.transition(f.opted(), "code", target)
                    self.assertEqual(str(caught.exception), gr29().FROZEN_MESSAGE)
                    s = f.derive().s
                    self.assertEqual((len(f.entries()), s.mode_spec("code"), s.tenure("code")), before)
        for status in gr29().FROZEN_STATUSES:
            for source, target in gr29().DIRECTIONS:
                with self.subTest(case=f"ssds-rules/2x{status}x{source['mode']}->{target}"), \
                        holder(Subject2, MODES={**Subject2.MODES, "s1": source}) as f:
                    f.set_ref()
                    gr29().establish(f, status)
                    before = gr29().snapshot(f)
                    with self.assertRaises(EntryInvalid) as caught:
                        f.transition("s1", target)
                    self.assertEqual(str(caught.exception), gr29().FROZEN_MESSAGE)
                    self.assertEqual(gr29().snapshot(f), before)

    def test_n4_controls(self):
        """I-6/I-7 (catalogue §5.3, §8.3 4(b) "its current revision"; F-GR29 review N4): an open non-blocking
        challenge does not freeze, nor does a challenge of a superseded revision."""

        from ssds.derivation.state import triple_key

        from ._scenario import challenge

        g = gr29()
        with self.subTest(case="non_blocking"), g.signed_fixture() as f:
            triple = dict(zip(("subject", "scope_id", "rev"), f.state().subject_triple("s1")))
            ch = challenge(triple, blocking=False, actor=f.human())
            got = f.by_human(ch)
            self.assertIn(ch["id"], got.admitted, got)
            self.assertEqual(f.state().status1(triple_key(*f.state().subject_triple("s1"))), "CLEAR")
            position = f.transition("s1", UNGOVERNED_MODE, f.release("s1"))
            self.assertEqual(f.state().tenure("s1"), position)
        with self.subTest(case="superseded_revision"), g.signed_fixture() as f:
            g.establish(f, "BLOCKED")
            t0 = f.state().subject_triple("s1")
            f.prepare_candidate("demote", {"pkg/a.py": "a = 2\n"})
            f.review()
            f.publish_change()
            t1 = f.state().subject_triple("s1")
            self.assertNotEqual(t1, t0)
            self.assertEqual(f.state().status1(triple_key(*t0)), "BLOCKED")
            self.assertEqual(f.state().status1(triple_key(*t1)), "CLEAR")
            position = f.transition("s1", UNGOVERNED_MODE, f.release("s1"))
            self.assertEqual(f.state().tenure("s1"), position)


class Subject2(l8k_subject.WholeSubjectTransition):
    """I-5's fixture: ``WholeSubjectTransition`` on ``ssds-rules/2`` (no release is needed there:
    ``subject_release_problems`` runs only on ``JOINT_FIXTURE_SYSTEMS``). Its inherited test is disabled."""

    SYSTEM = "ssds-rules/2"
    MODES = {"*": UNGOVERNED_MODE, "s1": LEGACY_721, "plan.work": {"mode": "NATIVE", "ruleset": "ssds-rules/2"}}
    test_direct_proof_changes_protocol_and_leaves_only_with_fresh_approval = None
    test_release_can_be_carried_through_actual_signed_promotion = None



def prepare_unchecked(f, item, files):
    """``SignedCarrier.prepare_candidate``'s first five lines without its ``assertTrue(frame.exists)`` (table Q13 §H
    "Fixtures for H"): the submitted result is admitted, and the frame is returned whether or not it exists."""

    f.item = f"plan.work.{item}"
    f.o = next(i.obligation for i in f.w().items.all if i.unit == f.item)
    f.task = f.issue_for(f.o)
    f.result, f.x = f.submission(f.task, files, slots=l8i.AUTHOR_SLOTS)
    got = f.admit(f.signed(f.task, [f.result]))
    f.assertIn(f.result["id"], got.admitted, got)
    f.cand = f.result["target"]["candidate"]
    return f.frame()


def manifest_with(f, before, after) -> dict:
    manifest = (f.product / ".ssds/manifest.toml").read_text()
    f.assertIn(before, manifest)
    return {".ssds/manifest.toml": manifest.replace(before, after)}


def unit_findings(frame) -> set:
    return {(x.code, x.unit) for x in frame.structural.findings}


KIND_CHANGE = "a kind or domain change needs the old owner's release (Q-F6 (ii))"
PEER = '\n[[unit]]\nid = "peer"\npart_of = "s1"\nsubject = false\nscope = [{ file = "pkg/peer.py" }]\n'
DOC_PARTS = """
[[unit]]
id = "doc"
kind = "D3"
role = "composite"
scope = [{ file = "doc.md" }]

[[unit]]
id = "doc.intro"
part_of = "doc"
subject = false
scope = [{ file = "doc.md", heading = ["Introduction"] }]
"""
DOC_TEXT = "# Doc\n\n## Introduction\n\nHello.\n\n## Usage\n\nRun it.\n"


class SdgCarrier(l8i.SignedCarrier):
    """F-3's fixture: ``SignedCarrier`` with a held SDG ``u``/``peer`` in ``pkg/a.py`` (``test_gate_lift_l8i_modes::
    PromotionIntegrity::test_removing_held_sdg_does_not_allow_split``'s files)."""

    EXTRA_FILES = {**l8i.structure_fixture.NESTED_FILES, "pkg/a.py": "# ssds:sdg held u peer\n",
                   "pkg/peer.py": "peer = 1\n"}
    INITIAL = l8i.NESTED + PEER


class LegacyNonUnique(l8i.NonUniqueRestoration, l8i.LegacyReleaseCarrier):
    """F-6's fixture: ``NonUniqueRestoration`` with a LEGACY(p) former subject (L8i item 5)."""

    MODES = {"*": LEGACY_721, "plan.work": l8i.NATIVE, "p": LEGACY_721}
    test_return_with_uncovered_bytes_refuses_through_admission = None
    test_return_with_two_sources_of_same_mode_refuses_through_admission = None


class DocRelease(l8i.LegacyReleaseCarrier):
    """F-7's fixture: a LEGACY(7.2.1) D3 composite ``doc`` with a part ``doc.intro`` (heading ``Introduction``) on the
    signed ``/2`` carrier, with an ``edit`` follow-up item."""

    INITIAL = DOC_PARTS
    EXTRA_FILES = {**l8i.structure_fixture.NESTED_FILES, "doc.md": DOC_TEXT}
    FOLLOWUPS = ("edit",)
    MODES = {"*": UNGOVERNED_MODE, "plan.work": l8i.NATIVE, "doc": LEGACY_721}
    AUTHOR_SCOPE = '["ssds.manifest","doc","design"]'
    BLOCK = l8i.author_block("work", scope=AUTHOR_SCOPE)


class Section19L8i(unittest.TestCase):
    """Q13 block F (table Q13 §F; L8i items 1-3 and 5; Manual §7.6; catalogue §5.10; SD-191, SD-195) and E-5's
    kind change, on the signed ``/2`` carrier with the Dispatcher, Admission and Publisher."""

    def test_kind_change_fails_closed_signed(self):
        """E-5 (SD-111; Q-F6(ii); F16): a kind change (same id, or a rename to another kind) is the structural owner's
        ``SCHEMA_UNSUPPORTED`` on the submitted carrier; there is no frame, and the Dispatcher waits on it."""

        for case in ("same_id_kind", "rename_other_kind"):
            with self.subTest(case=case), holder(l8i.SignedCarrier) as f:
                if case == "same_id_kind":
                    changed, unit, detail = l8i.NESTED.replace('id = "s1"\n    kind = "D3"', 'id = "s1"\n    kind = "D2"'), \
                        "s1", KIND_CHANGE
                else:
                    changed = l8i.NESTED.replace('id = "s1"\n    kind = "D3"',
                                                 'id = "s1b"\n    renamed_from = ["s1"]\n    kind = "D2"').replace(
                        'part_of = "s1"', 'part_of = "s1b"')
                    unit, detail = "s1b", "renamed from s1 with another kind or domain"
                self.assertNotEqual(changed, l8i.NESTED)
                frame = prepare_unchecked(f, "item", manifest_with(f, l8i.NESTED, changed))
                found = {(x.code, x.unit): x.detail for x in frame.structural.findings}
                self.assertEqual(found.get(("SCHEMA_UNSUPPORTED", unit)), detail, frame.structural.findings)
                self.assertIs(frame.exists, False)
                self.assertIn("frame", f.due().unmet)

    def test_release_promotion_missing_review(self):
        """F-1 (L8i item 3: "missing-release and missing-review controls"): with the release and the frame judgment
        but no review, the Dispatcher waits on review alone and Admission refuses on the predicate, not on the
        enactment; with the review, the same carrier publishes."""

        with self.subTest(case="no_review"), holder(l8i.LegacyRestoration) as f:
            f.set_ref()
            parent = f.acceptance("s1", legacy=True)
            frame, _ = f.prepare_change("item", l8i.NESTED, l8i.PROMOTED)
            released = f.release("p")
            f.acceptance("p", frame=frame, basis=[*f.source_basis(parent), on_record(released, mode="identity")])
            due = f.due()
            self.assertIn("review", due.unmet, due)
            self.assertNotIn("enactment", due.unmet, due)
            before = (f.head(), f.ref())
            got = f.composed().admit(f.integrating_request())
            self.assertEqual(got.decision, "REJECT", got)
            self.assertIn("OBLIGATION_PREDICATE_UNMET", got.reasons)
            self.assertNotIn("ENACTMENT_MISSING", got.reasons)
            self.assertEqual((f.head(), f.ref()), before)
            with self.subTest(case="control_reviewed"):
                f.review()
                f.publish_change()
                f.assert_held_mode("p", LEGACY_721)

    def test_prospective_judgment_currentness_independence(self):
        """F-2 (L8i item 1; Manual §7.6; catalogue §5.10) on signed ``/2``: a failing or non-independent prospective
        judgment leaves the enactment missing; an independent one publishes."""

        for case in ("failing", "unattested", "independent"):
            with self.subTest(case=case), holder(l8i.NativeRestoration) as f:
                parent = f.acceptance("s1")
                frame, _ = f.prepare_change("item", l8i.NESTED, l8i.PROMOTED)
                f.review()
                triple = {"subject": "p", "scope_id": frame.view.scope_id("p"), "rev": frame.view.rev("p")}
                if case == "independent":
                    f.acceptance("p", frame=frame, basis=f.source_basis(parent))
                    f.publish_change()
                    f.assert_held_mode("p", l8i.NATIVE)
                    continue
                v = record("ACCEPTANCE", target=triple, outcome="FAIL" if case == "failing" else "PASS",
                           actor=f.human(), basis=[content("p", triple["rev"]), *f.source_basis(parent)],
                           frame={"transformation": f.x})
                got = f.by_human(*attested(v)) if case == "failing" else f.by_human(v)
                self.assertIn(v["id"], got.admitted, got)
                if case == "unattested":
                    self.assertIs(f.derive().j.nonind(v["id"]), True, "precondition: it discriminates")
                self.assertEqual(f.due().enactments[0].waiting_for, ("prospective acceptance",))
                f.assert_enactment_missing()

    def test_sdg_split_refused_signed(self):
        """F-3 (L8i item 1, "SDG integrity"): removing a held SDG does not let a promotion split it; the structural
        owner's ``STRUCT_SDG_MALFORMED`` on the submitted carrier, with no frame."""

        with self.subTest(case="held_sdg"), holder(SdgCarrier) as f:
            files = {**manifest_with(f, SdgCarrier.INITIAL, l8i.PROMOTED + PEER), "pkg/a.py": "a = 1\n"}
            frame = prepare_unchecked(f, "item", files)
            self.assertIn("STRUCT_SDG_MALFORMED", {x.code for x in frame.structural.findings})
            self.assertIs(frame.exists, False)
            self.assertIn("frame", f.due().unmet)

    def test_promotion_source_freeze(self):
        """F-4 (L8i item 1; §19.4; catalogue §8.3 4(b)): a promotion whose source subject becomes frozen after its
        prospective acceptance is refused ``FREEZE_SOURCE`` at the frame and at signed integration; Σ unchanged.
        F-5 (the destination triple) is :meth:`test_promotion_destination_freeze`."""

        for status in gr29().FROZEN_STATUSES:
            with self.subTest(case=status), holder(l8i.NativeRestoration) as f:
                f.set_ref()
                parent = f.acceptance("s1")
                frame, _ = f.prepare_change("item", l8i.NESTED, l8i.PROMOTED)
                f.review()
                f.acceptance("p", frame=frame, basis=f.source_basis(parent))
                gr29().establish(f, status, "s1")
                self.assertIn(("FREEZE_SOURCE", "s1"), unit_findings(f.frame()))
                before = (f.head(), f.ref())
                got = f.composed().admit(f.integrating_request())
                self.assertEqual(got.decision, "REJECT", got)
                self.assertIn("FREEZE_SOURCE", got.reasons)
                self.assertEqual((f.head(), f.ref()), before)
                self.assertEqual(f.state().view.structure.subj("p"), "s1")

    def test_promotion_destination_freeze(self):
        """F-5 (as F-4, the prospective triple): a never-effective triple cannot be challenged (``REF_TARGET``), so the
        freeze is reached by a restoration to a formerly effective triple that is challenged after its prospective
        acceptance: ``FREEZE_DESTINATION``, Σ unchanged. Unchallenged, the same carrier publishes."""

        def target(view):
            return {"subject": "p", "scope_id": view.scope_id("p"), "rev": view.rev("p")}

        for frozen in (True, False):
            with self.subTest(case="destination" if frozen else "control"), holder(l8i.NativeRestoration) as f:
                f.set_ref()
                parent = f.acceptance("s1")
                frame, _ = f.prepare_change("item", l8i.NESTED, l8i.PROMOTED)
                f.review()
                if frozen:
                    early = gr29().challenge(target(frame.view), actor=f.human())
                    self.assertEqual(dict(f.by_human(early).refused)[early["id"]], ("REF_TARGET",))
                former = f.acceptance("p", frame=frame, basis=f.source_basis(parent))
                f.publish_change()
                effective = target(f.state().view)
                f.prepare_change("demote", l8i.PROMOTED, l8i.ABSENT)
                f.review()
                f.publish_change()
                slots = {**l8i.AUTHOR_SLOTS, "pem_activation": l8i.activation(("revert_restoration", False)),
                         "closeout_learning": l8i.CLOSEOUT}
                frame, _ = f.prepare_change("restore", l8i.ABSENT, l8i.PROMOTED, slots)
                f.review()
                f.acceptance("p", frame=frame, basis=[l8i.on_record(former["id"], mode="identity"),
                                                      *f.source_basis(parent)])
                self.assertEqual(target(frame.view), effective, "the restoration returns the same triple")
                if not frozen:
                    f.publish_change()
                    self.assertEqual(f.state().view.structure.subj("p"), "p")
                    continue
                objection = gr29().challenge(effective, actor=f.human())
                self.assertIn(objection["id"], f.by_human(objection).admitted)
                self.assertEqual(unit_findings(f.frame()), {("FREEZE_DESTINATION", "p")})
                before = (f.head(), f.ref())
                got = f.composed().admit(f.integrating_request())
                self.assertEqual(got.decision, "REJECT", got)
                self.assertIn("FREEZE_DESTINATION", got.reasons)
                self.assertEqual((f.head(), f.ref()), before)
                self.assertNotIn("p", f.state().view.structure.units)

    def test_legacy_source_return_not_unique(self):
        """F-6 (L8i item 5: "For a LEGACY(p) source ... uncovered ... and a separate mixed-source returned scope
        refusal"; Manual §7.6): a LEGACY former subject returning over uncovered bytes, two LEGACY sources, or a
        LEGACY and an UNGOVERNED source has no unique source and is refused."""

        from ssds.content import TreeView

        for case, uncovered, right in (("uncovered", True, None), ("two_legacy_sources", False, None),
                                       ("mixed_legacy_ungoverned", False, UNGOVERNED_MODE)):
            modes = {**LegacyNonUnique.MODES, **({"right": right} if right else {})}
            with self.subTest(case=case), holder(LegacyNonUnique, MODES=modes) as f:
                former = f.acceptance("p", legacy=True)
                initial = f.INITIAL
                left = l8i.coverage_unit("left", "coverage/left/a.md", "coverage/left/b.md")
                right_unit = l8i.coverage_unit("right", "coverage/right/b.md") if uncovered else l8i.coverage_unit(
                    "right", "coverage/right/a.md", "coverage/right/b.md")
                manifest = (f.product / ".ssds/manifest.toml").read_text()
                removed = manifest.replace(initial, left + right_unit)
                if uncovered:
                    removed = removed.replace("schema = 1\n", 'schema = 1\n[governed]\nignore = ["coverage/right/a.md"]\n', 1)
                f.prepare_candidate("item", {".ssds/manifest.toml": removed})
                f.review()
                f.publish_change()
                state = f.state()
                self.assertNotIn("p", state.view.structure.units)
                if right:
                    self.assertNotEqual(state.mode_spec("left"), state.mode_spec("right"), "mixed sources")
                frame, _ = f.prepare_candidate("restore", {".ssds/manifest.toml": manifest})
                self.assertEqual(frame.restored, ("p",))
                self.assertIsNone(frame.structural.source_subject("p"))
                self.assertEqual(frame.mode_spec("p"), {})
                f.review()
                f.acceptance("p", frame=frame, basis=[on_record(former["id"], mode="identity")])
                self.assertEqual(f.due().unmet, ("enactment",))
                self.assertEqual(f.due().enactments[0].waiting_for, ("source",))
                refused = f.assert_enactment_missing()
                self.assertEqual(set(refused.reasons), {"ENACTMENT_MISSING", "OBLIGATION_PREDICATE_UNMET"})
                self.assertNotIn("p", f.state().view.structure.units)

    def test_release_reused_after_length_changing_edits(self):
        """F-7 (L8i item 3: "authored manifest-only promotion and two length-changing edits ... refresh the exact
        parent import ... assert separately that the release remains applicable"; SD-195)."""

        from ssds.derivation import legacy_release

        edits = {"edit_above": DOC_TEXT.replace("# Doc\n\n", "# Doc\n\nA preface.\nOf two lines.\n\n"),
                 "edit_inside": DOC_TEXT.replace("Hello.\n", "Hello.\nAnd more.\nAnd more again.\n")}
        for case, text in edits.items():
            with self.subTest(case=case), holder(DocRelease) as f:
                f.acceptance("doc", legacy=True)
                r = f.release("doc.intro")
                f.prepare_candidate("edit", {"doc.md": text})
                f.review()
                f.publish_change()
                parent = f.acceptance("doc", legacy=True)  # the exact parent import refreshed
                promoted = DOC_PARTS.replace('part_of = "doc"\nsubject = false', 'part_of = "doc"\nsubject = true\nkind = "D3"')
                f.prepare_change("item", DOC_PARTS, promoted)
                d = f.derive()  # the frame must be read on the same history as the support (``_applies``)
                frame = frame_of(d.s, transformation_of(d.s, f.x))
                self.assertTrue(legacy_release.applicable(d, r, "doc.intro", "doc", frame),
                                "the release remains applicable after the edit")
                f.review()
                f.acceptance("doc.intro", frame=frame, basis=[on_record(parent["id"]),
                                                              content("doc", parent["target"]["rev"]),
                                                              on_record(r, mode="identity")])
                self.assertTrue(f.due().due, f.due())
                f.publish_change()
                f.assert_held_mode("doc.intro", LEGACY_721)
                self.assertEqual(f.derive().acceptances("doc.intro"), [])

    def test_ungoverned_same_triple_restoration(self):
        """F-8 (L8i item 2; SD-191): the UNGOVERNED restoration of ``test_gate_lift_l8i_integration::
        UngovernedRestoration`` with a standing-part demotion (``NESTED``) instead of absence."""

        with self.subTest(case="standing_part"), holder(l8i.UngovernedRestoration) as f:
            frame, _ = f.prepare_change("item", l8i.NESTED, l8i.PROMOTED)
            f.assert_source_and_mode(frame, UNGOVERNED_MODE)
            f.review()
            former = f.acceptance("p", frame=frame)
            first_tenure = f.publish_change()
            f.prepare_change("demote", l8i.PROMOTED, l8i.NESTED)
            f.review()
            f.publish_change()
            self.assertEqual(f.state().view.structure.subj("p"), "s1")
            frame, _ = f.prepare_change("restore", l8i.NESTED, l8i.PROMOTED)
            self.assertEqual(frame.restored, ("p",))
            f.assert_source_and_mode(frame, UNGOVERNED_MODE)
            f.review()
            f.assert_enactment_missing()
            fresh = f.acceptance("p", frame=frame, basis=[on_record(former["id"], mode="identity")])
            self.assertEqual(fresh["target"], former["target"])
            restored_tenure = f.publish_change()
            self.assertGreater(restored_tenure, first_tenure)
            f.assert_held_mode("p", UNGOVERNED_MODE)
            self.assertEqual(f.derive().acceptances("p"), [])



def l8k_unit():
    from . import test_gate_lift_l8k_unit_transition

    return test_gate_lift_l8k_unit_transition


U_PART = 'id = "u"\n    part_of = "p"\n    subject = false'
U_NESTED_SUBJECT = 'id = "u"\n    part_of = "p"\n    kind = "D3"'
Q_PART = '\n[[unit]]\nid = "q"\npart_of = "s1"\nsubject = false\nscope = [{ file = "pkg/q.py" }]\n'
S3_D4 = '\n[[unit]]\nid = "s3"\nkind = "D4"\nscope = [{ file = "theory2.md" }]\n'


def release_scope(f, scope) -> str:
    """``LegacyReleaseCarrier.release`` for an explicit ``scope`` list (H-3's joint release)."""

    rel = record("LEGACY_RELEASE", target=None, actor=f.human(), fields={"scope": list(scope)})
    rel = with_id({**rel, "recorded_at": f"2026-01-01T00:00:{f.last().position:02d}Z"})
    position = f.admission.admit_lifecycle(rel, sshsig(f.private, f.admission.lifecycle_message(rel)), f.head())
    return f.entries()[position].entry["lifecycle"]["id"]


def unit_move_class(name, **attributes):
    """A ``SignedUnitMove`` fixture variant whose inherited test is disabled (never collected as one)."""

    base = l8k_unit().SignedUnitMove
    return type(name, (base,), {"test_composite_waits_for_release_and_transition_then_integrates_the_same_carrier":
                                None, **attributes})


class TwoOwners(l8k_subject.WholeSubjectTransition):
    """H-9's ``_TwoOwners`` fixture (shared activation, "Whole-subject transition proof"; SD-201; SD-194): human A
    owns 7.2.1 and human B owns 7.1.0, so the new protocol's owner is told apart from the old one's."""

    test_direct_proof_changes_protocol_and_leaves_only_with_fresh_approval = None
    test_release_can_be_carried_through_actual_signed_promotion = None

    def owner_b(self):
        if not hasattr(self, "private_b"):
            self.private_b, self.public_b = human_key(self.root, "owner-b")
        return human_key_id(self.public_b)

    def extra_policy(self):
        return (l8i.SignedCarrier.extra_policy(self)
                + f'\n[legacy_owners]\n"7.2.1" = "{self.human()}"\n"7.1.0" = "{self.owner_b()}"\n')

    def spec(self, **overrides):
        self.owner_b()
        return super().spec(human_keys=(self.public, self.public_b), **overrides)

    def release_by(self, actor, private, subject):
        rel = record("LEGACY_RELEASE", target=None, actor=actor, fields={"scope": [subject]})
        rel = with_id({**rel, "recorded_at": f"2026-01-01T00:00:{self.last().position:02d}Z"})
        position = self.admission.admit_lifecycle(rel, sshsig(private, self.admission.lifecycle_message(rel)),
                                                  self.head())
        return self.entries()[position].entry["lifecycle"]["id"]

    def transition_by(self, actor, private, subject, mode, release):
        rec = record("MODE_TRANSITION", target=None, actor=actor, basis=[on_record(release, mode="identity")],
                     fields={"subject": subject, "mode": mode})
        rec = with_id({**rec, "recorded_at": f"2026-01-01T00:00:{self.last().position:02d}Z"})
        return self.admission.admit_lifecycle(rec, sshsig(private, self.admission.lifecycle_message(rec)), self.head())


class Nested3(step6().NestedGenesis):
    """H-8's ``_Nested3``: step 6's nested-subject genesis on ``/3`` (``L8KN_RULESET``, fixture ruleset), with
    ``guide`` LEGACY(7.2.1) and its nested subject ``guide.intro`` LEGACY(7.1.0)."""

    def setUp(self) -> None:
        from ssds.ledger.read import L8KN_RULESET

        from .test_admission_genesis import MANIFEST as GENESIS_MANIFEST

        GenesisFixture.setUp(self)
        (self.product / ".ssds" / "manifest.toml").write_text(GENESIS_MANIFEST.replace(*step6().NESTED_SUBJECT_MARK))
        self.baseline = commit(self.product, "a nested subject")
        modes = {"guide": LEGACY_721, "guide.intro": {"mode": "LEGACY", "protocol": "7.1.0"}, "*": UNGOVERNED_MODE}
        prepared = prepare_genesis(self.spec(system=L8KN_RULESET, modes=modes), self.home, self.trees)
        self.assertTrue(prepared.valid, prepared.problems)
        admit_genesis(self.home, "demo", sshsig(self.private, prepared.message), fixture_ruleset=True)
        self.admission = Admission(self.home, "demo", self.trees)
        self.real = Admission(self.home, "demo", self.trees, product=self.product)


class Section19L8k(unittest.TestCase):
    """Q13 block H (table Q13 §H; the L8k draft; ``SSDS-8.0-G2-L8K-L8N-SHARED-ACTIVATION.md``; SD-111, SD-194,
    SD-201, SD-202; GR9, GR13, GR29; §19.4) on the signed ``/3`` unit-move and whole-subject carriers."""

    def test_nested_governed_subject_blocks_release(self):
        """H-1/H-2 (L8k para 3: "An independently governed nested subject blocks an exact whole-parent or composite
        release that crosses its bytes"; SD-194, SD-201): with ``u`` a LEGACY subject nested in ``p``, a release of
        ``p`` (composite) or of ``s1`` (whole parent) is refused at ``legacy_release.release_problems``; with no
        release the whole-subject exit is refused and ``s1`` keeps its mode."""

        regex = "the release names fully resolved ordinary units of one effective legacy source"
        unit = l8k_unit()
        composite = unit_move_class("NestedComposite", INITIAL=unit.INITIAL.replace(U_PART, U_NESTED_SUBJECT),
                                    MODES={**unit.SignedUnitMove.MODES, "u": LEGACY_721})
        with self.subTest(case="composite"), holder(composite) as f:
            self.assertNotEqual(f.INITIAL, unit.INITIAL)
            before = tuple(e.digest for e in f.entries())
            with self.assertRaisesRegex(EntryInvalid, regex):
                f.release("p")
            self.assertEqual(tuple(e.digest for e in f.entries()), before)
        whole = type("NestedWhole", (l8k_subject.WholeSubjectTransition,), {
            "test_direct_proof_changes_protocol_and_leaves_only_with_fresh_approval": None,
            "test_release_can_be_carried_through_actual_signed_promotion": None,
            "INITIAL": l8i.NESTED.replace(U_PART, U_NESTED_SUBJECT),
            "MODES": {**l8k_subject.WholeSubjectTransition.MODES, "u": LEGACY_721}})
        with self.subTest(case="whole_parent"), holder(whole) as f:
            before = tuple(e.digest for e in f.entries())
            with self.assertRaisesRegex(EntryInvalid, regex):
                f.release("s1")
            self.assertEqual(tuple(e.digest for e in f.entries()), before)
            with self.assertRaisesRegex(EntryInvalid, lifecycle_refusal(
                    "a whole-subject legacy exit names one LEGACY_RELEASE by record identity").replace("$", "")):
                f.transition("s1", UNGOVERNED_MODE)
            self.assertEqual(dict(f.state().mode_spec("s1")), LEGACY_721)

    def test_multi_root_needs_one_approval_per_root(self):
        """H-3 (L8k draft bullet 5: "Multi-root transfer needs one exact approval per root"; SD-202)."""

        unit = l8k_unit()
        moved = (unit.MOVED + Q_PART.replace('part_of = "s1"', 'part_of = "s2"')).replace(
            'scope = [{ file = "theory.md" }, { prefix = "pkg/sub/" }]',
            'scope = [{ file = "theory.md" }, { prefix = "pkg/sub/" }, { file = "pkg/q.py" }]')
        two = unit_move_class("TwoRoots", INITIAL=unit.INITIAL + Q_PART,
                              EXTRA_FILES={**unit.SignedUnitMove.EXTRA_FILES, "pkg/q.py": "q = 1\n"})
        for case in ("one_of_two", "both", "joint_release"):
            with self.subTest(case=case), holder(two) as f:
                frame, _ = f.prepare_change("item", f.INITIAL, moved)
                self.assertEqual(set(frame.structural.mode_moves[0]), {"p", "q"})
                f.review()
                if case == "joint_release":
                    joint = release_scope(f, ["p", "q"])
                    with self.assertRaisesRegex(EntryInvalid, lifecycle_refusal(
                            "ENACTMENT_RELEASE: the selected release does not authorize the exact moved unit")):
                        f.transition("p", joint)
                    continue
                rp, rq = f.release("p"), f.release("q")
                f.transition("p", rp)
                if case == "one_of_two":
                    self.assertIn("enactment", f.due().unmet)
                    f.assert_enactment_missing()
                else:
                    f.transition("q", rq)
                    self.assertTrue(f.due().due, f.due())
                    f.publish_change()
                    self.assertEqual(f.state().view.structure.subj("q"), "s2")

    def test_domain_change_is_schema_unsupported(self):
        """H-4 (SD-111; L8k bullet 3: "Domain changes retain SCHEMA_UNSUPPORTED under SD-111"; C36), negative only
        (the positive route is E-6's, BLOCKED)."""

        unit = l8k_unit()
        with self.subTest(case="whole_move"), holder(unit_move_class("DomainMove")) as f:
            moved = unit.MOVED.replace('id = "s2"\nkind = "D3"', 'id = "s2"\nkind = "D4"')
            self.assertNotEqual(moved, unit.MOVED)
            frame = prepare_unchecked(f, "item", manifest_with(f, unit.INITIAL, moved))
            found = {(x.code, x.unit): x.detail for x in frame.structural.findings}
            self.assertLessEqual({("SCHEMA_UNSUPPORTED", "p"), ("SCHEMA_UNSUPPORTED", "u")}, set(found),
                                 frame.structural.findings)
            self.assertEqual(found[("SCHEMA_UNSUPPORTED", "p")], KIND_CHANGE)
            self.assertNotIn("p", frame.structural.mode_moves[0])
            self.assertIs(frame.exists, False)
            self.assertIn("frame", f.due().unmet)
        # descendant_only: p (D3) moves to s2 and its descendant u is reparented to the D4 subject s3. A second file
        # ``pkg/sub/v.py`` stays with p, so p, s2 and s3 can be declared without overlapping (the table's literal
        # construction, with p's prefix kept, overlaps s3 at ``pkg/sub/u.py``: STRUCT_SIBLING_OVERLAP)
        scope = '["ssds.manifest","s1","s2","s3","design"]'
        three = unit_move_class("DescendantDomain", INITIAL=unit.INITIAL + S3_D4, AUTHOR_SCOPE=scope,
                                BLOCK=l8i.author_block("work", scope=scope),
                                EXTRA_FILES={**unit.SignedUnitMove.EXTRA_FILES, "theory2.md": "t2\n",
                                             "pkg/sub/v.py": "v = 1\n"})
        with self.subTest(case="descendant_only"), holder(three) as f:
            moved = (unit.MOVED.replace('scope = [{ file = "theory.md" }, { prefix = "pkg/sub/" }]',
                                        'scope = [{ file = "theory.md" }, { file = "pkg/sub/v.py" }]')
                     .replace('scope = [{ prefix = "pkg/sub/" }]', 'scope = [{ file = "pkg/sub/v.py" }]')
                     .replace('id = "u"\n    part_of = "p"', 'id = "u"\n    part_of = "s3"')
                     + S3_D4.replace('scope = [{ file = "theory2.md" }]',
                                     'scope = [{ file = "theory2.md" }, { file = "pkg/sub/u.py" }]'))
            self.assertIn('part_of = "s3"', moved)
            frame = prepare_unchecked(f, "item", manifest_with(f, f.INITIAL, moved))
            self.assertIn(("SCHEMA_UNSUPPORTED", "u"), unit_findings(frame), frame.structural.findings)
            self.assertIs(frame.exists, False)
            self.assertIn("frame", f.due().unmet)

    def test_native_endpoints_refused_at_admit_lifecycle(self):
        """H-5 (L8k bullet 1: "Refuse UNCLASSIFIED and NATIVE edges at their existing boundaries"; GR29) at the
        signed ``/3`` lifecycle writer (today DERIV replay only)."""

        from ssds.ledger.read import L8KN_RULESET

        native = {"mode": "NATIVE", "ruleset": L8KN_RULESET}
        subject_refusal = lifecycle_refusal("a transition to or from NATIVE is a cutover or a rollback (step 7)")
        for case in ("subject_to_native", "subject_from_native"):
            with self.subTest(case=case), holder(type("Endpoints", (l8k_subject.WholeSubjectTransition,), {
                    "test_direct_proof_changes_protocol_and_leaves_only_with_fresh_approval": None,
                    "test_release_can_be_carried_through_actual_signed_promotion": None})) as f:
                released = f.release("s1") if case == "subject_to_native" else None
                before = (tuple(e.digest for e in f.entries()), dict(f.state().h.modes(f.state().n)))
                with self.assertRaisesRegex(EntryInvalid, subject_refusal):
                    if case == "subject_to_native":
                        f.transition("s1", native, released)
                    else:
                        f.transition("plan.work", UNGOVERNED_MODE)
                self.assertEqual((tuple(e.digest for e in f.entries()), dict(f.state().h.modes(f.state().n))), before)
        with self.subTest(case="unit_to_native"), holder(unit_move_class("UnitNative")) as f:
            f.prepare_change("item", l8k_unit().INITIAL, l8k_unit().MOVED)
            f.review()
            rp = f.release("p")
            before = (tuple(e.digest for e in f.entries()), dict(f.state().h.modes(f.state().n)))
            with self.assertRaisesRegex(EntryInvalid, lifecycle_refusal(
                    "SCHEMA_RECORD: a unit MODE_TRANSITION to or from NATIVE waits for the cutover (L9)")):
                f.transition("p", rp, modes=(LEGACY_721, native))
            self.assertEqual((tuple(e.digest for e in f.entries()), dict(f.state().h.modes(f.state().n))), before)

    def test_f1_refuses_unit_form(self):
        """H-6 (L8k "After build ... F1 refusal"; GR9; GR13): the unit form under ``shadow_boundary``."""

        with self.subTest(case="unit_record"), holder(unit_move_class("UnitF1")) as f:
            f.prepare_change("item", l8k_unit().INITIAL, l8k_unit().MOVED)
            f.review()
            bounded = replace(f.admission, entry_policy=shadow_boundary)
            rec = with_id(record("MODE_TRANSITION", target=None, actor=f.human(), frame={"transformation": f.x},
                                 fields={"unit": "p", "from": LEGACY_721, "to": l8k_unit().DESTINATION_MODE}))
            before = tuple(e.digest for e in f.entries())
            with self.assertRaisesRegex(BoundaryRefused, "later phase"):
                bounded.admit_lifecycle(rec, "unchecked", f.head())
            self.assertEqual(tuple(e.digest for e in f.entries()), before)

    def test_unit_move_freeze(self):
        """H-7 (§19.4; catalogue §8.3 4(b); L8k: "Preserve non-carrier structural refusals"): a frozen source or
        destination refuses the move at the frame and at signed integration; before approval, the approval itself
        is refused (the frame does not exist, so ``transition_problems`` finds no legal crossing; table Note 5)."""

        for status in gr29().FROZEN_STATUSES:
            for side, subject, code in (("source", "s1", "FREEZE_SOURCE"), ("destination", "s2", "FREEZE_DESTINATION")):
                for when in ("before_approval", "after_approval"):
                    with self.subTest(case=f"{status}x{side}x{when}"), holder(unit_move_class("UnitFreeze")) as f:
                        f.set_ref()
                        f.prepare_change("item", l8k_unit().INITIAL, l8k_unit().MOVED)
                        f.review()
                        if when == "after_approval":
                            f.transition("p", f.release("p"))
                        gr29().establish(f, status, subject)
                        found = {(x.code, x.unit): x.detail for x in f.frame().structural.findings}
                        self.assertIn((code, subject), found, f.frame().structural.findings)
                        if side == "destination":
                            self.assertIn("gains ['p', 'u']", found[(code, subject)])
                        if when == "before_approval":
                            released = f.release("p")
                            with self.assertRaisesRegex(EntryInvalid, lifecycle_refusal(
                                    "the carrier does not have a legal crossing for this root")):
                                f.transition("p", released)
                        before = (f.head(), f.ref())
                        got = f.composed().admit(f.integrating_request())
                        self.assertEqual(got.decision, "REJECT", got)
                        self.assertIn(code, got.reasons)
                        self.assertEqual((f.head(), f.ref()), before)
                        self.assertEqual(f.state().view.structure.subj("u"), "s1")

    def test_records_only_cross_mode_adoption_on_3(self):
        """H-8 (shared activation: "Keep STRUCT_MODE_MIXED for inadmissible geometry, including records-only
        adoption"; L8k bullet 1; SD-161/A12): demoting a LEGACY(7.1.0) nested subject into LEGACY(7.2.1) ``guide`` by
        records-only adoption is refused ``STRUCT_MODE_MIXED`` alone on ``/3``; Σ unchanged."""

        from .test_admission_genesis import MANIFEST as GENESIS_MANIFEST

        with self.subTest(case="demotion_7_1_into_7_2_1"), holder(Nested3) as f:
            decision = f.adopt(f.foreign(GENESIS_MANIFEST, "demote across protocols"))
            self.assertEqual((decision.decision, decision.reasons), ("REJECT", ("STRUCT_MODE_MIXED",)), decision)
            self.assertEqual(f.chain_state().s.view.structure.subj("guide.intro"), "guide.intro")

    def test_new_protocol_owner_discriminated(self):
        """H-9 (shared activation: "The next transition out of the newly entered legacy protocol requires an approval
        issued by that protocol's designated owner after entry"; SD-201; SD-194). (6) is a characterization of GR29's
        reading from silence ("no designation is required here"; Manual clarification batch)."""

        from .test_gate_lift_l8k_subject_transition import OTHER_LEGACY

        not_owner = "the approving human is not the designated owner for the exact legacy protocol"
        stale = "does not approve the held subject's exact legacy protocol, tenure and scope"
        with holder(TwoOwners) as f:
            a, b = f.human(), f.owner_b()
            with self.subTest(case="old_owner_release_refused_before_switch"):
                before = len(f.entries())
                with self.assertRaisesRegex(EntryInvalid, not_owner):
                    f.release_by(b, f.private_b, "s1")
                self.assertEqual(len(f.entries()), before)
            with self.subTest(case="switch"):
                r_a = f.release_by(a, f.private, "s1")
                f.transition("s1", OTHER_LEGACY, r_a)
                self.assertEqual(dict(f.state().mode_spec("s1")), OTHER_LEGACY)
            with self.subTest(case="old_owner_refused_after_entry"):
                before = len(f.entries())
                with self.assertRaisesRegex(EntryInvalid, not_owner):
                    f.release_by(a, f.private, "s1")
                self.assertEqual(len(f.entries()), before)
            with self.subTest(case="pre_entry_release_stale"):
                with self.assertRaisesRegex(EntryInvalid, stale):
                    f.transition("s1", UNGOVERNED_MODE, r_a)
            with self.subTest(case="new_owner_release_exits"):
                r_b = f.release_by(b, f.private_b, "s1")
                position = f.transition("s1", UNGOVERNED_MODE, r_b)
                self.assertEqual((dict(f.state().mode_spec("s1")), f.state().tenure("s1")), (UNGOVERNED_MODE, position))
        with self.subTest(case="transition_signer_any_human"), holder(TwoOwners) as f:
            r_a = f.release_by(f.human(), f.private, "s1")
            position = f.transition_by(f.owner_b(), f.private_b, "s1", UNGOVERNED_MODE, r_a)
            self.assertEqual((dict(f.state().mode_spec("s1")), f.state().tenure("s1")), (UNGOVERNED_MODE, position))

    def test_cross_carrier_approval_does_not_count(self):
        """H-11 (L8k: "stale/cross-carrier approvals"): an approval naming a real other pending carrier with no
        crossing is refused, and the original carrier's enactment stays missing."""

        rebased = type("CrossCarrier", (l8k_unit().SignedRebasedMove,), {
            "test_unrelated_integration_preserves_the_approved_exact_move": None,
            "test_changed_moved_span_cannot_use_the_pre_rebase_approval": None})
        with self.subTest(case="other_pending_carrier"), holder(rebased) as f:
            f.prepare_change("item", l8k_unit().INITIAL, l8k_unit().MOVED)
            f.review()
            x1 = f.item, f.o, f.task, f.result, f.x, f.cand
            f.prepare_candidate("concurrent", {"design.md": "# Design\n\nConcurrent edit.\n"})
            x2 = f.x
            released = f.release("p")
            before = tuple(e.digest for e in f.entries())
            with self.assertRaisesRegex(EntryInvalid, lifecycle_refusal(
                    "the carrier does not have a legal crossing for this root")):
                f.transition("p", released, transformation=x2)
            self.assertEqual(tuple(e.digest for e in f.entries()), before)
            f.item, f.o, f.task, f.result, f.x, f.cand = x1
            self.assertIn("enactment", f.due().unmet)



def no_frame_end(f) -> list:
    """Every item's candidate end and the items still pending on ``f.x``, read in a fresh derivation of ``f``'s ledger
    (as ``DueReader.due`` composes it)."""

    from ssds.content.git import commit_parents

    w = Workflow(derive(read_chain(f.ledger, "demo"), f.trees, ancestry=f.graph, parents=commit_parents(f.product)))
    ends = [i.candidate_end[0] for i in w.items.all if i.candidate_end is not None]
    pending = [i for i in w.items.all if i.pending is not None and i.pending.transformation == f.x]
    return ends, pending


class Section19Findings(unittest.TestCase):
    """Q13 cells where real Admission or the Dispatcher differed from the table's literal value (slice 2b). Both are
    disposed at R-NB5 (L9g round 2): the account's literal was wrong and the observed value conforms to the governing
    text cited in each docstring, so each now pins the observed value. The governed claim of each row is also
    asserted in its ``Section19*`` test."""

    def test_e_2_native_consumer_is_refused_stale_basis(self):
        """F-Q13-E2, disposed at R-NB5 (round 2): the account's literal ("admitted, ``d.current(acc) == F``") was
        wrong for today's F; the observed refusal conforms. Manual §8.3 step 6 (currency): "every basis entry of every
        submitted support-tier record other than a report is satisfied in its role in its frame at the current head;
        otherwise the record is stale" (code ``STALE_BASIS``, catalogue §8.4). Today ``valid(code) == F`` (catalogue
        §5.5 for a NATIVE consumer of a LEGACY subject with no import), so the acceptance's ``validity(code)`` entry is
        not satisfied and the acceptance is refused before it can have a currency. This pins the frozen F only (R-3:
        A21 is not in force on this fixture's system); on schema-2 /4 A21 gives P and a P basis entry is satisfied
        (E-1 and E-4, executed in ``test_a21_reliance``).
        Pinned observed: REJECT, no request reason, the acceptance refused exactly ``("STALE_BASIS",)``, nothing
        admitted, the acceptance absent from the ledger, ``valid(code) == F``."""

        from ._scenario import validity

        with holder(step6().ModeTransition) as f:
            f.transition(f.opted(), "code", LEGACY_721)
            d = f.derive()
            g, scope, rev = d.s.subject_triple("guide")
            acc = with_id({**record("ACCEPTANCE", target={"subject": g, "scope_id": scope, "rev": rev}, outcome="PASS",
                                    basis=[content("guide", rev), validity("code", d.s.view.rev("code"))]),
                           "actor": f.human()})
            got = f.admission.admit(signed_human(f, attested(acc)), f.baseline)
            self.assertEqual((got.decision, got.reasons, got.admitted), ("REJECT", (), ()), got)
            self.assertEqual(dict(got.refused), {acc["id"]: ("STALE_BASIS",)})
            d = f.derive()
            self.assertNotIn(acc["id"], d.s.records)
            self.assertEqual(d.valid("code"), F)

    def test_no_frame_carriers_have_ended_and_wait_on_pending_and_frame(self):
        """F-Q13-NOFRAME, disposed at R-NB5 (round 2): the account's literal (``due().unmet == ("frame",)``) was wrong;
        the observed value conforms, in all four rows (E-5, F-3, H-4, H-12). The integration design I1 end 3a: "at
        some admitted head from ``x``'s admission on, ``D_n[X]`` does not exist with some structural finding other
        than ``FREEZE_*`` ... ``Δ_Σ(X)`` is ill-formed there", a latch (catalogue §7.4: "Without a clean merge or
        well-formedness there is no frame ... and §11 routes a new iteration"). So the carrier ended at its own
        admission and is no item's pending candidate, and ``integration_due``'s ``pending`` condition ("``X`` is some
        item or part obligation's pending candidate", I6 "when the Dispatcher submits") is unmet beside ``frame``.
        Pinned observed: ``unmet == ("pending", "frame")``, no claimed obligation, the item's end
        ``"3a no frame (ill-formed)"`` and no item pending on ``X``."""

        unit = l8k_unit()

        def check(f):
            due = f.due()
            self.assertEqual((due.unmet, due.obligation), (("pending", "frame"), None))
            ends, pending = no_frame_end(f)
            self.assertIn("3a no frame (ill-formed)", ends)
            self.assertEqual(pending, [])

        with self.subTest(row="E-5"), holder(l8i.SignedCarrier) as f:
            changed = l8i.NESTED.replace('id = "s1"\n    kind = "D3"', 'id = "s1"\n    kind = "D2"')
            prepare_unchecked(f, "item", manifest_with(f, l8i.NESTED, changed))
            check(f)
        with self.subTest(row="F-3"), holder(SdgCarrier) as f:
            prepare_unchecked(f, "item", {**manifest_with(f, SdgCarrier.INITIAL, l8i.PROMOTED + PEER),
                                          "pkg/a.py": "a = 1\n"})
            check(f)
        with self.subTest(row="H-4"), holder(unit_move_class("DomainMove")) as f:
            moved = unit.MOVED.replace('id = "s2"\nkind = "D3"', 'id = "s2"\nkind = "D4"')
            prepare_unchecked(f, "item", manifest_with(f, unit.INITIAL, moved))
            check(f)
        with self.subTest(row="H-12"), holder(unit_move_class("Replacement")) as f:
            renamed = unit.MOVED.replace('id = "p"', 'id = "replacement"').replace('part_of = "p"',
                                                                                  'part_of = "replacement"')
            prepare_unchecked(f, "item", manifest_with(f, unit.INITIAL, renamed))
            check(f)


# -- slice 2b: Q14 (Manual §20 pins, imports, consultations) ------------------------------------------------------

#: Q14 14.13's member changes (table Q14 §1): (form index in ``step8a.FORMS``, member, changed value)
PIN_MEMBER_CHANGES = (
    ("git.git", 0, "git", "https://example.org/lab/other.git"), ("git.commit", 0, "commit", "c" * 40),
    ("git.path", 0, "path", "src/other.py"), ("package.package", 1, "package", "pypi:scipy"),
    ("package.version", 1, "version", "1.26.5"), ("package.digest", 1, "digest", "sha256:" + "c" * 64),
    ("dataset.dataset", 2, "dataset", "sha256:" + "c" * 64),
    ("dataset.locator", 2, "locator", "https://doi.org/10.5281/zenodo.2"), ("doi.doi", 3, "doi", "10.1000/xyz124"),
    ("doi.variant", 3, "variant", "3rd edition"), ("doi.locator", 3, "locator", "table 4"))
PIN_FORM_NAMES = ("git", "package", "dataset", "doi")
CMIP6 = "data/CMIP6_tas_Amon_GFDL-ESM4_r1i1p1f1_gn.nc"


class Section20(unittest.TestCase):
    """Q14 (account §5.14; table Q14-SECTION20): the owed §20 cases at their real owners. Fixtures: 8a's content
    views; fresh ``GenesisFixture`` homes for the genesis scan; ``test_phase_g_step8c_ii.External`` (``ext``) for
    imports and supersession, each through ``holder()`` (it has tests of its own)."""

    # -- 8a: pin identity and the genesis secret scan ----------------------------------------------------------

    def test_8a_pin_identity_per_member_and_form(self):
        """14.13 (plan 8a: "changed when any pin member changes; scope_id changes with the pin"; GR35; Manual
        §20.1): every member of every form, and every pair of forms, changes ``content``, ``rev`` and ``scope_id``
        of ``model`` (``ssds.content.view``) and its derived subject triple; member order and tree bytes do not."""

        from . import test_phase_g_step8a as step8a

        def identity(pin, files=step8a.FILES):
            v = step8a.view(tree(files, step8a.MANIFEST + step8a.external(pin)))
            return v.content("model"), v.rev("model"), v.scope_id("model")

        def triple(pin):
            return Scenario(step8a.MANIFEST + step8a.external(pin), step8a.FILES).derive().s.subject_triple("model")

        for case, form, member, value in PIN_MEMBER_CHANGES:
            with self.subTest(case=case):
                base = step8a.FORMS[form]
                changed = {**base, member: value}
                (c0, r0, s0), (c1, r1, s1) = identity(base), identity(changed)
                self.assertNotEqual(c1, c0)
                self.assertNotEqual(r1, r0)
                self.assertNotEqual(s1, s0)
                t0, t1 = triple(base), triple(changed)
                self.assertNotEqual(t1[1], t0[1], "scope_id")
                self.assertNotEqual(t1[2], t0[2], "rev")
        for i in range(4):
            for j in range(i + 1, 4):
                with self.subTest(case=f"form.{PIN_FORM_NAMES[i]}->{PIN_FORM_NAMES[j]}"):
                    a, b = identity(step8a.FORMS[i]), identity(step8a.FORMS[j])
                    self.assertTrue(all(x != y for x, y in zip(a, b)), (a, b))
        for form, pin in zip(PIN_FORM_NAMES, step8a.FORMS):
            with self.subTest(case=f"control.member_order.{form}"):
                self.assertEqual(identity(dict(reversed(list(pin.items())))), identity(pin))
            with self.subTest(case=f"control.tree_change.{form}"):
                changed_files = {k: v + "changed\n" for k, v in step8a.FILES.items()}
                self.assertEqual(identity(pin, changed_files), identity(pin))

    def test_8a_genesis_secret_pin_refused_end_to_end(self):
        """14.16 (Manual §25.4; GR35, B3/R-B3): a pin carrying a credential is refused by ``prepare_genesis``, and by
        the real ``admit_genesis`` where it was prepared before Phase H part H7d (H7R4), publishing nothing; a clean pin
        and a tree-only high-entropy path are admitted."""

        from ssds.admission import genesis
        from ssds.admission.genesis import GenesisRefused
        from ssds.ledger.qualification import FileWitness

        from . import test_admission_genesis as genesis_fixture
        from . import test_phase_g_step8a as step8a

        leaked = step8a.Secrets.LEAKED
        for case, extra in (("leaked", step8a.external(leaked, "lib")), ("clean", step8a.external(step8a.FORMS[2], "lib")),
                            ("tree_only", f'\n[[unit]]\nid = "data"\nkind = "D4"\nscope = [{{ path = "{CMIP6}" }}]\n')):
            with self.subTest(case=case), holder(GenesisFixture) as f:
                (f.product / ".ssds" / "manifest.toml").write_text(genesis_fixture.MANIFEST + extra)
                if case == "tree_only":
                    (f.product / "data").mkdir()
                    (f.product / CMIP6).write_text("netcdf\n")
                f.baseline = commit(f.product, case)
                if case == "leaked":
                    (problem,) = prepare_genesis(f.spec(), f.home, f.trees).problems
                    self.assertTrue(problem.startswith("SECRET_DETECTED in fields.structure."), problem)
                    self.assertNotIn(leaked["locator"], problem)
                with mock.patch.object(genesis, "_refusal", lambda _: None) if case == "leaked" else nullcontext():
                    prepared = prepare_genesis(f.spec(), f.home, f.trees)
                self.assertTrue(prepared.valid, prepared.problems)
                signature = sshsig(f.private, prepared.message)
                if case == "leaked":
                    with self.assertRaises(GenesisRefused) as caught:
                        admit_genesis(f.home, "demo", signature)
                    self.assertEqual(caught.exception.problems, (problem,))
                    self.assertFalse(f.home.ledger_repository("demo").exists())
                    self.assertEqual(FileWitness(f.home.witness_root).read("demo"), [])
                else:
                    self.assertEqual(admit_genesis(f.home, "demo", signature).qualification, "QUALIFIED")

    # -- 8c-ii: imports, actors and the mandatory supersession --------------------------------------------------

    def test_8c_ii_import_citing_unusable_consultation_refused(self):
        """14.31-14.33 (8c-ii row: "a NOT_ACCEPTED one", "a superseded one"; GR36, GR38): an import citing either is
        refused ``REF_RECORD`` by ``authorize._external_codes``; a fresh ``ACCEPTED`` after the adverse one supports a
        fresh import."""

        with self.subTest(case="not_accepted"), holder(step8c_ii.External) as f:
            na = f.consultation("NOT_ACCEPTED")
            self.assertEqual(f.dispatch(na), (True, ()), "a fresh triple: naming none is the mandatory set")
            i = f.importing(na["id"])
            self.assertEqual(f.admitted(f.as_human(i), i["id"]), (False, ("REF_RECORD",)))
            self.assertEqual(f.state().acceptances("model"), [])
        with self.subTest(case="superseded"), holder(step8c_ii.External) as f:
            c = f.consultation()
            self.assertEqual(f.dispatch(c), (True, ()))
            na = f.consultation("NOT_ACCEPTED", supersedes=[c["id"]], n=12)
            self.assertEqual(f.dispatch(na), (True, ()))
            i = f.importing(c["id"])
            admitted, codes = f.admitted(f.as_human(i), i["id"])
            # the governed claim: refused, ``REF_RECORD`` (``_external_codes``: ``trial.base(c)`` is F once superseded).
            # The table's literal ``("REF_RECORD",)`` alone was incomplete: ``STALE_BASIS`` joins it (F-Q14-32, disposed
            # at R-NB5: Section20Findings::test_14_32_superseded_import_is_refused_ref_record_and_stale_basis)
            self.assertFalse(admitted)
            self.assertIn("REF_RECORD", codes)
            self.assertEqual(f.state().valid("model"), F)
            with self.subTest(case="fresh_control"):
                fresh = f.consultation(n=13)
                self.assertEqual(f.dispatch(fresh), (True, ()))
                j = f.importing(fresh["id"], n=1)
                self.assertEqual(f.admitted(f.as_human(j), j["id"]), (True, ()))
                self.assertEqual(f.state().valid("model"), T)

    def test_8c_ii_non_human_import_refused_at_admission(self):
        """14.35-14.37 (GR36 N4, GR39): a machinery import under the Dispatcher's or a runner's binding is refused
        ``AUTH_ACTOR`` (``authenticate._dispatcher``/``_runner``); an agent's under a task envelope
        ``("AUTH_ACTOR", "AUTH_ROLE_KIND")`` (``HUMAN_FLOOR``; no role template holds ``EXTERNAL_ACCEPTANCE``)."""

        from . import test_phase_f_step9a as f9a

        with self.subTest(case="dispatcher_binding"), holder(step8c_ii.External) as f:
            c, _ = f.imported()
            rec = f.importing(c, actor=f"machinery:dispatcher@{f.issuer.key_id}", actor_class="MACHINERY", n=4)
            self.assertEqual(f.dispatch(rec), (False, ("AUTH_ACTOR",)))
        with self.subTest(case="runner_binding"), holder(step8c_ii.External) as f:
            c, _ = f.imported()
            runner = f9a.RunnerKey()
            f.lifecycle("REGISTER", runner.trust_root())
            rec = f.importing(c, actor=f"machinery:runner@{runner.key_id}", actor_class="MACHINERY", n=5)
            decision = f.admission.admit(runner.sign(f.request([rec], base_position=len(f.entries()) - 1)), f.baseline)
            self.assertNotIn(rec["id"], decision.admitted)
            self.assertEqual(dict(decision.refused).get(rec["id"]), ("AUTH_ACTOR",), decision)
        with self.subTest(case="agent_envelope"), holder(step8c_ii.External) as f:
            from .test_phase_g_step6 import AnInvestigatorsProposal

            c, _ = f.imported()
            issued = f.issue()
            rec = f.bind(f.importing(c, n=6), issued)
            # the task's ending request carries its one TASK_RESULT (catalogue §8.3 step 7's R9; C11, SD-159), so the
            # import's own refusal is read alone; without it ``OBLIGATION_RESULT_MISSING`` joins (pinned below)
            result = AnInvestigatorsProposal.own_result(f, issued)
            decision = f.admission.admit(RequestFixture.signed(f, issued, [rec, result]), f.baseline)
            self.assertNotIn(rec["id"], decision.admitted)
            self.assertEqual(dict(decision.refused).get(rec["id"]), ("AUTH_ACTOR", "AUTH_ROLE_KIND"), decision)
            with self.subTest(case="agent_envelope/no_task_result"):
                lone = f.bind(f.importing(c, n=7), issued)
                decision = f.admission.admit(RequestFixture.signed(f, issued, [lone]), f.baseline)
                self.assertEqual(dict(decision.refused).get(lone["id"]),
                                 ("AUTH_ACTOR", "AUTH_ROLE_KIND", "OBLIGATION_RESULT_MISSING"), decision)

    def test_8c_ii_outside_standing_set_refused_with_code(self):
        """14.53-14.54 (GR38 "and only those"; catalogue §8.3 step 3): an adverse consultation naming an existing
        record outside the triple's standing set is refused ``AUTH_SUPERSEDES``. In ``superseded_consultation`` only
        the mandatory check (``_external_codes``) can refuse it: ``_supersession_authorized(late, a)`` holds (both
        consultations of one target, ``late`` adverse) while ``named=[a, full] != standing=[full]``."""

        with self.subTest(case="superseded_consultation"), holder(step8c_ii.External) as f:
            a, _ = f.imported()
            b = f.consultation(n=2)
            self.assertEqual(f.dispatch(b), (True, ()))
            full = f.consultation("FORK", supersedes=[a, b["id"]], n=4)
            self.assertEqual(f.dispatch(full), (True, ()), "standing is now [full]")
            late = f.consultation("NOT_ACCEPTED", supersedes=[a, full["id"]], n=5)
            self.assertEqual(f.dispatch(late), (False, ("AUTH_SUPERSEDES",)))
            with self.subTest(case="control_exact_standing"):
                self.assertEqual(f.dispatch(f.consultation("NOT_ACCEPTED", supersedes=[full["id"]], n=6)), (True, ()))
        with self.subTest(case="non_consultation_record"), holder(step8c_ii.External) as f:
            a, i = f.imported()
            b = f.consultation(n=2)
            self.assertEqual(f.dispatch(b), (True, ()))
            other = f.consultation("FORK", supersedes=[a, b["id"], i], n=7)
            self.assertEqual(f.dispatch(other), (False, ("AUTH_SUPERSEDES",)))


    # -- 8a / GR35: the Dispatcher lists a REALIZE reaching EXTERNAL, then refuses it at run ----------------------

    def test_8a_dispatcher_lists_then_refuses_external_read(self):
        """14.24 (GR35: "the Dispatcher lists such a REALIZE as runnable and refuses it at run, before any attempt is
        journaled"): ``Executor.runs`` lists it unheld; ``Executor.run`` raises before ``journal.attempt``, the sandbox
        never runs and nothing is admitted. The refusal is a bare ``ValueError`` whose message also covers other
        causes (table note 8), so the control without the relation keeps the case discriminating."""

        from . import test_phase_f_step9f_ii_iii as f9f

        for case, relation in (("exec_dependency", True), ("control_no_relation", False)):
            with self.subTest(case=case), holder(ExternalReadRuns, RELATION=relation) as f:
                ex = f.executor(f9f.GOOD)
                (item,) = [r for r in ex.runs(f.derive()) if r.obligation.kind == "REALIZE"]
                self.assertIsNone(item.held, "listed runnable")
                before = len(f.entries())
                if relation:
                    with self.assertRaisesRegex(ValueError, "would read an EXTERNAL unit"):
                        ex.run(f.derive(), item)
                    self.assertEqual(ex.journal.attempts(item.obligation.id), [])
                    self.assertEqual(ex.journal.open_executions(), [])
                    self.assertFalse(hasattr(f.fake, "bound"), "the sandbox never executed")
                    self.assertEqual(f.fake.calls, 0)
                    self.assertEqual(len(f.entries()), before, "no REALIZATION admitted")
                else:
                    decision = ex.run(f.derive(), item)
                    self.assertEqual((decision.reasons, decision.refused), ((), ()), decision)
                    self.assertEqual(len(decision.admitted), 1)

    # -- 8d: real FORK and RETIRED producer chains, and no high-water mark ----------------------------------------

    def test_8d_real_fork_and_retired_chains(self):
        """14.76-14.77 (GR40; 8d row: "forked … producer chains (Phase F's fixtures) give FORK"; Manual §20.3: "a
        retired head is never imported"): ``consult`` over a real forked TEAM chain and a real retired lineage, the
        real ``currentness`` deciding, gives ``FORK`` / ``RETIRED`` superseding the standing ACCEPTED consultation,
        names no head, triple, repository or newer revision, and leaves the producer untouched."""

        from ssds.dispatcher.consult import consult
        from ssds.ledger.qualification import FileWitness, lineage_witnesses

        from . import test_admission_genesis as genesis_fixture
        from . import test_phase_f_step7b as f7b
        from . import test_phase_f_step7c as f7c
        from . import test_phase_g_step8a as step8a
        from . import test_phase_g_step8d as step8d

        absent = {"head", "of", "repository", "newer"}
        with self.subTest(case="fork"), holder(f7c.TeamLedger) as producer:
            pin = {"git": step8d.PRODUCER_GIT, "commit": producer.baseline, "path": "guide.md"}
            with holder(step8c_ii.External, MANIFEST=genesis_fixture.MANIFEST + step8a.external(pin)) as f:
                c = f.consultation()
                self.assertEqual(f.dispatch(c), (True, ()))
                one = producer.append(producer.genesis, 1, "1")
                producer.checkpoint(one, "w0")
                producer.rewind_to_genesis()
                producer.append(producer.genesis, 1, "2")
                self.assertEqual(producer.team().qualification(producer.team().chain()).state, "FORK", "precondition")
                before = (step8d.snapshot(producer.root / "ssds-home"), step8d.snapshot(producer.repository))
                roots = {w: producer.roots[w.id] for w in lineage_witnesses(producer.team().chain())}
                decision = consult(
                    f.state(), f.issuer, lambda signed: f.admission.admit(signed, f.baseline), "model",
                    expected=producer.genesis.digest, read_chain=lambda: read_chain(producer.repository, "team"),
                    read_reports=lambda ch: ({w: FileWitness(r).read("team") for w, r in roots.items()},
                                             {w: FileWitness(r).statement("team") for w, r in roots.items()}),
                    trees=producer.trees, recorded_at="2026-11-03T00:00:00Z",
                    governs={"mode": "LEGACY", "protocol": "7.2.1"})
                self.assertEqual((decision.reasons, decision.refused), ((), ()), decision)
                rec = step8d.Consultation.last(f)
                self.assertEqual(rec["outcome"], "FORK")
                self.assertEqual(rec["supersedes"], [c["id"]])
                self.assertEqual(absent & set(rec["fields"]), set())
                self.assertEqual(rec["fields"]["ledger"], producer.genesis.digest)
                self.assertEqual((step8d.snapshot(producer.root / "ssds-home"), step8d.snapshot(producer.repository)),
                                 before, "the producer's home and repository untouched")
        with self.subTest(case="retired"), holder(step8d.Consultation) as f:
            producer = f.producer
            producer.accept()
            f.run_consult()
            c = f.last()
            self.assertEqual(c["outcome"], "ACCEPTED", "the standing consultation")
            rec = record("LINEAGE_RETIREMENT", target=None, actor=producer.human(), fields={"successor": f7b.SUCCESSOR})
            producer.admission.admit_lifecycle(rec, sshsig(producer.private, producer.admission.lifecycle_message(rec)),
                                               None)
            self.assertEqual(producer.admission.qualification(producer.admission.chain()).state, "RETIRED",
                             "precondition")
            before = step8d.snapshot(producer.root)
            decision = f.run_consult()
            self.assertEqual((decision.reasons, decision.refused), ((), ()), decision)
            got = f.last()
            self.assertEqual(got["outcome"], "RETIRED")
            self.assertEqual(got["supersedes"], [c["id"]])
            self.assertEqual(absent & set(got["fields"]), set())
            self.assertEqual(step8d.snapshot(producer.root), before, "the producer's home and repository untouched")
            i = f.importing(c["id"])
            admitted, codes = f.admitted(f.as_human(i), i["id"])
            self.assertFalse(admitted)
            self.assertIn("REF_RECORD", codes)  # with ``STALE_BASIS`` beside it, as in F-Q14-32

    def test_8d_no_high_water_mark_written(self):
        """14.78 (8d row: "no high-water mark written"; GR40: "no high-water mark of another ledger is kept"):
        ``consult`` qualifies the producer's head with ``currentness(chain, reports, statements, None,
        authoritative=True)``, or not at all when the chain is unreadable; the producer's home and its high-water
        mark are unchanged, and the consumer's own mark moves only with its own append."""

        import dataclasses

        from ssds.ledger.qualification import currentness
        from ssds.ledger.read import ChainRejected

        from . import test_phase_g_step8d as step8d

        def unreadable():
            raise ChainRejected("position 3: invalid signature")

        for case in ("accepted", "rollback", "unreadable"):
            with self.subTest(case=case), holder(step8d.Consultation) as f:
                producer = f.producer
                kwargs = {}
                if case in ("accepted", "rollback"):
                    producer.accept()
                if case == "rollback":
                    f.run_consult()
                    producer.accept(reason=["second"])
                    full = f.access.chain()
                    kwargs["read_chain"] = lambda full=full: dataclasses.replace(full, entries=full.entries[:-1])
                if case == "unreadable":
                    kwargs["read_chain"] = unreadable
                before = (step8d.snapshot(producer.home.root), producer.home.high_water("demo").get())
                with mock.patch("ssds.dispatcher.consult.currentness", wraps=currentness) as spy:
                    decision = f.run_consult(**kwargs)
                self.assertEqual((decision.reasons, decision.refused), ((), ()), decision)
                self.assertEqual(f.last()["outcome"],
                                 {"accepted": "ACCEPTED", "rollback": "ROLLBACK", "unreadable": "UNQUALIFIED"}[case])
                if case == "unreadable":
                    self.assertEqual(spy.call_count, 0)
                else:
                    self.assertIsNone(spy.call_args.args[3])
                    self.assertEqual(spy.call_args.kwargs, {"authoritative": True})
                self.assertEqual((step8d.snapshot(producer.home.root), producer.home.high_water("demo").get()), before)
                self.assertEqual(f.home.high_water("demo").get().entry_digest, f.entries()[-1].digest)



class Section20Findings(unittest.TestCase):
    """Q14 cell where real Admission differed from the table's literal value (slice 2b), disposed at R-NB5 (L9g round
    2): the account's literal was incomplete and the observed value conforms, so the cell now pins it. The governed
    claim is also asserted in ``Section20``."""

    def test_14_32_superseded_import_is_refused_ref_record_and_stale_basis(self):
        """F-Q14-32, disposed at R-NB5 (round 2): the account's literal ``as_human(i) -> (False, ("REF_RECORD",))`` was
        incomplete; the observed value conforms. Catalogue §8.4: "Rejections and refusals carry enumerated codes, one
        per failed check". Two checks fail for an import citing a superseded consultation: the reference check
        (``REF_RECORD``: the 8c-ii row's "a superseded one", GR38, ``_external_codes`` needing ``trial.base(c) != F``)
        and currency, Manual §8.3 step 6 ("every basis entry of every submitted support-tier record other than a
        report is satisfied ... otherwise the record is stale"): the import's ``on_record`` entry names a record whose
        base is F (superseded), so ``STALE_BASIS``. Row 14.77 shows the same pair. Pinned observed: the import refused
        exactly ``("REF_RECORD", "STALE_BASIS")``, not admitted, ``valid("model") == F``."""

        with holder(step8c_ii.External) as f:
            c = f.consultation()
            self.assertEqual(f.dispatch(c), (True, ()))
            self.assertEqual(f.dispatch(f.consultation("NOT_ACCEPTED", supersedes=[c["id"]], n=12)), (True, ()))
            i = f.importing(c["id"])
            got = f.as_human(i)
            self.assertEqual(f.admitted(got, i["id"]), (False, ("REF_RECORD", "STALE_BASIS")))
            self.assertEqual(dict(got.refused).get(i["id"]), ("REF_RECORD", "STALE_BASIS"), got)
            self.assertEqual(f.state().valid("model"), F)


class ExternalReadRuns(f9f_ii_iii_fixture()):
    """14.24's fixture (table Q14 §2): ``test_phase_f_step9f_ii_iii.Fixture`` (``AdmittedRuns``, ``/1``, runner class
    ``ci``) with ``test_phase_f_step9d_iii.MANIFEST`` plus ``lib``, an ``EXTERNAL`` unit with a package pin, and a spec
    that declares ``EXECUTION_DEPENDS_ON lib`` when ``RELATION``. No tests of its own (used through ``holder()``)."""

    RELATION = True
    failed = f9d.AdmittedRuns.fail
    fail = unittest.TestCase.fail

    def setUp(self) -> None:
        from . import test_phase_g_step8a as step8a

        lib = f'[[unit]]\nid = "lib"\nkind = "EXTERNAL"\nscope = [{step8a.toml(step8a.FORMS[1])}]\n'
        spec = ("# ssds:rel EVIDENCES code\n# ssds:rel EXECUTION_DEPENDS_ON lib\ndef check():\n    return 1\n"
                if self.RELATION else f9d.SPEC)
        with mock.patch.object(f9d, "MANIFEST", f9d.MANIFEST + lib), mock.patch.object(f9d, "SPEC", spec):
            super().setUp()



# -- slice 3: Q16 (the RP replay harness, its 26 trajectories and the A10 case-24 binding) --------------------------
#
# Detail: the Account §5.16, table ``Q07-Q16-CORE-AND-RP.md`` §C (the one harness) and §D (the trajectories), table
# ``Q16-A10-CASE24.md`` (the A10 §7 case-24 binding); L9d-R17 (the no-publisher replay boundary). The harness is test
# code over L9d's owner pieces, imported, not copied: its ``Recorder`` (every ``Admission.admit`` request and its
# composition), ``Replaying`` (a fresh ``Admission`` at a pinned prefix, writes cut, ``Captured`` entry),
# ``WholeLedgerReplay.replay_admissions`` (each recorded ``ADMISSION`` request re-decided at its recorded prefix:
# decision, reasons, refused codes, the whole entry but its ``incarnation_id``, stored objects, retained parents and
# build-entry check 8) and ``discard_caches``. Publication-dependent entries (``ABSORPTION``, fences,
# ``PublicationWaiting``) are derivation replay only, not renewed publication; no publisher is composed on replay.

from . import test_gate_lift_l9d_replay as l9d
from . import test_phase_g_7a_replay as g7a_replay
from ssds.derivation import State
from ssds.derivation.history import History


class LifecycleAttempt:
    """One ``Admission.admit_lifecycle`` call as made: the record and signature as submitted, the caller's ``obs``, the
    ledger head the attempt was made at (the head its signature covers) and the composition; ``outcome`` is
    ``("ADMITTED", position)``, ``("REFUSED", message)`` for ``EntryInvalid`` or ``("RAISED", text)``. A refused
    attempt is an input although it appends nothing (table §C.1)."""

    def __init__(self, admission, record, signature, obs) -> None:
        chain = read_chain(admission.repository, admission.ledger_id)
        head = chain.entries[chain.readable_through]
        self.key = (str(Path(admission.repository).resolve()), admission.ledger_id)
        self.record, self.signature, self.obs = json.loads(json.dumps(record)), signature, obs
        self.position, self.head = head.entry["position"], head.commit
        self.composed = l9d.Composed.of(admission)
        self.outcome: tuple | None = None


class LifecycleRecorder:
    """A pass-through spy on ``Admission.admit_lifecycle`` (table §C.1): it changes nothing the build does."""

    def __init__(self) -> None:
        self.attempts: list[LifecycleAttempt] = []

    def spy(self, original):
        recorder = self

        def admit_lifecycle(admission, record, signature, obs):
            attempt = LifecycleAttempt(admission, record, signature, obs)
            recorder.attempts.append(attempt)
            try:
                position = original(admission, record, signature, obs)
            except EntryInvalid as e:
                attempt.outcome = ("REFUSED", str(e))
                raise
            except BaseException as e:
                attempt.outcome = ("RAISED", f"{type(e).__name__}: {e}")
                raise
            attempt.outcome = ("ADMITTED", position)
            return position
        return admit_lifecycle


@dataclass
class ReplayingLifecycle(l9d.Replaying):
    """L9d's ``Replaying`` for a lifecycle attempt (table §C.4): ``held_head`` and ``chain`` both give the attempt's
    recorded prefix, so the signature is checked at its own head (it binds ledger, position and head digest), and
    ``commit`` raises ``Captured``. A plain fresh ``Admission`` would read the later head."""

    def chain(self):
        return self.prefix


def rp(h, n: int, subjects=(), witnesses=(), items=()) -> tuple:
    """The compared projection ``rp(h, n)`` (table §C.5): per subject its mode, tenure, run, ACC and each witness's
    bind to the current tenure; membership; ``integrated``; the 7a replay ``normalized`` obligations; per item
    ``(iterations, pending task, candidate_end)``. A position derivation stops at is its exception's type and text."""

    try:
        s = State(h, n)
        d = Support(s)
        w = Workflow(d)
        per_subject = []
        for x in subjects:
            tenure = s.tenure(x)
            run = s.runs.rid(x)
            per_subject.append((x, dict(s.mode_spec(x)), tenure, repr(run) if run is not None else None,
                                tuple(d.acceptances(x)),
                                tuple(j in s.records and d.binds_tenure(j, x, tenure) for j in witnesses)))
        structure = s.view.structure
        membership = tuple((u, structure.subj(u)) for u in sorted(structure.units))
        found = []
        for i in items:
            item = w.items.of(i)
            found.append(None if item is None else (item.iterations,
                                                    item.pending.task if item.pending is not None else None,
                                                    item.candidate_end))
        return (tuple(per_subject), membership, tuple(sorted(s.integrated.items())), g7a_replay.normalized(w),
                tuple(found))
    except Exception as e:  # the position's own refusal is compared too
        return ("STOPS", type(e).__name__, str(e))


class Run:
    """One trajectory's build under the two spies, its named prefixes, and the replay of table §C.3-§C.6."""

    def __init__(self, test: unittest.TestCase) -> None:
        self.test = test
        self.requests = l9d.Recorder()
        self.lifecycles = LifecycleRecorder()
        self.prefixes: dict[str, int] = {}
        self.patches = [mock.patch.object(Admission, "admit", self.requests.spy(Admission.admit)),
                        mock.patch.object(Admission, "admit_lifecycle",
                                          self.lifecycles.spy(Admission.admit_lifecycle))]
        self.spying = False
        self.f = None

    def start(self) -> None:
        for p in self.patches:
            p.start()
        self.spying = True

    def stop(self) -> None:
        if self.spying:
            for p in reversed(self.patches):
                p.stop()
            self.spying = False

    def mark(self, name: str) -> int:
        """P(name): the ledger position after the event (a refused attempt's: the unchanged one)."""

        self.prefixes[name] = self.f.last().position
        return self.prefixes[name]

    def refused(self, name: str, pattern: str, call) -> str:
        """An attempted lifecycle input refused ``EntryInvalid`` matching ``pattern``, appending nothing."""

        before = len(self.f.entries())
        with self.test.assertRaisesRegex(EntryInvalid, pattern) as caught:
            call()
        self.test.assertEqual(len(self.f.entries()), before, f"{name}: a refused attempt appends nothing")
        self.mark(name)
        return str(caught.exception)

    # -- the replay -------------------------------------------------------------------------------------------

    def replay(self, *, subjects=("s1",), witnesses=(), items=(), refused: int | None = None) -> list:
        """Table §C.3-§C.6 over the built ledger: every recorded ``ADMISSION`` request and every lifecycle attempt
        re-decided at its recorded prefix; ``rp`` equal at every position for a cold history, a history resumed from
        ``cold.checkpoint(P)`` at every named prefix and a second cold history, each after ``discard_caches()``.
        Returns the cold projection by position."""

        self.stop()
        t, f = self.test, self.f
        ledger = Path(f.ledger)
        key = (str(ledger.resolve()), "demo")
        chain = read_chain(ledger, "demo")
        t.assertEqual(set(self.requests.requests), {key}, "one ledger, every request recorded on it")
        t.assertTrue(all(a.key == key for a in self.lifecycles.attempts))
        entries = chain.entries[: chain.readable_through + 1]
        kinds = [e.entry["entry_kind"] for e in entries]
        # (§C.4) Admission: L9d's re-decision of every ADMISSION entry, imported and run as it is
        replayed = l9d.WholeLedgerReplay.replay_admissions(t, key, self.requests.requests[key], chain)
        t.assertEqual(replayed, kinds.count("ADMISSION"), "every ADMISSION entry re-decided")
        # (§C.4) every lifecycle attempt, admitted or refused, re-decided at its own head
        admitted = [a for a in self.lifecycles.attempts if a.outcome and a.outcome[0] == "ADMITTED"]
        t.assertEqual(sorted(a.outcome[1] for a in admitted),
                      [e.entry["position"] for e in entries[1:] if e.entry["entry_kind"] == "LIFECYCLE"],
                      "every LIFECYCLE entry after the genesis (``admit_genesis``'s) is one recorded admitted attempt")
        if refused is not None:
            t.assertEqual(sum(1 for a in self.lifecycles.attempts if a.outcome[0] == "REFUSED"), refused,
                          "every refused lifecycle attempt is captured as an input")
        for i, a in enumerate(self.lifecycles.attempts):
            with t.subTest(lifecycle=i, at=a.position, outcome=a.outcome[0]):
                t.assertIn(a.outcome[0], ("ADMITTED", "REFUSED"), a.outcome)
                expected = ("ADMITTED", "equal") if a.outcome[0] == "ADMITTED" else a.outcome
                t.assertEqual(self.redecide_lifecycle(a, ledger), expected, "the re-decided lifecycle attempt")
        # (§C.3, §C.5, §C.6) derivation replay
        cold, last = self.projections(chain, None, subjects, witnesses, items)
        points = sorted(set(self.prefixes.values()) | {a.position for a in self.lifecycles.attempts} | {last})
        for p in points:
            with t.subTest(checkpoint=p):
                l9d.discard_caches()
                saved = self.history(chain).checkpoint(p)
                t.assertEqual(self.projections(chain, saved, subjects, witnesses, items)[0], cold,
                              f"a history resumed from cold.checkpoint({p}) equals the cold one at every position")
        t.assertEqual(self.projections(chain, None, subjects, witnesses, items)[0], cold, "a second cold history")
        outcomes = [a.outcome[0] for a in self.lifecycles.attempts]
        print(f"\n[Q16 replay] {t.id().rsplit('.', 1)[-1]}: {len(kinds)} entries, {replayed} ADMISSION re-decided, "
              f"{outcomes.count('ADMITTED')} admitted and {outcomes.count('REFUSED')} refused lifecycle attempts "
              f"re-decided, rp over {last + 1} positions, checkpoints {points}", file=sys.stderr)
        return cold

    def history(self, chain, checkpoint=None):
        f = self.f
        return History(chain, f.trees, checkpoint, ancestry=f.graph, parents=f.admission.parents)

    def projections(self, chain, checkpoint, subjects, witnesses, items):
        l9d.discard_caches()
        h = self.history(chain, checkpoint)
        return [rp(h, n, subjects, witnesses, items) for n in range(h.last + 1)], h.last

    def redecide_lifecycle(self, a: LifecycleAttempt, ledger: Path) -> tuple:
        """A fresh ``ReplayingLifecycle`` (same home, ledger, trees and ``lifecycle_kinds``; caches discarded) decides
        the attempt again through ``admit_lifecycle(record, signature, obs)`` at its recorded head. Admitted: the
        captured entry equals the stored one but its ``incarnation_id`` (with its objects and retained parents);
        refused: the identical ``EntryInvalid`` message and no capture."""

        t, c = self.test, a.composed
        l9d.discard_caches()
        prefix = read_chain(ledger, a.key[1], head=a.head)
        t.assertEqual(prefix.readable_through, a.position)
        inputs = l9d.Inputs({str(ledger.resolve()), *([str(c.product.resolve())] if c.product else [])})
        fresh = ReplayingLifecycle(c.home, a.key[1], l9d.tree_reader(c.product, ledger), product=c.product,
                                   ancestry=l9d.graph_of(ledger) if c.ancestry else None,
                                   parents=l9d.commit_parents(c.product) if c.parents else None,
                                   retained_trees=(lambda x, r=ledger: read_tree(r, x)) if c.retained else None,
                                   fixture_witnesses=c.fixture_witnesses, lifecycle_kinds=c.lifecycle_kinds,
                                   fixture_offers=c.fixture_offers).pin(prefix, inputs)
        t.assertIsNone(fresh.publisher)
        try:
            fresh.admit_lifecycle(a.record, a.signature, a.obs)
        except l9d.Captured as captured:
            stored = read_chain(ledger, a.key[1]).entries[a.position + 1]
            t.assertEqual(a.outcome, ("ADMITTED", a.position + 1))
            t.assertEqual({k: v for k, v in captured.entry.items() if k != "incarnation_id"},
                          {k: v for k, v in stored.entry.items() if k != "incarnation_id"}, "the whole entry")
            t.assertEqual(captured.objects, dict(stored.objects), "the entry's stored objects")
            t.assertEqual(list(captured.referenced), list(stored.parents[1:]), "the commits the entry retains")
            return ("ADMITTED", "equal")
        except EntryInvalid as e:
            return ("REFUSED", str(e))
        t.fail("the re-decided lifecycle attempt neither appends nor refuses")



@contextmanager
def built(t: unittest.TestCase, make):
    """A trajectory's fixture (an un-entered context manager) set up and built under the two spies."""

    run = Run(t)
    run.start()
    try:
        with make as f:
            run.f = f
            yield run
    finally:
        run.stop()


def mode_tenure(cold, n, i=0) -> tuple:
    """``(mode, tenure)`` of the ``i``-th subject of ``rp`` at position ``n``."""

    return (cold[n][0][i][1], cold[n][0][i][2])


def membership(cold, n) -> dict:
    return dict(cold[n][1])


ADMITTED_FRAME = r"ENACTMENT_FRAME: a cutover needs an admitted producing result in a transformation frame"


def rp_63a(t):
    """RP-63a, 63ddf91 (a) (table §B, §D): E1 ``prepare()``; E2 the ``ADMITTED``-declaration attempt (refused, an
    input); E3 ``cutover()``. Mode and tenure LEGACY and unchanged at P(E1)..P(E3)."""

    with built(t, holder(CutoverFixture)) as run:
        f = run.f
        f.prepare()
        p1 = run.mark("E1")
        before = mode_tenure_now(f)
        t.assertEqual(before[0], LEGACY)
        run.refused("E2", ADMITTED_FRAME, lambda: f.cutover(f.cutover_record(declaration="ADMITTED")))
        p3 = f.cutover()
        t.assertEqual((run.mark("E3"), p3), (p1 + 1, p1 + 1))
        cold = run.replay(refused=1)
        for n in range(p1, p3 + 1):
            t.assertEqual(mode_tenure(cold, n), before, f"rp at {n}")


def mode_tenure_now(f) -> tuple:
    s = f.state()
    return (dict(s.mode_spec("s1")), s.tenure("s1"))


def integrate_attempt(run, name):
    """An integrating request decided by the composed Admission (its publisher reads the live ref)."""

    got = run.f.composed().admit(run.f.integrating_request())
    run.mark(name)
    return got


def proposals(f) -> tuple:
    return tuple(f.state().of_kind("RECONSTRUCTION_PROPOSAL"))


def rp_63b(t):
    """RP-63b / RP-051, 63ddf91 (b) = 051cce3 N5: a parallel second carrier after the first carrier's cutover
    integrates. The latched-end refusal's reasons are a hypothesis of the table (``{OBLIGATION_PREDICATE_UNMET}``, as
    ``test_phase_g_7biv_recutover::Loser::test_t3_loser_stays_ended_after_the_mode_token_returns`` observes). Observed
    at build: ``{CONFORMANCE_FAILED, OBLIGATION_PREDICATE_UNMET, STRUCT_MODE_MIXED}``; this row asserts the governed
    part (REJECT, ``OBLIGATION_PREDICATE_UNMET`` present, not on merits) and ``ReplayFindings`` holds the table's exact
    set as finding F-RP63B (returned to 7b-i, not repinned)."""

    from ssds.admission.checks import on_merits

    with built(t, fixture()) as run:
        f = run.f
        f.qualify()
        run.mark("E1")
        f.review()
        run.mark("E2")
        first = f.saved_carrier()
        f.prepare("concurrent", {"design.md": "# Design\n\nOther pending carrier.\n"})
        run.mark("E3")
        f.cutover()
        run.mark("E4")
        j2 = f.acceptance("s1", frame=f.frame())
        run.mark("E5")
        f.review()
        run.mark("E6")
        second = f.saved_carrier()
        f.restore_carrier(first)
        k = f.publish_change()
        t.assertEqual(run.mark("E7"), k)
        f.restore_carrier(second)
        s = f.state()
        t.assertEqual((dict(s.mode_spec("s1")), s.tenure("s1")), (NATIVE, k))
        frame = f.frame()
        t.assertEqual((frame.exists, frame.no_frame), (False, "ill-formed"))
        item = f.w().items.of(f.o.id)
        t.assertEqual(item.candidate_end, ("3a no frame (ill-formed)", k, None))
        t.assertIsNone(item.pending)
        got = integrate_attempt(run, "E8")
        t.assertEqual(got.decision, "REJECT", got)
        t.assertFalse(on_merits(got.reasons), got)
        t.assertIn("OBLIGATION_PREDICATE_UNMET", got.reasons, "the latched-end non-merit refusal")
        d = f.derive()
        t.assertFalse(d.binds_tenure(j2["id"], "s1", k))
        t.assertNotIn(j2["id"], d.acceptances("s1"))
        t.assertEqual(d.s.tenure("s1"), k, "tenure stays k after E8")
        cold = run.replay(witnesses=(j2["id"],), items=(first[1].id, second[1].id), refused=0)
        t.assertEqual(mode_tenure(cold, k), (NATIVE, k))
        t.assertEqual(mode_tenure(cold, run.prefixes["E8"]), (NATIVE, k))
        t.assertEqual(cold[k][4][1][1:], (None, ("3a no frame (ill-formed)", k, None)), "X2's item at k")
        t.assertIsNotNone(cold[k - 1][4][1][1], "X2 pending until k")


def rp_61b(t):
    """RP-61b, 61cd09b N6 (b): the record before the conditions, integration refused, the same request again (no new
    entry), then the same carrier integrates once the proposal is admitted."""

    with built(t, fixture()) as run:
        f = run.f
        f.prepare()
        run.mark("E1")
        task = f.task.envelope["task_id"]
        f.cutover()
        run.mark("E2")
        f.acceptance("s1", frame=f.frame())
        run.mark("E3")
        f.review()
        run.mark("E4")
        item = f.w().items.of(f.o.id)
        before = (item.pending.task, item.iterations, item.budget_spent, f.head())
        a = f.composed()
        request = f.integrating_request()
        got = a.admit(request)
        run.mark("E5")
        t.assertEqual((got.decision, set(got.reasons)), ("REJECT", {"ENACTMENT_CUTOVER"}))
        t.assertIsNone(f.last().entry["admission"]["integrates"])
        entries = len(f.entries())
        again = a.admit(request)
        run.mark("E6")
        t.assertEqual((again.position, again.decision, len(f.entries())), (got.position, got.decision, entries))
        item = f.w().items.of(f.o.id)
        t.assertEqual((item.pending.task, item.iterations, item.budget_spent, f.head()), before)
        f.proposal()
        run.mark("E7")
        k = f.publish_change()
        t.assertEqual(run.mark("E8"), k)
        s = f.state()
        t.assertEqual((s.tenure("s1"), s.integrated.get(task)), (k, k), "the same task as E1 integrates")
        cold = run.replay(items=(f.o.id,), refused=0)
        t.assertEqual(cold[run.prefixes["E6"]][4], cold[run.prefixes["E4"]][4], "the item unchanged by the wait")
        t.assertEqual(mode_tenure(cold, k), (NATIVE, k))
        t.assertEqual(mode_tenure(cold, k - 1)[0], LEGACY)


def rp_62(t):
    """RP-62, #62 later lowering: RECONSTRUCTED, then PARTIAL after the base, at minimum RECONSTRUCTED."""

    with built(t, fixture()) as run:
        f = run.f
        f.qualify()
        run.mark("E1")
        h1, = proposals(f)
        f.review()
        run.mark("E2")
        t.assertEqual(f.one().conditions, (True,) * 6)
        h2 = f.proposal("PARTIAL")["id"]
        run.mark("E3")
        one = f.one()
        t.assertEqual(one.missing, (1,))
        t.assertEqual(one.reconstruction.counting, (h1, h2))
        got = integrate_attempt(run, "E4")
        t.assertEqual((got.decision, set(got.reasons)), ("REJECT", {"ENACTMENT_CUTOVER"}))
        t.assertIsNotNone(f.w().items.of(f.o.id).pending, "pending kept")
        t.assertEqual(f.state().mode_spec("s1"), LEGACY)
        cold = run.replay(items=(f.o.id,), refused=0)
        t.assertEqual(mode_tenure(cold, run.prefixes["E4"])[0], LEGACY)


def rp_63_1(t):
    """RP-63.1, #63 element 1: PARTIAL at minimum PARTIAL satisfies condition 1 and integrates."""

    with built(t, fixture("PARTIAL")) as run:
        f = run.f
        f.proposal("PARTIAL")
        run.mark("E1")
        f.prepare()
        run.mark("E2")
        f.cutover()
        run.mark("E3")
        j = f.acceptance("s1", frame=f.frame())
        run.mark("E4")
        f.review()
        run.mark("E5")
        one = f.one()
        t.assertEqual((one.conditions[0], one.minimum, one.missing), (True, "PARTIAL", ()))
        k = f.publish_change()
        t.assertEqual(run.mark("E6"), k)
        t.assertEqual(mode_tenure_now(f), (NATIVE, k))
        cold = run.replay(witnesses=(j["id"],), items=(f.o.id,), refused=0)
        t.assertEqual(mode_tenure(cold, k), (NATIVE, k))
        t.assertEqual(mode_tenure(cold, k - 1)[0], LEGACY)


def rp_63_2(t):
    """RP-63.2, #63 element 2: RECONSTRUCTED at the default minimum RECONSTRUCTED."""

    with built(t, fixture()) as run:
        f = run.f
        f.qualify()
        run.mark("E1")
        one = f.one()
        t.assertEqual((one.conditions, one.minimum), ((True,) * 6, "RECONSTRUCTED"))
        f.review()
        run.mark("E2")
        k = f.publish_change()
        t.assertEqual(run.mark("E3"), k)
        t.assertEqual(mode_tenure_now(f), (NATIVE, k))
        cold = run.replay(items=(f.o.id,), refused=0)
        t.assertEqual(mode_tenure(cold, k), (NATIVE, k))
        t.assertEqual(mode_tenure(cold, k - 1)[0], LEGACY)


def rp_63_3(t):
    """RP-63.3, #63 element 3: a single PARTIAL below the minimum RECONSTRUCTED refuses the integration."""

    with built(t, fixture()) as run:
        f = run.f
        f.proposal("PARTIAL")
        run.mark("E1")
        f.prepare()
        run.mark("E2")
        f.cutover()
        run.mark("E3")
        f.acceptance("s1", frame=f.frame())
        run.mark("E4")
        f.review()
        run.mark("E5")
        one = f.one()
        t.assertEqual((one.missing, one.reconstruction.status), ((1,), "PARTIAL"))
        before = mode_tenure_now(f)
        got = integrate_attempt(run, "E6")
        t.assertEqual((got.decision, set(got.reasons)), ("REJECT", {"ENACTMENT_CUTOVER"}))
        t.assertEqual(mode_tenure_now(f), before)
        t.assertEqual(before[0], LEGACY)
        cold = run.replay(items=(f.o.id,), refused=0)
        t.assertEqual(mode_tenure(cold, run.prefixes["E6"]), before)


import re as _re

ALREADY_INTEGRATED = _re.escape("ENACTMENT_FRAME: the carrier enactment already integrated")
WRONG_KIND = _re.escape("ENACTMENT_FRAME: the carrier needs its bound accepted item of the subject's "
                        "authoring/migration kind")
ALREADY_ADMITTED = _re.escape("ENACTMENT_FRAME: a cutover of this subject is already admitted in this enactment")


def kind_fixture(kind, authority, item_kind):
    """F-KIND(kind, authority, item_kind): the per-ledger ``BoundKindFixture`` of
    ``test_phase_g_7a_admission::CarrierKinds::test_correct_authoring_kind_is_required_even_with_empty_writes``."""

    from .test_lint import item_block

    slots = '["claims", "unverified_assumptions", "deviations", "o1_content"' + (
        ', "revision_assessments"' if authority in ("D1", "D2") else '') + ']'
    block = item_block(kind=item_kind, extra_item=f'authority = "{authority}"\n' if authority else '',
                       write_scope='[]', affected='["s1"]', scientific="NOT_APPLIES", o1_verifier='"REVIEW"',
                       secondary="[]", dependencies="{}", slots=slots)
    cls = type("BoundKindFixture", (CutoverFixture,), {
        "INITIAL": l8i.NESTED.replace('kind = "D3"', f'kind = "{kind}"'), "BLOCK": block, "FOLLOWUPS": (),
        "extra_policy": lambda f: f'[domains.{kind}]\ncutover_holders = ["{f.human()}"]\n'})
    return holder(cls)


def prepare_kind(f, authority):
    values = dict(l8i.AUTHOR_SLOTS)
    if authority in ("D1", "D2"):
        values["revision_assessments"] = {"none": "NONE_MADE"}
    f.prepare_candidate("item", {"pkg/a.py": "a = 1\n"}, values)


def no_effect(t, f, run, name, pattern, call):
    """A refused cutover attempt: no append, ``VIOLATION``, mode and tenure unchanged."""

    s = f.state()
    before = (s.of_kind("VIOLATION"), dict(s.mode_spec("s1")), s.tenure("s1"))
    message = run.refused(name, pattern, call)
    s = f.state()
    t.assertEqual((s.of_kind("VIOLATION"), dict(s.mode_spec("s1")), s.tenure("s1")), before)
    return message


def rp_19(t):
    """RP-19, §19 ``cutover_record_after_carrier_integrated_refused`` (model ``cases_s5_14_25.py``; catalogue §19.5),
    four inputs on four ledgers, (True, False, False, False). L2's premise (a D4 ``MIGRATE`` carrier with no cutover
    integrates as an ordinary integration) is the table's hypothesis: observed admissible here (``publish_change``
    asserts ACCEPT)."""

    with t.subTest(ledger="L1"), built(t, kind_fixture("D4", None, "MIGRATE")) as run:
        f = run.f
        prepare_kind(f, None)
        p1 = run.mark("E1")
        t.assertEqual(f.cutover(), p1 + 1)
        run.mark("E2")
        run.replay(refused=0)
    with t.subTest(ledger="L2"), built(t, kind_fixture("D4", None, "MIGRATE")) as run:
        f = run.f
        prepare_kind(f, None)
        run.mark("E1")
        f.review()
        run.mark("E2")
        k = f.publish_change()
        t.assertEqual(run.mark("E3"), k)
        no_effect(t, f, run, "E4", ALREADY_INTEGRATED, lambda: f.cutover(f.cutover_record()))
        t.assertEqual(dict(f.state().mode_spec("s1")), LEGACY)
        cold = run.replay(refused=1)
        t.assertEqual(mode_tenure(cold, run.prefixes["E4"])[0], LEGACY)
    with t.subTest(ledger="L3"), built(t, kind_fixture("D2", None, "MIGRATE")) as run:
        f = run.f
        prepare_kind(f, None)
        run.mark("E1")
        no_effect(t, f, run, "E2", WRONG_KIND, lambda: f.cutover(f.cutover_record()))
        run.replay(refused=1)
    with t.subTest(ledger="L4"), built(t, kind_fixture("D2", "D2", "AUTHOR")) as run:
        f = run.f
        prepare_kind(f, "D2")
        run.mark("E1")
        f.cutover()
        run.mark("E2")
        no_effect(t, f, run, "E3", ALREADY_ADMITTED, lambda: f.cutover(f.cutover_record(quiescence=[
            {"run": {"kind": "BRANCH", "locator": "another"}, "disposition": "PINNED"}])))
        run.replay(refused=1)


def rp_61a_c(t):
    """RP-61a/c, 61cd09b N6 (a) the designated human and (c) the kinds. (c)'s other two ledgers are RP-19's L1
    (admitted) and L3 (refused), not rebuilt here; the two added ledgers refuse the other direction."""

    with t.subTest(case="a"), built(t, holder(CutoverFixture)) as run:
        f = run.f
        f.prepare()
        run.mark("E1")
        agent = with_id({**f.cutover_record(), "actor": "agent:untrusted/1", "actor_class": "AGENT"})
        no_effect(t, f, run, "A1", "verifying approval", lambda: f.cutover(agent))
        human_b = human_key_id(f.public_b)
        no_effect(t, f, run, "A2", "AUTH_ACTOR", lambda: f.cutover(f.cutover_record(actor=human_b),
                                                                    private=f.private_b))
        f.cutover()
        run.mark("E2")
        run.replay(refused=2)
    for kind, authority in (("D4", "D3"), ("D3", "D2")):
        with t.subTest(case="c", kind=kind, authority=authority), built(t, kind_fixture(kind, authority,
                                                                                         "AUTHOR")) as run:
            f = run.f
            prepare_kind(f, authority)
            run.mark("E1")
            no_effect(t, f, run, "E2", WRONG_KIND, lambda: f.cutover(f.cutover_record()))
            run.replay(refused=1)


def rp_f03(t):
    """RP-f03, f03b15e N5: a late record after the carrier integrated is refused with no mode effect; the further
    iteration's cutover needs and gets a new enactment."""

    with built(t, holder(CutoverFixture)) as run:
        f = run.f
        f.prepare(files={"pkg/a.py": "a = 2\n"})
        run.mark("E1")
        e1, o1 = f.task.envelope["task_id"], f.o.id
        f.review()
        run.mark("E2")
        k = f.publish_change()
        t.assertEqual(run.mark("E3"), k)
        violations = f.state().of_kind("VIOLATION")
        no_effect(t, f, run, "E4", ALREADY_INTEGRATED, lambda: f.cutover(f.cutover_record()))
        s = f.state()
        t.assertEqual(dict(s.mode_spec("s1")), LEGACY)
        t.assertEqual(s.of_kind("VIOLATION"), violations)
        t.assertIsNone(f.w().items.of(o1).pending)
        t.assertEqual(s.integrated[e1], k)
        t.assertEqual(cutover.records(s, e1, "s1"), ())
        f.prepare("concurrent", {"pkg/a.py": "a = 2\n", "design.md": "# Design\n\nNext iteration.\n"})
        p5 = run.mark("E5")
        t.assertNotEqual(f.task.envelope["task_id"], e1)
        t.assertEqual(f.cutover(), p5 + 1)
        run.mark("E6")
        t.assertEqual(len(cutover.records(f.state(), f.task.envelope["task_id"], "s1")), 1)
        cold = run.replay(items=(o1, f.o.id), refused=1)
        t.assertEqual(mode_tenure(cold, run.prefixes["E4"])[0], LEGACY)
        t.assertEqual(dict(cold[k][2]).get(e1), k)


def unit_fixture(source=None):
    """F-NU (``_unit_cutover_fixture.py::fixture(NativeUnit)``: unit ``p`` LEGACY ``s1`` -> NATIVE ``s2``); with
    ``source`` UNGOVERNED, F-NU-U (the ``Ungoverned`` construction of
    ``test_phase_g_7bii_boundaries::Boundaries::test_t28_optional_legacy_basis_and_ungoverned_empty_basis``)."""

    from ._unit_cutover_fixture import NativeUnit, fixture as unit

    if source is None:
        return unit()
    return unit(type("Ungoverned", (NativeUnit,), {"MODES": {**NativeUnit.MODES, "s1": source}}))


def unit_refusals(t, f, run, *attempts):
    """Refused unit-cutover attempts ``(name, pattern, call)``: no append, ``u`` stays in ``s1``."""

    for name, pattern, call in attempts:
        run.refused(name, pattern, call)
        t.assertEqual(f.state().view.structure.subj("u"), "s1")


def rp_71_2(t, source):
    """RP-71.2-U / RP-71.2-L, #71 element 2: a unit cutover into NATIVE in an ``ADMITTED`` or foreign frame is refused
    ``ENACTMENT_FRAME``; the transformation-frame record is admitted and the carrier integrates, with the release
    for a LEGACY source and with none (and no ``LEGACY_RELEASE`` in the ledger) for an UNGOVERNED one."""

    from .test_gate_lift_l8i_integration import UNGOVERNED

    ungoverned = source == "U"
    with built(t, unit_fixture(UNGOVERNED if ungoverned else None)) as run:
        f = run.f
        f.proposal()
        run.mark("E1")
        f.prepare()
        run.mark("E2")
        unit_refusals(t, f, run,
                      ("A1", "ENACTMENT_FRAME", lambda: f.cutover(f.cutover_record(declaration="ADMITTED"))),
                      ("A2", "ENACTMENT_FRAME",
                       lambda: f.cutover(f.cutover_record(declaration={"transformation": "sha256:" + "f" * 64}))))
        f.cutover()
        run.mark("E3")
        j = f.acceptance("s2", frame=f.frame())
        run.mark("E4")
        f.review()
        run.mark("E5")
        if not ungoverned:
            f.release("p")
            run.mark("R")
        t.assertEqual(f.one().missing, ())
        k = f.publish_change()
        t.assertEqual(run.mark("E6"), k)
        s = f.state()
        t.assertEqual(s.view.structure.subj("u"), "s2")
        t.assertEqual(bool(s.of_kind("LEGACY_RELEASE")), not ungoverned)
        cold = run.replay(subjects=("s1", "s2"), witnesses=(j["id"],), items=(f.o.id,), refused=2)
        t.assertEqual((membership(cold, k - 1)["u"], membership(cold, k)["u"]), ("s1", "s2"))
        t.assertEqual(mode_tenure(cold, k, 1), (NATIVE, k))


def rp_76(t):
    """RP-76, #76: LEGACY -> NATIVE needs the release; membership asserted at every position (the element T20/T22
    omit): ``u`` is in ``s1`` through ``k - 1`` and in ``s2`` from ``k``."""

    from ssds.admission.checks import on_merits

    with built(t, unit_fixture()) as run:
        f = run.f
        f.proposal()
        run.mark("E1")
        f.prepare()
        run.mark("E2")
        f.cutover()
        run.mark("E3")
        j = f.acceptance("s2", frame=f.frame())
        run.mark("E4")
        f.review()
        run.mark("E5")
        got = integrate_attempt(run, "E6")
        t.assertEqual((got.decision, set(got.reasons)), ("REJECT", {"ENACTMENT_RELEASE"}))
        t.assertFalse(on_merits(got.reasons))
        t.assertIsNotNone(f.w().items.of(f.o.id).pending, "X pending")
        f.release("p")
        run.mark("E7")
        k = f.publish_change()
        t.assertEqual(run.mark("E8"), k)
        cold = run.replay(subjects=("s1", "s2"), witnesses=(j["id"],), items=(f.o.id,), refused=0)
        t.assertEqual([membership(cold, n)["u"] for n in range(len(cold))],
                      ["s1"] * k + ["s2"] * (len(cold) - k), "membership per position")


def rp_81_conditions(t):
    """RP-81.1-3, #81 conditions 1-3: each isolated missing condition refuses ``{ENACTMENT_CUTOVER}``; its relief lets
    the same carrier publish (``test_phase_g_7bii_integration::Integration::
    test_t6_t7_t9_independent_conditions_and_same_carrier_relief``'s sequence)."""

    for missing in (1, 2, 3):
        with t.subTest(condition=missing), built(t, unit_fixture()) as run:
            f = run.f
            if missing != 1:
                f.proposal()
                run.mark("E0")
            f.prepare(files={"pkg/sub/u.py": "u = 2\n"} if missing == 2 else None)
            run.mark("E1")
            task = f.task.envelope["task_id"]
            f.cutover()
            f.release("p")
            run.mark("E2")
            if missing != 3:
                f.acceptance("s2", frame=f.frame())
            f.review()
            run.mark("E3")
            t.assertEqual(f.one().missing, (missing,))
            got = integrate_attempt(run, "E4")
            t.assertEqual((got.decision, set(got.reasons)), ("REJECT", {"ENACTMENT_CUTOVER"}))
            t.assertIsNotNone(f.w().items.of(f.o.id).pending)
            if missing == 1:
                f.proposal()
            elif missing == 2:
                a, b = f.one().endpoints
                f.equivalence(target={"unit": "p", "from": a, "to": b, "class": "MIGRATION"})
            else:
                f.acceptance("s2", frame=f.frame())
            run.mark("E5")
            t.assertEqual(f.one().missing, ())
            k = f.publish_change()
            t.assertEqual(run.mark("E6"), k)
            t.assertEqual(f.state().integrated.get(task), k, "relief: the same carrier publishes")
            run.replay(subjects=("s1", "s2"), items=(f.o.id,), refused=0)


def rp_81_q(t):
    """RP-81.q, #81 quiescence (SD-230): a missing list, a duplicate run and a lowercase kind are each refused
    ``SCHEMA_RECORD``; the well-formed record is admitted and stored inert."""

    with built(t, unit_fixture()) as run:
        f = run.f
        f.prepare()
        run.mark("E1")
        good = f.cutover_record()
        unit_refusals(t, f, run, *[
            (name, "SCHEMA_RECORD", lambda fields=fields: f.cutover(with_id({**good, "fields": fields})))
            for name, fields in (
                ("missing", {k: v for k, v in good["fields"].items() if k != "quiescence"}),
                ("duplicate", {**good["fields"], "quiescence": [{"run": {"kind": "TASK", "locator": "x"},
                                                                 "disposition": "PINNED"}] * 2}),
                ("lowercase", {**good["fields"], "quiescence": [{"run": {"kind": "task", "locator": "x"},
                                                                 "disposition": "PINNED"}]}))])
        runs = [{"run": {"kind": k, "locator": " $(inert)/../same "}, "disposition": "PINNED"}
                for k in ("TASK", "BRANCH", "WORKPLAN")]
        k = f.cutover(f.cutover_record(quiescence=runs))
        t.assertEqual(run.mark("E2"), k)
        from ssds.derivation.unit_cutover import records as unit_records

        fact, = unit_records(f.state(), f.task.envelope["task_id"])
        t.assertEqual((fact.position, fact.record["fields"]["quiescence"]), (k, runs))
        t.assertEqual(f.state().view.structure.subj("p"), "s1", "stored inert")
        cold = run.replay(subjects=("s1", "s2"), refused=3)
        t.assertEqual(membership(cold, k), membership(cold, k - 1))


def rp_81_s(t):
    """RP-81.s, #81 unauthorized signer: a registered non-holder (``AUTH_ACTOR``) and a forged signature (the
    "verifying" approval refusal) append nothing; the holder's record is admitted. The manufactured-chain negative
    ``test_phase_g_7bii_replay::Replay::test_t21_forged_human_approval_stops_before_its_record`` stays the
    derivation half."""

    with built(t, unit_fixture()) as run:
        f = run.f
        f.prepare()
        run.mark("E1")
        human_b = human_key_id(f.public_b)
        r = f.cutover_record()
        unit_refusals(t, f, run,
                      ("A1", "AUTH_ACTOR", lambda: f.cutover(f.cutover_record(actor=human_b), private=f.private_b)),
                      ("A2", "verifying approval", lambda: f.admission.admit_lifecycle(r, "not-a-signature",
                                                                                       f.head())))
        f.cutover()
        run.mark("E2")
        run.replay(subjects=("s1", "s2"), refused=2)


def rp_81_d(t):
    """RP-81.d, #81 missing decision: no record and the T acceptance also missing; the integration attempt is refused
    exactly ``{ENACTMENT_MISSING}`` (no ``ENACTMENT_CUTOVER``: ii RN2), not on merits, and the integration frame is
    never trialled (``test_phase_g_7bii_integration::Integration::test_t11_t13_t16_late_release_same_pending_carrier``'s
    first leg)."""

    from ssds.admission.checks import on_merits

    with built(t, unit_fixture()) as run:
        f = run.f
        f.acceptance("s1", legacy=True)
        f.proposal()
        f.prepare()
        f.review()
        run.mark("E1")
        admission = f.composed()
        trial, frames = admission.trial, []

        def observe(*args, **kwargs):
            frames.append(kwargs.get("frame", args[3] if len(args) > 3 else None) is not None)
            return trial(*args, **kwargs)
        held = f.head()
        with mock.patch.object(admission, "trial", observe):
            got = admission.admit(f.integrating_request())
        run.mark("E2")
        t.assertEqual((got.decision, set(got.reasons)), ("REJECT", {"ENACTMENT_MISSING"}))
        t.assertFalse(on_merits(got.reasons))
        t.assertFalse(any(frames), "no trial of the integration frame")
        t.assertEqual((f.head(), f.state().view.structure.subj("u")), (held, "s1"))
        run.replay(subjects=("s1", "s2"), items=(f.o.id,), refused=0)


def unit_rollback_fixture():
    """F-UR: ``_rollback_fixture.py::fixture(units(HOME="s3"))`` as ``test_phase_g_7biii_unit::UnitReplay`` uses it
    (the native-genesis unit ``p`` with ``u`` in NATIVE ``s3``, exiting to LEGACY ``s4``)."""

    from ._rollback_fixture import fixture as rollback
    from .test_phase_g_7biii_unit import units

    return rollback(units(HOME="s3"))


def subj_pu(cold, n) -> tuple:
    m = membership(cold, n)
    return (m["u"], m["p"])


def rp_unit_exit(t, *, no_baseline):
    """RP-72 (``no_baseline`` False), #72 element 1: a NATIVE -> LEGACY unit rollback in an ``ADMITTED`` frame, a
    foreign transformation and a target of UNGOVERNED are refused (``ENACTMENT_FRAME``, ``ENACTMENT_FRAME``,
    ``ENACTMENT_ROLLBACK``); the eligible exit integrates and moves ``u``/``p`` from ``s3`` to ``s4`` at ``k``.
    RP-79a (``no_baseline`` True), #79's exit legs: the same plus a record without a baseline (``{"unit": "p", "from":
    NATIVE, "to": LEGACY}``, as ``test_phase_g_7biii_records::Envelopes::
    test_t2_each_envelope_refuses_at_lifecycle_admission``) refused ``ENACTMENT_ROLLBACK``. D1/D2 exits stay BLOCKED
    (SQ15/AB2)."""

    from ._rollback_fixture import UNGOVERNED as UNGOVERNED_TARGET

    with built(t, unit_rollback_fixture()) as run:
        f = run.f
        f.exit_carrier()
        run.mark("E1")
        attempts = [("A1", "ENACTMENT_FRAME", lambda: f.cutover(f.unit_rollback_record(declaration="ADMITTED"))),
                    ("A2", "ENACTMENT_FRAME", lambda: f.cutover(f.unit_rollback_record(
                        declaration={"transformation": "sha256:" + "e" * 64}))),
                    ("A3", "ENACTMENT_ROLLBACK", lambda: f.cutover(f.unit_rollback_record(target=UNGOVERNED_TARGET)))]
        if no_baseline:
            attempts.append(("A4", "ENACTMENT_ROLLBACK", lambda: f.cutover(with_id({
                **f.unit_rollback_record(), "fields": {"unit": "p", "from": NATIVE, "to": LEGACY}}))))
        for name, pattern, call in attempts:
            run.refused(name, pattern, call)
            t.assertEqual(f.state().view.structure.subj("u"), "s3")
        f.cutover(f.unit_rollback_record())
        run.mark("E2")
        t.assertEqual(f.state().view.structure.subj("u"), "s3", "no unit effect at the lifecycle position")
        f.review()
        run.mark("E3")
        k = f.integrate()
        t.assertEqual(run.mark("E4"), k)
        cold = run.replay(subjects=("s3", "s4"), items=(f.o.id,), refused=len(attempts))
        t.assertEqual((subj_pu(cold, k - 1), subj_pu(cold, k)), (("s3", "s3"), ("s4", "s4")))


def rp_79b(t):
    """RP-79b, #79 no unit record (``test_phase_g_7biii_unit::Window::
    test_t14_no_record_is_struct_mode_mixed_and_nothing_moves``'s sequence): a refused malformed attempt supplies no
    approval; the legal native exit with no record is refused with ``STRUCT_MODE_MIXED`` (a merit code) and nothing
    moves. Since the F-RP79B repair the decision's reasons are ``(STRUCT_MODE_MIXED,)`` alone and ``on_merits`` of
    the decision is True (the table's read; GL 7b-iii/B9-G11, 7b-iii detailing R7): X ends, as
    ``ReplayFindings::test_rp_79b_no_record_exit_refusal_is_on_merits`` pins."""

    from ssds.admission.checks import on_merits
    from ssds.admission.engine import integration_codes

    with built(t, unit_rollback_fixture()) as run:
        f = run.f
        f.exit_carrier()
        run.mark("E1")
        run.refused("A1", "SCHEMA_RECORD", lambda: f.cutover(f.unit_rollback_record(baseline={"protocol": "7.2.1"})))
        f.review()
        run.mark("E2")
        t.assertEqual(integration_codes(f.cand, f.derive(), f.task.binding(f.integrating_request())) & {
            "STRUCT_MODE_MIXED", "ENACTMENT_MISSING", "ENACTMENT_ROLLBACK"}, {"STRUCT_MODE_MIXED"})
        admission = f.composed()  # creates the integration ref at the head
        ref, held = f.ref(), f.head()
        got = admission.admit(f.integrating_request())
        run.mark("E3")
        t.assertEqual((got.decision, got.reasons), ("REJECT", ("STRUCT_MODE_MIXED",)))
        t.assertTrue(on_merits(got.reasons), "a merit decision: the carrier ends (as t14 asserts)")
        t.assertEqual((f.ref(), f.head(), f.state().view.structure.subj("u")), (ref, held, "s3"))
        t.assertEqual(f.last().entry["admission"]["integrates"], f.x, "a merit REJECT names X (F35; R107)")
        t.assertIsNone(f.w().items.of(f.o.id).pending)
        cold = run.replay(subjects=("s3", "s4"), items=(f.o.id,), refused=1)
        t.assertEqual(subj_pu(cold, run.prefixes["E3"]), ("s3", "s3"))


def rp_79c(t):
    """RP-79c, #79 an ineligible recorded approval (``test_phase_g_7biii_unit::Approval::
    test_t15_compromised_signer_makes_the_approval_ineligible_and_waits``, compromise at the record): the
    ``KEY_LIFECYCLE`` compromise is a lifecycle input; the integration is refused ``ENACTMENT_MISSING`` alone, not on
    merits, and X stays pending."""

    from ssds.admission.checks import on_merits

    with built(t, unit_rollback_fixture()) as run:
        f = run.f
        f.exit_carrier()
        run.mark("E1")
        p_c = f.cutover(f.unit_rollback_record())
        run.mark("E2")
        f.review()
        run.mark("E3")
        f.lifecycle("COMPROMISED", {"role": "HUMAN", "id": f.human(), "public_key": f.public}, from_position=p_c)
        run.mark("E4")
        admission = f.composed()  # creates the integration ref at the head
        ref = f.ref()
        got = admission.admit(f.integrating_request())
        run.mark("E5")
        t.assertEqual((got.decision, got.reasons), ("REJECT", ("ENACTMENT_MISSING",)))
        t.assertFalse(on_merits(got.reasons))
        t.assertEqual((f.ref(), f.state().view.structure.subj("u")), (ref, "s3"))
        t.assertIsNotNone(f.w().items.of(f.o.id).pending, "a non-merit wait keeps X pending")
        run.replay(subjects=("s3", "s4"), items=(f.o.id,), refused=0)


def rp_79d(t):
    """RP-79d, #79 the composed return (``test_phase_g_7biv_unit.RoundTrip``): the unit's first stay (in, out), its
    second entry from its actual legacy source ``s4`` refused ``ENACTMENT_RELEASE`` until ``s4``'s release, then it
    integrates; only the new carrier's acceptance counts."""

    from ._rollback_fixture import fixture as rollback
    from . import test_phase_g_7biv_unit as g7biv_unit

    with built(t, rollback(g7biv_unit.RoundTrip)) as run:
        f = run.f
        k_in, k_out = f.first_stay()
        run.mark("E1")
        run.prefixes["k_in"], run.prefixes["k_out"] = k_in, k_out
        w2 = f.second_entry()
        run.mark("E2")
        got = integrate_attempt(run, "E3")
        t.assertEqual((got.decision, set(got.reasons)), ("REJECT", {"ENACTMENT_RELEASE"}))
        f.release("p")
        run.mark("E4")
        k2 = f.integrate()
        t.assertEqual(run.mark("E5"), k2)
        d = f.derive()
        t.assertEqual((d.s.view.structure.subj("u"), dict(d.s.mode_spec("s2")), dict(d.s.mode_spec("s4"))),
                      ("s2", NATIVE, LEGACY))
        t.assertEqual(d.s.tenure("s2"), k2)
        t.assertEqual(d.acceptances("s2"), [w2["id"]])
        t.assertFalse(d.binds_tenure(f.first_witness["id"], "s2", k2))
        t.assertLess(k_in, k_out)
        t.assertLess(k_out, k2)
        cold = run.replay(subjects=("s2", "s4"), witnesses=(f.first_witness["id"], w2["id"]), items=(f.o.id,),
                          refused=0)
        t.assertEqual(membership(cold, k2)["u"], "s2")
        t.assertEqual(mode_tenure(cold, k2), (NATIVE, k2))
        t.assertEqual(cold[k2][0][0][4], (w2["id"],))
        t.assertEqual(cold[k2][0][0][5], (False, True))


def rp_f22(t):
    """RP-f22, f22b4dc N5 (F-RT): the sequence of ``test_phase_g_7biv_replay::Replay::
    test_t18_cold_and_warm_agree_around_every_round_trip_event`` with the two refused attempts of
    ``test_phase_g_7biv_recutover::Identity::test_t2_fresh_old_enactment_request_exact_replay_and_re_signed_record``
    after ``kb`` (e1's fresh integrating request: REJECT ``OBLIGATION_REENACTED``; e1's re-signed record:
    ``ENACTMENT_FRAME``). T18's derivation parity is bound, not duplicated; this row adds re-decision and membership.
    BLOCKED legs: the RQ-3 LEGACY-era own witness (SQ17, pinned only) and a D1/D2 second cutover (SQ16/AB2)."""

    from ._recutover_fixture import fixture as recut
    from ssds.dispatcher.requests import integration_request

    with built(t, recut()) as run:
        f = run.f
        l0 = f.acceptance("s1", legacy=True)
        run.mark("l0")
        f.proposal()
        f.prepare()
        e1, cand1 = f.leg(None, None), f.cand
        f.record_cutover()
        run.mark("c1")
        j1 = f.acceptance("s1", frame=f.frame())
        run.mark("j1")
        f.review()
        k1 = f.publish_change()
        t.assertEqual(run.mark("k1"), k1)
        f.carrier("again")
        jpre = f.acceptance("s1", frame=f.frame())
        run.mark("jpre")
        f.review()
        kb = f.rollback()
        t.assertEqual(run.mark("kb"), kb)
        fresh = f.composed().admit(integration_request(e1.task, cand1, len(f.entries()) - 1, f.head()))
        run.mark("fresh-e1")
        t.assertEqual(fresh.decision, "REJECT")
        t.assertIn("OBLIGATION_REENACTED", fresh.reasons, fresh)
        run.refused("re-signed-e1", "ENACTMENT_FRAME",
                    lambda: f.cutover(f.cutover_record(declaration={"transformation": e1.x})))
        l1 = f.fresh_import(l0, "2026-11-01T00:00:00Z")
        run.mark("l1")
        f.record_cutover()
        run.mark("c2")
        wait = f.integrate()
        run.mark("wait")
        t.assertEqual(wait.reasons, ("ENACTMENT_CUTOVER",))
        jpost = f.stamped_acceptance("s1", "2026-11-02T00:00:00Z")
        run.mark("jpost")
        k2 = f.publish_change()
        t.assertEqual(run.mark("k2"), k2)
        witnesses = (l0["id"], j1["id"], jpre["id"], l1["id"], jpost["id"])
        cold = run.replay(witnesses=witnesses, refused=1)
        t.assertEqual((mode_tenure(cold, k1), mode_tenure(cold, kb), mode_tenure(cold, k2)),
                      ((NATIVE, k1), (LEGACY, kb), (NATIVE, k2)))
        t.assertEqual(cold[k2][0][0][4], (jpost["id"],))
        t.assertEqual(cold[k2][0][0][5], (False, False, False, False, True))


def rp_362(t):
    """RP-362, 362af9f N6 (group-7 B), F-GATE (``test_phase_g_7bi_consumers.native_fixture("D2", gates=True)`` and its
    ``assessed`` steps): the ``GATE`` obligation is present and equal from scratch, from every named checkpoint and on
    another home whose Dispatcher journal is empty, contradictory or unreadable (the variants of
    ``test_phase_g_7a_replay::Replay::test_journals_cannot_change_obligations_runs_or_reference_verdicts``).
    BLOCKED: the positive gate decision (AB2). UNEXECUTED at the Dispatcher owner (7a slice 4 N3): the reissued
    cutover task; asserted here only that the real path (``ssds.dispatcher.requests.reissues``) issues none."""

    import shutil

    from ssds.dispatcher.journal import Journal
    from ssds.dispatcher.requests import reissues
    from .test_phase_g_7bi_consumers import assessed, native_fixture

    with built(t, native_fixture("D2", gates=True)) as run:
        f = run.f
        assessed(f)
        run.mark("E6")

        def gate(w):
            o, = w.of_kind("GATE")
            r = w.readiness(o)
            return (o.id, o.kind, o.target_json, o.holder, r.state, r.waiting_on)

        def obligations(w):
            return (gate(w), g7a_replay.normalized(w))

        here = obligations(f.frame_workflow())
        t.assertEqual(here[0][1], "GATE")
        host = f.root / "other-host"
        shutil.copytree(f.home.root, host)
        other = replace(f.admission, home=type(f.home)(host))
        journal = Journal(other.home, "demo")
        journal.path.unlink()
        issued = f.issued[-1]
        for state in ("empty", "contradictory", "unavailable"):
            with t.subTest(journal=state):
                if journal.path.exists():
                    journal.path.unlink()
                if state == "contradictory":
                    journal.intent(issued.envelope["task_id"], "contradictory-obligation", 0, "sha256:" + "a" * 64)
                    journal.finished(issued.envelope["task_id"])
                    journal.intent("journal-only-task", "journal-only-obligation", 0, "sha256:" + "b" * 64)
                    journal.handed("journal-only-task")
                elif state == "unavailable":
                    journal.path.mkdir(mode=0o700)
                try:
                    h = History(other.chain(), f.trees, ancestry=f.graph, parents=other.parents)
                    t.assertEqual(obligations(f.frame_workflow(h)), here)
                finally:
                    if state == "unavailable":
                        journal.path.rmdir()
        chain = read_chain(f.ledger, "demo")
        held = f.admission.qualification(chain)
        t.assertEqual(reissues(chain, f.trees, held, f.graph, f.admission.parents), [],
                      "the real path issues no reissued cutover task: that leg stays UNEXECUTED")
        cold = run.replay(items=(f.o.id,), refused=0)
        t.assertEqual(len(cold), chain.readable_through + 1)
        for p in sorted(set(run.prefixes.values()) | {chain.readable_through}):
            with t.subTest(gate_checkpoint=p):
                l9d.discard_caches()
                saved = run.history(chain).checkpoint(p)
                l9d.discard_caches()
                t.assertEqual(obligations(f.frame_workflow(run.history(chain, saved))), here)


def rp_73(t):
    """RP-73, #73 SD-111 negative (F-GEO: the ``MOVED`` index-2 ledger of ``test_phase_g_7bii_geometry::Geometry::
    test_t5_replacements_extent_and_domain_cannot_impersonate_root``, ``s2``'s kind D3 -> D2): the frame is
    ill-formed with ``SCHEMA_UNSUPPORTED`` and ``p`` is not moved; modes and membership unchanged across E1. The
    positive move stays BLOCKED (SD-111). Observed: E1's ``ADMISSION`` is ACCEPT with the result admitted (the
    ``SCHEMA_UNSUPPORTED`` is the frame's finding, which ``prepare``'s frame assertion reports); the table's "E1
    REJECT with ``SCHEMA_UNSUPPORTED``" was corrected at R-NB5 (F-RP73: ``ReplayFindings::
    test_rp_73_domain_change_submission_is_admitted_and_its_candidate_ends_without_a_frame``)."""

    from ._unit_cutover_fixture import NativeUnit, fixture as unit

    moved = NativeUnit.MOVED.replace('id = "s2"\nkind = "D3"', 'id = "s2"\nkind = "D2"')
    with built(t, unit(type("Case", (NativeUnit,), {"MOVED": moved}))) as run:
        f = run.f
        p0 = run.mark("E0")
        with t.assertRaisesRegex(AssertionError, "SCHEMA_UNSUPPORTED"):
            f.prepare()
        p1 = run.mark("E1")
        frame = f.frame()
        t.assertEqual(frame.no_frame, "ill-formed")
        t.assertIn("SCHEMA_UNSUPPORTED", {x.code for x in frame.structural.findings})
        t.assertNotIn("p", frame.structural.mode_moves[0])
        cold = run.replay(subjects=("s1", "s2"), refused=0)
        t.assertEqual(p1, p0 + 1, "E1 is one ADMISSION entry")
        t.assertEqual(cold[p1][:2], cold[p0][:2], "modes, tenure and membership unchanged across E1")


def rp_71_1_72_2(t):
    """RP-71.1/72.2, #71 element 1 / #72 element 2 on ``/3`` (the L -> L' form): the ``test_gate_lift_l9b::L8kTokens``
    fixture's own ``test_a_wrong_frame_is_enactment_frame`` (two refusals) and ``test_an_ended_carrier_is_enactment_frame``
    (one) run as builders, each on its own ledger; every refused attempt re-decided identical. The U -> L pair is
    ``rp_71_1_72_2_u``'s."""

    from . import test_gate_lift_l9b as l9b

    for name, refused in (("test_a_wrong_frame_is_enactment_frame", 2), ("test_an_ended_carrier_is_enactment_frame", 1)):
        with t.subTest(case=name), built(t, holder(l9b.L8kTokens)) as run:
            getattr(run.f, name)()
            run.mark("end")
            for a in run.lifecycles.attempts:
                if a.outcome[0] == "REFUSED":
                    t.assertRegex(a.outcome[1], r"^the lifecycle record cannot be admitted: \[['\"]ENACTMENT_FRAME:")
            run.replay(subjects=("s1", "s2"), refused=refused)


def rp_71_1_72_2_u(t):
    """RP-71.1/72.2's U -> L pair on ``/3``: L8k's own ``UNGOVERNED``-source unit move. Its transition is refused in an
    ``ADMITTED`` and in a foreign frame, admitted in the carrier's, and the carrier integrates; every step re-decided."""

    from . import test_gate_lift_l8k_unit_transition as l8k

    with built(t, holder(l8k.UngovernedSourceMove)) as run:
        f = run.f
        f.prepare_change("item", l8k.INITIAL, l8k.MOVED)
        f.review()
        run.mark("E1")

        def transition(frame):
            rec = record("MODE_TRANSITION", target=None, actor=f.human(), frame=frame,
                         fields={"unit": "p", "from": l8k.UNGOVERNED, "to": l8k.DESTINATION_MODE})
            rec = with_id({**rec, "recorded_at": f"2026-01-01T00:00:{f.last().position:02d}Z"})
            return f.admission.admit_lifecycle(rec, sshsig(f.private, f.admission.lifecycle_message(rec)), f.head())

        run.refused("admitted frame", "ENACTMENT_FRAME", lambda: transition("ADMITTED"))
        run.refused("foreign frame", "ENACTMENT_FRAME", lambda: transition({"transformation": "sha256:" + "f" * 64}))
        transition({"transformation": f.x})
        run.mark("E2")
        f.publish_change()
        run.mark("E3")
        t.assertEqual(f.state().view.structure.subj("p"), "s2")
        run.replay(subjects=("s1", "s2"), refused=2)


#: ``Q16-A10-CASE24.md``'s per-builder rows, transcribed: (i, generated test, slice module, class, method,
#: kwargs, builder label, A10 §7 case(s))
A10_CASE24 = (
    (0, 'test_00_slice4_1_no_occasion_issued',
     'test_gate_lift_l9d_pem_foreign', 'NoOccasionBuild', 'build_occasion',
     {}, '#1 no occasion, issued', '#1'),
    (1, 'test_01_slice4_1_migration_issued',
     'test_gate_lift_l9d_pem_foreign', 'MigrationBuild', 'build_occasion',
     {}, '#1 migration, issued', '#1'),
    (2, 'test_02_slice4_1_optimization_issued',
     'test_gate_lift_l9d_pem_foreign', 'OptimizationBuild', 'build_occasion',
     {}, '#1 optimization, issued', '#1'),
    (3, 'test_03_slice4_1_mature_tag_issued',
     'test_gate_lift_l9d_pem_foreign', 'MatureTagBuild', 'build_occasion',
     {}, '#1 mature tag, issued', '#1'),
    (4, 'test_04_slice4_1_no_occasion_missing',
     'test_gate_lift_l9d_pem_foreign', 'NoOccasionBuild', 'build_missing',
     {}, '#1 no occasion, missing', '#1'),
    (5, 'test_05_slice4_1_no_occasion_once',
     'test_gate_lift_l9d_pem_foreign', 'NoOccasionBuild', 'build_once',
     {}, '#1 no occasion, once', '#1'),
    (6, 'test_06_slice4_1_no_occasion_twice',
     'test_gate_lift_l9d_pem_foreign', 'NoOccasionBuild', 'build_twice',
     {}, '#1 no occasion, twice', '#1'),
    (7, 'test_07_slice4_1_migration_missing',
     'test_gate_lift_l9d_pem_foreign', 'MigrationBuild', 'build_missing',
     {}, '#1 migration, missing', '#1'),
    (8, 'test_08_slice4_1_migration_once',
     'test_gate_lift_l9d_pem_foreign', 'MigrationBuild', 'build_once',
     {}, '#1 migration, once', '#1'),
    (9, 'test_09_slice4_1_migration_twice',
     'test_gate_lift_l9d_pem_foreign', 'MigrationBuild', 'build_twice',
     {}, '#1 migration, twice', '#1'),
    (10, 'test_10_slice4_1_optimization_missing',
     'test_gate_lift_l9d_pem_foreign', 'OptimizationBuild', 'build_missing',
     {}, '#1 optimization, missing', '#1'),
    (11, 'test_11_slice4_1_optimization_once',
     'test_gate_lift_l9d_pem_foreign', 'OptimizationBuild', 'build_once',
     {}, '#1 optimization, once', '#1'),
    (12, 'test_12_slice4_1_optimization_twice',
     'test_gate_lift_l9d_pem_foreign', 'OptimizationBuild', 'build_twice',
     {}, '#1 optimization, twice', '#1'),
    (13, 'test_13_slice4_1_mature_tag_missing',
     'test_gate_lift_l9d_pem_foreign', 'MatureTagBuild', 'build_missing',
     {}, '#1 mature tag, missing', '#1'),
    (14, 'test_14_slice4_1_mature_tag_once',
     'test_gate_lift_l9d_pem_foreign', 'MatureTagBuild', 'build_once',
     {}, '#1 mature tag, once', '#1'),
    (15, 'test_15_slice4_1_mature_tag_twice',
     'test_gate_lift_l9d_pem_foreign', 'MatureTagBuild', 'build_twice',
     {}, '#1 mature tag, twice', '#1'),
    (16, 'test_16_slice4_2_all_false',
     'test_gate_lift_l9d_pem_foreign', 'MigrationBuild', 'build_all_false',
     {}, '#2 all false', '#2'),
    (17, 'test_17_slice4_1_recurrence',
     'test_gate_lift_l9d_pem_foreign', 'RecurrenceBuild', 'build_answers',
     {}, '#1 recurrence', '#1'),
    (18, 'test_18_slice4_2_without_has',
     'test_gate_lift_l9d_pem_foreign', 'BindBuild', 'build_without_has',
     {}, '#2 without HAS', '#2'),
    (19, 'test_19_slice4_2_with_has',
     'test_gate_lift_l9d_pem_foreign', 'BindBuild', 'build_with_has',
     {}, '#2 with HAS', '#2'),
    (20, 'test_20_slice4_t15_empty_project_state',
     'test_gate_lift_l9d_pem_foreign', 'BindBuild', 'build_empty_project_state',
     {}, 'T15 empty project state', 'register/repair'),
    (21, 'test_21_slice4_3_missing_disposition',
     'test_gate_lift_l9d_pem_foreign', 'CoverageBuild', 'build_missing_disposition',
     {}, '#3 missing disposition', '#3'),
    (22, 'test_22_slice4_3_all_dispositioned',
     'test_gate_lift_l9d_pem_foreign', 'CoverageBuild', 'build_all_dispositioned',
     {}, '#3 all dispositioned', '#3'),
    (23, 'test_23_slice4_3_recomputed',
     'test_gate_lift_l9d_pem_foreign', 'CoverageBuild', 'build_recomputed',
     {}, '#3 recomputed', '#3'),
    (24, 'test_24_slice4_4_revert_missing',
     'test_gate_lift_l9d_pem_foreign', 'RevertBuild', 'build_revert_missing',
     {}, '#4 revert, missing', '#4'),
    (25, 'test_25_slice4_4_revert_integrated',
     'test_gate_lift_l9d_pem_foreign', 'RevertBuild', 'build_revert_integrated',
     {}, '#4 revert, integrated', '#4'),
    (26, 'test_26_slice4_4_partial_integrated',
     'test_gate_lift_l9d_pem_foreign', 'RevertBuild', 'build_partial_integrated',
     {}, '#4 partial, integrated', '#4'),
    (27, 'test_27_slice4_9_readable',
     'test_gate_lift_l9d_pem_foreign', 'NineReadableBuild', 'build_nine',
     {}, '#9 readable', '#9'),
    (28, 'test_28_slice4_9_owed_slot_readable',
     'test_gate_lift_l9d_pem_foreign', 'RecurrenceBuild', 'build_unavailable_answer',
     {}, '#9 owed slot, readable', '#9'),
    (29, 'test_29_slice4_9_owed_slot_unreadable',
     'test_gate_lift_l9d_pem_foreign', 'RecurrenceBuild', 'build_unavailable_answer',
     {'published': False}, '#9 owed slot, unreadable', '#9'),
    (30, 'test_30_slice4_9_owed_slot_missing',
     'test_gate_lift_l9d_pem_foreign', 'RecurrenceBuild', 'build_no_answer',
     {}, '#9 owed slot missing', '#9'),
    (31, 'test_31_slice4_9_unreadable_integrated',
     'test_gate_lift_l9d_pem_foreign', 'NineUnreadableBuild', 'build_no_slot_integrated',
     {}, '#9 unreadable, integrated', '#9'),
    (32, 'test_32_slice4_17_accepted',
     'test_gate_lift_l9d_pem_foreign', 'SeventeenBuild', 'build_seventeen_accepted',
     {}, '#17 accepted', '#17'),
    (33, 'test_33_slice4_17_rejected',
     'test_gate_lift_l9d_pem_foreign', 'SeventeenBuild', 'build_seventeen_rejected',
     {}, '#17 rejected', '#17'),
    (34, 'test_34_slice4_21_plan_acceptance_accepted',
     'test_gate_lift_l9d_pem_foreign', 'PlanAcceptanceBuild', 'build_accepted',
     {}, '#21 plan acceptance, accepted', '#21'),
    (35, 'test_35_slice4_21_plan_acceptance_rejected',
     'test_gate_lift_l9d_pem_foreign', 'PlanAcceptanceBuild', 'build_rejected',
     {}, '#21 plan acceptance, rejected', '#21'),
    (36, 'test_36_slice4_21_plan_acceptance_control',
     'test_gate_lift_l9d_pem_foreign', 'PlanAcceptanceBuild', 'build_control',
     {}, '#21 plan acceptance, control', '#21'),
    (37, 'test_37_slice4_21_subject_accepted',
     'test_gate_lift_l9d_pem_foreign', 'SubjectBuild', 'build_accepted',
     {}, '#21 subject, accepted', '#21'),
    (38, 'test_38_slice4_21_subject_rejected',
     'test_gate_lift_l9d_pem_foreign', 'SubjectBuild', 'build_rejected',
     {}, '#21 subject, rejected', '#21'),
    (39, 'test_39_slice4_21_subject_control',
     'test_gate_lift_l9d_pem_foreign', 'SubjectBuild', 'build_control',
     {}, '#21 subject, control', '#21'),
    (40, 'test_40_slice4_a10_r1_unreadable_then_readable',
     'test_gate_lift_l9d_pem_foreign', 'TransitionBuild', 'build_unreadable_then_readable',
     {}, 'A10-R1 unreadable then readable', 'register/repair'),
    (41, 'test_41_slice4_a10_r1_readable_then_unreadable',
     'test_gate_lift_l9d_pem_foreign', 'TransitionBuild', 'build_readable_then_unreadable',
     {}, 'A10-R1 readable then unreadable', 'register/repair'),
    (42, 'test_42_slice4_a10_r1_route_2_accepted',
     'test_gate_lift_l9d_pem_foreign', 'RouteTwoBuild', 'build_accepted',
     {}, 'A10-R1 route 2, accepted', 'register/repair'),
    (43, 'test_43_slice4_a10_r1_route_2_rejected',
     'test_gate_lift_l9d_pem_foreign', 'RouteTwoBuild', 'build_rejected',
     {}, 'A10-R1 route 2, rejected', 'register/repair'),
    (44, 'test_44_slice4_a10_r1_route_2_recovered',
     'test_gate_lift_l9d_pem_foreign', 'RouteTwoBuild', 'build_recovered',
     {}, 'A10-R1 route 2, recovered', 'register/repair'),
    (45, 'test_45_slice4_a10_r1_route_2_cause_change',
     'test_gate_lift_l9d_pem_foreign', 'RouteTwoBuild', 'build_cause_change',
     {}, 'A10-R1 route 2, cause change', 'register/repair'),
    (46, 'test_46_slice4_a10_r3_and_c7',
     'test_gate_lift_l9d_pem_foreign', 'C7Build', 'build_c7',
     {}, 'A10-R3 and C7', 'register/repair'),
    (47, 'test_47_slice4_12_update_proposed',
     'test_gate_lift_l9d_pem_foreign', 'CloseoutBuild', 'build_closeout',
     {}, '#12 update proposed', '#12'),
    (48, 'test_48_slice4_12_not_material',
     'test_gate_lift_l9d_pem_foreign', 'NotMaterialBuild', 'build_closeout',
     {}, '#12 not material', '#12'),
    (49, 'test_49_slice4_12_migration_alone',
     'test_gate_lift_l9d_pem_foreign', 'MigrationAloneBuild', 'build_migration_alone',
     {}, '#12 migration alone', '#12'),
    (50, 'test_50_slice4_18_terms',
     'test_gate_lift_l9d_pem_foreign', 'AmendBuild', 'build_terms',
     {}, '#18 terms', '#18'),
    (51, 'test_51_slice4_18_bind',
     'test_gate_lift_l9d_pem_foreign', 'AmendBuild', 'build_bind',
     {}, '#18 bind', '#18'),
    (52, 'test_52_slice4_18_intent',
     'test_gate_lift_l9d_pem_foreign', 'AmendBuild', 'build_intent',
     {}, '#18 intent', '#18'),
    (53, 'test_53_slice4_13_lessons',
     'test_gate_lift_l9d_pem_foreign', 'LessonBuild', 'build_lessons',
     {}, '#13 lessons', '#13'),
    (54, 'test_54_slice4_13_request_set_f_readable',
     'test_gate_lift_l9d_pem_foreign', 'RequestSet', 'build_requests',
     {}, '#13 request set F, readable', '#13'),
    (55, 'test_55_slice4_13_request_set_f_unreadable',
     'test_gate_lift_l9d_pem_foreign', 'UnreadableRequestSet', 'build_requests',
     {}, '#13 request set F, unreadable', '#13'),
    (56, 'test_56_slice4_13_request_set_l_readable',
     'test_gate_lift_l9d_pem_foreign', 'LocalRequestSet', 'build_requests',
     {}, '#13 request set L, readable', '#13'),
    (57, 'test_57_slice4_13_request_set_l_unreadable',
     'test_gate_lift_l9d_pem_foreign', 'UnreadableLocalRequestSet', 'build_requests',
     {}, '#13 request set L, unreadable', '#13'),
    (58, 'test_58_slice5_6_owner_change',
     'test_gate_lift_l9d_pem_local', 'LocalBuild', 'build_owner_change',
     {}, '#6 owner change', '#6'),
    (59, 'test_59_slice5_7_19_unparseable_interval',
     'test_gate_lift_l9d_pem_local', 'LocalBuild', 'build_unparseable_interval',
     {}, '#7/#19 unparseable interval', '#7, #19'),
    (60, 'test_60_slice5_20_reverse_impact',
     'test_gate_lift_l9d_pem_local', 'LocalBuild', 'build_reverse_impact',
     {}, '#20 reverse impact', '#20'),
    (61, 'test_61_slice5_23_two_changes',
     'test_gate_lift_l9d_pem_local', 'LocalBuild', 'build_two_changes',
     {}, '#23 two changes', '#23'),
    (62, 'test_62_slice5_22_late_import',
     'test_gate_lift_l9d_pem_local', 'LocalBuild', 'build_late_import',
     {}, '#22 late import', '#22'),
    (63, 'test_63_slice5_8_main_s_root',
     'test_gate_lift_l9d_pem_local', 'LocalBuild', 'build_root',
     {'which': 'main'}, "#8 main's root", '#8'),
    (64, 'test_64_slice5_8_this_branch_s_root',
     'test_gate_lift_l9d_pem_local', 'LocalBuild', 'build_root',
     {'which': 'branch'}, "#8 this branch's root", '#8'),
    (65, 'test_65_slice5_8_both_roots_on_f',
     'test_gate_lift_l9d_pem_local', 'HarnessFBuild', 'build_roots_on_f',
     {}, '#8 both roots on F', '#8'),
    (66, 'test_66_slice5_10_cap',
     'test_gate_lift_l9d_pem_local', 'LocalBuild', 'build_cap',
     {}, '#10 cap', '#10'),
    (67, 'test_67_slice5_11_retired_in_overlay',
     'test_gate_lift_l9d_pem_local', 'LocalBuild', 'build_retired_overlay',
     {}, '#11 retired in overlay', '#11'),
    (68, 'test_68_slice5_15_candidate_only_owner_bytes',
     'test_gate_lift_l9d_pem_local', 'LocalBuild', 'build_candidate_only',
     {}, '#15 candidate-only owner bytes', '#15'),
    (69, 'test_69_slice5_15_unpublished',
     'test_gate_lift_l9d_pem_local', 'UnpublishedBuild', 'build_unpublished',
     {}, '#15 unpublished', '#15'),
    (70, 'test_70_slice5_t6_route_classes',
     'test_gate_lift_l9d_pem_local', 'RouteClassesBuild', 'build_route_classes',
     {}, 'T6 route classes', 'register/repair'),
    (71, 'test_71_slice6_5_16_integration_then_change',
     'test_gate_lift_l9d_memory_integration', 'IntegrationBuild', 'build_integration_then_change',
     {}, '#5/#16 integration then change', '#5, #16'),
    (72, 'test_72_slice6_16_stale_candidate_a10_r1',
     'test_gate_lift_l9d_memory_integration', 'IntegrationBuild', 'build_stale_candidate',
     {}, '#16 stale candidate, A10-R1', '#16'),
    (73, 'test_73_slice6_16_records_only',
     'test_gate_lift_l9d_memory_integration', 'IntegrationBuild', 'build_records_only',
     {}, '#16 records-only', '#16'),
    (74, 'test_74_slice6_16_records_only_control',
     'test_gate_lift_l9d_memory_integration', 'IntegrationBuild', 'build_records_only',
     {'before_admission': False}, '#16 records-only control', '#16'),
    (75, 'test_75_slice6_n3_non_qualifying_alone',
     'test_gate_lift_l9d_memory_integration', 'DriftBuild', 'build_non_qualifying_alone',
     {}, 'N3 non-qualifying alone', 'register/repair'),
    (76, 'test_76_slice6_n3_repaired_route',
     'test_gate_lift_l9d_memory_integration', 'DriftBuild', 'build_repaired_route',
     {}, 'N3 repaired route', 'register/repair'),
    (77, 'test_77_slice6_n3_principal_a_lost_review_beside_a_non_qualifying_one',
     'test_gate_lift_l9d_memory_integration', 'PrincipalBuild', 'build_principal_lost',
     {}, 'N3 principal: a lost review beside a non-qualifying one', 'register/repair'),
    (78, 'test_78_slice6_n3_principal_a_qualifying_current_review',
     'test_gate_lift_l9d_memory_integration', 'PrincipalBuild', 'build_principal_qualifying',
     {}, 'N3 principal: a qualifying current review', 'register/repair'),
    (79, 'test_79_slice6_n3_principal_a_non_qualifying_review_alone',
     'test_gate_lift_l9d_memory_integration', 'PrincipalBuild', 'build_principal_alone',
     {}, 'N3 principal: a non-qualifying review alone', 'register/repair'),
    (80, 'test_80_slice6_check_5_mixed_diagnostic',
     'test_gate_lift_l9d_memory_integration', 'IntegrationBuild', 'build_mixed',
     {}, 'check 5 mixed (diagnostic)', 'register/repair'),
    (81, 'test_81_slice6_n2_sibling_diagnostic',
     'test_gate_lift_l9d_memory_integration', 'DriftBuild', 'build_template_four',
     {}, 'N2 sibling (diagnostic)', 'register/repair'),
)
#: its by-case index (case 14 is a review discriminator, no builder)
A10_BY_CASE = {
    '#1': (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 17),
    '#2': (16, 18, 19),
    '#3': (21, 22, 23),
    '#4': (24, 25, 26),
    '#5': (71,),
    '#6': (58,),
    '#7': (59,),
    '#8': (63, 64, 65),
    '#9': (27, 28, 29, 30, 31),
    '#10': (66,),
    '#11': (67,),
    '#12': (47, 48, 49),
    '#13': (53, 54, 55, 56, 57),
    '#15': (68, 69),
    '#16': (71, 72, 73, 74),
    '#17': (32, 33),
    '#18': (50, 51, 52),
    '#19': (59,),
    '#20': (60,),
    '#21': (34, 35, 36, 37, 38, 39),
    '#22': (62,),
    '#23': (61,),
    'register/repair': (20, 40, 41, 42, 43, 44, 45, 46, 70, 75, 76, 77, 78, 79, 80, 81),
}


def a10_case24(t):
    """A10 §7 case 24 (``Q16-A10-CASE24.md``): L9d's harness is the bound detailed owner, not duplicated here. Its
    ``REPLAYED`` equals the table's 82 builders by exact generated name, slice module, class, method, kwargs and
    label, count and order, so a builder added or removed later fails this receipt rather than silently changing
    coverage; every mechanical case 1-13 and 15-23 has at least one builder and case 14 (a review discriminator) none.
    Limit (the table's): the case-to-builder index is by label; each builder's element completeness stays with L9d
    slices 4-6's checked qualification. The coverage checks bound with it run in ``test_gate_lift_l9d_replay``
    (``TheReplayCoversEveryBuilder``) and in each slice's ``TheBuildersCarryNoTest``."""

    t.assertEqual((len(A10_CASE24), len(l9d.REPLAYED)), (82, 82))
    t.assertEqual([r[0] for r in A10_CASE24], list(range(82)))
    t.assertEqual(sorted(n for n in dir(l9d.WholeLedgerReplay) if n.startswith("test_")),
                  sorted(r[1] for r in A10_CASE24), "the generated WholeLedgerReplay tests, exactly")
    for row, (slice_, label, cls, method, kwargs) in zip(A10_CASE24, l9d.REPLAYED):
        with t.subTest(builder=row[0]):
            t.assertEqual((cls.__module__.rsplit(".", 1)[-1], cls.__name__, method, kwargs, label), row[2:7])
            t.assertEqual(row[1], f"test_{row[0]:02d}_slice{slice_}_{l9d._slug(label)}")
            t.assertTrue(callable(getattr(l9d.WholeLedgerReplay, row[1])))
    index: dict[str, list[int]] = {}
    for row in A10_CASE24:
        for case in row[7].split(", "):
            index.setdefault(case, []).append(row[0])
    t.assertEqual({k: tuple(v) for k, v in index.items()}, A10_BY_CASE, "the by-case index")
    t.assertEqual([c for c in (f"#{n}" for n in (*range(1, 14), *range(15, 24))) if not index.get(c)], [],
                  "every mechanical case 1-13, 15-23 has a builder")
    t.assertNotIn("#14", index)


#: the 26 RP trajectories of table §D, in its order (each a builder below taking the test case)
TRAJECTORIES = {
    "RP-19": rp_19,
    "RP-63a": rp_63a,
    "RP-63b": rp_63b,
    "RP-61b": rp_61b,
    "RP-61a/c": rp_61a_c,
    "RP-f03": rp_f03,
    "RP-f22": rp_f22,
    "RP-362": rp_362,
    "RP-62": rp_62,
    "RP-63.1": rp_63_1,
    "RP-63.2": rp_63_2,
    "RP-63.3": rp_63_3,
    "RP-71.2-U": lambda t: rp_71_2(t, "U"),
    "RP-71.2-L": lambda t: rp_71_2(t, "L"),
    "RP-72": lambda t: rp_unit_exit(t, no_baseline=False),
    "RP-71.1/72.2": rp_71_1_72_2,
    "RP-71.1/72.2-U": rp_71_1_72_2_u,
    "RP-73": rp_73,
    "RP-76": rp_76,
    "RP-79a": lambda t: rp_unit_exit(t, no_baseline=True),
    "RP-79b": rp_79b,
    "RP-79c": rp_79c,
    "RP-79d": rp_79d,
    "RP-81.1-3": rp_81_conditions,
    "RP-81.q": rp_81_q,
    "RP-81.s": rp_81_s,
    "RP-81.d": rp_81_d,
}


class Replay(unittest.TestCase):
    """The Q16 receipt (Account §5.16; table §C-§D; ``Q16-A10-CASE24.md``): one ``subTest(trajectory=...)`` per row."""

    maxDiff = None

    def test_group7_and_a10_replay_receipts(self):
        self.assertEqual(len(TRAJECTORIES), 27, "table §D's 26 rows and its U -> L pair (L9g.4)")
        with self.subTest(trajectory="A10-24"):
            a10_case24(self)
        for name, trajectory in TRAJECTORIES.items():
            with self.subTest(trajectory=name):
                trajectory(self)



class ReplayFindings(unittest.TestCase):
    """Slice 3's finding cells and their R-NB5 dispositions (L9g round 2). Each disposed cell
    pins the observed value and the main row asserts the governed part; none is ``expectedFailure`` since L9g.4."""

    def test_rp_63b_latched_end_refuses_each_failed_check_non_merit(self):
        """F-RP63B, disposed at L9g.4 (hand-back revision 4, reading R-L9g4-1): the table's set, exactly
        ``{OBLIGATION_PREDICATE_UNMET}``, was a hypothesis and wrong; its claim, a non-merit refusal that
        integrates nothing, holds. The second carrier ended when the first carrier's cutover integrated (end 3a, no
        frame), and catalogue §8.4 gives "one per failed check". Three checks fail, the first
        two for one cause, the missing frame:

        - ``STRUCT_MODE_MIXED``: §7.4's well-formedness clause, X2's cutover source is not ``s1``'s admitted mode;
        - ``CONFORMANCE_FAILED``: §14.1 evaluates conformance "in the candidate's frame", so with no frame nothing
          about it holds (``conformance.py``, B4). It is not ``CONFORMANCE_INCOMPLETE``, which means X still waits on
          a run: an ended X waits on nothing, and §11 routes a new iteration;
        - ``OBLIGATION_PREDICATE_UNMET``: X2 is not the item's pending candidate (``engine.pending_codes``, I6/R98).

        The last alone makes the refusal non-merit (F35), so no merit judgment is recorded on X2 and the entry names
        no integration."""

        with fixture() as f:
            f.qualify()
            f.review()
            first = f.saved_carrier()
            f.prepare("concurrent", {"design.md": "# Design\n\nOther pending carrier.\n"})
            f.cutover()
            f.acceptance("s1", frame=f.frame())
            f.review()
            second = f.saved_carrier()
            f.restore_carrier(first)
            f.publish_change()
            f.restore_carrier(second)
            from ssds.admission.engine import pending_codes

            request = f.integrating_request()
            self.assertEqual(f.w().items.of(f.o.id).candidate_end[0], "3a no frame (ill-formed)")  # before this request
            self.assertEqual(pending_codes(f.x, request["claims"], Support(f.state())), {"OBLIGATION_PREDICATE_UNMET"},
                             "the pending check fails by itself, whatever the claim's trial gives")
            got = f.composed().admit(request)
            self.assertEqual((got.decision, set(got.reasons)), (
                "REJECT", {"CONFORMANCE_FAILED", "OBLIGATION_PREDICATE_UNMET", "STRUCT_MODE_MIXED"}))
            self.assertIsNone(f.last().entry["admission"]["integrates"])


    def test_rp_79b_no_record_exit_refusal_is_on_merits(self):
        """F-RP79B, disposed (repair after L9g round 2; coordinator's D4 decision under the checked 7b-iii detailing):
        the table's literal holds. The integration of a legal native unit exit with no record is REJECT with reasons
        ``(STRUCT_MODE_MIXED,)`` alone and ``on_merits`` True: the 7b-iii detailing's R7 row "Unit moves out of NATIVE
        without any record | Integration STRUCT_MODE_MIXED, existing structural classification | No move; do not
        recode as non-merit rollback wait", t14 ("merit, the carrier ends"), GL 7b-iii/B9-G11, and the L9g detailing's
        "no-record STRUCT_MODE_MIXED/merit versus ineligible-record ENACTMENT_MISSING/non-merit".

        Before the repair the decision also carried ``OBLIGATION_PREDICATE_UNMET``, derivative of the missing record:
        Admission suppressed the integration from the request trial (the structural refusal) and then still tested the
        claimed item's discharge predicate on that trial, which no integration could satisfy. The repair treats the
        no-record exit, like ``REF_TARGET``, as a terminal carrier refusal with no discharge predicate to test
        (``engine.integration_codes`` records it among the integration merits). Pinned: X ends (no longer pending),
        ``integration_due`` agrees (due before the refusal, ``pending`` unmet after), a late unit rollback record
        cannot name the ended carrier (``ENACTMENT_FRAME``), and the same X never integrates. The ineligible-record
        contrast (RP-79c, T15) stays ``ENACTMENT_MISSING`` alone, non-merit, X pending."""

        from ssds.admission.checks import on_merits
        from ssds.admission.request import EntryInvalid

        with unit_rollback_fixture() as f:
            f.exit_carrier()
            f.review()
            self.assertEqual(f.due().unmet, ())
            held = f.head()
            got = f.composed().admit(f.integrating_request())
            self.assertEqual((got.decision, got.reasons), ("REJECT", ("STRUCT_MODE_MIXED",)))
            self.assertTrue(on_merits(got.reasons), got)
            self.assertEqual(f.last().entry["admission"]["integrates"], f.x, "a merit REJECT names X (F35; R107)")
            self.assertIsNone(f.w().items.of(f.o.id).pending)
            self.assertEqual(f.due().unmet, ("pending",))
            with self.assertRaisesRegex(EntryInvalid, "ENACTMENT_FRAME: the unit rollback's carrier is no longer"):
                f.cutover(f.unit_rollback_record())
            again = f.composed().admit(f.integrating_request())
            self.assertEqual(again.decision, "REJECT")
            self.assertFalse(on_merits(again.reasons))
            self.assertEqual((f.head(), f.state().view.structure.subj("u")), (held, "s3"))


    def test_rp_73_domain_change_submission_is_admitted_and_its_candidate_ends_without_a_frame(self):
        """F-RP73, disposed at R-NB5 (round 2): the table's literal (E1, the result submission whose ``MOVED`` changes
        ``s2``'s kind D3 -> D2, "REJECT with ``SCHEMA_UNSUPPORTED``") was wrong; the observed value conforms. Submitting
        a candidate enacts no structure: catalogue §7.4, "Without a clean merge or well-formedness there is no frame,
        no record in it can be current, and §11 routes a new iteration", and the integration design I1 end 3a ("at
        some admitted head from ``x``'s admission on, ``D_n[X]`` does not exist ... ``Δ_Σ(X)`` is ill-formed") both
        presuppose the producing result admitted; the kind change is a finding of the ill-formed frame ("a kind or
        domain change needs the old owner's release (Q-F6 (ii))", SD-111, catalogue §8.3 step 4(a)), as the bound
        receipt ``test_phase_g_7bii_geometry::Geometry::test_t5_replacements_extent_and_domain_cannot_impersonate_root``
        asserts. The SD-111 claim holds: ``p`` is not moved, and the positive move stays BLOCKED (SD-111). Pinned
        observed: E1's ``ADMISSION`` ACCEPT with no reason and nothing refused; ``SCHEMA_UNSUPPORTED`` among the
        frame's findings, ``no_frame == "ill-formed"``; the item's candidate ended ``("3a no frame (ill-formed)", E1's
        position, None)`` with nothing pending."""

        from ._unit_cutover_fixture import NativeUnit, fixture as unit

        moved = NativeUnit.MOVED.replace('id = "s2"\nkind = "D3"', 'id = "s2"\nkind = "D2"')
        with unit(type("Case", (NativeUnit,), {"MOVED": moved})) as f:
            with self.assertRaisesRegex(AssertionError, "SCHEMA_UNSUPPORTED"):
                f.prepare()
            last = f.last()
            decided = last.entry["admission"]
            self.assertEqual((last.entry["entry_kind"], decided["decision"], decided["reasons"], decided["refused"]),
                             ("ADMISSION", "ACCEPT", [], []))
            frame = f.frame()
            self.assertEqual(frame.no_frame, "ill-formed")
            self.assertIn("SCHEMA_UNSUPPORTED", {x.code for x in frame.structural.findings})
            self.assertNotIn("p", frame.structural.mode_moves[0])
            item = f.w().items.of(f.o.id)
            self.assertEqual((item.candidate_end, item.pending), (("3a no frame (ill-formed)", last.position, None),
                                                                 None))


if __name__ == "__main__":
    unittest.main()
