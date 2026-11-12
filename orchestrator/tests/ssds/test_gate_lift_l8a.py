"""Gate-lift plan §4.10, L8a: GR14's diff base after an integration whose ``C_n`` was never observed (reading R139,
revision 128), and S-2b's echo at the real Admission (A-G11).

R139: Manual §18.2 diffs a foreign change "against the last admitted observed tree". Let ``m`` be the last entry before
the absorption ``p`` carrying an ``obs``. When ``m`` is an accepted admission with ``C_m ≠ B_m`` whose effect ``p``
classifies ``OVERTAKEN``, the base tree is ``tree(view(m - 1))``, the tree of ``m``'s own observation; when ``p``
classifies it ``UNKNOWN`` the base keeps ``view(p - 1)`` (R87's and R100's rule); otherwise ``tree(view(p - 1))``, as
before. The base view is that tree under ``Σ_{p-1}``. ``ForeignChange`` carries its base and ``intake_proposals``
(with its rename evidence) reads it. Catalogue §22.2's quarantine of an overtaken admission's structural changes and
F43's conservative publication class are unchanged.

The derivation cases run on scenario ledgers (``_scenario.Scenario``) with a hand-built commit graph; the echo runs the
real ``Admission`` with a real ``Publisher`` over a scratch ledger and product repository below TMPDIR (``test_gate_
lift_l7d.Integrating``). Expected values come from the texts each test cites, never from the code under test.
"""

from __future__ import annotations

import hashlib
import unittest

from ssds.content import decl_to_json, read_tree
from ssds.derivation import Workflow
from ssds.derivation.publication import OVERTAKEN, PUBLISHED, UNKNOWN, publication_at
from ssds.derivation.queries import intake_object, intake_proposals

from ._fixtures import chain_of, record, tree
from ._scenario import Scenario, agent, integrate, submit
from .test_gate_lift_l7d import Integrating
from .test_lint import item_block
from .test_phase_g_step2b import DOC, FILES

PUSHED = {**FILES, "notes/f.txt": "f\n"}  # B_n's files and a foreign file


class Graph:
    """A hand-built commit graph: ``ancestry(a, b)`` is whether ``a`` is ``b`` or an ancestor of it."""

    def __init__(self) -> None:
        self.parent: dict[str, str] = {}

    def ancestry(self, a: str, b: str) -> bool:
        while b is not None:
            if a == b:
                return True
            b = self.parent.get(b)
        return False


class Ledger(unittest.TestCase):
    """A scenario over ``DOC``/``FILES`` with a graph; ``b`` is genesis's baseline ``B``."""

    manifest = DOC

    def setUp(self) -> None:
        self.sc = Scenario(self.manifest, FILES)
        self.g = Graph()
        self.b = self.sc.head

    def integrate(self, files: dict[str, str] | None = None, task: str = "task-1") -> tuple[int, str]:
        """An accepted admission ``n`` with an effect ``(B_n, C_n)``: (``n``, ``C_n``)."""

        base = self.sc.head
        self.sc.integrate(files or {"impl.md": "i-X\n"}, agent("maker"), task)
        self.g.parent[self.sc.head] = base
        return self.sc.position - 1, self.sc.head

    def push_on(self, parent: str, files: dict[str, str]) -> str:
        """A foreign commit on ``parent``, observed by one absorption."""

        x = self.sc.add_tree(tree(files, self.sc.manifest))
        self.g.parent[x] = parent
        self.sc.files = dict(files)
        self.sc.observe(x)
        return x

    def equivalent(self, c: str, name: bytes = b"equivalent") -> str:
        """Another commit with ``C_n``'s tree whose parent is ``B_n`` (§22.1's equivalent publication)."""

        e = hashlib.sha1(name).hexdigest()
        self.sc.trees[e] = self.sc.trees[c]
        self.g.parent[e] = self.b
        return e

    def state(self, ancestry=True):
        reader = self.g.ancestry if ancestry is True else ancestry
        return self.sc.derive(ancestry=reader).s

    def last_change(self, ancestry=True):
        s = self.state(ancestry)
        changes = [c for c in s.foreign_changes if c.position == s.n]
        return changes[0] if changes else None

    def digest(self, position: int) -> str:
        return chain_of("demo", self.sc.entries, self.sc.objects).entries[position].digest


