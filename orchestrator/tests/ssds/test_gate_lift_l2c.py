"""Gate-lift step L2c: memory candidates on the four paths with the cap, the frame union and its marks, the brief's
PEM text, ``memory(x)`` and ``history(x)`` offered, ``policy:tag_match`` turned on (gate-lift plan §4.2 L2c; Manual
§16.11 (c) brief part and (d); S-10 items 6 and 7; SD-145).

Expected values come from the texts, cited per test, never from running the code under test:
- Manual §16.11 (c) ("the brief carries the PEM owner text, the reader state, and the candidates of (d) as
  ``HISTORICAL`` items with their match path and binding state"), (d) (the four paths; "Bound and owner-bound
  candidates are never truncated and never count against the cap"; "In a frame, the candidates are the union …
  each entry the overlay changes or retires marked so"; "Foreign entries are never owner-bound or typed candidates";
  "Completeness is declared only for owner-bound candidates and only over resolved routes; an empty candidate set is
  rendered 'no candidate'"), (g) ("While it is ``UNREADABLE``, no candidate is derived"), (i) ("never copies lesson
  text into a record or brief beyond entry identities, digests, enumerations and content references"); §16.2
  (``memory(x)``; ``history(x)`` "offered only when a memory occasion fires … or on explicit request"); §0.6 (10).
- S-10 item 6 and item 7's brief items, with the cases of ``models/cases_gl_pem.py`` named per test
  (``owner_bound_survive_the_cap``, ``cap_ranks_by_matched_terms_then_id``, ``tag_match_exact_after_normalization``,
  ``bound_entry_outside_the_cap``, ``whole_memory_binding_binds_every_entry``,
  ``whole_memory_binding_includes_foreign_and_retired``, ``foreign_entry_only_by_tag``, ``foreign_entry_never_typed``,
  ``evidence_only_with_owner_route_not_owner_bound``, ``normative_notice_is_owner_bound``,
  ``strongest_path_bound_first``, ``overlay_retired_entry_still_a_candidate``,
  ``overlay_cannot_drop_an_owner_bound_base_entry``, ``overlay_marks``, ``no_lesson_text_in_records_or_briefs``).
- A10 §7 discriminators #10, #11 and #13 (brief part); C1 (``[pem] triggers``); SD-145 (the closed ``NONE``
  vocabulary: the memory slots take ``PEM_UNAVAILABLE`` only).

Fixture chains go through ``_scenario.Scenario``, which bypasses Admission (DS-001).
"""

from __future__ import annotations

import json
import unittest
from types import SimpleNamespace
from unittest import mock

from ssds.derivation import Workflow, derive, frame_state, queries
from ssds.derivation.briefing import Briefing
from ssds.derivation.pem import (CHANGED_IN_OVERLAY, NEW_IN_OVERLAY, RETIRED_IN_OVERLAY, Bindings, CandidateSet,
                                 norm)
from ssds.derivation.support import Support
from ssds.interface.render import Renderer

from . import test_lint
from ._fixtures import chain_of, tree
from ._scenario import HUMAN, Scenario, agent, attested, content, judgment, submit
from ._scenario import fresh as fresh_binding
from .test_briefs import injected, renderer
from .test_gate_lift_l2a import (ACCEPTORS, PINNED, REPO, ROOT_PATH, SHADOW_3, TODAY, UNGOVERNED, Graph, based, family,
                                 memory, notice, publish)
from .test_gate_lift_l2b import MANIFEST, SLOTS, PemFlow
from .test_gate_lift_l2d import B as DESIGN_B
from .test_gate_lift_l2d import OWNED, accept, bound, owned, published, route_to, stale_coordinates

HISTORICAL_KEYS = {"id", "kind", "state", "path", "binding_state", "record_identity", "mark"}
SUMMARY = "Successor work must preserve the frozen profile's bytes"  # lesson text no output may carry (#13)


def tagged(fid: str, *tags: str, state: str = "CURRENT", kind: str = "SUCCESS_PATTERN", binding: str = "EVIDENCE_ONLY",
           extra: str = "") -> str:
    lines = "".join(f"  - {t}\n" for t in tags) or "  - untagged-x\n"
    return family(fid, kind, state=state, binding=binding, extra=f"summary: {SUMMARY}\n{extra}").replace(
        "  - frozen profile\n  - 3\n", lines)


def ids(c) -> tuple:
    return tuple(x.id for x in c)


def shape(c: CandidateSet) -> dict:
    """The model's ``candidates`` shape: path -> ids, and the omitted count."""

    return {"bound": list(ids(c.bound)), "owner_bound": list(ids(c.owner_bound)), "typed": list(ids(c.typed)),
            "tag": list(ids(c.tag)), "omitted": c.omitted}


def ledger(*blocks, repositories=(REPO,), policy: str = ACCEPTORS, analyzers: str = PINNED) -> Scenario:
    """``design`` accepted, the memory written after genesis (its routes may name genesis's head) and published."""

    sc = owned(repositories=repositories, policy=policy, analyzers=analyzers)
    published(sc, *(b(sc) if callable(b) else b for b in blocks))
    return sc


def cands(sc: Scenario, bind=(), terms=(), governing=("design",), cap=None, ancestry=None):
    d = sc.derive(ancestry=Graph(sc) if ancestry is None else ancestry)
    return Bindings.of(d).candidates(bind, terms, governing, cap)


def owner(fid: str, binding: str = "AUTHORITY_BOUND", kind: str = "PRESERVATION_CAPABILITY", **kw):
    return lambda sc: bound(fid, route_to(sc), binding=binding, kind=kind, **kw)


# ---------------------------------------------------------------------------------------------------------------
# S-10 item 6: the paths, placement and the cap (#10)


