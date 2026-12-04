"""Gate-lift step L2a: the PEM subject, the pinned reader, the accepted publication, the overlay and the foreign rule
(gate-lift plan §4.2 L2a, readings R13-R16; confirmations C1-C3, SD-147 to SD-149).

Expected values come from the texts, cited per test, never from running the code under test:
- Manual §16.11 (a) (A10, A11): the accepted publication "named by its latest standing acceptance in its current
  tenure … each by the actor policy designates"; "never inferred from the observed tree … an absorbed foreign change
  … or a candidate changes no accepted publication"; the overlay "composed against the publication only when it
  validates … unable to erase an entry by omission"; the reader state and its causes; foreign "when the
  publication's root ``repository`` is not one of the repository identities this ledger declares … compared exactly".
- S-10 item 1 (revision 6) and its cases in ``models/cases_gl_pem.py`` (``no_acceptance_no_publication``,
  ``only_the_designated_actor_publishes``, ``latest_counting_acceptance_of_the_mode``,
  ``native_subject_needs_the_designated_actor``, ``reader_causes_in_pipeline_order``,
  ``publication_cause_before_overlay_cause``, ``schema_before_partitions``, ``invalid_overlay_unreadable_where_
  observed``, ``undeclared_root_is_foreign``, ``project_id_never_compared``, ``root_repository_compared_exactly``,
  ``declared_list_read_whole_and_exactly``); A10 §7 #8 (foreign part) and #15.
- C1 (``[pem] acceptors``, ``mature``, ``triggers``; R8 tightened), C3 (a) (the reader joins ``SYSTEM_ANALYZERS``,
  the digest table, the host's held set), R13 (an UNGOVERNED PEM subject's ``LEGACY_ACCEPTANCE``), R14 (the default
  ``pem_root`` and the adoption check), R15 (ancestry), R16 (the overlay's base), and the real-ledger argument.

Fixture chains go through ``_scenario.Scenario``, which bypasses Admission; the Admission paths (R13, R14) go through
the real composition (``cli.Composition``, ``prepare_genesis``).
"""

from __future__ import annotations

import ast
import hashlib
import json
import unittest
from pathlib import Path
from unittest import mock

from ssds.analyzers import pem as reader
from ssds.core.api.v1 import canonical_json
from ssds.derivation import Policy, consequences
from ssds.derivation.pem import contained_at, foreign, pem_root_problems, ungoverned_pem_subject
from ssds.ledger.schema import MEMORY_SLOTS, slot_value_ok

from . import test_lint
from ._fixtures import chain_of, commit, human_key, lifecycle_body, record, sshsig
from ._scenario import HUMAN, HUMAN_B, OWNER, Scenario, adjudication, challenge, judgment

ROOT_PATH = "PROJECT-ENGINEERING-MEMORY.md"
PYTHON, READER = "ssds.analyzer.python/1", "ssds.analyzer.pem/1"


def digest(identities) -> str:
    """A genesis analyzer digest as ``prepare_genesis`` records it: sha256 of the list's canonical JSON."""

    return "sha256:" + hashlib.sha256(canonical_json(list(identities))).hexdigest()


TODAY = digest([PYTHON])  # every existing ledger's: ssdp-shadow-3's, a record it prepared at position 5
# (qualification/ssds80/PHASE-F-10D-SHADOW-3-WINDOWS/W7a-run.out line 32); ssdp-shadow-2's head ruleset at position 3
# carries the same (PHASE-F-10D-SHADOW-LEDGER-EVIDENCE-SSDS-8.0.md line 876)
SHADOW_3 = "sha256:dd3f77b9bb229bce543e97388fc8cb70ac5b8e3d8315142b0db490e753e73864"
PINNED = digest([PYTHON, READER])  # C3 (a): a genesis prepared after L2
REPO = "hjin98/scientific-software-development-system"
URL = "https://github.com/hjin98/scientific-software-development-system"

MANIFEST = '''
    [[unit]]
    id = "pem"
    kind = "D4"
    scope = [{ path = "PROJECT-ENGINEERING-MEMORY.md" }, { prefix = "pem/" }]
    [[unit]]
    id = "other"
    kind = "D4"
    scope = [{ prefix = "other/" }]
'''
UNGOVERNED = {"pem": {"mode": "UNGOVERNED"}}
LEGACY = {"pem": {"mode": "LEGACY", "protocol": "7.2.1"}}
ACCEPTORS = f'schema = 1\n[pem]\nacceptors = ["{HUMAN}"]\n'


def family(fid: str = "FF-001", kind: str = "FAILURE_FAMILY", state: str = "CURRENT", binding: str = "EVIDENCE_ONLY",
           extra: str = "", heading: str | None = None) -> str:
    return (f"### {heading or fid} — a lesson\n\n```yaml pem-family\nid: {fid}\nkind: {kind}\nstate: {state}\n"
            f"authority_binding: {binding}\napplicability:\n  - frozen profile\n  - 3\nrelations: []\n{extra}```\n\n")


def notice(nid: str = "NT-001", status: str = "NON_AUTHORITATIVE", extra: str = "") -> str:
    return (f"### {nid} — a notice\n\n```yaml pem-notice\nid: {nid}\nstate: CURRENT\nnormative_status: {status}\n"
            f"applicability: [solver]\n{extra}```\n\n")


def memory(*blocks: str, repository: str | None = REPO, schema="1", overlay: str = "NONE", details: str = "[]",
           drop: str = "", front: str = "") -> str:
    lines = [f"memory_schema_version: {schema}", "maintained_under_protocol: 7.2.1",
             "project_id: hjin98-scientific-software-development-system", "scope: repository",
             "coverage_state: PARTIAL", "coverage_basis: bounded", "reconciled_through: x",
             "accepted_base:\n  project_state: abc\n  basis: b", f"candidate_overlay: {overlay}",
             f"detail_files: {details}"]
    if repository is not None:
        lines.insert(3, f"repository: {repository}")
    body = "\n".join(line for line in lines if not drop or not line.startswith(drop + ":")) + front
    return f"---\n{body}\n---\n\n# Project Engineering Memory\n\n" + "".join(blocks or (family(),))


def partition(*blocks: str, repository: str = REPO, scope: str = "repository") -> str:
    return (f"---\nmemory_schema_version: 1\npem_partition: true\nproject_id: hjin98-scientific-software-development-"
            f"system\nrepository: {repository}\nscope: {scope}\naccepted_base:\n  project_state: abc\n  basis: b\n"
            f"candidate_overlay: NONE\n---\n\n" + "".join(blocks))


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def details(*pairs: tuple[str, str | None]) -> str:
    return "[" + ", ".join(f"{{path: {p}, sha256: '{d}'}}" if d else p for p, d in pairs) + "]"


def scenario(text: str | None = None, *, modes=UNGOVERNED, policy: str = ACCEPTORS, analyzers: str | None = PINNED,
             repositories=(REPO,), files: dict | None = None, manifest: str = MANIFEST) -> Scenario:
    content = {"other/a.md": "a\n", **({ROOT_PATH: text} if text is not None else {}), **(files or {})}
    return Scenario(manifest, content, modes=modes, policy=policy, analyzers=analyzers,
                    repositories=list(repositories) if repositories is not None else None)


def publish(sc: Scenario, actor: str = HUMAN, kind: str = "LEGACY_ACCEPTANCE", actor_class: str = "HUMAN",
            frame="ADMITTED") -> dict:
    outcome = "IMPORTED" if kind == "LEGACY_ACCEPTANCE" else "PASS"
    fields = {"legacy": ["PROTOCOL-RELEASE-STATE.yaml"]} if kind == "LEGACY_ACCEPTANCE" else None
    rec = judgment(kind, sc.triple("pem"), outcome, actor=actor, actor_class=actor_class, fields=fields, frame=frame)
    sc.admit(rec)
    return rec


def facts(sc: Scenario, ancestry=None, position=None):
    return sc.derive(position, ancestry=ancestry).s.pem.facts


def state_of(f) -> tuple:
    return (f.state, f.cause)


# ---------------------------------------------------------------------------------------------------------------
# the analyzer: bytes -> facts (S-10 item 1, "Parsing", "Root facts", "Entry facts")


