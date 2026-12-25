"""Phase H part H2k (plan §3.4, HR29 *Keys*; finding S-27): a key that an entry left behind retires, replaces or calls
compromised approves no recovery record, wherever that entry is at hand. Every claim is tested at preparation and at the
gate, each alone, and beside an approver whom nothing left behind names; expected values are the reading's."""

from __future__ import annotations

import contextlib
import json
import re
from pathlib import Path
from unittest import mock

from typer.testing import CliRunner

from ssds import cli
from ssds.admission import engine
from ssds.admission.engine import EntryInvalid, Source
from ssds.ledger.read import human_key_id

from ._fixtures import human_key, record, sshsig
from .test_phase_h_h1b import SHAPE, Killed, Ledger, each
from .test_phase_h_h1c import LOSS, RESOLUTION
from .test_phase_h_h1d1 import Durable
from .test_phase_h_h1d2 import CHANGE, Homes

ACTIONS = ("RETIRE", "ROTATE", "COMPROMISED")


class Keys(Homes):
    """``human`` is the first approver, H1, whom genesis registers."""

    def pair(self) -> tuple[Path, str]:
        self._pairs = getattr(self, "_pairs", 0) + 1
        return human_key(self.root, f"human{self._pairs}")

    @contextlib.contextmanager
    def signing(self, pair: tuple[Path, str]):
        """Whoever has ``pair`` is the human who prepares and signs here."""

        first, (self.private, self.public) = (self.private, self.public), pair
        try:
            yield
        finally:
            self.private, self.public = first

    def key(self, action: str, public: str, **more) -> dict:
        return record("KEY_LIFECYCLE", target=None, actor=self.human(), fields={
            "action": action, "key": {"role": "HUMAN", "id": human_key_id(public), "public_key": public, **more}})

    def revoking(self, action: str, new: str | None = None) -> dict:
        """What takes H1 out of force; a rotation is to the ``new`` key, or to one nobody else names."""

        if action == "ROTATE":
            return self.key(action, new or self.pair()[1], retires=self.human())
        return self.key(action, self.public)

    def changed(self, led: Ledger, rec: dict, *ws: str):
        """The entry of a key's ``rec``, held by ``ws``."""

        appended = led.append(rec, obs=self.baseline)
        if ws:
            led.hold(appended, *ws)
        return appended

    def registered(self, led: Ledger) -> tuple[Path, str]:
        """Another approver, whom the shared part of every chain registers at 1."""

        second = self.pair()
        led.admit(self.key("REGISTER", second[1]), obs=self.baseline)
        return second

    def only_the_second(self, led: Ledger, kind: str, second: tuple[Path, str], revoked, source: Path | None = None,
                        head: str | None = None, **more) -> None:
        """The entry ``revoked`` stops H1 at preparation, and at the gate over a record that was prepared for another;
        ``second`` is admitted, and the ledger goes on."""

        led.read()
        why = re.escape(f"{self.human()}' may not approve this: the KEY_LIFECYCLE at {revoked.position} "
                        f"({revoked.digest})")
        with self.unmoved(led, why, EntryInvalid):
            self.prepared(led, kind, source, head, **more)
        with self.signing(second):
            prepared = self.prepared(led, kind, source, head, **more)
        follows, rec = prepared.showing["follows"], engine.with_id({**prepared.record, "actor": self.human()})
        message = engine.lifecycle_message(led.name, follows["position"] + 1, follows["digest"], rec)
        with self.unmoved(led, why, EntryInvalid):
            led.admission().admit_lifecycle(rec, sshsig(self.private, message), None, source=prepared.source,
                                            objects={} if prepared.scope is None else {"scope": prepared.scope})
        with self.signing(second):
            position = self.admitted(led, prepared)
        held = led.read()
        self.assertEqual((held.state, held.head, held.provisional), ("QUALIFIED", position, None))
        self.works(led)


