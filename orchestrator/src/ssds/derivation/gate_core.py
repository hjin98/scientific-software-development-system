"""Named-prefix gate projections: historical preview and source-complete /1.

This S3 owner projects recorded facts, never scientific completeness or gate force.
The Interface verifies retained qualification outside derivation before presenting /1.
"""
from __future__ import annotations

import json
import base64
from typing import Any
from ssds.ledger.read import SUPPORT_TIER

from . import queries

CORE_FORMAT = "ssds-gate-core/1"
PREVIEW_FORMAT = "ssds-gate-preview/pre-source"
DISCLOSURE_SLOTS = ("claims", "findings", "delegate_returns", "null_envelope", "variant_search", "tension_search",
                    "choices", "retention", "unverified_assumptions", "revision_assessments")


def _shown(value: Any) -> Any:
    """A record as /1 displays it: a trust root's human key is the identity recorded beside it (a loss record carries
    them all), never its key text, which the unchanged secret check would refuse (SD-285). The record keeps its bytes."""

    if isinstance(value, dict):
        out = {k: _shown(v) for k, v in value.items()}
        if isinstance(value.get("public_key"), str) and isinstance(value.get("id"), str):
            from ssds.ledger.signatures import SignatureError, human_key_id
            try:
                if human_key_id(value["public_key"]) == value["id"]:
                    out["public_key"] = value["id"]
            except SignatureError:
                pass  # no human key line: shown as recorded
        return out
    return [_shown(v) for v in value] if isinstance(value, list) else value


def _section(selector: str, rows: list[dict], population: set[str]) -> dict:
    return {"coverage": {"selection": selector, "state": "COMPLETE", "population": sorted(population), "omitted": []},
            "rows": rows}


def gate_preview(w: Any, obligation: Any, head: dict[str, Any], interpretation_ref: Any = None) -> dict:
    """Historical slice-1 representation; never relabel retained signed bytes."""
    return _projection(w, obligation, head, interpretation_ref)


def gate_core(w: Any, obligation: Any, head: dict[str, Any], qualification_ref: str,
              interpretation_ref: Any = None) -> dict:
    """Frozen detailing §4 /1, with explicit complete source adapters.

    qualification_ref names the caller's retained receipt, whose cryptographic
    replay belongs to the qualified presentation/Admission boundary, not S3.
    """
    if w.s.h.checkpoint_key(w.s.n)['schema'] != 2 or w.s.h.ruleset(w.s.n)['system'] != 'ssds-rules/4':
        raise ValueError('source-complete gate core requires activated schema-2 /4')
    from ssds.ledger.read import is_digest, slot_value_ok
    if interpretation_ref is not None and not slot_value_ok('claims', {'ref': interpretation_ref}):
        raise ValueError('interpretation must be a typed content reference')
    if not is_digest(qualification_ref) or set(head) != {'label', 'position', 'digest', 'qualification'} \
            or head['label'] != 'QUALIFIED' or head['qualification'] != 'QUALIFIED' \
            or type(head['position']) is not int or head['position'] < 0 \
            or head['position'] != w.s.n or head['digest'] != w.s.h.chain.entries[w.s.n].digest:
        raise ValueError('source-complete gate core requires an exact qualified head and receipt')
    from .missing_records import missing_records
    source = missing_records(w, obligation.target['subject'])
    return _projection(w, obligation, head, interpretation_ref, source, qualification_ref)


