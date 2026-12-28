"""Phase H part H2e (plan §3.4, HR34; Manual §23.8, §25.2; Q-H2-3 (a)): where no human key qualifies, one that was retired
or replaced approves a recovery all the same, if that lies past a fault or was proved never admitted, and if the human was
shown it. Preparation and admission run through the command, the refusals of a key at the gate over a record that is
otherwise the right one; expected values are the reading's, by hand."""

from __future__ import annotations

import contextlib
import copy
import json
import os
import shutil
from dataclasses import replace
from datetime import datetime
from pathlib import Path
from unittest import mock

from typer.testing import CliRunner

from ssds import cli
from ssds.admission import engine
from ssds.admission.engine import Admission, EntryInvalid, Source
from ssds.admission.loss import Reading
from ssds.dispatcher import home
from ssds.ledger.append import import_commits
from ssds.ledger.read import human_key_id, with_id

from ._fixtures import git, sshsig
from .test_phase_h_h1b import QUORUMS, SHAPE, Killed, Ledger, each
from . import test_phase_h_h2b as h2b
from .test_phase_h_h1c import LOSS, RESOLUTION
from .test_phase_h_h1d1 import Durable
from .test_phase_h_h1d2 import CHANGE
from .test_phase_h_h2b import KNOWN, NEVER, POSSIBLY, Halts, Moves

NOT_BOTH = "{!r} is not a human key in force on both sides (HR14)"
LEFT = ("{!r} may not approve this: the KEY_LIFECYCLE at {} ({}), which it would leave behind, retires or replaces that key "
        "or calls it compromised (HR29)")
UNAPPROVED = ("a lifecycle record needs its named human's verifying approval for this ledger, position and head, by a key in "
              "force on both sides (HR14)")
AGAIN = "The key {} was retired or replaced by entries that the preparation did not show: prepare the record again."
SENTENCE = ("No human key in force on both sides can approve this. The key {} is used although {} retired or replaced it. After "
            "this recovery it is in force again, for everything, until it is replaced. If it was replaced because someone else "
            "had it, do not sign. Replace it with the next entry.")


def places(*entries) -> list[dict]:
    return [{"position": e.position, "digest": e.digest} for e in entries]


