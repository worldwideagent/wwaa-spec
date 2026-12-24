"""Write the requirements register and the conformance inventory of v5.6.3.

Everything comes from files in this repository. With --check, compare only.
"""
import argparse
import csv
import io
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/v5.6.3"
MASTER = ROOT / "docs/v5.6.2/wwaa-master-specification-v5.6.2.md"
P = "docs/proposals/"
TS, ER, UNC = P + "temporal-standing/README.md", P + "evidence-reliance/README.md", P + "uncertainty/README.md"
RV, REC = P + "uncertainty/REVIEW.md", "research/partition-reconciliation/PROPOSAL.md"
PROPOSED = "proposed in v5.6.3"
CORE_102 = r"^.*MUST.*$"  # the first requirement of the proposal states the rule


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def plain(text):
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    # A star that Markdown escapes is part of a symbol, for example V*.
    return re.sub(r"\s+", " ", re.sub(r"(?<!\\)[*`]", "", text)).replace("\\*", "*").strip()


def link(name):
    return "../../" + name


def classes(name):
    """The class of each clause and of its other parts, from the table in its own document."""
    where = "In the optional reconciliation profile. " if name == REC else ""
    row = r"^\| ((?:TS|ER|UNC|RV|REC)-\d+|CORE-10[23]) \| ([^|]+) \| ([^|]+) \|$"
    return {m[1]: f"{where}{plain(m[2])}. Other parts: {plain(m[3])}" for m in re.finditer(row, read(name), re.M)}


def requirements():
    yield "requirement", "folio", "status", "binds", "text", "source"
    data = json.loads(read("composition/requirements.json"))
    kinds = {"requirement candidate": "implementation of the enabled profile",
             "decision": "reconciliation decision", "fixture": "fixture label"}
    for name, r in sorted(data["identifiers"].items()):
        kind = next((v for k, v in kinds.items() if k.split()[0] in r["category"]), r["category"])
        yield (name, r.get("inventory_page", ""), "v5.6, unchanged", kind, plain(r.get("excerpt", "")),
               r["source"].replace("../docs/", "../"))
    text = MASTER.read_text(encoding="utf-8")
    folio = "../v5.6.2/" + MASTER.name + "#page-"

    def page(at):
        return re.findall(r'<a id="page-([0-9a-z]+)"></a>', text[:at])[-1]
    at = text.index("### CORE-101 / Preservation")
    yield ("CORE-101", page(at), "proposed in v5.6.1", "every implementation that claims it",
           plain(text[text.index("\n", at):].strip().split("\n\n")[0]), folio + page(at))
    for name in ("DEC-227", "DEC-228", "DEC-229", "DEC-230"):
        at = re.search(rf"^### {name} / (.+)$", text, re.M)
        yield (name, page(at.start()), "proposed in v5.6.1", "reconciliation decision", plain(at[1]),
               folio + page(at.start()))
    for m in re.finditer(r"^(?:> )?(?:\*\*)?(LIQ-\d{3})\s{3}(.+)$", text, re.M):
        yield (m[1], page(m.start()), "proposed in v5.6.2", "whoever takes the step in the optional economic profile", plain(m[2]),
               folio + page(m.start()))
    body = read(TS)
    core = re.search(CORE_102, body, re.M)
    who = classes(TS)
    yield "CORE-102", "", PROPOSED, who["CORE-102"], plain(core[0]), link(TS)
    for name, head in re.findall(r"^### (TS-\d\d) / (.+)$", body, re.M):
        yield name, "", PROPOSED, who[name], plain(head), link(TS)
    who = classes(ER)
    core = re.search(r"^\*\*CORE-103\.\*\* (.+)$", read(ER), re.M)
    yield "CORE-103", "", PROPOSED, who["CORE-103"], plain(core[1]), link(ER)
    for name, pattern in ((ER, r"^### (ER-\d\d) / (.+)$"), (UNC, r"^\*\*(UNC-\d\d)\. ([^*]+)\*\*"),
                          (RV, r"^### (RV-\d\d) · (.+)$"), (REC, r"^\*\*(REC-\d\d) • ([^*]+)\*\*")):
        who = classes(name)
        for ident, head in re.findall(pattern, read(name), re.M):
            yield ident, "", PROPOSED, who[ident], plain(head).rstrip("."), link(name)


def cases(name, prefix):
    for m in re.finditer(rf"^\| ({prefix}[^|]*) \| ([^|]+) \|(?: ([^|]+) \|)?$", read(name), re.M):
        yield m[1], plain(m[2]), plain(m[3] or "")


