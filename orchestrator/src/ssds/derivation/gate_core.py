"""7b0 slice 1's partial showing (Manual §16.6; SD-255/258).

This is a projection of a named prefix, never a classifier or a gate validator.
The preview marker is deliberately distinct from the deferred source-complete /1.
Qualification is caller-supplied presentation metadata, not an input to derivation.
"""
from __future__ import annotations

import json
import base64
from typing import Any
from ssds.ledger.read import SUPPORT_TIER

from . import queries

PREVIEW_FORMAT = "ssds-gate-preview/pre-source"
DISCLOSURE_SLOTS = ("claims", "findings", "delegate_returns", "null_envelope", "variant_search", "tension_search",
                    "choices", "retention", "unverified_assumptions", "revision_assessments")


def _section(selector: str, rows: list[dict], population: set[str]) -> dict:
    return {"coverage": {"selection": selector, "state": "COMPLETE", "population": sorted(population), "omitted": []},
            "rows": rows}


def gate_preview(w: Any, obligation: Any, head: dict[str, Any], interpretation_ref: Any = None) -> dict:
    """All available recorded sections, without inventing the SD-255 import.

    COMPLETE denotes only the stated finite recorded-source selection. Native homes,
    scientific coverage and absent/untyped source fields stay explicitly unknown.
    No rendering, disk, network, transient index or new authoritative state is read.
    """
    if obligation.kind != "GATE":
        raise ValueError("a gate preview requires a GATE obligation")
    s, d = w.s, w.d
    subject = obligation.target["subject"]["subject"]
    revision = s.view.structure.kind(subject) in ("D1", "D2") and s.mode(subject) == "NATIVE"
    selected: set[str] = set()

    def source(rid: str, slot: str | None = None, entry: Any = None) -> dict:
        selected.add(rid)
        return {"source_record": rid, "source_slot": slot, "source_entry": entry, "asserter": s.record(rid)["actor"]}

    required = w.briefing.required_evidence(subject)
    evidence_ids = {r["assessment"] for row in required for r in row["records"]}
    for row in required:
        row["sources"] = [source(r["assessment"]) for r in row["records"]]
    counting = sorted(w.counting(subject)) if revision else []
    revisions = [{**source(rid, "revision_assessments"), "record": s.record(rid),
                  "run": list(s.runs.named(rid, subject)) if s.runs.named(rid, subject) else None,
                  "production_route": (s.record(rid).get("binding") or {}).get("role"),
                  "predecessor": _predecessor(s, subject)} for rid in counting]
    carried = w.briefing.carried(obligation)
    tensions = queries.tensions(w, subject)
    blocked = queries.blocked(w, subject)
    adverse_ids = {row["record"] for row in carried}
    # The existing query determines applicability, while full source records retain statuses/asserters.
    adverse_ids |= {row["record"] for row in tensions if row.get("record") in s.records}
    # State judgments can reference this subject through a record, units, a triple or an override continuation.
    state_kinds = {"CHALLENGE", "ADJUDICATION", "WITHDRAWAL", "RISK_OVERRIDE", "LEDGER_LOSS", "FORK_RESOLUTION",
                   "CONTINUITY_ATTESTATION", "INTAKE_DISPOSITION", "EVIDENCE_ASSESSMENT", "AVAILABILITY"}
    work_subjects = set(w.briefing.work(obligation).subjects)
    work_units = {u for u in s.view.structure.units if s.view.structure.subj(u) in work_subjects}
    earlier = []
    run = s.runs.rid(subject)
    for kind in ("GATE_DECISION", "ACCEPTANCE"):
        for rid in sorted(s.of_kind(kind)):
            rec = s.record(rid)
            target = rec["target"]
            triple = target.get("subject") if kind == "GATE_DECISION" else target
            if triple == obligation.target["subject"] and (kind != "GATE_DECISION"
                    or target.get("gate") == obligation.target["gate"]) \
                    and s.runs.named(rid, subject) != run:
                earlier.append({**source(rid), "record": rec, "run": s.runs.named(rid, subject)})
    # Existing history/work/tension selectors supply the source population; follow explicitly cited records.
    selected |= {r["record"] for r in queries.history(w, subject) if r.get("record") in s.records}
    for rid in s.of_kind("TASK_RESULT"):
        binding = s.record(rid).get("binding") or {}
        named = binding.get("obligation")
        bound = w.binding_index().get(named)
        if bound is not None and subject in w.briefing.work(bound).subjects:
            selected.add(rid)
    # Close the finite recorded-source population before projecting its states. A
    # challenge may target a carried judgment, history or another state record.
    selected |= adverse_ids
    pending = sorted(selected)
    while True:
        while pending:
            rid = pending.pop()
            for ref in _record_refs(s.record(rid)):
                if ref in s.records and ref not in selected:
                    selected.add(ref)
                    pending.append(ref)
        for rid in sorted(s.records):
            rec = s.record(rid)
            target = rec["target"] or {}
            aimed = target.get("subject")
            aimed = aimed.get("subject") if isinstance(aimed, dict) else aimed
            continuation = (rec.get("fields") or {}).get("continuation", {})
            if rec["kind"] in state_kinds and (rid in selected or aimed in work_subjects
                    or set(target.get("units", ())) & work_units
                    or target.get("record") in selected
                    or target.get("loss") in selected
                    or set(continuation.get("subjects", ())) & work_subjects
                    or rec["kind"] in {"LEDGER_LOSS", "FORK_RESOLUTION"}):
                adverse_ids.add(rid)
                if rid not in selected:
                    selected.add(rid)
                    pending.append(rid)
        if not pending:
            break
    adverse = [{**source(rid), "record": s.record(rid),
                "standing": d.base(rid) if s.record(rid)["kind"] in SUPPORT_TIER else None,
                "current": d.current(rid) if s.record(rid)["kind"] in SUPPORT_TIER else None,
                "open": s.open(rid) if s.record(rid)["kind"] == "CHALLENGE" else None,
                "carried": [r for r in carried if r["record"] == rid]}
               for rid in sorted(adverse_ids)]
    disclosures = []
    for rid in sorted(selected):
        rec = s.record(rid)
        slots = (rec.get("fields") or {}).get("slots", {})
        if rec["kind"] == "TASK_RESULT":
            for slot in DISCLOSURE_SLOTS:
                value = slots.get(slot)
                disclosures.append({**source(rid, slot), "value": value,
                                    "source_state": "RECORDED" if slot in slots else "UNKNOWN"})
        else:
            disclosures.append({**source(rid), "record": rec})
        # Exact retained references are displayed as data; never execute/interpret their prose.
        refs = list(_artifacts(rec))
        explicit = {ref["digest"] for ref in refs}
        refs += [{"store": "LEDGER", "digest": digest} for digest in sorted(set(_record_refs(rec)) - explicit)
                 if digest in s.h.objects]
        for ref in refs:
            data = s.h.objects.get(ref["digest"]) if ref.get("store") == "LEDGER" else None
            text, encoding = _artifact_text(data)
            disclosures.append({**source(rid), "artifact_ref": ref,
                                "retained_text": text, "retained_encoding": encoding,
                                "source_state": "RETAINED_UNTYPED" if data is not None else "UNKNOWN"})
    rules = dict(s.h.ruleset(s.n))
    result = {
        "format": PREVIEW_FORMAT,
        "context": {**s.h.checkpoint_key(s.n), "genesis": s.h.chain.entries[0].digest,
                    "head": dict(head), "frame": {"transformation": s.frame.x.id} if s.frame else "ADMITTED",
                    "protocol": rules.get("doctrine"), "subject": obligation.target["subject"],
                    "gate": obligation.target["gate"], "run": list(run) if revision and run else None},
        "required_evidence": _section("required-evidence/1", required, evidence_ids),
        "revision_assessments": _section("counting-revision-results/1", revisions, set(counting)),
        "adverse_and_states": {**_section("carried-and-state-readers/1", adverse, adverse_ids),
                               "blocked": blocked, "tensions": tensions},
        "disclosures": _section("selected-records-and-reachable-citations/1", disclosures, selected),
        "earlier_decisions": _section("identical-triple-earlier-enactments/1", earlier,
                                      {row["source_record"] for row in earlier}),
        "missing_records": {"state": "UNIMPLEMENTED", "owner": "SD-255", "coverage": "UNKNOWN"},
        "interpretation_ref": interpretation_ref,
    }
    # Isolate caller mutations from the prefix and from other consumers of this projection.
    return json.loads(json.dumps(result, ensure_ascii=False))


