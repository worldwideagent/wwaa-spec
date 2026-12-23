"""Small in-memory measurement. Emit JSON to stdout for independent inspection."""
import json
import platform
import sys
import time
import tracemalloc
from statistics import median

from cases import chain, fanout
from replay import Cohort, Split, pin


def timed(fn):
    start = time.perf_counter_ns()
    result = fn()
    return result, (time.perf_counter_ns() - start) / 1e6


def sample(fn):
    runs = [timed(fn) for _ in range(5)]
    return runs[0][0], round(median(ms for _, ms in runs), 4)


def measure(data, target, updated):
    facts, splits, uses = data
    cohort_pin = pin(*data)
    def build():
        return Cohort(*data, expected=cohort_pin)
    index, build_ms = timed(build)
    tracemalloc.start()
    copy = build()
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    del copy
    review, knowledge_ms = sample(lambda: index.impact([target]))
    # Explicit scope furnished by a synthetic case owner.
    scope = frozenset(review["review_uses"])
    proposal, proposal_ms = sample(lambda: index.propose([updated], scope=scope))
    def replay_all():
        return {uid: dict(index.full(uid, [updated]).paid) for uid in scope}
    check, full_ms = sample(replay_all)
    patches = proposal["by_use"]
    for uid in scope:
        old = index.traces[uid].paid
        delta = patches.get(uid, {}).get("delta", {})
        calculated = {k: old.get(k, 0) + delta.get(k, 0)
                      for k in old.keys() | delta.keys()}
        calc = {k: n for k, n in calculated.items() if n}
        if calc != {k: n for k, n in check[uid].items() if n}:
            raise AssertionError(uid)
    return dict(
        facts=len(facts), splits=len(splits), uses=len(uses), pin=cohort_pin,
        build_ms=round(build_ms, 4), index_build_peak_python_bytes=peak,
        review_uses=len(scope), alternatives=len(review["recheck_alternative"]),
        evidence_traversal_ms=knowledge_ms, affected_cash_uses=len(patches),
        cash_splits_recomputed=sum(p["changed_or_recomputed_splits"] for p in patches.values()),
        proposal_ms=proposal_ms, all_scoped_uses_full_replay_ms=full_ms,
        equivalence_checked=True)


if __name__ == "__main__":
    print(json.dumps({
        "python": sys.version.split()[0], "machine": platform.machine(),
        "system": platform.system(), "timer": "perf_counter_ns", "samples": 5,
        "chain": measure(chain(10000), "f0", Split("s10000", (("@new", 1),))),
        "fanout": measure(fanout(10000), "source", Split("original", (("@new", 1),)))
    }, indent=2, sort_keys=True))
