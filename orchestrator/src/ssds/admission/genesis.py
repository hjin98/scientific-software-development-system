"""Admission's genesis path (Manual §19.9; catalogue §19.9, §21.3, §22.4, §23.3).

Procedure: build the genesis entry and ``Σ_0`` in an isolated workspace in the
SSDS home; validate every declaration, static check, trust root and witness
reachability; obtain the human gate; append and admit the entry under its own
quorum; only then is the ledger an identity derivation may read as current. A
genesis that fails validation publishes nothing.

A shadow genesis declares every subject ``LEGACY(p)`` or ``UNGOVERNED``, a
witness model meeting ``q_a + r > N + f``, and carries the human gate: an SSH
signature, by a registered human key under namespace ``ssds``, over one line
naming the genesis digest. The human holds that key; Admission never sees it.

Operator data lives in the SSDS home (Manual §26.3): the dedicated ledger
repository (catalogue §21.5 option (ii)), the file witness, the Admission host
key, the high-water mark and the genesis workspace. Nothing is written to the
product repository, whose baseline commit is only read.
"""

from __future__ import annotations

import contextlib
import hashlib
import json
import os
import secrets
import stat
import tomllib
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from ssds.derivation import trust_roots
from ssds.ledger import qualification as resources  # the home's resource limits (GR57, GR58)
from ssds.core.api.v1 import canonical_json
from ssds.derivation import Policy, baseline_structure, genesis_structure_problems, pem_root_problems
from ssds.ledger.append import (AppendFailed, AppendRefused, HostKey, append_entry, create_ledger_repository, import_commits,
                               import_estimate, retain, write_checkpoint)
from ssds.ledger.qualification import (
    RETIREMENT_FILE,
    Checkpoint,
    FileWitness,
    GitWitness,
    HighWaterStore,
    Home,
    HomeRefused,
    WitnessModel,
    WitnessSpec,
    checkpoint_body,
    checkpoint_message,
    currentness,
    deployment,
    git_place,
    publish_private,
    witness_object,
)
from ssds.ledger.read import (
    SUPPORTED_SYSTEMS,
    SYSTEM_RULESET,
    LedgerEntry,
    entry_commits,
    entry_violations,
    human_key_id,
    is_digest,
    ledger_head,
    ledger_ref,
    read_chain,
    is_unit,
    record_violations,
    verify_sshsig,
    with_id,
)
from ssds.ledger.restore import settle_replacement
from .checks import CREDENTIAL_PATTERNS, ENTROPY_BITS, _TOKEN, _entropy, genesis_refusal, guarded_member, secret_detected
from .loss import misplaced, new_model, overlap
from .request import AdmissionHalted

SHADOW_MODES = ("LEGACY", "UNGOVERNED")
DEFAULT_POLICY = b"schema = 1\n"
#: The analyzer set the system ruleset pins (catalogue §5.9), recorded with the genesis by digest; the PEM reader
#: joined it at gate-lift L2a (C3 (a), SD-149), so a genesis prepared since pins it. Derivation resolves the digest
#: against its table of known system sets (``State.analyzer_set``).
SYSTEM_ANALYZERS = ("ssds.analyzer.python/1", "ssds.analyzer.pem/1")


def _policy_non_values(text: str, values: list[str] | None = None) -> str:
    """Mask string *values* lexically; leave keys, syntax and comments intact.

    This is a lexical projection, not a TOML parser. Decoded values are checked separately by the existing
    detector. Track statement/array state so quoted table keys cannot acquire a value's identity exemption.
    """

    projected = list(text)
    pos, depth = 0, 0
    in_value = header = False
    while pos < len(text):
        char = text[pos]
        if char == "#":
            end = text.find("\n", pos)
            pos = len(text) if end < 0 else end
            continue
        if char in "\"'":
            start = pos
            triple = text.startswith(char * 3, pos)
            pos += 3 if triple else 1
            while pos < len(text):
                if char == '"' and text[pos] == "\\":
                    pos += 2  # escaped quotes (and escaped backslashes) cannot end a basic string
                elif text.startswith(char * (3 if triple else 1), pos):
                    pos += 3 if triple else 1
                    if triple:  # TOML permits one or two quotes immediately before the closing delimiter
                        for _ in range(2):
                            if pos < len(text) and text[pos] == char:
                                pos += 1
                    break
                else:
                    pos += 1
            following = pos
            while following < len(text) and text[following] in " \t":
                following += 1
            is_key = header or (following < len(text) and text[following] in ".=")
            if not is_key:
                if values is not None:
                    values.append(text[start:pos])
                projected[start:pos] = ["\n" if c == "\n" else " " for c in text[start:pos]]
            continue
        if char == "[" and not in_value and depth == 0:
            header = True
        if char in "[{":
            depth += 1
        elif char in "]}":
            depth -= 1
        elif char == "=":
            in_value = True
        elif char == "\n" and depth == 0:
            in_value = header = False
        pos += 1
    return "".join(projected)


def raw_policy_object_hit(policy: bytes) -> bool:
    """Scan malformed policy without mistaking complete string-value identities for secrets.

    Parse each lexical string separately, so broken surrounding TOML cannot give comments,
    keys or embedded credential substrings a whole-value identity exemption. Unsafe/undecoded
    policy bytes still follow the caller's withholding rule.
    """

    text = policy.decode("utf-8", "replace")
    values: list[str] = []
    non_values = _policy_non_values(text, values)
    decoded = []
    for literal in values:
        try:
            decoded.append(tomllib.loads("value = " + literal)["value"])
        except (ValueError, RecursionError):
            decoded.append(literal)
    return any(p.search(text) for p in CREDENTIAL_PATTERNS) or secret_detected(decoded) or any(
        _entropy(token) >= ENTROPY_BITS for token in _TOKEN.findall(non_values))


def _decoded_keys(value: Any) -> list[str]:
    """Every table key in a decoded TOML document, nested tables and tables inside arrays included."""

    if isinstance(value, Mapping):
        return [k for key, item in value.items() for k in (key, *_decoded_keys(item))]
    if isinstance(value, list):
        return [k for item in value for k in _decoded_keys(item)]
    return []


def policy_object_hit(policy: bytes) -> bool:
    """SD-286's scan of a genesis policy object's bytes (raises on bytes that are not UTF-8 TOML)."""

    text = policy.decode("utf-8")
    decoded = tomllib.loads(text)  # only valid TOML reaches the lexical projection
    raw_hit = any(pattern.search(text) for pattern in CREDENTIAL_PATTERNS)
    value_hit = secret_detected(decoded)
    # Non-values have no digest/identity exemption, including substrings in comments or quoted keys.
    non_value_hit = any(_entropy(token) >= ENTROPY_BITS for token in _TOKEN.findall(_policy_non_values(text)))
    # Keys are non-values too, also once decoded: an escaped quoted key must not take a value's identity exemption.
    key_hit = any(_entropy(token) >= ENTROPY_BITS for key in _decoded_keys(decoded) for token in _TOKEN.findall(key))
    return raw_hit or value_hit or non_value_hit or key_hit


def analyzers_object_hit(analyzers: bytes) -> bool:
    """SD-286's scan of a genesis analyzers object: canonical JSON, checked as parsed."""

    return secret_detected(json.loads(analyzers))


def _object_problems(policy: bytes, analyzers: bytes) -> list[str]:
    """§24.1(2), SD-286: check exactly the objects genesis will retain, before any Git write."""

    problems = ["SECRET_DETECTED in the policy object"] if policy_object_hit(policy) else []
    if analyzers_object_hit(analyzers):
        problems.append("SECRET_DETECTED in the analyzers object")
    return problems


