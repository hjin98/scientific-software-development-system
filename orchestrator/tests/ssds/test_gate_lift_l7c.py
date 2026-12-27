"""Gate-lift plan §4.9, L7c: the publisher's procedure in Admission (R93, R95's order, R100, R101, R102, R106, R116's
Admission half; catalogue §22.1-§22.4; the integration design I9 and I10).

Every scenario runs the real ``Admission`` and a real ``Publisher`` on a scratch ledger and a scratch product
repository below TMPDIR, with a fake clock. Integrations stay ``gated`` (L7e), so each publication effect is a
hand-appended admission or fence (``ssds.ledger.append.append_entry``), as L6's tests do; Admission's own entries are
records-only requests, its fencing absorptions and its absorptions. No real ledger, SSDS home or governed product
repository is touched (F1, R109). Expected values come from the texts each test cites, never from the code under test.
"""

from __future__ import annotations

import errno
import subprocess
import unittest
from unittest import mock

from ssds.admission.engine import Admission, AdmissionHalted, pending_effect
from ssds.admission.genesis import admit_genesis, host_key, prepare_genesis
from ssds.admission.publish import Publisher
from ssds.admission.request import PublicationWaiting, request_id, request_message
from ssds.content import ancestry as graph_of
from ssds.derivation import Undecidable, consequences, derive, fence_spec
from ssds.derivation.icommit import fence_message
from ssds.derivation.publication import OVERTAKEN, PENDING, PUBLISHED, Publication
from ssds.ledger.append import append_entry, import_commits, write_checkpoint
from ssds.ledger.qualification import FileWitness
from ssds.ledger.read import ledger_ref, read_chain, with_id
from ssds.ledger.schema import entry_violations

from ._fixtures import commit, entry, git, init_repo, record, sshsig, unmoved_integration
from .test_admission_genesis import GenesisFixture
from .test_admission_requests import RequestFixture, finding

REF = "refs/heads/integration"
WAIT = 30.0  # the fixture policy's [publication] takeover_wait_seconds (SD-169, R103), read through derivation
OTHER = "f" * 32  # another Admission incarnation (§22.3: "a different process or host is never the publisher")


class Scripted(Publisher):
    """The real publisher, with hooks a test uses to act between its calls: a callable run before the ``i``-th read
    of the live ref (``on_read``), and one run once after the next compare-and-swap (``after_swap``)."""

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.reads = 0
        self.on_read: dict[int, object] = {}
        self.after_swap = None
        self.swaps: list[tuple[int, str, str, bool]] = []

    def read_ref(self) -> str:
        self.reads += 1
        hook = self.on_read.pop(self.reads, None)
        if hook is not None:
            hook()
        return super().read_ref()

    def compare_and_swap(self, position: int, old: str, new: str) -> bool:
        moved = super().compare_and_swap(position, old, new)
        self.swaps.append((position, old, new, moved))
        hook, self.after_swap = self.after_swap, None
        if hook is not None:
            hook()
        return moved


class Publishing(RequestFixture):
    """``RequestFixture``'s ledger (``guide`` ``NATIVE``, an issue key registered) whose genesis policy sets
    ``[publication] takeover_wait_seconds = 30``, a scratch integration ref at the baseline, and a fake clock."""

    def setUp(self) -> None:
        GenesisFixture.setUp(self)
        (self.product / ".ssds" / "policy.toml").write_text(
            f"schema = 1\n\n[publication]\ntakeover_wait_seconds = {WAIT}\n")
        self.baseline = commit(self.product, "baseline with a publication table")
        native = {"guide": {"mode": "NATIVE", "ruleset": "ssds-rules/1"}, "*": {"mode": "UNGOVERNED"}}
        with mock.patch("ssds.admission.genesis.SHADOW_MODES", ("LEGACY", "UNGOVERNED", "NATIVE")):
            prepared = prepare_genesis(self.spec(modes=native), self.home, self.trees)
            admit_genesis(self.home, "demo", sshsig(self.private, prepared.message))
        self.admission = Admission(self.home, "demo", self.trees)
        self.issuer = self.register_issue_key()
        self.governed = init_repo(self.root / "governed")
        git(self.product, "update-ref", REF, self.baseline)
        self.ledger = self.home.ledger_repository("demo")
        self.ancestry = graph_of(self.ledger)  # the ledger repository's graph, as the composition root sets it (F119)
        self.now = 0.0
        self.notes = 0

    # -- the scratch product repository ------------------------------------------------------------------------------

    def child(self, parent: str, text: str, path: str = "guide.md") -> str:
        """A commit on ``parent`` changing ``path`` (a foreign push, or ``C_n``)."""

        git(self.product, "checkout", "--quiet", "--detach", parent)
        (self.product / path).write_text(text)
        return commit(self.product, f"change {path}")

    def same_tree(self, of: str, parent: str, message: str) -> str:
        """A commit with ``tree(of)`` and parent ``parent``: an equivalent publication when ``of`` is ``C_n`` and
        ``parent`` is ``B_n`` (§22.1: "descends from B_n and has C_n's tree")."""

        return git(self.product, "commit-tree", f"{of}^{{tree}}", "-p", parent, "-m", message)

    def ref(self) -> str:
        return git(self.product, "rev-parse", REF)

    def set_ref(self, commit_id: str) -> None:
        git(self.product, "update-ref", REF, commit_id)

    # -- the ledger -----------------------------------------------------------------------------------------------

    def append(self, body: dict, referenced=(), incarnation: str = OTHER, held: bool = True) -> int:
        """A hand-appended entry, as L6e's real-Admission scenario appends one, signed by this ledger's host key and,
        when ``held``, checkpointed at the ``LOCAL_TRUST`` witness (§22.4); otherwise left provisional."""

        head = self.entries()[-1]
        body = {**body, "position": head.position + 1, "prev": head.digest, "incarnation_id": incarnation}
        self.assertEqual(entry_violations(body), [], "a hand-appended entry the ledger verifies")
        import_commits(self.ledger, self.product, list(referenced))
        appended = append_entry(self.ledger, body, host_key(self.home, "demo"), head.commit,
                                referenced=list(referenced))
        if held:
            write_checkpoint(FileWitness(self.home.witness_root), appended.checkpoint)
        return appended.position

    def effect(self, incarnation: str = OTHER, request: str | None = None, held: bool = True) -> tuple[int, str, str]:
        """A hand-appended accepted admission ``n`` with an effect ``B_n -> C_n`` (§22.2; I9: "an admission with
        C_n != B_n"), ``obs = B_n`` (§22.1), an unmoved integration's entry (I8; L7d: one naming no transformation is
        corrupt). Returns ``(n, B_n, C_n)``."""

        base = self.expected()
        candidate = self.child(base, f"# Guide\n\nchanged at {len(self.entries())}\n")
        # an unmoved integration of X = (B_n, C_n), submitted in the same entry, naming integrates = id(X) (I8; L7d)
        admission, records = unmoved_integration(base, candidate, f"t-effect-{len(self.entries())}", request)
        n = self.append(entry("demo", 0, None, host_key(self.home, "demo"), kind="ADMISSION", admission=admission,
                              obs=base, records=records), [candidate], incarnation, held)
        return n, base, candidate

    def fence(self, n: int, base: str, incarnation: str = OTHER) -> tuple[int, str]:
        """A hand-appended fencing absorption ``k`` of ``n`` by another incarnation that never compare-and-swaps (a
        paused fence publisher), with ``F_k`` as §22.3 specifies it, materialized in the scratch repository."""

        k = len(self.entries())
        spec = fence_spec("demo", n, k, base, self.trees)
        written = Publisher(self.product, REF, governed_product=self.governed).materialize(spec, "fence/" + spec.commit)
        self.append(entry("demo", 0, None, host_key(self.home, "demo"), kind="ABSORPTION", obs=base,
                          absorption={"fence": {"base": base, "fence_commit": written}}), [written], incarnation)
        return k, written

    def expected(self) -> str:
        return Admission.expected_head(self.entries(), self.trees, self.ancestry)

    def bodies(self) -> list[dict]:
        return [e.entry for e in self.entries()]

    def state(self):
        return derive(read_chain(self.ledger, "demo"), self.trees, ancestry=self.ancestry).s

    def classes(self) -> dict[int, str]:
        s = self.state()
        return Publication(s.h).classes

    def publisher(self) -> Scripted:
        return Scripted(self.product, REF, governed_product=self.governed, clock=lambda: self.now)

    def composed(self, publisher: Publisher | None = None, **kwargs) -> Admission:
        """An explicit scratch composition (R109): this ledger, its graph, and a publisher over the scratch
        repository."""

        return Admission(self.home, "demo", self.trees, ancestry=self.ancestry,
                         publisher=publisher if publisher is not None else self.publisher(), **kwargs)

    def human_request(self, base_commit: str | None = None, base_position: int | None = None) -> dict:
        """A human's signed records-only request carrying one report, bound to the head (or ``base_position``)."""

        self.notes += 1
        entries = self.entries()
        position = len(entries) - 1 if base_position is None else base_position
        base = base_commit or Admission.expected_head(entries[: position + 1], self.trees, self.ancestry)
        rec = with_id({**finding(note=f"l7c {self.notes}"), "actor": self.human()})
        req = self.request([rec], base_position=position, base_commit=base)
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        return req

    # -- assertions -----------------------------------------------------------------------------------------------

    def assert_no_plain_absorption_of(self, base: str) -> None:
        """R101 (check D4): "A plain absorption of B_n itself is never appended while n's effect is pending"."""

        for body in self.bodies():
            if body["entry_kind"] == "ABSORPTION" and body["obs"] == base:
                self.assertIsNotNone(body["absorption"]["fence"], "an absorption of B_n is a fence")

    def assert_fence(self, position: int, n: int, base: str) -> str:
        """I10: obs_k = B_n, fence section {base: B_n, fence_commit: F_k}; §22.3's F_k; L6's attribution to n."""

        body = self.bodies()[position]
        self.assertEqual((body["entry_kind"], body["obs"]), ("ABSORPTION", base))
        fence = body["absorption"]["fence"]
        self.assertEqual(fence["base"], base)
        self.assertEqual(fence["fence_commit"], fence_spec("demo", n, position, base, self.trees).commit,
                         "F_k = fence_spec(ledger_id, n, k, B_n) (R95)")
        self.assertEqual(git(self.product, "cat-file", "commit", fence["fence_commit"]).split("\n\n", 1)[1] + "\n",
                         fence_message("demo", n, position), "ssds fence <ledger_id> #<n> by #<k> (§22.3)")
        self.assertEqual(self.state().fenced_by(position), n, "a fence of a fence's base still fences n (L6's R77)")
        tip = git(self.ledger, "rev-parse", ledger_ref("demo"))
        git(self.ledger, "merge-base", "--is-ancestor", fence["fence_commit"], tip)  # retained (R95)
        return fence["fence_commit"]


