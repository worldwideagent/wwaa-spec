"""Exercise the command line against published input, including multi-step cases."""

import json
import subprocess
import sys
import unittest
from pathlib import Path


HERE = Path(__file__).resolve().parent


def run(*args, data=""):
    return subprocess.run([sys.executable, "-I", "-B", HERE / "conformance.py", *args],
                          input=data, capture_output=True, text=True)


class Conformance(unittest.TestCase):
    def test_vector_index(self):
        result = subprocess.run([sys.executable, "-I", "-B", HERE / "tools" / "make_index.py", "--check"],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_example(self):
        group = "core/conversions"
        inputs = run("export", group)
        self.assertNotIn('"expect"', inputs.stdout)
        example = subprocess.run([sys.executable, "-I", "-B", HERE / "examples/conversions.py"],
                                 input=inputs.stdout, capture_output=True, text=True, check=True)
        report = run("score", group, data=example.stdout)
        self.assertEqual(report.returncode, 0, report.stderr)
        self.assertEqual(json.loads(report.stdout)["pass"], 9)

    def test_steps_types_and_missing_answers(self):
        groups = ("core/signatures", "trade/reservations")
        exported = run("export", *groups)
        self.assertNotIn('"expect"', exported.stdout)
        cases = json.loads(exported.stdout)[groups[1]]["cases"]
        self.assertEqual(cases[0]["steps"][0]["result"], "committed")
        answers = {groups[0]: {"slh-dsa-shake-128f": {"valid": 1}},
                   groups[1]: {"committed": [{"state": "reduced", "answers": {}}] * 2}}
        report = run("score", *groups, data=json.dumps(answers))
        self.assertEqual(report.returncode, 1)
        result = json.loads(report.stdout)
        self.assertEqual((result["pass"], result["fail"], result["unsupported"]), (1, 1, 24))
        self.assertEqual(result["groups"][groups[0]]["failed_ids"], ["slh-dsa-shake-128f"])
        self.assertEqual(run("score", *groups, data="{}").returncode, 1)

    def test_bad_selection_or_answers(self):
        self.assertEqual(run("export", "core/typo").returncode, 2)
        for text in ('{', '{"trade/shares":{}}', '{"core/conversions":{"typo":null}}',
                     '{"core/conversions":{},"core/conversions":{}}'):
            self.assertEqual(run("score", "core/conversions", data=text).returncode, 2)


if __name__ == "__main__":
    unittest.main()
