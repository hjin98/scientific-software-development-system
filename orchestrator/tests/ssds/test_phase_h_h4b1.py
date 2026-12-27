"""Phase H part H4b-1 (plan §3.8, readings H4R6 to H4R9; C-H1, C-H4): every durable boundary of an append and its
witnesses, of a genesis and of the operator's files, each killed in turn. After each cut the raw state is read before
anything repairs it, by plain file and Git reads; its expected value follows from the fixture and from the boundaries
that were passed. Then the readers are asked, and then the operation goes on as its row of the inventory says. A state
that a row does not allow is a fault of the program: the row is not adjusted."""

from __future__ import annotations

import hashlib
import importlib
import json
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from collections.abc import Callable, Sequence
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from ssds import cli
from ssds.admission import genesis
from ssds.admission.engine import AdmissionHalted
from ssds.admission.genesis import GenesisRefused
from ssds.cli import Composition, HomeAccess
from ssds.dispatcher.issue import Issuer
from ssds.dispatcher.realize import RunnerKey
from ssds.interface.operations import Refused
from ssds.ledger import qualification
from ssds.ledger.qualification import currentness, lineage_witnesses
from ssds.ledger.read import ledger_ref, read_chain

from . import _cuts, test_phase_h_h4a1 as h4a1, test_phase_h_h4a3 as h4a3
from ._cuts import DURABLE, SHARED, Effect, Sweeps, changed
from ._fixtures import commit, git, sshsig
from .fitness import durable_calls, durable_problems
from .test_phase_f_step10c import availability
from .test_phase_h_h1a import Child
from .test_phase_h_h1b import SHAPE, Access, Killed, Ledger
from .test_phase_h_h1c import LOSS

SRC = Path(__file__).resolve().parents[2] / "src"


def through(done: list[Effect], kind: str, place: str = "", site: str = "") -> int:
    """How many boundaries of ``kind`` were passed, at a place that ends so and in that function."""

    return sum(e.kind == kind and e.place.endswith(place) and e.site.endswith(site) for e in done)


def temporaries(done: list[Effect]) -> int:
    """How many temporary files the boundaries that were passed must have left (rows A7 and B3)."""

    made = through(done, "open", ".tmp")
    return made - through(done, "os.remove", ".tmp") - sum(e.kind == "os.rename" and ".tmp > " in e.place for e in done)


def private(case: unittest.TestCase, *roots: Path) -> None:
    """Every file there is private to its user."""

    for root in roots:
        for path in root.rglob("*"):
            if path.is_file():
                case.assertEqual(path.stat().st_mode & 0o777, 0o600, path)


def raw(repository: Path, name: str, folders: dict[str, Path], state: Path) -> SimpleNamespace:
    """The ledger as its files have it: the digests of the ref's entries; who holds a checkpoint of which entry; who holds
    a statement; the entry that the mark and the pin name, by its place and digest."""

    def out(*args: str) -> bytes:
        return subprocess.run(["git", "-C", str(repository), *args], check=True, capture_output=True).stdout

    ref = repository / ledger_ref(name)
    said = out("log", "--first-parent", "--reverse", "--format=%H %s", ledger_ref(name)) if ref.exists() else b""
    commits = [line.split()[0] for line in said.decode().splitlines() if f" ssds ledger {name} #" in line]
    entries = ["sha256:" + hashlib.sha256(out("show", f"{c}:entry.json") + out("show", f"{c}:entry.sig")).hexdigest()
               for c in commits]
    held: dict[int, list[str]] = {}
    for w, folder in sorted(folders.items()):
        for path in sorted(folder.glob("*.json")):
            body = json.loads(path.read_bytes())
            place = body["position"]
            whole = {"ledger_id": name, "entry_digest": entries[place], "entry_commit": commits[place]}
            if {k: body[k] for k in whole} != whole or path.name != f"{place:012d}-{entries[place][7:]}.json":
                raise AssertionError(f"{path} is no whole checkpoint of entry {place}")
            held.setdefault(place, []).append(w)
    marks = {}
    for kind, file in (("mark", "high-water.json"), ("pin", "genesis.json")):
        path = state / file
        marks[kind] = json.loads(path.read_bytes()) if path.exists() else None
    mark, pin = marks["mark"], marks["pin"]
    return SimpleNamespace(
        entries=entries, held=held, pin=pin and pin["digest"], mark=mark and (mark["position"], mark["entry_digest"]),
        statements=[w for w, folder in sorted(folders.items()) if (folder / "RETIREMENT").exists()])


