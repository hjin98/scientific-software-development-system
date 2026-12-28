"""S0 facts folded over the readable ledger prefix (catalogue §5.2).

Every fact here is a function of the authenticated chain and the trees it
names: the expected integration head ``E_k`` and observed tree ``T_k``,
effective structure ``Σ_k`` (a fold over admitted structural deltas, never a
stored copy), governance modes, the ruleset in force, loss boundaries,
integrations, and every record with the position that admitted it. Trees are
supplied by the caller, keyed by commit identity, so derivation reads no Git.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from functools import cached_property, lru_cache
from typing import Any

from ssds.content import (
    DEFAULT_MANIFEST_PATH,
    Manifest,
    Structure,
    Tree,
    TreeView,
    decl_from_json,
    decl_to_json,
    value_from_json,
)
from ssds.ledger.read import CUTOVER_RULESET, is_rollback, is_subject_cutover, is_subject_rollback, is_unit_cutover, JOINT_FIXTURE_SYSTEMS, L8KN_RULESET, MODE_INHERITANCE_SYSTEMS, SCHEMA_VERSION, SUPPORTED_SYSTEMS, Chain, submits

from .modes import admitted_mode, initial_modes

TreeSource = Callable[[str], Tree]


@dataclass(frozen=True)
class Integration:
    position: int
    transformation: str | None
    base: str
    admitted: str


@dataclass(frozen=True)
class RecordFact:
    record: dict[str, Any]
    position: int
    entry_kind: str


#: The derivation system version a checkpoint key names (§5.9); a change invalidates every checkpoint. Version 2:
#: the fold takes an accepted equivalent ``obs`` for every entry kind ("``E`` becomes ``obs``", §22.2) and registers
#: an integration by "``integrates`` is set, or ``admitted_commit ≠ base_commit``" (gate-lift plan §4.9, R100). Version
#: 3: a definite no leaves the head where it was on an ``ACCEPT`` too (the review of 741da124, K3), so a version-2
#: checkpoint, whose fold may have moved it, is refused and rebuilt by replay. Version 4 folds inherited modes from
#: the retained admitted effect tree when the entry's prior system is ssds-rules/2 (L8i, SD-191 and SD-196).
# Version 5 validates and folds subject cutover at its integrating admission.
# Version 6 also retains the resume's staged boundary for other subject kinds.
# Version 7 validates native unit premises before membership folds and binds enlarged destinations.
# Version 8 also validates a native unit record's original pending-carrier window on replay.
# Version 9 rejects native deltas smuggled under an ordinary or targetless carrier.
# Version 10 validates and folds version rollback (7b-iii): the SD-250 stay and SD-251 origin queries.
# Version 11 also validates a native unit exit's approval and final Y before its membership fold (7b-iii slice 2).
# Version 12 binds a /4 prospective acceptance of a subject continuing in its mode (a residual S) by §7.6 alone.
# Version 13 excludes from a cutover an own acceptance used in a native frame of an earlier tenure (SD-254, 7b-iv);
# on /4 an ACCEPT is answered only by an acceptance that counts for the (prospective) tenure, as ACC reads it.
# Version 14 confines that /4 answer filter to passing acceptances: a standing adverse acceptance still answers an ACCEPT
# on its exact triple across tenures (Manual §1.6, §5.10 (c), §10.3; 7b-iv repair B1).
# Version 15 reads, on /4, a frame record's "was current when admitted" in its own frame at its position, so a frame
# acceptance answering an ACCEPT that later loses currency derives REVALIDATE (Manual §10.2, §10.3; F-REVAL-1).
# Version 16 compares, on /4, a transformation review's judged content with what the integrated state gives the same
# work by content and containment under one structure, and reads its coverage in the state it is admitted in
# (Manual §1.5, §5.10 (b); SD-268 (a), (c); SC-F-REBASE-REVIEW-1).
# Version 17 adds, on /4, the comparison of an ordinary integration's recorded deltas with its held carrier's
# final Y, stopping the fold (Undecidable) where they differ (SD-264, F-7BII-R1-ORDINARY-DELTA); /1 to /3 only report
# it (carrier_deltas). /16 named each of SD-268 and SD-264 on its own branch; the merge of both is /17.
# Version 18 ends, on /4, a pending candidate whose judged content moved (I1 end 9, "judged content moved": the support
# check fails at an admitted head), so its item takes the next iteration (SD-268 (b), SD-274; the integration design
# revision 17).
# Version 18 reads, on /4, a plan's own cutover mode through the one shared write-scope predicate (candidate ends,
# conformance), derives a plan's ACCEPT in its own cutover frame, and qualifies no plan ACCEPTANCE without an explicit
# [domains.plan] acceptors list (SD-260, SD-273; batch 14 S-39/S-40; 7b-i-R13).
# Version 19 is versions 18 merged: I1 end 9 (SD-274) and 7b-i-R13 (SD-273), each /18 on its own branch.
# Version 20 binds schema-2 READ activation and the every-result typed source duty.
# Version 21 adds the finite S3 source, witnessed coverage and target-local dispositions (7b0 slice 2a).
# Version 22 binds recovery to current availability and retains the typed observation series.
# Version 25 classifies, on /4, a recorded human author of the judged content as never independent, the
# non-authorship attestation admitting a human only where authorship is unknown (SD-287, Q37 option A), and projects
# /1 artifact rows by reference (C1 option A, SD-285); /1 to /3 keep their classification (SD-229, SD-267).
# Version 26 ends, on /4, the whole item's pending candidate at an admitted, counted, lint-valid whole-item PARTITION
# (I1 end 10, "execution partitioned", read after end 4 and before end 9, under a live freeze too): at the partition's
# admission, or at a later whole result's own admission while one is in force (SD-282; the integration design
# revision 19).
# Version 27 reads a coverage witness only from an obligation bound to the exact subject triple (SD-289).
# Version 28 shows a loss record's trusted human keys by id in a /1 gate core (detailing §12.5; SD-285's detector is unchanged).
# Version 30 pins the missing-record stakeholder grammar and adoption/removal permissions.
# Version 31 applies amendment A19 (SD-297) on activated schema-2 /4: a LEGACY subject's validity reads no gate, an
# applicable item's gates on a LEGACY subject are derived and decidable, and an item's gate term omits plan,
# manifest, policy, unclassified and external subjects.
# Version 32 derives REREVIEW on ssds-rules/4 at any schema (A13's revision 11 row 2 (b), A20's second form, under
# the G2 register's S-45 precedence over row 2 (a)); /1 to /3 derive as before, so their checkpoints are only
# re-keyed.
# Version 33 routes, on ssds-rules/4, the acceptance of a D3 or D4 subject in a candidate's frame by its revision's
# authors, the candidate's makers included, so a fresh agent may be eligible there (F-L9G4-2, SD-323). A subject the
# frame promotes, restores or newly declares keeps the admitted reading.
# Version 34 routes item-level reviews and their recovery on /4 by open parts and reviewability (A22).
# /35 applies witnessed /4 work-review coverage to support and its dependencies.
# /36 checks deletion continuity and an item review’s original admission witness.
# /37 isolates admitted lineage from pending frames during coverage checks.
# /38 reads predecessor relations in the exact tree evaluated by the work-review guard.
# /39 enforces manifest word types and a specification's exact-number size bound (SD-416). Ledgers already holding
# files outside those rules read them as refused from this version on.
DERIVATION_VERSION = "ssds-derivation/39"


class CheckpointInvalid(ValueError):
    """A derivation checkpoint whose key does not recompute from the ledger, or whose body digest does not match.

    The body digest detects accidental corruption only; it does not authenticate the cached fold. A
    checkpoint is private cache: on any doubt, discard it and derive from genesis (catalogue §21.6).
    """


class History:
    """S0 facts at every position of the readable prefix of one chain.

    ``checkpoint`` resumes the fold from a verified derivation checkpoint
    (:meth:`checkpoint`) instead of replaying from genesis; the result equals
    the from-scratch fold (catalogue §5.9).
    """

    def __init__(self, chain: Chain, trees: TreeSource, checkpoint: bytes | None = None,
                 ancestry: Callable[[str, str], bool | None] | None = None,
                 parents: Callable[[str], tuple[str, ...] | None] | None = None) -> None:
        if chain.genesis is None:
            raise ValueError("derivation needs a readable genesis")
        self.chain = chain
        self.trees = trees
        #: ``is_ancestor(a, b)`` over the commit graph, which publication classification reads (§22.2; step 6d);
        #: without it, a publication that is not ``obs`` itself is UNKNOWN
        self.ancestry = ancestry
        #: ``parents(commit)`` over the product repository (gate-lift plan §4.6, L4a): the filter of
        #: ``REF_REBASE_IDENTITY`` and the entry's readback (the integration design I5); without it, or where it
        #: answers ``None``, those compute the spec for every submitted transformation, never deciding by parents
        self.parents = parents
        self.last = chain.readable_through
        genesis = chain.genesis["fields"]
        self.ledger_id = chain.ledger_id
        self.manifest_path = genesis["manifest_path"]
        self.policy_path = genesis["policy_path"]
        self._heads: list[str] = []
        self._sigmas: list[dict[tuple[str, str], Any]] = []
        self._modes: list[dict[str, dict[str, Any]]] = []
        self._rulesets: list[dict[str, Any]] = []
        self.integrations: dict[int, Integration] = {}
        self.records: dict[str, RecordFact] = {}
        self.boundaries: list[int] = []
        self.objects: dict[str, bytes] = {}
        #: the latest pending admission effect ``(B_n, C_n)`` after each position, the one equivalence question
        #: ``publication.accepts`` reads (gate-lift plan §4.9, R100): None where there is none, the latest effect is a
        #: fence's, or a later entry carrying ``obs`` reconciled it
        self._pendings: list[tuple[str, str] | None] = []
        #: ``(k, why)`` when entry ``k``'s equivalence question cannot be decided (R100): the fold stops there, and
        #: every head and view at or after ``k`` raises ``Undecidable``, while a view before ``k`` is derived as the
        #: prefix through it is (§5.8: a historical view is ``derive(L_m)``; review of 741da124, K2)
        self.undecided: tuple[int, str] | None = None
        if checkpoint is None:
            head = genesis["baseline_commit"]
            sigma = decl_from_json(genesis["structure"])
            mode = {s: dict(m) for s, m in genesis["modes"].items()}
            ruleset = dict(chain.genesis["ruleset"])
            first = 0
        else:
            head, sigma, mode, ruleset = self._resume(checkpoint)
            first = len(self._heads)
        from .publication import Undecidable

        for entry in chain.entries[first: self.last + 1]:
            try:
                head, sigma, mode, ruleset = self._fold(entry, head, sigma, mode, ruleset)
            except Undecidable as why:
                self.undecided = (entry.position, str(why))
                break

    def _folded(self, position: int) -> int:
        """``position``, once the fold has decided it: at or after an undecidable entry, raise (R100)."""

        if self.undecided is not None and position >= self.undecided[0]:
            from .publication import Undecidable

            raise Undecidable(self.undecided[1])
        return position

    def _fold(self, entry, head, sigma, mode, ruleset):
        body = entry.entry
        record = entry.lifecycle
        next_ruleset = _adopted(record["fields"]) if record and record["kind"] == "RULESET_ADOPTION" else ruleset
        problem = _entry_system_problem(entry, ruleset["system"], next_ruleset["system"])
        if problem is None and record and record["kind"] == "MODE_TRANSITION" and ruleset["system"] in JOINT_FIXTURE_SYSTEMS:
            from .legacy_release import subject_release_problems
            from .mode_moves import signed_mode_approval, subject_mode_problems, transition_problems
            from .state import State
            from .support import Support

            before = Support(State(self, entry.position - 1))
            unit = "unit" in record["fields"]
            if is_rollback(record["fields"]):
                from .rollback import transition_problems as rollback_problems

                problems = rollback_problems(before, record)  # 7b-iii-R8: validated on k-1, the writer's owner
            elif is_subject_cutover(record["fields"]):
                from .cutover import transition_problems as cutover_problems

                problems = cutover_problems(before, record)
            elif unit:
                problems = transition_problems(before, record)
            else:
                problems = subject_mode_problems(record["fields"], before.s) or subject_release_problems(before, record)
            if problems:
                form = "unit" if unit else "subject"
                problem = f"unsupported {form} mode transition at position {entry.position}: {problems[0]}"
            elif not signed_mode_approval(self, entry):
                problem = f"mode transition lacks its verifying human approval at position {entry.position}"
        cutover_modes = {}
        if problem is None and ruleset["system"] == CUTOVER_RULESET and body["entry_kind"] == "ADMISSION" \
                and body["admission"]["decision"] == "ACCEPT":
            from .unit_cutover import integration_effect as unit_effect

            unit_effect(self, entry.position, body["admission"])
            from .rollback import integration_effect as exit_effect

            exit_effect(self, entry.position, body["admission"])
            if body["admission"].get("integrates"):
                from .cutover import integration_effect

                cutover_modes = integration_effect(self, entry.position, body["admission"])
        if problem is not None:
            from .publication import Undecidable

            raise Undecidable(problem)
        if entry.position > 0:
            head = fold_head(body, head, self._pendings[-1] if self._pendings else None, self, entry.position)
            kind = body["entry_kind"]
            if kind == "ADMISSION":
                admission = body["admission"]
                if admission["decision"] == "ACCEPT":
                    if admission["adopted_deltas"]:
                        prior = sigma
                        sigma = dict(sigma)
                        for delta in admission["adopted_deltas"]:
                            key = tuple(delta["key"])
                            value = value_from_json(key[1], delta["value"])
                            if value is None:
                                sigma.pop(key, None)  # type: ignore[arg-type]
                            else:
                                sigma[key] = value  # type: ignore[index]
                        if ruleset["system"] in MODE_INHERITANCE_SYSTEMS:
                            mode = self._fold_modes(entry.position, admission["admitted_commit"], prior, sigma, mode)
                    # an integration whenever the entry says so, an empty transformation (C = B) included, so it
                    # agrees with its trial (plan step 6e; plan check of 0d92c731), or when it has an effect; a
                    # records-only admission based on an equivalent publication is none (gate-lift plan R100, p1)
                    if admission.get("integrates") or admission["admitted_commit"] != admission["base_commit"]:
                        self.integrations[entry.position] = Integration(
                            entry.position, admission.get("integrates"), admission["base_commit"],
                            admission["admitted_commit"])
            elif kind == "LIFECYCLE":
                record = body["lifecycle"]
                fields = record["fields"]
                if record["kind"] == "MODE_TRANSITION" and "subject" in fields and "mode" in fields:
                    mode = dict(mode)
                    mode[fields["subject"]] = dict(fields["mode"])
                elif record["kind"] == "MODE_TRANSITION" and is_subject_rollback(fields):
                    # 7b-iii-R3: exactly once at its own lifecycle k, validated above on k-1; parts share it, and no
                    # tree, structure, integration or publication changes (no baseline checkout)
                    mode = dict(mode)
                    mode[fields["subject"]] = dict(fields["to"])
                elif record["kind"] == "LEDGER_LOSS":
                    self.boundaries.append(entry.position)
        if cutover_modes:
            mode = {**mode, **cutover_modes}  # never mutate a historical mode table
        self.objects.update(entry.objects)
        # A /3 lifecycle proof reads the partial fold. Recompute its record/integration indexes
        # after the remaining entries have been folded.
        if ruleset["system"] in JOINT_FIXTURE_SYSTEMS:
            for cache in ("_submitted", "declared_rebases", "_readback_fold", "_producing_results"):
                self.__dict__.pop(cache, None)
        carried = list(body["records"]) + ([body["lifecycle"]] if body["lifecycle"] else [])
        for record in carried:
            self.records.setdefault(record["id"], RecordFact(record, entry.position, body["entry_kind"]))
        self._heads.append(head)
        self._sigmas.append(sigma)
        self._modes.append(mode)
        self._rulesets.append(next_ruleset)
        self._pendings.append(_pending_after(body, self._pendings[-1] if self._pendings else None))
        return head, sigma, mode, next_ruleset

    def _fold_modes(self, position: int, commit: str, prior: Mapping[tuple[str, str], Any],
                    sigma: Mapping[tuple[str, str], Any],
                    modes: Mapping[str, dict[str, Any]]) -> dict[str, dict[str, Any]]:
        from .publication import Undecidable

        try:
            tree = self.trees(commit)
        except Exception as exc:  # the composed reader cannot supply evidence, as in publication.equivalent
            raise Undecidable(f"the admitted effect tree at position {position} cannot be read: {commit}") from exc
        before = TreeView(tree, Structure(prior), self.manifest_path)
        after = TreeView(tree, Structure(sigma), self.manifest_path)
        added = initial_modes(before, after, modes, self.former_subjects(position - 1))
        carried = {subject: value for subject, value in modes.items() if subject == "*"
                   or (subject in after.structure.units and after.structure.units[subject].subject)}
        for subject, decision in added.items():
            if decision.value is None or decision.legacy_carveout:
                raise Undecidable(f"no admitted initial governance mode for {subject} at position {position}")
            carried[subject] = dict(decision.value)
        return carried

    def expectation(self, position: int) -> tuple[str, tuple[str, str] | None]:
        """``(E, the latest pending admission effect)`` after ``position``: what ``publication.accepts`` reads of the
        next entry's observation (R100)."""

        return self._heads[self._folded(position)], self._pendings[position]

    # -- derivation checkpoints (§5.9) ------------------------------------------------------------

    def checkpoint_key(self, position: int) -> dict[str, Any]:
        """``(ledger position, entry digest, ruleset including its analyzer set, schema, system version)``."""

        return {"ledger": self.ledger_id, "position": position, "entry": self.chain.entries[position].digest,
                "ruleset": dict(_ruleset_at(self.chain, position)), "schema": self.schema(position),
                "system": DERIVATION_VERSION}

    def schema(self, position: int) -> int:
        from ssds.ledger.read import active_schema
        return active_schema(self.chain.entries, position)

    def checkpoint(self, position: int) -> bytes:
        """The complete S0 fold through ``position``, keyed; it carries no currentness."""

        if not 0 <= position <= self.last:
            raise ValueError("position outside the readable prefix")
        self._folded(position)
        tables: dict[str, list[Any]] = {"sigma": [], "mode": [], "ruleset": []}
        index: dict[str, dict[int, int]] = {name: {} for name in tables}

        def ref(name: str, value: Any, encoded: Any) -> int:
            if id(value) not in index[name]:
                index[name][id(value)] = len(tables[name])
                tables[name].append(encoded)
            return index[name][id(value)]

        positions = [[self._heads[k], ref("sigma", self._sigmas[k], decl_to_json(self._sigmas[k])),
                      ref("mode", self._modes[k], self._modes[k]), ref("ruleset", self._rulesets[k], self._rulesets[k])]
                     for k in range(position + 1)]
        body = {
            "positions": positions, **tables,
            "integrations": [[i.position, i.transformation, i.base, i.admitted]
                             for i in self.integrations.values() if i.position <= position],
            "boundaries": [b for b in self.boundaries if b <= position],
            "records": sorted([rid, f.position] for rid, f in self.records.items() if f.position <= position),
        }
        payload = {"key": self.checkpoint_key(position), "body": body, "digest": _digest(body)}
        return json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")

    def _resume(self, data: bytes):
        try:
            payload = json.loads(data)
            key, body = payload["key"], payload["body"]
            position = key["position"]
        except (ValueError, KeyError, TypeError) as error:
            raise CheckpointInvalid(f"unreadable checkpoint: {error}") from None
        if not isinstance(position, int) or not 0 <= position <= self.last \
                or key != self.checkpoint_key(position) or payload.get("digest") != _digest(body):
            raise CheckpointInvalid("checkpoint key does not recompute from the ledger")
        sigmas = [decl_from_json(raw) for raw in body["sigma"]]
        modes = [{s: dict(m) for s, m in raw.items()} for raw in body["mode"]]
        rulesets = [dict(raw) for raw in body["ruleset"]]
        if any(ruleset.get("system") not in SUPPORTED_SYSTEMS for ruleset in rulesets):
            raise CheckpointInvalid("checkpoint includes an unsupported system ruleset")
        # /4 is selected at signed fixture genesis only, never by a cache body. Valid
        # /4 histories cannot adopt another system (R1); preserve older cache readers.
        cutover_genesis = self.chain.genesis["ruleset"]["system"] == CUTOVER_RULESET
        if any((ruleset.get("system") == CUTOVER_RULESET) != cutover_genesis for ruleset in rulesets):
            raise CheckpointInvalid("checkpoint cutover activation disagrees with ledger genesis")
        for head, si, mi, ri in body["positions"]:
            self._heads.append(head)
            self._sigmas.append(sigmas[si])
            self._modes.append(modes[mi])
            self._rulesets.append(rulesets[ri])
        if len(self._heads) != position + 1:
            raise CheckpointInvalid("checkpoint body does not cover its position")
        pending = None  # a fact of the chain alone, recomputed rather than carried (R100)
        for entry in self.chain.entries[: position + 1]:
            pending = _pending_after(entry.entry, pending)
            self._pendings.append(pending)
        for k, transformation, base, admitted in body["integrations"]:
            self.integrations[k] = Integration(k, transformation, base, admitted)
        self.boundaries = list(body["boundaries"])
        wanted = {rid: k for rid, k in body["records"]}
        for entry in self.chain.entries[: position + 1]:
            self.objects.update(entry.objects)
            carried = list(entry.records) + ([entry.lifecycle] if entry.lifecycle else [])
            for record in carried:
                if wanted.get(record["id"]) == entry.position:
                    self.records.setdefault(record["id"], RecordFact(record, entry.position, entry.entry["entry_kind"]))
        if len(self.records) != len(wanted):
            raise CheckpointInvalid("checkpoint names records the ledger does not carry there")
        return self._heads[-1], self._sigmas[-1], self._modes[-1], self._rulesets[-1]

    def head(self, position: int) -> str:
        return self._heads[self._folded(position)]

    def sigma(self, position: int) -> Mapping[tuple[str, str], Any]:
        return self._sigmas[self._folded(position)]

    def former_subjects(self, position: int) -> frozenset[str]:
        """Every unit that was an effective subject at some position before ``position``: folded once per history,
        so a restoration is read in constant time (review 23b487a)."""

        self._folded(position)
        cache = self.__dict__.setdefault("_former_subjects", [frozenset()])
        while len(cache) <= position:
            k = len(cache) - 1
            cache.append(cache[k] | {u for u, unit in Structure(dict(self.sigma(k))).units.items() if unit.subject})
        return cache[position]

    def modes(self, position: int) -> Mapping[str, Mapping[str, Any]]:
        return self._modes[self._folded(position)]

    def ruleset(self, position: int) -> Mapping[str, Any]:
        return self._rulesets[self._folded(position)]

    def tree(self, position: int) -> Tree:
        return self.trees(self.head(position))

    @lru_cache(maxsize=4)  # noqa: B019 - one History per derivation; keyed by its inputs; 4 views (Phase G GR56)
    def _view(self, head: str, sigma_index: int) -> TreeView:
        return TreeView(self.trees(head), Structure(self._sigmas[sigma_index]), self.manifest_path)

    def view(self, position: int) -> TreeView:
        """``T_k`` under ``Σ_k``; memoized by (head, structure)."""

        return self._view(self.head(position), self._first_sigma(position))

    def _first_sigma(self, position: int) -> int:
        sigma = self._sigmas[position]
        index = position
        while index > 0 and self._sigmas[index - 1] is sigma:
            index -= 1
        return index

    @cached_property
    def positions(self) -> range:
        return range(self.last + 1)

    def produced(self, unit: str, rev: str, position: int) -> tuple[tuple[int, frozenset[str]], ...]:
        """Each position at or before ``position`` at which an admitted view changed ``unit`` to ``rev``, with the
        actors whose record produced it there (``UNKNOWN`` when unrecorded): the one fold of authorship over the
        prefix (§5.10 (b)), from which the authors as of any position are read. Folded once per history, only as far
        as asked, so a view never reads a later position's tree or readback (review of 741da124, K2)."""

        fold = self.__dict__.setdefault("_production_fold", {"out": {}, "previous": None, "next": 0})
        unknown = frozenset({"UNKNOWN"})
        while fold["next"] <= position:
            k = fold["next"]
            current, previous = self.view(k), fold["previous"]
            if previous is not current:
                integration = self.integrations.get(k)
                makers = unknown
                collected = {}
                if integration is not None and integration.transformation:
                    makers = frozenset(self.makers(integration.transformation, k)) or unknown
                    collected = self._collected_authors(k, integration)
                for unit_ in current.structure.units:
                    rev_ = current.rev(unit_)
                    before = previous.rev(unit_) if previous is not None and unit_ in previous.structure.units \
                        else None
                    if before != rev_:
                        actors = makers.union(*(collected[span.path] for span in current.regions.get(unit_) or ()
                                                if span.path in collected))
                        fold["out"].setdefault((unit_, rev_), []).append((k, actors))
            fold["previous"], fold["next"] = current, k + 1
        return tuple(p for p in fold["out"].get((unit, rev), ()) if p[0] <= position)

    def _collected_authors(self, position: int, integration: Integration) -> dict[str, frozenset[str]]:
        if position <= 0 or self.ruleset(position - 1)["system"] not in JOINT_FIXTURE_SYSTEMS:
            return {}
        from .offers import blobs_given, offered_content_check
        from .state import State
        from .support import Support

        held = State(self, position - 1)
        if not held.of_kind("INTAKE_OFFER"):
            return {}
        state = State(self, position)
        final = integration.transformation
        original = self.rebased(final, position) or final
        result = next((state.record(rid) for rid in state.of_kind("TASK_RESULT")
                       if state.record(rid)["target"].get("transformation") == original
                       and submits(state.record(rid)["target"])), None)
        if result is None:
            return {}
        paths = blobs_given(self.trees(integration.base), self.trees(integration.admitted))
        shared = offered_content_check(Support(held), result, paths).shared
        return {path: actors | shared.own_lineage.get(path, frozenset()) for path, actors in shared.own_authors.items()}

    @cached_property
    def _producing_results(self) -> dict[str, tuple[int, list[str]]]:
        out: dict[str, tuple[int, list[str]]] = {}
        for fact in sorted(self.records.values(), key=lambda f: f.position):
            record = fact.record
            transformation = record["target"]["transformation"] if record["kind"] == "TASK_RESULT" \
                and submits(record["target"]) else None  # only §7.1's submitting result authors X (review 64a0330)
            if transformation and transformation not in out:
                binding = record["binding"] or {}
                out[transformation] = (fact.position, list(binding.get("lineage") or [record["actor"]]))
        return out

    @cached_property
    def declared_rebases(self) -> dict[str, tuple[str, str, str, tuple, int]]:
        """``id(X')`` -> ``(id(X), B', C', A', position)`` for every rebase ``X'`` an admitted frame record declares
        (catalogue §8.3 step 2, SD-69's ``rebases``; gate-lift plan §4.6, L4b): the first declaration, which Admission
        checked against ``icommit(X, B')``."""

        out: dict[str, tuple[str, str, str, tuple, int]] = {}
        for fact in sorted(self.records.values(), key=lambda f: f.position):
            frame = fact.record.get("frame")
            if isinstance(frame, Mapping) and isinstance(frame.get("rebases"), str):
                adopts = tuple((tuple(a["key"]), a["value"]) for a in frame.get("adopts") or [])
                out.setdefault(frame["transformation"],
                               (frame["rebases"], frame["base"], frame["candidate"], adopts, fact.position))
        return out

    def rebase(self, transformation: str, position: int) -> tuple[str, str, str, tuple, int] | None:
        """``(id(X), B', C', A', k)`` when ``transformation`` is a rebase ``X'`` first registered at ``k <= position``:
        the earliest of its first declaration by a frame record (:attr:`declared_rebases`) and its readback from an
        integration entry (the integration design I5, I8; gate-lift plan §4.9, R97). A later declaration never masks
        an earlier readback (review of 741da124, K1). ``X'`` is in ``X``'s enactment (§5.2). Only the entries at or
        before ``position`` are read back."""

        found = [f for f in (self.declared_rebases.get(transformation),
                             self._readback_through(position)["read"].get(transformation))
                 if f is not None and f[4] <= position]
        return min(found, key=lambda f: f[4]) if found else None

    def rebases_through(self, position: int) -> dict[str, tuple[str, str, str, tuple, int]]:
        """Every rebase ``X'`` registered at or before ``position`` (:meth:`rebase`)."""

        names = set(self.declared_rebases) | set(self._readback_through(position)["read"])
        return {t: found for t in sorted(names) if (found := self.rebase(t, position)) is not None}

    @property
    def rebases(self) -> dict[str, tuple[str, str, str, tuple, int]]:
        """:meth:`rebases_through` the last readable position."""

        return self.rebases_through(self.last)

    def corrupt_through(self, position: int) -> tuple[int, ...]:
        """The accepted integration entries at or before ``position`` R97 cannot match (§5.7; gate-lift plan R116): a
        forged ``integrates`` no submission's spec yields, or an entry naming a submitted ``X`` or a declared ``X'``
        whose ``admitted_commit`` is not that spec's ``C_n``. ``Publication.violations`` lists the other corrupt
        entries. Reads no entry after ``position`` (review of 741da124, K2)."""

        return tuple(k for k in self._readback_through(position)["corrupt"] if k <= position)

    @property
    def corrupt(self) -> tuple[int, ...]:
        """:meth:`corrupt_through` the last readable position."""

        return self.corrupt_through(self.last)

    @cached_property
    def _submitted(self) -> dict[str, tuple[Any, int]]:
        """``id(X)`` -> ``(X, the position of its first submitting result)``, an S0 fact (§7.1)."""

        out: dict[str, tuple[Any, int]] = {}
        for fact in sorted(self.records.values(), key=lambda f: f.position):
            target = fact.record.get("target")
            if fact.record["kind"] == "TASK_RESULT" and submits(target) and target["transformation"] not in out:
                out[target["transformation"]] = (_Submitted(target), fact.position)
        return out

    def _readback_through(self, position: int) -> dict[str, Any]:
        """R97's readback of every accepted integration naming a transformation at or before ``position``, in position
        order, memoised per history and extended only as far as asked (review of 741da124, K2): ``{"read": the
        rebases read back, "corrupt": the corrupt positions}``. An entry whose read raises is retried by the next
        call that reaches it; a view before it is unaffected.

        * **A submitted ``X``** (admitted at or before ``n``) is the empty or unmoved branch: ``admitted_commit`` must
          be ``icommit(X, base_commit)``'s commit.
        * **A declared ``X'``** (declared at or before ``n``, of a submitted ``X``): the same, for ``X``.
        * **Otherwise** ``X`` is the submission, admitted at or before ``n`` and not yet integrated, whose
          ``icommit(X, base_commit)`` is the merge branch with ``C' = admitted_commit`` and ``id(B', C', A) =
          integrates`` (``icommit.is_rebase_of``). With readable parents of ``C'`` only the submissions whose ``C`` is
          the parent beside ``base_commit`` are computed (I5's filter to ``[B', C]``); with unreadable or absent
          parents every one is (the fallback). The spec's equality decides either way. ``X'`` is registered with
          ``rebases = id(X)`` at ``n``.

        No match, or a mismatch, registers nothing and the entry is corrupt. A tree that cannot be read raises, as
        every other tree read does: it is never "no match". The cost is one ``merge3`` per searched submission per
        merge-branch entry (stated for L10). Not in a checkpoint body: recomputed after a resume (R100)."""

        self._folded(position)  # nothing is concluded at or after an undecidable entry (R100)
        fold = self.__dict__.get("_readback_fold")
        if fold is None:
            fold = self.__dict__["_readback_fold"] = {"read": {}, "corrupt": [], "integrated": set(), "next": 0,
                                                       "order": sorted(self.integrations)}
        read: dict[str, tuple[str, str, str, tuple, int]] = fold["read"]
        corrupt: list[int] = fold["corrupt"]
        integrated: set[str] = fold["integrated"]
        submitted = self._submitted
        declared = self.declared_rebases
        while fold["next"] < len(fold["order"]) and fold["order"][fold["next"]] <= position:
            n = fold["order"][fold["next"]]
            self._read_back(n, read, corrupt, integrated, submitted, declared)
            fold["next"] += 1
        return fold

    def _read_back(self, n: int, read: dict, corrupt: list, integrated: set, submitted: dict, declared: dict) -> None:
        """One step of :meth:`_readback_through`: the integration at ``n``. A tree that cannot be read raises before
        anything is recorded."""

        from ssds.ledger.read import transformation_id

        from .icommit import icommit_spec, is_rebase_of

        integration = self.integrations[n]
        named = integration.transformation
        if not named:
            # an accepted admission with an effect that names no transformation: an integration's entry always names
            # id(Y) (I8; gate-lift plan R107, L7b's routed finding (2)), so no submission's spec yields it (R97, R116)
            corrupt.append(n)
            return
        original = None
        rebase = None  # (B', C') a declared or read-back X' fixes
        if named in submitted and submitted[named][1] <= n:
            original = named
        elif named in declared and declared[named][4] <= n:
            original = declared[named][0]
            rebase = declared[named][1:3]
            if original not in submitted or submitted[original][1] > n:
                corrupt.append(n)  # a declared X' of no X submitted by n: no spec names its C_n
                return
        elif named in read:
            original = read[named][0]
            rebase = read[named][1:3]
        if original is not None:
            x = submitted[original][0]
            spec = icommit_spec(x, integration.base, self.trees, self.manifest_path, self.ledger_id)
            # ``integrates = id(Y)`` (I5, I8; R107; L7b's routed finding (1)): ``id(X)`` only on the empty and unmoved
            # branches, so an entry naming ``X`` on the merge branch is corrupt; ``id(X')`` only on the merge branch,
            # at the ``B'`` and ``C'`` that ``X'`` fixes, so one at another base is corrupt
            if spec is None or spec.commit != integration.admitted or spec.rebase != (rebase is not None) \
                    or rebase is not None and rebase != (integration.base, integration.admitted):
                corrupt.append(n)
            else:
                integrated.add(original)
            return
        parents = self.parents(integration.admitted) if self.parents is not None else None
        pool = [x for x, k in submitted.values() if k <= n and x.id not in integrated]
        if parents is not None:  # I5's filter: only a C beside the base among C''s parents can match
            pool = [x for x in pool if parents == (integration.base, x.candidate)]
        for x in pool:
            if transformation_id(integration.base, integration.admitted, x.raw_adopts) != named:
                continue
            y = _Submitted({"transformation": named, "base": integration.base, "candidate": integration.admitted,
                            "adopts": x.raw_adopts})
            if is_rebase_of(y, x, self.trees, self.manifest_path, self.ledger_id, unreadable="raise"):
                read[named] = (x.id, integration.base, integration.admitted, x.adopts, n)
                integrated.add(x.id)
                return
        corrupt.append(n)

    def rebased(self, transformation: str, position: int) -> str | None:
        """``id(X)`` when ``transformation`` is a rebase ``X'`` declared at or before ``position``, else ``None``."""

        found = self.rebase(transformation, position)
        return found[0] if found is not None else None

    def makers(self, transformation: str, position: int) -> list[str]:
        """The lineage of the first task result, admitted at or before ``position``, producing a transformation; a
        rebase ``X'``'s are ``X``'s (L4b: its makers are the producing task's, §5.2)."""

        transformation = self.rebased(transformation, position) or transformation
        found = self._producing_results.get(transformation)
        return list(found[1]) if found is not None and found[0] <= position else []

    def authors(self, unit: str, rev: str, position: int) -> frozenset[str]:
        """Every actor whose record, admitted at or before ``position``, produced ``(unit, rev)``; else UNKNOWN."""

        out: set[str] = set()
        for _, makers in self.produced(unit, rev, position):
            out |= makers
        return frozenset(out) or frozenset({"UNKNOWN"})

    def mode(self, position: int, subject: str) -> Mapping[str, Any]:
        """The subject's admitted governance mode, using the ledger default when no assignment exists."""

        return admitted_mode(self.modes(position), subject)


