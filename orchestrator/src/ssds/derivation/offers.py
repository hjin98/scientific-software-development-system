"""Offered content and required review items (Manual §§18.1, 16.5, amendment A11)."""

from __future__ import annotations

import json
from collections import defaultdict
from collections.abc import Mapping, Set
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from ssds.content import Entry, Tree
from ssds.ledger.read import JOINT_FIXTURE_SYSTEMS, SCHEMA_VERSION, is_digest, submits, with_id

from .trust import trust_roots
from .state import record_ruleset

if TYPE_CHECKING:
    from .frames import Frame
    from .support import Support

_ADVERSE_OFFER_OUTCOMES = frozenset({"RECONCILE", "SPLIT", "RETAIN_AS_EVIDENCE", "REJECT"})
COLLECTION_MEDIA = "application/ssds-task-collection+json"


def collection_system(state) -> bool:
    return state.h.ruleset(state.n)["system"] in JOINT_FIXTURE_SYSTEMS


def collection_tree(entries: Mapping[str, tuple[str, bytes]]) -> Tree:
    return Tree({path: Entry(mode, data) for path, (mode, data) in entries.items()})


def collection_record(state, issuer_key: str, task_id: str, result_id: str,
                      commit: str, base: str, digest: str) -> dict:
    rules = record_ruleset(state.h.ruleset(state.n))
    return with_id({
        "kind": "INTAKE_OFFER", "schema": state.h.schema(state.n), "ruleset": rules,
        "actor": "machinery:dispatcher@" + issuer_key, "actor_class": "MACHINERY",
        "frame": "ADMITTED", "target": {"commit": commit, "base": base},
        "basis": [], "outcome": None, "reason": [], "supersedes": [], "binding": None,
        "governs": {"mode": "NATIVE", "ruleset": rules["system"]}, "provenance": {"task": task_id},
        "refs": [{"store": "LEDGER", "digest": digest, "media_type": COLLECTION_MEDIA}],
        "recorded_at": state.record(result_id)["recorded_at"], "fields": {},
    })


def blobs_given(base: Tree, candidate: Tree) -> dict[str, bytes]:
    """The blobs a change gives to paths, using raw Git blob bytes and ignoring file modes."""

    changes = {}
    for path, entry in candidate.items():
        if entry.type == "gitlink":
            continue  # a gitlink names a commit, not a blob
        prior = base.get(path)
        if prior is None or prior.type == "gitlink" or prior.data != entry.data:
            changes[path] = entry.data
    return changes


@dataclass(frozen=True)
class SharedOfferContent:
    matching: Mapping[str, frozenset[str]]
    required_paths: frozenset[str]
    own_authors: Mapping[str, frozenset[str]]
    own_lineage: Mapping[str, frozenset[str]] = field(default_factory=dict)


def shared_offer_content(candidate_change: Mapping[str, bytes], offers: Mapping[str, Mapping[str, bytes]], *,
                         named: Set[str] = frozenset(), cleared: Set[str] = frozenset(),
                         obligation: str | None = None,
                         collected_from: Mapping[str, tuple[str, str]] | None = None) -> SharedOfferContent:
    """Read matches, required review paths and authors among admitted offered changes.

    ``cleared`` names applicable offers with an independent standing ABSORB and no standing adverse
    disposition. ``collected_from`` maps an offer to its verified producing obligation and actor.
    Without that verified provenance, an unnamed offer follows the unknown-authorship review rule.
    """

    matching: dict[str, set[str]] = defaultdict(set)
    own_authors: dict[str, set[str]] = defaultdict(set)
    required, covered = set(), set()
    collected_from = collected_from or {}
    for offer, change in offers.items():
        for path, blob in change.items():
            if candidate_change.get(path) != blob:
                continue
            matching[path].add(offer)
            if offer in cleared:
                covered.add(path)
            if offer in named:
                continue
            producer = collected_from.get(offer)
            if producer is not None and producer[0] == obligation:
                own_authors[path].add(producer[1])
            else:
                required.add(path)

    return SharedOfferContent(
        {path: frozenset(ids) for path, ids in sorted(matching.items())},
        frozenset(required - covered),
        {path: frozenset(actors) for path, actors in sorted(own_authors.items())},
    )