class Covers(Sweeps):
    """Each line of ``DURABLE`` that names a class as its sweep is reached by that class."""

    ran: frozenset[str] = frozenset()

    def setUp(self) -> None:
        super().setUp()
        type(self).ran = type(self).ran | {self._testMethodName}

    @classmethod
    def tearDownClass(cls) -> None:
        super().tearDownClass()
        missing = {line.site for line in DURABLE if line.where == cls.__name__} - set(cls.lines)
        if missing and cls.ran == set(unittest.defaultTestLoader.getTestCaseNames(cls)):
            raise AssertionError(f"{cls.__name__} does not reach {sorted(missing)}")


class Case(Covers, h4a3.Fixture):
    def of(self, cls: str) -> Ledger:
        """A ledger at its genesis, whose reader has kept the pin and the mark, beside a second home of it."""

        led = self.ledger(cls)
        led.read()
        led.second = self.second(led)
        return led

    def signed(self, led: Ledger, rec: dict) -> str:
        return sshsig(self.private, led.admission().lifecycle_message(rec))

    def raw(self, led: Ledger) -> SimpleNamespace:
        return raw(led.repository, led.name, {s.id: f / led.name for s, f in led.folders.items()},
                   led.home.root / "state" / led.name)

    def files(self, led: Ledger, done: list[Effect]) -> None:
        """No file that was there is changed but the ref, the mark and Git's own note of a fetch; new ones are private, and
        exactly the temporary files that a cut leaves are left."""

        tmp = [p for p in self.root.rglob("*.tmp")]
        self.assertEqual(len(tmp), temporaries(done), tmp)
        for old in self.begun.rglob("*"):
            path = self.root / old.relative_to(self.begun)
            if old.is_file() and old.name not in ("high-water.json", "FETCH_HEAD", led.name):
                self.assertEqual(path.read_bytes(), old.read_bytes(), path)
        private(self, *led.folders.values(), led.home.root / "state", led.home.root / "keys")

    def standing(self, led: Ledger, position: int, holding: list[str], mark: int,
                 statements: Sequence[str] = ()) -> None:
        """The raw state (H4R7): ``position`` is the last entry, ``holding`` has its checkpoint, and the mark is at
        ``mark``, which an admission quorum holds."""

        found = self.raw(led)
        self.assertEqual(len(found.entries), position + 1)
        self.assertEqual((found.pin, found.mark), (found.entries[0], (mark, found.entries[mark])))
        ids = self.ids(led, "a")
        self.assertEqual(found.held, {0: ids, **({position: holding} if position and holding else {})})
        self.assertGreaterEqual(len(found.held.get(mark, [])), SHAPE[led.cls][1], "a mark that no admission quorum holds")
        self.assertEqual(found.statements, [*statements])

    def seen(self, led: Ledger, mark: bool = True) -> tuple:
        """What a reader finds, nothing kept; a clone has neither the mark nor the pin."""

        if mark:
            return self.verdict(led)
        chain = led.chain()
        held = currentness(chain, *Access(led).witness_reports(lineage_witnesses(chain)), None)
        return held.state, held.head, held.provisional

    def tidied(self, led: Ledger, allowed: str) -> None:
        """What a cut leaves is what its row allows, and no reading is another without it."""

        for name in self.left():
            self.assertRegex(name, allowed)
        before = self.seen(led), self.seen(led, mark=False), self.raw(led)
        for path in self.root.rglob("*.tmp"):
            path.unlink()
        git(led.repository, "prune", "--expire=now")
        self.assertEqual((self.seen(led), self.seen(led, mark=False), self.raw(led)), before)


#: What an entry leaves: checkpoints, and a temporary file beside one or beside the mark.
LEFT = r"\Al\d+-a\d/l\d+/(\.?0{11}1-\*\.json(\.\*\.tmp)?|(\.RETIREMENT\.\*\.tmp|RETIREMENT))\Z|" \
       r"/state/l\d+/(\.high-water\.json\.\*\.tmp|(writer|high-water)\.lock)\Z"


