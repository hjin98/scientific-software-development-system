"""Gate-lift step L2d: owner-route classes and resolution, reference positions, reach, the binding states and
``pem.stale_binding`` (gate-lift plan §4.2 L2d, reading R15; Manual §16.11 (e) as amended by A11 §4.13, SD-135).

Expected values come from the texts, cited per test, never from running the code under test:
- Manual §16.11 (a) (foreign; "a route names this project when its source is a declared identity") and (e) (resolved,
  unresolved, external; the reference position; stale, current, review required in A11 §4.13's order; "in a frame
  ... candidate content never makes an authority binding current, and never makes a stale one less than stale"; the
  decisions "one for each accepted owner change after the reference position, keyed on the entry, the owner unit and
  the admitted position of that change"; "lists it in its review brief (§16.5) and in ``impact(diff)``"); §32.2.
- S-10 item 3 (route resolution), item 4 (the historical-view query) and item 9's ``pem.stale_binding`` row, with the
  cases of ``qualification/ssds80/models/cases_gl_pem.py`` named per test (``route_classes``,
  ``route_from_another_declared_spelling_names_this_project``, ``route_of_a_foreign_root_is_external_even_from_a_
  declared_source``, ``root_repository_compared_exactly``, ``declared_list_read_whole_and_exactly``,
  ``undeclared_root_is_foreign``, ``pre_genesis_interval_endpoint_only``, ``owner_change_stale_equivalence_current``,
  ``restored_owner_change_still_counts``, ``owner_not_valid_now_review_required``, ``loss_boundary_review_required``,
  ``stale_outranks_a_frame``, ``candidate_content_never_current``, ``late_import_keeps_reference_position``,
  ``reimport_keeps_record_change_moves``, ``reference_is_the_current_records_run``,
  ``reference_walks_back_over_the_run``, ``change_at_the_reference_position_counts``,
  ``provisional_validity_is_no_accepted_change``, ``one_decision_per_owner_change``,
  ``repeated_content_is_one_change``, ``no_standing_plan_decision_to_human``), rebuilt at the real owner.
- A10 §7 discriminators #6, #7, #8 (routes), #15 (candidate-only owner bytes are review required), #19, #20, #22,
  #23, and register row A10-R2 (one decision per owner change, also while already stale).

Fixture chains go through ``_scenario.Scenario``, which bypasses Admission (DS-001), with an explicit commit graph
(``test_gate_lift_l2a.Graph``) passed as ``ancestry`` (R15).
"""

from __future__ import annotations

import unittest

from ssds.derivation import T, Workflow, frame_state, queries
from ssds.derivation.pem import (CURRENT, EXTERNAL, RESOLVED, REVIEW_REQUIRED, STALE, UNRESOLVED, Bindings,
                                 resolve_route)
from ssds.derivation.support import Support

from ._fixtures import record, tree
from ._scenario import HUMAN, HUMAN_B, OWNER, Scenario, agent, attested, challenge, content, judgment, submit
from .test_gate_lift_l2a import (ACCEPTORS, MANIFEST, PINNED, REPO, ROOT_PATH, SHADOW_3, TODAY, UNGOVERNED, URL, Graph,
                                 family, memory, notice, publish)

#: The PEM unit and a D3 owner subject ``design`` whose part ``design.solver`` is its ``## Solver`` section.
OWNED = MANIFEST + '''
    [[unit]]
    id = "design"
    kind = "D3"
    role = "composite"
    scope = [{ path = "design.md" }]
    [[unit]]
    id = "design.solver"
    part_of = "design"
    subject = false
    scope = [{ file = "design.md", heading = ["Solver"] }]
'''
DESIGN = "# Design\n\nIntro.\n\n## Solver\n\n{}\n"
A, B, C = (DESIGN.format(x) for x in ("Adaptive.", "Fixed.", "Hybrid."))


def accept(sc: Scenario, subject: str = "design", actor: str = HUMAN, **kw) -> dict:
    """An attested human ACCEPTANCE of ``subject``'s current triple: the subject becomes valid there (§5.5)."""

    t = sc.triple(subject)
    rec = judgment("ACCEPTANCE", t, "PASS", actor=actor, basis=[content(subject, t["rev"])], **kw)
    sc.admit(*attested(rec))
    return rec


def owned(*, repositories=(REPO,), analyzers: str = PINNED, design: str = A, modes=UNGOVERNED, policy: str = ACCEPTORS,
          pem_text: str | None = None, files: dict | None = None) -> Scenario:
    """A pinned ledger declaring this repository, ``design`` accepted at genesis's content; no memory published yet
    unless ``pem_text`` is given at genesis."""

    content_ = {"other/a.md": "a\n", "design.md": design, **({ROOT_PATH: pem_text} if pem_text is not None else {}),
                **(files or {})}
    sc = Scenario(OWNED, content_, modes=modes, policy=policy, analyzers=analyzers,
                  repositories=list(repositories) if repositories is not None else None)
    accept(sc)
    return sc


def bound(fid: str, route: str, binding: str = "AUTHORITY_BOUND", kind: str = "PRESERVATION_CAPABILITY",
          state: str = "CURRENT", tags: str = "") -> str:
    text = family(fid, kind, state=state, binding=binding, extra=f"authority_owner: {route}\n")
    return text.replace("  - frozen profile\n", tags) if tags else text


def route_to(sc: Scenario, path: str = "design.md", source: str = REPO, revision: str | None = None) -> str:
    return f"{source}@{revision or sc.head}:{path}"


def published(sc: Scenario, *blocks: str, kind: str = "LEGACY_ACCEPTANCE", repository: str = REPO) -> dict:
    """The memory written (absorbed) and its publication admitted."""

    sc.absorb({ROOT_PATH: memory(*blocks, repository=repository)})
    return publish(sc, kind=kind)


def change(sc: Scenario, text: str, accepted: bool = True) -> int:
    """An owner change absorbed and, unless not ``accepted``, accepted: returns the position it became valid at."""

    sc.absorb({"design.md": text})
    if accepted:
        accept(sc)
    return sc.position - 1


def derived(sc: Scenario, ancestry=None, position=None):
    return sc.derive(position, ancestry=Graph(sc) if ancestry is None else ancestry)


def bindings(sc: Scenario, ancestry=None) -> Bindings:
    return Bindings.of(derived(sc, ancestry))


def stale_coordinates(w: Workflow) -> list:
    return [o for o in w.of_kind("COORDINATE") if o.target.get("pem") == "stale_binding"]


# ---------------------------------------------------------------------------------------------------------------
# S-10 item 3: route classes and resolution (A10 §7 #8, routes; A11 §4.9)


