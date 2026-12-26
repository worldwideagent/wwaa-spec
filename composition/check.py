"""Offline gate. Product mode requires local, exact, clean Git checkouts."""

import argparse
import copy
import hashlib
import json
import os
import random
import re
import subprocess
import sys
from collections import Counter
from functools import lru_cache
from pathlib import Path

import boundaries
import economic_checks
import journeys
import model
import product_checks
from inventory import BASE, PUBLISHED, ROOT, corpus, encode, git, snapshot
from register import (
    COLUMNS,
    PROGRAMS,
    REPOS,
    compile_register,
    graph,
    impact,
    load_rows,
    local_review,
    read,
    report,
    review,
    validate,
)

SPEC = ROOT.parent
TIP = SPEC / "docs/v5.6.2"
MANDATORY = {"COMMERCE", "SPINE", "GATEWAY", "OPENSTAY", "RECONCILE", "RACE", "TENANT", "LOCAL"}


MANDATORY |= {
    "ROYALTY",
    "RIGHTS",
    "ROUTE",
    "WORKFLOW",
    "COMPUTE",
    "CLEAR",
    "HOLD",
    "TRUST",
    "BORDER",
    "EXIT",
    "CLIENT",
    "IDENTITY",
    "MIGRATION",
}
MODEL_ONLY = {"ATTEST", "BRANCH", "CUSTODY", "PHYSICAL", "CARE", "STEWARDSHIP", "ARCHIVE"}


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
    proposal = SPEC / "docs/proposals/temporal-standing"
    reliance = proposal.parent / "evidence-reliance"
    entries = [reliance / f"{name}.md" for name in
               ("README", "INTEGRATION", "MATRIX", "RESEARCH", "CONFORMANCE")]
    entries.extend(proposal.parent / "service-discovery" / f"{name}.md" for name in
                   ("README", "PROFILE", "CONFORMANCE", "INFERENCE"))
    entries.extend((proposal.parent / "independent-implementation").glob("*.md"))
    entries.extend((SPEC / "conformance/independent-implementation").rglob("*.md"))
    for path in [*ROOT.glob("*.md"), *entries, proposal / "README.md", proposal / "CONFORMANCE.md",
                 ROOT / "downstream" / "EXCHANGE.md"]:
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
    require(
        hashlib.sha256((TIP / "SHA256SUMS").read_bytes()).hexdigest()
        == "03906e4cefda0df88783df0f87a95118762c4d6b113b3e2cf31b6d8cc69ab9d6",
        "v5.6.2 economic review changed, review the new edition before repinning",
    )
    parent = SPEC / "docs/v5.6.1"
    require(
        hashlib.sha256((parent / "SHA256SUMS").read_bytes()).hexdigest()
        == "cace9f3ebca8540fa39cb3a7e0a468af460f862dee28d5e023082ffed86b0ab3",
        "historical composition review changed",
    )
    for base in (BASE, parent, TIP, SPEC / "docs/v5.6.3"):
        for line in (base / "SHA256SUMS").read_text().splitlines():
            checksum, name = line.split("  ", 1)
            file = (base / name).resolve()
            require(base in file.parents and hashlib.sha256(file.read_bytes()).hexdigest() == checksum, name)
    chapter = (TIP / "wwaa-master-specification-v5.6.2.md").read_text()
    require("CORE-101" in chapter, "missing CORE clause")
    for letter in "abcdefghi":
        require('id="cls-t17-' + letter + '"' in chapter, "missing T17 anchor")


def fixtures():
    journeys.check()
    require(model.results() == read("model-results.json"), "bounded model results changed")
    check_products(read("product-results.json"), read("journeys.json"))
    check_schedules(read("schedules.json"))


