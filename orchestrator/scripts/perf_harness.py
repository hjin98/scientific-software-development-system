#!/usr/bin/env python3
"""The measurement harness (Phase G 13a; plan §3.10, GR54; SD-342, SD-343).

Builds a seeded synthetic upstream repository, then drives 11e's real path over it in one process: ``pilot_replay``'s
``build``, ``pilot_genesis``'s ``prepare`` and ``admit`` in a dedicated temporary ``SSDS_HOME`` under a throwaway
key, then, for each pilot commit, ``advance`` and ``Composition.serve``. Per step it records the wall times, the
step's peak and current resident memory, the Git processes started, the blobs and bytes read through the content
reader (counted by wrapping the readers, never by changing them), and the **digest**: the SHA-256 of the canonical
JSON of ``Consequences(derive(chain, trees)).snapshot()`` over the composition's trees, ancestry and parents. The
digest list is the value 13b must reproduce.

    python orchestrator/scripts/perf_harness.py run --work <new directory> --report <new file> \\
        --exclude-key <live ledger public key> [--exclude-key ...] [--files 3000] [--megabytes 150] \\
        [--commits 184] [--baseline-index 53] [--merge-every 10] [--seed 1] [--key <private key>]
    python orchestrator/scripts/perf_harness.py rederive --home <SSDS home> --pilot <pilot repository> \\
        --report <new file> [--ledger-id pilot] [--profile] [--tier on|off] [--subtrees on|off]

``rederive`` is read-only: it reads the chain once and derives each prefix with the composition's readers, never
Admission, so it writes no high-water mark. It reads only a pilot home: never the default home ``~/.ssds`` (equal,
inside or containing it, as ``pilot_genesis`` checks), only a home holding no other ledger's entries, and it refuses
a chain with a halt or an unreadable entry, where a prefix would not derive as it did at that step. ``run`` ends
with a ``rederive`` of its own home under ``cProfile``: the replay's own times stay unprofiled, the profile's top 30
functions come from that pass (derivation only), and the report says whether its digests equal the replay's;
``--profile-replay`` profiles the replay instead (admission, import, append and witness writes too), and its times
then include the profiler. The per-step peak memory is this process's; Git's children appear only as one run-wide
peak. ``--subtrees off`` turns 13d's subtree sharing off (``TreeReader.SHARING``); a re-derivation reports the
readers' counters (shared trees, fallbacks by cause, ``ls-tree`` processes, *meta* and *trees* queries, cache hits
and evictions), the fold's raw profile row when profiled, and the peak resident anonymous memory of the process and
its children together, sampled only at GR57's checkpoints. Synthetic content only: generated names and bytes, never a real project's. Outputs are new paths outside
every repository and outside the default home. Exit status: 0 done, 2 refused, 3 failed (an I/O error, say).
"""

from __future__ import annotations

import argparse
import contextlib
import cProfile
import dataclasses
import hashlib
import io
import json
import os
import platform
import pstats
import random
import resource
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
REPOSITORY = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPOSITORY / "orchestrator" / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import pilot_genesis  # noqa: E402
import pilot_replay  # noqa: E402
from clone_boundary import ENV, HARDENED, Refused, check_place  # noqa: E402
from shadow_genesis import accepted_protocol  # noqa: E402

REPORT_SCHEMA = "ssds-perf-harness-report/1"
LEDGER = "pilot"
PROJECT = "perf-harness"
TOP_DIRECTORIES = 13
ROOT_FILES = 14
EPOCH = 1700000000
WHO = "Synthetic Author <synthetic@example.invalid>"
#: Generated text: mostly letters, about one space in eight and one newline in sixty-four, so line normalization works.
_TEXT = bytes((10 if b % 64 == 0 else 32 if b % 8 == 1 else 97 + b % 26) for b in range(256))


# -- counting, by wrapping ------------------------------------------------------------------------------------------

