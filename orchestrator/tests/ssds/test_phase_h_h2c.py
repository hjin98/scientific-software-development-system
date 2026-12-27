"""Phase H step H2c (plan reading HR31; findings C-H1/H2): a replica of the ledger that is lost or damaged is replaced from a
copy, or from its own part before the damage. Every claim is tested at the real owner, on fixture ledgers whose folders are
really damaged; expected values are the reading's."""

from __future__ import annotations

import contextlib
import functools
import hashlib
import json
import os
import shutil
import threading
import unittest
import zlib
from pathlib import Path
from unittest import mock

from typer.testing import CliRunner

from ssds import cli
from ssds.admission import engine, genesis as geneses
from ssds.admission.engine import AdmissionHalted, EntryInvalid, RetirementRefused, Source
from ssds.admission.genesis import AdmissionHome
from ssds.ledger import append, resources, restore
from ssds.ledger.append import HostKey, append_entry, create_ledger_repository, import_commits
from ssds.ledger.read import ChainRejected, ledger_head, ledger_ref, read_chain, with_id

from ._fixtures import approve, entry, genesis_record, git, sshsig
from .test_phase_h_h1b import Killed, Ledger, each
from .test_phase_h_h1c import LOSS, RESOLUTION
from .test_phase_h_h2k import Keys

MOVING_AWAY = "moves .* away: the replica is then a lost one"
NOWHERE = "1" * 40


def files(folder: Path) -> dict[str, bytes]:
    return {str(p.relative_to(folder)): p.read_bytes() for p in sorted(folder.rglob("*")) if p.is_file()}


class Fixture(Keys):
    def ledger(self, *args, **kw) -> Ledger:
        led = super().ledger(*args, **kw)
        led.admission = functools.partial(led.admission, readers=functools.partial(cli._readers, self.home.root))
        return led

    def grown(self, cls: str = "LOCAL_TRUST", n: int = 2):
        """A pinned ledger with ``n`` held entries, and a whole copy of it."""

        led = self.ledger(cls)
        entries = [self.grow(led) for _ in range(n)]
        led.read()
        return led, entries, self.clone(led)

    # -- damage

    def object(self, led: Ledger, oid: str) -> Path:
        return led.repository / "objects" / oid[:2] / oid[2:]

    def ref_file(self, led: Ledger) -> Path:
        return led.repository / ledger_ref(led.name)

    def damages(self, led: Ledger):
        """Each way a replica of three entries is lost or damaged, by name, with what stands for its ref then."""

        repository, first = led.repository, led.chain().entries[1]
        blob = git(repository, "rev-parse", f"{first.commit}:entry.json")

        def replaced(text: str) -> None:
            self.ref_file(led).write_text(text)

        def unauthenticated() -> None:
            last = led.chain().entries[-1]
            key = HostKey.generate()
            append_entry(repository, entry(led.name, last.position + 1, last.digest, key, lifecycle=led.register(),
                                           obs=self.baseline), key, last.commit)

        def foreign() -> None:
            shutil.rmtree(repository)
            key = HostKey.generate()
            body = genesis_record(key, self.public, self.root, self.baseline, ledger_id=led.name)
            create_ledger_repository(repository)
            import_commits(repository, self.product, [self.baseline])
            append_entry(repository, entry(led.name, 0, None, key, lifecycle=approve(with_id(body), self.private)), key,
                         None, referenced=[self.baseline])

        return {
            "folder missing": lambda: shutil.rmtree(repository),
            "folder empty": lambda: (shutil.rmtree(repository), repository.mkdir()),
            "no HEAD": lambda: (repository / "HEAD").unlink(),
            "ref deleted": lambda: self.ref_file(led).unlink(),
            "ref on a missing commit": lambda: replaced(NOWHERE + "\n"),
            "ref on a blob": lambda: replaced(blob + "\n"),
            "no commit id in the ref": lambda: replaced("nothing\n"),
            "older object missing": lambda: self.object(led, first.commit).unlink(),
            "older object broken": lambda: self.broken(self.object(led, blob)),
            "unauthenticated entry": unauthenticated,
            "foreign genesis": foreign}

    def broken(self, path: Path, data: bytes = b"\0" * 20) -> None:
        path.unlink()  # a clone shares the file
        path.write_bytes(data)

    def gap(self, led: Ledger, position: int = 1) -> None:
        self.object(led, led.chain().entries[position].commit).unlink()

    # -- what is there

    def everything(self, led: Ledger) -> dict[str, bytes]:
        """The home but its locks, and everything the witnesses hold."""

        return {str(folder / name): data for folder in (self.home.root, *led.folders.values()) if folder.is_dir()
                for name, data in files(folder).items() if not name.endswith(".lock")}

    @contextlib.contextmanager
    def refused(self, led: Ledger, *whys: str, never: str = "", error=AdmissionHalted):
        """What runs here is refused for all of ``whys`` and changes nothing."""

        before = self.everything(led)
        with self.assertRaises(error) as caught:
            yield caught
        for why in whys:
            self.assertRegex(str(caught.exception), why)
        if never:
            self.assertNotRegex(str(caught.exception), never)
        self.assertEqual(self.everything(led), before)

    def restored(self, led: Ledger, source: Source, tip: str, state: str = "QUALIFIED") -> dict:
        """Restored to ``tip``, with the old folder still there byte for byte; one ordinary request is admitted next."""

        old = files(led.repository) if led.repository.exists() else None
        report = led.admission().restore(source)
        self.assertEqual((led.ref, report["restored"]["commit"], report["state"]), (tip, tip, state))
        kept = report["damage"]["kept_as"]
        self.assertEqual(None if kept is None else files(Path(kept)), old)
        self.assertEqual([p.name for p in led.repository.parent.glob(f"{led.name}.git.*") if "lost" not in p.name], [])
        if state == "QUALIFIED":
            self.works(led)
        return report

    def lost(self, led: Ledger) -> None:
        shutil.rmtree(led.repository)


# -- restores -----------------------------------------------------------------------------------------------------------


