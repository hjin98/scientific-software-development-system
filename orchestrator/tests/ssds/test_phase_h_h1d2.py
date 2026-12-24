"""Phase H part H1d-2 (plan §3.3, readings HR22 to HR26; Manual §23.3, §23.4, §23.6 and §23.8 as amendments A23 and A24
have them): a recovery finds every change of the witness set that a copy does not know, reaches every set that must hold
its record, and steps back from one that cannot be completed. Findings F-H-8 and F-H-10. Every claim is tested at the
real owner, on fixture ledgers in each deployment class. Homes are separate: each has its own repository and mark, and
they share only the witnesses. Expected values are the Manual's and the readings'."""

from __future__ import annotations

import contextlib
import copy
import json
import re
import shutil
import unittest
from unittest import mock

from typer.testing import CliRunner

from ssds import cli
from ssds.admission.engine import Admission, AdmissionHalted, EntryInvalid, RetirementRefused, Source
from ssds.admission.loss import in_force
from ssds.admission.reach import LOST, LOST_AND_LEFT
from ssds.ledger.append import write_checkpoint, write_retirement
from ssds.ledger.qualification import Scope, abandonments, currentness, lineage_witnesses, scope_of

from ._fixtures import git
from . import test_phase_h_h1c as h1c
from .test_phase_h_h1b import QUORUMS, SHAPE, Access, Killed, Ledger, each
from .test_phase_h_h1c import LOSS, RESOLUTION
from .test_phase_h_h1c import Fixture as Sides
from .test_phase_h_h1d1 import Case, Durable

CHANGE = "WITNESS_SET_REDESIGNATION"


class Homes(Sides, Case):
    """Several homes of one ledger over the same witnesses."""

    def second(self, led: Ledger) -> Ledger:
        """Another home of the ledger, as it is now."""

        self._homes = getattr(self, "_homes", 0) + 1
        other = copy.copy(led)
        root = led.home.root.with_name(f"home-{self._homes}")
        shutil.copytree(led.home.root, root)
        other.home = type(led.home)(root)
        other.repository = other.home.ledger_repository(led.name)
        return other

    def ids(self, led: Ledger, prefix: str) -> list[str]:
        return [f"{prefix}{i}" for i in range(SHAPE[led.cls][0])]

    def current(self, *homes: Ledger) -> set[tuple[int, str]]:
        """What the homes read as current, each with its mark and, as a clone, without: one version at most."""

        found = set()
        for home in homes:
            chain = home.chain()
            reports, statements = Access(home).witness_reports(lineage_witnesses(chain))
            for mark in (home.home.high_water(home.name).get(), None):
                held = currentness(chain, reports, statements, mark)
                if held.current:
                    found.add((held.head, held.head_digest))
        self.assertLessEqual(len(found), 1, found)
        return found

    def goes_on(self, home: Ledger, *others: Ledger) -> None:
        """``home``'s last entry is the one current version; ``home`` admits an ordinary request, and no other home that
        does not hold it reads anything as current."""

        last = home.chain().entries[-1]
        self.assertEqual(self.current(home, *others), {(last.position, last.digest)})
        self.works(home)
        self.assertEqual(len(self.current(home, *others)), 1)

    @contextlib.contextmanager
    def watched(self, *homes: Ledger, cut: int | None = None):
        """One version after every durable write; with ``cut``, killed in place of that write."""

        with Durable(cut, after=lambda write: self.current(*homes))() as seen:
            yield seen

    def older(self, cls: str, changes: str = "b") -> tuple[Ledger, Ledger]:
        """A home that stopped at genesis, and one that has changed the set since, once for each of ``changes``."""

        newer = self.ledger(cls)
        newer.read()
        older = self.second(newer)
        for prefix in changes:
            newer.admit(newer.redesignation(newer.witnesses(cls, prefix)))
            newer.read()
        return older, newer

    def stages(self, prepared) -> str:
        """The sets that must hold the prepared record, in order, each by its letter."""

        return "".join(s["witnesses"]["witnesses"][0]["id"][0] for s in prepared.showing["sets"] if s["stage"])

    def at_hand(self, led: Ledger, other: Ledger) -> None:
        """``other``'s chain is in ``led``'s repository, where the commit that a checkpoint names is looked up."""

        git(led.repository, "fetch", "--quiet", str(other.repository), other.ref)

    def forget_notice(self, led: Ledger, prefix: str, e) -> None:
        """The witnesses of the set ``prefix`` lost the notice of ``e`` and keep its checkpoint."""

        for w in self.ids(led, prefix):
            (path,) = [p for p in led.at(w).directory(led.name).glob(f"{e.position:012d}-*.notice") if e.digest[7:] in p.name]
            path.unlink()

    def named_in(self, led: Ledger, **kw) -> dict[str, str]:
        """The digest under which the refusal of a loss names each set that gives too few answers, by its letter."""

        with self.assertRaises(AdmissionHalted) as halted:
            self.prepared(led, LOSS, **kw)
        return dict(re.findall(r"the set \['([a-z])0'[^]]*\] \((sha256:[0-9a-f]{64})\), which .*? gives",
                               str(halted.exception)))

    def judged(self, prepared) -> dict[str, str]:
        return {c["witnesses"]["witnesses"][0]["id"][0]: c["judged"] for c in prepared.showing["changes"]}

    def holds(self, led: Ledger, prefix: str) -> list[str]:
        """The witnesses of the set ``prefix`` that hold ``led``'s last entry."""

        return [w for w in led.holders(len(led.chain().entries) - 1) if w.startswith(prefix)]


# -- HR22: a copy that is older than a change ----------------------------------------------------------------------------


