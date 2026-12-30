"""Gate-lift L9d, slice 7: A10 §7 #24's whole-ledger replay with every cache discarded (the L9d detailing draft,
revision 2: reading L9d-R17, slice table L9d-R15, build-entry check 8, "Tests owed" row T21; A9-G12).

Owner text (A10 §7 #24, ``qualification/ssds80/MANUAL-AMENDMENT-A10-PROPOSAL-SSDS-8.0-PROJECT-ENGINEERING-MEMORY.md``):
every mechanical case runs "at the real reader, derivation, conformance, Admission and interface owners, with the
derived index discarded and replay identical". L9d-R17 widens l2f's ``Replay`` (``test_gate_lift_l2f.py:300-346``) and
l3d's ``Revalidation.test_identical_with_caches_discarded`` (``test_gate_lift_l3d.py:317-330``) from one request to
every ledger slices 4-6 build.

The ledgers are exactly the tested ones: each builder listed in ``BUILDERS`` of ``test_gate_lift_l9d_pem_foreign``
(slice 4), ``test_gate_lift_l9d_pem_local`` (slice 5) and ``test_gate_lift_l9d_memory_integration`` (slice 6) is run
with no checkpoint callback (N8). Only the builder classes are used, through their modules' ``BUILDERS``; no test
class of theirs is imported into this module, so no inherited ``test_`` method reruns here. Each builder is
instantiated as its own fixture, its ``setUp`` run and its build method called; the fixture's cleanups run after.

What "discarded" means (L9d-R17): instance caches go with their objects,
so replay uses new ``Admission``, ``derive(read_chain(...))``, ``History`` and ``Session`` objects over the same ledger
bytes; every ``functools`` cache of a loaded ``ssds`` module (the two content-keyed module caches
``content/lines.py:58`` and ``content/structure.py:51``, and the method caches keyed by their instance) is cleared
with ``cache_clear()``; and the one module-level cache that is not a ``functools`` one, ``analyzers/python.py``'s
``_imports_retained`` (keyed by path and the bytes' SHA-256, read by ``derivation/s0.py`` and
``derivation/conformance.py``), is emptied too (the slice 7 check's F1). Phase G 13b moved ``comment_bodies`` and the
content view's identity caches onto ``content/store.py``'s memos and added the process-wide blob store; both are
emptied too, with the store's own ``empty`` (GR57's pressure path). No production caller passes
``derive(..., checkpoint=)``; (b) passes one to compare.

(a) At each recorded ``ADMISSION`` entry, the stored request (the request the build submitted to ``Admission.admit``,
recorded by a pass-through spy, since the ledger stores the decision, not the request) is decided again by a fresh
``Admission`` through its public entrypoint ``admit(request, obs)``, with its inputs pinned (N6):
- the prefix chain and entries read from the ledger repository at the entry's predecessor (``read_chain(...,
  head=...)``);
- ``observed`` the entry's recorded ``obs`` (no publisher is composed, so ``obs`` is the caller's: R93), never a live
  ref;
- trees read from the product repository and, failing that, from the ledger repository, which retains fence and
  integration commits (R95; ``SignedOffer.trees``' fallback); the graph reader over the ledger repository
  (``HomeAccess.ancestry``) and the product's parent reader, each composed exactly where the recording composition
  composed one;
- no publisher and no clock.
The fresh Admission's writes are cut at their edges, so nothing is written and the decision is captured instead:
``held_head`` is the pinned prefix; ``commit`` (the append) raises ``Captured`` with the entry it would append;
``absorb`` and ``_fence`` (an entry before this one) fail the replay; ``_retain`` checks that the ledger repository
already holds each commit, imports nothing and returns them; ``_make_available`` is not cut: it reads by identity
(``cat-file -e``) and would fetch only a missing commit, which check 8 flags as a violation (the check's F3);
``_integration_commit`` writes nothing (``C_n``'s
materializing is the publication step, which (a) excludes). Everything between, ``validate`` (steps 1-3) and the
decision's own post-processing (cascade, salvage, the entry's fields), is production's, unchanged. The captured entry's
decision, reasons and refused codes, then the whole entry (all but its ``incarnation_id``, a fresh incarnation's) and
its stored objects, equal the recorded ones. Entries whose recorded outcome depends on the publication step
(``ABSORPTION`` entries, fences, ``PublicationWaiting``) and lifecycle entries are not revalidated by (a); (b) replays
them by derivation, which reads only the ledger.

Build-entry check 8 (``Admission.validate`` reads no input beyond the pinned ones) is run on every replayed ``validate``
call: ``Inputs`` records, while ``validate`` runs, every subprocess (each must be a ``git`` read, in the product or the
ledger repository, of objects named by full identity: never a ref, ``HEAD`` or a name), every clock read through the
``time``/``datetime`` bindings of the loaded ``ssds`` modules, every ``Publisher`` call and every file opened; any is a
violation. The same is asserted over the whole replayed decision. Not covered dynamically: environment reads (the Git
wrappers pass ``PATH``/``HOME`` to the subprocess, process plumbing, not a decision input).

(b) l2f's ``everything(w)`` (here widened: ``queries.memory`` over every subject unit and every derived obligation of
the ledger instead of l2f's two fixture units) is equal across a fresh derivation, checkpoint-resumed derivations and a
second fresh derivation, each after the caches are discarded; and ``Session.status``, ``inspect``, ``open_task`` (every
task the Dispatcher's journal holds) and ``ask("memory", ...)`` (every subject unit and obligation) are equal on a
``Session`` made before the caches are discarded and a new one made after; ``everything`` of the fresh ``Session``'s
presented workflow equals the fresh derivation's where it presents the chain's last readable position. Where a no-
callback build leaves the journal without an issued task (slices 5 and 6 issue theirs only in checkpoint read-outs,
``issued_brief``), slice 7 issues the same Dispatcher step those read-outs make, ``brief_for`` then ``issue`` (R99),
for each task ``schedule.ready`` offers at the head, so ``open_task`` has a task to replay; this writes the
Dispatcher's journal only, never the ledger.

No real ledger, SSDS home or governed product repository is read or written (F1): every ledger is a builder's scratch
fixture.
"""

