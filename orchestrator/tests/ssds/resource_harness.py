"""Fixture resource measurements. Run from orchestrator with PYTHONPATH=src:.

    python -m tests.ssds.resource_harness M3 /path/to/empty-scratch

M1–M5 use separate, newly made homes under scratch. JSON on stdout records each
trial. Scratch remains available for inspection. Byte counts are logical home
sizes unless labeled free space. Sampled peaks are observations, never bounds.
"""

from __future__ import annotations

import argparse
import contextlib
import json
import multiprocessing
import os
import platform
import pwd
import re
import shutil
import signal
import subprocess
import sys
import tarfile
import tempfile
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from unittest import mock

from ssds.admission.engine import AdmissionHalted
from ssds.derivation import derive
from ssds.dispatcher.home import DispatcherHome
from ssds.ledger import append, qualification, resources

from . import test_phase_f_step9f_ii_iii as runs
from . import test_phase_h_h1b as ledgers
from . import test_phase_h_h3b as git_witnesses
from ._fixtures import commit, entry, git, human_key, init_repo

REPOSITORY = Path(__file__).resolve().parents[3]
BEFORE_H1 = "045d7a2f4"
IMPORT_BYTES = 1_000_000
INTERVAL = 0.02
LIMITS = (
    "Fixture ledgers only. Sampling can miss a short peak. A home walk skips unreadable paths "
    "and may see a changing tree during concurrent writes. "
    "The home size counts files and directories by lstat size; the floor measures filesystem free space, "
    "which other processes may change. M3's floor trials need an otherwise quiet filesystem. "
    "M1's admission_s includes two calibration walks and fixture signing by ssh-keygen. "
    "M1 measures with a warm page cache after copying the seed. "
    "M2's memory peak includes perf_harness's import-timing child (about 41 MB). "
    "No enforcement bound, production concurrency, remote witnesses, "
    "actual exhausted filesystem, delayed allocation, inode exhaustion or power-loss recovery is measured."
)


def new_scratch(path: Path) -> Path:
    """Claim one empty directory and create a private child for this invocation."""

    reserved = {".ssds", ".ssh", ".git"}
    resolved = path.resolve()
    if reserved.intersection((*path.parts, *resolved.parts)):
        raise ValueError("scratch must be outside .ssds, .ssh and .git")
    if path.is_symlink():
        raise ValueError("scratch must be a directory, without a final symlink")
    path = resolved
    configured = os.environ.get("SSDS_HOME")
    if configured and path.is_relative_to(Path(configured).expanduser().resolve()):
        raise ValueError("scratch must be outside the configured SSDS home")
    for user in (Path.home(), Path(pwd.getpwuid(os.getuid()).pw_dir)):
        if path.is_relative_to((user / ".ssds").resolve()):
            raise ValueError("scratch must be outside the default SSDS home")
    if path.exists():
        if not path.is_dir() or any(path.iterdir()):
            raise ValueError("scratch must be an empty directory")
    else:
        path.mkdir(mode=0o700)
    return Path(tempfile.mkdtemp(prefix="ssds-resource-", dir=path))


@contextlib.contextmanager
def isolated(scratch: Path):
    """Give Git a fixture user and every implicit SSDS user a home under scratch."""

    user = scratch / "user"
    user.mkdir(mode=0o700)
    home = scratch / "default-fixture-home"
    home.mkdir(mode=0o700)
    environment = {key: value for key, value in os.environ.items()
                   if not key.startswith(("GIT_", "SSDS_"))}
    environment.update(HOME=str(user), XDG_CONFIG_HOME=str(user), SSDS_HOME=str(home), TMPDIR=str(scratch),
                       GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", GIT_TERMINAL_PROMPT="0",
                       GIT_ALLOW_PROTOCOL="file", PYTHONDONTWRITEBYTECODE="1")
    # The fixture Git helper captured its environment when it was imported.
    from . import _fixtures

    fixture_env = {**environment, **{name: _fixtures.GIT_ENV[name] for name in (
        "GIT_AUTHOR_NAME", "GIT_AUTHOR_EMAIL", "GIT_COMMITTER_NAME", "GIT_COMMITTER_EMAIL", "LC_ALL")}}
    with mock.patch.dict(os.environ, environment, clear=True), \
            mock.patch.object(_fixtures, "GIT_ENV", fixture_env), \
            mock.patch.object(tempfile, "tempdir", str(scratch)):
        yield


