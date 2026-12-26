"""CORE-104 shared controls. Independent of SDK imports and network access."""
from itertools import permutations
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs/proposals/service-discovery"
CASES = json.loads((DOC / "vectors.json").read_text())
SUPPLEMENT = json.loads((DOC / "inference-vectors.json").read_text())
if CASES.keys() & SUPPLEMENT.keys() or set(SUPPLEMENT) != {"inference"}:
    raise ValueError("The tenth case must extend the original nine without replacing one")
CASES.update(SUPPLEMENT)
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
    "inference": ("executions_through_retry", 1, 2),
}


class SharedControls(unittest.TestCase):
    def test_profile_and_matrix(self):
        self.assertEqual(CASES.keys(), DISCRIMINATORS.keys())
        doc = (DOC / "CONFORMANCE.md").read_text() + (DOC / "INFERENCE.md").read_text()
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

    def test_inference_evidence_matches_the_generated_examination(self):
        suite = ROOT / "conformance/independent-implementation/inference"
        with tempfile.TemporaryDirectory() as temp:
            inputs = Path(temp) / "inputs"
            subprocess.run([sys.executable, "-B", str(suite / "examine.py"),
                            "--export", str(inputs)], check=True)
            data = (inputs / "cases.json").read_bytes()
        cases = json.loads(data)["cases"]
        self.assertEqual(len(cases), 74)
        self.assertEqual(len({c["id"] for c in cases}), len(cases))
        self.assertEqual(sum(c["op"] == "directory.run" for c in cases), 20)
        evidence = (suite / "results.json").read_bytes()
        runs = json.loads((suite / "runs.json").read_text())
        self.assertEqual(runs["cross_language"]["digest"],
                         "sha256:" + hashlib.sha256(evidence).hexdigest())
        result = json.loads(evidence)
        self.assertEqual(result["inputs"]["fixtures"], [
            {"file": "cases.json", "sha256": hashlib.sha256(data).hexdigest(),
             "case_count": len(cases)}])
        for section in ("examiner", "specification"):
            for path, digest in result[section]["additional_files"].items():
                self.assertEqual(hashlib.sha256((ROOT / path).read_bytes()).hexdigest(), digest)
        for key, value in {"total_cases": 74, "pass": 188, "handover_pass": 80, "exit_code": 0,
                           "fail": 0, "unsupported": 0, "open": 0, "disagreements": 0,
                           "skipped": 0, "handover_fail": 0, "handover_unsupported": 0}.items():
            self.assertEqual(result["summary"][key], value, key)

    def test_inference_amount_and_scope(self):
        row = CASES["inference"]["examples"]["MATCH"]
        self.assertEqual(row["asset_id"], "MEMBER-CREDIT")
        n = row["input_tokens"] * 1_800_000 + row["output_tokens"] * 5_750_000
        self.assertEqual(divmod(n, 1_000_000), (row["debited_microcredits"], 0))
        self.assertEqual(row["ceiling_microcredits"] - row["debited_microcredits"], 20_500)
        self.assertEqual(row["job_id"], row["reconciled_job_id"])
        self.assertEqual(row["job_id"], row["debited_job_id"])
        self.assertEqual(row["lease_id"], row["released_lease_id"])
        self.assertEqual(row["delivered_result"], row["useful_result"])
        self.assertIs(row["enclave_verified"], True)
        self.assertEqual(row["fallback_attempts"], 0)
        for field in ("leases_granted", "releases_through_retry", "debits_through_retry"):
            self.assertEqual(row[field], 1)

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
