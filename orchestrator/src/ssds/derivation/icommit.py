"""The integration commit's pure spec (the integration design I5; gate-lift plan §4.6, L4a; SD-164, SD-169).

``icommit(X, H)`` is the commit an integration of a pending ``X = (B, C, A)`` at admitted head ``H`` admits, with no
own-unit move (I2):
* **empty**, tested first: ``merge3(tree(B), tree(H), tree(C)) = tree(H)`` gives ``H`` itself (catalogue §10.4:
  "integrated as an empty transformation (``C_n = B_n``)"), so the integration is of ``X`` itself;
* **unmoved**: ``H = B`` gives ``C``, the integration of ``X`` itself;
* **merge**, otherwise: the commit of the pinned merge (§7.2) with parents ``[H, C]``, a fixed SSDS machinery identity
  as author and committer at the constant time ``0 +0000``, and the message ``ssds integrate <ledger_id> <id(X)> onto
  <H>``. That commit is ``C'`` of the rebase ``X'_H = (H, C', A)`` (§7.6, §8.3 step 2).

The commit's identity is a function of ``(ledger_id, X, H)`` and the three trees' contents alone: its metadata are
constants or ledger identities, never values read from ``H`` or ``C``, and its objects are encoded here in Git's
loose-object format over the paths, modes and bytes a :class:`~ssds.content.Tree` holds. So every component that
computes it gets the same commit, and a writer (the Dispatcher's execution effects at L5, ``admission.publish`` at L7)
that writes it twice writes the same objects. Derivation writes nothing and reads no commit metadata.

The object format is SHA-1, the format of this program's repositories (R42). For any other format there is no merge
branch: :func:`icommit_spec` returns ``None`` there, so step 2 refuses a rebase frame, and the writers refuse a
non-SHA-1 product repository. Nothing here reaches a real ledger (F1, GR13).
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from typing import Any, Callable, Mapping

from ssds.content import Tree, merge3

#: author and committer of every integration commit: no person's name or address (SD-169)
MACHINERY_IDENTITY = b"SSDS machinery <ssds@machinery.invalid>"
#: the constant time, as Git stores it (SD-169; a writer passes it to Git as ``@0 +0000``, the design's D3)
CONSTANT_TIME = b"0 +0000"
_SHA1 = re.compile(r"[0-9a-f]{40}")
_TREE_MODE = b"40000"


def _object(kind: bytes, body: bytes) -> tuple[str, bytes]:
    """``(identity, loose object)`` of a Git object: ``<kind> <size>\\0<body>`` and its SHA-1."""

    loose = kind + b" " + str(len(body)).encode("ascii") + b"\0" + body
    return hashlib.sha1(loose).hexdigest(), loose  # noqa: S324 - Git's object identity, not a security digest


def blob(data: bytes) -> tuple[str, bytes]:
    return _object(b"blob", data)


def _sort_key(name: bytes, is_tree: bool) -> bytes:
    """Git orders a tree's entries by name, a subtree's name compared as if it ended in ``/``."""

    return name + b"/" if is_tree else name


def tree_objects(tree: Tree) -> tuple[str, dict[str, bytes]]:
    """``(root identity, every blob and tree object)`` of a flat path map, nested as Git stores it."""

    objects: dict[str, bytes] = {}
    root: dict[bytes, Any] = {}
    for path, entry in tree.items():
        parts = path.encode("utf-8").split(b"/")
        node = root
        for part in parts[:-1]:
            node = node.setdefault(part, {})
            if not isinstance(node, dict):
                raise ValueError(f"{path}: a path below a file")
        if parts[-1] in node:
            raise ValueError(f"{path}: a file where a directory is")
        node[parts[-1]] = entry

    def encode(node: dict[bytes, Any]) -> str:
        rows = []
        for name, child in node.items():
            if isinstance(child, dict):
                rows.append((_sort_key(name, True), _TREE_MODE, name, bytes.fromhex(encode(child))))
            elif child.mode == "160000":
                oid = child.data.decode("ascii")
                if not _SHA1.fullmatch(oid):
                    raise ValueError(f"gitlink {oid!r} is not a SHA-1 identity")
                rows.append((_sort_key(name, False), b"160000", name, bytes.fromhex(oid)))
            else:
                oid, loose = blob(child.data)
                objects[oid] = loose
                rows.append((_sort_key(name, False), child.mode.encode("ascii"), name, bytes.fromhex(oid)))
        body = b"".join(mode + b" " + name + b"\0" + raw for _, mode, name, raw in sorted(rows))
        oid, loose = _object(b"tree", body)
        objects[oid] = loose
        return oid

    return encode(root), objects


def commit_object(tree_id: str, parents: tuple[str, ...], message: str) -> tuple[str, bytes]:
    signature = MACHINERY_IDENTITY + b" " + CONSTANT_TIME
    body = b"tree " + tree_id.encode("ascii") + b"\n"
    body += b"".join(b"parent " + p.encode("ascii") + b"\n" for p in parents)
    body += b"author " + signature + b"\ncommitter " + signature + b"\n\n" + message.encode("utf-8")
    return _object(b"commit", body)


def integration_message(ledger_id: str, transformation_id: str, head: str) -> str:
    return f"ssds integrate {ledger_id} {transformation_id} onto {head}\n"


def fence_message(ledger_id: str, n: int, k: int) -> str:
    """§22.3's fence commit message, ``ssds fence <ledger_id> #<n> by #<k>``."""

    return f"ssds fence {ledger_id} #{n} by #{k}\n"


