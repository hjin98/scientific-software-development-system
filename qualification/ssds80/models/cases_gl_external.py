"""Gate-lift plan Stage S round, batch 3 cases: the repository-to-ledger link (S-6) and the external triggers (S-7).

Expectations are written from the accepted Manual §20.1-§20.4, the stakeholder's decision SD-128, and the Phase G
readings GR36-GR40 and SD-87 (wall-clock time is unrecorded variation), never from running the rules. `refutes`
names the reading each case was raised against.
"""

from __future__ import annotations

from cases_s5_1 import S5Case
from external_gl import admit_consultation, dispatcher_link, newer_external, newer_field, reconsult

GIT = "https://example.org/producer.git"
FORK = "https://example.org/fork-of-producer.git"

CASES = [
    # S-6 -------------------------------------------------------------------------------------------------
    S5Case("link_holds_for_a_declared_repository", "the pin's repository is one the consulted ledger declares",
           "PROCEED", {"settled": lambda: dispatcher_link(GIT, [GIT, "git@example.org:producer.git"])}),
    S5Case("fork_ledger_holding_the_same_commit_refused",
           "a fork's ledger can hold the pinned commit; the pin names the producer's repository (Manual §20.1: "
           "a Git repository identity, full commit and region)", "WRONG_REPOSITORY",
           {"settled": lambda: dispatcher_link(GIT, [FORK]),
            "commit_only": lambda: dispatcher_link(GIT, [FORK], "commit_only")},
           {"commit_only": "Manual §20.1, GR37"}),
    S5Case("undeclared_ledger_links_nothing", "a ledger declaring no repository links no pin", "WRONG_REPOSITORY",
           {"settled": lambda: dispatcher_link(GIT, None)}),
    S5Case("admission_checks_the_recorded_repository",
           "an ACCEPTED consultation whose repository is not the local pin's is refused", ("REF_TARGET", "ADMIT"),
           {"settled": lambda: (admit_consultation(GIT, {"outcome": "ACCEPTED", "repository": FORK}),
                                admit_consultation(GIT, {"outcome": "ACCEPTED", "repository": GIT})),
            "commit_only": lambda: (admit_consultation(GIT, {"outcome": "ACCEPTED", "repository": FORK}, "commit_only"),
                                    admit_consultation(GIT, {"outcome": "ACCEPTED", "repository": GIT}, "commit_only"))},
           {"commit_only": "GR37"}),
    S5Case("outcomes_reading_no_subject_carry_no_repository",
           "UNQUALIFIED, FORK, ROLLBACK and RETIRED read no subject, so they need no link and carry none",
           ("ADMIT", "SCHEMA_RECORD"),
           {"settled": lambda: (admit_consultation(GIT, {"outcome": "UNQUALIFIED"}),
                                admit_consultation(GIT, {"outcome": "FORK", "repository": GIT}))}),
    # S-7 -------------------------------------------------------------------------------------------------
    S5Case("reconsult_when_none_stands", "status is only as fresh as the latest consultation (Manual §20.2)", True,
           {"settled": lambda: reconsult([], 40)}),
    S5Case("reconsult_after_unqualified", "an unreachable ledger is consulted again", True,
           {"settled": lambda: reconsult([{"outcome": "ACCEPTED", "position": 3},
                                          {"outcome": "UNQUALIFIED", "position": 9}], 40)}),
    S5Case("no_reconsult_by_default_after_accepted",
           "with no policy limit an ACCEPTED consultation stands; age alone is a policy trigger", False,
           {"settled": lambda: reconsult([{"outcome": "ACCEPTED", "position": 3}], 400)}),
    S5Case("reconsult_after_policy_positions",
           "a policy limit counts local admitted positions, a ledger fact, never wall-clock time (SD-87)", True,
           {"settled": lambda: reconsult([{"outcome": "ACCEPTED", "position": 3}], 60, after=50),
            "wall_clock": lambda: reconsult([{"outcome": "ACCEPTED", "position": 3}], 60, after=50,
                                            reading="wall_clock")},
           {"wall_clock": "SD-87"}),
    S5Case("newer_recorded_only_when_different", "the consultation records newer only for another triple",
           (None, ("lib", "s1", "r2"), None),
           {"settled": lambda: (newer_field(("lib", "s1", "r1"), ("lib", "s1", "r1")),
                                newer_field(("lib", "s1", "r1"), ("lib", "s1", "r2")),
                                newer_field(None, ("lib", "s1", "r2")))}),
    S5Case("newer_revision_is_advisory",
           "a newer external revision creates an advisory obligation, never a block (Manual §20.4)",
           {"kind": "COORDINATE", "key": ("NEWER_EXTERNAL", ("lib", "s1", "r2")), "holder": "principal or human",
            "blocks": False, "outcomes": ("AMEND", "DECLINE", "ESCALATE")},
           {"settled": lambda: newer_external([{"position": 7, "newer": ("lib", "s1", "r2")}], "r1")}),
    S5Case("declining_answers_it_without_latching",
           "a DECLINE naming the decision answers it (Manual §15.5); a further revision is a new decision",
           (None, ("NEWER_EXTERNAL", ("lib", "s1", "r3"))),
           {"settled": lambda: (newer_external([{"position": 7, "newer": ("lib", "s1", "r2")}], "r1",
                                               {("NEWER_EXTERNAL", ("lib", "s1", "r2"))}),
                                newer_external([{"position": 9, "newer": ("lib", "s1", "r3")}], "r1",
                                               {("NEWER_EXTERNAL", ("lib", "s1", "r2"))})["key"]),
            "latches": lambda: (newer_external([{"position": 7, "newer": ("lib", "s1", "r2")}], "r1",
                                               {("NEWER_EXTERNAL", ("lib", "s1", "r2"))}, "latches"),
                                newer_external([{"position": 9, "newer": ("lib", "s1", "r3")}], "r1",
                                               {("NEWER_EXTERNAL", ("lib", "s1", "r2"))}, "latches")["key"])},
           {"latches": "Manual §15.5; SD-36"}),
    S5Case("reconsult_after_adverse_is_not_automatic",
           "a standing FORK, ROLLBACK, RETIRED or NOT_ACCEPTED is a recorded status, not an unreachable ledger; only "
           "UNQUALIFIED re-triggers (a design choice: the ledger's state, not the network, changed)", False,
           {"settled": lambda: reconsult([{"outcome": "FORK", "position": 9}], 40)}),
    S5Case("reconsult_at_exactly_the_policy_limit", "the limit is inclusive", True,
           {"settled": lambda: reconsult([{"outcome": "ACCEPTED", "position": 10}], 60, after=50)}),
    S5Case("later_consultation_without_newer_discharges", "the latest consultation decides", None,
           {"settled": lambda: newer_external([{"position": 7, "newer": ("lib", "s1", "r2")},
                                               {"position": 9, "newer": None}], "r1")}),
    S5Case("pin_moved_to_the_newer_revision_discharges", "an ordinary pin change answers it", None,
           {"settled": lambda: newer_external([{"position": 7, "newer": ("lib", "s1", "r2")}], "r2")}),
]
