"""Finite contract examples, not a cryptographic or empirical AI qualification."""
import unittest
from dataclasses import replace
from itertools import combinations, product

from review_policy import Candidate, Draw, Grant, Review, Vote, reviewer_view, N, Q


class Policy(unittest.TestCase):
    def setUp(self):
        self.roster = tuple(Candidate(f"s{i}", f"owner{i}", f"m{i%4}", f"p{i%5}", True, False)
                            for i in range(18))
        self.d = Draw("case", 1, "cut", "policy", self.roster, True, True)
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
        appeal = replace(self.d, round_id=2)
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


if __name__ == "__main__":
    unittest.main()