# -- §22.3's four branches ---------------------------------------------------------------------------------------


class Branches(Publishing):
    def test_the_publisher_compare_and_swaps_in_its_first_attempt(self) -> None:
        """§22.3: "L = B_n and this incarnation is n's publisher and has not attempted n -> compare-and-swap B_n ->
        C_n; mark attempted; read L again"; R101: "This incarnation is n's publisher" reads entry n's
        ``incarnation_id``; then "L = C_n ... -> append the next entry with obs = L"."""

        pub = self.publisher()
        a = self.composed(pub)
        n, base, cand = self.effect(incarnation=a.incarnation_id)
        decision = a.admit(self.human_request())
        self.assertEqual(self.ref(), cand, "C_n landed")
        self.assertEqual(pub.swaps, [(n, base, cand, True)])
        self.assertIn(n, pub.attempted)
        self.assertEqual((decision.decision, decision.position), ("ACCEPT", n + 1))
        body = self.bodies()[n + 1]
        self.assertEqual((body["entry_kind"], body["obs"], body["admission"]["base_commit"]), ("ADMISSION", cand, cand))
        self.assertEqual(self.classes()[n], PUBLISHED)

    def test_another_incarnation_fences_once_the_wait_has_run(self) -> None:
        """§22.3: "L = B_n otherwise -> after the takeover wait, append a fencing absorption of B_n with effect B_n ->
        F_k; once admitted, its publisher performs it; read L again"."""

        pub = self.publisher()
        a = self.composed(pub)
        n, base, _ = self.effect()
        with self.assertRaises(PublicationWaiting):
            a.admit(self.human_request())
        self.now = WAIT
        reads = pub.reads
        swapped_after = []
        pub.after_swap = lambda: swapped_after.append(pub.reads - reads)
        decision = a.admit(self.human_request())
        fence = self.assert_fence(n + 1, n, base)
        self.assertEqual(self.ref(), fence, "k's own publisher compare-and-swapped B_n -> F_k")
        self.assertEqual(swapped_after, [2], "immediately after k is admitted, before any further read of L (R101): "
                                             "the reconcile's read and R93's second read only")
        self.assertEqual(pub.swaps, [(n + 1, base, fence, True)], "never B_n -> C_n: not n's publisher")
        self.assertEqual(decision.position, n + 2)
        self.assertEqual(self.bodies()[n + 2]["obs"], fence, "the next entry observes F_k")
        classes = self.classes()  # a records-only admission is classified too, harmlessly (R104)
        self.assertEqual((classes[n], classes[n + 1]), (OVERTAKEN, PUBLISHED))

    def test_C_n_or_an_equivalent_publication_is_the_next_entrys_obs(self) -> None:
        """§22.3: "L = C_n, or an equivalent publication equal to L -> append the next entry with obs = L"; §22.2: "E
        becomes obs (same tree)"; §22.1: an equivalent publication "descends from B_n and has C_n's tree"."""

        for equivalent in (False, True):
            with self.subTest(equivalent=equivalent):
                if equivalent:
                    self.tearDown_and_setUp()
                pub = self.publisher()
                a = self.composed(pub)
                n, base, cand = self.effect()
                landed = self.same_tree(cand, base, "published elsewhere") if equivalent else cand
                self.set_ref(landed)  # another actor published it
                a.admit(self.human_request())
                body = self.bodies()[n + 1]
                self.assertEqual((body["entry_kind"], body["obs"], body["admission"]["base_commit"],
                                  body["admission"]["admitted_commit"]), ("ADMISSION", landed, landed, landed),
                                 "no absorption: the entry observes L, and B = obs (§22.1)")
                self.assertEqual(pub.swaps, [])
                self.assertEqual(self.classes()[n], PUBLISHED)
                self.assertEqual(self.expected(), landed)
                tip = git(self.ledger, "rev-parse", ledger_ref("demo"))
                git(self.ledger, "merge-base", "--is-ancestor", landed, tip)  # retained (R95)

    def tearDown_and_setUp(self) -> None:
        self.doCleanups()
        self.setUp()

    def test_a_fence_effect_has_no_equivalent_publication(self) -> None:
        """I9 (probe p4): "a fence effect has no equivalent publication"; R101: "(not for a fence effect)". A commit
        with tree(B_n) = tree(F_k) on B_n, other than F_k, is "anything else": absorbed, and k reads OVERTAKEN."""

        pub = self.publisher()
        a = self.composed(pub)
        n, base, _ = self.effect()
        k, fence = self.fence(n, base)
        lookalike = self.same_tree(base, base, "the fence's tree, not the fence")
        self.set_ref(lookalike)
        a.admit(self.human_request())
        body = self.bodies()[k + 1]
        self.assertEqual((body["entry_kind"], body["obs"], body["absorption"]), ("ABSORPTION", lookalike,
                                                                                 {"fence": None}))
        self.assertEqual(self.bodies()[k + 2]["obs"], lookalike)
        self.assertEqual(self.classes()[k], OVERTAKEN)
        self.assertNotEqual(lookalike, fence)

    def test_anything_else_is_absorbed(self) -> None:
        """§22.3: "anything else -> append an absorption of L: PUBLISHED if C_n or an equivalent publication is
        reachable from L, else OVERTAKEN"; R101: the procedure's absorption of a foreign L."""

        pub = self.publisher()
        a = self.composed(pub)
        n, base, cand = self.effect()
        foreign = self.child(base, "# Guide\n\nsomeone else\n")
        self.set_ref(foreign)
        a.admit(self.human_request())
        absorbed = self.bodies()[n + 1]
        self.assertEqual((absorbed["entry_kind"], absorbed["obs"], absorbed["absorption"]),
                         ("ABSORPTION", foreign, {"fence": None}))
        self.assertEqual(self.bodies()[n + 2]["obs"], foreign)
        self.assertEqual(self.classes()[n], OVERTAKEN)
        self.assertEqual(pub.swaps, [])
        self.assert_no_plain_absorption_of(base)


# -- the first attempt only, and the takeover wait --------------------------------------------------------------------


class FirstAttemptOnly(Publishing):
    def test_a_second_L_equal_to_B_n_is_fenced(self) -> None:
        """§22.3's ABA policy: "Every L = B_n that is not the publisher's first attempt is fenced"; the publisher
        performs B_n -> C_n "at most once, tracked in its own memory". A foreign reset to B_n right after the
        publisher's swap: the publisher's next read of L = B_n is fenced after the wait, never swapped again."""

        pub = self.publisher()
        a = self.composed(pub)
        n, base, cand = self.effect(incarnation=a.incarnation_id)
        pub.after_swap = lambda: self.set_ref(base)  # a foreign writer returns the ref to exactly B_n
        with self.assertRaises(PublicationWaiting):
            a.admit(self.human_request())
        self.assertEqual(pub.swaps, [(n, base, cand, True)])
        self.assertEqual(len(self.entries()), n + 1, "nothing appended while the wait runs (R102)")
        self.now = WAIT
        a.admit(self.human_request())
        fence = self.assert_fence(n + 1, n, base)
        self.assertEqual(pub.swaps, [(n, base, cand, True), (n + 1, base, fence, True)], "n swapped once only")
        self.assertEqual(self.ref(), fence)
        self.assert_no_plain_absorption_of(base)