class LeftBehind(Keys):
    """Each way an entry takes H1 out of force, on each chain that a record leaves behind."""

    def every(self, led: Ledger):
        for action in ACTIONS:
            with self.subTest(action):
                yield action, self.ledger(led.cls)

    @each()
    def test_in_what_a_trimmed_source_leaves_out(self, led: Ledger) -> None:
        for action, led in self.every(led):
            second = self.registered(led)
            kept = self.grow(led).commit
            revoked = self.changed(led, self.revoking(action), *self.all(led))
            led.read()
            source = self.clone(led)
            led.rewind(2)
            self.only_the_second(led, LOSS, second, revoked, source, kept)

    @each()
    def test_in_what_a_loss_in_place_abandons(self, led: Ledger) -> None:
        """Nobody holds the entry itself: it lies beneath the one head that the witnesses show."""

        for action, led in self.every(led):
            second = self.registered(led)
            revoked = self.changed(led, self.revoking(action))
            head = self.grow(led)
            led.read()
            led.rewind(2)
            with self.signing(second):
                self.assertEqual([a["digest"] for a in self.prepared(led, LOSS).showing["abandoned"]], [head.digest])
            self.only_the_second(led, LOSS, second, revoked)

    @each()
    def test_on_a_chain_that_only_a_witness_names(self, led: Ledger) -> None:
        """The source is a stolen copy that registered a key of its own, and the replica a shorter part of what all share.
        One witness holds the entry that revokes H1, whose commit the replica's repository has; or a quorum holds it, and
        only the source's repository has the commit."""

        cls = led.cls
        for action, where in ((a, w) for a in ACTIONS for w in ("replica", "source")):
            with self.subTest(action, where=where):
                led = self.ledger(cls)
                second, stolen = self.registered(led), self.pair()
                led.read()
                other = self.second(led)
                self.changed(led, self.key("REGISTER", stolen[1]), *self.all(led)[: led.model["q_a"]])
                source = self.clone(led)
                led.rewind()
                writer = led if where == "replica" else other
                revoked = self.changed(writer, self.revoking(action))
                led.hold(revoked, *self.all(led)[-1 if where == "replica" else -led.model["q_a"]:])
                writer.rewind()
                if where == "source":
                    engine.import_commits(source, other.repository, [revoked.commit])
                kind = LOSS if cls == "LOCAL_TRUST" or where == "source" else RESOLUTION
                led.read()
                with self.signing(stolen), self.unmoved(led, "not a human key in force on both sides", EntryInvalid):
                    self.prepared(led, kind, source)
                self.only_the_second(led, kind, second, revoked, source)

    @each()
    def test_on_the_side_that_a_dropped_record_had_left(self, led: Ledger) -> None:
        """Nobody holds the entry: only the second parent of the record that is stepped back from shows it."""

        for action, led in self.every(led):
            second = self.registered(led)
            led.read()
            y = self.grow(led)
            source = self.clone(led)
            led.rewind()
            revoked = self.changed(led, self.revoking(action))
            with self.signing(second):
                prepared = self.prepared(led, RESOLUTION, source)
                self.kill(lambda prepared=prepared, led=led: self.admitted(led, prepared), 0)
            other = self.second(led)
            other.rewind()
            other.hold(other.append())  # no start completes the record now
            self.only_the_second(led, LOSS, second, revoked, head=y.commit)

    @each()
    def test_past_an_entry_that_cannot_be_read(self, led: Ledger) -> None:
        """What is malformed says nothing and stops nobody; what follows it on the chain still counts."""

        whole = self.revoking("COMPROMISED")["fields"]
        malformed = (None, [], {**whole, "key": None}, {**whole, "key": [self.human()]}, {**whole, "action": ["RETIRE"]},
                     {**whole, "key": {**whole["key"], "id": [self.human()]}},
                     {"action": "ROTATE", "key": {"retires": {}}})
        second, shared = self.registered(led), led.ref
        for fields in malformed:
            led.append(engine.with_id({**self.revoking("COMPROMISED"), "fields": fields}), obs=self.baseline)
        self.assertEqual(led.chain().halt, 2)
        faulty, last = led.ref, led.append()
        led.move(shared)
        led.hold(last)
        self.prepared(led, LOSS)  # H1
        led.move(faulty)
        revoked = self.changed(led, self.revoking("COMPROMISED"))
        led.move(shared)
        led.hold(revoked)
        self.only_the_second(led, LOSS, second, revoked)

    @each("TEAM", "HARDENED")
    def test_above_a_change_of_set_that_is_stepped_back(self, led: Ledger) -> None:
        """A change of set stops before the new set holds it; the entry that revokes H1 lies above it, at one witness of
        that set. The change that steps back over both is not H1's to approve."""

        for action, led in self.every(led):
            second = self.registered(led)
            led.admit(led.redesignation(led.witnesses(led.cls, "b")))
            led.read()
            led.silence(*self.ids(led, "b"))
            change = self.prepared(led, CHANGE, witnesses=led.witnesses(led.cls, "c"))
            with Durable(1 + 2 * SHAPE[led.cls][0])(), self.assertRaises(Killed):
                self.admitted(led, change)
            genesis, *_, kept, _ = led.chain().entries
            led.silence(*self.ids(led, "a"))
            revoked = self.changed(led, self.revoking(action), "c0")
            led.rewind()
            self.only_the_second(led, CHANGE, second, revoked, head=kept.commit, lost=[genesis.digest],
                                 witnesses=led.witnesses(led.cls, "m"))


