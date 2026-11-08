"""Gate-lift plan L7b: the derivation side of L7 (plan §4.9, revision 98; the integration design I5, I8, I9).

Each test cites its reading: R97 (the readback of ``X'`` from the entry), R100's derivation side ("``E`` becomes
``obs``": ``publication.accepts``, the guarded fold, its registration test, three-valued equivalence), R104 (fence
effects in ``Publication``), R107's trial on ``C_n``, R113 (the parent reader threaded) and R116's derivation side
(a corrupt entry halts from its position). The "Tests owed" lists of §4.9 (base, revisions 94-97) are each covered
here, or in the re-expressed tests named below (``test_phase_f_step6d.EntryShape``, ``test_phase_f_step4e``, and the
repaired L6 late fixtures in ``test_gate_lift_l6_coverage`` and ``test_gate_lift_l6b``).

Ledgers are hand-built, as L6's: integrations stay gated until L7e, and Admission's procedure is L7c's. Expected values
come from the texts cited, never from the code under test.
"""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from ssds.admission.engine import Admission
from ssds.derivation import Workflow, consequences, derive, trial
from ssds.derivation.frames import Frame, frame_of, integrating_position, transformation_of
from ssds.derivation.history import CheckpointInvalid, History
from ssds.derivation.icommit import icommit_spec
from ssds.derivation.publication import (OVERTAKEN, PENDING, PUBLISHED, UNKNOWN, Publication, Undecidable,
                                         accepts)
from ssds.derivation.reports import Reports
from ssds.derivation.state import State
from ssds.ledger.read import transformation_id

from ._fixtures import absorption_body, admission_body, chain_of, commit_id, lifecycle_body, record
from ._scenario import OWNER, Scenario, agent, submit
from .test_gate_lift_l6a import integrated
from .test_lint import FILES, MANIFEST
from .test_phase_f_step6d import Graph
from .test_reports import report


def chain(sc: Scenario):
    return chain_of("demo", sc.entries, sc.objects)


def history(sc: Scenario, ancestry=None, parents=None, trees=None, checkpoint=None) -> History:
    return History(chain(sc), trees or sc.trees.__getitem__, checkpoint, ancestry, parents)


def mode_transition() -> dict:
    """A schema-valid observing lifecycle record (its entry carries ``obs``)."""

    return record("MODE_TRANSITION", target=None, actor=OWNER,
                  fields={"subject": "numerics", "mode": {"mode": "LEGACY", "protocol": "7.2.1"}})


def halted_from(test: unittest.TestCase, sc: Scenario, k: int, ancestry=None, parents=None) -> None:
    """R116: S3 raises ``INTEGRITY_HALT`` from ``k`` and withholds every current assertion at or after it; a view
    before ``k`` does not see it (§5.7: "derivation of positions ``< k`` is unaffected"; R79's bound)."""

    at = consequences(chain(sc), sc.trees.__getitem__, ancestry=ancestry, parents=parents)
    test.assertIn(("INTEGRITY_HALT", (str(k),)), [(f.code, f.about) for f in at.findings if f.integrity])
    test.assertFalse(at.current_assertion)
    test.assertIn(f"INTEGRITY_HALT from position {k}: a corrupt entry", at.assertion_withheld)
    later = consequences(chain(sc), sc.trees.__getitem__, len(sc.entries) - 1, ancestry=ancestry, parents=parents)
    test.assertEqual(later.corrupt_from, k, "every view at or after k")
    before = consequences(chain(sc), sc.trees.__getitem__, k - 1, ancestry=ancestry, parents=parents)
    test.assertNotIn("INTEGRITY_HALT", [f.code for f in before.findings])
    test.assertFalse(any(r.startswith("INTEGRITY_HALT") for r in before.assertion_withheld))


# -- fixtures ------------------------------------------------------------------------------------------------------


class Equivalent:
    """``n`` integrates ``X`` unmoved (``B_n -> C_n``, a pending effect); ``P`` is an equivalent publication of it
    (§22.1: descends from ``B_n``, ``C_n``'s tree); ``Q`` descends from ``B_n`` with another tree."""

    def __init__(self) -> None:
        self.sc, self.n = integrated()
        admission = self.sc.entries[self.n]["admission"]
        self.base, self.candidate = admission["base_commit"], admission["admitted_commit"]
        self.p, self.q = commit_id("equivalent publication"), commit_id("not equivalent")
        self.sc.trees[self.p] = self.sc.trees[self.candidate]
        self.sc.trees[self.q] = self.sc.trees[self.base]
        self.graph = Graph({self.p: [self.base], self.q: [self.base], self.candidate: [self.base]})

    def successor(self, kind: str, obs: str) -> int:
        """An entry after ``n`` observing ``obs``: an ``ACCEPT``, a ``REJECT`` with salvaged records, or an observing
        lifecycle entry. Its position."""

        sc = self.sc
        if kind == "ACCEPT":
            body = admission_body(sc.position, obs, obs)
        elif kind == "REJECT":
            body = admission_body(sc.position, obs, obs, records=[report("FINDING", ["numerics"])], decision="REJECT")
        else:
            body = lifecycle_body(sc.position, mode_transition(), obs=obs)
        sc.entries.append(body)
        return sc.position - 1


