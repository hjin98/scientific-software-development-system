"""Validation step 3's authorization (Manual §8.3 step 3; catalogue §8.3 step 3; Phase F plan §3.1, step 4b-i).

Admission decides here and derivation supplies every fact, read from the trial extension (reading F10) or the
workflow at the request's base:
- the envelope names an obligation existing at the request's base, issued for the role that obligation's kind
  holds, and names that obligation's contract (R24) (``AUTH_ENVELOPE``); otherwise the binding authenticates
  nothing and nothing under it is salvaged;
- the bound role's template permits each record's kind and outcome (§12.3, ``AUTH_ROLE_KIND``);
- each record's actor meets the floors and policy qualifications of §3.5 (``AUTH_ACTOR``);
- an acceptance targets an effective subject, never a part (``AUTH_TARGET_PART``), never a ``REVOKED`` triple
  (``AUTH_TARGET_REVOKED``), never an ill-formed revision or one with a declared term ``ABSENT``
  (``AUTH_ILL_FORMED``);
- a supersession is authorized by the kind of what it supersedes (``AUTH_SUPERSEDES``).

An ``ADJUDICATION`` is admitted only if eligible: independent of its chain's root authors and of a class not lower
than its chain's (catalogue §5.10 (e), §12.4); an ineligible one is refused alone (``AUTH_ACTOR``), the rest of the
request judged as if it were absent (step 4b-ii).

A record declaring a transformation's frame is judged there: an acceptance against the frame's own structure and
triples (prospective tenure, step 4c-iii).

Step 5's per-record checks (``dependency``, step 4d) run in the same loop, so a refusal of either removes the
record before the trial is rebuilt.

A re-issue's resubmission (step 8g-ii, reading F74): when every record is a resubmission authentication matched to an
identity a ``REISSUE`` obligation at the base lists, the existence half is met by that obligation, and the envelope's
role is judged against the original obligation as derived at the original issue (plan check of 53216046 B1; re-check
of 25bd1d0d, B1 and note 1). Any other record citing ``reissue_of`` stays ``SCHEMA_UNSUPPORTED``.

A discriminating reading is refused ``READING_CONTRADICTION`` where it reads one outcome both ways under one reading,
and is admitted only at its class: R3, a human's, where a subject its failure is about is, or has been, D1 or D2
(§8.3 step 3, §6.6, §6.8; step 9e-ii, reading F109).

Not built yet, so refused as ``SCHEMA_UNSUPPORTED`` (fail closed, plan §3.1): product-scope acceptance, and
lifecycle-tier records, which reach the ledger only through the human-gated lifecycle path.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from ssds.derivation import (F, ROLE_TEMPLATES, Support, frame_state, is_reading, read_reading, role_permits,
                              supersession_target, triple_key, ungoverned_pem_subject)
from ssds.ledger.read import LIFECYCLE_TIER, SUPPORT_TIER

from .dependency import dependency_codes
from .request import REPORT_KINDS

#: Support-tier kinds only the principal of the same plan supersedes, by a record of the same kind (§12.5).
PRINCIPAL_SUPERSEDED = frozenset({"COORDINATION_DECISION", "MATERIALITY_RECLASSIFICATION"})


@dataclass(frozen=True)
class Authorization:
    ok: bool  # the envelope's obligation and role hold: never-lost salvage may proceed
    reasons: frozenset[str] = frozenset()  # request-level
    refused: tuple[tuple[str, tuple[str, ...]], ...] = ()
    alone: tuple[tuple[str, tuple[str, ...]], ...] = ()  # refused alone: the request is judged without them


def authorize(request: Mapping[str, Any], records: list[dict], trial: Any, base: Any,
              resubmitted: Mapping[str, Any] | None = None, classification: Any = None) -> Authorization:
    """``trial`` is the trial extension's ``Support`` with ``records`` admitted; ``base`` the workflow at the
    request's base position, or ``None`` when that position is not valid (``REF_BASE``); ``resubmitted`` the listed
    identities authentication matched (``Authentication.retained``); ``classification`` the held head's
    classification of a ``ssds-rules/3`` request's human-decision targets (gate-lift plan R186), None otherwise,
    which keeps R30's branch for every human decision."""

    binding = request.get("binding") or {}
    envelope = binding.get("envelope") if "envelope" in binding else None
    listed = frozenset(resubmitted or ())
    obligation = None
    if envelope is not None:
        originals = [resubmitted[_cited(r)] for r in records if _cited(r) in listed]
        if base is not None and records and len(originals) == len(records):
            obligation = originals[0].obligation  # one envelope, one original obligation (authentication matched)
        elif base is not None:
            obligation = next((o for o in base.obligations if o.id == envelope["obligation_id"]), None)
        if obligation is None or obligation.holder != envelope["role"] or envelope["role"] not in ROLE_TEMPLATES \
                or not _names_its_contract(envelope, obligation, base):
            return Authorization(False, frozenset({"AUTH_ENVELOPE"}))
    refused, alone = [], []
    for record in records:
        # step 5's per-record checks share this fixed point (step 4d): a refusal of either removes the record
        # a co-signer's attestation is the human's own record, authenticated by the co-signature: no role of the
        # envelope governs it (step 8d, reading F72; found building review 4f5caedb's N1)
        own = None if _cosigners(record, binding) else envelope
        codes = _record_codes(record, own, trial, base, obligation, listed, classification) \
            | dependency_codes(record, trial)
        if codes:
            refused.append((record["id"], tuple(sorted(codes))))
        elif record["kind"] == "ADJUDICATION" and not _adjudication_eligible(record, trial):
            alone.append((record["id"], ("AUTH_ACTOR",)))
    return Authorization(True, frozenset(), tuple(refused), tuple(alone))