class OvertakenBase(Ledger):
    """R139's ``OVERTAKEN`` branch and its siblings."""

    def test_1_a_push_on_b_n_overtakes_the_integration(self) -> None:
        """R139 (Manual §18.2): integrate, then a foreign push on ``B_n`` overtakes it; the change is diffed against
        ``B_n``'s tree, the last admitted observed tree, never the unobserved ``C_n``: ``('notes/f.txt',)`` alone
        (survey A's probe gave ``('impl.md', 'notes/f.txt')``)."""

        n, _ = self.integrate()
        self.push_on(self.b, PUSHED)
        s = self.state()
        self.assertEqual(publication_at(s.h, s.n).classes[n], OVERTAKEN)
        change = self.last_change()
        self.assertEqual((change.paths, change.removed), (("notes/f.txt",), ()))
        self.assertEqual(change.base.tree, self.sc.trees[self.b], "B_n's tree")

    def test_2_a_push_on_c_n_after_publication(self) -> None:
        """R139's otherwise branch: integrate and publish, then a foreign push on ``C_n``: the base is
        ``view(p - 1)``, ``C_n``'s tree, so the change is ``('notes/f.txt',)``."""

        n, c = self.integrate()
        self.push_on(c, {**FILES, "impl.md": "i-X\n", "notes/f.txt": "f\n"})
        s = self.state()
        self.assertEqual(publication_at(s.h, s.n).classes[n], PUBLISHED)
        change = self.last_change()
        self.assertEqual((change.paths, change.removed), (("notes/f.txt",), ()))
        self.assertEqual(change.base.tree, self.sc.trees[c])

    def test_3a_an_equivalent_publication_observed_then_a_push_on_it(self) -> None:
        """R139, §22.1: an equivalent publication of ``n`` observed itself (``PUBLISHED``), then a push on it: the base
        is ``C_n``'s tree."""

        n, c = self.integrate()
        e = self.equivalent(c)
        self.sc.observe(e)
        self.assertIsNone(self.last_change(), "observing C_n's tree moves no path")
        self.push_on(e, {**FILES, "impl.md": "i-X\n", "notes/f.txt": "f\n"})
        change = self.last_change()
        self.assertEqual(change.paths, ("notes/f.txt",))
        self.assertEqual(change.base.tree, self.sc.trees[c], "C_n's tree")

    def test_3b_an_equivalent_publication_buried_under_the_push(self) -> None:
        """R139's disclosed case (F43's conservative class, C24): an unobserved equivalent publication of ``n`` under
        the push reads ``OVERTAKEN``, so the base is ``B_n``'s tree and ``n``'s own content is reported foreign, more
        intake, never less."""

        n, c = self.integrate()
        e = self.equivalent(c)
        self.push_on(e, {**FILES, "impl.md": "i-X\n", "notes/f.txt": "f\n"})
        s = self.state()
        self.assertEqual(publication_at(s.h, s.n).classes[n], OVERTAKEN)
        change = self.last_change()
        self.assertEqual(change.paths, ("impl.md", "notes/f.txt"), "n's content included, as disclosed")
        self.assertEqual(change.base.tree, self.sc.trees[self.b])

    def test_4_two_integrations_the_second_overtaken(self) -> None:
        """R139: ``n1`` published (``n2``'s entry observes ``C_{n1}``) and ``n2`` overtaken by a push on ``C_{n1}``: the
        base is ``C_{n1}``'s tree, so ``n2``'s ``arch.md`` is not foreign."""

        n1, c1 = self.integrate()
        n2, _ = self.integrate({"arch.md": "a-Y\n"}, "task-2")
        self.push_on(c1, {**FILES, "impl.md": "i-X\n", "notes/f.txt": "f\n"})
        s = self.state()
        classes = publication_at(s.h, s.n).classes
        self.assertEqual((classes[n1], classes[n2]), (PUBLISHED, OVERTAKEN))
        change = self.last_change()
        self.assertEqual((change.paths, change.removed), (("notes/f.txt",), ()))
        self.assertEqual(change.base.tree, self.sc.trees[c1])

    def test_5_a_fence_then_an_overtaking_push(self) -> None:
        """R139's otherwise branch for a fence ``m`` (§22.3: ``F_k`` has ``B_n``'s tree): ``('notes/f.txt',)``, today's
        answer, pinned."""

        n, _ = self.integrate()
        f = self.sc.fence(n)
        self.g.parent[f] = self.b
        self.push_on(self.b, PUSHED)
        change = self.last_change()
        self.assertEqual((change.paths, change.removed), (("notes/f.txt",), ()))
        self.assertEqual(change.base.tree, self.sc.trees[self.b])

    def test_6_a_recovery_entry_between(self) -> None:
        """R139: null-``obs`` recovery entries move no head, so ``m`` is the overtaken integration before them:
        ``('notes/f.txt',)``."""

        self.integrate()
        self.sc.recovery()
        self.push_on(self.b, PUSHED)
        change = self.last_change()
        self.assertEqual((change.paths, change.removed), (("notes/f.txt",), ()))

    def test_7_no_graph_reader_keeps_todays_base(self) -> None:
        """R139's ``UNKNOWN`` branch (R87's and R100's rule; same-family re-check B1): with no graph reader, or one that
        cannot answer, an effectful admission followed by an ``obs`` that is not ``C_n`` classifies ``UNKNOWN`` and
        keeps today's ``view(p - 1)`` (disclosed: ``n``'s reverted path reads foreign); derivation does not raise."""

        n, c = self.integrate()
        self.push_on(self.b, PUSHED)
        for name, reader in (("no reader", None), ("cannot answer", lambda a, b: None)):
            with self.subTest(name):
                s = self.state(reader)
                self.assertEqual(publication_at(s.h, s.n).classes[n], UNKNOWN)
                (change,) = s.foreign_changes
                self.assertEqual(change.paths, ("impl.md", "notes/f.txt"))
                self.assertEqual(change.base.tree, self.sc.trees[c], "view(p - 1)")

    def test_7_a_records_only_admission_then_an_absorption(self) -> None:
        """R139: a records-only admission has no effect, so it is never classified for this purpose: with no reader
        its following absorption derives today's change."""

        self.sc.admit()
        self.sc.absorb({"notes/f.txt": "f\n"})
        (change,) = self.state(None).foreign_changes
        self.assertEqual((change.paths, change.removed), (("notes/f.txt",), ()))

    def test_11_genesis_then_an_absorption(self) -> None:
        """R139 (Codex re-check B1): no entry before ``p`` carries an ``obs`` (genesis is folded by its baseline), so
        the base is ``view(p - 1)``; with and without a recovery entry between, today's change, pinned."""

        for recovery in (False, True):
            with self.subTest(recovery=recovery):
                self.setUp()
                if recovery:
                    self.sc.recovery()
                self.sc.absorb({"notes/f.txt": "f\n"})
                for reader in (True, None):
                    (change,) = self.state(reader).foreign_changes
                    self.assertEqual((change.paths, change.removed), (("notes/f.txt",), ()))
                    self.assertEqual(change.base.tree, self.sc.trees[self.b])