class Older(Homes):
    """Finding F-H-8: a home whose chain ends before a change of the witness set."""

    @each()
    def test_it_restores_the_newer_copy(self, led: Ledger) -> None:
        older, newer = self.older(led.cls)
        with self.watched(older, newer):
            self.assertEqual(older.admission().restore(Source(newer.repository))["restored"]["position"], 1)
        self.goes_on(older, newer)

    @each()
    def test_a_loss_at_the_set_in_force(self, led: Ledger) -> None:
        older, newer = self.older(led.cls)
        newer.ordinary()
        prepared = self.prepared(older, LOSS)
        self.assertEqual((self.stages(prepared), prepared.scope, self.judged(prepared)), ("ab", None, {"b": "LAST"}))
        self.assertEqual([(a["position"], a["status"]) for a in prepared.showing["abandoned"]],
                         [(1, "KNOWN_ADMITTED"), (2, "POSSIBLY_ADMITTED")], "no chain at hand shows its set")
        with self.watched(older, newer) as seen:
            self.assertEqual(self.admitted(older, prepared), 1)
        self.assertEqual([w[0] for what, w in seen.done if what == "checkpoint"], ["a"] * len(self.ids(led, "a"))
                         + ["b"] * len(self.ids(led, "b")))
        self.goes_on(older, newer)

    @each()
    def test_a_loss_to_a_new_set(self, led: Ledger) -> None:
        older, newer = self.older(led.cls)
        prepared = self.prepared(older, LOSS, witnesses=older.witnesses(led.cls, "n"))
        self.assertEqual(self.stages(prepared), "abn")
        scope = json.loads(prepared.scope)
        self.assertEqual((scope["lost"], scope["statement"], [c["position"] for c in scope["changes"]]), ([], None, [1]))
        with self.watched(older, newer):
            self.admitted(older, prepared)
        self.goes_on(older, newer)
        (change,) = json.loads(older.chain().entries[1].objects[prepared.record["fields"]["report"]])["changes"]
        self.assertEqual((change["holders"], change["judged"], change["approval_verified"]),
                         (sorted(self.ids(led, "a") + self.ids(led, "b")), "LAST", True))

    @each()
    def test_neither_a_resolution_nor_a_redesignation(self, led: Ledger) -> None:
        older, _ = self.older(led.cls)
        with self.unmoved(older, "changes no witness set, and the chain's own is not in force"):
            self.prepared(older, RESOLUTION)
        older.forget_mark()
        with self.unmoved(older, "a LEDGER_LOSS carries that|reading F50"):
            self.prepared(older, CHANGE, witnesses=older.witnesses(led.cls, "n"))

    @each()
    def test_after_two_changes(self, led: Ledger) -> None:
        """The second one is unfinished, held in part, held, or abandoned."""

        cls, (n, q_a, _, _) = led.cls, SHAPE[led.cls]
        # held by one: it never took effect where the others answer, and may have where one of them is silent
        for held, silent, last in ((0, 0, "b"), *(((1, 0, "b"), (1, 1, "c")) if n > 1 else ()), (n, 0, "c")):
            with self.subTest(held=held, silent=silent):
                older, newer = self.older(cls)
                change = newer.append(newer.changing(newer.witnesses(cls, "c")))
                newer.hold(change, *self.ids(led, "b"), *self.ids(led, "c")[:held])
                if silent:
                    newer.silence(self.ids(led, "c")[-1])
                prepared = self.prepared(older, LOSS)
                self.assertEqual(self.judged(prepared)["c"], "LAST" if last == "c" else "DID_NOT_TAKE_EFFECT")
                self.assertEqual([c["approval_verified"] for c in prepared.showing["changes"]], [True, False],
                                 "nobody signed the second one, and it is followed all the same (§23.3)")
                self.assertEqual(self.stages(prepared), "acb" if last == "b" else "abc")
                with self.watched(older, newer):
                    self.admitted(older, prepared)
                self.assertEqual(in_force(older.chain()).witnesses[0].id[0], last)
                self.goes_on(older, newer)
        older, newer = self.older(cls)  # abandoned, by a loss of a copy that has the first one
        third = self.second(newer)
        newer.admit(newer.redesignation(newer.witnesses(cls, "c")))
        self.assertEqual(self.recover(third, LOSS, witnesses=third.witnesses(cls, "d")), 2)
        prepared = self.prepared(older, LOSS)
        self.assertEqual((self.judged(prepared), self.stages(prepared)),
                         ({"b": "REMAINS", "c": "PASSED_OVER", "d": "LAST"}, "abcd"))
        with self.watched(older, newer, third):
            self.admitted(older, prepared)
        self.goes_on(older, newer, third)

    @each()
    def test_a_silent_set_on_the_way(self, led: Ledger) -> None:
        cls = led.cls
        older, newer = self.older(cls, "bc")
        first = newer.chain().entries[1].digest
        with self.unmoved(older, "gives .* answers, which are the"):  # stated lost while it answers
            self.prepared(older, LOSS, lost=[first])
        newer.silence(*self.ids(led, "b"))
        with self.unmoved(older, r"--from.*or to wait.*the set \['b0'.*gives 0 of the"):
            self.prepared(older, LOSS)
        with self.unmoved(older, "sha256:0+ is no entry .* and no set that was", EntryInvalid):
            self.prepared(older, LOSS, lost=["sha256:" + "0" * 64])

    @each()
    def test_a_lost_set_on_the_way(self, led: Ledger) -> None:
        """Its witnesses are gone, and with them every copy that went on from it."""

        cls = led.cls
        older, newer = self.older(cls)
        first = newer.chain().entries[1].digest
        newer.silence(*self.ids(led, "b"))
        prepared = self.prepared(older, LOSS, lost=[first])
        scope = json.loads(prepared.scope)
        self.assertEqual((self.stages(prepared), scope["statement"], len(scope["lost"])), ("a", LOST, 1))
        self.assertEqual(self.judged(prepared), {"b": "ITS_SET_IS_STATED_LOST"})
        with self.watched(older, newer):
            self.admitted(older, prepared)
        self.goes_on(older, newer)

    @each()
    def test_a_set_stated_lost_that_answers_before_the_append(self, led: Ledger) -> None:
        for scoped in (True, False):
            with self.subTest(scoped=scoped):
                older, newer = self.older(led.cls)
                ids = self.ids(led, "b")
                newer.silence(*ids)
                prepared = self.prepared(older, LOSS, lost=[newer.chain().entries[1].digest])
                if scoped:
                    newer.answer(*ids)
                    why = "is stated lost and gives"
                else:  # the statement itself is not handed over
                    prepared, why = type(prepared)(**{**vars(prepared), "scope": None}), "gives 0 of the"
                with self.unmoved(older, why):
                    self.admitted(older, prepared)

    @each()
    def test_two_last_sets(self, led: Ledger) -> None:
        """What only a limit of §32.2 can leave behind: two changes out of one set, both admitted."""

        cls = led.cls
        older, newer = self.older(cls)
        third = self.second(older)
        change = third.append(third.changing(third.witnesses(cls, "c")))
        third.hold(change, *self.ids(led, "a"), *self.ids(led, "c"))
        with self.unmoved(older, r"do not say which one set is in force: .*\['[bc]0'.*\['[bc]0'.*--from"):
            self.prepared(older, LOSS)

    @each()
    def test_a_passed_over_set_that_the_chain_declares(self, led: Ledger) -> None:
        """The chain's own set is lost. One copy's loss went on at the set before it, and another's abandoned that loss: the
        set before is evidence no longer, and it must hold the record, for this chain declares it."""

        cls = led.cls
        older, newer = self.older(cls, "bc")
        third = self.second(older)
        second = newer.chain().entries[2].digest
        newer.silence(*self.ids(led, "c"))
        self.assertEqual(self.recover(older, LOSS, lost=[second]), 1)
        self.assertEqual(in_force(older.chain()).witnesses[0].id, "b0")
        self.recover(third, LOSS, witnesses=third.witnesses(cls, "d"), lost=[second])
        lost = {"witnesses": newer.witnesses(cls, "n"), "lost": [second]}
        prepared = self.prepared(newer, LOSS, **lost)
        self.assertEqual(self.judged(prepared), {"b": "PASSED_OVER", "d": "LAST"})
        self.assertEqual(self.stages(prepared), "abcdn")
        newer.silence(*self.ids(led, "b"))
        with self.unmoved(newer, r"the set \['b0'.*gives 0 of the"):
            self.prepared(newer, LOSS, **lost)

    @each()
    def test_that_set_is_asked_though_no_other_record_names_it(self, led: Ledger) -> None:
        """The same where the abandoning loss did not know that set: it had read a checkpoint without its notice."""

        cls = led.cls
        older, newer = self.older(cls, "bc")
        third = self.second(older)
        second = newer.chain().entries[2].digest
        newer.silence(*self.ids(led, "c"))
        self.recover(older, LOSS, lost=[second])
        first = older.chain().entries[1]
        self.forget_notice(led=older, prefix="a", e=first)
        self.forget_notice(led=older, prefix="a", e=newer.chain().entries[1])
        newer.silence(*self.ids(led, "b"))
        self.recover(third, LOSS, witnesses=third.witnesses(cls, "d"), lost=[second])
        self.at_hand(newer, older)
        lost = {"witnesses": newer.witnesses(cls, "n"), "lost": [second]}
        with self.unmoved(newer, r"the set \['b0'.*gives 0 of the"):
            self.prepared(newer, LOSS, **lost)
        newer.answer(*self.ids(led, "b"))
        prepared = self.prepared(newer, LOSS, **lost)
        self.assertEqual(self.judged(prepared)["b"], "PASSED_OVER")
        self.assertIn("b", self.stages(prepared))

    @each()
    def test_a_retirement_at_a_set_that_is_followed(self, led: Ledger) -> None:
        for prefix in "bc":
            with self.subTest(at=prefix):
                older, newer = self.older(led.cls, "bc")
                prepared = self.prepared(older, LOSS)
                write_retirement(newer.at(f"{prefix}0"), self.signed(newer))
                with self.unmoved(older, error=RetirementRefused):
                    self.prepared(older, LOSS)
                with self.unmoved(older, error=RetirementRefused):
                    self.admitted(older, prepared)

    @each()
    def test_it_is_offered_to_the_other_witnesses_once(self, led: Ledger) -> None:
        """To those of a set replaced earlier, which decide nothing: one that cannot take it stops nothing, and no start
        offers it again."""

        for silent in (False, True):
            with self.subTest(silent=silent):
                _, newer = self.older(led.cls)
                newer.silence(*(self.ids(led, "a") if silent else ()))
                newer.admit(newer.redesignation(newer.witnesses(led.cls, "c")))
                newer.answer(*(self.ids(led, "a") if silent else ()))
                self.start(newer)
                self.assertEqual(self.holds(newer, "a"), [] if silent else self.ids(led, "a"))
                self.goes_on(newer)

    @each()
    def test_what_is_settled_is_not_followed(self, led: Ledger) -> None:
        """A healthy ledger depends on no set that only settled entries name (Manual §23.8)."""

        for silent in ("b", "ab"):  # the first set still shows the notice of the settled change, or not
            with self.subTest(silent=silent):
                older, newer = self.older(led.cls)
                settled = newer.chain().entries[1].digest
                self.recover(older, LOSS, witnesses=older.witnesses(led.cls, "n"))
                older.ordinary()
                older.silence(*(w for prefix in silent for w in self.ids(led, prefix)))
                self.assertEqual(older.state(), "QUALIFIED")
                new = {"witnesses": older.witnesses(led.cls, "m")}
                if silent == "b":
                    with self.unmoved(older, r"\['b0'.*need not hold the record: nothing is stated about it"):
                        self.prepared(older, CHANGE, lost=[settled], **new)
                prepared = self.prepared(older, CHANGE, **new)
                self.assertEqual((self.stages(prepared), prepared.record["refs"]), ("nm", []))
                self.admitted(older, prepared)
                self.goes_on(older)

    @each()
    def test_a_record_that_was_abandoned_abandons_nothing(self, led: Ledger) -> None:
        """One copy's loss abandons the change; the copy with the change goes on by a loss that abandons that one."""

        cls = led.cls
        older, newer = self.older(cls)
        third = self.second(older)
        self.recover(older, LOSS, witnesses=older.witnesses(cls, "c"))
        with self.watched(older, newer, third):
            self.recover(newer, LOSS, witnesses=newer.witnesses(cls, "d"))
        prepared = self.prepared(third, LOSS)
        self.assertEqual(self.judged(prepared), {"b": "REMAINS", "c": "PASSED_OVER", "d": "LAST"})
        with self.watched(older, newer, third):
            self.admitted(third, prepared)
        self.goes_on(third, older, newer)

    @each()
    def test_a_loss_that_names_only_what_lay_over_the_change(self, led: Ledger) -> None:
        """Nothing showed that loss the change itself. A copy with both chains sees that the change was abandoned too."""

        older, newer = self.older(led.cls)
        third = self.second(older)
        newer.ordinary()
        _, change, y = newer.chain().entries
        for w in self.ids(led, "a"):
            for path in newer.at(w).directory(newer.name).glob("000000000001-*"):
                path.unlink()
        write_checkpoint(newer.at("a0"), newer.admission()._checkpoint(newer.chain(), y))
        self.recover(older, LOSS, witnesses=older.witnesses(led.cls, "d"))
        named = [a["digest"] for a in older.chain().entries[1].lifecycle["fields"]["abandoned"]]
        self.assertEqual(named, [y.digest])
        self.at_hand(third, newer)
        prepared = self.prepared(third, LOSS)
        self.assertEqual(self.judged(prepared), {"b": "PASSED_OVER", "d": "LAST"})
        self.assertIn(change.digest, [a["digest"] for a in prepared.showing["abandoned"]])
        self.admitted(third, prepared)
        self.goes_on(third, older)

    @each()
    def test_a_scope_that_cannot_be_read(self, led: Ledger) -> None:
        """The chain of a record is at hand and the sets it names are not: nothing says where else it must be held."""

        older, newer = self.older(led.cls)
        third = self.second(older)
        self.recover(older, LOSS, witnesses=older.witnesses(led.cls, "c"))
        self.at_hand(third, older)
        with mock.patch.object(Scope, "decode", return_value=None), \
                self.unmoved(third, "the sets that the LEDGER_LOSS at 1 names are not there or cannot be read"):
            self.prepared(third, LOSS)
        self.assertIn("c", self.stages(self.prepared(third, LOSS)))

    @each()
    def test_what_changes_between_the_judgment_and_the_trial(self, led: Ledger) -> None:
        """The other home changes the set again, or a set stated lost answers: nothing is appended."""

        for what in ("change", "answer"):
            with self.subTest(what=what):
                older, newer = self.older(led.cls)
                ids = self.ids(led, "b") if what == "answer" else []
                newer.silence(*ids)
                lost = {"lost": [newer.chain().entries[1].digest]} if ids else {}
                prepared, real, waiting = self.prepared(older, LOSS, **lost), Admission._tried, [newer]

                def tried(*args, newer=newer, ids=ids, real=real, waiting=waiting, **kw):
                    if waiting:  # once: the other home's own admission comes here too
                        waiting.pop()
                        newer.answer(*ids)
                        if not ids:
                            newer.admit(newer.redesignation(newer.witnesses(led.cls, "c")))
                    return real(*args, **kw)

                before = older.ref
                with mock.patch.object(Admission, "_tried", tried), self.assertRaisesRegex(
                        AdmissionHalted, "a set it states lost gives its read quorum" if ids else "reading F51"):
                    self.admitted(older, prepared)
                self.assertEqual(older.ref, before)
                self.goes_on(newer, older)

    @each()
    def test_the_entry_beneath_a_change(self, led: Ledger) -> None:
        """HR23: a witness that holds a change holds what it was appended to, with that chain at hand and without."""

        older, newer = self.older(led.cls, "")
        y = newer.append()
        newer.hold(y, "a0")
        change = newer.append(newer.changing(newer.witnesses(led.cls, "b")))
        newer.hold(change, *self.ids(led, "a")[1:] or ["a0"])
        for reader in (older, self.second(newer)):
            if reader is not older:
                reader.rewind(2)
            reading = reader.admission().reading(reader.chain(), follow=True)
            self.assertEqual([(n["position"], n["status"]) for n in reading.named],
                             [(1, "KNOWN_ADMITTED"), (2, "PROVED_NEVER_ADMITTED")])
            self.assertEqual(self.stages(self.prepared(reader, LOSS)), "ba")
        if led.cls != "LOCAL_TRUST":  # nobody was left who holds the entry itself: the notice alone names it
            for w in self.ids(led, "a"):
                older.empty(w)
            genesis = older.admission()._checkpoint(older.chain(), older.chain().entries[0])
            for w in self.ids(led, "a"):
                write_checkpoint(older.at(w), genesis)
            newer.hold(change, "a1")
            named = older.admission().reading(older.chain(), follow=True).named
            self.assertEqual([n["digest"] for n in named], [y.digest, change.digest])


    @each()
    def test_the_entry_beneath_a_change_that_is_not_at_hand(self, led: Ledger) -> None:
        """The same where the entry's chain is at hand and the change over it is known from its notice alone: the copy
        with the change reads that entry as current, so only a loss abandons it."""

        cls = led.cls
        older, newer = self.older(cls, "")
        y = newer.append(key=newer.other)
        newer.hold(y, "a0")
        newer.read()
        self.at_hand(older, newer)
        prepared = self.prepared(newer, CHANGE, witnesses=newer.witnesses(cls, "b"))
        with Durable(1 + 2 * len(self.ids(led, "a")))(), self.assertRaises(Killed):
            self.admitted(newer, prepared)
        self.assertEqual(self.holds(newer, "a"), self.ids(led, "a"))
        self.assertIn((1, y.digest), self.current(newer, older))
        change = newer.chain().entries[2].digest
        named = older.admission().reading(older.chain(), follow=True).named
        self.assertEqual([(n["digest"], n["status"]) for n in named],
                         [(y.digest, "KNOWN_ADMITTED"), (change, "PROVED_NEVER_ADMITTED")])
        with self.unmoved(older, "abandoned only by a LEDGER_LOSS", (AdmissionHalted, EntryInvalid)):
            self.prepared(older, RESOLUTION)
        with self.watched(older, newer):
            self.recover(older, LOSS)
        self.goes_on(older, newer)

    @each(*QUORUMS)
    def test_holders_without_the_notice(self, led: Ledger) -> None:
        """They speak against "never" and do not show that the change, or the entry beneath it, was admitted."""

        older, newer = self.older(led.cls, "")
        y = newer.append(key=newer.other)
        newer.hold(y, "a0")
        change = newer.append(newer.changing(newer.witnesses(led.cls, "b")))
        newer.hold(change, "a1", "b0")
        newer.hold(change, *self.ids(led, "a")[2:], *self.ids(led, "b")[1:], noted=False)

        def statuses() -> list[str]:
            return [n["status"] for n in older.admission().reading(older.chain(), follow=True).named]

        two = "KNOWN_ADMITTED" if SHAPE[led.cls][1] == 2 else "POSSIBLY_ADMITTED"  # y at a0, and the change at a1
        self.assertEqual(statuses(), [two, "POSSIBLY_ADMITTED"])
        self.at_hand(older, newer)
        self.assertEqual(statuses(), [two, "POSSIBLY_ADMITTED"], "the same with the chain at hand")
        newer.hold(change, *self.ids(led, "b"))
        self.assertEqual(statuses(), ["KNOWN_ADMITTED"] * 2, "and so is what lies under it on its chain")

    @each(*QUORUMS)
    def test_no_holder_shows_the_notice(self, led: Ledger) -> None:
        """As an older SSDS wrote it. The chain at hand alone says that the change lies over the entry."""

        older, newer = self.older(led.cls, "")
        y = newer.append(key=newer.other)
        newer.hold(y, "a0")
        change = newer.append(newer.changing(newer.witnesses(led.cls, "b")))
        newer.hold(change, *self.ids(led, "a")[1:], noted=False)
        self.at_hand(older, newer)
        reading = older.admission().reading(older.chain(), follow=True)
        self.assertEqual((reading.status(1, y.digest), reading.status(2, change.digest)),
                         ("POSSIBLY_ADMITTED", "PROVED_NEVER_ADMITTED"))

    @each(*QUORUMS)
    def test_the_entry_beneath_a_loss(self, led: Ledger) -> None:
        """A loss's notice does not say which set it leaves, so nothing proves that the entry was never admitted."""

        older, newer = self.older(led.cls, "")
        x = newer.stray("a0")
        newer.forget_mark()
        y = newer.append()
        loss = newer.append(newer.naming(newer.witnesses(led.cls, "b")))
        newer.hold(loss, "a0")
        named = {n["digest"]: n["status"] for n in older.admission().reading(older.chain(), follow=True).named}
        self.assertEqual(named, {x.digest: "POSSIBLY_ADMITTED", y.digest: "POSSIBLY_ADMITTED",
                                 loss.digest: "PROVED_NEVER_ADMITTED"})

    @each()
    def test_the_mark_on_a_change_that_is_not_at_hand(self, led: Ledger) -> None:
        """This home once read it as current, so it is not proved never admitted, whatever its set shows now."""

        older, newer = self.older(led.cls)
        change = newer.chain().entries[1]
        for w in self.ids(led, "b"):
            for path in newer.at(w).directory(newer.name).glob("000000000001-*"):
                path.unlink()
        reading = older.admission().reading(older.chain(), follow=True)
        self.assertEqual(reading.status(1, change.digest), "PROVED_NEVER_ADMITTED")
        shutil.copy(newer.home.high_water(newer.name).path, older.home.high_water(older.name).path)
        reading = older.admission().reading(older.chain(), follow=True)
        self.assertEqual(reading.status(1, change.digest), "POSSIBLY_ADMITTED")