def fold_head(body: Mapping[str, Any], head: str | None, pending: tuple[str, str] | None, graph: Any,
              position: int | None = None) -> str | None:
    """The expected head after one entry, the fold's one owner (``History`` and ``Admission.expected_head`` read it;
    gate-lift plan §4.9, R100): a genesis's baseline; else "``E`` becomes ``obs``" (§22.2) first, then an accepted
    admission's admitted commit, or an absorption's observed head (or its fence commit).

    The guard: an entry other than an absorption whose ``obs`` is non-null and differs from ``head`` moves the head to
    ``obs`` before it is applied only when ``publication.decide`` says yes with ``pending``, the latest pending
    admission effect, and ``graph``'s ancestry and trees. On a definite no the head is unchanged, whatever the entry's
    kind, an ``ACCEPT`` included (records-only or with an effect): the entry moves nothing and is corrupt
    (``Publication.violations``; R116). Where it cannot say, this raises ``Undecidable``, never concluding."""

    kind = body.get("entry_kind")
    if kind == "LIFECYCLE" and (body.get("lifecycle") or {}).get("kind") == "GENESIS":
        return body["lifecycle"]["fields"]["baseline_commit"]
    obs = body.get("obs")
    if obs is not None and obs != head and kind != "ABSORPTION":
        from .publication import Undecidable, decide

        answer = decide(graph, obs, head, pending)
        if answer is None:
            raise Undecidable(f"entry {position}: whether obs {obs} is an equivalent publication of the latest pending "
                              f"admission effect cannot be decided (§22.2; R100)")
        if not answer:
            return head  # a definite no: the head stays where it was (R100), for every entry kind
        head = obs
    if kind == "ADMISSION" and body["admission"]["decision"] == "ACCEPT":
        head = body["admission"]["admitted_commit"]
    elif kind == "ABSORPTION":
        fence = body["absorption"]["fence"]
        head = fence["fence_commit"] if fence else body["obs"]
    return head


