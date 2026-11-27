"""Phase G step 3: the static classifier, advisory (plan §3.3; readings GR20-GR22; SD-112).

Expected values come from Manual §18.2 ("content-type sniffing by fixed magic bytes and text/binary detection (never
parsing beyond a bounded size, never executing, importing or deserializing)"; "Opaque active content — binaries,
archives, notebooks with outputs, executables, serialized objects, unknown formats — is proposed QUARANTINE"), §1.5
(the tree entry is mode and bytes), and readings GR20 (the bound, the text test, the parser), GR21 (what is opaque)
and GR22 (a kind only from an exact rename); never from the code under test.
"""

from __future__ import annotations

import json
import pathlib
import pickle
import tempfile
import unittest
from unittest import mock

from ssds import analyzers
from ssds.analyzers.classify import BOUND, CLASSIFIER_VERSION, content_class, propose
from ssds.content import Entry
from ssds.derivation import Workflow

from ._scenario import Scenario
from .test_phase_g_step2b import DOC, FILES, digest


def blob(data: bytes, mode: str = "100644") -> Entry:
    return Entry(mode, data)


def pe() -> bytes:
    head = bytearray(b"MZ" + b"\0" * 62)
    head[60:64] = (64).to_bytes(4, "little")
    return bytes(head) + b"PE\0\0" + b"\0" * 32


def tar() -> bytes:
    block = bytearray(512)
    block[257:263] = b"ustar\0"
    return bytes(block)


def notebook(outputs: list, nbformat: int = 4) -> bytes:
    cell = {"cell_type": "code", "source": [], "outputs": outputs}
    doc = {"cells": [cell], "nbformat": 4} if nbformat == 4 else {"worksheets": [{"cells": [cell]}], "nbformat": 3}
    return json.dumps(doc).encode()


class _Planted:
    """Its loading would create the marker file: a pickle the classifier must never load."""

    def __init__(self, marker: pathlib.Path) -> None:
        self.marker = marker

    def __reduce__(self):
        return (pathlib.Path.touch, (self.marker,))