# -- the chain's own set is gone ----------------------------------------------------------------------------------------


class OwnSet(Homes):
    @each()
    def test_a_redesignation_reaches_the_earlier_set(self, led: Ledger) -> None:
        """No statement: its report covers its own set (HR24). An earlier set that answers holds it too (HR22)."""

        for earlier in (True, False):
            with self.subTest(earlier=earlier):
                older, newer = self.older(led.cls)
                newer.silence(*self.ids(led, "b"), *([] if earlier else self.ids(led, "a")))
                self.assertEqual(newer.state(), "UNQUALIFIED")
                prepared = self.prepared(newer, CHANGE, witnesses=newer.witnesses(led.cls, "n"))
                self.assertEqual((self.stages(prepared), prepared.scope is not None, len(prepared.record["refs"])),
                                 ("abn", True, 2) if earlier else ("bn", False, 1))
                with self.unmoved(newer, r"HR22\): a redesignation's report says already that its own set did not answer"):
                    self.prepared(newer, CHANGE, witnesses=newer.witnesses(led.cls, "n"),
                                  lost=[newer.chain().entries[1].digest])
                with self.watched(older, newer):
                    self.admitted(newer, prepared)
                self.assertEqual(len(self.holds(newer, "a")), len(self.ids(led, "a")) if earlier else 0)
                self.goes_on(newer, older)

    @each()
    def test_two_earlier_sets_in_chain_order(self, led: Ledger) -> None:
        _, newer = self.older(led.cls, "bc")
        newer.silence(*self.ids(led, "c"))
        prepared = self.prepared(newer, CHANGE, witnesses=newer.witnesses(led.cls, "n"))
        self.assertEqual(self.stages(prepared), "abcn")
        self.admitted(newer, prepared)
        self.goes_on(newer)

    @each(*QUORUMS)
    def test_the_earlier_set_is_named_by_what_it_shows(self, led: Ledger) -> None:
        """The chain's own set is destroyed. The set before it gives too few answers to be bound by itself, but one of
        its witnesses shows another copy's loss that had to be held there: so must this record."""

        cls, few = led.cls, SHAPE[led.cls][0] - 1
        older, newer = self.older(cls)
        newer.silence(*self.ids(led, "b"))
        self.recover(older, LOSS, witnesses=older.witnesses(cls, "d"), lost=[newer.chain().entries[1].digest])
        newer.silence(*self.ids(led, "a")[:few])
        new = {"witnesses": newer.witnesses(cls, "n")}
        own = [newer.chain().entries[1].digest]
        for kind, lost in ((LOSS, own), (CHANGE, [])):
            with self.unmoved(newer, r"the set \['a0'.*gives 1 of the|LEDGER_LOSS", (AdmissionHalted, EntryInvalid)):
                self.prepared(newer, kind, lost=lost, **new)
        newer.answer(*self.ids(led, "a")[:few])
        prepared = self.prepared(newer, LOSS, lost=own, **new)
        self.assertEqual(self.stages(prepared), "abdn")
        with self.watched(older, newer):
            self.admitted(newer, prepared)
        self.goes_on(newer, older)

    @each()
    def test_a_stale_copy_beside_a_redesignation_out_of_a_destroyed_set(self, led: Ledger) -> None:
        """The redesignation names a set the stale copy never heard of, and no witness of a set between holds it."""

        cls = led.cls
        for late in (False, True):
            with self.subTest(silent_only_before_the_append=late):
                older, newer = self.older(cls, "cb")
                newer.silence(*self.ids(led, "b"))
                second = newer.chain().entries[2].digest
                self.recover(newer, CHANGE, witnesses=newer.witnesses(cls, "d"))
                newer.empty(*self.ids(led, "c"))
                prepared = self.prepared(older, LOSS, lost=[second])
                self.assertEqual(sorted(self.stages(prepared)), ["a", "c", "d"])
                if late:
                    newer.silence(*self.ids(led, "d"))
                    with self.unmoved(older, r"the set \['d0'"):
                        self.admitted(older, prepared)
                    continue
                newer.silence(*self.ids(led, "d"))
                with self.unmoved(older, r"the set \['d0'"):
                    self.prepared(older, LOSS, lost=[second])
                newer.answer(*self.ids(led, "d"))
                with self.watched(older, newer):
                    self.admitted(older, prepared)
                self.goes_on(older, newer)

    @each()
    def test_a_set_that_only_the_scope_of_a_change_names(self, led: Ledger) -> None:
        """The redesignation is held at the two sets it had to reach first, and not yet at its new one. The stale copy's
        set lost the notice of the first change."""

        cls, n = led.cls, SHAPE[led.cls][0]
        older, newer = self.older(cls, "cb")
        first, second = newer.chain().entries[1:]
        newer.silence(*self.ids(led, "b"))
        prepared = self.prepared(newer, CHANGE, witnesses=newer.witnesses(cls, "d"))
        self.assertEqual(self.stages(prepared), "acbd")
        with Durable(1 + 4 * n)(), self.assertRaises(Killed):
            self.admitted(newer, prepared)
        self.assertEqual((self.holds(newer, "a"), self.holds(newer, "c")), (self.ids(led, "a"), self.ids(led, "c")))
        for w in self.ids(led, "a"):
            for path in older.at(w).directory(older.name).glob(f"{first.position:012d}-*"):
                path.unlink()
        prepared = self.prepared(older, LOSS, lost=[second.digest])
        self.assertIn("c", self.stages(prepared))
        newer.silence(*self.ids(led, "c"))
        for attempt in (lambda: self.prepared(older, LOSS, lost=[second.digest]), lambda: self.admitted(older, prepared)):
            with self.unmoved(older, r"the set \['c0'.*gives 0 of the"):
                attempt()
        with self.unmoved(older, "is no entry that was read", EntryInvalid):  # its own entry is nowhere to be read
            self.prepared(older, LOSS, lost=[first.digest, second.digest])
        named = self.named_in(older)
        self.assertEqual(set(named), {"b", "c"})
        lost = self.prepared(older, LOSS, lost=[named["c"], second.digest], witnesses=older.witnesses(cls, "e"))
        self.assertEqual([m["witnesses"][0]["id"] for m in json.loads(lost.scope)["lost"]], ["b0", "c0"])
        newer.answer(*self.ids(led, "c"))
        with self.watched(older, newer):
            self.admitted(older, prepared)
        self.goes_on(older, newer)

    @each()
    def test_a_loss_states_it_lost(self, led: Ledger) -> None:
        """The mark is on an entry this copy lost, so that a redesignation is refused."""

        older, newer = self.older(led.cls)
        newer.ordinary()
        newer.ordinary()
        newer.read()
        newer.rewind()
        newer.silence(*self.ids(led, "b"))
        own = newer.chain().entries[1].digest
        new = newer.witnesses(led.cls, "n")
        with self.unmoved(newer, "F62", EntryInvalid):
            self.prepared(newer, CHANGE, witnesses=new)
        with self.unmoved(newer, r"\['b0'.*gives 0 of the"):
            self.prepared(newer, LOSS, witnesses=new)
        with self.unmoved(newer, "none is in force: the loss names a new one", EntryInvalid):
            self.prepared(newer, LOSS, lost=[own])
        prepared = self.prepared(newer, LOSS, witnesses=new, lost=[own])
        self.assertEqual(self.stages(prepared), "abn")
        with self.watched(older, newer):
            self.admitted(newer, prepared)
        self.goes_on(newer, older)

    @each()
    def test_a_change_its_destroyed_old_set_held(self, led: Ledger) -> None:
        """The old set held the change, the new one shows that it never took effect: neither a loss nor a resolution is
        possible, and the first new set holds the redesignation, so the change is never completed (§10 S-19)."""

        cls = led.cls
        for destroyed in (True, False):
            for some in ((), ("b0",)) if cls == "HARDENED" else ((),):
                with self.subTest(destroyed=destroyed, some=some):
                    led = self.ledger(cls)
                    led.read()
                    late = self.second(led)
                    change = late.append(late.changing(late.witnesses(cls, "b")))
                    late.hold(change, *self.ids(led, "a"), *some)
                    led.silence(*self.ids(led, "a"))
                    git(led.repository, "fetch", "--quiet", str(late.repository), late.ref)
                    led.move(late.ref)  # this home's replica ends in the change too, and nobody completes it
                    side = Source(None, led.chain().entries[0].commit)
                    for kind, extra in ((LOSS, {"witnesses": led.witnesses(cls, "n")}), (RESOLUTION, {})):
                        with self.assertRaises((AdmissionHalted, EntryInvalid)):
                            led.admission().prepare_recovery(kind, self.human(), side, **extra)
                    prepared = led.admission().prepare_recovery(CHANGE, self.human(), side,
                                                                witnesses=led.witnesses(cls, "n"))
                    self.assertEqual(self.stages(prepared), "ban")
                    with self.watched(led, late):
                        self.admitted(led, prepared)
                    self.assertEqual(self.holds(led, "b"), self.ids(led, "b"))
                    if not destroyed:
                        late.answer(*self.ids(led, "a"))
                    self.start(late)
                    self.goes_on(led, late)