from __future__ import annotations

import builtins
import contextlib
import copy
import datetime as _datetime
import functools
import io
import json
import re
import subprocess
import sys
import time as _time
import unittest
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable
from unittest import mock

from ssds.admission import engine
from ssds.admission.engine import Admission
from ssds.admission.publish import Publisher
from ssds.cli import HomeAccess
from ssds.content import ancestry as graph_of
from ssds.content import read_tree
from ssds.content.git import GitReadError, commit_parents
from ssds.derivation import Workflow, derive, queries
from ssds.derivation.history import History
from ssds.derivation.pem import Bindings
from ssds.dispatcher.journal import Journal
from ssds.dispatcher.schedule import NotIssuable, brief_for, issue, ready
from ssds.interface.operations import Session
from ssds.ledger.read import read_chain

from . import test_briefs
from . import test_gate_lift_l9d_memory_integration as slice6
from . import test_gate_lift_l9d_pem_foreign as slice4
from . import test_gate_lift_l9d_pem_local as slice5

DOCTRINE = slice5.DOCTRINE  # the fixture rulesets pin no doctrine (slices 4-6 render with a doctrine reading nothing)

#: every builder slices 4-6 export, in their own order: (slice, name, builder class, build method, keyword arguments)
REPLAYED = tuple((n, *b) for n, module in ((4, slice4), (5, slice5), (6, slice6)) for b in module.BUILDERS)


# =====================================================================================================================
# Caches


def ssds_modules() -> list[Any]:
    return [m for name, m in list(sys.modules.items())
            if m is not None and (name == "ssds" or name.startswith("ssds."))]


def caches() -> list[Any]:
    """Every ``functools`` cache of a loaded ``ssds`` module: module functions and class methods (``lru_cache`` on a
    method keys on the instance, so clearing it drops nothing a fresh object would reuse, and clearing is harmless)."""

    found: dict[int, Any] = {}
    for module in ssds_modules():
        for value in list(vars(module).values()):
            candidates = [value]
            if isinstance(value, type) and value.__module__ == module.__name__:
                candidates += list(vars(value).values())
            for c in candidates:
                c = getattr(c, "func", c) if isinstance(c, functools.partial) else c
                c = c.fget if isinstance(c, property) else c
                if callable(getattr(c, "cache_clear", None)) and callable(getattr(c, "cache_info", None)):
                    found[id(c)] = c
    return list(found.values())