class Approval(Halts):
    """``human`` is H1, whom genesis registers. What a refusal says is compared whole."""

    def run_command(self, led: Ledger, *command, code: int = 0) -> str:
        fixtures = contextlib.nullcontext() if led.cls == "LOCAL_TRUST" else mock.patch.object(
            cli.Composition, "admission", lambda composition: led.admission())  # GIT witnesses are reached by a fixture only
        with fixtures, mock.patch.object(cli, "ssds_home", lambda: led.home.root):
            result = CliRunner().invoke(cli.app, ["admission", "recover", *map(str, command), "--ledger", led.name])
        self.assertEqual(result.exit_code, code, result.output + repr(result.exception))
        return result.output

    def asked(self, kind: str, source=None, head: str | None = None) -> list:
        return [kind, "--actor", self.human(), *([] if source is None else ["--from", source]),
                *([] if head is None else ["--head", head])]

    def prepares(self, led: Ledger, kind: str, shown, **where) -> Path:
        """H1 prepares through the command, and is told of the entries ``shown``, each named; none for an ordinary one."""

        out = self.run_command(led, *self.asked(kind, **where))
        directory = Path(out.split("prepared in ")[1].splitlines()[0])
        listed = directory / "approver.json"
        self.assertEqual(json.loads(listed.read_bytes()) if listed.exists() else None, places(*shown) or None)
        lines = [line for line in out.splitlines() if line.startswith("No human key in force")]
        self.assertEqual(lines, [SENTENCE.format(self.human(), " and ".join(
            f"entry {e.position} {e.digest}" for e in shown))] if shown else [])
        self.assertIn(out.split("\nprepared in ")[0], (directory / "summary.txt").read_text())
        return directory

    def signs(self, directory: Path) -> Path:
        (directory / "request-message.txt.sig").write_text(
            sshsig(self.private, (directory / "request-message.txt").read_bytes()))
        return directory

    def admits(self, led: Ledger, directory: Path) -> int:
        return json.loads(self.run_command(led, "--admit", directory))["position"]

    def recovers(self, led: Ledger, kind: str, shown, **where) -> int:
        position = self.admits(led, self.signs(self.prepares(led, kind, shown, **where)))
        held = led.read()
        self.assertEqual((held.state, held.head, held.provisional), ("QUALIFIED", position, None))
        return position

    @contextlib.contextmanager
    def keeps(self, led: Ledger, said: str):
        """What runs here is refused in these very words, and nothing is appended, moved or written to a witness."""

        with self.unmoved(led, "", EntryInvalid) as caught:
            yield
        self.assertEqual(str(caught.exception), said)

    def not_prepared(self, led: Ledger, kind: str, problems: list[str], **where) -> None:
        """The key's refusal is all that stands against the record: the route is open."""

        out = self.run_command(led, *self.asked(kind, **where), code=1)
        self.assertEqual(json.loads(out), {"refused": f"the {kind} cannot be prepared: {problems}"})

    def signed(self, led: Ledger, kind: str, shown, source=None, head: str | None = None):
        """The record that would be right if H1 could sign it, with its signature: what it is does not hang on the key."""

        with mock.patch.object(Reading, "excused", lambda *_, **__: places(*shown) or [None]):
            prepared = self.prepared(led, kind, source, head)
        self.assertEqual(prepared.record["actor"], self.human())
        return prepared

    def gate(self, led: Ledger, prepared, excused):
        return led.admission().admit_lifecycle(
            prepared.record, sshsig(self.private, prepared.message), None, source=prepared.source, excused=excused,
            objects={} if prepared.scope is None else {"scope": prepared.scope})

    def refused(self, led: Ledger, kind: str, shown, left=None, both: bool = True, **where) -> None:
        """H1 may not approve, at preparation and at the gate, in today's words: ``left`` are the entries left behind that
        revoke the key, by default those ``shown``, and ``both`` says whether it is in force on both sides."""

        revoked = [LEFT.format(self.human(), e.position, e.digest) for e in (shown if left is None else left)]
        self.not_prepared(led, kind, ([] if both else [NOT_BOTH.format(self.human())]) + revoked, **where)
        prepared = self.signed(led, kind, shown, **where)
        with self.keeps(led, f"the lifecycle record cannot be admitted: {revoked}" if both else UNAPPROVED):
            self.gate(led, prepared, places(*shown))

    # -- the ledgers

    def whole(self, led: Ledger, last: int = 4) -> list:
        """Entries up to ``last``, held by all and read as current here."""

        missing = last + 1 - len(led.chain().entries)
        for _ in range(missing):
            appended = led.append()
        if missing:
            led.hold(appended)
            self.assertEqual(led.state(), "QUALIFIED")
        return led.chain().entries

    def faulty(self, led: Ledger, *records, last: int = 4):
        """5 faulty, then ordinary entries, and from 9 on ``records``; all of it held. What is kept is the entry at 4."""

        kept = self.whole(led, last)[-1]
        self.fault(led)
        for _ in range(3):
            led.append()
        revoked = [self.changed(led, rec) for rec in records]
        led.hold(revoked[-1])
        self.assertEqual((led.chain().halt, revoked[0].position), (last + 1, last + 5))
        return kept, revoked

    def goes_on_with_a_new_key(self, led: Ledger) -> None:
        """The key is in force again: it signs the next entry, which replaces it."""

        new = self.pair()
        led.admit(self.revoking("ROTATE", new[1]), obs=self.baseline)
        with self.signing(new):
            self.works(led)
        with self.assertRaises(EntryInvalid):
            led.ordinary()