# -- HR21 and HR24: a record with a scope that was interrupted -----------------------------------------------------------


class Restarted(Homes):
    def cut(self, cls: str, cut: int, kind: str = LOSS) -> tuple[Ledger, Ledger, bool]:
        """A record with a scope, killed in place of durable write ``cut``; whether there was such a write."""

        older, newer = self.older(cls)
        home = older if kind == LOSS else newer
        if kind == CHANGE:
            newer.silence(*self.ids(newer, "b"))
        prepared = self.prepared(home, kind, witnesses=home.witnesses(cls, "n"))
        self.assertIsNotNone(prepared.scope)
        fired = False
        with self.watched(older, newer, cut=cut) as seen:
            try:
                self.admitted(home, prepared)
            except Killed:
                fired = True
        self.assertEqual(seen.fired, int(fired))
        return home, newer if home is older else older, fired

    def every_cut(self, cls: str, kind: str) -> None:
        cut = 0
        while True:
            with self.subTest(kind=kind, cut=cut):
                home, other, fired = self.cut(cls, cut, kind)
                if not fired:
                    break
                with self.watched(home, other):
                    self.start(home)
                length = len(home.chain().entries)
                self.assertEqual(home.chain().entries[-1].lifecycle["kind"] == kind and scope_of(
                    home.chain().entries[-1]) is not None, cut > 0)
                if cut > 0:
                    self.assertEqual((home.state(), home.read().head), ("QUALIFIED", length - 1))
                    self.goes_on(home, other)
            cut += 1
        self.assertGreater(cut, 2 * SHAPE[cls][0] * 2)

    @each()
    def test_a_loss(self, led: Ledger) -> None:
        self.every_cut(led.cls, LOSS)

    @each()
    def test_a_redesignation(self, led: Ledger) -> None:
        self.every_cut(led.cls, CHANGE)

    @each()
    def test_its_scope_is_gone(self, led: Ledger) -> None:
        home, other, _ = self.cut(led.cls, 2)
        before = self.evidence(home)
        with mock.patch.object(Scope, "decode", return_value=None):
            self.start(home)
        self.assertEqual(self.evidence(home), before)
        with self.watched(home, other):
            self.start(home)
        self.goes_on(home, other)

    @each()
    def test_a_new_set_was_found_meanwhile(self, led: Ledger) -> None:
        """Nothing more is written; the step back goes to the set that was found."""

        cls = led.cls
        for cut in (1, 3):
            with self.subTest(cut=cut):
                home, other, _ = self.cut(cls, cut)
                if cut == 3 and cls == "LOCAL_TRUST":
                    continue  # the first set holds the record by now, and the other home changes nothing over it
                change = other.append(other.changing(other.witnesses(cls, "c")))
                other.hold(change, *self.ids(led, "b"), *self.ids(led, "c"))
                before = self.evidence(home)
                with self.assertRaisesRegex(AdmissionHalted, "step back|--head") as halted:
                    home.admission().held_head()
                self.assertEqual(self.evidence(home), before)
                genesis = home.chain().entries[0].commit
                self.assertIn(f"recover LEDGER_LOSS --ledger {home.name} --head {genesis}", str(halted.exception))
                prepared = self.prepared(home, LOSS, head=genesis)
                self.assertEqual(self.stages(prepared)[-1], "c")
                with self.watched(home, other):
                    self.admitted(home, prepared)
                self.goes_on(home, other)

    @each()
    def test_a_set_stated_lost_answers_again(self, led: Ledger) -> None:
        older, newer = self.older(led.cls)
        ids = self.ids(led, "b")
        newer.silence(*ids)
        prepared = self.prepared(older, LOSS, lost=[newer.chain().entries[1].digest])
        with Durable(1)(), self.assertRaises(Killed):
            self.admitted(older, prepared)
        newer.answer(*ids)
        before = self.evidence(older)
        self.start(older)
        self.assertEqual(self.evidence(older), before)
        with self.watched(older, newer):
            self.recover(older, LOSS, head=older.chain().entries[0].commit)
        self.goes_on(older, newer)


    @each()
    def test_it_answers_again_while_the_loss_is_provisional(self, led: Ledger) -> None:
        """The first set lost what it showed of the change, so the older copy reads its loss as the next entry of a
        qualified ledger. A start does not complete it, for the set stated lost is there, and so the step back is open."""

        older, newer = self.older(led.cls)
        ids = self.ids(led, "b")
        newer.silence(*ids)
        prepared = self.prepared(older, LOSS, lost=[newer.chain().entries[1].digest])
        with Durable(1)(), self.assertRaises(Killed):
            self.admitted(older, prepared)
        for w in self.ids(led, "a"):
            for path in older.at(w).directory(older.name).glob("000000000001-*"):
                path.unlink()
        held = older.admission().qualification(older.chain())
        self.assertEqual((held.state, held.head, held.provisional), ("QUALIFIED", 0, 1))
        newer.answer(*ids)
        before = self.evidence(older)
        self.start(older)
        self.assertEqual(self.evidence(older), before)
        prepared = self.prepared(older, LOSS, head=older.chain().entries[0].commit)
        self.assertEqual(self.stages(prepared), "ab")
        self.admitted(older, prepared)
        self.goes_on(older, newer)


