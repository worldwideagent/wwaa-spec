"""CORE-103, one consultation and one queued correction, in memory.

The observer gets the test scheduler's order and complete snapshots of the
modeled effects. No actual publisher, ledger or independent operator is tested.
"""
from itertools import permutations
import unittest


SHARE = 7
EVENTS = ("withdraw", "grant", "publish", "receipt", "receipt", "settle")


def exercise(schedule, fault=None):
    # A paid use of the first answer has already earned and reserved one share.
    # The correction needs its own grant AND continued source eligibility.
    sources = ["accepted"]
    grants = {"first"}
    releases = []
    accruals = ["use-1"]
    reserve, paid = SHARE, 0
    for event in schedule:
        if event == "withdraw":
            sources.append("withdrawn")
            if fault == "drop reserve":
                reserve = 0
        elif event == "grant":
            grants.add("correction")
        elif event == "publish":
            if "correction" in grants and (sources[-1] == "accepted" or fault == "stale"):
                releases.append("correction")
        elif event == "receipt":
            if "use-1" not in accruals or fault == "duplicate":
                accruals.append("use-1")
        elif event == "settle":
            paid += reserve
            reserve = 0
        else:
            raise ValueError(event)
        yield tuple(sources), tuple(releases), tuple(accruals), reserve, paid


class Withdrawal(unittest.TestCase):
    def observe(self, schedule, snapshots):
        # Reconstruct the permitted effect at each prefix using only the
        # external event order, never the writer's decisions or return codes.
        for n, snapshot in enumerate(snapshots, 1):
            prefix = schedule[:n]
            history, releases, accruals, reserve, paid = snapshot
            expected = ("accepted", "withdrawn") if "withdraw" in prefix else ("accepted",)
            self.assertEqual(history, expected, prefix)
            before = prefix[:prefix.index("publish")] if "publish" in prefix else ()
            eligible = "grant" in before and "withdraw" not in before
            self.assertEqual(releases, ("correction",) if eligible else (), f"release {prefix}")
            self.assertEqual(accruals, ("use-1",), f"accrual {prefix}")
            amounts = (0, SHARE) if "settle" in prefix else (SHARE, 0)
            self.assertEqual((reserve, paid), amounts, f"funding {prefix}")
        self.assertEqual(len(snapshots), len(schedule))

    def test_composition(self):
        schedules = sorted(set(permutations(EVENTS)))
        self.assertEqual(len(schedules), 360)
        published = 0
        for schedule in schedules:
            snapshots = list(exercise(schedule))
            self.observe(schedule, snapshots)
            published += bool(snapshots[-1][1])
        self.assertEqual(published, 60)  # grant precedes publish precedes withdrawal

        # The same valid schedule must expose three distinct implementation errors.
        witness = ("grant", "withdraw", "publish", "receipt", "settle", "receipt")
        faults = {"drop reserve": "funding", "stale": "release", "duplicate": "accrual"}
        for fault, violation in faults.items():
            with self.subTest(fault=fault):
                snapshots = list(exercise(witness, fault))
                with self.assertRaisesRegex(AssertionError, violation):
                    self.observe(witness, snapshots)


if __name__ == "__main__":
    unittest.main()
