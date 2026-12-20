"""Run with Python 3.9+ and jsonschema 4.18+. Structural tests only."""

from datetime import date
import json
from pathlib import Path
import sys

from jsonschema import Draft202012Validator, FormatChecker

HERE = Path(__file__).resolve().parent


def distinct_members(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f"Duplicate JSON member {key!r}")
        obj[key] = value
    return obj


def read(name):
    source = (HERE / name).read_text(encoding="utf-8")
    return json.loads(source, object_pairs_hook=distinct_members)


# Some installations lack date-time format support. The schema's pattern
# checks the time and zone. This callback adds calendar validation.
formats = FormatChecker()


@formats.checks("date-time", raises=ValueError)
def real_date(value):
    if not isinstance(value, str):
        return True
    date.fromisoformat(value[:10])
    return True


def main():
    schema = read("receipt.schema.json")
    Draft202012Validator.check_schema(schema)
    verifier = Draft202012Validator(schema, format_checker=formats)
    positives, negatives = read("valid.json"), read("invalid.json")
    faults = []
    seen = set()
    for valid, cases in ((True, positives), (False, negatives)):
        for case in cases:
            name = case["case"]
            if name in seen:
                raise ValueError(f"Duplicate case {name!r}")
            seen.add(name)
            errors = list(verifier.iter_errors(case["receipt"]))
            if valid and errors:
                faults.append(f"{name} unexpectedly failed: {errors[0].message}")
            if not valid:
                expected = case["expected_keyword"]
                got = [err.validator for err in errors]
                if expected not in got:
                    faults.append(f"{name} expected {expected}, observed {got}")
    if not positives or not negatives:
        faults.append("Both valid and invalid fixtures are required.")
    if faults:
        print("\n".join(faults), file=sys.stderr)
        return 1
    print(f"PASS: {len(positives)} accepted, {len(negatives)} rejected as expected.")
    print("Structural checks only. No signature, authority or execution verification.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
