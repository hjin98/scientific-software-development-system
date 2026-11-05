"""Gate-lift plan Stage S round, batch 2: offered candidates (S-4) and reconstruction status and mode-crossing
membership (S-5) (Manual §18.1, §19.1, §19.3-§19.5; catalogue §3.4, §8.3 step 4).

Governing SSDP version: 7.2.1. Design evidence only (DS-001). The production code never imports this module.

S-4 and S-5 were routed to a Manual amendment (Q-L4): what follows is design input for it, not register rows.
Superseded: A11 (SD-138) settled them, and G2 revision 6's rows and `a11_model.py` points 1 and 2 carry the current
behavior. Kept as history; its green cases do not corroborate the A11 rules.

* S-4, an offer (SD-124; GR27). The record kind is a Manual question (§3.4 closes the kind list; Q-L4); modelled
  here as an ``INTAKE_OFFER`` observation, recorded by a human (an external or foreign-agent
  branch) or by the Dispatcher as machinery (agent work outside its result), names the offered commit; its
  closed provenance is ``{offered_by, commit}``. Its basis position is the latest admitted position whose head
  commit is an ancestor of the offered commit; with none it is refused ``REF_BASE``. The offered change is the
  difference from that position's tree, so changes between it and the true merge base widen the offer. The
  offer is an intake object with S-3's two ``INTAKE`` steps. Its disposition targets ``{offer}``, needs an
  ``identity`` entry on it, cannot be ``QUARANTINE`` (an offer has no observed paths to isolate; ``REJECT`` is
  its adverse disposition), and stands as S-2's do (authors unknown: only an attested human's ``ABSORB``; no
  owner, so its disagreements wait with human attention).
  Integration (a Manual question, Q-L4): a candidate whose result names the offer integrates only while a
  standing ``ABSORB`` of the offer stands; otherwise ``REF_INTAKE``.
* S-5, reconstruction status (SD-126). A ``RECONSTRUCTION_PROPOSAL`` on a subject triple carries a field
  ``status`` (``OPAQUE`` < ``PARTIAL`` < ``RECONSTRUCTED``). The status of a triple is that of the latest
  standing proposal on it by the subject's owner (or, with no owner, by an attested human); an investigator's
  proposal enacts nothing (Manual §19.3) and is shown as a candidate. With none, ``OPAQUE``. Cutover condition
  1 reads the status of the subject's triple at the carrier's base against the policy minimum (Manual §0.6).
* S-5, mode-crossing membership (SD-126). A membership change moving unit ``u`` between subjects of different
  modes needs a ``MODE_TRANSITION`` targeting ``u`` with ``from``/``to`` equal to the two subjects' modes, in the
  same request; it is admitted under the rules of a subject's transition between those modes (into ``NATIVE``
  only as a cutover carried by an integration, §19.5). Without it the change is refused ``STRUCT_MODE``.
"""

from __future__ import annotations

ORDER = {"OPAQUE": 0, "PARTIAL": 1, "RECONSTRUCTED": 2}
OFFER_PROVENANCE = {"offered_by", "commit"}

# ---------------------------------------------------------------- S-4 offers


def offer_admissible(positions, rec: dict, reading: str = "settled"):
    """positions: [(position, head_commit)] admitted, in order. rec: actor_class, commit, ancestors (commits
    reachable from the offered commit, itself included), provenance. Returns (code, base_position)."""
    if rec["actor_class"] not in ("HUMAN", "MACHINERY"):
        return "AUTH_ROLE", None
    if set(rec["provenance"]) != OFFER_PROVENANCE:
        return "SCHEMA_RECORD", None
    found = [p for p, head in positions if head in rec["ancestors"]]
    if not found:
        if reading == "empty_base":
            return "ADMIT", -1
        return "REF_BASE", None
    if reading == "first_ancestor":
        return "ADMIT", found[0]
    return "ADMIT", found[-1]


def offered_paths(trees: dict, base_position: int, offer_tree: dict):
    """Paths whose content differs between the basis position's tree and the offered tree."""
    base = trees.get(base_position, {})
    return {p for p in set(base) | set(offer_tree) if base.get(p) != offer_tree.get(p)}


def offer_disposition(offers: set, rec: dict) -> str:
    if set(rec["target"]) != {"offer"} or rec["target"]["offer"] not in offers:
        return "REF_TARGET"
    if {"offer": rec["target"]["offer"]} not in rec["basis"]:
        return "BASIS_MINIMUM"
    if rec["outcome"] == "QUARANTINE":
        return "REF_OUTCOME"
    return "ADMIT"


def offer_integration(names_offer: bool, absorb_stands: bool, reading: str = "settled") -> str:
    """A candidate whose TASK_RESULT names an offer (Q-L4: the Manual decides whether this is a condition)."""
    if names_offer and not absorb_stands and reading != "advisory":
        return "REF_INTAKE"
    return "ADMIT"


# ---------------------------------------------------------------- S-5 reconstruction status


def status(proposals, owner, reading: str = "settled") -> str:
    """proposals: [{actor, actor_class, attested, status, standing, position}] on one triple, any order."""
    def counts(p):
        if not p["standing"]:
            return False
        if reading == "any_proposal":
            return True
        if owner is not None:
            return p["actor"] == owner
        return p["actor_class"] == "HUMAN" and p.get("attested", False)
    live = sorted((p for p in proposals if counts(p)), key=lambda p: p["position"])
    return live[-1]["status"] if live else "OPAQUE"


def cutover_condition_1(st: str, minimum: str) -> bool:
    return ORDER[st] >= ORDER[minimum]


# ---------------------------------------------------------------- S-5 membership across modes


def membership_move(src_mode: str, dst_mode: str, transition, carried_by_integration: bool = False,
                    reading: str = "settled") -> str:
    """A request moving one unit from a subject in src_mode to one in dst_mode; transition: None or
    {from, to} targeting that unit."""
    if src_mode == dst_mode:
        return "ADMIT"
    if transition is None:
        return "ADMIT" if reading == "silent_move" else "STRUCT_MODE"
    if (transition["from"], transition["to"]) != (src_mode, dst_mode):
        return "REF_TARGET"
    if dst_mode == "NATIVE" and not carried_by_integration:
        return "REF_CUTOVER"
    return "ADMIT"
