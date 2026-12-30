#!/usr/bin/env python3
"""Export WWAP vector inputs and compare answers from any implementation."""

import argparse
import json
import sys
from pathlib import Path


VECTORS = Path(__file__).resolve().parent / "vectors"


def select(names):
    files = {f"{path.parent.name}/{path.stem}": path for path in sorted(VECTORS.glob("*/*.json"))}
    choices = set(files) | {key.split("/")[0] for key in files}
    unknown = set(names) - choices
    if unknown:
        raise ValueError("unknown selection: " + ", ".join(sorted(unknown)))
    return {key: path for key, path in files.items()
            if not names or key in names or key.split("/")[0] in names}


def split(path):
    """Keep all inputs, including shared records and the results of earlier actions."""
    group = json.loads(path.read_bytes())
    answers = {}
    for case in group["cases"]:
        key = case["id"]
        if key in answers:
            raise ValueError(f"duplicate case in {path.name}: {key}")
        if "steps" in case:
            answers[key] = [step.pop("expect") for step in case["steps"]]
        else:
            answers[key] = case.pop("expect")
    return group, answers


def unique(pairs):
    obj = {}
    for name, value in pairs:
        if name in obj:
            raise ValueError(f"duplicate JSON member: {name}")
        obj[name] = value
    return obj


# These groups explicitly leave the order of one result field free.
FREE_ORDER = {"mesh/copies": "key_ids", "mesh/heads": "listed", "mesh/timers": "before_the_lookup"}


def exact(value, group=None):
    if field := FREE_ORDER.get(group):
        def ordered(row):
            items = row.get(field) if isinstance(row, dict) else None
            if isinstance(items, list) and all(isinstance(item, str) for item in items):
                return {**row, field: sorted(items)}
            return row

        value = [ordered(step) for step in value] if isinstance(value, list) else ordered(value)
    # Python equality would accept true in place of 1, including inside a step.
    return json.dumps(value, sort_keys=True, allow_nan=False)


def score(files, answers):
    if not isinstance(answers, dict) or answers.keys() - files.keys():
        raise ValueError("expected an object keyed by selected document/group")
    totals = {"pass": 0, "fail": 0, "unsupported": 0}
    groups = {}
    for name, path in files.items():
        _, wanted = split(path)
        given = answers.get(name, {})
        if not isinstance(given, dict) or given.keys() - wanted.keys():
            raise ValueError(f"{name}: expected an object keyed by known case IDs")
        failed = [key for key in wanted if key in given and exact(given[key], name) != exact(wanted[key], name)]
        missing = [key for key in wanted if key not in given]
        counts = {"pass": len(given) - len(failed), "fail": len(failed), "unsupported": len(missing)}
        groups[name] = dict(counts, failed_ids=failed, unsupported_ids=missing)
        for key in totals:
            totals[key] += counts[key]
    return dict(totals, groups=groups)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["list", "export", "score"])
    parser.add_argument("groups", nargs="*", help="documents or document/group names (default: all)")
    args = parser.parse_args()
    try:
        files = select(args.groups)
        if not files:
            raise ValueError("no vector groups found")
        if args.action == "list":
            print(*files, sep="\n")
        elif args.action == "export":
            print(json.dumps({name: split(path)[0] for name, path in files.items()}))
        else:
            result = score(files, json.load(sys.stdin.buffer, object_pairs_hook=unique))
            print(json.dumps(result))
            return int(bool(result["fail"] or result["unsupported"]))
    except (ValueError, OSError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    sys.exit(main())