def human_offer_base(history, position: int, offered: str) -> str | None:
    """Commit at the human offer's latest eligible base position."""

    index = human_offer_base_position(history, position, offered)
    return history.head(index) if index is not None else None


def human_offer_base_position(history, position: int, offered: str) -> int | None:
    """Latest admitted position whose head is an ancestor of the immutable offered commit.

    An undecidable newer comparison withholds the result. A match at an older
    position cannot determine the base while the newer one remains possible.
    """

    compared = set()
    for index in range(position, -1, -1):
        head = history.head(index)
        if head == offered:
            return index
        if head in compared:
            continue
        compared.add(head)
        reaches = None if history.ancestry is None else history.ancestry(head, offered)
        if reaches is None:
            return None
        if reaches:
            return index
    return None


@dataclass(frozen=True)
class OfferIntegrationCheck:
    """Offer conditions on the exact held prefix and validated candidate effect."""

    shared: SharedOfferContent
    missing_offers: frozenset[str]
    unreadable: frozenset[str]
    intake_wait: frozenset[str]
    intake_adverse: frozenset[str]
    atomic: bool = False
    adverse_dispositions: Mapping[str, tuple[str, ...]] = field(default_factory=dict)

    @property
    def review_required(self) -> frozenset[str]:
        return self.shared.required_paths

    @property
    def intake_blocked(self) -> bool:
        return bool(self.missing_offers or self.unreadable or self.intake_wait or self.intake_adverse)

    @property
    def dispatcher_wait(self) -> bool:
        """A known adverse disposition takes the merit path even if another named offer waits."""

        return bool(self.missing_offers or self.unreadable or (
            self.intake_wait and not self.intake_adverse
        ))

    @property
    def atomic_wait(self) -> bool:
        return self.atomic and bool(self.review_required)


def _admitted(support: Support, kind: str) -> dict[str, int]:
    state = support.s
    return {rid: state.position_of(rid) for rid in state.of_kind(kind)
            if state.records[rid].entry_kind == "ADMISSION" and state.record(rid)["frame"] == "ADMITTED"}


def admitted_offer_position(support: Support, rid: str) -> int | None:
    """An offer comes from an accepted Admission entry and the admitted frame."""

    state = support.s
    fact = state.records.get(rid)
    if fact is not None and fact.entry_kind == "ADMISSION" and fact.record["kind"] == "INTAKE_OFFER" \
            and fact.record["frame"] == "ADMITTED" \
            and state.h.chain.entries[fact.position].entry["admission"]["decision"] == "ACCEPT":
        return fact.position
    return None


def admitted_human_offer_base(support: Support, rid: str, position: int) -> int | None:
    """Recover the human offer's base in its original prefix and verify the recorded commit."""

    state = support.s
    record = state.record(rid)
    if record["actor_class"] != "HUMAN" or position <= 0:
        return None
    target = record["target"]
    index = human_offer_base_position(state.h, position - 1, target["commit"])
    return index if index is not None and state.h.head(index) == target["base"] else None


@dataclass(frozen=True)
class CollectedTask:
    actor: str
    obligation: str
    base: str
    issued_at: int
    transformation: str | None
    result_position: int
    lineage: frozenset[str]


