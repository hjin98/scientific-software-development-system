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
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from ssds.ledger import qualification as resources  # the home's resource limits (GR57, GR58)
from ssds.core.api.v1 import canonical_json
from ssds.derivation import Policy, baseline_structure, genesis_structure_problems, pem_root_problems
from ssds.ledger.append import (HostKey, append_entry, create_ledger_repository, import_commits, import_estimate,
                               write_checkpoint)
from ssds.ledger.qualification import (
    FileWitness,
    HighWaterStore,
    Home,
    HomeRefused,
    WitnessModel,
    publish_private,
    qualify,
)
from ssds.ledger.read import (
    SUPPORTED_SYSTEMS,
    SYSTEM_RULESET,
    entry_violations,
    human_key_id,
    is_digest,
    ledger_ref,
    read_chain,
    is_unit,
    record_violations,
    verify_sshsig,
    with_id,
)
from .checks import CREDENTIAL_PATTERNS, ENTROPY_BITS, _TOKEN, _entropy, guarded_member, secret_detected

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


def _write_private(path: Path, data: bytes) -> None:
    publish_private(path, data)  # never through an existing file: a fresh file renamed over the name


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
        publish_private(path, data)  # never through an existing file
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


def host_key(home: "AdmissionHome", ledger_id: str) -> HostKey:
    """The project's Admission host key, held only in private operator state (catalogue §23.2)."""

    path = home.admission_key(ledger_id)
    if path.is_file():
        return HostKey.from_private_bytes(path.read_bytes())
    key = HostKey.generate()
    data = key.private_bytes()
    resources.check_disk(home.root, len(data), "writing the Admission host key")  # GR58: a retry reuses it
    _write_private(path, data)
    return key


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
    report: Path | None

    @property
    def valid(self) -> bool:
        return not self.problems


def prepare_genesis(spec: GenesisSpec, home: "AdmissionHome", trees: TreeSource) -> Prepared:
    """Build and validate the genesis in its isolated workspace; publishes nothing.

    The workspace holds the proposal, the approval message and a validation
    report. Nothing is appended; the ledger repository is not created.
    """

    try:
        home.check(spec.ledger_id)
    except HomeRefused as refused:
        return Prepared(spec.ledger_id, None, None, None, (str(refused),), (), None, None)
    home.root.mkdir(parents=True, exist_ok=True, mode=0o700)  # private from the start; one that is there keeps its mode
    workspace = home.workspace(spec.ledger_id)
    problems: list[str] = []
    findings: list[str] = []
    if spec.system not in SUPPORTED_SYSTEMS:
        problems.append("genesis needs a supported system ruleset")
    repository = home.ledger_repository(spec.ledger_id)
    if repository.exists() or repository.is_symlink():
        problems.append(f"ledger {spec.ledger_id} already exists at {repository}: a genesis creates its own ledger "
                        "repository and never writes into an existing one")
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
    witness = FileWitness(home.witness_root)
    model = WitnessModel.from_json({"class": spec.deployment_class, "N": 1, "q_a": 1, "r": 1, "f": 0,
                                    "witnesses": [{"id": "local-file", "kind": "FILE",
                                                   "location": str(home.witness_root)}]})
    try:
        model.validate()
    except ValueError as exc:
        problems.append(f"witness model: {exc}")
    try:
        home.witness_root.mkdir(parents=True, exist_ok=True, mode=0o700)
    except OSError as exc:
        problems.append(f"witness unreachable: {exc}")
    held = witness.read(spec.ledger_id)
    if held is None:
        problems.append(f"witness unreachable at {home.witness_root}")
    elif held:
        problems.append(f"the witness already holds checkpoints for {spec.ledger_id}")

    genesis = digest = message = None
    if not problems:
        key = host_key(home, spec.ledger_id)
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
        genesis = {
            "kind": "GENESIS", "schema": 1, "ruleset": ruleset, "actor": f"admission:{key.key_id}",
            "actor_class": "ADMISSION", "frame": "ADMITTED", "target": None, "basis": [], "outcome": None,
            "reason": [], "supersedes": [], "binding": None, "governs": {"mode": "LEGACY", "protocol": spec.protocol}, "provenance": None, "refs": [],
            "recorded_at": spec.recorded_at or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "fields": fields,
        }
        problems.extend(f"record: {p}" for p in record_violations(with_id({**genesis, "fields": {**fields, "approval": {}}})))
    if not problems and genesis is not None:
        digest = genesis_digest(genesis)
        message = genesis_approval_message(genesis)
        home.write_workspace(spec.ledger_id, "proposal.json", canonical_json(genesis))
        home.write_workspace(spec.ledger_id, "objects.json", canonical_json(
            {"policy": policy.decode("utf-8"), "analyzers": list(SYSTEM_ANALYZERS)}))
        home.write_workspace(spec.ledger_id, "approval-message.txt", message)
        home.write_workspace(spec.ledger_id, "source.json", canonical_json(
            {"product_repository": str(spec.product_repository), "baseline_commit": spec.baseline_commit}))
    report = home.write_workspace(spec.ledger_id, "report.json", json.dumps({
        "ledger_id": spec.ledger_id, "valid": not problems, "genesis_digest": digest, "problems": problems,
        "findings": findings, "subjects": sorted((structure or {}).get("units", {})) if structure else [],
        "modes": {s: dict(m) for s, m in sorted(spec.modes.items())}, "baseline_commit": spec.baseline_commit,
        "approval_message": message.decode("ascii") if message else None,
    }, indent=2, sort_keys=True).encode("utf-8") + b"\n")
    return Prepared(spec.ledger_id, genesis, digest, message, tuple(problems), tuple(findings), workspace, report)