class ContentClass(unittest.TestCase):
    """3a: one class by precedence (plan §3.3)."""

    def test_each_class(self) -> None:
        cases = {
            "LINK": ("x", blob(b"target", "120000")), "GITLINK": ("sub", blob(b"a" * 40, "160000")),
            "ARCHIVE zip": ("a.zip", blob(b"PK\x03\x04rest")), "ARCHIVE gzip": ("a.gz", blob(b"\x1f\x8brest")),
            "ARCHIVE bzip2": ("a.bz2", blob(b"BZh91AY&SYrest")), "ARCHIVE xz": ("a.xz", blob(b"\xfd7zXZ\x00rest")),
            "ARCHIVE zstd": ("a.zst", blob(b"\x28\xb5\x2f\xfdrest")), "ARCHIVE 7z": ("a.7z", blob(b"7z\xbc\xaf\x27\x1c")),
            "ARCHIVE tar": ("a.tar", blob(tar())),
            "ARCHIVE GNU tar": ("a.tar", blob(bytes(257) + b"ustar  \0" + bytes(246))),
            "NATIVE_EXECUTABLE ELF": ("a.out", blob(b"\x7fELF\x02\x01")),
            "NATIVE_EXECUTABLE Mach-O": ("a", blob(b"\xcf\xfa\xed\xfe\x07")),
            "NATIVE_EXECUTABLE PE": ("a.exe", blob(pe())),
            "SERIALIZED pickle": ("a.bin", blob(b"\x80\x04\x95rest")),
            "SERIALIZED by extension": ("a.pkl", blob(b"(dp0\n.")),  # text protocol 0
            "SERIALIZED by extension .pickle": ("a.pickle", blob(b"(dp0\n.")),
            "SERIALIZED by extension .joblib": ("a.joblib", blob(b"(dp0\n.")),
            "BINARY NUL": ("a.dat", blob(b"abc\0def")), "BINARY not UTF-8": ("a.txt", blob("café".encode("latin-1"))),
            "NOTEBOOK_WITH_OUTPUTS v4": ("n.ipynb", blob(notebook([{"output_type": "stream"}]))),
            "NOTEBOOK_WITH_OUTPUTS v3": ("n.ipynb", blob(notebook([{"output_type": "stream"}], 3))),
            "EXECUTABLE": ("run.sh", blob(b"#!/bin/sh\necho\n", "100755")),
            "TEXT": ("a.md", blob(b"# heading\n")),
        }
        for name, (path, entry) in cases.items():
            with self.subTest(name):
                self.assertEqual(content_class(path, entry), name.split()[0])

    def test_precedence_and_longer_signatures(self) -> None:
        self.assertEqual(content_class("a.out", blob(b"\x7fELF\x02", "100755")), "NATIVE_EXECUTABLE")
        self.assertEqual(content_class("a.txt", blob(b"MZ is a text that begins like a PE header, " + b"x" * 80 + b"\n")),
                         "TEXT", "MZ without PE at e_lfanew")
        self.assertEqual(content_class("a.txt", blob(b"BZh, and then more text\n")), "TEXT")
        self.assertEqual(content_class("n.ipynb", blob(notebook([]))), "TEXT", "a notebook without outputs")
        text = bytearray(b"x" * 300)
        text[257:262] = b"ustar"
        self.assertEqual(content_class("a.txt", blob(bytes(text))), "TEXT", "ustar in text is no tar header")

    def test_the_bound(self) -> None:
        """GR20: a large file is classed from its prefix; nothing past the bound is seen."""

        self.assertEqual(BOUND, 64 * 1024, "GR20's B = 64 KiB, transcribed (PG12-Q Q12 row 3-3)")
        self.assertEqual(content_class("big.txt", blob(b"a" * (BOUND * 2))), "TEXT")
        self.assertEqual(content_class("big.txt", blob(b"a" * BOUND + b"\0")), "TEXT", "a NUL past the bound")
        self.assertEqual(content_class("big.txt", blob(b"a" * (BOUND + 10) + b"\x7fELF")), "TEXT")
        cut = b"a" * (BOUND - 1) + "é".encode() + b"tail"
        self.assertEqual(content_class("cut.txt", blob(cut)), "TEXT", "a multibyte character the bound cuts")
        self.assertEqual(content_class("bad.txt", blob(b"a" * 10 + b"\xc3")), "BINARY", "a truncated small file")

    def test_a_notebook_that_does_not_fit_or_parse_is_unknown(self) -> None:
        for name, data in (("over the bound", notebook([]) + b" " * BOUND), ("malformed", b"{not json"),
                           ("nested past the recursion limit", b"[" * 60000),
                           ("an integer past the digit limit", b'{"n": ' + b"9" * 5000 + b"}")):
            with self.subTest(name):
                self.assertEqual(content_class("n.ipynb", blob(data)), "UNKNOWN")

    def test_a_planted_pickle_is_never_loaded(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            marker = pathlib.Path(tmp) / "loaded"
            data = pickle.dumps(_Planted(marker))
            self.assertEqual(content_class("payload.pkl", blob(data)), "SERIALIZED")
            self.assertEqual(propose("payload.pkl", blob(data)).disposition, "QUARANTINE")
            self.assertFalse(marker.exists(), "nothing was deserialized")


class TheProposal(unittest.TestCase):
    """3b: QUARANTINE for opaque content (GR21); a kind only from a rename (GR22)."""

    def test_opaque_is_proposed_quarantine(self) -> None:
        for path, entry in (("a.zip", blob(b"PK\x03\x04")), ("run.sh", blob(b"#!/bin/sh\n", "100755")),
                            ("a.dat", blob(b"\0")), ("n.ipynb", blob(b"{")), ("a.out", blob(b"\x7fELF")),
                            ("a.bin", blob(b"\x80\x04x")), ("a.pkl", blob(b"(dp0\n.")),
                            ("n.ipynb", blob(notebook([{"output_type": "stream"}])))):
            with self.subTest(path):
                self.assertEqual(propose(path, entry).disposition, "QUARANTINE")
        for path, entry in (("a.md", blob(b"x\n")), ("x", blob(b"t", "120000")), ("s", blob(b"a" * 40, "160000"))):
            with self.subTest(path):
                self.assertIsNone(propose(path, entry).disposition)

    def test_no_kind_without_evidence(self) -> None:
        p = propose("solver/model.py", blob(b"def f():\n    pass\n"))
        self.assertEqual((p.kind, p.domain), (None, None))
        self.assertIn("extension .py", p.evidence, "the extension is evidence, never a kind")
        self.assertEqual(p.version, CLASSIFIER_VERSION)
        self.assertEqual(p, propose("solver/model.py", blob(b"def f():\n    pass\n")), "deterministic")

    def test_a_rename_gives_its_owners_kind(self) -> None:
        p = propose("notes/arch.md", blob(b"a\n"), ("arch.md", "arch", "D3", "D3"))
        self.assertEqual((p.kind, p.domain), ("D3", "D3"))
        self.assertIn("exact rename from arch.md, owned by arch", p.evidence)


COMPOSITE = DOC + '''
    [[unit]]
    id = "pkg"
    kind = "D4"
    role = "composite"
    scope = [{ prefix = "pkg/" }]
    [[unit]]
    id = "pkg.a"
    subject = false
    part_of = "pkg"
    scope = [{ file = "pkg/a.py" }]
'''


class RenamesAndTheQuery(unittest.TestCase):
    """3c: exact renames between the two observed trees, the owner in the view before, shown as a CANDIDATE."""

    def proposals(self, sc: Scenario) -> dict:
        from ssds.derivation.queries import explain

        w = Workflow(sc.derive())
        (o,) = [o for o in w.obligations if o.kind == "INTAKE" and o.target == {"change": digest(sc, sc.position - 1)}]
        return {p["path"]: p for p in explain(w, o.id)["intake"]["proposals"]}

    def moved(self, files: dict, moves: dict, manifest: str = DOC) -> Scenario:
        sc = Scenario(manifest, files)
        for old, new in moves.items():
            sc.files[new] = sc.files.pop(old)
        sc.absorb({})
        return sc

    def test_an_exact_rename_of_an_owned_file(self) -> None:
        shown = self.proposals(self.moved(FILES, {"arch.md": "notes/arch.md"}))["notes/arch.md"]
        self.assertEqual((shown["kind"], shown["domain"], shown["label"]), ("D3", "D3", "CANDIDATE"))
        self.assertEqual(shown["actor"], "machinery:classifier")

    def test_no_kind_where_the_rename_is_not_one_to_one_or_exact(self) -> None:
        twice = self.moved({**FILES, "impl.md": "a1\n"}, {"arch.md": "notes/arch.md", "impl.md": "notes/impl.md"})
        self.assertEqual({p["kind"] for p in self.proposals(twice).values()}, {None}, "one blob at two paths")
        sc = Scenario(DOC, {**FILES, "arch.md": ""})  # arch owns the empty file
        del sc.files["arch.md"]
        sc.files["notes/arch.md"] = ""
        sc.absorb({})
        self.assertIsNone(self.proposals(sc)["notes/arch.md"]["kind"], "an empty file")
        sc = Scenario(DOC, FILES)
        del sc.files["arch.md"]
        sc.files["notes/arch.md"] = "a1, changed\n"
        sc.absorb({})
        self.assertIsNone(self.proposals(sc)["notes/arch.md"]["kind"], "similar, not exact")

    def test_one_to_one_in_each_direction(self) -> None:
        sc = Scenario(DOC, {**FILES, "impl.md": "a1\n"})  # arch.md and impl.md carry one blob
        del sc.files["arch.md"], sc.files["impl.md"]
        sc.files["notes/one.md"] = "a1\n"
        sc.absorb({})
        self.assertIsNone(self.proposals(sc)["notes/one.md"]["kind"], "two removed, one added")
        sc = Scenario(DOC, FILES)
        del sc.files["arch.md"]
        sc.files["notes/a.md"] = sc.files["notes/b.md"] = "a1\n"
        sc.absorb({})
        self.assertEqual({p["kind"] for p in self.proposals(sc).values()}, {None}, "one removed, two added")

    def test_an_uncovered_file_renamed_proposes_no_kind(self) -> None:
        """GR22: a path ``ssds.unclassified`` owned gives no kind (it would give ``UNCLASSIFIED``)."""

        sc = Scenario(DOC, {**FILES, "loose.txt": "l\n"})
        sc.files["notes/loose.txt"] = sc.files.pop("loose.txt")
        sc.absorb({})
        self.assertIsNone(self.proposals(sc)["notes/loose.txt"]["kind"])

    def test_only_uncovered_paths_and_the_change_at_its_own_position(self) -> None:
        sc = Scenario(DOC, FILES)
        sc.files["notes/arch.md"] = sc.files.pop("arch.md")
        sc.files["impl.md"] = "i2\n"  # owned by impl: no proposal
        sc.absorb({})
        sc.absorb({"notes/arch.md": "a2\n"})  # a later change rewrites the renamed file
        from ssds.derivation.queries import explain

        w = Workflow(sc.derive())
        (first,) = [o for o in w.obligations if o.kind == "INTAKE" and o.target == {"change": digest(sc, 1)}]
        shown = {p["path"]: p for p in explain(w, first.id)["intake"]["proposals"]}
        self.assertEqual(list(shown), ["notes/arch.md"], "the owned impl.md is not uncovered")
        self.assertEqual(shown["notes/arch.md"]["kind"], "D3", "the trees at p-1 and p, not at n")

    def test_a_link_and_a_file_are_never_paired(self) -> None:
        sc = Scenario(DOC, FILES)
        del sc.files["arch.md"]
        sc.files["notes/arch.md"] = Entry("120000", b"a1\n")
        sc.absorb({})
        self.assertIsNone(self.proposals(sc)["notes/arch.md"]["kind"], "a file to a link")
        sc = Scenario(DOC, {**FILES, "arch.md": Entry("120000", b"target\n")})  # arch owns a link
        del sc.files["arch.md"]
        sc.files["notes/arch.md"] = "target\n"
        sc.absorb({})
        self.assertIsNone(self.proposals(sc)["notes/arch.md"]["kind"], "a link to a file")

    def test_owners_by_innermost_ownership(self) -> None:
        two = self.moved(FILES, {"doc.md": "notes/doc.md"})
        self.assertIsNone(self.proposals(two)["notes/doc.md"]["kind"], "doc.a's span and doc's residual")
        files = {**FILES, "pkg/a.py": "a = 1\n", "pkg/b.py": "b = 2\n"}
        residual = self.moved(files, {"pkg/b.py": "lib/b.py"}, COMPOSITE)
        shown = self.proposals(residual)["lib/b.py"]
        self.assertEqual(shown["kind"], "D4")
        self.assertIn("exact rename from pkg/b.py, owned by pkg", shown["evidence"], "the residual maps to pkg")

    def test_the_brief_shows_them(self) -> None:
        from .test_briefs import renderer

        sc = self.moved(FILES, {"arch.md": "notes/arch.md"})
        w = Workflow(sc.derive())
        (o,) = [o for o in w.obligations if o.kind == "INTAKE" and "change" in o.target]
        self.assertIn('"label": "CANDIDATE"', renderer(w).brief(o).text)

    def test_derived_state_does_not_depend_on_it(self) -> None:
        """GR3: a stub classifier leaves derived state as it was; no stratum consumes the query."""

        sc = self.moved(FILES, {"arch.md": "notes/arch.md"})
        before = Workflow(sc.derive())
        expected = (sorted(o.id for o in before.obligations), {u: before.d.valid(u) for u in ("arch", "impl", "doc")})
        with mock.patch.object(analyzers.classify, "propose", side_effect=AssertionError("a stratum consumed it")):
            after = Workflow(sc.derive())
            self.assertEqual((sorted(o.id for o in after.obligations), {u: after.d.valid(u) for u in ("arch", "impl", "doc")}),
                             expected)
        root = pathlib.Path(analyzers.__file__).parent.parent / "derivation"
        import re

        # a reference to the classifier itself, not the word: gate-lift L8d's R147 wait text ("nothing can classify or
        # dispose it (F-e)") names the word in workflow.py, which consumes no classifier
        users = [p.name for p in root.glob("*.py")
                 if re.search(r"\bintake_proposals\b|\banalyzers\.classify\b|\bimport classify\b", p.read_text())]
        self.assertEqual(users, ["queries.py"])


class Importing(unittest.TestCase):
    def test_content_imports_first_in_a_fresh_process(self) -> None:
        """``ssds.content`` imports ``analyzers`` while it initializes; the classifier must not import it back."""

        import subprocess
        import sys

        src = pathlib.Path(analyzers.__file__).parent.parent.parent
        for first in ("ssds.content", "ssds.analyzers", "ssds.derivation"):
            with self.subTest(first):
                done = subprocess.run([sys.executable, "-B", "-c", f"import {first}"], capture_output=True, text=True,
                                      env={"PYTHONPATH": str(src), "PYTHONDONTWRITEBYTECODE": "1"})
                self.assertEqual(done.returncode, 0, done.stderr)


if __name__ == "__main__":
    unittest.main()