class TheRouteClasses(unittest.TestCase):
    def setUp(self) -> None:
        self.sc = owned(repositories=(REPO, URL))
        self.genesis = self.sc.head
        self.h = derived(self.sc).s.h

    def cls(self, text: str, foreign_root: bool = False, declared=(REPO, URL), h=None) -> str:
        h = h or self.h
        return resolve_route(h, h.last, text, tuple(declared), foreign_root).cls

    def test_route_classes(self) -> None:
        """``route_classes``: names this project and locates a unit; names it and locates none; names another."""

        self.assertEqual((self.cls(route_to(self.sc)), self.cls(route_to(self.sc, "nowhere.md")),
                          self.cls(route_to(self.sc, source="other/repo"))), (RESOLVED, UNRESOLVED, EXTERNAL))

    def test_another_declared_spelling_names_this_project(self) -> None:
        """``route_from_another_declared_spelling_names_this_project``: the list holds every spelling; a case
        variant the list lacks is external."""

        self.assertEqual(self.cls(route_to(self.sc, source=URL.replace("https://", "x"))), EXTERNAL)
        self.assertEqual(self.cls(f"{URL}@{self.genesis}:design.md".replace("https://", ""),
                                  declared=(REPO, URL.replace("https://", ""))), RESOLVED)
        self.assertEqual(self.cls(route_to(self.sc, source=REPO.upper())), EXTERNAL)

    def test_a_foreign_roots_routes_are_external_even_from_a_declared_source(self) -> None:
        """``route_of_a_foreign_root_is_external_even_from_a_declared_source`` (refutes ``source_declared_only``)."""

        self.assertEqual(self.cls(route_to(self.sc), foreign_root=True), EXTERNAL)

    def test_sources_compared_exactly(self) -> None:
        """``root_repository_compared_exactly`` / ``declared_list_read_whole_and_exactly``: hyphenated and truncated
        spellings of a declared identity name nothing."""

        for source in ("hjin98-scientific-software-development-system", REPO[:-3], REPO + "/", REPO.title()):
            with self.subTest(source):
                self.assertIn(self.cls(f"{source}@{self.genesis}:design.md"), (EXTERNAL, UNRESOLVED))
                self.assertNotEqual(self.cls(f"{source}@{self.genesis}:design.md"), RESOLVED)
        self.assertEqual(self.cls(route_to(self.sc), declared=()), EXTERNAL, "undeclared_root_is_foreign's routes")

    def test_what_does_not_resolve(self) -> None:
        cases = {
            "a revision no admitted head contains": route_to(self.sc, revision="f" * 40),
            "a path holding nothing": route_to(self.sc, "nowhere.md"),
            "an ungoverned path (only the reserved residual owns it)": route_to(self.sc, "free.txt"),
            "a locator naming no region": route_to(self.sc, "design.md#absent"),
            "not in the grammar": "design.md",
        }
        for name, text in cases.items():
            with self.subTest(name):
                self.assertEqual(self.cls(text), UNRESOLVED)

    def test_the_locator_locates_the_innermost_unit(self) -> None:
        """Catalogue §1.11: no locator, the innermost unit owning the whole file; a heading, the innermost unit
        owning that region (S-10 item 3)."""

        h = self.h
        whole = resolve_route(h, h.last, route_to(self.sc), (REPO,), False)
        section = resolve_route(h, h.last, route_to(self.sc, "design.md#solver"), (REPO,), False)
        intro = resolve_route(h, h.last, route_to(self.sc, "design.md#design"), (REPO,), False)
        self.assertEqual((whole.unit, section.unit, intro.unit), ("design", "design.solver", "design"))
        self.assertEqual((whole.subject, section.subject), ("design", "design"))
        self.assertEqual(whole.content, self.sc.rev("design"), "bound content: the located unit at REVISION")
        self.assertEqual(section.content, self.sc.rev("design.solver"))

    def test_a_route_to_a_section_bears_on_its_governing_composite(self) -> None:
        """NB2 (the checker's probe): an AUTHORITY_BOUND route ``design.md#solver`` locates the part
        ``design.solver``; a brief carrying ``design`` as GOVERNING lists it owner-bound, and ``memory(design)``
        lists its binding. A brief carrying only the part also does; one carrying another unit does not."""

        sc = owned()
        published(sc, bound("PC-001", route_to(sc, "design.md#solver")))
        d = derived(sc)
        b = Bindings.of(d)
        self.assertEqual(b.owner_bound[0][1].unit, "design.solver")
        for governing, expected in (({"design"}, ["PC-001"]), ({"design.solver"}, ["PC-001"]), ({"other"}, [])):
            with self.subTest(governing):
                self.assertEqual([c.id for c in b.candidates((), (), governing).owner_bound], expected)
        self.assertEqual([x["entry"] for x in queries.memory(Workflow(d), "design")["bindings"]], ["PC-001"])
        whole = owned()
        published(whole, bound("PC-001", route_to(whole)))
        self.assertEqual([c.id for c in bindings(whole).candidates((), (), {"design.solver"}).owner_bound], [],
                         "a route to the composite does not bear on one of its parts")

    def test_a_section_undeclared_later_still_bears_on_its_composite(self) -> None:
        """NB2': the routed part ``design.solver`` is undeclared by an accepted structural change after the
        publication; the route is located in the structure of its revision, where the part belongs to ``design``, so
        a brief governing ``design`` still lists PC-001 owner-bound (the case where the binding is most likely
        stale or review required)."""

        from ._scenario import integrate

        sc = owned()
        published(sc, bound("PC-001", route_to(sc, "design.md#solver")))
        without = OWNED.split('    [[unit]]\n    id = "design.solver"')[0]
        x, cand, _ = submit(sc, {}, agent("maker"), "task-u", manifest=without)
        integrate(sc, x, cand)
        d = derived(sc)
        self.assertNotIn("design.solver", d.s.view.structure.units, "the part is undeclared now")
        b = Bindings.of(d)
        self.assertEqual([(e, r.unit, r.within) for e, r in b.owner_bound], [("PC-001", "design.solver", ("design",))])
        self.assertEqual([c.id for c in b.candidates((), (), {"design"}).owner_bound], ["PC-001"])
        self.assertNotEqual(b.states["PC-001"], CURRENT)

    def test_a_section_moved_into_a_composite_later_bears_on_it(self) -> None:
        """F3: at the route's revision ``design.solver`` is its own subject, part of nothing; an accepted structural
        change later makes it a part of ``design``. The composites are read in the current structure too, so a brief
        governing ``design`` lists PC-001 owner-bound after the change and not before it."""

        from ._scenario import integrate

        loose = MANIFEST + '''
    [[unit]]
    id = "design"
    kind = "D3"
    scope = [{ path = "design.md" }]
    [[unit]]
    id = "design.solver"
    kind = "D3"
    scope = [{ file = "design.md", heading = ["Solver"] }]
'''
        sc = Scenario(loose, {"other/a.md": "a\n", "design.md": A}, modes=UNGOVERNED, policy=ACCEPTORS,
                      analyzers=PINNED, repositories=[REPO])
        accept(sc)
        published(sc, bound("PC-001", route_to(sc, "design.md#solver")))
        b = bindings(sc)
        self.assertEqual([(e, r.unit, r.within) for e, r in b.owner_bound], [("PC-001", "design.solver", ())])
        self.assertEqual(b.candidates((), (), {"design"}).owner_bound, (), "before: part of nothing")
        x, cand, _ = submit(sc, {}, agent("maker"), "task-m", manifest=OWNED)
        integrate(sc, x, cand)
        d = derived(sc)
        self.assertEqual(d.s.view.structure.ancestors("design.solver"), ("design",))
        self.assertEqual([c.id for c in Bindings.of(d).candidates((), (), {"design"}).owner_bound], ["PC-001"])

    def test_a_locator_naming_several_regions_locates_none(self) -> None:
        """Catalogue §1.11 / S-10 item 3: ``path#locator`` "locates one governed unit"; a heading name repeated in the
        file names more than one region, so the route is unresolved (B4, mutant M39)."""

        sc = owned(design=A + "\n## Notes\n\nx\n\n## Notes\n\ny\n")
        h = derived(sc).s.h
        self.assertEqual(resolve_route(h, h.last, route_to(sc, "design.md#notes"), (REPO,), False).cls, UNRESOLVED)
        self.assertEqual(resolve_route(h, h.last, route_to(sc, "design.md#solver"), (REPO,), False).cls, RESOLVED)

    def test_bound_content_is_the_revisions(self) -> None:
        """"the located region's bytes at REVISION" (S-10 item 3): a route to an earlier revision binds the
        earlier content, wherever the owner is now."""

        sc = self.sc
        earlier = sc.head
        change(sc, B)
        h = derived(sc).s.h
        then = resolve_route(h, h.last, route_to(sc, revision=earlier), (REPO,), False)
        now = resolve_route(h, h.last, route_to(sc), (REPO,), False)
        self.assertEqual(then.content, sc.rev("design", earlier))
        self.assertEqual(now.content, sc.rev("design"))
        self.assertNotEqual(then.content, now.content)
        self.assertEqual((then.located_at, now.located_at), (0, h.last - 1), "the first admitted position containing it")

    def test_unknown_ancestry_is_unresolved_never_resolved(self) -> None:
        """R15: no graph, or an unknown answer, leaves the route unresolved."""

        change(self.sc, B)  # a later head: genesis's own head is contained by identity, with no graph asked
        later = route_to(self.sc)
        self.assertEqual(self.cls(later, h=derived(self.sc).s.h), RESOLVED, "the control: a known graph")
        for name, ancestry in (("no graph", False), ("unknown", lambda a, b: None)):
            with self.subTest(name):
                h = self.sc.derive(ancestry=None if ancestry is False else ancestry).s.h
                self.assertEqual(self.cls(later, h=h), UNRESOLVED)

    def test_pre_genesis_revision_located_in_sigma_0(self) -> None:
        """S-10 item 3: a revision only genesis's head contains is located in ``Σ_0``, genesis's scope terms read
        against its own tree (``pre_genesis_interval_endpoint_only``'s first half)."""

        sc = self.sc
        pre = sc.add_tree(tree({"other/a.md": "a\n", "design.md": B}, sc.manifest))
        graph = Graph(sc)
        h = sc.derive(ancestry=lambda a, b: True if a == pre else graph(a, b)).s.h
        found = resolve_route(h, h.last, route_to(sc, revision=pre), (REPO,), False)
        self.assertEqual((found.cls, found.located_at, found.unit), (RESOLVED, 0, "design"))
        self.assertEqual(found.content, sc.rev("design", pre))
        self.assertNotEqual(found.content, sc.rev("design", self.genesis))


