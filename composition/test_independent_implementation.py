"""CORE-105 permanent checks. They need no SDK, no Go compiler and no network.

They keep the examination suite, its reports and its claims together: the fixtures
come from the text, the runner notices planted faults, each confirmed discrepancy
has a case, and no level in the matrix is higher than its evidence.
"""
import hashlib
import json
from pathlib import Path
import re
import shlex
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SUITE = ROOT / "conformance/independent-implementation"
REPORT = SUITE / "reports/core-104"
FILES = ("canonical", "offer", "signature", "directory", "evidence", "cases")


def cases():
    found = {}
    for name in FILES:
        data = json.loads((SUITE / f"fixtures/{name}.json").read_text(encoding="utf-8"))
        for case in data if isinstance(data, list) else data["cases"]:
            assert case["id"] not in found, case["id"]
            found[case["id"]] = case
    return found


def run(*command):
    done = subprocess.run([sys.executable, "-B", *command], cwd=ROOT, capture_output=True, text=True)
    if done.returncode:
        raise AssertionError(done.stdout[-3000:] + done.stderr[-3000:])


class IndependentImplementation(unittest.TestCase):
    def test_fixtures_come_from_the_text(self):
        run(SUITE / "fixtures/make.py", "--check")

    def test_schemas_and_examples(self):
        run(SUITE / "runners/check_schemas.py")

    def test_runner_notices_planted_faults(self):
        run(SUITE / "runners/selftest.py")

    def test_generated_inputs_show_a_difference(self):
        program = "import json,sys\nfor line in sys.stdin: print(json.dumps({'id': json.loads(line)['id'], 'status': 'refused', 'class': sys.argv[1]}), flush=True)"
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "program.py"
            path.write_text(program, encoding="utf-8")

            def compare(*classes):
                command = [sys.executable, "-B", SUITE / "runners/differential.py", "--count", "20", "--show", "0"]
                for number, name in enumerate(classes):
                    command += ["--impl", f"p{number}={shlex.join([sys.executable, str(path), name])}"]
                return subprocess.run(command, cwd=ROOT, capture_output=True, text=True).returncode

            self.assertEqual(compare("MALFORMED", "MALFORMED"), 0)
            self.assertEqual(compare("MALFORMED", "UNSUPPORTED"), 1)

    def test_no_level_without_evidence(self):
        run(SUITE / "runners/matrix.py", "--check")

    def test_a_level_without_its_kind_of_evidence_is_refused(self):
        sys.path.insert(0, str(SUITE / "runners"))
        import matrix
        base = "conformance/independent-implementation/reports/core-104/"
        result = json.loads((REPORT / "CROSS-IMPLEMENTATION-RESULTS.json").read_text(encoding="utf-8"))
        both = [base + "declarations/go.json", base + "declarations/python.json"]
        good = {"id": "X", "area": "x", "capability": "x", "source": "README.md", "level": "L3", "operators": "one",
                "implementations": ["wwaa-sdk", "wwap-go"], "native_library": "none", "gap": "x", "operations": ["directory.run"],
                "evidence": [base + "CROSS-IMPLEMENTATION-RESULTS.json", *both]}
        matrix.check({"rows": [good]})
        false = [{"level": "L0", "source": "nowhere.md"}, {"level": "L1", "source": ""}, {"gap": ""},
                 {"level": "L2", "evidence": ["README.md"]}, {"level": "L2", "implementations": []},
                 {"implementations": ["wwaa-sdk"]}, {"evidence": both}, {"evidence": good["evidence"][:2]},
                 {"operations": ["quote.accept"]}, {"level": "L4", "operators": "two"}, {"level": "L5", "operators": "two"}]
        for change in false:
            with self.subTest(change), self.assertRaises(ValueError):
                matrix.check({"rows": [good | change]})
        with tempfile.NamedTemporaryFile("w", suffix=".json", dir=REPORT) as file:
            first, *others = result["handovers"]
            for bad in ({"results": [r for r in result["results"] if r["signer"] != "wwap-go"]},
                        {"handovers": []}, {"handovers": [first | {"outcome": "fail"}, *others]}):
                file.seek(0)
                file.truncate()
                json.dump(result | bad, file)
                file.flush()
                with self.subTest(list(bad)), self.assertRaises(ValueError):
                    matrix.check({"rows": [good | {"evidence": [base + Path(file.name).name, *both]}]})

    def test_published_result_belongs_to_these_fixtures(self):
        path = REPORT / "CROSS-IMPLEMENTATION-RESULTS.json"
        run(SUITE / "runners/check_schemas.py", SUITE / "examination-result.schema.json", path)
        result = json.loads(path.read_text(encoding="utf-8"))
        for item in result["inputs"]["fixtures"]:
            data = (SUITE / "fixtures" / item["file"]).read_bytes()
            self.assertEqual(item["sha256"], hashlib.sha256(data).hexdigest(), item["file"])
        self.assertEqual({r["case_id"] for r in result["results"]}, set(cases()))
        self.assertEqual({r["outcome"] for r in result["results"] + result["handovers"]}, {"pass"})
        self.assertEqual(result["summary"]["exit_code"], 0)

    def test_each_discrepancy_has_a_case(self):
        tagged = {c["regression"] for c in cases().values() if "regression" in c}
        text = (REPORT / "CROSS-IMPLEMENTATION-DISCREPANCIES.md").read_text(encoding="utf-8")
        self.assertEqual(set(re.findall(r"^\| (XD-\d{3}) \|", text, re.M)), tagged)

    def test_generated_inputs_leave_no_difference(self):
        report = json.loads((REPORT / "differential.json").read_text(encoding="utf-8"))
        self.assertEqual(report["schema"], "WWAA-IMPL-DIFFERENTIAL-SUMMARY/0.1")
        self.assertGreater(report["first"]["disagreements"], 0)
        self.assertTrue(report["final"])
        for run_ in report["final"]:
            self.assertEqual(run_["disagreements"], 0, run_["seed"])

    def test_reports_name_real_cases(self):
        known = set(cases()) | {"BAS-001", "BAS-002"}
        for path in REPORT.glob("*.md"):
            named = set(re.findall(r"`((?:CAN|OFF|SIG|DIR|EVD|CAS|BAS)-\d{3})`", path.read_text(encoding="utf-8")))
            self.assertLessEqual(named, known, path.name)

    def test_declarations(self):
        schema = SUITE / "independence-declaration.schema.json"
        found = sorted((REPORT / "declarations").glob("*.json"))
        self.assertGreaterEqual(len(found), 2)
        for path in found:
            run(SUITE / "runners/check_schemas.py", schema, path)

    def test_every_ambiguity_is_answered(self):
        text = (REPORT / "SPECIFICATION-AMBIGUITY-REGISTER.md").read_text(encoding="utf-8")
        self.assertEqual(re.findall(r"^\| (AMB-\d{3}) \|", text, re.M), [f"AMB-{n:03d}" for n in range(1, 40)])


if __name__ == "__main__":
    unittest.main()
