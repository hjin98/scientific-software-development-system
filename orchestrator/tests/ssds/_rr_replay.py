"""Cold and warm replay for the REREVIEW/A20/A21 build (detailing revision 3d, §8; cells RR-15, A20-8 and C2-14's
replay).

A cell names the heads of its own signed history. At each head ``h`` the cold replay of the ledger prefix through
``h`` must equal the warm derivation that resumes from a checkpoint taken at ``h`` (catalogue §5.9: a checkpoint
resumes and equals the from-scratch fold). The warm history resumed from ``h`` and folded to the last entry must also
equal the cold derivation of the whole ledger. A checkpoint keyed ``ssds-derivation/34`` is rejected
(``CheckpointInvalid``); recomputation is the cold replay. The observation is read from the real ``Workflow``,
``Support`` and ``queries`` owners: every derived obligation with its discharge and readiness, every item's route,
every subject's validity, A21 reliance and ``blocked`` reasons, and every record's currentness and status.
"""
import json

from ssds.derivation import DERIVATION_VERSION, CheckpointInvalid, History, State, Support, Workflow, queries
from ssds.ledger.read import Chain

STALE_VERSION = "ssds-derivation/34"


def observe(state, *, blocked=True):
    """The derived values replay must reproduce at ``state``."""
    w = Workflow(Support(state))
    d, s = w.d, w.s
    subjects = sorted(u for u, unit in s.view.structure.units.items() if unit.subject)
    reliance = {u: d.reliance(u) for u in subjects}
    return {
        "obligations": [(o.kind, o.target_json, o.params_json, o.id, o.holder, o.plan, w.discharge(o),
                         w.readiness(o).state, tuple(w.readiness(o).waiting_on)) for o in sorted(w.obligations)],
        "items": [(i.unit, i.discharge(), i.route.route) for i in w.items.all],
        "valid": [(u, d.valid(u), None if reliance[u] is None else (reliance[u].term, reliance[u].records))
                  for u in subjects],
        "blocked": [(u, tuple(queries.blocked(w, u)["reasons"])) for u in subjects] if blocked else None,
        "records": [(rid, d.current(rid), s.status1(rid)) for rid in sorted(s.records)],
    }


def prefix(chain, h):
    return Chain(chain.ledger_id, chain.entries[: h + 1])


def assert_replay(test, chain, trees, heads, *, ancestry=None, parents=None, blocked=True):
    """At each of ``heads``: the cold prefix replay equals the warm checkpoint, and the warm history resumed from it
    equals the cold head. Returns the cold observation at each head, keyed by position, and at the last entry."""
    test.assertEqual(DERIVATION_VERSION, "ssds-derivation/35")
    test.assertEqual(len(set(heads)), len(heads), "distinct heads")
    cold = History(chain, trees, ancestry=ancestry, parents=parents)
    head = observe(State(cold), blocked=blocked)
    seen = {}
    for h in heads:
        with test.subTest(head=h):
            checkpoint = cold.checkpoint(h)
            at_h = observe(State(History(prefix(chain, h), trees, ancestry=ancestry, parents=parents)), blocked=blocked)
            warm_at_h = History(prefix(chain, h), trees, checkpoint, ancestry=ancestry, parents=parents)
            test.assertEqual(observe(State(warm_at_h), blocked=blocked), at_h, "cold prefix == warm checkpoint")
            seen[h] = at_h
            resumed = History(chain, trees, checkpoint, ancestry=ancestry, parents=parents)
            test.assertEqual(observe(State(resumed), blocked=blocked), head, "resumed to the head == cold head")
    stale = json.loads(cold.checkpoint(heads[-1]))
    stale["key"]["system"] = STALE_VERSION
    with test.assertRaises(CheckpointInvalid):
        History(chain, trees, json.dumps(stale).encode(), ancestry=ancestry, parents=parents)
    return seen, head


__all__ = ["STALE_VERSION", "assert_replay", "observe", "prefix"]