def check_products(results, vectors):
    """Check measured fields against the independent contract at each prefix.

    These floors describe the subset documented in PRODUCTS.md. A structural
    check cannot establish that a product ran. The exact rerun remains below.
    """
    minimum = {
        "JNY-01": (11, 18),
        "JNY-02": (11, 14),
        "JNY-03": (7, 13),
        "JNY-04": (8, 9),
        "JNY-05": (6, 10),
        "JNY-06": (6, 9),
        "JNY-07": (7, 9),
    }
    require(results.keys() == vectors.keys() == minimum.keys(), "missing product case")
    for name, result in results.items():
        expected = vectors[name]
        records = result.get("observations")
        steps, checks = minimum[name]
        require(isinstance(records, list) and len(records) >= steps, f"{name}: missing observations")
        require(
            result.get("scope")
            == "selected SDK component observations and local analogues only, see PRODUCTS.md",
            f"{name}: unsupported scope",
        )
        state = expected["initial"].copy()
        cursor, fields, skipped = 0, 0, []
        for event, changes in expected["steps"]:
            state.update(changes)
            if cursor == len(records) or records[cursor].get("event") != event:
                skipped.append(event)
                continue
            row = records[cursor]
            values, method = row.get("checked"), row.get("evidence")
            require(isinstance(method, str) and method.strip(), f"{name}: missing method at {event}")
            require(isinstance(values, dict) and values, f"{name}: no checked field at {event}")
            for field, value in values.items():
                # JSON distinguishes boolean flags from integer balances.
                require(
                    field in state and encode(value) == encode(state[field]),
                    f"{name}: wrong {field} at {event}",
                )
            require(
                row.get("unmeasured_changes") == sorted(set(changes) - set(values)),
                f"{name}: concealed changes at {event}",
            )
            fields += len(values)
            cursor += 1
        require(
            cursor == len(records) and fields >= checks and result.get("unobserved_events") == skipped,
            f"{name}: missing checks, duplicate event or incorrect observation order",
        )


def check_schedules(stress):
    runs = stress["schedules"]
    require(type(stress.get("seed")) is int and type(stress.get("runs")) is int, "invalid seed or count")
    require(len(runs) == stress["runs"] >= 100, "insufficient combined schedules")
    counts = {}
    for column in ("transactions", "payment", "winner", "single", "retry", "price"):
        counts[column] = dict(Counter(str(r[column]) for r in runs))
    require(counts == stress["distribution"], "stress counters differ from actual schedules")
    require(
        len(counts["transactions"]) == 6 and len(counts["payment"]) == 2,
        "missing decisive receipt ordering or payment outcome",
    )
    rng = random.Random(stress["seed"])
    for index, event in enumerate(runs):
        require(type(event["index"]) is int and event["index"] == index, "lost or reordered schedule")
        # Reproduce requested parameters only. SQLite determines both observed orders.
        requested = ("".join(rng.sample("BCXV", 4)), rng.choice([True, False]), rng.choice([0, 7]))
        require(requested == (event["launch"], event["single"], event["price"]), "seed/launch mismatch")
        check_order(event)


def check_order(event):
    """Infer both first claims from writer order, never from their declared outcomes."""
    order = event["transactions"]
    require(sorted(order) == list("BCR") and sorted(event["launch"]) == list("BCVX"), "missing worker")
    require(event["winner"] in ("B", "C") and event["payment"] in ("XV", "VX"), "invalid winner")
    require(
        type(event["single"]) is bool and type(event["price"]) is int and event["price"] in (0, 7),
        "invalid operator count or price",
    )
    first = order.partition("R")[2][:1]
    # R is the first decisive receipt. Only the first claimant after R can
    # reserve in this round. When R is last neither first attempt can win.
    require(event["retry"] is (not first), "retry disagrees with first receipt order")
    require(not first or event["winner"] == first, "wrong admitted winner")
    claims = {op: "RESERVED" if op == first else "REFUSED" for op in ("B", "C")}
    require(event.get("claims") == claims, "claims disagree with admission order")
    winner = event["winner"]
    retry = {op: "RESERVED" if op == winner else "REFUSED" for op in "BC"} if not first else {}
    require(event.get("retry_claims") == retry, "missing or contradictory retry outcomes")
    journal = {
        "operations": [["A", 1, 0, "RELEASED"], [winner, 2, event["price"], "UNKNOWN"]],
        "adjustments": [["A", 8, 0]],
        "outbox": [["A", 1], [winner, 1]],
        "signed": ["A", winner],
    }
    require(encode(event.get("journal")) == encode(journal), "winner lacks matching durable dispatch")
    observations = []
    for index, op in enumerate(order):
        observations.append(
            {
                "worker": op,
                "purchase": "RELEASED" if "R" in order[:index] else "CLOSING",
                "generation": 2 if first and first in order[:index] else 1,
                "result": "COMMIT" if op in ("R", first) else "REFUSED",
            }
        )
    require(
        encode(event.get("observed")) == encode(observations),
        f"incorrect authorization or writer snapshot for {order}",
    )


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


