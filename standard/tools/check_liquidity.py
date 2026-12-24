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


def books(case, _):
    return liquidity.read_book(*(case[k] for k in ("book", "asset", "entries", "covered_at", "after", "start", "end")), case.get("together", ()))


OBSERVER = ["wwap:liquidity-observer/1"]
GROUPS = {"forms": (forms, OBSERVER), "labels": (labels, OBSERVER), "books": (books, OBSERVER), "results": (results, OBSERVER), "comparisons": (comparisons, OBSERVER), "observations": (observations, OBSERVER)}
UNTESTED = {  # requirements without a case, each with the reason. check.py prints them
    "LQO-001": "It says what an observation must not cause, and which keys an observer must not have. No record shows it.",
    "LQO-003": "It says what does not wait for an observation. No record shows it.",
    "LQO-008": "It is about how a policy is chosen. An observation shows only the policy that was used.",
    "LQO-031": "It says what a claim names. The claim is made about these files and is not in them.",
}
