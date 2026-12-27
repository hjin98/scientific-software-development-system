"""Phase H part H3b (plan §3.7, readings H3R9 to H3R13; C-RET, SD-369): local Git witnesses in production. The ledgers
have real bare repositories for witnesses; Admission is given no fixture map, and the reader is the program's own
``HomeAccess``. What a witness holds is read here by Git alone, without SSDS."""

from __future__ import annotations

import contextlib
import functools
import itertools
import json
import os
import re
import shutil
import subprocess
import unittest
from pathlib import Path
from unittest import mock

from ssds import cli
from ssds.admission import engine, genesis
from ssds.admission.engine import Admission, AdmissionHalted, EntryInvalid
from ssds.admission.genesis import AdmissionHome, GenesisRefused, admit_genesis, prepare_genesis
from ssds.admission.loss import misplaced
from ssds.cli import Composition, HomeAccess
from ssds.core.api.v1 import canonical_json
from ssds.interface.operations import qualified
from ssds.ledger.append import AppendFailed
from ssds.ledger.qualification import (RETIREMENT_FILE, GitWitness, StateRefused, WitnessModel, WitnessSpec, currentness,
                                       deployment, deployment_shown, lineage_witnesses)
from ssds.ledger.read import read_chain

from . import test_phase_h_h1b as h1b, test_phase_h_h1c as h1c, test_phase_h_h4a3 as h4a3
from . import test_shadow_genesis_script as script
from ._fixtures import GIT_ENV, sshsig
from .test_phase_h_h1b import QUORUMS, SHAPE, Killed, each

SSDS = "refs/ssds/witness/"


def raw(repo: Path, *args: str, data: bytes | None = None, check: bool = True) -> bytes:
    """Git on a store, without SSDS."""

    done = subprocess.run(["git", "--git-dir", str(repo), *args], input=data, capture_output=True, check=False, env=GIT_ENV)
    if check and done.returncode != 0:
        raise AssertionError(f"git {args}: {done.stderr.decode()}")
    return done.stdout


def bare(repo: Path) -> Path:
    raw(repo, "init", "--bare", "--quiet", "--template=")
    return repo


def refs(repo: Path) -> dict[str, str]:
    """Every ref of a store and what it names; none where there is no store."""

    if not (repo / "HEAD").is_file():
        return {}
    return dict(line.split()[::-1] for line in raw(repo, "show-ref", check=False).decode().splitlines())


def named(repo: Path, ledger: str) -> dict[str, str]:
    """The files kept for ``ledger`` in a store, each with its blob: the oldest of a name counts."""

    if SSDS + ledger not in refs(repo):
        return {}
    listed = raw(repo, "rev-list", "--objects", SSDS + ledger).decode().splitlines()
    return {name: oid for oid, _, name in (line.partition(" ") for line in listed) if name}


def kept(repo: Path, ledger: str) -> dict[str, bytes]:
    return {name: raw(repo, "cat-file", "blob", oid) for name, oid in named(repo, ledger).items()}


def rewrite(repo: Path, ledger: str, files: dict[str, bytes]) -> None:
    """Make ``files`` all that the store keeps for ``ledger``."""

    if not files:
        raw(repo, "update-ref", "-d", SSDS + ledger)
        return
    tree = b"".join(b"100644 blob " + raw(repo, "hash-object", "-w", "--stdin", data=data).strip() + b"\t" + name.encode()
                    + b"\n" for name, data in sorted(files.items()))
    made = raw(repo, "mktree", data=tree).decode().strip()
    raw(repo, "update-ref", SSDS + ledger, raw(repo, "commit-tree", made, "-m", "fixture").decode().strip())


class Stores(h1b.Ledger):
    """A ledger whose witnesses, in every class, are bare repositories."""

    witness = GitWitness

    def made(self, cls: str, folder: Path) -> str:
        if not (folder / "HEAD").exists():
            bare(folder)
        return "GIT"

    def admission(self, **kw) -> Admission:
        return Admission(self.home, self.name, self.case.trees, **kw)

    def access(self) -> HomeAccess:
        return HomeAccess(self.home, self.name)

    def empty(self, *ws: str) -> None:
        for w in ws:
            rewrite(self.at(w).root, self.name, {})

    def put(self, w: str, name: str, data: bytes) -> None:
        repo = self.at(w).root
        rewrite(repo, self.name, {**kept(repo, self.name), name: data})

    def drop(self, w: str, name: str) -> None:
        files = kept(self.at(w).root, self.name)
        del files[name]
        rewrite(self.at(w).root, self.name, files)

    def _bar(self, repo: Path) -> Path:
        """Make a store unreadable for SSDS, not for Git: a file that names another object store (H3R1)."""

        bar = repo / "objects" / "info" / "alternates"
        bar.parent.mkdir(exist_ok=True)
        bar.touch()
        found = GitWitness(repo)
        self.case.assertIsNone(found.read(self.name))
        self.case.assertEqual([why.file for why in found.unread], [bar], "the fault reached this very store")
        return bar

    def block(self, w: str) -> None:
        self._bar(self.at(w).root)

    @contextlib.contextmanager
    def unreadable(self):
        bars = [self._bar(repo) for repo in self.folders.values() if (repo / "HEAD").is_file()]
        self.case.assertTrue(bars)
        try:
            yield
        finally:
            for bar in bars:
                bar.unlink()

    def holders(self, position: int) -> list[str]:
        digest = self.chain().entries[position].digest
        name = f"{position:012d}-{digest.removeprefix('sha256:')}.json"
        return sorted(spec.id for spec, repo in self.folders.items() if (oid := named(repo, self.name).get(name))
                      and json.loads(raw(repo, "cat-file", "blob", oid)).get("entry_digest") == digest)

    def statements(self) -> list[str]:
        return sorted(spec.id for spec, repo in self.folders.items() if RETIREMENT_FILE in named(repo, self.name))


class OnStores:
    """The cases of ``test_phase_h_h1b`` again: the rules are about answers, not media, so every outcome is the same."""

    Ledger = Stores


class Retirement(OnStores, h1b.Retirement):
    pass


class Recognized(OnStores, h1b.Recognized):
    pass


