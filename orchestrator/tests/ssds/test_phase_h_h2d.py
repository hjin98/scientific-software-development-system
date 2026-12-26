"""Phase H part H2d (plan §3.4, reading HR33; Manual §23.8; findings F48, F63): a source that holds entries which an
admitted recovery record of this replica abandoned is refused as before, and the refusal now carries a critical finding and
an integrity obligation. Nothing else changes and nothing is kept. Each case runs the operator's command on a fixture
ledger; expected values are the reading's, by hand."""

from __future__ import annotations

import contextlib
import io
import json
import sys
import unittest
from unittest import mock

from ssds import cli
from ssds.admission.engine import Admission
from ssds.admission.loss import Reading
from ssds.derivation import consequences
from ssds.ledger.read import ledger_ref

from ._fixtures import git
from . import test_phase_h_h1c as h1c
from . import test_phase_h_h2b as h2b
from .test_phase_h_h1b import QUORUMS, Ledger, each
from .test_phase_h_h1c import LOSS, RESOLUTION
from .test_phase_h_h2b import Halts

UNRESTORED = "nothing is restored: "


def merged(position: int, kind: str = LOSS) -> str:
    return f"the {kind} at {position} abandons an entry of the source and is not proved never admitted: abandoned entries " \
           "are never merged (§23.8)"


def qualified_over(kind: str) -> str:
    return f"the replica is QUALIFIED: no {kind} is admitted over it" + (
        "" if kind == LOSS else ", and nothing observed lies on the source's side")


def shown(*surfaced) -> dict:
    """The two lists for each record with its surfaced entries, given as ``(kind, record, entry, ...)``."""

    findings, obligations = [], []
    for kind, record, *entries in surfaced:
        about = [f"{e.position} {e.digest}" for e in (record, *entries)]
        detail = f"abandoned entries surfaced in the source, at {', '.join(str(e.position) for e in entries)}: the {kind} " \
                 f"at {record.position} abandoned them (§23.8)"
        findings.append({"code": "ABANDONED_ENTRIES_SURFACED", "attention": "CRITICAL", "about": about, "detail": detail})
        obligations.append({"kind": "INTEGRITY", "about": about, "detail": f"ABANDONED_ENTRIES_SURFACED: {detail}"})
    return {"findings": findings, "obligations": obligations}