def discard_caches() -> None:
    from ssds.content import store  # the blob store and every content memo (Phase G 13b, GR56)

    for c in caches():
        c.cache_clear()
    store.empty()
    from ssds.analyzers import python as analyzers_python  # the non-functools module cache (the slice 7 check's F1)
    with analyzers_python._imports_lock:
        analyzers_python._imports_retained.clear()
        analyzers_python._imports_size = 0


# =====================================================================================================================
# The pinned inputs and build-entry check 8


_OBJECT = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})(?:\^\{(?:commit|tree)\}|:[^\n]*)?")
_DATETIME, _DATE = _datetime.datetime, _datetime.date  # the real classes, before any spy
#: the ``time`` functions that read a clock (or wait on one)
_CLOCKS = ("time", "time_ns", "monotonic", "monotonic_ns", "perf_counter", "perf_counter_ns", "localtime", "gmtime",
           "ctime", "strftime", "sleep", "process_time")
#: the Git subcommands that read objects named by identity
_READS = frozenset({"cat-file", "ls-tree", "merge-base", "rev-list", "diff-tree"})


@dataclass
class Inputs:
    """Build-entry check 8's recorder: what the replayed decision reads beyond its pinned inputs. ``repositories`` are
    the product and the ledger repository; ``window`` is ``"validate"`` while ``Admission.validate`` runs and
    ``"attempt"`` over the rest of the replayed decision."""

    repositories: set[str]
    window: str | None = None
    violations: list[tuple[str, str]] = field(default_factory=list)
    reads: int = 0

    def note(self, what: str) -> None:
        if self.window is not None:
            self.violations.append((self.window, what))

    def git(self, argv: Any, data: Any, cwd: Any) -> None:
        if self.window is None:
            return
        self.reads += 1
        argv = [str(a) for a in (argv if isinstance(argv, (list, tuple)) else [argv])]
        if not argv or Path(argv[0]).name != "git":
            return self.note(f"a subprocess other than git: {argv}")
        repo, rest, i = cwd, [], 1
        while i < len(argv):
            if argv[i] == "-C":
                repo, i = argv[i + 1], i + 2
            elif argv[i] == "-c":
                i += 2
            else:
                rest = argv[i:]
                break
        if repo is None or str(Path(repo).resolve()) not in self.repositories:
            return self.note(f"git outside the product and ledger repositories: {argv}")
        if not rest or rest[0] not in _READS:
            return self.note(f"git {rest[:1]} is no read of objects by identity: {argv}")
        operands = [a for a in rest[1:] if not a.startswith("-")]
        if any(not _OBJECT.fullmatch(a) for a in operands):
            return self.note(f"git names something other than an object identity (a ref or a name): {argv}")
        if isinstance(data, (bytes, str)):
            text = data.decode("ascii", "replace") if isinstance(data, bytes) else data
            if any(line and not _OBJECT.fullmatch(line) for line in text.split("\n")):
                return self.note(f"git reads a name other than an object identity from its input: {argv}")

    @contextlib.contextmanager
    def watching(self):
        """Spies over subprocesses, the clock bindings of every loaded ``ssds`` module, the publisher and ``open``;
        each records only while a window is open, and each delegates to the real call."""

        inputs = self
        real_run, real_popen = subprocess.run, subprocess.Popen
        in_run = []

        def run(*args, **kwargs):
            argv = args[0] if args else kwargs.get("args")
            inputs.git(argv, kwargs.get("input"), kwargs.get("cwd"))
            in_run.append(True)
            try:
                return real_run(*args, **kwargs)
            finally:
                in_run.pop()

        class Popen(real_popen):  # type: ignore[misc, valid-type]
            def __init__(self, args, *rest, **kwargs):
                if not in_run:
                    inputs.git(args, None, kwargs.get("cwd"))
                super().__init__(args, *rest, **kwargs)

        class Clock:
            def __init__(self, real):
                self._real = real

            def __getattr__(self, name):
                value = getattr(self._real, name)
                if name in _CLOCKS:
                    def read(*a, **k):
                        inputs.note(f"a clock read: time.{name}")
                        return value(*a, **k)
                    return read
                return value

        class DateTime(_DATETIME):
            @classmethod
            def now(cls, tz=None):
                inputs.note("a clock read: datetime.now")
                return _DATETIME.now(tz)

            @classmethod
            def utcnow(cls):
                inputs.note("a clock read: datetime.utcnow")
                return _DATETIME.utcnow()

            @classmethod
            def today(cls):
                inputs.note("a clock read: datetime.today")
                return _DATETIME.today()

        class Date(_DATE):
            @classmethod
            def today(cls):
                inputs.note("a clock read: date.today")
                return _DATE.today()

        real_open = builtins.open

        def opened(file, *args, **kwargs):
            name = str(file)
            if not isinstance(file, int) and not name.endswith((".py", ".pyc")):  # an int: a subprocess's pipe
                inputs.note(f"a file opened: {name}")
            return real_open(file, *args, **kwargs)

        def published(name):
            real = getattr(Publisher, name)

            def call(*args, **kwargs):
                inputs.note(f"the publisher's {name}")
                return real(*args, **kwargs)
            return call

        with contextlib.ExitStack() as stack:
            stack.enter_context(mock.patch.object(subprocess, "run", run))
            stack.enter_context(mock.patch.object(subprocess, "Popen", Popen))
            stack.enter_context(mock.patch.object(builtins, "open", opened))
            stack.enter_context(mock.patch.object(io, "open", opened))
            for name in ("read_ref", "compare_and_swap", "materialize", "takeover_due"):
                if hasattr(Publisher, name):
                    stack.enter_context(mock.patch.object(Publisher, name, published(name)))
            for module in ssds_modules():
                for attr, value in list(vars(module).items()):
                    if value is _time:
                        stack.enter_context(mock.patch.object(module, attr, Clock(_time)))
                    elif value is _DATETIME:
                        stack.enter_context(mock.patch.object(module, attr, DateTime))
                    elif value is _DATE:
                        stack.enter_context(mock.patch.object(module, attr, Date))
            # a clock imported where it is read (``import time`` inside a function) reaches the modules themselves:
            # their clock functions, when called from an ``ssds`` frame, and their classes
            for name in _CLOCKS:
                if hasattr(_time, name):
                    stack.enter_context(mock.patch.object(_time, name, self.clock(getattr(_time, name), name)))
            stack.enter_context(mock.patch.object(_datetime, "datetime", DateTime))
            stack.enter_context(mock.patch.object(_datetime, "date", Date))
            yield self

    def clock(self, real: Callable, name: str) -> Callable:
        def read(*args, **kwargs):
            caller = sys._getframe(1).f_globals.get("__name__", "")
            if caller == "ssds" or caller.startswith("ssds."):
                self.note(f"a clock read: time.{name} from {caller}")
            return real(*args, **kwargs)
        return read

    @contextlib.contextmanager
    def during(self, window: str):
        before, self.window = self.window, window
        try:
            yield
        finally:
            self.window = before

    @contextlib.contextmanager
    def paused(self):
        before, self.window = self.window, None
        try:
            yield
        finally:
            self.window = before


