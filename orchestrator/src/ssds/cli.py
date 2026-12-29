"""The ``ssds`` program's one composition root (Manual §26.3, A7).

It mounts one flat command set: Core's version-bound commands, with their
accepted behaviour, then the SSDS operations as their owning components provide
them (the Interface's, Phase E). It wires the Interface to the ledger, the
witnesses, the high-water mark and the content trees (reading E3). A command name
claimed twice fails composition, so the collision is caught in acceptance.
"""

from __future__ import annotations

import contextlib
import dataclasses
import hashlib
import json
import os
import shlex
import stat
import time
from collections import OrderedDict
from collections.abc import Iterable, Iterator
from functools import cached_property, partial
from pathlib import Path
from typing import Any

import typer
from typer.models import CommandInfo

from ssds.admission.request import REPORT_KINDS, AdmissionHalted, AppendRefused, BoundaryRefused, EntryInvalid, \
    PublicationWaiting, fixture_collection_admission, recovery_source, request_id
from ssds.content import STORE, GitReadError, TreeReader, UnrepresentablePath, ancestry, branch_head, commit_parents, empty_store, read_tree
from ssds.ledger import qualification as resources  # the home's resource limits (GR57, GR58)
from ssds.core import cli as core_cli
from ssds.core.api.v1 import ssds_home
from ssds.derivation import trust_roots
from ssds.interface.commands import make_commands
from ssds.interface.operations import Refused, Session, qualified
from ssds.dispatcher import CollectionRefused, Collector, DispatcherHome, Issuer, Journal, JournalCorrupt, Workspaces, observe
from ssds.core.api.v1 import canonical_json
from ssds.ledger.qualification import (INCIDENT_NAMESPACE, INCIDENT_UNCERTAIN, JSON_BYTES, UNREADABLE, HighWaterMark, Home,
                                       HomeRefused, IncidentVerdict, PinnedGenesis, Qualification, WitnessSpec,
                                       decode_json, deployment_shown, incident_message, read_whole, witness_object)
from ssds.ledger.read import CONTROL_RE, ChainRejected, is_commit, read_chain, with_id

#: What a pass, or a request admitted through one, refuses with: reported as JSON and exit 1, never a traceback
#: (review of 6de6cf0d, N3).
PASS_REFUSALS = (Refused, HomeRefused, AdmissionHalted, BoundaryRefused, EntryInvalid, AppendRefused)
RECOVERY_REFUSALS = PASS_REFUSALS + (ChainRejected,)
COLLECTION_REFUSALS = PASS_REFUSALS + (CollectionRefused, JournalCorrupt, PublicationWaiting)

#: §16.1's human request forms (reading F121): ``report`` submits §15.1's report kinds, ``decide`` a gate or human
#: decision, ``submit`` any other kind.
DECISION_KINDS = frozenset({"GATE_DECISION", "HUMAN_DECISION"})


def command_takes(command: str, kind: Any) -> bool:
    if not isinstance(kind, str):
        return False
    if command == "report":
        return kind in REPORT_KINDS
    if command == "decide":
        return kind in DECISION_KINDS
    return isinstance(kind, str) and kind not in REPORT_KINDS | DECISION_KINDS


def _human_record(command: str, record: Any, actor: str) -> dict:
    """A record of ``actor``'s, its identity computed: the actor, its class and the absent binding are filled when
    the record omits them and refused when it names others (a human binding speaks only for its human, §25.1)."""

    if not isinstance(record, dict):
        raise Refused("each record is a JSON object")
    if "id" in record:
        raise Refused("a record carries no id: its identity is computed")
    if not command_takes(command, record.get("kind")):
        raise Refused(f"ssds {command} does not submit a record of kind {record.get('kind')!r}")
    filled = {"actor": actor, "actor_class": "HUMAN", "binding": None, **record}
    if (filled["actor"], filled["actor_class"], filled["binding"]) != (actor, "HUMAN", None):
        raise Refused(f"a {record.get('kind')} record of {filled['actor']!r} ({filled['actor_class']}) is not "
                      f"{actor}'s own with no binding")
    return with_id(filled)


ARMOR = ("-----BEGIN SSH SIGNATURE-----", "-----END SSH SIGNATURE-----")


def canonical_signature(text: str) -> str:
    """The armor ``ssh-keygen -Y sign`` writes (its body wrapped at 70 columns, one final newline), rebuilt from any
    re-wrapping, line-ending or whitespace variant of it, so one signature gives one request identity (review of
    2d03161c, N1). Text that is no armor is returned unchanged, for Admission to refuse."""

    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if len(lines) < 3 or (lines[0], lines[-1]) != ARMOR:
        return text
    body = "".join(lines[1:-1])
    return "\n".join([ARMOR[0], *(body[i:i + 70] for i in range(0, len(body), 70)), ARMOR[1]]) + "\n"


def read_prepared(directory: Path) -> tuple[Any, str]:
    """F121's human-supplied inputs, also used by read-only signature preflight.

    The signature is public input created by the human's signer, not a private
    operator file. Keep the same reader and canonicalization as signed admission.
    This loads data only; it neither authenticates nor submits the request.
    """

    return _read_signed(directory, "request.json")


def _read_json(path: Path) -> Any:
    """A file the operator names or the CLI prepared, through the one JSON door (Phase H H7R5)."""

    value = decode_json(read_whole(path, JSON_BYTES))
    canonical_json(value)  # refuses what no record can hold: a fraction, or text that is no Unicode
    return value


def _read_signed(directory: Path, name: str) -> tuple[Any, str]:
    try:
        prepared = _read_json(directory / name)
        signature = canonical_signature(read_whole(directory / "request-message.txt.sig", JSON_BYTES).decode("ascii"))
    except (OSError, ValueError) as exc:
        raise Refused(f"cannot read the prepared request in {directory}: {exc}") from None
    return prepared, signature


def _summary(ledger_id: str, rid: str, request: dict, actor: str) -> str:
    """A readable account of a prepared request: each record's kind, target and outcome, and each adopted delta."""

    lines = [f"request {rid}", f"ledger {ledger_id} at position {request['base_position']}, "
             f"integration head {request['base_commit']}", f"signed by {actor}", "records:"]
    for record in request["records"]:
        lines.append(f"  {record['kind']} {record['id']}")
        lines.append(f"    target  {json.dumps(record.get('target'), sort_keys=True)}")
        lines.append(f"    outcome {json.dumps(record.get('outcome'))}")
    lines.append("adopted deltas:" if request["adopted_deltas"] else "adopted deltas: none")
    lines.extend(f"  {json.dumps(delta, sort_keys=True)}" for delta in request["adopted_deltas"])
    return "\n".join(lines) + "\n"


#: What the human who signs a ``LEDGER_LOSS`` is told (finding F-H-8; the replica alone cannot show it).
CHANGE_NOT_RULED_OUT = ("A change of the witnesses that was made while the old ones could not be reached cannot be ruled "
                        "out. If one was admitted, another copy of the ledger that holds it can read as current beside "
                        "this one.")
#: What the human who signs a redesignation out of a set that does not answer is told (Manual §32.2).
OWN_SET_SILENT = ("The witnesses that this record replaces do not answer. If they answer again, another copy of the ledger "
                  "that still counts on them can read as current beside this one, until an ordinary start here has "
                  "written this record to them.")
#: What the human who signs a change of the witness set is told (§23.8; Phase H HR26).
KEEP_REPLACED = ("Witnesses that are replaced must stay readable and must never be used again, for this ledger or another: "
                 "an older copy of the ledger finds the change there.")
#: What the human who signs is asked of a new set, which SSDS cannot tell (Phase H H3R9).
NEW_STORES = ("    Sign only if each medium that belongs at these places is mounted now, and if these stores serve "
              "SSDS alone.")


#: What the human who signs is told where the entries left behind changed what is in force, where the faulty entry was or
#: may have been admitted, and of each entry that cannot be read (Phase H HR30).
CHANGES_UNDONE = "What these entries changed is undone. A key they revoked is in force again until it is revoked anew."
SET_STAYS = "The witness set of entry {} {} stays in force."
NO_KIND = (": this is no kind. The entry may have changed the witness set, so it and every later one there count as possibly "
           "admitted.")
FAULTY_ADMITTED = ("The faulty entry was or may have been admitted. A release of SSDS that accepts it still reads the chain "
                   "you abandon.")
CANNOT_BE_READ = ("Entry {} {} names witnesses or heads that cannot be read. A copy of this ledger may still be current "
                  "there. You state that none continues it, except for the entries this record abandons.")
