"""The logical operations ``ask`` and ``read`` and the qualified presentation of every answer (Manual §16.1-§16.2).

The Interface owns presenting anything as current (catalogue §26.1): it qualifies
the chain against the declared witnesses, a witness's retirement and the
high-water mark before deriving (witness reads stay outside derivation, Manual
§5.1), derives the qualified prefix through ``H*``, and keeps ``H*`` as the
high-water mark, never lowering it (§23.4; Phase D repairs A-B1, A-B5, A-B7, NF5).
With no current-qualified head every answer is labeled ``UNQUALIFIED`` and is a
historical view; at a qualified head whose derivation withholds the current
assertion the head is ``QUALIFIED`` and ``current_assertion`` is false. Every
answer names the head it was derived at.

The Interface holds no state of its own and reads no Git: its caller (the root
module) supplies a :class:`LedgerAccess` and a tree source. Phase E has no tasks
(reading E1): ``read`` returns content at the answer's basis and records nothing;
``open`` renders a derived obligation's brief, labeled ``NOT ISSUED``, and
``inspect`` the inspector view (``interface.render``). A query naming nothing it
can answer about is :class:`Refused`.
"""

from __future__ import annotations

import dataclasses
import hashlib
from collections.abc import Callable, Iterable, Mapping
import inspect
from dataclasses import dataclass
from typing import Any, Protocol

from ssds import derivation
from ssds.ledger.qualification import (SETTLE_ATTEMPTS, IncidentVerdict, Chain, ChainRejected, HighWaterMark, Home, PinnedGenesis,
                                       Qualification, StateRefused, WitnessSpec, asked, currentness,
                                       deployment_shown, gate_qualification_receipt, qualify_gate_receipt, same_ledger)
from ssds.core.api.v1 import canonical_json

from .render import INCIDENT_OWED, Doctrine, Renderer, gate_core_display


class Refused(ValueError):
    """A request the Interface refuses before presenting anything: an unknown query class, arguments the query
    cannot take, a reference naming nothing, or content that cannot be read."""


def prepare_gate_decision(presented: Any, record: dict) -> tuple[dict, dict[str, str]]:
    """An unsigned /4 decision on a required gate of a current triple, with its exact displayed data.

    Prepare never signs or admits. Either ACCEPT qualification needs activated schema 2's source-complete showing.
    Existing signed/historical objects pass unchanged through the submit path.
    """
    w = presented.workflow
    if w is None or presented.head["label"] != "QUALIFIED":
        raise Refused("a gate showing requires a qualified rendering head")
    complete = w.s.h.schema(w.s.n) == 2
    if record.get("outcome") != "REJECT" and not (complete and record.get("outcome") == "ACCEPT"):
        raise Refused("a gate decision is REJECT, or ACCEPT once the ledger has activated schema 2")
    if isinstance(record.get("frame"), dict):
        named = record["frame"].get("transformation")
        if not isinstance(named, str):
            raise Refused("a gate frame must name a transformation")
        state = derivation.frame_state(w.s.h, w.s.n, named, w.s)
        if state is None:
            raise Refused("the requested gate frame does not exist at the rendering head")
        w = derivation.Workflow(derivation.Support(state))
    target = record.get("target")
    if not isinstance(target, dict):
        raise Refused("a gate decision must name its gate and subject triple")
    gate = w.required_gate({k: v for k, v in target.items() if k != "core"})
    if gate is None:
        raise Refused("policy requires no such gate on that subject triple at the rendering head")
    objects = {}
    if complete:
        receipt = presented.gate_receipt
        if receipt is None:
            raise Refused('source-complete showing requires retained qualification inputs')
        qualify_gate_receipt(w.s.h.chain, receipt, w.s.n, presented.head['digest'])
        receipt_data = canonical_json(receipt)
        receipt_id = 'sha256:' + hashlib.sha256(receipt_data).hexdigest()
        objects[receipt_id] = receipt_data.decode('utf-8')
        core = derivation.gate_core_projection(w, gate, presented.head, receipt_id)
        minimum = derivation.gate_core_basis(core)
        # C1 addendum §4.3: a hit is never displayed and never shown as clean; refused before retention
        hits = [row["digest"] for row in gate_core_display(w.s, core) if row.get("check") == "HIT"]
        if hits:
            raise Refused("gate showing refused before retention: retained object " + ", ".join(hits)
                          + f" hits the §24.1 check; {INCIDENT_OWED}")
    else:
        core = derivation.gate_preview(w, gate, presented.head)
        minimum = derivation.gate_preview_basis(core)
    data = canonical_json(core)
    digest = "sha256:" + hashlib.sha256(data).hexdigest()
    basis = list(record.get("basis") or [])
    basis.extend(entry for entry in minimum if entry not in basis)
    return {**record, "target": {**target, "core": digest}, "basis": basis}, {**objects, digest: data.decode("utf-8")}