# ---------------------------------------------------------------------------------------------------------------
# S-10 item 4: reference positions (A10 §7 #22)


class TheReferencePosition(unittest.TestCase):
    def entry(self, sc: Scenario, revision: str, state: str = "CURRENT") -> str:
        return bound("PC-001", route_to(sc, revision=revision), state=state)

    def test_an_import_takes_effect_where_the_head_first_held_it(self) -> None:
        """``late_import_keeps_reference_position``: a LEGACY_ACCEPTANCE takes effect where the head first held the
        accepted revision, genesis when it predates it, never at the import's record (#22, N2/B5)."""

        sc = owned()
        sc.absorb({ROOT_PATH: memory(self.entry(sc, sc.head))})
        held = sc.position - 1
        sc.absorb({"other/a.md": "b\n"})
        publish(sc)
        self.assertEqual(derived(sc).s.pem.reference("PC-001"), held)
        sc2 = owned(pem_text=memory(bound("PC-001", f"{REPO}@x:design.md")))
        sc2.absorb({"other/a.md": "b\n"})
        publish(sc2)
        self.assertEqual(derived(sc2).s.pem.reference("PC-001"), 0, "a revision genesis holds takes effect at genesis")

    def test_a_restored_change_before_a_late_import_still_counts(self) -> None:
        """``late_import_keeps_reference_position``: A->B->A accepted before the import: stale (refutes
        ``record_position``, under which the binding would read current)."""

        sc = owned()
        sc.absorb({ROOT_PATH: memory(self.entry(sc, sc.head))})
        held = sc.position - 1
        change(sc, B)
        change(sc, A)
        publish(sc)
        b = bindings(sc)
        self.assertEqual(derived(sc).s.pem.reference("PC-001"), held)
        self.assertEqual(b.states["PC-001"], STALE)

    def test_reimport_keeps_record_change_moves(self) -> None:
        """``reimport_keeps_record_change_moves``: re-importing an unchanged publication never moves it; a
        publication changing the entry's record does."""

        sc = owned()
        genesis = sc.head
        sc.absorb({ROOT_PATH: memory(self.entry(sc, genesis))})
        first = sc.position - 1
        publish(sc)
        publish(sc)  # a re-import of the same revision
        self.assertEqual(derived(sc).s.pem.reference("PC-001"), first)
        sc.absorb({ROOT_PATH: memory(self.entry(sc, genesis, state="REVIEW_REQUIRED"))})
        changed = sc.position - 1
        publish(sc)
        self.assertEqual(derived(sc).s.pem.reference("PC-001"), changed)

    def test_reference_is_the_current_records_run(self) -> None:
        """``reference_is_the_current_records_run`` (refutes ``earliest_ever``) and
        ``reference_walks_back_over_the_run``."""

        sc = owned()
        genesis = sc.head
        sc.absorb({ROOT_PATH: memory(self.entry(sc, genesis))})
        publish(sc)
        sc.absorb({ROOT_PATH: memory(self.entry(sc, genesis, state="REVIEW_REQUIRED"))})
        publish(sc)
        sc.absorb({ROOT_PATH: memory(self.entry(sc, genesis), notice())})  # the record changed back, another entry new
        back = sc.position - 1
        publish(sc)
        sc.absorb({ROOT_PATH: memory(self.entry(sc, genesis), notice("NT-002"))})
        publish(sc)
        self.assertEqual(derived(sc).s.pem.reference("PC-001"), back, "the first of the latest run")

    def test_only_the_acceptors_publications_count(self) -> None:
        """S-10 item 1's publication (C1: ``[pem] acceptors``): another actor's acceptance of a changed record is no
        publication, so it moves no reference position."""

        sc = owned()
        genesis = sc.head
        sc.absorb({ROOT_PATH: memory(self.entry(sc, genesis))})
        first = sc.position - 1
        publish(sc)
        sc.absorb({ROOT_PATH: memory(self.entry(sc, genesis))})  # unchanged
        publish(sc, actor=HUMAN_B)  # not an acceptor: names nothing
        self.assertEqual(derived(sc).s.pem.reference("PC-001"), first)
        sc.absorb({ROOT_PATH: memory(self.entry(sc, genesis, state="REVIEW_REQUIRED"))})
        publish(sc, actor=HUMAN_B)
        self.assertEqual(derived(sc).s.pem.reference("PC-001"), first, "the current publication is still the first")

    def test_another_actors_acceptance_does_not_break_the_run(self) -> None:
        """The run walks back over publications only: a non-acceptor's acceptance of a changed record between two
        publications carrying the record is no publication (C1)."""

        sc = owned()
        genesis = sc.head
        sc.absorb({ROOT_PATH: memory(self.entry(sc, genesis), notice())})
        first = sc.position - 1
        publish(sc)
        sc.absorb({ROOT_PATH: memory(self.entry(sc, genesis, state="REVIEW_REQUIRED"), notice())})
        publish(sc, actor=HUMAN_B)
        sc.absorb({ROOT_PATH: memory(self.entry(sc, genesis), notice("NT-002"))})  # the record h, another revision
        publish(sc)
        self.assertEqual(derived(sc).s.pem.reference("PC-001"), first)

    def test_an_unreadable_publication_is_transparent_in_the_run(self) -> None:
        """B3, the reading of S-10 item 4's "run": a publication the reader cannot read has no record identity to
        compare, so it neither extends nor ends the run. pub1 carries PC-001's record h; an acceptor publishes an
        unparseable revision; the owner goes A->B->A, accepted; a parseable publication carries h again: stale, with a
        decision (§16.11 (e) "does not depend on the reader having been readable in between"; A10 §7 #7, #19)."""

        for mode, kind in (("UNGOVERNED", "LEGACY_ACCEPTANCE"), ("NATIVE", "ACCEPTANCE")):
            with self.subTest(mode):
                modes = UNGOVERNED if mode == "UNGOVERNED" else {"pem": {"mode": "NATIVE", "ruleset": "ssds-rules/1"}}
                sc = owned(modes=modes)
                entry = bound("PC-001", route_to(sc))
                first = published(sc, entry, kind=kind)
                ref = derived(sc).s.pem.reference("PC-001")
                sc.absorb({ROOT_PATH: "not memory\n"})
                publish(sc, kind=kind)
                self.assertEqual(derived(sc).s.pem.facts.cause, "UNPARSEABLE")
                changed = change(sc, B)
                change(sc, A)
                published(sc, entry, notice(), kind=kind)  # the record h again, in a new revision
                d = derived(sc)
                self.assertEqual(d.s.pem.reference("PC-001"), ref)
                if kind == "ACCEPTANCE":
                    self.assertEqual(ref, d.s.position_of(first["id"]))
                b = Bindings.of(d)
                self.assertEqual((b.states["PC-001"], b.stale_decisions()), (STALE, [("PC-001", "design", changed)]))

    def test_project_history_order_not_admission_order(self) -> None:
        """NB1 (the checker's probe): Ra carries PC-001's record h, first held at p1; A->B->A accepted; Rb, also
        carrying h, absorbed and published (effect pb); Ra re-imported (effect p1). The record first took effect at
        p1 in project history: reference p1, stale."""

        sc = owned()
        e = bound("PC-001", route_to(sc))
        ra, rb = memory(e, notice("NT-001")), memory(e, notice("NT-002"))
        sc.absorb({ROOT_PATH: ra})
        p1 = sc.position - 1
        change(sc, B)
        change(sc, A)
        sc.absorb({ROOT_PATH: rb})
        publish(sc)
        sc.absorb({ROOT_PATH: ra})
        publish(sc)
        self.assertEqual(derived(sc).s.pem.reference("PC-001"), p1)
        self.assertEqual(bindings(sc).states["PC-001"], STALE)

    def test_a_reconciled_entry_in_project_history_order(self) -> None:
        """NB1' (the checker's probe p7; ``reference_is_the_current_records_run``, refuting ``earliest_ever``): X
        carries h' first held at 2, Z carries h held at 3 and is published first, X is published second; the owner
        goes A->B->A; Y carries h' held at 11 and is published. In project-history order the runs are h'(2), h(3),
        h'(11): the reference is 11 and the binding current, though X carried h' at 2."""

        sc = owned()
        r = route_to(sc)
        h1, h0 = bound("PC-001", r, state="REVIEW_REQUIRED"), bound("PC-001", r)
        x, z, y = memory(h1, notice("NT-001")), memory(h0, notice("NT-002")), memory(h1, notice("NT-003"))
        sc.absorb({ROOT_PATH: x})
        px = sc.position - 1
        sc.absorb({ROOT_PATH: z})
        publish(sc)
        sc.absorb({ROOT_PATH: x})
        publish(sc)
        change(sc, B)
        change(sc, A)
        sc.absorb({ROOT_PATH: y})
        py = sc.position - 1
        publish(sc)
        s = derived(sc).s
        self.assertEqual(sorted(p[1] for p in s.pem.publications), [px, px + 1, py])
        self.assertEqual((px, py), (2, 11))
        self.assertEqual(s.pem.reference("PC-001"), py)
        self.assertEqual(bindings(sc).states["PC-001"], CURRENT)

    def test_the_current_record_need_not_be_last_in_project_history(self) -> None:
        """F1 (the checker's probe p8): Ra (h) first held early; A->B->A; Rb (h2, effect 7) and Rc (h3, effect 9)
        published; Ra re-held and published as the current publication (effect 2). The latest run of h in project
        history starts at 2, though h2 and h3 took effect later: reference 2, stale."""

        sc = owned()
        r = route_to(sc)
        ra = memory(bound("PC-001", r))
        rb = memory(bound("PC-001", r, state="REVIEW_REQUIRED"))
        rc = memory(bound("PC-001", r, state="RETIRED"))
        sc.absorb({ROOT_PATH: ra})
        held = sc.position - 1
        change(sc, B)
        change(sc, A)
        sc.absorb({ROOT_PATH: rb})
        publish(sc)
        sc.absorb({ROOT_PATH: rc})
        publish(sc)
        sc.absorb({ROOT_PATH: ra})
        publish(sc)
        s = derived(sc).s
        self.assertEqual([p[1] for p in s.pem.publications], [7, 9, held])
        self.assertEqual((held, s.pem.reference("PC-001")), (2, 2))
        self.assertEqual(bindings(sc).states["PC-001"], STALE)

    def test_skipping_an_unreadable_publication_never_moves_the_reference_later(self) -> None:
        for mode, kind in (("UNGOVERNED", "LEGACY_ACCEPTANCE"), ("NATIVE", "ACCEPTANCE")):
            refs = []
            for unreadable in (False, True):
                with self.subTest(mode=mode, unreadable=unreadable):
                    modes = UNGOVERNED if mode == "UNGOVERNED" else {"pem": {"mode": "NATIVE", "ruleset": "ssds-rules/1"}}
                    sc = owned(modes=modes)
                    e = bound("PC-001", route_to(sc))
                    published(sc, e, kind=kind)
                    if unreadable:
                        sc.absorb({ROOT_PATH: "not memory\n"})
                        publish(sc, kind=kind)
                    else:
                        sc.absorb({"other/a.md": "pad\n"})  # an unrelated change in its place, no publication
                    published(sc, e, notice(), kind=kind)
                    refs.append(derived(sc).s.pem.reference("PC-001"))
            self.assertEqual(refs[1], refs[0], mode)
            self.assertEqual(refs[0], 2 if mode == "UNGOVERNED" else 3)

    def test_a_frame_only_acceptance_is_no_publication(self) -> None:
        """#15 (B4, mutant M19): an acceptor's acceptance acting only in an unintegrated candidate's frame is not in
        the publication history, so it does not end the run, even when its revision is later admitted unaccepted."""

        sc = owned()
        genesis = sc.head
        sc.absorb({ROOT_PATH: memory(self.entry(sc, genesis))})
        first = sc.position - 1
        publish(sc)
        other = memory(self.entry(sc, genesis, state="REVIEW_REQUIRED"))
        x, cand, _ = submit(sc, {ROOT_PATH: other}, agent("maker"), "task-o")
        s = derived(sc).s
        view = frame_state(s.h, s.n, x, s).view
        t = {"subject": "pem", "scope_id": view.scope_id("pem"), "rev": view.rev("pem")}
        sc.admit(judgment("LEGACY_ACCEPTANCE", t, "IMPORTED", actor=HUMAN, frame={"transformation": x},
                          fields={"legacy": ["PROTOCOL-RELEASE-STATE.yaml"]}))
        sc.absorb({ROOT_PATH: other})  # the frame's revision admitted (unaccepted): _located could find it
        sc.absorb({ROOT_PATH: memory(self.entry(sc, genesis), notice())})
        publish(sc)
        self.assertEqual(derived(sc).s.pem.reference("PC-001"), first)

    def test_a_native_acceptance_takes_effect_at_its_position(self) -> None:
        sc = owned(modes={"pem": {"mode": "NATIVE", "ruleset": "ssds-rules/1"}})
        sc.absorb({ROOT_PATH: memory(self.entry(sc, sc.head))})
        sc.absorb({"other/a.md": "b\n"})
        acceptance = publish(sc, kind="ACCEPTANCE")
        s = derived(sc).s
        self.assertEqual(s.pem.facts.acceptance, acceptance["id"])
        self.assertEqual(s.pem.reference("PC-001"), s.position_of(acceptance["id"]))

    def test_an_acceptor_policy_does_not_qualify_and_no_record_no_reference(self) -> None:
        sc = owned()
        sc.absorb({ROOT_PATH: memory(self.entry(sc, sc.head))})
        publish(sc)
        s = derived(sc).s
        self.assertIsNone(s.pem.reference("FF-404"), "an entry the publication does not carry")