def _names_its_contract(envelope: Mapping[str, Any], obligation: Any, base: Any) -> bool:
    """R24 (gate-lift plan §4.3): the envelope names its obligation's contract (§12.2), read at the base: an item's
    or a part's obligation names that item's unit, any other names its kind's system contract
    (``Workflow.contract_revision``). Only the identity: a revision amended between issue and base is step 7's
    ``OBLIGATION_CONTRACT_STALE`` (F36), which spares the request's never-lost records."""

    named = envelope.get("contract_revision")
    if not isinstance(named, Mapping):
        return False
    own = base.contract_revision(obligation)
    return named.get("unit") == own["unit"] if "unit" in own else named.get("system") == own["system"]


def _cosigners(record: Mapping[str, Any], binding: Mapping[str, Any]) -> bool:
    """``record`` is the co-signing human's unbound record under a co-signed task binding (authentication admitted
    only its ``LINEAGE_ATTESTATION`` of a record bound here, reading F72)."""

    human = binding.get("human") if "envelope" in binding else None
    return isinstance(human, Mapping) and record.get("actor") == human.get("actor") \
        and record.get("actor_class") == "HUMAN" and record.get("binding") is None


def _cited(record: Mapping[str, Any]) -> Any:
    provenance = record.get("provenance")
    return provenance.get("reissue_of") if isinstance(provenance, Mapping) else None


def _adjudication_eligible(record: dict, trial: Any) -> bool:
    """Catalogue §5.10 (e): independent of the authors at its chain's root, by the one classification (its
    ``nonind``), and of a class not lower than its chain's (a human where the chain is R3, §12.4)."""

    if trial.j.nonind(record["id"]):
        return False
    challenge = (record["target"] or {}).get("record")
    return record["actor_class"] == "HUMAN" or not trial.j.chain_needs_human(challenge)


