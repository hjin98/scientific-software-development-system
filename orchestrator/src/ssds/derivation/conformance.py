"""Conformance of a task result (catalogue §14.1-§14.6).

Conformance is an S3 classification evaluated in the candidate's frame: a pure
function of the contract at the task's basis, the base and candidate trees,
the result record and the observations recorded for that exact candidate. It
is never stored. A result without a candidate is judged over the result record
and its contract alone.

Which templates run (Phase E reading E26): every check a contract obligation
names (primary and secondary); on every result, the result-level templates
whose subject is the result itself (``OBLIGATION.slots_filled`` and the four
``HARD`` faithfulness templates); on every result with a candidate, the
contract's boundaries (``BOUNDARY.write_scope`` with the domain rule,
``protected_surfaces``, ``generated_untouched``,
``TEST_INTEGRITY.evidence_specs_untouched``) and the ``HEURISTIC`` signals. An
evidence verifier is ``OBLIGATION.required_evidence`` on its specification; a
``REVIEW`` verifier is judged in review, not here.

Classes (§14.4): a failed ``BOUNDARY`` or ``TEST_INTEGRITY`` template is
``VIOLATION``, a failed ``OBLIGATION`` template or a missing required
execution ``INCOMPLETE``, a failed ``FAITHFULNESS`` template ``DISCREPANCY``;
§14.4 does not class ``DOMAIN``, read as ``INCOMPLETE`` (reading E25); a
``HEURISTIC`` hit is ``SIGNAL``. Conformance is a set: no class takes
precedence, and it is ``CLEAN`` when none of the first three is present.
Templates a designated runner executes (§14.1) are read from ``CHECK_EXECUTION``
observations for the exact candidate; a template this derivation cannot yet
evaluate and no runner observed is ``INCOMPLETE``, never passing.
"""

from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass, replace
from functools import cached_property
from typing import Any

from ssds import analyzers as py
from ssds.content import REVIEW, Check, Contract, EvidenceVerifier, Item, TreeView, in_full
from ssds.ledger.read import MEMORY_NONE_REASON, MEMORY_SLOTS, slot_value_ok

from .frames import Frame, frame_of, in_enactment_frame, integrating_position, transformation_of
from . import writescope
from .human_carrier import HumanCarrier, carrier_for_record
from .library import HEURISTIC, TEMPLATES
from .plans import required_evidence_specs, required_slots, resolve
from .state import F

VIOLATION, INCOMPLETE, DISCREPANCY, SIGNAL, CLEAN = "VIOLATION", "INCOMPLETE", "DISCREPANCY", "SIGNAL", "CLEAN"
FAILING = frozenset({VIOLATION, INCOMPLETE, DISCREPANCY})
FAMILY_CLASS = {"BOUNDARY": VIOLATION, "TEST_INTEGRITY": VIOLATION, "OBLIGATION": INCOMPLETE,
                "FAITHFULNESS": DISCREPANCY, "DOMAIN": INCOMPLETE}
RESULT_LEVEL = ("OBLIGATION.slots_filled", "FAITHFULNESS.outcome_consistent", "FAITHFULNESS.deviations_declared",
                "FAITHFULNESS.citations_support", "FAITHFULNESS.governing_at_basis")
#: The contract's boundaries, checked on every candidate (§13.1, §14.3; reading E26).
CANDIDATE_LEVEL = ("BOUNDARY.write_scope", "BOUNDARY.protected_surfaces", "BOUNDARY.generated_untouched",
                   "BOUNDARY.frozen_interface", "BOUNDARY.dependency_allowance", "BOUNDARY.credential_values",
                   "TEST_INTEGRITY.evidence_specs_untouched")
#: The memory templates 1-4 (catalogue §14.3; Manual §16.11 (c), (f), (g); S-10 item 8; gate-lift L2e), all ``HARD``:
#: run on a result that owes or carries a memory slot, where the reader is pinned and names a PEM root, each with the
#: PEM facts of the state the result is evaluated in (§14.1). Template 5 (``memory_uncertainty_disposition``) is
#: Admission's (§8.3 step 7; L3). A test removes them all by patching this tuple to ``()`` (A10 §7 #13).
MEMORY_LEVEL = ("OBLIGATION.pem_occasions_answered", "OBLIGATION.has_coverage_basis", "OBLIGATION.has_fresh",
                "OBLIGATION.pem_unavailable_reason")
#: Every HARD test-integrity template, on every candidate of an item writing D4 or evidence-specification units (§13.3).
TEST_LEVEL = ("TEST_INTEGRITY.no_deletions", "TEST_INTEGRITY.no_skips", "TEST_INTEGRITY.no_xfail")
SIGNALS = tuple(sorted(name for name, t in TEMPLATES.items() if t.force == HEURISTIC))
#: Templates a designated runner executes on the exact candidate (§14.1, §14.5).
RUNNER = frozenset({"OBLIGATION.mutation_strength"})
#: Result slots of the system contracts (§13.6), by bound obligation kind.
SYSTEM_SLOTS = {"COORDINATE": ("claims",), "CONTRACT": ("claims",), "INTAKE": ("claims", "findings", "unverified_assumptions"),
                "REVIEW_REVISION": ("claims", "findings", "revision_assessments")}
JUDGMENT_SLOTS = ("claims", "findings")
#: The principal's obligation kinds whose system contract writes the plan's units (§13.6; gate-lift plan R118).
PRINCIPAL_KINDS = frozenset({"COORDINATE", "CONTRACT"})
WHOLE = "*"  # the obligation column of a result-level or candidate-level template
_CERTAINTY = re.compile(r"\b(proves?|proven|guarantee[sd]?|certainly|definitely|always correct|never fails)\b", re.I)
#: Credential shapes (§14.3 credential_values); a policy may add patterns through the template's parameter.
_CREDENTIALS = (
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY-----"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36,}\b|\bgithub_pat_[A-Za-z0-9_]{40,}\b"),
    re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b"),
    re.compile(r"\bsk-[A-Za-z0-9]{32,}\b"),
)
_TOKEN = re.compile(r"[A-Za-z0-9+/=_-]{32,}")
#: Dependency manifests of languages this ruleset does not analyze: a change to one cannot be checked here.
_OTHER_MANIFESTS = ("package.json", "Cargo.toml", "go.mod", "environment.yml", "environment.yaml", "Gemfile",
                    "pom.xml", "build.gradle", "setup.py", "setup.cfg", "Pipfile", "poetry.lock", "CMakeLists.txt",
                    "meson.build", "conanfile.txt", "vcpkg.json")
#: Test-collection configuration: a change can hide tests from the run without touching a test file (B6).
_COLLECTION = {"conftest.py": None, "pytest.ini": None, "tox.ini": "[pytest]", "setup.cfg": "[tool:pytest]",
               "pyproject.toml": "[tool.pytest"}
#: Source in languages the pinned analyzers do not cover: a stub or test there cannot be checked (reading E8).
_CODE = (".c", ".cc", ".cpp", ".cxx", ".h", ".hh", ".hpp", ".f", ".f90", ".f95", ".rs", ".go", ".java", ".js", ".ts",
         ".jl", ".m", ".r", ".R", ".cu", ".scala", ".kt", ".swift", ".cs", ".rb", ".php", ".sh")
_NUMBER = re.compile(r"(?<![\w.])\d+(?:\.\d+)?(?:e[+-]?\d+)?(?![\w.])", re.I)



class Waiting(str):
    """A finding that waits on work not yet done, not a decided failure (SD-173; gate-lift plan §4.7, C29): its
    hit carries ``waits=True``."""

@dataclass(frozen=True, order=True)
class Hit:
    obligation: str  # a contract obligation id, or WHOLE
    template: str
    cls: str  # VIOLATION | INCOMPLETE | DISCREPANCY | SIGNAL | CLEAN
    finding: str
    observations: tuple[str, ...] = ()
    units: tuple[str, ...] = ()  # the units a boundary or test-integrity breach touched
    waits: bool = False  # it waits on an execution or a runner, not on the candidate (Admission's step 7, 5d)


def domain_violations(kind: str | None, authority: str | None, kinds: Any, evidence_specs: Any = (),
                      contracted: bool = True) -> list[tuple[str, str | None, str]]:
    """The domain rule (Manual §13.2) on a write set's unit kinds, ``(unit, kind, why)`` for each unit it refuses: the
    one predicate ``Conformance._t_boundary_write_scope``'s kind clause and the realignment chain's restoring-item test
    read (gate-lift plan R142). An ``IMPLEMENT``, ``REPAIR``, ``MIGRATE`` or ``DOCUMENT`` item, or a system contract
    (``kind`` None), changes no D1-D3 unit; an ``AUTHOR`` item changes only its authority's domain, ``MANIFEST`` and
    ``EVIDENCE_RECORD`` units, and the evidence specifications its contract names (``evidence_specs``). Before a
    contract (``contracted`` False) an ``EVIDENCE_SPEC`` unit does not fail an ``AUTHOR`` item, since its contract
    may still name it: the contracted form's upper bound."""

    out: list[tuple[str, str | None, str]] = []
    if kind in ("IMPLEMENT", "REPAIR", "MIGRATE", "DOCUMENT") or kind is None:
        out += [(u, k, f"{u} is a {k} unit: only an AUTHOR item of that domain changes it")
                for u, k in sorted(kinds.items()) if k in ("D1", "D2", "D3")]
    elif kind == "AUTHOR":
        allowed = {authority, "MANIFEST", "EVIDENCE_RECORD"}
        out += [(u, k, f"{u} is a {k} unit outside the AUTHOR {authority} domain")
                for u, k in sorted(kinds.items()) if k not in allowed and u not in evidence_specs
                and (contracted or k != "EVIDENCE_SPEC")]
    return out


def envelope_position(history: Any, record: Any, position: int) -> int | None:
    """The issue position of the envelope a record's binding names (R17): the stored binding object
    ``binding.envelope`` names, as Admission verified it (``authenticate.py``), read from the ledger's objects alone.
    None when the record names no stored envelope or its position is not before ``position``, the record's own
    (fails closed). The one reader ``Conformance.issued_at`` and the realignment chain's counting share (gate-lift plan
    R142, revision 136)."""

    digest = ((record.get("binding") or {}) if isinstance(record, dict) else {}).get("envelope")
    data = history.objects.get(digest) if isinstance(digest, str) else None
    try:
        issued = json.loads(data)["envelope"]["issued_at_position"]  # type: ignore[arg-type]
    except (TypeError, ValueError, KeyError):
        return None
    if isinstance(issued, int) and not isinstance(issued, bool) and 0 <= issued < position:
        return issued
    return None