class TheCandidatePaths(unittest.TestCase):
    def test_owner_bound_survive_the_cap(self) -> None:
        """``owner_bound_survive_the_cap`` (#10; refutes ``cap_all``): three owner-bound entries and twelve tag matches
        under the default cap of 10: the owner-bound never truncated, never counted; two tag matches omitted."""

        sc = ledger(*(owner(f"PC-00{i}", tags="  - x\n") for i in (1, 2, 3)),
                    *(tagged(f"SP-{i:03d}", "x") for i in range(12)))
        self.assertEqual(shape(cands(sc, terms=["x"])),
                         {"bound": [], "owner_bound": ["PC-001", "PC-002", "PC-003"], "typed": [],
                          "tag": [f"SP-{i:03d}" for i in range(10)], "omitted": 2})
        self.assertEqual(cands(sc, terms=["x"]).cap, 10, "§0.6's default")

    def test_cap_ranks_by_matched_terms_then_id(self) -> None:
        """``cap_ranks_by_matched_terms_then_id`` (refutes ``temperature``): ``[pem] match_cap`` replaces the
        default; ranked by distinct matched terms, then id; temperature selects nothing."""

        sc = ledger(tagged("FF-001", "a", kind="FAILURE_FAMILY"),
                    tagged("FF-002", "b", kind="FAILURE_FAMILY", extra="temperature: HOT\n"),
                    tagged("FF-003", "a", "b", kind="FAILURE_FAMILY"), policy=ACCEPTORS + "match_cap = 2\n")
        c = cands(sc, terms=["a", "b"])
        self.assertEqual(shape(c), {"bound": [], "owner_bound": [], "typed": [], "tag": ["FF-003", "FF-001"],
                                    "omitted": 1})
        self.assertEqual(c.cap, 2)

    def test_tag_match_exact_after_normalization(self) -> None:
        """``tag_match_exact_after_normalization`` (refutes ``substring``): case and punctuation fold; a sub-word, a
        summary's words and a non-string applicability item do not match."""

        sc = ledger(tagged("PC-001", "frozen profile", kind="PRESERVATION_CAPABILITY"))
        self.assertEqual(ids(cands(sc, terms=["Frozen-Profile"]).tag), ("PC-001",))
        for term in ("profile", "frozen", "Successor", "frozen  profile s", "3"):
            with self.subTest(term):
                self.assertEqual(cands(sc, terms=[term]).all, ())
        self.assertEqual(norm("  Frozen__Profile! "), "frozen profile")

    def test_bound_entries(self) -> None:
        """``bound_entry_outside_the_cap``; ``whole_memory_binding_binds_every_entry`` (refutes ``narrowing``)."""

        sc = ledger(tagged("FF-001", "x", kind="FAILURE_FAMILY"), tagged("FF-002", "x", kind="FAILURE_FAMILY"),
                    policy=ACCEPTORS + "match_cap = 1\n")
        self.assertEqual(shape(cands(sc, bind=["FF-001"], terms=["x"])),
                         {"bound": ["FF-001"], "owner_bound": [], "typed": [], "tag": ["FF-002"], "omitted": 0})
        sc = ledger(*(tagged(f"FF-{i:03d}", "x", kind="FAILURE_FAMILY") for i in range(12)))
        self.assertEqual(shape(cands(sc, bind=["PEM"], terms=["x"])),
                         {"bound": [f"FF-{i:03d}" for i in range(12)], "owner_bound": [], "typed": [], "tag": [],
                          "omitted": 0})

    def test_whole_memory_binding_includes_foreign_and_retired(self) -> None:
        """``whole_memory_binding_includes_foreign_and_retired``: foreign entries shown external, retired shown with
        their state (state does not filter)."""

        sc = ledger(tagged("FF-009", "x", state="RETIRED", kind="FAILURE_FAMILY"), repositories=("other/repo",))
        c = cands(sc, bind=["PEM"])
        self.assertEqual(ids(c.bound), ("FF-009",))
        self.assertEqual((c.bound[0].external, c.bound[0].state), (True, "RETIRED"))

    def test_foreign_entries_only_by_tag(self) -> None:
        """``foreign_entry_only_by_tag`` / ``foreign_entry_never_typed``: never owner-bound or typed; a tag match shows
        them as external evidence."""

        for declared, root in ((("other/repo",), REPO), ((REPO,), "hjin98/other")):
            with self.subTest(root=root):  # the second: the route's source declared, the root foreign
                sc = owned(repositories=declared)
                published(sc, bound("PC-001", route_to(sc), tags="  - frozen profile\n"), repository=root)
                c = cands(sc, terms=["frozen profile"])
                self.assertEqual(shape(c), {"bound": [], "owner_bound": [], "typed": [], "tag": ["PC-001"],
                                            "omitted": 0})
                self.assertTrue(c.tag[0].external)
                self.assertEqual(c.tag[0].binding_state, "EXTERNAL")

    def test_which_kinds_are_owner_bound(self) -> None:
        """``evidence_only_with_owner_route_not_owner_bound`` and ``normative_notice_is_owner_bound``."""

        def blocks(sc):
            route = route_to(sc)
            return [bound("PC-001", route, binding="EVIDENCE_ONLY"),
                    bound("PC-002", route, binding="PROPOSED_FOR_PROMOTION"),
                    family("PC-003", "PRESERVATION_CAPABILITY", binding="PROPOSED_FOR_PROMOTION"),
                    notice("NT-001", "NORMATIVE", f"owner: {route}\n"), notice("NT-002")]

        sc = owned()
        published(sc, *blocks(sc))
        self.assertEqual(shape(cands(sc)), {"bound": [], "owner_bound": ["NT-001", "PC-002"], "typed": [], "tag": [],
                                            "omitted": 0})

    def test_owner_bound_needs_a_governing_unit_and_a_resolved_route(self) -> None:
        """§16.11 (d)(2): "whose owner route resolves (e) to a unit the brief carries as GOVERNING"; completeness is
        declared only over resolved routes (R15's cost)."""

        sc = owned()
        published(sc, bound("PC-001", route_to(sc)), bound("PC-002", route_to(sc, revision="f" * 40)),
                  bound("PC-003", route_to(sc, source="other/repo")))
        self.assertEqual(ids(cands(sc, governing=()).all), ())
        c = cands(sc)
        self.assertEqual(ids(c.owner_bound), ("PC-001",))
        self.assertEqual(c.uncovered, (("PC-002", "UNRESOLVED"), ("PC-003", "EXTERNAL")))
        self.assertEqual(ids(cands(sc, ancestry=lambda a, b: None).owner_bound), ("PC-001",),
                         "genesis's own head needs no graph")

    def test_strongest_path_only(self) -> None:
        """``strongest_path_bound_first``: an entry both bound and owner-bound is placed on the bound path; an
        owner-bound one that also matches a tag uses no cap slot."""

        sc = ledger(owner("PC-001", tags="  - x\n"), tagged("SP-001", "x"), policy=ACCEPTORS + "match_cap = 1\n")
        self.assertEqual(shape(cands(sc, bind=["PC-001"], terms=["x"])),
                         {"bound": ["PC-001"], "owner_bound": [], "typed": [], "tag": ["SP-001"], "omitted": 0})
        self.assertEqual(shape(cands(sc, terms=["x"])),
                         {"bound": [], "owner_bound": ["PC-001"], "typed": [], "tag": ["SP-001"], "omitted": 0})

    def test_typed_is_empty_under_schema_1(self) -> None:
        """S-10 item 6 / §O-5: typed bindings are none under schema 1."""

        sc = ledger(owner("PC-001"), tagged("SP-001", "x"))
        self.assertEqual(cands(sc, bind=["PEM"], terms=["x"]).typed, ())
        self.assertEqual(cands(sc, terms=["x"]).typed, ())

    def test_the_binding_state_is_shown(self) -> None:
        """§16.11 (d): "whatever their binding state"; the state shown, only CURRENT healthy (§16.11 (e))."""

        sc = ledger(owner("PC-001"))
        self.assertEqual(cands(sc).owner_bound[0].binding_state, "CURRENT")
        from .test_gate_lift_l2d import change

        change(sc, DESIGN_B)
        self.assertEqual(ids(cands(sc).owner_bound), ("PC-001",), "a stale binding is still a candidate")
        self.assertEqual(cands(sc).owner_bound[0].binding_state, "STALE")

    def test_no_candidate_while_unreadable(self) -> None:
        """§16.11 (g): "While it is UNREADABLE, no candidate is derived"."""

        sc = ledger(owner("PC-001"), tagged("SP-001", "x"))
        sc.absorb({ROOT_PATH: "not memory\n"})
        self.assertIsNone(cands(sc, bind=["PEM"], terms=["x"]))
        unpublished = owned()
        unpublished.absorb({ROOT_PATH: memory(tagged("SP-001", "x"))})
        self.assertIsNone(cands(unpublished, terms=["x"]), "NO_ACCEPTED_PUBLICATION")