class Counters:
    """Git processes started (``subprocess.Popen`` wrapped) and blobs read through ``ssds.content.git``'s readers:
    the eager batch reader (``_cat_blobs`` wrapped) and, where the code has it, the persistent ``TreeReader``'s object
    read (``TreeReader._read`` wrapped, counting blobs only; 13b, the re-check's RN2). Installed for the harness's own
    run and removed after."""

    def __init__(self) -> None:
        self.git = self.blobs = self.bytes = 0

    def take(self) -> dict:
        found = {"git_processes": self.git, "blobs_read": self.blobs, "blob_bytes_read": self.bytes}
        self.git = self.blobs = self.bytes = 0
        return found

    @contextlib.contextmanager
    def installed(self):
        import ssds.content.git as content_git

        counters, popen_init, cat_blobs = self, subprocess.Popen.__init__, content_git._cat_blobs
        reader = getattr(content_git, "TreeReader", None)
        read = reader._read if reader is not None else None

        def init(process, args, *rest, **options):
            first = args[0] if isinstance(args, (list, tuple)) and args else args
            if isinstance(first, (str, bytes, os.PathLike)) and os.path.basename(os.fsdecode(first)) == "git":
                counters.git += 1
            popen_init(process, args, *rest, **options)

        def counted(repo, oids):
            found = cat_blobs(repo, oids)
            counters.blobs += len(found)
            counters.bytes += sum(len(data) for data in found.values())
            return found

        def counted_read(this, oid):
            found = read(this, oid)
            if found is not None and found[0] == "blob":
                counters.blobs += 1
                counters.bytes += len(found[1])
            return found

        subprocess.Popen.__init__, content_git._cat_blobs = init, counted
        if reader is not None:
            reader._read = counted_read
        try:
            yield self
        finally:
            subprocess.Popen.__init__, content_git._cat_blobs = popen_init, cat_blobs
            if reader is not None:
                reader._read = read


def _status_kb(field: str) -> int | None:
    try:
        for line in Path("/proc/self/status").read_text().splitlines():
            if line.startswith(field + ":"):
                return int(line.split()[1])
    except OSError:
        pass
    return None


def reset_peak() -> bool:
    """Reset this process's peak resident memory (Linux ``clear_refs`` 5), so each step's peak is its own."""

    try:
        Path("/proc/self/clear_refs").write_text("5")
        return True
    except OSError:
        return False


def memory(reset: bool) -> dict:
    return {"peak_rss_kb": _status_kb("VmHWM") if reset else None, "rss_kb": _status_kb("VmRSS")}


# -- the synthetic upstream -----------------------------------------------------------------------------------------

@dataclasses.dataclass(frozen=True)
class Shape:
    files: int
    total_bytes: int
    commits: int
    baseline_index: int
    merge_every: int
    seed: int

    def check(self) -> None:
        if self.files < TOP_DIRECTORIES + ROOT_FILES + 1:
            raise Refused(f"--files must be at least {TOP_DIRECTORIES + ROOT_FILES + 1}")
        if self.total_bytes < self.files:
            raise Refused("the size must allow at least one byte a file")
        if self.commits < 2 or not 0 <= self.baseline_index < self.commits - 1:
            raise Refused("--baseline-index must leave at least one commit after it on a line of --commits")
        if self.merge_every < 0:
            raise Refused("--merge-every is 0 (no merges) or a period")


def directories() -> list[str]:
    return [f"area{index:02d}" for index in range(TOP_DIRECTORIES)]


class Generator:
    """The seeded content and churn. Every draw comes from one ``random.Random(seed)``, in a fixed order."""

    def __init__(self, shape: Shape) -> None:
        self.shape = shape
        self.random = random.Random(shape.seed)
        self.mean = shape.total_bytes / shape.files
        self.serial = 0

    def text(self, size: int) -> bytes:
        return self.random.randbytes(size).translate(_TEXT)

    def size(self) -> int:
        return max(1, min(int(self.random.expovariate(1 / self.mean)), int(self.mean * 40)))

    def new_path(self) -> str:
        self.serial += 1
        area = directories()[self.random.randrange(TOP_DIRECTORIES)]
        return f"{area}/part{self.random.randrange(7)}/file{self.serial:05d}.txt"

    def initial(self) -> dict[str, bytes]:
        files = {f"root{index:02d}.txt": self.text(self.size()) for index in range(ROOT_FILES)}
        for area in directories():  # every top-level directory holds at least one file
            self.serial += 1
            files[f"{area}/part0/file{self.serial:05d}.txt"] = self.text(self.size())
        while len(files) < self.shape.files:
            files[self.new_path()] = self.text(self.size())
        return files

    def churn(self, files: dict[str, bytes]) -> tuple[dict[str, bytes], list[str]]:
        """One commit's changes: 1-20 files rewritten; one in ten adds a file; one in twenty deletes one."""

        paths = sorted(files)
        changed = {path: self.text(self.size()) for path in self.random.sample(paths, min(len(paths),
                                                                                         self.random.randint(1, 20)))}
        if self.random.random() < 0.1:
            changed[self.new_path()] = self.text(self.size())
        deleted = []
        if self.random.random() < 0.05:
            candidates = [p for p in paths if "/" in p and p not in changed]
            if len(candidates) > TOP_DIRECTORIES:
                deleted.append(self.random.choice(candidates))
        return changed, deleted