#: What is said where a home that pinned no genesis takes the ledger up (Phase H HR6, HR31; F3).
OLD_HOME = ("This home takes the ledger up from here. The old home must not be used again: two homes that write one ledger "
            "make a fork.")
#: What the human who signs is told where their key was retired or replaced and no other may approve (Phase H HR34).
KEY_EXCUSED = ("No human key in force on both sides can approve this. The key {} is used although {} retired or replaced it. "
               "After this recovery it is in force again, for everything, until it is replaced. If it was replaced because "
               "someone else had it, do not sign. Replace it with the next entry.")
#: The kinds whose effect on the ledger's controls is undone with them; a change of the witnesses is one too.
_CONTROLLING = {"KEY_LIFECYCLE", "RULESET_ADOPTION", "SCHEMA_MIGRATION", "WITNESS_SET_REDESIGNATION"}


def _on_one_line(value: Any) -> Any:
    """``value`` with every text in it that holds a control character in its JSON form, so that none forges a line of what
    a person reads before signing (Phase H H7R6)."""

    if isinstance(value, str):
        return json.dumps(value) if CONTROL_RE.search(value) else value
    if isinstance(value, dict):
        return {name: _on_one_line(item) for name, item in value.items()}
    return [_on_one_line(item) for item in value] if isinstance(value, (list, tuple)) else value


def _damage_lines(shown: dict) -> list[str]:
    """What a person is told before a replica that is lost or damaged is replaced (Phase H HR31)."""

    shown = _on_one_line(shown)
    lines = [f"the replica is lost or damaged: {shown['why']}",
             f"  its ledger ref: {'none' if shown['ref'] is None else json.dumps(shown['ref'])}",
             "  its last entry that was read: " + ("none" if shown["last"] is None else
                                                    f"{shown['last']['position']} {shown['last']['digest']}"),
             f"  objects and packs of it that are missing or broken: {shown['broken_objects']}",
             "A new repository takes its place. The old folder, if there is one, is kept beside it under another name."]
    lines += [f"A file at a witness cannot be read: {unread}" for unread in shown["unread"]]
    if shown["new_home"]:
        lines.append(OLD_HOME)
    if shown["aside"]:
        lines.append("This source may itself be a side that the ledger abandoned.")
    return lines


def _tell_damage(shown: dict) -> None:
    lines = _damage_lines(shown)
    lines.append("witnesses that did not answer:" if shown["silent"] else "witnesses that did not answer: none")
    lines += [f"  {w['id']} {w['kind']} {w['location']}" for w in _on_one_line(shown["silent"])]
    typer.echo("\n".join(lines), err=True)


def _supposed(found: dict) -> str:
    said = found["deployment"]
    return f"    {said['class']} supposes: {said['premise']}. This is not established: {said['reason']}"


def _recovery_summary(ledger_id: str, record: dict, message: bytes, report: bytes, showing: dict,
                      scope: bytes | None) -> str:
    """A readable account of a prepared recovery record: what it follows, every head it abandons with its admission
    status, every witness that did not answer, what the report says of a retirement (C-RET, case (7)), the sets that must
    hold it, every change of the witness set that was found, and what the human states (Phase H HR26); and each faulty
    entry, what the abandoned entries changed, and each entry that cannot be read (HR30); and that the key which signs
    was retired or replaced (HR34)."""

    def named(entry: dict) -> str:
        return f"{entry['position']} {entry['digest']} (commit {entry['commit']})"

    record, showing = _on_one_line(record), _on_one_line(showing)
    source, replica, damage = showing.get("source"), showing["replica"], showing.get("damage")
    lines = [f"{record['kind']} {record['id']}", f"ledger {ledger_id}", f"signed by {record['actor']}",
             f"follows entry {named(showing['follows'])}",
             "  the replica's own last entry" if not source else f"  of {source['path']}" if source["path"] else
             "  of the replica, from before its damage" if damage else
             "  of the replica: a step back, which drops the entries after it",
             *(_damage_lines(damage) if damage else
               [f"the replica reads {replica['state']}; its last entry is {named(replica)}"]),
             "abandons for good:" if showing["abandoned"] else "abandons for good: nothing"]
    lines += [f"  {a['position']} {a['digest']} {a['status']}" for a in showing["abandoned"]]
    if showing["lifecycle"]:
        lines.append("lifecycle entries among them and beneath them:")
        lines += [f"  {e['position']} {e['digest']} {json.dumps(e['kind'])}"
                  + ("" if isinstance(e["kind"], str) else NO_KIND) for e in showing["lifecycle"]]
    in_force = [found["witnesses"] for found in showing["sets"] if found["stage"]][-1]  # after the record
    staying = {c["digest"]: c["position"] for c in showing["changes"] if c["witnesses"] == in_force}
    if any(c["digest"] not in staying for c in showing["changes"]) or any(
            isinstance(e["kind"], str) and e["kind"] in _CONTROLLING and e["digest"] not in staying
            for e in showing["lifecycle"]):
        lines.append(CHANGES_UNDONE)
        lines += [SET_STAYS.format(position, digest) for digest, position in staying.items()]
    if showing["excused"]:
        lines.append(KEY_EXCUSED.format(record["actor"], " and ".join(
            f"entry {e['position']} {e['digest']}" for e in showing["excused"])))
    for fault in showing["faults"]:
        lines.append(f"{fault['of']} has a faulty entry: {fault['position']} {fault['digest']}, "
                     f"{json.dumps(fault['reasons'])}")
        if fault["status"] not in (None, "PROVED_NEVER_ADMITTED"):
            lines.append(FAULTY_ADMITTED)
    lines += [CANNOT_BE_READ.format(position, digest) for position, digest in showing["unreadable"]]
    if source and source["path"]:
        left = "they are not imported" if damage else "they are imported as evidence"
        lines.append(f"entries of the source this record leaves behind ({left}):" if showing["left_out"] else
                     "entries of the source this record leaves behind: none")
        lines += [f"  {named(e)}" for e in showing["left_out"]]
        lines.append("Nothing of the source is imported yet: its retained content is checked at the admission.")
    lines.append("witnesses that did not answer:" if showing["silent"] else "witnesses that did not answer: none")
    lines += [f"  {w['id']} {w['kind']} {w['location']}" for w in showing["silent"]]
    lines.append("witness sets that must hold this record, in the order it is written to them:")
    for found in showing["sets"]:
        model = found["witnesses"]
        held = "a new set, asked again at the admission" if found["answers"] is None else \
            f"{found['answers']} answer, {model['r']} needed"
        lines.append(f"  {', '.join(w['id'] for w in model['witnesses'])} ({model['class']}): {held}"
                     + (f"; {found['entry']}" if found["entry"] else "") + ("; STATED LOST" if found["lost"] else "")
                     + ("" if found["stage"] else "; it need not hold the record"))
        lines.append(_supposed(found))
        if found["answers"] is None:
            lines += [f"    {w['id']} {w['kind']} {w['location']}" for w in model["witnesses"]]
            lines.append(NEW_STORES)
    lines.append("changes of the witness set found outside the chain this record follows:" if showing["changes"] else
                 "changes of the witness set found outside the chain this record follows: none")
    for c in showing["changes"]:
        lines.append(f"  {c['position']} {c['digest']} to {', '.join(w['id'] for w in c['witnesses']['witnesses'])}: "
                     + c["judged"] + ("" if c["approval_verified"] else "; its human approval cannot be verified here"))
        lines.append(_supposed(c))
    if any(c["judged"] != "DID_NOT_TAKE_EFFECT" for c in showing["changes"]):
        lines.append("Look for a copy of the ledger that holds such a change, and name it with --from, before you sign.")
    if scope is not None and json.loads(scope)["statement"]:
        said = json.loads(scope)["statement"]
        if json.loads(scope)["lost"]:
            lines.append(f"You state, of every set marked STATED LOST: {said.removesuffix(f' {UNREADABLE}')}")
        if said.endswith(UNREADABLE):
            lines.append(f"You state: {UNREADABLE}")
    if showing["replaces"]:
        lines.append(KEEP_REPLACED)
    silent = record["kind"] == "WITNESS_SET_REDESIGNATION" and any(
        found["stage"] and found["answers"] is not None and found["answers"] < found["witnesses"]["r"]
        for found in showing["sets"])
    if silent:
        lines.append(OWN_SET_SILENT)
    if silent or record["kind"] == "LEDGER_LOSS":
        lines.append(CHANGE_NOT_RULED_OUT)
    lines.append(json.loads(report)["retirement"])
    lines += ["",
              "qualification report:", json.dumps(json.loads(report), indent=2, sort_keys=True), "",
              "message to sign: " + message.decode("ascii").rstrip("\n")]
    return "\n".join(lines) + "\n"


