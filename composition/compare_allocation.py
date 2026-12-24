"""Compare SDK and OpenStay integer policies in separate interpreters.

Uses the two real helpers in trusted checkouts. No funds, credentials or network.
Run with --sdk /path/to/wwaa --poc /path/to/wwaa-poc and SDK dependencies.
"""
import argparse
import json
from pathlib import Path
import subprocess
import sys

SDK = """
from wwaa_core.vouch import split_shares
def vector(n, w):
    parts = split_shares(n, dict(w))
    return [parts[k] for k, _ in w]
"""
POC = """
from wwaa_core.vouch.royalty import largest_remainder, PolicyWeight
def vector(n, w):
    return largest_remainder(n, tuple(PolicyWeight(k, v) for k, v in w))
"""
PROBE = """
print(json.dumps([vector(n, w) for n, w in json.load(sys.stdin)]))
"""


def measure(root, body, cases):
    cmd = "import sys,json; sys.path.insert(0,sys.argv[1])\n" + body + PROBE
    return json.loads(subprocess.check_output(
        [sys.executable, "-BI", "-c", cmd, str(root.resolve())],
        input=json.dumps(cases), text=True))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sdk", type=Path, required=True)
    parser.add_argument("--poc", type=Path, required=True)
    args = parser.parse_args()
    cases = [(n, [("seller", 70), ("author", 28), ("VERIFIER_AUDIT_POOL", 2)])
             for n in range(101)] + [(1, [("B", 1), ("A", 1)])]
    sdk = measure(args.sdk, SDK, cases)
    poc = measure(args.poc / "protocol", POC, cases)
    for (total, weights), a, b in zip(cases, sdk, poc, strict=True):
        for vector in (a, b):
            if (len(vector) != len(weights) or sum(vector) != total or
                    any(type(x) is not int or x < 0 for x in vector)):
                raise ValueError("non-conservation")
    for i in (3, 100, 101):
        print("units", cases[i][0], "SDK", sdk[i], "OpenStay", poc[i])
    print("70/28/2 disagreements over integer totals 0..100:",
          sum(a != b for a, b in zip(sdk[:-1], poc[:-1], strict=True)))
    if (sum(a != b for a, b in zip(sdk[:-1], poc[:-1], strict=True)) != 78 or
            (sdk[3], poc[3]) != ([2, 0, 1], [2, 1, 0]) or
            sdk[100] != [70, 28, 2] or poc[100] != sdk[100] or
            (sdk[-1], poc[-1]) != ([0, 1], [1, 0])):
        raise SystemExit("Policy behavior changed. Reassess interoperability and earlier contracts.")
    print("Historical disagreement reproduced. Shared automatic allocation remains unqualified.")


if __name__ == "__main__":
    main()
