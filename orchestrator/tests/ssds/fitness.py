"""Static sensor of the SSDS dependency rule (Manual §26.2) and the shadow boundary.

The checker reads source trees and ``pyproject.toml`` files only; it never imports
the code it checks. It reports every violation it sees as a :class:`Violation`
with the rule code of the Phase D plan (§4 of
``workplans/active/SSDS-8.0-G2-PHASE-D-PLAN.md``; B2 is the Phase H plan's H6R2, and the
forms beyond plain imports and calls are its H8R2). Fitness checks are sensors of
the dependency rule, not architecture truth: behaviour routed through runtime data
is invisible to them. ``RecordedLimitTests`` in ``test_fitness.py`` names what they do not see.
"""

from __future__ import annotations

import ast
import re
import sys
import tomllib
from collections import Counter
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path

SSDS = "ssds"
CORE = "ssds.core"
ROOT_MODULE = "ssds.cli"
PROGRAM_PYPROJECT = "orchestrator/pyproject.toml"
PROGRAM_SRC = "orchestrator/src"
#: Data that Core carries: listed, never read, whatever its name.
CORE_RESOURCES = f"{PROGRAM_SRC}/ssds/core/resources/"
CONSOLE_SCRIPTS = {"ssds": "ssds.cli:main"}
EXTENSION_GROUP = "ssds.extensions.v1"

COMPONENTS = ("content", "analyzers", "ledger", "derivation", "admission", "dispatcher", "interface")
FACADES = ("api", "spi")

#: Modules of each component that another owner may import; "" is the package itself.
PUBLIC: dict[str, frozenset[str]] = {
    "content": frozenset({""}),
    "analyzers": frozenset({""}),
    "ledger": frozenset({"read", "qualification", "append", "restore"}),
    "derivation": frozenset({""}),
    "admission": frozenset({"request"}),
    "dispatcher": frozenset({""}),
    "interface": frozenset({"render", "operations", "commands", "mcp", "envelope"}),  # the transports (step 8f)
}

#: Manual §26.2, per importing component: the other components it may import and which of their modules.
ALLOWED: dict[str, dict[str, frozenset[str]]] = {
    "content": {"analyzers": frozenset({""})},
    "analyzers": {"content": frozenset({""})},
    "ledger": {},
    "derivation": {
        "content": frozenset({""}),
        "analyzers": frozenset({""}),
        "ledger": frozenset({"read"}),
    },
    "admission": {
        "derivation": frozenset({""}),
        "ledger": frozenset({"read", "qualification", "append", "restore"}),
    },
    "dispatcher": {
        "derivation": frozenset({""}),
        "ledger": frozenset({"qualification"}),
        "interface": frozenset({"render"}),
        "admission": frozenset({"request"}),
    },
    "interface": {
        "derivation": frozenset({""}),
        "ledger": frozenset({"qualification"}),
        "admission": frozenset({"request"}),
    },
}

#: The rule code reported when a component imports a component or module its row does not allow.
ROW_CODE = {
    "content": "F1",
    "analyzers": "F1",
    "ledger": "F3",
    "derivation": "F2",
    "admission": "F4",
    "dispatcher": "F5",
    "interface": "F6",
}

CORE_PUBLIC = frozenset({f"{CORE}.api.v1", f"{CORE}.spi.v1"})
#: The root module mounts Core's command set, so it alone may also import Core's CLI module.
ROOT_CORE = CORE_PUBLIC | {f"{CORE}.cli"}
#: Derivation's row lists no Core module ("imports content, analyzers, ledger (read API) only").
NO_CORE = frozenset({"derivation"})
#: Import names of distributions whose names differ from them.
IMPORT_NAMES = {"python-frontmatter": "frontmatter", "pyyaml": "yaml"}

#: Pure standard-library modules derivation may import: no clock, network, environment,
#: process, filesystem or Git access is reachable through them.
DERIVATION_STDLIB = frozenset(
    {
        "__future__", "abc", "base64", "bisect", "collections", "dataclasses", "enum",
        "fractions", "functools", "graphlib", "hashlib", "heapq", "itertools", "json",
        "math", "operator", "re", "tomllib", "types", "typing",
    }
)  # tomllib parses bytes the ledger stores (the policy object); it reads no file
DERIVATION_IO_BUILTINS = frozenset({"open", "input", "breakpoint", "print"})
#: Git readers the facades derivation may import also expose (Review 0e49deb N2): derivation takes
#: trees and chains from its caller and may name none of them, by import or by attribute.
DERIVATION_IO_NAMES = frozenset({"read_tree", "GitReadError", "read_chain", "read_raw", "ledger_head", "ancestry",
                                 "branch_head", "commit_parents"})  # L4a: every content reader (gate-lift plan §4.6)
#: The facades that expose them (Review 517af45 NF1: only names reached through these count).
DERIVATION_IO_MODULES = frozenset({f"{SSDS}.content", f"{SSDS}.ledger.read"})
DYNAMIC_BUILTINS = frozenset({"__import__", "eval", "exec", "compile", "__builtins__", "__loader__", "__spec__"})
DYNAMIC_MODULES = frozenset({"importlib", "builtins", "pkgutil", "runpy", "zipimport", "pickle", "marshal", "shelve"})

#: Components that may start a process (Git reads for content and the ledger; the append).
PROCESS_OWNERS = frozenset({"content", "ledger"})
PROCESS_MODULES = frozenset({"subprocess", "pty", "multiprocessing", "posix", "_posixsubprocess", "ctypes"})
#: Names that start a process wherever they come from; thread pools and ``asyncio`` servers start none.
PROCESS_NAMES = frozenset({"ProcessPoolExecutor", "create_subprocess_exec", "create_subprocess_shell"})
PROCESS_OS_CALLS = frozenset(
    {"system", "popen", "fork", "forkpty", "posix_spawn", "posix_spawnp"}
    | {f"exec{s}" for s in ("l", "le", "lp", "lpe", "v", "ve", "vp", "vpe")}
    | {f"spawn{s}" for s in ("l", "le", "lp", "lpe", "v", "ve", "vp", "vpe")}
)
#: Standard modules that no owner takes through another owner's module.
NOT_THROUGH_AN_OWNER = PROCESS_MODULES | DYNAMIC_MODULES | {"os", "sys", "io"}
LEDGER_APPEND = f"{SSDS}.ledger.append"
#: The modules that move the ledger ref (Phase H HR15): the append, and the two moves that choose another side.
LEDGER_WRITERS = frozenset({LEDGER_APPEND, f"{SSDS}.ledger.restore"})
#: All that a public module may take from a writer: anything else would give the writer to its importers.
WRITER_REFUSALS = frozenset({"AppendRefused", "AppendFailed", "AppendUnavailable"})
#: Named exceptions to B1 (Phase F plan §2; SD-164/R64): modules beyond content and ledger that may start a process,
#: each confining its target at run time (the governed product repository is never one).
PROCESS_EXCEPTIONS = frozenset({f"{SSDS}.admission.publish", f"{SSDS}.interface.envelope",
                                f"{SSDS}.dispatcher.runner", f"{SSDS}.dispatcher.harness",
                                f"{SSDS}.dispatcher.effects"})  # SD-164, R64: materialize rerun commits in scratch only