class QuarantineUnchanged(Ledger):
    def test_8_an_overtaken_integrations_authored_keys_stay_quarantined(self) -> None:
        """Catalogue §22.2: an ``OVERTAKEN`` admission's structural changes, "already in Σ but absent from the absorbed
        tree", "appear as quarantine until the revalidated request publishes and realigns": each authored declaration
        key of the overtaken integration is quarantined, a delta whose absorption is ``p``. R139 changes only the
        diff's tree: the foreign change's paths are those of ``B_n``'s tree (``new.txt`` is not removed), read under
        ``Σ_{p-1}``, which holds the new unit."""

        manifest = DOC + ('\n[[unit]]\nid = "new.unit"\nkind = "D4"\nrole = "composite"\n'
                          'scope = [{ path = "new.txt" }]\n')
        x, c, _ = submit(self.sc, {"new.txt": "new\n"}, agent("maker"), "structural", manifest=manifest)
        self.g.parent[c] = self.b
        integrate(self.sc, x, c)
        n = self.sc.position - 1
        pushed = self.sc.add_tree(tree(PUSHED, DOC))
        self.g.parent[pushed] = self.b
        self.sc.manifest = DOC
        self.sc.observe(pushed)
        s = self.state()
        p = s.n
        self.assertEqual(publication_at(s.h, p).classes[n], OVERTAKEN)
        keys = [k for k in s.s0.quarantine if k[0] == "new.unit"]
        self.assertTrue(keys)
        for key in keys:
            with self.subTest(key=key):
                self.assertEqual(s.current_delta(key)[0], self.digest(p))
                self.assertTrue(s.delta_began(self.digest(p), key))
        (change,) = s.foreign_changes
        self.assertEqual((change.paths, change.removed), (("notes/f.txt",), ()))
        self.assertIn("new.unit", change.base.structure.units, "the base view reads Σ_{p-1}")
        self.assertEqual(change.base.tree, self.sc.trees[self.b])


