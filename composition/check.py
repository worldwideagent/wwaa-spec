"""Offline gate. Product mode requires local, exact, clean Git checkouts."""

import argparse
import copy
import hashlib
import json
import os
import re
import subprocess
import sys
from collections import Counter
from functools import lru_cache
from pathlib import Path

import journeys
import model
from inventory import BASE, ROOT, corpus, encode, git, snapshot
from register import (
    COLUMNS,
    PROGRAMS,
    compile_register,
    graph,
    impact,
    load_rows,
    read,
    report,
    review,
    validate,
)

SPEC = ROOT.parent
TIP = SPEC / "docs/v5.6.1"
MANDATORY = {"COMMERCE", "SPINE", "GATEWAY", "OPENSTAY", "RECONCILE", "RACE", "TENANT"}


def require(value, message):
    if not value:
        raise ValueError(message)


def reject(fn, *args):
    try:
        fn(*args)
    except ValueError:
        return
    raise ValueError("negative control escaped the gate")


@lru_cache(maxsize=256)
def source(path):
    return path.read_text().splitlines()


def manifests():
    require(
        hashlib.sha256((BASE / "SHA256SUMS").read_bytes()).hexdigest()
        == "7f55d1a92a8c58512b5c8cc9f171874b2a2d61f4af1728a02fb709ba231e87a7",
        "published v5.6 manifest changed",
    )
    for path in ROOT.glob("*.md"):
        for target in re.findall(r"\]\(([^)\s]+)\)", path.read_text()):
            if target.startswith("https://"):
                continue
            relative, _, anchor = target.partition("#")
            linked = (path.parent / relative).resolve() if relative else path
            require(SPEC in linked.parents and linked.is_file(), f"{path.name}: broken {target}")
            if anchor and anchor.startswith("L") and anchor[1:].isdigit():
                require(0 < int(anchor[1:]) <= len(source(linked)), target)
            elif anchor and linked.suffix == ".md":
                contents = source(linked)
                headings = {
                    re.sub(r"[^a-z0-9 -]", "", line.lstrip("# ").lower()).replace(" ", "-")
                    for line in contents
                    if line.startswith("#")
                }
                require(anchor in headings or f'<a id="{anchor}"></a>' in contents, target)
    for base in (BASE, TIP):
        for line in (base / "SHA256SUMS").read_text().splitlines():
            checksum, name = line.split("  ", 1)
            file = (base / name).resolve()
            require(base in file.parents and hashlib.sha256(file.read_bytes()).hexdigest() == checksum, name)
    require("CORE-101" in (TIP / "00-shared-contracts.md").read_text(), "missing CORE clause")
    chapter = (TIP / "40-commerce-closure-and-replacement.md").read_text()
    for letter in "abcdefghi":
        require('id="cls-t17-' + letter + '"' in chapter, "missing T17 anchor")


def fixtures():
    journeys.check()
    require(model.results() == read("model-results.json"), "bounded model results changed")
    stress = read("schedules.json")
    runs = stress["schedules"]
    require(len(runs) == stress["runs"] >= 100, "insufficient combined schedules")
    require(read("product-results.json").keys() == read("journeys.json").keys(), "missing product case")
    counts = {}
    for column in ("transactions", "payment", "winner", "single", "retry", "price"):
        counts[column] = dict(Counter(str(r[column]) for r in runs))
    require(counts == stress["distribution"], "stress counters differ from actual schedules")
    require(
        len(counts["transactions"]) == 6 and len(counts["payment"]) == 2,
        "missing decisive receipt ordering or payment outcome",
    )
    require({e["index"] for e in runs} == set(range(len(runs))), "lost schedule")
    for event in runs:
        require(event["winner"] in ("B", "C") and event["payment"] in ("XV", "VX"), "invalid winner")
        require(sorted(event["transactions"]) == ["B", "C", "R"], "missing contender")
        observed = event["observed"]
        require(
            "".join(item["worker"] for item in observed) == event["transactions"],
            "unrecorded broker serialization",
        )
        winners = []
        released = False
        for item in observed:
            if item["worker"] == "R":
                require(item["result"] == "COMMIT", "missing decisive admission")
                released = True
            elif item["result"] == "COMMIT":
                require(
                    released and item["generation"] == 1 and item["purchase"] == "RELEASED",
                    "premature admission or stale generation",
                )
                winners.append(item["worker"])
        require(winners == ([] if event["retry"] else [event["winner"]]), "winner mismatch")


def controls(rows, evidence, candidate, reqs):
    for key, change in (
        ("evidence", []),
        ("test_refs", ["sdk:tests/deleted.py"]),
        ("last_verified", {}),
        ("requirement_refs", ["CORE-404"]),
        ("owner", "undeclared"),
        ("production_qualified", True),
    ):
        bad = copy.deepcopy(rows)
        bad[0][key] = change
        reject(validate, bad, evidence, candidate, reqs)
    reject(validate, rows + rows[:1], evidence, candidate, reqs)
    bad = copy.deepcopy(evidence)
    bad["runs"]["SPINE"]["result"] = "failed"
    reject(validate, rows, bad, candidate, reqs)
    other = copy.deepcopy(candidate)
    other["sdk"]["paths"]["unregistered_worker.py"] = "added"
    reject(assert_inputs, candidate, other)
    require(
        impact([["one", "two", "x", "write"]], [["two", "three", "y", "read"]], [])
        == ["one", "three", "two"],
        "lost removed or transitive edge",
    )


def assert_inputs(expected, observed):
    require(expected == observed, "unreviewed handoff, revision, source, dependency or test change")