# ---------------------------------------------------------------------------------------------------------------
# S-10 item 6: the union with the overlay and its marks (#11)


class TheOverlayUnion(unittest.TestCase):
    def overlaid(self, base_blocks, overlay_blocks):
        """A publication and an observed overlay over it (R16: based on the publication, retiring explicitly)."""

        sc = owned()
        published(sc, *(b(sc) if callable(b) else b for b in base_blocks))
        text = memory(*(b(sc) if callable(b) else b for b in overlay_blocks), overlay=based(sc))
        return sc, text

    def observed(self, base_blocks, overlay_blocks) -> Scenario:
        sc, text = self.overlaid(base_blocks, overlay_blocks)
        sc.absorb({ROOT_PATH: text})
        self.assertEqual(sc.derive(ancestry=Graph(sc)).s.pem.facts.state, "READABLE")
        return sc

    def test_overlay_retired_entry_still_a_candidate(self) -> None:
        """``overlay_retired_entry_still_a_candidate`` (#11; refutes ``overlay_only``)."""

        sc = self.observed([tagged("FF-001", "x", kind="FAILURE_FAMILY")],
                           [tagged("FF-001", "y", state="RETIRED", kind="FAILURE_FAMILY")])
        c = cands(sc, terms=["x"])
        self.assertEqual(ids(c.tag), ("FF-001",))
        self.assertEqual((c.tag[0].mark, c.tag[0].state), (RETIRED_IN_OVERLAY, "RETIRED"))

    def test_overlay_cannot_drop_an_owner_bound_base_entry(self) -> None:
        """``overlay_cannot_drop_an_owner_bound_base_entry`` (refutes ``overlay_version``): an overlay downgrading
        and retiring an AUTHORITY_BOUND entry leaves it owner-bound, marked."""

        sc = self.observed([owner("PC-001")],
                           [lambda sc: bound("PC-001", route_to(sc), binding="EVIDENCE_ONLY", state="RETIRED")])
        c = cands(sc)
        self.assertEqual(ids(c.owner_bound), ("PC-001",))
        self.assertEqual(c.owner_bound[0].mark, RETIRED_IN_OVERLAY)
        self.assertEqual(c.owner_bound[0].binding_state, "CURRENT", "the publication's binding")

    def test_overlay_marks(self) -> None:
        """``overlay_marks``: an overlay-new entry and a changed (not retired) entry are marked; ranking reads the union
        of the base and overlay tags."""

        sc = self.observed([tagged("FF-001", "x", kind="FAILURE_FAMILY"), tagged("FF-003", "x", kind="FAILURE_FAMILY")],
                           [tagged("FF-001", "x", "y", kind="FAILURE_FAMILY"), tagged("FF-002", "z", kind="FAILURE_FAMILY"),
                            tagged("FF-003", "x", kind="FAILURE_FAMILY")])
        c = cands(sc, terms=["x", "y", "z"])
        self.assertEqual([(x.id, x.mark, x.matched) for x in c.tag],
                         [("FF-001", CHANGED_IN_OVERLAY, 2), ("FF-002", NEW_IN_OVERLAY, 1), ("FF-003", None, 1)],
                         "an entry the overlay leaves unchanged carries no mark")

    def test_in_a_frame(self) -> None:
        """§16.11 (d): "In a frame, the candidates are the union …": a candidate's overlay retiring an entry."""

        sc, text = self.overlaid([tagged("FF-001", "x", kind="FAILURE_FAMILY"), owner("PC-001")],
                                 [tagged("FF-001", "y", state="RETIRED", kind="FAILURE_FAMILY"),
                                  lambda sc: bound("PC-001", route_to(sc), binding="EVIDENCE_ONLY", state="RETIRED"),
                                  lambda sc: bound("PC-002", route_to(sc)), tagged("SP-001", "x")])
        x, _, _ = submit(sc, {ROOT_PATH: text}, agent("maker"), "task-m")
        d = sc.derive(ancestry=Graph(sc))
        self.assertEqual([(c.id, c.mark) for c in Bindings.of(d).candidates((), ["x"], {"design"}).all],
                         [("PC-001", None), ("FF-001", None)], "the admitted state sees no overlay")
        framed = Support(frame_state(d.s.h, d.s.n, x, d.s))
        self.assertEqual(framed.s.pem.facts.state, "READABLE")
        c = Bindings.of(framed).candidates((), ["x"], {"design"})
        self.assertEqual([(x.id, x.path, x.mark) for x in c.all],
                         [("PC-001", "owner_bound", RETIRED_IN_OVERLAY), ("PC-002", "owner_bound", NEW_IN_OVERLAY),
                          ("FF-001", "tag", RETIRED_IN_OVERLAY), ("SP-001", "tag", NEW_IN_OVERLAY)])
        self.assertEqual(c.owner_bound[0].binding_state, "CURRENT", "the publication's binding, design untouched")
        self.assertEqual(c.owner_bound[1].binding_state, "REVIEW_REQUIRED",
                         "a binding only the candidate's overlay states is candidate content, never current (#15)")


