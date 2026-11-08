"""Gate-lift plan §4.8 (L6, R90): the integration design's I10 (fences and settlement) and catalogue §22.3's
failure-point table as cases, over a small text model of the publisher, the ledger and the integration ref.

Governing SSDP version: 7.2.1. Design evidence only (DS-001). The production code never imports this module, and the
model never imports the production code: it is a reading of the texts, not of ``derivation`` or ``admission``.

Expectations are written from catalogue §22.1-§22.3 (the publisher, fencing, settlement, the ABA policy, the
procedure and "Every failure point"), §31.4, the integration design I9-I10 (accepted as SD-164 to SD-170, I10 amended
by SD-176 to SD-178), the gate-lift plan's R77-R92, and the Review findings 362af9f N1/N6, 61cd09b N2/N6 and 730490D
N2/N3; never from running the rules. ``refutes`` names the source each refuted reading is raised against.

The model. A commit is ``(tree, parents)``; the ref ``L`` is one commit identity; ``reaches(a, b)`` is "``b`` is ``a``
or an ancestor of ``a``". A ledger entry is a dict: an ``ADMISSION`` (``obs``, ``B``, ``C``, its incarnation, its
decision), an ``ABSORPTION`` (``obs``, ``fence`` ``(B_n, F_k)`` or None, its incarnation) or a ``RECOVERY`` (``obs``
None, §22.1). An effect is ``(B_n, C_n)`` of an accepted admission with ``C_n != B_n``, or ``(B_n, F_k)`` of a
fencing absorption (I9). ``pub`` is §22.2's table, for a fence effect with ``F_k`` alone counting (I9, re-check NB2).
The procedure is §22.3's, run by one incarnation over the head entry's pending effect; incarnations may crash or
pause between reading ``L`` and their compare-and-swap.
"""

from __future__ import annotations

from cases_s5_1 import S5Case

PENDING, PUBLISHED, OVERTAKEN = "PENDING", "PUBLISHED", "OVERTAKEN"


# ---------------------------------------------------------------------------------------------- the commit graph


