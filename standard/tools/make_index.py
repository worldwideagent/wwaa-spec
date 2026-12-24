"""Write vectors/index.json: every vector file with its digest, its profiles and the words that it uses. Run it after the vectors change."""
import importlib
import json
import os

import wwap_core as core

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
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
    index = {"index": "WWAP test vectors", "steps": {w: meaning[w] for w in sorted(words)}, "files": files}
    with open(os.path.join(HERE, "vectors", "index.json"), "w", encoding="utf-8") as file:
        file.write("{\n  \"index\": " + json.dumps(index["index"]) + ",\n  \"steps\": " + json.dumps(index["steps"], indent=4)[:-1] + "  },\n  \"files\": [\n"
                   + ",\n".join("    " + json.dumps(f) for f in files) + "\n  ]\n}\n")
    print(len(files), "files,", sum(f["cases"] for f in files), "cases")


if __name__ == "__main__":
    main()
