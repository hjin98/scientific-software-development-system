"""Gate-lift plan Stage S round, batch 7 cases (L4): S-15 to S-17 (``rebase2_gl``).

Expectations are written from the accepted catalogue §4.3, §7.3, §7.6, §10.2-§10.4, §11.5 (3), §12.3, §13.6, Manual
§5.10 (b), §8.3 step 7 and §10.4, and SD-40, never from running the rules. ``refutes`` names the source each refuted
reading is raised against.
"""

from __future__ import annotations

import itertools

from cases_s5_1 import S5Case
from rebase2_gl import integrated, pending_route, revalidation, roles_equal

# a view: unit -> (content, regions)
B = {"code": ("c0", "r"), "doc": ("d0", "r"), "ssds.manifest": ("m0", "r")}
C = {**B, "code": ("c1", "r")}                         # the candidate changes code
OWN_SAME = {**B, "code": ("c1", "r")}                  # the head makes the same change
OWN_OTHER = {**B, "code": ("c2", "r")}                 # the head changes code otherwise (a conflict)
OWN_REGION = {**B, "code": ("c0", "r2")}               # the head changes code's regions only
UNRELATED = {**B, "doc": ("d1", "r")}
C_MANIFEST = {**B, "ssds.manifest": ("m1", "r")}       # a candidate changing the manifest
HEAD_MANIFEST = {**B, "ssds.manifest": ("m2", "r")}    # the head changing another manifest key


def _reachable_equal() -> bool:
    values = [("c0", "r"), ("c1", "r"), ("c0", "r2")]
    for code_c, code_h, doc_h in itertools.product(values, values, [("d0", "r"), ("d1", "r")]):
        cand, head = {**B, "code": code_c}, {**B, "code": code_h, "doc": doc_h}
        if integrated(B, head, cand, "materialized") != integrated(B, head, cand, "merged") \
                or not roles_equal(B, head, cand):
            return False
    return True


CASES = [
    # S-16 --------------------------------------------------------------------------------------------------------
    S5Case("the_head_making_the_same_own_change_is_a_new_iteration",
           "catalogue §10.4's first clause, which Manual §10.4 makes the route's statement", "NEW_ITERATION",
           {"settled": lambda: pending_route(B, OWN_SAME, C),
            "content_equality": lambda: pending_route(B, OWN_SAME, C, reading="content_equality")},
           {"content_equality": "catalogue §10.4; Manual §10.4"}),
    S5Case("a_region_change_of_an_own_unit_is_a_new_iteration",
           "§7.3: revisions are read under each view's structure, so a region change moves the unit's revision",
           "NEW_ITERATION",
           {"settled": lambda: pending_route(B, OWN_REGION, C)}),  # the toy model joins content and regions, so a
           # region change beside a content change already conflicts: this case shows the route, not a reading
    S5Case("the_manifest_is_an_own_unit", "catalogue §1.8: ssds.manifest is a unit; §10.4", "NEW_ITERATION",
           {"settled": lambda: pending_route(B, HEAD_MANIFEST, C_MANIFEST)}),
    S5Case("a_conflict_is_a_new_iteration", "Manual §7.4 (K3)", "NEW_ITERATION",
           {"settled": lambda: pending_route(B, OWN_OTHER, C)}),
    S5Case("an_unrelated_change_leaves_it_pending", "§10.4: only its own changed units", "PENDING",
           {"settled": lambda: pending_route(B, UNRELATED, C)}),
    # S-15 --------------------------------------------------------------------------------------------------------
    S5Case("both_realizations_integrate_the_same_on_every_reachable_history",
           "catalogue §7.6 (M_n(X)), §8.3 step 2 (tree(C') = merge3(B, B', C)), §7.3's roles: with S-16, X and X' "
           "agree", True, {"settled": _reachable_equal}),
    # S-17 --------------------------------------------------------------------------------------------------------
    S5Case("a_stale_result_revalidates_for_its_implementer_and_the_review_waits",
           "catalogue §4.3 (REVALIDATE of that result for its implementer), §10.3 (a review shown waiting on it)",
           (("REVALIDATE", "x", "IMPLEMENTER"), ("WAITING", "review", "on REVALIDATE(x)")),
           {"settled": lambda: revalidation(["stale"])["open"]}),
    S5Case("re_attestation_ends_it_and_the_review_revalidates_next",
           "§10.2 (REVALIDATE(x) ends when x is no longer depended on); §10.4 (the task result's first)",
           (("REVALIDATE", "review", "REVIEWER"),),
           {"settled": lambda: revalidation(["stale", "reattest"])["open"],
            "first_result": lambda: revalidation(["stale", "reattest"], reading="first_result")["open"]},
           {"first_result": "catalogue §4.3 (re-attests the same candidate), §10.2"}),
    S5Case("after_the_re_review_the_integration_reads_the_re_attestation", "§11.5 (3), §10.4", "x2",
           {"settled": lambda: revalidation(["stale", "reattest", "rereview"])["integration_reads"],
            "first_result": lambda: revalidation(["stale", "reattest", "rereview"],
                                                 reading="first_result")["integration_reads"]},
           {"first_result": "catalogue §4.3, §10.2"}),
]