class Restores(Fixture):
    def test_every_damage_from_a_whole_copy(self) -> None:
        for name in self.damages(self.grown()[0]):
            with self.subTest(damage=name):
                led, entries, source = self.grown()
                self.damages(led)[name]()
                report = self.restored(led, Source(source), entries[-1].commit)
                self.assertEqual((report["gained"], report["dropped"], report["damage"]["new_home"]), (3, [], False))

    @each()
    def test_the_replicas_own_part_before_the_damage(self, led: Ledger) -> None:
        """The newest entry was cut before any witness had it; its commit is broken, and the ref names it."""

        kept = self.grow(led)
        led.read()
        torn = led.append()
        self.broken(self.object(led, torn.commit))
        with self.refused(led, "names a FORK_RESOLUTION|not damaged|source"):
            led.admission().restore(Source(None, None))
        report = self.restored(led, Source(None, kept.commit), kept.commit)
        self.assertEqual((report["damage"]["ref"], report["damage"]["broken_objects"], report["damage"]["last"]),
                         (torn.commit, 1, None))

    def test_a_restore_without_a_source_over_a_whole_replica(self) -> None:
        led, entries, _ = self.grown()
        with self.refused(led, "is not damaged"):
            led.admission().restore(Source(None, entries[0].commit))

    @each("TEAM")
    def test_more_than_the_source_is_in_evidence(self, led: Ledger) -> None:
        self.grow(led)
        source = self.clone(led)
        self.grow(led)
        led.read()
        self.lost(led)
        with self.refused(led, "takes a LEDGER_LOSS"):
            led.admission().restore(Source(source))

    def test_a_ledger_that_once_recovered(self) -> None:
        """What the record abandoned lies on its second parent's side, or, for one appended in place, in the folder only."""

        led = self.ledger("TEAM")
        _, y, source = self.forked(led, ["a0"])
        self.recover(led, RESOLUTION, source)
        self.grow(led)
        led.read()
        whole = self.clone(led, "whole")
        self.gap(led)
        self.restored(led, Source(whole), git(whole, "rev-parse", ledger_ref(led.name)))

        led = self.ledger("TEAM")
        led.read()
        under = led.append()
        stray = led.append()
        led.hold(stray, "a0", "a1")
        led.rewind(2)
        led.admit(led.loss())
        led.read()
        whole = self.clone(led, "whole")
        self.assertNotEqual(git(whole, "rev-parse", ledger_ref(led.name)), under.commit)
        self.ref_file(led).unlink()
        self.restored(led, Source(whole), git(whole, "rev-parse", ledger_ref(led.name)))

    def test_a_key_entry_that_the_recovery_had_before_it(self) -> None:
        """It lies on the record's second parent's side: the source has it, so nothing is asked for again."""

        led = self.ledger("TEAM")
        second = self.registered(led)
        led.read()
        self.grow(led)
        source = self.clone(led)
        led.rewind()
        led.hold(led.append(self.key("COMPROMISED", second[1]), obs=self.baseline), "a0")
        self.recover(led, RESOLUTION, source)
        self.grow(led)
        led.read()
        whole = self.clone(led, "whole")
        self.gap(led)
        self.restored(led, Source(whole), git(whole, "rev-parse", ledger_ref(led.name)))

    def test_a_record_that_no_witness_holds_yet(self) -> None:
        """What it abandons lies on its second parent's side, and the restored ledger's next start completes it."""

        led = self.ledger("TEAM")
        _, _, source = self.forked(led, [])
        self.kill(lambda: self.recover(led, RESOLUTION, source), 0)
        whole, tip = self.clone(led, "whole"), led.ref
        self.gap(led)
        led.admission().restore(Source(whole))
        self.assertEqual((led.ref, led.read().head), (tip, 1))
        led.admission().held_head()
        self.assertEqual((led.state(), led.read().head), ("QUALIFIED", 2))
        self.works(led)

    def test_a_file_that_may_not_be_opened_is_no_loss(self) -> None:
        if os.geteuid() == 0:
            self.skipTest("root opens every file")
        led, entries, source = self.grown()
        path = self.object(led, entries[0].commit)
        for closed in (path, path.parent, led.repository.parent):
            if closed == led.repository.parent:
                self.gap(led)
            with self.subTest(closed=closed.name):
                mode = closed.stat().st_mode
                closed.chmod(0o300 if closed == led.repository.parent else 0)
                try:
                    with self.assertRaisesRegex(Exception, "[Pp]ermission denied"):
                        led.admission().restore(Source(source))
                finally:
                    closed.chmod(mode)
                self.assertEqual(led.ref, entries[-1].commit)

    def test_git_does_not_start(self) -> None:
        led, _, source = self.grown()
        admission = led.admission()
        with self.refused(led, never="lost or damaged"), mock.patch.dict(os.environ, PATH=str(self.root)):
            admission.restore(Source(source))

    def test_silent_witnesses_are_told_before_anything_is_written(self) -> None:
        led, entries, source = self.grown("TEAM")
        self.lost(led)
        led.silence("a1")
        told = []
        led.admission(tell=lambda shown: told.append((shown["silent"][0]["id"], led.repository.parent.is_dir()
                                                      and list(led.repository.parent.iterdir())))).restore(Source(source))
        self.assertEqual(told, [("a1", [])])
        self.assertEqual(led.ref, entries[-1].commit)

    def test_the_import_holds_the_writers_lock(self) -> None:
        led, _, source = self.grown()
        self.lost(led)
        real, held = append._git, []

        def run(repo, args, *rest, locks=(), **kw):
            if "fetch" in args:
                held.append([os.readlink(f"/proc/self/fd/{fd}") for fd in locks])
            return real(repo, args, *rest, locks=locks, **kw)

        with mock.patch.object(append, "_git", run):
            led.admission().restore(Source(source))
        self.assertEqual(held, [[str(self.home.root.resolve() / "state" / led.name / "writer.lock")]])

    def test_two_requests_at_once(self) -> None:
        led, entries, source = self.grown()
        self.gap(led)
        out: list = []

        def run() -> None:
            try:
                out.append(led.admission().restore(Source(source))["state"])
            except AdmissionHalted as why:
                out.append(str(why))

        threads = [threading.Thread(target=run) for _ in range(2)]
        [t.start() for t in threads], [t.join() for t in threads]
        self.assertEqual(sorted(o if o == "QUALIFIED" else "refused" for o in out), ["QUALIFIED", "refused"], out)
        self.assertRegex("".join(out), "holds no entry this replica lacks")
        self.assertEqual((led.ref, [p.name for p in led.repository.parent.glob("*.lost-*")]),
                         (entries[-1].commit, [f"{led.name}.git.lost-1"]))