class Entry(Case):
    """Rows A1 to A7, B2 and B3 for one entry of an ordinary kind."""

    def rows(self, cls: str) -> dict[str, int]:
        n = SHAPE[cls][0]
        return {"B7": 1, "A1": 6, "A3": 4, "A4": 1, "A6": 3 * n, "B2": 3}

    def reading(self, moved: int, count: int, q_a: int) -> tuple[str, int | None, int | None]:
        """What a reader finds once the ref has ``moved`` and ``count`` witnesses hold the entry."""

        return ("QUALIFIED", 0, None) if not moved else ("QUALIFIED", 1, None) if count >= q_a else \
            ("UNQUALIFIED", None, None) if count else ("QUALIFIED", 0, 1)

    def after(self, led: Ledger, done: list[Effect], send: Callable, again: Callable) -> None:
        """Rows A4 and A6: before the ref moves nothing has happened, and the request is sent again. After it one start
        completes the entry, with no other one and no boundary, and the request gives its recorded decision."""

        ids, q_a = self.ids(led, "a"), SHAPE[led.cls][1]
        moved, count = through(done, "git update-ref"), through(done, "os.link", site="_distribute")
        marked = through(done, "os.rename", "high-water.json")
        self.standing(led, moved, ids[:count], marked)
        self.files(led, done)
        read = self.reading(moved, count, q_a)
        self.assertEqual((self.seen(led), self.seen(led, mark=False)), (read, read))
        other = self.seen(led.second)  # an older copy: current until a witness shows it the entry
        self.assertEqual(other[0] == "QUALIFIED", not count, other)
        self.tidied(led, LEFT)

        led.admission().held_head()
        holders = [] if not moved else ids if count < q_a else ids[:count]
        self.standing(led, moved, holders, moved)
        self.assertEqual((self.seen(led), self.seen(led, mark=False)), (("QUALIFIED", moved, None),) * 2)
        again(send, moved)
        self.standing(led, 1, holders or ids, 1)
        self.assertEqual(self.seen(led), ("QUALIFIED", 1, None))

    def entry(self, cls: str, how: str = "kill", rows: dict | None = None, change=None) -> None:
        led = self.of(cls)
        what = self.request(cls)

        def send():
            return led.admission().admit(what, self.baseline)

        def again(send, moved) -> None:
            decision = send()
            self.assertEqual((decision.decision, decision.position, decision.appended), ("ACCEPT", 1, not moved))

        def finished() -> None:
            self.standing(led, 1, self.ids(led, "a"), 1)
            self.assertEqual((led.read().state, led.read().head), ("QUALIFIED", 1))

        self.sweep(send, rows or self.rows(cls), finished, lambda done: self.after(led, done, send, again), how, change)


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

        def send():
            admission = led.admission(product=self.product)
            chain = admission.held_head()
            return admission.absorb(chain.entries, newer)

        def there() -> bool:
            return subprocess.run(["git", "-C", str(led.repository), "rev-list", "--objects", newer],
                                  capture_output=True).returncode == 0

        def again(send, moved) -> None:
            if moved:
                self.assertEqual(led.chain().entries[1].entry["obs"], newer)
                self.assertTrue(there(), "the entry keeps what it imported")
            else:
                send()

        def after(done: list[Effect]) -> None:
            self.assertEqual(there(), bool(through(done, "git fetch")))
            self.after(led, done, send, again)

        def finished() -> None:
            self.standing(led, 1, ["a0"], 1)
            self.assertEqual((led.read().head, led.chain().entries[1].entry["entry_kind"]), (1, "ABSORPTION"))

        self.sweep(send, {**self.rows("LOCAL_TRUST"), "A2": 1}, finished, after)