class MergeBranch:
    """A submitted ``X`` whose head then moved, integrated by a hand-appended merge-branch entry with no declaring
    record (I5, I8): ``base_commit = H``, ``admitted_commit = C' = icommit(X, H)``, ``integrates = id(X')``."""

    def __init__(self, sc: Scenario | None = None, x: str | None = None, task: str = "t-x") -> None:
        self.sc = sc or Scenario(MANIFEST, dict(FILES))
        if x is None:
            x, _, _ = submit(self.sc, {"records.md": "# Records\nchanged\n"}, agent("maker"), task)
        self.x = x
        self.sc.absorb({"design.md": "# Design\nmoved by someone else\n"})  # the head moves; no conflict
        self.head = self.sc.head
        s = self.sc.derive().s
        self.t = transformation_of(s, x)
        self.spec = icommit_spec(self.t, self.head, self.sc.trees.__getitem__, s.h.manifest_path, "demo")
        assert self.spec is not None and self.spec.branch == "merge"
        self.sc.trees[self.spec.commit] = self.spec.tree
        self.y = transformation_id(self.head, self.spec.commit)
        self.calls = 0

    def parents(self, commit: str):
        """The product repository's parent reader (I5): ``C'``'s parents are ``[H, C]``; any other is unreadable."""

        self.calls += 1
        return (self.head, self.t.candidate) if commit == self.spec.commit else None

    def append(self, integrates: str | None = None, admitted: str | None = None) -> int:
        sc = self.sc
        admitted = admitted or self.spec.commit
        sc.entries.append(admission_body(sc.position, self.head, admitted,
                                         integrates=self.y if integrates is None else integrates))
        sc.files = {p: e.data.decode() for p, e in sc.trees[admitted].items() if p != ".ssds/manifest.toml"} \
            if admitted in sc.trees else sc.files
        sc.head = admitted
        return sc.position - 1


# -- R104: fence effects ---------------------------------------------------------------------------------------------


class FenceEffects(unittest.TestCase):
    """R104 (I9, D6): ``State.publication_effect`` beside L6's ``_admission_effect``; ``pub(k)`` from the first later
    ``obs``, ``PUBLISHED`` iff it equals or reaches ``F_k``, with no fence equivalence (probe p4)."""

    def setUp(self) -> None:
        self.sc, self.n = integrated()
        self.base = self.sc.entries[self.n]["admission"]["base_commit"]
        self.candidate = self.sc.entries[self.n]["admission"]["admitted_commit"]
        self.fence = self.sc.fence(self.n)
        self.k = self.sc.position - 1
        self.graph = Graph({self.fence: [self.base], self.candidate: [self.base]})

    def pub(self, ancestry=None) -> dict[int, str]:
        return Publication(history(self.sc, ancestry or self.graph)).classes

    def test_the_effect_of_an_admission_and_of_its_fence(self) -> None:
        s = self.sc.derive().s
        self.assertEqual(s.publication_effect(self.n), (self.base, self.candidate))
        self.assertEqual(s.publication_effect(self.k), (self.base, self.fence), "(B_n, F_k)")
        self.assertIsNone(s._admission_effect(self.k), "L6's admission-only query is unchanged (check D1)")

    def test_a_landed_fence_is_published(self) -> None:
        self.sc.refused()  # observes F_k, the expected head after the fence
        self.assertEqual(self.pub()[self.k], PUBLISHED)
        self.assertEqual(self.pub()[self.n], OVERTAKEN, "a fenced admission reads OVERTAKEN")

    def test_a_fence_reached_by_a_later_obs_is_published(self) -> None:
        above = commit_id("above the fence")
        self.sc.trees[above] = self.sc.trees[self.base]
        self.sc.observe(above)
        self.assertEqual(self.pub(Graph({above: [self.fence], self.fence: [self.base]}))[self.k], PUBLISHED)

    def test_a_paused_fence_is_pending(self) -> None:
        """§22.3's "fence publisher paused": no later obs, so ``k``'s effect stays PENDING."""

        self.assertEqual(self.pub()[self.k], PENDING)

    def test_an_overtaken_fence(self) -> None:
        foreign = commit_id("a foreign push")
        self.sc.trees[foreign] = self.sc.trees[self.base]
        self.sc.observe(foreign)
        self.assertEqual(self.pub()[self.k], OVERTAKEN)

    def test_no_fence_equivalence(self) -> None:
        """Probe p4: ``B_n`` has ``F_k``'s tree and the built ancestry is reflexive, so an equivalence would read
        ``PUBLISHED``; a fence counts only ``F_k`` itself."""

        self.sc.observe(self.base)
        self.assertEqual(self.pub()[self.k], OVERTAKEN)
        same = commit_id("B_n's tree, above B_n")
        self.sc.trees[same] = self.sc.trees[self.base]
        self.sc.entries[-1]["obs"] = same
        self.assertEqual(self.pub(Graph({same: [self.base], self.fence: [self.base]}))[self.k], OVERTAKEN)

    def test_two_fences_of_one_admission(self) -> None:
        """Revision 94: both are publishable, and both are attributed to ``n`` (L6's ``fenced_by``, check D1)."""

        second = self.sc.fence(self.n, fences=2)
        k2 = self.sc.position - 1
        s = self.sc.derive().s
        self.assertEqual(s.publication_effect(self.k), (self.base, self.fence))
        self.assertEqual(s.publication_effect(k2), (self.base, second), "a second fence fences n, not the first")
        self.assertEqual((s.fenced_by(self.k), s.fenced_by(k2)), (self.n, self.n))
        self.assertEqual(s.fences, {self.n: (self.k, k2)})
        classes = self.pub()
        self.assertEqual((classes[self.k], classes[k2]), (OVERTAKEN, PENDING), "pub is per k")
        fence = Reports(Workflow(self.sc.derive(ancestry=self.graph))).fence_attention(self.n)
        self.assertEqual(fence.target, {"fence": self.sc.derive().s.h.chain.entries[self.n].digest},
                         "one attention, n's")

    def test_a_late_landing_fence_raises_no_late_publication(self) -> None:
        """D6, check B4b: fence positions stay out of ``late`` and ``reaching``."""

        foreign = commit_id("a foreign push")
        self.sc.trees[foreign] = self.sc.trees[self.base]
        self.sc.observe(foreign)
        self.sc.observe(self.fence)  # F_k lands late
        graph = Graph({self.fence: [self.base], self.candidate: [self.base]})
        published = Publication(history(self.sc, graph))
        self.assertEqual(published.classes[self.k], OVERTAKEN)
        self.assertEqual((published.late, published.reaching), ((), {}))
        findings = consequences(chain(self.sc), self.sc.trees.__getitem__, ancestry=graph).findings
        self.assertNotIn("LATE_PUBLICATION", [f.code for f in findings])


