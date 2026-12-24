"""How the vectors of liquidity.md are checked. GROUPS names the profiles that need each file, and STEPS explains the step words. A profile that includes another one needs the files of both."""
import wwap_core as core
import wwap_liquidity as liquidity
from check_core import forms


def labels(case, _):
    return {"label": liquidity.group_label(case["identities"])}


def results(case, records):
    return {"input_digest": core.digest(case["input"]), "result": liquidity.observe(records[case["policy"]], case["input"])}


def comparisons(case, _):
    return {"outcome": liquidity.compare(*case["observations"])}


def observations(case, records):
    liquidity.check_observation(case["observation"], records[case["policy"]], case.get("input"))
    return {"accepted": True}


OBSERVER = ["wwap:liquidity-observer/1"]
GROUPS = {"forms": (forms, OBSERVER), "labels": (labels, OBSERVER), "results": (results, OBSERVER), "comparisons": (comparisons, OBSERVER), "observations": (observations, OBSERVER)}