class TheParse(unittest.TestCase):
    def test_the_real_memory_text_parses(self) -> None:
        """``git show main:PROJECT-ENGINEERING-MEMORY.md``, copied to ``data/``: schema 1, five families, read as
        the validator spells them (S-10 §O-3). The copy is frozen: ``main``'s blob
        ``e389eea6f0820760d7fe8e0b9ea1d7e4b923b621`` (``git rev-parse main:PROJECT-ENGINEERING-MEMORY.md`` and
        ``git hash-object`` on the copy agreed when it was taken), asserted below as a git blob id, so a later
        ``main`` changes nothing here and an edited copy fails."""

        data = (Path(__file__).parent / "data" / "pem-main-PROJECT-ENGINEERING-MEMORY.md").read_bytes()
        blob = hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()
        self.assertEqual(blob, "e389eea6f0820760d7fe8e0b9ea1d7e4b923b621", "the frozen copy of main's blob")
        doc = reader.read_root(data)
        self.assertIsNone(doc.cause, doc.detail)
        self.assertEqual(doc.facts["repository"], REPO)
        self.assertEqual(doc.facts["memory_schema_version"], 1)
        self.assertEqual(doc.facts["candidate_overlay"]["based_on_accepted_pem"],
                         f"{REPO}@af0455753e20ee54a969c844872e29e270007211:PROJECT-ENGINEERING-MEMORY.md")
        by_id = {e.id: e for e in doc.entries}
        self.assertEqual(sorted(by_id), ["DS-001", "FF-001", "PC-001", "SP-001", "SP-002"])
        self.assertEqual({e.binding for e in doc.entries}, {"EVIDENCE_ONLY"})
        self.assertEqual(by_id["PC-001"].owners, ("hjin98/scientific-software-development-protocol@7f7b5e24858e813e45ace"
                                                  "867a7f8ea5180f43bf0:source/shared/references/protocol-versioning-"
                                                  "and-compatibility.md",))
        self.assertEqual(by_id["FF-001"].tags[:2], ("protocol bootstrap", "public-source fallback"))
        self.assertEqual(by_id["FF-001"].binding_health, "REVIEW_REQUIRED")
        text = data.decode()
        start = text.index("```yaml pem-family\nid: FF-001") + len("```yaml pem-family\n")
        block = text[start:text.index("\n```", start) + 1]
        self.assertEqual(by_id["FF-001"].identity, "sha256:" + sha(block), "the record block's bytes")
        self.assertEqual(doc.detail_files, ())

    def test_entry_facts(self) -> None:
        text = memory(family("PC-001", "PRESERVATION_CAPABILITY", binding="AUTHORITY_BOUND",
                             extra=f"authority_owner: {REPO}@abc:src/x.py\nbinding_health: HEALTHY\nrelations:\n"
                                   "  - {type: SUPERSEDES, target: PC-000}\n  - {type: LED_TO, target: FF-001}\n"
                                   ).replace("relations: []\n", ""),
                      notice("NT-001", "NORMATIVE", f"owner: {REPO}@abc:a.md\n"), notice("NT-002"))
        doc = reader.read_root(text.encode())
        self.assertIsNone(doc.cause, doc.detail)
        pc, n1, n2 = doc.entries
        self.assertEqual((pc.kind, pc.binding, pc.owners, pc.tags, pc.lineage, pc.binding_health),
                         ("PRESERVATION_CAPABILITY", "AUTHORITY_BOUND", (f"{REPO}@abc:src/x.py",), ("frozen profile",),
                          (("SUPERSEDES", "PC-000"),), "HEALTHY"))
        self.assertEqual((n1.kind, n1.binding, n1.owners), ("NOTICE", "NORMATIVE", (f"{REPO}@abc:a.md",)))
        self.assertEqual((n2.owners, n2.binding_health), ((), None), "a NON_AUTHORITATIVE notice's owner is no route")

    UNPARSEABLE = {
        "no front matter": "# just text\n",
        "front matter not YAML": "---\nmemory_schema_version: [1\n---\n",
        "front matter not a mapping": "---\n- 1\n---\n",
        "a duplicate key in the front matter": memory(front="\nscope: again"),
        "a duplicate key in a block": memory(family(extra="state: RETIRED\n")),
        "a tag that would construct an object": memory(family(extra="x: !!python/object:os.system {}\n")),
        "a heading/id mismatch": memory(family("FF-001", heading="FF-002")),
        "a duplicate id": memory(family(), family()),
        "a block without its heading": memory(family()) + "```yaml pem-family\nid: FF-009\n```\n",
        "a four-digit id (R5, exactly three)": memory(family("FF-1000")),
        "a missing root fact": memory(drop="coverage_state"),
        "a missing schema version": memory(drop="memory_schema_version"),
        "a root fact outside its enumeration": memory(front="").replace("coverage_state: PARTIAL",
                                                                        "coverage_state: COMPLETE"),
        "a family kind outside its enumeration": memory(family(kind="LESSON")),
        "a state outside its enumeration": memory(family(state="ACTIVE")),
        "an authority binding outside its enumeration": memory(family(binding="BOUND")),
        "a binding health outside its enumeration": memory(family(extra="binding_health: FINE\n")),
        "applicability not a list": memory(family().replace("applicability:\n  - frozen profile\n  - 3\n",
                                                             "applicability: frozen profile\n")),
        "an entry without applicability": memory(family().replace("applicability:\n  - frozen profile\n  - 3\n", "")),
        "a normative notice without an owner": memory(notice("NT-001", "NORMATIVE")),
        "a detail file escaping the root": memory(details="[../x.md]"),
        "a detail file digest not hex": memory(details="[{path: pem/a.md, sha256: XYZ}]"),
        "a repository not a string": memory(repository="[1, 2]"),
        "not UTF-8": None,
    }

    def test_each_unparseable_form(self) -> None:
        for name, text in self.UNPARSEABLE.items():
            with self.subTest(name):
                data = b"---\nx: \xff\n---\n" if text is None else text.encode()
                doc = reader.read_root(data)
                self.assertEqual(doc.cause, "UNPARSEABLE", doc.detail)
                self.assertEqual((doc.facts, doc.entries), ({}, ()), "no fact from what it cannot read")

    def test_unsupported_schema(self) -> None:
        for value in ("2", "0", "true", "'1'", "1.0"):
            with self.subTest(value):
                self.assertEqual(reader.read_root(memory(schema=value).encode()).cause, "UNSUPPORTED_SCHEMA")

    def test_unparseable_before_unsupported_schema(self) -> None:
        """``reader_causes_in_pipeline_order``: ``{"parses": False, "schema": 2}`` is UNPARSEABLE."""

        self.assertEqual(reader.read_root(memory(family(state="ACTIVE"), schema="2").encode()).cause, "UNPARSEABLE")

    def test_a_root_naming_no_repository_parses(self) -> None:
        """S-10 revision 6's check: "A root naming no ``repository`` is foreign, not an error"."""

        doc = reader.read_root(memory(repository=None).encode())
        self.assertIsNone(doc.cause, doc.detail)
        self.assertIsNone(doc.facts["repository"])

    def test_the_partition_reader(self) -> None:
        self.assertIsNone(reader.read_partition(partition(family()).encode()).cause)
        self.assertEqual(reader.read_partition(memory().encode()).cause, "UNPARSEABLE", "no pem_partition")
        self.assertEqual(reader.read_partition(partition(family()).replace("memory_schema_version: 1",
                                                                           "memory_schema_version: 2").encode()).cause,
                         "UNSUPPORTED_SCHEMA")

    def test_the_route_grammar(self) -> None:
        self.assertEqual(reader.parse_route(f"{REPO}@abc:a/b.md#Sec"), (REPO, "abc", "a/b.md", "Sec"))
        # S-10 item 3's grammar puts no ':' restriction on SOURCE (SD-239; the validator's character class is not
        # schema authority): a declared https:// spelling is a source. A source holding '@' (the scp form) is
        # ambiguous in this grammar, before and after SD-239; it is the PEM schema owner's, not asserted here
        self.assertEqual(reader.parse_route(f"{URL}@abc:a.md"), (URL, "abc", "a.md", None))
        for bad in ("free text", f"{REPO}@abc:../x.md", f"{REPO}@abc:/x.md", f"{REPO}@abc", 3, None):
            with self.subTest(bad=bad):
                self.assertIsNone(reader.parse_route(bad))


# ---------------------------------------------------------------------------------------------------------------
# the accepted publication (§16.11 (a); A10 §7 #15)