# -- what the folder still holds ------------------------------------------------------------------------------------------


class Remains(Fixture):
    def above(self, led: Ledger, rec: dict | None = None, **changes) -> str:
        """One more signed entry on the chain, whatever it says; its digest."""

        last = led.chain().entries[-1]
        body = {**entry(led.name, last.position + 1, last.digest, led.key, lifecycle=rec or led.register(),
                        obs=self.baseline), **changes}
        return append_entry(led.repository, body, led.key, last.commit).digest

    def kinds(self, led: Ledger):
        return {"retirement": led.retirement(), "compromised": self.key("COMPROMISED", self.public),
                "change": led.changing(led.witnesses(led.cls, "b")), "ordinary": led.register()}

    def test_an_entry_above_a_gap(self) -> None:
        for kind in ("retirement", "compromised", "change", "ordinary"):
            for position in (None, 7, 1, "x"):
                with self.subTest(kind=kind, position=position):
                    led, _, source = self.grown()
                    rec = self.kinds(led)[kind]
                    digest = self.above(led, rec, **({} if position is None else {"position": position}))
                    self.gap(led)
                    with self.refused(led, digest, f'"{rec["kind"]}" at position {json.dumps(position or 3)}'.replace(
                            "?", "."), "cut short", MOVING_AWAY if kind != "retirement" else "it is retired",
                            never=MOVING_AWAY if kind == "retirement" else "retires the ledger"):
                        led.admission().restore(Source(source))
                    with self.refused(led, digest):
                        led.admission().prepare_recovery(LOSS, self.human(), Source(source))

    def test_the_key_of_a_key_entry_is_named(self) -> None:
        led, _, source = self.grown()
        self.above(led, self.key("COMPROMISED", self.public))
        self.gap(led)
        with self.refused(led, f'"COMPROMISED" of key "{self.human()}"'.replace("+", "[+]")):
            led.admission().restore(Source(source))

    def test_an_entry_of_a_newer_version(self) -> None:
        led, _, source = self.grown()
        digest = self.above(led, schema=99)
        self.gap(led)
        with self.refused(led, digest, "that SSDS must judge", never=MOVING_AWAY):
            led.admission().restore(Source(source))

    def test_the_last_whole_entry_is_named(self) -> None:
        """With a ref, and without one, where there are two ends. Going on from there would meet the same refusal."""

        led, entries, source = self.grown(n=3)
        self.above(led)
        self.gap(led, 3)
        with self.refused(led, f"its commit is {entries[1].commit}. A person who repairs", never="--head"):
            led.admission().restore(Source(source))
        other = self.ledger()
        self.grow(other)
        other.read()
        source = self.clone(other)
        first = other.append()
        other.rewind()
        second = other.append()
        self.ref_file(other).unlink()
        with self.refused(other, f"its commit is {first.commit}", f"its commit is {second.commit}", never="--head"):
            other.admission().restore(Source(source))

    def test_a_whole_end_that_holds_every_entry_is_a_way_on(self) -> None:
        """Named as ``--head``, and it is one; not over a retirement."""

        for rec, way in ((None, True), ("retirement", False)):
            with self.subTest(retired=not way):
                led, _, source = self.grown()
                self.above(led, self.kinds(led).get(rec))
                tip = led.ref
                self.unref(led)
                if way:
                    with self.refused(led, f"--head {tip}, without --from, continues from there"):
                        led.admission().restore(Source(source))
                    self.restored(led, Source(None, tip), tip)
                else:
                    with self.refused(led, f"its commit is {tip}", "it is retired", never="--head|go on from there"):
                        led.admission().restore(Source(source))

    def abandoned_unseen(self, *recs, missing: int = 0, last: dict | None = None):
        """A folder of the entries ``recs`` after genesis, the last held by one witness, with one commit ``missing``; and a
        copy that never had them, where a loss abandons that last one and the ledger went on."""

        led = self.ledger("TEAM")
        led.read()
        aside, folder, digests, commits = self.clone(led), led.repository.with_name("aside"), [], [led.ref]
        for n, rec in enumerate(recs):
            at = led.chain().entries[-1] if last is None or n + 1 < len(recs) else None
            changes = {"schema": 99} if rec == "newer" else last if at is None else {}
            body = {**entry(led.name, n + 1, digests[-1] if digests else led.chain().entries[0].digest, led.key,
                            lifecycle=led.register() if rec in (None, "newer") else rec, obs=self.baseline), **changes}
            made = append_entry(led.repository, body, led.key, led.ref)
            digests.append(made.digest), commits.append(made.commit)
        led.hold(made, "a0")
        led.repository.rename(folder)
        shutil.copytree(aside, led.repository)
        self.assertEqual(self.recover(led, LOSS), 1)
        head = led.ref
        self.grow(led)
        led.read()
        whole = self.clone(led, "whole")
        shutil.rmtree(led.repository)
        folder.rename(led.repository)
        self.object(led, commits[missing]).unlink()
        return led, whole, head, digests

    def test_what_an_abandoning_record_did_not_see(self) -> None:
        """A retirement, an entry of a newer version and one that revokes or replaces a key are asked for again; any other
        entry the record left behind is had."""

        led = self.ledger("TEAM")
        cases = {"retirement": led.retirement(), "newer": "newer", "compromised": self.key("COMPROMISED", self.public),
                 "rotated": self.revoking("ROTATE"), "ordinary": None}
        for name, rec in cases.items():
            with self.subTest(entry=name):
                led, whole, head, digests = self.abandoned_unseen(rec)
                if name == "ordinary":
                    self.restored(led, Source(whole), git(whole, "rev-parse", ledger_ref(led.name)))
                    continue
                for call in (lambda: led.admission().restore(Source(whole)),
                             lambda: self.prepared(led, LOSS, whole, head)):
                    with self.refused(led, digests[0], never=MOVING_AWAY if name in ("retirement", "newer") else ""):
                        call()

    def test_a_retirement_beneath_an_abandoned_head(self) -> None:
        led = self.ledger("TEAM")
        led, whole, _, digests = self.abandoned_unseen(None, led.retirement(), None, missing=1)
        with self.refused(led, digests[1], never=MOVING_AWAY):
            led.admission().restore(Source(whole))

    def test_a_parent_that_the_abandoned_head_does_not_name(self) -> None:
        """Its commit leads to an entry, and its ``prev`` names another: that entry was never abandoned."""

        led, whole, _, digests = self.abandoned_unseen(None, None, last={"prev": "sha256:" + "5" * 64})
        with self.refused(led, digests[0], never=digests[1]):
            led.admission().restore(Source(whole))

    def test_a_git_that_was_stopped_is_no_answer(self) -> None:
        led, entries, source = self.grown()
        self.gap(led)
        stopped = self.root / "stopped"
        stopped.mkdir()
        (stopped / "git").write_text('#!/bin/sh\ncase "$*" in *"cat-file -t "*|*objecttype*) kill -9 $$;; esac\n'
                                     f'exec {shutil.which("git")} "$@"\n')
        (stopped / "git").chmod(0o755)
        with mock.patch.dict(os.environ, PATH=f"{stopped}:{os.environ['PATH']}"):
            with self.refused(led, "git ended with -9"):
                led.admission().restore(Source(source))
            with self.refused(led, "git ended with -9", error=(AdmissionHalted, ChainRejected)):
                self.prepared(led, LOSS, source)
        self.restored(led, Source(source), entries[-1].commit)

    def test_an_older_source_with_the_ref_on_a_missing_commit(self) -> None:
        for kind in ("compromised", "retirement"):
            with self.subTest(kind=kind):
                led, _, source = self.grown(n=1)
                digest = self.above(led, self.kinds(led)[kind])
                self.object(led, self.above(led) and led.ref).unlink()
                with self.refused(led, digest, never=MOVING_AWAY if kind == "retirement" else "") as caught:
                    led.admission().restore(Source(source))
                self.assertEqual("moves" in str(caught.exception), kind == "compromised")

    def leftover(self, led: Ledger, rec: dict, packed: bool) -> str:
        """A signed entry that no ref and no checkpoint leads to."""

        tip = led.ref
        digest = self.above(led, rec)
        if packed:
            git(led.repository, "repack", "-a", "-d", "--quiet")
        led.move(tip)
        return digest

    def test_a_leftover_that_nothing_leads_to(self) -> None:
        for where in ("ref deleted", "missing commit", "product's commit"):
            for kind in ("retirement", "compromised", "ordinary"):
                for packed in (False, True):
                    with self.subTest(ref=where, kind=kind, packed=packed):
                        led, _, source = self.grown()
                        digest = self.leftover(led, self.kinds(led)[kind], packed)
                        self.unref(led, where)
                        with self.refused(led, digest, never=MOVING_AWAY if kind == "retirement" else "") as caught:
                            led.admission().restore(Source(source))
                        self.assertEqual("moves" in str(caught.exception), kind != "retirement")

    def unref(self, led: Ledger, where: str = "ref deleted") -> None:
        git(led.repository, "update-ref", "-d", ledger_ref(led.name))
        if where != "ref deleted":
            self.ref_file(led).parent.mkdir(parents=True, exist_ok=True)
            self.ref_file(led).write_text((NOWHERE if where == "missing commit" else self.baseline) + "\n")

    def test_a_leftover_is_not_asked_where_the_ref_is_whole(self) -> None:
        led, entries, source = self.grown()
        self.leftover(led, led.retirement(), False)
        self.gap(led)
        self.restored(led, Source(source), entries[-1].commit)

    def bad_object(self, led: Ledger, before: str, torn: bool = False) -> None:
        """A broken commit that Git lists before ``before``, of which nothing reads; or, ``torn``, one on each side of it
        of which the first part reads."""

        for after in (False, True) if torn else (False,):
            self.bad_commit(led, lambda oid: (oid > before) == after, torn)

    def bad_commit(self, led: Ledger, wanted, torn: bool) -> None:
        while True:
            body = b"tree %s\n\n%s" % (b"4" * 40, os.urandom(4000).hex().encode())
            whole = b"commit %d\0%s" % (len(body), body)
            oid = hashlib.sha1(whole).hexdigest()
            if wanted(oid):
                break
        path = self.object(led, oid)
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(zlib.compress(whole)[:1000] if torn else b"\0" * 20)

    def test_broken_objects_and_no_ref(self) -> None:
        led, entries, source = self.grown()
        self.bad_object(led, "f")
        self.unref(led)
        report = self.restored(led, Source(source), entries[-1].commit)
        self.assertEqual((report["damage"]["broken_objects"], report["damage"]["ref"]), (1, None))
        led, entries, source = self.grown()  # the product's own commit is there in any case
        self.unref(led)
        self.assertEqual(self.restored(led, Source(source), entries[-1].commit)["damage"]["broken_objects"], 0)

    def test_an_entry_listed_after_a_broken_object(self) -> None:
        for torn in (False, True):  # its first bytes read, and Git ends in the middle of it
            with self.subTest(torn=torn):
                led, _, source = self.grown()
                tip = led.ref
                digest = self.above(led)
                self.bad_object(led, led.ref, torn)
                led.move(tip)
                self.unref(led)
                with self.refused(led, digest):
                    led.admission().restore(Source(source))

    def test_a_pack_that_git_cannot_use(self) -> None:
        for case in ("no index", "damaged index", "index of another version", "cut short", "no pack"):
            with self.subTest(case=case):
                led, entries, source = self.grown()
                git(led.repository, "repack", "-a", "-d", "--quiet")
                self.unref(led)
                [pack] = (led.repository / "objects" / "pack").glob("*.pack")
                index, whole = pack.with_suffix(".idx"), pack.read_bytes()
                if case == "no index":
                    index.unlink()
                elif case == "damaged index":
                    self.broken(index, index.read_bytes()[:-30])
                elif case == "index of another version":
                    other = index.read_bytes()[:4] + b"\0\0\0\x63" + index.read_bytes()[8:-20]
                    self.broken(index, other + hashlib.sha1(other).digest())
                elif case == "cut short":
                    self.broken(pack, whole[:-40])
                else:
                    pack.unlink()
                with self.refused(led, pack.stem, "nobody has seen"):
                    led.admission().restore(Source(source))
                pack.unlink(missing_ok=True)
                pack.write_bytes(whole)
                index.unlink(missing_ok=True)
                git(pack.parent, "index-pack", pack.name)
                self.restored(led, Source(source), entries[-1].commit)

    def test_a_damaged_pack_is_told(self) -> None:
        """One byte makes a packed entry's commit another kind of object: Git notices nothing, and the person is told."""

        led, entries, source = self.grown()
        tip, digest = led.ref, self.above(led, led.retirement())
        above = led.ref
        git(led.repository, "repack", "-a", "-d", "--quiet")
        led.move(tip)
        self.unref(led)
        with self.refused(led, digest):
            led.admission().restore(Source(source))
        [pack] = (led.repository / "objects" / "pack").glob("*.pack")
        at = next(int(line.split()[4]) for line in git(pack.parent, "verify-pack", "-v", pack.name).splitlines()
                  if line.startswith(above))
        whole = bytearray(pack.read_bytes())
        self.assertEqual(whole[at] >> 4 & 7, 1, "a commit")
        whole[at] ^= 0x20
        self.broken(pack, bytes(whole))
        self.assertEqual(git(led.repository, "cat-file", "-t", above), "blob")
        report = self.restored(led, Source(source), entries[-1].commit)
        self.assertEqual(report["damage"]["broken_objects"], 1)

    def test_a_lost_folder_is_never_read(self) -> None:
        led, entries, source = self.grown()
        self.above(led, led.retirement())
        earlier = led.repository.with_name(f"{led.name}.git.lost-1")
        led.repository.rename(earlier)
        before = files(earlier)
        shutil.copytree(source, led.repository)
        self.unref(led)
        report = self.restored(led, Source(source), entries[-1].commit)
        self.assertEqual(Path(report["damage"]["kept_as"]).name, f"{led.name}.git.lost-2")
        self.assertEqual(files(earlier), before)


