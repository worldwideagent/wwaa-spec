from dataclasses import replace
import random
import unittest

from cases import chain, fanout, load
from replay import Cohort, Fact, Incomplete, Split, Use, pin


def diff(after, before):
    d = {k: after.get(k, 0) - before.get(k, 0) for k in before.keys() | after.keys()}
    return {k: d[k] for k in sorted(d) if d[k]}


class ReplayTests(unittest.TestCase):
    def test_deep(self):
        i = load(*chain(10_000))
        self.assertEqual(len(i.impact(["f0"])["needs_new_support"]), 10_000)
        patch = [Split("s10000", (("@new", 1),))]
        p = i.propose(patch, scope=["u"])
        self.assertEqual(p["by_use"]["u"]["changed_or_recomputed_splits"], 1)
        self.assertEqual(p["by_use"]["u"]["delta"], {"@new": 17, "@old": -17})
        self.assertEqual(i.full("u", patch).paid, {"@new": 17})
        self.assertEqual(i.traces["u"].paid, {"@old": 17})

    def test_wide_replay_filters_by_exposure_not_only_factual_dependency(self):
        idx = load(*fanout(2000))
        review = idx.impact(["source", "source"])
        self.assertEqual(len(review["review_uses"]), 2000)
        self.assertEqual(len(review["recheck_alternative"]), 500)
        self.assertEqual(idx.propose([], scope=review["review_uses"])["by_use"], {})
        change = Split("original", (("@new", 1),))
        p = idx.propose([change], scope=review["review_uses"])
        self.assertFalse(p["posting_authority"])
        self.assertEqual(len(p["by_use"]), 20)
        self.assertEqual(idx.propose([change], scope=[])["by_use"], {})
        self.assertEqual(len(idx.propose([change], scope=["u0", "u0"])["by_use"]), 1)

    def test_contradiction_and_support(self):
        ff = [Fact("a"), Fact("b"), Fact("c"), Fact("d", (("a", "b"), ("c",))),
              Fact("e", (("d",),))]
        idx = load(ff, [], [])
        self.assertEqual(idx.impact(["a"])["recheck_alternative"], {"d"})
        self.assertEqual(idx.impact(["c", "a"])["needs_new_support"], {"d", "e"})
        self.assertEqual(idx.impact(["c", "a"]), idx.impact(["a", "c"]))

    def test_pins_reordering_missing_rows_and_collisions(self):
        f, s, u = chain(2)
        expected = pin(f, s, u)
        a = Cohort(f[::-1], s[::-1], u + u, expected=expected)
        self.assertEqual(a.traces["u"].paid["@old"], 17)
        for data in ((f, s, []), (f[:-1], s, u), (f, s[:-1], u),
                     (f, s, [*u, replace(u[0], units=18)])):
            with self.assertRaises(Incomplete):
                Cohort(*data, expected=expected)
        with self.assertRaises(Incomplete):
            a.propose([], scope=["unknown"])
        with self.assertRaises(Incomplete):
            a.impact(["unknown"])

    def test_cycles_unsupported_changes_and_gaps(self):
        with self.assertRaises(Incomplete):
            load([Fact("a", (("b",),)), Fact("b", (("a",),))], [], [])
        with self.assertRaises(Incomplete):
            load([], [Split("a", (("b", 1),)), Split("b", (("a", 1),))], [])
        with self.assertRaises(Incomplete):
            load([Fact("a", (("missing",),))], [], [])
        with self.assertRaises(Incomplete):
            load([], [Split("a", (("missing", 1),))], [])
        i = load(*chain(2))
        with self.assertRaises(Incomplete):
            i.propose([Split("s0", (("@recipient", 1),))], scope=["u"])
        with self.assertRaises(Incomplete):
            i.propose([Split("s2", (("@b", 1),), "account_order")], scope=["u"])

    def test_aggregate_rounding_is_not_per_use_rounding(self):
        s = [Split("root", (("@B", 1), ("@A", 1)))]
        i = load([Fact("r")], s, [Use(k, "r", "root", n) for k,n in
                                     (("u", 1), ("v", 1), ("aggregate", 2))])
        self.assertEqual(i.traces["u"].paid["@B"] + i.traces["v"].paid["@B"], 2)
        self.assertEqual(i.traces["aggregate"].paid["@B"], 1)
        j = load([Fact("r")], [replace(s[0], rounding="account_order")],
                 [Use("u", "r", "root", 1)])
        self.assertEqual(j.traces["u"].paid["@A"], 1)
        k = load([Fact("r")], [Split("root", (("@A", 99), ("@audit", 1)),
                                        "audit_residue")], [Use("u", "r", "root", 1)])
        self.assertEqual(k.traces["u"].paid["@audit"], 1)

    def test_randomized_diamond_reconvergence_and_rounding(self):
        rng = random.Random(731)
        for _ in range(250):
            def policy(k, targets):
                return Split(k, tuple((d, rng.randrange(1, 40)) for d in targets))
            rules = [policy("A", ("L", "R", "@fee")), policy("L", ("J", "@old")),
                     policy("R", ("J", "@fee")), policy("J", ("@y", "@z"))]
            patch = [policy("A", ("L", "R", "@fee")), policy("L", ("J", "@new")),
                     policy("J", ("@y", "@z"))]
            data = [Use("u", "f", "A", rng.randrange(0, 500)),
                    Use("v", "f", "R", rng.randrange(0, 500))]
            i = load([Fact("f")], rules, data)
            proposals = i.propose(patch, scope=["u", "v"])
            self.assertEqual(proposals, i.propose(patch[::-1], scope=["v", "u"]))
            for use in data:
                replayed = i.full(use.uid, patch).paid
                self.assertEqual(sum(replayed.values()), use.units)
                self.assertEqual(proposals["by_use"][use.uid]["delta"],
                                 diff(replayed, i.traces[use.uid].paid))


if __name__ == "__main__":
    unittest.main()