# ---------------------------------------------------------------------------------------------------------------
# the brief (§16.11 (c)), its HISTORICAL items (#13 brief part) and the closed NONE vocabulary (SD-145)


class MemFlow(PemFlow):
    """``PemFlow``'s accepted DOCUMENT item, its contract carrying ``extra`` and declaring ``design`` governing, with
    ``design`` accepted and the memory written after genesis (its routes naming genesis's head) and published."""

    def __init__(self, *blocks, extra: str = 'change_intent = ["rework"]', governing: bool = True,
                 analyzers: str = PINNED, pem_policy: str = "", repositories=(REPO,), publish_: bool = True,
                 files: dict | None = None) -> None:
        probe = Scenario(MANIFEST, {**test_lint.FILES, "other/a.md": "a\n"})
        item_extra = f'governing = ["design@{probe.rev("design")}"]' if governing else ""
        block = test_lint.item_block(kind="DOCUMENT", write_scope='["records.md"]', affected='["records.md"]',
                                     o1_verifier='"REVIEW"', secondary="[]", dependencies="{}", extra_contract=extra,
                                     extra_item=item_extra)
        self.text = test_lint.plan_text(block)
        files = {**test_lint.FILES, "plans/work.md": self.text, "other/a.md": "a\n", **(files or {})}
        policy = f'schema = 1\n[pem]\nacceptors = ["{HUMAN}"]\n{pem_policy}' + test_lint.RUNNERS
        self.sc = Scenario(MANIFEST, files, modes=UNGOVERNED, policy=policy, analyzers=analyzers,
                           repositories=list(repositories))
        self.accept_plan()
        accept(self.sc)
        self.route = f"{REPO}@{self.sc.head}:design.md"
        self.sc.absorb({ROOT_PATH: memory(*(b(self) if callable(b) else b for b in blocks))})
        if publish_:
            publish(self.sc)
        self.counter = 0

    def w(self) -> Workflow:
        return Workflow(self.sc.derive(ancestry=Graph(self.sc)))


def authority(fid: str = "PC-001", **kw):
    return lambda f: bound(fid, f.route, **kw)