# -- which ledger, and whose key ------------------------------------------------------------------------------------------


class Homes(Fixture):
    def test_another_home(self) -> None:
        """A home that never held the ledger takes it up by the genesis that the operator names; there is no key there."""

        led, entries, source = self.grown()
        genesis = led.chain().entries[0].digest
        old, led.home = led.home, AdmissionHome(self.root / "new-home")
        led.repository = led.home.ledger_repository(led.name)
        with self.assertRaisesRegex(AdmissionHalted, "readable genesis.*--genesis"):
            led.admission().restore(Source(source))
        with self.assertRaisesRegex(AdmissionHalted, "does not begin with the genesis"):
            led.admission().restore(Source(source, genesis="sha256:" + "3" * 64))
        self.assertFalse(led.repository.parent.exists())
        report = led.admission().restore(Source(source, genesis=genesis))
        self.assertEqual((report["state"], report["damage"]["new_home"], led.home.pinned(led.name).digest),
                         ("QUALIFIED", True, genesis))
        with self.assertRaisesRegex(AdmissionHalted, "[Aa]dmission key"):
            led.ordinary()
        self.assertFalse(led.home.admission_key(led.name).exists(), "no key is made")
        shutil.copytree(old.admission_key(led.name).parent, led.home.admission_key(led.name).parent, dirs_exist_ok=True)
        self.works(led)

    def test_another_genesis_than_the_pinned_one(self) -> None:
        led, entries, source = self.grown()
        with self.refused(led, "begins with the genesis"):
            led.admission().restore(Source(source, genesis="sha256:" + "3" * 64))
        self.gap(led)
        with self.refused(led, "begins with the genesis"):
            led.admission().restore(Source(source, genesis="sha256:" + "3" * 64))
        other = self.ledger(name="other")
        shutil.rmtree(led.repository)
        copy = self.clone(other)
        git(copy, "update-ref", ledger_ref(led.name), other.ref)
        with self.refused(led, "genesis"):
            led.admission().restore(Source(copy))
        self.restored(led, Source(source, genesis=read_chain(source, led.name).entries[0].digest), entries[-1].commit)

    def test_a_record_needs_the_admission_key(self) -> None:
        led, _, source = self.grown(n=1)
        self.grow(led)
        led.read()
        self.lost(led)
        path = self.home.admission_key(led.name)
        key = path.read_bytes()
        path.unlink()
        with self.refused(led, "[Kk]ey"):
            led.admission().prepare_recovery(LOSS, self.human(), Source(source))
        self.assertFalse(path.exists())
        path.write_bytes(self.home.admission_key(self.ledger(name="other").name).read_bytes())
        path.chmod(0o600)
        with self.refused(led, "[Kk]ey"):
            led.admission().prepare_recovery(LOSS, self.human(), Source(source))
        path.write_bytes(key)
        led.admission().prepare_recovery(LOSS, self.human(), Source(source))


