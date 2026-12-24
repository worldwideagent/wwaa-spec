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
        published = base + "CROSS-IMPLEMENTATION-RESULTS.json"
        go, python = base + "declarations/go-corrected.json", base + "declarations/python.json"
        good = {"id": "X", "area": "x", "capability": "x", "source": "README.md", "level": "L3", "operators": "one",
                "implementations": ["wwaa-sdk", "wwap-go"], "native_library": "none", "gap": "x", "operations": ["directory.run"],
                "evidence": [published, base + "differential.json", go, python]}
        matrix.check({"rows": [good]})
        elsewhere = "https://github.com/worldwideagent/wwaa/blob/"
        false = [{"level": "L0", "source": "nowhere.md"}, {"level": "L1", "source": ""}, {"gap": ""},
                 {"level": "L2", "evidence": ["README.md"]}, {"level": "L2", "implementations": []},
                 {"level": "L2", "evidence": ["https://nonexistent.invalid/test_fake.py"]},
                 {"level": "L2", "evidence": [elsewhere + "main/tests/test_services.py"]},
                 {"level": "L2", "evidence": [elsewhere + "0" * 40 + "/README.md"]},
                 {"level": "L2", "evidence": ["conformance/independent-implementation/qualification-matrix.json"]},
                 {"level": "L2", "evidence": ["composition/register.json"]},
                 {"implementations": ["wwaa-sdk"]}, {"evidence": [go, python]}, {"evidence": [published, go]},
                 {"evidence": [published, base + "declarations/go.json", python]},  # the first Go version
                 {"operations": ["quote.accept"]}, {"operations": []}, {"operators": "zero"}, {"operators": "none"},
                 {"operators": ["demo:a", "demo:b"]},
                 {"level": "L4"}, {"level": "L5"}]
        for change in false:
            with self.subTest(change), self.assertRaises(ValueError):
                matrix.check({"rows": [good | change]})

        # An L2 row with a test file needs a recorded run of that file, at that commit, for that program.
        runs = json.loads((REPORT / "core-104-conformance-results.json").read_text(encoding="utf-8"))
        listed = base + "core-104-conformance-results.json#"
        sdk = next(r["commit"] for r in runs["runs"] if r["id"] == "SDK-SUITE")
        openstay = next(r for r in runs["runs"] if r["id"] == "OPENSTAY-SUITE")
        inside = f"https://github.com/worldwideagent/wwaa-poc/blob/{openstay['commit']}/"
        tested = good | {"level": "L2", "implementations": ["wwaa-sdk"], "evidence": [f"{elsewhere}{sdk}/tests/test_services.py"],
                         "runs": [listed + "SDK-SUITE"]}
        matrix.check({"rows": [tested]})
        with tempfile.NamedTemporaryFile("w", prefix="test_", suffix=".py", dir=REPORT) as file:
            alone = base + Path(file.name).name
            for change in ({"runs": []}, {"runs": [listed + "GO-VET"]}, {"runs": [listed + "NOWHERE"]}, {"runs": [published + "#SDK-SUITE"]},
                           {"implementations": ["OpenStay"]}, {"evidence": [f"{elsewhere}{'0' * 40}/tests/test_services.py"]},
                           {"evidence": [f"{elsewhere}{sdk}/other/test_services.py"]}, {"evidence": [alone]}, {"operators": "none"},
                           {"evidence": [f"{elsewhere}{sdk}/tests/test_that_does_not_exist.py"]},
                           {"evidence": [alone], "implementations": ["wwaa-spec checks"], "runs": [listed + "SPEC-FAST"]},
                           {"evidence": [inside + openstay["failed_files"][0]], "implementations": ["OpenStay"], "runs": [listed + "OPENSTAY-SUITE"]}):
                with self.subTest(change), self.assertRaises(ValueError):
                    matrix.check({"rows": [tested | change]})

        def planted(document, *others, **change):
            with tempfile.NamedTemporaryFile("w", suffix=".json", dir=REPORT) as file:
                json.dump(document, file)
                file.flush()
                matrix.check({"rows": [good | {"evidence": [base + Path(file.name).name, *others]} | change]})

        tests = f"{elsewhere}{sdk}/tests/test_services.py"
        run_of = next(r for r in runs["runs"] if r["id"] == "SDK-SUITE")
        for change in ({"failed_files": ["tests/test_services.py"]}, {"counts": {"passed": 1, "failed": 10}},
                       {"counts": {"passed": 0}}, {"outcome": "fail"}, {"outcome": "not run"}, {"commit": "0" * 40}):
            with self.subTest(change), tempfile.NamedTemporaryFile("w", suffix=".json", dir=REPORT) as file:
                json.dump(runs | {"runs": [run_of | change]}, file)
                file.flush()
                for evidence in ([tests], [published, tests]):
                    with self.assertRaises(ValueError):
                        matrix.check({"rows": [tested | {"evidence": evidence, "runs": [base + Path(file.name).name + "#SDK-SUITE"]}]})

        first, *others = result["handovers"]
        planted(result, go, python)
        some = [r for r in result["results"] if r["op"] != "directory.run"]
        chosen = [r for r in result["results"] if r["case_id"] in ("DIR-001", "DIR-002")]
        for bad in ({"results": [r for r in result["results"] if r["signer"] != "wwap-go"]},
                    {"results": [r | {"signer": None} for r in result["results"]]}, {"results": some + chosen},
                    {"summary": result["summary"] | {"exit_code": 1}}, {"summary": result["summary"] | {"disagreements": 1}},
                    {"summary": result["summary"] | {"programs_without_pass": ["wwap-go"]}},
                    {"summary": result["summary"] | {"directions_without_pass": ["wwaa-sdk -> wwap-go"]}},
                    {"examiner": {k: v for k, v in result["examiner"].items() if k != "tool_digest"}},
                    {"examiner": result["examiner"] | {"tool_digest": "sha256:" + "0" * 64}},
                    {"inputs": {"fixtures": [f | {"sha256": "0" * 64} for f in result["inputs"]["fixtures"]]}},
                    *({"specification": result["specification"] | {key: "other"}} for key in result["specification"]),
                    {"implementations": [i | {"version": "9.9"} for i in result["implementations"]]}, {"schema": "other"},
                    {"inputs": {"fixtures": []}}, {"qualification": {"status": "withdrawn"}}, {"qualification": {"status": "contested"}},
                    *({"summary": result["summary"] | {key: 1}} for key in ("handover_fail", "handover_unsupported", "unsupported", "skipped", "open")),
                    {"results": [*result["results"], some[0] | {"outcome": "fail"}]},
                    {"implementations": [i | {"untested_operations": ["directory.run"]} for i in result["implementations"]]},
                    *({"implementations": [i | {"capabilities": i["capabilities"] | {key: []}} for i in result["implementations"]]}
                      for key in ("profiles", "auth_profiles", "operations")),
                    {"handovers": []}, {"handovers": [first | {"outcome": "fail"}, *others]},
                    {"handovers": [h | {"outcome": "not_examined"} for h in result["handovers"]]},
                    {"handovers": [h | {"signer": None} for h in result["handovers"]]}):
            with self.subTest(list(bad)), self.assertRaises(ValueError):
                planted(result | bad, go, python)
        with self.assertRaises(ValueError):  # also a lower level has to name the right text
            with tempfile.NamedTemporaryFile("w", suffix=".json", dir=REPORT) as file:
                json.dump(result | {"specification": result["specification"] | {"digest": "sha256:" + "0" * 64}}, file)
                file.flush()
                matrix.check({"rows": [good | {"level": "L2", "evidence": [base + Path(file.name).name]}]})
        own = json.loads((REPORT / "declarations/go-corrected.json").read_text(encoding="utf-8"))
        planted(own, published, python)
        for change in ({"consulted_other_implementation": True}, {"first_result_preserved": False}):
            with self.subTest(change), self.assertRaises(ValueError):
                planted(own | {"independent_phase": own["independent_phase"] | change}, published, python)
        with self.assertRaises(ValueError):  # two declarations for one version
            planted(own, published, go, python)
        agreed = json.loads((REPORT / "differential.json").read_text(encoding="utf-8"))["final"][0]
        planted({"final": [agreed]}, published, go, python)
        for final in ([], [agreed | {"disagreements": 1}], [agreed | {"count": 0}], [agreed | {"programs": {"a": "1", "b": "1"}}]):
            for level in ("L2", "L3"):
                with self.subTest(final=final, level=level), self.assertRaises(ValueError):
                    planted({"final": final}, published, go, python, level=level)

    def test_published_result_belongs_to_these_fixtures(self):
        path = REPORT / "CROSS-IMPLEMENTATION-RESULTS.json"
        run(SUITE / "runners/check_schemas.py", SUITE / "examination-result.schema.json", path)
        result = json.loads(path.read_text(encoding="utf-8"))
        for item in result["inputs"]["fixtures"]:
            data = (SUITE / "fixtures" / item["file"]).read_bytes()
            self.assertEqual(item["sha256"], hashlib.sha256(data).hexdigest(), item["file"])
        self.assertEqual({r["case_id"] for r in result["results"]}, set(cases()))
        self.assertEqual({r["outcome"] for r in result["results"]}, {"pass"})
        self.assertLessEqual({h["outcome"] for h in result["handovers"]}, {"pass", "not_examined"})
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