def collected_task(state, result_id: str) -> CollectedTask | None:
    """The task and base proved by a previously accepted, harness-bound ordinary result."""

    if result_id not in state.records:
        return None
    fact = state.records[result_id]
    record = fact.record
    binding = record.get("binding") or {}
    entry = state.h.chain.entries[fact.position]
    if record["kind"] != "TASK_RESULT" or record["actor_class"] != "AGENT" \
            or fact.entry_kind != "ADMISSION" or entry.entry["admission"]["decision"] != "ACCEPT" \
            or (record.get("provenance") or {}).get("reissue_of") \
            or not state.cont(result_id):
        return None
    try:
        envelope = json.loads(entry.objects[binding["envelope"]])["envelope"]
    except (KeyError, TypeError, ValueError):
        return None
    issued = envelope.get("issued_at_position")
    target = record["target"]
    cutoff = trust_roots(state.h.chain.entries[:state.n + 1]).compromised.get(envelope.get("issue_key_id"))
    if envelope.get("route") != "HARNESS" or type(issued) is not int or not 0 <= issued < fact.position \
            or state.h.ruleset(issued)["system"] not in JOINT_FIXTURE_SYSTEMS \
            or cutoff is not None and issued >= cutoff \
            or (binding.get("task"), binding.get("obligation"), target.get("task")) != (
                envelope.get("task_id"), envelope.get("obligation_id"), envelope.get("task_id")):
        return None
    if submits(target):
        return CollectedTask(record["actor"], binding["obligation"], target["candidate"], issued,
                             target["transformation"], fact.position, frozenset(binding["lineage"]))
    if set(target) != {"task"}:
        return None
    return CollectedTask(record["actor"], binding["obligation"], state.h.head(issued), issued, None, fact.position,
                         frozenset(binding["lineage"]))


def dispatcher_collection(state, record: Mapping, objects: Mapping) -> CollectedTask | None:
    """Resolve the exact result and collection base from the Dispatcher's signed observation."""

    refs = [ref for ref in record["refs"] if ref["media_type"] == COLLECTION_MEDIA]
    if len(refs) != 1 or refs[0]["store"] != "LEDGER":
        return None
    try:
        proof = json.loads(objects[refs[0]["digest"]])
    except (KeyError, TypeError, ValueError):
        return None
    if not isinstance(proof, dict) or set(proof) != {"ledger", "result", "issued_at"} \
            or proof.get("ledger") != state.h.ledger_id \
            or not is_digest(proof.get("result")) or type(proof.get("issued_at")) is not int:
        return None
    result_id = proof["result"]
    task = collected_task(state, result_id)
    task_id = (record["provenance"] or {}).get("task")
    if task is None or task.issued_at != proof["issued_at"] or task.base != record["target"]["base"] \
            or state.record(result_id)["target"]["task"] != task_id:
        return None
    if collected_offer(state, task_id, besides=record.get("id")) is not None:
        return None
    return task


def collected_offer(state, task_id: object, *, besides: str | None = None) -> str | None:
    """The accepted Dispatcher offer already collected from ``task_id``. §18.1 records a stopped task's workspace
    once: a second Dispatcher offer for the same task would be a second, possibly different claim about that
    workspace (cross-family review of 15ec4f3c, B2)."""

    for rid in state.of_kind("INTAKE_OFFER"):
        fact = state.records[rid]
        if rid != besides and fact.entry_kind == "ADMISSION" and fact.record["actor_class"] == "MACHINERY" \
                and (fact.record["provenance"] or {}).get("task") == task_id \
                and state.h.chain.entries[fact.position].entry["admission"]["decision"] == "ACCEPT":
            return rid
    return None


def admitted_dispatcher_collection(state, record: Mapping, position: int) -> CollectedTask | None:
    from .state import State

    if position <= 0:
        return None
    prior = State(state.h, position - 1)
    return dispatcher_collection(prior, record, state.h.chain.entries[position].objects)


def offer_dispositions(support: Support, offer: str) -> tuple[str, ...]:
    """Standing dispositions of one exact offer at the prefix being read."""

    position = admitted_offer_position(support, offer)
    if position is None:
        return ()
    state = support.s
    standing = []
    for rid, admitted in _admitted(support, "INTAKE_DISPOSITION").items():
        record = state.record(rid)
        if record["target"] != {"offer": offer} or position >= admitted or not any(
            item["mode"] == "identity" and item["target"] == {"record": offer} for item in record["basis"]
        ):
            continue
        if (record["outcome"] in _ADVERSE_OFFER_OUTCOMES and support.j.stands_adverse(rid)) or (
            record["outcome"] == "ABSORB" and state.cont(offer) and support.j.stands(rid)
            and _human_non_authorship(support, rid)
        ):
            standing.append(rid)
    return tuple(standing)