class Takeover(Publishing):
    def test_one_incarnation_reaches_the_deadline_once_over_a_sequence_of_calls(self) -> None:
        """R102: "The wait runs from this incarnation's first observation of the condition ... It is not restarted
        by later calls"; "While the wait runs, Admission appends nothing and returns PublicationWaiting ... It spends
        no _CAS_ATTEMPTS. Its caller keeps the request and retries it"; the wait is the policy's
        ``takeover_wait_seconds`` (R103), read through derivation."""

        self.assertEqual(self.state().policy.takeover_wait_seconds, WAIT)
        pub = self.publisher()
        a = self.composed(pub)
        n, base, _ = self.effect()
        request = self.human_request()
        for now in (0.0, 1.0, 10.0, 20.0, 29.0, 29.9):  # more calls than _CAS_ATTEMPTS: none is spent
            self.now = now
            with self.subTest(now=now), self.assertRaises(PublicationWaiting):
                a.admit(request)
            self.assertNotIsInstance(PublicationWaiting("x"), AdmissionHalted)
        self.assertEqual(len(self.entries()), n + 1, "nothing appended before the deadline")
        self.assertEqual(pub.first_seen, {n: 0.0}, "the first observation's instant, held per effect")
        self.now = 30.0
        decision = a.admit(request)
        self.assert_fence(n + 1, n, base)
        self.assertEqual(decision.position, n + 2)
        self.now = 1000.0
        a.admit(self.human_request())  # n is reconciled: no further wait, and no second fence
        self.assertEqual([b["entry_kind"] for b in self.bodies()[n + 1:]], ["ABSORPTION", "ADMISSION", "ADMISSION"])

    def test_the_queue_keeps_a_waiting_request(self) -> None:
        """R102: "Its caller keeps the request and retries it; it is never a recorded decision"."""

        a = self.composed()
        self.effect()
        request = self.human_request()
        a.submit(request)
        with self.assertRaises(PublicationWaiting):
            a.process()
        self.assertEqual(a.queue, [request])
        self.assertIsNone(Admission.recorded(self.entries(), request_id(request)))
        self.now = WAIT
        (decision,) = a.process()
        self.assertEqual((decision.decision, a.queue), ("ACCEPT", []))

    def test_obs_is_not_the_callers_when_a_publisher_is_composed(self) -> None:
        """R93: "With a publisher composed, admit(request) reads L itself"."""

        with self.assertRaises(ValueError):
            self.composed().admit(self.human_request(), self.baseline)


class FencePublisherPaused(Publishing):
    def test_another_incarnation_fences_again_with_a_new_fence_commit(self) -> None:
        """§22.3's failure point "Fence publisher paused: another incarnation fences again with a new fence
        commit"; I9: "the next incarnation that finds L = B_n is not k's publisher, so it fences again after the
        takeover wait with a new fence commit F_{k'}"; R104: pub(k) = PUBLISHED iff some later obs equals or reaches
        F_k."""

        pub = self.publisher()
        a = self.composed(pub)
        n, base, _ = self.effect()
        k, first = self.fence(n, base)  # k's publisher paused: the ref stays at B_n
        self.assertEqual(self.ref(), base)
        with self.assertRaises(PublicationWaiting):
            a.admit(self.human_request())  # the wait is per effect: k's own instant
        self.now = WAIT
        a.admit(self.human_request())
        second = self.assert_fence(k + 1, n, base)
        self.assertNotEqual(second, first, "distinct fences have distinct identities (§22.3)")
        self.assertEqual(self.ref(), second)
        classes = self.classes()
        self.assertEqual((classes[n], classes[k], classes[k + 1]), (OVERTAKEN, OVERTAKEN, PUBLISHED))


class PausedPublisher(Publishing):
    def test_a_paused_publishers_compare_and_swap_fails_against_the_fence(self) -> None:
        """§22.3's failure point "Publisher paused, takeover fences, human decides, publisher resumes: its
        compare-and-swap from B_n fails against F_k"; "Exactly one compare-and-swap from B_n can succeed"."""

        paused = self.publisher()
        p = self.composed(paused)
        n, base, cand = self.effect(incarnation=p.incarnation_id)  # p appended n, then paused before its swap
        a = self.composed()
        with self.assertRaises(PublicationWaiting):
            a.admit(self.human_request())
        self.now = WAIT
        a.admit(self.human_request())
        fence = self.assert_fence(n + 1, n, base)
        self.assertFalse(paused.compare_and_swap(n, base, cand), "B_n -> C_n fails against F_k")
        self.assertEqual(self.ref(), fence)
        before = len(self.entries())
        p.admit(self.human_request())  # resumed: n is no longer the latest pending effect, so p never swaps it
        self.assertEqual([s[3] for s in paused.swaps], [False])
        self.assertEqual(self.ref(), fence)
        self.assertEqual(self.bodies()[before]["obs"], fence)


class LedgerRace(Publishing):
    def test_a_lost_ledger_compare_and_swap_recomputes_the_fence_commit(self) -> None:
        """R95: F_k's "message names #k, so it is recomputed if the ledger's compare-and-swap loses (AppendRefused:
        k changes)"; §22.3's failure point "Two hosts racing to reconcile: the ledger compare-and-swap admits one;
        the loser re-derives from the winner's obs". The racing incarnation's fence at k wins; this incarnation
        then waits on that fence's effect and fences at k + 1 with F_{k+1}."""

        pub = self.publisher()
        a = self.composed(pub)
        n, base, _ = self.effect()
        with self.assertRaises(PublicationWaiting):
            a.admit(self.human_request())
        self.now = WAIT
        k = n + 1
        written = []
        # the second read of this attempt is R93's, just before the fence's ledger compare-and-swap: the racer wins
        pub.on_read[pub.reads + 2] = lambda: written.append(self.fence(n, base, incarnation="e" * 32))
        with self.assertRaises(PublicationWaiting):
            a.admit(self.human_request())  # lost the append, then found the racer's fence pending at B_n
        (racer,) = written
        self.assertEqual(racer, (k, fence_spec("demo", n, k, base, self.trees).commit),
                         "racing incarnations write the same F_k (R95)")
        self.assertIn("refs/ssds/fence/" + racer[1], git(self.product, "for-each-ref", "--format=%(refname)"))
        self.assertEqual(len(self.entries()), k + 1, "the loser appended nothing")
        self.now = 2 * WAIT
        a.admit(self.human_request())
        recomputed = self.assert_fence(k + 1, n, base)
        self.assertNotEqual(recomputed, racer[1])
        self.assertEqual(self.ref(), recomputed)


# -- R93's two reads and the restart paths ----------------------------------------------------------------------------


class SecondRead(Publishing):
    def test_a_foreign_reset_to_B_n_between_the_reads_is_fenced(self) -> None:
        """R93: "If L moved, it appends nothing and returns to the start of the attempt, where the procedure decides
        between an absorption and a fence. A moved L never leads straight to a plain absorption: a return to exactly
        B_n while n's effect is pending is fenced (§22.3's ABA rule), never absorbed". Two moments: before the
        procedure's absorption of a foreign L, and before the request's own entry."""

        for moment in ("absorption", "request"):
            with self.subTest(moment=moment):
                if moment == "request":
                    self.doCleanups()
                    self.setUp()
                pub = self.publisher()
                a = self.composed(pub)
                n, base, cand = self.effect()
                self.set_ref(self.child(base, "# Guide\n\nforeign\n") if moment == "absorption" else cand)
                pub.on_read[pub.reads + 2] = lambda: self.set_ref(base)
                with self.assertRaises(PublicationWaiting):
                    a.admit(self.human_request())
                self.assertEqual(len(self.entries()), n + 1, "nothing appended on the moved read")
                self.now = WAIT
                a.admit(self.human_request())
                self.assert_fence(n + 1, n, base)
                self.assert_no_plain_absorption_of(base)


    def test_a_late_swap_before_the_fences_append_is_observed_not_fenced(self) -> None:
        """R93: Admission reads L "again immediately before the ledger's compare-and-swap. If L moved, it appends
        nothing and returns to the start of the attempt"; §22.3: "if C_n lands first, the next entry observes it".
        n's publisher swaps B_n -> C_n after the fence was decided and before it is appended."""

        pub = self.publisher()
        a = self.composed(pub)
        n, base, cand = self.effect()
        with self.assertRaises(PublicationWaiting):
            a.admit(self.human_request())
        self.now = WAIT
        pub.on_read[pub.reads + 2] = lambda: self.set_ref(cand)
        a.admit(self.human_request())
        self.assertEqual([b["entry_kind"] for b in self.bodies()[n + 1:]], ["ADMISSION"], "no fence appended")
        self.assertEqual(self.bodies()[n + 1]["obs"], cand)
        self.assertEqual(self.classes()[n], PUBLISHED)