def genesis_object_check(genesis: Any, digest: str, data: bytes) -> str | None:
    """The §24.1 result of an object a genesis entry retained (C1 addendum §4.3 with §6 (b); SD-285, SD-286).

    SD-286's entry scan rerun over the object's actual bytes, in the role the signed genesis record's ruleset gives
    that digest (its policy or its analyzers): ``"HIT"`` or ``"NO_HIT"``, whatever the ledger's age or the code that
    admitted it. ``None`` (no result) for any other object, or for bytes the scan cannot read."""

    ruleset = genesis.get("ruleset") if isinstance(genesis, Mapping) else None
    if not isinstance(ruleset, Mapping):
        return None
    try:
        if digest == ruleset.get("policy"):
            hit = policy_object_hit(data)
        elif digest == ruleset.get("analyzers"):
            hit = analyzers_object_hit(data)
        else:
            return None
    except (ValueError, UnicodeDecodeError, TypeError, RecursionError):
        return None
    return "HIT" if hit else "NO_HIT"


# -- the genesis record's own checks --------------------------------------------------------------


#: The members of the six tree scope terms (catalogue §1.3); a scope term with any other member is a pin (GR35).
_TREE_TERM_MEMBERS = frozenset({"path", "prefix", "file", "heading", "symbol", "anchor"})


def _pins(structure: Any) -> list[Any]:
    """The genesis structure's pins: only they are scanned for secrets, so a tree-only genesis is refused for
    nothing it was not refused for before (check of 8a's repair, R-B3)."""

    units = structure.get("units") if isinstance(structure, Mapping) else None
    return [term for unit in (units.values() if isinstance(units, Mapping) else ()) if isinstance(unit, Mapping)
            for term in (unit.get("scope") if isinstance(unit.get("scope"), list) else ())
            if isinstance(term, Mapping) and set(term) - _TREE_TERM_MEMBERS]


def _refusal(genesis: Any) -> str | None:
    """Why a genesis record, or what was given for one, may not enter the ledger for a text it holds (Phase H H7R4)."""

    fields = genesis.get("fields") if isinstance(genesis, Mapping) else None
    structure = fields.get("structure") if isinstance(fields, Mapping) else None
    units = structure.get("units") if isinstance(structure, Mapping) else None
    if not isinstance(units, Mapping):
        return genesis_refusal(genesis, genesis)
    own = {name: {**unit, "scope": [None if isinstance(term, Mapping) and not set(term) - _TREE_TERM_MEMBERS else term
                                    for term in unit["scope"]]}
           if isinstance(unit, Mapping) and isinstance(unit.get("scope"), list) else unit for name, unit in units.items()}
    return genesis_refusal(genesis, {**genesis, "fields": {**fields, "structure": {**structure, "units": own}}})


def genesis_violations(genesis: Mapping[str, Any]) -> list[str]:
    """The genesis record's own checks: the uncovered region owned (§1.8, A9), shadow modes, the witness model,
    the human approval (catalogue §19.9)."""

    problems: list[str] = []
    fields = genesis["fields"]
    try:
        problems += genesis_structure_problems(fields["structure"])
    except (KeyError, TypeError, ValueError) as exc:
        problems.append(f"structure: {exc}")
    if secret_detected(_pins(fields.get("structure"))):  # §25.4 for every pin entering the ledger (GR35)
        problems.append("SECRET_DETECTED in a pin")
    if secret_detected(fields.get("repositories") or []):  # the same scan for the declared locators (SD-146)
        problems.append("SECRET_DETECTED in a repository locator")
    if guarded_member(genesis):  # L8e's member guards on every entry path (gate-lift plan revision 144)
        problems.append("the genesis carries a member Admission does not yet accept (L8e's member guard)")
    for subject, mode in fields["modes"].items():
        if mode.get("mode") not in SHADOW_MODES:
            problems.append(f"shadow genesis declares {subject} {mode.get('mode')}; only LEGACY or UNGOVERNED")
    try:
        WitnessModel.from_json(fields["witnesses"]).validate()
    except (KeyError, TypeError, ValueError) as exc:
        problems.append(f"witness model: {exc}")
    approval = fields["approval"]
    humans = {human_key_id(k["public_key"]): k["public_key"] for k in fields["trust_roots"].get("human_keys", [])}
    key = humans.get(approval.get("key_id"))
    if key is None:
        problems.append("the genesis approval key is not a registered human key")
    elif not verify_sshsig(key, genesis_approval_message(genesis), approval.get("signature", "")):
        problems.append("the genesis approval signature does not verify")
    return problems


def genesis_proposal(genesis: Mapping[str, Any]) -> dict[str, Any]:
    """The genesis record as the human gate approves it: without its id and approval."""

    fields = {k: v for k, v in genesis["fields"].items() if k != "approval"}
    return {k: (fields if k == "fields" else v) for k, v in genesis.items() if k != "id"}


def genesis_digest(genesis: Mapping[str, Any]) -> str:
    return "sha256:" + hashlib.sha256(canonical_json(genesis_proposal(genesis))).hexdigest()


def genesis_approval_message(genesis: Mapping[str, Any]) -> bytes:
    """The exact bytes the human signs: one line naming the genesis digest."""

    return f"ssds genesis {genesis_digest(genesis)}\n".encode("ascii")


# -- the SSDS home layout ------------------------------------------------------------------------------


class AdmissionHome(Home):
    """The SSDS home as Admission uses it: the ledger store's operator tree, plus Admission's own files, its
    admission key and a ledger's genesis workspace, which only Admission and the operator script reach."""

    #: The files of a ledger's genesis workspace.
    WORKSPACE_FILES = ("proposal.json", "objects.json", "approval-message.txt", "source.json", "report.json",
                       "derivation.json", "retirement.json", "retirement-message.txt")  # the last two: step 7a

    def admission_key(self, ledger_id: str) -> Path:
        self.check_ledger_id(ledger_id)
        return self._file("keys", "admission", f"{ledger_id}.ed25519")

    def workspace(self, ledger_id: str) -> Path:
        self.check_ledger_id(ledger_id)
        return self._inside("genesis", ledger_id)

    def workspace_file(self, ledger_id: str, name: str) -> Path:
        self.check_ledger_id(ledger_id)
        if name not in self.WORKSPACE_FILES:
            raise HomeRefused(f"{name} is not a genesis workspace file")
        return self._file("genesis", ledger_id, name)

    def write_workspace(self, ledger_id: str, name: str, data: bytes) -> Path:
        path = self.workspace_file(ledger_id, name)
        resources.check_disk(self.root, len(data), f"writing the genesis draft {name}")  # GR58, SB1
        try:
            publish_private(path, data)
        except OSError as why:
            raise GenesisRefused([f"the genesis workspace write of {path} failed: {why}"]) from None
        return path

    def judged(self, ledger_id: str, record_id: str) -> Path:
        """This Admission's note of one ``FORK_RESOLUTION`` its gate judged (Phase H HR11): one small file each."""

        self.check_ledger_id(ledger_id)
        if not is_digest(record_id):
            raise HomeRefused(f"{record_id!r} is not a record id")
        return self._file("state", ledger_id, "judged", record_id.removeprefix("sha256:") + ".json")

    def _check_paths(self, ledger_id: str) -> None:
        super()._check_paths(ledger_id)
        self.admission_key(ledger_id), self.workspace(ledger_id)
        for name in self.WORKSPACE_FILES:
            self.workspace_file(ledger_id, name)