# -- records --------------------------------------------------------------------------------------------------------------


class Records(Fixture):
    def older(self, cls: str = "TEAM"):
        """A source that ends one held entry before the ledger."""

        led = self.ledger(cls)
        self.grow(led)
        led.read()
        source = self.clone(led)
        return led, source, self.grow(led)

    def settled(self, led: Ledger, position: int, after: str) -> None:
        chain, held = led.chain(), led.read()
        self.assertEqual((held.state, held.head, held.provisional), ("QUALIFIED", position, None))
        self.assertEqual(chain.entries[position].parents, (after,), "no second parent")
        self.works(led)

    @each()
    def test_a_loss_from_an_older_copy(self, led: Ledger) -> None:
        self.grow(led)
        led.read()
        source, tip = self.clone(led), led.ref
        gone = self.grow(led)
        led.read()
        self.lost(led)
        with self.refused(led, "takes a LEDGER_LOSS"):
            self.prepared(led, RESOLUTION, source)
        prepared = self.prepared(led, LOSS, source)
        abandoned = prepared.record["fields"]["abandoned"]
        self.assertEqual([(a["position"], a["digest"]) for a in abandoned], [(2, gone.digest)])
        report = json.loads(prepared.report)
        self.assertEqual((report["replica_head"], report["chosen_head"]["position"]), (None, 1))
        self.assertEqual(self.admitted(led, prepared), 2)
        self.settled(led, 2, tip)

    def test_a_loss_from_the_replicas_own_part(self) -> None:
        led, _, gone = self.older()
        led.read()
        before = led.chain().entries[1].commit
        self.broken(self.object(led, gone.commit))
        old = files(led.repository)
        self.assertEqual(self.recover(led, LOSS, None, before), 2)
        self.assertEqual(files(Path(self.last.damage["kept_as"])), old)
        self.settled(led, 2, before)

    def test_the_last_entry_read_is_in_the_report(self) -> None:
        """The ref names an entry that reads, and that the source has too; a witness shows more."""

        led, source, gone = self.older()
        led.rewind()
        self.gap(led, 0)
        self.object(led, gone.commit).unlink()
        prepared = self.prepared(led, LOSS, source)
        tip = read_chain(source, led.name).entries[-1]
        self.assertEqual(json.loads(prepared.report)["replica_head"], {"position": 1, "digest": tip.digest})
        self.assertEqual(prepared.showing["damage"]["ref"], tip.commit)

    def aside(self):
        """A source with ``y``, held by a quorum, and with the bytes of ``x``, which one witness holds; the replica gone."""

        led = self.ledger("TEAM")
        x, y, _ = self.forked(led, ["a0"], ["a1", "a2"])
        source = self.root / f"{led.name}-both.git"
        shutil.copytree(led.repository, source)
        led.forget_mark()
        self.lost(led)
        return led, x, y, Source(source, y.commit)

    def test_a_head_whose_bytes_only_the_source_keeps(self) -> None:
        """With them at hand it is proved never admitted; a crash would find it without, so it is a loss from the start."""

        led, x, y, source = self.aside()
        with self.refused(led, "takes a LEDGER_LOSS"):
            self.prepared(led, RESOLUTION, source.path, source.head)
        prepared = self.prepared(led, LOSS, source.path, source.head)
        self.assertEqual([(a["digest"], a["status"]) for a in prepared.record["fields"]["abandoned"]],
                         [(x.digest, "POSSIBLY_ADMITTED")])
        self.assertTrue(prepared.showing["damage"]["aside"])
        self.kill(lambda: self.admitted(led, prepared), 1)
        self.assertEqual((len(led.chain().entries), led.holders(2)), (3, ["a0"]))
        led.admission().held_head()
        self.settled(led, 2, y.commit)

    def test_a_head_that_revoked_the_approvers_key(self) -> None:
        """Its bytes lie in the source, off the source's own chain. They count as gone, and forbid the record all the same."""

        led = self.ledger("TEAM")
        led.read()
        y = self.grow(led, "a1", "a2")
        led.rewind()
        led.hold(led.append(self.key("COMPROMISED", self.public), obs=self.baseline), "a0")
        led.move(y.commit)
        source = self.root / "both.git"
        shutil.copytree(led.repository, source)
        led.forget_mark()
        self.lost(led)
        with self.refused(led, self.human().replace("+", "[+]"), error=(EntryInvalid, AdmissionHalted)):
            self.prepared(led, LOSS, source)

    def test_what_the_source_still_shows_forbids_it(self) -> None:
        """After ``--head`` it goes on with a retirement, a newer version, or an entry that revokes the approver's key: at
        the preparation, and at the gate where the source gained the entry meanwhile."""

        cases = {"retirement": (lambda led: led.append(led.retirement()), RetirementRefused, "retired"),
                 "newer": (lambda led: self.newer(led), AdmissionHalted, "a newer SSDS wrote"),
                 "compromised": (lambda led: led.append(self.key("COMPROMISED", self.public), obs=self.baseline),
                                 (EntryInvalid, AdmissionHalted), "compromised|not a human key in force|HR29")}
        for name, (more, error, why) in cases.items():
            for late in (False, True):
                with self.subTest(case=name, late=late):
                    led, source, _ = self.older("LOCAL_TRUST")
                    led.read()
                    head = git(source, "rev-parse", ledger_ref(led.name))
                    led.move(head)
                    more(led)
                    longer = self.clone(led, "longer")
                    self.lost(led)
                    prepared = self.prepared(led, LOSS, source, head) if late else None
                    if late:
                        shutil.rmtree(source), longer.rename(source)
                    with self.refused(led, why, error=error):
                        self.admitted(led, prepared) if late else self.prepared(led, LOSS, longer, head)

    def newer(self, led: Ledger):
        last = led.chain().entries[-1]
        body = {**entry(led.name, last.position + 1, last.digest, led.key, lifecycle=led.register(), obs=self.baseline),
                "schema": 99}
        return append_entry(led.repository, body, led.key, last.commit)

    def test_an_unheld_source_is_no_side_to_record_on(self) -> None:
        led, source, _ = self.older()
        led.move(git(source, "rev-parse", ledger_ref(led.name)))
        led.append()
        longer = self.clone(led, "longer")
        self.lost(led)
        with self.refused(led, "is not shown admitted.*--head"):
            self.prepared(led, LOSS, longer)

    def test_a_resolution(self) -> None:
        """What one witness shows is a change of the set that its new witnesses do not hold: its notice proves that it was
        never admitted, whatever is at hand. The gate's note is written with the names, and a start completes the record."""

        for written in (None, 0, 1):
            with self.subTest(checkpoints_before_the_kill=written):
                led = self.ledger("TEAM")
                self.grow(led)
                led.read()
                source, tip = self.clone(led), led.ref
                change = led.append(led.changing(led.witnesses("TEAM", "b")))
                led.hold(change, "a0")
                self.lost(led)
                prepared = self.prepared(led, RESOLUTION, source)
                self.assertEqual([a["digest"] for a in prepared.record["fields"]["abandoned"]], [change.digest])
                if written is None:
                    with mock.patch.object(engine, "replace_repository", side_effect=OSError("no")), \
                            self.assertRaisesRegex(AdmissionHalted, "is not replaced: no"):
                        self.admitted(led, prepared)
                    self.assertEqual((len(led.notes()), led.repository.exists()), (1, False))
                    self.admitted(led, prepared)
                else:
                    self.kill(lambda: self.admitted(led, prepared), written)
                    led.admission().held_head()
                self.assertEqual(len(led.notes()), 1)
                self.settled(led, 2, tip)

    def test_a_redesignation_follows_the_restore(self) -> None:
        """Nothing is abandoned, so it is a restore, with every witness silent too; the new set needs no source then."""

        led = self.ledger("TEAM")
        self.grow(led)
        led.read()
        kept, torn = led.ref, led.append()
        self.broken(self.object(led, torn.commit))
        led.silence("a0", "a1", "a2")
        fresh = led.witnesses("TEAM", "b")
        with self.refused(led, "that is a restore"):
            self.prepared(led, "WITNESS_SET_REDESIGNATION", None, kept, witnesses=fresh)
        self.restored(led, Source(None, kept), kept, "UNQUALIFIED")
        self.assertEqual(self.recover(led, "WITNESS_SET_REDESIGNATION", None, witnesses=fresh), 2)
        self.works(led)

    def test_the_mark_moves_meanwhile(self) -> None:
        """Everything is judged again, and the new repository made again for a record."""

        for kind in ("restore", "record"):
            with self.subTest(kind=kind):
                led, source, _ = self.older()
                led.read()
                if kind == "restore":
                    source = self.clone(led, "whole")
                tip, real, done = git(source, "rev-parse", ledger_ref(led.name)), engine.rebuild, []

                def rebuilt(*args, **kw):
                    done.append(1)
                    return real(*args, **kw)

                self.lost(led)
                prepared = self.prepared(led, LOSS, source) if kind == "record" else None
                seen = engine.Admission._moving

                def moving(admission, *args):
                    led.forget_mark()
                    return seen(admission, *args)

                with mock.patch.object(engine, "rebuild", rebuilt), mock.patch.object(engine.Admission, "_moving", moving):
                    if kind == "restore":
                        led.admission().restore(Source(source))
                        self.assertEqual((led.ref, len(done)), (tip, 1))
                    else:
                        with self.assertRaisesRegex(EntryInvalid, "report"):  # the mark is in the report that was signed
                            self.admitted(led, prepared)
                        self.assertFalse(led.repository.exists())

    def test_the_import_takes_its_disk_gate(self) -> None:
        led, source, _ = self.older()
        self.lost(led)
        real = resources.check_disk

        def full(home, estimate, what):
            if what == "the object import":
                raise resources.ResourceExhausted("full")
            return real(home, estimate, what)

        prepared = self.prepared(led, LOSS, source)
        with mock.patch.object(resources, "check_disk", full), self.refused(led, "full", error=resources.ResourceExhausted):
            self.admitted(led, prepared)

    def test_a_changed_folder_is_not_replaced(self) -> None:
        led, _, gone = self.older()
        led.read()
        before = led.chain().entries[1].commit
        self.broken(self.object(led, gone.commit))
        prepared = self.prepared(led, LOSS, None, before)
        real = engine.rebuild

        def rebuilt(*args, **kw):
            (led.repository / "description").write_text("x")
            return real(*args, **kw)

        with mock.patch.object(engine, "rebuild", rebuilt), self.assertRaisesRegex(AdmissionHalted, "changed while"):
            self.admitted(led, prepared)
        self.assertEqual([p.name for p in led.repository.parent.iterdir() if p.name.startswith(led.name)],
                         [led.repository.name])
        self.assertEqual(self.admitted(led, prepared), 2)
        self.settled(led, 2, before)


