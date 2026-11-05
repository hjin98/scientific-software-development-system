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
           "a slot's reference is schema 1's closed content_ref {digest}; a free string, an extra member or a "
           "malformed digest is not filled (reading R1)", (True, False, False, False),
           {"settled": lambda: (filled("claims", {"ref": {"digest": D}}), filled("claims", {"ref": "notes.md"}),
                                filled("claims", {"ref": {"digest": D, "path": "x"}}),
                                filled("claims", {"ref": {"digest": "sha256:xyz"}})),
            "ref_string": lambda: (filled("claims", {"ref": {"digest": D}}, "ref_string"),
                                   filled("claims", {"ref": "notes.md"}, "ref_string"),
                                   filled("claims", {"ref": {"digest": D, "path": "x"}}, "ref_string"),
                                   filled("claims", {"ref": {"digest": "sha256:xyz"}}, "ref_string"))},
           {"ref_string": "reading R1: a C7 closed reference, never a free string"}),
    S5Case("unanswered_is_a_gap_not_none",
           "a missing, null or empty value is empty (INCOMPLETE), and a typed value is filled (§13.5; SSDP 7.2.1 "
           "'a gap, never a none')", (False, False, False, False, True),
           {"settled": lambda: (filled("claims", None), filled("claims", ""), filled("claims", []),
                                filled("claims", {}), filled("claims", [{"claim": "c", "records": []}]))}),
]