class OneLook(OnStores, h1b.OneLook):
    #: one statement refuses in every class; that it does in HARDENED, ``Recognized`` and ``Retirement`` show
    classes = ("LOCAL_TRUST", "TEAM")
    #: a store that cannot be read gives no report, and that is what refuses (H3R6, H7R3)
    unread = AdmissionHalted

    @contextlib.contextmanager
    def shown_at(self, led, look: int | None, looks: list, failing: str = ""):
        """The genuine statement lies in the first store that this look reads, for as long as it reads it. After that the
        stores themselves cannot be read any more: from the next one on, or from the next look on."""

        ask, read, pinned = Admission._ask, GitWitness.read, engine.AdmissionHome.pinned
        genuine = canonical_json(self.signed(led).to_json())
        now = {"asked": 0, "turn": False, "shown": False, "after": False}

        def asked(admission, chain, witnesses, pin):
            witnesses = list(witnesses)
            if not witnesses:
                return ask(admission, chain, witnesses, pin)
            if now["after"] and failing == "look" and "bars" not in now:
                now["bars"] = blocked.enter_context(led.unreadable())
            now["turn"] = now["asked"] == look
            now["asked"] += 1
            found = ask(admission, chain, witnesses, pin)
            looks.append(self.written(led) if look is None else None)
            now["after"] = now["shown"]
            return found

        def checkpoints(witness, ledger_id):
            if not now["turn"] or not (witness.root / "HEAD").is_file():
                return read(witness, ledger_id)
            now["turn"], ref = False, SSDS + ledger_id
            before = refs(witness.root).get(ref)
            rewrite(witness.root, ledger_id, {**kept(witness.root, ledger_id), RETIREMENT_FILE: genuine})
            found = read(witness, ledger_id)
            self.assertEqual(canonical_json(witness.statement(ledger_id).to_json()), genuine, "it was read from the store")
            raw(witness.root, "update-ref", *(["-d", ref] if before is None else [ref, before]))
            now["shown"] = True
            if failing == "read":
                blocked.enter_context(led.unreadable())
            return found

        def pin(home, ledger_id):
            if failing == "pin" and now["after"]:
                raise StateRefused("unreadable")
            return pinned(home, ledger_id)

        with contextlib.ExitStack() as blocked, mock.patch.object(Admission, "_ask", asked), \
                mock.patch.object(GitWitness, "read", checkpoints), \
                mock.patch.object(engine.AdmissionHome, "pinned", pin):
            yield


class Interrupted(OnStores, h1b.Interrupted):
    pass


class Judged(OnStores, h1b.Judged):
    pass


class OpenChange(OnStores, h1b.OpenChange):
    pass


class ByWitness(OnStores, h1b.ByWitness):
    pass


# -- H3R9: where a new set may lie --------------------------------------------------------------------------------------


def branch(repo: Path, name: str = "refs/heads/main") -> None:
    empty = raw(repo, "mktree", data=b"").decode().strip()
    raw(repo, "update-ref", name, raw(repo, "commit-tree", empty, "-m", "pushed").decode().strip())


class Spoiled:
    """Ways to make a store that may be named into one that may not, each with what the refusal says. The store lies in a
    folder of its own."""

    def ways(self, ledger: str):
        def anew(store: Path) -> Path:
            shutil.rmtree(store)
            return store

        def packed(store: Path) -> None:
            branch(store)
            raw(store, "pack-refs", "--all", "--prune")
            self.assertEqual([p for p in (store / "refs" / "heads").rglob("*") if p.is_file()], [])

        def linked(store: Path) -> None:
            store.rename(store.with_name("moved"))
            store.symlink_to(store.with_name("moved"))

        def replica(store: Path) -> None:
            other = h1b.Ledger(self, "LOCAL_TRUST", f"r{len(list(self.home.root.rglob('*.git')))}")
            shutil.copytree(other.repository, anew(store))

        yield "a link", "absolute, resolved path", linked
        yield "inside another repository", "lies in the repository", lambda store: bare(store.parent)
        yield "a branch", "has the ref refs/heads/main", branch
        yield "a packed branch", "has the ref refs/heads/main", packed
        yield "a file that is no ref", "cannot list its refs", lambda store: (store / "refs" / "heads" / "main").touch()
        yield "a tag of SSDS's own namespace", "has the ref refs/ssds/other", lambda s: branch(s, "refs/ssds/other")
        yield "a replica", "has the ref refs/ssds/ledger/", replica
        yield "this ledger's", "already holds something", lambda s: rewrite(s, ledger, {"x": b"{}"})
        yield "an empty ref of this ledger", "already holds something", lambda s: branch(s, SSDS + ledger)
        yield "a plain folder", "does not answer", lambda s: anew(s).mkdir()
        yield "nothing", "absolute, resolved path", anew

    def store(self, name: str) -> Path:
        self._stores = getattr(self, "_stores", 0) + 1
        place = self.root / f"place{self._stores}" / name
        place.parent.mkdir()
        return bare(place)

    def named(self, cls: str, prefix: str = "g") -> dict:
        """A sound set of ``cls`` on new stores, each in a folder of its own."""

        n, q_a, r, f = SHAPE[cls]
        return {"class": cls, "N": n, "q_a": q_a, "r": r, "f": f, "witnesses": [
            {"id": f"{prefix}{i}", "kind": "GIT", "location": str(self.store(f"{prefix}{i}"))} for i in range(n)]}

    @staticmethod
    def moved(model: dict, **changes) -> dict:
        return {**model, "witnesses": [*model["witnesses"][:-1], {**model["witnesses"][-1], **changes}]}


def places(model: dict) -> dict[str, Path]:
    return {w["id"]: Path(w["location"]) for w in model["witnesses"]}


class GenesisFixture(Spoiled, h1b.Fixture):
    """A genesis of ``demo`` whose witnesses are named stores."""

    def begin(self, model: dict | None, home: AdmissionHome | None = None, **spec):
        """Prepared and signed."""

        if model is not None:
            spec = {"witnesses": model, "deployment_class": model["class"], **spec}
        prepared = prepare_genesis(self.spec(**spec), home or self.home, self.trees)
        self.assertTrue(prepared.valid, prepared.problems)
        return sshsig(self.private, prepared.message)

    def anew(self) -> None:
        """Another home, so another genesis."""

        self.home = AdmissionHome(self.root / f"home{len(list(self.root.iterdir()))}")

    def seen(self, model: dict) -> dict:
        """The refs of the ledger and of every store."""

        return {str(p): refs(p.resolve()) for p in (self.home.ledger_repository("demo"), *places(model).values())}

    @contextlib.contextmanager
    def refusing(self, model: dict, why: str, home: AdmissionHome | None = None):
        """Refused, and no ref changes; neither a pin nor a mark is kept."""

        before = self.seen(model)
        with self.assertRaisesRegex(GenesisRefused, why):
            yield
        self.assertEqual(self.seen(model), before)
        self.assertEqual(self.kept(home), (None, None))

    def kept(self, home: AdmissionHome | None = None) -> tuple:
        home = home or self.home
        mark, pin = home.high_water("demo").get(), home.pinned("demo")
        return mark and mark.position, pin and pin.digest

    def entry(self) -> str:
        chain = read_chain(self.home.ledger_repository("demo"), "demo")
        self.assertEqual((len(chain.entries), chain.halt), (1, None))
        return chain.entries[0].digest

    def holders(self, model: dict) -> list[str]:
        name = f"{0:012d}-{self.entry().removeprefix('sha256:')}.json"
        return [w for w, repo in places(model).items() if (repo / "HEAD").is_file() and list(kept(repo, "demo")) == [name]]

    def finished(self, model: dict, signature: str, holders: list[str], entry: str | None = None) -> None:
        """The command admits: the one entry, these holders, and a reader without the command's memory agrees."""

        admitted = admit_genesis(self.home, "demo", signature)
        self.assertEqual((admitted.qualification, admitted.entry_digest), ("QUALIFIED", self.entry()))
        if entry is not None:
            self.assertEqual(self.entry(), entry, "never a second entry")
        self.assertEqual(self.holders(model), holders)
        held = qualified(HomeAccess(self.home, "demo"))[-1]
        self.assertEqual((held.state, held.head, held.provisional), ("QUALIFIED", 0, None))
        self.assertEqual(self.kept()[0], 0)
        self.assertIsNotNone(self.kept()[1])

    def cut(self, signature: str, writes: int) -> None:
        """The command is killed after the entry and ``writes`` checkpoints."""

        real, done = genesis.write_checkpoint, []

        def write(*args):
            if len(done) == writes:
                raise Killed
            done.append(1)
            return real(*args)

        with mock.patch.object(genesis, "write_checkpoint", write), \
                mock.patch.object(genesis, "_settle_genesis", side_effect=Killed), self.assertRaises(Killed):
            admit_genesis(self.home, "demo", signature)
        self.assertEqual((len(done), self.kept()), (writes, (None, None)))


