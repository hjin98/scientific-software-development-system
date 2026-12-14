"""What a brief projects that derivation owns (Manual §16.3-§16.8; Phase E step 7 review repairs).

A renderer formats; it decides nothing. The facts a brief carries are derived here, each from its one owner: the
work an obligation is about (its domain, item, subjects and whether it is authority or scientific work), the
objections carried to a judge by the judgment owner's reach (§5.10 (c), §16.5, SD-30 to SD-34), the slots the
answer owes (the item's, or the system contract's, §13.5-§13.6), the outcomes a decision may take (§15.5), the
required evidence of a gate (§16.6), and which obligations R3 owns (§12.4, §16.8).
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import cached_property
from typing import Any

from ssds.content import Item, ItemPart
from ssds.ledger.read import MODE_INHERITANCE_SYSTEMS

from .context import derived_context
from .conformance import system_slots
from .enactment import Enactment, enactment_preflight
from .frames import in_enactment_frame, integration_frame_at, integration_target, transformation_of
from .items import IMPLEMENTER_KINDS, ItemObligation
from .plans import resolve, units_in, work_key
from .reports import NO_REPORT_OUTCOMES, REALIGN_OUTCOMES, STALE_BINDING_OUTCOMES, UPDATE_PROPOSED_OUTCOMES, Reports
from .reports import NEWER_EXTERNAL_OUTCOMES
from .state import F

ROUTE_OUTCOMES = ("AMEND", "ESCALATE", "PARTITION")  # §15.5: an item route's decision; DECLINE for a kept fence
TASK_OUTCOMES = ("COMPLETE", "PARTIAL", "BLOCKED", "INFEASIBLE")
AUTHORITY = ("D1", "D2", "D3")


#: The obligation kinds whose brief is a review brief (§16.5; the renderer's ``REVIEW_KINDS``).
REVIEW_BRIEF_KINDS = frozenset({"REVIEW", "ACCEPT", "PLAN_ACCEPT", "SPEC_REVIEW", "JOINT_INVARIANT", "REVIEW_REVISION",
                                "ADJUDICATE", "ADJUDICATE_DISAGREEMENT", "REVALIDATE", "REREVIEW"})


@dataclass(frozen=True)
class MemoryBrief:
    """A brief's memory facts (§16.11 (c)): structure only; the renderer words it."""

    reader: str  # READABLE or UNREADABLE
    cause: str | None
    acceptance: str | None
    publication: str | None
    overlay: str | None
    foreign: bool
    candidates: Any  # pem.CandidateSet, or None while UNREADABLE
    occasions: tuple[str, ...]
    offered: tuple[str, ...]  # history(x) and memory(x), offered on the occasion (§16.2)


@dataclass(frozen=True)
class Work:
    """The work an obligation is about."""

    domain: str | None
    item: Item | None  # the item revision the work is bound to
    part: ItemPart | None
    holder: ItemObligation | None  # the derived item obligation, when one is
    plan: str | None
    subjects: tuple[str, ...]  # every subject the work touches: the subject asked, the plan, the write scope's
    written: frozenset[str]  # the units its write scope holds at the current head
    authority: bool  # an authority review or authoring of D1-D3
    scientific: bool