def _commit(stream, ref: str, mark: int, when: int, message: str, parents: list[int],
            changed: dict[str, bytes], deleted: list[str]) -> None:
    body = message.encode()
    stream.write(f"commit {ref}\nmark :{mark}\nauthor {WHO} {when} +0000\ncommitter {WHO} {when} +0000\n"
                 f"data {len(body)}\n".encode() + body + b"\n")
    for index, parent in enumerate(parents):
        stream.write(f"{'from' if index == 0 else 'merge'} :{parent}\n".encode())
    for path in sorted(changed):
        data = changed[path]
        stream.write(f"M 100644 inline {path}\ndata {len(data)}\n".encode() + data + b"\n")
    for path in deleted:
        stream.write(f"D {path}\n".encode())
    stream.write(b"\n")


def build_upstream(work: Path, shape: Shape) -> dict:
    """A bare ``upstream.git`` whose ``main`` has a first-parent line of ``shape.commits`` commits. The fast-import
    stream is written to a file one blob at a time, so the harness's own memory stays small."""

    upstream = work / "upstream.git"
    upstream.mkdir()
    pilot_replay.git(upstream, "init", "--quiet", "--bare", "--template=", "--object-format=sha1")
    generator = Generator(shape)
    files = generator.initial()
    stream_path = work / "upstream.fast-import"
    merges = 0
    with stream_path.open("wb") as stream:
        _commit(stream, "refs/heads/main", 1, EPOCH, "synthetic 0\n", [], files, [])
        mark = previous = 1
        for index in range(1, shape.commits):
            when = EPOCH + index * 3600
            if shape.merge_every and index % shape.merge_every == 0:
                side_changed, side_deleted = generator.churn(files)
                mark += 1
                side = mark
                _commit(stream, "refs/heads/side", side, when - 60, f"synthetic side {index}\n", [previous],
                        side_changed, side_deleted)
                mark += 1
                _commit(stream, "refs/heads/main", mark, when, f"synthetic merge {index}\n", [previous, side],
                        side_changed, side_deleted)
                changed, deleted = side_changed, side_deleted
                merges += 1
            else:
                changed, deleted = generator.churn(files)
                mark += 1
                _commit(stream, "refs/heads/main", mark, when, f"synthetic {index}\n", [previous], changed, deleted)
            files.update(changed)
            for path in deleted:
                del files[path]
            previous = mark
    with stream_path.open("rb") as stream:
        result = subprocess.run(["git", "-C", str(upstream), *HARDENED, "fast-import", "--quiet"],  # noqa: S603
                                stdin=stream, capture_output=True, check=False, env=ENV)
    stream_path.unlink()
    if result.returncode != 0:
        raise Refused(f"git fast-import failed: {result.stderr.decode('utf-8', 'replace').strip()}")
    if shape.merge_every:
        pilot_replay.git(upstream, "update-ref", "-d", "refs/heads/side")
    pilot_replay.git(upstream, "symbolic-ref", "HEAD", "refs/heads/main")
    line = pilot_replay.text(upstream, "rev-list", "--first-parent", "--reverse", "refs/heads/main").split()
    return {"head": line[-1], "baseline": line[shape.baseline_index], "line": len(line), "merges": merges,
            "files_at_head": len(files), "bytes_at_head": sum(len(data) for data in files.values())}


def write_ssds(directory: Path) -> None:
    """The coarse operator ``.ssds`` directory: one ``D4`` unit per top-level directory plus the reserved leaves."""

    directory.mkdir()
    units = "".join(f'\n[[unit]]\nid = "area_{index:02d}"\nkind = "D4"\nscope = [{{ prefix = "{area}/" }}]\n'
                    for index, area in enumerate(directories()))
    reserved = ('\n[[unit]]\nid = "ssds.manifest"\nkind = "MANIFEST"\nscope = [{ file = ".ssds/manifest.toml" }]\n'
                '\n[[unit]]\nid = "ssds.policy"\nkind = "POLICY"\nscope = [{ file = ".ssds/policy.toml" }]\n'
                '\n[[unit]]\nid = "ssds.unclassified"\nkind = "UNCLASSIFIED"\nscope = [{ prefix = "" }]\n')
    (directory / "manifest.toml").write_text("schema = 1\n" + units + reserved)
    (directory / "policy.toml").write_text("schema = 1\n")