@dataclass(frozen=True)
class Composed:
    """What the composition that recorded an entry was composed with (its readers are rebuilt fresh on replay)."""

    home: Any
    ledger_id: str
    repository: Path
    product: Path | None
    ancestry: bool
    parents: bool
    retained: bool
    fixture_offers: bool
    lifecycle_kinds: frozenset
    fixture_witnesses: Any

    @classmethod
    def of(cls, admission: Admission) -> "Composed":
        return cls(admission.home, admission.ledger_id, Path(admission.repository),
                   Path(admission.product) if admission.product is not None else None, admission.ancestry is not None,
                   admission.parents is not None, admission.retained_trees is not None, admission.fixture_offers,
                   admission.lifecycle_kinds, dict(admission.fixture_witnesses))


class Recorder:
    """A pass-through spy on ``Admission.admit``: the request each call submits (deep-copied as submitted) and the
    composition that appended its entry, per ledger. It changes nothing the build does."""

    def __init__(self) -> None:
        self.requests: dict[tuple[str, str], dict[str, tuple[Any, Composed, bool]]] = {}

    def spy(self, original: Callable):
        recorder = self

        def admit(admission, request, obs=None):
            key = (str(Path(admission.repository).resolve()), admission.ledger_id)
            rid = engine.request_id(request)
            kept = (copy.deepcopy(request), Composed.of(admission))
            seen = recorder.requests.setdefault(key, {})
            decision = None
            try:
                decision = original(admission, request, obs)
                return decision
            finally:
                appended = decision is not None and decision.appended
                if appended or rid not in seen or not seen[rid][2]:
                    seen[rid] = (*kept, appended)
        return admit


