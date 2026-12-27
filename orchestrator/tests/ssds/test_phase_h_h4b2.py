"""Phase H part H4b-2 (plan §3.8, readings H4R6 to H4R9; C-H1, C-H4): the crash sweeps of the writes that H2 and H3 added,
in the harness of ``test_phase_h_h4b1`` and by its rules. A local Git witness gets each addition whole, by the move of its
ref, or not at all (H3R1, H3R2); a genesis on a named set is finished by the same command (H3R11); a recovery goes on from
another copy that is read through a private view (HR13, HR14, HR28); and a repository that is lost or damaged is replaced
whole (HR31). Real kills only; the expected raw state is computed here from the fixture and from the boundaries passed."""

from __future__ import annotations

import contextlib
import hashlib
import json
import os
import random
import shutil
import subprocess
import tempfile
import unittest
from collections.abc import Callable, Iterator
from pathlib import Path
from unittest import mock

from ssds.admission import engine
from ssds.admission.checks import secret_detected
from ssds.admission.engine import Admission, AdmissionHalted, Source
from ssds.admission.genesis import GenesisRefused, host_key
from ssds.core.api.v1 import canonical_json
from ssds.ledger import restore as restoring
from ssds.ledger.append import AppendFailed, import_commits, write_checkpoint, write_retirement
from ssds.ledger.read import ledger_ref

from . import test_phase_h_h2b as h2b, test_phase_h_h2c as h2c, test_phase_h_h4a1 as h4a1, test_phase_h_h4b1 as h4b1
from ._cuts import Effect
from ._fixtures import git, sshsig
from .test_phase_h_h1b import SHAPE, Ledger
from .test_phase_h_h1c import LOSS, RESOLUTION
from .test_phase_h_h3b import SSDS, Stores, bare, raw
from .test_phase_h_h4b1 import Entered, entered, through

#: What every commit at a local Git witness says beside its tree and its parent (H3R1).
SIGNED = b"SSDS Witness <ssds-witness@invalid> 946684800 +0000"


def oid(kind: str, data: bytes) -> str:
    return hashlib.sha1(f"{kind} {len(data)}\0".encode() + data).hexdigest()


def addition(before: str | None, files: dict[str, bytes]) -> list[str]:
    """H3R1's write order: blobs (notice first), tree, commit, with names sorted in the tree."""

    blobs = {name: oid("blob", data) for name, data in files.items()}
    tree = oid("tree", b"".join(b"100644 " + name.encode() + b"\0" + bytes.fromhex(blob)
                                for name, blob in sorted(blobs.items())))
    parent = b"" if before is None else f"parent {before}\n".encode()
    commit = oid("commit", b"tree " + tree.encode() + b"\n" + parent + b"author " + SIGNED
                 + b"\ncommitter " + SIGNED + b"\n\nSSDS witness append\n")
    return [*blobs.values(), tree, commit]


def tip(before: str | None, additions: list[dict[str, bytes]]) -> str:
    for files in additions:
        before = addition(before, files)[-1]
    return before


class PlainNames:
    def setUp(self) -> None:
        # The scanner of secrets now and then takes a random folder name for one, and then there are more boundaries.
        # Few different letters keep a name below its threshold wherever the temporary folders are.
        with mock.patch.object(tempfile, "_name_sequence", self.names()):
            super().setUp()

    @staticmethod
    def names() -> Iterator[str]:
        while True:
            yield "".join(random.choices("amp", k=16))