class Restart(Publishing):
    def test_a_completed_provisional_entry_proceeds_to_publication(self) -> None:
        """§22.4: "a provisional entry carries it -> complete checkpoint distribution"; R101: the procedure runs "at
        the start of every _admit_once reconcile, including after ... a completed provisional entry". Under the same
        incarnation it is published; a restarted process is a new incarnation, which fences after the wait (§22.3:
        "Crash before the compare-and-swap: the publisher is gone; a takeover fences")."""

        for same in (True, False):
            with self.subTest(same=same):
                if not same:
                    self.doCleanups()
                    self.setUp()
                pub = self.publisher()
                a = self.composed(pub)
                n, base, cand = self.effect(incarnation=a.incarnation_id if same else OTHER, held=False)
                self.assertEqual(a.qualification(a.chain()).provisional, n)
                if same:
                    a.admit(self.human_request(base_position=n - 1, base_commit=base))
                    self.assertEqual(pub.swaps, [(n, base, cand, True)])
                    self.assertEqual(self.bodies()[n + 1]["obs"], cand)
                    continue
                with self.assertRaises(PublicationWaiting):
                    a.admit(self.human_request(base_position=n - 1, base_commit=base))
                self.assertIsNone(a.qualification(a.chain()).provisional, "its distribution completed")
                self.now = WAIT
                a.admit(self.human_request(base_position=n - 1, base_commit=base))
                self.assert_fence(n + 1, n, base)

    def test_a_retried_recorded_request_proceeds_to_publication(self) -> None:
        """§22.4: "an admitted entry carries it -> proceed to publication"; §22.3's failure point "Successor
        admitted, response lost: submit by request identity returns the recorded decision"; R101."""

        pub = self.publisher()
        a = self.composed(pub)
        request = self.human_request()
        n, base, cand = self.effect(incarnation=a.incarnation_id, request=request_id(request))
        decision = a.admit(request)
        self.assertEqual((decision.decision, decision.position, decision.appended), ("ACCEPT", n, False))
        self.assertEqual(pub.swaps, [(n, base, cand, True)])
        self.assertEqual(self.ref(), cand)
        self.assertEqual(len(self.entries()), n + 1, "the request's own entry is not appended again")
        again = a.admit(request)
        self.assertEqual((again.position, again.appended, len(pub.swaps)), (n, False, 1))


class NullObsRecovery(Publishing):
    def test_a_pending_effect_under_a_recovery_entry_is_still_fenced(self) -> None:
        """R101: "Only null-obs recovery entries can follow it without reconciling it (§22.1), so it need not be the
        head entry ... §22.3's fencing rule is keyed on L = B_n with pub(n) = PENDING, not on n being the head";
        §22.1: a recovery entry "carries obs = null". A real ``WITNESS_SET_REDESIGNATION`` (Phase F 7e) follows n."""

        from .test_phase_f_step7e import redesignation, team_new

        new = {f"n{i}": self.root / f"new-n{i}" for i in range(3)}
        for folder in new.values():
            (folder / "demo").mkdir(parents=True)
        n, base, _ = self.effect()
        lifecycle = Admission(self.home, "demo", self.trees, ancestry=self.ancestry, fixture_witnesses=new)
        fields, refs = lifecycle.prepare_redesignation(team_new(new))
        rec = redesignation(self.human(), fields, refs)
        r = lifecycle.admit_lifecycle(rec, sshsig(self.private, lifecycle.lifecycle_message(rec)), None)
        self.assertEqual((r, self.bodies()[r]["obs"]), (n + 1, None))
        self.assertEqual(pending_effect(self.state().h).position, n)
        self.assertEqual(self.classes()[n], PENDING)
        with self.assertRaises(AdmissionHalted):  # no publisher: B_n is never absorbed plainly
            Admission(self.home, "demo", self.trees, ancestry=self.ancestry, product=self.product,
                      fixture_witnesses=new).admit(self.human_request(), base)
        a = self.composed(fixture_witnesses=new)
        with self.assertRaises(PublicationWaiting):
            a.admit(self.human_request())
        self.now = WAIT
        a.admit(self.human_request())
        self.assert_fence(r + 1, n, base)
        self.assert_no_plain_absorption_of(base)


# -- F39's halt replaced; D4 ------------------------------------------------------------------------------------------


class NoPlainAbsorptionOfTheBase(Publishing):
    def test_f39s_halt_is_gone_and_B_n_is_never_absorbed_plainly(self) -> None:
        """R101: "What it replaces: F39's halt in absorb. The safety condition is no unmediated absorption. Every
        absorption while an effect is pending comes from the procedure: either its fencing absorption, or its
        absorption of a foreign L that is neither B_n, C_n nor an equivalent publication. A plain absorption of B_n
        itself is never appended while n's effect is pending (check D4)"."""

        n, base, cand = self.effect()
        plain = Admission(self.home, "demo", self.trees, ancestry=self.ancestry, product=self.product)
        before = len(self.entries())
        with self.assertRaises(AdmissionHalted):
            plain.absorb(self.entries(), base)
        with self.assertRaises(AdmissionHalted):
            plain.admit(self.human_request(), base)
        self.assertEqual(len(self.entries()), before)
        foreign = self.child(base, "# Guide\n\nforeign\n")
        plain.absorb(self.entries(), foreign)  # F39 halted here: the procedure's fourth branch now
        self.assertEqual((self.bodies()[n + 1]["obs"], self.bodies()[n + 1]["absorption"]), (foreign, {"fence": None}))
        self.assertEqual(self.classes()[n], OVERTAKEN)
        self.assert_no_plain_absorption_of(base)


class GitFailures(Publishing):
    def test_a_publication_failure_halts_and_is_never_an_attempt(self) -> None:
        """R101 (check N4): "An error writing or reading the ref ... halts Admission (AdmissionHalted; §22.4: appends
        stop, fail closed). It never counts as an attempt, so it never leads to a fence"."""

        from pathlib import Path

        pub = self.publisher()
        a = self.composed(pub)
        n, base, cand = self.effect(incarnation=a.incarnation_id)
        lock = Path(git(self.product, "rev-parse", "--path-format=absolute", "--git-path", REF + ".lock"))
        lock.write_text("")
        try:
            for _ in range(2):
                with self.assertRaises(AdmissionHalted):
                    a.admit(self.human_request())
        finally:
            lock.unlink()
        self.assertNotIn(n, pub.attempted)
        self.assertEqual(len(self.entries()), n + 1)
        a.admit(self.human_request())  # a first attempt still: B_n -> C_n, never a fence
        self.assertEqual(self.ref(), cand)
        self.assertEqual(self.bodies()[n + 1]["obs"], cand)
        missing = self.composed(Scripted(self.product, "refs/heads/missing", governed_product=self.governed))
        with self.assertRaises(AdmissionHalted):
            missing.admit(self.human_request())


# -- R100's four strict sites and R95's order -------------------------------------------------------------------------