def _digest(data: bytes) -> str:
    return "sha256:" + hashlib.sha256(data).hexdigest()


# -- admitting a prepared genesis ------------------------------------------------------------------


class GenesisRefused(ValueError):
    """The genesis was not admitted; nothing was published."""

    def __init__(self, problems: Sequence[str]) -> None:
        super().__init__("; ".join(problems))
        self.problems = tuple(problems)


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
    the signature over the approval message. The entry is admitted when the
    file witness acknowledges its checkpoint (``q_a = 1``) and the read-back
    chain qualifies.
    """

    try:
        home.check(ledger_id)
    except HomeRefused as refused:
        raise GenesisRefused([str(refused)]) from None
    workspace = home.workspace(ledger_id)
    try:
        genesis = json.loads((workspace / "proposal.json").read_bytes())
        objects = json.loads((workspace / "objects.json").read_bytes())
        source = json.loads((workspace / "source.json").read_bytes())
        message = (workspace / "approval-message.txt").read_bytes()
    except (OSError, ValueError) as exc:
        raise GenesisRefused([f"no prepared genesis for {ledger_id}: {exc}"]) from None
    if canonical_json(genesis) != (workspace / "proposal.json").read_bytes() or genesis_approval_message(genesis) != message:
        raise GenesisRefused(["the prepared proposal changed after it was prepared"])
    repository = home.ledger_repository(ledger_id)
    if repository.exists() or repository.is_symlink():
        raise GenesisRefused([f"ledger {ledger_id} already exists at {repository}: a genesis creates its own "
                              "ledger repository"])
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
    signed = dict(genesis)
    signed["fields"] = {**genesis["fields"], "approval": {"key_id": human_key_id(signer), "signature": signature}}
    record = with_id(signed)
    key = host_key(home, ledger_id)
    entry = {"ledger_id": ledger_id, "position": 0, "schema": 1, "prev": None, "entry_kind": "LIFECYCLE",
             "host_key_id": key.key_id, "incarnation_id": secrets.token_hex(16), "obs": None, "admission": None,
             "absorption": None, "lifecycle": record, "records": []}
    problems = genesis_violations(record) + [f"record: {p}" for p in record_violations(record, schema=1)] + entry_violations(entry)
    try:  # R14 again at admission, over the objects the ruleset names
        problems += _object_problems(policy, analyzers)
        problems += list(pem_root_problems(genesis["fields"]["structure"], Policy.parse(policy, system=genesis["ruleset"]["system"])))
    except (ValueError, UnicodeDecodeError, KeyError, TypeError) as exc:
        problems.append(f"policy: {exc}")
    if key.key_id not in {k["id"] for k in genesis["fields"]["trust_roots"]["admission_keys"]}:
        problems.append("the Admission host key is not the genesis trust root")
    if problems:
        raise GenesisRefused(problems)

    try:
        home.check(ledger_id)  # again before the first write of all, the lock's own file
        # One gate for the whole genesis, before that write, so a refusal leaves the home as it was and a retry is not
        # refused as "already exists" (Phase G GR58, RB3). The import inside takes no gate of its own and has no
        # post-import stop (SN1). The entry counts again for the copy the home pins, a JSON string of it (HR10).
        resources.check_disk(home.root, 3 * len(canonical_json(entry)) + len(policy) + len(analyzers)
                             + resources.APPEND_MARGIN + import_estimate(None, Path(source["product_repository"]),
                                                                         [record["fields"]["baseline_commit"]]),
                             "the genesis")
        with home.writer(ledger_id) as writer:  # the first writer of this ledger (Phase H HR6)
            return _append_genesis(home, ledger_id, record, entry, key, source, policy, analyzers, writer)
    except HomeRefused as refused:
        raise GenesisRefused([str(refused)]) from None


def _append_genesis(home: "AdmissionHome", ledger_id: str, record: dict[str, Any], entry: dict[str, Any], key: HostKey,
                    source: Mapping[str, Any], policy: bytes, analyzers: bytes, writer: int) -> Admitted:
    """Append, witness and qualify the verified genesis ``entry``, under the writer's lock."""

    home.check(ledger_id)  # once more, immediately before the first Git write
    repository, fields = home.ledger_repository(ledger_id), record["fields"]
    if repository.exists() or repository.is_symlink():  # another genesis was first while this one waited
        raise GenesisRefused([f"ledger {ledger_id} already exists at {repository}: a genesis creates its own "
                              "ledger repository"])
    store = home.high_water(ledger_id)
    if store.get() is not None:
        raise GenesisRefused([f"this host already keeps a high-water mark for {ledger_id}: that ledger existed here"])
    if home.pinned(ledger_id) is not None:  # nor a pin, which would make the new chain another ledger's (HR10)
        raise GenesisRefused([f"this host already pins a genesis for {ledger_id}: that ledger existed here"])
    baseline = fields["baseline_commit"]
    with store.moving(writer) as locks:  # taken first: a wait that ends refuses with no repository left behind
        create_ledger_repository(repository)
        import_commits(repository, Path(source["product_repository"]), [baseline])
        appended = append_entry(repository, entry, key, None,
                                objects={_digest(policy): policy, _digest(analyzers): analyzers},
                                referenced=[baseline], moving=lambda: contextlib.nullcontext(locks))
    witness = FileWitness(home.witness_root)
    write_checkpoint(witness, appended.checkpoint)
    chain = read_chain(repository, ledger_id)
    model = WitnessModel.from_json(fields["witnesses"])
    host_keys = {k["id"]: k["public_key"] for k in fields["trust_roots"]["admission_keys"]}
    qualification = qualify(chain, {"local-file": witness.read(ledger_id)}, model, host_keys)
    if not qualification.current or qualification.head != 0:
        raise GenesisRefused([f"the appended genesis did not qualify: {qualification.state}"])
    try:
        settled = home.settle(ledger_id, chain, None, qualification)
    except HomeRefused as why:
        raise GenesisRefused([f"the genesis of {ledger_id} is admitted, but its high-water mark is not kept yet: {why}; "
                              "once that is resolved, the next command that reads the ledger keeps it"]) from None
    if not settled:  # nothing else can have moved this ledger or its mark
        raise GenesisRefused([f"the genesis of {ledger_id} is appended, but the ledger or its high-water mark moved "
                              "meanwhile"])
    return Admitted(ledger_id, repository, appended.commit, appended.digest, genesis_digest(record), qualification.state)


__all__ = ["AdmissionHome", "Admitted", "GenesisRefused", "GenesisSpec", "Prepared", "admit_genesis", "host_key", "genesis_approval_message",
           "analyzers_object_hit", "genesis_digest", "genesis_object_check", "genesis_proposal", "genesis_violations",
           "policy_object_hit", "prepare_genesis"]