@contextlib.contextmanager
def fixture(kind, root: Path):
    root.mkdir(mode=0o700)
    with mock.patch.object(tempfile, "tempdir", str(root)):
        case = kind()
        try:
            case.setUp()
            with mock.patch.dict(os.environ, {"SSDS_HOME": str(case.home.root)}):
                yield case
        finally:
            case.doCleanups()


@contextlib.contextmanager
def limits(root: Path, *, cap: int, floor: int):
    with mock.patch.dict(os.environ, {"SSDS_HOME": str(root), "SSDS_DISK_CAP": str(cap),
                                     "SSDS_DISK_FLOOR": str(floor)}):
        resources.reset()
        try:
            yield
        finally:
            resources.reset()


def context(path: Path) -> dict:
    """Record execution settings, including the filesystem that holds this trial."""

    filesystem = subprocess.check_output(["findmnt", "-n", "-o", "FSTYPE", "--target", str(path)],
                                         text=True).strip()
    return {"filesystem": filesystem, "fixture_device": path.stat().st_dev, "load_1_5_15": os.getloadavg()}


def hardware() -> dict:
    with Path("/proc/cpuinfo").open() as cpuinfo:
        model = next((line.split(":", 1)[1].strip() for line in cpuinfo if line.startswith("model name")), None)
    return {"cpu_model": model or platform.processor() or platform.machine(), "kernel": platform.release(),
            "memory_bytes": resources.installed_memory()}


def emit(value: dict) -> None:
    print(json.dumps(value, sort_keys=True), flush=True)


def disk(root: Path) -> tuple[int, int]:
    return resources.home_size(root), resources.free_space(root)


@dataclass
class Samples:
    """Sample logical size and free bytes, taking explicit observations at boundaries too."""

    root: Path
    memory: Callable[[], int | None] | None = None
    start: int = field(init=False)
    free_start: int = field(init=False)
    end: int = field(init=False)
    free_end: int = field(init=False)
    high: int = 0
    low: int | None = None
    peak: int | None = None
    count: int = 0
    stop: threading.Event = field(default_factory=threading.Event)
    thread: threading.Thread = field(init=False)

    def sample(self) -> tuple[int, int]:
        size, free = disk(self.root)
        used = self.memory() if self.memory is not None else None
        self.high = max(self.high, size)
        self.low = free if self.low is None else min(self.low, free)
        if used is not None:
            self.peak = used if self.peak is None else max(self.peak, used)
        self.count += 1
        return size, free

    def begin(self) -> None:
        self.start, self.free_start = self.sample()

    def finish(self) -> None:
        self.end, self.free_end = self.sample()

    def __enter__(self):
        def sample_until_stopped():
            while not self.stop.wait(INTERVAL):
                self.sample()

        self.begin()
        self.thread = threading.Thread(target=sample_until_stopped)
        self.thread.start()
        return self

    def __exit__(self, *_):
        self.stop.set()
        self.thread.join()
        self.finish()

    def values(self, cap: int, floor: int) -> dict:
        return {"cap_bytes": cap, "floor_bytes": floor, "home_start_bytes": self.start,
                "home_peak_sampled_bytes": self.high, "home_end_bytes": self.end,
                "free_start_bytes": self.free_start, "free_min_sampled_bytes": self.low,
                "free_end_bytes": self.free_end, "cap_overshoot_sampled_bytes": max(0, self.high - cap),
                "floor_overshoot_sampled_bytes": max(0, floor - self.low), "samples": self.count,
                **({"anonymous_peak_sampled_bytes": self.peak} if self.memory is not None else {})}


@dataclass
class Write:
    """One operation's own clock records. The estimate comes from the real gate."""

    what: str
    estimate: int
    start: int
    walked: int | None = None
    passed: int | None = None
    end: int | None = None
    home: int | None = None
    free: int | None = None


def in_flight(writes: list[dict], *, start: str = "start") -> int:
    """Largest simultaneous sum over half-open intervals, for writes whose gate passed."""

    events = []
    for write in writes:
        if write["passed"] is not None:
            events.extend(((write[start], write["estimate"]), (write["end"], -write["estimate"])))
    highest = current = 0
    for _, change in sorted(events):
        current += change
        highest = max(highest, current)
    return highest