class ThePublication(unittest.TestCase):
    def test_no_acceptance_no_publication(self) -> None:
        """``no_acceptance_no_publication``, ``reader_without_publication_unreadable``: the observed tree is no
        publication (#15)."""

        f = facts(scenario(memory()))
        self.assertEqual(state_of(f), ("UNREADABLE", "NO_ACCEPTED_PUBLICATION"))
        self.assertEqual((f.publication, f.base), (None, None))

    def test_only_the_designated_actor_publishes(self) -> None:
        """C1: ``[pem] acceptors``; another actor's acceptance names nothing; with no acceptors none counts."""

        sc = scenario(memory())
        publish(sc, actor=HUMAN_B)
        self.assertEqual(state_of(facts(sc)), ("UNREADABLE", "NO_ACCEPTED_PUBLICATION"))
        sc = scenario(memory(), policy="schema = 1\n")
        publish(sc)
        self.assertEqual(state_of(facts(sc)), ("UNREADABLE", "NO_ACCEPTED_PUBLICATION"), "no acceptors: none counts")
        sc = scenario(memory(), policy='schema = 1\n[pem]\nacceptors = ["class:HUMAN"]\n')
        publish(sc, actor=HUMAN_B)
        self.assertEqual(state_of(facts(sc)), ("READABLE", None), "§3.5's class form")

    def test_a_publication_is_read(self) -> None:
        sc = scenario(memory())
        rec = publish(sc)
        f = facts(sc)
        self.assertEqual(state_of(f), ("READABLE", None))
        self.assertEqual((f.subject, f.root, f.explicit, f.acceptance, f.publication, f.overlay),
                         ("pem", "pem", False, rec["id"], sc.rev("pem"), None))
        self.assertEqual(sorted(f.base.entries), ["FF-001"])

    def test_latest_counting_acceptance_of_the_mode(self) -> None:
        """``latest_counting_acceptance_of_the_mode``: the latest standing one; a NATIVE subject counts only
        ``ACCEPTANCE``, a LEGACY or UNGOVERNED one only ``LEGACY_ACCEPTANCE``."""

        for modes in (UNGOVERNED, LEGACY):
            with self.subTest(modes=modes):
                sc = scenario(memory(), modes=modes)
                publish(sc)
                first = sc.rev("pem")
                sc.absorb({ROOT_PATH: memory(family(), family("SP-001", "SUCCESS_PATTERN"))})
                publish(sc)
                publish(sc, kind="ACCEPTANCE")
                f = facts(sc)
                self.assertEqual((f.publication, state_of(f)), (sc.rev("pem"), ("READABLE", None)))
                self.assertNotEqual(first, f.publication)
        native = scenario(memory(), modes={"pem": {"mode": "NATIVE", "ruleset": "ssds-rules/1"}})
        publish(native)
        self.assertEqual(facts(native).cause, "NO_ACCEPTED_PUBLICATION", "the wrong kind names nothing")
        rec = publish(native, kind="ACCEPTANCE")
        self.assertEqual(facts(native).acceptance, rec["id"])

    def test_a_failing_acceptance_names_nothing(self) -> None:
        sc = scenario(memory(), modes={"pem": {"mode": "NATIVE", "ruleset": "ssds-rules/1"}})
        sc.admit(judgment("ACCEPTANCE", sc.triple("pem"), "FAIL"))
        self.assertEqual(facts(sc).cause, "NO_ACCEPTED_PUBLICATION")

    def test_the_accepted_revisions_content_is_read(self) -> None:
        """The publication's content is the accepted revision's, wherever an admitted position held it (a fixture
        acceptance naming an earlier triple; Admission admits only the current one)."""

        sc = scenario(memory())
        triple = sc.triple("pem")
        sc.absorb({ROOT_PATH: memory(family(state="ACTIVE"))})
        sc.admit(judgment("LEGACY_ACCEPTANCE", triple, "IMPORTED", fields={"legacy": ["x"]}))
        f = facts(sc)
        self.assertEqual((f.publication, sorted(f.base.entries)), (triple["rev"], ["FF-001"]))
        self.assertEqual(f.cause, "UNPARSEABLE", "the observed overlay, read where observed")

    def test_native_subject_needs_the_designated_actor(self) -> None:
        sc = scenario(memory(), modes={"pem": {"mode": "NATIVE", "ruleset": "ssds-rules/1"}})
        publish(sc, kind="ACCEPTANCE", actor="agent:a/1", actor_class="AGENT")
        self.assertEqual(facts(sc).cause, "NO_ACCEPTED_PUBLICATION")

    def test_a_candidate_changes_no_publication(self) -> None:
        """#15: an acceptance acting only in its candidate's frame names nothing."""

        sc = scenario(memory())
        publish(sc, frame={"transformation": "sha256:" + "7" * 64})
        self.assertEqual(facts(sc).cause, "NO_ACCEPTED_PUBLICATION")

    def test_an_absorbed_change_changes_no_publication(self) -> None:
        """#15: the absorbed bytes are an overlay over the accepted revision, never the publication; with a
        free-string base (R16) it does not compose."""

        sc = scenario(memory())
        publish(sc)
        accepted = sc.rev("pem")
        sc.absorb({ROOT_PATH: memory(family(), notice())})
        f = facts(sc)
        self.assertEqual((f.publication, f.overlay), (accepted, sc.rev("pem")))
        self.assertEqual(state_of(f), ("UNREADABLE", "CONFLICTING_COMPOSITION"))

    def test_standing_and_tenure(self) -> None:
        """Standing: an upheld challenge disposes of it, a supersession by its author ends it (§19.3); a mode
        transition ends the tenure (§19.1)."""

        sc = scenario(memory())
        first = publish(sc)
        sc.absorb({ROOT_PATH: memory(family(), notice())})
        second = publish(sc)
        c = challenge({"record": second["id"]})
        sc.admit(c, adjudication(c["id"], "UPHELD"))
        f = facts(sc)
        self.assertEqual(f.acceptance, first["id"], "the revoked one names nothing; the earlier one stands")
        later = judgment("LEGACY_ACCEPTANCE", sc.triple("pem"), "IMPORTED", fields={"legacy": ["x"]},
                         supersedes=[first["id"]], actor=HUMAN_B)
        sc.admit(later)
        self.assertEqual(facts(sc).cause, "NO_ACCEPTED_PUBLICATION", "superseded; its successor is no acceptor's")
        sc = scenario(memory())
        publish(sc)
        sc.lifecycle(record("MODE_TRANSITION", target=None, actor=OWNER,
                            fields={"subject": "pem", "mode": {"mode": "LEGACY", "protocol": "7.2.1"}}))
        self.assertEqual(facts(sc).cause, "NO_ACCEPTED_PUBLICATION", "an ended tenure's acceptance")


# ---------------------------------------------------------------------------------------------------------------
# the reader state: causes in pipeline order (S-10 item 1)


def published(text: str | None, files: dict | None = None, **kw) -> Scenario:
    sc = scenario(text, files=files, **kw)
    publish(sc)
    return sc


class TheCauses(unittest.TestCase):
    def test_each_cause_at_the_publication(self) -> None:
        part = partition(family("SP-001", "SUCCESS_PATTERN"))
        cases = {
            "UNPARSEABLE": published(memory(family(state="ACTIVE"))),
            "UNSUPPORTED_SCHEMA": published(memory(schema="2")),
            "PARTIAL_COMPOSITION (missing)": published(memory(details=details(("pem/a.md", "0" * 64)))),
            "PARTIAL_COMPOSITION (digest not matched)": published(memory(details=details(("pem/a.md", "0" * 64))),
                                                                  {"pem/a.md": part}),
            "PARTIAL_COMPOSITION (no digest, §O-2)": published(memory(details=details(("pem/a.md", None))),
                                                               {"pem/a.md": part}),
            "PARTIAL_COMPOSITION (outside the subject, R14)": published(
                memory(details=details(("other/a.md", sha(part))).replace("other/a.md", "other/p.md")),
                {"other/p.md": part}),
            "PARTIAL_COMPOSITION (a mixed basis)": published(
                memory(details=details(("pem/a.md", sha(partition(scope="elsewhere"))))),
                {"pem/a.md": partition(scope="elsewhere")}),
            "UNPARSEABLE (a duplicate id across files)": published(
                memory(details=details(("pem/a.md", sha(partition(family()))))), {"pem/a.md": partition(family())}),
        }
        for name, sc in cases.items():
            with self.subTest(name):
                self.assertEqual(state_of(facts(sc)), ("UNREADABLE", name.split(" ")[0]))

    def test_a_partitioned_memory_is_read(self) -> None:
        part = partition(family("SP-001", "SUCCESS_PATTERN"))
        sc = published(memory(details=details(("pem/a.md", sha(part)))), {"pem/a.md": part})
        f = facts(sc)
        self.assertEqual(state_of(f), ("READABLE", None))
        self.assertEqual((sorted(f.base.entries), f.partitions), (["FF-001", "SP-001"], ("pem",)))

    def test_absent(self) -> None:
        """An explicit ``[pem_root]`` whose root file is not there (or not its root unit's) is ABSENT."""

        policy = ACCEPTORS + '[pem_root]\nsubject = "pem"\nroot = "pem"\npartitions = []\n'
        sc = published(None, {"pem/a.md": "x\n"}, policy=policy)
        self.assertEqual(state_of(facts(sc)), ("UNREADABLE", "ABSENT"))
        sc = published(memory(), policy=policy.replace('root = "pem"', 'root = "other"'))
        self.assertEqual(state_of(facts(sc)), ("UNREADABLE", "ABSENT"), "the file is not the declared root's")

    def test_schema_before_partitions(self) -> None:
        self.assertEqual(facts(published(memory(schema="2", details=details(("pem/a.md", "0" * 64))))).cause,
                         "UNSUPPORTED_SCHEMA")

    def test_pipeline_order_across_partitions(self) -> None:
        """The first failure in pipeline order, whichever file shows it: a missing partition (stage 5) beside an
        unparseable one (stage 3) is UNPARSEABLE."""

        bad = partition(family(state="ACTIVE"))
        text = memory(details=details(("pem/a.md", "0" * 64), ("pem/b.md", sha(bad))))
        self.assertEqual(facts(published(text, {"pem/b.md": bad})).cause, "UNPARSEABLE")

    def test_publication_cause_before_overlay_cause(self) -> None:
        sc = published(memory(family(state="ACTIVE")))
        sc.absorb({ROOT_PATH: memory(notice())})
        self.assertEqual(facts(sc).cause, "UNPARSEABLE")


