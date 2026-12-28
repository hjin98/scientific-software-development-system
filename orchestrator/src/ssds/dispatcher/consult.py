"""One read-only consultation of another SSDS ledger (Manual §20.3; Phase G plan §3.7 8d, readings GR37-GR40).

The caller passes the other ledger's readers and tree source (GR10: the Dispatcher reads no chain itself) and the
genesis entry digest of the ledger it states it consults. Its witness reports are read before its chain, so a
producer append between the two reads cannot look like a rollback (GR40). The head is qualified under its own
witness model with no high-water mark, nothing is written to the other ledger or its home, and one
``EXTERNAL_CONSULTATION`` is submitted under this Dispatcher's issue key (GR39), superseding every standing
consultation of the triple when it is adverse (GR38). A function the tests call: no command, no schedule, and no
real ledger (plan §8).
"""

from __future__ import annotations

import secrets
from collections.abc import Callable, Mapping
from typing import Any

from ssds.derivation import consulted, corrupt_from, derive, imported_status, repositories_at, unconsulted_reason
from ssds.derivation import newer_accepted, record_ruleset
from ssds.ledger.qualification import currentness, host_keys

from .realize import _with_id

#: ``currentness`` states to consultation outcomes (GR40); ``QUALIFIED`` resolves to ``ACCEPTED`` or ``NOT_ACCEPTED``.
OUTCOMES = {"FORK": "FORK", "ROLLBACK": "ROLLBACK", "RETIRED": "RETIRED", "UNQUALIFIED": "UNQUALIFIED",
            "INTEGRITY_HALT": "UNQUALIFIED", "BEHIND": "UNQUALIFIED"}
ADVERSE = frozenset({"NOT_ACCEPTED", "FORK", "ROLLBACK", "RETIRED"})


def _authentic(checkpoint: Any, keys: Mapping[str, str]) -> bool:
    try:
        return checkpoint.authentic(keys)
    except ValueError:  # a signature that is not hex
        return False


class WrongLedger(ValueError):
    """The chain read is not the ledger the caller stated: nothing is submitted (plan §3.7 8d; re-check N-B2)."""


class NotAGitPin(ValueError):
    """The subject's pin names no ``git`` repository: GR37 builds no package, dataset or DOI consultation, so nothing
    is read or submitted (gate-lift plan R169)."""