#: What a refusal for the key begins with while the ledger ref has not moved (Phase H H7R1).
NOTHING_SIGNED = "Nothing was signed or appended."
_NOT_EXTENDED = "No other key is accepted. Without it the ledger can be read and restored, but not extended."


class KeyUnusable(AdmissionHalted):
    """The Admission key cannot sign now (Phase H H7R1). The message begins with ``told``, what is true at that moment;
    ``case`` is the rest: what is wrong, the ledger, the file and the key ids that are known."""

    def __init__(self, case: str, told: str = NOTHING_SIGNED) -> None:
        super().__init__(f"{told} {case}")
        self.case = case


def host_key(home: "AdmissionHome", ledger_id: str) -> HostKey:
    """The project's Admission host key, held only in private operator state (catalogue §23.2): the one that is there,
    or a new one. Only the preparation of a genesis makes it, under the writer's lock (Phase H H7R1); everything else
    loads it (:func:`signing_key`). A file that is there is never replaced."""

    path = home.admission_key(ledger_id)
    if not os.path.lexists(path):
        data = HostKey.generate().private_bytes()
        resources.check_disk(home.root, len(data), "writing the Admission host key")  # GR58: a retry reuses it
        path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        with contextlib.suppress(AppendFailed):  # another file came first: it is the one that is loaded
            retain(path.parent, path.name, data)
    return signing_key(home, ledger_id)