# -- R100: "E becomes obs" -------------------------------------------------------------------------------------------


class Accepts(unittest.TestCase):
    """R100: ``publication.accepts`` for ``E``, an equivalent ``obs``, a fence effect and a records-only head."""

    def test_e_and_an_equivalent_obs(self) -> None:
        e = Equivalent()
        h = history(e.sc, e.graph)
        self.assertIs(accepts(h, e.candidate), True, "obs = E")
        self.assertIs(accepts(h, e.p), True, "an equivalent publication of the latest pending effect")
        self.assertIs(accepts(h, e.q), False, "descends from B_n, another tree: a definite no")
        self.assertIs(accepts(h, commit_id("elsewhere")), False, "not descending from B_n: a definite no")

    def test_a_fence_effect_has_no_equivalence(self) -> None:
        sc, n = integrated()
        base = sc.entries[n]["admission"]["base_commit"]
        fence = sc.fence(n)
        same = commit_id("B_n's tree")
        sc.trees[same] = sc.trees[base]
        h = history(sc, Graph({same: [base], fence: [base]}))
        self.assertIs(accepts(h, fence), True)
        self.assertIs(accepts(h, same), False, "no equivalence question for a fence effect (I9)")
        self.assertIs(accepts(history(sc), same), False, "a definite no without a reader too (B2)")

    def test_a_records_only_head(self) -> None:
        sc = Scenario(MANIFEST, dict(FILES))
        sc.admit()
        same = commit_id("the head's tree")
        sc.trees[same] = sc.trees[sc.head]
        h = history(sc, Graph({same: [sc.head]}))
        self.assertIs(accepts(h, sc.head), True)
        self.assertIs(accepts(h, same), False, "a records-only admission has no effect (I9)")


class GuardThreeValued(unittest.TestCase):
    """Revision 96 (third same-family re-check B1, N3; fourth B1, B2): the guard answers yes, no or cannot say; "cannot
    say" (a graph that cannot answer, an unreadable tree, no reader where the question exists) raises and never
    halts."""

    def test_yes_and_no(self) -> None:
        e = Equivalent()
        k = e.successor("REJECT", e.p)
        h = history(e.sc, e.graph)
        self.assertEqual(h.head(k), e.p, "yes: the head becomes obs")
        self.assertEqual(Publication(h).violations, ())
        e.sc.entries[k]["obs"] = e.q
        h = history(e.sc, e.graph)
        self.assertEqual(h.head(k), e.candidate, "no: the head is unchanged")
        self.assertEqual(Publication(h).violations, (k,))

    def test_a_graph_that_cannot_answer_raises(self) -> None:
        e = Equivalent()
        self.assertIsNone(accepts(history(e.sc, lambda a, b: None), e.p), "cannot say")
        e.successor("REJECT", e.p)
        with self.assertRaises(Undecidable):
            history(e.sc, lambda a, b: None)

    def test_an_unreadable_tree_raises(self) -> None:
        e = Equivalent()
        trees = dict(e.sc.trees)
        del trees[e.p]
        self.assertIsNone(accepts(history(e.sc, e.graph, trees=trees.__getitem__), e.p), "cannot say")
        e.successor("REJECT", e.p)
        with self.assertRaises(Undecidable):
            history(e.sc, e.graph, trees=trees.__getitem__)

    def test_no_reader_where_the_question_exists_raises(self) -> None:
        e = Equivalent()
        e.successor("ACCEPT", e.p)
        with self.assertRaises(Undecidable):
            history(e.sc)
        with self.assertRaises(Undecidable):
            Admission.expected_head(chain(e.sc).entries)  # the same fold (R100: one owner)

    def test_cannot_say_never_halts(self) -> None:
        """Nothing is concluded: no view exists to carry an ``INTEGRITY_HALT``."""

        e = Equivalent()
        e.successor("REJECT", e.p)
        with self.assertRaises(Undecidable):
            consequences(chain(e.sc), e.sc.trees.__getitem__, ancestry=lambda a, b: None)