#: The modules that may run a writing Git subcommand: the ledger's two; the integration ref's compare-and-swap, fence
#: commits and the merge commit for C_n (L7, I9); the Git-envelope transport's run refs; and the rerun-commit writer's
#: frame refs/objects in scratch repositories (SD-164; gate-lift plan §4.7 R64).
GIT_WRITERS = LEDGER_WRITERS | frozenset({f"{SSDS}.admission.publish", f"{SSDS}.interface.envelope",
                         f"{SSDS}.dispatcher.effects"})
#: Git subcommands that write objects, refs, the index or files.
WRITING_GIT = frozenset(
    {
        "add", "am", "apply", "branch", "checkout", "checkout-index", "cherry-pick", "clean", "clone", "commit",
        "commit-tree", "config", "fast-import", "fetch", "fetch-pack", "filter-branch", "gc", "hash-object",
        "index-pack", "init", "merge", "mktag", "mktree", "mv", "notes", "pack-objects", "pack-refs", "prune",
        "prune-packed", "pull", "push", "read-tree", "rebase", "repack", "replace", "reset", "restore", "revert",
        "rm", "send-pack", "stash", "switch", "symbolic-ref", "tag", "unpack-objects", "update-index", "update-ref",
        "update-server-info", "worktree", "write-tree",
    }
)
#: Those that are words of Git and of nothing else.
GIT_ONLY_WORDS = frozenset(word for word in WRITING_GIT if "-" in word) | {"push", "mktag", "mktree"}
#: Git's options that take the next argument as their value.
GIT_VALUE_OPTIONS = frozenset({"-C", "-c", "--git-dir", "--work-tree", "--namespace"})
#: The shared options of a Git process (Phase H H6R1, H6R2): ``ledger/read.py``'s, and ``content/git.py``'s own copy.
GIT_OPTIONS = frozenset({"HARDENED", "_NO_REPLACE"})
#: What the durable-write check lists beside a Git process that can write (Phase H H4R7): the functions, and the methods
#: of a path or an open file, that change a file or a folder, those of an open descriptor included.
MUTATIONS = frozenset(
    {f"os.{name}" for name in (
        "write", "writev", "pwrite", "pwritev", "sendfile", "copy_file_range", "fsync", "fdatasync", "sync", "mkdir",
        "makedirs", "link", "rename", "renames", "replace", "remove", "unlink", "rmdir", "removedirs", "truncate",
        "ftruncate", "symlink", "chmod", "fchmod", "lchmod", "chown", "fchown", "lchown", "mkfifo", "mknod", "utime",
        "posix_fallocate", "setxattr", "removexattr")}
    | {f"shutil.{name}" for name in ("rmtree", "move", "copy", "copy2", "copyfile", "copyfileobj", "copymode", "copystat",
                                     "copytree", "make_archive", "unpack_archive")}
    | {f"tempfile.{name}" for name in ("TemporaryDirectory", "TemporaryFile", "NamedTemporaryFile", "SpooledTemporaryFile",
                                       "mkdtemp", "mkstemp")}
)
MUTATING_METHODS = frozenset({"write", "flush", "writelines", "truncate", "write_text", "write_bytes", "mkdir", "touch",
                              "unlink", "rename", "replace", "rmdir", "chmod", "symlink_to", "hardlink_to"})
OPENERS = frozenset({"open", "io.open", "os.open", "io.FileIO", "codecs.open"})
READING_FLAGS = frozenset({"O_RDONLY", "O_NOFOLLOW", "O_NONBLOCK", "O_DIRECTORY", "O_CLOEXEC"})
PROCESS_STARTERS = frozenset({f"subprocess.{name}" for name in ("run", "Popen", "call", "check_call", "check_output")}
                             | {f"os.{name}" for name in PROCESS_OS_CALLS})
#: Lists of leading Git options that a command expands; any other expanded list may hold the subcommand.
GIT_OPTION_LISTS = GIT_OPTIONS | {"_DURABLE", "_PINNED"}
MODELS_MARKER = "ssds80/models"
#: The sensor and its own discriminators name the models directory as data; their imports are still checked.
SENSOR_FILES = frozenset({"orchestrator/tests/ssds/fitness.py", "orchestrator/tests/ssds/test_fitness.py"})
#: A string naming a component module or the root module (Core may name only itself).
_NAMES_SSDS_MODULE = re.compile(rf"^ssds\.(?:{'|'.join(COMPONENTS + FACADES)}|cli)(?:\.|$)")


@dataclass(frozen=True, order=True)
class Violation:
    code: str
    path: str
    detail: str


@dataclass(frozen=True)
class _Import:
    target: str  # absolute module name
    names: tuple[str, ...]  # names imported from it by ``from target import ...`` (empty otherwise)
    line: int


@dataclass(frozen=True)
class _Module:
    name: str
    path: Path
    tree: ast.Module


def _module_name(root: Path, path: Path) -> str:
    parts = list(path.relative_to(root).with_suffix("").parts)
    if parts[-1] == "__init__":
        parts.pop()
    return ".".join(parts)


def _load(root: Path) -> list[_Module]:
    modules = []
    for path in sorted(root.rglob("*.py")):
        if path.is_relative_to(root / SSDS / "core" / "resources") or path.is_symlink():  # data; a link is an F9 itself
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        modules.append(_Module(_module_name(root, path), path, tree))
    return modules


