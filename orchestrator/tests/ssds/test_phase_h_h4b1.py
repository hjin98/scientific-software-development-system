"""Phase H part H4b-1 (plan §3.8, readings H4R6 to H4R9; C-H1, C-H4): every durable boundary of an append and its
witnesses, of a genesis and of the operator's files, each killed in turn. After each cut the raw state is read before
anything repairs it, by plain file and Git reads; its expected value follows from the fixture and from the boundaries
that were passed. Then the readers are asked, and then the operation goes on as its row of the inventory says. A state
that a row does not allow is a fault of the program: the row is not adjusted."""

from __future__ import annotations

import hashlib
import importlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from collections import Counter
from collections.abc import Callable, Sequence
from datetime import datetime
from pathlib import Path
from typing import NamedTuple
from unittest import mock

from ssds import cli
from ssds.admission import engine, genesis
from ssds.admission.engine import AdmissionHalted
from ssds.admission.genesis import GenesisRefused, host_key
from ssds.admission.request import request_id, request_message
from ssds.cli import Composition, HomeAccess
from ssds.core.api.v1 import canonical_json
from ssds.dispatcher.issue import Issuer
from ssds.dispatcher.realize import RunnerKey
from ssds.interface.operations import Refused, qualified
from ssds.ledger import append, qualification
from ssds.ledger.append import HostKey
from ssds.ledger.qualification import checkpoint_message, currentness, lineage_witnesses, retirement_message
from ssds.ledger.read import human_key_id, ledger_ref, read_chain, with_id

from . import _cuts
from . import test_phase_h_h2e as h2e, test_phase_h_h3f as h3f, test_phase_h_h4a1 as h4a1, test_phase_h_h4a3 as h4a3
from ._cuts import DURABLE, SHARED, Effect, Sweeps, changed
from ._fixtures import commit, git, sshsig
from .fitness import durable_calls, durable_problems
from .test_phase_f_step10c import availability
from .test_phase_h_h1a import Child
from .test_phase_h_h1b import SHAPE, SUCCESSOR, Killed, Ledger
from .test_phase_h_h1c import LOSS

SRC = Path(__file__).resolve().parents[2] / "src"
SCRIPTS = [SRC.parent / "scripts" / name for name in ("shadow_genesis.py", "retire_shadow.py")]  # row B7's
CLOCK = "2026-12-26T00:00:00Z"
RETIRED = ("RETIRED", None, None)


def through(done: list[Effect], kind: str, place: str = "", site: str = "") -> int:
    """How many boundaries of ``kind`` were passed, at a place that ends so and in that function."""

    return sum(e.kind == kind and e.place.endswith(place) and e.site.endswith(site) for e in done)


def temporaries(done: list[Effect]) -> list[str]:
    """The temporary files that the boundaries that were passed must have left (rows A7 and B3), by their names."""

    there = Counter(Path(e.place).name for e in done if e.kind == "open" and e.place.endswith(".tmp"))
    there.subtract(Path(e.place.split(" > ")[0]).name for e in done if e.kind in ("os.remove", "os.rename"))
    return sorted((+there).elements())


def everything(root: Path) -> dict[str, tuple[int, bytes]]:
    """Every file there by its mode and its bytes, a repository's refs among them; not the product, Git's objects and its
    note of a fetch, and what the fixture's signing left."""

    files = [p for top in root.iterdir() if top.name != "product" and not top.name.startswith("tmp")
             for p in [top, *top.rglob("*")] if p.is_file()]
    return {str(p.relative_to(root)): (p.stat().st_mode & 0o777, p.read_bytes()) for p in files
            if "objects" not in p.parts and p.name != "FETCH_HEAD"}


def sha256(data: bytes) -> str:
    return "sha256:" + hashlib.sha256(data).hexdigest()


def cli_json(value: object) -> bytes:
    """As the program writes a workspace's file."""

    return json.dumps(value, indent=2, sort_keys=True).encode() + b"\n"


class Entered(NamedTuple):
    """An entry as Git has it, read without the product's reader."""

    commit: str
    data: bytes
    signature: bytes
    digest: str


def entered(repository: Path, commit: str) -> Entered:
    data, signature = (subprocess.run(["git", "-C", str(repository), "cat-file", "blob", f"{commit}:{name}"], check=True,
                                      capture_output=True).stdout for name in ("entry.json", "entry.sig"))
    return Entered(commit, data, signature, sha256(data + signature))


class Covers(Sweeps):
    """Each line of ``DURABLE`` that names a class as its sweep is reached by that class."""

    ran: frozenset[str] = frozenset()
    PUT = 3  # the boundaries of one file at a witness

    def setUp(self) -> None:
        super().setUp()
        type(self).ran = type(self).ran | {self._testMethodName}

    @classmethod
    def tearDownClass(cls) -> None:
        super().tearDownClass()
        names = {cls.__name__ if cls.__module__ == __name__ else f"{cls.__module__.rpartition('.')[2]}.{cls.__name__}"}
        missing = {line.site for line in DURABLE if names & {*line.where.split(", ")}} - set(cls.lines)
        if missing and cls.ran == set(unittest.defaultTestLoader.getTestCaseNames(cls)):
            raise AssertionError(f"{cls.__name__} does not reach {sorted(missing)}")

    def moved(self, done: list[Effect]) -> int:
        return through(done, "git update-ref", site="move_ref")

    def stored(self, done: list[Effect], site: str) -> int:
        """How many witnesses the function ``site`` has written whole."""

        return through(done, "os.link", site=site)

    def stood(self, done: list[Effect], changes: dict[Path, bytes], besides: str = r"\Z.") -> None:
        """The raw state (H4R7): each file that was there has its bytes and its mode, but for ``changes``, whose new ones
        are private; no other is there but the empty locks and exactly the temporary files that the cut left, private
        too, and a ref's file, with the mode that Git gives. ``besides`` names those that the sweep itself judges."""

        now, expected = everything(self.root), everything(self.begun)
        by_git = (self.product / ".git" / "HEAD").stat().st_mode & 0o777
        for path, data in changes.items():
            name = str(path.relative_to(self.root))
            expected[name] = (expected.get(name, (by_git if "refs" in path.parts else 0o600,))[0], data)
        left = {name: now.pop(name) for name in [*now] if name.endswith(".tmp") and not re.search(besides, name)}
        self.assertEqual(sorted(re.sub(r"[0-9a-f]{16,}", "*", Path(name).name) for name in left), temporaries(done))
        self.assertLessEqual({mode for mode, _ in left.values()}, {0o600})
        wrong = {name: (now.get(name), expected.get(name)) for name in now.keys() | expected.keys()
                 if now.get(name) != expected.get(name) and not re.search(besides, name)
                 and not (name.endswith(".lock") and now.get(name) == (0o600, b""))}
        if wrong:
            raise AssertionError(f"not as the row has it (what is there, what should be): {wrong}")

    def kept_at(self, key: HostKey, name: str, position: int, e: Entered) -> dict[str, bytes]:
        """The files that say ``e`` is held, by their names: its checkpoint, the mark, and the pin of a genesis."""

        body = {"ledger_id": name, "position": position, "entry_digest": e.digest, "entry_commit": e.commit,
                "host_key_id": key.key_id}
        return {f"{position:012d}-{e.digest[7:]}.json": canonical_json(
                    {**body, "signature": key.sign(checkpoint_message(body)).hex()}),
                "high-water.json": canonical_json({"position": position, "entry_digest": e.digest}),
                "genesis.json": canonical_json({"entry": e.data.decode(), "signature": e.signature.hex(),
                                                "digest": e.digest})}

    def beside(self, run: Callable, whole: list[Effect], first: int, read: Callable, holders: Callable, q_a: int,
               stands: Callable[[list[Effect], bool], tuple]) -> None:
        """H4R9 (C-H1). ``run`` stands still before each boundary from number ``first`` on, and a reader in another
        process runs. ``stands`` asserts the raw state there, before the reader and after it, and gives the verdict that
        is right and the head's digest. The reader waits exactly where the writer holds the mark's lock, which it then
        lets go. ``q_a`` witnesses hold what it reports, by their own files, all the time that it reads: ``holders`` gives
        those that hold a digest."""

        def reading(say, wait) -> None:
            real, waits = time.sleep, []

            def sleep(seconds: float) -> None:
                if sys._getframe(1).f_globals["__name__"] == qualification.__name__:  # not one that waits for its Git
                    if not waits:
                        say("waiting")
                    waits.append(seconds)
                real(seconds)

            with mock.patch.object(qualification.time, "sleep", sleep):
                held = read()
            say(json.dumps([held.state, held.head, held.provisional, held.head_digest]))

        waited, locked = [], [i for i, e in enumerate(whole) if e.through == ("ledger.qualification:publish_private",)
                              and e.site.endswith(("HighWaterStore.advance", "Home.settle"))]
        for cut, step in enumerate([*whole, _cuts.END]):
            if cut < first:
                continue
            with self.subTest(cut=cut, before=step):
                self.restore()
                writer = self.started(run, cut, "pause")
                self.assertEqual(self.paused(writer), (step, whole[:cut]))
                stands(whole[:cut], False)
                reader = Child(self, reading)
                said = reader.hear()
                if said == "waiting":
                    waited.append(cut)
                verdict, digest = stands(whole[:cut], said != "waiting")
                holding = holders(digest) if digest else []
                writer.go()
                if said == "waiting":
                    said = reader.hear()
                self.assertEqual(json.loads(said), [*verdict, digest])
                self.assertGreaterEqual(len(holding), q_a if digest else 0)
                self.assertEqual((reader.wait(), self.told(writer).code), (0, 0))
                stands(whole, True)
        self.assertEqual(waited, locked)