class EquivalentSuccessors(unittest.TestCase):
    """Revision 94 (Codex D3, re-check M3): ``ACCEPT``, ``REJECT`` (with salvaged records) and observing-lifecycle
    successors of an equivalent publication: the next request's base, the derived head and checkpoint replay."""

    def test_each_successor(self) -> None:
        for kind in ("ACCEPT", "REJECT", "LIFECYCLE"):
            with self.subTest(kind=kind):
                e = Equivalent()
                k = e.successor(kind, e.p)
                h = history(e.sc, e.graph)
                self.assertEqual(h.head(k), e.p, "E becomes obs")
                self.assertEqual(Publication(h).violations, ())
                self.assertEqual(Admission.expected_head(chain(e.sc).entries, e.sc.trees.__getitem__, e.graph), e.p,
                                 "the next request's base")
                self.assertEqual(Publication(h).classes[e.n], PUBLISHED)
                resumed = history(e.sc, e.graph, checkpoint=h.checkpoint(e.n))
                self.assertEqual([resumed.head(m) for m in h.positions], [h.head(m) for m in h.positions])
                self.assertEqual(resumed.integrations, h.integrations)
                self.assertNotIn(k, h.integrations, "no successor here is an integration")
                self.assertEqual(consequences(chain(e.sc), e.sc.trees.__getitem__, ancestry=e.graph).corrupt_from,
                                 None)

    def test_a_records_only_admission_on_an_equivalent_publication_is_no_integration(self) -> None:
        """Survey probe p1: "``integrates`` is set, or ``admitted_commit ≠ base_commit``"."""

        e = Equivalent()
        k = e.successor("ACCEPT", e.p)
        h = history(e.sc, e.graph)
        self.assertNotIn(k, h.integrations)
        self.assertIn(e.n, h.integrations)

    def test_null_obs_recovery_unchanged(self) -> None:
        """A null-``obs`` recovery entry keeps its built behaviour: it moves nothing and reconciles nothing, so the
        effect stays pending and a later equivalent ``obs`` is still accepted."""

        e = Equivalent()
        e.sc.recovery()
        r = e.sc.position - 1
        h = history(e.sc, e.graph)
        self.assertEqual(h.head(r), e.candidate)
        self.assertEqual(Publication(h).classes[e.n], PENDING)
        k = e.successor("REJECT", e.p)
        h = history(e.sc, e.graph)
        self.assertEqual(h.head(k), e.p)
        self.assertEqual(Publication(h).classes[e.n], PUBLISHED)

    def test_the_checkpoint_resume(self) -> None:
        """R100's checkpoint limits (third same-family re-check N2): the version is bumped, so an older checkpoint is
        refused and rebuilt by replay; a resume with the same composition equals the fold from genesis, the
        read-back rebases recomputed (they are not in the body)."""

        m = MergeBranch()
        n = m.append()
        e_head = m.sc.head
        m.sc.admit()
        h = history(m.sc, parents=m.parents)
        payload = json.loads(h.checkpoint(n))
        self.assertEqual(payload["key"]["system"], "ssds-derivation/2")
        self.assertNotIn("rebases", json.dumps(payload["body"]))
        resumed = history(m.sc, parents=m.parents, checkpoint=h.checkpoint(n))
        self.assertEqual(resumed.rebases, h.rebases)
        self.assertEqual(resumed.head(n), e_head)
        self.assertEqual(resumed.corrupt, ())
        payload["key"]["system"] = "ssds-derivation/1"
        with self.assertRaises(CheckpointInvalid):
            history(m.sc, checkpoint=json.dumps(payload).encode())


class Classification(unittest.TestCase):
    """Revision 97 (fourth same-family re-check B1): classification reads "cannot say" as ``UNKNOWN``; an unreadable
    tree no longer reads "not equivalent" (``OVERTAKEN``, and a false ``LATE_PUBLICATION``)."""

    def test_an_unreadable_tree_is_unknown(self) -> None:
        e = Equivalent()
        unread = commit_id("unreadable, above B_n")
        e.sc.observe(unread)  # an absorption: exempt from the guard
        graph = Graph({unread: [e.base], e.candidate: [e.base]})
        self.assertEqual(Publication(history(e.sc, graph)).classes[e.n], UNKNOWN)

    def test_a_graph_that_cannot_say_is_unknown(self) -> None:
        e = Equivalent()
        e.sc.observe(e.p)
        self.assertEqual(Publication(history(e.sc, lambda a, b: None)).classes[e.n], UNKNOWN)


