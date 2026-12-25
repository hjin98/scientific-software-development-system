#!/usr/bin/env python3
"""The pilot ledger's shadow genesis over a derived pilot repository (Phase G 11c; plan GR48-GR50, SD-109, SD-334).

The pilot repository is ``pilot_replay``'s derived repository (11b), verified against its source. Its ledger lives in
a dedicated ``SSDS_HOME``, apart from the real home and its ledgers, under a new human key. Every subject is
``UNGOVERNED`` (Manual §19.9 Case C); ``OPAQUE`` is derived, not declared (§19.3). Three subcommands, run by the
operator; the human gate between the first two is the stakeholder's SSH signature, made with their own key:

    SSDS_HOME=<dedicated home> python orchestrator/scripts/pilot_genesis.py prepare --source <bare copy> \\
        --pilot <pilot repository> --map <map> --ssds <operator .ssds directory> --project <name> \\
        --ledger-id <id> --protocol <version> --public-key <file> --exclude-key <file> [--exclude-key <file> ...] \\
        --summary <new file>
    ssh-keygen -Y sign -f <private key> -n ssds <approval message named by prepare>
    SSDS_HOME=<dedicated home> python orchestrator/scripts/pilot_genesis.py admit --pilot <pilot repository> \\
        --ledger-id <id> --signature <approval message>.sig
    SSDS_HOME=<dedicated home> python orchestrator/scripts/pilot_genesis.py derive --pilot <pilot repository> \\
        --ledger-id <id>

``prepare`` makes every check below before any SSDS owner runs, then builds and validates the genesis in the home's
workspace (``prepare_genesis``) and writes the summary the stakeholder reviews before signing to ``--summary``, a
new file outside the home, the source, the pilot and ``--ssds``. Nothing is published. ``admit`` appends and admits
the signed genesis (``admit_genesis``) and writes the derivation report; ``derive`` writes it again.

GR48, the dedicated home: ``SSDS_HOME`` set and non-empty; the home neither equal to, inside nor containing the
default ``~/.ssds`` (from ``Path.home()`` and from the password database), by resolved path and by device and inode;
every entry of its operator directories named for this ledger id; for ``prepare``, no ledger repository of this id
yet, and a witness directory of it only where it lists as empty; every input outside the home. ``admit`` and
``derive`` then run ``Home.check`` before reading the workspace. GR49, a verified pilot at its baseline: ``clone_boundary``'s ``check_bare`` and
``fingerprint`` on the pilot; for ``prepare``, ``pilot_replay.verify`` against ``--source`` (so on a real copy
``prepare`` runs only inside an authorized window), ``refs/heads/pilot`` at the map's row 0, the line equal to the
map, ``--ssds`` built to the map's ``ssds_tree`` and the baseline's root ``.ssds`` equal to it; for ``admit`` and
``derive``, the pilot path the one ``prepare`` recorded, and for ``admit`` the branch still at the baseline and a
valid report naming the prepared proposal. GR50, the inputs: exactly one valid key line, valid exclusions, the key
not excluded (by key identity, so the comment does not matter), ``--protocol`` equal to the accepted-current
version of this repository's ``PROTOCOL-RELEASE-STATE.yaml``. The summary also lies outside the default home, and the temporary directory outside the source and the
pilot. Not declared: a ``LEGACY`` or ``NATIVE`` subject, a
Dispatcher key, a repository identity.

Every Git command in the pilot goes through ``pilot_replay.git`` (GR41) or the hardened SSDS readers; this file
imports no process module. Exit status: 0 done, 1 refused by an SSDS owner (or no current assertion), 2 refused by
a check here.
"""

from __future__ import annotations

import argparse
import json
import os
import pwd
import re
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
REPOSITORY = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPOSITORY / "orchestrator" / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from pilot_replay import (  # noqa: E402
    PILOT_BRANCH,
    Refused,
    check_bare,
    fingerprint,
    full_id,
    git,
    line_of,
    new_bare,
    read_map,
    read_ssds_directory,
    text,
    verify,
    write_ssds_tree,
)
from shadow_genesis import accepted_protocol, write_derivation  # noqa: E402
from ssds.admission.genesis import (  # noqa: E402
    AdmissionHome,
    GenesisRefused,
    GenesisSpec,
    admit_genesis,
    genesis_digest,
    prepare_genesis,
    signing_conditions,
)
from ssds.content import DEFAULT_MANIFEST_PATH, read_tree  # noqa: E402
from ssds.core.config import DEFAULT_SSDS_HOME_NAME, SSDS_HOME_ENV  # noqa: E402
from ssds.derivation.baseline import baseline_structure  # noqa: E402
from ssds.ledger.qualification import FileWitness, HomeRefused, ResourceExhausted  # noqa: E402
from ssds.ledger.read import human_key_id  # noqa: E402