class NewSetOfAGenesis(GenesisFixture):
    def test_a_store_that_may_not_be_named(self) -> None:
        for name, why, spoil in self.ways("demo"):
            for when in ("before", "between"):
                with self.subTest(name, when=when):
                    self.anew()
                    model = self.named("TEAM")
                    store = places(model)["g1"]
                    if when == "before":
                        spoil(store)
                        before = self.seen(model)
                        prepared = prepare_genesis(self.spec(witnesses=model, deployment_class="TEAM"), self.home,
                                                   self.trees)
                        self.assertFalse(prepared.valid)
                        self.assertRegex("; ".join(prepared.problems), why)
                        self.assertEqual(self.seen(model), before)
                        self.assertFalse(self.home.admission_key("demo").exists())
                        continue
                    signature = self.begin(model)
                    spoil(store)
                    with self.refusing(model, why):
                        admit_genesis(self.home, "demo", signature)
                    self.assertFalse(self.home.ledger_repository("demo").exists())

    def test_a_set_that_names_one_store_twice_or_a_wrong_place(self) -> None:
        model = self.named("TEAM")
        first = places(model)["g0"]
        inside = bare(first / "inner")
        (self.root / "link").symlink_to(first)
        within = self.home.root / "store"
        for location, why in ((str(first), "identifier or the location of another|sound|one location"),
                              (str(self.root / "link"), "absolute, resolved path"),
                              (str(inside), "lies in the repository"), ("git:store", "absolute, resolved path"),
                              (str(within), "absolute, resolved path|lies in the SSDS home")):
            with self.subTest(location):
                prepared = prepare_genesis(self.spec(witnesses=self.moved(model, location=location),
                                                     deployment_class="TEAM"), self.home, self.trees)
                self.assertRegex("; ".join(prepared.problems), why)
        self.home.root.mkdir(exist_ok=True)
        spec = WitnessSpec("w", "GIT", str(bare(within)))
        self.assertIn("lies in the SSDS home", " ".join(misplaced(spec, (), self.home.root)))

    def test_one_store_under_two_names(self) -> None:
        """A mount shows one directory at two places: only the directory's identity tells, also of one whose folder in it is
        gone."""

        a, b = self.store("a"), self.store("b")
        real = os.path.samefile
        same = lambda x, y: real(x, y) or {str(x), str(y)} == {str(a), str(b)}  # noqa: E731
        for other in (b, b / "gone"):
            with self.subTest(other.name):
                one, other = WitnessSpec("a", "GIT", str(a)), WitnessSpec("b", "FILE", str(other))
                self.assertEqual(misplaced(one, [other], self.home.root), [])
                with mock.patch.object(os.path, "samefile", same):
                    self.assertRegex(" ".join(misplaced(one, [other], self.home.root)), "contains, or lies in, witness 'b'")

    def test_the_products_repository(self) -> None:
        """Bare; without any ref; and the common directory of a linked worktree. Each also put there after the signing."""

        def detached(repo: Path) -> Path:
            shutil.copytree(self.product / ".git", repo, dirs_exist_ok=True)
            raw(repo, "config", "core.bare", "true")
            raw(repo, "config", "--unset-all", "core.logallrefupdates", check=False)
            raw(repo, "update-ref", "--no-deref", "HEAD", self.baseline)
            for ref in refs(repo):
                raw(repo, "update-ref", "-d", ref)
            self.assertEqual((refs(repo), raw(repo, "rev-parse", "HEAD").decode().strip()), ({}, self.baseline))
            return repo

        def worktree(repo: Path) -> Path:
            tree = self.root / f"worktree-{repo.name}{len(list(self.root.iterdir()))}"
            raw(detached(repo), "worktree", "add", "--quiet", "--detach", str(tree), self.baseline)
            return tree

        for product in (detached, worktree):
            with self.subTest(product.__name__):
                self.anew()
                model = self.named("LOCAL_TRUST")
                store = places(model)["g0"]
                where = product(store)
                prepared = prepare_genesis(self.spec(witnesses=model, product_repository=where), self.home, self.trees)
                self.assertRegex("; ".join(prepared.problems), f"product's repository {store}")
            with self.subTest(product.__name__, when="between"):
                self.anew()
                model = self.named("LOCAL_TRUST")
                store, link = places(model)["g0"], self.root / f"product-{product.__name__}"
                link.symlink_to(self.product)
                signature = self.begin(model, product_repository=link)
                link.unlink()
                link.symlink_to(product(store))
                with self.refusing(model, f"product's repository {store}"):
                    admit_genesis(self.home, "demo", signature)
        self.anew()
        model = self.moved(self.named("LOCAL_TRUST"), location=str(self.product / ".git"))
        prepared = prepare_genesis(self.spec(witnesses=model), self.home, self.trees)
        self.assertRegex("; ".join(prepared.problems), f"lies in the repository at {self.product}")

    def test_a_product_that_git_cannot_examine(self) -> None:
        """The process that asks for its common directory does not end, or does not begin."""

        model, real = self.named("LOCAL_TRUST"), subprocess.run
        for why in (subprocess.TimeoutExpired("git", 60), OSError("no memory")):
            def run(argv, *args, why=why, **kw):
                if "--git-common-dir" in argv:
                    raise why
                return real(argv, *args, **kw)

            with self.subTest(str(why)):
                self.anew()
                with mock.patch.object(subprocess, "run", run):
                    prepared = prepare_genesis(self.spec(witnesses=model), self.home, self.trees)
                self.assertRegex("; ".join(prepared.problems), f"product's repository {self.product} cannot be .*: {why}")
                signature = self.begin(model)
                with mock.patch.object(subprocess, "run", run), self.refusing(model, "cannot be examined"):
                    admit_genesis(self.home, "demo", signature)