class Fault(Approval):
    """HR34, the first case."""

    @each()
    def test_a_step_back(self, led: Ledger) -> None:
        kept, revoked = self.faulty(led, self.revoking("ROTATE"))
        self.assertEqual(self.recovers(led, LOSS, revoked, head=kept.commit), 5)
        self.goes_on_with_a_new_key(led)

    def test_retired_by_a_second_human_who_is_then_replaced(self) -> None:
        led = self.ledger()
        second = self.registered(led)
        by_second = {"actor": human_key_id(second[1])}
        rotated = self.key("ROTATE", self.pair()[1], retires=human_key_id(second[1]))
        kept, (retired, _) = self.faulty(led, with_id({**self.revoking("RETIRE"), **by_second}),
                                         with_id({**rotated, **by_second}))
        self.recovers(led, LOSS, [retired], head=kept.commit)
        self.goes_on_with_a_new_key(led)

    @each()
    def test_from_a_source_with_another_entry(self, led: Ledger) -> None:
        self.whole(led)
        y = self.grow(led)
        led.read()
        source = self.clone(led)
        led.rewind()
        led.forget_mark()
        _, revoked = self.faulty(led, self.revoking("ROTATE"))
        self.assertEqual(self.recovers(led, LOSS, revoked, source=source), 6)
        self.assertEqual(led.chain().entries[5].digest, y.digest)
        self.goes_on_with_a_new_key(led)

    @each()
    def test_the_key_was_not_in_force_before_the_fault(self, led: Ledger) -> None:
        """``x`` replaced H1 in what both sides have, or in the source alone. The replica retires ``x`` after a fault."""

        for shared in (True, False):
            with self.subTest(shared=shared):
                led, x = self.ledger(led.cls), self.pair()
                led.read()
                for replacing in (shared, not shared):
                    self.changed(led, self.revoking("ROTATE", x[1]) if replacing else led.register(), *self.all(led))
                led.read()
                source = self.clone(led)
                led.rewind()
                led.forget_mark()
                self.fault(led)
                with self.signing(x):
                    revoked = self.changed(led, self.revoking("RETIRE"))
                    if shared:
                        self.assertEqual(self.recovers(led, RESOLUTION, [revoked], source=source), 3)
                    else:
                        self.refused(led, RESOLUTION, [revoked], both=False, source=source)

    def test_several_entries(self) -> None:
        """All are named, by place, and each must lie past the fault."""

        led = self.ledger()
        kept, revoked = self.faulty(led, self.revoking("ROTATE"), self.revoking("RETIRE"))
        self.recovers(led, LOSS, revoked, head=kept.commit)

    @each()
    def test_another_human_key_is_in_force(self, led: Ledger) -> None:
        """Whether its owner is there to sign is not asked: no part of this sees them."""

        second = self.registered(led)
        kept, revoked = self.faulty(led, self.revoking("ROTATE"))
        self.refused(led, LOSS, revoked, head=kept.commit)
        with self.signing(second):
            self.recovers(led, LOSS, [], head=kept.commit)

    def test_an_entry_calls_it_compromised(self) -> None:
        """The entry itself, a later one, or one that only a record of the kept chain had left behind: at a witness, or
        with nothing that leads to it but that record's second parent. The same ledger without it: the first test's."""

        for where in ("itself", "later"):
            with self.subTest(where):
                led = self.ledger()
                compromised, rotated = self.revoking("COMPROMISED"), self.revoking("ROTATE")
                kept, revoked = self.faulty(led, *([compromised] if where == "itself" else [rotated, compromised]))
                self.refused(led, LOSS, revoked, head=kept.commit)
        for held, said in ((h, s) for h in (True, False) for s in ("COMPROMISED", None)):
            with self.subTest(held=held, said=said):
                led = self.ledger()
                second = self.registered(led)
                led.read()
                y = self.grow(led)
                source = self.clone(led)
                led.rewind()
                led.forget_mark()
                x = self.changed(led, self.revoking(said) if said else led.register(), *(["a0"] if held else []))
                with self.signing(second):
                    self.recover(led, LOSS if held else RESOLUTION, source)
                self.assertEqual([e.digest for e in led.chain().entries[2:3]], [y.digest])
                self.assertEqual(led.state(), "QUALIFIED")
                rotated = self.key("ROTATE", self.pair()[1], retires=human_key_id(second[1]))
                kept, revoked = self.faulty(led, self.revoking("ROTATE"), rotated)
                self.assertNotIn(x.digest, [e.digest for e in led.chain().entries])
                if said:
                    self.refused(led, LOSS, revoked[:1], head=kept.commit)
                else:
                    self.recovers(led, LOSS, revoked[:1], head=kept.commit)

    @each()
    def test_the_replacement_before_the_fault(self, led: Ledger) -> None:
        """On the side that is left behind; the loss is recorded in place."""

        for before in (True, False):
            with self.subTest(before=before):
                led = self.ledger(led.cls)
                self.whole(led, 1)
                revoked = None if not before else self.changed(led, self.revoking("ROTATE"))
                self.fault(led)
                revoked = revoked or self.changed(led, self.revoking("ROTATE"))
                led.hold(led.append())
                led.rewind(3)
                if before:
                    self.refused(led, LOSS, [revoked])
                else:
                    self.recovers(led, LOSS, [revoked])

    @each(*QUORUMS)
    def test_the_two_cases_are_not_mixed(self, led: Ledger) -> None:
        """One side without a fault, on which the replacement is proved never admitted, and one on which an admitted one
        follows a fault: each alone lets the key approve."""

        for sides in ("both", "never", "fault"):
            with self.subTest(sides):
                led = self.ledger(led.cls)
                kept, revoked = self.whole(led, 1)[-1], []
                if sides != "fault":
                    revoked.append(self.changed(led, self.revoking("ROTATE"), "a0"))
                    led.move(kept.commit)
                if sides != "never":
                    self.fault(led)
                    revoked.append(self.changed(led, self.revoking("ROTATE"), *self.all(led)[1:]))
                    led.move(kept.commit)
                kind = RESOLUTION if sides == "never" else LOSS
                statuses = {"both": [NEVER, KNOWN], "never": [NEVER], "fault": [KNOWN]}[sides]
                self.assertEqual([a["status"] for a in self.signed(led, kind, revoked).showing["abandoned"]
                                  if a["digest"] in {e.digest for e in revoked}], statuses)
                if sides == "both":
                    self.refused(led, kind, revoked)
                else:
                    self.recovers(led, kind, revoked)

    @each()
    def test_another_copy_of_the_faulty_entry(self, led: Ledger) -> None:
        """Only this home's copy of 5 is damaged. A witness leads to a copy that holds that very entry whole, or to one
        with another entry at 5; the loss is open in both, for the witnesses hold the replacement too."""

        for same in (True, False):
            with self.subTest(same=same):
                led = self.ledger(led.cls)
                kept = self.whole(led)[-1]
                if not same:
                    led.stray()
                five = led.append()
                if same:
                    led.hold(five)
                self.damaged(led, 5)
                self.assertNotEqual(led.chain().entries[5].commit, five.commit)
                revoked = self.changed(led, self.revoking("ROTATE"), *self.all(led))
                if same:
                    self.refused(led, LOSS, [revoked], head=kept.commit)
                else:
                    self.recovers(led, LOSS, [revoked], head=kept.commit)