# ---------------------------------------------------------------------------------------------------------------
# the overlay (R16) and ancestry (R15)


class Graph:
    """A commit graph over the scenario's heads in order: ``a`` is an ancestor of ``b`` when it came no later."""

    def __init__(self, sc: Scenario, unknown: frozenset[str] = frozenset()) -> None:
        self.sc, self.unknown, self.asked = sc, unknown, []

    def __call__(self, a: str, b: str):
        self.asked.append((a, b))
        if a in self.unknown or b in self.unknown:
            return None
        heads = list(self.sc.trees)
        return a in heads and b in heads and heads.index(a) <= heads.index(b)


def based(sc: Scenario, source: str = REPO, path: str = ROOT_PATH, locator: str = "", revision: str | None = None) -> str:
    route = f"{source}@{revision or sc.head}:{path}{locator}"
    return "{identity: ssds-pem-candidate, based_on_accepted_pem: \"" + route + "\"}"


class TheOverlay(unittest.TestCase):
    def overlaid(self, overlay_text=None, *, retire: bool = True, **based_kw):
        sc = published(memory(family(), family("SP-001", "SUCCESS_PATTERN")))
        accepted = sc.rev("pem")
        blocks = [family(), family("SP-001", "SUCCESS_PATTERN", state="RETIRED" if retire else "CURRENT")] \
            if retire else [family()]
        text = overlay_text or memory(*blocks, notice(), overlay=based(sc, **based_kw))
        sc.absorb({ROOT_PATH: text})
        return sc, accepted

    def test_an_overlay_composes(self) -> None:
        sc, accepted = self.overlaid()
        f = facts(sc, Graph(sc))
        self.assertEqual(state_of(f), ("READABLE", None), f.detail)
        self.assertEqual((f.publication, f.overlay), (accepted, sc.rev("pem")))
        self.assertEqual(sorted(f.candidate.entries), ["FF-001", "NT-001", "SP-001"])
        self.assertEqual(sorted(f.base.entries), ["FF-001", "SP-001"])

    def test_what_does_not_compose(self) -> None:
        free = memory(family(), overlay="ssds-pem-lineage-reconciliation")  # S-10 §O-1's free string
        cases = {
            "a free-string base (R16)": dict(overlay_text=free),
            "a base naming another source": dict(source="hjin98/other"),
            "a base whose path holds nothing at its revision": dict(path="pem/x.md"),
            "a base with a locator": dict(locator="#Families"),
            "an entry retired by omission": dict(retire=False),
            "a base revision no admitted head contains": dict(revision="f" * 40),
        }
        for name, kw in cases.items():
            with self.subTest(name):
                sc, _ = self.overlaid(**kw)
                f = facts(sc, Graph(sc))
                self.assertEqual(state_of(f), ("UNREADABLE", "CONFLICTING_COMPOSITION"), f.detail)
                self.assertIsNotNone(f.overlay)

    def test_another_declared_spelling_names_this_project(self) -> None:
        """A11 §4.9: the list holds every spelling; a case variant the list lacks names nothing."""

        sc = published(memory(family(), family("SP-001", "SUCCESS_PATTERN")), repositories=(REPO, "hjin98/ssds"))
        sc.absorb({ROOT_PATH: memory(family(), family("SP-001", "SUCCESS_PATTERN"), overlay=based(sc, "hjin98/ssds"))})
        self.assertEqual(state_of(facts(sc, Graph(sc))), ("READABLE", None))
        sc = published(memory(family(), family("SP-001", "SUCCESS_PATTERN")))
        sc.absorb({ROOT_PATH: memory(family(), family("SP-001", "SUCCESS_PATTERN"), overlay=based(sc, REPO.upper()))})
        self.assertEqual(facts(sc, Graph(sc)).cause, "CONFLICTING_COMPOSITION")

    def test_a_foreign_overlay_root_names_nothing(self) -> None:
        """The base names this project only from a root that is not foreign (S-10 item 3)."""

        sc = published(memory(family(), family("SP-001", "SUCCESS_PATTERN")))
        sc.absorb({ROOT_PATH: memory(family(), family("SP-001", "SUCCESS_PATTERN"), repository="hjin98/other",
                                     overlay=based(sc))})
        self.assertEqual(facts(sc, Graph(sc)).cause, "CONFLICTING_COMPOSITION")

    def test_bytes_must_equal_the_publications_root(self) -> None:
        sc = published(memory(family(), family("SP-001", "SUCCESS_PATTERN")))
        earlier = sc.head
        sc.absorb({ROOT_PATH: memory(family(), family("SP-001", "SUCCESS_PATTERN"), notice())})  # unaccepted
        sc.absorb({ROOT_PATH: memory(family(), family("SP-001", "SUCCESS_PATTERN"), notice("NT-002"),
                                     overlay=based(sc))})
        self.assertEqual(facts(sc, Graph(sc)).cause, "CONFLICTING_COMPOSITION", "based on an unaccepted revision")
        self.assertNotEqual(earlier, sc.head)

    def test_unknown_ancestry_is_unresolved(self) -> None:
        """R15: no graph, or an unknown answer, leaves the base unresolved: never resolved."""

        sc, _ = self.overlaid()
        self.assertEqual(facts(sc, None).cause, "CONFLICTING_COMPOSITION", "no graph reader")
        # a publication at a later head: locating its revision asks about genesis's head first
        sc = scenario(memory(family(), family("SP-001", "SUCCESS_PATTERN")))
        sc.absorb({ROOT_PATH: memory(family(), family("SP-001", "SUCCESS_PATTERN", state="REVIEW_REQUIRED"))})
        publish(sc)
        sc.absorb({ROOT_PATH: memory(family(), family("SP-001", "SUCCESS_PATTERN", state="REVIEW_REQUIRED"), notice(),
                                     overlay=based(sc))})
        self.assertEqual(state_of(facts(sc, Graph(sc))), ("READABLE", None), "the control: a known graph")
        graph = Graph(sc, unknown=frozenset({list(sc.trees)[0]}))
        self.assertEqual(facts(sc, graph).cause, "CONFLICTING_COMPOSITION", "unknown at genesis's head")

    def test_contained_at(self) -> None:
        sc, _ = self.overlaid()
        heads = list(sc.trees)
        h = sc.derive(ancestry=Graph(sc)).s.h
        self.assertEqual(contained_at(h, h.last, heads[0]), 0, "genesis's head: Σ_0")
        self.assertEqual(contained_at(h, h.last, heads[-1]), h.last)
        self.assertIsNone(contained_at(h, h.last, "f" * 40))
        unknown = sc.derive(ancestry=lambda a, b: None).s.h
        self.assertIsNone(contained_at(unknown, unknown.last, heads[-1]), "unknown before the containing head")
        later_true = sc.derive(ancestry=lambda a, b: None if b == heads[0] else True).s.h
        self.assertIsNone(contained_at(later_true, later_true.last, heads[1]),
                          "an unknown answer before a True one: the first position is unknown, so unresolved")
        none = sc.derive().s.h
        self.assertIsNone(contained_at(none, none.last, heads[0]), "no graph")

    def test_an_invalid_overlay_is_unreadable_where_observed(self) -> None:
        """``invalid_overlay_unreadable_where_observed``: its own cause first, CONFLICTING otherwise; the
        publication's position still reads READABLE."""

        sc = published(memory())
        before = sc.position - 1
        sc.absorb({ROOT_PATH: memory(family(state="ACTIVE"))})
        self.assertEqual(facts(sc, Graph(sc)).cause, "UNPARSEABLE")
        self.assertEqual(state_of(facts(sc, Graph(sc), before)), ("READABLE", None))

    def test_unchanged_pem_bytes_are_no_overlay(self) -> None:
        sc = published(memory())
        accepted = sc.rev("pem")
        sc.absorb({"other/a.md": "changed\n"})
        f = facts(sc)
        self.assertEqual((state_of(f), f.overlay, f.publication), (("READABLE", None), None, accepted))


