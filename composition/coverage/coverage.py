"""Build the coverage table of the 1,013 inherited requirements without importing any named test."""
import argparse
import ast
import csv
import io
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
EDITION = BASE.parent / "docs/v5.6.3"
KINDS = "structure model sdk process operator production".split()
NEEDS = "document unit pair operator people".split()
HARMS = "effect money disclosure earned attribution evidence authority restore control recovery quality none".split()
# Editorial order. Keep this independent of the presence of a test or register link.
PRIORITY = """CORE-24 CORE-59 CORE-64 CORE-71 RLK-006 PRV-010 FRK-021 IBC-010 IBC-015 CLR-006
BND-008 BND-018 CARE-006 HCE-010 CMS-015 HLD-012 HLD-016 CARE-007 CARE-014 CARE-015
RGT-011 SCA-014 ELG-009 CARE-023 BND-005 BDR-005 HCE-014 DSP-007 FRK-017 PRV-017""".split()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def rows(name, header, ids):
    lines = (HERE / name).read_text(encoding="utf8").splitlines()
    require(lines and lines[0] == header, f"{name} header")
    seen = set()
    for n, line in enumerate(lines[1:], 2):
        fields = line.split("|")
        key = fields[0]
        require(len(fields) == 4 and all(x.strip() == x and x for x in fields)
                and key in ids and key not in seen, f"{name} line {n} invalid or duplicate {key}")
        seen.add(key)
        yield fields


def validate(ref, args, cache):
    path, name = ref.split("::")
    require(name.isidentifier() and (name.startswith("test_") or path == "exercise_products.py") and path.endswith(".py"), ref)
    root = BASE
    if path == "exercise_products.py":
        require(name in {"table", "derivative", "cutover", "installed", "assisted", "exit_case", "indexed"}, ref)
    if path == "test_priority.py":
        root = HERE
    elif path.startswith("../research/"):
        root, path = BASE.parent / "research", path[12:]
    elif path.startswith(("sdk/", "poc/")):
        project, path = path.split("/", 1)
        root = getattr(args, project)
        require(path.startswith("tests/"), ref)
    require(not Path(path).is_absolute() and ".." not in Path(path).parts, ref)
    if root is None:
        return
    target = (root / path).resolve()
    require(target.is_relative_to(root.resolve()) and target.is_file(), ref)
    if target not in cache:
        tree = ast.parse(target.read_bytes(), filename=str(target))
        cache[target] = Counter(node.name for node in ast.walk(tree)
                                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)))
    require(cache[target][name] == 1, f"missing or ambiguous test {ref}")


def categories(counts):
    """Count each category in the register and in the list of test cases. Nothing is inferred."""
    with (EDITION / "requirements.csv").open(encoding="utf8", newline="") as f:
        clauses = Counter("proposed" if "proposed" in r["status"] else r["binds"] for r in csv.DictReader(f))
    with (EDITION / "conformance.csv").open(encoding="utf8", newline="") as f:
        cases = Counter(r["runs_as"] for r in csv.DictReader(f))
    level = Counter()
    for (_, kind), n in counts.items():
        level[kind] += n
    names = {"structure only", "finite model", "SDK and models in one process", "separate processes on one machine",
             "nothing runs this case"}
    require(set(cases) <= names, f"unknown kind of case {set(cases) - names}")
    rows = [
        ("Normative specification", "1,013 inherited candidates of v5.6, a draft. Two of them are proposals", ""),
        ("Research proposal", f"{clauses['proposed']} clauses and decisions proposed since v5.6", ""),
        ("Illustrative example", f"{clauses['fixture label']} labelled fixtures in v5.6, and every worked example", ""),
        ("Structural validation", level["structure"], cases["structure only"]),
        ("Finite model coverage", level["model"], cases["finite model"]),
        ("SDK implementation coverage", level["sdk"], cases["SDK and models in one process"]),
        ("Cross-process integration coverage", level["process"], cases["separate processes on one machine"]),
        ("Independent deployment evidence", level["operator"], 0),
        ("Production qualification", level["production"], 0),
    ]
    page = "| Category | Inherited requirements | Proposed test cases |\n| --- | --- | --- |\n"
    page += "".join("| %s | %s | %s |\n" % row for row in rows)
    return page + f"\nProposed cases that no program runs yet: {cases['nothing runs this case']}. See the [list of cases](../../docs/v5.6.3/conformance.csv).\n"