class HomeAccess:
    """The Interface's read access to one ledger in the SSDS home (reading E3): the chain, the declared
    witnesses and the high-water mark, whose write goes through the checked home (SD-59)."""

    def __init__(self, home: Home, ledger_id: str) -> None:
        home.check(ledger_id)  # the Phase D threat boundary holds before anything is read or written
        self.home = home
        self.ledger_id = ledger_id

    def chain(self):
        return read_chain(self.home.ledger_repository(self.ledger_id), self.ledger_id)

    def witness_reports(self, witnesses: Iterable[WitnessSpec]):
        found = {w: witness_object(w) for w in witnesses}
        reports = {w: None if witness is None else witness.read(self.ledger_id) for w, witness in found.items()}
        return reports, {w: None if witness is None else witness.statement(self.ledger_id) for w, witness in found.items()}

    def pinned(self) -> PinnedGenesis | None:
        return self.home.pinned(self.ledger_id)

    def high_water(self) -> HighWaterMark | None:
        return self.home.high_water(self.ledger_id).get()

    def settle(self, chain, seen: HighWaterMark | None, held: Qualification, reports=(), statements=(),
               pin: PinnedGenesis | None = None) -> bool | IncidentVerdict:
        if held.current and (seen != HighWaterMark(held.head, held.head_digest) or self.pinned() is None):
            self.home.check(self.ledger_id)  # the whole home again, before the mark or the pin is written (SD-59)
        return self.home.settle(self.ledger_id, chain, seen, held, trust_roots, reports, statements, pin)

    def ancestry(self):
        """The ledger repository's commit graph: genesis imports its baseline and every absorption its observed
        commits there (step 6a), so each ``obs`` and each published ``C_n`` is reachable without reading the product
        repository (F119). R95/R117 also retain integration commits and admitted result candidates. An old,
        unretained candidate still reads ``UNKNOWN`` until a later ``obs`` imports it, the conservative side."""

        return ancestry(self.home.ledger_repository(self.ledger_id))


@contextlib.contextmanager
def _readers(home: Path, repository: Path) -> Iterator[tuple]:
    """The trees, the commit graph and the parents of one repository while it is open (Phase H HR31): one that a ledger's
    chain is judged in before it is in place. ``home`` is what the memory gate measures."""

    try:
        reader = TreeReader(repository)
    except GitReadError as exc:
        raise Refused(f"cannot read {repository}: {exc}") from None

    def trees(commit: str):
        resources.check_memory(home)  # at each tree read (GR57)
        try:
            return reader.tree(commit)
        except GitReadError as exc:
            raise Refused(f"cannot read {commit} from {repository}: {exc}") from None

    with contextlib.closing(reader):
        yield trees, ancestry(repository), commit_parents(repository)