# ---------------------------------------------------------------------------------------------------------------
# foreign (Manual §16.11 (a) as amended by A11; A10 §7 #8, foreign part)


class TheForeignRule(unittest.TestCase):
    def test_the_declared_list_read_whole_and_exactly(self) -> None:
        """``undeclared_root_is_foreign``, ``project_id_never_compared``, ``root_repository_compared_exactly``,
        ``declared_list_read_whole_and_exactly`` at the derivation owner."""

        cases = [
            ("declared", memory(), (REPO,), False),
            ("none declared (ssdp-shadow-3's genesis)", memory(), None, True),
            ("a second spelling", memory(repository=URL.replace("https://", "")), (REPO, URL.replace("https://", "")),
             False),
            ("a case variant", memory(repository=REPO.upper()), (REPO,), True),
            ("a hyphenated form", memory(repository="hjin98-scientific-software-development-system"), (REPO,), True),
            ("a substring of a declared locator", memory(repository=REPO), (URL,), True),
            ("naming no repository", memory(repository=None), (REPO,), True),
            ("project_id equal to a declared identity, repository not",
             memory(repository="other/repo").replace("project_id: hjin98-scientific-software-development-system",
                                                     f"project_id: {REPO}"), (REPO,), True),
        ]
        for name, text, declared, expected in cases:
            with self.subTest(name):
                f = facts(published(text, repositories=declared))
                self.assertEqual(state_of(f), ("READABLE", None), "a foreign root is READABLE")
                self.assertEqual(f.foreign, expected)

    def test_the_predicate(self) -> None:
        self.assertFalse(foreign({"repository": REPO, "project_id": "x"}, (REPO,)))
        self.assertTrue(foreign({"project_id": REPO}, (REPO,)))
        self.assertTrue(foreign({"repository": 3}, (REPO,)))


# ---------------------------------------------------------------------------------------------------------------
# the PEM subject (R2, R14)


class ThePemSubject(unittest.TestCase):
    def test_the_default_reading(self) -> None:
        """R14: no table: the unit owning the root file in the evaluated state, and its subject."""

        manifest = MANIFEST + '''
    [[unit]]
    id = "mem"
    kind = "D4"
    role = "composite"
    scope = [{ path = "PROJECT-ENGINEERING-MEMORY.md" }, { prefix = "mem/" }]
    [[unit]]
    id = "mem.root"
    subject = false
    part_of = "mem"
    scope = [{ path = "PROJECT-ENGINEERING-MEMORY.md" }]
'''
        manifest = manifest.replace('scope = [{ path = "PROJECT-ENGINEERING-MEMORY.md" }, { prefix = "pem/" }]',
                                    'scope = [{ prefix = "pem/" }]', 1)
        sc = scenario(memory(), manifest=manifest, modes={"mem": {"mode": "UNGOVERNED"}})
        sc.admit(judgment("LEGACY_ACCEPTANCE", sc.triple("mem"), "IMPORTED", fields={"legacy": ["x"]}))
        f = facts(sc)
        self.assertEqual((f.subject, f.root, f.explicit, state_of(f)), ("mem", "mem.root", False, ("READABLE", None)))

    def test_the_innermost_unit_owning_the_whole_file(self) -> None:
        """A composite whose parts split the file owns it whole; owners of two subjects name no unit."""

        composite = MANIFEST.replace('kind = "D4"\n    scope = [{ path = "PROJECT-ENGINEERING-MEMORY.md" }, '
                                     '{ prefix = "pem/" }]',
                                     'kind = "D4"\n    role = "composite"\n    scope = [{ path = '
                                     '"PROJECT-ENGINEERING-MEMORY.md" }, { prefix = "pem/" }]', 1) + '''
    [[unit]]
    id = "pem.body"
    subject = false
    part_of = "pem"
    scope = [{ file = "PROJECT-ENGINEERING-MEMORY.md", heading = ["Project Engineering Memory"] }]
'''
        sc = published(memory(), manifest=composite)
        f = facts(sc)
        self.assertEqual((f.subject, f.root, state_of(f)), ("pem", "pem", ("READABLE", None)))
        split = MANIFEST + '''
    [[unit]]
    id = "notes"
    kind = "D4"
    scope = [{ file = "PROJECT-ENGINEERING-MEMORY.md", heading = ["Project Engineering Memory"] }]
'''
        self.assertIsNone(facts(published(memory(), manifest=split)), "two subjects own its bytes")

    def test_neither_derives_no_fact(self) -> None:
        """R2: no table and no unit owning the root file (here ``ssds.unclassified`` owns it, a reserved unit)."""

        sc = scenario(None, files={"notes/PROJECT-ENGINEERING-MEMORY.md": memory()})
        self.assertIsNone(facts(sc))
        sc = Scenario(test_lint.MANIFEST, {**test_lint.FILES, ROOT_PATH: memory()}, policy=ACCEPTORS, analyzers=PINNED)
        self.assertIsNone(facts(sc), "owned by the reserved ssds.unclassified: no unit is named")

    def test_the_explicit_table(self) -> None:
        policy = ACCEPTORS + '[pem_root]\nsubject = "pem"\nroot = "pem"\npartitions = []\n'
        f = facts(published(memory(), policy=policy))
        self.assertEqual((f.subject, f.root, f.explicit, state_of(f)), ("pem", "pem", True, ("READABLE", None)))

    def test_the_adoption_check(self) -> None:
        from ssds.content import Structure

        from ._fixtures import structure_of, tree

        structure = structure_of(tree({}, MANIFEST))
        ok = Policy.parse(b'schema = 1\n[pem_root]\nsubject = "pem"\nroot = "pem"\npartitions = []\n')
        self.assertEqual(pem_root_problems(structure, ok), ())
        for name, table in (("a partition outside", 'subject = "pem"\nroot = "pem"\npartitions = ["other"]'),
                            ("a root outside", 'subject = "pem"\nroot = "other"\npartitions = []'),
                            ("an undeclared unit", 'subject = "pem"\nroot = "pem"\npartitions = ["nope"]'),
                            ("a subject that is no subject", 'subject = "nope"\nroot = "pem"\npartitions = []')):
            with self.subTest(name):
                policy = Policy.parse(f"schema = 1\n[pem_root]\n{table}\n".encode())
                self.assertTrue(pem_root_problems(structure, policy))
        self.assertEqual(pem_root_problems(Structure(structure.decl), Policy.parse(b"schema = 1\n")), (),
                         "the default reading: no adoption check (disclosed, plan §4.2)")


def _genesis_fixture():
    from .test_admission_genesis import GenesisFixture

    return GenesisFixture


PRODUCT_MANIFEST = '''schema = 1
[[unit]]
id = "pem"
kind = "D4"
scope = [{ path = "PROJECT-ENGINEERING-MEMORY.md" }]
[[unit]]
id = "other"
kind = "D4"
scope = [{ prefix = "other/" }]
[[unit]]
id = "ssds.manifest"
kind = "MANIFEST"
scope = [{ file = ".ssds/manifest.toml" }]
[[unit]]
id = "ssds.policy"
kind = "POLICY"
scope = [{ file = ".ssds/policy.toml" }]
[[unit]]
id = "ssds.unclassified"
kind = "UNCLASSIFIED"
scope = [{ prefix = "" }]
'''


class Product(_genesis_fixture()):
    """A product repository with a PEM subject, its memory and an acceptor policy naming the fixture's first human
    key, for the real Admission paths."""

    def setUp(self) -> None:
        super().setUp()
        (self.product / "guide.md").unlink()
        (self.product / "src" / "tool.py").unlink()
        (self.product / ".ssds" / "manifest.toml").write_text(PRODUCT_MANIFEST)
        from ssds.ledger.read import human_key_id

        self.acceptor = human_key_id(self.public)
        (self.product / ".ssds" / "policy.toml").write_text(f'schema = 1\n[pem]\nacceptors = ["{self.acceptor}"]\n')
        (self.product / ROOT_PATH).write_text(memory())
        (self.product / "other").mkdir()
        (self.product / "other" / "a.md").write_text("a\n")
        self.baseline = commit(self.product, "the PEM fixture")

    def genesis(self, analyzers=None, **spec) -> None:
        from ssds.admission.genesis import admit_genesis, prepare_genesis

        values = {"modes": {"pem": {"mode": "UNGOVERNED"}, "*": {"mode": "UNGOVERNED"}}, **spec}
        with mock.patch("ssds.admission.genesis.SYSTEM_ANALYZERS", analyzers) if analyzers else mock.MagicMock():
            prepared = prepare_genesis(self.spec(**values), self.home, self.trees)
            self.assertTrue(prepared.valid, prepared.problems)
            admit_genesis(self.home, "demo", sshsig(self.private, prepared.message))