class World:
    """The integration ref, the commit graph, the ledger, and the incarnations' memories (§22.3: no durable log)."""

    def __init__(self, reading: str = "settled") -> None:
        self.reading = reading
        self.commits: dict[str, tuple[str, tuple[str, ...]]] = {"B": ("t0", ())}
        self.ref = "B"
        self.ledger: list[dict] = [{"kind": "GENESIS", "obs": None, "E": "B"}]
        self.attempted: dict[str, set[int]] = {}
        self.paused: dict[str, tuple[str, str]] = {}  # incarnation -> the compare-and-swap it is about to perform
        self.requests: dict[str, tuple[str, int]] = {}  # request identity -> (decision, position)

    # -- commits ---------------------------------------------------------------------------------------------------

    def commit(self, name: str, tree: str, *parents: str) -> str:
        self.commits[name] = (tree, tuple(parents))
        return name

    def tree(self, c: str) -> str:
        return self.commits[c][0]

    def reaches(self, a: str, b: str) -> bool:
        seen, stack = set(), [a]
        while stack:
            c = stack.pop()
            if c == b:
                return True
            if c not in seen:
                seen.add(c)
                stack.extend(self.commits[c][1])
        return False

    def cas(self, frm: str, to: str) -> bool:
        """The integration ref's compare-and-swap (§22.3): it never overwrites foreign work."""

        if self.ref != frm:
            return False
        self.ref = to
        return True

    def foreign(self, to: str) -> None:
        """A writer outside SSDS moves the ref (a push, a force-push, a reset)."""

        self.ref = to

    # -- the ledger (S0, from the ledger alone) ---------------------------------------------------------------------

    def expected(self, upto: int | None = None) -> str:
        e = None
        for x in self.ledger[: (len(self.ledger) if upto is None else upto + 1)]:
            if x["kind"] == "GENESIS":
                e = x["E"]
            elif x["kind"] == "ADMISSION" and x["decision"] == "ACCEPT":
                e = x["C"]
            elif x["kind"] == "ABSORPTION":
                e = x["fence"][1] if x["fence"] else x["obs"]
        return e

    def effect(self, i: int) -> tuple[str, str, str] | None:
        """``(B, C, kind)`` of entry ``i``'s publication effect (I9), or None."""

        x = self.ledger[i]
        if x["kind"] == "ADMISSION" and x["decision"] == "ACCEPT" and x["C"] != x["B"]:
            return x["B"], x["C"], "admission"
        if x["kind"] == "ABSORPTION" and x["fence"] and self.reading != "admission_effects_only":
            if self.fenced_by(i) is not None:
                return x["fence"][0], x["fence"][1], "fence"
        return None

    def equivalent(self, x: str, b: str, c: str) -> bool:
        """§22.1: a commit that descends from ``B_n`` and has ``C_n``'s tree."""

        return self.tree(x) == self.tree(c) and self.reaches(x, b)

    def pub(self, i: int, upto: int | None = None) -> str:
        """§22.2's table for entry ``i``'s effect, read by the first later entry carrying ``obs``; a fence effect has
        no equivalent publication (I9, re-check NB2), unless the reading is ``fence_equivalence``."""

        b, c, kind = self.effect(i)
        counts_equivalent = kind == "admission" or self.reading == "fence_equivalence"
        last = len(self.ledger) if upto is None else upto + 1
        for x in self.ledger[i + 1: last]:
            obs = x["obs"]
            if obs is None:
                continue  # a recovery entry leaves pub PENDING (§22.1, §31.4)
            if obs == c or self.reaches(obs, c) or (counts_equivalent and self.equivalent(obs, b, c)):
                return PUBLISHED
            return OVERTAKEN
        return PENDING

    def late(self, n: int, upto: int | None = None) -> bool:
        """§22.2: ``pub(n) = OVERTAKEN`` and a later ``obs`` newly reaches ``C_n`` (or an equivalent publication)."""

        if self.pub(n, upto) != OVERTAKEN:
            return False
        b, c, _ = self.effect(n)
        last = len(self.ledger) if upto is None else upto + 1
        return any(x["obs"] is not None and (self.reaches(x["obs"], c) or self.equivalent(x["obs"], b, c))
                   for x in self.ledger[n + 1: last])

    def fenced_by(self, k: int) -> int | None:
        """R77: absorption ``k`` with fence ``(base, F_k)`` and ``obs_k = base`` fences the latest accepted admission
        before ``k`` with an effect whose base is ``base``, when nothing strictly between settles it (a non-null
        ``obs`` other than ``B_n``) or is another accepted admission with an effect."""

        x = self.ledger[k]
        if x["kind"] != "ABSORPTION" or not x["fence"] or x["obs"] != x["fence"][0]:
            return None
        base = x["fence"][0]
        for m in range(k - 1, 0, -1):
            y = self.ledger[m]
            if y["kind"] == "ADMISSION" and y["decision"] == "ACCEPT" and y["C"] != y["B"]:
                return m if y["B"] == base else None
            if y["obs"] is not None and y["obs"] != base:
                return None
        return None

    def fences(self, n: int, upto: int | None = None) -> list[int]:
        last = len(self.ledger) if upto is None else upto + 1
        return [k for k in range(1, last) if self.fenced_by(k) == n]

    def settled(self, n: int, upto: int | None = None) -> bool:
        """§22.3: "settled iff some later admitted entry's obs is not B_n"; across a chain of fences "only an
        observation away from B_n" settles (R78). ``non_pending``: any later entry that classifies ``pub(n)``."""

        b = self.ledger[n]["B"]
        last = len(self.ledger) if upto is None else upto + 1
        later = [x["obs"] for x in self.ledger[n + 1: last] if x["obs"] is not None]
        if self.reading == "non_pending":
            return bool(later)
        return any(obs != b for obs in later)

    # -- the attentions and Admission's step 7 (I10; R80-R82, R84) -------------------------------------------------

    def answer(self, n: int, target: str) -> str | None:
        found = [x for x in self.ledger if x["kind"] == "ADMISSION" and x["decision"] == "ACCEPT"
                 and x.get("decides") == (target, n)]
        return found[0]["outcome"] if found else None

    def attentions(self, n: int, upto: int | None = None) -> list[tuple[str, str]]:
        """``(target, readiness)`` of the attentions derived for ``n``: the late attention once ``late(n)``; the fence
        attention from the first fence, until answered, never once ``late(n)`` (one event, one decision); the
        ``both`` reading keeps the fence attention after ``late(n)``."""

        out = []
        late = self.late(n, upto)
        if late and self.answer(n, "late") is None:
            out.append(("late", "READY"))
        if self.fences(n, upto) and (not late or self.reading == "both") and self.answer(n, "fence") is None:
            out.append(("fence", "READY" if self.settled(n, upto) else "WAITING"))
        return out

    def decide(self, n: int, target: str, outcome: str = "ACCEPT", never_lost: bool = False,
               rid: str | None = None, obs: str | None = None) -> str:
        """A human's request carrying one decision, judged at the held head: ``ADMIT`` or a refusal code. Its entry
        observes ``obs`` (the live ref by default) and is appended only where the entry-shape rule allows an admission
        there (§22.1: ``obs`` is the expected head); otherwise the procedure or an absorption comes first and nothing
        of this request is appended. An identical request returns its recorded decision and appends nothing (§22.3,
        "submit by request identity returns the recorded decision")."""

        if rid is not None and rid in self.requests:
            return self.requests[rid][0]
        held = len(self.ledger) - 1
        if self.reading == "own_entry":
            held += 1  # the refusing entry itself counted: refuted by §31.4 "admissible only after that observation"
            self.ledger.append({"kind": "ADMISSION", "obs": obs or self.ref, "B": self.expected(),
                                "C": self.expected(), "decision": "REJECT", "inc": "admission"})
        if never_lost:
            code = "ADMIT"  # §8.3 step 7: "Never-lost records are admitted whatever the state of their task" (F41)
        elif target == "fence" and self.fences(n, held) and not self.settled(n, held):
            code = "NOT_SETTLED"  # R84, checked before the target test
        elif outcome not in ("ACCEPT", "REJECT"):
            code = "SCHEMA_UNSUPPORTED"  # R82: ACKNOWLEDGE, ANSWER, REDIRECT, MOOT
        elif target not in {t for t, _ in self.attentions(n, held)}:
            code = "OBLIGATION_NOT_DERIVED"  # R81: answered already, or the other event's attention (R80)
        else:
            code = "ADMIT"
        if self.reading == "own_entry":
            self.ledger.pop()
        e = self.expected()
        if (obs or self.ref) != e:
            return code
        self.ledger.append({"kind": "ADMISSION", "obs": obs or self.ref, "B": e, "C": e, "inc": "admission",
                            "decision": "ACCEPT" if code == "ADMIT" else "REJECT",
                            **({"decides": (target, n), "outcome": outcome} if code == "ADMIT" else {})})
        if rid is not None:
            self.requests[rid] = (code, len(self.ledger) - 1)
        return code

    # -- the publisher (§22.3's procedure; I9) ---------------------------------------------------------------------

    def admit(self, c: str, inc: str) -> int:
        """An admission ``B -> C`` decided by incarnation ``inc`` at the expected head: ``inc`` is its publisher."""

        e = self.expected()
        self.ledger.append({"kind": "ADMISSION", "obs": e, "B": e, "C": c, "inc": inc, "decision": "ACCEPT"})
        return len(self.ledger) - 1

    def pending_head(self) -> int | None:
        i = len(self.ledger) - 1
        return i if self.effect(i) is not None and self.pub(i) == PENDING else None

    def fence_commit(self, n: int, k: int) -> str:
        """§22.3: tree ``tree(B_n)``, parent ``B_n``, message ``ssds fence <ledger_id> #<n> by #<k>``."""

        b = self.ledger[n]["B"]
        return self.commit(f"ssds fence demo #{n} by #{k}", self.tree(b), b)

    def step(self, inc: str, pause: bool = False) -> str:
        """One pass of §22.3's procedure by ``inc``; with ``pause`` it stops after deciding a compare-and-swap."""

        L = self.ref
        i = self.pending_head()
        if i is None:
            if L != self.expected():
                self.ledger.append({"kind": "ABSORPTION", "obs": L, "fence": None, "inc": inc})
                return "ABSORB"
            return "IDLE"
        b, c, kind = self.effect(i)
        publisher = self.ledger[i]["inc"]
        restarted = self.reading == "restart_is_publisher" and publisher.split("#")[0] == inc.split("#")[0]
        if L == b and (inc == publisher or restarted) and i not in self.attempted.setdefault(inc, set()):
            self.attempted[inc].add(i)
            if pause:
                self.paused[inc] = (b, c)
                return "PAUSED"
            self.cas(b, c)
            return "CAS"
        if L == b:
            if self.reading == "absorb_instead_of_fence":
                self.ledger.append({"kind": "ABSORPTION", "obs": L, "fence": None, "inc": inc})
                return "ABSORB"
            n = i if kind == "admission" else self.fenced_by(i)
            k = len(self.ledger)
            f = self.fence_commit(n, k)
            self.ledger.append({"kind": "ABSORPTION", "obs": b, "fence": (b, f), "inc": inc})
            return "FENCE"
        self.ledger.append({"kind": "ABSORPTION", "obs": L, "fence": None, "inc": inc})
        return "RECORD" if L == c or (kind == "admission" and self.equivalent(L, b, c)) else "ABSORB"

    def resume(self, inc: str) -> bool | None:
        """A paused incarnation performs the compare-and-swap it had decided on (None: it decided none)."""

        if inc not in self.paused:
            return None
        b, c = self.paused.pop(inc)
        return self.cas(b, c)