class TheBrief(unittest.TestCase):
    def brief(self, flow: MemFlow):
        w = flow.w()
        return renderer(w).brief(flow.item().obligation), w

    def memory_text(self, flow: MemFlow) -> str:
        brief, _ = self.brief(flow)
        return dict(brief.sections)["Project Engineering Memory (§16.11)"]

    def test_the_brief_carries_reader_state_identities_and_historical_items(self) -> None:
        """§16.11 (c); S-10 item 7's brief items: the reader state, the publication and overlay identities, each
        candidate as its HISTORICAL item with path and binding state."""

        flow = MemFlow(authority(), tagged("SP-001", "solver"),
                       extra='change_intent = ["rework"]\nmemory = { terms = ["Solver"] }')
        w = flow.w()
        facts = w.s.pem.facts
        text = self.memory_text(flow)
        self.assertIn("Reader state: READABLE", text)
        self.assertIn(f"Accepted publication: {facts.publication} (acceptance {facts.acceptance})", text)
        self.assertIn("Candidate overlay: none", text)
        mb = w.briefing.memory(flow.item().obligation)
        self.assertEqual([c.id for c in mb.candidates.all], ["PC-001", "SP-001"])
        for c in mb.candidates.all:
            self.assertEqual(set(c.item), HISTORICAL_KEYS)
            self.assertIn(json.dumps(c.item, sort_keys=True, ensure_ascii=False), text)
        self.assertIn('"binding_state": "CURRENT"', text)
        self.assertIn("binding CURRENT (healthy)", text)
        self.assertIn("binding no owner route", text)
        self.assertIn("Completeness is declared only for owner-bound candidates, over resolved routes", text)
        self.assertIn("Offered (HISTORICAL, §16.2): history(plan.work), memory(plan.work)", text)

    def test_no_candidate(self) -> None:
        """§16.11 (d): "an empty candidate set is rendered 'no candidate', never 'no applicable memory'"."""

        text = self.memory_text(MemFlow(tagged("SP-001", "solver"), governing=False))
        self.assertIn("Candidates: no candidate", text)
        self.assertNotIn("no applicable memory", text)

    def test_unreadable(self) -> None:
        """§16.11 (g): the reader state with its cause; no candidate derived; the slot may be NONE/PEM_UNAVAILABLE."""

        text = self.memory_text(MemFlow(authority(), publish_=False))
        self.assertIn("Reader state: UNREADABLE (NO_ACCEPTED_PUBLICATION)", text)
        self.assertIn("none derived while the reader is UNREADABLE", text)

    def test_truncation_is_shown(self) -> None:
        """§16.11 (d): "a truncation is shown with the omitted count, and the result says whether the agent widened"."""

        flow = MemFlow(*(tagged(f"SP-{i:03d}", "solver") for i in range(3)),
                       extra='change_intent = ["rework"]\nmemory = { terms = ["solver"] }', pem_policy="match_cap = 2\n")
        self.assertIn("Truncated: 1 more typed or tag matches beyond the cap of 2", self.memory_text(flow))

    def test_unresolved_routes_are_named_outside_completeness(self) -> None:
        flow = MemFlow(lambda f: bound("PC-001", f"{REPO}@{'f' * 40}:design.md"))
        self.assertIn("over resolved routes: not over PC-001 (UNRESOLVED)", self.memory_text(flow))
        flow = MemFlow(lambda f: bound("PC-001", f"{REPO}@{'f' * 40}:design.md", tags="  - solver\n"),
                       extra='change_intent = ["rework"]\nmemory = { terms = ["solver"] }')
        self.assertIn("binding UNRESOLVED (not healthy)", self.memory_text(flow), "only CURRENT is shown healthy")

    def test_the_closed_none_vocabulary(self) -> None:
        """SD-145: a general slot's NONE takes NONE_FOUND, NONE_MADE or NOT_APPLICABLE, with an optional ``because``;
        the memory slots take NONE only with PEM_UNAVAILABLE (and §16.11 (g): only while UNREADABLE). The words are
        checked against the schema's own closed sets, so the brief and Admission's vocabulary cannot drift apart."""

        from ssds.ledger.schema import GENERAL_NONE_REASONS, MEMORY_NONE_REASON

        flow = MemFlow(authority(), extra='change_intent = ["rework"]\nmemory = { bind = ["PEM"] }')
        brief, _ = self.brief(flow)
        slots = dict(brief.sections)["5. Obligations, criteria, required evidence and slots"]
        for slot in ("pem_activation", "historical_applicability", "closeout_learning"):
            line = next(line for line in slots.splitlines() if line.startswith(f"- {slot}:"))
            self.assertIn(f"NONE with reason {MEMORY_NONE_REASON}, optionally with because", line)
            self.assertIn("only while the reader is UNREADABLE", line)
            none_clause = line.split("NONE with reason", 1)[1]  # a disposition may itself be NOT_APPLICABLE
            self.assertFalse(any(reason in none_clause for reason in GENERAL_NONE_REASONS), line)
        for slot in ("unverified_assumptions", "deviations"):
            line = next(line for line in slots.splitlines() if line.startswith(f"- {slot}:"))
            self.assertIn("NONE with reason NONE_FOUND, NONE_MADE or NOT_APPLICABLE, optionally with because", line)
            self.assertNotIn(MEMORY_NONE_REASON, line)
            self.assertNotIn("NONE with a reason", line)
        self.assertEqual(GENERAL_NONE_REASONS, {"NONE_FOUND", "NONE_MADE", "NOT_APPLICABLE"})

    def test_no_lesson_text_reaches_a_brief_query_cache_or_obligation(self) -> None:
        """``no_lesson_text_in_records_or_briefs`` (#13, brief part; refutes ``with_summary``): identities, digests,
        enumerations and content references only, in the brief, ``memory(x)``, the derived obligations and the
        derivation checkpoint (the cache). The family's heading and its summary are lesson text."""

        flow = MemFlow(authority(), tagged("SP-001", "solver"),
                       extra='change_intent = ["rework"]\nmemory = { terms = ["solver"], bind = ["PEM"] }')
        from .test_gate_lift_l2d import change

        change(flow.sc, test_lint.FILES["design.md"] + "Changed.\n")  # a stale binding and its decision too
        brief, w = self.brief(flow)
        answer = queries.memory(w, flow.item().obligation.id)
        obligations = [(o.kind, o.target_json, o.params_json, o.detail) for o in w.obligations]
        checkpoint = w.s.h.checkpoint(w.s.n)
        self.assertTrue(stale_coordinates(w), "the control: a stale-binding decision is derived")
        for name, value in (("brief", brief.text), ("memory(x)", repr(answer)), ("obligations", repr(obligations)),
                            ("checkpoint", checkpoint.decode("utf-8", "replace"))):
            with self.subTest(name):
                self.assertNotIn(SUMMARY, value)
                self.assertNotIn("a lesson", value)

    def test_history_is_offered_only_on_an_occasion(self) -> None:
        """§16.2: ``history(x)`` "offered only when a memory occasion fires … or on explicit request"."""

        flow = MemFlow(authority(), extra="")
        brief, w = self.brief(flow)
        self.assertEqual(w.briefing.occasions(flow.item().obligation), {})
        self.assertNotIn("Project Engineering Memory (§16.11)", dict(brief.sections))
        self.assertNotIn("history(", brief.text)
        self.assertTrue(queries.history(w, "design"), "on explicit request")

    def test_a_review_of_the_items_work(self) -> None:
        """The review brief of the item's work carries the memory section, read in the candidate's frame, and the
        bindings the candidate would make stale (§16.5)."""

        flow = MemFlow(authority(), extra='change_intent = ["rework"]')
        flow.submit("# Records\nReworked.\n", slots={**SLOTS, "pem_activation": [], "closeout_learning": {}})
        w = flow.w()
        review = next(o for o in w.binding_index().values() if o.kind == "REVIEW" and "transformation" in o.target)
        sections = dict(renderer(w).brief(review).sections)
        self.assertIn("owner-bound", sections["Project Engineering Memory (§16.11)"])
        self.assertEqual(sections["Memory bindings the candidate would make stale"], "none")

    def test_a_reviews_governing_units_include_its_subjects_governing(self) -> None:
        """§16.5 / §16.11 (d)(2): the review brief carries as GOVERNING the governing units of every subject the work
        touches; here ``records`` CONCRETIZES ``design``, which the item does not declare, so PC-001 is owner-bound
        in the review brief and not in the task brief (B4, mutant M37)."""

        flow = MemFlow(authority(), governing=False, extra='change_intent = ["rework"]',
                       files={"records.md": "<!-- ssds:rel CONCRETIZES design -->\n# Records\n"})
        o = flow.item().obligation
        task = flow.w().briefing.memory(o).candidates
        self.assertEqual(task.owner_bound, (), "the task brief carries no GOVERNING unit here")
        flow.submit("<!-- ssds:rel CONCRETIZES design -->\n# Records\nReworked.\n",
                    slots={**SLOTS, "pem_activation": [], "closeout_learning": {}})
        w = flow.w()
        review = next(o for o in w.binding_index().values() if o.kind == "REVIEW" and "transformation" in o.target)
        self.assertIn("design", {u for u, _ in w.briefing.governing(review)})
        self.assertEqual([c.id for c in w.briefing.memory(review).candidates.owner_bound], ["PC-001"])

    def test_a_review_reads_the_candidates_overlay(self) -> None:
        """The review brief's candidates are read in the candidate's frame, where its overlay is observed: an entry
        it retires is still listed, marked (#11)."""

        from ssds.ledger.read import transformation_id, with_id

        from ._fixtures import record

        flow = MemFlow(authority(), extra='change_intent = ["rework"]')
        sc = flow.sc
        overlay = memory(bound("PC-001", flow.route, binding="EVIDENCE_ONLY", state="RETIRED"), overlay=based(sc))
        cand = sc.add_tree(tree({**sc.files, "records.md": "# Records\nX.\n", ROOT_PATH: overlay}, sc.manifest))
        x = transformation_id(sc.head, cand)
        item = flow.item()
        result = record("TASK_RESULT", target={"task": "t-o", "candidate": cand, "transformation": x, "base": sc.head},
                        outcome="COMPLETE", actor=agent("maker"), actor_class="AGENT", frame={"transformation": x},
                        fields={"slots": SLOTS})
        result["binding"] = dict(fresh_binding(agent("maker"), "t-o"), obligation=item.obligation.id,
                                 item={"unit": "plan.work.item", "rev": sc.rev("plan.work.item")})
        sc.admit(with_id(result))
        w = flow.w()
        review = next(o for o in w.binding_index().values() if o.kind == "REVIEW" and o.target.get("transformation") == x)
        text = dict(renderer(w).brief(review).sections)["Project Engineering Memory (§16.11)"]
        self.assertIn('"mark": "RETIRED_IN_OVERLAY"', text)
        self.assertIn(f"Candidate overlay: {Support(frame_state(w.s.h, w.s.n, x, w.s)).s.pem.facts.overlay}", text)