def workflow_text(root):
    """The template and, once a maintainer has activated it, its identical copy."""
    template, active = root / "ci/composition.yml", root / ".github/workflows/composition.yml"
    require(template.is_file(), "missing composition workflow")
    require(
        not active.exists() or active.read_bytes() == template.read_bytes(),
        "the active workflow differs from its reviewed template",
    )
    return template.read_text()


def check_workflow(text, commits):
    """Recognize the reviewed workflow shape without a YAML dependency.

    A template is not evidence of a hosted run. Keep this a static consistency
    check, with explicit review required for a change to the job structure.
    """
    lines = [
        line.rstrip() for line in text.splitlines() if line.strip() and not line.lstrip().startswith("#")
    ]
    require("on:" in lines and "jobs:" in lines and "    steps:" in lines, "missing workflow structure")
    triggers = lines[lines.index("on:") + 1 : lines.index("jobs:")]
    require("  pull_request:" in triggers and "  release:" in triggers, "missing workflow trigger")
    jobs = lines[lines.index("jobs:") + 1 :]
    require(
        [line for line in jobs if not line.startswith("    ")] == ["  review:", "  peer:"],
        "missing or unreviewed job",
    )
    split = jobs.index("  peer:")
    _check_job(jobs[:split], commits, peer=False)
    _check_job(jobs[split:], {"poc": commits["poc"]}, peer=True)


def _check_job(lines, commits, *, peer):
    require(lines.count("    steps:") == 1, "expected a single steps block")
    header = lines[: lines.index("    steps:")]
    require(
        not any(line.startswith(("    if:", "    needs:", "    continue-on-error:")) for line in header),
        "conditional or disabled verification job",
    )
    steps = []
    for line in lines[lines.index("    steps:") + 1 :]:
        if line.startswith("      - "):
            steps.append([line[8:]])
        elif steps and line.startswith("        "):
            steps[-1].append(line[8:])
    active = [step for step in steps if "continue-on-error: true" not in step]
    always = [step for step in active if not any(line.startswith("if:") for line in step)]
    for key, revision in commits.items():
        required = {
            "with:",
            "  repository: worldwideagent/" + REPOS[key],
            "  ref: " + revision,
            "  path: " + key,
        }
        require(
            any(step[0].startswith("uses: actions/checkout@") and required <= set(step) for step in always),
            f"workflow pin differs from evidence for {key}",
        )
    if peer:
        require(
            any("run: python -B composition/check.py peer --poc poc" in step for step in always)
            and not any("repository: worldwideagent/wwaa" == line.strip() for line in lines),
            "missing independent receiver check",
        )
        return
    # Separate experimental SDK checkout, never a substitute for the evidence pin.
    require(any(step[0].startswith("uses: actions/checkout@") and {
        "  repository: worldwideagent/wwaa", "  path: sdk-evidence",
        "  ref: 121f14a8abc4cf52886f5b2ebbbf782be919dbc6",
    } <= set(step) for step in always), "missing strict SDK revision")
    require(any(step[0].startswith("uses: actions/setup-node@") and '  node-version: "24"' in step
                for step in always), "missing receiver runtime")
    # The edition, its models and the product jobs must be checked together.
    scripts = [step for step in always if "run: |" in step]
    for command in (
        f"git diff --exit-code {PUBLISHED} HEAD -- docs/v5.3 docs/v5.6 docs/v5.6.2",
        "python -B composition/check.py fast",
        "python -B docs/v5.6.2/verify.py --parent docs/v5.6.1",
        "python -B tools/registers_563.py --check",
        "python -B tools/test_publish_563.py",
        "python -B tools/publish_563.py --check",
        "if python -B composition/check.py release > release.log 2>&1; then exit 1; fi",
        "grep '^ValueError: No production evidence for CMP-' release.log",
        "python -B research/partition-reconciliation/verify.py --wire --benchmark",
        "python -B tools/challenge_examples.py",
        "python -B composition/compare_allocation.py --sdk sdk --poc poc",
        "python -B composition/test_standing_sdk.py --sdk sdk --false-hook historical",
        "python -B composition/test_downstream.py --sdk sdk",
        "python -B composition/test_indexed_composition.py --sdk sdk",
        "python -B composition/test_standing_sdk.py --sdk sdk-evidence --false-hook veto",
        "python -B composition/test_downstream.py --sdk sdk-evidence",
        "python -B composition/downstream/test_exchange.py --sdk sdk-evidence",
        "python -B composition/test_scenarios.py --sdk sdk-evidence --memory",
        "python -B composition/scenario_controls.py --sdk sdk-evidence",
        "python -B composition/coverage/coverage.py --check --sdk sdk-evidence --poc poc",
        "python -B composition/coverage/test_priority.py --sdk sdk-evidence",
        "python -B composition/coverage/controls.py --sdk sdk-evidence",
        "(cd sdk-evidence && python -B -m pytest -q -p no:cacheprovider tests/test_commerce_effects.py tests/test_commerce_standing.py tests/test_commerce_composition.py tests/test_protocol_invariants.py)",
        "python -B replay.py",
        "python -B settlement_lab.py",
        "python -B policy_lab.py",
    ):
        require(any("  " + command in step for step in scripts), "missing publication check " + command)
    require(
        any("run: python -B composition/check.py full --sdk sdk --poc poc" in step for step in always),
        "missing unconditional product checks",
    )
    require(
        any(
            "run: python -B composition/check.py release" in step
            and "if: startsWith(github.ref, 'refs/tags/v') || github.event_name == 'release'" in step
            for step in active
        ),
        "missing release check",
    )