class Unread(Approval):
    """H2b's ledger one of whose chains observes a tree that can be taken away, without that class's own tests."""

    observing, lose = h2b.Unchecked.observing, h2b.Unchecked.lose

    def ledger(self, cls: str = "LOCAL_TRUST", name: str | None = None) -> Ledger:
        led = super().ledger(cls, name)
        led.__class__ = h2b.Program
        return led


class Undecided(Unread):
    """R116's check of a chain at hand cannot decide, for a tree it needs is gone. While the tree is there, the check
    finds that chain corrupt at its first own entry: a fault that is established."""

    def test_another_copy_of_an_entry_that_is_damaged_here(self) -> None:
        for lost in (True, False):
            with self.subTest(lost=lost):
                led = self.ledger()
                kept = self.whole(led)[-1]
                last, tree = self.observing(led, led)
                led.hold(last)
                self.damaged(led, 5)
                revoked = self.changed(led, self.revoking("ROTATE"), *self.all(led))
                if lost:
                    self.lose(tree, led)
                    self.refused(led, LOSS, [revoked], head=kept.commit)
                else:
                    self.recovers(led, LOSS, [revoked], head=kept.commit)

    @each("TEAM")
    def test_a_further_chain_that_holds_the_replacement(self, led: Ledger) -> None:
        for status, lost in ((s, l) for s in (KNOWN, NEVER) for l in (True, False)):
            with self.subTest(status, lost=lost):
                led = self.ledger(led.cls)
                self.whole(led, 1)
                there = self.second(led)
                _, tree = self.observing(led, there)
                revoked = self.changed(there, self.revoking("ROTATE"), *(["a0"] if status == NEVER else self.all(led)))
                self.at_hand(led, there)
                kind = RESOLUTION if status == NEVER else LOSS
                self.assertEqual(self.named(self.signed(led, kind, [revoked])), {revoked.position: status})
                if lost:
                    self.lose(tree, led)
                    self.refused(led, kind, [revoked])
                else:
                    self.recovers(led, kind, [revoked])