# -- the digest -----------------------------------------------------------------------------------------------------

def canonical(value) -> bytes:
    from ssds.core.jcs import canonical_json

    return canonical_json(value)


def digest_of(chain, composition) -> dict:
    """The snapshot digest of ``chain`` under the composition's derivation (its trees, ancestry and parents)."""

    from ssds.derivation import consequences

    view = consequences(chain, composition.trees, ancestry=composition.access.ancestry(),
                        parents=composition.parents())
    snapshot = view.snapshot()
    return {"position": snapshot["position"], "digest": "sha256:" + hashlib.sha256(canonical(snapshot)).hexdigest()}


@contextlib.contextmanager
def ssds_home(home: Path):
    from ssds.core.config import SSDS_HOME_ENV

    saved = os.environ.get(SSDS_HOME_ENV)
    os.environ[SSDS_HOME_ENV] = str(home)
    try:
        yield
    finally:
        if saved is None:
            os.environ.pop(SSDS_HOME_ENV, None)
        else:
            os.environ[SSDS_HOME_ENV] = saved


@contextlib.contextmanager
def tier_off(composition):
    """The oracle of 13b's equality tests (GR54 amended): today's eager ``read_tree`` as the tree source, retained
    first and then product, with the product baseline checked at every call as before 13b, and the blob store's
    budget and every memo's bound set to zero. 13b's entry and listing equality and streamed hashing still run, so
    this is a partial oracle."""

    from ssds.content import GitReadError, commit_parents, read_tree
    from ssds.content import store
    from ssds.interface.operations import Refused as OperationRefused

    ledger = composition.access.home.ledger_repository(composition.access.ledger_id)
    baseline = composition._baseline

    def trees(commit: str):
        if baseline is not None and commit_parents(composition.repository)(baseline) is None:
            raise OperationRefused(f"cannot read ledger baseline {baseline} from {composition.repository}")
        try:
            return read_tree(ledger, commit)
        except GitReadError:
            pass
        try:
            return read_tree(composition.repository, commit)
        except GitReadError as exc:
            raise OperationRefused(f"cannot read {commit} from {composition.repository}: {exc}") from None

    saved_budget, saved_bounds = store.STORE._budget, [item.bound for item in store.MEMOS]
    store.empty()
    store.STORE.budget = 0
    for item in store.MEMOS:
        item.bound = 0
    composition.trees = trees
    try:
        yield composition
    finally:
        del composition.trees
        store.STORE.budget = saved_budget
        for item, bound in zip(store.MEMOS, saved_bounds):
            item.bound = bound
        store.empty()


@contextlib.contextmanager
def subtrees(setting: str):
    """13d's class switch for the duration: ``off`` is today's listing sequence on every tree read."""

    from ssds.content.git import TreeReader

    saved = TreeReader.SHARING
    TreeReader.SHARING = setting == "on"
    try:
        yield
    finally:
        TreeReader.SHARING = saved


#: What a GR71 memory sample is, recorded beside the samples in every re-derivation report (review B4).
GATE_METRIC = ("resident anonymous memory (RssAnon) of this process plus its direct children, summed, in bytes: "
               "exactly the values GR57's check_memory reads at its checkpoints, before its pressure callbacks and, "
               "when they run, after them; peaks between checkpoints are not measured")


@contextlib.contextmanager
def checkpoint_peak(found: dict):
    """Record the memory samples GR57's own check takes (13d's GR71, review B4): while ``check_memory`` runs, each
    value it reads from ``resident`` is recorded as it is returned to the gate, so the report holds the gate's own
    readings, not a separate sample. ``found["gate"]`` counts the checks, the readings, and their peak. A check that
    returns before reading (no ceiling, or suppressed) is counted with no reading."""

    from ssds.ledger import qualification, resources

    gate = found.setdefault("gate", {"metric": GATE_METRIC, "checks": 0, "readings": 0, "peak_bytes": None})
    check, resident = resources.check_memory, resources.resident
    owners = (resources, qualification)  # the composition calls check_memory through qualification's re-export
    inside = []

    def read(*args, **kwargs):
        used = resident(*args, **kwargs)
        if inside and used is not None:
            gate["readings"] += 1
            gate["peak_bytes"] = used if gate["peak_bytes"] is None else max(gate["peak_bytes"], used)
        return used

    def checked(*args, **kwargs):
        gate["checks"] += 1
        inside.append(True)
        try:
            return check(*args, **kwargs)
        finally:
            inside.pop()

    saved = [owner.check_memory for owner in owners]
    for owner in owners:
        owner.check_memory = checked
    resources.resident = read
    try:
        yield found
    finally:
        resources.resident = resident
        for owner, value in zip(owners, saved):
            owner.check_memory = value