# ---------------------------------------------------------------------------------------------------------------
# S-10 item 4: reach and the binding states in A11 §4.13's order


class TheBindingStates(unittest.TestCase):
    def ledger(self, **kw) -> Scenario:
        sc = owned(**kw)
        published(sc, bound("PC-001", route_to(sc)))
        return sc

    def state(self, sc: Scenario, ancestry=None) -> str:
        return bindings(sc, ancestry).states.get("PC-001")

    def test_current_and_an_owner_change(self) -> None:
        """``owner_change_stale_equivalence_current`` (#6): an owner change without an equivalence is stale."""

        sc = self.ledger()
        self.assertEqual(self.state(sc), CURRENT)
        change(sc, B)
        self.assertEqual(self.state(sc), STALE)

    def equivalence(self, sc: Scenario, frm: str, to: str, cls: str = "EDITORIAL", outcome: str = "EQUIVALENT") -> dict:
        rec = judgment("EQUIVALENCE", {"unit": "design", "from": frm, "to": to, "class": cls}, outcome, actor=HUMAN,
                       basis=[content("design", sc.rev("design"))])  # on the current content, so it is current
        sc.admit(*attested(rec))
        return rec

    def test_an_equivalence_in_its_recorded_direction_reaches(self) -> None:
        """``owner_change_stale_equivalence_current``: an EDITORIAL hop leaves it current; reach follows each
        judgment in its recorded direction (catalogue §4.4), and only EDITORIAL or REPRESENTATION classes."""

        for cls, forward, expected in (("EDITORIAL", True, CURRENT), ("REPRESENTATION", True, CURRENT),
                                       ("EDITORIAL", False, STALE), ("MIGRATION", True, STALE)):
            with self.subTest(cls=cls, forward=forward):
                sc = self.ledger()
                a = sc.rev("design")
                sc.absorb({"design.md": B})
                b = sc.rev("design")
                self.equivalence(sc, *((a, b) if forward else (b, a)), cls=cls)
                accept(sc)
                self.assertEqual(self.state(sc), expected)

    def test_a_vetoed_equivalence_reaches_nothing(self) -> None:
        """"current, unvetoed" (S-10 item 4): a standing NOT_EQUIVALENT vetoes the hop."""

        sc = self.ledger()
        a = sc.rev("design")
        sc.absorb({"design.md": B})
        b = sc.rev("design")
        self.equivalence(sc, a, b)
        rec = judgment("EQUIVALENCE", {"unit": "design", "from": a, "to": b, "class": "EDITORIAL"}, "NOT_EQUIVALENT",
                       actor="human:SHA256:carol", basis=[content("design", b)])
        sc.admit(*attested(rec))
        accept(sc)
        self.assertEqual(self.state(sc), STALE)

    def test_restored_owner_change_still_counts(self) -> None:
        """``restored_owner_change_still_counts`` (#7, #19; refutes ``endpoint``): A->B->A accepted, no equivalence."""

        sc = self.ledger()
        change(sc, B)
        change(sc, A)
        self.assertEqual(sc.rev("design"), owned().rev("design"), "the owner is back at the bound content")
        self.assertEqual(self.state(sc), STALE)

    def test_owner_not_valid_now_review_required(self) -> None:
        """``owner_not_valid_now_review_required``: an owner change never accepted is no accepted change; the owner
        not valid now is review required."""

        sc = self.ledger()
        change(sc, B, accepted=False)
        self.assertEqual(self.state(sc), REVIEW_REQUIRED)
        # valid only provisionally now, at the bound content: review required, not current
        sc = self.ledger()
        genesis_acceptance = next(r for r in derived(sc).s.of_kind("ACCEPTANCE"))
        c = challenge({"record": genesis_acceptance})
        override = judgment("RISK_OVERRIDE", {"record": c["id"]}, None, actor=OWNER,
                            fields={"continuation": {"subjects": ["design"], "items": [], "kinds": []}})
        sc.admit(*attested(c, override))
        self.assertEqual(derived(sc).valid("design"), 1, "provisional (P)")
        self.assertEqual(self.state(sc), REVIEW_REQUIRED)

    def test_provisional_validity_is_no_accepted_change(self) -> None:
        """``provisional_validity_is_no_accepted_change``: a provisional validity at other content is no owner change
        (no staleness, no decision); the owner provisionally valid now is review required."""

        sc = self.ledger()
        sc.absorb({"design.md": B})
        t = sc.triple("design")
        acc = judgment("ACCEPTANCE", t, "PASS", actor=HUMAN, basis=[content("design", t["rev"])])
        c = challenge({"record": acc["id"]})
        override = judgment("RISK_OVERRIDE", {"record": c["id"]}, None, actor=OWNER,
                            fields={"continuation": {"subjects": ["design"], "items": [], "kinds": []}})
        sc.admit(*attested(acc, c, override))
        d = derived(sc)
        self.assertEqual(d.valid("design"), 1, "provisional (P)")
        self.assertEqual(Bindings.of(d).states["PC-001"], REVIEW_REQUIRED)
        change(sc, A)
        b = bindings(sc)
        self.assertEqual((b.states["PC-001"], b.stale_decisions()), (CURRENT, []))
        # once stale, a later provisional validity at other content still derives no decision
        first = change(sc, C)
        sc.absorb({"design.md": DESIGN.format("Provisional.")})
        t = sc.triple("design")
        acc = judgment("ACCEPTANCE", t, "PASS", actor=HUMAN, basis=[content("design", t["rev"])])
        c = challenge({"record": acc["id"]})
        override = judgment("RISK_OVERRIDE", {"record": c["id"]}, None, actor=OWNER,
                            fields={"continuation": {"subjects": ["design"], "items": [], "kinds": []}})
        sc.admit(*attested(acc, c, override))
        self.assertEqual(bindings(sc).stale_decisions(), [("PC-001", "design", first)])

    def test_a_change_at_the_reference_position_counts(self) -> None:
        """``change_at_the_reference_position_counts``: "at its reference position or some later"."""

        sc = owned()
        route = route_to(sc)
        change(sc, B, accepted=False)
        sc.absorb({ROOT_PATH: memory(bound("PC-001", route))})
        sc.admit(*attested(judgment("ACCEPTANCE", sc.triple("design"), "PASS", actor=HUMAN,
                                    basis=[content("design", sc.triple("design")["rev"])])))
        publish(sc)
        s = derived(sc).s
        self.assertEqual(s.pem.reference("PC-001"), sc.position - 3)
        self.assertEqual(self.state(sc), STALE)

    def test_a_change_valid_at_the_reference_itself_counts(self) -> None:
        """``change_at_the_reference_position_counts`` rebuilt with the owner valid at other content exactly at the
        reference position (B4, mutant M7): bound to A, the owner accepted at B before a NATIVE publication takes
        effect, back at A after it; stale, its decision keyed at the reference position."""

        sc = owned(modes={"pem": {"mode": "NATIVE", "ruleset": "ssds-rules/1"}})
        route = route_to(sc)  # bound content A
        change(sc, B)  # valid at B from here
        sc.absorb({ROOT_PATH: memory(bound("PC-001", route))})
        acceptance = publish(sc, kind="ACCEPTANCE")
        sc.absorb({"design.md": A})  # back at A: A's acceptance names this triple again
        d = derived(sc)
        ref = d.s.position_of(acceptance["id"])
        self.assertEqual((d.s.pem.reference("PC-001"), d.valid("design")), (ref, T))
        b = Bindings.of(d)
        self.assertEqual((b.states["PC-001"], b.stale_decisions()), (STALE, [("PC-001", "design", ref)]))

    def test_pre_genesis_interval_endpoint_only(self) -> None:
        """``pre_genesis_interval_endpoint_only``: a pre-genesis change shows as different content at genesis (stale);
        a pre-genesis A->B->A is not seen (current; E3, Manual §32.2)."""

        for pre_text, expected in ((B, STALE), (A, CURRENT)):
            with self.subTest(expected):
                sc = owned()
                pre = sc.add_tree(tree({"other/a.md": "a\n", "design.md": pre_text}, sc.manifest))
                graph = Graph(sc)
                ancestry = (lambda g, p: (lambda a, b: True if a == p else g(a, b)))(graph, pre)
                published(sc, bound("PC-001", route_to(sc, revision=pre)))
                self.assertEqual(self.state(sc, ancestry), expected)

    def loss(self, sc: Scenario) -> None:
        sc.lifecycle(record("LEDGER_LOSS", target=None, actor=OWNER,
                            fields={"retained": {}, "abandoned": [], "report": "sha256:" + "0" * 64, "controls": {}}))

    def test_loss_boundary_review_required(self) -> None:
        """``loss_boundary_review_required`` (#22; refutes ``loss_ignored`` and ``loss_first``, A11 §4.13): a loss
        crossing is review required, never current; a retained owner change still makes it stale."""

        sc = self.ledger()
        self.loss(sc)
        accept(sc, actor=HUMAN_B)  # the owner's acceptance is withheld by the boundary (cont, §5.3); re-accepted
        self.assertEqual(derived(sc).valid("design"), T, "valid now, at the bound content")
        self.assertEqual(self.state(sc), REVIEW_REQUIRED)
        change(sc, B)
        self.assertEqual(self.state(sc), STALE, "a loss never overrides stale")
        w = Workflow(derived(sc))
        self.assertEqual(len(stale_coordinates(w)), 1, "its decision still derived")

    def test_a_publication_after_the_boundary_clears_it(self) -> None:
        """"until an accepted publication after the boundary changes the entry's record" (§16.11 (e))."""

        sc = self.ledger()
        self.loss(sc)
        accept(sc, actor=HUMAN_B)
        self.assertEqual(self.state(sc), REVIEW_REQUIRED)
        published(sc, bound("PC-001", route_to(sc, revision=list(sc.trees)[0]), state="REVIEW_REQUIRED"))
        self.assertEqual(self.state(sc), CURRENT)

    def frame(self, sc: Scenario, files: dict) -> Bindings:
        x, _, _ = submit(sc, files, agent("maker"), "task-f")
        s = derived(sc).s
        framed = frame_state(s.h, s.n, x, s)
        return Bindings.of(Support(framed))

    def test_candidate_content_never_current(self) -> None:
        """``candidate_content_never_current`` (#15): in a frame, a binding to content the candidate changes is
        review required; the admitted state still reads it current."""

        sc = self.ledger()
        framed = self.frame(sc, {"design.md": DESIGN.format("Adaptive, reworded.")})
        self.assertEqual(framed.states["PC-001"], REVIEW_REQUIRED)
        self.assertEqual(self.state(sc), CURRENT)
        untouched = self.frame(self.ledger(), {"other/a.md": "z\n"})
        self.assertEqual(untouched.states["PC-001"], CURRENT, "a candidate that leaves the owner alone")

    def test_an_owner_valid_only_prospectively_is_review_required(self) -> None:
        """§16.11 (e): "or to an owner valid there only by a prospective acceptance" (#15)."""

        sc = owned()
        change(sc, B, accepted=False)
        published(sc, bound("PC-001", route_to(sc)))
        self.assertEqual(self.state(sc), REVIEW_REQUIRED, "the owner not valid in the admitted state")
        x, cand, _ = submit(sc, {"other/a.md": "z\n"}, agent("maker"), "task-p")
        s = derived(sc).s
        frame = frame_state(s.h, s.n, x, s).frame
        t = {"subject": "design", "scope_id": frame.view.scope_id("design"), "rev": frame.view.rev("design")}
        sc.admit(*attested(judgment("ACCEPTANCE", t, "PASS", actor=HUMAN, basis=[content("design", t["rev"])],
                                    frame={"transformation": x})))
        s = derived(sc).s
        framed = Support(frame_state(s.h, s.n, x, s))
        self.assertEqual(framed.valid("design"), T, "valid in the frame by the prospective acceptance")
        self.assertEqual(Bindings.of(framed).states["PC-001"], REVIEW_REQUIRED)

    def test_stale_outranks_a_frame(self) -> None:
        """``stale_outranks_a_frame`` (A11 §4.13 item 2): a frame never makes a stale binding less than stale."""

        sc = self.ledger()
        change(sc, B)
        framed = self.frame(sc, {"design.md": A})
        self.assertEqual(framed.states["PC-001"], STALE)

    def test_changes_while_unparseable_are_stale_once_it_parses(self) -> None:
        """#7, #19 (B5): an owner change A->B, and separately A->B->A, accepted while the memory is unparseable,
        make the binding stale with a decision once it parses again; answering leaves it stale; an accepted
        publication changing the entry's record reconciles it (#19, #22's control)."""

        for name, path in (("A->B", [B]), ("A->B->A", [B, A])):
            with self.subTest(name):
                sc = self.ledger()
                text = sc.trees[sc.head][ROOT_PATH].data.decode()
                sc.absorb({ROOT_PATH: "not memory\n"})
                changes = [change(sc, t) for t in path]
                self.assertIsNone(Bindings.of(derived(sc)).candidates(), "unreadable: no candidate")
                sc.absorb({ROOT_PATH: text})  # parses again: the publication's own bytes
                w = Workflow(derived(sc))
                self.assertEqual(w.s.pem.facts.state, "READABLE")
                self.assertEqual(Bindings.of(w.d).states["PC-001"], STALE)
                (o,) = stale_coordinates(w)
                self.assertEqual(o.params["position"], changes[0])
                sc.admit(judgment("COORDINATION_DECISION", {"records": [o.id]}, "AMEND", actor=HUMAN))
                self.assertEqual(self.state(sc), STALE, "answering leaves it stale")
                published(sc, bound("PC-001", route_to(sc), state="CURRENT"))  # remapped to the owner's content
                self.assertEqual(self.state(sc), CURRENT, "a publication changing the record reconciles it")

    def test_validity_meanwhile_does_not_depend_on_the_reader(self) -> None:
        """#19: the test reads admitted history, not the reader's past states: the memory unreadable in between."""

        sc = self.ledger()
        sc.absorb({ROOT_PATH: "not memory\n"})
        change(sc, B)
        change(sc, A)
        self.assertEqual(derived(sc).s.pem.facts.cause, "UNPARSEABLE")
        self.assertEqual(self.state(sc), STALE, "the publication's binding, its history read through views")