def writer(root: Path, operation, gate_ready=None) -> dict:
    """Observe the gate's real decision and the operation's return, including post-write refusal."""

    writes: list[Write] = []
    lock_waits = []
    checks = []
    real_check, real_verify = resources.DiskGate.check, resources.DiskGate.verify
    real_refuse = resources.DiskGate._refuse
    real_writer = qualification.Home.writer

    def check(gate, estimate, what):
        write = Write(what, estimate, time.monotonic_ns())
        if writes and writes[-1].end is None:
            writes[-1].end = write.start
        writes.append(write)
        real_check(gate, estimate, what)
        write.passed = time.monotonic_ns()

    def verify(gate, what):
        # The import finished before its post-write gate started walking the home.
        writes[-1].end = time.monotonic_ns()
        real_verify(gate, what)

    def refuse(gate, what, estimate, size, free):
        # _refuse runs after the walk and free-space observation; verify uses the same decision with estimate zero.
        if writes and writes[-1].walked is None:
            write = writes[-1]
            write.walked, write.home, write.free = time.monotonic_ns(), size, free
            if gate_ready is not None:
                gate_ready()
            return real_refuse(gate, what, estimate, size, free)
        passed = False
        try:
            real_refuse(gate, what, estimate, size, free)
            passed = True
        finally:
            checks.append({"what": what, "stage": "after", "passed": passed, "home": size, "free": free})

    @contextlib.contextmanager
    def lock(home, name):
        start = time.monotonic_ns()
        acquired = None
        try:
            with real_writer(home, name) as descriptor:
                acquired = time.monotonic_ns()
                yield descriptor
        finally:
            lock_waits.append({"ledger": name, "seconds": ((acquired or time.monotonic_ns()) - start) / 1e9,
                               "acquired": acquired is not None})

    with mock.patch.object(resources.DiskGate, "check", check), \
            mock.patch.object(resources.DiskGate, "verify", verify), \
            mock.patch.object(resources.DiskGate, "_refuse", refuse), \
            mock.patch.object(qualification.Home, "writer", lock):
        result, reason = "passed", None
        try:
            operation()
        except (resources.ResourceExhausted, AdmissionHalted, append.AppendRefused, append.AppendFailed) as why:
            result, reason = type(why).__name__, str(why)
        if writes and writes[-1].end is None:
            writes[-1].end = time.monotonic_ns()
    size, free = disk(root)
    return {"pid": os.getpid(), "result": result, "reason": reason, "writes": [vars(write) for write in writes],
            "gate_checks": checks, "lock_waits": lock_waits, "after_home_bytes": size, "after_free_bytes": free}


def import_fixture(scratch: Path, count: int, payload: int) -> tuple[Path, Path, list[tuple[Path, str]]]:
    scratch.mkdir(mode=0o700)
    repos = []
    for name in ("home", "calibration"):
        home = scratch / name
        home.mkdir(mode=0o700)
        repos.append(append.create_ledger_repository(home / "ledger.git"))
    products = []
    for number in range(count):
        source = init_repo(scratch / f"product-{number}")
        (source / "payload").write_bytes(os.urandom(payload))
        products.append((source, commit(source, "fixture import")))
    return repos[0], repos[1], products


def receive(connection, samples: Samples, timeout: float):
    deadline = time.monotonic() + timeout
    while not connection.poll(INTERVAL):
        samples.sample()
        if time.monotonic() >= deadline:
            raise TimeoutError("fixture worker did not reach its next observation")
    try:
        return connection.recv()
    except EOFError:
        raise RuntimeError("fixture worker exited without a report") from None