class NewSetOfARecovery(Spoiled, OnStores, h1c.Fixture):
    KINDS = ("WITNESS_SET_REDESIGNATION", "LEDGER_LOSS")

    def scene(self, kind: str, cls: str = "TEAM", made=Stores):
        led = made(self, cls, f"s{len(list(self.root.iterdir()))}")
        led.read()
        if kind == "LEDGER_LOSS":
            led.stray()
            led.forget_mark()
        return led

    def test_a_store_that_may_not_be_named(self) -> None:
        for kind in self.KINDS:
            for name, _, _ in self.ways("-"):
                with self.subTest(name, kind=kind):
                    led = self.scene(kind)
                    why, spoil = next((why, act) for other, why, act in self.ways(led.name) if other == name)
                    model = self.named("TEAM", "n")
                    prepared = self.prepared(led, kind, witnesses=model)
                    spoil(places(model)["n1"])
                    before = {str(p): refs(p.resolve()) for p in places(model).values()}
                    with self.unmoved(led, why, (EntryInvalid, AdmissionHalted)):
                        self.admitted(led, prepared)
                    with self.unmoved(led, why, EntryInvalid):
                        self.prepared(led, kind, witnesses=model)
                    self.assertEqual({str(p): refs(p.resolve()) for p in places(model).values()}, before)

    def test_at_the_old_set(self) -> None:
        """The same store, inside a witness of the old set, or around it; the old set of either kind."""

        for kind in self.KINDS:
            for made in (h1b.Ledger, Stores):
                with self.subTest(kind=kind, old=made.__name__):
                    led = self.scene(kind, "LOCAL_TRUST", made)
                    old = Path(led.model["witnesses"][0]["location"])
                    model = self.named("LOCAL_TRUST", "n")
                    for location, why in ((bare(old / "inner"), "contains, or lies in, witness|lies in the repository"),
                                          (old, "location of another witness"),
                                          (self.root, "contains, or lies in, witness")):
                        with self.unmoved(led, why, EntryInvalid):
                            self.prepared(led, kind, witnesses=self.moved(model, location=str(location)))

    def test_at_the_source(self) -> None:
        """A source may have no ref that tells what it is: its head is then named. A new witness at it, or a folder around
        it, is refused, also where the place that the operator named came to be that one after the preparation, or after the
        last trial; and where the replica is lost, so that a private view of the source is judged."""

        for lost, kind, when in itertools.product((False, True), ("GIT", "FILE"), ("prepared", "gate", "append")):
            with self.subTest(lost=lost, kind=kind, when=when):
                self.reaching_the_source(lost, kind, when)

    def reaching_the_source(self, lost: bool, kind: str, when: str) -> None:
        led = self.ledger("LOCAL_TRUST")
        _, y, _ = self.forked(led, ["a0"])
        root = self.root / f"{led.name}-places"
        (root / "around" / led.name).mkdir(parents=True)
        there, elsewhere, link = bare(root / "around" / "copy"), bare(root / "elsewhere"), root / "source"
        for copy in (there, elsewhere):
            shutil.copytree(led.repository / "objects", copy / "objects", dirs_exist_ok=True)
        model = {**led.model, "witnesses": [
            {"id": "n0", "kind": kind, "location": str(there if kind == "GIT" else there.parent)}]}
        if lost:
            led.admission = functools.partial(led.admission, readers=functools.partial(cli._readers, self.home.root))
            shutil.rmtree(led.repository)
        tried, trials = Admission._tried, []

        def move() -> None:
            link.unlink(missing_ok=True)
            link.symlink_to(there)

        def trial(admission, *args) -> None:
            tried(admission, *args)
            trials.append(1)
            if (len(trials), when) == (2, "append"):
                move()

        errors, why = (EntryInvalid, AdmissionHalted), f"'n0' .* in the source {there}"
        with self.assertRaisesRegex(errors, why) if lost else self.unmoved(led, why, errors), \
                mock.patch.object(Admission, "_tried", trial):
            if when == "prepared":
                move()
                self.prepared(led, "LEDGER_LOSS", link, y.commit, witnesses=model)
            else:
                link.symlink_to(elsewhere)
                prepared = self.prepared(led, "LEDGER_LOSS", link, y.commit, witnesses=model)
                if when == "gate":
                    move()
                self.admitted(led, prepared)
        self.assertEqual((refs(there), list((there.parent / led.name).iterdir())), ({}, []))
        self.assertEqual(len(trials), 2 * (when == "append"))

    def test_a_named_set_is_put_in_force(self) -> None:
        for kind in self.KINDS:
            for cls in SHAPE:
                with self.subTest(kind=kind, cls=cls):
                    led = self.scene(kind, cls)
                    model = self.named(cls, "n")
                    self.assertEqual(self.admitted(led, self.prepared(led, kind, witnesses=model)), 1)
                    digest = led.chain().entries[1].digest.removeprefix("sha256:")
                    for repo in places(model).values():
                        self.assertIn(f"{1:012d}-{digest}.json", named(repo, led.name))
                    self.works(led)


class InForce(OnStores, h1c.Fixture):
    @each()
    def test_a_branch_pushed_to_a_store(self, led) -> None:
        for repo in led.folders.values():
            branch(repo)
        self.works(led)
        self.assertEqual(led.holders(1), self.all(led))

    def test_two_ledgers_in_one_repository(self) -> None:
        led = self.ledger("TEAM", "one")
        spec = self.spec(witnesses=led.model, deployment_class="TEAM")
        prepared = prepare_genesis(spec, self.home, self.trees)
        self.assertEqual(prepared.problems, ())
        admit_genesis(self.home, "demo", sshsig(self.private, prepared.message))
        led.admit(led.retirement())
        self.assertEqual(led.state(), "RETIRED")
        other = Admission(self.home, "demo", self.trees)
        rec = led.register()
        self.assertEqual(other.admit_lifecycle(rec, sshsig(self.private, other.lifecycle_message(rec)), self.baseline), 1)
        held = qualified(HomeAccess(self.home, "demo"))[-1]
        self.assertEqual((held.state, held.head), ("QUALIFIED", 1))
        for repo in led.folders.values():
            self.assertEqual(set(refs(repo)), {SSDS + "one", SSDS + "demo"})
            self.assertIn(RETIREMENT_FILE, named(repo, "one"))
            self.assertEqual([n[:12] for n in sorted(named(repo, "demo"))], [f"{0:012d}", f"{1:012d}"])


# -- H3R11: a genesis ---------------------------------------------------------------------------------------------------