class TheAdoptionCheckAtGenesis(Product):
    def test_an_explicit_table_outside_the_subject_is_refused(self) -> None:
        from ssds.admission.genesis import prepare_genesis

        (self.product / ".ssds" / "policy.toml").write_text(
            ACCEPTORS + '[pem_root]\nsubject = "pem"\nroot = "pem"\npartitions = ["other"]\n')
        self.baseline = commit(self.product, "a table spanning two subjects")
        prepared = prepare_genesis(self.spec(modes={"*": {"mode": "UNGOVERNED"}}), self.home, self.trees)
        self.assertFalse(prepared.valid)
        self.assertTrue(any(p.startswith("PEM_ROOT other") for p in prepared.problems), prepared.problems)

    def test_a_table_inside_its_subject_is_prepared(self) -> None:
        from ssds.admission.genesis import prepare_genesis

        (self.product / ".ssds" / "policy.toml").write_text(
            ACCEPTORS + '[pem_root]\nsubject = "pem"\nroot = "pem"\npartitions = []\n')
        self.baseline = commit(self.product, "a table inside its subject")
        prepared = prepare_genesis(self.spec(modes={"*": {"mode": "UNGOVERNED"}}), self.home, self.trees)
        self.assertTrue(prepared.valid, prepared.problems)

    def test_admission_rechecks_the_objects(self) -> None:
        """The prepared objects are checked again when the genesis is admitted."""

        from ssds.admission.genesis import GenesisRefused, admit_genesis, prepare_genesis

        prepared = prepare_genesis(self.spec(modes={"*": {"mode": "UNGOVERNED"}}), self.home, self.trees)
        self.assertTrue(prepared.valid, prepared.problems)
        workspace = self.home.workspace("demo")
        objects = json.loads((workspace / "objects.json").read_bytes())
        policy = objects["policy"] + '[pem_root]\nsubject = "pem"\nroot = "other"\npartitions = []\n'
        objects["policy"] = policy
        proposal = json.loads((workspace / "proposal.json").read_bytes())
        proposal["ruleset"]["policy"] = "sha256:" + hashlib.sha256(policy.encode()).hexdigest()
        from ssds.admission.genesis import genesis_approval_message

        self.home.write_workspace("demo", "objects.json", canonical_json(objects))
        self.home.write_workspace("demo", "proposal.json", canonical_json(proposal))
        self.home.write_workspace("demo", "approval-message.txt", genesis_approval_message(proposal))
        with self.assertRaises(GenesisRefused) as refused:
            admit_genesis(self.home, "demo", sshsig(self.private, genesis_approval_message(proposal)))
        self.assertTrue(any(p.startswith("PEM_ROOT other") for p in refused.exception.problems))


# ---------------------------------------------------------------------------------------------------------------
# R13: an UNGOVERNED publication through the real composition


class TheUngovernedPublication(Product):
    def setUp(self) -> None:
        super().setUp()
        self.other_private, self.other_public = human_key(self.root, "other-human")
        patch = mock.patch("ssds.cli.ssds_home", return_value=self.home.root)
        patch.start()
        self.addCleanup(patch.stop)

    def spec(self, **overrides):
        return super().spec(**{"human_keys": (self.public, self.other_public), **overrides})

    def submit(self, actor_public: str, private, subject: str = "pem") -> tuple[str, tuple]:
        from ssds.cli import Composition
        from ssds.ledger.read import human_key_id, read_chain

        from ssds.derivation import derive

        composition = Composition("demo", self.product)
        s = derive(read_chain(self.home.ledger_repository("demo"), "demo"), self.trees).s
        triple = dict(zip(("subject", "scope_id", "rev"), s.subject_triple(subject)))
        body = {k: v for k, v in record("LEGACY_ACCEPTANCE", target=triple, outcome="IMPORTED",
                                        fields={"legacy": ["PROTOCOL-RELEASE-STATE.yaml"]}).items()
                if k not in ("id", "actor", "actor_class", "binding")}
        directory, _ = composition.prepare("submit", [body], [], human_key_id(actor_public))
        message = (directory / "request-message.txt").read_bytes()
        (directory / "request-message.txt.sig").write_text(sshsig(private, message))
        decision = composition.admit_prepared(directory, "main", command="submit")
        rid = json.loads((directory / "request.json").read_text())["records"][0]["id"]
        return rid, dict((r, tuple(c)) for r, c in decision["refused"]).get(rid)

    def test_unpinned_keeps_auth_version(self) -> None:
        """R13 on an unpinned ledger (today's one-element digest, as every existing ledger): ``AUTH_VERSION``."""

        self.genesis(analyzers=(PYTHON,))
        _, codes = self.submit(self.public, self.private)
        self.assertEqual(codes, ("AUTH_VERSION",))

    def test_pinned_admits_it_from_any_actor(self) -> None:
        """R13 on a pinned ledger (C3 (a)): admitted from any actor, since ``qualified()`` passes every
        ``LEGACY_ACCEPTANCE``; only derivation filters by ``[pem] acceptors``."""

        from ssds.derivation import derive
        from ssds.ledger.read import read_chain

        self.genesis()
        other, codes = self.submit(self.other_public, self.other_private)
        self.assertIsNone(codes, "admitted, from a human the acceptors do not name")
        s = derive(read_chain(self.home.ledger_repository("demo"), "demo"), self.trees).s
        self.assertIn(other, s.records)
        self.assertEqual(s.pem.facts.cause, "NO_ACCEPTED_PUBLICATION", "another actor's names nothing")
        mine, codes = self.submit(self.public, self.private)
        self.assertIsNone(codes)
        s = derive(read_chain(self.home.ledger_repository("demo"), "demo"), self.trees).s
        self.assertEqual((s.pem.facts.acceptance, s.pem.facts.state), (mine, "READABLE"))

    def test_pinned_keeps_auth_version_off_the_pem_subject(self) -> None:
        self.genesis()
        _, codes = self.submit(self.public, self.private, subject="other")
        self.assertEqual(codes, ("AUTH_VERSION",), "another UNGOVERNED subject")


class ThePredicate(unittest.TestCase):
    def test_ungoverned_pem_subject(self) -> None:
        s = scenario(memory()).derive().s
        self.assertTrue(ungoverned_pem_subject(s, "pem"))
        self.assertFalse(ungoverned_pem_subject(s, "other"), "not the PEM subject")
        self.assertFalse(ungoverned_pem_subject(scenario(memory(), analyzers=TODAY).derive().s, "pem"), "unpinned")
        self.assertFalse(ungoverned_pem_subject(scenario(memory(), modes=LEGACY).derive().s, "pem"), "LEGACY")
        native = {"pem": {"mode": "NATIVE", "ruleset": "ssds-rules/1"}}
        self.assertFalse(ungoverned_pem_subject(scenario(memory(), modes=native).derive().s, "pem"), "NATIVE")


class NeverInAcc(unittest.TestCase):
    def test_no_validity_or_currentness_changes(self) -> None:
        """R13: it never enters ``ACC(s)``; ``support.py``'s static graph records it as a ``current`` dependency
        of the subject (``static_deps``), and still nothing's value changes (§19.1's UNGOVERNED row)."""

        def build(with_publication: bool):
            sc = scenario(memory())
            sc.admit(judgment("REVIEW", sc.triple("other"), "PASS", actor=HUMAN_B))
            rec = publish(sc) if with_publication else None
            return sc.derive(), rec

        without, _ = build(False)
        support, rec = build(True)
        self.assertNotIn(rec["id"], support.acceptances("pem"))
        self.assertIn(("current", rec["id"]), support.static_deps(("valid", "pem")), "support.py's recording")
        self.assertNotIn(("current", rec["id"]), support.deps(("valid", "pem")))
        values = {k: v for k, v in support.values.items() if k != ("current", rec["id"])}
        self.assertEqual(values, without.values)
        self.assertEqual(support.valid("pem"), without.valid("pem"))
        self.assertEqual(support.static_forced, without.static_forced)
        self.assertEqual(support.s.pem.facts.state, "READABLE", "it names the publication, and nothing else")


# ---------------------------------------------------------------------------------------------------------------
# C1: policy keys