class ProposalsShareTheBase(Ledger):
    """R139's one owner: ``intake_proposals`` and its rename evidence read the change's base, so the classifier's
    proposals and ``INTAKE``'s objects share it (Manual §18.2; Phase G GR3, GR22)."""

    manifest = '[governed]\nignore = ["build/"]\n' + DOC

    def test_9_rename_removed_and_ungoverned_paths_read_the_base(self) -> None:
        """``B_n``'s ``impl.md`` holds ``i1``; the overtaken ``C_n`` changes it to ``i-X``, adds a governed ``added.md``
        and an ungoverned ``build/out.o``; the foreign push on ``B_n`` moves ``B``'s ``i1`` bytes to ``notes/moved.md``
        and removes the ungoverned ``build/keep.o``. Against ``B_n``'s tree (R139): an exact rename from ``impl.md``
        owned by ``impl`` (GR22), ``impl.md`` removed, ``added.md`` not removed (``B_n`` never held it), and no
        ungoverned path either way (§18.2)."""

        self.sc = Scenario(self.manifest, {**FILES, "build/keep.o": "k\n"})
        self.b = self.sc.head
        n, _ = self.integrate({"impl.md": "i-X\n", "added.md": "a\n", "build/out.o": "o\n"})
        files = {k: v for k, v in FILES.items() if k != "impl.md"}
        self.push_on(self.b, {**files, "notes/moved.md": FILES["impl.md"]})
        s = self.state()
        self.assertEqual(publication_at(s.h, s.n).classes[n], OVERTAKEN)
        (change,) = s.foreign_changes
        self.assertEqual((change.paths, change.removed), (("notes/moved.md",), ("impl.md",)))
        self.assertEqual(s.uncovered(change), ("notes/moved.md",))
        w = Workflow(self.sc.derive(ancestry=self.g.ancestry))
        (proposal,) = intake_proposals(w, change)
        self.assertEqual((proposal["path"], proposal["kind"]), ("notes/moved.md", "D4"))
        self.assertIn("exact rename from impl.md, owned by impl", proposal["evidence"])
        obj = intake_object(w, {"change": change.absorption})
        self.assertEqual((obj["paths"], obj["removed"], obj["proposals"]),
                         (["notes/moved.md"], ["impl.md"], [proposal]), "INTAKE's object reads the same base")


# -- S-2b at the real Admission (A-G11) ------------------------------------------------------------------------------

#: an item whose write scope holds the manifest, so its candidate may author a declaration key (§12.3)
MANIFEST_SCOPED = item_block(kind="DOCUMENT", write_scope='["records.md", "ssds.manifest"]',
                             affected='["records.md", "ssds.manifest"]', o1_verifier='"REVIEW"', secondary="[]",
                             dependencies="{}")
IGNORE = '\n[governed]\nignore = ["build/"]\n'
KEY = ("governed", "ignore")