class Genesis(GenesisFixture):
    def test_every_class(self) -> None:
        for cls in SHAPE:
            with self.subTest(cls=cls):
                self.anew()
                model = self.named(cls)
                self.finished(model, self.begin(model), list(places(model)))
        self.anew()
        signature = self.begin(None)
        admit_genesis(self.home, "demo", signature)
        self.assertEqual([p.name[:12] for p in self.home.witness_directory("demo").iterdir()], [f"{0:012d}"])
        self.assertEqual(self.kept()[0], 0)

    def test_what_is_no_set_of_the_class(self) -> None:
        model = self.named("TEAM")
        for witnesses, cls, why in ((model, "HARDENED", "its class is TEAM"), (model, "LOCAL_TRUST", "its class is TEAM"),
                                    ({**model, "q_a": 1}, "TEAM", "witness model"), ({}, "TEAM", "witness model"),
                                    ([], "TEAM", "witness model"), ({**model, "more": 1}, "TEAM", "sound|more|witness")):
            with self.subTest(cls=cls, witnesses=str(witnesses)[:40]):
                prepared = prepare_genesis(self.spec(witnesses=witnesses, deployment_class=cls), self.home, self.trees)
                self.assertFalse(prepared.valid)
                self.assertRegex("; ".join(prepared.problems), why)
                self.assertFalse(self.home.workspace("demo").exists())

    def test_a_silent_witness_before_the_entry(self) -> None:
        for when in ("before", "between"):
            with self.subTest(when=when):
                self.anew()
                model = self.named("TEAM")
                signature = self.begin(model) if when == "between" else ""
                shutil.rmtree(places(model)["g2"])
                places(model)["g2"].mkdir()
                if when == "before":
                    prepared = prepare_genesis(self.spec(witnesses=model, deployment_class="TEAM"), self.home, self.trees)
                    self.assertRegex("; ".join(prepared.problems), "'g2' does not answer")
                else:
                    with self.refusing(model, "'g2' does not answer"):
                        admit_genesis(self.home, "demo", signature)

    def test_the_homes_own_folder_named_is_the_default(self) -> None:
        own = {"class": "LOCAL_TRUST", "N": 1, "q_a": 1, "r": 1, "f": 0, "witnesses": [
            {"id": "local-file", "kind": "FILE", "location": str(self.home.witness_root)}]}
        admit_genesis(self.home, "demo", self.begin(own))
        self.assertEqual(self.kept()[0], 0)


class OneHome(GenesisFixture):
    def test_a_copied_home(self) -> None:
        for named in (False, True):
            with self.subTest(named=named):
                self.anew()
                model = self.named("TEAM")
                signature = self.begin(model if named else None)
                copy = AdmissionHome(self.home.root.with_name(self.home.root.name + "-copy"))
                shutil.copytree(self.home.root, copy.root)
                with self.refusing(model, "prepared in another place", copy):
                    admit_genesis(copy, "demo", signature)
                self.assertFalse(copy.ledger_repository("demo").exists())
                self.assertFalse(list((self.home.witness_root).rglob("*.json")))
                admit_genesis(self.home, "demo", signature)

    def test_a_home_through_a_link(self) -> None:
        link = AdmissionHome(self.root / "link")
        link.root.symlink_to(self.home.root)
        self.home.root.mkdir()
        signature = self.begin(None, link)
        admit_genesis(self.home, "demo", signature)
        self.assertEqual(self.kept()[0], 0)

    def test_files_of_two_preparations(self) -> None:
        """The second one was cut before the last of its files."""

        self.begin(None)
        model, real = self.named("LOCAL_TRUST"), AdmissionHome.write_workspace

        def write(home, ledger_id, name, data):
            if name == "source.json":
                raise Killed
            return real(home, ledger_id, name, data)

        with mock.patch.object(AdmissionHome, "write_workspace", write), self.assertRaises(Killed):
            prepare_genesis(self.spec(witnesses=model), self.home, self.trees)
        proposal = json.loads((self.home.workspace("demo") / "proposal.json").read_bytes())
        self.assertEqual(proposal["fields"]["witnesses"], model)
        with self.refusing(model, "two preparations"):
            admit_genesis(self.home, "demo", sshsig(self.private, genesis.genesis_approval_message(proposal)))

    def test_a_home_that_is_no_text(self) -> None:
        """It is not the file of an earlier SSDS, which lacks the member."""

        signature, model = self.begin(None), self.named("LOCAL_TRUST")
        path = self.home.workspace("demo") / "source.json"
        source = json.loads(path.read_bytes())
        for value in (None, 1, [source["home"]]):
            with self.subTest(value=value):
                path.write_bytes(canonical_json({**source, "home": value}))
                with self.refusing(model, "changed after it was prepared"):
                    admit_genesis(self.home, "demo", signature)
                self.assertFalse(self.home.ledger_repository("demo").exists())

    def test_a_default_preparation_after_a_named_one(self) -> None:
        model = self.named("TEAM")
        self.begin(model)
        prepared = prepare_genesis(self.spec(), self.home, self.trees)
        said = "; ".join(prepared.problems)
        self.assertRegex(said, "was prepared here with a named witness set.*that set again, or use another ledger id")
        self.assertNotIn("medium", said)
        self.assertFalse(self.home.witness_root.exists())
        self.finished(model, self.begin(model), list(places(model)))

    def test_a_file_of_an_earlier_ssds(self) -> None:
        def aged(model, home=None) -> str:
            signature = self.begin(model, home)
            path = self.home.workspace("demo") / "source.json"
            source = json.loads(path.read_bytes())
            self.assertEqual(source.pop("home"), str(self.home.root.resolve()))
            path.write_bytes(canonical_json(source))
            return signature

        model = self.named("LOCAL_TRUST")
        signature = aged(model)
        with self.refusing(model, "prepared in another place"):
            admit_genesis(self.home, "demo", signature)
        self.anew()
        signature = aged(None)
        admit_genesis(self.home, "demo", signature)
        self.assertEqual(self.kept()[0], 0)
        self.anew()  # the member that every file has is asked of every file
        signature = aged(None)
        path = self.home.workspace("demo") / "source.json"
        source = json.loads(path.read_bytes())
        del source["baseline_commit"]
        path.write_bytes(canonical_json(source))
        with self.refusing(model, "two preparations"):
            admit_genesis(self.home, "demo", signature)