def check_packages(summary, revision):
    require(summary.get("revision") == revision, "stale OpenStay results")
    packages = summary["packages"]
    require(
        len(packages) == 33 and {"NODE", "GATE", "LEDGER", "CLOSE", "RUNNER", "SPINE"} <= packages.keys(),
        "missing package results",
    )
    for name, counts in packages.items():
        require(
            counts.keys() <= {"passed", "xfailed"} and type(counts["passed"]) is int and counts["passed"] > 0,
            "incomplete package " + name,
        )
        require(counts.get("xfailed", 0) == (2 if name == "RUNNER" else 0), "unexpected failure in " + name)
    require(len(set(summary["expected_failures"])) == 2, "unidentified RUNNER exclusions")


def artifacts():
    candidate, baseline, evidence = read("candidate.json"), read("baseline.json"), read("evidence.json")
    check_packages(read("openstay-results.json"), evidence["commits"]["poc"])
    data = corpus()
    require(data == read("inventory.json"), "broken requirement index")
    require(
        baseline["sdk"]["revision"] == "eb05b1bf97fe6c431b3b8aed33f111bb1fcc11f8",
        "comparison source changed",
    )
    rows = compile_register(load_rows(), evidence)
    require(MANDATORY == PROGRAMS, "narrowed regression selection")
    require(
        boundaries.TOPICS == MODEL_ONLY | product_checks.SDK.keys() | product_checks.POC.keys(),
        "missing boundary coverage",
    )
    require(not MODEL_ONLY & PROGRAMS, "model promoted without adapter review")
    require(MODEL_ONLY <= {r["interaction_id"][4:-4] for r in rows}, "missing model-only interaction")
    check_workflow(workflow_text(SPEC), evidence["commits"])
    validate(rows, evidence, candidate, data["identifiers"])
    controls(rows, evidence, candidate, data["identifiers"])
    changes = review(baseline, candidate)
    edges = graph(rows)
    require(len({r["interaction_id"] for r in rows}) == len(rows), "ID collision")
    schema = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "type": "array",
        "minItems": 28,
        "items": {
            "type": "object",
            "required": COLUMNS,
            "properties": {
                "interaction_id": {"pattern": "^CMP-[A-Z]+-[0-9]{3}$", "type": "string"},
                "bundle": {"enum": ["P0", "P1", "P2", "P3", "P4"]},
                "verification": {"enum": ["local-pass", "model-pass", "unverified"]},
                "requirement_refs": {"type": "array", "minItems": 1},
                "test_refs": {"type": "array", "minItems": 1},
            },
        },
    }
    return {
        **boundaries.artifacts(),
        "liquidity.json": encode(economic_checks.inventory(candidate["sdk"]["revision"])),
        "register.json": encode(rows),
        "register.schema.json": encode(schema),
        "graph.json": encode(edges),
        "changed.json": encode(changes),
        "REPORT.md": report(rows, edges, changes, candidate),
        "LOCAL.md": local_review(rows, evidence),
    }