def _parent(module: _Module, node: ast.ImportFrom) -> str:
    """The module a ``from`` import names, a relative one resolved."""

    if not node.level:
        return node.module or ""
    is_package = module.path.name == "__init__.py"
    base = (module.name if is_package else module.name.rpartition(".")[0]).split(".")
    if node.level > 1:
        base = base[: -(node.level - 1)]
    return ".".join(base + ([node.module] if node.module else []))


def _dotted(node: ast.expr) -> tuple[str, list[str]] | None:
    """``x.p1.p2`` -> ("x", ["p1", "p2"]); None if it does not start at a name."""

    parts: list[str] = []
    while isinstance(node, ast.Attribute):
        parts.insert(0, node.attr)
        node = node.value
    return (node.id, parts) if isinstance(node, ast.Name) else None


def _imports(module: _Module, known: frozenset[str]) -> list[_Import]:
    """Every import in the module, relative ones resolved, ``from M import m`` resolved to ``M.m``."""

    found: list[_Import] = []
    for node in ast.walk(module.tree):
        if isinstance(node, ast.Import):
            found.extend(_Import(alias.name, (), node.lineno) for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            parent = _parent(module, node)
            plain: list[str] = []
            for alias in node.names:
                child = f"{parent}.{alias.name}"
                if child in known:
                    found.append(_Import(child, (), node.lineno))
                else:
                    plain.append(alias.name)
            if plain:
                found.append(_Import(parent, tuple(plain), node.lineno))
    return found


def _bound(module: _Module) -> dict[str, set[str]]:
    """What each name denotes that an import binds, wherever in the file the import stands (scope is ignored)."""

    found: dict[str, set[str]] = {}
    for node in ast.walk(module.tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                name = alias.asname or alias.name.split(".")[0]
                found.setdefault(name, set()).add(alias.name if alias.asname else name)
        elif isinstance(node, ast.ImportFrom):
            for alias in node.names:
                denoted = found.setdefault(alias.asname or alias.name, set())
                denoted.add(f"{_parent(module, node)}.{alias.name}")
                if alias.name == "os":  # taken for the module ``os``, whichever module gives it on
                    denoted.add("os")
    return found


def _chains(module: _Module, bound: dict[str, set[str]]) -> list[tuple[str, list[str], int]]:
    """Every whole attribute chain on an imported name: what the name denotes, the attributes, the line."""

    nodes = [node for node in ast.walk(module.tree) if isinstance(node, ast.Attribute)]
    inner = {id(node.value) for node in nodes}
    dotted = [(_dotted(node), node.lineno) for node in nodes if id(node) not in inner]
    return [(base, chain[1], line) for chain, line in dotted if chain for base in sorted(bound.get(chain[0], ()))]


def _reached(chains: list[tuple[str, list[str], int]], known: frozenset[str]) -> list[tuple[str, _Import]]:
    """For each chain on a program module, that module and the chain as an import: the deepest program module it
    reaches, and the name it takes there. The steps on the way are not uses of their own: ``import
    ssds.ledger.qualification`` makes every use of it pass through ``ssds.ledger``."""

    found = []
    for base, parts, line in chains:
        if base not in known:
            continue
        deepest, rest = base, parts
        while rest and f"{deepest}.{rest[0]}" in known:
            deepest, rest = f"{deepest}.{rest[0]}", rest[1:]
        found.append((base, _Import(deepest, tuple(rest[:1]), line)))
    return found


def _git_readers(module: _Module) -> list[tuple[str, int]]:
    """Git readers a module reaches through the content or ``ledger.read`` facade, by import or attribute.

    Python's binding and evaluation order (Reviews 137b763 NF4, d8bdfd3 NF6, b341109 NF7, df911c0 and
    39fe39b NF8). A name denotes a set of modules, bound by imports and by plain assignment of a bound
    name (``reader = content``); any other assignment unbinds it, and a bare annotation binds nothing.
    Each scope runs in source order, a binding taking effect after the expression it evaluates:

    - a class body runs where the class statement stands, with the bindings in force there;
    - a function may run whenever it is called after its definition, so a free name denotes what it
      denotes at the definition or after any later binding in the enclosing scope (never a class
      body's); a name the function itself binds, or a parameter, is local throughout it;
    - decorators, defaults, annotations and class bases are evaluated in the enclosing scope.

    An attribute is flagged when its base name may denote one of those modules; an unrelated object's
    attribute of the same spelling is not. A sensor, not a proof (Manual §26.2).
    """

    found: list[tuple[str, int]] = []

    functions = (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)
    scopes = (*functions, ast.ClassDef)

    def definition_time(node: ast.AST) -> list[ast.AST]:
        """What a function, lambda or class statement evaluates in its enclosing scope."""

        if isinstance(node, ast.ClassDef):
            return [*node.decorator_list, *node.bases, *(k.value for k in node.keywords)]
        arguments = node.args
        every = arguments.posonlyargs + arguments.args + arguments.kwonlyargs
        every += [a for a in (arguments.vararg, arguments.kwarg) if a]
        found_here = [*arguments.defaults, *(d for d in arguments.kw_defaults if d is not None)]
        found_here += [a.annotation for a in every if a.annotation is not None]
        if not isinstance(node, ast.Lambda):
            found_here += [*node.decorator_list, *([node.returns] if node.returns else [])]
        return found_here

    def own_nodes(body: list[ast.AST]):
        """The nodes of one scope; a nested scope is yielded with what it evaluates here, not entered."""

        stack = list(body)
        while stack:
            node = stack.pop()
            yield node
            stack.extend(definition_time(node) if isinstance(node, scopes) else ast.iter_child_nodes(node))

    def end(node: ast.AST) -> tuple[int, int]:
        return (node.end_lineno or node.lineno, node.end_col_offset or 0)

    def locals_of(node: ast.AST, nodes: list[ast.AST]) -> set[str]:
        """The names a function binds itself (imports, assignments, annotations, nested definitions)."""

        arguments = node.args
        names = {a.arg for a in arguments.posonlyargs + arguments.args + arguments.kwonlyargs}
        names |= {a.arg for a in (arguments.vararg, arguments.kwarg) if a}
        declared: set[str] = set()
        for inner in nodes:
            if isinstance(inner, ast.Import):
                names |= {alias.asname or alias.name.split(".")[0] for alias in inner.names}
            elif isinstance(inner, ast.ImportFrom):
                names |= {alias.asname or alias.name for alias in inner.names}
            elif isinstance(inner, ast.Assign):
                names |= {t.id for t in inner.targets if isinstance(t, ast.Name)}
            elif isinstance(inner, ast.AnnAssign) and isinstance(inner.target, ast.Name):
                names.add(inner.target.id)
            elif isinstance(inner, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and inner is not node:
                names.add(inner.name)
            elif isinstance(inner, (ast.Global, ast.Nonlocal)):
                declared |= set(inner.names)
        return names - declared

    Env = dict[str, frozenset[str]]

    def visit(body: list[ast.AST], start: Env, for_functions: Env | None = None) -> None:
        """One scope. ``for_functions`` is given for a class body: what its methods see instead of it."""

        bound: Env = dict(start)
        history: list[tuple[tuple[tuple[int, int], int], str, frozenset[str]]] = []
        nodes = list(own_nodes(body))
        events: list[tuple[tuple[tuple[int, int], int], ast.AST]] = []
        for node in nodes:
            if isinstance(node, (ast.Import, ast.ImportFrom, ast.Assign, ast.AnnAssign)):
                events.append(((end(node), 1), node))
            elif isinstance(node, scopes):
                events.append(((end(node), 0), node))  # its body or definition, then its name is bound
            elif isinstance(node, ast.Attribute) and node.attr in DERIVATION_IO_NAMES:
                events.append((((node.lineno, node.col_offset), 0), node))
        nested: list[tuple[tuple[tuple[int, int], int], ast.AST, Env]] = []

        def bind(at: tuple[tuple[int, int], int], name: str, modules: frozenset[str]) -> None:
            bound[name] = modules
            history.append((at, name, modules))

        for at, node in sorted(events, key=lambda e: e[0]):
            if isinstance(node, ast.Attribute):
                base = _dotted(node.value)
                if base and any(".".join([m, *base[1]]) in DERIVATION_IO_MODULES for m in bound.get(base[0], ())):
                    found.append((node.attr, node.lineno))
            elif isinstance(node, scopes):
                nested.append((at, node, dict(bound)))
                if not isinstance(node, ast.Lambda):
                    bind((at[0], 1), node.name, frozenset())
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    name = alias.asname or alias.name.split(".")[0]
                    bind(at, name, frozenset({alias.name if alias.asname else name}))
            elif isinstance(node, ast.ImportFrom):
                parent = _parent(module, node)
                for alias in node.names:
                    if parent in DERIVATION_IO_MODULES and alias.name in DERIVATION_IO_NAMES:
                        found.append((alias.name, node.lineno))
                    bind(at, alias.asname or alias.name, frozenset({f"{parent}.{alias.name}"}))
            elif node.value is not None:  # Assign, valued AnnAssign: what the value denotes, or nothing tracked
                targets = node.targets if isinstance(node, ast.Assign) else [node.target]
                source = _dotted(node.value)
                modules = frozenset(".".join([m, *source[1]]) for m in bound.get(source[0], ())) if source else frozenset()
                for target in targets:
                    if isinstance(target, ast.Name):
                        bind(at, target.id, modules)

        def callable_view(at: tuple[tuple[int, int], int], snapshot: Env) -> Env:
            """What a function defined at ``at`` may see of this scope: then, or after any later binding."""

            if for_functions is not None:
                return for_functions
            view = {name: set(modules) for name, modules in snapshot.items()}
            for when, name, modules in history:
                if when > at:
                    view.setdefault(name, set()).update(modules)
            return {name: frozenset(modules) for name, modules in view.items()}

        for at, node, snapshot in nested:
            seen = callable_view(at, snapshot)
            if isinstance(node, ast.ClassDef):
                visit(node.body, snapshot if for_functions is None else for_functions, seen)
            else:
                inner_body = node.body if isinstance(node.body, list) else [ast.Expr(node.body)]
                own = locals_of(node, list(own_nodes(inner_body)))
                visit(inner_body, {name: m for name, m in seen.items() if name not in own})

    visit(module.tree.body, {})
    return found


def durable_calls(src: Path, shared: frozenset[str], *scripts: Path) -> dict[str, Counter[str]]:
    """Every call that can change a file, a folder or a repository, by the outermost function it stands in, in ``src/ssds``
    outside ``core/`` and in ``scripts``, as ``scripts.<name>`` (Phase H H4R7): of ``MUTATIONS``, of an opener that may write, of a function of ``shared`` (as
    ``module:name``, those named ``...git`` start Git), and of whatever starts a process, under any name an import gives.
    A Git process that only reads is left out. What cannot be told has a ``?``: a subcommand or flags that are no literal;
    one of them passed on and not called is a ``value``. A sensor, not a proof: a method is known by its name alone, but
    in ``derivation``, which can reach no file (F8), and a name an assignment gives shows as a value."""

    beside = [_Module(f"{SSDS}.scripts.{p.stem}", p, ast.parse(p.read_text(encoding="utf-8"))) for p in scripts]
    modules = {m.name: m for m in [*_load(src), *beside] if m.name.split(".")[0] == SSDS and _owner(m.name) != "core"}
    bound = {name: _bound(module) for name, module in modules.items()}
    own = {name: {node.name for node in module.tree.body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
           for name, module in modules.items()}
    writers = {f"{SSDS}.{name.replace(':', '.')}" for name in shared}
    methods = {name.rpartition(".")[2] for name in shared if "." in name.partition(":")[2]}

    def given(name: str) -> str:
        """The name's own module, where the one it is taken from only gives it on."""

        module, _, last = name.rpartition(".")
        while name not in modules and module in modules and last not in own[module] and len(bound[module].get(last, ())) == 1:
            (name,) = bound[module][last]
            module, _, last = name.rpartition(".")
        return name

    found: dict[str, Counter[str]] = {}
    for module in modules.values():
        here, reaches = module.name.removeprefix(f"{SSDS}."), _owner(module.name) != "derivation"

        def denoted(node: ast.expr, defined: dict[str, str]) -> set[str]:
            dotted = _dotted(node)
            if dotted is None:
                return set()
            base, parts = dotted
            if base == "self" and len(parts) == 1 and parts[0] in defined:
                return {defined[parts[0]]}
            if base in own[module.name]:
                return {".".join([module.name, base, *parts])}
            if base in bound[module.name]:
                return {given(".".join([name, *parts])) for name in bound[module.name][base]}
            return {"open"} if base == "open" and not parts else set()

        def label(name: str) -> str | None:
            if name in writers and not name.endswith("git"):
                return name.rpartition(".")[2]
            return name if name in MUTATIONS else None

        def called(node: ast.Call, defined: dict[str, str]) -> str | None:
            names = denoted(node.func, defined)
            for name in names:
                if name in PROCESS_STARTERS or name in writers and name.endswith("git"):
                    argv = [a for a in node.args if isinstance(a, (ast.List, ast.Tuple, ast.BinOp))]
                    return _git_verb(argv[0] if argv else None, name in writers)
                if name in OPENERS:
                    return _flags(node) if name == "os.open" else _opening(node, name, 1)
                if label(name) is not None:
                    return label(name)
            if names or not isinstance(node.func, ast.Attribute):
                return None
            name = node.func.attr
            if name in methods:
                return name
            if name == "open" and reaches:
                return _opening(node, ".open", 0)
            one = len(node.args) == 1 and not node.keywords  # ``str.replace`` takes two
            return f".{name}" if name in MUTATING_METHODS and reaches and (name != "replace" or one) else None

        def visit(node: ast.AST, where: str, defined: dict[str, str]) -> None:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and (
                    where == "<module>" or where.endswith(".")):
                inner = node.name if where == "<module>" else where + node.name
                if isinstance(node, ast.ClassDef):
                    defined = {n.name: f"{module.name}.{inner}.{n.name}" for n in node.body
                               if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
                    inner += "."
                where = inner
            what = None
            if isinstance(node, ast.Call):
                what = called(node, defined)
                func = node.func.value if isinstance(node.func, ast.Attribute) else node.func
                children = [*([] if func is node.func and isinstance(func, ast.Name) else [func]), *node.args,
                            *node.keywords]
            elif isinstance(node, (ast.Name, ast.Attribute)) and isinstance(node.ctx, ast.Load):
                names = denoted(node, defined)
                known = {n for n in names if n in PROCESS_STARTERS | OPENERS | MUTATIONS | writers}
                last = node.attr if isinstance(node, ast.Attribute) else ""
                if known:
                    what = f"value {min(known).rpartition('.')[2] if known <= writers else min(known)}"
                elif not names and reaches and last in MUTATING_METHODS | methods | {"open"}:
                    what = f"value .{last}"
                children = [node.value] if isinstance(node, ast.Attribute) and not names else []
            else:
                notes = ("annotation", "returns")
                children = [child for name, value in ast.iter_fields(node) if name not in notes
                            for child in (value if isinstance(value, list) else [value]) if isinstance(child, ast.AST)]
            if what is not None:
                found.setdefault(f"{here}:{where.rstrip('.').removesuffix('.__init__')}", Counter())[what] += 1
            for child in children:
                visit(child, where, defined)

        visit(module.tree, "<module>", {})
    return found


def durable_problems(found: Mapping[str, Mapping[str, int]], table: Iterable[tuple[str, Mapping[str, int]]]) -> list[str]:
    """Where :func:`durable_calls` and a table of the same calls differ; a function may have several lines there."""

    named: dict[str, Counter[str]] = {}
    for site, calls in table:
        named.setdefault(site, Counter()).update(calls)
    out = []
    for site in sorted({*found, *named}):
        there, said = Counter(found.get(site, {})), named.get(site, Counter())
        out += [f"{site}: {call}: {there[call]} in the source, {said[call]} in the table"
                for call in sorted({*there, *said}) if there[call] != said[call]]
    return out


def _git_verb(argv: ast.expr | None, git: bool) -> str | None:
    """``git <subcommand>`` of an argument list that can write, or None; ``git ?`` where it is no literal."""

    def words_of(node: ast.expr | None) -> list[ast.expr]:
        if isinstance(node, ast.BinOp):
            return [*words_of(node.left), node.right]
        return list(node.elts) if isinstance(node, (ast.List, ast.Tuple)) else []

    rest = words_of(argv)
    if not git:
        if not rest or not _literal(rest[0]):
            return "process ?"
        if _literal(rest[0]) != "git":
            return f"process {_literal(rest[0])}"
        rest = rest[1:]
    words = [_literal(e) for e in rest]
    while rest:
        first = rest[0].values[0] if isinstance(rest[0], ast.JoinedStr) and rest[0].values else rest[0]
        options = isinstance(first, ast.Starred) and isinstance(first.value, ast.Name) and first.value.id in GIT_OPTION_LISTS
        if not options and not _literal(first).startswith("-"):
            break
        rest = rest[2:] if _literal(first) in GIT_VALUE_OPTIONS else rest[1:]
    verb = _literal(rest[0]) if rest else ""
    if not verb:
        return "git ?"
    if verb == "hash-object" and "-w" not in words:  # only with that option does it write
        return None if all(map(_literal, rest)) else "git hash-object ?"
    return f"git {verb}" if verb in WRITING_GIT else None


def _opening(node: ast.Call, name: str, at: int) -> str | None:
    """An ``open`` that may write: its mode is at ``at`` or named; one that is no literal has a ``?``."""

    given = [*node.args[at:at + 1], *(k.value for k in node.keywords if k.arg == "mode")]
    if not given or _literal(given[0]) and not set(_literal(given[0])) & set("wax+"):
        return None
    return name if _literal(given[0]) else f"{name} ?"


def _flags(node: ast.Call) -> str | None:
    """An ``os.open`` that may write; one whose flags are not all named has a ``?``."""

    flags = node.args[1] if len(node.args) > 1 else None
    names = [_dotted(n) for n in ast.walk(flags) if isinstance(n, ast.Attribute)] if flags else []
    given = {n[1][-1] for n in names if n}
    if given - READING_FLAGS:
        return "os.open"
    plain = {id(n.value) for n in ast.walk(flags) if isinstance(n, ast.Attribute)} if flags else set()
    other = [n for n in ast.walk(flags) if isinstance(n, ast.Name) and id(n) not in plain] if flags else [flags]
    return "os.open ?" if other else None


def _docstring_nodes(tree: ast.Module) -> set[int]:
    ids = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            body = node.body
            if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant):
                ids.add(id(body[0].value))
    return ids


def _strings(tree: ast.Module, whole: bool = False) -> list[tuple[str, int]]:
    """The texts in the file, docstrings aside; if ``whole``, without the pieces of a formatted one."""

    skip = _docstring_nodes(tree)
    if whole:
        skip |= {id(piece) for node in ast.walk(tree) if isinstance(node, ast.JoinedStr) for piece in node.values}
    return [
        (node.value, node.lineno)
        for node in ast.walk(tree)
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in skip
    ]


def _git_subcommands(tree: ast.Module) -> list[tuple[str, int]]:
    """The subcommand of each argv-shaped list or tuple: ``["git", <options>, sub, ...]``, or the same without
    ``git``. An expanded element (``*HARDENED``) is left out; what is neither an option nor a literal string ends the
    reading, so one element of a list is judged and no other."""

    found = []
    for node in ast.walk(tree):
        if not isinstance(node, (ast.List, ast.Tuple)):
            continue
        rest = [e for e in node.elts if not isinstance(e, ast.Starred)]
        if rest and (_literal(rest[0]) == "git" or _literal(rest[0]).endswith("/git")):
            rest = rest[1:]
        while rest:
            start = rest[0].values[0] if isinstance(rest[0], ast.JoinedStr) and rest[0].values else rest[0]
            if not _literal(start).startswith("-"):
                break
            rest = rest[2:] if _literal(rest[0]) in GIT_VALUE_OPTIONS else rest[1:]
        if rest and _literal(rest[0]):
            found.append((_literal(rest[0]), rest[0].lineno))
    return found


def _literal(node: ast.expr) -> str:
    """A literal string; "" for anything else."""

    return node.value if isinstance(node, ast.Constant) and isinstance(node.value, str) else ""


def _git_without_options(tree: ast.Module) -> list[int]:
    """Lines of the list and tuple literals that begin with ``"git"`` and hold no shared options (Phase H H6R2)."""

    return [
        node.lineno
        for node in ast.walk(tree)
        if isinstance(node, (ast.List, ast.Tuple)) and node.elts
        and isinstance(node.elts[0], ast.Constant) and node.elts[0].value == "git"
        and not any(isinstance(e, ast.Starred) and isinstance(e.value, ast.Name) and e.value.id in GIT_OPTIONS
                    for e in node.elts)
    ]


def _called_builtins(tree: ast.Module) -> list[tuple[str, int]]:
    return [
        (node.func.id, node.lineno)
        for node in ast.walk(tree)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
    ]


def _names_used(tree: ast.Module) -> list[tuple[str, int]]:
    """Every name the module reads, called or not."""

    return [(node.id, node.lineno) for node in ast.walk(tree)
            if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load)]


def _names_bound(tree: ast.Module) -> set[str]:
    """The names the file binds by assignment, parameter or definition; ``_bound`` has those of its imports."""

    nodes = list(ast.walk(tree))
    names = {n.id for n in nodes if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}
    names |= {n.arg for n in nodes if isinstance(n, ast.arg)}
    return names | {n.name for n in nodes if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}


def _process_starts(module: _Module, imports: list[_Import],
                    chains: list[tuple[str, list[str], int]]) -> list[tuple[str, int]]:
    """What starts a process without one of ``PROCESS_MODULES``: the functions of ``os`` and ``PROCESS_NAMES``, each
    by use or by import, called or not."""

    found = [(f"os.{parts[0]}", line) for base, parts, line in chains if base == "os" and parts[0] in PROCESS_OS_CALLS]
    found += [(f"os.{name}", imp.line) for imp in imports if imp.target == "os" for name in imp.names
              if name in PROCESS_OS_CALLS | {"*"}]
    names = _names_used(module.tree) + [(name, imp.line) for imp in imports for name in imp.names]
    names += [(node.attr, node.lineno) for node in ast.walk(module.tree) if isinstance(node, ast.Attribute)]
    return found + [(name, line) for name, line in names if name in PROCESS_NAMES]


def _runs_as_main(tree: ast.Module) -> bool:
    for node in ast.walk(tree):
        if isinstance(node, ast.Compare) and isinstance(node.left, ast.Name) and node.left.id == "__name__":
            if any(isinstance(c, ast.Constant) and c.value == "__main__" for c in node.comparators):
                return True
    return False


def _owner(name: str) -> str | None:
    """The owner of a program module: ``core``, a component, a facade, ``cli`` or ``top``; None if unowned."""

    if name == SSDS:
        return "top"
    head, _, tail = name[len(SSDS) + 1 :].partition(".")
    if head == "core" or head in COMPONENTS or head in FACADES:
        return head
    if head == "cli" and not tail:
        return "cli"
    return None


def _split(target: str) -> tuple[str, str]:
    """``ssds.ledger.read`` -> ("ledger", "read")."""

    head, _, tail = target[len(SSDS) + 1 :].partition(".")
    return head, tail


def _declared_import_roots(pyproject: Path) -> frozenset[str]:
    config = tomllib.loads(pyproject.read_text(encoding="utf-8"))
    roots = set()
    for requirement in config["project"].get("dependencies", []):
        name = requirement
        for stop in "<>=!~;[ ":
            name = name.split(stop)[0]
        name = name.strip().lower()
        roots.add(IMPORT_NAMES.get(name, name.replace("-", "_")))
    return frozenset(roots)


def _relative(repo_root: Path, path: Path) -> str:
    return path.relative_to(repo_root).as_posix()


def _check_program_import(owner: str, imp: _Import, where: str) -> list[Violation]:
    """An import of a program module by a component, facade, the root module or the top package."""

    target = imp.target
    out: list[Violation] = []

    def v(code: str, detail: str) -> None:
        out.append(Violation(code, where, f"line {imp.line}: {detail}"))

    if owner == "top":
        v("F12", f"the top package imports nothing ({target})")
        return out
    if _owner(target) != owner:
        if "*" in imp.names and owner not in FACADES:
            v("F11", f"every name of another owner's module ({target})")
        for name in imp.names:
            if name in NOT_THROUGH_AN_OWNER:
                v("F11", f"{name} through {target}")
    if target == SSDS:
        return out
    head, tail = _split(target)
    if head == owner:
        return out
    if head == "cli":
        v("F12", f"nothing imports the root module ({target})")
        return out
    if head == "core":
        if owner in NO_CORE:
            v("F2", f"derivation imports no Core module ({target})")
        elif target not in (ROOT_CORE if owner == "cli" else CORE_PUBLIC):
            v("F11", f"{target} is not Core public API/SPI")
        return out
    if head in FACADES:
        if owner in COMPONENTS:
            v("F12", f"a component never imports the public facades ({target})")
        return out
    if head not in COMPONENTS:
        v("F11", f"{target} is not a public module of any component")
        return out
    private = [part for part in tail.split(".") if part.startswith("_")] if tail else []
    private += [name for name in imp.names if name.startswith("_")]
    if private:
        v("F11", f"private name or module {private} of {head}")
    if target in LEDGER_WRITERS and owner != "admission":
        v("F3", f"only admission imports what writes the ledger ({target})")
        return out
    if tail not in PUBLIC[head]:
        v("F11", f"{target} is internal to {head}")
        return out
    if owner in COMPONENTS:
        allowed = ALLOWED[owner].get(head)
        if allowed is None or tail not in allowed:
            v(ROW_CODE[owner], f"{owner} may not import {target}")
    return out


def _check_reached(owner: str, base: str, imp: _Import, exported: frozenset[str], where: str) -> list[Violation]:
    """An attribute chain on a program module (``_reached``), judged as an import of the module it reaches."""

    if imp.target == SSDS or _owner(imp.target) == owner:
        return []
    out: list[Violation] = []
    taken = [*imp.target[len(base) + 1 :].split("."), *imp.names]
    for name in taken:
        if name.startswith("_"):
            out.append(Violation("F11", where, f"line {imp.line}: private name {name} through {base}"))
    for name in imp.names:
        if name in NOT_THROUGH_AN_OWNER:
            out.append(Violation("F11", where, f"line {imp.line}: {name} through {imp.target}"))
    # a module that its package gives out is no internal of it: it is judged as the package
    target = f"{SSDS}.{_split(imp.target)[0]}" if imp.target in exported else imp.target
    if target != base:  # the import that bound the name is judged by itself
        out.extend(_check_program_import(owner, _Import(target, (), imp.line), where))
    return out


def check(repo_root: Path, repo_files: list[str], model_stems: frozenset[str]) -> list[Violation]:
    """Return every violation in the repository rooted at ``repo_root``.

    ``repo_files`` are the repository-relative paths to consider (tracked and
    untracked-not-ignored); ``model_stems`` are the Stage S model module names.
    """

    violations: list[Violation] = []
    src = repo_root / PROGRAM_SRC
    tests = repo_root / "orchestrator/tests"
    modules = _load(src) if src.is_dir() else []
    # Declared public modules resolve as modules even before their files exist.
    declared_public = {f"{SSDS}.{c}.{m}" for c, names in PUBLIC.items() for m in names if m}
    known = frozenset(m.name for m in modules) | declared_public
    pyproject = repo_root / PROGRAM_PYPROJECT
    declared = _declared_import_roots(pyproject) if pyproject.is_file() else frozenset()
    stdlib = frozenset(sys.stdlib_module_names)
    # Modules that their owner's package gives out as names of its own (``from . import queries``).
    exported = frozenset(
        f"{module.name}.{alias.name}" for module in modules
        if module.path.name == "__init__.py" and module.name.count(".") == 1
        for node in module.tree.body if isinstance(node, ast.ImportFrom) and node.level == 1 and not node.module
        for alias in node.names if alias.asname in (None, alias.name)
    )

    for module in modules:
        where = _relative(repo_root, module.path)
        if module.name != SSDS and not module.name.startswith(SSDS + "."):
            violations.append(Violation("F0", where, f"{module.name} is outside the {SSDS} package"))
            continue
        owner = _owner(module.name)
        if owner is None:
            violations.append(Violation("F0", where, f"{module.name} belongs to no §26.1 component"))
            continue
        if module.path.name == "__main__.py" or _runs_as_main(module.tree) or (
                owner != "core" and any(value == "__main__" for value, _ in _strings(module.tree, whole=True))):
            violations.append(Violation("F10", where, "a second runnable entry beside the root module"))
        if owner == "core":
            violations.extend(_check_core(module, known, where))
            continue
        imports = _imports(module, known)
        bound = _bound(module)
        chains = _chains(module, bound)
        reached = _reached(chains, known)
        may_start = owner in PROCESS_OWNERS or module.name in PROCESS_EXCEPTIONS
        for imp in imports:
            root = imp.target.split(".")[0]
            line = f"line {imp.line}"
            if root == SSDS:
                violations.extend(_check_program_import(owner, imp, where))
            elif root == "qualification" or root in model_stems:
                violations.append(Violation("F13", where, f"{line}: imports the Stage S models ({imp.target})"))
            elif root in DYNAMIC_MODULES:
                violations.append(Violation("F11", where, f"{line}: dynamic import machinery ({imp.target})"))
            elif root in stdlib:
                if owner == "derivation" and root not in DERIVATION_STDLIB:
                    violations.append(Violation("F8", where, f"{line}: {imp.target} is not on derivation's allowlist"))
                if root in PROCESS_MODULES and not may_start:
                    violations.append(Violation("B1", where, f"{line}: only content and ledger start processes ({imp.target})"))
            elif root in declared:
                if owner == "derivation":
                    violations.append(Violation("F8", where, f"{line}: {imp.target} is not on derivation's allowlist"))
            else:
                violations.append(Violation("F12", where, f"{line}: {imp.target} is not a declared dependency"))

        if owner == "derivation":
            for name, lineno in _git_readers(module):
                violations.append(Violation("F8", where, f"line {lineno}: derivation reads no Git ({name})"))
        for base, imp in reached:
            violations.extend(_check_reached(owner, base, imp, exported, where))
        for name, lineno in _names_used(module.tree):
            if name in DYNAMIC_BUILTINS:
                violations.append(Violation("F11", where, f"line {lineno}: dynamic code ({name})"))
        loaded = [line for base, parts, line in chains if base == "sys" and parts[0] == "modules"]
        loaded += [imp.line for imp in imports if imp.target == "sys" and {"modules", "*"} & set(imp.names)]
        for lineno in loaded:
            violations.append(Violation("F11", where, f"line {lineno}: the loaded modules (sys.modules)"))
        if owner == "derivation":
            own = _names_bound(module.tree) | bound.keys()
            io = _called_builtins(module.tree) + [use for use in _names_used(module.tree) if use[0] not in own]
            for name, lineno in io:
                if name in DERIVATION_IO_BUILTINS:
                    violations.append(Violation("F8", where, f"line {lineno}: derivation performs no I/O ({name})"))
        if not may_start:
            for name, lineno in _process_starts(module, imports, chains):
                detail = f"line {lineno}: only content and ledger start processes ({name})"
                violations.append(Violation("B1", where, detail))
        if module.name == f"{SSDS}.ledger":
            for imp in imports:
                if imp.target in LEDGER_WRITERS:
                    violations.append(Violation("F3", where, f"line {imp.line}: the ledger package re-exports {imp.target}"))
        head, tail = _split(module.name)
        if tail in PUBLIC.get(head, ()) and module.name not in LEDGER_WRITERS:
            for imp in [*imports, *(imp for _, imp in reached)]:
                if imp.target in LEDGER_WRITERS and not (imp.names and WRITER_REFUSALS.issuperset(imp.names)):
                    violations.append(Violation("F3", where, f"line {imp.line}: a public module takes from {imp.target}"))
        if may_start and module.name not in GIT_WRITERS:
            words = [word for word in _strings(module.tree, whole=True) if word[0] in GIT_ONLY_WORDS]  # docstrings do not count
            for value, lineno in _git_subcommands(module.tree) + words:
                if value in WRITING_GIT:
                    violations.append(Violation("B1", where, f"line {lineno}: writing Git subcommand {value!r}"))
        for lineno in _git_without_options(module.tree):
            violations.append(Violation("B2", where, f"line {lineno}: a Git command without the shared options"))
        for value, lineno in _strings(module.tree):
            if MODELS_MARKER in value:
                violations.append(Violation("F13", where, f"line {lineno}: names the Stage S models"))

    for module in _load(tests) if tests.is_dir() else []:
        where = _relative(repo_root, module.path)
        for imp in _imports(module, frozenset()):
            root = imp.target.split(".")[0]
            if root == "qualification" or root in model_stems:
                violations.append(Violation("F13", where, f"line {imp.line}: imports the Stage S models ({imp.target})"))
        if where in SENSOR_FILES:
            continue
        for value, lineno in _strings(module.tree):
            if MODELS_MARKER in value:
                violations.append(Violation("F13", where, f"line {lineno}: names the Stage S models"))

    for relative in repo_files:
        parents = Path(relative).parts[:-1]
        if SSDS in parents and relative.endswith(".py") and not relative.startswith(f"{PROGRAM_SRC}/ssds/") \
                and not relative.startswith("orchestrator/tests/"):
            violations.append(Violation("F9", relative, "program source lives under orchestrator/src/ssds/"))
        if relative.startswith(f"{PROGRAM_SRC}/ssds/") and not relative.startswith(CORE_RESOURCES) \
                and not relative.endswith((".py", "/py.typed")):
            violations.append(Violation("F9", relative, "the program package holds sources and Core's resources only"))
        if relative.startswith(f"{PROGRAM_SRC}/") and (repo_root / relative).is_symlink():
            violations.append(Violation("F9", relative, "a symbolic link in the program source"))
        if relative in ("orchestrator/setup.py", "orchestrator/setup.cfg"):
            violations.append(Violation("F10", relative, "a second place that can declare an entry"))

    violations.extend(_check_packaging(repo_root, repo_files))
    return sorted(set(violations))


def _check_core(module: _Module, known: frozenset[str], where: str) -> list[Violation]:
    """Manual §26.2: the Level 0 Core imports nothing from the SSDS components or the root module."""

    out: list[Violation] = []
    for imp in _imports(module, known):
        if imp.target.split(".")[0] == SSDS and not (imp.target == CORE or imp.target.startswith(CORE + ".")):
            if imp.target != SSDS:
                out.append(Violation("F7", where, f"line {imp.line}: Core imports {imp.target}"))
    for base, imp in _reached(_chains(module, _bound(module)), known):
        if imp.target not in (base, SSDS) and _owner(imp.target) != "core":
            out.append(Violation("F7", where, f"line {imp.line}: Core reaches {imp.target}"))
    for value, lineno in _strings(module.tree):
        if _NAMES_SSDS_MODULE.match(value):
            out.append(Violation("F7", where, f"line {lineno}: Core names {value!r}"))
    return out


def _check_packaging(repo_root: Path, repo_files: list[str]) -> list[Violation]:
    """One program: one distribution, one console script, the root module as its only entry."""

    out: list[Violation] = []
    programs = []
    for relative in repo_files:
        if Path(relative).name != "pyproject.toml" or relative.startswith(CORE_RESOURCES):
            continue
        if relative.startswith(f"{PROGRAM_SRC}/") and (repo_root / relative).is_symlink():  # an F9 itself
            continue
        config = tomllib.loads((repo_root / relative).read_text(encoding="utf-8"))
        project = config.get("project", {})
        groups = project.get("entry-points", {})
        if project.get("name") == "ssds":
            programs.append(relative)
        if relative != PROGRAM_PYPROJECT and "ssds" in project.get("scripts", {}):
            out.append(Violation("F10", relative, "a second distribution declares the ssds command"))
        if relative == PROGRAM_PYPROJECT:
            if project.get("scripts", {}) != CONSOLE_SCRIPTS:
                out.append(Violation("F10", relative, f"console scripts must be exactly {CONSOLE_SCRIPTS}"))
            if project.get("gui-scripts"):
                out.append(Violation("F10", relative, "the program declares [gui-scripts]"))
            if groups.get(EXTENSION_GROUP):
                out.append(Violation("F10", relative, "the program registers itself as an extension of itself"))
    if programs != [PROGRAM_PYPROJECT]:
        out.append(Violation("F9", PROGRAM_PYPROJECT, f"expected one ssds distribution at {PROGRAM_PYPROJECT}, found {programs}"))
    return out