# -- crashes --------------------------------------------------------------------------------------------------------------


class Crashes(Fixture):
    """Killed before the first rename, after each, and after each step's sync."""

    STEPS = ("built", "ready", "moved", "placed")

    @contextlib.contextmanager
    def killed_at(self, led: Ledger, step: str, old: bool):
        real, done = os.rename, []
        last = {"built": 0, "ready": 1, "moved": 2 if old else 1, "placed": 3 if old else 2}[step]

        def rename(a, b):
            if len(done) == last:
                raise Killed
            real(a, b)
            done.append(1)
            if len(done) == last:
                raise Killed

        with mock.patch.object(restore.os, "rename", rename), self.assertRaises(Killed):
            yield

    def cases(self):
        for step in self.STEPS:
            for old in (True, False):
                for earlier in (False, True):
                    with self.subTest(killed=step, old_folder=old, earlier_lost=earlier):
                        yield step, old, earlier

    def damaged(self, old: bool, earlier: bool, n: int = 2):
        led, entries, source = self.grown("TEAM", n)
        if earlier:
            shutil.copytree(led.repository, led.repository.with_name(f"{led.name}.git.lost-1"))
        self.gap(led) if old else self.lost(led)
        return led, entries, source

    def found(self, led: Ledger, step: str, old: bool, before) -> None:
        """What a reader finds at each cut: the old folder, no chain, or the whole new one."""

        if step in ("built", "ready"):
            self.assertEqual(files(led.repository) if led.repository.exists() else None, before)
        elif step == "moved":
            self.assertEqual(led.repository.exists(), False)
            self.assertIsNone(ledger_head(led.repository, led.name))
        else:
            self.assertIsNone(led.chain().halt)

    def test_a_restore(self) -> None:
        for step, old, earlier in self.cases():
            led, entries, source = self.damaged(old, earlier)
            before = files(led.repository) if old else None
            with self.killed_at(led, step, old):
                led.admission().restore(Source(source))
            if not old and step == "ready":
                self.assertFalse(led.repository.exists())
            else:
                self.found(led, step, old, before)
            if step == "built" or step == "ready" and old:
                self.assertEqual(led.admission().restore(Source(source))["state"], "QUALIFIED")
            else:
                led.admission().held_head()
            self.assertEqual(led.ref, entries[-1].commit)
            self.assertEqual(sorted(p.name.partition(".git.")[2] for p in led.repository.parent.glob(f"{led.name}.git.*")),
                             [f"lost-{n + 1}" for n in range(earlier + old)])
            self.works(led)

    def test_a_record(self) -> None:
        for step, old, earlier in self.cases():
            led, _, source = self.grown("TEAM", 1)
            tip = led.ref
            self.grow(led)
            led.read()
            if earlier:
                shutil.copytree(led.repository, led.repository.with_name(f"{led.name}.git.lost-1"))
            if old:
                self.broken(self.object(led, led.ref))
            else:
                self.lost(led)
            prepared = self.prepared(led, LOSS, source)
            with self.killed_at(led, step, old):
                self.admitted(led, prepared)
            if step == "built" or step == "ready" and old:
                other = self.clone_from(source, led)  # the next request names another copy
                self.assertEqual(self.recover(led, LOSS, other), 2)
            else:
                led.admission().held_head()
            chain, held = led.chain(), led.read()
            self.assertEqual((held.state, held.head, held.provisional, chain.entries[2].parents),
                             ("QUALIFIED", 2, None, (tip,)))
            self.works(led)

    def clone_from(self, source: Path, led: Ledger) -> Path:
        to = self.root / f"{led.name}-another.git"
        git(self.root, "clone", "--quiet", "--mirror", str(source), str(to))
        return to

    def test_a_leftover_new_folder(self) -> None:
        """A kill leaves one, half made; the next request makes it afresh, and no link in its place is followed."""

        led, entries, source = self.damaged(True, False)
        new, elsewhere = led.repository.with_name(f"{led.name}.git.new"), self.root / "elsewhere"
        elsewhere.mkdir()
        (elsewhere / "kept").write_text("x")
        new.symlink_to(elsewhere)
        led.admission().restore(Source(source))
        self.assertEqual(((elsewhere / "kept").read_text(), led.ref), ("x", entries[-1].commit))
        self.gap(led)
        new.mkdir()
        (new / "HEAD").write_text("torn")
        self.assertEqual(led.admission().restore(Source(source))["state"], "QUALIFIED")
        self.assertFalse(new.exists())

    def test_a_reader_changes_nothing(self) -> None:
        led, _, source = self.damaged(True, False)
        with self.killed_at(led, "moved", True):
            led.admission().restore(Source(source))
        before = self.everything(led)
        self.assertNotEqual(led.state(), "QUALIFIED")
        self.assertEqual(self.everything(led), before)

    def test_a_genesis_finds_the_ledger(self) -> None:
        led, _, source = self.damaged(True, False)
        with self.killed_at(led, "moved", True):
            led.admission().restore(Source(source))
        ready = led.repository.with_name(f"{led.name}.git.ready")
        with self.home.writer(led.name):
            geneses._put_back(self.home, led.name)
        self.assertEqual((ready.exists(), led.repository.exists()), (False, True))
        ready.symlink_to(self.root)
        with self.assertRaisesRegex(AdmissionHalted, "left"):
            led.admission()

    def test_a_long_lived_admission_looks_again(self) -> None:
        led, entries, source = self.damaged(True, False)
        waiting = led.admission()
        with self.killed_at(led, "moved", True):
            led.admission().restore(Source(source))
        self.assertEqual(waiting.held_head().entries[-1].commit, entries[-1].commit)