class Composition:
    """The one factory through which every derivation the CLI and its serve paths build is made (reading F119; plan
    check of 603295c8, note 1): the ledger's access, which carries the commit graph, and its trees, read from the
    product repository and the ledger's retained content."""

    #: The commit-keyed tree memo's bound: the last 64 lazy trees, about 0.6 MB of metadata each (Phase G GR55).
    TREE_MEMO = 64

    def __init__(self, ledger_id: str, repository: Path) -> None:
        self.access = HomeAccess(Home(ssds_home()), ledger_id)  # the home's check before anything is read
        # The content store's budget and its emptying, which the ledger's resource owner may not reach itself (GR57)
        home = self.access.home.root
        STORE.budget = resources.blob_budget(home)
        resources.on_pressure(empty_store)
        resources.check_memory(home)  # at command start (GR57)
        self.repository = repository.resolve()
        self._baseline_checked = False
        self._readers: dict[Path, TreeReader] = {}
        self._tree_memo: OrderedDict[str, object] = OrderedDict()

    @cached_property
    def _baseline(self) -> str | None:
        """The product baseline the ledger's genesis names, read with the first tree and not before: a chain the
        Ledger Store rejects is ``qualified``'s to judge, by the pinned genesis (Phase H HR10)."""

        genesis = self.access.chain().genesis
        return genesis["fields"]["baseline_commit"] if genesis is not None else None

    def _reader(self, repository: Path) -> TreeReader:
        """One persistent reader per repository for this composition (GR55); a repository that cannot be opened
        raises ``GitReadError`` here, as a tree read would."""

        reader = self._readers.get(repository)
        if reader is None:
            reader = self._readers[repository] = TreeReader(repository)
        return reader

    def close(self) -> None:
        readers, self._readers = self._readers, {}
        for reader in readers.values():
            reader.close()

    def trees(self, commit: str):
        # Retained content must not hide a wrong --repository. Preserve the product-baseline presence check
        # derivation imposed before R117; the genesis identity is immutable, but repository availability is not.
        # retained_trees itself stays independent of the product host for recovery (§22.4). The check runs once per
        # composition, at its first tree, through the persistent reader (GR55).
        resources.check_memory(self.access.home.root)  # at each tree read (GR57)
        if not self._baseline_checked and self._baseline is not None:
            try:
                found = self._reader(self.repository).commit(self._baseline)
            except GitReadError:
                found = None
            if found is None:
                raise Refused(f"cannot read ledger baseline {self._baseline} from {self.repository}")
            self._baseline_checked = True
        tree = self._tree_memo.get(commit)
        if tree is not None:
            self._tree_memo.move_to_end(commit)
            return tree
        # §21.2 / R117: frames and recurrence must read the ledger's retained candidates after a product ref
        # disappears. Fall back for new submissions and old histories that never retained their candidates.
        try:
            tree = self.retained_trees(commit)
        except Refused:
            try:
                tree = self._reader(self.repository).tree(commit)
            except GitReadError as exc:  # the repository named is not the one the ledger records
                raise Refused(f"cannot read {commit} from {self.repository}: {exc}") from None
        self._tree_memo[commit] = tree  # memoized only after it resolved
        while len(self._tree_memo) > self.TREE_MEMO:
            self._tree_memo.popitem(last=False)
        return tree

    def retained_trees(self, commit: str):
        """A tree the ledger repository retains (genesis imports its baseline, every entry the commits it names):
        what a recovery entry's corruption check reads, so recovery never waits for the product host (§22.1, §22.4;
        gate-lift plan R116)."""

        repository = self.access.home.ledger_repository(self.access.ledger_id)
        try:
            return self._reader(repository).tree(commit)
        except GitReadError as exc:
            raise Refused(f"cannot read {commit} from the ledger repository: {exc}") from None

    def parents(self):
        """The product repository's parent reader, read-only, beside ``trees`` (gate-lift plan §4.6, L4a)."""

        return commit_parents(self.repository)

    def doctrine(self, source: str, path: str) -> bytes | None:
        """A file of the pinned doctrine source, read at its immutable commit from the repository when it holds it
        (reading E37); None otherwise, and the brief says the text is not rendered."""

        try:
            entry = read_tree(self.repository, source).get(path)
        except GitReadError:
            return None
        return entry.data if entry is not None else None

    def session(self) -> Session:
        return Session(self.access, self.trees, self.doctrine, self.parents())

    # -- observe-only Admission (step 10b; reading F120) ---------------------------------------------------------

    def state(self) -> DispatcherHome:
        """The ledger's operator state, ``state/<ledger>/`` inside SD-59's checked trees, through the home's safe
        file primitives."""

        return DispatcherHome(self.access.home.root)

    def boundary(self, request) -> str | None:
        """F1's shadow-boundary policy, its refusals logged in operator state and nowhere in the ledger."""

        from ssds.admission.request import request_id, shadow_boundary

        reason = shadow_boundary(request)
        if reason is not None:
            line = {"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "request_id": request_id(request),
                    "reason": reason}
            self.state().append_line(("state", self.access.ledger_id, "boundary.jsonl"),
                                     json.dumps(line, sort_keys=True).encode() + b"\n")
        return reason

    def admission(self):
        """Admission composed observe-only (F120): no publisher, the product repository read for absorptions, the
        ledger repository's graph, and the boundary policy at its entry."""

        from ssds.admission.request import observe_only

        admission = observe_only(self.access.home.root, self.access.ledger_id, self.trees, self.repository,
                                 self.access.ancestry(), self.boundary, self.parents())
        admission.retained_trees = self.retained_trees  # a recovery entry's check reads the ledger repository (R116)
        # over a replica that is lost or damaged (HR31)
        admission.readers, admission.tell = partial(_readers, self.access.home.root), _tell_damage
        return admission

    def observed(self, name: str, rebind: bool = False) -> tuple[str, dict | None]:
        """The observed ref's head (SD-64 Q-F2 (i)): ``name`` a branch of the repository, resolved to a commit, and
        the same name as on first use, recorded in operator state; another only with ``rebind``, which records the
        change (plan check of 603295c8, answer 2). Returns the head and the line to record once the pass is
        accepted, so a refused pass records nothing."""

        head = branch_head(self.repository, name)
        if head is None:
            raise Refused(f"{name!r} is not a branch of {self.repository} resolving to a commit")
        parts = ("state", self.access.ledger_id, "observed-ref.jsonl")
        # What follows the last line feed was never finished, so it is no line (Phase H H4R3), as in the journal.
        lines = (self.state().read_private(parts) or b"").split(b"\n")[:-1]
        last = json.loads(lines[-1])["ref"] if lines else None
        if last is not None and last != name and not rebind:
            raise Refused(f"the ledger observes {last}; observing {name} needs --rebind-observed-ref, which is "
                          f"recorded (Q-F2)")
        line = None if last == name else {"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "ref": name,
                                          "previous": last}
        return head, line

    def _record_ref(self, line: dict | None) -> str | None:
        if line is not None:
            try:
                self.state().append_line(("state", self.access.ledger_id, "observed-ref.jsonl"),
                                         json.dumps(line, sort_keys=True).encode() + b"\n",
                                         gated=False)  # bounded by appends and name changes (GR58, TN2)
            except (OSError, HomeRefused) as why:
                return f"could not record the observed branch in observed-ref.jsonl: {why}"
        return None

    def _pass(self, name: str, rebind: bool):
        """The checks every pass makes before Admission acts: the observed ref (``observed``), the held head
        (this host's provisional entry completed first, §22.4), and the observed head descending from the last
        observation (SD-64)."""

        from ssds.admission.request import expected_head

        obs, line = self.observed(name, rebind)
        admission = self.admission()
        chain = admission.held_head()
        entries = chain.entries[: chain.readable_through + 1]
        expected = expected_head(entries, self.trees, self.access.ancestry())
        if obs != expected and ancestry(self.repository)(expected, obs) is not True:
            path = ""
            try:
                self.trees(obs)
            except UnrepresentablePath as why:  # every refusal of such a head names the path (§8.6, Amendment A25)
                path = f". It also has a file, link or submodule whose path SSDS cannot represent ({why})"
            except Exception:  # not read: the refusal holds either way
                pass
            raise Refused(f"{name} at {obs} does not descend from the last observation {expected}: restore the branch "
                          f"(the observed branch is never rewritten, SD-64), or a ledger-level recovery is the "
                          f"stakeholder's decision (§23){path}")
        return admission, entries, expected, obs, line

    def _taking_effect(self, expected: str | None, obs: str, line: dict | None, action):
        """``action``'s result and any branch log failure. Record the ref only once the pass took effect: when it returns,
        or when it raises after ``obs``'s absorption was appended, so the ledger observes ``obs`` (review of
        6de6cf0d, B1). A pass refused before that records nothing. "Took effect" means the ledger observes ``obs``,
        not that this process appended it: a concurrent pass that absorbed the same ``obs`` counts, as an immediate
        retry would record the same line (re-check of 026ef60b, N-a)."""

        from ssds.admission.request import expected_head

        try:
            result = action()
        except BaseException as why:
            if line is not None and obs != expected:
                try:
                    chain = self.access.chain()
                    entries = chain.entries[: chain.readable_through + 1]
                    took = expected_head(entries, self.trees, self.access.ancestry()) == obs
                except Exception:  # an unreadable ledger proves nothing took effect
                    took = False
                if took:
                    failure = self._record_ref(line)
                    if failure is not None:
                        absorption = next((e.position for e in reversed(entries)
                                           if e.entry["entry_kind"] == "ABSORPTION" and e.entry["obs"] == obs), None)
                        status = (f"the ledger holds the absorption of {obs} at entry {absorption}"
                                  if absorption is not None else
                                  f"at entry {chain.readable_through} the ledger observes {obs}")
                        if isinstance(why, PASS_REFUSALS):
                            cause = str(why).removeprefix("nothing is appended: ")
                            raise Refused(f"{status}; {cause}; {failure}") from None
                        why.add_note(f"{status}; {failure}")
            raise
        return result, self._record_ref(line)

    def serve(self, name: str, rebind: bool = False) -> dict:
        """One observe-only pass (F120): the observed head absorbed when it moved; nothing else."""

        admission, entries, expected, obs, line = self._pass(name, rebind)
        report = {"ledger_id": self.access.ledger_id, "observed_ref": name, "obs": obs, "expected": expected,
                  "absorbed": False, "mode": "observe-only: nothing is published (F1)"}
        if obs == expected:
            position, status = len(entries) - 1, "nothing is appended"
            failure = self._record_ref(line)
        else:
            position = len(entries)
            status = f"entry {position} was admitted"
            _, failure = self._taking_effect(expected, obs, line, lambda: admission.absorb(entries, obs))
            report["absorbed"] = True
        report["position"] = position
        if failure is not None:
            report["refused"] = f"{status}; {failure}"
        report["incident"] = self.incident()
        return report

    def incident_verdict(self) -> IncidentVerdict | None:
        if not os.path.lexists(self.access.home.incident_directory(self.access.ledger_id)):
            return None
        return qualified(self.access)[-1].incident

    def incident(self) -> dict | None:
        """The incident view for a completed pass, whose result survives an unavailable look."""

        try:
            verdict = self.incident_verdict()
        except (HomeRefused, ChainRejected, OSError):
            return IncidentVerdict((), (), INCIDENT_UNCERTAIN).view
        return verdict.view if verdict is not None else None

    # -- records-only requests (step 10c; reading F121) ---------------------------------------------------------

    def request_parts(self, rid: str, name: str) -> tuple[str, ...]:
        """A file of the request workspace ``state/<ledger>/requests/<request digest>/`` (SD-59's checked tree)."""

        return ("state", self.access.ledger_id, "requests", rid.removeprefix("sha256:"), name)

    def prepare(self, command: str, records: Any, adopted: list, actor: str) -> tuple[Path, str]:
        """A records-only request at the ledger's expected head, written unsigned to its workspace with a readable
        summary and the message the human signs (F121). Returns the workspace and the summary. Nothing here signs:
        the key stays the human's."""

        from ssds.admission.request import expected_head, request_id, request_message

        if not isinstance(records, list) or not records:
            raise Refused("RECORDS is a JSON array of one or more records")
        chain = self.access.chain()
        entries = chain.entries[: chain.readable_through + 1]
        if actor not in trust_roots(entries).humans:
            raise Refused(f"{actor!r} is not a human key registered in force on ledger {self.access.ledger_id}")
        prepared = [_human_record(command, record, actor) for record in records]
        objects: dict[str, str] = {}
        if command == "decide" and entries and entries[-1].entry:
            from ssds.ledger.read import CUTOVER_RULESET
            from ssds.interface.operations import prepare_gate_decision

            shown = None
            for index, record in enumerate(prepared):
                if record["kind"] != "GATE_DECISION":
                    continue
                shown = shown or self.session().presented
                if shown.workflow is not None and shown.workflow.s.h.ruleset(shown.workflow.s.n)["system"] == CUTOVER_RULESET:
                    if shown.workflow.s.n != len(entries) - 1:
                        raise Refused("prepare the gate only at the current qualified prefix")
                    prepared[index], retained = prepare_gate_decision(shown, record)
                    prepared[index] = with_id(prepared[index])
                    objects.update(retained)
        for delta in adopted:
            if not isinstance(delta, dict):
                raise Refused("each adopted delta is a JSON object")
        request = {"binding": None, "claims": [], "base_position": len(entries) - 1,
                   "base_commit": expected_head(entries, self.trees, self.access.ancestry()), "candidates": [],
                   "adopted_deltas": list(adopted),
                   "records": prepared, "objects": objects}
        if objects:
            from ssds.admission.request import preparation_problems

            problems = preparation_problems(request)
            if problems:
                raise Refused("gate showing refused before retention: " + ", ".join(problems))
        rid = request_id(request)
        summary = _summary(self.access.ledger_id, rid, request, actor)
        if objects:
            summary += "\nGate showing, signed (retained format and source coverage stated in each object):\n"
            summary += "\n".join(f"{digest}\n{text}" for digest, text in sorted(objects.items())) + "\n"
            from ssds.interface.render import GATE_DISPLAYED, gate_core_display

            for record in prepared:  # C1 addendum §4.3: displayed apart from the signed core
                core = json.loads(objects[record["target"]["core"]]) if record["kind"] == "GATE_DECISION" \
                    and record["target"].get("core") in objects else None
                if isinstance(core, dict) and core.get("format") == "ssds-gate-core/1":
                    summary += f"\nArtifacts of {record['target']['core']} ({GATE_DISPLAYED}):\n"
                    summary += json.dumps(gate_core_display(shown.workflow.s, core), indent=2, sort_keys=True,
                                          ensure_ascii=False) + "\n"
        state = self.state()
        for name, data in (("request.json", json.dumps(request, indent=2, sort_keys=True).encode() + b"\n"),
                           ("summary.txt", summary.encode()),
                           ("request-message.txt", request_message(request))):
            state.create_private(self.request_parts(rid, name), data)  # identical bytes when prepared before
        for digest, text in objects.items():
            state.create_private(self.request_parts(rid, "gate-core-" + digest[7:] + ".json"), text.encode("utf-8"))
        return state.path(self.request_parts(rid, "request.json")).parent, summary

    def admit_prepared(self, directory: Path, name: str, rebind: bool = False, command: str | None = None) -> dict:
        """The prepared request in ``directory``, its message rebuilt from ``request.json`` (``request-message.txt``
        is never read), the human's signature from ``request-message.txt.sig`` attached in its canonical armor,
        decided by Admission after the pass's checks (F121). Its records are one human's, whose signature Admission
        verifies, and of the kinds ``command`` submits when it is named (review of 2d03161c, N4). The report
        carries the summary of what was submitted, which is what the signature covers (N3)."""

        request, signature = read_prepared(directory)
        records = request.get("records") if isinstance(request, dict) else None
        actors = {a if isinstance(a, str) else None for a in (r.get("actor") for r in records if isinstance(r, dict))} \
            if isinstance(records, list) else set()
        if len(actors) != 1 or None in actors:
            raise Refused(f"{directory}/request.json is not a prepared request: its records are not one human's")
        if command is not None and not all(isinstance(r, dict) and command_takes(command, r.get("kind"))
                                           for r in records):
            raise Refused(f"{directory} holds records ssds {command} does not submit")
        actor = actors.pop()
        signed = {**request, "binding": {"human": {"actor": actor, "signature": signature}}}
        admission, _, expected, obs, line = self._pass(name, rebind)
        decision, failure = self._taking_effect(expected, obs, line, lambda: admission.admit(signed, obs))
        try:
            summary = _summary(self.access.ledger_id, request_id(request), request, actor)
        except (KeyError, TypeError):  # a request Admission rejected need not be summarizable
            summary = None
        report = {"ledger_id": self.access.ledger_id, "observed_ref": name, "submitted": summary,
                  **dataclasses.asdict(decision)}
        if failure is not None:
            status = f"entry {decision.position} was admitted" if decision.appended else "nothing is appended"
            if decision.appended and decision.decision == "REJECT":
                status += " and records a REJECT"
            return {"refused": f"{status}; {failure}", "result": report}
        return report

    # -- recovery (Phase H HR15) --------------------------------------------------------------------------------

    @classmethod
    def recovering(cls, ledger_id: str) -> Composition:
        """The composition the recovery commands use: every tree, commit graph and parent is the ledger repository's
        own, for recovery needs only the replica and the witnesses, never the product host (§22.1, §22.4)."""

        return cls(ledger_id, Home(ssds_home()).ledger_repository(ledger_id))

    def restore(self, source: Path | None, head: str | None, genesis: str | None = None) -> dict:
        return self.admission().restore(recovery_source(source, head, genesis))

    def _private_preparation(self, group: str, identity: str, files: dict[str, bytes],
                             *, optional: Iterable[str] = ()) -> Path:
        parts = ("state", self.access.ledger_id, group, identity.removeprefix("sha256:"))
        state = self.state()
        directory = state.path((*parts, next(iter(files)))).parent
        state.create_private_directory(parts, files)
        for name in (*files, *optional):
            path = directory / name
            if (path.read_bytes() if path.exists() else None) != files.get(name):
                raise Refused(f"{directory} holds another preparation of this record, and nothing is added to it: prepare "
                              "the record again")
        return directory

    def prepare_incident(self, action: str, actor: str, **fields) -> tuple[Path, str]:
        body, proved = self.admission().prepare_incident(action, actor, **fields)
        message = incident_message(body)
        summary = (f"Review the private body before signing the incident {action.lower()}.\n"
                   f"message to sign: {message.decode('utf-8').rstrip()}")
        if not proved:
            summary += "\nThis home cannot prove the entry admitted."
        if action == "CLOSE":
            summary += ("\nAccount for the inventory of affected records and objects, the scope and weighing of retention "
                        "and redaction, and what yields: continuity, reproducibility, checkpoints and confidentiality "
                        "of other copies (§24.2 steps 3, 4 and 6). Declare any exposed human key compromised. An exposed "
                        "Admission key needs a fresh start.")
        directory = self._private_preparation("incident-preparations", hashlib.sha256(message).hexdigest(),
                                              {"body.json": canonical_json(body), "request-message.txt": message})
        return directory, summary

    def admit_incident(self, directory: Path) -> dict:
        try:
            body, signature = _read_signed(directory, "body.json")
        except Refused:
            raise Refused("cannot read the prepared incident body or signature") from None
        digest = self.admission().admit_incident(body, signature)
        return {"ledger_id": self.access.ledger_id, "admitted": body["incident"], "digest": digest,
                "incident": self.incident()}

    def prepare_lifecycle(self, kind: str, actor: str, fields: Any, successor: str | None,
                          name: str | None) -> tuple[Path, str]:
        if name is None:
            admission, obs, observation, ref_problem = self.admission(), None, {}, None
        else:
            admission, _, expected, obs, line = self._pass(name, False)
            admission.observed_head = partial(branch_head, self.repository, name)
            obs, ref_problem = self._taking_effect(expected, obs, line, lambda: admission.reconcile(obs))
            observation = {"observed.json": canonical_json({"ref": name, "head": obs})}
        record, message, count, only_human = admission.prepare_operator_lifecycle(kind, actor, fields, successor, obs)
        summary = (f"Review the record and message before signing {kind}.\n"
                   f"message to sign: {message.decode('utf-8').rstrip()}")
        if count is not None:
            summary += (f"\nThe qualified successor has {count} admitted entries and is named for discovery only. "
                        "It must take no request until q_a old witnesses hold the retirement statement.")
        if only_human:
            summary += "\nThis declares the only human key compromised. Rotate it first or the ledger cannot be retired."
        if ref_problem is not None:
            summary += f"\n{ref_problem}"
        return self._private_preparation("lifecycle", hashlib.sha256(message).hexdigest(), {
            "record.json": canonical_json(record), "request-message.txt": message, **observation}), summary

    def admit_lifecycle(self, directory: Path) -> dict:
        record, signature = _read_signed(directory, "record.json")
        kind = record.get("kind") if isinstance(record, dict) else None
        if kind not in OPERATOR_LIFECYCLES:
            raise Refused("the prepared record is no supported lifecycle kind")
        if kind == "LINEAGE_RETIREMENT":
            admission = self.admission()
            position, retired = admission.admit_operator_retirement(record, signature)
        else:
            try:
                observed = _read_json(directory / "observed.json")
                name, signed_on = observed["ref"], observed["head"]
                if not isinstance(name, str) or not is_commit(signed_on):
                    raise ValueError
            except (OSError, ValueError, KeyError, TypeError):
                raise Refused("the prepared lifecycle has no readable observed branch and head") from None
            obs, _ = self.observed(name)
            if obs != signed_on:
                raise Refused("the observed branch moved after preparation: prepare the lifecycle record again")
            admission = self.admission()
            admission.observed_head = partial(branch_head, self.repository, name)
            position = admission.admit_lifecycle(record, signature, obs)
        report = {"ledger_id": self.access.ledger_id, "admitted": kind, "position": position, "record": record["id"]}
        if kind == "LINEAGE_RETIREMENT":
            report["retirement_at_quorum"] = retired
        report["incident"] = self.incident()
        return report

    def prepare_recovery(self, kind: str, actor: str, source: Path | None, head: str | None,
                         witnesses: Path | None = None, lost: Iterable[str] = (),
                         genesis: str | None = None) -> tuple[Path, str]:
        """The recovery record ``actor`` would sign now, unsigned in its workspace with the message, the qualification
        report itself and the summary, which this returns with the workspace. Nothing is imported or moved. A workspace that
        is there already is used again only where it holds this very preparation: nothing is added to what a human was
        shown (HR34)."""

        try:
            named = None if witnesses is None else _read_json(witnesses)
        except (OSError, ValueError) as exc:
            raise Refused(f"cannot read the new witness set in {witnesses}: {exc}") from None
        prepared = self.admission().prepare_recovery(
            kind, actor, None if source is None and head is None else recovery_source(source, head, genesis),
            witnesses=named, lost=lost)
        summary = _recovery_summary(self.access.ledger_id, prepared.record, prepared.message, prepared.report,
                                    prepared.showing, prepared.scope)
        files = {"record.json": json.dumps(prepared.record, indent=2, sort_keys=True).encode() + b"\n",
                 "report.json": prepared.report, "summary.txt": summary.encode(),
                 "request-message.txt": prepared.message}
        if prepared.source is not None:
            files["source.json"] = json.dumps(prepared.showing["source"], indent=2, sort_keys=True).encode() + b"\n"
        if prepared.scope is not None:
            files["scope.json"] = prepared.scope
        if prepared.showing["excused"]:
            files["approver.json"] = json.dumps(prepared.showing["excused"], indent=2, sort_keys=True).encode() + b"\n"
        directory = self._private_preparation("recovery", prepared.record["id"], files, optional=("approver.json",))
        return directory, summary

    def admit_recovery(self, directory: Path, genesis: str | None = None) -> dict:
        """The prepared record in ``directory``, its message rebuilt from ``record.json`` and the human's signature
        attached, admitted only if everything computed again under the writer's lock still equals it. Where the
        witnesses answered otherwise than at the preparation, without changing the record, both reports are shown.
        ``genesis`` is the operator's own word, as at a restore: a folder never says which ledger this home takes up
        (Phase H HR31)."""

        record, signature = _read_signed(directory, "record.json")
        source, objects, excused = None, {}, None
        try:
            if (directory / "approver.json").exists():
                excused = _read_json(directory / "approver.json")
            if (directory / "source.json").exists():
                named = _read_json(directory / "source.json")
                source = recovery_source(None if named["path"] is None else Path(named["path"]), named["commit"], genesis)
            if (directory / "scope.json").exists():
                objects["scope"] = read_whole(directory / "scope.json", JSON_BYTES)
                decode_json(objects["scope"])
        except (OSError, ValueError, KeyError, TypeError) as exc:
            raise Refused(f"cannot read the prepared recovery in {directory}: {exc}") from None
        if source is None and genesis is not None:
            raise Refused("--genesis says which ledger another copy must be of, and this record continues from none")
        if not isinstance(record, dict) or record.get("kind") not in RECOVERY_KINDS:
            raise Refused(f"{directory}/record.json is no prepared {' or '.join(RECOVERY_KINDS)}")
        admission = self.admission()
        position = admission.admit_lifecycle(record, signature, None, objects=objects, source=source, excused=excused)
        judged = json.loads(admission.judged_report)
        why = ("the witnesses, or the mark, answered otherwise than when this was prepared; what it abandons did not "
               "change")
        try:
            report = _read_json(directory / "report.json")  # only shown, so read once the gate has judged its own
        except (OSError, ValueError) as exc:
            report, why = f"cannot be shown: {exc}", "the prepared report cannot be read; the gate judged its own"
        return {"ledger_id": self.access.ledger_id, "admitted": record["kind"], "record": record["id"],
                "position": position, "abandoned": record["fields"].get("abandoned", judged.get("abandoned", [])),
                **({} if admission.damage is None else {"damage": admission.damage}),
                **({} if judged == report else {
                    "showing_changed": why, "prepared_on": report, "judged_on": judged})}

    def observe(self) -> dict:
        """``dispatcher serve``'s report at the qualified head (F8, F65), which it keeps as every reader does (§23.4;
        Phase H HR6)."""

        chain, _, _, _, held = qualified(self.access)
        return {**observe(chain, self.trees, held, self.access.ancestry(), self.parents()),
                "witness_set": deployment_shown(chain, held, self.access.home.root)}

    def dispatcher_collection(self, name: str, governed: Path, task: str | None, result: str | None) -> dict:
        """A fixture executor's authenticated workspace handoff or its stopped-task completion."""

        if branch_head(self.repository, name) is None:
            raise Refused("Dispatcher collection needs an existing integration branch")
        lineage = self.access.ancestry()
        product_parents, ledger_parents = self.parents(), commit_parents(
            self.access.home.ledger_repository(self.access.ledger_id))

        def parents(commit: str):
            retained = ledger_parents(commit)
            return product_parents(commit) if retained is None else retained

        admission = fixture_collection_admission(
            self.access.home.root, self.access.ledger_id, self.trees, self.repository, lineage, parents,
            self.retained_trees, "refs/heads/" + name, governed.resolve(),
        )
        journal = Journal(self.access.home, self.access.ledger_id)
        issuer = Issuer(self.access.home, self.access.ledger_id, existing=True)
        collector = Collector(journal, issuer, admission.publisher, Workspaces(journal.home))
        if task is not None:
            handed = collector.handoff_from_ledger(admission, task)
            return {"task": task, "base": handed.base, "workspace": str(handed.workspace.root)}
        decision = collector.complete(admission, result)
        return {"result": result, "collection": "EMPTY" if decision is None else decision.decision,
                "decision": None if decision is None else dataclasses.asdict(decision)}