# ---------------------------------------------------------------------------------------------------- scenarios


def admitted(reading: str = "settled") -> tuple[World, int]:
    """Admission ``n`` of ``B -> C`` by incarnation ``P#1``, ``C`` a child of ``B`` changing its tree."""

    w = World(reading)
    w.commit("C", "t1", "B")
    return w, w.admit("C", "P#1")


def crash_before_cas(reading: str = "settled"):
    """§22.3: "Crash before the compare-and-swap: the publisher is gone; a takeover fences." The restart of ``P`` is a
    new incarnation ``P#2`` ("A restarted process is a new incarnation")."""

    w, n = admitted(reading)
    first = w.step("P#2")  # P#1 crashed before its compare-and-swap; after the takeover wait
    if first != "FENCE":
        return first, w.ref
    k = len(w.ledger) - 1
    second = w.step("P#2")  # k's own publisher performs B_n -> F_k
    third = w.step("P#2")  # L = F_k: the next entry records it
    return first, second, third, w.ref == w.ledger[k]["fence"][1], w.pub(n), w.settled(n)


def cas_loses(foreign_contains_c: bool):
    """§22.3: "Compare-and-swap loses to a foreign push: the successor is an absorption, OVERTAKEN unless the foreign
    history contains C_n.\""""

    w, n = admitted()
    w.commit("X", "tx", "C" if foreign_contains_c else "B")
    w.step("P#1", pause=True)
    w.foreign("X")
    lost = w.resume("P#1")
    return lost, w.step("P#1"), w.pub(n)