class OnGit(PlainNames):
    """The witnesses are bare repositories. What one has got is its ref's one new value, over the value from before."""

    PUT = 4  # blob, tree, commit, and the move of the ref

    def setUp(self) -> None:
        super().setUp()
        self.named_objects: dict[tuple[bytes, ...], set[str]] = {}

    def stored(self, done: list[Effect], site: str) -> int:
        return through(done, "git update-ref", site=site)

    def added(self, repo: Path, ledger: str, additions: list[dict[str, bytes]]) -> dict[Path, bytes]:
        ref = Path(SSDS + ledger)
        begun = self.begun / repo.name / ref
        return {repo / ref: f"{tip(begun.read_text().strip() if begun.exists() else None, additions)}\n".encode()}

    def stores(self) -> list[Path]:
        return sorted(p.parent for p in self.root.glob("*/HEAD") if p.parent.name != "product")

    def loose_objects(self, repo: Path) -> tuple[set[str], set[str]]:
        # The sweep's bare fixtures only write loose objects. A fixed set of tips names the same Git objects at
        # every check, but their presence and the unreferenced names are checked afresh.
        refs = tuple(sorted({p.read_bytes() for p in (repo / "refs").rglob("*") if p.is_file()}))
        if refs not in self.named_objects:
            named = raw(repo, "rev-list", "--objects", "--no-object-names", "--all").decode().splitlines()
            self.named_objects[refs] = set(named)
        named = self.named_objects[refs]
        present = {p.parent.name + p.name for p in (repo / "objects").glob("??/*") if p.is_file()}
        self.assertFalse(list((repo / "objects" / "pack").glob("*.pack")), repo)
        self.assertLessEqual(named, present, repo)
        return present - named, named

    def sweep(self, run, rows, finished, after, **kw) -> None:
        def inspect(done: list[Effect]) -> None:
            self.loose_at_cut(done)
            after(done)

        super().sweep(run, rows, finished, inspect, **kw)

    def loose_at_cut(self, done: list[Effect]) -> None:
        for repo in self.stores():
            writes = [e for e in done if e.place.partition(" ")[0] == repo.name and e.kind.startswith("git ")]
            pending = []
            for effect in reversed(writes):
                if effect.kind == "git update-ref":
                    break
                pending.append(effect)
            if pending:
                name, files = self.witness_delta(pending[0].site)
                ref = repo / (SSDS + name)
                before = ref.read_text().strip() if ref.is_file() else None
                expected = set(addition(before, files)[:len(pending)])
                loose, reachable = self.loose_objects(repo)
                self.assertEqual(loose, expected - reachable, f"loose objects at {repo.name}")

    def stood(self, done: list[Effect], changes: dict[Path, bytes], besides: str = r"\Z.") -> None:
        """Beside the files: every ref names what is there whole, and an addition that was cut has left no more than the
        objects it had made, which nothing names."""

        super().stood(done, changes, besides)
        self.dangling = []
        for repo in self.stores():
            made = 0
            for e in done:
                if e.place.split(" ")[0] == repo.name and e.kind.startswith("git "):
                    made = 0 if e.kind == "git update-ref" else made + 1
            loose, _ = self.loose_objects(repo)
            self.assertLessEqual(len(loose), made, repo)
            if loose:
                self.dangling.append(repo)


class Stored(OnGit, h4b1.Case):
    Ledger = Stores

    def of(self, cls: str) -> Ledger:
        self.led = super().of(cls)
        return self.led

    def witness_delta(self, site: str) -> tuple[str, dict[str, bytes]]:
        led = self.led
        last = entered(led.repository, led.ref)
        if site.endswith("publish_retirement"):
            return led.name, self.retirement_files(led, last)
        (name, data), *_ = self.kept_at(led.key, led.name, led.base + 1, last).items()
        return led.name, self.checkpoint_files(name, data, last)

    def at_witness(self, led: Ledger, w: str, additions: list[dict[str, bytes]]) -> dict[Path, bytes]:
        return self.added(led.at(w).root, led.name, additions)

    def repositories(self, led: Ledger) -> list[Path]:
        return [led.repository, *self.dangling]


# -- rows A5, A6 and A8 at a local Git witness -------------------------------------------------------------------------


class GitEntry(Stored, h4b1.Entry):
    def test_an_ordinary_entry(self) -> None:
        self.entry("TEAM")


class GitRetirement(Stored, h4b1.Retiring):
    def test_a_retirement(self) -> None:
        self.retired("TEAM")


class Changing(Stored, h4b1.Entry):
    """An entry with a notice, which each witness gets in one commit with the checkpoint."""

    PUT = 5
    stages = "ab"

    def change_to(self, led: Ledger) -> Callable:
        rec = led.redesignation(led.witnesses("TEAM", "b"))
        signature = sshsig(self.private, led.admission().lifecycle_message(rec))
        self.sent = self.approved(rec, signature)
        return lambda: led.admission().admit_lifecycle(rec, signature, None)

    def reading(self, moved: int, count: int, enough: int) -> tuple[str, int | None, int | None]:
        """Held by the old set, and by the new one not at all or in part, it is provisional (HR18)."""

        old = SHAPE["TEAM"][1]
        return ("QUALIFIED", 0, 1) if old <= count < enough else super().reading(moved, count, enough)


class GitChange(Changing):
    def test_a_change_of_set(self) -> None:
        """The old set first. Once it is admitted a start writes no more, and before that all that is missing (HR21)."""

        led = self.of("TEAM")
        send = self.change_to(led)
        ids, _ = self.needed(led)

        def again(moved: int) -> None:
            if not moved:
                self.assertEqual(send(), 1)

        self.sweep(send, {**self.rows("TEAM"), "A6": self.PUT * len(ids)}, lambda: self.standing(led, [], 1, ids, 1),
                   lambda done: self.after(led, done, again))