class StrictSites(Publishing):
    """R100: "Its readers, replacing four strict comparisons: step 9's acceptance; REF_BASE ...; admit_lifecycle's
    observed-head check; authorized's trial entries", each through ``publication.accepts``; without a publisher
    (``obs`` the caller's), on the ledger repository's graph."""

    def setUp(self) -> None:
        super().setUp()
        self.n, self.base, self.cand = self.effect()
        self.equivalent = self.same_tree(self.cand, self.base, "an equivalent publication")
        self.other = self.child(self.base, "# Guide\n\nnot equivalent\n")
        self.plain = Admission(self.home, "demo", self.trees, ancestry=self.ancestry, product=self.product)

    def test_step_nine_accepts_an_equivalent_obs_and_absorbs_another(self) -> None:
        """§22.2's second row: "C_n, or an equivalent publication equal to obs: any entry, including the next
        admission; E becomes obs (same tree)"; its third: "anything else: only an absorption of obs"."""

        trials = []
        real = Admission.trial

        def spy(admission, chain, body, *args, **kwargs):
            trials.append(body)
            return real(admission, chain, body, *args, **kwargs)

        with mock.patch.object(Admission, "trial", spy):
            decision = self.plain.admit(self.human_request(), self.equivalent)
        self.assertEqual((decision.decision, decision.position), ("ACCEPT", self.n + 1))
        body = self.bodies()[self.n + 1]
        self.assertEqual((body["entry_kind"], body["obs"], body["admission"]["base_commit"]),
                         ("ADMISSION", self.equivalent, self.equivalent))
        self.assertTrue(trials)
        for trial_entry in trials:  # authorized's trial entries observe it too, so the trial is the entry
            self.assertEqual((trial_entry["obs"], trial_entry["admission"]["base_commit"]),
                             (self.equivalent, self.equivalent))
        self.plain.admit(self.human_request(), self.other)
        absorbed = self.bodies()[self.n + 2]
        self.assertEqual((absorbed["entry_kind"], absorbed["obs"]), ("ABSORPTION", self.other))

    def test_ref_base_accepts_an_equivalent_base_and_refuses_another(self) -> None:
        """R100: "REF_BASE, which compares base_commit with the head at the request's own base_position (so a stale
        base is already admissible, and only the equivalent publication is new)"."""

        accepted = self.plain.admit(self.human_request(self.equivalent, self.n), self.equivalent)
        self.assertNotIn("REF_BASE", accepted.reasons)
        self.assertEqual(accepted.decision, "ACCEPT")
        refused = self.plain.admit(self.human_request(self.other, self.n), self.other)
        self.assertEqual((refused.decision, refused.reasons), ("REJECT", ("REF_BASE",)))
        stale = self.plain.admit(self.human_request(self.cand, self.n), self.other)
        self.assertNotIn("REF_BASE", stale.reasons, "a stale base is admissible, as built")

    def test_an_undecidable_request_base_is_refused_not_raised(self) -> None:
        """R100 with §8.3 step 2: a request's ``base_commit`` is its own claim, not the ledger's observation. One the
        graph cannot place (an unknown commit) is unproven: ``REF_BASE``, never an ``Undecidable`` that would let an
        untrusted request make Admission raise (the author's review of L7c's build)."""

        unknown = "f" * 40
        decision = self.plain.admit(self.human_request(unknown, self.n), self.cand)
        self.assertEqual((decision.decision, decision.reasons), ("REJECT", ("REF_BASE",)))

    def test_admit_lifecycle_accepts_an_equivalent_obs_and_refuses_another(self) -> None:
        """R100: "admit_lifecycle's observed-head check"; a ``KEY_LIFECYCLE`` "carries the observed integration
        head" (§22.1)."""

        key = self.issuer_at("second").trust_root()
        rec = record("KEY_LIFECYCLE", target=None, actor=self.human(), fields={"action": "REGISTER", "key": key})
        signature = sshsig(self.private, self.plain.lifecycle_message(rec))
        with self.assertRaises(AdmissionHalted):
            self.plain.admit_lifecycle(rec, signature, self.other)
        position = self.plain.admit_lifecycle(rec, signature, self.equivalent)
        self.assertEqual((position, self.bodies()[position]["obs"]), (self.n + 1, self.equivalent))
        self.assertEqual(self.expected(), self.equivalent)
        tip = git(self.ledger, "rev-parse", ledger_ref("demo"))
        git(self.ledger, "merge-base", "--is-ancestor", self.equivalent, tip)  # retained (R95)

    def test_a_trial_entry_on_a_non_equivalent_head_is_refused(self) -> None:
        """R100: "authorized's trial entries" accept obs = E or an accepted equivalent publication only."""

        chain = self.plain.held_head()
        entries = chain.entries[: chain.readable_through + 1]
        req = self.human_request()
        with self.assertRaises(AdmissionHalted):
            self.plain.authorized(req, list(req["records"]), chain, entries, None, None, observed=self.other)


class Retention(Publishing):
    def test_an_accepted_equivalent_obs_is_imported_before_validation(self) -> None:
        """R95: "Every commit an entry names is imported into the ledger repository before validation and the
        trial ... That covers an accepted equivalent obs" (third same-family re-check N1: they "read the ledger
        repository's graph"); passed as ``referenced`` at append."""

        n, base, cand = self.effect()
        equivalent = self.same_tree(cand, base, "an equivalent publication")
        present = []
        real = Admission.validate

        def spy(admission, *args, **kwargs):
            present.append(git_has(self.ledger, equivalent))
            return real(admission, *args, **kwargs)

        self.assertFalse(git_has(self.ledger, equivalent))
        with mock.patch.object(Admission, "validate", spy):
            Admission(self.home, "demo", self.trees, ancestry=self.ancestry, product=self.product).admit(
                self.human_request(), equivalent)
        self.assertEqual(present, [True])
        tip = git(self.ledger, "rev-parse", ledger_ref("demo"))
        git(self.ledger, "merge-base", "--is-ancestor", equivalent, tip)

    def test_the_published_expected_head_takes_the_readers(self) -> None:
        """L7b's routed finding 4: ``admission.request.expected_head`` reads with the composition's readers, and
        without them an equivalence question raises (R100)."""

        from ssds.admission.request import expected_head

        n, base, cand = self.effect()
        equivalent = self.same_tree(cand, base, "an equivalent publication")
        Admission(self.home, "demo", self.trees, ancestry=self.ancestry, product=self.product).admit(
            self.human_request(), equivalent)
        entries = self.entries()
        self.assertEqual(expected_head(entries, self.trees, self.ancestry), equivalent)
        with self.assertRaises(Undecidable):
            expected_head(entries)


def git_has(repo, commit_id: str) -> bool:
    import subprocess

    return subprocess.run(["git", "-C", str(repo), "cat-file", "-e", commit_id + "^{commit}"],
                          capture_output=True).returncode == 0


# -- R116's Admission half --------------------------------------------------------------------------------------------


class Corrupt(Publishing):
    """R116: "Admission appends nothing while its derivation at the held head reports a corrupt position, on every
    append path: a request (_admit_once), absorb, the procedure's fencing and foreign-head absorptions (L7c), and
    admit_lifecycle. It raises AdmissionHalted before validation". The corrupt entry ``m`` is an accepted admission
    with an effect whose ``obs`` is definitely neither ``E`` nor an equivalent publication (R100's "no")."""

    def setUp(self) -> None:
        super().setUp()
        self.base = self.expected()
        self.cand = self.child(self.base, "# Guide\n\nC\n")
        self.stray = self.child(self.base, "# Guide\n\nstray\n")
        admission = {"request_id": "sha256:" + "c" * 64, "decision": "ACCEPT", "reasons": [], "base_commit": self.base,
                     "admitted_commit": self.cand, "adopted_deltas": [], "integrates": None, "refused": []}
        self.m = self.append(entry("demo", 0, None, host_key(self.home, "demo"), kind="ADMISSION",
                                   admission=admission, obs=self.stray), [self.cand, self.stray])
        from ssds.derivation import consequences

        view = consequences(read_chain(self.ledger, "demo"), self.trees, ancestry=self.ancestry)
        self.assertEqual(view.corrupt_from, self.m, "the fixture's entry is corrupt (§5.7)")
        self.length = len(self.entries())
        self.validated = mock.patch.object(Admission, "validate", side_effect=AssertionError("validated"))

    def refuses(self, call) -> None:
        with self.validated, self.assertRaisesRegex(AdmissionHalted, "INTEGRITY_HALT"):
            call()
        self.assertEqual(len(self.entries()), self.length)

    def test_a_request_is_refused(self) -> None:
        plain = Admission(self.home, "demo", self.trees, ancestry=self.ancestry, product=self.product)
        self.refuses(lambda: plain.admit(self.human_request(self.base), self.base))

    def test_absorb_is_refused(self) -> None:
        plain = Admission(self.home, "demo", self.trees, ancestry=self.ancestry, product=self.product)
        foreign = self.child(self.base, "# Guide\n\nforeign\n")
        self.refuses(lambda: plain.absorb(self.entries(), foreign))

    def test_the_procedures_fence_and_absorption_are_refused(self) -> None:
        a = self.composed()
        self.now = 10 * WAIT  # a fence would be due
        self.refuses(lambda: a.admit(self.human_request(self.base)))
        self.set_ref(self.child(self.base, "# Guide\n\nforeign\n"))
        self.refuses(lambda: a.admit(self.human_request(self.base)))

    def test_admit_lifecycle_is_refused(self) -> None:
        key = self.issuer_at("second").trust_root()
        rec = record("KEY_LIFECYCLE", target=None, actor=self.human(), fields={"action": "REGISTER", "key": key})
        plain = Admission(self.home, "demo", self.trees, ancestry=self.ancestry, product=self.product)
        self.refuses(lambda: plain.admit_lifecycle(rec, sshsig(self.private, plain.lifecycle_message(rec)),
                                                   self.base))

    def test_blocked_reports_the_corrupt_position(self) -> None:
        """L7b's routed finding 6: ``queries.blocked`` reports ``corrupt_from`` beside ``chain.halt``."""

        from ssds.derivation import Workflow, queries

        w = Workflow(derive(read_chain(self.ledger, "demo"), self.trees, ancestry=self.ancestry))
        self.assertIn(f"INTEGRITY_HALT from position {self.m}: a corrupt entry",
                      queries.blocked(w, "guide")["reasons"])


