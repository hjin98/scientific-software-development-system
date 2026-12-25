"""The pinned Python analyzer: definition spans, derived ``IMPORTS`` and completeness (catalogue §1.3, §2.6, §14.5).

Every result is a pure function of the file's bytes under this analyzer's
identity; no host input is read. Its derived relations are complete for static
``import`` statements only, and it reports the constructs that make them
incomplete.
"""

from __future__ import annotations

import ast
import hashlib
import re as _re
import sys
import threading
import warnings
from collections import OrderedDict
from dataclasses import dataclass

from . import units as _units
from .reading import total

ANALYZER_ID = "ssds.analyzer.python/1"
LANGUAGE = "python"
#: The constructs for which this analyzer's IMPORTS relations are complete.
COMPLETE_CONSTRUCTS = ("import", "from-import")
#: Incompleteness markers it detects (catalogue §2.6).
MARKERS = ("dynamic-import", "dynamic-code", "relative-import-above-package")


@dataclass(frozen=True)
class Definition:
    qualname: str
    start: int  # byte offset of the first line (decorators included)
    end: int  # byte offset just after the last line


@dataclass(frozen=True)
class ImportFacts:
    modules: tuple[str, ...]  # absolute module names imported, sorted
    markers: tuple[str, ...]  # incompleteness markers found, sorted


def _line_offsets(data: bytes) -> list[int]:
    offsets = [0]
    for index, byte in enumerate(data):
        if byte == 0x0A:
            offsets.append(index + 1)
    return offsets


@total(lambda *_: None)
def _parse(data: bytes) -> ast.Module | None:
    """The module's syntax tree; the analyzed source's own compile warnings are its content, not the operator's."""

    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            return ast.parse(data)
    except (SyntaxError, ValueError, MemoryError):  # the parser reports its own nesting limit as a MemoryError
        return None


@total(lambda *_: ())
def definitions(data: bytes) -> tuple[Definition, ...]:
    """Every function and class definition, by qualified name within the module."""

    tree = _parse(data)
    return _definitions(tree, data) if tree is not None else ()


def _definitions(tree: ast.Module, data: bytes) -> tuple[Definition, ...]:
    offsets = _line_offsets(data)
    out: list[Definition] = []

    def visit(body: list[ast.stmt], prefix: str) -> None:
        for node in body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                name = f"{prefix}{node.name}"
                first = min([node.lineno] + [d.lineno for d in node.decorator_list])
                last = node.end_lineno or node.lineno
                end = offsets[last] if last < len(offsets) else len(data)
                out.append(Definition(name, offsets[first - 1], end))
                visit(node.body, name + ".")

    visit(tree.body, "")
    return tuple(out)


def module_names(path: str) -> tuple[str, ...]:
    """The dotted module names a path may be imported under: every suffix of its package path."""

    parts = path[: -len(".py")].split("/") if path.endswith(".py") else path.split("/")
    if parts and parts[-1] == "__init__":
        parts = parts[:-1]
    return tuple(".".join(parts[i:]) for i in range(len(parts)) if parts[i:])


def resolve_symbol(path: str, data: bytes, symbol: str) -> tuple[int, int] | None:
    """The span of ``symbol`` in the file, or None if it does not occur exactly once.

    ``symbol`` is a definition's qualified name, optionally preceded by one of
    the file's module names.
    """

    matches = symbol_matches(path, data, symbol)
    if matches is None or len(matches) != 1:
        return None
    return matches[0].start, matches[0].end


@total(lambda *_: None)
def symbol_matches(path: str, data: bytes, symbol: str) -> tuple[Definition, ...] | None:
    """Distinguish an unreadable module from a successful search with zero or multiple matches."""

    tree = _parse(data)
    if tree is None:
        return None
    names = module_names(path)
    return tuple(d for d in _definitions(tree, data)
                 if symbol == d.qualname or any(symbol == f"{m}.{d.qualname}" for m in names))