def processes(home: Path, operations: list, cap: int, floor: int, *, schedule: str, samples: Samples) -> list[dict]:
    """Run fresh workers. The controlled schedule holds each actual gate's completed walk before deciding."""

    ctx = multiprocessing.get_context("fork")
    pending = []

    def launch(operation):
        parent, worker = ctx.Pipe()

        def run():
            parent.close()

            def walked():
                worker.send("walked")
                if not worker.poll(20):
                    raise TimeoutError("fixture gate release timed out")
                worker.recv()

            with limits(home, cap=cap, floor=floor):
                worker.send(writer(home, operation, walked if schedule == "staggered" else None))
            worker.close()

        child = ctx.Process(target=run)
        child.start()
        worker.close()
        item = child, parent
        pending.append(item)
        return item

    def finish(item):
        child, connection = item
        report = receive(connection, samples, 35)
        child.join(2)
        if child.exitcode != 0:
            raise RuntimeError(f"fixture writer exited with {child.exitcode}")
        connection.close()
        return report

    try:
        if schedule == "serial":
            return [finish(launch(operation)) for operation in operations]
        for operation in operations:
            launch(operation)
        if schedule == "staggered":
            for _, connection in pending:
                if receive(connection, samples, 20) != "walked":
                    raise RuntimeError("fixture writer returned before the scheduled gate decision")
        result = []
        for item in pending:
            if schedule == "staggered":
                item[1].send(None)
            result.append(finish(item))
        return result
    finally:
        for child, connection in pending:
            if child.is_alive():
                child.kill()
                child.join()
            connection.close()