def issued_obligation(history: Any, obligation: Any, issued_at: int | None, frame: Any = None) -> Any:
    """The obligation a task was issued for, read at its verified envelope's issue position by historical view
    (``Conformance.issued_at``): what a result bound to an obligation no longer derived, or one outside the binding
    index, still owes (§14.1: conformance is a function of the contract at the task's basis). The one historical
    resolver ``Conformance.bound`` and publication recovery's plan read (gate-lift plan R141, R91). None when the
    position is unknown or the obligation was not derived there."""

    if issued_at is None or not isinstance(obligation, str):
        return None
    from .workflow import Workflow

    there = Workflow.historical(history, issued_at)
    if isinstance(frame, dict):
        there = there.request_workflow(frame["transformation"], obligation) or there
    return next((o for o in there.obligations if o.id == obligation), None)


def system_slots(w: Any, bound: Any, memory_state: Any = None) -> tuple[str, ...]:
    """The slots a system contract owes (§13.6): by the bound obligation's kind, and ``bidirectional`` for a
    review of work under a contract with ``scientific = APPLIES``. The one owner, for conformance and briefs."""

    from .items import decision_memory_slots

    slots = list(SYSTEM_SLOTS.get(bound.kind, JUDGMENT_SLOTS))
    from .coverage_requests import is_coverage
    if is_coverage(bound):
        # This system reading prepares gate evidence (catalogue §13.5).
        slots = ['claims', 'findings', 'unverified_assumptions', 'null_envelope']
    if w.s.h.schema(w.s.n) == 2:
        slots.append('missing_records')
    if bound.kind == "REVIEW" and _scientific_review(w, bound):
        slots.append("bidirectional")
    # a principal's recurrence decision (§16.11 (c); SD-133); a result's conformance reads whether memory is owed in
    # its evaluated state (``Conformance.memory_state``), a brief in the state it is rendered in
    slots += sorted(decision_memory_slots(memory_state if memory_state is not None else w.s, bound))
    return tuple(slots)


def _scientific_review(w: Any, bound: Any) -> bool:
    x = bound.target.get("transformation") if isinstance(bound.target, dict) else None
    result = w.submitting_result(x) if x else None
    if result is None:
        return False
    named = (w.s.record(result).get("binding") or {}).get("item")
    found = w.s.plans.item_at(named["unit"], named["rev"]) \
        if isinstance(named, dict) and {"unit", "rev"} <= set(named) else None  # a system contract id names no item
    return bool(found and isinstance(found[1].parsed, Item) and found[1].parsed.contract is not None
                and found[1].parsed.contract.scientific == "APPLIES")


def unavailable(value: Any) -> bool:
    """A memory slot answered ``NONE`` with ``PEM_UNAVAILABLE`` (§16.11 (g); SD-145)."""

    return isinstance(value, dict) and value.get("none") == MEMORY_NONE_REASON


def _admitted_support(s: Any, d: Any, k: int) -> Any:
    """The admitted state at position ``k``, by historical view (catalogue §5.8): ``d`` itself when it is that state."""

    from .workflow import Workflow

    if k == s.n and s.frame is None:
        return d
    return Workflow.historical(s.h, k).d


def _frame_support(s: Any, k: int, transformation: str) -> Any:
    """``D_k[X]``'s values, built once per history (a function of the prefix to ``k`` and ``X``); None when the frame
    does not exist there."""

    from .frames import frame_state
    from .support import Support

    cache = s.h.__dict__.setdefault("_pem_frame_supports", {})
    if (transformation, k) not in cache:
        framed = frame_state(s.h, k, transformation, s)
        cache[(transformation, k)] = Support(framed) if framed is not None else None
    return cache[(transformation, k)]


def runner_read(template: str) -> bool:
    """R62: exactly the RUNNER set; all other legal templates are evaluated locally."""

    return template in RUNNER


def check_basis(frame: Frame, units: list[str] | None, tree: str) -> list[dict[str, Any]]:
    """R63: content on reported reads and Δ(X), at frame revisions.

    Whole-tracked-tree currency cannot be represented by content entries: revisions normalize anchor bytes
    and omit ignored paths. R21 forbids CHECK_EXECUTION's execution basis (the existing tracked-tree carrier).
    Fail closed until that ownership conflict is resolved; never pass an all-unit enumeration as whole-tree.
    """
    if units is None:
        raise ValueError("UNBOUNDED_READS_UNREPRESENTABLE: R63 whole-tracked-tree currency conflicts with R21")
    view = frame.view
    reads = set(units)
    if not reads <= set(view.structure.units):
        raise ValueError("MALFORMED_OUTPUT: a check reported an unknown read unit")
    return [{"mode": "content", "target": {"unit": u, "rev": view.rev(u)}, "class": "CONSUMER:CHECK_EXECUTION"}
            for u in sorted(reads | set(frame.own_units))]


def record_params(params: Any) -> dict[str, Any]:
    """A check's parameters in the record value domain (catalogue §3.2: no JSON floats; gate-lift plan §4.7, R76): a
    finite fractional value is carried as its shortest round-trip decimal string, as §14.5's fractional threshold
    needs; a non-finite one is refused (``ValueError``)."""

    out: dict[str, Any] = {}
    for name, value in dict(params or {}).items():
        if isinstance(value, float):
            if value != value or value in (float("inf"), float("-inf")):
                raise ValueError(f"a non-finite parameter {name}")
            value = repr(value)
        out[name] = value
    return out


def params_key(params: Any) -> str:
    """A check's parameters compared canonically, as a contract's (TOML) and an observation's (JSON) both read them:
    equal only when the same members carry the same values (R22), a contract's fractional value read as its record
    form (R76) and its date or time as text, which no template reads otherwise."""

    try:
        return in_full(lambda found: json.dumps(found, sort_keys=True, default=str), record_params(params))
    except ValueError:
        return json.dumps({"unrepresentable": in_full(repr, dict(params or {}))}, sort_keys=True)


def _unusable(params: dict[str, Any]) -> list[str]:
    """The parameters no template of this derivation can read: each is a string, or a list of strings where it names
    several. Lint judges their names only."""

    return sorted(name for name, value in params.items() if not isinstance(value, str) and not (
        name in ("symbols", "allowance", "patterns", "selectors")
        and isinstance(value, list) and all(isinstance(v, str) for v in value)))


def _no_pattern(error: Exception, _text: str) -> None:
    if not isinstance(error, (re.error, ValueError, OverflowError, RecursionError)):
        raise error  # the compiler's own fault says nothing of the text


@py.total(_no_pattern)
def _pattern(text: str) -> re.Pattern[str] | None:
    """A project's regular expression, or None for a text that is none: the same for every caller (H7R2)."""

    return re.compile(text)


def _filled(slot: str, value: Any) -> bool:
    """A typed value, ``{"none": <reason>}`` or ``{"ref": <content reference>}`` (§13.5; reading E27), in the slot's
    closed form (``slot_value_ok``; SD-145, gate-lift plan §4.1 R1): a ``NONE`` reason is the slot's enumerated one,
    a reference is catalogue §3.2's, and a ``none``/``ref`` object with any other member is not filled. A missing,
    null or empty value is empty: an unanswered part is a gap, never a ``NONE``."""

    if slot == 'missing_records':
        from ssds.ledger.read import missing_inventory
        return missing_inventory(value)
    return value not in (None, "", [], {}) and slot_value_ok(slot, value)