def _projection(w: Any, obligation: Any, head: dict[str, Any], interpretation_ref: Any = None,
                missing: dict | None = None, qualification_ref: str | None = None) -> dict:
    """All available recorded sections, without inventing the SD-255 import.

    COMPLETE denotes only the stated finite recorded-source selection. Native homes,
    scientific coverage and absent/untyped source fields stay explicitly unknown.
    No rendering, disk, network, transient index or new authoritative state is read.
    """
    if obligation.kind != "GATE":
        raise ValueError("a gate preview requires a GATE obligation")
    s, d = w.s, w.d
    from .missing_records import retained_objects
    available = retained_objects(s) if missing is not None else s.h.objects
    subject = obligation.target["subject"]["subject"]
    revision = s.view.structure.kind(subject) in ("D1", "D2") and s.mode(subject) == "NATIVE"
    selected: set[str] = set()

    def source(rid: str, slot: str | None = None, entry: Any = None) -> dict:
        selected.add(rid)
        return {"source_record": rid, "source_slot": slot, "source_entry": entry, "asserter": s.record(rid)["actor"]}

    required = [_required_row(row) for row in w.briefing.required_evidence(subject)]
    if missing is not None:
        selected.update(row['source']['record'] for row in missing['sources'] if 'record' in row['source'])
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
                earlier.append({**source(rid), "record": rec, "run": s.runs.named(rid, subject),
                                **({'core_format': retained_core_format(s, rec)} if missing is not None else {})})
    # Existing history/work/tension selectors supply the source population; follow explicitly cited records.
    selected |= {r["record"] for r in queries.history(w, subject) if r.get("record") in s.records}
    for rid in s.of_kind("TASK_RESULT"):
        binding = s.record(rid).get("binding") or {}
        named = binding.get("obligation")
        bound = w.binding_index().get(named)
        if bound is not None and subject in w.briefing.work(bound).subjects:
            selected.add(rid)
    if missing is not None:
        adverse_ids |= {rid for rid in selected if s.record(rid)['kind'] in state_kinds}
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
    # /1 (C1 addendum §4.1-§4.2, SD-285): an artifact row is a reference only; no member carries retained bytes,
    # which inspection resolves under §4.3. An already retained earlier core reached by the scan gets an ordinary
    # reference row after every current row, never an inline or recursive expansion. The historical preview keeps
    # its slice-1 rows with the retained text.
    reference = missing is not None
    historical_cores = {s.record(rid)['target']['core'] for rid in selected
                        if s.record(rid)['kind'] == 'GATE_DECISION'} if reference else set()
    disclosures, earlier_cores = [], []

    def artifact(rid: str, ref: dict, data: bytes | None) -> None:
        row = {**source(rid), "artifact_ref": ref}
        if not reference:
            text, encoding = _artifact_text(data)
            row.update({"retained_text": text, "retained_encoding": encoding})
        row["source_state"] = "RETAINED_UNTYPED" if data is not None else "UNKNOWN"
        (earlier_cores if ref["digest"] in historical_cores else disclosures).append(row)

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
                 if digest in available]
        for ref in refs:
            artifact(rid, ref, available.get(ref["digest"]) if ref.get("store") == "LEDGER" else None)
    if missing is not None:
        shown_artifacts = {(row['source_record'], row['artifact_ref']['digest'])
                           for row in disclosures + earlier_cores if 'artifact_ref' in row}
        for row in missing['sources']:
            ref = row['source']
            if 'record' not in ref:
                continue
            for digest in row['objects']:
                if (ref['record'], digest) in shown_artifacts:
                    continue
                artifact(ref['record'], {'store': 'LEDGER', 'digest': digest}, available.get(digest))
    disclosures += earlier_cores
    rules = dict(s.h.ruleset(s.n))
    result = {
        "format": CORE_FORMAT if missing is not None else PREVIEW_FORMAT,
        "context": {**s.h.checkpoint_key(s.n), "genesis": s.h.chain.entries[0].digest,
                    "head": dict(head), "frame": {"transformation": s.frame.x.id} if s.frame else "ADMITTED",
                    "protocol": rules.get("doctrine"), "subject": obligation.target["subject"],
                    "gate": obligation.target["gate"], "run": list(run) if revision and run else None,
                    **({'qualification_ref': qualification_ref} if missing is not None else {})},
        "required_evidence": _section("required-evidence/1", required, evidence_ids),
        "revision_assessments": _section("counting-revision-results/1", revisions, set(counting)),
        "adverse_and_states": {**_section("carried-and-state-readers/1", adverse, adverse_ids),
                               "blocked": blocked, "tensions": tensions},
        "disclosures": _section("selected-records-and-reachable-citations/1", disclosures, selected),
        "earlier_decisions": _section("identical-triple-earlier-enactments/1", earlier,
                                      {row["source_record"] for row in earlier}),
        "missing_records": missing if missing is not None else
                           {"state": "UNIMPLEMENTED", "owner": "SD-255", "coverage": "UNKNOWN"},
        "interpretation_ref": interpretation_ref,
    }
    # Isolate caller mutations from the prefix and from other consumers of this projection.
    return json.loads(json.dumps(_shown(result) if reference else result, ensure_ascii=False))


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


