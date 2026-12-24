#!/usr/bin/env python3
"""Check qualification-matrix.json and write QUALIFICATION-MATRIX.md from it.

A level is a claim. This program refuses levels that the named evidence cannot carry.
Standard library only.
"""
import argparse
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
SOURCE = HERE / "qualification-matrix.json"
OUTPUT = HERE / "QUALIFICATION-MATRIX.md"
MASTER = "docs/v5.6.2/wwaa-master-specification-v5.6.2.md"
LEVELS = ("L0", "L1", "L2", "L3", "L4", "L5")
ROW = {"id", "area", "capability", "source", "level", "implementations", "native_library", "operators",
       "evidence", "gap"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def local(path):
    """Evidence in this repository has to exist. Other repositories are named in full."""
    if path.startswith("https://"):
        return
    require((ROOT / path.partition("#")[0]).is_file(), f"Missing evidence: {path}")


def passed(data, result, row):
    """L3 needs one result with every direction between two sources and nothing failed or open, handovers included."""
    name = row["id"]
    wanted = set(row["implementations"])
    require(len(wanted) >= 2, f"{name}: L3 needs two implementations")
    require(data.get("schema") == "WWAA-EXAM-RESULT/0.1", f"{name}: {result} is no examination result")
    names = {i["name"] for i in data["implementations"]}
    require(wanted <= names, f"{name}: {result} does not cover {sorted(wanted - names)}")
    chosen = [r for r in data["results"] if r["op"] in row["operations"]]
    require(set(row["operations"]) <= {r["op"] for r in chosen}, f"{name}: {result} misses an operation")
    require({r["kind"] for r in chosen} >= {"positive", "negative"}, f"{name}: {result} has cases of one kind only")
    seen = {}
    for who in wanted:
        mine = [r for r in chosen if r["impl"] == who]
        require(mine and all(r["outcome"] == "pass" for r in mine), f"{name}: {who} has a case that did not pass")
        signers = {r["signer"] for r in mine if r["signer"]}
        require(not signers or wanted <= signers, f"{name}: {who} did not read every signer")
        seen[who] = {(r["case_id"], r["signer"]) for r in mine}
    require(len({frozenset(v) for v in seen.values()}) == 1, f"{name}: the implementations had different cases")
    if any(op.startswith("directory.") for op in row["operations"]):
        for pair in ((a, b) for a in wanted for b in wanted if a != b):
            states = [h["outcome"] for h in data["handovers"] if (h["from_impl"], h["to_impl"]) == pair]
            require(states and set(states) == {"pass"}, f"{name}: a handover from {pair[0]} to {pair[1]} did not pass")


def shown(data, dimension):
    return data.get("dimensions", {}).get(dimension, {}).get("status") == "demonstrated"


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
        if rank >= 2:
            tests = [p for p in row["evidence"] if p.partition("#")[0].endswith((".py", ".json"))]
            require(tests and row["implementations"], f"{name}: L2 needs a program and a test or a result")
        if rank < 3:
            continue
        files = {p: json.loads((ROOT / p).read_text(encoding="utf-8")) for p in row["evidence"]
                 if p.endswith(".json") and not p.startswith("https://")}
        results = {p: d for p, d in files.items() if "results" in d}
        require(row.get("operations") and results, f"{name}: L3 needs a result file")
        for path, result in results.items():
            passed(result, path, row)
        declared = {d["subject_implementation"]["name"]: d for d in files.values() if "subject_implementation" in d}
        for who in row["implementations"]:
            require(who in declared and shown(declared[who], "source"),
                    f"{name}: L3 needs a declaration of separate source for {who}")
        generated = [r for d in files.values() for r in d.get("final", ())]
        require(all(r["disagreements"] == 0 for r in generated), f"{name}: the programs still differ on generated inputs")
        if rank >= 4:
            require(all(shown(d, k) for d in declared.values() for k in ("administration", "infrastructure", "evidence_custody")),
                    f"{name}: L4 needs separate administration, infrastructure and records")
            require(row["operators"] not in ("none", "one"), f"{name}: L4 needs separate operators")
        if rank >= 5:
            require(any(all(d.get(k) for k in ("period", "incidents", "recovery", "limits")) for d in files.values()),
                    f"{name}: L5 needs a report with period, incidents, recovery and limits")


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
           "about another capability or about a permission. `native_library` records work with a real library of another "
           "ecosystem. It does not raise the level.", "",
           "| Level | Rows |", "| --- | --- |",
           *[f"| {level} | {n} |" for level, n in count.items()], ""]
    for note in data["notes"]:
        out += [note, ""]
    for group in data["groups"]:
        rows = [r for r in data["rows"] if r["area"] == group["area"]]
        require(rows, f"Empty group {group['area']}")
        out += [f"## {group['title']}", "", group["text"], "",
                "| Row | Capability | Text | Level | Programs | Native library | Operators | Evidence | Missing |",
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