def expected_head(bodies: Any, trees: TreeSource | None = None,
                  ancestry: Callable[[str, str], bool | None] | None = None) -> str | None:
    """The integration head the last of ``bodies`` (entry bodies, genesis first) left, by :func:`fold_head`: what
    ``History.head`` folds, without building a history. With no graph reader an equivalence question raises."""

    graph = _Graph(trees, ancestry)
    head, pending = None, None
    for position, body in enumerate(bodies):
        head = fold_head(body, head, pending, graph, position)
        pending = _pending_after(body, pending)
    return head


class _Graph:
    """The two readers ``publication.decide`` reads, outside a history."""

    def __init__(self, trees: TreeSource | None, ancestry: Callable[[str, str], bool | None] | None) -> None:
        self.ancestry = ancestry
        self.trees = trees if trees is not None else _no_trees


def _no_trees(commit: str) -> Tree:
    raise LookupError(f"no tree reader: {commit} cannot be read")


class _Submitted:
    """A submitted transformation as its first submitting result fixed it: ``id``, ``base``, ``candidate`` and
    ``adopts`` as :class:`~ssds.derivation.frames.Transformation` reads them, and the result's own ``adopts``
    elements, which ``id`` hashes (§7.1)."""

    def __init__(self, target: Mapping[str, Any]) -> None:
        self.id = target["transformation"]
        self.base = target["base"]
        self.candidate = target["candidate"]
        self.raw_adopts = list(target.get("adopts") or [])
        self.adopts = tuple((tuple(a["key"]), a["value"]) for a in self.raw_adopts)