def consultation(local: Any, subject: str, issuer_key: str, *, expected: str,
                 read_chain: Callable[[], Any], read_reports: Callable[[Any], tuple[Mapping, Mapping]],
                 trees: Any, recorded_at: str, governs: Mapping[str, Any], ancestry: Any = None,
                 parents: Any = None) -> dict[str, Any]:
    """The consultation record of ``subject``, an ``EXTERNAL`` unit of the ``local`` ledger with a git pin, against
    the ledger whose genesis entry digest is ``expected``; a pin without ``git`` is refused (:class:`NotAGitPin`)
    before anything is read.

    A qualified head at or past a corrupt entry is ``UNQUALIFIED``, as any halt is (§5.7; R116; Phase H HR27). On any
    other the link is checked first (gate-lift plan R169; Manual §20.3; A11 §4.8): when the pin's
    ``git`` is not in the consulted ledger's list in force at that head, the record is ``NOT_ACCEPTED`` with the
    reason ``REPOSITORY_NOT_DECLARED`` and no ``of``, even where a subject would map, and it supersedes as every
    adverse consultation does. Otherwise the subject is mapped as before. Every ``ACCEPTED`` and
    ``NOT_ACCEPTED`` records the ``repository`` it checked, and a ``NOT_ACCEPTED`` naming no triple its one reason
    (``COMMIT_NOT_HELD`` or ``NO_SINGLE_SUBJECT``, from :func:`unconsulted_reason`)."""

    s = local.s
    unit = s.view.structure.units[subject]
    (pin,) = [t.to_json() for t in unit.scope if t.is_pin]
    if "git" not in pin:
        raise NotAGitPin(f"{subject}'s pin names no git repository: no consultation is built for it (GR37)")
    fields: dict[str, Any] = {"ledger": expected, "checkpoints": []}
    reason: list[str] = []
    try:
        first = read_chain()
        if first.entries and first.entries[0].digest != expected:
            raise WrongLedger(f"the chain read is {first.entries[0].digest}, not {expected}")
        reports, statements = read_reports(first)  # the witnesses' reports before the chain they qualify (GR40)
        chain = read_chain()
    except WrongLedger:
        raise
    except (ValueError, OSError):  # an unreadable or unauthenticated chain: UNQUALIFIED, the ledger as stated (GR37)
        held, chain = None, None
    else:
        if chain.entries and chain.entries[0].digest != expected:
            raise WrongLedger(f"the chain read is {chain.entries[0].digest}, not {expected}")
        held = currentness(chain, reports, statements, None, authoritative=True)
        # the checkpoints used: this ledger's, authentic under its host keys, as qualification reads them (Manual
        # §20.3; 8d's check N1 and re-check)
        keys = host_keys(chain) if chain.genesis is not None else {}
        fields["checkpoints"] = sorted({c.entry_digest for found in reports.values() if found for c in found
                                        if c.ledger_id == chain.ledger_id and _authentic(c, keys)})
    # the consulted ledger's graph reader (R15) and parent reader (R113; absent, R97's full fallback)
    other = derive(chain, trees, held.head, ancestry=ancestry, parents=parents) \
        if held is not None and held.current else None
    if held is None or other is not None and corrupt_from(other.s.h, held.head) is not None:
        outcome = "UNQUALIFIED"
    elif other is not None:
        fields["head"] = held.head_digest
        fields["repository"] = pin["git"]
        if pin["git"] not in repositories_at(chain, held.head):
            # the link fails at the qualified head itself: no triple is named, even one that would map (R169)
            outcome, reason = "NOT_ACCEPTED", ["REPOSITORY_NOT_DECLARED"]
        else:
            triple = consulted(other, pin, held.head)
            outcome = "ACCEPTED" if triple is not None and imported_status(other, triple) else "NOT_ACCEPTED"
            if triple is not None:
                fields["of"] = triple
                if outcome == "ACCEPTED":
                    newer = newer_accepted(other, triple)
                    if newer is not None:
                        fields["newer"] = newer
            else:
                why = unconsulted_reason(other, pin, held.head)
                reason = [why] if why is not None else []
    else:
        outcome = OUTCOMES[held.state]
    target = dict(zip(("subject", "scope_id", "rev"), s.subject_triple(subject)))
    standing = sorted(c for c in s.of_kind("EXTERNAL_CONSULTATION") if s.record(c)["target"] == target
                      and s.acts(c) and not s.superseded(c))
    return _with_id({"kind": "EXTERNAL_CONSULTATION", "schema": s.h.schema(s.n), "ruleset": record_ruleset(s.h.ruleset(s.n)),
                     "actor": f"machinery:dispatcher@{issuer_key}", "actor_class": "MACHINERY", "frame": "ADMITTED",
                     "target": target, "basis": [], "outcome": outcome, "reason": reason,
                     "supersedes": standing if outcome in ADVERSE else [], "binding": None, "governs": dict(governs),
                     # each consultation its own record, so a repeated one is never refused as a duplicate; the
                     # closed provenance's report nonce, as a runner's availability report carries
                     "provenance": {"report": secrets.token_hex(16)},
                     "refs": [], "recorded_at": recorded_at, "fields": fields})


def consult(local: Any, issuer: Any, submit: Callable[[dict], Any], subject: str, **kwargs: Any) -> Any:
    """Build the consultation, sign it under the issue key, and submit it as a records-only request at ``local``'s
    head. Returns Admission's decision."""

    rec = consultation(local, subject, issuer.key_id, **kwargs)
    s = local.s
    request = {"binding": None, "claims": [], "base_position": s.n, "base_commit": s.h.head(s.n), "candidates": [],
               "adopted_deltas": [], "records": [rec], "objects": {}}
    return submit(issuer.sign(request))


__all__ = ["OUTCOMES", "NotAGitPin", "WrongLedger", "consult", "consultation"]
