#!/usr/bin/env python3
"""Run the test vectors against the readable reference. Python 3.9 or later, no other software.

    python3 standard/check.py                   check every group
    python3 standard/check.py identities        check the groups with this name
    python3 standard/check.py trade core/forms  check one document and one group

Each document brings its own checks in tools/check_<document>.py. One that has a list UNTESTED there names in it
every requirement without a case, with the reason, and the list is printed when the whole document is checked.
"""

import importlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "tools"))
import conformance  # noqa: E402
import make_index  # noqa: E402
import wwap_core as core  # noqa: E402

MODULES = {folder: importlib.import_module("check_" + folder) for folder in sorted(os.listdir(os.path.join(HERE, "vectors"))) if os.path.isdir(os.path.join(HERE, "vectors", folder))}
DOCUMENTS = {folder: module.GROUPS for folder, module in MODULES.items()}


def run(document, name):
    function = DOCUMENTS[document][name][0]
    group = f"{document}/{name}"
    data, answers = conformance.split(conformance.VECTORS / (group + ".json"))
    failed = skipped = 0
    for case in data["cases"]:
        core.ALGORITHMS[:] = case.get("algorithms", ["shake256-512"])  # the digest algorithms that the reader of this case implements
        try:
            result = function(case, data.get("records", {}))
        except core.Refused as error:
            result = {"error": error.code}
        if result is None:
            skipped += 1
            continue
        wanted = answers[case["id"]]
        if conformance.exact(result, group) != conformance.exact(wanted, group):
            failed += 1
            print(f"FAIL {document}/{name}/{case['id']}: expected {json.dumps(wanted)[:300]}, got {json.dumps(result)[:300]}")
    passed = len(data["cases"]) - failed - skipped
    print(f"{document}/{name}: {passed} of {len(data['cases'])} cases agree" + (f", {skipped} unsupported" if skipped else ""))
    return failed


def untested(document):
    """Print the requirements without a case. One that has neither a case nor a reason is a failure, and so is a reason for one that has a case."""
    reasons = getattr(MODULES[document], "UNTESTED", None)
    if reasons is None:
        return 0
    with open(os.path.join(HERE, document + ".md"), encoding="utf-8") as file:
        wanted = re.findall(r"^\*\*([A-Z]{3}-[0-9]{3})\.\*\*", file.read(), re.MULTILINE)
    have = set()
    for name in DOCUMENTS[document]:
        with open(os.path.join(HERE, "vectors", document, name + ".json"), "rb") as file:
            have |= {rule for case in core.parse_file(file.read())["cases"] for rule in case["requirements"]}
    for rule in sorted(set(wanted) - have):
        print(f"{document}: {rule} has no case. {reasons.get(rule, 'FAIL, and no reason is given')}")
    wrong = sorted(rule for rule in reasons if rule in have or rule not in wanted)
    for rule in wrong:
        print(f"FAIL {document}: {rule} has a case or does not exist, and stands in the list of those without one")
    return len(set(wanted) - have - set(reasons)) + len(wrong)


if __name__ == "__main__":
    groups, chosen = [(d, n) for d in DOCUMENTS for n in DOCUMENTS[d]], sys.argv[1:]
    fits = lambda word, d, n: word in (d, n, d + "/" + n)
    unknown = [w for w in chosen if not any(fits(w, d, n) for d, n in groups)]
    if unknown:
        sys.exit("no such group: " + ", ".join(unknown))
    if not chosen:
        make_index.check()
    failed = sum(run(d, n) for d, n in groups if not chosen or any(fits(w, d, n) for w in chosen))
    sys.exit(1 if failed + sum(untested(d) for d in DOCUMENTS if not chosen or d in chosen) else 0)