def cas_then_crash(later: str | None):
    """§22.3: "Compare-and-swap succeeds, then crash: restart reads L; C_n gives a consistent successor; later foreign
    movement gives an absorption classified by reachability"; §31.4: "before restart ledger-only replay gives
    PENDING; after restart the new incarnation is not the publisher"."""

    w, n = admitted()
    w.step("P#1")  # B_n -> C_n; P#1 crashes before recording
    before = w.pub(n)
    if later == "above":
        w.foreign(w.commit("Y", "ty", "C"))
    elif later == "force":
        w.foreign(w.commit("Z", "tz", "B"))
    return before, w.step("P#2"), w.pub(n)


def commit_point(proved_never_admitted: bool | None):
    """§22.3: "Successor appended but not admitted: it is the single provisional entry; restart completes its
    anchoring; if it vanished and is proved never admitted, read L again and append a new successor" (§22.4)."""

    if proved_never_admitted is None:
        return "COMPLETE_ANCHORING"
    return "READ_L_AND_APPEND" if proved_never_admitted else "LOSS"


def response_lost(reading: str = "settled"):
    """§22.3: "Successor admitted, response lost: submit by request identity returns the recorded decision"; R78: so
    a NOT_SETTLED refusal replayed stays refused, and a fresh request bound to the later head is needed."""

    w, n = admitted(reading)
    w.step("P#2")  # fence
    w.step("P#2")  # F_k lands; idle afterwards: §22.3 makes recording optional
    size = len(w.ledger)
    first = w.decide(n, "fence", rid="r1")
    replay = w.decide(n, "fence", rid="r1")
    appended_by_replay = len(w.ledger) - size - 1
    fresh = w.decide(n, "fence", rid="r2")
    return first, replay, appended_by_replay, fresh


def racing_hosts():
    """§22.3: "Two hosts racing to reconcile: the ledger compare-and-swap admits one; the loser re-derives from the
    winner's obs." Both read ``L = C_n`` at the same ledger length; only the first append succeeds."""

    w, n = admitted()
    w.step("P#1")  # C_n landed
    size = len(w.ledger)
    winner = w.step("H1")
    loser_append = len(w.ledger) == size  # the ledger CAS from `size` is gone
    return winner, loser_append, w.step("H2"), w.pub(n)


def paused_publisher_keep(reading: str = "settled"):
    """§22.3: "Publisher paused, takeover fences, human decides, publisher resumes: its compare-and-swap from B_n
    fails against F_k"; §31.4: "human decides keep"."""

    w, n = admitted(reading)
    w.step("P#1", pause=True)
    taken = w.step("Q#1")
    w.step("Q#1")
    w.step("Q#1")
    decision = w.decide(n, "fence", "REJECT") if w.fences(n) else "NO_FENCE"
    resumed = w.resume("P#1")
    return taken, decision, resumed, w.ref == "C"


