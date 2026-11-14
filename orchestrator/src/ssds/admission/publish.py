"""The publisher's machinery (catalogue §22.3-§22.4; the integration design I9; gate-lift plan §4.9, L7a).

One :class:`Publisher` per Admission incarnation, constructed only in tests or in an explicit scratch composition.
The CLI's signed fixture collection composition can write isolated offers. Every write refuses the governed product
repository (the design §8; R109). It holds:

* the scratch product repository and its integration ref, read by :meth:`Publisher.read_ref` (``L``, R93);
* this incarnation's attempted set, in memory only (§22.3: "No durable attempt log exists");
* the first instant this incarnation observed each effect awaiting takeover, on an injected monotonic clock (R102).

It materializes ``C_n`` (I5's merge commit) and ``F_k`` (:func:`ssds.derivation.fence_spec`) from their pure specs,
writing each spec's loose objects with ``hash-object -w`` behind a create-only isolated ref (R95), and it moves the
integration ref by compare-and-swap from the exact predecessor. A lost compare-and-swap, the ref holding another
commit, is an attempt; a Git failure is not, and raises :class:`PublicationFailed`, on which Admission halts (§22.4:
appends stop, fail closed; R101). SHA-1 repositories only (R42, R115).

Its writer is its own: Admission may not import the Dispatcher, so it does not reuse ``dispatcher.effects``
(SD-164's two writers).
"""

from __future__ import annotations

import hashlib
import os
import re
import subprocess
import time
from collections.abc import Callable
from pathlib import Path

from ssds.derivation import IntegrationCommit

_SHA1 = re.compile(r"[0-9a-f]{40}")


class PublishRefused(RuntimeError):
    """The target or spec is outside the publisher's contract: the governed product repository, a non-SHA-1
    repository, an isolated ref bound to another commit, or object bytes that do not match their identities."""


class PublicationFailed(RuntimeError):
    """Git could not read or move the integration ref, or a Git process did not complete (a timeout, an unreachable
    host: §22.4, appends stop; Admission halts). Never an attempt."""


def _git(repo: Path, args: list[str], data: bytes | None = None, *, check: bool = True) -> subprocess.CompletedProcess:
    # No inherited Git redirection, user/system configuration, replace objects, prompts or hooks.
    env = {k: v for k, v in os.environ.items() if k in ("PATH", "SYSTEMROOT")}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_NO_REPLACE_OBJECTS="1",
               GIT_TERMINAL_PROMPT="0", LC_ALL="C")
    try:
        result = subprocess.run(["git", "-C", str(repo), "-c", "core.hooksPath=/dev/null",
                                 "-c", "core.useReplaceRefs=false", *args],
                                input=data, capture_output=True, env=env, check=False, timeout=60)
    except (subprocess.SubprocessError, OSError) as why:
        # an unresponsive or unreachable host, or no Git at all: an operational failure, never an attempt or a lost
        # compare-and-swap (§22.4: appends stop, fail closed; R101; L7c's checks, K4)
        raise PublicationFailed(f"git {args[0] if args else ''} did not complete: {why}") from None
    if check and result.returncode:
        raise PublishRefused(result.stderr.decode("utf-8", "replace").strip())
    return result


def _path(repo: Path, args: list[str]) -> Path:
    return Path(_git(repo, ["rev-parse", "--path-format=absolute", *args]).stdout.decode().strip()).resolve()