class Retirement(Case):
    """Row A8 after rows A4 to A6: one statement is enough for a reader, and a start writes the rest."""

    def retired(self, cls: str) -> None:
        led = self.of(cls)
        ids, (n, q_a, *_) = self.ids(led, "a"), SHAPE[cls]
        rec = led.retirement()
        signature = self.signed(led, rec)

        def send():
            return led.admission().admit_lifecycle(rec, signature, None)

        def finished() -> None:
            self.standing(led, 1, ids, 1, ids)
            self.assertEqual(led.state(), "RETIRED")

        def after(done: list[Effect]) -> None:
            moved, count = through(done, "git update-ref"), through(done, "os.link", site="_distribute")
            said = through(done, "os.link", "RETIREMENT")
            self.standing(led, moved, ids[:count], through(done, "os.rename", "high-water.json"), ids[:said])
            self.files(led, done)
            for mark in (True, False):
                state = self.seen(led, mark)[0]
                self.assertEqual(state, "RETIRED" if said else "UNQUALIFIED" if 0 < count < q_a else "QUALIFIED")
            other = self.seen(led.second)[0]
            self.assertEqual((other == "RETIRED", other == "QUALIFIED"), (bool(said), not count))
            self.tidied(led, LEFT)
            if not moved:
                led.admission().held_head()
                self.standing(led, 0, [], 0)
                self.assertEqual(send(), 1)
            else:
                with self.assertRaisesRegex(AdmissionHalted, r"the ledger is RETIRED \(retired at 1"):
                    led.admission().held_head()
            self.standing(led, 1, ids[:count] if count >= q_a else ids, 1, ids[:said] if said >= q_a else ids)
            self.assertEqual((led.state(), self.seen(led, mark=False)[0]), ("RETIRED", "RETIRED"))
            with self.assertRaises(AdmissionHalted):
                led.ordinary()
            self.assertEqual(len(self.raw(led).entries), 2)

        self.sweep(send, {"B7": 1, "A1": 6, "A3": 4, "A4": 1, "A6": 3 * n, "B2": 3, "A8": 3 * n}, finished, after)

    def test_local_trust(self) -> None:
        self.retired("LOCAL_TRUST")

    def test_team(self) -> None:
        self.retired("TEAM")


class Genesis(Covers, h4a1.Genesis):
    FILES = ("proposal.json", "objects.json", "approval-message.txt", "source.json", "report.json")

    def raw(self) -> SimpleNamespace:
        return raw(self.ledger, "demo", {"local-file": self.folder_}, self.home.root / "state" / "demo")

    def files(self, done: list[Effect]) -> None:
        self.assertEqual(len([*self.home.root.rglob("*.tmp")]), temporaries(done))
        private(self, self.witness, self.folder, self.home.root / "state", self.home.root / "keys")


class GenesisPreparation(Genesis):
    """Rows B6 and B7. The command is given again. Where there is a key and no folder of the witness, it is refused for
    good, nothing changes, and the project takes another ledger id (H3R8)."""

    ROWS = {"A1": 4, "B6": 6, "B7": 20}

    def fresh_one(self, how: str) -> int:
        refused = 0

        def finished() -> None:
            self.assertEqual({p.name for p in self.folder.iterdir()}, set(self.FILES))
            self.assertEqual(self.admit(self.ready()).qualification, "QUALIFIED")

        def after(done: list[Effect]) -> None:
            nonlocal refused
            key, folder = through(done, "os.link", "demo.ed25519"), through(done, "os.mkdir", site="_make_folder") == 2
            self.assertEqual(self.path.exists(), bool(key))
            if key:
                self.assertEqual((self.path.stat().st_size, self.path.stat().st_mode & 0o777), (32, 0o600))
            self.assertEqual(self.folder_.is_dir(), folder)
            self.assertFalse(folder and list(self.folder_.iterdir()))
            self.assertFalse(self.ledger.exists())
            for made in (self.home.root, self.witness, self.folder_):
                self.assertIn(made.stat().st_mode & 0o777 if made.exists() else 0o700, (0o700,), made)
            there = [n for n in self.FILES if through(done, "os.rename", f"/{n}")]
            self.assertEqual({n for n in self.FILES if (self.folder / n).exists()}, set(there))
            for name in there:
                data = (self.folder / name).read_bytes()
                self.assertTrue(json.loads(data) if name.endswith(".json") else data.endswith(b"\n"), name)
            self.files(done)
            kept = self.path.read_bytes() if key else None
            if key and not folder:
                refused += 1
                before = h4a1.tree(self.home.root)
                self.again(self.gone())
                self.assertEqual(h4a1.tree(self.home.root), before)
                self.another_id()
                return
            signature = self.ready()
            self.assertIn(kept, (None, self.path.read_bytes()), "one key and no second")
            self.assertEqual(self.admit(signature).qualification, "QUALIFIED")

        self.sweep(self.prepared, self.ROWS, finished, after, how)
        return refused

    def test_a_first_preparation(self) -> None:
        self.assertEqual(self.fresh_one("kill"), 3)

    def test_the_storage_is_full(self) -> None:
        """A write that is refused is no write (H9): the same outcomes hold."""

        self.fresh_one("refuse")

    def test_over_an_older_one(self) -> None:
        """Old files and new ones together are refused, and preparing again repairs them."""

        old = self.ready()
        files = {n: (self.folder / n).read_bytes() for n in self.FILES}
        policy = self.product / ".ssds" / "policy.toml"
        policy.write_text(policy.read_text() + "# another\n")
        newer = {"baseline_commit": commit(self.product, "another policy"), "recorded_at": "2026-10-20T00:00:00Z"}

        def finished() -> None:
            self.assertFalse([n for n in self.FILES if (self.folder / n).read_bytes() == files[n]], "each one differs")

        def after(done: list[Effect]) -> None:
            new = through(done, "os.rename", site="prepare_genesis")
            changed = [n for n in self.FILES if (self.folder / n).read_bytes() != files[n]]
            self.assertEqual(changed, list(self.FILES[:new]), "each file is the old one whole, or the new one")
            self.files(done)
            shown = sshsig(self.private, (self.folder / "approval-message.txt").read_bytes())
            if 0 < new < 4:  # the four files the command reads are not of one preparation
                before = h4a1.tree(self.home.root)
                for signature in (old, shown):
                    with self.assertRaises(GenesisRefused):
                        self.admit(signature)
                    self.assertEqual(h4a1.tree(self.home.root), before)
                shown = self.ready(**newer)
            self.assertEqual(self.admit(shown).qualification, "QUALIFIED")

        # Open: row B7 has a mixture refused, and nothing compares ``source.json`` with the proposal. Cut before the new
        # one has its name, the new genesis is admitted with the old file, whose product repository it then reads.
        with self.assertRaisesRegex(AssertionError, r"\Acut 12 of 18, .*GenesisRefused not raised"):
            self.sweep(lambda: self.prepared(**newer), {"A1": 2, "B7": 16}, finished, after)


