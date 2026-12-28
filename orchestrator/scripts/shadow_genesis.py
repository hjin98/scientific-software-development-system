#!/usr/bin/env python3
"""The shadow genesis of this repository (Phase D step 7; Manual §19.9 Case B).

Three steps, run by the operator in their own terminal; the human gate between
the first two is the stakeholder's SSH signature, made with their own key:

    python orchestrator/scripts/shadow_genesis.py prepare --public-key ~/.ssh/ssds-genesis.pub
    ssh-keygen -Y sign -f ~/.ssh/ssds-genesis -n ssds <approval message printed by prepare>
    python orchestrator/scripts/shadow_genesis.py admit --signature <approval message>.sig

``prepare`` builds and validates the genesis in the SSDS home's isolated
workspace and prints the validation report and the genesis digest; nothing is
published. ``admit`` appends and admits it in the dedicated ledger repository
in the SSDS home, then derives the ledger end to end and writes that report.
``derive`` repeats the end-to-end derivation; it qualifies the ledger first (declared witnesses,
their retirement statements, the high-water mark) and makes a current assertion only at a current-qualified
head ``H*``, which it then keeps as the high-water mark (Manual §23.4); else historical views only. The repository is
only read: every subject is ``LEGACY(p)`` (the accepted protocol, from
``PROTOCOL-RELEASE-STATE.yaml``) or ``UNGOVERNED``.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPOSITORY / "orchestrator" / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from clone_boundary import ENV, HARDENED  # noqa: E402
from ssds.admission.genesis import (  # noqa: E402
    AdmissionHome,
    GenesisRefused,
    GenesisSpec,
    admit_genesis,
    prepare_genesis,
    signing_conditions,
)
from ssds.cli import HomeAccess  # noqa: E402
from ssds.content import read_tree  # noqa: E402
from ssds.core.api.v1 import ssds_home  # noqa: E402
from ssds.derivation import Consequences  # noqa: E402
from ssds.interface.operations import present  # noqa: E402
from ssds.ledger.qualification import JSON_BYTES, HomeRefused, WitnessModel, decode_json, read_whole  # noqa: E402

LEDGER_ID = "ssdp-shadow"
PROJECT = "hjin98/scientific-software-development-protocol"
LEGACY_SUBJECTS = ("ssdp.protocol", "ssds8.manual")


def accepted_protocol(repository: Path) -> str:
    """The accepted-current protocol version, resolved from the release-state owner, never assumed."""

    text = (repository / "PROTOCOL-RELEASE-STATE.yaml").read_text(encoding="utf-8")
    match = re.search(r'^accepted_current:\n\s+version:\s*"([^"]+)"', text, re.MULTILINE)
    if not match:
        raise SystemExit("PROTOCOL-RELEASE-STATE.yaml names no accepted_current version")
    return match.group(1)


def resolve_commit(repository: Path, revision: str) -> str:
    result = subprocess.run(["git", *HARDENED, "-C", str(repository), "rev-parse", "--verify", "--quiet",
                             revision + "^{commit}"], capture_output=True, text=True, check=False, env=ENV)
    if result.returncode != 0:
        raise SystemExit(f"{revision} is not a commit of {repository}")
    return result.stdout.strip()


def witness_set(path: str) -> dict:
    """The set that ``--witnesses`` names, in the form of ``recover --witnesses``, and its class (Phase H H3R11)."""

    try:
        raw = decode_json(read_whole(Path(path).expanduser(), JSON_BYTES))
        return {"witnesses": raw, "deployment_class": WitnessModel.from_json(raw).deployment_class}
    except (OSError, ValueError) as why:
        raise SystemExit(f"cannot read the witness set in {path}: {why}") from None


def prepare(args: argparse.Namespace) -> int:
    repository = Path(args.repository).resolve()
    protocol = accepted_protocol(repository)
    public = Path(args.public_key).expanduser().read_text(encoding="utf-8").strip()
    modes = {s: {"mode": "LEGACY", "protocol": protocol} for s in LEGACY_SUBJECTS}
    modes["*"] = {"mode": "UNGOVERNED"}
    spec = GenesisSpec(project=PROJECT, ledger_id=args.ledger_id, product_repository=repository,
                       baseline_commit=resolve_commit(repository, args.baseline), human_keys=(public,),
                       protocol=protocol, modes=modes, **({} if args.witnesses is None else witness_set(args.witnesses)))
    home = AdmissionHome(ssds_home())
    prepared = prepare_genesis(spec, home, lambda commit: read_tree(repository, commit))
    if prepared.report is not None:
        print(f"validation report: {prepared.report}")
    if not prepared.valid:
        print("genesis refused; nothing was published:")
        for problem in prepared.problems:
            print(f"  - {problem}")
        return 1
    message = prepared.workspace / "approval-message.txt"
    print(f"genesis digest:    {prepared.digest}")
    print(f"approval message:  {message}")
    print(signing_conditions(home, args.ledger_id, prepared.genesis["fields"]["witnesses"]))
    print(f"sign it with:      ssh-keygen -Y sign -f <your private key> -n ssds {message}")
    return 0


def derivation_report(home: AdmissionHome, ledger_id: str, repository: Path, trees=None) -> dict:
    """The end-to-end derivation report. Qualification and the current assertion are the Interface's, the one
    owner of presenting anything as current (Phase E plan §2): it qualifies the chain against the declared
    witnesses, their retirement statements and the high-water mark, derives the qualified prefix through ``H*`` and
    keeps ``H*`` as the high-water mark (Manual §23.4); with no current-qualified head, historical views only.
    ``trees`` reads the trees; by default the eager ``read_tree``, one whole tree per call. The pilot tools pass a
    ``Composition``'s memoized lazy reader, so a long chain is not read the slow way (Phase G 11e, revision 100)."""

    presented = present(HomeAccess(home, ledger_id),
                        trees if trees is not None else (lambda commit: read_tree(repository, commit)))
    q = presented.qualification
    report: dict = {
        "ledger_id": ledger_id,
        "entries": presented.entries,
        "qualification": presented.state,
        "qualified_head": q.head if q is not None and q.current else None,
        "qualified_head_digest": q.head_digest if q is not None and q.current else None,
        "provisional": q.provisional if q is not None and q.current else None,
        "critical": list(q.critical) if q is not None else [],
        "witness_set": presented.witness_set,
    }
    if presented.workflow is None:
        report.update(current_assertion=False, assertion_withheld=list(presented.withheld), subjects={},
                      findings=[], obligations=[])
        return report
    view = Consequences(presented.workflow.d)
    structure = view.s.view.structure
    subjects = sorted(u for u, unit in structure.units.items() if unit.subject)
    report.update(
        position=view.s.n,
        head=view.s.h.chain.entries[view.s.n].digest,
        current_assertion=presented.current,
        assertion_withheld=list(presented.withheld),
        subjects={s: {"mode": view.s.mode(s), "rev": view.s.cur(s), "valid": view.support.valid(s),
                      "parts": sorted(u for u in structure.units if structure.subj(u) == s and u != s)}
                  for s in subjects},
        findings=[[f.code, f.attention, list(f.about), f.detail] for f in view.findings],
        obligations=[[o.kind, list(o.about), o.detail] for o in view.obligations],
    )
    return report