# -- R116: a corrupt entry fails closed ---------------------------------------------------------------------------------


class CorruptEntries(unittest.TestCase):
    """Revision 95 (Codex M3): a schema-valid ``REJECT`` and an observing lifecycle entry with a non-equivalent ``obs``
    halt from that position, with no current assertion, an unmoved head and replay."""

    def test_reject_and_lifecycle(self) -> None:
        for kind in ("REJECT", "LIFECYCLE"):
            with self.subTest(kind=kind):
                e = Equivalent()
                k = e.successor(kind, e.q)
                h = history(e.sc, e.graph)
                self.assertEqual(h.head(k), e.candidate, "an unmoved head")
                self.assertEqual(Publication(h).violations, (k,))
                halted_from(self, e.sc, k, e.graph)
                resumed = history(e.sc, e.graph, checkpoint=h.checkpoint(k - 1))
                self.assertEqual(Publication(resumed).violations, (k,), "replay")
                self.assertEqual(resumed.head(k), e.candidate)


class Readback(unittest.TestCase):
    """R97 (I5, I8): an accepted admission whose ``integrates`` names no submitted transformation and no declared
    rebase is read back to the submitted ``X`` whose ``icommit(X, base_commit)`` is the merge branch with ``C' =
    admitted_commit``; ``X'`` is registered with ``rebases = id(X)``, so ``State.integrated`` maps ``X``'s
    enactment."""

    def test_a_merge_branch_entry_with_no_declaring_record(self) -> None:
        for threaded in (True, False):
            with self.subTest(parents=threaded):
                m = MergeBranch()
                n = m.append()
                s = derive(chain(m.sc), m.sc.trees.__getitem__, parents=m.parents if threaded else None).s
                self.assertNotIn(m.y, s.h.declared_rebases)
                self.assertEqual(s.h.rebases[m.y], (m.x, m.head, m.spec.commit, (), n))
                self.assertEqual(s.h.rebased(m.y, n), m.x)
                self.assertEqual(s.integrated, {"t-x": n})
                self.assertEqual(s.h.corrupt, ())
                self.assertEqual(m.calls > 0, threaded, "the filter reads C''s parents only when composed")

    def test_the_filter_computes_only_the_parent_candidates(self) -> None:
        m = MergeBranch()
        other, _, _ = submit(m.sc, {"numerics.md": "# Numerics\nanother\n"}, agent("maker"), "t-other")
        n = m.append()
        computed = []
        import ssds.derivation.icommit as icommit

        real = icommit.icommit_spec

        def counting(x, *args, **kwargs):
            computed.append(x.id)
            return real(x, *args, **kwargs)

        with mock.patch.object(icommit, "icommit_spec", counting):
            h = history(m.sc, parents=m.parents)
            self.assertEqual(h.rebases[m.y][0], m.x)
        self.assertEqual(computed, [m.x], "only X, whose C is C''s parent beside B'")
        self.assertEqual(h.corrupt, ())
        self.assertNotIn(n, h.corrupt)

    def test_parents_reading_anything_else_match_nothing(self) -> None:
        m = MergeBranch()
        n = m.append()
        h = history(m.sc, parents=lambda c: (m.head,))
        self.assertNotIn(m.y, h.rebases)
        self.assertEqual(h.corrupt, (n,))

    def test_no_match_registers_nothing_and_is_corrupt(self) -> None:
        """A forged entry: no submission's spec yields ``integrates`` (R97, R116); revision 95: it halts."""

        m = MergeBranch()
        forged = transformation_id(m.head, commit_id("forged"))
        m.sc.trees[commit_id("forged")] = m.spec.tree
        n = m.append(integrates=forged, admitted=commit_id("forged"))
        s = derive(chain(m.sc), m.sc.trees.__getitem__, parents=m.parents).s
        self.assertNotIn(forged, s.h.rebases)
        self.assertEqual(s.integrated, {})
        self.assertEqual(s.h.corrupt, (n,))
        halted_from(self, m.sc, n, parents=m.parents)

    def test_a_forged_integrates_on_the_merge_commit_is_corrupt(self) -> None:
        m = MergeBranch()
        n = m.append(integrates=transformation_id(m.head, m.spec.commit, [{"absorption": "sha256:" + "0" * 64,
                                                                             "key": ["records", "kind"],
                                                                             "value": "D4"}]))
        self.assertEqual(history(m.sc).corrupt, (n,), "integrates is not id(B', C', A)")

    def test_a_mismatched_admitted_commit_is_corrupt(self) -> None:
        """Third same-family re-check N4: an entry naming a submitted ``X`` whose ``admitted_commit`` is not that
        spec's ``C_n``; and one naming a declared ``X'`` likewise."""

        m = MergeBranch()
        n = m.append(integrates=m.x)  # names X itself, at C' — that spec's C_n: not corrupt
        self.assertEqual(history(m.sc).corrupt, ())
        m = MergeBranch()
        wrong = commit_id("not the spec's C_n")
        m.sc.trees[wrong] = m.spec.tree
        n = m.append(integrates=m.x, admitted=wrong)
        self.assertEqual(history(m.sc).corrupt, (n,))
        halted_from(self, m.sc, n)

    def test_a_declared_rebase_whose_admitted_commit_is_not_its_spec(self) -> None:
        from ._scenario import judgment

        for admitted, corrupt in ((None, False), (commit_id("not the declared X''s spec"), True)):
            with self.subTest(corrupt=corrupt):
                m = MergeBranch()
                frame = {"transformation": m.y, "base": m.head, "candidate": m.spec.commit, "adopts": [],
                         "rebases": m.x}
                m.sc.admit(judgment("REVIEW", {"transformation": m.y}, "PASS", actor=agent("checker"),
                                    actor_class="AGENT", frame=frame))
                if admitted is not None:
                    m.sc.trees[admitted] = m.spec.tree
                n = m.append(admitted=admitted)
                h = history(m.sc)
                self.assertIn(m.y, h.declared_rebases)
                self.assertEqual(h.corrupt, (n,) if corrupt else ())

    def test_an_unreadable_tree_raises(self) -> None:
        """R97, R100's three-valued test (fourth same-family re-check N3): never "no match"."""

        m = MergeBranch()
        m.append()
        trees = dict(m.sc.trees)
        del trees[m.t.candidate]
        h = history(m.sc, trees=trees.__getitem__)
        with self.assertRaises(KeyError):
            h.corrupt
        with self.assertRaises(KeyError):
            h.rebases

    def test_a_principal_shaped_integration_submitted_and_integrated_in_one_entry(self) -> None:
        """Revision 95, moved from L7d (Codex M2; third same-family re-check N5): a candidate submitted and integrated
        in one hand-appended entry, at a moved head, is read back (the full principal path is L7f's)."""

        sc = Scenario(MANIFEST, dict(FILES))
        base = sc.head
        sc.absorb({"design.md": "# Design\nmoved\n"})
        head = sc.head
        from ._scenario import fresh, tree
        from ssds.ledger.read import with_id

        candidate = sc.add_tree(tree({**{p: e.data.decode() for p, e in sc.trees[base].items()
                                          if p != ".ssds/manifest.toml"}, "records.md": "# Records\nprincipal\n"},
                                     sc.manifest))
        x = transformation_id(base, candidate)
        principal = agent("principal")
        result = record("TASK_RESULT", target={"task": "coord-1", "candidate": candidate, "transformation": x,
                                               "base": base},
                        outcome="COMPLETE", actor=principal, actor_class="AGENT", frame={"transformation": x})
        result["binding"] = fresh(principal, "coord-1")
        result = with_id(result)
        s = sc.derive().s
        spec = icommit_spec(SimpleNamespace(id=x, base=base, candidate=candidate), head, sc.trees.__getitem__,
                            s.h.manifest_path, "demo")
        self.assertEqual(spec.branch, "merge")
        sc.trees[spec.commit] = spec.tree
        y = transformation_id(head, spec.commit)
        sc.entries.append(admission_body(sc.position, head, spec.commit, records=[result], integrates=y))
        n = sc.position - 1
        s = sc.derive().s
        self.assertEqual(s.h.rebases[y][0], x)
        self.assertEqual(s.integrated, {"coord-1": n})
        self.assertEqual(s.h.corrupt, ())