def reader_counters(composition) -> dict:
    """The composition's readers' 13d counters, summed."""

    total: dict[str, int] = {}
    for reader in composition._readers.values():
        for name, value in {**getattr(reader, "stats", {}), **(reader.cache_stats() if hasattr(reader, "cache_stats")
                                                                else {})}.items():
            total[name] = total.get(name, 0) + value
    return dict(sorted(total.items()))


def rederive_digests(home: Path, pilot: Path, ledger_id: str, tier: str = "on",
                     measures: dict | None = None) -> tuple[list[dict], list[float], str]:
    """Derive each prefix with fresh composition readers and return its timings and the chain's genesis commit.
    Tier ``off`` derives under :func:`tier_off`. The chain read is side-effect-free. ``measures``, when given,
    receives the readers' counters and the checkpoint peak (13d)."""

    from ssds.cli import Composition

    measures = {} if measures is None else measures
    with ssds_home(home), contextlib.ExitStack() as stack:
        stack.enter_context(checkpoint_peak(measures))
        composition = Composition(ledger_id, pilot)
        pilot_branch = pilot_replay.text(pilot, "rev-parse", "--verify", "--quiet", pilot_replay.PILOT_BRANCH)
        pilot_objects = pilot_replay.text(pilot, "count-objects", "-v")
        stack.callback(composition.close)
        stack.callback(lambda: measures.update(readers=reader_counters(composition)))
        if tier == "off":
            stack.enter_context(tier_off(composition))
        chain = composition.access.chain()
        if not chain.entries or chain.halt is not None or chain.unreadable is not None:
            raise Refused(f"the chain of {ledger_id} is empty, halted or unreadable; a prefix would not derive "
                          "as it did at that step")
        digests, times = [], []
        for position in range(len(chain.entries)):
            started = time.perf_counter()
            digests.append(digest_of(dataclasses.replace(chain, entries=chain.entries[: position + 1]), composition))
            times.append(time.perf_counter() - started)
        # Bind the evidence to this chain's first ledger commit (revision 102, Blocker 1), and both arms of a
        # comparison to one chain tip and one product snapshot (13d's GR71, review B4).
        genesis_commit = chain.entries[0].commit
        measures["binding"] = {"genesis_commit": genesis_commit, "chain_tip_commit": chain.entries[-1].commit,
                               "chain_entries": len(chain.entries), "pilot_repository": str(Path(pilot).resolve()),
                               "pilot_branch_commit": pilot_branch,
                               "pilot_objects_before": pilot_objects,
                               "pilot_objects_after": pilot_replay.text(pilot, "count-objects", "-v")}
    return digests, times, genesis_commit


def raw_rows(profiler: cProfile.Profile, name: str, file_suffix: str) -> list[dict]:
    """The profiler's own unrounded rows for one function: primitive and total calls, own and cumulative seconds
    (13d's GR71: the fold's raw row)."""

    stats = pstats.Stats(profiler, stream=io.StringIO())
    return [{"function": f"{Path(file).name}:{line}:{function}", "primitive_calls": primitive, "calls": calls,
             "own_s": own, "cumulative_s": cumulative}
            for (file, line, function), (primitive, calls, own, cumulative, _) in stats.stats.items()
            if function == name and file.endswith(file_suffix)]


def profile_of(profiler: cProfile.Profile, top: int = 30) -> list[dict]:
    stats = pstats.Stats(profiler, stream=io.StringIO())
    rows = sorted(stats.stats.items(), key=lambda item: item[1][2], reverse=True)[:top]  # by own time
    return [{"function": f"{Path(file).name}:{line}:{name}", "calls": calls, "own_s": round(own, 6),
             "cumulative_s": round(cumulative, 6)} for (file, line, name), (_, calls, own, cumulative, _) in rows]


# -- the run --------------------------------------------------------------------------------------------------------

