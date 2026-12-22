"""Generate locator and dependency indexes from the published corpus and two public trees."""

import ast
import json
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parent / "docs/v5.6"
PUBLISHED = "a6e9373dbdadba383ea21aafdfb647f85a77ea82"
PINS = {"sdk": "eb05b1bf97fe6c431b3b8aed33f111bb1fcc11f8", "poc": "510f200c4dcc5b734e33f57992f695a241525e72"}
DOMAINS = {
    "CORE": "ALL",
    "DEC": "ALL",
    "CLR": "CLEAR",
    "TRU": "TRUST",
    "COM": "COMMERCE",
    "LOG": "CUSTODY",
    "RGT": "RIGHTS",
    "SCA": "RIGHTS",
    "FEV": "TRUST",
    "LAB": "PHYSICAL",
    "ECO": "STEWARDSHIP",
    "SYS": "ROYALTY",
    "MIG": "MIGRATION",
    "CARE": "CARE",
    "ELG": "CARE",
    "HCE": "CARE",
    "ENCL": "BORDER",
    "BDR": "BORDER",
    "EXP": "EXIT",
    "PER": "EXIT",
    "NET": "ROUTE",
    "CLI": "CLIENT",
    "RES": "ARCHIVE",
    "DSP": "ARCHIVE",
    "ATT": "ATTEST",
    "PRV": "ATTEST",
    "BND": "ATTEST",
    "FRK": "BRANCH",
    "IBC": "BRANCH",
    "RLK": "CUSTODY",
    "FLW": "WORKFLOW",
    "CRY": "IDENTITY",
    "MOD": "MIGRATION",
    "RCH": "IDENTITY",
    "SIG": "IDENTITY",
    "CHN": "IDENTITY",
    "IDX": "HOLD",
    "HLD": "HOLD",
    "CMS": "HOLD",
    "CLS": "COMMERCE",
}
# Unnumbered explanatory material still owns assumptions. This is a review routing table.
CHAPTERS = """MIGRATION SPINE ROYALTY IDENTITY RIGHTS RIGHTS ROYALTY CLEAR CARE CARE
ROYALTY BORDER BORDER EXIT HOLD RIGHTS TRUST TRUST BRANCH ROUTE COMPUTE COMMERCE PHYSICAL
CARE CARE CUSTODY STEWARDSHIP WORKFLOW MIGRATION IDENTITY MIGRATION CLIENT ATTEST BRANCH
WORKFLOW IDENTITY MIGRATION IDENTITY HOLD COMMERCE""".split()
APPENDICES = """ROUTE RIGHTS EXIT BRANCH CLEAR WORKFLOW MIGRATION ROUTE WORKFLOW CARE COMPUTE
ROYALTY CLEAR TRUST CUSTODY MIGRATION RIGHTS RIGHTS TRUST PHYSICAL STEWARDSHIP ROYALTY MIGRATION
CARE CARE CARE BORDER BORDER EXIT EXIT EXIT EXIT EXIT ROUTE CLIENT ARCHIVE ARCHIVE ATTEST
ATTEST ATTEST ATTEST ATTEST BRANCH BRANCH CUSTODY BRANCH IDENTITY WORKFLOW MIGRATION MIGRATION
IDENTITY IDENTITY IDENTITY IDENTITY HOLD HOLD HOLD HOLD""".split()
# Coarse categories make invisible interactions candidates, never approved combinations.
ACTIONS = {
    "authority": r"admit|authoriz|permission|mandate|policy|grant|approval|verify|guard|auth|capabilit",
    "accounting": r"redeem|royalt|budget|balanc|hold|refund|debit|credit|payout|pay_|settle|charg|reserve",
    "external": r"post|dispatch|send|worker|gateway|transport|endpoint|forward|emit|submit|publish",
    "persistence": r"journal|commit|execute|insert|update|transaction|store|upsert|save|write|persist|append",
    "recovery": r"restore|migrat|cancel|close|supersed|outbox|rollback|replay|recover|reconcil|retry|expir|queue|restart",
    "disclosure": r"export|disclos|reveal|inspect|render|print|log|trace|audit|project|cache|read|search|query",
    "identity": r"epoch|key|credential|sign|principal|rotate|lease|device|identit|tenant",
}


def encode(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, indent=2) + "\n"