def gate_preview_basis(core: dict) -> list[dict]:
    """Producer minimum from exactly the shown preview, also for REJECT (SD-35).

    This producer duty adds no Admission refusal on a hand-built adverse record.
    """
    subject = core["context"]["subject"]
    out = [{"mode": "content", "target": {"unit": subject["subject"], "rev": subject["rev"]}, "class": "EXACT"}]
    supports = {rid for row in core["required_evidence"]["rows"] for rid in row["via"]}
    counting = set(core["revision_assessments"]["coverage"]["population"])
    shown = set().union(*(set(core[key]["coverage"]["population"]) for key in (
        "required_evidence", "revision_assessments", "adverse_and_states", "disclosures", "earlier_decisions")))
    for mode, records in (("record", supports), ("standing", counting), ("identity", shown - supports - counting)):
        out.extend({"mode": mode, "target": {"record": rid}, "class": "EXACT"} for rid in sorted(records))
    return out


def _record_refs(value: Any):
    if isinstance(value, dict):
        for key, item in value.items():
            if key != "id" and isinstance(item, str) and item.startswith("sha256:"):
                yield item
            elif isinstance(item, (dict, list)):
                yield from _record_refs(item)
    elif isinstance(value, list):
        for item in value:
            if isinstance(item, str) and item.startswith("sha256:"):
                yield item
            else:
                yield from _record_refs(item)


def _artifact_text(data: bytes | None) -> tuple[str | None, str | None]:
    if data is None:
        return None, None
    try:
        return data.decode("utf-8"), "utf-8"
    except UnicodeDecodeError:
        return base64.b64encode(data).decode("ascii"), "base64"


def _artifacts(value: Any):
    if isinstance(value, dict):
        if "store" in value and "digest" in value:
            yield value
        else:
            for item in value.values():
                yield from _artifacts(item)
    elif isinstance(value, list):
        for item in value:
            yield from _artifacts(item)


def _predecessor(s: Any, subject: str) -> dict:
    # All predecessor content observed in the named prefix, not an inferred narrative extension.
    history = []
    last = None
    for n in range(s.n + 1):
        view = s.h.view(n)
        rev = view.rev(subject) if subject in view.structure.units else None
        if rev != last:
            history.append({"position": n, "rev": rev})
            last = rev
    return {"selection": "admitted-revision-transitions/1", "history": history,
            "nested_subject_only_cause": "UNKNOWN"}