def _record_codes(record: dict, envelope: Mapping[str, Any] | None, trial: Any, base: Any, obligation: Any,
                  listed: frozenset = frozenset(), classification: Any = None) -> set[str]:
    kind = record["kind"]
    if kind in LIFECYCLE_TIER:
        return {"AUTH_ROLE_KIND"} if envelope is not None else {"SCHEMA_UNSUPPORTED"}
    codes: set[str] = set()
    if envelope is not None and not role_permits(envelope["role"], kind, record.get("outcome")):
        codes.add("AUTH_ROLE_KIND")
    resubmission = isinstance(record.get("provenance"), dict) and "reissue_of" in record["provenance"] \
        and record["provenance"]["reissue_of"] not in listed  # a listed one is step 8g-ii's (F74)
    if kind == "PRODUCT_SCOPE_ACCEPTANCE" or resubmission:
        # not built: the product-scope authority policy designates (§3.5; plan review 8a41539 B4); a re-issue's resubmission,
        # other than the listed one step 8g-ii's Dispatcher makes, under the re-issued task's envelope (review 8d274c4
        # B2; reading F74)
        codes.add("SCHEMA_UNSUPPORTED")
        return codes
    if not trial.qualified(record, trial.j.domain_of(record)):
        codes.add("AUTH_ACTOR")
    from ssds.derivation.coverage_requests import is_coverage
    if is_coverage(obligation) and kind == 'TASK_RESULT':
        from ssds.derivation import Workflow
        framed = _in_frame(record, trial)
        if framed is None or not Workflow(framed).coverage_requests.result_reader(obligation, record)['eligible']:
            codes.add('AUTH_ACTOR')
    if record["actor_class"] != "HUMAN" and trial.a.disposition_needs_human(record):
        codes.add("AUTH_ACTOR")  # §6.8: disposing of a D1/D2 failure is R3, a human's (reading F101)
    if is_reading(record):
        codes |= _reading_codes(record, trial)
    if kind == "IMMATERIALITY" and not _immateriality_actor(record, trial, obligation):
        codes.add("AUTH_ACTOR")
    if kind == "CUSTODY_ENUMERATION" and not _custody_actor(record, trial):
        codes.add("AUTH_ACTOR")
    if kind == "AVAILABILITY" and not _availability_actor(record, trial):
        codes.add("AUTH_ACTOR")
    if kind == "HUMAN_DECISION" and (classification is None
                                     or classification.is_control((record.get("target") or {}).get("obligation"))):
        # R30 (gate-lift L3d): only a human's ACCEPT or REJECT of a memory uncertainty, no supersession (the latest
        # answer counts); every other human decision stays unsupported. Its actor, an authenticated human, is the
        # human floor's (``qualified``: AUTH_ACTOR), and a task's envelope binds only its agent's records. On
        # ssds-rules/3 only a control family's target takes this branch; every other target's codes are R186's
        # table, in step 7 (``Legality``)
        if record.get("outcome") not in ("ACCEPT", "REJECT"):
            codes.add("SCHEMA_UNSUPPORTED")
        if record.get("supersedes"):
            codes.add("AUTH_SUPERSEDES")
    if kind == "CHECK_EXECUTION" and not _runner_actor(record, trial):
        codes.add("AUTH_ACTOR")  # a designated runner's (R22), read as F117 reads AVAILABILITY's
    if kind == "PLAN_ACCEPTANCE" and record.get("outcome") == "ACCEPTED" and trial.j.nonind(record["id"]):
        codes.add("AUTH_ACTOR")  # independent of the contract's author lineage (§11.2, §12.3; C6, SD-154)
    if kind in ("ACCEPTANCE", "LEGACY_ACCEPTANCE"):
        # a legacy import "supplies the acceptance for that (subject, scope_id, rev)" (§19.2), so it meets the same
        # target rules, on a subject the protocol it imports governs (review c80fc6a B1)
        codes |= _acceptance_target(record, _in_frame(record, trial))
        subject = (record.get("target") or {}).get("subject")
        if kind == "LEGACY_ACCEPTANCE" and isinstance(subject, str) and trial.s.mode(subject) != "LEGACY" \
                and not ungoverned_pem_subject(trial.s, subject):
            # R13 (gate-lift L2a): an UNGOVERNED PEM subject's publication is a LEGACY_ACCEPTANCE (§16.11 (a)),
            # admitted only while the ruleset in force pins the reader (C3); it never enters ACC(s) (§19.1)
            codes.add("AUTH_VERSION")
        if isinstance(subject, str) and trial.s.view.structure.kind(subject) == "EXTERNAL":
            codes.add("REF_TARGET")  # an EXTERNAL subject is accepted through its imports alone (Phase G plan GR36)
    if kind in ("EXTERNAL_ACCEPTANCE", "EXTERNAL_CONSULTATION"):
        codes |= _external_codes(record, trial)
    if any(not _supersession_authorized(record, x, envelope, trial, base, obligation)
           for x in record.get("supersedes") or []):
        codes.add("AUTH_SUPERSEDES")
    if any(_supersession_unbuilt(x, trial) for x in record.get("supersedes") or []):
        codes.discard("AUTH_SUPERSEDES")
        codes.add("SCHEMA_UNSUPPORTED")
    return codes