def check_outputs(*outputs: tuple[Path, str]) -> None:
    for path, label in outputs:
        if os.path.lexists(path):
            raise Refused(f"{label} {path} exists; the harness never reuses or overwrites an output")
        check_place(path)


def quiet(call, *args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        code = call(*args)
    return code, out.getvalue()


def key_pair(work: Path, given: Path | None) -> tuple[Path, Path]:
    if given is not None:
        return given, given.with_name(given.name + ".pub")
    keys = work / "keys"
    keys.mkdir()
    private = keys / "ssds-perf"
    subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-C", "ssds-perf", "-f", str(private)],  # noqa: S603
                   check=True, stdin=subprocess.DEVNULL, capture_output=True, timeout=60)
    return private, keys / "ssds-perf.pub"


def sign(private: Path, message: Path, folder: Path) -> Path:
    folder.mkdir()
    target = folder / "approval-message.txt"
    shutil.copyfile(message, target)
    subprocess.run(["ssh-keygen", "-q", "-Y", "sign", "-f", str(private), "-n", "ssds", str(target)],  # noqa: S603
                   check=True, stdin=subprocess.DEVNULL, capture_output=True, timeout=60)
    return folder / "approval-message.txt.sig"


def size_of(root: Path) -> int:
    total = 0
    for directory, _, names in os.walk(root):
        for name in names:
            total += os.lstat(os.path.join(directory, name)).st_size
    return total


def environment() -> dict:
    git_version = subprocess.run(["git", "--version"], capture_output=True, text=True, check=False).stdout.strip()
    return {"python": platform.python_version(), "git": git_version, "machine": platform.machine(),
            "cpus": os.cpu_count(), "memory_kb": _meminfo("MemTotal")}


def _meminfo(field: str) -> int | None:
    try:
        for line in Path("/proc/meminfo").read_text().splitlines():
            if line.startswith(field + ":"):
                return int(line.split()[1])
    except OSError:
        pass
    return None


def import_time() -> float:
    code = "import time; t = time.perf_counter(); import ssds.cli; print(time.perf_counter() - t)"
    env = {**os.environ, "PYTHONPATH": str(REPOSITORY / "orchestrator" / "src"), "PYTHONDONTWRITEBYTECODE": "1"}
    result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=env, check=True)  # noqa: S603
    return round(float(result.stdout.strip()), 6)