class Case(Covers, h4a3.Fixture):
    #: what the sweep's entry must say, beside its place
    sent: dict = {}
    #: the sets that must hold it, in order, each by its letter; with more than one the entry has a notice (HR17, HR20)
    stages = "a"

    def of(self, cls: str) -> Ledger:
        """A ledger at its genesis, whose reader has kept the pin and the mark, beside a second home of it."""

        led = self.ledger(cls)
        led.read()
        led.second = self.second(led)
        led.first, led.base, led.left = entered(led.repository, led.ref), 0, []
        return led

    def needed(self, led: Ledger) -> tuple[list[str], int]:
        """The witnesses in the order in which they get the entry, and how many of them admit it."""

        n, q_a, *_ = SHAPE[led.cls]
        return [w for prefix in self.stages for w in self.ids(led, prefix)], (len(self.stages) - 1) * n + q_a

    def at_witness(self, led: Ledger, w: str, additions: list[dict[str, bytes]]) -> dict[Path, bytes]:
        """The files that ``w`` has got once each of ``additions`` was written there, one after the other."""

        folder = led.at(w).directory(led.name)
        return {folder / name: data for files in additions for name, data in files.items()}

    def repositories(self, led: Ledger) -> list[Path]:
        return [led.repository]

    def approved(self, rec: dict, signature: str) -> dict:
        """The lifecycle entry that ``rec``'s signed approval makes."""

        approval = {"actor": self.human(), "signature": signature}
        return {"entry_kind": "LIFECYCLE", "obs": None, "records": [],
                "lifecycle": with_id({**rec, "provenance": {"approval": approval}})}

    def checkpoint_files(self, name: str, data: bytes, last: Entered) -> dict[str, bytes]:
        files = {}
        if len(self.stages) > 1:
            files[name.replace(".json", ".notice")] = canonical_json(
                {"entry": last.data.decode(), "signature": last.signature.hex()})
        return {**files, name: data}

    def retirement_files(self, led: Ledger, last: Entered) -> dict[str, bytes]:
        body = {"ledger_id": led.name, "kind": "RETIREMENT", "last_position": 1, "last_entry_digest": last.digest,
                "successor_ledger_id": SUCCESSOR["ledger_id"], "successor_genesis_digest": SUCCESSOR["genesis_digest"]}
        return {"RETIREMENT": canonical_json({**body, "signatures": [
            {"key_id": led.key.key_id, "signature": led.key.sign(retirement_message(body)).hex()}]})}

    def standing(self, led: Ledger, done: list[Effect], position: int, holding: Sequence[str], mark: int,
                 statements: Sequence[str] = (), more: dict[Path, bytes] | None = None) -> Entered:
        """The raw state: where ``position`` is 1 the ref names an entry over ``led.first``, which has the place
        ``led.base``, that says what was ``sent``; beside it ``led.left`` are its parents.
        ``holding`` has its checkpoint, the mark is at ``mark`` and ``statements`` has the statement; nothing else is
        changed but by ``more``. The last entry."""

        first, state, changes = led.first, led.home.root / "state" / led.name, dict(more or {})
        ref = led.repository / ledger_ref(led.name)
        last, put = first, {}
        if position:
            last = entered(led.repository, ref.read_text().strip())
            self.assertEqual(git(led.repository, "rev-parse", f"{last.commit}^@").split(), [first.commit, *led.left])
            body = {"ledger_id": led.name, "position": led.base + 1, "prev": first.digest,
                    "host_key_id": led.key.key_id, **self.sent}
            self.assertEqual({k: json.loads(last.data)[k] for k in body}, body)
            changes[ref] = last.commit.encode() + b"\n"
        files = self.kept_at(led.key, led.name, led.base + position, last)
        (name, checkpoint), *_ = files.items()
        for w in holding:
            put[w] = [self.checkpoint_files(name, checkpoint, last)]
        if mark:
            self.assertGreaterEqual(len(holding), self.needed(led)[1], "a mark that no admission quorum holds")
            changes[state / "high-water.json"] = files["high-water.json"]
        for w in statements:
            put.setdefault(w, []).append(self.retirement_files(led, last))
        for w, additions in put.items():
            changes.update(self.at_witness(led, w, additions))
        self.stood(done, changes)
        return last

    def home_and_clone(self, led: Ledger) -> list[tuple]:
        """Give the home and the mark-free clone the same fixture snapshot."""

        chain = led.chain()
        evidence = led.access().witness_reports(lineage_witnesses(chain))
        home = currentness(chain, *evidence, led.home.high_water(led.name).get(), pin=led.home.pinned(led.name))
        clone = currentness(chain, *evidence)
        return [(read.state, read.head, read.provisional) for read in (home, clone)]

    def seen(self, led: Ledger) -> list[tuple]:
        """What the home reads, what a clone reads, which has neither the mark nor the pin, and what the older copy
        reads. Nothing is kept."""

        return [*self.home_and_clone(led), self.verdict(led.second)]

    def reads(self, led: Ledger, moved: int, count: int, said: int = 0) -> None:
        """H4R8: each reader's whole verdict, and the same on a copy without a cut's temporary files and loose objects."""

        read = RETIRED if said else self.reading(moved, count, self.needed(led)[1])
        expected = [read, read, RETIRED if said else ("ROLLBACK", None, None) if count else ("QUALIFIED", 0, None)]
        self.assertEqual(self.seen(led), expected)
        with self.on_a_copy():
            for path in self.root.rglob("*.tmp"):
                path.unlink()
            for repository in self.repositories(led):
                git(repository, "prune", "--expire=now")
            self.assertEqual(self.seen(led), expected)

    def reading(self, moved: int, count: int, q_a: int) -> tuple[str, int | None, int | None]:
        """What a reader finds once the ref has ``moved`` and ``count`` witnesses hold the entry."""

        return ("QUALIFIED", 0, None) if not moved else ("QUALIFIED", 1, None) if count >= q_a else \
            ("UNQUALIFIED", None, None) if count else ("QUALIFIED", 0, 1)