# ---------------------------------------------------------------------------------------------------------------
# S-10 item 9: pem.stale_binding (#20, #23, A10-R2)


class TheStaleBindingDecision(unittest.TestCase):
    def ledger(self, policy: str = ACCEPTORS) -> Scenario:
        sc = owned(policy=policy)
        published(sc, bound("PC-001", route_to(sc)))
        return sc

    def test_one_decision_per_owner_change(self) -> None:
        """``one_decision_per_owner_change`` (#23, A10-R2; refutes ``first_only``): A->B->C->A->B derives a decision
        at each change outside reach, also while already stale; keyed on entry, owner unit and position."""

        sc = self.ledger()
        positions = [change(sc, B), change(sc, C)]
        change(sc, A)
        sc.absorb({"design.md": B})  # B's acceptance still names this triple, so the owner is valid at B again here
        positions.append(sc.position - 1)
        accept(sc)
        w = Workflow(derived(sc))
        found = stale_coordinates(w)
        self.assertEqual(sorted(o.params["position"] for o in found), positions)
        self.assertEqual({(o.target["entry"], o.target["owner"]) for o in found}, {("PC-001", "design")})
        self.assertEqual(Bindings.of(w.d).stale_decisions(), [("PC-001", "design", p) for p in positions])

    def test_a_return_to_reach_counts_the_next_change(self) -> None:
        """A->B->A->B: back at the bound content between, so the second B is another accepted owner change (S-10 item
        9: "different from its previous valid content")."""

        sc = self.ledger()
        first = change(sc, B)
        change(sc, A)
        sc.absorb({"design.md": B})  # B's acceptance still stands for this triple
        again = sc.position - 1
        self.assertEqual([o.params["position"] for o in stale_coordinates(Workflow(derived(sc)))], [first, again])

    def test_repeated_content_is_one_change(self) -> None:
        """``repeated_content_is_one_change``: A->B->B is one owner change, one decision."""

        sc = self.ledger()
        first = change(sc, B)
        sc.absorb({"other/a.md": "b\n"})
        accept(sc)
        self.assertEqual([o.params["position"] for o in stale_coordinates(Workflow(derived(sc)))], [first])

    def test_holder(self) -> None:
        """``no_standing_plan_decision_to_human`` (#20): the human with no standing plan; else its principal."""

        sc = self.ledger()
        change(sc, B)
        (o,) = stale_coordinates(Workflow(derived(sc)))
        self.assertEqual((o.holder, o.plan), ("HUMAN", None))
        sc = self.ledger(ACCEPTORS + '[workflow]\nstanding_plan = "other"\n')
        change(sc, B)
        (o,) = stale_coordinates(Workflow(derived(sc)))
        self.assertEqual((o.holder, o.plan), ("PRINCIPAL", "other"))

    def test_the_key_and_outcomes(self) -> None:
        """S-10 item 9: target ``{entry, owner unit}``, params ``{position}``; outcomes AMEND, CHALLENGE, ESCALATE."""

        from ssds.derivation.obligations import obligation_id

        sc = self.ledger()
        position = change(sc, B)
        w = Workflow(derived(sc))
        (o,) = stale_coordinates(w)
        target = {"pem": "stale_binding", "entry": "PC-001", "owner": "design"}
        self.assertEqual(o.id, obligation_id("COORDINATE", target, {"position": position}))
        self.assertEqual(w.briefing.decision_outcomes(o), ["AMEND", "CHALLENGE", "ESCALATE"])

    def decide(self, sc: Scenario, o, outcome: str) -> None:
        rec = judgment("COORDINATION_DECISION", {"records": [o.id]}, outcome, actor=HUMAN)
        sc.admit(rec)

    def test_answered_once_and_the_binding_stays_stale(self) -> None:
        """"the first admitted decision naming it"; "Answering the decision does not make the binding current"."""

        for outcome, answered in (("ESCALATE", True), ("CHALLENGE", True), ("AMEND", True), ("DECLINE", False)):
            with self.subTest(outcome):
                sc = self.ledger()
                change(sc, B)
                (o,) = stale_coordinates(Workflow(derived(sc)))
                self.decide(sc, o, outcome)
                w = Workflow(derived(sc))
                self.assertEqual(bool(stale_coordinates(w)), not answered)
                self.assertEqual(Bindings.of(w.d).states["PC-001"], STALE)
                self.assertIn(o.id, w.binding_index(), "answered ones stay in the binding index")

    def test_a_rejected_challenge_and_a_second_change(self) -> None:
        """#20, #23: a CHALLENGE answer (rejected or not, the binding stays stale), then a later second owner change
        derives a new decision with a distinct key."""

        sc = self.ledger()
        change(sc, B)
        (first,) = stale_coordinates(Workflow(derived(sc)))
        self.decide(sc, first, "CHALLENGE")
        self.assertEqual(stale_coordinates(Workflow(derived(sc))), [])
        second = change(sc, C)
        (o,) = stale_coordinates(Workflow(derived(sc)))
        self.assertEqual((o.params["position"], o.id != first.id), (second, True))

    def test_with_or_without_an_open_task(self) -> None:
        """"whether or not any task is open": no plan, no item, no task here, yet the decision is derived."""

        sc = self.ledger()
        change(sc, B)
        w = Workflow(derived(sc))
        self.assertEqual(list(w.items.all), [])
        self.assertEqual(len(stale_coordinates(w)), 1)

    def test_none_in_a_frame(self) -> None:
        sc = self.ledger()
        change(sc, B)
        x, _, _ = submit(sc, {"other/a.md": "z\n"}, agent("maker"), "task-f")
        s = derived(sc).s
        framed = Workflow(Support(frame_state(s.h, s.n, x, s)))
        self.assertEqual(stale_coordinates(framed), [])

    def test_the_decision_brief_carries_the_owner_texts(self) -> None:
        """§16.11 (e): "whose brief carries the PEM owner and its schema-governance owner"."""

        from .test_briefs import injected, renderer

        sc = self.ledger()
        change(sc, B)
        w = Workflow(derived(sc))
        (o,) = stale_coordinates(w)
        brief = renderer(w).brief(o)
        self.assertLessEqual({"inject:pem", "inject:pem-schema"}, set(injected(brief)))
        self.assertIn("memory binding: entry PC-001, owner design", brief.text)

    def test_any_decision_brief_listing_one_carries_them(self) -> None:
        """N6: a decision brief of the standing plan lists the plan's owed decisions, the stale binding's included,
        so it carries the owner texts too; one of another plan does not."""

        from ssds.derivation.workflow import PRINCIPAL, make

        from .test_briefs import injected, renderer

        sc = self.ledger(ACCEPTORS + '[workflow]\nstanding_plan = "other"\n')
        change(sc, B)
        w = Workflow(derived(sc))
        for plan, expected in (("other", True), ("elsewhere", False)):
            with self.subTest(plan):
                o = make("COORDINATE", {"report": "sha256:" + "1" * 64}, holder=PRINCIPAL, plan=plan)
                brief = renderer(w).brief(o)
                self.assertEqual("inject:pem-schema" in injected(brief), expected)
                self.assertEqual("memory binding: entry PC-001" in brief.text, expected)