def import_trial(path: Path, count: int, payload: int, *, schedule: str, floor_trial: bool = False) -> dict:
    repo, calibration_repo, products = import_fixture(path, count, payload)
    root, calibration_root = repo.parent, calibration_repo.parent
    estimates = [append.import_estimate(repo, source, [oid]) for source, oid in products]
    size, free = disk(root)
    cap = resources.DEFAULT_DISK_CAP if floor_trial else size + 3 * max(estimates) // 2
    floor = max(resources.DEFAULT_DISK_FLOOR, free - 3 * max(estimates) // 2) if floor_trial \
        else resources.DEFAULT_DISK_FLOOR
    samples = Samples(root)
    samples.begin()
    reports = processes(root, [lambda source=source, oid=oid: append.import_commits(repo, source, [oid], home=root)
                               for source, oid in products], cap, floor, schedule=schedule, samples=samples)
    samples.finish()
    # Confirm where objects ended up even when the post-write gate refused.
    present = [append._git(repo, ["cat-file", "-e", oid], check=False).returncode == 0 for _, oid in products]
    # A fresh repository and a separate single write, with ample room for its calibration.
    source, oid = products[0]
    with limits(calibration_root, cap=resources.DEFAULT_DISK_CAP, floor=resources.DEFAULT_DISK_FLOOR):
        calibration = calibrate(calibration_root,
                                lambda: append.import_commits(calibration_repo, source, [oid], home=calibration_root))
    return {**writer_values(samples, cap, floor, reports), "schedule": schedule, "commits_present": present,
            "estimates_bytes": estimates, "calibration": calibration, "payload_bytes": payload,
            "floor_trial": floor_trial}

def writer_values(samples: Samples, cap: int, floor: int, reports: list[dict]) -> dict:
    writes = [write for report in reports for write in report["writes"]]
    readings = [check for report in reports for check in report["gate_checks"]] + [
        write for write in writes if write["home"] is not None]
    samples.high = max([samples.high] + [report["after_home_bytes"] for report in reports] +
                       [reading["home"] for reading in readings])
    samples.low = min([samples.low] + [report["after_free_bytes"] for report in reports] +
                      [reading["free"] for reading in readings])
    return {**samples.values(cap, floor), "workers": reports, "in_flight_estimate_bytes": in_flight(writes)}


def calibrate(root: Path, operation) -> dict:
    start, free = disk(root)
    report = writer(root, operation)
    settings = resources.settings(root)
    return {**report, "home_growth_bytes": report["after_home_bytes"] - start,
            "filesystem_free_change_bytes": free - report["after_free_bytes"],
            "cap_bytes": settings.disk_cap, "floor_bytes": settings.disk_floor}


def private_trial(path: Path) -> dict:
    root = path / "home"
    root.mkdir(mode=0o700, parents=True)
    with limits(root, cap=1, floor=resources.DEFAULT_DISK_FLOOR):
        report = calibrate(root, lambda: DispatcherHome(root).create_private(("new", "payload"), b"x"))
    return {**report, "estimate_bytes": 1, "cap_bytes": 1, "above_estimate_bytes": report["home_growth_bytes"] - 1}


def seed(ledger: ledgers.Ledger, length: int) -> None:
    """Make the prefix with the ledger's own append and witness writers before timing Admission."""

    last = ledger.chain().entries[-1]
    head, digest = last.commit, last.digest
    for position in range(1, length):
        appended = append.append_entry(
            ledger.repository, entry(ledger.name, position, digest, ledger.key, lifecycle=ledger.register(),
                                     obs=ledger.case.baseline), ledger.key, head)
        ledger.hold(appended)
        head, digest = appended.commit, appended.digest
    if not ledger.read().current:
        raise RuntimeError("fixture prefix did not qualify")


class GitFixture(ledgers.Fixture):
    Ledger = git_witnesses.Stores


def witness_storage(fixture_ledgers: list[ledgers.Ledger]) -> dict:
    return {repo.name: {"bytes": resources.home_size(repo),
                        "loose_objects": sum(1 for obj in (repo / "objects").glob("??/*")
                                             if re.fullmatch(r"[0-9a-f]{40}", obj.parent.name + obj.name)
                                             and obj.is_file())}
            for ledger in fixture_ledgers for repo in ledger.folders.values()}


def witness_growth(before: dict, after: dict) -> dict:
    return {"witness_stores": {name: {"before": start, "after": after[name]} for name, start in before.items()}}


@contextlib.contextmanager
def witness_clock(timings: dict):
    """Time the real witness looks and writer, charging the writer's full looks to reads."""

    real_look = qualification.GitWitness._look
    real_write = append._write_witness
    read_s = write_s = 0.0

    def look(*args):
        nonlocal read_s
        start = time.perf_counter()
        try:
            return real_look(*args)
        finally:
            read_s += time.perf_counter() - start

    def write(*args):
        nonlocal write_s
        start, reads_before = time.perf_counter(), read_s
        try:
            return real_write(*args)
        finally:
            write_s += time.perf_counter() - start - (read_s - reads_before)

    with mock.patch.object(qualification.GitWitness, "_look", look), mock.patch.object(append, "_write_witness", write):
        start = time.perf_counter()
        yield
        timings.update(ordinary_s=time.perf_counter() - start,
                       admission_witness_read_s=read_s, admission_witness_write_s=write_s)


def measure_length(ledger: ledgers.Ledger, length: int, *, witnesses: str | None = None) -> dict:
    root = ledger.home.root
    access = ledger.access()
    timings = {}

    def measure(name, call, *args, **kwargs):
        start = time.perf_counter()
        value = call(*args, **kwargs)
        timings[name] = time.perf_counter() - start
        return value

    measure("walk_s", resources.home_size, root)
    chain = measure("chain_read_s", access.chain)
    reports, statements = measure("witness_read_s", access.witness_reports, ledger.folders)
    mark, pin = access.high_water(), access.pinned()
    held = measure("qualify_s", qualification.currentness, chain, reports, statements, mark, pin=pin)
    if not held.current:
        raise RuntimeError("fixture did not qualify at the measured head")
    measure("derive_s", derive, chain, ledger.case.trees)

    position = None

    def ordinary():
        nonlocal position
        with witness_clock(timings) if witnesses == "GIT" else contextlib.nullcontext():
            position = ledger.ordinary()

    admission = measure("admission_s", calibrate, root, ordinary)
    if admission["result"] != "passed" or position != length:
        raise RuntimeError(f"ordinary fixture admission did not append at {length}: {admission}")
    return {**timings, "calibration": admission}


@contextlib.contextmanager
def length_worker(target, *args):
    # Seeding and every repeat fork from the coordinator, which never reads or derives the long ledger.
    child = multiprocessing.get_context("fork").Process(target=target, args=args)
    child.start()
    try:
        yield child
    finally:
        if child.is_alive():
            child.kill()
        child.join()
        child.close()


def length_trials(path: Path, deployment: str, length: int, repeats: int, *, witnesses: str | None = None):
    on_git = witnesses == "GIT"
    with fixture(GitFixture if on_git else ledgers.Fixture, path) as case:
        ledger = case.ledger(deployment)
        start = time.perf_counter()
        with length_worker(seed, ledger, length) as child:
            child.join()
            if child.exitcode != 0:
                raise RuntimeError(f"fixture seeding exited with {child.exitcode}")
        seed_s = time.perf_counter() - start
        root = ledger.home.root
        settings = resources.settings(root)
        snapshot = case.root.rename(path / "seed")

        for repeat in range(1, repeats + 1):
            observed_context = context(path)
            # Restore the whole fixture at the paths signed in the genesis, including every witness.
            shutil.copytree(snapshot, case.root)
            before = witness_storage([ledger]) if on_git else {}
            samples = Samples(root)
            samples.begin()
            reader, sender = multiprocessing.get_context("fork").Pipe(duplex=False)

            def run():
                reader.close()
                with sender:
                    sender.send(measure_length(ledger, length, witnesses=witnesses))

            with reader, sender, length_worker(run) as child:
                sender.close()
                samples.memory = lambda: process_anon(child.pid)
                samples.sample()
                result = receive(reader, samples, 120)
                child.join(2)
                if child.exitcode != 0:
                    raise RuntimeError(f"fixture measurement exited with {child.exitcode}")
                samples.finish()
            external = {"seed_s": seed_s, **witness_growth(before, witness_storage([ledger]))} if on_git else {}
            yield {"repeat": repeat, **observed_context,
                   **writer_values(samples, settings.disk_cap, settings.disk_floor, [result["calibration"]]), **result,
                   "deployment": deployment, "entries_before": length,
                   "memory_ceiling_bytes": resources.configured_ceiling(root),
                   "witnesses": witnesses or ("FILE" if deployment == "LOCAL_TRUST" else
                                              "fixture folders for quorum witnesses"), **external}
            case.root.rename(path / f"repeat-{repeat}")


def admission_trial(path: Path, count: int, *, shared: bool, deployment: str = "LOCAL_TRUST",
                    witnesses: str | None = None) -> dict:
    on_git = witnesses == "GIT"
    kind = GitFixture if on_git else ledgers.Fixture
    external = {}
    with fixture(kind, path) as case:
        led = [case.ledger(deployment) for _ in range(1 if shared else count)]
        for ledger in led:
            ledger.read()
        before = witness_storage(led) if on_git else {}
        root = case.home.root
        settings = resources.settings(root)
        operations = [ledger.ordinary for ledger in (led * count if shared else led)]
        samples = Samples(root)
        samples.begin()
        reports = processes(root, operations, settings.disk_cap, settings.disk_floor,
                            schedule="concurrent", samples=samples)
        samples.finish()
        if on_git:
            external = {"deployment": deployment, "witnesses": witnesses, **witness_growth(before, witness_storage(led))}
        final = [ledger.chain().entries[-1].position for ledger in led]
    with fixture(kind, path / "calibration") as case:
        ledger = case.ledger(deployment)
        ledger.read()
        before = witness_storage([ledger]) if on_git else {}
        calibration = calibrate(case.home.root, ledger.ordinary)
        if on_git:
            calibration.update(witness_growth(before, witness_storage([ledger])))
    return {**writer_values(samples, settings.disk_cap, settings.disk_floor, reports),
            "shared_ledger": shared, "ledger_count": len(led), "positions_after": final,
            "calibration": calibration, **external}


def run_trial(path: Path, excess: int) -> dict:
    with fixture(runs.Fixture, path) as case:
        ex = case.executor(runs.GOOD)
        root = case.home.root
        support = case.derive()
        item = next(item for item in ex.runs(support) if item.obligation.kind == "REALIZE")
        cap, floor = resources.home_size(root) + 1_000_000, resources.DEFAULT_DISK_FLOOR
        readings = {}
        execute, remove, send = ex.sandbox.execute, ex.workspaces.remove_run, ex._send
        samples = Samples(root)
        samples.begin()

        def output(workspace, tree, provider, bound):
            # A deterministic fixture stands in only for the sandboxed program's output.
            target = workspace.root / "resource-harness-output"
            with target.open("xb") as stream:
                size = cap + excess - resources.home_size(root)
                os.posix_fallocate(stream.fileno(), 0, size)
            readings["output_logical_bytes"] = size
            readings["after_output_bytes"], _ = samples.sample()
            return execute(workspace, tree, provider, bound)

        def cleanup(*args):
            readings["before_cleanup_bytes"], _ = samples.sample()
            remove(*args)
            readings["cleanup_end_ns"] = time.monotonic_ns()
            readings["after_cleanup_bytes"], _ = samples.sample()

        def submit(*args):
            decision = send(*args)
            readings["admitted"] = list(decision.admitted)
            return decision

        with limits(root, cap=cap, floor=floor), mock.patch.object(ex.sandbox, "execute", output), \
                mock.patch.object(ex.workspaces, "remove_run", cleanup), mock.patch.object(ex, "_send", submit):
            observed = writer(root, lambda: ex.run(support, item))
        samples.finish()
        gates = observed["writes"]
        if len(gates) < 2:
            raise RuntimeError(f"fixture run did not reach the next gate: {observed}")
        gates[0]["end"] = readings["cleanup_end_ns"]
        before, after = readings["before_cleanup_bytes"], readings["after_cleanup_bytes"]
        return {**writer_values(samples, cap, floor, [observed]), **readings, "output_excess_bytes": excess,
                "next_gate": gates[1], "crossing_removed_by_cleanup_bytes": max(0, before - max(cap, after)),
                "memory_ceiling_bytes": resources.configured_ceiling(root)}


def archive(revision: str, target: Path) -> None:
    target.mkdir()
    with subprocess.Popen(["git", "-C", str(REPOSITORY), "archive", revision,
                           "orchestrator", "PROTOCOL-RELEASE-STATE.yaml"], stdout=subprocess.PIPE) as process:
        with tarfile.open(fileobj=process.stdout, mode="r|") as stream:
            stream.extractall(target, filter="data")
        if process.wait() != 0:
            raise RuntimeError(f"could not materialize {revision}")


def process_anon(pid: int) -> int | None:
    proc = Path("/proc")
    parent = proc / str(pid)
    own = resources._anonymous(pid, proc)
    if own is None:
        return None
    try:
        command = (parent / "cmdline").read_bytes()
    except OSError:
        return None
    children = set()
    try:
        for children_file in (parent / "task").glob("*/children"):
            try:
                children.update(children_file.read_text().split())
            except FileNotFoundError:
                continue
    except ProcessLookupError:
        pass
    total = own
    for child in children:
        # M1 and M2 launch Git, ssh-keygen or Python with different arguments from the parent.
        # Read argv first so a pre-exec child cannot add the parent's inherited anonymous pages.
        try:
            if (proc / child / "cmdline").read_bytes() != command:
                total += resources._anonymous(child, proc) or 0
        except OSError:
            continue
    return total


def perf_trial(checkout: Path, path: Path, excluded: Path, shape: tuple[str, ...] = ()) -> dict:
    path.mkdir()
    orchestrator = checkout / "orchestrator"
    work, report = path / "work", path / "perf.json"
    env = {**os.environ, "PYTHONPATH": str(orchestrator / "src")}
    argv = [sys.executable, str(orchestrator / "scripts" / "perf_harness.py"), "run",
            "--work", str(work), "--report", str(report), "--exclude-key", str(excluded), *shape]
    observed_context = context(path)
    with (path / "perf.log").open("x") as log, \
            subprocess.Popen(argv, cwd=orchestrator, env=env, stdout=log, stderr=subprocess.STDOUT,
                             start_new_session=True) as process:
        try:
            with Samples(work / "home", memory=lambda: process_anon(process.pid)) as samples:
                if process.wait() != 0:
                    raise RuntimeError(f"perf_harness failed; see {log.name}")
        finally:
            if process.returncode is None:
                with contextlib.suppress(ProcessLookupError):
                    os.killpg(process.pid, signal.SIGKILL)
    result = json.loads(report.read_text())
    return {**observed_context, **samples.values(resources.DEFAULT_DISK_CAP, resources.DEFAULT_DISK_FLOOR),
            "memory_ceiling_bytes": resources.configured_ceiling(), "report": str(report),
            "shape": result["shape"], "totals": result["totals"], "perf_report_memory_scope": result["memory_scope"],
            "children_peak_rss_kb": result["children_peak_rss_kb"],
            "disk_scope": "samples of perf_harness's fixture home; no disk-gate interval trace in this replay"}


def workload(which: str, scratch: Path, revision: str) -> None:
    if which in ("M1", "M5"):
        if context(scratch)["filesystem"] in {"tmpfs", "ramfs"}:
            raise ValueError(f"{which} requires a scratch directory on disk")
        lengths = [("LOCAL_TRUST", n) for n in (100, 400, 1600)] if which == "M1" else []
        lengths += [("TEAM", 400), ("HARDENED", 400)]
        witnesses = "GIT" if which == "M5" else None
        for deployment, length in lengths:
            path = scratch / f"{deployment}-{length}"
            for result in length_trials(path, deployment, length, 5, witnesses=witnesses):
                emit({"M": which, **result})
        if which == "M5":
            for deployment in ("TEAM", "HARDENED"):
                for count in (2, 4, 8):
                    for shared in (True, False):
                        path = scratch / f"{deployment}-{count}-{'one' if shared else 'many'}"
                        emit({"M": which, "case": "ordinary admission", "K": count, **context(scratch),
                              **admission_trial(path, count, shared=shared, deployment=deployment, witnesses=witnesses)})
    elif which == "M2":
        old = git(REPOSITORY, "rev-parse", f"{BEFORE_H1}^{{commit}}")
        checkouts = {old: scratch / "before-h1", revision: scratch / "current"}
        for commit_id, checkout in checkouts.items():
            archive(commit_id, checkout)
        human_key(scratch, "excluded-fixture")
        for repeat, commit_id in enumerate((old, revision, old), 1):
            result = perf_trial(checkouts[commit_id], scratch / f"perf-{repeat}", scratch / "excluded-fixture.pub")
            emit({"M": which, "repeat": repeat, "commit": commit_id, **result})
    elif which == "M3":
        for count in (2, 4, 8):
            for floor_trial in (False, True):
                path = scratch / f"import-{count}-{'floor' if floor_trial else 'cap'}"
                emit({"M": which, "case": "import", "K": count, **context(scratch),
                      **import_trial(path, count, IMPORT_BYTES, schedule="concurrent", floor_trial=floor_trial)})
            for shared in (True, False):
                path = scratch / f"admission-{count}-{'shared' if shared else 'separate'}"
                emit({"M": which, "case": "ordinary admission", "K": count, **context(scratch),
                      **admission_trial(path, count, shared=shared)})
        emit({"M": which, "case": "one-byte calibration", **context(scratch), **private_trial(scratch / "private")})
    else:
        for excess in (1_000_000, 10_000_000, 50_000_000):
            emit({"M": which, **context(scratch), **run_trial(scratch / f"run-{excess}", excess)})


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("workload", choices=("M1", "M2", "M3", "M4", "M5"))
    parser.add_argument("scratch", type=Path, help="new or empty directory outside a ledger home")
    args = parser.parse_args(argv)

    def interrupted(signum, _frame):
        raise RuntimeError(f"received {signal.Signals(signum).name}")

    previous = {signum: signal.signal(signum, interrupted) for signum in (signal.SIGTERM, signal.SIGHUP)}
    try:
        scratch = new_scratch(args.scratch)
        with isolated(scratch):
            revision = git(REPOSITORY, "rev-parse", "HEAD")
            limits_note = LIMITS
            if args.workload == "M5":
                limits_note += (" M5 uses M1's admission and warm-cache setup. External store sizes are logical "
                                "lstat bytes below each store root. Witness write time excludes full witness looks "
                                "and includes verification of new objects and ref handling.")
            emit({"M": args.workload, "scratch": str(scratch), "commit": revision,
                  "worktree_dirty": bool(git(REPOSITORY, "status", "--porcelain")),
                  "python": platform.python_version(),
                  "git": git(REPOSITORY, "--version"), "sample_interval_s": INTERVAL, "limits": limits_note,
                  **hardware(), **context(scratch)})
            workload(args.workload, scratch, revision)
    except (OSError, ValueError, RuntimeError, resources.ResourceExhausted, subprocess.CalledProcessError) as why:
        print(f"resource harness stopped: {why}", file=sys.stderr)
        return 1
    finally:
        for signum, handler in previous.items():
            signal.signal(signum, handler)
    return 0


if __name__ == "__main__":
    sys.exit(main())