def signing_key(home: "AdmissionHome", ledger_id: str, known: Iterable[str] | None = None,
                missing: str = _NOT_EXTENDED) -> HostKey:
    """The Admission host key, read from its file and never made (Phase H H7R1): a regular file of this user, private to
    them, that holds one of the keys ``known`` from the genesis. Without ``known`` there is no genesis yet, and any key
    is taken. ``missing`` ends the message for a file that is not there."""

    path, known = home.root / "keys" / "admission" / f"{ledger_id}.ed25519", None if known is None else set(known)

    def unusable(case: str) -> KeyUnusable:
        ids = f"key {', '.join(sorted(known))}" if known else (
            f"no id of its key is known here; a genesis prepared before names it in "
            f"{home.root / 'genesis' / ledger_id / 'proposal.json'}")
        return KeyUnusable(f"{case} (Ledger {ledger_id}, file {path}, {ids})")

    try:
        descriptor = os.open(home.admission_key(ledger_id), os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except FileNotFoundError:
        raise unusable("The Admission key of this ledger is not in this home. Put the original file back from your "
                       f"backup. {missing}") from None
    except (HomeRefused, OSError) as why:
        raise unusable(f"The Admission key cannot be opened: {why}.") from None
    try:
        info = os.fstat(descriptor)
        if not stat.S_ISREG(info.st_mode):
            raise unusable("The Admission key is not a regular file.")
        if info.st_uid != os.geteuid():
            raise unusable("The file of the Admission key belongs to another user.")
        if stat.S_IMODE(info.st_mode) & 0o077:
            raise unusable(f"The file of the Admission key is open to others ({oct(stat.S_IMODE(info.st_mode))}): "
                           f"chmod 600 {path}. If this file system keeps no modes, move the home to one that does.")
        data = os.read(descriptor, 33)
    finally:
        os.close(descriptor)
    try:
        key = HostKey.from_private_bytes(data)
    except ValueError:
        raise unusable("The file of the Admission key holds no Ed25519 key.") from None
    if known is not None and key.key_id not in known:
        raise unusable(f"This file holds key {key.key_id}, which this ledger does not know. Move it aside, do not delete "
                       "it, and put the original back.")
    return key


def _put_back(home: "AdmissionHome", ledger_id: str) -> None:
    """Settle a replacement of the ledger's repository that a crash interrupted: that ledger exists (Phase H HR31)."""

    try:
        settle_replacement(home.ledger_repository(ledger_id))
    except (OSError, AppendFailed) as why:
        raise HomeRefused(f"an interrupted replacement of the ledger's repository cannot be settled: {why}") from None


def _existing(home: "AdmissionHome", ledger_id: str) -> str | None:
    """What this home shows of a ledger ``ledger_id`` that was already there: its repository, a high-water mark or a
    pinned genesis, or that one of these cannot be read; None when it shows nothing. It says so only for as long as the
    writer's lock is held."""

    repository = home.ledger_repository(ledger_id)
    if repository.exists() or repository.is_symlink():
        return _already(home, ledger_id)
    return _admitted_before(home, ledger_id)


def _already(home: "AdmissionHome", ledger_id: str) -> str:
    return (f"ledger {ledger_id} already exists at {home.ledger_repository(ledger_id)}: a genesis creates its own ledger "
            "repository and never writes into an existing one")


def _admitted_before(home: "AdmissionHome", ledger_id: str) -> str | None:
    """The part of :func:`_existing` that only an admitted genesis leaves: the mark and the pin."""

    try:
        if home.high_water(ledger_id).get() is not None:
            return f"this host already keeps a high-water mark for {ledger_id}: that ledger existed here"
        if home.pinned(ledger_id) is not None:  # nor a pin, which would make a new chain another ledger's (HR10)
            return f"this host already pins a genesis for {ledger_id}: that ledger existed here"
    except HomeRefused as why:
        return str(why)
    return None


def kept_for_ledger(names: Iterable[str]) -> list[str]:
    """Those of a witness's files ``names`` that hold something for the ledger (Phase H HR19); a write that was cut leaves
    others."""

    return [name for name in names if name.endswith((".json", ".notice")) or name == RETIREMENT_FILE]


#: Why a new ``FILE`` witness without the ledger's folder is refused, and how a place for one is made (Phase H H3R8). The
#: commands never name the refused place: a medium that belongs there may hold this ledger.
_NO_FOLDER = ("The new witness {0!r} at `{1}` has no folder for this ledger, so it does not answer. Do not make one there: "
              "this place may have kept this ledger. Choose a new place. Mount the medium, and see that `findmnt -T <a "
              "folder on it>` names it. There run `mkdir \"NEW\" && mkdir \"NEW/{2}\"`, where NEW is a folder that does not "
              "exist yet. If the first `mkdir` fails, choose another name. Then name NEW as the witness's location.")


def _astray(w: WitnessSpec, witness: FileWitness | GitWitness | None, model: WitnessModel, ledger_id: str,
            home: Path) -> list[str]:
    """Why ``w`` of ``model`` lies where a new witness may not (HR19; Phase H H3R9)."""

    wrong = [] if w.kind == "LOG" else misplaced(w, [o for o in model.witnesses if o != w], home)
    if isinstance(witness, FileWitness) and os.path.islink(witness.directory(ledger_id)):  # no error where untold
        wrong.append("keeps this ledger's folder behind a link")
    return wrong


def reaching(model: WitnessModel, name: str, repository: Path) -> list[str]:
    """Which witnesses of a new set do not lie apart from ``repository``, called ``name``, or its Git common directory
    (Phase H H3R9)."""

    try:
        common = git_place(repository, "--git-common-dir")
    except OSError as why:
        return [f"{name} {repository} cannot be examined: {why}"]
    if common is None:
        return [f"{name} {repository} cannot be examined"]
    return [f"the new witness {w.id!r} at {w.location} is, contains or lies in {name} {place}"
            for w in model.witnesses for place in dict.fromkeys((repository.resolve(), common))
            if overlap(Path(w.location), place)]


def unfit(model: WitnessModel, files: Mapping[WitnessSpec, FileWitness | GitWitness], ledger_id: str,
          home: Path) -> list[str]:
    """Why a new set cannot be put in force now (HR19; Phase H H3R9): each of its witnesses, ``files`` being those this host
    reaches, answers from the place it names, and holds nothing for the ledger, readable or not; and a repository serves
    witnesses alone."""

    problems = []
    for w in model.witnesses:
        witness = files.get(w)
        names = None if witness is None else witness.names(ledger_id)
        problems += [f"the new witness {w.id!r} at {w.location} {why} (§23.8)"
                     for why in _astray(w, witness, model, ledger_id, home)]
        if w.kind == "FILE" and isinstance(witness, FileWitness) and witness.unmounted(ledger_id):
            problems.append(_NO_FOLDER.format(w.id, w.location, ledger_id))
        elif names is None:
            problems.append(f"the new witness {w.id!r} does not answer (§23.8)")
        elif kept_for_ledger(names):
            problems.append(f"the new witness {w.id!r} already holds something for this ledger (§23.8)")
        elif isinstance(witness, GitWitness) and (why := witness.shared(ledger_id)) is not None:
            problems.append(f"the new witness {w.id!r} at {w.location} {why} (§23.8)")
    return problems


def _default(home: "AdmissionHome", model: WitnessModel) -> bool:
    """Whether ``model`` is the default one of a genesis, whose only witness is this home's own folder ``witness``: H3R8
    holds for it, and H3R9 is not asked (Phase H H3R11)."""

    return [w.kind for w in model.witnesses] == ["FILE"] and os.path.isabs(model.witnesses[0].location) \
        and os.path.realpath(model.witnesses[0].location) == os.path.realpath(home.witness_root)


def _objects(model: WitnessModel, locks: Sequence[int] = ()) -> dict[WitnessSpec, FileWitness | GitWitness]:
    return {w: found for w in model.witnesses if (found := witness_object(w, locks)) is not None}


def _unfit_first(home: "AdmissionHome", ledger_id: str, model: WitnessModel, locks: Sequence[int],
                 product: Path) -> list[str]:
    """Why the set that a genesis names cannot hold it, before there is an entry (Phase H H3R9, H3R11): as any new set, and
    no witness lies at the product's repository or its common directory."""

    return unfit(model, _objects(model, locks), ledger_id, home.root) \
        + reaching(model, "the product's repository", product)


def _altered(witness: FileWitness | GitWitness, ledger_id: str, held: list[str], checkpoint: Checkpoint) -> str | None:
    """The first of the files ``held`` at ``witness`` that is not ``checkpoint``, whole and in its exact bytes; None where
    it is the only one (H4R2)."""

    with contextlib.suppress(OSError):  # one that cannot be read is not known to be it
        if held == [checkpoint.name] and witness.stored(ledger_id, checkpoint.name) == canonical_json(checkpoint.to_json()):
            return None
    return next((name for name in held if name != checkpoint.name), checkpoint.name)


def _lacking(home: "AdmissionHome", ledger_id: str, model: WitnessModel, locks: Sequence[int],
             checkpoint: Checkpoint) -> dict[WitnessSpec, FileWitness | GitWitness]:
    """The witnesses that answer and hold nothing of the genesis whose entry is there (Phase H H3R11). Refused unless each
    is silent, holds nothing or holds the entry's ``checkpoint`` alone, enough answer, and each that does lies where a new
    one may and serves witnesses alone. A ref of this ledger whose tree is empty holds nothing."""

    problems, answer, lacking = [], 0, {}
    for w, witness in _objects(model, locks).items():
        if witness.read(ledger_id) is None:
            problems += [file.at(w) for file in witness.unread]
            continue
        answer += 1
        wrong = _astray(w, witness, model, ledger_id, home.root)
        if isinstance(witness, GitWitness) and (why := witness.shared()) is not None:
            wrong.append(why)
        held = kept_for_ledger(witness.names(ledger_id) or ())
        if not held:
            lacking[w] = witness
        elif (other := _altered(witness, ledger_id, held, checkpoint)) is not None:
            wrong.append(f"holds {other!r}, which does not read as the checkpoint that this host signs for this genesis")
        problems += [f"the witness {w.id!r} at {w.location} {why}" for why in wrong]
    if answer < model.r:
        problems.append(f"{answer} of its witnesses answer, and {model.r} must")
    if problems:
        raise GenesisRefused([f"The genesis of {ledger_id} is in the ledger and cannot be finished now: {'; '.join(problems)}. "
                              "This command changed nothing."])
    return lacking


def _folder_problem(home: "AdmissionHome", ledger_id: str, checkpoint: Checkpoint | None = None) -> str | None:
    """Why the witness of a genesis is not taken for one that holds nothing, or None (Phase H H3R8). Only the folder that
    the first preparation made shows that, and only by listing as empty: a missing one means that its medium is away, that
    it is lost, or that the preparation ended before it was made. One that cannot be written is refused here, before
    anything is. Once the ledger ref is there, the witness may hold the entry's ``checkpoint``, whole, and nothing else
    for this ledger (H4R2)."""

    folder = home.witness_directory(ledger_id)
    witness = FileWitness(home.witness_root)
    held = witness.names(ledger_id)
    if held is not None and checkpoint is not None:
        held = kept_for_ledger(held)
        other = _altered(witness, ledger_id, held, checkpoint) if held else None
        if held and other is None:
            return None
        if held:
            return (f"The witness's folder {folder} holds {other!r}, which does not read as the checkpoint that this host "
                    "signs for this genesis. This command changed nothing. Change nothing, keep every copy, and ask.")
    if held:
        return f"The witness's folder {folder} is not empty, it holds {held[0]!r}. Use another ledger id."
    if held is not None:
        return None if os.access(folder, os.W_OK | os.X_OK) else (
            f"The witness's folder {folder} cannot be written. Give yourself that right (chmod 700) and repeat the command.")
    if os.path.lexists(folder):
        return f"The witness's folder {folder} cannot be listed."
    with contextlib.suppress(OSError, ValueError, KeyError, TypeError):  # no preparation that can be read: as below
        last = json.loads(home.workspace_file(ledger_id, "proposal.json").read_bytes())
        if not _default(home, WitnessModel.from_json(last["fields"]["witnesses"])):
            return (f"Ledger {ledger_id} was prepared here with a named witness set, so its default witness has no "
                    "folder. Prepare it with that set again, or use another ledger id.")
    return (f"The witness's folder {folder} is missing. Its medium may be away, the folder may have been lost, or a "
            f"preparation may have stopped before creating it. If a medium belongs at `{home.witness_root}`, mount it and "
            "repeat the command. Do not make the folder. If it is still missing then, use another ledger id.")


def _make_folder(folder: Path) -> None:
    """The ledger's own folder at the witness of its genesis, and the witness's root where that is missing, durably."""

    folder.parent.mkdir(exist_ok=True, mode=0o700)
    folder.mkdir(mode=0o700)
    root = os.open(folder.parent, os.O_RDONLY)
    try:
        os.fsync(root)
    finally:
        os.close(root)


def signing_conditions(home: "AdmissionHome", ledger_id: str, witnesses: Mapping[str, Any] | None = None) -> str:
    """What the signer of a genesis is asked, for a home without a trace of a ledger cannot show it (Phase H H3R8), with
    the set that it names, unless that is the default one (H3R11)."""

    model = None if witnesses is None else WitnessModel.from_json(witnesses)
    if model is not None and not _default(home, model):
        said = deployment(model, home.root)
        return (f"The witnesses are {', '.join(f'{w.id!r} ({w.kind}) at `{w.location}`' for w in model.witnesses)}. "
                f"{model.deployment_class} supposes: {said['premise']}. SSDS does not show that: {said['reason']}. Sign only "
                "if this ledger id was never used before, if each medium that belongs at these places is mounted now, and "
                "if these stores serve SSDS alone. If you cannot tell, do not sign: use another ledger id.")
    return (f"The witness is the folder `{home.witness_directory(ledger_id)}`. Sign only if this ledger id was never used "
            f"before, and if a medium that belongs at `{home.witness_root}` is mounted now. If you cannot tell, do not "
            "sign: use another ledger id.")


# -- preparing a genesis -------------------------------------------------------------------------------


TreeSource = Callable[[str], Mapping[str, Any]]


@dataclass(frozen=True)
class GenesisSpec:
    """What a genesis declares; Admission fills in trust roots, witnesses, ruleset and ``Σ_0``."""

    project: str
    ledger_id: str
    product_repository: Path
    baseline_commit: str
    human_keys: tuple[str, ...]  # OpenSSH ssh-ed25519 public key lines: the human authentication trust roots
    protocol: str  # the document-controlled protocol p the shadow genesis is taken under (its ``governs``)
    modes: Mapping[str, Mapping[str, Any]]  # per subject, and "*" for subjects declared later
    manifest_path: str = ".ssds/manifest.toml"
    policy_path: str = ".ssds/policy.toml"
    deployment_class: str = "LOCAL_TRUST"
    recorded_at: str | None = None  # default: now, in UTC
    #: The repository identities the ledger declares (SD-146; Manual §19.9), exact locators, never normalized; None
    #: declares none and leaves the field out, the one spelling of "none declared" (an empty list is refused).
    repositories: tuple[str, ...] | None = None
    #: the witness model in the JSON form ``recover --witnesses`` reads, of this ``deployment_class`` (Phase H H3R11); None
    #: declares the one ``FILE`` witness of the home
    witnesses: Mapping[str, Any] | None = None
    system: str = SYSTEM_RULESET  # Operators use the default; isolated fixtures can select a supported opt-in system.


@dataclass(frozen=True)
class Prepared:
    ledger_id: str
    genesis: dict[str, Any] | None  # the record without approval; None when validation refused it
    digest: str | None
    message: bytes | None  # the exact bytes the human signs
    problems: tuple[str, ...]
    findings: tuple[str, ...]
    workspace: Path | None  # None when the ledger id itself was refused: nothing was written
    report: Path | None  # None when none was written: a report that was there still stands

    @property
    def valid(self) -> bool:
        return not self.problems


def prepare_genesis(spec: GenesisSpec, home: "AdmissionHome", trees: TreeSource) -> Prepared:
    """Build and validate the genesis in its isolated workspace; publishes nothing.

    The workspace holds the proposal, the approval message and a validation
    report. Nothing is appended; the ledger repository is not created. From the
    last look for a ledger of this id until the last file is written it holds the
    writer's lock, as the admission does, so no genesis is admitted between that
    look and the key (Phase H H7R1). Where the look finds one, or the lock is not
    had, or the witness's folder is not there, nothing is written: the files of a
    signed attempt may still be needed.

    The first preparation of this id in this home, and nothing else, makes the witness's folder for it (H3R8):
    directly after the key, so one that was cut while the witness's medium was away is not taken for complete once
    the medium is back. A set that the spec names comes with its folders and repositories: it is asked under the lock
    whether it may hold this genesis, and nothing is written where it may not (H3R9, H3R11).

    What was given is scanned first of all, and the whole record before anything
    is written (H7R4): a hit writes nothing, and is the only problem that is told,
    for another could quote the text.
    """

    given = {**vars(spec), "human_keys": [{"public_key": line.strip()} for line in spec.human_keys]}  # as they are recorded
    refusal = _refusal(given)
    if refusal is not None:
        return Prepared(spec.ledger_id, None, None, None, (refusal,), (), None, None)
    try:
        home.check(spec.ledger_id)
    except HomeRefused as refused:
        return Prepared(spec.ledger_id, None, None, None, (str(refused),), (), None, None)
    workspace = home.workspace(spec.ledger_id)
    problems: list[str] = []
    findings: list[str] = []
    if spec.system not in SUPPORTED_SYSTEMS:
        problems.append("genesis needs a supported system ruleset")
    try:
        tree = trees(spec.baseline_commit)
    except (KeyError, ValueError, OSError, RuntimeError) as exc:
        tree = None
        problems.append(f"the baseline commit {spec.baseline_commit} cannot be read: {exc}")
    structure: dict[str, Any] | None = None
    policy = DEFAULT_POLICY
    analyzers = canonical_json(list(SYSTEM_ANALYZERS))
    if tree is not None:
        baseline = baseline_structure(tree, spec.manifest_path)  # type: ignore[arg-type]
        problems.extend(baseline.problems)
        findings.extend(baseline.findings)
        structure = baseline.structure
        declared = set(baseline.subjects)
        for subject in spec.modes:
            if subject != "*" and subject not in declared:
                problems.append(f"a mode names {subject}, which the manifest does not declare as a subject")
        if "*" not in spec.modes:
            missing = sorted(declared - set(spec.modes))
            if missing:
                problems.append(f"no mode for {', '.join(missing)} and no default mode \"*\"")
        entry = tree.get(spec.policy_path)
        if entry is not None:
            policy = entry.data
    for subject, mode in spec.modes.items():
        if mode.get("mode") not in SHADOW_MODES:
            problems.append(f"shadow genesis declares {subject} {mode.get('mode')}; only LEGACY or UNGOVERNED")
        if mode.get("mode") == "LEGACY" and not mode.get("protocol"):
            problems.append(f"LEGACY mode of {subject} names no protocol p")
    try:
        parsed = Policy.parse(policy, system=spec.system)
    except (ValueError, UnicodeDecodeError) as exc:
        problems.append(f"policy: {exc}")
    else:
        problems.extend(_object_problems(policy, analyzers))
        if structure is not None:  # R14: an explicit [pem_root] is checked with genesis's structure checks
            problems.extend(pem_root_problems(structure, parsed))
    humans = []
    for line in spec.human_keys:
        try:
            humans.append({"id": human_key_id(line), "public_key": line.strip()})
        except (ValueError, IndexError) as exc:
            problems.append(f"human key: {exc}")
    if not humans:
        problems.append("genesis registers no human key for its gate")
    model = WitnessModel.from_json({"class": spec.deployment_class, "N": 1, "q_a": 1, "r": 1, "f": 0,
                                    "witnesses": [{"id": "local-file", "kind": "FILE",
                                                   "location": str(home.witness_root)}]})
    if spec.witnesses is not None:
        named, wrong = _named_set(home, spec.witnesses, model)
        if named is None or wrong:
            return Prepared(spec.ledger_id, None, None, None, tuple(wrong), (), workspace, None)
        model = named
    else:
        try:
            model.validate()
        except ValueError as exc:
            problems.append(f"witness model: {exc}")

    def proposed(key: HostKey) -> dict[str, Any]:
        ruleset = {"system": spec.system, "policy": _digest(policy), "analyzers": _digest(analyzers)}
        fields = {
            "project": spec.project,
            "ledger_id": spec.ledger_id,
            "location": {"repository": f"ssds-home:ledgers/{spec.ledger_id}.git", "ref": ledger_ref(spec.ledger_id)},
            "trust_roots": {"admission_keys": [{"id": key.key_id, "public_key": key.public_hex}],
                            "dispatcher_keys": [], "human_mechanism": "SSHSIG", "human_keys": humans},
            "witnesses": model.to_json(),
            "structure": structure,
            "modes": {s: dict(m) for s, m in sorted(spec.modes.items())},
            "baseline_commit": spec.baseline_commit,
            "deployment_class": spec.deployment_class,
            "manifest_path": spec.manifest_path,
            "policy_path": spec.policy_path,
        }
        if spec.repositories is not None:
            fields["repositories"] = list(spec.repositories)
        return {
            "kind": "GENESIS", "schema": 1, "ruleset": ruleset, "actor": f"admission:{key.key_id}",
            "actor_class": "ADMISSION", "frame": "ADMITTED", "target": None, "basis": [], "outcome": None,
            "reason": [], "supersedes": [], "binding": None, "governs": {"mode": "LEGACY", "protocol": spec.protocol}, "provenance": None, "refs": [],
            "recorded_at": spec.recorded_at or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "fields": fields,
        }

    draft = proposed(HostKey.from_private_bytes(bytes(32)))  # judged with it, so that a record that is refused makes no key
    refusal = _refusal(draft)
    for texts, where in ((problems, "the manifest or the policy"), (findings, "a declaration in a file of the baseline")):
        if refusal is None and any(p.search(text) for p in CREDENTIAL_PATTERNS for text in texts):
            refusal = f"SECRET_DETECTED in {where}: a problem found there would repeat it. Write it without that."
    if refusal is not None:
        return Prepared(spec.ledger_id, None, None, None, (refusal,), (), workspace, None)
    # One gate for all that is written here, before the lock's own file (GR58); each write below still takes its own.
    resources.check_disk(home.root, len(canonical_json(None if problems else structure)) + len(policy) + len(analyzers)
                         + resources.APPEND_MARGIN, "preparing the genesis")
    if not problems:
        problems.extend(f"record: {p}" for p in record_violations(with_id({**draft, "fields": {**draft["fields"], "approval": {}}})))
    genesis = digest = message = None
    try:
        with home.writer(spec.ledger_id):
            _put_back(home, spec.ledger_id)
            existing = _existing(home, spec.ledger_id)
            if existing is not None:
                raise HomeRefused(existing)
            root, folder = home.witness_root, home.witness_directory(spec.ledger_id)
            default = _default(home, model)
            first = default and not any(map(os.path.lexists, (folder, home.admission_key(spec.ledger_id),
                                                  home.workspace_file(spec.ledger_id, "proposal.json"))))
            if first:  # asked before there is a key: with one, and no folder, this id is given up
                place = root if os.path.lexists(root) else home.root
                if not os.access(place, os.W_OK | os.X_OK):
                    problems.append(f"the witness's folder {folder} cannot be made: {place} cannot be written")
            elif default:
                wrong = _folder_problem(home, spec.ledger_id)
                if wrong is not None:
                    raise HomeRefused(wrong)
            elif wrong := _unfit_first(home, spec.ledger_id, model, (), Path(spec.product_repository)):
                raise HomeRefused("; ".join(wrong))
            if not problems:
                try:
                    key = host_key(home, spec.ledger_id)
                except KeyUnusable as why:
                    problems.append(str(why))
            if first and not problems:
                try:
                    _make_folder(folder)
                except OSError as why:
                    problems.append(f"the witness's folder {folder} cannot be made: {why}")
            if not problems:
                genesis = proposed(key)
                digest = genesis_digest(genesis)
                message = genesis_approval_message(genesis)
                home.write_workspace(spec.ledger_id, "proposal.json", canonical_json(genesis))
                home.write_workspace(spec.ledger_id, "objects.json", canonical_json(
                    {"policy": policy.decode("utf-8"), "analyzers": list(SYSTEM_ANALYZERS)}))
                home.write_workspace(spec.ledger_id, "approval-message.txt", message)
                home.write_workspace(spec.ledger_id, "source.json", canonical_json(
                    {"product_repository": str(spec.product_repository), "baseline_commit": spec.baseline_commit,
                     "proposal": _digest(canonical_json(genesis)), "home": str(home.root.resolve())}))
            report = home.write_workspace(spec.ledger_id, "report.json", json.dumps({
                "ledger_id": spec.ledger_id, "valid": not problems, "genesis_digest": digest, "problems": problems,
                "findings": findings, "subjects": sorted((structure or {}).get("units", {})) if structure else [],
                "modes": {s: dict(m) for s, m in sorted(spec.modes.items())}, "baseline_commit": spec.baseline_commit,
                "approval_message": message.decode("ascii") if message else None,
                "before_signing": signing_conditions(home, spec.ledger_id, model.to_json()) if message else None,
            }, indent=2, sort_keys=True).encode("utf-8") + b"\n")
            return Prepared(spec.ledger_id, genesis, digest, message, tuple(problems), tuple(findings), workspace, report)
    except HomeRefused as refused:  # no lock, a ledger already shown, or no folder: nothing is written
        problems.append(str(refused))
        return Prepared(spec.ledger_id, None, None, None, tuple(problems), tuple(findings), workspace, None)


def _named_set(home: "AdmissionHome", raw: Any, own: WitnessModel) -> tuple[WitnessModel | None, list[str]]:
    """The set that a genesis of ``own``'s class names, and why it may not name it (Phase H H3R11). The home's own folder is
    a sound set too, and is then the default one."""

    try:
        model = WitnessModel.from_json(raw)
        if model.deployment_class != own.deployment_class:
            raise ValueError(f"its class is {model.deployment_class}, and the genesis declares {own.deployment_class}")
        if _default(home, model):
            model.validate()
            return model, []
    except ValueError as exc:
        return None, [f"witness model: {exc}"]
    return new_model(raw, own.to_json(), (), home.root)


def _digest(data: bytes) -> str:
    return "sha256:" + hashlib.sha256(data).hexdigest()


# -- admitting a prepared genesis ------------------------------------------------------------------


class GenesisRefused(ValueError):
    """This command did not admit the genesis, or could not finish; its problems say what is true."""

    def __init__(self, problems: Sequence[str]) -> None:
        super().__init__("; ".join(problems))
        self.problems = tuple(problems)


def _scan(genesis: Any) -> None:
    refusal = _refusal(genesis)
    if refusal is not None:
        raise GenesisRefused([refusal])


@dataclass(frozen=True)
class Admitted:
    ledger_id: str
    repository: Path
    entry_commit: str
    entry_digest: str
    genesis_digest: str
    qualification: str
    findings: tuple[str, ...] = field(default=())


def admit_genesis(home: "AdmissionHome", ledger_id: str, signature: str, *,
                  fixture_ruleset: bool = False) -> Admitted:
    """Append and admit the prepared genesis once the human gate's signature verifies.

    The proposal is read back from the workspace and must be byte-for-byte what
    was prepared; the approval key is whichever registered human key verifies
    the signature over the approval message. The entry is admitted when an
    admission quorum of its witnesses holds its checkpoint and the read-back
    chain qualifies. Only the home that prepared a genesis admits it: one home
    has one writer's lock (Phase H H3R8, H3R11).

    Given again with the same signature it finishes a genesis that was
    interrupted (H4R2): with the ledger ref there, that entry stays and only its
    checkpoint is written; without it, what is left of the repository is moved
    aside and the genesis made afresh. A mark, a pin, another entry or another
    checkpoint refuses, and so does a missing witness's folder.

    The ledger's id and the prepared record are scanned before anything else is
    said of them (H7R4). The approval is not: a text that verifies as a signature
    holds nothing else.
    """

    _scan({"fields": {"ledger_id": ledger_id}})
    try:
        home.check(ledger_id)
    except HomeRefused as refused:
        raise GenesisRefused([str(refused)]) from None
    try:
        files = _prepared_files(home, ledger_id)
        genesis, objects, source = (json.loads(files[n]) for n in ("proposal.json", "objects.json", "source.json"))
    except (OSError, ValueError) as exc:
        raise GenesisRefused([f"no prepared genesis for {ledger_id}: {exc}"]) from None
    _scan(genesis)
    message = files["approval-message.txt"]
    if canonical_json(genesis) != files["proposal.json"] or genesis_approval_message(genesis) != message:
        raise GenesisRefused(["the prepared proposal changed after it was prepared"])
    supported = SUPPORTED_SYSTEMS if fixture_ruleset else {SYSTEM_RULESET}
    if genesis["ruleset"].get("system") not in supported:
        raise GenesisRefused(["the signed genesis system ruleset is unsupported or disabled here"])
    policy = objects["policy"].encode("utf-8")
    analyzers = canonical_json(list(objects["analyzers"]))
    if genesis["ruleset"] != {**genesis["ruleset"], "policy": _digest(policy), "analyzers": _digest(analyzers)}:
        raise GenesisRefused(["the prepared ledger objects do not match the ruleset"])
    humans = [k["public_key"] for k in genesis["fields"]["trust_roots"]["human_keys"]]
    signer = next((k for k in humans if verify_sshsig(k, message, signature)), None)
    if signer is None:
        raise GenesisRefused(["the genesis approval signature does not verify under a registered human key"])
    if not isinstance(source.get("home", ""), str):
        raise GenesisRefused(["the prepared source.json changed after it was prepared: the home it names is no text"])
    _same_home(home, WitnessModel.from_json(genesis["fields"]["witnesses"]), source.get("home"))
    signed = dict(genesis)
    signed["fields"] = {**genesis["fields"], "approval": {"key_id": human_key_id(signer), "signature": signature}}
    record = with_id(signed)
    key = _genesis_key(home, ledger_id, {k["id"] for k in genesis["fields"]["trust_roots"]["admission_keys"]})
    entry = {"ledger_id": ledger_id, "position": 0, "schema": 1, "prev": None, "entry_kind": "LIFECYCLE",
             "host_key_id": key.key_id, "incarnation_id": secrets.token_hex(16), "obs": None, "admission": None,
             "absorption": None, "lifecycle": record, "records": []}
    problems = genesis_violations(record) + [f"record: {p}" for p in record_violations(record, schema=1)] + entry_violations(entry)
    try:  # R14 again at admission, over the objects the ruleset names
        problems += _object_problems(policy, analyzers)
        problems += list(pem_root_problems(genesis["fields"]["structure"], Policy.parse(policy, system=genesis["ruleset"]["system"])))
    except (ValueError, UnicodeDecodeError, KeyError, TypeError) as exc:
        problems.append(f"policy: {exc}")
    if problems:
        raise GenesisRefused(problems)
    prepared = _digest(files["proposal.json"])  # a preparation over an older one was cut; an earlier SSDS named none
    if (source.get("baseline_commit"), source.get("proposal", prepared)) != (genesis["fields"]["baseline_commit"], prepared):
        raise GenesisRefused(["the prepared files are of two preparations: prepare this genesis again and sign that one"])

    try:
        home.check(ledger_id)  # again before the first write of all, the lock's own file
        # The gate for all but the import, before that write (Phase G GR58, RB3). The import's stands before the first
        # change to the repository, where one is made (H4R2); it takes none of its own and has no post-import stop
        # (SN1). The entry counts again for the copy the home pins, a JSON string of it (HR10).
        resources.check_disk(home.root, _own_growth(entry, policy, analyzers), "the genesis")
        with home.writer(ledger_id) as writer:  # the first writer of this ledger (Phase H HR6)
            _put_back(home, ledger_id)
            # both locks before the first question, so that no answer is older than a wait (Phase H H4R2)
            with home.high_water(ledger_id).moving(writer) as locks:
                # a preparation may have written since: what was verified before the wait must still be there (H7R1)
                try:
                    unchanged = _prepared_files(home, ledger_id) == files
                except OSError:
                    unchanged = False
                if not unchanged:
                    raise GenesisRefused(["This command changed nothing: the prepared files changed while it waited. Ask "
                                          f"`ssds status --ledger {ledger_id}` whether the ledger exists now, before anyone "
                                          "signs again."])
                _genesis_key(home, ledger_id, {key.key_id})
                try:
                    failed = _append_genesis(home, ledger_id, record, entry, key, source, policy, analyzers, locks)
                except (OSError, AppendFailed, AppendRefused) as why:  # the ref, or the checkpoint, may be there or not
                    reason = str(why) or "Git gave no reason"  # one that was killed gives none
                    raise GenesisRefused([f"The genesis of {ledger_id} was not completed: {reason}. Once that is resolved, "
                                          "repeat this command with the same signature: it looks first at what is there."
                                          ]) from None
            return _settle_genesis(home, ledger_id, record, failed)
    except HomeRefused as refused:
        raise GenesisRefused([str(refused)]) from None


def _same_home(home: "AdmissionHome", model: WitnessModel, prepared_in: str | None) -> None:
    """Refuse a genesis that another home prepared: two homes have two locks (Phase H H3R8, H3R11). ``prepared_in`` is that
    home by its resolved path, None in a file of an earlier SSDS, which named only its own folder as the witness."""

    if _default(home, model) if prepared_in is None else prepared_in == str(home.root.resolve()):
        return
    there = Path(model.witnesses[0].location)
    if prepared_in is None or there.name == "witness" and prepared_in == os.path.realpath(there.parent):
        raise GenesisRefused([
            f"This genesis was prepared in another place: its witness is at {there}, and this home's is at "
            f"{home.witness_root}. Admit it in the home that prepared it, or prepare a genesis with another ledger id here. "
            f"If both are the same folder, set `SSDS_HOME` to {there.parent}."])
    raise GenesisRefused([f"This genesis was prepared in another place: by the home {prepared_in}, and this one is "
                          f"{home.root.resolve()}. Admit it in the home that prepared it, or prepare a genesis with another "
                          "ledger id here."])


def _own_growth(entry: Mapping[str, Any], policy: bytes, analyzers: bytes) -> int:
    """What a genesis writes besides its import."""

    return 3 * len(canonical_json(entry)) + len(policy) + len(analyzers) + resources.APPEND_MARGIN


def _prepared_files(home: "AdmissionHome", ledger_id: str) -> dict[str, bytes]:
    return {name: home.workspace_file(ledger_id, name).read_bytes()
            for name in ("proposal.json", "objects.json", "source.json", "approval-message.txt")}


def _genesis_key(home: "AdmissionHome", ledger_id: str, known: Iterable[str]) -> HostKey:
    """The key the prepared genesis names. Where nothing of the ledger is there yet, a lost one can be given up."""

    lost = {}
    if _existing(home, ledger_id) is None:
        lost = {"missing": "If it is lost, prepare the genesis again and sign the new one."}
    elif _admitted_before(home, ledger_id) is None:
        lost = {"missing": "No other key is accepted. Without it this genesis cannot be finished; if it is lost, use another "
                           "ledger id."}
    try:
        return signing_key(home, ledger_id, known, **lost)
    except KeyUnusable as why:
        raise GenesisRefused([str(why)]) from None


def _names_a_ref(repository: Path) -> bool:
    """Whether any ref stands in ``repository``, sound or not, loose or packed (Phase H H4R2): Git answers for a torn ref,
    or one that names a lost object, as for none."""

    def unlisted(why: OSError) -> None:
        if not isinstance(why, FileNotFoundError):
            raise why

    if any(not name.endswith(".lock") for _, _, names in os.walk(repository / "refs", onerror=unlisted) for name in names):
        return True
    packed = repository / "packed-refs"
    return packed.exists() and any(line.strip() and line[:1] not in (b"#", b"^") for line in packed.read_bytes().splitlines())


def _begun(home: "AdmissionHome", ledger_id: str, record: Mapping[str, Any], key: HostKey) -> LedgerEntry | None:
    """The entry of this very genesis that the ledger ref names, or None where there is no ref (Phase H H4R2). Refused
    unless the repository's objects hold no entry commit but that one, or, without a ref, at most one of this genesis:
    the whole ``record``, its approval included, signed by this host."""

    repository, exists = home.ledger_repository(ledger_id), _already(home, ledger_id)
    if not repository.exists():
        return None
    entry = None
    try:
        ref = _names_a_ref(repository)
        commits = entry_commits(repository, ledger_id)
        ours = commits == [ledger_head(repository, ledger_id)] if ref else len(commits) < 2
        if ours and commits:
            chain = read_chain(repository, ledger_id, commits[0])
            entry = chain.entries[0]
            ours = (len(chain.entries) == 1 and chain.halt is None and chain.unreadable is None
                    and entry.entry["host_key_id"] == key.key_id and entry.lifecycle is not None
                    and canonical_json(entry.lifecycle) == canonical_json(dict(record)))
    except (OSError, ValueError) as why:
        raise GenesisRefused([f"{exists}; what it holds cannot be read: {why}"]) from None
    if not ours:
        raise GenesisRefused([exists])
    return entry if ref else None


def _append_genesis(home: "AdmissionHome", ledger_id: str, record: dict[str, Any], entry: dict[str, Any], key: HostKey,
                    source: Mapping[str, Any], policy: bytes, analyzers: bytes,
                    locks: tuple[int, int]) -> dict[WitnessSpec, str]:
    """Append and witness the verified genesis ``entry``, or witness the one that an interrupted command appended, under
    the writer's lock and the mark's (Phase H H4R2). Everything is asked before the first change. The value says why a
    witness that a genesis names was not written; one that fails stops no other (H3R11)."""

    home.check(ledger_id)  # once more, immediately before the first Git write
    before = _admitted_before(home, ledger_id)
    if before is not None:  # another genesis was first while this one waited, or this home kept one
        raise GenesisRefused([f"{before}; the genesis may be admitted already: ask `ssds status --ledger {ledger_id}`"])
    begun, checkpoint = _begun(home, ledger_id, record, key), None
    if begun is not None:
        body = checkpoint_body(ledger_id, 0, begun.digest, begun.commit, key.key_id)
        checkpoint = Checkpoint(**body, signature=key.sign(checkpoint_message(body)).hex())
    repository, product = home.ledger_repository(ledger_id), Path(source["product_repository"])
    model = WitnessModel.from_json(record["fields"]["witnesses"])
    default, lacking = _default(home, model), _objects(model, locks)
    if default:
        wrong = _folder_problem(home, ledger_id, checkpoint)
        if wrong is not None:
            raise GenesisRefused([wrong])
        if checkpoint is not None and (home.witness_directory(ledger_id) / checkpoint.name).exists():
            lacking = {}  # one that is there is the right one
    elif checkpoint is not None:
        lacking = _lacking(home, ledger_id, model, locks, checkpoint)
    elif wrong := _unfit_first(home, ledger_id, model, locks, product):
        raise GenesisRefused(wrong)
    if checkpoint is None:
        baseline = record["fields"]["baseline_commit"]
        resources.check_disk(home.root, _own_growth(entry, policy, analyzers) + import_estimate(None, product, [baseline]),
                             "the import of the genesis")
        if repository.exists():  # kept whole, for nobody can tell what else is in it
            repository.rename(repository.with_name(f"{repository.name}.unfinished-{secrets.token_hex(8)}"))
        create_ledger_repository(repository)
        import_commits(repository, product, [baseline])
        appended = append_entry(repository, entry, key, None, objects={_digest(policy): policy, _digest(analyzers): analyzers},
                                referenced=[baseline], moving=lambda: contextlib.nullcontext(locks))
        checkpoint = appended.checkpoint
    failed = {}
    for w, witness in lacking.items():
        try:
            write_checkpoint(witness, checkpoint)
        except (OSError, ValueError, AppendFailed) as why:
            if default:
                raise
            failed[w] = str(why)
    return failed


def _settle_genesis(home: "AdmissionHome", ledger_id: str, record: Mapping[str, Any],
                    failed: Mapping[WitnessSpec, str]) -> Admitted:
    """Qualify the genesis that was appended and witnessed, by a fresh look at every witness, and keep its pin and mark,
    under the writer's lock. ``failed`` says why a witness was not written; the look decides (Phase H H3R11)."""

    repository = home.ledger_repository(ledger_id)
    chain = read_chain(repository, ledger_id)
    model = WitnessModel.from_json(record["fields"]["witnesses"])
    files = _objects(model)
    reports = {w: files[w].read(ledger_id) if w in files else None for w in model.witnesses}
    qualification = currentness(chain, reports, {w: file.statement(ledger_id) for w, file in files.items()})
    if not qualification.current or qualification.head != 0:
        if _default(home, model):
            raise GenesisRefused([f"the appended genesis did not qualify: {qualification.state}"])
        causes = []
        for w in model.witnesses:
            if reports[w] is None:
                unread = [file.at(w) for file in files[w].unread] if w in files else []
                causes += unread or [f"witness {w.id!r} does not answer"]
            elif all(c.entry_digest != chain.entries[0].digest for c in reports[w]):
                causes.append(f"witness {w.id!r} does not hold it" + (f": {failed[w]}" if w in failed else ""))
        raise GenesisRefused([f"The genesis of {ledger_id} is in the ledger, and not enough witnesses hold it yet "
                              f"({qualification.state}): {'; '.join(causes)}. Once that is resolved, repeat this command with "
                              "the same signature: it looks first at what is there."])
    try:
        settled = home.settle(ledger_id, chain, None, qualification, trust_roots)
    except HomeRefused as why:
        raise GenesisRefused([f"the genesis of {ledger_id} is admitted, but its high-water mark is not kept yet: {why}; "
                              "once that is resolved, the next command that reads the ledger keeps it"]) from None
    if not settled:  # nothing else can have moved this ledger or its mark
        raise GenesisRefused([f"the genesis of {ledger_id} is appended, but the ledger or its high-water mark moved "
                              "meanwhile"])
    genesis = chain.entries[0]
    return Admitted(ledger_id, repository, genesis.commit, genesis.digest, genesis_digest(record), qualification.state)


__all__ = ["AdmissionHome", "Admitted", "GenesisRefused", "GenesisSpec", "KeyUnusable", "NOTHING_SIGNED", "Prepared", "admit_genesis",
           "host_key", "signing_key", "signing_conditions", "genesis_approval_message",
           "analyzers_object_hit", "genesis_digest", "genesis_object_check", "genesis_proposal", "genesis_violations",
           "kept_for_ledger", "policy_object_hit", "prepare_genesis", "reaching", "unfit"]