class Begun(GenesisFixture):
    """The entry is there: the command given again finishes that genesis, or changes nothing."""

    def begun(self, cls: str, writes: int = 0) -> tuple[dict, str, str]:
        self.anew()
        model = self.named(cls)
        signature = self.begin(model)
        self.cut(signature, writes)
        self.assertEqual(self.holders(model), list(places(model))[:writes])
        return model, signature, self.entry()

    def shut(self, repo: Path) -> Path:
        """A real ``update-ref`` for the ledger fails: somebody holds the ref's lock."""

        lock = repo / (SSDS + "demo.lock")
        lock.parent.mkdir(parents=True, exist_ok=True)
        lock.touch()
        return lock

    def test_after_every_number_of_checkpoints(self) -> None:
        for cls in SHAPE:
            for writes in range(SHAPE[cls][0] + 1):
                with self.subTest(cls=cls, writes=writes):
                    model, signature, entry = self.begun(cls, writes)
                    old = {w: refs(p) for w, p in list(places(model).items())[:writes]}
                    self.finished(model, signature, list(places(model)), entry)
                    self.assertEqual({w: refs(places(model)[w]) for w in old}, old, "a store that held it is not written")

    def test_an_empty_ref_of_this_ledger(self) -> None:
        """It holds nothing, so the checkpoint is written over it."""

        model, signature, entry = self.begun("TEAM", 1)
        branch(places(model)["g1"], SSDS + "demo")
        self.finished(model, signature, list(places(model)), entry)

    def test_a_named_folder_that_became_a_link(self) -> None:
        folder, other = self.root / "named" / "demo", self.root / "other"
        folder.mkdir(parents=True)
        other.mkdir()
        model = {"class": "LOCAL_TRUST", "N": 1, "q_a": 1, "r": 1, "f": 0, "witnesses": [
            {"id": "g0", "kind": "FILE", "location": str(folder.parent)}]}
        signature = self.begin(model)
        self.cut(signature, 0)
        folder.rmdir()
        folder.symlink_to(other)
        with self.refusing(model, "'g0' .* keeps this ledger's folder behind a link"):
            admit_genesis(self.home, "demo", signature)
        self.assertEqual(list(other.iterdir()), [])
        folder.unlink()
        folder.mkdir()
        self.assertEqual(admit_genesis(self.home, "demo", signature).qualification, "QUALIFIED")
        self.assertEqual([p.name[:12] for p in folder.iterdir()], [f"{0:012d}"])

    def test_with_a_silent_witness(self) -> None:
        for cls in QUORUMS:
            for writes in range(SHAPE[cls][1] + 1):
                with self.subTest(cls=cls, writes=writes):
                    model, signature, entry = self.begun(cls, writes)
                    shutil.rmtree(places(model)[f"g{SHAPE[cls][0] - 1}"])
                    self.finished(model, signature, list(places(model))[:-1], entry)

    def test_with_fewer_answers_than_r(self) -> None:
        for cls in SHAPE:
            n, q_a, r, _ = SHAPE[cls]
            with self.subTest(cls=cls):
                model, signature, entry = self.begun(cls, min(q_a, r - 1))
                for i in range(r - 1, n):
                    shutil.rmtree(places(model)[f"g{i}"])
                with self.refusing(model, f"{r - 1} of its witnesses answer, and {r} must"):
                    admit_genesis(self.home, "demo", signature)
                self.assertEqual(self.entry(), entry)

    def test_what_a_store_may_not_hold(self) -> None:
        """One witness lacks its copy, so there is something to write; another one shows what refuses."""

        def altered(repo: Path, change) -> None:
            rewrite(repo, "demo", change(dict(kept(repo, "demo"))))

        def spaced(files):
            ((name, data),) = files.items()
            self.assertNotEqual(json.dumps(json.loads(data), indent=1).encode(), data)
            return {name: json.dumps(json.loads(data), indent=1).encode()}

        def damaged(repo: Path) -> None:
            ((_, oid),) = named(repo, "demo").items()
            path = repo / "objects" / oid[:2] / oid[2:]
            path.chmod(0o600)
            path.write_bytes(b"damaged")

        other = f"{0:012d}-{'7' * 64}"
        cases = (("another checkpoint", lambda repo: altered(repo, lambda f: {f"{other}.json": b"{}"}), "holds"),
                 ("an extra checkpoint", lambda repo: altered(repo, lambda f: {**f, f"{other}.json": b"{}"}), "holds"),
                 ("a notice", lambda repo: altered(repo, lambda f: {**f, f"{other}.notice": b"{}"}), "holds"),
                 ("a statement", lambda repo: altered(repo, lambda f: {**f, RETIREMENT_FILE: b"{}"}), "holds"),
                 ("other bytes of it", lambda repo: altered(repo, spaced), "holds"),
                 ("a damaged object", damaged, "cannot be read"),
                 ("a branch", branch, "has the ref refs/heads/main"),
                 ("a place in another repository", lambda repo: bare(repo.parent), "lies in the repository"))
        for name, spoil, why in cases:
            with self.subTest(name):
                model, signature, entry = self.begun("TEAM", 2)
                spoil(places(model)["g1"])
                with self.refusing(model, why):
                    admit_genesis(self.home, "demo", signature)
                self.assertEqual(self.entry(), entry)

    def test_a_write_that_fails(self) -> None:
        with self.subTest("one holds, one cannot be written, one is silent"):
            model, signature, entry = self.begun("TEAM", 1)
            lock = self.shut(places(model)["g1"])
            silent = places(model)["g2"].rename(self.root / "away")
            with self.refusing(model, "not enough witnesses hold it yet.*'g1' does not hold it: .*'g2' does not answer.*"
                                      "repeat this command with the same signature"):
                admit_genesis(self.home, "demo", signature)
            self.assertEqual(self.holders(model), ["g0"])
            lock.unlink()
            silent.rename(places(model)["g2"])
            self.finished(model, signature, ["g0", "g1", "g2"], entry)
        for writes in ("first", "again"):
            with self.subTest("only the first one's write fails", command=writes):
                if writes == "again":
                    model, signature, entry = self.begun("TEAM", 0)
                else:
                    self.anew()
                    model, entry = self.named("TEAM"), None
                    signature = self.begin(model)
                self.shut(places(model)["g0"])
                self.finished(model, signature, ["g1", "g2"], entry)

    def test_a_start_leaves_it_to_the_command(self) -> None:
        for cls in QUORUMS:
            for writes in range(SHAPE[cls][1]):
                for silent in (False, True):
                    with self.subTest(cls=cls, writes=writes, silent=silent):
                        model, signature, entry = self.begun(cls, writes)
                        if silent:
                            shutil.rmtree(places(model)[f"g{SHAPE[cls][0] - 1}"])
                        before = self.seen(model)
                        with self.assertRaisesRegex(AdmissionHalted, "repeat the genesis command with the same signature"):
                            Admission(self.home, "demo", self.trees).held_head()
                        self.assertEqual((self.seen(model), self.kept()), (before, (None, None)))
        model, signature, entry = self.begun("TEAM", 1)
        rewrite(places(model)["g1"], "demo", {f"{0:012d}-{'7' * 64}.json": b"{}"})
        with self.assertRaises(AdmissionHalted) as why:  # one that holds anything else: no command is named
            Admission(self.home, "demo", self.trees).held_head()
        self.assertNotIn("repeat the genesis", str(why.exception))

    def test_a_start_at_a_genesis_that_was_admitted(self) -> None:
        """One witness was not written, and one lost its copy later: the genesis command refuses, a recovery does not."""

        self.anew()
        model = self.named("TEAM")
        signature = self.begin(model)
        lock = self.shut(places(model)["g0"])
        self.finished(model, signature, ["g1", "g2"])
        lock.unlink()
        rewrite(places(model)["g2"], "demo", {})
        with self.assertRaisesRegex(GenesisRefused, "already keeps a high-water mark"):
            admit_genesis(self.home, "demo", signature)
        with self.assertRaisesRegex(AdmissionHalted, "names a new set with `recover`") as why:
            Admission(self.home, "demo", self.trees).held_head()
        self.assertNotIn("genesis command", str(why.exception))
        admission, new = Admission(self.home, "demo", self.trees), self.named("TEAM", "n")
        prepared = admission.prepare_recovery("WITNESS_SET_REDESIGNATION", self.human(), witnesses=new)
        self.assertEqual(admission.admit_lifecycle(prepared.record, sshsig(self.private, prepared.message), None,
                                                   objects={} if prepared.scope is None else {"scope": prepared.scope}), 1)


# -- H3R13: writers, stages and locks -------------------------------------------------------------------------------------