class Admitting(Genesis):
    """Rows B1, B2, B4 and B5 (H4R2): the same command with the same signature finishes it."""

    ROWS = {"A1": 6, "A2": 1, "A3": 7, "A4": 1, "B1": 3, "B2": 3, "B4": 4, "B5": 3, "B7": 1}

    def admitted(self, signature: str, rows: dict[str, int], entry: str | None = None, held: bool = False) -> None:
        """``entry`` is there from the start, and its checkpoint where it is ``held``."""

        def after(done: list[Effect]) -> None:
            ref = entry is not None or bool(through(done, "git update-ref"))
            holds = held or bool(through(done, "os.link", site="_append_genesis"))
            pin, mark = through(done, "os.rename", "/genesis.json"), through(done, "os.rename", "high-water.json")
            found = self.raw()
            self.assertEqual((len(found.entries), found.held), (ref, {0: ["local-file"]} if holds else {}))
            if entry is not None:
                self.assertEqual(found.entries, [entry])
            self.assertEqual((found.pin, found.mark), (found.entries[0] if pin else None,
                                                       (0, found.entries[0]) if mark else None))
            self.files(done)
            aside = {p.name: h4a1.tree(p) for p in self.ledger.parent.glob("*.unfinished-*")}
            self.assertEqual(len(aside), through(done, "os.rename", ".unfinished-*"))
            if ref:
                chain = read_chain(self.ledger, "demo")
                self.assertEqual(self.reads(chain), ("QUALIFIED", 0) if holds else None)
            before, here = h4a1.tree(self.home.root), h4a1.tree(self.ledger)
            if pin or mark:
                with self.assertRaises(GenesisRefused) as why:
                    self.admit(signature)
                self.assertTrue(why.exception.problems[0].endswith(h4a1.ASK))
                self.assertEqual(h4a1.tree(self.home.root), before)
                self.finished()
            elif ref:
                self.finishes(signature)
            else:
                self.assertEqual(self.admit(signature).qualification, "QUALIFIED")
                self.finished()
                now = {p.name: h4a1.tree(p) for p in self.ledger.parent.glob("*.unfinished-*")}
                self.assertEqual({n: now[n] for n in aside}, aside, "what was moved aside is kept whole")
                self.assertEqual([now[n] for n in now if n not in aside], [] if here is None else [here])

        self.sweep(lambda: self.admit(signature), rows, self.finished, after)

    def reads(self, chain) -> tuple[str, int] | None:
        """The state and head a clone reads, or None where nothing is current."""

        reports, statements = HomeAccess(self.home, "demo").witness_reports(lineage_witnesses(chain))
        held = currentness(chain, reports, statements, None)
        return (held.state, held.head) if held.current else None


class GenesisAdmission(Admitting):
    def test_a_fresh_admission(self) -> None:
        self.admitted(self.ready(), self.ROWS)


