"""Take one rule away for each scenario of test_scenarios.py. The scenario must notice.

Run with --sdk PATH. Works on temporary copies and changes neither checkout.
"""
import argparse
from pathlib import Path
import re
from shutil import copytree, ignore_patterns
import subprocess
import sys
from tempfile import TemporaryDirectory

SPEC = Path(__file__).resolve().parents[1]
MODEL = "spec/research/partition-reconciliation/model/reconcile.py"
# Scenario, file, the rule, what stands in its place, what the rule is good for.
CONTROLS = (
    ("A", "sdk/wwaa_core/spine_journal.py", "raise StaleRevision(parent)", "pass",
     "a withdrawn source supports no new use"),
    ("A", "sdk/wwaa_core/vouch.py", 'raise ValueError("source slice or hold already claimed")', "return None",
     "a second claim for the same use is refused aloud"),
    ("B", "sdk/wwaa_core/commerce.py", 'type(answer) is str and answer == "PRESERVED"', "True",
     "the owner checks standing before it writes"),
    ("C", "spec/composition/uncertainty.py", 'reasons.add("MISSING")', "pass",
     "missing evidence blocks the use"),
    ("C", "spec/composition/review_policy.py", " or coverage is not True", "",
     "a panel decides nothing on incomplete evidence"),
    ("D", "spec/composition/review_policy.py", 'for k in ("model_family", "pipeline")', "for k in ()",
     "seats with one origin are limited"),
    ("E", MODEL, 'need(witness == self.generation, "writer fenced")', "pass",
     "a restored writer stays fenced"),
    ("F", "sdk/wwaa_core/commerce.py", "raw == canonical_bytes(self._snapshot(db)) and ", "",
     "an old export opens no writer"),
    ("G", "spec/composition/uncertainty.py", 'and units <= self.position()["available"]', "",
     "a remedy stays inside its cover"),
)


def run(root, scenario):
    # A sample of the orders is enough here. The full run tries all of them.
    return subprocess.run(
        [sys.executable, "-B", str(root / "spec/composition/test_scenarios.py"), "--sdk", str(root / "sdk"),
         "--memory", "--shard", "1/504", "Scenario" + scenario],
        capture_output=True, text=True, cwd=root)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sdk", type=Path, required=True)
    sdk = parser.parse_args().sdk.resolve()
    missed = 0
    with TemporaryDirectory() as folder:
        root = Path(folder).resolve()
        copytree(sdk, root / "sdk", ignore=ignore_patterns(".*", "__pycache__", "build", "*.egg-info"))
        for part in ("composition", "docs/proposals", "research/partition-reconciliation"):
            copytree(SPEC / part, root / "spec" / part)
        for scenario in "ABCDEFG":
            result = run(root, scenario)
            if result.returncode:
                sys.exit(f"Scenario {scenario} fails without any change\n{result.stderr}")
        for scenario, name, rule, instead, meaning in CONTROLS:
            path = root / name
            text = path.read_text(encoding="utf-8")
            if text.count(rule) != 1:
                sys.exit(f"{name}: the rule is not there exactly once: {rule}")
            path.write_text(text.replace(rule, instead), encoding="utf-8")
            result = run(root, scenario)
            path.write_text(text, encoding="utf-8")
            # Only a failed assertion counts. A crash or a broken import is an error, not a failure.
            noticed = (result.returncode == 1 and "Ran 1 test" in result.stderr
                       and re.search(r"^FAILED \(failures=\d+\)$", result.stderr, re.M))
            missed += not noticed
            print(f"{scenario}  {'noticed' if noticed else 'MISSED '}  {meaning}")
    print(f"{len(CONTROLS) - missed} of {len(CONTROLS)} removed rules noticed")
    sys.exit(1 if missed else 0)


if __name__ == "__main__":
    main()