class Entry(Case):
    """Rows A1 to A7, B2 and B3 for one entry of an ordinary kind."""

    def rows(self, cls: str) -> dict[str, int]:
        n = SHAPE[cls][0]
        return {"B7": 1, "A1": 6, "A3": 4, "A4": 1, "A6": self.PUT * n, "B2": 3}

    def after(self, led: Ledger, done: list[Effect], again: Callable) -> None:
        """Rows A4 and A6: before the ref moves nothing has happened, and the request is sent again. After it one start
        completes the entry, with no other one and no boundary, and the request gives its recorded decision. What the cut
        left lies there all the time."""

        ids, q_a = self.needed(led)
        moved, count = self.moved(done), self.stored(done, "_distribute")
        last = self.standing(led, done, moved, ids[:count], through(done, "os.rename", "high-water.json"))
        self.reads(led, moved, count)

        led.admission().held_head()
        holders = [] if not moved else ids if count < q_a else ids[:count]
        self.assertEqual(self.standing(led, done, moved, holders, moved), last)
        self.reads(led, moved, len(holders))
        again(moved)
        self.assertIn(self.standing(led, done, 1, holders or ids, 1).commit, (last.commit,) if moved else (led.ref,))
        if not moved:
            self.reads(led, 1, len(ids))

    def request_to(self, led: Ledger) -> Callable:
        what = self.request("one")
        self.sent = {"entry_kind": "ADMISSION", "obs": self.baseline, "lifecycle": None, "records": what["records"]}
        return lambda: led.admission().admit(what, self.baseline)

    def entry(self, cls: str, change=None) -> None:
        led = self.of(cls)
        send = self.request_to(led)

        def again(moved: int) -> None:
            decision = send()
            self.assertEqual((decision.decision, decision.position, decision.appended), ("ACCEPT", 1, not moved))

        self.sweep(send, self.rows(cls), lambda: self.standing(led, [], 1, self.ids(led, "a"), 1),
                   lambda done: self.after(led, done, again), change=change)


class EntryAlone(Entry):
    def test_local_trust(self) -> None:
        self.entry("LOCAL_TRUST")


class EntryTeam(Entry):
    def test_team(self) -> None:
        self.entry("TEAM")


class EntryHardened(Entry):
    def test_hardened(self) -> None:
        self.entry("HARDENED")


class EntryImport(Entry):
    """Row A2 beside them: an absorption, whose commit is imported first."""

    def test_an_entry_with_imported_objects(self) -> None:
        led = self.of("LOCAL_TRUST")
        (self.product / "guide.md").write_text("# Guide\n\nnewer\n")
        newer = commit(self.product, "newer")
        led.left = [newer]
        self.sent = {"entry_kind": "ABSORPTION", "obs": newer, "lifecycle": None, "records": []}

        def send() -> None:
            admission = led.admission(product=self.product)
            admission.absorb(admission.held_head().entries, newer)

        def there() -> bool:
            return subprocess.run(["git", "-C", str(led.repository), "rev-list", "--objects", newer],
                                  capture_output=True).returncode == 0

        def again(moved: int) -> None:
            if not moved:
                send()
            self.assertTrue(there(), "the entry keeps what it imported")

        def after(done: list[Effect]) -> None:
            self.assertEqual(there(), bool(through(done, "git fetch")))
            self.after(led, done, again)

        self.sweep(send, {**self.rows("LOCAL_TRUST"), "A2": 1}, lambda: self.standing(led, [], 1, ["a0"], 1), after)


class Retiring(Case):
    """Row A8 after rows A4 to A6: one statement is enough for a reader, and a start writes the rest."""

    def retirement_to(self, led: Ledger) -> Callable:
        rec = led.retirement()
        signature = sshsig(self.private, led.admission().lifecycle_message(rec))
        self.sent = self.approved(rec, signature)
        return lambda: led.admission().admit_lifecycle(rec, signature, None)

    def retired(self, cls: str) -> None:
        led = self.of(cls)
        ids, (n, q_a, *_) = self.ids(led, "a"), SHAPE[cls]
        send = self.retirement_to(led)

        def after(done: list[Effect]) -> None:
            moved, count = self.moved(done), self.stored(done, "_distribute")
            said = self.stored(done, "publish_retirement")
            last = self.standing(led, done, moved, ids[:count], through(done, "os.rename", "high-water.json"), ids[:said])
            self.reads(led, moved, count, said)
            if not moved:
                led.admission().held_head()
                self.standing(led, done, 0, [], 0)
                self.assertEqual(send(), 1)
            else:
                with self.assertRaisesRegex(AdmissionHalted, r"the ledger is RETIRED \(retired at 1"):
                    led.admission().held_head()
            holders, stating = ids[:count] if count >= q_a else ids, ids[:said] if said >= q_a else ids
            now = self.standing(led, done, 1, holders, 1, stating)
            self.assertTrue(now == last or not moved)
            self.reads(led, 1, len(holders), len(stating))
            with self.assertRaises(AdmissionHalted):
                led.ordinary()
            self.assertEqual(self.standing(led, done, 1, holders, 1, stating), now)

        self.sweep(send, {"B7": 1, "A1": 6, "A3": 4, "A4": 1, "A6": self.PUT * n, "B2": 3, "A8": self.PUT * n},
                   lambda: self.standing(led, [], 1, ids, 1, ids), after)


class Retirement(Retiring):
    def test_local_trust(self) -> None:
        self.retired("LOCAL_TRUST")

    def test_team(self) -> None:
        self.retired("TEAM")


