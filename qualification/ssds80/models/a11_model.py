"""Manual amendment A11 (proposed, revision 1): offered-candidate intake, reconstruction status and units crossing
modes, the repository identity a ledger declares, and the project-memory foreign predicate (SD-134).

Governing SSDP version: 7.2.1. Design evidence only (DS-001). The production code never imports this module, and
run_models.py does not run it: A11 is a proposal, and its cases are run by a throwaway runner until it is accepted.

Each function is the rule the proposal's Manual text states, reduced to the facts the cases vary. A ``reading``
argument other than ``"settled"`` selects a rejected design the cases refute (``refutes`` in the case module):

* point 1, offers (proposal §4.1-§4.3): who may record an offer and against which base; which dispositions apply;
  the integration condition: a candidate whose result names an offer in its closed ``offers`` field integrates
  only while an independent ``ABSORB`` of that offer stands and no adverse disposition of it stands. Content the
  result does not name is the carrier's own authored work; the review brief lists offers whose blobs the
  candidate's change (``B`` to ``C``) shares, as a labelled signal. Rejected readings: ``content`` (revision 0:
  carrying detected by matching blobs, which latches), ``reconcile_permits`` (revision 0: ``RECONCILE`` permits),
  ``discharged`` (any standing disposition permits);
* point 2, reconstruction status (§4.4-§4.6): the minimum over the standing status records on the subject's
  triple by authenticated humans qualified for its domain or designated for its cutover decision, carried across a
  revision change along current ``EDITORIAL``, ``REPRESENTATION`` or ``MIGRATION`` equivalences read in either
  direction, never across a scope change; cutover condition 1 read in the integrating state. Units crossing
  modes, every unit transition in frame ``id(X)``;
* point 3, repository identity (§4.7-§4.8): the list in force at the consulted ledger's qualified head; after a
  ``PROJECT_FORK``, neither the fork's list nor any later list shares an identity with any list in force before
  a fork; a link failure is recorded as ``NOT_ACCEPTED``;
* point 4, the foreign predicate (§4.9): the root's ``repository`` against the ledger's declared list, exact.
"""

from __future__ import annotations

ORDER = {"OPAQUE": 0, "PARTIAL": 1, "RECONSTRUCTED": 2}
OFFER_OUTCOMES = {"ABSORB", "RECONCILE", "SPLIT", "RETAIN_AS_EVIDENCE", "REJECT"}
ADVERSE = OFFER_OUTCOMES - {"ABSORB"}          # §5.10 (a): every disposition other than ABSORB
MEANING_PRESERVING = {"EDITORIAL", "REPRESENTATION", "MIGRATION"}

# ---------------------------------------------------------------- point 1: offers


def record_offer(producer: str, admitted_heads, ancestors, candidate=None, task_base=None):
    """producer: HUMAN, DISPATCHER or AGENT. admitted_heads: [(position, commit)] in order; ancestors: commits the
    offered commit descends from. Returns (code, base commit)."""
    if producer == "AGENT":
        return "AUTH_ROLE", None
    if producer == "DISPATCHER":
        return "ADMIT", candidate if candidate is not None else task_base
    found = [c for _, c in admitted_heads if c in ancestors]
    return ("ADMIT", found[-1]) if found else ("REF_BASE", None)


def blobs_given(base_tree: dict, tree: dict) -> dict:
    """path -> blob a change from base_tree to tree adds or changes (a removal gives no blob)."""
    return {p: b for p, b in tree.items() if base_tree.get(p) != b}


def offer_disposition(outcome: str) -> str:
    return "ADMIT" if outcome in OFFER_OUTCOMES else "REF_OUTCOME"


def shared_offers(candidate_change: dict, offers: dict) -> set:
    """The review brief's signal (§16.5): offers whose offered change shares a blob, at the same path, with the
    candidate's change from B to C. A pointer only; it conditions nothing."""
    return {o for o, ch in offers.items() if any(candidate_change.get(p) == b for p, b in ch.items())}


def standing(d: dict) -> bool:
    """A disposition stands: an adverse one by existence; ABSORB only when independent (an attested human, since an
    offer's authors are unknown, §5.10 (b), (f))."""
    if d.get("superseded"):
        return False
    return d["outcome"] != "ABSORB" or (d["human"] and d["attested"])


