#!/usr/bin/env python3
"""Run the test vectors against the readable reference. Python 3.9 or later, no other software.

    python3 standard/check.py                   check every group
    python3 standard/check.py identities        check the groups with this name
    python3 standard/check.py trade core/forms  check one document and one group

Each document brings its own checks in tools/check_<document>.py.
"""

import importlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "tools"))
import wwap_core as core  # noqa: E402

DOCUMENTS = {folder: importlib.import_module("check_" + folder).GROUPS for folder in sorted(os.listdir(os.path.join(HERE, "vectors"))) if os.path.isdir(os.path.join(HERE, "vectors", folder))}


def run(document, name):
    function = DOCUMENTS[document][name][0]
    with open(os.path.join(HERE, "vectors", document, name + ".json"), "rb") as file:
        data = core.parse_file(file.read())
    failed = skipped = 0
    for case in data["cases"]:
        try:
            result = function(case, data.get("records", {}))
        except core.Refused as error:
            result = {"error": error.code}
        if result is None:
            skipped += 1
            continue
        wanted = [step["expect"] for step in case["steps"]] if "steps" in case else case["expect"]
        if result != wanted:
            failed += 1
            print(f"FAIL {document}/{name}/{case['id']}: expected {json.dumps(wanted)[:300]}, got {json.dumps(result)[:300]}")
    print(f"{document}/{name}: {len(data['cases']) - failed} of {len(data['cases'])} cases agree" + (f", {skipped} of them not checked here" if skipped else ""))
    return failed


if __name__ == "__main__":
    groups, chosen = [(d, n) for d in DOCUMENTS for n in DOCUMENTS[d]], sys.argv[1:]
    fits = lambda word, d, n: word in (d, n, d + "/" + n)
    unknown = [w for w in chosen if not any(fits(w, d, n) for d, n in groups)]
    if unknown:
        sys.exit("no such group: " + ", ".join(unknown))
    sys.exit(1 if sum(run(d, n) for d, n in groups if not chosen or any(fits(w, d, n) for w in chosen)) else 0)