# -- HR25: stepping back -------------------------------------------------------------------------------------------------


class Back(Homes):
    """An unfinished record that no start completes: a new one goes on from the entry before it."""

    def back(self, led: Ledger, kind: str, kept, dropped, *others: Ledger, **kw) -> None:
        """Stepped back to ``kept`` with a record of ``kind``, which has the dropped side as its second parent."""

        with self.unmoved(led, "step back"):
            led.ordinary()
        prepared = self.prepared(led, kind, head=kept.commit, **kw)
        self.assertIn(dropped.digest, [a["digest"] for a in prepared.showing["abandoned"]])
        with self.watched(led, *others):
            position = self.admitted(led, prepared)
        self.assertEqual((position, led.chain().entries[-1].parents), (kept.position + 1, (kept.commit, dropped.commit)))
        self.goes_on(led, *others)

    @each()
    def test_from_a_redesignation(self, led: Ledger) -> None:
        """Its new set is gone for good, or its old set shows another head since. The entry kept is admitted or not."""

        cls = led.cls
        for why in ("gone", "head"):
            for held in (True, False):
                with self.subTest(why=why, held=held):
                    led = self.ledger(cls)
                    led.read()
                    kept = self.grow(led) if held else led.append()
                    change = led.append(led.changing(led.witnesses(cls, "b")))
                    if why == "gone":
                        led.silence(*self.ids(led, "b"))
                        with self.unmoved(led, "gives 0 of the"):
                            self.prepared(led, LOSS, head=kept.commit)
                        self.start(led)
                        self.back(led, LOSS, kept, change, lost=[change.digest])
                        continue
                    other = self.second(led)
                    other.rewind(1 if held else 2)
                    other.hold(other.append(), *self.ids(led, "a"))
                    self.back(led, LOSS, kept, change, other)

    @each()
    def test_from_a_loss(self, led: Ledger) -> None:
        """One that names a new set, and one that does not: its first set shows another head since."""

        cls = led.cls
        for new in (True, False):
            with self.subTest(new=new):
                led = self.ledger(cls)
                led.read()
                x = led.stray()
                led.forget_mark()
                other = self.second(led)
                loss = led.append(led.loss(**({"witnesses": led.witnesses(cls, "b")} if new else {})))
                other.hold(other.append(), *self.ids(led, "a"))
                kept = led.chain().entries[0]
                with self.unmoved(led, "is not shown admitted"):
                    self.prepared(led, LOSS)
                self.back(led, LOSS, kept, loss, other)
                self.assertIn(x.digest, [a["digest"] for a in led.chain().entries[1].lifecycle["fields"]["abandoned"]])

    @each(*QUORUMS)
    def test_from_a_redesignation_that_its_set_held(self, led: Ledger) -> None:
        """Out of a destroyed set; its new set's quorum held it, and one of those is silent now: it may have been
        admitted, so a loss leaves it, and must be held by its set too."""

        cls, (n, q_a, _, _) = led.cls, SHAPE[led.cls]
        led.read()
        led.silence(*self.ids(led, "a"))
        prepared = self.prepared(led, CHANGE, witnesses=led.witnesses(cls, "b"))
        with Durable(1)(), self.assertRaises(Killed):
            self.admitted(led, prepared)
        checkpoint = led.admission()._checkpoint(led.chain(), led.chain().entries[1])
        for w in self.ids(led, "b")[:q_a]:
            write_checkpoint(led.at(w), checkpoint)
        other = self.second(led)
        led.silence("b0")
        other.hold(other.append(), "b1")  # another host's entry over it: no start completes it here
        genesis, change = led.chain().entries
        self.assertNotEqual(led.state(), "QUALIFIED")
        new = {"witnesses": led.witnesses(cls, "n"), "lost": [genesis.digest]}
        with self.unmoved(led, "LEDGER_LOSS", (AdmissionHalted, EntryInvalid)):
            self.prepared(led, CHANGE, head=genesis.commit, witnesses=new["witnesses"])
        self.back(led, LOSS, genesis, change, other, **new)
        self.assertEqual([w for w in led.holders(1) if w[0] == "b"], self.ids(led, "b")[1:])

    @each(*QUORUMS)
    def test_from_a_resolution_whose_head_was_admitted(self, led: Ledger) -> None:
        """The way out that part H1b still owed: a loss that names the resolution and the head."""

        led.read()
        x = led.stray("a0")
        resolution = led.append(led.resolution())
        led.hold(x)
        kept = led.chain().entries[0]
        with self.unmoved(led, "a LEDGER_LOSS, not a FORK_RESOLUTION"):
            self.prepared(led, RESOLUTION, head=kept.commit)
        self.back(led, LOSS, kept, resolution)
        self.assertIn(x.digest, [a["digest"] for a in led.chain().entries[1].lifecycle["fields"]["abandoned"]])

    @each()
    def test_not_where_a_start_completes_it(self, led: Ledger) -> None:
        cls = led.cls
        led.read()
        change = led.append(led.changing(led.witnesses(cls, "b")))
        for held in ((), self.ids(led, "a")):
            if held:
                led.hold(change, *held)
            with self.unmoved(led, "the next ordinary start completes it"):
                self.prepared(led, RESOLUTION, head=led.chain().entries[0].commit)
        self.start(led)
        self.assertEqual((led.state(), led.read().head), ("QUALIFIED", 1))
        with self.unmoved(led, "drops the unfinished recovery records", (AdmissionHalted, EntryInvalid)):
            self.prepared(led, LOSS, head=led.chain().entries[0].commit)

    @each()
    def test_a_loss_after_a_destroyed_own_set(self, led: Ledger) -> None:
        """The own set is destroyed, and the new set of the loss too; the mark is on the suffix that was lost."""

        cls = led.cls
        led.read()
        kept = self.grow(led)
        self.grow(led)
        led.read()
        led.rewind()
        led.silence(*self.ids(led, "a"))
        own = led.chain().entries[0].digest
        prepared = self.prepared(led, LOSS, witnesses=led.witnesses(cls, "b"), lost=[own])
        with Durable(1)(), self.assertRaises(Killed):
            self.admitted(led, prepared)
        loss = led.chain().entries[-1]
        led.silence(*self.ids(led, "b"))
        self.start(led)
        new = {"witnesses": led.witnesses(cls, "n")}
        for lost in ([], [own], [loss.digest]):
            with self.assertRaises((AdmissionHalted, EntryInvalid)):
                self.prepared(led, LOSS, head=kept.commit, lost=lost, **new)
        self.back(led, LOSS, kept, loss, lost=[own, loss.digest], **new)

    @each()
    def test_a_loss_that_had_to_reach_a_set_now_silent(self, led: Ledger) -> None:
        """The set stays bound, after one step back and after two (§10 S-19)."""

        older, newer = self.older(led.cls)
        ids = self.ids(led, "b")
        for steps in range(3):
            prepared = self.prepared(older, LOSS, head=older.chain().entries[0].commit if steps else None,
                                     witnesses=older.witnesses(led.cls, f"{'nmk'[steps]}"))
            self.assertIn("b", self.stages(prepared))
            with Durable(1)(), self.assertRaises(Killed):
                self.admitted(older, prepared)
            newer.silence(*ids)
            before = self.evidence(older)
            self.start(older)
            self.assertEqual(self.evidence(older), before, "nothing is written while that set is silent")
            with self.unmoved(older, r"\['b0'.*gives 0 of the"):
                self.prepared(older, LOSS, head=older.chain().entries[0].commit)
            newer.answer(*ids)
            stray = self.second(newer)  # so that no start completes it
            stray.hold(stray.append(), *ids)
        self.back(older, LOSS, older.chain().entries[0], older.chain().entries[1], newer)

    @each()
    def test_the_command_that_is_named(self, led: Ledger) -> None:
        """Another home's change is held at the first set, and only its own set shows that it never took effect (HR26)."""

        led.read()
        other = self.second(led)
        led.append(led.changing(led.witnesses(led.cls, "n")))
        change = other.append(other.changing(other.witnesses(led.cls, "b")))
        other.hold(change, "a0")
        for attempt in (lambda: led.admission().held_head(), lambda: self.prepared(led, LOSS)):
            with self.assertRaises(AdmissionHalted) as halted:
                attempt()
            command = str(halted.exception).split("ssds admission recover ")[1].split()
            self.assertEqual((command[0], command[3], command[4]), (RESOLUTION, "--head", led.chain().entries[0].commit))
        with self.unmoved(led, "takes a FORK_RESOLUTION, not a LEDGER_LOSS"):
            self.prepared(led, LOSS, head=command[4])
        with self.watched(led, other):
            self.recover(led, command[0], head=command[4])
        self.goes_on(led, other)

    @each()
    def test_a_retirement_that_the_command_would_meet(self, led: Ledger) -> None:
        """Only the other home's new set shows it, so it is met where the command is worked out: it refuses (HR12)."""

        led.read()
        other = self.second(led)
        led.append(led.changing(led.witnesses(led.cls, "n")))
        change = other.append(other.changing(other.witnesses(led.cls, "b")))
        other.hold(change, "a0")
        write_retirement(other.at("b0"), self.signed(other))
        for attempt in (lambda: led.admission().held_head(), lambda: self.prepared(led, LOSS)):
            before = self.evidence(led)
            with self.assertRaises(RetirementRefused) as refused:
                attempt()
            self.assertNotIn("ssds admission recover", str(refused.exception))
            self.assertEqual(self.evidence(led), before)

    @each()
    def test_two_unfinished_changes(self, led: Ledger) -> None:
        """As an older SSDS could leave them: the first was admitted once, or nothing would have followed it."""

        led.read()
        kept = led.chain().entries[0]
        first = led.append(led.changing(led.witnesses(led.cls, "b")))
        second = led.append(led.changing(led.witnesses(led.cls, "c")))
        reading = led.admission()._compared(Source(None, kept.commit), recovery=True).reading
        self.assertEqual([(n["digest"], n["status"]) for n in reading.named],
                         [(first.digest, "POSSIBLY_ADMITTED"), (second.digest, "PROVED_NEVER_ADMITTED")])

    @each()
    def test_what_two_dropped_records_had_left(self, led: Ledger) -> None:
        """The second step back still counts the first dropped record and the head it had left, though no witness shows
        them any more, and refuses where the chain of the first cannot be read."""

        led.read()
        kept, x = led.chain().entries[0], led.stray("a0")
        led.forget_mark()
        first = led.append(led.loss(witnesses=led.witnesses(led.cls, "b")))
        lost = [first.digest]
        led.silence(*self.ids(led, "b"))
        prepared = self.prepared(led, LOSS, head=kept.commit, witnesses=led.witnesses(led.cls, "c"), lost=lost)
        with Durable(1)(), self.assertRaises(Killed):
            self.admitted(led, prepared)
        second = led.chain().entries[1]
        led.silence(*self.ids(led, "c"))
        next(led.at("a0").directory(led.name).glob(f"*{x.digest[7:]}*.json")).unlink()
        new = {"witnesses": led.witnesses(led.cls, "d")}
        real = Admission._side

        def side(admission, chain, commit, repository):
            return None if commit == first.commit else real(admission, chain, commit, repository)

        with mock.patch.object(Admission, "_side", side), \
                self.unmoved(led, "what the LEDGER_LOSS at 1 was appended over cannot be read"):
            self.prepared(led, LOSS, head=kept.commit, lost=[second.digest], **new)
        prepared = self.prepared(led, LOSS, head=kept.commit, lost=[*lost, second.digest], **new)
        self.assertEqual({a["digest"] for a in prepared.showing["abandoned"]}, {x.digest, first.digest, second.digest})
        self.admitted(led, prepared)
        self.goes_on(led)

    @each()
    def test_a_redesignation_whose_earlier_set_is_destroyed_too(self, led: Ledger) -> None:
        cls, (n, q_a, r, f) = led.cls, SHAPE[led.cls]
        for held, silent in ((0, 0), (1, 0), (2, 0), (1, 1)):
            if held and cls == "LOCAL_TRUST" or held == 2 and cls != "HARDENED":
                continue
            with self.subTest(held=held, silent=silent):
                older, newer = self.older(cls)
                newer.silence(*self.ids(led, "b"))
                prepared = self.prepared(newer, CHANGE, witnesses=newer.witnesses(cls, "n"))
                with Durable(1 + 2 * n)(), self.assertRaises(Killed):
                    self.admitted(newer, prepared)
                dropped = newer.chain().entries[2]
                checkpoint = newer.admission()._checkpoint(newer.chain(), dropped)
                newer.silence(*self.ids(led, "a"))
                if held:
                    for w in self.ids(led, "n")[:held]:
                        write_checkpoint(newer.at(w), checkpoint)
                if silent:
                    newer.silence(self.ids(led, "n")[-1])
                genesis, kept = newer.chain().entries[:2]
                new = {"witnesses": newer.witnesses(cls, "m")}
                never = held + silent + f < q_a
                with self.assertRaises((AdmissionHalted, EntryInvalid)):
                    self.prepared(newer, CHANGE, head=kept.commit, **new)
                with self.assertRaises((AdmissionHalted, EntryInvalid)):  # its new set stated lost: a loss's to say
                    self.prepared(newer, CHANGE, head=kept.commit, lost=[genesis.digest, dropped.digest], **new)
                if never:
                    prepared = self.prepared(newer, CHANGE, head=kept.commit, lost=[genesis.digest], **new)
                    self.assertEqual(json.loads(prepared.scope)["statement"], LOST_AND_LEFT)
                    with self.watched(older, newer):
                        self.admitted(newer, prepared)
                else:
                    with self.unmoved(newer, "a LEDGER_LOSS, not a WITNESS_SET_REDESIGNATION|LEDGER_LOSS carries that"):
                        self.prepared(newer, CHANGE, head=kept.commit, lost=[genesis.digest], **new)
                    with self.watched(older, newer):
                        self.recover(newer, LOSS, head=kept.commit, lost=[genesis.digest, kept.digest], **new)
                self.goes_on(newer, older)