def fence_publisher_paused(reading: str = "settled"):
    """§22.3: "Fence publisher paused: another incarnation fences again with a new fence commit"; I9: a fence effect
    is pending until ``F_k`` is reached; §31.4 / 730490D N3: "Two fence publishers paused in turn: the second
    classifies the first OVERTAKEN while the ref shows B_n, and a decision stays inadmissible until an entry observes
    the ref away from B_n"."""

    w, n = admitted(reading)
    w.step("P#1", pause=True)  # n's publisher pauses before B_n -> C_n
    w.step("Q#1")  # takeover: fence k
    k = len(w.ledger) - 1
    w.step("Q#1", pause=True)  # k's publisher pauses before B_n -> F_k
    again = w.step("R#1")  # the third incarnation finds L = B_n
    k2 = len(w.ledger) - 1
    new_fence = again == "FENCE" and w.ledger[k2]["fence"][1] != w.ledger[k]["fence"][1]
    first_overtaken = w.pub(k) == OVERTAKEN if w.effect(k) else None
    while_b = w.decide(n, "fence")  # the ref still shows B_n
    w.step("R#1")  # R#1 publishes F_k2 if it fenced
    p_resumes = w.resume("P#1")  # the stale publisher of n
    q_resumes = w.resume("Q#1")  # the paused publisher of k
    w.step("R#1")  # the next entry observes the ref
    return again, new_fence, first_overtaken, while_b, p_resumes, q_resumes, w.late(n)


def foreign_return_after_fence(kept: bool):
    """§22.3's ABA policy: "After a fence, a foreign writer returning the ref to exactly B_n while a stale publisher
    resumes is outside SSDS's control: detected as LATE_PUBLICATION, never prevented"; 730490D N2: detection and
    CRITICAL attention, also after a human kept the fence; I10: one event, one decision."""

    w, n = admitted()
    w.step("P#1", pause=True)
    w.step("Q#1"), w.step("Q#1"), w.step("Q#1")  # fenced, landed, recorded: settled
    if kept:
        w.decide(n, "fence", "REJECT")
    w.foreign("B")
    resumed = w.resume("P#1")
    w.step("Q#2")  # the next entry observes C_n
    return resumed, w.late(n), w.attentions(n), w.decide(n, "fence", "ACCEPT")


# ------------------------------------------------------------------------------------------- I10's derived facts


def fence_identification():
    """R77 over hand-built ledgers: a chain of fences resolves to one ``n``; recovery entries, refused requests and a
    plain absorption of ``B_n`` may lie between; an intervening settling entry, another effectful admission, or a
    malformed section (``obs != base``) fences nothing; a records-only admission is never fenced (Phase F step 6's
    row, "a records-only admission never fenced")."""

    def ledger(*between, obs_k="B", records_only=False):
        w = World()
        w.commit("C", "t1", "B")
        w.commit("F", "t0", "B")
        n = w.admit("B" if records_only else "C", "P#1")
        for x in between:
            w.ledger.append(dict(x))
        w.ledger.append({"kind": "ABSORPTION", "obs": obs_k, "fence": ("B", "F"), "inc": "Q#1"})
        return w.fenced_by(len(w.ledger) - 1), n

    fence = {"kind": "ABSORPTION", "obs": "B", "fence": ("B", "F0"), "inc": "Q#0"}
    recovery = {"kind": "RECOVERY", "obs": None}
    refused = {"kind": "ADMISSION", "obs": "B", "B": "C", "C": "C", "decision": "REJECT", "inc": "A"}
    plain = {"kind": "ABSORPTION", "obs": "B", "fence": None, "inc": "A"}
    away = {"kind": "ABSORPTION", "obs": "X", "fence": None, "inc": "A"}
    effect = {"kind": "ADMISSION", "obs": "C", "B": "C", "C": "D", "decision": "ACCEPT", "inc": "A"}

    def fenced(*between, **kw):
        got, n = ledger(*between, **kw)
        return got == n

    return (fenced(), fenced(fence), fenced(recovery, fence, recovery), fenced(plain, refused), fenced(away),
            fenced(effect), fenced(obs_k="C"), fenced(records_only=True))


def one_attention_across_a_chain():
    """R80: "Derived from the first fencing absorption of n"; one per ``n`` across a chain (one decision answers
    it)."""

    w, n = admitted()
    w.step("P#1", pause=True)
    w.step("Q#1")
    w.step("Q#1", pause=True)
    w.step("R#1")
    return len(w.fences(n)), w.attentions(n)


def recovery_settles_nothing():
    """§22.1 and §31.4: "Recovery entries carry no obs and leave pub = PENDING"; R78: a null obs settles nothing."""

    w, n = admitted()
    w.step("P#2")  # fence (its obs = B_n)
    w.ledger.append({"kind": "RECOVERY", "obs": None})
    return w.settled(n), w.decide(n, "fence")