class Writers(Spoiled, OnStores, h4a3.Fixture, h1c.Fixture):
    def test_an_ordinary_entry_that_one_witness_holds(self) -> None:
        for cls in QUORUMS:
            with self.subTest(cls=cls):
                led = self.ledger(cls)
                led.ordinary()
                led.hold(led.append(), "a0")
                self.assertEqual(led.holders(2), ["a0"])
                led.admission().held_head()
                self.assertEqual((led.holders(2), led.state(), led.read().head), (self.all(led), "QUALIFIED", 2))
        led = self.ledger("TEAM")
        led.ordinary()
        led.hold(led.append(), "a0")
        name = f"{1:012d}-{led.chain().entries[1].digest.removeprefix('sha256:')}.json"
        with self.between(lambda: [led.drop(w, name) for w in ("a1", "a2")]), self.assertRaises(AdmissionHalted):
            led.admission().held_head()
        self.assertEqual(led.holders(2), ["a0"])

    def test_a_change_cut_between_its_stages(self) -> None:
        for cls in SHAPE:
            with self.subTest(cls=cls):
                led = self.ledger(cls)
                led.read()
                n = SHAPE[cls][0]
                older = led.chain()
                rec = led.redesignation(led.witnesses(cls, "b"))
                self.kill(lambda: led.admit(rec), n)
                self.assertEqual(led.holders(1), self.all(led), "the old set first, and alone")
                for w in self.all(led):
                    files = named(led.at(w).root, led.name)
                    self.assertEqual([name.rsplit(".", 1)[1] for name in sorted(files) if name.startswith(f"{1:012d}")],
                                     ["json", "notice"])
                self.assertNotEqual(led.state(), "RETIRED")
                led.admission().held_head()
                self.assertEqual(led.holders(1), sorted(spec.id for spec in led.folders))
                self.assertEqual((led.read().state, led.read().head), ("QUALIFIED", 1))
                reports, statements = led.access().witness_reports(lineage_witnesses(older))
                self.assertFalse(currentness(older, reports, statements).current, "the old set's reader sees the notice")

    def test_a_store_that_cannot_be_written(self) -> None:
        """The gate finds out before the append, and removes no lock (H3R10)."""

        def locked(led, repo: Path) -> Path:
            lock = repo / (SSDS + led.name + ".lock")
            lock.parent.mkdir(parents=True, exist_ok=True)
            lock.touch()
            return lock

        def closed(folder: str):
            def close(led, repo: Path) -> Path:
                (repo / folder).mkdir(parents=True, exist_ok=True)
                (repo / folder).chmod(0o500)
                self.addCleanup((repo / folder).chmod, 0o700)
                return repo / folder
            return close

        for way, spoil in (("locked", locked), ("objects", closed("objects")), ("refs", closed("refs")),
                           ("the ref's folder", closed(SSDS))):
            for prefix in "ab":
                with self.subTest(way, prefix=prefix):
                    led = self.ledger("TEAM")
                    led.read()
                    rec = led.redesignation(led.witnesses("TEAM", "b"))
                    kept_there = [spoil(led, led.at(f"{prefix}{i}").root) for i in (1, 2)]
                    with self.unmoved(led, "would not be held|cannot be written|must hold"):
                        led.admit(rec)
                    self.assertTrue(all(path.exists() for path in kept_there))

    def test_a_way_that_cannot_be_looked_at(self) -> None:
        repo = self.store("w")
        self.assertTrue(engine._writable(GitWitness(repo), "demo"))
        way = repo / "refs" / "ssds"
        way.mkdir()
        way.chmod(0)
        self.addCleanup(way.chmod, 0o700)
        self.assertFalse(engine._writable(GitWitness(repo), "demo"))

    def test_no_new_stage_over_an_old_one_that_is_not_held(self) -> None:
        led = self.ledger("TEAM")
        led.read()
        rec, real = led.redesignation(led.witnesses("TEAM", "b")), engine.write_checkpoint

        def write(witness, checkpoint):
            if witness.root.name[-2:] in ("a1", "a2"):
                raise AppendFailed("the write fails here")
            return real(witness, checkpoint)

        with mock.patch.object(engine, "write_checkpoint", write), self.assertRaises(AdmissionHalted):
            led.admit(rec)
        self.assertEqual(led.holders(1), ["a0"])
        led.admission().held_head()
        self.assertEqual(led.holders(1), ["a0", "a1", "a2", "b0", "b1", "b2"])

    def test_a_resolution_cut_after_its_first_checkpoint(self) -> None:
        led = self.ledger("TEAM")
        led.read()
        led.stray("a0")
        self.assertEqual(led.state(), "ROLLBACK")
        rec = led.resolution()
        self.kill(lambda: led.admit(rec), 1)
        self.assertEqual(led.holders(1), ["a0"])
        led.admission().held_head()
        self.assertEqual((led.holders(1), led.state(), led.read().head), (self.all(led), "QUALIFIED", 1))

    @contextlib.contextmanager
    def open_files(self, out: list[set[str]]):
        """What each real ``update-ref`` child of a witness has open when Git begins."""

        real = subprocess.Popen

        def start(argv, *args, **kw):
            if argv[0] != "git" or "update-ref" not in argv or not any(SSDS in a for a in argv):
                return real(argv, *args, **kw)
            log = self.root / f"open{len(out)}"
            out.append(log)
            return real(["sh", "-c", f'for f in /proc/$$/fd/*; do readlink "$f"; done > {log}; exec "$@"', "sh", *argv],
                        *args, **kw)

        with mock.patch.object(subprocess, "Popen", start):
            yield
        out[:] = [set(log.read_text().splitlines()) for log in out]

    def test_the_child_that_moves_a_ref_keeps_the_locks(self) -> None:
        model = self.named("TEAM")
        prepared = prepare_genesis(self.spec(witnesses=model, deployment_class="TEAM"), self.home, self.trees)
        children: list = []
        with self.open_files(children):
            admit_genesis(self.home, "demo", sshsig(self.private, prepared.message))
        locks = {str(p) for p in self.home.root.rglob("*lock*") if p.is_file()}
        self.assertEqual(len(locks), 2, locks)
        self.assertEqual([locks & held for held in children], [locks] * 3)
        led = self.ledger("TEAM")
        led.read()
        writer = str(self.home.root / "state" / led.name / "writer.lock")
        for name, act, moves in (("an ordinary entry", led.ordinary, 3),
                                 ("a retirement and its statement", lambda: led.admit(led.retirement()), 6)):
            with self.subTest(name):
                children = []
                with self.open_files(children):
                    act()
                self.assertEqual([writer in held for held in children], [True] * moves)


# -- H3R12: what the views say --------------------------------------------------------------------------------------------


NOT_SHOWN = ("every witness is a path on this host, so SSDS cannot show another medium, separate administration or "
             "independent faults")
SIGN_ONLY = ("Sign only if each medium that belongs at these places is mounted now, and if these stores serve SSDS "
             "alone.")
PREMISE = {"LOCAL_TRUST": "the single witness is on another medium under the same user and is not rolled back together with "
                          "the replica",
           "TEAM": "witnesses under three administrative controls", "HARDENED": "one witness may be faulty"}