def corpus():
    owners = {}
    sources = {}
    req = defaultdict(list)
    test_ids = defaultdict(set)
    definitions = {}
    p = {}
    pattern = re.compile(r"\b(" + "|".join(DOMAINS) + r")-(T?\d{2,3})\b")
    for path in sorted(BASE.glob("*.md")):
        if path.name == "README.md" or path.name.startswith("wwaa-master"):
            continue
        text = path.read_text()
        number = path.stem[:2]
        if number.isdigit() and int(number):
            route = [CHAPTERS[int(number) - 1]]
        elif path.name.startswith("appendix-"):
            key = path.name.split("-")[1]
            route = [APPENDICES[(0 if len(key) == 1 else 26 * (ord(key[0]) - 96)) + ord(key[-1]) - 97]]
        elif path.name.startswith("appendices-"):
            route = APPENDICES[:7]
        else:
            route = ["ALL"]
        pages, families = [], set()
        for line in text.splitlines():
            page = re.match(r'<a id="page-(\d+)"', line)
            if page:
                n = int(page[1])
                pages.append(n)
                if n in p:
                    raise ValueError(f"duplicate page {n}")
                p[n] = path.name
            if not pages:
                continue
            if n == 38 and re.match(r"^\| [A-Z][A-Z-]+-\d", line):
                name, contract, uses = line.split("|")[1:4]
                owners[name.strip()] = [contract.strip(), uses.strip()]
            for match in pattern.finditer(line):
                family, suffix = match.groups()
                ident = match[0]
                if suffix.startswith("T"):
                    test_ids[ident].add(n)
                    continue
                families.add(family)
                req[ident].append(n)
                # Prefer row headings and inline identifiers followed by a definition.
                tail = line[match.end() :]
                score = 3 if tail.startswith((":", " / ", " — ", " |", "**")) else 1
                if match.start() <= 4:
                    score += 1
                if score > definitions.get(ident, (0,))[0]:
                    definitions[ident] = score, n
        sources[path.name] = dict(
            pages=[min(pages), max(pages)],
            topics=route,
            families=sorted(families),
            role="explanatory or unnumbered boundary" if not families else "contract references",
        )
    if set(p) != set(range(1, 749)) or len(CHAPTERS) != 40 or len(APPENDICES) != 58:
        raise ValueError("incomplete published corpus")
    index = {}
    for ident, pages in sorted(req.items()):
        family = ident.split("-")[0]
        score, n = definitions[ident]
        index[ident] = {
            "page": n,
            "topic": DOMAINS[family],
            "occurrences": sorted(set(pages)),
            "locator": "definition candidate" if score >= 3 else "review reference",
        }
    return dict(
        sources=sources,
        owners=owners,
        identifiers=index,
        family_routes=DOMAINS,
        test_pages={k: sorted(v) for k, v in test_ids.items()},
        chapters=CHAPTERS,
        appendices=APPENDICES,
    )


def git(path, *args):
    return subprocess.check_output(["git", "-C", str(path), *args])


def paths(path, revision):
    """Track every public implementation, adapter, build and test file, including deletions."""
    return {
        row.split("\t", 1)[1]: row.split()[2]
        for row in git(path, "ls-tree", "-r", revision).decode().splitlines()
        if row.split("\t", 1)[1].endswith(
            (
                ".py",
                ".js",
                ".cjs",
                ".html",
                ".sql",
                ".rs",
                ".toml",
                ".lock",
                ".yaml",
                ".yml",
                ".json",
                ".sh",
                ".env",
                ".mk",
                ".swift",
            )
        )
        or row.endswith(("Makefile", "Dockerfile"))
    }


def scan(tree, files):
    routes = {}
    for file in files:
        if not file.endswith(".py") or file.startswith("tests/"):
            continue
        mod = ast.parse((tree / file).read_bytes(), filename=file)
        targets = defaultdict(list)
        for fn in ast.walk(mod):
            if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            calls = [
                ast.unparse(node.func).rsplit(".", 1)[-1]
                for node in ast.walk(fn)
                if isinstance(node, ast.Call)
            ]
            tags = [
                kind for kind, pat in ACTIONS.items() if re.search(pat, " ".join([fn.name, *calls]).lower())
            ]
            if tags:
                targets["+".join(tags)].append(f"{fn.name}@{fn.lineno}")
        if targets:
            routes[file] = targets
    return routes


def snapshot(roots, revisions):
    report = {}
    for key, path in roots.items():
        revision = git(path, "rev-parse", revisions[key]).decode().strip()
        blobs = paths(path, revision)
        report[key] = {"revision": revision, "paths": blobs, "calls": scan(path, blobs)}
    return report


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("usage: inventory.py PATH_TO_SDK PATH_TO_POC")
    (ROOT / "inventory.json").write_text(encode(corpus()))
    roots = dict(sdk=Path(sys.argv[1]), poc=Path(sys.argv[2]))
    (ROOT / "candidate.json").write_text(encode(snapshot(roots, dict.fromkeys(roots, "HEAD"))))