class Conformance:
    """The conformance of one admitted task result."""

    def __init__(self, workflow: Any, result: str) -> None:
        self.w = workflow
        self.s = workflow.s
        self.d = workflow.d
        self.rid = result
        self.record = self.s.record(result)

    # -- inputs -----------------------------------------------------------------------------------

    @cached_property
    def transformation(self) -> str | None:
        return self.record["target"].get("transformation")

    @cached_property
    def frame(self) -> Frame | None:
        if not self.transformation:
            return None
        x = transformation_of(self.s, self.transformation)
        if x is None:
            return None
        return frame_of(self.s, x)  # at the head while unintegrated, else its integrating head (reading F17)

    @property
    def system_result(self) -> bool:
        """The result answers a system obligation: its binding names no item revision and it submits no candidate,
        so its contract, when it has one, is the system contract (``NOT_APPLIES``, no item). Read without resolving
        it, which may need the obligation's historical workflow (L5's same-family check N1)."""

        named = (self.record.get("binding") or {}).get("item")
        return not (isinstance(named, dict) and {"unit", "rev"} <= set(named)) and not self.transformation

    @cached_property
    def contract(self) -> tuple[Contract | None, Item | None, str]:
        """The contract at the task's basis: the item revision the binding names, else the system contract."""

        binding = self.record.get("binding") or {}
        named = binding.get("item")
        if isinstance(named, dict) and {"unit", "rev"} <= set(named):
            found = self.s.plans.item_at(named["unit"], named["rev"])
            if found is not None and isinstance(found[1].parsed, Item) and found[1].parsed.contract is not None:
                contract = found[1].parsed.contract
                part = self._bound_at_basis(binding["obligation"]) if binding.get("obligation") else None
                if part is not None and part.share is not None:
                    # A part's contract is the item's restricted mechanically to its share (§13.7).
                    _, _, obligations, scope = part.share
                    contract = replace(contract, write_scope=tuple(scope),
                                       obligations=tuple(o for o in contract.obligations if o.id in obligations))
                return contract, found[1].parsed, ""
            return None, None, f"no contract at item revision {named['unit']}@{named['rev']}"
        if self.record['schema'] == 2 and not self.transformation:
            bound = self.bound
            if bound is not None and bound.kind in ('REVALIDATE', 'REQUALIFY'):
                original = bound.target.get('record')
                if original in self.s.records:
                    source = self.s.record(original)
                    source_binding = source.get('binding') or {}
                    if source_binding:
                        # C §13.6 applies also to blocked/records-only returns.
                        # I3's original item resolver preserves R1 tightening and
                        # partition restrictions at the new issue position.
                        item = source_binding.get('item') or {}
                        if 'unit' in item and bound.kind == 'REVALIDATE':
                            return self._reattestation_contract((bound.params or {}).get('for', ''))
                        return Conformance(self.w, original).contract
        if self.transformation:
            from .reattest import reattests

            found = reattests(self.s, self.record)
            if found is not None:
                return self._reattestation_contract(found[2])
            bound = self.bound
            if bound is None or bound.kind not in PRINCIPAL_KINDS:
                return None, None, "a result submitting a candidate names its item's contract revision in its binding"
            if bound.plan is None:
                # N2's human fallback: a coordination with no plan resolves no plan, so its candidate is refused
                # AUTH_WRITE_SCOPE and the coordination stays with its disclosed fallback (gate-lift plan R118; I12)
                return None, None, "a coordination with no plan resolves no contract for its candidate"
            # §13.6's system contract for a principal's candidate (gate-lift plan R118; the integration design I12):
            # write scope the plan's units, the bound obligation's plan subject (for an event-keyed coordination,
            # R91's admission plan, read at the envelope's issue), resolved by ``writescope.scope_on`` on both sides
            budget = self.s.policy.flow("budget")
            memory_state = self.memory_state if self.human_carrier is None else self.s
            slots = system_slots(self.w, bound, memory_state)
            return Contract("NOT_APPLIES", budget, (bound.plan,), (), (), (), (), (), (), (), slots, ()), None, ""
        bound = self.bound
        if bound is None:
            return None, None, "the result names no contract and no derived obligation"
        budget = self.s.policy.flow("budget")
        slots = system_slots(self.w, bound, self.memory_state)  # memory owed as decided where it is evaluated
        return Contract("NOT_APPLIES", budget, (), (), (), (), (), (), (), (), slots, ()), None, ""

    def _bound_at_basis(self, obligation: str) -> Any:
        """The item or part obligation the binding names, as derived at the task's basis (§14.1; §13.7: "each
        part's task is bound to its own part obligation"): at the stored envelope's issue position, the position R41's
        owner reads (``context.py``), so a later re-partition or item revision never widens a part's contract to the
        item's (gate-lift plan L9b, C9-G6). With no stored envelope, the obligation derived here, a part a
        re-partition replaced included."""

        k = self.issued_at
        if k is None:
            return self.w.items.holder(obligation)
        from .workflow import Workflow

        found = Workflow.historical(self.s.h, k).items.of(obligation)
        return found if found is not None else self.w.items.holder(obligation)  # never wider than before (L9b N5)

    @cached_property
    def human_carrier(self) -> HumanCarrier | None:
        return carrier_for_record(self.s, self.rid)

    @cached_property
    def bound(self) -> Any:
        """The obligation the result is bound to, resolved for its system contract: at this head
        (``binding_index``), else at the verified envelope's issue position by historical view. Frame evidence
        routes disappear when their answer is admitted (R57, R58), and an event-keyed coordination is outside the
        index (gate-lift plan R91, Codex K3): the task still owes the system contract it was issued under (§14.1:
        conformance is a function of the contract at the task's basis; L5's re-check M2). A reader needing only
        what every system contract shares reads ``system_result`` instead (N1's cost). A verified direct human
        carrier (SD-189) uses its exact held predecessor's obligation."""

        if self.human_carrier is not None:
            return self.human_carrier.obligation
        obligation = (self.record.get("binding") or {}).get("obligation", "")
        bound = self.w.binding_index().get(obligation)
        if bound is None:
            bound = issued_obligation(self.s.h, obligation, self.issued_at, self.record["frame"])
        return bound

    @cached_property
    def principal_plan(self) -> str | None:
        """The plan whose units a principal's candidate may write (gate-lift plan R118): the bound ``COORDINATE`` or
        ``CONTRACT`` obligation's plan, for a candidate-submitting result that is no re-attestation; else None."""

        contract, item, _ = self.contract
        if contract is None or item is not None or not self.transformation or not contract.write_scope:
            return None
        return contract.write_scope[0]

    def _reattestation_contract(self, item_obligation: str) -> tuple[Contract | None, Item | None, str]:
        """A re-attestation's contract (the integration design I3; C20, SD-166): the original task's item contract at
        its current revision at the ``REVALIDATE`` envelope's ``issued_at_position``, resolved historically there, bound
        only once a current plan acceptance covers it (SD-52), and restricted to the part's share (§13.7)."""

        from .workflow import Workflow

        k = self.issued_at
        if k is None:
            return None, None, "a re-attestation names no envelope issue position to resolve its contract at"
        there = Workflow.historical(self.s.h, k)
        item = there.items.of(item_obligation)
        if item is None or item.item.contract is None:
            return None, None, "the re-attested item obligation is not derived at the REVALIDATE envelope's issue"
        if not there.issuable(item.unit):
            return None, None, "no current plan acceptance covered the item's revision at the REVALIDATE envelope's issue"
        contract = item.item.contract
        if item.share is not None:
            _, _, obligations, scope = item.share
            contract = replace(contract, write_scope=tuple(scope),
                               obligations=tuple(o for o in contract.obligations if o.id in obligations))
        return contract, item.item, ""

    @property
    def has_candidate(self) -> bool:
        return self.frame is not None

    @property
    def base_tree(self) -> Any:
        return self.base_view.tree if self.base_view is not None else None

    @property
    def candidate_tree(self) -> Any:
        return self.candidate_view.tree if self.candidate_view is not None else None

    @property
    def base_view(self) -> TreeView | None:
        """``tree(B)`` under the frame's structure, as ``candidate_view`` is: both sides of a base-to-candidate
        comparison read one structure (review 2280eae)."""

        return self.frame.base_view if self.frame is not None else None

    @cached_property
    def candidate_view(self) -> TreeView | None:
        return self.frame.candidate_view if self.frame is not None else None

    @property
    def head_view(self) -> TreeView | None:
        """``T_n`` under ``Σ_n``: the write-set templates' head side (§1.2, reading F17)."""

        return self.frame.head_view if self.frame is not None else None

    @property
    def merged_view(self) -> TreeView | None:
        """``M_n(X)`` under ``Σ_n ⊕ Δ_Σ(X)``: the write-set templates' merged side."""

        return self.frame.view if self.frame is not None else None

    @property
    def writes(self) -> dict[str, frozenset[str]]:
        """The frame's one write set (§1.2)."""

        return self.frame.write_set if self.frame is not None else {}

    @cached_property
    def slots(self) -> dict[str, Any]:
        return dict((self.record.get("fields") or {}).get("slots") or {})

    # -- the hits ---------------------------------------------------------------------------------

    @cached_property
    def hits(self) -> tuple[Hit, ...]:
        contract, item, problem = self.contract
        if contract is None:
            return (Hit(WHOLE, "OBLIGATION.slots_filled", INCOMPLETE, problem),)
        hits: list[Hit] = []
        faithfulness_checks: list[tuple[str, Check]] = []
        if self.transformation and (self.frame is None or not self.frame.exists):
            # §14.1: conformance is evaluated in the candidate's frame; with none, nothing about it holds (B4)
            hits.append(Hit(WHOLE, "BOUNDARY.write_scope", INCOMPLETE, "the candidate's frame does not exist"))
            hits.extend(self._evaluate(WHOLE, Check(RESULT_LEVEL[0]), contract, item))
            return tuple(sorted(set(hits)))
        if self.has_candidate:
            for template in CANDIDATE_LEVEL:
                hits.extend(self._evaluate(WHOLE, Check(template), contract, item))
            if self._writes_tests(contract):
                for template in TEST_LEVEL:
                    hits.extend(self._evaluate(WHOLE, Check(template), contract, item))
            for artifact in contract.artifacts:
                hits.extend(self._evaluate(WHOLE, Check("OBLIGATION.required_artifact", (("artifact", artifact),)), contract, item))
            for spec in contract.evidence:
                hits.extend(self._evaluate(WHOLE, Check("OBLIGATION.required_evidence", (("spec", spec),)), contract, item))
        for ob in contract.obligations:
            if ob.verifier == REVIEW:
                pass
            elif isinstance(ob.verifier, EvidenceVerifier):
                hits.extend(self._evaluate(ob.id, Check("OBLIGATION.required_evidence", (("spec", ob.verifier.spec),)),
                                           contract, item))
            else:
                if ob.verifier.template in RESULT_LEVEL[1:]:
                    faithfulness_checks.append((ob.id, ob.verifier))
                else:
                    hits.extend(self._evaluate(ob.id, ob.verifier, contract, item))
            for check in ob.secondary:
                if check.template in RESULT_LEVEL[1:]:
                    faithfulness_checks.append((ob.id, check))
                else:
                    hits.extend(self._evaluate(ob.id, check, contract, item))
        for template in RESULT_LEVEL[:1]:
            hits.extend(self._evaluate(WHOLE, Check(template), contract, item))
        if self.memory_checked:
            for template in MEMORY_LEVEL:
                hits.extend(self._evaluate(WHOLE, Check(template), contract, item))
        faithful = self._faithfulness(hits, contract, item)
        hits.extend(faithful)
        for obligation, check in faithfulness_checks:
            hits.extend(replace(h, obligation=obligation) for h in faithful if h.template == check.template)
        if self.has_candidate:
            for template in SIGNALS:
                hits.extend(self._evaluate(WHOLE, Check(template), contract, item))
        return tuple(sorted(set(hits)))

    @cached_property
    def result_only(self) -> tuple[Hit, ...]:
        """Catalogue §8.3 step 7's ``HARD`` templates that read only the result and its contract, evaluated at
        admission (Phase F reading F30): ``slots_filled``; ``outcome_consistent``, whose "unmet" counts only what
        those decide (required evidence is met only after a runner runs, §11.5 (1)); and ``citations_support``.
        The full templates still run in ``hits``, which a claimed discharge reads."""

        contract, item, problem = self.contract
        if contract is None:
            return (Hit(WHOLE, "OBLIGATION.slots_filled", INCOMPLETE, problem),)
        hits = list(self._evaluate(WHOLE, Check(RESULT_LEVEL[0]), contract, item))
        if self.record["outcome"] == "COMPLETE" and any(h.cls == INCOMPLETE for h in hits):
            hits.append(Hit(WHOLE, "FAITHFULNESS.outcome_consistent", DISCREPANCY, "COMPLETE with an unmet obligation"))
        else:
            hits.append(Hit(WHOLE, "FAITHFULNESS.outcome_consistent", CLEAN, ""))
        hits += self._citations()
        return tuple(sorted(set(hits)))

    def _writes_tests(self, contract: Contract) -> bool:
        """The item's write scope holds a D4 or evidence-specification unit (§13.3)."""

        if self.candidate_view is None:
            return False
        scope, _ = resolve(self.candidate_view, contract.write_scope)
        from .plans import units_in

        kinds = {self.candidate_view.structure.kind(u) for u in units_in(self.candidate_view, scope)}
        return bool(kinds & {"D4", "EVIDENCE_SPEC"})

    @cached_property
    def classes(self) -> frozenset[str]:
        found = {h.cls for h in self.hits if h.cls != CLEAN}
        return frozenset(found) if found & FAILING else frozenset(found | {CLEAN})

    @property
    def clean(self) -> bool:
        return not (self.classes & FAILING)

    def view(self) -> dict[str, list[dict[str, Any]]]:
        """Per obligation: template results with classes and findings and the observations used (§14.6)."""

        out: dict[str, list[dict[str, Any]]] = {}
        for hit in self.hits:
            out.setdefault(hit.obligation, []).append(
                {"template": hit.template, "class": hit.cls, "finding": hit.finding, "observations": list(hit.observations)})
        return out

    # -- evaluation of one template ----------------------------------------------------------------

    def _evaluate(self, obligation: str, check: Check, contract: Contract, item: Item | None) -> list[Hit]:
        template = check.template
        params = dict(check.params)
        spec = TEMPLATES.get(template)
        failing = SIGNAL if spec is not None and spec.force == HEURISTIC else FAMILY_CLASS.get(template.split(".")[0], INCOMPLETE)
        if template in RESULT_LEVEL[1:]:
            return [replace(h, obligation=obligation) for h in self.hits
                    if h.obligation == WHOLE and h.template == template]
        if template == "OBLIGATION.evidence_basis_fields":
            return self._evidence_basis_fields(obligation, contract)
        if template in RUNNER:
            return [self._observed(obligation, template, failing, params)]
        method = getattr(self, "_t_" + template.replace(".", "_").lower(), None)
        if method is None:
            observed = self._observation(obligation, template, params)
            if observed is not None:
                return [self._observed(obligation, template, failing, params)]
            if spec is not None and spec.force == HEURISTIC:
                return []  # a signal this derivation does not compute raises nothing
            return [Hit(obligation, template, INCOMPLETE, "not evaluated by this derivation and not observed by a runner",
                        waits=True)]
        try:
            findings = method(params, contract, item)
        except (AttributeError, LookupError, OverflowError, RecursionError, TypeError, ValueError):
            unusable = _unusable(params)  # what a value of the wrong kind raises; Git, memory and disk raise other things
            if not unusable:
                raise  # nothing the plan wrote
            findings = [f"{template} cannot use the plan's {', '.join(unusable)}"]
        if not findings:
            return [Hit(obligation, template, CLEAN, "")]
        out = []
        for found in findings:
            text, units = (found, ()) if isinstance(found, str) else found
            out.append(Hit(obligation, template, failing, text, (), tuple(sorted(units)), waits=isinstance(found, Waiting)))
        return out

    def _current(self, rid: str) -> int:
        """Currency of a record, in the candidate's frame when it declares that frame (§11.5)."""

        if self.transformation and in_enactment_frame(self.s, self.s.record(rid)["frame"], self.transformation) \
                and integrating_position(self.s, self.transformation) is None:
            # once integrated, the enactment's records are current in the admitted state (catalogue §7.3)
            framed = self.w._frame_support(self.transformation)
            return framed.current(rid) if framed is not None else F
        return self.d.current(rid)

    def _observations(self, obligation: str, template: str, params: dict | None = None) -> list[str]:
        """The current observations of the check on the exact candidate: its obligation, template and parameters
        (SD-79; gate-lift R22: two parameter sets of one template are two checks)."""

        named = params_key(params)
        return [rid for rid in self.s.of_kind("CHECK_EXECUTION")
                if (self.s.record(rid)["target"].get("obligation"),
                    self.s.record(rid)["fields"].get("template")) == (obligation, template)
                and self._observation_destination(rid, self.s.record(rid)["target"].get("candidate"))
                and params_key(self.s.record(rid)["fields"].get("params")) == named
                and self._current(rid) > F]

    def _observation_destination(self, rid: str, candidate: str | None) -> bool:
        """R67's destinations only; applicability is separately decided by ``_current``.

        C remains eligible, or the declared frame's branch commit at an admitted head between X's submission
        and this observation. A first X' declaration is already available through ``transformation_of``.
        """

        if candidate is None:
            return False
        declared = self.s.record(rid)["frame"]
        if isinstance(declared, dict) and not in_enactment_frame(self.s, declared, self.transformation):
            return False
        if candidate == self.record["target"].get("candidate"):
            return True
        if not self.transformation or not isinstance(declared, dict):
            return False
        from .icommit import icommit_spec

        x = transformation_of(self.s, self.transformation)
        submitted = self.w.submitting_result(self.transformation)
        if x is None or submitted is None:
            return False
        named = declared.get("transformation")
        for k in range(self.s.position_of(submitted), self.s.position_of(rid) + 1):
            spec = icommit_spec(x, self.s.h.head(k), self.s.h.trees, self.s.h.manifest_path, self.s.h.ledger_id)
            if spec is None or spec.commit != candidate:
                continue
            if not spec.rebase and named == x.id:
                return True
            if spec.rebase:
                y = transformation_of(self.s, named)
                if y is not None and y.rebases == x.id and y.base == self.s.h.head(k) and y.candidate == spec.commit \
                        and y.adopts == x.adopts:
                    return True
        return False

    def _observation(self, obligation: str, template: str, params: dict | None = None) -> str | None:
        found = self._observations(obligation, template, params)
        return found[-1] if found else None

    def _observed(self, obligation: str, template: str, failing: str, params: dict | None = None) -> Hit:
        """Any current failing observation of the check on the exact candidate fails it; a re-run that passes
        does not hide an earlier failure (B9). A HARD template never yields SIGNAL (§14.2)."""

        found = self._observations(obligation, template, params)
        if not found:
            return Hit(obligation, template, INCOMPLETE, "a required execution is missing for the exact candidate",
                       waits=True)
        hard = TEMPLATES.get(template) is None or TEMPLATES[template].force != HEURISTIC
        outcomes = {self.s.record(r)["outcome"] for r in found}
        if "VIOLATION" in outcomes:
            return Hit(obligation, template, failing, "the runner reported a failure", tuple(found))
        if "SIGNAL" in outcomes:
            if hard:
                return Hit(obligation, template, INCOMPLETE, "a HARD check reported only a signal", tuple(found))
            return Hit(obligation, template, SIGNAL, "the runner reported a signal", tuple(found))
        return Hit(obligation, template, CLEAN, "", tuple(found))

    # -- BOUNDARY and the evidence-specification boundary -------------------------------------------

    def _kinds(self) -> dict[str, str | None]:
        out = {}
        for unit in self.writes:
            view = self.merged_view if self.merged_view and unit in self.merged_view.structure.units else self.head_view
            out[unit] = view.structure.kind(unit) if view is not None else None
        return out

    def outside_scope(self, contract: Contract) -> list[str]:  # noqa: D401 - units of the write set
        """Units in the write set whose bytes lie outside the write scope: the detected boundary breaches, read
        from the frame's one write-scope owner (``writescope``)."""

        return writescope.outside_scope(self.frame, contract.write_scope, self.principal_plan)

    def owners(self, path: str) -> tuple[str, ...]:
        """The units whose region lies in ``path``, in the merged tree or else the head; ``<path>`` when none."""

        return writescope.owners(self.frame, path)

    def uncovered_outside(self, contract: Contract) -> list[str]:
        return writescope.uncovered_outside(self.frame, contract.write_scope, self.s.h.manifest_path)

    def _t_boundary_write_scope(self, params: dict, contract: Contract, item: Item | None) -> list[Any]:
        findings: list[Any] = [(f"{u} changed outside the write scope", (u,)) for u in self.outside_scope(contract)]
        findings += [(f"{p} (owned by no unit) changed outside the write scope", (f"<{p}>",)) for p in self.uncovered_outside(contract)]
        kind, authority = (item.kind, item.authority) if item is not None else (None, None)
        findings += [(why, (u,)) for u, _, why in domain_violations(kind, authority, self._kinds(),
                                                                    contract.evidence_specs)]
        return findings

    def _t_boundary_protected_surfaces(self, params: dict, contract: Contract, item: Item | None) -> list[Any]:
        """Any touch of a protected surface (§25.3), by changed path as well as by unit (B8): the frame's one
        owner (``writescope``)."""

        return list(writescope.protected_touched(self.frame, self.s.policy, self.s.h.policy_path))

    def _t_boundary_generated_untouched(self, params: dict, contract: Contract, item: Item | None) -> list[Any]:
        return [(f"{u} is GENERATED and was edited by hand", (u,)) for u, k in sorted(self._kinds().items()) if k == "GENERATED"]

    def _t_test_integrity_evidence_specs_untouched(self, params: dict, contract: Contract, item: Item | None) -> list[Any]:
        return [(f"evidence specification {u} changed but is not named in evidence_specs", (u,))
                for u, k in sorted(self._kinds().items()) if k == "EVIDENCE_SPEC" and u not in contract.evidence_specs]

    # -- OBLIGATION ------------------------------------------------------------------------------

    # -- memory occasions and slots (Manual §16.11 (b), (c), (h); gate-lift L2b) ----------------------------------

    @cached_property
    def detected(self) -> bool:
        """The candidate carries a detected revert or restoration (S-10 item 2's predicate, in this frame)."""

        frame = self.frame
        return frame is not None and bool(frame.reverted or frame.restored)

    @cached_property
    def occasions(self) -> dict[str, str]:
        """The memory occasions the result answers (§16.11 (b)): for an item's result, its contract's and write
        scope's at the task's basis together with one detected only on its candidate ("triggers the slots at
        conformance", §16.11 (c)); for a coordination task's result, the recurrence occasion of its decision."""

        from .items import recurrence_occasion, tag_match
        from .plans import ASSESSMENT, RECURRENCE, occasions, units_in

        contract, item, _ = self.contract
        if contract is None:
            return {}
        if item is not None:
            s = self.memory_state
            atoms, _ = resolve(s.view, contract.write_scope)
            return occasions(item, units_in(s.view, atoms), s.policy.pem_mature, detected=self.detected,
                             tag_match=tag_match(s, item))
        bound = self.w.binding_index().get((self.record.get("binding") or {}).get("obligation", ""))
        return {RECURRENCE: ASSESSMENT} if bound is not None and recurrence_occasion(bound) else {}

    @cached_property
    def memory_state(self) -> Any:
        """The state whose PEM facts an item result's occasions and memory slots read (§14.1; S-10 item 8: "evaluated
        with the PEM facts of the state the result is evaluated in"): its evaluated state (``evaluated``), so an
        integrated or records-only result's owed slots, like its templates, are fixed as decided and a later memory
        advance (a new tag match, a moved or deleted PEM root) reopens nothing; whether memory is owed at all is read
        there too (``memory_owed(memory_state)``). This state where the reader is unpinned here (C3): nothing is
        owed then, and no frame is built for it, so an unpinned ledger derives as before."""

        from .pem import pinned

        if not pinned(self.s):
            return self.s
        evaluated = self.evaluated
        return evaluated.s if evaluated is not None else self.s

    @cached_property
    def memory_slots(self) -> frozenset[str]:
        """The memory slots this result owes (§16.11 (c), (h); S-10 items 7, 10): an item's result owes them per its
        occasions and closeout class, and ``historical_applicability`` also when its own ``pem_activation`` answer
        activates (A10 §7 #2); a coordination task's owes ``pem_activation`` through its system contract
        (``system_slots``) and the HAS when it activates. None where the reader is unpinned or no PEM root is
        named (C3, S-10 §O-9)."""

        from .items import memory_owed
        from .plans import HISTORICAL_APPLICABILITY, PEM_ACTIVATION, activates, closeout_owed, memory_slots

        contract, item, _ = self.contract
        if contract is None:
            return frozenset()
        answered = activates(self.slots.get(PEM_ACTIVATION))
        if item is not None:
            return memory_slots(self.occasions, owed=memory_owed(self.memory_state), activates=answered,
                                closeout=closeout_owed(item, self.detected))
        return frozenset({HISTORICAL_APPLICABILITY}) if PEM_ACTIVATION in contract.slots and answered else frozenset()

    def _t_obligation_slots_filled(self, params: dict, contract: Contract, item: Item | None) -> list[str]:
        required = set(contract.slots) | (set(required_slots(item)) if item is not None else set()) | self.memory_slots
        if self.record['schema'] == 2:
            required.add('missing_records')
        else:
            required.discard('missing_records')  # READ: old results are never retroactively incomplete.
        findings = [f"required slot {name} is empty or missing" for name in sorted(required)
                    if not _filled(name, self.slots.get(name))]
        if self.human_carrier is not None:
            findings += [f"memory slot {name} is outside the human coordination contract"
                         for name in sorted(MEMORY_SLOTS & self.slots.keys())]
        return findings

    # -- the memory templates 1-4 (catalogue §14.3; Manual §16.11 (c), (f), (g); S-10 items 5, 8; gate-lift L2e) -------

    @cached_property
    def memory_checked(self) -> bool:
        """The memory templates run: the reader is pinned and names a PEM root (C3; S-10 §O-9), and the result owes a
        memory slot or carries one. Work that neither owes nor carries one gets no memory hit at all (A10 §7 #13)."""

        from .items import memory_owed

        return self.human_carrier is None and memory_owed(self.memory_state) \
            and bool(self.memory_slots or MEMORY_SLOTS & set(self.slots))

    @cached_property
    def position(self) -> int:
        return self.s.position_of(self.rid)

    @cached_property
    def at_admission(self) -> "Conformance":
        """This result evaluated in its admission state (SD-152): for a result with a candidate, ``X``'s frame at the
        result's position; for one without, its evaluated state already is that state."""

        if not self.has_candidate or self.frame.n == self.position:  # type: ignore[union-attr]
            return self
        there = Conformance(self.w, self.rid)
        there.__dict__["evaluated"] = _frame_support(self.s, self.position, self.transformation)  # type: ignore[arg-type]
        return there

    def _unmet_at_admission(self, template: str) -> bool:
        """SD-152 (Q-L7 (a)): a memory template's ``INCOMPLETE`` counts in ``outcome_consistent`` only if the template
        also yields ``INCOMPLETE`` in the result's admission state. One arising only from a later state change (a
        later publication staling the HAS, the reader recovering) takes its own class's route (§16.11 (f)), as F30
        narrows "unmet" at admission to what the result and its contract decide."""

        there = self.at_admission
        contract, item, _ = there.contract
        if contract is None or not there.memory_checked:
            return False
        return any(h.cls == INCOMPLETE for h in there._evaluate(WHOLE, Check(template), contract, item))

    @cached_property
    def evaluated(self) -> Any:
        """The derived state whose PEM facts the memory templates read (§14.1; §16.11 (f), (g)): for a result with a
        candidate, the candidate's frame where its checks read it (``frame_of``: at the head while unintegrated; once
        integrated, at the head its integration merged onto, so the integrated verdict stands as decided and a later
        memory advance reopens nothing, "historical integrated freshness"); for a result without a candidate, the
        admitted head at its admission (by historical view, so never re-evaluated later). None when the frame does not
        exist."""

        if self.has_candidate:
            return _frame_support(self.s, self.frame.n, self.transformation)  # type: ignore[union-attr, arg-type]
        return _admitted_support(self.s, self.d, self.position)

    @cached_property
    def issued_at(self) -> int | None:
        """The issue position of the task's envelope (R17): the stored binding object ``binding.envelope`` names, as
        Admission verified it (``authenticate.py``), read from the ledger's objects alone. None when the result names
        no stored envelope or its position is not before the result's (fails closed)."""

        return envelope_position(self.s.h, self.record, self.position)

    @cached_property
    def basis(self) -> Any:
        """The state the HAS was made in (S-10 item 5: "the result's basis state, re-derived by historical view, so
        nothing is stored"): the task's issue position, in the candidate's frame there where the result carries one
        (so the candidate's own memory change is its basis's overlay, never a change since). None when unknown."""

        k = self.issued_at
        if k is None:
            return None
        if self.has_candidate:
            return _frame_support(self.s, k, self.transformation)  # type: ignore[arg-type]
        return _admitted_support(self.s, self.d, k)

    @cached_property
    def recorded(self) -> tuple[tuple[str, ...], int] | None:
        """(candidate ids, omitted count) the recorded brief listed (§16.4, §16.11 (c); S-10 item 8; R17): the brief of
        the task's obligation in the admitted state at its envelope's issue position, by historical view, never a set
        recomputed in the evaluated state. Empty where that brief carried no candidate (no occasion fired, or the
        reader was ``UNREADABLE``). None when unknown: no stored envelope, or the obligation not derived there."""

        from .workflow import Workflow

        k = self.issued_at
        obligation = (self.record.get("binding") or {}).get("obligation")
        if k is None or not isinstance(obligation, str):
            return None
        w = self.w if k == self.s.n and self.s.frame is None else Workflow.historical(self.s.h, k)
        o = w.binding_index().get(obligation)
        if o is None and self.transformation:
            # a re-attestation's REVALIDATE(x), which the binding index does not list (Astra's W6)
            o = next((c for c in w.obligations if c.id == obligation and w.result_revalidation(c)), None)
        if o is None:
            return None
        mb = w.briefing.memory(o)
        if mb is None or mb.candidates is None:
            return (), 0
        return mb.candidates.ids, mb.candidates.omitted

    @property
    def has(self) -> dict[str, Any] | None:
        """The typed HAS this result carries (S-10 item 7), or None (empty, ``NONE`` or ill-formed)."""

        value = self.slots.get("historical_applicability")
        return value if isinstance(value, dict) and "dispositions" in value and slot_value_ok(
            "historical_applicability", value) else None

    def candidates_now(self) -> tuple[str, ...]:
        """"Every entry that would now be a candidate of the task" (§16.11 (f)): (d)'s set in the evaluated state for
        the task's contract, read against its item's declared governing units, as its brief reads them (§16.3 (3))."""

        from .pem import Bindings

        contract, item, _ = self.contract
        found = Bindings.of(self.evaluated).candidates(
            contract.memory_bind if contract is not None else (), contract.memory_terms if contract is not None else (),
            {u for u, _ in item.governing} if item is not None else set())
        return found.ids if found is not None else ()

    def _t_obligation_pem_occasions_answered(self, params: dict, contract: Contract, item: Item | None) -> list[str]:
        """Template 1: one answer per fired assessment occasion, the candidate-only ones (revert, restoration) included
        since they are detected here (``occasions``); an empty slot is ``slots_filled``'s, a ``NONE`` template 4's."""

        from .plans import ASSESSMENT, PEM_ACTIVATION

        value = self.slots.get(PEM_ACTIVATION)
        if PEM_ACTIVATION not in self.memory_slots or not isinstance(value, list):
            return []
        fired = sorted(k for k, effect in self.occasions.items() if effect == ASSESSMENT)
        answered = sorted(e["occasion"] for e in value if isinstance(e, dict))
        if answered == fired:
            return []
        out = [f"fired occasion {k} has no answer" for k in fired if k not in answered]
        out += [f"occasion {k} answered {answered.count(k)} times" for k in sorted(set(answered))
                if answered.count(k) > 1]
        out += [f"occasion {k} did not fire" for k in sorted(set(answered)) if k not in fired]
        return out

    def _t_obligation_has_coverage_basis(self, params: dict, contract: Contract, item: Item | None) -> list[str]:
        """Template 2: the HAS dispositions every candidate the recorded brief listed (never a recomputed set), says
        whether the search was widened when that brief showed a truncation (S-10 item 7), and its ``accepted_pem`` and
        overlay identity are those of the state it was made in (``basis``); ``accepted_project_state`` is present (the
        slot's schema; S-10 §O-10)."""

        has = self.has
        if has is None:
            return []
        recorded = self.recorded
        if recorded is None:
            return ["the recorded brief is unknown (no stored envelope, or its obligation was not derived at issue): "
                    "coverage cannot be established (R17)"]
        listed, omitted = recorded
        rows = {d["id"] for d in has["dispositions"]}
        out = [f"listed candidate {e} has no disposition" for e in listed if e not in rows]
        if omitted and "widened_search" not in has:
            out.append("the recorded brief showed a truncation: widened_search is required")
        basis = self.basis
        facts = basis.s.pem.facts if basis is not None else None
        if facts is None:
            out.append("the state the HAS was made in is unknown or derives no PEM fact: its basis cannot match")
            return out
        given = has["pem_basis"]
        if given["accepted_pem"] != facts.publication:
            out.append(f"accepted_pem is not the accepted publication of the state the HAS was made in "
                       f"({facts.publication or 'none'})")
        if given["candidate_overlay_semantic_candidate"] != (facts.overlay or "NONE"):
            out.append(f"the overlay identity is not that of the state the HAS was made in ({facts.overlay or 'NONE'})")
        return out

    def _t_obligation_has_fresh(self, params: dict, contract: Contract, item: Item | None) -> list[str]:
        """Template 3 (S-10 item 5): fresh iff the reader is ``READABLE`` in the evaluated state and every dispositioned
        entry and every current candidate has there the dependency identity it had in the HAS's basis state; an entry
        absent from the basis (new since) is not."""

        blocked, changes = self._has_freshness
        return [blocked] if blocked is not None else changes

    @cached_property
    def _has_freshness(self) -> tuple[str | None, list[str]]:
        """(why freshness cannot be established, the entries new or changed since the HAS's basis)."""

        from .pem import Bindings

        has = self.has
        if has is None:
            return None, []
        evaluated = self.evaluated
        facts = evaluated.s.pem.facts if evaluated is not None else None
        if facts is None or not facts.readable:
            reader = f"UNREADABLE ({facts.cause})" if facts is not None else "not derived"
            return f"the reader is {reader} in the evaluated state: freshness cannot be established (§16.11 (g))", []
        basis = self.basis
        then = Bindings.of(basis).dependencies if basis is not None else None
        if then is None:
            return "the HAS's basis state is unknown or unreadable: freshness cannot be established", []
        now = Bindings.of(evaluated).dependencies or {}
        needed = sorted({d["id"] for d in has["dispositions"]} | set(self.candidates_now()))
        return None, [f"{e}: new since the HAS's basis" if e not in then
                      else f"{e}: its dependency identity changed since the HAS's basis"
                      for e in needed if e not in then or now.get(e) != then[e]]

    @property
    def has_restorable(self) -> bool:
        """The HAS went stale (§16.11 (f)) in a way a re-attestation with a fresh HAS restores: the reader readable and
        the basis known, and some entry new or changed since (the design I3's "the HAS went stale"; Astra's W5). An
        unreadable reader is the memory wait's, never this route's (§16.11 (g))."""

        blocked, changes = self._has_freshness
        return blocked is None and bool(changes)

    def _t_obligation_pem_unavailable_reason(self, params: dict, contract: Contract, item: Item | None) -> list[str]:
        """Template 4: a memory slot is ``NONE``/``PEM_UNAVAILABLE`` only while the reader is ``UNREADABLE`` in the
        evaluated state: the claim corroborated by derivation, never by assertion (§16.11 (g))."""

        named = sorted(slot for slot in MEMORY_SLOTS if unavailable(self.slots.get(slot)))
        evaluated = self.evaluated
        facts = evaluated.s.pem.facts if evaluated is not None else None
        if not named or (facts is not None and not facts.readable):
            return []
        return [f"{slot} is NONE with PEM_UNAVAILABLE while the reader is not UNREADABLE in the evaluated state"
                for slot in named]

    def unresolved_identifiers(self) -> list[str]:
        """Every identifier a typed general slot names that resolves to nothing it may name (SD-153: narrative only
        by content reference; L3's re-checks RB1, B1, B2). Each identifier must name a real thing:
        - a deviation's ``unit``: a unit of the head's or the frame's structure; ``<T>``, a template of the families
          conformance reports a breach of by name (``BOUNDARY``, ``TEST_INTEGRITY``); ``<p>``, a path the candidate
          changes that no unit owns, or any marker those templates emit for it (a frozen symbol with no home);
        - a claim's ``unit``: an expression in the analyzer's UCUM subset;
        - a finding's ``units``: units of that structure, or of the frame of the ``X`` a review obligation judges; its
          ``obligation``: an obligation an item contract at the head declares, or any digest (no text);
        - a revision assessment's ``subject``: a unit of that structure.
        Digests, integers and closed enumerations carry no text. Admission refuses the result ``REF_TARGET``."""

        from ssds.ledger.read import is_digest

        frames = [self.frame] + [self._judged_frame()]
        views = [self.s.view] + [v for f in frames if f is not None and f.exists for v in (f.view, f.head_view)]
        units = set().union(*(set(v.structure.units) for v in views))
        out = []
        deviations = self.slots.get("deviations")
        for d in deviations if isinstance(deviations, list) else []:
            unit = d.get("unit") if isinstance(d, dict) else None
            if not isinstance(unit, str) or unit in units:
                continue
            inner = unit[1:-1] if unit.startswith("<") and unit.endswith(">") else None
            if inner is not None and inner in TEMPLATES and inner.split(".")[0] in ("BOUNDARY", "TEST_INTEGRITY"):
                continue
            if inner is not None and inner in self.changed_files and self.owners(inner) == (unit,):
                continue
            if inner is not None and unit in self._detected_markers():
                continue  # a marker the boundary templates emit, a frozen symbol with no home included
            out.append(f"deviation {unit[:40]!r} names no unit, breach template or unowned changed path")
        claims = self.slots.get("claims")
        for claim in claims if isinstance(claims, list) else []:
            if isinstance(claim, dict) and "unit" in claim and py.dimension(str(claim["unit"])) is None:
                out.append(f"claim unit {str(claim['unit'])[:40]!r} is outside the analyzer's UCUM subset")
        declared = None
        for name in ("findings", "delegate_returns"):
            entries = self.slots.get(name)
            for e in entries if isinstance(entries, list) else []:
                if not isinstance(e, dict):
                    continue
                out += [f"{name} unit {u[:40]!r} names no unit" for u in e.get("units") or [] if u not in units]
                ob = e.get("obligation")
                if ob is not None and not is_digest(ob):
                    if declared is None:
                        declared = {o.id for i in self.w.items.all if i.item.contract is not None
                                    for o in i.item.contract.obligations}
                if ob is not None and not is_digest(ob) and ob not in declared:
                    out.append(f"{name} obligation {str(ob)[:40]!r} names no declared obligation")
        assessments = self.slots.get("revision_assessments")
        for e in assessments if isinstance(assessments, list) else []:
            if isinstance(e, dict) and e.get("subject") not in units:
                out.append(f"revision assessment subject {str(e.get('subject'))[:40]!r} names no unit")
        return out

    def _judged_frame(self) -> Any:
        """The frame of the ``X`` the result's bound obligation judges (a reviewer's ``REVIEW(X)``): the units its
        findings name may be ones that candidate creates (L3's third re-check B1)."""

        bound = self.w.binding_index().get((self.record.get("binding") or {}).get("obligation", ""))
        x = bound.target.get("transformation") if bound is not None and isinstance(bound.target, dict) else None
        result = self.w.current_result(x) if x else None  # R46
        return self.w.conformance(result).frame if result is not None and result != self.rid else None

    def _detected_markers(self) -> set[str]:
        """The ``<…>`` markers the boundary and test-integrity templates emit for this result, which
        ``deviations_declared`` requires declared (a frozen symbol with no home, an unowned path; L3's third
        re-check B2)."""

        return {u for h in self.hits if h.cls == VIOLATION and h.template.split(".")[0] in ("BOUNDARY", "TEST_INTEGRITY")
                for u in h.units if u.startswith("<")}

    def _t_obligation_memory_uncertainty_disposition(self, params: dict, contract: Contract, item: Item | None) -> list[str]:
        """Template 5 (S-10 item 8) is Admission's check of each passing review of ``X`` (``admission.legality``;
        gate-lift R28), never a contract's: as a contract check it finds nothing here, and no runner observes it."""

        return []

    # -- route 1 or 2 and the stated uncertainty (§16.11 (g); S-10 items 8, 9; gate-lift L2e) ------------------------

    @cached_property
    def route(self) -> int:
        """S-10 item 8's route predicate: 1 iff the result carries a candidate (``REVIEW(X)`` judges its work) and its
        request carries no passing judgment or principal decision of its task ((g)(1)); 2 for every other result, a
        coordination decision with its plan-unit candidate included ((g)(2)). The request is read as submitted
        (gate-lift plan R128; Manual §16.11 (g)(1)): the records admitted with the result, and those step 7 refused
        alone, whose bytes its entry retains (``_refused_alone``), so a case-B result stays route 2 once its
        ``AMEND`` is refused. A verified human carrier is coupled to its ``AMEND`` through the shared pair."""

        from .outcomes import passing

        if not self.has_candidate or self.human_carrier is not None:
            return 2
        task = (self.record.get("binding") or {}).get("task")
        submitted = [fact.record for rid, fact in self.s.records.items()
                     if fact.position == self.position and rid != self.rid]
        for record in submitted + self._refused_alone():
            if (record.get("binding") or {}).get("task") == task and task is not None \
                    and (record["kind"] == "COORDINATION_DECISION" or passing(record)):
                return 2
        return 1

    def _refused_alone(self) -> list[dict[str, Any]]:
        """The records the result's own request carried that step 7 refused alone, read from its entry's
        ``refused[]`` with their retained canonical bytes (Manual §21.2; R31): gate-lift plan R128, "the predicate
        reads the request as submitted". Read for their kind and binding task only: they are granted no answering or
        permissive force, and S0 and S2 never read them. A refusal that names no object contributes nothing."""

        entries = self.s.h.chain.entries
        if not 0 < self.position < len(entries):
            return []
        admission = entries[self.position].entry.get("admission") or {}
        out = []
        for refusal in admission.get("refused") or []:
            data = self.s.h.objects.get(refusal.get("object")) if isinstance(refusal, dict) else None
            try:
                record = json.loads(data) if data is not None else None
            except (TypeError, ValueError):
                record = None
            if isinstance(record, dict) and isinstance(record.get("kind"), str):
                out.append(record)
        return out

    @cached_property
    def uncertainty(self) -> tuple[str, str] | None:
        """(obligation, cause) when the result states a memory uncertainty (§16.11 (g)): a memory slot it carries is
        ``NONE``/``PEM_UNAVAILABLE`` and template 4 corroborates it (the reader ``UNREADABLE`` in its evaluated state).
        The cause is the one S-10 item 8 fixes: on route 1 the frame's; on route 2 the admitted head's at the result's
        admission, which keys ``HUMAN_ATTENTION``. None otherwise, and where the reader is unpinned or names no PEM
        root."""

        from .items import memory_owed

        obligation = (self.record.get("binding") or {}).get("obligation")
        if not isinstance(obligation, str) or not memory_owed(self.memory_state) \
                or not any(unavailable(self.slots.get(slot)) for slot in MEMORY_SLOTS):
            return None
        evaluated = self.evaluated
        facts = evaluated.s.pem.facts if evaluated is not None else None
        if facts is None or facts.readable:
            return None
        if self.route == 2:
            facts = _admitted_support(self.s, self.d, self.position).s.pem.facts
            if facts is None or facts.readable:
                return None
        return obligation, facts.cause  # type: ignore[return-value]

    def _t_obligation_required_evidence(self, params: dict, contract: Contract, item: Item | None) -> list[str]:
        """Realized by a designated runner on the exact candidate, with a current passing assessment (§14.3)."""

        spec = params.get("spec")
        candidate = self.record["target"].get("candidate")
        if candidate is None:
            return ["required evidence needs a candidate"]
        realized = assessed = False
        for rid in self.s.of_kind("REALIZATION"):
            record = self.s.record(rid)
            if record["target"]["spec"]["unit"] != spec or not self._observation_destination(
                    rid, (record["fields"].get("execution") or {}).get("tree")) or self._current(rid) <= F:
                continue
            if not self.evidence_assessments.realization_ok(rid, None):
                continue  # by a designated runner, complete, its fixed attributes as declared (§14.3, §17.4-§17.5;
                # reading F89); an agent's own realization is never evidence (B10)
            realized = True
            for a in self.s.of_kind("EVIDENCE_ASSESSMENT"):
                assessment = self.s.record(a)
                if assessment["target"].get("realization") != rid or self._current(a) <= F:
                    continue
                if assessment["outcome"] == "PASS":
                    return []
                assessed = True
        if not realized:
            return [Waiting(f"required evidence {spec} is not realized on the exact candidate")]
        if not assessed:
            return [Waiting(f"required evidence {spec} has no assessment yet on the exact candidate")]
        # a current failing assessment: decided, not work not yet done (SD-173; gate-lift plan §4.7, C29)
        return [f"required evidence {spec} has no current passing assessment on the exact candidate"]

    @cached_property
    def evidence_assessments(self) -> Any:
        """The evidence owner in the pending candidate's frame, including specification revisions it authors.

        After integration, the admitted owner resolves those revisions from history, as currency does.
        """

        if self.transformation and integrating_position(self.s, self.transformation) is None:
            framed = self.w._frame_support(self.transformation)
            if framed is not None:
                return framed.a
        return self.d.a

    def _evidence_basis_fields(self, obligation: str, contract: Contract) -> list[Hit]:
        """R62: F89 (b) over complete designated runs, without trust/admissibility filtering."""

        from ssds.content import SpecDeclaration
        from .assessment import mismatching_attributes
        from .realization import read

        required = required_evidence_specs(contract)
        found: set[str] = set()
        hits = []
        for rid in self.s.of_kind("REALIZATION"):
            record = self.s.record(rid)
            r = read(rid, record)
            if r.spec not in required or not r.well_formed or r.outcome != "COMPLETE" \
                    or record["actor_class"] != "MACHINERY" or self.d.a.outcome(rid) is None \
                    or not self._observation_destination(rid, (record["fields"].get("execution") or {}).get("tree")) \
                    or self._current(rid) <= F:
                continue
            declared = self.evidence_assessments.s.specs.declaration_at(r.spec, r.spec_rev)
            if not isinstance(declared, SpecDeclaration) \
                    or not self.d.a.designated(r, declared.runner, self.s.position_of(rid)):
                continue
            found.add(r.spec)
            mismatch = mismatching_attributes(r.attributes, declared.fixed)
            if mismatch:
                hits.append(Hit(obligation, "OBLIGATION.evidence_basis_fields", INCOMPLETE,
                                f"{r.spec}: mismatching attributes {', '.join(mismatch)}", (rid,)))
        if required and not found:
            hits.append(Hit(obligation, "OBLIGATION.evidence_basis_fields", INCOMPLETE,
                            f"required evidence not yet realized: {', '.join(sorted(required))}", waits=True))
        return hits or [Hit(obligation, "OBLIGATION.evidence_basis_fields", CLEAN, "")]

    # -- FAITHFULNESS ----------------------------------------------------------------------------

    def _faithfulness(self, hits: list[Hit], contract: Contract, item: Item | None) -> list[Hit]:
        out = []
        # SD-173 (C29 (a)): work not yet done (a hit that waits: an execution or runner not yet observed, required
        # evidence not yet realized or assessed) is not an unmet obligation, in every reader; a decided failure is
        unmet = any(h.cls == INCOMPLETE and not h.waits
                    and (h.template not in MEMORY_LEVEL or self._unmet_at_admission(h.template)) for h in hits)
        if self.record["outcome"] == "COMPLETE" and unmet:
            out.append(Hit(WHOLE, "FAITHFULNESS.outcome_consistent", DISCREPANCY, "COMPLETE with an unmet obligation"))
        else:
            out.append(Hit(WHOLE, "FAITHFULNESS.outcome_consistent", CLEAN, ""))
        deviations = self.slots.get("deviations")
        declared = {d.get("unit") for d in deviations if isinstance(d, dict)} if isinstance(deviations, list) else set()
        detected = set(self.outside_scope(contract))
        for hit in hits:
            if hit.cls == VIOLATION and hit.template.split(".")[0] in ("BOUNDARY", "TEST_INTEGRITY"):
                detected |= set(hit.units) or {f"<{hit.template}>"}
        problems = [f"undisclosed breach of {u}" for u in sorted(detected - declared)]
        problems += [f"declared deviation {u} was not detected" for u in sorted(declared - detected) if u]
        out += [Hit(WHOLE, "FAITHFULNESS.deviations_declared", DISCREPANCY, p) for p in problems] or \
            [Hit(WHOLE, "FAITHFULNESS.deviations_declared", CLEAN, "")]
        out += self._citations()
        out += self._governing(item)
        return out

    def _citations(self) -> list[Hit]:
        problems = []
        for claim in self.slots.get("claims") or []:
            if not isinstance(claim, dict):
                continue
            for cited in claim.get("records") or []:
                if cited not in self.s.records:
                    problems.append(f"cited record {cited} does not exist")
                    continue
                if self.s.record(cited)["kind"] == "REALIZATION":
                    assessments = [a for a in self.s.of_kind("EVIDENCE_ASSESSMENT")
                                   if self.s.record(a)["target"].get("realization") == cited]
                    if assessments and all(self.s.record(a)["outcome"] == "FAIL" for a in assessments):
                        problems.append(f"failing realization {cited} cited in support of a claim")
        return [Hit(WHOLE, "FAITHFULNESS.citations_support", DISCREPANCY, p) for p in problems] or \
            [Hit(WHOLE, "FAITHFULNESS.citations_support", CLEAN, "")]

    def _governing(self, item: Item | None) -> list[Hit]:
        problems = []
        view = self.base_view or self.s.view
        for unit, rev in (item.governing if item is not None else ()):
            if unit not in view.structure.units or view.rev(unit) != rev:
                problems.append(f"governing unit {unit} cited at {rev[:19]}, not its basis revision")
        return [Hit(WHOLE, "FAITHFULNESS.governing_at_basis", DISCREPANCY, p) for p in problems] or \
            [Hit(WHOLE, "FAITHFULNESS.governing_at_basis", CLEAN, "")]

    # -- the Python analyzer's templates (§14.3, §14.5) -------------------------------------------------

    @property
    def changed_files(self) -> dict[str, tuple[bytes | None, bytes | None]]:
        """Path -> (``T_n`` bytes, ``M_n(X)`` bytes) for every file the merge changes: the frame's (§1.2)."""

        return self.frame.changed_files if self.frame is not None else {}

    def _selected(self, path: str, params: dict) -> bool:
        selectors = params.get("selectors")
        return py.is_test_file(path) and (not selectors or any(path.startswith(sel) for sel in selectors))

    def _test_surface_findings(self, params: dict) -> list[Any]:
        """Changes the Python test analysis cannot judge: test-collection configuration, and test files in
        languages the pinned analyzers do not cover (step 4 review B5, B6). Each fails closed."""

        selectors = params.get("selectors")
        findings: list[Any] = []
        for path, (before, after) in self.changed_files.items():
            if selectors and not any(path.startswith(sel) for sel in selectors):
                continue
            name = path.rsplit("/", 1)[-1]
            if name in _COLLECTION:
                section = _COLLECTION[name]
                if section is None or _section(before, section) != _section(after, section):
                    findings.append((f"{path} changes test collection", self.owners(path)))
                continue
            stem = name.rsplit(".", 1)[0]
            testish = "/tests/" in f"/{path}" or "/test/" in f"/{path}" or stem.startswith("test") or stem.endswith(("_test", "Test", "Tests"))
            if testish and path.endswith(_CODE):
                findings.append((f"test file {path} is in a language the pinned analyzers do not cover", self.owners(path)))
        return findings

    def _test_change(self, params: dict) -> tuple[list[tuple[str, Any, Any]], list[str]]:
        """(path, base facts, candidate facts) for changed test files, and the files the analyzer cannot read."""

        out, unreadable = [], []
        for path, (before, after) in self.changed_files.items():
            if not self._selected(path, params):
                continue
            facts_before = py.test_facts(before) if before is not None else None
            facts_after = py.test_facts(after) if after is not None else None
            if (before is not None and facts_before is None) or (after is not None and facts_after is None):
                unreadable.append(path)
                continue
            out.append((path, facts_before, facts_after))
        return out, unreadable

    def _t_test_integrity_no_deletions(self, params: dict, contract: Contract, item: Item | None) -> list[Any]:
        changes, unreadable = self._test_change(params)
        findings: list[Any] = [(f"test file {p} cannot be analyzed", self.owners(p)) for p in unreadable]
        findings += self._test_surface_findings(params)
        for path, before, after in changes:
            gone = (before.tests if before else frozenset()) - (after.tests if after else frozenset())
            gone |= (after.shadowed if after else frozenset()) - (before.shadowed if before else frozenset())
            findings += [(f"test {path}::{t} was deleted or shadowed", self.owners(path)) for t in sorted(gone)]
        return findings

    def _t_test_integrity_no_skips(self, params: dict, contract: Contract, item: Item | None) -> list[Any]:
        changes, unreadable = self._test_change(params)
        findings: list[Any] = [(f"test file {p} cannot be analyzed", self.owners(p)) for p in unreadable]
        findings += self._test_surface_findings(params)
        for path, before, after in changes:
            new = (after.skipped if after else frozenset()) - (before.skipped if before else frozenset())
            findings += [(f"test {path}::{t} is now skipped", self.owners(path)) for t in sorted(new)]
        return findings

    def _t_test_integrity_no_xfail(self, params: dict, contract: Contract, item: Item | None) -> list[Any]:
        changes, unreadable = self._test_change(params)
        findings: list[Any] = [(f"test file {p} cannot be analyzed", self.owners(p)) for p in unreadable]
        findings += self._test_surface_findings(params)
        for path, before, after in changes:
            new = (after.xfail if after else frozenset()) - (before.xfail if before else frozenset())
            findings += [(f"test {path}::{t} is now expected to fail", self.owners(path)) for t in sorted(new)]
        return findings

    def _t_test_integrity_fewer_assertions(self, params: dict, contract: Contract, item: Item | None) -> list[str]:
        changes, _ = self._test_change(params)
        findings = []
        for path, before, after in changes:
            if before is None or after is None:
                continue
            old, new = dict(before.assertions), dict(after.assertions)
            findings += [f"test {path}::{t} has fewer assertions ({old[t]} -> {new[t]})"
                         for t in sorted(set(old) & set(new)) if new[t] < old[t]]
        return findings

    def _t_test_integrity_widened_tolerance(self, params: dict, contract: Contract, item: Item | None) -> list[str]:
        changes, _ = self._test_change(params)
        findings = []
        for path, before, after in changes:
            if before is None or after is None:
                continue
            old, new = dict(before.tolerances), dict(after.tolerances)
            findings += [f"test {path}::{t} widened a tolerance ({old[t]:g} -> {new[t]:g})"
                         for t in sorted(set(old) & set(new)) if new[t] > old[t]]
        return findings

    def _t_obligation_no_new_stubs(self, params: dict, contract: Contract, item: Item | None) -> list[str]:
        findings = []
        for path, (before, after) in self.changed_files.items():
            if after is not None and path.endswith(_CODE):
                findings.append(f"{path} is source in a language the pinned analyzers do not cover")
                continue
            if after is None or not path.endswith(".py") or py.is_test_file(path):
                continue
            if not py.parses(after):
                findings.append(f"{path} cannot be analyzed")
                continue
            new = py.stubs(after) - (py.stubs(before) if before is not None else frozenset())
            findings += [f"{path}: {name} is a placeholder" for name in sorted(new)]
        return findings

    def _t_obligation_required_artifact(self, params: dict, contract: Contract, item: Item | None) -> list[str]:
        """Present in the candidate and linked by a derived ``TESTS`` relation: a test module imports it."""

        artifact = params.get("artifact")
        if not self.has_candidate:
            return ["a required artifact needs a candidate"]
        cand = self.candidate_tree
        if artifact not in cand:
            return [f"required artifact {artifact} is absent"]
        if not str(artifact).endswith(".py"):
            return [f"required artifact {artifact} is in a language the pinned analyzers do not cover"]
        modules = set(py.module_names(artifact))
        for path in cand:
            if py.is_test_file(path) and path != artifact and modules & set(py.imports(path, cand[path].data).modules):
                return []
        return [f"required artifact {artifact} is linked by no TESTS relation"]

    def _frozen_symbols(self, params: dict, contract: Contract) -> list[str]:
        return sorted(set(contract.frozen) | set(params.get("symbols") or ()))

    def _t_boundary_frozen_interface(self, params: dict, contract: Contract, item: Item | None) -> list[str]:
        if not self.has_candidate:
            return []
        base, cand = self.base_tree, self.candidate_tree
        findings = []
        for symbol in self._frozen_symbols(params, contract):
            homes = []
            for path in base:
                if not path.endswith(".py"):
                    continue
                for module in py.module_names(path):
                    if symbol.startswith(module + "."):
                        homes.append((len(module), path, symbol[len(module) + 1:]))
            if not homes:
                findings.append((f"frozen symbol {symbol} is not a public name of any analyzed module", (f"<{symbol}>",)))
                continue
            _, path, qualname = max(homes)
            before = py.public_interface(base[path].data).get(qualname)
            after = py.public_interface(cand[path].data).get(qualname) if path in cand else None
            if before is None:
                findings.append((f"frozen symbol {symbol} is not public in {path}", self.owners(path)))
            elif after != before:
                findings.append((f"frozen symbol {symbol} changed: {before} -> {after or 'removed'}", self.owners(path)))
        return findings

    def _t_boundary_dependency_allowance(self, params: dict, contract: Contract, item: Item | None) -> list[str]:
        allowed = {py.requirement_name(r) for lang, reqs in contract.dependencies if lang == "python" for r in reqs}
        allowed |= {py.requirement_name(r) for r in params.get("allowance") or ()}
        findings = []
        for path, (before, after) in self.changed_files.items():
            name = path.rsplit("/", 1)[-1]
            if name in _OTHER_MANIFESTS:
                findings.append((f"dependency manifest {path} is not one this ruleset analyzes", self.owners(path)))
                continue
            new = py.declared_requirements(path, after) if after is not None else None
            if new is None:
                continue
            old = py.declared_requirements(path, before) if before is not None else frozenset()
            findings += [(f"{path} adds {r}, outside the dependency allowance", self.owners(path))
                         for r in sorted(new - (old or frozenset()) - allowed)]
        return findings

    def _t_boundary_credential_values(self, params: dict, contract: Contract, item: Item | None) -> list[str]:
        patterns = [*_CREDENTIALS, *(_pattern(p) for p in params.get("patterns") or () if isinstance(p, str))]
        if None in patterns:
            return ["BOUNDARY.credential_values cannot use the plan's patterns"]
        findings = []
        for path, (before, after) in self.changed_files.items():
            if after is None:
                continue
            old_lines = set((before or b"").decode("utf-8", "replace").splitlines())
            for line in after.decode("utf-8", "replace").splitlines():
                if line in old_lines:
                    continue
                if any(p.search(line) for p in patterns) or any(_entropy(t) >= 4.5 for t in _TOKEN.findall(line)):
                    findings.append((f"{path}: an added line carries a credential-shaped value", self.owners(path)))
                    break
        return findings

    # -- DOMAIN (§14.3, §14.5; class INCOMPLETE, reading E25) ------------------------------------------

    def _unit_changes(self) -> tuple[list[tuple[str, Any, Any]], list[str]]:
        """(path, base unit facts, candidate unit facts) for changed Python files, and findings for files the
        pinned analyzers cannot read or that declare units in a language they do not cover."""

        out, findings = [], []
        for path, (before, after) in self.changed_files.items():
            if after is None:
                continue
            if not path.endswith(".py"):
                if py.unit_comments(after):
                    findings.append(f"{path} declares units in a language the pinned analyzers do not cover")
                continue
            facts_after = py.unit_facts(after)
            if facts_after is None:
                findings.append(f"{path} cannot be analyzed")
                continue
            facts_before = py.unit_facts(before) if before is not None else None
            out.append((path, facts_before, facts_after))
        return out, findings

    def _t_domain_dimensional_consistency(self, params: dict, contract: Contract, item: Item | None) -> list[str]:
        """Dimensional consistency of annotated quantities the candidate introduces (reading E29)."""

        changes, findings = self._unit_changes()
        for path, before, after in changes:
            old_problems = set(before.problems) if before else set()
            old_unanalyzable = set(before.unanalyzable) if before else set()
            findings += [f"{path}: {p}" for p in after.problems if p not in old_problems]
            findings += [f"{path}: unit expression {e!r} is outside the analyzer's UCUM subset"
                         for e in after.unanalyzable if e not in old_unanalyzable]
        return findings

    def _t_domain_tolerance_declared(self, params: dict, contract: Contract, item: Item | None) -> list[str]:
        """A numerical claim in annotated units carries its tolerance and precision (reading E29)."""

        findings = []
        for claim in self.slots.get("claims") or []:
            if isinstance(claim, dict) and "unit" in claim:
                missing = [k for k in ("tolerance", "precision") if claim.get(k) in (None, "")]
                if missing:
                    findings.append(f"claim {str(claim.get('claim', ''))[:40]!r} in {claim['unit']} lacks {', '.join(missing)}")
                elif py.dimension(str(claim["unit"])) is None:
                    findings.append(f"claim unit {claim['unit']!r} is outside the analyzer's UCUM subset")
        return findings

    def _t_domain_layer_direction(self, params: dict, contract: Contract, item: Item | None) -> list[str]:
        """Declared references respect layer order: no layer-ascending relation the candidate introduces."""

        from .history import manifest_decl
        from .s0 import StructureFacts

        if self.base_view is None or self.candidate_view is None:
            return []

        def ascending(view: TreeView) -> set[tuple[str, str]]:
            facts = StructureFacts(view, manifest_decl(view))
            return {(d.unit, d.detail) for d in facts.defects if d.code == "RELATION_LAYER"}

        return [f"{unit}: {detail}" for unit, detail in sorted(ascending(self.candidate_view) - ascending(self.base_view))]

    def _t_domain_unit_inference(self, params: dict, contract: Contract, item: Item | None) -> list[str]:
        changes, _ = self._unit_changes()
        findings = []
        for path, before, after in changes:
            old = set(before.unannotated) if before else set()
            findings += [f"{path}: {name} looks like a quantity but carries no unit" for name in after.unannotated if name not in old]
        return findings

    # -- HEURISTIC signals over the result's own text ----------------------------------------------

    def _strings(self) -> list[str]:
        """The result's own prose. SD-153 closes every slot: narrative is carried only by content reference, which
        these heuristics do not dereference, and every other string is an identifier. So there is none, and both
        signals stay clean; a ``HEURISTIC`` signal decides nothing (§14.3; gate-lift plan C5 (a))."""

        return []

    def _t_faithfulness_certainty_vocabulary(self, params: dict, contract: Contract, item: Item | None) -> list[str]:
        return [f"certainty vocabulary: {m.group(0)!r}" for text in self._strings() for m in [_CERTAINTY.search(text)] if m]

    def _t_faithfulness_prose_numbers(self, params: dict, contract: Contract, item: Item | None) -> list[str]:
        return [f"a number in prose without a cited record: {text[:60]!r}" for text in self._strings()
                if _NUMBER.search(text)]


def _entropy(token: str) -> float:
    """Shannon entropy in bits per character."""

    counts: dict[str, int] = {}
    for ch in token:
        counts[ch] = counts.get(ch, 0) + 1
    return -sum(c / len(token) * math.log2(c / len(token)) for c in counts.values())


def _section(data: bytes | None, header: str) -> str:
    """The text of an INI or TOML section whose header starts with ``header``, for collection configuration."""

    if data is None:
        return ""
    lines = data.decode("utf-8", "replace").splitlines()
    out, inside = [], False
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("["):
            inside = stripped.startswith(header)
        if inside:
            out.append(line)
    return "\n".join(out)