def admit(args: argparse.Namespace) -> int:
    repository = Path(args.repository).resolve()
    home = AdmissionHome(ssds_home())
    signature = Path(args.signature).expanduser().read_text(encoding="utf-8")
    try:
        admitted = admit_genesis(home, args.ledger_id, signature)
    except GenesisRefused as refused:
        print("genesis refused:")
        for problem in refused.problems:
            print(f"  - {problem}")
        return 1
    print(f"admitted:          {admitted.ledger_id} at {admitted.repository}")
    print(f"entry digest:      {admitted.entry_digest}")
    print(f"entry commit:      {admitted.entry_commit}")
    print(f"qualification:     {admitted.qualification}")
    return write_derivation(home, args.ledger_id, repository)


def write_derivation(home: AdmissionHome, ledger_id: str, repository: Path, trees=None) -> int:
    home.check(ledger_id)
    report = derivation_report(home, ledger_id, repository, trees)
    path = home.write_workspace(ledger_id, "derivation.json",
                                (json.dumps(report, indent=2, sort_keys=True) + "\n").encode("utf-8"))
    print(f"derivation report: {path}")
    print(f"qualification:     {report['qualification']}"
          + (f" at {report['qualified_head']}" if report["qualified_head"] is not None else "")
          + (f", provisional {report['provisional']}" if report["provisional"] is not None else ""))
    print(f"current assertion: {report['current_assertion']}")
    for reason in report["assertion_withheld"]:
        print(f"  withheld: {reason}")
    return 0 if report["current_assertion"] else 1


def derive(args: argparse.Namespace) -> int:
    try:
        return write_derivation(AdmissionHome(ssds_home()), args.ledger_id, Path(args.repository).resolve())
    except HomeRefused as refused:
        print(f"refused: {refused}")
        return 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n", 1)[0])
    parser.add_argument("--repository", default=str(REPOSITORY), help="the repository whose history is the baseline")
    parser.add_argument("--ledger-id", default=LEDGER_ID)
    commands = parser.add_subparsers(dest="command", required=True)
    p = commands.add_parser("prepare", help="build and validate the genesis; publishes nothing")
    p.add_argument("--public-key", required=True, help="the stakeholder's OpenSSH Ed25519 public key file")
    p.add_argument("--baseline", default="HEAD", help="the baseline commit (default: HEAD)")
    p.add_argument("--witnesses", help="a file with the witness set, as JSON (default: one folder in the SSDS home)")
    p.set_defaults(run=prepare)
    a = commands.add_parser("admit", help="append and admit the prepared genesis once signed")
    a.add_argument("--signature", required=True, help="the ssh-keygen -Y sign output for the approval message")
    a.set_defaults(run=admit)
    d = commands.add_parser("derive", help="derive the shadow ledger end to end, reading only")
    d.set_defaults(run=derive)
    args = parser.parse_args(argv)
    return args.run(args)


if __name__ == "__main__":
    raise SystemExit(main())