# -- the commands -----------------------------------------------------------------------------------------------------------


class Commands(Fixture):
    def run_command(self, led: Ledger, *command: str, code: int = 0):
        with mock.patch.object(cli, "ssds_home", lambda: led.home.root):
            result = CliRunner().invoke(cli.app, ["admission", *map(str, command), "--ledger", led.name])
        self.assertEqual(result.exit_code, code, result.output + repr(result.exception))
        return result

    def test_a_restore_in_a_new_home(self) -> None:
        led, entries, source = self.grown()
        genesis = led.chain().entries[0].digest
        led.home = AdmissionHome(self.root / "new-home")
        led.repository = led.home.ledger_repository(led.name)
        self.assertIn("--genesis", self.run_command(led, "restore", "--from", source, code=1).stdout)
        result = self.run_command(led, "restore", "--from", source, "--genesis", genesis)
        report = json.loads(result.stdout)
        self.assertEqual((report["state"], report["replaced"], led.ref), ("QUALIFIED", None, entries[-1].commit))
        self.assertIn("The old home must not be used again", result.stderr)
        self.assertIn("witnesses that did not answer: none", result.stderr)
        self.assertIn("--from", self.run_command(led, "restore", code=1).stdout)

    def test_a_record(self) -> None:
        led, _, source = self.grown(n=1)
        self.grow(led)
        led.read()
        self.broken(self.object(led, led.ref))
        ref = led.ref
        said = self.run_command(led, "recover", LOSS, "--from", source, "--actor", self.human()).stdout
        for told in ("the replica is lost or damaged", f'its ledger ref: "{ref}"', "missing or broken: 1",
                     "its last entry that was read: none"):
            self.assertIn(told, said)
        directory = Path(said.split("prepared in ")[1].splitlines()[0])
        (directory / "request-message.txt.sig").write_text(
            sshsig(self.private, (directory / "request-message.txt").read_bytes()))
        result = self.run_command(led, "recover", "--admit", directory)
        report = json.loads(result.stdout)
        self.assertEqual((report["admitted"], report["position"], report["damage"]["ref"]), (LOSS, 2, ref))
        self.assertTrue(report["damage"]["kept_as"].endswith(".git.lost-1"))
        self.assertIn("the replica is lost or damaged", result.stderr)
        self.works(led)

    def test_a_source_that_may_be_an_abandoned_side(self) -> None:
        """The witness shows another entry where the source ends."""

        led = self.ledger()
        x, y, source = self.forked(led, ["a0"], ["a0"])
        led.forget_mark()
        self.lost(led)
        said = self.run_command(led, "recover", LOSS, "--from", source, "--actor", self.human()).stdout
        self.assertIn("This source may itself be a side that the ledger abandoned.", said)

    def test_a_home_that_has_none_is_told_the_genesis_each_time(self) -> None:
        led, _, source = self.grown(n=1)
        genesis = led.chain().entries[0].digest
        self.grow(led)
        self.lost(led)
        (self.home.root / "state" / led.name / "genesis.json").unlink()
        self.assertIn("--genesis", self.run_command(led, "recover", LOSS, "--from", source, "--actor", self.human(),
                                                    code=1).stdout)
        said = self.run_command(led, "recover", LOSS, "--from", source, "--actor", self.human(), "--genesis", genesis).stdout
        self.assertIn("The old home must not be used again", said)
        directory = Path(said.split("prepared in ")[1].splitlines()[0])
        (directory / "request-message.txt.sig").write_text(
            sshsig(self.private, (directory / "request-message.txt").read_bytes()))
        self.assertIn(f"--admit {directory} --genesis {genesis}", said)
        self.assertIn("from your own records, with --genesis", self.run_command(led, "recover", "--admit", directory,
                                                                               code=1).stdout)
        self.assertIsNone(led.home.pinned(led.name))
        self.run_command(led, "recover", "--admit", directory, "--genesis", genesis)
        self.assertEqual(led.home.pinned(led.name).digest, genesis)
        self.works(led)


for _case in (Fixture, Restores, Remains, Homes, Records, Crashes, Commands):  # only what is defined here is run here
    for _name in [n for n in dir(Keys) if n.startswith("test_")]:
        setattr(_case, _name, None)


if __name__ == "__main__":
    unittest.main()
