"""Finite contract examples, not a cryptographic or empirical AI qualification."""
import unittest
from dataclasses import replace
from itertools import combinations, product

from review_policy import Candidate, Draw, Grant, Review, Vote, reviewer_view, N, Q


class Policy(unittest.TestCase):
    def setUp(self):
        self.roster = tuple(Candidate(f"s{i}", f"owner{i}", f"m{i%4}", f"p{i%5}", True, False)
                            for i in range(18))
        self.d = Draw("case", 1, "cut", "policy", "beacon-1", self.roster, True, True)
        self.case = Review("case", "policy")
        self.panel = self.case.freeze(self.d)
        self.yes = [Vote(self.d, c.seat, "SUPPORTED", True, True) for c in self.panel]

    def result(self, votes, **opts):
        return self.case.tally(self.d, votes, **dict(
            dict(closed=True, admissible=True, coverage=True), **opts))

    def test_frozen_pool_and_case(self):
        self.assertEqual(len(self.panel), N)
        self.assertEqual(self.case.freeze(self.d), self.panel)
        for changes in [dict(ranked=self.roster[::-1]), dict(evidence_cut="late"),
                        dict(case="case2"), dict(policy="policy2")]:
            with self.assertRaises(ValueError):
                self.case.freeze(replace(self.d, **changes))
        for field in ["verified", "frozen_before_randomness"]:
            with self.assertRaises(ValueError):
                Review("case","policy").freeze(replace(self.d, **{field: False}))

    def test_aliases_conflicts_and_shared_inference(self):
        for field, value in [("operator","one"), ("model_family","one"), ("pipeline","one"),
                             ("operator",""), ("conflicted",True), ("eligible","true")]:
            rows = tuple(replace(c, **{field:value}) for c in self.roster)
            self.assertEqual(Review("case","policy").freeze(replace(self.d, ranked=rows)), ())
        # A losing operator's alternate key cannot appear on appeal.
        appeal = replace(self.d, round_id=2, randomness="beacon-2")
        with self.assertRaises(ValueError):  # no appeal panel before the first ballot has ended
            self.case.freeze(appeal)
        self.assertEqual(self.result(self.yes, closed=False), "INCONCLUSIVE")
        with self.assertRaises(ValueError):
            self.case.freeze(appeal)
        self.result(self.yes)
        with self.assertRaises(ValueError):  # the first ranking already shows who would follow
            self.case.freeze(replace(appeal, randomness=self.d.randomness))
        new = self.case.freeze(appeal)
        self.assertEqual(len(new), N)
        self.assertFalse({c.operator for c in new} & {c.operator for c in self.panel})
        self.assertEqual(self.case.tally(appeal, self.yes, closed=True, admissible=True,
                                         coverage=True), "INCONCLUSIVE")

    def test_no_duplicate_vote_lower_denominator_or_vote_over_missing_fact(self):
        for votes in [self.yes[:4]*10, self.yes[:4]+[replace(self.yes[4], opening_verified=False)],
                      self.yes[:4]+[replace(self.yes[4], committed_before_close=False)],
                      self.yes[:5]+[replace(self.yes[4], answer="REFUTED")]]:
            self.assertEqual(self.result(votes), "INCONCLUSIVE")
        for flag in ["closed","admissible","coverage"]:
            self.assertEqual(self.result(self.yes, **{flag:False}), "INCONCLUSIVE")
        self.assertEqual(self.result(self.yes), "FINDING_SUPPORTED")

    def test_complete_ternary_ballot_space(self):
        for answers in product(["SUPPORTED", "REFUTED", "ABSTAIN"], repeat=N):
            votes = [replace(v, answer=a) for v,a in zip(self.yes, answers, strict=True)]
            expected = next(("FINDING_"+s for s in ("SUPPORTED","REFUTED")
                             if answers.count(s) >= Q), "INCONCLUSIVE")
            self.assertEqual(self.result(votes), expected)

    def test_possible_intersection_and_its_limit(self):
        seats = list(map(set, combinations(range(N), Q)))
        self.assertEqual(min(len(a & b) for a in seats for b in seats), 3)
        # Agreement can still be wrong when the same bad source fools all seven.
        external_truth = "FINDING_REFUTED"
        self.assertNotEqual(self.result(self.yes), external_truth)

    def test_only_pinned_statement_can_leave(self):
        scope = ("case", "r1", "seat7", "review", "payment-fenced", "cut", "predicate-v1")
        grant = Grant(scope, 1, 4, True, True)
        def view(g=grant, s=scope, tick=2, result="VERIFIED", method=True, budget=True):
            return reviewer_view(g, s, tick, verified_result=result,
                                 method_approved=method, budget_reserved=budget)
        self.assertEqual(view(), {"question":"payment-fenced","answer":"VERIFIED"})
        for i in range(len(scope)):
            with self.assertRaises(ValueError):
                view(s=scope[:i]+("different",)+scope[i+1:])
        for bad in [dict(g=replace(grant,current=False)), dict(g=replace(grant,verified="true")),
                    dict(tick=4), dict(tick=True), dict(budget=False), dict(method=False),
                    dict(result="VERIFIED and private notes"), dict(result={"identity":"id"})]:
            with self.assertRaises(ValueError):
                view(**bad)

    def test_roster_scope_unknown_origin_and_vote_for_another_draw(self):
        # Two seats with the same name.
        dup_roster = (self.roster[0], replace(self.roster[1], seat=self.roster[0].seat)) + self.roster[2:]
        with self.assertRaises(ValueError):
            Review("case", "policy").freeze(replace(self.d, ranked=dup_roster))

        # An unknown model family or pipeline excludes this candidate. Only one is bad, so that
        # the limit of two for each origin cannot hide the check.
        for field in ("model_family", "pipeline"):
            bad_first = (replace(self.roster[0], **{field: ""}),) + self.roster[1:]
            picked = Review("case", "policy").freeze(replace(self.d, ranked=bad_first))
            self.assertEqual(len(picked), N)
            self.assertNotIn(self.roster[0].seat, {c.seat for c in picked})

        # A draw for another case or policy, in a review that has no frozen round yet.
        with self.assertRaises(ValueError):
            Review("case", "policy").freeze(replace(self.d, case="other-case"))
        with self.assertRaises(ValueError):
            Review("case", "policy").freeze(replace(self.d, policy="other-policy"))

        # Votes for a different draw do not count, although every seat is on the panel.
        other_draw = replace(self.d, evidence_cut="other-cut")
        foreign_votes = [replace(v, draw=other_draw) for v in self.yes]
        self.assertEqual(self.result(foreign_votes), "INCONCLUSIVE")

    def test_additional_unguarded_review_boundaries(self):
        # Round ID outside (1, 2) must be rejected.
        with self.assertRaises(ValueError):
            Review("case", "policy").freeze(replace(self.d, round_id=3))
        # Appeal (round 2) without a prior full round-1 panel must be rejected.
        with self.assertRaises(ValueError):
            Review("case", "policy").freeze(replace(self.d, round_id=2))
        # Tally with a different Draw object for an existing round_id must raise.
        with self.assertRaises(ValueError):
            self.case.tally(replace(self.d, evidence_cut="other"), self.yes,
                            closed=True, admissible=True, coverage=True)
        # Appeal panel cannot reuse a round-1 seat name even under a fresh operator name.
        reused_seat = tuple(
            replace(c, operator=f"fresh-op-{i}") if i < N else c
            for i, c in enumerate(self.roster)
        )
        self.result(self.yes)
        appeal_panel = self.case.freeze(
            replace(self.d, round_id=2, randomness="beacon-2", ranked=reused_seat))
        self.assertEqual(len(appeal_panel), N)
        self.assertFalse({c.seat for c in appeal_panel} & {c.seat for c in self.panel})
        # Grant cannot be used before grant.start.
        scope = ("case", "r1", "seat7", "review", "payment-fenced", "cut", "predicate-v1")
        grant = Grant(scope, 5, 10, True, True)
        with self.assertRaises(ValueError):
            reviewer_view(grant, scope, 4, verified_result="VERIFIED",
                          method_approved=True, budget_reserved=True)
        # A grant for another purpose, question or method opens nothing, even if the request matches it.
        for i, other in ((3, "marketing"), (4, "guest-address"), (6, "predicate-v2")):
            wide = scope[:i] + (other,) + scope[i + 1:]
            with self.assertRaises(ValueError):
                reviewer_view(replace(grant, scope=wide), wide, 6, verified_result="VERIFIED",
                              method_approved=True, budget_reserved=True)
        # A draw without a named random value cannot be compared with the one of the appeal.
        with self.assertRaises(ValueError):
            Review("case", "policy").freeze(replace(self.d, randomness=""))
        # Malformed vote answer cannot poison a valid seat's vote via equivocation.
        poisoned = self.yes[:5] + [replace(self.yes[0], answer="BOGUS")]
        self.assertEqual(self.result(poisoned), "FINDING_SUPPORTED")

    def test_historical_receipt_disclosure_fails_closed_on_unresolved_or_restricted_authority(self):
        # CORE-102 TS-04.3 + RV-03: releasing a stored receipt or status view is a
        # distinct disclosure whose authority may be DEFEATED (False) or UNRESOLVED (None).
        scope = ("case", "r1", "seat7", "review", "payment-fenced", "cut", "predicate-v1")
        grant = Grant(scope, 1, 10, verified=True, current=True)
        self.assertEqual(
            reviewer_view(grant, scope, 5, verified_result="VERIFIED",
                          method_approved=True, budget_reserved=True),
            {"question": "payment-fenced", "answer": "VERIFIED"},
        )
        for bad_current in (False, None, "true", 1):
            with self.assertRaises(ValueError):
                reviewer_view(replace(grant, current=bad_current), scope, 5,
                              verified_result="VERIFIED", method_approved=True,
                              budget_reserved=True)


if __name__ == "__main__":
    unittest.main()