# -- the checks of L7c's build (Codex K1-K4; the same family's B1, B2, m34 and notes 1-4) ----------------------------


RETIREMENT_FIELDS = {"successor": {"ledger_id": "demo-2", "genesis_digest": "sha256:" + "2" * 64}}


def ledger_trees(ledger):
    """The ledger repository's own tree reader, as the composition root supplies it (``cli.Composition``)."""

    from ssds.content import read_tree

    return lambda commit_id: read_tree(ledger, commit_id)


class RecoveryWithoutTheProductHost(Publishing):
    """K1. §22.1: a recovery entry "carries obs = null, so recovery never waits for the integration host"; §22.4:
    "recovery lifecycle entries need only the replica and witnesses"; R116 still halts a corrupt one."""

    def retire(self, admission: Admission) -> int:
        rec = record("LINEAGE_RETIREMENT", target=None, actor=self.human(), fields=RETIREMENT_FIELDS)
        signature = sshsig(self.private, admission.lifecycle_message(rec))
        self.product.rename(self.root / "product-offline")  # the integration host is gone; replica and witness stay
        return admission.admit_lifecycle(rec, signature, None)

    def test_a_retirement_is_admitted_with_the_product_repository_offline(self) -> None:
        a = Admission(self.home, "demo", self.trees)
        position = self.retire(a)
        self.assertEqual((self.bodies()[position]["obs"], a.qualification(a.chain()).state), (None, "RETIRED"))

    def test_the_check_reads_the_ledger_repositorys_retained_content(self) -> None:
        """Where the corruption check needs a tree (an accepted equivalent obs), it reads the ledger repository's
        retained content through the composition's ``retained_trees``, never the product host."""

        n, base, cand = self.effect()
        equivalent = self.same_tree(cand, base, "an equivalent publication")
        Admission(self.home, "demo", self.trees, ancestry=self.ancestry, product=self.product).admit(
            self.human_request(), equivalent)
        a = Admission(self.home, "demo", self.trees, ancestry=self.ancestry, retained_trees=ledger_trees(self.ledger))
        position = self.retire(a)
        self.assertEqual(a.qualification(a.chain()).state, "RETIRED")
        self.assertEqual(position, n + 2)

    def test_without_the_retained_reader_the_product_host_is_needed(self) -> None:
        """The control: the same ledger, its check reading ``trees`` (the product host), cannot say, and appends
        nothing (R100: an unreadable tree is never a conclusion)."""

        n, base, cand = self.effect()
        equivalent = self.same_tree(cand, base, "an equivalent publication")
        Admission(self.home, "demo", self.trees, ancestry=self.ancestry, product=self.product).admit(
            self.human_request(), equivalent)
        before = len(self.entries())
        with self.assertRaises(Undecidable):
            self.retire(Admission(self.home, "demo", self.trees, ancestry=self.ancestry))
        self.assertEqual(len(self.entries()), before)

    def test_the_composition_root_supplies_the_retained_reader(self) -> None:
        from ssds.admission.request import observe_only

        reader = ledger_trees(self.ledger)
        self.assertIs(observe_only(self.home.root, "demo", self.trees, self.product, self.ancestry, None,
                                   retained_trees=reader).retained_trees, reader)


class CorruptRecoveryWithoutTheProductHost(Corrupt):
    def test_a_corrupt_retirement_is_still_halted(self) -> None:
        """K1's negative control: R116's halt on a recovery path stands, read from the retained content."""

        a = Admission(self.home, "demo", self.trees, ancestry=self.ancestry, retained_trees=ledger_trees(self.ledger))
        rec = record("LINEAGE_RETIREMENT", target=None, actor=self.human(), fields=RETIREMENT_FIELDS)
        signature = sshsig(self.private, a.lifecycle_message(rec))
        self.product.rename(self.root / "product-offline")
        with self.assertRaisesRegex(AdmissionHalted, "INTEGRITY_HALT"):
            a.admit_lifecycle(rec, signature, None)
        self.assertEqual(len(self.entries()), self.length)


class ObservingLifecycleWithAPublisher(Publishing):
    """K2 (same family's note 1). §22.1: every entry carries "obs, the live integration head Admission read
    immediately before appending it"; I9: the procedure runs "before the next append"; a recovery entry (null obs)
    never waits for the integration host."""

    def key_lifecycle(self, admission: Admission) -> tuple[dict, str]:
        rec = record("KEY_LIFECYCLE", target=None, actor=self.human(),
                     fields={"action": "REGISTER", "key": self.issuer_at("second").trust_root()})
        return rec, sshsig(self.private, admission.lifecycle_message(rec))

    def test_a_live_reset_to_B_n_refuses_the_stale_observation(self) -> None:
        pub = self.publisher()
        a = self.composed(pub)
        n, base, cand = self.effect()
        self.set_ref(cand)
        observed = pub.read_ref()  # honestly read, then signed
        rec, signature = self.key_lifecycle(a)
        self.set_ref(base)  # a foreign reset before Admission is called
        with self.assertRaises(AdmissionHalted):
            a.admit_lifecycle(rec, signature, observed)
        self.assertEqual(len(self.entries()), n + 1, "no stale observation of C_n is recorded")
        self.assertEqual(self.classes()[n], PENDING)
        self.now = WAIT  # the procedure then reconciles n: a fence, never a plain absorption of B_n
        with self.assertRaises(PublicationWaiting):
            a.admit(self.human_request())
        self.now = 2 * WAIT
        a.admit(self.human_request())
        self.assert_fence(n + 1, n, base)
        self.assert_no_plain_absorption_of(base)

    def test_a_reset_between_the_reads_appends_nothing(self) -> None:
        pub = self.publisher()
        a = self.composed(pub)
        n, base, cand = self.effect()
        self.set_ref(cand)
        rec, signature = self.key_lifecycle(a)
        pub.on_read[pub.reads + 2] = lambda: self.set_ref(base)  # R93's read immediately before the append
        with self.assertRaises(AdmissionHalted):
            a.admit_lifecycle(rec, signature, cand)
        self.assertEqual(len(self.entries()), n + 1)

    def test_the_live_observation_is_admitted(self) -> None:
        """The control: ``L = C_n = obs`` (§22.3: "L = C_n -> append the next entry with obs = L")."""

        a = self.composed()
        n, base, cand = self.effect()
        self.set_ref(cand)
        rec, signature = self.key_lifecycle(a)
        position = a.admit_lifecycle(rec, signature, cand)
        self.assertEqual((position, self.bodies()[position]["obs"]), (n + 1, cand))
        self.assertEqual(self.classes()[n], PUBLISHED)

    def test_an_unreadable_live_ref_halts(self) -> None:
        a = self.composed(Scripted(self.product, "refs/heads/missing", governed_product=self.governed))
        rec, signature = self.key_lifecycle(a)
        before = len(self.entries())
        with self.assertRaises(AdmissionHalted):
            a.admit_lifecycle(rec, signature, self.baseline)
        self.assertEqual(len(self.entries()), before)

    def test_a_recovery_entry_does_not_read_the_live_ref(self) -> None:
        a = self.composed(Scripted(self.product, "refs/heads/missing", governed_product=self.governed))
        rec = record("LINEAGE_RETIREMENT", target=None, actor=self.human(), fields=RETIREMENT_FIELDS)
        position = a.admit_lifecycle(rec, sshsig(self.private, a.lifecycle_message(rec)), None)
        self.assertEqual(a.qualification(a.chain()).state, "RETIRED")
        self.assertIsNone(self.bodies()[position]["obs"])


class RequestBaseEvidence(Publishing):
    """K3. R100: ``REF_BASE`` "compares base_commit with the head at the request's own base_position (so a stale base
    is already admissible, and only the equivalent publication is new)"; its evidence is resolved through R95's
    retention boundary, whatever the current ``obs``."""

    def setUp(self) -> None:
        super().setUp()
        self.n, self.base, self.cand = self.effect()
        self.plain = Admission(self.home, "demo", self.trees, ancestry=self.ancestry, product=self.product)

    def test_an_equivalent_base_other_than_the_current_obs_is_accepted(self) -> None:
        equivalent = self.same_tree(self.cand, self.base, "an equivalent request base")
        self.assertFalse(git_has(self.ledger, equivalent))
        decision = self.plain.admit(self.human_request(equivalent, self.n), self.cand)
        self.assertEqual((decision.decision, decision.reasons), ("ACCEPT", ()))

    def test_a_stale_equivalent_base_is_accepted(self) -> None:
        self.plain.admit(self.human_request(), self.cand)  # the head moves on past n
        equivalent = self.same_tree(self.cand, self.base, "a stale equivalent request base")
        decision = self.plain.admit(self.human_request(equivalent, self.n), self.cand)
        self.assertEqual((decision.decision, decision.reasons, decision.position), ("ACCEPT", (), self.n + 2))

    def test_a_non_equivalent_base_is_still_refused(self) -> None:
        other = self.child(self.base, "# Guide\n\nnot equivalent\n")
        decision = self.plain.admit(self.human_request(other, self.n), self.cand)
        self.assertEqual((decision.decision, decision.reasons), ("REJECT", ("REF_BASE",)))