def _required_row(row: dict) -> dict:
    """Explicit Briefing.required_evidence adapter; reader drift blocks /1."""
    keys = ('obligation', 'claim', 'spec', 'holds', 'status', 'via', 'records')
    if set(row) != set(keys):
        raise ValueError('required-evidence adapter shape changed')
    allowed = {'assessment', 'outcome', 'status', 'current', 'reason', 'failing_outputs'}
    if any(set(record) - allowed or not {'assessment', 'outcome', 'status'} <= set(record)
           for record in row['records']):
        raise ValueError('required-evidence assessment adapter shape changed')
    return {key: row[key] for key in keys}


def retained_core_format(state: Any, record: dict) -> str | None:
    if record['kind'] != 'GATE_DECISION':
        return None
    from .missing_records import retained_json
    value = retained_json(state, record['target']['core'])
    return value.get('format') if isinstance(value, dict) and isinstance(value.get('format'), str) else None


def gate_core_basis(core: dict) -> list[dict]:
    """All /1 displayed supports/counting results, then other records as identity."""
    if core.get('format') != CORE_FORMAT:
        raise ValueError('a source-complete basis requires ssds-gate-core/1')
    out = gate_preview_basis(core)
    known = {entry['target'].get('record') for entry in out}
    ids = {row['source']['record'] for row in core['missing_records']['sources'] if 'record' in row['source']}
    out.extend({'mode': 'identity', 'target': {'record': rid}, 'class': 'EXACT'} for rid in sorted(ids - known))
    return out


def gate_material_projection(core: dict) -> dict:
    """A14: only the material source/evidence projection, no head/cache metadata."""
    return {'missing_records': core['missing_records'], 'required_evidence': core['required_evidence']}


def reconstruct_gate_core(workflow: Any, core: dict) -> tuple[Any, dict]:
    """Rebuild every /1 row at H0/frame; altered or omitted data cannot pass."""
    from .workflow import Workflow
    from .frames import frame_state
    from .support import Support
    try:
        if core.get('format') != CORE_FORMAT:
            raise ValueError('unrecognized source-complete gate core')
        context = core['context']
        position = context['position']
        if type(position) is not int or not 0 <= position <= workflow.s.n:
            raise ValueError('rendering position is outside the held prefix')
        named = Workflow.historical(workflow.s.h, position)
        frame = context['frame']
        if frame != 'ADMITTED':
            if not isinstance(frame, dict) or set(frame) != {'transformation'}:
                raise ValueError('invalid rendering frame')
            state = frame_state(workflow.s.h, position, frame['transformation'], named.s)
            if state is None:
                raise ValueError('rendering frame unavailable')
            named = Workflow(Support(state))
        obligation = named.required_gate({'subject': context['subject'], 'gate': context['gate']})
        if obligation is None:
            raise ValueError('no gate at the named rendering target')
        expected = gate_core(named, obligation, context['head'], context['qualification_ref'], core['interpretation_ref'])
        if json.dumps(expected, sort_keys=True, ensure_ascii=False, separators=(',', ':')) != \
                json.dumps(core, sort_keys=True, ensure_ascii=False, separators=(',', ':')):
            raise ValueError('source-complete core differs from named-prefix reconstruction')
        return named, expected
    except (KeyError, TypeError, AttributeError, IndexError) as error:
        raise ValueError('malformed source-complete core') from error