SUMMARY_SCHEMA = "ssds-pilot-genesis-summary/1"
#: Case C: every subject UNGOVERNED, declared and later; never LEGACY or NATIVE here.
MODES = {"*": {"mode": "UNGOVERNED"}}


# -- GR48: the dedicated home ------------------------------------------------------------------------------------------

def home_root() -> Path:
    value = os.environ.get(SSDS_HOME_ENV, "")
    if not value:
        raise Refused(f"{SSDS_HOME_ENV} is unset or empty; the pilot ledger needs its own home (SD-109)")
    root = Path(value).expanduser()
    if not root.is_absolute():
        raise Refused(f"{SSDS_HOME_ENV} must be an absolute path: {value!r}")
    return root


def default_homes() -> list[Path]:
    """The default home, ``~/.ssds``, from ``HOME`` and from the password database, which can differ."""

    return [Path.home() / DEFAULT_SSDS_HOME_NAME, Path(pwd.getpwuid(os.getuid()).pw_dir) / DEFAULT_SSDS_HOME_NAME]


def _identity(path: Path) -> tuple[int, int] | None:
    try:
        info = os.stat(path)
    except (FileNotFoundError, NotADirectoryError):
        return None
    except OSError as why:
        raise Refused(f"{path} cannot be examined ({why.strerror}); the home is compared only as far as it is read")
    return info.st_dev, info.st_ino


def _chain(path: Path) -> list[tuple[int, int]]:
    return [found for found in map(_identity, (path, *path.parents)) if found is not None]


def same(home: Path, real: Path) -> str | None:
    if home == real:
        return "is"
    own = _identity(home)
    return "is (the same directory by device and inode)" if own is not None and own == _identity(real) else None


def inside(home: Path, real: Path) -> str | None:
    if real in home.parents:
        return "lies inside"
    theirs = _identity(real)
    if theirs is not None and theirs in _chain(home.parent):
        return "lies inside (by device and inode)"
    return None


def contains(home: Path, real: Path) -> str | None:
    if home in real.parents:
        return "contains"
    own = _identity(home)
    if own is not None and own in _chain(real.parent):
        return "contains (by device and inode)"
    return None


def check_not_default(root: Path) -> None:
    """The home is not the default home, not inside it and does not contain it: by resolved path, and by device and
    inode over each one and its ancestors, so a second path to the same directory is refused too."""

    home = root.resolve()
    for default in default_homes():
        real = default.resolve()
        for relation in (same, inside, contains):
            found = relation(home, real)
            if found:
                raise Refused(f"{SSDS_HOME_ENV} {root} {found} the default home {default}")


def operator_entries(ledger_id: str) -> dict[tuple[str, ...], str]:
    """Each operator directory of the home and the one entry this ledger may have there."""

    return {("ledgers",): f"{ledger_id}.git", ("witness",): ledger_id, ("genesis",): ledger_id,
            ("state",): ledger_id, ("keys", "admission"): f"{ledger_id}.ed25519",
            ("keys", "dispatcher"): f"{ledger_id}.ed25519"}


def check_only_this_ledger(root: Path, ledger_id: str) -> None:
    for parts, allowed in operator_entries(ledger_id).items():
        directory = root.joinpath(*parts)
        if not os.path.lexists(directory):
            continue
        if directory.is_symlink() or not directory.is_dir():
            raise Refused(f"{directory} is not a plain directory")
        own = re.compile(rf"{re.escape(allowed)}|\.{re.escape(allowed)}\.[0-9a-f]+\.tmp"  # a killed key write leaves one
                         + (rf"|{re.escape(allowed)}\.unfinished-[0-9a-f]{{16}}" if parts == ("ledgers",) else ""))
        others = sorted(name for name in os.listdir(directory) if not own.fullmatch(name))
        if others:
            raise Refused(f"{directory} holds another ledger's entries ({', '.join(others)}); the pilot home holds "
                          f"only {ledger_id}")


def check_no_ledger_yet(root: Path, ledger_id: str) -> None:
    repository, folder = root / "ledgers" / f"{ledger_id}.git", root / "witness" / ledger_id
    if os.path.lexists(repository):
        raise Refused(f"{repository} exists: {ledger_id} already has a ledger, and a genesis makes its own")
    if os.path.lexists(folder) and FileWitness(root / "witness").names(ledger_id) != []:
        raise Refused(f"{folder} exists and does not list as empty: a genesis starts with an empty witness")