class TheC1Policy(unittest.TestCase):
    def test_accepted(self) -> None:
        p = Policy.parse(b'schema = 1\n[pem]\nacceptors = ["human:SHA256:a", "class:HUMAN"]\nmature = ["src", "a.b"]\n'
                         b'triggers = ["tag_match"]\nmatch_cap = 4\n')
        self.assertEqual((p.pem_acceptors, p.pem_mature, p.pem_triggers, p.match_cap),
                         (("human:SHA256:a", "class:HUMAN"), ("src", "a.b"), ("tag_match",), 4))
        plain = Policy.parse(b"schema = 1\n")
        self.assertEqual((plain.pem_acceptors, plain.pem_mature, plain.pem_triggers), ((), (), ()))
        empty = Policy.parse(b"schema = 1\n[pem]\nmature = []\ntriggers = []\n")
        self.assertEqual((empty.pem_mature, empty.pem_triggers), ((), ()))

    def test_refused(self) -> None:
        cases = {
            "empty acceptors": "acceptors = []",
            "acceptors not a list": 'acceptors = "human:SHA256:a"',
            "a repeated acceptor": 'acceptors = ["h", "h"]',
            "an acceptor with whitespace": 'acceptors = ["human: a"]',
            "an empty acceptor": 'acceptors = [""]',
            "an unknown class": 'acceptors = ["class:ROBOT"]',
            "a lowercase class": 'acceptors = ["class:human"]',
            "a non-string acceptor": "acceptors = [1]",
            "a mature unit outside the grammar": 'mature = ["a b"]',
            "a repeated mature unit": 'mature = ["src", "src"]',
            "mature not a list": 'mature = "src"',
            "an unknown trigger": 'triggers = ["solver"]',
            "a policy: prefixed trigger": 'triggers = ["policy:tag_match"]',
            "a repeated trigger": 'triggers = ["tag_match", "tag_match"]',
            "triggers not a list": 'triggers = "tag_match"',
            "an unknown pem key": 'widen = true',
        }
        for name, text in cases.items():
            with self.subTest(name):
                with self.assertRaises(ValueError):
                    Policy.parse(f"schema = 1\n[pem]\n{text}\n".encode())

    def test_r8_tightened(self) -> None:
        """C1: ``pem_activation.occasion`` takes ``policy:tag_match`` only, not any ``policy:<token>``."""

        def activation(occasion: str) -> list:
            ref = {"store": "LEDGER", "digest": "sha256:" + "a" * 64, "media_type": "text/markdown"}
            return [{"occasion": occasion, "activates": False, "reason": ref}]

        self.assertTrue(slot_value_ok("pem_activation", activation("policy:tag_match")))
        for occasion in ("policy:solver", "policy:Tag_match", "policy:", "tag_match", "policy:tag_match "):
            with self.subTest(occasion):
                self.assertFalse(slot_value_ok("pem_activation", activation(occasion)))


# ---------------------------------------------------------------------------------------------------------------
# C3: the pin


class TheC3Pin(unittest.TestCase):
    def test_the_digest_table_both_ways(self) -> None:
        from ssds.admission.genesis import SYSTEM_ANALYZERS
        from ssds.derivation.state import KNOWN_ANALYZER_SETS

        self.assertEqual(SYSTEM_ANALYZERS, (PYTHON, READER), "C3 (a)")
        self.assertEqual(KNOWN_ANALYZER_SETS[TODAY], frozenset({PYTHON}))
        self.assertEqual(KNOWN_ANALYZER_SETS[SHADOW_3], frozenset({PYTHON}), "ssdp-shadow-3's recorded digest")
        self.assertEqual(KNOWN_ANALYZER_SETS[digest(SYSTEM_ANALYZERS)], frozenset({PYTHON, READER}))
        for analyzers, expected in ((TODAY, {PYTHON}), (PINNED, {PYTHON, READER}),
                                    ("sha256:" + "1" * 64, {PYTHON}), (digest([READER, PYTHON]), {PYTHON})):
            with self.subTest(analyzers=analyzers):
                self.assertEqual(scenario(memory(), analyzers=analyzers).derive().s.analyzer_set, frozenset(expected),
                                 "an unknown digest (the reversed list included) keeps today's fallback")

    def test_unpinned_derives_nothing(self) -> None:
        for analyzers in (TODAY, "sha256:" + "1" * 64):
            with self.subTest(analyzers=analyzers):
                sc = scenario(memory(), analyzers=analyzers)
                publish(sc)
                self.assertIsNone(facts(sc))
        sc = scenario(memory())
        publish(sc)
        self.assertEqual(facts(sc).state, "READABLE", "the control: pinned")

    def test_an_adopted_list_naming_the_reader_withholds_nothing(self) -> None:
        for listed, derived in (([PYTHON, READER], True), ([PYTHON], False)):
            with self.subTest(listed=listed):
                sc = scenario(memory(), analyzers=TODAY)
                publish(sc)
                adoption = record("RULESET_ADOPTION", target=None, actor=OWNER, fields={
                    "system": "ssds-rules/1", "policy": sc.entries[0]["lifecycle"]["ruleset"]["policy"],
                    "analyzers": listed})
                sc.entries.append(lifecycle_body(sc.position, adoption))
                c = consequences(chain_of("demo", sc.entries, sc.objects), sc.trees.__getitem__)
                self.assertEqual((c.missing_analyzers, c.current_assertion), (frozenset(), True))
                self.assertEqual(c.s.pem.facts is not None, derived)
                before = consequences(chain_of("demo", sc.entries, sc.objects), sc.trees.__getitem__, sc.position - 2)
                self.assertIsNone(before.s.pem.facts, "the earlier position keeps its own set")

    def test_a_pinned_genesis_withholds_nothing(self) -> None:
        sc = scenario(memory())
        c = consequences(chain_of("demo", sc.entries, sc.objects), sc.trees.__getitem__)
        self.assertEqual(c.missing_analyzers, frozenset())


class TheRealLedgerArgument(unittest.TestCase):
    """Plan §4.2 "Real ledgers": a fixture ledger with today's genesis digest derives no PEM fact and owes no memory
    slot, even with a contract carrying ``change_intent`` and ``memory.bind`` on a ``REPAIR`` item, and with a PEM
    subject, its memory, an acceptor and an acceptance in place. Live since L2b: the slots owed are read where they
    are owed, at the item obligation as issued (``ItemObligation.required_slots``, the brief's ``owed_slots``) and at
    a result's conformance (``slots_filled``), with the same ledger pinned as the control."""

    def ledger(self, analyzers: str) -> Scenario:
        from ._scenario import attested, content

        block = test_lint.item_block(kind="REPAIR", write_scope='["records.md"]', affected='["records.md"]',
                                     o1_verifier='"REVIEW"', secondary="[]", dependencies="{}",
                                     extra_contract='memory = { bind = ["PEM"], terms = ["solver"] }\n'
                                                    'change_intent = ["revert", "rework"]')
        sc = Scenario(test_lint.MANIFEST + MANIFEST,
                      {**test_lint.FILES, "plans/work.md": test_lint.plan_text(block), ROOT_PATH: memory(),
                       "other/a.md": "a\n"},
                      modes=UNGOVERNED, policy=ACCEPTORS + test_lint.RUNNERS, analyzers=analyzers,
                      repositories=[REPO])
        publish(sc)
        objective, item = sc.rev("plan.work.objective"), sc.rev("plan.work.item")
        sc.admit(*attested(judgment("PLAN_ACCEPTANCE", {"units": ["plan.work"]}, "ACCEPTED", actor=OWNER,
                                    basis=[content("plan.work.objective", objective),
                                           content("plan.work.item", item, "PLAN_CONTROL")],
                                    fields={"objective": {"unit": "plan.work.objective", "rev": objective},
                                            "items": [{"unit": "plan.work.item", "rev": item}]})))
        return sc

    def owed(self, analyzers: str) -> tuple:
        from ssds.derivation import Workflow
        from ssds.ledger.read import transformation_id, with_id

        from ._fixtures import tree
        from ._scenario import agent, fresh

        sc = self.ledger(analyzers)
        w = Workflow(sc.derive())
        (obligation,) = w.items.all
        issued = MEMORY_SLOTS & set(obligation.required_slots)
        briefed = MEMORY_SLOTS & set(w.briefing.owed_slots(obligation.obligation))
        cand = sc.add_tree(tree({**sc.files, "records.md": "# Records\nRepaired.\n"}, sc.manifest))
        x = transformation_id(sc.head, cand)
        result = record("TASK_RESULT", target={"task": "t", "candidate": cand, "transformation": x, "base": sc.head},
                        outcome="COMPLETE", actor=agent("maker"), actor_class="AGENT", frame={"transformation": x},
                        fields={"slots": {"claims": [], "unverified_assumptions": {"none": "NONE_MADE"},
                                          "deviations": {"none": "NONE_MADE"}}})
        result["binding"] = dict(fresh(agent("maker"), "t"), obligation=obligation.obligation.id,
                                 item={"unit": "plan.work.item", "rev": sc.rev("plan.work.item")})
        result = with_id(result)
        sc.admit(result)
        w = Workflow(sc.derive())
        conformance = w.conformance(result["id"])
        unfilled = {h.finding.split()[2] for h in conformance.hits if h.template == "OBLIGATION.slots_filled"
                    and h.cls == "INCOMPLETE"}
        return w.s.pem.facts, obligation, issued, briefed, conformance.memory_slots, unfilled & MEMORY_SLOTS

    def test_no_fact_no_memory_slot(self) -> None:
        facts_, obligation, issued, briefed, at_conformance, unfilled = self.owed(TODAY)
        self.assertIsNone(facts_)
        self.assertEqual((obligation.item.kind, obligation.item.contract.change_intent,
                          obligation.item.contract.memory_bind), ("REPAIR", ("revert", "rework"), ("PEM",)))
        self.assertEqual(obligation.occasions, {"binding": "ACTIVATED", "mature_change": "ASSESSMENT",
                                                "revert_restoration": "ASSESSMENT"}, "the occasions still fire (E3)")
        self.assertEqual((issued, briefed, at_conformance, unfilled), (set(), set(), set(), set()))
        self.assertFalse(MEMORY_SLOTS & set(obligation.item.contract.slots))
        pinned = self.owed(PINNED)
        self.assertEqual(pinned[0].state, "READABLE", "the control: the same ledger pinned derives facts")
        self.assertEqual(pinned[2:], (set(MEMORY_SLOTS), set(MEMORY_SLOTS), set(MEMORY_SLOTS), set(MEMORY_SLOTS)),
                         "the control: pinned, every memory slot is owed and unanswered")