class LateMove(Changing, h4b1.Retiring):
    """The Git process that moves a witness's ref is killed once it has moved it, so nobody hears of it. What the ref names
    decides (H3R2). Where the store does not answer any more either, the write counts as failed, and is there all the
    same."""

    @contextlib.contextmanager
    def killed_late(self, stores: list[Path], gone: bool, writer: Callable = write_checkpoint) -> Iterator[None]:
        """At each of ``stores``, which with ``gone`` is not there from then on, until this ends."""

        real, killed, unknown = subprocess.Popen, [], []

        def start(argv, *args, **kw):
            repo = next((repo for repo in stores if "update-ref" in argv and str(repo) in argv), None)
            if repo is None:
                return real(argv, *args, **kw)
            killed.append(repo)
            away = f'mv "{repo}" "{repo}-gone"; ' if gone else ""
            return real(["sh", "-c", f'"$@"; {away}kill -9 $$', "sh", *argv], *args, **kw)

        def write(*args) -> None:
            with mock.patch.object(subprocess, "Popen", start):
                try:
                    writer(*args)
                except AppendFailed as why:
                    unknown.append(str(why))
                    raise

        try:
            with mock.patch.object(engine, writer.__name__, write):
                yield
        finally:
            for repo in killed if gone else ():
                repo.with_name(f"{repo.name}-gone").rename(repo)
        self.assertEqual(killed, stores, "each once, and it is not tried again")
        self.assertEqual(["it is not known whether" in why for why in unknown], [True] * len(stores) * gone)

    def late(self, send_of: Callable, stages: str) -> None:
        self.stages = stages
        for some, gone in (("all", False), ("last", True), ("all", True)):
            with self.subTest(some, gone=gone):
                led = self.of("TEAM")
                send = send_of(led)
                (ids, _), stores = self.needed(led), {spec.id: repo for spec, repo in led.folders.items()}
                self.begun = self.copy()
                lost = some == "all" and gone  # nobody is known to hold it
                held = self.ids(led, "a") if lost else ids  # the next set is not begun
                with self.killed_late([stores[w] for w in (held if some == "all" else ids[-1:])], gone):
                    if lost:
                        with self.assertRaisesRegex(AdmissionHalted, "is appended but not yet held by a witness quorum"):
                            send()
                    else:
                        send()
                last = self.standing(led, [], 1, held, int(not lost))
                self.assertEqual(self.verdict(led), ("QUALIFIED", 0, 1) if held != ids else ("QUALIFIED", 1, None))
                led.admission().held_head()
                self.assertEqual(self.standing(led, [], 1, ids, 1), last, "no second addition")

    def test_an_entry(self) -> None:
        self.late(self.request_to, "a")

    def test_a_change_with_its_notice(self) -> None:
        self.late(self.change_to, "ab")

    def test_a_retirement_statement_not_known_after_its_move(self) -> None:
        self.stages = "a"
        led = self.of("TEAM")
        send = self.retirement_to(led)
        ids = self.ids(led, "a")
        self.begun = self.copy()
        with self.killed_late([led.at(ids[-1]).root], True, write_retirement):
            self.assertEqual(send(), 1)
        last = self.standing(led, [], 1, ids, 1, ids)
        self.reads(led, 1, len(ids), len(ids))
        with self.assertRaisesRegex(AdmissionHalted, "RETIRED"):
            led.admission().held_head()
        self.assertEqual(self.standing(led, [], 1, ids, 1, ids), last)


class GitMarks(Stored, h4b1.Beside):
    def holding(self, led: Ledger, digest: str) -> list[Path]:
        return [repo for repo in led.folders.values() if f"-{digest[7:]}.json" in raw(
            repo, "log", "--format=", "--name-only", SSDS + led.name).decode()]

    def test_a_reader_beside_an_entry(self) -> None:
        self.reader()


# -- a genesis on a named set ------------------------------------------------------------------------------------------