def connect(ledger_id: str, repository: Path) -> Session:
    """A session over a ledger in the SSDS home, its trees read from ``repository``."""

    return Composition(ledger_id, repository).session()


#: SSDS operations mounted beside Core's commands; each joins when its owner exists.
SSDS_COMMANDS: tuple[CommandInfo, ...] = make_commands(connect)


class CommandCollision(RuntimeError):
    """Two command sets claim one command name."""


def command_name(info: CommandInfo) -> str:
    if info.name:
        return info.name
    return typer.main.get_command_name(info.callback.__name__)


def compose(*command_sets: tuple[str, Iterable[CommandInfo]]) -> typer.Typer:
    root = typer.Typer(
        name="ssds",
        help="SSDS: scientific software development orchestration; renders profile-correct stage prompts.",
        add_completion=False,
        no_args_is_help=True,
    )
    owners: dict[str, str] = {}
    for owner, commands in command_sets:
        for info in commands:
            name = command_name(info)
            if name in owners:
                raise CommandCollision(f"command {name!r} is claimed by {owners[name]} and {owner}")
            owners[name] = owner
            root.registered_commands.append(info)
    return root


def request_command(command: str, purpose: str) -> CommandInfo:
    """``ssds <command> --prepare RECORDS`` and ``ssds <command> --admit DIR`` (reading F121)."""

    def run(ledger: str = typer.Option(..., "--ledger", help="the ledger id in the SSDS home"),
            prepare: Path | None = typer.Option(None, "--prepare", help="a JSON array of records, each without id"),
            adopt: list[Path] | None = typer.Option(None, "--adopt", help="a JSON file of one adopted delta"),
            actor: str | None = typer.Option(None, "--actor", help="the human (human:SHA256:...) who signs"),
            admit: Path | None = typer.Option(None, "--admit", help="a prepared request's directory, signed"),
            repository: Path = typer.Option(Path("."), "--repository",
                                            help="the repository whose history the ledger names"),
            observed_ref: str | None = typer.Option(None, "--observed-ref", help="the branch the ledger observes"),
            rebind_observed_ref: bool = typer.Option(False, "--rebind-observed-ref",
                                                     help="observe another branch than before (recorded)")) -> None:
        try:
            if (prepare is None) == (admit is None):
                raise Refused("give exactly one of --prepare RECORDS and --admit DIR")
            composition = Composition(ledger, repository)
            if prepare is not None:
                if actor is None:
                    raise Refused("--prepare needs --actor, the human who will sign")
                try:
                    records = _read_json(prepare)
                    adopted = [_read_json(path) for path in adopt or []]
                except (OSError, ValueError) as exc:
                    raise Refused(f"cannot read the request's input: {exc}") from None
                directory, summary = composition.prepare(command, records, adopted, actor)
                typer.echo(summary + f"\nprepared in {directory}\nsign it with your own key:\n"
                           f"  ssh-keygen -Y sign -f <your key> -n ssds {directory / 'request-message.txt'}\n"
                           f"then admit it:\n  ssds {command} --ledger {ledger} --repository <repository> "
                           f"--observed-ref <branch> --admit {directory}")
                return
            if observed_ref is None:
                raise Refused("--admit needs --observed-ref, the branch the ledger observes")
            report = composition.admit_prepared(admit, observed_ref, rebind_observed_ref, command)
        except PASS_REFUSALS as exc:
            typer.echo(json.dumps({"refused": str(exc)}, indent=2, sort_keys=True))
            raise typer.Exit(1) from None
        typer.echo(json.dumps(report, indent=2, sort_keys=True))
        raise typer.Exit(0 if report.get("decision") == "ACCEPT" else 1)

    run.__doc__ = (f"{purpose}: --prepare writes an unsigned records-only request and its summary; --admit submits "
                   f"it once you have signed it. Nothing here signs: the key stays yours (F121).")
    return CommandInfo(name=command, callback=run)


