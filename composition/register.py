"""Contract ledger, directed handoffs, reciprocal impact and human-readable report."""

import csv
import json
import re
import shlex
from collections import Counter, defaultdict

from inventory import ROOT

PROGRAMS = {"COMMERCE", "GATEWAY", "SPINE", "OPENSTAY", "RECONCILE", "RACE", "TENANT", "LOCAL"}
MODELED = {"COMMERCE", "SPINE"}
REPOS = {"sdk": "wwaa", "poc": "wwaa-poc"}
# Historical commands are data, never shell input. Check them against reviewed
# entry points independently of the generated register and its hyperlinks.
COMMANDS = {
    "LOCAL": "python -B -m pytest tests/test_protocol_invariants.py",
    "COMMERCE": "python -B -m pytest -p no:cacheprovider -q",
    "SPINE": "python -B -m pytest tests/test_spine_composition.py",
    "GATEWAY": "python -B -m pytest tests/test_receipt_durability.py tests/test_compute_scope.py",
    "OPENSTAY": "make docs-check close-test checkout-check t17-check WPFLAGS=--no-ownership",
    "RECONCILE": "python3 -B tools/wp_check.py NODE --no-ownership --no-lint",
    "RACE": "make t17-check",
    "TENANT": "python3 -B tools/wp_check.py SPINE --no-ownership --no-lint",
}
# Selected obligations must remain visible even if a source row and all
# generated graph artifacts are narrowed together.
REQUIRED_WRITES = {
    "LOCAL": {"budget", "liability"},
    "SPINE": {"revision", "watermark"},
    "COMMERCE": {"budget", "choice", "liability", "receipt"},
    "RACE": {"choice", "capacity", "receipt"},
    "RECONCILE": {"liability", "receipt"},
    "TENANT": {"revision", "watermark"},
}
COLUMNS = [
    "interaction_id",
    "profiles",
    "resources",
    "authorities",
    "assumption",
    "enforcement",
    "forbidden_trace",
    "safe_fallback",
    "requirement_refs",
    "test_refs",
    "applicability",
    "verification",
    "evidence_strength",
    "version",
    "bundle",
    "slice",
    "tenant",
    "precondition",
    "guarantee",
    "event_id",
    "temporal_boundary",
    "commit",
    "valid_end",
    "recovery",
    "negative_control",
    "code",
    "evidence",
    "owner",
    "severity",
    "risk",
]


def read(file):
    return json.loads((ROOT / file).read_text())


def topic_id(name):
    return f"CMP-{name}-001"


def load_rows():
    with (ROOT / "interactions.psv").open() as f:
        entries = list(csv.DictReader(f, delimiter="|"))
    if any(None in r or not all(r.values()) for r in entries):
        raise ValueError("missing boundary data")
    return entries


def reference(ref, commits):
    key, subpath = ref.split(":")
    return f"https://github.com/worldwideagent/{REPOS[key]}/blob/{commits[key]}/{subpath}"


def compile_register(rows, evidence):
    traces = read("journeys.json")
    mapping = read("inventory.json")
    records = []
    for r in rows:
        topic = r["topic"]
        applicable = topic in PROGRAMS
        implementations = r["implementation"].split() if r["implementation"] != "-" else []
        tests = r["tests"].split() if r["tests"] != "-" else []
        reads, writes = r["reads"].split(), r["writes"].split()
        runs = evidence["runs"].get(topic)
        refs = r["refs"].split() + ["CORE-101"]
        links = []
        strengths = ["specification-only"]
        if topic in MODELED:
            links.append("model-results.json")
            strengths.append("bounded-model-checked")
        if runs:
            links.extend(reference(test, evidence["commits"]) for test in tests)
            strengths.append("integration-tested" if topic == "RACE" else "locally-tested")
        vectors = [j for j, body in traces.items() if topic in body["topics"]]
        if vectors:
            links.append("journeys.json")
        families = [key for key, subject in mapping["family_routes"].items() if topic == subject]
        records.append(
            {
                "interaction_id": topic_id(topic),
                "profiles": r["profiles"].split(),
                "bundle": r["bundle"],
                "version": "v5.6.1 proposal on v5.6",
                "tenant": "single synthetic principal" if applicable else "profile tenant",
                "slice": r["replay_id"],
                "resources": sorted(set(reads + writes)),
                "reads": reads,
                "writes": writes,
                "authorities": r["authorities"].split(),
                "owner": r["authorities"].split()[0],
                "assumption": r["assumption"],
                "enforcement": r["commit"],
                "precondition": r["assumption"],
                "guarantee": r["commit"],
                "commit": r["commit"],
                "forbidden_trace": r["hazard"],
                "safe_fallback": r["fallback"],
                "recovery": r["fallback"],
                "valid_end": [r["commit"], r["fallback"]],
                "requirement_refs": refs,
                "family_review": families,
                "test_refs": tests + vectors + ["fixture:" + topic],
                "code": implementations,
                "evidence": links,
                "event_id": r["replay_id"],
                "temporal_boundary": r["time"],
                "negative_control": r["hazard"],
                "risk": r["scope"],
                "applicability": "local-subset"
                if applicable
                else ("partial" if implementations else "no-adapter"),
                "verification": "local-pass" if runs else "unverified",
                "evidence_strength": strengths,
                "last_verified": evidence["commits"] if runs else {},
                "severity": "high"
                if topic in {"ROUTE", "TRUST", "SPINE", "MIGRATION", "ROYALTY", "ARCHIVE"}
                else "critical",
                "fixture": {
                    "initial": r["assumption"],
                    "adverse": r["hazard"],
                    "positive": r["commit"],
                    "recovery": r["fallback"],
                },
                "production_qualified": False,
            }
        )
    return records