class NamedGenesis(OnGit, h4b1.Admitting):
    """H3R11: every step before the pin is finished by the same command with the same signature."""

    N, Q_A = SHAPE["TEAM"][:2]
    ROWS = {**h4b1.Admitting.ROWS, "B5": OnGit.PUT * N}

    def held_by(self, name: str, checkpoint: bytes, holds: int) -> dict[Path, bytes]:
        return {path: data for repo in self.named[:holds] for path, data in self.added(
            repo, "demo", [{name: checkpoint}]).items()}

    def witness_delta(self, site: str) -> tuple[str, dict[str, bytes]]:
        last = entered(self.ledger, git(self.ledger, "rev-parse", ledger_ref("demo")))
        (name, data), *_ = self.kept_at(host_key(self.home, "demo"), "demo", 0, last).items()
        return "demo", {name: data}

    def finished(self) -> None:
        Admission(self.home, "demo", self.trees).held_head()

    def test_a_genesis(self) -> None:
        self.named = [bare(self.root / f"g{i}") for i in range(self.N)]
        n, q_a, r, f = SHAPE["TEAM"]
        model = {"class": "TEAM", "N": n, "q_a": q_a, "r": r, "f": f, "witnesses": [
            {"id": p.name, "kind": "GIT", "location": str(p)} for p in self.named]}
        signature = self.ready(witnesses=model, deployment_class="TEAM")

        def silent(done: list[Effect], ref: bool, holds: int, pin: bool, mark: bool) -> None:
            """The last store does not answer when the command is given again. Before the entry is there every one must; after
            it the two others are enough, and the last one keeps what it had."""

            last = self.named[-1]
            away = last.rename(last.with_name("away"))
            if ref and not pin and not mark:
                self.assertEqual(self.admit(signature).qualification, "QUALIFIED")
                holds, pin, mark = max(holds, self.N - 1), True, True
            else:
                with self.assertRaises(GenesisRefused):
                    self.admit(signature)
            away.rename(last)
            self.standing(done, signature, ref, holds, pin, mark)

        self.admitted(signature, self.ROWS, other=silent)


# -- a recovery that goes on from another copy ----------------------------------------------------------------------------


class Viewing(PlainNames, h4b1.Case, h2b.Halts):
    """The other copy is read through a private view (row A10), which a killed process leaves behind."""

    def setUp(self) -> None:
        super().setUp()
        self.views = self.root / "tmp-views"
        self.views.mkdir()
        patch = mock.patch.object(tempfile, "tempdir", str(self.views))
        patch.start()
        self.addCleanup(patch.stop)

    def viewed(self, done: list[Effect], stores: list[Path], named: Entered | None) -> dict[str, bytes]:
        """Row A10: the views that the cut has left, each with what it had by then: the place of one of the ``stores``, whose
        objects it borrows, and the source's ref, which names ``named``. All that is there."""

        mine = [e for e in done if e.site in ("ledger.restore:borrowing", "ledger.restore:source_view")]
        left = through(mine, "os.mkdir", "/ssds-source-*") - through(mine, "os.rmdir", "/ssds-source-*")
        self.assertEqual(len([*self.views.iterdir()]), left)
        there = {str(p.relative_to(self.views)): p.read_bytes() for p in self.views.rglob("*") if p.is_file()}
        borrowed = [data for name, data in there.items() if name.endswith("/objects/info/alternates")]
        self.assertEqual(len(borrowed), through(mine, "open", "/alternates") - through(mine, "os.remove", "alternates"))
        self.assertLessEqual({*borrowed}, {f"{store}/objects\n".encode() for store in stores})
        refs = [data for name, data in there.items() if "/refs/" in name]
        gone = through(mine, "os.remove", self.led.name)
        self.assertEqual(refs, [f"{named.commit}\n".encode()] * (through(mine, "git update-ref") - gone))
        return there

    def no_view(self) -> None:
        self.assertEqual([*self.views.iterdir()], [])

    def without_views(self) -> None:
        for path in self.views.iterdir():
            shutil.rmtree(path)

    def debris(self) -> list[Path]:
        return [*self.views.iterdir(), *self.root.rglob("*.tmp")]

    def read_with_and_without_debris(self, read: Callable, expected, *repositories: Path) -> None:
        self.assertEqual(read(), expected)
        debris = self.debris()
        if not debris and not repositories:
            return
        with self.on_a_copy():
            for path in debris:
                if path.is_dir():
                    shutil.rmtree(path)
                else:
                    path.unlink(missing_ok=True)
            for repository in repositories:
                git(repository, "prune", "--expire=now")
            self.assertEqual(read(), expected)

    @contextlib.contextmanager
    def source_away(self, source: Path) -> Iterator[None]:
        away = source.rename(source.with_name(source.name + "-away"))
        try:
            yield
        finally:
            away.rename(source)


def whole(repository: Path, commit: str) -> bool:
    """Whether everything that ``commit`` leads to is in ``repository``."""

    listed = subprocess.run(
        ["git", "-C", str(repository), "rev-list", "--objects", "--no-object-names", "--missing=print", commit],
        capture_output=True)
    return listed.returncode == 0 and not any(line.startswith(b"?") for line in listed.stdout.splitlines())