def integration(candidate_change: dict, offers: dict, dispositions: dict, named=frozenset(),
                reading: str = "settled") -> str:
    """named: the result's closed ``offers`` field. dispositions: offer id -> [{outcome, human, attested,
    superseded}]."""
    if reading == "content":
        checked = shared_offers(candidate_change, offers)
    else:
        if any(o not in offers for o in named):
            return "REF_TARGET"
        checked = set(named)
    for o in checked:
        outs = {d["outcome"] for d in dispositions.get(o, []) if standing(d)}
        if reading == "discharged":
            ok = bool(outs)
        elif reading == "reconcile_permits":
            ok = bool(outs & {"ABSORB", "RECONCILE"}) and not outs & {"SPLIT", "RETAIN_AS_EVIDENCE", "REJECT"}
        else:
            ok = "ABSORB" in outs and not outs & ADVERSE
        if not ok:
            return "REF_INTAKE"
    return "ADMIT"


def classification_target(target: dict, offers, reading: str = "settled") -> str:
    """SD-70 fixed the target to {paths} or a delta; A11 adds {offer}."""
    if set(target) == {"offer"}:
        if reading == "sd70":
            return "REF_TARGET"
        return "ADMIT" if target["offer"] in offers else "REF_TARGET"
    return "ADMIT" if set(target) in ({"paths"}, {"delta"}) else "REF_TARGET"


def intake_step(classified: bool, disposition_stands: bool) -> str | None:
    """S-3's steps for an offer, which always exists: investigate, then dispose, then discharged (None)."""
    if disposition_stands:
        return None
    return "dispose" if classified else "investigate"


# ---------------------------------------------------------------- point 2: reconstruction status


def status(records, triple, equivalences=frozenset(), qualified=frozenset(), reading: str = "settled") -> str:
    """records: [{actor, human, triple (s, scope_id, rev), status, superseded, position}]; triple: the subject's
    triple in the state read. equivalences: {(s, rev_a, rev_b, class)} current and unvetoed, read in either
    direction. qualified: the humans policy qualifies for the domain's acceptance or designates for the cutover."""
    s, scope, rev = triple

    def reaches(r_from):
        if r_from == rev:
            return True
        if reading == "triple_only":
            return False
        seen, frontier = {r_from}, [r_from]
        while frontier:
            r = frontier.pop()
            for (u, a, b, cls) in equivalences:
                if u != s or cls not in MEANING_PRESERVING:
                    continue
                nxt = b if a == r else (a if b == r and reading != "forward_only" else None)
                if nxt is not None and nxt not in seen:
                    if nxt == rev:
                        return True
                    seen.add(nxt)
                    frontier.append(nxt)
        return False

    def counts(x):
        if x.get("superseded"):
            return False
        if reading != "any_record" and not (x["human"] and x["actor"] in qualified):
            return False
        xs, xscope, xrev = x["triple"]
        return xs == s and xscope == scope and reaches(xrev)

    live = [x for x in records if counts(x)]
    if not live:
        return "OPAQUE"
    if reading == "latest":
        return max(live, key=lambda x: x["position"])["status"]
    return min((x["status"] for x in live), key=ORDER.get)


def condition_1(records_at_integration, records_at_base, triple, minimum, qualified, reading: str = "settled"):
    """Cutover condition 1, on the pre-cutover triple, in the integrating state (not at the carrier's base)."""
    recs = records_at_base if reading == "at_base" else records_at_integration
    return ORDER[status(recs, triple, qualified=qualified)] >= ORDER[minimum]


def unit_move(src_mode: str, dst_mode: str, rec, reading: str = "settled", **facts) -> str:
    """A transformation moving unit u from subject S (src_mode) to subject T (dst_mode).

    rec: None or {from, to, frame} for u. facts: release (a LEGACY_RELEASE of u's scope by p's owner),
    domain_release (the old domain owner's release when T's domain differs; fail-closed under SD-111),
    domain_changes, source_status_ok (condition 1 on S's pre-move triple against T's domain minimum), equivalence
    (2), acceptance_of_T_new (3), quiescence (5), gate (6), rollback (a human-gated rollback naming the resumed
    baseline)."""
    if src_mode == dst_mode:
        return "ADMIT"
    if rec is None:
        return "STRUCT_MODE_MIXED"
    if (rec["from"], rec["to"]) != (src_mode, dst_mode):
        return "REF_TARGET"
    if reading == "record_suffices":
        return "ADMIT"
    if rec["frame"] != "X" and reading != "frame_native_only":
        return "ENACTMENT_FRAME"
    if facts.get("domain_changes") and not facts.get("domain_release"):
        return "STRUCT_DOMAIN_RELEASE"
    if src_mode.startswith("LEGACY") and not facts.get("release"):
        return "ENACTMENT_RELEASE"
    if src_mode == "NATIVE":
        if not dst_mode.startswith("LEGACY"):
            return "ENACTMENT_ROLLBACK"      # §19.7 rolls back only to LEGACY(p): no process to resume
        if not facts.get("rollback"):
            return "ENACTMENT_ROLLBACK"
    if dst_mode == "NATIVE":
        if rec["frame"] != "X":
            return "ENACTMENT_FRAME"
        c1 = facts.get("part_status_ok", False) if reading == "read_for_part" else facts.get("source_status_ok")
        conds = (c1, facts.get("equivalence"), facts.get("acceptance_of_T_new"), facts.get("quiescence"),
                 facts.get("gate"))
        if not all(conds):
            return "ENACTMENT_CUTOVER"
    return "ADMIT"