def _pending_after(body: Mapping[str, Any], pending: tuple[str, str] | None) -> tuple[str, str] | None:
    """The latest pending admission effect after an entry (R100, R101's "latest pending"): an entry carrying ``obs``
    reconciles the one before it; an accepted admission with ``C_n ≠ B_n`` is the new one. A fence effect and a
    records-only admission have none (I9); a null-``obs`` recovery entry leaves it pending (§22.1)."""

    if body.get("obs") is not None:
        pending = None
    admission = body.get("admission") if body.get("entry_kind") == "ADMISSION" else None
    if admission and admission.get("decision") == "ACCEPT" \
            and admission.get("admitted_commit") != admission.get("base_commit"):
        pending = (admission["base_commit"], admission["admitted_commit"])
    return pending


#: The lifecycle kinds after genesis that state a repository list (Manual §19.9 as amended; A11 §4.7): a
#: ``REPOSITORY_IDENTITY`` replaces the list in force from its position, and a ``PROJECT_FORK`` states the fork's own.
REPOSITORY_LIST_KINDS = frozenset({"REPOSITORY_IDENTITY", "PROJECT_FORK"})


def repository_lists(chain: Chain, position: int) -> list[tuple[int, str, tuple[str, ...]]]:
    """Every repository list the ledger declares at or before ``position``, in order, as ``(position, kind, list)``:
    genesis's when it states one, then each ``REPOSITORY_IDENTITY`` and ``PROJECT_FORK`` (gate-lift plan R168),
    read from lifecycle entries alone and only through the readable prefix. Admission's fork disjointness (R167) and
    :func:`repositories_at` read it."""

    out: list[tuple[int, str, tuple[str, ...]]] = []
    genesis = chain.genesis
    if genesis is not None and "repositories" in (genesis.get("fields") or {}):
        out.append((0, "GENESIS", tuple(genesis["fields"]["repositories"])))
    for entry in chain.entries[1: min(position, chain.readable_through) + 1]:
        record = entry.lifecycle
        if record and record.get("kind") in REPOSITORY_LIST_KINDS:
            out.append((entry.position, record["kind"], tuple(record["fields"]["repositories"])))
    return out