class Genesis(Covers, h4a1.Genesis):
    FILES = ("proposal.json", "objects.json", "approval-message.txt", "source.json", "report.json")

    def workspace(self) -> dict[Path, bytes]:
        return {self.folder / n: (self.folder / n).read_bytes() for n in self.FILES if (self.folder / n).exists()}

    def sound(self, **spec) -> dict[Path, bytes]:
        """The five files are of one preparation from ``spec`` with the key that is there: each is whole, and says what the
        fixture and the proposal give."""

        files = self.workspace()
        proposal, objects, message, source, report = files.values()
        said, digest = json.loads(proposal), sha256(proposal)
        baseline = spec.get("baseline_commit", self.baseline)
        policy, key = git(self.product, "show", f"{baseline}:.ssds/policy.toml") + "\n", host_key(self.home, "demo")
        self.assertEqual((said["recorded_at"], said["ruleset"]["policy"], said["fields"]["baseline_commit"]), (
            spec.get("recorded_at", "2026-10-19T00:00:00Z"), sha256(policy.encode()), baseline))
        self.assertEqual(said["fields"]["trust_roots"]["admission_keys"], [{"id": key.key_id, "public_key": key.public_hex}])
        self.assertEqual(said["fields"]["witnesses"]["witnesses"], [
            {"id": "local-file", "kind": "FILE", "location": str(self.witness)}])
        self.assertEqual((proposal, objects), (canonical_json(said), canonical_json(
            {"policy": policy, "analyzers": ["ssds.analyzer.python/1", "ssds.analyzer.pem/1"]})))
        self.assertEqual(message.decode(), f"ssds genesis {digest}\n")
        self.assertEqual(source, canonical_json({
            "product_repository": str(spec.get("product_repository", self.product)), "baseline_commit": baseline,
            "proposal": digest, "home": str(self.home.root.resolve())}))
        shown = {"ledger_id": "demo", "valid": True, "genesis_digest": digest, "problems": [], "baseline_commit": baseline,
                 "approval_message": message.decode(), "before_signing": h3f.SIGNER.format(self.witness, "demo")}
        self.assertEqual({k: json.loads(report)[k] for k in shown}, shown)
        return files


class GenesisPreparation(Genesis):
    """Rows B6 and B7. The command is given again. Where there is a key and no folder of the witness, it is refused for
    good, nothing changes, and the project takes another ledger id (H3R8)."""

    def fresh_one(self, how: str) -> int:
        refused = 0

        def after(done: list[Effect]) -> None:
            nonlocal refused
            key, folder = through(done, "os.link", "demo.ed25519"), through(done, "os.mkdir", site="_make_folder") == 2
            there = {self.folder / n for n in self.FILES if through(done, "os.rename", f"/{n}")}
            files, kept = self.workspace(), {self.path: self.path.read_bytes()} if key else {}
            self.assertEqual((files.keys(), [len(data) for data in kept.values()]), (there, [32] * key))
            self.stood(done, {**files, **kept})
            self.assertEqual((self.folder_.is_dir(), self.ledger.exists()), (folder, False))
            for made in (self.home.root, self.witness, self.folder_):
                self.assertIn(made.stat().st_mode & 0o777 if made.exists() else 0o700, (0o700,), made)
            if key and not folder:
                refused += 1
                before = everything(self.root)
                self.again(self.gone())
                self.assertEqual(everything(self.root), before)
                self.another_id()
                return
            signature = self.ready()
            now = self.sound()
            self.assertEqual({path: now[path] for path in files}, files, "with one key, the same preparation")
            self.stood(done, {**now, self.path: kept.get(self.path) or self.path.read_bytes()})
            self.assertEqual(self.admit(signature).qualification, "QUALIFIED")

        self.sweep(self.prepared, {"A1": 4, "B6": 6, "B7": 20}, self.sound, after, how)
        return refused

    def test_a_first_preparation(self) -> None:
        self.assertEqual(self.fresh_one("kill"), 3)

    def test_the_storage_is_full(self) -> None:
        """A write that is refused is no write (H9): the same outcomes hold."""

        self.fresh_one("refuse")

    def test_over_an_older_one(self) -> None:
        """Old files and new ones together are refused, and preparing again repairs them: where the new one has another
        baseline, and where it has the same one from another repository."""

        other = self.root / "tmp-other"
        shutil.copytree(self.product, other)
        policy = self.product / ".ssds" / "policy.toml"
        policy.write_text(policy.read_text() + "# another\n")
        later = {"recorded_at": "2026-10-20T00:00:00Z"}
        for newer in ({"baseline_commit": commit(self.product, "another policy"), **later},
                      {"product_repository": other, **later}):
            with self.subTest(newer=[*newer]):
                old = self.ready()
                files, new = self.sound(), {}

                def after(done: list[Effect], old=old, files=files, new=new, newer=newer) -> None:
                    count = through(done, "os.rename", site="prepare_genesis")
                    self.stood(done, dict([*new.items()][:count]))
                    shown = sshsig(self.private, (self.folder / "approval-message.txt").read_bytes())
                    if 0 < count < 4:  # the four files the command reads are not of one preparation
                        before = everything(self.root)
                        for signature in (old, shown):
                            with self.assertRaises(GenesisRefused):
                                self.admit(signature)
                            self.assertEqual(everything(self.root), before)
                        shown = self.ready(**newer)
                        self.stood(done, self.sound(**newer))
                    self.assertEqual(self.admit(shown).qualification, "QUALIFIED")

                self.sweep(lambda newer=newer: self.prepared(**newer), {"A1": 2, "B7": 16},
                           lambda new=new, newer=newer: new.update(self.sound(**newer)), after)
                self.restore()

    def test_one_of_an_earlier_ssds(self) -> None:
        """Its source names no proposal: it is taken with a proposal of its own baseline, and with no other."""

        signature, source = self.ready(), self.folder / "source.json"
        said = {"product_repository": str(self.product), "baseline_commit": "0" * 40}
        source.write_bytes(canonical_json(said))
        before = everything(self.root)
        with self.assertRaisesRegex(GenesisRefused, "of two preparations"):
            self.admit(signature)
        self.assertEqual(everything(self.root), before)
        source.write_bytes(canonical_json({**said, "baseline_commit": self.baseline}))
        self.assertEqual(self.admit(signature).qualification, "QUALIFIED")