class GenesisRepeats(Admitting):
    """The command given again where an earlier one was cut."""

    def test_an_unfinished_folder_is_there(self) -> None:
        signature = self.ready()
        self.before_ref(signature)
        self.admitted(signature, {**self.ROWS, "B4": 3})

    def test_the_entry_is_there_and_no_checkpoint(self) -> None:
        signature = self.ready()
        self.cut(signature)
        self.admitted(signature, {"A1": 6, "B1": 3, "B2": 3, "B5": 3, "B7": 1}, self.raw().entries[0])

    def test_the_checkpoint_is_there_and_no_pin(self) -> None:
        signature = self.ready()
        with mock.patch.object(genesis, "_settle_genesis", side_effect=Killed), self.assertRaises(Killed):
            self.admit(signature)
        self.admitted(signature, {"A1": 6, "B1": 3, "B2": 3, "B7": 1}, self.raw().entries[0], held=True)


class Operator(Case):
    """The operator's files beside a ledger at its genesis, through the program's own composition root."""

    def setUp(self) -> None:
        super().setUp()
        self.led = self.of("LOCAL_TRUST")
        patch = mock.patch.object(cli, "ssds_home", lambda: self.led.home.root)
        patch.start()
        self.addCleanup(patch.stop)
        self.composition = Composition(self.led.name, self.product)
        self.state = self.led.home.root / "state" / self.led.name

    def signed_in(self, directory: Path) -> None:
        (directory / "request-message.txt.sig").write_text(
            sshsig(self.private, (directory / "request-message.txt").read_bytes()))


class Keys(Operator):
    """Row B6: a whole key is made, and never two are in use."""

    def test_the_issue_key_and_a_runner_key(self) -> None:
        home, name = self.led.home, self.led.name
        keys = {"_load_or_create": (home.root / "keys" / "dispatcher" / f"{name}.ed25519", lambda: Issuer(home, name)),
                "RunnerKey": (home.root / "keys" / "runner" / name / "one.ed25519", lambda: RunnerKey(home, name, "one"))}

        def finished() -> None:
            for path, _ in keys.values():
                self.assertEqual(path.stat().st_size, 32)

        def after(done: list[Effect]) -> None:
            self.files(self.led, done)
            for site, (path, make) in keys.items():
                self.assertEqual(path.exists(), bool(through(done, "os.link", site=site)))
                before = path.read_bytes() if path.exists() else None
                first, second = make().key_id, make().key_id
                self.assertEqual((first, path.stat().st_size, path.stat().st_mode & 0o777), (second, 32, 0o600))
                self.assertIn(before, (None, path.read_bytes()))

        self.sweep(lambda: [make() for _, make in keys.values()], {"B6": 13}, finished, after)


class Workspaces(Operator):
    """Row B8: an incomplete workspace is admitted as nothing, and preparing again completes it."""

    def request(self, how: str) -> None:
        names = ("request.json", "summary.txt", "request-message.txt")
        folder = self.state / "requests"

        def prepare() -> Path:
            return self.composition.prepare("submit", [availability()], [], self.human())[0]

        def admit(directory: Path) -> dict:
            self.signed_in(directory)
            return self.composition.admit_prepared(directory, "main")

        def finished() -> None:
            (directory,) = folder.iterdir()
            self.assertEqual(sorted(p.name for p in directory.iterdir()), sorted(names))
            self.assertEqual(admit(directory)["decision"], "ACCEPT")

        def after(done: list[Effect]) -> None:
            there = [n for n in names if through(done, "os.link", f" > {n}")]
            self.assertEqual([n for n in names if [*folder.glob(f"*/{n}")]], there)
            self.files(self.led, done)
            for directory in folder.glob("*"):
                if len(there) < len(names):
                    with self.assertRaises(Refused):
                        self.composition.admit_prepared(directory, "main")
                if there:
                    json.loads((directory / names[0]).read_bytes())
            self.assertEqual(len(self.raw(self.led).entries), 1)
            directory = prepare()
            self.assertEqual([p.name for p in folder.iterdir()], [directory.name], "the same workspace")
            self.assertEqual((admit(directory)["decision"], len(self.raw(self.led).entries)), ("ACCEPT", 2))

        self.sweep(prepare, {"B8": 24}, finished, after, how)

    def recovery(self, how: str) -> None:
        self.led.stray("a0")  # an entry this home lost
        names = {"record.json", "report.json", "summary.txt", "request-message.txt"}
        folder = self.state / "recovery"

        def prepare() -> Path:
            return self.composition.prepare_recovery(LOSS, self.human(), None, None)[0]

        def whole() -> list[Path]:
            return [p for p in folder.glob("*") if not p.name.endswith(".tmp")]

        def finished() -> None:
            (directory,) = whole()
            self.assertEqual({p.name for p in directory.iterdir()}, names)

        def after(done: list[Effect]) -> None:
            named = through(done, "os.rename", " > *")
            self.assertEqual(len(whole()), named)
            for directory in whole():
                self.assertEqual({p.name for p in directory.iterdir()}, names)
                json.loads((directory / "record.json").read_bytes())
            private(self, self.state)
            self.assertEqual(len(self.led.chain().entries), 1)
            directory = prepare()
            self.assertEqual({p.name for p in directory.iterdir()}, names)
            self.signed_in(directory)
            self.assertEqual((self.composition.admit_recovery(directory)["position"], self.led.state()), (1, "QUALIFIED"))

        self.sweep(prepare, {"B8": 34}, finished, after, how)

    def test_a_request(self) -> None:
        self.request("kill")

    def test_a_request_and_the_storage_is_full(self) -> None:
        self.request("refuse")

    def test_a_recovery(self) -> None:
        self.recovery("kill")

    def test_a_recovery_and_the_storage_is_full(self) -> None:
        self.recovery("refuse")


