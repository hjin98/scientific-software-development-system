"""Gate-lift plan Stage S round, batch 7 (L4, after the detailing's non-convergence): the four mechanisms the accepted
rebase texts leave unspecified (catalogue §4.3's dependence paragraph, §5.2, §7.3, §7.6, §8.3 steps 2 and 7, §10.2's
``REVALIDATE`` row, §10.3, §10.4, §11.5 (3), §12.3, §13.6; Manual §5.2, §5.10 (b), §8.3 step 7, §10.4; Phase F 5e,
F33, F73; SD-40, SD-159, SD-161).

Governing SSDP version: 7.2.1. Design evidence only (DS-001). The production code never imports this module.

* S-16, the own-unit route (catalogue §10.4's first clause; Manual §8.3 step 7, §10.4). A pending candidate ``X``
  (its result admitted, not integrated) is a new iteration as soon as the head changed a unit of ``Δ(X)`` since
  ``B``: ``rev(u, T_n) ≠ rev(u, B)`` for some ``u ∈ Δ(X)``, each revision read under its own view's structure, so a
  region change counts and ``ssds.manifest`` is a unit. Derivation routes it so; Admission refuses its integration on
  its merits. ``content_equality`` (the built ``STALE_RETAINED`` alone, refuted): only where the merged content of
  ``u`` differs from what the judgments judged.
* S-15, how a rebase is realized: for the stakeholder. With S-16, every rebase that can still integrate has head
  changes outside ``Δ(X)`` only; there ``X`` and a rebase ``X'`` give every entry the same role, and the integrated tree
  is the same. Two realizations: ``materialized`` (the Dispatcher's machinery makes ``C'`` and a machinery record
  declares ``X'``) and ``merged`` (§11.5 (3)'s rebase is the integration's own merge ``M_n(X)``, §7.6).
* S-17, re-attestation (catalogue §4.3: "a stale task result of a pending candidate derives ``REVALIDATE`` of that
  result for its implementer or investigator (§12.3), which re-attests the same candidate"; §13.6: a ``REVALIDATE``
  task binds the contract of the original record's task). The revalidating task's result ``x2`` resubmits the same
  ``X``; derivation reads ``X``'s current result as the latest admitted re-attestation, so ``x`` is no longer depended
  on and ``REVALIDATE(x)`` ends (§10.2). A review whose ``record`` entry names ``x`` is shown waiting while
  ``REVALIDATE(x)`` is open (§10.3), then derives its own ``REVALIDATE``, answered by a re-review naming ``x2``: "the
  task result's first" (§10.4). ``first_result`` (refuted): the owners read the first result, so ``REVALIDATE(x)``
  never ends.
"""

from __future__ import annotations

# ---------------------------------------------------------------- a view: {unit: (content, regions)}


def rev(view: dict, unit: str):
    return view.get(unit)


def delta(base: dict, cand: dict) -> set:
    return {u for u in set(base) | set(cand) if rev(base, u) != rev(cand, u)}


def moved(base: dict, head: dict) -> set:
    return {u for u in set(base) | set(head) if rev(base, u) != rev(head, u)}


def merged_content(base: dict, head: dict, cand: dict, unit: str):
    b, h, c = rev(base, unit), rev(head, unit), rev(cand, unit)
    if c == b:
        return h
    if h == b or h == c:
        return c
    return "CONFLICT"


# ---------------------------------------------------------------- S-16


def pending_route(base: dict, head: dict, cand: dict, judged: dict | None = None, reading: str = "settled") -> str:
    """The route of a pending candidate once the head moved; ``judged``: unit -> the content its judgments judged."""

    own = delta(base, cand) & moved(base, head)
    if any(merged_content(base, head, cand, u) == "CONFLICT" for u in own):
        return "NEW_ITERATION"
    if reading == "content_equality":
        judged = judged if judged is not None else {u: rev(cand, u) for u in delta(base, cand)}
        stale = {u for u in own if merged_content(base, head, cand, u) != judged.get(u)}
        return "NEW_ITERATION" if stale else "PENDING"
    return "NEW_ITERATION" if own else "PENDING"


# ---------------------------------------------------------------- S-15


def integrated(base: dict, head: dict, cand: dict, realization: str) -> object:
    """What integrates on a history S-16 leaves pending: the merge, by either realization."""

    if pending_route(base, head, cand) != "PENDING":
        return "NEW_ITERATION"
    merged = {u: merged_content(base, head, cand, u) for u in set(base) | set(head) | set(cand)}
    if realization == "materialized":
        c_prime = merged                 # tree(C') = merge3(B, B', C) at B' = T_n
        return {u: merged_content(head, head, c_prime, u) for u in c_prime}  # M_n(X') = C'
    return merged                        # M_n(X)


def roles_equal(base: dict, head: dict, cand: dict) -> bool:
    """Every unit of ``Δ(X)`` has the same before-image and output in ``X`` and in ``X' = (T_n, C')``."""

    if pending_route(base, head, cand) != "PENDING":
        return True
    c_prime = {u: merged_content(base, head, cand, u) for u in set(base) | set(head) | set(cand)}
    return delta(base, cand) == delta(head, c_prime) and all(
        rev(base, u) == rev(head, u) and rev(cand, u) == rev(c_prime, u) for u in delta(base, cand))


# ---------------------------------------------------------------- S-17


def revalidation(steps: list, reading: str = "settled") -> dict:
    """Replay a pending candidate's revalidation. ``steps``: ``"stale"`` (the head makes the result ``x`` and the review
    naming it non-current), ``"reattest"`` (the revalidating task's result ``x2`` resubmits the same ``X``),
    ``"rereview"`` (a passing re-review naming ``x2``). Returns the open obligations and what the integration reads."""

    current_result, result_current, review_names, review_current = "x", True, "x", True
    for step in steps:
        if step == "stale":
            result_current, review_current = False, False
        elif step == "reattest" and reading != "first_result":
            current_result, result_current = "x2", True
        elif step == "reattest":
            pass  # the owners keep reading x, which stays non-current
        elif step == "rereview":
            review_names, review_current = current_result, True
    open_ = []
    if not result_current:
        open_.append(("REVALIDATE", current_result, "IMPLEMENTER"))
    review_ok = review_current and review_names == current_result
    if not review_ok:
        open_.append(("WAITING", "review", f"on REVALIDATE({current_result})") if not result_current
                     else ("REVALIDATE", "review", "REVIEWER"))
    return {"open": tuple(open_), "integration_reads": current_result if result_current and review_ok else None}