class Admitting(Genesis):
    """Rows B1, B2, B4 and B5 (H4R2): the same command with the same signature finishes it."""

    N = Q_A = 1  # the witnesses, and how many of them admit it
    ROWS = {"A1": 6, "A2": 1, "A3": 7, "A4": 1, "B1": 3, "B2": 3, "B4": 4, "B5": 3, "B7": 1}

    def held_by(self, name: str, checkpoint: bytes, holds: int) -> dict[Path, bytes]:
        """What the first ``holds`` witnesses have got with the checkpoint."""

        return {self.folder_ / name: checkpoint} if holds else {}

    def standing(self, done: list[Effect], signature: str, ref: bool, holds: int, pin: bool, mark: bool) -> Entered | None:
        """The raw state: the one entry, which is the proposal and the approval of it, its checkpoint at ``holds``
        witnesses, the pin and the mark, each where it says so."""

        changes: dict[Path, bytes] = {}
        path, state, e = self.ledger / ledger_ref("demo"), self.home.root / "state" / "demo", None
        if (state / "high-water.json").exists():
            self.assertTrue((state / "genesis.json").is_file(), "a genesis mark precedes its pin")
            self.assertGreaterEqual(holds, self.Q_A, "a genesis mark precedes its witness quorum")
        self.assertEqual(path.exists(), ref)
        if ref:
            e, key = entered(self.ledger, path.read_text().strip()), host_key(self.home, "demo")
            record = json.loads((self.folder / "proposal.json").read_bytes())
            record["fields"]["approval"] = {"key_id": human_key_id(self.public), "signature": signature}
            body = {"ledger_id": "demo", "position": 0, "prev": None, "host_key_id": key.key_id, "entry_kind": "LIFECYCLE",
                    "obs": None, "lifecycle": with_id(record), "records": []}
            self.assertEqual({k: json.loads(e.data)[k] for k in body}, body)
            (name, checkpoint), *files = self.kept_at(key, "demo", 0, e).items()
            changes = {path: e.commit.encode() + b"\n", **self.held_by(name, checkpoint, holds)}
            changes.update({state / name: data for (name, data), there in zip(files, (mark, pin), strict=True) if there})
        self.stood(done, changes, r"/ledgers/(?!demo\.git/(refs/|packed-refs))")  # the ledger has no other ref
        return e

    def admitted(self, signature: str, rows: dict[str, int], entry: bool = False, held: int = 0,
                 other: Callable = lambda *state: None) -> None:
        """``entry`` is there from the start, and its checkpoint at ``held`` witnesses. ``other`` tries another way on
        from each cut, on a copy."""

        def after(done: list[Effect]) -> None:
            ref = entry or bool(through(done, "git update-ref"))
            holds = held + self.stored(done, "_append_genesis")
            pin, mark = (bool(through(done, "os.rename", name)) for name in ("/genesis.json", "high-water.json"))
            e = self.standing(done, signature, ref, holds, pin, mark)
            aside = {p.name: h4a1.tree(p) for p in self.ledger.parent.glob("*.unfinished-*")}
            self.assertEqual(len(aside), through(done, "os.rename", ".unfinished-*"))
            if ref:  # with and without the mark and the pin
                chain = read_chain(self.ledger, "demo")
                asked = HomeAccess(self.home, "demo").witness_reports(lineage_witnesses(chain))
                kept = {"high_water": self.home.high_water("demo").get(), "pin": self.home.pinned("demo")}
                for known in ({}, kept):
                    read = currentness(chain, *asked, **known)
                    self.assertEqual((read.state, read.head, read.provisional),
                                     ("QUALIFIED", 0, None) if holds >= self.Q_A else ("UNQUALIFIED", None, None))
            with self.on_a_copy():
                other(done, ref, holds, pin, mark)
            before, here = everything(self.root), h4a1.tree(self.ledger)
            if pin or mark:
                with self.assertRaises(GenesisRefused) as why:
                    self.admit(signature)
                self.assertTrue(why.exception.problems[0].endswith(h4a1.ASK))
                self.assertEqual(everything(self.root), before)
            elif ref:
                self.finishes(signature)
            else:
                self.assertEqual(self.admit(signature).qualification, "QUALIFIED")
                now = {p.name: h4a1.tree(p) for p in self.ledger.parent.glob("*.unfinished-*")}
                self.assertEqual({n: now[n] for n in aside}, aside, "what was moved aside is kept whole")
                self.assertEqual([now[n] for n in now if n not in aside], [] if here is None else [here])
            self.finished()  # by a start, where the command is refused
            self.assertIn(self.standing(done, signature, True, self.N, True, True), (e,) if ref else (
                entered(self.ledger, git(self.ledger, "rev-parse", ledger_ref("demo"))),))

        self.sweep(lambda: self.admit(signature), rows,
                   lambda: self.standing([], signature, True, self.N, True, True), after)


class GenesisAdmission(Admitting):
    def test_a_fresh_admission(self) -> None:
        self.admitted(self.ready(), self.ROWS)

    def test_a_reader_beside_the_pin_and_the_mark(self) -> None:
        """Rows B1 and B2: no reader has either yet."""

        signature = self.ready()

        def stands(done: list[Effect], read: bool) -> tuple:
            pin, mark = (read or bool(through(done, "os.rename", name)) for name in ("/genesis.json", "high-water.json"))
            return ("QUALIFIED", 0, None), self.standing(done, signature, True, 1, pin, mark).digest

        whole = self.whole(lambda: self.admit(signature), self.ROWS, lambda: stands([], True))
        self.beside(lambda: self.admit(signature), whole, next(i for i, e in enumerate(whole) if e.site.endswith("settle")),
                    lambda: qualified(HomeAccess(self.home, "demo"))[-1],
                    lambda digest: [*self.folder_.glob(f"*-{digest[7:]}.json")], 1, stands)


class GenesisRepeats(Admitting):
    """The command given again where an earlier one was cut."""

    def test_an_unfinished_folder_is_there(self) -> None:
        signature = self.ready()
        self.before_ref(signature)
        self.admitted(signature, {**self.ROWS, "B4": 3})

    def test_the_entry_is_there_and_no_checkpoint(self) -> None:
        signature = self.ready()
        self.cut(signature)
        self.admitted(signature, {"A1": 6, "B1": 3, "B2": 3, "B5": 3, "B7": 1}, entry=True)

    def test_the_checkpoint_is_there_and_no_pin(self) -> None:
        signature = self.ready()
        with mock.patch.object(genesis, "_settle_genesis", side_effect=Killed), self.assertRaises(Killed):
            self.admit(signature)
        self.admitted(signature, {"A1": 6, "B1": 3, "B2": 3, "B7": 1}, entry=True, held=1)


class Operator(Case):
    """The operator's files beside a ledger at its genesis, through the program's own composition root and at one time."""

    def setUp(self) -> None:
        super().setUp()
        now = mock.Mock(now=lambda zone: datetime.fromisoformat(CLOCK).astimezone(zone))
        for patch in (mock.patch.object(cli, "ssds_home", lambda: self.led.home.root), mock.patch.object(
                time, "strftime", lambda *_: CLOCK), mock.patch.object(engine, "datetime", now)):
            patch.start()
            self.addCleanup(patch.stop)
        self.composed(self.of("LOCAL_TRUST"))

    def composed(self, led: Ledger) -> None:
        self.led = led  # first: its home is the one that is composed, and never the user's
        self.composition = Composition(led.name, self.product)
        self.assertEqual(self.composition.access.home.root, led.home.root)
        self.state = led.home.root / "state" / led.name

    def signed_in(self, directory: Path, message: bytes) -> dict[Path, bytes]:
        path = directory / "request-message.txt.sig"
        path.write_text(sshsig(self.private, message))
        path.chmod(0o600)
        return {path: path.read_bytes()}


class Keys(Operator):
    """Row B6: a whole key is made, and never two are in use."""

    def test_the_issue_key_and_a_runner_key(self) -> None:
        home, name = self.led.home, self.led.name
        keys = {"_load_or_create": (home.root / "keys" / "dispatcher" / f"{name}.ed25519", lambda: Issuer(home, name)),
                "RunnerKey": (home.root / "keys" / "runner" / name / "one.ed25519", lambda: RunnerKey(home, name, "one"))}

        def whole() -> dict[Path, bytes]:
            made = {path: path.read_bytes() for path, _ in keys.values() if path.exists()}
            self.assertLessEqual({len(data) for data in made.values()}, {32})
            return made

        def after(done: list[Effect]) -> None:
            before = whole()
            self.assertEqual([*before], [path for site, (path, _) in keys.items() if through(done, "os.link", site=site)])
            self.stood(done, before)
            used = [make().key_id for _ in range(2) for _, make in keys.values()]
            now = whole()
            self.assertEqual((used[:2], len(now), {path: now[path] for path in before}), (used[2:], 2, before))
            self.stood(done, now)

        self.sweep(lambda: [make() for _, make in keys.values()], {"B6": 13},
                   lambda: self.assertEqual(len(whole()), 2), after)