# -- finding F-H-10: what a loss leaves at the sets on its way ------------------------------------------------------------


class Twice(Homes):
    """Two older copies recover one after the other, each to a set of its own."""

    def scene(self, cls: str, kind: str, relay: bool) -> tuple[Ledger, Ledger, Ledger, str]:
        """``late`` has an unfinished change: no witness holds it or one of the old set does, or, before a ``relay``, all
        of the old set and one of the new one, among whose witnesses alone it is relayed (§23.3). ``one`` recovers to a
        set of its own (a resolution stays where it is); then the change is relayed, or its home goes on."""

        late = self.ledger(cls)
        late.read()
        if kind == LOSS:
            late.stray()
        late.forget_mark()
        one, two = self.second(late), self.second(late)
        change = late.append(late.changing(late.witnesses(cls, "b")))
        if relay:
            late.hold(change, *self.ids(late, "a"), "b0")
        elif cls != "LOCAL_TRUST" or kind == RESOLUTION:
            late.hold(change, "a0")
        new = {"witnesses": one.witnesses(cls, "c")} if kind == LOSS else {}
        self.recover(one, kind, **new)
        self.current(late, one, two)
        if kind == RESOLUTION:  # it changes no set, and leaves its notice at the one it had to reach (HR17)
            digest = one.chain().entries[1].digest
            for w in self.ids(late, "b"):
                self.assertEqual(len([p for p in one.at(w).directory(one.name).glob("*.notice") if digest[7:] in p.name]), 1)
        if relay:
            late.hold(change, *self.ids(late, "b"))
        else:
            with self.watched(late, one, two):
                self.start(late)
        return late, one, two, "c" if kind == LOSS else "a"

    @each()
    def test_the_second_is_held_where_the_first_is_current(self, led: Ledger) -> None:
        for kind in (LOSS, RESOLUTION):
            for relay in (False,) if led.cls == "LOCAL_TRUST" else (True, False):
                with self.subTest(kind=kind, relay=relay):
                    late, one, two, first = self.scene(led.cls, kind, relay)
                    self.goes_on(one, late, two)
                    with self.watched(late, one, two):
                        self.recover(two, LOSS, witnesses=two.witnesses(led.cls, "d"))
                    self.assertEqual(self.holds(two, first), self.ids(led, first))
                    self.goes_on(two, late, one)

    @each(*QUORUMS)
    def test_a_lost_set_that_only_the_first_ones_scope_names(self, led: Ledger) -> None:
        """The one witness that showed the change is gone, and the new set of that change too. The refusal itself says how
        the set is named, and the loss is admitted once it is stated lost."""

        late, one, two, _ = self.scene(led.cls, LOSS, False)
        two.silence("a0", *self.ids(led, "b"))
        named = self.named_in(two)
        self.assertEqual(set(named), {"b"})
        prepared = self.prepared(two, LOSS, lost=[named["b"]])
        self.assertEqual((self.stages(prepared), json.loads(prepared.scope)["statement"]), ("ac", LOST))
        with self.watched(late, one, two):
            self.admitted(two, prepared)
        self.goes_on(two, one, late)

    @each()
    def test_the_home_of_the_change_recovers(self, led: Ledger) -> None:
        """It brings the first loss's copy back, or takes a loss of its own, which that one's set must hold."""

        for how in ("restore", "loss"):
            with self.subTest(how=how):
                late, one, two, _ = self.scene(led.cls, LOSS, False)
                with self.watched(late, one, two):
                    if how == "restore" and led.cls != "LOCAL_TRUST":
                        late.admission().restore(Source(one.repository))
                    elif how == "restore":  # no witness held the change, so the first loss does not name it
                        self.recover(late, RESOLUTION, one.repository)
                    else:
                        self.recover(late, LOSS, head=late.chain().entries[0].commit,
                                     witnesses=late.witnesses(led.cls, "d"))
                        self.assertEqual(self.holds(late, "c"), self.ids(led, "c"))
                self.goes_on(late, one, two)

    @each()
    def test_the_first_ones_set_is_destroyed(self, led: Ledger) -> None:
        """Its home does not change the witnesses past the second one, which another set shows."""

        late, one, two, _ = self.scene(led.cls, LOSS, False)
        one.read()
        self.recover(two, LOSS, witnesses=two.witnesses(led.cls, "d"))
        second = two.chain().entries[1]
        one.silence(*self.ids(led, "c"))
        with self.unmoved(one, second.digest, (AdmissionHalted, EntryInvalid)):
            self.prepared(one, CHANGE, witnesses=one.witnesses(led.cls, "e"))
        if led.cls != "LOCAL_TRUST":  # nor where only a set that its loss names shows it, and no entry put in force
            one.silence(*self.ids(led, "a"))
            with self.unmoved(one, second.digest, (AdmissionHalted, EntryInvalid)):
                self.prepared(one, CHANGE, witnesses=one.witnesses(led.cls, "f"))
            one.answer(*self.ids(led, "a"))
        one.admission().restore(Source(two.repository))
        self.goes_on(one, two, late)

    @each()
    def test_the_second_one_is_still_being_written(self, led: Ledger) -> None:
        """It has reached the first set alone. Another home's change of witnesses is held there before the new set."""

        late, one, two, _ = self.scene(led.cls, LOSS, False)
        one.read()
        prepared = self.prepared(two, LOSS, witnesses=two.witnesses(led.cls, "d"))
        with self.watched(late, one, two, cut=1 + 2 * SHAPE[led.cls][0]):
            with self.assertRaises(Killed):
                self.admitted(two, prepared)
        one.silence(*self.ids(led, "c"))
        with self.watched(late, one, two) as seen:
            self.recover(one, CHANGE, witnesses=one.witnesses(led.cls, "e"))
        written = "".join(dict.fromkeys(w[0] for what, w in seen.done if what == "checkpoint"))
        self.assertEqual((written[-1], set(written)), ("e", {"a", "d", "e"} | set(written) & {"b"}))
        with self.watched(late, one, two):
            self.start(two)
        self.goes_on(one, late, two)

    @each()
    def test_a_set_that_only_a_settled_change_names(self, led: Ledger) -> None:
        """The ledger's own set still shows the change that the resolution abandoned. Its new set is retired, and a
        planned change of witnesses does not ask it (§10 S-21)."""

        _, one, _, _ = self.scene(led.cls, RESOLUTION, False)
        one.ordinary()
        one.silence(*self.ids(led, "b"))
        prepared = self.prepared(one, CHANGE, witnesses=one.witnesses(led.cls, "e"))
        self.assertEqual((self.stages(prepared), prepared.record["refs"]), ("ae", []))
        self.admitted(one, prepared)
        self.goes_on(one)

    @each()
    def test_the_first_ones_set_is_retired(self, led: Ledger) -> None:
        """After the second loss and more entries, a planned change asks nothing of the sets before and needs no
        statement (§10 S-21)."""

        late, one, two, _ = self.scene(led.cls, LOSS, False)
        self.recover(two, LOSS, witnesses=two.witnesses(led.cls, "d"))
        two.ordinary()
        two.silence(*self.ids(led, "a"), *self.ids(led, "b"), *self.ids(led, "c"))
        prepared = self.prepared(two, CHANGE, witnesses=two.witnesses(led.cls, "e"))
        self.assertEqual((self.stages(prepared), prepared.record["refs"]), ("de", []))
        self.admitted(two, prepared)
        self.goes_on(two, late, one)