#: §16.1's human forms under the Manual's names (§26.3; reading F121): no envelopes on the real ledger (F4).
REQUEST_COMMANDS: tuple[CommandInfo, ...] = (
    request_command("report", "Report a finding, amendment request, blocker or question"),
    request_command("submit", "Submit records of any other kind, adopting quarantined deltas with --adopt"),
    request_command("decide", "Record a gate or human decision"),
)

app = compose(("core", core_cli.app.registered_commands), ("ssds", SSDS_COMMANDS), ("requests", REQUEST_COMMANDS))

#: Phase F observes. The signed /3 fixture adds an explicit task executor collection handoff.
dispatcher_app = typer.Typer(name="dispatcher", help="The Dispatcher: what it would issue at the qualified head.",
                             no_args_is_help=True, add_completion=False)


@dispatcher_app.command("serve")
def dispatcher_serve(ledger: str = typer.Option(..., "--ledger", help="the ledger id in the SSDS home"),
                     repository: Path = typer.Option(Path("."), "--repository",
                                                     help="the repository whose history the ledger names"),
                     handoff_task: str | None = typer.Option(None, "--handoff-task", help="hand out an issued fixture task workspace"),
                     collect_result: str | None = typer.Option(None, "--collect-result",
                                                                help="collect after the fixture executor has stopped for this admitted result"),
                     observed_ref: str | None = typer.Option(None, "--observed-ref", help="the fixture integration branch"),
                     governed_repository: Path | None = typer.Option(None, "--governed-repository",
                                                                     help="governed repository excluded from fixture writes")) -> None:
    """Observe the qualified head, or run a signed shadow-fixture collection handoff."""

    try:
        composition = Composition(ledger, repository)
        if handoff_task is None and collect_result is None:
            if observed_ref is not None or governed_repository is not None:
                raise Refused("collection options require --handoff-task or --collect-result")
            report = composition.observe()
        else:
            if (handoff_task is None) == (collect_result is None) or observed_ref is None or governed_repository is None:
                raise Refused("supply one collection operation, --observed-ref and --governed-repository")
            report = composition.dispatcher_collection(observed_ref, governed_repository, handoff_task, collect_result)
            report["incident"] = composition.incident()
    except COLLECTION_REFUSALS as exc:
        typer.echo(json.dumps({"refused": str(exc)}, indent=2, sort_keys=True))
        raise typer.Exit(1) from None
    typer.echo(json.dumps(report, indent=2, sort_keys=True))
    raise typer.Exit(1 if "withheld" in report or report.get("collection") == "REJECT" else 0)