#: Retained ``imports`` facts, least recently used first (Phase F cost inquiry: one study iteration analyzed 718
#: distinct path/content inputs 2,872 times). A result is a pure function of the path (relative imports depend on
#: it) and the exact bytes, so the key is the path and the bytes' SHA-256; the facts are immutable, and an
#: incompleteness marker is part of them. The bound is on the retained objects' ``sys.getsizeof`` sizes, not a count.
_IMPORTS_BUDGET = 8 * 1024 * 1024
_imports_retained: OrderedDict[tuple[str, bytes], tuple[ImportFacts, int]] = OrderedDict()
_imports_size = 0
_imports_lock = threading.Lock()


def _retained_size(key: tuple[str, bytes], facts: ImportFacts) -> int:
    parts = (key, *key, facts, facts.modules, facts.markers, *facts.modules, *facts.markers)
    return sum(sys.getsizeof(part) for part in parts)


def imports(path: str, data: bytes) -> ImportFacts:
    """Absolute modules imported by the file, and the markers that make the set incomplete."""

    global _imports_size
    key = (path, hashlib.sha256(data).digest())
    with _imports_lock:
        held = _imports_retained.get(key)
        if held is not None:
            _imports_retained.move_to_end(key)
            return held[0]
    facts = _imports(path, data)
    size = _retained_size(key, facts)
    with _imports_lock:
        if key not in _imports_retained and size <= _IMPORTS_BUDGET:
            _imports_retained[key] = (facts, size)
            _imports_size += size
            while _imports_size > _IMPORTS_BUDGET:
                _imports_size -= _imports_retained.popitem(last=False)[1][1]
    return facts


_UNPARSED_IMPORTS = ImportFacts((), ("dynamic-code",))


@total(lambda *_: _UNPARSED_IMPORTS)
def _imports(path: str, data: bytes) -> ImportFacts:
    tree = _parse(data)
    if tree is None:
        return _UNPARSED_IMPORTS
    package = module_names(path)[0].split(".") if module_names(path) else []
    if not path.endswith("__init__.py"):
        package = package[:-1]
    modules: set[str] = set()
    markers: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                if node.level - 1 > len(package):
                    markers.add("relative-import-above-package")
                    continue
                base = package[: len(package) - (node.level - 1)]
                parent = ".".join(base + ([node.module] if node.module else []))
                modules.add(parent)
                modules.update(f"{parent}.{alias.name}" if parent else alias.name for alias in node.names if alias.name != "*")
            elif node.module:
                modules.add(node.module)
                modules.update(f"{node.module}.{alias.name}" for alias in node.names if alias.name != "*")
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id == "__import__":
                markers.add("dynamic-import")
            elif node.func.id in ("exec", "eval", "compile"):
                markers.add("dynamic-code")
        elif isinstance(node, ast.Attribute) and node.attr == "import_module":
            markers.add("dynamic-import")
    return ImportFacts(tuple(sorted(m for m in modules if m)), tuple(sorted(markers)))


# -- conformance facts (catalogue §14.3, §14.5) -------------------------------------------------------
#
# The facts the check library's Python templates read, each a pure function of the file's bytes. An
# unparsable file yields no facts and is reported as such by the caller (a missing required execution).


def parses(data: bytes) -> bool:
    return _parse(data) is not None


def _signature(node: ast.FunctionDef | ast.AsyncFunctionDef) -> str:
    decorators = "".join(f"@{ast.unparse(d)} " for d in node.decorator_list)
    return f"{decorators}{'async ' if isinstance(node, ast.AsyncFunctionDef) else ''}({ast.unparse(node.args)})" + (
        f" -> {ast.unparse(node.returns)}" if node.returns is not None else "")