# ---------------------------------------------------------------------------------------------------------------
# stale bindings in the review brief (§16.5) and impact(diff)


class WhatACandidateWouldMakeStale(unittest.TestCase):
    def test_impact(self) -> None:
        sc = owned()
        published(sc, bound("PC-001", route_to(sc)))
        w = Workflow(derived(sc))
        changed = tree({**sc.files, "design.md": B}, sc.manifest)
        untouched = tree({**sc.files, "other/a.md": "q\n"}, sc.manifest)
        self.assertEqual([b["entry"] for b in queries.impact(w, changed)["memory_bindings"]], ["PC-001"])
        self.assertEqual(queries.impact(w, untouched)["memory_bindings"], [])
        self.assertEqual(queries.impact(w, changed)["memory_bindings"][0]["binding_state"], CURRENT)
        # a workspace content an EDITORIAL judgment reaches from the bound content is no owner change
        a = sc.rev("design")
        editorial = sc.add_tree(tree({**sc.files, "design.md": A.replace("Intro.", "Introduction.")}, sc.manifest))
        b = sc.rev("design", editorial)
        sc.admit(*attested(judgment("EQUIVALENCE", {"unit": "design", "from": a, "to": b, "class": "EDITORIAL"},
                                    "EQUIVALENT", actor=HUMAN, basis=[content("design", a)])))
        w = Workflow(derived(sc))
        self.assertEqual(queries.impact(w, sc.trees[editorial])["memory_bindings"], [])
        # an owner already stale that the candidate leaves alone is not one it would make stale
        change(sc, B)
        w = Workflow(derived(sc))
        self.assertEqual(queries.impact(w, tree({**sc.files, "other/a.md": "q\n"}, sc.manifest))["memory_bindings"], [])
        self.assertEqual([b["binding_state"] for b in queries.impact(w, changed)["memory_bindings"]], [],
                         "a candidate leaving the owner at its current content")
        self.assertEqual([b["binding_state"] for b in queries.impact(w, tree({**sc.files, "design.md": C},
                                                                             sc.manifest))["memory_bindings"]],
                         [STALE])

    def test_the_review_brief(self) -> None:
        from .test_briefs import renderer

        sc = owned()
        published(sc, bound("PC-001", route_to(sc)))
        x, _, _ = submit(sc, {"design.md": B}, agent("maker"), "task-r")
        w = Workflow(derived(sc))
        review = next(o for o in w.binding_index().values() if o.kind == "REVIEW" and o.target.get("transformation") == x)
        text = dict(renderer(w).brief(review).sections)["Memory bindings the candidate would make stale"]
        self.assertIn("PC-001 bound to design", text)
        y, _, _ = submit(sc, {"other/a.md": "z\n"}, agent("maker"), "task-s")
        w = Workflow(derived(sc))
        review = next(o for o in w.binding_index().values() if o.kind == "REVIEW" and o.target.get("transformation") == y)
        self.assertEqual(dict(renderer(w).brief(review).sections)["Memory bindings the candidate would make stale"],
                         "none")