class AnOverlayOverAForeignPublication(unittest.TestCase):
    """B1: an overlay rooted at a declared repository may compose over a foreign publication (L2a's ``composes``
    checks the overlay's root only); its entries stay foreign, since candidate content never makes memory
    non-foreign (§16.11 (a) "every entry is foreign ... until an accepted publication records a declared
    identity"; (d) "Foreign entries are never owner-bound")."""

    def test_its_entries_stay_foreign(self) -> None:
        sc = owned()
        published(sc, bound("PC-001", route_to(sc), tags="  - x\n"), repository="hjin98/other")
        sc.absorb({ROOT_PATH: memory(bound("PC-001", route_to(sc), state="REVIEW_REQUIRED", tags="  - x\n"),
                                     bound("PC-002", route_to(sc), tags="  - x\n"), overlay=based(sc))})
        d = sc.derive(ancestry=Graph(sc))
        self.assertEqual((d.s.pem.facts.state, d.s.pem.facts.foreign, d.s.pem.facts.overlay is not None),
                         ("READABLE", True, True), "the overlay composes over the foreign publication")
        b = Bindings.of(d)
        c = b.candidates((), ["x"], {"design"})
        self.assertEqual(shape(c), {"bound": [], "owner_bound": [], "typed": [], "tag": ["PC-001", "PC-002"],
                                    "omitted": 0})
        self.assertEqual([(x.external, x.binding_state, x.mark) for x in c.tag],
                         [(True, "EXTERNAL", CHANGED_IN_OVERLAY), (True, "EXTERNAL", NEW_IN_OVERLAY)])
        self.assertEqual((b.owner_bound, c.uncovered), ((), ()))
        self.assertTrue(all(x.external for x in b.candidates(("PEM",), (), {"design"}).bound))