@total(lambda *_: {})
def public_interface(data: bytes) -> dict[str, str]:
    """Public names and their signatures: module-level names not prefixed ``_`` (or ``__all__`` where
    declared), and the public methods of public classes (§14.5). A class's signature is its bases."""

    tree = _parse(data)
    if tree is None:
        return {}
    declared: set[str] | None = None
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "__all__" for t in node.targets):
            if isinstance(node.value, (ast.List, ast.Tuple)):
                declared = {e.value for e in node.value.elts if isinstance(e, ast.Constant) and isinstance(e.value, str)}

    def public(name: str) -> bool:
        return name in declared if declared is not None else not name.startswith("_")

    out: dict[str, str] = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and public(node.name):
            out[node.name] = _signature(node)
        elif isinstance(node, ast.ClassDef) and public(node.name):
            out[node.name] = "class(" + ", ".join(ast.unparse(b) for b in node.bases) + ")"
            for member in node.body:
                if isinstance(member, (ast.FunctionDef, ast.AsyncFunctionDef)) and \
                        (not member.name.startswith("_") or member.name == "__init__"):
                    out[f"{node.name}.{member.name}"] = _signature(member)
        elif isinstance(node, (ast.Assign, ast.AnnAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            for target in targets:
                if isinstance(target, ast.Name) and public(target.id) and target.id != "__all__":
                    out[target.id] = "value"
    return out


def is_test_file(path: str) -> bool:
    name = path.rsplit("/", 1)[-1]
    return path.endswith(".py") and (name.startswith("test_") or name.endswith("_test.py") or "/tests/" in f"/{path}")


@dataclass(frozen=True)
class TestFacts:
    tests: frozenset[str]  # test qualified names that are collected
    skipped: frozenset[str]  # tests marked, raising or calling skip, or under a skipping module or class
    xfail: frozenset[str]  # tests marked expected-to-fail
    assertions: tuple[tuple[str, int], ...]  # (test, assertion count)
    tolerances: tuple[tuple[str, float], ...]  # (test, largest tolerance literal it passes)
    shadowed: frozenset[str] = frozenset()  # earlier definitions a later one of the same name hides


_SKIP = ("skip", "skipIf", "skipUnless", "skipTest", "skipif", "importorskip", "SkipTest")
_XFAIL = ("xfail", "expectedFailure")
_TOLERANCE_KEYWORDS = ("rtol", "atol", "rel", "abs", "delta", "places", "tol", "tolerance")
_ASSERTING = ("assert", "assertEqual", "assertTrue", "assertFalse", "assertAlmostEqual", "assertIn", "assertRaises",
              "assert_allclose", "assert_array_equal", "approx")


def _names_in(node: ast.AST) -> set[str]:
    out = set()
    for inner in ast.walk(node):
        if isinstance(inner, ast.Name):
            out.add(inner.id)
        elif isinstance(inner, ast.Attribute):
            out.add(inner.attr)
    return out


@total(lambda *_: None)
def test_facts(data: bytes) -> TestFacts | None:
    tree = _parse(data)
    if tree is None:
        return None
    tests: set[str] = set()
    skipped: set[str] = set()
    xfail: set[str] = set()
    assertions: dict[str, int] = {}
    tolerances: dict[str, float] = {}

    def module_markers(body: list[ast.stmt]) -> set[str]:
        """Markers a module or class applies to all its tests: ``pytestmark``, a top-level skip or SkipTest."""

        found: set[str] = set()
        for stmt in body:
            if isinstance(stmt, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "pytestmark" for t in stmt.targets):
                found |= _names_in(stmt.value)
            elif isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Call):
                found |= _names_in(stmt.value.func) & {"skip", "importorskip", "skipTest"}
            elif isinstance(stmt, ast.Raise) and stmt.exc is not None:
                found |= _names_in(stmt.exc) & {"SkipTest", "skip"}
        return found

    def collected(body: list[ast.stmt]) -> bool:
        """``__test__ = False`` turns collection off for a module or class."""

        return not any(isinstance(stmt, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "__test__" for t in stmt.targets)
                       and isinstance(stmt.value, ast.Constant) and stmt.value.value is False for stmt in body)

    def visit_function(node: ast.FunctionDef | ast.AsyncFunctionDef, name: str, inherited: set[str]) -> None:
        tests.add(name)
        markers = inherited | set().union(*(_names_in(d) for d in node.decorator_list)) if node.decorator_list else set(inherited)
        body_calls = set()
        count = 0
        largest = 0.0
        for inner in ast.walk(node):
            if isinstance(inner, ast.Assert):
                count += 1
            elif isinstance(inner, ast.Call):
                called = _names_in(inner.func)
                body_calls |= called
                if called & set(_ASSERTING):
                    count += 1
                for keyword in inner.keywords:
                    if keyword.arg in _TOLERANCE_KEYWORDS and isinstance(keyword.value, ast.Constant) and \
                            isinstance(keyword.value.value, (int, float)) and not isinstance(keyword.value.value, bool):
                        value = float(keyword.value.value)
                        largest = max(largest, 10.0 ** -value if keyword.arg == "places" else value)
        raises_skip = any(isinstance(n, ast.Raise) and n.exc is not None and _names_in(n.exc) & {"SkipTest", "skip"}
                          for n in ast.walk(node))
        if markers & set(_SKIP) or body_calls & {"skip", "skipTest", "importorskip"} or raises_skip:
            skipped.add(name)
        if markers & set(_XFAIL) or body_calls & {"xfail"}:
            xfail.add(name)
        assertions[name] = count
        if largest:
            tolerances[name] = largest

    seen: dict[str, int] = {}
    shadowed: set[str] = set()
    if not collected(tree.body):
        return TestFacts(frozenset(), frozenset(), frozenset(), (), ())
    top = module_markers(tree.body)
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test"):
            seen[node.name] = seen.get(node.name, 0) + 1
            visit_function(node, node.name, set(top))
        elif isinstance(node, ast.ClassDef) and node.name.startswith("Test") or (
                isinstance(node, ast.ClassDef) and any("TestCase" in ast.unparse(b) for b in node.bases)):
            if not collected(node.body):
                continue
            class_markers = set(top) | module_markers(node.body)
            class_markers |= set().union(*(_names_in(d) for d in node.decorator_list)) if node.decorator_list else set()
            for member in node.body:
                if isinstance(member, (ast.FunctionDef, ast.AsyncFunctionDef)) and member.name.startswith("test"):
                    qualified = f"{node.name}.{member.name}"
                    seen[qualified] = seen.get(qualified, 0) + 1
                    visit_function(member, qualified, class_markers)
    # A later definition of the same name shadows the earlier test: that test is no longer collected.
    shadowed = {f"{name}#{i}" for name, count in seen.items() for i in range(1, count)}
    return TestFacts(frozenset(tests), frozenset(skipped), frozenset(xfail), tuple(sorted(assertions.items())),
                     tuple(sorted(tolerances.items())), frozenset(shadowed))


def _is_stub(node: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    body = list(node.body)
    if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant) and isinstance(body[0].value.value, str):
        docstring = body[0].value.value
        body = body[1:]
        if not body:
            return True
        if "TODO" in docstring and all(isinstance(s, ast.Pass) for s in body):
            return True
    if len(body) != 1:
        return False
    only = body[0]
    if isinstance(only, ast.Pass):
        return True
    if isinstance(only, ast.Expr) and isinstance(only.value, ast.Constant) and only.value.value is Ellipsis:
        return True
    if isinstance(only, ast.Raise) and only.exc is not None and "NotImplementedError" in _names_in(only.exc):
        return True
    return False


@total(lambda *_: frozenset())
def stubs(data: bytes) -> frozenset[str]:
    """Functions whose body is a placeholder: ``pass``, ``...``, ``raise NotImplementedError``, a docstring
    alone, or a ``TODO`` docstring with ``pass`` (§14.3 ``no_new_stubs``). Abstract methods are not stubs."""

    tree = _parse(data)
    if tree is None:
        return frozenset()
    out: set[str] = set()

    def visit(body: list[ast.stmt], prefix: str) -> None:
        for node in body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                abstract = any("abstractmethod" in _names_in(d) or "overload" in _names_in(d) for d in node.decorator_list)
                if not abstract and _is_stub(node):
                    out.add(prefix + node.name)
            elif isinstance(node, ast.ClassDef):
                visit(node.body, f"{prefix}{node.name}.")

    visit(tree.body, "")
    return frozenset(out)


def requirement_name(requirement: str) -> str:
    """The PEP 503 normalized project name of a requirement string."""

    head = requirement.strip().split(";")[0]
    for stop in "[<>=!~ @(":
        head = head.split(stop)[0]
    return "-".join(part for part in head.lower().replace("_", "-").replace(".", "-").split("-") if part)


_REQUIREMENTS_FILE = _re.compile(r"(^|/)([^/]*(requirements|constraints)[^/]*\.(txt|in)|requirements/[^/]+\.(txt|in))\Z")
_UNCHECKABLE = ("-r", "-c", "-e", "--requirement", "--constraint", "--editable", "-i", "--index-url",
                "--extra-index-url", "-f", "--find-links")


def is_requirements_file(path: str) -> bool:
    return bool(_REQUIREMENTS_FILE.search(path))


@total(lambda _error, _path, data: frozenset({f"<unparsable sha256:{hashlib.sha256(data).hexdigest()}>"}))
def declared_requirements(path: str, data: bytes) -> frozenset[str] | None:
    """Normalized names a Python dependency manifest declares, or None when ``path`` is not one. A line this
    analyzer cannot check (an include, an editable or URL requirement, an index option) is ``<unchecked:...>``,
    so adding one fails closed. A ``pyproject.toml`` that fails otherwise than by a syntax error is named by its
    digest: a caller compares two results, and one fixed name on both sides would hide what a change adds."""

    name = path.rsplit("/", 1)[-1]
    text = data.decode("utf-8", "replace")
    if is_requirements_file(path):
        out = set()
        for line in text.splitlines():
            line = line.split(" #")[0].strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith(_UNCHECKABLE) or "://" in line or line.startswith("git+") or " @ " in line:
                out.add(f"<unchecked:{line}>")
            else:
                out.add(requirement_name(line))
        return frozenset(out)
    if name == "pyproject.toml":
        import tomllib

        try:
            raw = tomllib.loads(text)
        except tomllib.TOMLDecodeError:
            return frozenset({"<unparsable>"})
        project = raw.get("project", {})
        found = list(project.get("dependencies", []))
        for extra in project.get("optional-dependencies", {}).values():
            found.extend(extra)
        for group in raw.get("dependency-groups", {}).values():
            found.extend(r for r in group if isinstance(r, str))
        found.extend(raw.get("build-system", {}).get("requires", []))
        names = {requirement_name(r) for r in found if isinstance(r, str)}
        poetry = raw.get("tool", {}).get("poetry", {})
        tables = [poetry.get("dependencies", {}), poetry.get("dev-dependencies", {})]
        tables += [g.get("dependencies", {}) for g in poetry.get("group", {}).values() if isinstance(g, dict)]
        for table in tables:
            names |= {requirement_name(k) for k in table if k.lower() != "python"}
        return frozenset(names)
    return None


# -- unit annotations and dimensional consistency (catalogue §14.5) ---------------------------------------
#
# Two annotation forms: ``typing.Annotated[<type>, Unit("<expr>")]`` on an assignment target or a parameter,
# and the comment form ``ssds:unit <name> = <expr>``. The analysis is complete for annotated names only: it
# checks every addition, subtraction, comparison and assignment among them, where both sides' dimensions are
# known (a literal or an unannotated name is unknown and compatible). Its markers are unanalyzable unit
# expressions; unannotated quantities are left to the HEURISTIC template.

_UNIT_COMMENT = _re.compile(r"#\s*ssds:unit\s+([A-Za-z_][\w.]*)\s*=\s*(\S+)")
_ANY_UNIT_MARKER = _re.compile(r"ssds:unit\b")
_QUANTITY_SUFFIX = _re.compile(r"_(?:m|mm|cm|km|s|ms|us|ns|kg|g|K|mol|Pa|kPa|J|N|W|Hz|V|A|eV|m2|m3|mps|m_s)$")


def _unit_of(annotation: ast.expr | None) -> str | None:
    """The expression of ``Annotated[<type>, Unit("<expr>")]``, or None."""

    if not isinstance(annotation, ast.Subscript):
        return None
    base = annotation.value
    if not ((isinstance(base, ast.Name) and base.id == "Annotated") or (isinstance(base, ast.Attribute) and base.attr == "Annotated")):
        return None
    elements = annotation.slice.elts if isinstance(annotation.slice, ast.Tuple) else [annotation.slice]
    for element in elements[1:]:
        if isinstance(element, ast.Call) and _names_in(element.func) & {"Unit"} and element.args and \
                isinstance(element.args[0], ast.Constant) and isinstance(element.args[0].value, str):
            return element.args[0].value
    return None


@dataclass(frozen=True)
class UnitFacts:
    declared: tuple[tuple[str, str], ...]  # (name, expression) of every annotation found
    unanalyzable: tuple[str, ...]  # expressions outside the analyzer's UCUM subset
    problems: tuple[str, ...]  # dimensional inconsistencies among annotated names, without line numbers
    unannotated: tuple[str, ...]  # quantity-named targets carrying no unit (for the HEURISTIC template)


@total(lambda *_: None)
def unit_facts(data: bytes) -> UnitFacts | None:
    tree = _parse(data)
    if tree is None:
        return None
    declared: list[tuple[str, str]] = []
    comments = {m.group(1): m.group(2) for m in _UNIT_COMMENT.finditer(data.decode("utf-8", "replace"))}
    declared.extend(sorted(comments.items()))
    unanalyzable: set[str] = set()
    problems: set[str] = set()
    unannotated: set[str] = set()

    def resolve(expression: str) -> "_units.Dimension | None":
        dim = _units.dimension(expression)
        if dim is None:
            unanalyzable.add(expression)
        return dim

    def nested(node: ast.stmt) -> list[list[ast.stmt]]:
        """The statement lists inside a compound statement other than a function or class."""

        out = []
        for field in ("body", "orelse", "finalbody"):
            value = getattr(node, field, None)
            if isinstance(value, list) and value and isinstance(value[0], ast.stmt):
                out.append(value)
        for handler in getattr(node, "handlers", []) or []:
            out.append(handler.body)
        for case in getattr(node, "cases", []) or []:
            out.append(case.body)
        return out

    def collect(body: list[ast.stmt], scope: dict[str, "_units.Dimension"]) -> None:
        for node in body:
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                for inner in nested(node):
                    collect(inner, scope)
            if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
                expression = _unit_of(node.annotation)
                if expression is not None:
                    declared.append((node.target.id, expression))
                    dim = resolve(expression)
                    if dim is not None:
                        scope[node.target.id] = dim

    module_scope: dict[str, _units.Dimension] = {}
    for name, expression in comments.items():
        dim = resolve(expression)
        if dim is not None:
            module_scope[name] = dim
    collect(tree.body, module_scope)

    def dim_of(node: ast.expr, scope: dict[str, "_units.Dimension"]) -> "_units.Dimension | None":
        if isinstance(node, ast.Name):
            return scope.get(node.id)
        if isinstance(node, ast.UnaryOp):
            return dim_of(node.operand, scope)
        if isinstance(node, ast.BinOp):
            left, right = dim_of(node.left, scope), dim_of(node.right, scope)
            if isinstance(node.op, (ast.Add, ast.Sub)):
                if left is not None and right is not None and left != right:
                    problems.add(f"{ast.unparse(node)}: adds {_units.show(left)} and {_units.show(right)}")
                return left if left is not None else right
            # A numeric literal factor is dimensionless (step 4 review B12); alone in a sum it stays unknown.
            numeric = (int, float)
            if isinstance(node.left, ast.Constant) and isinstance(node.left.value, numeric) and not isinstance(node.left.value, bool):
                left = _units.ONE
            if isinstance(node.right, ast.Constant) and isinstance(node.right.value, numeric) and not isinstance(node.right.value, bool):
                right = _units.ONE
            if isinstance(node.op, (ast.Mult, ast.Div)) and left is not None and right is not None:
                return tuple(a + (b if isinstance(node.op, ast.Mult) else -b) for a, b in zip(left, right))  # type: ignore[return-value]
            if isinstance(node.op, ast.Pow) and left is not None and isinstance(node.right, ast.Constant) and \
                    isinstance(node.right.value, int):
                return tuple(a * node.right.value for a in left)  # type: ignore[return-value]
            return None
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in ("abs", "min", "max"):
            dims = {dim_of(a, scope) for a in node.args}
            known = {d for d in dims if d is not None}
            if len(known) > 1:
                problems.add(f"{ast.unparse(node)}: mixes {', '.join(sorted(_units.show(d) for d in known))}")
            return known.pop() if len(known) == 1 and None not in dims else None
        return None

    def check(body: list[ast.stmt], scope: dict[str, "_units.Dimension"]) -> None:
        for node in body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                inner = dict(scope)
                for arg in node.args.posonlyargs + node.args.args + node.args.kwonlyargs:
                    expression = _unit_of(arg.annotation)
                    if expression is not None:
                        declared.append((f"{node.name}.{arg.arg}", expression))
                        dim = resolve(expression)
                        if dim is not None:
                            inner[arg.arg] = dim
                    elif arg.arg in inner:
                        inner.pop(arg.arg)
                collect(node.body, inner)
                check(node.body, inner)
                continue
            if isinstance(node, ast.ClassDef):
                check(node.body, scope)
                continue
            inner_bodies = nested(node)
            for inner in inner_bodies:
                check(inner, scope)
            walked = [node] if not inner_bodies else [getattr(node, f) for f in ("test", "iter", "target", "subject")
                                                       if isinstance(getattr(node, f, None), ast.AST)]
            walked += [item.context_expr for item in getattr(node, "items", []) or []]
            for inner_node in (n for root in walked for n in ast.walk(root)):
                if isinstance(inner_node, ast.expr) and isinstance(inner_node, (ast.BinOp, ast.Call)):
                    dim_of(inner_node, scope)
                if isinstance(inner_node, ast.Compare):
                    dims = [dim_of(inner_node.left, scope)] + [dim_of(c, scope) for c in inner_node.comparators]
                    known = {d for d in dims if d is not None}
                    if len(known) > 1:
                        problems.add(f"{ast.unparse(inner_node)}: compares {', '.join(sorted(_units.show(d) for d in known))}")
            targets: list[ast.expr] = []
            value = None
            if isinstance(node, ast.Assign):
                targets, value = node.targets, node.value
            elif isinstance(node, (ast.AnnAssign, ast.AugAssign)) and node.value is not None:
                targets, value = [node.target], node.value
            for target in targets:
                if isinstance(target, ast.Name):
                    if target.id in scope and value is not None:
                        got = dim_of(value, scope)
                        if got is not None and got != scope[target.id] and not (
                                isinstance(node, ast.AugAssign) and isinstance(node.op, (ast.Mult, ast.Div))):
                            problems.add(f"{target.id} = {ast.unparse(value)}: assigns {_units.show(got)} to "
                                         f"{_units.show(scope[target.id])}")
                    elif _QUANTITY_SUFFIX.search(target.id) and not (isinstance(node, ast.AnnAssign) and _unit_of(node.annotation)):
                        unannotated.add(target.id)

    check(tree.body, module_scope)
    return UnitFacts(tuple(sorted(set(declared))), tuple(sorted(unanalyzable)), tuple(sorted(problems)),
                     tuple(sorted(unannotated)))


def unit_comments(data: bytes) -> tuple[tuple[str, str], ...]:
    """``ssds:unit`` declarations behind any comment leader (§14.5): every occurrence counts, so a file in a
    language the analyzers do not cover that declares units fails closed (step 4 review B5)."""

    text = data.decode("utf-8", "replace")
    found = [(m.group(1), m.group(2)) for m in _UNIT_COMMENT.finditer(text)]
    if not found and _ANY_UNIT_MARKER.search(text):
        found = [("<marker>", "<unanalyzed>")]
    return tuple(sorted(found))