class Surfaced(Halts):
    over = h1c.Abandoned.over
    regenerated = h1c.RestoreRefusals.regenerated
    unread = h2b.Kinds.unread
    run_command, signed_in, team = h1c.Commands.run_command, h1c.Commands.signed_in, h1c.Commands.team

    def refusal(self, led: Ledger, *command) -> dict:
        """What the refused ``command`` prints; the ref, the mark and the witnesses stay."""

        before = self.evidence(led)
        out = self.printed(led, *command)
        self.assertEqual(self.evidence(led), before)
        return out

    def printed(self, led: Ledger, *command) -> dict:
        """The one JSON object that ``ssds admission`` prints on its standard output when it ends with status 1."""

        out, err = io.StringIO(), io.StringIO()
        argv = ["ssds", "admission", *map(str, command), "--ledger", led.name]
        with self.team(led), mock.patch.object(cli, "ssds_home", lambda: led.home.root), \
                mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = cli.main()
        self.assertEqual((code, err.getvalue()), (1, ""))
        return json.loads(out.getvalue())

    def commands(self, source, kind: str = LOSS, head: str | None = None):
        """``restore`` and ``recover`` from ``source``, each with what its refusal begins with."""

        named = ("--from", source, *(() if head is None else ("--head", head)))
        return ((("restore", *named), UNRESTORED + "the source is refused: "),
                (("recover", kind, "--actor", self.human(), *named), "the source is refused: "))

    def end(self, led: Ledger):
        return led.chain().entries[-1]

    def copy_at(self, led: Ledger, commit: str, name: str = "copy"):
        """A copy that ends at ``commit``; the replica stays where it is."""

        source = self.clone(led, name)
        git(source, "update-ref", ledger_ref(led.name), commit)
        return source

    def home_files(self, led: Ledger) -> dict:
        return {str(p): p.read_bytes() for p in sorted(led.home.root.rglob("*")) if p.is_file()}

    # -- test 1

    @each()
    def test_a_copy_that_still_ends_on_the_abandoned_side(self, led: Ledger) -> None:
        """The loss named ``e2`` alone; ``e1`` lies beneath it. Nothing is kept: not under the home, not in the state."""

        e1, e2, snapshot = self.over(led)
        led.read()
        loss, source = self.end(led), self.copy_at(led, snapshot)
        before = self.home_files(led), consequences(led.chain(), self.trees).snapshot()
        self.assertNotIn("ABANDONED_ENTRIES_SURFACED", str(before[1]))
        for command, begins in self.commands(source):
            with self.subTest(command[0]):
                self.assertEqual(self.refusal(led, *command), {
                    "refused": begins + merged(1) + "; " + qualified_over(LOSS), **shown((LOSS, loss, e1, e2))})
                self.assertEqual((self.home_files(led), consequences(led.chain(), self.trees).snapshot()), before)

    # -- test 2

    @each()
    def test_a_copy_that_went_on_after_them(self, led: Ledger) -> None:
        e1, e2, snapshot = self.over(led)
        loss = self.end(led)
        led.move(snapshot)
        later = led.append(), led.append()
        source = self.clone(led)
        led.move(loss.commit)
        for command, begins in self.commands(source):
            with self.subTest(command[0]):
                self.assertEqual(self.refusal(led, *command), {
                    "refused": begins + merged(1) + "; " + qualified_over(LOSS), **shown((LOSS, loss, e1, e2))})
        self.assertEqual([e.position for e in later], [3, 4])

    # -- test 3

    @each()
    def test_two_records(self, led: Ledger) -> None:
        """The second loss names ``y``, which was written after ``x``, the entry the first one names."""

        led.read()
        x = self.grow(led)
        led.read()
        led.rewind()
        led.admit(led.loss())
        first = self.end(led)
        led.move(x.commit)
        y = self.grow(led)
        source = self.clone(led)
        led.move(first.commit)
        led.admit(led.loss())
        second = self.end(led)
        self.assertEqual([a["digest"] for a in second.lifecycle["fields"]["abandoned"]], [y.digest])
        for command, begins in self.commands(source):
            with self.subTest(command[0]):
                out = self.refusal(led, *command)
                self.assertEqual(out.pop("refused"), begins + "; ".join((merged(1), merged(2), qualified_over(LOSS))))
                self.assertEqual(out, shown((LOSS, first, x), (LOSS, second, x, y)))

    # -- test 4

    @each(*QUORUMS)
    def test_a_record_that_is_not_shown_admitted(self, led: Ledger) -> None:
        _, _, snapshot = self.over(led)
        source = self.copy_at(led, snapshot)
        led.forget_mark()
        led.silence(*self.all(led)[1:])
        for command, begins in self.commands(source):
            with self.subTest(command[0]):
                self.assertEqual(self.refusal(led, *command), {"refused": begins + merged(1)})

    @each()
    def test_a_record_from_the_first_faulty_place_on(self, led: Ledger) -> None:
        """Held by every witness, and evidence only: it may refuse, and proves nothing (HR29)."""

        led.read()
        self.grow(led)
        source = self.clone(led)
        led.read()
        led.rewind()
        self.fault(led, led.loss(), *self.all(led))
        for command, begins in self.commands(source):
            with self.subTest(command[0]):
                self.assertEqual(self.refusal(led, *command), {"refused": begins + merged(1)})

    @each(*QUORUMS)
    def test_a_record_that_the_sources_admitted_record_abandons(self, led: Ledger) -> None:
        """Its own checkpoints and the mark show the source's loss admitted; then only an entry that follows it does, on
        the source's own chain while ``--head`` names the loss (HR9). Beneath that loss, the source has no such record."""

        led.read()
        start = led.ref
        led.hold(x := led.append(), "a0")
        led.move(start)
        quorum = self.all(led)[: led.model["q_a"]]
        led.hold(resolution := led.append(led.resolving(x)), *quorum)
        led.move(x.commit)
        self.recover(led, LOSS)
        loss = self.end(led)
        self.assertEqual([a["digest"] for a in loss.lifecycle["fields"]["abandoned"]], [resolution.digest])
        whole = self.clone(led)
        after = led.append()
        longer = self.clone(led, "longer")
        led.move(resolution.commit)
        for command, begins in self.commands(whole):
            with self.subTest(command[0]):
                self.assertEqual(self.refusal(led, *command), {"refused": begins + merged(1, RESOLUTION)})
        led.forget_mark()
        led.empty(*self.all(led))
        led.hold(resolution, *quorum)
        led.hold(after)
        for head, expected in ((loss.commit, {}), (x.commit, shown((RESOLUTION, resolution, x)))):
            for command, begins in self.commands(longer, head=head):
                with self.subTest(command[0], head=head):
                    self.assertEqual(self.refusal(led, *command), {"refused": begins + merged(1, RESOLUTION), **expected})

    # -- test 5

    @each(*QUORUMS)
    def test_a_head_proved_never_admitted_over_an_entry_nobody_holds(self, led: Ledger) -> None:
        """What lies beneath such a head counts while it is proved never admitted too, and that is asked on the source's
        own chain."""

        led.read()
        e1 = led.append()
        led.hold(e2 := led.append(), "a0")
        snapshot = led.rewind(2)
        led.admit(led.resolution())
        led.read()
        resolution = self.end(led)
        self.assertEqual([(a["digest"], a["status"]) for a in resolution.lifecycle["fields"]["abandoned"]],
                         [(e2.digest, "PROVED_NEVER_ADMITTED")])
        source = self.copy_at(led, snapshot)
        for silent, head, entries in ((True, None, (e2,)), (True, e1.commit, ()),
                                      (False, None, (e1, e2)), (False, e1.commit, (e1,))):
            if silent and head is None:
                led.silence("a1", "a2")
            elif not silent and head is None:
                led.answer("a1", "a2")
            for command, begins in self.commands(source, head=head):
                with self.subTest(command[0], silent=silent, head=head):
                    self.assertEqual(self.refusal(led, *command), {
                        "refused": begins + merged(1, RESOLUTION) + ("" if silent else "; " + qualified_over(LOSS)),
                        **(shown((RESOLUTION, resolution, *entries)) if entries else {})})

    def test_the_status_of_an_entry_that_both_hold_is_not_asked(self) -> None:
        """Three shared entries, then ``e1`` beneath the named head ``e2``: ``e1`` alone needs a status."""

        led = self.ledger("TEAM")
        for _ in range(3):
            self.grow(led)
        led.read()
        e1 = led.append()
        led.hold(e2 := led.append(), "a0")
        snapshot = led.rewind(2)
        led.admit(led.resolution())
        source, asked = self.copy_at(led, snapshot), []
        status, surfaced = Reading.status, Reading.surfaced

        def watched(*args):
            with mock.patch.object(Reading, "status", lambda reading, *at: asked.append(at[0]) or status(reading, *at)):
                return surfaced(*args)

        with mock.patch.object(Reading, "surfaced", watched):
            out = self.refusal(led, "restore", "--from", source)
        self.assertEqual(out, {
            "refused": UNRESTORED + "the source is refused: " + merged(4, RESOLUTION) + "; " + qualified_over(LOSS),
            **shown((RESOLUTION, self.end(led), e1, e2))})
        self.assertEqual(asked, [4])

    # -- test 6

    @each()
    def test_the_current_side_of_a_source_whose_own_ref_is_the_abandoned_side(self, led: Ledger) -> None:
        _, _, snapshot = self.over(led)
        led.read()
        loss = self.end(led)
        current = self.grow(led)
        source = self.copy_at(led, snapshot)
        led.move(loss.commit)
        with self.team(led):
            report = json.loads(self.run_command(led, "restore", "--from", source, "--head", current.commit))
        self.assertEqual((report["restored"]["digest"], report["dropped"], led.ref), (current.digest, [], current.commit))
        self.assertFalse({"findings", "obligations"} & set(report))
        for command, begins in self.commands(source, head=current.commit):
            with self.subTest(command[0]):
                self.assertEqual(self.refusal(led, *command),
                                 {"refused": begins + "the source holds no entry this replica lacks"})

    @each()
    def test_the_abandoned_side_as_a_second_parent(self, led: Ledger) -> None:
        x, y, source = self.forked(led, [])
        self.recover(led, RESOLUTION, source)
        resolution = self.end(led)
        self.assertEqual(resolution.parents, (y.commit, x.commit))
        for command, begins in self.commands(self.clone(led, "whole"), RESOLUTION, x.commit):
            with self.subTest(command[0]):
                self.assertEqual(self.refusal(led, *command), {
                    "refused": begins + merged(2, RESOLUTION) + "; " + qualified_over(LOSS),
                    **shown((RESOLUTION, resolution, x))})

    # -- test 7

    @each()
    def test_a_copy_that_is_refused_before_it_is_compared(self, led: Ledger) -> None:
        _, _, snapshot = self.over(led)
        loss = self.end(led)
        led.move(snapshot)
        self.fault(led)
        halted = self.clone(led, "halted")
        led.move(snapshot)
        self.unread(led, 99)
        newer = self.clone(led, "newer")
        led.move(loss.commit)
        for source, why in (
                (halted, "the source is halted from entry 3 on (obs is a commit or null): INTEGRITY_HALT, and nothing is "
                         "continued from there. To continue from the last entry before it, give the same command with "
                         f"--head {snapshot}"),
                (newer, "the source's own head is halted or unreadable from 3, and this SSDS does not read the schema "
                        "version of entry 3, which a newer SSDS wrote: that SSDS must judge the chain, and no recovery and "
                        "no restore is made over it (§3.6; HR28)"),
                (self.regenerated(led), "the source's own head has no readable genesis of this ledger")):
            for (command, _), begins in zip(self.commands(source), (UNRESTORED, ""), strict=True):
                with self.subTest(command[0], source=source.name):
                    self.assertEqual(self.refusal(led, *command), {"refused": begins + why})

    # -- test 8

    def replaced(self, led: Ledger):
        """The replica ends in a resolution over ``x`` that nobody holds; a quorum holds ``x``, which the source has. A
        resolution that continues from the source is prepared and signed."""

        led.read()
        start = led.ref
        led.hold(x := led.append(), *self.all(led)[: led.model["q_a"]])
        source = self.clone(led)
        led.move(start)
        resolution = led.append(led.resolving(x))
        with self.team(led):
            out = self.run_command(led, "recover", RESOLUTION, "--actor", self.human(), "--from", source)
        return x, resolution, self.signed_in(out)

    @each()
    def test_a_record_prepared_before_the_replicas_was_admitted(self, led: Ledger) -> None:
        x, resolution, directory = self.replaced(led)
        led.hold(resolution)
        out = self.refusal(led, "recover", "--admit", directory)
        self.assertEqual(out, {"refused": "the source is refused: " + merged(1, RESOLUTION) + "; " + qualified_over(LOSS),
                               **shown((RESOLUTION, resolution, x))})

    @each()
    def test_a_record_admitted_while_the_source_is_imported(self, led: Ledger) -> None:
        """The first look finds nothing; the one after the import does."""

        x, resolution, directory = self.replaced(led)
        imported, ref = Admission._import, led.ref

        def importing(*args, **kw):
            imported(*args, **kw)
            led.hold(resolution)

        with mock.patch.object(Admission, "_import", importing):
            out = self.printed(led, "recover", "--admit", directory)
        self.assertEqual((led.ref, led.holders(1)), (ref, self.all(led)), "the import was reached, and no entry added")
        self.assertEqual(out, {"refused": "the source is refused: " + merged(1, RESOLUTION) + "; " + qualified_over(LOSS),
                               **shown((RESOLUTION, resolution, x))})

    # -- test 9

    @each()
    def test_a_snapshot_from_before_the_loss(self, led: Ledger) -> None:
        _, _, snapshot = self.over(led)
        loss, source = self.end(led), self.clone(led)
        led.move(snapshot)
        with self.team(led):
            report = json.loads(self.run_command(led, "restore", "--from", source))
        self.assertEqual((report["restored"]["digest"], len(report["dropped"]), report["state"]),
                         (loss.digest, 2, "QUALIFIED"))
        self.assertFalse({"findings", "obligations"} & set(report))


if __name__ == "__main__":
    unittest.main()