class ProcessFailuresKeepTheRequest(Publishing):
    """K4 (same family's note 2). R101: "An error writing or reading the ref ... halts Admission (AdmissionHalted;
    §22.4: appends stop, fail closed). It never counts as an attempt"; R102: "Its caller keeps the request and
    retries it"; R100: what cannot be decided concludes nothing."""

    def timing_out(self, predicate):
        import subprocess

        real = subprocess.run
        product = str(self.product)

        def run(argv, *args, **kwargs):
            if isinstance(argv, list) and len(argv) > 3 and argv[:3] == ["git", "-C", product] and predicate(argv):
                raise subprocess.TimeoutExpired(argv, 60)
            return real(argv, *args, **kwargs)

        return mock.patch("ssds.admission.publish.subprocess.run", run)

    def kept(self, a: Admission, predicate, before: int) -> None:
        request = self.human_request()
        a.submit(request)
        with self.timing_out(predicate), self.assertRaises(AdmissionHalted):
            a.process()
        self.assertEqual(a.queue, [request])
        self.assertEqual(len(self.entries()), before)
        a.process()
        self.assertEqual(a.queue, [])

    def test_a_timed_out_read_of_the_live_ref(self) -> None:
        pub = self.publisher()
        a = self.composed(pub)
        n, _, _ = self.effect(incarnation=a.incarnation_id)
        self.kept(a, lambda argv: "rev-parse" in argv and REF + "^{commit}" in argv, n + 1)
        self.assertEqual(len(pub.swaps), 1, "the read failed before any swap, which is a first attempt afterwards")

    def test_a_timed_out_compare_and_swap(self) -> None:
        pub = self.publisher()
        a = self.composed(pub)
        n, base, cand = self.effect(incarnation=a.incarnation_id)
        self.kept(a, lambda argv: "update-ref" in argv and REF in argv, n + 1)
        self.assertEqual(pub.swaps[-1], (n, base, cand, True), "attempted only once the swap completed")

    def test_a_timed_out_materialization(self) -> None:
        a = self.composed()
        n, base, _ = self.effect()
        with self.assertRaises(PublicationWaiting):
            a.admit(self.human_request())
        self.now = WAIT
        self.kept(a, lambda argv: "hash-object" in argv, n + 1)
        self.assert_fence(n + 1, n, base)

    def test_an_undecidable_observation_keeps_the_request(self) -> None:
        n, base, cand = self.effect()
        equivalent = self.same_tree(cand, base, "an equivalent publication")
        plain = Admission(self.home, "demo", self.trees, product=self.product)  # no graph reader: cannot say
        request = self.human_request()
        plain.submit(request)
        with self.assertRaises(Undecidable):
            plain.process(equivalent)
        self.assertEqual(plain.queue, [request])
        self.assertEqual(len(self.entries()), n + 1)


class ReviewDiscriminators(Publishing):
    def test_a_reconciled_effect_is_never_swapped_after_a_revert_to_B_n(self) -> None:
        """B1. §22.2: an effect "is reconciled by the first later entry carrying obs"; R101: "Which effect: the
        latest entry with a publication effect ..., when its pub is PENDING"; §22.3: a compare-and-swap "never
        overwrites foreign work". An OVERTAKEN effect of this incarnation is never applied after a foreign revert."""

        pub = self.publisher()
        a = self.composed(pub)
        n, base, cand = self.effect(incarnation=a.incarnation_id)
        self.set_ref(self.child(base, "# Guide\n\nforeign\n"))  # a foreign push before the first attempt
        a.admit(self.human_request())
        self.assertEqual(self.classes()[n], OVERTAKEN)
        self.set_ref(base)  # a foreign revert to exactly B_n
        a.admit(self.human_request())
        self.assertEqual(pub.swaps, [], "an OVERTAKEN effect is never applied late")
        self.assertNotEqual(self.ref(), cand)

    def test_a_ref_that_keeps_moving_halts_within_the_bound(self) -> None:
        """B2. R93: "The bound stays _CAS_ATTEMPTS per kind of retry"; a moved L "appends nothing and returns to the
        start of the attempt"."""

        pub = self.publisher()
        a = self.composed(pub)
        n, base, _ = self.effect()
        flip = [self.child(base, "# Guide\n\nf1\n"), self.child(base, "# Guide\n\nf2\n")]
        self.set_ref(flip[0])

        def move() -> None:
            flip.reverse()
            self.set_ref(flip[0])

        for i in range(2, 40, 2):  # every second read of each attempt finds L moved
            pub.on_read[i] = move
        with self.assertRaisesRegex(AdmissionHalted, "kept moving"):
            a.admit(self.human_request())
        self.assertEqual(len(self.entries()), n + 1)
        self.assertEqual(pub.reads, 6, "three moved attempts of two reads each")

    def test_a_fences_own_failed_swap_is_retried_by_its_publisher(self) -> None:
        """m34. §22.3: once k is admitted "its publisher performs it"; R101: a Git failure "never counts as an
        attempt", so k's own publisher, unattempted, swaps B_n -> F_k at the next reconcile."""

        from pathlib import Path

        pub = self.publisher()
        a = self.composed(pub)
        n, base, _ = self.effect()
        with self.assertRaises(PublicationWaiting):
            a.admit(self.human_request())
        self.now = WAIT
        lock = Path(git(self.product, "rev-parse", "--path-format=absolute", "--git-path", REF + ".lock"))
        real = a.commit

        def commit(*args, **kwargs):
            appended = real(*args, **kwargs)
            lock.write_text("")  # the ref cannot be moved once k is appended
            return appended

        with mock.patch.object(a, "commit", commit), self.assertRaises(AdmissionHalted):
            a.admit(self.human_request())
        lock.unlink()
        self.assertEqual(len(self.entries()), n + 2)
        self.assertNotIn(n + 1, pub.attempted)
        a.admit(self.human_request())
        fence = self.assert_fence(n + 1, n, base)
        self.assertEqual(self.ref(), fence)
        self.assertEqual(self.bodies()[n + 2]["obs"], fence)

    def test_a_publisher_needs_the_graph_reader(self) -> None:
        """Note 3. R100: with a pending effect, a foreign L is decided on the ledger repository's graph."""

        with self.assertRaises(ValueError):
            Admission(self.home, "demo", self.trees, publisher=self.publisher())

    def test_absorb_refuses_a_callers_obs_when_a_publisher_is_composed(self) -> None:
        """Note 4. R93: with a publisher composed Admission reads L itself; an absorption is the procedure's."""

        a = self.composed()
        foreign = self.child(self.baseline, "# Guide\n\nforeign\n")
        with self.assertRaises(ValueError):
            a.absorb(self.entries(), foreign)


# -- R106 (D5) --------------------------------------------------------------------------------------------------------


class NoPrincipalAnswerForLatePublicationIntegrity(unittest.TestCase):
    def test_a_principal_decision_naming_integrity_is_not_derived(self) -> None:
        """R106 (D5): "INTEGRITY is not among Workflow.obligations, so a principal decision naming
        INTEGRITY(LATE_PUBLICATION) is refused OBLIGATION_NOT_DERIVED (legality.py), before and after R83 drops it";
        I10: "no separate principal answer is admitted for it". A principal's ``COORDINATION_DECISION`` names it in
        ``target.records`` and is bound to it."""

        from ssds.admission.currency import Currency
        from ssds.admission.legality import Legality
        from ssds.derivation import Consequences, Workflow, trial
        from ssds.derivation.obligations import obligation_id

        from ._fixtures import admission_body, chain_of
        from ._scenario import fresh, judgment
        from .test_gate_lift_l6d import Fenced
        from .test_phase_f_step5b_iii import own_result
        from .test_routes import PRINCIPAL

        t = Fenced()
        t.settle()
        t.go_late()
        for decided in (False, True):
            if decided:
                t.decide_late("ACCEPT")
            with self.subTest(decided=decided):
                sc = t.f.sc
                head = sc.derive(ancestry=t.ancestry)
                listed = [o for o in Consequences(head).obligations if o.kind == "INTEGRITY"
                          and o.detail.startswith("LATE_PUBLICATION")]
                self.assertEqual(bool(listed), not decided, "S3 lists it until the late decision counts (R83)")
                self.assertFalse([o for o in Workflow(head).obligations if o.kind == "INTEGRITY"],
                                 "INTEGRITY is not among Workflow.obligations")
                integrity = obligation_id("INTEGRITY", {"finding": "LATE_PUBLICATION", "about": [str(t.n)]})
                decision = judgment("COORDINATION_DECISION", {"records": [integrity]}, "DECLINE", actor=PRINCIPAL,
                                    actor_class="HUMAN", binding=fresh(PRINCIPAL, "coord-i", obligation=integrity),
                                    fields={"tasks": []})
                body = admission_body(sc.position, sc.head, sc.head, records=[decision, own_result(decision)])
                tried = trial(chain_of("demo", sc.entries, sc.objects), sc.trees.__getitem__, body, None, None,
                              t.ancestry)
                self.assertIn("OBLIGATION_NOT_DERIVED", Legality(head, Currency(head).locate).codes(decision, tried))