class Prepared(Operator):
    """Row B8: an incomplete workspace is admitted as nothing else, and preparing again completes it."""

    def request(self, how: str) -> None:
        human = {"actor": self.human(), "actor_class": "HUMAN", "binding": None}
        record = with_id({**human, **availability()})
        what = {"binding": None, "claims": [], "base_position": 0, "base_commit": self.baseline, "candidates": [],
                "adopted_deltas": [], "records": [record], "objects": {}}
        name, message = request_id(what), request_message(what)
        directory = self.state / "requests" / name[7:]
        files = {directory / n: data for n, data in (
            ("request.json", cli_json(what)),
            ("summary.txt", cli._summary(self.led.name, name, what, self.human()).encode()),
            ("request-message.txt", message))}
        self.sent = {"entry_kind": "ADMISSION", "obs": self.baseline, "lifecycle": None, "records": [record]}
        observed = {self.state / "observed-ref.jsonl": f'{{"at": "{CLOCK}", "previous": null, "ref": "main"}}\n'.encode()}

        def prepare() -> None:
            self.composition.prepare("submit", [availability()], [], self.human())

        def admitted(done: list[Effect], there: dict[Path, bytes]) -> None:
            """What is there is admitted as this request with its human's signature, or not at all."""

            there = {**there, **self.signed_in(directory, message)}
            if directory / "request.json" in there:
                self.assertEqual(self.composition.admit_prepared(directory, "main")["decision"], "ACCEPT")
                self.standing(self.led, done, 1, ["a0"], 1, more={**there, **observed})
            else:
                with self.assertRaisesRegex(Refused, "request.json"):
                    self.composition.admit_prepared(directory, "main")
                self.standing(self.led, done, 0, [], 0, more=there)

        def after(done: list[Effect]) -> None:
            there = {p: data for p, data in files.items() if through(done, "os.link", f" > {p.name}")}
            self.standing(self.led, done, 0, [], 0, more=there)
            if len(there) < len(files) and directory.exists():
                with self.on_a_copy():
                    admitted(done, there)
            prepare()
            self.standing(self.led, done, 0, [], 0, more=files)
            admitted(done, files)

        self.sweep(prepare, {"B8": 24}, lambda: self.standing(self.led, [], 0, [], 0, more=files), after, how)

    def recovery(self, how: str, source: Path | None = None, new: dict | None = None, lost: Sequence[str] = (),
                 count: int = 4, rows: dict[str, int] | None = None) -> None:
        """A workspace of ``count`` files is there whole or not at all. Beside it a cut leaves the folder that it is made
        in, and nothing reads that one."""

        named = self.root / "tmp-new-set.json"
        named.write_text(json.dumps(new))
        arguments = LOSS, self.human(), source, None, named if new else None, lost
        prepared = self.composition.admission().prepare_recovery(
            LOSS, self.human(), None if source is None else cli.recovery_source(source, None), witnesses=new, lost=lost)
        shown = prepared.showing
        made = {"record.json": cli_json(prepared.record), "report.json": prepared.report,
                "summary.txt": cli._recovery_summary(self.led.name, prepared.record, prepared.message, prepared.report, shown,
                                                     prepared.scope).encode(),
                "request-message.txt": prepared.message}
        if source is not None:
            last = read_chain(source, self.led.name).entries[-1]
            made["source.json"] = cli_json({"path": str(source), "position": 1, "digest": last.digest, "commit": last.commit})
        if new is not None:
            made["scope.json"] = prepared.scope
        if shown["excused"]:
            revoked = self.led.chain().entries[-1]
            made["approver.json"] = cli_json([{"position": revoked.position, "digest": revoked.digest}])
        directory = self.state / "recovery" / prepared.record["id"][7:]
        files = {directory / name: data for name, data in made.items()}
        self.assertEqual(len(files), count)

        def prepare() -> None:
            self.composition.prepare_recovery(*arguments)

        def after(done: list[Effect]) -> None:
            here = files if through(done, "os.rename", " > *") else {}
            # where a write is refused the owner takes the folder away
            gone = here or through(done, "shutil.rmtree", site="prepare_recovery")
            left = {} if gone else {next(directory.parent.glob(".*")) / n: data for n, data in made.items()
                                    if through(done, "os.link", f" > {n}")}
            self.stood(done, {**here, **left})
            prepare()
            self.stood(done, {**files, **left})
            self.signed_in(directory, prepared.message)
            position = self.composition.admit_recovery(directory)["position"]
            self.assertEqual(self.verdict(self.led), ("QUALIFIED", position, None))
            self.assertEqual({path: path.read_bytes() for path in files}, files)

        self.sweep(prepare, {"B8": 2 + 8 * count, **(rows or {})}, lambda: self.stood([], files), after, how)


class Workspaces(Prepared):
    def test_a_request(self) -> None:
        self.request("kill")

    def test_a_request_and_the_storage_is_full(self) -> None:
        self.request("refuse")

    def test_a_recovery(self) -> None:
        self.led.stray("a0")  # an entry this home lost
        self.recovery("kill")

    def test_a_recovery_and_the_storage_is_full(self) -> None:
        self.led.stray("a0")
        self.recovery("refuse")


class Recoveries(Prepared, h2e.Approval):
    """The files that only some recoveries have, all in one."""

    def test_a_recovery_with_a_source_a_scope_and_an_approver(self) -> None:
        """The home stopped at genesis and holds a revocation of the key behind a fault; the set was changed since, and that
        one is stated lost; another copy has an entry that a witness holds."""

        led, newer = self.older("LOCAL_TRUST")
        there = self.second(led)
        self.at_hand(led, newer)
        there.hold(there.append(), "a0")
        self.fault(led)
        self.changed(led, self.revoking("ROTATE"))
        lost = newer.chain().entries[1].digest
        newer.silence("b0")
        self.composed(led)
        views = self.root / "tmp-views"  # where a cut leaves the private view of the source
        views.mkdir()
        with mock.patch.object(tempfile, "tempdir", str(views)):
            self.recovery("kill", there.repository, led.witnesses("LOCAL_TRUST", "n"), [lost], 7, {"A10": 38, "B4": 4})