class XPrimeReaders(unittest.TestCase):
    """R97 (same-family re-check B2; third re-check B4): every reader of an integration's transformation maps ``X'``
    back to ``X`` through ``h.rebased``."""

    def test_integrating_position_and_its_readers(self) -> None:
        m = MergeBranch()
        n = m.append()
        m.sc.admit()
        s = derive(chain(m.sc), m.sc.trees.__getitem__).s
        self.assertEqual(integrating_position(s, m.x), n)
        frame = frame_of(s, m.t)
        self.assertEqual(frame.n, n - 1, "fixed at the head its integration merged onto")
        w = Workflow(derive(chain(m.sc), m.sc.trees.__getitem__))
        self.assertEqual(w.submitting_result(m.y), w.submitting_result(m.x))
        self.assertIsNotNone(w.submitting_result(m.y))

    def test_a_merge_branch_integrations_refused_review_route_and_fence_attention_name_the_items_plan(self) -> None:
        """Revision 95: ``Reports._plan_of_change`` (the refused-review route's plan) and the fence attention's plan."""

        from .test_routes import Flow

        f = Flow()
        x, _ = f.submit("# Records\nThe solver adapts.\n")
        m = MergeBranch(f.sc, x)
        n = m.append()
        f.sc.fence(n)
        w = Workflow(f.sc.derive())
        reports = Reports(w)
        digest = w.s.h.chain.entries[n].digest
        self.assertEqual(reports._plan_of_change(digest), "plan.work")
        self.assertEqual(reports.fence_attention(n).plan, "plan.work")


# -- R107: the trial on C_n --------------------------------------------------------------------------------------------