def artifacts():
    candidate, baseline, evidence = read("candidate.json"), read("baseline.json"), read("evidence.json")
    data = corpus()
    require(data == read("inventory.json"), "broken requirement index")
    require(
        baseline["sdk"]["revision"] == "eb05b1bf97fe6c431b3b8aed33f111bb1fcc11f8", "comparison source changed"
    )
    rows = compile_register(load_rows(), evidence)
    require(MANDATORY == PROGRAMS, "narrowed regression selection")
    workflow = SPEC / "ci/composition.yml"
    if not workflow.exists():
        workflow = SPEC / ".github/workflows/composition.yml"
    workflow_text = workflow.read_text()
    for revision in evidence["commits"].values():
        require("ref: " + revision in workflow_text, "workflow pin differs from evidence")
    for required in ("pull_request:", "composition/check.py full", "composition/check.py release"):
        require(required in workflow_text, f"required workflow check removed: {required}")
    validate(rows, evidence, candidate, data["identifiers"])
    controls(rows, evidence, candidate, data["identifiers"])
    changes = review(baseline, candidate)
    edges = graph(rows)
    require(len(set(r["interaction_id"] for r in rows)) == len(rows), "ID collision")
    schema = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "type": "array",
        "minItems": 27,
        "items": {
            "type": "object",
            "required": COLUMNS,
            "properties": {
                "interaction_id": {"pattern": "^CMP-[A-Z]+-[0-9]{3}$", "type": "string"},
                "bundle": {"enum": ["P0", "P1", "P2", "P3", "P4"]},
                "verification": {"enum": ["local-pass", "unverified"]},
                "requirement_refs": {"type": "array", "minItems": 1},
                "test_refs": {"type": "array", "minItems": 1},
            },
        },
    }
    return {
        "register.json": encode(rows),
        "register.schema.json": encode(schema),
        "graph.json": encode(edges),
        "changed.json": encode(changes),
        "REPORT.md": report(rows, edges, changes, candidate),
    }


def run(path, *cmd, env=None):
    subprocess.run(cmd, cwd=path, check=True, env=env)


def run_products(roots, mode):
    """Unknown impact expands to every supported local combination. No diff-based skip."""
    expected = read("candidate.json")
    for key, path in roots.items():
        require(not git(path, "status", "--porcelain", "--untracked-files=normal"), "dirty candidate " + key)
        require(git(path, "rev-parse", "HEAD").decode().strip() == expected[key]["revision"], "stale " + key)
    assert_inputs(expected, snapshot(roots, dict.fromkeys(roots, "HEAD")))
    sdk, poc = roots["sdk"], roots["poc"]
    actual = subprocess.check_output(
        [sys.executable, "-B", "composition/exercise_products.py"],
        cwd=SPEC,
        env=dict(os.environ, PYTHONPATH=str(sdk)),
    )
    require(json.loads(actual) == read("product-results.json"), "product observations drifted")
    if mode == "inputs":
        return
    env = dict(os.environ, WWAA_SDK_DIR=str(sdk))
    env.pop("PYTHONPATH", None)
    env.pop("PYTEST_ADDOPTS", None)
    env.pop("K", None)
    if mode == "stress":
        env["WWAA_CLS_T17_RUNS"] = str(max(10000, int(env.get("WWAA_CLS_T17_RUNS", 10000))))
        run(
            sdk,
            sys.executable,
            "-B",
            "-m",
            "pytest",
            "-p",
            "no:cacheprovider",
            "tests/test_commerce_t17.py::test_CLS_T17_combined_stress",
            env=env,
        )
        return
    run(sdk, sys.executable, "-B", "-m", "pytest", "-p", "no:cacheprovider", "-q", env=env)
    run(poc, "make", "docs-check", "checkout-check", "t17-check", env=dict(env, WWAA_SPEC_DIR=str(BASE)))
    if mode == "full":
        run(poc, "make", "contracts-check", "boundaries-static", "test-all", env=env)
    else:
        for wp in ["CLOSE", "A1", "NODE", "SPINE", "LEDGER", "0C"]:
            run(poc, "python3", "-B", "tools/wp_check.py", wp, "--no-ownership", env=env)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["fast", "render", "inputs", "affected", "full", "release", "stress"])
    parser.add_argument("--sdk", type=Path)
    parser.add_argument("--poc", type=Path)
    parser.add_argument("--previous", type=Path, help="review against a prior graph including deleted edges")
    args = parser.parse_args()
    manifests()
    fixtures()
    files = artifacts()
    for name, body in files.items():
        if args.mode == "render":
            (ROOT / name).write_text(body)
        else:
            require((ROOT / name).read_text() == body, f"stale or altered {name}")
    if args.mode != "render":
        run(SPEC, sys.executable, "-B", "composition/trace_requirements.py", "--check")
    rows, edges = read("register.json"), read("graph.json")
    if args.previous:
        prior = json.loads(args.previous.read_text())
        print("Resource impact", impact(prior, edges, []))
    print(
        f"Checked {len(rows)} boundaries and {len(edges)} links. Inventory checks do not qualify products.",
        flush=True,
    )
    if args.mode == "release":
        blocked = [r["interaction_id"] for r in rows if not r["production_qualified"]]
        require(not blocked, "No production evidence for " + ", ".join(blocked))
    if args.mode in {"inputs", "affected", "full", "stress"}:
        if not args.sdk or not args.poc:
            parser.error("Supply --sdk and --poc for product verification")
        run_products({"sdk": args.sdk.resolve(), "poc": args.poc.resolve()}, args.mode)


if __name__ == "__main__":
    main()