# ---------------------------------------------------------------- point 3: repository identity


def declared(chain, upto: int):
    """chain: [(position, kind, fields)] lifecycle entries: GENESIS {repositories?}, REPOSITORY_IDENTITY
    {repositories}, PROJECT_FORK {project, repositories}. The list in force at position upto."""
    current = ()
    for pos, kind, f in chain:
        if pos > upto:
            break
        if kind == "GENESIS":
            current = tuple(f.get("repositories", ()))
        elif kind in ("REPOSITORY_IDENTITY", "PROJECT_FORK"):
            current = tuple(f["repositories"])
    return current


def forbidden(chain, position: int, reading: str = "settled") -> set:
    """Identities no list at `position` may hold: every identity in any list in force before the latest
    PROJECT_FORK at or before `position` (a fork's own list included in the check when `position` is the fork)."""
    forks = [p for p, k, _ in chain if k == "PROJECT_FORK" and p <= position]
    if not forks:
        return set()
    last = forks[-1]
    if reading == "genesis_only":
        return set(declared(chain, 0))
    if reading == "fork_record_only":
        return set()
    out = set()
    for pos, _, _ in chain:
        if pos < last:
            out |= set(declared(chain, pos))
    return out


def admit_identity(chain, position: int, kind: str, repositories, reading: str = "settled") -> str:
    """A PROJECT_FORK must state its list; it and every later REPOSITORY_IDENTITY share no identity with any list in
    force before a fork. chain holds the entries before `position`."""
    if repositories is None:
        return "SCHEMA_RECORD"
    if reading == "inherit":
        return "ADMIT"
    probe = chain + [(position, kind, {"repositories": repositories})]
    if kind == "PROJECT_FORK" and reading == "fork_record_only":
        bad = set(repositories) & set(declared(chain, position - 1))
    else:
        bad = set(repositories) & forbidden(probe, position, reading)
    return "REF_TARGET" if bad else "ADMIT"


def consult(pin_git: str, chain, qualified_head: int, subject_read: str, reading: str = "settled"):
    """subject_read: the outcome the consulted ledger's derived state gives (ACCEPTED, NOT_ACCEPTED, FORK, ...).
    Returns the consultation the Dispatcher submits, or None when it submits nothing."""
    if subject_read not in ("ACCEPTED", "NOT_ACCEPTED"):
        return {"outcome": subject_read}
    ids = declared(chain, 0 if reading == "genesis_only" else qualified_head)
    if pin_git in ids:
        return {"outcome": subject_read, "repository": pin_git, "of": subject_read == "ACCEPTED"}
    if reading == "submit_nothing":
        return None
    return {"outcome": "NOT_ACCEPTED", "repository": pin_git, "of": False, "reason": "REPOSITORY_NOT_DECLARED"}


def admit_consultation(local_pin_git: str, rec: dict) -> str:
    if rec["outcome"] in ("ACCEPTED", "NOT_ACCEPTED"):
        return "ADMIT" if rec.get("repository") == local_pin_git else "REF_TARGET"
    return "SCHEMA_RECORD" if "repository" in rec else "ADMIT"


def reconsult_owed(consultations) -> bool:
    """S-7's first two triggers: no standing consultation of the current triple, or the latest UNQUALIFIED."""
    live = [c for c in consultations if c is not None]
    if not live:
        return True
    return live[-1]["outcome"] == "UNQUALIFIED"


# ---------------------------------------------------------------- point 4: the foreign predicate


def foreign(root: dict, genesis: dict, chain, head: int, reading: str = "settled") -> bool:
    """root: the PEM root's {project_id, repository}; genesis: {project}. True iff every entry is foreign."""
    if reading == "genesis_project_vs_repository":
        return root["repository"] != genesis["project"]
    if reading == "project_id_equality":
        return root["project_id"] != genesis["project"]
    if reading == "normalized_project":
        return root["project_id"] != genesis["project"].replace("/", "-")
    return root["repository"] not in declared(chain, head)