class Views(OnStores, h1c.Fixture):
    def said(self, cls: str) -> dict:
        n, q_a, r, f = SHAPE[cls]
        return {"class": cls, "N": n, "q_a": q_a, "r": r, "f": f, "premise": PREMISE[cls], "established": False,
                "reason": NOT_SHOWN}

    def views(self, led) -> list:
        done = self.command(led, "status")
        self.assertEqual(done.exit_code, 0, done.output)
        status = json.loads(done.stdout)
        with mock.patch.object(cli, "ssds_home", lambda: led.home.root):
            session = Composition(led.name, self.product).session().status()
            served = Composition(led.name, self.product).observe() if status["current_assertion"] is not None else None
        self.assertEqual(status["witness_set"], session["witness_set"])
        return [status["witness_set"], None if served is None else served["witness_set"]]

    @each()
    def test_the_set_at_the_qualified_head(self, led) -> None:
        said = self.said(led.cls)
        self.assertEqual(self.views(led), [said, said])
        other = "HARDENED" if led.cls == "TEAM" else "TEAM"
        rec = led.redesignation(led.witnesses(other, "b"))
        self.kill(lambda: led.admit(rec), 0)
        self.assertEqual((led.read().state, led.read().provisional), ("QUALIFIED", 1))
        self.assertEqual(self.views(led), [said, said], "a provisional change is not in force")
        led.admission().held_head()
        if led.read().head == 0:
            led.admission().distribute(led.chain().entries[1])
        self.assertEqual(self.views(led), [self.said(other)] * 2)

    def test_where_no_head_is_current(self) -> None:
        led = self.ledger("TEAM")
        led.silence("a0", "a1")
        held = led.read()
        self.assertFalse(held.current)
        self.assertIsNone(deployment_shown(led.chain(), held, led.home.root))
        done = self.command(led, "status")
        self.assertIsNone(json.loads(done.stdout)["witness_set"])

    def test_a_folder_in_the_home_and_a_log(self) -> None:
        def model(cls: str, kind: str, location: str) -> WitnessModel:
            n, q_a, r, f = SHAPE[cls]
            return WitnessModel.from_json({"class": cls, "N": n, "q_a": q_a, "r": r, "f": f, "witnesses": [
                {"id": f"w{i}", "kind": kind, "location": f"{location}{i}"} for i in range(n)]})

        said = deployment(model("LOCAL_TRUST", "FILE", str(self.home.root / "w")), self.home.root)
        self.assertEqual(said, {**self.said("LOCAL_TRUST"),
                                "reason": NOT_SHOWN + "; the witness 'w0' lies in the SSDS home"})
        said = deployment(model("LOCAL_TRUST", "FILE", str(self.root / "w")), self.home.root)
        self.assertEqual(said["reason"], NOT_SHOWN)
        said = deployment(model("LOCAL_TRUST", "FILE", "/no\0place"), self.home.root)
        self.assertEqual(said["reason"], NOT_SHOWN)
        said = deployment(model("TEAM", "LOG", "log:"), self.home.root)
        self.assertEqual((said["established"], said["reason"]),
                         (False, "this SSDS cannot reach the LOG witnesses ['w0', 'w1', 'w2']"))

    def test_the_summaries_a_signer_reads(self) -> None:
        led = self.ledger("TEAM")
        path = self.root / "set.json"
        path.write_text(json.dumps(led.witnesses("HARDENED", "b")))
        said = h1c.Commands.run_command(self, led, "recover", "WITNESS_SET_REDESIGNATION", "--actor", self.human(),
                                        "--witnesses", str(path))
        for cls in ("TEAM", "HARDENED"):
            self.assertIn(f"    {cls} supposes: {PREMISE[cls]}. This is not established: {NOT_SHOWN}", said)
        new = [f"    b{i} GIT {self.root / f'{led.name}-b{i}'}" for i in range(4)]
        self.assertIn("\n".join(["", *new, f"    {SIGN_ONLY}", ""]), said)
        self.assertEqual(said.count(SIGN_ONLY), 1, "the set in force is asked nothing")
        words = genesis.signing_conditions(self.home, "x", led.model)
        for part in (*(str(p) for w, p in led.folders.items() if w.id.startswith("a")), PREMISE["TEAM"],
                     "never used before", "mounted now", "serve SSDS alone"):
            self.assertIn(part, words)


    def test_the_summary_of_a_change_that_was_left(self) -> None:
        """The replica was put back to before an admitted change, whose set is named among the changes that were found."""

        led = self.ledger("TEAM")
        led.read()
        led.admit(led.redesignation(led.witnesses("HARDENED", "b")))
        led.rewind()
        said = h1c.Commands.run_command(self, led, "recover", "LEDGER_LOSS", "--actor", self.human()).splitlines()
        (at,) = [i for i, line in enumerate(said) if re.match(r"  1 sha256:[0-9a-f]{64} to b0, b1, b2, b3: ", line)]
        self.assertEqual(said[at + 1], f"    HARDENED supposes: {PREMISE['HARDENED']}. This is not established: {NOT_SHOWN}")


class Script(unittest.TestCase):
    """``shadow_genesis.py prepare --witnesses FILE``, to the report of the admitted ledger."""

    setUp, run_script = script.ShadowGenesisScript.setUp, script.ShadowGenesisScript.run_script

    def test_a_named_set(self) -> None:
        root = self.repo.parent
        stores = [root / f"g{i}" for i in range(3)]
        model = {"class": "TEAM", "N": 3, "q_a": 2, "r": 2, "f": 0, "witnesses": [
            {"id": store.name, "kind": "GIT", "location": str(store)} for store in stores]}
        (root / "set.json").write_text(json.dumps(model))
        prepare = ("prepare", "--public-key", str(self.public), "--witnesses", str(root / "set.json"))
        self.assertEqual(self.run_script(*prepare).returncode, 1, "the stores are not there, and SSDS makes none")
        self.assertFalse(any(store.exists() for store in stores))
        for store in stores:
            bare(store)
        prepared = self.run_script(*prepare)
        self.assertEqual(prepared.returncode, 0, prepared.stdout + prepared.stderr)
        for part in (*map(str, stores), f"TEAM supposes: {PREMISE['TEAM']}", "never used before", "is mounted now",
                     "serve SSDS alone"):
            self.assertIn(part, prepared.stdout)
        (root / "sig").write_text(sshsig(self.private, (self.home / "genesis/demo/approval-message.txt").read_bytes()))
        admitted = self.run_script("admit", "--signature", str(root / "sig"))
        self.assertEqual(admitted.returncode, 0, admitted.stdout + admitted.stderr)
        self.assertEqual([[n[:12] for n in named(store, "demo")] for store in stores], [[f"{0:012d}"]] * 3)
        self.assertEqual(self.run_script("derive").returncode, 0)
        report = json.loads((self.home / "genesis/demo/derivation.json").read_text())
        self.assertEqual(report["witness_set"], {**{k: v for k, v in model.items() if k != "witnesses"},
                                                 "premise": PREMISE["TEAM"], "established": False, "reason": NOT_SHOWN})
        (root / "set.json").write_text("{")
        refused = self.run_script(*prepare)
        self.assertEqual((refused.returncode, "cannot read the witness set" in refused.stderr), (1, True))
