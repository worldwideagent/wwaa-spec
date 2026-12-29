"""Report the local Mesh state from observations of proven contacts (MSH-027)."""

import json
import sys


def state(case):
    if not case["on"]:
        return {"state": "off", "reasons": []}

    def age(contact):
        # MSH-031 resets a stored future instant to the confirmed time.
        seconds = contact["answered"]
        return case["confirmed"] if seconds < 0 else seconds

    live = [c for c in case["contacts"] if age(c) < 30 * 60]
    recent = [c for c in case["contacts"] if c["pin"] and age(c) < 24 * 60 * 60]
    reasons = []
    if sum(c["pin"] for c in live) < 4:
        reasons.append("FEW_CONTACTS")
    if len({c["group"] for c in recent}) < 3:
        reasons.append("FEW_NETWORKS")
    if len({source for c in recent for source in c["sources"]}) < 2:
        reasons.append("SINGLE_SOURCE")
    if case["own_record"] and case["read_back"] < 3:
        reasons.append("NOT_FINDABLE")

    if not live:
        return {"state": "seeking", "reasons": reasons}
    return {"state": "linked" if reasons else "joined", "reasons": reasons}


if __name__ == "__main__":
    group = "mesh/states"
    cases = json.load(sys.stdin)[group]["cases"]
    print(json.dumps({group: {case["id"]: state(case) for case in cases}}))