def run(args: argparse.Namespace) -> int:
    shape = Shape(args.files, int(args.megabytes * 1_000_000), args.commits, args.baseline_index, args.merge_every,
                  args.seed)
    shape.check()
    work, report_path = args.work.absolute(), args.report.absolute()
    check_outputs((work, "--work"), (report_path, "--report"))
    pilot_genesis.check_not_default(work / "home")
    pilot_genesis.check_not_default(report_path)
    if args.key is not None and not args.key.with_name(args.key.name + ".pub").is_file():
        raise Refused(f"--key {args.key} has no {args.key.name}.pub beside it")
    for path in args.exclude_key:
        if not path.is_file():
            raise Refused(f"--exclude-key {path} is not a file")
    work.mkdir()
    report: dict = {"schema": REPORT_SCHEMA, "shape": dataclasses.asdict(shape), "environment": environment()}
    phases: dict = {}
    started = time.perf_counter()
    report["upstream"] = build_upstream(work, shape)
    phases["upstream_s"] = time.perf_counter() - started
    ssds_dir, pilot, map_path, home = work / "operator-ssds", work / "pilot.git", work / "pilot.map", work / "home"
    write_ssds(ssds_dir)
    counters = Counters()
    with counters.installed():
        counters.take()
        started = time.perf_counter()
        pilot_replay.build(work / "upstream.git", report["upstream"]["head"], report["upstream"]["baseline"],
                           ssds_dir, pilot, map_path)
        phases["build_s"] = time.perf_counter() - started
        phases["build_counts"] = counters.take()
        private, public = key_pair(work, args.key)
        prepare_argv = ["prepare", "--source", str(work / "upstream.git"), "--pilot", str(pilot), "--map",
                        str(map_path), "--ssds", str(ssds_dir), "--project", PROJECT, "--ledger-id", LEDGER,
                        "--protocol", accepted_protocol(REPOSITORY), "--public-key", str(public), "--summary",
                        str(work / "summary.json")]
        for path in args.exclude_key:
            prepare_argv += ["--exclude-key", str(path.absolute())]
        with ssds_home(home):
            started = time.perf_counter()
            code, said = quiet(pilot_genesis.main, prepare_argv)
            phases["prepare_s"] = time.perf_counter() - started
            if code != 0:
                raise Refused(f"pilot_genesis prepare exited {code}: {said.strip()}")
            signature = sign(private, home / "genesis" / LEDGER / "approval-message.txt", work / "signature")
            started = time.perf_counter()
            code, said = quiet(pilot_genesis.main, ["admit", "--pilot", str(pilot), "--ledger-id", LEDGER,
                                                    "--signature", str(signature)])
            phases["admit_s"] = time.perf_counter() - started
            if code != 0:
                raise Refused(f"pilot_genesis admit exited {code}: {said.strip()}")
            phases["genesis_counts"] = counters.take()
            report["phases"] = phases
            replay_profiler = cProfile.Profile() if args.profile_replay else None
            if replay_profiler is not None:
                replay_profiler.enable()
            try:
                report["steps"] = replay_steps(pilot, map_path, counters)
            finally:
                if replay_profiler is not None:
                    replay_profiler.disable()
    report["replay_profiled"] = replay_profiler is not None
    if replay_profiler is not None:
        report["profile_replay_top"] = profile_of(replay_profiler)
    report["memory_scope"] = ("peak_rss_kb and rss_kb: this process, per step; Git's children: "
                              "children_peak_rss_kb, one run-wide peak")
    report["digests"] = [{"position": step["position"], "digest": step["digest"]} for step in report["steps"]]
    profiler = cProfile.Profile()
    started = time.perf_counter()
    profiler.enable()
    rederived, _, _ = rederive_digests(home, pilot, LEDGER)
    profiler.disable()
    report["rederive"] = {"profiled_s": time.perf_counter() - started, "equal": rederived == report["digests"]}
    report["profile_top"] = profile_of(profiler)
    report["import_ssds_cli_s"] = import_time()
    report["home_bytes"] = size_of(home)
    report["children_peak_rss_kb"] = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    report["totals"] = totals(report)
    with report_path.open("x", encoding="utf-8") as handle:  # never overwrite, atomically
        json.dump(report, handle, indent=2, sort_keys=True)
        handle.write("\n")
    print(json.dumps(report["totals"], indent=2, sort_keys=True))
    return 0


def replay_steps(pilot: Path, map_path: Path, counters: Counters) -> list[dict]:
    """Genesis's position, then one ``advance`` and one ``serve`` per pilot commit, each with a new composition, as
    each operator command builds one."""

    from ssds.cli import Composition

    def measured(index: int, advanced: dict | None) -> dict:
        reset = reset_peak()
        step: dict = {"index": index}
        started = time.perf_counter()
        if advanced is not None:
            moved = pilot_replay.advance(pilot, map_path)
            step["advance_s"] = time.perf_counter() - started
            step["pilot"] = moved["pilot"]
            started = time.perf_counter()
            composition = Composition(LEDGER, pilot)
            served = composition.serve("pilot")
            step["serve_s"] = time.perf_counter() - started
            if "refused" in served:
                raise Refused(served["refused"])
            step["absorbed"] = served["absorbed"]
        else:
            composition = Composition(LEDGER, pilot)
        step.update(position_measures(composition, counters, reset))
        return step

    steps = [measured(0, None)]
    remaining = len(pilot_replay.line_of(pilot)) - 1
    for index in range(1, remaining + 1):
        steps.append(measured(index, {}))
    return steps


def position_measures(composition, counters: Counters, reset: bool) -> dict:
    """The measures of the position a step leaves: its digest and the time to derive it, the Git processes and blob
    reads counted since the last take, and memory. One owner for 13a's run and 11e's replay (``pilot_run``)."""

    started = time.perf_counter()
    found = digest_of(composition.access.chain(), composition)
    found["digest_s"] = time.perf_counter() - started
    found.update(counters.take())
    found.update(memory(reset))
    return found


def totals(report: dict) -> dict:
    steps = report["steps"][1:]

    def total(field: str) -> float:
        return round(sum(step.get(field, 0) for step in steps), 6)

    return {"steps": len(steps), "absorbed": sum(bool(step.get("absorbed")) for step in steps),
            "advance_s": total("advance_s"), "serve_s": total("serve_s"), "digest_s": total("digest_s"),
            "git_processes": int(total("git_processes")), "blobs_read": int(total("blobs_read")),
            "blob_bytes_read": int(total("blob_bytes_read")),
            "max_step_peak_rss_kb": max((step["peak_rss_kb"] or 0 for step in report["steps"]), default=0),
            "build_s": round(report["phases"]["build_s"], 6),
            "genesis_s": round(report["phases"]["prepare_s"] + report["phases"]["admit_s"], 6),
            "rederive_equal": report["rederive"]["equal"], "home_bytes": report["home_bytes"],
            "import_ssds_cli_s": report["import_ssds_cli_s"], "last_digest": report["digests"][-1]["digest"]}