# -- HR20, HR25: another home completes its change while this one recovers -------------------------------------------------


class Late(Homes):
    def race(self, cls: str, kind: str, at: int) -> bool:
        """The other home starts, and completes its change if it may, just before step ``at`` of this one's recovery: a
        reading, or a durable write. Whether there was such a step."""

        led = self.ledger(cls)
        led.read()
        other = self.second(led)
        change = other.append(other.changing(other.witnesses(cls, "b")))
        other.hold(change, "a0")
        kw, away = {}, []
        if kind == CHANGE:  # too few of the old set answer, but while the other home goes on
            git(led.repository, "fetch", "--quiet", str(other.repository), other.ref)
            led.move(other.ref)
            away = self.ids(led, "a")[SHAPE[cls][2] - 1:]
            kw = {"witnesses": led.witnesses(cls, "n"), "head": led.chain().entries[0].commit}
            led.silence(*away)
        steps, was, busy = [0], set(), [False]

        def step() -> None:
            if busy[0]:
                return
            if steps[0] == at:
                busy[0] = True
                led.answer(*away)
                self.start(other)
                was.update(digest for _, digest in self.current(led, other))
                led.silence(*away)
                busy[0] = False
            steps[0] += 1

        look = Admission._look

        def looking(*args, **kw):
            step()
            return look(*args, **kw)

        durable = Durable(after=lambda write: was.update(d for _, d in self.current(led, other)))
        watched = durable._watched

        def before(real, name):
            inner = watched(real, name)

            def write(*args, **kw):
                step()
                return inner(*args, **kw)
            return write

        durable._watched = before
        position = None
        with mock.patch.object(Admission, "_look", looking), durable(), \
                contextlib.suppress(AdmissionHalted, EntryInvalid):
            position = self.recover(led, kind, **kw)
        self.done += position is not None
        led.answer(*away)
        if position is not None:
            named = {a["digest"] for a in abandonments(led.chain().entries[position])}
            self.assertEqual(named & was, set(), "an entry that was current is abandoned by a loss alone")
        for home in (other, led, other):
            self.start(home)
            self.current(led, other)
        return steps[0] > at

    def races(self, cls: str, kind: str) -> None:
        at = self.done = 0
        while self.race(cls, kind, at):
            at += 1
        self.assertGreater(at, 4)
        self.assertTrue(0 < self.done < at, "it stops the record at some steps and not at others")

    @each()
    def test_a_resolution(self, led: Ledger) -> None:
        self.races(led.cls, RESOLUTION)

    @each()
    def test_a_redesignation(self, led: Ledger) -> None:
        self.races(led.cls, CHANGE)