def repositories_at(chain: Chain, position: int) -> tuple[str, ...]:
    """The repository list in force at ``position`` (gate-lift plan R168; A11 §4.7, its model's ``declared``): the
    latest list genesis, a ``REPOSITORY_IDENTITY`` or a ``PROJECT_FORK`` states at or before ``position``, which
    replaces every earlier one and never merges with it; ``()`` when none is declared (an absent genesis member, or a
    fork's ``[]``). A pure reader beside :func:`_ruleset_at`, not folded into :class:`History`, so neither the
    checkpoint body nor ``DERIVATION_VERSION`` changes. Read on this ledger at the state evaluated, and by the
    Dispatcher on a consulted ledger at its qualified head (R169)."""

    lists = repository_lists(chain, position)
    return lists[-1][2] if lists else ()


def forbidden_repositories(lists: list[tuple[int, str, tuple[str, ...]]], position: int) -> set[str]:
    """The locators no list at ``position`` may hold (gate-lift plan R167; A11 §19.9, its model's ``forbidden``):
    every locator of every list declared before the latest ``PROJECT_FORK`` at or before ``position``, the list at
    ``position`` included in ``lists`` when it is that fork; none on a ledger with no fork. ``lists`` is
    :func:`repository_lists`' form."""

    forks = [p for p, kind, _ in lists if kind == "PROJECT_FORK" and p <= position]
    if not forks:
        return set()
    return {locator for p, _, declared in lists if p < forks[-1] for locator in declared}