def _reading_codes(record: dict, trial: Any) -> set[str]:
    """A discriminating reading at step 3 (reading F109): ``READING_CONTRADICTION`` where its two readings are the
    same and the two outcomes on ``F(a⁻)`` identical; ``AUTH_ACTOR`` for a non-human where its class is R3."""

    r = read_reading(record["id"], record)
    s, a = trial.s, trial.a
    if not r.well_formed or r.failure not in s.records:
        return set()  # steps 1 and 2 refuse it
    codes = set()
    failing = a.failing_outputs(r.failure)
    if r.pass_reading == r.fail_reading and r.passing in s.records and r.failing in s.records \
            and a.restricted(r.passing, failing) == a.restricted(r.failing, failing):
        codes.add("READING_CONTRADICTION")  # one outcome cannot be read both ways under one reading (§6.6)
    if record["actor_class"] != "HUMAN" and a.needs_r3(r.failure):
        codes.add("AUTH_ACTOR")  # R3: the candidate-own exception is failed closed (F108)
    return codes


def _immateriality_actor(record: dict, trial: Any, obligation: Any) -> bool:
    """§3.4's "owner's qualified actor" (reading F101): for each failure it names, the claim domain's policy owner,
    or the actor bound to that failure's ``ADJUDICATE_DISAGREEMENT``, the obligation the owner holds (§10.2)."""

    s = trial.s
    for x in (record.get("target") or {}).get("records") or []:
        if x not in s.records:
            return False
        owner = s.policy.get(trial.j.domain_of(s.record(x)), "owner", None)
        bound = obligation is not None and obligation.kind == "ADJUDICATE_DISAGREEMENT" \
            and obligation.target.get("record") == x
        if record["actor"] != owner and not bound:
            return False
    return True


def _custody_actor(record: dict, trial: Any) -> bool:
    """An enumeration is its class's (reading F102): ``target.runner`` names an ``EXTERNAL_CUSTODY`` class the policy
    in force designates, whose keys include the signing key, the actor's ``@<key id>``."""

    runner = trial.s.policy.runners.get((record.get("target") or {}).get("runner"))
    key = str(record.get("actor", "")).rsplit("@", 1)[-1]
    return runner is not None and runner.kind == "EXTERNAL_CUSTODY" and key in runner.keys


def _availability_actor(record: dict, trial: Any) -> bool:
    """``AVAILABILITY``'s producers (SD-82; reading F117): a human, or a designated runner, a machinery actor whose
    signing key, its ``@<key id>``, some runner class the policy in force designates holds, on a digest the ledger
    does not store: a ``LEDGER`` object is always available (§21.4), and no runner could restore one it marked
    unavailable (SD-129 (ii))."""

    if record.get("actor_class") == "HUMAN":
        return True
    key = str(record.get("actor", "")).rsplit("@", 1)[-1]
    digest = (record.get("target") or {}).get("digest")
    if any(digest in e.objects for e in trial.s.h.chain.entries):
        return False
    return record.get("actor_class") == "MACHINERY" and any(key in c.keys for c in trial.s.policy.runners.values())