def check_outside(root: Path, path: Path, label: str, where: str) -> None:
    resolved, base = path.resolve(), root.resolve()
    if resolved == base or base in resolved.parents:
        raise Refused(f"{label} {path} lies inside {where} {root}")


def check_home(root: Path, ledger_id: str, inputs: dict[str, Path]) -> None:
    """GR48, before any read of the workspace, any write and any SSDS owner."""

    AdmissionHome.check_ledger_id(ledger_id)
    check_not_default(root)
    check_only_this_ledger(root, ledger_id)
    for label, path in inputs.items():
        check_outside(root, path, label, "the SSDS home")


# -- GR49: a verified pilot at its baseline ------------------------------------------------------------------------------

def check_pilot(pilot: Path) -> None:
    check_bare(pilot)
    fingerprint(pilot)  # a symlink or special file anywhere inside, which check_bare alone does not see


def check_verified(source: Path, pilot: Path, map_path: Path) -> None:
    found = verify(source, pilot, map_path)
    if found:
        raise Refused("the pilot repository fails verify: " + "; ".join(found))


def branch_of(pilot: Path) -> str:
    return text(pilot, "rev-parse", "--verify", "--quiet", PILOT_BRANCH)


def check_branch(pilot: Path, baseline: str) -> None:
    current = branch_of(pilot)
    if current != baseline:
        raise Refused(f"{PILOT_BRANCH} is at {current}, not the baseline {baseline}")


def check_line(pilot: Path, rows: list[dict]) -> None:
    if line_of(pilot) != [row["pilot"] for row in rows]:
        raise Refused("the pilot's replay line is not exactly the map's rows")


def ssds_tree_of(ssds: Path, source: Path, pilot: Path) -> str:
    """The identity of the tree built from ``--ssds``, in a scratch repository outside the source and the pilot."""

    files = read_ssds_directory(ssds)
    with tempfile.TemporaryDirectory(prefix="pilot-genesis-") as scratch:
        work = Path(scratch) / "ssds.git"
        check_outside(source, work, "the scratch repository", "the source")
        check_outside(pilot, work, "the scratch repository", "the pilot")
        work.mkdir()
        new_bare(work)
        return write_ssds_tree(work, files)


def check_ssds_tree(ssds: Path, source: Path, pilot: Path, header: dict) -> None:
    built = ssds_tree_of(ssds, source, pilot)
    if built != header.get("ssds_tree"):
        raise Refused(f"--ssds {ssds} builds tree {built}, not the map's ssds_tree {header.get('ssds_tree')}")


def check_baseline_ssds(pilot: Path, baseline: str, ssds_tree: str) -> None:
    entries = [item for item in git(pilot, "ls-tree", "-z", baseline).split(b"\0") if item]
    found = [item for item in entries if item.partition(b"\t")[2] == b".ssds"]
    if found != [f"040000 tree {ssds_tree}\t.ssds".encode()]:
        raise Refused(f"the baseline {baseline}'s root .ssds entry is not the map's tree {ssds_tree}")


# -- GR50: the inputs ------------------------------------------------------------------------------------------------------