#: Admission's commands (Phase F step 10b): ``admission serve`` is observe-only on the real shadow ledger (F1, F120).
admission_app = typer.Typer(name="admission", help="Admission: observe the integration branch, append absorptions.",
                            no_args_is_help=True, add_completion=False)


@admission_app.command("serve")
def admission_serve(ledger: str = typer.Option(..., "--ledger", help="the ledger id in the SSDS home"),
                    repository: Path = typer.Option(Path("."), "--repository",
                                                    help="the repository whose history the ledger names"),
                    observed_ref: str = typer.Option(..., "--observed-ref", help="the branch the ledger observes"),
                    rebind_observed_ref: bool = typer.Option(False, "--rebind-observed-ref",
                                                             help="observe another branch than before (recorded)")
                    ) -> None:
    """One observe-only pass: absorb the observed branch's head if it moved, publishing nothing (F1, F120).

    Never rewrite the observed branch: a force-push rewinding it makes this command refuse until the branch again
    descends from the last observation (SD-64). A ledger holding such an absorption would carry a CRITICAL
    LATE_PUBLICATION integrity finding (catalogue §22.2), answered by a human decision (§22.3)."""

    try:
        report = Composition(ledger, repository).serve(observed_ref, rebind_observed_ref)
    except PASS_REFUSALS as exc:
        typer.echo(json.dumps({"refused": str(exc)}, indent=2, sort_keys=True))
        raise typer.Exit(1) from None
    typer.echo(json.dumps(report, indent=2, sort_keys=True))
    if "refused" in report:
        raise typer.Exit(1)


#: The records ``admission recover`` prepares and admits (Phase H HR15, HR26).
RECOVERY_KINDS = ("LEDGER_LOSS", "FORK_RESOLUTION", "WITNESS_SET_REDESIGNATION")


GENESIS_HELP = ("the digest of the ledger's genesis entry, from your own records: for a home that has none, where the replica "
                "is lost or damaged")


def _source_refusal(exc: Exception) -> str:
    """What is printed of a refused restore or recovery; with it, where the source holds entries that an admitted record
    abandoned, the finding and the obligation for each such record (Phase H HR33)."""

    surfaced = getattr(exc, "surfaced", ())
    shown = {} if not surfaced else {"findings": [dataclasses.asdict(f) for f, _ in surfaced],
                                     "obligations": [dataclasses.asdict(o) for _, o in surfaced]}
    return json.dumps({"refused": str(exc), **shown}, indent=2, sort_keys=True)


@admission_app.command("restore")
def admission_restore(ledger: str = typer.Option(..., "--ledger", help="the ledger id in the SSDS home"),
                      source: Path | None = typer.Option(None, "--from", help="the absolute path of a replica or clone"),
                      head: str | None = typer.Option(None, "--head", help="the entry commit to continue from; by "
                                                                          "default the source's own ledger head; without "
                                                                          "--from, an entry of a damaged replica, from "
                                                                          "before the damage"),
                      genesis: str | None = typer.Option(None, "--genesis", help=GENESIS_HELP)) -> None:
    """Continue the ledger from another copy of it, where that abandons nothing: no record, no signature.

    Where it would abandon anything, this refuses and names the record that takes (ssds admission recover). A replica that
    is lost or damaged is replaced; its folder is kept under another name."""

    try:
        if source is None and head is None:
            raise Refused("a restore needs --from, the copy to continue from, or --head, an entry of the damaged replica")
        report = Composition.recovering(ledger).restore(source, head, genesis)
    except RECOVERY_REFUSALS as exc:
        typer.echo(_source_refusal(exc))
        raise typer.Exit(1) from None
    typer.echo(json.dumps(report, indent=2, sort_keys=True))


def _print_preparation(command: str, ledger: str, directory: Path, summary: str, *,
                       namespace: str = "ssds", options: str = "") -> None:
    message = shlex.quote(str(directory / "request-message.txt"))
    typer.echo(f"{summary}\nprepared in {directory}\nsign it with your own key:\n"
               f"  ssh-keygen -Y sign -f <your key> -n {namespace} {message}\n"
               f"then admit it:\n  ssds admission {command} --ledger {shlex.quote(ledger)} "
               f"--admit {shlex.quote(str(directory))}{options}")


def _document_digest(path: Path) -> str:
    try:
        descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(descriptor, "rb") as stream:
            if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                raise OSError
            return "sha256:" + hashlib.file_digest(stream, "sha256").hexdigest()
    except OSError:
        raise Refused("cannot read --document as a private document file") from None


