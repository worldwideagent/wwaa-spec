#!/usr/bin/env python3
"""Check qualification-matrix.json and write QUALIFICATION-MATRIX.md from it.

A level is a claim. This program refuses levels that the named evidence cannot carry.
It reads files. It cannot see whether a report is true, whether a named test covers
positive, negative and unresolved situations, and it opens no link.
Standard library only.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_schemas import validate  # noqa: E402
from run import runner_digest, specification_digest  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
SOURCE = HERE / "qualification-matrix.json"
OUTPUT = HERE / "QUALIFICATION-MATRIX.md"
MASTER = "docs/v5.6.2/wwaa-master-specification-v5.6.2.md"
LEVELS = ("L0", "L1", "L2", "L3", "L4", "L5")
ROW = {"id", "area", "capability", "source", "level", "implementations", "native_library", "operators",
       "evidence", "gap"}


HOME = "https://github.com/worldwideagent/wwaa-spec"
PINNED = re.compile(r"(https://github\.com/[\w.-]+/[\w.-]+)/blob/([0-9a-f]{40})/([^\s?#]+)(#\S+)?")
PROFILE, AUTHENTICATION = "WWAP-SERVICE/0.1", "EXAM-ED25519/0.1"  # what this suite examines
BAD = ("exit_code", "fail", "open", "unsupported", "skipped", "disagreements", "handover_fail", "handover_unsupported",
       "programs_without_pass", "directions_without_pass")
TEST = re.compile(r"(test_\w+\.py|\w+_test\.go)")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def local(path):
    """Evidence in this repository has to exist. Evidence elsewhere is pinned to one commit."""
    if "://" in path:
        require(PINNED.fullmatch(path), f"Name a file at one commit: {path}")
        return
    require((ROOT / path.partition("#")[0]).is_file(), f"Missing evidence: {path}")


def is_test(path):
    return bool(TEST.fullmatch(path.partition("#")[0].rsplit("/", 1)[-1]))


def suite():
    """The cases of today, by operation, and the digest of each file."""
    cases, digests = {}, {}
    for path in sorted((HERE / "fixtures").glob("*.json")):
        raw = path.read_bytes()
        digests[path.name] = hashlib.sha256(raw).hexdigest()
        for case in json.loads(raw).get("cases", ()):
            cases.setdefault(case["op"], []).append(case | {"file": path.name})
    return cases, digests


def valid(data, name, message):
    schema = json.loads((HERE / f"{name}.schema.json").read_text(encoding="utf-8"))
    require(not validate(data, schema), message)


def passed(data, path, row, wanted):
    """Every case of the suite for these operations passed, in every direction between the programs."""
    name, operations = row["id"], row["operations"]
    valid(data, "examination-result", f"{name}: {path} is no examination result")
    text = data["specification"]
    require((text.get("digest"), text["profile"], text["auth_profile"]) == (specification_digest(), PROFILE, AUTHENTICATION),
            f"{name}: {path} belongs to another text or profile")
    require(data["examiner"].get("tool_digest") == runner_digest(),
            f"{name}: {path} belongs to another examination runner")
    cases, digests = suite()
    require(not any(data["summary"].get(k) for k in BAD) and not data["disagreements"]
            and {r["outcome"] for r in data["results"]} == {"pass"}
            and {h["outcome"] for h in data["handovers"]} <= {"pass", "not_examined"},
            f"{name}: {path} has failures, differences or open cases")
    require(data.get("qualification", {}).get("status") not in ("contested", "withdrawn"), f"{name}: {path} is contested or withdrawn")
    used = {f["file"]: f["sha256"] for f in data["inputs"]["fixtures"]}
    require(all(digests.get(f) == digest for f, digest in used.items()), f"{name}: {path} used other cases")
    names = {i["name"]: i for i in data["implementations"]}
    require(wanted <= set(names), f"{name}: {path} does not cover {sorted(wanted - set(names))}")
    for who in wanted:
        can = names[who]["capabilities"]
        require(PROFILE in can["profiles"] and AUTHENTICATION in can["auth_profiles"] and set(operations) <= set(can["operations"]),
                f"{name}: {who} does not offer the operations of this row for this profile")
    require(not any(op in names[who].get("untested_operations", ()) for who in wanted for op in operations),
            f"{name}: {path} calls an operation of this row untested")
    require(all(cases.get(op) for op in operations), f"{name}: the suite has no case for an operation")
    needed = [c for op in operations for c in cases[op]]
    require({c["file"] for c in needed} <= set(used), f"{name}: {path} does not name the cases that it used")
    for who in wanted:
        seen = {}
        for r in data["results"]:
            if r["impl"] == who and r["op"] in operations:
                require(r["outcome"] == "pass", f"{name}: {who} has a case that did not pass")
                seen.setdefault(r["case_id"], set()).add(r["signer"])
        for case in needed:
            signed = "$sign" in json.dumps(case["input"])
            require(case["id"] in seen, f"{name}: {who} did not see {case['id']}")
            require(not signed or wanted <= seen[case["id"]], f"{name}: {who} did not read every signer in {case['id']}")
    return needed


def exchanged(data, row, wanted):
    """Each program continued with the state that each other one held."""
    name = row["id"]
    kinds = {r["case_id"]: r["kind"] for r in data["results"]}
    for pair in ((a, b) for a in wanted for b in wanted if a != b):
        states = [h for h in data["handovers"] if (h["from_impl"], h["to_impl"]) == pair]
        require(states and {h["outcome"] for h in states} <= {"pass", "not_examined"},
                f"{name}: a handover from {pair[0]} to {pair[1]} did not pass")
        done = [h for h in states if h["outcome"] == "pass"]
        require(done, f"{name}: no handover from {pair[0]} to {pair[1]} passed")
        require(wanted <= {h["signer"] for h in done}, f"{name}: the handovers from {pair[0]} to {pair[1]} miss a signer")
        require({kinds[h["case_id"]] for h in done} >= {"positive", "negative"},
                f"{name}: the handovers from {pair[0]} to {pair[1]} are of one kind only")


def consistent(run):
    """A run without a failure passed. A run with failures names the files that failed."""
    if run["counts"].get("failed"):
        return run["outcome"] == "fail" and bool(run.get("failed_files"))
    return run["outcome"] == "pass" and not run.get("failed_files")


def ran(row):
    """A recorded run executed each named test file, at the named commit, and the file did not fail."""
    name, programs = row["id"], set()
    runs = []
    for entry in row.get("runs", ()):
        path, _, wanted_run = entry.partition("#")
        local(path)
        report = json.loads((ROOT / path).read_text(encoding="utf-8"))
        require(type(report) is dict and report.get("schema") == "WWAA-REVIEW-RESULTS/0.1", f"{name}: {path} is no list of runs")
        found = [r for r in report["runs"] if r["id"] == wanted_run]
        require(len(found) == 1, f"{name}: {path} has no run {wanted_run}")
        runs += found
    for test in filter(is_test, row["evidence"]):
        pin = PINNED.fullmatch(test)
        repository, commit, file = pin.group(1, 2, 3) if pin else (HOME, None, test.partition("#")[0])
        carried = [r for r in runs if r["repository"] == repository and commit in (None, r["commit"])
                   and file in r.get("covers", ()) and file not in r.get("failed_files", ()) and r["counts"].get("passed", 0) > 0
                   and consistent(r)]
        require(carried, f"{name}: no recorded run shows that {file} passed")
        programs |= {p for r in carried for p in r["programs"]}
    return programs


def same_text(result, own, name):
    """The result and the declaration name one version of one text."""
    text, declared = result["specification"], own["specification"]
    require(text["revision"] != "not named", f"{name}: the result does not name the revision of the text")
    require((text["revision"], text["digest"], text["profile"], text["auth_profile"])
            == (declared["revision"], declared["digest"], declared["profile"], declared["negotiated_profile"]),
            f"{name}: the result and a declaration name different texts or profiles")


def check(data):
    """Refuse a level whose kind of evidence is missing.

    A program can see whether the files exist and what they claim. Whether they are
    true and fit the capability is a question for the reader of the evidence.
    """
    ids = set()
    for row in data["rows"]:
        name = row.get("id", "?")
        missing = ROW - set(row)
        require(not missing, f"{name}: missing {sorted(missing)}")
        require(name not in ids, f"Repeated row {name}")
        ids.add(name)
        require(row["level"] in LEVELS, f"{name}: unknown level")
        require(row["source"] and row["gap"], f"{name}: name the source and say what is missing")
        for path in [row["source"], *row["evidence"]]:
            local(path)
        rank = LEVELS.index(row["level"])
        require(rank < 4, f"{name}: no format for evidence of separate operators or of operation exists yet. "
                          "Whoever has the first evidence of this kind proposes the format with it")
        require(row["operators"] in ("none", "one"), f"{name}: operators is none or one")
        if rank < 2:
            continue
        require(row["operators"] == "one", f"{name}: say that one operator ran it")
        files = {p: json.loads((ROOT / p).read_text(encoding="utf-8")) for p in row["evidence"]
                 if p.endswith(".json") and "://" not in p}
        results = {p: d for p, d in files.items() if type(d) is dict and d.get("schema") == "WWAA-EXAM-RESULT/0.1"}
        wanted = set(row["implementations"])
        require(wanted, f"{name}: L2 names the program that passed")
        require(results or any(map(is_test, row["evidence"])), f"{name}: L2 needs a test file with its run or an examination result")
        programs = ran(row)  # also beside a result, a named test has to have run
        require(results or wanted <= programs, f"{name}: no recorded run of {sorted(wanted - programs)}")
        for path, d in files.items():
            if type(d) is dict and "final" in d:
                require(d["final"] and all(r["disagreements"] == 0 and r["count"] > 0 and wanted <= set(r["programs"]) for r in d["final"]),
                        f"{name}: {path} shows no agreement of these programs on generated inputs")
        require(not results or row.get("operations"), f"{name}: name the operations of the result")
        for path, result in results.items():
            passed(result, path, row, wanted)
        if rank < 3:
            continue
        require(results, f"{name}: L3 needs an examination result")
        require(len(wanted) >= 2, f"{name}: L3 needs two implementations")
        declared = {}
        for path, d in files.items():
            if type(d) is dict and d.get("schema") == "WWAA-INDEPENDENCE-DECLARATION/0.1":
                valid(d, "independence-declaration", f"{name}: {path} is no declaration")
                key = d["subject_implementation"]["name"], d["subject_implementation"]["version"]
                require(key not in declared, f"{name}: two declarations for {' '.join(key)}")
                declared[key] = d
        for path, result in results.items():
            if any(op.startswith("directory.") for op in row["operations"]):
                exchanged(result, row, wanted)
            versions = {i["name"]: i["version"] for i in result["implementations"] if i["name"] in wanted}
            for who, version in versions.items():
                own = declared.get((who, version))
                require(own and own["dimensions"]["source"]["status"] == "demonstrated",
                        f"{name}: L3 needs a declaration of separate source for {who} {version}")
                phase = own["independent_phase"]
                require(phase["first_result_preserved"] is True and phase["consulted_other_implementation"] is False,
                        f"{name}: the declaration of {who} contradicts separate source")
                same_text(result, own, name)
                against = {(c["name"], c["version"]) for c in own["compared_against"]}
                require({v for v in versions.items() if v[0] != who} <= against,
                        f"{name}: the declaration of {who} does not speak about the programs of {path}")


def cell(text):
    return str(text).replace("|", "\\|").replace("\n", " ")


def link(target):
    if target.startswith("https://"):
        return f"[{target.rsplit('/', 1)[-1]}]({target})"
    path = ROOT / target.partition("#")[0]
    shown = path.name if path.name != "README.md" else path.parent.name
    folio = re.fullmatch(r"page-(\w+)", target.partition("#")[2])
    url = "../../" + target
    if path.is_relative_to(HERE):
        url = path.relative_to(HERE).as_posix()
    return f"[{'folio ' + folio[1] if folio else shown}]({url})"


def render(data):
    count = {level: sum(r["level"] == level for r in data["rows"]) for level in LEVELS}
    out = ["# Qualification matrix", "",
           f"**State of {data['date']} · Generated from [qualification-matrix.json](qualification-matrix.json) "
           "by [matrix.py](runners/matrix.py)**", "",
           "The levels are those of [CORE-105](../../docs/proposals/independent-implementation/README.md#qualification-levels). "
           "A level belongs to one capability, the named version and the named programs. It says nothing about a provider, "
           "about another capability or about a permission. The column for a native library records work with a real library "
           "of another ecosystem. It does not raise the level. The column `Run by` counts separate operators.", "",
           "| Level | Rows |", "| --- | --- |",
           *[f"| {level} | {n} |" for level, n in count.items()], ""]
    for note in data["notes"]:
        out += [note, ""]
    for group in data["groups"]:
        rows = [r for r in data["rows"] if r["area"] == group["area"]]
        require(rows, f"Empty group {group['area']}")
        out += [f"## {group['title']}", "", group["text"], "",
                "| Row | Capability | Text | Level | Programs | Native library | Run by | Evidence | Missing |",
                "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
        for r in rows:
            out.append("| " + " | ".join(cell(x) for x in (
                r["id"], r["capability"], link(r["source"]), r["level"], ", ".join(r["implementations"]) or "none",
                r["native_library"], r["operators"], " · ".join(map(link, r["evidence"])) or "none", r["gap"])) + " |")
        out.append("")
    known = {r["area"] for r in data["rows"]} - {g["area"] for g in data["groups"]}
    require(not known, f"Rows without a group: {sorted(known)}")
    return "\n".join(out).rstrip("\n") + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with the checked-in table")
    args = parser.parse_args()
    try:
        data = json.loads(SOURCE.read_text(encoding="utf-8"))
        check(data)
        text = render(data)
        if args.check:
            require(OUTPUT.is_file() and OUTPUT.read_text(encoding="utf-8") == text, "QUALIFICATION-MATRIX.md is stale")
        else:
            OUTPUT.write_text(text, encoding="utf-8")
    except (OSError, KeyError, ValueError) as error:
        print("matrix:", error, file=sys.stderr)
        return 1
    print("Matched" if args.check else "Wrote", OUTPUT.name, len(data["rows"]), "rows")
    return 0


if __name__ == "__main__":
    sys.exit(main())