class TrialOnCn(unittest.TestCase):
    """R107 (I8; Phase F 6c): ``extension.trial`` uses ``C_n``, not ``TRIAL_TREE``, so the trial entry equals the
    committed entry (``integrates`` stays ``id(X)`` until L7d's ``Y``)."""

    def test_the_trial_entry_equals_the_committed_entry(self) -> None:
        m = MergeBranch()
        s = m.sc.derive().s
        frame = Frame(s.h, s.n, m.t, s.enactment(m.x))
        entry = admission_body(m.sc.position, m.head, m.head)
        tried = trial(chain(m.sc), m.sc.trees.__getitem__, entry, None, frame).s
        trial_admission = tried.h.chain.entries[-1].entry["admission"]
        self.assertEqual((trial_admission["base_commit"], trial_admission["admitted_commit"],
                          trial_admission["integrates"]), (m.head, m.spec.commit, m.x))
        m.sc.entries.append(admission_body(m.sc.position, m.head, m.spec.commit, deltas=frame.entry_deltas(),
                                           integrates=m.x))
        committed = m.sc.derive().s
        self.assertEqual(committed.h.chain.entries[-1].entry["admission"], trial_admission)
        self.assertEqual(tried.h.head(tried.n), committed.h.head(committed.n))
        self.assertEqual(tried.integrated, committed.integrated)
        self.assertEqual((tried.h.corrupt, committed.h.corrupt), ((), ()), "R97: each matches its spec")
        self.assertEqual({u: tried.view.rev(u) for u in tried.view.structure.units},
                         {u: committed.view.rev(u) for u in committed.view.structure.units})


# -- R113: the parent reader threaded ------------------------------------------------------------------------------------


class Spy:
    def __init__(self, real) -> None:
        self.real, self.calls = real, []

    def __call__(self, *args, **kwargs):
        out = self.real(*args, **kwargs)
        self.calls.append((kwargs.get("parents"), out))
        return out


class Abort(Exception):
    pass


class ParentReaderThreaded(unittest.TestCase):
    """R113 (R50; checks D5, N8): each of the Dispatcher's other derive paths (``realize``, ``requests``, ``consult``,
    ``would_issue``, the brief) and ``interface/operations.py`` threads the composed parent reader, so R97's filter
    applies wherever an entry is read back; each is tested threaded and with the reader absent (the fallback), on a
    historical prefix with a merge-branch entry and no declaring record."""

    def setUp(self) -> None:
        from .test_routes import Flow

        self.flow = Flow()
        x, _ = self.flow.submit("# Records\nThe solver adapts.\n")
        self.m = MergeBranch(self.flow.sc, x)
        self.n = self.m.append()
        self.flow.sc.admit()  # the merge-branch entry is in a historical prefix
        self.chain = chain(self.flow.sc)
        self.held = SimpleNamespace(current=True, provisional=None, head=self.n, state="QUALIFIED",
                                    head_digest=self.chain.entries[self.n].digest)
        self.trees = self.flow.sc.trees.__getitem__

    def check(self, spy: Spy, threaded: bool) -> None:
        self.assertTrue(spy.calls)
        for parents, out in spy.calls:
            h = out.h if hasattr(out, "h") else out.s.h
            self.assertEqual(parents, self.m.parents if threaded else None)
            self.assertEqual(h.parents, parents)
            self.assertEqual(h.rebases[self.m.y][0], self.m.x, "read back, threaded or by the fallback")
            self.assertEqual(h.corrupt, ())

    def each(self, run) -> None:
        for threaded in (True, False):
            with self.subTest(parents=threaded):
                self.m.calls = 0
                run(self.m.parents if threaded else None, threaded)
                if threaded:
                    self.assertGreater(self.m.calls, 0, "the filter read C''s parents")

    def test_would_issue_and_rerequest(self) -> None:
        import ssds.dispatcher.requests as requests
        import ssds.dispatcher.schedule as schedule

        def run(parents, threaded):
            spy = Spy(schedule.derive)
            with mock.patch.object(schedule, "derive", spy):
                schedule.would_issue(self.chain, self.trees, self.held, (), None, parents)
            self.check(spy, threaded)
            spy = Spy(schedule.derive)
            with mock.patch.object(schedule, "derive", spy):
                journal = SimpleNamespace(finished=lambda task_id: None)
                task = SimpleNamespace(task_id="t", obligation_id="none")
                requests.rerequest(journal, task, object(), self.chain, self.trees, self.held, None, parents)
            self.check(spy, threaded)

        self.each(run)

    def test_reissues(self) -> None:
        import ssds.dispatcher.requests as requests

        def run(parents, threaded):
            spy = Spy(requests.derive)
            with mock.patch.object(requests, "derive", spy):
                requests.reissues(self.chain, self.trees, self.held, None, parents)
            self.check(spy, threaded)

        self.each(run)

    def test_the_brief(self) -> None:
        import ssds.dispatcher.schedule as schedule

        prefix = chain_of("demo", self.flow.sc.entries[: self.n + 1], self.flow.sc.objects)
        obligation = Workflow(derive(prefix, self.trees)).obligations[0]
        task = SimpleNamespace(task_id="task-brief", obligation_id=obligation.id)

        def run(parents, threaded):
            spy = Spy(schedule.derive)
            with mock.patch.object(schedule, "derive", spy):
                schedule.brief_for(self.chain, self.trees, self.held, task, "HARNESS", lambda s, p: None, None,
                                   parents)
            self.check(spy, threaded)

        self.each(run)

    def test_consult(self) -> None:
        import ssds.dispatcher.consult as consult

        pin = SimpleNamespace(is_pin=True, to_json=lambda: {"git": "x", "commit": "0" * 40, "path": "a"})
        local = SimpleNamespace(s=SimpleNamespace(view=SimpleNamespace(structure=SimpleNamespace(
            units={"ext": SimpleNamespace(scope=[pin])}))))

        def run(parents, threaded):
            spy = Spy(consult.derive)

            def stop(*args, **kwargs):
                raise Abort

            with mock.patch.object(consult, "derive", spy), \
                    mock.patch.object(consult, "currentness", lambda *a, **k: self.held), \
                    mock.patch.object(consult, "host_keys", lambda chain: {}), \
                    mock.patch.object(consult, "consulted", stop):
                with self.assertRaises(Abort):
                    consult.consultation(local, "ext", "ed25519:issuer", expected=self.chain.entries[0].digest,
                                         read_chain=lambda: self.chain, read_reports=lambda c: ({}, {}),
                                         trees=self.trees, recorded_at="2026-11-08T00:00:00Z", governs={},
                                         ancestry=None, parents=parents)
            self.check(spy, threaded)

        self.each(run)

    def test_realize(self) -> None:
        import ssds.dispatcher.realize as realize
        from ssds.ledger.qualification import Home

        with tempfile.TemporaryDirectory() as tmp:
            def run(parents, threaded):
                executor = realize.Executor(Home(Path(tmp) / "home"), "demo", lambda: self.chain, self.trees, {},
                                            lambda request: None, governs={}, parents=parents)
                spy = Spy(realize.derive)
                with mock.patch.object(realize, "derive", spy):
                    executor._latest()
                self.check(spy, threaded)

            self.each(run)

    def test_interface_operations(self) -> None:
        from ssds import derivation
        from ssds.interface import operations

        access = SimpleNamespace(ledger_id="demo", chain=lambda: self.chain, witness_reports=lambda w: ({}, {}),
                                 high_water=lambda: None, raise_high_water=lambda mark: None, ancestry=lambda: None)

        qualified = SimpleNamespace(current=True, head=self.n, head_digest=self.held.head_digest, state="QUALIFIED",
                                    provisional=None, critical=())

        def run(parents, threaded):
            spy = Spy(derivation.consequences)
            with mock.patch.object(derivation, "consequences", spy), \
                    mock.patch.object(operations, "lineage_witnesses", lambda chain: []), \
                    mock.patch.object(operations, "currentness", lambda *args: qualified):
                session = operations.Session(access, self.trees, None, parents)
            self.assertEqual(session.presented.workflow.s.n, self.n, "the qualified prefix")
            self.check(spy, threaded)

        self.each(run)


