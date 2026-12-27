"""Phase H part H4a-3 (plan §3.8, reading H4R1; SD-432): a start completes this host's ordinary entry that some of its
witnesses hold, once the same answers without that entry's own checkpoints read ``QUALIFIED`` before it, asked at the
start and again just before the first new checkpoint. Every claim is tested at the real owner, on fixture ledgers;
expected values are the reading's and its table's."""

from __future__ import annotations

import contextlib
from dataclasses import replace
from unittest import mock

from ssds.admission import engine
from ssds.admission.engine import Admission, AdmissionHalted, EntryInvalid
from ssds.ledger.append import append_entry, write_checkpoint, write_retirement
from ssds.ledger.qualification import PinnedGenesis, currentness, lineage_witnesses
from ssds.ledger.read import entry_digest

from ._fixtures import commit, entry, git
from . import test_phase_h_h7a as h7a
from .test_phase_h_h1b import QUORUMS, SHAPE, Access, Ledger, each
from .test_phase_h_h1c import RESOLUTION
from .test_phase_h_h1d1 import Durable
from .test_phase_h_h1d2 import CHANGE, Homes


class Fixture(h7a.Keys, Homes):
    def verdict(self, led: Ledger) -> tuple[str, int | None, int | None]:
        """What a reader finds now; nothing is kept."""

        chain = led.chain()
        held = currentness(chain, *Access(led).witness_reports(lineage_witnesses(chain)),
                           led.home.high_water(led.name).get(), pin=led.home.pinned(led.name))
        return held.state, held.head, held.provisional

    def forget(self, led: Ledger, position: int, *ws: str) -> None:
        """Each of ``ws`` loses its checkpoint of the chain's entry at ``position``, and stays writable."""

        digest = led.chain().entries[position].digest[7:]
        for w in ws:
            (path,) = led.at(w).directory(led.name).glob(f"{position:012d}-{digest}.json")
            path.unlink()

    def halted(self, led: Ledger, state: str = "UNQUALIFIED", tried: bool = False) -> None:
        """A start halts on what the reader finds, and changes nothing. Its first question ends it, unless the
        completion is ``tried``."""

        found = self.verdict(led)
        self.assertEqual(found[0], state)
        with self.unmoved(led, f"^the ledger is {state} at {found[1]}, provisional {found[2]} "), \
                mock.patch.object(Admission, "distribute", autospec=True, side_effect=Admission.distribute) as asked:
            led.admission().held_head()
        self.assertEqual(asked.called, tried)

    def completed(self, led: Ledger, position: int, holders: list[str]) -> None:
        """One start: ``QUALIFIED`` at the entry, no new entry, no boundary."""

        ref = led.ref
        led.admission().held_head()
        self.assertEqual((self.verdict(led), led.ref, led.holders(position)),
                         (("QUALIFIED", position, None), ref, sorted(holders)))

    def partly(self, cls: str) -> Ledger:
        """Entry 1 admitted, entry 2 appended by the real gate and killed after its first checkpoint."""

        led = self.ledger(cls)
        led.ordinary()
        self.kill(lambda: led.ordinary(), 1)
        self.assertEqual((self.verdict(led), led.holders(2)), (("UNQUALIFIED", None, None), ["a0"]))
        return led

    @contextlib.contextmanager
    def between(self, act):
        """``act`` runs once, after the check under the writer's lock and before the look that precedes the write."""

        real, done = Admission.distribute, []

        def distribute(admission, *args, **more):
            if not done:
                done.append(admission._writing)
                act()
            return real(admission, *args, **more)

        with mock.patch.object(Admission, "distribute", distribute):
            yield
        self.assertEqual([type(lock) for lock in done], [int], "the start went that far, under the lock")


