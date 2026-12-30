"""Exercise the command line against published input, including multi-step cases."""

import io
import json
import subprocess
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch


HERE = Path(__file__).resolve().parent


def run(*args, data=""):
    return subprocess.run([sys.executable, "-I", "-B", HERE / "conformance.py", *args],
                          input=data, capture_output=True, text=True)


class Conformance(unittest.TestCase):
    def test_reference_receives_only_inputs(self):
        with patch.object(sys, "path", [str(HERE), *sys.path]):
            import check

        observed = []

        def inspect(case, records):
            self.assertNotIn("expect", case)
            for step in case.get("steps", []):
                self.assertNotIn("expect", step)
                if "also" in step:
                    observed.append((step["do"], step["also"]))
            return None

        for name in ("books", "members", "rescues", "transfers", "clearing"):
            with patch.dict(check.DOCUMENTS["ledger"], {name: (inspect, [])}), redirect_stdout(io.StringIO()):
                self.assertEqual(check.run("ledger", name), 0)
        self.assertEqual(set(observed), {("enter", "rows"), ("enter-at", "outside"),
                                        ("propose", "note"), ("confirm", "note")})

    def test_reference_uses_the_same_json_types(self):
        with patch.object(sys, "path", [str(HERE), *sys.path]):
            import check

        def invalid_type(case, records):
            return {"valid": 1} if case["id"] == "slh-dsa-shake-128f" else None

        with patch.dict(check.DOCUMENTS["core"], {"signatures": (invalid_type, [])}), redirect_stdout(io.StringIO()):
            self.assertEqual(check.run("core", "signatures"), 1)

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

    def test_only_the_named_lists_allow_a_different_order(self):
        examples = [
            ("copies", "each-copy-is-spoiled-elsewhere", "key_ids", True),
            ("heads", "root-tile-of-a-wrong-length", "listed", True),
            ("timers", "a-contact-elsewhere-gets-no-first-offer", "before_the_lookup", True),
            ("timers", "the-first-turn-offers-before-it-looks", "after_the_lookup", False),
        ]
        for group, name, field, free in examples:
            with self.subTest(group=group, field=field):
                path = HERE / "vectors" / "mesh" / (group + ".json")
                cases = json.loads(path.read_bytes())["cases"]
                case = next(c for c in cases if c["id"] == name)
                answer = [s["expect"] for s in case["steps"]] if "steps" in case else case["expect"]
                result = answer[-1] if isinstance(answer, list) else answer
                items = result[field]
                self.assertEqual(len(set(items)), 2)

                def passes():
                    selected = "mesh/" + group
                    report = run("score", selected, data=json.dumps({selected: {name: answer}}))
                    return json.loads(report.stdout)["pass"]

                items.reverse()
                self.assertEqual(passes(), int(free))
                if isinstance(answer, list):
                    answer.reverse()
                    self.assertEqual(passes(), 0)
                    answer.reverse()
                items[0] = items[1]
                self.assertEqual(passes(), 0)
                items.pop()
                self.assertEqual(passes(), 0)

    def test_bad_selection_or_answers(self):
        self.assertEqual(run("export", "core/typo").returncode, 2)
        for text in ('{', '{"trade/shares":{}}', '{"core/conversions":{"typo":null}}',
                     '{"core/conversions":{},"core/conversions":{}}'):
            self.assertEqual(run("score", "core/conversions", data=text).returncode, 2)


if __name__ == "__main__":
    unittest.main()
