"""Run the priority tests against one intentional in-memory mistake at a time."""
import argparse
import inspect
from pathlib import Path
import sys
import textwrap
import unittest
from unittest.mock import patch

import test_priority as suite


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sdk", required=True, type=Path)
    sdk = parser.parse_args().sdk.resolve()
    sys.path[:0] = [str(sdk), str(sdk / "tests")]
    suite.load_sdk()
    from wwaa_core import broker, commerce, vouch

    cases = [
        ("evaluation", broker.Broker, "decide", "rights.add(intent.action)", "pass"),
        ("no_implicit", broker.Broker, "decide", "not rights <= mandate.rights", "False"),
        ("root_policy", broker, "check_rights", "elif not required <=", "elif node != root and not required <="),
        ("all_export", broker, "check_rights", "pending.extend((dep, False) for dep in named)", "pending.extend((dep, False) for dep in named[:1])"),
        ("incomplete", broker, "check_rights", 'grant.get("complete") is not True', "False"),
        ("missing_rights", broker.Broker, "decide", "if rights or intent.source_revision:", "if rights:"),
        ("revocation", broker, "check_rights", 'grant = graph.get(node)', 'grant = dict(graph.get(node), revoked=False)'),
        ("asset", commerce.ClosureBroker, "_admit", "p.asset == self.asset", "True"),
        ("unsupported", commerce.Purchase, "__post_init__", "o.role in ROLES", "True"),
        ("changed", vouch.Vouch, "clear", 'current and current["claim"] != fields', 'False'),
        ("display", vouch.Vouch, "snapshot", '"endowment_micro_knc": SUPPLY - aggregate',
         '"endowment_micro_knc": SUPPLY - account_sum'),
        ("clock", vouch.Vouch, "_clock", "if write:", "if False:"),
    ]
    tests = unittest.defaultTestLoader.getTestCaseNames(suite.Priority)
    for prefix, owner, attr, old, new in cases:
        name, = [n for n in tests if n.startswith("test_" + prefix)]
        original = getattr(owner, attr)
        source = textwrap.dedent(inspect.getsource(original))
        if source.count(old) != 1:
            raise RuntimeError(f"update control for {name}")
        local = {}
        exec(source.replace(old, new), dict(inspect.unwrap(original).__globals__), local)
        with patch.object(owner, attr, local[attr]):
            result = suite.Priority(name).run()
        if len(result.failures) != 1 or result.errors:
            raise RuntimeError(f"{name} did not detect the change cleanly {result.errors}")
        print(name, "caught the change")


if __name__ == "__main__":
    main()