class RenderUnchangedWithoutPemFacts(unittest.TestCase):
    """Render text for existing inputs is unchanged where no PEM fact exists: with L2c's and L2d's derivations
    patched out, the briefs are the same; the comparison discriminates on a pinned ledger."""

    def briefs(self, w: Workflow, obligations) -> list:
        return [(b.duties, b.sections) for b in (renderer(w).brief(o) for o in obligations)]

    def assert_same(self, w: Workflow, obligations) -> None:
        now = self.briefs(w, obligations)
        with mock.patch.object(Briefing, "memory", lambda self, o: None), \
                mock.patch.object(Briefing, "would_stale", lambda self, o: None), \
                mock.patch.object(Briefing, "stale_binding", lambda self, o: None):
            before = self.briefs(Workflow(w.d), obligations)
        self.assertEqual(now, before)

    def test_unpinned_and_rootless(self) -> None:
        for flow in (MemFlow(authority(), analyzers=TODAY), MemFlow(authority(), analyzers=SHADOW_3),
                     PemFlow("MIGRATE", pem=False)):
            with self.subTest(type(flow).__name__):
                flow.submit("# Records\nDone.\n")
                w = flow.w()
                self.assertTrue(w.briefing.occasions(flow.item().obligation))
                self.assert_same(w, [o for o in w.obligations if o.kind != "GATE"])

    def test_the_comparison_discriminates(self) -> None:
        flow = MemFlow(authority())
        with self.assertRaises(AssertionError):
            self.assert_same(flow.w(), [flow.item().obligation])


# ---------------------------------------------------------------------------------------------------------------
# C1's policy:tag_match, now built (L2b's fail-closed plumbing turned on)


class TheTagMatchOccasion(unittest.TestCase):
    def occasions(self, flow: MemFlow) -> dict:
        return flow.item().occasions

    def test_fires_on_a_non_empty_tag_match(self) -> None:
        """C1 (SD-147): ``policy:tag_match`` "a non-empty tag-match candidate set", when ``[pem] triggers`` names it;
        state does not filter (a retired entry's tag matches)."""

        terms = 'memory = { terms = ["solver"] }'
        on = 'triggers = ["tag_match"]\n'
        self.assertEqual(self.occasions(MemFlow(tagged("SP-001", "solver"), extra=terms, pem_policy=on)),
                         {"policy:tag_match": "ASSESSMENT"})
        self.assertEqual(self.occasions(MemFlow(tagged("SP-001", "solver", state="RETIRED"), extra=terms,
                                                pem_policy=on)), {"policy:tag_match": "ASSESSMENT"})
        for name, flow in (("no trigger", MemFlow(tagged("SP-001", "solver"), extra=terms)),
                           ("no match", MemFlow(tagged("SP-001", "other"), extra=terms, pem_policy=on)),
                           ("no terms", MemFlow(tagged("SP-001", "solver"), extra="", pem_policy=on)),
                           ("unreadable", MemFlow(tagged("SP-001", "solver"), extra=terms, pem_policy=on,
                                                  publish_=False)),
                           ("unpinned", MemFlow(tagged("SP-001", "solver"), extra=terms, pem_policy=on,
                                                analyzers=TODAY))):
            with self.subTest(name):
                self.assertEqual(self.occasions(flow), {})

    def test_it_owes_the_activation_slot(self) -> None:
        flow = MemFlow(tagged("SP-001", "solver"), extra='memory = { terms = ["solver"] }',
                       pem_policy='triggers = ["tag_match"]\n')
        self.assertIn("pem_activation", flow.item().required_slots)
        self.assertIn("inject:pem", injected(renderer(flow.w()).brief(flow.item().obligation)))


# ---------------------------------------------------------------------------------------------------------------
# memory(x) (§16.2)


class TheMemoryQuery(unittest.TestCase):
    def test_for_an_obligation_its_briefs_candidates(self) -> None:
        flow = MemFlow(authority(), tagged("SP-001", "solver"), extra='change_intent = ["rework"]\n'
                                                                       'memory = { terms = ["solver"] }')
        w = flow.w()
        o = flow.item().obligation
        answer = queries.memory(w, o.id)
        brief_set = w.briefing.memory(o).candidates
        self.assertEqual(answer["candidates"], brief_set.to_json())
        self.assertEqual((answer["label"], answer["reader"]["state"]), ("HISTORICAL", "READABLE"))
        self.assertEqual(queries.memory(w, o.id, "nothing")["candidates"]["tag"], [], "given terms replace the contract's")

    def test_for_a_unit_its_owner_bindings(self) -> None:
        flow = MemFlow(authority())
        w = flow.w()
        answer = queries.memory(w, "design", "solver")
        self.assertEqual([(b["entry"], b["binding_state"], b["healthy"]) for b in answer["bindings"]],
                         [("PC-001", "CURRENT", True)])
        self.assertEqual([c["id"] for c in answer["candidates"]["owner_bound"]], ["PC-001"])
        self.assertEqual(queries.memory(w, "records")["bindings"], [])
        with self.assertRaises(queries.QueryError):
            queries.memory(w, "no-such-thing")

    def test_unpinned(self) -> None:
        flow = MemFlow(authority(), analyzers=TODAY)
        self.assertEqual(queries.memory(flow.w(), "design"), {"x": "design", "label": "HISTORICAL", "reader": None})

    def test_the_interface_offers_it(self) -> None:
        import inspect

        from ssds.interface import operations

        self.assertIn("memory", operations._QUERIES)
        inspect.signature(queries.memory).bind(None, "design", "a", "b")