def tree_reader(product: Path | None, ledger: Path) -> Callable[[str], Any]:
    """L9d-R17's pinned trees: the product repository's, else the ledger repository's, which retains fence and
    integration commits (R95; ``SignedOffer.trees``' fallback)."""

    def trees(commit: str):
        if product is not None:
            try:
                return read_tree(product, commit)
            except GitReadError:
                pass
        return read_tree(ledger, commit)
    return trees


class Captured(Exception):
    def __init__(self, entry: dict, objects: dict, referenced: list) -> None:
        super().__init__("captured")
        self.entry, self.objects, self.referenced = entry, objects, referenced


class ReplayDiverged(AssertionError):
    pass


@dataclass
class Replaying(Admission):
    """A fresh ``Admission`` deciding one recorded request at its pinned prefix: production's ``admit``, its writes cut
    at their edges (module docstring, (a))."""

    def pin(self, prefix: Any, inputs: Inputs) -> "Replaying":
        self.prefix, self.inputs = prefix, inputs
        return self

    def held_head(self, *, request=None):
        return self.prefix

    def absorb(self, entries, obs, *, for_request=False):
        raise ReplayDiverged(f"replay would absorb {obs} before the entry: the recorded obs is not accepted there")

    def _fence(self, entries, pending, *, for_request=False):
        raise ReplayDiverged(f"replay would fence the effect at {pending.position} before the entry")

    def _retain(self, commits):
        commits = list(dict.fromkeys(commits))
        with self.inputs.paused():
            for c in commits:
                held = subprocess.run(["git", "-C", str(self.repository), "cat-file", "-e", f"{c}^{{commit}}"],
                                      capture_output=True, check=False)
                if held.returncode != 0:
                    raise ReplayDiverged(f"{c} is not retained by the ledger repository (R95)")
        return commits

    def signer(self, *args, **kwargs):
        with self.inputs.paused():  # who signs is this host's, loaded where it signs (Phase H H7R1): no input of a decision
            return super().signer(*args, **kwargs)

    def _integration_commit(self, request, support, obs):
        return []  # C_n's materializing is the publication step's (L9d-R17 (a)); its identity is the frame's

    def commit(self, entry, head, objects=None, referenced=(), *, observed=None, evidence=None):
        if observed is not None and observed != entry["obs"]:  # what R93's second read is compared with (Phase H HR6)
            raise ReplayDiverged(f"the entry records {entry['obs']}, and its commit was given {observed}")
        raise Captured(json.loads(json.dumps(entry)), dict(objects or {}), list(referenced))

    def validate(self, *args, **kwargs):
        with self.inputs.during("validate"):
            return super().validate(*args, **kwargs)


# =====================================================================================================================
# (b)'s read-outs