class Briefing:
    def __init__(self, workflow: Any) -> None:
        self.w = workflow
        self.s = workflow.s
        self.d = workflow.d

    # -- the work ------------------------------------------------------------------------------------------

    def produces_candidate(self, o: Any) -> bool:
        """C25 (SD-171): implementer items produce candidates, including their drift re-dispatches."""

        return o.kind in IMPLEMENTER_KINDS

    def enactments(self, transformation: str) -> tuple[Enactment, ...]:
        """The held head's final frame and the exact proof it requires for each tenure start."""

        s = self.s
        if s.h.ruleset(s.n)["system"] not in MODE_INHERITANCE_SYSTEMS:
            return ()
        x = transformation_of(s, transformation)
        y = integration_target(s.h, s.h.head(s.n), x) if x is not None else None
        if y is None:
            return ()
        return enactment_preflight(self.d, integration_frame_at(s.h, s.n, y, s.enactment(transformation)))

    def pending_enactments(self) -> tuple[Enactment, ...]:
        """Enactment waits visible to a human even after the candidate's work review is discharged."""

        if self.s.h.ruleset(self.s.n)["system"] not in MODE_INHERITANCE_SYSTEMS:
            return ()
        items = self.w.items.all
        carriers = [*items, *(p for item in items for p in item.parts), *self.w.contract_candidates.values()]
        pending = {carrier.pending.transformation for carrier in carriers if carrier.pending is not None}
        return tuple(proof for x in sorted(pending) for proof in self.enactments(x) if proof.waiting_for)

    def work(self, o: Any) -> Work:
        w, s = self.w, self.s
        structure = s.view.structure
        holder = w.item_of(o)
        item, part, plan = None, None, o.plan
        if holder is not None:
            item, part = holder.item, holder.part
        elif o.kind == "REVIEW" and "transformation" in o.target:
            result = w.submitting_result(o.target["transformation"])
            binding = (s.record(result).get("binding") or {}) if result else {}
            named = binding.get("item")
            found = s.plans.item_at(named["unit"], named["rev"]) \
                if isinstance(named, dict) and {"unit", "rev"} <= set(named) else None  # a system id names no item
            if found is not None and isinstance(found[1].parsed, Item):
                item, part = found[1].parsed, found[1]
                plan = structure.subj(named["unit"]) if named["unit"] in structure.units else plan
            holder = w.items.of(binding.get("obligation", "")) if binding.get("obligation") else None
            if holder is not None and w.current_result(o.target["transformation"]) != result:
                item, part = holder.item, holder.part  # re-attested (R46): the revision its current result binds
        elif o.kind in ("REVIEW", "REREVIEW") and o.target.get("integrated") == "ITEM":  # a REREVIEW re-reviews it
            holder = w.item_of_target(o.target)  # the item it names, never a same-key copy (fb6961cc's B1)
            if holder is not None:
                item, part, plan = holder.item, holder.part, holder.plan
        elif w.result_revalidation(o):
            # a re-attestation is the original task's, under its item's current contract (the design I3; W6)
            holder = w.items.of(o.params.get("for", ""))
            if holder is not None:
                item, part, plan = holder.item, holder.part, holder.plan
        subjects: set[str] = set()
        written: frozenset[str] = frozenset()
        asked = w.subject_of(o)
        if asked is not None:
            subjects.add(asked)
        if plan is not None:
            subjects.add(plan)
        if item is not None and item.contract is not None:
            entries = holder.share[3] if holder is not None and holder.share is not None else item.contract.write_scope
            atoms, _ = resolve(s.view, entries)
            written = frozenset(units_in(s.view, atoms))
            subjects |= {structure.subj(u) for u in written if structure.subj(u)}
        if item is not None:
            domain = item.authority or ("D4" if item.kind in IMPLEMENTER_KINDS else None)
        else:
            domain = w.domain_of(o)
        authority = (item is not None and item.kind == "AUTHOR" and domain in AUTHORITY) or \
            (o.kind in ("ACCEPT", "REVIEW_REVISION") and domain in AUTHORITY)
        scientific = item is not None and item.contract is not None and item.contract.scientific == "APPLIES"
        return Work(domain, item, part, holder, plan, tuple(sorted(subjects)), written, authority, scientific)

    # -- carried objections (§16.5) ------------------------------------------------------------------------

    def carried(self, o: Any) -> list[dict[str, Any]]:
        """Every standing adverse judgment whose reach includes the target asked; standing objections on a
        subject the asked one's lineage links to, as history; for a re-review, the earlier review findings on
        the same plan subject that no later independent, acting, unvetoed review records ``RESOLVED``; for a
        plan acceptance, the standing rejections naming any item of the plan at any revision, or an item
        elsewhere with the same prose and fixed fields (SD-30 to SD-34)."""

        from . import queries
        from .workflow import ANSWER_KIND, REVIEWER, make

        w, s, j = self.w, self.s, self.d.j
        out: dict[str, dict[str, Any]] = {}

        def add(rid: str, why: str) -> None:
            if rid not in out:
                record = s.record(rid)
                out[rid] = {"record": rid, "kind": record["kind"], "actor": record["actor"], "outcome": record["outcome"],
                            "position": s.position_of(rid), "why": why}

        # A re-reviewer sees at least what the item-level reviewer saw (R9, B1): REREVIEW reaches as REVIEW does.
        kind = ANSWER_KIND.get("REVIEW" if o.kind == "REREVIEW" else o.kind)
        standing = w.standing_adverse()
        for rid in standing:
            if kind is not None and j.reaches_target(rid, kind, o.target):
                add(rid, "its reach includes the target asked")
        # Revision 11 rows 1/2(a), SD-245: revocation is the reason this re-review is asked.
        # Carry all revoked siblings' challenges too (P2), not just the REVALIDATE's own record.
        revoked = set(w.revoked_reviews(o))
        for c in s.of_kind("CHALLENGE"):
            if s.record(c)["target"].get("record") in revoked:
                add(c, "the challenge of a revoked review of this target")
                for a in s.of_kind("ADJUDICATION"):
                    if s.record(a)["target"].get("record") == c and s.record(a)["outcome"] == "UPHELD":
                        add(a, "the upholding that revoked the earlier review")
        if o.kind == "REVALIDATE" and o.target.get("record") in s.records:
            r = o.target["record"]
            record = s.record(r)
            target = record["target"]
            work_review = record["kind"] == "REVIEW" and ("transformation" in target or target.get("integrated") == "ITEM")
            support = w._frame_support(target["transformation"]) if work_review and "transformation" in target else self.d
            if work_review and support is not None:
                moved = support.stale_entries(record, support.frame_of(r))
                reasons = []
                if moved:
                    reasons.append(f"the revalidated review's moved read: {[record['basis'][k] for k in moved]!r}")
                missing = sorted(support.review_coverage.missing(r))
                if missing:
                    reasons.append(f"the revalidated review lost judged-content coverage: {missing!r}")
                if reasons:
                    add(r, ". ".join(reasons))
        asked = w.subject_of(o)
        if asked is not None and asked in s.view.structure.units:
            predecessors = set(queries.lineage(w, asked)) - {asked}
            for rid in standing:
                target = s.record(rid)["target"]
                about = target.get("subject") if isinstance(target, dict) else None
                about = about.get("subject") if isinstance(about, dict) else about
                if about in predecessors:
                    add(rid, "history: a predecessor the asked subject's lineage links to")
        work = self.work(o)
        if o.kind == "REREVIEW":
            # A20's second form names the superseded passing answer its revoked live successor withdrew (catalogue
            # §10.2's REREVIEW row); in the first form the answer is the revoked review itself.
            answer = w.answer(make("REVIEW", o.target, holder=REVIEWER))
            if answer is not None and answer != o.params.get("lost") and s.record(answer)["outcome"] == "PASS":
                add(answer, "the superseded passing answer the revoked review withdrew (A20)")
        if o.kind in ("REVIEW", "REREVIEW") and work.plan is not None:
            for rid, findings in self._unresolved_reviews(work.plan, o):
                add(rid, "a re-review: earlier findings on this plan, not recorded RESOLVED")
                out[rid]["findings"] = findings
        if o.kind == "PLAN_ACCEPT":
            for rid in self._plan_rejections(o.target.get("plan") or o.plan, standing):
                add(rid, "history: a standing rejection naming an item of this plan, or the same work elsewhere "
                         "(a listing; the veto owner's reach decides)")
        return sorted(out.values(), key=lambda e: (e["position"], e["record"]))

    def _unresolved_reviews(self, plan: str, asked: Any) -> list[tuple[str, Any]]:
        """Every earlier NO-PASS review of work on an item of ``plan``, from the admitted history: the item it
        was bound to belonged to the plan when the work was submitted or belongs to it now, whatever obligation,
        amendment or partition the work was done under (Phase E review of 09f3505 B3)."""

        w, s = self.w, self.s
        keyed = self.work_results()
        out = []
        for rid in s.of_kind("REVIEW"):
            record = s.record(rid)
            target = record["target"] if isinstance(record["target"], dict) else {}
            if record["outcome"] != "NO_PASS" or target == asked.target:
                continue
            if "transformation" in target:
                results = [w.submitting_result(target["transformation"])]
            elif target.get("integrated") == "ITEM":  # an item-level review: the work its parts did (re-Review E-B2)
                results = keyed.get(target.get("of"), [])
            else:
                continue
            if not any(self._of_plan(result, plan) for result in results if result):
                continue
            if not self._resolved(rid):
                out.append((rid, w.items.findings_of(rid)))
        return out

    def work_results(self) -> dict[str, list[str]]:
        """An item's work key -> the results its parts' tasks submitted under it, in ledger order: the key derived
        by its one owner, never the record's own ``binding.item_key`` (R41; F-S24c)."""

        s = self.s
        keyed: dict[str, list[str]] = {}
        for result in s.of_kind("TASK_RESULT"):
            key = derived_context(s, s.record(result))[1]
            if key:
                keyed.setdefault(key, []).append(result)
        return keyed

    def _of_plan(self, result: str, plan: str) -> bool:
        """The item a result was bound to belonged to ``plan`` when the result was admitted, or does now."""

        s = self.s
        named = (s.record(result).get("binding") or {}).get("item")
        if not isinstance(named, dict):
            return False
        unit = named.get("unit")
        then = s.h.view(s.position_of(result))
        return any(v.structure.subj(unit) == plan for v in (then, s.view) if unit in v.structure.units)

    def _resolved(self, review: str) -> bool:
        """A later independent, acting, unvetoed review records the earlier review's findings ``RESOLVED`` (a
        ``findings`` entry ``{"of": <review>, "status": "RESOLVED"}``, §13.5; reading E38)."""

        s, j = self.s, self.d.j
        position = s.position_of(review)
        for later in s.of_kind("REVIEW"):
            record = s.record(later)
            x = record["target"].get("transformation") if isinstance(record["target"], dict) else None
            acting = s.acts(later) or (x is not None and in_enactment_frame(s, record["frame"], x))  # its own frame
            if s.position_of(later) <= position or not acting or j.nonind(later) or j.vetoed(later):
                continue
            for finding in self.w.items.findings_of(later) or []:
                if isinstance(finding, dict) and finding.get("of") == review and finding.get("status") == "RESOLVED":
                    return True
        return False

    def _plan_rejections(self, plan: str | None, standing: list[str]) -> list[str]:
        """A labelled history listing for a plan-acceptance brief (gate-lift plan R134): standing rejections naming an
        item of ``plan`` or the same work elsewhere. It decides nothing: reach is ``Judgments.plan_reached``'s."""

        if plan is None:
            return []
        s = self.s
        current = s.plans.plans.get(plan)
        keys = set()
        for unit, part in (current.items.items() if current is not None else ()):
            if isinstance(part.parsed, Item):
                keys.add(work_key(part.parsed, s.plans.prose(part)))
        out = []
        for rid in standing:
            record = s.record(rid)
            if record["kind"] != "PLAN_ACCEPTANCE":
                continue
            then = s.h.view(s.position_of(rid))
            for named in record["fields"].get("items", []):
                unit = named["unit"]
                member = any(v.structure.subj(unit) == plan for v in (then, s.view) if unit in v.structure.units)
                found = s.plans.item_at(unit, named["rev"])
                same = found is not None and isinstance(found[1].parsed, Item) and \
                    work_key(found[1].parsed, s.plans.prose(found[1], found[0])) in keys
                if member or same:
                    out.append(rid)
                    break
        return out

    # -- slots, outcomes, evidence ---------------------------------------------------------------------------

    def owed_slots(self, o: Any) -> list[str]:
        holder = self.w.item_of(o)
        if holder is None and self.w.result_revalidation(o):  # the original task's slots (R44; the check's T2)
            holder = self.w.items.of(o.params.get("for", ""))
        slots = list(holder.required_slots) if holder is not None else list(system_slots(self.w, o))
        if self.s.h.schema(self.s.n) == 2:
            slots.append('missing_records')
        return sorted(set(slots))

    # -- memory occasions (Manual §16.11 (b); gate-lift L2b: detection here, the wording in the renderer) ---------

    def occasions(self, o: Any) -> dict[str, str]:
        """The memory occasions that fire for ``o``'s brief, over the work it is about (§16.11 (b), (c)): the item's
        declared occasions (its contract and write scope, as issued) for the item's own work and its reviews, and
        the recurrence occasion on a decision recurrence detection creates or holds. A non-empty set carries the
        PEM owner text, whatever the reader (E3 with no PEM root, §16.11 (a)); the slots it owes are
        ``owed_slots``'. An occasion detected only on a candidate fires at that result's conformance."""

        from .items import recurrence_occasion, tag_match
        from .plans import occasions

        work = self.work(o)
        return occasions(work.item, work.written, self.s.policy.pem_mature, recurrence=recurrence_occasion(o),
                         tag_match=work.item is not None and tag_match(self.s, work.item))

    # -- what the brief carries as GOVERNING (§16.3 (3), §16.5) ---------------------------------------------------

    def governing(self, o: Any) -> list[tuple[str, str | None]]:
        """(unit, revision) of each unit ``o``'s brief carries as ``GOVERNING``: a review's, the governing units of
        every subject the work touches, the subject asked and the item's declared governing units (§16.5); an item
        task's, its item's declared governing units (§16.3 (3)); none for any other brief. Owner-bound memory
        candidates are read against these (§16.11 (d)(2))."""

        from . import queries
        from .workflow import ITEM_KINDS

        work = self.work(o)
        if self.w.coverage_requests.request_for(o) is not None:
            subject = o.target['subject']
            return sorted({(subject, o.target['rev']),
                           *((g['unit'], g['rev']) for g in queries.governs(self.w, subject))})
        if o.kind in REVIEW_BRIEF_KINDS and not self.w.result_revalidation(o):
            out: set[tuple[str, str | None]] = set()
            for subject in work.subjects:
                out |= {(g["unit"], g["rev"]) for g in queries.governs(self.w, subject)}
            asked = self.w.subject_of(o)
            if asked is not None and asked in self.s.view.structure.units and asked != work.plan:
                out.add((asked, self.s.cur(asked)))
            x = o.target.get("transformation")
            if x is not None:
                out.update((proof.source, proof.source_rev) for proof in self.enactments(x) if proof.source is not None)
            if work.item is not None:
                out |= {(u, r) for u, r in work.item.governing}
            return sorted(out, key=lambda g: (g[0], g[1] or ""))
        if (o.kind in ITEM_KINDS or self.w.result_revalidation(o)) and work.holder is not None \
                and work.item is not None:
            return [(u, r) for u, r in work.item.governing]
        return []

    # -- memory: the brief's PEM facts (Manual §16.11 (c)-(e); S-10 items 6, 7; gate-lift L2c, L2d) --------------

    def _pem_support(self, o: Any) -> Any:
        """The state a brief's memory facts are read in: a transformation's review reads its frame, where the
        candidate's overlay is observed (§16.11 (a), (d)); every other brief the presented state."""

        x = o.target.get("transformation") if o.kind == "REVIEW" and isinstance(o.target, dict) else None
        if self.w.result_revalidation(o):  # a re-attestation's candidate exists: its overlay is in X's frame (W6)
            x = self.s.record(o.target["record"])["target"].get("transformation")
        if x is not None:
            framed = self.d.frame_support(x)
            if framed is not None:
                return framed
        return self.d

    def memory(self, o: Any) -> MemoryBrief | None:
        """What ``o``'s brief carries of memory when an occasion fires (§16.11 (c)): the reader state, the accepted
        publication's and overlay's identities, and the candidates (§16.11 (d)) as ``HISTORICAL`` items with their
        path, binding state and mark; none while the reader is ``UNREADABLE`` (§16.11 (g)). None where no occasion
        fires, or where the reader is unpinned or names no PEM root (C3; S-10 §O-9): then the brief carries the
        owner text alone, as before L2c."""

        from .pem import Bindings

        fired = self.occasions(o)
        if not fired or self.s.pem.facts is None:
            return None
        d = self._pem_support(o)
        facts = d.s.pem.facts
        if facts is None:
            return None
        work = self.work(o)
        contract = work.item.contract if work.item is not None else None
        candidates = Bindings.of(d).candidates(contract.memory_bind if contract is not None else (),
                                               contract.memory_terms if contract is not None else (),
                                               {u for u, _ in self.governing(o)})
        offered = tuple(f"{q}({x})" for x in work.subjects for q in ("history", "memory"))
        return MemoryBrief(facts.state, facts.cause, facts.acceptance, facts.publication, facts.overlay,
                           bool(facts.foreign), candidates, tuple(sorted(fired)), offered)

    def would_stale(self, o: Any) -> list[dict[str, Any]] | None:
        """For a transformation's review, the memory bindings its candidate would make stale (§16.5, §16.11 (e)); None
        where the reader derives no PEM fact (C3; S-10 §O-9) or reads no publication."""

        from .pem import Bindings

        x = o.target.get("transformation") if o.kind == "REVIEW" and isinstance(o.target, dict) else None
        facts = self.s.pem.facts
        if x is None or facts is None or facts.base is None:
            return None
        framed = self.d.frame_support(x)
        if framed is None:
            return None
        return Bindings.of(self.d).would_stale(framed.s.view)

    def stale_binding(self, o: Any) -> dict[str, Any] | None:
        """For a ``pem.stale_binding`` decision, the binding it is about (§16.11 (e)): entry, owner unit, the change's
        position, the route and its binding state; None for any other obligation."""

        from .pem import Bindings

        target = o.target if isinstance(o.target, dict) else {}
        if o.kind != "COORDINATE" or target.get("pem") != "stale_binding":
            return None
        b = Bindings.of(self.d)
        route = dict(b.owner_bound).get(target.get("entry"))
        return {"entry": target.get("entry"), "owner": target.get("owner"), "position": o.params.get("position"),
                "route": route.text if route is not None else None,
                "binding_state": b.states.get(target.get("entry"))}

    def realignment(self, o: Any) -> dict[str, Any] | None:
        """For a realignment decision, what its brief shows (gate-lift plan A-G4, R141-R142): the key, ``v0``, the
        observed ``decl(T_n)[k]``, the adopting admission, the upholding record, the chain's earlier answers and, while
        it waits, the restoring items (``Reports.realignment_view``); None for any other obligation."""

        target = o.target if isinstance(o.target, dict) else {}
        if o.kind != "COORDINATE" or "realign" not in target:
            return None
        return self._reports.realignment_view(o)

    def external(self, o: Any) -> dict[str, Any] | None:
        """The shared consultation facts for a mechanical or newer-revision brief (R179)."""

        from . import queries

        if o.kind == "RECONSULT":
            subject = o.target.get("subject")
        elif o.kind == "COORDINATE" and set(o.target) == {"external", "newer"}:
            subject = o.target["external"]
        else:
            return None
        return queries.external(self.w, subject)

    def memory_uncertainties(self, o: Any) -> list[dict[str, str]]:
        """Route 1's required review items (Manual §16.11 (g)(1), §16.5; S-10 item 8; gate-lift L2e): the memory
        uncertainty ``{obligation, cause}`` a result carrying a candidate stated, its cause read in the frame of the
        transformation the review judges. A ``REVIEW(X)`` brief carries its submitting result's; an item-level review
        brief carries the review's carried set, read on current results, each part's latest integration
        (``Workflow.item_level_carried``, the owner template 5 reads; SD-227, F-S28b), so the two never disagree,
        and under SD-227 it lists nothing. A ``REVALIDATE`` of a
        passing review of ``X`` is answered by a re-review of ``X`` (the integration design I4), so its brief carries
        ``X``'s as ``REVIEW(X)``'s does: SC-L9f-1's interim derives it when the cause changed, and the re-review must
        record the current one (SD-225; Codex's review of 2cb1889b, B3). Empty for any other brief, and where the reader
        is unpinned; the uncertainty itself is decided in the result's evaluated state."""

        from .pem import pinned

        target = o.target if isinstance(o.target, dict) else None
        if o.kind == "REVALIDATE" and target is not None and target.get("record") in self.s.records:
            reviewed = self.s.record(target["record"])
            judged = reviewed.get("target") if reviewed["kind"] == "REVIEW" else None
            target = {"transformation": judged["transformation"]} \
                if isinstance(judged, dict) and "transformation" in judged else None
        elif o.kind not in ("REVIEW", "REREVIEW"):  # a REREVIEW's brief carries what template 5 reads (F-RR3-1)
            target = None
        if target is None or not pinned(self.s):
            return []
        if "transformation" in target:
            result = self.w.current_result(target["transformation"])  # R46
            results = [result] if result is not None else []
        elif target.get("integrated") == "ITEM":
            return self.w.item_level_carried(target)  # template 5's one owner (SD-227; F-S28b, L9c-R7)
        else:
            return []
        out = []
        for rid in results:
            c = self.w.conformance(rid)
            found = c.uncertainty
            if found is None or c.route != 1:
                continue
            item_ = {"obligation": found[0], "cause": found[1]}
            if item_ not in out:
                out.append(item_)
        return out

    def lists_stale_binding(self, o: Any) -> bool:
        """``o``'s brief lists a ``pem.stale_binding`` decision: it is one, or it is a decision brief whose plan's owed
        decisions include one (the renderer's "Decisions owed"). Such a brief carries the PEM owner and its
        schema-governance owner (§16.11 (e))."""

        if self.stale_binding(o) is not None:
            return True
        if o.kind not in ("COORDINATE", "CONTRACT") or o.plan is None:
            return False
        return any(x.plan == o.plan and isinstance(x.target, dict) and x.target.get("pem") == "stale_binding"
                   for x in self.w.of_kind("COORDINATE"))

    @staticmethod
    def convergence_duty(o: Any) -> bool:
        """``o``'s brief carries the convergence duty for recurrence (§15.7): a detected recurrence decision (signals 2-4,
        and signal 1's ``recurrence.discrepancy``, SD-150), or a chain decision held for human attention, "its brief carrying the convergence duty" (signal 1; G2
        register §10.2/§15.5 row, SD-133; L2a/L2b review N1). A spent budget's is the renderer's own condition."""

        from .items import recurrence_occasion

        return recurrence_occasion(o)

    @cached_property
    def _reports(self) -> Reports:
        return Reports(self.w)

    def decision_outcomes(self, o: Any) -> list[str]:
        """The outcomes a decision may take (§15.5), from the owner of each."""

        target = o.target
        if o.kind == "CONTRACT":
            return list(TASK_OUTCOMES)  # the principal authors the contract by a plan change
        if o.kind == "COORDINATE" and set(target) == {"external", "newer"}:
            return sorted(NEWER_EXTERNAL_OUTCOMES)
        if "report" in target and target["report"] in self.s.records:
            return sorted(self._reports.report_outcomes(target["report"]))
        if "recurrence" in target or "refused" in target:
            return sorted(NO_REPORT_OUTCOMES)
        if target.get("pem") == "stale_binding":
            return sorted(STALE_BINDING_OUTCOMES)
        if "realign" in target:
            return sorted(REALIGN_OUTCOMES)  # the register's S-1 row (gate-lift plan R142)
        if target.get("pem") == "update_proposed":
            return sorted(UPDATE_PROPOSED_OUTCOMES)
        if target.get("condition") == "kept-fence":
            return sorted({*ROUTE_OUTCOMES, "DECLINE"})
        if "late" in target or "reapply" in target or "rejection" in target:
            # only an AMEND answers it (SD-176 to SD-178; gate-lift plan R86, R91; SD-183, R136)
            return ["AMEND"]
        return sorted(ROUTE_OUTCOMES)

    def required_evidence(self, subject: str) -> list[dict[str, Any]]:
        """Each evidence obligation the subject's domain requires: holding exactly when the production evidence
        term ``ev`` holds (§5.5, §16.6), through its current passing assessments, or why not: provisional,
        disputed, failing, stale or ``UNAVAILABLE`` (Phase E review of 09f3505 B2)."""

        from . import queries
        from .state import P, T

        structure = self.s.view.structure
        if subject not in structure.units:
            return []
        a, d = self.d.a, self.d
        claims = [u for u in structure.units if structure.subj(u) == subject]
        entries = [e for claim in claims for e in queries.evidence(self.w, claim) if "assessment" in e]
        out = []
        for obligation in self.s.evidence.required(subject):
            mine = sorted({e["assessment"]: e for e in entries if e["obligation"] == obligation}.values(),
                          key=lambda e: e["assessment"])
            value = a.ev(subject, obligation, self.w._value, d.base, d.j.nonind)
            supporting = [e["assessment"] for e in mine if e["outcome"] == "PASS" and e["status"] == "current"]
            if value == T:
                status = "holding"
            elif value == P:
                status = "provisional"
            elif any(e["status"] == "disputed" for e in mine):
                status = "disputed"
            elif any(e["outcome"] == "FAIL" and e["status"] == "current" for e in mine):
                status = "failing"
            elif any(e["status"] == "stale" for e in mine):
                status = "stale"
            else:
                status = "UNAVAILABLE"
            claim, spec = self.s.evidence.readable(obligation) or (None, None)  # the readable pair (F87)
            out.append({"obligation": obligation, "claim": claim, "spec": spec, "holds": value == T, "status": status,
                        "via": supporting if value > F else [],
                        "records": [{k: e[k] for k in ("assessment", "outcome", "status", "current", "reason",
                                                       "failing_outputs") if k in e} for e in mine]})
        return out

    def unfloored_failures(self) -> list[tuple[str, str]]:
        """(obligation, assessment) for every failure that counts but has raised no floor event (§16.8 digest). The
        floor events are read from their latched owner (``Reports._disagreement_events``), never from the open
        attention set: an answered floor's attention leaves that set, but its event was raised (§6.8; gate-lift plan
        R191, on every system)."""

        from .reports import Reports

        a, d = self.d.a, self.d
        raised = set(Reports(self.w)._disagreement_events())
        return [(obligation, rid) for obligation, records in sorted(a.by_obligation.items()) for rid in records
                if a.failing(rid) and a.starts(rid) and not a.stale(rid, d.base, self.w._value)
                and rid not in raised]

    def qualified_gates(self) -> list[dict[str, Any]]:
        """Every eligible, unsuperseded ``QUALIFIED`` gate ``ACCEPT``, current or not: an inspector entry in each
        state where it is eligible, naming its qualifying records and its currency, until superseded (§16.8;
        eligibility is §5.5's ``elig``, distinct from currency; Phase E Review B6, re-Review E-B4)."""

        s, d = self.s, self.d
        structure = s.view.structure
        out = []
        for subject, unit in sorted(structure.units.items()):
            if not unit.subject:
                continue
            for gate in self.w.gate_names(subject):
                for rid in d.eligible_gate_decisions(subject, gate):
                    record = s.record(rid)
                    if record["outcome"] == "ACCEPT" and record["fields"].get("qualification") == "QUALIFIED":
                        current = d.current(rid)
                        out.append({"record": rid, "subject": subject, "gate": gate, "actor": record["actor"],
                                    "current": {F: "F", 1: "P", 2: "T"}[current],
                                    "position": s.position_of(rid), "adequacy": record["fields"].get("adequacy"),
                                    "qualifying": list(record["fields"].get("qualifying") or []),
                                    "basis": record["basis"]})
        return out

    def r3(self, o: Any) -> bool:
        """Whether a human decides it (§12.4 R3): a gate, human attention, an obligation held by the human, an
        acceptance of D1 or D2 authority, or a judgment only humans are eligible to give."""

        from .workflow import HUMAN

        if o.kind in ("GATE", "HUMAN_ATTENTION") or o.holder == HUMAN:
            return True
        if o.kind == "ACCEPT" and self.w.domain_of(o) in ("D1", "D2"):
            return True
        if self.w.judged(o):  # a result's REVALIDATE is the implementer's task, not a judgment (R44)
            judges = self.w.eligible_judges(o)
            return bool(judges) and all(j.startswith("human:") for j in judges)
        return False


__all__ = ["Briefing", "MemoryBrief", "REVIEW_BRIEF_KINDS", "Work"]