class Restore(Viewing):
    """Rows A2, A4 and A10 (HR13): a copy that is halted goes over to the one that has recovered."""

    def test_a_restore_of_a_halted_copy(self) -> None:
        newer = self.of("TEAM")
        kept = self.grown(newer)
        self.fault(newer, None, *self.all(newer))
        self.led = led = self.second(newer)
        led.second = newer
        self.step(newer, LOSS, kept)  # and one ordinary entry after it
        last, state = entered(newer.repository, newer.ref), led.home.root / "state" / led.name
        self.assertEqual(json.loads(last.data)["position"], 3)
        ref, halted = led.repository / ledger_ref(led.name), ("INTEGRITY_HALT", None, None)

        def restore() -> None:
            self.assertEqual(led.admission().restore(Source(newer.repository))["state"], "QUALIFIED")

        def stands(done: list[Effect], moved: int, mark: int, *, readers: bool = True) -> None:
            changes = {ref: f"{last.commit}\n".encode()} if moved else {}
            if mark:
                changes[state / "high-water.json"] = self.kept_at(led.key, led.name, 3, last)["high-water.json"]
            self.stood(done, changes)
            if readers:
                read = ("QUALIFIED", 3, None) if moved else halted
                self.read_with_and_without_debris(lambda: self.seen(led), [read, read, ("QUALIFIED", 3, None)],
                                                  led.repository)

        def after(done: list[Effect]) -> None:
            moved = self.moved(done)
            with self.source_away(newer.repository):
                self.assertEqual(whole(led.repository, last.commit), bool(through(done, "git fetch")))
            views = self.viewed(done, [newer.repository], last)
            stands(done, moved, through(done, "os.rename", "high-water.json"))
            if moved:
                led.admission().held_head()
            else:
                with self.assertRaisesRegex(AdmissionHalted, "INTEGRITY_HALT"):
                    led.admission().held_head()
                stands(done, 0, 0, readers=False)
                restore()
            stands(done, 1, 1)
            self.assertEqual(self.viewed(done, [newer.repository], last), views, "nobody reads or removes one")

        self.sweep(restore, {"A1": 6, "A2": 1, "A4": 1, "A10": 3 * 19, "B2": 3, "B4": 3 * 2, "B7": 1},
                   lambda: (stands([], 1, 1), self.no_view()), after)


class OnASide(Viewing):
    """Rows A2, A4 to A6, A9 and A10 (HR14, HR28): a record after another copy's last entry. With that copy's entries comes
    the chain of a head that only it has, which the record leaves behind."""

    def test_a_record(self) -> None:
        self.led = led = self.of("TEAM")
        y = self.grow(led)
        other, source = self.second(led), self.clone(led)
        other.append()
        z = other.append()
        import_commits(source, other.repository, [z.commit])
        other.hold(z, "a0")
        led.rewind()
        x = led.append()
        prepared = self.prepared(led, RESOLUTION, source)
        self.sent = self.approved(prepared.record, sshsig(self.private, prepared.message))
        led.first, led.base, led.left = entered(source, y.commit), 1, [x.commit]
        name = self.sent["lifecycle"]["id"]
        note_path = led.home.root / "state" / led.name / "judged" / f"{name[7:]}.json"
        note = {note_path: canonical_json(
            {"record": name, "after": y.digest, "heads": prepared.record["fields"]["abandoned"]})}
        ids, q_a = self.needed(led)

        def send() -> int:
            return self.admitted(led, prepared)

        def stands(done: list[Effect], moved: int, count: int, mark: int, noted: int) -> Entered:
            if moved:
                self.assertTrue(note_path.is_file(), "ref published before its judged note")
            last = self.standing(led, done, moved, ids[:count], mark, more=note if noted else {})
            # the witnesses hold y where the home has x; the record abandons nothing before a quorum holds it (§23.4)
            read = ("QUALIFIED", 2, None) if count >= q_a else ("ROLLBACK" if moved else "FORK", None, None)
            expected = [read, read, ("ROLLBACK", None, None)]
            self.read_with_and_without_debris(lambda: self.seen(led), expected, led.repository)
            return last

        def after(done: list[Effect]) -> None:
            moved, count = self.moved(done), self.stored(done, "_distribute")
            with self.source_away(source):
                self.assertEqual(whole(led.repository, z.commit), bool(through(done, "git fetch")))
            self.assertEqual(git(led.repository, "for-each-ref", "--contains", x.commit).count("\n"), 0)
            views = self.viewed(done, [source], led.first)
            last = stands(done, moved, count, through(done, "os.rename", "high-water.json"),
                          through(done, "os.rename", site="_note"))
            if moved:
                with self.source_away(source):
                    led.admission().held_head()
            else:
                self.assertEqual(send(), 2)
            now = stands(done, 1, count if count >= q_a else len(ids), 1, 1)
            self.assertTrue(now == last or not moved)
            self.assertTrue(whole(led.repository, z.commit))
            self.assertEqual(git(led.repository, "for-each-ref", "--contains", z.commit), "", "it is evidence, and no more")
            self.assertEqual(self.viewed(done, [source], led.first), views, "nobody reads or removes one")

        self.sweep(send, {"A1": 6, "A2": 1, "A3": 4, "A4": 1, "A6": self.PUT * len(ids), "A9": 3, "A10": 3 * 19, "B2": 3,
                          "B4": 3 * 2, "B7": 1}, lambda: (stands([], 1, len(ids), 1, 1), self.no_view()), after)