def everything(w: Workflow) -> dict:
    """l2f's ``Replay.everything`` (``test_gate_lift_l2f.py:323-336``), widened: ``queries.memory`` over every subject
    unit and every derived obligation instead of l2f's two fixture units (``design``, ``records``)."""

    b = Bindings.of(w.d)
    results = sorted(w.s.of_kind("TASK_RESULT"))
    structure = w.s.view.structure
    subjects = sorted(u for u, unit in structure.units.items() if unit.subject)
    return {
        "position": w.s.n, "facts": w.s.pem.facts, "deps": b.dependencies, "states": dict(b.states),
        "obligations": [(o, w.readiness(o)) for o in w.obligations], "waits": w.memory_waits,
        "unavailable": w.unavailable,
        "conformance": [(w.conformance(r).hits, w.conformance(r).uncertainty, w.conformance(r).recorded,
                         w.conformance(r).route) for r in results],
        "briefs": [test_briefs.renderer(w).brief(o).text for o in w.obligations],
        "memory": [queries.memory(w, x) for x in [*subjects, *(o.id for o in w.obligations)]],
    }


def handed(journal: Journal) -> list[str]:
    return [e["task_id"] for e in journal.entries() if e["kind"] == "HANDED"]


def readouts(session: Session, journal: Journal) -> dict:
    w = session.presented.workflow
    status = session.status()
    asked = []
    if w is not None:
        units = sorted(status.get("subjects", {}))
        asked = [session.ask("memory", x) for x in [*units, *(o.id for o in w.obligations)]]
    return {"status": status, "inspect": session.inspect(), "memory": asked,
            "open_task": [session.open_task(t, journal) for t in handed(journal)]}


# =====================================================================================================================
# The replay