class Completed(Fixture):
    @each()
    def test_every_number_of_checkpoints(self, led: Ledger) -> None:
        """Killed after each number of them, or the other witnesses fail meanwhile and return."""

        n, q_a, *_ = SHAPE[led.cls]
        ids = self.ids(led, "a")
        for kind in ("request", "lifecycle"):
            for writes in range(n + 1):
                for way in ("killed", "failing"):
                    with self.subTest(kind=kind, writes=writes, way=way):
                        led = self.ledger(led.cls)
                        led.read()
                        if kind == "request":
                            what = self.request(f"{led.name}")
                            send = lambda: led.admission().admit(what, self.baseline)  # noqa: B023, E731
                        else:
                            what = led.register()
                            send = lambda: led.admit(what, obs=self.baseline)  # noqa: B023, E731
                        self.interrupted(led, send, writes, way)
                        self.assertEqual((len(led.chain().entries), led.holders(1)), (2, ids[:writes]))
                        self.assertEqual(self.verdict(led), ("QUALIFIED", 1, None) if writes >= q_a else
                                         ("UNQUALIFIED", None, None) if writes else ("QUALIFIED", 0, 1))
                        self.completed(led, 1, ids if writes < q_a else ids[:writes])
                        if kind == "request":
                            again = send()
                            self.assertEqual((again.decision, again.position, again.appended), ("ACCEPT", 1, False))
                        else:
                            with self.assertRaisesRegex(EntryInvalid, "already admitted"):
                                send()
                        self.assertEqual(len(led.chain().entries), 2)

    def interrupted(self, led: Ledger, send, writes: int, way: str) -> None:
        ids, q_a = self.ids(led, "a"), led.model["q_a"]
        if way == "killed":  # in place of the checkpoint after them, or of the mark
            with Durable(1 + writes)() as seen, self.assertRaises(h7a.Killed):
                send()
            self.assertEqual(seen.done, [("entry", ""), *(("checkpoint", w) for w in ids), ("mark", "")][: writes + 2])
            return
        real, done = engine.write_checkpoint, []

        def write(*args):
            if len(done) == writes:
                led.silence(*ids[writes:])
            done.append(1)
            return real(*args)

        with mock.patch.object(engine, "write_checkpoint", write), \
                contextlib.nullcontext() if writes >= q_a else self.assertRaisesRegex(AdmissionHalted, "not yet held"):
            send()
        led.answer(*ids[writes:])

    @each(*QUORUMS)
    def test_only_with_the_key(self, led: Ledger) -> None:
        """The halt says what the reader finds, and not what a start with the key would do."""

        led = self.partly(led.cls)
        with self.without(led):
            self.halted(led)
            for call in (lambda: led.admission().held_head(), led.ordinary):
                before = self.evidence(led), led.ref
                with self.assertRaisesRegex(AdmissionHalted, "^the ledger is UNQUALIFIED at None, ") as why:
                    call()
                self.assertNotIn("key", str(why.exception))
                self.assertEqual((self.evidence(led), led.ref), before)
        self.completed(led, 2, self.ids(led, "a"))

    @each(*QUORUMS)
    def test_a_verdict_is_judged_on_the_answers_that_gave_it(self, led: Ledger) -> None:
        led = self.partly(led.cls)
        admission, away = led.admission(), self.ids(led, "a")[led.model["r"] - 1:]
        led.silence(*away)
        chain = led.chain()
        held = admission.qualification(chain)
        led.answer(*away)
        later = admission.qualification(chain)
        self.assertEqual(held, later, "both are UNQUALIFIED")
        self.assertIsNone(admission._completable(chain, held))
        self.assertEqual(admission._completable(chain, later).position, 2)