@dataclass(frozen=True)
class IntegrationCommit:
    """``icommit(X, H)`` and what a writer needs to materialize it."""

    branch: str                      # "empty", "unmoved" or "merge"; "fence" for a fence commit (fence_spec)
    commit: str                      # C_n: H, C or the merge commit C'
    parents: tuple[str, ...] = ()    # the merge commit's [H, C]; empty otherwise
    tree: Tree | None = None         # the merged tree, in the merge branch
    message: str = ""
    objects: Mapping[str, bytes] = None  # type: ignore[assignment]  # the merge branch's loose objects, by identity

    @property
    def rebase(self) -> bool:
        return self.branch == "merge"


def collected_offer_spec(ledger_id: str, result: str, base: str, snapshot: Tree) -> IntegrationCommit:
    """An exact collected tree with one parent and metadata fixed by the admitted result."""

    if not _SHA1.fullmatch(base):
        raise ValueError("collection needs a SHA-1 base")
    tree, objects = tree_objects(snapshot)
    message = f"ssds collect {ledger_id} {result}\n"
    commit, body = commit_object(tree, (base,), message)
    return IntegrationCommit("offer", commit, (base,), snapshot, message, {**objects, commit: body})


def icommit_spec(x: Any, head: str, trees: Callable[[str], Tree], manifest_path: str,
                 ledger_id: str) -> IntegrationCommit | None:
    """I5's function for transformation ``x`` (``id``, ``base``, ``candidate``) at admitted head ``head``; ``None``
    where the merge conflicts (no frame, I1 end 3a), where the merge branch would need a non-SHA-1 object (R42), or
    where the merged path map is no Git tree (a file and a directory of one name, which ``merge3`` does not refuse:
    the frame's owner reconciles that at L4b). A tree the reader cannot supply raises, as ``Frame`` does."""

    base_tree, head_tree, cand_tree = trees(x.base), trees(head), trees(x.candidate)
    merged, _ = merge3(base_tree, head_tree, cand_tree, manifest_path)
    if merged is None:
        return None
    if dict(merged.items()) == dict(head_tree.items()):
        return IntegrationCommit("empty", head)
    if head == x.base:
        return IntegrationCommit("unmoved", x.candidate)
    if not (_SHA1.fullmatch(head) and _SHA1.fullmatch(x.candidate)):
        return None
    try:
        tree_id, objects = tree_objects(merged)
    except ValueError:
        return None  # a gitlink in another object format, or a file and a directory of one name
    message = integration_message(ledger_id, x.id, head)
    commit_id, loose = commit_object(tree_id, (head, x.candidate), message)
    return IntegrationCommit("merge", commit_id, (head, x.candidate), merged, message, {**objects, commit_id: loose})