class Logs(Operator):
    """Row B9: a line is there or it is not, an unterminated one is none, and the operation given again records it."""

    def logged(self, file: str, write: Callable[[], None], first: bytes, torn: bytes, says: Callable[[], None],
               how: str) -> None:
        path = self.state / file
        path.write_bytes(first + torn)
        path.chmod(0o600)
        rows = {"B9": 5 if torn else 4}

        def lines(count: int) -> None:
            data = path.read_bytes()
            self.assertTrue(data.startswith(first))
            self.assertEqual((data[-1:], len(data[len(first):].splitlines())), (b"\n", count))
            json.loads(data.splitlines()[-1])

        def after(done: list[Effect]) -> None:
            # the last boundary is before the write; a refused one may be of a folder that is there
            written = through(done, "open", file) and (not torn or through(done, "os.truncate"))
            if written:
                lines(1)
            else:
                self.assertEqual(path.read_bytes(), first + torn)
            private(self, self.state)
            if not written:
                write()
            lines(1)
            says()

        self.sweep(write, rows, lambda: lines(1), after, how)

    def test_both_logs(self) -> None:
        git(self.product, "branch", "older")
        first = json.dumps({"at": "then", "ref": "older", "previous": None}).encode() + b"\n"
        for torn in (b"", b'{"at": "th'):
            for how in ("kill", "refuse"):
                with self.subTest(torn=torn, how=how):
                    self.logged("observed-ref.jsonl", self.observe, first, torn, self.observed, how)
                    self.logged("boundary.jsonl", self.bound, first, torn, lambda: None, how)

    def observe(self) -> None:
        self.composition._record_ref(self.composition.observed("main", rebind=True)[1])

    def observed(self) -> None:
        self.assertIsNone(self.composition.observed("main")[1], "it is recorded: there is no line to write")
        with self.assertRaisesRegex(Refused, "the ledger observes main"):
            self.composition.observed("older")

    def bound(self) -> None:
        self.assertIn("candidate", self.composition.boundary({"candidates": ["x"]}))


