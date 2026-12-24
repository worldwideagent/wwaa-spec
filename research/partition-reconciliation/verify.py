"""Offline package replay. No SDK checkout or ledger connection is needed."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import os

root = Path(__file__).resolve().parent
py = [sys.executable, "-B"]
env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
env.pop("PYTHONOPTIMIZE", None)

def run(argv, folder=".", capture=False):
    return subprocess.run(argv, check=True, cwd=root/folder, env=env,
                          stdout=subprocess.PIPE if capture else None).stdout

def check(argv, filename, folder="."):
    got = run(argv, folder, True)
    if got != (root/folder/filename).read_bytes():
        raise SystemExit(f"Unexpected result for {filename}")
    print("MATCH", filename, flush=True)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--wire", action="store_true", help="also validate schema with jsonschema")
    ap.add_argument("--automerge", action="store_true", help="run installed Node experiment")
    ap.add_argument("--benchmark", action="store_true", help="compare graph replay counts")
    args=ap.parse_args()
    for line in (root/"SHA256SUMS").read_text().splitlines():
        sha, path = line.split("  ",1)
        if sha != hashlib.sha256((root/path).read_bytes()).hexdigest():
            raise SystemExit("Changed file "+path)
    print("Package digests match", flush=True)
    for folder in ("challenges","model","graph"):
        run(py+["-m","unittest","discover","-v"],folder)
    for cmd,answer in (("challenges/ec_replay.py","challenges/results.json"),
                         ("model/reconcile.py","model/expected.json"),
                         ("join.py","joined.json")):
        check(py+[cmd],answer)
    run(py+["wire/records.py"]+(["--validate"] if args.wire else []))
    if args.automerge:
        check(["node","experiment.mjs"],"expected.json","automerge")
    if args.benchmark:
        old=json.loads((root/"graph/benchmark.json").read_text())
        now=json.loads(run(py+["graph/benchmark.py"],capture=True))
        for case in ("chain","fanout"):
            for k,v in old[case].items():
                if not k.endswith(("_ms","_bytes")) and now[case][k]!=v:
                    raise SystemExit("Benchmark mismatch "+case+" "+k)
        print("MATCH benchmark outputs excluding machine-dependent measurements")
    print("Replay complete. No upstream service or live authority exercised.")

if __name__=="__main__":
    main()