class NoFault(Approval):
    """HR34, the second case."""

    @each(*QUORUMS)
    def test_one_witness_holds_the_replacement(self, led: Ledger) -> None:
        """In place, and where the replica ends at the replacement and the source is the other side."""

        for where in ("in place", "source"):
            with self.subTest(where):
                led = self.ledger(led.cls)
                led.read()
                y = self.grow(led, *self.all(led)[1:])
                source, tip = self.clone(led), led.rewind()
                led.forget_mark()
                revoked = self.changed(led, self.revoking("ROTATE"), "a0")
                if where == "in place":
                    led.move(tip)
                self.assertEqual(self.recovers(led, RESOLUTION, [revoked], source=source if where == "source" else None), 2)
                self.assertEqual(led.chain().entries[1].digest, y.digest)
                self.goes_on_with_a_new_key(led)

    @each(*QUORUMS)
    def test_it_is_or_may_have_been_admitted(self, led: Ledger) -> None:
        """The same, with witnesses that are silent, or that hold the replacement."""

        q_a, f = led.model["q_a"], led.model["f"]
        for status in (POSSIBLY, KNOWN, NEVER):
            with self.subTest(status):
                led = self.ledger(led.cls)
                led.read()
                ws = self.all(led)
                holders = ws[:q_a] if status == KNOWN else ws[:1]
                self.grow(led, *ws[len(holders):])
                tip = led.rewind()
                led.forget_mark()
                revoked = self.changed(led, self.revoking("ROTATE"), *holders)
                led.move(tip)
                if status == POSSIBLY:
                    led.silence(ws[-1])
                    self.assertGreaterEqual(1 + 1 + f, q_a, "§23.6 by hand: nothing proves that it never was")
                kind = RESOLUTION if status == NEVER else LOSS
                self.assertEqual(self.named(self.signed(led, kind, [revoked])), {1: status})
                if status == NEVER:
                    self.recovers(led, kind, [revoked])
                else:
                    self.refused(led, kind, [revoked])

    @each(*QUORUMS)
    def test_a_change_of_the_witnesses(self, led: Ledger) -> None:
        """The third kind of record. A change stopped before its new set held it, and one witness of that set has the
        replacement, above it (H2k's ledger, with no second human): both are stepped back from."""

        led.admit(led.redesignation(led.witnesses(led.cls, "b")))
        led.read()
        led.silence(*self.ids(led, "b"))
        change = self.prepared(led, CHANGE, witnesses=led.witnesses(led.cls, "c"))
        with Durable(1 + 2 * SHAPE[led.cls][0])(), self.assertRaises(Killed):
            self.admitted(led, change)
        genesis, *_, kept, _ = led.chain().entries
        led.silence(*self.ids(led, "a"))
        revoked = self.changed(led, self.revoking("ROTATE"), "c0")
        led.rewind()
        prepared = self.prepared(led, CHANGE, head=kept.commit, lost=[genesis.digest],
                                 witnesses=led.witnesses(led.cls, "m"))
        self.assertEqual(prepared.showing["excused"], places(revoked))
        with self.keeps(led, AGAIN.format(self.human())):
            self.gate(led, prepared, None)
        self.assertEqual(self.gate(led, prepared, places(revoked)), kept.position + 1)
        self.goes_on_with_a_new_key(led)

    @each(*QUORUMS)
    def test_a_key_that_the_kept_side_alone_registers(self, led: Ledger) -> None:
        """The source replaced H1 by ``x`` after it parted from the replica; on a third side, one witness has what replaces
        ``x``. That one approves, and H1, whom the source does not have in force, does not."""

        led.read()
        x = self.pair()
        self.changed(led, self.revoking("ROTATE", x[1]), *self.all(led)[1:])
        source = self.clone(led)
        with self.signing(x):
            revoked = self.changed(led, self.revoking("ROTATE"), "a0")
        led.rewind(2)
        led.forget_mark()
        led.append()
        self.refused(led, RESOLUTION, [], both=False, source=source)
        with self.signing(x):
            self.assertEqual(self.recovers(led, RESOLUTION, [revoked], source=source), 2)