class NotCounted(Keys):
    @each()
    def test_two_sides_that_rotated_to_the_same_key(self, led: Ledger) -> None:
        """The rotation that is left behind registers the approver and retires another."""

        new = self.pair()
        led.read()
        y = self.changed(led, self.revoking("ROTATE", new[1]), *self.all(led))
        source = self.clone(led)
        led.rewind()
        led.append()
        x = self.changed(led, self.revoking("ROTATE", new[1]))
        self.assertNotEqual(x.digest, y.digest)
        with self.unmoved(led, "not a human key in force on both sides", EntryInvalid):
            self.prepared(led, RESOLUTION, source)
        with self.signing(new):
            self.continued(led, self.recover(led, RESOLUTION, source), y, x)
            self.works(led)

    @each()
    def test_an_entry_that_a_record_of_the_chain_already_abandons(self, led: Ledger) -> None:
        """A later entry over it comes up: the new loss names that one alone, and H1 approves it."""

        second = self.registered(led)
        revoked = self.changed(led, self.revoking("COMPROMISED"), *self.all(led))
        led.read()
        led.rewind()
        self.only_the_second(led, LOSS, second, revoked)
        tip = led.ref
        led.move(revoked.commit)
        later = self.grow(led)
        led.move(tip)
        prepared = self.prepared(led, LOSS)
        self.assertEqual([a["digest"] for a in prepared.showing["abandoned"]], [later.digest])
        self.admitted(led, prepared)
        self.works(led)


class Commands(Keys):
    def run_command(self, led: Ledger, *command: str, code: int = 0) -> str:
        with mock.patch.object(cli, "ssds_home", lambda: led.home.root):
            result = CliRunner().invoke(cli.app, ["admission", "recover", *map(str, command), "--ledger", led.name])
        self.assertEqual(result.exit_code, code, result.output + repr(result.exception))
        return result.output

    def test_each_approver(self) -> None:
        led = self.ledger()
        second, kept = self.registered(led), self.grow(led).commit
        revoked = self.changed(led, self.revoking("COMPROMISED"), *self.all(led))
        led.read()
        source = self.clone(led)
        led.rewind(2)
        asked = (LOSS, "--from", source, "--head", kept, "--actor")
        refused = self.run_command(led, *asked, self.human(), code=1)
        self.assertIn(f"the KEY_LIFECYCLE at 3 ({revoked.digest})", " ".join(refused.split()))
        out = self.run_command(led, *asked, human_key_id(second[1]))
        directory = Path(out.split("prepared in ")[1].splitlines()[0])
        (directory / "request-message.txt.sig").write_text(
            sshsig(second[0], (directory / "request-message.txt").read_bytes()))
        report = json.loads(self.run_command(led, "--admit", directory))
        self.assertEqual((report["admitted"], report["position"]), (LOSS, 3))
        self.works(led)