# ---------------------------------------------------------------------------------------------------------------
# R15: every production derivation call passes the composition's ancestry


class EveryDeriveCallPassesAncestry(unittest.TestCase):
    NAMES = frozenset({"derive", "consequences", "trial"})

    def test_ast(self) -> None:
        src = Path(__file__).resolve().parents[2] / "src" / "ssds"
        missing, seen = [], []
        for path in sorted(src.rglob("*.py")):
            if "derivation" in path.relative_to(src).parts:
                continue  # the entry points themselves
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
                if not isinstance(node, ast.Call):
                    continue
                name = node.func.id if isinstance(node.func, ast.Name) else \
                    node.func.attr if isinstance(node.func, ast.Attribute) else None
                if name not in self.NAMES:
                    continue
                if isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name) \
                        and (node.func.value.id == "self" or name == "trial" and node.func.value.id == "admission"):
                    continue  # Admission's own ``trial`` method, which passes ``self.ancestry`` (engine.py)
                where = f"{path.relative_to(src)}:{node.lineno}"
                seen.append(where)
                positional = name == "trial" and len(node.args) >= 6  # trial(chain, trees, entry, objects, frame, ancestry)
                if not positional and not any(k.arg == "ancestry" for k in node.keywords):
                    missing.append(where)
        self.assertEqual(missing, [])
        for site in ("dispatcher/schedule.py", "dispatcher/requests.py", "dispatcher/consult.py",
                     "dispatcher/realize.py"):
            self.assertTrue(any(w.startswith(site) for w in seen), site)

    #: The Dispatcher's entry points that thread the composition's ancestry into derivation, each defaulting it to
    #: ``None`` (L2a/L2b review N4): a production call names it, by keyword or at its position (None: keyword-only).
    THREADING = {"would_issue": 4, "brief_for": 6, "ready": 3, "observe": 3, "rerequest": 6, "reissues": 3,
                 "consultation": None, "consult": None, "Executor": None}

    @classmethod
    def threading_calls(cls, path: Path, src: Path) -> tuple[list[str], list[str]]:
        """The calls in ``path`` of a Dispatcher threading entry point, and those naming no ``ancestry``. A name is
        the Dispatcher's when it is defined in ``dispatcher/`` or imported from ``ssds.dispatcher``; another
        module's ``observe`` (``core/git.py``'s) is not."""

        tree = ast.parse(path.read_text(encoding="utf-8"))
        rel = path.relative_to(src)
        names, modules = set(), set()
        if rel.parts[0] == "dispatcher":
            names |= set(cls.THREADING)
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and (node.module or "").startswith("ssds.dispatcher"):
                for alias in node.names:
                    if alias.name in cls.THREADING:
                        names.add(alias.asname or alias.name)
                    else:
                        modules.add(alias.asname or alias.name)
        # inside a threading entry point, ``**kwargs`` forwards its caller's ancestry (``consult`` -> ``consultation``),
        # and the guard checks that caller instead
        forwarding = {id(c) for f in ast.walk(tree) if isinstance(f, ast.FunctionDef) and f.name in cls.THREADING
                      for c in ast.walk(f) if isinstance(c, ast.Call)}
        seen, missing = [], []
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            func = node.func
            if isinstance(func, ast.Name) and func.id in names:
                name = func.id
            elif isinstance(func, ast.Attribute) and func.attr in cls.THREADING and isinstance(func.value, ast.Name) \
                    and func.value.id in modules:
                name = func.attr
            else:
                continue
            where = f"{rel}:{node.lineno}:{name}"
            seen.append(where)
            index = cls.THREADING[name]
            forwarded = id(node) in forwarding and any(k.arg is None for k in node.keywords)
            if not forwarded and not any(k.arg == "ancestry" for k in node.keywords) \
                    and (index is None or len(node.args) <= index):
                missing.append(where)
        return seen, missing

    def test_every_threading_call_passes_it(self) -> None:
        src = Path(__file__).resolve().parents[2] / "src" / "ssds"
        seen, missing = [], []
        for path in sorted(src.rglob("*.py")):
            found, unnamed = self.threading_calls(path, src)
            seen += found
            missing += unnamed
        self.assertEqual(missing, [])
        for site in ("cli.py", "dispatcher/schedule.py", "dispatcher/requests.py", "dispatcher/consult.py"):
            self.assertTrue(any(w.startswith(site) for w in seen), site)
        self.assertFalse(any(w.startswith("core/service.py") for w in seen), "core/git.py's observe is not the Dispatcher's")

    def test_the_threading_guard_discriminates(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as root:
            src = Path(root)
            (src / "dispatcher").mkdir()
            for text, expected in (("ready(c, t, h)\n", 1), ("ready(c, t, h, a)\n", 0), ("ready(c, t, h, ancestry=a)\n", 0),
                                   ("consult(l, i, s, x, subject=y, **kw)\n", 1), ("consultation(l, s, k, ancestry=a)\n", 0),
                                   ("def consult(**kw):\n    consultation(l, **kw)\n", 0),
                                   ("def other(**kw):\n    consultation(l, **kw)\n", 1),
                                   ("Executor(h, l, c, t, p, s, governs={})\n", 1)):
                with self.subTest(text):
                    (src / "dispatcher" / "m.py").write_text(text, encoding="utf-8")
                    self.assertEqual(len(self.threading_calls(src / "dispatcher" / "m.py", src)[1]), expected)
            (src / "cli.py").write_text("from ssds.dispatcher import observe\nfrom ssds.dispatcher import schedule\n"
                                        "observe(c, t, h)\nschedule.brief_for(c, t, h, k, r, d)\n", encoding="utf-8")
            self.assertEqual(len(self.threading_calls(src / "cli.py", src)[1]), 2)
            (src / "other.py").write_text("from .git import observe\nobserve(i, remote_mode=m)\n", encoding="utf-8")
            self.assertEqual(self.threading_calls(src / "other.py", src), ([], []), "another module's observe")

    def test_the_dispatcher_threads_it(self) -> None:
        """A spy: ``brief_for``, ``would_issue``, ``rerequest``, ``reissues`` and the executor pass theirs."""

        import inspect

        from ssds.dispatcher import consult, realize, requests, schedule

        for function in (schedule.would_issue, schedule.brief_for, requests.rerequest, requests.reissues,
                         consult.consultation, realize.Executor.__init__):
            with self.subTest(function.__qualname__):
                self.assertIn("ancestry", inspect.signature(function).parameters)
        sentinel = object()
        calls = []

        def spy(*args, **kwargs):
            calls.append(kwargs.get("ancestry"))
            raise LookupError("stop")

        held = mock.Mock(current=True, provisional=None, head=0)
        chain = mock.Mock(entries=[])
        with mock.patch("ssds.dispatcher.schedule.derive", spy), mock.patch("dataclasses.replace", lambda c, **k: c):
            for call in (lambda: schedule.would_issue(chain, None, held, (), sentinel),
                         lambda: schedule.brief_for(chain, None, held, None, "HARNESS", None, sentinel),
                         lambda: requests.rerequest(mock.Mock(), mock.Mock(), object(), chain, None, held, sentinel)):
                with self.assertRaises(LookupError):
                    call()
        with mock.patch("ssds.dispatcher.requests.derive", spy), mock.patch("dataclasses.replace", lambda c, **k: c):
            with self.assertRaises(LookupError):
                requests.reissues(chain, None, held, sentinel)
        self.assertEqual(calls, [sentinel] * 4)


if __name__ == "__main__":
    unittest.main()