def _human_non_authorship(support: Support, rid: str) -> bool:
    """An offer of unknown provenance needs the human attestation that §5.10 (f) recognizes."""

    state = support.s
    record = state.record(rid)
    if record["actor_class"] != "HUMAN":
        return False
    return any(state.position_of(attestation) == state.position_of(rid)
               and state.record(attestation)["target"] == {"record": rid}
               and state.record(attestation)["actor"] == record["actor"]
               and state.record(attestation)["actor_class"] == "HUMAN"
               for attestation in state.of_kind("NON_AUTHORSHIP_ATTESTATION"))


def offer_review_accepts(support: Support, check: OfferIntegrationCheck, rid: str) -> bool:
    """Additional §18.1 criteria on the same otherwise qualifying PASS record."""

    if check.unreadable:
        return False
    if check.shared.own_authors and not support.j.independent_of_collected(
        rid, frozenset(actor for actors in check.shared.own_authors.values() for actor in actors)
        | frozenset(session for sessions in check.shared.own_lineage.values() for session in sessions)
    ):
        return False
    if not check.review_required:
        return True
    record = support.s.record(rid)
    return check.review_required <= set(record["fields"].get("offer_acceptance", ())) \
        and _human_non_authorship(support, rid)


def integration_offer_check(support: Support, frame: Frame, result: Mapping, *,
                            obligation: str | None = None, atomic: bool = False) -> OfferIntegrationCheck:
    return offered_content_check(support, result, blobs_given(frame.base_tree, frame.candidate_tree),
                                 obligation=obligation, atomic=atomic)


def offered_content_check(support: Support, result: Mapping, changes: Mapping[str, bytes], *,
                          obligation: str | None = None, atomic: bool = False) -> OfferIntegrationCheck:
    """Pure S-4 check. Historical offers remain restrictive after loss of permissive continuity."""

    state = support.s
    named = frozenset(result["fields"].get("offers", ()))
    admitted = {rid for rid in state.of_kind("INTAKE_OFFER") if admitted_offer_position(support, rid) is not None}
    if not admitted:
        return OfferIntegrationCheck(SharedOfferContent({}, frozenset(), {}), named, frozenset(),
                                     frozenset(), frozenset(), atomic)

    adverse, absorbed = defaultdict(list), set()
    for offer in admitted:
        for rid in offer_dispositions(support, offer):
            if state.record(rid)["outcome"] == "ABSORB":
                absorbed.add(offer)
            else:
                adverse[offer].append(rid)

    offer_changes, collected_from, collected_lineage, unreadable = {}, {}, {}, set()
    for rid in admitted:
        record = state.record(rid)
        target = record["target"]
        if record["actor_class"] == "MACHINERY":
            task = admitted_dispatcher_collection(state, record, state.position_of(rid))
            if task is not None and state.cont(rid):
                collected_from[rid] = (task.obligation, task.actor)
                collected_lineage[rid] = task.lineage
        try:
            offer_changes[rid] = blobs_given(state.h.trees(target["base"]), state.h.trees(target["commit"]))
        except (LookupError, RuntimeError, OSError, ValueError):
            unreadable.add(rid)
    cleared = absorbed - adverse.keys()
    binding = result.get("binding") or {}
    holder = obligation or binding.get("obligation")
    shared = shared_offer_content(changes, offer_changes,
                                  named=named, cleared=cleared, obligation=holder,
                                  collected_from=collected_from)
    lineage = {path: frozenset(session for rid in ids - named
                              if rid in collected_from and collected_from[rid][0] == holder
                              for session in collected_lineage[rid])
               for path, ids in shared.matching.items() if path in shared.own_authors}
    if lineage:
        shared = SharedOfferContent(shared.matching, shared.required_paths, shared.own_authors, lineage)
    vetoed = frozenset(adverse)
    return OfferIntegrationCheck(shared, named - admitted, frozenset(unreadable),
                                 named & (admitted - cleared - vetoed), named & vetoed,
                                 atomic,
                                 {offer: tuple(sorted(ids)) for offer, ids in adverse.items()})