def _runner_actor(record: dict, trial: Any) -> bool:
    """A designated runner: a machinery actor whose signing key, its ``@<key id>``, some runner class the policy in
    force designates holds (gate-lift R22; as F117 reads ``AVAILABILITY``'s machinery producer)."""

    key = str(record.get("actor", "")).rsplit("@", 1)[-1]
    return record.get("actor_class") == "MACHINERY" and any(key in c.keys for c in trial.s.policy.runners.values())


def _supersession_unbuilt(superseded: str, trial: Any) -> bool:
    """A supersession whose authority needs an owner not built yet: a conditional supersession target (§5.10 (b))
    or the plan of a principal's decision (plan review 8a41539 B2)."""

    s = trial.s
    if superseded not in s.records:
        return False
    x = s.record(superseded)
    return x["kind"] in PRINCIPAL_SUPERSEDED or (x["kind"] in SUPPORT_TIER and x["kind"] not in REPORT_KINDS
                                                and supersession_target(x) is None)  # a conditional target


def _in_frame(record: dict, trial: Any) -> Any:
    """The trial in the record's declared frame: the admitted trial, or ``X``'s frame state in it, read at the
    frame's own structure and triples (prospective tenure, catalogue §7.4-§7.5; 4c-iii). ``None`` when ``X``'s
    frame does not exist, so nothing in it is effective."""

    frame = record["frame"]
    if frame == "ADMITTED":
        return trial
    state = frame_state(trial.s.h, trial.s.n, frame["transformation"], trial.s)
    return Support(state) if state is not None else None


#: The consultation outcomes that must supersede every standing consultation of their triple (Manual §20.2).
ADVERSE_CONSULTATION = frozenset({"NOT_ACCEPTED", "FORK", "ROLLBACK", "RETIRED"})


def _external_codes(record: dict, trial: Any) -> set[str]:
    """Phase G plan §3.7 8c-ii (GR36-GR38). Either kind targets the current triple of an ``EXTERNAL`` subject (an
    import, not one in ``UNCLASSIFIED`` mode). An adverse consultation supersedes exactly the consultations of its
    triple that act and that nothing else supersedes; any other names none (mandatory supersession, §20.2). An
    ``ACCEPTED`` or ``NOT_ACCEPTED`` consultation names exactly the git of its subject's local pin as ``repository``
    (gate-lift plan R170, ``REF_TARGET``). An import's basis names its subject's content and an acting, unsuperseded
    ``ACCEPTED`` consultation of its triple."""

    s = trial.s
    codes = _acceptance_target(record, trial)
    target = record["target"]
    subject = target.get("subject")
    if not codes and (s.view.structure.kind(subject) != "EXTERNAL"
                      or record["kind"] == "EXTERNAL_ACCEPTANCE" and s.mode(subject) == "UNCLASSIFIED"):
        codes.add("REF_TARGET")
    if record["kind"] == "EXTERNAL_CONSULTATION":
        if not codes and record["outcome"] in ("ACCEPTED", "NOT_ACCEPTED"):
            # the link (gate-lift plan R170; A11 §4.8): a subject-reading consultation names exactly the git of the
            # local pin of the current triple's subject, fixed above by _acceptance_target; a unit pinned without git
            # has no repository identity to match (GR37 builds no such consultation). REF_TARGET is overloaded here:
            # beside "not an EXTERNAL subject" it means "not this pin's repository", its consumer the Dispatcher's link
            pins = [t.to_json() for t in s.view.structure.units[subject].scope if t.is_pin]
            if len(pins) != 1 or "git" not in pins[0] or record["fields"].get("repository") != pins[0]["git"]:
                codes.add("REF_TARGET")
        standing = sorted(c for c in s.of_kind("EXTERNAL_CONSULTATION") if c != record["id"]
                          and s.record(c)["target"] == target and s.acts(c)
                          and not [x for x in s.supersessions.get(c, []) if x != record["id"]])
        named = sorted(record.get("supersedes") or [])
        if (named != standing) if record["outcome"] in ADVERSE_CONSULTATION else named:
            codes.add("AUTH_SUPERSEDES")
        return codes
    cited = [e["target"].get("record") for e in record["basis"] if e["mode"] == "record"]
    if not any(c in s.records and s.record(c)["kind"] == "EXTERNAL_CONSULTATION"
               and s.record(c)["outcome"] == "ACCEPTED" and s.record(c)["target"] == target and trial.base(c) != F
               for c in cited):
        codes.add("REF_RECORD")
    if not any(e["mode"] == "content" and e["target"] == {"unit": subject, "rev": target.get("rev")}
               for e in record["basis"]):
        codes.add("REF_REVISION")
    return codes