class Publisher:
    """§22.3's publisher for one incarnation over a scratch product repository; ``governed_product`` is mandatory
    and is never a write target."""

    collection_only = False

    def __init__(self, scratch: Path, ref: str, *, governed_product: Path,
                 clock: Callable[[], float] = time.monotonic) -> None:
        self.scratch = Path(scratch)
        self.ref = ref
        self.governed_product = Path(governed_product)
        self.clock = clock
        self.attempted: set[int] = set()  # positions of effects this incarnation has compare-and-swapped
        self.first_seen: dict[int, float] = {}  # R102: the first observation of each effect awaiting takeover

    # -- guards ---------------------------------------------------------------------------------------------------

    def _guard(self, *refs: str) -> None:
        """Refuse the governed product repository (its common directory, work tree, or an object or ref path
        redirected into either) and any non-SHA-1 scratch repository, before any write."""

        common = _path(self.scratch, ["--git-common-dir"])
        product_common = _path(self.governed_product, ["--git-common-dir"])
        top = _git(self.governed_product, ["rev-parse", "--show-toplevel"], check=False)
        protected = (product_common,) + ((Path(top.stdout.decode().strip()).resolve(),) if top.returncode == 0 else ())
        paths = [common, _path(self.scratch, ["--git-path", "objects"])]
        for ref in refs:
            paths += [_path(self.scratch, ["--git-path", ref]), _path(self.scratch, ["--git-path", "logs/" + ref])]
        if any(path.is_relative_to(root) for path in paths for root in protected):
            raise PublishRefused("the publisher refuses the governed product repository")
        if _git(self.scratch, ["rev-parse", "--show-object-format=storage"]).stdout.strip() != b"sha1":
            raise PublishRefused("the publisher requires a SHA-1 product repository (R42, R115)")

    # -- the live ref -----------------------------------------------------------------------------------------------

    def read_ref(self) -> str:
        """``L``, the integration ref's commit (R93). A missing or unreadable ref is a Git failure."""

        result = _git(self.scratch, ["rev-parse", "--verify", "--quiet", self.ref + "^{commit}"], check=False)
        head = result.stdout.decode().strip()
        if result.returncode or not _SHA1.fullmatch(head):
            raise PublicationFailed(f"the integration ref {self.ref} cannot be read")
        return head

    def require_collection_head(self, expected: str) -> None:
        """A fixture collection pass observes the exact published head."""

        from .request import AdmissionHalted

        try:
            actual = self.read_ref()
        except (PublicationFailed, PublishRefused) as exc:
            raise AdmissionHalted(str(exc)) from None
        if actual != expected:
            raise AdmissionHalted("the fixture integration branch differs from the qualified ledger head")

    def collection_location(self) -> dict[str, str]:
        """The repository identity and observed ref bound to a workspace."""

        from .request import BoundaryRefused

        try:
            self._guard(self.ref)
            return {"repository": str(_path(self.scratch, ["--git-common-dir"])), "ref": self.ref}
        except (PublicationFailed, PublishRefused) as exc:
            raise BoundaryRefused(str(exc)) from None

    def compare_and_swap(self, position: int, old: str, new: str) -> bool:
        """Move the integration ref ``old -> new`` from the exact predecessor (§22.3), marking ``position``
        attempted. ``True`` when it moved; ``False`` when the ref held another commit (a lost compare-and-swap,
        still an attempt). A Git failure raises :class:`PublicationFailed` and is never an attempt (R101)."""

        self._guard(self.ref)
        if not (_SHA1.fullmatch(old) and _SHA1.fullmatch(new)):
            raise PublishRefused("a compare-and-swap needs two commit identities")
        moved = _git(self.scratch, ["update-ref", "--no-deref", self.ref, new, old], check=False)
        if moved.returncode == 0:
            self.attempted.add(position)
            return True
        # Only Git's own expected-value refusal is a lost compare-and-swap, confirmed by the ref's value; any other
        # failure (a held lock, an unwritable ref, even with a foreign value there) fails closed (Codex re-check M3).
        refused = re.search(r"is at ([0-9a-f]{40}) but expected " + re.escape(old),
                            moved.stderr.decode("utf-8", "replace"))
        current = _git(self.scratch, ["rev-parse", "--verify", "--quiet", self.ref], check=False)
        at = current.stdout.decode().strip()
        if refused is not None and current.returncode == 0 and at == refused.group(1) and at != old:
            self.attempted.add(position)
            return False
        raise PublicationFailed(f"the integration ref {self.ref} could not be moved: "
                                + moved.stderr.decode("utf-8", "replace").strip())

    # -- the takeover wait (R102) ----------------------------------------------------------------------------------

    def takeover_due(self, position: int, wait_seconds: float) -> bool:
        """Whether this incarnation may fence the effect at ``position``: ``wait_seconds`` after its first
        observation of it awaiting takeover. The instant is recorded once and never restarted by later calls."""

        now = self.clock()
        first = self.first_seen.setdefault(position, now)
        return now - first >= wait_seconds

    # -- materializing (R95) ---------------------------------------------------------------------------------------

    def materialize(self, spec: IntegrationCommit, isolated: str) -> str | None:
        """Write a merge or fence spec's objects and keep the commit behind the create-only isolated ref
        ``refs/ssds/<isolated>`` (accepting the same commit there already). ``None`` for the empty and unmoved
        branches, which write nothing. Returns the commit identity, read back and hashed by Git."""

        if not isinstance(spec, IntegrationCommit):
            raise PublishRefused("a merge or fence spec is required")
        if spec.branch in ("empty", "unmoved"):
            return None
        namespaces = {"merge": "integration", "fence": "fence", "offer": "offer"}
        namespace = namespaces.get(spec.branch)
        if namespace is None or not spec.objects or spec.commit not in spec.objects:
            raise PublishRefused("a merge, fence or offer spec with its objects is required")
        if not re.fullmatch(namespace + r"/[0-9a-f]{40,64}", isolated):
            raise PublishRefused("the isolated ref must match the spec's namespace")
        ref = "refs/ssds/" + isolated
        self._guard(ref)
        old = _git(self.scratch, ["rev-parse", "--verify", "--quiet", ref], check=False)
        if old.returncode not in (0, 1) or old.returncode == 0 and old.stdout.strip().decode() != spec.commit:
            raise PublishRefused("the isolated ref is already bound to another commit or cannot be read")
        objects = []
        for oid, loose in spec.objects.items():
            header, separator, body = loose.partition(b"\0")
            kind, space, size = header.partition(b" ")
            if not separator or not space or kind not in (b"blob", b"tree", b"commit") \
                    or size != str(len(body)).encode("ascii") or hashlib.sha1(loose).hexdigest() != oid \
                    or oid == spec.commit and kind != b"commit":
                raise PublishRefused("the spec's object bytes do not match their declared identities")
            objects.append((oid, kind.decode("ascii"), body))
        if spec.branch == "fence":  # tree(F_k) must be tree(B_n) exactly, as Git holds it (§22.3)
            base_tree = _git(self.scratch, ["rev-parse", spec.parents[0] + "^{tree}"]).stdout.strip().decode()
            commit_body = next(b for o, _, b in objects if o == spec.commit)
            first = commit_body.split(b"\n", 1)[0]  # a commit body's first line is "tree <id>"
            if not first.startswith(b"tree ") or first[5:].decode("ascii", "replace") != base_tree:
                raise PublishRefused("the fence spec's tree is not tree(B_n)")
        for oid, kind, body in objects:
            if _git(self.scratch, ["cat-file", "-e", oid], check=False).returncode == 0:
                continue
            written = _git(self.scratch, ["hash-object", "-w", "-t", kind, "--stdin"], body).stdout.strip().decode()
            if written != oid:
                raise PublishRefused("the written object identity differs from the spec")
        body = _git(self.scratch, ["cat-file", "commit", spec.commit]).stdout
        written = _git(self.scratch, ["hash-object", "-t", "commit", "--stdin"], body).stdout.strip().decode()
        if written != spec.commit:
            raise PublishRefused("the written commit identity differs from the spec")
        if old.returncode == 1:
            created = _git(self.scratch, ["update-ref", "--no-deref", ref, written, "0" * 40], check=False)
            if created.returncode and _git(self.scratch, ["show-ref", "--verify", "--hash", ref]).stdout.strip() \
                    != written.encode("ascii"):
                raise PublishRefused("the isolated ref could not be created")
        return written


class CollectionPublisher(Publisher):
    """The scratch writer's restricted capability for a signed fixture collection pass."""

    collection_only = True

    def compare_and_swap(self, position: int, old: str, new: str) -> bool:
        raise PublishRefused("Dispatcher collection cannot move the integration ref")

    def materialize(self, spec: IntegrationCommit, isolated: str) -> str | None:
        if not isinstance(spec, IntegrationCommit) or spec.branch != "offer":
            raise PublishRefused("Dispatcher collection can only materialize an isolated offer")
        return super().materialize(spec, isolated)


__all__ = ["CollectionPublisher", "PublicationFailed", "PublishRefused", "Publisher"]