def fence_spec(ledger_id: str, n: int, k: int, base: str, trees: Callable[[str], Tree]) -> IntegrationCommit | None:
    """The fence commit ``F_k`` of admission ``n`` created by entry ``k`` (catalogue §22.3; gate-lift plan R95): tree
    ``tree(B_n)``, parent ``B_n``, message :func:`fence_message`, and SD-169's machinery identity and constant time,
    carried from the integration commit. A function of ``(ledger_id, n, k, B_n)`` and ``tree(B_n)`` alone, so racing
    incarnations write the same object and distinct fences have distinct identities. ``None`` for a non-SHA-1 base
    (R42, R115)."""

    if not _SHA1.fullmatch(base):
        return None
    tree = trees(base)
    try:
        tree_id, objects = tree_objects(tree)
    except ValueError:
        return None
    message = fence_message(ledger_id, n, k)
    commit_id, loose = commit_object(tree_id, (base,), message)
    return IntegrationCommit("fence", commit_id, (base,), tree, message, {**objects, commit_id: loose})


def is_rebase_of(y: Any, x: Any, trees: Callable[[str], Tree], manifest_path: str, ledger_id: str,
                 parents: Callable[[str], tuple[str, ...] | None] | None = None, unreadable: str = "no") -> bool:
    """Whether transformation ``y = (B2, C2, A2)`` is the merge-branch rebase of ``x`` onto ``B2``: ``C2`` is
    ``icommit(x, B2)``'s commit and ``A2 = A`` (the integration design I5; ``REF_REBASE_IDENTITY``). The parents of
    ``C2`` only filter: where they read anything but ``[B2, C]`` no spec can match, and where they cannot be read the
    spec is computed. The spec's equality decides (gate-lift plan §4.6, L4b; re-check RB1).

    A tree that cannot be read answers "no" for ``REF_REBASE_IDENTITY``'s guard (``unreadable="no"``: it never
    refuses on what it cannot read), and raises for derivation's readback (``unreadable="raise"``: never "no
    match", gate-lift plan §4.9, R97 and R100's three-valued test)."""

    if y.adopts != x.adopts or y.id == x.id:
        return False
    read = parents(y.candidate) if parents is not None else None
    if read is not None and read != (y.base, x.candidate):
        return False
    try:
        spec = icommit_spec(x, y.base, trees, manifest_path, ledger_id)
    except Exception:  # an unreadable tree: no spec, so no match (the guard never refuses on what it cannot read)
        if unreadable == "raise":
            raise
        return False
    return spec is not None and spec.rebase and spec.commit == y.candidate


def rebase_identity_refused(new: Any, submitted: Any, trees: Callable[[str], Tree], manifest_path: str,
                            ledger_id: str, parents: Callable[[str], tuple[str, ...] | None] | None = None) -> bool:
    """``REF_REBASE_IDENTITY`` (I5, revisions 3-4; re-check NB2): ``new`` is the merge-branch rebase of some submitted
    transformation, or some submitted transformation is ``new``'s, whatever the other's state. So each integration
    entry reads back to exactly one submitted transformation."""

    pool = [x for x in submitted if x.id != new.id]
    return any(is_rebase_of(new, x, trees, manifest_path, ledger_id, parents) for x in pool) or \
        any(is_rebase_of(x, new, trees, manifest_path, ledger_id, parents) for x in pool)


__all__ = ["CONSTANT_TIME", "IntegrationCommit", "MACHINERY_IDENTITY", "blob", "commit_object", "icommit_spec",
           "integration_message", "is_rebase_of", "rebase_identity_refused", "tree_objects"]