def graph(rows):
    edges = []
    for left in rows:
        for right in rows:
            if left is right:
                continue
            for resource in sorted(set(left["writes"]) & set(right["reads"] + right["writes"])):
                edges.append(
                    [
                        left["interaction_id"],
                        right["interaction_id"],
                        resource,
                        "consume" if resource in right["reads"] else "shared write",
                    ]
                )
    return edges


def impact(old, new, touched):
    reverse = defaultdict(set)
    for a, b, _, _ in old + new:
        reverse[a].add(b)
        reverse[b].add(a)
    impacted = set(touched)
    for difference in set(map(tuple, old)) ^ set(map(tuple, new)):
        impacted.update(difference[:2])
    todo = list(impacted)
    while todo:
        for neighbor in reverse[todo.pop()] - impacted:
            impacted.add(neighbor)
            todo.append(neighbor)
    return sorted(impacted)


def review(old, new):
    changes = {}
    for key in REPOS:
        a, b = old[key]["paths"], new[key]["paths"]
        changes[key] = {n: [a.get(n), b.get(n)] for n in sorted(a.keys() | b.keys()) if a.get(n) != b.get(n)}
    return changes


def check_run(topic, result):
    command = result.get("command")
    observed = result.get("observed")
    if (
        result.get("result") != "passed"
        or not isinstance(command, str)
        or shlex.split(command) != COMMANDS[topic].split()
        or not isinstance(observed, str)
        or not observed.strip()
    ):
        raise ValueError(f"unqualified claim {topic}")


def check_tests(topic, tests):
    # The OpenStay race is an executable check selected by its Makefile.
    if topic == "RACE":
        if tests != ["poc:tools/t17_demo.py"]:
            raise ValueError("wrong race harness")
        return
    for ref in tests:
        if not re.fullmatch(r"(sdk|poc):tests/(?:[\w.-]+/)*test_[\w.-]+\.py", ref):
            raise ValueError(f"non-test path {ref}")
    if topic in COMMANDS:
        required = {"sdk:" + arg for arg in COMMANDS[topic].split() if arg.startswith("tests/")}
        if not required <= set(tests):
            raise ValueError(f"missing named test for {topic}")


def validate(rows, evidence, candidate, identifiers):
    names = [r["interaction_id"] for r in rows]
    if len(names) != len(set(names)) or len(names) < 28:
        raise ValueError("missing or duplicate interaction")
    for key, sha in evidence["commits"].items():
        if key not in REPOS or not re.fullmatch("[0-9a-f]{40}", sha) or candidate[key]["revision"] != sha:
            raise ValueError("stale candidate")
    if evidence["commits"].keys() != REPOS.keys():
        raise ValueError("missing candidate")
    if set(evidence["runs"]) != PROGRAMS or not {topic_id(p) for p in PROGRAMS} <= set(names):
        raise ValueError("unregistered or missing tested combination")
    for topic, result in evidence["runs"].items():
        check_run(topic, result)
    for r in rows:
        topic = r["interaction_id"][4:-4]
        if r["interaction_id"] != topic_id(topic):
            raise ValueError("invalid ID")
        if r["bundle"] not in {"P0", "P1", "P2", "P3", "P4"} or r["version"] != "v5.6.1 proposal on v5.6":
            raise ValueError("incorrect profile")
        if any(not r.get(k) for k in COLUMNS if k not in ("evidence", "code")):
            raise ValueError("empty interaction field")
        if r["owner"] not in r["authorities"] or not r["resources"] or r["production_qualified"] is not False:
            raise ValueError("invalid owner, resources or remote claim")
        if not REQUIRED_WRITES.get(topic, set()) <= set(r["writes"]):
            raise ValueError(f"missing required output for {topic}")
        if r["resources"] != sorted(set(r["reads"]) | set(r["writes"])):
            raise ValueError(f"inconsistent resource list for {topic}")
        unknown = set(r["requirement_refs"]) - set(identifiers) - {"CORE-101"}
        if unknown:
            raise ValueError(f"unresolved requirements {unknown}")
        tests = [t for t in r["test_refs"] if ":" in t and not t.startswith("fixture:")]
        check_tests(topic, tests)
        for ref in r["code"] + tests:
            repo, file = ref.split(":")
            if repo not in REPOS or file not in candidate[repo]["paths"]:
                raise ValueError(f"missing path {ref}")
        if topic in PROGRAMS or r["verification"] == "local-pass" or r["applicability"] == "local-subset":
            if (
                topic not in PROGRAMS
                or r["verification"] != "local-pass"
                or r["applicability"] != "local-subset"
                or not tests
                or not r["code"]
                or not r["evidence"]
                or r["last_verified"] != evidence["commits"]
                or not all(reference(t, evidence["commits"]) in r["evidence"] for t in tests)
            ):
                raise ValueError(f"unqualified claim {topic}")
        elif r["verification"] != "unverified" or not r["risk"]:
            raise ValueError(f"invalid exclusion {topic}")


