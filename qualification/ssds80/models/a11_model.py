"""Manual amendment A11 (proposed, revision 4): offered-candidate intake, reconstruction status and units crossing
modes, the repository identity a ledger declares, and the project-memory foreign predicate (SD-134).

Governing SSDP version: 7.2.1. Design evidence only (DS-001). The production code never imports this module.
run_models.py runs its cases with the Stage S round's, as design evidence for a proposal: they bind nothing until
A11 is accepted.

Each function is the rule the proposal's Manual text states, reduced to the facts the cases vary. A ``reading``
argument other than ``"settled"`` selects a rejected design the cases refute (``refutes`` in the case module):

* point 1, offers (proposal §4.1-§4.3): who may record an offer and against which base; which dispositions apply;
  Admission's condition: a result that names an offer in its closed ``offers`` member integrates only while an
  independent ``ABSORB`` of that offer stands and no adverse disposition of it stands. The review condition: a
  path where the candidate's change (``B`` to ``C``) gives the blob that an admitted offer's change gives it, for an
  offer the result does not name, recorded by a human or from a task of another obligation, with no independent
  ``ABSORB`` standing on any offer giving that path that blob, is a required review item: the passing review must
  record its typed acceptance of those paths, and only an authenticated (attested) human is independent of them.
  The items are read again in the integrating state (``integrate_later``). Rejected readings:
  ``content`` (revision 0: blob matching refuses at Admission, which latches), ``named_only`` (revision 1: unnamed
  content is plain authored work), ``reconcile_permits`` (revision 0), ``discharged``;
* point 2, reconstruction status (§4.4-§4.6): the minimum over the standing status records on the subject by
  authenticated humans qualified for its domain, or by the human designated for its cutover decision, that apply
  to its current triple: same subject and scope, and, for every unit whose revision differs, a path of current
  ``EDITORIAL``, ``REPRESENTATION`` or ``MIGRATION`` equivalences of that unit, read in either direction,
  connecting its recorded revision with its current one; cutover condition 1 read in the integrating state.
  Units crossing modes, every unit transition in frame ``id(X)``, never into or out of ``UNCLASSIFIED``;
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
    """Offers whose offered change gives some path the same blob as the candidate's change from B to C does (the
    §16.5 pointer)."""
    return {o for o, ch in offers.items() if any(candidate_change.get(p) == b for p, b in ch.items())}


def standing(d: dict) -> bool:
    """A disposition stands: an adverse one by existence, whoever recorded it; ABSORB only when independent (an
    attested human, since an offer's authors are unknown, §5.10 (b), (f))."""
    if d.get("superseded"):
        return False
    return d["outcome"] != "ABSORB" or (d["human"] and d["attested"])


def absorbed(o: str, dispositions: dict) -> bool:
    """An independent ABSORB of o stands and no adverse disposition of it stands."""
    outs = {d["outcome"] for d in dispositions.get(o, []) if standing(d)}
    return "ABSORB" in outs and not outs & ADVERSE


def integration(candidate_change: dict, offers: dict, dispositions: dict, named=frozenset(),
                reading: str = "settled") -> str:
    """Admission's condition (§8.3 step 7). named: the result's closed ``offers`` member. dispositions: offer id ->
    [{outcome, human, attested, superseded}]."""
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
            ok = absorbed(o, dispositions)
        if not ok:
            return "REF_INTAKE"
    return "ADMIT"


def required_paths(candidate_change: dict, offers: dict, dispositions: dict, named=frozenset(), obligation=None,
                   offer_obligation=None, reading: str = "settled") -> set:
    """The review condition's required item (§16.5): paths where the candidate's change gives the blob an unnamed
    offer gives, that offer recorded by a human or from a task of another obligation, and no offer giving that path
    that blob has an independent ABSORB standing. obligation: the carrier task's obligation; offer_obligation:
    offer id -> the obligation of the task a Dispatcher snapshot was collected from. A later iteration or a
    re-dispatch is a new task of the same obligation (Manual §5.2, §10.4), so reading ``same_task`` (revision 2,
    keyed on the task) never exempts anything a later task carries."""
    if reading in ("named_only", "content"):
        return set()
    offer_obligation = offer_obligation or {}
    out = set()
    for p, b in candidate_change.items():
        givers = {o for o, ch in offers.items() if ch.get(p) == b}
        if any(absorbed(o, dispositions) for o in (offers if reading == "any_absorbed" else givers)):
            continue
        if any(o not in named and (obligation is None or reading == "same_task"
                                   or offer_obligation.get(o) != obligation) for o in givers):
            out.add(p)
    return out


def own_snapshot_authors(candidate_change: dict, offers: dict, dispositions: dict, named=frozenset(),
                         obligation=None, offer_obligation=None, offer_actor=None) -> set:
    """The actors of the collected tasks whose snapshot content a later task of their obligation carries unnamed:
    §5.10 (b) counts them among that content's authors for the review's independence."""
    offer_obligation, offer_actor = offer_obligation or {}, offer_actor or {}
    out = set()
    for p, b in candidate_change.items():
        for o, ch in offers.items():
            if (ch.get(p) == b and o not in named and obligation is not None
                    and offer_obligation.get(o) == obligation and o in offer_actor):
                out.add(offer_actor[o])
    return out


def review_admit(candidate_change: dict, offers: dict, dispositions: dict, named=frozenset(), judge=None,
                 accepted=frozenset(), obligation=None, offer_obligation=None, offer_actor=None,
                 reading: str = "settled") -> str:
    """A passing judgment of the candidate's review, read in a state: ADMIT, or REF_REVIEW when it lacks the typed
    acceptance of a required path, its judge is not an attested human while some path is required, or its judge
    is an author of carried snapshot content."""
    judge = judge or {"human": False, "attested": False}
    if judge.get("lineage") is not None and reading != "carrier_only_authors" and judge["lineage"] in \
            own_snapshot_authors(candidate_change, offers, dispositions, named, obligation, offer_obligation,
                                 offer_actor):
        return "REF_REVIEW"
    req = required_paths(candidate_change, offers, dispositions, named, obligation, offer_obligation, reading)
    if req and (not (judge["human"] and judge["attested"]) or not req <= set(accepted)):
        return "REF_REVIEW"
    return "ADMIT"


def carry(candidate_change: dict, offers: dict, dispositions: dict, named=frozenset(), judge=None,
          accepted=frozenset(), obligation=None, offer_obligation=None, offer_actor=None,
          reading: str = "settled") -> str:
    """Integration of a candidate whose passing review is by `judge` ({human, attested, lineage}) recording typed
    acceptance of `accepted` paths, with review and integration in one state. REF_INTAKE: Admission's named-offer
    condition; REF_REVIEW: the passing review is refused (A10 (g) route 1's pattern); ADMIT."""
    code = integration(candidate_change, offers, dispositions, named,
                       "content" if reading == "content" else "settled")
    if code != "ADMIT":
        return code
    return review_admit(candidate_change, offers, dispositions, named, judge, accepted, obligation,
                        offer_obligation, offer_actor, reading)


def integrate_later(candidate_change: dict, review_state: tuple, integration_state: tuple, named=frozenset(),
                    judge=None, accepted=frozenset(), obligation=None, offer_obligation=None, offer_actor=None,
                    reading: str = "settled") -> str:
    """Review admitted in one state, integration validated in a later one; each state is (offers, dispositions).
    The review must be admissible where it was admitted, and Admission's named-offer condition holds at the
    integration. The required items are read again in the integrating state: an integration relying on a passing
    judgment that would be refused there (no typed acceptance of an item there, or a judge not independent of it)
    is refused, and, as every refused integration of a
    pending candidate, is a new iteration (Manual §10.4; ``NEW_ITERATION``), whose review carries the item.
    Readings: ``admission_only`` (revision 2) checks the items only at the review's admission; ``revalidate``
    (revision 3 before its check) derives a REVALIDATE of the review, a route §10.4 gives no such refusal;
    ``coverage_only`` (revision 3's text, P2 attempt 2 GC1, mutant M17) re-reads only the typed acceptance, so an
    agent judgment carrying an advance acceptance of a path passes after a late human offer makes that path an item."""
    r_offers, r_disp = review_state
    i_offers, i_disp = integration_state
    code = review_admit(candidate_change, r_offers, r_disp, named, judge, accepted, obligation, offer_obligation,
                        offer_actor)
    if code != "ADMIT":
        return code
    code = integration(candidate_change, i_offers, i_disp, named)
    if code != "ADMIT" or reading == "admission_only":
        return code
    if reading == "coverage_only":
        req = required_paths(candidate_change, i_offers, i_disp, named, obligation, offer_obligation)
        return "NEW_ITERATION" if not req <= set(accepted) else "ADMIT"
    if review_admit(candidate_change, i_offers, i_disp, named, judge, accepted, obligation, offer_obligation,
                    offer_actor) != "ADMIT":
        return "REVALIDATE_REVIEW" if reading == "revalidate" else "NEW_ITERATION"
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


def _units(x):
    return (("u1", x),) if isinstance(x, str) else tuple(x)


def status(records, triple, equivalences=frozenset(), qualified=frozenset(), reading: str = "settled",
           gate_holder=None) -> str:
    """records: [{actor, human, triple (s, scope_id, units), status, superseded, position}], units being
    ((unit, rev), ...) (a bare rev means one unit "u1"); triple: the subject's triple in the state read.
    equivalences: {(unit, rev_a, rev_b, class)} current and unvetoed, read in either direction. qualified: the
    humans policy qualifies for the domain's acceptance; gate_holder: the human designated for the cutover."""
    s, scope, cur = triple
    cur = dict(_units(cur))

    def path(u, r_from, r_to):
        if r_from == r_to:
            return True
        if reading == "triple_only":
            return False
        seen, frontier = {r_from}, [r_from]
        while frontier:
            r = frontier.pop()
            for (v, a, b, cls) in equivalences:
                if v != u or cls not in MEANING_PRESERVING:
                    continue
                nxt = b if a == r else (a if b == r and reading != "forward_only" else None)
                if nxt is not None and nxt not in seen:
                    if nxt == r_to:
                        return True
                    seen.add(nxt)
                    frontier.append(nxt)
        return False

    def counts(x):
        if x.get("superseded"):
            return False
        if reading != "any_record" and not (x["human"] and (x["actor"] in qualified or x["actor"] == gate_holder)):
            return False
        xs, xscope, xunits = x["triple"]
        xunits = dict(_units(xunits))
        if xs != s or xscope != scope or set(xunits) != set(cur):
            return False
        return all(path(u, xunits[u], cur[u]) for u in cur)

    live = [x for x in records if counts(x)]
    if not live:
        return "OPAQUE"
    if reading == "latest":
        return max(live, key=lambda x: x["position"])["status"]
    return min((x["status"] for x in live), key=ORDER.get)


def condition_1(records_at_integration, records_at_base, triple, minimum, qualified, reading: str = "settled",
                gate_holder=None):
    """Cutover condition 1, on the pre-cutover triple, in the integrating state (not at the carrier's base)."""
    recs = records_at_base if reading == "at_base" else records_at_integration
    return ORDER[status(recs, triple, qualified=qualified, gate_holder=gate_holder)] >= ORDER[minimum]


def unit_move(src_mode: str, dst_mode: str, rec, reading: str = "settled", *,
              rules_system: int = 4, legal_geometry: bool = True, **facts) -> str | tuple[str, str]:
    """A transformation moving unit u from subject S (src_mode) to subject T (dst_mode).

    rec: None or {from, to, frame} for u. facts: release (a LEGACY_RELEASE of u's scope by p's owner),
    domain_release (the old domain owner's release when T's domain differs; fail-closed under SD-111),
    domain_changes, source_status_ok (condition 1 on S's pre-move triple against T's domain minimum), equivalence
    (2), acceptance_of_T_new (3), quiescence (5), gate (6), rollback (a human-gated rollback naming the resumed
    baseline)."""
    if "UNCLASSIFIED" in (src_mode, dst_mode):
        return "REF_MODE"                    # GR29: no transition into or out of UNCLASSIFIED
    if src_mode == dst_mode:
        return "ADMIT"
    if not legal_geometry:
        return "STRUCT_MODE_MIXED"
    if rec is None:
        if rules_system >= 3 and "NATIVE" not in (src_mode, dst_mode):
            return ("ENACTMENT_MISSING", "OBLIGATION_PREDICATE_UNMET")  # SD-322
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