class LedgerAccess(Protocol):
    """What the Interface reads of one ledger, supplied by the composition root."""

    ledger_id: str
    home: Home

    def chain(self) -> Any: ...

    def witness_reports(self, witnesses: Iterable[WitnessSpec]) -> tuple[dict[str, Any], dict[str, Any]]:
        """Each witness's report (None when it does not respond), and the retirement statement it holds
        (``FileWitness.statement``; None when it holds none, and ``Unjudged`` when that cannot be told), by its whole
        ``WitnessSpec`` (Phase H HR8); the witnesses are every segment's (reading F59)."""

    def high_water(self) -> HighWaterMark | None: ...

    def pinned(self) -> PinnedGenesis | None:
        """The genesis entry this host pins for the ledger (``Home.pinned``; Phase H HR10)."""

    def ancestry(self) -> Callable[[str, str], bool | None] | None:
        """The commit-graph reader over the ledger repository that publication classification reads (§22.2;
        reading F119)."""

    def settle(self, chain: Any, seen: HighWaterMark | None, held: Qualification, reports: Mapping,
               statements: Mapping, pin: PinnedGenesis | None) -> bool | IncidentVerdict:
        """Whether ``held``, read from ``chain`` with the mark ``seen``, still stands, a current head being kept as the
        mark and its genesis pinned (``Home.settle``, the Ledger Store's owner of it)."""


class TaskAccess(Protocol):
    """An issued task's envelope and its recorded reads, supplied by the composition root from the Dispatcher's
    journal (Phase F step 8e, reading F69); the Interface imports no Dispatcher module."""

    def envelope(self, task_id: str) -> Mapping[str, Any] | None: ...

    def record_read(self, task_id: str, read: Mapping[str, Any]) -> None: ...


@dataclass(frozen=True)
class Presented:
    """One ledger presented at its qualified head, or as historical views when none is current."""

    ledger_id: str
    entries: int
    qualification: Qualification | None
    workflow: Any  # a derivation.Workflow over the presented prefix, or None with no readable genesis
    withheld: tuple[str, ...]
    gate_receipt: dict | None = None
    witness_set: dict[str, Any] | None = None  # the one in force at the qualified head (Phase H H3R12)

    @property
    def state(self) -> str:
        return self.qualification.state if self.qualification is not None else "UNQUALIFIED"

    @property
    def current(self) -> bool:
        return self.workflow is not None and not self.withheld

    @property
    def incident(self) -> dict[str, Any] | None:
        verdict = self.qualification.incident if self.qualification is not None else None
        return verdict.view if verdict is not None else None

    @property
    def head(self) -> dict[str, Any]:
        """The head an answer names (§16.2, §23.4)."""

        if self.workflow is None:
            return {"label": "UNQUALIFIED", "position": None, "digest": None, "qualification": self.state}
        s = self.workflow.s
        qualified = self.qualification is not None and self.qualification.current
        label = "QUALIFIED" if qualified else "UNQUALIFIED"
        return {"label": label, "position": s.n, "digest": s.h.chain.entries[s.n].digest, "qualification": self.state}