class EchoAtAdmission(Integrating):
    """S-2b's echo rule (R35, built at L3; ``test_gate_lift_l3b.EchoRule`` at the frame) at the real Admission on an
    integrating request: the item's candidate, on the base before a foreign absorption, sets the quarantined key ``k``
    (the manifest's ``[governed] ignore``) to the observed foreign value."""

    BLOCK = MANIFEST_SCOPED

    @property
    def FILES_X(self) -> dict[str, str]:  # noqa: N802 - Integrating's hook, read in its setUp
        return {"records.md": "# Records\nDocumented.\n",
                ".ssds/manifest.toml": (self.product / ".ssds/manifest.toml").read_text() + IGNORE}

    def echoed(self):
        """The review of ``X`` passes; then the foreign push sets ``k`` to the value ``X`` authors, absorbed."""

        self.review()
        manifest = read_tree(self.product, self.head())[".ssds/manifest.toml"].data.decode()
        self.move_head(".ssds/manifest.toml", manifest + IGNORE)
        s = self.derive().s
        self.assertIn(KEY, s.s0.quarantine)
        self.assertIsNotNone(s.current_delta(KEY))

    def absorb_delta(self):
        from ssds.admission.request import request_message
        from ssds.ledger.read import with_id

        from ._fixtures import sshsig

        absorption, value = self.derive().s.current_delta(KEY)
        element = {"absorption": absorption, "key": list(KEY),
                   "value": decl_to_json({KEY: value})["governed"]["ignore"]}
        disposition = with_id(record("INTAKE_DISPOSITION", target={"absorption": absorption, "key": list(KEY)},
                                     outcome="ABSORB", actor=self.human(), actor_class="HUMAN"))
        req = self.request([disposition], base_position=len(self.entries()) - 1, adopted_deltas=[element])
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        return self.admit(req)

    #: the item's route once ``X`` has ended: within budget the next iteration, else the principal's (§10.4)
    ROUTE = "re-dispatch"

    def snapshot(self) -> dict:
        """What the echo's request must not change: the result admitted, the iteration it counts, ``X`` ended (I1's
        end 3a, not pending), the item's route and nothing integrated."""

        s = self.derive().s
        item = self.w().items.of(self.o.id)
        return {"result": self.result["id"] in s.records, "iterations": item.iterations, "pending": item.pending,
                "end": item.candidate_end[0] if item.candidate_end else None, "route": item.route.route,
                "integrated": dict(self.state().integrated)}

    def test_10_the_echo_is_refused_the_item_iterates_and_an_absorb_adopts(self) -> None:
        """The S-2b row's echo case at Admission (A-G11), through the real Admission with no ``gated`` seam: ``X``'s
        own frame at the head carries ``STRUCT_REVALIDATE`` (the derivation owner: "authored to a quarantined value"),
        which ends ``X`` at I1's end 3a; the integrating request is refused and changes nothing: its result stays
        admitted, counted as the item's one iteration, and the item routes on (``ROUTE``). A later ``ABSORB`` of the
        delta adopts the value into ``Σ`` and resurrects nothing: ``X`` stays ended, the iteration count stays 1 and
        nothing integrates."""

        from ssds.derivation import transformation_of
        from ssds.derivation.frames import frame_of

        before = self.snapshot()
        self.assertEqual((before["result"], before["iterations"], before["route"]), (True, 1, "pending-candidate"))
        self.echoed()
        s = self.derive().s
        frame = frame_of(s, transformation_of(s, self.x))
        self.assertIn("STRUCT_REVALIDATE", {f.code for f in frame.structural.findings})
        ended = self.snapshot()
        self.assertEqual(ended, {"result": True, "iterations": 1, "pending": None, "end": "3a no frame (ill-formed)",
                                 "route": self.ROUTE, "integrated": {}})
        decision = self.composed().admit(self.integrating())
        self.assertEqual((decision.decision, decision.admitted), ("REJECT", ()), decision)
        self.assertIsNone(self.last().entry["admission"]["integrates"], "not on its merits: no X named (F35)")
        self.assertEqual(self.snapshot(), ended, "the refusal changes nothing")
        adopted = self.absorb_delta()
        self.assertEqual((adopted.decision, adopted.refused), ("ACCEPT", ()), adopted)
        s = self.derive().s
        self.assertNotIn(KEY, s.s0.quarantine, "adopted")
        self.assertEqual(s.h.sigma(s.n).get(KEY), ("build/",))
        self.assertEqual(self.snapshot(), ended, "the ABSORB does not resurrect X")

    def test_10_the_request_reasons_at_admission(self) -> None:
        """L8a's S-2b test as corrected at gate-lift plan revision 132: the row's echo is defined on the request's own
        facts, and ``X``'s own frame carries ``STRUCT_REVALIDATE`` (previous test). At the real Admission the request
        is judged on ``Y = X'`` rebased onto the reconciled head (R96), where the key is untouched and carries the
        quarantine (the row's "Rebased onto ``T_n``" clause), and ``X`` has already ended at I1's end 3a (its frame is
        ill-formed). So the request's reasons are ``CONFORMANCE_FAILED`` and ``OBLIGATION_PREDICATE_UNMET``; nothing
        integrates either way. Pinned, through the real Admission with no ``gated`` seam."""

        self.echoed()
        decision = self.composed().admit(self.integrating())
        self.assertEqual((decision.decision, decision.reasons),
                         ("REJECT", ("CONFORMANCE_FAILED", "OBLIGATION_PREDICATE_UNMET")))


class EchoAtAdmissionBudgetOne(EchoAtAdmission):
    """The same echo with a budget of one (§10.4): the ended ``X`` was the item's one iteration, so the item routes
    ``COORDINATE:budget-spent`` to its principal, before and after the refused request and the ``ABSORB``."""

    BLOCK = item_block(kind="DOCUMENT", write_scope='["records.md", "ssds.manifest"]',
                       affected='["records.md", "ssds.manifest"]', o1_verifier='"REVIEW"', secondary="[]",
                       dependencies="{}", budget=1)
    ROUTE = "COORDINATE:budget-spent"


if __name__ == "__main__":
    unittest.main()