def _ruleset_at(chain: Chain, position: int) -> Mapping[str, Any]:
    """The ruleset in force at ``position``, recomputed from the ledger's lifecycle entries alone."""

    ruleset = dict(chain.genesis["ruleset"]) if chain.genesis else {}
    if ruleset and (problem := _system_problem(ruleset["system"], ruleset["system"], 0)) is not None:
        raise CheckpointInvalid(problem)
    for entry in chain.entries[1: position + 1]:
        record = entry.lifecycle
        adopted = _adopted(record["fields"]) if record and record["kind"] == "RULESET_ADOPTION" else ruleset
        problem = _entry_system_problem(entry, ruleset["system"], adopted["system"])
        if problem is not None:
            raise CheckpointInvalid(problem)
        ruleset = adopted
    return ruleset


def _entry_system_problem(entry, before: str, after: str) -> str | None:
    position = entry.position
    problem = _system_problem(before, after, position)
    if problem is not None:
        return problem
    lifecycle = entry.lifecycle
    if lifecycle and lifecycle["kind"] == "MODE_TRANSITION":
        if is_rollback(lifecycle["fields"]) and before != CUTOVER_RULESET:
            # 7b-iii-R2: refused before any older fold reads ``fields['mode']``; never an old-system feature
            return f"rollback is unsupported at position {position}"
        if (is_subject_cutover(lifecycle["fields"]) or is_unit_cutover(lifecycle["fields"])) and before != CUTOVER_RULESET:
            form = "unit" if is_unit_cutover(lifecycle["fields"]) else "subject"
            return f"{form} cutover is unsupported at position {position}"
        if before == CUTOVER_RULESET and "mode" in lifecycle["fields"] and \
                lifecycle["fields"]["mode"]["mode"] == "NATIVE":
            return f"SCHEMA_RECORD: native subject transition needs the cutover form at position {position}"
        if "unit" in lifecycle["fields"] and before not in JOINT_FIXTURE_SYSTEMS:
            return f"unit mode transitions are unsupported at position {position}"
        if "mode" in lifecycle["fields"] and before in JOINT_FIXTURE_SYSTEMS and lifecycle["frame"] != "ADMITTED":
            return f"subject mode transitions require an admitted frame at position {position}"
    if before in JOINT_FIXTURE_SYSTEMS and any(record["kind"] == "MODE_TRANSITION" for record in entry.records):
        return f"mode transitions require a lifecycle entry at position {position}"
    return None