class Logs(Operator):
    """Row B9: a line is there or it is not, an unterminated one is none, and the operation given again records it."""

    def logged(self, file: str, write: Callable[[], None], first: bytes, torn: bytes, line: dict, how: str) -> None:
        path, rows = self.state / file, {"B9": 5 if torn else 4}
        whole = first + json.dumps(line, sort_keys=True).encode() + b"\n"
        path.write_bytes(first + torn)
        path.chmod(0o600)

        def after(done: list[Effect]) -> None:
            # the last boundary is before the write; a refused one may be of a folder that is there
            written = through(done, "open", file) and (not torn or through(done, "os.truncate"))
            self.stood(done, {path: whole if written else first + torn})
            if not written:
                write()
            self.stood(done, {path: whole})

        self.sweep(write, rows, lambda: self.stood([], {path: whole}), after, how)

    def test_both_logs(self) -> None:
        git(self.product, "branch", "older")
        first = json.dumps({"at": "then", "ref": "older", "previous": None}).encode() + b"\n"
        what = {"candidates": ["x"]}
        said = {"at": CLOCK, "reason": "a candidate: the real shadow ledger observes and never publishes (F1)",
                "request_id": sha256(b"ssds.request.v1" + canonical_json(what))}
        for torn in (b"", b'{"at": "th'):
            for how in ("kill", "refuse"):
                with self.subTest(torn=torn, how=how):
                    self.logged("boundary.jsonl", lambda: self.composition.boundary(what), first, torn, said, how)
                    self.restore()
                    self.logged("observed-ref.jsonl", self.observe, first, torn,
                                {"at": CLOCK, "previous": "older", "ref": "main"}, how)
                    self.assertIsNone(self.composition.observed("main")[1], "it is recorded: there is no line to write")
                    with self.assertRaisesRegex(Refused, "the ledger observes main"):
                        self.composition.observed("older")
                    self.restore()

    def observe(self) -> None:
        self.composition._record_ref(self.composition.observed("main", rebind=True)[1])


class Beside(Entry):
    def holding(self, led: Ledger, digest: str) -> list[Path]:
        return [p for f in led.folders.values() for p in (f / led.name).glob(f"*-{digest[7:]}.json")]

    def reader(self) -> None:
        """From the move of the ref to the write of the mark (H4R9). Where the ref moves the reader needs no lock, for its
        mark is at the head already."""

        led, q_a = self.of("TEAM"), SHAPE["TEAM"][1]
        send, ids = self.request_to(led), self.ids(led, "a")

        def stands(done: list[Effect], read: bool) -> tuple:
            moved, count = self.moved(done), self.stored(done, "_distribute")
            mark = read and count >= q_a or through(done, "os.rename", "high-water.json")
            last = self.standing(led, done, moved, ids[:count], int(mark))
            verdict = self.reading(moved, count, q_a)
            return verdict, None if verdict[1] is None else last.digest if verdict[1] else led.first.digest

        whole = self.whole(send, self.rows("TEAM"), lambda: self.standing(led, [], 1, ids, 1))
        self.beside(send, whole, next(i for i, e in enumerate(whole) if e.kind == "git update-ref"), led.read,
                    lambda digest: self.holding(led, digest), q_a, stands)


class Marks(Beside):
    def test_a_reader_beside_an_entry(self) -> None:
        self.reader()


#: Where the self-tests put a call: just before the ledger's ref moves, with ``home`` the SSDS home.
MOVE = "    with moving() as locks:\n        result = _git(repo, ["
HERE = "    home = repo.parent.parent\n"
OPEN = "            write_all(descriptor, data)\n            os.fsync(descriptor)\n        finally:\n" \
       "            os.close(descriptor)\n        os.replace(temporary, path)\n"


def added(*lines: str) -> _cuts.Change:
    return "ssds.ledger.append", MOVE, HERE + "".join(f"    {line}\n" for line in lines) + MOVE


HOME = "from ssds.dispatcher.home import DispatcherHome"
#: An added write, by what it must be called: the line, and what the static check calls it.
WRITES = {
    "publish_private": ("from ssds.ledger.qualification import publish_private", "publish_private(home / 'x', b'x')"),
    "exclusive": ("from ssds.ledger.qualification import exclusive", "exclusive(home / 'x').__enter__()"),
    "retain": ("retain(home, 'x', b'x')",),
    "write_retirement": ("from ssds.ledger.qualification import RetirementStatement",
                         "write_retirement(FileWitness(home / 'state'), RetirementStatement({'ledger_id': ledger_id}, ()))"),
    "write_workspace": ("from ssds.admission.genesis import AdmissionHome",
                        "AdmissionHome(home).write_workspace(ledger_id, 'report.json', b'x')"),
    "create_private": (HOME, "DispatcherHome(home).create_private(('state', 'x'), b'x')"),
    "create_private_directory": (HOME, "DispatcherHome(home).create_private_directory(('state', 'y'), {'x': b'x'})"),
    "append_line": (HOME, "DispatcherHome(home).append_line(('state', 'x'), b'xx\\n')"),
    "_directory": (HOME, "DispatcherHome(home)._directory(('state', 'z'), create=True)"),
    "_blob": ("_blob(repo, b'x')",),
    "_tree": ("_tree(repo, [])",),
    "git update-ref": ("_git(repo, ['update-ref', 'refs/heads/x', commit])",),
    "git hash-object": ("from ssds.ledger.read import witness_git",
                        "witness_git(repo, ['hash-object', '-w', '--stdin'], time.monotonic() + 9, b'x')"),
    "open": ("open(home / 'x', 'wb').close()",),
    "os.replace": ("from os import replace as r", "r(repo / 'config', repo / 'config')"),
}