def rederive(args: argparse.Namespace) -> int:
    report_path, home, pilot = args.report.absolute(), args.home.absolute(), args.pilot.absolute()
    check_outputs((report_path, "--report"))
    pilot_genesis.AdmissionHome.check_ledger_id(args.ledger_id)
    pilot_genesis.check_not_default(home)  # never the real home: a pilot home only
    pilot_genesis.check_only_this_ledger(home, args.ledger_id)
    pilot_genesis.check_outside(home, report_path, "--report", "the home")
    pilot_genesis.check_outside(pilot, report_path, "--report", "the pilot")
    pilot_replay.check_bare(pilot)
    profiler = cProfile.Profile() if args.profile else None
    started = time.perf_counter()
    if profiler is not None:
        profiler.enable()
    measures: dict = {}
    with subtrees(args.subtrees):
        digests, times, genesis_commit = rederive_digests(home, pilot, args.ledger_id, args.tier, measures)
    if profiler is not None:
        profiler.disable()
    report = {"schema": REPORT_SCHEMA, "mode": "rederive", "tier": args.tier, "subtrees": args.subtrees,
              "digests": digests, "ledger_id": args.ledger_id, "genesis_commit": genesis_commit,
              "times_s": [round(value, 6) for value in times], "total_s": time.perf_counter() - started,
              "profiled": profiler is not None, "binding": measures.pop("binding"), "measures": measures}
    if profiler is not None:
        report["profile_top"] = profile_of(profiler)
        report["fold_row"] = raw_rows(profiler, "_fold", "derivation/history.py")
    with report_path.open("x", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2, sort_keys=True)
        handle.write("\n")
    print(json.dumps({"positions": len(digests), "last_digest": digests[-1]["digest"] if digests else None,
                      "total_s": round(report["total_s"], 6)}, indent=2, sort_keys=True))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n", 1)[0])
    sub = parser.add_subparsers(dest="command", required=True)
    r = sub.add_parser("run", help="build a synthetic upstream and drive the pilot path over it")
    r.add_argument("--work", required=True, type=Path)
    r.add_argument("--report", required=True, type=Path)
    r.add_argument("--exclude-key", required=True, type=Path, action="append",
                   help="a live ledger's human public key file; repeat for each")
    r.add_argument("--key", type=Path, help="reuse this throwaway private key (its .pub beside it)")
    r.add_argument("--files", type=int, default=3000)
    r.add_argument("--megabytes", type=float, default=150.0)
    r.add_argument("--commits", type=int, default=184)
    r.add_argument("--baseline-index", type=int, default=53)
    r.add_argument("--merge-every", type=int, default=10)
    r.add_argument("--seed", type=int, default=1)
    r.add_argument("--profile-replay", action="store_true",
                   help="profile the replay itself; its times then include the profiler")
    r.set_defaults(run=run)
    d = sub.add_parser("rederive", help="re-derive every position of an existing run's home, reading only")
    d.add_argument("--home", required=True, type=Path)
    d.add_argument("--pilot", required=True, type=Path)
    d.add_argument("--report", required=True, type=Path)
    d.add_argument("--ledger-id", default=LEDGER)
    d.add_argument("--profile", action="store_true")
    d.add_argument("--tier", choices=("on", "off"), default="on",
                   help="off: today's eager reader, with no blob store or memo (the oracle; 13b)")
    d.add_argument("--subtrees", choices=("on", "off"), default="on",
                   help="off: 13d's subtree sharing off, today's listing on every tree read")
    d.set_defaults(run=rederive)
    args = parser.parse_args(argv)
    from ssds.interface.operations import Refused as OwnerRefused
    from ssds.ledger.qualification import HomeRefused
    from ssds.ledger.read import ChainRejected

    try:
        return args.run(args)
    except (Refused, HomeRefused, OwnerRefused, ChainRejected) as why:
        print(f"refused: {why}", file=sys.stderr)
        return 2
    except (OSError, ValueError) as why:
        print(f"failed: {why}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())