class OnlyInTheSource(Unread):
    """The replica ends at the replacement, which nobody holds; one witness holds a later entry over it, whose chain only
    the source has."""

    def scene(self, cls: str, sound: bool):
        led = self.ledger(cls)
        led.read()
        self.grow(led, *self.all(led)[1:])
        source = self.clone(led)
        led.rewind()
        led.forget_mark()
        revoked = self.changed(led, self.revoking("ROTATE"))
        there = self.second(led)
        if sound:
            later = there.append()
        else:
            later, tree = self.observing(led, there)
        led.hold(later, "a0")
        import_commits(source, there.repository, [later.commit])
        if not sound:
            self.lose(tree, led)
        self.assertIn("missing", git(led.repository, "cat-file", "--batch-check", data=later.commit.encode()))
        return led, source, revoked, later

    @each(*QUORUMS)
    def test_its_content_is_checked_after_the_import(self, led: Ledger) -> None:
        led, source, revoked, later = self.scene(led.cls, True)
        self.assertEqual(self.recovers(led, RESOLUTION, [revoked], source=source), 2)
        self.goes_on_with_a_new_key(led)

        led, source, revoked, later = self.scene(led.cls, False)
        directory, before = self.signs(self.prepares(led, RESOLUTION, [revoked], source=source)), self.evidence(led)
        said = json.loads(self.run_command(led, "--admit", directory, code=1))["refused"]
        self.assertEqual(self.evidence(led), before)
        start = (f"nothing is appended: the import brought the chain that ends at {later.commit}, whose content could be "
                 "checked only now, and it is halted from entry 1 on (whether the chain of a head in evidence holds a "
                 "corrupt entry cannot be checked (R116): ")
        end = "): INTEGRITY_HALT. The human who signed was not shown that: prepare the record again"
        self.assertEqual((said[: len(start)], said[-len(end):]), (start, end))

    @each("TEAM")
    def test_the_look_after_the_import_must_have_that_check(self, led: Ledger) -> None:
        """A chain is not checked yet, was checked, or could not be decided. Before the import the first is enough, and
        after it only the second."""

        for sound in (True, False):
            with self.subTest(sound=sound):
                led, source, revoked, later = self.scene(led.cls, sound)
                admission, at = led.admission(), Source(source, None)

                def look(imported: bool, at=at, admission=admission, later=later):
                    choice = admission._compared(at, imported=imported, recovery=True)
                    checked = {side.entries[-1].digest: side.checked for side in choice.reading.sides}
                    return choice, checked[revoked.digest], checked[later.digest]

                choice, *checked = look(False)
                self.assertEqual(checked, [True, None])
                self.assertEqual(choice.reading.excused(self.human(), choice, False), places(revoked))
                self.assertEqual(choice.reading.excused(self.human(), choice), [])
                at = Source(source, choice.chosen.entries[-1].commit)
                admission._import(at, [later.commit])
                choice, *checked = look(True, at)
                self.assertEqual(checked, [True, sound])
                for imported in (False, True):
                    self.assertEqual(choice.reading.excused(self.human(), choice, imported),
                                     places(revoked) if sound else [])


    @each("TEAM")
    def test_the_gate_asks_again_after_the_import(self, led: Ledger) -> None:
        """The check decides just after the import, and no more when the gate looks again: it does not go by its first look."""

        led, source, revoked, later = self.scene(led.cls, True)
        directory, before = self.signs(self.prepares(led, RESOLUTION, [revoked], source=source)), self.evidence(led)
        recordable, evidence, again = Admission._recordable, Admission._evidence, []

        def looks(admission, kind, at, imported):
            again.append(imported)
            return recordable(admission, kind, at, imported)

        def undecided(admission, chain, commit):
            found = evidence(admission, chain, commit)
            return replace(found, decided=False) if again == [False, True] and found is not None else found

        with mock.patch.object(Admission, "_recordable", looks), mock.patch.object(Admission, "_evidence", undecided):
            said = json.loads(self.run_command(led, "--admit", directory, code=1))["refused"]
        self.assertEqual(again, [False, True])
        self.assertEqual(said, UNAPPROVED)
        self.assertEqual(self.evidence(led), before)
        self.assertEqual(self.admits(led, directory), 2)


