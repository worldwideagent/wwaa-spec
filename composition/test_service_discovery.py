"""CORE-104 shared controls. Independent of SDK imports and network access."""
from itertools import permutations
import json
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs/proposals/service-discovery"
CASES = json.loads((DOC / "vectors.json").read_text())
DISCRIMINATORS = {
    "standing": ("reason", "OVER_CEILING", "UNRELATED_OUTAGE"),
    "memory": ("promotions", 0, 1),
    "discovery": ("selected_revision", 5, 4),
    "interop": ("admission", "REFUSED", "AUTHORIZED"),
    "payment": ("debits_through_retry", 1, 2),
    "commerce": ("replacement_grants_through_retry", 0, 1),
    "science": ("attribution_retained", True, False),
    "enterprise": ("writes_through_retry", 0, 1),
    "economics": ("adapter_units", 5, 10),
}


class SharedControls(unittest.TestCase):
    def test_profile_and_matrix(self):
        self.assertEqual(CASES.keys(), DISCRIMINATORS.keys())
        doc = (DOC / "CONFORMANCE.md").read_text()
        for slug, case in CASES.items():
            self.assertIn(f"\x60{slug}\x60", doc)
            self.assertIn(case["capability"], doc)
            self.assertEqual(case["slug"], slug)
            self.assertEqual(case["mode"], "synthetic_only")
            self.assertEqual(case["schema"], "WWAA-VERTICAL-EXAMPLE/0.1")
            required = case["required"]
            self.assertGreaterEqual(len({x["authority"] for x in required}), 2)
            self.assertEqual(len(required), len({x["field"] for x in required}))
        body = json.loads(re.search(r"`{3}json\n(.*?)\n`{3}", (DOC / "PROFILE.md").read_text(), re.S)[1])
        self.assertEqual(body["capability"], CASES["standing"]["capability"])
        self.assertEqual(body["effect"], "observe")
        self.assertEqual(body["rails"][0]["exponent"], 6)

    def test_contradiction_and_absence_preserve_the_other_inputs(self):
        for slug, (field, correct, wrong) in DISCRIMINATORS.items():
            with self.subTest(slug=slug):
                case = CASES[slug]
                scenarios = case["examples"]
                observed = scenarios["MATCH"]
                expected = {item["field"]: item["expected"] for item in case["required"]}
                self.assertEqual(json.dumps(observed, sort_keys=True), json.dumps(expected, sort_keys=True))
                self.assertIs(type(observed[field]), type(correct))
                self.assertEqual(observed[field], correct)
                self.assertEqual(scenarios["CONTRADICTION"], observed | {field: wrong})
                self.assertEqual(scenarios["INCONCLUSIVE"], observed | {field: None})

    def test_cause_and_disposition_are_separate(self):
        by_case = CASES["standing"]["examples"]
        for facts in by_case.values():
            self.assertTrue(facts["grant_live"])
            self.assertEqual(facts["postings_through_retry"], 0)
            self.assertEqual(facts["enforcement"], "REFUSED")
        self.assertEqual(len({facts["reason"] for facts in by_case.values()}), 3)

    def test_no_renewal_from_stale_mirrors(self):
        # Independent bounded model of one authority's sequenced catalog.
        for schedule in permutations(((1, "offer"), (2, "offer"), (2, "withdrawn"), (1, "offer"))):
            heads = set()
            high = 0
            for sequence, record in schedule:
                if sequence > high:
                    heads.clear()
                    high = sequence
                if sequence == high:
                    heads.add(record)
            self.assertNotEqual(heads, {"offer"})
            self.assertEqual(high, 2)

    def test_deduplicate_then_net_fees(self):
        # Same original work, one independently metered adapter use and two
        # retained fee revisions. Never count the underlying customer funds.
        row = CASES["economics"]["examples"]["MATCH"]
        self.assertEqual(row["funded_units"], row["service_units"] + row["adapter_units"])
        for order in permutations(((1, 100), (1, 100), (2, 60), (3, 0))):
            observed = {}
            for revision, net in order:
                observed[revision] = net
                contiguous = set(observed) == set(range(1, max(observed) + 1))
                credit = observed[max(observed)] if contiguous else 0
                self.assertLessEqual(credit, min(observed.values()))
            self.assertEqual(credit, 0)


if __name__ == "__main__":
    unittest.main()