# ---------------------------------------------------------------------------------------------------------------
# negative controls: unpinned, no PEM root, a foreign root (C3; S-10 §O-9; §16.11 (a))


class NothingWithoutTheReader(unittest.TestCase):
    def ledger(self, **kw) -> Scenario:
        sc = owned(**kw)
        sc.absorb({"other/a.md": "b\n"})  # a later head, so an unknown graph leaves the route unresolved (R15)
        published(sc, bound("PC-001", route_to(sc)))
        change(sc, B)
        return sc

    def assert_nothing(self, sc: Scenario) -> None:
        w = Workflow(derived(sc))
        b = Bindings.of(w.d)
        self.assertEqual((b.owner_bound, b.states, b.stale_decisions()), ((), {}, []))
        self.assertEqual(stale_coordinates(w), [])
        self.assertNotIn("memory_bindings", queries.impact(w, tree({**sc.files, "design.md": C}, sc.manifest)))

    def test_unpinned(self) -> None:
        for digest in (TODAY, SHADOW_3):
            with self.subTest(digest):
                sc = self.ledger(analyzers=digest)
                self.assertIsNone(derived(sc).s.pem.facts)
                self.assert_nothing(sc)
        self.assertEqual(len(stale_coordinates(Workflow(derived(self.ledger())))), 1, "the control: pinned")

    def test_a_foreign_root(self) -> None:
        """``undeclared_root_is_foreign``: no owner-bound binding or stale decision; impact lists none."""

        for declared, root in ((None, REPO), (("other/repo",), REPO), ((REPO,), "hjin98/other")):
            with self.subTest(declared=declared, root=root):  # the last: a declared route source, a foreign root
                sc = owned(repositories=declared)
                published(sc, bound("PC-001", route_to(sc)), repository=root)
                change(sc, B)
                self.assertTrue(derived(sc).s.pem.facts.foreign)
                w = Workflow(derived(sc))
                self.assertEqual((Bindings.of(w.d).owner_bound, stale_coordinates(w)), ((), []))
                self.assertEqual(queries.impact(w, tree({**sc.files, "design.md": C}, sc.manifest))["memory_bindings"],
                                 [])

    def test_unknown_ancestry(self) -> None:
        """R15: every route unresolved, so no binding, no decision (the inherited duty, E3)."""

        sc = self.ledger()
        for ancestry in (lambda a, b: None,):
            w = Workflow(sc.derive(ancestry=ancestry))
            self.assertEqual((Bindings.of(w.d).owner_bound, stale_coordinates(w)), ((), []))
        self.assertEqual(len(stale_coordinates(Workflow(sc.derive()))), 0, "no graph")


if __name__ == "__main__":
    unittest.main()