def key_line(path: Path, label: str) -> tuple[str, str]:
    lines = [line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    if len(lines) != 1:
        raise Refused(f"{label} {path} must hold exactly one OpenSSH public key line, not {len(lines)}")
    try:
        return lines[0], human_key_id(lines[0])
    except (ValueError, IndexError) as why:
        raise Refused(f"{label} {path} is not a valid OpenSSH Ed25519 public key: {why}") from None


def check_not_excluded(key_id: str, excluded: list[tuple[Path, str]]) -> None:
    """GR7: the pilot's human key is none of the keys named, compared by key identity, never by text."""

    for path, other in excluded:
        if other == key_id:
            raise Refused(f"--public-key is the key in --exclude-key {path} ({key_id}); a human key serves one "
                          "live ledger only (GR7)")


def check_protocol(stated: str) -> str:
    try:
        accepted = accepted_protocol(REPOSITORY)
    except SystemExit as why:  # the release-state reader's own refusal, made a refusal here
        raise Refused(str(why)) from None
    if stated != accepted:
        raise Refused(f"--protocol {stated} is not the accepted-current version {accepted}")
    return accepted


def check_summary_place(summary: Path, places: dict[str, Path]) -> None:
    if os.path.lexists(summary):
        raise Refused(f"--summary {summary} exists; the summary is never overwritten: give another --summary")
    if not summary.parent.is_dir():
        raise Refused(f"--summary {summary}'s directory does not exist")
    for where, root in places.items():
        check_outside(root, summary, "--summary", where)


def scratch_candidate() -> Path:
    """The temporary directory as ``tempfile`` would choose it, without its probe: ``gettempdir`` writes and removes a
    file in the directory it tests, which would be a write before the check."""

    if tempfile.tempdir is not None:
        return Path(tempfile.tempdir)
    for name in ("TMPDIR", "TEMP", "TMP"):
        value = os.environ.get(name)
        if value:
            return Path(value)
    return Path("/tmp")


def check_scratch_place(places: dict[str, Path]) -> None:
    """The temporary directory, where ``verify`` rebuilds and the ``--ssds`` tree is built, lies outside the source,
    the pilot, the home and the default homes, checked before anything is written there; then ``tempfile`` is bound
    to that directory, so it never probes another."""

    scratch = scratch_candidate()
    if not scratch.is_absolute() or not scratch.is_dir():
        raise Refused(f"the temporary directory {scratch} is not an absolute directory")
    for where, root in places.items():
        check_outside(root, scratch, "the temporary directory", where)
    tempfile.tempdir = str(scratch)


# -- subcommands ---------------------------------------------------------------------------------------------------------

def precheck_prepare(args: argparse.Namespace) -> dict:
    """Every check of ``prepare``, in order, before any SSDS owner runs. Returns what ``prepare`` needs."""

    root = home_root()
    check_home(root, args.ledger_id, {"--pilot": args.pilot, "--map": args.map, "--ssds": args.ssds,
                                      "--summary": args.summary})
    check_no_ledger_yet(root, args.ledger_id)
    public, key_id = key_line(args.public_key, "--public-key")
    excluded = [(path, key_line(path, "--exclude-key")[1]) for path in args.exclude_key]
    check_not_excluded(key_id, excluded)
    protocol = check_protocol(args.protocol)
    places = {"the source": args.source, "the pilot": args.pilot, "the --ssds directory": args.ssds,
              **dict(zip(("the default home", "the default home of the password database"), default_homes()))}
    check_summary_place(args.summary, places)
    check_scratch_place({"the source": args.source, "the pilot": args.pilot, "the SSDS home": root,
                         **dict(zip(("the default home", "the default home of the password database"),
                                    default_homes()))})
    check_pilot(args.pilot)
    check_verified(args.source, args.pilot, args.map)
    recorded = read_map(args.map)
    baseline = full_id(str(recorded.rows[0]["pilot"]), "the map's row 0 pilot commit")
    check_branch(args.pilot, baseline)
    check_line(args.pilot, recorded.rows)
    check_ssds_tree(args.ssds, args.source, args.pilot, recorded.header)
    check_baseline_ssds(args.pilot, baseline, str(recorded.header["ssds_tree"]))
    return {"root": root, "public": public, "key_id": key_id, "protocol": protocol, "recorded": recorded,
            "baseline": baseline}


def summary_of(args: argparse.Namespace, checked: dict, pilot: Path, prepared) -> dict:
    row = checked["recorded"].rows[0]
    subjects = baseline_structure(read_tree(pilot, checked["baseline"]), DEFAULT_MANIFEST_PATH).subjects
    return {
        "schema": SUMMARY_SCHEMA,
        "genesis_digest": prepared.digest,
        "approval_message": str(prepared.workspace / "approval-message.txt"),
        "map": checked["recorded"].header,
        "baseline": {"pilot": row["pilot"], "upstream": row["upstream"]},
        "pilot_repository": str(pilot),
        "ledger_id": args.ledger_id,
        "project": args.project,
        "protocol": checked["protocol"],
        "modes": MODES,
        "subjects": {subject: "UNGOVERNED" for subject in subjects},
        "human_key": {"id": checked["key_id"], "public_key": checked["public"]},
        "dispatcher_keys": [],
        "repositories": None,
    }


def prepare(args: argparse.Namespace) -> int:
    checked = precheck_prepare(args)
    pilot = args.pilot.resolve()
    spec = GenesisSpec(project=args.project, ledger_id=args.ledger_id, product_repository=pilot,
                       baseline_commit=checked["baseline"], human_keys=(checked["public"],),
                       protocol=checked["protocol"], modes=MODES)
    home = AdmissionHome(checked["root"])
    prepared = prepare_genesis(spec, home, lambda commit: read_tree(pilot, commit))
    if not prepared.valid:
        print("genesis refused; nothing was published:")
        for problem in prepared.problems:
            print(f"  - {problem}")
        return 1
    content = json.dumps(summary_of(args, checked, pilot, prepared), indent=2, sort_keys=True) + "\n"
    with args.summary.open("x", encoding="utf-8") as handle:  # never overwrite, atomically
        handle.write(content)
    print(content, end="")
    print(f"summary:          {args.summary}")
    print(signing_conditions(home, args.ledger_id))
    print(f"sign it with:     ssh-keygen -Y sign -f <your private key> -n ssds "
          f"{prepared.workspace / 'approval-message.txt'}")
    return 0


def prepared_source(args: argparse.Namespace, home: AdmissionHome) -> dict:
    """GR48's checks, ``Home.check``, GR49's pilot checks, then the workspace's recorded source, which must name this
    pilot."""

    check_home(home.root, args.ledger_id, {"--pilot": args.pilot})
    home.check(args.ledger_id)
    check_pilot(args.pilot)
    source = json.loads(home.workspace_file(args.ledger_id, "source.json").read_bytes())
    if source.get("product_repository") != str(args.pilot.resolve()):
        raise Refused(f"--pilot {args.pilot} is not the pilot prepared for {args.ledger_id} "
                      f"({source.get('product_repository')})")
    return source


def check_report(home: AdmissionHome, ledger_id: str) -> None:
    """The workspace's report says valid and names the digest of the workspace's proposal, so files a later refused
    ``prepare`` left behind are never admitted."""

    report = json.loads(home.workspace_file(ledger_id, "report.json").read_bytes())
    proposal = json.loads(home.workspace_file(ledger_id, "proposal.json").read_bytes())
    if report.get("valid") is not True or report.get("genesis_digest") != genesis_digest(proposal):
        raise Refused("the workspace's report is not a valid report of its proposal; prepare again")


def admit(args: argparse.Namespace) -> int:
    home = AdmissionHome(home_root())
    source = prepared_source(args, home)
    check_branch(args.pilot, full_id(str(source.get("baseline_commit")), "the prepared baseline"))
    check_report(home, args.ledger_id)
    signature = args.signature.read_text(encoding="utf-8")
    try:
        admitted = admit_genesis(home, args.ledger_id, signature)
    except GenesisRefused as refused:
        print("genesis refused:")
        for problem in refused.problems:
            print(f"  - {problem}")
        return 1
    print(f"admitted:          {admitted.ledger_id} at {admitted.repository}")
    print(f"entry digest:      {admitted.entry_digest}")
    print(f"qualification:     {admitted.qualification}")
    return derived(home, args.ledger_id, args.pilot.resolve())


def derived(home: AdmissionHome, ledger_id: str, pilot: Path) -> int:
    """``write_derivation`` through a ``Composition``'s lazy, memoized reader (Phase G 11e, revision 100): the pilot's
    whole chain is derived, and the eager ``read_tree`` would read a whole tree per call."""

    from ssds.cli import Composition

    composition = Composition(ledger_id, pilot)
    try:
        return write_derivation(home, ledger_id, pilot, composition.trees)
    finally:
        composition.close()


def derive(args: argparse.Namespace) -> int:
    home = AdmissionHome(home_root())
    prepared_source(args, home)
    return derived(home, args.ledger_id, args.pilot.resolve())


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n", 1)[0])
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("prepare", help="check, build and validate the genesis; publishes nothing")
    for name in ("--source", "--pilot", "--map", "--ssds", "--public-key", "--summary"):
        p.add_argument(name, required=True, type=Path)
    p.add_argument("--exclude-key", required=True, type=Path, action="append",
                   help="a live ledger's human public key file; repeat for each")
    for name in ("--project", "--ledger-id", "--protocol"):
        p.add_argument(name, required=True)
    p.set_defaults(run=prepare)
    a = sub.add_parser("admit", help="admit the signed genesis, then derive")
    a.add_argument("--pilot", required=True, type=Path)
    a.add_argument("--ledger-id", required=True)
    a.add_argument("--signature", required=True, type=Path)
    a.set_defaults(run=admit)
    d = sub.add_parser("derive", help="derive the pilot ledger end to end, reading only")
    d.add_argument("--pilot", required=True, type=Path)
    d.add_argument("--ledger-id", required=True)
    d.set_defaults(run=derive)
    args = parser.parse_args(argv)
    try:
        return args.run(args)
    except (Refused, HomeRefused, OSError, ValueError) as why:
        print(f"refused: {why}", file=sys.stderr)
        return 2
    except ResourceExhausted as why:  # a BaseException: SSDS stopped at its own limit (GR57, GR58; 11e's N8)
        print(f"stopped: {why}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