class LeftToAPerson(Fixture):
    """Each ledger beside the same one without its last entry: a start halts at both and writes nothing."""

    def lost_after_its_admission(self, cls: str, last: bool) -> Ledger:
        """Entry 2 was admitted, and the mark is at it; every witness but ``a0`` was put back to entry 1."""

        led = self.ledger(cls)
        led.ordinary(), led.ordinary()
        self.assertEqual(led.read().head, 2)
        y = led.append() if last else None
        self.forget(led, 2, *self.ids(led, "a")[1:])
        if last:
            led.hold(y, "a0")
        return led

    def admitted_by_a_copy(self, cls: str, last: bool) -> Ledger:
        """A copy's entry was admitted by every witness but ``a0``; they are emptied since."""

        led = self.ledger(cls)
        led.read()
        other, ws = self.second(led), self.ids(led, "a")[1:]
        x = other.append()
        other.hold(x, *ws)
        self.assertEqual(self.verdict(other), ("QUALIFIED", 1, None))
        led.empty(*ws)
        if last:
            led.hold(led.append(), "a0")
        return led

    def too_few_answers(self, cls: str, last: bool) -> Ledger:
        led = self.ledger(cls)
        led.read()
        if last:
            led.hold(led.append(), "a0")
        led.back = self.ids(led, "a")[led.model["r"] - 1:]
        led.silence(*led.back)
        return led

    def held_too_thinly_beneath(self, cls: str, last: bool) -> Ledger:
        """Entry 1 is held by an admission quorum: one of it is silent, and a witness that lacks the entry answers."""

        led = self.ledger(cls)
        ids, q_a = self.ids(led, "a"), led.model["q_a"]
        self.grow(led, *ids[:q_a])
        self.assertEqual(led.read().head, 1)
        if last:
            led.hold(led.append(), "a0")
        led.back = [ids[q_a - 1]]
        led.silence(*led.back)
        return led

    def marked(self, cls: str, last: bool) -> Ledger:
        """The last entry was admitted here, and every witness but ``a0`` lost it."""

        led = self.ledger(cls)
        led.ordinary()
        self.assertEqual(led.read().head, 1)
        self.forget(led, 1, *self.ids(led, "a")[1:])
        if not last:
            self.forget(led, 1, "a0")
            led.rewind()
        return led

    @each(*QUORUMS)
    def test_a_witness_that_lost_what_it_held(self, led: Ledger) -> None:
        for make in (self.lost_after_its_admission, self.admitted_by_a_copy, self.marked):
            for last in (False, True):
                with self.subTest(make.__name__, last=last):
                    led = make(led.cls, last)
                    if last:
                        self.assertEqual(led.holders(len(led.chain().entries) - 1), ["a0"])
                    self.halted(led, "ROLLBACK" if make == self.marked and not last else "UNQUALIFIED")

    @each(*QUORUMS)
    def test_a_silent_witness_is_waited_for(self, led: Ledger) -> None:
        for make in (self.too_few_answers, self.held_too_thinly_beneath):
            for last in (False, True):
                with self.subTest(make.__name__, last=last):
                    led = make(led.cls, last)
                    self.halted(led)
                    led.answer(*led.back)
                    if last:
                        self.completed(led, len(led.chain().entries) - 1, self.ids(led, "a"))


class Guarded(Fixture):
    """The entry is held by ``a0`` alone, and nothing but the guard named stands against its completion."""

    @each(*QUORUMS)
    def test_a_conflicting_head(self, led: Ledger) -> None:
        led.read()
        led.stray("a1")
        led.hold(led.append(), "a0")
        self.halted(led, "FORK")

    @each(*QUORUMS)
    def test_another_hosts_entry(self, led: Ledger) -> None:
        led.hold(led.append(None, led.other), "a0")
        self.halted(led)

    @each(*QUORUMS)
    def test_an_entry_of_a_version_that_is_not_read(self, led: Ledger) -> None:
        last = led.chain().entries[-1]
        body = {**entry(led.name, 1, last.digest, led.key, kind="ABSORPTION", obs=self.baseline,
                        absorption={"fence": None}), "schema": 99}
        led.hold(append_entry(led.repository, body, led.key, last.commit), "a0")
        self.assertEqual(led.chain().unreadable, 1)
        self.halted(led)

    @each(*QUORUMS)
    def test_a_corrupt_entry(self, led: Ledger) -> None:
        """R116: an accepted admission whose ``obs`` is neither the expected head nor an equivalent publication."""

        made = []
        for text in ("A", "B"):
            git(self.product, "checkout", "--quiet", "--detach", self.baseline)
            (self.product / "guide.md").write_text(f"# Guide\n\n{text} {led.name}\n")
            made.append(commit(self.product, f"{text} {led.name}"))
        admission = {"request_id": "sha256:" + "c" * 64, "decision": "ACCEPT", "reasons": [],
                     "base_commit": self.baseline, "admitted_commit": made[0], "adopted_deltas": [],
                     "integrates": None, "refused": []}
        led.hold(led.append(kind="ADMISSION", admission=admission, obs=made[1]), "a0")
        plain = led.admission
        led.admission = lambda: plain(ancestry=lambda a, b: a == b)
        self.halted(led)
        with mock.patch.object(Admission, "_corrupt", return_value=False):
            self.completed(led, 1, self.ids(led, "a"))

    @each(*QUORUMS)
    def test_an_earlier_retirement(self, led: Ledger) -> None:
        led.hold(led.append(led.retirement()))
        led.hold(led.append(), "a0")
        self.halted(led)

    @each(*QUORUMS)
    def test_a_statement_at_one_witness(self, led: Ledger) -> None:
        led.hold(led.append(), "a0")
        write_retirement(led.at("a1"), self.signed(led))
        self.halted(led, "RETIRED")

    @each(*QUORUMS)
    def test_a_genesis(self, led: Ledger) -> None:
        self.forget(led, 0, *self.ids(led, "a")[1:])
        self.halted(led)