def build(args):
    records = json.loads((BASE / "requirements.json").read_text(encoding="utf8"))["identifiers"]
    ids = {k: v for k, v in records.items() if v["category"] == "requirement candidate"}
    require(len(ids) == 1013, "expected 1,013 candidates")
    risk, evidence, cache = {}, {}, {}
    for key, harm, need, reason in rows("risk.psv", "requirement|harm|test|reason", ids):
        require(harm in HARMS and need in NEEDS, key)
        risk[key] = harm, need, reason
    require(ids.keys() == risk.keys(), f"missing risk rows {sorted(ids.keys() - risk.keys())}")
    for key, kind, ref, claim in rows("exercised.psv", "requirement|kind|file::test|what the test shows", ids):
        require(kind in KINDS and len(claim.split()) <= 15, key)
        validate(ref, args, cache)
        evidence[key] = kind, ref, claim

    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow("id page status direct harm needed strongest tests gap".split())
    counts = Counter()
    for key, row in ids.items():
        harm, need, _ = risk[key]
        kind, ref, claim = evidence.get(key, ("none", "", ""))
        counts[harm, kind] += 1
        status = "proposal" if key in {"TRU-016", "SYS-011"} else "normative"
        gap = "No direct test"
        if kind == "structure":
            gap = "Behaviour untested"
        elif claim:
            gap = {"model": "Implementation unverified", "sdk": "Process boundary unverified",
                   "process": "Independent operation unverified", "operator": "Production unverified",
                   "production": "Review remaining conditions"}[kind]
        elif harm == "none":
            gap = "Definition only"
        writer.writerow([key, row["inventory_page"], status, "yes" if row["direct_register_links"] else "no",
                         harm, need, kind, ref, gap])
    missing = ids.keys() - evidence.keys()
    direct = sum(bool(r["direct_register_links"]) for r in ids.values())
    linked = sum(bool(ids[k]["direct_register_links"]) for k in evidence)
    page = f"""# Coverage of the inherited requirements in v5.6.2

**Most requirements have no direct test.** This review found none for {len(missing):,} of {len(ids):,}.
It records one strongest example for each of the other {len(evidence)}. Nothing here qualifies a product.
A row covers only the assertion described in exercised.psv. Other conditions can still fail.
The table records what the test code checks, not the result of a run. An empty row can also mean that the review missed a check.

The register directly names {direct} candidates. The other {len(ids)-direct} have review routes only.
Of the directly named candidates, {direct-linked} have no identified test.
Of the routed candidates, {len(evidence)-linked} have one. A link gives no test credit.
Page numbers are printed folios in the integrated master.
The baseline excludes decisions, fixture labels and the additions CORE-101 and LIQ-001 through LIQ-025.

## Reading coverage.csv

Normative means an operative clause or definition within its chosen profile in this draft.
Proposal marks the proposed plurality calculation TRU-016 and the legacy reference calculation SYS-011.
This is an editorial distinction. Illustrative numbers and worked examples impose no independent duty.

Harm records one main consequence. Effect means an unauthorized lasting action. Money includes duplicate settlement.
Disclosure exposes restricted information. Earned covers lost rights or support. Attribution assigns work or fault wrongly.
Evidence means misleading or altered records. Authority grants excess power. Restore revives stale effects.
Control concentrates decisions. Recovery blocks independent recovery or exit. Quality concerns reliability.
None in the harm column means a definition alone.

Needed describes a suggested check. Document means inspect the contract. Unit means test one implementation.
Pair means test cooperating programs. Operator needs independent control. People calls for human or institutional review.

Strongest describes the evidence actually found. Structure checks file form. Model checks a finite example.
SDK exercises real SDK code in one process. Process uses at least two programs or processes.
Operator needs independently managed participants. Production requires operational qualification.
None means no direct test was identified. No level implies a higher one or covers the entire clause.

## Nine categories that are never exchanged

{categories(counts)}
A category is no step towards the next one. Nobody may present a model as a test of software, or a test on one machine as evidence from independent operators.

## Harm by strongest evidence

| Harm | {" | ".join(["none"] + KINDS)} | Total |
|---|""" + "---:|" * 8 + "\n"
    for harm in HARMS + ["Total"]:
        values = [sum(counts[h, kind] for h in (HARMS if harm == "Total" else [harm]))
                  for kind in ["none"] + KINDS]
        page += "| " + " | ".join(map(str, [harm, *values, sum(values)])) + " |\n"
    page += """
## Thirty priorities with no identified test

The review gives priority to irreversible actions, repeated payments, permanent disclosures and loss of care.
Within those risks it favours failures that cross owners or survive retries.

"""
    order = dict.fromkeys(PRIORITY + sorted(missing, key=lambda k: (HARMS.index(risk[k][0]), k)))
    for k in [k for k in order if k in missing][:30]:
        page += f"- **{k}** (p. {ids[k]['inventory_page']}) {risk[k][2]}\n"
    page += """
## Rebuild

Run from the repository root with Python 3.11 or later. Leave out `--check` to write the files.

```sh
python -B composition/coverage/coverage.py --check --sdk PATH_TO_SDK --poc PATH_TO_OPENSTAY
python -B composition/coverage/test_priority.py --sdk PATH_TO_SDK
python -B composition/coverage/controls.py --sdk PATH_TO_SDK
```

The first command needs `docs/v5.6.3/requirements.csv` and `conformance.csv`. Without a product path it skips only the search for that product's tests.
[risk.psv](risk.psv) holds the harm and the kind of test for each requirement, [exercised.psv](exercised.psv) the evidence. Both are edited by hand.
The second command runs twelve checks that were added for this report. The third one breaks one rule of the SDK at a time and expects the check to fail.
Paths in both tables start in `composition/`, except those that begin with `sdk/` or `poc/`. `test_priority.py` is in this folder.
"""
    return {"coverage.csv": output.getvalue(), "README.md": page}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sdk", type=Path)
    parser.add_argument("--poc", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    try:
        stale = []
        for name, body in build(args).items():
            target, payload = HERE / name, body.encode("utf8")
            if args.check:
                if not target.is_file() or target.read_bytes() != payload:
                    stale.append(name)
            else:
                target.write_bytes(payload)
        require(not stale, f"missing or stale {stale}")
    except (KeyError, ValueError, SyntaxError, OSError) as e:
        parser.error(str(e))


if __name__ == "__main__":
    main()