class ReCheckRepairs(Publishing):
    """L7c's narrow re-check (on ``7c7c6184``), committed from ``/tmp/claude-1000/codex-l7c2/probes/repair_edges.py``."""

    def test_base_import_spawn_failure_keeps_queued_request(self):
        """§22.4 fail closed (Codex's re-check M1): Git failing to start for a request base's import halts Admission
        and keeps the request queued, never dropping it undecided."""

        n, base, cand = self.effect()
        eq = self.same_tree(cand, base, 'base requiring import')
        a = Admission(self.home, 'demo', self.trees, product=self.product, ancestry=self.ancestry)
        req = self.human_request(eq, n)
        a.submit(req)
        real = subprocess.run
        hits = []
        def fail_fetch(argv, *args, **kwargs):
            if isinstance(argv, list) and 'fetch' in argv and eq in argv:
                hits.append(argv)
                raise OSError(errno.EMFILE, 'controlled process boundary: too many open files')
            return real(argv, *args, **kwargs)
        caught = None
        with mock.patch('subprocess.run', side_effect=fail_fetch):
            try:
                a.process(cand)
            except Exception as exc:
                caught = exc
        self.assertEqual(len(hits), 1)
        self.assertEqual(len(self.entries()), n + 1)
        with self.subTest('normalized operational failure'):
            self.assertIsInstance(caught, AdmissionHalted)
        with self.subTest('request retained'):
            self.assertEqual(a.queue, [req])

    def test_retained_recovery_does_not_depend_on_product_parent_process(self):
        """§22.1, §22.4 (Codex's re-check M2): a null-``obs`` recovery reads no product process, the parent reader
        included; the readback's no-parent fallback answers alike (I5)."""

        from tests.ssds._fixtures import entry
        from tests.ssds._scenario import fresh, agent
        from ssds.ledger.read import transformation_id, with_id
        from ssds.admission.genesis import host_key
        from ssds.derivation import derive, transformation_of, icommit_spec
        from ssds.content import commit_parents

        base = self.expected()
        candidate = self.child(base, '# Guide\nsubmitted change\n')
        x = transformation_id(base, candidate)
        maker = agent('maker')
        result = record('TASK_RESULT', target={'task': 't-x', 'candidate': candidate,
                        'transformation': x, 'base': base}, outcome='COMPLETE', actor=maker,
                        actor_class='AGENT', frame={'transformation': x})
        result = with_id({**result, 'binding': fresh(maker, 't-x')})
        body = {'request_id': 'sha256:' + 'b' * 64, 'decision': 'ACCEPT', 'reasons': [],
                'base_commit': base, 'admitted_commit': base, 'adopted_deltas': [],
                'integrates': None, 'refused': []}
        self.append(entry('demo', 0, None, host_key(self.home, 'demo'), kind='ADMISSION',
                          admission=body, records=[result], obs=base), [candidate])
        foreign = self.child(base, 'foreign\n', 'other.md')
        plain = Admission(self.home, 'demo', self.trees, product=self.product, ancestry=self.ancestry)
        plain.admit(self.human_request(), foreign)
        s = derive(plain.chain(), self.trees, ancestry=self.ancestry).s
        t = transformation_of(s, x)
        spec = icommit_spec(t, foreign, self.trees, s.h.manifest_path, 'demo')
        self.assertEqual(spec.branch, 'merge')
        merged = self.publisher().materialize(spec, 'integration/' + spec.commit)
        y = transformation_id(foreign, merged)
        self.append(entry('demo', 0, None, host_key(self.home, 'demo'), kind='ADMISSION',
                          admission={**body, 'request_id': 'sha256:' + 'd' * 64,
                                     'base_commit': foreign, 'admitted_commit': merged, 'integrates': y},
                          obs=foreign), [merged])
        a = Admission(self.home, 'demo', self.trees, product=self.product, ancestry=self.ancestry,
                      parents=commit_parents(self.product), retained_trees=ledger_trees(self.ledger))
        self.assertIsNone(consequences(a.chain(), a.retained_trees, ancestry=self.ancestry,
                                      parents=a.parents).corrupt_from)
        r = record('LINEAGE_RETIREMENT', target=None, actor=self.human(), fields=RETIREMENT_FIELDS)
        sig = sshsig(self.private, a.lifecycle_message(r))
        real = subprocess.run
        hits = []
        def failed_host(argv, *args, **kwargs):
            if isinstance(argv, list) and str(self.product) in argv and 'cat-file' in argv:
                hits.append(argv)
                raise OSError(errno.EIO, 'controlled unavailable product host')
            return real(argv, *args, **kwargs)
        caught = None
        before = len(self.entries())
        with mock.patch('subprocess.run', side_effect=failed_host):
            try:
                a.admit_lifecycle(r, sig, None)
            except Exception as exc:
                caught = exc
        # Control: the parent filter is optional; same trees, entry, signature and witnesses.
        if caught is not None:
            a.parents = None
            with mock.patch('subprocess.run', side_effect=failed_host):
                a.admit_lifecycle(r, sig, None)
            self.assertEqual(a.qualification(a.chain()).state, 'RETIRED')
        self.assertEqual(hits, [], 'null-obs recovery must use retained evidence without the product host')
        self.assertIsNone(caught)


class SameFamilyReCheck(Publishing):
    """L7c's narrow same-family re-check (on ``7c7c6184``): two discriminators its mutants r14 and r12 survived,
    committed from ``/tmp/claude-1000/samefam-l7c2/probes/`` (k2_obs_probe.py, new_probes.py)."""

    def signed_key_lifecycle(self, admission):
        rec = record("KEY_LIFECYCLE", target=None, actor=self.human(),
                     fields={"action": "REGISTER", "key": self.issuer_at("second").trust_root()})
        return rec, sshsig(self.private, admission.lifecycle_message(rec))

    def test_an_obs_other_than_an_acceptable_live_ref_is_refused(self) -> None:
        """§22.1 ("the live integration head Admission read immediately before appending it"; Codex's K2): with a
        publisher, a lifecycle whose ``obs`` is not the live ``L`` is refused even when ``L`` itself (``C_n``) is
        acceptable: the record's observation is never replaced by the live one."""

        a = self.composed(self.publisher())
        n, base, cand = self.effect()
        self.set_ref(cand)
        stale = self.child(base, "# Guide\n\nstale\n")
        rec, sig = self.signed_key_lifecycle(a)
        before = len(self.entries())
        with self.assertRaises(AdmissionHalted):
            a.admit_lifecycle(rec, sig, stale)
        self.assertEqual(len(self.entries()), before)

    def test_a_same_tree_effect_is_refused_at_b_n(self) -> None:
        """K2's pending-``B_n`` clause: an effect whose ``C_n`` has ``B_n``'s tree (an empty merge) is still pending
        at ``L = B_n``, so an observing lifecycle there is refused, not taken as an equivalent publication. Since L7d
        (R107; L7b's routed finding (2)) such an entry names no transformation and is corrupt, and no integration
        Admission writes has one (I5 tests the empty branch first, so ``tree(C) = tree(B_n)`` gives ``C_n = B_n``): it
        is refused by R116's halt first, and the K2 clause is no longer reachable on a ledger Admission writes."""

        a = self.composed(self.publisher())
        base = self.expected()
        cand = self.same_tree(base, base, "an empty C_n")
        admission = {"request_id": "sha256:" + "a" * 64, "decision": "ACCEPT", "reasons": [], "base_commit": base,
                     "admitted_commit": cand, "adopted_deltas": [], "integrates": None, "refused": []}
        self.append(entry("demo", 0, None, host_key(self.home, "demo"), kind="ADMISSION", admission=admission,
                          obs=base), [cand], OTHER)
        rec, sig = self.signed_key_lifecycle(a)
        n = len(self.entries()) - 1
        with self.assertRaisesRegex(AdmissionHalted, f"INTEGRITY_HALT from position {n}: a corrupt entry"):
            a.admit_lifecycle(rec, sig, base)  # R116's halt, from the effect naming no transformation (R97)


if __name__ == "__main__":
    unittest.main()
