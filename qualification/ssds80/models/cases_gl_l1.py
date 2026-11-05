"""Gate-lift plan L1a, gap G1: cases for a slot's closed `NONE` vocabulary and reading R1.

Expectations are written from Manual §13.5 ("`NONE` with an enumerated reason"; an empty required slot without a
typed reason is `INCOMPLETE`), reading E27, the G2 workplan's §13.5 S-10 row (`PEM_UNAVAILABLE` a closed
enumeration member), S-10 item 7 (each memory slot may instead be `NONE` with `PEM_UNAVAILABLE`), SSDP 7.2.1's
"report each unanswered part as a gap, never as none", and schema 1's `content_ref` shape; never from running the
rules. The three general reasons are the author's proposal, for the stakeholder (gate-lift plan §4.1, G1).
"""

from __future__ import annotations

from cases_s5_1 import S5Case
from slots_l1 import filled

D = "sha256:" + "a" * 64
HOME = {"store": "HOME", "digest": D, "media_type": "text/markdown", "locator": "issues/12"}
REFS = (HOME, {"store": "LEDGER", "digest": D, "media_type": "application/json"}, "notes.md", {"digest": D},
        {"store": "WIKI", "digest": D, "media_type": "text/markdown"},
        {"store": "REPO", "digest": D, "media_type": "text/plain", "path": "x"})

CASES = [
    S5Case("none_reason_is_closed",
           "a general slot's NONE takes only an enumerated reason: NONE_FOUND, NONE_MADE, NOT_APPLICABLE; a fixture's "
           "NO_DEVIATION, an empty reason and a free token are not filled (§13.5 'an enumerated reason'; the §13.5 "
           "S-10 row)", (True, True, True, False, False, False),
           {"settled": lambda: tuple(filled("findings", {"none": r}) for r in
                                     ("NONE_FOUND", "NONE_MADE", "NOT_APPLICABLE", "NO_DEVIATION", "", "because")),
            "open_token": lambda: tuple(filled("findings", {"none": r}, "open_token") for r in
                                        ("NONE_FOUND", "NONE_MADE", "NOT_APPLICABLE", "NO_DEVIATION", "",
                                         "because"))},
           {"open_token": "the §13.5 S-10 row: a closed enumeration at L1 (E27's interim ends)"}),
    S5Case("pem_unavailable_only_on_memory_slots",
           "PEM_UNAVAILABLE fills a memory slot and no other (S-10 item 7; template 4 reads it only there)",
           (True, True, True, False),
           {"settled": lambda: (filled("pem_activation", {"none": "PEM_UNAVAILABLE"}),
                                filled("historical_applicability", {"none": "PEM_UNAVAILABLE"}),
                                filled("closeout_learning", {"none": "PEM_UNAVAILABLE"}),
                                filled("findings", {"none": "PEM_UNAVAILABLE"})),
            "pem_anywhere": lambda: (filled("pem_activation", {"none": "PEM_UNAVAILABLE"}, "pem_anywhere"),
                                     filled("historical_applicability", {"none": "PEM_UNAVAILABLE"}, "pem_anywhere"),
                                     filled("closeout_learning", {"none": "PEM_UNAVAILABLE"}, "pem_anywhere"),
                                     filled("findings", {"none": "PEM_UNAVAILABLE"}, "pem_anywhere"))},
           {"pem_anywhere": "S-10 item 7: the memory slots' NONE reason"}),
    S5Case("memory_slot_takes_no_general_reason",
           "a memory slot's NONE is only PEM_UNAVAILABLE: an occasion that fired is answered, never NONE_FOUND "
           "(S-10 item 7)", (False, False),
           {"settled": lambda: (filled("closeout_learning", {"none": "NONE_FOUND"}),
                                filled("pem_activation", {"none": "NOT_APPLICABLE"})),
            "general_set_on_memory": lambda: (filled("closeout_learning", {"none": "NONE_FOUND"},
                                                     "general_set_on_memory"),
                                              filled("pem_activation", {"none": "NOT_APPLICABLE"},
                                                     "general_set_on_memory"))},
           {"general_set_on_memory": "S-10 item 7"}),
    S5Case("ref_is_a_content_reference",
           "a slot's reference is catalogue §3.2's content reference {store, digest, media_type, locator?}: a HOME "
           "reference with a locator is filled; a free string, a bare digest, an unknown store and an extra member are "
           "not (reading R1; schema 1's envelope refs)", (True, True, False, False, False, False),
           {"settled": lambda: tuple(filled("claims", {"ref": r}) for r in REFS),
            "ref_string": lambda: tuple(filled("claims", {"ref": r}, "ref_string") for r in REFS),
            "digest_only": lambda: tuple(filled("claims", {"ref": r}, "digest_only") for r in REFS)},
           {"ref_string": "reading R1: a C7 closed reference, never a free string",
            "digest_only": "catalogue §3.2: a content reference names its store, so a HOME narrative is locatable"}),
    S5Case("none_carries_an_optional_because",
           "a NONE may carry a content reference to its rationale ('None material, because ...'); any other member, "
           "a malformed because, or a lowercase reason is not filled, and is never read as a typed value",
           (True, True, False, False, False, False),
           {"settled": lambda: (filled("retention", {"none": "NOT_APPLICABLE"}),
                                filled("retention", {"none": "NOT_APPLICABLE", "because": HOME}),
                                filled("retention", {"none": "NOT_APPLICABLE", "because": "see notes"}),
                                filled("findings", {"none": "BOGUS", "x": 1}),
                                filled("findings", {"ref": HOME, "x": 1}),
                                filled("findings", {"none": "none_found"})),
            "extra_member_typed": lambda: (filled("retention", {"none": "NOT_APPLICABLE"}, "extra_member_typed"),
                                           filled("retention", {"none": "NOT_APPLICABLE", "because": HOME},
                                                  "extra_member_typed"),
                                           filled("retention", {"none": "NOT_APPLICABLE", "because": "see notes"},
                                                  "extra_member_typed"),
                                           filled("findings", {"none": "BOGUS", "x": 1}, "extra_member_typed"),
                                           filled("findings", {"ref": HOME, "x": 1}, "extra_member_typed"),
                                           filled("findings", {"none": "none_found"}, "extra_member_typed"))},
           {"extra_member_typed": "C7: a none/ref object is closed, never a typed value by fallthrough"}),
    S5Case("unanswered_is_a_gap_not_none",
           "a missing, null or empty value is empty (INCOMPLETE), and a typed value is filled (§13.5; SSDP 7.2.1 "
           "'a gap, never a none')", (False, False, False, False, True),
           {"settled": lambda: (filled("claims", None), filled("claims", ""), filled("claims", []),
                                filled("claims", {}), filled("claims", [{"claim": "c", "records": []}]))}),
]