def outcomes(landed: str, outcome: str) -> str:
    """I10's table: what a counted decision derives (with R85, R86, R91 and SD-176)."""

    return {("fence", "ACCEPT"): "RE-DISPATCH: new task and enactment onto the fence",
            ("fence", "REJECT"): "COORDINATE(plan) kept-fence: AMEND or DECLINE",
            ("late", "ACCEPT"): "KEEP C_n: JOINT_INVARIANT for the reaching absorption",
            ("late", "REJECT"): "COORDINATE(plan) late-revert: AMEND only"}[(landed, outcome)]


def decision_codes():
    """R81, R82, R84 and F41 at an idle landed fence (``L = F_k``, not yet observed: unsettled), then after the first
    refusal's entry observed ``F_k`` (settled; R78's stated cost)."""

    def landed() -> tuple[World, int]:
        w, n = admitted()
        w.step("P#2")  # the takeover fences
        w.step("P#2")  # F_k lands; recording it is optional (§22.3), so none is invented
        return w, n

    w1, n1 = landed()
    never_lost = w1.decide(n1, "fence", never_lost=True)
    w, n = landed()
    return (never_lost, w.decide(n, "fence"), w.decide(n, "fence", "ACKNOWLEDGE"), w.decide(n, "late"),
            w.decide(n, "fence", "REJECT"), w.decide(n, "fence", "ACCEPT"))


def fence_effect_publication(reading: str = "settled"):
    """I9: "a fence effect has no equivalent publication ... pub(k) = PUBLISHED iff some later obs equals F_k or
    reaches it"; ``F_k`` has ``tree(B_n)``, so with equivalence ``B_n`` itself would count (re-check NB2, probe p4)."""

    w, n = admitted(reading)
    w.step("P#1", pause=True)
    w.step("Q#1")  # fence k, its effect pending
    k = len(w.ledger) - 1
    pending = w.pub(k)
    w.ledger.append({"kind": "ABSORPTION", "obs": "B", "fence": None, "inc": "A"})  # an entry observing B_n
    at_b = w.pub(k)
    return pending, at_b, w.ledger[k]["fence"][1] != w.fence_commit(n, k + 1)


# ------------------------------------------------------------------------------- the group 4 consequences (§22.3)


def regating(reading: str = "settled"):
    """61cd09b N6, from §22.3: "the fence restores tree(B_n), so every NATIVE D1/D2 subject n changed starts a new run
    at its earlier revision and needs a new revising review, acceptance and gate even if the fence is kept"; 61cd09b
    N2: "a new run identified by the fencing absorption (§10.2)". A subject's run is the event at which its revision
    took its current value (§10.2); ``bytes_reuse`` reads the earlier run back when the bytes return (refuted by S5
    revert_starts_a_new_run)."""

    revisions = [("r1", "e1"), ("r2", "n"), ("r1", "k")]  # (revision, event): accepted at e1, changed by n, fenced at k
    accepted_in = ("r1", "e1")
    rev, event = revisions[-1]
    if reading == "bytes_reuse":
        event = next(e for r, e in revisions if r == rev)
    owed = set() if (rev, event) == accepted_in else {"REVIEW(s, r1)", "ACCEPT", "GATE"}
    return rev, event, frozenset(owed)


def reapplication(reading: str = "settled"):
    """362af9f N6 and N1, SD-26: re-application after a fence ``ACCEPT`` "is a new task and enactment" (§22.3, R12),
    and the old enactment's second integration is refused ``OBLIGATION_REENACTED`` ("one enactment, one
    integration"). ``revalidate_old``: the old enactment's request revalidated onto the fence (362af9f N1's
    contradiction, which SD-26 resolved)."""

    integrated = {"task-1": "n"}

    def integrate(enactment: str) -> str:
        if enactment in integrated and reading != "revalidate_old":
            return "OBLIGATION_REENACTED"
        integrated[enactment] = "later"
        return "INTEGRATES"

    new_enactment = "task-1" if reading == "revalidate_old" else "task-2"
    return integrate("task-1"), new_enactment != "task-1", integrate(new_enactment) if new_enactment != "task-1" \
        else "NO_NEW_ENACTMENT"


# ------------------------------------------------------------------------------------------------------- the cases