# -- a repository that is lost or damaged ----------------------------------------------------------------------------------


class Replaced(Viewing, h2c.Fixture):
    """HR31: the new repository is made beside the old one, and takes its place by its last rename. Until then a start or
    the next request goes on from the old state; from the first name that is missing on, a start finishes it."""

    def scene(self, damaged: bool, more: bool) -> None:
        """One held entry, which a copy has; with ``more`` another one after it, which nobody can read any more."""

        self.led = led = self.of("LOCAL_TRUST")
        led.first, led.base = entered(led.repository, self.grow(led).commit), 1
        led.read()
        self.source = self.clone(led)
        if more:
            self.grow(led)
            led.read()
        if damaged and more:
            self.broken(self.object(led, led.ref))
        elif damaged:
            self.gap(led)
        else:
            self.lost(led)
        self.old = h4a1.tree(led.repository)
        self.record, self.state = more, led.home.root / "state" / led.name

    def beside(self) -> dict[str, dict | bytes]:
        """Each folder with the ledger's name, by what follows it."""

        return {p.name.removeprefix(f"{self.led.name}.git"): p.read_bytes() if p.is_file() else h4a1.tree(p)
                for p in self.led.repository.parent.iterdir()}

    def debris(self) -> list[Path]:
        repo = self.led.repository
        return [*super().debris(), *repo.parent.glob(repo.name + ".new"), *repo.parent.glob(repo.name + ".ready")]

    def at(self, passed: list[str]) -> str:
        """Where the renames that were ``passed`` have put the new repository."""

        return "" if passed[-1:] == [""] else ".ready" if passed else ".new"

    def stands(self, done: list[Effect], names: dict[str, dict | bytes], new: str | None, count: int, mark: int,
               *, readers: bool = True) -> None:
        """The raw state: ``names`` are there with what they had, and beside them the new repository, whole, at ``new``.
        ``count`` witnesses hold the record that it ends in."""

        led, there, changes = self.led, self.beside(), {}
        if new is not None:
            made = there.pop(new)
            self.assertIsNotNone(made)
            path = led.repository.with_name(f"{led.name}.git{new}")
            last = entered(path, (path / ledger_ref(led.name)).read_text().strip())
            self.assertTrue(whole(path, last.commit))
            self.assertEqual([ref.name for ref in (path / "refs").rglob("*") if ref.is_file()], [led.name])
            if self.record:
                self.assertEqual(git(path, "rev-parse", f"{last.commit}^@"), led.first.commit, "no second parent")
                self.assertEqual({k: json.loads(last.data)[k] for k in self.sent}, self.sent)
                (name, checkpoint), high, _ = self.kept_at(led.key, led.name, 2, last).items()
                changes = {**(self.at_witness(led, "a0", [{name: checkpoint}]) if count else {}),
                           **({self.state / high[0]: high[1]} if mark else {})}
            else:
                self.assertEqual(last, led.first)
        self.assertEqual(there, names)
        self.stood(done, changes, r"/ledgers/")
        if not readers:
            return
        if new == "" and (count or not self.record):
            expected = ("QUALIFIED", led.base + self.record, None)
        elif new == "":
            expected = ("FORK", None, None)
        else:
            expected = ("UNQUALIFIED", None, None)

        # The second home still sees the old head at position 2 once the loss record adds another digest there.
        second = ("FORK" if self.record and count else "ROLLBACK", None, None)
        repositories = (led.repository,) if new == "" else ()
        self.read_with_and_without_debris(lambda: self.seen(led), [expected, expected, second], *repositories)

    def swept(self, run: Callable, damaged: bool, rows: dict[str, int], before: dict[str, dict | bytes]) -> None:
        """``before`` is what the folder of the ledgers holds at the start beside the old repository; a rest of an earlier
        request is no longer there once the new one is made."""

        led, old = self.led, {"": self.old} if damaged else {}
        rest = {name: held for name, held in before.items() if name != ".new"}
        lost = {f".lost-{len(rest) + 1}": self.old} if damaged else {}
        stores = [self.source, led.repository]
        regular_new = isinstance(before.get(".new"), bytes)

        def after(done: list[Effect]) -> None:
            passed = [e.place.rpartition(f"{led.name}.git")[2] for e in done if e.kind == "os.rename" and
                      e.site.endswith("replace_repository")]
            count, mark = self.stored(done, "_distribute"), through(done, "os.rename", "high-water.json")
            views = self.viewed(done, stores, led.first)
            gone = passed and (not damaged or len(passed) > 1)  # the old folder has no longer its name
            here = {**rest, **(lost if gone else old)}
            if passed:
                self.stands(done, here, self.at(passed), count, mark)
            else:
                remnant = {n: held for n, held in self.beside().items() if n == ".new"}
                if regular_new:
                    removed = through(done, "os.remove", ".git.new", site="_remove")
                    created = through(done, "os.mkdir", ".git.new", site="create_ledger_repository")
                    if not created:
                        self.assertEqual(remnant, {} if removed else {".new": before[".new"]})
                self.stands(done, {**here, **remnant}, None, 0, 0)
            if gone:
                led.admission().held_head()
            else:
                remnant = {n: held for n, held in self.beside().items() if n == ".new"}
                with self.assertRaises(AdmissionHalted):
                    led.admission().held_head()
                self.stands(done, {**here, **remnant}, None, 0, 0, readers=False)  # a refused start changes nothing
                self.assertEqual(run(), 2 if self.record else "QUALIFIED")
            self.stands(done, {**rest, **lost}, "", 1, 1)
            self.assertEqual(self.viewed(done, stores, led.first), views, "nobody reads or removes one")

        def around_unlink(effects: list[Effect]) -> tuple[int, int]:
            cut, = [i for i, e in enumerate(effects) if through([e], "os.remove", ".git.new", site="_remove")]
            return cut, cut + 1

        self.sweep(run, rows, lambda: (self.stands([], {**rest, **lost}, "", 1, 1), self.no_view()), after,
                   select=around_unlink if regular_new else None)

    #: what every one has: the locks, the view of the source with its ref, the import and the ref of the new repository
    ROWS = {"A1": 4, "A2": 1, "A4": 1, "A10": 19, "B4": 2 + 2 + 2, "B7": 1}
    #: with a damaged folder: a second view, which has no ref, and a third rename
    DAMAGED = {**ROWS, "A10": 19 + 15, "B4": 2 * 2 + 2 + 3}
    #: with a record: its entry with its report, its checkpoint and the mark
    RECORD = {"A1": 6, "A3": 6, "A6": 3, "B2": 3}

    def restoring(self) -> str:
        return self.led.admission().restore(Source(self.source))["state"]

    def recording(self) -> Callable:
        prepared = self.prepared(self.led, LOSS, self.source)
        self.sent = self.approved(prepared.record, sshsig(self.private, prepared.message))
        return lambda: self.admitted(self.led, prepared)