# -- HR26: the commands --------------------------------------------------------------------------------------------------


class Commands(Homes):
    signed_in = h1c.Commands.signed_in

    @contextlib.contextmanager
    def at(self, led: Ledger):
        """The commands in ``led``'s home, whose witnesses only a fixture may reach."""

        def run(*command, code: int = 0) -> str:
            result = CliRunner().invoke(cli.app, ["admission", *map(str, command), "--ledger", led.name])
            if isinstance(result.exception, Killed):
                raise result.exception
            self.assertEqual(result.exit_code, code, result.output + repr(result.exception))
            return result.output

        with mock.patch.object(cli.Composition, "admission", lambda composition: led.admission()), \
                mock.patch.object(cli, "ssds_home", lambda: led.home.root):
            yield run

    def file(self, model: dict):
        path = self.root / "new-set.json"
        path.write_text(json.dumps(model))
        return path

    @each("LOCAL_TRUST", "TEAM")
    def test_a_loss_and_a_step_back(self, led: Ledger) -> None:
        cls = led.cls
        older, newer = self.older(cls)
        actor = ("--actor", self.human())
        with self.at(older) as run:
            newer.silence(*self.ids(led, "b"))
            first = newer.chain().entries[1]
            self.assertIn("--from", run("recover", LOSS, *actor, code=1))
            out = run("recover", LOSS, *actor, "--lost", first.digest, "--witnesses",
                      self.file(older.witnesses(cls, "n")))
            self.assertIn(LOST, out)
            self.assertRegex(out, rf"  {', '.join(self.ids(led, 'b'))} .*; STATED LOST; it need not hold the record")
            self.assertIn(cli.KEEP_REPLACED, out)
            self.assertIn(f"  1 {first.digest} to {', '.join(self.ids(led, 'b'))}: ITS_SET_IS_STATED_LOST", out)
            directory = self.signed_in(out)
            self.assertTrue((directory / "scope.json").is_file())
            with Durable(1)(), self.assertRaises(Killed):
                run("recover", "--admit", directory)
            older.silence(*self.ids(led, "n"))
            before = self.evidence(older)
            with self.assertRaises(AdmissionHalted) as halted:
                older.admission().held_head()
            self.assertEqual(self.evidence(older), before)
            command = str(halted.exception).split("ssds admission ")[1].split(" --actor")[0].split()
            loss = older.chain().entries[1]
            self.assertEqual(command, ["recover", LOSS, "--ledger", older.name, "--head", older.chain().entries[0].commit])
            out = run("recover", LOSS, *actor, "--head", command[-1], "--lost", first.digest, "--lost", loss.digest)
            self.assertIn("a step back, which drops the entries after it", out)
            report = json.loads(run("recover", "--admit", self.signed_in(out)))
            self.assertEqual((report["admitted"], report["position"]), (LOSS, 1))
        self.goes_on(older, newer)

    @each("LOCAL_TRUST", "TEAM")
    def test_what_is_said_of_replaced_witnesses(self, led: Ledger) -> None:
        """Also where a loss takes over a set that is in force already, and not where the chain's own stays."""

        older, _ = self.older(led.cls)
        with self.at(older) as run:
            self.assertIn(cli.KEEP_REPLACED, run("recover", LOSS, "--actor", self.human()))
        led.read()
        led.stray()
        with self.at(led) as run:
            self.assertNotIn(cli.KEEP_REPLACED, run("recover", LOSS, "--actor", self.human()))

    @each("LOCAL_TRUST", "TEAM")
    def test_a_planned_change(self, led: Ledger) -> None:
        led.read()
        with self.at(led) as run:
            for bad in ("[]", "{", json.dumps({**led.witnesses(led.cls, "b"), "more": 1})):
                path = self.root / "bad.json"
                path.write_text(bad)
                before = self.evidence(led)
                run("recover", CHANGE, "--actor", self.human(), "--witnesses", path, code=1)
                self.assertEqual(self.evidence(led), before)
            out = run("recover", CHANGE, "--actor", self.human(), "--witnesses",
                            self.file(led.witnesses(led.cls, "b")))
            self.assertIn(cli.KEEP_REPLACED, out)
            self.assertNotIn(cli.CHANGE_NOT_RULED_OUT, out)
            self.assertIn("abandons for good: nothing\n", out)
            self.assertNotIn(cli.OWN_SET_SILENT, out)
            directory = self.signed_in(out)
            self.assertFalse((directory / "scope.json").exists())
            report = json.loads(run("recover", "--admit", directory))
        self.assertEqual((report["admitted"], report["position"]), (CHANGE, 1))
        self.assertEqual(in_force(led.chain()).witnesses[0].id, "b0")
        led.silence(*self.ids(led, "b"))
        with self.at(led) as run:
            out = run("recover", CHANGE, "--actor", self.human(), "--witnesses", self.file(led.witnesses(led.cls, "c")))
            self.assertIn(cli.OWN_SET_SILENT, out)
            self.assertIn(cli.CHANGE_NOT_RULED_OUT, out)
        led.answer(*self.ids(led, "b"))
        self.goes_on(led)


if __name__ == "__main__":
    unittest.main()