def qualified(access: LedgerAccess) -> tuple[Any, dict[str, Any], dict[str, Any], HighWaterMark | None, Qualification]:
    """The chain, the witness reports and statements, the mark read with them, and the qualification they give (the
    Ledger Store's one composition, F65), read again while the ledger or the mark moves. §23.4: whoever presents
    current state keeps the last head it qualified; one that cannot refuses (Phase H HR6).

    A chain that begins with another genesis than the pinned one is treated as no chain: an empty one is returned. One
    the Ledger Store rejects is too where the pinned genesis's witnesses show the ledger retired; otherwise its
    rejection is raised (HR10)."""

    for _ in range(SETTLE_ATTEMPTS):
        mark, pin, rejected = access.high_water(), access.pinned(), None
        try:
            chain = access.chain()
        except ChainRejected as why:
            chain, rejected = Chain(access.ledger_id, ()), why
        witnesses = asked(chain, pin)
        reports, statements = access.witness_reports(witnesses) if witnesses else ({}, {})
        held = currentness(chain, reports, statements, mark, pin=pin)
        if rejected is not None:
            if held.state != "RETIRED":
                raise rejected
            incident = access.home.incident_verdict(chain, held, derivation.trust_roots, reports, statements, pin=pin)
            return chain, reports, statements, mark, dataclasses.replace(held, incident=incident)
        kept = access.settle(chain, mark, held, reports, statements, pin)
        if kept:
            if isinstance(kept, IncidentVerdict):
                held = dataclasses.replace(held, incident=kept)
            shown = chain if same_ledger(chain, pin) or held.state == "INTEGRITY_HALT" else Chain(access.ledger_id, ())
            return shown, reports, statements, mark, held
    raise StateRefused(f"ledger {access.ledger_id} kept moving while it was read; ask again")


def present(access: LedgerAccess, trees: Callable[[str], Any],
            parents: Callable[[str], tuple[str, ...] | None] | None = None) -> Presented:
    """The ledger at its qualified head; ``parents`` is the composition's product-repository parent reader (gate-lift
    plan §4.9, R113: R97's readback filter; absent, the full fallback)."""

    chain, reports, statements, mark, qualification = qualified(access)
    if chain.genesis is None:
        return Presented(access.ledger_id, len(chain.entries), qualification, None,
                         qualification.missing or (f"qualification {qualification.state}", "no readable genesis"))
    if qualification.current and qualification.head is not None:
        prefix = dataclasses.replace(chain, entries=chain.entries[: qualification.head + 1])
        view = derivation.consequences(prefix, trees, ancestry=access.ancestry(), parents=parents)
        withheld = tuple(view.assertion_withheld)
    elif chain.readable_through >= 0:
        view = derivation.consequences(chain, trees, ancestry=access.ancestry(), parents=parents)
        withheld = (f"qualification {qualification.state}: historical views only", *qualification.missing,
                    *view.assertion_withheld)
    else:
        return Presented(access.ledger_id, len(chain.entries), qualification, None, ("no readable entry",))
    return Presented(access.ledger_id, len(chain.entries), qualification, derivation.Workflow(view.support), withheld,
                     gate_qualification_receipt(reports, statements, mark) if qualification.current else None,
                     deployment_shown(chain, qualification, access.home.root))


_QUERIES = ("governs", "depends", "explain", "evidence", "blocked", "stale", "impact", "verify", "locate", "tensions",
            "history", "memory", "search", "changed")