def report(rows, edges, changes, snapshot):
    inv = read("inventory.json")
    refs = {ref for row in rows for ref in row["requirement_refs"]} - {"CORE-101"}
    ids = {k for k in inv["identifiers"] if not k.startswith("DEC-")}
    fixture_ids = {i for i in ids if re.fullmatch(r"(COM|LOG)-[0-9]{2}", i)}
    ids -= fixture_ids
    topics = {row["interaction_id"][4:-4] for row in rows}
    orphans = set(inv["family_routes"].values()) - topics - {"ALL"}
    if orphans:
        raise ValueError(f"unowned topics {orphans}")
    coverage = sum(r["verification"] == "local-pass" for r in rows)
    functions = sum(len(v) for tree in snapshot.values() for d in tree["calls"].values() for v in d.values())
    lines = [
        "# Composition coverage",
        "",
        (
            f"All 748 baseline pages, 40 chapters, 58 appendices and {len(inv['owners'])} charter owners are indexed. "
            f"Of {len(ids)} numbered requirement candidates, {len(ids & refs)} have direct challenge links. "
            f"The other {len(ids - refs)} have family routing only. The [trace index](REQUIREMENTS.md) distinguishes 7 fixture-only keys and all 226 prior decisions."
        ),
        "",
        (
            f"Public static analysis flagged {functions} function locations. "
            f"The reviewed register lists {len(rows)} interactions and {len(edges)} directed resource links. "
            f"{coverage} narrow subsets have a local result. {len(rows) - coverage} remain unverified. "
            "Zero production combinations are qualified. No completeness claim follows from source scanning."
        ),
        "",
        "| Earliest bundle or scope | Local subset | Unverified | Total |",
        "|---|---:|---:|---:|",
    ]
    for key in ["bundle", "severity", "version", "applicability"]:
        for k, n in sorted(Counter(r[key] for r in rows).items()):
            passed = sum(r["verification"] == "local-pass" and r[key] == k for r in rows)
            lines.append(f"| {k} | {passed} | {n - passed} | {n} |")
    lines.extend(
        [
            "",
            "## Challenges and limits",
            "",
            "| Interaction | Direct clauses | Authority and commit | Adverse result to prevent | Recovery | Evidence and residual limits |",
            "|---|---|---|---|---|---|",
        ]
    )
    for r in rows:
        lines.append(
            f"| {r['interaction_id']} | {', '.join(r['requirement_refs'])} | "
            f"{', '.join(r['authorities'])} · {r['commit']} | {r['forbidden_trace']} | "
            f"{r['safe_fallback']} | {r['verification']} · {r['risk']} |"
        )
    lines += [
        "",
        "## Candidate change review",
        "",
        (
            "The [change ledger](changed.json) includes additions, edits and deletions. All candidate changes "
            "trigger review of the whole supported set. Grouped entries are review assignments, not endorsements."
        ),
        "",
    ]
    for repo in REPOS:
        touched = changes[repo]
        lines.append(
            f"* {repo} has {len(touched)} changed paths among {len(snapshot[repo]['paths'])} tracked candidate inputs."
        )
    named = {ref for row in rows for ref in row["code"]}
    lines.extend(
        [
            "",
            "## Source leads without a direct code link",
            "",
            "These candidates require human classification. Even linked files can contain unreviewed handoffs.",
            "",
        ]
    )
    for repo, meta in snapshot.items():
        for file, actions in sorted(meta["calls"].items()):
            if repo + ":" + file not in named:
                tags = sorted({tag for group in actions for tag in group.split("+")})
                lines.append(f"* `{repo}:{file}` · {', '.join(tags)}")
    lines.extend(
        [
            "",
            "## Unresolved direct links",
            "",
            "These baseline identifiers have no explicit challenge in the register.",
            "",
        ]
    )
    for family in sorted({i.split("-")[0] for i in ids - refs}):
        lines.append("* " + ", ".join(sorted(i for i in ids - refs if i.startswith(family + "-"))))
    return "\n".join(lines) + "\n"