CASES = [
    # I10 / R77-R79: S0 facts ---------------------------------------------------------------------------------------
    S5Case("a_fence_identifies_its_admission",
           "R77: a fence of n, a chain, recovery entries and refused requests and a plain absorption of B_n between: "
           "fenced; an observation away from B_n, another effectful admission, obs != base, a records-only admission: "
           "nothing fenced", (True, True, True, True, False, False, False, False),
           {"settled": fence_identification}),
    S5Case("one_attention_from_the_first_fence_across_a_chain",
           "R80: derived from the first fencing absorption, one per n; waiting until settled (§15: 'raised when the "
           "fence is admitted, decidable once it settles')", (2, [("fence", "WAITING")]),
           {"settled": one_attention_across_a_chain}),
    S5Case("a_recovery_entry_settles_nothing",
           "§22.1, §31.4: recovery entries carry no obs; R78: a null obs settles nothing", (False, "NOT_SETTLED"),
           {"settled": recovery_settles_nothing}),
    S5Case("decision_codes",
           "F41: a never-lost record admitted while unsettled; R84: NOT_SETTLED while unsettled; after settlement "
           "R82's widened target admits ACCEPT/REJECT once (R81: the first that counts), other outcomes "
           "SCHEMA_UNSUPPORTED, the late attention not derived without late(n)",
           ("ADMIT", "NOT_SETTLED", "SCHEMA_UNSUPPORTED", "OBLIGATION_NOT_DERIVED", "ADMIT", "OBLIGATION_NOT_DERIVED"),
           {"settled": decision_codes}),
    S5Case("the_outcome_table",
           "I10's table with SD-176: fence ACCEPT re-dispatches, REJECT keeps (kept-fence COORDINATE, AMEND or "
           "DECLINE); late ACCEPT keeps C_n with JOINT_INVARIANT, REJECT reverts by COORDINATE answered only by AMEND",
           ("RE-DISPATCH: new task and enactment onto the fence", "COORDINATE(plan) kept-fence: AMEND or DECLINE",
            "KEEP C_n: JOINT_INVARIANT for the reaching absorption", "COORDINATE(plan) late-revert: AMEND only"),
           {"settled": lambda: (outcomes("fence", "ACCEPT"), outcomes("fence", "REJECT"), outcomes("late", "ACCEPT"),
                                outcomes("late", "REJECT"))}),
    S5Case("a_fence_effect_has_no_equivalent_publication",
           "I9 (re-check NB2): pub(k) is PUBLISHED only when F_k itself is observed or reached; an entry observing "
           "B_n leaves it OVERTAKEN; distinct fences have distinct identities (§22.3)", (PENDING, OVERTAKEN, True),
           {"settled": fence_effect_publication,
            "fence_equivalence": lambda: fence_effect_publication("fence_equivalence")},
           {"fence_equivalence": "I9, re-check NB2: tree(F_k) = tree(B_n) makes B_n itself an 'equivalent'"}),
    # §22.3's failure-point table ----------------------------------------------------------------------------------
    S5Case("crash_before_the_compare_and_swap",
           "§22.3: the publisher is gone; a takeover fences; a restarted process is a new incarnation, never the "
           "publisher; the fence lands and its observation settles n",
           ("FENCE", "CAS", "RECORD", True, OVERTAKEN, True),
           {"settled": crash_before_cas, "restart_is_publisher": lambda: crash_before_cas("restart_is_publisher")},
           {"restart_is_publisher": "§22.3: 'A restarted process is a new incarnation'; §31.4 'a copied or restored "
                                    "operator-state directory confers no publication right'"}),
    S5Case("the_compare_and_swap_loses_to_a_foreign_push",
           "§22.3: the successor is an absorption, OVERTAKEN unless the foreign history contains C_n",
           ((False, "ABSORB", OVERTAKEN), (False, "ABSORB", PUBLISHED)),
           {"settled": lambda: (cas_loses(False), cas_loses(True))}),
    S5Case("the_compare_and_swap_succeeds_then_a_crash",
           "§22.3, §31.4: ledger-only replay gives PENDING before restart; after it, C_n gives a consistent successor, "
           "later foreign movement an absorption classified by reachability",
           ((PENDING, "RECORD", PUBLISHED), (PENDING, "ABSORB", PUBLISHED), (PENDING, "ABSORB", OVERTAKEN)),
           {"settled": lambda: (cas_then_crash(None), cas_then_crash("above"), cas_then_crash("force"))}),
    S5Case("a_successor_appended_but_not_admitted",
           "§22.3, §22.4: restart completes its anchoring; vanished and proved never admitted: read L again and append "
           "a new successor; otherwise it is a loss, never silently replaced",
           ("COMPLETE_ANCHORING", "READ_L_AND_APPEND", "LOSS"),
           {"settled": lambda: (commit_point(None), commit_point(True), commit_point(False))}),
    S5Case("a_successor_admitted_and_its_response_lost",
           "§22.3: submit by request identity returns the recorded decision; R78: a refusal NOT_SETTLED replayed "
           "stays refused and appends nothing, while its own entry observed F_k, so a fresh request is admitted",
           ("NOT_SETTLED", "NOT_SETTLED", 0, "ADMIT"),
           {"settled": response_lost, "own_entry": lambda: response_lost("own_entry")},
           {"own_entry": "§31.4: 'human decision admissible only after that observation'; R78"}),
    S5Case("two_hosts_racing_to_reconcile",
           "§22.3: the ledger compare-and-swap admits one; the loser re-derives from the winner's obs and has nothing "
           "to append", ("RECORD", False, "IDLE", PUBLISHED),
           {"settled": racing_hosts}),
    S5Case("publisher_paused_takeover_fences_human_keeps_publisher_resumes",
           "§22.3, §31.4: its compare-and-swap from B_n fails against F_k; the human's keep stands",
           ("FENCE", "ADMIT", False, False),
           {"settled": paused_publisher_keep,
            "absorb_instead_of_fence": lambda: paused_publisher_keep("absorb_instead_of_fence")},
           {"absorb_instead_of_fence": "§22.3: 'Every L = B_n that is not the publisher's first attempt is fenced'"}),
    S5Case("fence_publisher_paused",
           "§22.3: another incarnation fences again with a new fence commit; I9: a fence effect is pending until F_k "
           "is reached, so a plain absorption would let n's paused publisher apply B_n -> C_n; §31.4, 730490D N3: the "
           "second fence classifies the first OVERTAKEN while the ref shows B_n and the decision stays NOT_SETTLED; "
           "both paused compare-and-swaps then fail, no late publication",
           ("FENCE", True, True, "NOT_SETTLED", False, False, False),
           {"settled": fence_publisher_paused,
            "admission_effects_only": lambda: fence_publisher_paused("admission_effects_only"),
            "non_pending": lambda: fence_publisher_paused("non_pending")},
           {"admission_effects_only": "I9: §22.3's 'Fence publisher paused: another incarnation fences again'",
            "non_pending": "730490D N3, §22.3: 'only an observation away from B_n proves that no outstanding effect "
                           "from B_n can still apply'"}),
    S5Case("a_foreign_return_to_the_base_after_a_fence",
           "§22.3's ABA residual, §31.4, 730490D N2 (fence form): the stale publisher's compare-and-swap succeeds, "
           "detected as LATE_PUBLICATION with its CRITICAL attention, never prevented, also after a kept fence; the "
           "fence attention is gone (I10: one event, one decision)",
           ((True, True, [("late", "READY")], "OBLIGATION_NOT_DERIVED"),
            (True, True, [("late", "READY")], "OBLIGATION_NOT_DERIVED")),
           {"settled": lambda: (foreign_return_after_fence(False), foreign_return_after_fence(True))}),
    S5Case("one_event_one_decision",
           "I10 (design check N12): once late(n), the late attention is the event's one decision and the fence "
           "attention is not derived", [("late", "READY")],
           {"settled": lambda: _late_unanswered("settled"), "both": lambda: _late_unanswered("both")},
           {"both": "I10: 'The fence attention is no longer derived once late(n) holds, so the event is not decided "
                    "twice'"}),
    # group 4 consequences -----------------------------------------------------------------------------------------
    S5Case("a_kept_fence_regates_the_d1_d2_subject",
           "61cd09b N6/N2, §22.3: the earlier revision in a new run identified by the fencing absorption, owing a new "
           "revising review, acceptance and gate even if the fence is kept",
           ("r1", "k", frozenset({"REVIEW(s, r1)", "ACCEPT", "GATE"})),
           {"settled": regating, "bytes_reuse": lambda: regating("bytes_reuse")},
           {"bytes_reuse": "§22.3; S5 §10 revert_starts_a_new_run; 61cd09b N2"}),
    S5Case("reapplication_is_a_new_enactment",
           "362af9f N6, SD-26, §22.3, R12: the old enactment's second integration is OBLIGATION_REENACTED; the "
           "re-application is a new task and enactment that may integrate",
           ("OBLIGATION_REENACTED", True, "INTEGRATES"),
           {"settled": reapplication, "revalidate_old": lambda: reapplication("revalidate_old")},
           {"revalidate_old": "SD-26 ('one enactment, one integration'), resolving 362af9f N1"}),
]


def _late_unanswered(reading: str):
    w, n = admitted(reading)
    w.step("P#1", pause=True)
    w.step("Q#1"), w.step("Q#1"), w.step("Q#1")
    w.foreign("B")
    w.resume("P#1")
    w.step("Q#2")
    return w.attentions(n)