class Marks(Entry):
    """H4R9 (C-H1): beside a writer that stands still at any point from the move of the ref to the write of the mark, a
    reader in another process reports only a head that an admission quorum holds, and no mark goes back."""

    def reader(self, led: Ledger) -> Child:
        """It says that it waits, once, and then what it found and how many witnesses' files hold that head."""

        def body(say, wait) -> None:
            real, waits = time.sleep, []

            def sleep(seconds: float) -> None:
                if not waits:
                    say("waiting")
                waits.append(seconds)
                real(seconds)

            with mock.patch.object(qualification.time, "sleep", sleep):
                held = led.read()
            holding = 0 if held.head is None else sum(
                any((f / led.name).glob(f"{held.head:012d}-*.json")) for f in led.folders.values())
            say(json.dumps([held.state, held.head, held.provisional, holding]))

        return Child(self, body)

    def test_a_reader_beside_a_writer_that_stands_still(self) -> None:
        led, q_a = self.of("TEAM"), SHAPE["TEAM"][1]
        what = self.request("one")

        def send() -> None:
            led.admission().admit(what, self.baseline)

        def finished() -> None:
            self.standing(led, 1, self.ids(led, "a"), 1)

        whole = self.whole(send, self.rows("TEAM"), finished)
        moves = next(i for i, e in enumerate(whole) if e.kind == "git update-ref")
        # the writer holds the mark's lock where it writes the mark; where it moves the ref the reader needs none, for its
        # mark is at the head already
        locked = [i for i, e in enumerate(whole) if e.site.endswith("HighWaterStore.advance")
                  and e.through == ("ledger.qualification:publish_private",)]
        waited = []
        for cut in range(moves, len(whole) + 1):
            with self.subTest(cut=cut, before=[*whole, "the end"][cut]):
                self.restore()
                writer = self.started(send, cut, "pause")
                self.assertEqual(writer.hear(), "at the cut")
                before = self.raw(led)
                reader = self.reader(led)
                said = reader.hear()
                if said == "waiting":
                    waited.append(cut)
                    self.assertEqual(self.raw(led), before)
                    writer.go()
                    said = reader.hear()
                else:
                    count = len(before.held.get(1, []))
                    self.assertEqual(json.loads(said)[:3], list(self.reading(cut > moves, count, q_a)))
                    beside = self.raw(led)
                    self.assertEqual((beside.mark[0], beside.held), (count >= q_a, before.held))
                    self.assertGreaterEqual(beside.mark[0], before.mark[0])
                    writer.go()
                _, head, _, holding = json.loads(said)
                if head is not None:
                    self.assertGreaterEqual(holding, q_a)
                self.assertEqual((reader.wait(), self.told(writer).code), (0, 0))
                finished()
        self.assertEqual(waited, locked)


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

        led = self.of("LOCAL_TRUST")
        what = self.request("one")
        return self.whole(lambda: led.admission().admit(what, self.baseline), self.rows("LOCAL_TRUST"),
                          lambda: None, change)

    def static(self, change: _cuts.Change) -> list[str]:
        with tempfile.TemporaryDirectory() as folder:
            src = Path(folder) / "src"
            shutil.copytree(SRC, src, ignore=shutil.ignore_patterns("__pycache__"))
            (src / (change[0].replace(".", "/") + ".py")).write_text(changed(change), encoding="utf-8")
            return durable_problems(durable_calls(src, SHARED), ((line.site, line.calls) for line in DURABLE))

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

    def test_a_subcommand_in_a_variable(self) -> None:
        self.assertEqual(self.static(added("verb = 'update-ref'", "_git(repo, [verb, 'refs/heads/x', commit])")), [
            "ledger.append:move_ref: git ?: 1 in the source, 0 in the table"])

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
                os.link(aside, path)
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
        """One that is refused, one with nothing to do, and one whose cuts are not reached."""

        led = self.of("LOCAL_TRUST")
        store, over = led.home.high_water(led.name), []
        seen = store.get()

        def advance() -> None:
            if not over:
                store.advance(seen, qualification.HighWaterMark(1, seen.entry_digest), lambda: True)

        def refused() -> None:
            raise AdmissionHalted("no")

        for run, said in ((refused, "did not end well: AdmissionHalted: no"),
                          (lambda: None, "the rows reached are {} and not"),
                          (lambda: store.advance(seen, seen, lambda: True), "the rows reached are {} and not"),
                          (advance, "cut 0 of 5, .* was not reached: the run ended with 86 the end")):
            with self.subTest(said), self.assertRaisesRegex(AssertionError, said):
                self.sweep(run, {"A1": 2, "B2": 3} if run is advance else {}, lambda: over.append(1), lambda done: None)


class Table(unittest.TestCase):
    """The static check, on the source as it is."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.found = durable_calls(SRC, SHARED)

    def problems(self, table) -> list[str]:
        return durable_problems(self.found, ((line.site, line.calls) for line in table))

    def test_the_table_is_the_source(self) -> None:
        self.assertEqual(self.problems(DURABLE), [])

    def test_each_line_names_what_covers_it(self) -> None:
        for line in DURABLE:
            with self.subTest(line.site, row=line.row):
                module, _, name = line.where.rpartition(".")
                if line.where not in ("-", "H4b-2", "H4c"):
                    there = importlib.import_module(f"{__package__}.{module}") if module else sys.modules[__name__]
                    self.assertTrue(issubclass(getattr(there, name), unittest.TestCase))
                self.assertTrue(line.writes)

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