class BetweenTheLooks(Fixture):
    """What a witness loses or shows after the check under the lock, and before the look that precedes the write."""

    def stopped(self, led: Ledger, act, state: str) -> None:
        def then() -> None:
            act()
            self.now = self.evidence(led)

        with self.between(then), self.assertRaisesRegex(AdmissionHalted, f"^the ledger is {state} "):
            led.admission().held_head()
        self.assertEqual(self.evidence(led), self.now, "nothing was written")

    @each(*QUORUMS)
    def test_the_read_quorum_goes(self, led: Ledger) -> None:
        """A witness without the entry still answers, and could be written."""

        led = self.partly(led.cls)
        self.stopped(led, lambda: led.silence("a0", "a1"), "UNQUALIFIED")
        led.answer("a0", "a1")
        self.assertEqual(led.holders(2), ["a0"])
        self.completed(led, 2, self.ids(led, "a"))

    @each(*QUORUMS)
    def test_two_witnesses_lose_the_entry_beneath(self, led: Ledger) -> None:
        led = self.partly(led.cls)
        self.stopped(led, lambda: self.forget(led, 1, "a1", "a2"), "UNQUALIFIED")
        self.assertEqual(led.holders(2), ["a0"])

    @each(*QUORUMS)
    def test_a_competing_checkpoint_appears(self, led: Ledger) -> None:
        led = self.ledger(led.cls)
        led.ordinary()
        x = led.stray()  # no witness holds it yet
        self.forget_all(led, x)
        self.kill(lambda: led.ordinary(), 1)
        self.stopped(led, lambda: led.hold(x, "a1"), "FORK")
        self.assertEqual(led.holders(2), ["a0"])

    def forget_all(self, led: Ledger, x) -> None:
        for w in self.ids(led, "a"):
            for path in led.at(w).directory(led.name).glob(f"*{x.digest[7:]}.json"):
                path.unlink()

    @each(*QUORUMS)
    def test_a_statement_appears(self, led: Ledger) -> None:
        """At a witness of the set in force, and at one of an older set, which holds nothing of the entry."""

        for older in (False, True):
            with self.subTest(older=older):
                led = self.ledger(led.cls)
                led.admit(led.redesignation(led.witnesses(led.cls, "b"))) if older else led.ordinary()
                self.kill(lambda: led.ordinary(), 1)
                first = "b0" if older else "a0"
                self.assertEqual((self.verdict(led)[0], led.holders(2)), ("UNQUALIFIED", [first]))
                self.stopped(led, lambda: write_retirement(led.at("a1"), self.signed(led)), "RETIRED")
                self.assertEqual(led.holders(2), [first])

    @each(*QUORUMS)
    def test_the_look_is_judged_by_the_pin_it_was_made_with(self, led: Ledger) -> None:
        """While the witnesses are asked another genesis is pinned; the right pin is back before the look is judged."""

        led = self.partly(led.cls)
        path = led.home.root / "state" / led.name / "genesis.json"
        right, ask, genesis = path.read_bytes(), Admission._ask, led.chain().entries[0]
        signature = bytes(64)  # the same content, so the same keys and witnesses, under another digest
        wrong = PinnedGenesis.encode(replace(genesis, signature=signature,
                                             digest=entry_digest(genesis.entry_json, signature)))

        def asked(admission, *args):
            found = ask(admission, *args)
            path.write_bytes(right)
            return found

        with mock.patch.object(Admission, "_ask", asked):
            self.stopped(led, lambda: path.write_bytes(wrong), "UNQUALIFIED")
        self.assertEqual(led.holders(2), ["a0"])

    @each(*QUORUMS)
    def test_the_entry_is_admitted_meanwhile(self, led: Ledger) -> None:
        """It reads admitted at the second look: its holders stay what they are."""

        led = self.partly(led.cls)
        chain = led.chain()
        checkpoint, ws = led.admission()._checkpoint(chain, chain.entries[2]), self.ids(led, "a")[: led.model["q_a"]]
        with self.between(lambda: [write_checkpoint(led.at(w), checkpoint) for w in ws[1:]]):
            self.completed(led, 2, ws)