class Harness(Entry):
    """The harness can fail: each of these faults, in a scratch copy of a module, is reported by the sweep, by the static
    check, or by both; where the sweep cannot see one, that is said."""

    def once(self, change: _cuts.Change) -> list[Effect]:
        """One whole run of an ordinary entry, by the changed module."""

        return self.whole(self.request_to(self.of("LOCAL_TRUST")), self.rows("LOCAL_TRUST"), lambda: None, change)

    def static(self, change: _cuts.Change) -> list[str]:
        with tempfile.TemporaryDirectory() as folder:
            src = Path(folder) / "src"
            shutil.copytree(SRC, src, ignore=shutil.ignore_patterns("__pycache__"))
            (src / (change[0].replace(".", "/") + ".py")).write_text(changed(change), encoding="utf-8")
            return durable_problems(durable_calls(src, SHARED, *SCRIPTS), ((line.site, line.calls) for line in DURABLE))

    def test_an_added_write(self) -> None:
        for call, lines in WRITES.items():
            with self.subTest(call):
                change = added(*lines)
                named = "os.rename" if call == "os.replace" else call
                with self.assertRaisesRegex(AssertionError, r"DURABLE does not list.*ledger\.append:move_ref.*" + named
                                            if call != "git update-ref" else "the rows reached are .*'A4': 2"):
                    self.once(change)
                there = 2 if call == "git update-ref" else 1
                self.assertEqual(self.static(change), [
                    f"ledger.append:move_ref: {call}: {there} in the source, {there - 1} in the table"])

    def test_a_second_call_of_one_writer(self) -> None:
        """In a function that writes through it already."""

        line = "                    write_checkpoint(witness, checkpoint)\n"
        call = line + "                except (OSError, ValueError, AppendFailed):"
        change = "ssds.admission.engine", call, line + call
        with self.assertRaisesRegex(AssertionError, "the rows reached are .*'A6': 6"):
            self.once(change)
        self.assertEqual(self.static(change), [
            "admission.engine:Admission._distribute: write_checkpoint: 2 in the source, 1 in the table"])

    def test_what_only_the_static_check_sees(self) -> None:
        """A write to an open file and a sync are no boundary (H4R6): the sweep passes over them."""

        for old, new, problem in (
                ("write_all(descriptor, data)\n", "write_all(descriptor, data), write_all(descriptor, b'')\n",
                 "write_all: 2 in the source, 1 in the table"),
                ("write_all(descriptor, data)\n", "write_all(descriptor, data), os.write(descriptor, b'')\n",
                 "os.write: 1 in the source, 0 in the table"),
                ("write_all(descriptor, data)\n", "write_all(descriptor, data), os.fdopen(os.dup(descriptor)).buffer.raw."
                 "write(b'') if not data else None\n", ".write: 1 in the source, 0 in the table"),
                ("            os.fsync(descriptor)\n", "", "os.fsync: 1 in the source, 2 in the table")):
            with self.subTest(problem):
                change = "ssds.ledger.qualification", OPEN, OPEN.replace(old, new)
                self.once(change)
                self.assertEqual(self.static(change), [f"ledger.qualification:publish_private: {problem}"])

    def test_what_has_no_name_of_its_own(self) -> None:
        """A subcommand or an option in a variable, and a path's method that is called later."""

        for call, lines in {"git ?": ("verb = 'update-ref'", "_git(repo, [verb, 'refs/heads/x', commit])"),
                            "git hash-object ?": ("flag = '-w'", "_git(repo, ['hash-object', flag, '--stdin'], b'x')"),
                            "value .replace": ("move = (repo / 'config').replace", "move(repo / 'config')"),
                            "value .open": ("opener = (home / 'x').open", "opener('wb').close()")}.items():
            with self.subTest(call):
                self.assertEqual(self.static(added(*lines)), [
                    f"ledger.append:move_ref: {call}: 1 in the source, 0 in the table"])

    def test_a_mark_before_its_witnesses(self) -> None:
        """A start would correct it: only the raw state, read before one, shows it."""

        call = "                    self.distribute(chain.entries[appended.position], chain)\n"
        early = "                    from ssds.ledger.qualification import HighWaterMark\n" \
                "                    store = self.home.high_water(self.ledger_id)\n" \
                "                    mark = HighWaterMark(appended.position, appended.digest)\n" \
                "                    store.advance(store.get(), mark, lambda: True)\n"
        change = "ssds.admission.engine", call, early + call
        with self.assertRaisesRegex(AssertionError, r"\Acut \d+ of \d+, .*a mark that no admission quorum holds"):
            self.entry("TEAM", change=change)
        self.assertEqual(self.static(change), [], "the static check knows no order")

    def test_an_owner_that_tidies_up(self) -> None:
        """One that restores in ``finally`` what it moved aside passes the cuts by an exception, and no killed one."""

        led = self.of("LOCAL_TRUST")
        path = led.home.root / "state" / led.name / "high-water.json"
        old, seen = path.read_bytes(), led.home.high_water(led.name).get()
        change = "ssds.ledger.qualification", OPEN, OPEN.replace("        os.replace(temporary, path)\n", """\
        aside = path.with_name("aside")
        try:
            os.replace(path, aside)
            os.replace(temporary, path)
        finally:
            if not path.exists():
                os.replace(aside, path)
""")

        def advance() -> None:
            led.home.high_water(led.name).advance(seen, qualification.HighWaterMark(1, seen.entry_digest), lambda: True)

        def whole() -> None:
            self.assertIn(path.read_bytes() if path.exists() else None, (old, new))

        new = qualification.canonical_json({"position": 1, "entry_digest": seen.entry_digest})
        rows = {"A1": 2, "B2": 4}
        self.sweep(advance, rows, whole, lambda done: whole(), "raise", change)
        self.restore()
        with self.assertRaisesRegex(AssertionError, r"\Acut 5 of 6, .*None not found"):
            self.sweep(advance, rows, whole, lambda done: whole(), "kill", change)

    def test_an_operation_that_shows_nothing(self) -> None:
        """One that is refused; one with nothing to do; one that is cut elsewhere than the whole run was, at its first
        boundary already, or at none; and one where the refusal of the storage never came."""

        led = self.of("LOCAL_TRUST")
        store, other, over = led.home.high_water(led.name), led.home.high_water("other"), []
        seen = store.get()

        def advance(then: Callable) -> Callable:
            return lambda: then() if over else store.advance(seen, qualification.HighWaterMark(1, seen.entry_digest),
                                                             lambda: True)

        def refused() -> None:
            raise AdmissionHalted("no")

        nothing, rows = (lambda: None), {"A1": 2, "B2": 3}
        for run, reached, how, said in (
                (refused, {}, "kill", "did not end well: AdmissionHalted: no"),
                (nothing, {}, "kill", "the rows reached are {} and not"),
                (lambda: store.advance(seen, seen, lambda: True), {}, "kill", "the rows reached are {} and not"),
                (advance(nothing), rows, "kill", "cut 0 of 5, .* went another way, to Effect.site='the end'"),
                (advance(lambda: other.advance(None, seen, lambda: True)), rows, "kill",
                 "cut 0 of 5, .* went another way, to Effect.*place='ssds-home/state/other'"),
                (lambda: append.move_ref(led.repository, "other" if over else "one", led.ref, None), {"A4": 1}, "kill",
                 "cut 0 of 1, .* went another way, to Effect.*refs/ssds/ledger/other"),
                (advance(nothing), rows, "refuse", "cut 0 of 5, .* went another way, to Effect.site='the end'")):
            over.clear()
            with self.subTest(said), self.assertRaisesRegex(AssertionError, said):
                self.sweep(run, reached, lambda: over.append(1), lambda done: None, how)


class Table(unittest.TestCase):
    """The static check, on the source as it is."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.found = durable_calls(SRC, SHARED, *SCRIPTS)

    def problems(self, table) -> list[str]:
        return durable_problems(self.found, ((line.site, line.calls) for line in table))

    def test_the_table_is_the_source(self) -> None:
        self.assertEqual(self.problems(DURABLE), [])

    def test_each_line_names_what_covers_it(self) -> None:
        for site, where in ((line.site, where) for line in DURABLE for where in line.where.split(", ")):
            with self.subTest(site, where=where):
                module, _, name = where.partition(".") if "." in where else (__name__.rpartition(".")[2], "", where)
                if where not in ("-", "H4c"):  # a class, or one of its tests
                    case, _, test = name.partition(".")
                    named = getattr(importlib.import_module(f"{__package__}.{module}"), case)
                    self.assertTrue(issubclass(named, unittest.TestCase))
                    self.assertIn(test, [*unittest.defaultTestLoader.getTestCaseNames(named), ""])

    def test_a_table_that_is_not_the_source(self) -> None:
        line = next(line for line in DURABLE if line.site == "ledger.append:move_ref")
        rest = [other for other in DURABLE if other is not line]
        said = "ledger.append:move_ref: git update-ref: {} in the source, {} in the table"
        self.assertEqual(self.problems(rest), [said.format(1, 0)])
        self.assertEqual(self.problems([*rest, line._replace(calls={"git update-ref": 2})]), [said.format(1, 2)])
        self.assertEqual(self.problems([*DURABLE, line._replace(site="ledger.append:gone")]), [
            "ledger.append:gone: git update-ref: 0 in the source, 1 in the table"])


if __name__ == "__main__":
    unittest.main()