class WholeLedgerReplay(unittest.TestCase):
    """T21: L9d-R17 (a) and (b) over every ledger slices 4-6 build; one generated test per builder (below)."""

    maxDiff = None

    def build(self, cls: type, method: str, kwargs: dict) -> tuple[Any, Recorder]:
        recorder = Recorder()
        fixture = cls()
        with mock.patch.object(Admission, "admit", recorder.spy(Admission.admit)):
            fixture.setUp()
            self.addCleanup(fixture.doCleanups)
            self.addCleanup(fixture.tearDown)
            getattr(fixture, method)(**kwargs)  # the ledgers are found by the recorder; the fixture issues tasks
        return fixture, recorder

    def ledgers(self, fixture: Any, recorder: Recorder) -> dict[tuple[str, str], Composed]:
        """Each ledger the build admitted to, with a composition that wrote to it (for its home and product)."""

        out = {}
        for key, seen in recorder.requests.items():
            appended = [c for _, c, a in seen.values() if a] or [c for _, c, _ in seen.values()]
            out[key] = appended[-1]
        self.assertTrue(out, "the build admitted nothing")
        return out

    def issue_ready(self, composed: Composed, chain: Any, fixture: Any) -> int:
        """The Dispatcher step slices 5-6's ``issued_brief`` makes (``brief_for`` then ``issue``, R99's graph and
        parents), for each task ``schedule.ready`` offers at the head; returns how many were issued."""

        ledger = composed.repository
        trees = tree_reader(composed.product, ledger)
        graph, parents = graph_of(ledger), commit_parents(composed.product) if composed.product else None
        held = Admission(composed.home, composed.ledger_id, trees).qualification(chain)
        if not held.current or held.provisional is not None:
            return 0
        journal = Journal(composed.home, composed.ledger_id)
        workflow = Workflow(derive(chain, trees, ancestry=graph, parents=parents))
        system = workflow.s
        governs = {"mode": "NATIVE", "ruleset": system.h.ruleset(system.n)["system"]}
        count = 0
        for task in ready(chain, trees, held, ancestry=graph, parents=parents):
            text = brief_for(chain, trees, held, task, "HARNESS", DOCTRINE, ancestry=graph, parents=parents)
            try:
                issue(journal, fixture.issuer, task, held, governs=governs, route="HARNESS", brief=text,
                      workflow=workflow)
            except NotIssuable:
                continue
            count += 1
        return count

    def session(self, composed: Composed) -> Session:
        ledger = composed.repository
        return Session(HomeAccess(composed.home, composed.ledger_id), tree_reader(composed.product, ledger), DOCTRINE,
                       parents=commit_parents(composed.product) if composed.product else None)

    def replay_admissions(self, key, seen: dict, chain: Any) -> int:
        """(a): every recorded ``ADMISSION`` entry decided again at its pinned prefix."""

        replayed = 0
        ledger = Path(key[0])
        for e in chain.entries[: chain.readable_through + 1]:
            if e.entry["entry_kind"] != "ADMISSION":
                continue
            position, section = e.entry["position"], e.entry["admission"]
            with self.subTest(position=position):
                self.assertIn(section["request_id"], seen, "the build submitted the request this entry decides")
                request, composed, _ = seen[section["request_id"]]
                discard_caches()
                prefix = read_chain(ledger, key[1], head=chain.entries[position - 1].commit)
                self.assertEqual(prefix.readable_through, position - 1)
                inputs = Inputs({str(ledger.resolve()), *([str(composed.product.resolve())] if composed.product
                                                          else [])})
                fresh = Replaying(composed.home, key[1], tree_reader(composed.product, ledger),
                                  product=composed.product,
                                  ancestry=graph_of(ledger) if composed.ancestry else None,
                                  parents=commit_parents(composed.product) if composed.parents else None,
                                  retained_trees=(lambda c, r=ledger: read_tree(r, c)) if composed.retained else None,
                                  fixture_witnesses=composed.fixture_witnesses,
                                  lifecycle_kinds=composed.lifecycle_kinds,
                                  fixture_offers=composed.fixture_offers).pin(prefix, inputs)
                self.assertIsNone(fresh.publisher)
                captured = None
                with inputs.watching(), inputs.during("attempt"):
                    try:
                        fresh.admit(request, e.entry["obs"])
                    except Captured as c:
                        captured = c
                self.assertIsNotNone(captured, "the replayed decision appends its entry")
                got = captured.entry
                self.assertEqual(inputs.violations, [], "build-entry check 8: no input beyond the pinned ones")
                self.assertEqual((got["admission"]["decision"], got["admission"]["reasons"],
                                  [(r["record_id"], r["reasons"]) for r in got["admission"]["refused"]]),
                                 (section["decision"], section["reasons"],
                                  [(r["record_id"], r["reasons"]) for r in section["refused"]]),
                                 "the recorded decision, reasons and refused codes")
                self.assertEqual({k: v for k, v in got.items() if k != "incarnation_id"},
                                 {k: v for k, v in e.entry.items() if k != "incarnation_id"}, "the whole entry")
                self.assertEqual(captured.objects, dict(e.objects), "the entry's stored objects")
                self.assertEqual(list(captured.referenced), list(e.parents[1:]),
                                 "the commits the entry retains (R95), its commit's extra parents (the check's F2)")
                replayed += 1
        return replayed

    def replay_derivation(self, composed: Composed, chain: Any, warm: dict, journal: Journal) -> None:
        """(b): fresh, checkpoint-resumed and second fresh derivations; the interface before and after the discard."""

        ledger = composed.repository
        trees = tree_reader(composed.product, ledger)
        graph = graph_of(ledger)
        parents = commit_parents(composed.product) if composed.product else None
        discard_caches()
        first = everything(Workflow(derive(chain, trees, ancestry=graph, parents=parents)))
        last = chain.readable_through
        for k in sorted({1, 2, last // 2, last - 1} & set(range(1, last))):
            with self.subTest(checkpoint=k):
                discard_caches()
                checkpoint = History(chain, trees, ancestry=graph, parents=parents).checkpoint(k)
                discard_caches()
                resumed = Workflow(derive(chain, trees, checkpoint=checkpoint, ancestry=graph, parents=parents))
                self.assertEqual(everything(resumed), first)
        discard_caches()
        self.assertEqual(everything(Workflow(derive(chain, trees, ancestry=graph, parents=parents))), first,
                         "a second fresh derivation")
        discard_caches()
        session = self.session(composed)
        self.assertEqual(readouts(session, journal), warm, "Session.status, inspect, open_task and ask(memory)")
        held = Admission(composed.home, composed.ledger_id, trees).qualification(chain)
        presented = session.presented.workflow
        if held.current and held.head is not None:
            self.assertIsNotNone(presented)
            self.assertEqual(presented.s.n, held.head, "the interface presents the qualified head (§23.4)")
            expected = first if held.head == last else everything(
                Workflow(derive(chain, trees, held.head, ancestry=graph, parents=parents)))
            self.assertEqual(everything(presented), expected, "the interface's derivation is the fresh one")

    def replay(self, cls: type, method: str, kwargs: dict) -> None:
        fixture, recorder = self.build(cls, method, kwargs)
        ledgers = self.ledgers(fixture, recorder)
        for key, composed in ledgers.items():
            with self.subTest(ledger=key[1]):
                chain = read_chain(Path(key[0]), key[1])
                journal = Journal(composed.home, composed.ledger_id)
                built = len(handed(journal))
                issued = 0 if built else self.issue_ready(composed, chain, fixture)
                warm = readouts(self.session(composed), journal)  # before any cache is discarded
                replayed = self.replay_admissions(key, recorder.requests[key], chain)
                kinds = [e.entry["entry_kind"] for e in chain.entries[: chain.readable_through + 1]]
                self.assertEqual(replayed, kinds.count("ADMISSION"))
                self.replay_derivation(composed, chain, warm, journal)
                print(f"\n[L9d replay] {self.id().rsplit('.', 1)[-1]}: {len(kinds)} entries, {replayed} ADMISSION "
                      f"entries re-decided, {len(kinds) - replayed} by derivation only; open_task over {built} "
                      f"build tasks, {issued} issued here", file=sys.stderr)


def _slug(text: str) -> str:
    return re.sub(r"[^0-9a-z]+", "_", text.lower()).strip("_")


def _replayer(cls: type, method: str, kwargs: dict):
    def test(self: WholeLedgerReplay) -> None:
        self.replay(cls, method, kwargs)
    return test


for _i, (_slice, _name, _cls, _method, _kwargs) in enumerate(REPLAYED):
    _test = _replayer(_cls, _method, _kwargs)
    _test.__doc__ = f"Slice {_slice}'s builder {_name!r} ({_cls.__name__}.{_method}): L9d-R17 (a) and (b)."
    setattr(WholeLedgerReplay, f"test_{_i:02d}_slice{_slice}_{_slug(_name)}", _test)


class TheReplayCoversEveryBuilder(unittest.TestCase):
    """N8: every builder of slices 4-6 is replayed once, and none carries a ``test_`` method (so importing them
    reruns nothing); the two content-keyed caches L9d-R17 names are among those discarded."""

    def test_one_replay_per_builder(self) -> None:
        names = [n for n in dir(WholeLedgerReplay) if n.startswith("test_")]
        self.assertEqual(len(names), sum(len(m.BUILDERS) for m in (slice4, slice5, slice6)))
        for _, name, cls, method, _ in REPLAYED:
            with self.subTest(name):
                self.assertTrue(callable(getattr(cls, method)))
                self.assertEqual([m for m in dir(cls) if m.startswith("test") and callable(getattr(cls, m))], [])

    def test_the_content_keyed_caches_are_discarded(self) -> None:
        from ssds.content import lines, store, structure, view

        found = {id(c) for c in caches()}
        self.assertIn(id(structure._ignore_regex), found)
        for m in (lines._COMMENTS, lines._ANCHORS, view._CID, view._UNCLASSIFIED_CONTENT, view._MARKERS):
            self.assertIn(m, store.MEMOS)
        lines.comment_bodies("probe.py", b"# a comment\n")
        store.STORE.put("0" * 40, b"probe")
        self.assertTrue(len(lines._COMMENTS) and len(store.STORE), "the premise: the caches retain")
        discard_caches()
        self.assertEqual((structure._ignore_regex.cache_info().currsize, len(store.STORE),
                          [len(m) for m in store.MEMOS if len(m)]), (0, 0, []))

    def test_the_imports_cache_is_discarded(self) -> None:
        """The non-``functools`` module cache, ``analyzers/python.py``'s ``_imports_retained`` (the slice 7 check's
        F1), is emptied by ``discard_caches`` too."""

        from ssds.analyzers import python as analyzers_python

        analyzers_python.imports("probe.py", b"import os\n")
        self.assertGreater(len(analyzers_python._imports_retained), 0, "the premise: the cache retains a result")
        discard_caches()
        self.assertEqual((len(analyzers_python._imports_retained), analyzers_python._imports_size), (0, 0))


if __name__ == "__main__":
    unittest.main()
