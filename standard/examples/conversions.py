"""Minimal adapter for the bridge conversion in WIR-042, using exact integers."""

import json
import sys


def convert(case):
    amount = int(case["amount"]) * 10 ** case["target_exponent"]
    result, remainder = divmod(amount, 10 ** case["exponent"])
    if remainder or result >= 10**38:
        return {"error": "ASSET_MISMATCH"}
    return str(result)


if __name__ == "__main__":
    group = "core/conversions"
    cases = json.load(sys.stdin)[group]["cases"]
    print(json.dumps({group: {case["id"]: convert(case) for case in cases}}))
