"""Gate-lift plan Stage S round, batch 4 cases: the element form of `A` (S-8) and `INCOMPLETE` (S-9).

Expectations are written from the accepted Manual §7.1 and §18.4, catalogue §12.3, §13.5, §13.7 and §14.4, the
stakeholder's decisions SD-67, SD-69 and SD-111, and the Phase F readings F21 and 5e, never from running the rules.
`refutes` names the reading each case was raised against.
"""

from __future__ import annotations

from adoption_result_gl import a_form, a_valid, conformance, rebase_keeps, result_outcome, route
from cases_s5_1 import S5Case

D1 = {"absorption": "abs1", "key": ["u", "scope"], "value": "src/"}
D1_LATER = {"absorption": "abs7", "key": ["u", "scope"], "value": "src/"}  # the same value in a later run (F21)
D2 = {"absorption": "abs1", "key": ["w", "kind"], "value": "IMPLEMENTATION"}

CASES = [
    # S-8 -------------------------------------------------------------------------------------------------
    S5Case("same_value_in_a_later_run_is_another_delta",
           "a value returning after an unparsed manifest is a new delta under a new absorption (Phase F F21), "
           "so two transformations adopting the two runs differ", True,
           {"settled": lambda: a_form([D1]) != a_form([D1_LATER]),
            "key_value": lambda: a_form([D1], "key_value") != a_form([D1_LATER], "key_value")},
           {"key_value": "Phase F F21"}),
    S5Case("a_is_order_free", "A is a set: its encoding does not depend on the order of adoption", True,
           {"settled": lambda: a_form([D1, D2]) == a_form([D2, D1])}),
    S5Case("admitted_identity_preserved",
           "ssdp-shadow-2 admitted adoptions in the form {absorption, key, value} (Phase F 10d); the canonical "
           "form must reproduce the admitted encoding, never change it", b'[{"absorption":"abs1","key":["u","scope"],"value":"src/"}]',
           {"settled": lambda: a_form([D1]), "drop_value": lambda: a_form([D1], "drop_value")},
           {"drop_value": "Manual §3.6 (admitted records never change meaning); Phase F 10d"}),
    S5Case("two_elements_on_one_key_refused", "A names each delta once; one key has one current delta",
           ("REF_DELTA", "ADMIT"), {"settled": lambda: (a_valid([D1, D1_LATER]), a_valid([D1, D2]))}),
    S5Case("rebase_keeps_a_current_delta", "A' = A while the delta is still its key's current delta (5e)",
           "A_KEPT", {"settled": lambda: rebase_keeps([D1], {("u", "scope"): "abs1"})}),
    S5Case("rebase_over_a_new_run_refused",
           "a new run of the key at the new head is another delta; the rebase cannot carry the adoption",
           "REF_TRANSFORMATION", {"settled": lambda: rebase_keeps([D1], {("u", "scope"): "abs7"})}),
    S5Case("rebase_over_a_realigned_key_refused", "a realigned key has no current delta", "REF_TRANSFORMATION",
           {"settled": lambda: rebase_keeps([D1], {})}),
    # S-9 -------------------------------------------------------------------------------------------------
    S5Case("incomplete_is_no_role_outcome",
           "no §12.3 template permits INCOMPLETE; it is a conformance class (§14.4), so an implementer cannot "
           "claim it to buy an iteration", "AUTH_ROLE_KIND",
           {"settled": lambda: result_outcome("implementer", "INCOMPLETE"),
            "role_outcome": lambda: result_outcome("implementer", "INCOMPLETE", "role_outcome")},
           {"role_outcome": "catalogue §12.3, §14.4"}),
    S5Case("template_outcomes_admitted", "each role's own outcomes", ("ADMIT", "ADMIT", "AUTH_ROLE_KIND"),
           {"settled": lambda: (result_outcome("implementer", "INFEASIBLE"),
                                result_outcome("investigator", "INCONCLUSIVE"),
                                result_outcome("investigator", "COMPLETE"))}),
    S5Case("investigator_cannot_claim_incomplete", "no template permits it", "AUTH_ROLE_KIND",
           {"settled": lambda: result_outcome("investigator", "INCOMPLETE")}),
    S5Case("missing_required_execution_is_incomplete", "§14.4: a required execution is missing", {"INCOMPLETE"},
           {"settled": lambda: conformance(False, True, False),
            "execution_ignored": lambda: conformance(False, True, False, "execution_ignored")},
           {"execution_ignored": "catalogue §14.4"}),
    S5Case("empty_required_slot_is_incomplete",
           "an empty required slot without a typed reason is INCOMPLETE (§13.5)", {"INCOMPLETE"},
           {"settled": lambda: conformance(False, False, True)}),
    S5Case("incomplete_routes_to_next_iteration_within_budget", "§13.7, §14.4", ("NEXT_ITERATION", "COORDINATE"),
           {"settled": lambda: (route({"INCOMPLETE"}, 1, 3), route({"INCOMPLETE"}, 3, 3))}),
    S5Case("clean_result_makes_review_ready", "§14.4: CLEAN makes REVIEW(X) ready", "REVIEW_READY",
           {"settled": lambda: route(conformance(False, False, False), 1, 3)}),
]