class Damaged(Replaced):
    def test_a_restore(self) -> None:
        """Beside a rest of an earlier request, which is removed (row B4)."""

        self.scene(True, False)
        rest = self.led.repository.with_name(f"{self.led.name}.git.new")
        (rest / "objects").mkdir(parents=True)
        (rest / "HEAD").write_text("torn")
        self.swept(self.restoring, True, {**self.DAMAGED, "B4": self.DAMAGED["B4"] + 4}, {".new": h4a1.tree(rest)})

    def test_a_restore_with_a_regular_new_file(self) -> None:
        self.scene(True, False)
        rest = self.led.repository.with_name(f"{self.led.name}.git.new")
        data = b"interrupted fixture"
        rest.write_bytes(data)
        self.swept(self.restoring, True, {**self.DAMAGED, "B4": self.DAMAGED["B4"] + 1}, {".new": data})

    def test_a_record(self) -> None:
        """Beside a folder that was replaced earlier, which nobody touches."""

        self.scene(True, True)
        earlier = shutil.copytree(self.led.repository, self.led.repository.with_name(f"{self.led.name}.git.lost-1"))
        self.swept(self.recording(), True, {**self.DAMAGED, **self.RECORD}, {".lost-1": h4a1.tree(earlier)})


class Lost(Replaced):
    def test_a_restore(self) -> None:
        self.scene(False, False)
        self.swept(self.restoring, False, self.ROWS, {})

    def test_a_record_rechecks_the_source_before_taking_the_writer_lock(self) -> None:
        class InheritedLocation(Ledger):
            def witnesses(self, cls: str, prefix: str) -> dict:
                # Synthetic text with distinct characters so the real entropy check fires.
                parent = self.case.root / "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
                with mock.patch.object(self.case, "root", parent):
                    return super().witnesses(cls, prefix)

        with mock.patch.object(self, "Ledger", InheritedLocation):
            self.scene(False, True)
        self.assertTrue(secret_detected(self.led.model["witnesses"][0]["location"]))
        rows = {**self.ROWS, **self.RECORD, "A10": self.ROWS["A10"] + 19, "B4": self.ROWS["B4"] + 2}
        run = self.recording()
        continued_from = Admission._continued_from

        def checked(admission: Admission, source: Source):
            self.assertIsNone(admission._writing, "the scanner rechecks before taking the writer lock")
            chain = continued_from(admission, source)
            self.assertEqual(chain.entries[-1].commit, self.led.first.commit)
            return chain

        with mock.patch.object(Admission, "_continued_from", checked):
            self.swept(run, False, rows, {})

    def test_the_final_parent_sync_follows_the_rename(self) -> None:
        self.scene(False, False)
        repo = self.led.repository
        calls = mock.Mock()
        calls.rename.side_effect = os.rename
        calls.sync.side_effect = restoring._sync
        with mock.patch.object(os, "rename", calls.rename), mock.patch.object(restoring, "_sync", calls.sync):
            self.assertEqual(self.restoring(), "QUALIFIED")
        self.assertEqual(calls.mock_calls, [
            mock.call.rename(repo.with_suffix(".git.new"), repo.with_suffix(".git.ready")),
            mock.call.sync(repo.parent),
            mock.call.rename(repo.with_suffix(".git.ready"), repo),
            mock.call.sync(repo.parent),
        ])