def run(path, *cmd, env=None):
    subprocess.run(cmd, cwd=path, check=True, env=env)


def verify_inputs(roots):
    expected = read("candidate.json")
    for key, path in roots.items():
        require(not git(path, "status", "--porcelain", "--untracked-files=normal"), "dirty candidate " + key)
        require(git(path, "rev-parse", "HEAD").decode().strip() == expected[key]["revision"], "stale " + key)
    assert_inputs({k: expected[k] for k in roots}, snapshot(roots, dict.fromkeys(roots, "HEAD")))
    if "sdk" in roots:
        economic_checks.check_evidence(roots["sdk"])


def run_products(roots, mode):
    """Unknown impact expands to every supported local combination. No diff-based skip."""
    verify_inputs(roots)
    sdk, poc = roots["sdk"], roots["poc"]
    actual = subprocess.check_output(
        [sys.executable, "-B", "composition/exercise_products.py"],
        cwd=SPEC,
        env=dict(os.environ, PYTHONPATH=str(sdk)),
    )
    require(
        encode(json.loads(actual)) == encode(read("product-results.json")), "product observations drifted"
    )
    if mode == "inputs":
        return
    if mode != "stress":
        economic_checks.verify(sdk)
        product_checks.verify(sdk, poc)
        if mode == "verify20":
            return
    env = dict(os.environ, WWAA_SDK_DIR=str(sdk))
    env.pop("PYTHONPATH", None)
    env.pop("PYTEST_ADDOPTS", None)
    env.pop("K", None)
    env.pop("WP_PYTEST_ARGS", None)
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
        for wp in ["CLOSE", "A1", "GATE", "NODE", "SPINE", "LEDGER", "0C"]:
            run(poc, "python3", "-B", "tools/wp_check.py", wp, "--no-ownership", env=env)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "mode", choices=["fast", "render", "peer", "observer", "inputs", "verify20", "affected", "full", "release", "stress"]
    )
    parser.add_argument("--sdk", type=Path)
    parser.add_argument("--poc", type=Path)
    parser.add_argument("--previous", type=Path, help="review against a prior graph including deleted edges")
    args = parser.parse_args()
    if args.mode != "render":
        manifests()
    fixtures()
    files = artifacts()
    for name, body in files.items():
        if args.mode == "render":
            (ROOT / name).write_text(body)
        else:
            require((ROOT / name).read_text() == body, f"stale or altered {name}")
    if args.mode == "render":
        manifests()
    else:
        run(SPEC, sys.executable, "-B", "composition/test_checker.py", "-q")
        run(SPEC, sys.executable, "-B", "composition/test_uncertainty.py", "-q")
        run(SPEC, sys.executable, "-B", "composition/test_review_policy.py", "-q")
        run(SPEC, sys.executable, "-B", "composition/test_standing.py", "-q")
        run(SPEC, sys.executable, "-B", "composition/test_reliance.py", "-q")
        run(SPEC, sys.executable, "-B", "composition/test_reliance_withdrawal.py", "-q")
        run(SPEC, sys.executable, "-B", "composition/test_pairs.py", "-q")
        run(SPEC, sys.executable, "-B", "composition/coverage/coverage.py", "--check")
        run(SPEC, sys.executable, "-B", "composition/build_reliance.py", "--check")
        run(SPEC, sys.executable, "-B", "composition/test_service_discovery.py", "-q")
        run(SPEC, sys.executable, "-B", "composition/test_independent_implementation.py", "-q")
        run(SPEC, sys.executable, "-B", "composition/build_reliance.py", "--services", "--check")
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
    if args.mode == "observer":
        if not args.sdk:
            parser.error("Supply --sdk for the offline observer checks")
        verify_inputs({"sdk": args.sdk.resolve()})
        economic_checks.verify(args.sdk.resolve())
    if args.mode == "peer":
        if not args.poc:
            parser.error("Supply --poc for receiver verification")
        verify_inputs({"poc": args.poc.resolve()})
        product_checks.verify_peer(args.poc.resolve())
    if args.mode in {"inputs", "verify20", "affected", "full", "stress"}:
        if not args.sdk or not args.poc:
            parser.error("Supply --sdk and --poc for product verification")
        run_products({"sdk": args.sdk.resolve(), "poc": args.poc.resolve()}, args.mode)


if __name__ == "__main__":
    main()