def _acceptance_target(record: dict, trial: Any) -> set[str]:
    if trial is None:
        return {"AUTH_TARGET_NOT_EFFECTIVE"}  # its frame does not exist (§7.4)
    s = trial.s
    target = record["target"]
    subject = target.get("subject")
    units = s.view.structure.units
    if not isinstance(subject, str) or subject not in units:
        return {"AUTH_TARGET_NOT_EFFECTIVE"}  # SD-68
    if not units[subject].subject:
        return {"AUTH_TARGET_PART"}
    if s.status1(triple_key(subject, target.get("scope_id"), target.get("rev"))) == "REVOKED":
        return {"AUTH_TARGET_REVOKED"}
    if (subject, target.get("scope_id"), target.get("rev")) != tuple(s.subject_triple(subject)):
        # the current tenure, read as the subject's current triple (plan review 8a41539 B3; SD-68)
        return {"AUTH_TARGET_NOT_CURRENT"}
    if not s.s0.well_formed(subject) or s.s0.absent_term(subject):
        return {"AUTH_ILL_FORMED"}
    return set()


def _supersession_authorized(record: dict, superseded: str, envelope: Mapping[str, Any] | None, trial: Any,
                             base: Any, obligation: Any) -> bool:
    """Catalogue §8.3 step 3, "supersession authority, by the kind of x": a report only by its raiser; a
    coordination decision or materiality reclassification only by the principal of the same plan, with a record
    of the same kind; every other support-tier record only by a record of the same kind on the same target that
    is its own author's reassessment or the owner's, independent (§5.10 (a)); nothing else is ever superseded."""

    s = trial.s
    if superseded not in s.records:
        return False
    x = s.record(superseded)
    if x["kind"] == "EXTERNAL_CONSULTATION":  # only Admission's mandatory supersession (§8.3 step 3; GR38)
        return record["kind"] == x["kind"] and record["outcome"] in ADVERSE_CONSULTATION and record["target"] == x["target"]
    if x["kind"] not in SUPPORT_TIER:  # challenge-tier, observation, admission and lifecycle: never
        return False
    if x["kind"] in REPORT_KINDS:
        return record["actor"] == x["actor"]
    if record["kind"] != x["kind"]:
        return False
    if x["kind"] in PRINCIPAL_SUPERSEDED:
        return False  # the same plan's principal: the plan's identity owner is not built (refused unsupported)
    target = supersession_target(x)
    if target is None or supersession_target(record) != target:
        return False
    if x["kind"] == "RECONSTRUCTION_PROPOSAL" and "status" in x["fields"]:
        return record["actor"] == x["actor"]  # §19.3: only the status proposal's own author supersedes it
    if record["actor"] != x["actor"] and record["actor"] != trial.j.owner(x):
        return False
    return not trial.j.nonind(record["id"])


__all__ = ["Authorization", "PRINCIPAL_SUPERSEDED", "authorize"]