class Resolved(Fixture):
    """A copy at the same witnesses resolves over this home's interrupted entry (F-H-11; SD-400, SD-432)."""

    def copied(self, cls: str) -> tuple[Ledger, Ledger, object]:
        """This home, its last entry held by ``a0``; a copy without that entry; the resolution it prepared."""

        led = self.ledger(cls)
        led.ordinary()
        led.read()
        other = self.second(led)
        self.kill(lambda: led.ordinary(), 1)
        self.at_hand(other, led)
        prepared = self.prepared(other, RESOLUTION)
        self.assertEqual([a["digest"] for a in prepared.record["fields"]["abandoned"]], [led.chain().entries[2].digest])
        return led, other, prepared

    @each(*QUORUMS)
    def test_this_home_starts_before_its_gate(self, led: Ledger) -> None:
        led, other, prepared = self.copied(led.cls)
        self.completed(led, 2, self.ids(led, "a"))
        with self.unmoved(other, "a head not proved never admitted", EntryInvalid):
            self.admitted(other, prepared)
        self.assertEqual(self.current(led, other), {(2, led.chain().entries[2].digest)})

    def while_it_writes(self, cls: str, checkpoints: int, start) -> tuple[Ledger, Ledger]:
        """``start`` runs once this home, in place of the copy's checkpoint after so many; one version at each write."""

        led, other, prepared = self.copied(cls)
        real, done = engine.write_checkpoint, []

        def write(*args):
            done.append(1)
            if len(done) == checkpoints + 1:
                start(led)
            return real(*args)

        with self.watched(led, other), mock.patch.object(engine, "write_checkpoint", write):
            self.admitted(other, prepared)
        self.assertGreater(len(done), checkpoints)
        resolved = other.chain().entries[2]
        self.assertEqual((other.read().head, self.current(led, other)), (2, {(2, resolved.digest)}))
        self.assertEqual(self.verdict(led)[0], "FORK")
        return led, other

    @each(*QUORUMS)
    def test_it_starts_between_the_copys_last_look_and_its_first_checkpoint(self, led: Ledger) -> None:
        """The case M §32.2 discloses: both are admitted in turn, never both current."""

        ids = self.ids(led, "a")
        led, other = self.while_it_writes(led.cls, 0, lambda home: self.completed(home, 2, ids))
        self.assertEqual((led.holders(2), other.holders(2)), (ids, ids))
        self.halted(led, "FORK")

    @each(*QUORUMS)
    def test_it_starts_after_the_copys_first_checkpoint(self, led: Ledger) -> None:
        led, _ = self.while_it_writes(led.cls, 1, lambda home: self.halted(home, "FORK"))
        self.halted(led, "FORK")
        self.assertEqual(led.holders(2), ["a0"])


class Prepared(Fixture):
    def test_the_human_route_stays_open_where_no_start_completes(self) -> None:
        """Damaged files are under the entry's checkpoint name at ``a1`` and ``a2``. A start halts; a redesignation is
        prepared, and the gate admits it."""

        led = self.partly("TEAM")
        digest = led.chain().entries[2].digest[7:]
        for w in ("a1", "a2"):
            (led.at(w).directory(led.name) / f"{2:012d}-{digest}.json").write_bytes(b"{}")
        self.halted(led, tried=True)
        prepared = self.prepared(led, CHANGE, witnesses=led.witnesses("TEAM", "b"))
        self.assertEqual(self.admitted(led, prepared), 3)
        self.assertEqual((led.read().state, led.read().head), ("QUALIFIED", 3))