class Session:
    """``ask`` and ``read`` at one presented head (snapshot isolation, §16.1)."""

    def __init__(self, access: LedgerAccess, trees: Callable[[str], Any], doctrine: Doctrine | None = None,
                 parents: Callable[[str], tuple[str, ...] | None] | None = None) -> None:
        self.access = access
        self.trees = trees
        self.doctrine: Doctrine = doctrine or (lambda source, path: None)
        self.presented = present(access, trees, parents)

    def _answer(self, query: str, answer: Any) -> dict[str, Any]:
        return {"query": query, "head": self.presented.head, "answer": answer, "incident": self.presented.incident}

    def status(self) -> dict[str, Any]:
        """The ledger's qualification, the current assertion and the derived subjects and obligations."""

        p = self.presented
        out: dict[str, Any] = {"ledger_id": p.ledger_id, "entries": p.entries, "qualification": p.state, "head": p.head,
                               "current_assertion": p.current, "assertion_withheld": list(p.withheld),
                               "witness_set": p.witness_set, "incident": p.incident}
        if p.qualification is not None:
            out.update(provisional=p.qualification.provisional, critical=list(p.qualification.critical))
        if p.workflow is None:
            return out
        w = p.workflow
        structure = w.s.view.structure
        subjects = sorted(u for u, unit in structure.units.items() if unit.subject and structure.subj(u) == u)
        out["subjects"] = {s: {"mode": w.s.mode(s), "rev": w.s.cur(s), "status": derivation.queries.status(w, s)}
                           for s in subjects}
        for subject in subjects:
            if structure.kind(subject) in ("D1", "D2", "D3", "D4"):
                out["subjects"][subject]["reconstruction"] = dataclasses.asdict(
                    derivation.reconstruction_status(w.d, subject)
                )
        out["obligations"] = [{"id": o.id, "kind": o.kind, "holder": o.holder, "plan": o.plan, "target": o.target,
                               "readiness": w.readiness(o).state, "discharge": w.discharge(o)} for o in w.obligations]
        return out

    def ask(self, query: str, *args: Any) -> dict[str, Any]:
        """A typed query of §16.2 at the presented head."""

        if query not in _QUERIES:
            raise Refused(f"unknown query {query!r}; the query classes are {', '.join(_QUERIES)}")
        function = getattr(derivation.queries, query)
        if query == "changed":
            try:
                args = (int(args[0]), list(args[1:]) or None) if args else (0, None)
            except ValueError:
                raise Refused("changed takes a ledger position, then units") from None
        try:
            inspect.signature(function).bind(None, *args)
        except TypeError as exc:
            raise Refused(f"{query}: {exc}") from None
        w = self.presented.workflow
        if w is None:
            return self._answer(query, None)
        if query in ("impact", "verify"):
            args = (*args[:-1], self.trees(args[-1]))  # the last argument is a commit naming the workspace
        try:
            return self._answer(query, function(w, *args))
        except derivation.queries.QueryError as exc:
            raise Refused(str(exc)) from None

    def open(self, obligation: str) -> dict[str, Any]:
        """The brief of a derived obligation at the presented head, labeled ``NOT ISSUED`` (reading E1)."""

        w = self.presented.workflow
        if w is None:
            return self._answer("open", None)
        found = next((o for o in w.obligations if o.id == obligation), None)
        if found is None:
            raise Refused(f"{obligation} is not an obligation derived at the presented head")
        return self._answer("open", Renderer(w, self.presented.head, self.doctrine, gate_receipt=self.presented.gate_receipt).brief(found).to_json())

    # -- an issued task (Phase F step 8e, reading F69) ----------------------------------------------------------

    def _task(self, task_id: str, tasks: TaskAccess) -> tuple[Mapping[str, Any], Any, dict[str, Any]]:
        """The task's envelope, the workflow at its basis (``issued_at_position``) and that head, or ``Refused``."""

        envelope = tasks.envelope(task_id)
        if envelope is None:
            raise Refused(f"{task_id} is no task the Dispatcher issued")
        w = self.presented.workflow
        basis = envelope["issued_at_position"]
        if w is None or not isinstance(basis, int) or basis > w.s.n:
            raise Refused(f"{task_id}'s basis {basis} is not within the presented qualified prefix")
        at = w.at(basis)
        head = {"label": "QUALIFIED", "position": basis, "digest": at.s.h.chain.entries[basis].digest}
        return envelope, at, head

    def open_task(self, task_id: str, tasks: TaskAccess) -> dict[str, Any]:
        """The issued task's brief at its basis; refused unless it is the brief the envelope's digest names."""

        envelope, at, head = self._task(task_id, tasks)
        found = next((o for o in at.obligations if o.id == envelope["obligation_id"]), None)
        if found is None:
            raise Refused(f"{envelope['obligation_id']} is not derived at {task_id}'s basis")
        brief = Renderer(at, head, self.doctrine, {"task_id": task_id, "route": envelope["route"]}).brief(found)
        if envelope.get("brief") is not None and brief.digest != envelope["brief"]:
            raise Refused(f"{task_id}'s brief renders to {brief.digest}, not the {envelope['brief']} it was issued")
        return {"query": "open", "task": task_id, "head": head, "answer": brief.to_json(),
                "incident": self.presented.incident}

    def read_task(self, task_id: str, ref: str, tasks: TaskAccess) -> dict[str, Any]:
        """Content at the task's basis, the read recorded in its basis (§16.4)."""

        _, at, head = self._task(task_id, tasks)
        view = at.s.view
        if ref in view.structure.units:
            region = view.regions.get(ref) or ()
            text = b"".join(view.tree[s.path].data[s.start:s.end] for s in region).decode("utf-8", "replace")
            answer, read = {"unit": ref, "rev": view.rev(ref), "content": text}, {"unit": ref, "rev": view.rev(ref)}
        elif ref in view.tree:
            data = view.tree[ref].data
            answer = {"path": ref, "content": data.decode("utf-8", "replace")}
            read = {"path": ref, "digest": "sha256:" + hashlib.sha256(data).hexdigest()}
        else:
            raise Refused(f"{ref} is neither a unit nor a path at {task_id}'s basis")
        tasks.record_read(task_id, read)
        return {"query": "read", "task": task_id, "head": head, "answer": answer, "incident": self.presented.incident}

    def changed_since_basis(self, task_id: str, tasks: TaskAccess, units: list[str] | None = None) -> dict[str, Any]:
        """``ask(changed)`` for a task: since its basis, over its work's subjects unless ``units`` are named."""

        envelope, at, _ = self._task(task_id, tasks)
        w = self.presented.workflow
        if units is None:
            found = next((o for o in at.obligations if o.id == envelope["obligation_id"]), None)
            units = sorted(at.briefing.work(found).subjects) if found is not None else None
        return self._answer("changed", derivation.queries.changed(w, envelope["issued_at_position"], units))

    def inspect(self) -> dict[str, Any]:
        """The inspector view: open human attention by ``(-w, c, p, id)``, then the digest (§16.8)."""

        w = self.presented.workflow
        if w is None:
            return self._answer("inspect", None)
        return self._answer("inspect", Renderer(w, self.presented.head, self.doctrine, gate_receipt=self.presented.gate_receipt).inspector())

    def read(self, ref: str) -> dict[str, Any]:
        """Content by unit identity or path at the answer's basis; nothing is recorded (no task basis, E1)."""

        w = self.presented.workflow
        if w is None:
            return self._answer("read", None)
        view = w.s.view
        if ref in view.structure.units:
            region = view.regions.get(ref) or ()
            text = b"".join(view.tree[s.path].data[s.start:s.end] for s in region).decode("utf-8", "replace")
            return self._answer("read", {"unit": ref, "rev": view.rev(ref), "content": text})
        if ref in view.tree:
            return self._answer("read", {"path": ref, "content": view.tree[ref].data.decode("utf-8", "replace")})
        raise Refused(f"{ref} is neither a unit nor a path at the presented head")