class Settled(Replaced):
    """Row B4: the start that finishes or undoes a replacement is cut itself, and the next one goes on."""

    def killed(self, run: Callable, passed: int) -> None:
        """A replacement that was killed after ``passed`` renames is what the sweep starts from; its views are gone."""

        self.begun = self.copy()
        done = self.told(self.started(run)).done
        renames = [i for i, e in enumerate(done) if e.site.endswith("replace_repository")]
        self.restore()
        self.assertEqual(self.told(self.started(run, renames[passed])).code, 86)
        self.without_views()

    def start(self) -> None:
        with contextlib.suppress(AdmissionHalted):
            self.led.admission().held_head()

    def test_undone(self) -> None:
        """The old folder has its name still: nothing had changed, and what was ready is removed."""

        self.scene(True, False)
        self.killed(self.restoring, 1)
        ready, old = self.beside()[".ready"], {"": self.old}
        self.assertTrue(ready)

        def after(done: list[Effect]) -> None:
            removing = through(done, "shutil.rmtree")
            left = {n: held for n, held in self.beside().items() if n == ".ready"}
            if not removing:
                self.assertEqual(left, {".ready": ready})
            self.assertLessEqual({*left.get(".ready", ())}, {*ready})
            self.stands(done, {**old, **left}, None, 0, 0)
            self.start()
            self.stands(done, old, None, 0, 0)
            self.assertEqual(self.restoring(), "QUALIFIED")
            self.stands(done, {".lost-1": self.old}, "", 0, 0)

        self.sweep(self.start, {"A1": 2, "B7": 1, "B4": 1 + len(ready) + 1}, lambda: self.stands([], old, None, 0, 0), after)

    def test_finished(self) -> None:
        """No folder has the name: all was judged, and the last rename, the checkpoint and the mark are made."""

        self.scene(True, True)
        self.killed(self.recording(), 2)
        lost = {".lost-1": self.old}

        def after(done: list[Effect]) -> None:
            placed = through(done, "os.rename", site="settle_replacement")
            self.stands(done, lost, "" if placed else ".ready", self.stored(done, "_distribute"),
                        through(done, "os.rename", "high-water.json"))
            self.start()
            self.stands(done, lost, "", 1, 1)

        self.sweep(self.start, {"A1": 6, "A6": 3, "B2": 3, "B4": 1, "B7": 2}, lambda: self.stands([], lost, "", 1, 1), after)


if __name__ == "__main__":
    unittest.main()
