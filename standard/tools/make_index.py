"""Write vectors/index.json, or compare it with the current vector files using --check."""
import argparse
import importlib
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wwap_core as core  # noqa: E402

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = Path(HERE, "vectors", "index.json")


def build():
    files, words, meaning = [], set(), {}
    for folder in sorted(os.listdir(os.path.join(HERE, "vectors"))):
        if not os.path.isdir(os.path.join(HERE, "vectors", folder)):
            continue
        module = importlib.import_module("check_" + folder)
        meaning.update(getattr(module, "STEPS", {}))
        for entry in sorted(os.listdir(os.path.join(HERE, "vectors", folder))):
            with open(os.path.join(HERE, "vectors", folder, entry), "rb") as file:
                data = file.read()
            cases = json.loads(data)["cases"]
            words |= {s["do"] for c in cases for s in c.get("steps", [])}
            files.append({"file": f"{folder}/{entry}", "digest": core.raw_digest(data), "cases": len(cases), "requirements": sorted({r for c in cases for r in c["requirements"]}), "profiles": module.GROUPS[entry[:-5]][1]})
    return {"index": "WWAP test vectors", "steps": {w: meaning[w] for w in sorted(words)}, "files": files}


def render(index):
    steps = json.dumps(index["steps"], indent=4)[:-1] + "  }"
    rows = ",\n".join("    " + json.dumps(f) for f in index["files"])
    return ('{\n  "index": ' + json.dumps(index["index"]) + ',\n  "steps": ' + steps
            + ',\n  "files": [\n' + rows + '\n  ]\n}\n').encode("utf-8")


def check():
    if not INDEX.is_file() or INDEX.read_bytes() != render(build()):
        sys.exit("vectors/index.json is out of date. Run python3 standard/tools/make_index.py "
                 "and then python3 standard/tools/checksums.py")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Report a stale index without changing any file")
    if parser.parse_args().check:
        check()
    else:
        index = build()
        INDEX.write_bytes(render(index))
        print(len(index["files"]), "files,", sum(f["cases"] for f in index["files"]), "cases")