__all__ = ["LedgerAccess", "Presented", "Refused", "Session", "present"]


def _read_gate_core(workflow: Any, core: dict, receipt: dict) -> tuple[Any, dict]:
    named, expected = derivation.reconstruct_gate_core(workflow, core)
    digest = 'sha256:' + hashlib.sha256(canonical_json(receipt)).hexdigest()
    if digest != core['context']['qualification_ref']:
        raise ValueError('qualification receipt digest differs')
    prefix = dataclasses.replace(named.s.h.chain, entries=named.s.h.chain.entries[:named.s.n + 1])
    qualify_gate_receipt(prefix, receipt, named.s.n, core['context']['head']['digest'])
    return named, expected


def read_gate_core(workflow: Any, core: dict, receipt: dict) -> dict:
    """Inspect retained /1 data after qualification and exact reconstruction.

    No gate decision is admitted here. Preview/opaque historical objects remain
    inspectable as their actual formats, never converted into /1.
    """
    return _read_gate_core(workflow, core, receipt)[1]


def inspect_gate_core(workflow: Any, core: dict, receipt: dict) -> dict:
    """The gate inspection of a retained /1 showing (C1 addendum §4.3): the reconstructed signed core, and apart
    from it the bytes its artifact rows reference, resolved at the showing's own named prefix under §16.8/§24.2."""

    named, expected = _read_gate_core(workflow, core, receipt)
    return {"signed_core": expected, "displayed": gate_core_display(named.s, expected)}
