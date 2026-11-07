"""Scratch-only rerun commits (gate-lift plan §4.7 R64; SD-164; integration design I5 and §8).

Construct this capability explicitly; the production composition wires none. Derivation owns the spec and its
constant metadata. This writer only materializes those bytes and retains a merge commit under its caller's frame.
"""

from __future__ import annotations

import hashlib
import os
import re
import subprocess
from pathlib import Path

from ssds.derivation import IntegrationCommit


class CommitWriteRefused(RuntimeError):
    """The target or spec is outside the scratch writer's contract."""


def _git(repo: Path, args: list[str], data: bytes | None = None, *, check: bool = True) -> subprocess.CompletedProcess:
    # No inherited Git redirection, user/system configuration, replace objects, prompts or scratch hooks.
    env = {k: v for k, v in os.environ.items() if k in ("PATH", "SYSTEMROOT")}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_NO_REPLACE_OBJECTS="1",
               GIT_TERMINAL_PROMPT="0", LC_ALL="C")
    result = subprocess.run(["git", "-C", str(repo), "-c", "core.hooksPath=/dev/null",
                             "-c", "core.useReplaceRefs=false", *args],
                            input=data, capture_output=True, env=env, check=False, timeout=60)
    if check and result.returncode:
        raise CommitWriteRefused(result.stderr.decode("utf-8", "replace").strip())
    return result


def _common_dir(repo: Path) -> Path:
    return Path(_git(repo, ["rev-parse", "--path-format=absolute", "--git-common-dir"])
                .stdout.decode().strip()).resolve()


def _git_path(repo: Path, name: str) -> Path:
    return Path(_git(repo, ["rev-parse", "--path-format=absolute", "--git-path", name])
                .stdout.decode().strip()).resolve()


class IntegrationCommitWriter:
    """An explicit scratch seam; ``governed_product`` is mandatory and is never a write target.

    ``write(spec, frame_id)`` returns the merge commit identity, or ``None`` for empty/unmoved specs (no objects or
    ref). A missing/unknown spec is refused. ``frame_id`` is the caller's ``id(Y)``, not ``id(X)`` from the message.
    The commit is kept reachable by I5's isolated ref, ``refs/ssds/integration/<hex>``, ``<hex>`` the 64 hex digits of
    ``id(X')`` (R64: Git forbids the ``:`` of ``sha256:``), until the ledger's entry commit keeps it (§21, L7).
    Guards run on every call, before any write, including when a caller supplies a path alias or linked worktree.
    """

    def __init__(self, scratch: Path, *, governed_product: Path) -> None:
        self.scratch = Path(scratch)
        self.governed_product = Path(governed_product)

    def write(self, spec: IntegrationCommit, frame_id: str) -> str | None:
        common = _common_dir(self.scratch)
        product_common = _common_dir(self.governed_product)
        top = _git(self.governed_product, ["rev-parse", "--show-toplevel"], check=False)
        product_top = Path(top.stdout.decode().strip()).resolve() if top.returncode == 0 else None
        protected = (product_common,) + ((product_top,) if product_top is not None else ())
        # An independent common directory can still have its objects redirected through a directory symlink.
        if any(path.is_relative_to(root) for path in (common, _git_path(self.scratch, "objects"))
               for root in protected):
            raise CommitWriteRefused("the rerun-commit writer refuses the governed product repository")
        if _git(self.scratch, ["rev-parse", "--show-object-format=storage"]).stdout.strip() != b"sha1":
            raise CommitWriteRefused("the rerun-commit writer requires a SHA-1 scratch repository (R42)")
        if not isinstance(spec, IntegrationCommit):
            raise CommitWriteRefused("a merge spec is required for a frame ref")
        if spec.branch in ("empty", "unmoved"):
            return None
        if spec.branch != "merge" or not spec.objects or spec.commit not in spec.objects:
            raise CommitWriteRefused("a merge spec is required for a frame ref")
        if not isinstance(frame_id, str) or not re.fullmatch(r"sha256:[0-9a-f]{64}", frame_id):
            raise CommitWriteRefused("the frame ref requires id(Y), a transformation identity")
        ref = "refs/ssds/integration/" + frame_id.removeprefix("sha256:")  # I5's isolated ref (R64)
        if any(path.is_relative_to(root) for path in (_git_path(self.scratch, ref),
                                                     _git_path(self.scratch, "logs/" + ref))
               for root in protected):
            raise CommitWriteRefused("the frame ref redirects into the governed product repository")
        old = _git(self.scratch, ["rev-parse", "--verify", "--quiet", ref], check=False)
        if old.returncode not in (0, 1) or old.returncode == 0 and old.stdout.strip().decode() != spec.commit:
            raise CommitWriteRefused("the frame ref is already bound to another commit or cannot be read")

        # Validate the complete object set before materializing anything; do not rewrite metadata or re-encode it.
        objects = []
        for oid, loose in spec.objects.items():
            header, separator, body = loose.partition(b"\0")
            kind, space, size = header.partition(b" ")
            if not separator or not space or kind not in (b"blob", b"tree", b"commit") \
                    or size != str(len(body)).encode("ascii") or hashlib.sha1(loose).hexdigest() != oid \
                    or oid == spec.commit and kind != b"commit":
                raise CommitWriteRefused("the spec's object bytes do not match their declared identities")
            objects.append((oid, kind.decode("ascii"), body))
        for oid, kind, body in objects:
            if _git(self.scratch, ["cat-file", "-e", oid], check=False).returncode == 0:
                continue
            written = _git(self.scratch, ["hash-object", "-w", "-t", kind, "--stdin"], body).stdout.strip().decode()
            if written != oid:
                raise CommitWriteRefused("the written object identity differs from the spec")
        # Read back the actual commit and hash it independently through Git, including on a repeat call.
        body = _git(self.scratch, ["cat-file", "commit", spec.commit]).stdout
        written = _git(self.scratch, ["hash-object", "-t", "commit", "--stdin"], body).stdout.strip().decode()
        if written != spec.commit:
            raise CommitWriteRefused("the written commit identity differs from the spec")
        if old.returncode == 1:
            created = _git(self.scratch, ["update-ref", "--no-deref", ref, written, "0" * 40], check=False)
            if created.returncode and _git(self.scratch, ["show-ref", "--verify", "--hash", ref]).stdout.strip() \
                    != written.encode("ascii"):
                raise CommitWriteRefused("the frame ref could not be created")
        return written


__all__ = ["CommitWriteRefused", "IntegrationCommitWriter"]