# -- R116's fixtures ----------------------------------------------------------------------------------------------------


class RepairedL6Fixture(unittest.TestCase):
    """R116 (third same-family re-check B3): L6's hand-built late fixture overwrote an absorption's ``obs`` without
    moving the scenario's head, so the next admission carried a stale ``obs``: an entry-shape violation that now halts.
    Repaired at L7b in ``test_gate_lift_l6_coverage.Late.land`` and ``test_gate_lift_l6b``'s copy; their four tests
    (``LateAttentionOneAnswer``'s three and ``test_none_once_late_the_late_attention_is_the_decision``) keep their
    meaning and run green beside this module."""

    def test_the_repaired_fixture_has_no_corrupt_entry(self) -> None:
        from .test_gate_lift_l6_coverage import Late, human

        late = Late()
        late.sc.admit(human(late.attention(), "ACCEPT"))
        view = consequences(chain(late.sc), late.sc.trees.__getitem__, ancestry=late.ancestry)
        self.assertIsNone(view.corrupt_from)
        self.assertEqual(Publication(view.h).violations, ())

    def test_the_unrepaired_shape_halts(self) -> None:
        from .test_gate_lift_l6_coverage import Late, human

        late = Late(land=False)
        late.sc.absorb({})
        late.sc.entries[-1]["obs"] = late.candidate  # the defect: sc.head is left at the absorbed tree
        late.sc.admit(human(late.attention(), "ACCEPT"))
        k = late.sc.position - 1
        self.assertEqual(Publication(history(late.sc, late.ancestry)).violations, (k,))
        halted_from(self, late.sc, k, late.ancestry)

    def test_the_no_fence_fixture_states_and_dump(self) -> None:
        """R116's fixtures: on the six no-fence fixture states no entry is corrupt, and L6's dump is unchanged."""

        from . import test_gate_lift_l6e_assembled as l6e

        for name, w in l6e.no_fence_states():
            self.assertEqual(w.s.h.corrupt, (), name)
            self.assertEqual(Publication(w.s.h).violations, (), name)
        l6e.AdmittedIdentity("test_the_no_fence_admitted_obligation_dump_is_unchanged") \
            .test_the_no_fence_admitted_obligation_dump_is_unchanged()


if __name__ == "__main__":
    unittest.main()