MODEL, SDK = "finite model", "SDK and models in one process"
PROCESSES, SHAPE = "separate processes on one machine", "structure only"
ER_RUN = {  # Where a case of CORE-103 runs. An empty entry says that nothing runs it.
    1: (MODEL, "test_reliance.py"), 2: (MODEL, "test_reliance.py"), 3: (MODEL, "test_reliance.py"),
    4: (MODEL, "test_reliance.py"), 5: (MODEL, "test_reliance.py, test_scenarios.py D"),
    6: (MODEL, "test_reliance.py"), 7: (MODEL, "test_reliance.py"), 8: (MODEL, "test_reliance.py"),
    9: (PROCESSES, "test_downstream.py 08, 16 and 17"), 10: (SDK, "test_scenarios.py C and D"),
    11: (SDK, "test_scenarios.py F"), 12: (SDK, "test_reliance_withdrawal.py, test_scenarios.py A"),
    13: (MODEL, "test_pairs.py, topic EXIT"), 14: (MODEL, "test_uncertainty.py"),
}
PARTLY = {  # Where the program runs only a part of the row.
    "TS-T04–06": "one after the other, both at once in test_standing_sdk.py", "ER-T06": "six fields of the model",
    "ER-T09": "separate histories", "ER-T10": "the panel, not the remedy", "ER-T13": "the omission, not a rate",
    "ER-T14": "the refused default, not the recovery record",
}


def part(name):
    return f" (partly: {PARTLY[name]})" if name in PARTLY else ""


def conformance():
    yield "case", "asks", "expects", "runs_as", "program"
    run = "../../composition/"
    for name, asks, _ in cases(P + "temporal-standing/CONFORMANCE.md", "TS-T"):
        # This table has one column for the change and the observation together.
        yield name, "See the expected result", asks, MODEL, run + "test_standing.py" + part(name)
    for name, asks, expects in cases(P + "temporal-standing/CONFORMANCE.md", "TS-Q"):
        yield name, asks, expects, PROCESSES, run + "test_downstream.py"
    for name, asks, expects in cases(P + "evidence-reliance/CONFORMANCE.md", "ER-T"):
        kind, program = ER_RUN[int(name[-2:])]
        yield name, asks, expects, kind or "nothing runs this case", program and run + program + part(name)
    text = MASTER.read_text(encoding="utf-8")
    for m in re.finditer(r"^### (CLS-T17-[A-I]) / (.+)\n\n(.+)$", text, re.M):
        yield m[1], plain(m[2]), plain(m[3]), SDK, "tests/test_commerce_t17.py in the SDK"
    for m in re.finditer(r"^\| (EC-\d\d) \| \[([^\]]+)\]\(([^)]+)\)", read("challenges/README.md"), re.M):
        replay = m[1] in ("EC-01", "EC-04")
        yield (m[1], m[2], "See ../../challenges/" + m[3], MODEL if replay else SHAPE,
               "../../research/partition-reconciliation/challenges/ec_replay.py" if replay
               else "../../tools/challenge_examples.py")
    for m in re.finditer(r"^\| ([A-G])\. ([^|]+) \| ([^|]+) \| ([^|]+) \| ([^|]+) \| ([^|]+) \|$",
                         read("composition/EVIDENCE.md"), re.M):
        yield ("Scenario " + m[1], plain(m[2]), plain(m[6]), MODEL if m[4].strip() == "None" else SDK,
               run + "test_scenarios.py")


COUNTS = {"requirements": 1246 + 1 + 4 + 25 + 9 + 9 + 12 + 6 + 10, "conformance": 11 + 18 + 14 + 9 + 10 + 7}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    check = parser.parse_args().check
    for name, rows in (("requirements", requirements()), ("conformance", conformance())):
        rows = list(rows)
        idents = [r[0] for r in rows]
        if len(set(idents)) != len(idents):
            parser.error("an identifier appears twice in " + name)
        if any(not str(cell).strip() for r in rows for cell in (r[0], r[2], r[3])) or len(rows) - 1 != COUNTS[name]:
            parser.error(f"{name}: {len(rows) - 1} rows, {COUNTS[name]} expected, or an empty text")
        out = io.StringIO()
        csv.writer(out, lineterminator="\n").writerows(rows)
        path = OUT / (name + ".csv")
        if check and (not path.is_file() or path.read_text(encoding="utf-8") != out.getvalue()):
            parser.error(f"{path.name} is stale")
        if not check:
            path.write_text(out.getvalue(), encoding="utf-8")
        print(f"{path.name}: {len(rows) - 1} rows")


if __name__ == "__main__":
    main()