def _system_problem(before: str, after: str, position: int) -> str | None:
    if after not in SUPPORTED_SYSTEMS:
        return f"the system ruleset at position {position} is unsupported: {after}"
    if before != after and JOINT_FIXTURE_SYSTEMS.intersection((before, after)):
        fixture = CUTOVER_RULESET if CUTOVER_RULESET in (before, after) else L8KN_RULESET
        return f"the system ruleset at position {position} cannot change to or from {fixture}"
    return None


def _adopted(fields: Mapping[str, Any]) -> dict[str, Any]:
    """The ruleset an adoption puts in force, with the doctrine pin it names, if any (§16.9, §28)."""

    ruleset = {"system": fields["system"], "policy": fields["policy"], "analyzers": fields["analyzers"]}
    if "doctrine" in fields:
        ruleset["doctrine"] = dict(fields["doctrine"])
    return ruleset


def _digest(body: Any) -> str:
    return "sha256:" + hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()


def manifest_decl(view: TreeView) -> dict[tuple[str, str], Any] | None:
    """``decl(T)`` of the observed tree's manifest; None when it does not parse (every key quarantined)."""

    manifest = view.manifest
    if isinstance(manifest, Manifest):
        return dict(manifest.decl)
    if manifest is None:
        return {}
    return None


__all__ = ["CheckpointInvalid", "DERIVATION_VERSION", "DEFAULT_MANIFEST_PATH", "History", "Integration", "RecordFact",
           "REPOSITORY_LIST_KINDS", "TreeSource", "expected_head", "fold_head", "forbidden_repositories",
           "manifest_decl", "repositories_at", "repository_lists"]