class Shown(Approval):
    """The list of entries is what the human was shown, and the gate goes by no other."""

    def scene(self, *actions: str):
        """Witnesses hold a head for each of ``actions``, whose chain is not at hand: 2 faulty, 3 what takes H1 out of
        force. Bringing a chain to hand changes neither the record nor the route."""

        led = self.ledger()
        self.whole(led, 1)
        there, chains = self.second(led), []
        for action in actions:
            self.fault(there)
            revoked = self.changed(there, self.revoking(action))
            there.hold(there.append())
            chains.append((revoked, copy.copy(there), there.ref))
            there.rewind(3)
        return led, chains

    def bring(self, led: Ledger, chain) -> None:
        git(led.repository, "fetch", "--quiet", str(chain[1].repository), chain[2])

    @contextlib.contextmanager
    def one_second(self):
        """The record's time, and so its identifier, stays the same."""

        with mock.patch.object(engine, "datetime", mock.Mock(now=lambda zone: datetime(2026, 12, 26, tzinfo=zone))):
            yield

    def files(self, directory: Path) -> dict[str, bytes]:
        return {p.name: p.read_bytes() for p in directory.iterdir()}

    def not_admitted(self, led: Ledger, directory: Path) -> None:
        before = self.evidence(led)
        self.assertEqual(json.loads(self.run_command(led, "--admit", directory, code=1)),
                         {"refused": AGAIN.format(self.human())})
        self.assertEqual(self.evidence(led), before)

    def test_a_chain_that_comes_to_hand_after_the_preparation(self) -> None:
        led, (chain,) = self.scene("ROTATE")
        with self.one_second():  # a past one, so that what is prepared later has a directory of its own
            directory = self.signs(self.prepares(led, LOSS, []))
        self.bring(led, chain)
        self.not_admitted(led, directory)
        self.recovers(led, LOSS, [chain[0]])

    def test_the_file_is_taken_away_or_says_something_else(self) -> None:
        led, (chain,) = self.scene("ROTATE")
        self.bring(led, chain)
        directory = self.signs(self.prepares(led, LOSS, [chain[0]]))
        listed = directory / "approver.json"
        said = listed.read_bytes()
        listed.unlink()
        self.not_admitted(led, directory)
        (entry,) = json.loads(said)
        for other in ([{**entry, "digest": led.ref}], [{**entry, "position": 2}], [entry, entry], [], None):
            with self.subTest(other=other):
                listed.write_text(json.dumps(other))
                self.not_admitted(led, directory)
        listed.write_bytes(said)
        self.assertEqual(self.admits(led, directory), 2)

    def test_no_other_preparation_is_added_to_a_directory(self) -> None:
        for order in ("ordinary first", "ordinary last", "two lists"):
            with self.subTest(order), self.one_second():
                led, chains = self.scene("ROTATE", "RETIRE")
                without = self.root / f"{led.name}-without"
                shutil.copytree(led.repository, without)
                shown = [] if order == "ordinary first" else [chains[0][0]]
                if shown:
                    self.bring(led, chains[0])
                directory = self.prepares(led, LOSS, shown)
                first = self.files(directory)
                self.assertEqual("approver.json" in first, bool(shown))
                if order == "ordinary last":
                    shutil.rmtree(led.repository)
                    shutil.move(without, led.repository)
                else:
                    for chain in chains:
                        self.bring(led, chain)
                refused = json.loads(self.run_command(led, *self.asked(LOSS), code=1))
                self.assertEqual(refused, {"refused": f"{directory} holds another preparation of this record, and nothing is "
                                                      "added to it: prepare the record again"})
                self.assertEqual(self.files(directory), first)

    def test_two_preparations_at_the_same_moment(self) -> None:
        """The second one runs whole just before the first one's directory gets its name."""

        for same in (True, False):
            with self.subTest(same=same), self.one_second():
                led, (chain,) = self.scene("ROTATE")
                rename, inner = os.rename, []

                def late(*args, led=led, chain=chain, same=same, rename=rename, inner=inner, **kwargs):
                    if not inner:
                        inner.append(None)
                        if not same:
                            self.bring(led, chain)
                        inner[0] = self.prepares(led, LOSS, [] if same else [chain[0]])
                        inner.append(self.files(inner[0]))
                    return rename(*args, **kwargs)

                with mock.patch.object(home.os, "rename", late):
                    if same:
                        self.assertEqual(self.prepares(led, LOSS, []), inner[0])
                    else:
                        refused = json.loads(self.run_command(led, *self.asked(LOSS), code=1))
                        self.assertIn("holds another preparation of this record", refused["refused"])
                self.assertEqual(self.files(inner[0]), inner[1])
                self.assertEqual([p.name for p in inner[0].parent.iterdir()], [inner[0].name])

    def test_a_preparation_that_is_cut_short(self) -> None:
        """Until the directory has its name there is none, and the same preparation then succeeds."""

        with self.one_second():
            led, _ = self.scene("ROTATE")
            with mock.patch.object(home.os, "rename", side_effect=KeyboardInterrupt):
                self.run_command(led, *self.asked(LOSS), code=130)
            above = led.home.root / "state" / led.name / "recovery"
            self.assertEqual(list(above.iterdir()), [])
            directory = self.prepares(led, LOSS, [])
            self.assertEqual(directory.parent, above)
            self.assertEqual([p.name for p in directory.parent.iterdir()], [directory.name])
            shutil.rmtree(directory)
            directory.write_bytes(b"")
            refused = json.loads(self.run_command(led, *self.asked(LOSS), code=1))["refused"]
            self.assertIn(f"{directory.name} under the SSDS home is not a directory of its own", refused)
            self.assertEqual([p.name for p in directory.parent.iterdir()], [directory.name])

    def test_the_same_preparation_twice(self) -> None:
        for brought in (False, True):
            with self.subTest(brought=brought), self.one_second():
                led, (chain,) = self.scene("ROTATE")
                if brought:
                    self.bring(led, chain)
                shown = [chain[0]] if brought else []
                directory = self.signs(self.prepares(led, LOSS, shown))
                first = self.files(directory)
                with mock.patch.object(home.resources, "check_disk", side_effect=home.HomeRefused("no room")):
                    self.assertEqual(self.prepares(led, LOSS, shown), directory)
                self.assertEqual(self.files(directory), first)
                self.assertEqual(self.admits(led, directory), 2)


class Killing(Approval):
    @each()
    def test_after_the_move_and_before_the_first_checkpoint(self, led: Ledger) -> None:
        """The next start completes it, and asks nothing about the key again."""

        kept, revoked = self.faulty(led, self.revoking("ROTATE"))
        directory = self.signs(self.prepares(led, LOSS, revoked, head=kept.commit))
        with Moves(1)() as writes, self.assertRaises(Killed):
            self.gate(led, self.signed(led, LOSS, revoked, head=kept.commit), json.loads(
                (directory / "approver.json").read_bytes()))
        self.assertEqual((writes.fired, len(writes.done), led.holders(5)), (1, 2, []))
        self.start(led)
        held = led.read()
        self.assertEqual((held.state, held.head, held.provisional), ("QUALIFIED", 5, None))
        self.goes_on_with_a_new_key(led)