# ---------------------------------------------------------------------------------------------------------------
# R15's second guarding test: the issued brief's candidates equal the interface's


class TheIssuedBriefAgrees(unittest.TestCase):
    """Plan §4.2 R15: "on a fixture with resolvable routes, ``brief_for``'s candidate set equals Admission's
    template-2 set and the interface's". Template 2's equality is L2e's (it does not exist yet); this is the
    interface half. The route names a later head, so it resolves only through the commit graph."""

    def candidate_lines(self, text: str) -> list[str]:
        section = text.split("## Project Engineering Memory (§16.11)", 1)[1].split("\n## ", 1)[0]
        return [line for line in section.splitlines() if line.startswith("- ")]

    def test_brief_for_equals_the_interface(self) -> None:
        from ssds.dispatcher.schedule import Task, brief_for

        flow = MemFlow(lambda f: "", extra='change_intent = ["rework"]', publish_=False)
        sc = flow.sc
        sc.absorb({"other/a.md": "later\n"})
        route = f"{REPO}@{sc.head}:design.md"
        sc.absorb({ROOT_PATH: memory(bound("PC-001", route))})
        publish(sc)
        chain, graph = chain_of("demo", sc.entries, sc.objects), Graph(sc)
        o = flow.item().obligation
        held = SimpleNamespace(head=len(sc.entries) - 1, head_digest="sha256:" + "e" * 64)
        task = Task("task-1", o.id, o.kind, o.holder, {})
        doctrine = lambda source, path: None  # noqa: E731
        issued = brief_for(chain, sc.trees.__getitem__, held, task, "HARNESS", doctrine, ancestry=graph).decode()
        w = Workflow(derive(chain, sc.trees.__getitem__, ancestry=graph))  # the interface's derivation (present())
        head = {"label": "QUALIFIED", "position": held.head, "digest": held.head_digest}
        interface = Renderer(w, head, doctrine).brief(o).text
        self.assertEqual(self.candidate_lines(issued), self.candidate_lines(interface))
        self.assertTrue(any("owner-bound" in line and "PC-001" in line for line in self.candidate_lines(issued)))
        unthreaded = brief_for(chain, sc.trees.__getitem__, held, task, "HARNESS", doctrine).decode()
        self.assertNotEqual(self.candidate_lines(unthreaded), self.candidate_lines(interface),
                            "the control: without the graph the route reads unresolved")


# ---------------------------------------------------------------------------------------------------------------
# the real-ledger argument, extended to L2c's and L2d's outputs (plan §4.2 "Real ledgers")


class TheRealLedgerArgumentForL2cAndL2d(unittest.TestCase):
    """``test_gate_lift_l2a.TheRealLedgerArgument`` extended: a fixture ledger with today's genesis analyzer digest,
    and with ``ssdp-shadow-3``'s recorded one, derives no candidate, route class, binding state, stale decision,
    tag-match occasion, ``impact`` binding, ``memory(x)`` fact or brief PEM text, even with a published memory whose
    AUTHORITY_BOUND entry routes to a governing unit that has since changed, a matching tag under ``triggers``, a
    whole-memory binding and a rework intent. The same ledger pinned is the control."""

    def flow(self, analyzers: str) -> MemFlow:
        from .test_gate_lift_l2d import change

        flow = MemFlow(authority(), tagged("SP-001", "solver"), analyzers=analyzers,
                       extra='change_intent = ["rework"]\nmemory = { bind = ["PEM"], terms = ["solver"] }',
                       pem_policy='triggers = ["tag_match"]\n')
        change(flow.sc, test_lint.FILES["design.md"] + "Changed.\n")
        return flow

    def outputs(self, analyzers: str) -> dict:
        flow = self.flow(analyzers)
        w = flow.w()
        o = flow.item().obligation
        b = Bindings.of(w.d)
        brief = renderer(w).brief(o)
        return {"facts": w.s.pem.facts, "candidates": b.candidates(("PEM",), ("solver",), {"design"}),
                "owner_bound": b.owner_bound, "states": b.states, "stale": stale_coordinates(w),
                "tag_match": "policy:tag_match" in flow.item().occasions,
                "impact": "memory_bindings" in queries.impact(w, tree({**flow.sc.files, "design.md": "x\n"},
                                                                      flow.sc.manifest)),
                "memory": queries.memory(w, "design")["reader"], "brief": brief.text,
                "brief_memory": w.briefing.memory(o)}

    def test_nothing_on_an_unpinned_ledger(self) -> None:
        for digest in (TODAY, SHADOW_3):
            with self.subTest(digest):
                out = self.outputs(digest)
                self.assertEqual({k: out[k] for k in out if k != "brief"},
                                 {"facts": None, "candidates": None, "owner_bound": (), "states": {}, "stale": [],
                                  "tag_match": False, "impact": False, "memory": None, "brief_memory": None})
                for marker in ("Project Engineering Memory", "Reader state", "PEM_UNAVAILABLE", "memory binding"):
                    self.assertNotIn(marker, out["brief"])
        pinned = self.outputs(PINNED)
        self.assertEqual((pinned["facts"].state, [c.id for c in pinned["candidates"].all], pinned["states"],
                          len(pinned["stale"]), pinned["tag_match"], pinned["impact"], pinned["memory"]["state"]),
                         ("READABLE", ["PC-001", "SP-001"], {"PC-001": "STALE"}, 1, True, True, "READABLE"),
                         "the control: the same ledger pinned derives each")
        self.assertIn("Project Engineering Memory (§16.11)", pinned["brief"])


if __name__ == "__main__":
    unittest.main()