@admission_app.command("incident")
def admission_incident(action: str | None = typer.Argument(None, help="open, close or show"),
                       ledger: str = typer.Option(..., "--ledger", help="the ledger id in the SSDS home"),
                       actor: str | None = typer.Option(None, "--actor", help="the human (human:SHA256:...) who signs"),
                       exposed: list[str] | None = typer.Option(None, "--exposed", help="credential label, place or digest; "
                           "repeatable. A bare fingerprint looks like a secret: use a label or human:SHA256:…"),
                       at: int | None = typer.Option(None, "--at", help="the opening's entry position"),
                       outcome: str | None = typer.Option(None, "--outcome", help="ROTATED, RETIRED or ERROR"),
                       opening: str | None = typer.Option(None, "--opening", help="the opening's file digest"),
                       replaces: list[str] | None = typer.Option(None, "--replaces", help="a file digest; may be repeated"),
                       record: int | None = typer.Option(None, "--record", help="the notice or retirement entry position"),
                       account: list[str] | None = typer.Option(None, "--account", help="a line of the account; repeatable"),
                       document: Path | None = typer.Option(None, "--document", help="private document to name by digest"),
                       admit: Path | None = typer.Option(None, "--admit", help="the prepared incident's directory, signed")
                       ) -> None:
    """Prepare a private incident opening or closing for a human signature, take it in, or show open files."""

    try:
        composition = Composition.recovering(ledger)
        open_options = bool(exposed) or at is not None
        close_options = any(given is not None for given in (outcome, opening, record, document)) or replaces or account
        if admit is not None or action == "show":
            if (action is not None and admit is not None) or actor is not None or open_options or close_options:
                raise Refused("give either show or --admit DIR without preparation options")
            if admit is None:
                verdict = composition.incident_verdict()
                if verdict is not None and verdict.open_files and verdict.message is None:
                    verdict = dataclasses.replace(verdict, message="incident files after retirement")
                report = verdict.view if verdict is not None else None
            else:
                report = composition.admit_incident(admit)
            typer.echo(json.dumps(report, indent=2, sort_keys=True))
            return
        if action not in ("open", "close") or actor is None:
            raise Refused("give open or close with --actor, show, or --admit DIR")
        if action == "open" and (not exposed or close_options):
            raise Refused("open needs --exposed and takes no closing options")
        if action == "close" and (open_options or outcome not in ("ROTATED", "RETIRED", "ERROR")):
            raise Refused("close needs --outcome ROTATED, RETIRED or ERROR and takes no opening options")
        directory, summary = composition.prepare_incident(
            action.upper(), actor, exposed=exposed or (), at=at, outcome=outcome, opening=opening,
            replaces=replaces or (), account=account or (), record=record,
            document=None if document is None else _document_digest(document))
    except RECOVERY_REFUSALS + (OSError,) as exc:
        typer.echo(_source_refusal(exc))
        raise typer.Exit(1) from None
    _print_preparation("incident", ledger, directory, summary, namespace=INCIDENT_NAMESPACE)


OPERATOR_LIFECYCLES = ("KEY_LIFECYCLE", "REDACTION_NOTICE", "LINEAGE_RETIREMENT")


@admission_app.command("lifecycle")
def admission_lifecycle(kind: str | None = typer.Argument(None, help=" or ".join(OPERATOR_LIFECYCLES)),
                        ledger: str = typer.Option(..., "--ledger", help="the ledger id in the SSDS home"),
                        repository: Path = typer.Option(Path("."), "--repository", help="the observed product repository"),
                        observed_ref: str | None = typer.Option(None, "--observed-ref", help="the observed product branch"),
                        fields: Path | None = typer.Option(None, "--fields", help="the lifecycle fields as JSON"),
                        successor: str | None = typer.Option(None, "--successor", help="the qualified successor ledger id"),
                        actor: str | None = typer.Option(None, "--actor", help="the human (human:SHA256:...) who signs"),
                        admit: Path | None = typer.Option(None, "--admit", help="the prepared lifecycle's directory, signed")
                        ) -> None:
    """Prepare a key change, redaction notice or lineage retirement for a human to sign, or take the signed one in."""

    try:
        if (kind is None) == (admit is None):
            raise Refused("give exactly one of KIND, to prepare a record, and --admit DIR")
        composition = Composition(ledger, repository)
        if admit is not None:
            if any(given is not None for given in (observed_ref, fields, successor, actor)):
                raise Refused("--admit takes the record and observation from the prepared directory")
            typer.echo(json.dumps(composition.admit_lifecycle(admit), indent=2, sort_keys=True))
            return
        if kind not in OPERATOR_LIFECYCLES or actor is None:
            raise Refused("give a supported lifecycle kind and --actor, the human who will sign")
        if kind == "LINEAGE_RETIREMENT":
            if successor is None or fields is not None or observed_ref is not None:
                raise Refused("a retirement takes --successor and no --fields or --observed-ref")
            values = None
        else:
            if fields is None or observed_ref is None or successor is not None:
                raise Refused("a key change or notice needs --fields and --observed-ref")
            try:
                values = _read_json(fields)
            except (OSError, ValueError):
                raise Refused("cannot read --fields as a JSON file") from None
        directory, summary = composition.prepare_lifecycle(kind, actor, values, successor, observed_ref)
    except RECOVERY_REFUSALS + (OSError,) as exc:
        typer.echo(_source_refusal(exc))
        raise typer.Exit(1) from None
    _print_preparation("lifecycle", ledger, directory, summary,
                       options=f" --repository {shlex.quote(str(composition.repository))}")


@admission_app.command("recover")
def admission_recover(kind: str | None = typer.Argument(None, help=" or ".join(RECOVERY_KINDS)),
                      ledger: str = typer.Option(..., "--ledger", help="the ledger id in the SSDS home"),
                      source: Path | None = typer.Option(None, "--from", help="continue from this replica or clone (an "
                                                                              "absolute path), not from the replica"),
                      head: str | None = typer.Option(None, "--head", help="the entry commit of --from to continue from; "
                                                                         "without --from, the replica's entry before the "
                                                                         "unfinished recovery records to drop, or "
                                                                         "before its first faulty entry"),
                      witnesses: Path | None = typer.Option(None, "--witnesses", help="a new witness set, as JSON: for a "
                                                                                      "redesignation, or a loss"),
                      lost: list[str] | None = typer.Option(None, "--lost", help="state that a witness set is lost for "
                                                                                 "good: the digest of the entry that put "
                                                                                 "it in force, or of the set itself, as a "
                                                                                 "refusal shows it; or that no copy of the "
                                                                                 "ledger continues after an entry that "
                                                                                 "cannot be read, by its digest; may be "
                                                                                 "repeated"),
                      actor: str | None = typer.Option(None, "--actor", help="the human (human:SHA256:...) who signs"),
                      genesis: str | None = typer.Option(None, "--genesis", help=GENESIS_HELP),
                      admit: Path | None = typer.Option(None, "--admit", help="a prepared recovery's directory, signed")
                      ) -> None:
    """Prepare a LEDGER_LOSS, FORK_RESOLUTION or WITNESS_SET_REDESIGNATION for a human to sign, or --admit the signed one.

    Preparing moves and imports nothing. What the record abandons is abandoned for good: read the summary and the
    qualification report before you sign. Nothing here signs: the key stays yours. With --from, admit it before any
    other command starts on this ledger: an ordinary start may complete what a crash interrupted, on the replica's side."""

    try:
        if (kind is None) == (admit is None):
            raise Refused("give exactly one of KIND, to prepare a record, and --admit DIR")
        if admit is not None:
            if any(given is not None for given in (source, head, actor, witnesses)) or lost:
                raise Refused("--admit takes everything but --genesis from the prepared record")
            typer.echo(json.dumps(Composition.recovering(ledger).admit_recovery(admit, genesis), indent=2, sort_keys=True))
            return
        if kind not in RECOVERY_KINDS:
            raise Refused(f"this KIND is not prepared here: only {' or '.join(RECOVERY_KINDS)}")
        if actor is None:
            raise Refused("preparing a record needs --actor, the human who will sign")
        if genesis is not None and source is None and head is None:
            raise Refused("--genesis says which ledger another copy must be of: name that copy with --from")
        directory, summary = Composition.recovering(ledger).prepare_recovery(kind, actor, source, head, witnesses, lost or (),
                                                                             genesis)
    except RECOVERY_REFUSALS as exc:
        typer.echo(_source_refusal(exc))
        raise typer.Exit(1) from None
    _print_preparation("recover", ledger, directory, summary,
                       options="" if genesis is None else f" --genesis {genesis}")


#: The MCP transport (Phase F step 8f, reading F70): JSON-RPC 2.0 over stdio, the CLI's operations through ``connect``.
mcp_app = typer.Typer(name="mcp", help="The MCP transport over stdio.", no_args_is_help=True, add_completion=False)


@mcp_app.command("serve")
def mcp_serve() -> None:
    """Serve the Interface's operations over MCP on stdin and stdout until the input ends."""

    import sys

    from ssds.interface.mcp import serve

    serve(connect, sys.stdin.buffer, sys.stdout)  # bytes: an undecodable line is a parse error, not a crash


for group in ("admission", "dispatcher", "mcp"):
    if any(command_name(info) == group for info in app.registered_commands):
        raise CommandCollision(f"command {group!r} is claimed twice")
app.add_typer(mcp_app, name="mcp")
app.add_typer(dispatcher_app, name="dispatcher")
app.add_typer(admission_app, name="admission")


def main() -> int:
    return core_cli.main(app)
